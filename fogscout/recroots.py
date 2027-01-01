"""FSC-0132 (user, 31.12.2026: "ich würde gerne meine farming runde auf einer anderen festplatte speichern als meine normale
Runden"): which folders hold recordings. The normal one, the one chosen for farming rounds and those chosen for them before. Each has
an index of its own with the names in there, so no folder's cleaning up can name a file of another one, and with its drive away
nobody can write it. No Qt; writes nothing, says only what the settings become.

FSC-0133: in the same way clips may go into another folder (``Root.clips``); one may be both.

``Spot``: a folder as the settings keep it (volume, path on it, last path). ``Root``: where it is now. A ``Recording`` of another
folder than the normal one knows it as ``root`` – no field, it never gets into an index."""
from __future__ import annotations

import collections
import logging
import os
import threading
import time
from dataclasses import dataclass, field, replace
from typing import NamedTuple

from . import filehash, filekey
from .fsops import local_media_path, rel_path
from .recindex import CLIPS_DIR, FARMING_SUB, INDEX, PART_EXT, Space, clips_dir, list_clips, load_clips, load_index, space

log = logging.getLogger(__name__)

NORMAL, FARMING, FORMER, CLIPS = "normal", "farming", "former", "clips"
VOLUME, REL, FOLDER, WAS = FARMS = "rec_farming_volume", "rec_farming_rel", "rec_farming_folder", "rec_farming_was"
CLIP_KEYS = "rec_clips_volume", "rec_clips_rel", "rec_clips_folder", "rec_clips_was"      # FSC-0133
SUB, INSIDE, AROUND = "sub", "inside", "around"        # verdict
HANGS_S = 20.0               # a drive that did not answer for so long counts as away (Others.give_up)
AWAKE_S = 30.0                        # … a drive that answered is not asleep again so soon


@dataclass(frozen=True)
class Spot:
    volume: str = ""
    rel: str = ""
    folder: str = ""             # last known absolute path

    @property
    def place(self) -> str:
        """filekey.place_of; "" = none."""
        return filekey.place_of(self.volume, self.rel, self.folder)


@dataclass(frozen=True)
class Root:
    folder: str | None           # None = its drive is away
    place: str
    role: str = NORMAL           # "" = it holds no recordings
    clips: str = ""              # FSC-0133: CLIPS: new clips go into its Clips/, FORMER: they did


def spot(path: str) -> Spot:
    """The folder ``path``, which is there now."""
    return Spot(*filekey.volume_of(path), os.path.abspath(path))


def clip_spot(path: str) -> Spot:
    """FSC-0133: … for clips: they lie in its Clips/, and a folder of that name is that one already."""
    path = os.path.abspath(path)
    return spot(os.path.dirname(path) if os.path.basename(path).lower() == CLIPS_DIR.lower() else path)


# ------------------------------------------------------------------ the settings
def _text(value) -> str:
    return value if isinstance(value, str) and "\0" not in value else ""


def normal(values) -> Spot:
    return Spot(*(_text(values.get(k)) for k in ("rec_volume", "rec_rel", "rec_folder")))


def farming(values, keys=FARMS) -> Spot:
    """The folder chosen for farming rounds (CLIP_KEYS: for clips); without a ``place`` they go into the subfolder, as ever."""
    return Spot(*(_text(values.get(k)) for k in keys[:3]))


def former(values, keys=FARMS) -> tuple:
    """Those chosen for them before, each once, without the two of now: their recordings stay in the list."""
    out, seen = [], {"", normal(values).place, farming(values, keys).place}
    for row in values.get(keys[3]) if isinstance(values.get(keys[3]), (list, tuple)) else ():
        if isinstance(row, (list, tuple)) and len(row) == 3 and all(isinstance(v, str) for v in row):
            one = Spot(*map(_text, row))
            if one.place not in seen:
                seen.add(one.place)
                out.append(one)
    return tuple(out)


def chosen(values, new: Spot | None, keys=FARMS) -> dict:
    """The settings with ``new`` as the folder for farming rounds, None = the subfolder again. The one it was is kept among the
    former ones."""
    old, new = farming(values, keys), new or Spot()
    was = [s for s in (old, *former(values, keys)) if s.place and s.place != new.place]
    return dict(zip(keys, (new.volume, new.rel, new.folder, [[s.volume, s.rel, s.folder] for s in was])))


