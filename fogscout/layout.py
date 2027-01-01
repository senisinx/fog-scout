"""Keep the overlay inside the black bars of an ultrawide screen (pure logic, testable).

DBD renders 16:9 centred; on 21:9 the bars left/right are empty. A map placed there must not
reach into the game picture. Which bar applies:
  auto, top-left, bottom-left      -> left bar
  top-right, bottom-right          -> right bar
  custom                           -> the bar the overlay starts in (left edge in the left bar,
                                      right edge in the right bar); placed over the game on
                                      purpose (both edges inside the picture) -> no limit
"""
from __future__ import annotations

MIN_BAR = 200          # narrower bars (e.g. 16:10 letterbox) are not used for the map
MIN_VBAR = 100         # black bar above/below the picture (window narrower than 16:9) used for map and values
VBAR_FRESH = 3.0       # s: a measurement older than this (lobby, menus: no bars) does not count


def bar_width(gw: float, gh: float) -> float:
    """Width of one black bar left/right of the centred 16:9 picture (0 if none)."""
    return max(0.0, (gw - gh * 16 / 9) / 2)


def side_bars(gw: float, gh: float) -> bool:
    """1.46.8: does a window / screen of this size leave black bars left and right of DBD's 16:9 picture that are
    wide enough for the overlay (ultrawide)? 1920×1080 and 2560×1440: no; 2560×1080 and 3440×1440: yes."""
    return gh > 0 and bar_width(gw, gh) >= MIN_BAR


def no_bars(gw: float, gh: float) -> bool:
    """FSC-0088: the 16:9 picture fills this window – no black bar to stand in, neither beside it nor (a narrower
    window) above and below it."""
    return gh > 0 and not side_bars(gw, gh) and (gh - gw * 9 / 16) / 2 < MIN_VBAR


def bar_side(anchor: str, x: float, w: float, gx: float, gw: float, bar: float):
    """'left', 'right' or None (no bar to stay in)."""
    if bar < MIN_BAR:
        return None
    if anchor in ("auto", "top-left", "bottom-left"):
        return "left"
    if anchor in ("top-right", "bottom-right"):
        return "right"
    # 1.44.1: an own place counts as "in the bar" only with its middle in it – any overlap did before: a map dragged
    # past the bar's edge stuck to it, then jumped back into it smaller (1.45: kept – a map put into the bar fits
    # it; the limiter lines and the other elements no longer push it).
    # 1.46.3 (Saru's screenshot: a 870 × 1342 map over the survivors' portraits): the App asks with the size from
    # the slider, before fitting. A map wider than the bar had its "middle" at x + w/2 – at 80 % height and 1 %
    # from the edge already outside the 440-px bar, so it was never fitted. Judged now by the part a fitted map
    # takes at its outer edge: at most the bar's width.
    part = min(w, bar) / 2
    if x + part < gx + bar:
        return "left"
    if x + w - part > gx + gw - bar:
        return "right"
    return None


def max_width(bar: float, margin: float) -> float:
    return bar - 2 * margin


def fit_height(height: int, avail: float, img_w: int, img_h: int, minimum: int = 80) -> int:
    """Largest height <= ``height`` at which the scaled map (compose: round(img_w * h / img_h)) is at
    most ``avail`` wide. Computed from the picture size, so nothing too big is ever put on screen
    (rendering first and shrinking afterwards made the overlay pulse on every tick)."""
    if img_w <= 0 or img_h <= 0 or round(img_w * height / img_h) <= avail:
        return height
    h = int(avail * img_h / img_w) + 1
    while h > minimum and round(img_w * h / img_h) > avail:
        h -= 1
    return max(minimum, min(height, h))


def same_height(height: int, box: int, img_w: float, img_h: float) -> int:
    """1.57.161 (user: "bei 1920 sind die Maps immer verschieden gross"): the size is the map's height, so without
    a black bar that holds every map to its width a wide map came out far bigger than a square one. The height at
    which the map fits into a square of ``box`` px – its longer side is then the same for every map."""
    return fit_height(height, box, round(img_w), round(img_h), 40)


def clamp_x(side: str, x: float, w: float, gx: float, gw: float, bar: float, margin: float) -> float:
    """Move x so that [x, x+w] lies inside the bar (with margin). Wider than the bar (1.65.4: may grow past it):
    at the bar's outer edge, reaching into the game picture – never off the screen."""
    if side == "left":
        lo, hi = gx + margin, gx + bar - margin - w
    else:
        lo, hi = gx + gw - bar + margin, gx + gw - margin - w
    if hi < lo:
        return lo if side == "left" else hi
    return min(max(x, lo), hi)


def outside_slot(ox: float, ow: float, mx: float, mw: float, min_w: float = MIN_BAR):
    """Free desktop space beside a DBD window that does not fill the monitor (windowed mode):
    ("left" | "right", x0, width) or None. ``ox``/``ow``: the window's outer edges, ``mx``/``mw``:
    the monitor's work area. Left is preferred, like the left bar on ultrawide."""
    left, right = ox - mx, mx + mw - (ox + ow)
    if left >= min_w:
        return "left", mx, left
    if right >= min_w:
        return "right", ox + ow, right
    return None


def slot_x(slot, w: float, margin: float) -> float:
    """x of an overlay ``w`` wide in ``slot``: right next to the window (short way for the eyes),
    never past the monitor edge."""
    side, x0, width = slot
    if side == "left":
        return max(x0 + margin, x0 + width - margin - w)
    return x0 + margin


def bar_centre(side: str, gx: float, gw: float, bar: float) -> float:
    """x of the middle of the left/right black bar."""
    return gx + bar / 2 if side == "left" else gx + gw - bar / 2


def stack_gap(o: dict, gh: float) -> int:
    """Room between stacked cards and between the system values and a map below/above them (1.2.8, user's
    pick: one slider) – ``overlay.stack_gap`` px at 1440p, scaled with the game height."""
    return max(0, round(float(o.get("stack_gap", 8)) * gh / 1440))


