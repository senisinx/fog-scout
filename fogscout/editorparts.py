"""FSC-0110 (owner's pick, entwurf-reiter): what the pages of the big editor's column are made of – one grid, a symbol to the left
of each word, a small heading above each group. The colour row is the picture editor's too.

* ``Tiles``: one of a few, all of them seen – to the program a choice box (the same methods, the same signal);
* ``BoxCards``: the censor boxes of the clip, the marked one with what can be done to it;
* ``SourceBox``: a source of sound, on or off by a click on it; ``ColourRow``: the fixed colours and a free one, picked in the
  column itself – no window of its own.

Texts never get cut off: a grid takes fewer columns when a word does not fit (qt_layouts.TileGrid)."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFontMetrics, QLinearGradient, QPainter, QPen
from PySide6.QtWidgets import (QAbstractButton, QCheckBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QSizePolicy, QToolButton, QVBoxLayout,
                               QWidget)

from . import annotate, qt_icons, qt_theme
from .i18n import _
from .qt_common import OwnedLabel, plain_tip
from .qt_layouts import TileGrid

GAP = 6
SWATCH = 24                          # px at text zoom 1.0


def px(size: float) -> int:
    return max(1, round(size * qt_theme.current_zoom()))


def parts_qss(c: dict, small: str, zoom: float) -> str:
    r, h = qt_theme.RADIUS, round(34 * zoom)
    return f"""
QLabel[class="group"] {{ color: {c['dim']}; font-size: {small}; }}
QLabel[class="note"] {{ color: {c['dim']}; font-size: {small}; }}
QLabel[class="off"] {{ color: {c['warn']}; }}
QFrame#rule {{ background: {c['border']}; border: none; max-height: 1px; min-height: 1px; }}
QFrame#inspector QPushButton[class~="wide"] {{ min-height: {h - 2}px; padding: 0 6px 0 8px; text-align: left; background: {c['btn']}; color: {c['fg']};
    border: 1px solid {c['border']}; border-radius: {r['l']}px; }}
QFrame#inspector QPushButton[class~="mid"] {{ padding: 0 4px; text-align: center; }}
QFrame#inspector QPushButton[class~="wide"]:hover {{ background: {c['btn_hover']}; }}
QFrame#inspector QPushButton[class~="wide"]:checked {{ color: {c['head']}; border-color: {c['accent']}; }}
QFrame#inspector QPushButton[class~="wide"]:disabled {{ background: {c['btn_dis']}; color: {c['fg_dis']}; }}
QToolButton#tile {{ min-height: {h - 2}px; padding: 0 2px; background: {c['btn']}; color: {c['fg']}; border: 1px solid {c['border']};
    border-radius: {r['l']}px; }}
