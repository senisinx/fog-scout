"""The page "Einstellungen" (settingspec says what stands where, qt_rows draws the rows): the areas as a list on the left,
the open one beside it under a head that stays, two areas side by side in a very wide window – and beside "Aufnahmen" and
"Hotkeys" a board with a picture of what is set up, where there is room for it.

The page is the body of a FormPage: every control stands in ``form.controls`` under the key of its model widget, clicks go out
as post("act", …) as everywhere. What the model does not say (states in words, what differs from the first start) comes with
``show_facts`` (settingstate).
"""
from __future__ import annotations

from PySide6.QtCore import QEvent, QRect, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QFrame, QLabel, QLineEdit, QPushButton, QScrollArea, QSizePolicy, QStyle,
                               QStyledItemDelegate, QStyleOptionViewItem, QVBoxLayout, QWidget)

from . import qt_icons, qt_theme, settingspec
from .i18n import _
from .qt_common import _label, _set, guard_wheel, on_zoom, set_glyph, steady_scroll
from .qt_pages import CapSlider, FitTabs, TabList, show_control
from .qt_rows import (EDGE, Box, Field, GroupHead, Head, KeyCaps, Looks, Part, QuietSwitch, Row, Segment, StateLabel,
                      Steps, TableHead, TickButton, column, line_edit, px, quiet_combo, tones)
from .qt_views import SwatchView

LIST_W, LIST_NARROW = 224, 164            # px at 100 %: the list with / without the short states
LIST_FROM, STATES_FROM = 700, 940         # … beside the area from this page width on, with states from this one
COLUMN_MAX, COLUMN_GAP, AREA_GAP = 1080, 80, 48
TWO_FROM = 2080                           # … two areas side by side from this width of the stage on
BOARD_W, BOARD_FROM = 440, 760            # … the board, and what it has to leave the area


class AreaDelegate(QStyledItemDelegate):
    """A row of the list: sign, name, a short state at its right end; the open one with a bar in the accent."""

    def sizeHint(self, option, index):
        lst = self.parent()
        fm = option.fontMetrics
        if lst.across():
            return QSize(fm.horizontalAdvance(index.data() or "") + px(24), px(32))
        return QSize(px(100), px(36))

    def paint(self, p, option, index):
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        lst, t = self.parent(), tones()
        area = lst.area(index.row())
        on, hot = bool(opt.state & QStyle.State_Selected), bool(opt.state & QStyle.State_MouseOver)
        r = QRectF(opt.rect)
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        lit = on or area in lst.lit
        if lst.across():
            text = opt.rect.adjusted(px(12), 0, -px(12), 0)
            if hot and not on:
                p.setBrush(QColor(t["row_hover"]))
                p.drawRoundedRect(r.adjusted(1, 3, -1, -3), 4, 4)
            p.setPen(QColor(t["head"] if on else t["dim"]))
            p.setFont(opt.font)
            p.drawText(text, Qt.AlignVCenter | Qt.AlignLeft, index.data())
            if on:
                p.fillRect(QRectF(text.x(), r.bottom() - px(3), text.width(), max(2, px(2))), QColor(t["accent"]))
        else:
            if on or hot:
                p.setBrush(QColor(t["row_sel"] if on else t["row_hover"]))
                p.drawRoundedRect(r, 4, 4)
            if on:
                p.fillRect(QRectF(r.x(), r.y() + px(8), max(2, px(2)), r.height() - 2 * px(8)), QColor(t["accent"]))
            side = px(16)
            p.drawPixmap(round(r.x() + px(12)), round(r.y() + (r.height() - side) / 2), qt_icons.pixmap(
                settingspec.AREA_ICONS.get(area, "sliders"), t["fg"] if lit else t["dim"], side, lst.devicePixelRatioF()))
            words, level = lst.states.get(area, ("", ""))
            right = opt.rect.right() - px(12)
            if words and lst.wide:
                small = opt.font
                small.setPixelSize(max(1, round(qt_theme.TYPE["small"] * qt_theme.current_zoom())))
                p.setFont(small)
                w = p.fontMetrics().horizontalAdvance(words) + 1
                p.setPen(QColor(t["warn"] if level == "warn" else t["err"] if level == "err" else t["dim"]))
                p.drawText(QRect(right - w, opt.rect.y(), w + 1, opt.rect.height()), Qt.AlignVCenter | Qt.AlignLeft, words)
                right -= w + px(8)
            p.setFont(option.font)
            p.setPen(QColor(t["head"] if lit else t["dim"]))
            x = opt.rect.x() + px(40)
            p.drawText(QRect(x, opt.rect.y(), right - x, opt.rect.height()), Qt.AlignVCenter | Qt.AlignLeft,
                       option.fontMetrics.elidedText(index.data() or "", Qt.ElideRight, right - x))
        if opt.state & QStyle.State_HasFocus and lst.hasFocus() and lst.by_key:
            p.setPen(QColor(t["accent"]))
            p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(r.adjusted(.5, .5, -.5, -.5), 4, 4)
        p.restore()


class AreaList(TabList):
    """The areas (TabList: a click opens one, dragging puts them in order)."""

    def __init__(self, tabs):
        self.states, self.lit, self.wide, self.by_key = {}, (), True, False
        super().__init__(tabs)
        self.setObjectName("setareas")
        self.setItemDelegate(AreaDelegate(self))
        self.setMouseTracking(True)
        self.setAccessibleName(_("Einstellungen"))
        on_zoom(self, lambda _z: self._size())

    def across(self):
        return bool(self._across)

    def area(self, row):
        body = self._tabs.widget(row)
        return body.area if body is not None else ""

    def list_width(self) -> int:
        """Wide enough for the longest name (and a state) in every language."""
        fm = self.fontMetrics()
        name = max((fm.horizontalAdvance(self.item(i).text()) for i in range(self.count())), default=0)
        return max(px((LIST_W if self.wide else LIST_NARROW) - 25), name + px(40 + 14) + (px(62) if self.wide else 0))

    def set_wide(self, wide):
        if wide != self.wide:
            self.wide = wide
            self._size()
            self.viewport().update()

    def show_facts(self, states, lit):
        if (states, lit) != (self.states, self.lit):
            self.states, self.lit = states, lit
            self.viewport().update()
            for i in range(self.count()):
                words = states.get(self.area(i), ("", ""))[0]
                self.item(i).setData(Qt.AccessibleTextRole, f"{self.item(i).text()}, {words}" if words else self.item(i).text())

    def focusInEvent(self, e):
        self.by_key = e.reason() in (Qt.TabFocusReason, Qt.BacktabFocusReason)
        super().focusInEvent(e)

    def keyPressEvent(self, e):
        self.by_key = True
        super().keyPressEvent(e)


