"""FSC-0094: the introduction over the window – the page goes dark but for what is explained, a card beside it says what it
is: a small moving picture, a title, a sentence or two, back, on and skip. Built like the command palette (a child of the
window's content, tour.py holds the stations and says where the card stands); nothing below can be clicked meanwhile and
no setting changes.

Only the picture's own opaque area moves, and for a moment the cut-out on the way to the next station (never with "Weniger
Bewegung"). A picture plays ``RUNS`` times and stays on its last frame; without the window in front of the user no timer
runs. ``SCENES`` are the pictures – drawn with ``Ink`` in the theme's colours, without words (they would need seven
languages), keys and numbers excepted.

``ChapterCard`` asks in the corner of a page opened for the first time whether to show its chapter. ``EditorTour`` and
``EditorCard`` are the same two over the big clip editor, a window of its own (qt_editor). ``HelpPanel`` is what
"Hilfe" at the foot of the navigation opens: the introduction and the chapters again, and the ways to more."""
from __future__ import annotations

import contextlib
import logging
import time

import shiboken6
from PySide6.QtCore import QEasingCurve, QEvent, QPoint, QPointF, QRect, QRectF, QTimer, QVariantAnimation, Qt
from PySide6.QtGui import (QAccessible, QAccessibleAnnouncementEvent, QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen,
                           QPolygonF, QShortcut)