QToolButton#tile[tall="true"] {{ min-height: {round(40 * zoom)}px; padding: {round(7 * zoom)}px 2px {round(4 * zoom)}px 2px; font-size: {small}; }}
QToolButton#tile:hover {{ background: {c['btn_hover']}; }}
QToolButton#tile:checked {{ color: {c['head']}; border-color: {c['accent']}; }}
QToolButton#tile:disabled {{ background: {c['btn_dis']}; color: {c['fg_dis']}; }}
QFrame#boxcard {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {r['l']}px; }}
QFrame#boxcard[marked="false"]:hover {{ background: {c['hover']}; }}
QFrame#boxcard[marked="true"] {{ border-color: {c['accent']}; }}
QFrame#boxcard QLabel {{ background: transparent; }}
QFrame#boxcard QLabel[class="off"] {{ color: {c['dim']}; }}
QFrame#inspector QPushButton#quietlink {{ background: transparent; border: none; padding: 0; color: {c['dim']}; font-size: {small}; }}
QFrame#inspector QPushButton#quietlink:hover {{ color: {c['head']}; }}
QFrame#inspector QPushButton#quietlink:disabled {{ color: {c['fg_dis']}; }}
"""


def heading(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setTextFormat(Qt.PlainText)
    lab.setProperty("class", "group")
    lab.setWordWrap(True)
    return lab


class ShortLine(OwnedLabel):
    """One line that ends in „…“ where there is no room for all of it; the whole of it is then its tooltip."""

    def __init__(self):
        super().__init__()
        self.setTextFormat(Qt.PlainText)

    def minimumSizeHint(self):                  # noqa: N802
        s = super().minimumSizeHint()
        return QSize(min(s.width(), self.fontMetrics().horizontalAdvance("…") + 2), s.height())

    def is_whole(self) -> bool:
        return self.fontMetrics().horizontalAdvance(self.text()) <= self.width()

    def shown(self) -> str:
        return self.fontMetrics().elidedText(self.text(), Qt.ElideRight, self.width())

    def paintEvent(self, _e):                   # noqa: N802
        p = QPainter(self)
        p.setPen(self.palette().color(self.foregroundRole()))
        p.drawText(self.rect(), self.alignment(), self.shown())

    def event(self, e):
        if e.type() == QEvent.ToolTip:
            self.setToolTip("" if self.is_whole() else plain_tip(self.text()))
        return super().event(e)


class StatusLine(ShortLine):
    """The status of the big editor: one line. Where it is too long, the name of the file in it (``file``) gives way first – what was
    done and what is to do next is still read –, then its end; the whole of it is the tooltip."""

    file = ""

    def minimumSizeHint(self):                  # noqa: N802 – it goes before the keys beside it
        return QLabel.minimumSizeHint(self)

    def shown(self) -> str:
        text, fm = self.text(), self.fontMetrics()
        over = fm.horizontalAdvance(text) - self.width()
        if over > 0 and self.file and self.file in text:
            room = max(fm.horizontalAdvance(self.file) - over, fm.horizontalAdvance("…" + self.file[-4:]))
            text = text.replace(self.file, fm.elidedText(self.file, Qt.ElideMiddle, room), 1)
        return fm.elidedText(text, Qt.ElideRight, self.width())


def grid(columns: int) -> TileGrid:
    """Equal widths, as many columns as every word fits into (at most ``columns``)."""
    g = TileGrid(min_width=1, columns=columns, spacing=GAP)
    g.whole_words = True
    return g


class Switch(QAbstractButton):
    """On or off, at the end of its line (qt_layouts.WrapCheck has the words). The accent is only a line: filled is the export."""

    W, H = 34, 18                    # px at text zoom 1.0

    def __init__(self, tip: str = ""):
        super().__init__()
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)                    # the keys stay with the window
        self.setToolTip(tip)

    def sizeHint(self):
        return QSize(px(self.W), px(self.H))

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        c, on, able = qt_theme.colours(qt_theme.current_dark()), self.isChecked(), self.isEnabled()
        w, h = px(self.W), px(self.H)
        x, y = (self.width() - w) / 2, (self.height() - h) / 2
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(c["accent"] if on and able else c["border"]), 1))
        p.setBrush(QColor(c["btn_hover"] if self.underMouse() and able else c["btn"] if able else c["btn_dis"]))
        p.drawRoundedRect(QRectF(x + 0.5, y + 0.5, w - 1, h - 1), (h - 1) / 2, (h - 1) / 2)
        pad = max(3, round(h * 0.2))
        d = h - 2 * pad
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["fg_dis"] if not able else c["head"] if on else c["dim"]))
        p.drawEllipse(QRectF(x + w - pad - d if on else x + pad, y + pad, d, d))


class Tiles(QWidget):
    """One of a few, side by side. The names are QComboBox's: whoever asks or sets it need not know which of the two it is."""

    currentIndexChanged = Signal(int)
    again = Signal(int)                                    # a click on the one that is chosen already

    def __init__(self, colours: dict, ratio: float, columns: int):
        super().__init__()
        self._c, self._ratio, self._now = colours, ratio, -1
        self.btns, self._data = [], []
        self._grid = grid(columns)
        self.setLayout(self._grid)

    def addItem(self, text: str, data=None, sign: str | None = None, tip: str = ""):
        b = QToolButton()
        b.setObjectName("tile")
        b.setText(text)
        b.setAccessibleName(text)
        b.setCheckable(True)
        b.setFocusPolicy(Qt.NoFocus)                       # the keys stay with the window
        b.setCursor(Qt.PointingHandCursor)
        b.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        if tip:
            b.setToolTip(tip)
        if sign:
            c = self._c
            b.setProperty("tall", "true")
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setIconSize(QSize(px(18), px(18)))
            b.setIcon(qt_icons.icon(sign, c["fg"], c["head"], c["fg_dis"], c["head"], size=px(18), ratio=self._ratio))
        b.clicked.connect(self._clicked)
        self.btns.append(b)
        self._data.append(data)
        self._grid.addWidget(b)
        if self._now < 0:
            self.setCurrentIndex(0)

    def _clicked(self):
        i = self.btns.index(self.sender())
        if i == self._now:
            self.again.emit(i)
        self.setCurrentIndex(i)

    def count(self) -> int:
        return len(self.btns)

    def itemText(self, i: int) -> str:
        return self.btns[i].text() if 0 <= i < len(self.btns) else ""

    def itemData(self, i: int):
        return self._data[i] if 0 <= i < len(self._data) else None

    def findData(self, data) -> int:
        return next((i for i, d in enumerate(self._data) if d == data), -1)

    def currentIndex(self) -> int:
        return self._now

    def currentData(self):
        return self.itemData(self._now)

    def currentText(self) -> str:
        return self.itemText(self._now)

    def setCurrentIndex(self, i: int):
        if not 0 <= i < len(self.btns):
            return
        for k, b in enumerate(self.btns):
            b.setChecked(k == i)                           # also after a second click on the chosen one
        if i != self._now:
            self._now = i
            self.currentIndexChanged.emit(i)


