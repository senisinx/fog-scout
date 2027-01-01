"""Own small notification window bottom right ("Lobby gefunden").

Windows notifications from the tray icon are swallowed by "Do not disturb", which Windows 11 switches
on by itself while a game or a full-screen app runs. This window does not depend on that: always on
top, never takes the focus (WS_EX_NOACTIVATE), gone after a few seconds or on a click. Qt since 1.57.
1.57.185: without the game a note goes to Windows instead (App._note, tray.Tray.notify).
FSC-0121 (Saru, draft B): the card of the splash screen in small – a sign and its colour say what it is
about (``KINDS``), a line at the foot how long it stays.
"""
from __future__ import annotations

import sys
import time

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from . import qt_icons, qt_theme
from .i18n import N_, _
from .splash import breakable, paint_card

IS_WIN = sys.platform == "win32"
WIDTH = 360                       # px of the card (logical, at text zoom 1.0)
EDGE = (16, 13, 16, 20)           # room around it for the shadow: with it the window ends where the taskbar begins
STEP_MS = 80                      # the line at the foot gets shorter

# title -> (what it means: a colour of qt_theme.STATE, its sign in qt_icons); any other title is an "info" with a bell
KINDS = {
    N_("Lobby gefunden"): ("ok", "check"), N_("Lobby startet gleich"): ("warn", "timer"),
    N_("Map nicht erkannt"): ("warn", "scan"), N_("Blutpunkte-Cap erreicht"): ("warn", "warning"),
    N_("Sitzung beendet"): ("info", "flag"), N_("Offizielle Match-Daten"): ("info", "import"),
    N_("Aufnahme"): ("warn", "video"), N_("Runde nicht aufgenommen"): ("err", "video"),
    N_("Fog Scout hat OBS geöffnet"): ("ok", "video"), N_("Keine Aufnahme"): ("err", "video"), N_("Aufnahme gestartet"): ("ok", "record"),
    N_("Aufnahme läuft weiter"): ("ok", "record"), N_("Aufnahme pausiert"): ("warn", "pause"),
    N_("Diese Aufnahme lässt sich nicht pausieren."): ("warn", "pause"),
    N_("Aufnahme wird beendet …"): ("info", "video"), N_("Clip wird gespeichert …"): ("info", "scissors"),
    N_("Clip gespeichert ✓"): ("ok", "scissors"), N_("Clip nicht geschnitten"): ("warn", "scissors"),
    N_("Export läuft weiter"): ("info", "scissors"),
    N_("Kein Clip"): ("err", "scissors"), N_("Updates"): ("info", "download"),
    N_("Update verfügbar"): ("info", "download"), N_("YouTube"): ("info", "youtube"),
}


def kind_of(title: str) -> tuple[str, str]:
    """(colour, sign) of a note by its title in the program's language."""
    return next((kind for known, kind in KINDS.items() if _(known) == title), ("info", "bell"))


class _Window(QWidget):
    ROUND, SIGN = 38, 20          # the circle left and the sign in it

    def __init__(self, title: str, text: str, on_click, kind: str | None = None):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
                         | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self._on_click = on_click
        self._dark = qt_theme.current_dark()
        c, k = self.c, self._k = qt_theme.colours(self._dark), max(0.5, qt_theme.current_zoom())
        state, sign = kind_of(title)
        self.state, self.sign = kind or state, sign
        self._from, self._seconds = time.monotonic(), 0.0
        ratio = self.devicePixelRatioF()
        self._pic = qt_icons.pixmap(sign, c[self.state], round(self.SIGN * k), ratio)
        self._x = qt_icons.pixmap("close", c["dim"], round(12 * k), ratio)
        self.setStyleSheet(f"QLabel {{ background: transparent; font-family: 'Segoe UI'{qt_theme.script_font()}; }}")
        lay = QVBoxLayout(self)
        left, top, right, bottom = EDGE
        lay.setContentsMargins(left + round(66 * k), top + round(11 * k), right + round(18 * k), bottom + round(20 * k))
        lay.setSpacing(round(2 * k))
        self.head = self._label(title, "fg", 15, 700)
        self.head.setContentsMargins(0, 0, round(22 * k), 0)                    # beside it: the sign that closes
        lay.addWidget(self.head)
        self.line = self._label(text, "dim", 13, 400)
        lay.addWidget(self.line)
        lay.addStretch(1)
        self.setFixedWidth(round(WIDTH * k) + left + right)
        self.say(text)
        self._tick = QTimer(self)
        self._tick.timeout.connect(lambda: self.update(self._foot().toAlignedRect()))

    def _label(self, text: str, colour: str, size: int, weight: int) -> QLabel:
        lbl = QLabel(text)
        lbl.setTextFormat(Qt.PlainText)                  # 1.57.62 (security review): never HTML
        lbl.setWordWrap(True)
        lbl.setStyleSheet(f"color: {self.c[colour]}; font-size: {round(size * self._k)}px; font-weight: {weight};")
        return lbl

    def say(self, text: str):
        """Another line; the window gets as high as its words need, never lower again."""
        self.line.setText(breakable(text))
        self.line.setVisible(bool(text))
        self.head.setMinimumHeight(0 if text else round(42 * self._k))          # alone it stands beside the sign
        lay = self.layout()
        lay.activate()
        least = round(66 * self._k) + EDGE[1] + EDGE[3]
        self.setFixedHeight(max(lay.totalHeightForWidth(self.width()), least, self.minimumHeight()))

    def stay(self, seconds: float):
        self._from, self._seconds = time.monotonic(), max(0.1, float(seconds))
        self._tick.start(STEP_MS)
        self.update()

    def left(self) -> float:
        """The share of its time that is still to come."""
        return max(0.0, 1 - (time.monotonic() - self._from) / self._seconds) if self._seconds else 1.0

    def _card(self) -> QRectF:
        left, top, right, bottom = EDGE
        return QRectF(self.rect()).adjusted(left, top, -right, -bottom)

    def _foot(self) -> QRectF:
        card, k = self._card(), self._k
        high = max(2.0, round(2 * k))
        return QRectF(card.left() + 66 * k, card.bottom() - 7 * k - high, card.width() - 84 * k, high)

    def paintEvent(self, _e):
        c, k, card, foot = self.c, self._k, self._card(), self._foot()
        colour = QColor(c[self.state])
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        paint_card(p, card, c, self._dark, round(14 * k), c[self.state])
        soft = QColor(colour)
        soft.setAlpha(38)
        p.setPen(Qt.NoPen)
        p.setBrush(soft)
        ring = QRectF(card.left() + 14 * k, card.top() + 13 * k, self.ROUND * k, self.ROUND * k)
        p.drawEllipse(ring)
        half = round(self.SIGN * k) / 2
        p.drawPixmap(ring.center() - QPointF(half, half), self._pic)
        p.drawPixmap(QPointF(card.right() - 26 * k, card.top() + 14 * k), self._x)      # a click anywhere closes it
        p.setBrush(QColor(c["border"]))
        p.drawRoundedRect(foot, foot.height() / 2, foot.height() / 2)
        p.setBrush(colour)
        p.drawRoundedRect(QRectF(foot.topLeft(), foot.size()).adjusted(0, 0, -foot.width() * (1 - self.left()), 0),
                          foot.height() / 2, foot.height() / 2)
        p.end()

    def mousePressEvent(self, _e):
        self._on_click()


