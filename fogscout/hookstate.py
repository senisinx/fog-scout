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
    "cage": ((11, 30), (5, 33)),        # a killer's cage instead of the hook: counts as on the hook
    "exile": ((12, 28), (4, 27)),       # The Judgement's exile (user: "die Figur ist der Haken"): on the hook
}
# a symbol's white cells (measured, 5th…95th percentile: on the ground 97…110, carried 138…157, hook 101…119,
# dead 200…218, escaped about 186, cage 139…157)
COUNT = {DOWNED: (80, 130), CARRIED: (115, 180), HOOKED: (80, 140), DEAD: (175, 240), ESCAPED: (160, 215),
         "cage": (125, 175), "exile": (90, 135)}         # exile: measured 105…117 over 19 looks
# some killers draw a frame around the symbol (barbed wire, measured at 2…3 cells wide just outside the portrait):
# with that much white outside INNER cells from the centre, the symbol is read once more without it
INNER = 16
FRAME_MIN = 1                       # any white outside: the inner read needs a symbol's pure white anyway
SHAFT = (18, 22, 17, 27)            # the hook's shaft (x0, x1, y0, y1): full
BROW = (13, 26, 8, 14)              # the skull's forehead: full – the door of "escaped" is hollow there
TOP = (14, 26, 11, 16)              # the carried figure's back: full
SHAFT_FULL, BROW_FULL, BROW_HOLLOW, TOP_FULL = 0.7, 0.6, 0.35, 0.6
# no symbol, but white like a symbol's (one this program does not know, half a symbol) – unclear, no portrait:
# as many cells as a symbol, most of the white without any colour and evenly bright (measured: symbols 0.74…0.87
# and 0.56…0.73, a portrait's light hair or skin 0.11…0.45 and 0.19…0.47)
ODD_CELLS = (80, 240)
# 1.57.141 (video test, Eyrie of Crows as a survivor: oneself on the ground read as "not clear" for 11 s – a white
# needle stood at 12 o'clock above the figure, its own piece apart from it, and pulled the box up to cell 6): a thin
# piece apart from the rest – at most this many cells across and this many in all – is left out for "on the ground"
NEEDLE_W, NEEDLE_CELLS = 3, 20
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
# measured: the first stroke's centre 80 px right of the portrait's as the killer sees the list, 131.5 px as a
# survivor (after the action symbol's place), further right after a status symbol – looked for in STROKE_SEARCH
STROKE_SEARCH = (68, 216)
STROKE_PITCH = 10.0
STROKE_PITCH_TOL = 2.5
STROKE_Y = (-23, -7)                # the part of a stroke that is always lit (it spans −26…−4)
STROKE_ABOVE = (-34, -30)
STROKE_SAT = 140                    # a stroke is white: less colour than this
STROKE_ABOVE_SHARE = 0.5            # above a stroke: at most halfway from the background to the stroke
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
    lit = grey & (v > max(WHITE_MIN, WHITE_SHARE * top))
    cells = _cells(lit)
    found = _shape(cells, _pure(lit, s, v, top))
    if found is None:
        outside = cells & ~_INSIDE
        if int(outside.sum()) >= FRAME_MIN:                  # a frame around the symbol: read what is inside
            inner = cells & _INSIDE
            inside = lit & _INSIDE_PX
            pure = _pure(inside, s, v, top)
            found = _shape(inner, pure) if pure else None    # only a symbol's white – never light hair inside
            if found is not None or _odd(inside, s, v, top, inner):
                return found, inner
    if found is not None:
        return found, cells
    return (None if _odd(lit, s, v, top, cells) else ""), cells


_YY, _XX = np.mgrid[0:CELLS, 0:CELLS]
_INSIDE = np.hypot(_XX - (CELLS - 1) / 2, _YY - (CELLS - 1) / 2) <= INNER
_INSIDE_PX = np.repeat(np.repeat(_INSIDE, 2, 0), 2, 1)


def _pure(lit, s, v, top) -> bool:
    """The white is a symbol's: mostly without any colour and evenly bright (measured: symbols 0.74…0.87 and
    0.56…0.73, a portrait's light hair or skin 0.11…0.45 and 0.19…0.47)."""
    count = max(1, int(lit.sum()))
    return bool(int((lit & (s < PURE_S)).sum()) >= ODD_PURE * count
                and int((lit & (v > 0.85 * top)).sum()) >= ODD_EVEN * count)


