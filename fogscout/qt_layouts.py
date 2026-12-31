"""Layouts of the control window that follow its width (since 1.59.1, user's wish: a narrow window cut things
off): a row that wraps when it does not fit (FlowRow), tiles that take fewer columns (TileGrid) and a tick box
whose text wraps (WrapCheck – Qt's QCheckBox keeps its text on one line and makes the page wider)."""
from __future__ import annotations

import functools
from itertools import combinations

import shiboken6
from PySide6.QtCore import QPoint, QRect, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QBoxLayout, QCheckBox, QGridLayout, QHBoxLayout, QLabel, QLayout, QSizePolicy, QVBoxLayout,
                               QWidget)

from . import qt_theme


def forget_items(layout):
    """Every place that asks a layout of Qt's own for ``itemAt`` calls this when it is done with the items.
    PySide (6.11.2, 6.12.1 and its main branch too) keeps the Python side of an item listed under its address for as long as
    the layout lives. When its widget moves to another layout or is deleted, Qt deletes the item and nobody tells
    PySide; a Python-made object that gets that very address later (a list's entry, a timer) then takes the whole
    program down when Qt deletes it: Shiboken::Object::destroy finds "a" wrapper there and reads its own, freed one.
    Forgotten at once, an item cannot be found there. The items themselves stay as they are."""
    if isinstance(layout, _Layout):
        return                                               # these are in use (_items): _Layout.invalidate
    for i in range(layout.count()):
        item = layout.itemAt(i)
        inner = item.layout()
        if inner is not None:
            forget_items(inner)
        else:
            shiboken6.invalidate(item)


def _forgetting(add):
    """``add`` = addLayout/insertLayout: PySide itself asks for every item of the layout that is added."""
    @functools.wraps(add)
    def call(self, *args, **kw):
        out = add(self, *args, **kw)
        for a in (*args, *kw.values()):
            if isinstance(a, QLayout):
                forget_items(a)
        return out
    call.forgets = True
    return call


def layouts_forget():
    """Once per program, before a window is built (qt_common): Qt's own addLayout for everybody, as nobody would think of it."""
    for cls, name in ((QBoxLayout, "addLayout"), (QBoxLayout, "insertLayout"), (QGridLayout, "addLayout")):
        if not hasattr(getattr(cls, name), "forgets"):
            setattr(cls, name, _forgetting(getattr(cls, name)))


def _height(item, width: int) -> int:
    return item.heightForWidth(width) if item.hasHeightForWidth() else item.sizeHint().height()


def _one_line(label) -> int:
    """Width of a label's text on one line (a word-wrapping QLabel reports a narrower size hint and wraps)."""
    m = label.contentsMargins()
    fm = label.fontMetrics()
    lines = (label.text() or "").split("\n")
    return max(fm.horizontalAdvance(t) for t in lines) + m.left() + m.right() + 2 * label.margin() + 2


def _natural(item) -> int:
    """1.8.7: the width an item wants in a row – a wrapping label or tick box only wraps when the row is too
    narrow for its text on one line (before, "übriger Desktop-Ton" wrapped in a wide window and its tick sat
    above the others)."""
    w = item.widget()
    if w is not None:
        if isinstance(w, QLabel) and w.wordWrap():
            return max(w.minimumWidth(), _one_line(w))
        if hasattr(w, "natural_width"):
            return max(w.minimumWidth(), w.natural_width())
    return item.sizeHint().width()


