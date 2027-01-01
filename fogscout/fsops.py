"""1.18.1 (Implementierungsplan Fassung 6, 3.7/3.8): the only file operations the editor's project saving uses – none
of them ever replaces an existing file. Checked on the platforms first (tests/test_fsprimitives.py, "Gate 0"):

* ``create_exclusive(src, dst)`` – a finished file takes a name nobody has yet: Windows ``os.rename`` (MoveFileExW
  without MOVEFILE_REPLACE_EXISTING, W2), Linux ``renameat2(RENAME_NOREPLACE)`` (L1). Anything else fails safely
  (``UnsupportedFS``) – there is no fallback that could overwrite.
* ``ExclusiveHandle`` – Windows: the file opened with share mode 0, so no other process can open it while it is held
  (W5/W17); it is read and hashed, renamed (FileRenameInfo, ReplaceIfExists = FALSE – W16/W18/W23) and deleted
  (FileDispositionInfo – W22) through that same handle. POSIX (tests/CI): the same interface without that protection.
* ``delete_verified`` – deletes only when the full SHA-256 and size are what the caller expects.

Pure standard library (os, ctypes, hashlib); nothing here knows about projects."""
from __future__ import annotations

import ctypes
import errno
import hashlib
import os
import re
import secrets
import sys
import threading
import time

WIN = sys.platform == "win32"
LINUX = sys.platform.startswith("linux")
TMP_SUFFIX = ".tmp"
STALE_TMP_S = 3600.0      # 1.38.5: a temp file of write_atomic this old was left by a hard stop – it goes

# Windows
GENERIC_READ, GENERIC_WRITE, DELETE = 0x80000000, 0x40000000, 0x00010000
OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL = 3, 0x80
FILE_RENAME_INFO_CLASS, FILE_DISPOSITION_INFO_CLASS = 3, 4
ERROR_SHARING_VIOLATION = 32
EXISTS_ERRORS = (80, 183)                     # ERROR_FILE_EXISTS, ERROR_ALREADY_EXISTS
UNSUPPORTED_ERRORS = (1, 50, 87)              # ERROR_INVALID_FUNCTION, ERROR_NOT_SUPPORTED, ERROR_INVALID_PARAMETER
# Linux
AT_FDCWD, RENAME_NOREPLACE = -100, 1
UNSUPPORTED_ERRNOS = {errno.EINVAL, errno.ENOSYS, getattr(errno, "EOPNOTSUPP", 95), getattr(errno, "ENOTSUP", 95)}


class UnsupportedFS(OSError):
    """This platform or file system cannot create/rename without the risk of replacing – the operation was not done."""


_SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.\-]+:")          # "file:", "http:", "concat:" – not "C:"
_DEVICES = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} | {f"{n}{i}" for n in ("COM", "LPT") for i in range(1, 10)}


def local_media_path(path, exts) -> bool:
    """1.38.57 (security review): a path from a file the program did not write itself (a project, a montage, its
    music) may name a local file only – never a network share (\\\\server\\…, //server/…: opening it sends the
    Windows login hash to that server), a device path (\\\\?\\, \\\\.\\), an URL or an ffmpeg protocol
    ("concat:", "http:") – and only one of ``exts`` (lower-case, with dot). Plain names and drive paths pass."""
    if not isinstance(path, str) or not path or "\0" in path or len(path) > 4096:
        return False
    p = path.strip()
    if p.startswith(("\\\\", "//", "\\/", "/\\")) or _SCHEME.match(p) or "://" in p:
        return False
    # 1.57.69 (deep review SEC-06, checked on Windows): "\??\UNC\server\share\x" is handed to the kernel as is – a
    # share again; ":" anywhere but after a drive letter is a stream ("C:\x.mp4:s") or an ffmpeg option string
    # ("subfile,,…:/…"); a reserved device name is no file
    if p.replace("/", "\\").startswith("\\??\\"):
        return False
    if ":" in (p[2:] if len(p) > 1 and p[1] == ":" and p[0].isascii() and p[0].isalpha() else p):
        return False
    stem = re.split(r"[\\/]", p)[-1].split(".")[0].rstrip(" ").upper()
    if stem in _DEVICES:
        return False
    return p.lower().endswith(tuple(exts))


def rel_path(folder: str, name: str) -> str | None:
    """Absolute path of a file named relative to ``folder`` (an index entry, a queued upload): a plain name or one
    inside one subfolder (``Farming/…``, ``Clips/…``), never outside ``folder`` – no absolute path, no drive, no
    ``..``, no NUL – None for anything else. Names use "/" on every system. (1.38.20: from obsrec, so ytupload can
    check its queue with the same rule without importing obsrec.)"""
    if not name or os.path.isabs(name) or name.startswith(("/", "\\")) or ":" in name or "\x00" in name:
        return None                                   # ":" = a drive letter; NUL: os.remove raises ValueError on it
    parts = [p for p in re.split(r"[\\/]", name) if p]
    if not parts or any(p in ("..", ".") for p in parts) or len(parts) > 2:
        return None
    return os.path.join(folder, *parts)


def identity(st) -> str:
    """Which file it is (os.stat_result): size, time of the last write and – FSC-0073, where the system says it (Windows) –
    when it was made: another file put in its place may have the first two in common. No file number: it is not certain
    that every file system keeps it."""
    born = getattr(st, "st_birthtime_ns", None)
    return f"{st.st_size}-{st.st_mtime_ns}" + (f"-{born}" if born else "")