class AreaBody(QWidget):
    """One area: its groups, and its own head for when it stands beside or below another one."""

    def __init__(self, area):
        super().__init__()
        self.setObjectName("page")
        self.area, self.gone = area, False
        self.head = Head()
        self.groups = []
        self._col = column(self, self.head)
        self._col.addStretch(1)                               # a spare pixel goes here, never into a row
        self.head.hide()

    def add(self, group):
        self.groups.append(group)
        self._col.insertWidget(self._col.count() - 1, group)

    def rows(self):
        return [r for g in self.groups for r in g.all_rows()]

    def set_slot(self, left, top, right, bottom):
        m = self._col.contentsMargins()
        if (m.left(), m.top(), m.right(), m.bottom()) != (left, top, right, bottom):
            self._col.setContentsMargins(left, top, right, bottom)

    def tall(self, w) -> int:
        """The height of the content at the width ``w`` (whatever slot it has now)."""
        m = self._col.contentsMargins()
        return self._col.heightForWidth(w + m.left() + m.right()) - m.top() - m.bottom()


class AreaTabs(FitTabs):
    """The tab widget holds one page per area and shows the open one – ``shown`` may name more of them: side by side in two
    columns or all below each other (what a search found). The open page fills the widget with its content moved to its
    place, the others lie on the free part."""

    def __init__(self):
        super().__init__()
        self.setObjectName("formtabs")
        self.setProperty("list", True)
        self.shown, self.col_w, self.gap = [], 0, 0          # col_w 0: one column, everything below each other
        self._slots = {}

    def eventFilter(self, obj, e):
        if e.type() == QEvent.LayoutRequest and obj in self.shown and obj is not self.currentWidget():
            self._later()
        return super().eventFilter(obj, e)

    def _later(self):
        from PySide6.QtCore import QTimer
        QTimer.singleShot(0, self, self._fit)

    def show_areas(self, bodies, col_w=0, gap=0):
        if (bodies, col_w, gap) == (self.shown, self.col_w, self.gap):
            return
        self.shown, self.col_w, self.gap = bodies, col_w, gap
        cur = self.currentWidget()
        for i in range(self.count()):
            b = self.widget(i)
            if b is not cur:
                b.setVisible(b in bodies)
        self._fit()

    def _plan(self, w):
        """({body: (x, y, w, h)}, the height of all)."""
        bodies = [b for b in self.shown if b is not None] or [self.currentWidget()]
        slots, ends = {}, [0, 0]
        for i, b in enumerate(bodies):
            col = 1 if self.col_w and i else 0
            cw = self.col_w or w
            y = ends[col] + ((px(AREA_GAP) if self.col_w else self.gap) if ends[col] else 0)
            h = b.tall(cw)
            slots[b] = (col * (cw + self.gap), y, cw, h)
            ends[col] = y + h
        return slots, max(ends)

    def heightForWidth(self, w):
        if self.currentWidget() is None:
            return super().heightForWidth(w)
        return self._extra() + self._plan(w - 2)[1]

    def _extra(self):
        return 2

    def _fit(self):
        super()._fit()
        w = self.width() - 2
        if w <= 0 or self.currentWidget() is None:
            return
        slots, total = self._plan(w)
        cur = self.currentWidget()
        for b, (x, y, cw, h) in slots.items():
            if b is cur:
                b.set_slot(x, y, max(0, w - x - cw), max(0, total - y - h))
            else:
                b.set_slot(0, 0, 0, 0)
                b.setGeometry(x, y, cw, h)
                b.raise_()
        self._slots = slots

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit()


class Group(QWidget):
    """A titled group of rows; with ``more`` its rows are behind one line ("Weitere zeigen")."""

    def __init__(self, title, note, more=""):
        super().__init__()
        self.setProperty("class", "setrow")                   # lights up as one when the search leads here (qt_window)
        self.head = GroupHead(title, note)
        self.wanted = True                                    # the model shows it
        self.rows = []
        self.rows_box = self
        self._col = column(self, self.head)
        self.more = None
        if more:
            self.more = Row(_("Weitere zeigen"), more)
            self.more.name.setProperty("class", "setname dimmed")
            self.more.name.setObjectName("setdim")
            body = QWidget()
            body.setProperty("fold_body", True)
            self.rows_col = column(body)
            self._col.addWidget(self.more)
            self._col.addWidget(body)
            self.more.set_body(body)
        else:
            self.rows_col = self._col

    def add(self, row, body=None):
        self.rows.append(row)
        self.rows_col.addWidget(row)
        if body is not None:
            self.rows_col.addWidget(body)

    def all_rows(self):
        out = []
        for r in self.rows:
            out += [r] + r.kids
        return out

    def paintEvent(self, e):
        super().paintEvent(e)
        if self.property("found"):
            p = QPainter(self)
            p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QColor(tones()["accent"]))
            p.setBrush(QColor(tones()["row_hover"]))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(.5, px(14) + .5, -.5, -.5), 4, 4)
            p.end()