def aligned_x(align: str, lo: float, hi: float, centre: float, w: float) -> float:
    """x of a block of width ``w`` in [lo, hi]: at the left edge, round ``centre`` or at the right edge (1.2.8)."""
    if align == "left":
        x = lo
    elif align == "right":
        x = hi
    else:
        x = centre - w / 2
    return min(max(x, lo), max(lo, hi))


def hud_x(side: str, gx: float, gw: float, margin: float, w: float, bar: float = 0, align: str = "centre") -> float:
    """x of the system values at the top of a bar: centred in it (1.65.2, user: "untereinander und mittig"; since
    1.2.8 ``align`` = left / centre / right), without a wide bar from the left edge / flush right."""
    if bar >= MIN_BAR:
        lo, hi = (gx + margin, gx + bar - margin - w) if side == "left" else \
            (gx + gw - bar + margin, gx + gw - margin - w)
        return aligned_x(align, lo, hi, bar_centre(side, gx, gw, bar), w)
    return gx + margin if side == "left" else gx + gw - margin - w


def vbars(measured, gw: float, gh: float, now: float):
    """(top, bottom) black bars above/below the picture to put map and system values in, or None.
    ``measured``: worker.vbars = (top, bottom, time, (w, h)). Only for windows without side bars, only while the
    measurement is fresh (the bars exist in the trial only) and for this window size."""
    if not measured or bar_width(gw, gh) >= MIN_BAR:
        return None
    top, bottom, t, size = measured
    if now - t > VBAR_FRESH or tuple(size) != (int(gw), int(gh)) or min(top, bottom) < MIN_VBAR:
        return None
    return top, bottom


def screen_pick(screens, choice, game):
    """1.57.159 (user: "die Map auf einem anderen Bildschirm anzeigen"): the screen (x, y, w, h) the map goes to, or
    None = it stays with the game. ``choice`` is the setting: "game", or the number of a screen counted from the
    left ("1" …, the order of capture.monitors). None too when that screen is not there (unplugged) or is the one
    the game is on (its centre lies in it) – the map then keeps its usual place."""
    try:
        n = int(choice)
    except (TypeError, ValueError):
        return None
    if not 1 <= n <= len(screens):
        return None
    sx, sy, sw, sh = screens[n - 1]
    gx, gy, gw, gh = game
    cx, cy = gx + gw / 2, gy + gh / 2
    if sx <= cx < sx + sw and sy <= cy < sy + sh:
        return None
    return sx, sy, sw, sh