class BoxCard(QFrame):
    """One box: symbol, name, the time it counts for, and the bin."""

    clicked = Signal(int)
    removed = Signal(int)

    def __init__(self, colours: dict, ratio: float, below: QWidget | None = None, bin_btn: QToolButton | None = None):
        super().__init__()
        self.setObjectName("boxcard")
        self._c, self._ratio, self.index = colours, ratio, -1
        self.setProperty("marked", "true" if below is not None else "false")
        if below is None:
            self.setCursor(Qt.PointingHandCursor)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 6, 6, 6 if below is None else 8)
        lay.setSpacing(8)
        line = QHBoxLayout()
        line.setSpacing(8)
        self.sign, self.name, self.time = QLabel(), QLabel(), QLabel()
        words = QVBoxLayout()
        words.setSpacing(0)
        for lab in (self.name, self.time):
            lab.setTextFormat(Qt.PlainText)
            lab.setWordWrap(True)
            words.addWidget(lab)
        self.time.setProperty("class", "note")
        self.bin = bin_btn if bin_btn is not None else bin_button(colours, ratio)
        self.bin.clicked.connect(self._remove)
        line.addWidget(self.sign)
        line.addLayout(words, 1)
        line.addWidget(self.bin)
        lay.addLayout(line)
        if below is not None:
            lay.addWidget(below)

    def show_box(self, index: int, sign: str, name: str, time: str, on: bool):
        self.index = index
        self.sign.setPixmap(qt_icons.pixmap(sign, self._c["fg" if on else "dim"], px(17), self._ratio))
        self.name.setText(name)
        self.time.setText(time)
        word = "" if on else "off"
        if self.name.property("class") != word:
            self.name.setProperty("class", word)
            self.name.style().unpolish(self.name)
            self.name.style().polish(self.name)
        self.bin.setAccessibleName(f"{name}: " + _("Kasten entfernen"))

    def _remove(self):
        self.removed.emit(self.index)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.clicked.emit(self.index)
        e.accept()


def bin_button(colours: dict, ratio: float) -> QToolButton:
    b = QToolButton()
    b.setObjectName("quietbtn")
    b.setIcon(qt_icons.icon("trash", colours["dim"], colours["head"], colours["fg_dis"], size=px(16), ratio=ratio))
    b.setIconSize(QSize(px(16), px(16)))
    b.setFocusPolicy(Qt.NoFocus)
    b.setToolTip(_("Diesen Kasten entfernen (Strg+Z holt ihn zurück)."))
    return b