def same_file(ident: str, now: str) -> bool:
    """``now`` (identity) is the file of ``ident`` – one noted without the time it was made is compared without."""
    return ident == now or (ident.count("-") == 1 and now.startswith(ident + "-"))


def is_link(path: str) -> bool:
    """1.55.4 (audit SEC-5): ``path`` itself is a symlink, a directory junction or any other reparse point (Windows) –
    a folder the elevated program must not write through (the same test as ``takeover._linked``). A missing path is
    no link (False); one that cannot be looked at counts as one (True)."""
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    except OSError:
        return True
    if os.path.islink(path) or (hasattr(os.path, "isjunction") and os.path.isjunction(path)):
        return True
    return bool(getattr(st, "st_file_attributes", 0) & 0x400)          # FILE_ATTRIBUTE_REPARSE_POINT


def linked_root(folder: str, levels: int = 1) -> bool:
    """Red-team audit RS-002: ``folder`` or one of its ``levels - 1`` parents is a link/junction (``is_link``). The
    caches below the data folder (``cache/<x>``: levels 2, ``corpus``/``backup``: 1) are pruned with administrator
    rights; ``delete_inside`` lets the folder itself be a link (the recordings folder may be one), so a cache folder
    a program of the user swapped for a junction would have its target pruned. Such a folder is not pruned."""
    path = os.path.abspath(folder)
    for _ in range(max(1, int(levels))):
        if is_link(path):
            return True
        path = os.path.dirname(path)
    return False


def with_ext(path: str, ext: str) -> str:
    """1.57.174 (audit): ``path`` with the ending ``ext``. Appended, it is another file than the one the save dialog
    asked about – one that exists already is not taken: "x.txt" → "x.txt.zip", there → "x.txt (2).zip"."""
    if path.lower().endswith(ext):
        return path
    out, n = path + ext, 2
    while os.path.lexists(out):
        out, n = f"{path} ({n}){ext}", n + 1
    return out


def plain_dir(folder: str, levels: int = 1) -> bool:
    """Code review 1.57.68 (CR-4): make ``folder`` and say whether the program may write into it – False when it or
    one of its ``levels - 1`` parents is a link/junction (``linked_root``), before or after making it. The caches
    below the data folder were only *pruned* with that check (RS-002); their pictures were still written through a
    folder a program of the user had swapped for a junction – with administrator rights, wherever it pointed (a
    junction to an object directory even makes the file name itself a link). An OSError of makedirs is the caller's."""
    if linked_root(folder, levels):
        return False
    os.makedirs(folder, exist_ok=True)
    return not linked_root(folder, levels)


def _unsupported(what: str, path: str, code: int = errno.ENOSYS) -> UnsupportedFS:
    return UnsupportedFS(code, f"{what} is not supported here", path)


# ---- Linux: renameat2(RENAME_NOREPLACE)
_RENAMEAT2 = []


def _renameat2():
    if not _RENAMEAT2:
        fn = None
        if LINUX:
            try:
                libc = ctypes.CDLL(None, use_errno=True)
                fn = getattr(libc, "renameat2", None)
                if fn is not None:
                    fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
                    fn.restype = ctypes.c_int
            except OSError:
                fn = None
        _RENAMEAT2.append(fn)
    return _RENAMEAT2[0]


def _rename_noreplace_posix(src: str, dst: str):
    fn = _renameat2()
    if fn is None:
        raise _unsupported("renameat2", dst)
    if fn(AT_FDCWD, os.fsencode(src), AT_FDCWD, os.fsencode(dst), RENAME_NOREPLACE) == 0:
        return
    e = ctypes.get_errno()
    if e == errno.EEXIST:
        raise FileExistsError(e, os.strerror(e), dst)
    if e in UNSUPPORTED_ERRNOS:
        raise _unsupported("RENAME_NOREPLACE", dst, e)
    raise OSError(e, os.strerror(e), dst)


# ---- creating
def create_exclusive(src: str, dst: str):
    """Give the finished file ``src`` the name ``dst`` – only if ``dst`` does not exist (else FileExistsError, ``src``
    stays). Never replaces; an unsupported platform or file system raises UnsupportedFS."""
    if WIN:
        os.rename(src, dst)                   # MoveFileExW without MOVEFILE_REPLACE_EXISTING (Gate 0 W2)
    elif LINUX:
        _rename_noreplace_posix(src, dst)     # Gate 0 L1
    else:
        raise _unsupported("exclusive create", dst)


def biggest_file(folder: str) -> int:
    """How many bytes a file in ``folder`` can have at most, 0 = no limit that matters: FAT32 stops at 4 GB."""
    if not WIN:
        return 0
    k, root, kind = ctypes.WinDLL("kernel32"), ctypes.create_unicode_buffer(1024), ctypes.create_unicode_buffer(64)
    if not k.GetVolumePathNameW(ctypes.c_wchar_p(folder), root, 1024) or \
            not k.GetVolumeInformationW(root, None, 0, None, None, None, kind, 64):
        return 0
    return (1 << 32) - 1 if kind.value.upper().startswith("FAT") else 0


