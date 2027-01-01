"""Quiet parts for pages made of rows (first used by the page "Einstellungen", nothing here knows a setting): a switch, a
tick box, a choice as segments or as pictures, a hotkey as key caps, a state with its dot, numbered steps, a bar for the
room on a disk – and ``Row`` / ``Part`` / ``Group``, which put name, explanation and controls on the same lines at any width.
All colours come from the theme (``tones``), all sizes follow the text zoom.
"""
from __future__ import annotations

import re

from PySide6.QtCore import QPointF, QRect, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QAbstractButton, QComboBox, QLabel, QLineEdit, QPushButton, QSizePolicy, QStyle,
                               QStyleOptionComboBox, QStylePainter, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme
from .i18n import _
from .qt_common import _label, _set, guard_wheel, on_zoom, set_glyph
from .qt_layouts import FlowRow, _Layout
from .qt_overlay import SwitchButton
from .qt_views import HotkeyButton

NAME_W, GAP, EDGE = 240, 16, 12           # px at 100 %: the column of the names, between columns, beside a row's lines
WIDE_FROM = 900                           # … a row as wide as this has the explanation beside the name, else below it
NOTE_MIN, NOTE_MAX = 200, 600             # … the least an explanation needs beside the controls, the most one line runs
INDENT = 16                               # … rows under another one


def px(n: float) -> int:
    return round(n * qt_theme.current_zoom())


_TONES = {}


def tones() -> dict:
    """The theme's colours and the few finer ones rows need (qt_theme.fine)."""
    key = qt_theme.look_key()
    if key not in _TONES:
        _TONES.clear()
        c = qt_theme.colours(qt_theme.current_dark())
        _TONES[key] = {**c, **qt_theme.fine(c)}
    return _TONES[key]


def _focus_ring(p, rect, radius):
    p.setPen(QPen(QColor(tones()["accent"]), 1))
    p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(rect, radius, radius)


class _Slots(_Layout):
    """A layout that asks its widget where everything goes: ``owner.place(width, apply)`` → the height."""

    def __init__(self, owner):
        super().__init__(owner, 0)
        self._owner = owner

    def _place(self, rect, apply):
        return self._owner.place(rect.width(), apply)

    def minimumSize(self):
        return QSize(self._owner.least(), 0)

    def sizeHint(self):
        w = max(self._owner.least(), px(400))
        return QSize(w, self.heightForWidth(w))


class QuietSwitch(SwitchButton):
    """The switch of a row: a pill filled with the accent when on, a hollow outline when off (never colour alone) – a page
    full of them stays calm because only what is on has a colour. Speaks like a tick box; ``label`` is the row's name
    beside it."""

    W, H = 30, 16

    def __init__(self, label=None):
        super().__init__()
        self.box, self.label, self._text = self, label, ""

    def text(self):
        return self._text

    def setText(self, text):
        self._text = text

    def paintEvent(self, _e):
        t, size = tones(), self.sizeHint()
        w, h = size.width(), size.height()
        x, y = (self.width() - w) / 2, (self.height() - h) / 2
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if not self.isEnabled():
            p.setOpacity(0.45)
        on, hot = self.isChecked(), self.underMouse() and self.isEnabled()
        p.setPen(QPen(QColor(t["fg"] if hot else t["switch"] if on else t["handle"]), 1))
        p.setBrush(QColor(t["switch"]) if on else Qt.NoBrush)
        p.drawRoundedRect(QRectF(x + 0.5, y + 0.5, w - 1, h - 1), (h - 1) / 2, (h - 1) / 2)
        d = h - px(6)
        kx, ky = (x + w - px(3) - d if on else x + px(3)), y + (h - d) / 2
        if on:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(t["knob"]))
            p.drawEllipse(QRectF(kx, ky, d, d))
        else:
            p.setPen(QPen(QColor(t["fg"] if hot else t["dim"]), 1.5 * qt_theme.current_zoom()))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QRectF(kx + 0.75, ky + 0.75, d - 1.5, d - 1.5))
        if self.hasFocus():
            p.setOpacity(1)
            _focus_ring(p, QRectF(x - 2.5, y - 2.5, w + 5, h + 5).intersected(QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)),
                        (h + 4) / 2)
        p.end()


def _shown(w, on) -> bool:
    """Shows or hides ``w`` while its place is worked out (nothing else depends on it); ``on``."""
    if w.isHidden() == bool(on):
        w.setVisible(bool(on))
    return bool(on)


