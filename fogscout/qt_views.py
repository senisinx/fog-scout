"""Qt views of the UI model's larger widgets: tables, the log, hotkey buttons, charts, the dashboard, tiles and colour
swatches (drawn from the model's data, clicks go back through ``post``).
"""
from __future__ import annotations

import html
import sys

from PySide6.QtCore import QEvent, QRect, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QContextMenuEvent, QPainter
from PySide6.QtWidgets import (QLabel, QAbstractItemView, QAbstractScrollArea, QHBoxLayout, QHeaderView, QPlainTextEdit, QProgressBar,
                               QPushButton, QSizePolicy, QStyle, QStyledItemDelegate, QStyleOptionHeader,
                               QStyleOptionViewItem, QToolTip, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme
from .catalog import round_map as shown
from .qt_layouts import FlowRow, TileGrid
from .i18n import _
from .qt_common import TitleRow, _label, _card, _set, _tip, on_zoom
from .textnorm import fmt_duration


ELIDE_SLACK = 2                          # px: ElideButton keeps its whole text this close to its width


class ElideLabel(QLabel):
    """A line (of the map profile, of the last rounds) that ends in "…" when its column is narrower – the whole text
    is then its tooltip
    ("Niederlage (von Hand)" in a narrow pane); it never asks for more room than "…"."""

    def __init__(self):
        super().__init__()
        self.setTextFormat(Qt.PlainText)
        self.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self._full = ""

    def full_text(self) -> str:
        return self._full

    def set_full_text(self, text: str):
        if text != self._full:
            self._full = text
            self.updateGeometry()
            self._elide()

    def sizeHint(self):                         # noqa: N802
        s = super().sizeHint()
        return QSize(self.fontMetrics().horizontalAdvance(self._full) + 2, s.height())

    def minimumSizeHint(self):                  # noqa: N802
        s = super().minimumSizeHint()
        return QSize(self.fontMetrics().horizontalAdvance("…") + 2, s.height())

    def resizeEvent(self, e):                   # noqa: N802
        super().resizeEvent(e)
        self._elide()

    def changeEvent(self, e):                   # noqa: N802
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self._elide()

    def _elide(self):
        fm = self.fontMetrics()
        fits = fm.horizontalAdvance(self._full) <= self.width()
        text = self._full if fits else fm.elidedText(self._full, Qt.ElideRight, self.width())
        if self.text() != text:
            self.setText(text)
        tip = "" if fits else self._full
        if self.toolTip() != tip:
            self.setToolTip(tip)


class ElideButton(QPushButton):
    """1.23 (audit, prompt.md, seen at 1280 px): a button whose text ends in "…" when its room is narrower than
    the text – a tile's "Match-Daten einrichten …" was cut on both sides ("atch-Daten einrichten"). It asks for its
    whole text and can shrink to "…"; the whole text is its tooltip anyway."""

    def __init__(self):
        super().__init__()
        self._full = ""

    def full_text(self) -> str:
        return self._full

    def set_full_text(self, text: str):
        if text != self._full:
            self._full = text
            self._elide()
            self.updateGeometry()

    def _pad(self) -> int:
        return super().sizeHint().width() - self.fontMetrics().horizontalAdvance(self.text())

    def sizeHint(self):
        s = super().sizeHint()
        fm = self.fontMetrics()
        return QSize(s.width() - fm.horizontalAdvance(self.text()) + fm.horizontalAdvance(self._full), s.height())

    def minimumSizeHint(self):
        s = super().minimumSizeHint()
        return QSize(min(s.width(), self._pad() + self.fontMetrics().horizontalAdvance("…")), s.height())

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._elide()

    def _elide(self):
        # 1.23.1 (CI, other fonts): at exactly its size hint elidedText cut the last character – its measure differs
        # from horizontalAdvance by a fraction of a pixel; the whole text stays while it fits within ELIDE_SLACK
        fm = self.fontMetrics()
        room = max(0, self.width() - self._pad())
        if not self._full:
            text = ""
        elif fm.horizontalAdvance(self._full) <= room + ELIDE_SLACK:
            text = self._full
        else:
            text = fm.elidedText(self._full, Qt.ElideRight, room)
        if text != self.text():
            super().setText(text)


class FactBox(QWidget):
    """Title, big value, optional bar and a small line (map card values and today's tiles)."""

    def __init__(self, bar=False, post=None):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(2)
        self.title = _label(cls="dim")
        self.title.setWordWrap(True)             # 1.8.2: "Bloodpoints pro Stunde" was cut in a narrow window
        self.value = _label(cls="kpi")
        lay.addWidget(self.title)
        lay.addWidget(self.value)
        self.bar = None
        if bar:
            self.bar = QProgressBar()
            self.bar.setObjectName("factbar")    # 1.17: a quiet ratio bar – the accent stays for state
            self.bar.setTextVisible(False)
            self.bar.setRange(0, 1000)
            lay.addWidget(self.bar)
        self.sub = _label(cls="dim")
        lay.addWidget(self.sub)
        # 1.2.15: a fact can carry a small button (overview: "Server aus" → server tab, no stats data → setup)
        self._post, self._action = post, ""
        self.link = ElideButton()                # 1.23: ends in "…" in a narrow tile
        self.link.setFocusPolicy(Qt.TabFocus)
        self.link.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
        self.link.clicked.connect(lambda _c=False: self._post and self._action and self._post(self._action))
        self.link.hide()
        lay.addWidget(self.link, 0, Qt.AlignLeft)
        lay.addStretch(1)                        # 1.8.8: top-aligned – tiles of one row keep their titles level
        self._colour = None
        self._open = ""                          # 1.38.53: a click on the tile shows what it counts
        self._note = ""                          # FSC-0097: Tile.tip

    def _set_open(self, key: str, note: str = ""):
        """1.38.53 (user: "auf Rounds 8 heute klicken soll mir diese zeigen"): a tile with a target – pointing hand,
        tooltip, Tab focus, the card lights its border on hover (qt_theme: [link="true"]); a click or Enter posts
        ("tile_open", key). ``note``: a line of its own above it in the tooltip."""
        if (key, note) == (self._open, self._note):
            return
        self._open, self._note = key, note
        self.setCursor(Qt.PointingHandCursor if key else Qt.ArrowCursor)
        self.setToolTip("\n".join(x for x in (note, _("Zeigt, was diese Kachel zählt") if key else "") if x))
        self.setFocusPolicy(Qt.TabFocus if key else Qt.NoFocus)
        card = self.parentWidget()
        if card is not None and card.property("class") == "card":
            card.setProperty("link", "true" if key else "false")
            card.style().unpolish(card)
            card.style().polish(card)

    def mouseReleaseEvent(self, e):
        if self._open and self._post and e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self._post("tile_open", self._open)
            return
        super().mouseReleaseEvent(e)

    def keyPressEvent(self, e):
        if self._open and self._post and e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self._post("tile_open", self._open)
            return
        super().keyPressEvent(e)

    def show_fact(self, f):
        _set(self.title, f.title)
        _set(self.value, f.value)
        if self.value.isHidden() == bool(f.value):      # 1.24.7: no value, no empty big line
            self.value.setVisible(bool(f.value))
        _set(self.sub, f.sub)
        action = getattr(f, "action", "") if self._post else ""
        if action != self._action or (action and self.link.full_text() != f.action_label):
            self._action = action
            self.link.set_full_text(f.action_label if action else "")
            self.link.setToolTip(_tip(f.action_label) if action else "")
            self.link.setVisible(bool(action))
        self._set_open(getattr(f, "open", "") if self._post else "", getattr(f, "tip", ""))
        colour = qt_theme.readable(f.colour) if f.colour is not None else None    # 1.22.3: readable on light
        if colour != self._colour:
            self._colour = colour
            self.value.setStyleSheet(f"color: {colour};" if colour else "")
        if self.bar is not None:
            self.bar.setVisible(f.frac is not None)
            self.bar.setValue(round(1000 * min(1.0, max(0.0, f.frac or 0.0))))


CHECKS = {"check:on": Qt.Checked, "check:off": Qt.Unchecked, "check:part": Qt.PartiallyChecked}   # uimodel.CHECK_*


def _check(item, tags):
    """A row tagged uimodel.CHECK_*: a tick box in the first column. Not user-checkable – the click goes to the
    model like any click on the row, the model toggles and sends the new tag."""
    state = next((CHECKS[t] for t in tags if t in CHECKS), None)
    if state is not None and item.data(0, Qt.CheckStateRole) != state:
        item.setCheckState(0, state)


SIGNS = {"★": "star", "⚑": "flag", "▶": "play"}     # 1.25: status characters of a column → glyphs (qt_icons)


def sign_words(text: str) -> str:
    """The words for a status cell ("★  ⚑2  ▶…"): the tooltip of the drawn signs."""
    out = []
    for token in str(text or "").split():
        head, rest = token[:1], token[1:]
        if head == "★":
            out.append(_("behalten (nie aufgeräumt)"))
        elif head == "⚑":
            out.append(_("{n} Marken", n=rest) if rest not in ("", "1") else _("1 Marke"))
        elif head == "▶":
            out.append(_("wartet auf den YouTube-Upload") if rest else _("auf YouTube"))
        else:
            out.append(token)
    return " · ".join(out)


class SignsDelegate(QStyledItemDelegate):
    """1.25 (audit: the last Unicode symbols of the window, ★ ⚑ ▶ from whatever font the system has): draws a
    status cell's characters as the window's glyphs, the numbers after them as text; the cell keeps its text
    (sorting, copying, tests) and says it in words as the tooltip."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pix = {}

    def _glyph(self, name, colour, size, ratio):
        key = (name, colour, size, ratio)
        pm = self._pix.get(key)
        if pm is None:
            from . import qt_icons
            pm = self._pix[key] = qt_icons.pixmap(name, colour, size, ratio)
        return pm

    def paint(self, p, opt, index):
        text = str(index.data() or "")
        o = QStyleOptionViewItem(opt)
        self.initStyleOption(o, index)
        o.text = ""
        widget = o.widget
        widget.style().drawControl(QStyle.CE_ItemViewItem, o, p, widget)
        c = qt_theme.colours(qt_theme.current_dark())
        colour = c["on_select"] if o.state & QStyle.State_Selected else c["fg"]
        size = qt_theme.icon_px(qt_theme.ICON["s"])       # 1.55.7: with the text zoom
        ratio = widget.devicePixelRatioF() if widget is not None else 1.0
        x, mid = o.rect.x() + 6, o.rect.center().y()
        p.save()
        p.setPen(QColor(colour))
        fm = p.fontMetrics()
        for token in text.split():
            name = SIGNS.get(token[:1])
            if name:
                p.drawPixmap(x, mid - size // 2, self._glyph(name, colour, size, ratio))
                x += size + 1
                token = token[1:]
            if token:
                p.drawText(x, o.rect.y(), fm.horizontalAdvance(token) + 2, o.rect.height(),
                           Qt.AlignVCenter | Qt.AlignLeft, token)
                x += fm.horizontalAdvance(token)
            x += 8
        p.restore()

    def helpEvent(self, event, view, opt, index):
        words = sign_words(index.data())
        if words and event is not None:
            QToolTip.showText(event.globalPos(), words, view)
            return True
        return super().helpEvent(event, view, opt, index)


CHECK_SLACK = 36                 # px: tick box (16) + its gap + the item padding (2 × 6) of the style sheet


SPARE = 150               # px (× text zoom) a table's column grows at most in a table with room to spare (FSC-0116)


class TableHead(QHeaderView):
    """FSC-0116: a table's heading that goes on to the right edge when the columns end before it."""

    def __init__(self, parent):
        super().__init__(Qt.Horizontal, parent)
        self.setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)     # as a tree's own heading
        self.setSectionsMovable(True)

    def paintEvent(self, e):
        super().paintEvent(e)
        x = self.length() - self.offset()
        if self.count() and x < self.viewport().width():
            opt = QStyleOptionHeader()
            self.initStyleOption(opt)
            opt.rect = QRect(x, 0, self.viewport().width() - x + 1, self.viewport().height())
            p = QPainter(self.viewport())
            self.style().drawControl(QStyle.CE_HeaderSection, opt, p, self)
            p.end()


