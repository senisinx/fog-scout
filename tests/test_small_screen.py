"""A small DBD window hides the overlay (1.8.62) – a small screen that DBD fills does not (2.0)."""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout.app_place import OverlayPlacement, small_window  # noqa: E402
from fogscout.capture import GameWindow  # noqa: E402


class _Place(OverlayPlacement):
    def __init__(self, game, on=True):
        self.game, self.settings, self.said = game, {"overlay_small_off": on}, []

    def _log(self, text, *_a, **_k):
        self.said.append(text)


def _window(w, h, monitor, x=0, y=0, outer=None):
    return GameWindow(1, "DeadByDaylight", x, y, w, h, client=(x, y, w, h), outer=outer, monitor=monitor)


@pytest.mark.parametrize("game", [
    _window(1366, 768, (0, 0, 1366, 728)),                                     # a laptop, windowed fullscreen
    _window(1280, 800, (0, 0, 1280, 800)),                                     # 16:10, narrower than 16:9
    _window(1920, 1200, (1920, 0, 1920, 1160), x=1920),                        # … on the second screen
    _window(1600, 829, (0, 0, 1600, 860), y=31, outer=(0, 0, 1600, 860)),      # maximised with its title bar
], ids=["laptop", "16:10", "second", "maximised"])
def test_dbd_that_fills_a_small_screen_keeps_the_overlay(game):
    place = _Place(game)
    assert small_window(game.width, game.height) and not place._small_off() and not place.said


@pytest.mark.parametrize("game", [
    _window(1714, 1360, (0, 0, 3440, 1400)),                                   # the user's window beside others
    _window(1600, 900, (0, 0, 1920, 1040)), _window(1600, 900, None),
], ids=["half", "window", "unknown"])
def test_a_small_window_on_a_larger_screen_hides_it_as_before(game):
    place = _Place(game)
    assert place._small_off() and len(place.said) == 1 and not _Place(game, on=False)._small_off()