class TickButton(QAbstractButton):
    """One of several choices side by side: a small box with a tick, its words beside it."""

    def __init__(self):
        super().__init__()
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.setProperty("class", "settick")
        self._words = ""
        on_zoom(self, lambda _z: self.updateGeometry())

    def text(self):
        return self._words

    def setText(self, text):                       # kept here: Qt reads "&" in a button's text as a shortcut
        self._words = text
        self.setAccessibleName(self.shown_text())
        self.updateGeometry()
        self.update()

    def shown_text(self) -> str:
        return self.__dict__.get("_dbdms_title") or self._words

    def natural_width(self) -> int:
        return px(22) + self.fontMetrics().horizontalAdvance(self.shown_text()) + px(4)

    def sizeHint(self):
        return QSize(self.natural_width(), max(px(24), self.fontMetrics().height() + 4))

    def minimumSizeHint(self):
        return QSize(min(px(60), self.natural_width()), self.sizeHint().height())

    def paintEvent(self, _e):
        t, s = tones(), px(14)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        on, able = self.isChecked(), self.isEnabled()
        box = QRectF(0.5, (self.height() - s) / 2 + 0.5, s - 1, s - 1)
        p.setPen(QPen(QColor(t["accent"] if self.hasFocus() else t["fg_dis"] if not able else
                             t["fg"] if self.underMouse() else t["switch"] if on else t["handle"]), 1))
        p.setBrush(QColor(t["fg_dis"] if not able else t["switch"]) if on else Qt.NoBrush)
        p.drawRoundedRect(box, 2, 2)
        if on:
            p.drawPixmap(QPointF(box.x() + 0.5, box.y() + 0.5), qt_icons.pixmap("check", t["knob"] if able else t["bg"], s - 2, self.devicePixelRatioF()))
        p.setPen(QColor(t["fg_dis"] if not able else t["fg"] if on else t["dim"]))
        room = self.rect().adjusted(px(22), 0, 0, 0)
        p.drawText(room, Qt.AlignLeft | Qt.AlignVCenter,
                   self.fontMetrics().elidedText(self.shown_text(), Qt.ElideRight, room.width()))
        p.end()


class _Inset(FlowRow):
    """A flow with a small rim around it."""

    rim = 2

    def _place(self, rect, apply):
        m = self.rim
        return super()._place(rect.adjusted(m, m, -m, -m), apply) + 2 * m

    def sizeHint(self):
        return super().sizeHint() + QSize(2 * self.rim, 2 * self.rim)

    def minimumSize(self):
        return super().minimumSize() + QSize(2 * self.rim, 2 * self.rim)


class Segment(QWidget):
    """A choice between two or three values, all of them on display. Speaks like a QComboBox (the calls the pages use);
    ``short``: what a value is called here, by its place – the model's own words stay ``itemText`` and the tooltip."""

    activated = Signal(int)

    def __init__(self, short=()):
        super().__init__()
        self.setObjectName("setseg")
        self.setAttribute(Qt.WA_StyledBackground)
        self._short, self._values, self._buttons, self._at = short, [], [], -1
        self._row = _Inset(self, spacing=0)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

    def natural_width(self) -> int:
        return self._row.sizeHint().width()

    def _button(self, i):
        b = QPushButton()
        b.setProperty("class", "segpart")
        return b

    def count(self):
        return len(self._values)

    def itemText(self, i):
        return self._values[i] if 0 <= i < len(self._values) else ""

    def findText(self, text):
        return self._values.index(text) if text in self._values else -1

    def currentIndex(self):
        return self._at

    def currentText(self):
        return self.itemText(self._at)

    def isEditable(self):
        return False

    def setEditable(self, _on):
        pass

    def clear(self):
        while self._buttons:
            b = self._buttons.pop()
            self._row.removeWidget(b)
            b.hide()
            b.deleteLater()
        self._values, self._at = [], -1

    def addItems(self, values):
        for value in values:
            i = len(self._values)
            self._values.append(value)
            b = self._button(i)
            b.setCheckable(True)
            b.setFocusPolicy(Qt.TabFocus)
            b.setCursor(Qt.PointingHandCursor)
            name = _(self._short[i]) if i < len(self._short) else value
            b.setText(name.replace("&", "&&"))
            b.setToolTip(value if value != name else "")
            b.setAccessibleName(value)
            b.clicked.connect(lambda _c=False, i=i: self._pick(i))
            self._row.addWidget(b)
            self._buttons.append(b)
        self._mark()

    def shown(self, value: str) -> str:
        i = self.findText(value)
        return self._buttons[i].text().replace("&&", "&") if i >= 0 else value

    def setCurrentIndex(self, i):
        self._at = i if 0 <= i < len(self._values) else -1
        self._mark()

    def _mark(self):
        for k, b in enumerate(self._buttons):
            b.setChecked(k == self._at)

    def _pick(self, i):
        self.setCurrentIndex(i)
        self.activated.emit(i)

    def keyPressEvent(self, e):
        step = {Qt.Key_Left: -1, Qt.Key_Right: 1}.get(e.key())
        focus = next((k for k, b in enumerate(self._buttons) if b.hasFocus()), None)
        if step is None or focus is None:
            return super().keyPressEvent(e)
        self._buttons[max(0, min(len(self._buttons) - 1, focus + step))].setFocus(Qt.TabFocusReason)


# window, side, faint words, words – what the small pictures show (each look as it is, whatever the page looks like now)
LOOKS = (("#f3f3f4", "#ffffff", "#c6c8cc", "#8b8f98"), ("#1e1f22", "#2b2d31", "#4c4f57", "#9ba1a9"),
         (qt_theme.OLED["bg"], qt_theme.OLED["card"], "#3a3d43", "#8b8f98"))


