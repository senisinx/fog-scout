"""Splash screen while the program starts (1.14.2, user: "während dem Starten der App soll ein Ladebildschirm
kommen, der sehr modern aussieht").

``start()`` runs in __main__ before ``fogscout.app`` is imported – the imports and App() take seconds, during which
nothing was on screen. Only PySide6, the pure theme module and the icon are loaded for it. App reports its steps
through ``progress(fraction, text)`` (the bar never runs backwards); each step repaints at once – no event loop runs
while the App is built, and ``processEvents`` there could fire the App's own timers early. ``finish()`` fades the
card away once the main loop runs, i.e. while the window behind it comes up. Nothing here may stop the start: start()
answers None on any error. Colours: the user's theme from settings.json (theme_from_file), the title in Fira Sans
like the map names. Not shown for the silent autostart in the tray (--tray).

``UpdateWindow`` (1.57.181) is what stays on the screen while an update is fetched; it wears the same card."""
from __future__ import annotations

import json
import logging
import math
import os
import time

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import (QColor, QFont, QGuiApplication, QLinearGradient, QPainter, QPainterPath, QPen,
                           QRadialGradient)
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QPushButton, QToolButton, QVBoxLayout, QWidget

from . import icon, qt_icons, qt_layouts, qt_theme
from .i18n import N_, _

qt_layouts.layouts_forget()

log = logging.getLogger("fogscout")

CARD_W, CARD_H = 460, 190         # logical px of the card
MARGIN = 28                       # room around it for the shadow
RADIUS = 18
ICON = 84                         # the program symbol, logical px
FADE_MS = 280                     # finish(): opacity 1 → 0 over this time
STEP_MS = 16
SHADOW = 14                       # rings of the soft shadow


def theme_from_file(path: str) -> bool:
    """The colour theme from settings.json before the App (and its Settings) exists, like i18n.init_from_settings:
    sets qt_theme's theme and answers whether the dark mode is on (defaults: gold, dark)."""
    data = {}
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        pass
    if not isinstance(data, dict):
        data = {}
    qt_theme.set_theme(str(data.get("color_theme", "gold")), bool(data.get("oled_black", False)),
                       data.get("accent_custom"))
    return bool(data.get("dark_mode", True))


def paint_card(p: QPainter, card: QRectF, c: dict, dark: bool, radius: int = RADIUS, tint: str = ""):
    """The card of the splash screen, of the update's window and of a note (toast): soft shadow, a breath of the accent
    – or, smaller, of the colour ``tint`` –, thin outline."""
    # soft shadow: rings growing outwards (a little more below), alpha falling off
    peak = 34 if dark else 22
    for i in range(SHADOW, 0, -1):
        ring = card.adjusted(-i, -i + 3, i, i + 5)
        path = QPainterPath()
        path.addRoundedRect(ring, radius + i, radius + i)
        p.fillPath(path, QColor(0, 0, 0, int(peak * (1 - i / (SHADOW + 1)) ** 2)))
    path = QPainterPath()
    path.addRoundedRect(card, radius, radius)
    grad = QLinearGradient(card.topLeft(), card.bottomLeft())
    grad.setColorAt(0.0, QColor(c["card"]).lighter(114) if dark else QColor(c["card"]))
    grad.setColorAt(1.0, QColor(c["bg"]))
    p.fillPath(path, grad)
    p.save()
    p.setClipPath(path)
    at, reach, share = ((36, 20), 220, .65) if tint else ((70, 10), 300, 1)
    glow = QRadialGradient(card.topLeft() + QPointF(*at), reach)       # a breath of the accent, top left
    a0, a1 = QColor(tint or c["accent"]), QColor(tint or c["accent"])
    a0.setAlpha(round((64 if dark else 40) * share))
    a1.setAlpha(0)
    glow.setColorAt(0.0, a0)
    glow.setColorAt(1.0, a1)
    p.fillRect(card, glow)
    p.restore()
    p.setPen(QPen(QColor(c["border"]), 1))
    p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(card.adjusted(0.5, 0.5, -0.5, -0.5), radius, radius)


