"""FSC-0095: the window of the guide for the official match data (matchguide): one step at a time with a drawn picture,
what to do, its buttons and, always in sight, back and on. It stays open beside the browser and is not modal; what a
click does is the App's (``post("mguide", (what, value))``). Nothing moves in it and no timer runs."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QDialog, QHBoxLayout, QPushButton, QScrollArea, QVBoxLayout, QWidget

from . import matchguide, qt_icons, qt_theme
from .i18n import N_, _
from .qt_common import _label, on_zoom, set_glyph
from .qt_layouts import FlowRow

PIC_W, PIC_H = 340, 130           # px at 100 %: the picture of a step
SIZE, LEAST = (560, 600), (450, 420)      # px at 100 %: the window when it opens (up to the screen) and at the least
COPY_TIP = N_("Kopiert die Adresse in die Zwischenablage.")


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

    def _tampermonkey(self, p, c):
        self._window(p, c, 70, 12, 200, 106)
        self._piece(p, c, 134, 44, 56)
        self._glyph(p, "plus", c["fg"], 206, 58, 32)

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


class MatchGuideWindow(QDialog):
    def __init__(self, parent, post):
        super().__init__(parent)
        self._post = post
        self.closing_from_app = False
        self._shown = None                    # what the page was built from
        self.acts = {}                        # (what, value) -> its button on the page
        self.setObjectName("message")         # the page colour of the style sheet
        self.setWindowTitle(_("Match-Daten einrichten"))
        self.setModal(False)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 14, 20, 14)
        lay.setSpacing(8)
        self.count = _label(cls="dim")
        lay.addWidget(self.count)
        self.area = QScrollArea()
        self.area.setWidgetResizable(True)
        self.area.setFrameShape(QScrollArea.NoFrame)
        self.area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.area.setFocusPolicy(Qt.NoFocus)
        lay.addWidget(self.area, 1)
        self.pic = Picture()
        lay.insertWidget(1, self.pic)
        foot = QHBoxLayout()
        self.back = self._button(_("Zurück"), lambda: post("mguide", ("back", None)), _("Einen Schritt zurück."))
        self.on = self._button("", self._go_on, "")
        self.on.setObjectName("primary")
        self.on.setDefault(True)              # Enter goes on, wherever the focus is
        foot.addWidget(self.back)
        foot.addStretch(1)
        foot.addWidget(self.on)
        lay.addLayout(foot)
        screen = QGuiApplication.primaryScreen()
        room = screen.availableGeometry().size() - QSize(40, 80) if screen is not None else QSize(1000, 900)
        self._last = False
        on_zoom(self, lambda z: self.setMinimumSize(QSize(round(LEAST[0] * z), round(LEAST[1] * z)).boundedTo(room)))
        z = qt_theme.current_zoom()
        self.resize(QSize(round(SIZE[0] * z), round(SIZE[1] * z)).boundedTo(room))

    @staticmethod
    def _button(text, click, tip):
        b = QPushButton(text)
        b.setAutoDefault(False)
        b.setToolTip(tip)
        b.clicked.connect(lambda _on=False: click())
        return b

    def _go_on(self):
        if self._last:
            self.close()
        else:
            self._post("mguide", ("on", None))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._fit()

    def showEvent(self, e):
        super().showEvent(e)
        self._fit()

    def _fit(self):
        """The words come first: the picture is there only while all of them fit under it."""
        page = self.area.widget()
        if page is None:
            return
        lay, m = self.layout(), self.layout().contentsMargins()
        room = (self.height() - m.top() - m.bottom() - self.count.sizeHint().height() - self.on.sizeHint().height()
                - self.pic.height() - 3 * lay.spacing())
        self.pic.setVisible(page.layout().totalHeightForWidth(self.width() - m.left() - m.right()) <= room)

    def done(self, r):                        # Esc, X, „Schliessen“
        if not self.closing_from_app:
            self._post("mguide", ("close", None))
        super().done(r)

    # ---- the page
    def show_guide(self, g, playing: bool, folder: str, problem: str, own_folder: bool):
        """Called on every beat; built anew only when something on it changed."""
        helps = g.help_due() or (g.waits() and bool(problem))
        words = (matchguide.title(g), matchguide.lead(g), tuple(matchguide.points(g)), tuple(matchguide.news(g, playing)),
                 tuple(matchguide.help_points(folder, problem)) if helps else ())
        key = (g.step, g.browser, playing, own_folder, words)
        if key == self._shown:
            self._fit()                       # (the text size may be another one)
            return
        moved = self._shown is None or self._shown[0] != g.step
        self._shown = key
        n = len(matchguide.STEPS)
        self.count.setText(_("Schritt {n} von {total}", n=g.index + 1, total=n))
        self.pic.show_step(g.step, g.result is not None)
        self.back.setEnabled(g.index > 0)
        self._last = g.step == matchguide.STEPS[-1]
        self.on.setText(_("Schliessen") if self._last else _("Weiter") if g.index < 2 else _("Erledigt, weiter"))
        self.on.setToolTip(_("Schliesst das Fenster.") if self._last else _("Zum nächsten Schritt."))
        self.on.setEnabled(self._last or g.can_go_on())
        focus = next((k for k, b in self.acts.items() if b.hasFocus()), None)
        at = self.area.verticalScrollBar().value()
        self.area.setWidget(self._page(g, playing, words, helps, own_folder))      # the old one is deleted by Qt
        self.area.viewport().setAutoFillBackground(False)
        if focus in self.acts:
            self.acts[focus].setFocus()
        elif moved:
            self.on.setFocus() if self.on.isEnabled() else self.back.setFocus()
        self._fit()
        self.area.verticalScrollBar().setValue(0 if moved else at)

    def _page(self, g, playing, words, helps, own_folder):
        title, lead, points, news, help_ = words
        page = QWidget()
        page.setAutoFillBackground(False)
        lay = QVBoxLayout(page)
        lay.setContentsMargins(0, 0, 8, 0)
        lay.setSpacing(8)
        lay.addWidget(_label(title, "h1", True))
        if g.step == "wait":                  # what became of it, before anything else
            for level, text in news:
                self._said(lay, level, text)
        if lead:
            lay.addWidget(_label(lead, "note" if g.step == "switch" else None, True))
        for i, text in enumerate(points, 1):
            self._point(lay, f"{i}." if g.step != "why" else "•", text)
        self.acts = {}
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
            offers = [(("step", "switch"), _("Schalter zeigen"), "", _("Zurück zu Schritt 4.")),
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

    def _offers(self, g):
        """[(action, text, sign, tooltip)] of the step."""
        copy = lambda what: (("copy", what), _("Adresse kopieren"), "", _(COPY_TIP))     # noqa: E731
        if g.step == "browser":
            return [(("browser", k), _(name), "check" if k == g.browser else "", _("Die Anleitung zeigt die Schritte für "
                     "diesen Browser.")) for k, name in matchguide.BROWSERS]
        if g.step == "tampermonkey":
            return [(("open", "tampermonkey"), _("Tampermonkey öffnen"), "external",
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
            b = self.acts[act] = self._button(text, lambda a=act: self._post("mguide", a), tip)
            if act[0] == "browser":
                b.setCheckable(True)
                b.setAutoExclusive(True)      # a second click on the chosen one leaves it chosen
                b.setProperty("class", "seg")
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