class Table(QTreeWidget):
    """A table of the UI model (uimodel.Treeview): columns, rows (with groups), colours by tag, selection. A click
    on a row or a heading goes to the model (sorting, selecting, the server tab's tick boxes)."""

    def __init__(self, key, post):
        super().__init__()
        self._key, self._post = key, post
        self._shape = None
        self._fit = False
        self.set_low(False)
        self.setHeader(TableHead(self))
        self.header().setStretchLastSection(False)
        self.header().setMinimumSectionSize(48)
        self.setAlternatingRowColors(False)
        self.setUniformRowHeights(True)
        self.header().setSectionsClickable(True)
        self.header().sectionClicked.connect(self._sort)
        self.itemClicked.connect(self._clicked)
        self.itemSelectionChanged.connect(self._selection_changed)
        self.itemActivated.connect(self._activated)      # 1.23: double-click / Enter = the row's main action
        self._open_on = False
        self._multi = False
        self._cols = []
        self._titles = []
        self._stretch = 0
        self._natural = []                # 1.17: each column's width for its contents (show_state)
        self._stretch_now = None          # the name column after hiding
        self._dragged = {}                # FSC-0116: column -> width the user dragged it to (until the next filling)
        self._fitting = False
        self.header().sectionResized.connect(self._section_resized)
        self.hidden = set()               # 1.3.6: column ids the user hid (right-click on the heading)
        self._hidden_map = {}             # setting hidden_columns: {column ids joined by "|": [hidden ids]}
        self._hide_default = ()           # 1.12.2: columns hidden until the user shows them (the model's _dbdms_hide)
        self.header().setContextMenuPolicy(Qt.CustomContextMenu)
        self.header().customContextMenuRequested.connect(self._column_menu)
        self.header().setToolTip(_("Klick: sortieren · Rechtsklick: Spalten ein-/ausblenden"))
        self._menu_on = False             # 1.8.10: the model has actions for a right click on a row
        self._model_sel = set()
        self._empty = ""                  # 1.24.3: words in the empty table (filters hide every row)
        self._signs = None                # 1.25: the delegate of the model's _dbdms_signs columns

    LOW_H, LOW_MIN_H, MIN_H = 560, 132, 200      # px: FSC-0116 in a window this low a table keeps fewer rows (the page
                                                # below it stays in view)

    def set_low(self, low: bool):
        h = self.LOW_MIN_H if low else self.MIN_H
        if not self._fit and self.minimumHeight() != h:
            self.setMinimumHeight(h)

    def sizeHint(self):
        hint = super().sizeHint()               # Qt's own 192 px would keep the page as high as before
        return hint if self._fit else QSize(hint.width(), min(hint.height(), self.minimumHeight()))

    def col_key(self) -> str:
        """The table's name in the setting: its columns – unlike the model path it stays the same when a later
        version adds widgets elsewhere on the page."""
        return "|".join(self._cols)

    def set_hidden_map(self, hidden: dict):
        """The setting hidden_columns; this table takes the entry of its columns (now or once it has them)."""
        self._hidden_map = dict(hidden or {})
        self.set_hidden(self._hidden_map.get(self.col_key(), self._hide_default))

    def set_hidden(self, cols):
        self.hidden = set(cols or ())
        self._apply_hidden()

    def _apply_hidden(self):
        if not self._cols:
            return
        hide = [c in self.hidden for c in self._cols]
        if all(hide):                     # never an empty table (an old setting, other columns now)
            hide = [False] * len(hide)
        self._fitting = True                          # a column shown again is not one the user dragged
        for i, h in enumerate(hide):
            self.setColumnHidden(i, h)
        self._fitting = False
        self._stretch_now = self._stretch if not hide[self._stretch] else next(i for i, h in enumerate(hide) if not h)
        self._fit_columns()

    def _fit_columns(self):
        """1.17: no column is ever narrower than its contents – when they need more than the table has (statistics →
        System: 15 columns) it scrolls sideways. FSC-0116: room to spare is shared by all of them, the name twice, each
        at most ``SPARE`` px wider – before, the name took it all and in a full-screen window the first number stood a
        metre away from it; what is left stays free at the right. Not while the columns are measured: laying out the
        rows may bring the scroll bar, whose resize came here and gave the name the width of the moment ("Midwi…")."""
        if self._fitting:
            return
        shown = [i for i in range(min(self.columnCount(), len(self._natural))) if not self.isColumnHidden(i)]
        if self._stretch_now not in shown:
            return
        free = [i for i in shown if i not in self._dragged]
        spare = self.viewport().width() - sum(self._dragged.get(i, self._natural[i]) for i in shown)
        parts = len(free) + (self._stretch_now in free)
        each = min(max(0, spare) // max(1, parts), round(SPARE * qt_theme.current_zoom()))
        self._fitting = True
        try:
            for i in free:
                w = self._natural[i] + each * (2 if i == self._stretch_now else 1)
                if self.columnWidth(i) != w:
                    self.setColumnWidth(i, w)
        finally:
            self._fitting = False

    def _section_resized(self, i, _old, new):
        if not self._fitting and new and not self.isColumnHidden(i):
            self._dragged[i] = new

    def _measure_name(self):
        """FSC-0116: the name column again after its texts changed in place – a longer name was cut to the width of
        the one before ("Midwi…")."""
        s = self._stretch
        if s < len(self._natural):
            self._natural[s] = max(self._natural[s], self.sizeHintForColumn(s))
            self._fit_columns()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit_columns()

    def showEvent(self, e):
        super().showEvent(e)
        self._measure_name()

    def _size_columns(self):
        """Each column as wide as its contents and heading (at least the model's width – room for "…"); the name
        column takes the rest (not always the first: "Wann" stays readable). 1.55.7 (audit V-3: at 150 % the server
        regions were cut although the hosts column had room): the tick boxes counted in, measured in the font the
        table shows (polished first) and again when that font changes (text zoom while the window runs)."""
        self.ensurePolished()
        fm = self.header().fontMetrics()
        widths, stretch = self.__dict__.get("_widths", []), self._stretch
        # Qt leaves the style sheet's tick box and item padding out of a column's size hint (seen at 150 %: the
        # server regions came out ~30 px short and ended in "…")
        ticks = any(it.data(0, Qt.CheckStateRole) is not None for it in self._items())
        self._dragged = {}
        self._fitting = True
        try:
            for i, c in enumerate(self._titles):
                self.resizeColumnToContents(i)
                least = widths[i] if i < len(widths) and i != stretch else 0
                fit = self.columnWidth(i) + (CHECK_SLACK if i == 0 and ticks else 0)
                self.setColumnWidth(i, max(fit, fm.horizontalAdvance(c) + 24, least))
            self._natural = [self.columnWidth(i) for i in range(self.columnCount())]
        finally:
            self._fitting = False
        self._apply_hidden()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange and self._cols and self.topLevelItemCount():
            self._size_columns()

    def _column_menu(self, pos):
        """Right-click on the heading: tick the columns to show (one stays), or show all again. popup, not exec."""
        if not self._cols:
            return
        from PySide6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        shown = [c for c in self._cols if c not in self.hidden]
        for cid, title in zip(self._cols, self._titles):
            act = menu.addAction(title or cid)
            act.setCheckable(True)
            act.setChecked(cid not in self.hidden)
            act.setEnabled(not (cid not in self.hidden and len(shown) == 1))
            act.toggled.connect(lambda on, c=cid: self._toggle_column(c, on))
        menu.addSeparator()
        menu.addAction(_("Alle Spalten zeigen")).triggered.connect(lambda: self._show_all_columns())
        menu.popup(self.header().mapToGlobal(pos))

    def _toggle_column(self, cid, on):
        (self.hidden.discard if on else self.hidden.add)(cid)
        self._remember_hidden()

    def _show_all_columns(self):
        self.hidden.clear()
        self._remember_hidden()

    def _remember_hidden(self):
        self._apply_hidden()
        self._hidden_map[self.col_key()] = sorted(self.hidden)
        self._post("table_cols", (self.col_key(), sorted(self.hidden)))

    def _sort(self, index):
        if 0 <= index < len(self._cols):
            self._post("act", (self._key, ("sort", self._cols[index])))

    def paintEvent(self, e):
        """1.24.3 (phase 2): an empty table says why (the model's ``_dbdms_empty``) – not a blank box."""
        super().paintEvent(e)
        if self._empty and not self.topLevelItemCount():
            from PySide6.QtGui import QPainter
            p = QPainter(self.viewport())
            p.setPen(QColor(qt_theme.colours(qt_theme.current_dark())["dim"]))
            r = self.viewport().rect().adjusted(16, 16, -16, -16)
            p.drawText(r, int(Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap), self._empty)
            p.end()

    def show_state(self, st):
        empty = st.get("empty", "")
        if empty != self._empty:
            self._empty = empty
            self.viewport().update()
        cols = st.get("columns", [])
        rows = st.get("rows", [])
        shape = (tuple(tuple(c) for c in cols), tuple((r[0], r[1], r[2], tuple(r[3]), tuple(r[4])) for r in rows),
                 tuple(sorted(st.get("colours", {}).items())))
        if shape != self._shape and self._shape is not None and shape[0] == self._shape[0] and shape[2] == \
                self._shape[2] and [r[:2] for r in shape[1]] == [r[:2] for r in self._shape[1]]:
            self._shape = shape                       # same rows, other values (pings, counts): update in place
            self._update_cells(cols, rows, st.get("colours", {}))
        elif shape != self._shape:
            self._shape = shape
            self._cols = [c[0] for c in cols]
            self._titles = [c[1] for c in cols]
            self._hide_default = tuple(st.get("hide", ()))
            for i, cid in enumerate(self._cols):                  # 1.25: drawn status signs
                if cid in st.get("signs", ()):
                    if self._signs is None:
                        self._signs = SignsDelegate(self)
                    self.setItemDelegateForColumn(i, self._signs)
                elif self.itemDelegateForColumn(i) is self._signs and self._signs is not None:
                    self.setItemDelegateForColumn(i, None)
            self.hidden = set(self._hidden_map.get(self.col_key(), self._hide_default))
            tree = bool(cols) and cols[0][0] == "#0"
            self.setRootIsDecorated(tree and any(r[1] > 0 for r in rows))
            self.setHeaderLabels([c[1] for c in cols])
            for i, c in enumerate(cols):                  # numbers right-aligned: their heading too
                self.headerItem().setTextAlignment(i, (Qt.AlignRight if c[2] == "e" else Qt.AlignLeft) | Qt.AlignVCenter)
            self.clear()
            parents = {}
            colours = st.get("colours", {})
            for iid, depth, text, values, tags, opened in rows:
                cells = ([text] if tree else []) + list(values)
                item = QTreeWidgetItem(cells[:len(cols)] + [""] * max(0, len(cols) - len(cells)))
                item.setData(0, Qt.UserRole, iid)
                for i, (_cid, _t, anchor) in enumerate(cols):
                    if anchor == "e":
                        item.setTextAlignment(i, Qt.AlignRight | Qt.AlignVCenter)
                fg = next((colours[t] for t in tags if t in colours), None)
                if fg:
                    for i in range(len(cols)):
                        item.setForeground(i, QColor(fg))
                _check(item, tags)
                parent = parents.get(depth - 1)
                if parent is not None:
                    parent.addChild(item)
                else:
                    self.addTopLevelItem(item)
                parents[depth] = item
                item.setExpanded(True)
            self._widths = st.get("widths") or []
            self._stretch = st.get("stretch", 0) if 0 <= st.get("stretch", 0) < len(cols) else 0
            self._size_columns()
            self._fit_height()
        self._select(st)
        see = st.get("see")
        if see and see != getattr(self, "_seen", None):            # 1.17.1: a jump from the overview
            self._seen = see
            item = next((i for i in self._items() if i.data(0, Qt.UserRole) == see[0]), None)
            if item is not None:
                self.scrollToItem(item, QAbstractItemView.ScrollHint.PositionAtCenter)

    def fit_rows(self):
        """As tall as its rows (a table packed without expand – the server regions): no empty box below the last
        row, the page scrolls instead."""
        self._fit = True
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def _fit_height(self):
        if not self._fit:
            return
        n = sum(1 for _i in self._items())
        row = self.sizeHintForRow(0) if n else 0
        h = self.header().sizeHint().height() + n * max(row, 1) + 2 * self.frameWidth() + 10
        if h == self.height() == self.minimumHeight():
            return
        self.setFixedHeight(h)
        # 1.8.8: the card around it kept the height of the empty table (rows came while the tab was hidden) and
        # cut the last row off – tell every layout up to the scroll area
        w = self.parentWidget()
        while w is not None and not isinstance(w, QAbstractScrollArea):
            if w.layout() is not None:
                w.layout().invalidate()
            w.updateGeometry()
            w = w.parentWidget()

    def _items(self):
        it = self.invisibleRootItem()
        stack = [it.child(i) for i in range(it.childCount() - 1, -1, -1)]
        while stack:
            item = stack.pop()
            yield item
            stack += [item.child(i) for i in range(item.childCount() - 1, -1, -1)]

    def _update_cells(self, cols, rows, colours):
        """Texts and colours of the rows already there (same rows in the same order) – no rebuild, no resizing,
        the scroll position stays."""
        tree = bool(cols) and cols[0][0] == "#0"
        renamed = False
        for item, (_iid, _depth, text, values, tags, _o) in zip(self._items(), rows):
            cells = ([text] if tree else []) + list(values)
            fg = next((colours[t] for t in tags if t in colours), None)
            for i in range(len(cols)):
                value = cells[i] if i < len(cells) else ""
                if item.text(i) != value:
                    item.setText(i, value)
                    renamed = renamed or i == self._stretch
                item.setData(i, Qt.ForegroundRole, QColor(fg) if fg else None)
            _check(item, tags)
        if renamed:
            self._measure_name()

    def contextMenuEvent(self, e):
        """1.8.12 (user: "rechtsklick auf eine zeile – kommt nichts"): the scroll area hands the right click on its
        viewport to this method (QAbstractScrollArea.viewportEvent), not to the viewport's own
        customContextMenuRequested – that signal never fired, the row menus of 1.8.10 never opened. The position
        is in viewport coordinates (the event is passed on unchanged); the menu key takes the current row."""
        if e.reason() == QContextMenuEvent.Keyboard:
            item = self.currentItem() or (self.selectedItems() or [None])[0]
            if item is None:
                return super().contextMenuEvent(e)
            pos = self.visualItemRect(item).center()
        else:
            pos = e.pos()
        if self._menu_on and self.itemAt(pos) is not None:
            self._row_menu(pos)
            e.accept()
        else:
            super().contextMenuEvent(e)

    def _row_menu(self, pos):
        """1.8.10: right click on a row – the row is marked first (unless it is part of the marking), then the App
        is asked for the menu at the mouse."""
        item = self.itemAt(pos)
        if not self._menu_on or item is None or self.selectionMode() == QTreeWidget.NoSelection:
            return
        iid = item.data(0, Qt.UserRole)
        # 1.8.11: compared with the App's marking, not Qt's – Qt marks the row on the right press already, so
        # "is it selected?" said yes, the App never heard of it: the menu acted on the old row and the marking
        # jumped back on the next refresh
        if iid not in self._model_sel:
            if self._multi:
                if [i.data(0, Qt.UserRole) for i in self.selectedItems()] != [iid]:
                    self.blockSignals(True)
                    self.clearSelection()
                    item.setSelected(True)
                    self.blockSignals(False)
                    self._post("act", (self._key, ("select", [iid])))
                # else: Qt's right press marked it and itemSelectionChanged told the App already
            else:
                self.setCurrentItem(item)
                self._post("act", (self._key, ("click", iid)))
        gp = self.viewport().mapToGlobal(pos)
        self._post("act", (self._key, ("menu", (gp.x(), gp.y()))))

    def _activated(self, item, _col):
        if self._open_on and item is not None:
            self._post("act", (self._key, ("open", item.data(0, Qt.UserRole))))

    def _clicked(self, item, _col):
        if not self._multi:                       # multi-select: the selection itself is posted (Ctrl/Shift-clicks)
            self._post("act", (self._key, ("click", item.data(0, Qt.UserRole))))

    def _selection_changed(self):
        if self._multi:                           # 1.5.4: all selected rows at once (blocked while the model syncs)
            self._post("act", (self._key, ("select", [i.data(0, Qt.UserRole) for i in self.selectedItems()])))

    def _select(self, st):
        self._menu_on = bool(st.get("menu"))
        self._open_on = bool(st.get("open"))
        sel = set(st.get("selection", []))
        self._model_sel = sel                     # 1.8.11: what the App has marked (right click compares)
        self._multi = bool(st.get("multi"))
        mode = (QTreeWidget.ExtendedSelection if self._multi else QTreeWidget.SingleSelection) if st.get("selectable") \
            else QTreeWidget.NoSelection
        if self.selectionMode() != mode:
            self.setSelectionMode(mode)
        if sel == getattr(self, "_sel", None) and sel == {i.data(0, Qt.UserRole) for i in self.selectedItems()}:
            return                                # nothing changed: no walk over all rows 4×/s
        self._sel = sel
        it = self.invisibleRootItem()
        stack = [it.child(i) for i in range(it.childCount())]
        self.blockSignals(True)
        while stack:
            item = stack.pop()
            on = item.data(0, Qt.UserRole) in sel
            if item.isSelected() != on:
                item.setSelected(on)
            stack += [item.child(i) for i in range(item.childCount())]
        self.blockSignals(False)


class LogView(QPlainTextEdit):
    """The log (App._log_entries, filtered by the categories ticked) – coloured by category, follows new lines.
    New entries are appended (the entries are the App's own tuples, so the last one shown is found by identity);
    only another colour scheme or ``rev`` (filter changed, log cleared) rebuilds the whole text."""

    MAX_LINES = 400

    def __init__(self):
        super().__init__()
        self.setReadOnly(True)
        # 1.24.3 (phase 2): no line – say why, not a blank field (1.24.5: "Leeren" empties it too, not only filters)
        self.setPlaceholderText(_("Keine Zeilen – das Log ist leer, oder Suche und Kategorien blenden alles aus."))
        self.setMinimumHeight(360)
        self.setMaximumBlockCount(self.MAX_LINES)        # old lines drop off by themselves
        self._last = None                                # last entry shown
        self._look = None

    def _row(self, entry, col):
        ts, cat, text = entry
        msg = col["Fehler"] if cat == "Fehler" else col["text"]
        row = (f'<span style="color:{col["ts"]}">{html.escape(ts)}</span>&nbsp;&nbsp;'
               f'<span style="color:{col.get(cat, col["text"])}">{html.escape(_(cat))}</span>&nbsp;&nbsp;'
               f'<span style="color:{msg}">{html.escape(text)}</span>')
        if cat == "Fehler":            # 1.57.104 (draft "Log A"): an error line stands out, not only its colour
            row = f'<span style="background-color:{col["error_bg"]}">{row}</span>'
        return row

    def show_state(self, st):
        from .theme import LOG_COLORS
        lines = list(st.get("lines", ()))
        look = (st.get("dark"), st.get("rev"))           # colours / filter or cleared log
        last = lines[-1] if lines else None
        if last is self._last and look == self._look:
            return
        col = LOG_COLORS[bool(look[0])]
        bar = self.verticalScrollBar()
        at_end = bar.value() >= bar.maximum() - 4
        start = None
        if look == self._look and self._last is not None:
            start = next((i + 1 for i in range(len(lines) - 1, -1, -1) if lines[i] is self._last), None)
        if start is None:                                # filter/colours changed, log cleared: everything again
            # one paragraph (block) per line, like appendHtml: the block limit then drops single old lines
            self.document().setHtml("".join(f'<p style="margin:0">{self._row(e, col)}</p>'
                                            for e in lines[-self.MAX_LINES:]))
        else:
            for e in lines[start:]:
                self.appendHtml(self._row(e, col))
        self._last, self._look = last, look
        if at_end:
            bar.setValue(bar.maximum())


class HotkeyButton(QPushButton):
    """A hotkey in the settings: click, then press the new combination (Esc cancels, Del switches it off).
    The key presses go to the App, which checks them (hotkeys.combo_from_keys)."""

    def __init__(self, key, post):
        super().__init__()
        self._key, self._post = key, post
        self._recording = False
        self.setMinimumWidth(170)
        self.clicked.connect(self._start)

    def _start(self):
        self._recording = True
        self.setFocus()
        self._post("hk_record", self._key)

    def show_text(self, text):
        _set(self, text)

    def event(self, e):
        # FSC-0012: while it records, a combination that is a shortcut of the window (Alt+Left) belongs to it
        if e.type() == QEvent.ShortcutOverride and self._recording:
            e.accept()
            return True
        return super().event(e)

    def keyPressEvent(self, e):
        if not self._recording:
            return super().keyPressEvent(e)
        k = e.key()
        if k in (Qt.Key_Control, Qt.Key_Alt, Qt.Key_Shift, Qt.Key_Meta, Qt.Key_AltGr):
            return                                            # still holding modifiers
        mods = [name for name, flag in (("ctrl", Qt.ControlModifier), ("alt", Qt.AltModifier),
                                        ("shift", Qt.ShiftModifier)) if e.modifiers() & flag]
        if Qt.Key_A <= k <= Qt.Key_Z:
            sym = chr(k).lower()
        elif Qt.Key_0 <= k <= Qt.Key_9 and not (e.modifiers() & Qt.KeypadModifier):
            sym = chr(k)
        elif Qt.Key_F1 <= k <= Qt.Key_F24:
            sym = f"F{k - Qt.Key_F1 + 1}"
        else:
            sym = {Qt.Key_Escape: "Escape", Qt.Key_Delete: "Delete", Qt.Key_Backspace: "BackSpace"}.get(k, "")
        vk = (e.nativeVirtualKey() or None) if sys.platform == "win32" else None
        self._post("hk_key", (self._key, mods, sym, vk))

    def contextMenuEvent(self, e):
        """1.2.19: right click – this one hotkey back to its default, or off."""
        from PySide6.QtWidgets import QMenu
        menu = QMenu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        for action, label in (("default", _("Standard wiederherstellen")), ("off", _("Ausschalten"))):
            menu.addAction(label).triggered.connect(lambda _c=False, a=action: self._post("hk_menu", (self._key, a)))
        self._menu = menu
        menu.popup(e.globalPos())

    def focusOutEvent(self, e):
        if self._recording:
            self._recording = False
            self._post("hk_cancel", self._key)
        super().focusOutEvent(e)

    def show_recording(self, on: bool):
        """The App's view: once it has recorded (or cancelled), stop sending keys."""
        if on:
            self._seen = True
        elif getattr(self, "_seen", False):
            self._seen = self._recording = False


class Chart(QWidget):
    """The statistics charts (trendchart.TrendChart's data) drawn with Qt: columns, or a line for temperatures;
    hovering a column/point shows its tooltip text."""

    PANEL_H = 190
    GAP = 10                              # px below a panel
    BESIDE_W, BESIDE_GAP = 600, 32        # px (× zoom): FSC-0116 two panels side by side from this width of each on
    TALL = 1.7                            # … and as high as the page leaves them, up to this many times PANEL_H
    TITLE_TOP, VALUE_H = 4, 22            # px above a panel's title; between its line and the plot (the newest value)

    def __init__(self):
        super().__init__()
        self._st = None
        self._hits = []
        self.setMouseTracking(True)
        self.setMinimumHeight(self.PANEL_H)

    def panel_h(self) -> int:
        """FSC-0116: a panel's height with the lines of its text (title, newest value, days) at the text's size."""
        return self.PANEL_H + 3 * max(0, self.fontMetrics().height() - 18)

    def across(self) -> int:
        """Panels side by side at this width."""
        z = qt_theme.current_zoom()
        gap = round(self.BESIDE_GAP * z)
        return max(1, min(len(self._st.get("panels", ())) if self._st else 1,
                          (self.width() + gap) // (round(self.BESIDE_W * z) + gap)))

    def _fit_text(self):
        panels = len(self._st.get("panels", ())) if self._st else 0
        rows = -(-panels // self.across())
        self.setMinimumHeight(rows * (self.panel_h() + self.GAP) if self._st else self.panel_h())

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit_text()                  # another height only where the panels move beside or below each other

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self._fit_text()

    def show_state(self, st):
        key = (id(st.get("data")), st.get("dark"), tuple(st.get("panels", ())))
        if self._st is None or key != self._key:
            self._key = key
            self._st = st
            self._fit_text()
            self.update()

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QPen
        from .trendchart import BOTTOM, COLORS, LEFT, RIGHT, TOP, columns, segments
        st = self._st
        self._hits = []
        if not st or not st.get("data"):
            return
        col = COLORS[bool(st.get("dark", True))]
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        across, gap = self.across(), round(self.BESIDE_GAP * qt_theme.current_zoom())
        rows = max(1, -(-len(st.get("panels", ())) // across))
        width = max(200, (self.width() - gap * (across - 1)) // across)
        panel_h = max(self.panel_h(), min(round(self.panel_h() * self.TALL), self.height() // rows - self.GAP))
        text_h = p.fontMetrics().height()
        for n, role in enumerate(st.get("panels", ())):
            d = st["data"].get(role)
            if not d:
                continue
            left, top = n % across * (width + gap), n // across * (panel_h + self.GAP)
            p.resetTransform()
            p.translate(left, 0)
            # titled like the cards (qt_common.TitleRow): 1.17, FSC-0081 – plain, a fine line over the whole width
            look, f = qt_theme.colours(bool(st.get("dark", True))), p.font()
            big = type(f)(f)
            big.setPixelSize(qt_theme.type_px("title"))
            p.setFont(big)
            high = p.fontMetrics().height()
            p.setPen(QColor(look["head"]))
            p.drawText(0, top + self.TITLE_TOP, width, high, Qt.AlignLeft | Qt.AlignVCenter,
                       p.fontMetrics().elidedText(d["title"], Qt.ElideRight, width))
            rule = top + self.TITLE_TOP + high + TitleRow.LINE_GAP
            p.fillRect(0, rule, width, 1, QColor(look["line"]))
            p.setFont(f)
            y0 = max(top + TOP, rule + 1 + max(self.VALUE_H, text_h + 6))
            y1 = top + panel_h - max(BOTTOM, text_h + 8)
            bars = d["bars"]
            if not any(v is not None for v, _l, _t in bars):
                p.setPen(QColor(col["dim"]))
                p.drawText(LEFT, round((y0 + y1) / 2), d["empty"])
                continue
            lo = d.get("min", 0)
            scale = (y1 - y0) / max(1e-9, d["max"] - lo)
            for value, label in d["ticks"]:
                y = y1 - (value - lo) * scale
                p.setPen(QPen(QColor(col["grid"]), 1))
                p.drawLine(LEFT, round(y), width - RIGHT, round(y))
                p.setPen(QColor(col["dim"]))
                p.drawText(0, round(y - text_h / 2), LEFT - 6, text_h, Qt.AlignRight | Qt.AlignVCenter, label)
            xs = columns(len(bars), width)
            label_w = max(46, max(p.fontMetrics().horizontalAdvance(lbl) for _v, lbl, _t in bars) + 10)
            every = max(1, -(-len(xs) * label_w // max(1, width - LEFT - RIGHT)))
            newest = max((i for i, (v, _l, _t) in enumerate(bars) if v is not None), default=None)
            slot = (xs[1][0] - xs[0][0]) if len(xs) > 1 else 40
            line = []
            for i, ((value, label, tip), (x0, x1)) in enumerate(zip(bars, xs)):
                mid = (x0 + x1) / 2
                if (len(xs) - 1 - i) % every == 0:
                    p.setPen(QColor(col["dim"]))
                    p.drawText(round(mid) - label_w, round(y1) + 4, 2 * label_w, text_h, Qt.AlignHCenter | Qt.AlignTop, label)
                if value is None:
                    line.append(None)
                    continue
                if d.get("kind") == "line":
                    y = y1 - (value - lo) * scale
                    line.append((mid, y))
                else:
                    y = y1 - max(2.0, value * scale)
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(col[role]))
                    p.drawRoundedRect(round(x0), round(y), round(x1 - x0), round(y1 - y) + 4, 4, 4)
                    p.fillRect(round(x0), round(y1) - 2, round(x1 - x0), 2, QColor(col[role]))
                if i == newest:
                    p.setPen(QColor(col["text"]))
                    ly = (y1 - (value - lo) * scale) - 6
                    p.drawText(round(mid) - 60, round(ly) - text_h, 120, text_h, Qt.AlignHCenter | Qt.AlignBottom, d["last"])
                self._hits.append((left + mid - slot / 2, y0 - 10, left + mid + slot / 2, y1, tip))
            if d.get("kind") == "line":
                p.setPen(QPen(QColor(col[role]), 2))
                for a, b in segments(line):
                    p.drawLine(round(a[0]), round(a[1]), round(b[0]), round(b[1]))
                p.setBrush(QColor(col[role]))
                for pt in line:
                    if pt is not None:
                        p.drawEllipse(round(pt[0]) - 4, round(pt[1]) - 4, 8, 8)
        p.end()

    def mouseMoveEvent(self, e):
        from PySide6.QtWidgets import QToolTip
        x, y = e.position().x(), e.position().y()
        hit = next((h for h in self._hits if h[0] <= x <= h[2] and h[1] <= y <= h[3]), None)
        if hit:
            QToolTip.showText(e.globalPosition().toPoint(), hit[4], self)
        else:
            QToolTip.hideText()


# Heatmap (average kills 0–4): the sequential blue ramp of the dataviz palette (validated, same blue as "Killer" in
# the trend chart). Light surface: more = darker; dark surface: more = lighter (near zero recedes to the surface).
HEAT_RAMP = ("#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#184f95", "#104281")




def heat_colour(value: float, dark: bool, top: float = 4.0) -> QColor:
    """Colour of a heatmap cell: ``value`` 0..top along the ramp."""
    ramp = HEAT_RAMP[::-1] if dark else HEAT_RAMP
    f = min(1.0, max(0.0, value / top)) * (len(ramp) - 1)
    i = min(len(ramp) - 2, int(f))
    a, b, t = QColor(ramp[i]), QColor(ramp[i + 1]), f - i
    return QColor(round(a.red() + (b.red() - a.red()) * t), round(a.green() + (b.green() - a.green()) * t),
                  round(a.blue() + (b.blue() - a.blue()) * t))


def ink_on(colour: QColor) -> QColor:
    """Text colour on a filled cell: dark ink on light cells, light ink on dark ones."""
    lum = 0.2126 * colour.redF() + 0.7152 * colour.greenF() + 0.0722 * colour.blueF()
    return QColor("#111214") if lum > 0.45 else QColor("#f0efec")


def text_px(w: QWidget, base: int, room: int = 8) -> int:
    """FSC-0116: ``base`` px for a drawn line of text, more when the widget's font needs it – at 150 % the fixed heights
    cut the "g" of "Montag" and the charts' numbers."""
    return max(base, w.fontMetrics().height() + room)


class MapBars(QWidget):
    """Most played maps: one row each – name, a bar for the rounds, the count and the results (stats page)."""
    ROW = 26

    def row(self) -> int:
        return text_px(self, self.ROW)

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self.setMinimumHeight(max(1, len(self._rows)) * self.row())

    def __init__(self, on_click=None, kind="map"):
        super().__init__()
        self._rows, self._max, self._dark = [], 1, True
        self._kind, self._active = kind, None         # 1.57.99: "killer" rows too; the row the filter set is marked
        self._on_click = on_click                     # 1.2.16: a click on a row filters the statistics by that map
        if on_click:
            self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(self.ROW)

    def mousePressEvent(self, e):
        i = int(e.position().y() // self.row())
        if self._on_click and 0 <= i < len(self._rows):
            self._on_click((self._kind, self._rows[i][0]))

    def set_rows(self, rows, top, dark, active=None):
        self._rows, self._max, self._dark, self._active = list(rows), max(1, top), dark, active
        self.setMinimumHeight(max(1, len(self._rows)) * self.row())
        self.update()

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter
        c = qt_theme.colours(self._dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        w, row, fm = self.width(), self.row(), p.fontMetrics()
        titles = [shown(name) if self._kind == "map" else name for name, _n, _i in self._rows]
        # FSC-0116: as wide as the names and results need, within the shares of before – large text cut them sooner
        name_w = max(min(190, max(110, w // 4)), min(w * 2 // 5, max(map(fm.horizontalAdvance, titles), default=0) + 2))
        info_w = max(min(230, max(120, w // 3)),
                     min(w // 3, max((fm.horizontalAdvance(i) for _n, _c, i in self._rows), default=0) + 2))
        if not any(i for _n, _c, i in self._rows):
            info_w = 0                                      # nothing stands there: the bars take the room
        count_w = max((fm.horizontalAdvance(str(n)) for _name, n, _i in self._rows), default=0) + 14
        bar_x, bar_w = name_w + 8, max(40, w - name_w - info_w - count_w - 16)
        for i, (name, n, info) in enumerate(self._rows):
            y = i * row
            mid = y + row / 2
            on = self._active is not None and name == self._active
            p.setPen(QColor(c["fg"]))
            p.drawText(0, y, name_w, row, Qt.AlignLeft | Qt.AlignVCenter, fm.elidedText(titles[i], Qt.ElideRight, name_w))
            length = max(3.0, bar_w * n / self._max)
            p.setPen(Qt.NoPen)
            # map bars: a plain count, neutral – 1.25: >= 3:1 (was 2.4/2.8:1); the one the filter set in the accent
            p.setBrush(QColor(c["accent"] if on else c["handle"]))
            p.drawRoundedRect(bar_x, round(mid - 5), round(length), 10, 4, 4)
            p.setPen(QColor(c["fg"]))
            p.drawText(round(bar_x + length + 6), y, count_w, row, Qt.AlignLeft | Qt.AlignVCenter, str(n))
            p.setPen(QColor(c["dim"]))
            p.drawText(w - info_w, y, info_w, row, Qt.AlignRight | Qt.AlignVCenter,
                       fm.elidedText(info, Qt.ElideRight, info_w))
        p.end()


class CountBars(QWidget):
    """Columns of a count over time (1.57.77, the dashboard's "Verlauf"): rows = [(n, label, tip)] oldest first;
    the first, the last and as many labels between as fit; hover shows the column's tip."""
    H = 120

    def __init__(self):
        super().__init__()
        self._rows, self._dark, self._hits = [], True, []
        self.setMouseTracking(True)
        self._fit_text()

    def _line(self) -> int:
        """FSC-0116: the height of a line of text – at 150 % the axis' numbers and the days were cut (fixed 14 px)."""
        return self.fontMetrics().height()

    def _fit_text(self):
        self.setMinimumHeight(self.H + 2 * max(0, self._line() - 14))

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self._fit_text()

    def plot(self) -> tuple:
        """(top, height) of the columns' area: half a line above for the axis' number, one line below for the days."""
        top = self._line() // 2
        return top, max(1, self.height() - top - self._line() - 6)

    def set_rows(self, rows, dark):
        self._rows, self._dark = list(rows), dark
        self.update()

    def paintEvent(self, _e):
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QPainter
        self._hits = []
        rows = self._rows
        if not rows:
            return
        c = qt_theme.colours(self._dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        fm = p.fontMetrics()
        top = max(1, max(n for n, _l, _t in rows))
        axis_w = fm.horizontalAdvance(str(top)) + 8
        line = self._line()
        plot_y, plot_h = self.plot()
        step = (self.width() - axis_w) / len(rows)
        bar_w = max(2.0, min(28.0, step * 0.7))
        p.setPen(QColor(c["dim"]))
        for y, text in ((plot_y, str(top)), (plot_y + plot_h, "0")):
            p.drawText(QRectF(0, y - line / 2, axis_w - 6, line), Qt.AlignRight | Qt.AlignVCenter, text)
        p.setPen(QColor(c["hover"]))
        p.drawLine(axis_w, plot_y, self.width(), plot_y)
        p.drawLine(axis_w, plot_y + plot_h, self.width(), plot_y + plot_h)
        label_w = max(fm.horizontalAdvance(lbl) for _n, lbl, _t in rows) + 12
        every = max(1, int(-(-label_w // max(1.0, step))))
        last = len(rows) - 1
        for i, (n, label, tip) in enumerate(rows):
            x = axis_w + i * step + (step - bar_w) / 2
            h = plot_h * n / top
            if n:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor(c["accent"]))
                p.drawRoundedRect(QRectF(x, plot_y + plot_h - max(2.0, h), bar_w, max(2.0, h)), 2, 2)
            self._hits.append((QRectF(axis_w + i * step, 0, step, self.height()), tip))
            if (last - i) % every == 0:                # counted from the newest: its label always shows
                p.setPen(QColor(c["dim"]))
                mid = axis_w + i * step + step / 2
                left = min(max(float(axis_w), mid - label_w / 2), self.width() - label_w)
                p.drawText(QRectF(left, plot_y + plot_h + 4, label_w, line), Qt.AlignCenter, label)
        p.end()

    def mouseMoveEvent(self, e):
        from PySide6.QtWidgets import QToolTip
        hit = next((t for r, t in self._hits if r.contains(e.position())), None)
        if hit:
            QToolTip.showText(e.globalPosition().toPoint(), hit, self)
        else:
            QToolTip.hideText()


class Heatmap(QWidget):
    """Map × killer, average kills: rows = maps, columns = killers, cell colour = Ø kills (0–4) with the value
    written in it; empty cells = too few rounds. Hover: the cell's text with its number of rounds."""
    HEAD, ROW, LEGEND = 28, 26, 30
    CELL_MAX = 200                    # px (× text zoom): the columns fill the card; only a grid of a few stays compact

    def __init__(self, on_click=None):
        super().__init__()
        self._on_click = on_click
        if on_click:
            self.setCursor(Qt.PointingHandCursor)
        self._d, self._dark, self._hits = None, True, []
        self.setMouseTracking(True)

    def set_data(self, d, dark):
        self._d, self._dark = d, dark
        self._fit_text()
        self.update()

    def lines(self) -> tuple:
        """(heading, row, legend): their heights in the text's size."""
        return text_px(self, self.HEAD), text_px(self, self.ROW), text_px(self, self.LEGEND, 12)

    def _texts(self) -> tuple:
        """(row, column) -> its text: a dashboard.Grid (weekday × time of day …) brings its own, the dashboard's
        killer × map keeps map names in the UI language and short killer names."""
        from .dashboard import short_killer
        if hasattr(self._d, "legend"):
            return (lambda x: x), (lambda x: x)
        return shown, short_killer

    def _cells(self) -> int:
        """px for the columns with their headings whole."""
        fm, column = self.fontMetrics(), self._texts()[1]
        return len(self._d.columns) * max([36] + [fm.horizontalAdvance(column(k)) + 8 for k in self._d.columns])

    def wants(self) -> int:
        """FSC-0116: the width at which nothing in it is shortened."""
        if not self._d or not self._d.rows:
            return 0
        row, _column = self._texts()
        return max(110, max(self.fontMetrics().horizontalAdvance(row(m)) for m in self._d.rows) + 12) + self._cells()

    def _fit_text(self):
        rows = len(self._d.rows) if self._d else 0
        head, row, legend = self.lines()
        self.setMinimumHeight(head + rows * row + legend if rows else 0)

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.FontChange:
            self._fit_text()

    def paintEvent(self, _e):
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QLinearGradient, QPainter
        d = self._d
        self._hits = []
        if not d or not d.rows:
            return
        c = qt_theme.colours(self._dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        fm = p.fontMetrics()
        head, row_h, _legend = self.lines()
        cols = max(1, len(d.columns))
        from .dashboard import MATRIX_MIN
        # a dashboard.Grid brings its own scale, the dashboard's killer × map keeps 0–4 kills
        top, share, grid = float(getattr(d, "top", 4.0)), bool(getattr(d, "share", False)), hasattr(d, "legend")
        row_text, col_text = self._texts()
        names = max(fm.horizontalAdvance(row_text(m)) for m in d.rows) + 12
        name_w = max(min(190, max(110, self.width() // 4)), min(self.width() * 2 // 5, names))
        # too narrow for the headings: the names give up their spare room first; no column ever runs out of the card
        name_w = min(name_w, max(min(names, self.width() * 2 // 5), self.width() - self._cells()))
        cell_w = max(1, min(self.CELL_MAX * qt_theme.current_zoom(), (self.width() - name_w) / cols))
        p.setPen(QColor(c["dim"]))
        for j, k in enumerate(d.columns):
            x = name_w + j * cell_w
            p.drawText(QRectF(x, 0, cell_w, head), Qt.AlignHCenter | Qt.AlignVCenter,
                       fm.elidedText(col_text(k), Qt.ElideRight, round(cell_w) - 4))
        for i, m in enumerate(d.rows):
            y = head + i * row_h
            p.setPen(QColor(c["fg"]))
            p.drawText(QRectF(0, y, name_w - 8, row_h), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(row_text(m), Qt.ElideRight, name_w - 8))
            for j, k in enumerate(d.columns):
                rect = QRectF(name_w + j * cell_w + 1, y + 1, cell_w - 2, row_h - 2)     # 2 px surface gap
                cell = d.cells.get((m, k))
                if cell is None:
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(c["hover"]))
                    p.drawRoundedRect(rect.adjusted(cell_w / 2 - 2, row_h / 2 - 3, -(cell_w / 2 - 2),
                                                    -(row_h / 2 - 3)), 2, 2)
                    continue
                avg, n = cell
                fill = heat_colour(avg, self._dark, top)
                p.setPen(Qt.NoPen)
                p.setBrush(fill)
                p.drawRoundedRect(rect, 4, 4)
                p.setPen(ink_on(fill))
                count = bool(getattr(d, "count", False))
                value = str(n) if count else f"{avg:.0%}" if share else f"{avg:.1f}"
                p.drawText(rect, Qt.AlignCenter, value)
                tip = (_("{row} · {column}: {n} Runden", row=m, column=k, n=n) if count else
                       _("{row} · {column}: {value} ({n} Runden)", row=m, column=k, value=value, n=n) if grid else
                       _("{map} · {killer}: Ø {kills} Kills ({n} Runden)", map=shown(m), killer=k, kills=value, n=n))
                self._hits.append((rect, tip, m, k))
        # legend: the ramp from 0 to 4 kills
        ly, line = head + len(d.rows) * row_h + 10, fm.height()
        grad = QLinearGradient(name_w, 0, name_w + 160, 0)
        for t in range(5):
            grad.setColorAt(t / 4, heat_colour(t * top / 4, self._dark, top))
        p.setPen(Qt.NoPen)
        p.setBrush(grad)
        p.drawRoundedRect(QRectF(name_w, ly, 160, 8), 4, 4)
        p.setPen(QColor(c["dim"]))
        p.drawText(QRectF(name_w - 30, ly + 4 - line / 2, 24, line), Qt.AlignRight | Qt.AlignVCenter, "0")
        p.drawText(QRectF(name_w + 166, ly + 4 - line / 2, self.width() - name_w - 166, line), Qt.AlignLeft | Qt.AlignVCenter,
                   d.legend if grid else _("4 Kills · leer = weniger als {n} Runden", n=MATRIX_MIN))
        p.end()

    def mouseMoveEvent(self, e):
        from PySide6.QtWidgets import QToolTip
        pos = e.position()
        hit = next((t for r, t, _m, _k in self._hits if r.contains(pos)), None)
        if hit:
            QToolTip.showText(e.globalPosition().toPoint(), hit, self)
        else:
            QToolTip.hideText()

    def mousePressEvent(self, e):
        """1.2.16: a click on a cell filters the statistics by that map and killer."""
        pos = e.position()
        hit = next(((m, k) for r, _t, m, k in self._hits if r.contains(pos)), None)
        if hit and self._on_click:
            self._on_click(("cell",) + hit)


class HeatmapView(Heatmap):
    """A heatmap of the UI model (uimodel.Heatmap, a dashboard.Grid in ``data``) – no clicks, hidden without rows."""

    def __init__(self):
        super().__init__(None)
        self._shown = None

    def show_state(self, st):
        d, dark = st.get("data"), bool(st.get("dark", True))
        if self._shown is None or self._shown[0] is not d or self._shown[1] != dark:   # CR-018: identity, not id()
            self._shown = (d, dark)
            self.set_data(d, dark)
        self.setVisible(bool(st.get("visible", True)) and d is not None and bool(d.rows))


class CourseView(QWidget):
    """The course of one round (1.57.176, roundreport.Course): a lane per survivor with its events, below them a lane
    per score category, over the round's minutes. Every kind has a shape of its own (the editor's timeline signs), not
    only a colour. Hover names what is there; a click posts its second (the page jumps into the recording)."""
    LANE, SMALL, FOOT, GAP, R = 28, 18, 22, 8, 5
    SIGNS = (("hit", "warn"), ("down", "err"), ("hook", "err"), ("unhook", "ok"), ("gone", "dim"), ("chase", "info"))

    def __init__(self, key="", post=None):
        super().__init__()
        self._key, self._post = key, post
        self._shown, self._d, self._dark, self._hits, self._x = None, None, True, [], (0.0, 1.0)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)
        policy = self.sizePolicy()
        policy.setHeightForWidth(True)                         # FSC-0061: a narrow page takes more lines of the legend
        self.setSizePolicy(policy)

    def show_state(self, st):
        d, dark = st.get("data"), bool(st.get("dark", True))
        if self._shown is None or self._shown[0] is not d or self._shown[1] != dark:
            self._shown, self._d, self._dark = (d, dark), d, dark
            self.setMinimumHeight(self._lanes() + self.FOOT + self.LANE if d is not None else 0)
            self.setAccessibleName(_("Verlauf der Runde"))
            self.updateGeometry()
            self.update()
        self.setVisible(bool(st.get("visible", True)) and d is not None)

    def _lanes(self) -> int:
        """The height of the lanes, without the minutes and the legend below them."""
        d = self._d
        return len(d.rows) * self.LANE + (self.GAP if d.rows and d.points else 0) + len(d.points) * self.SMALL

    def _left(self, fm, width) -> float:
        """Where the lanes begin: right of their names."""
        names = [n for n, *_r in self._d.rows] + [n for n, _p in self._d.points]
        return min(width / 3, max((fm.horizontalAdvance(n) for n in names), default=0) + 14)

    def _legend(self, fm, width) -> list:
        """[(kind, word, x, line)]: the signs and their words, on as many lines as the width needs."""
        from . import roundreport
        d = self._d
        left = x = self._left(fm, width)
        out, line = [], 0
        for kind, _c in self.SIGNS if d.rows else ():
            if kind == "chase" and not any(k == "chase" for _n, ev, _h in d.rows for _t, k in ev):
                continue
            word = _(roundreport.KIND_NAMES[kind])
            w = 2 * self.R + 6 + fm.horizontalAdvance(word)
            if x > left and x + w > width:
                x, line = left, line + 1
            out.append((kind, word, x, line))
            x += w + 16
        return out

    def heightForWidth(self, width):
        if self._d is None:
            return 0
        lines = max((e[3] for e in self._legend(self.fontMetrics(), width)), default=0) + 1
        return self._lanes() + self.FOOT + lines * self.LANE

    def _sign(self, p, kind, x, y, colour):
        """■ hook · ○ off the hook · ● down · ◆ hit · ✕ dead/escaped · │ chase end."""
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QPen, QPolygonF
        r = self.R
        p.setPen(Qt.NoPen)
        p.setBrush(colour)
        if kind == "hook":
            p.drawRect(QRectF(x - r + 0.5, y - r + 0.5, 2 * r - 1, 2 * r - 1))
        elif kind == "down":
            p.drawEllipse(QPointF(x, y), r, r)
        elif kind == "hit":
            p.drawPolygon(QPolygonF([QPointF(x, y - r - 1), QPointF(x + r, y), QPointF(x, y + r + 1), QPointF(x - r, y)]))
        else:
            p.setBrush(Qt.NoBrush)
            p.setPen(QPen(colour, 2))
            if kind == "unhook":
                p.drawEllipse(QPointF(x, y), r - 1, r - 1)
            elif kind == "gone":
                p.drawLine(QPointF(x - r + 1, y - r + 1), QPointF(x + r - 1, y + r - 1))
                p.drawLine(QPointF(x - r + 1, y + r - 1), QPointF(x + r - 1, y - r + 1))
            else:
                p.drawLine(QPointF(x, y - r - 1), QPointF(x, y + r + 1))

    def paintEvent(self, _e):
        from PySide6.QtCore import QPointF, QRectF
        from PySide6.QtGui import QPainter
        from . import roundreport
        self._hits = []
        d = self._d
        if d is None:
            return
        c = qt_theme.colours(self._dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        fm = p.fontMetrics()
        left = self._left(fm, self.width())
        right = max(left + 1.0, self.width() - 2 * self.R - 4)
        self._x = (left, (right - left) / d.seconds)
        at = lambda t: left + min(t, d.seconds) * self._x[1]                     # noqa: E731
        bottom = self._lanes()
        # minutes: as many labels as fit
        step = next((s for s in (60, 120, 300, 600, 1200) if s * self._x[1] >= 46), 3600)
        for k in range(int(d.seconds // step) + 1):
            x = at(k * step)
            p.setPen(QColor(c["hover"]))
            p.drawLine(QPointF(x, 0), QPointF(x, bottom))
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(x - 30, bottom + 2, 60, self.FOOT - 4), Qt.AlignCenter, fmt_duration(k * step))
        y = 0.0
        colours = {k: QColor(c[name]) for k, name in self.SIGNS}
        for name, events, hung in d.rows:
            mid = y + self.LANE / 2
            p.setPen(QColor(c["fg"]))
            p.drawText(QRectF(0, y, left - 10, self.LANE), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(name, Qt.ElideRight, int(left - 10)))
            p.setPen(QColor(c["hover"]))
            p.drawLine(QPointF(left, mid), QPointF(right, mid))
            tint = QColor(c["err"])
            tint.setAlpha(70)
            p.setPen(Qt.NoPen)
            p.setBrush(tint)
            for a, b in hung:
                p.drawRoundedRect(QRectF(at(a), mid - 4, max(2.0, at(b) - at(a)), 8), 3, 3)
            for t, kind in events:
                self._sign(p, kind, at(t), mid, colours[kind])
                self._hits.append((at(t), y, self.LANE, t,
                                   f"{fmt_duration(t)} · {name} · {_(roundreport.KIND_NAMES[kind])}"))
            y += self.LANE
        if d.rows and d.points:
            y += self.GAP
        for name, points in d.points:
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(0, y, left - 10, self.SMALL), Qt.AlignLeft | Qt.AlignVCenter,
                       fm.elidedText(name, Qt.ElideRight, int(left - 10)))
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(c["accent"]))
            for t, n, word in points:
                h = 4 + (self.SMALL - 8) * min(1.0, n / 1000)                    # taller = more points
                p.drawRect(QRectF(at(t) - 1, y + self.SMALL - 3 - h, 2, h))
                self._hits.append((at(t), y, self.SMALL, t, f"{fmt_duration(t)} · {name} +{n}"
                                   + (f" · {word}" if word else "")))
            y += self.SMALL
        for kind, word, x, line in self._legend(fm, self.width()):
            y = bottom + self.FOOT + (line + 0.5) * self.LANE
            self._sign(p, kind, x + self.R, y, colours[kind])
            p.setPen(QColor(c["dim"]))
            p.drawText(QPointF(x + 2 * self.R + 6, y + fm.ascent() / 2 - 1), word)
        p.end()

    def _hit(self, pos):
        near = [h for h in self._hits if h[1] <= pos.y() < h[1] + h[2] and abs(h[0] - pos.x()) <= self.R + 3]
        return min(near, key=lambda h: abs(h[0] - pos.x()), default=None)

    def mouseMoveEvent(self, e):
        from PySide6.QtWidgets import QToolTip
        hit = self._hit(e.position())
        if hit:
            QToolTip.showText(e.globalPosition().toPoint(), hit[4], self)
        else:
            QToolTip.hideText()

    def mouseReleaseEvent(self, e):
        """On a sign: its second; elsewhere on the lanes: the second below the pointer."""
        d = self._d
        if d is None or self._post is None or e.button() != Qt.LeftButton or not self.rect().contains(e.position().toPoint()):
            return
        hit = self._hit(e.position())
        t = hit[3] if hit else (e.position().x() - self._x[0]) / self._x[1]
        if hit or (0 <= t <= d.seconds and e.position().y() < self._lanes() + self.FOOT):
            self._post("act", (self._key, float(t)))


class SwatchView(QWidget):
    """The colour palette below the theme list (1.63, user's wish): one square per colour, the chosen one ringed,
    and "Eigene Farbe …" with Qt's colour dialog (non-modal, no second event loop). post("act", (key, "#rrggbb"))
    – qt_theme.derive_accent makes any colour readable."""

    SIZE = 22

    def __init__(self, key, post):
        super().__init__()
        self._key, self._post = key, post
        self._values, self._current = (), None
        self._buttons = []
        self._dialog = None
        self._row = FlowRow(self, spacing=6)
        self.own = QPushButton(_("Eigene Farbe …"))
        self.own.setFocusPolicy(Qt.TabFocus)
        self.own.setToolTip(_("Beliebige Farbe wählen – das Programm passt die Helligkeit an, bis alles lesbar "
                              "ist."))
        self.own.clicked.connect(self._pick)
        self._row.addWidget(self.own)

    def quiet(self, size: int, gap: int):
        """Small squares close together, the own colour as "+" (a row of the settings)."""
        self._quiet = size
        self._row._gap = gap
        self.own.setText("+")
        self.own.setAccessibleName(_("Eigene Farbe …"))
        self.own.setProperty("class", "quiet")
        self.own.setStyleSheet("padding: 0; min-width: 0;")
        on_zoom(self, self._sizes)

    def _sizes(self, zoom):
        for b in [*self._buttons, self.own]:
            b.setFixedSize(round(self._quiet * zoom), round(self._quiet * zoom))
        self._current = object()

    _quiet = 0

    def show_state(self, st):
        values = tuple(st.get("values") or ())
        current = (st.get("current"), bool(st.get("dark", True)))
        if values != self._values:
            for b in self._buttons:
                self._row.removeWidget(b)
                b.deleteLater()
            self._buttons = []
            self._row.removeWidget(self.own)
            for colour, tip in values:
                b = QPushButton()
                b.setFixedSize(self.SIZE, self.SIZE)
                b.setFocusPolicy(Qt.TabFocus)
                b.setCursor(Qt.PointingHandCursor)
                b.setToolTip(tip)
                b.setProperty("swatch", colour)
                b.clicked.connect(lambda _c=False, v=colour: self._post("act", (self._key, v)))
                self._row.addWidget(b)
                self._buttons.append(b)
            self._row.addWidget(self.own)
            if self._quiet:
                self._sizes(qt_theme.current_zoom())
            self._values, self._current = values, object()
        if current != self._current:
            self._current = current
            chosen, dark = current
            for b in self._buttons:
                colour = b.property("swatch")
                ring = qt_theme.colours(dark)["fg"] if colour == chosen else "transparent"
                b.setStyleSheet(f"QPushButton {{ background: {colour}; border: 2px solid {ring}; "
                                f"border-radius: {2 if self._quiet else 4}px; padding: 0; min-width: 0; }}"
                                + ("" if not self._quiet else f"QPushButton:focus {{ border-color: {qt_theme.colours(dark)['accent']}; }}"
                                   if colour == chosen else
                                   f"QPushButton {{ border: none; }} QPushButton:hover, QPushButton:focus {{ border: 2px solid "
                                   f"{qt_theme.colours(dark)['dim']}; }}"))
                b.setAccessibleName(colour)

    def _pick(self):
        from PySide6.QtWidgets import QColorDialog
        chosen = self._current[0] if isinstance(self._current, tuple) else None
        dlg = QColorDialog(QColor(chosen or qt_theme.CUSTOM_DEFAULT), self.window())
        dlg.setOption(QColorDialog.DontUseNativeDialog, True)
        dlg.setWindowTitle(_("Eigene Farbe"))
        dlg.colorSelected.connect(lambda c: self._post("act", (self._key, c.name())))
        dlg.open()
        self._dialog = dlg                       # keep it alive while it is open


class TilesView(QWidget):
    """Key figure tiles (uimodel.Tiles): as many side by side as fit (TileGrid), each a FactBox on a card."""

    def __init__(self, post=None):
        super().__init__()
        self._grid = TileGrid(self, min_width=150, columns=6)
        self._tiles = []
        self._shown = None
        self._post = post                          # 1.38.54: tiles with a target (Tile.open) post "tile_open"

    def show_state(self, st):
        data = st.get("data") or []
        if data is self._shown:
            return
        self._shown = data
        # FSC-0061: "83% entkommen" was cut in a narrow tile; in large text "entkommen" alone is wider than 150 px
        self._grid.whole_words = any(getattr(t, "wrap", False) for t in data)
        while len(self._tiles) < len(data):
            card = _card()
            cl = QVBoxLayout(card)
            cl.setContentsMargins(*qt_theme.PAD_CARD)
            box = FactBox(bar=True, post=self._post)
            box.sub.setWordWrap(True)
            cl.addWidget(box)
            self._grid.addWidget(card)
            self._tiles.append((card, box))
        for i, (card, box) in enumerate(self._tiles):
            card.setVisible(i < len(data))
            if i < len(data):
                box.value.setWordWrap(getattr(data[i], "wrap", False))
                box.show_fact(data[i])
        self.setVisible(bool(data))


REGION_TILE_W = 150               # px (logical): the least a server region's tile is wide


class _TileSign(QWidget):
    """The sign at the right of a region's tile: a green check = allowed, a lock = blocked, nothing = not known.
    Drawn in the colours of the theme now."""

    def __init__(self):
        super().__init__()
        self.sign = ""
        self.setAttribute(Qt.WA_TransparentForMouseEvents)

    def set_sign(self, sign):
        if sign != self.sign:
            self.sign = sign
            self.update()

    def sizeHint(self):
        side = round(qt_theme.icon_px(qt_theme.ICON["m"]) * 1.3)
        return QSize(side, side)

    minimumSizeHint = sizeHint

    def paintEvent(self, _e):
        if not self.sign:
            return
        c = qt_theme.colours(qt_theme.current_dark())
        side = self.sizeHint().width()
        pm = qt_icons.pixmap(self.sign, c["ok"] if self.sign == "check" else c["dim"], side, self.devicePixelRatioF())
        p = QPainter(self)
        p.drawPixmap((self.width() - side) // 2, (self.height() - side) // 2, pm)
        p.end()


class RegionTile(QPushButton):
    """One server region (the user's draft "C"): its name, its ping and a sign. Two things
    that do not mix: green with a check = active now (the hosts file allows it), grey with a lock = blocked; a bright outline = picked. Never the
    accent: a red one made the allowed regions look blocked. The state as a word is in the tooltip and the accessible name."""

    def __init__(self):
        super().__init__()
        self.setObjectName("regiontile")
        self.setCheckable(True)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        row = QHBoxLayout(self)
        row.setContentsMargins(12, 8, 12, 8)
        row.setSpacing(8)
        lay = QVBoxLayout()
        lay.setSpacing(2)
        row.addLayout(lay, 1)
        self.name = _label("", "dim")
        self.ms = _label("", "tilems")
        self.sign = _TileSign()
        row.addWidget(self.sign, 0, Qt.AlignVCenter)
        lay.addWidget(self.name)
        lay.addWidget(self.ms)
        for w in (self.name, self.ms):
            w.setAttribute(Qt.WA_TransparentForMouseEvents)

    def sizeHint(self):                        # a button measures its own text only
        return self.layout().sizeHint()

    minimumSizeHint = sizeHint

    def full_width(self) -> int:
        """The width at which the name is not cut."""
        return self.name.sizeHint().width() + self.sign.sizeHint().width() + 36

    def show_region(self, r):
        self.setChecked(bool(r["check"]))
        ms = r["ms"]
        _set(self.name, r["name"])
        _set(self.ms, "…" if ms is None and r.get("busy") else "–" if ms is None else f"{ms:.0f} ms")
        self.sign.set_sign(r.get("sign") or "")
        on = "active" if r.get("active") else "picked" if r["check"] else ""
        for w in (self, self.name, self.ms):
            if w.property("on") != on:
                w.setProperty("on", on)
                w.style().unpolish(w)
                w.style().polish(w)
        about = [r.get("state") or "–"] + ([_("schnellste")] if r.get("best") else [])
        self.setToolTip(" · ".join(about))
        self.setAccessibleName(", ".join([r["name"], self.ms.text()] + about))


class RegionCards(QWidget):
    """1.57.197 (user picked draft "C", grouped, "Region checkbox können auch weg"): the server regions
    (uimodel.Regions) as tiles under their continent's name. A click on a tile or on the name (= the whole
    continent) posts ("act", (key, id)); what is picked comes back with the next state."""

    def __init__(self, key="", post=None):
        super().__init__()
        self._key, self._post = key, post
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._lay.setSpacing(6)
        self._groups = {}                        # group id -> (name button, grid, {region id: tile})
        self._shown = None

    def _fit(self):
        """All tiles as wide as the longest region name needs (another language, a bigger text)."""
        tiles = [t for g in self._groups.values() for t in g[2].values()]
        w = max([REGION_TILE_W] + [t.full_width() for t in tiles])
        for _title, grid, _tiles in self._groups.values():
            if grid.min_width != w:
                grid.min_width = w
                grid.invalidate()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() in (QEvent.StyleChange, QEvent.FontChange):      # the text zoom sets a new style sheet
            QTimer.singleShot(0, self, self._fit)

    def showEvent(self, e):
        super().showEvent(e)
        self._fit()

    def _click(self, rid, button=None):
        if button is not None:                   # the App decides (it takes no change while it measures)
            button.setChecked(not button.isChecked())
        if self._post:
            self._post("act", (self._key, rid))

    def _group(self, gid):
        head = QHBoxLayout()
        head.setContentsMargins(0, 6 if self._groups else 0, 0, 0)
        head.setSpacing(8)
        title = QPushButton()
        title.setObjectName("regionhead")
        title.setToolTip(_("Alle Regionen dieses Kontinents auswählen oder abwählen"))
        title.clicked.connect(lambda _c=False: self._click(gid))
        head.addWidget(title)
        head.addStretch()
        box = QWidget()
        grid = TileGrid(box, min_width=REGION_TILE_W, columns=6, spacing=8, stretch=False)
        self._lay.addLayout(head)
        self._lay.addWidget(box)
        self._groups[gid] = (title, grid, {})

    def show_state(self, st):
        data = st.get("data") or []
        if data == self._shown:
            return
        self._shown = data
        for g in data:
            if g["id"] not in self._groups:
                self._group(g["id"])
            title, grid, tiles = self._groups[g["id"]]
            _set(title, g["title"])
            order = [r["id"] for r in g["rows"]]
            if list(tiles) != order:                     # the fastest first: after a measurement, another order
                old = dict(tiles)
                tiles.clear()
                while grid.count():
                    grid.takeAt(0)
                before = title
                for rid in order:
                    tile = old.get(rid)
                    if tile is None:
                        tile = RegionTile()
                        tile.clicked.connect(lambda _c=False, i=rid, t=tile: self._click(i, t))
                    tiles[rid] = tile
                    grid.addWidget(tile)
                    QWidget.setTabOrder(before, tile)
                    before = tile
                grid.invalidate()
            for r in g["rows"]:
                tiles[r["id"]].show_region(r)
        self._fit()
        self.setVisible(bool(data))


class DashboardView(QWidget):
    """The statistics dashboard (dashboard.Dashboard): key figure tiles, the most played maps, killer × map."""
    CARD_W = 620                             # px (× text zoom) a chart's card needs to stand beside another

    def _rezoomed(self, zoom):
        self.cards.min_width = round(self.CARD_W * zoom)
        self.cards.invalidate()

    def __init__(self, key="", post=None):
        super().__init__()
        self._shown = None
        self._key, self._post = key, post
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(12)
        self.empty = _label(cls="dim")
        lay.addWidget(self.empty)
        self.tiles_box = QWidget()
        self.grid = TileGrid(self.tiles_box, min_width=140, columns=4)   # fewer columns in a narrow window
        self.tiles = []
        for _i in range(8):                       # 1.6.3: seven tiles (bloodpoints per hour), two rows of four
            card = _card()
            cl = QVBoxLayout(card)
            cl.setContentsMargins(*qt_theme.PAD_CARD)
            box = FactBox(bar=True, post=post)        # 1.38.54: a tile with a target opens what it counts
            box.sub.setWordWrap(True)                 # "no killer rounds with stats data": wraps in a narrow window
            cl.addWidget(box)
            self.grid.addWidget(card)
            self.tiles.append((card, box))
        lay.addWidget(self.tiles_box)
        click = self._click if post else None
        # 1.57.77 (user picked draft A "Eine Seite"): the trend and the times of play are here too, and every block
        # has "Details" – it opens the part of the statistics with the full view (App._dash_clicked, "open")
        self.details = {}
        # FSC-0116: the cards side by side as soon as two (three) fit – one below the other their bars were metres long
        self.cards_box = QWidget()
        self.cards = TileGrid(self.cards_box, min_width=self.CARD_W, columns=3)
        self.cards.last_spans = True
        on_zoom(self, self._rezoomed)
        lay.addWidget(self.cards_box)
        lay = self.cards
        self.trend_card, self.trend = self._chart_card(lay, "", CountBars(), "Verlauf")
        self.trend_title = self.trend_card.findChild(TitleRow)
        self.maps_card, self.maps = self._chart_card(lay, _("Maps – am häufigsten gespielt"), MapBars(click), "Maps")
        # 1.57.99 (draft H): the killers too – a click on a row filters by that killer like a map row by its map
        self.killers_card, self.killers = self._chart_card(lay, _("Killer – am häufigsten"),
                                                           MapBars(click, "killer"), "Killer")
        self.times_card, self.times = self._chart_card(lay, _("Wann du spielst – Runden nach Wochentag und Uhrzeit"),
                                                       Heatmap(None), "Form")
        self.heat_card, self.heat = self._chart_card(lay, _("Killer × Map – Ø Kills laut Stats-Seite"), Heatmap(click),
                                                     "Killer")
        self.heat_note = _label(cls="dim", wrap=True)
        self.heat_card.layout().addWidget(self.heat_note, 1, Qt.AlignTop)

    def _click(self, value):
        if self._post:
            self._post("act", (self._key, value))

    def _chart_card(self, lay, title, widget, part=""):
        """A card with its title and – with ``part`` (a part of the statistics by its German title) and a way to
        post – the button "Details" on the right."""
        card = _card()
        cl = QVBoxLayout(card)
        cl.setContentsMargins(*qt_theme.PAD_CARD)
        cl.setSpacing(8)
        head = TitleRow(title)                                       # 1.57.200: a long title held the page wide
        if part and self._post:
            b = QPushButton(_("Details"))
            b.setSizePolicy(QSizePolicy.Maximum, QSizePolicy.Fixed)
            b.setCursor(Qt.PointingHandCursor)
            b.setToolTip(_("Öffnet die ausführliche Ansicht dazu."))
            b.clicked.connect(lambda _=False, part=part: self._click(("open", part)))
            head.row.addWidget(b)
            self.details[part] = b
        cl.addWidget(head)
        cl.addWidget(widget, 1)                                      # the room of a higher neighbour, not the title
        lay.addWidget(card)
        return card, widget

    def show_state(self, st):
        d, dark = st.get("data"), bool(st.get("dark", True))
        if self._shown is not None and self._shown[0] is d and self._shown[1] == dark:   # CR-018: identity, not id()
            return
        self._shown = (d, dark)
        has = d is not None and not d.empty
        self.empty.setVisible(d is not None and bool(d.empty))
        _set(self.empty, d.empty if d is not None else "")
        for w in (self.tiles_box, self.cards_box, self.trend_card, self.maps_card, self.killers_card, self.times_card, self.heat_card):
            w.setVisible(has)
        if not has:
            return
        times = getattr(d, "times", None)
        self.trend_card.setVisible(len(d.trend) > 1)             # one column says nothing the tiles do not
        _set(self.trend_title, d.trend_title)
        self.trend.set_rows(d.trend, dark)
        self.times_card.setVisible(times is not None and bool(times.rows))
        self.times.set_data(times, dark)
        for i, (card, box) in enumerate(self.tiles):
            card.setVisible(i < len(d.tiles))
            if i < len(d.tiles):
                box.show_fact(d.tiles[i])
        active = getattr(d, "active", None) or {}
        self.maps.set_rows(d.maps, d.maps_max, dark, active.get("map"))
        killers = getattr(d, "killers", None) or []
        self.killers_card.setVisible(bool(killers))
        self.killers.set_rows(killers, getattr(d, "killers_max", 1), dark, active.get("killer"))
        self.heat.set_data(d, dark)
        self.heat.setVisible(bool(d.rows))
        # 1.25: without the settings path – the line under the dashboard says how to set the match data up (it said
        # the same three times)
        _set(self.heat_note, "" if d.rows else _("Noch keine Killer-Runde mit Ergebnis von der Stats-Seite."))
        self.heat_note.setVisible(not d.rows)