class Splash(QWidget):
    """A frameless, translucent card in the middle of the main screen: icon, name, version, one line for the
    current step and a thin bar. Never takes the focus (a start while something else is in front)."""

    def __init__(self, version: str, dark: bool = True):
        super().__init__(None, Qt.SplashScreen | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.version = version
        self.dark = bool(dark)
        self.c = qt_theme.colours(self.dark)
        self.fraction = 0.0
        self.text = ""
        self._fade = None
        self._fade_t0 = 0.0
        self.setFixedSize(CARD_W + 2 * MARGIN, CARD_H + 2 * MARGIN)
        screen = QGuiApplication.primaryScreen()
        ratio = screen.devicePixelRatio() if screen is not None else 1.0
        from .qt_common import pixmap_from_pil
        self._icon = pixmap_from_pil(icon.draw(ICON * 2), ICON, ratio)
        if screen is not None:
            geo = screen.availableGeometry()
            self.move(geo.center().x() - self.width() // 2, geo.center().y() - self.height() // 2)

    # ------------------------------------------------------------- the App's steps
    def progress(self, fraction: float, text: str = ""):
        """The step reached: the bar grows to ``fraction`` (never shrinks), ``text`` names the step."""
        try:
            fraction = float(fraction)
        except (TypeError, ValueError):
            fraction = self.fraction
        fraction = max(self.fraction, min(1.0, fraction))
        if fraction == self.fraction and (not text or text == self.text):
            return
        self.fraction = fraction
        if text:
            self.text = str(text)
        if self.isVisible():
            self.repaint()                       # synchronous: no event loop runs while the App is built

    def finish(self):
        """Done: fade away over FADE_MS once the event loop runs (App.run), then close."""
        self.progress(1.0)
        if self._fade is not None:
            return
        if not self.isVisible():
            self.close()
            return
        self._fade_t0 = time.perf_counter()
        self._fade = QTimer(self)
        self._fade.timeout.connect(self._fade_step)
        self._fade.start(STEP_MS)

    def _fade_step(self):
        k = (time.perf_counter() - self._fade_t0) / (FADE_MS / 1000.0)
        if k >= 1.0:
            self._fade.stop()
            self.close()
            return
        self.setWindowOpacity(1.0 - k)

    # ------------------------------------------------------------- drawing
    def paintEvent(self, _event):
        c = self.c
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        card = QRectF(MARGIN, MARGIN, CARD_W, CARD_H)
        paint_card(p, card, c, self.dark)
        x0 = card.left() + 28
        p.drawPixmap(QPointF(x0, card.top() + 30), self._icon)
        tx = x0 + ICON + 26
        right = card.right() - 28
        title = QFont("Fira Sans ExtraBold")
        title.setPixelSize(30)
        title.setWeight(QFont.ExtraBold)
        p.setFont(title)
        p.setPen(QColor(c["head"]))
        p.drawText(QRectF(tx, card.top() + 26, right - tx, 40), Qt.AlignLeft | Qt.AlignVCenter, "Fog Scout")
        small = QFont()
        small.setPixelSize(13)
        p.setFont(small)
        p.setPen(QColor(c["dim"]))
        p.drawText(QRectF(tx, card.top() + 66, right - tx, 18), Qt.AlignLeft | Qt.AlignVCenter,
                   _("Version {version}", version=self.version))
        # the step and its share
        p.drawText(QRectF(tx, card.bottom() - 70, right - tx - 48, 18), Qt.AlignLeft | Qt.AlignVCenter, self.text)
        p.drawText(QRectF(right - 48, card.bottom() - 70, 48, 18), Qt.AlignRight | Qt.AlignVCenter,
                   f"{round(self.fraction * 100)} %")
        track = QRectF(tx, card.bottom() - 44, right - tx, 6)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(c["bar"]))
        p.drawRoundedRect(track, 3, 3)
        w = track.width() * self.fraction
        if w > 0:
            fill = QRectF(track.left(), track.top(), max(6.0, w), track.height())
            halo = QColor(c["accent"])
            halo.setAlpha(70)
            p.setBrush(halo)
            p.drawRoundedRect(fill.adjusted(-2, -2, 2, 2), 5, 5)
            bar = QLinearGradient(fill.topLeft(), fill.topRight())
            bar.setColorAt(0.0, QColor(c["accent"]))
            bar.setColorAt(1.0, QColor(c["accent_hover"]))
            p.setBrush(bar)
            p.drawRoundedRect(fill, 3, 3)
        p.end()


def breakable(text: str) -> str:
    """A path has no place to break: without one a long one would be cut off at the window's edge."""
    return text.replace("\\", "\\\u200b").replace("/", "/\u200b")


class UpdateWindow(QWidget):
    """1.57.181 (Saru: "wenn man auf update klickt geht das grosse window zu und ein kleines erscheint wo man sieht was
    passiert"): the steps of an update in a small window of its own while the big one is hidden. The last step belongs
    to the setup – it replaces this program's files, so the program (and this window) must be gone by then; the setup
    shows its own progress. ``on_close``: X or "Schliessen" – the big window comes back, a download goes on.
    FSC-0119 (Saru: "dieses fenster soll auch profesioneller wirken", draft B): the card of the splash screen, the
    share as a ring around the symbol, what is loaded and how long it takes, "Erneut versuchen" (``on_retry``)."""

    WIDTH = 500                       # logical px of the card at text zoom 1.0
    RING, STROKE, PIC = 106, 6, 60    # the ring's diameter and line, the symbol in it
    RATE_AFTER_S = 2.0                # no remaining time from less than this
    HEADS = (N_("Wird heruntergeladen"), N_("Bereit zum Installieren"), N_("Wird installiert"))
    STEPS = (N_("Download"), N_("Prüfung"), N_("Installation"))

    def __init__(self, version: str, dark: bool, zoom: float, on_close, on_retry=None):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint | Qt.WindowSystemMenuHint
                         | Qt.WindowMinimizeButtonHint)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self._on_close, self._on_retry, self._dark = on_close, on_retry, bool(dark)
        self.c, self._k = qt_theme.colours(self._dark), max(0.5, float(zoom))
        self.setWindowTitle(_("Update auf Fog Scout {version}", version=version))
        self.setStyleSheet(qt_theme.stylesheet(self._dark, zoom) + "\nQLabel { background: transparent; }")
        self.step, self.share, self.failed, self.text = 0, 0, False, ""
        self._since = None                        # (when, how much) the first piece of this download was here, and the last
        self._got = 0
        k = self._px
        from .qt_common import pixmap_from_pil
        self._icon = pixmap_from_pil(icon.draw(k(self.PIC) * 2), k(self.PIC), self.devicePixelRatioF())

        lay = QVBoxLayout(self)
        lay.setContentsMargins(MARGIN + k(26 + self.RING + 28), MARGIN + k(12), MARGIN + k(22), MARGIN + k(20))
        lay.setSpacing(0)
        top = QHBoxLayout()
        top.setSpacing(k(4))
        title = self._text(f"Fog Scout {version}", "map")
        top.addWidget(title, 1, Qt.AlignBottom)
        self.min_btn = self._sign("minimize", _("Minimieren"), self.showMinimized)
        self.x_btn = self._sign("close", _("Schliessen"), self.close)
        top.addWidget(self.min_btn, 0, Qt.AlignTop)
        top.addWidget(self.x_btn, 0, Qt.AlignTop)
        lay.addLayout(top)
        lay.addSpacing(k(8))
        row = QHBoxLayout()
        row.setSpacing(k(12))
        self.head = self._text("", "title")
        self.head.setWordWrap(True)
        self.percent = self._text("", "kpi")
        row.addWidget(self.head, 1, Qt.AlignVCenter)
        row.addWidget(self.percent, 0, Qt.AlignVCenter)
        lay.addLayout(row)
        self.line = self._text("", "hint")
        self.line.setWordWrap(True)
        self.line.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        lay.addWidget(self.line)
        lay.addStretch(1)
        lay.addSpacing(k(12))
        self.foot = QGridLayout()                 # a line over each name (paintEvent)
        self.foot.setHorizontalSpacing(k(6))
        self.steps = []
        for i, name in enumerate(self.STEPS):
            lbl = self._text(_(name), "step")
            lbl.setWordWrap(True)
            lbl.setAlignment(Qt.AlignLeft | Qt.AlignTop)
            lbl.setContentsMargins(0, k(8), 0, 0)
            self.foot.addWidget(lbl, 0, i)
            self.foot.setColumnStretch(i, 1)
            self.foot.setColumnMinimumWidth(i, 1)
            self.steps.append(lbl)
        lay.addLayout(self.foot)
        self.gap = QWidget()
        self.gap.setFixedHeight(k(14))
        lay.addWidget(self.gap)
        btns = QHBoxLayout()
        btns.setSpacing(k(8))
        btns.addStretch(1)
        self.close_btn = QPushButton(_("Schliessen"))
        self.close_btn.clicked.connect(self.close)
        self.retry_btn = QPushButton(_("Erneut versuchen"))
        self.retry_btn.setObjectName("primary")
        self.retry_btn.clicked.connect(self._retry)
        btns.addWidget(self.close_btn)
        btns.addWidget(self.retry_btn)
        lay.addLayout(btns)
        for w in (self.close_btn, self.retry_btn, self.gap):
            w.hide()
        self.setFixedWidth(k(self.WIDTH) + 2 * MARGIN)
        self.head.setMinimumHeight(self.percent.sizeHint().height())       # the line stays where it is without the share
        self.setFocusPolicy(Qt.StrongFocus)
        self.setFocus()                           # no frame around "–" from the start; Tab goes on from here
        self.say("", 0, 0)

    def _px(self, n: float) -> int:
        return round(n * self._k)

    def _text(self, text: str, kind: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.PlainText)
        lbl.setProperty("class", kind)
        size, weight = {"title": ("title", 600), "hint": ("body", 400), "step": ("label", 400)}.get(kind, (None, 0))
        if size:
            lbl.setProperty("base", f"font-size: {max(8, self._px(qt_theme.TYPE[size]))}px; font-weight: {weight};")
            self._tint(lbl, "dim")
        return lbl

    def _tint(self, lbl: QLabel, colour: str):
        style = f"{lbl.property('base')} color: {self.c[colour]};"
        if lbl.styleSheet() != style:
            lbl.setStyleSheet(style)

    def _sign(self, name: str, words: str, act) -> QToolButton:
        b = QToolButton()
        b.setObjectName("ovicon")
        size = self._px(14)
        b.setIcon(qt_icons.icon(name, self.c["dim"], self.c["fg"], size=size, ratio=self.devicePixelRatioF()))
        b.setIconSize(QSize(size, size))
        b.setFixedSize(self._px(28), self._px(28))
        b.setToolTip(words)
        b.setAccessibleName(words)
        b.clicked.connect(act)
        return b

    def say(self, text: str, step: int | None = None, percent: int | None = None, amount=None, head: str = ""):
        """The step now (0 fetch, 1 checked, 2 install; None = as before), its share and a line in words.
        ``amount`` = (bytes here, all bytes) says the line of a download, ``head`` the words over the line."""
        if step is not None:
            self.step = step
        if percent is not None:
            self.share = max(0, min(100, int(percent)))
        elif self.step > 0:
            self.share = 100
        self.text = text                          # for the note when this window is closed
        self.head.setText(_("Update unterbrochen") if self.failed else head or _(self.HEADS[self.step]))
        self._tint(self.head, "err" if self.failed else "head")
        loads = self.step == 0 and not self.failed
        self.percent.setText(f"{self.share} %" if loads else "")
        self.percent.setVisible(loads)
        if loads and amount:
            text = self._amount(*amount)
        elif loads and percent is not None:       # "Lade Update … 35 %": both are said above the line
            text = ""
        self.line.setText(breakable(text))
        for i, lbl in enumerate(self.steps):
            self._tint(lbl, "fg" if i == self.step else "dim")
        self._fit()
        self.update()

    def _amount(self, got: int, total: int) -> str:
        """What is here and how long the rest takes, at the speed of this download so far."""
        now = time.monotonic()
        if self._since is None or got < self._got:                  # the first piece, also of another try
            self._since = (now, got)
        self._got = got
        words = _("{got} von {total} MB", got=round(got / 1024 ** 2), total=round(total / 1024 ** 2))
        took, came = now - self._since[0], got - self._since[1]
        if took < self.RATE_AFTER_S or came <= 0 or got >= total:
            return words
        left = (total - got) * took / came
        rest = (_("noch etwa {n} s", n=max(5, math.ceil(left / 5) * 5)) if left < 90 else
                _("noch etwa {n} min", n=round(left / 60)))
        return f"{words}  ·  {rest}"

    def _fit(self):
        """As high as its words need – never lower than the ring, and never lower again while it is open."""
        lay = self.layout()
        lay.activate()
        need = max(lay.totalHeightForWidth(self.width()), 2 * MARGIN + self._px(26 + self.RING + 26), self.minimumHeight())
        if need != self.height() or self.minimumHeight() != need:
            self.setFixedHeight(need)

    def fail(self, text: str):
        """It stops here: why, the button back to the program and one to try it again."""
        self.failed = True
        for w in (self.close_btn, self.gap):
            w.show()
        self.retry_btn.setVisible(self._on_retry is not None)
        (self.retry_btn if self._on_retry is not None else self.close_btn).setFocus()
        self.say(text)

    def _retry(self):
        self.failed, self._since = False, None
        for w in (self.close_btn, self.retry_btn, self.gap):
            w.hide()
        self.setFocus()
        self.say("", 0, 0)
        self._on_retry()

    def mousePressEvent(self, e):
        """No title bar: the card itself is what moves the window."""
        if e.button() == Qt.LeftButton and self.windowHandle() is not None:
            self.windowHandle().startSystemMove()
        super().mousePressEvent(e)

    def paintEvent(self, _event):
        c, k = self.c, self._px
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        card = QRectF(self.rect()).adjusted(MARGIN, MARGIN, -MARGIN, -MARGIN)
        paint_card(p, card, c, self._dark)
        on = QColor(c["err"] if self.failed else c["accent"])
        ring = QRectF(card.left() + k(26), card.top() + k(26), k(self.RING), k(self.RING))
        d = k(self.STROKE) / 2
        ring = ring.adjusted(d, d, -d, -d)
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(c["border"]), k(self.STROKE)))
        p.drawEllipse(ring)
        if self.share:
            p.setPen(QPen(on, k(self.STROKE), Qt.SolidLine, Qt.RoundCap))
            p.drawArc(ring, 90 * 16, -round(360 * 16 * self.share / 100))
        side = k(self.PIC)
        p.drawPixmap(QPointF(ring.center().x() - side / 2, ring.center().y() - side / 2), self._icon)
        p.setPen(Qt.NoPen)
        high = max(2, k(3))
        for i, lbl in enumerate(self.steps):      # done and now in colour, what is to come only as a track
            g = lbl.geometry()
            p.setBrush(QColor(c["border"]) if i > self.step else on if i == self.step else QColor(c["accent"]))
            p.drawRoundedRect(QRectF(g.left(), g.top(), g.width(), high), high / 2, high / 2)
        p.end()

    def closeEvent(self, e):
        super().closeEvent(e)
        done, self._on_close = self._on_close, None
        if done is not None:
            done()


def start(root_dir: str, version: str, clock=None):
    """The splash on screen, before anything heavy loads – None when it cannot be shown (the start goes on).
    ``clock``: starttime.StartClock – 1.38.15 marks Qt loaded, splash built and drawn as steps."""
    step = clock.step if clock is not None else (lambda label: None)
    try:
        from .qt_app import application
        step("Qt laden")                     # since "DPI": this module's and qt_app's PySide6 imports
        app = application()
        step("QApplication")
        dark = theme_from_file(os.path.join(root_dir, "settings.json"))
        s = Splash(version, dark)
        s.progress(0.04, _("Wird gestartet …"))
        step("Ladebildschirm bauen")
        s.show()
        app.processEvents()                  # the only pump before the App exists: puts the first frame on screen
        step("Ladebildschirm zeigen")
        return s
    except Exception:
        log.exception("Ladebildschirm")
        return None
