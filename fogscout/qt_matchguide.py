"""FSC-0095: the guide for the official match data (matchguide): one step at a time with a drawn picture, what to do, its
buttons and, always in sight, back and on. FSC-0124: a card over the darkened page of the main window, built like "Was ist neu"
(qt_news), not a window of its own any more. It stays while the user is in the browser; what a click does is the App's
(``post("mguide", (what, value))``). Nothing moves in it and no timer runs."""
from __future__ import annotations

import re

from PySide6.QtCore import QEvent, QPointF, QRectF, Qt
from PySide6.QtGui import QAccessible, QAccessibleAnnouncementEvent, QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton, QScrollArea, QVBoxLayout, QWidget

from . import matchguide, qt_icons, qt_theme
from .i18n import N_, _
from .qt_common import _label, on_zoom, set_glyph
from .qt_layouts import FlowRow
from .qt_palette import DIM

PIC_W, PIC_H = 340, 130           # px at 100 %: the picture of a step
WIDTH, HEIGHT, MARGIN = 660, 660, 24      # px at 100 %: the card (higher only where the words need it), the least room around it
NARROW, LOW = 640, 560            # … a smaller window: the card fills it, with small margins
COPY_TIP = N_("Kopiert die Adresse in die Zwischenablage.")


class Progress(QWidget):
    """Where one is in the guide: a short line per step. It never says that a step is done (matchguide)."""

    def __init__(self):
        super().__init__()
        self.at = 0
        on_zoom(self, lambda z: self.setFixedHeight(max(3, round(4 * z))))

    def show_step(self, at: int):
        if at != self.at:
            self.at = at
            self.update()

    def paintEvent(self, _e):
        c, n, gap = qt_theme.colours(qt_theme.current_dark()), len(matchguide.STEPS), 6
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        w, r = (self.width() - gap * (n - 1)) / n, self.height() / 2
        for i in range(n):
            p.setBrush(QColor(c["accent"] if i <= self.at else c["border"]))
            p.drawRoundedRect(QRectF(i * (w + gap), 0, w, self.height()), r, r)
        p.end()


