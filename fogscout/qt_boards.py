"""FSC-0113: the parts of the pages "1v1" and "Timer" – cards of rows across their whole width, a row that fills like a
bar, figures that grow with the window, a button with its hotkey on it – and how the cards stand on the page.

Built by qt_pages.AutoPage from the UI model (uimodel.board / uimodel.look; app_qt.ui_layout passes both on). Sizes come
from the window alone, never from what is shown: a running clock moves nothing."""
from __future__ import annotations

import weakref

import shiboken6
from PySide6.QtCore import QAbstractListModel, QEvent, QModelIndex, QObject, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import (QColor, QCursor, QFont, QFontMetrics, QImage, QKeySequence, QPainter, QPainterPath, QPen, QPixmap, QPolygonF,
                           QShortcut, QTextCharFormat, QTextLayout)
from PySide6.QtWidgets import (QAbstractButton, QAbstractItemView, QApplication, QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QListView,
                               QPushButton, QScrollArea, QSizePolicy, QStyle, QStyledItemDelegate, QToolTip, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme
from .editorparts import ShortLine
from .i18n import _
from .qt_common import Menu, _label, _set, guard_wheel, on_zoom, pixmap_from_pil, plain_tip, set_glyph, steady_scroll
from .qt_layouts import FlowRow, TileGrid, WrapCheck, forget_items
from .qt_views import ElideLabel, HotkeyButton
from .textnorm import fold_any

WIDE_FROM = 1900             # px (× zoom): from this page width the cards stand in two columns
THREE_FROM = 2600            # … and from this one in three: no row is so wide that its name and its time stand far apart
PAIR_FROM = 760              # … and from this one the small cards stand side by side
LARGE_FROM = 1000            # … and from this row width a row's symbol and score are drawn larger
COLUMNS = {2: (5, 3), 3: (4, 3, 3)}      # the columns' shares of the width
WIDE_TALL = 168              # px (× zoom): … and how high a row may grow there, whatever free height there is
GAP = 14
TINT = 0.2                   # how strongly a row's bar is coloured
SIGN_BACK = "#262230"        # behind the game's white symbols on a light page
BADGE_INK = {True: "#1a1408", False: "#ffffff"}      # dark page or not: the share on a place, on the warning colour
ROUNDS = (3, 6)             # rows of "Letzte Runden": at least, at most


def px(size: float) -> int:
    return max(1, round(size * qt_theme.current_zoom()))


def _c() -> dict:
    return qt_theme.colours(qt_theme.current_dark())


def side_colour(side: int) -> str:
    """The colour of a side of the 1v1 as on the board in the game, readable on this page."""
    from .duel import SIDE_COLOURS
    return qt_theme.readable(SIDE_COLOURS[side])


def bar_colour(name: str) -> str:
    c = _c()
    return qt_theme.blend(c["accent"] if name == "accent" else side_colour(int(name[-1])), c["card"], TINT)


def _width(w) -> int:
    """The width a part needs to be read whole."""
    ask = getattr(w, "wish", None)
    return ask() if ask is not None else min(w.maximumWidth(), max(w.minimumSizeHint().width(), w.minimumWidth()))


def _height(w, width: int) -> int:
    lay = w.layout()
    if w.hasHeightForWidth():
        h = w.heightForWidth(width)
    elif lay is not None and lay.hasHeightForWidth():
        h = lay.totalHeightForWidth(width)
    else:
        h = w.sizeHint().height()
    return min(w.maximumHeight(), max(h, w.minimumHeight(), w.minimumSizeHint().height()))


# ------------------------------------------------------------------ parts of a row
class Figure(QLabel):
    """A time that grows with its row. Every digit has the same room, so nothing trembles while it runs."""

    LEAST, MOST = 26, 84

    def __init__(self, like: str, base: float = 14, share: float = 0.2):
        """``like``: the longest text it has to hold; its size is ``base`` px and ``share`` of the row's height."""
        super().__init__()
        self._like, self._base, self._share = like, base, share
        self._size = px(self.LEAST)
        self.setTextFormat(Qt.PlainText)

    def _metrics(self, size: int):
        f = QFont(self.font())
        f.setPixelSize(size)
        f.setWeight(QFont.DemiBold)
        return f, QFontMetrics(f)

    @staticmethod
    def _cells(fm, text: str) -> list:
        digit = max(fm.horizontalAdvance(d) for d in "0123456789")
        return [digit if ch.isdigit() or ch == "–" else fm.horizontalAdvance(ch) for ch in text]

    def wide(self, size: int) -> int:
        return sum(self._cells(self._metrics(size)[1], self._like)) + 2

    def sizeHint(self):                          # noqa: N802
        size = px(self.LEAST)
        return QSize(self.wide(size), self._metrics(size)[1].height())

    minimumSizeHint = sizeHint

    def fit(self, height: int, room: int):
        """As large as the row's height and the free width allow; the size changes with the window only."""
        size = max(px(self.LEAST), min(px(self.MOST), round(self._base * qt_theme.current_zoom() + height * self._share)))
        while size > px(self.LEAST) and self.wide(size) > room:
            size -= 1
        if size != self._size:
            self._size = size
            self.update()

    def paintEvent(self, _e):                    # noqa: N802
        text = self.text()
        if not text:
            return
        f, fm = self._metrics(self._size)
        p = QPainter(self)
        p.setFont(f)
        p.setPen(QColor(_c()[{"off": "dim", "": "head"}.get(self.__dict__.get("_level", ""), self.__dict__.get("_level") or "head")]))
        cells = self._cells(fm, text)
        x, y = self.width() - 1 - sum(cells), (self.height() + fm.ascent() - fm.descent()) / 2
        for ch, w in zip(text, cells):
            p.drawText(QPointF(x + (w - fm.horizontalAdvance(ch)) / 2, y), ch)
            x += w


class KeyChip(HotkeyButton):
    """A hotkey as a key's cap: click it and press the new combination. The chips of one card are equally wide."""

    def __init__(self, key, post, group: list):
        super().__init__(key, post)
        self.setObjectName("keychip")
        self.setMinimumWidth(0)
        self.setCursor(Qt.PointingHandCursor)
        self._group, self._shown = group, ""
        group.append(self)

    def natural(self) -> int:
        self.ensurePolished()
        return max(px(34), self.fontMetrics().horizontalAdvance(self._shown) + px(16))

    def sizeHint(self):                          # noqa: N802
        return QSize(max(c.natural() for c in self._group), self.fontMetrics().height() + px(8))

    minimumSizeHint = sizeHint

    def show_text(self, text):
        recording = self.__dict__.get("_on", False)
        if not recording and text != self._shown:
            self._shown = text
            for c in self._group:
                c.updateGeometry()
        _set(self, "…" if recording else text)

    def show_recording(self, on: bool):
        super().show_recording(on)
        if self.__dict__.get("_on", False) != on:
            self._on = on
            self.setProperty("recording", "true" if on else "false")
            self.style().unpolish(self)
            self.style().polish(self)
            if on:
                _set(self, "…")


class KeyButton(QPushButton):
    """A button that carries its hotkey: the words start it, the key's cap changes the key."""

    def __init__(self):
        super().__init__()
        self.setFocusPolicy(Qt.TabFocus)
        self.setProperty("class", "keybutton")
        self.words = _label()
        self.words.setAttribute(Qt.WA_TransparentForMouseEvents)
        lay = QHBoxLayout(self)
        lay.setSpacing(10)
        lay.addStretch(1)
        lay.addWidget(self.words)
        lay.addStretch(1)
        on_zoom(self, lambda _z: (lay.setContentsMargins(px(12), px(8), px(12), px(8)), self.setMinimumHeight(px(48))))

    def add_chip(self, chip):
        self.layout().insertWidget(2, chip)

    def text(self) -> str:
        return self.words.text()

    def setText(self, text: str):                # noqa: N802
        self.words.setText(text)
        self.setAccessibleName(text)

    def sizeHint(self):                          # noqa: N802
        return self.layout().sizeHint().expandedTo(QSize(0, self.minimumHeight()))

    minimumSizeHint = sizeHint


class NameCombo(QComboBox):
    """A choice that reads like a heading: its words, on two lines where there is no room for one, and an arrow."""

    def __init__(self):
        super().__init__()
        self.setObjectName("boardname")
        self.setFocusPolicy(Qt.TabFocus)
        self.setCursor(Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Preferred)
        self.currentTextChanged.connect(lambda _t: self.updateGeometry())

    def _extra(self) -> int:
        return px(8 + 6 + 14 + 6)

    def _least(self) -> int:
        """The narrowest width at which two lines hold all of it."""
        fm, words = self.fontMetrics(), self.currentText().split()
        return min(max(fm.horizontalAdvance(" ".join(words[:i])), fm.horizontalAdvance(" ".join(words[i:])))
                   for i in range(max(1, len(words)))) if len(words) > 1 else fm.horizontalAdvance(self.currentText())

    def wish(self) -> int:
        self.ensurePolished()
        return self._least() + self._extra() + 2

    def sizeHint(self):                          # noqa: N802
        self.ensurePolished()
        fm = self.fontMetrics()
        return QSize(fm.horizontalAdvance(self.currentText()) + self._extra() + 2, 2 * fm.height() + px(6))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(min(px(90), self.sizeHint().width()), self.sizeHint().height())

    def showPopup(self):                         # noqa: N802
        view = self.view()
        view.setMinimumWidth(max(self.width(), max((view.fontMetrics().horizontalAdvance(self.itemText(i)) for i in range(self.count())),
                                                   default=0) + px(34)))
        super().showPopup()

    def lines(self) -> str:
        from .qt_pages import _two_lines
        return _two_lines(self.fontMetrics(), self.currentText(), self.width() - self._extra())

    def event(self, e):
        if e.type() == QEvent.ToolTip:
            self.setToolTip(self.currentText() if "…" in self.lines() else "")
        return super().event(e)

    def paintEvent(self, _e):                    # noqa: N802
        c, p = _c(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self.underMouse() or self.hasFocus():
            p.setPen(QColor(c["accent"]) if self.hasFocus() else Qt.NoPen)
            p.setBrush(QColor(c["hover"]) if self.underMouse() else Qt.NoBrush)
            p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), qt_theme.RADIUS["m"], qt_theme.RADIUS["m"])
        text, fm = self.lines(), self.fontMetrics()
        p.setPen(QColor(c["head"]))
        wide = max(fm.horizontalAdvance(t) for t in text.split("\n"))
        p.drawText(QRect(px(8), 0, wide + 2, self.height()), Qt.AlignLeft | Qt.AlignVCenter, text)
        side = px(14)
        p.drawPixmap(px(8) + wide + px(6), (self.height() - side) // 2,
                     qt_icons.pixmap("chevron_down", c["dim"], side, self.devicePixelRatioF() or 1.0))

    def enterEvent(self, e):                     # noqa: N802
        super().enterEvent(e)
        self.update()

    def leaveEvent(self, e):                     # noqa: N802
        super().leaveEvent(e)
        self.update()


class Sign(QLabel):
    """A timer's symbol; the game's are white – on a light page on a dark tile."""

    SIZES = (58, 84)

    def __init__(self):
        super().__init__()
        self._pil, self._large = None, False
        on_zoom(self, lambda _z: self.set_large(self._large))

    def set_large(self, large: bool):
        self._large = large
        self.setFixedSize(px(self.SIZES[large]), px(self.SIZES[large]))

    def show_pil(self, pil):
        if pil is not self._pil:
            self._pil = pil
            self.update()

    def paintEvent(self, _e):                    # noqa: N802
        p, ratio = QPainter(self), self.devicePixelRatioF() or 1.0
        p.setRenderHint(QPainter.Antialiasing)
        if self._pil is None:
            pic = qt_icons.pixmap("timer", _c()["dim"], px(26), ratio)
        else:
            if not qt_theme.current_dark():
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(SIGN_BACK))
                p.drawRoundedRect(self.rect(), qt_theme.RADIUS["l"], qt_theme.RADIUS["l"])
            pic = pixmap_from_pil(self._pil, self.width() - px(8), ratio)
        size = pic.deviceIndependentSize()
        p.drawPixmap(QPointF((self.width() - size.width()) / 2, (self.height() - size.height()) / 2), pic)