def tmp_name(path: str) -> str:
    """A unique temp name beside ``path`` (same folder = same volume): ``.<name>.<pid>.<random>.tmp``."""
    folder, name = os.path.split(path)
    return os.path.join(folder, f".{name}.{os.getpid()}.{secrets.token_hex(4)}{TMP_SUFFIX}")


def write_tmp(path: str, data: bytes) -> str:
    """``data`` into a new temp file beside ``path`` (created exclusively), flushed and fsync'ed; its name. A failure
    leaves no temp file."""
    tmp = tmp_name(path)
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o644)
    try:
        view = memoryview(data)
        while view:
            n = os.write(fd, view)
            view = view[n:]
        os.fsync(fd)
    except BaseException:
        os.close(fd)
        discard_tmp(tmp)
        raise
    os.close(fd)
    return tmp


def discard_tmp(tmp: str):
    """Remove a temp file this process just made (``write_tmp``) – only names of that pattern."""
    if os.path.basename(tmp).startswith(".") and tmp.endswith(TMP_SUFFIX):
        try:
            os.remove(tmp)
        except OSError:
            pass


def write_new(path: str, data: bytes):
    """A new file ``path`` with ``data`` – complete or not at all, never over an existing one (FileExistsError)."""
    tmp = write_tmp(path, data)
    try:
        create_exclusive(tmp, path)
    except BaseException:
        discard_tmp(tmp)
        raise


_SWEPT = set()
_SWEPT_LOCK = threading.Lock()


def sweep_stale_tmp(path: str, now: float | None = None) -> int:
    """1.38.5: temp files of ``path`` (``.<name>.<pid>.<hex>.tmp``, tmp_name) older than STALE_TMP_S removed – the
    random names are not overwritten by the next save as the old fixed ``<name>.tmp`` was, so a hard stop between
    write and replace would leave one for good. Only this exact pattern, only through discard_tmp; the count."""
    folder, name = os.path.split(path)
    pattern = re.compile(r"\." + re.escape(name) + r"\.\d+\.[0-9a-f]{8}" + re.escape(TMP_SUFFIX) + r"\Z")
    now = time.time() if now is None else now
    try:
        names = os.listdir(folder or ".")
    except OSError:
        return 0
    gone = 0
    for n in names:
        if not pattern.match(n):
            continue
        full = os.path.join(folder, n)
        try:
            old = now - os.stat(full).st_mtime > STALE_TMP_S
        except OSError:
            continue
        if old:
            discard_tmp(full)
            gone += not os.path.exists(full)
    return gone


REPLACE_TRIES = 5                 # 1.38.24: write_atomic – attempts of the replace while a reader holds the file
REPLACE_WAIT_S = 0.1              # … and the wait between them (0.4 s at most)


def write_atomic(path: str, data: bytes) -> None:
    """1.34.2 (review W8): ``path`` replaced by ``data`` – complete or not at all: a temp file beside it (write_tmp:
    exclusive, fsync'ed), then one replace. The one replacing write here, for files that are the program's own and
    meant to be overwritten (settings, rounds, official matches, the recordings/clips index, backups, a format-1
    project); everything of the project saving never replaces. A failure leaves the old file and no temp file.
    1.38.5: the first write of a path in this process also sweeps its stale temp files (sweep_stale_tmp)."""
    key = os.path.abspath(path)
    with _SWEPT_LOCK:
        first = key not in _SWEPT
        _SWEPT.add(key)
    if first:
        sweep_stale_tmp(path)
    tmp = write_tmp(path, data)
    _replace_into(tmp, path)


def _replace_into(tmp: str, path: str) -> None:
    """The finished temp file ``tmp`` takes the name ``path`` (write_atomic, write_atomic_stream); a failure leaves
    the old file and no temp file."""
    try:
        for attempt in range(REPLACE_TRIES):
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                # 1.38.24 (review STAB-3): Windows refuses the replace while another handle has the target open
                # without FILE_SHARE_DELETE – our own reader thread, a virus scanner, a sync client. A few short
                # waits instead of a lost write.
                if attempt == REPLACE_TRIES - 1:
                    raise
                time.sleep(REPLACE_WAIT_S)
    except BaseException:
        discard_tmp(tmp)
        raise


def write_atomic_stream(path: str, fill, sync: bool = True) -> None:
    """CR-007 (code review): ``write_atomic`` for a file too big to hold in memory first (a ZIP of the user's data):
    ``fill(fh)`` writes into a new temp file beside ``path`` (exclusive, fsync'ed), then one replace – a failure or
    an exception of ``fill`` leaves the old file and no temp file (no half ZIP under the user's name). ``sync=False``:
    without the fsync – for pictures of the caches, which are rebuilt when lost (1.57.174: they were written under temp
    names known in advance, so a link planted there was written through with administrator rights)."""
    tmp = tmp_name(path)
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o644)
    try:
        with os.fdopen(fd, "wb") as fh:
            fill(fh)
            fh.flush()
            if sync:
                os.fsync(fh.fileno())
    except BaseException:
        discard_tmp(tmp)
        raise
    _replace_into(tmp, path)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# ---- Windows: one handle, share mode 0
_K32 = []