class _Look(QAbstractButton):
    """A small picture of the window in one look, its name below."""

    def __init__(self, i):
        super().__init__()
        self._i, self._name = i, ""

    def text(self):
        return self._name

    def setText(self, text):
        self._name = text.replace("&&", "&")
        self.update()

    def sizeHint(self):
        return QSize(px(104) + 2, px(58) + px(4) + self.fontMetrics().height())

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        t = tones()
        bg, side, faint, words = LOOKS[self._i % len(LOOKS)]
        w, h, z = px(104), px(58), px(104) / 104
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.translate(1, 1)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(0, 0, w, h), 3, 3)
        p.save()
        p.setClipPath(clip)
        p.scale(z, z)
        p.fillRect(QRectF(0, 0, 104, 58), QColor(bg))
        p.fillRect(QRectF(0, 0, 24, 58), QColor(side))

        def bar(x, y, width, colour, tall=2.0):
            p.fillRect(QRectF(x, y, width, tall), QColor(colour))
        for y in (10, 16, 22, 28, 34):
            bar(5, y, 13, t["accent"] if y == 22 else faint)
        bar(0, 20.5, 1.5, t["accent"], 5)
        bar(32, 9, 22, words, 3)
        for y, width in ((20, 38), (28, 30), (36, 34), (44, 26)):
            bar(32, y, width, faint)
            bar(86, y, 8, t["accent"] if y == 20 else words, 3)
        p.restore()
        on = self.isChecked()
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(t["accent"] if on or self.hasFocus() else t["line"] if self.underMouse() else t["edge"]), 2 if on else 1))
        p.drawPath(clip)
        p.setPen(QColor(t["fg_dis"] if not self.isEnabled() else t["fg"] if on else t["dim"]))
        p.drawText(QRectF(0, h + px(3), w, self.height() - h - px(3)), Qt.AlignLeft | Qt.AlignTop, self._name)
        p.end()


class Looks(Segment):
    """The same choice as pictures."""

    def __init__(self, short=()):
        super().__init__(short)
        self.setObjectName("setlooks")
        self._row._gap, self._row.rim = 12, 0

    def _button(self, i):
        b = _Look(i)
        b.setProperty("class", "setlook")
        return b


class KeyCaps(HotkeyButton):
    """A hotkey as the caps of its keys; a click records a new one (HotkeyButton)."""

    def __init__(self, key, post):
        super().__init__(key, post)
        self.setObjectName("setkeys")
        self.setMinimumWidth(0)
        self.setFlat(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        on_zoom(self, lambda _z: self.updateGeometry())

    def caps(self) -> list:
        """The caps to draw; [] = no key (or the words while one is awaited)."""
        text = self.text()
        if self._recording or not text or text == _("– aus –"):
            return []
        return [c for c in re.split(r"(?<=[^ ])\+", text) if c]

    def words(self) -> str:
        return self.text() if self._recording and self.text() != _("– aus –") else _("Ohne")

    def _widths(self):
        fm = self.fontMetrics()
        return [max(px(26), fm.horizontalAdvance(c) + px(14)) for c in self.caps()]

    def sizeHint(self):
        ws = self._widths()
        w = sum(ws) + px(4) * (len(ws) - 1) if ws else self.fontMetrics().horizontalAdvance(self.words()) + (
            px(16) if self._recording else 0)
        return QSize(w + px(4), px(28))

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        t, p = tones(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        caps, h = self.caps(), px(22)
        y = (self.height() - h) / 2
        if not caps:
            p.setPen(QColor(t["accent"] if self._recording else t["fg"] if self.underMouse() else t["dim"]))
            p.drawText(self.rect().adjusted(0, 0, -px(10 if self._recording else 2), 0), Qt.AlignRight | Qt.AlignVCenter, self.words())
        x = px(2)
        for text, w in zip(caps, self._widths()):
            p.setPen(QPen(QColor(t["line"] if self.underMouse() else t["cap_edge"]), 1))
            p.setBrush(QColor(t["cap"]))
            p.drawRoundedRect(QRectF(x + 0.5, y + 0.5, w - 1, h - 1), 3, 3)
            p.drawLine(QPointF(x + 2, y + h - 1.5), QPointF(x + w - 2, y + h - 1.5))
            p.setPen(QColor(t["fg"] if self.isEnabled() else t["fg_dis"]))
            p.drawText(QRectF(x, y, w, h - 1), Qt.AlignCenter, text)
            x += w + px(4)
        if self._recording or self.hasFocus():
            _focus_ring(p, QRectF(self.rect()).adjusted(.5, .5, -.5, -.5), 4)
        p.end()


class StateLabel(QLabel):
    """Words behind a dot in the colour of how it stands (``_level``: ok | warn | err | off)."""

    def __init__(self, wrap=False):
        super().__init__("")
        self.setTextFormat(Qt.PlainText)
        self.setObjectName("setstate")
        self.setWordWrap(wrap)
        on_zoom(self, lambda z: self.setContentsMargins(round(14 * z), 0, 0, 0))

    def natural_width(self) -> int:
        fm = self.fontMetrics()
        return max(fm.horizontalAdvance(line) for line in self.text().split("\n")) + px(14) + 2

    def paintEvent(self, e):
        super().paintEvent(e)
        if not self.text():
            return
        t, d, fm = tones(), px(6), self.fontMetrics()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor({"ok": t["ok"], "warn": t["warn"], "err": t["err"]}.get(self.__dict__.get("_level", ""), t["line"])))
        lines = 1 if not self.wordWrap() else max(1, round(self.height() / max(1, fm.lineSpacing())))
        y = self.height() / 2 if lines == 1 else fm.lineSpacing() / 2
        p.drawEllipse(QRectF(0, y - d / 2 + 0.5, d, d))
        p.end()


class DiskBar(QWidget):
    """How full something is: a thin line."""

    def __init__(self):
        super().__init__()
        self.share = None
        self.hide()

    def set_share(self, share):
        if share != self.share:
            self.share = share
            self.update()
        if self.isHidden() != (share is None):
            self.setVisible(share is not None)

    def paintEvent(self, _e):
        t, p = tones(), QPainter(self)
        p.fillRect(self.rect(), QColor(t["edge"]))
        p.fillRect(QRectF(0, 0, self.width() * max(0.0, min(1.0, self.share or 0.0)), self.height()), QColor(t["dim"]))
        p.end()


class Field(QWidget):
    """An input with its name above it."""

    def __init__(self, name: str, control, width: int):
        super().__init__()
        self.name, self.control, self._w = _label(name, "setnote"), control, width
        control.setAccessibleName(name)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)
        lay.addWidget(self.name)
        lay.addWidget(control)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

    def natural_width(self) -> int:
        return px(self._w)

    def minimumSizeHint(self):
        return QSize(px(min(self._w, 100)), super().minimumSizeHint().height())