def without(values, places, keys=FARMS) -> dict:
    """The settings without the former folders at ``places``."""
    return {keys[3]: [[s.volume, s.rel, s.folder] for s in former(values, keys) if s.place not in places]}


# ------------------------------------------------------------------ which folders go together
def _below(a: Spot, b: Spot):
    """The names that lead from ``b`` to ``a``, () = the same folder, None = ``a`` is not in there. By the volume, and where both are
    there also by the path and by where it really leads: a link or a second letter is no way around. A last path that is another
    drive's by now says nothing."""
    def there(s):
        return bool(s.folder) and os.path.isdir(s.folder) and (not s.volume or filekey.place_at(s.folder) == s.place)
    ways = []
    if a.volume and a.volume.lower() == b.volume.lower():
        ways.append((a.rel, b.rel))
    if there(a) and there(b):
        ways += [(os.path.abspath(a.folder), os.path.abspath(b.folder)), (os.path.realpath(a.folder), os.path.realpath(b.folder))]
    for one, other in ways:
        mine, its = ([p for p in os.path.normcase(os.path.normpath(x or ".")).replace("\\", "/").split("/") if p not in ("", ".")]
                     for x in (one, other))
        if mine[:len(its)] == its:
            return tuple(mine[len(its):])
    return None


def verdict(new: Spot, main: Spot) -> str:
    """May farming rounds go into ``new`` beside the normal folder ``main``? "" = yes. SUB: it is that one or its subfolder, so no
    folder of its own. INSIDE: elsewhere in it – in Clips/ the rounds would be listed as clips. AROUND: the normal one lies in it, and
    called "Farming" its rounds would be offered there once more."""
    way = _below(new, main)
    if way is not None:
        return SUB if way in ((), (os.path.normcase(FARMING_SUB),)) else INSIDE
    return AROUND if _below(main, new) is not None else ""


def main_verdict(new: Spot, farm: Spot) -> str:
    """The other way round, for another normal folder ``new``: SUB = it is the one for farming rounds, which then needs none of its
    own any more."""
    if not farm.place:
        return ""
    way = _below(farm, new)
    if way is not None:
        return INSIDE if way else SUB
    return AROUND if _below(new, farm) is not None else ""


def clip_verdict(clips: Spot, main: Spot, farm: Spot) -> str:
    """FSC-0133: may ``clips`` (clip_spot) be the folder for clips beside the two others? "" = yes. SUB: it is the normal one, so no
    folder of its own. INSIDE: elsewhere in that one, or one of the two lies in its Clips/, where videos would be listed as clips."""
    if not clips.place:
        return ""
    way = _below(clips, main)
    if way is not None:
        return INSIDE if way else SUB
    return INSIDE if any((_below(s, clips) or ("",))[0] == os.path.normcase(CLIPS_DIR) for s in (main, farm) if s.place) else ""


def one_drive(a: str, b: str) -> bool:
    """Do the folders ``a`` and ``b`` share their free space? False when nobody can say: each then keeps its own."""
    try:
        one, other = os.stat(a).st_dev, os.stat(b).st_dev
    except OSError:
        return False
    return bool(one) and one == other


# ------------------------------------------------------------------ the recordings of all of them
def load(root: Root, strict: bool = False) -> list:
    """The index of one folder; its recordings know where they are."""
    recs = load_index(root.folder, strict) if root.folder else []
    if root.role != NORMAL:
        for r in recs:
            r.root = root
    return recs


def is_there(r, folder: str | None) -> bool:
    """Is the video of ``r`` there? For one of another folder what was seen last (Others): no drive is woken for a row of a list."""
    root = getattr(r, "root", None)
    if root is not None:
        return bool(root.folder) and getattr(r, "there", True)
    path = path_of(r, folder)
    return bool(path) and os.path.exists(path)


