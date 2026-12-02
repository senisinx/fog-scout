"""The survivors' state and hook stage, read from DBD's survivor list in the HUD (1.57.121, user's wish).

Pure, screen pixels only: every row of the list (loadouts.list_grid) shows either the survivor's portrait (healthy;
with red scratches over it: injured) or a white symbol in its place – a hook, a crawling figure (on the ground), a
figure bent over a shoulder (carried), a skull (dead), a figure in a door (escaped). Above the name stand white
strokes, one per hook stage. Nothing but these forms and colours is looked at: no name is read, no picture of the
game is compared or kept.

Measured on the user's own recordings (3440×1440, the list at DBD's usual HUD size; tests/data/hud). A row that is
not clear is ``None`` – never a guess. ``Tracker`` takes a change only after two equal looks in a row; a ``None``
neither confirms nor clears anything.

The symbols always stand at the same place, so each is told by where its white lies (the box around it, how full
its parts are) – on a grid of ``CELLS`` × ``CELLS`` cells over the portrait's place."""
from __future__ import annotations

import numpy as np

HEALTHY, INJURED, DOWNED, CARRIED, HOOKED, DEAD, ESCAPED = (
    "healthy", "injured", "downed", "carried", "hooked", "dead", "escaped")
STATES = (HEALTHY, INJURED, DOWNED, CARRIED, HOOKED, DEAD, ESCAPED)
GONE = (DEAD, ESCAPED)              # final: such a row never changes again
ROWS = 4

# ---- the cut of one row, in portraits from the portrait's centre; scaled so that a portrait is SIDE px
SIDE = 72
CUT = (-1.0, 6.0, -0.82, 0.82)      # x0, x1, y0, y1
CUT_W, CUT_H = int(round((CUT[1] - CUT[0]) * SIDE)), int(round((CUT[3] - CUT[2]) * SIDE))
CX, CY = int(round(-CUT[0] * SIDE)), int(round(-CUT[2] * SIDE))     # the portrait's centre in the cut
ICON = 40                           # the symbol's place: the centre ± this many px
CELLS = 40                          # … looked at as this many cells a side (2 × 2 px each)

# ---- colours (OpenCV HSV: hue 0…180)
GREY_S = 60                         # a symbol's white has no colour: saturation below this
WHITE_MIN = 100                     # … and at least this bright,
WHITE_SHARE = 0.6                   # … at least this share of the brightest grey of the place (a dimmed symbol)
RED_S, RED_V = 140, 70              # the red splash behind a symbol, the scratches, the bars
BURST = 0.4                         # this much red on the place: the flash of a hit or a hook – not clear
                                    # (an injured portrait pulses: measured up to 0.24)

# ---- the symbols: the box of the white cells (x0, x1, y0, y1 – each a range a real one lies in), measured
SHAPE_TOL = 2
SHAPES = {
    HOOKED: ((9, 27), (7, 30)),
    DOWNED: ((5, 33), (20, 29)),
    CARRIED: ((11, 28), (11, 27)),
    DEAD: ((11, 27), (5, 33)),
    ESCAPED: ((10, 27), (4, 31)),
}
# a symbol's white cells (measured, 5th…95th percentile: on the ground 97…110, carried 138…157, hook 101…119,
# dead 200…218, escaped about 186)
COUNT = {DOWNED: (80, 130), CARRIED: (115, 180), HOOKED: (80, 140), DEAD: (175, 240), ESCAPED: (160, 215)}
SHAFT = (18, 22, 17, 27)            # the hook's shaft (x0, x1, y0, y1): full
BROW = (13, 26, 8, 14)              # the skull's forehead: full – the door of "escaped" is hollow there
TOP = (14, 26, 11, 16)              # the carried figure's back: full
SHAFT_FULL, BROW_FULL, BROW_HOLLOW, TOP_FULL = 0.7, 0.6, 0.35, 0.6
# no symbol, but white like a symbol's (one this program does not know, half a symbol) – unclear, no portrait:
# as many cells as a symbol, most of the white without any colour and evenly bright (measured: symbols 0.74…0.87
# and 0.56…0.73, a portrait's light hair or skin 0.11…0.45 and 0.19…0.47)
ODD_CELLS = (80, 240)
PURE_S = 30
ODD_PURE, ODD_EVEN = 0.6, 0.45