class Steps(QWidget):
    """Numbered steps from one text of the model ("intro\\n1. …\\n2. …\\noutro"), each with the controls that belong to it
    below. The text stays the model's (all its languages), only its lines are laid out here."""

    def __init__(self, below: dict):
        """``below``: {number of a step: its widget}."""
        super().__init__()
        self._text, self._below = "", below
        self._labels, self._lay = [], _Slots(self)
        for w in below.values():
            self._lay.addWidget(w)
        self._lines = []                       # [(number or 0, label of the number or None, label)]

    def text(self):
        return self._text

    def setText(self, text):
        if text == self._text:
            return
        self._text = text
        for _n, a, b in self._lines:
            for w in (a, b):
                if w is not None:
                    self._lay.removeWidget(w)
                    w.hide()
                    w.deleteLater()
        self._lines = []
        for line in text.split("\n"):
            m = re.match(r"\s*(\d+)[.)、．]\s*(.*)", line)
            words = m.group(2) if m else line.strip()
            if not words:
                continue
            number = _label(m.group(1), "setnote") if m else None
            label = _label(words, "setstep" if m else "setnote", wrap=True)
            for w in (number, label):
                if w is not None:
                    self._lay.addWidget(w)
                    w.show()
            self._lines.append((int(m.group(1)) if m else 0, number, label))
        self._lay.invalidate()

    def least(self):
        return px(28) + max([px(100)] + [w.minimumSizeHint().width() for w in self._below.values()])

    def place(self, w, apply):
        y, left = 0, set(self._below)

        def put(n, y):
            inner = self._below[n]
            left.discard(n)
            h = inner.heightForWidth(w - px(28))
            if h <= 0:
                return y
            if apply:
                inner.setGeometry(px(28), y + px(6), w - px(28), h)
            return y + px(6) + h
        last = max((n for n, _a, _b in self._lines), default=0)
        for i, (n, number, label) in enumerate(self._lines):
            x = px(28) if n else 0
            width = min(w - x, px(NOTE_MAX))
            h = label.heightForWidth(width)
            if i:
                y += px(12 if n else 8)
            if apply:
                label.setGeometry(x, y, width, h)
                if number is not None:
                    number.setGeometry(0, y, px(24), number.sizeHint().height() + 1)
            y += h
            if n in self._below:
                y = put(n, y)
            if n and n == last:                 # a step the text does not have (yet): its controls are never lost
                for k in sorted(left):
                    y = put(k, y)
        for k in sorted(left):
            y = put(k, y + px(6))
        return y


