"""FSC-0099: a stretch of a recording that is still being written, out of its growing parts (ownproc) into new ones – for the seconds
before a recording and the F8 clip. Nothing is encoded again. It knows exactly what Windows writes: the picture as MP4 in
fragments of about 0.3 s without a time of their own, the sound as bare AAC (ADTS). Anything else is a ValueError. Standard
library only, no program is started."""
from __future__ import annotations

import struct

RATE, FRAME = 48000, 1024               # samples a second, and in one AAC frame
TRACK = 1
NO_KEY = 0x10000                        # sample flag: not a key picture
SHAPE = 0x01000f01                      # trun: where the data is, then for each picture its length, size, flags and shift


def _boxes(data: bytes, at: int = 0, end: int | None = None):
    """(kind, where its content begins, where it ends) of the MP4 boxes in ``data``."""
    end = len(data) if end is None else end
    while at + 8 <= end:
        size, kind = struct.unpack_from(">I4s", data, at)
        if size < 8 or at + size > end:
            raise ValueError("box")
        yield kind, at + 8, at + size
        at += size


def _inside(data: bytes, *path) -> tuple:
    """Where the content of the first box down this ``path`` begins and ends."""
    at, end = 0, len(data)
    for kind in path:
        at, end = next(((a, e) for k, a, e in _boxes(data, at, end) if k == kind), (None, None))
        if at is None:
            raise ValueError(kind.decode())
    return at, end


def _pictures(moof: bytes) -> list:
    """(length, size, flags, shift) of each picture of a fragment."""
    at, _end = _inside(moof, b"moof", b"traf", b"tfhd")
    if struct.unpack_from(">II", moof, at) != (1, TRACK):
        raise ValueError("tfhd")
    at, end = _inside(moof, b"moof", b"traf", b"trun")
    shape, count, _data = struct.unpack_from(">IIi", moof, at)
    if shape != SHAPE or end - at != 12 + 16 * count:
        raise ValueError("trun")
    return list(struct.iter_unpack(">IIIi", moof[at + 12:end]))


def _fragment(number: int, pictures: list, at: int) -> bytes:
    """The fragment of ``pictures`` that is written at ``at`` in its file, up to where their data begins."""
    def box(kind, *content):
        data = b"".join(content)
        return struct.pack(">I4s", len(data) + 8, kind) + data
    trun = box(b"trun", struct.pack(">IIi", SHAPE, len(pictures), 0), *(struct.pack(">IIIi", *p) for p in pictures))
    size = 8 + 16 + 8 + 24 + len(trun)                          # moof, mfhd, traf, tfhd, trun
    moof = box(b"moof", box(b"mfhd", struct.pack(">II", 0, number)),
               box(b"traf", box(b"tfhd", struct.pack(">IIQ", 1, TRACK, at + size + 8)), trun))
    return moof + struct.pack(">I4s", 8 + sum(p[1] for p in pictures), b"mdat")


class Film:
    """The picture part ``path``, as far as it is written. ``grow`` looks for more of it."""

    def __init__(self, path: str):
        self.path, self.head, self.scale = path, b"", 0
        self.fragments: list = []           # (when it begins, its pictures, where their data begins); times in ``scale``
        self._at = self._end = 0
        self.grow()

    @property
    def seconds(self) -> float:
        return self._end / self.scale if self.scale else 0.0

    def grow(self) -> Film:
        with open(self.path, "rb") as fh:
            size, moof = fh.seek(0, 2), b""
            at = self._at
            while at + 8 <= size:
                fh.seek(at)
                length, kind = struct.unpack(">I4s", fh.read(8))
                if length < 8:
                    raise ValueError("box")
                if at + length > size:
                    break                                       # still being written
                if kind == b"moof":
                    fh.seek(at)
                    moof = fh.read(length)
                elif kind == b"mdat" and moof:
                    pictures, moof = _pictures(moof), b""
                    self.fragments.append((self._end, pictures, at + 8))
                    self._end += sum(p[0] for p in pictures)
                elif not self.fragments:
                    fh.seek(at)
                    self.head += fh.read(length)
                    if kind == b"moov":
                        place, _end = _inside(self.head, b"moov", b"trak", b"mdia", b"mdhd")
                        version, = struct.unpack_from(">I", self.head, place)
                        self.scale, = struct.unpack_from(">I", self.head, place + (20 if version >> 24 else 12))
                at += length
                if not moof:                                    # a fragment without its data is looked at again
                    self._at = at
        return self

    def write(self, out: str, begin: float, end: float) -> tuple:
        """The pictures from ``begin`` (the key picture before it) to ``end`` (seconds) as a new file: how many, and when the first
        one was."""
        chosen, start = [], None
        for when, pictures, at in self.fragments:
            for p in pictures:
                if when >= end * self.scale:
                    break
                if not p[2] & NO_KEY and (start is None or when <= begin * self.scale):
                    chosen, start = [], when                    # all of it begins here at the latest
                if start is not None:
                    if not chosen or chosen[-1][1] + chosen[-1][2] != at:
                        chosen.append([[], at, 0])
                    chosen[-1][0].append(p)
                    chosen[-1][2] += p[1]
                when, at = when + p[0], at + p[1]
        if start is None:
            return 0, 0.0
        with open(self.path, "rb") as fh, open(out, "xb") as to:
            to.write(self.head)
            for number, (pictures, at, size) in enumerate(chosen, 1):
                to.write(_fragment(number, pictures, to.tell()))
                fh.seek(at)
                to.write(fh.read(size))
        return sum(len(c[0]) for c in chosen), start / self.scale


def write_sound(path: str, out: str, begin: float, end: float):
    """The sound of the part ``path`` from ``begin`` to ``end`` (seconds) as a new file; none when there is none."""
    with open(path, "rb") as fh:
        data = fh.read()
    first, last = round(begin * RATE / FRAME), round(end * RATE / FRAME)
    at, n, start = 0, 0, None
    while at + 7 <= len(data) and n < last:
        if data[at] != 0xff or data[at + 1] & 0xf0 != 0xf0:
            raise ValueError("adts")
        size = (data[at + 3] & 3) << 11 | data[at + 4] << 3 | data[at + 5] >> 5
        if size < 7 or at + size > len(data):
            break
        if n == first:
            start = at
        at, n = at + size, n + 1
    if start is not None and at > start:
        with open(out, "xb") as to:
            to.write(data[start:at])
