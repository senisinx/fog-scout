"""The overlay element "1v1" (1.57.125, user: "1v1 soll eigenes Element werden", "oben angezeigt wie früher diese
Punktestände bei Fussball"): a scoreboard of the 1v1 chase clock (timers.Chase) – each side's name and time, the
score of the finished pairs in the middle, the side whose turn it is lit; under each time that side's record
(1.57.142, user: "Win und Lose vom jeweiligen Spieler unter dem Timer"): "W 3  L 1" = pairs it won / lost.

Pure: draws a PIL picture, never from the values' size – the board has one size per height (the times always in
the form m:ss.t, the score up to two digits each), so it never breathes. Nothing is read from the game; the clock
runs by hotkey (or stops on a down the survivor list showed, app_timers)."""
from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

from . import timers
from .i18n import N_, _

SIDES = (N_("ICH"), N_("GEGNER"))       # the default names: side 0 = the user, side 1 = the opponent
NAME_CHARS = 12                         # an own name: at most this many characters
HEIGHT = 0.075                          # the board's height at 100 %, share of the game height
SCALE = (50, 200)                       # size slider, percent
WIDTH = 4.6                             # its width, in heights
TALL = 1.28                             # the picture's height, in heights: the record row under the times
TOP = 0.055                             # spot "top": its top edge below the game's top, share of the game height
SPOTS = [("top", N_("Oben in der Mitte")), ("custom", N_("Eigene Position (mit der Maus verschieben)"))]

# 1.57.129 (user: "Linker Spieler andere Farbe als rechter Spieler"): each side's own colour – name, the line under
# its time, its edge of the board and its number of the score; blue and violet, apart from the green / red of a
# pair's WIN / LOSE
SIDE_COLOURS = ((74, 158, 255, 255), (190, 110, 255, 255))
WIN = (111, 207, 138, 255)
LOSE = (224, 103, 95, 255)
BACK = (14, 15, 18, 226)
EDGE_ALPHA = 150
FG = (236, 237, 240, 255)
DIM = (128, 133, 142, 255)
IDLE = (92, 96, 104, 255)


@lru_cache(maxsize=16)
def _font(size: int, bold: bool = True):
    names = ("segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf") if bold else \
        ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, max(6, size))
        except OSError:
            continue
    return ImageFont.load_default()


def scale(o: dict) -> float:
    try:
        s = float(o.get("duel_scale", 1.0)) * 100
    except (TypeError, ValueError):
        s = 100.0
    return min(SCALE[1], max(SCALE[0], s)) / 100


def height(o: dict, gh: int) -> int:
    return max(24, int(gh * HEIGHT * scale(o)))


def names(o: dict) -> tuple:
    """The two sides' names: the user's own (overlay.duel_me / duel_them) or ICH / GEGNER, upper case, short."""
    out = []
    for key, default in (("duel_me", SIDES[0]), ("duel_them", SIDES[1])):
        name = " ".join(str(o.get(key, "") or "").split())[:NAME_CHARS]
        out.append((name or _(default)).upper())
    return tuple(out)


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(4))


def _fit(d, text: str, font, room: float) -> str:
    """``text`` cut with "…" until it is at most ``room`` px wide (a long name beside WIN / LOSE)."""
    if d.textlength(text, font=font) <= room:
        return text
    while text and d.textlength(text + "…", font=font) > room:
        text = text[:-1]
    return text.rstrip() + "…"


def size(h: int) -> tuple:
    """The board's size for the row height ``h`` – the same whatever it shows."""
    return int(h * WIDTH), int(h * TALL)