# ---- injured: bright red scratches run from bottom left to top right past the portrait – red in both corners.
# They pulse: measured 0.05…0.23 bottom left and 0.05…0.16 top right; healthy 0.00 in at least one of them (a red
# cap is darker and lies in neither)
SCRATCH_A = (2, 13, 23, 35)         # cells x0, x1, y0, y1: bottom left
SCRATCH_B = (27, 38, 5, 17)         # top right
SCRATCH_S, SCRATCH_V = 150, 110
SCRATCH_MIN, SCRATCH_NONE = 0.04, 0.02      # both corners this red: injured; one below the second: healthy

# ---- the bar under the name: red while on the hook (two parts) or on the ground (one)
# (measured: px rows 34…43 below the centre, from 1.06 to 2.86 portraits right of it). A thin band – a red wall or
# a field behind the list is red above and below it too
BAR_X = (76, 208)                   # px right of the centre
BAR_Y = (33, 45)                    # px below it: the band
BAR_EDGE = ((29, 32), (47, 51))     # … and the rows above and below it, which are not red
BAR_S, BAR_V = 110, 38
BAR_ROWS = 4                        # this many rows of the band, each red over BAR_RUN of the width
BAR_RUN = 0.12
BAR_CLEAR = 0.04                    # the rows around it: less red than this

# ---- the hook strokes above the name
STROKE_X = {True: 80.0, False: 131.5}   # the first stroke's centre, px right of the portrait's: killer, survivor
STROKE_PITCH = 10.0
STROKE_Y = (-23, -7)                # the part of a stroke that is always lit (it spans −26…−4)
STROKE_ABOVE = (-34, -30)
STROKE_GAIN = 40                    # brighter than the gap beside it by this much (measured 70…240)
STROKE_RATIO = 1.8
STROKE_EVEN = 0.55                  # every row of the stroke at least this share of its mean
STROKE_DARK = 90                    # the gaps darker than this, else the strokes cannot be told from the picture


def box(grid, width: int, height: int, first_row: int = 0) -> tuple:
    """The part of a ``width`` × ``height`` picture the list's rows ``first_row``…3 take (x, y, w, h in px, inside
    the picture): what the worker grabs for one look. ``grid`` = loadouts.list_grid."""
    gx, gy, step, side = grid
    s = side * height
    x0, x1 = gx * width + CUT[0] * s, gx * width + CUT[1] * s
    y0 = (gy + first_row * step) * height + CUT[2] * s
    y1 = (gy + (ROWS - 1) * step) * height + CUT[3] * s
    x0, y0 = max(0, int(x0) - 1), max(0, int(y0) - 1)
    x1, y1 = min(width, int(x1) + 2), min(height, int(y1) + 2)
    return x0, y0, max(0, x1 - x0), max(0, y1 - y0)


def row_cut(frame, cx: float, cy: float, side: float):
    """The row whose portrait has its centre at (cx, cy) px of ``frame`` and is ``side`` px wide, as a picture of
    CUT_W × CUT_H px (the portrait SIDE px) – None when it does not lie in the frame."""
    import cv2
    h, w = frame.shape[:2]
    x0, x1 = cx + CUT[0] * side, cx + CUT[1] * side
    y0, y1 = cy + CUT[2] * side, cy + CUT[3] * side
    a, b, c, d = int(round(x0)), int(round(x1)), int(round(y0)), int(round(y1))
    if side < 8 or a < 0 or c < 0 or b > w or d > h or b - a < 8 or d - c < 8:
        return None
    cut = frame[c:d, a:b]
    if cut.shape[1] == CUT_W and cut.shape[0] == CUT_H:
        return cut
    return cv2.resize(cut, (CUT_W, CUT_H), interpolation=cv2.INTER_AREA if side > SIDE else cv2.INTER_LINEAR)


def _cells(mask) -> np.ndarray:
    """``mask`` (2·CELLS px a side) as CELLS × CELLS cells: a cell counts with two of its four px."""
    m = mask.reshape(CELLS, 2, CELLS, 2).sum(axis=(1, 3))
    return m >= 2


def _full(cells, part) -> float:
    x0, x1, y0, y1 = part
    return float(cells[y0:y1, x0:x1].mean())


def _fits(lo, hi, want) -> bool:
    return abs(lo - want[0]) <= SHAPE_TOL and abs(hi - want[1]) <= SHAPE_TOL


def _red(hsv, s_min: int, v_min: int):
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return ((h <= 8) | (h >= 172)) & (s > s_min) & (v > v_min)


