"""FSC-0135: the pictures of the chapters about the overview, 1v1, the timers, the calculator, the server, the settings and the
log (tour.CHAPTERS). Each is drawn with ``Ink`` (qt_tour, which puts them into its ``SCENES``) in units of 340 × 136, ``t`` = how
far it is, from 0 to 1 (the last picture stays); without words, numbers and keys excepted."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QPen, QPolygonF


def ease(t: float, start: float, end: float) -> float:
    """0 … 1 while ``t`` goes from ``start`` to ``end``, slow at both ends."""
    x = min(1.0, max(0.0, (t - start) / (end - start)))
    return x * x * (3 - 2 * x)


def _dot(k, x, y, colour, r=3.5, alpha=1.0):
    k.p.setPen(Qt.NoPen)
    k.p.setBrush(k.colour(colour, alpha))
    k.p.drawEllipse(QPointF(x, y), r, r)


def _tick(k, x, y, colour="ok", size=6, line=2.2):
    k.p.setPen(QPen(k.colour(colour), line, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    k.p.setBrush(Qt.NoBrush)
    k.p.drawPolyline(QPolygonF([QPointF(x - size, y), QPointF(x - size * .25, y + size * .7), QPointF(x + size, y - size * .7)]))


def _lock(k, x, y, colour="handle"):
    """A small lock around (x, y)."""
    k.p.setPen(QPen(k.colour(colour), 1.6))
    k.p.setBrush(Qt.NoBrush)
    k.p.drawArc(QRectF(x - 3.4, y - 7, 6.8, 9), 0, 180 * 16)
    k.box(x - 5, y - 2.4, 10, 7.4, None, colour, 1.6, 1.6)


def _perk(k, x, y, r, filled: float = 0.0, edge="handle", colour="soft"):
    """A perk's place around (x, y): dashed while it is empty."""
    shape = QPolygonF([QPointF(x, y - r), QPointF(x + r, y), QPointF(x, y + r), QPointF(x - r, y)])
    k.p.setBrush(Qt.NoBrush)
    k.p.setPen(QPen(k.colour(edge), 1.3, Qt.SolidLine if filled > .5 else Qt.DashLine))
    k.p.drawPolygon(shape)
    if filled:
        k.p.setPen(Qt.NoPen)
        k.p.setBrush(k.colour(colour, filled))
        k.p.drawPolygon(shape)


def _clock(seconds: float) -> str:
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


# ------------------------------------------------------------------ overview, 1v1, timers
def _state(k, t):
    """Three columns, one after the other says that all is well."""
    for i, (sign, widths) in enumerate((("search", (54, 40)), ("video", (46, 58)), ("globe", (60, 36)))):
        x, on = 20 + i * 104, ease(t, .1 + i * .22, .24 + i * .22)
        k.box(x, 18, 92, 100, "card", "edge", 7)
        k.glyph(sign, x + 12, 28, 18, "dim")
        _dot(k, x + 76, 37, "handle", 4, 1 - on)
        if on:
            with k.layer(on, grow=1 + .5 * ease(t, .1 + i * .22, .18 + i * .22) * (1 - on), at=(x + 76, 37)):
                _dot(k, x + 76, 37, "ok", 4.5)
        k.lines(x + 12, 62, (68,), colour="hair", thick=1.2)
        k.lines(x + 12, 78, [w * (.35 + .65 * on) for w in widths], 16, "dim", 3.6)


def _race(k, t):
    """Two times, one after the other; the longer one gets the point."""
    own, other = ease(t, .08, .46), ease(t, .52, .78)
    point = ease(t, .82, .9)
    for i, (run, far, seconds, colour) in enumerate(((own, 1.0, 48, "info"), (other, .62, 30, "accent"))):
        y = 16 + i * 56
        k.box(20, y, 300, 48, "card", "edge", 7)
        k.box(28, y + 8, 32, 32, "field", "edge", 5)
        k.number(28, y + 8, 32, 32, 1 if i == 0 and point > .5 else 0, 18, colour)
        k.lines(74, y + 33, (160,), colour="hair", thick=6)
        if run:
            k.lines(74, y + 33, (160 * far * run,), colour=colour, thick=6)
        k.lines(74, y + 15, (44 - 8 * i,), colour="dim", thick=3.6)
        k.number(244, y + 8, 70, 32, _clock(seconds * run), 19, "ok" if i == 0 and point else "head" if run else "dim")
    if 0 < point < 1:
        with k.layer(1 - point, grow=1 + point, at=(44, 40)):
            k.box(28, 24, 32, 32, None, "ok", 5, 2)


