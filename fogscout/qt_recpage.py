"""FSC-0111: the parts only the recordings page has: the status row (``StatusRow``), its tabs (``TabArea``, ``TabCorners``), where
the player stands beside the tiles (``split``, ``PlayerSplit``) and what it looks like (``PlayerLook``: title, picture, strip, signs,
volume) and what is known of the round under it (``RoundInfo``). The playing itself is qt_clip.ClipWindow's."""
from PySide6.QtCore import QCoreApplication, QEvent, QObject, QPointF, QRect, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QBoxLayout, QFrame, QGridLayout, QHBoxLayout, QListWidget, QListWidgetItem, QPushButton, QScrollArea,
                               QSizePolicy, QSlider, QStyle, QStyledItemDelegate, QVBoxLayout, QWidget)

from . import qt_theme, roundreport
from .editorparts import ShortLine
from .i18n import _
from .qt_common import _label, be_bare, guard_wheel, on_zoom, set_glyph
from .qt_layouts import forget_items
from .textnorm import fmt_duration

GAP = 10                     # px between the tiles and the player
PIC_W, PIC_H = 320, 180      # px the picture keeps at least
SPARED = 0.7                 # beside them it may be this much smaller than above them: there the tiles would be out of sight
INFO_LEAST = 110             # px (text zoom 1.0) under the player from which on what is known of the round stands there
SAME_BOX = 0.012             # two rounds' game parts this close (share of the picture) are one: nothing moves between them