class SettingRow(Row):
    """A row with what the page needs to know about it: its id, when it is there, the words a search looks at."""

    def __init__(self, *args, rid="", **kw):
        super().__init__(*args, **kw)
        self.rid, self.kids, self.parts = rid, [], []
        self.only = None                       # (frame key) the recording source it is for
        self.only_ok = self.model_ok = self.match = True
        self.gone = False                      # the scope in effect has no such row (SettingsPage.set_gone)
        self.deep = False                      # a search found it only by what its fold holds
        self.mains = []                        # its own controls: without any of them on show it is not there either
        self.tips = {}                         # hint key -> its text (the row's tooltip)
        self.words = None                      # a value in words before the controls
        self.changed = False                   # differs from the first start (settingstate)

    def text(self):
        return self.name.text()

    def hay(self, below=True) -> str:
        words = [self.name.text(), self.note.text()] + [w.text() for w in self.lines[1:]] + list(self.tips.values())
        for w in self.mains + [x for p in self.parts for x in p.finds if below]:
            words += [str(w.__dict__.get("_dbdms_title") or ""), str(w.__dict__.get("_dbdms_alias") or "")]
            words.append(w.text() if hasattr(w, "text") and not isinstance(w, QLineEdit) else "")
        return " ".join(words)

    def there(self) -> bool:
        return self.only_ok and self.model_ok and not self.gone


def _title(w, name):
    w._dbdms_title = name