def _k32():
    if not _K32:
        from ctypes import wintypes
        k = ctypes.WinDLL("kernel32", use_last_error=True)
        k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                                  wintypes.DWORD, wintypes.HANDLE]
        k.CreateFileW.restype = wintypes.HANDLE
        k.CloseHandle.argtypes = [wintypes.HANDLE]
        k.CloseHandle.restype = wintypes.BOOL
        k.SetFileInformationByHandle.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD]
        k.SetFileInformationByHandle.restype = wintypes.BOOL
        _K32.append(k)
    return _K32[0]


def _invalid(h) -> bool:
    return h is None or h in (-1, 2 ** 64 - 1, 2 ** 32 - 1)


def _rename_info(target: str):
    from ctypes import wintypes

    class FILE_RENAME_INFO(ctypes.Structure):
        _fields_ = [("ReplaceIfExists", wintypes.BOOLEAN), ("RootDirectory", wintypes.HANDLE),
                    ("FileNameLength", wintypes.DWORD), ("FileName", wintypes.WCHAR * 1)]
    name = os.path.abspath(target)
    wchar = ctypes.sizeof(wintypes.WCHAR)
    size = ctypes.sizeof(FILE_RENAME_INFO) + len(name) * wchar
    buf = ctypes.create_string_buffer(size)
    info = FILE_RENAME_INFO.from_buffer(buf)
    info.ReplaceIfExists = False                         # never replace (Gate 0 W18)
    info.RootDirectory = None
    info.FileNameLength = len(name) * wchar
    ctypes.memmove(ctypes.addressof(buf) + FILE_RENAME_INFO.FileName.offset, ctypes.create_unicode_buffer(name),
                   (len(name) + 1) * wchar)
    return buf, size


class ExclusiveHandle:
    """``path`` opened for reading and deleting. Windows: share mode 0 – while this object holds it, no other process
    can open the file at all (Gate 0 W5/W17), so what ``read`` returned is what ``rename_to``/``delete`` act on.
    Opening fails with PermissionError (winerror 32) while anybody else has the file open, FileNotFoundError when it
    is gone. POSIX: an ordinary descriptor – no such protection (plan RR17)."""

    def __init__(self, path: str, plain: bool = False):
        """``plain`` (1.57.69, deep review SEC-02): the name itself must be a plain file – a link or junction there is
        not followed (NotInside). POSIX: opened below a descriptor of its folder, and ``delete`` unlinks it there
        only while the name still is this very file – a folder swapped for a link meanwhile changes nothing."""
        self.path = path
        self._fd = None
        self._dir_fd = None
        if WIN:
            import msvcrt
            k = _k32()
            flags = FILE_ATTRIBUTE_NORMAL | (FILE_FLAG_OPEN_REPARSE_POINT if plain else 0)
            h = k.CreateFileW(path, GENERIC_READ | DELETE, 0, None, OPEN_EXISTING, flags, None)
            if _invalid(h):
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                if plain and _attributes(h) & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY):
                    raise NotInside(errno.EPERM, "a link or not a plain file", path)
                self._fd = msvcrt.open_osfhandle(h, os.O_RDONLY)
            except BaseException:
                k.CloseHandle(h)
                raise
        elif plain:
            import stat
            folder, name = os.path.split(os.path.abspath(path))
            self._dir_fd = os.open(folder, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
            try:
                self._fd = os.open(name, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=self._dir_fd)
                if not stat.S_ISREG(os.fstat(self._fd).st_mode):
                    raise NotInside(errno.EPERM, "a link or not a plain file", path)
            except OSError as e:
                self.close()
                if isinstance(e, NotInside) or e.errno == errno.ELOOP:     # O_NOFOLLOW on a symlink: ELOOP
                    raise NotInside(errno.EPERM, "a link or not a plain file", path) from None
                raise
        else:
            self._fd = os.open(path, os.O_RDONLY)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False

    def close(self):
        if self._fd is not None:
            fd, self._fd = self._fd, None
            os.close(fd)
        if self._dir_fd is not None:
            fd, self._dir_fd = self._dir_fd, None
            os.close(fd)

    def read(self, limit: int | None = None) -> bytes:
        """The whole file – or, with ``limit``, at most ``limit + 1`` bytes (more than ``limit``: too big)."""
        os.lseek(self._fd, 0, os.SEEK_SET)
        out = bytearray()
        while True:
            chunk = os.read(self._fd, 1 << 20)
            if not chunk:
                return bytes(out)
            out += chunk
            if limit is not None and len(out) > limit:
                return bytes(out[:limit + 1])

    def rename_to(self, dst: str):
        """The file takes the name ``dst`` – never over an existing file (FileExistsError). Windows: through this
        handle (FileRenameInfo), the file stays held; a file system that refuses that raises UnsupportedFS and nothing
        happened (the caller may then use ``rename_fallback`` after ``close``)."""
        if WIN:
            import msvcrt
            buf, size = _rename_info(dst)
            if not _k32().SetFileInformationByHandle(msvcrt.get_osfhandle(self._fd), FILE_RENAME_INFO_CLASS, buf, size):
                err = ctypes.get_last_error()
                if err in EXISTS_ERRORS:
                    raise FileExistsError(errno.EEXIST, "target exists", dst)
                if err in UNSUPPORTED_ERRORS:
                    raise _unsupported("rename by handle", dst, err)
                raise ctypes.WinError(err)
        else:
            _rename_noreplace_posix(self.path, dst)
        self.path = dst

    def delete(self):
        """Windows: the file goes when this handle closes (FileDispositionInfo) – nobody could open it in between.
        POSIX: unlinked by name (the gap between the last read and this, plan RR17)."""
        if WIN:
            import msvcrt
            from ctypes import wintypes

            class FILE_DISPOSITION_INFO(ctypes.Structure):
                _fields_ = [("DeleteFile", wintypes.BOOLEAN)]
            info = FILE_DISPOSITION_INFO(True)
            if not _k32().SetFileInformationByHandle(msvcrt.get_osfhandle(self._fd), FILE_DISPOSITION_INFO_CLASS,
                                                     ctypes.byref(info), ctypes.sizeof(info)):
                raise ctypes.WinError(ctypes.get_last_error())
        elif self._dir_fd is not None:
            name = os.path.basename(os.path.abspath(self.path))
            st, mine = os.stat(name, dir_fd=self._dir_fd, follow_symlinks=False), os.fstat(self._fd)
            if (st.st_dev, st.st_ino) != (mine.st_dev, mine.st_ino):
                raise NotInside(errno.EPERM, "the name is no longer this file", self.path)
            os.unlink(name, dir_fd=self._dir_fd)
        else:
            os.unlink(self.path)


def rename_fallback(src: str, dst: str):
    """Windows only, after a file system refused rename by handle: an ordinary rename that still never replaces
    (MoveFileExW without REPLACE_EXISTING) – the small gap between closing the handle and this is plan RR1."""
    if not WIN:
        raise _unsupported("rename fallback", dst)
    os.rename(src, dst)


# ---- 1.33.5 (review S2/S6): the program runs elevated – a file another, normal program can point at (an index line,
# a helper's result file) is opened without following links, checked, and acted on through that same handle.
FILE_READ_ATTRIBUTES, FILE_SHARE_ALL = 0x0080, 0x7
FILE_FLAG_OPEN_REPARSE_POINT, FILE_FLAG_BACKUP_SEMANTICS = 0x00200000, 0x02000000
FILE_ATTRIBUTE_DIRECTORY, FILE_ATTRIBUTE_REPARSE_POINT = 0x10, 0x400
FILE_ATTRIBUTE_TAG_INFO_CLASS = 9


class NotInside(PermissionError):
    """The path leaves the folder, goes through a link/junction, or is not a plain file – nothing was done."""


def _k32_more():
    k = _k32()
    if not getattr(k, "_fogscout_more", False):
        from ctypes import wintypes
        k.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID, wintypes.DWORD]
        k.GetFileInformationByHandleEx.restype = wintypes.BOOL
        k.GetFinalPathNameByHandleW.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
        k.GetFinalPathNameByHandleW.restype = wintypes.DWORD
        k.GetFileInformationByHandle.argtypes = [wintypes.HANDLE, wintypes.LPVOID]
        k.GetFileInformationByHandle.restype = wintypes.BOOL
        k._fogscout_more = True
    return k