class SignButton(QPushButton):
    """A sign without a frame at the end of a row (open / shut, back to the default)."""

    def __init__(self, glyph, name="setsign"):
        super().__init__()
        self.setObjectName(name)
        self.setFlat(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.sign(glyph)

    def sign(self, glyph):
        set_glyph(self, glyph, tone="dim")

    def say(self, tip):
        if self.toolTip() != tip:
            self.setToolTip(tip)
            self.setAccessibleName(tip)


class Box(QWidget):
    """A row of controls that knows how much it wants."""

    def __init__(self, spacing=8):
        super().__init__()
        self.flow = FlowRow(self, spacing=spacing)
        self.flow.line_gap = 8

    def add(self, w):
        self.flow.addWidget(w)
        return w

    def natural(self) -> int:
        return self.flow.sizeHint().width() if self.flow._shown() else 0

    def heightForWidth(self, w):
        return self.flow.heightForWidth(max(1, w)) if self.flow._shown() else 0


class Row(QWidget):
    """name | explanation | controls | arrow | back to the default. Narrow: the explanation below the name; controls that
    leave it no room go on a line of their own. ``connection``: … | state | last | button | arrow.
    ``bare``: among other text of a page – no edge of its own, no arrows, the controls end with the line."""

    def __init__(self, name, note="", depth=0, height=40, badge="", icon="", connection=False, bare=False):
        super().__init__()
        self.setObjectName("setrow")
        self.setProperty("class", "setrow")
        self.setAttribute(Qt.WA_Hover)
        self._lay = _Slots(self)
        self.depth, self.min_h, self.icon, self.connection = depth, height, icon, connection
        self.line, self.bare, self.edge = True, bare, 0 if bare else EDGE
        self.name = self._new(_label(name, "setname", wrap=True))
        self.badge = self._new(_label(badge, "setbadge")) if badge else None
        self.note = self._new(_label(note, "setnote", wrap=True))
        self.note.setVisible(bool(note))
        self.lines = [self.note]                   # what stands where the explanation stands, from the top
        self.bar = None
        self.ctl = self._new(Box())
        self.state = self.last = None
        self.arrow = self.back = self.body = None
        self.on_flip = None
        self.opened = False                       # the fold below it
        self.on_name = None                        # a click on the name (switches)

    def _new(self, w):
        self._lay.addWidget(w)
        return w

    # ---- parts
    def add_line(self, w):
        self.lines.append(self._new(w))
        return w

    def add_bar(self):
        self.bar = self._new(DiskBar())
        return self.bar

    def add_back(self, tip, clicked):
        if self.back is None:
            self.back = self._new(SignButton("undo"))
            self.back.clicked.connect(lambda _c=False: clicked())
        self.back.say(tip)
        return self.back

    def set_body(self, body):
        """``body`` opens below the row with an arrow."""
        self.body, body._row = body, self
        self.arrow = self._new(SignButton("chevron_down", "fold"))
        self.arrow.setProperty("arrow", True)
        self.arrow._dbdms_fold = body
        self.arrow.say(_("Mehr dazu"))
        self.arrow.clicked.connect(lambda _c=False: self.flip())
        body.hide()

    def away(self) -> bool:
        """Hidden on purpose (a widget nobody has shown yet counts as hidden for Qt too)."""
        return self.isHidden() and self.testAttribute(Qt.WA_WState_ExplicitShowHide)

    def flip(self):
        if not self.away():
            self.open_body(not self.opened)

    def open_body(self, on):
        if self.body is None or self.opened == on:
            return
        self.opened = on                          # stays what it was while the row itself is hidden
        self.body.setVisible(on and not self.away())
        self.arrow.sign("chevron_up" if on else "chevron_down")
        self.arrow.say(_("Zuklappen") if on else _("Mehr dazu"))
        if self.on_flip:
            self.on_flip()
        self.update()

    # ---- geometry
    def least(self):
        return px(2 * self.edge + 72) + max(px(110), min(px(240), self.ctl.flow.minimumSize().width() - px(72)))

    def _notes(self, x, y, w, apply):
        """The lines at the explanation's place; their height."""
        top, w = y, min(w, px(NOTE_MAX))
        shown = [n for n in self.lines if not n.isHidden()]
        if self.bar is not None and not self.bar.isHidden():
            if apply:
                self.bar.setGeometry(x, y + px(2), min(w, px(320)), max(3, px(4)))
            y += px(11)
        for i, n in enumerate(shown):
            y += px(2) if i else 0
            h = n.heightForWidth(w) if n.wordWrap() else n.sizeHint().height()
            if apply:
                n.setGeometry(x, y, w, h)
            y += h
        return y - top

    def place(self, w, apply):
        x0, right = px(self.edge), w - px(self.edge)
        inner = right - x0
        wide = inner >= px(WIDE_FROM)
        sign_w, sign_h = px(20), px(24)
        back_x = right - sign_w
        arrow_x = back_x if self.connection else back_x - px(36)
        end = right if self.bare else arrow_x - px(16)                # where the controls end
        cw = min(self.ctl.natural(), right - x0)
        name_x = x0 + px(INDENT) * self.depth
        icon_x = name_x
        if self.icon:
            name_x += px(28)
        note_x = x0 + px(NAME_W + GAP) if wide else name_x
        state = self.state if self.state is not None and not self.state.isHidden() else None
        last = self.last if self.last is not None and self.last.text() else None
        if self.connection and wide:
            cols = max(cw, px(96))
            last_x = end - cols - px(16 + 112)
            state_x = last_x - px(160)
            room = state_x - px(GAP) - note_x
        else:
            room = end - (cw + px(GAP) if cw else 0) - note_x
        below = bool(cw) and room < px(NOTE_MIN)
        if below:
            room = end - note_x
        name_w = (note_x - px(GAP) if wide else note_x + room) - name_x
        badge_w = self.badge.sizeHint().width() + px(8) if self.badge is not None else 0
        name_one = self.name.fontMetrics().horizontalAdvance(self.name.text()) + 3
        name_real = min(name_w - badge_w, name_one)
        name_h = self.name.heightForWidth(max(1, name_real))
        notes_h = self._notes(0, 0, room, False)
        state_h = 0
        ctl_w = min(cw, right - note_x) if below else cw
        ctl_h = self.ctl.heightForWidth(ctl_w) if cw else 0
        if wide:
            pad, text_h = px(6), max(name_h, notes_h)
        else:
            pad, text_h = px(7), name_h + (px(1) + notes_h if notes_h else 0)
            if state is not None:
                state_h = px(3) + state.sizeHint().height()
                text_h += state_h
        main = max(text_h, 0 if below else ctl_h, sign_h if self.arrow is not None else 0)
        tall = wide and notes_h > px(64)                              # a long text: name and controls stay at its top
        low = px(self.min_h if wide else max(self.min_h, 48))        # narrow: the same with and without an explanation
        h = max(0 if below else low, main + 2 * pad)
        full = h + (ctl_h + px(8) if below else 0)
        if not apply:
            return full

        def mid(part):                                                # the top of a part of this height
            return pad + (px(2) if part < sign_h else 0) if tall else (h - part) // 2
        if wide:
            y = mid(name_h)
            self._notes(note_x, (h - notes_h) // 2, room, True)
        else:
            y = (h - text_h) // 2
            self._notes(note_x, y + name_h + px(1), room, True)
        self.name.setGeometry(name_x, y, name_real, name_h)
        self._icon_at = QPointF(icon_x, y + (min(name_h, self.name.fontMetrics().height() + 2) - px(16)) / 2)
        if self.badge is not None:
            bh = self.badge.sizeHint().height()
            self.badge.setGeometry(name_x + name_real + px(8), y + (name_h - bh) // 2 + 1, badge_w - px(8), bh)
        if state is not None:
            sh = state.sizeHint().height()
            if wide:
                state.setGeometry(state_x, (h - sh) // 2, last_x - px(8) - state_x, sh)
            else:
                state.setGeometry(name_x, y + text_h - state_h + px(3), room, sh)
        if self.last is not None:
            lh = self.last.sizeHint().height()
            if _shown(self.last, wide and last is not None):
                self.last.setGeometry(last_x, (h - lh) // 2, px(112), lh)
        cy = mid(ctl_h) + ctl_h // 2 if cw and not below else mid(sign_h) + sign_h // 2
        if cw:
            if below:
                self.ctl.setGeometry(note_x, h - px(2), ctl_w, ctl_h)
            else:
                self.ctl.setGeometry(end - cw, mid(ctl_h), cw, ctl_h)
        else:
            self.ctl.setGeometry(0, 0, 0, 0)
        for b, x in ((self.arrow, arrow_x), (self.back, back_x)):
            if b is not None:
                b.setGeometry(x, cy - sign_h // 2, sign_w, sign_h)
        return full

    # ---- looks and the mouse
    _icon_at = QPointF(0, 0)

    def paintEvent(self, _e):
        t, p = tones(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        found = bool(self.property("found"))
        if found or self.underMouse() and not self.bare:
            p.setPen(QPen(QColor(t["accent"]), 1) if found else Qt.NoPen)
            p.setBrush(QColor(t["row_hover"]))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(.5, .5, -.5, -1.5), 4, 4)
        if self.line and not found:
            p.fillRect(QRectF(px(self.edge), self.height() - 1, self.width() - 2 * px(self.edge), 1), QColor(t["hair"]))
        if self.icon:
            colour = t["dim"] if self.isEnabled() else t["fg_dis"]
            p.drawPixmap(self._icon_at, qt_icons.pixmap(self.icon, colour, px(16), self.devicePixelRatioF()))
        p.end()

    def mousePressEvent(self, e):
        self._pressed = e.button() == Qt.LeftButton
        e.accept()

    def mouseReleaseEvent(self, e):
        if not self.__dict__.pop("_pressed", False) or not self.rect().contains(e.position().toPoint()):
            return
        if self.on_name is not None and self.name.geometry().contains(e.position().toPoint()):
            self.on_name()
        elif self.arrow is not None and self.on_name is None and not self.arrow.isHidden():
            self.flip()


class Part(QWidget):
    """What stands below a row: a small label on the names' column, its content on that of the explanations."""

    def __init__(self, label="", depth=1):
        super().__init__()
        self._lay = _Slots(self)
        self.depth, self.line = depth, True
        self.label = _label(label, "setnote", wrap=True)
        self.label.setVisible(bool(label))
        self._lay.addWidget(self.label)
        self.items = []

    def add(self, w):
        self.items.append(w)
        self._lay.addWidget(w)
        return w

    def filled(self) -> bool:
        """Something of it can be seen (its label alone says nothing)."""
        return any(not w.isHidden() and not (isinstance(w, Box) and not w.natural()) for w in self.items)

    def least(self):
        return px(2 * EDGE + INDENT) + max([px(100)] + [w.minimumSizeHint().width() for w in self.items if not isinstance(w, QLabel)])

    def place(self, w, apply):
        x0, right = px(EDGE), w - px(EDGE)
        wide = right - x0 >= px(WIDE_FROM)
        lx = x0 + px(INDENT) * self.depth
        x = x0 + px(NAME_W + GAP) if wide else lx
        y = px(9)
        lh = 0
        if not self.label.isHidden():
            lw = (x0 + px(NAME_W) if wide else right) - lx
            lh = self.label.heightForWidth(lw)
            if apply:
                self.label.setGeometry(lx, y, lw, lh)
            if not wide:
                y += lh + px(4)
        top = y
        for it in self.items:
            if it.isHidden():
                continue
            iw = right - x
            if isinstance(it, QLabel):
                iw = min(iw, px(NOTE_MAX))
            ih = it.heightForWidth(iw) if it.hasHeightForWidth() or isinstance(it, Box) else it.sizeHint().height()
            if ih <= 0:
                continue
            if y > top:
                y += px(8)
            if apply:
                it.setGeometry(x, y, iw, ih)
            y += ih
        if wide:
            y = max(y, px(9) + lh)
        elif y == top and not lh:
            return 0
        return y + px(11)

    def paintEvent(self, _e):
        if self.line and self.height() > 2:
            p = QPainter(self)
            p.fillRect(QRectF(px(EDGE), self.height() - 1, self.width() - 2 * px(EDGE), 1), QColor(tones()["hair"]))
            p.end()


def column(parent, *widgets):
    lay = QVBoxLayout(parent)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)
    for w in widgets:
        lay.addWidget(w)
    return lay


class GroupHead(QWidget):
    """A group's title and what it is about, on the same columns as its rows; the line below it is a bit stronger."""

    def __init__(self, title, note=""):
        super().__init__()
        self._lay = _Slots(self)
        self.title, self.note = _label(title, "setgroup"), _label(note, "setnote", wrap=True)
        for w in (self.title, self.note):
            self._lay.addWidget(w)
        self.note.setVisible(bool(note))

    def text(self):
        return self.title.text()

    def least(self):
        return px(2 * EDGE) + self.title.sizeHint().width()

    def place(self, w, apply):
        x0, right = px(EDGE), w - px(EDGE)
        tw, th = self.title.sizeHint().width(), self.title.sizeHint().height()
        wide = right - x0 >= px(WIDE_FROM)
        x = x0 + (max(px(NAME_W + GAP), tw + px(GAP)) if wide else tw + px(GAP))
        top, y = px(24), px(24) + th
        if not self.note.isHidden():
            beside = right - x >= min(px(NOTE_MIN), self.note.fontMetrics().horizontalAdvance(self.note.text()) + 4)
            nx, nw = (x, right - x) if beside else (x0, right - x0)
            nh = self.note.heightForWidth(nw)
            base = self.title.fontMetrics().ascent() - self.note.fontMetrics().ascent() + (
                (th - self.title.fontMetrics().height()) // 2)
            ny = top + base if beside else y + px(2)
            if apply:
                self.note.setGeometry(nx, ny, nw, nh)
            y = max(y, ny + nh)
        if apply:
            self.title.setGeometry(x0, top, tw, th)
        return y + px(9)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(QRectF(px(EDGE), self.height() - 1, self.width() - 2 * px(EDGE), 1), QColor(tones()["edge"]))
        p.end()


class TableHead(QWidget):
    """The names of the columns of a table of connections – only where the rows show these columns."""

    def __init__(self, names, row):
        super().__init__()
        self._lay, self._row = _Slots(self), row
        self.labels = [_label(n, "setcol") for n in names]
        for w in self.labels:
            self._lay.addWidget(w)

    def least(self):
        return 0

    def place(self, w, apply):
        x0, right = px(EDGE), w - px(EDGE)
        wide = right - x0 >= px(WIDE_FROM)
        if apply:
            for lab in self.labels:
                _shown(lab, wide)
        if not wide:
            return 0
        end = right - px(36)
        last = end - max(self._row.ctl.natural(), px(96)) - px(16 + 112)
        if apply:
            for lab, x in zip(self.labels, (x0, x0 + px(NAME_W + GAP), last - px(160), last)):
                lab.setGeometry(QRect(x, 0, lab.sizeHint().width(), px(28)))
        return px(29)

    def paintEvent(self, _e):
        if self.height() > 2:
            p = QPainter(self)
            p.fillRect(QRectF(px(EDGE), self.height() - 1, self.width() - 2 * px(EDGE), 1), QColor(tones()["hair"]))
            p.end()


class Head(QWidget):
    """The title of an area, its state in one sentence and a line below."""

    def __init__(self):
        super().__init__()
        self._lay = _Slots(self)
        self.title, self.words = _label("", "settitle"), _label("", "setsentence", wrap=True)
        for w in (self.title, self.words):
            self._lay.addWidget(w)
        self.tools_w = 0                          # px kept free on the right of the title
        self.words_full = False                   # the sentence may run below the tools
        self.tools_h = 0                          # > 0: the tools stand below the title, beside the sentence, this high
        self.small = False                        # one of several below a bigger one (what a search found)

    def set_small(self, small):
        if small != self.small:
            self.small = small
            self.title.setProperty("class", "setheading" if small else "settitle")
            self.title.style().unpolish(self.title)
            self.title.style().polish(self.title)
            self._lay.invalidate()

    def show_words(self, title, words):
        if (self.title.text(), self.words.text()) != (title, words):
            _set(self.title, title)
            _set(self.words, words)
            self.words.setVisible(bool(words))

    def least(self):
        return px(2 * EDGE + 120)

    def place(self, w, apply):
        x0, right = px(EDGE), w - px(EDGE)
        room = right - x0 - self.tools_w
        th = self.title.sizeHint().height()
        ww = right - x0 if self.words_full else room
        wh = self.words.heightForWidth(max(1, ww)) if self.words.text() else self.words.fontMetrics().height()
        wh = max(wh, self.tools_h)
        top = px(16)
        if self.small:
            if apply:
                self.title.setGeometry(x0, top + px(4), right - x0, th)
            return top + px(4) + th
        wy = top + th + px(4)
        if apply:
            self.title.setGeometry(x0, top, max(1, right - x0 if self.tools_h else room), th)
            self.words.setGeometry(x0, wy, max(1, ww), wh)
        return wy + wh + px(16)

    def paintEvent(self, _e):
        if self.small:
            return
        p = QPainter(self)
        p.fillRect(QRectF(px(EDGE), self.height() - 1, self.width() - 2 * px(EDGE), 1), QColor(tones()["edge"]))
        p.end()


class ElideLabel(QLabel):
    """One line that ends in "…" where it does not fit; then its tooltip says all of it."""

    def __init__(self, text="", cls=""):
        super().__init__(text)
        self.setTextFormat(Qt.PlainText)
        self.setProperty("class", cls)

    def minimumSizeHint(self):
        return QSize(0, super().minimumSizeHint().height())

    def paintEvent(self, e):
        fm = self.fontMetrics()
        fits = fm.horizontalAdvance(self.text()) <= self.width()
        if self.toolTip() != ("" if fits else self.text()):
            self.setToolTip("" if fits else self.text())
        if fits:
            return super().paintEvent(e)
        p = QPainter(self)
        p.setPen(self.palette().color(self.foregroundRole()))
        p.drawText(self.rect(), Qt.AlignLeft | Qt.AlignVCenter, fm.elidedText(self.text(), Qt.ElideRight, self.width()))
        p.end()


class QuietCombo(QComboBox):
    """A choice box whose value ends in "…" where it is too long; the open list shows every entry in full. ``short``: what a
    value is called while the list is shut, by its place."""

    short = ()

    def closed_text(self, i) -> str:
        return _(self.short[i]) if 0 <= i < len(self.short) else self.itemText(i)

    def sizeHint(self):
        fm = self.fontMetrics()
        longest = max((fm.horizontalAdvance(self.closed_text(i)) for i in range(self.count())), default=0)
        return QSize(longest + px(48), super().sizeHint().height())

    def minimumSizeHint(self):
        return QSize(px(60), super().minimumSizeHint().height())

    def paintEvent(self, _e):
        p, opt = QStylePainter(self), QStyleOptionComboBox()
        self.initStyleOption(opt)
        room = self.style().subControlRect(QStyle.CC_ComboBox, opt, QStyle.SC_ComboBoxEditField, self).width() - 4
        opt.currentText = self.fontMetrics().elidedText(self.closed_text(self.currentIndex()), Qt.ElideRight, room)
        p.drawComplexControl(QStyle.CC_ComboBox, opt)
        p.drawControl(QStyle.CE_ComboBoxLabel, opt)
        p.end()

    def showPopup(self):
        self.view().setMinimumWidth(max(self.width(), self.view().sizeHintForColumn(0) + px(24)))
        super().showPopup()


def quiet_combo(on_pick, short=()) -> QComboBox:
    """A choice box of a row: as wide as its entries need, within bounds."""
    w = guard_wheel(QuietCombo())
    w.short = short
    w.setProperty("class", "quiet")
    w.setSizeAdjustPolicy(QComboBox.AdjustToContents)
    on_zoom(w, lambda z: (w.setMinimumWidth(round(136 * z)), w.setMaximumWidth(round(260 * z))))
    w.activated.connect(on_pick)
    return w


def line_edit() -> QLineEdit:
    w = QLineEdit()
    w.setProperty("class", "quiet")
    return w


__all__ = ("Box", "DiskBar", "ElideLabel", "Field", "GroupHead", "Head", "KeyCaps", "Looks", "Part", "QuietSwitch", "Row", "Segment",
           "SignButton", "StateLabel", "Steps", "TableHead", "TickButton", "column", "line_edit", "px", "quiet_combo", "tones")
