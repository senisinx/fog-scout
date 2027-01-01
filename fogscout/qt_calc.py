"""FSC-0125: what the calculator's page (draft "A") has beyond the parts in qt_boards: the card of the result with its sentence,
the areas above the shelf, the card "Vorschläge", the assumptions beside the shelf. Drawn from what app_calc hands over; a text
that changes with the numbers has a room of its own size, so nothing below it moves."""
from __future__ import annotations

import math
import re
import time

from PySide6.QtCore import QEvent, QPoint, QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QTextCharFormat, QTextLayout
from PySide6.QtWidgets import (QAbstractButton, QApplication, QComboBox, QFrame, QLabel, QPushButton, QSizePolicy, QToolTip,
                               QVBoxLayout, QWidget)

from . import qt_pages, qt_theme
from .i18n import _
from .qt_boards import PERK_BACK, _c, _font, _paint_thing, _track, px
from .qt_common import _label, _set, on_zoom, plain_tip
from .qt_layouts import _height, _Layout, _natural


def _growing(w: QWidget):
    policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
    policy.setHeightForWidth(True)
    w.setSizePolicy(policy)


def lines_for(font: QFont, letters: int, width: int, least: int = 1, most: int = 9) -> int:
    """How many lines a text of about that many letters takes in this width."""
    return max(least, min(most, -(-round(letters * QFontMetrics(font).averageCharWidth() * 1.08) // max(1, width))))


def draw_words(p, font: QFont, at: QPointF, width: int, most: int, words: tuple, colour: str, strong: str) -> bool:
    """(before, number, after) as one text, the number in its colour; what goes beyond ``most`` lines ends in "…". Whether
    all of it was shown."""
    text = "".join(words)
    spots = []
    for start, length, ink, bold in ((0, len(text), colour, False), (len(words[0]), len(words[1]), strong, True)):
        if length:
            spot, form = QTextLayout.FormatRange(), QTextCharFormat()
            spot.start, spot.length = start, length
            form.setForeground(QColor(ink))
            if bold:
                form.setFontWeight(QFont.DemiBold)
            spot.format = form
            spots.append(spot)
    lay, fm, y = QTextLayout(text, font), QFontMetrics(font), 0.0
    lay.setFormats(spots)
    lay.beginLayout()
    rest = -1
    for i in range(most):
        line = lay.createLine()
        if not line.isValid():
            break
        line.setLineWidth(max(1, width))
        line.setPosition(QPointF(0, y))
        y += line.height()
        if i == most - 1 and line.textStart() + line.textLength() < len(text):
            rest = line.textStart()
    lay.endLayout()
    if rest < 0:
        lay.draw(p, at)
        return True
    p.save()
    p.setClipRect(QRectF(at.x(), at.y(), width, y - fm.height()))
    lay.draw(p, at)
    p.restore()
    p.setFont(font)
    p.setPen(QColor(colour))
    p.drawText(QRectF(at.x(), at.y() + y - fm.height(), width, fm.height()), Qt.AlignLeft | Qt.AlignVCenter,
               fm.elidedText(text[rest:], Qt.ElideRight, width))
    return False


# ------------------------------------------------------------------ pointed at: the card of a thing
NUMBERS = re.compile(r"[+−-]?\d+(?:[.,/]\d+)*(?:\s?(?:%|m/s|c/s|s|m)(?!\w))?")      # what stands out in what a perk does


class TipCard(QWidget):
    """What a perk, an item or an add-on is, does and brings, shown while the mouse rests on it (the user: „das context fenster
    soll profesioneller aussehen. Evtl mehr Farben rein“): its picture in its colour, its numbers, what it changes in green or
    red, and the order in which the build counts as bars. It never takes the focus or a click; the words themselves are the
    tooltip and the description of the place (app_calc.Tip)."""

    WIDE, PAD = 380, 14
    _one = None

    def __init__(self):
        super().__init__(None, Qt.ToolTip | Qt.FramelessWindowHint | Qt.WindowTransparentForInput | Qt.WindowDoesNotAcceptFocus |
                         Qt.NoDropShadowWindowHint)
        self.setObjectName("calctip")
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.card, self._owner, self._rect, self._watched = None, None, None, ()

    @classmethod
    def show_at(cls, at: QPoint, card: dict, owner: QWidget, rect: QRect | None = None):
        """Beside the mouse at ``at`` for as long as it stays on ``owner`` (or on its part ``rect``)."""
        from shiboken6 import isValid
        if cls._one is None or not isValid(cls._one):
            cls._one = cls()
        cls._one._show(at, card, owner, rect)

    @classmethod
    def put_away(cls):
        from shiboken6 import isValid
        if cls._one is not None and isValid(cls._one):
            cls._one._away()

    def _show(self, at, card, owner, rect):
        if self.isVisible() and owner is self._owner and card is self.card:
            return
        self._away()
        QToolTip.hideText()
        self.card, self._owner, self._rect = card, owner, rect
        self.setFont(owner.font())
        self._watched = (owner, owner.window()) if owner.window() is not owner else (owner,)
        for w in self._watched:
            w.installEventFilter(self)
        size = QSize(px(self.WIDE), math.ceil(self._draw(None, _c())))
        screen = (owner.screen() or QApplication.primaryScreen()).availableGeometry()
        x, y = at.x() + 14, at.y() + 18
        if y + size.height() > screen.bottom():              # no room below: above the mouse, else beside it
            y = at.y() - 10 - size.height()
            if y < screen.top() and x + size.width() > screen.right():
                x = at.x() - 14 - size.width()
        self.setGeometry(max(screen.left(), min(x, screen.right() - size.width())), max(screen.top(), y), size.width(), size.height())
        self.show()
        self.update()

    def _away(self):
        from shiboken6 import isValid
        for w in self._watched:
            if isValid(w):
                w.removeEventFilter(self)
        self._watched, self._owner, self.card = (), None, None
        self.hide()

    def eventFilter(self, obj, e):               # noqa: N802
        kind = e.type()
        if obj is self._owner:
            if kind in (QEvent.Leave, QEvent.Hide, QEvent.MouseButtonPress, QEvent.Wheel, QEvent.KeyPress, QEvent.ContextMenu) or \
                    kind == QEvent.MouseMove and self._rect is not None and not self._rect.contains(e.position().toPoint()):
                self._away()
        elif kind in (QEvent.WindowDeactivate, QEvent.Hide, QEvent.Close, QEvent.Move, QEvent.Resize):
            self._away()
        return False

    def paintEvent(self, _e):                    # noqa: N802
        if self.card is None:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        self._draw(p, _c())

    def _words(self, p, font, x, y, width, text, ink, spots=()) -> float:
        """``text`` in lines from ``y`` on, ``spots`` = (start, length, colour) in bold; what it is high."""
        lay, at = QTextLayout(re.sub(r"(?<=\d) (?=%|s\b|m\b|m/s)|(?<=<) ", "\u00a0", text), font), 0.0       # "12.5 %" stays together
        forms = []
        for start, length, colour in spots:
            spot, form = QTextLayout.FormatRange(), QTextCharFormat()
            form.setForeground(QColor(colour))
            form.setFontWeight(QFont.DemiBold)
            spot.start, spot.length, spot.format = start, length, form
            forms.append(spot)
        lay.setFormats(forms)
        lay.beginLayout()
        while (line := lay.createLine()).isValid():
            line.setLineWidth(width)
            line.setPosition(QPointF(0, at))
            at += line.height() + px(1)
        lay.endLayout()
        if p is not None:
            p.setPen(QColor(ink))
            lay.draw(p, QPointF(x, y))
        return at

    def _draw(self, p, c) -> float:
        """The card from top to bottom, without ``p`` only measured; its height."""
        card, pad, wide = self.card, px(self.PAD), px(self.WIDE)
        room, body, small = wide - 2 * pad, _font(self, qt_theme.TYPE["body"]), _font(self, qt_theme.TYPE["small"])
        back, edge = PERK_BACK[card["red"]] if card["kind"] == "perk" or card["red"] else ("#3d3521", "#7d6a2c")
        picture = card["path"] is not None or card["kind"] != "item" or not card["red"]
        side = px(46) if picture else 0
        x, text = pad + (side + px(12) if side else 0), wide - 2 * pad - (side + px(12) if side else 0)
        bold = _font(self, qt_theme.TYPE["big"], True)
        under = " · ".join(t for t in (card["local"], card["what"]) if t)
        named = self._words(None, bold, 0, 0, text, card["name"], c["head"])
        high = named + self._words(None, small, 0, 0, text, under, c["dim"])
        head = max(side, high) + 2 * px(11)
        if p is not None:
            frame = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c["panel"]))
            p.drawRoundedRect(frame, px(8), px(8))
            p.save()
            p.setClipRect(QRectF(0, 0, wide, head))          # the head in the colour of the thing, as its picture
            p.setBrush(QColor(qt_theme.blend(back, c["panel"], 0.42)))
            p.drawRoundedRect(QRectF(0.5, 0.5, self.width() - 1, head + px(20)), px(8), px(8))
            p.restore()
            p.fillRect(QRectF(1, head - 1, self.width() - 2, 1), QColor(edge))
            p.setPen(QPen(QColor(edge), 1))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(frame, px(8), px(8))
            if side:
                _paint_thing(p, QRectF(pad, (head - side) / 2, side, side), self, card["kind"], card["path"], card["red"], card["name"])
            top = (head - high) / 2
            self._words(p, bold, x, top, text, card["name"], c["head"])
            self._words(p, small, x, top + named, text, under, c["dim"])
        y = head + px(11)
        if card["does"]:
            spots = [(m.start(), m.end() - m.start(), c["head"]) for m in NUMBERS.finditer(card["does"])]
            y += self._words(p, body, pad, y, room, card["does"], c["fg"], spots) + px(10)
        if says := "".join(card["says"]):                    # what it brings here, in a box of the colour of the result
            ink = c[card["level"]] if card["level"] else c["dim"]
            spots = [(len(card["says"][0]), len(card["says"][1]), ink if card["level"] else c["head"])] if card["says"][1] else []
            inner = room - px(12) - px(10)
            box = self._words(None, body, 0, 0, inner, says, c["fg"], spots)
            if card["note"]:
                box += px(3) + self._words(None, small, 0, 0, inner, card["note"], c["dim"])
            if p is not None:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(qt_theme.blend(ink, c["panel"], 0.13)))
                p.drawRoundedRect(QRectF(pad, y, room, box + px(14)), px(5), px(5))
                p.setBrush(QColor(ink))
                p.drawRoundedRect(QRectF(pad, y, px(3), box + px(14)), px(1), px(1))
                done = self._words(p, body, pad + px(12), y + px(7), inner, says, c["fg"] if card["level"] else c["dim"], spots)
                if card["note"]:
                    self._words(p, small, pad + px(12), y + px(7) + done + px(3), inner, card["note"], c["dim"])
            y += box + px(14) + px(11)
        if card["order"]:
            y += self._words(p, small, pad, y, room, card["title"], c["dim"]) + px(4)
            for n, row in enumerate(card["order"], 1):
                if p is not None:
                    self._row(p, c, QRectF(pad, y, room, px(28)), n, row)
                y += px(30)
            y += px(6)
        return y + px(2)

    def _row(self, p, c, r: QRectF, n: int, row: dict):
        """One line of the order: its rank, its picture, its name, how much of it counts as a bar and in per cent."""
        ink = c["ok"] if row["share"] >= 0.99 else qt_theme.blend(c["ok"], c["warn"], 0.45) if row["share"] >= 0.5 else \
            c["warn"] if row["share"] >= 0.25 else c["err"]
        body, small = _font(self, qt_theme.TYPE["body"], row["this"]), _font(self, qt_theme.TYPE["small"])
        if row["this"]:                                      # the one pointed at
            p.setPen(QPen(QColor(qt_theme.blend(c["accent"], c["panel"], 0.55)), 1))
            p.setBrush(QColor(qt_theme.blend(c["accent"], c["panel"], 0.14)))
            p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), px(5), px(5))
        p.setFont(small)
        p.setPen(QColor(c["dim"]))
        p.drawText(QRectF(r.x() + px(6), r.y(), px(14), r.height()), Qt.AlignLeft | Qt.AlignVCenter, str(n))
        side = px(22)
        _paint_thing(p, QRectF(r.x() + px(22), r.center().y() - side / 2, side, side), self, row["kind"], row["path"], row["red"], row["name"])
        number, bar = px(48), px(64)
        p.setFont(_font(self, qt_theme.TYPE["body"], True))
        p.setPen(QColor(ink))
        p.drawText(QRectF(r.right() - number - px(8), r.y(), number, r.height()), Qt.AlignRight | Qt.AlignVCenter, f"{row['share'] * 100:g} %")
        groove = QRectF(r.right() - number - px(14) - bar, r.center().y() - px(3), bar, px(6))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(_track(c)))
        p.drawRoundedRect(groove, px(3), px(3))
        p.setBrush(QColor(ink))
        p.drawRoundedRect(QRectF(groove.x(), groove.y(), max(px(6), groove.width() * row["share"]), groove.height()), px(3), px(3))
        x = r.x() + px(52)
        room, fm = groove.x() - px(8) - x, QFontMetrics(body)
        whose = QFontMetrics(small).horizontalAdvance(row["whose"]) + px(6) if row["whose"] else 0
        name = fm.elidedText(row["name"], Qt.ElideRight, int(max(px(60), room - whose)))
        p.setFont(body)
        p.setPen(QColor(c["head"] if row["this"] else c["fg"]))
        p.drawText(QRectF(x, r.y(), room, r.height()), Qt.AlignLeft | Qt.AlignVCenter, name)
        at = fm.horizontalAdvance(name) + px(6)
        if whose and room - at > px(16):
            p.setFont(small)
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(x + at, r.y(), room - at, r.height()), Qt.AlignLeft | Qt.AlignVCenter,
                       QFontMetrics(small).elidedText(row["whose"], Qt.ElideRight, int(room - at)))