class Move(NamedTuple):
    """What an entry says of its way into another folder (``extra["move"]``, farmmove.Moves): it waits (no ``files``), or its copies
    lie there: ``to`` the place, ``files`` [(name here, name there, size, SHA-256, identity here)], the video first. ``was``: what the
    entry said then. ``renamed``: on one drive, nothing is copied."""
    to: str = ""
    files: tuple = ()
    was: dict = {}
    renamed: bool = False


def move_of(r) -> Move | None:
    """None = it stays where it is. The index can be written by the user: what makes no sense counts as waiting."""
    return _move((r.extra or {}).get("move"), r.file)


def clip_move(c) -> Move | None:
    """FSC-0133: … of a clip."""
    return _move(c.move, f"{CLIPS_DIR}/{c.file}")


def _move(m, file) -> Move | None:
    if not isinstance(m, dict):
        return None
    to, rows, was = _text(m.get("to")), m.get("files"), m.get("was")
    if not to or not isinstance(rows, list) or not rows or not all(
            isinstance(f, list) and [type(v) for v in f] == [str, str, int, str, str] and f[0] and f[1] for f in rows) or rows[0][0] != file:
        return Move()
    return Move(to, tuple(map(tuple, rows)), was if isinstance(was, dict) else {}, m.get("renamed") is True)


def _once(recs) -> list:
    """A round whose copy is made and whose original is still there is one: the copy, or the original while the copy is away."""
    away = [(r, m) for r in recs if (m := move_of(r)) is not None and m.files]
    if not away:
        return recs
    known, gone = {(place_of(r), r.file, r.t): r for r in recs}, set()
    for r, m in away:                                         # one of the two is always the normal folder
        copy = known.get(("" if place_of(r) else m.to, m.files[0][1], r.t))
        if copy is not None and copy is not r:
            # the page does not ask the normal folder: on one drive the video is not there as long as it is here
            there = getattr(copy, "there", True) if place_of(copy) else not (m.renamed and getattr(r, "there", True))
            gone.add(id(r if there else copy))
    return [r for r in recs if id(r) not in gone]


def all_clips(mine, there) -> list:
    """FSC-0133: the clips of the normal folder and those of the others, each once: of one whose copy is made the copy, as long as it is there."""
    known = {(place_of(c), c.file) for c in there}              # (right after it was made it has no entry yet)
    return [c for c in mine if not ((m := clip_move(c)) and m.files and (m.to, os.path.basename(m.files[0][1])) in known)] + there


def merged(lists) -> list:
    """The recordings of several folders in one list, by their start as in an index, each round once."""
    lists = [recs for recs in lists if recs]
    if len(lists) > 1:
        return _once(sorted((r for recs in lists for r in recs), key=lambda r: r.t))
    return lists[0] if lists else []


def path_of(r, folder: str | None, name: str | None = None) -> str | None:
    """The absolute path of ``name`` (None = the video) of the recording ``r``: in its own folder, or in ``folder``, the normal one."""
    root = getattr(r, "root", None)
    folder = root.folder if root is not None else folder
    name = r.file if name is None else name
    return rel_path(folder, name) if folder and name else None


def place_of(r) -> str:
    """Where ``r`` is, "" = the normal folder: with its start and name that says which entry is meant."""
    root = getattr(r, "root", None)
    return root.place if root is not None else ""


def which(r) -> dict:
    """The same as an argument of the recorder's commands; nothing for the normal folder."""
    place = place_of(r)
    return {"place": place} if place else {}


def not_others(found, root: Root, all_of_them) -> list:
    """``found`` (recindex.unindexed_videos of ``root``) without what is another folder's: a file its index names, or one that lies in it
    where it is below this one. ``all_of_them``: [(Root, its recordings)]."""
    def full(*parts):
        return os.path.normcase(os.path.realpath(os.path.join(*parts)))
    mine, names, below = full(root.folder), set(), []
    for other, recs in all_of_them:
        if other.place != root.place and other.folder:
            names |= {full(other.folder, n) for r in recs for n in (r.file, r.pre, r.inputs, r.events) if n}
            below += [p + os.sep for p in [full(other.folder)] if p.startswith(mine.rstrip(os.sep) + os.sep)]
    return [f for f in found if (p := full(root.folder, f[0])) not in names and not p.startswith(tuple(below))]


