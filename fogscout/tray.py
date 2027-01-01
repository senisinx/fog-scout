"""Icon in the notification area (next to the clock) – pystray, own thread.

Menu actions are only posted to the UI thread (``post(action)`` with "open" / "toggle" /
"quit"); the window is never touched from the tray thread.
"""
from __future__ import annotations

import ctypes
import logging
import sys

from .i18n import _

log = logging.getLogger("fogscout")
MAX_TITLE, MAX_TEXT = 63, 255               # Shell_NotifyIcon's room (UTF-16 units)
ACCEPTS = 5                                 # QUNS_ACCEPTS_NOTIFICATIONS
HELD = "Windows hält zurück"                # Tray.why begins with it: worth another try in a moment
_state = None                               # what Windows said last (0 = asking failed)


def windows_shows_notes() -> bool:
    """1.57.185: False while Windows says it holds notifications back (a full-screen program, a presentation …).
    A "Do not disturb" the user switched on is not reported here: such a note waits in the notification centre."""
    global _state
    _state = 0
    if sys.platform != "win32":
        return False
    try:
        state = ctypes.c_int(0)
        if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state)) != 0:
            return False
        _state = state.value
        return _state == ACCEPTS
    except Exception:
        return False


class Tray:
    def __init__(self, post, minimal=False):
        self._post = post
        self.minimal = minimal            # FSC-0081: the menu without the pages that are only there with "Alles"
        self._icon = None
        self.error = ""
        self.why = ""                     # 1.57.214: why the last notify() was not possible (log, diagnostics)
        self._dot = None                  # status dot on the icon (1.3.6): theme.DOT key or None
        self._images = {}

    @property
    def active(self) -> bool:
        return self._icon is not None

    def start(self) -> bool:
        try:
            import pystray
            from .icon import draw
        except Exception as e:                          # package missing (older installation)
            self.error = f"{type(e).__name__}: {e}"
            return False
        menu = pystray.Menu(
            pystray.MenuItem(_("Fenster öffnen"), lambda icon, item: self._post("open"), default=True),
            pystray.MenuItem(_("Karte ein/aus"), lambda icon, item: self._post("toggle")),
            pystray.Menu.SEPARATOR,                     # 1.17: the pages one opens after a session, straight away
            pystray.MenuItem(_("Statistik"), lambda icon, item: self._post("page:stats"), visible=lambda item: not self.minimal),
            pystray.MenuItem(_("Aufnahmen"), lambda icon, item: self._post("page:recordings"), visible=lambda item: not self.minimal),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem(_("Beenden"), lambda icon, item: self._post("quit")),
        )
        try:
            self._icon = pystray.Icon("fogscout", draw(64), "Fog Scout", menu)
            self._icon.run_detached()
        except Exception as e:
            self.error = f"{type(e).__name__}: {e}"
            self._icon = None
            return False
        return True

    def update_menu(self) -> None:
        """After ``minimal`` changed."""
        if self._icon is not None:
            try:
                self._icon.update_menu()
            except Exception:
                log.debug("tray menu", exc_info=True)

    def set_title(self, text: str) -> None:
        if self._icon is not None:
            try:
                self._icon.title = text[:127]                # Windows limit for tooltips
            except Exception:
                log.debug("tray title", exc_info=True)

    def image(self, dot, rec=False):
        """The icon with the dot of a status (cached per status), a red dot on top while recording (1.4.1)."""
        key = (dot, bool(rec))
        if key not in self._images:
            from .icon import draw_status
            from .theme import DOT
            self._images[key] = draw_status(64, DOT.get(dot) if dot else None, bool(rec))
        return self._images[key]

    def set_status(self, dot, rec=False) -> None:
        """Colour the dot: "ok" green, "warn" yellow, "err" red, "idle" grey, None = no dot. Only on a change."""
        if self._icon is None or (dot, bool(rec)) == self._dot:
            return
        try:
            self._icon.icon = self.image(dot, rec)
            self._dot = (dot, bool(rec))
        except Exception:
            log.debug("tray status", exc_info=True)

    def notify(self, title: str, text: str) -> bool:
        """1.57.185: a Windows notification from the icon; False = not possible now, the caller shows its own.
        1.57.214: ``why`` says the reason – its kind only, never the note's text."""
        self.why = ""
        fits = all(len(t.encode("utf-16-le")) // 2 <= n for t, n in ((title, MAX_TITLE), (text, MAX_TEXT)))
        if self._icon is None:
            self.why = "kein Symbol im Infobereich"
        elif not text:
            self.why = "kein Text"
        elif not fits:
            self.why = "Text zu lang"
        elif not windows_shows_notes():
            self.why = f"{HELD} (Zustand {_state})"
        if self.why:
            return False
        try:
            self._icon.notify(text, title)
            return True
        except Exception as e:
            self.why = f"Fehler {type(e).__name__}"
            log.debug("tray notify", exc_info=True)
            return False

    def stop(self) -> None:
        icon, self._icon = self._icon, None
        self._dot = None                                     # 1.57.174: switched on again it shows its dot at once
        if icon is not None:
            try:
                icon.stop()                                  # ends its (non-daemon) thread
            except Exception:
                log.debug("tray stop", exc_info=True)
