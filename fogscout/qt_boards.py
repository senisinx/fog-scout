"""FSC-0113: the parts of the pages "1v1" and "Timer" – cards of rows across their whole width, a row that fills like a
bar, figures that grow with the window, a button with its hotkey on it – and how the cards stand on the page.

Built by qt_pages.AutoPage from the UI model (uimodel.board / uimodel.look; app_qt.ui_layout passes both on). Sizes come
from the window alone, never from what is shown: a running clock moves nothing."""
from __future__ import annotations

from PySide6.QtCore import QEvent, QPointF, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from . import qt_icons, qt_theme
from .editorparts import ShortLine
from .i18n import _
from .qt_common import _label, _set, guard_wheel, on_zoom, pixmap_from_pil
from .qt_views import HotkeyButton

WIDE_FROM = 1900             # px (× zoom): from this page width the cards stand in two columns
PAIR_FROM = 760              # … and from this one the small cards stand side by side
LARGE_FROM = 1000            # … and from this row width a row's symbol and score are drawn larger
COLUMNS = (5, 3)             # the two columns' shares of the width
GAP = 14
TINT = 0.2                   # how strongly a row's bar is coloured
SIGN_BACK = "#262230"        # behind the game's white symbols on a light page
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
        return max(0, px(self._tall) - self.heightForWidth(self.width())) if self._tall else 0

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

    def scale(self, width: int):
        """Its symbol and score for this row width – by the width alone, and before the row is asked for its height."""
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
    WIDE_FROM on two columns, the main cards left. Free height goes to the main cards, as far as they have use for it."""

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
        return 2 if width >= px(WIDE_FROM) else 1

    def arrange(self):
        width, gap = self.width(), GAP
        if width <= 0:
            return
        left = width
        if self.columns(width) == 2:
            left = round((width - gap) * COLUMNS[0] / sum(COLUMNS))
            side = [[w] for w in self.more]
            x, wide = left + gap, width - left - gap
        elif width >= px(PAIR_FROM) and len(self.more) > 1:
            side, x, wide = [self.more], 0, (width - gap * (len(self.more) - 1)) // len(self.more)
        else:
            side, x, wide = [[w] for w in self.more], 0, width
        for w in self.main:
            for row in w.findChildren(Row):
                row.scale(left)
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

    def _plan(self, n, how):
        return Plan([Builder(self.page, self.keys).make(c) for c in n["children"]], how["main"])


class _Line(QWidget):
    """The line between two rows where the lower one draws none."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(1)

    def paintEvent(self, _e):                    # noqa: N802
        QPainter(self).fillRect(self.rect(), QColor(_c()["border"]))
