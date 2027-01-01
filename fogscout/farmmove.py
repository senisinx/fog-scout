"""FSC-0132: a farming round on its way into the folder chosen for them, on another drive too, and back. It is copied into part files
(``fsops.tmp_name``), read back from the disk and compared; then the copy gets its name and its entry, and only a while later the original
goes. An entry of a recording stands in an index at every moment, and its video is there: whatever happens in between, the next look goes on
from what the entry says (recroots.Move).

``copy``/``same``/``sweep`` and ``Mover`` (the thread that does the long part) write no index and delete nothing but their own part files.
``Moves`` is the recorder's: on its thread only, never while a round runs. No Qt."""
from __future__ import annotations

import collections
import functools
import hashlib
import logging
import mmap
import os
import re
import shutil
import sys
import threading
import time
from dataclasses import dataclass, replace

from . import filekey, fsops, recroots
from .i18n import N_, _
from .recindex import RESERVE, _used_now, adopted, load_index, own_files, prune, save_index, shared_files, used_bytes

log = logging.getLogger(__name__)

BLOCK = 4 << 20                       # read, written, and looked whether to stop
SYNC_EVERY = 64 << 20                 # so much at most waits in Windows' memory: a stop is not held up by a slow drive, nor the game
PART_RE = re.compile(r"\..+\.(\d+)\.[0-9a-f]{8}" + re.escape(fsops.TMP_SUFFIX))
SECTOR = 4096                         # … or a part of that, on every drive
FILE_FLAG_NO_BUFFERING, FILE_FLAG_SEQUENTIAL_SCAN = 0x20000000, 0x08000000
THREAD_MODE_BACKGROUND_BEGIN = 0x10000
RETRY_S = 60.0                        # what cannot be done now (in use, locked, an error) is tried again after this long
FULL_RETRY_S = 600.0                  # … no room for it: its drive is not kept awake for that
SETTLE_S = 60.0                       # the original stays at least that long beside its copy
TRIES = 3                             # copies that failed, then it is said and nothing more is copied until the next start
WAIT = {"step": "wait"}
AWAY = N_("Farming-Laufwerk nicht angeschlossen – Farming-Runden bleiben so lange im normalen Aufnahmeordner und werden später verschoben.")
FULL = N_("Kein Platz auf dem Farming-Laufwerk – {file} bleibt vorerst im normalen Aufnahmeordner.")
FULL_BACK = N_("Kein Platz im normalen Aufnahmeordner – {file} bleibt vorerst im Farming-Ordner.")
BIG = N_("{file} ist zu gross für das Farming-Laufwerk (FAT32: höchstens 4 GB je Datei) und bleibt, wo sie ist.")
FAILED = N_("{file} liess sich nicht verschieben und bleibt, wo sie ist. Fog Scout versucht es nach dem nächsten Start wieder.")


class Stopped(Exception):
    """Asked to: nothing is left of it, and it counts as no try."""


class Damaged(OSError):
    """What the drive gives back is not what was written, or the recording changed meanwhile."""


@dataclass(frozen=True)
class Part:
    """One file that lies there in full, under a name of its own."""
    path: str
    name: str                         # what it is a copy of, as the index names it
    size: int
    sha256: str
    ident: str                        # which file that was (fsops.identity)
    there: str                        # … and which one was read back


def _which(path: str) -> str:
    try:
        return fsops.identity(os.stat(path))
    except OSError:
        return ""


def copy(folder: str, names, target: str, stop) -> list:
    """The files ``names`` of the recordings folder ``folder`` as ``Part``s in the folder ``target``, each read back. All of them or none:
    OSError (Damaged), Stopped. ``stop()`` true = no further."""
    parts = []
    try:
        for name in names:
            parts.append(_copy(folder, name, target, stop))
        return parts
    except BaseException:
        for part in parts:
            drop(target, part.path)
        raise