class SignButton(QPushButton):
    """A button that is only its symbol; its words are the tooltip and what a screen reader says."""

    def __init__(self):
        super().__init__()
        self.setObjectName("boardsign")
        self.setFocusPolicy(Qt.TabFocus)
        self.setCursor(Qt.PointingHandCursor)

    def text(self) -> str:
        return self.accessibleName()

    def setText(self, text: str):                # noqa: N802
        self.setAccessibleName(text)
        self.setToolTip(text)

    def setToolTip(self, text: str):             # noqa: N802 – show_control sets the model's (none) after the words
        super().setToolTip(text or self.accessibleName())

    def sizeHint(self):                          # noqa: N802
        return QSize(px(34), px(34))

    minimumSizeHint = sizeHint


class Says(ShortLine):
    """What a side is doing, under its name. It keeps the room of the longest thing it can say, so nothing beside it moves."""

    def __init__(self, like: str):
        super().__init__()
        self._like = like
        self.setProperty("class", "dim")

    def wish(self) -> int:
        self.ensurePolished()
        return self.fontMetrics().horizontalAdvance(self._like) + 8

    def sizeHint(self):                          # noqa: N802
        return QSize(self.wish(), super().sizeHint().height())


class DotLabel(QLabel):
    """Words that explain a colour, the colour as a dot before them."""

    def __init__(self, state: str):
        super().__init__()
        self._state = state
        self.setTextFormat(Qt.PlainText)
        self.setWordWrap(True)
        on_zoom(self, lambda _z: self.setContentsMargins(px(18), 0, 0, 0))

    def paintEvent(self, e):                     # noqa: N802
        d, line = px(8), self.fontMetrics().height()
        top = max(0, self.height() - self.heightForWidth(self.width())) / 2      # beside its first line; asked before painting
        super().paintEvent(e)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(_c()[self._state]))
        p.drawEllipse(QRectF(0, top + (line - d) / 2, d, d))
        p.end()


class NameEdit(QLineEdit):
    """A name written on the board itself; its frame shows under the mouse and while it is edited."""

    def __init__(self):
        super().__init__()
        self.setObjectName("boardedit")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        on_zoom(self, lambda _z: (self.setMinimumWidth(px(90)), self.setMaximumWidth(px(260))))

    def wish(self) -> int:
        return px(150)


class Score(QLabel):
    """The points of a side."""

    def __init__(self, side: int):
        super().__init__()
        self.setObjectName("score")
        self._side = side
        self.setAlignment(Qt.AlignCenter)
        self._large = False
        on_zoom(self, lambda _z: self.set_large(self._large))

    def set_large(self, large: bool):
        self._large = large
        self.setFixedSize(*((px(84), px(72)) if large else (px(58), px(54))))

    def paintEvent(self, _e):                    # noqa: N802
        c, p = _c(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor(c["border"]))
        p.setBrush(QColor(c["field"]))
        r = qt_theme.RADIUS["l"]
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), r, r)
        f = QFont(self.font())
        f.setPixelSize(px(38 if self._large else 28))
        f.setWeight(QFont.DemiBold)
        p.setFont(f)
        p.setPen(QColor(qt_theme.readable(side_colour(self._side), bg=c["field"])))
        p.drawText(self.rect(), Qt.AlignCenter, self.text())


class RoundsView(QWidget):
    """"Letzte Runden": the newest on top – both times as bars and who got the point. As many rows as there is room."""

    ROW, BARS_FROM = 56, 620

    def __init__(self):
        super().__init__()
        self._data = {"rows": [], "names": ("", "")}
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setAccessibleName(_("Letzte Runden"))

    def show_state(self, st):
        data = st.get("data") or {"rows": [], "names": ("", "")}
        if data != self._data:
            self._data = data
            self.setAccessibleDescription("; ".join(", ".join(self.words(r)) for r in data["rows"]))
            self.update()

    def words(self, row) -> tuple:
        from .timers import chase_clock
        n, a, b, won = row
        point = _("Punkt: {name}", name=self._data["names"][won]) if won in (0, 1) else _("Unentschieden")
        return _("Runde {n}", n=n), chase_clock(a), chase_clock(b), point

    def sizeHint(self):                          # noqa: N802
        return QSize(px(200), ROUNDS[0] * px(self.ROW))

    minimumSizeHint = sizeHint

    def room(self) -> int:
        return (ROUNDS[1] - ROUNDS[0]) * px(self.ROW)

    def shown(self) -> int:
        return max(1, min(ROUNDS[1], self.height() // px(self.ROW)))

    def paintEvent(self, _e):                    # noqa: N802
        c, p, fm = _c(), QPainter(self), self.fontMetrics()
        p.setRenderHint(QPainter.Antialiasing)
        n, side = self.shown(), px(20) if self.width() >= px(500) else px(12)
        h, rows = self.height() / n, self._data["rows"]
        p.setPen(QPen(QColor(c["border"]), 1))
        for i in range(1, min(n, len(rows))):
            p.drawLine(QPointF(0, round(i * h) + 0.5), QPointF(self.width(), round(i * h) + 0.5))
        if not rows:
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(side, 0, self.width() - 2 * side, h), Qt.AlignLeft | Qt.AlignVCenter | Qt.TextWordWrap,
                       _("Noch keine Runde – sie steht hier, sobald beide Seiten dran waren."))
            return
        longest = max(max(r[1], r[2]) for r in rows) or 1.0
        names = self._data["names"]
        last = max(fm.horizontalAdvance(t) for t in [_("Punkt: {name}", name=x) for x in names] + [_("Unentschieden")])
        first = fm.horizontalAdvance(_("Runde {n}", n=88)) + px(24)
        clock = fm.horizontalAdvance("00:00.0") + px(12)
        wide = self.width() >= max(px(self.BARS_FROM), first + last + 2 * clock + px(200))
        for i, row in enumerate(rows[:n]):
            name, a, b, point = self.words(row)
            y = i * h
            top = QRectF(side, y, self.width() - 2 * side, h) if wide else QRectF(side, y + px(4), self.width() - 2 * side, h / 2 - px(4))
            p.setPen(QColor(c["dim"]))
            p.drawText(top, Qt.AlignLeft | Qt.AlignVCenter, name)
            p.setPen(QColor(side_colour(row[3]) if row[3] in (0, 1) else c["dim"]))
            p.drawText(top, Qt.AlignRight | Qt.AlignVCenter, fm.elidedText(point, Qt.ElideRight, int(top.width() - first)))
            x0 = side + (first if wide else 0)
            half = (self.width() - side - x0 - (last + px(24) if wide else 0)) / 2
            line = top if wide else QRectF(side, y + h / 2, 0, h / 2 - px(4))
            for k, (text, secs) in enumerate(((a, row[1]), (b, row[2]))):
                x = x0 + k * half
                p.setPen(QColor(c["fg"]))
                p.drawText(QRectF(x, line.y(), clock, line.height()), Qt.AlignLeft | Qt.AlignVCenter, text)
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(side_colour(k)))
                bar = max(px(4), (half - clock - px(20)) * secs / longest)
                p.drawRoundedRect(QRectF(x + clock, line.center().y() - px(3), bar, px(6)), px(3), px(3))