class BoxCards(QWidget):
    """The boxes one below the other; the marked one has a card of its own (``tools`` in it), put where its place is."""

    picked = Signal(int)
    removed = Signal(int)

    def __init__(self, colours: dict, ratio: float, tools: QWidget, bin_btn: QToolButton):
        super().__init__()
        self._c, self._ratio, self._seen = colours, ratio, None
        self.rows = []
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._lay.setSpacing(GAP)
        self.marked = BoxCard(colours, ratio, tools, bin_btn)
        self.marked.removed.connect(self.removed)
        self._lay.addWidget(self.marked)

    def show_boxes(self, boxes: list, marked: int | None, on: bool):
        """``boxes``: (symbol, name, time) of each; ``on``: they are applied."""
        now = (list(boxes), marked, on)
        if now == self._seen:
            return
        self._seen = now
        while len(self.rows) < len(boxes):
            row = BoxCard(self._c, self._ratio)
            row.clicked.connect(self.picked)
            row.removed.connect(self.removed)
            self.rows.append(row)
            self._lay.addWidget(row)
        for i, row in enumerate(self.rows):
            if i < len(boxes):
                row.show_box(i, *boxes[i], on)
            row.setVisible(i < len(boxes) and i != marked)
        there = marked is not None and 0 <= marked < len(boxes)
        self._lay.removeWidget(self.marked)
        self._lay.insertWidget(marked if there else 0, self.marked)
        if there:
            self.marked.show_box(marked, *boxes[marked], on)
        self.marked.setVisible(there)


class SourceBox(QCheckBox):
    """A source of sound: its symbol, its name and below it what is the matter with it. A click turns it off and on; ``text()`` is
    the whole of it for a screen reader."""

    def __init__(self, sign: str, colours: dict, ratio: float):
        super().__init__()
        self._sign, self._c, self._ratio = sign, colours, ratio
        self.name, self.note = "", ""
        self.setCursor(Qt.PointingHandCursor)

    def show_state(self, name: str, note: str):
        if (name, note) != (self.name, self.note):
            self.name, self.note = name, note
            self.updateGeometry()
            self.update()

    def said(self) -> str:
        return self.note or ("" if self.isChecked() else _("aus"))

    def _small(self):
        f = self.font()
        f.setPixelSize(max(8, px(qt_theme.TYPE["label"])))
        return f

    def sizeHint(self):
        self.ensurePolished()
        fm, small = self.fontMetrics(), QFontMetrics(self._small())
        wide = max(fm.horizontalAdvance(self.name), small.horizontalAdvance(self.note), small.horizontalAdvance(_("aus")))
        return QSize(px(18) + 8 + wide + 2, max(px(36), fm.height() + small.height() + 4))

    minimumSizeHint = sizeHint

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _e):
        c, on = self._c, self.isChecked() and self.isEnabled()
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        size = px(18)
        y = (self.height() - size) / 2
        colour = c["head"] if on and self.underMouse() else c["fg"] if on else c["dim"]
        p.drawPixmap(QPointF(0, y), qt_icons.pixmap(self._sign, colour, size, self._ratio))
        if not on:                                         # crossed out: not in the clip
            for back, wide in ((True, 4.4), (False, 1.8)):
                p.setPen(QPen(QColor(c["panel"] if back else colour), wide * size / 24, Qt.SolidLine, Qt.RoundCap))
                p.drawLine(QPointF(size * 0.14, y + size * 0.14), QPointF(size * 0.86, y + size * 0.86))
        x, said = size + 8, self.said()
        fm = self.fontMetrics()
        p.setPen(QColor(c["fg"] if on else c["dim"]))
        if not said:
            p.drawText(QRectF(x, 0, self.width() - x, self.height()), Qt.AlignLeft | Qt.AlignVCenter, self.name)
            return
        small = self._small()
        p.setFont(small)
        low = p.fontMetrics().height()
        top = (self.height() - fm.height() - low) / 2
        p.setPen(QColor(c["dim"]))
        p.drawText(QRectF(x, top + fm.height(), self.width() - x, low), Qt.AlignLeft | Qt.AlignVCenter, said)
        p.setFont(self.font())
        p.setPen(QColor(c["fg"] if on else c["dim"]))
        p.drawText(QRectF(x, top, self.width() - x, fm.height()), Qt.AlignLeft | Qt.AlignVCenter, self.name)