def _open_handle(path: str, access: int, share: int, flags: int):
    h = _k32().CreateFileW(path, access, share, None, OPEN_EXISTING, flags, None)
    if _invalid(h):
        raise ctypes.WinError(ctypes.get_last_error())
    return h


# 1.57.58: GetFileInformationByHandleEx(FileAttributeTagInfo) fails on exFAT/FAT32 with these – the user's recordings
# are on an exFAT SSD (Samsung T7): every delete_inside there failed, farming recordings stayed for weeks (~200 GB)
ERROR_INVALID_FUNCTION, ERROR_NOT_SUPPORTED, ERROR_INVALID_PARAMETER = 1, 50, 87


def _attributes(h) -> int:
    """The file's attributes (FILE_ATTRIBUTE_*) by handle. FileAttributeTagInfo first (NTFS, ReFS); a file system
    without it (exFAT, FAT32 – no reparse points at all) gives the same attributes through
    GetFileInformationByHandle, which every file system has."""
    from ctypes import wintypes

    class FILE_ATTRIBUTE_TAG_INFO(ctypes.Structure):
        _fields_ = [("FileAttributes", wintypes.DWORD), ("ReparseTag", wintypes.DWORD)]
    info = FILE_ATTRIBUTE_TAG_INFO()
    if _k32_more().GetFileInformationByHandleEx(h, FILE_ATTRIBUTE_TAG_INFO_CLASS, ctypes.byref(info),
                                                ctypes.sizeof(info)):
        return info.FileAttributes
    err = ctypes.get_last_error()
    if err not in (ERROR_INVALID_FUNCTION, ERROR_NOT_SUPPORTED, ERROR_INVALID_PARAMETER):
        raise ctypes.WinError(err)
    return _by_handle(h).dwFileAttributes


def _final_path(h) -> str:
    buf = ctypes.create_unicode_buffer(32768)
    n = _k32_more().GetFinalPathNameByHandleW(h, buf, len(buf), 0)
    if not n or n >= len(buf):
        raise ctypes.WinError(ctypes.get_last_error())
    return buf.value


