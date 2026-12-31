"""FSC-0094: the introduction in the App – starting one, remembering how far it got, waiting while DBD is in front or a
question of the program is open. The stations are in tour.py, the layer over the window in qt_tour.

Mixin of App (app.py). Nothing starts by itself yet: ``tour.CHAPTERS`` is empty."""
from __future__ import annotations

import ctypes
import logging

from . import tour
from .capture import IS_WIN, foreground_root, is_game_window

log = logging.getLogger("fogscout")
SPI_GETCLIENTAREAANIMATION = 0x1042


def windows_animates() -> bool:
    """Windows' own switch (Einstellungen › Barrierefreiheit › Visuelle Effekte › Animationseffekte), read only; True where
    it cannot be read. Qt says it from 6.12 on (QAccessibilityHints)."""
    if not IS_WIN:
        return True
    try:
        user32 = ctypes.WinDLL("user32")
        user32.SystemParametersInfoW.argtypes = (ctypes.c_uint, ctypes.c_uint, ctypes.c_void_p, ctypes.c_uint)
        user32.SystemParametersInfoW.restype = ctypes.c_int
        on = ctypes.c_int(1)
        return not user32.SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION, 0, ctypes.byref(on), 0) or bool(on.value)
    except (OSError, AttributeError):
        return True


def motion_on(setting) -> bool:
    """Whether the window may move (setting ``ui_motion``): "on", "off", anything else = as Windows says."""
    return setting == "on" or (setting != "off" and windows_animates())


class TourMixin:
    def _tour_init(self):
        """What the layer asks the App (its window was just made)."""
        layer = self.qt.tour
        layer.motion = lambda: motion_on(self.settings.get("ui_motion", "auto"))
        layer.model_key = lambda name: str(getattr(self, name, ""))
        layer.fact = lambda name: self._tour_facts().get(name, "")

    def _tour_facts(self) -> dict:
        """The fields a station's text may hold (Station.facts)."""
        return {}

    def _tour_front(self) -> bool:
        """DBD is in front (the window's title and class only, like the questions of the program)."""
        return self.game is not None and not self.simulate and is_game_window(foreground_root())

    def _tour_start(self, chapter, at: str = "", by_itself: bool = False) -> bool:
        """Show a chapter (its id, or a tour.Chapter in tests). ``by_itself``: nobody asked for it – never while DBD runs."""
        if isinstance(chapter, str):
            chapter = tour.chapter(chapter)
        if chapter is None or self.qt is None or (by_itself and self.game is not None and not self.simulate):
            return False
        self.qt.tour.set_state(self._tour_front(), self.qt.message.isVisible())
        return self.qt.tour.begin(chapter, at)

    def _tour_event(self, what, chapter_id, station):
        """The layer reports: "at", "skipped", "done" ("broken": an error closed it – nothing is remembered of that)."""
        new = tour.changes(chapter_id, what, station, self.settings.get("tour_seen") or [])
        for key, value in new.items():
            if self.settings.get(key) != value:
                self.settings.set(key, value)
                self._save_soon()

    def _tour_tick(self):
        layer = self.qt.tour
        if layer.running():
            layer.set_state(self._tour_front(), self.qt.message.isVisible())