class StatusRow(QWidget):
    """What is recorded and what can be done about it, always in one line: the words give way („…“), and where the buttons leave
    them no room those are only their signs. All the buttons count that can come (``like``: their other words too), so that the
    start of a recording moves nothing on the page."""
    WORDS = 230                                  # px (text zoom 1.0) the words keep before the buttons lose theirs
    LIVE = 60                                    # … the second words are left out below this

    def __init__(self):
        super().__init__()
        self.box = QHBoxLayout(self)
        self.box.setContentsMargins(0, 0, 0, 0)
        self.box.setSpacing(8)
        self.words, self.buttons, self.small = [], [], False
        self._said, self._like = {}, {}
        self._widths = {}
        self._probe = QPushButton(self)          # measures a button's words, whatever the real one shows
        self._probe.hide()

    def take(self, controls):
        for w, node in controls:
            if isinstance(w, QPushButton):
                self.buttons.append(w)
                self._like[w] = list(node.get("like") or ())
                w._status_row = self
            else:
                self.words.append(w)
        self.box.insertStretch(1, 1)             # the second words stand beside the buttons: digits before them move nothing

    def _need(self, w, words: str) -> int:
        self._probe.ensurePolished()
        key = words, w.iconSize().width(), self._probe.font().key()
        if key not in self._widths:
            self._probe.setText(words)
            self._probe.setIcon(w.icon())
            self._probe.setIconSize(w.iconSize())
            self._widths[key] = self._probe.sizeHint().width()
        return self._widths[key]

    def look(self, w, st: dict) -> dict:
        """show_control: the button's state as it is shown here."""
        if st.get("bare"):
            return st
        self._said[w] = st.get("text", "")
        self.fit()
        be_bare(w, self.small, st.get("text", ""))
        return {**st, "bare": self.small}

    def _full(self, w) -> int:
        return max([self._need(w, t) for t in [self._said[w], *self._like[w]]])

    def fit(self):
        gap, zoom = self.box.spacing(), qt_theme.current_zoom()
        full = sum((self._full(w) if w in self._said else w.sizeHint().width()) + gap for w in self.buttons
                   if self._like[w] or not w.isHidden())           # one without ``like`` counts while it is there
        small = full + self.WORDS * zoom > self.width()
        if small != self.small:
            self.small = small
            for w, words in self._said.items():
                be_bare(w, small, words)
                w.setText("" if small else words)
        for w in self.buttons:                   # the style of a bare sign says less than the sign needs
            w.setMinimumWidth(self._full(w) if w in self._said and not small else w.sizeHint().width())
        if len(self.words) > 1:
            shown = sum(w.sizeHint().width() + gap for w in self.buttons if not w.isHidden())
            left = self.width() - shown - self.words[0].sizeHint().width() - 2 * gap
            self.words[1].setMaximumWidth(left if left >= self.LIVE * zoom else 0)

    def event(self, e):
        if e.type() == QEvent.LayoutRequest:
            self.fit()
        return super().event(e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self.fit()


class TabArea(QScrollArea):
    """FSC-0111: a tab of a page that scrolls as a whole: as high as what it holds while it is open."""

    def __init__(self):
        super().__init__()
        self._need = 0

    def setWidget(self, w):                      # noqa: N802
        super().setWidget(w)
        w.installEventFilter(self)

    def eventFilter(self, obj, e):               # noqa: N802
        if obj is self.widget() and e.type() == QEvent.LayoutRequest:
            self.follow()
        return super().eventFilter(obj, e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self.follow()

    def showEvent(self, e):                      # noqa: N802
        super().showEvent(e)
        self.follow()

    def follow(self):
        need, w = 0, self.widget()
        if w is not None and not self.isHidden():
            lay = w.layout()
            need = lay.minimumHeightForWidth(self.viewport().width()) if lay.hasHeightForWidth() else 0
            need = max(need, lay.minimumSize().height())
        if need != self._need:
            self._need = need
            self.updateGeometry()

    def sizeHint(self):                          # noqa: N802
        return QSize(0, self._need)

    def minimumSizeHint(self):                   # noqa: N802
        return QSize(0, self._need)


class TabCorners(QObject):
    """FSC-0111: a tab's own controls (order, tiles or list) right of the tabs' names, or on top of its page where the names
    need the whole width."""

    def __init__(self, tw, boxes: dict):
        super().__init__(tw)
        self.tw, self.boxes, self._up = tw, {}, {}
        for page, inner in boxes.items():        # in a frame of its own: whether ``inner`` is shown is the model's to say
            box = self.boxes[page] = QWidget(tw)
            lay = QHBoxLayout(box)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.addStretch()
            lay.addWidget(inner)
            box.hide()                           # until its tab is open: the others' lay over the names
        tw.installEventFilter(self)
        tw.tabBar().installEventFilter(self)
        for box in self.boxes.values():
            box.installEventFilter(self)
        tw.currentChanged.connect(self.place)
        self.place()

    def eventFilter(self, obj, e):               # noqa: N802
        if e.type() in (QEvent.Resize, QEvent.LayoutRequest, QEvent.Show):
            self.place()
        return False

    def place(self, *_a):
        """The box of the open tab where it fits: decided by the widths of the window and of the words."""
        page = self.tw.currentWidget()
        box = self.boxes.get(page)
        for other in self.boxes.values():
            if other is not box and self._up.get(other):
                other.hide()
        if box is None:
            return
        bar = self.tw.tabBar()
        names = sum(bar.tabRect(i).width() for i in range(bar.count()) if bar.isTabVisible(i))
        up = names + 16 + box.sizeHint().width() <= self.tw.width()
        if up:
            if self._up.get(box) is not True:
                self._up[box] = True
                lay = box.parentWidget().layout() if box.parentWidget() is not None else None
                if lay is not None:
                    lay.removeWidget(box)
                box.setParent(self.tw)
            size = box.sizeHint()
            box.setGeometry(self.tw.width() - size.width(), max(0, (bar.height() - size.height()) // 2), size.width(), size.height())
            box.show()
            box.raise_()
        elif self._up.get(box) is not False:
            self._up[box] = False
            page.widget().layout().insertWidget(0, box)
            box.show()


def split(width: int, room: int, view: int, aspect: float, chrome: int, sides: int, least: int, column: int):
    """(beside, player width, picture height): the one place that shares out the page. ``room``: px of height that are free here,
    ``view``: px of the page seen at once; ``chrome``/``sides``: what the player needs around its picture, ``least``: how narrow it
    can get; ``column``: one full column of tiles. Only the window and the picture's shape count, never what is written there."""
    aspect = max(0.2, aspect)
    wide = round((width - sides) / aspect)
    most = width - GAP - column
    pic = min(room - chrome, round((most - sides) / aspect))
    if most >= least and pic >= PIC_H and pic >= SPARED * min(room - chrome, wide):
        return True, max(least, min(most, round(pic * aspect) + sides)), pic
    return False, width, min(wide, max(view - chrome, 60))        # the page scrolls: picture and play button are seen together


class PlayerSplit(QWidget):
    """The tiles and, once one is open, its player: beside them, or above them in a small window – there the page scrolls. No
    layout of its own: the player's width comes from the picture's shape."""

    def __init__(self):
        super().__init__()
        self.setObjectName("player")
        self.cards = []                      # the hosts (qt_pages.HostView): the tiles, the player
        self._beside, self._pic = False, 0
        self._page = None
        self._least = QSize(0, 0)
        self._busy, self._more = False, 0
        self._again = QTimer(self)
        self._again.setSingleShot(True)
        self._again.setInterval(0)
        self._again.timeout.connect(self.arrange)
        self._show_it = QTimer(self)
        self._show_it.setSingleShot(True)
        self._show_it.setInterval(20)
        self._show_it.timeout.connect(self.player_in_view)
        self._owed = False                   # the player is to be seen, and the page is not at rest yet
        self._calm = QTimer(self)
        self._calm.setSingleShot(True)
        self._calm.setInterval(400)
        self._calm.timeout.connect(self._at_rest)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def add(self, card):
        card.setParent(self)
        card.installEventFilter(self)
        self.cards.append(card)

    def beside(self) -> bool:
        return self._beside

    def player(self):
        """The player that is open, or None."""
        card = self.cards[1] if len(self.cards) > 1 else None
        return card.content if card is not None and not card.isHidden() else None

    def sizeHint(self):                          # noqa: N802
        return self._least

    def minimumSizeHint(self):                   # noqa: N802
        return self._least

    # ---- the page around it
    def page(self):
        """The scroll area of the whole page."""
        w, last = self.parentWidget(), None
        while w is not None:
            if isinstance(w, QScrollArea):
                last = w
            w = w.parentWidget()
        if last is not self._page:
            self._page = last
            if last is not None:
                last.viewport().installEventFilter(self)
                last.widget().installEventFilter(self)
                last.verticalScrollBar().rangeChanged.connect(self._page_changed)
                last.verticalScrollBar().actionTriggered.connect(self._let_go)
        return last

    def _heights(self) -> tuple:
        """(px of height free here, px of the page seen at once)."""
        page = self.page()
        if page is None or page.widget() is None:
            return self.height(), self.height()
        view = page.viewport().height()
        return view - self._around(page.widget()), view

    def _around(self, body) -> int:
        """px of height everything else on the page takes: what stands above and below, never this widget's own height or the
        page's – while a new height goes up through the page those two do not belong together, and the player would twitch."""
        px, w = 0, self
        while w is not body and w.parentWidget() is not None:
            p = w.parentWidget()
            lay, area = p.layout(), p.parentWidget()
            if isinstance(area, QScrollArea) and p is area.viewport():
                pass                             # a tab's own area is as high as what it holds (TabArea)
            elif isinstance(lay, QBoxLayout) and lay.direction() == QBoxLayout.TopToBottom and lay.indexOf(w) >= 0:
                below = [lay.itemAt(i) for i in range(lay.indexOf(w) + 1, lay.count())]
                px += w.y() + lay.contentsMargins().bottom() + sum(it.geometry().height() + lay.spacing() for it in below if not it.isEmpty())
                forget_items(lay)
            else:
                px += max(0, p.height() - w.height())
            w = p
        return px

    # ---- laying out
    def eventFilter(self, obj, e):               # noqa: N802
        if e.type() in (QEvent.ShowToParent, QEvent.HideToParent) and obj in self.cards:
            self.arrange()
            if e.type() == QEvent.ShowToParent and obj is self.cards[-1]:
                self._bring()
        elif e.type() in (QEvent.Resize, QEvent.LayoutRequest) and obj not in self.cards:
            self._again.start()
        return False

    def event(self, e):
        if e.type() == QEvent.LayoutRequest:     # something in the player or the tiles needs another height
            self.arrange()
        return super().event(e)

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self.arrange()

    def showEvent(self, e):                      # noqa: N802
        super().showEvent(e)
        self.arrange()

    def _tiles_need(self) -> tuple:
        """(width of one full column, height of one full row) of the tiles."""
        tiles = self.cards[0].content
        if tiles is None or not hasattr(tiles, "column_width"):
            return 200, 120
        return tiles.column_width(), tiles.row_height()

    def arrange(self):
        if self._busy or not self.cards or self.width() < 2:
            return
        self._busy = True
        try:
            self._arrange()
        finally:
            self._busy = False

    def _arrange(self):
        width, tiles = self.width(), self.cards[0]
        column, row = self._tiles_need()
        player = self.player()
        look = getattr(player, "look", None)
        if look is None:
            need = row
            tiles.setGeometry(0, 0, width, max(self.height(), need))
        else:
            room, view = self._heights()
            chrome, sides = look.chrome(), look.sides()
            beside, wide, pic = split(width, room, view, look.aspect(), chrome, sides, look.least_width(), column)
            self._beside, self._pic = beside, pic
            more, info = look.strip_height(wide), 0
            was, moved = self.cards[1].height(), bool(more) != bool(self._more)
            self._more = more
            if beside:                           # „Teilen“ opens into what is free below, then into the picture
                need = chrome + more + min(pic, PIC_H)
                have = max(self.height(), need)
                # FSC-0124: the picture first, what is left is its – of the page's room: this widget's own height comes later
                info = look.info_height(max(room, need) - chrome - more - pic)
                tall = chrome + more + pic + info if info else min(have, chrome + more + pic)
                tiles.setGeometry(0, 0, width - GAP - wide, have)
                self.cards[1].setGeometry(QRect(width - wide, 0, wide, tall))
            else:
                look.info_height(0)
                tall = chrome + more + pic
                if tall > self.cards[1].height() and self._in_view():        # it stays wholly in view when its picture grows
                    self._bring()
                need = tall + GAP + row
                self.cards[1].setGeometry(QRect(0, 0, width, tall))
                tiles.setGeometry(0, tall + GAP, width, max(self.height() - tall - GAP, row))
            if moved or (more and was != tall and self._owed):  # „Teilen“ opened or closed: what it has to say is seen, then the picture again
                self._bring()
        least = QSize(0, need)
        if least != self._least:
            self._least = least
            self.updateGeometry()

    def _in_view(self) -> bool:
        page = self.page()
        if page is None or not self.isVisible():
            return False
        top, start = self.mapTo(page.widget(), self.rect().topLeft()).y(), page.verticalScrollBar().value()
        return start <= top and top + self.cards[1].height() <= start + page.viewport().height()

    def _bring(self):
        """The player is to be seen: now, and again whenever the page gets another height until that rests – how long the page takes
        to become high enough depends on the PC."""
        self._owed = True
        self._show_it.start()
        self._calm.start()

    def _page_changed(self, _low, _high):
        if self._owed:
            self._show_it.start()
            self._calm.start()

    def _let_go(self, _action):
        self._owed = False                       # the user scrolls: nor does a jump that was waiting take them back
        self._show_it.stop()

    def _at_rest(self):
        # what „Teilen“ opened stays owed: a line that comes above it later must not push it out of view
        self._owed = self._owed and self.player() is not None and (bool(self._more) or not self._beside and not self._reached())

    def _reached(self) -> bool:
        """The lower end of the player is in view, or its upper one where it is higher than the window."""
        page = self.page()
        if page is None:
            return True
        end = self.mapTo(page.widget(), self.rect().topLeft()).y() + self.cards[1].height()
        return end <= page.verticalScrollBar().value() + page.viewport().height()

    def player_in_view(self):
        """A tile was opened: the picture and the play button are seen without scrolling."""
        page = self.page()
        if page is None or self.player() is None or (self._beside and not self._more) or not self.isVisible():
            return
        top = self.mapTo(page.widget(), self.rect().topLeft()).y()
        bar, tall = page.verticalScrollBar(), self.cards[1].height()
        if top < bar.value() or top + tall > bar.value() + page.viewport().height():
            free = page.viewport().height() - tall
            bar.setValue(max(0, top - (free if self._more and free < 0 else max(0, free // 2))))


class EventRow(QStyledItemDelegate):
    """One line of the events: the strip's sign, the time in the file, what happened and to whom."""

    def sizeHint(self, _option, _index):         # noqa: N802
        return QSize(80, round(26 * qt_theme.current_zoom()))

    def paint(self, p, option, index):
        from .qt_timeline import paint_game, paint_mark
        t, kind, what, who = index.data(Qt.UserRole)
        c, z = qt_theme.colours(qt_theme.current_dark()), qt_theme.current_zoom()
        r = QRectF(option.rect).adjusted(0, 1, -2, -1)
        here = bool(option.state & QStyle.State_HasFocus)
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        if here or option.state & QStyle.State_MouseOver:
            p.setPen(QColor(c["accent"]) if here else Qt.NoPen)
            p.setBrush(QColor(c["hover"]))
            p.drawRoundedRect(r.adjusted(.5, .5, -.5, -.5), qt_theme.RADIUS["s"], qt_theme.RADIUS["s"])
        middle = QPointF(r.left() + 14, r.center().y())
        paint_mark(p, c, middle.x(), middle.y() - 3.5) if kind == "mark" else paint_game(p, c, middle.x(), kind, middle.y())
        p.setFont(option.font)
        fm, x = option.fontMetrics, r.left() + 28
        time_w = fm.horizontalAdvance("00:00:00" if t >= 3600 else "00:00") + round(12 * z)
        p.setPen(QColor(c["dim"]))
        p.drawText(QRectF(x, r.top(), time_w, r.height()), Qt.AlignVCenter | Qt.AlignLeft, fmt_duration(t))
        x += time_w
        words = max(0.0, r.right() - 8 - x)
        p.setPen(QColor(c["fg"]))
        shown = fm.elidedText(what, Qt.ElideRight, int(words))
        p.drawText(QRectF(x, r.top(), words, r.height()), Qt.AlignVCenter | Qt.AlignLeft, shown)
        x += fm.horizontalAdvance(shown) + round(10 * z)
        if who and x + fm.horizontalAdvance("…") < r.right() - 8:
            p.setPen(QColor(c["dim"]))
            p.drawText(QRectF(x, r.top(), r.right() - 8 - x, r.height()), Qt.AlignVCenter | Qt.AlignLeft,
                       fm.elidedText(who, Qt.ElideRight, int(r.right() - 8 - x)))
        p.restore()


class Events(QListWidget):
    """What happened in the round; a click, or Enter on the line, goes there in the video (``wanted``: second of the file). The
    mouse does not take the player's keys away, and what is no key of a list goes on to the player."""
    KEYS = (Qt.Key_Up, Qt.Key_Down, Qt.Key_PageUp, Qt.Key_PageDown, Qt.Key_Home, Qt.Key_End)
    wanted = Signal(float)

    def __init__(self):
        super().__init__()
        self.setObjectName("setareas")
        self.setAccessibleName(_("Ereignisse"))
        self.setItemDelegate(EventRow(self))
        self.setFocusPolicy(Qt.TabFocus)
        self.setMouseTracking(True)
        self.setUniformItemSizes(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.viewport().setCursor(Qt.PointingHandCursor)
        self.setToolTip(_("Ein Klick springt kurz davor ins Video."))
        self.itemClicked.connect(self._go)
        on_zoom(self, lambda z: self.scheduleDelayedItemsLayout())

    def show_lines(self, lines):
        self.clear()
        for line in lines:
            t, _kind, what, who = line
            it = QListWidgetItem(" · ".join(b for b in (fmt_duration(t), what, who) if b), self)      # the text: screen readers
            it.setData(Qt.UserRole, line)

    def _go(self, it):
        if it is not None:
            self.wanted.emit(it.data(Qt.UserRole)[0])

    def focusInEvent(self, e):                   # noqa: N802
        super().focusInEvent(e)
        if self.currentRow() < 0 and self.count():
            self.setCurrentRow(0)

    def keyPressEvent(self, e):                  # noqa: N802
        if e.key() in (Qt.Key_Return, Qt.Key_Enter):
            self._go(self.currentItem())
        elif e.key() in self.KEYS and e.modifiers() in (Qt.NoModifier, Qt.KeypadModifier):
            super().keyPressEvent(e)
        else:
            e.ignore()


class Facts(QWidget):
    """What is known, a quiet word before each value; in two columns where there is room for them."""
    TWO = 560                                    # px (text zoom 1.0) from which on

    def __init__(self):
        super().__init__()
        self.rows, self._cols = (), 0
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 8, 0)
        self._lay.setSpacing(28)

    def show_rows(self, rows):
        self.rows, self._cols = tuple(rows), 0
        self._build()

    def _build(self):
        cols = 2 if self.width() >= self.TWO * qt_theme.current_zoom() and len(self.rows) > 3 else 1
        if cols == self._cols:
            return
        self._cols = cols
        while self._lay.count():
            old = self._lay.takeAt(0).widget()
            old.hide()
            old.deleteLater()
        half = -(-len(self.rows) // cols)
        for part in (self.rows[i:i + half] for i in range(0, len(self.rows), max(1, half))):
            col = QWidget()
            grid = QGridLayout(col)
            grid.setContentsMargins(0, 0, 0, 0)
            grid.setHorizontalSpacing(14)
            grid.setVerticalSpacing(6)
            grid.setColumnStretch(1, 1)
            for i, (what, value) in enumerate(part):
                name, said = _label(what, "dim"), _label(value, wrap=True)
                on_zoom(name, lambda z, n=name: n.setContentsMargins(0, round(1.3 * z), 0, 0))       # on the line of its value
                name.setBuddy(said)
                said.setMinimumWidth(1)
                grid.addWidget(name, i, 0, Qt.AlignTop)
                grid.addWidget(said, i, 1)
            grid.setRowStretch(len(part), 1)
            self._lay.addWidget(col, 1)
            col.show()                           # now: Qt would do it later, and until then the layout counts itself as empty
        self.measure()

    def measure(self):
        """The scroll area asks how high this is now. By itself it does so only while it is seen: what was built before that kept the
        height it had then, cut off and without a bar."""
        area = self.parentWidget().parentWidget() if self.parentWidget() is not None else None
        if isinstance(area, QScrollArea):
            QCoreApplication.postEvent(area, QEvent(QEvent.LayoutRequest))

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        self._build()


class RoundInfo(QFrame):
    """FSC-0124 (user: half a screen leaves nothing but emptiness under the video): what is known of the round or the clip and,
    beside it, what happened in it. As high as the room below the player; each side scrolls on its own."""
    BESIDE = 460                                 # px (text zoom 1.0): narrower, the events stand below the facts

    def __init__(self, on_event):
        super().__init__()
        self.setObjectName("newsfoot")           # a hairline above it (qt_theme)
        self.setAccessibleName(_("Angaben zur Runde"))
        self._told, self._lines = None, []
        self.box = QBoxLayout(QBoxLayout.LeftToRight, self)
        self.box.setContentsMargins(0, 10, 0, 0)
        self.box.setSpacing(20)
        self.head, self.facts, self.events = _label("", "h2"), Facts(), Events()
        self.events.wanted.connect(on_event)
        self.area = QScrollArea()
        self.area.setObjectName("tourscroll")
        self.area.setFrameShape(QScrollArea.NoFrame)
        self.area.setWidgetResizable(True)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setFocusPolicy(Qt.NoFocus)
        self.area.setWidget(self.facts)
        self.left, self.right = QWidget(), QWidget()
        for side, title, body, share in ((self.left, self.head, self.area, 3), (self.right, _label(_("Ereignisse"), "h2"), self.events, 2)):
            lay = QVBoxLayout(side)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(6)
            lay.addWidget(title)
            lay.addWidget(body, 1)
            body.setMinimumSize(1, 1)
            self.box.addWidget(side, share)
        self.right.hide()

    def is_empty(self) -> bool:
        return not self.facts.rows and self.right.isHidden()

    def show_facts(self, head: str, rows) -> bool:
        """True: something else than before."""
        told = head, tuple(rows)
        if told == self._told:
            return False
        self._told = told
        self.head.setText(head)
        self.facts.show_rows(rows)
        self.left.setVisible(bool(rows))
        return True

    def show_events(self, lines) -> bool:
        if lines == self._lines:
            return False
        self._lines = lines
        self.events.show_lines(lines)
        self.right.setVisible(bool(lines))
        return True

    def showEvent(self, e):                      # noqa: N802
        super().showEvent(e)
        self.facts.measure()

    def resizeEvent(self, e):                    # noqa: N802
        super().resizeEvent(e)
        beside = self.width() >= self.BESIDE * qt_theme.current_zoom()
        self.box.setDirection(QBoxLayout.LeftToRight if beside else QBoxLayout.TopToBottom)


def upload_why(d: dict) -> str:
    """The tooltip of „YouTube“: what it does, or why it cannot be pressed."""
    return d.get("youtube_why") or _("Auf YouTube hochladen")


class PlayerLook(QObject):
    """What the page's player shows around the picture. ``facts`` (App._rec_facts, _clip_facts): what it says about its round or clip and can do."""
    SIDE, TOP, BOTTOM, SPACE = 12, 10, 12, 8
    borders = {}                             # (width, height) of a recording -> the game part of the last one, None = all of it

    def __init__(self, win, lay, row, facts: dict):
        super().__init__(win)
        self.win, self.lay = win, lay
        self.facts = facts
        self.part_wanted = bool(facts.get("part", True))
        self._signs = []
        lay.setContentsMargins(self.SIDE, self.TOP, self.SIDE, self.BOTTOM)
        lay.setSpacing(self.SPACE)
        for v in (win.preview, win.media):
            if v is not None:
                v.setMaximumHeight(16777215)
                v.setMinimumSize(10, 10)     # PlayerSplit gives it its height
                v.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)
        win.preview.bare = True
        win.setObjectName("playercard")
        win.setAttribute(Qt.WA_StyledBackground)
        win.timeline.set_signs_below()
        self._head()
        self._controls(row)
        self._actions()
        self.known = RoundInfo(self._jump)
        self.known.hide()                    # until PlayerSplit has room for it
        lay.addWidget(self.known)
        self._box = self.borders.get(self._size())
        if self._box:
            win.timeline.set_view(self._box)
        self._part_show()
        self.set_facts(facts)
        self.volume_set(facts.get("volume", 100), keep=False)

    # ---- building
    def _sign(self, row, name, slot, tip, quiet=True):
        b = self.win._btn(row, "", slot, tip)
        b.setAccessibleName(tip)
        b.setProperty("bare", True)
        b.setProperty("quiet", quiet)
        set_glyph(b, name)
        self._signs.append(b)
        return b

    def _head(self):
        head = QHBoxLayout()
        head.setSpacing(6)
        self.title = ShortLine()
        self.title.setProperty("class", "big")
        self.sub = ShortLine()
        self.sub.setProperty("class", "dim")
        head.addWidget(self.title)
        head.addWidget(self.sub, 1)
        self.part = self._sign(head, "crop", self._part_clicked, _("Nur Spielbild"))
        self.part.setToolTip(_("Nur Spielbild: ohne die schwarzen Ränder der Aufnahme. Gilt nur für die Anzeige."))
        self.part.setCheckable(True)
        self.star = self._sign(head, "star", lambda: self.facts["on_keep"](), _("Behalten"))
        self.star.setCheckable(True)
        self.menu = self._sign(head, "more", lambda: self.facts["on_menu"](), _("Mehr"))
        self.close = self._sign(head, "close", self.win.on_close, _("Schliesst den Spieler."))
        self.lay.insertLayout(0, head)

    def _controls(self, row):
        w = self.win
        while row.count():
            row.takeAt(0)
        for b in (w.b_back5, w.b_fwd5, w.player_prev, w.player_next, w.player_close):
            b.hide()
        row.setSpacing(4)
        left, right = QWidget(), QWidget()       # as wide as each other: the play button stays in the middle
        for side in (left, right):
            side.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
        self._sides = left, right
        ll, rl = QHBoxLayout(left), QHBoxLayout(right)
        for x in (ll, rl):
            x.setContentsMargins(0, 0, 0, 0)
            x.setSpacing(4)
        ll.addWidget(w.pos_label)
        ll.addStretch()
        row.addWidget(left, 1)
        self.prev = self._sign(row, "to_start", lambda: w.on_step(-1), _("Die Kachel davor abspielen."))
        self.back = self._sign(row, "rewind", w.b_back5.click, w.b_back5.toolTip())
        w.play_btn.setMinimumWidth(0)
        w.play_btn.setText("")
        w.play_btn.setAccessibleName(_("Abspielen / Pause (Leertaste)"))
        on_zoom(w.play_btn, lambda z: w.play_btn.setFixedWidth(round(52 * z)))
        row.addWidget(w.play_btn)
        self.ahead = self._sign(row, "forward", w.b_fwd5.click, w.b_fwd5.toolTip())
        self.next = self._sign(row, "to_end", lambda: w.on_step(1), _("Die nächste Kachel abspielen."))
        row.addWidget(right, 1)
        rl.addStretch()
        self.mute = self._sign(rl, "volume", self._mute, _("Ton aus / an"))
        self.volume = guard_wheel(QSlider(Qt.Horizontal))
        self.volume.setRange(0, 100)
        self.volume.setFocusPolicy(Qt.NoFocus)
        self.volume.setAccessibleName(_("Lautstärke"))
        on_zoom(self.volume, lambda z: self._volume_width(round(50 * z), round(90 * z)))
        rl.addWidget(self.volume)
        self._apply = QTimer(w)              # the sound starts anew with another volume: once the slider rests
        self._apply.setSingleShot(True)
        self._apply.setInterval(200)
        self._apply.timeout.connect(self._volume_apply)
        self.volume.valueChanged.connect(self._volume_moved)
        self.playing(False)

    def _volume_width(self, least: int, most: int):
        self.volume.setMinimumWidth(least)
        self.volume.setMaximumWidth(most)

    def _actions(self):
        w = self.win
        acts = QHBoxLayout()
        acts.setSpacing(8)
        self.tube = QPushButton(_("YouTube"))
        self.tube.setFocusPolicy(Qt.NoFocus)
        self.tube.clicked.connect(lambda: self.facts["on_youtube"]())
        w.share_btn.setText(_("Clip teilen"))
        w.player_expand.setText(_("Editor"))
        self.acts = (w.share_btn, w.player_expand, self.tube)
        for b, sign in zip(self.acts, ("share", "scissors", "upload")):
            b.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            set_glyph(b, sign)
            acts.addWidget(b, 1)
        self.lay.insertLayout(self.lay.indexOf(w.strip), acts)

    # ---- what PlayerSplit asks
    def _size(self) -> tuple:
        return int(self.win.info.width or 0), int(self.win.info.height or 0)

    def aspect(self) -> float:
        w, h = self._size()
        if w <= 0 or h <= 0:
            return 16 / 9
        box = self._box if self._box and self.part_wanted else (0, 0, 1, 1)
        return w * box[2] / max(1.0, h * box[3])

    def _parts(self) -> list:
        """How high the rows of the player are that are there, without the picture, „Teilen“ and what stands below."""
        away = (self.win.preview, self.win.media, self.win.strip, self.known)
        items = [self.lay.itemAt(i) for i in range(self.lay.count())]
        high = [it.sizeHint().height() for it in items if it.widget() is None or not (it.widget() in away or it.widget().isHidden())]
        forget_items(self.lay)
        return high

    def chrome(self) -> int:
        """px of height around the picture. The frame of 2 px inside it (PreviewView.frame_rect) counts here."""
        for side, need in zip(self._sides, self._sides_need()):
            side.setMinimumWidth(need)
        for b in (*self._signs, *self.acts):     # the style of a bare sign says less than the sign needs; and in a small window
            b.setMinimumWidth(b.sizeHint().width())      # the longest of the three words takes room from the other two
        return self.TOP + self.BOTTOM + sum(high + self.SPACE for high in self._parts()) + 4

    def sides(self) -> int:
        return 2 * self.SIDE + 4

    def least_width(self) -> int:
        w = self.win
        half = max(self._sides_need())
        middle = w.play_btn.width() + sum(b.sizeHint().width() for b in (self.prev, self.back, self.ahead, self.next)) + 6 * 4
        acts = 3 * max(b.sizeHint().width() for b in self.acts) + 2 * 8
        return max(PIC_W, 2 * half + middle, acts) + 2 * self.SIDE

    def _sides_need(self) -> tuple:
        """px of the time and of the volume beside the playback buttons."""
        return self.win.pos_label.sizeHint().width(), self.mute.sizeHint().width() + 4 + self.volume.minimumWidth()

    def strip_height(self, width: int) -> int:
        """px „Teilen“ takes while it is open."""
        strip = self.win.strip
        if strip.isHidden():
            return 0
        inner = width - 2 * self.SIDE
        tall = strip.heightForWidth(inner) if strip.hasHeightForWidth() else -1
        return max(tall, strip.minimumSizeHint().height()) + self.SPACE

    def info_height(self, free: int) -> int:
        """px what is known of the round takes of the ``free`` ones under the player: all of them, so that another round moves
        nothing – or none, where there is too little room or nothing to say."""
        px = free - self.SPACE
        if px < INFO_LEAST * qt_theme.current_zoom() or self.known.is_empty():
            self.known.hide()
            return 0
        self.known.setFixedHeight(px)
        self.known.show()
        return px + self.SPACE

    def show_events(self):
        """The strip has read what happened in the round: the list names it."""
        strip = self.win.timeline
        if self.known.show_events(roundreport.video_lines(strip.game, strip.marks, (self.facts.get("info") or {}).get("role", ""))):
            self._changed()

    def _jump(self, t: float):
        self.win.show_at(max(0.0, t - roundreport.LEAD_S))

    def _changed(self):
        """The picture has another shape: PlayerSplit shares out anew."""
        self.win.updateGeometry()

    # ---- what the round is and can
    def set_facts(self, facts: dict):
        self.facts = facts
        self.title.setText(facts["title"])
        self.sub.setText(facts["sub"])
        self.star.setVisible(facts["keep"] is not None)       # a clip is never tidied away
        keep = bool(facts["keep"])
        self.star.setChecked(keep)
        tip = _("Nicht mehr behalten") if keep else _("Behalten")
        self.star.setToolTip(tip)
        self.star.setAccessibleName(tip)
        self.tube.setEnabled(bool(facts["can_youtube"]))
        self.tube.setToolTip(upload_why(facts))
        info = facts.get("info") or {}
        if self.known.show_facts(info.get("head", ""), info.get("rows") or ()):
            self._changed()
        self.show_events()                   # („Du“ or „Survivor 1“: the role decides)

    def playing(self, on: bool):
        set_glyph(self.win.play_btn, "pause" if on else "play", primary=True)

    # ---- only the game, without the recording's black borders
    def _content(self, box):
        size = self._size()
        old = self._box
        if box and old and all(abs(a - b) <= SAME_BOX for a, b in zip(box, old)):
            box = old                                  # the edges of two rounds differ by a pixel: nothing moves
        self._box = self.borders[size] = tuple(box) if box else None
        self.win.timeline.set_view(self._box)
        self._part_show()
        self._own_picture()
        if self._box != old:
            self._changed()

    def content_found(self, box):
        self._content(box)

    def content_none(self):
        """The whole strip is read, there are no borders."""
        self._content(None)

    def _part_show(self):
        on = bool(self._box) and self.part_wanted
        self.part.setVisible(bool(self._box))
        self.part.setChecked(on)
        view = self.win.preview
        view.crop, view.zoom_crop = (tuple(self._box), True) if on else (None, False)
        view.update()

    def only_part(self) -> bool:
        return bool(self._box) and self.part_wanted

    def _part_clicked(self):
        self.part_wanted = self.part.isChecked()
        self.win._setting("player_part", self.part_wanted)
        self._part_show()
        self._own_picture()
        self._changed()

    def _own_picture(self):
        """QtMultimedia shows the whole picture only: with the game alone the player's own view takes over where it is."""
        w = self.win
        if not self.only_part() or w.media is None or w.media.isHidden():
            return
        if w.playing:
            back = w._play_to
            w._stop_player()
            w._play_to = back
            w.toggle_play()                      # … not through QtMultimedia any more (ClipWindow._media_ok)
        w.media.hide()
        w.preview.show()

    # ---- volume
    def volume_set(self, value, keep=True):
        self._loud = value = max(0, min(100, int(value)))
        self.volume.blockSignals(True)
        self.volume.setValue(value)
        self.volume.blockSignals(False)
        self.win._volume = value / 100.0
        self._volume_look()
        if keep:
            self._volume_moved(value)

    def _volume_look(self):
        v = self.volume.value()
        set_glyph(self.mute, "volume" if v else "mute")
        self.volume.setToolTip(_("Lautstärke: {n} %", n=v))

    def _volume_moved(self, v):
        if v:
            self._loud = v
        self._volume_look()
        self._apply.start()

    def _mute(self):
        self.volume.setValue(0 if self.volume.value() else self._loud or 100)

    def _volume_apply(self):
        w, v = self.win, self.volume.value()
        if w._closed:
            return
        w._setting("player_volume", v)
        if w._volume == v / 100.0:
            return
        w._volume = v / 100.0
        if w.playing:
            back = w._play_to
            w._stop_player()
            w._play_to = back
            w.toggle_play()
