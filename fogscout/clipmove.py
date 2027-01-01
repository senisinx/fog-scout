"""FSC-0133: an F8 clip on its way into the folder chosen for clips. It is made in the normal folder, as ever: no other drive is asked while
a round runs. When nothing runs it is copied, read back and compared, gets its name and its entry there, and only a while later the original
goes – the steps of farmmove, for one file and one way. At every moment an index names the clip and its file is there. The recorder's thread
only; no Qt."""
from __future__ import annotations

import os
import shutil
import time
from dataclasses import replace

from . import farmmove, filekey, fsops, recroots
from .farmmove import WAIT, copy
from .i18n import N_
from .recindex import CLIPS_DIR, PART_EXT, Recording, clips_dir, load_clips, save_clips

ROOM = 1 << 30                        # … is left on the drive beside the copy
STAYS = N_("{file} liess sich nicht in den Ordner für Clips verschieben und bleibt im normalen Aufnahmeordner.")


class ClipMoves(farmmove.Moves):
    """As ``Moves``; the index name of a clip is "Clips/<name>", and the place in a key is always the normal folder's."""
    word = "clip_move"
    AWAY = N_("Clip-Laufwerk nicht angeschlossen – Sofort-Clips bleiben so lange im normalen Aufnahmeordner und werden später verschoben.")
    FAILED = STAYS
    _from = 0.0                       # not before then

    @property
    def home(self) -> str:
        place = self.rec.cfg.clips.place
        return place if place != self.rec.place else ""

    def soon(self):
        """A new one waits – a while: whether it is to be uploaded is known by then."""
        self._from = time.monotonic() + farmmove.SETTLE_S
        self.poke()

    def _seen(self):
        return self.rec.others.every()

    def step(self):
        if time.monotonic() >= self._from and not self.rec.moves.mover.busy:       # one copy at a time
            super().step()

    def scan(self) -> list:
        r, folder = self.rec, self.rec.folder()
        clips = load_clips(clips_dir(folder), strict=True) if folder else []
        found = [(c, m) for c in clips if (m := recroots.clip_move(c)) is not None]
        if not self.home and any(not m.files for _c, m in found):        # a later choice does not mean them
            for c, m in found:
                c.move = c.move if m.files else None
            self._save(folder, filekey.place_at(folder), clips)
            found = [(c, m) for c, m in found if m.files]
        found = [((r.place, c.t, f"{CLIPS_DIR}/{c.file}"), m, _as_round(c), []) for c, m in found]
        self.held = {(m.to, m.files[0][1]): key for key, m, _x, _rows in found if m.files}
        return found

    def _save(self, folder, at, clips):
        self.rec._still_there(folder, at)
        save_clips(clips_dir(folder), clips)

    def _blocked(self, folder, at, recs, x) -> bool:
        return super()._blocked(folder, at, [], x if isinstance(x, Recording) else _as_round(x))

    def _job(self, key):
        r, (place, t, rel) = self.rec, key
        src = r.folder_of(place, fresh=True)
        if src is None:
            return None
        clips = load_clips(clips_dir(src), strict=True)
        hit = next((c for c in clips if c.file == os.path.basename(rel) and c.t == t), None)
        move = recroots.clip_move(hit) if hit is not None else None
        to = "" if move is None else move.to or self.home
        dst = r.folder_of(to, fresh=True) if to else None
        return farmmove._Job(key, src, filekey.place_at(src), clips, hit, move, to, dst, filekey.place_at(dst)) if dst else None

    def _begin(self, job):
        path = fsops.rel_path(job.src, job.key[2])
        if not path or not os.path.isfile(path) or self._blocked(job.src, job.at, [], job.hit):
            self._wait(job.key, None if path and os.path.isfile(path) else float("inf"))
            return
        size, most, cdir = os.path.getsize(path), fsops.biggest_file(job.dst), clips_dir(job.dst)
        if most and size > most or shutil.disk_usage(job.dst).free < size + ROOM:
            self._tell(STAYS, file=job.hit.file)
            self._wait(job.key, farmmove.FULL_RETRY_S)
            return
        os.makedirs(cdir, exist_ok=True)
        self.sweep(cdir)
        self._to = job.to
        self.mover.start(job.key, lambda stop: copy(job.src, [job.key[2]], cdir, lambda: stop() or not self._rest()))

    def sweep(self, folder):
        farmmove.sweep(folder, ours=False)                        # a still of the editor may be written there right now

    def _names(self, job, names) -> dict:
        cdir, (stem, ext), n = clips_dir(job.dst), os.path.splitext(job.hit.file), 2
        listed, new = {os.path.normcase(c.file) for c in load_clips(cdir, strict=True)}, job.hit.file
        listed |= {os.path.normcase(os.path.basename(p)) for p in self.rec.saving()}      # an export that waits has its name already
        while os.path.normcase(new) in listed or any(os.path.lexists(os.path.join(cdir, new + end)) for end in ("", PART_EXT)):
            new, n = f"{stem} ({n}){ext}", n + 1
        return {name: f"{CLIPS_DIR}/{new}" for name in names}

    def _note(self, job, files, renamed=False):
        job.hit.move = {"step": "there", "to": job.to, "files": [list(f) for f in files]}
        job.move = recroots.clip_move(job.hit)
        self._save(job.src, job.at, job.recs)
        self.held[(job.to, files[0][1])] = job.key

    def _forget(self, job):
        self.held.pop((job.to, job.move.files[0][1]), None)
        self._sure.pop(job.key, None)
        job.hit.move = dict(WAIT)
        self._save(job.src, job.at, job.recs)

    def _stay(self, job):
        job.hit.move = None
        self._save(job.src, job.at, job.recs)

    def _enter(self, job):
        clips, new = load_clips(clips_dir(job.dst), strict=True), os.path.basename(job.move.files[0][1])
        there = next((c for c in clips if (c.file, c.t) == (new, job.hit.t)), None)
        if there is None:
            clips.append(replace(job.hit, file=new, move=None))
        elif job.hit.yt and not there.yt:
            there.yt = job.hit.yt
        else:
            return
        self._save(job.dst, job.dst_at, clips)

    def _unenter(self, job):
        clips, new = load_clips(clips_dir(job.dst), strict=True), os.path.basename(job.move.files[0][1])
        left = [c for c in clips if (c.file, c.t) != (new, job.hit.t)]
        if len(left) < len(clips):
            self._save(job.dst, job.dst_at, left)

    def _leave(self, job):
        self.held.pop((job.to, job.move.files[0][1]), None)
        self._sure.pop(job.key, None)
        job.recs.remove(job.hit)
        self._save(job.src, job.at, job.recs)
        self._told(job)

    def _told(self, job):
        self.poke()
        self.rec._post("changed", what="clip_move", file=job.hit.file)
        self.rec._look_at_space(force=True)
        self.rec._seen_anew(job.to)

    def _claimed(self, job):
        return _as_round(job.hit)

    def original(self, place, name):
        """(its name, which file it is) of what this copy was made of, None = it is no copy, or that is gone. OSError: not to be read now."""
        key = self.held.get((place, f"{CLIPS_DIR}/{name}"))
        try:
            job = self._job(key) if key is not None else None
        except FileNotFoundError:                                 # no index, no original
            return None
        return (os.path.basename(key[2]), job.move.files[0][4]) if job is not None and job.move is not None and job.move.files else None

    def deleted(self, place, name, of):
        """The user deleted the copy: the clip is meant, so its original (``original``, asked before) goes too – no other of that name."""
        self.held.pop((place, f"{CLIPS_DIR}/{name}"), None)
        if of is not None:
            self.rec.cmds.put(("clip_delete", (of[0], None, "", of[1])))


def _as_round(c) -> Recording:
    """What is asked of a recording before it goes (in use, its link due), for the clip ``c``."""
    return Recording(t=c.t, file=f"{CLIPS_DIR}/{c.file}")