def _shape(cells, pure: bool = True):
    """The state whose symbol the white ``cells`` are, else None. The cage only with ``pure`` white (its box is a
    portrait's)."""
    n = int(cells.sum())
    if n < min(c[0] for c in COUNT.values()):
        return None
    ys, xs = np.nonzero(_joined(cells))
    if not len(xs):
        return None
    x0, x1, y0, y1 = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    fits = [k for k, (bx, by) in SHAPES.items()
            if COUNT[k][0] <= n <= COUNT[k][1] and _fits(x0, x1, bx) and _fits(y0, y1, by)]
    if not fits:
        return DOWNED if _downed_without_needle(cells) else None
    if DOWNED in fits:
        return DOWNED
    if CARRIED in fits and _full(cells, TOP) >= TOP_FULL:
        return CARRIED
    brow = _full(cells, BROW)
    if DEAD in fits and brow >= BROW_FULL:
        return DEAD
    if HOOKED in fits and _full(cells, SHAFT) >= SHAFT_FULL and brow < BROW_HOLLOW:
        return HOOKED
    if ESCAPED in fits and brow < BROW_HOLLOW and _full(cells, SHAFT) < SHAFT_FULL:
        return ESCAPED
    if "cage" in fits and pure:
        return HOOKED
    if "exile" in fits and pure:
        return HOOKED
    return None


def _downed_without_needle(cells) -> bool:
    """1.57.141: the ground symbol once a thin piece apart from it (a timer's needle) is left out – only "on the
    ground" is read that way, every other symbol as before."""
    import cv2
    joined = _joined(cells).astype(np.uint8)
    n, labels, stats, _c = cv2.connectedComponentsWithStats(joined, connectivity=8)
    if n < 3:                                   # one piece (or none): nothing to leave out
        return False
    keep = joined.astype(bool)
    dropped = False
    for k in range(1, n):
        w, h, area = stats[k, cv2.CC_STAT_WIDTH], stats[k, cv2.CC_STAT_HEIGHT], stats[k, cv2.CC_STAT_AREA]
        if min(w, h) <= NEEDLE_W and area <= NEEDLE_CELLS:
            keep &= labels != k
            dropped = True
    if not dropped:
        return False
    left = cells & keep
    count = int(left.sum())
    ys, xs = np.nonzero(left)
    if not len(xs) or not COUNT[DOWNED][0] <= count <= COUNT[DOWNED][1]:
        return False
    bx, by = SHAPES[DOWNED]
    return _fits(int(xs.min()), int(xs.max()), bx) and _fits(int(ys.min()), int(ys.max()), by)