class SettingsPage(QWidget):
    """See the module's text. ``form``: the FormPage it belongs to (controls, _post, tab order)."""
    PARTS = {"areas": "list", "find": "find", "changed": "changed_btn"}                 # what the introduction points at (tour)

    def part(self, name: str):
        return getattr(self, self.PARTS.get(name, ""), None)

    def __init__(self, form, spec, page_key):
        super().__init__()
        self.setObjectName("page")
        self.form, self._post = form, form._post
        self.controls = form.controls
        self._show, self._only, self.rows = {}, [], {}
        self._facts, self._query, self._only_changed = {}, "", False
        self._arranging = False

        self.scroll = QScrollArea(self)        # the first one of the page: tools/screenshots.py scrolls it
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.NoFrame)
        steady_scroll(self.scroll)
        self.stage = QWidget()
        self.stage.setObjectName("page")
        self._stage = QVBoxLayout(self.stage)
        self._stage.setContentsMargins(0, 0, 0, 0)
        self._stage.setSpacing(0)
        self.tabs = AreaTabs()
        self.empty = _label("", "setsentence", wrap=True)
        self.empty.hide()
        self._stage.addWidget(self.empty)
        self._stage.addWidget(self.tabs)
        self._stage.addStretch(1)
        bodies = {}
        for frame, label, groups in spec[1]:
            body = AreaBody(frame)
            for g in groups:
                body.add(self._group(g))
            self.tabs.addTab(body, _(label).replace("&", "&&"))
            self.controls[frame] = ("tab", self.tabs, body)
            bodies[frame] = body
        self.bodies = bodies
        form._front = (settingspec.MAP_TAB,)           # an order saved before there was this area: it comes first
        form._movable(settingspec.FIRST_TAB, self.tabs, bodies, page_key)            # the id the saved orders have
        self.scroll.setWidget(self.stage)

        self.side = QFrame(self)
        self.side.setObjectName("setside")
        self.heading = _label(_("Einstellungen"), "setheading")
        self.heading.setParent(self.side)
        self.list = AreaList(self.tabs)
        self.list.setParent(self.side)

        self.bar = QWidget(self)
        self.bar.setObjectName("page")
        self.head, self.head2 = Head(), Head()
        self.head.setParent(self.bar)
        self.head2.setParent(self.bar)
        self.find = QLineEdit(self.bar)
        self.find.setProperty("class", "quiet")
        self.find.setPlaceholderText(_("In Einstellungen suchen"))
        self.find.setAccessibleName(_("In Einstellungen suchen"))
        self.find.setClearButtonEnabled(True)
        self._find_sign = self.find.addAction(qt_icons.icon("search", "#808080"), QLineEdit.LeadingPosition)
        self.find.textChanged.connect(self._typed)
        self.find.installEventFilter(self)
        self.changed_btn = QPushButton(self.bar)
        self.changed_btn.setProperty("class", "toggle")
        self.changed_btn.setObjectName("setchanged")
        self.changed_btn.setCheckable(True)
        self.changed_btn.setCursor(Qt.PointingHandCursor)
        self.changed_btn.setFocusPolicy(Qt.TabFocus)
        self.changed_btn.setToolTip(_("Zeigt nur, was du anders eingestellt hast als beim ersten Start"))
        self.changed_btn.clicked.connect(self._changed_clicked)

        self.board_scroll = QScrollArea(self)
        self.board_scroll.setObjectName("setboard")
        self.board_scroll.setWidgetResizable(True)
        self.board_scroll.setFrameShape(QFrame.NoFrame)
        steady_scroll(self.board_scroll)
        self.board = None                      # built when there is room for it (qt_board)
        self.board_scroll.hide()
        self.tabs.currentChanged.connect(lambda _i: self._opened())
        self.list.itemClicked.connect(lambda _it: self._leave_filter())
        on_zoom(self, lambda _z: self.arrange())
        self.set_gone(settingspec.gone(False), first=True)

    # ---------------------------------------------------------------- "Minimal / Alles" (FSC-0081)
    def set_gone(self, rows, first=False):
        """``rows``: the ids the scope in effect does not have; an area without any other is not in the list. ``first``: open
        the first area (the page is new)."""
        for rid, row in self.rows.items():
            row.gone = rid in rows
        for frame, body in self.bodies.items():
            body.gone = all(r.gone for r in body.rows())
            self._show_tab(frame, {})
        if first:
            self.tabs.setCurrentIndex(next((i for i in range(self.tabs.count()) if self.tabs.isTabVisible(i)), 0))
        self._refresh()
        self.arrange()

    def _show_tab(self, frame, st):
        kind, w, body = self.controls[frame]
        show_control(kind, w, body, {**st, "visible": st.get("visible", True) and not body.gone})

    def leads_to(self, key) -> bool:
        """Is what belongs to ``key`` on this page with the scope in effect?"""
        _kind, w, extra = self.controls.get(key, ("", None, None))
        return self.has(extra if _kind == "tab" else w)

    def has(self, w) -> bool:
        while w is not None and w is not self:
            if isinstance(w, SettingRow):
                return not w.gone
            if isinstance(w, Group):
                return any(not r.gone for r in w.all_rows())
            if isinstance(w, AreaBody):
                return not w.gone
            w = w.parentWidget()
        return True

    # ---------------------------------------------------------------- building
    def _reg(self, key, kind, w, extra=None, show=None):
        self.controls[key] = (kind, w, extra)
        self._show[key] = show or (lambda st: show_control(kind, w, extra, st))

    def _group(self, g):
        _k, key, title, note, rows, opts = g
        group = Group(_(title), _(note) if note else "", _(opts["more"]) if opts.get("more") else "")
        if key:
            head = group.head

            def show(st, group=group, head=head):
                group.wanted = bool(st.get("visible", True))
                head._dbdms_alias = st.get("text", "")
            self._reg(key, "title", head, None, show)
        for item in rows:
            row, body = self._row(item, 0)
            if opts.get("table") and not group.rows:
                group.table = TableHead([_("Dienst"), _("Wofür"), _("Zustand"), _("Zuletzt")], row)
                group.rows_col.addWidget(group.table)
            group.add(row, body)
        return group

    def _row(self, item, depth):
        _k, name, note, o = item
        rid = settingspec.row_id(item)
        hotkey = any(c[0] == "hotkey" for c in o["c"])
        conn = bool(o.get("connection"))
        row = SettingRow(_(name) if name else "", _(note) if note else "", depth, 36 if hotkey else 48 if conn else 40,
                         _(o["badge"]) if o.get("badge") else "", o.get("icon", ""), conn, rid=rid)
        self.rows[rid] = row
        if o.get("only"):
            row.only = o["only"]
            if row.only not in self.controls:
                self._reg(row.only, "only", row, None, lambda st, k=row.only: self._source(k, bool(st.get("visible", True))))
            self._only.append(row)
        if o.get("label"):
            def named(st, row=row, own=not name):
                row.name._dbdms_alias = st.get("text", "")
                if own:                                    # a hotkey: the model's own words are its name
                    _set(row.name, st.get("text", ""))
                    for w in row.mains:
                        w.setAccessibleName(st.get("text", ""))
            self._reg(o["label"], "label", row.name, None, named)
        for key in o.get("titles", ()):
            self._reg(key, "title", row, None, lambda st, row=row: row.__dict__.__setitem__("_dbdms_alias", st.get("text", "")))
        if o.get("words"):
            row.words = row.ctl.add(_label("", "setwords"))
            row.words.hide()
        for c in o["c"]:
            self._control(row, c, o, _(name) if name else "")
        if o.get("disk"):
            row.add_bar()
        for key in o.get("live", ()):
            w = row.add_line(_label("", "setnote", wrap=True))
            w.hide()
            self._reg(key, "hint", w, None, lambda st, w=w, row=row, note=bool(note): self._live(row, w, st, note))
        if o.get("below"):
            row.add_line(_label(_(o["below"]), "setnote", wrap=True))
        for key in o.get("more", ()):
            w = row.add_line(_label("", "setnote", wrap=True))
            w.hide()
            self._reg(key, "hint", w)
        for key in o.get("tips", ()):
            holder = QLabel(row)
            holder.setTextFormat(Qt.PlainText)
            holder.hide()
            self._reg(key, "tip", holder, None, lambda st, key=key, row=row, w=holder: self._tip(row, key, w, st))
        body = None
        if o.get("sub"):
            body = QWidget()
            col = column(body)
            for sub in o["sub"]:
                if sub[0] == "item":
                    kid, kid_body = self._row(sub, depth + 1)
                    row.kids += [kid] + kid.kids
                    col.addWidget(kid)
                    if kid_body is not None:
                        col.addWidget(kid_body)
                else:
                    part = self._part(sub, depth + 1)
                    row.parts.append(part)
                    col.addWidget(part)
            if o.get("open"):
                row.open_body_w = body
            else:
                body.setProperty("fold_body", True)
                row.set_body(body)
        return row, body

    def _control(self, row, c, o, name):
        kind, key = c[0], c[1]
        post = self._post
        if kind == "check":
            w = QuietSwitch(row.name)
            w.setAccessibleName(name)
            w.clicked.connect(lambda on, key=key: post("act", (key, on)))
            row.on_name = lambda w=w: w.isEnabled() and w.click()
            row.name.setProperty("clickable", True)
            row.ctl.add(w)
            _title(w, name)

            def show(st, w=w, key=key):
                tip = st.get("tip")
                show_control("check", w, None, st)
                w.setAccessibleName(name)
                if tip is not None and row.name.toolTip() != tip:
                    row.name.setToolTip(tip)
            self._reg(key, "check", w, None, show)
        elif kind == "combo":
            how = c[2] if len(c) > 2 else ""
            if how:
                w = (Looks if how == "looks" else Segment)(settingspec.SHORT.get(key, ()))
                w.activated.connect(lambda i, w=w, key=key: post("act", (key, w.itemText(i))))
            else:
                w = quiet_combo(lambda i, key=key: post("act", (key, self.controls[key][1].itemText(i))), settingspec.SHORT.get(key, ()))
            w.setAccessibleName(name)
            row.ctl.add(w)
            self._reg(key, "combo", w)
        elif kind == "slider":
            box = Box(12)
            hidden, s, value = _label(""), guard_wheel(CapSlider(Qt.Horizontal)), _label("", "setwords")
            hidden.setParent(box)
            hidden.hide()
            s.setProperty("class", "quiet")
            s.setAccessibleName(name)
            on_zoom(s, lambda z, s=s: s.setFixedWidth(round(120 * z)))
            s.valueChanged.connect(lambda v, key=key: post("act", (key, v)))
            box.add(s)
            box.add(value)
            row.ctl.add(box)
            hidden._dbdms_title = name

            def show(st, s=s, value=value, hidden=hidden, how=c[2]):
                _set(hidden, st.get("label", ""))
                _set(value, _(how, n=st.get("text", "")))
                s.setEnabled(st.get("enabled", True))
                if st.get("tip") is not None:
                    s.setToolTip(st["tip"])
                if not s.isSliderDown():
                    s.blockSignals(True)
                    s.setRange(round(st.get("lo", 0)), round(st.get("hi", 100)))
                    s.setValue(round(st.get("value", 0)))
                    s.blockSignals(False)
            self._reg(key, "slider", box, (hidden, s, value), show)
            w = box
        elif kind == "swatches":
            w = SwatchView(key, post)
            w.quiet(20, 4)
            row.ctl.add(w)
            self._reg(key, "swatches", w)
        elif kind == "hotkey":
            w = KeyCaps(key, post)
            row.ctl.add(w)

            def show(st, w=w, was=[None]):
                w.setEnabled(st.get("enabled", True))
                w.show_text(st.get("text", ""))
                w.show_recording(bool(st.get("recording")))
                if st.get("tip") is not None and w.toolTip() != st["tip"]:
                    w.setToolTip(st["tip"])
                now = (w.text(), w._recording)
                if now != was[0]:
                    was[0] = now
                    w.updateGeometry()
                    w.update()
            self._reg(key, "hotkey", w, None, show)
        elif kind in ("button", "page", "go"):
            short = c[2] if len(c) > 2 else None
            w = QPushButton()
            w.setProperty("class", "quiet")
            w.setFocusPolicy(Qt.TabFocus)
            row.ctl.add(w)
            if kind == "button":
                w.clicked.connect(lambda _c=False, key=key: post("act", (key, None)))
                several = sum(1 for x in o["c"] if x[0] == "button") > 1
                self._reg(key, "button", w, None, lambda st: self._button(w, st, short, name, several))
            else:
                _set(w, _(short))
                w.setAccessibleName(f"{name}: {_(short)}")
                if kind == "page":                       # another page of the window
                    w.setToolTip(_("Öffnet die Seite {page}.", page=_("Server")))
                    w.clicked.connect(lambda _c=False: getattr(w.window(), "show_page", lambda _k: None)(key))
                    self.form.tab_links[key] = w
                else:                                    # a place on this page
                    w.clicked.connect(lambda _c=False: getattr(w.window(), "reveal", lambda *_a: None)("settings", key))
            if row.connection:
                on_zoom(w, lambda z: w.setMinimumWidth(round(96 * z)))
        elif kind in ("link", "words"):
            w = row.state = row._new(StateLabel())
            row.last = row._new(_label("", "setnote"))
            if kind == "link":
                def show(st, w=w):
                    text = st.get("text", "")
                    w._dbdms_alias = text
                    show_control("label", w, None, {**st, "text": text.partition(" – ")[2] or text})
                self._reg(key, "label", w, None, show)
            return
        row.mains.append(w)

    def _button(self, w, st, short, name="", several=False):
        """A button under a short name; the model's own words stay in the search and are its accessible name."""
        text = st.get("text", "")
        shown = _(short) if short else text
        w._dbdms_alias = text
        w._dbdms_title = f"{name}: {shown}" if several and name else name or shown
        show_control("button", w, None, {**{k: v for k, v in st.items() if k != "pressed"}, "text": shown})      # its words say it
        if w.accessibleName() != text:
            w.setAccessibleName(text)
        if st.get("danger") and w.property("class") != "quiet":
            w.setProperty("class", "quiet")

    def _part(self, sub, depth):
        _k, label, key, content = sub
        part = Part(_(label) if label else "", depth)
        part.finds = []
        if key:                                            # the model's words for it (e.g. "Ton im Clip")
            part.label._dbdms_alias = ""
            self._reg(key, "tip", part.label, None, lambda st: part.label.__dict__.__setitem__("_dbdms_alias", st.get("text", "")))
        for c in content:
            part.add(self._content(c, part))
        return part

    def _content(self, c, part):
        kind = c[0]
        if kind == "hint":
            w = _label("", "setnote", wrap=True)
            w.hide()
            self._reg(c[1], "hint", w)
            return w
        if kind == "status":
            w = StateLabel(wrap=True)
            w.hide()
            self._reg(c[1], "hint", w)
            return w
        if kind == "note":
            return _label(_(c[1]), "setnote", wrap=True)
        if kind == "chips":
            box = Box(16)
            box.flow.line_gap = 2
            for key, name in c[1]:
                w = box.add(TickButton())
                w.clicked.connect(lambda on, key=key: self._post("act", (key, on)))
                if name:
                    w._dbdms_title = name
                    w.setAccessibleName(name)
                self._reg(key, "check", w)
                part.finds.append(w)
            return box
        if kind == "fields":
            box = Box(16)
            for f in c[1]:
                if f[0] == "combo":
                    w = quiet_combo(lambda i, key=f[1]: self._post("act", (key, self.controls[key][1].itemText(i))))
                    w.__dict__["_dbdms_zoom"] = []
                    w.setMinimumWidth(60)
                    w.setMaximumWidth(16777215)
                else:
                    w = line_edit()
                    w.textEdited.connect(lambda text, key=f[1]: self._post("act", (key, text)))
                field = box.add(Field(_(f[2]), w, f[3] if len(f) > 3 else 280))
                self._reg(f[1], f[0], w)
                self._reg(f[1] + ".label", "label", field.name, None,
                          lambda st, n=field.name: n.__dict__.__setitem__("_dbdms_alias", st.get("text", "")))
                part.finds.append(field.name)
            return box
        if kind == "buttons":
            box = Box(8)
            for key, short in c[1]:
                w = QPushButton()
                w.setProperty("class", "quiet")
                w.setFocusPolicy(Qt.TabFocus)
                w.clicked.connect(lambda _c=False, key=key: self._post("act", (key, None)))
                box.add(w)
                self._reg(key, "button", w, None, lambda st, w=w, short=short: self._button(w, st, short))
                part.finds.append(w)
            return box
        if kind == "steps":
            below = {}
            for n, inner in c[2].items():
                holder = Part("", 0)
                holder.finds = part.finds
                holder.line = False
                below[n] = _Below([self._content(x, holder) for x in inner])
            w = Steps(below)
            self._reg(c[1], "hint", w)
            return w
        raise ValueError(kind)

    # ---------------------------------------------------------------- states
    def _live(self, row, w, st, note):
        """A line that says how it stands: it takes the explanation's place while it has something to say."""
        show_control("hint", w, None, st)
        if note and row.note.isHidden() == w.isHidden():
            row.note.setVisible(w.isHidden())

    def _tip(self, row, key, w, st):
        text = st.get("text", "")
        if w.text() != text:
            w.setText(text)
            row.tips[key] = text
            row.setToolTip("\n\n".join(t for t in row.tips.values() if t))

    def _source(self, key, shown):
        for row in self._only:
            if row.only == key:
                row.only_ok = shown

    def show_states(self, states):
        for key, show in self._show.items():
            st = states.get(key)
            if st is not None:
                show(st)
        for key, (kind, w, extra) in self.controls.items():
            if kind == "tab" and key in states:
                self._show_tab(key, states[key])
        self._refresh()

    def show_facts(self, facts):
        """What settingstate knows: ``words`` {row id: (text, level)}, ``last`` {row id: text}, ``areas`` {area: (short, level,
        sentence)}, ``changed`` [Change], ``disk`` (share, text), ``board`` {area: its facts}."""
        if facts == self._facts:
            return
        self._facts = facts
        for rid, (text, level) in facts.get("words", {}).items():
            row = self.rows.get(rid)
            if row is None:
                continue
            w = row.state if row.words is None else row.words
            show_control("label", w, None, {"text": text, "level": level or "off"} if w is row.state else {"text": text})
        for rid, text in facts.get("last", {}).items():
            if rid in self.rows and self.rows[rid].last is not None:
                _set(self.rows[rid].last, text)
                self.rows[rid]._lay.invalidate()
        changed = {c.id: c for c in facts.get("changed", ())}
        for rid, row in self.rows.items():
            c = changed.get(rid)
            row.changed = c is not None
            if c is not None and c.acts:
                row.add_back(_("Auf Standard: {value}", value=c.default), lambda rid=rid: self.reset(rid)).show()
            elif row.back is not None:
                row.back.hide()
        disk = facts.get("disk")
        for row in self.rows.values():
            if row.bar is not None:
                row.bar.set_share(disk[0] if disk else None)
                if disk:
                    _set(row.note, disk[1])
        n = len(changed)
        text = _("{n} geändert", n=n)
        if self.changed_btn.text() != text:
            self.changed_btn.setText(text)
        self.changed_btn.setEnabled(bool(n) or self._only_changed)
        self._refresh()
        self._heads()
        if self.board is not None and not self.board_scroll.isHidden():
            self.board.show_facts(self.area(), facts)

    def reset(self, rid):
        """Back to the default: the very acts a user's clicks would send (the same checks, questions and consequences)."""
        change = next((c for c in self._facts.get("changed", ()) if c.id == rid), None)
        for kind, args in change.acts if change is not None else ():
            self._post(kind, args)

    # ---------------------------------------------------------------- what is on show
    def area(self) -> str:
        body = self.tabs.currentWidget()
        return body.area if body is not None else ""

    def filtering(self) -> bool:
        return bool(self._query) or self._only_changed

    def _matches(self, row, always) -> bool:
        if self._only_changed and not row.changed:
            return False
        if not self._query or always:
            return True

        def has(text):
            text = " ".join(text.casefold().split()).replace("ß", "ss")
            return all(word in text for word in self._query)
        row.deep = not has(row.hay(below=False)) and has(row.hay())       # found by what its fold holds: opened
        return row.deep or has(row.hay())

    def _only_words(self) -> str:
        """FSC-0081: what was typed is a row the scope does not have."""
        if not self._query or self._only_changed:
            return ""
        for title, below in settingspec.gone_names(frozenset(rid for rid, row in self.rows.items() if row.gone)):
            if any(all(w in _(name).casefold().replace("ß", "ss") for w in self._query) for name in (title, *below)):
                return _("„{page}“ gibt es nur bei „Alles“.", page=_(title)) + " " + _("Umstellen unter Einstellungen → Allgemein → Umfang.")
        return ""

    def _refresh(self):
        """Which rows, folds, groups and areas are there now."""
        on = self.filtering()
        for body in self.bodies.values():
            area = self.tabs.tabText(self.tabs.indexOf(body)).casefold()
            for g in body.groups:
                whole = bool(self._query) and all(w in f"{area} {g.head.text()}".casefold() for w in self._query)
                for row in g.all_rows():
                    row.model_ok = not row.mains or any(not w.isHidden() for w in row.mains)
                    row.deep = False
                    row.match = self._matches(row, whole)
                    able = not row.mains or any(w.isEnabled() for w in row.mains)
                    for w in (row.name, row.note):
                        if w.isEnabled() != able:
                            w.setEnabled(able)
                some = False
                for row in g.all_rows():
                    for part in row.parts:
                        self._see(part, part.filled())
                for row in g.rows:
                    kid = False
                    for k in row.kids:
                        shown = k.there() and (k.match or not on)
                        kid = kid or shown and on
                        shown = shown or on and row.match and not self._only_changed and k.there()
                        self._see(k, shown)
                        self._body(k, shown)
                    shown = row.there() and (row.match or kid)
                    self._see(row, shown)
                    self._body(row, shown, on and (kid and not row.match or row.deep))
                    some = some or shown
                if g.more is not None:
                    self._force(g.more, on and some)
                    self._see(g.more, not on)
                shown = g.wanted and some
                if g.isHidden() == shown:
                    g.setVisible(shown)
            body.found = any(not g.isHidden() for g in body.groups)
        self._lines()
        self._show_areas()

    def _body(self, row, shown, force=False):
        """What stands below ``row``: there only with it, and only with something in it."""
        if row.body is not None:
            self._see(row.arrow, any(not k.isHidden() for k in row.kids) or any(p.filled() for p in row.parts))
            self._force(row, force)
            if row.body.isHidden() == (shown and row.opened):
                row.body.setVisible(shown and row.opened)
        elif row.__dict__.get("open_body_w") is not None and row.open_body_w.isHidden() == shown:
            row.open_body_w.setVisible(shown)

    @staticmethod
    def _see(row, shown):
        if row.isHidden() == shown:
            row.setVisible(shown)

    @staticmethod
    def _force(row, on):
        """A fold opened by the search shuts again with it – one the user opened stays."""
        if on and not row.opened:
            row._forced = True
            row.open_body(True)
        elif not on and row.__dict__.pop("_forced", False):
            row.open_body(False)

    def _lines(self):
        """No line between a row and what is open below it without a name of its own."""
        for row in self.rows.values():
            body = row.body if row.body is not None else row.__dict__.get("open_body_w")
            line = True
            if body is not None and not body.isHidden() and (row.arrow is None or not row.arrow.isHidden()):
                first = body.layout().itemAt(0)
                w = first.widget()
                from .qt_layouts import forget_items
                forget_items(body.layout())
                line = not (isinstance(w, Part) and w.label.isHidden())
            if row.line != line:
                row.line = line
                row.update()

    def _show_areas(self):
        cur, w = self.tabs.currentWidget(), self._geo
        if self.filtering():
            order = [self.tabs.widget(i) for i in range(self.tabs.count())]
            shown = [b for b in order if b.found and self.tabs.isTabVisible(self.tabs.indexOf(b))]
            none = not shown
            if self.empty.isHidden() == none:
                self.empty.setVisible(none)
                self.tabs.setVisible(not none)
            if none:
                _set(self.empty, self._only_words() or _("Nichts gefunden."))
                self.empty.setContentsMargins(px(EDGE), px(24), px(EDGE), 0)
                self._heads()
                return
            if cur not in shown:                         # the open page of a tab widget cannot be hidden: another one opens
                self._keep = self.__dict__.get("_keep") or cur
                self.tabs.setCurrentWidget(shown[0])
            self.tabs.show_areas(shown, 0, px(24))
        else:
            if not self.empty.isHidden():
                self.empty.hide()
                self.tabs.show()
            keep = self.__dict__.pop("_keep", None)
            if keep is not None and keep is not cur:
                self.tabs.setCurrentWidget(keep)
                cur = keep
            shown = [cur]
            if w.get("two"):
                order = [self.tabs.widget(i) for i in range(self.tabs.count()) if self.tabs.isTabVisible(i)]
                at, room, col = order.index(cur) if cur in order else 0, self.scroll.height(), w["col"] + 2 * px(EDGE)
                used = 0
                for k in range(1, min(4, len(order))):
                    b = order[(at + k) % len(order)]
                    shown.append(b)
                    used += b.tall(col) + px(AREA_GAP)
                    if used >= room * 3 / 4:
                        break
                self.tabs.show_areas(shown, col, px(COLUMN_GAP) - 2 * px(EDGE))
            else:
                self.tabs.show_areas(shown)
        self._heads()

    def _heads(self):
        """The heads of the areas on show: the first ones stay above the scrolled part."""
        facts, tabs = self._facts.get("areas", {}), self.tabs
        shown = tabs.shown or [tabs.currentWidget()]
        on, two = self.filtering(), bool(tabs.col_w)

        def words(body):
            return tabs.tabText(tabs.indexOf(body)).replace("&&", "&"), facts.get(body.area, ("", "", ""))[2]
        for i, b in enumerate(shown):
            own = on or two and i > 1
            title, sentence = words(b)
            b.head.set_small(on)
            b.head.show_words(title, "" if on else sentence)
            if b.head.isHidden() == own:
                b.head.setVisible(own)
        for b in self.bodies.values():
            if b not in shown and not b.head.isHidden():
                b.head.hide()
        if on:
            n = sum(1 for r in self.rows.values() if r.match and r.there() and not r.isHidden())
            if self.empty.isHidden() is False:
                n = 0
            title = _("Suche") if self._query else _("Geändert")
            self.head.show_words(title, _("{n} Einstellungen, ein Klick links öffnet wieder einen Bereich.", n=n))
        elif shown:
            self.head.show_words(*words(shown[0]))
        self.head2.setVisible(two and len(shown) > 1)
        if two and len(shown) > 1:
            self.head2.show_words(*words(shown[1]))
        self.list.show_facts({k: v[:2] for k, v in facts.items()}, tuple(b.area for b in shown))
        self._place_heads()

    def _opened(self):
        """Another area was opened (list, search, history)."""
        if self._arranging:
            return
        if not self.filtering():
            self.scroll.verticalScrollBar().setValue(0)
        self.arrange()

    def _typed(self, text):
        words = text.casefold().replace("ß", "ss").split()
        self._query = words if len("".join(words)) >= 2 else ""
        self._refresh()
        self.scroll.verticalScrollBar().setValue(0)

    def _changed_clicked(self, on):
        self._only_changed = on
        self._refresh()
        self.scroll.verticalScrollBar().setValue(0)

    def _leave_filter(self):
        if not self.filtering():
            return
        self._keep = self.tabs.currentWidget()
        self._only_changed = False
        self.changed_btn.setChecked(False)
        self._query = ""
        self.find.blockSignals(True)
        self.find.clear()
        self.find.blockSignals(False)
        self._refresh()
        self.arrange()

    def eventFilter(self, obj, e):
        if obj is self.find and e.type() == QEvent.KeyPress and e.key() == Qt.Key_Escape and self.filtering():
            self._leave_filter()
            return True
        return False

    def reach(self, w):
        """The search of the window or another page leads to ``w``: nothing here may hide it."""
        if self.filtering() and not w.isVisibleTo(self):
            self._leave_filter()

    # ---------------------------------------------------------------- geometry (a function of the size and the zoom alone)
    _geo = {}

    def least(self):
        return max(b.minimumSizeHint().width() for b in self.bodies.values()) + 2 * px(16 - EDGE) + 12

    def minimumSizeHint(self):
        return QSize(self.least(), px(200))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.arrange()

    def changeEvent(self, e):
        super().changeEvent(e)
        if e.type() == QEvent.StyleChange:
            self._sign_find()

    def _sign_find(self):
        t = tones()
        key = (qt_theme.look_key(), self.devicePixelRatioF())
        if self.__dict__.get("_find_key") != key:
            self._find_key = key
            self._find_sign.setIcon(qt_icons.icon("search", t["dim"], ratio=self.devicePixelRatioF()))
            set_glyph(self.changed_btn, "undo", tone="dim")

    def arrange(self):
        if self._arranging or "changed_btn" not in self.__dict__ or self.width() < 50:
            return
        self._arranging = True
        try:
            self._sign_find()
            self._arrange(self.width(), self.height())
        finally:
            self._arranging = False
        self._show_areas()

    def _arrange(self, w, h):
        beside = w >= px(LIST_FROM)
        lst = self.list
        if beside:
            lst.set_across(0)
            lst.set_wide(w >= px(STATES_FROM))
            lst._size()
            side_w = lst.width() + 2 * px(EDGE) + 1
            self.side.setGeometry(0, 0, side_w, h)
            hh = self.heading.sizeHint().height()
            self.heading.setGeometry(px(24), px(16) + (px(32) - hh) // 2, side_w - px(24), hh)
            self.heading.show()
            lst.move(px(EDGE), px(60))
            x, y = side_w, 0
        else:
            self.heading.hide()
            pad = px(16) - px(12)
            lst.set_across(w - 2 * pad)
            lst.move(pad, px(6))
            side_h = lst.height() + px(8)
            self.side.setGeometry(0, 0, w, side_h)
            x, y = 0, side_h
        if self.side.property("across") != (not beside):
            self.side.setProperty("across", not beside)
            self.side.style().unpolish(self.side)
            self.side.style().polish(self.side)
        board = self.area() in settingspec.PANEL_AREAS and beside and w - x - px(BOARD_W) >= px(BOARD_FROM)
        stage_w = w - x - (px(BOARD_W) if board else 0)
        self._board(board, QRect(x + stage_w, 0, px(BOARD_W), h))
        bar = self.scroll.verticalScrollBar().sizeHint().width()
        pad = max(px(40 if stage_w >= px(860) else 24 if beside else 16), px(EDGE) + bar)
        two = stage_w >= px(TWO_FROM)
        col = min(px(COLUMN_MAX), (stage_w - 2 * pad - px(COLUMN_GAP)) // 2) if two else min(px(COLUMN_MAX), stage_w - 2 * pad)
        whole = 2 * col + px(COLUMN_GAP) if two else col
        left = (stage_w - whole) // 2 - px(EDGE)
        self._geo = {"two": two, "col": col, "x": x, "y": y, "w": stage_w, "left": left, "whole": whole, "h": h, "beside": beside}
        view = stage_w - bar
        right = max(0, view - left - whole - 2 * px(EDGE))
        self._stage.setContentsMargins(left - 1, 0, max(0, right - 1), px(40))      # 1: the frame of the tab widget

    def _place_heads(self):
        g = self._geo
        if not g:
            return
        whole = g["whole"] + 2 * px(EDGE)
        find = g["beside"]
        btn = self.changed_btn.sizeHint()
        bh = max(px(28), btn.height())
        fw = px(216 if g["w"] >= px(860) else 200 if g["col"] >= px(640) else 176) if find else 0
        head = self.head2 if not self.head2.isHidden() else self.head
        width = g["col"] + 2 * px(EDGE) if g["two"] else whole
        # a long title takes what it needs from the search field; not enough even so: the tools stand below it
        room = width - 2 * px(EDGE) - px(24) - btn.width() - head.title.sizeHint().width() - (px(8) if find else 0)
        below = room < (px(110) if find else 0) and not head.small
        if find and not below:
            fw = min(fw, room)
        tools = btn.width() + (fw + px(8) if find else 0)
        self.find.setVisible(find)
        for hd in (self.head, self.head2):
            hd.tools_w = tools + px(24) if hd is head else 0
            hd.tools_h = bh if below and hd is head else 0
            hd.words_full = hd is head and g["col"] < px(640) and not below
            hd._lay.invalidate()
        tall = max(hd.heightForWidth(width) for hd in (self.head, self.head2) if not hd.isHidden() or hd is self.head)
        self.bar.setGeometry(g["x"], g["y"], g["w"], tall)
        self.head.setGeometry(g["left"], 0, width, tall)
        self.head2.setGeometry(g["left"] + g["col"] + px(COLUMN_GAP), 0, width, tall)
        right = g["left"] + g["whole"] + px(EDGE)
        top = px(17) if self.head.words_full or self.head2.words_full else max(px(17), (px(82) - bh) // 2)
        if below:
            top = px(16) + head.title.sizeHint().height() + px(4)
        self.changed_btn.setGeometry(right - btn.width(), top, btn.width(), bh)
        self.find.setGeometry(right - btn.width() - px(8) - fw, top, fw, bh)
        self.changed_btn.raise_()
        self.find.raise_()
        self.scroll.setGeometry(g["x"], g["y"] + tall, g["w"], max(0, g["h"] - g["y"] - tall))

    def _board(self, on, rect):
        if on:
            if self.board is None:
                from .qt_board import Board
                self.board = Board(self)
                self.board_scroll.setWidget(self.board)
            self.board_scroll.setGeometry(rect)
            self.board.show_facts(self.area(), self._facts)
        if self.board_scroll.isHidden() == on:
            self.board_scroll.setVisible(on)


class _Below(QWidget):
    """The controls below a step, line by line."""

    def __init__(self, items):
        super().__init__()
        self._col = column(self, *items)
        self._col.setSpacing(8)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)

    def heightForWidth(self, w):
        return self._col.heightForWidth(w)


__all__ = ("SettingsPage", "AreaList", "AreaTabs", "AreaBody", "SettingRow", "Group")