class Swatch(QAbstractButton):
    """A colour; the chosen one has a ring. Without a colour: the way to a free one."""

    def __init__(self, colour: str | None):
        super().__init__()
        self.colour = colour
        self.setCheckable(True)
        self.setFocusPolicy(Qt.NoFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)

    def sizeHint(self):
        return QSize(px(SWATCH) + 6, px(SWATCH) + 6)

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        c = qt_theme.colours(qt_theme.current_dark())
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        d = px(SWATCH)
        r = QRectF((self.width() - d) / 2, (self.height() - d) / 2, d, d)
        p.setPen(QPen(QColor(c["dim"] if self.underMouse() else c["border"]), 1))
        p.setBrush(QColor(self.colour or c["btn"]))
        p.drawEllipse(r.adjusted(0.5, 0.5, -0.5, -0.5))
        if self.objectName() == "free":
            dark = self.colour is not None and qt_theme.luminance(self.colour) > 0.3
            s = round(d * 0.62)
            pm = qt_icons.pixmap("picker", "#000000" if dark else "#ffffff" if self.colour else c["fg"], s, self.devicePixelRatioF())
            p.drawPixmap(QPointF((self.width() - s) / 2, (self.height() - s) / 2), pm)
        if self.isChecked():
            p.setPen(QPen(QColor(c["head"]), 2))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(r.adjusted(-2, -2, 2, 2))


class _Field(QWidget):
    """A surface the mouse is drawn over: ``moved`` with the two shares (0 … 1) while it is, ``let_go`` at the end."""

    moved = Signal(float, float)
    let_go = Signal()

    def __init__(self, height: int):
        super().__init__()
        self.hue, self.at = 0.0, (0.0, 0.0)
        self.setFixedHeight(px(height))
        self.setCursor(Qt.CrossCursor)

    def _to(self, e):
        w, h = max(1, self.width() - 1), max(1, self.height() - 1)
        self.moved.emit(min(1.0, max(0.0, e.position().x() / w)), min(1.0, max(0.0, e.position().y() / h)))

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._to(e)

    def mouseMoveEvent(self, e):
        if e.buttons() & Qt.LeftButton:
            self._to(e)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.let_go.emit()

    def _knob(self, p, x, y, r):
        for colour, wide in (("#000000", 4), ("#ffffff", 2)):
            p.setPen(QPen(QColor(colour), wide))
            p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(min(max(x, r + 2), self.width() - r - 2), min(max(y, r + 2), self.height() - r - 2)), r, r)


class _Shades(_Field):
    """Of one hue: to the right more of it, down darker."""

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        across, down = QLinearGradient(0, 0, self.width(), 0), QLinearGradient(0, 0, 0, self.height())
        across.setColorAt(0, QColor("#ffffff"))
        across.setColorAt(1, QColor.fromHsvF(min(self.hue, 0.9999), 1, 1))
        down.setColorAt(0, QColor(0, 0, 0, 0))
        down.setColorAt(1, QColor(0, 0, 0, 255))
        for brush in (across, down):
            p.fillRect(self.rect(), brush)
        self._knob(p, self.at[0] * self.width(), self.at[1] * self.height(), px(5))


class _Hues(_Field):
    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        across = QLinearGradient(0, 0, self.width(), 0)
        for k in range(7):
            across.setColorAt(k / 6, QColor.fromHsvF((k / 6) % 1.0, 1, 1))
        p.fillRect(self.rect(), across)
        self._knob(p, self.hue * self.width(), self.height() / 2, px(5))