def _no_activate(win):
    """Windows: never the active window, always on top (Qt's flags alone still let a click activate it)."""
    if not IS_WIN:
        return
    try:
        from .overlay import (GWL_EXSTYLE, HWND_TOPMOST, SWP_NOACTIVATE, SWP_NOMOVE, SWP_NOSIZE, WS_EX_NOACTIVATE,
                              WS_EX_TOOLWINDOW, WS_EX_TOPMOST, _GetLong, _SetLong, _user32)
        h = int(win.winId())
        _SetLong(h, GWL_EXSTYLE, _GetLong(h, GWL_EXSTYLE) | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW | WS_EX_TOPMOST)
        _user32.SetWindowPos(h, HWND_TOPMOST, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)
    except Exception:
        pass


class Toast:
    def __init__(self, loop):
        self.loop = loop                  # mainloop.MainLoop (timers)
        self.win = None
        self.title = ""
        self._job = None
        self.clear_of = None          # () -> (x, y, w, h) on screen that no note may cover, or None (App: DBD's lobby button)
        self.on_rect = None               # 1.8.13: told (x, y, w, h) in screen pixels / None – the worker blacks it out

    @property
    def shown(self) -> bool:
        return self.win is not None

    def show(self, title: str, text: str, seconds: float = 8.0, kind: str | None = None):
        """``kind``: another colour than the title's ("err": what it was about did not work)."""
        self.close()
        w = self.win = _Window(title, text, self.close, kind)
        self.title = title
        self._place()
        _no_activate(w)
        w.show()
        _no_activate(w)
        self._tell()
        w.stay(seconds)
        self._job = self.loop.after(int(seconds * 1000), self.close)

    def _place(self):
        screen = QGuiApplication.primaryScreen()
        if screen is not None:
            area, w = screen.availableGeometry(), self.win        # without the taskbar
            w.move(area.right() + 1 - w.width(), area.bottom() + 1 - w.height())
            keep = self.clear_of() if self.clear_of is not None else None
            if keep:                                              # above it: a click on the note does not reach the game
                ratio = screen.devicePixelRatio() or 1.0
                keep = QRectF(*(v / ratio for v in keep))
                if keep.intersects(QRectF(w.geometry())):
                    w.move(w.x(), max(area.top(), int(keep.top()) - w.height()))

    def _tell(self):
        """Where it is, its shadow included."""
        if self.on_rect is not None:
            g, dpr = self.win.frameGeometry(), self.win.devicePixelRatioF()
            self.on_rect((int(g.x() * dpr) - 4, int(g.y() * dpr) - 4, int(g.width() * dpr) + 8,
                          int(g.height() * dpr) + 8))

    def say(self, title: str, text: str, seconds: float = 8.0):
        """1.57.181: another line in the note that is on the screen now (progress) – nothing when it was clicked away
        or another note took its place."""
        if self.win is None or self.title != title:
            return
        high = self.win.height()
        self.win.say(text)
        if self.win.height() != high:
            self._place()
            self._tell()
        self.win.stay(seconds)
        if self._job is not None:
            self.loop.after_cancel(self._job)
        self._job = self.loop.after(int(seconds * 1000), self.close)

    def close(self):
        if self._job is not None:
            self.loop.after_cancel(self._job)
            self._job = None
        if self.win is not None:
            try:
                self.win.close()
            except RuntimeError:              # already deleted by Qt
                pass
            self.win = None
            if self.on_rect is not None:
                self.on_rect(None)