def _grown(items, widths, spare: int) -> list:
    """1.55: the room left in a row goes to the items that may grow (a widget's ``_grow_to`` – the calculator's
    choices, whose names are longer than the box), shared equally, none past its limit."""
    widths = list(widths)
    limits = [getattr(it.widget(), "_grow_to", 0) if it.widget() is not None else 0 for it in items]
    while spare > 0:
        able = [i for i, top in enumerate(limits) if top > widths[i]]
        if not able:
            break
        step = max(1, spare // len(able))
        for i in able:
            add = min(step, limits[i] - widths[i], spare)
            widths[i] += add
            spare -= add
            if spare <= 0:
                break
    return widths


class _Layout(QLayout):
    def __init__(self, parent=None, spacing=8):
        super().__init__(parent)
        self._items = []
        self._taken = []                     # taken out, until Qt has deleted them (invalidate)
        self._heights = {}                   # width -> height (heightForWidth), until invalidate()
        self._gap = spacing
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item):
        self._items.append(item)
        self._heights.clear()

    def count(self):
        return len(self._items)

    def itemAt(self, i):
        return self._items[i] if 0 <= i < len(self._items) else None

    def takeAt(self, i):
        self._heights.clear()
        if not 0 <= i < len(self._items):
            return None
        self._taken.append(self._items.pop(i))
        return self._taken[-1]

    def _shown(self):
        return [it for it in self._items if not (it.widget() is not None and it.widget().isHidden())]

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        # 1.54.1 (measured: the calculator's page asked 18 000 times while its 556 controls were first shown –
        # 1.7 s of its 2.4 s): the height for a width is worked out once and kept until Qt says that something
        # in the row changed (invalidate: an item shown, hidden, another text or size)
        h = self._heights.get(width)
        if h is None:
            if len(self._heights) > 8:                       # a window being dragged asks for many widths
                self._heights.clear()
            h = self._heights[width] = self._place(QRect(0, 0, width, 0), apply=False)
        return h

    def invalidate(self):
        self._heights.clear()
        while self._taken:                   # Qt calls this right after it has deleted what it took (forget_items)
            shiboken6.invalidate(self._taken.pop())
        super().invalidate()

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._place(rect, apply=True)

    def sizeHint(self):
        return self.minimumSize()