def _copy(folder, name, target, stop) -> Part:
    path = fsops.rel_path(folder, name)
    if not path:
        raise fsops.NotInside(1, "not a name of an index")
    part, sha, size = fsops.tmp_name(os.path.join(target, os.path.basename(path))), hashlib.sha256(), 0
    try:
        with fsops.open_inside(folder, path) as src:
            before = os.fstat(src.fileno())
            fd = os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o644)
            with os.fdopen(fd, "wb", buffering=0) as out:
                synced = 0
                while True:
                    _go_on(stop)
                    block = src.read(BLOCK)
                    if not block:
                        break
                    sha.update(block)
                    view = memoryview(block)
                    while view:
                        view = view[out.write(view):]
                    size += len(block)
                    if size - synced >= SYNC_EVERY:
                        os.fsync(out.fileno())
                        synced = size
                os.fsync(out.fileno())
            if size != before.st_size or fsops.identity(os.fstat(src.fileno())) != fsops.identity(before):
                raise Damaged(5, "the recording changed meanwhile")
        os.utime(part, ns=(before.st_atime_ns, before.st_mtime_ns))       # the start of a round without an entry is told by it
        if not same(part, size, sha.hexdigest(), stop):
            raise Damaged(5, "the copy is not the same")
        return Part(part, name, size, sha.hexdigest(), fsops.identity(before), fsops.identity(os.stat(part)))
    except BaseException:
        drop(target, part)
        raise


def same(path: str, size: int, sha256: str, stop) -> bool:
    """The file ``path`` has this content – read from the drive itself, not from what Windows still has of it in memory."""
    if os.path.getsize(path) != size:
        return False
    sha = hashlib.sha256()
    for block in _from_disk(path):
        _go_on(stop)
        sha.update(block)
    return sha.hexdigest() == sha256


def drop(folder: str, part: str):
    """A part file goes. When that does not work (its drive is away) ``sweep`` takes it."""
    try:
        fsops.delete_inside(folder, part)
    except OSError:
        pass


def sweep(folder: str, ours=True) -> int:
    """Part files nobody works on any more, only of our own pattern: what this start of the program could not take away (``ours``), and those of
    another one once nothing was written to them for STALE_TMP_S. Not while a copy runs. How many went."""
    gone = 0
    try:
        names = os.listdir(folder)
    except OSError:
        return 0
    for name in names:
        m, path = PART_RE.fullmatch(name), os.path.join(folder, name)
        try:
            if m and (ours and int(m[1]) == os.getpid() or time.time() - _written(path) > fsops.STALE_TMP_S):
                fsops.delete_inside(folder, path)
                gone += 1
        except OSError:
            pass
    return gone


def _written(path) -> float:
    """A finished part has the time of its recording; when it was made says how old it is then."""
    st = os.stat(path)
    return max(st.st_mtime, getattr(st, "st_birthtime", st.st_ctime))


def _go_on(stop):
    if stop():
        raise Stopped()


