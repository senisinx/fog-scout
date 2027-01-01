"""FSC-0087: which file is meant – one key, made once where the file is finished, in the thread that wrote it, and handed on
to whoever writes its entry. Nobody asks its path again: by then another drive may have the letter, or another folder is
chosen. No Qt; reads only."""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass

from . import fsops

NOT_SEEN = "?"                  # FSC-0073: instead of a file's identity: it could not be looked at


@dataclass(frozen=True)
class FileKey:
    place: str                   # its recordings folder (place_of)
    rel: str                     # its name in there as the indexes have it: "/" on every system
    ident: str                   # which file that is (fsops.identity), or NOT_SEEN
    number: int = 0              # its number on the drive (st_ino): only for proves(), never stored

    @property
    def seen(self) -> bool:
        return self.ident != NOT_SEEN

    @property
    def size(self) -> int:
        """Its bytes, without asking the disk; 0 = not seen."""
        return int(self.ident.split("-")[0]) if self.seen else 0

    def is_file(self, st) -> bool:
        """``st`` (os.stat_result) is this very file."""
        return self.seen and self.ident == fsops.identity(st)

    def proves(self, st) -> bool:
        """… and for certain, as far as this session can tell: it has its number still. 0 is none: not known, or the drive has none."""
        return self.is_file(st) and self.number == st.st_ino != 0


def _kernel32():
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetVolumePathNameW.argtypes = (wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD)
    k.GetVolumeNameForVolumeMountPointW.argtypes = (wintypes.LPCWSTR, wintypes.LPWSTR, wintypes.DWORD)
    return k


def volume_of(path: str) -> tuple[str, str]:
    """(volume name, path on that volume) of a folder – the volume name stays when the drive letter changes.
    ("", path) outside Windows or when it cannot be read."""
    if sys.platform != "win32":
        return "", path
    import ctypes
    try:
        k = _kernel32()
        mount = ctypes.create_unicode_buffer(512)
        if not k.GetVolumePathNameW(os.path.abspath(path), mount, 512):
            return "", path
        name = ctypes.create_unicode_buffer(512)
        if not k.GetVolumeNameForVolumeMountPointW(mount.value, name, 512):
            return "", path
        return name.value, os.path.relpath(os.path.abspath(path), mount.value)
    except Exception:
        return "", path


def place_of(volume: str, rel: str, folder: str) -> str:
    """FSC-0073: which recordings folder it is, as one text that stays the same when its drive gets another letter: the
    volume and the path on it, or the path itself where no volume is known. "" = none."""
    if volume:                                        # only Windows names one: upper and lower case are the same there, wherever this is read
        return os.path.normcase(f"{volume}|{os.path.normpath(rel or '.')}").lower()
    return os.path.normcase(os.path.abspath(folder)) if folder else ""


def maybe_same(a: str, b: str) -> bool:
    """Two places may be one folder: also when only one of them names its volume – a path says nothing of the drive it was on."""
    return a == b or ("|" in a) != ("|" in b)


def may_be(a: str, b: str) -> bool:
    """``maybe_same``, and a place that is not known ("") may be any."""
    return not (a and b) or maybe_same(a, b)


def place_at(folder: str) -> str:
    """The place (place_of) of the folder that has this path now. A network folder has no volume: its path."""
    return place_of(*volume_of(folder), folder)


def of(folder: str, rel: str, before: str) -> FileKey:
    """The key of ``rel`` in ``folder``, a file just finished. ``before``: place_at(folder) right before it was written – when the
    folder is another one by now, or the file cannot be looked at, the key names that place and is not ``seen``."""
    try:
        st = os.stat(os.path.join(folder, *rel.split("/")))
    except (OSError, ValueError):
        return FileKey(before, rel, NOT_SEEN)
    return FileKey(before, rel, fsops.identity(st), st.st_ino) if place_at(folder) == before else FileKey(before, rel, NOT_SEEN)


def clip_place(path: str) -> str:
    """place_at of the recordings folder whose Clips/ the clip ``path`` goes into."""
    return place_at(os.path.dirname(os.path.dirname(path)))


def of_clip(path: str, before: str) -> FileKey:
    """``of`` for the clip ``path``; ``before``: clip_place(path) right before it was written."""
    clips, name = os.path.split(path)
    folder, sub = os.path.split(clips)
    return of(folder, f"{sub}/{name}", before)