def _joined(cells):
    """The cells with at least one lit neighbour – the box of a symbol leaves out stray dots of a frame or the
    picture behind it."""
    c = cells.astype(np.uint8)
    p = np.pad(c, 1)
    near = sum(p[1 + dy:1 + dy + CELLS, 1 + dx:1 + dx + CELLS]
               for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
    return cells & (near > 0)


def _odd(lit, s, v, top, cells) -> bool:
    """White like a symbol's that is none of them – not clear, and no portrait either."""
    return ODD_CELLS[0] <= int(cells.sum()) <= ODD_CELLS[1] and _pure(lit, s, v, top)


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


def _stroke_columns(grey, sat=None):
    """Per px column of the search range: (stroke here?, too bright to tell?). ``sat``: the cut's saturation – a
    stroke is white; on a bright, coloured background the empty stroke places show dark and the background
    between them looks like a stroke (measured: strokes ≤ 118, such gaps 159…207)."""
    y0, y1 = CY + STROKE_Y[0], CY + STROKE_Y[1]
    xs = np.arange(CX + STROKE_SEARCH[0], CX + STROKE_SEARCH[1])
    band = grey[y0:y1]
    core = (band[:, xs - 1] + band[:, xs] + band[:, xs + 1]) / 3             # rows × columns
    a = core.mean(axis=0)
    side = np.maximum((band[:, xs - 5] + band[:, xs - 4]).mean(axis=0) / 2,
                      (band[:, xs + 4] + band[:, xs + 5]).mean(axis=0) / 2)
    above = grey[CY + STROKE_ABOVE[0]:CY + STROKE_ABOVE[1]][:, xs].mean(axis=0)
    like = ((a - side >= STROKE_GAIN) & (a >= STROKE_RATIO * side) & (core.min(axis=0) >= STROKE_EVEN * a)
            & (side < STROKE_DARK))
    if sat is not None:
        sb = sat[y0:y1]
        like &= ((sb[:, xs - 1] + sb[:, xs] + sb[:, xs + 1]) / 3).mean(axis=0) < STROKE_SAT
    ok = like & (above <= side + STROKE_ABOVE_SHARE * (a - side))        # a stroke ends: dark above it
    # a stroke-like column with light above it: something bright over the line – the stage cannot be told
    unsure = bool((like & ~ok).any()) or float(np.median(band[:, xs])) >= STROKE_DARK
    return xs - CX, ok, unsure


# 1.57.143 (user: "die falsche Rolle bei Dead Dawg fixen" – queued as killer meanwhile, played survivor, ended
# through SPECTATE without a result screen): where the strokes sit says whose list it is – 80 px right of the
# portrait as the killer sees it, 132 px as a survivor (the action symbol's place in front). Measured at 1 look/s on
# 11 recordings: killer rounds 99.4–99.9 % of the reads ≤ ROLE_KILLER_MAX, survivor rounds 100 % in ROLE_SURVIVOR
ROLE_KILLER_MAX = 105
ROLE_SURVIVOR = (118, 150)
ROLE_MIN_LOOKS = 6                 # reads (row × look) a role needs …
ROLE_SHARE = 0.9                   # … and this share of all reads


def _stroke_centres(cut):
    """(centres of the lit strokes on the name line relative to the portrait's centre, too bright to tell?)."""
    import cv2
    grey = cv2.cvtColor(cut, cv2.COLOR_BGR2GRAY).astype(np.float32)
    sat = cv2.cvtColor(cut, cv2.COLOR_BGR2HSV)[..., 1].astype(np.float32)
    xs, ok, bright = _stroke_columns(grey, sat)
    centres = []
    run = []
    for x, hit in zip(xs.tolist(), ok.tolist()):
        if hit and (not run or x - run[-1] <= 2):
            run.append(x)
            continue
        if run:
            centres.append(sum(run) / len(run))
        run = [x] if hit else []
    if run:
        centres.append(sum(run) / len(run))
    return centres, bright


def _stage(centres, bright):
    """(hook stage 0/1/2 or None, x of its first stroke or None)."""
    if not centres:
        return (None if bright else 0), None
    last = centres[-1]
    near = [c for c in centres[:-1] if last - c <= STROKE_PITCH * 2.6]
    if not near:
        return 1, last
    if len(near) == 1 and abs(last - near[0] - STROKE_PITCH) <= STROKE_PITCH_TOL:
        return 2, near[0]
    return None, None


def strokes(cut, killer=None) -> int | None:
    """The hook stage the strokes above the name show: 0, 1, 2 – None when not clear. The strokes are the last
    thing on that line: after the action symbol (as a survivor) and any status symbols, so they are looked for
    over the whole line and the rightmost ones count – 1.57.121: a status symbol shifts them right. ``killer`` is
    kept for the callers; the search needs no role."""
    return _stage(*_stroke_centres(cut))[0]


def role_of(first) -> str | None:
    """1.57.143: "killer" / "survivor" from where the first hook stroke sits (_stage), None in between or none."""
    if not isinstance(first, (int, float)) or first != first:
        return None
    if first <= ROLE_KILLER_MAX:
        return "killer"
    if ROLE_SURVIVOR[0] <= first <= ROLE_SURVIVOR[1]:
        return "survivor"
    return None


def read_row(cut, killer=None, hint=None) -> tuple:
    """(state | None, hook stage | None) of one row (row_cut). 1.57.143: ``hint`` (a list) gets the role the
    strokes' place tells (role_of) appended."""
    if cut is None:
        if hint is not None:
            hint.append(None)
        return None, None
    stage, first = _stage(*_stroke_centres(cut))
    if hint is not None:
        hint.append(role_of(first) if stage else None)
    state, _cells_ = symbol(cut)
    if state == "":
        # a portrait – but never while the red bar of the hook or the ground is there (the symbol was not clear)
        hurt = scratched(cut)
        state = None if hurt is None or bar(cut) else (INJURED if hurt else HEALTHY)
    return state, stage


def read(frame, grid, killer=None, first_row: int = 0, size=None, origin=(0, 0), hints=None) -> list:
    """The list's four rows as [(state, stage)]: ``grid`` = loadouts.list_grid of the whole picture ``size``
    (width, height; default: ``frame`` is the whole picture), ``origin`` = where ``frame`` lies in it (box). Rows
    above ``first_row`` are not read: (None, None). 1.57.143: ``hints`` (a list) gets each read row's role_of."""
    fh, fw = frame.shape[:2]
    width, height = size or (fw, fh)
    gx, gy, step, side = grid
    out = []
    for k in range(ROWS):
        if k < first_row:
            out.append((None, None))
            continue
        cut = row_cut(frame, gx * width - origin[0], (gy + k * step) * height - origin[1], side * height)
        out.append(read_row(cut, killer, hints))
    return out


class Tracker:
    """The rows' confirmed states over the looks of one round. A change counts after ``LOOKS`` equal looks in a
    row; ``None`` neither confirms nor clears. A hook stage only rises; a dead or escaped survivor stays so."""
    LOOKS = 2

    def __init__(self):
        self.states = [None] * ROWS
        self._stages = [None] * ROWS
        self._pend = [[None, 0, None] for _ in range(ROWS)]          # [state, equal looks, time of the first]
        self._pend_stage = [[None, 0, None] for _ in range(ROWS)]
        # 1.57.143 (user: the marks sat 1.5–3 s late in the clip): the look time when a confirmed state / stage was
        # first seen – a mark belongs there, not at the look that confirmed it (LOOKS later)
        self.state_at = [None] * ROWS
        self.stage_at = [None] * ROWS
        self.role_votes = {"killer": 0, "survivor": 0}      # 1.57.143: role_of of every read row with strokes
        self.unhooks = 0
        self.downs = 0
        self.hits = 0                       # 1.57.139: healthy → injured
        self._blind = [False] * ROWS        # … healed in a look that read all four healthy (the list hidden?)
        self._all_healthy = False
        self._shown = True                  # FSC-0097: the last round-end look saw the trial (list_shown)
        self._healed = [None] * ROWS        # … (state, state_at) before a row turned healthy since that look
        self.looks = 0
        self.endgame = None                 # 1.57.123: "orange" / "grey" once the collapse bar was seen twice
        self._pend_end = [None, 0]

    def feed_role(self, hints) -> None:
        """1.57.143: one look's role_of per row (None = nothing told)."""
        for h in hints or ():
            if h in self.role_votes:
                self.role_votes[h] += 1

    def role(self) -> str | None:
        """1.57.143: the role the strokes' place told over the round – ROLE_MIN_LOOKS reads and ROLE_SHARE of all,
        else None (a round without a hook tells nothing)."""
        total = sum(self.role_votes.values())
        if total < ROLE_MIN_LOOKS:
            return None
        best = max(self.role_votes, key=self.role_votes.get)
        return best if self.role_votes[best] >= ROLE_SHARE * total else None

    def stages(self) -> tuple:
        """The hook stage of each row (0, 1, 2), None while it was never read."""
        return tuple(self._stages)

    def feed_endgame(self, kind) -> bool:
        """One look at the top of the picture (endgame): True when it confirmed a change. Once the collapse runs it
        runs until the round ends – a look without the bar (covered, a flash) changes nothing."""
        if kind is None:
            return False
        p = self._pend_end
        p[0], p[1] = (kind, p[1] + 1) if p[0] == kind else (kind, 1)
        if p[1] >= self.LOOKS and kind != self.endgame:
            self.endgame = kind
            return True
        return False

    def list_shown(self, shown: bool) -> None:
        """FSC-0097: what the round-end look (about once a second, taken after the looks fed so far) says about the
        list. ``shown`` False = result screen, menu or lobby: there is no list, which reads as four healthy survivors.
        A row that turned healthy since the last look at the trial goes back to what it was – the screen may have
        changed right after that look – and no portrait counts until the trial is seen again."""
        for k, was in enumerate(self._healed):
            if not shown and was is not None and self.states[k] == HEALTHY:
                self.states[k], self.state_at[k] = was
            if not shown and self._pend[k][0] == HEALTHY:
                self._pend[k] = [None, 0, None]
        self._healed = [None] * ROWS
        self._shown = bool(shown)

    def feed(self, t: float, rows) -> list:
        """One look (read). Returns what it confirmed: [("unhook" | "down" | "hit" | "state" | "stage", row)] – empty
        when nothing changed. 1.57.139: "hit" = healthy → injured (a hit on an injured survivor is a "down")."""
        self.looks += 1
        events = []
        rows = list(rows)[:ROWS]
        self._all_healthy = len(rows) == ROWS and all(state == HEALTHY for state, _stage in rows)
        for k, (state, stage) in enumerate(rows):
            if state is not None and self.states[k] not in GONE and self._seen(k, state, stage):
                events += self._state(k, state, t)
            if stage is not None:
                p = self._pend_stage[k]
                p[0], p[1], p[2] = (stage, p[1] + 1, p[2]) if p[0] == stage else (stage, 1, t)
                now = self._stages[k]
                if p[1] >= self.LOOKS and (now is None or stage > now):
                    self._stages[k] = stage
                    self.stage_at[k] = p[2]
                    events.append(("stage", k))
        return events

    def _seen(self, k: int, state: str, stage) -> bool:
        """A portrait says little – DBD hides the whole list at times, and a picture without it reads as four
        healthy survivors. So a portrait counts only while the row's hook strokes are there as before, and after
        the hook only injured (DBD unhooks a survivor injured; a healthy portrait there is a symbol misread – a dim
        hook, a cage in the dark) and with a stroke in the same look (a survivor on the hook always has one)."""
        if state not in (HEALTHY, INJURED):
            return True
        if not self._shown:
            return False                          # FSC-0097: not the trial (list_shown)
        known = self._stages[k]
        if self.states[k] == HOOKED and state == HEALTHY:
            return False                          # off the hook a survivor is always injured: a misread symbol
        if self.states[k] == HOOKED:
            return stage is not None and stage >= 1 and (known is None or stage >= known)
        return not known or (stage is not None and stage >= known)

    def _state(self, k: int, state: str, t: float) -> list:
        before = self.states[k]
        p = self._pend[k]
        if state == before:
            p[0], p[1], p[2] = None, 0, None
            return []
        p[0], p[1], p[2] = (state, p[1] + 1, p[2]) if p[0] == state else (state, 1, t)
        if p[1] < self.LOOKS:
            return []
        if state == HEALTHY and before is not None:
            self._healed[k] = (before, self.state_at[k])
        self.states[k] = state
        self.state_at[k] = p[2]
        p[0], p[1], p[2] = None, 0, None
        out = [("state", k)]
        if before == HOOKED and state not in GONE:
            self.unhooks += 1
            out.append(("unhook", k))
        if state == DOWNED and before in (HEALTHY, INJURED):
            self.downs += 1
            out.append(("down", k))
        # 1.57.139 (user: "Gern" – hits as marks too). DBD hides the list at times, which reads as four healthy
        # survivors: an injured one "healed" in such a look and injured again is no hit (a real hit may be missed –
        # never a made-up one)
        blind = self._blind[k]
        self._blind[k] = before == INJURED and state == HEALTHY and self._all_healthy
        if state == INJURED and before == HEALTHY and not blind:
            self.hits += 1
            out.append(("hit", k))
        return out


# ------------------------------------------------------------------ the Endgame Collapse bar (1.57.123)
# User: "Wenn alle Ausgänge offen sind (orangene Leiste am oberen Rand …) ist der Endurance timer niedriger" – and
# "wenn jemand hängt wird die Leiste grau, da der Timer dann halb so schnell ist; wenn niemand hängt orange".
# Measured on the user's recordings (3440×1440, 16:9 picture 2560 px wide from x 440): a red tip at x 916…925, the
# bar from there to x 2515, its band y 44…50 – filled orange (hue 5…25, saturation ≥ 170) or silver (saturation
# ≤ 60) from the tip on, the rest a dark band. Shares of the 16:9 picture:
EG_TIP = (0.183, 0.196)             # x of the red tip
EG_START = (0.198, 0.214)           # x right of it: always filled while the collapse runs
EG_LINE = (0.20, 0.80)              # x the whole bar spans
EG_BAND = (0.0306, 0.0347)          # y of the band (44…50 px of 1440)
EG_ABOVE = (0.0215, 0.0250)         # y of rows above …
EG_BELOW = (0.0430, 0.0465)         # … and below it
EG_TIP_Y = (0.024, 0.044)           # y the tip spans (34…64 px)
EG_TIP_RED = 0.25                   # red share of a tip row …
EG_TIP_ROWS = 0.8                   # … in this share of its rows (it tapers at the top)
EG_GAIN = 1.3                       # filled band this much brighter than the rows around it, or …
EG_SAT_APART = 60                   # … its colour this much apart from theirs (silver on a bright background)
EG_APART = 20                       # along the bar: band and the rows around it differ by this much in
EG_SAT_LINE = 50                    # brightness or this much in colour …
EG_SHARE = 0.6                      # … in this share of the columns (measured 0.60…0.85 on real bars)


def _box(frame, xs, ys, width, height, origin):
    vw = min(width, height * 16 / 9)
    vx = (width - vw) / 2
    x0, x1 = int(vx + xs[0] * vw - origin[0]), int(vx + xs[1] * vw - origin[0])
    y0, y1 = int(ys[0] * height - origin[1]), int(round(ys[1] * height - origin[1]))
    if x0 < 0 or y0 < 0 or x1 > frame.shape[1] or y1 > frame.shape[0] or x1 <= x0 or y1 <= y0:
        return None
    return frame[y0:y1, x0:x1]


def endgame_box(width: int, height: int) -> tuple:
    """The part of the picture the bar lies in (x, y, w, h px): what the worker grabs for one look."""
    vw = min(width, height * 16 / 9)
    vx = (width - vw) / 2
    x0, x1 = int(vx + EG_TIP[0] * vw) - 2, int(vx + EG_LINE[1] * vw) + 2
    y0, y1 = int(EG_ABOVE[0] * height) - 2, \
        max(int(EG_TIP_Y[1] * height) + 4, int(round(EG_BELOW[1] * height)))      # 1.57.174: 2160p was 1 px short
    return max(0, x0), max(0, y0), min(width, x1) - max(0, x0), min(height, y1) - max(0, y0)


def endgame(frame, width=None, height=None, origin=(0, 0)):
    """The Endgame Collapse bar at the top: "orange" (it runs), "grey" (half speed – somebody is on the hook) or
    None (no bar). ``frame`` = the whole picture, or a part of it from ``origin`` (endgame_box)."""
    import cv2
    h, w = frame.shape[:2]
    width, height = width or w, height or h
    parts = {}
    for name, xs, ys in (("tip", EG_TIP, EG_TIP_Y), ("start", EG_START, EG_BAND), ("start_a", EG_START, EG_ABOVE),
                         ("start_b", EG_START, EG_BELOW), ("line", EG_LINE, EG_BAND), ("line_a", EG_LINE, EG_ABOVE),
                         ("line_b", EG_LINE, EG_BELOW)):
        part = _box(frame, xs, ys, width, height, origin)
        if part is None:
            return None
        parts[name] = part
    tip = cv2.cvtColor(parts["tip"], cv2.COLOR_BGR2HSV)
    if float((_red(tip, 150, 90).mean(axis=1) >= EG_TIP_RED).mean()) < EG_TIP_ROWS:
        return None
    hsv = cv2.cvtColor(parts["start"], cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32)
    hue, sat, val = float(np.median(hsv[:, 0])), float(hsv[:, 1].mean()), float(hsv[:, 2].mean())
    near = [cv2.cvtColor(parts[k], cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32) for k in ("start_a", "start_b")]
    around = max(float(n[:, 2].mean()) for n in near)
    sat_around = sum(float(n[:, 1].mean()) for n in near) / 2
    if val < EG_GAIN * around and abs(sat - sat_around) < EG_SAT_APART:
        return None
    kind = "orange" if 5 <= hue <= 28 and sat >= 170 else "grey" if sat <= 60 else None
    if kind is None:
        return None
    def cols(k, ch):
        return cv2.cvtColor(parts[k], cv2.COLOR_BGR2HSV)[..., ch].astype(np.float32).mean(axis=0)
    band_v, band_s = cols("line", 2), cols("line", 1)
    apart = np.ones(len(band_v), bool)
    for k in ("line_a", "line_b"):
        v, s = cols(k, 2), cols(k, 1)
        n = min(len(v), len(apart))
        apart = apart[:n] & ((np.abs(band_v[:n] - v[:n]) >= EG_APART) | (np.abs(band_s[:n] - s[:n]) >= EG_SAT_LINE))
    return kind if float(apart.mean()) >= EG_SHARE else None
