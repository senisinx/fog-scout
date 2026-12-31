"""FSC-0132: a recording onto another drive – copied, read back from the disk and compared. Everything here ends in part files
(``fsops.tmp_name``) beside the place they are for: no name is given, no index written, no recording deleted, that is the recorder's
(obsrec). A copy can be stopped between two blocks, and what it made so far goes. No Qt."""
from __future__ import annotations

import hashlib
import logging
import mmap
import os
import re
import sys
import threading
import time
from dataclasses import dataclass

from . import fsops

log = logging.getLogger(__name__)

BLOCK = 4 << 20                       # read, written, and looked whether to stop
SYNC_EVERY = 64 << 20                 # so much at most waits in Windows' memory: a stop is not held up by a slow drive, nor the game
PART_RE = re.compile(r"\..+\.(\d+)\.[0-9a-f]{8}" + re.escape(fsops.TMP_SUFFIX))
FILE_FLAG_NO_BUFFERING, FILE_FLAG_SEQUENTIAL_SCAN = 0x20000000, 0x08000000
THREAD_MODE_BACKGROUND_BEGIN = 0x10000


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
        return Part(part, name, size, sha.hexdigest(), fsops.identity(before))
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


def sweep(folder: str) -> int:
    """Part files nobody works on any more, only of our own pattern: what this start of the program could not take away, and those of
    another one once nothing was written to them for STALE_TMP_S. Not while a copy runs. How many went."""
    gone = 0
    try:
        names = os.listdir(folder)
    except OSError:
        return 0
    for name in names:
        m, path = PART_RE.fullmatch(name), os.path.join(folder, name)
        try:
            if m and (int(m[1]) == os.getpid() or time.time() - _written(path) > fsops.STALE_TMP_S):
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