def _by_handle(h):
    """BY_HANDLE_FILE_INFORMATION of the open handle (attributes, link count …) – on every file system."""
    from ctypes import wintypes

    class BY_HANDLE_FILE_INFORMATION(ctypes.Structure):
        _fields_ = [("dwFileAttributes", wintypes.DWORD), ("ftCreationTime", wintypes.FILETIME),
                    ("ftLastAccessTime", wintypes.FILETIME), ("ftLastWriteTime", wintypes.FILETIME),
                    ("dwVolumeSerialNumber", wintypes.DWORD), ("nFileSizeHigh", wintypes.DWORD),
                    ("nFileSizeLow", wintypes.DWORD), ("nNumberOfLinks", wintypes.DWORD),
                    ("nFileIndexHigh", wintypes.DWORD), ("nFileIndexLow", wintypes.DWORD)]
    info = BY_HANDLE_FILE_INFORMATION()
    if not _k32_more().GetFileInformationByHandle(h, ctypes.byref(info)):
        raise ctypes.WinError(ctypes.get_last_error())
    return info


def _born_ns(ft) -> int:
    return (((ft.dwHighDateTime << 32) | ft.dwLowDateTime) - 116444736000000000) * 100


def _handle_which(h) -> str:
    i = _by_handle(h)
    return f"{i.dwVolumeSerialNumber}-{(i.nFileIndexHigh << 32) | i.nFileIndexLow}-{_born_ns(i.ftCreationTime)}"


def _handle_identity(h) -> str:
    """``identity`` of the open file, not of what has its name."""
    i = _by_handle(h)
    return f"{(i.nFileSizeHigh << 32) | i.nFileSizeLow}-{_born_ns(i.ftLastWriteTime)}-{_born_ns(i.ftCreationTime)}"


def which(path: str) -> str:
    """FSC-0100: which file has this name now, also while it is still being written (``identity`` changes with every write). Only to be
    compared on this PC and soon after; a file system that renumbers its files makes it another one – then it is left alone."""
    if not WIN:
        st = os.lstat(path)
        return f"{st.st_dev}-{st.st_ino}"
    h = _open_handle(path, FILE_READ_ATTRIBUTES, FILE_SHARE_ALL, FILE_FLAG_OPEN_REPARSE_POINT)
    try:
        return _handle_which(h)
    finally:
        _k32().CloseHandle(h)


def _link_count(h) -> int:
    return _by_handle(h).nNumberOfLinks


def _folder_final(folder: str) -> str:
    """The real path of ``folder`` (Windows) – the folder itself may be a link the user chose."""
    h = _open_handle(folder, FILE_READ_ATTRIBUTES, FILE_SHARE_ALL, FILE_FLAG_BACKUP_SEMANTICS)
    try:
        return _final_path(h)
    finally:
        _k32().CloseHandle(h)


def _inside_text(folder: str, path: str) -> list:
    """The parts of ``path`` below ``folder`` – NotInside when it is not below it."""
    try:
        rel = os.path.relpath(os.path.abspath(path), os.path.abspath(folder))
    except ValueError:                                       # another drive (Windows)
        raise NotInside(errno.EPERM, "not inside the folder", path) from None
    parts = rel.split(os.sep)
    if rel in (".", "") or os.path.isabs(rel) or ".." in parts:
        raise NotInside(errno.EPERM, "not inside the folder", path)
    return parts


def _posix_plain(folder: str, parts: list) -> str:
    """POSIX: no part below ``folder`` is a symlink, the last one is a regular file; its path."""
    import stat
    cur = os.path.abspath(folder)
    for i, part in enumerate(parts):
        cur = os.path.join(cur, part)
        st = os.lstat(cur)                                   # FileNotFoundError like os.remove
        if stat.S_ISLNK(st.st_mode) or (i == len(parts) - 1 and not stat.S_ISREG(st.st_mode)):
            raise NotInside(errno.EPERM, "a link or not a plain file", cur)
    return cur


def delete_inside(folder: str, path: str, ident: str = "", key: str = "") -> None:
    """Delete the plain file ``path`` – only when it really lies inside ``folder``: no part below the folder may be a
    link or junction, and the file itself is not one either. Windows: opened without following reparse points, the
    real path checked against the folder's, deleted through that handle (FileDispositionInfo) – a part swapped for a
    junction in between changes nothing. Raises like ``os.remove`` (FileNotFoundError, PermissionError while a
    player has it open) and NotInside when it is not ours to delete. ``ident`` (identity) and
    ``key`` (which): only this very file – asked of the open file itself, so that another one that got its name is not meant."""
    parts = _inside_text(folder, path)

    def meant(now, which_now):
        if ident and not same_file(ident, now()) or key and key != which_now():
            raise NotInside(errno.EPERM, "another file by now", path)
    if not WIN:
        at = _posix_plain(folder, parts)
        meant(lambda: identity(os.stat(at)), lambda: which(at))
        os.remove(at)
        return
    from ctypes import wintypes
    root = os.path.normcase(_folder_final(folder)).rstrip("\\")
    h = _open_handle(path, DELETE | FILE_READ_ATTRIBUTES, FILE_SHARE_ALL, FILE_FLAG_OPEN_REPARSE_POINT)
    try:
        if _attributes(h) & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY):
            raise NotInside(errno.EPERM, "a link or not a plain file", path)
        if not os.path.normcase(_final_path(h)).startswith(root + "\\"):
            raise NotInside(errno.EPERM, "not inside the folder", path)
        meant(lambda: _handle_identity(h), lambda: _handle_which(h))

        class FILE_DISPOSITION_INFO(ctypes.Structure):
            _fields_ = [("DeleteFile", wintypes.BOOLEAN)]
        info = FILE_DISPOSITION_INFO(True)
        if not _k32().SetFileInformationByHandle(h, FILE_DISPOSITION_INFO_CLASS, ctypes.byref(info),
                                                 ctypes.sizeof(info)):
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        _k32().CloseHandle(h)


