"""The scene search (1.57.177): "two downs within 20 seconds" over all recordings – pure, no Qt, no window.

Read are only the events files beside the own, indexed recordings ("<file>.events.json", moments.load_game): what the
game's survivor list showed, in seconds of the file. A look the program missed is a scene it cannot find. Nothing is
written and no clip is made – the search only says where to look."""
from __future__ import annotations

import os
from dataclasses import dataclass

from .recroots import path_of

KINDS = ("down", "hook", "hit", "unhook", "gone")       # what can be searched, in the order offered
COUNTS = (1, 2, 3, 4)
WINDOWS = (10, 20, 30, 60)          # seconds
MAX_SCENES = 500                    # rows shown (the newest)


@dataclass(frozen=True)
class Scene:
    rec: object                     # the recindex.Recording
    start: float                    # second of the file: the first of the events
    end: float                      # … the last
    n: int                          # how many


def find(events, kind: str, n: int, window: float) -> list:
    """[(start, end, how many)] in the events [(second, kind, row)] of one recording: at least ``n`` of ``kind``
    within ``window`` seconds. A scene takes all that lie within the window from its first; none counts twice."""
    times = sorted(e[0] for e in events if e[1] == kind)
    out, i, n = [], 0, max(1, int(n))
    while i + n <= len(times):
        if n > 1 and times[i + n - 1] - times[i] > window:
            i += 1
            continue
        j = i + n - 1
        while n > 1 and j + 1 < len(times) and times[j + 1] - times[i] <= window:
            j += 1
        out.append((times[i], times[j], j - i + 1))
        i = j + 1
    return out


class Library:
    """The events of the recordings, each file read again only when its time or size changed."""

    def __init__(self):
        self._seen = {}

    def events(self, path: str) -> list:
        from .moments import load_game
        try:
            st = os.stat(path)
        except OSError:
            self._seen.pop(path, None)
            return []
        stamp = (st.st_mtime_ns, st.st_size)
        hit = self._seen.get(path)
        if hit is None or hit[0] != stamp:
            hit = self._seen[path] = (stamp, load_game(path))
        return hit[1]


def search(folder: str | None, recs, kind: str, n: int, window: float, library: Library, stop=lambda: False):
    """(scenes, recordings with events, recordings without) – newest recording first; None when ``stop()`` said so.
    Only names inside ``folder`` (FSC-0132: or the recording's own one) are read (the index is user-writable), and only scenes whose video is still there."""
    out, known, unknown = [], 0, 0
    for r in sorted(recs, key=lambda r: -r.t):
        if stop():
            return None
        path = path_of(r, folder, r.events) if r.events else None
        events = library.events(path) if path else []
        if not events:
            unknown += 1
            continue
        known += 1
        found = find(events, kind, n, window)
        video = path_of(r, folder) if found else None
        if video and os.path.isfile(video):
            out += [Scene(r, a, b, k) for a, b, k in found]
    return out, known, unknown