class Picture(QWidget):
    """The picture of a step, in the theme's colours and without words (the only one that changes: the folder, once the
    file was read)."""

    def __init__(self):
        super().__init__()
        self.step, self.done = matchguide.STEPS[0], False
        on_zoom(self, lambda z: self.setFixedHeight(round(PIC_H * z)))

    def show_step(self, step: str, done: bool):
        if (step, done) != (self.step, self.done):
            self.step, self.done = step, done
            self.update()

    def paintEvent(self, _e):
        c = qt_theme.colours(qt_theme.current_dark())
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        s = min(self.width() / PIC_W, self.height() / PIC_H)
        p.translate((self.width() - PIC_W * s) / 2, (self.height() - PIC_H * s) / 2)
        p.scale(s, s)
        getattr(self, "_" + self.step)(p, c)
        p.end()

    # ---- parts
    def _glyph(self, p, name, colour, x, y, size):
        ratio = self.devicePixelRatioF() * p.worldTransform().m11()
        p.drawPixmap(QRectF(x, y, size, size), qt_icons.pixmap(name, colour, size, ratio), QRectF())

    @staticmethod
    def _window(p, c, x, y, w, h, strong=True):
        """A browser window: its bar with the address, the page below."""
        p.setPen(QPen(QColor(c["dim"] if strong else c["border"]), 1.4))
        p.setBrush(QColor(c["field"]))
        p.drawRoundedRect(QRectF(x, y, w, h), 6, 6)
        p.drawLine(QPointF(x, y + 18), QPointF(x + w, y + 18))
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["dim"]))
        for i in range(3):
            p.drawEllipse(QPointF(x + 10 + i * 8, y + 9), 2, 2)
        p.setBrush(QColor(c["border"]))
        p.drawRoundedRect(QRectF(x + 36, y + 5, w - 46, 8), 4, 4)

    @staticmethod
    def _lines(p, c, x, y, widths, gap=10):
        p.setPen(QPen(QColor(c["border"]), 4, Qt.SolidLine, Qt.RoundCap))
        for i, w in enumerate(widths):
            p.drawLine(QPointF(x, y + i * gap), QPointF(x + w, y + i * gap))

    @staticmethod
    def _bars(p, c, x, y, heights, colour="dim"):
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c[colour]))
        for i, h in enumerate(heights):
            p.drawRoundedRect(QRectF(x + i * 14, y - h, 9, h), 2, 2)

    @staticmethod
    def _arrow(p, c, x0, x1, y):
        p.setPen(QPen(QColor(c["fg"]), 2.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawLine(QPointF(x0, y), QPointF(x1, y))
        p.drawPolyline([QPointF(x1 - 7, y - 6), QPointF(x1, y), QPointF(x1 - 7, y + 6)])

    @staticmethod
    def _piece(p, c, x, y, size):
        """A piece of a puzzle: the browsers' sign for an extension."""
        path = QPainterPath()
        path.addRoundedRect(QRectF(x, y + size * .22, size * .78, size * .78), 4, 4)
        for cx, cy in ((x + size * .39, y + size * .2), (x + size * .8, y + size * .61)):
            knob = QPainterPath()
            knob.addEllipse(QPointF(cx, cy), size * .16, size * .16)
            path = path.united(knob)
        p.setPen(QPen(QColor(c["fg"]), 2))
        p.setBrush(QColor(c["btn_hover"]))
        p.drawPath(path)

    # ---- one per step
    def _why(self, p, c):
        self._window(p, c, 10, 18, 126, 94)
        self._bars(p, c, 40, 96, (18, 34, 26, 44, 30))
        self._arrow(p, c, 150, 188, 65)
        p.setPen(QPen(QColor(c["dim"]), 1.4))
        p.setBrush(QColor(c["card"]))
        p.drawRoundedRect(QRectF(204, 18, 126, 94), 8, 8)
        self._lines(p, c, 220, 36, (60, 40))
        self._bars(p, c, 222, 100, (20, 30, 24, 40, 34, 46), "fg")

    def _browser(self, p, c):
        self._window(p, c, 20, 34, 120, 78, strong=False)
        self._window(p, c, 200, 34, 120, 78, strong=False)
        self._window(p, c, 100, 14, 140, 96)
        self._lines(p, c, 118, 50, (70, 96, 52, 84))
        self._glyph(p, "pointer", c["fg"], 196, 74, 32)

    def _switch(self, p, c):
        self._window(p, c, 50, 8, 240, 114)
        self._piece(p, c, 72, 50, 38)
        self._lines(p, c, 126, 62, (52, 36), 14)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["accent"]))                      # like the program's own switches when they are on
        p.drawRoundedRect(QRectF(196, 48, 76, 38), 19, 19)
        p.setBrush(QColor(c["on_accent"]))
        p.drawEllipse(QPointF(253, 67), 14, 14)
        self._glyph(p, "pointer", c["fg"], 252, 74, 34)

    def _script(self, p, c):
        self._window(p, c, 50, 8, 240, 114)
        self._lines(p, c, 68, 46, (72, 48, 80, 40, 66, 54), 12)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["accent"]))                      # the one button of that page
        p.drawRoundedRect(QRectF(176, 52, 92, 34), 6, 6)
        p.setPen(QPen(QColor(c["on_accent"]), 4, Qt.SolidLine, Qt.RoundCap))
        p.drawLine(QPointF(198, 69), QPointF(246, 69))
        self._glyph(p, "pointer", c["fg"], 244, 72, 34)

    def _login(self, p, c):
        self._window(p, c, 60, 10, 220, 110)
        p.setPen(QPen(QColor(c["fg"]), 2))
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(114, 60), 11, 11)
        p.drawArc(QRectF(92, 78, 44, 44), 0, 180 * 16)
        self._bars(p, c, 172, 104, (22, 40, 30, 54, 38, 46))

    def _wait(self, p, c):
        colour = c["ok"] if self.done else c["fg"]
        p.setPen(QPen(QColor(colour), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.setBrush(QColor(c["field"]))
        p.drawPolygon([QPointF(*at) for at in ((115, 20), (150, 20), (161, 32), (225, 32), (225, 110), (115, 110))])
        self._glyph(p, "check" if self.done else "timer", colour, 150, 51, 40)


class MatchGuideLayer(QWidget):
    """Over the whole content of the window ``win`` (its child ``parent``); made when it is opened, gone when it is closed."""

    def __init__(self, win, parent, post):
        super().__init__(parent)
        self.setObjectName("matchguide")
        self._win, self._post = win, post
        self._open = True
        self._return_to = win.focusWidget()
        self._shown = None                    # what the page was built from
        self._last = False
        self.acts = {}                        # (what, value) -> its button on the page
        self.card = QFrame(self)
        self.card.setObjectName("newscard")
        self.card.setAccessibleName(_("Match-Daten einrichten"))
        lay = QVBoxLayout(self.card)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self._head()
        self.middle = QWidget()
        self._mid = QVBoxLayout(self.middle)
        self.pic = Picture()
        self.area = QScrollArea()
        self.area.setObjectName("tourscroll")
        self.area.setWidgetResizable(True)
        self.area.setFrameShape(QScrollArea.NoFrame)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setFocusPolicy(Qt.NoFocus)          # the keys come here anyway (keyPressEvent)
        self._mid.addWidget(self.pic)
        self._mid.addWidget(self.area, 1)
        self._foot()
        for w, share in ((self.head, 0), (self.middle, 1), (self.foot, 0)):
            lay.addWidget(w, share)
        parent.installEventFilter(self)

    def _head(self):
        self.head = QFrame()
        self.head.setObjectName("newshead")
        self._head_lay = whole = QVBoxLayout(self.head)
        row = QHBoxLayout()
        row.setSpacing(12)
        self.kicker = _label(_("Match-Daten einrichten"), wrap=True)
        self.kicker.setObjectName("newskicker")
        self.count = _label(cls="dim")
        self.close_btn = self._button("", self.leave, _("Schliesst die Anleitung. Sie merkt sich, wo du bist."))
        self.close_btn.setAccessibleName(_("Schliessen"))
        self.close_btn.setProperty("bare", True)
        self.close_btn.setProperty("quiet", True)
        set_glyph(self.close_btn, "close")
        row.addWidget(self.kicker, 1)
        row.addWidget(self.count)
        row.addWidget(self.close_btn)
        self.title = _label(cls="h1", wrap=True)
        self.title.setObjectName("newstitle")
        self.progress = Progress()
        whole.addLayout(row)
        whole.addWidget(self.title)
        whole.addWidget(self.progress)

    def _foot(self):
        self.foot = QFrame()
        self.foot.setObjectName("newsfoot")
        self._foot_lay = row = QHBoxLayout(self.foot)
        self.back = self._button(_("Zurück"), lambda: self._post("mguide", ("back", None)), _("Einen Schritt zurück."))
        self.on = self._button("", self._go_on, "")
        self.on.setObjectName("primary")
        row.addWidget(self.back)
        row.addStretch(1)
        row.addWidget(self.on)

    @staticmethod
    def _button(text, click, tip):
        b = QPushButton(text)
        b.setAutoDefault(False)               # Enter goes on, wherever the focus is (keyPressEvent)
        b.setToolTip(tip)
        b.clicked.connect(lambda _on=False: click())
        return b

    def _go_on(self):
        if self._last:
            self.leave()
        else:
            self._post("mguide", ("on", None))

    # ---- open and closed
    def open(self):
        self.show()
        self.raise_()
        self._place()
        self._take_focus(self.on if self.on.isEnabled() else self.back)

    def is_open(self) -> bool:
        return self._open

    def leave(self):
        """Esc, the cross, „Schliessen“ – or another page, the search or the setup is opened: the App keeps the step."""
        if self._open:
            self.shut()
            self._post("mguide", ("close", None))

    def shut(self):
        """Away, and the focus back to where it was."""
        if not self._open:
            return
        self._open = False
        self.parent().removeEventFilter(self)
        self.hide()
        try:
            if self._return_to is not None and self._return_to.isVisible() and self._return_to.isEnabled():
                self._return_to.setFocus(Qt.OtherFocusReason)
                return
        except RuntimeError:                  # the widget is gone meanwhile
            pass
        now = self._win.focusWidget()
        if now is not None:                   # where Qt put it when the layer went: nobody chose that
            now.clearFocus()

    def _take_focus(self, w):
        w.setFocus(Qt.OtherFocusReason)

    def _keep_focus(self):
        """A button that had the focus is gone or cannot be pressed any more: the keys still belong to the guide."""
        now = self._win.focusWidget()
        if self._open and self.isVisible() and (now is None or not self.isAncestorOf(now) or not now.isEnabled()):
            self._take_focus(self.on if self.on.isEnabled() else self.back if self.back.isEnabled() else self.close_btn)

    # ---- its place
    def look_changed(self):
        """Another theme or text size (MainWindow.apply_theme)."""
        self._place()

    def _place(self):
        """In the middle of the window, one height for every step – higher only where the words need it. They come first: the
        picture is there only while all of them fit under it, and what does not fit even then scrolls."""
        if not self._open:
            return
        self.setGeometry(self.parent().rect())
        z, page = qt_theme.current_zoom(), self.area.widget()
        small = self.width() < NARROW * z or self.height() < LOW * z
        m, side = 10 if small else round(MARGIN * z), round((16 if small else 24) * z)
        self._head_lay.setContentsMargins(side, round((8 if small else 16) * z), side, round((8 if small else 14) * z))
        self._head_lay.setSpacing(round((4 if small else 8) * z))
        self._mid.setContentsMargins(side, round((8 if small else 16) * z), side - 8, round((6 if small else 10) * z))
        self._mid.setSpacing(round(12 * z))
        self._foot_lay.setContentsMargins(side, round((8 if small else 12) * z), side, round((8 if small else 14) * z))
        w, most = min(round(WIDTH * z), self.width() - 2 * m), self.height() - 2 * m
        for part in self.card.findChildren(QWidget):
            part.ensurePolished()
        need = 2 + self._mid.contentsMargins().top() + self._mid.contentsMargins().bottom()
        for part in (self.head, self.foot):
            part.layout().invalidate()
            need += part.layout().totalHeightForWidth(w - 2) if part.layout().hasHeightForWidth() else part.sizeHint().height()
        if page is not None:
            page.layout().invalidate()
            inner = w - 2 - self._mid.contentsMargins().left() - self._mid.contentsMargins().right()
            need += page.layout().totalHeightForWidth(inner)
        whole = need + self.pic.height() + self._mid.spacing()
        self.pic.setVisible(whole <= most)
        # (the bar takes room itself: left to Qt it came, the words wrapped anew, and then it was needed)
        self.area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff if need <= most else Qt.ScrollBarAsNeeded)
        high = most if small else min(most, max(round(HEIGHT * z), whole if whole <= most else need))
        self.card.setGeometry((self.width() - w) // 2, (self.height() - high) // 2, w, high)

    def eventFilter(self, obj, e):
        if e.type() == QEvent.Resize and obj is self.parent():
            self._place()
        elif e.type() == QEvent.KeyPress and obj is not self.parent() and e.key() in (Qt.Key_Up, Qt.Key_Down) and \
                self.area.verticalScrollBar().maximum() > 0:
            self.keyPressEvent(e)             # a button would take them for "the button above", "… below"
            return True
        return False

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(0, 0, 0, DIM[qt_theme.current_dark()]))
        p.end()

    # ---- mouse and keys stay in it
    def mousePressEvent(self, e):
        e.accept()

    mouseReleaseEvent = mouseDoubleClickEvent = wheelEvent = mousePressEvent

    def _stops(self) -> list:
        """Tab goes round in these, as they stand from top to bottom; the cross comes last."""
        return [b for b in (*self.acts.values(), self.back, self.on, self.close_btn) if b.isEnabled() and not b.isHidden()]

    def focusNextPrevChild(self, forward: bool) -> bool:
        stops, now = self._stops(), self._win.focusWidget()
        at = stops.index(now) if now in stops else -1 if forward else 0
        w = stops[(at + (1 if forward else -1)) % len(stops)]
        w.setFocus(Qt.TabFocusReason if forward else Qt.BacktabFocusReason)
        if self.area.isAncestorOf(w):
            self.area.ensureWidgetVisible(w, 0, 8)
        return True

    def keyPressEvent(self, e):
        bar, key = self.area.verticalScrollBar(), e.key()
        moves = {Qt.Key_Down: bar.singleStep() * 3, Qt.Key_Up: -bar.singleStep() * 3, Qt.Key_PageDown: bar.pageStep(),
                 Qt.Key_PageUp: -bar.pageStep(), Qt.Key_Home: -bar.maximum(), Qt.Key_End: bar.maximum()}
        if key == Qt.Key_Escape:
            self.leave()
        elif key in (Qt.Key_Return, Qt.Key_Enter):
            (self.close_btn if self._win.focusWidget() is self.close_btn else self.on).click()
        elif key in moves:
            bar.setValue(bar.value() + moves[key])
        else:
            super().keyPressEvent(e)

    # ---- the page
    def show_guide(self, g, playing: bool, folder: str, problem: str, own_folder: bool):
        """Called on every beat; built anew only when something on it changed."""
        helps = g.help_due() or (g.waits() and bool(problem))
        words = (matchguide.title(g), matchguide.lead(g), tuple(matchguide.points(g)), tuple(matchguide.news(g, playing)),
                 tuple(matchguide.help_points(folder, problem)) if helps else ())
        key = (g.step, g.browser, playing, own_folder, words)
        if key == self._shown:
            return
        moved = self._shown is None or self._shown[0] != g.step
        self._shown = key
        self.count.setText(_("Schritt {n} von {total}", n=g.index + 1, total=len(matchguide.STEPS)))
        self.title.setText(words[0])
        self.progress.show_step(g.index)
        self.pic.show_step(g.step, g.result is not None)
        self.back.setEnabled(g.index > 0)
        self._last = g.step == matchguide.STEPS[-1]
        self.on.setText(_("Schliessen") if self._last else _("Weiter"))
        self.on.setToolTip(_("Schliesst die Anleitung. Sie merkt sich, wo du bist.") if self._last else
                           _("Zum nächsten Schritt.") if g.can_go_on() else _(matchguide.CHOOSE))
        self.on.setEnabled(self._last or g.can_go_on())
        focus = next((k for k, b in self.acts.items() if b is self._win.focusWidget()), None)
        at = self.area.verticalScrollBar().value()
        self.area.setWidget(self._page(g, playing, words[1:], helps, own_folder))      # the old one is deleted by Qt
        if self.isVisible():
            if focus in self.acts and self.acts[focus].isEnabled():
                self._take_focus(self.acts[focus])
            elif moved:
                self._take_focus(self.on if self.on.isEnabled() else self.back)
            self._keep_focus()
        self._place()
        self.area.verticalScrollBar().setValue(0 if moved else at)
        if moved and self.isVisible() and QAccessible.isActive():
            QAccessible.updateAccessibility(QAccessibleAnnouncementEvent(self.card, f"{self.count.text()}. {words[0]}"))

    def _page(self, g, playing, words, helps, own_folder):
        lead, points, news, help_ = words
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 8, 0)
        lay.setSpacing(8)
        if g.step == "wait":                  # what became of it, before anything else
            for level, text in news:
                self._said(lay, level, text)
        if lead:
            lay.addWidget(_label(lead, "note" if g.step == "switch" else None, True))
        self.acts = {}
        if g.step == "browser":
            self._row(lay, self._browsers(g), playing)
            if g.browser:
                lay.addSpacing(6)
                lay.addWidget(_label(_(matchguide.ADD[0]), "h2", True))
                lay.addWidget(_label(_(matchguide.ADD[1]), None, True))
        for i, text in enumerate(points, 1):
            self._point(lay, f"{i}." if g.step != "why" else "•", text)
        self._row(lay, self._offers(g), playing)
        for level, text in news if g.step != "wait" else ():
            self._said(lay, level, text)
        if helps:
            lay.addSpacing(6)
            lay.addWidget(_label(_("Es kommt nichts an?"), "h2", True))
            n = 0
            for level, text in help_:
                if level:
                    self._said(lay, level, text)
                else:
                    n += 1
                    self._point(lay, f"{n}.", text)
            offers = [(("step", "switch"), _("Schalter zeigen"), "", _("Zurück zu Schritt 3.")),
                      (("open", "resave"), _("Alle Matches neu speichern"), "external",
                       _("Öffnet die Stats-Seite. Das Skript speichert ihre letzten 30 Matches noch einmal.")),
                      (("folder", None), _("Ordner wählen …"), "folder",
                       _("Der Ordner, in den dein Browser Downloads speichert. Fog Scout liest dort nur seine eigenen "
                         "Match-Dateien und löscht sie danach."))]
            if own_folder:
                offers.append((("folder", ""), _("Wieder der Download-Ordner"), "undo",
                               _("Schaut wieder in den Download-Ordner von Windows.")))
            self._row(lay, offers, playing)
        lay.addStretch(1)
        return page

    @staticmethod
    def _browsers(g):
        return [(("browser", k), _(name), "check" if k == g.browser else "", _("Die Anleitung zeigt die Schritte für "
                 "diesen Browser.")) for k, name in matchguide.BROWSERS]

    def _offers(self, g):
        """[(action, text, sign, tooltip)] of the step."""
        copy = lambda what: (("copy", what), _("Adresse kopieren"), "", _(COPY_TIP))     # noqa: E731
        if g.step == "browser":
            return [] if not g.browser else [(("open", "tampermonkey"), _("Tampermonkey öffnen"), "external",
                     _("Öffnet tampermonkey.net in deinem Browser.")), copy("tampermonkey")]
        if g.step == "switch":
            if g.browser == "other":
                return [(("open", "help"), _("Hilfe von Tampermonkey"), "external",
                         _("Öffnet die Hilfe auf tampermonkey.net in deinem Browser."))]
            return [copy("switch")]
        if g.step == "script" or (g.result is not None and g.result.old_script and g.step == "wait"):
            return [(("open", "script"), _("Skript installieren"), "external",
                     _("Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub.")),
                    (("script", None), _("Skript kopieren"), "", _("Kopiert das Skript in die Zwischenablage."))]
        if g.step == "login":
            return [(("open", "stats"), _("Stats-Seite öffnen"), "external",
                     _("Öffnet stats.deadbydaylight.com in deinem Browser.")), copy("stats")]
        return []

    def _row(self, lay, offers, playing):
        if not offers:
            return
        lay.addSpacing(4)
        row = FlowRow()
        for act, text, sign, tip in offers:
            if act[0] == "open" and playing:      # test round 1.65: a grey button alone was not seen as the one the text names
                text = _("{what} (nach dem Spiel)", what=text)
            b = self.acts[act] = self._button(text, lambda a=act: self._post("mguide", a), tip)
            b.installEventFilter(self)        # up and down (eventFilter)
            if act[0] == "browser":
                b.setCheckable(True)
                b.setAutoExclusive(True)      # a second click on the chosen one leaves it chosen
                b.setProperty("class", "toggle")                         # FSC-0125: buttons, before one is chosen too
                b.setChecked(sign == "check")
                sign = ""
            if act[0] == "open" or act == ("copy", "stats"):         # no page, and no way to it, while DBD runs
                b.setEnabled(not playing)
            if sign:
                set_glyph(b, sign)
            row.addWidget(b)
        lay.addLayout(row)

    @staticmethod
    def _point(lay, sign, text):
        row = QHBoxLayout()
        row.setSpacing(8)
        n = _label(sign, "dim")
        n.setAlignment(Qt.AlignTop | Qt.AlignRight)
        on_zoom(n, lambda z: n.setFixedWidth(round(16 * z)))
        words = _label(text.replace("://", ":\u2060/\u2060/\u2060"), wrap=True)      # an address stays in one piece
        if "\\" in text:       # a long folder goes on in the next line (it pushed the page out of the card) – not to be copied so
            words.setText(re.sub(r"\\|[^\\\s]{20}", "\\g<0>\u200b", text))
        else:
            words.setTextInteractionFlags(Qt.TextSelectableByMouse)
        row.addWidget(n)
        row.addWidget(words, 1)
        lay.addLayout(row)

    @staticmethod
    def _said(lay, level, text):
        w = _label(text, "dim" if not level else None, True)
        if level:
            w.setProperty("state", level)
        lay.addWidget(w)