def _press(k, t):
    """A key is pressed, a clock starts in the game."""
    down = ease(t, .2, .27) * (1 - ease(t, .36, .44))
    k.keys(82, 46, k.pressed or ("F6",), down, 110)
    k.screen(166, 12, 154, 112)
    started = ease(t, .3, .42)
    left = 1 - .7 * ease(t, .36, 1.0)
    with k.layer(.35 + .65 * started):
        k.box(176, 22, 82, 34, "card", "accent" if started else "edge", 5, 1.6)
        k.number(180, 22, 74, 26, _clock(20 * left + .5), 16, "head" if started else "dim")
        k.lines(184, 50, (66,), colour="hair", thick=3)
        k.lines(184, 50, (66 * left,), colour="accent" if started else "handle", thick=3)
    if 0 < started < 1:                                       # from the key to the game
        k.lines(132 + 24 * started, 66, (8,), colour="accent", thick=3)


def _countdowns(k, t):
    """The list of a clock opens, another thing to count is taken."""
    taken = ease(t, .56, .64)
    for i, sign in enumerate(("people", "timer", "bell")):
        y = 12 + i * 39
        k.box(20, y, 300, 34, "card", "accent" if i == 1 and t > .28 else "edge", 6, 1.5)
        k.glyph("star" if i == 1 and taken > .5 else sign, 31, y + 8, 18, "dim")
        k.lines(62, y + 17, ((62, 48 + 34 * taken, 54)[i],), colour="head" if i == 1 else "dim", thick=4)
        k.number(246, y, 66, 34, ("0:10", "1:00" if taken > .5 else "0:20", "0:40")[i], 17, "head" if i == 1 and taken else "dim")
    menu = ease(t, .3, .4) * (1 - ease(t, .62, .72))
    if menu:
        with k.layer(menu, dy=-5 * (1 - menu)):
            k.box(56, 80, 116, 50, "field", "line", 5, 1.4)
            k.box(60, 102, 108, 22, "hover", None, 4)
            k.lines(68, 92, (48,), colour="dim", thick=3.4)
            k.lines(68, 113, (82,), colour="head", thick=3.4)
    there, on = ease(t, .06, .26), ease(t, .42, .54)
    k.pointer(180 - 62 * there + 6 * on, 124 - 54 * there + 44 * on, ease(t, .27, .4) if t < .45 else ease(t, .55, .7))