class ColourPick(QFrame):
    """A free colour: a field of shades, a strip of hues, and its number. ``picked`` when the mouse lets go, or with Enter."""

    picked = Signal(str)

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 2, 0, 0)
        lay.setSpacing(GAP)
        self.shades, self.hues = _Shades(110), _Hues(16)
        self.shades.setAccessibleName(_("Sättigung und Helligkeit"))
        self.hues.setAccessibleName(_("Farbton"))
        self.number = QLineEdit()
        self.number.setMaxLength(7)
        self.number.setFocusPolicy(Qt.ClickFocus)
        self.number.setToolTip(_("Die Farbe als Zahl, z. B. #ff8800 – Eingabetaste übernimmt sie."))
        self.number.setAccessibleName(_("Freie Farbe"))
        for w in (self.shades, self.hues, self.number):
            lay.addWidget(w)
        self.shades.moved.connect(self._shade)
        self.hues.moved.connect(self._hue)
        self.shades.let_go.connect(self._done)
        self.hues.let_go.connect(self._done)
        self.number.returnPressed.connect(self._typed)
        self.set_colour("#ff8800")

    def colour(self) -> str:
        s, dark = self.shades.at
        return QColor.fromHsvF(min(self.hues.hue, 0.9999), s, 1.0 - dark).name()

    def set_colour(self, colour: str):
        q = QColor(colour)
        if q.hsvHueF() >= 0:                               # a grey has none: the strip stays where it is
            self.hues.hue = self.shades.hue = q.hsvHueF()
        self.shades.at = (q.hsvSaturationF(), 1.0 - q.valueF())
        self.number.setText(q.name())
        self.shades.update()
        self.hues.update()

    def _shade(self, x, y):
        self.shades.at = (x, y)
        self.number.setText(self.colour())
        self.shades.update()

    def _hue(self, x, _y):
        self.hues.hue = self.shades.hue = x
        self.number.setText(self.colour())
        self.shades.update()
        self.hues.update()

    def _done(self):
        self.picked.emit(self.colour())

    def _typed(self):
        colour = qt_theme.norm_hex(self.number.text())
        if colour is None:
            self.number.setText(self.colour())             # no colour: the one that counts
            return
        self.set_colour(colour)
        self.picked.emit(colour)


class ColourRow(QWidget):
    """The colours of a drawing: the fixed ones (annotate.COLOURS) and a free one, which is remembered (``free_changed``)."""

    chosen = Signal(str)
    free_changed = Signal(str)

    def __init__(self):                                    # slots are bound methods, no lambdas (qt_image: a closed editor is let go)
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(GAP)
        row = TileGrid(min_width=1, columns=8, spacing=2)
        row.whole_words = True
        self.btns = {}
        for colour in annotate.COLOURS:
            b = self.btns[colour] = Swatch(colour)
            b.setToolTip(_("Farbe") + " " + colour)
            b.setAccessibleName(_("Farbe") + " " + colour)
            b.clicked.connect(self._fixed)
            row.addWidget(b)
        self.free_btn = Swatch(None)
        self.free_btn.setObjectName("free")
        self.free_btn.setToolTip(_("Freie Farbe – ein Klick öffnet die Auswahl darunter, die letzte wird gemerkt."))
        self.free_btn.setAccessibleName(_("Freie Farbe"))
        self.free_btn.clicked.connect(self._free)
        row.addWidget(self.free_btn)
        lay.addLayout(row)
        self.pick = ColourPick()
        self.pick.hide()
        self.pick.picked.connect(self._picked)
        lay.addWidget(self.pick)
        self.now = annotate.COLOURS[0]
        self.show_colour(self.now)

    def set_free(self, colour):
        """The free colour of last time (a setting: anything may stand there)."""
        colour = qt_theme.norm_hex(colour) if isinstance(colour, str) else None
        if colour is not None:
            self.free_btn.colour = colour
            self.pick.set_colour(colour)
            self.free_btn.update()

    def show_colour(self, colour: str):
        self.now = colour
        for c, b in self.btns.items():
            b.setChecked(c == colour)
        self.free_btn.setChecked(colour not in self.btns)

    def _fixed(self):
        self.pick.hide()
        colour = self.sender().colour
        self.show_colour(colour)
        self.chosen.emit(colour)

    def _free(self):
        """Opens the choice below; the remembered colour counts at once."""
        was = self.now
        self.pick.setVisible(self.pick.isHidden())
        colour = self.free_btn.colour
        self.show_colour(colour or was)
        if colour is not None and colour != was:
            self.chosen.emit(colour)

    def _picked(self, colour):
        if colour != self.free_btn.colour:
            self.free_btn.colour = colour
            self.free_btn.update()
            self.free_changed.emit(colour)
        self.show_colour(colour)
        self.chosen.emit(colour)