def symbol(cut):
    """What stands at the portrait's place: (a state of SHAPES | "" for no symbol | None for not clear, the white
    cells)."""
    import cv2
    icon = cut[CY - ICON:CY + ICON, CX - ICON:CX + ICON]
    hsv = cv2.cvtColor(icon, cv2.COLOR_BGR2HSV)
    s, v = hsv[..., 1], hsv[..., 2]
    grey = s < GREY_S
    if _red(hsv, RED_S, RED_V).mean() > BURST:
        return None, None
    if not grey.any():
        return "", None
    top = float(np.percentile(v[grey], 99.5))
    cells = _cells(grey & (v > max(WHITE_MIN, WHITE_SHARE * top)))
    n = int(cells.sum())
    if n < min(c[0] for c in COUNT.values()):
        return "", cells
    ys, xs = np.nonzero(cells)
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    fits = [k for k, (bx, by) in SHAPES.items()
            if COUNT[k][0] <= n <= COUNT[k][1] and _fits(x0, x1, bx) and _fits(y0, y1, by)]
    if fits:
        if DOWNED in fits:
            return DOWNED, cells
        if CARRIED in fits and _full(cells, TOP) >= TOP_FULL:
            return CARRIED, cells
        brow = _full(cells, BROW)
        if DEAD in fits and brow >= BROW_FULL:
            return DEAD, cells
        if HOOKED in fits and _full(cells, SHAFT) >= SHAFT_FULL and brow < BROW_HOLLOW:
            return HOOKED, cells
        if ESCAPED in fits and brow < BROW_HOLLOW and _full(cells, SHAFT) < SHAFT_FULL:
            return ESCAPED, cells
    if ODD_CELLS[0] <= n <= ODD_CELLS[1]:
        lit = grey & (v > max(WHITE_MIN, WHITE_SHARE * top))
        count = max(1, int(lit.sum()))
        if (int((lit & (s < PURE_S)).sum()) >= ODD_PURE * count
                and int((lit & (v > 0.85 * top)).sum()) >= ODD_EVEN * count):
            return None, cells                   # white like a symbol's that is none of them
    return "", cells


def scratched(cut):
    """Red scratches over the portrait (injured): True / False, None when not clear."""
    import cv2
    icon = cut[CY - ICON:CY + ICON, CX - ICON:CX + ICON]
    red = _cells(_red(cv2.cvtColor(icon, cv2.COLOR_BGR2HSV), SCRATCH_S, SCRATCH_V))
    a, b = _full(red, SCRATCH_A), _full(red, SCRATCH_B)
    if a >= SCRATCH_MIN and b >= SCRATCH_MIN:
        return True
    return False if min(a, b) < SCRATCH_NONE else None


def bar(cut) -> bool:
    """A red bar under the name – the survivor is on the hook or on the ground (or was a moment ago)."""
    import cv2
    y0, y1 = CY + BAR_EDGE[0][0], CY + BAR_EDGE[1][1]
    part = cut[y0:y1, CX + BAR_X[0]:CX + BAR_X[1]]
    red = _red(cv2.cvtColor(part, cv2.COLOR_BGR2HSV), BAR_S, BAR_V).mean(axis=1)

    def rows(a, b):
        return red[CY + a - y0:CY + b - y0]
    if int((rows(*BAR_Y) >= BAR_RUN).sum()) < BAR_ROWS:
        return False
    return all(float(rows(a, b).max()) < BAR_CLEAR for a, b in BAR_EDGE)


def _stroke(grey, x: float):
    """A hook stroke with its centre ``x`` px right of the portrait's: True / False, None when the place is too
    bright to tell."""
    best = False
    for dx in (-1, 0, 1):
        c = CX + int(round(x)) + dx
        y0, y1 = CY + STROKE_Y[0], CY + STROKE_Y[1]
        core = grey[y0:y1, c - 1:c + 2].mean(axis=1)
        side = (float(grey[y0:y1, c - 5:c - 3].mean()), float(grey[y0:y1, c + 4:c + 6].mean()))
        above = float(grey[CY + STROKE_ABOVE[0]:CY + STROKE_ABOVE[1], c - 1:c + 2].mean())
        a, b = float(core.mean()), max(side)
        if b >= STROKE_DARK:
            return None
        if (a - b >= STROKE_GAIN and a >= STROKE_RATIO * b and float(core.min()) >= STROKE_EVEN * a
                and above <= 0.6 * a):
            best = True
    return best