# ------------------------------------------------------------------ rows and cards
class Part(QWidget):
    """Controls that stay together in a row: side by side – a figure takes the free width –, or one above the other."""

    def __init__(self, kids: list, stack=False):
        super().__init__()
        self.kids, self.stack = kids, stack
        self.figures = [w for w in kids if isinstance(w, Figure)]
        for w in kids:
            w.setParent(self)

    def _shown(self) -> list:
        return [w for w in self.kids if not w.isHidden()]

    def _wide(self, of) -> int:
        each = [of(w) for w in self._shown()]
        return max(each, default=0) if self.stack else sum(each) + px(10) * max(0, len(each) - 1)

    def wish(self) -> int:
        return self._wide(_width)

    def sizeHint(self):                          # noqa: N802
        hs = [_natural_height(w) for w in self._shown()]
        return QSize(self._wide(_natural), sum(hs) if self.stack else max(hs, default=0))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(self.wish(), self.sizeHint().height())

    def fit(self, height: int, room: int):
        for f in self.figures:
            f.fit(height, room - self.wish() + _width(f))

    def event(self, e):
        if e.type() == QEvent.LayoutRequest:
            self.updateGeometry()
            self._place()
        return super().event(e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._place()

    def _place(self):
        shown = self._shown()
        if self.stack:
            hs = [_natural_height(w) for w in shown]
            y = max(0, (self.height() - sum(hs)) // 2)
            for w, h in zip(shown, hs):
                x = 3 if isinstance(w, Says) else 0              # (under the name's letters, not under its frame)
                w.setGeometry(x, y, min(self.width() - x, w.maximumWidth()), h)
                y += h
            return
        x = 0
        for w, wide in zip(shown, _shared(shown, self.width(), px(10))):
            h = self.height() if isinstance(w, Figure) else min(self.height(), _natural_height(w))
            w.setGeometry(x, (self.height() - h) // 2, wide, h)
            x += wide + px(10)


def _natural(w) -> int:
    """The width a part takes where there is room (a figure: at the size it has now)."""
    if isinstance(w, Figure):
        return w.wide(w._size)
    return max(_width(w), min(w.maximumWidth(), w.sizeHint().width()))


def _natural_height(w) -> int:
    return min(w.maximumHeight(), max(w.sizeHint().height(), w.minimumHeight()))


def _shared(parts: list, room: int, gap: int) -> list:
    """Each part's width: what it takes naturally, less only where the room is short – never below what it needs."""
    need = [_width(w) for w in parts]
    free = room - sum(need) - gap * max(0, len(parts) - 1)
    out = []
    for w, n in zip(parts, need):
        more = max(0, min(_natural(w) - n, free))
        out.append(n + more)
        free -= more
    if free < 0 and out:
        out[0] = max(1, out[0] + free)
    return out


class Row(QFrame):
    """One row of a card: its parts beside each other, the last one at the right end – below each other where they do
    not fit. ``fill`` colours a share of it like a bar; ``tall`` = how high it may grow, in px."""

    def __init__(self, parts: list, least: int = 46, tall: int = 0, line=True):
        super().__init__()
        self.parts, self._least, self._tall, self._line, self._fill = parts, least, tall, line, (0.0, "accent")
        self._beside = False                      # the cards stand in columns (Plan): a row grows to WIDE_TALL at most
        for w in parts:
            w.setParent(self)
        policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding if tall else QSizePolicy.Minimum)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)

    def _edge(self, width: int) -> int:
        return px(20) if width >= px(500) else px(12)

    def lines(self, width: int) -> list:
        """The parts per line at this row width."""
        parts = [w for w in self.parts if not w.isHidden()]
        room = width - 2 * self._edge(width)

        def fits(ws):
            return sum(_width(w) for w in ws) + px(16) * (len(ws) - 1) <= room
        if len(parts) < 2 or fits(parts):
            return [parts]
        return [parts[:1], parts[1:]] if fits(parts[1:]) else [[w] for w in parts]

    def _widths(self, line: list, room: int) -> list:
        """The widths of one line; a text alone or before the row's end takes all that is left (it wraps)."""
        if len(line) == 1 and not isinstance(line[0], (Part, Figure)):
            return [room]
        out = _shared(line, room, px(16))
        for i, w in enumerate(line):
            if isinstance(w, QLabel) and not isinstance(w, Figure):
                out[i] += room - sum(out) - px(16) * (len(line) - 1)
                break
        return out

    def _heights(self, width: int) -> list:
        room = width - 2 * self._edge(width)
        return [max(_height(w, x) for w, x in zip(line, self._widths(line, room))) for line in self.lines(width) if line]

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        hs = self._heights(width)
        return max(px(self._least), sum(hs) + px(6) * max(0, len(hs) - 1) + px(16))

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def sizeHint(self):                          # noqa: N802
        return QSize(px(300), self.heightForWidth(max(self.width(), px(300))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(200), px(self._least))

    def room(self) -> int:
        most = min(self._tall, WIDE_TALL) if self._beside else self._tall
        return max(0, px(most) - self.heightForWidth(self.width())) if most else 0

    def set_fill(self, share: float, colour: str):
        if (share, colour) != self._fill:
            self._fill = (share, colour)
            self.update()

    def event(self, e):
        if e.type() == QEvent.LayoutRequest:
            self.updateGeometry()
            self._place()
        return super().event(e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._place()

    def scale(self, width: int, beside=False):
        """Its symbol and score for this row width – by the width alone, and before the row is asked for its height."""
        self._beside = beside
        large = width >= px(LARGE_FROM)
        for part in self.parts:
            for w in getattr(part, "kids", ()):
                if isinstance(w, (Sign, Score)) and w._large != large:
                    w.set_large(large)
                    part.updateGeometry()
                    self.updateGeometry()

    def _place(self):
        width, edge = self.width(), self._edge(self.width())
        lines = [line for line in self.lines(width) if line]
        if not lines:
            return
        hs, gap = self._heights(width), px(6)
        spare = max(0, self.height() - sum(hs) - gap * (len(hs) - 1) - px(16))
        y, room = px(8), width - 2 * edge
        for line, h in zip(lines, hs):
            h += spare // len(hs)
            last = line[-1]
            if isinstance(last, (Part, Figure)):
                last.fit(h, room - sum(_width(w) + px(16) for w in line[:-1]))
            x = edge
            for part, w in zip(line, self._widths(line, room)):
                if part is self.parts[-1] and len(self.parts) > 1:       # the row's end
                    x = width - edge - w
                part.setGeometry(x, y, w, h)
                x += w + px(16)
            y += h + gap

    def paintEvent(self, _e):                    # noqa: N802
        p, c = QPainter(self), _c()
        share, colour = self._fill
        if share > 0:
            p.fillRect(QRectF(0, 0, self.width() * min(1.0, share), self.height()), QColor(bar_colour(colour)))
        if self._line:
            p.setPen(QPen(QColor(c["border"]), 1))
            p.drawLine(QPointF(0, 0.5), QPointF(self.width(), 0.5))


class HeadRow(Row):
    """A card's title and what stands at its right end (``text``/``setText`` as a TitleRow has them)."""

    def __init__(self, right: list):
        self.label = _label(cls="h2", wrap=True)
        super().__init__([self.label] + right, line=False)

    def text(self) -> str:
        return self.label.text()

    def setText(self, text: str):                # noqa: N802
        self.label.setText(text)


class ShareRow(QWidget):
    """Buttons that share the width; narrow, the main one has a line of its own."""

    def __init__(self, kids: list, shares: list):
        super().__init__()
        self.kids, self.shares = kids, shares
        for w in kids:
            w.setParent(self)
        policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)

    def wish(self) -> int:
        return px(120)

    def lines(self, width: int) -> list:
        def fits(ks):
            total = sum(self.shares[k] for k in ks)
            return all(_width(self.kids[k]) <= (width - px(10) * (len(ks) - 1)) * self.shares[k] / total for k in ks)
        every = list(range(len(self.kids)))
        return [every] if fits(every) else [every[:1], every[1:]] if fits(every[1:]) else [[k] for k in every]

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        lines = self.lines(width)
        return len(lines) * self._high() + px(8) * (len(lines) - 1)

    def _high(self) -> int:
        return max(w.sizeHint().height() for w in self.kids)

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def sizeHint(self):                          # noqa: N802
        return QSize(px(300), self.heightForWidth(max(self.width(), px(300))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(120), self._high())

    def event(self, e):
        if e.type() == QEvent.LayoutRequest:
            self.updateGeometry()
            self._place()
        return super().event(e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._place()

    def _place(self):
        y = 0
        for line in self.lines(self.width()):
            total, x = sum(self.shares[k] for k in line), 0.0
            room = self.width() - px(10) * (len(line) - 1)
            for k in line:
                w = room * self.shares[k] / total
                self.kids[k].setGeometry(round(x), y, round(x + w) - round(x), self._high())
                x += w + px(10)
            y += self._high() + px(8)


class Field(QWidget):
    """A name and its control; the names of one card are equally wide (``group``)."""

    def __init__(self, name, control, group: list, value=None):
        super().__init__()
        self.name, self.control = name, control
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        lay.addWidget(name)
        lay.addWidget(control, 1)
        if value is not None:
            lay.addWidget(value)
        self._group = group
        group.append(self)

    def wish(self) -> int:
        return px(160)

    def event(self, e):
        if e.type() in (QEvent.LayoutRequest, QEvent.Show, QEvent.Polish):
            wide = max(f.name.sizeHint().width() if not f.name.minimumWidth() else f.name.fontMetrics().horizontalAdvance(f.name.text()) + 2
                       for f in self._group)
            for f in self._group:
                if f.name.minimumWidth() != wide:
                    f.name.setMinimumWidth(wide)
        return super().event(e)


class RowsCard(QFrame):
    """What a card of rows can do beside a plain one: say how much taller it may become."""

    def __init__(self):
        super().__init__()
        self.setProperty("class", "card")
        self.tall = []

    def room(self) -> int:
        return sum(w.room() for w in self.tall)


class Plan(QWidget):
    """The page's cards: one below the other in a narrow window; the small ones side by side from PAIR_FROM on; from
    WIDE_FROM on two columns, the main cards left; from THREE_FROM on three, the first main card alone in the widest. Free
    height goes to the main cards, as far as they have use for it."""

    def __init__(self, cards: list, main: int):
        super().__init__()
        self.main, self.more = cards[:main], cards[main:]
        for w in cards:
            w.setParent(self)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def event(self, e):
        if e.type() == QEvent.LayoutRequest:
            self.arrange()
        return super().event(e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self.arrange()

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(200), 0)

    def columns(self, width: int) -> int:
        return 3 if width >= px(THREE_FROM) else 2 if width >= px(WIDE_FROM) else 1

    def _three(self, width: int, gap: int):
        """Three columns: the first main card, the second one or the first small card, the small ones that are left."""
        first, *rest = self.main + self.more[:2 - len(self.main)]
        stacks = [[first], rest, [w for w in self.more if w not in rest]]
        shares, room, x, need, places = COLUMNS[3], width - 2 * gap, 0, 0, []
        for k, stack in enumerate(stacks):
            wide = width - x if k == 2 else round(room * shares[k] / sum(shares))
            y = 0
            for w in stack:
                for row in w.findChildren(Row) if w in self.main else ():
                    row.scale(wide, True)
                h = _height(w, wide)
                places.append((w, x, y, wide, h))
                y += h + gap
            need, x = max(need, y - gap), x + wide + gap
        if self.minimumHeight() != need:
            self.setMinimumHeight(need)
        end = 0
        for w, x, y, wide, h in places:              # (the main cards first)
            if w in self.main:
                w.resize(wide, h)                    # its rows count their room at this width
                h = end = max(end, h + min(w.room(), max(0, self.height() - h)))     # the last rounds end where the board does
            w.setGeometry(x, y, wide, h)

    def arrange(self):
        width, gap = self.width(), GAP
        if width <= 0:
            return
        columns = self.columns(width)
        if columns == 3:
            self._three(width, gap)
            return
        left = width
        if columns == 2:
            left = round((width - gap) * COLUMNS[2][0] / sum(COLUMNS[2]))
            side = [[w] for w in self.more]
            x, wide = left + gap, width - left - gap
        elif width >= px(PAIR_FROM) and len(self.more) > 1:
            side, x, wide = [self.more], 0, (width - gap * (len(self.more) - 1)) // len(self.more)
        else:
            side, x, wide = [[w] for w in self.more], 0, width
        for w in self.main:
            for row in w.findChildren(Row):
                row.scale(left, columns == 2)
        hs = [_height(w, left) for w in self.main]
        ss = [max(_height(w, wide) for w in line) for line in side]
        need_main, need_side = sum(hs) + gap * (len(hs) - 1), sum(ss) + gap * (len(ss) - 1)
        need = max(need_main, need_side) if x else need_main + gap + need_side
        if self.minimumHeight() != need:
            self.setMinimumHeight(need)
        free = max(0, self.height() - (need_main if x else need))
        for w, h in zip(self.main, hs):
            w.resize(left, h)                        # its rows count their room at this width
        rooms = [w.room() for w in self.main]
        give = [0] * len(rooms)
        for _n in range(3):                          # equal shares; what one has no use for goes to the next
            open_ = [i for i, r in enumerate(rooms) if give[i] < r]
            if not open_ or free < len(open_):
                break
            for i in open_:
                g = min(rooms[i] - give[i], free // len(open_))
                give[i] += g
            free = max(0, self.height() - (need_main if x else need)) - sum(give)
        y = 0
        for w, h, g in zip(self.main, hs, give):
            w.setGeometry(0, y, left, h + g)
            y += h + g + gap
        y = 0 if x else y
        for line, h in zip(side, ss):
            for k, w in enumerate(line):
                w.setGeometry(x + k * (wide + gap), y, wide, h)
            y += h + gap


# ------------------------------------------------------------------ the calculator (FSC-0115)
PERK_BACK = {False: ("#46285f", "#8460b4"), True: ("#5a2023", "#a94c4c")}      # Survivor purple, Killer red: fill, edge – as in
                                                                              # the game, behind its white symbols in either mode
SHELF_LEAST = 430                    # px: the shelf's height at least …
TILES_LEAST = 250                    # … and that of its tiles, however many lines the areas above them take
FADED = 0.45                         # a perk that does nothing here
TIP_W = 400                          # px: a tooltip's lines at most


def tip_lines(text: str, widget) -> str:
    """A tooltip in lines of a width one can read, always as plain words (Qt breaks only HTML by itself)."""
    out = []
    for part in text.split("\n"):
        lay = QTextLayout(part, widget.font())
        lay.beginLayout()
        while (line := lay.createLine()).isValid():
            line.setLineWidth(px(TIP_W))
            out.append(part[line.textStart():line.textStart() + line.textLength()].rstrip())
        lay.endLayout()
    return plain_tip("\n".join(out))


class Pictures(QObject):
    """The game's symbols on this page, read in a thread (thumbs.Loader): a part asks while it paints and is drawn again once
    the picture is there – 181 perks never hold up the window."""

    SIDE = 96

    def __init__(self):
        super().__init__()
        self._loader, self._have, self._want, self._drawn = None, {}, {}, {}
        self._watch = weakref.WeakSet()
        self._timer = QTimer(self)
        self._timer.setInterval(20)
        self._timer.timeout.connect(self._tick)
        self._asked = False

    def get(self, path, side: int, ratio: float, widget):
        """The picture ``side`` px large, None while there is none."""
        if not path or side <= 0:
            return None
        if path not in self._have:
            self._watch.add(widget)
            if path not in self._want:
                self._want[path] = True
                self._asked = True
                if not self._timer.isActive():
                    self._timer.start()
            return None
        img = self._have[path]
        if img is None:
            return None
        key = (path, side, ratio)
        pm = self._drawn.get(key)
        if pm is None:
            if len(self._drawn) > 1200:
                self._drawn.clear()
            pm = QPixmap.fromImage(img.scaled(round(side * ratio), round(side * ratio), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            pm.setDevicePixelRatio(ratio)
            self._drawn[key] = pm
        return pm

    def _tick(self):
        if self._asked:                                      # all that one paint asked for, in one request
            self._asked = False
            if self._loader is None:
                from .thumbs import Loader
                self._loader = Loader((self.SIDE, self.SIDE), name="calc-pics")
            self._loader.request(list(self._want))
        got = self._loader.take(64) if self._loader is not None else []
        for path, w, h, data in got:
            self._want.pop(path, None)
            self._have[path] = QImage(data, w, h, 4 * w, QImage.Format_RGBA8888).copy() if w else None
        if got:
            for w in [w for w in self._watch if shiboken6.isValid(w)]:
                (w.viewport() if isinstance(w, QListView) else w).update()
        if not self._want:
            self._timer.stop()
            self._watch.clear()


_PICTURES = []


def pictures() -> Pictures:
    if not _PICTURES:
        _PICTURES.append(Pictures())
    return _PICTURES[0]


def _paint_thing(p, box: QRectF, widget, kind: str, path, red: bool, name: str = "", picked=False, hot=False):
    """A perk as the game's diamond, an item or an add-on as a square; empty: its outline, dashed."""
    c = _c()
    box = QRectF(round(box.x()) + 0.5, round(box.y()) + 0.5, round(box.width()) - 1, round(box.height()) - 1)
    if kind == "perk":
        m = box.center()
        shape = QPainterPath()
        shape.addPolygon(QPolygonF([QPointF(m.x(), box.top()), QPointF(box.right(), m.y()), QPointF(m.x(), box.bottom()),
                                    QPointF(box.left(), m.y()), QPointF(m.x(), box.top())]))
        inner, colours = 0.72, PERK_BACK[red]
    else:
        shape = QPainterPath()
        shape.addRoundedRect(box, qt_theme.RADIUS["m"], qt_theme.RADIUS["m"])
        inner, colours = 0.8, ("#3d3521", "#7d6a2c")
    if name:
        p.setBrush(QColor(colours[0]))
        p.setPen(QPen(QColor(c["accent"] if picked or hot else colours[1]), 2 if picked else 1.2))
    else:
        p.setBrush(QColor(qt_theme.blend(c["accent"], c["card"], 0.16)) if picked else Qt.NoBrush)
        pen = QPen(QColor(c["accent"] if picked or hot else c["line"]), 1.2)
        pen.setStyle(Qt.CustomDashLine)
        pen.setDashPattern([3, 3])
        p.setPen(pen)
    p.drawPath(shape)
    if not name:
        return
    side = round(box.width() * inner)
    pic = pictures().get(path, side, widget.devicePixelRatioF() or 1.0, widget)
    if pic is not None:
        size = pic.deviceIndependentSize()
        p.drawPixmap(QPointF(box.center().x() - size.width() / 2, box.center().y() - size.height() / 2), pic)
    elif not path:                                           # no picture of it anywhere: its first letters
        f = QFont(widget.font())
        f.setPixelSize(max(9, round(box.width() * 0.26)))
        f.setWeight(QFont.DemiBold)
        p.save()
        p.setFont(f)
        p.setPen(QColor("#ffffff"))
        p.drawText(box, Qt.AlignCenter, "".join(w[0] for w in name.replace(":", "").split()[:3]))
        p.restore()


def _font(widget, size: int, bold=False) -> QFont:
    f = QFont(widget.font())
    f.setPixelSize(px(size))
    f.setWeight(QFont.DemiBold if bold else QFont.Normal)
    return f


def _track(c) -> str:
    """The groove of a bar: seen on a card in either mode."""
    return qt_theme.blend(c["fg"], c["card"], 0.12)


class Place(QAbstractButton):
    """A place of a build. A click picks it for the shelf, Del empties it, Ctrl+C and Ctrl+V copy what is in it and put in what
    was copied; the right button lists all of that."""

    def __init__(self, card):
        super().__init__(card)
        self.card = card
        self.kind, self.slot, self.name, self.path, self.what, self.red, self.picked = "perk", 0, "", None, "", False, False
        self.tip, self.pastes, self._by_key = "", False, False
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)                  # (clicked: the keys are for this one)
        self.setAttribute(Qt.WA_Hover)
        self.clicked.connect(lambda _c=False: self.card.tell("place", self))

    def show_place(self, kind, slot, name, path, what, red, picked, whose, tip=""):
        """``tip``: what the thing in it is and does ("" = its place is said)."""
        if tip != self.tip:
            self.tip = tip
            self._describe()
        new = (kind, slot, name, path, what, red, picked)
        if new != (self.kind, self.slot, self.name, self.path, self.what, self.red, self.picked) or not self.accessibleName():
            self.kind, self.slot, self.name, self.path, self.what, self.red, self.picked = new
            says = f"{whose} · {what}: " + (name or _("leer"))
            self.setAccessibleName(says)
            self.update()

    mark = ("", "", "")

    def show_mark(self, mark: tuple):
        """FSC-0125: ("off" = does nothing in this area | "part" = counts in part, its badge "½", in words)."""
        if mark != self.mark:
            self.mark = mark
            self._describe()
            self.update()

    def _describe(self):
        self.setAccessibleDescription(" ".join(x for x in (self.mark[2], *self.tip.split("\n")[1:]) if x))

    def event(self, e):
        if e.type() == QEvent.ToolTip:                       # broken into lines only when it is asked for
            if (card := getattr(self.tip, "card", None)) and self.name:
                from .qt_calc import TipCard
                TipCard.show_at(e.globalPos(), card, self)
                return True
            QToolTip.showText(e.globalPos(), tip_lines(self.tip or self.name or self.what, self), self)
            return True
        return super().event(e)

    def keyPressEvent(self, e):                  # noqa: N802
        if e.key() in (Qt.Key_Delete, Qt.Key_Backspace) and self.name:
            self.card.tell("clear", self)
            return
        if e.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.click()
            return
        if e.matches(QKeySequence.Copy) or e.matches(QKeySequence.Paste):
            self.card.tell("copy" if e.matches(QKeySequence.Copy) else "paste", self)
            return
        super().keyPressEvent(e)

    def focusInEvent(self, e):                   # noqa: N802
        self._by_key = e.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason)
        super().focusInEvent(e)

    def _hot(self) -> bool:
        """Under the mouse, or reached by the keyboard: one that was clicked is marked as picked, and only as long as it is."""
        return self.underMouse() or self.hasFocus() and self._by_key

    def contextMenuEvent(self, e):               # noqa: N802
        menu = self.card.menu(self)
        if menu is not None:
            menu.popup(e.globalPos())

    def sizeHint(self):                          # noqa: N802
        return QSize(px(34), px(34))

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):                    # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        hot, (state, badge) = self._hot(), self.mark[:2]
        p.setOpacity(FADED if state == "off" and not hot else 1.0)
        _paint_thing(p, QRectF(self.rect()), self, self.kind, self.path, self.red, self.name, self.picked, hot)
        if badge:
            c = _c()
            p.setFont(_font(self, qt_theme.TYPE["label"], True))
            w = max(px(18), p.fontMetrics().horizontalAdvance(badge) + px(8))
            box = QRectF(self.width() - w, 0, w, px(17))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c["warn"]))
            p.drawRoundedRect(box, px(8), px(8))
            p.setPen(QColor(BADGE_INK[qt_theme.current_dark()]))
            p.drawText(box, Qt.AlignCenter, badge)


class WhoButton(Place):
    """The Killer's name in the head of the card: a click lists the Killers on the shelf."""

    def paintEvent(self, _e):                    # noqa: N802
        c, p = _c(), QPainter(self)
        p.setFont(_font(self, qt_theme.TYPE["title"], True))
        hot = self.picked or self._hot()
        side = px(12)
        fm = p.fontMetrics()
        text = fm.elidedText(self.name or self.what, Qt.ElideRight, self.width() - side - px(8))
        p.setPen(QColor(c["accent"] if hot else c["head"] if self.name else c["dim"]))
        p.drawText(self.rect(), Qt.AlignLeft | Qt.AlignVCenter, text)
        p.drawPixmap(fm.horizontalAdvance(text) + px(6), (self.height() - side) // 2,
                     qt_icons.pixmap("chevron_down", c["accent"] if hot else c["dim"], side, self.devicePixelRatioF() or 1.0))


class CardSign(SignButton):
    """Copy / paste in the corner of a build: small, there is little room beside the item of a narrow one."""

    def sizeHint(self):                          # noqa: N802
        return QSize(px(18), px(18))

    minimumSizeHint = sizeHint


class GenChip(QAbstractButton):
    """At which Generator a Survivor is, a letter in the colour of its group; a click: who repairs together."""

    COLOURS = ("info", "warn", "ok", "err")

    def __init__(self, card):
        super().__init__(card)
        self.card, self.share = card, None
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self.setAttribute(Qt.WA_Hover)
        self.clicked.connect(self._open)

    def show_share(self, share, whose: str):
        self.setVisible(share is not None)
        if share is None or share == self.share and self.accessibleName():
            self.share = share
            return
        self.share = share
        others = [_("Survivor {n}", n=i + 1) for i in share["groups"][share["at"]] if i != self.card.who]
        says = _("Repariert mit {names}", names=", ".join(others)) if others else _("Repariert allein")
        self.setAccessibleName(f"{whose}: " + _("Generator {letter}", letter="ABCD"[share["at"]]) + f". {says}")
        self.setToolTip(says + ".\n" + _("Klick: wer mit wem repariert."))
        self.update()

    def _open(self):
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        self.card.share_menu(menu)
        menu.popup(self.mapToGlobal(QPoint(0, self.height() + px(2))))

    def sizeHint(self):                          # noqa: N802
        return QSize(px(20), px(20))

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):                    # noqa: N802
        c, p = _c(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        split, hot = len(self.share["groups"]) > 1, self.underMouse() or self.hasFocus()
        ink = c[self.COLOURS[self.share["at"]]] if split else c["dim"]
        p.setPen(QPen(QColor(c["accent"] if hot else ink), 1.4 if hot else 1))
        p.setBrush(QColor(qt_theme.blend(ink, c["field"], 0.24)) if split else Qt.NoBrush)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(1, 1, -1, -1), px(5), px(5))
        p.setFont(_font(self, qt_theme.TYPE["label"], True))
        p.setPen(QColor(ink))
        p.drawText(self.rect(), Qt.AlignCenter, "ABCD"[self.share["at"]])


class BuildCard(QWidget):
    """One build: whose it is, its speed, its four perks in a row, below them the item and its add-ons."""

    HIGH = 156

    def __init__(self, view):
        super().__init__(view)
        self.view, self.who, self.right, self.title, self.picked = view, 0, "", "", False
        self.short, self.share = "", None                    # its name where there is no room, who repairs together (None: not asked)
        self.killer = WhoButton(self)
        self.places = [Place(self) for _i in range(7)]
        self.gen = GenChip(self)
        self.copy, self.paste, self._clip = CardSign(), CardSign(), ""
        for b, sign, what in ((self.copy, "copy", "copyall"), (self.paste, "paste", "pasteall")):
            b.setParent(self)
            b.setObjectName("setsign")
            b.setFlat(True)
            set_glyph(b, sign, tone="dim" if sign == "copy" else "accent")
            b.clicked.connect(lambda _c=False, what=what: self.tell(what, self.places[0]))
        policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setSizePolicy(policy)
        on_zoom(self, lambda _z: (self.updateGeometry(), self._place()))

    def tell(self, what, place):
        if what == "copyall" or what == "copy" and place.name:
            say_copied(self, self.title if what == "copyall" else place.name)
        self.view.post((what, self.who, place.kind, place.slot))

    def contextMenuEvent(self, e):               # noqa: N802 – beside the places: what holds for the whole build
        menu = self.menu(None)
        if menu is not None:
            menu.popup(e.globalPos())

    def menu(self, place) -> Menu | None:
        """The right button on ``place`` (None = beside them): what can be done with what is in it, with what was copied and with
        the build."""
        def add(text, what, on=True):
            a = menu.addAction(text.replace("&", "&&"))
            a.setEnabled(on)
            a.triggered.connect(lambda _c=False: self.tell(what, place or self.places[0]))
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        if not self.killer_card:
            if place is not None and place.name:
                add(_("{name} kopieren", name=place.name), "copy")
            if not self.copy.isHidden():
                add(_("Ganzen Build kopieren"), "copyall")
            pastes = place.pastes if place is not None else not self.paste.isHidden()
            add(_("{name} einfügen", name=self._clip) if self._clip else _("Einfügen"), "paste" if place is not None else "pasteall", pastes)
            if self.share is not None:
                menu.addSeparator()
                self.share_menu(menu)
        if place is not None and place.name:
            if menu.actions():
                menu.addSeparator()
            add(_("Herausnehmen"), "clear")
        return menu if menu.actions() else None

    def share_menu(self, menu):
        """With whom this one repairs – every group there is, or alone –, then the whole team at once."""
        def add(text, on, what, to):
            a = menu.addAction(text)
            a.setCheckable(True)
            a.setChecked(on)
            a.triggered.connect(lambda _c=False: self.view.post((what, self.who, "", to)))
        at, groups = self.share["at"], self.share["groups"]
        for k, group in enumerate(groups):
            others = [_("Survivor {n}", n=i + 1) for i in group if i != self.who]
            if others:
                add(_("Repariert mit {names}", names=", ".join(others)), k == at, "gen", k)
        add(_("Repariert allein"), groups[at] == [self.who], "gen", None)
        menu.addSeparator()
        now = tuple(sorted(map(len, groups), reverse=True))
        for split in self.share["splits"]:
            add(_("Alle zusammen") if len(split) == 1 else _("Jeder allein") if max(split) == 1 else
                _("Team aufteilen: {how}", how=" + ".join(map(str, split))), split == now, "split", split)

    def sizeHint(self):                          # noqa: N802
        return QSize(px(200), px(self.HIGH))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(150), px(self.HIGH))

    def show_card(self, card, picked, tips):
        from .gencalc import KILLER
        self.who, self.killer_card = card["who"], card["who"] == KILLER
        self.picked = picked[0] == self.who
        if (card["title"], card["right"]) != (self.title, self.right):
            self.title, self.right = card["title"], card["right"]
        self.short, self.share = card["short"], card["share"]
        self.gen.show_share(self.share, self.title)
        things = card["places"]
        if self.killer_card:
            name = next(t for t in things if t[0] == "item")
            things = [t for t in things if t is not name]
            self.killer.show_place(*name, True, picked == (self.who, "item", 0), self.title, tips.get((self.who, "item", 0), ""))
        self.killer.setVisible(self.killer_card)
        for w, t in zip(self.places, things):
            w.show_place(*t, self.killer_card, picked == (self.who, t[0], t[1]), self.title, tips.get((self.who, t[0], t[1]), ""))
        for i, w in enumerate(self.places):
            w.setVisible(i < len(things))
            w.pastes = i < len(things) and (w.kind, w.slot) in card["pastes"]
        self._clip = card["clip"]
        self.copy.setVisible(card["copy"])
        self.paste.setVisible(card["paste"])
        if card["copy"]:
            self.copy.setText(_("Kopiert den ganzen Build. Einzelne Perks: Rechtsklick oder Strg+C, einfügen mit Strg+V."))
        if card["paste"]:
            self.paste.setText(_("{name} einfügen", name=self._clip))
        self._place()
        self.update()

    def heading(self, fm, room: int) -> str:
        """The build's name – where it does not fit "S2": cut off, all four would read the same."""
        return self.title if fm.horizontalAdvance(self.title) <= room else self.short

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._place()

    def _place(self):
        w = self.width()
        self.gen.setGeometry(px(9), px(9), px(20), px(20))
        self.killer.setGeometry(px(10), px(7), w - px(20) - (px(74) if self.right else 0), px(24))
        gap = px(8) if w >= px(200) else px(4)
        side = min(px(56), (w - px(16) - 3 * gap) // 4)
        x = (w - 4 * side - 3 * gap) // 2
        for i, b in enumerate(self.places[:4]):
            b.setGeometry(x + i * (side + gap), px(36) + (px(56) - side) // 2, side, side)
        rest = [b for b in self.places[4:] if not b.isHidden()] if self.places[4].parent() else []
        sides = [px(42) if b.kind == "item" else px(34) for b in rest]
        x = (w - sum(sides) - px(7) * max(0, len(sides) - 1)) // 2
        for b, s in zip(rest, sides):
            b.setGeometry(x, px(102) + (px(42) - s) // 2, s, s)
            x += s + px(7)
        free = (w - px(124)) // 2                             # beside the item and its add-ons
        side = min(px(26), max(px(18), free - px(2)))
        edge = max(1, min(px(8), free - side))
        for b, x in ((self.paste, edge), (self.copy, w - edge - side)):
            b.setGeometry(x, px(self.HIGH) - max(px(5), edge) - side, side, side)

    def mousePressEvent(self, e):                # noqa: N802 – beside the places: the first free one of this build
        if e.button() == Qt.LeftButton:
            free = next((b for b in self.places if b.kind == "perk" and not b.name), self.places[0])
            free.setFocus(Qt.MouseFocusReason)
            self.tell("place", free)

    def paintEvent(self, _e):                    # noqa: N802
        c, p = _c(), QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        edge = c["accent"] if self.picked else qt_theme.blend(PERK_BACK[True][1], c["card"], 0.7) if self.killer_card else c["border"]
        p.setPen(QPen(QColor(edge), 1.4 if self.picked else 1))
        p.setBrush(QColor(c["field"]))
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.7, 0.7, -0.7, -0.7), qt_theme.RADIUS["l"], qt_theme.RADIUS["l"])
        head = QRectF(px(10), px(7), self.width() - px(20), px(24))
        if self.right:
            p.setFont(_font(self, qt_theme.TYPE["small"]))
            p.setPen(QColor(c["dim"]))
            p.drawText(head, Qt.AlignRight | Qt.AlignVCenter, self.right)
        if not self.killer_card:
            p.setFont(_font(self, qt_theme.TYPE["title"], True))
            p.setPen(QColor(c["head"]))
            if self.share is not None:
                head.setLeft(head.left() + px(25))
            room = head.width() - (px(74) if self.right else 0)
            p.drawText(head, Qt.AlignLeft | Qt.AlignVCenter, self.heading(p.fontMetrics(), int(room)))


def say_copied(widget, name: str):
    """A word beside the mouse that it was copied; gone by itself."""
    from .qt_calc import TipCard
    TipCard.put_away()
    QToolTip.showText(QCursor.pos(), plain_tip(_("{name} kopiert.", name=name)), widget, widget.rect(), 1500)


class BuildsView(QWidget):
    """The builds beside each other, as many as fit in a row."""

    def __init__(self, key, post):
        super().__init__()
        self._key, self._post, self._data, self.cards = key, post, None, []
        self.grid = TileGrid(min_width=170, columns=5, spacing=10, stretch=False)
        self.setLayout(self.grid)
        policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        on_zoom(self, lambda _z: setattr(self.grid, "min_width", px(170)))
        QShortcut(QKeySequence.Copy, self, activated=lambda: self.keys("copy"))
        QShortcut(QKeySequence.Paste, self, activated=lambda: self.keys("paste"))

    def post(self, value):
        self._post("act", (self._key, value))

    def keys(self, what: str, at=None):
        """Ctrl+C and Ctrl+V anywhere on the page (the user: „warum kann man nicht mit normalen ctrl c ctrl v arbeiten?“): for what
        is under the mouse – a place, or a thing on the shelf –, else for what has the keyboard, else for the place picked.
        Not under the introduction or a guide: nobody sees there what it changes."""
        if getattr(self.window(), "_covered", bool)():
            return
        at = at or QCursor.pos()
        places = [b for w in self.cards for b in (*w.places, w.killer) if b.isVisible()]
        shelf = next(iter(self.window().findChildren(ShelfView)), None)
        place = next((b for b in places if b.visibleRegion().contains(b.mapFromGlobal(at))), None)
        if place is None and what == "copy" and shelf is not None and shelf.copy_at(at):
            return
        focus = QApplication.focusWidget()
        if place is None and focus in places:
            place = focus
        elif place is None and what == "copy" and shelf is not None and focus is shelf.list and shelf.copy(shelf.list.currentIndex()):
            return
        if place is None and self._data is not None:
            who, kind, slot = self._data["place"]
            place = next((b for b in places if (b.card.who, b.kind, b.slot) == (who, kind, slot)), None)
        if place is not None:
            place.card.tell(what, place)

    def show_state(self, st):
        data = st.get("data")
        if not data or data is self._data:
            return
        self._data = data
        while len(self.cards) < len(data["cards"]):
            card = BuildCard(self)
            self.cards.append(card)
            self.grid.addWidget(card)
        for i, w in enumerate(self.cards):
            if i < len(data["cards"]):
                w.show_card(data["cards"][i], tuple(data["place"]), data["tips"])
            if w.isHidden() == (i < len(data["cards"])):
                w.setVisible(i < len(data["cards"]))
        for w, card in zip(self.cards, data["cards"]):
            for b in w.places:
                b.show_mark(card["marks"].get((b.kind, b.slot), ("", "", "")) if not b.isHidden() else ("", "", ""))


class StepsView(QWidget):
    """"So kommt die Zeit zustande": a bar per stage, each beginning where the last one ended."""

    ROW, ROWS = 31, 9

    def __init__(self, _key, _post):
        super().__init__()
        self._data = {"rows": [], "top": 1.0, "empty": ""}
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setAccessibleName(_("So kommt die Zeit zustande"))
        on_zoom(self, lambda _z: self.updateGeometry())

    def show_state(self, st):
        data = st.get("data") or self._data
        if data is not self._data:
            self._data = data
            self.setAccessibleDescription("; ".join(f"{r[0]}: {r[3]}" for r in data["rows"] if r[3]) or data["empty"])
            self.update()

    def sizeHint(self):                          # noqa: N802
        return QSize(px(300), px(self.ROW) * self.ROWS + px(4))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(200), self.sizeHint().height())

    def paintEvent(self, _e):                    # noqa: N802
        c, p, width = _c(), QPainter(self), self.width()
        p.setRenderHint(QPainter.Antialiasing)
        bold, plain = _font(self, qt_theme.TYPE["body"], True), _font(self, qt_theme.TYPE["body"])
        if not self._data["rows"]:
            p.setFont(plain)
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(0, 0, width, px(60)), Qt.AlignLeft | Qt.AlignVCenter | Qt.TextWordWrap, self._data["empty"])
            return
        names, values = round(min(px(220), width * 0.32)), px(84)
        x0, room = names + px(12), max(px(20), width - names - values - px(24))
        colours = {"base": c["dim"], "total": c["accent"], "ok": c["ok"], "err": c["err"]}
        for i, (label, a, b, text, state) in enumerate(self._data["rows"]):
            y, h = i * px(self.ROW), px(self.ROW)
            p.setFont(bold if state in ("base", "total") else plain)
            p.setPen(QColor(c["fg"] if text else c["dim"]))
            p.drawText(QRectF(0, y, names, h), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(label, Qt.ElideRight, names))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(_track(c)))
            track = QRectF(x0, y + px(4), room, h - px(8))
            p.drawRoundedRect(track, qt_theme.RADIUS["s"], qt_theme.RADIUS["s"])
            lo, hi = sorted((a / self._data["top"], b / self._data["top"]))
            if state:
                p.setBrush(QColor(colours[state]))
                p.drawRoundedRect(QRectF(x0 + lo * room, track.y(), max(px(3), (hi - lo) * room), track.height()),
                                  qt_theme.RADIUS["s"], qt_theme.RADIUS["s"])
            p.setFont(_font(self, qt_theme.TYPE["big"], True) if state == "total" else bold)
            p.setPen(QColor(c["accent"] if state == "total" else c[state] if state in ("ok", "err") else c["dim"] if not state else c["fg"]))
            p.drawText(QRectF(width - values, y, values, h), Qt.AlignRight | Qt.AlignVCenter, text or "–")