class FlowRow(_Layout):
    """Controls side by side; ``right`` of them (the last ones) sit at the right end – like a row with a stretch.
    When they do not fit in one line, all of them flow on, line by line, left-aligned."""

    def __init__(self, parent=None, spacing=8):
        super().__init__(parent, spacing)
        self.right = 0                       # how many of the last items go to the right end
        self.line_gap = None                 # between the lines after a wrap (None: like between the items)
        self.fill_lines = False              # 1.57.207: items with ``_grow_to`` fill their line after a wrap too

    def minimumSize(self):
        # the height of one line: the real height comes from heightForWidth (a minimum for the narrowest width
        # would leave a gap below in a wide window)
        items = self._shown()
        w = max((it.minimumSize().width() for it in items), default=0)
        return QSize(w, max((it.minimumSize().height() for it in items), default=0))

    def sizeHint(self):
        items = self._shown()
        w = sum(_natural(it) for it in items) + self._gap * max(0, len(items) - 1)
        return QSize(w, max((it.sizeHint().height() for it in items), default=0))

    def _place(self, rect, apply):
        items = self._shown()
        if not items:
            return 0
        widths = [min(_natural(it), rect.width()) for it in items]
        total = sum(widths) + self._gap * (len(items) - 1)
        lines, line, x = [], [], 0
        for it, w in zip(items, widths):
            if line and x + w > rect.width():
                lines.append(line)
                line, x = [], 0
            line.append((it, w))
            x += w + self._gap
        lines.append(line)
        one_line = total <= rect.width()
        if one_line and total < rect.width():
            widths = _grown(items, widths, rect.width() - total)
        elif self.fill_lines:
            for i, line in enumerate(lines):
                its, ws = [it for it, _w in line], [w for _it, w in line]
                spare = rect.width() - sum(ws) - self._gap * (len(line) - 1)
                lines[i] = list(zip(its, _grown(its, ws, spare)))
        n_right = min(self.right, len(items)) if one_line else 0
        y, gap = rect.y(), self._gap if self.line_gap is None else self.line_gap
        for line in ([[(it, w) for it, w in zip(items, widths)]] if one_line else lines):
            h = max(_height(it, w) for it, w in line)
            x = rect.x()
            for i, (it, w) in enumerate(line):
                if n_right and i == len(line) - n_right:          # the right group: to the right end
                    rest = sum(ww for _it, ww in line[i:]) + self._gap * (n_right - 1)
                    x = rect.right() + 1 - rest
                if apply:
                    ih = _height(it, w)
                    it.setGeometry(QRect(QPoint(x, y + (h - ih) // 2), QSize(w, ih)))
                x += w + self._gap
            y += h + gap
        return y - gap - rect.y()


class HeadRows(FlowRow):
    """FSC-0116: whole rows below each other (the filters, …, the way back). The second one (``links``) shares a line,
    at its right end: that of the first row where both fit, else that of the last one, else it has a line of its own."""

    def _place(self, rect, apply):
        shown = self._shown()
        links = self._items[1] if len(self._items) > 1 and self._items[1] in shown else None
        rows = [it for it in shown if it is not links]
        beside = None
        if links is not None:
            room = _natural(links) + self._gap
            beside = next((it for it in (rows[:1] + rows[1:][-1:]) if _natural(it) + room <= rect.width()), None)
            if beside is None:
                rows.insert(1, links)
        y = rect.y()
        for it in rows:
            w = rect.width() - (_natural(links) + self._gap if it is beside else 0)
            h = _height(it, w)
            if it is beside:
                h = max(h, _height(links, _natural(links)))
                if apply:
                    links.setGeometry(QRect(rect.right() + 1 - _natural(links), y, _natural(links), h))
            if apply:
                it.setGeometry(QRect(rect.x(), y, w, h))
            y += h + self._gap
        return max(0, y - self._gap - rect.y())


class TileGrid(_Layout):
    """Tiles of equal width: as many columns as fit with ``min_width`` each (at most ``columns``), the rest on
    the next lines – six tiles side by side in a wide window, two or three below each other in a narrow one."""

    def __init__(self, parent=None, min_width=150, columns=6, spacing=12, stretch=True):
        super().__init__(parent, spacing)
        self.min_width = min_width
        self.columns = columns
        self.stretch = stretch      # 1.24.7: False = few tiles keep the width of a full row, not half the page
        self.whole_words = False    # FSC-0061: fewer columns when a tile's longest word needs more than min_width
        self.least_of = None        # FSC-0116: a function: the width a tile needs now (a chart whose text grew)
        self.more = None            # FSC-0116: (width, columns) – up to that many once each is this wide
        self.last_spans = False     # FSC-0116: the last tile takes what its row has left (cards of different content)

    def _least(self) -> int:
        least = max(self.min_width, self.least_of() if self.least_of else 0)
        if not self.whole_words:
            return least
        return max([least] + [it.minimumSize().width() for it in self._shown()])

    def minimumSize(self):
        items = self._shown()           # one row high, like FlowRow: heightForWidth gives the real height
        w = min(self.min_width, max((it.minimumSize().width() for it in items), default=0)) if items else 0
        return QSize(w, max((it.minimumSize().height() for it in items), default=0))

    def sizeHint(self):
        n = min(len(self._shown()), self.columns)
        w = n * self.min_width + self._gap * max(0, n - 1)
        return QSize(w, self.heightForWidth(w))

    def cols_for(self, width: int) -> int:
        """Columns for this width, evened out: four tiles 2 × 2 rather than 3 + 1, six 3 + 3 rather than 4 + 2."""
        n = len(self._shown())
        fit = max(1, (width + self._gap) // (self._least() + self._gap))
        if self.more and (width + self._gap) // (self.more[0] + self._gap) >= self.more[1]:
            return min(n or 1, self.more[1]) if n != self.more[1] + 1 else 2          # three and one: two and two
        if not self.stretch:
            return max(1, min(self.columns, fit))
        cols = max(1, min(n or 1, self.columns, fit))
        rows = -(-max(n, 1) // cols)
        return -(-max(n, 1) // rows)

    def _place(self, rect, apply):
        items = self._shown()
        if not items:
            return 0
        cols = self.cols_for(rect.width())
        w = (rect.width() - self._gap * (cols - 1)) // cols
        y = rect.y()
        for start in range(0, len(items), cols):
            row = items[start:start + cols]
            h = max(_height(it, self._wide(i, row, cols, w, rect.width())) for i, it in enumerate(row))
            for i, it in enumerate(row):
                if apply:
                    x = rect.x() + i * (w + self._gap)
                    it.setGeometry(QRect(x, y, self._wide(i, row, cols, w, rect.width()), h))
            y += h + self._gap
        return y - self._gap - rect.y()

    def _wide(self, i, row, cols, w, whole) -> int:
        last = self.last_spans and i == len(row) - 1 and len(row) < cols
        return whole - i * (w + self._gap) if last else w


class TileGroups(_Layout):
    """FSC-0116: groups of tiles, each under its heading, one after the other in reading order. All tiles have the same
    width (as many columns as fit with ``min_width``, at most ``columns``); a group that fits into what a line has left
    stands beside the one before it, a larger one has lines of its own."""

    HEAD_GAP, LINE_GAP = 10, 18            # px between a heading and its tiles; below a line of groups

    def __init__(self, parent=None, min_width=150, columns=6, spacing=12):
        super().__init__(parent, spacing)
        self.min_width = min_width
        self.columns = columns
        self._groups = []                  # [(heading's item, [the tiles' items])]

    def add_group(self, head, tiles):
        first = len(self._items)
        for w in (head, *tiles):
            self.addWidget(w)
        self._groups.append((self._items[first], self._items[first + 1:]))

    def take_group(self, head) -> list:
        """The widgets of the group under ``head`` (it first), out of the layout."""
        group = next((g for g in self._groups if g[0].widget() is head), None)
        if group is None:
            return []
        self._groups.remove(group)
        widgets = [it.widget() for it in (group[0], *group[1])]
        for it in (group[0], *group[1]):
            self.takeAt(self._items.index(it))
        return widgets

    def minimumSize(self):
        return QSize(self.min_width, 0)    # heightForWidth gives the real height

    def cols_for(self, width: int) -> int:
        return max(1, min(self.columns, (width + self._gap) // (self.min_width + self._gap)))

    def _place(self, rect, apply):
        cols = self.cols_for(rect.width())
        step = (rect.width() + self._gap) // cols            # a column with its gap
        lines, line, used = [], [], 0
        for head, tiles in self._groups:
            tiles = [it for it in tiles if not it.widget().isHidden()]
            if not tiles or head.widget().isHidden():
                continue
            title = -(-(_natural(head) + self._gap) // step)               # a short group is as wide as its heading
            span = min(cols, max(len(tiles), title))
            if line and used + span > cols:
                lines.append(line)
                line, used = [], 0
            line.append((used, span, head, tiles))
            used += span
        lines += [line] if line else []
        y = rect.y()
        for line in lines:
            high = max(_height(head, span * step - self._gap) for _at, span, head, _t in line)
            under = y
            for at, span, head, tiles in line:
                x = rect.x() + at * step
                if apply:
                    head.setGeometry(QRect(x, y, span * step - self._gap, high))
                ty = y + high + self.HEAD_GAP
                for start in range(0, len(tiles), span):
                    row = tiles[start:start + span]
                    h = max(_height(it, step - self._gap) for it in row)
                    for i, it in enumerate(row):
                        if apply:
                            it.setGeometry(QRect(x + i * step, ty, step - self._gap, h))
                    ty += h + self._gap
                under = max(under, ty - self._gap)
            y = under + self.LINE_GAP
        return max(0, y - self.LINE_GAP - rect.y())


class BlockColumns(_Layout):
    """FSC-0128: blocks read down one column, then the next – as many columns as fit with ``min_width`` (× text zoom)
    each, their order kept, cut where the tallest column is lowest."""

    MOST = 3

    def __init__(self, min_width: int, spacing=32):
        super().__init__(None, spacing)
        self.min_width = min_width
        self.line_gap = 10

    def minimumSize(self):
        items = self._shown()
        return QSize(max((it.minimumSize().width() for it in items), default=0),
                     max((it.minimumSize().height() for it in items), default=0))

    def _cut(self, heights: list, cols: int) -> list:
        """The number of blocks in each column."""
        best = None
        for ends in combinations(range(1, len(heights)), cols - 1):
            edges = (0,) + ends + (len(heights),)
            tall = max(sum(heights[a:b]) + self.line_gap * (b - a - 1) for a, b in zip(edges, edges[1:]))
            if best is None or tall < best[0]:
                best = (tall, [b - a for a, b in zip(edges, edges[1:])])
        return best[1]

    def _place(self, rect, apply):
        items = self._shown()
        if not items:
            return 0
        fit = (rect.width() + self._gap) // (round(self.min_width * qt_theme.current_zoom()) + self._gap)
        cols = max(1, min(self.MOST, len(items), fit))
        w = (rect.width() - self._gap * (max(cols, min(fit, 2)) - 1)) // max(cols, min(fit, 2))     # one block alone: half
        heights = [_height(it, w) for it in items]
        tall, at = 0, 0
        for c, n in enumerate(self._cut(heights, cols)):
            y = 0
            for it, h in zip(items[at:at + n], heights[at:at + n]):
                if apply:
                    it.setGeometry(QRect(rect.x() + c * (w + self._gap), rect.y() + y, w, h))
                y += h + self.line_gap
            tall, at = max(tall, y - self.line_gap), at + n
        return tall


class RowBlock(QWidget):
    """FSC-0128: the rows of one group with a fine line between them (never under a heading or above an explanation)."""

    def __init__(self):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(9)

    def paintEvent(self, _e):
        lay = self.layout()
        items = [it for it in (lay.itemAt(i) for i in range(lay.count())) if not it.isEmpty()]
        kind = lambda it: it.widget().property("class") if it.widget() is not None else None     # noqa: E731
        p = QPainter(self)
        p.setPen(QColor(qt_theme.fine(qt_theme.colours(qt_theme.current_dark()))["hair"]))
        for a, b in zip(items, items[1:]):
            if kind(a) != "sub" and kind(b) not in ("sub", "hint"):
                y = (a.geometry().bottom() + b.geometry().top()) // 2
                p.drawLine(0, y, self.width(), y)
        p.end()
        forget_items(lay)


class _ClickLabel(QLabel):
    def __init__(self, box):
        super().__init__()
        self.setTextFormat(Qt.PlainText)          # 1.57.62 (security review): never HTML (qt_common._label)
        self._box = box

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and self._box.isEnabled():
            self._box.click()


class WrapCheck(QWidget):
    """A tick box whose text wraps in a narrow window; otherwise like QCheckBox (text, checked, clicked)."""

    clicked = Signal(bool)

    def __init__(self, box=None, right=False):
        """``box`` (1.57.76): another checkable button in the tick box's place – the overview's on / off switches.
        ``right`` (1.57.89): the box after the text, at the row's right end (a row of the settings)."""
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12 if right else 6)
        self.box = box if box is not None else QCheckBox()
        self.label = _ClickLabel(self.box)
        self.label.setWordWrap(True)
        self.label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        if right:
            lay.addWidget(self.label, 1)
            lay.addWidget(self.box, 0, Qt.AlignTop)
        else:
            lay.addWidget(self.box, 0, Qt.AlignTop)
            lay.addWidget(self.label, 1)
        self.box.clicked.connect(lambda _c=False: self.clicked.emit(self.box.isChecked()))

    def natural_width(self) -> int:
        """Box + text on one line (FlowRow): wraps only when the row is narrower."""
        return self.box.sizeHint().width() + self.layout().spacing() + _one_line(self.label)

    def text(self) -> str:
        return self.label.text()

    def setText(self, text: str):
        self.label.setText(text)
        self.box.setAccessibleName(text)      # 1.55.7 (a11y audit): the box's text is the label beside it – a
                                              # screen reader read an unnamed tick box

    def isChecked(self) -> bool:
        return self.box.isChecked()

    def setChecked(self, on: bool):
        self.box.setChecked(on)

    def click(self):
        self.box.click()