# ------------------------------------------------------------------ the result
class ResultView(QWidget):
    """The number the page is about, large."""

    HIGH, WIDE = 62, 296

    def __init__(self, _key, _post):
        super().__init__()
        self._data = {"big": "", "who": "", "figures": []}
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        on_zoom(self, lambda _z: self.updateGeometry())

    def show_state(self, st):
        data = st.get("data") or self._data
        if data is not self._data:
            self._data = data
            self.setAccessibleName(" ".join(x for x in (data["big"], data["who"]) if x))
            self.update()

    def sizeHint(self):                          # noqa: N802
        return QSize(px(self.WIDE), px(self.HIGH))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(120), px(self.HIGH))

    def paintEvent(self, _e):                    # noqa: N802
        c, p, size, small = _c(), QPainter(self), 54, _font(self, qt_theme.TYPE["small"])
        who = QFontMetrics(small).horizontalAdvance(self._data["who"]) + px(10) if self._data["who"] else 0
        while size > 20 and QFontMetrics(_font(self, size, True)).horizontalAdvance(self._data["big"]) > self.width() - who:
            size -= 2
        p.setFont(_font(self, size, True))
        p.setPen(QColor(c["head"]))
        r = QRectF(self.rect())
        p.drawText(r, Qt.AlignLeft | Qt.AlignVCenter, self._data["big"])
        if who:
            at = p.fontMetrics().horizontalAdvance(self._data["big"]) + px(10)
            p.setFont(small)
            p.setPen(QColor(c["dim"]))
            p.drawText(r.adjusted(at, 0, 0, 0), Qt.AlignLeft | Qt.AlignVCenter, self._data["who"])