class Heading(tuple):
    """(title, note) between the tiles of the shelf: nothing one can pick."""


class _Things(QAbstractListModel):
    """The rows of a painted list; ``says`` = what a screen reader hears of one, ``tip`` = its tooltip."""

    def __init__(self, parent, says, tip):
        super().__init__(parent)
        self.rows, self._says, self._tip = [], says, tip

    def put(self, rows: list):
        self.beginResetModel()
        self.rows = rows
        self.endResetModel()

    def rowCount(self, parent=QModelIndex()):    # noqa: N802, B008
        return 0 if parent.isValid() else len(self.rows)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or index.row() >= len(self.rows):
            return None
        row = self.rows[index.row()]
        if role == Qt.UserRole:
            return row
        if isinstance(row, Heading):
            return ". ".join(row) if role in (Qt.DisplayRole, Qt.AccessibleTextRole) else None
        if role in (Qt.DisplayRole, Qt.AccessibleTextRole):
            return self._says(row)
        return self._tip(row) if role == Qt.ToolTipRole else None

    def flags(self, index):
        """A heading between the tiles is read, never picked."""
        if index.isValid() and index.row() < len(self.rows) and isinstance(self.rows[index.row()], Heading):
            return Qt.ItemFlag.NoItemFlags
        return super().flags(index)