def _from_disk(path: str):
    """The blocks of the file. Where its drive does not know that way of reading: the usual one."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateFileW.argtypes = (wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE)
        k.CreateFileW.restype = wintypes.HANDLE
        k.ReadFile.argtypes = (wintypes.HANDLE, wintypes.LPVOID, wintypes.DWORD, wintypes.LPVOID, wintypes.LPVOID)
        k.CloseHandle.argtypes = (wintypes.HANDLE,)
        h = k.CreateFileW(path, fsops.GENERIC_READ, 0x7, None, fsops.OPEN_EXISTING, FILE_FLAG_NO_BUFFERING | FILE_FLAG_SEQUENTIAL_SCAN, None)
        if h not in (None, wintypes.HANDLE(-1).value):
            done = 0
            try:
                with mmap.mmap(-1, BLOCK) as buf:                 # begins on a page, as that way of reading wants it
                    at, n = (ctypes.c_char * BLOCK).from_buffer(buf), wintypes.DWORD()
                    try:
                        while k.ReadFile(h, at, BLOCK, ctypes.byref(n), None):
                            if not n.value:
                                return
                            done += n.value
                            yield buf[:n.value]
                            if n.value % SECTOR:                  # the end: FAT refuses to read on from within a sector
                                return
                        err = ctypes.get_last_error()
                    finally:
                        del at
            finally:
                k.CloseHandle(h)
            if done or err not in fsops.UNSUPPORTED_ERRORS:
                if err == 38:                                     # ERROR_HANDLE_EOF
                    return
                raise ctypes.WinError(err)
        elif ctypes.get_last_error() not in fsops.UNSUPPORTED_ERRORS:
            raise ctypes.WinError(ctypes.get_last_error())
    with open(path, "rb", buffering=0) as fh:
        while block := fh.read(BLOCK):
            yield block


class Mover:
    """One copy at a time, on a thread of its own that Windows lets wait behind everything else. ``done(key, result)``, from that
    thread: what the work gave, or its exception."""

    def __init__(self, done):
        self._done, self._stop, self._thread, self.key = done, threading.Event(), None, None

    @property
    def busy(self) -> bool:
        """Also while a drive hangs that was asked to stop: the next one waits for it."""
        return self._thread is not None and self._thread.is_alive()

    def start(self, key, work) -> bool:
        """``work(stop)`` – ``copy`` or ``same``. False: one is under way."""
        if self.busy:
            return False
        self._stop, self.key = threading.Event(), key
        self._thread = threading.Thread(target=self._run, args=(key, work, self._stop.is_set), daemon=True, name="farming-move")
        self._thread.start()
        return True

    def stop(self):
        """A round begins, the program ends, or it is not wanted any more. Does not wait."""
        self._stop.set()

    def _run(self, key, work, stop):
        _in_background()
        try:
            result = work(stop)
        except Stopped as e:
            result = e
        except Exception as e:
            log.info("Aufnahme kopieren: %s", type(e).__name__)           # never its text: that has the path
            result = e
        self._done(key, result)


def _in_background():
    """This thread's work, on the drives too, comes after that of every other program."""
    if sys.platform == "win32":
        import ctypes
        k = ctypes.WinDLL("kernel32")
        k.GetCurrentThread.restype = ctypes.c_void_p
        k.SetThreadPriority.argtypes = (ctypes.c_void_p, ctypes.c_int)
        k.SetThreadPriority(k.GetCurrentThread(), THREAD_MODE_BACKGROUND_BEGIN)


# ------------------------------------------------------------------ the recorder's part
@dataclass
class _Job:
    """One entry, read anew, and where it goes; the folders are there."""
    key: tuple
    src: str
    at: str                           # filekey.place_at of it
    recs: list
    hit: object
    move: recroots.Move
    to: str
    dst: str
    dst_at: str