def moved(srcs, source, recs, folder: str | None, clips=()) -> dict:
    """{path: where that video is now} of those of a montage's recordings ``srcs`` that are gone from their path: one of ``recs`` (or of ``clips``, paths) with
    the same file name and with the size and the quick fingerprint the montage noted (``source``, project.py). Another file of that
    name is not taken; nor is one the montage could not name either (local_media_path)."""
    from .project import MEDIA_EXTS
    items = source.get("items") if isinstance(source, dict) else None
    base, out = (lambda p: os.path.normcase(os.path.basename(p))), {}
    for src, item in zip(srcs, items if isinstance(items, list) else ()):
        if not isinstance(item, dict) or os.path.exists(src):
            continue
        for path in {p for p in [path_of(r, folder) for r in recs if base(r.file) == base(src)] + [c for c in clips if base(c) == base(src)] if p}:
            try:
                if local_media_path(path, MEDIA_EXTS) and os.path.getsize(path) == item.get("size") and filehash.qfp(path) == item.get("qfp"):
                    out[src] = path
                    break
            except OSError:
                continue
    return out


# ------------------------------------------------------------------ the others, without waiting for their drives
@dataclass(frozen=True)
class Seen:
    root: Root
    recs: list = field(default_factory=list)
    stamp: tuple | None = None
    space: Space | None = None            # None = away
    shared: bool = False                  # its drive is the one of the normal folder
    looked: bool = False                  # False: nobody asked yet
    empty: bool = False                   # it was read, and there is nothing in its index
    clips: list = field(default_factory=list)       # FSC-0133: what list_clips says of it, each with its ``root``: to be copied, not changed
    bare: bool = False                    # … there is none, and that is certain