def picture(chase, now: float, h: int, accent=(201, 162, 39, 255), labels=("ICH", "GEGNER"), editing=False):
    """The board for ``chase`` (timers.Chase or None) at ``now``: ``h`` = the height of its names-and-times row,
    the picture is ``size(h)`` (the record row below)."""
    w, ph = size(h)
    r = max(4, h // 5)
    stripe = max(4, h // 9)
    # the board: each side's colour along its outer edge, the dark face between them, cut to the rounded shape
    pic = Image.new("RGBA", (w, ph), BACK)
    d = ImageDraw.Draw(pic)
    d.rectangle((0, 0, stripe - 1, ph - 1), fill=SIDE_COLOURS[0])
    d.rectangle((w - stripe, 0, w - 1, ph - 1), fill=SIDE_COLOURS[1])
    shape = Image.new("L", (w, ph), 0)
    ImageDraw.Draw(shape).rounded_rectangle((0, 0, w - 1, ph - 1), radius=r, fill=255)
    pic.putalpha(Image.composite(pic.getchannel("A"), shape, shape))
    d.rounded_rectangle((0, 0, w - 1, ph - 1), radius=r, outline=accent[:3] + (EDGE_ALPHA,), width=max(1, h // 40))
    vals = [chase.now(s, now) if chase is not None else None for s in (0, 1)]
    turn = chase.side if chase is not None else 0
    running = chase is not None and chase.running()
    score = tuple(chase.score) if chase is not None else (0, 0)
    result = getattr(chase, "result", None)
    pad = int(h * 0.30)
    label_f, time_f, rec_f = _font(int(h * 0.17)), _font(int(h * 0.42)), _font(int(h * 0.15))
    mid_w = int(h * 1.15)
    for s in (0, 1):
        left = s == 0
        x = pad if left else w - pad
        anchor_l, anchor_t = ("ls", "ls") if left else ("rs", "rs")
        mine, other = vals[s], vals[1 - s]
        side = SIDE_COLOURS[s]
        if result in (0, 1):                             # a pair was decided: the winner's time green, the other red
            colour = WIN if result == s else LOSE
        elif s == turn:
            tone = timers.chase_tone(mine, other) if running else ""
            colour = {"good": WIN, "warn": (232, 170, 64, 255), "bad": LOSE}.get(tone, FG)
        else:
            colour = IDLE
        name = labels[s][:NAME_CHARS]
        word = (_("WIN") if result == s else _("LOSE")) if result in (0, 1) else ""
        room = w / 2 - mid_w / 2 - pad - int(h * 0.08)   # up to the score's box
        if word:                                         # WIN / LOSE beside the name, towards the middle
            room -= d.textlength("  " + word, font=label_f)
        name = _fit(d, name, label_f, room)
        d.text((x, int(h * 0.36)), name, font=label_f, fill=side if s == turn or result is not None else
               _mix(side, BACK, 0.45), anchor=anchor_l)
        if word:
            nx = x + d.textlength(name + "  ", font=label_f) if left else x - d.textlength(name + "  ", font=label_f)
            d.text((nx, int(h * 0.36)), word, font=label_f, fill=colour, anchor=anchor_l)
        figure = timers.chase_clock(mine) if mine is not None else "–:––.–"
        d.text((x, int(h * 0.80)), figure, font=time_f, fill=colour, anchor=anchor_t)
        if s == turn:                                    # a glowing line under the side whose turn it is
            tw = d.textlength("0:00.0", font=time_f)
            y = int(h * 0.88)
            x0, x1 = (x, x + tw) if left else (x - tw, x)
            d.rounded_rectangle((x0, y, x1, y + max(2, h // 28)), radius=max(1, h // 56),
                                fill=_mix(side, (0, 0, 0, 0), 0.15 if running else 0.5))
        _record(d, x, int(h * 1.10), left, score[s], score[1 - s], rec_f, chase is not None and any(score))
    cx = w // 2
    d.text((cx, int(h * 0.30)), _("SCORE"), font=_font(int(h * 0.13)), fill=DIM, anchor="ms")
    bx0, bx1 = cx - mid_w // 2, cx + mid_w // 2
    by0, by1 = int(h * 0.40), int(h * 0.80)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=max(3, (by1 - by0) // 4), fill=(34, 36, 42, 245),
                        outline=accent[:3] + (200,), width=max(1, h // 40))
    sf = _font(int(h * 0.26))
    cy = (by0 + by1) // 2
    d.text((cx, cy), "–", font=sf, fill=FG, anchor="mm")
    gap = int(h * 0.12)
    d.text((cx - gap, cy), str(min(99, score[0])), font=sf, fill=SIDE_COLOURS[0], anchor="rm")
    d.text((cx + gap, cy), str(min(99, score[1])), font=sf, fill=SIDE_COLOURS[1], anchor="lm")
    if editing:
        from .overlay_render import add_border
        pic = add_border(pic, _("1v1"))
    return pic


def _record(d, x: int, y: int, left: bool, won: int, lost: int, font, lit: bool) -> None:
    """One side's record "W 3  L 1" on the baseline ``y``, flush with its time (from ``x`` to the middle): the
    letters dim, the wins green, the losses red – all dim while no pair was decided."""
    parts = [(_("W") + " ", DIM), (str(min(99, won)), WIN if lit else IDLE), ("   " + _("L") + " ", DIM),
             (str(min(99, lost)), LOSE if lit else IDLE)]
    if not left:                                         # right side: flush with the right end of its time
        x -= sum(d.textlength(t, font=font) for t, _c in parts)
    for text, colour in parts:
        d.text((x, y), text, font=font, fill=colour, anchor="ls")
        x += d.textlength(text, font=font)


def sample():
    """Made-up board (preview, "Overlay testen"): the user lasted 52.4 s, the opponent 48.3 s – the user won the
    pair (WIN / LOSE), 3 – 1."""
    c = timers.Chase()
    c.side, c.times, c.score, c.result = 1, [52.4, 48.3], [3, 1], 0
    return c, 0.0


def xy(spot: str, game, size, own=None) -> tuple:
    """Top-left corner of the board: "top" = centred at the top of the game picture (below DBD's Endgame bar),
    "custom" = ``own`` (share of the window where its centre is). Never outside the game window."""
    gx, gy, gw, gh = game
    w, h = size
    if spot == "custom":
        fx, fy = own or (0.5, TOP)
        x, y = gx + fx * gw - w / 2, gy + fy * gh - h / 2
    else:
        x, y = gx + (gw - w) / 2, gy + gh * TOP
    x = min(max(x, gx), gx + max(0, gw - w))
    y = min(max(y, gy), gy + max(0, gh - h))
    return int(x), int(y)