class _Painter(QStyledItemDelegate):
    def __init__(self, view, fn, card=None):
        super().__init__(view)
        self._view, self._fn, self.size_of, self._card = view, fn, None, card

    def helpEvent(self, e, view, option, index):  # noqa: N802 – pointed at: its card instead of the plain tooltip
        row = index.data(Qt.UserRole) if index.isValid() else None
        if e.type() != QEvent.ToolTip or row is None or self._card is None or isinstance(row, Heading):
            return super().helpEvent(e, view, option, index)
        from .qt_calc import TipCard
        TipCard.show_at(e.globalPos(), self._card(row), view.viewport(), view.visualRect(index))
        return True

    def paint(self, p, option, index):
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        self._fn(p, QRect(option.rect), index.data(Qt.UserRole), bool(option.state & QStyle.State_MouseOver),
                 self._view.currentIndex() == index and self._view.hasFocus())
        p.restore()

    def sizeHint(self, _option, index):          # noqa: N802
        if self.size_of is not None:
            return self.size_of(index.data(Qt.UserRole))
        return self._view.gridSize() if self._view.gridSize().isValid() else QSize(px(100), px(49))


def _list(parent, says, tip, paint, card=None) -> QListView:
    v = QListView(parent)
    v.setObjectName("calclist")
    v.setFrameShape(QFrame.NoFrame)
    v.setMouseTracking(True)
    v.setUniformItemSizes(True)
    v.setSelectionMode(QAbstractItemView.SingleSelection)
    v.setEditTriggers(QAbstractItemView.NoEditTriggers)
    v.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    v.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
    v.setModel(_Things(v, says, tip))
    v.setItemDelegate(_Painter(v, paint, card))
    steady_scroll(v)
    return v