class Moves:
    """``rec``: the recorder. ``step`` with every idle step, ``run`` once the drives are awake, ``done`` when the thread is. A key is
    (place, start, index name) of the entry where the round lies now. clipmove.ClipMoves does the same for clips."""
    word = "move"                     # its command; with a "d" the one of its thread
    AWAY, FAILED = AWAY, FAILED

    def __init__(self, rec):
        self.rec, self.mover = rec, Mover(lambda key, result: rec.cmds.put((self.word + "d", (key, result))))
        self.held = {}                # (place, name) of a copy whose original is there still -> the original's key; no cleaning up
        self._due, self._later = 0.0, {}
        self._tries, self._errors, self._said = 0, collections.Counter(), set()
        self._ready, self._sure, self._compared, self._to = None, {}, {}, ""
        self._home = None             # where they went when _next looked last
        self._read = {}               # key in _sure -> {name of a copy: the file that was read back (fsops.identity)}

    def poke(self, key=None):
        """Something is new: look again with the next idle step."""
        self._due = 0.0
        self._later.pop(key, None)

    def _rest(self) -> bool:
        r = self.rec
        return r._at_rest and r._trial is None and not r._leaving.is_set()

    @property
    def home(self) -> str:
        """The place farming rounds go to, "" = they stay in the normal folder."""
        return self.rec.cfg.farming.place if self.rec.cfg.farming_sub else ""

    def mark(self, r, place, on) -> bool:
        """The round ``r`` in ``place`` became a farming round, or none any more: does it wait now for its way into another folder?
        One that is copied for the other answer is left."""
        move = recroots.move_of(r)
        if move is not None and move.files:                       # the copy learns it before the original goes (_finish)
            return True
        r.extra.pop("move", None)
        if (self.home if on else "") if place == self.rec.place else not on:
            r.extra["move"] = dict(WAIT)
        if self.mover.key == (place, r.t, r.file):
            self.mover.stop()
        self.poke((place, r.t, r.file))
        return "move" in r.extra

    # ---------------------------------------------------------- which one is next
    def scan(self) -> list:
        """[(key, its Move)] of all entries on their way. In a normal folder without another one for farming rounds none waits any more:
        a later choice does not mean them."""
        r = self.rec
        folder, found = r.folder(), []
        recs = load_index(folder, strict=True) if folder else []
        waits = [x for x in recs if (m := recroots.move_of(x)) is not None and not m.files]
        if waits and not self.home:
            at = filekey.place_at(folder)
            for x in waits:
                del x.extra["move"]
            r._still_there(folder, at)
            save_index(folder, recs)
        for place, rows in [(r.place, recs)] + [(one.root.place, one.recs) for one in r.others.seen() if one.root.folder]:
            found += [((place, x.t, x.file), m, x, rows) for x in rows if (m := recroots.move_of(x)) is not None]
        self.held = {(m.to, m.files[0][1]): key for key, m, _x, _rows in found if m.files}
        return found

    def _seen(self):
        return self.rec.others.seen()

    def _next(self, now):
        """(key, places that have to be awake), None = none now."""
        r, best, soon = self.rec, None, float("inf")
        if self.home != self._home:                               # another one: what failed with the one before says nothing about it
            self._home, self._tries = self.home, 0
            self._errors.clear()
            self._later.clear()
            self._said -= {BIG, self.FAILED, FULL}
        there = {one.root.place: one for one in self._seen()}
        for key, m, x, rows in self.scan():
            place = key[0]
            to = m.to or (self.home if place == r.place else r.place)
            one, folder = there.get(to), r.folder_of(place)
            if to != r.place and one is not None:
                if one.root.folder:
                    self._said.discard(self.AWAY)
                elif one.looked and not m.files:
                    self._tell(self.AWAY)
            if not folder or not (r.folder() if to == r.place else one is not None and one.root.folder) or (place, x.file) in self.held:
                continue
            if not m.files and self._tries >= TRIES:
                continue
            if key in self._sure and m.files:
                self._later[key] = max(self._later.get(key, 0.0), self._sure[key] + SETTLE_S)
            blocked = self._later.get(key, 0.0) <= now and self._blocked(folder, place, rows, x)
            if blocked:
                self._later[key] = now + RETRY_S
            if blocked or self._later.get(key, 0.0) > now:
                soon = min(soon, self._later[key])
            elif best is None or self._rank(key, m) < best[0]:
                best = self._rank(key, m), key, [place, to]
        self._due = now + RETRY_S if best else soon
        return best and best[1:]

    def _rank(self, key, m):
        return not m.files, self._errors[key], key[1]

    def _blocked(self, folder, at, recs, x) -> bool:
        """The recording is in use, its link is on its way to the entry here, or another entry has the same video."""
        r = self.rec
        mine = {os.path.normcase(os.path.abspath(p)) for n in (x.file, x.pre) if n and (p := fsops.rel_path(folder, n))}
        return r._unsettled(folder, at) or r.link_due(x.file, at) or bool(mine & shared_files(folder, recs, [x])) \
            or _used_now(folder, r._used(folder, at=at))(x)

    def step(self):
        now = time.monotonic()
        if now < self._due or self.mover.busy or not self._rest() or self.rec._protected is None:
            return
        self._due = now + RETRY_S
        try:
            job = (self._ready[0], [self._ready[0][0], self._to]) if self._ready else self._next(now)
        except OSError as e:
            log.info("Farming-Runden später verschieben: %s", type(e).__name__)
            return
        if job:
            self.rec._go(self.word, job[0], job[1])

    # ---------------------------------------------------------- the drives are awake
    def run(self, key):
        if self.mover.busy or not self._rest() or self._ready and self._ready[0] != key:
            return                                                # the next idle step at rest
        parts, self._ready = self._ready and self._ready[1], None
        try:
            job = self._job(key)
            if job is None or parts and job.to != self._to:           # (another folder was chosen meanwhile)
                self._drop(parts)
                self._compared.pop(key, None)                         # its drive went: what was found there says nothing any more
                self._wait(key)
            elif parts is not None:
                self._name(job, parts)
            elif not job.move.files:
                self._begin(job)
            elif job.move.renamed:
                self._rename(job)
            else:
                self._finish(job)
        except OSError as e:                                      # an index is locked, a drive went: the entry says where to go on
            log.info("Farming-Runde später verschieben: %s", type(e).__name__)
            self._drop(parts)
            self._wait(key)

    def _job(self, key) -> _Job | None:
        r, (place, t, file) = self.rec, key
        src = r.folder_of(place, fresh=True)
        if src is None:
            return None
        recs = load_index(src, strict=True)
        hit = r._entry_of(recs, t, file)
        move = recroots.move_of(hit) if hit is not None else None
        to = "" if move is None else move.to or (self.home if place == r.place else r.place)
        dst = r.folder_of(to, fresh=True) if to else None
        return _Job(key, src, filekey.place_at(src), recs, hit, move, to, dst, filekey.place_at(dst)) if dst else None

    def _wait(self, key, s=None):
        self._later[key] = time.monotonic() + (RETRY_S if s is None else s)
        self._due = 0.0

    def _tell(self, what, **names):
        if what not in self._said:
            self._said.add(what)
            self.rec._warn(_(what, **names))

    def _begin(self, job):
        hit, back = job.hit, job.to == self.rec.place
        names = [n for n, ours in own_files(hit) if ours and (p := fsops.rel_path(job.src, n)) and os.path.isfile(p)]
        if hit.file not in names or self._blocked(job.src, job.at, job.recs, hit):
            self._wait(job.key, None if hit.file in names else float("inf"))
            return
        sizes, name = [os.path.getsize(fsops.rel_path(job.src, n)) for n in names], os.path.basename(hit.file)
        most = fsops.biggest_file(job.dst)
        if most and max(sizes) > most:
            self._tell(BIG, file=name)
            self._wait(job.key, float("inf"))
        elif recroots.one_drive(job.src, job.dst):
            self._note(job, [(n, new, size, "", fsops.identity(os.stat(fsops.rel_path(job.src, n))))
                             for (n, new), size in zip(self._names(job, names).items(), sizes)], renamed=True)
            self._rename(job)
        elif not self._room(job, sum(sizes) + RESERVE):
            self._tell(FULL_BACK if back else FULL, file=name)
            self._wait(job.key, FULL_RETRY_S)
        else:
            self._said -= {FULL_BACK if back else FULL}
            self.sweep(job.dst)
            self._to = job.to
            self.mover.start(job.key, lambda stop: copy(job.src, names, job.dst, lambda: stop() or not self._rest()))

    def _room(self, job, need) -> bool:
        """``need`` bytes free there. In the folder for farming rounds older ones go for it as for any new round, if that is enough; for
        a way back nothing is deleted."""
        r, free = self.rec, shutil.disk_usage(job.dst).free
        if free >= need or job.to != self.home or not r.cfg.on:
            return free >= need
        recs = load_index(job.dst, strict=True)
        if free + used_bytes([x for x in recs if not x.keep and not adopted(x)]) < need:
            return False
        left, deleted = r._clean(functools.partial(prune, reserve=need), job.dst, recs, 0, job.dst_at,
                                 r._used(job.dst, r._filed_last(job.dst, recs), job.dst_at))
        if deleted:
            r._post("deleted", files=deleted)
        if len(left) != len(recs):
            r._still_there(job.dst, job.dst_at)
            save_index(job.dst, left)
        return shutil.disk_usage(job.dst).free >= need

    def sweep(self, folder):
        if not self.mover.busy and not self._ready:
            sweep(folder)

    def _drop(self, parts):
        for p in parts or ():
            drop(os.path.dirname(p.path), p.path)

    # ---------------------------------------------------------- the thread is done
    def done(self, key, result):
        self.poke()
        if isinstance(result, Stopped):
            return
        if isinstance(result, Exception):
            self._failed(key)
        elif isinstance(result, dict):
            self._compared[key] = result
            self.run(key)
        else:
            self._ready = key, result
            self.run(key)

    def _failed(self, key):
        """A copy that could not be made. With one of the drives away it is no try."""
        r = self.rec
        self._wait(key)
        if any((folder := r.folder_of(p, fresh=True)) is None or not os.path.isdir(folder) for p in (key[0], self._to)):
            r.others.look()
            return
        self._tries += 1
        self._errors[key] += 1
        if self._tries >= TRIES:
            self._tell(self.FAILED, file=os.path.basename(key[2]))

    # ---------------------------------------------------------- names and entries
    def _names(self, job, names) -> dict:
        """{index name here: its name there}, all of them free; inputs and events are called after their video, as the editor looks for
        them."""
        def norm(name):
            return os.path.normcase(name.replace("\\", "/"))
        # an entry whose file is gone keeps its name: the copy would be taken for that one
        listed = {norm(n) for x in load_index(job.dst, strict=True) for n in (x.file, x.pre, x.inputs, x.events) if n}

        def other(name):
            (stem, ext), new, n = os.path.splitext(name), self.rec._unique(job.dst, name), 2
            while norm(new) in listed:
                new = self.rec._unique(job.dst, f"{stem} ({n}){ext}")
                n += 1
            return new
        video, taken = job.hit.file, True
        first = base = os.path.basename(video)
        n = 2
        while taken:
            out = {name: base + os.path.basename(name)[len(first):] if name != video and os.path.basename(name).startswith(first)
                   else base if name == video else other(os.path.basename(name)) for name in names}
            taken = any(norm(new) in listed or os.path.lexists(os.path.join(job.dst, new)) for new in out.values()) or len(set(out.values())) < len(out)
            base = "{0} ({2}){1}".format(*os.path.splitext(first), n)
            n += 1
        return out

    def _note(self, job, files, renamed=False):
        """What is about to happen, into the entry: from now on the next start could go on with it."""
        job.hit.extra["move"] = {"step": "there", "to": job.to, "files": [list(f) for f in files], "renamed": renamed,
                                 "was": {"keep": job.hit.keep, "farming": job.hit.farming}}
        job.move = recroots.move_of(job.hit)
        self.rec._still_there(job.src, job.at)
        save_index(job.src, job.recs)
        self.held[(job.to, files[0][1])] = job.key

    def _forget(self, job):
        """Back to the beginning: the round waits here."""
        self.held.pop((job.to, job.move.files[0][1]), None)
        self._sure.pop(job.key, None)
        job.hit.extra["move"] = dict(WAIT)
        self.rec._still_there(job.src, job.at)
        save_index(job.src, job.recs)

    def _enter(self, job):
        """The entry of the copy, once; it learns what became of the one here since it was made."""
        r, hit, new = self.rec, job.hit, {f[0]: f[1] for f in job.move.files}
        recs = load_index(job.dst, strict=True)
        there = next((x for x in recs if x.file == new[hit.file] and x.t == hit.t), None)
        before = there and (there.keep, there.farming, there.yt)
        if there is None:
            there = replace(hit, extra={k: v for k, v in hit.extra.items() if k != "move"}, **{k: new.get(getattr(hit, k), "") for k in
                                                                                             ("file", "pre", "inputs", "events")})
            recs.append(there)
            r._went = {w for w in r._went if w[1:] != (there.file, there.t)}      # it was here before, and is again
            for p, n in list(r._filed.items()):                     # still the one cleaning up never takes
                if n == hit.file and filekey.maybe_same(p, job.at):
                    r._filed[job.dst_at] = there.file
        there.yt = there.yt or hit.yt
        for k in ("keep", "farming"):
            if getattr(hit, k) is not job.move.was.get(k, getattr(hit, k)):
                setattr(there, k, getattr(hit, k))
                if k == "farming":
                    there.extra["move"] = dict(WAIT)                # it is on the wrong side by now
        if before != (there.keep, there.farming, there.yt):
            r._still_there(job.dst, job.dst_at)
            save_index(job.dst, recs)

    def _leave(self, job):
        """The entry here goes: the files are there."""
        r, hit = self.rec, job.hit
        self.held.pop((job.to, job.move.files[0][1]), None)
        self._sure.pop(job.key, None)
        r._went.add((job.at, hit.file, hit.t))
        job.recs.remove(hit)
        r._still_there(job.src, job.at)
        save_index(job.src, job.recs)
        r._others_clean = True                                      # the limit counts there now
        self._told(job)

    def _told(self, job):
        self.poke()
        self.rec._post("changed", what="move", t=job.hit.t, file=job.hit.file)
        self.rec._look_at_space(force=True)
        self.rec._seen_anew(job.key[0], job.to)

    # ---------------------------------------------------------- the copy gets its name
    def _name(self, job, parts):
        def now(p):
            return fsops.identity(os.stat(fsops.rel_path(job.src, p.name)))
        if job.move.files or self._blocked(job.src, job.at, job.recs, job.hit) or any(now(p) != p.ident for p in parts):
            self._drop(parts)                                       # copied anew when it is free
            self._wait(job.key)
            return
        if any(_which(p.path) != p.there for p in parts):           # somebody was at it – or this drive tells it otherwise each time
            self._drop(parts)
            self._failed(job.key)                                   # … so not for ever
            return
        names = self._names(job, [p.name for p in parts])
        self._note(job, [(p.name, names[p.name], p.size, p.sha256, p.ident) for p in parts])
        placed, lie = [], {}
        try:
            for p in reversed(parts):                               # the video last
                path = os.path.join(job.dst, names[p.name])
                fsops.create_exclusive(p.path, path)
                placed.append((path, fsops.identity(os.stat(path))))
                with open(path, "r+b") as fh:                       # its name is on the drive, too
                    os.fsync(fh.fileno())
                lie[names[p.name]] = fsops.identity(os.stat(path))
        except OSError:
            self._drop(parts)
            for path, ident in placed:
                try:
                    fsops.delete_inside(job.dst, path, ident)
                except OSError:
                    pass
            self._failed(job.key)                                   # the next look finds no copy (_anew)
            return
        self._sure[job.key], self._read[job.key] = time.monotonic(), lie
        self._enter(job)
        self._told(job)

    def _compare(self, dst, files, stop) -> dict:
        """{name there: its identity, "" = another content, None = not there}."""
        out = {}
        for _name, new, size, sha, _ident in files:
            path = fsops.rel_path(dst, new)
            try:
                ident = fsops.identity(os.stat(path or ""))
                out[new] = ident if same(path, size, sha, stop) else ""
            except FileNotFoundError:
                if not os.path.isdir(dst):                          # the drive went, not the copy
                    raise
                out[new] = None
        return out

    # ---------------------------------------------------------- the original goes
    def _finish(self, job):
        r, key, files = self.rec, job.key, job.move.files
        found = self._compared.pop(key, None)
        if found is not None:
            if not all(found.values()):
                self._anew(job, found)
                return
            self._sure[key], self._read[key] = time.monotonic() - SETTLE_S, found

        def lies(f):
            path = fsops.rel_path(job.dst, f[1])
            return bool(path) and os.path.isfile(path) and fsops.identity(os.stat(path)) == self._read[key].get(f[1])
        if key not in self._sure or not all(map(lies, files)):      # of an earlier start, or somebody was at it: read in full once more
            self._sure.pop(key, None)
            self._to = job.to
            self.mover.start(key, lambda stop: self._compare(job.dst, files, lambda: stop() or not self._rest()))
            return
        self._enter(job)
        if self._blocked(job.src, job.at, job.recs, job.hit):
            self._wait(key)
            return
        it = self._claimed(job)
        ours = {n for n, own in own_files(it) if own}
        rows = [(fsops.rel_path(job.src, f[0]), f[4]) for f in files if f[0] in ours]
        if any(p is None or os.path.lexists(p) and fsops.identity(os.stat(p)) != ident for p, ident in rows):
            self._stay(job)                                         # another file by now: both stay
            self._told(job)
            return
        if not r._claim(job.src, r._inside(job.src, job.at), it, _used_now(job.src, r._used(job.src, at=job.at))):
            self._wait(key)
            return
        try:
            for path, ident in reversed(rows):                      # the video last: its entry is the way to the others
                r._still_there(job.src, job.at)
                r._still_there(job.dst, job.dst_at)
                try:
                    fsops.delete_inside(job.src, path, ident)
                except FileNotFoundError:
                    pass
        finally:
            r._by_hand_done()
        self._leave(job)

    def _claimed(self, job):
        return job.hit

    def _stay(self, job):
        del job.hit.extra["move"]
        self.rec._still_there(job.src, job.at)
        save_index(job.src, job.recs)

    def _unenter(self, job):
        recs = load_index(job.dst, strict=True)
        left = [x for x in recs if (x.file, x.t) != (job.move.files[0][1], job.hit.t)]
        if len(left) < len(recs):
            self.rec._still_there(job.dst, job.dst_at)
            save_index(job.dst, left)

    def _anew(self, job, found):
        """The copy is not what it should be. As long as the original is there, it is made once more, and what was good of it goes."""
        def here(f):
            path = fsops.rel_path(job.src, f[0])
            return bool(path) and os.path.isfile(path) and fsops.identity(os.stat(path)) == f[4]
        files = job.move.files
        if not here(files[0]):
            if found[files[0][1]] is not None:                      # all there is
                self._enter(job)
                self._leave(job)
            else:
                self._wait(job.key, float("inf"))
            return
        for f in files:
            if found[f[1]] and here(f):
                fsops.delete_inside(job.dst, fsops.rel_path(job.dst, f[1]), found[f[1]])
        self._unenter(job)
        self._forget(job)
        self._told(job)
        if "" in found.values():
            self._to = job.to
            self._failed(job.key)

    # ---------------------------------------------------------- on one drive
    def _rename(self, job):
        """Entry, names, the entry here; begun once more it goes on where it was."""
        self._enter(job)
        rows = [(fsops.rel_path(job.src, f[0]), fsops.rel_path(job.dst, f[1]), f[4]) for f in job.move.files]
        try:
            for a, b, ident in reversed(rows):                      # the video last
                if a and b and os.path.lexists(a):
                    if fsops.identity(os.stat(a)) != ident:
                        raise Damaged(5, "another file by now")
                    fsops.create_exclusive(a, b)
        except OSError as e:
            for a, b, ident in rows:
                try:
                    if not os.path.lexists(a) and fsops.identity(os.stat(b)) == ident:
                        fsops.create_exclusive(b, a)
                except OSError:
                    pass
            recs = load_index(job.dst, strict=True)
            self.rec._still_there(job.dst, job.dst_at)
            save_index(job.dst, [x for x in recs if (x.file, x.t) != (job.move.files[0][1], job.hit.t)])
            self._forget(job)
            if isinstance(e, PermissionError):                      # somebody has it open
                self._wait(job.key)
            else:
                self._to = job.to
                self._failed(job.key)
            return
        self._leave(job)

    def deleted(self, place, name):
        """The user deleted the copy: the round is meant, so its original goes too."""
        key = self.held.pop((place or self.rec.place, name), None)
        if key is not None:
            where = "" if key[0] == self.rec.place else key[0]
            self.rec._go("delete", (key[1], key[2], None, where, True), [where])
