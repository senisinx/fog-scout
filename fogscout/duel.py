"""The overlay element "1v1" (1.57.125, user: "1v1 soll eigenes Element werden", "oben angezeigt wie früher diese
Punktestände bei Fussball"): a scoreboard of the 1v1 chase clock (timers.Chase) – each side's name and time, the
score of the finished pairs in the middle, the side whose turn it is lit.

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
TOP = 0.055                             # spot "top": its top edge below the game's top, share of the game height
SPOTS = [("top", N_("Oben in der Mitte")), ("custom", N_("Eigene Position (mit der Maus verschieben)"))]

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


def picture(chase, now: float, h: int, accent=(201, 162, 39, 255), labels=("ICH", "GEGNER"), editing=False):
    """The board ``h`` px high for ``chase`` (timers.Chase or None) at ``now``."""
    w = int(h * WIDTH)
    pic = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pic)
    r = max(4, h // 5)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=BACK,
                        outline=accent[:3] + (EDGE_ALPHA,), width=max(1, h // 40))
    vals = [chase.now(s, now) if chase is not None else None for s in (0, 1)]
    turn = chase.side if chase is not None else 0
    running = chase is not None and chase.running()
    score = tuple(chase.score) if chase is not None else (0, 0)
    pad = int(h * 0.30)
    label_f, time_f = _font(int(h * 0.17)), _font(int(h * 0.42))
    mid_w = int(h * 1.15)
    for s in (0, 1):
        left = s == 0
        x = pad if left else w - pad
        anchor_l, anchor_t = ("ls", "ls") if left else ("rs", "rs")
        mine, other = vals[s], vals[1 - s]
        if s == turn:
            tone = timers.chase_tone(mine, other) if running else ""
            colour = {"good": (111, 207, 138, 255), "warn": (232, 170, 64, 255),
                      "bad": (224, 103, 95, 255)}.get(tone, accent)
        else:
            colour = IDLE
        name = labels[s][:NAME_CHARS]
        d.text((x, int(h * 0.36)), name, font=label_f, fill=FG if s == turn else DIM, anchor=anchor_l)
        figure = timers.chase_clock(mine) if mine is not None else "–:––.–"
        d.text((x, int(h * 0.80)), figure, font=time_f, fill=colour, anchor=anchor_t)
        if s == turn:                                    # a glowing line under the side whose turn it is
            tw = d.textlength("0:00.0", font=time_f)
            y = int(h * 0.88)
            x0, x1 = (x, x + tw) if left else (x - tw, x)
            d.rounded_rectangle((x0, y, x1, y + max(2, h // 28)), radius=max(1, h // 56),
                                fill=_mix(colour, (0, 0, 0, 0), 0.25 if running else 0.55))
    cx = w // 2
    d.text((cx, int(h * 0.30)), _("SCORE"), font=_font(int(h * 0.13)), fill=DIM, anchor="ms")
    bx0, bx1 = cx - mid_w // 2, cx + mid_w // 2
    by0, by1 = int(h * 0.40), int(h * 0.80)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=max(3, (by1 - by0) // 4), fill=accent[:3] + (235,))
    text = f"{min(99, score[0])} – {min(99, score[1])}"
    d.text((cx, (by0 + by1) // 2), text, font=_font(int(h * 0.26)), fill=(18, 18, 20, 255), anchor="mm")
    if editing:
        from .overlay_render import add_border
        pic = add_border(pic, _("1v1"))
    return pic


def sample():
    """Made-up board (preview, "Overlay testen"): the opponent lasted 48.3 s, the user runs at 41.0 s, 2 – 1."""
    c = timers.Chase()
    c.side, c.times, c.score = 0, [None, 48.3], [2, 1]
    c.started = 0.0
    return c, 41.0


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