class ShelfView(QFrame):
    """The shelf: above it the areas, then what can go into the place picked, each with what it changes about the number – the
    picture, the name, a bar and the value; what does nothing here stands below a heading. A click shows it beside the shelf, a
    double click or Enter puts it in."""

    TILE_W, TILE_H, HEAD_H = 232, 80, 34

    def __init__(self, key, post):
        super().__init__()
        self.setProperty("class", "card")
        self._key, self._post, self._data, self._quiet, self._found = key, post, None, False, None
        self._tile, self._ask = QSize(), -1
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 10, 10)
        lay.setSpacing(8)
        from .qt_calc import AreaBar
        self.hint = _label(cls="dim", wrap=True)
        lay.addWidget(self.hint)
        self.areas = AreaBar(self.post)
        lay.addWidget(self.areas)
        lay.addSpacing(4)
        head = QHBoxLayout()
        self.title, self.note = ElideLabel(), ElideLabel()
        self.title.setProperty("class", "h2")
        self.note.setProperty("class", "dim")
        self.note.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        head.addWidget(self.title, 3)
        head.addWidget(self.note, 2)
        head.setContentsMargins(0, 0, 8, 0)
        lay.addLayout(head)
        row = FlowRow(spacing=8)
        row.fill_lines = True
        self.tabs = {}
        for name in ("perk", "item", "addon"):
            b = QPushButton()
            b.setCheckable(True)
            b.setProperty("class", "toggle")
            b.setFocusPolicy(Qt.TabFocus)
            b.clicked.connect(lambda _c=False, name=name: self.post(("tab", name)))
            self.tabs[name] = b
            row.addWidget(b)
        self.search = QLineEdit()
        self.search.setPlaceholderText(_("Suchen …"))
        self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName(_("Suchen"))
        self.search.textChanged.connect(lambda _t: self._fill(top=True))
        self.search.returnPressed.connect(self._take_first)
        on_zoom(self.search, lambda _z: (self.search.setMinimumWidth(px(150)), setattr(self.search, "_grow_to", 4000)))
        row.addWidget(self.search)
        from .qt_overlay import SwitchButton
        self.only = WrapCheck(SwitchButton(), right=True)
        self.only.setText(_("Nur was hier wirkt"))
        self.only.setToolTip(_("An: nur, was das Ergebnis ändert. Aus: alles, auch was hier nicht wirkt oder nicht berechnet wird."))
        self.only.layout().setAlignment(self.only.box, Qt.AlignVCenter)
        self.only.clicked.connect(lambda on: self.post(("only", bool(on))))
        row.addWidget(self.only)
        lay.addLayout(row)
        self.list = _list(self, self._says, self._tip, self._paint, lambda r: self._data["tips"][r[0]].card)
        self.list.setViewMode(QListView.IconMode)
        self.list.setMovement(QListView.Static)
        self.list.setResizeMode(QListView.Adjust)
        self.list.setDragEnabled(False)
        self.list.setUniformItemSizes(False)                 # a heading is as wide as the list
        self.list.itemDelegate().size_of = self._size
        self.list.setAccessibleName(_("Auswahl"))
        self.list.viewport().installEventFilter(self)
        self.list.clicked.connect(lambda i: self.post(("pick", i.data(Qt.UserRole)[0])))
        self.list.activated.connect(lambda i: self.post(("put", i.data(Qt.UserRole)[0])))
        self.list.doubleClicked.connect(self._twice)
        self.list.selectionModel().currentChanged.connect(self._walked)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self._menu)
        self.search.installEventFilter(self)
        lay.addWidget(self.list, 1)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        on_zoom(self, lambda _z: self._grid())

    def post(self, value):
        self._post("act", (self._key, value))

    def copy(self, index) -> bool:
        """What is there can be put into any place that takes it (Ctrl+V, the right button); False: nothing is there."""
        row = index.data(Qt.UserRole) if index.isValid() else None
        if row is None or isinstance(row, Heading):
            return False
        self._copy(row[0])
        return True

    def _copy(self, name: str):
        if self.search.hasFocus():                           # the next Ctrl+V is for a place, not for the search
            self.list.setFocus()
        say_copied(self.list, name)
        self.post(("copy", name))

    def copy_at(self, at) -> bool:
        """The thing at ``at`` on the screen (the mouse)."""
        view = self.list.viewport()
        spot = view.mapFromGlobal(at)
        return view.visibleRegion().contains(spot) and self.copy(self.list.indexAt(spot))

    def menu(self, index) -> Menu | None:
        row = index.data(Qt.UserRole) if index.isValid() else None
        if row is None or isinstance(row, Heading):
            return None
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        menu.addAction(_("Einsetzen")).triggered.connect(lambda _c=False, name=row[0]: self.post(("put", name)))
        menu.addAction(_("{name} kopieren", name=row[0]).replace("&", "&&")).triggered.connect(lambda _c=False, name=row[0]: self._copy(name))
        return menu

    def _menu(self, spot):
        menu = self.menu(self.list.indexAt(spot))
        if menu is not None:
            menu.popup(self.list.viewport().mapToGlobal(spot))

    def least(self, width: int) -> int:
        """How high the card must be there: whatever stands above the tiles in this width, and room for some of them."""
        lay = self.layout()
        tiles = lay.itemAt(lay.count() - 1).minimumSize().height()
        forget_items(lay)
        return max(px(SHELF_LEAST), lay.totalHeightForWidth(width) - tiles + px(TILES_LEAST))

    def _twice(self, i):
        """A double click puts it in where the system opens things with a single one (``activated`` says it otherwise)."""
        if self.style().styleHint(QStyle.SH_ItemView_ActivateItemOnSingleClick, None, self.list):
            self.post(("put", i.data(Qt.UserRole)[0]))

    def _walked(self, now, _before):
        if not self._quiet and now.isValid() and self.list.hasFocus():
            self.post(("pick", now.data(Qt.UserRole)[0]))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(200), px(SHELF_LEAST))

    sizeHint = minimumSizeHint

    @staticmethod
    def _says(row) -> str:
        name, local, _path, _state, _share, value, _level, word = row
        return ", ".join(x for x in (name, local, word, value) if x)

    def _tip(self, row) -> str:
        return tip_lines(self._data["tips"][row[0]], self.list)

    def shown(self) -> list:
        """The names on display, in their order."""
        return [r[0] for r in self.list.model().rows if not isinstance(r, Heading)]

    def show_state(self, st):
        data = st.get("data")
        if not data or data is self._data:
            return
        old, self._data = self._data, data
        _set(self.hint, data["hint"])
        self.areas.show_areas(data["areas"])
        self.title.set_full_text(data["title"])
        self.note.set_full_text(_("sortiert nach Wirkung auf dein Ergebnis") if any(t[3] for t in data["tiles"]) else "")
        for name, text, like in data["tabs"]:
            b = self.tabs[name]
            _set(b, text)
            b.setMinimumWidth(b.fontMetrics().horizontalAdvance(max(text, like, key=b.fontMetrics().horizontalAdvance)) + px(26))
            if b.isChecked() != (name == data["tab"]):
                b.setChecked(name == data["tab"])
        if self.only.isChecked() != data["only"]:
            self.only.setChecked(data["only"])
        if old is not None and old["puts"] != data["puts"]:                       # put in: what was looked for is found
            self.search.clear()
        self._fill(top=old is None or old["title"] != data["title"])

    def _fill(self, top=False):
        """The tiles that pass the filter and the search – English and the program's language, any part of a word."""
        if self._data is None:
            return
        words = [fold_any(w) for w in self.search.text().split()]
        rows = [r for r in self._data["tiles"] if (not self._data["only"] or r[3] in ("acts", "")) and
                all(w in fold_any(r[0]) or w in fold_any(r[1]) for w in words)]
        heads = self._data["heads"]
        if heads:                                            # what does nothing here below a heading, by why it does not
            later = {"area": [r for r in rows if r[3] == "area"], "none": [r for r in rows if r[3] not in ("acts", "row", "zero", "", "area")]}
            rows = [r for r in rows if r[3] in ("acts", "row", "zero", "")]
            for name, tiles in later.items():
                if tiles:
                    rows += [Heading(heads[name]), *tiles]
        bar, model = self.list.verticalScrollBar(), self.list.model()
        at = 0 if top else bar.value()
        self._quiet = True
        if rows != model.rows:
            model.put(rows)
        row = next((i for i, r in enumerate(rows) if r[0] == self._data["pick"] and not isinstance(r, Heading)), -1)
        self.list.setCurrentIndex(model.index(row, 0) if row >= 0 else QModelIndex())
        self._quiet = False
        bar.setValue(at)
        self.list.viewport().update()

    def _take_first(self):
        """Enter in the search: the first one found goes in."""
        names = self.shown()
        if names and self.search.text().strip():
            self.post(("put", names[0]))

    def eventFilter(self, obj, e):               # noqa: N802
        if obj is self.search and e.type() == QEvent.ShortcutOverride and e.matches(QKeySequence.Copy) and not obj.hasSelectedText():
            e.ignore()                                       # nothing of the search to copy: Ctrl+C is for what is under the mouse
            return True
        if obj is self.list.viewport():
            if e.type() == QEvent.Resize:
                self._grid()
            elif e.type() == QEvent.Paint and not self.list.model().rows and self._data is not None:
                p = QPainter(obj)
                p.setPen(QColor(_c()["dim"]))
                text = self._data["empty"] or _("Nichts gefunden.")
                p.drawText(QRectF(px(4), px(8), obj.width() - px(8), px(80)), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, text)
                p.end()
        return super().eventFilter(obj, e)

    def _grid(self):
        width = self.list.viewport().width() - 1
        columns = max(1, min(width // px(self.TILE_W), 3 if width < px(1400) else 4))
        size = QSize(max(px(60), width // columns), px(self.TILE_H))
        if (size, width) != (self._tile, self._ask):
            self._tile, self._ask = size, width
            self.list.scheduleDelayedItemsLayout()

    def _size(self, row) -> QSize:
        return QSize(max(px(60), self._ask), px(self.HEAD_H)) if isinstance(row, Heading) else self._tile

    def _paint(self, p, rect, row, hot, focus):
        c = _c()
        if isinstance(row, Heading):
            p.setFont(_font(self.list, qt_theme.TYPE["body"], True))
            p.setPen(QColor(c["head"]))
            fm, room = p.fontMetrics(), rect.width() - px(10)
            title = fm.elidedText(row[0], Qt.ElideRight, room)
            line = QRectF(rect.x() + px(2), rect.y() + px(4), room, px(24))
            p.drawText(line, Qt.AlignLeft | Qt.AlignVCenter, title)
            at = fm.horizontalAdvance(title) + px(12)
            p.setFont(_font(self.list, qt_theme.TYPE["small"]))
            p.setPen(QColor(c["dim"]))
            if room - at > px(60):
                p.drawText(line.adjusted(at, 0, 0, 0), Qt.AlignLeft | Qt.AlignVCenter,
                           p.fontMetrics().elidedText(row[1], Qt.ElideRight, int(room - at)))
            return
        name, local, path, state, share, value, level, word = row
        r = QRectF(rect).adjusted(0.7, 0.7, -px(8), -px(8))
        picked = name == self._data["pick"]
        p.setPen(QPen(QColor(c["accent"] if picked or focus else c["border"]), 1.4 if picked or focus else 1))
        p.setBrush(QColor(c["hover"] if hot else c["field"]))
        p.drawRoundedRect(r, qt_theme.RADIUS["l"], qt_theme.RADIUS["l"])
        faded = state not in ("acts", "row", "")
        side = px(50) if self._data["tab"] == "perk" else px(42)
        killers = self._data["tab"] == "item" and self._data["red"]
        x = r.x() + px(12)
        if not killers:
            p.setOpacity(FADED if faded else 1.0)
            _paint_thing(p, QRectF(x + (px(50) - side) / 2, r.center().y() - side / 2, side, side), self.list, self._data["tab"], path,
                         self._data["red"], name)
            p.setOpacity(1.0)
            x += px(50) + px(12)
        room = r.right() - px(12) - x
        lines = [local] if local else []
        block = px(18) * (2 + len(lines))
        y = r.center().y() - block / 2
        p.setFont(_font(self.list, qt_theme.TYPE["body"], True))
        p.setPen(QColor(c["dim"] if faded else c["head"]))
        p.drawText(QRectF(x, y, room, px(18)), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(name, Qt.ElideRight, int(room)))
        y += px(18)
        small = _font(self.list, qt_theme.TYPE["small"])
        if local:
            p.setFont(small)
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(x, y, room, px(18)), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(local, Qt.ElideRight, int(room)))
            y += px(18)
        values = px(66)
        if value:
            p.setFont(_font(self.list, qt_theme.TYPE["body"], True))
            values = max(values, p.fontMetrics().horizontalAdvance(value) + px(8))
            p.setPen(QColor(c[level]))
            p.drawText(QRectF(r.right() - px(12) - values, y, values, px(18)), Qt.AlignRight | Qt.AlignVCenter, value)
        if state == "acts":
            track = QRectF(x, y + px(6), max(px(10), room - values), px(7))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(_track(c)))
            p.drawRoundedRect(track, px(3), px(3))
            p.setBrush(QColor(c[level]))
            p.drawRoundedRect(QRectF(track.x(), track.y(), max(px(4), track.width() * share), track.height()), px(3), px(3))
        elif word:
            p.setFont(small)
            p.setPen(QColor(c["dim"]))
            space = room - (values if value else 0)
            p.drawText(QRectF(x, y, space, px(18)), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(word, Qt.ElideRight, int(space)))


class GainsView(QFrame):
    """"Was bringt am meisten?": everything chosen, the largest effect first, each with its bar; a click goes to its place."""

    ROW = 46

    def __init__(self, key, post):
        super().__init__()
        self.setProperty("class", "card")
        self._key, self._post, self._data = key, post, None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(16, 12, 10, 10)
        lay.setSpacing(6)
        self.title = _label(cls="h2", wrap=True)
        lay.addWidget(self.title)
        self.list = _list(self, lambda r: f"{r[1]}, {r[2]}: {r[4]}", self._tip, self._paint,
                          lambda r: self._data["tips"][tuple(r[0])].card)
        self.list.viewport().installEventFilter(self)
        self.list.clicked.connect(self._go)
        self.list.activated.connect(self._go)
        lay.addWidget(self.list, 1)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        on_zoom(self, lambda _z: self._grid())

    def _tip(self, row) -> str:
        return tip_lines("\n".join([f"{row[1]} · {row[2]}"] + self._data["tips"][tuple(row[0])].split("\n")[1:]), self.list)

    def _go(self, i):
        self._post("act", (self._key, ("place", *i.data(Qt.UserRole)[0])))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(200), px(self.ROW) * 3 + px(30))

    sizeHint = minimumSizeHint

    def show_state(self, st):
        data = st.get("data")
        if not data or data is self._data:
            return
        self._data = data
        _set(self.title, data["title"])
        self.list.setAccessibleName(data["title"])
        if data["rows"] != self.list.model().rows:
            at = self.list.verticalScrollBar().value()
            self.list.model().put(data["rows"])
            self.list.verticalScrollBar().setValue(at)
        self.list.viewport().update()

    def _grid(self):
        size = QSize(max(1, self.list.viewport().width()), px(self.ROW))
        if size != self.list.gridSize():
            self.list.setGridSize(size)

    def eventFilter(self, obj, e):               # noqa: N802
        if obj is self.list.viewport():
            if e.type() == QEvent.Resize:
                self._grid()
            elif e.type() == QEvent.Paint and self._data is not None and not self._data["rows"]:
                p = QPainter(obj)
                p.setPen(QColor(_c()["dim"]))
                p.drawText(QRectF(0, px(6), obj.width() - px(8), px(90)), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap, self._data["empty"])
                p.end()
        return super().eventFilter(obj, e)

    def _paint(self, p, rect, row, hot, focus):
        c = _c()
        place, name, tag, path, text, level, share = row
        r = QRectF(rect).adjusted(0, 0, -px(6), 0)
        if hot or focus:
            p.fillRect(r, QColor(c["hover"]))
        p.setPen(QPen(QColor(c["border"]), 1))
        p.drawLine(QPointF(r.x(), r.y() + 0.5), QPointF(r.right(), r.y() + 0.5))
        if tuple(place) == tuple(self._data["place"]):
            p.fillRect(QRectF(r.x(), r.y() + px(8), px(3), r.height() - px(16)), QColor(c["accent"]))
        side = px(36)
        _paint_thing(p, QRectF(r.x() + px(8), r.center().y() - side / 2, side, side), self.list, place[1], path, place[0] < 0, name)
        bold, small = _font(self.list, qt_theme.TYPE["body"], True), _font(self.list, qt_theme.TYPE["small"])
        values, wide = px(70), r.width() >= px(430)          # room for a column of bars; else the bar runs below the name
        p.setFont(bold if level else small)
        x = r.x() + px(8) + side + px(12)
        room = r.right() - x - px(4)
        value = max(values, p.fontMetrics().horizontalAdvance(text)) if level else min(room // 2, p.fontMetrics().horizontalAdvance(text) + px(4))
        middle = r.center().y()
        p.setPen(QColor(c[level] if level else c["dim"]))
        p.drawText(QRectF(r.right() - value - px(4), r.y() if wide or not level else r.y() + px(4), value,
                          r.height() if wide or not level else px(20)), Qt.AlignRight | Qt.AlignVCenter, text)
        room -= value + px(8)
        bar = QRectF(x + room * 0.62, middle - px(4), room * 0.38 - px(8), px(8)) if wide else \
            QRectF(x, r.bottom() - px(13), r.right() - px(4) - x, px(6))
        if wide:
            room = room * 0.62 - px(10)
        if level:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(_track(c)))
            p.drawRoundedRect(bar, px(3), px(3))
            p.setBrush(QColor(c[level]))
            p.drawRoundedRect(QRectF(bar.x(), bar.y(), max(px(4), bar.width() * share), bar.height()), px(3), px(3))
        fm, tags = QFontMetrics(bold), QFontMetrics(small)
        line = QRectF(x, r.y() + px(4), room, px(20)) if level and not wide else QRectF(x, r.y(), room, r.height())
        named = fm.elidedText(name, Qt.ElideRight, int(room))
        left = room - fm.horizontalAdvance(named) - px(6)
        p.setFont(bold)
        p.setPen(QColor(c["head"]))
        p.drawText(line, Qt.AlignLeft | Qt.AlignVCenter, named)
        if left > tags.horizontalAdvance(tag[:2]) + px(8):   # "S2", with what is said about it where there is room
            p.setFont(small)
            p.setPen(QColor(c["dim"]))
            p.drawText(line.adjusted(fm.horizontalAdvance(named) + px(6), 0, 0, 0), Qt.AlignLeft | Qt.AlignVCenter,
                       tags.elidedText(tag, Qt.ElideRight, int(left)))


class DetailView(QWidget):
    """What the thing picked does: its name, its picture, what it saves or costs, the perk in a sentence. As high for every
    perk: nothing below moves from one to the next."""

    LETTERS = {"says": 120, "does": 165}         # the longest of these sentences, about

    def __init__(self, _key, _post):
        super().__init__()
        self._data = {"name": "", "local": "", "pic": None, "kind": "perk", "red": False, "says": ("", "", ""), "level": "",
                      "does": "", "basis": ""}
        policy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        on_zoom(self, lambda _z: self.updateGeometry())

    def show_state(self, st):
        data = st.get("data") or self._data
        if data is not self._data:
            self._data = data
            self.setAccessibleName(" – ".join(x for x in (data["name"], data["local"]) if x))
            self.setAccessibleDescription(" ".join(x for x in ("".join(data["says"]), data["does"], data["basis"]) if x))
            self.setToolTip(data["does"])
            self.update()

    def _lines(self, letters: int, room: int) -> int:
        fm = QFontMetrics(_font(self, qt_theme.TYPE["body"]))
        return max(1, -(-round(letters * fm.averageCharWidth() * 1.08) // max(1, room)))

    def _parts(self, width: int) -> tuple:
        """(height of the sentence beside the picture, of the one below, of the last line)."""
        line = QFontMetrics(_font(self, qt_theme.TYPE["body"])).height()
        beside = max(px(84), line * min(6, self._lines(self.LETTERS["says"], width - px(98))))
        return beside, line * self._lines(self.LETTERS["does"], width), 2 * line

    def hasHeightForWidth(self) -> bool:         # noqa: N802
        return True

    def heightForWidth(self, width: int) -> int:  # noqa: N802
        return px(44) + sum(self._parts(width)) + px(14)

    def sizeHint(self):                          # noqa: N802
        return QSize(px(300), self.heightForWidth(max(self.width(), px(240))))

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(180), 0)

    def paintEvent(self, _e):                    # noqa: N802
        c, p, d, width = _c(), QPainter(self), self._data, self.width()
        p.setRenderHint(QPainter.Antialiasing)
        body, says = _font(self, qt_theme.TYPE["body"]), "".join(d["says"])
        beside, below, last = self._parts(width)
        if d["name"]:
            p.setFont(_font(self, qt_theme.TYPE["title"], True))
            p.setPen(QColor(c["head"]))
            p.drawText(QRectF(0, 0, width, px(20)), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(d["name"], Qt.ElideRight, width))
            p.setFont(_font(self, qt_theme.TYPE["small"]))
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(0, px(20), width, px(18)), Qt.AlignLeft | Qt.AlignVCenter, p.fontMetrics().elidedText(d["local"], Qt.ElideRight, width))
        y, x = px(44), 0
        if d["name"] and not (d["kind"] == "item" and d["red"]):
            side = px(84) if d["kind"] == "perk" else px(64)
            _paint_thing(p, QRectF((px(84) - side) / 2, y + (px(84) - side) / 2, side, side), self, d["kind"], d["pic"], d["red"], d["name"])
            x = px(98)
        # the sentence with its number in colour: laid out as one text
        text = QTextLayout(says, body)
        spots = []
        for start, length, colour, bold in ((0, len(says), c["fg"], False), (len(d["says"][0]), len(d["says"][1]), c[d["level"] or "head"], True)):
            if length:
                spot = QTextLayout.FormatRange()
                spot.start, spot.length = start, length
                form = QTextCharFormat()
                form.setForeground(QColor(colour))
                if bold:
                    form.setFontWeight(QFont.DemiBold)
                spot.format = form
                spots.append(spot)
        text.setFormats(spots)
        text.beginLayout()
        ty = 0.0
        while True:
            line = text.createLine()
            if not line.isValid():
                break
            line.setLineWidth(max(1, width - x))
            line.setPosition(QPointF(0, ty))
            ty += line.height()
        text.endLayout()
        p.setClipRect(QRectF(0, 0, width, self.height()))
        text.draw(p, QPointF(x, y + max(0, (beside - ty) / 2)))
        p.setFont(body)
        p.setPen(QColor(c["dim"]))
        wrap = Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap
        p.drawText(QRectF(0, y + beside + px(8), width, below), wrap, d["does"])
        used = p.boundingRect(QRectF(0, 0, width, below), wrap, d["does"]).height() if d["does"] else 0
        p.setPen(QColor(c["fg"]))
        p.drawText(QRectF(0, y + beside + px(8) + min(used, below) + px(2), width, last), wrap, d["basis"])


class DetailCard(QFrame):
    """The card beside the shelf: the view, room for one choice (a count or the Tokens), the buttons."""

    def __init__(self, view, options, buttons):
        super().__init__()
        self.setProperty("class", "card")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(*qt_theme.PAD_CARD)
        lay.setSpacing(6)
        lay.addWidget(view)
        room = QWidget()
        inner = QVBoxLayout(room)
        inner.setContentsMargins(0, 0, 0, 0)
        inner.addWidget(options)
        inner.addStretch(1)
        on_zoom(room, lambda _z: room.setFixedHeight(px(34)))
        lay.addWidget(room)
        lay.addWidget(buttons)


class Desk(QWidget):
    """The calculator's cards: one column in a narrow window; the builds across the page with the shelf and what it says beside
    each other; three columns on a full screen. The shelf ends with the window, it scrolls inside. No height follows from what
    is chosen above it."""

    MID_FROM, WIDE_FROM = 860, 1900

    def __init__(self, cards: dict, folds: tuple = ()):
        super().__init__()
        self.cards, self._area, self._busy = cards, None, False
        self._folds, self._opened = folds, None              # the cards that open on a click; the one to scroll to
        self._wide = 0                                       # the width they were placed for
        for w in cards.values():
            w.setParent(self)
            w.installEventFilter(self)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def event(self, e):
        if e.type() in (QEvent.LayoutRequest, QEvent.Show):
            self.arrange()
        return super().event(e)

    def eventFilter(self, obj, e):               # noqa: N802 – the window became higher; a card came or went
        if e.type() == QEvent.ShowToParent and self.isVisible() and any(self.cards.get(k) is obj for k in self._folds):
            self._opened = obj
            QTimer.singleShot(0, self._reveal)
        if e.type() in (QEvent.Resize, QEvent.ShowToParent, QEvent.HideToParent) and not self._busy:
            self.arrange()
        return False

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self.arrange()

    def moveEvent(self, e):                      # noqa: N802
        super().moveEvent(e)
        self.arrange()

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(px(200), 0)

    def _reveal(self):
        """A card just opened below the page: scrolled to, as much of it as fits, its head always."""
        card, self._opened = self._opened, None
        if card is None or card.isHidden() or self._area is None:
            return
        self.arrange()
        body, bar = self._area.widget(), self._page_now()
        top, high = card.mapTo(body, QPoint(0, 0)).y() - GAP, card.height() + 2 * GAP
        view = self._area.viewport().height()
        if top + high > bar.value() + view or top < bar.value():
            bar.setValue(min(top, top + high - view) if high <= view else top)

    def _page_now(self):
        """The page as high as it is now with its cards, at once: its scroll bar."""
        body, w = self._area.widget(), self
        while w is not body:
            w = w.parentWidget()
            if w.layout() is not None:
                w.layout().activate()
        QApplication.sendEvent(self._area, QEvent(QEvent.LayoutRequest))
        return self._area.verticalScrollBar()

    def _held(self):
        """(what has the keys in one of the cards and is in view, how far down it is): it stays there when a card above it gets
        higher or lower – the choice "Survivor im Team" moved away under the mouse by as many builds as came or went."""
        w = self.window().focusWidget()
        if w is None or self._area is None or self.width() != self._wide or not self.isAncestorOf(w) \
                or w.visibleRegion().isEmpty():
            return None
        return w, w.mapTo(self, QPoint(0, 0)).y()

    def _screen(self) -> int:
        """From the top of the cards to the lower end of the window, with the page not scrolled."""
        if self._area is None:
            w = self.parentWidget()
            while w is not None and not isinstance(w, QScrollArea):
                w = w.parentWidget()
            if w is None:
                return px(700)
            self._area = w
            w.viewport().installEventFilter(self)
        return self._area.viewport().height() - self.mapTo(self._area.widget(), QPoint(0, 0)).y() - 18

    def plan(self, width: int) -> tuple:
        """([cards across the page], [(share of the width, [cards])], [cards across the page below])."""
        below = ["more", *self._folds]
        if width >= px(self.WIDE_FROM):
            return [], [(0.5, ["builds", "shelf"]), (0.25, ["advice", "detail", "levers"]), (0.25, ["gains"])], below
        if width >= px(self.MID_FROM):
            side = max(0.28, px(330) / width)
            return ["builds"], [(1 - side, ["shelf", "levers", "more"]), (side, ["advice", "detail", "gains"])], below[1:]
        return [], [(1.0, ["builds", "detail", "shelf", "advice", "levers", "gains", *below])], []

    def arrange(self):
        width = self.width()
        if width <= 0 or self._busy:
            return
        held, self._busy = self._held(), True
        try:
            self._arrange(width)
        finally:
            self._busy, self._wide = False, width
        moved = held[0].mapTo(self, QPoint(0, 0)).y() - held[1] if held is not None and not held[0].isHidden() else 0
        if moved:
            at = self._area.verticalScrollBar().value() + moved
            self._page_now().setValue(at)

    def _arrange(self, width: int):
        top, columns, below = self.plan(width)
        shown = {k: w for k, w in self.cards.items() if not w.isHidden()}
        head = px(8)                                         # the page's cards stand 6 px apart, these GAP
        screen = self._screen() - head

        def high(name, w):
            card = shown[name]
            tall = card.layout().totalHeightForWidth(w) if card.layout() is not None and card.layout().hasHeightForWidth() else \
                card.heightForWidth(w) if card.hasHeightForWidth() else card.sizeHint().height()
            return max(tall, card.minimumHeight())           # not minimumSizeHint: it knows the rows of a narrow card only

        def line(names, x, y, w, given):
            for k in names:
                if k in shown:
                    h = given.get(k) or high(k, w)
                    shown[k].setGeometry(x, y, w, h)
                    y += h + GAP
            return y
        y = line(top, 0, head, width, {})
        gaps = GAP * (len(columns) - 1)
        widths = [round((width - gaps) * share) for share, _n in columns]
        widths[-1] = width - gaps - sum(widths[:-1])
        more = high("more", width if len(columns) == 3 else widths[0]) + GAP
        least = self.cards["shelf"].least(widths[0])
        if len(columns) == 3:
            shelf = max(least, screen - high("builds", widths[0]) - GAP - more)
            given = {"shelf": shelf, "gains": shelf + high("builds", widths[0]) + GAP}
        elif len(columns) == 2:
            levers = high("levers", widths[0]) + GAP + more
            beside = high("advice", widths[1]) + high("detail", widths[1]) + 2 * GAP
            both = max(least + levers, screen + head - y, beside + self.cards["gains"].minimumSizeHint().height())
            given = {"shelf": both - levers, "gains": both - beside}             # both columns end at the same height
        else:
            given = {"shelf": least + px(60), "gains": px(330)}
        x, ends = 0, [0]
        for (_share, names), w in zip(columns, widths):
            ends.append(line(names, x, y, w, given))
            x += w + GAP
        end = line(below, 0, max(ends), width, {}) - GAP
        if self.minimumHeight() != end:
            self.setMinimumHeight(end)


VIEWS = {"builds": BuildsView, "shelf": ShelfView, "detail": DetailView, "gains": GainsView, "steps": StepsView}


# ------------------------------------------------------------------ from the model
class Builder:
    """The nodes of one card (or of the page) made into the parts above; the controls go into the page's register."""

    def __init__(self, page, keys: list):
        self.page, self.keys = page, keys
        self.chips, self.fields = [], []

    def make(self, n):
        key = n["key"]
        self.keys.append(key)
        if n.get("board"):
            what, how = n["board"]
            w = getattr(self, "_" + what)(n, how)
            if what not in ("keyed", "slider"):              # (those two are one control, not a frame around it)
                self.page.controls[key] = ("box", w, None)
            return w
        kind, look = n["kind"], n.get("look") or ("",)
        w, extra = self._leaf(kind, key, look, n)
        if look[0] in ("figure", "score", "short"):
            kind = "plain"                                   # a time is nothing the search should offer
        if n.get("name"):
            w.setAccessibleName(n["name"])
            w._dbdms_fixed = True
        self.page.controls[key] = (kind, w, extra)
        return w

    def _leaf(self, kind, key, look, n):
        from .qt_pages import make_control
        post = self.page._post
        if look[0] == "figure":
            return Figure(*look[1:]), None
        if look[0] == "score":
            return Score(look[1]), None
        if look[0] == "dot":
            return DotLabel(look[1]), None
        if look[0] == "short":
            return Says(look[1]), None
        if kind == "hotkey":
            return KeyChip(key, post, self.chips), None
        if kind == "image":
            return Sign(), None
        if kind == "rounds":
            return RoundsView(), None
        if kind == "view":
            from . import qt_calc
            return (VIEWS.get(look[0]) or qt_calc.VIEWS[look[0]])(key, post), None
        if kind == "entry" and look[0] == "name":
            w = NameEdit()
            w.textEdited.connect(lambda text: post("act", (key, text)))
            return w, None
        if kind == "combo" and look[0] == "name":
            w = guard_wheel(NameCombo())
            w.activated.connect(lambda i: post("act", (key, w.itemText(i))))
            return w, None
        if kind == "button" and look[0] == "sign":
            w = SignButton()
            w.clicked.connect(lambda _c=False: post("act", (key, None)))
            return w, None
        w, extra = make_control(kind, key, post, switch=kind == "check")
        if kind == "entry":
            on_zoom(w, lambda _z: w.setFixedWidth(px(look[1] if look[0] == "wide" else 90)))
        elif kind == "button" and look[0] == "quiet":
            w.setObjectName("boardquiet")
        elif kind == "check":
            w.layout().setAlignment(w.box, Qt.AlignVCenter)
        elif kind == "combo":
            w.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
            w.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
            w.setMinimumWidth(0)
            w.setMinimumContentsLength(4)
        return w, extra

    def _part(self, n, _how):
        return Part([self.make(c) for c in n["children"]])

    def _stack(self, n, _how):
        return Part([self.make(c) for c in n["children"]], stack=True)

    def _row(self, n, how):
        return Row([self.make(c) for c in n["children"]], **how)

    def _shares(self, n, how):
        return ShareRow([self.make(c) for c in n["children"]], list(how["shares"]))

    def _keyed(self, n, _how):
        """[button, its hotkey]: the button itself is the control, the frame around it only the model's."""
        first, second = n["children"]
        b = KeyButton()
        key = first["key"]
        b.clicked.connect(lambda _c=False: self.page._post("act", (key, None)))
        self.keys.append(key)
        self.page.controls[key] = ("button", b, None)
        b.add_chip(self.make(second))
        return b

    def _field(self, n, _how):
        name, control = n["children"]
        return Row([Field(self.make(name), self.make(control), self.fields)])

    def _slider(self, n, _how):
        from .qt_pages import make_control
        c = n["children"][0]
        w, (name, s, value) = make_control("slider", c["key"], self.page._post)
        self.keys.append(c["key"])
        s.setMaximumWidth(16777215)
        name.setMinimumWidth(0)
        on_zoom(value, lambda _z: value.setMinimumWidth(px(48)))
        row = Row([Field(name, s, self.fields, value)])
        self.page.controls[c["key"]] = ("slider", row, (name, s, value))
        w.deleteLater()                                      # only its three parts are used
        return row

    def _rows(self, n, how):
        card = RowsCard()
        lay = QVBoxLayout(card)
        lay.setContentsMargins(0, 0, 0, px(4) if how.get("foot") else 0)
        lay.setSpacing(0)
        kids = n["children"]
        head = HeadRow([self.make(c) for c in kids if c.get("look") == ("head",)])
        lay.addWidget(head)
        self.page.controls[n["key"] + "#title"] = ("title", head, None)
        for c in kids:
            if c.get("look") == ("head",):
                continue
            if c.get("board"):
                w = self.make(c)
                if not isinstance(w, Row):
                    w = Row([w])
            elif c["kind"] == "rounds":
                w = self.make(c)
                lay.addWidget(_Line())
            elif c.get("fold"):
                inner = QWidget()
                self.page._build(c, QVBoxLayout(inner), self.keys)
                inner.layout().setContentsMargins(0, 0, 0, 0)
                w = Row([inner])
            else:
                w = Row([self.make(c)])
            grows = isinstance(w, RoundsView) or bool(getattr(w, "_tall", 0))
            lay.addWidget(w, 1 if grows else 0)
            if grows:
                card.tall.append(w)
        if not card.tall:
            lay.addStretch(1)
        return card

    def _plain(self, c) -> QWidget:
        """A child built as on any other page, taken out of the layout it was built into."""
        if c.get("board") or c["kind"] == "view":
            return self.make(c)
        lay = QVBoxLayout()
        self.page._build(c, lay, self.keys)
        w = lay.itemAt(0).widget()
        lay.removeWidget(w)
        forget_items(lay)
        return w

    def _panel(self, n, _how):
        card = QFrame()
        card.setProperty("class", "card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(*qt_theme.PAD_CARD)
        lay.setSpacing(6)
        for c in n["children"]:
            lay.addWidget(self._plain(c))
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)      # not Maximum: that holds it at the height of one row
        return card

    def _choices(self, n, _how):
        """Names above their choices, all equally wide."""
        w = QWidget()
        grid = TileGrid(min_width=132, columns=7, spacing=10, stretch=False)
        w.setLayout(grid)
        on_zoom(w, lambda _z: setattr(grid, "min_width", px(132)))
        for c in n["children"]:
            cell = self._plain(c)
            for box in cell.findChildren(QComboBox):
                cell.layout().setAlignment(box, Qt.Alignment())
                box.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
                box.setMinimumWidth(0)
            grid.addWidget(cell)
        return w

    def _detail(self, n, _how):
        return DetailCard(*[self._plain(c) for c in n["children"]])

    def _desk(self, n, how):
        cards = {how["names"][c["key"]]: self._plain(c) for c in n["children"]}
        for name, button in how["openers"].items():          # the search finds what is in a closed card and opens it
            cards[name].setProperty("fold_body", True)
            cards[name]._dbdms_opener = self.page.controls[button][1]
        return Desk(cards, how["folds"])

    def _answer(self, n, _how):
        from .qt_calc import answer
        return answer([self._plain(c) for c in n["children"]])

    def _levers(self, n, _how):
        from .qt_calc import levers
        parts = [self._plain(c) for c in n["children"]]
        return levers(parts[:-1], parts[-1])

    def _plan(self, n, how):
        return Plan([Builder(self.page, self.keys).make(c) for c in n["children"]], how["main"])


class _Line(QWidget):
    """The line between two rows where the lower one draws none."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(1)

    def paintEvent(self, _e):                    # noqa: N802
        QPainter(self).fillRect(self.rect(), QColor(_c()["border"]))