def open_plain_for_write(path: str):
    """A text file another (normal) process created for us – a helper's result file – opened for writing only if it
    is a plain file with one name: not a link or junction, no second hard link (that could be a system file).
    Truncated after the check; NotInside when it is none of that. Returns a text file object."""
    if WIN:
        import msvcrt
        h = _open_handle(path, GENERIC_WRITE | FILE_READ_ATTRIBUTES, 0x1, FILE_FLAG_OPEN_REPARSE_POINT)
        try:
            if _attributes(h) & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY) or _link_count(h) != 1:
                raise NotInside(errno.EPERM, "a link or not a plain file", path)
            fd = msvcrt.open_osfhandle(h, os.O_WRONLY)
        except BaseException:
            _k32().CloseHandle(h)
            raise
    else:
        import stat
        fd = os.open(path, os.O_WRONLY | getattr(os, "O_NOFOLLOW", 0))   # a symlink: ELOOP
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_nlink != 1:
            os.close(fd)
            raise NotInside(errno.EPERM, "a link or not a plain file", path)
    os.ftruncate(fd, 0)
    return os.fdopen(fd, "w", encoding="utf-8")


class Changed(OSError):
    """The file is not (or no longer) as the caller read it, or somebody else has it open: nothing was written."""


def overwrite_inside(folder: str, path: str, read: bytes, at: int, word: bytes, still) -> None:
    """FSC-0100: ``word`` put over as many bytes at ``at`` of the plain file ``path`` inside ``folder`` – in place, for a file
    that is not ours: the one switch in OBS's own config.json (obssetup.switch_on), on the user's click and with OBS closed.
    Not write_atomic: that writes the whole file anew, with a copy of OBS's password beside it if it is broken off, and what
    somebody wrote right before the replace would be lost. Here no other file comes to be, the length stays, and every other
    byte is left alone.

    All of it under one handle: it is a plain file with one name that really lies inside ``folder`` (NotInside), it holds
    exactly ``read``, and ``still()`` – asked last – is true; otherwise Changed. Windows: meanwhile nobody can write, rename
    or delete it. Reading stays shared on purpose: OBS, started in this very moment, takes a file it cannot read for a
    missing one and writes a new one with a new password. POSIX (tests/CI): the same without that lock. A write that fails
    is taken back."""
    if at < 0 or at + len(word) > len(read):
        raise ValueError("not inside the file")
    parts = _inside_text(folder, path)
    if WIN:
        import msvcrt
        root = os.path.normcase(_folder_final(folder)).rstrip("\\")
        try:
            h = _open_handle(path, GENERIC_READ | GENERIC_WRITE, 0x1, FILE_FLAG_OPEN_REPARSE_POINT)
        except OSError as e:
            if e.winerror == ERROR_SHARING_VIOLATION:
                raise Changed(errno.EBUSY, "somebody else has it open", path) from None
            raise
        try:
            if _attributes(h) & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY):
                raise NotInside(errno.EPERM, "a link or not a plain file", path)
            if not os.path.normcase(_final_path(h)).startswith(root + "\\"):
                raise NotInside(errno.EPERM, "not inside the folder", path)
            fd = msvcrt.open_osfhandle(h, os.O_RDWR | os.O_BINARY)
        except BaseException:
            _k32().CloseHandle(h)
            raise
    else:
        fd = os.open(_posix_plain(folder, parts), os.O_RDWR | getattr(os, "O_NOFOLLOW", 0))
    try:
        if os.fstat(fd).st_nlink != 1:
            raise NotInside(errno.EPERM, "a second name", path)
        if _read_fd(fd, len(read)) != read or not still():
            raise Changed(errno.EBUSY, "changed meanwhile", path)
        try:
            _put(fd, at, word)
            if _read_fd(fd, len(read)) != read[:at] + word + read[at + len(word):]:
                raise OSError(errno.EIO, "not what was written", path)
        except OSError:
            _put(fd, at, read[at:at + len(word)])
            raise
    finally:
        os.close(fd)


def _read_fd(fd: int, size: int) -> bytes:
    """The file from its start, one byte more than ``size`` at most (it grew)."""
    os.lseek(fd, 0, os.SEEK_SET)
    out = b""
    while len(out) <= size:
        chunk = os.read(fd, size + 1 - len(out))
        if not chunk:
            break
        out += chunk
    return out


def _put(fd: int, at: int, word: bytes) -> None:
    os.lseek(fd, at, os.SEEK_SET)
    if os.write(fd, word) != len(word):
        raise OSError(errno.EIO, "not all of it was written")
    os.fsync(fd)


def keep_copy(src: str, dst: str) -> None:
    """1.57.174 (audit): ``src``'s content under the program's own fixed name ``dst`` (``settings.json.broken``), an
    older copy replaced – never through a link of that name (``shutil.copy2`` wrote to its target)."""
    with open(src, "rb") as fh:
        write_atomic(dst, fh.read())