from PySide6.QtWidgets import (QApplication, QFrame, QGraphicsDropShadowEffect, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
                               QTabWidget, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme, tour
from .i18n import N_, _
from .qt_common import _label
from .qt_layouts import FlowRow
from .qt_palette import DIM
from .qt_tourpics import SCENES as PAGE_SCENES, ease

log = logging.getLogger("fogscout")
PIC_W, PIC_H = 340, 136            # the units a scene is drawn in; its area keeps this shape
PIC_BESIDE = 210                   # px at 100 %: the picture left of the words (a docked card)
FRAME_MS, RUNS, REST_S = 33, 2, 1.1        # a picture: time between frames, how often it plays, the rest after each run
GLIDE_MS = 220                     # the way of cut-out and card to the next station
MISS_MS = 1200                     # a page may still be filling: only then a missing target goes into the log
EDGE = (20, 18, 20, 14)            # px at 100 %: the card's margins
SCROLL_ROOM = 28                   # px at 100 %: above and below a target scrolled to


# ================================================================== the pictures (those of FSC-0135: qt_tourpics)
class Ink:
    """What the pictures are put together from: a painter in units of ``PIC_W`` × ``PIC_H`` and the theme's colours by
    name (qt_theme.colours, qt_theme.fine). ``pressed``: the keys a picture is about (Station.keys)."""
    # the callout maps of ``plan``: rooms (left, top, right, bottom), the ways between them, the place marked
    PLANS = ((((.16, .16, .5, .42), (.6, .3, .84, .56), (.2, .62, .62, .84)), ((.5, .3, .6, .4), (.4, .42, .4, .62)), (.72, .74)),
             (((.14, .5, .44, .84), (.56, .16, .86, .46)), ((.44, .66, .7, .66), (.7, .66, .7, .46)), (.28, .28)),
             (((.16, .16, .84, .34), (.16, .5, .4, .84), (.6, .56, .84, .84)), ((.28, .34, .28, .5), (.72, .34, .72, .56)), (.5, .68)),
             (((.32, .3, .68, .66),), ((.14, .48, .32, .48), (.68, .48, .86, .48), (.5, .66, .5, .86)), (.78, .22)))

    def __init__(self, p, dark: bool, ratio: float = 1.0, pressed=()):
        c = qt_theme.colours(dark)
        self.pressed = tuple(pressed)
        self.p, self.c, self.ratio, self.font = p, dict(c, **qt_theme.fine(c)), ratio, QFont(p.font())
        self.c["soft"] = qt_theme.blend(c["accent"], c["field"], .45)       # the accent, further back

    def colour(self, name, alpha: float = 1.0) -> QColor:
        q = QColor(self.c.get(name, name))
        q.setAlphaF(alpha)
        return q

    @contextlib.contextmanager
    def layer(self, alpha: float = 1.0, dx: float = 0, dy: float = 0, grow: float = 1.0, at=(0, 0)):
        """Everything drawn inside: see-through, moved, grown around ``at``."""
        self.p.save()
        self.p.setOpacity(self.p.opacity() * max(0.0, min(1.0, alpha)))
        self.p.translate(at[0] + dx, at[1] + dy)
        self.p.scale(grow, grow)
        self.p.translate(-at[0], -at[1])
        yield
        self.p.restore()

    def box(self, x, y, w, h, fill="card", edge="edge", r=6, line=1.2):
        self.p.setPen(QPen(self.colour(edge), line) if edge else Qt.NoPen)
        self.p.setBrush(self.colour(fill) if fill else Qt.NoBrush)
        self.p.drawRoundedRect(QRectF(x, y, w, h), r, r)

    def lines(self, x, y, widths, gap=9, colour="edge", thick=4):
        """Words, as strokes."""
        self.p.setPen(QPen(self.colour(colour), thick, Qt.SolidLine, Qt.RoundCap))
        for i, w in enumerate(widths):
            if w > 0:
                self.p.drawLine(QPointF(x, y + i * gap), QPointF(x + w, y + i * gap))

    def bars(self, x, base, heights, w=9, gap=5, colour="dim", last=None):
        """Bars on a line; ``last``: the colour of the newest one."""
        self.p.setPen(Qt.NoPen)
        for i, h in enumerate(heights):
            if h > 0:
                self.p.setBrush(self.colour(last if last and i == len(heights) - 1 else colour))
                self.p.drawRoundedRect(QRectF(x + i * (w + gap), base - h, w, h), min(3, w / 2), min(3, w / 2))

    def switch(self, x, y, on: float, w=26):
        """A switch, ``on`` from 0 (hollow) to 1 (filled with the accent), as the program's own."""
        h = w * .54
        self.p.setPen(QPen(QColor(qt_theme.blend(self.c["switch"], self.c["handle"], on)), 1))
        self.p.setBrush(QColor(qt_theme.blend(self.c["switch"], self.c["btn"], on)))
        self.p.drawRoundedRect(QRectF(x + .5, y + .5, w - 1, h - 1), (h - 1) / 2, (h - 1) / 2)
        self.p.setPen(Qt.NoPen)
        self.p.setBrush(QColor(qt_theme.blend(self.c["knob"], self.c["dim"], on)))
        self.p.drawEllipse(QPointF(x + h / 2 + (w - h) * on, y + h / 2), h / 2 - 2, h / 2 - 2)

    def key(self, x, y, text, down: float = 0.0, w=44, h=38):
        """A key of the keyboard, ``down`` from 0 to 1."""
        self.box(x, y + 4, w, h, "cap_edge", None, 7)
        self.box(x, y + 4 * down, w, h, "btn", "accent" if down > .5 else "cap_edge", 7, 1.6)
        self.number(x, y + 4 * down, w, h, text, 15)

    def keys(self, cx, y, texts, down: float = 0.0, most=150, h=38):
        """The keys of a combination side by side around ``cx``, no wider than ``most``; without a name: one that is blank
        but for a flag."""
        f = QFont(self.font)
        f.setPixelSize(15)
        f.setWeight(QFont.DemiBold)
        words = [max(h + 2, QFontMetricsF(f).horizontalAdvance(t) + 20) for t in texts] or [h + 6]
        whole = sum(words) + 7 * (len(words) - 1)
        with self.layer(grow=min(1.0, most / whole), at=(cx, y + h / 2)):
            x = cx - whole / 2
            for w, text in zip(words, texts or ("",)):
                self.key(x, y, text, down, w, h)
                x += w + 7
            if not texts:
                self.glyph("flag", cx - 9, y + h / 2 - 9 + 4 * down, 18, "head")

    def number(self, x, y, w, h, text, size, colour="head"):
        """A number or the name of a key – the only text of a picture."""
        f = QFont(self.font)
        f.setPixelSize(size)
        f.setWeight(QFont.DemiBold)
        self.p.setFont(f)
        self.p.setPen(self.colour(colour))
        self.p.drawText(QRectF(x, y, w, h), Qt.AlignCenter, str(text))

    def glyph(self, name, x, y, size, colour="dim"):
        ratio = self.ratio * self.p.worldTransform().m11()
        self.p.drawPixmap(QRectF(x, y, size, size), qt_icons.pixmap(name, self.c.get(colour, colour), round(size), ratio),
                          QRectF())

    def pointer(self, x, y, click: float = 0.0):
        """The mouse; ``click`` from 0 to 1: a ring that opens around its tip."""
        if 0 < click < 1:
            self.p.setBrush(Qt.NoBrush)
            self.p.setPen(QPen(self.colour("accent", 1 - click), 2))
            self.p.drawEllipse(QPointF(x, y), 4 + 12 * click, 4 + 12 * click)
        path = QPolygonF([QPointF(x + a, y + b) for a, b in ((0, 0), (0, 17), (4.4, 13), (7.4, 19.4), (10.4, 18), (7.5, 11.8), (13, 11.4))])
        self.p.setPen(QPen(self.colour("field"), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        self.p.setBrush(self.colour("head"))
        self.p.drawPolygon(path)

    def screen(self, x, y, w, h):
        """The game: a dark place with trees and a wall, nothing of the real one."""
        self.box(x, y, w, h, "bg", "line", 7, 1.4)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(x + 1, y + 1, w - 2, h - 2), 6, 6)
        self.p.save()
        self.p.setClipPath(clip, Qt.IntersectClip)
        self.p.setPen(Qt.NoPen)
        self.p.setBrush(self.colour("hair"))
        ground = y + h * .8
        self.p.drawRect(QRectF(x, ground, w, h))
        for place, tall in ((.42, .34), (.55, .5), (.78, .42), (.93, .58)):
            tx = x + w * place
            self.p.drawPolygon(QPolygonF([QPointF(tx - h * .13, ground), QPointF(tx, ground - h * tall),
                                          QPointF(tx + h * .13, ground)]))
        self.p.drawRect(QRectF(x + w * .62, ground - h * .16, w * .11, h * .16))
        self.p.restore()

    def plan(self, x, y, w, h, edge="accent", which=0, line=1.6):
        """A callout map (one of PLANS): a few rooms and paths on a card; ``edge`` None: without the card."""
        if edge:
            self.box(x, y, w, h, "card", edge, 5, 1.6)
        self.p.setPen(QPen(self.colour("dim"), line, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        self.p.setBrush(Qt.NoBrush)
        at = lambda a, b: QPointF(x + w * a, y + h * b)                                # noqa: E731
        rooms, ways, mark = self.PLANS[which % len(self.PLANS)]
        for x0, y0, x1, y1 in rooms:
            self.p.drawRect(QRectF(at(x0, y0), at(x1, y1)))
        for x0, y0, x1, y1 in ways:
            self.p.drawLine(at(x0, y0), at(x1, y1))
        self.p.setPen(Qt.NoPen)
        self.p.setBrush(self.colour("accent"))
        self.p.drawEllipse(at(*mark), 1.6 * line, 1.6 * line)

    def play(self, x, y, size, colour="head"):
        """The sign of a video around (x, y)."""
        self.p.setPen(QPen(self.colour(colour), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        self.p.setBrush(self.colour(colour))
        self.p.drawPolygon(QPolygonF([QPointF(x - size * .32, y - size * .44), QPointF(x + size * .46, y), QPointF(x - size * .32, y + size * .44)]))


def _detect(k: Ink, t: float):
    """The map's name appears, is read, its map comes on the left."""
    k.screen(52, 10, 236, 116)
    name = ease(t, .04, .2)
    with k.layer(name):
        k.lines(178 - 34 * name, 58, (68 * name,), colour="head", thick=6)
        k.lines(178 - 62 * name, 71, (124 * name,), colour="dim", thick=1.6)
        k.lines(178 - 20 * name, 82, (40 * name,), colour="dim", thick=3.4)
    seen_ = ease(t, .26, .38)
    if seen_:                                                 # four corners close in on it, a line runs across
        far = 12 * (1 - seen_)
        x0, y0, x1, y1 = 106 - far, 42 - far, 250 + far, 94 + far
        k.p.setPen(QPen(k.colour("accent", seen_), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        k.p.setBrush(Qt.NoBrush)
        for x, y, sx, sy in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
            k.p.drawPolyline(QPolygonF([QPointF(x, y + 9 * sy), QPointF(x, y), QPointF(x + 9 * sx, y)]))
        run = ease(t, .36, .58)
        if 0 < run < 1:
            k.lines(108 + 140 * run, 46, (0.1,), colour="accent", thick=2)
            k.p.setPen(QPen(k.colour("accent", .8), 1.6))
            k.p.drawLine(QPointF(108 + 140 * run, 45), QPointF(108 + 140 * run, 91))
    card = ease(t, .6, .82)
    if card:
        with k.layer(card, dx=-22 * (1 - card)):
            k.plan(60, 20, 38, 50)
            k.lines(64, 79, (30, 18), 8, "dim", 3)


def _elements(k: Ink, t: float):
    """A switch is turned on, its element appears in the game."""
    on = ease(t, .42, .52)
    k.box(22, 14, 140, 108, "card", "edge", 7)
    for i, (w, state, sign) in enumerate(((46, 1, "tiles"), (58, on, "timer"), (38, 1, "music"))):
        y = 24 + i * 33
        if i:
            k.lines(32, y - 5.5, (120,), colour="hair", thick=1)
        k.glyph(sign, 33, y + 2, 16, "dim" if state > .5 else "handle")
        k.lines(60, y + 10, (w,), colour="dim" if state > .5 else "edge")
        k.switch(126, y + 3, state)
    k.screen(182, 14, 138, 108)
    k.plan(190, 22, 30, 38, "edge")
    k.box(190, 100, 48, 14, "card", "edge", 4)
    k.lines(196, 107, (30,), colour="dim", thick=3)
    new = ease(t, .54, .7)
    if new:
        with k.layer(new, grow=.8 + .2 * new, at=(284, 40)):
            k.box(256, 22, 56, 36, "card", "accent", 5, 1.6)
            k.bars(264, 52, (8, 14, 11, 19, 16), 5, 3.6, "dim", "accent")
    way = ease(t, .1, .36)
    k.pointer(96 + 44 * way, 116 - 48 * way, ease(t, .4, .58))


def _streak(k: Ink, t: float):
    """Round after round, the streak counts up."""
    heights = (26, 38, 33, 50, 58, 70, 88)
    n = len(heights)
    grown = [ease(t, .06 + i * .11, .2 + i * .11) for i in range(n)]
    now = sum(1 for g in grown if g > .5)
    k.lines(142, 114, (166,), colour="edge", thick=1.6)
    k.bars(148, 112, [h * g for h, g in zip(heights[:max(1, now)], grown)], 15, 8, "soft", "accent")
    k.number(26, 22, 92, 62, now, 54)
    for i in range(n):                                        # a point per round below the number
        k.p.setPen(Qt.NoPen)
        k.p.setBrush(k.colour("accent" if i < now else "edge"))
        k.p.drawEllipse(QPointF(36 + i * 12, 98), 3, 3)


def _between(a, b, t: float):
    """The rectangle ``t`` of the way from ``a`` to ``b``."""
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def _maps(k: Ink, t: float):
    """One of the tiles is clicked and opens; a star makes it a favourite, a note is written below."""
    chosen = 4
    tiles = [(20 + i % 3 * 48, 16 + i // 3 * 54, 42, 48) for i in range(6)]
    for i, (x, y, w, h) in enumerate(tiles):
        k.box(x, y, w, h, "card", "accent" if i == chosen and t > .3 else "edge", 5, 1.6 if i == chosen and t > .3 else 1.2)
        k.plan(x + 6, y + 4, w - 12, h - 18, None, i + i // 3, 1.2)
        k.lines(x + 9, y + h - 8, (24 - i % 3 * 4,), colour="dim", thick=2.4)
    opened = ease(t, .32, .54)
    if opened:
        x, y, w, h = _between(tiles[chosen], (182, 12, 138, 112), opened)
        with k.layer(min(1.0, opened * 3)):
            k.box(x, y, w, h, "card", "accent", 7, 1.6)
            k.plan(x + w * .1, y + h * .14, w * .8, h * .62, None, chosen + 1, 1.2 + .6 * opened)
            k.lines(x + w * .08, y + h * .1, (w * .36,), colour="head", thick=1.6 + 2 * opened)
        star = ease(t, .7, .8)
        with k.layer(ease(t, .48, .56)):
            k.glyph("star", 301, 17, 14, "accent" if star else "handle")
        with k.layer(star * (1 - ease(t, .8, .92)), grow=1 + .9 * star, at=(308, 24)):
            k.glyph("star", 301, 17, 14, "accent")
        note = ease(t, .8, .98)
        k.lines(194, 108, (min(1, note * 2) * 96, max(0, note * 2 - 1) * 60), 8, "dim", 3)
    there, on = ease(t, .06, .26), ease(t, .54, .68)
    k.pointer(150 - 54 * there + 213 * on, 126 - 26 * there - 73 * on, ease(t, .28, .42) if t < .5 else ease(t, .69, .84))


def _mark(k: Ink, t: float):
    """The recording runs on; a key sets a flag in it, and the seconds before it come out as a clip."""
    at, start, seconds = .4, 24, 62
    head = lambda v: 30 + 262 * min(1.0, v / .94)                                      # noqa: E731
    flag, now = head(at), head(t)
    k.box(20, 100, 300, 20, "card", "edge", 5)
    taken = ease(t, at + .06, at + .18)
    k.p.setPen(Qt.NoPen)
    k.p.setBrush(k.colour("edge"))
    k.p.drawRoundedRect(QRectF(start, 104, now - start, 12), 3, 3)
    if taken:
        k.p.setBrush(k.colour("accent"))
        k.p.drawRoundedRect(QRectF(flag - seconds * taken, 104, seconds * taken, 12), 3, 3)
    out = ease(t, at + .2, at + .4)
    if out:                                                   # it rises out of the strip
        x, y, w, h = _between((flag - seconds, 104, seconds, 12), (34, 18, 104, 62), out)
        with k.layer(min(1.0, out * 2)):
            k.box(x, y, w, h, "bg", "accent", 6, 1.8)
            k.play(x + w / 2, y + h / 2, 20 * out)
    if t >= at:
        drop = ease(t, at, at + .08)
        with k.layer(drop, dy=-10 * (1 - drop)):
            k.glyph("flag", flag - 4, 82, 18, "accent")
    k.p.setPen(QPen(k.colour("head"), 2.2, Qt.SolidLine, Qt.RoundCap))
    k.p.drawLine(QPointF(now, 97), QPointF(now, 123))
    k.keys(236, 26, k.pressed, ease(t, at - .06, at) - ease(t, at + .1, at + .18))


def _share(k: Ink, t: float):
    """A clip loses its ends, the names in it are covered, and it goes out – small."""
    k.screen(20, 12, 152, 86)
    for i in range(2):                                        # two players, their names beside them
        k.box(29, 56 + i * 17, 11, 11, "handle", None, 3)
        k.lines(47, 61.5 + i * 17, (34 - 9 * i,), colour="head", thick=3.6)
    cover = ease(t, .36, .52)
    if cover:
        k.box(43, 54, 46 * cover, 33, "btn", "accent", 4, 1.6)
        for i in range(8):                                    # what is below it: a few squares, nothing to be read
            x, y = 47 + i % 4 * 10, 60 + i // 4 * 11
            if x + 8 < 43 + 46 * cover:
                k.box(x, y, 8, 9, "edge" if (i + i // 4) % 2 else "handle", None, 1)
    cut = ease(t, .06, .3)
    left, right = 20 + 30 * cut, 172 - 40 * cut
    k.box(20, 106, 152, 14, "card", "edge", 4)
    k.p.setPen(Qt.NoPen)
    k.p.setBrush(k.colour("soft"))
    k.p.drawRoundedRect(QRectF(left, 106, right - left, 14), 3, 3)
    for x in (left, right - 5):
        k.box(x, 104, 5, 18, "accent", None, 2)
    out = ease(t, .58, .8)
    k.lines(184, 55, (24 * ease(t, .6, .74),), colour="accent", thick=2.2)
    if out:
        x, y, w, h = _between((20, 12, 152, 86), (222, 26, 92, 58), out)
        with k.layer(min(1.0, out * 2.5)):
            k.box(x, y, w, h, "card", "accent", 6, 1.8)
            k.play(x + w / 2, y + h / 2, 24 - 4 * out)
    done = ease(t, .82, .94)
    if done:
        with k.layer(done, grow=.6 + .4 * done, at=(268, 104)):
            k.p.setPen(Qt.NoPen)
            k.p.setBrush(k.colour("accent"))
            k.p.drawEllipse(QPointF(268, 104), 12, 12)
            k.glyph("share", 260, 96, 16, "on_accent")


def _arrange(k: Ink, t: float):
    """An element is taken with the mouse and dragged to another place; a line shows that it stands level with its neighbour."""
    k.screen(40, 10, 260, 116)
    k.plan(50, 20, 40, 52, "edge")
    k.box(50, 104, 66, 14, "card", "edge", 4)
    k.lines(56, 111, (44,), colour="dim", thick=3)
    held, way = ease(t, .24, .32) - ease(t, .8, .88), ease(t, .34, .74)
    x, y = 134 + 100 * way, 66 - 46 * way
    if way:                                                   # where it came from
        k.p.setPen(QPen(k.colour("handle", .8 * (1 - ease(t, .8, .92))), 1.4, Qt.DashLine))
        k.p.setBrush(Qt.NoBrush)
        k.p.drawRoundedRect(QRectF(134, 66, 56, 38), 5, 5)
    level = ease(t, .66, .74) * (1 - ease(t, .9, .98))
    if level:
        k.p.setPen(QPen(k.colour("accent", .9 * level), 1.2, Qt.DashLine))
        k.p.drawLine(QPointF(46, 20), QPointF(294, 20))
    with k.layer(grow=1 + .06 * held, at=(x + 28, y + 19)):
        k.box(x, y, 56, 38, "card", "accent" if t > .24 else "edge", 5, 1.8 if t > .24 else 1.2)
        k.bars(x + 9, y + 31, (9, 15, 12, 20, 16), 5, 3.4, "dim", "accent")
    there, off = ease(t, .04, .22), ease(t, .86, .98)
    k.pointer(226 - 58 * there + 100 * way + 6 * off, 122 - 30 * there - 46 * way + 16 * off, ease(t, .22, .36))


def _size(k: Ink, t: float):
    """A click on a field of the quick places moves the element there; one slider makes it larger, the other see-through."""
    k.screen(20, 12, 178, 112)
    k.box(212, 12, 108, 112, "card", "edge", 7)
    placed, large, clear = ease(t, .2, .36), ease(t, .46, .62), ease(t, .74, .9)
    for i in range(9):                                        # the nine quick places
        x, y = 239 + i % 3 * 19, 20 + i // 3 * 15
        on = placed if i == 2 else 1 - placed if i == 3 else 0
        k.box(x, y, 16, 12, "field", "edge", 2.5)
        if on:
            with k.layer(on):
                k.box(x, y, 16, 12, "accent", None, 2.5)
    for y, value in ((82, .25 + .5 * large), (106, 1 - .5 * clear)):
        k.lines(224, y, (84,), colour="edge", thick=4)
        k.lines(224, y, (84 * value,), colour="soft", thick=4)
        k.box(224 + 84 * value - 5, y - 5, 10, 10, "accent", None, 5)
    w, h = 44 + 24 * large, 32 + 18 * large
    x, y = 28 + (190 - w - 28) * placed, 52 - 32 * placed
    with k.layer(1 - .55 * clear):
        k.box(x, y, w, h, "card", "accent", 5, 1.8)
        k.bars(x + w * .15, y + h * .84, [h * v for v in (.3, .5, .4, .66, .54)], w * .1, w * .055, "dim", "accent")
    stops = ((180, 116), (288, 27), (224 + 84 * .25, 83), (224 + 84 * .75, 83), (308, 107), (224 + 84 * .5, 107))
    px, py = stops[0]
    for (ax, ay), (bx, by), a, b in zip(stops, stops[1:], (.03, .36, .46, .62, .74), (.17, .45, .62, .72, .9)):
        go = ease(t, a, b)
        px, py = px + (bx - ax) * go, py + (by - ay) * go
    k.pointer(px, py, ease(t, .17, .32))


def _own(k: Ink, t: float):
    """Another element is picked in the list: its settings take the place of those before."""
    picked = ease(t, .3, .38)
    k.box(22, 14, 122, 108, "card", "edge", 7)
    for i, (w, sign) in enumerate(((44, "tiles"), (58, "timer"), (36, "music"))):
        y = 22 + i * 33
        on = 1 - picked if i == 0 else picked if i == 1 else 0
        if on:
            with k.layer(on):
                k.box(27, y, 112, 26, "hover", None, 5)
                k.box(27, y + 5, 2.8, 16, "accent", None, 1.4)
        k.glyph(sign, 36, y + 5, 16, "accent" if on > .5 else "dim")
        k.lines(62, y + 13, (w,), colour="head" if on > .5 else "dim")
    k.box(164, 14, 154, 108, "card", "accent" if picked and t < 1 else "edge", 7, 1.2 + .6 * (picked if t < 1 else 0))
    old, new = 1 - ease(t, .34, .46), ease(t, .44, .58)
    with k.layer(old, dx=-10 * (1 - old)):
        k.plan(176, 26, 58, 76, "edge", 1)
        k.lines(248, 36, (52, 36, 46), 15, "dim", 3.4)
        k.lines(248, 90, (56,), colour="soft")
    if new:
        for i, w in enumerate((48, 62, 38)):
            come = ease(t, .44 + i * .06, .6 + i * .06)
            with k.layer(come, dx=12 * (1 - come)):
                y = 28 + i * 20
                k.lines(178, y + 5, (w,), colour="dim", thick=3.4)
                k.switch(282, y - 1, ease(t, .74, .84) if i == 1 else 1, 24)
        with k.layer(ease(t, .6, .74)):
            k.bars(178, 114, (9, 14, 11, 18, 15, 22, 17, 20), 8, 5, "edge", "accent")
    way, on = ease(t, .06, .28), ease(t, .54, .72)
    k.pointer(136 - 32 * way + 188 * on, 122 - 50 * way - 18 * on, ease(t, .28, .42) if t < .5 else ease(t, .73, .88))


def _presets(k: Ink, t: float):
    """One click arranges everything anew, another one takes it back."""
    k.screen(92, 10, 228, 116)
    apply, back = ease(t, .26, .48), ease(t, .74, .94)
    way = apply * (1 - back)
    places = (((102, 20, 36, 46), (274, 20, 36, 46)), ((102, 72, 50, 20), (260, 72, 50, 20)), ((102, 98, 50, 18), (260, 98, 50, 18)))
    for i, (a, b) in enumerate(places):
        x, y, w, h = _between(a, b, way)
        edge = "accent" if 0 < way < 1 else "edge"
        if i == 0:
            k.plan(x, y, w, h, edge)
            continue
        k.box(x, y, w, h, "card", edge, 4)
        if i == 1:
            k.bars(x + 7, y + 16, (6, 10, 8, 12, 9), 5, 3, "dim", "accent")
        else:
            k.lines(x + 7, y + 9, (32,), colour="dim", thick=3)
    for y, sign, lit in ((28, "tiles", ease(t, .2, .26) - ease(t, .42, .5)), (76, "undo", ease(t, .68, .74))):
        k.box(24, y, 48, 32, "btn", "edge", 6)
        if lit > 0:
            with k.layer(lit):
                k.box(24, y, 48, 32, "hover", "accent", 6, 1.8)
        k.glyph(sign, 39, y + 7, 18, "accent" if lit > .5 else "dim")
    there, down = ease(t, .04, .18), ease(t, .52, .66)
    k.pointer(80 - 24 * there, 122 - 74 * there + 48 * down, ease(t, .2, .34) if t < .5 else ease(t, .68, .82))


def _find(k: Ink, t: float):
    """A few letters leave two maps of six; Enter shows the first one in the game."""
    k.box(20, 12, 150, 22, "field", "accent" if t > .08 else "edge", 5, 1.6)
    k.glyph("search", 26, 16, 14, "dim")
    typed = 40 * min(1.0, max(0.0, (t - .1) / .2))
    typed -= typed % 5 if typed < 40 else 0
    k.lines(48, 23, (typed,), colour="head", thick=4)
    if t < .42:
        k.p.setPen(QPen(k.colour("accent"), 1.6))
        k.p.drawLine(QPointF(53 + typed, 17), QPointF(53 + typed, 29))
    gone, close = ease(t, .3, .42), ease(t, .4, .54)
    for i in range(6):
        x, y = 20 + i % 3 * 52, 44 + i // 3 * 42
        hit = (1, 5).index(i) if i in (1, 5) else None
        if hit is not None:
            x, y = x + (20 + hit * 52 - x) * close, y + (44 - y) * close
        first = hit == 0 and close > .5
        with k.layer(1 if hit is not None else 1 - gone):
            if hit is not None or gone < 1:
                k.box(x, y, 46, 38, "card", "accent" if first else "edge", 5, 1.8 if first else 1.2)
                k.plan(x + 10, y + 4, 26, 30, None, i + i // 3, 1.2)
    k.screen(190, 12, 130, 112)
    down = ease(t, .6, .66) - ease(t, .74, .8)
    with k.layer(ease(t, .46, .58)):
        k.key(76, 90, "", down, 40, 28)
        k.p.setPen(QPen(k.colour("head"), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        k.p.setBrush(Qt.NoBrush)
        y = 104 + 4 * down
        k.p.drawPolyline(QPolygonF([QPointF(103, y - 6), QPointF(103, y + 1), QPointF(89, y + 1)]))
        k.p.drawPolyline(QPolygonF([QPointF(93, y - 3), QPointF(89, y + 1), QPointF(93, y + 5)]))
    card = ease(t, .7, .88)
    if card:
        with k.layer(card, dx=-16 * (1 - card)):
            k.plan(199, 21, 50, 62, "accent", 1)


def _note(k: Ink, t: float):
    """A line or two are written below a map – in the game they stand under it."""
    k.box(20, 12, 138, 112, "card", "edge", 7)
    k.plan(54, 18, 70, 60, None, 2, 1.7)
    writing = min(1.0, max(0.0, (t - .12) / .4))
    k.box(28, 84, 122, 32, "field", "accent" if 0 < writing < 1 or t < .12 else "edge", 5, 1.6)
    first, second = min(1.0, writing * 1.8) * 88, max(0.0, writing * 2.25 - 1.25) * 58
    k.lines(38, 95, (first, second), 11, "head", 3.4)
    if writing < 1:
        x, y = (38 + second, 106) if second else (38 + first, 95)
        k.glyph("pen", x + 1, y - 17, 17, "accent")
    k.screen(182, 12, 138, 112)
    k.plan(192, 20, 48, 58, "edge", 2)
    over = ease(t, .58, .8)
    if over:                                                  # it goes over to the game
        x, y, w, h = _between((28, 84, 122, 32), (192, 84, 80, 28), over)
        with k.layer(min(1.0, over * 3)):
            k.box(x, y, w, h, "card", "accent", 5, 1.7)
            k.lines(x + 9, y + h * .34, (w * .66, w * .44), h * .34, "head", 3)


def _style(k: Ink, t: float):
    """The maps in one look after the other; then a picture of one's own takes the empty place."""
    looks = (("head", "field", "handle"), ("bg", "dim", "accent"), ("soft", "head", "head"))      # ground, walls, the place marked
    at = ease(t, .16, .26) + ease(t, .38, .48)
    for i, (ground, walls, mark) in enumerate(looks):
        x = 24 + i * 76
        k.box(x, 22, 62, 78, ground, "edge", 6)
        with k.layer():
            before = {name: k.c[name] for name in ("dim", "accent")}
            k.c["dim"], k.c["accent"] = k.c[walls], k.c[mark]
            k.plan(x + 4, 28, 54, 66, None, 3 - i, 2)
            k.c.update(before)
    x = 24 + at * 76
    k.box(x - 4, 18, 70, 86, None, "accent", 9, 2)
    k.box(x + 24, 111, 14, 4, "accent", None, 2)
    slot = ease(t, .72, .84)
    k.p.setPen(QPen(k.colour("handle"), 1.6, Qt.DashLine))
    k.p.setBrush(Qt.NoBrush)
    if slot < 1:
        k.p.drawRoundedRect(QRectF(252, 22, 62, 78), 6, 6)
        with k.layer(1 - slot):
            k.glyph("plus", 272, 50, 22, "dim")
    come = ease(t, .56, .84)
    if come:
        with k.layer(min(1.0, come * 2), dy=26 * (1 - come), grow=.7 + .3 * come, at=(283, 61)):
            k.box(252, 22, 62, 78, "card", "accent", 6, 1.8)
            k.plan(256, 28, 54, 66, None, 0, 2)


def _details(k: Ink, t: float):
    """A tile of the overview is clicked and opens to a page of its own, with the way back above it."""
    tiles = ((22, 14, 92, 48), (124, 14, 92, 48), (226, 14, 92, 48), (22, 72, 296, 50))
    for i, (x, y, w, h) in enumerate(tiles):
        k.box(x, y, w, h, "card", "accent" if i == 1 and t > .26 else "edge", 6, 1.6 if i == 1 and t > .26 else 1.2)
        if i < 3:
            k.lines(x + 10, y + 11, (30 + i * 6,), colour="dim", thick=3)
            k.bars(x + 10, y + 42, ((8, 13, 10, 18, 15), (12, 9, 17, 14, 21), (18, 15, 11, 14, 9))[i], 8, 5, "soft", "accent")
        else:
            k.lines(x + 12, y + 14, (110, 84, 128), 11, "edge", 3)
    opened = ease(t, .3, .54)
    if opened:
        x, y, w, h = _between(tiles[1], (22, 12, 296, 112), opened)
        with k.layer(min(1.0, opened * 3)):
            k.box(x, y, w, h, "card", "accent", 7, 1.6)
        inside = ease(t, .42, .54)
        with k.layer(inside):
            k.glyph("back", 32, 20, 14, "accent")
            k.lines(54, 27, (62,), colour="head", thick=4)
            k.lines(34, 114, (128,), colour="edge", thick=1.4)
            grown = [h * ease(t, .46 + i * .04, .64 + i * .04) for i, h in enumerate((26, 38, 31, 50, 44, 60, 54))]
            k.bars(38, 112, grown, 12, 6, "soft", "accent")
            for i, w in enumerate((56, 40, 64, 34)):
                come = ease(t, .5 + i * .07, .66 + i * .07)
                with k.layer(come, dx=8 * (1 - come)):
                    y = 50 + i * 19
                    k.lines(186, y, (w,), colour="dim", thick=3.4)
                    k.lines(268, y, (34 - i * 5,), colour="accent" if i == 0 else "handle", thick=3.4)
                    if i < 3:
                        k.lines(184, y + 9.5, (122,), colour="hair", thick=1)
    way = ease(t, .06, .26)
    with k.layer(1 - ease(t, .4, .5)):
        k.pointer(250 - 66 * way, 124 - 82 * way, ease(t, .26, .42))


def _filter(k: Ink, t: float):
    """One filter is set: only the rounds it is about still count."""
    heights = (30, 52, 38, 64, 46, 70, 34, 58, 42, 66)
    keep = (1, 3, 5, 7, 9)
    on, close = ease(t, .3, .38), ease(t, .44, .66)
    for i, (x, w) in enumerate(((22, 66), (96, 56), (160, 62))):
        chosen = on if i == 1 else 0
        k.box(x, 14, w, 22, "field", "edge", 6)
        if chosen:
            with k.layer(chosen):
                k.box(x, 14, w, 22, "hover", "accent", 6, 1.8)
        if i == 2:
            k.glyph("filter", x + 8, 18, 14, "dim")
            k.lines(x + 28, 25, (22,), colour="dim", thick=3.4)
        else:
            k.lines(x + 11, 25, (w - 32,), colour="head" if chosen > .5 else "dim", thick=3.4)
            k.glyph("chevron_down", x + w - 17, 19, 12, "dim")
    k.lines(24, 122, (292,), colour="edge", thick=1.4)
    for i, h in enumerate(heights):
        stays = i in keep
        x = 30 + i * 29 + (30 + keep.index(i) * 29 - 30 - i * 29) * close if stays else 30 + i * 29
        h = h if stays else h * (1 - ease(t, .38, .5))
        if h > .5:
            k.box(x, 120 - h, 19, h, "soft", None, 3)
            if stays and on:
                with k.layer(on):
                    k.box(x, 120 - h, 19, h, "accent", None, 3)
    k.number(252, 12, 64, 30, 10 - round(5 * close), 26)
    way = ease(t, .06, .28)
    k.pointer(214 - 84 * way, 104 - 78 * way, ease(t, .29, .44))


def _match(k: Ink, t: float):
    """The list of the stats page comes over, and the rounds here know more: perks and points."""
    k.box(20, 14, 110, 108, "field", "edge", 7)                # a page in the browser
    k.lines(26, 32, (98,), colour="edge", thick=1.2)
    for i in range(3):
        k.box(28 + i * 8, 21, 4, 4, "handle", None, 2)
    k.box(210, 14, 110, 108, "card", "edge", 7)
    for i in range(3):
        y = 41 + i * 27
        lit = ease(t, .1 + i * .16, .2 + i * .16)
        k.box(27, y, 96, 20, "card", "accent" if .02 < lit < 1 else "edge", 4)
        k.lines(35, y + 10, (34 - i * 5,), colour="dim", thick=3)
        for n in range(3):
            k.box(84 + n * 11, y + 6.5, 7, 7, "handle", None, 2)
        go = ease(t, .16 + i * .16, .34 + i * .16)
        if 0 < go < 1:                                        # its line goes over
            with k.layer(min(1.0, 4 * go, 4 * (1 - go))):
                k.box(134 + 60 * go, y + 4, 22, 12, "accent", None, 4)
        y = 23 + i * 33
        k.lines(220, y + 5, (44 - i * 6,), colour="dim", thick=3.4)
        there = ease(t, .32 + i * .16, .46 + i * .16)
        for n in range(4):                                    # four perks, as the game shows them
            q = ease(t, .32 + i * .16 + n * .025, .42 + i * .16 + n * .025)
            with k.layer(grow=.72, at=(225 + n * 15, y + 18)):
                k.p.save()
                k.p.translate(225 + n * 15, y + 18)
                k.p.rotate(45)
                k.box(-5.5, -5.5, 11, 11, "field", "edge", 2)
                if q:
                    with k.layer(q):
                        k.box(-5.5, -5.5, 11, 11, "accent" if n == i else "soft", None, 2)
                k.p.restore()
        k.lines(284, y + 18, (26 * there,), colour="accent", thick=4)
        if i < 2:
            k.lines(219, y + 29, (92,), colour="hair", thick=1)
    for i in range(3):
        k.glyph("chevron_right", 147 + i * 14, 58, 18, "accent" if i == 2 else "handle")


def _search(k: Ink, t: float):
    """Two keys, a few letters – and what was looked for is there."""
    down = ease(t, .08, .14) - ease(t, .22, .28)
    k.keys(62, 48, k.pressed, down, 96)
    opened = ease(t, .16, .3)
    if not opened:
        return
    with k.layer(opened, dy=-8 * (1 - opened)):
        k.box(128, 12, 192, 112, "card", "edge", 8)
        k.box(138, 21, 172, 24, "field", "accent", 5, 1.6)
        k.glyph("search", 144, 26, 14, "dim")
        typed = [0, 26, 32, 58]                               # two words, a letter at a time
        far = 58 * min(1.0, max(0.0, (t - .32) / .24))
        far -= far % 4.5 if far < 58 else 0
        for a, b in zip(typed[::2], typed[1::2]):
            k.lines(166 + a, 33, (min(b, far) - a,), colour="head", thick=4)
        if t < 1 and int(t * 12) % 2 == 0 or .3 < t < .58:
            k.p.setPen(QPen(k.colour("accent"), 1.6))
            k.p.drawLine(QPointF(171 + far, 27), QPointF(171 + far, 39))
        for i, (sign, w, below) in enumerate((("sliders", 78, 50), ("tiles", 58, 72), ("video", 68, 40))):
            come = ease(t, .54 + i * .08, .68 + i * .08)
            with k.layer(come, dy=6 * (1 - come)):
                y = 50 + i * 24
                if i == 0:
                    k.box(138, y, 172, 22, "hover", None, 5)
                    k.box(138, y + 4, 2.6, 14, "accent", None, 1.3)
                k.glyph(sign, 146, y + 4, 14, "accent" if i == 0 else "dim")
                k.lines(168, y + 7.5, (w,), colour="head" if i == 0 else "dim", thick=3.4)
                k.lines(168, y + 15, (below,), colour="handle", thick=2.2)


def _film(k: Ink, x, y, w, h, start: float = 0.0, marked=False):
    """A clip on the timeline: its pictures above, its sound below; ``start``: how much of the recording lies before it."""
    k.box(x, y, w, h, "card", "accent" if marked else "edge", 4, 1.8 if marked else 1.2)
    k.p.save()
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(x + 1, y + 1, w - 2, h - 2), 3, 3)
    k.p.setClipPath(clip, Qt.IntersectClip)
    k.p.setPen(Qt.NoPen)
    top = h * .56
    first = int(start // 26)
    for i in range(first, first + int(w // 26) + 2):          # each picture a little different: hills, lower and higher
        px, tall = x + i * 26 - start, top * (.3 + .14 * (i * 7 % 4))
        k.p.setBrush(k.colour("bg" if i % 2 else "hair"))
        k.p.drawRect(QRectF(px, y, 26, top))
        k.p.setBrush(k.colour("handle"))
        k.p.drawPolygon(QPolygonF([QPointF(px + 2, y + top), QPointF(px + 12, y + top - tall), QPointF(px + 24, y + top)]))
    k.p.setBrush(k.colour("soft"))
    for i in range(int(start // 5), int((start + w) // 5) + 1):
        tall = (h - top) * (.2 + .13 * (i * 5 % 6))
        k.p.drawRect(QRectF(x + i * 5 - start, y + (h + top - tall) / 2, 3, tall))
    k.p.restore()


def _cut(k: Ink, t: float):
    """The start of a clip is drawn in, the clip is cut in two at the playhead, the piece behind it goes."""
    k.box(12, 14, 316, 108, "field", "edge", 7)
    k.p.setPen(QPen(k.colour("edge"), 1.2))
    for i in range(16):                                       # the ruler
        k.p.drawLine(QPointF(24 + i * 19.5, 26), QPointF(24 + i * 19.5, 32 if i % 4 else 36))
    trim, back = ease(t, .08, .26), ease(t, .3, .4)
    left, wide = 24 + 52 * (trim - back), 292 - 52 * trim     # what stays moves up to the beginning
    split, gone, first = 4 * ease(t, .54, .58), ease(t, .76, .9), 132
    if not split:
        _film(k, left, 50, wide, 54, 52 * trim, 0 < trim and t < .3)
        if t < .3:
            k.box(left - 3, 47, 6, 60, "accent", None, 3)
    else:
        x, w = 24 + first + split, wide - first - split
        _film(k, 24, 50, first - split, 54, 52)
        k.p.setPen(QPen(k.colour("handle", gone), 1.6, Qt.DashLine))
        k.p.setBrush(Qt.NoBrush)
        k.p.drawRoundedRect(QRectF(x, 50, w, 54), 4, 4)
        if gone < 1:
            with k.layer(1 - gone):
                _film(k, x, 50, w, 54, 52 + first, t > .7)
        with k.layer(gone, grow=.7 + .3 * gone, at=(x + w / 2, 77)):
            k.glyph("trash", x + w / 2 - 11, 66, 22, "dim")
    head = 24 + first * ease(t, .38, .5)
    k.p.setPen(QPen(k.colour("head"), 2))
    k.p.drawLine(QPointF(head, 30), QPointF(head, 112))
    k.box(head - 5, 24, 10, 9, "head", None, 3)
    if t < .3:
        k.pointer(left + 1, 78)
    elif .58 < t < .8:
        come = ease(t, .58, .68)
        k.pointer(head + 8 + 40 * come, 104 - 22 * come, (t - .68) / .1)


def _insert(k: Ink, t: float):
    """A click on the picture opens the menu there; the first line covers the name that was clicked."""
    k.screen(20, 12, 300, 112)
    k.box(36, 78, 13, 13, "handle", None, 3)                  # a player and the name beside it
    k.lines(56, 84.5, (52,), colour="head", thick=4)
    come = ease(t, .1, .3)
    x, y = 210 - 108 * come, 104 - 18 * come
    opened = ease(t, .38, .48) * (1 - ease(t, .72, .78))
    over = ease(t, .74, .86)
    if over:
        with k.layer(over, grow=.8 + .2 * over, at=(82, 84)):
            k.box(50, 73, 64, 23, "btn", "accent", 4, 1.8)
            for i in range(12):
                k.box(54 + i % 6 * 9.4, 76.5 + i // 6 * 8.6, 8.4, 7.6, "edge" if (i + i // 6) % 2 else "handle", None, 1)
    if opened:
        with k.layer(opened, grow=.9 + .1 * opened, at=(108, 86)):
            k.box(108, 20, 96, 96, "card", "cap_edge", 6, 1.4)
            on = ease(t, .54, .62)
            if on:
                with k.layer(on):
                    k.box(112, 25, 88, 21, "hover", "accent", 4, 1.4)
            for i, (sign, w) in enumerate((("censor", 44), ("text", 26), ("arrow", 32), ("rect", 38))):
                k.glyph(sign, 118, 28 + i * 22, 15, "accent" if i == 0 and on > .5 else "head")
                k.lines(142, 35.5 + i * 22, (w,), colour="head" if i == 0 and on > .5 else "dim", thick=3.6)
    go = ease(t, .5, .6)
    x, y = x + (172 - x) * go, y + (38 - y) * go
    k.pointer(x, y, (t - .32) / .12 if t < .46 else (t - .64) / .12)


def _watch(k: Ink, t: float):
    """The buttons below the picture: it plays, and on the way the clip gets its start and its end."""
    k.screen(86, 10, 168, 74)
    k.box(20, 90, 300, 34, "card", "edge", 7)
    plays = .16 < t < .8
    pressed = ease(t, .08, .13) - ease(t, .16, .22)
    k.p.setPen(Qt.NoPen)
    k.p.setBrush(k.colour("accent" if plays else "btn"))
    k.p.drawEllipse(QPointF(122, 107), 13 - 1.5 * pressed, 13 - 1.5 * pressed)
    k.glyph("pause" if plays else "play", 114, 99, 16, "on_accent" if plays else "head")
    for sign, x in (("rewind", 84), ("forward", 145)):
        k.glyph(sign, x, 99, 16)
    way = min(1.0, max(0.0, (t - .16) / .64))
    for sign, x, at in (("mark_in", 190, .28), ("mark_out", 218, .74)):
        hit = ease(way, at - .02, at + .04)
        if hit:
            with k.layer(hit):
                k.box(x - 5, 95, 26, 24, "hover", "accent", 5, 1.5)
        k.glyph(sign, x, 99, 16, "accent" if hit > .5 else "head")
    k.glyph("clip", 252, 99, 16, "head")
    x0, wide = 98, 144                                        # how far it is, in the picture
    k.lines(x0, 74, (wide,), colour="handle", thick=3.4)
    if way > .28:
        k.lines(x0 + wide * .28, 74, (wide * (min(way, .74) - .28),), colour="accent", thick=3.4)
    for at in (.28, .74):
        up = ease(way, at - .01, at + .05)
        if up:
            k.box(x0 + wide * at - 1.5, 74 - 8 * up, 3, 16 * up, "accent", None, 1.5)
    k.p.setPen(Qt.NoPen)
    k.p.setBrush(k.colour("head"))
    k.p.drawEllipse(QPointF(x0 + wide * way, 74), 4.6, 4.6)
    x = 122 + 76 * ease(t, .2, .3) + 28 * ease(t, .5, .6)
    if t < .84:
        k.pointer(x + 2, 110, (t - .1) / .12 if t < .24 else (t - .33) / .1 if t < .5 else (t - .63) / .1)


def _more_page(k: Ink, t: float):
    """The column: its four pages; „Mehr“ is opened, and a few letters leave the one line that was meant."""
    k.box(70, 10, 200, 116, "card", "edge", 7)
    pick = ease(t, .16, .26)
    for i, sign in enumerate(("censor", "text", "volume", "more")):
        x = 95 + i * 50
        on = (1 - pick) if i == 0 else pick if i == 3 else 0
        k.glyph(sign, x - 9, 17, 18, "head" if on > .5 else "dim")
    k.p.setPen(QPen(k.colour("edge"), 1.2))
    k.p.drawLine(QPointF(71, 42), QPointF(269, 42))
    k.box(78 + 150 * pick, 39.5, 34, 3, "accent", None, 1.5)
    if pick < 1:                                              # the page before
        with k.layer(1 - pick):
            for i in range(4):
                k.box(82 + i * 45, 54, 38, 30, "btn", "accent" if i == 0 else None, 5, 1.6)
            k.lines(84, 100, (92, 64), 12, "handle", 3.4)
    here = ease(t, .24, .34)
    if here:
        with k.layer(here):
            typed = 34 * min(1.0, max(0.0, (t - .46) / .16))
            k.box(80, 50, 180, 18, "field", "accent" if t > .42 else "edge", 5, 1.5)
            k.glyph("search", 85, 53, 12)
            k.lines(103, 59, (typed - typed % 5,), colour="head", thick=3.6)
            gone, up = ease(t, .56, .66), ease(t, .64, .76)
            for i, (sign, w) in enumerate((("rewind", 66), ("speed", 84), ("camera", 52))):
                hit = i == 1
                y = 74 + i * 17 - (17 * up if hit else 0)
                with k.layer(1 if hit else 1 - gone):
                    if hit and up:
                        with k.layer(up):
                            k.box(80, y - 1, 180, 18, "hover", "accent", 4, 1.4)
                    k.glyph(sign, 86, y + 1.5, 13, "accent" if hit and up > .5 else "dim")
                    k.lines(108, y + 8, (w,), colour="head" if hit and up > .5 else "dim", thick=3.4)
    if t < .44:
        come = ease(t, .02, .14)
        k.pointer(206 + 40 * come, 96 - 66 * come, (t - .15) / .12)


def _export(k: Ink, t: float):
    """The cut on the left; what it is for is picked, and it comes out as a finished video."""
    _film(k, 18, 48, 104, 42)
    opened = ease(t, .16, .28) * (1 - ease(t, .5, .58))
    down = ease(t, .1, .14) - ease(t, .16, .2)
    k.box(140, 14 + down, 62, 24, "accent", None, 6)
    k.glyph("export", 147, 18 + down, 16, "on_accent")
    k.lines(170, 26 + down, (22,), colour="on_accent", thick=3.6)
    if opened:
        with k.layer(opened, dy=-6 * (1 - opened)):
            k.box(140, 44, 78, 78, "card", "cap_edge", 6, 1.4)
            on = ease(t, .36, .42)
            if on:
                with k.layer(on):
                    k.box(144, 72, 70, 21, "hover", "accent", 4, 1.4)
            for i, (sign, w) in enumerate((("share", 30), ("youtube", 34), ("file", 24))):
                k.glyph(sign, 149, 51 + i * 24, 14, "accent" if i == 1 and on > .5 else "head")
                k.lines(170, 58 + i * 24, (w,), colour="head" if i == 1 and on > .5 else "dim", thick=3.4)
    go = min(1.0, max(0.0, (t - .56) / .28))
    if go:
        come = ease(t, .54, .64)
        k.p.setPen(QPen(k.colour("accent"), 2.2, Qt.SolidLine, Qt.RoundCap))
        k.p.drawLine(QPointF(130, 69), QPointF(130 + 78 * come, 69))
        with k.layer(come):
            k.screen(220, 34, 100, 58)
            k.play(270, 60, 20, "head")
            k.lines(222, 104, (96,), colour="handle", thick=4)
            k.lines(222, 104, (96 * go,), colour="accent", thick=4)
    done = ease(t, .86, .95)
    if done:
        with k.layer(done, grow=.6 + .4 * done, at=(314, 36)):
            k.p.setPen(Qt.NoPen)
            k.p.setBrush(k.colour("ok"))
            k.p.drawEllipse(QPointF(314, 36), 10, 10)
            k.glyph("check", 307, 29, 14, "card")
    if t < .54:
        x, y = 186 - 8 * ease(t, .26, .36), 28 + 54 * ease(t, .26, .36)
        k.pointer(x, y, (t - .1) / .1 if t < .26 else (t - .42) / .1)


def _shot(k: Ink, x, y, w, h, which=0, edge="edge", line=1.2):
    """A picture out of a recording: hills behind the ground, each ``which`` a little different."""
    k.box(x, y, w, h, "bg", edge, 5, line)
    k.p.save()
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(x + 1, y + 1, w - 2, h - 2), 4, 4)
    k.p.setClipPath(clip, Qt.IntersectClip)
    k.p.setPen(Qt.NoPen)
    ground = y + h * .78
    k.p.setBrush(k.colour("hair"))
    k.p.drawRect(QRectF(x, ground, w, h))
    k.p.setBrush(k.colour("handle"))
    for i in range(3):
        at, tall = x + w * (.2 + .3 * i + .04 * (which * (i + 2) % 3)), h * (.24 + .11 * ((which + 2 * i) * 5 % 4))
        k.p.drawPolygon(QPolygonF([QPointF(at - w * .14, ground), QPointF(at, ground - tall), QPointF(at + w * .14, ground)]))
    k.p.restore()


def _source(k: Ink, t: float):
    """The game goes through one of two into the recording: another program, or Fog Scout itself – the same comes out."""
    k.screen(18, 28, 96, 80)
    second = ease(t, .46, .56)
    ways = ((14, 1 - second), (78, second))
    k.p.setBrush(Qt.NoBrush)
    for colour, y, alpha in (("edge", 14, 1.0), ("edge", 78, 1.0), *(("accent", *way) for way in ways)):
        k.p.setPen(QPen(k.colour(colour, alpha), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        k.p.drawPolyline(QPolygonF([QPointF(116, 68), QPointF(126, 68), QPointF(126, y + 22), QPointF(136, y + 22)]))
        k.p.drawPolyline(QPolygonF([QPointF(202, y + 22), QPointF(212, y + 22), QPointF(212, 68), QPointF(222, 68)]))
    for i, (y, on) in enumerate(ways):
        k.box(138, y, 62, 44, "card", "edge", 6)
        if on:
            with k.layer(on):
                k.box(138, y, 62, 44, None, "accent", 6, 1.8)
        if i == 0:                                            # a window of its own beside the game
            k.lines(139, y + 11, (60,), colour="edge", thick=1.2)
            for j in range(3):
                k.box(143 + j * 6, y + 4, 3.4, 3.4, "handle", None, 1.7)
            k.glyph("record", 159, y + 17, 20, "accent" if on > .5 else "dim")
        else:                                                 # the one that shows the map as well
            k.plan(145, y + 7, 24, 30, "edge", 1, 1.1)
            k.glyph("record", 174, y + 12, 20, "accent" if on > .5 else "dim")
    _shot(k, 224, 34, 98, 62, 1, "accent", 1.8)
    k.play(273, 65, 20)
    k.lines(226, 106, (94,), colour="edge", thick=5)
    k.lines(226, 106, (94 * (.04 + .96 * min(1.0, t / .94)),), colour="soft", thick=5)
    for y, on in ways:                                        # what is being recorded runs along the way
        for j in range(2):
            run = (t * 4 + j * .5) % 1
            if on > .5 and t < 1:
                x = 116 + 106 * run
                if x < 136 or x > 202:
                    level = 68 if x < 126 or x > 212 else y + 22
                    k.box(x - 2.5, level - 2.5, 5, 5, "head", None, 2.5)
    there = ease(t, .26, .42)
    k.pointer(228 - 46 * there, 128 - 22 * there, ease(t, .43, .58))


def _rounds(k: Ink, t: float):
    """One of the tiles is clicked: the round opens in the player above them and plays."""
    k.p.save()
    k.box(18, 8, 304, 120, "field", "edge", 7)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(19, 9, 302, 118), 6, 6)
    k.p.setClipPath(clip, Qt.IntersectClip)
    opened = ease(t, .3, .5)
    for i in range(8):
        x, y = 27 + i % 4 * 73, 16 + i // 4 * 54 + 74 * opened
        mine = i == 1 and t > .28
        _shot(k, x, y, 67, 36, i, "accent" if mine else "edge", 1.8 if mine else 1.2)
        k.lines(x + 4, y + 43, (34 - i * 5 % 14,), colour="dim", thick=2.6)
    if opened:
        x, y, w, h = _between((100, 16, 67, 36), (100, 15, 140, 68), opened)
        with k.layer(min(1.0, opened * 3)):
            _shot(k, x, y, w, h, 1, "accent", 1.8)
            run = min(1.0, max(0.0, (t - .54) / .44))
            k.lines(x + 9, y + h - 7, (w - 18,), colour="edge", thick=3)
            k.lines(x + 9, y + h - 7, ((w - 18) * (.02 + .6 * run),), colour="accent", thick=3)
            if t < .56 or t >= 1:
                k.play(x + w / 2, y + h * .44, 22 * opened)
    k.p.restore()
    there, off = ease(t, .06, .24), ease(t, .6, .78)
    k.pointer(206 - 68 * there + 128 * off, 112 - 74 * there + 62 * off, ease(t, .24, .38))


def _clips(k: Ink, t: float):
    """The key is pressed in the game; the clip comes into its tab, in front of those there."""
    k.screen(18, 10, 118, 70)
    k.keys(77, 90, k.pressed, ease(t, .16, .22) - ease(t, .3, .38), 116, 32)
    k.box(168, 10, 154, 116, "card", "edge", 7)
    k.lines(178, 22, (26,), colour="dim", thick=3.4)          # the tabs, theirs is open
    k.lines(218, 22, (24,), colour="head", thick=3.4)
    k.lines(256, 22, (32,), colour="dim", thick=3.4)
    k.lines(169, 31, (152,), colour="hair", thick=1.2)
    k.lines(218, 31, (24,), colour="accent", thick=2.4)
    room = ease(t, .4, .58)
    spots = [(177, 40), (249, 40), (177, 83), (249, 83)]
    for i in range(3):
        x, y, w, h = _between((*spots[i], 64, 36), (*spots[i + 1], 64, 36), room)
        if i == 1:                                            # into the next row: it goes at one end and comes at the other
            x, y = spots[2] if room > .5 else spots[1]
        with k.layer(abs(2 * room - 1) if i == 1 else 1):
            _shot(k, x, y, w, h, i + 2)
    flash = ease(t, .2, .26) - ease(t, .28, .4)
    if flash > 0:
        k.box(18, 10, 118, 70, None, "accent", 7, 1 + 2 * flash)
    come = ease(t, .34, .62)
    if come:
        x, y, w, h = _between((36, 22, 82, 46), (177, 40, 64, 36), come)
        with k.layer(min(1.0, come * 3)):
            _shot(k, x, y, w, h, 0, "accent", 1.8)
            k.play(x + w / 2, y + h / 2, 15)


def _keep(k: Ink, t: float):
    """The room is full: the oldest rounds go, the one with a star stays."""
    star, wide = ease(t, .2, .28), 60
    goes = {0: (ease(t, .4, .52), ease(t, .52, .6)), 2: (ease(t, .7, .82), ease(t, .82, .9))}      # it goes, the others move up
    k.p.save()
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(16, 8, 308, 86), 7, 7)
    k.p.setClipPath(clip, Qt.IntersectClip)
    for i in range(7):
        x = 24 + (wide + 8) * (i - sum(up for j, (_gone, up) in goes.items() if j < i))
        if i in goes:
            gone = goes[i][0]
            with k.layer(1 - gone):
                _shot(k, x, 28, wide, 42, i)
                k.lines(x + 4, 80, (30 - i * 5 % 13,), colour="dim", thick=2.6)
            sign = ease(gone, 0, .3) * (1 - goes[i][1])
            if sign > 0:
                with k.layer(sign):
                    k.glyph("trash", x + wide / 2 - 11, 38, 22, "head")
            continue
        _shot(k, x, 28, wide, 42, i, "accent" if i == 1 and star else "edge", 1.8 if i == 1 and star else 1.2)
        k.lines(x + 4, 80, (30 - i * 5 % 13,), colour="dim", thick=2.6)
        if i == 1 and star:
            with k.layer(star, grow=1 + 1.2 * star * (1 - ease(t, .28, .4)), at=(x + wide - 11, 39)):
                k.glyph("star", x + wide - 19, 31, 16, "accent")
    k.p.restore()
    full = .82 + .14 * (ease(t, .26, .4) - goes[0][0] + ease(t, .58, .7) - goes[2][0])
    k.box(24, 104, 292, 14, "field", "edge", 5)
    k.box(26, 106, 288 * full, 10, "accent" if full > .9 else "soft", None, 3)
    if t < .5:
        there, off = ease(t, .04, .17), ease(t, .32, .46)
        k.pointer(178 - 42 * there + 60 * off, 118 - 78 * there + 70 * off, ease(t, .17, .3))


SCENES = {"detect": (3.4, _detect), "elements": (2.8, _elements), "streak": (3.0, _streak), "maps": (4.0, _maps),     # name ->
          "mark": (3.6, _mark), "share": (3.8, _share), "search": (3.2, _search),                             # (seconds, drawing)
          "arrange": (3.4, _arrange), "size": (4.4, _size), "own": (3.6, _own), "presets": (4.0, _presets),   # the chapters
          "find": (3.8, _find), "note": (3.8, _note), "style": (3.8, _style),
          "details": (3.6, _details), "filter": (3.2, _filter), "match": (3.6, _match),
          "source": (4.4, _source), "rounds": (3.8, _rounds), "clips": (3.6, _clips), "keep": (4.4, _keep),
          "cut": (4.4, _cut), "insert": (4.0, _insert), "watch": (4.2, _watch), "more": (4.0, _more_page),    # the clip editor
          "export": (4.2, _export), **PAGE_SCENES}


class Picture(QWidget):
    """One of SCENES: ``frame`` is how far it is (1 = its last picture, what stays). Opaque, so a new frame draws this area
    alone and nothing of the page behind the layer."""

    def __init__(self, parent):
        super().__init__(parent)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.name, self.frame, self.finished = "", 1.0, False
        self.pressed = ()
        self._since = 0.0
        self._clock = QTimer(self)
        self._clock.setTimerType(Qt.PreciseTimer)
        self._clock.setInterval(FRAME_MS)
        self._clock.timeout.connect(self._next)

    def show_scene(self, name: str, pressed=()):
        """``pressed``: the names of the keys it is about."""
        self._clock.stop()
        self.pressed = tuple(pressed)
        self.name, self.frame, self.finished = name if name in SCENES else "", 1.0, False
        self.update()

    def playing(self) -> bool:
        return self._clock.isActive()

    def play(self, on: bool):
        """Play it (from its beginning) or show its last frame – after ``RUNS`` runs it does not play again."""
        if on and not self.finished and self.name:
            if not self._clock.isActive():
                self._since, self.frame = time.perf_counter(), 0.0
                self._clock.start()
                self.update()
        elif self._clock.isActive() or self.frame != 1.0:
            self._clock.stop()
            self.frame = 1.0
            self.update()

    def _next(self):
        seconds = SCENES[self.name][0]
        run, at = divmod(time.perf_counter() - self._since, seconds + REST_S)
        if run >= RUNS - 1 and at >= seconds or run >= RUNS:
            self.finished = True
            self.play(False)
            return
        frame = min(1.0, at / seconds)
        if frame != self.frame:                               # at rest between two runs: nothing to draw
            self.frame = frame
            self.update()

    def paintEvent(self, _e):
        dark = qt_theme.current_dark()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        c = qt_theme.colours(dark)
        p.fillRect(self.rect(), QColor(c["card"]))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["field"] if c["field"] != c["card"] else c["bg"]))
        p.drawRoundedRect(self.rect(), qt_theme.RADIUS["l"], qt_theme.RADIUS["l"])
        if self.name:
            s = min(self.width() / PIC_W, self.height() / PIC_H)
            p.translate((self.width() - PIC_W * s) / 2, (self.height() - PIC_H * s) / 2)
            p.scale(s, s)
            try:
                SCENES[self.name][1](Ink(p, dark, self.devicePixelRatioF(), self.pressed), self.frame)
            except Exception:                                 # a broken picture: an empty area, the words stay
                log.exception("Einführung: Bild %s", self.name)
                self.name = ""
                self._clock.stop()
        p.end()


class Dots(QWidget):
    """How far one is: a point per station, the present one long."""
    POINT, LONG, SPACE = 6, 18, 6                             # px at 100 %

    def __init__(self, parent):
        super().__init__(parent)
        self.at, self.total = 0, 1

    def show_step(self, at: int, total: int):
        self.at, self.total = at, total
        self.setAccessibleName(_("Schritt {n} von {total}", n=at + 1, total=total))
        self.update()

    def width_wanted(self) -> int:
        z = qt_theme.current_zoom()
        return round(((self.total - 1) * (self.POINT + self.SPACE) + self.LONG) * z)

    def paintEvent(self, _e):
        c = qt_theme.colours(qt_theme.current_dark())
        z = qt_theme.current_zoom()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        x, d = 0.0, self.POINT * z
        for i in range(self.total):
            w = (self.LONG if i == self.at else self.POINT) * z
            p.setBrush(QColor(c["accent"] if i == self.at else c["handle"]))
            p.drawRoundedRect(QRectF(x, (self.height() - d) / 2, w, d), d / 2, d / 2)
            x += w + self.SPACE * z
        p.end()


# ================================================================== the layer
class TourLayer(QWidget):
    """Over the whole content of the window ``win``; ``post`` = the window's post: ("tour", (what, chapter id, station
    id)) with what = "at", "skipped", "done" or "broken". What is the main window's own – its pages, tabs and navigation – is
    in the methods under "the window below": another window has others there (``EditorTour``)."""

    def __init__(self, win, parent, post):
        super().__init__(parent)
        self.win, self._post = win, post
        self.setObjectName("tour")
        self.walk = None                      # tour.Walk while it runs
        self.motion = lambda: True            # app_tour: "Weniger Bewegung" (asked again for every station)
        self.model_key = lambda _name: ""     # app_tour: the App's attribute -> the key its widget has on the page
        self.fact = lambda _name: ""          # app_tour: a field of a station's words
        self.keys = lambda _name: ()          # app_tour: the keys a station's picture shows
        self._in_front = self._waiting = False      # DBD is; a question of the program is open
        self._moving = False                  # a page is opened by the tour itself
        self._return_to = None                # the widget that gets the focus back
        self._start, self._places, self._bars = "", {}, {}      # what is put back at the end
        self._watched = []                    # the target and what it lies in: told when one of them moves
        self._logged = set()                  # stations whose target was missing (once in the log)
        self._scrolls = 0
        self.place = None                     # tour.Place now
        self._hole, self._shade = None, 1.0   # as drawn, on the way to ``place``
        self._from = (QPoint(), None, 1.0)
        self._glide_due = False

        self.card = QFrame(self)
        self.card.setObjectName("tourcard")
        self.picture = Picture(self.card)
        self.title = _label("", "h1", wrap=True)
        self.title.setParent(self.card)
        self.text = _label("", wrap=True)
        self.text.setObjectName("tourtext")
        self.text.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.scroll = QScrollArea(self.card)
        self.scroll.setObjectName("tourscroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setWidget(self.text)
        self.dots = Dots(self.card)
        self.back, self.next, self.skip = (QPushButton(self.card) for _i in range(3))
        self.back.setText(_("Zurück"))
        self.back.setProperty("class", "quiet")
        self.back.setToolTip(_("Eine Station zurück (Pfeil nach links)."))
        self.next.setObjectName("primary")
        self.next.setToolTip(_("Weiter (Eingabe oder Pfeil nach rechts)."))
        self.skip.setText(_("Überspringen"))
        self.skip.setObjectName("tourskip")
        self.skip.setToolTip(_("Beendet die Einführung (Esc)."))
        self.back.clicked.connect(lambda: self.go(-1))
        self.next.clicked.connect(lambda: self.go(1))
        self.skip.clicked.connect(lambda: self.end("skipped"))
        self._stops = (self.next, self.skip, self.back, self.scroll)          # Tab goes round in these
        for w in self._stops:
            w.installEventFilter(self)
        self.scroll.setFocusPolicy(Qt.TabFocus)

        self._anim = QVariantAnimation(self)
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(self._glide)
        self._soon_timer, self._miss_timer = QTimer(self), QTimer(self)
        for timer, ms, fn in ((self._soon_timer, 0, self._replace), (self._miss_timer, MISS_MS, self._missed)):
            timer.setSingleShot(True)
            timer.setInterval(ms)
            timer.timeout.connect(fn)
        parent.installEventFilter(self)
        self.hide()

    # ------------------------------------------------------------------ begin, on, end
    def running(self) -> bool:
        return self.walk is not None

    def begin(self, chapter, at: str = "") -> bool:
        """Show ``chapter`` from its station ``at`` on. False: not now (another one, or something that goes first)."""
        win = self.win
        if self.walk is not None or not self._free():
            return False
        walk = tour.Walk(chapter, at, self.fact)
        if not walk.total:
            return False
        self._return_to = win.focusWidget()
        self._start, self._places, self._bars = self._page_now(), {}, {}
        self._logged.clear()
        self.place = self._hole = None
        self._shade = 0.0
        self._hold()
        self.walk = walk
        QApplication.instance().focusChanged.connect(self._focus_moved)
        win.installEventFilter(self)
        if win.windowHandle() is not None:
            win.windowHandle().installEventFilter(self)       # its Expose events: covered or not
        self._guarded(self._station)
        return self.walk is not None

    def go(self, step: int):
        """The next station (1; at the last one: done) or the one before (-1)."""
        if self.walk is None or self._waiting:
            return
        if self.walk.go(step):
            self._guarded(self._station)
        elif step > 0:
            self.end("done")

    def end(self, how: str = "skipped", stay: bool = False):
        """Close the layer: tabs and scroll bars as they were, the page of the beginning again (``stay``: somebody else
        opened another one), the focus where it was. Every step for itself – an error in one never keeps the layer."""
        walk, self.walk = self.walk, None
        if walk is None:
            return

        def stop():
            for t in (self._soon_timer, self._miss_timer, self._anim):
                t.stop()
            self.picture.play(False)

        def quiet():
            QApplication.instance().focusChanged.disconnect(self._focus_moved)
            self.win.removeEventFilter(self)
            if self.win.windowHandle() is not None:
                self.win.windowHandle().removeEventFilter(self)
            self._watch(())

        def page():
            self._moving = True
            try:
                self._put_back(stay)
            finally:
                self._moving = False

        def bars():
            for bar, value in self._bars.items():
                with contextlib.suppress(RuntimeError):       # its page is gone meanwhile
                    bar.setValue(value)

        for part in (stop, self.hide, quiet, page, bars, lambda: self._give_focus_back(stay)):
            try:
                part()
            except Exception:
                log.exception("Einführung: Schliessen")
        self._places, self._bars, self._return_to = {}, {}, None
        self._post("tour", (how, walk.chapter.id, walk.station.id))

    def page_left(self):
        """Another page is opened (MainWindow._page_changed, show_setup) – not by the tour: it gives way."""
        if self.walk is not None and not self._moving:
            self.end("skipped", stay=True)

    def _guarded(self, fn):
        """An error in the introduction closes the introduction, nothing else."""
        try:
            fn()
        except Exception:
            log.exception(_("Einführung geschlossen: Fehler an der Station {name}",
                            name=self.walk.station.id if self.walk else "–"))
            self.end("broken")

    def _give_focus_back(self, stay: bool):
        w, now = self._return_to, self.win.focusWidget()
        with contextlib.suppress(RuntimeError):               # the widget is gone meanwhile
            if w is not None and not stay and w.isVisible() and w.isEnabled():
                w.setFocus(Qt.OtherFocusReason)
                return
        if now is not None:                                   # where Qt put it when the layer went: nobody chose that
            now.clearFocus()

    # ------------------------------------------------------------------ the window below
    def _free(self) -> bool:
        """Nothing is open there that goes first."""
        return self.win.current_key() != "setup" and not self.win.palette.isVisible() and self.win.news.release is None

    def _page_now(self) -> str:
        return self.win.current_key()

    def _hold(self):
        """Before the first station: what the window has to keep still."""
        self.win.hold_places()

    def _put_back(self, stay: bool):
        """The window as it was at the beginning; ``stay``: on the page somebody opened meanwhile."""
        self.win.release_places(self._places.values(), "" if stay else self._start)

    def _show_page(self, page: str):
        """Open ``page`` ("": the one on display stays) – its tabs are noted before any is opened."""
        if page and page != self._page_now():
            self._moving = True
            try:
                self.win.show_page(page)
            finally:
                self._moving = False
        self._places.setdefault(self._page_now(), self.win._place())

    def _page_widget(self, page: str):
        """The page a target will come up on."""
        return self.win._page(page)

    # ------------------------------------------------------------------ a station
    def _station(self):
        s, walk = self.walk.station, self.walk
        self._show_page(s.page)
        facts = {k: self.fact(k) for k in s.facts}
        title, words = _(s.title, **facts), _(s.text, **facts).strip()
        self.title.setText(title)
        self.text.setText(words)
        if walk.step:
            self.dots.show_step(*walk.step)
        self.next.setFocus(Qt.OtherFocusReason)               # first: a button that goes hands the focus to anyone
        self.back.setVisible(not walk.first)
        self.next.setText(_("Fertig") if walk.last else _(s.go_on) if s.go_on else _("Weiter"))
        self.skip.setVisible(not walk.last)
        self.scroll.verticalScrollBar().setValue(0)
        self.picture.show_scene(s.picture, self.keys(s.keys) if s.keys else ())
        self.card.setAccessibleName(title)
        self.card.setAccessibleDescription(words)
        self.next.setAccessibleDescription(f"{title}. {words}")
        self._scrolls = 0
        self._miss_timer.stop()
        self._glide_due = True
        self._put_on_top()
        self._replace()
        if self.walk is None:
            return
        self._soon()                                          # the page is laid out now
        if QAccessible.isActive():
            QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(
                self.card, ". ".join((*([self.dots.accessibleName()] if walk.step else []), title, words))))
        self._post("tour", ("at", walk.chapter.id, s.id))

    def _put_on_top(self):
        self.show()
        self.raise_()

    def _spot(self, s):
        """(widget, function -> its QRect) a station points at – the first of its targets that is on display."""
        if s.tab:
            self._find("tab", s.tab, s.page or self._page_now())
        for kind, name in s.targets:
            found = self._find(kind, name, s.page or self._page_now())
            if found is not None:
                return found
        return None

    def _find(self, kind, name, page):
        win = self.win
        if kind == "nav" and name not in tour.NAV_SPOTS:
            item = win.nav.item(win._nav_row(name))
            if item is None or item.isHidden():
                return None
            win.nav.scrollToItem(item)
            return win.nav.viewport(), lambda: win.nav.row_rect(item)
        if kind == "nav":
            w = {"search": win.search_btn if win.search.isHidden() else win.search, "status": win.status_btn, "help": win.nav_foot.help_btn,
                 "log": win.nav_foot if win.nav_foot.log_btn.isHidden() else win.nav_foot.log_btn}[name]
        elif kind == "part":
            shown = win._page(page)
            holder = getattr(shown, "editor", None) or getattr(shown, "areas", None) or shown      # overlay, settings, the page itself
            w = getattr(holder, "part", lambda _name: None)(name)
        else:
            form = win._form(page)
            ctl = form.controls.get(name if kind == "key" else self.model_key(name)) if form is not None else None
            w = None if ctl is None else ctl[2] if ctl[0] == "tab" else ctl[1]
        if w is None:
            return None
        self._open(w)
        if not w.isVisibleTo(self.parent()):
            return None
        if kind == "tile":
            return self._tile_of(getattr(w, "content", None))
        bar, at = self._title_of(w) if kind == "tab" else (None, 0)
        return (bar, lambda: bar.tabRect(at)) if bar is not None else (w, w.rect)

    @staticmethod
    def _tile_of(gallery):
        """The first tile of ``gallery`` (qt_gallery) that is on display; None: there is none."""
        if gallery is None:
            return None
        view = gallery.viewport()

        def rect():
            spots = (gallery.visualItemRect(gallery.item(i)) for i in range(gallery.count()))
            return next((r for r in spots if r.isValid() and view.rect().contains(r.center())), QRect())
        return (view, rect) if rect().isValid() else None

    @staticmethod
    def _title_of(w):
        """(row of tabs, which one) of the tab ``w`` is in; (None, 0): it stands without a row."""
        tabs = w.parentWidget()
        while tabs is not None and not isinstance(tabs, QTabWidget):
            tabs = tabs.parentWidget()
        if tabs is None or not tabs.tabBar().isVisibleTo(tabs):
            return None, 0
        return tabs.tabBar(), next(i for i in range(tabs.count()) if tabs.widget(i) is w or tabs.widget(i).isAncestorOf(w))

    def _open(self, w):
        """The tabs and folds above ``w``, the filter of the settings – like the search does (MainWindow.reveal)."""
        from .qt_window import _open_tabs
        if w.isVisibleTo(self.parent()):
            return
        self._moving = True
        try:
            areas = getattr(self.win.forms.get("settings"), "areas", None)
            if areas is not None and areas.isAncestorOf(w):
                areas.reach(w)
            _open_tabs(w)
        finally:
            self._moving = False

    def _narrow(self) -> bool:
        from .qt_window import NAV_COMPACT_BELOW
        return self.parent().width() < NAV_COMPACT_BELOW

    def _scroll_to(self, w, rect):
        """The target into sight; a narrow window: to the top, the card stands at the lower edge."""
        room, p = round(SCROLL_ROOM * qt_theme.current_zoom()), w.parentWidget()
        while p is not None and p is not self.parent():
            if isinstance(p, QScrollArea) and p.widget() is not None and p.widget().isAncestorOf(w):
                view, bar = p.viewport().height(), p.verticalScrollBar()
                y, h = w.mapTo(p.viewport(), rect.topLeft()).y(), rect.height()
                if self._narrow() or h + 2 * room > view:
                    move = y - min(room, max(0, y + bar.value()))
                else:
                    move = min(0, y - room) + max(0, y + h + room - view)
                if move and bar.maximum() > 0:
                    self._bars.setdefault(bar, bar.value())
                    bar.setValue(bar.value() + move)
            p = p.parentWidget()

    def _shown(self, w, rect):
        """The part of ``rect`` (in ``w``) that can be seen, in this layer; None: nothing."""
        top = self.parent()
        out = QRect(w.mapTo(top, rect.topLeft()), rect.size())
        while w is not None and w is not top:
            out = out.intersected(QRect(w.mapTo(top, QPoint(0, 0)), w.size()))
            w = w.parentWidget()
        return (out.x(), out.y(), out.width(), out.height()) if out.width() > 3 and out.height() > 3 else None

    # ------------------------------------------------------------------ place
    def _soon(self):
        """Measured again once Qt is through with what just changed."""
        if self.walk is not None and not self._soon_timer.isActive():
            self._soon_timer.start()

    def _replace(self):
        if self.walk is not None:
            self._guarded(self._measure)

    def _measure(self):
        s, top = self.walk.station, self.parent()
        self.setGeometry(0, 0, top.width(), top.height())
        spot, seen = self._spot(s), None
        if spot is not None:
            self._watch(spot[0])
            if self._scrolls < 12:                            # a page that answers a scroll with another size: not for ever
                self._scrolls += 1
                self._scroll_to(spot[0], spot[1]())
            seen = self._shown(spot[0], spot[1]())
        elif s.targets:
            self._watch(self._page_widget(s.page or self._page_now()))
        if s.targets and seen is None:
            if s.id not in self._logged and not self._miss_timer.isActive():
                self._miss_timer.start()
        else:
            self._miss_timer.stop()
        place = tour.arrange((top.width(), top.height()), seen, self._need, qt_theme.current_zoom(), self._narrow(),
                             bool(self.picture.name))
        self._move_to(place)
        self._motion_check()

    def _missed(self):
        """Still nothing to point at: the card stands in the middle, the log says so once."""
        if self.walk is not None and self.walk.station.id not in self._logged:
            self._logged.add(self.walk.station.id)
            log.warning(_("Einführung: Ziel der Station {name} nicht gefunden – die Karte steht in der Mitte.",
                          name=self.walk.station.id))

    def _watch(self, w):
        """Told when ``w`` or something it lies in moves, changes its size or goes."""
        chain = []
        while w and w is not self.parent():
            chain.append(w)
            w = w.parentWidget()
        if chain == self._watched:
            return
        for old in self._watched:
            with contextlib.suppress(RuntimeError):
                old.removeEventFilter(self)
        self._watched = chain
        for new in chain:
            new.installEventFilter(self)

    # ---- the card: one function measures and places its parts
    def _parts(self, w: int, pic: bool, docked: bool, h: int | None = None):
        """(least, wanted) height of a card ``w`` px wide; with ``h`` its parts are put there."""
        z = qt_theme.current_zoom()
        px = lambda v: round(v * z)                                                   # noqa: E731
        left, top, right, foot = (px(v) for v in EDGE)
        inner = w - left - right
        for part in (self.title, self.text, self.back, self.next, self.skip):
            part.ensurePolished()
        more = not self.skip.isHidden()
        size = {b: b.sizeHint() for b in (self.back, self.next, self.skip)}
        least_w = max(px(84), size[self.next].width())
        bh = max(s.height() for b, s in size.items() if b is not self.skip)
        dots = self.dots.width_wanted() if self.walk is not None and self.walk.step else 0
        pair = (0 if self.back.isHidden() else size[self.back].width() + px(8)) + least_w
        one_line = docked and (size[self.skip].width() + px(8) if more else 0) + dots + px(16) + pair <= inner
        beside = pic and docked and inner >= px(480)
        pw = px(PIC_BESIDE) if beside else inner
        ph = round(pw * PIC_H / PIC_W) if pic else 0
        x, tw = (left + pw + px(16), inner - pw - px(16)) if beside else (left, inner)
        head = 0 if beside or not pic else ph + px(14)
        title_h, text_h = self.title.heightForWidth(tw), self.text.heightForWidth(tw)
        line = self.text.fontMetrics().lineSpacing()
        words = title_h + px(6) + text_h
        below = px(16) + bh + (0 if one_line or not more else px(4) + size[self.skip].height()) + foot
        wanted = top + head + (max(words, ph) if beside else words) + below
        least = top + head + max(title_h + px(6) + min(text_h, 3 * line), ph if beside else 0) + below
        if h is None:
            return least, wanted
        self.picture.setVisible(pic)
        if pic:
            self.picture.setGeometry(left, top, pw, ph)
        y = top + head
        self.title.setGeometry(x, y, tw, title_h)
        y += title_h + px(6)
        self.scroll.setGeometry(x, y, tw, max(line, h - below - y))
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff if h - below - y >= text_h else Qt.ScrollBarAsNeeded)
        y = h - below + px(16)
        self.next.setGeometry(w - right - least_w, y, least_w, bh)
        self.back.setGeometry(w - right - pair, y, size[self.back].width(), bh)
        at = left
        if more and one_line:                                 # its words, not its edge, below the picture
            self.skip.setGeometry(left - px(10), y, size[self.skip].width(), bh)
            at += size[self.skip].width()
        elif more:
            self.skip.setGeometry((w - size[self.skip].width()) // 2, y + bh + px(4), *size[self.skip].toTuple())
        self.dots.setVisible(0 < dots <= w - right - pair - at)
        self.dots.setGeometry(at, y, dots, bh)
        return least, wanted

    def _need(self, w, pic, docked):
        return self._parts(w, pic, docked)

    def _move_to(self, place):
        """The card and the cut-out at ``place`` – on the way to another station gliding there."""
        glide, self._glide_due = self._glide_due, False
        same = place == self.place
        self.place = place
        x, y, w, h = place.card
        if not same or glide:                                 # other words, another size
            self.card.resize(w, h)
            self._parts(w, place.picture, place.docked, h)
        if same and not glide:
            if self._anim.state() != QVariantAnimation.Running:
                self._glide(1.0)
            return
        running = self._anim.state() == QVariantAnimation.Running
        if (glide or running) and self._may_move():
            left = GLIDE_MS if not running else max(60, GLIDE_MS - self._anim.currentTime())
            first = self._shade == 0.0
            self._anim.stop()
            self._from = (QPoint(x, y) if first else self.card.pos(), self._hole, self._shade)
            self._anim.setDuration(left)
            self._anim.start()
            self._glide(0.0)
        else:
            self._anim.stop()
            self._glide(1.0)

    def _glide(self, t):
        """``t`` of the way from ``_from`` to ``place`` – the end is always drawn (t = 1)."""
        if self.place is None:
            return
        t = float(t)
        old_card, old_hole = self.card.geometry(), self._hole
        x, y = self.place.card[:2]
        hole = self.place.hole
        if t < 1.0:
            pos, was, shade = self._from
            x, y = round(pos.x() + (x - pos.x()) * t), round(pos.y() + (y - pos.y()) * t)
            if hole is not None:
                if was is None:                               # it opens around the target
                    was = (hole[0] - 18, hole[1] - 18, hole[2] + 36, hole[3] + 36)
                hole = tuple(round(a + (b - a) * t) for a, b in zip(was, hole))
            shade_now = shade + (1.0 - shade) * t
        else:
            shade_now = 1.0
        full = shade_now != self._shade
        if (x, y) == (old_card.x(), old_card.y()) and hole == old_hole and not full:
            return
        self._hole, self._shade = hole, shade_now
        self.card.move(x, y)
        if full:
            self.update()
            return
        for r in (old_card, self.card.geometry()) + tuple(QRect(*q) for q in (old_hole, hole) if q):
            self.update(r.adjusted(-26, -26, 26, 26))         # with the shadow and the ring's glow

    # ------------------------------------------------------------------ the picture and what stops it
    def set_state(self, in_front: bool, waiting: bool):
        """The App's look 4×/s: DBD is in front; a question of the program is open (the tour waits below it). A target
        that is not there is looked for again: what shows it later need not tell this layer."""
        if self.walk is not None and self.walk.station.targets and self.place is not None and self.place.hole is None:
            self._soon()
        if self.walk is None or (in_front, waiting) == (self._in_front, self._waiting):
            self._in_front, self._waiting = in_front, waiting
            return
        answered = self._waiting and not waiting
        self._in_front, self._waiting = in_front, waiting
        if answered:
            self._take_focus()
        self._motion_check()

    def _window_now(self) -> tuple:
        """(active, minimised, some of it on the screen)"""
        handle = self.win.windowHandle()
        return self.win.isActiveWindow(), self.win.isMinimized(), handle is not None and handle.isExposed()

    def _may_move(self) -> bool:
        active, minimised, exposed = self._window_now()
        return (self.walk is not None and self.isVisible() and active and not minimised and exposed
                and not self._in_front and not self._waiting and bool(self.motion()))

    def _motion_check(self):
        """Play the picture or let it stand: asked whenever one of the conditions may have changed – no timer looks."""
        may = self._may_move()
        if not may and self._anim.state() == QVariantAnimation.Running:
            self._anim.stop()
            self._glide(1.0)
        self.picture.play(may and self.place is not None and self.place.picture)

    # ------------------------------------------------------------------ keys, mouse, events
    def _take_focus(self):
        if self.walk is not None and not self._waiting and not self.isAncestorOf(self.win.focusWidget() or self.win):
            self.next.setFocus(Qt.OtherFocusReason)

    def _focus_moved(self, _old, new):
        """The page below may set the focus to one of its own (it was filled, a field appears): not while this is over it."""
        if self.walk is not None and new is not None and new.window() is self.win and not self.isAncestorOf(new):
            QTimer.singleShot(0, self, self._take_focus)

    def eventFilter(self, obj, e):
        kind = e.type()
        if self.walk is None or not shiboken6.isValid(self.win):      # the program ends in the middle of it
            return False
        if kind == QEvent.KeyPress and obj in self._stops:
            return self._key(obj, e)
        if obj is self.parent() and kind == QEvent.Resize:
            self._replace()
        elif obj is self.win or obj is self.win.windowHandle():
            if kind in (QEvent.WindowActivate, QEvent.WindowDeactivate, QEvent.ActivationChange, QEvent.WindowStateChange,
                        QEvent.Show, QEvent.Hide, QEvent.Expose):
                self._motion_check()
                if kind == QEvent.WindowActivate:
                    self._take_focus()
        elif kind in (QEvent.Resize, QEvent.Move, QEvent.Show, QEvent.Hide, QEvent.LayoutRequest) and obj in self._watched:
            self._soon()
        return False

    def _key(self, obj, e) -> bool:
        key, bar = e.key(), self.scroll.verticalScrollBar()
        if e.modifiers() & (Qt.ControlModifier | Qt.AltModifier | Qt.MetaModifier):
            return False                                      # the window's own keys
        if key == Qt.Key_Escape:
            self.end("skipped")
        elif key in (Qt.Key_Left, Qt.Key_Right):
            if not e.isAutoRepeat():
                self.go(1 if key == Qt.Key_Right else -1)
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            if not e.isAutoRepeat():
                (obj if isinstance(obj, QPushButton) else self.next).click()
        elif key in (Qt.Key_Up, Qt.Key_Down, Qt.Key_PageUp, Qt.Key_PageDown):
            step = bar.pageStep() if key in (Qt.Key_PageUp, Qt.Key_PageDown) else self.text.fontMetrics().lineSpacing()
            bar.setValue(bar.value() + (step if key in (Qt.Key_Down, Qt.Key_PageDown) else -step))
        elif key in (Qt.Key_Tab, Qt.Key_Backtab):
            stops = [w for w in self._stops if not w.isHidden() and w.isEnabled() and (w is not self.scroll or bar.maximum() > 0)]
            at = stops.index(obj) if obj in stops else 0
            stops[(at + (1 if key == Qt.Key_Tab else -1)) % len(stops)].setFocus(
                Qt.TabFocusReason if key == Qt.Key_Tab else Qt.BacktabFocusReason)
        elif key == Qt.Key_Space and isinstance(obj, QPushButton):
            return False
        return True

    def event(self, e):
        """Nothing reaches the page below: every click, wheel and drop ends here – but Windows' own Alt+F4."""
        if e.type() == QEvent.KeyPress and e.key() == Qt.Key_F4 and e.modifiers() & Qt.AltModifier:
            e.ignore()
            return False
        if e.type() in (QEvent.MouseButtonPress, QEvent.MouseButtonRelease, QEvent.MouseButtonDblClick, QEvent.Wheel,
                        QEvent.ContextMenu, QEvent.KeyPress, QEvent.KeyRelease, QEvent.DragEnter, QEvent.Drop):
            e.accept()
            return True
        return super().event(e)

    # ------------------------------------------------------------------ look
    def look_changed(self):
        """Another theme or text size (MainWindow.apply_theme)."""
        if self.walk is not None:
            self.place = None                                 # the words are measured again, whatever the place
            self._replace()
            self._soon()
            self.update()

    def paintEvent(self, _e):
        dark = qt_theme.current_dark()
        c = qt_theme.colours(dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        shade = QPainterPath()
        shade.addRect(QRectF(self.rect()))
        r = qt_theme.RADIUS["xl"]
        hole = QRectF(*self._hole) if self._hole else None
        if hole is not None:
            cut = QPainterPath()
            cut.addRoundedRect(hole, r, r)
            shade = shade.subtracted(cut)
        p.fillPath(shade, QColor(0, 0, 0, round(DIM[dark] * self._shade)))
        p.setBrush(Qt.NoBrush)
        if hole is not None:                                  # the ring around the target, with a soft light
            for width, alpha in ((14, 14), (9, 26), (5, 46), (2, 255)):
                col = QColor(c["accent"])
                col.setAlpha(round(alpha * self._shade))
                p.setPen(QPen(col, width))
                p.drawRoundedRect(hole, r, r)
        p.setPen(Qt.NoPen)
        card = QRectF(self.card.geometry())
        over = hole is not None and hole.intersects(card)     # it lies on what it explains: a darker one parts the two
        for i in range(8):                                    # the card's shadow, a little lower than the card
            p.setBrush(QColor(0, 0, 0, 34 if over else 9))
            grow = 2 + i * 2.6
            p.drawRoundedRect(card.adjusted(-grow, 4 - grow, grow, 4 + grow), r + grow, r + grow)
        p.end()


class EditorTour(TourLayer):
    """The layer over the big clip editor (qt_editor.EditorWindow). Its pages are those of the column on the right. No key
    reaches the editor while it runs – its cut, its playback, its files –, and what it opens it closes again."""

    def _free(self) -> bool:
        return self.win.tour_may()

    def _page_now(self) -> str:
        return self.win.page

    def _hold(self):
        win = self.win
        self.setStyleSheet(qt_theme.stylesheet(qt_theme.current_dark(), qt_theme.current_zoom()))      # not the editor's own
        win.shuttle_stop()                                    # like K: the picture of the playhead stays
        if win._fullscreen is not None:                       # only the picture is there: nothing to point at
            win.toggle_fullscreen()
        self._back, self._scrolled = win._back, win.insp_area.verticalScrollBar().value()
        self._cuts = [s for s in win.findChildren(QShortcut) if s.isEnabled()]
        for s in self._cuts:
            s.setEnabled(False)

    def _put_back(self, stay: bool):
        for s in self._cuts:
            s.setEnabled(True)
        self._cuts = []
        win = self.win
        if win.page != self._start:
            win.set_page(self._start, self._back)
            win.insp_area.widget().layout().activate()        # its height now, else the bar has no room yet
            QApplication.sendPostedEvents(win.insp_area.widget(), QEvent.LayoutRequest)
            win.insp_area.verticalScrollBar().setValue(self._scrolled)
        win._layout_changed()                                 # nothing of it was remembered meanwhile (_layout_save)

    def _give_focus_back(self, stay: bool):
        super()._give_focus_back(stay)
        if self.win.focusWidget() is None:                    # the keys belong to the editor, not to nobody
            self.win.setFocus()

    def _show_page(self, page: str):
        """„Mehr“ in the column – not while it is folded away or shows a tool in use, which would end with its page."""
        win = self.win
        if page and page != win.page and win.insp_btn.isChecked() and win.mode == "select" and win._zoom_edit is None:
            win.set_page(page)

    def _page_widget(self, page: str):
        return None

    def _find(self, kind, name, page):
        return self.win.tour_part(name)

    def _narrow(self) -> bool:
        from .qt_window import NAV_COMPACT_BELOW
        return self.parent().width() < NAV_COMPACT_BELOW * qt_theme.current_zoom()       # at 100 % it never is (MIN_W)

    def eventFilter(self, obj, e):
        if self.walk is not None and e.type() == QEvent.KeyPress and shiboken6.isValid(self.win) and obj is self.win:
            if e.key() == Qt.Key_F4 and e.modifiers() & Qt.AltModifier:
                return False
            self._key(self.next, e)                           # sent to the window while nothing has the focus
            return True
        return super().eventFilter(obj, e)


# ================================================================== the question in the corner
class ChapterCard(QFrame):
    """"Overlay kurz vorstellen?" in the lower right corner of a page opened for the first time (tour.offer): nobody has to
    answer it, it takes no focus, the page stays usable and another page ends it. ``post``: ("chapter", (id, "show" /
    "later" / "never"))."""
    TEXT = N_("Das Wichtigste dieser Seite in einer Minute. Später findest du das auch unter „Hilfe“.")
    LATER = N_("Fragt auf dieser Seite nicht noch einmal. Unter „Hilfe“ findest du die Einführung.")
    NEVER = N_("Fragt auf keiner Seite mehr. Unter „Hilfe“ findest du alle Einführungen.")
    WIDTH, LOW = 420, 800                                     # px at 100 %; in a lower page only the question, not the words below it
    SETTLE_S = 0.5                                            # it came by itself: a click meant for what was there is not for it

    def __init__(self, win, parent, post):
        super().__init__(parent)
        self.setObjectName("tourask")
        self._win, self._post, self._since = win, post, 0.0
        shadow = QGraphicsDropShadowEffect(self)              # it lies on the page, whose cards have the same colour
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)
        self.chapter = None                                   # the id asked about
        self.sign, self.title, self.text = QLabel(), _label("", "h2", wrap=True), _label("", "dim", wrap=True)
        self.yes, self.later, self.never = (QPushButton(t) for t in (_("Zeigen"), _("Nicht jetzt"), _("Nie mehr fragen")))
        self.yes.setObjectName("primary")
        self.later.setProperty("class", "quiet")
        self.never.setObjectName("tourskip")
        for b, tip, answer in ((self.yes, _("Startet die Einführung."), "show"),
                               (self.later, _(self.LATER), "later"), (self.never, _(self.NEVER), "never")):
            b.setToolTip(tip)
            b.setFocusPolicy(Qt.TabFocus)                     # a click leaves the focus where it was
            b.clicked.connect(lambda _c=False, answer=answer: self._answer(answer))
        self._lay = lay = QHBoxLayout(self)
        words = QVBoxLayout()
        words.setSpacing(4)
        self._row = QWidget()
        row = FlowRow(self._row, spacing=6)
        for b in (self.yes, self.later, self.never):
            row.addWidget(b)
        for w in (self.title, self.text):
            words.addWidget(w)
        words.addSpacing(6)
        words.addWidget(self._row)
        lay.addWidget(self.sign, 0, Qt.AlignTop)
        lay.addLayout(words, 1)
        parent.installEventFilter(self)
        self._page().installEventFilter(self)
        self.hide()

    def _page(self) -> QWidget:
        """In the corner of this it stands."""
        return self._win.stack

    def ask(self, chapter):
        self.chapter, self._since = chapter.id, time.monotonic()
        self.title.setText(_("„{page}“ kurz vorstellen?", page=_(chapter.title)))
        self.text.setText(_(self.TEXT))
        self.setAccessibleName(self.title.text())
        self.setAccessibleDescription(self.text.text())
        self.show()
        self.look_changed()
        self.raise_()
        if QAccessible.isActive():                            # no focus comes here: it is said once
            QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(self, f"{self.title.text()} {self.text.text()}"))

    def close_card(self):
        """Without an answer: another page, DBD, a question of the program …"""
        self.chapter = None
        if self.isAncestorOf(self._win.focusWidget() or self._win):
            self._win.focusWidget().clearFocus()              # not to whatever comes next on the page
        self.hide()

    def _answer(self, what):
        chapter = self.chapter
        if chapter is not None and time.monotonic() - self._since >= self.SETTLE_S:
            self.close_card()
            self._post("chapter", (chapter, what))

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self._answer("later")
        else:
            super().keyPressEvent(e)

    def look_changed(self):
        """Another theme or text size (MainWindow.apply_theme)."""
        if self.chapter is None:
            return
        z, c = qt_theme.current_zoom(), qt_theme.colours(qt_theme.current_dark())
        self.sign.setPixmap(qt_icons.pixmap("play", c["accent"], qt_theme.icon_px(qt_theme.ICON["m"]), self.devicePixelRatioF() or 1.0))
        self._lay.setContentsMargins(*(round(v * z) for v in (16, 14, 16, 14)))
        self._lay.setSpacing(round(12 * z))
        self.graphicsEffect().setBlurRadius(round(32 * z))
        self.graphicsEffect().setColor(QColor(0, 0, 0, 200 if qt_theme.current_dark() else 90))
        self._place()

    def _place(self):
        """The lower right corner of the page, as high as its words need."""
        if self.chapter is None:
            return
        z, stack = qt_theme.current_zoom(), self._page()
        m = round(tour.MARGIN * z)
        at = stack.mapTo(self.parent(), QPoint(0, 0))
        w = min(round(self.WIDTH * z), stack.width() - 2 * m)
        self.text.setVisible(stack.height() >= self.LOW * z)
        for part in (self, self.title, self.text, self.yes, self.later, self.never):
            part.ensurePolished()
        self._lay.invalidate()
        h = self._lay.totalHeightForWidth(w)                  # with the border of the style sheet
        self.setGeometry(at.x() + stack.width() - m - w, at.y() + stack.height() - m - h, w, h)

    def eventFilter(self, _obj, e):
        if self.chapter is not None and e.type() in (QEvent.Resize, QEvent.Move):
            self._place()
        return False


class EditorCard(ChapterCard):
    """The question in the big clip editor, in the corner of its picture: no control lies there."""
    TEXT = N_("Das Wichtigste in einer Minute. Später findest du das auch unter „Tastenkürzel“ (Taste ?).")
    LATER = N_("Fragt im Editor nicht noch einmal. Unter „Tastenkürzel“ (Taste ?) findest du die Einführung.")
    NEVER = N_("Fragt nirgends mehr. Diese Einführung findest du unter „Tastenkürzel“ (Taste ?), alle anderen im Hauptfenster unter "
               "„Hilfe“.")

    def _page(self) -> QWidget:
        return self._win.preview

    def ask(self, chapter):
        self.setStyleSheet(qt_theme.stylesheet(qt_theme.current_dark(), qt_theme.current_zoom()))
        super().ask(chapter)


# ================================================================== "Hilfe"
# (what the App opens – App._help_open –, sign, name, what it is). Below the first: a button per chapter of a page
HELP = (("tour", "play", N_("Einführung starten"), N_("In rund zwei Minuten durch das Wichtigste.")),
        ("news", "spark", N_("Was ist neu"), N_("Die Neuerungen dieser Version und der früheren.")),
        ("match", "download", N_("Match-Daten einrichten"), N_("Für genaue Kills, Escapes und Bloodpoints.")),
        ("setup", "sliders", N_("Einrichtung nochmals starten"), N_("Sprache, Overlay, Hotkeys und mehr.")),
        ("manual", "file", N_("Handbuch"), N_("Alles im Einzelnen, auf GitHub im Browser.")),
        ("contact", "people", N_("Kontakt"), N_("Fragen, Fehler und Ideen.")))
# FSC-0081: with "Minimal" in the place of "match"
HELP_SCOPE = ("scope", "eye", N_("Umfang"), N_("Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten."))


class HelpPanel(QFrame):
    """What "Hilfe" opens beside the navigation: a line per way. A popup (Esc or a click elsewhere closes it), not modal;
    the arrow keys walk through it. ``post``: the window's – ("help", which)."""
    PER_ROW = 4

    def __init__(self, win, post):
        super().__init__(win, Qt.Popup | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setAttribute(Qt.WA_TranslucentBackground)        # the panel in it has round corners
        self.setAttribute(Qt.WA_NoMouseReplay)                # the click on "Hilfe" that closes it does not open it again
        self.setAccessibleName(_("Hilfe"))
        self._post, self.rows = post, {}
        z, c = qt_theme.current_zoom(), qt_theme.colours(qt_theme.current_dark())
        whole, panel = QVBoxLayout(self), QFrame()
        whole.setContentsMargins(0, 0, 0, 0)
        panel.setObjectName("helppanel")
        whole.addWidget(panel)
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(2)
        side = qt_theme.icon_px(qt_theme.ICON["m"])
        for key, sign, name, what in (HELP_SCOPE if h[0] == "match" and win.minimal else h for h in HELP):
            row = QPushButton()
            row.setObjectName("helprow")
            row.setCursor(Qt.PointingHandCursor)
            row.setAccessibleName(_(name))
            row.setAccessibleDescription(_(what))
            h = QHBoxLayout(row)
            h.setContentsMargins(round(10 * z), round(7 * z), round(14 * z), round(7 * z))
            h.setSpacing(round(12 * z))
            icon, words = QLabel(), QVBoxLayout()
            icon.setPixmap(qt_icons.pixmap(sign, c["accent"], side, self.devicePixelRatioF() or 1.0))
            words.setSpacing(1)
            title, note = _label(_(name)), _label(_(what), "dim")
            title.setObjectName("helpname")
            for label in (title, note):
                words.addWidget(label)
            h.addWidget(icon)
            h.addLayout(words, 1)
            for label in (icon, title, note):
                label.setAttribute(Qt.WA_TransparentForMouseEvents)
            row.clicked.connect(lambda _c=False, key=key: self._take(key))
            row.installEventFilter(self)
            self.rows[key] = row
            lay.addWidget(row)
            if key == "tour":
                lay.addWidget(self._chapters(round(10 * z) + side + round(12 * z), z))

    def _chapters(self, left, z) -> QWidget:
        """"Einzelne Seiten": what each page has of its own, in rows of ``PER_ROW`` below the introduction."""
        box = QWidget()
        h = QGridLayout(box)
        h.setContentsMargins(left, 0, round(14 * z), round(8 * z))
        h.setSpacing(round(6 * z))
        for i, c in enumerate(c for c in tour.CHAPTERS if c.page and self.parent().page_there(c.page)):
            b = self.rows["tour." + c.id] = QPushButton(_(c.title))
            b.setProperty("class", "quiet")
            b.setAccessibleName(_("Einführung: {page}", page=_(c.title)))
            b.setToolTip(_("Stellt die Seite „{page}“ kurz vor.", page=_(c.title)))
            b.clicked.connect(lambda _c=False, key="tour." + c.id: self._take(key))
            b.installEventFilter(self)
            h.addWidget(b, i // self.PER_ROW, i % self.PER_ROW)
        return box

    def open_at(self, button, beside: bool, by_key: bool):
        """Above ``button`` – ``beside``: right of it (the narrow navigation) –, all of it on the screen."""
        self.setStyleSheet(self.parent()._qss)
        for row in self.rows.values():                        # a button does not ask the layout in it for its size
            row.ensurePolished()
            if row.layout() is not None:
                row.setMinimumSize(row.layout().sizeHint())
        self.adjustSize()
        at = button.mapToGlobal(QPoint(button.width() + 6, button.height()) if beside else QPoint(0, -4))
        room = button.screen().availableGeometry()
        self.move(max(room.left(), min(at.x(), room.right() - self.width())),
                  max(room.top(), min(at.y(), room.bottom()) - self.height()))
        self.show()
        if by_key:
            self.rows[HELP[0][0]].setFocus(Qt.TabFocusReason)

    def _take(self, key):
        self.close()
        self._post("help", key)

    def _step(self, key) -> bool:
        rows = list(self.rows.values())
        at = next((i for i, r in enumerate(rows) if r.hasFocus()), None)
        if key in (Qt.Key_Down, Qt.Key_Up):
            step = 1 if key == Qt.Key_Down else -1
            rows[(at + step) % len(rows) if at is not None else 0 if step > 0 else -1].setFocus(Qt.TabFocusReason)
        elif key in (Qt.Key_Return, Qt.Key_Enter) and at is not None:
            rows[at].click()
        else:
            return False
        return True

    def eventFilter(self, _obj, e):
        return e.type() == QEvent.KeyPress and self._step(e.key())

    def keyPressEvent(self, e):
        if not self._step(e.key()):
            super().keyPressEvent(e)