class FiguresView(QWidget):
    """The other numbers of the area, each in a room of its own, whatever its value."""

    HIGH = 50

    def __init__(self, _key, _post):
        super().__init__()
        self._data, self.two = {"figures": [], "most": 0, "names": []}, False    # two: at the right end of the card, two and two
        _growing(self)
        on_zoom(self, lambda _z: self.updateGeometry())

    def show_state(self, st):
        data = st.get("data") or self._data
        if data is not self._data:
            other = (data["most"], data["names"]) != (self._data["most"], self._data["names"])
            self._data = data
            self.setAccessibleName("; ".join(f"{label}: {text}" for label, text, _s in data["figures"]))
            if other:
                self.updateGeometry()
            self.update()

    def cell(self) -> int:
        """The width of one: any name and any value it can have, in every area."""
        label, value = QFontMetrics(_font(self, qt_theme.TYPE["small"])), QFontMetrics(_font(self, 22, True))
        return max([px(96), value.horizontalAdvance("+88.88 m/s")] + [label.horizontalAdvance(t) for t in self._data["names"]]) + px(4)

    def natural_width(self) -> int:
        n = self._data["most"]
        columns = (n + 1) // 2 if n > 2 else n
        return columns * self.cell() + max(0, columns - 1) * px(26)

    def _columns(self, width: int, two: bool) -> int:
        n = max(1, self._data["most"])
        fit = max(1, (width + px(26)) // (self.cell() + px(26)))
        return n if fit >= n and not (two and n > 2) else min(fit, (n + 1) // 2)       # two and two, never three and one

    def high(self, width: int, two: bool) -> int:
        return -(-self._data["most"] // self._columns(width, two)) * px(self.HIGH)

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self.high(width, self.two)

    def sizeHint(self):                          # noqa: N802
        return QSize(self.natural_width(), self.heightForWidth(max(self.width(), px(200))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(96), 0)

    def paintEvent(self, _e):                    # noqa: N802
        c, p, n = _c(), QPainter(self), len(self._data["figures"])
        columns = self._columns(self.width(), self.two)
        wide = min(self.cell() + px(26), (self.width() + px(26)) // columns)
        if n > columns:
            columns = min(columns, (n + 1) // 2)
        top = (self.height() - -(-n // columns) * px(self.HIGH)) // 2                # fewer than there is room for: in its middle
        for i, (label, text, state) in enumerate(self._data["figures"]):
            x, y, w = (i % columns) * wide, top + (i // columns) * px(self.HIGH), wide - px(26)
            p.setFont(_font(self, qt_theme.TYPE["small"]))
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(x, y, w, px(18)), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(label, Qt.ElideRight, w))
            p.setFont(_font(self, 22, True))
            p.setPen(QColor(c[state] if state else c["head"]))
            p.drawText(QRectF(x, y + px(18), w + px(20), px(28)), Qt.AlignLeft | Qt.AlignVCenter, text)


class SaysView(QWidget):
    """The number in words. Room for the longest of these sentences: nothing moves from one to the next."""

    LETTERS = 175

    def __init__(self, _key, _post):
        super().__init__()
        self._data = {"text": ""}
        _growing(self)
        on_zoom(self, lambda _z: self.updateGeometry())

    def show_state(self, st):
        data = st.get("data") or self._data
        if data is not self._data:
            self._data = data
            self.setAccessibleName(data["text"])
            self.setToolTip("")
            self.update()

    def _lines(self, width: int) -> int:
        return lines_for(_font(self, qt_theme.TYPE["title"]), self.LETTERS, width, 2)

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self._lines(width) * QFontMetrics(_font(self, qt_theme.TYPE["title"])).height()

    def sizeHint(self):                          # noqa: N802
        return QSize(px(420), self.heightForWidth(max(self.width(), px(300))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(160), 0)

    def paintEvent(self, _e):                    # noqa: N802
        c = _c()
        whole = draw_words(QPainter(self), _font(self, qt_theme.TYPE["title"]), QPointF(0, 0), self.width(), self._lines(self.width()),
                           (self._data["text"], "", ""), c["fg"], c["fg"])
        if not whole and not self.toolTip():
            self.setToolTip(plain_tip(self._data["text"]))


class AnswerLayout(_Layout):
    """Items: the choice of the number, the number, the sentence, the figures, the buttons. Three groups beside each other
    in a wide card; the figures below in a narrower one; all below each other in a small window."""

    TWO_FROM, THREE_FROM = 640, 1000

    def _place(self, rect, apply):
        if len(self._items) < 5:
            return 0
        pick, big, says, figures, buttons = self._items
        self._even(buttons.widget())
        gap, wide = self._gap, rect.width()
        three, two = wide >= px(self.THREE_FROM), wide >= px(self.TWO_FROM)
        row = figures.widget()
        if apply and row.two != three:                       # a width that is only asked for changes nothing on the screen
            row.two = three
            row.update()

        def put(item, x, y, w, h=None):
            h = (row.high(w, three) if item is figures else _height(item, w)) if h is None else h
            if apply:
                item.setGeometry(QRect(rect.x() + x, rect.y() + y, w, h))
            return h
        if not two:
            y = put(pick, 0, 0, min(wide, px(360))) + gap
            for item in (big, says, figures, buttons):
                y += put(item, 0, y, wide) + gap
            return y - gap
        left, space = px(ResultView.WIDE), px(28)
        right = min(_natural(figures), round(wide * 0.36)) if three else 0
        middle = wide - left - space - (right + space if three else 0)
        head = put(pick, 0, 0, left - px(10)) + gap
        first = head + put(big, 0, head, left)
        words = _height(says, middle)
        block = words + gap + _height(buttons, middle)
        tall = max(first, block, row.high(right, True) if three else 0)
        y = (tall - block) // 2
        put(says, left + space, y, middle, words)
        put(buttons, left + space, y + words + gap, middle)
        if three:
            h = row.high(right, True)
            put(figures, wide - right, (tall - h) // 2, right, h)
            return tall
        return tall + gap + put(figures, 0, tall + gap, wide)

    @staticmethod
    def _even(row):
        """The button for the steps speaks of the time or of the speed: room for the longer one, or the row of buttons wraps in some
        areas only and everything below it moves."""
        b = next(iter(row.findChildren(QPushButton)), None)
        if b is not None:
            fm = b.fontMetrics()
            longest = max(fm.horizontalAdvance(t) for t in (_("So kommt die Zeit zustande"), _("So kommt das Tempo zustande")))
            want = b.sizeHint().width() + max(0, longest - fm.horizontalAdvance(b.text()))
            if b.minimumWidth() != want:
                b.setMinimumWidth(want)

    def minimumSize(self):
        return QSize(max((it.minimumSize().width() for it in self._items), default=0), 0)      # the height: heightForWidth

    def sizeHint(self):                          # noqa: N802
        wide = px(self.THREE_FROM)               # all beside each other: not the height it needs in the narrowest window
        return QSize(wide, self.heightForWidth(wide))


def answer(parts: list) -> QWidget:
    w = QWidget()
    lay = AnswerLayout(w, spacing=8)
    for part in parts:
        lay.addWidget(part)
    w.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)      # not Minimum: that is the height all below each other
    on_zoom(w, lambda _z: lay.invalidate())
    return w


# ------------------------------------------------------------------ the areas above the shelf
class AreaButton(QAbstractButton):
    """An area with how many of the chosen perks act there."""

    def __init__(self, bar, area: str):
        super().__init__(bar)
        self.area, self.many = area, 0
        self.setCheckable(True)
        self.setAutoExclusive(False)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.setAttribute(Qt.WA_Hover)
        self.clicked.connect(lambda _c=False: bar.pick(self))

    def show_area(self, name: str, many: int, on: bool, tip: str):
        if (name, many) != (self.text(), self.many):
            self.setText(name)
            self.many = many
            self.setAccessibleName(f"{name}, {many}")
            self.update()
        self.setToolTip(plain_tip(tip))
        if self.isChecked() != on:
            self.setChecked(on)

    def sizeHint(self):                          # noqa: N802
        fm = QFontMetrics(_font(self, qt_theme.TYPE["body"], True))
        return QSize(fm.horizontalAdvance(self.text()) + px(18) + px(6) + px(20), px(32))

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):                    # noqa: N802
        c, p, on = _c(), QPainter(self), self.isChecked()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        if on or self.underMouse() or self.hasFocus():
            p.setPen(QPen(QColor(c["accent"]), 1.2) if self.hasFocus() else Qt.NoPen)
            p.setBrush(QColor(c["accent"] if on else c["hover"]))
            p.drawRoundedRect(r, qt_theme.RADIUS["m"], qt_theme.RADIUS["m"])
        ink = c["on_accent"] if on else c["fg"] if self.many else c["dim"]
        p.setFont(_font(self, qt_theme.TYPE["body"], on))
        fm, badge = p.fontMetrics(), px(20)
        text = fm.elidedText(self.text(), Qt.ElideRight, int(r.width()) - badge - px(14))
        x = r.x() + (r.width() - fm.horizontalAdvance(text) - px(6) - badge) / 2
        p.setPen(QColor(ink))
        p.drawText(QRectF(x, r.y(), r.width(), r.height()), Qt.AlignLeft | Qt.AlignVCenter, text)
        box = QRectF(x + fm.horizontalAdvance(text) + px(6), r.center().y() - px(9), badge, px(18))
        back = qt_theme.blend(c["on_accent"], c["accent"], 0.2) if on else qt_theme.blend(c["fg"], c["card"], 0.1)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(back))
        p.drawRoundedRect(box, px(9), px(9))
        p.setFont(_font(self, qt_theme.TYPE["label"], True))
        p.setPen(QColor(ink))
        p.drawText(box, Qt.AlignCenter, str(self.many))


class AreaBar(QWidget):
    """Whose numbers: the areas of the Survivors and of the Killer. One line where both groups fit, else a line each; a group
    that needs more has lines of equal buttons below its name. Never a bar to scroll."""

    LINE, GAP, PAD = 34, 6, 3

    def __init__(self, post):
        super().__init__()
        self._post, self._groups, self._frames = post, [], []
        self.buttons = {}
        _growing(self)
        on_zoom(self, lambda _z: (self.updateGeometry(), self._arrange(True)))

    def pick(self, button):
        for b in self.buttons.values():                      # what was clicked is lit when the state comes back
            b.setChecked(b.area == self._on)
        self._post(("area", button.area))

    def show_areas(self, groups: list):
        self._on = next((a[0] for _t, areas in groups for a in areas if a[3]), "")
        fresh = [(t, [a[0] for a in areas]) for t, areas in groups]
        if fresh != self._groups:
            for b in self.buttons.values():
                b.deleteLater()
            for label in self.findChildren(QLabel):
                label.deleteLater()
            self._groups, self.buttons, self.titles = fresh, {}, []
            for title, areas in fresh:
                label = QLabel(title, self)
                label.setTextFormat(Qt.PlainText)
                label.setProperty("class", "dim")
                label.show()
                self.titles.append(label)
                for a in areas:
                    self.buttons[a] = b = AreaButton(self, a)
                    b.show()
        for _t, areas in groups:
            for area, name, many, on, tip in areas:
                self.buttons[area].show_area(name, many, on, tip)
        self.updateGeometry()
        self._arrange(True)

    def _arrange(self, apply: bool, width: int = 0) -> int:
        width = width or self.width()
        if not self._groups or width <= 0:
            return px(self.LINE)
        line, gap, pad = px(self.LINE), px(self.GAP), px(self.PAD)
        sizes = [[self.buttons[a].sizeHint().width() for a in areas] for _t, areas in self._groups]
        names = [t.sizeHint().width() for t in self.titles]
        runs = [sum(s) + 2 * pad for s in sizes]
        self._frames = [] if apply else self._frames
        whole = [n + px(8) + r for n, r in zip(names, runs)]
        if sum(whole) + px(18) * (len(whole) - 1) <= width:              # all in one line
            x = 0
            for i, (_t, areas) in enumerate(self._groups):
                if apply:
                    self._row(i, areas, sizes[i], x, 0, names[i], x + names[i] + px(8), runs[i])
                x += whole[i] + px(18)
            return line
        y, name = 0, max(names)
        for i, (_t, areas) in enumerate(self._groups):
            if name + px(8) + runs[i] <= width:
                if apply:
                    self._row(i, areas, sizes[i], 0, y, name, name + px(8), runs[i])
                y += line + gap
                continue
            most = max(sizes[i])
            columns = max(1, min(len(areas), (width - 2 * pad) // most))
            rows = -(-len(areas) // columns)
            high, top = self.titles[i].sizeHint().height(), y
            y += high + px(2)
            if apply:
                self.titles[i].setGeometry(0, top, width, high)
                self._frames.append(QRectF(0, y, width, rows * px(32) + 2))
                wide = (width - 2 * pad) // columns
                for k, a in enumerate(areas):
                    self.buttons[a].setGeometry(pad + (k % columns) * wide, y + 1 + (k // columns) * px(32), wide, px(32))
            y += rows * px(32) + 2 + gap
        return y - gap

    def _row(self, i, areas, sizes, x, y, name, at, run):
        self.titles[i].setGeometry(x, y, name, px(self.LINE))
        self._frames.append(QRectF(at, y, run, px(self.LINE)))
        at += px(self.PAD)
        for a, w in zip(areas, sizes):
            self.buttons[a].setGeometry(at, y + 1, w, px(self.LINE) - 2)
            at += w

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._arrange(True)

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self._arrange(False, width)

    def sizeHint(self):                          # noqa: N802
        return QSize(px(300), self._arrange(False, max(self.width(), px(300))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(150), px(self.LINE))

    def paintEvent(self, _e):                    # noqa: N802
        c, p = _c(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(c["border"]), 1))
        p.setBrush(QColor(c["field"]))
        for r in self._frames:
            p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), qt_theme.RADIUS["l"], qt_theme.RADIUS["l"])


# ------------------------------------------------------------------ the proposals
def in_one_piece(text: str) -> str:
    """A speed as it is drawn: Qt breaks a line after a slash („6.00 m/“, „s“)."""
    return text.replace(" m/s", "\u00a0m/\u2060s")


class AdviceWords(QWidget):
    """What a proposal brings, its number in colour; below it the condition of its perks."""

    LETTERS = 105

    def __init__(self):
        super().__init__()
        self.says, self.when, self.strong = ("", "", ""), "", "ok"
        _growing(self)

    def show_words(self, says: tuple, when: str, strong: str):
        if (says, when, strong) != (self.says, self.when, self.strong):
            self.says, self.when, self.strong = says, when, strong
            self.setAccessibleName(" ".join(x for x in ("".join(says), when) if x))
            self.setToolTip("")
            self.update()

    def _lines(self, width: int) -> int:
        return lines_for(_font(self, qt_theme.TYPE["body"]), self.LETTERS, width, 2, 5)

    def heights(self, width: int) -> tuple:
        return (self._lines(width) * QFontMetrics(_font(self, qt_theme.TYPE["body"])).height(),
                QFontMetrics(_font(self, qt_theme.TYPE["small"])).height() + px(2))

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return sum(self.heights(width))

    def sizeHint(self):                          # noqa: N802
        return QSize(px(240), self.heightForWidth(max(self.width(), px(200))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(120), 0)

    def paintEvent(self, _e):                    # noqa: N802
        c, p, w = _c(), QPainter(self), self.width()
        words, _last = self.heights(w)
        body, small = _font(self, qt_theme.TYPE["body"]), _font(self, qt_theme.TYPE["small"])
        says = tuple(map(in_one_piece, self.says))
        whole = draw_words(p, body, QPointF(0, 0), w, self._lines(w), says, c["fg"], c[self.strong])
        fm = QFontMetrics(small)
        if self.when:
            used = p.boundingRect(QRectF(0, 0, w, words), Qt.TextWordWrap, "".join(says)).height()
            y = min(words, used + px(2))                     # a short sentence leaves it more lines
            lines = max(1, int((self.height() - y) // fm.height()))
            whole = draw_words(p, small, QPointF(0, y), w, lines, (self.when, "", ""), c["dim"], c["dim"]) and whole
        if not whole and not self.toolTip():
            self.setToolTip(plain_tip("\n".join(x for x in ("".join(self.says), self.when) if x)))


class AdviceRow(QWidget):
    """One proposal: its title and its button beside each other, below them what it brings. The title is read to its end; the row
    has room for the longest one, so nothing below it moves."""

    TITLE = 59                                   # letters

    def __init__(self, card):
        super().__init__()
        self.kind, self._since = "", 0.0
        self.title, self.words, self.button = _label(cls="strong", wrap=True), AdviceWords(), QPushButton()
        self.title.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.title.setParent(self)
        self.words.setParent(self)
        self.button.setParent(self)
        self.button.clicked.connect(lambda _c=False: self._take(card))
        _growing(self)
        on_zoom(self, lambda _z: (self.updateGeometry(), self._arrange()))

    def _take(self, card):
        """Not the second half of a double click on a button that has just become another one ("Füllen" → "Rückgängig")."""
        if self.kind and time.monotonic() - self._since > QApplication.doubleClickInterval() / 1000:
            card.post((self.kind,))

    def show_row(self, row, busy: bool, wide: int):
        kind = row["kind"] if row else ""
        if kind != self.kind:
            self.kind, self._since = kind, time.monotonic() if self.kind else 0.0
        _set(self.title, row["title"] if row else "")
        self.words.show_words(row["says"] if row else ("", "", ""), row["when"] if row else "", "ok" if kind != "show" else "head")
        self.button.setVisible(bool(kind))
        if kind:
            _set(self.button, row["button"])
            self.button.setToolTip(plain_tip(row["tip"]))
            self.button.setAccessibleName(f"{row['button']}: {row['title']}")
            self.button.setEnabled(not busy or kind == "undo")
        self._wide = wide
        self._arrange()

    _wide = 0

    def _line(self) -> int:
        return max(self.button.sizeHint().height(), px(28))

    def _head(self, width: int) -> int:
        """The room for a title of any length beside the button."""
        fm, name = self.title.fontMetrics(), "Scourge Hook: Hangman's Trick"
        text = self.TITLE * fm.horizontalAdvance(name) / len(name)                    # bold: wider than averageCharWidth says
        lines = min(4, math.ceil(text / max(1, (width - self._wide - px(10)) * 0.8)))         # what words leave free at the ends
        return max(self._line(), lines * (max(fm.height(), fm.lineSpacing()) + 1))    # a line drawn can be 1 px higher than fm says

    def _arrange(self):
        w, high = self.width(), 0
        beside = max(1, w - self._wide - px(10))
        if self.title.text():
            high = max(self._line(), self.title.heightForWidth(beside))
        self.title.setGeometry(0, 0, beside, high)
        self.button.setGeometry(w - self._wide, 0, self._wide, self._line())
        self.words.setGeometry(0, high + px(2) if high else 0, w, max(1, self.height() - high - px(2)))

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._arrange()

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return self._head(width) + px(2) + self.words.heightForWidth(width)

    def sizeHint(self):                          # noqa: N802
        return QSize(px(260), self.heightForWidth(max(self.width(), px(220))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(self._wide + px(60), 0)


class AdviceView(QFrame):
    """"Vorschläge": three rows, always; while new ones are being counted the old ones stay, their buttons wait."""

    ROWS = 3

    def __init__(self, key, post):
        super().__init__()
        self.setProperty("class", "card")
        self._key, self._post, self._data = key, post, None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(*qt_theme.PAD_CARD)
        lay.setSpacing(8)
        self.title = _label(cls="h2", wrap=True)
        lay.addWidget(self.title)
        self.rows = [AdviceRow(self) for _i in range(self.ROWS)]
        for row in self.rows:
            lay.addWidget(row)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        on_zoom(self, lambda _z: self._show())

    def post(self, value):
        self._post("act", (self._key, value))

    def show_state(self, st):
        data = st.get("data")
        if data and data is not self._data:
            self._data = data
            self._show()

    def _show(self):
        if self._data is None:
            return
        rows = [self._data["rows"][i] if i < len(self._data["rows"]) else None for i in range(self.ROWS)]
        keys = self._keys(rows)
        if keys is not None:                                 # first: Qt hands the keys of a button that goes to the next one of
            self.setFocus(Qt.OtherFocusReason)               # the page, and the page scrolls there
        _set(self.title, self._data["title"])
        fm = self.rows[0].button.fontMetrics()
        wide = max(fm.horizontalAdvance(t) for t in self._data["buttons"]) + px(30)       # all alike, whatever they say
        for i, row in enumerate(self.rows):
            row.show_row(rows[i], self._data["busy"], wide)
        if keys is not None:
            keys.setFocus(Qt.OtherFocusReason)

    def _keys(self, rows: list) -> QWidget | None:
        """FSC-0125: who has the keys once ``rows`` are shown, None = nothing changes. What was just done can be taken back; else
        the next proposal; while they are being counted the card itself keeps them."""
        at, kinds = self.window().focusWidget(), [r["kind"] if r else "" for r in rows]
        i = next((i for i, row in enumerate(self.rows) if row.button is at), -1)
        if i < 0 and at is not self:
            return None
        live = [bool(k) and (k == "undo" or not self._data["busy"]) for k in kinds]
        fresh = kinds[0] == "undo" and (rows[0]["title"], rows[0]["says"]) != (self.rows[0].title.text(), self.rows[0].words.says)
        if i >= 0 and live[i] and kinds[i] == self.rows[i].kind and not fresh:
            return None
        return next((row.button for row, on in zip(self.rows, live) if on), self)


# ------------------------------------------------------------------ the assumptions beside the shelf
class LeverLayout(_Layout):
    """The assumptions equally wide beside each other, the button after them at the height of their choices; in a narrow card
    in as many columns as fit, the button below."""

    LEAST = 170

    def _place(self, rect, apply):
        shown = self._shown()
        if not shown:
            return 0
        cells, button = shown[:-1], shown[-1]
        gap, bw, wide = px(14), min(rect.width(), _natural(button)), rect.width()
        n = max(1, len(self._items) - 1)                     # the hidden ones keep their share: nothing grows to the whole row
        beside = n * px(self.LEAST) + (n - 1) * gap + gap + bw <= wide
        room = wide - bw - gap if beside else wide
        columns = n if beside else max(1, min(n, (room + gap) // (px(self.LEAST) + gap)))
        w, y, first = (room - gap * (columns - 1)) // columns, 0, 0
        for i in range(0, len(cells), columns):
            line = cells[i:i + columns]
            h = max(_height(it, w) for it in line)
            first = first or h
            if apply:
                for k, it in enumerate(line):
                    it.setGeometry(QRect(rect.x() + k * (w + gap), rect.y() + y, w, h))
            y += h + self._gap
        y += (-(-n // columns) - -(-len(cells) // columns)) * (first + self._gap)     # … and their lines: nothing below moves
        bh = button.sizeHint().height()
        if beside:
            if apply:
                combo = next(iter(cells[0].widget().findChildren(QComboBox)), None) if cells else None
                at = combo.geometry().center().y() - bh // 2 if combo is not None else 0
                button.setGeometry(QRect(rect.right() + 1 - bw, rect.y() + max(0, at), bw, bh))
            return max(y - self._gap, bh)
        if apply:
            button.setGeometry(QRect(rect.x(), rect.y() + y, bw, bh))
        return y + bh

    def minimumSize(self):
        return QSize(px(150), max((it.minimumSize().height() for it in self._shown()), default=0))


def levers(cells: list, button) -> QWidget:
    w = QWidget()
    lay = LeverLayout(w, spacing=8)
    for cell in cells:
        words, boxes = cell.findChildren(QLabel)[0], cell.findChildren(QComboBox)
        words._dbdms_names = boxes                           # the choice is named by the assumption above it (qt_pages.show_control)
        qt_pages._name_from(words, words.text())
        for box in boxes:
            cell.layout().setAlignment(box, Qt.Alignment())
            box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            box.setMinimumWidth(0)
            box.setSizeAdjustPolicy(QComboBox.AdjustToContentsOnFirstShow)      # else Qt narrows it, 20 ms after new contents
        hint = cell.findChildren(QLabel)[-1]                 # what its next value would do: room for two lines, always
        on_zoom(hint, lambda _z, hint=hint: hint.setMinimumHeight(2 * hint.fontMetrics().height()))
        hint.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        lay.addWidget(cell)
    lay.addWidget(button)
    w.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    on_zoom(w, lambda _z: lay.invalidate())
    return w


VIEWS = {"result": ResultView, "figures": FiguresView, "says": SaysView, "advice": AdviceView}
