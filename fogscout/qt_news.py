"""FSC-0122: "Was ist neu" – what a release brought, once after the update and any time under "Hilfe": the program's sign and the
release's headline, up to four tiles with a button that leads there, the rest in short lines. "Frühere Versionen" shows the
ones before in the same place. Built like the introduction (qt_tour): a child of the window's content, nothing below it can
be clicked meanwhile; the notes come from whatsnew. When it opens and what a tile's button does is App's (app_tour)."""
from __future__ import annotations

import time

from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtGui import QAccessible, QAccessibleAnnouncementEvent, QColor, QPainter
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget

from . import icon, qt_icons, qt_theme, whatsnew
from .i18n import _
from .qt_common import _label, pixmap_from_pil
from .qt_layouts import FlowRow
from .qt_palette import DIM

WIDTH, MARGIN = 860, 24            # px at 100 %: the card's width, the least room around it
TWO_FROM = 640                     # … from this width on two tiles stand side by side
LOW = 560                          # … in a lower window the head is small
PAD = 7                            # what a tile's button has left of its word (its edge and padding in qt_theme)
SETTLE_S = 0.5                     # it came by itself: a click meant for what was there is not for it


class NewsLayer(QWidget):
    """Over the whole content of the window ``win``. ``post``: ("news", place or "") when the user closed it – ``place`` = the
    tile whose button it was (whatsnew.PLACES)."""

    WIDE = WIDTH

    def __init__(self, win, parent, post):
        super().__init__(parent)
        self.setObjectName("news")
        self._win, self._post = win, post
        self.release = None                   # whatsnew.Release while it is open
        self._earlier = lambda: []            # -> the versions before it, asked for when they are to be shown
        self._list = False                    # … which they are now
        self._return_to, self._since = None, 0.0
        self.card = self.head = self.foot = self.scroll = None
        self._grids = []                      # (grid, its widgets): side by side or below each other
        parent.installEventFilter(self)
        self.hide()

    # ------------------------------------------------------------------ open, close
    def open(self, release, earlier):
        self.release, self._earlier, self._list = release, earlier, False
        self._return_to, self._since = self._win.focusWidget(), time.monotonic()
        self._build()
        self.show()
        self.raise_()
        self._place()
        self.go.setFocus(Qt.OtherFocusReason)
        if QAccessible.isActive():
            QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(self.card, f"{self.kicker.text()}. {release.headline}"))

    def close_news(self, stay: bool = False):
        """Without an answer: DBD starts … ``stay``: the focus belongs to whoever closed it."""
        if self.release is None:
            return
        self.release, back = None, self._return_to
        self._return_to = None
        self.hide()
        now = self._win.focusWidget()
        try:
            if back is not None and not stay and back.isVisible() and back.isEnabled():
                back.setFocus(Qt.OtherFocusReason)
                return
        except RuntimeError:                  # the widget is gone meanwhile
            pass
        if now is not None:                   # where Qt put it when the layer went: nobody chose that
            now.clearFocus()

    def leave(self):
        """Another page, the search or the setup is opened by a key: it was seen."""
        if self.release is not None:
            self.close_news(stay=True)
            self._post("news", "")

    def _answer(self, place: str = ""):
        if self.release is not None and time.monotonic() - self._since >= SETTLE_S:
            self.close_news(stay=bool(place))
            self._post("news", place)

    # ------------------------------------------------------------------ what is on the card
    def _build(self):
        old, z = self.card, qt_theme.current_zoom()
        self.card, self._grids = QFrame(self), []
        self.card.setObjectName("newscard")
        whole = QVBoxLayout(self.card)
        whole.setContentsMargins(0, 0, 0, 0)
        whole.setSpacing(0)
        self.head, self.scroll, self.foot = self._head(z), QScrollArea(), self._foot(z)
        self.scroll.setObjectName("tourscroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setMinimumHeight(1)                       # with little in it: else Qt keeps some 75 px for it and squeezes the head
        self.scroll.setFrameShape(QFrame.NoFrame)
        self.scroll.setFocusPolicy(Qt.NoFocus)                # the keys come here anyway (keyPressEvent)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll.setWidget(self._versions(z) if self._list else self._news(z))
        for w, share in ((self.head, 0), (self.scroll, 1), (self.foot, 0)):
            whole.addWidget(w, share)
        for b in self.card.findChildren(QPushButton):
            b.installEventFilter(self)                        # up and down (eventFilter)
        self.card.setAccessibleName(self.title.text())
        self.card.show()
        if old is not None:
            old.hide()
            old.deleteLater()

    def _sign(self, side: int, ratio: float):
        return pixmap_from_pil(icon.draw(max(16, round(side * ratio))), side, ratio)

    def _titles(self) -> tuple:
        """(the line above, the headline)."""
        return _("Fog Scout {version} ist installiert", version=self.release.version), \
            _("Frühere Versionen") if self._list else self.release.headline

    def _head(self, z) -> QWidget:
        head, low = QFrame(), self.parent().height() < LOW * z
        head.setObjectName("newshead")
        lay = QHBoxLayout(head)
        lay.setContentsMargins(*(round(v * z) for v in ((18, 12, 18, 12) if low else (24, 20, 24, 20))))
        lay.setSpacing(round(16 * z))
        sign, side = QLabel(), round((36 if low else 54) * z)
        ratio = self.devicePixelRatioF() or 1.0
        sign.setPixmap(self._sign(side, ratio))
        words = QVBoxLayout()
        words.setSpacing(1)
        above, headline = self._titles()
        self.kicker = _label(above, wrap=True)
        self.kicker.setObjectName("newskicker")
        self.title = _label(headline, "h1", wrap=True)
        self.title.setObjectName("newstitle")
        for w in (self.kicker, self.title):
            words.addWidget(w)
        lay.addWidget(sign, 0, Qt.AlignVCenter)
        lay.addLayout(words, 1)
        return head

    def _body(self, z) -> tuple:
        body = QWidget()
        lay = QVBoxLayout(body)
        lay.setContentsMargins(*(round(v * z) for v in (24, 18, 24, 10)))
        lay.setSpacing(round(12 * z))
        return body, lay

    def _news(self, z) -> QWidget:
        body, lay = self._body(z)
        lay.addLayout(self._grid([self._tile(t, z) for t in self.release.tiles], round(12 * z), round(12 * z)))
        if self.release.rest:
            if self.release.tiles:
                more = _label(_("Ausserdem"))
                more.setObjectName("newsname")
                lay.addSpacing(round(2 * z))
                lay.addWidget(more)
            lay.addLayout(self._grid([self._line(words, z) for words in self.release.rest], round(24 * z), round(7 * z)))
        lay.addStretch(1)
        return body

    def _grid(self, widgets, across, down) -> QGridLayout:
        grid = QGridLayout()
        grid.setHorizontalSpacing(across)
        grid.setVerticalSpacing(down)
        self._grids.append((grid, widgets))
        for i, w in enumerate(widgets):
            grid.addWidget(w, i, 0)
        return grid

    def _tile(self, tile, z) -> QWidget:
        sign, button = whatsnew.PLACES[tile.place]
        box, c = QFrame(), qt_theme.colours(qt_theme.current_dark())
        box.setObjectName("newstile")
        lay = QHBoxLayout(box)
        lay.setContentsMargins(*(round(v * z) for v in (14, 14, 14, 10)))
        lay.setSpacing(round(12 * z) - PAD)
        spot, side = QLabel(), round(38 * z)
        spot.setObjectName("newssign")
        spot.setFixedSize(side, side)
        spot.setAlignment(Qt.AlignCenter)
        spot.setStyleSheet(f"border-radius: {side // 2}px;")      # a circle at every text size
        spot.setPixmap(qt_icons.pixmap(sign, c["accent"], qt_theme.icon_px(qt_theme.ICON["l"]), self.devicePixelRatioF() or 1.0))
        words = QVBoxLayout()
        words.setSpacing(round(3 * z))
        name, text, go = _label(tile.title, wrap=True), _label(tile.text, "dim", wrap=True), QPushButton(_(button) + "  ›")
        name.setObjectName("newsname")
        for w in (name, text):
            w.setContentsMargins(PAD, 0, 0, 0)
        if not self._win.place_there(tile.place):                 # FSC-0081: "Minimal" has no such page
            go = _label(_("Nur bei „Alles“"), "dim", wrap=True)
            go.setObjectName("newsonly")
            go.setContentsMargins(PAD, round(4 * z), 0, round(5 * z))
            for w in (name, text, go):
                words.addWidget(w)
            words.insertStretch(2, 1)
            lay.addWidget(spot, 0, Qt.AlignTop)
            lay.addLayout(words, 1)
            return box
        go.setObjectName("newsgo")
        go.setCursor(Qt.PointingHandCursor)
        go.setAccessibleName(f"{_(button)}: {tile.title}")
        go.setAccessibleDescription(tile.text)
        go.clicked.connect(lambda _c=False: self._answer(tile.place))
        words.addWidget(name)
        words.addWidget(text)
        words.addStretch(1)
        words.addWidget(go, 0, Qt.AlignLeft)
        lay.addWidget(spot, 0, Qt.AlignTop)
        lay.addLayout(words, 1)
        return box

    def _line(self, words, z, sign="check") -> QWidget:
        box, c, side = QWidget(), qt_theme.colours(qt_theme.current_dark()), qt_theme.icon_px(qt_theme.ICON["s"])
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(round(9 * z))
        mark, text = QLabel(), _label(words, "dim", wrap=True)
        mark.setPixmap(qt_icons.pixmap(sign, c["ok"], side, self.devicePixelRatioF() or 1.0))
        mark.setContentsMargins(0, round(2 * z), 0, 0)
        lay.addWidget(mark, 0, Qt.AlignTop)
        lay.addWidget(text, 1, Qt.AlignTop)
        return box

    def _versions(self, z) -> QWidget:
        body, lay = self._body(z)
        lay.setSpacing(round(4 * z))
        for version, title, detail in self._earlier():
            head = _label(f"{version} – {title}", wrap=True)
            head.setObjectName("newsname")
            lay.addWidget(head)
            for line in detail.splitlines():
                lay.addWidget(self._line(line[2:], z) if line.startswith("• ") else _label(line, "dim", wrap=True))
            lay.addSpacing(round(12 * z))
        lay.addStretch(1)
        return body

    def _foot(self, z) -> QWidget:
        foot = QFrame()
        foot.setObjectName("newsfoot")
        lay = QHBoxLayout(foot)
        lay.setContentsMargins(*(round(v * z) for v in (24, 12, 24, 16)))
        lay.setSpacing(round(12 * z))
        self.later = _label(_("Später findest du das unter „Hilfe“."), "dim")
        self.older = QPushButton(_("Zurück") if self._list else _("Frühere Versionen"))
        self.older.clicked.connect(lambda _c=False: self._turn())
        self.go = QPushButton(_("Los geht’s"))
        self.go.setObjectName("primary")
        self.go.clicked.connect(lambda _c=False: self._answer())
        buttons = QWidget()
        row = FlowRow(buttons, spacing=round(8 * z))
        for b in (self.older, self.go):
            row.addWidget(b)
        row.right = 2
        lay.addWidget(self.later)
        lay.addWidget(buttons, 1)
        return foot

    def _turn(self):
        """"Frühere Versionen" and back."""
        self._list = not self._list
        self._build()
        self._place()
        self.older.setFocus(Qt.OtherFocusReason)

    # ------------------------------------------------------------------ its place
    def look_changed(self):
        """Another theme or text size (MainWindow.apply_theme)."""
        if self.release is not None:
            focus = self._win.focusWidget() is self.older
            self._build()
            self._place()
            (self.older if focus else self.go).setFocus(Qt.OtherFocusReason)

    def _place(self):
        """In the middle of the window, as high as its words need; what does not fit scrolls."""
        if self.release is None:
            return
        self.setGeometry(self.parent().rect())
        z = qt_theme.current_zoom()
        m = round(MARGIN * z) if self.width() >= TWO_FROM * z and self.height() >= LOW * z else 10
        w, most = min(round(self.WIDE * z), self.width() - 2 * m), self.height() - 2 * m
        two = w >= TWO_FROM * z
        for grid, widgets in self._grids:
            for i, box in enumerate(widgets):
                grid.addWidget(box, i // 2 if two else i, i % 2 if two else 0)
            grid.setColumnStretch(0, 1)
            grid.setColumnStretch(1, 1 if two else 0)
        for part in self.card.findChildren(QWidget):
            part.ensurePolished()
        self.later.setVisible(two)
        high = 2
        for part in (self.head, self.scroll.widget(), self.foot):
            part.layout().invalidate()
            high += part.layout().totalHeightForWidth(w - 2) if part.layout().hasHeightForWidth() else part.sizeHint().height()
        high = min(high, most)
        self.card.setGeometry((self.width() - w) // 2, (self.height() - high) // 2, w, high)

    def eventFilter(self, obj, e):
        if e.type() == QEvent.KeyPress and obj is not self.parent() and e.key() in (Qt.Key_Up, Qt.Key_Down):
            self.keyPressEvent(e)             # a button would take them for "the button above", "… below"
            return True
        if e.type() == QEvent.Resize and obj is self.parent() and self.release is not None:
            self._place()
        return False

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, DIM[qt_theme.current_dark()]))
        p.end()

    # ------------------------------------------------------------------ mouse and keys stay in it
    def mousePressEvent(self, e):
        e.accept()

    mouseReleaseEvent = mouseDoubleClickEvent = wheelEvent = mousePressEvent

    def _stops(self) -> list:
        """Tab goes round in these: the main button first, as it has the focus."""
        tiles = [b for b in self.card.findChildren(QPushButton, "newsgo") if b.isVisible()]
        return [self.go, *tiles, self.older]

    def focusNextPrevChild(self, forward: bool) -> bool:
        stops, now = self._stops(), self._win.focusWidget()
        at = stops.index(now) if now in stops else -1 if forward else 1
        w = stops[(at + (1 if forward else -1)) % len(stops)]
        w.setFocus(Qt.TabFocusReason if forward else Qt.BacktabFocusReason)
        if self.scroll.isAncestorOf(w):
            tile = w.parentWidget()
            self.scroll.ensureVisible(0, tile.mapTo(self.scroll.widget(), QPoint(0, tile.height())).y(), 0, 8)
            self.scroll.ensureVisible(0, tile.mapTo(self.scroll.widget(), QPoint(0, 0)).y(), 0, 8)
        return True

    def keyPressEvent(self, e):
        bar, key, now = self.scroll.verticalScrollBar(), e.key(), self._win.focusWidget()
        moves = {Qt.Key_Down: bar.singleStep() * 3, Qt.Key_Up: -bar.singleStep() * 3, Qt.Key_PageDown: bar.pageStep(),
                 Qt.Key_PageUp: -bar.pageStep(), Qt.Key_Home: -bar.maximum(), Qt.Key_End: bar.maximum()}
        if key == Qt.Key_Escape:
            self._turn() if self._list else self._answer()
        elif key in (Qt.Key_Return, Qt.Key_Enter) and now in self._stops():
            now.click()
        elif key in moves:
            bar.setValue(bar.value() + moves[key])
        else:
            super().keyPressEvent(e)