def screen_place(screen, w: int, h: int, top: int = 0):
    """Top-left corner of a w×h map centred on ``screen``, below ``top`` pixels kept free at its upper edge."""
    sx, sy, sw, sh = screen
    return sx + max(0, (sw - w) // 2), sy + top + max(0, (sh - top - h) // 2)


def _closed_up(spans, gap: int):
    """``spans`` [(start, length)] along one axis → the start of each after every stretch nothing covers was cut
    down to ``gap`` (and the first one moved to 0)."""
    order = sorted(range(len(spans)), key=lambda i: spans[i][0])
    out, cut, end = [0] * len(spans), 0, None
    for i in order:
        start, length = spans[i]
        if end is None:
            cut = start
        elif start - end > gap:
            cut += start - end - gap
        out[i] = int(start - cut)
        end = start + length if end is None else max(end, start + length)
    return out


def pack(boxes, gap: int):
    """1.57.160 (the window with every overlay element; user: "Optimier das ganze" – the map sat small in a corner
    of a black window): ``boxes`` [(x, y, w, h)] as they were placed around the game picture → ([(x, y)] of each,
    (width, height) of all of them) with the empty room taken out: every column and every row that no box touches
    is cut down to ``gap``. Boxes keep their order and never come to lie on one another (only stretches empty over
    the whole width or height go)."""
    if not boxes:
        return [], (0, 0)
    xs = _closed_up([(b[0], b[2]) for b in boxes], gap)
    ys = _closed_up([(b[1], b[3]) for b in boxes], gap)
    width = max(x + b[2] for x, b in zip(xs, boxes))
    height = max(y + b[3] for y, b in zip(ys, boxes))
    return list(zip(xs, ys)), (int(width), int(height))


def fit_scale(w: float, h: float, avail_w: float, avail_h: float) -> float:
    """Factor (≤ 1) that makes a w×h picture fit into avail_w×avail_h."""
    if w <= 0 or h <= 0:
        return 1.0
    return min(1.0, avail_w / w, avail_h / h)


def preview_place(gw: int, gh: int, anchor: str, pos_x: float, pos_y: float, margin: int, keep_in_bar: bool,
                  w: int, h: int, drop: int = 0, align: str = "centre", lift: int = 0, block=(0, 0)):
    """Top-left corner of an overlay of w × h on a full-screen DBD (App._place_overlay's rules for the preview);
    ``drop``: room the system values (and the cards below them) take above a map at the top of the same bar,
    ``lift`` (1.2.11): room the cards at the bottom of the bar take below a map at the bottom, ``block`` (1.8.24):
    own_block() – an own place puts map + lines as one block."""
    bar = bar_width(gw, gh)
    if anchor == "auto":                                    # like App._place_overlay_map's place()
        x = (bar - w) / 2 if align == "centre" else (bar - margin - w if align == "right" else margin)
        x, y = max(margin, x), margin + drop
    elif anchor == "custom":
        x, y = round(pos_x * max(0, gw - w)), round(pos_y * max(0, gh - h - block[0])) + block[1]
    else:
        x = margin if anchor.endswith("left") else gw - w - margin
        y = margin + drop if anchor.startswith("top") else gh - h - margin - lift
    y = max(0, min(y, gh - h)) if anchor != "custom" else y                  # never off the screen (1.2.11)
    side = bar_side(anchor, x, w, 0, gw, bar) if (anchor == "auto" or keep_in_bar) else None
    if side:
        x = clamp_x(side, x, w, 0, gw, bar, margin)
    return int(x), int(y)


def preview_rect(gw: int, gh: int, anchor: str, pos_x: float, pos_y: float, height_frac: float,
                 margin_frac: float, keep_in_bar: bool, aspect: float, info_rows: int = 0, drop: int = 0,
                 grow: bool = False, lift: int = 0, fill: bool = False, same: bool = False, stacked: int = 1):
    """Where the overlay sits on a full-screen DBD of gw × gh (the overlay tab's preview, since 1.61): (x, y, w,
    h, map_h) – the same rules as App._place_overlay for the common case (no window mode, no bars above/below).
    ``aspect`` = map width / height, ``info_rows`` = lines below the map (timer counts double), ``drop`` = room
    of the system values above the map (1.64), ``fill`` (1.11.12) = as wide as the bar (fill_bar), ``same``
    (1.57.161) = outside a bar no map wider than the size asked for (same_size), ``stacked`` (2.0.1) = floors one
    below the other (Midwich: 2), each as big as one map."""
    margin = int(gh * margin_frac)
    height = int(gh * min(0.9, max(0.05, height_frac) * stacked))
    height = max(40, min(height, gh - drop - lift - 2 * margin))
    bar = bar_width(gw, gh)

    def size(hm):
        info = 0 if not info_rows else round(hm * (0.11 + 0.055 * max(0, info_rows - 2)))
        return max(1, round(hm * aspect)), hm + info

    w, h = size(height)
    x0, _y0 = preview_place(gw, gh, anchor, pos_x, pos_y, margin, False, w, h, drop)
    side = bar_side(anchor, x0, w, 0, gw, bar) if (anchor == "auto" or keep_in_bar) else None
    if side and not grow:
        if fill:                                            # as big as the room: the bar's width decides
            height = max(40, min(int(gh * 0.9), gh - drop - lift - 2 * margin))
            w, h = size(height)
        avail = max_width(bar, margin)
        if w > avail:
            height = max(40, int(height * avail / w))
            w, h = size(height)
    elif same:
        height = same_height(height, int(gh * min(0.9, max(0.05, height_frac))), aspect * 1000, 1000)
        w, h = size(height)
    x, y = preview_place(gw, gh, anchor, pos_x, pos_y, margin, keep_in_bar, w, h, drop)
    return x, y, w, h, height


def hud_preview_xy(side: str, gw: int, gh: int, margin: int, size, own=None, map_rect=None, align: str = "centre",
                   gap=None, top: int = 0):
    """Top-left corner of the system values on a full-screen DBD (App._hud_place / _hud_follow_map, 1.64)."""
    w, h = size
    if side == "top":                                       # FSC-0089: the flat bar, over the picture's top edge
        return int((gw - w) / 2), margin
    if side == "custom":
        fx, fy = own or (1.0, 0.0)
        return int(fx * max(0, gw - w)), int(fy * max(0, gh - h))
    if side == "above" and map_rect:
        x, y, mw, mh = map_rect
        gap = max(2, margin // 2) if gap is None else gap
        bar = bar_width(gw, gh)
        lo, hi = 0, gw - w
        if bar >= MIN_BAR and x < bar:
            lo, hi = gap, bar - gap - w
        elif bar >= MIN_BAR and x + mw > gw - bar:
            lo, hi = gw - bar + gap, gw - gap - w
        hx = min(max(x + (mw - w) / 2, lo), max(lo, hi))
        hy = y - gap - h if y - gap - h >= top else y + mh + gap        # top = the bar's limiter line (1.8.14)
        return int(hx), int(hy)
    return int(hud_x("left" if side == "left" else "right", 0, gw, margin, w, bar_width(gw, gh), align)), margin


def pos_from_point(gw: int, gh: int, w: int, h: int, cx: float, cy: float):
    """Own position (pos_x, pos_y as in the settings) that puts an overlay of w × h with its centre at (cx, cy)."""
    fx = (cx - w / 2) / max(1, gw - w)
    fy = (cy - h / 2) / max(1, gh - h)
    return min(1.0, max(0.0, fx)), min(1.0, max(0.0, fy))


def media_xy(spot: str, game, size, margin: int, hud=None, own=None, align: str = "centre", gap=None, band=None):
    """Top-left corner of the music card (1.64): "below" the system values (centred under them; without them at
    the top of the right bar), "bottom_right" / "bottom_left" in the black bar (1.65.2: centred in it, on one
    line with the system values above), "custom" = ``own`` (share of the free room in the game window, like the
    system values' own place). 1.2.8: ``align`` = left / centre / right in the bar and under the card above,
    ``gap`` = px below the card above (default half the margin)."""
    gx, gy, gw, gh = game
    w, h = size
    bar = bar_width(gw, gh)
    gap = max(2, margin // 2) if gap is None else gap
    if spot == "custom":                      # 1.2.5: by its centre – a wider/taller card (long title) stays put
        fx, fy = own or (1.0, 1.0)
        return (min(max(gx + fx * gw - w / 2, gx), gx + max(0, gw - w)),
                min(max(gy + fy * gh - h / 2, gy), gy + max(0, gh - h)))
    if spot in ("bottom_left", "bottom_right"):
        side = "left" if spot == "bottom_left" else "right"
        return hud_x(side, gx, gw, margin, w, bar, align), gy + gh - margin - h
    if hud:
        x = aligned_x(align, gx + margin, gx + gw - margin - w, hud[0] + hud[2] / 2, w)
        if align == "left":
            x = min(max(hud[0], gx + margin), gx + gw - margin - w)
        elif align == "right":
            x = min(max(hud[0] + hud[2] - w, gx + margin), gx + gw - margin - w)
        lo, hi = band or (gy + margin, gy + gh - margin)   # 1.8.14: the limiter lines of the bar
        y = hud[1] + hud[3] + gap
        if y + h > hi:                                   # no room below (the card above sits at the bottom, 1.2.11
            y = hud[1] - gap - h                         # sweep): above it instead, never off the screen
            if y < lo:
                y = max(lo, hi - h)
        return x, y
    return hud_x("right", gx, gw, margin, w, bar, align), gy + margin


INPUT_SPOTS = ("bottom_left", "bottom_right", "custom")
INPUT_SCALE = (60, 200)        # 1.39: size slider of the input card, percent
INPUT_BASE = 0.08              # … its height at 100 %, share of the game height (115 px at 1440p)


def inputs_height(o: dict, game, margin: int, ratio: float) -> int:
    """1.39: pixel height of the input card (``ratio`` = its width / height) – its size setting, and in a black bar
    never wider than the bar (smaller instead), like every card."""
    _gx, _gy, gw, gh = game
    scale = min(INPUT_SCALE[1], max(INPUT_SCALE[0], float(o.get("inputs_scale", 1.0)) * 100)) / 100
    h = max(24, int(gh * INPUT_BASE * scale))
    bar = bar_width(gw, gh)
    if o.get("inputs_pos", "bottom_right") != "custom" and bar >= MIN_BAR:
        fit = max_width(bar, margin)
        if round(h * ratio) > fit:
            h = max(24, int(fit / ratio))
    return h


# 1.57: the other survivors' loadouts beside DBD's survivor list. 1.57.1: placed by the portraits the worker found
# in the HUD (loadouts.HudFinder); without them (preview, "Overlay testen") at the list's usual rows – measured on the
# user's 3440×1440 HUD: the first other survivor at 50.4 % of the picture's height, the rows 8.2 % apart, a portrait
# 5 % tall
LOADOUT_SCALE = (50, 200)      # size slider, percent
LOADOUT_TOP = 0.504            # centre of the first other survivor's portrait, share of the picture's height
LOADOUT_STEP = 0.082           # rows apart
LOADOUT_FACE = 0.05            # a portrait's height
LOADOUT_LEFT = 0.052           # the portraits' left edge, share of the picture's width
LOADOUT_PER_FACE = 1.3         # a survivor's perk diamond: this many portraits tall (fits between the picture's
                               # edge and the portraits with item and add-ons, user's HUD)
# 1.57.3 (user: "evtl. unter dem Namen der entsprechenden Person", "Perks in einer Reihe"): the four perks in one row
# below the name – measured on the user's HUD in portraits from the portrait's centre: the name begins 1.1 to the
# right and ends 0.37 below; the next row's status icon begins 0.9 below
# 1.57.17 (user: "Das Problem unter dem Namen ist, dass es Hook-State-Bar und Health-Bar versteckt", then "Lieber
# neben dem Generator-Zeichen"): right below the name DBD draws the hook stages and the health state, so the row goes
# up to the line of the survivor's status icon (the generator) – measured on the user's HUD in portraits from the
# portrait's centre: that icon (with its marks) spans 1.06 … 1.96 to the right and 0.75 … 0.10 above, the name begins
# 0.11 below, the row above ends 1.07 above
# 1.57.21 (user: "Meg Broken-Logo überlappt"): a status (Broken, the "!" marks) widens the status line – room for it
LOADOUT_NAME_X = 2.5           # the row's left edge right of the portrait's centre (right of the status icon)
LOADOUT_NAME_Y = -0.33         # its centre relative to the portrait's centre (the status icon's middle; 2.0: measured anew
                               # at full size, its ring spans 0.68 above … 0.02 below – the row stood 6 px too high)
LOADOUT_ROW_H = 0.46           # its height (a perk's diamond)
LOADOUT_NAME_ROOM = 0.6        # at most this tall (more would reach the name or the row above)


def loadout_scale(o: dict) -> float:
    return min(LOADOUT_SCALE[1], max(LOADOUT_SCALE[0], float(o.get("loadouts_scale", 1.0)) * 100)) / 100


def loadout_rows(o: dict, game, rows) -> tuple:
    """(cluster px, [(row, centre y px on screen)], the portraits' left edge px, a portrait's size px, the portraits'
    centre x px) for ``rows`` (``loadouts.Row``): at the
    place the worker found its portrait (``Row.hud``, shares of the game window), a row without one at the list's
    usual row – only when no row has a place (the sample); otherwise it is left out."""
    gx, gy, gw, gh = game
    vw, vh = min(gw, gh * 16 / 9), min(gh, gw * 9 / 16)
    vx, vy = gx + (gw - vw) / 2, gy + (gh - vh) / 2
    found = [r for r in rows if r.hud]
    if found:
        sides = sorted(r.hud[2] for r in found)
        face = sides[len(sides) // 2] * gh
        out = [(r, gy + r.hud[1] * gh) for r in found]
        mid = min(gx + r.hud[0] * gw for r in found)                  # one size for all (a framed portrait is found
        left = mid - face / 2                                          # a little larger)
    else:
        face = LOADOUT_FACE * vh
        out = [(r, vy + (LOADOUT_TOP + i * LOADOUT_STEP) * vh) for i, r in enumerate(rows)]
        left = vx + LOADOUT_LEFT * vw
        mid = left + face / 2
    cluster = max(18, int(face * LOADOUT_PER_FACE * loadout_scale(o)))
    return cluster, sorted(out, key=lambda rc: rc[1]), left, face, mid


def loadouts_xy(spot: str, game, size, margin: int, top: float, own=None, left: float | None = None):
    """1.57: top-left corner of the loadouts (``size``; ``top`` = where the first row's diamond begins) – "hud" =
    right before the portraits (``left`` = their left edge, the user's sketch) when there is room inside the 16:9
    picture, else beside its left edge (in the black bar when it is wide enough, else just inside), at the height of
    the portraits; "custom" = ``own`` (share of the window where its centre is). Never outside the game window."""
    gx, gy, gw, gh = game
    w, h = size
    if spot == "custom":
        fx, fy = own or (0.05, 0.6)
        x, y = gx + fx * gw - w / 2, gy + fy * gh - h / 2
    else:
        vw = min(gw, gh * 16 / 9)
        vx = gx + (gw - vw) / 2
        gap = max(2, margin // 2)
        if left is not None and left - w - 2 >= vx:      # just before the portraits, as close as it can
            x = left - w - min(gap, left - w - vx)
        else:
            x = vx - w - gap if vx - gx >= w + gap else vx + gap
        y = top
    x = min(max(x, gx), gx + gw - w)
    y = min(max(y, gy), gy + gh - h)
    return int(round(x)), int(round(y))


def inputs_xy(spot: str, game, size, margin: int, own=None, bands=None):
    """1.39: top-left corner of the input card – "bottom_left" / "bottom_right" = centred at the bottom of that black
    bar (between its limiter lines); without bars in that corner of the game window; "custom" = ``own`` (share of
    the window where its centre is, like the music card). Never outside the game window."""
    gx, gy, gw, gh = game
    w, h = size
    if spot == "custom":
        fx, fy = own or (0.0, 1.0)
        x, y = gx + fx * gw - w / 2, gy + fy * gh - h / 2
    else:
        left = spot != "bottom_right"
        bar = bar_width(gw, gh)
        if bar >= MIN_BAR and w <= bar - 2 * margin:
            x = gx + (bar - w) / 2 if left else gx + gw - bar + (bar - w) / 2
        else:
            x = gx + margin if left else gx + gw - margin - w
        y = gy + gh - margin - h
    x = min(max(x, gx), gx + max(0, gw - w))
    y = min(max(y, gy), gy + max(0, gh - h))
    if spot != "custom":
        x, y = clamp_box((x, y, w, h), game, bands)[:2]
    return int(x), int(y)


STACK_ANCHORS = {"below": "hud", "under_today": "today", "under_music": "music"}


def stack_order(spots: dict) -> list:
    """[(name, anchor)] for the cards that may hang below another element (1.2.7, user: "Elemente stapeln"), in
    the order to place them: an anchor before the card below it. ``spots`` = {name: its position setting};
    ``anchor`` = "hud" / another name / None (a place of its own). A card under a card that is not there, or in a
    loop (today under music, music under today), hangs below the system values instead."""
    rest = {n: STACK_ANCHORS.get(s) for n, s in spots.items()}
    order = list(spots)
    out, done = [], {"hud"}
    while rest:
        ready = [n for n, a in rest.items() if a is None or a in done]
        if not ready:                                       # a loop: the first one goes below the system values
            rest[min(rest, key=order.index)] = "hud"
            continue
        for n in sorted(ready, key=order.index):
            a = rest.pop(n)
            out.append((n, "hud" if a is not None and a != "hud" and a not in spots else a))
            done.add(n)
    return out


def hangs_on_hud(name: str, spots: dict) -> bool:
    """Whether the card's chain of anchors ends at the system values (then it waits for them when they follow
    the map); a bar corner or an own place does not (1.2.11)."""
    seen = set()
    while True:
        anchor = STACK_ANCHORS.get(spots.get(name))
        if anchor is None:
            return False
        if anchor == "hud" or anchor in seen or anchor not in spots:
            return True
        seen.add(name)
        name = anchor


def place_cards(game, cards: dict, hud_box, margin: int, align: str = "centre", gap=None,
                up: bool = False, below_box=None, bands=None, own_lines=None) -> dict:
    """Top-left corner and size of every card ("today", "music") in stacking order (1.2.11: the one place for
    App and preview). ``cards`` = {name: ((w, h) or None, position setting, own place)}; a card hangs below its
    anchor's box – below the system values when the anchor is not there – or stands in the bar / at its own
    place (media_xy). ``up``: the system values sit right above the map, so the stack grows upwards from them –
    without room above, a card goes below ``below_box`` (the map) instead. Returns {name: (x, y, w, h)} for the
    cards with a size."""
    order = stack_order({n: c[1] for n, c in cards.items()})
    boxes, out, corners = {"hud": hud_box}, {}, {}
    gy, gh = game[1], game[3]
    g = gap if gap is not None else max(2, margin // 2)
    for name, anchor in order:
        size, spot, own = cards[name]
        if not size:
            boxes[name] = None
            continue
        under = (boxes.get(anchor) or boxes.get("hud")) if anchor else None
        side = box_side(under, game) if bands and under else None
        band = bands[side] if side else None
        lo, hi = band or (gy + margin, gy + gh - margin)
        x, y = media_xy("below" if anchor else spot, game, size, margin, under, own, align, gap, band)
        if anchor and under is not None and up:         # above the card / values it hangs on (the map is below)
            y = under[1] - g - size[1]
            if y < lo:                                  # no room above: below the map (and what hangs there)
                floor = below_box if below_box is not None else under
                y = min(hi - size[1], floor[1] + floor[3] + g)
                below_box = (floor[0], y, size[0], size[1])
        if spot in corners:                             # two cards in the same bottom corner: the second above
            y = max(lo, corners[spot][1] - g - size[1])
        # 1.8.14: between the limiter lines of its bar (a bottom corner from the bottom line up). 1.45 (user: "fühlt
        # sich eng an"): an own place is free – only inside the window (media_xy), never pulled between the lines
        box = (int(x), int(y), int(size[0]), int(size[1]))
        out[name] = boxes[name] = clamp_box(box, game, own_lines if spot == "custom" and not anchor else bands)
        if anchor:                                      # two cards below the same element: the second below the
            boxes[anchor] = out[name]                   # first (1.2.11 sweep: they sat on top of each other)
        elif spot in ("bottom_left", "bottom_right"):
            corners[spot] = out[name]
    return out


def bar_stack(boxes, x0: float, x1: float, gy: float, gh: float, margin: int, gap: int):
    """(drop, lift): how far the elements standing at the top / the bottom of the bar [x0, x1] reach down / up
    (1.2.11, one rule for App and preview): a box at the top edge counts, and every box that hangs right below
    it (within ``gap`` + a few px) – the same from the bottom up. ``boxes`` = (x, y, w, h) of the system values
    and the cards; a map at the top of that bar moves below the stack, one at the bottom above it."""
    inside = [b for b in boxes if b and b[0] < x1 and b[0] + b[2] > x0]
    drop, lift = 0, 0
    bottom = gy + margin
    for b in sorted(inside, key=lambda b: b[1]):
        if b[1] <= bottom + gap + 2:
            bottom = max(bottom, b[1] + b[3])
    if bottom > gy + margin:
        drop = int(bottom - gy)
    top = gy + gh - margin
    for b in sorted(inside, key=lambda b: b[1] + b[3], reverse=True):
        if b[1] + b[3] >= top - gap - 2:
            top = min(top, b[1])
    if top < gy + gh - margin:
        lift = int(gy + gh - top)
    return drop, lift


# 1.8.14 (user: "in beiden schwarzen Bereichen so einen Limiter … 2 Stück, wo die GUI-Elemente nicht überschreiten
# dürfen, oben und unten"): per black bar a line at the top and one at the bottom; every element in that bar stays
# between them. overlay.bar_limits = [left top, left bottom, right top, right bottom] as shares of the game height
# (top from the top edge, bottom from the bottom edge) – a list, so the preview's cache key sees a change.
LIMIT_DEFAULT = 0.08          # where the lines start when the limiter is switched on
LIMIT_MAX = 0.45              # a line never further in than this
LIMIT_MIN_ROOM = 0.15         # the lines keep at least this share of the height between them
LIMIT_SIDES = ("left", "right")


def limit_pair(limits, side: str) -> tuple:
    """(top, bottom) shares of one bar from the setting – clamped, and never closer than LIMIT_MIN_ROOM."""
    i = 0 if side == "left" else 2
    try:
        t, b = float(limits[i]), float(limits[i + 1])
    except (TypeError, ValueError, IndexError):
        t = b = 0.0
    t, b = min(LIMIT_MAX, max(0.0, t)), min(LIMIT_MAX, max(0.0, b))
    over = t + b - (1 - LIMIT_MIN_ROOM)
    if over > 0:
        t, b = t - over / 2, b - over / 2
    return t, b


def bar_bands(o: dict, game, margin: int):
    """{"left": (top y, bottom y), "right": (…)} – the room between the lines of each black bar (absolute screen
    y; at least ``margin`` from the edges), or None when the limiter is off or the window has no side bars.
    (1.8.25–1.57.9 Discord's keep-out areas moved the lines too – removed, user: "Drin soll nur Fog Scout sein".)"""
    gx, gy, gw, gh = game
    if gh <= 0 or bar_width(gw, gh) < MIN_BAR or not o.get("bar_limits_on"):
        return None
    out = {}
    for side in LIMIT_SIDES:
        t, b = limit_pair(o.get("bar_limits"), side)
        top, bottom = int(gy + max(margin, round(t * gh))), int(gy + gh - max(margin, round(b * gh)))
        if bottom - top < gh * LIMIT_MIN_ROOM:           # never squeezed to nothing
            bottom = top + int(gh * LIMIT_MIN_ROOM)
        out[side] = (top, bottom)
    return out


def boxes_overlap(a, b, pad: int = 0) -> bool:
    return (a[0] < b[0] + b[2] + pad and b[0] < a[0] + a[2] + pad and
            a[1] < b[1] + b[3] + pad and b[1] < a[1] + a[3] + pad)


def own_places(o: dict, sysinfo: str) -> set:
    """1.45: the elements standing at a place the user put them (position setting "custom") – kept exactly there;
    only the others make way (resolve ``keep``)."""
    spots = {"hud": sysinfo, "today": o.get("today_pos"), "music": o.get("media_pos"), "text": o.get("info_pos"),
             "inputs": o.get("inputs_pos"), "loadouts": o.get("loadouts_pos"), "charts": o.get("charts_pos"),
             "timers": o.get("timers_pos"), "duel": o.get("duel_pos")}
    return {name for name, spot in spots.items() if spot == "custom"}


def own_overlaps(boxes, keep) -> set:
    """1.45: the hand-placed elements lying on another hand-placed one – allowed (the user's will), only shown in the
    edit mode."""
    own = [(n, b) for n, b in boxes if b and n in keep]
    return {n for i, (n, b) in enumerate(own) for m, c in own if m != n and boxes_overlap(b, c)}


def held_at_list(o: dict, box, fixed, game) -> dict:
    """FSC-0104 (user's 1987×1117 window: the points made the infos taller, they pushed the loadouts onto the names):
    the loadouts stand at DBD's own list and are held there – what touches them makes way. {"loadouts": (box, side)}
    for ``resolve``; ``side`` = where there is room beside them ("name": right of the row, "hud": left, away from
    the list). {} at an own place, in a black bar and on a ``fixed`` box (the map: there they make way as before)."""
    spot = o.get("loadouts_pos", "hud")
    if not box or spot == "custom" or box_side(box, game) or any(f and boxes_overlap(box, f) for f in fixed):
        return {}
    return {"loadouts": (tuple(box), "left" if spot == "hud" else "right")}


def resolve(boxes, fixed, game, bands, gap: int, keep=(), held=None) -> dict:
    """1.8.25 (user: "alle UI-Elemente beachten, damit es immer sauber aussieht"): {name: (dx, dy)} so that no box
    lies on an earlier one or on a ``fixed`` box (the map). ``boxes`` = [(name, (x, y, w, h))] in priority order;
    a box that collides moves up or down to the nearest free place in its bar between its lines (else on the
    screen) – without one, sideways within its bar (a narrow area reaching in from the game picture); with no
    free place at all it stays where it is. 1.45 (user: "fühlt sich eng an"): the names in ``keep`` (own places,
    see own_places) move only off a ``fixed`` box (the map) – not for another element; the others go around them.
    (1.8.29–1.57.9 also around Discord's overlay areas – removed, user: "Drin soll nur Fog Scout sein".)
    FSC-0104: ``held`` (held_at_list) stays put; the others, own places too, move off it like off the map."""
    keep, held = set(keep), held or {}
    boxes = [(n, b) for n, b in boxes if n not in held]
    first = {}
    for n, b in boxes:                                # own places: each moves off the map only (not off another)
        if n in keep and b:
            first.update(_resolve([(n, b)], fixed, game, bands, gap, held=held))
    if first:
        boxes = [(n, (b[0] + first[n][0], b[1] + first[n][1], b[2], b[3]) if n in first else b) for n, b in boxes]
    out = _resolve(boxes, fixed, game, bands, gap, keep, held)
    return {**out, **first}


def _resolve(boxes, fixed, game, bands, gap: int, keep=frozenset(), held=None) -> dict:
    gx, gy, gw, gh = game
    bar = bar_width(gw, gh)
    placed = [tuple(f) for f in fixed if f] + [tuple(b) for n, b in boxes if b and n in keep]

    def taken(b) -> bool:                  # on a placed box
        return any(boxes_overlap(b, p) for p in placed)

    out = {}
    for name, box in boxes:
        if not box or name in keep:                   # 1.45: an own place stays – the others go around it
            continue
        x, y, w, h = box
        if taken(box):
            side = box_side(box, game)
            top, bottom = bands[side] if bands and side else (gy, gy + gh)
            left, right = ((gx, gx + bar) if side == "left" else (gx + gw - bar, gx + gw)) if side else (gx, gx + gw)
            cands = {y}
            for p in placed:
                cands |= {p[1] + p[3] + gap, p[1] - gap - h}
            spot = next((c for c in sorted(cands, key=lambda c: (abs(c - y), c))
                         if top <= c and c + h <= bottom and not taken((x, c, w, h))), None)
            if spot is not None:
                y = spot
            else:
                xs = set()
                for p in placed:
                    xs |= {p[0] + p[2] + gap, p[0] - gap - w}
                spot = next((c for c in sorted(xs, key=lambda c: (abs(c - x), c))
                             if left <= c and c + w <= right and not taken((c, y, w, h))), None)
                if spot is not None:
                    x = spot
        for h_box, h_side in (held or {}).values():       # FSC-0104: off the held box the shortest way – aside to its
            if boxes_overlap((x, y, w, h), h_box):          # free side, or up/down
                side = box_side(box, game)
                top, bottom = bands[side] if bands and side else (gy, gy + gh)
                left, right = ((gx, gx + bar) if side == "left" else (gx + gw - bar, gx + gw)) if side \
                    else (gx, gx + gw)
                around = placed + [h_box]
                ys = {y} | {c for p in around for c in (p[1] + p[3] + gap, p[1] - gap - h)}
                aside = h_box[0] + h_box[2] + gap if h_side == "right" else h_box[0] - gap - w
                free = [(cx, cy) for cx in (x, aside) for cy in ys
                        if left <= cx and cx + w <= right and top <= cy and cy + h <= bottom
                        and not any(boxes_overlap((cx, cy, w, h), p) for p in around)]
                x, y = min(free, key=lambda c: (abs(c[0] - x) + abs(c[1] - y), c), default=(x, y))
        if (x, y) != tuple(box[:2]):
            out[name] = (int(x - box[0]), int(y - box[1]))
        placed.append((x, y, w, h))
    return out


def column_widths(boxes: dict, game, widths: dict | None = None) -> dict:
    """1.8.29 (user: "rechts sind die Felder nicht untereinander"): the cards in the same black bar share one
    width – the widest of them. ``boxes`` = {name: (x, y, w, h)} as placed; ``widths`` = natural widths to count
    instead of the boxes' (the App: before any widening). Returns {name: width} for the cards that get wider."""
    sides = {n: box_side(b, game) for n, b in boxes.items() if b}
    nat = {n: int((widths or {}).get(n, boxes[n][2])) for n in sides}
    out = {}
    for n, s in sides.items():
        if s is None:
            continue
        w = max(nat[m] for m, s2 in sides.items() if s2 == s)
        if w > nat[n]:
            out[n] = w
    return out


def box_side(box, game):
    """"left" / "right": the black bar the box's centre is in, None over the game picture (or no bars)."""
    if not box:
        return None
    gx, _gy, gw, gh = game
    bar = bar_width(gw, gh)
    if bar < MIN_BAR:
        return None
    cx = box[0] + box[2] / 2
    return "left" if cx < gx + bar else "right" if cx > gx + gw - bar else None


def own_bands(o: dict, bands):
    """1.45 (user: "fühlt sich eng an"): the lines that hold an own place – only those the user switched on
    (Grenzen an); the bands narrowed by Discord's areas alone no longer hold what was put there by hand. Kept
    when on (1.8.22, user: "Midwich ignoriert die Regel")."""
    return bands if o.get("bar_limits_on") else None


def clamp_box(box, game, bands):
    """The box moved up/down so it stays between the lines of its bar (taller than the room: at the top line)."""
    side = box_side(box, game) if bands else None
    if side is None:
        return box
    top, bottom = bands[side]
    x, y, w, h = box
    return (x, int(max(top, min(y, bottom - h))), w, h)


def own_room(box, game, bands) -> int:
    """1.8.22 (user: "Midwich ignoriert die Regel" – both floors at an own place ran past the bottom line): how tall
    a box at an own place may be – the room between the lines of its bar, else the game's height."""
    side = box_side(box, game) if bands else None
    if side is None:
        return game[3]
    top, bottom = bands[side]
    return max(0, bottom - top)


def follow_reserve(hud_h: int, card_sizes: dict, spots: dict, gap: int) -> int:
    """Room above the map for the system values "right above the map" and the cards hanging on them (1.8.14):
    between limiter lines the map makes room for them, so the chain fits above it instead of spilling over."""
    if not hud_h:
        return 0
    return int(hud_h + gap + sum(size[1] + gap for name, size in card_sizes.items()
                                 if size and hangs_on_hud(name, spots)))


def bar_room(boxes, x0: float, x1: float, gy: float, gh: float, margin: int, gap: int, band=None):
    """(drop, lift) for the map in the bar [x0, x1] as App and preview use them (y = gy + margin + drop, bottom =
    gy + gh - margin - lift): what stands at the top / bottom of the bar (bar_stack, + a margin), measured from
    the limiter lines ``band`` = (top y, bottom y) when there are some (1.8.14) – the map then starts at the line."""
    top, bottom = band or (gy + margin, gy + gh - margin)
    d, li = bar_stack(boxes, x0, x1, top - margin, bottom - top + 2 * margin, margin, gap)
    return ((d + margin if d else 0) + int(top - margin - gy),
            (li + margin if li else 0) + int(gy + gh - margin - bottom))


def map_bar_range(anchor: str, pos_x: float, gx: float, gw: float, bar: float):
    """x range of the black bar the map stands in (for bar_stack), or None without bars / over the picture."""
    if bar < MIN_BAR:
        return None
    if anchor in ("auto", "top-left", "bottom-left"):
        return gx, gx + bar
    if anchor in ("top-right", "bottom-right"):
        return gx + gw - bar, gx + gw
    x = gx + pos_x * gw                                    # custom: the bar its left edge starts in
    if x < gx + bar:
        return gx, gx + bar
    if x >= gx + gw - bar:
        return gx + gw - bar, gx + gw
    return None


def media_own(gw: float, gh: float, size, x: float, y: float):
    """``media_xy`` of a music card of ``size`` whose top-left corner is at (x, y) in the game window (1.2.5: the
    share of the window where its centre is – before, the share of the free room, so a card that got wider with
    a long title moved, user: "nicht mehr zentriert")."""
    w, h = size
    return (round(min(1.0, max(0.0, (x + w / 2) / max(1, gw))), 4),
            round(min(1.0, max(0.0, (y + h / 2) / max(1, gh))), 4))


def steady_width(state, key, w: int):
    """(new state, width to place by) for a block whose width changes with its values (1.64.7, user: the system
    values moved left and right): the widest width seen for the same ``key`` (side, size, row labels) – placed
    by it, a right-aligned block keeps its left edge instead of following every "38 %" → "100 %"."""
    if state is None or state[0] != key:
        return (key, w), w
    width = max(state[1], w)
    return (key, width), width



SHRINK_AFTER = 8.0           # s a card's smaller content must last before the card gets smaller (1.8.30)


def steady_box(state, key, w: int, h: int, now: float, hold: float = SHRINK_AFTER):
    """(new state, width, height) for a card whose content comes and goes for a moment (1.8.30, user: "wenn Spotify
    den Song wechselt, werden die Felder kurz kleiner und wieder normal – die Felder sollen ihre fixe Grösse
    behalten"): the largest size seen for the same ``key``; it only gets smaller once the smaller content has
    lasted ``hold`` seconds (a song change without cover or queue for a second never shows). Another ``key``
    (style, size, layout) starts anew."""
    if state is None or state[0] != key:
        return (key, int(w), int(h), None), int(w), int(h)
    _k, sw, sh, since = state
    if w >= sw and h >= sh:
        return (key, int(w), int(h), None), int(w), int(h)
    if since is None:
        since = now
    if now - since >= hold:                      # it stayed smaller: the card follows
        return (key, int(w), int(h), None), int(w), int(h)
    sw, sh = max(sw, int(w)), max(sh, int(h))
    return (key, sw, sh, since), sw, sh


# 1.8.24 (user: "Zeit etc. nicht mehr mit der Map verbunden – ich will ab und zu nur die Map-Grösse ändern"): the
# map's lines (timer, record, server) as an element of their own: right below / above the map, at an own place, or
# drawn into the map window as before ("inside")
INFO_SPOTS = ("below", "above", "custom", "inside", "inside_top")      # 1.8.34: inside, lines above the map


def info_apart(o: dict) -> bool:
    """The lines are their own element (not with "nur Infos": then they are all there is)."""
    return (o.get("info_pos", "below") in ("below", "above", "custom") and bool(o.get("show_map", True))
            and bool(o.get("show_info", True)))


def info_reserve(o: dict, size, gap: int):
    """(drop, lift) the lines take right above / below the map in its bar – the map makes room for them."""
    if not size or not info_apart(o) or o.get("anchor") == "custom":
        return 0, 0
    spot = o.get("info_pos", "below")
    return (size[1] + gap, 0) if spot == "above" else (0, size[1] + gap) if spot == "below" else (0, 0)


def own_block(o: dict, size, gap: int):
    """(extra, shift) of a map at an own place whose lines hang right below / above it (1.8.24, user screenshot:
    the lines sat on Midwich's top floor): the vertical slider places map + lines as one block – ``extra`` = what
    the lines add to its height, ``shift`` = how far the map sits below the block's top (lines above it)."""
    if not size or not info_apart(o) or o.get("anchor") != "custom":
        return 0, 0
    spot = o.get("info_pos", "below")
    if spot not in ("below", "above"):
        return 0, 0
    extra = size[1] + gap
    return extra, (extra if spot == "above" else 0)


def info_xy(spot: str, map_rect, size, game, gap: int, margin: int, own=None, align: str = "centre",
            bands=None, own_lines=None):
    """Top-left corner of the lines: centred (or aligned like the bar) right below / above the map – the other
    side when there is no room –, in the map's bar; ``custom``: their centre at ``own`` (shares of the window,
    like the music card)."""
    gx, gy, gw, gh = game
    w, h = size
    if spot == "custom" or not map_rect:
        fx, fy = own or (0.5, 0.5)
        x, y = gx + fx * gw - w / 2, gy + fy * gh - h / 2
    else:
        mx, my, mw, mh = map_rect
        x = mx + (mw - w) / 2 if align == "centre" else (mx if align == "left" else mx + mw - w)
        below, above = my + mh + gap, my - gap - h
        y = above if spot == "above" else below
        if spot == "above" and y < gy:
            y = below
        elif spot != "above" and y + h > gy + gh:
            y = above
        bar = bar_width(gw, gh)
        if bar >= MIN_BAR and mx < gx + bar:
            x = clamp_x("left", x, w, gx, gw, bar, margin)
        elif bar >= MIN_BAR and mx + mw > gx + gw - bar:
            x = clamp_x("right", x, w, gx, gw, bar, margin)
    x = min(max(x, gx), gx + max(0, gw - w))
    y = min(max(y, gy), gy + max(0, gh - h))
    if spot == "custom" and own_lines:            # 1.45: an own place keeps only to the lines switched on
        y = clamp_box((x, y, w, h), game, own_lines)[1]
    return int(x), int(y)


def union(a, b):
    """The box around two boxes (x, y, w, h); a missing one counts as nothing."""
    if not a or not b:
        return a or b
    x0, y0 = min(a[0], b[0]), min(a[1], b[1])
    x1, y1 = max(a[0] + a[2], b[0] + b[2]), max(a[1] + a[3], b[1] + b[3])
    return (x0, y0, x1 - x0, y1 - y0)
