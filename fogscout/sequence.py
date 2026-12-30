"""The clip editor's sequence (1.16, user: a timeline "wie DaVinci Resolve / CapCut" instead of the strip with
start and end): the clips of a recording in play order, each a stretch of the source (clipedit.Part: start, end,
speed), laid one after the other on the output time axis – no gaps, no overlaps, trimming one clip moves the
ones after it (ripple). Pure functions on lists of parts and a small undo history; no Qt, so the timeline's
arithmetic is tested without a window.

Two clocks: *source time* = seconds of the recording (what ffmpeg seeks, where the F8 marks and the drawings
live), *output time* = seconds of the finished clip (where the playhead of the timeline is). ``source_at`` and
``output_at`` translate between them.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from .clipedit import HOLD_MAX_S, HOLD_READ_S, Part, SPEEDS, part_seconds, zoom_at

MIN_LEN = 0.1                    # seconds of source a clip keeps at least (clean_parts drops shorter ones)
HISTORY_KEPT = 100               # undo steps kept
RULER_STEPS = (0.1, 0.2, 0.5, 1.0, 2.0, 5.0, 10.0, 15.0, 30.0, 60.0, 120.0, 300.0, 600.0, 1800.0, 3600.0)
LABEL_GAP_PX = 84                # at least this far between two labels of the ruler


def length(part: Part) -> float:
    """Output seconds of one part (1.19: a still lasts its hold)."""
    return part_seconds(part)


def duration(parts) -> float:
    return sum(length(p) for p in parts)


def starts(parts) -> list:
    """Output time at which each part begins (and, as the last value, the end of the sequence)."""
    out, t = [], 0.0
    for p in parts:
        out.append(t)
        t += length(p)
    out.append(t)
    return out


def index_at(parts, t: float) -> int | None:
    """The part under output time ``t`` (the last one at its very end), None without parts."""
    if not parts:
        return None
    acc = 0.0
    for i, p in enumerate(parts):
        acc += length(p)
        if t < acc - 1e-9:
            return i
    return len(parts) - 1


def source_at(parts, t: float) -> tuple[int | None, float]:
    """(part index, source second) for output time ``t``; without parts (None, t)."""
    i = index_at(parts, t)
    if i is None:
        return None, max(0.0, t)
    base = starts(parts)[i]
    p = parts[i]
    if p.hold > 0:                                      # 1.19: a still shows one moment all along
        return i, p.start
    dt = max(0.0, t - base) * p.speed
    src = p.end - dt if p.reverse else p.start + dt     # 1.19: backwards from its end
    return i, min(max(p.start, src), p.end)


def output_at(parts, i: int, src: float) -> float:
    """Output time of source second ``src`` inside part ``i``."""
    p = parts[i]
    if p.hold > 0:
        return starts(parts)[i]
    src = min(max(p.start, src), p.end)
    return starts(parts)[i] + ((p.end - src) if p.reverse else (src - p.start)) / max(0.01, p.speed)


def occurrences(parts, src: float, source: int | None = None) -> list:
    """Every output time at which source second ``src`` plays (a part used twice shows a mark twice); 1.22:
    ``source`` = only the parts of that montage source (None: any)."""
    return [output_at(parts, i, src) for i, p in enumerate(parts) if p.start - 1e-9 <= src <= p.end + 1e-9
            and (source is None or getattr(p, "src", 0) == source)]


def split(parts, t: float) -> tuple[list, int | None]:
    """The sequence with the part under output ``t`` cut in two at that moment; (parts, index of the second half)
    – unchanged (None) when the cut would fall on an edge or leave a piece shorter than MIN_LEN."""
    i, src = source_at(parts, t)
    if i is None:
        return list(parts), None
    p = parts[i]
    if p.hold > 0 or src - p.start < MIN_LEN - 1e-9 or p.end - src < MIN_LEN - 1e-9:
        return list(parts), None
    first, second = replace(p, end=src), replace(p, start=src)
    if p.reverse:                                       # 1.19: played backwards, the later source plays first
        first, second = second, first
    if p.zoom:                                          # 1.19: each half rides its share of the zoom
        u = (t - starts(parts)[i]) / max(1e-6, length(p))
        mid = zoom_at(p.zoom, u)
        first, second = replace(first, zoom=(p.zoom[0], mid)), replace(second, zoom=(mid, p.zoom[1]))
    out = list(parts)
    out[i:i + 1] = [first, second]
    return out, i + 1


def trim(parts, i: int, edge: str, src: float, total: float) -> list:
    """Part ``i`` with its ``edge`` ("start" or "end") moved to source second ``src`` (inside the recording of
    ``total`` seconds, keeping MIN_LEN); the sequence re-flows. 1.55.8: a still (``hold``) stays as it is – its
    edges are its length (``set_hold``), and moving one would shift its picture or break end == start."""
    out = list(parts)
    p = out[i]
    if p.hold > 0:
        return out
    if edge == "start":
        out[i] = replace(p, start=min(max(0.0, src), p.end - MIN_LEN))
    else:
        out[i] = replace(p, end=max(min(total if total > 0 else src, src), p.start + MIN_LEN))
    return out


def move(parts, i: int, j: int) -> list:
    """Part ``i`` taken out and put back so that it is the ``j``-th one."""
    out = list(parts)
    if not 0 <= i < len(out):
        return out
    p = out.pop(i)
    out.insert(min(max(0, j), len(out)), p)
    return out


def remove(parts, i: int) -> list:
    out = list(parts)
    if 0 <= i < len(out):
        del out[i]
    return out


def with_speed(parts, i: int, speed: float) -> list:
    out = list(parts)
    if 0 <= i < len(out) and out[i].hold <= 0:          # a still has no tempo
        lo, hi = SPEEDS[0], SPEEDS[-1]
        out[i] = replace(out[i], speed=max(lo, min(hi, float(speed))))
    return out


def _piece(p: Part, start: float, end: float) -> Part:
    """The stretch ``start``..``end`` of clip ``p`` as a clip of its own: it rides its share of the zoom."""
    zoom = p.zoom
    if zoom:
        first, last = (p.end - end, p.end - start) if p.reverse else (start - p.start, end - p.start)
        span = max(1e-6, p.end - p.start)
        zoom = zoom_at(p.zoom, first / span), zoom_at(p.zoom, last / span)
    return replace(p, start=start, end=end, zoom=zoom)


def _left_of(p: Part, a: float, b: float, fps: float) -> tuple:
    """(before, after) – what stays of clip ``p`` without its output seconds ``a``..``b``, None = nothing. No picture that
    was seen in there is in either: a clip takes the pictures that begin in it, so the lower one ends one picture before,
    whose own time nobody has to know (a recording's do not lie on multiples of 1/fps). What is shorter than MIN_LEN goes
    too: no export takes it."""
    n = length(p)
    if p.hold > 0:
        still = [None if d < MIN_LEN - 1e-9 else replace(p, hold=d, zoom=(zoom_at(p.zoom, u / n), zoom_at(p.zoom, (u + d) / n))
                                                         if p.zoom else None) for u, d in ((0.0, a), (b, n - b))]
        return tuple(still)
    lo, hi = (p.end - b * p.speed, p.end - a * p.speed) if p.reverse else (p.start + a * p.speed, p.start + b * p.speed)
    fps = fps or 30.0
    lo -= 1.0 / fps
    if abs(hi * fps - round(hi * fps)) > 1e-3:               # the export is told milliseconds: rounded down, the picture that
        hi = math.ceil(hi * 1000 - 1e-6) / 1000              # began a hair before ``hi`` came along
    low = _piece(p, p.start, lo) if lo - p.start >= MIN_LEN - 1e-9 else None
    high = _piece(p, hi, p.end) if p.end - hi >= MIN_LEN - 1e-9 else None
    return (high, low) if p.reverse else (low, high)


def take_out(parts, a: float, b: float, fps=lambda _src: 30.0) -> tuple[list, list]:
    """The sequence without its output seconds ``a``..``b``, and how time moved: [(from, to, seconds now)] of the old
    output time for all that stayed (``moved``). ``fps(source)`` = the pictures a second of a recording."""
    out, moves, t0 = [], [], 0.0
    for p in parts:
        n = length(p)
        t1 = t0 + n
        if b <= a or b <= t0 + 1e-6 or a >= t1 - 1e-6:
            out.append(p)
            moves.append((t0, t1, n))
        else:
            first, second = _left_of(p, max(0.0, a - t0), min(n, b - t0), fps(p.src))
            if first is not None:
                out.append(first)
                moves.append((t0, t0 + length(first), length(first)))
            if second is not None:
                out.append(second)
                moves.append((t1 - length(second), t1, length(second)))
        t0 = t1
    return out, moves


def keep_only(parts, a: float, b: float, fps=lambda _src: 30.0) -> tuple[list, list]:
    """As ``take_out``, but all outside of ``a``..``b`` goes."""
    behind, _moves = take_out(parts, b, duration(parts), fps)
    return take_out(behind, 0.0, a, fps)


def _first_seen(t: float, rates) -> float:
    """The earliest output second at which a clip that starts at ``t`` is seen in a file of ``rates`` (the clip's own rate first,
    then those it may be saved with): its edge goes to the nearest picture (clipedit.part_frames), which may lie before it."""
    def grid(at, rate):
        return math.ceil(at * rate - 0.5 - 1e-6) / rate
    return min([t] + [grid(grid(t, rates[0]), r) for r in rates])


def windows(parts, a: float, b: float, pad: float, rates=()) -> list:
    """FSC-0080: [(recording, from, to) …] – the seconds of the recordings that the output seconds ``a``..``b`` show, ``pad`` more
    on both sides (more pictures where the clip runs faster). Two stretches of one recording are one when no clip shows
    anything between them: a box for them is one to move, not two. ``rates``: pictures a second of the finished clip – the
    next clip whose first picture is shown before ``b`` is one of them. Pure."""
    spans, shown = {}, []
    for p, t0 in zip(parts, starts(parts)):
        shown.append((p.start, max(p.end, p.start)))
        lo, hi = max(a, t0) - t0, min(b, t0 + length(p)) - t0
        if hi - lo <= 1e-6:
            if t0 < b - 1e-6 or not rates or _first_seen(t0, rates) >= b - 1e-6:
                continue
            lo = hi = 0.0
        if p.hold > 0:
            lo = hi = p.start
        else:
            lo, hi = (p.end - hi * p.speed, p.end - lo * p.speed) if p.reverse else (p.start + lo * p.speed, p.start + hi * p.speed)
        wide = pad * max(1.0, p.speed)
        spans.setdefault(p.src, []).append((max(0.0, lo - wide), hi + wide))
    out = []
    for src, mine in spans.items():
        mine.sort()
        joined = [mine[0]]
        for lo, hi in mine[1:]:
            end = joined[-1][1]
            if lo <= end or not any(s < lo and e > end for s, e in shown):       # (whichever recording: a window is of all)
                joined[-1] = (joined[-1][0], max(end, hi))
            else:
                joined.append((lo, hi))
        out += [(src, lo, hi) for lo, hi in joined]
    return out


def range_speed(parts, a: float, b: float, speed: float) -> tuple[list, list]:
    """The output seconds ``a``..``b`` at another tempo, and how time moved. Nothing gets lost: where a remnant would be
    shorter than MIN_LEN, the edge goes to the end of the clip; stills have no tempo."""
    out, moves, t0 = [], [], 0.0
    for p in parts:
        n = length(p)
        t1 = t0 + n
        lo, hi = max(0.0, a - t0) * p.speed, min(n, b - t0) * p.speed           # seconds of the recording into the clip
        if p.reverse:
            lo, hi = (p.end - p.start) - hi, (p.end - p.start) - lo
        lo, hi = p.start + lo, p.start + hi
        if lo - p.start < MIN_LEN - 1e-9:
            lo = p.start
        if p.end - hi < MIN_LEN - 1e-9:
            hi = p.end
        if p.hold > 0 or b <= t0 + 1e-6 or a >= t1 - 1e-6 or hi - lo < MIN_LEN - 1e-9:
            pieces = [(p, p)]
        else:
            mid = _piece(p, lo, hi)
            pieces = [(_piece(p, p.start, lo),) * 2] if lo > p.start else []
            pieces.append((mid, with_speed([mid], 0, speed)[0]))
            pieces += [(_piece(p, hi, p.end),) * 2] if hi < p.end else []
            if p.reverse:
                pieces.reverse()
        for was, now in pieces:
            out.append(now)
            moves.append((t0, t0 + length(was), length(now)))
            t0 += length(was)
        t0 = t1
    return out, moves


def moved(moves, t: float) -> float:
    """Where output second ``t`` is after a change that gave ``moves`` – one that went is where the next begins."""
    at = 0.0
    for a, b, n in moves:
        if t < b:
            return at + (max(0.0, t - a) / (b - a) * n if b > a else 0.0)
        at += n
    return at


def move_spans(moves, total: float, spans) -> list:
    """The (from, to) of the subtitles after that change, None for one that lay in what went (``total`` = the seconds
    before it; what stands behind the end keeps its distance to it)."""
    end, out = sum(n for _a, _b, n in moves), []
    least = MIN_LEN if total - sum(b - a for a, b, _n in moves) > 1e-6 else 0.0       # another tempo takes none away
    for a, b in spans:
        x, y = (moved(moves, t) if t <= total else end + t - total for t in (a, b))
        out.append((x, y) if y - x >= min(least, b - a) - 1e-9 else None)
    return out


def insert_hold(parts, t: float, seconds: float) -> tuple[list, int | None]:
    """1.19: a still of the picture at output ``t`` for ``seconds``, put in at that moment (the clip under it is
    split there; near a clip's edge it goes before/after that clip). (parts, index of the still) – None without
    parts."""
    i, src = source_at(parts, t)
    if i is None:
        return list(parts), None
    p = parts[i]
    seconds = min(max(0.1, float(seconds)), HOLD_MAX_S)
    at = p.start if p.hold > 0 else min(src, max(p.start, p.end - HOLD_READ_S))
    still = Part(at, at, 1.0, color=p.color, hold=seconds, src=p.src)   # the clip's colour (and file) come along
    out, j = split(parts, t)
    if j is None:                                       # on an edge (or a still): before or after the clip
        st = starts(parts)
        j = i if t - st[i] < (st[i + 1] - t) else i + 1
        out = list(parts)
    out.insert(j, still)
    return out, j


def set_hold(parts, i: int, seconds: float) -> list:
    """1.19: the length of still ``i``."""
    out = list(parts)
    if 0 <= i < len(out) and out[i].hold > 0:
        out[i] = replace(out[i], hold=min(max(0.1, float(seconds)), HOLD_MAX_S))
    return out


def same_clip(old, new, i) -> bool:
    """FSC-0080: ``new[i]`` is the clip ``old[i]``: the cut is built as before, and it is unchanged, or one of its ends moved or
    its effects changed. When in doubt it is not."""
    a, b = old[i], new[i]
    if len(old) != len(new) or any((p.src, p.start, p.end) != (q.src, q.start, q.end)
                                   for j, (p, q) in enumerate(zip(old, new)) if j != i):
        return False
    return a == b or a not in new and b not in old and a.src == b.src and (a.start == b.start or a.end == b.end)


def with_effects(parts, i: int, **fields) -> list:
    """1.19: part ``i`` with ``color``/``zoom``/``reverse`` set (clipedit cleans the values)."""
    out = list(parts)
    if 0 <= i < len(out):
        out[i] = replace(out[i], **fields)
    return out


def drop_index(parts, i: int, t: float) -> int:
    """Where part ``i`` lands when dropped with its left edge at output ``t``: after every other part whose middle
    lies left of that edge (dropped at the very start it comes first, past the last one's middle it comes last)."""
    if not parts:
        return 0
    others = [(k, s + length(p) / 2) for k, (s, p) in enumerate(zip(starts(parts), parts)) if k != i]
    return sum(1 for _k, centre in others if t > centre)


def ruler_step(px_per_s: float, gap_px: float = LABEL_GAP_PX) -> tuple[float, int]:
    """(seconds between two labelled ticks, minor ticks per label) for a zoom of ``px_per_s``."""
    for step in RULER_STEPS:
        if step * px_per_s >= gap_px:
            minor = 5 if step in (0.5, 1.0, 5.0, 10.0, 30.0, 60.0, 300.0, 600.0, 3600.0) else 4 if step in (2.0, 120.0) else 3 if step in (15.0, 1800.0) else 2
            return step, minor
    return RULER_STEPS[-1], 6


EDIT_EPS = 0.02                  # s: a playhead this close to a cut counts as on it (↑/↓ go past it)


def edit_points(parts) -> list:
    """1.57.108: the output seconds where something cuts – the start, every boundary between two clips, the end –
    once each and in order (what ↑/↓ step through, as in Premiere, Resolve and Final Cut)."""
    out = []
    for t in starts(parts):
        if not out or t - out[-1] > EDIT_EPS:
            out.append(round(t, 6))
    return out


def next_edit(parts, t: float) -> float | None:
    """The first cut after output second ``t`` (None when ``t`` is at or past the last one)."""
    return next((x for x in edit_points(parts) if x > t + EDIT_EPS), None)


def prev_edit(parts, t: float) -> float | None:
    """The last cut before output second ``t`` (None when ``t`` is at or before the first one)."""
    return next((x for x in reversed(edit_points(parts)) if x < t - EDIT_EPS), None)


def parse_time(text: str, now: float = 0.0) -> float | None:
    """1.57.108: a time typed into the editor's time display – ``83``, ``83.5``, ``1:23``, ``1:23,5``, ``0:01:23.5``
    or, relative to ``now``, ``+5`` / ``-1:00`` (as the timecode field of Premiere and Resolve takes it). Seconds,
    never below 0; None for anything else (the caller says so and keeps the playhead)."""
    s = (text or "").strip().replace(",", ".").replace("−", "-").replace(" ", "")
    sign = 0
    if s[:1] in "+-" and s:
        sign, s = (1 if s[0] == "+" else -1), s[1:]
    parts = s.split(":")
    if not s or len(parts) > 3:
        return None
    try:
        nums = [float(p) for p in parts]
    except ValueError:
        return None
    if any(n < 0 or n != n or n in (float("inf"),) for n in nums) or any(p.strip() == "" for p in parts):
        return None
    if len(nums) > 1 and nums[-1] >= 60 or len(nums) > 2 and nums[-2] >= 60:
        return None
    secs = 0.0
    for n in nums:
        secs = secs * 60 + n
    return max(0.0, now + sign * secs) if sign else secs


def fmt_ruler(t: float, step: float) -> str:
    """m:ss (or m:ss.t below a one-second step) for a ruler label."""
    t = max(0.0, t)
    if step < 1.0:
        t = round(t * 10) / 10
        m = int(t // 60)
        return f"{m}:{t - m * 60:04.1f}"
    t = int(round(t))
    return f"{t // 60}:{t % 60:02d}"


@dataclass
class EditState:
    """Everything the undo history remembers of the editor: the clips, picture crop (and the choice it came
    from), drawings, fades, censor boxes with their switch and look."""
    parts: list = field(default_factory=list)
    crop: tuple | None = None
    crop_key: str = "none"
    shapes: list = field(default_factory=list)
    fade_in: float = 0.0
    fade_out: float = 0.0
    boxes: list = field(default_factory=list)
    censor_on: bool = False
    censor_style: str = "pixel"
    short: object = None                     # 1.20: shorts.ShortSpec – layout, title, subtitles of a vertical short
    music: object = None                     # 1.21: musictrack.MusicSpec – the track A2 and how it mixes
    sources: list = field(default_factory=list)   # 1.22: a montage's recordings (paths, Part.src indexes them)
    inputs: object = None                    # 1.39.1: inputtrack.InputSpec – the burned-in input card
    modes: tuple = field(default=(), compare=False)      # FSC-0080: (format before, after) where this step changed it as well

    def copy(self) -> "EditState":
        return EditState([replace(p) for p in self.parts], self.crop, self.crop_key,
                         [replace(s, pts=list(s.pts)) for s in self.shapes], self.fade_in, self.fade_out,
                         [list(b) for b in self.boxes], self.censor_on, self.censor_style,
                         self.short.copy() if self.short is not None else None,
                         self.music.copy() if self.music is not None else None, list(self.sources),
                         self.inputs.copy() if self.inputs is not None else None, self.modes)


class History:
    """Undo/redo over snapshots: ``push(state, key)`` after a change (a change with the same ``key`` as the one
    before replaces it – typing into a text is one step), ``undo()``/``redo()`` give the state to show."""

    def __init__(self, first: EditState, kept: int = HISTORY_KEPT):
        self._past = [first.copy()]
        self._future = []
        self._keys = [None]
        self.kept = kept

    @property
    def current(self) -> EditState:
        return self._past[-1]

    def push(self, state: EditState, key=None, modes=()) -> bool:
        """Remember ``state``; False when it equals the current one (nothing happened, nor to the format: ``modes``)."""
        if state == self.current and not modes:
            return False
        state = replace(state, modes=tuple(modes))
        if key is not None and self._keys[-1] == key and len(self._past) > 1:
            self._past[-1] = state.copy()
        else:
            self._past.append(state.copy())
            self._keys.append(key)
            del self._past[:-self.kept]
            del self._keys[:-self.kept]
        self._future.clear()
        return True

    def can_undo(self) -> bool:
        return len(self._past) > 1

    def can_redo(self) -> bool:
        return bool(self._future)

    def undo(self) -> EditState | None:
        if not self.can_undo():
            return None
        self._future.append((self._past.pop(), self._keys.pop()))
        self._keys[-1] = None                        # the step before is closed: a new change is a new step
        return self.current.copy()

    def redo(self) -> EditState | None:
        if not self._future:
            return None
        state, key = self._future.pop()
        self._past.append(state)
        self._keys.append(None if key is None else key)
        self._keys[-1] = None
        return self.current.copy()
