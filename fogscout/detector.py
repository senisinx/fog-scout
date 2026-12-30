"""Map-banner detection.

When a trial starts, Dead by Daylight shows the map name bottom-left:

        FORGOTTEN RUINS                    <- map name, white, 1-2 lines
        ───────────────────────────        <- thin separator line, ~1/3 screen wide
        THE DECIMATED BORGO                <- realm name, grey

Pipeline per captured frame (only the bottom-left region is captured):

1. ``find_separator``: look for the thin bright horizontal line. That is a very
   specific shape (≈33 % of the screen width, 1-4 px thick) and costs a few
   milliseconds, so it runs at ~5 Hz all the time without OCR.
2. ``locate_text``: the map name sits directly above the line, the realm right
   below it. Their exact rows/extent are measured from the pixels, so UI scale,
   resolution and two-line names do not matter.
3. ``BannerReader``: both text lines go through the recognition network and
   every known (map, realm) pair is scored with the CTC lexicon scorer.
4. ``Accumulator``: scores of consecutive frames of the same banner are summed
   until one map is clearly ahead.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field

import cv2
import numpy as np

from .i18n import N_
from .ocr import LexiconScorer, Recognizer, best_path_logp
from .textnorm import MAIN, MODEL_FILES, fold_any, model_of, name_chars

# Part of the game frame that is captured for detection (fractions of w/h). 1.49.2: right edge 0.64 → 0.80 – the
# game does not wrap long names (user's Russian RPD East Wing ran past 0.64 of 3440; on 16:9 it ends near 0.71).
ROI = (0.0, 0.52, 0.80, 0.99)
# Separator line: (brighter than the rows around it by, at least this bright). The second pass only runs when
# the first finds nothing: a small game picture (window narrower than 16:9 shows the trial letterboxed, user
# screenshot 1718×1360 → picture ~858 px high) draws the hairline below one pixel, it comes out at grey ~55
# on a dark map instead of > 105. Unknown text still never maps to a wrong map (lexicon scoring).
SEPARATOR_PASSES = ((12, 105), (25, 40))
# 1.63.13 (user, low gamma: "erkennt es auch nicht die map"): the hairline's grey sinks with the picture's gamma – the
# first pass found the line of 3 of 10 real banners at gamma 1.3 and of none at 1.6, this one of all ten up to gamma 2.
# So faint a line is also found where no banner is: it counts only with a clean name (``_dim_banner``)
DIM_PASS = (8, 40)
DIM_NAME_CHARS = 8           # … a shorter name only with its realm below it ("GAME" in a menu fits The Game cleanly)
# Maps whose name in another script is an everyday word or a heading of a menu («Игра», «ゲームについて», «遊戲方式», «地下施設»,
# «精神病房»): at a faint line they always need their realm below them, however long the name is
EVERYDAY_NAMES = frozenset({"the-game", "underground-complex", "disturbed-ward"})
OTHERS_EVERY = 0.9           # s: after a look that found nothing, the other scripts' models rest this long (a line that stays)
DIM_LIFT = 0.6               # … read as it is, then with the picture lifted by this gamma (the letters' faint edges)
MAX_LINE = 0.80              # 1.49.2: longest banner line in 16:9 widths (was 0.60; Russian RPD ≈ 0.64)
SMALL_PICTURE_H = 1200       # the second pass only for pictures below this height (1440p reads fine with the first)
# 1.8.62: where the banner sits in a letterboxed picture when no line is found at all (user screenshot 1714×1360,
# RPD East Wing: the hairline is a grey ~95 over a tiled floor of ~97 – neither pass sees it). Same spot in the
# older Badham screenshot 1718×1359: separator at 0.903 of the picture between the bars, text from 0.05 of the
# width. (x0, y, length) – x0/length in widths, y in picture heights; a long length so long names fit the crop.
ANCHOR = (0.05, 0.903, 0.5)
ANCHOR_FIT = -3.0            # read at the anchor only counts as a banner when the name fits this well (real ≈ 0)


# --------------------------------------------------------------------------
# 1) separator line
# --------------------------------------------------------------------------
@dataclass
class Separator:
    y: int          # row in the image that was searched
    x0: int
    x1: int
    frac: float     # length relative to the full game width
    thickness: float

    @property
    def length(self) -> int:
        return self.x1 - self.x0


def _line_picture(img: np.ndarray, frame_h: int) -> tuple:
    """(grey picture at most 1080p high, its ridge, the scale) – what both line searches look at."""
    s = min(1.0, 1080.0 / max(1, frame_h))
    # 1.16.1 (audit, measured 3.7 → 1.7 ms on a 3440×1440 ROI): grey first, then one channel is scaled, not three
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(gray, None, fx=s, fy=s, interpolation=cv2.INTER_AREA) if s < 1.0 else gray
    return g, _ridge(g), s


def find_separator(img: np.ndarray, frame_w: int, frame_h: int, letterboxed: bool = False,
                   pic: tuple | None = None) -> Separator | None:
    """Find the banner's separator line inside ``img`` (the captured ROI).

    ``frame_w``/``frame_h`` are the size of the whole game frame, needed to
    judge the line length independent of the capture region.
    ``letterboxed``: the picture has black bars above and below right now (a trial in a window narrower than
    16:9) – only then the second, tolerant pass may run (in lobby/menus it found lines in the UI, 1.44.1).
    ``pic``: ``_line_picture`` of ``img`` when the caller has it already.
    """
    if img is None or img.size == 0:
        return None
    g, ridge, s = _line_picture(img, frame_h) if pic is None else pic
    tolerant = letterboxed and min(frame_h, frame_w * 9 / 16) < SMALL_PICTURE_H
    for ridge_min, bright_min in SEPARATOR_PASSES[:None if tolerant else 1]:
        sep = _separator_in(_separator_mask(g, ridge_min, bright_min, ridge), frame_w, frame_h, s)
        if sep is not None:
            return sep
    return None


def dim_separator(img: np.ndarray, frame_w: int, frame_h: int, pic: tuple | None = None) -> Separator | None:
    """1.63.13: the banner line of a dark picture (``DIM_PASS``) – only a hint, see ``BannerReader._dim_banner``."""
    if img is None or img.size == 0:
        return None
    g, ridge, s = _line_picture(img, frame_h) if pic is None else pic
    return _separator_in(_separator_mask(g, *DIM_PASS, ridge), frame_w, frame_h, s)


def lifted(img: np.ndarray, gamma: float) -> np.ndarray:
    """``img`` with every value v (of 1) as v ** ``gamma`` – below 1 the dark parts come up, white stays white."""
    return cv2.LUT(img, (255 * (np.arange(256) / 255) ** gamma + 0.5).astype(np.uint8))


def _ridge(g: np.ndarray, k: int = 3) -> np.ndarray:
    """How much brighter each pixel of the grey picture is than both pixels ``k`` rows above and below (0 = not).
    1.50.5 (review, measured): in uint8 with OpenCV's saturating subtract instead of int16 numpy – the same mask
    for every threshold ≥ 0 (204 cases over every test picture), 7.1 → 1.7 ms on a 2580×1080 grey picture."""
    up = np.zeros_like(g)
    up[k:] = g[:-k]
    dn = np.zeros_like(g)
    dn[:-k] = g[k:]
    return cv2.subtract(g, cv2.max(up, dn))


def _separator_mask(g: np.ndarray, ridge_min: int, bright_min: int, ridge: np.ndarray | None = None) -> np.ndarray:
    """The 0/1 mask of one pass: a bright ridge (ridge > ridge_min and grey > bright_min)."""
    ridge = _ridge(g) if ridge is None else ridge
    return cv2.bitwise_and(cv2.threshold(ridge, ridge_min, 1, cv2.THRESH_BINARY)[1],
                           cv2.threshold(g, bright_min, 1, cv2.THRESH_BINARY)[1])


def _separator_in(mask: np.ndarray, frame_w: int, frame_h: int, s: float) -> Separator | None:
    """The banner line in one threshold mask of the (scaled) ROI."""
    # bridge small gaps (texture, compression) along the line
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_RECT, (9, 1))) > 0
    h_img, w_img = mask.shape
    # UI size follows the 16:9 part of the screen (matters for ultrawide)
    wn = min(frame_w, frame_h * 16 / 9) * s
    # 1.6.4: a row with fewer lit pixels than the shortest line can hold no such run – only the others are run
    # through (the same result; the full accumulate over every row was half of the 11 ms per banner look)
    rows = np.where(mask.sum(1) >= 0.17 * wn)[0]
    if len(rows) == 0:
        return None
    sub = mask[rows]
    # longest horizontal run per row (vectorised): run = i - index of last zero
    cols = np.arange(w_img)[None, :]
    last_zero = np.maximum.accumulate(np.where(sub, -1, cols), axis=1)
    run = cols - last_zero
    run[~sub] = 0
    row_len = np.zeros(h_img, dtype=run.dtype)
    row_end = np.zeros(h_img, dtype=np.int64)
    row_len[rows] = run.max(1)
    row_end[rows] = run.argmax(1)
    long_rows = np.where(row_len >= 0.17 * wn)[0]
    if len(long_rows) == 0:
        return None
    # group neighbouring rows -> one line; keep the longest group
    groups, cur = [], [long_rows[0]]
    for r in long_rows[1:]:
        if r - cur[-1] <= 1:
            cur.append(r)
        else:
            groups.append(cur)
            cur = [r]
    groups.append(cur)
    best = None
    for grp in groups:
        if len(grp) > 6:                     # too thick for the separator
            continue
        r = max(grp, key=lambda i: row_len[i])
        length = int(row_len[r])
        x1 = int(row_end[r]) + 1
        x0 = x1 - length
        frac = length / wn
        # the banner is left-aligned in the 16:9 picture – 1.55.6 (audit D-3): measured from the picture's left edge,
        # not the window's (0.30 of a window wider than ~2.2 × 16:9 lay left of where the line starts)
        if frac > MAX_LINE or x0 > (frame_w * s - wn) / 2 + 0.30 * wn:
            continue
        if best is None or length > best[2]:
            best = (x0, float(np.mean(grp)), length, len(grp), frac)
    if best is None:
        return None
    x0, yc, length, thick, frac = best
    return Separator(y=int(round(yc / s)), x0=int(x0 / s), x1=int((x0 + length) / s),
                     frac=float(frac), thickness=float(thick / s))


# --------------------------------------------------------------------------
# 2) text localisation
# --------------------------------------------------------------------------
def _text_mask(bgr: np.ndarray, L: int) -> np.ndarray:
    """Bright, colourless, thin structures (= the banner's letters)."""
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    sat = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)[:, :, 1]
    k = max(5, int(round(0.016 * L)) | 1)
    th = cv2.morphologyEx(g, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_RECT, (k, k)))
    ref = float(np.percentile(g, 99.5)) if g.size else 255.0
    thr = max(100.0, 0.70 * ref)
    return ((g >= thr) & (sat < 90) & (th > 18)).astype(np.uint8)