def strokes(cut, killer) -> int | None:
    """The hook stage the strokes above the name show: 0, 1, 2 – None when not clear. ``killer``: the list as the
    killer sees it (True), as a survivor (False: the strokes stand further right, after the action symbol's
    place), None = not known (both places are tried)."""
    import cv2
    grey = cv2.cvtColor(cut, cv2.COLOR_BGR2GRAY).astype(np.float32)
    found = None
    for side in ((True, False) if killer is None else (bool(killer),)):
        first, second = _stroke(grey, STROKE_X[side]), _stroke(grey, STROKE_X[side] + STROKE_PITCH)
        if first is None or second is None:
            return None
        if second and not first:
            return None
        n = int(first) + int(second)
        if n:
            return n if found in (None, 0) else None     # strokes at both places: not clear
        found = 0
    return found


def read_row(cut, killer=None) -> tuple:
    """(state | None, hook stage | None) of one row (row_cut)."""
    if cut is None:
        return None, None
    stage = strokes(cut, killer)
    state, _cells_ = symbol(cut)
    if state == "":
        # a portrait – but never while the red bar of the hook or the ground is there (the symbol was not clear)
        hurt = scratched(cut)
        state = None if hurt is None or bar(cut) else (INJURED if hurt else HEALTHY)
    return state, stage


def read(frame, grid, killer=None, first_row: int = 0, size=None, origin=(0, 0)) -> list:
    """The list's four rows as [(state, stage)]: ``grid`` = loadouts.list_grid of the whole picture ``size``
    (width, height; default: ``frame`` is the whole picture), ``origin`` = where ``frame`` lies in it (box). Rows
    above ``first_row`` are not read: (None, None)."""
    fh, fw = frame.shape[:2]
    width, height = size or (fw, fh)
    gx, gy, step, side = grid
    out = []
    for k in range(ROWS):
        if k < first_row:
            out.append((None, None))
            continue
        cut = row_cut(frame, gx * width - origin[0], (gy + k * step) * height - origin[1], side * height)
        out.append(read_row(cut, killer))
    return out


class Tracker:
    """The rows' confirmed states over the looks of one round. A change counts after ``LOOKS`` equal looks in a
    row; ``None`` neither confirms nor clears. A hook stage only rises; a dead or escaped survivor stays so."""
    LOOKS = 2

    def __init__(self):
        self.states = [None] * ROWS
        self._stages = [None] * ROWS
        self._pend = [[None, 0] for _ in range(ROWS)]
        self._pend_stage = [[None, 0] for _ in range(ROWS)]
        self.unhooks = 0
        self.downs = 0
        self.looks = 0

    def stages(self) -> tuple:
        """The hook stage of each row (0, 1, 2), None while it was never read."""
        return tuple(self._stages)

    def feed(self, t: float, rows) -> list:
        """One look (read). Returns what it confirmed: [("unhook" | "down" | "state" | "stage", row)] – empty when
        nothing changed."""
        self.looks += 1
        events = []
        for k, (state, stage) in enumerate(list(rows)[:ROWS]):
            if state is not None and self.states[k] not in GONE and self._seen(k, state, stage):
                events += self._state(k, state)
            if stage is not None:
                p = self._pend_stage[k]
                p[0], p[1] = (stage, p[1] + 1) if p[0] == stage else (stage, 1)
                now = self._stages[k]
                if p[1] >= self.LOOKS and (now is None or stage > now):
                    self._stages[k] = stage
                    events.append(("stage", k))
        return events

    def _seen(self, k: int, state: str, stage) -> bool:
        """A portrait says little – DBD hides the whole list at times, and a picture without it reads as four
        healthy survivors. So a portrait counts only while the row's hook strokes are there as before, and after
        the hook only with a stroke in the same look (a survivor on the hook always has one)."""
        if state not in (HEALTHY, INJURED):
            return True
        known = self._stages[k]
        if self.states[k] == HOOKED:
            return stage is not None and stage >= 1 and (known is None or stage >= known)
        return not known or (stage is not None and stage >= known)

    def _state(self, k: int, state: str) -> list:
        before = self.states[k]
        p = self._pend[k]
        if state == before:
            p[0], p[1] = None, 0
            return []
        p[0], p[1] = (state, p[1] + 1) if p[0] == state else (state, 1)
        if p[1] < self.LOOKS:
            return []
        self.states[k] = state
        p[0], p[1] = None, 0
        out = [("state", k)]
        if before == HOOKED and state not in GONE:
            self.unhooks += 1
            out.append(("unhook", k))
        if state == DOWNED and before in (HEALTHY, INJURED):
            self.downs += 1
            out.append(("down", k))
        return out