def _by_itself(k, t):
    """Somebody is taken off the hook: the clock starts without a key."""
    k.screen(20, 12, 192, 112)
    off = ease(t, .26, .42)
    k.p.setPen(QPen(k.colour("dim"), 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    k.p.setBrush(Qt.NoBrush)
    k.p.drawPolyline(QPolygonF([QPointF(70, 102), QPointF(70, 32), QPointF(98, 32), QPointF(98, 42)]))
    x, y = 98 + 26 * off, 52 + 24 * off
    _dot(k, x, y, "accent" if off < .5 else "ok", 6)
    k.lines(x, y + 11, (.1,), colour="accent" if off < .5 else "ok", thick=9)
    k.lines(x, y + 21, (.1,), colour="accent" if off < .5 else "ok", thick=7)
    started = ease(t, .46, .58)
    left = 1 - .6 * ease(t, .52, 1.0)
    k.box(228, 26, 92, 84, "card", "accent" if started else "edge", 7, 1.6)
    k.glyph("timer", 263, 35, 22, "accent" if started else "handle")
    with k.layer(.4 + .6 * started):
        k.number(232, 60, 84, 24, _clock(10 * left + .5), 18, "head" if started else "dim")
        k.lines(242, 96, (64,), colour="hair", thick=4)
        k.lines(242, 96, (64 * left,), colour="accent" if started else "handle", thick=4)


# ------------------------------------------------------------------ calculator
def _build(k, t):
    """A place is clicked, then a perk below: it lies in the place."""
    k.box(20, 10, 300, 50, "card", "edge", 7)
    put = ease(t, .58, .76)
    for i in range(4):
        picked = i == 1 and t > .22
        _perk(k, 62 + i * 72, 35, 18, 1.0 if i == 0 else put if i == 1 and put > .98 else 0.0, "accent" if picked else "handle")
    for i in range(3):
        x = 20 + i * 102
        k.box(x, 72, 96, 54, "card", "accent" if i == 1 and t > .5 else "edge", 6, 1.5)
        _perk(k, x + 22, 99, 13, 1.0)
        k.lines(x + 44, 91, (40 - i * 5,), colour="dim", thick=3.2)
        k.lines(x + 44, 107, (40,), colour="hair", thick=4)
        k.lines(x + 44, 107, (40 - i * 11,), colour="ok", thick=4)
    if 0 < put <= .98:                                        # on its way up
        _perk(k, 144 - 10 * put, 99 - 64 * put, 13 + 5 * put, 1.0, "accent")
    there, on = ease(t, .04, .18), ease(t, .3, .48)
    k.pointer(200 - 62 * there + 26 * on, 64 - 24 * there + 64 * on, ease(t, .19, .32) if t < .36 else ease(t, .5, .66))


def _groups(k, t):
    """Four around one Generator; a click on the letter of one, and two and two repair apart."""
    apart = ease(t, .42, .66)
    for i in range(2):                                        # the Generators, the second one comes in
        cx = 170 + (60 if i else -60) * apart
        with k.layer(apart if i else 1.0):
            k.box(cx - 17, 54, 34, 30, "card", "line", 4, 1.6)
            k.glyph("spark", cx - 9, 60, 18, "warn" if i else "info")
    for i in range(4):
        side, up = (-1 if i % 2 == 0 else 1), (-1 if i < 2 else 1)
        x, y, b = 170 + side * (44 + 16 * apart), 69 + up * 36, side > 0 and apart > .5
        k.box(x - 11, y - 11, 22, 22, "field", ("warn" if b else "info") if apart > .1 else "dim", 6, 1.6)
        k.number(x - 11, y - 11, 22, 22, "B" if b else "A", 13, ("warn" if b else "info") if apart > .1 else "dim")
    there = ease(t, .08, .28)
    k.pointer(290 - 74 * there + 70 * apart, 72 - 38 * there, ease(t, .29, .46))


def _sum(k, t):
    """The large number goes down as one part after the other counts."""
    parts = [ease(t, .12 + i * .2, .28 + i * .2) for i in range(3)]
    saves = (34, 22, 15)
    now = 312 - sum(s * p for s, p in zip(saves, parts))
    k.box(20, 22, 120, 92, "card", "edge", 7)
    k.number(24, 30, 112, 54, _clock(now), 36)
    k.lines(44, 98, (72,), colour="hair", thick=5)
    k.lines(44, 98, (72 * now / 312,), colour="ok", thick=5)
    x = 312.0
    for i, (s, p) in enumerate(zip(saves, parts)):
        y = 28 + i * 31
        with k.layer(.3 + .7 * p):
            _perk(k, 170, y + 10, 10, 1.0)
            k.lines(192, y + 10, (118,), colour="hair", thick=7)
            k.lines(192 + 118 - s * 2.2 * p - (312 - x) * .5, y + 10, (s * 2.2 * p,), colour="ok", thick=7)
        x -= s * p


def _store(k, t):
    """A build is put away, later it is taken out again."""
    away, back = ease(t, .2, .42), ease(t, .66, .88)
    k.box(200, 14, 120, 108, "card", "edge", 7)
    for i in range(3):
        y = 24 + i * 32
        seen = 1.0 if i else ease(t, .38, .48)
        with k.layer(seen):
            k.box(208, y, 104, 26, "field", "accent" if i == 0 and t > .5 else "edge", 5, 1.3)
            for j in range(4):
                _perk(k, 222 + j * 20, y + 13, 7, 1.0 if i == 0 or j < 3 else 0.0)
    k.box(20, 34, 150, 68, "card", "edge", 7)
    for j in range(4):
        with k.layer(1 - away + back):
            _perk(k, 44 + j * 34, 68, 13, 1.0, "accent")
        if away < 1 or back:
            continue
        _perk(k, 44 + j * 34, 68, 13, 0.0)
    for go, rev in ((away, False), (back, True)):
        if 0 < go < 1:
            way = 1 - go if rev else go
            for j in range(4):
                _perk(k, 44 + j * 34 + (178 - j * 14) * way, 68 - 31 * way, 13 - 6 * way, 1.0, "accent")


# ------------------------------------------------------------------ server
PINGS = (18, 24, 31, 96, 142, 218)


def _regions(k, t):
    """The pings come in, the two nearest regions are ticked."""
    for i, ping in enumerate(PINGS):
        x, y = 20 + i % 3 * 102, 14 + i // 3 * 57
        known, on = ease(t, .05 + i * .05, .15 + i * .05), ease(t, *((.52, .6) if i == 0 else (.78, .86))) if i < 2 else 0.0
        k.box(x, y, 96, 50, "card", "edge", 6)
        if on:
            with k.layer(on):
                k.box(x, y, 96, 50, "card", "ok", 6, 2)
                _tick(k, x + 80, y + 15)
        k.lines(x + 12, y + 14, (38 - i % 3 * 6,), colour="dim", thick=3.2)
        with k.layer(known):
            k.number(x + 8, y + 22, 42, 24, ping, 16, "ok" if ping < 60 else "warn" if ping < 120 else "err")
    there, on = ease(t, .3, .48), ease(t, .64, .76)
    k.pointer(150 - 62 * there + 102 * on, 128 - 76 * there, ease(t, .5, .64) if t < .66 else ease(t, .77, .92))


def _apply(k, t):
    """The choice is applied: the other regions are locked."""
    done = ease(t, .36, .44)
    for i in range(6):
        x, y = 20 + i * 51, 16
        shut = ease(t, .46 + i * .05, .58 + i * .05) if i > 1 else 0.0
        with k.layer(1 - .45 * shut):
            k.box(x, y, 45, 52, "card", "ok" if i < 2 else "edge", 6, 2 if i < 2 else 1.2)
            k.lines(x + 9, y + 14, (26,), colour="dim", thick=3)
        if i < 2:
            _tick(k, x + 22, y + 35)
        with k.layer(shut, grow=1.4 - .4 * shut, at=(x + 22, y + 35)):
            _lock(k, x + 22, y + 36)
    k.box(104, 86, 132, 34, "accent", None, 7)
    k.lines(130, 103, (62 + 18 * (1 - done),), colour="on_accent", thick=4)
    with k.layer(done):
        _tick(k, 214, 103, "on_accent")
    there = ease(t, .06, .26)
    k.pointer(262 - 62 * there, 132 - 26 * there, ease(t, .28, .44))


def _free(k, t):
    """All locks are taken off again."""
    for i in range(6):
        x, y = 26 + i % 3 * 98, 14 + i // 3 * 57
        opened = ease(t, .3 + i * .07, .42 + i * .07) if i > 1 else 1.0
        k.box(x, y, 92, 50, "card", "edge", 6)
        with k.layer(opened):
            k.box(x, y, 92, 50, "card", "ok", 6, 1.8)
            _tick(k, x + 74, y + 25)
        with k.layer(1 - opened, dy=-10 * opened):
            _lock(k, x + 74, y + 26)
        k.lines(x + 12, y + 20, (40,), colour="dim", thick=3.2)
        k.lines(x + 12, y + 33, (24,), colour="edge", thick=3.2)


# ------------------------------------------------------------------ settings, log
def _areas(k, t):
    """Another area is picked in the list; beside its name stands how it is set."""
    step = ease(t, .3, .42) + ease(t, .66, .78)
    k.box(20, 12, 126, 112, "card", "edge", 7)
    k.box(25, 19 + 34 * step, 116, 30, "hover", None, 5)
    k.box(25, 25 + 34 * step, 2.8, 18, "accent", None, 1.4)
    for i, (sign, w) in enumerate((("sliders", 44), ("bell", 52), ("keyboard", 38))):
        on = abs(step - i) < .5
        k.glyph(sign, 35, 25 + i * 34, 18, "accent" if on else "dim")
        k.lines(62, 34 + i * 34, (w,), colour="head" if on else "dim")
        k.lines(124, 34 + i * 34, (8,), colour="soft", thick=3.4)
    k.box(160, 12, 160, 112, "card", "edge", 7)
    page, turn = int(step + .5), abs(step - int(step + .5)) * 2
    with k.layer(1 - turn, dy=6 * turn):
        for i in range(4):
            k.lines(174, 30 + i * 26, ((64, 48, 72, 40)[(i + page) % 4],), colour="dim", thick=3.6)
            if (i + page) % 3:
                k.switch(280, 23 + i * 26, float((i + page) % 2), 26)
            else:
                k.box(266, 22 + i * 26, 40, 16, "btn", "edge", 4)


def _backup(k, t):
    """Rounds, settings and pictures go into one file."""
    shut = ease(t, .62, .74)
    for i, sign in enumerate(("list", "sliders", "tiles")):
        go = ease(t, .1 + i * .13, .34 + i * .13)
        with k.layer(.3 * go):                                # what it is made of stays where it is
            k.box(36, 16 + i * 38, 30, 30, "card", "edge", 6)
            k.glyph(sign, 42, 22 + i * 38, 18, "dim")
        if go < 1:
            x, y = 36 + (190 * go), 16 + i * 38 + (52 - i * 38) * go
            with k.layer(1 - .7 * go, grow=1 - .4 * go, at=(x + 15, y + 15)):
                k.box(x, y, 30, 30, "card", "edge", 6)
                k.glyph(sign, x + 6, y + 6, 18, "dim")
    k.box(206, 34, 92, 74, "card", "accent" if shut else "line", 7, 1.8)
    k.box(200, 24 - 10 * (1 - shut) * ease(t, .04, .12), 104, 18, "btn", "accent" if shut else "line", 5, 1.8)
    k.lines(240, 62, (24,), colour="dim", thick=4)
    with k.layer(shut):
        _tick(k, 252, 86, "ok", 9, 3)


def _entries(k, t):
    """Line after line comes in, each with its time and the colour of its kind."""
    k.box(20, 10, 300, 116, "card", "edge", 7)
    for i, (colour, w) in enumerate((("info", 150), ("ok", 118), ("dim", 176), ("warn", 96), ("ok", 140))):
        come = ease(t, .06 + i * .16, .2 + i * .16)
        with k.layer(come, dy=8 * (1 - come)):
            y = 26 + i * 21
            k.lines(34, y, (28,), colour="edge", thick=3.4)
            _dot(k, 78, y, colour, 3.4)
            k.lines(92, y, (w * come,), colour="head" if i == 4 else "dim", thick=3.4)


def _sieve(k, t):
    """A click on one kind: only its lines are left."""
    only = ease(t, .36, .52)
    for i, w in enumerate((52, 64, 58)):
        on = (1 - only if i == 0 else only if i == 2 else 0)
        x = (20, 80, 152)[i]
        k.box(x, 12, w, 22, "btn", "edge", 6)
        with k.layer(on):
            k.box(x, 12, w, 22, "accent", None, 6)
        k.lines(x + 12, 23, (w - 24,), colour="on_accent" if on > .5 else "dim", thick=3.4)
    k.box(20, 44, 300, 82, "card", "edge", 7)
    at = 0
    for i, (colour, w) in enumerate((("info", 150), ("err", 118), ("ok", 176), ("err", 96))):
        stays = colour == "err"
        y = 56 + i * 19
        with k.layer(1 if stays else 1 - only):
            _dot(k, 36, y + ((56 + at * 19) - y) * only * stays, colour, 3.4)
            k.lines(50, y + ((56 + at * 19) - y) * only * stays, (w,), colour="dim", thick=3.4)
        at += stays
    there = ease(t, .08, .3)
    k.pointer(250 - 62 * there, 96 - 70 * there, ease(t, .32, .48))


def _report(k, t):
    """What the log knows is copied and lands in a message."""
    go = ease(t, .36, .64)
    k.box(20, 16, 116, 104, "card", "edge", 7)
    k.lines(34, 34, (72, 54, 80, 46, 66), 14, "dim", 3.4)
    k.box(34, 98, 88, 14, "accent", None, 5)
    k.box(204, 16, 116, 104, "card", "accent" if go == 1 else "edge", 7, 1.5)
    k.lines(218, 34, (50, 70), 12, "edge", 3.4)
    x, y = 46 + 168 * go, 54 + 2 * go
    if go:
        with k.layer(min(1.0, go * 4)):
            k.box(x, y, 88, 38, "field", "accent", 5, 1.5)
            k.lines(x + 10, y + 12, (58, 44), 13, "dim", 3.2)
    with k.layer(ease(t, .74, .84)):
        _tick(k, 262, 108, "ok", 7, 2.6)
    there = ease(t, .06, .24)
    k.pointer(150 - 50 * there, 130 - 24 * there, ease(t, .26, .42))


SCENES = {"state": (3.4, _state), "race": (4.4, _race), "press": (3.6, _press), "countdowns": (4.2, _countdowns),
          "by_itself": (3.8, _by_itself), "build": (4.0, _build), "groups": (3.8, _groups), "sum": (3.8, _sum), "store": (4.4, _store),
          "regions": (4.4, _regions), "apply": (4.0, _apply), "free": (3.6, _free), "areas": (4.4, _areas), "backup": (4.0, _backup),
          "entries": (3.8, _entries), "sieve": (3.6, _sieve), "report": (4.0, _report)}