class Others:
    """What is known of the folders beside the normal one. Their drive may sleep, then it takes seconds to answer: only the thread in here
    asks it. The window and the recorder take what was seen last, and what they want done there waits until the drive is awake (``wake``).
    ``spots()``: ((Spot, role), …) of now; ``find(spot)``: its folder or None; ``main()``: the normal folder; ``told()``: something is new;
    ``clips()``: as ``spots`` with Root.clips."""

    def __init__(self, spots, find, main, told, clips=tuple):
        self._spots, self._find, self._main, self._told, self._clips = spots, find, main, told, clips
        self._seen, self._jobs, self._now, self._thread = {}, collections.deque(), None, None
        self._fresh = {}                  # {place: when its drive answered} (``fresh``)
        self._lock = threading.Lock()

    def _all(self) -> list:
        """[(Spot, role, Root.clips)], each place once."""
        clips = {spot.place: (spot, role) for spot, role in self._clips()}
        return [(spot, role, clips.pop(spot.place, ("", ""))[1]) for spot, role in self._spots()] + [(spot, "", role) for spot, role in clips.values()]

    def seen(self) -> list:
        """A ``Seen`` for each of them that holds recordings, each folder once."""
        return [one for one in self._known() if one.root.role]

    def clips(self) -> list:
        """… that holds clips, the one for new ones first."""
        return sorted((one for one in self.every() if one.root.clips), key=lambda one: one.root.clips != CLIPS)

    def every(self) -> list:
        """… and for all of them."""
        return self.seen() + [one for one in self._known() if not one.root.role]

    def fresh(self) -> list:
        """… with clips whose drive answered a moment ago: it is awake. Each once."""
        with self._lock:
            when, self._fresh = self._fresh, {}
        return [one for one in self.clips() if time.monotonic() - when.get(one.root.place, float("-inf")) < AWAKE_S]

    def _known(self) -> list:
        out, folders = [], {os.path.normcase(self._main() or "")}
        for spot, role, clips in self._all():
            one = self._seen.get(spot.place) or Seen(Root(None, spot.place, role, clips))
            if (one.root.role, one.root.clips) != (role, clips):
                one = replace(one, root=replace(one.root, role=role, clips=clips))
            if one.root.folder is None or os.path.normcase(one.root.folder) not in folders:
                folders.add(os.path.normcase(one.root.folder or ""))
                out.append(one)
        return out

    def look(self):
        """All of them anew."""
        with self._lock:
            if any(then is None for _places, then in self._jobs):
                return
        self._do(None, None)

    def wake(self, places, then):
        """``places`` anew, then ``then()``, from the thread in here or from the one that calls ``give_up``."""
        self._do(tuple(places), then)

    def _do(self, places, then):
        with self._lock:
            self._jobs.append((places, then))
            if self._thread is not None:
                return
            self._thread = threading.Thread(target=self._run, daemon=True, name="other-folders")
        self._thread.start()

    def _run(self):
        while True:
            with self._lock:
                if self._thread is not threading.current_thread():        # given up: another one goes on
                    return
                if not self._jobs:
                    self._thread = None
                    return
                job = self._jobs.popleft()
                self._now = time.monotonic(), job
            try:
                self._look(job[0])
            except Exception:
                log.exception("Weitere Aufnahme-Ordner")
            with self._lock:
                mine = self._now is not None and self._now[1] is job
                if mine:
                    self._now = None
            if mine and job[1] is not None:
                try:
                    job[1]()
                except Exception:                                         # the next one waits for this thread
                    log.exception("Weitere Aufnahme-Ordner")

    def _look(self, places):
        new, main = False, self._main()
        for spot, role, clips in self._all():
            if places is not None and spot.place not in places:
                continue
            old = self._seen.get(spot.place)
            one = self._ask(spot, role, main, old, clips)
            new = new or old is None or one != old
            self._seen = {**self._seen, spot.place: one}
            if one.root.folder:
                with self._lock:
                    self._fresh[spot.place] = time.monotonic()
        if new:
            self._told()

    def _ask(self, spot, role, main, old, for_clips="") -> Seen:
        folder = self._find(spot)
        root = Root(folder, spot.place, role, for_clips)
        if folder is None:
            return Seen(root, looked=True)
        clips, bare = list_clips(clips_dir(folder), load_index(main) if main else []) if for_clips else [], False
        for c in clips:
            c.root = root
        if for_clips and not clips:
            try:
                bare = not any(os.path.isfile(os.path.join(clips_dir(folder), c.file)) for c in load_clips(clips_dir(folder), strict=True)) and \
                    not any(n.endswith(PART_EXT) for n in os.listdir(clips_dir(folder)))         # (one may be written just now)
            except OSError as e:
                bare = isinstance(e, FileNotFoundError) and os.path.isdir(folder)
        if not role:
            return Seen(root, looked=True, clips=clips, bare=bare)
        try:
            st = os.stat(os.path.join(folder, INDEX))
            stamp = root, st.st_mtime_ns, st.st_size
        except OSError:
            stamp = None
        empty = False
        if old is not None and stamp is not None and old.stamp == stamp:
            recs, empty = old.recs, old.empty
        else:
            try:
                recs = load(root, strict=True)
                empty = not recs and (stamp is None or not stamp[2])          # (what cannot be read as an entry is something, too)
            except (OSError, ValueError):                    # locked: those of before, asked again the next time
                recs, stamp = old.recs if old is not None and old.root == root else [], None
        there = [os.path.exists(path_of(r, None) or "") for r in recs]
        if any(getattr(r, "there", True) != now for r, now in zip(recs, there)):
            recs = list(recs)                                # another list: who keeps something for the old one sees it
            for r, now in zip(recs, there):
                r.there = now
        return Seen(root, recs, stamp, replace(space(folder, recs), t=0.0), bool(main) and one_drive(main, folder), True, empty, clips, bare)

    def give_up(self):
        """A drive that hangs: its folder counts as away, and who waits for it is told so. The thread may come back later."""
        with self._lock:
            if self._now is None or time.monotonic() - self._now[0] < HANGS_S:
                return
            jobs, self._now, self._thread = [self._now[1], *self._jobs], None, None
            self._jobs.clear()
            places = {p for one, _then in jobs for p in one or ()} or {s.place for s, *_roles in self._all()}
            self._seen = {**self._seen, **{s.place: Seen(Root(None, s.place, *roles), looked=True) for s, *roles in self._all() if s.place in places}}
        log.info("Ein weiterer Aufnahme-Ordner antwortet nicht")
        self._told()
        for _places, then in jobs:
            if then is not None:
                then()