def _components(mask: np.ndarray):
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    comps = [(int(x), int(y), int(w), int(h), int(a)) for x, y, w, h, a in stats[1:] if a >= 3]
    comps.sort()
    return comps


def _is_letter(c, h_lo, h_hi):
    x, y, w, h, a = c
    return h_lo <= h <= h_hi and w <= 2.8 * h and a >= 0.06 * w * h


@dataclass
class _Chain:
    x0: int
    x1: int
    top: int
    bottom: int
    n: int

    @property
    def h(self):
        return self.bottom - self.top


def _chains(comps, h_lo: float, h_hi: float, start_limit: float, min_letters: int = 3):
    """Left-aligned text lines.

    A line starts with a letter-sized component near the left edge and is
    extended to the right by every component that covers most of the line's
    height (letters, but also letters that touch background clutter) as long as
    the horizontal gap stays below ~1.3 letter heights.
    """
    chains = []
    for i, seed in enumerate(comps):
        sx, sy, sw, sh, _ = seed
        if sx > start_limit:
            break
        if not _is_letter(seed, h_lo, h_hi):
            continue
        top, bot, right = sy, sy + sh, sx + sw
        n_letters, tops, bots = 1, [sy], [sy + sh]
        for c in comps[i + 1:]:
            bx, by, bw, bh, _ = c
            overlap = min(bot, by + bh) - max(top, by)
            if overlap < 0.6 * sh:
                continue                     # other row / clutter
            aligned = _is_letter(c, h_lo, h_hi) and abs(by - top) <= 0.3 * sh and abs(by + bh - bot) <= 0.3 * sh
            gap = bx - right
            if gap > 2.4 * sh or (gap > 1.3 * sh and not aligned):
                break                        # end of the text (a lost letter is tolerated)
            right = max(right, bx + bw)
            if aligned:
                n_letters += 1
                tops.append(by)
                bots.append(by + bh)
        if n_letters >= min_letters:
            tops.sort()
            bots.sort()
            chains.append(_Chain(x0=_reach_left(comps[:i], sx, sy, sh), x1=right, top=tops[len(tops) // 2],
                                 bottom=bots[len(bots) // 2], n=n_letters))
    # the same line is found from several seeds -> keep the longest per row
    chains.sort(key=lambda c: (-c.n, c.x0))
    uniq = []
    for c in chains:
        if all(abs(c.top - u.top) > 0.5 * u.h for u in uniq):
            uniq.append(c)
    return uniq


def _reach_left(left_comps, x0: int, top: int, h: int) -> int:
    """1.11.1 (user log: "ASHEAVEN" for GAS HEAVEN, "4OTHER'S DWELLING"): the first letter touching background
    clutter is no letter-shaped component, the line started at the second one and the crop cut the first in half.
    Parts right before the line's start at the line's height (not much wider or taller than a letter) belong to it."""
    for _ in range(3):
        moved = False
        for bx, by, bw, bh, _a in left_comps:
            overlap = min(top + h, by + bh) - max(top, by)
            if (bx < x0 and bx + bw >= x0 - LEFT_GAP * h and overlap >= 0.6 * h
                    and bh <= 1.6 * h and bw <= LEFT_WIDE * h):
                x0, moved = bx, True
        if not moved:
            break
    return x0


LEFT_GAP = 0.6                         # 1.11.1: gap (letter heights) to a part still counted as the line's start
LEFT_WIDE = 3.5                        # … and its width at most (a letter with clutter, not a background blob)


def _crop_chain(region: np.ndarray, c: _Chain) -> np.ndarray:
    pv = int(round(0.28 * c.h))
    ph = int(round(0.40 * c.h))
    return region[max(0, c.top - pv):min(region.shape[0], c.bottom + pv),
                  max(0, c.x0 - ph):min(region.shape[1], c.x1 + ph)]


def _hconcat(imgs):
    h = max(i.shape[0] for i in imgs)
    parts = []
    for i, im in enumerate(imgs):
        if im.shape[0] != h:
            im = cv2.resize(im, (max(1, int(im.shape[1] * h / im.shape[0])), h), interpolation=cv2.INTER_CUBIC)
        if i:
            parts.append(np.zeros((h, max(2, h // 2), 3), np.uint8))
        parts.append(im)
    return np.concatenate(parts, axis=1)


@dataclass
class TextLines:
    name: np.ndarray | None          # map name (two lines already joined)
    realm: np.ndarray | None
    name_lines: int = 0
    cut: bool = False                # 1.49.2: the name runs on to the right edge of the crop


# 1.11.1 (user log: "ASHEAVEN", "4OTHER'S DWELLING", "OLDWINDFARM", realm "MOND"; test picture: "PRINGWOOD"): the
# fixed crop used when no letters are found starts this far left of the line – the line fades out at its left end,
# its found start lies right of the text (Badham: line from x 98, "S" from x 81 = 0.04 L); before 0.01 L cut the
# first letter. Dark background on the left costs the reader nothing.
FALLBACK_LEFT = 0.06


def locate_text(img: np.ndarray, sep: Separator) -> TextLines:
    """Name and realm crops of the banner at ``sep``. 1.49.2 (user's Russian RPD East Wing on a bright floor): the
    line fades towards its right end and was found only up to half of the name – a name that runs on to the edge of
    the crop is cut again up to the right edge of the picture (the chain still ends at the first wide gap)."""
    lines = _locate_text(img, sep, None)
    return _locate_text(img, sep, img.shape[1]) if lines.cut else lines


def _locate_text(img: np.ndarray, sep: Separator, right: int | None) -> TextLines:
    H, W = img.shape[:2]
    L = max(1, sep.length)
    # a line shorter than usual was probably only partly visible (bright
    # background on its left end) -> the text may start further left
    left = 0.60 * L if sep.frac < 0.30 else 0.03 * L
    cx0 = max(0, int(sep.x0 - left))
    cx1 = min(W, int(sep.x1 + 0.03 * L)) if right is None else min(W, right)
    start_limit = sep.x0 - cx0 + 0.12 * L

    # ---- map name above the line (one or two lines, left-aligned)
    ay0 = max(0, int(sep.y - 0.30 * L))
    ay1 = max(ay0 + 1, int(sep.y - 0.003 * L))
    above = img[ay0:ay1, cx0:cx1]
    name_img, n_lines, cut = None, 0, False
    if above.size:
        m = _text_mask(above, L)
        chains = _chains(_components(m), 0.022 * L, 0.095 * L, start_limit)
        bottom = above.shape[0]
        low = [c for c in chains if bottom - c.bottom <= 0.08 * L]
        if low:
            first = max(low, key=lambda c: (c.bottom, c.n))
            picked = [first]
            while len(picked) < 3:           # long names wrap onto 2-3 lines
                cur = picked[0]
                up = [c for c in chains if c.bottom <= cur.top + 0.1 * cur.h
                      and cur.top - c.bottom <= 0.07 * L
                      and 0.7 * first.h <= c.h <= 1.45 * first.h
                      and abs(c.x0 - first.x0) <= 1.0 * first.h]
                if not up:
                    break
                picked.insert(0, max(up, key=lambda c: c.bottom))
            crops = [_crop_chain(above, c) for c in picked]
            crops = [c for c in crops if c.size]
            cut = cx1 < W and any(c.x1 + 0.5 * c.h >= above.shape[1] for c in picked)
            if crops:
                name_img = crops[0] if len(crops) == 1 else _hconcat(crops)
                n_lines = len(crops)
        if name_img is None:
            # low contrast (fog/snow): fall back to where the name normally sits
            ry0 = int(sep.y - 0.080 * L) - ay0
            ry1 = int(sep.y - 0.008 * L) - ay0
            rx0 = max(0, int(sep.x0 - cx0 - FALLBACK_LEFT * L))
            crop = above[max(0, ry0):max(0, ry1), rx0:min(above.shape[1], rx0 + int(1.0 * L))]
            if crop.size:
                name_img, n_lines = crop, 0

    # ---- realm below the line
    by0 = min(H - 1, int(sep.y + 0.003 * L))
    by1 = min(H, int(sep.y + 0.11 * L))
    below = img[by0:by1, cx0:cx1]
    realm_img = None
    if below.size:
        mb = _text_mask(below, L)
        chains = _chains(_components(mb), 0.013 * L, 0.06 * L, start_limit)
        near = [c for c in chains if c.top <= 0.05 * L]
        if near:
            realm_img = _crop_chain(below, min(near, key=lambda c: c.top))
            if realm_img.size == 0:
                realm_img = None
        if realm_img is None:
            rx0 = max(0, int(sep.x0 - cx0 - FALLBACK_LEFT * L))
            crop = below[0:min(below.shape[0], int(0.058 * L)), rx0:min(below.shape[1], rx0 + int(0.85 * L))]
            realm_img = crop if crop.size else None
    return TextLines(name=name_img, realm=realm_img, name_lines=n_lines, cut=cut)


# 1.49: the lines of a banner in another script (Chinese, Japanese, Korean, Cyrillic). ``locate_text`` finds
# a line as a chain of letter-shaped parts of one height – right for Latin capitals, but a Chinese sign or a Hangul
# syllable is several strokes of different sizes, and the chain ended at the first word gap (test banners: "라쿤 시티
# 경찰서 동" of "라쿤 시티 경찰서 동쪽 부속 건물"). Here a line is a band of rows with bright thin strokes, from the
# line's start to the last stroke before a wide gap – whatever the strokes look like.
WIDE_GAP = 1.6          # a gap of this many line heights ends the text
WIDE_MIN_H, WIDE_MAX_H = 0.022, 0.14      # height of a line in line lengths


def _bands(rows: np.ndarray, from_bottom: bool, gap: int, max_bands: int):
    """Runs of True in ``rows`` as (top, bottom) – nearest to the separator first; a hole of up to ``gap`` rows
    stays inside a run (the gap between a letter and its accent or dot)."""
    idx = np.nonzero(rows)[0]
    if len(idx) == 0:
        return []
    runs, start, prev = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - prev > gap + 1:
            runs.append((int(start), int(prev) + 1))
            start = i
        prev = i
    runs.append((int(start), int(prev) + 1))
    return (runs[::-1] if from_bottom else runs)[:max_bands]


def _wide_line(region: np.ndarray, mask: np.ndarray, top: int, bottom: int, x_from: int, x_start_max: int,
               ends: list | None = None):
    """The crop of one band: from its first stroke (near the line's start) to the last one before a wide gap.
    ``ends`` (1.49.2): gets True when the last stroke lies within half a line height of the region's right edge."""
    h = bottom - top
    cols = np.nonzero(mask[top:bottom, x_from:].any(0))[0]
    if len(cols) == 0 or cols[0] + x_from > x_start_max:
        return None
    end = cols[0]
    for c in cols[1:]:
        if c - end > WIDE_GAP * h:
            break
        end = c
    if ends is not None:
        ends.append(x_from + int(end) + 0.5 * h >= region.shape[1] - 1)
    pv, ph = int(round(0.28 * h)), int(round(0.40 * h))
    crop = region[max(0, top - pv):min(region.shape[0], bottom + pv),
                  max(0, x_from + int(cols[0]) - ph):min(region.shape[1], x_from + int(end) + 1 + ph)]
    return crop if crop.size else None


def locate_text_wide(img: np.ndarray, sep: Separator, latin: TextLines | None = None) -> TextLines:
    """``locate_text`` for the scripts that are not Latin capitals (see above): name above the line (up to three
    lines, joined), realm below it. ``latin``: what ``locate_text`` found for the same line, when the caller has
    it. 1.49.1 (the user's Russian banners): the realm is small and grey, its band came out cut ("ПОМЕСТЬ",
    "СТЬЕМАКМИЛЛАН" of "ПОМЕСТЬЕ МАКМИЛЛАН") while locate_text's crop held all of it – the wider of the two is
    taken. 1.49.2: a name that runs on to the edge of the crop is cut again up to the right edge of the picture
    (see ``locate_text``)."""
    lines = _locate_text_wide(img, sep, latin, None)
    return _locate_text_wide(img, sep, latin, img.shape[1]) if lines.cut else lines


def _locate_text_wide(img: np.ndarray, sep: Separator, latin: TextLines | None, right: int | None) -> TextLines:
    H, W = img.shape[:2]
    L = max(1, sep.length)
    cx0 = max(0, int(sep.x0 - 0.06 * L))
    cx1 = min(W, int(sep.x1 + 0.35 * L)) if right is None else min(W, right)
    start_max = int(sep.x0 - cx0 + 0.12 * L)
    lo, hi, gap = WIDE_MIN_H * L, WIDE_MAX_H * L, max(1, int(0.006 * L))

    ay0 = max(0, int(sep.y - 0.34 * L))
    ay1 = max(ay0 + 1, int(sep.y - 0.003 * L))
    above = img[ay0:ay1, cx0:cx1]
    name_img, n_lines, ends = None, 0, []
    if above.size:
        m = _text_mask(above, L)
        crops, first_h, edge = [], None, above.shape[0]
        for top, bottom in _bands(m[:, :start_max + int(1.1 * L)].sum(1) >= 2, True, gap, 4):
            h = bottom - top
            if edge - bottom > 0.08 * L or not lo <= h <= hi or (first_h and not 0.6 * first_h <= h <= 1.6 * first_h):
                if crops:
                    break
                continue                      # specks between the text and the line
            crop = _wide_line(above, m, top, bottom, 0, start_max, ends)
            if crop is None:
                break
            crops.insert(0, crop)
            first_h, edge = first_h or h, top
            if len(crops) == 3:
                break
        if crops:
            name_img, n_lines = (crops[0] if len(crops) == 1 else _hconcat(crops)), len(crops)

    by0 = min(H - 1, int(sep.y + 0.003 * L))
    by1 = min(H, int(sep.y + 0.13 * L))
    below = img[by0:by1, cx0:cx1]
    realm_img = None
    if below.size:
        mb = _text_mask(below, L)
        for top, bottom in _bands(mb[:, :start_max + int(1.1 * L)].sum(1) >= 2, False, gap, 2):
            if top <= 0.06 * L and 0.013 * L <= bottom - top <= 0.09 * L:
                realm_img = _wide_line(below, mb, top, bottom, 0, start_max)
                break
    rest = latin if latin is not None else locate_text(img, sep)
    if rest.realm is not None and (realm_img is None or rest.realm.shape[1] > realm_img.shape[1]):
        realm_img = rest.realm
    if name_img is None:                       # nothing found: the fixed place locate_text falls back to
        return TextLines(name=rest.name, realm=realm_img, name_lines=0)
    return TextLines(name=name_img, realm=realm_img, name_lines=n_lines, cut=cx1 < W and any(ends))


# --------------------------------------------------------------------------
# 3) scoring one frame
# --------------------------------------------------------------------------
@dataclass
class FrameResult:
    scores: dict                     # (map_id, variant) -> log score
    best: tuple | None
    name_text: str = ""
    realm_text: str = ""
    name_fit: float = -1e9           # best name log-prob minus best-path log-prob (≈0 = perfect fit)
    name_logp: float = 0.0           # 1.57.210: best name log-prob per letter (≈0: the name stands there, reads_name)
    name_model: str = MAIN           # … and the model that read it: the limit is measured for the main model only
    name_key: str = ""               # … and the known name it was taken for (folded)
    realm_fit: float | None = None
    ms: float = 0.0
    faint: bool = False              # 1.63.13: read at the faint line of a dark picture – one look alone decides nothing


@dataclass
class _ModelView:
    """One recognition model with the names it reads (1.49): the main model, or the model of another script."""
    model: str
    rec: Recognizer
    alphabet: str
    names: LexiconScorer
    realms: LexiconScorer


class BannerReader:
    def __init__(self, recognizer: Recognizer, catalog, pool=None):
        """``pool`` (ocr.ModelPool, 1.49): where the models of the other scripts come from – without it, or for a
        model that is missing, the names of those game languages are simply not read."""
        self.rec = recognizer
        self.catalog = catalog
        self.pool = pool
        self._seen = None                # (picture, line) of the read under way – for the other scripts' crop
        self._wide = None                # … its text lines found the script-neutral way (locate_text_wide)
        self._others_at = None           # when the other scripts' models last found nothing at a faint line
        main = self._view(MAIN, recognizer)
        self.name_scorer, self.realm_scorer = main.names, main.realms
        self._views = None if len(catalog.models) > 1 else [main]
        self._main = main

    def _view(self, model, rec) -> _ModelView:
        names, realms, alphabet = self.catalog.by_model[model]
        return _ModelView(model, rec, alphabet, LexiconScorer(names, alphabet), LexiconScorer(realms, alphabet))

    @property
    def views(self) -> list:
        """The main model's view first, then one per other script with a model. 1.55.6 (audit D-4): the other scripts'
        models load on the first read, not when the worker starts – the reader is made at the program's start, and
        with ru/ja/ko ticked their sessions cost ~94 MB while DBD may not run for hours (1.50.4: the model loads
        only once DBD runs)."""
        if self._views is None:
            views = [self._main]
            for model in self.catalog.models:
                rec = None if model == MAIN or self.pool is None else self.pool.get(model)
                if rec is not None:
                    views.append(self._view(model, rec))
            self._views = views
        return self._views

    def load(self) -> "BannerReader":
        """Load the other scripts' models now (the worker calls it once DBD is found, like LazyRecognizer.load)."""
        _ = self.views
        return self

    def score_lines(self, lines: TextLines) -> FrameResult | None:
        t0 = time.perf_counter()
        return self._ranked(self._read_lines(lines, self.views), t0)

    def _read_lines(self, latin: TextLines, views) -> dict:
        """model -> what it made of the two lines, for each of ``views``."""
        read = {}
        if latin.name is None or latin.name.size == 0:
            return read
        for view in views:
            # the main model reads Latin capitals from the crop it always had; another script gets its own crop
            lines = latin if view.model == MAIN else self._wide_lines(latin)
            if lines.name is None or lines.name.size == 0:
                continue
            pn = view.rec.probs(lines.name)
            gn = view.rec.wide_groups(pn, view.alphabet)
            name_lp = view.names.score(gn)
            name_bp = best_path_logp(gn)
            pr, realm_lp, realm_bp = None, None, None
            if lines.realm is not None and lines.realm.size:
                pr = view.rec.probs(lines.realm)
                gr = view.rec.wide_groups(pr, view.alphabet)
                realm_lp = view.realms.score(gr)
                realm_bp = best_path_logp(gr)
            read[view.model] = (view, pn, name_lp, name_bp, pr, realm_lp, realm_bp)
        return read

    def _ranked(self, read: dict, t0: float) -> FrameResult | None:
        """The best map of what the models read (``_read_lines``, since ``t0``), or None without a name line."""
        if not read:
            return None

        def rank(with_realm: bool):
            scores, best_name = {}, {}
            for h in self.catalog.hypotheses:
                got = read.get(h.model)
                if got is None:
                    continue
                view, _pn, name_lp, _bp, _pr, realm_lp, _rbp = got
                s = name_lp[view.names.index[h.name_key]]
                if with_realm and realm_lp is not None and h.realm_keys:
                    s = s + max(realm_lp[view.realms.index[r]] for r in h.realm_keys)
                key = (h.map_id, h.variant)
                # 1.57.174 (audit): also a name too long for this picture (-inf) – left out, it lost nothing in this
                # look while every other map did, and won the sum although it could not be read
                if key not in scores or s > scores[key]:
                    scores[key] = s
                    best_name[key] = h
            return scores, best_name, (max(scores, key=scores.get) if scores else None)

        def fit_of(names, key):
            if key is None:
                return -1e9
            view, _pn, name_lp, name_bp = read[names[key].model][:4]
            return float(name_lp[view.names.index[names[key].name_key]] - name_bp)

        scores, best_name, best = rank(True)
        realm_used = True
        if best is not None and fit_of(best_name, best) < REALM_VETO_FIT:
            # 1.57.149 (4 of the user's 300 stored banners): the pale realm line read as two or three letters
            # ("OHA" for AUTOHAVEN WRECKERS) gave a map with a short realm name more than the cleanly read name
            # "WRETCHED SHOP" had lost – the look named Ormond with a name fit of -116 and was thrown away. The
            # name decides alone then, but only when the letters read ARE that map's name: a good fit is not
            # enough (a stored picture of the Steam overlay read "ARe dsraed Thing" and fitted DEAD SANDS at -0.9)
            scores2, names2, best2 = rank(False)
            if best2 is not None and fit_of(names2, best2) >= CLEAN_NAME_FIT:
                view, pn = read[names2[best2].model][:2]
                if fold_any(view.rec.text(pn)) == names2[best2].name_key:
                    scores, best_name, best, realm_used = scores2, names2, best2, False
        # the texts for the log come from the model that read the best name (the main model when there is none)
        view, pn, name_lp, name_bp, pr, realm_lp, realm_bp = read[best_name[best].model if best is not None
                                                                  else self.views[0].model]
        res = FrameResult(scores=scores, best=best, name_text=view.rec.text(pn),
                          realm_text=view.rec.text(pr) if pr is not None else "")
        if best is not None:
            h = best_name[best]
            res.name_fit = float(name_lp[view.names.index[h.name_key]] - name_bp)
            res.name_logp = float(name_lp[view.names.index[h.name_key]]) / max(1, len(h.name_key))
            res.name_model, res.name_key = h.model, h.name_key
            if realm_used and realm_lp is not None and h.realm_keys:
                res.realm_fit = float(max(realm_lp[view.realms.index[r]] for r in h.realm_keys) - realm_bp)
        res.ms = (time.perf_counter() - t0) * 1000
        return res

    def _wide_lines(self, fallback):
        if self._wide is None and self._seen is not None:
            self._wide = locate_text_wide(*self._seen, latin=fallback)
        return self._wide if self._wide is not None else fallback

    def probe(self) -> list:
        """1.49 (gamelang): the last read's lines as the models of the scripts *not* in use read them –
        [(name text, realm text)], greedy. Loads those models (the pool keeps them until ``drop``)."""
        out = []
        if self.pool is None or self._seen is None:
            return out
        lines = self._wide_lines(None)
        if lines is None or lines.name is None or lines.name.size == 0:
            return out
        used = {v.model for v in self.views}
        for model in MODEL_FILES:
            rec = None if model in used or model == MAIN else self.pool.get(model)
            if rec is None:
                continue
            realm = rec.text(rec.probs(lines.realm)) if lines.realm is not None and lines.realm.size else ""
            out.append((rec.text(rec.probs(lines.name)), realm))
        return out

    def read(self, img: np.ndarray, frame_w: int, frame_h: int, letterboxed: bool = False, bars=None,
             dim: bool = False, now: float | None = None):
        """Full pipeline on one captured ROI. Returns (Separator|None, FrameResult|None).
        ``bars``: (top, bottom) black bars of a letterboxed trial – without a line the name is read where the banner
        sits (``anchored_separator``) and counts only when it fits a known name cleanly.
        ``dim`` (1.63.13): without a line, look for the faint one of a dark picture as well (not well into a round).
        ``now``: the clock of a caller that looks again and again (``OTHERS_EVERY``); without it every look asks all."""
        pic = _line_picture(img, frame_h) if img is not None and img.size else None
        sep = find_separator(img, frame_w, frame_h, letterboxed, pic)
        if sep is None:
            if dim:
                found = self._dim_banner(img, frame_w, frame_h, pic, now)
                if found is not None:
                    return found
            sep = anchored_separator(frame_w, frame_h, bars) if letterboxed else None
            if sep is None:
                return None, None
            self._seen, self._wide = (img, sep), None
            res = self.score_lines(locate_text(img, sep))
            if res is None or res.name_fit < ANCHOR_FIT or not reads_name(res):
                return None, None
            if dim and dim_separator(img, frame_w, frame_h, pic) is not None:
                if not faint_name(res):          # 1.63.13: the faint line's name again, refused above
                    return None, None
                res.faint = True
            return sep, res
        self._seen, self._wide = (img, sep), None
        lines = locate_text(img, sep)
        return sep, self.score_lines(lines)

    def _dim_banner(self, img, frame_w: int, frame_h: int, pic=None, now: float | None = None):
        """1.63.13: (Separator, FrameResult) of a banner in a dark picture, or None. Only a name that fits a known
        map cleanly counts, a short one only with its realm – anything else is no banner (no message, no evidence).
        The main model reads first and alone; the models of the other ticked scripts are asked where it finds no
        name, and theirs must be as probable as one of the main model (``MIN_NAME_LOGP``, which ``reads_name`` does
        not ask of them). Scripts that are not ticked are not asked at a faint line (gamelang): it is found in many
        pictures without a banner, and each would cost a look of every model. An assignment of the user's in a script
        that is not ticked asks no further model here either, and after a look without a name the others rest
        (``OTHERS_EVERY``): a line that stays – the edge of a menu – must not slow the worker down."""
        sep = dim_separator(img, frame_w, frame_h, pic)
        if sep is None:
            return None
        t0, looks = time.perf_counter(), []      # (picture, its text lines, what the main model read there)
        for gamma in (1.0, DIM_LIFT):
            picture = img if gamma == 1.0 else lifted(img, gamma)
            lines = locate_text(picture, sep)
            looks.append((picture, lines, self._read_lines(lines, [self._main])))
            res = self._ranked(looks[-1][2], t0)
            if faint_banner(res):
                self._seen, self._wide = (picture, sep), None
                return sep, res
        rests = now is not None and self._others_at is not None and 0 <= now - self._others_at < OTHERS_EVERY
        ticked = {model_of(lang) for lang in self.catalog.languages} - {MAIN}
        others = [v for v in self.views if v.model in ticked] if ticked and not rests else []
        for picture, lines, main in looks if others else ():
            self._seen, self._wide = (picture, sep), None
            res = self._ranked({**main, **self._read_lines(lines, others)}, t0)      # the main model's name may still win
            if faint_banner(res):
                return sep, res
        if others:
            self._others_at = now
        self._seen = self._wide = None           # no banner: nothing for the other scripts' probe either
        return None


def faint_banner(res: FrameResult | None) -> bool:
    """Does this read at a faint line count? Marks it as ``faint`` then."""
    if res is None or res.name_fit < ANCHOR_FIT or res.name_logp < MIN_NAME_LOGP or not faint_name(res):
        return False
    res.faint = True
    return True


def faint_name(res: FrameResult) -> bool:
    """1.63.13: a name at a faint line is long enough to count, or its realm is read below it. In another script the
    known name is measured, not the text read (one sign more would do), and an everyday word needs the realm."""
    if res.realm_fit is not None and res.realm_fit >= ANCHOR_FIT:
        return True
    if res.name_model == MAIN:
        return name_chars(res.name_text) >= DIM_NAME_CHARS
    return name_chars(res.name_key) >= DIM_NAME_CHARS and res.best[0] not in EVERYDAY_NAMES


def anchored_separator(frame_w: int, frame_h: int, bars) -> Separator | None:
    """The banner line where it sits in a letterboxed small picture (ROI coordinates), or None."""
    if not bars or min(frame_h, frame_w * 9 / 16) >= SMALL_PICTURE_H:
        return None
    top, bottom = bars
    pic = frame_h - top - bottom
    if pic <= 0:
        return None
    wn = min(frame_w, frame_h * 16 / 9)
    x0, y, length = ANCHOR
    sy = int(top + y * pic) - int(ROI[1] * frame_h)
    sx0 = int((frame_w - wn) / 2 + x0 * wn)          # 1.55.6: in the 16:9 picture (0 offset when narrower)
    return Separator(y=sy, x0=sx0, x1=sx0 + int(length * wn), frac=length, thickness=1.0)


# --------------------------------------------------------------------------
# 4) evidence over several frames
# --------------------------------------------------------------------------
@dataclass
class Decision:
    map_id: str
    variant: int
    probability: float           # map certainty
    variant_probability: float   # certainty of the layout variant (II, III ...)
    frames: int
    name_text: str
    realm_text: str
    name_fit: float = 0.0        # best name fit of the frames that read this map (≈0 = a clean banner)
    unsure: bool = False         # no frame fitted well (name_fit < Accumulator.unsure_fit): maybe a false read


def _softmax(d: dict) -> dict:
    if not d:
        return {}
    keys = list(d)
    v = np.array([d[k] for k in keys], dtype=np.float64)
    v = v - v.max()
    p = np.exp(v)
    p /= p.sum()
    return dict(zip(keys, p))


REALM_VETO_FIT = -9.0    # name fit below which the name + realm winner is no read of the name (Accumulator.fit_ok)
CLEAN_NAME_FIT = -3.0    # … and the name alone decides when it fits a map this well (Accumulator.unsure_fit)
MIN_NAME_CHARS = 3   # a frame whose name reads as (almost) nothing is no evidence: an empty read fitted "The Game"
                     # at -8.1 (> fit_ok) on a line in the lobby (user diagnosis 1.45.0)
# 1.57.210: log-probability of the name per letter below which a look does not read it. The name fit is relative –
# the name against the single best labelling – and says nothing when that labelling is itself improbable: over a crop
# without text the recogniser answers "blank" nearly everywhere, the many alignments of a short name make up for its
# unlikely letters, and the shortest English name (four letters) fitted a black crop at -5.1 (> fit_ok); a few
# signs read from texture were all that was missing for a map (a line in the killer's HUD in the middle of a round,
# an edge in a menu). Measured: real banners, 3 066 looks that counted in 371 sightings, worst -1.39 (one faded
# first frame), next -0.72; looks without a banner that counted, 93, best -3.39.
# For names read by the main (Latin) model only: every measured value is one of that model. The models of the other
# scripts are far less sure of faint print – in rendered banners fading in, real names that fitted fell to -5 and
# lower, and one sighting was lost – and there are no real banners in those scripts to set a limit by. Their
# names count as before 1.57.210: the gap is not closed there, only not observed (no look without a banner that
# counted came from one of those models)
MIN_NAME_LOGP = -2.0


def reads_name(fr) -> bool:
    """1.57.210: the look (FrameResult) reads its best name – the name is probable for the picture itself, not only
    as good as the best labelling of a picture that shows no text (MIN_NAME_LOGP). The one check for it: evidence
    in ``Accumulator.add`` and the read at the anchor (``BannerReader.read``). Only a name of the main model can
    fail it; a name read by the model of another script counts as it did before."""
    return fr.name_model != MAIN or fr.name_logp >= MIN_NAME_LOGP




@dataclass
class Accumulator:
    """Collects evidence over the frames of one banner appearance.

    Map and layout variant are decided separately: telling maps apart is easy
    (names differ in many letters), telling "COAL TOWER" from "COAL TOWER II"
    hinges on one thin glyph, so the variant uses the full (untempered)
    evidence plus a small prior for the base layout (variants are custom-game
    only since patch 8.6.0).
    """
    temperature: float = 0.35        # damp over-confident single frames (map level)
    min_prob: float = 0.97
    fast_prob: float = 0.9995
    fit_ok: float = -9.0             # name fit needed to trust a frame
    fit_fast: float = -3.0
    base_variant_prior: float = 1.0  # nats in favour of layout I
    variant_decay: float = 0.6
    unsure_fit: float = -3.0         # real banners fit ≈ 0; below this on every frame the read is doubtful
    strict_frames: int = 4           # mid-match (strict): good frames needed – a real banner gives ~20 at 5/s
    maps: dict = field(default_factory=dict)       # map_id -> tempered score sum
    variants: dict = field(default_factory=dict)   # (map_id, v) -> score sum relative to that map's best
    frames: int = 0
    good_frames: int = 0
    last_texts: tuple = ("", "")
    decided: tuple | None = None
    decided_unsure: bool = False
    fits: dict = field(default_factory=dict)       # map_id -> best name fit of the frames that read it
    _floor: float = 0.0                            # what a map not seen in any look so far has missed
    _held: FrameResult | None = None               # a faint name in another script, not yet read a second time
    _twice: str | None = None                      # … the map that was

    def reset(self):
        self._floor = 0.0
        self._held = self._twice = None
        self.maps, self.variants = {}, {}
        self.frames = self.good_frames = 0
        self.last_texts = ("", "")
        self.decided = None
        self.decided_unsure = False
        self.fits = {}

    def map_posterior(self):
        return _softmax(self.maps)

    def variant_posterior(self, map_id):
        vs = {v: s + (self.base_variant_prior if v == 1 else 0.0)
              for (m, v), s in self.variants.items() if m == map_id}
        return _softmax(vs)

    def best(self):
        """(map_id, probability, best name fit) of the leading map so far, or None."""
        post = self.map_posterior()
        if not post:
            return None
        m = max(post, key=post.get)
        return m, float(post[m]), self.fits.get(m, -1e9)

    def add(self, fr: FrameResult, strict: bool = False, hold: bool = False) -> Decision | None:
        """Add one frame; returns a Decision when a (new) map/variant is certain.

        ``strict``: in the middle of a running round, where DBD never shows a banner – something in the game
        world (neon strips, signs) can look like one. Then only a clean read over several frames counts:
        no single-frame decision, ``strict_frames`` good frames, and never a doubtful (unsure) read.
        ``hold``: collect the evidence, but do not decide yet (the caller waits for the banner to stay)."""
        if fr is None or fr.best is None:
            return None
        self.frames += 1
        self.last_texts = (fr.name_text, fr.realm_text)
        if fr.name_fit < self.fit_ok or name_chars(fr.name_text) < MIN_NAME_CHARS or not reads_name(fr):
            return None                   # unreadable / unknown text: no evidence (nothing read fits short names)
        held, self._held = self._held, None
        if fr.faint and fr.name_model != MAIN and fr.best[0] != self._twice:
            # a faint name in another script counts from the second look that reads the same map: alone it could
            # outvote the clean read of the banner that follows it
            if held is None or held.best[0] != fr.best[0]:
                self._held = fr
                return None
            self._twice = fr.best[0]
            self._collect(held)
        self._collect(fr)
        post = self.map_posterior()
        best_map = max(post, key=post.get)
        p = float(post[best_map])
        if hold:
            return None
        fast = self.good_frames == 1 and p >= self.fast_prob and fr.name_fit >= self.fit_fast and not strict
        fast = fast and not fr.faint
        steady = self.good_frames >= (self.strict_frames if strict else 2) and p >= self.min_prob
        if not (fast or steady):
            return None
        vpost = self.variant_posterior(best_map)
        best_v = max(vpost, key=vpost.get)
        choice = (best_map, best_v)
        # 1.57.174: a map that was never the best of a look has no fit of its own – the best one's of this look (another
        # map!) vouched for it, also in the middle of a match
        fit = self.fits.get(best_map, min(fr.name_fit, self.unsure_fit - 1.0))
        unsure = fit < self.unsure_fit
        if strict and unsure:
            return None                   # mid-match: a doubtful read never switches the map
        if choice == self.decided and not (self.decided_unsure and not unsure):
            return None                   # nothing new (a doubtful read that became sure is news)
        if self.decided is not None and self.decided[0] != best_map and self.good_frames < 4:
            return None                   # switching to another map needs more evidence
        self.decided, self.decided_unsure = choice, unsure
        return Decision(best_map, best_v, p, float(vpost[best_v]), self.good_frames, fr.name_text, fr.realm_text,
                        name_fit=fit, unsure=unsure)

    def _collect(self, fr: FrameResult):
        """The scores of one good look into the sums."""
        self.good_frames += 1
        if fr.best is not None:
            self.fits[fr.best[0]] = max(self.fits.get(fr.best[0], -1e9), fr.name_fit)
        per_map = {}
        # a map that cannot be the text of this look counts as the worst of the others – not less: a picture cut off
        # once must not rule out the right (longer) name for good
        worst = min((sc for sc in fr.scores.values() if np.isfinite(sc)), default=0.0)
        for (m, v), sc in fr.scores.items():
            per_map[m] = max(per_map.get(m, -np.inf), sc if np.isfinite(sc) else worst)
        for m in self.maps.keys() - per_map.keys():
            self.maps[m] += self.temperature * worst
        for m, sc in per_map.items():
            self.maps[m] = self.maps.get(m, self._floor) + self.temperature * sc
        self._floor += self.temperature * worst           # what a map not seen so far has missed
        # variant evidence fades so the latest (fully faded-in) frames count most
        for (m, v), sc in fr.scores.items():
            sc = sc if np.isfinite(sc) else worst
            self.variants[(m, v)] = self.variant_decay * self.variants.get((m, v), 0.0) + max(-60.0, sc - per_map[m])


# --------------------------------------------------------------------------
# 5) leaving the match: result screen, lobby/menus, next loading screen
# --------------------------------------------------------------------------
CONTINUE_WORDS = ["CONTINUE", "FORTFAHREN", "CONTINUER", "CONTINUAR", "CONTINUA", "KONTYNUUJ", "DEVAM ET"]


def viewport(frame_w: int, frame_h: int):
    """(x, width) of the 16:9 picture inside the window (ultrawide shows black bars)."""
    vw = min(frame_w, frame_h * 16 / 9)
    return (frame_w - vw) / 2, vw


def _region(frame, x0, y0, x1, y1):
    """Crop by fractions of the 16:9 viewport (x) and of the height (y)."""
    H, W = frame.shape[:2]
    vx, vw = viewport(W, H)
    return frame[int(y0 * H):int(y1 * H), int(vx + x0 * vw):int(vx + x1 * vw)]


def _right_region(frame, x0, y0, y1, full_width=False):
    """From ``x0`` (fraction of the 16:9 viewport) to the right edge of the 16:9 picture
    (+1 %). The black bars of an ultrawide window are left out: in a trial only other
    programs (FPS counters, notifications) draw there.

    ``full_width``: the screen fills the whole window (result screen, lobby and menus do
    on ultrawide, their buttons sit at the real window edge) – then the region reaches
    the window edge, measured the same way from there."""
    H, W = frame.shape[:2]
    vx, vw = viewport(W, H)
    x_start, x_end = int(vx + x0 * vw), min(W, int(vx + 1.01 * vw))
    if full_width:
        x_start, x_end = min(x_start, int(W - (1.0 - x0) * vw)), W
    return frame[int(y0 * H):int(y1 * H), x_start:x_end]


CURRENCY_X0, CURRENCY_Y1 = 0.62, 0.12      # the strip of the currency counters top right (cells, shards, bloodpoints)
BP_RED_MIN = 0.06       # 1.38.39: share of red pixels left of a counter for the bloodpoint drop (measured 0.15–0.16)
BP_PURPLE_MAX = 0.03    # … the shard icon is purple with a red core (purple 0.06–0.07, the drop 0.00)
BP_GOLD_MAX = 0.08      # … the auric cell is gold (0.25–0.27; behind it a red sky can add red, measured 0.35)


def bp_icon(img, word) -> bool:
    """1.38.39 (user screenshots 06.11.2026, both lobbies): does the icon left of this word of the currency bar look
    like the bloodpoint drop – red, neither the purple shard nor the gold auric cell? ``word`` = (x0, y0, x1, y1)
    in ``img``. A counter that fails is never read as the bloodpoints (no reading beats a wrong one)."""
    x0, y0, x1, y1 = word
    h = y1 - y0
    reg = img[max(0, y0 - int(0.3 * h)):min(img.shape[0], y1 + int(0.3 * h)),
              max(0, x0 - int(1.7 * h)):max(0, x0 - int(0.1 * h))]
    if reg.size == 0:
        return False
    b, g, r = (reg[..., i].astype(np.int32) for i in range(3))
    red = float(((r >= 120) & (r >= 2 * g) & (10 * r >= 16 * b)).mean())
    purple = float(((b >= 100) & (10 * b >= 11 * g) & (10 * b >= 6 * r) & (10 * r < 16 * b)).mean())
    gold = float(((r >= 150) & (g >= 110) & (10 * b < 6 * g)).mean())
    # 1.57.204 (user's 1920×1080 recording): the drop glows during the Blood Feast event, its pink rays count as up to 0.05 purple beside 0.41
    # red and the counter was missed in every other look; the shard has nearly as much purple as red (0.11 : 0.14)
    return red >= BP_RED_MIN and purple < max(BP_PURPLE_MAX, red / 5) and gold < BP_GOLD_MAX


def currency_box(frame_w: int, frame_h: int):
    """1.13: (x, y, w, h) of the currency bar top right in a window of this size – the same strip the round end
    reads as "Lobby/Menü" (``_right_region(frame, CURRENCY_X0, 0.0, CURRENCY_Y1, full_width=True)``: lobby and
    menus fill the bars of an ultrawide window, so it reaches the window edge). One small grab of its own for the
    bloodpoint balance while the lobby button is on screen (bloodpoints.py)."""
    vx, vw = viewport(frame_w, frame_h)
    x0 = min(int(vx + CURRENCY_X0 * vw), int(frame_w - (1.0 - CURRENCY_X0) * vw))
    return x0, 0, frame_w - x0, int(CURRENCY_Y1 * frame_h)


BAR_FILLED = 0.6        # share of non-black pixels for a side bar to count as "picture"


LETTERBOX_DARK = 0.95        # share of almost black pixels for a row to count as bar (FPS counters stay out)


def letterbox_rows(frame) -> tuple:
    """(top, bottom): rows of black bar above and below the picture. A DBD window narrower than 16:9 shows the
    trial letterboxed (user screenshot 1718×1360: bars of ~250 px, picture ~858 px high). A screen that is dark
    nearly everywhere (loading screen) is no letterbox: (0, 0). One look can mistake a dark scene at the edge for
    bar – the worker keeps the smallest value of several looks."""
    if frame is None or frame.size == 0:
        return 0, 0
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    H = g.shape[0]
    dark = (g < 16).mean(axis=1) >= LETTERBOX_DARK
    if dark.all():
        return 0, 0
    top = int(np.argmin(dark))                       # first row that is not dark
    bottom = int(np.argmin(dark[::-1]))
    if top + bottom > 0.8 * H or min(top, bottom) < 0.6 * max(top, bottom):
        return 0, 0                                  # letterbox bars are even; a loading screen is not
    return top, bottom


def has_bars(frame) -> bool:
    """Is the window wider than 16:9, i.e. does a trial show black bars left and right?"""
    H, W = frame.shape[:2]
    return int(viewport(W, H)[0] * 0.9) >= 40


def fills_bars(frame, ignore=None) -> bool:
    """Does the picture extend into the side bars of an ultrawide window?

    In a trial DBD draws 16:9 with black bars; result screen, lobby and menus use the
    full width. The top and bottom 15 % are ignored (FPS counters, notifications).
    ``ignore``: (x0, y0, x1, y1) of our own overlay, blacked out before the check – those
    pixels do not count (a big map in the left bar would otherwise make it look empty). 1.57.61: also a list of
    such boxes – every own window (in the lobby the cards in the right bar covered most of it)."""
    H, W = frame.shape[:2]
    vx, _ = viewport(W, H)
    bar = int(vx * 0.9)
    if bar < 40:
        return False                                      # no bars (16:9 or narrower)
    y0, y1 = int(0.15 * H), int(0.85 * H)
    if ignore is None or not len(ignore):
        boxes = []
    elif isinstance(ignore[0], (int, float)):
        boxes = [tuple(int(v) for v in ignore)]
    else:
        boxes = [tuple(int(v) for v in b) for b in ignore if b]

    def share(c0, c1):
        # 1.11.13: only the bar's own columns are made grey (before: the whole picture; 1.7 → 0.7 ms per look)
        lit = cv2.cvtColor(np.ascontiguousarray(frame[y0:y1, c0:c1]), cv2.COLOR_BGR2GRAY) > 8
        use = np.ones(lit.shape, bool)
        for ix0, iy0, ix1, iy1 in boxes:
            use[max(0, iy0 - y0):max(0, iy1 - y0), max(0, ix0 - c0):max(0, ix1 - c0)] = False
        n = int(np.count_nonzero(use))
        return np.count_nonzero(lit & use) / n if n and n >= 0.2 * use.size else None

    parts = [s for s in (share(0, bar), share(W - bar, W)) if s is not None]
    if not parts:
        return False
    if len(parts) == 1:                                   # one bar hidden by our overlay: judge by the other
        return parts[0] >= BAR_FILLED
    return max(parts) >= BAR_FILLED and min(parts) >= BAR_FILLED / 2


HEADING_BOX = (0.05, 0.06, 0.45, 0.24)     # where the result's heading stands: x0, y0, x1, y1 in heights of the 16:9 picture


def result_heading(frame) -> bool:
    """Does ``frame`` show the result screen's heading? (``heading_place``)"""
    return heading_place(frame) is not None


def heading_place(frame):
    """(x, y, height) of the red result right below the heading, in pixels of ``frame`` (its left end, its top); None: no
    heading. 1.57.204 (user: "Beachte noch verschiedene Bildschirmgrössen"): the "MATCH RESULT" heading top left, seconds
    before CONTINUE and the currency – the only sign of that screen in a 16:9 window, which has no side bars to fill.
    By its shape, not its words (every game language): a light line and right below it, flush left and about 1.7
    times as high, the result in pure red (ESCAPED, SACRIFICED, MERCILESS KILLER …). It stands at the left edge of the
    16:9 picture while the trial is still seen, at the window's edge afterwards (a window narrower than 16:9 has its
    bars above and below). Without that red: well under 1 ms."""
    full_h, W = frame.shape[:2]
    vx, vw = viewport(W, full_h)
    H = vw * 9 / 16
    x0, y0, x1, y1 = (v * H for v in HEADING_BOX)
    for left, up in dict.fromkeys(((int(vx), int((full_h - H) / 2)), (0, 0))):
        img = np.ascontiguousarray(frame[up + int(y0):up + int(y1), left + int(x0):left + int(x1), :3])
        if not img.size:
            continue                                      # a picture of a few pixels has no such box (cv2 raises on it)
        red = cv2.inRange(img, (0, 0, 190), (45, 45, 255))
        if cv2.countNonZero(red) < 0.0004 * H * H:
            continue
        rows = np.flatnonzero(np.count_nonzero(red, axis=1) >= 0.008 * H)
        if not len(rows) or not 0.016 * H <= rows[-1] + 1 - rows[0] <= 0.036 * H:
            continue                                      # one line of red letters, nothing red above or below it
        top, high = int(rows[0]), int(rows[-1] + 1 - rows[0])
        start = int(np.flatnonzero(np.count_nonzero(red[top:top + high], axis=0) >= 0.4 * high)[:1].sum())
        # only the strip where the light line can stand: a noisy picture has thousands of specks elsewhere
        x, y = max(0, start - high), max(0, top - 5 * high // 2)
        above = img[y:top, x:start + 14 * high]
        if not above.size:
            # 1.57.209 (tracebacks of a measuring run over recordings, reproduced): red from the box's first row on has
            # nothing above it – asked before the call, not after: cv2.inRange raises on an empty cut and the round-end
            # look of that second was lost
            continue
        light = cv2.inRange(np.ascontiguousarray(above), (105, 105, 105), (255, 255, 255))
        for c in _chains(_components(light), 0.35 * high, 0.85 * high, img.shape[1], min_letters=4):
            if abs(x + c.x0 - start) <= 0.35 * high and 0 <= top - y - c.bottom <= 0.8 * high:
                return left + int(x0) + start, up + int(y0) + top, high
    return None


def has_loading_bar(frame) -> bool:
    """Filled progress bar of the loading screen (bounded, isolated, plateau-shaped
    bright band in the bottom quarter). Port of dbd-map-overlay's
    hasFilledProgressBar (Apache-2.0)."""
    H = frame.shape[0]
    reg = _region(frame, 0.15, 0.75, 0.85, 1.0)
    if reg.size == 0:
        return False
    fracs = (cv2.cvtColor(reg, cv2.COLOR_BGR2GRAY) > 40).mean(1)
    pi = int(np.argmax(fracs))
    peak = float(fracs[pi])
    if peak < 0.20 or peak > 0.60:
        return False
    off, bw = max(3, round(H * 0.015)), max(2, round(H * 0.004))
    near = np.concatenate([fracs[max(0, pi - off - bw):max(0, pi - off)],
                           fracs[min(len(fracs), pi + off):min(len(fracs), pi + off + bw)]])
    if peak - (float(near.mean()) if len(near) else 0.0) < 0.18:
        return False
    thr, lo, hi = peak * 0.6, pi, pi
    while lo > 0 and fracs[lo - 1] >= thr:
        lo -= 1
    while hi < len(fracs) - 1 and fracs[hi + 1] >= thr:
        hi += 1
    return (hi - lo + 1) >= max(2, round(H * 0.005))


DARK_SHARE = 0.85       # loading screen: share of near-black pixels in the upper picture (measured: 0.95;
                        # darkest gameplay seen: 0.75 – a dark map at match start)


def is_dark(frame) -> bool:
    """Almost black upper picture (loading screen: black with the white logo). A player lying on the
    ground has a progress bar and a nearly still picture too – but the lit game world around them. 1.34.1 (review
    P7): every 4th pixel each way, like _still – the share of a 2.6 MP region from 160 000 pixels (measured 0.95 on
    the loading screen, 0.75 on the darkest game picture: far from the 0.85 line)."""
    g = cv2.cvtColor(np.ascontiguousarray(_region(frame, 0.0, 0.0, 1.0, 0.70)[::4, ::4]), cv2.COLOR_BGR2GRAY)
    return g.size > 0 and float((g < 12).mean()) >= DARK_SHARE


@dataclass
class EndObservation:
    """What one look at the whole screen found (also used for the diagnosis)."""
    continue_fit: float | None = None      # best CONTINUE fit (0 = perfect), None = no text there
    continue_text: str = ""
    currency_groups: int = 0               # number groups top right (bloodpoints, shards, auric cells)
    currency_digits: int = 0
    currency_text: str = ""
    currency_icon: bool = True             # False: numbers there, but no bloodpoint drop (16:9 – foreign numbers)
    loading: bool = False
    static: bool = False                   # upper picture unchanged since the previous look
    dark: bool = False                     # upper picture almost black (loading screen)
    full_width: bool = False               # picture fills the ultrawide bars (menus, result screen)
    heading: bool = False                  # the "MATCH RESULT" heading top left (``result_heading``)
    heading_at: tuple | None = None        # … where the red result below it stands (``heading_place``)
    wide: bool = False                     # … or did, and it has been black since (the loading screen after it)
    reason: str | None = None
    sure: bool = False
    alone: bool = False                    # CONTINUE without the currency bar in a window without side bars
    ms: float = 0.0

    def describe(self) -> str:
        cont = "–" if self.continue_fit is None else f"{self.continue_fit:.1f} „{self.continue_text}“"
        cur = f"{self.currency_groups} Gruppen/{self.currency_digits} Ziffern"
        if self.currency_text:
            cur += f" „{self.currency_text}“" + ("" if self.currency_icon else " ohne Blutpunkte-Symbol")
        bar = (("ja, Bild still" if self.static else "ja, Bild bewegt") + (", dunkel" if self.dark else ", hell")
               if self.loading else "nein")
        out = f"CONTINUE {cont} · Währung {cur} · Ladebalken {bar}" + (" · volle Breite" if self.full_width else "")
        return out + (f" → {self.reason}{' (sicher)' if self.sure else ''}{' (allein)' if self.alone else ''}" if self.reason else " → –")


class OutOfMatchWatcher:
    """Looks at a whole screenshot and tells whether it shows a screen outside the trial.

    * result screens: the CONTINUE / FORTFAHREN button bottom right
    * lobby, menus, store, bloodweb: the currency counters top right (never shown in a trial)
    * next loading screen: the filled progress bar on an almost black, still picture
    Confirming (two looks in a row etc.) is the caller's job, see matchend.py.
    """

    CONTINUE_OK = -4.0          # fit needed for a candidate
    CONTINUE_SURE = -1.5        # fit that is trusted on its own

    def __init__(self, recognizer: Recognizer):
        from .textnorm import fold
        self.rec = recognizer
        self.scorer = LexiconScorer([fold(w) for w in CONTINUE_WORDS])
        self._thumb = None
        self._wide = False

    def _still(self, frame) -> bool:
        """Upper 70 % of the picture unchanged since the last look? A loading screen
        is still; gameplay with a progress bar (repair, heal …) never is."""
        # 1.6.4: every 4th pixel each way first – the 64×28 thumbnail still averages ~100 of them per cell, and the
        # resize of the whole region was half of the round-end look (3.6 of 8.5 ms)
        g = cv2.cvtColor(np.ascontiguousarray(_region(frame, 0.0, 0.0, 1.0, 0.70)[::4, ::4]), cv2.COLOR_BGR2GRAY)
        thumb = cv2.resize(g, (64, 28), interpolation=cv2.INTER_AREA).astype(np.int16)
        prev, self._thumb = self._thumb, thumb
        if prev is None or prev.shape != thumb.shape:
            return False
        return float(np.percentile(np.abs(thumb - prev), 99)) <= 4.0

    def observe(self, frame: np.ndarray, ignore=None) -> EndObservation:
        """``ignore``: rectangle of our own (blacked out) overlay in ``frame``."""
        t0 = time.perf_counter()
        ob = EndObservation()
        if frame is None or frame.size == 0:
            return ob
        H = frame.shape[0]
        ob.full_width = full = fills_bars(frame, ignore)
        # 1.57.204: a trial never fills the bars – the overlay pauses at once (matchend); black after such a screen is
        # the way from the result to the lobby, not the trial again
        ob.wide = self._wide = full or (getattr(self, "_wide", False) and is_dark(frame))
        ob.heading_at = heading_place(frame)
        ob.heading = ob.heading_at is not None
        ob.continue_fit, ob.continue_text = self._continue_fit(_right_region(frame, 0.78, 0.86, 0.99, full), H)
        if ob.continue_fit is not None and ob.continue_fit >= self.CONTINUE_OK:
            ob.reason, ob.sure = N_("Ergebnisbildschirm"), ob.continue_fit >= self.CONTINUE_SURE
        if full or not has_bars(frame):
            # lobby/menus with the counters fill the bars on ultrawide; black bars = trial, whose
            # score events top right would only cost OCR time (14–28 ms per look)
            strip = _right_region(frame, 0.62, 0.0, 0.12, full)
            ob.currency_groups, ob.currency_digits, ob.currency_text = self._currency(strip, H)
            if ob.reason is not None and not full and not self._has_drop(strip, H):
                # 1.57.204 (deep review STAB-04): in a 16:9 window the corner of the button is also where Windows puts
                # its notifications – a foreign "Continue" there ended the round at the first look. Every real result
                # screen shows the currency bar as well (7 of 7 in the user's log); without it the text is no proof,
                # it only counts once it has stood there far longer than a notification (MatchEndTracker.ALONE_S)
                ob.alone, ob.sure = True, False
            if ob.reason is None and ob.currency_groups >= 2 and ob.currency_digits >= 6:
                # 1.57.190 (review CORE-1, reproduced): a 16:9 window has no bars that tell a trial from a menu – two
                # plain numbers of a monitoring overlay up there (FPS 118, 1 % low 104) ended the round. Without the
                # bars one counter must carry the bloodpoint drop, which every lobby and menu shows.
                ob.currency_icon = full or self._has_drop(strip, H)
                if ob.currency_icon:
                    ob.reason = N_("Lobby/Menü")
        ob.static = self._still(frame)
        ob.loading = has_loading_bar(frame)
        ob.dark = ob.loading and is_dark(frame)
        if ob.reason is None and ob.loading and ob.static and ob.dark:   # lying on the ground: bright world
            ob.reason = N_("Ladebildschirm")
        ob.ms = (time.perf_counter() - t0) * 1000
        return ob

    def dark_menu_quit(self, frame: np.ndarray, gamma: float) -> bool:
        """1.63.13: "QUIT" at the window's right edge – the pause menu of a dark picture on ultrawide. Its backdrop in
        the bars is too dark there for ``fills_bars``, so ``observe`` looks at the edge of the 16:9 picture only.
        The corner is lifted by ``gamma`` (``loadouts.dim_gamma``): the button is grey, in a dark picture no text.
        Says nothing about the round's end; the worker opens the loadout look with it (a controller: no pointer)."""
        H, W = frame.shape[:2]
        if W * 9 <= H * 16 * 1.02:
            return False
        from .textnorm import fold
        corner = lifted(np.ascontiguousarray(_right_region(frame, 0.78, 0.86, 0.99, True)), 1 / gamma)
        return "QUIT" in fold(self._continue_fit(corner, H)[1] or "")

    def _chains_in(self, img, frame_h, lo, hi, min_letters):
        L = 0.3338 * frame_h * 16 / 9
        return _chains(_components(_text_mask(img, L)), lo * frame_h, hi * frame_h, img.shape[1],
                       min_letters=min_letters)

    def _continue_fit(self, img, frame_h):
        if img.size == 0:
            return None, ""
        best, text = None, ""
        for c in self._chains_in(img, frame_h, 0.006, 0.035, 4):
            crop = _crop_chain(img, c)
            if crop.size == 0:
                continue
            p = self.rec.probs(crop)
            g = self.rec.groups(p)
            fit = float(self.scorer.score(g).max() - best_path_logp(g))
            if best is None or fit > best:
                best, text = fit, self.rec.text(p)
        return best, text

    def currency_text(self, img, frame_h) -> str:
        """The bloodpoints of the currency bar as text ("662 887"), "" without them; ``img`` = the strip of
        ``currency_box``. 1.38.39 (user screenshots 06.11.2026): the bar reads auric cells | shards | bloodpoints
        from left to right – the counter is found by its icon (``bp_icon``), not by its place."""
        words = [w for w in self._currency_words(img, frame_h) if bp_icon(img, w)]
        for w in sorted(words, key=lambda w: -w[0]):        # the rightmost counter with the icon
            t = self._currency_read(img, w)
            if t:
                return t
        return ""

    def _has_drop(self, img, frame_h) -> bool:
        """1.57.190: one of the numbers in the strip has the bloodpoint drop left of it (``bp_icon``)."""
        return any(bp_icon(img, w) for w in self._currency_words(img, frame_h))

    @staticmethod
    def _currency_words(img, frame_h) -> list:
        """(x0, y0, x1, y1) of every group of glyphs on a text row of the currency bar (≥ 2 glyphs, rows of ≥ 3)."""
        if img.size == 0:
            return []
        L = 0.3338 * frame_h * 16 / 9
        lo, hi = 0.007 * frame_h, 0.04 * frame_h
        comps = [c for c in _components(_text_mask(img, L))
                 if lo <= c[3] <= hi and c[2] <= 1.3 * c[3] and c[4] >= 0.08 * c[2] * c[3]]
        rows = []                                           # glyphs on the same text row
        for c in sorted(comps, key=lambda c: c[1] + c[3] / 2):
            cy = c[1] + c[3] / 2
            for r in rows:
                if abs(r["cy"] - cy) <= 0.35 * r["h"] and 0.7 * r["h"] <= c[3] <= 1.4 * r["h"]:
                    r["c"].append(c)
                    break
            else:
                rows.append({"cy": cy, "h": c[3], "c": [c]})
        out = []
        for r in rows:
            if len(r["c"]) < 3:
                continue
            cs = sorted(r["c"])
            words, cur = [], [cs[0]]
            for c in cs[1:]:
                if c[0] - (cur[-1][0] + cur[-1][2]) > 1.0 * r["h"]:
                    words.append(cur)
                    cur = [c]
                else:
                    cur.append(c)
            words.append(cur)
            for w in words:
                if len(w) < 2:
                    continue
                out.append((min(c[0] for c in w), min(c[1] for c in w),
                            max(c[0] + c[2] for c in w), max(c[1] + c[3] for c in w)))
        return out

    def _currency_read(self, img, word) -> str:
        """The digits of one word of the bar ("" unless it is a number of ≥ 3 digits)."""
        x0, y0, x1, y1 = word
        h = y1 - y0
        crop = img[max(0, y0 - int(0.3 * h)):min(img.shape[0], y1 + int(0.3 * h)),
                   max(0, x0 - int(0.4 * h)):min(img.shape[1], x1 + int(0.4 * h))]
        if crop.size == 0:
            return ""
        t = self.rec.text(self.rec.probs(crop)).strip()
        n = sum(ch.isdigit() for ch in t)
        return t if n >= 3 and all(ch.isdigit() or ch in " .,'’" for ch in t) else ""

    def _currency(self, img, frame_h):
        """Number groups in the currency bar top right, e.g. „1 381“ „11 340“ „662 887“.

        The counters sit on one row, separated by coloured icons, so every
        digit group is read on its own. Returns (groups with ≥ 3 digits, digits, text).
        """
        groups, digits, texts = 0, 0, []
        for w in self._currency_words(img, frame_h):
            t = self._currency_read(img, w)
            if t:
                groups += 1
                digits += sum(ch.isdigit() for ch in t)
                texts.append(t)
        return groups, digits, " | ".join(texts[:4])