def foreign_name(path: str) -> bool:
    """1.57.174 (audit): something ffmpeg must not write to stands under ``path`` – a link, a folder, or a file with
    a second name (a hard link onto someone else's file). False for a free name or a plain file."""
    import stat
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    except OSError:
        return True
    return is_link(path) or not stat.S_ISREG(st.st_mode) or st.st_nlink > 1


def open_inside(folder: str, path: str, hold: bool = False):
    """1.57.174 (audit): the plain file ``path`` opened for reading (binary) – only when it really lies inside
    ``folder``, with the checks of ``delete_inside``: no link or junction below the folder leads out of it (the YouTube
    upload reads with administrator rights and sends what it reads). NotInside / OSError otherwise. ``hold`` (FSC-0021):
    as long as it is open Windows lets nobody write, rename, replace or delete the file or rename a folder above it, as
    far as the file system keeps to the share mode (NTFS; a network drive may not) – so ffmpeg reads this file under
    the path. It fails while somebody writes to it. Elsewhere than on Windows it holds nothing."""
    parts = _inside_text(folder, path)
    if not WIN:
        return os.fdopen(os.open(_posix_plain(folder, parts), os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)), "rb")
    import msvcrt
    root = os.path.normcase(_folder_final(folder)).rstrip("\\")
    h = _open_handle(path, GENERIC_READ, 0x1 if hold else FILE_SHARE_ALL, FILE_FLAG_OPEN_REPARSE_POINT)
    try:
        if _attributes(h) & (FILE_ATTRIBUTE_REPARSE_POINT | FILE_ATTRIBUTE_DIRECTORY):
            raise NotInside(errno.EPERM, "a link or not a plain file", path)
        if not os.path.normcase(_final_path(h)).startswith(root + "\\"):
            raise NotInside(errno.EPERM, "not inside the folder", path)
        fd = msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        _k32().CloseHandle(h)
        raise
    return os.fdopen(fd, "rb")


def pin_new(folder: str, name: str, levels: int = 1):
    """FSC-0021: a new, empty file ``name`` in the program's own ``folder`` for another program (ffmpeg) to fill, held
    open: until it is closed Windows lets nobody delete, rename or replace it, nor rename a folder above it, so what
    ffmpeg writes to its path lands in this file; others may write to it too. Checked once it is there: neither
    ``folder`` nor one of its ``levels - 1`` parents is a link, the file is where it should be. NotInside otherwise – an
    empty file lay there for a moment then and is deleted again if that works."""
    path = os.path.join(folder, name)
    if not WIN:
        fd = os.open(path, os.O_RDONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
        if linked_root(folder, levels):
            os.close(fd)
            real = os.path.realpath(folder)
            delete_inside(real, os.path.join(real, name))
            raise NotInside(errno.EPERM, "a linked folder", folder)
        return os.fdopen(fd, "rb")
    import msvcrt
    # others may read and write it, not delete (no DELETE for us either: ffmpeg would not share that); CREATE_NEW
    h = _k32().CreateFileW(path, GENERIC_READ, 0x3, None, 1, FILE_FLAG_OPEN_REPARSE_POINT, None)
    if _invalid(h):
        raise ctypes.WinError(ctypes.get_last_error())
    where = ""
    try:
        where = _final_path(h)
        root = os.path.normcase(_folder_final(folder)).rstrip("\\")
        if linked_root(folder, levels) or os.path.normcase(where) != root + "\\" + os.path.normcase(name):
            raise NotInside(errno.EPERM, "a linked folder", folder)
        fd = msvcrt.open_osfhandle(h, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        _k32().CloseHandle(h)
        if where:                                            # the empty file, wherever it came to lie
            try:
                delete_inside(os.path.dirname(where), where)
            except OSError:
                pass
        raise
    return os.fdopen(fd, "rb")


def open_own_for_write(path: str):
    """1.57.69 (deep review SEC-04): a file of the program's own with a fixed name (the log, the crash file) opened
    for writing, never through a link: created exclusively (a link or junction of that name is not followed – the
    name exists, so that fails), else the existing file only if it is plain with one name (``open_plain_for_write``,
    NotInside otherwise). Truncated; a text file object (UTF-8)."""
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o644)
    except FileExistsError:
        return open_plain_for_write(path)
    return os.fdopen(fd, "w", encoding="utf-8")


def open_own_for_append(path: str):
    """1.57.190 (review ELEVATED-2): a data file of the program's own (rounds.jsonl, the archives) opened to append and
    read (binary), created when missing – never through a link of that name: the opened file must be the very entry of
    the folder (a link's own entry is another one), else NotInside before anything is written."""
    if is_link(path):
        raise NotInside(errno.EPERM, "a link", path)
    fh = open(path, "a+b")
    try:
        if not os.path.samestat(os.fstat(fh.fileno()), os.lstat(path)):
            raise NotInside(errno.EPERM, "a link", path)
    except BaseException:
        fh.close()
        raise
    return fh


def delete_verified(path: str, sha256: str, size: int) -> bool:
    """Delete ``path`` only if its full SHA-256 and size are ``sha256``/``size`` – checked and deleted under one
    exclusive handle on Windows. False (nothing deleted) when the content differs; PermissionError while another
    program has it open; FileNotFoundError when it is gone."""
    with ExclusiveHandle(path) as h:
        data = h.read()
        if len(data) != int(size) or sha256_bytes(data) != str(sha256):
            return False
        h.delete()
    return True
