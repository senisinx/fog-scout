"""FSC-0104 (user's 1987×1117 window: "hier war die Position erst richtig vom Loadout, danach …"): the loadouts stand at
DBD's list and stay there; when the points made the infos bigger, they were pushed down onto the names."""
import dataclasses
import time
from types import SimpleNamespace

from PIL import Image

from fogscout import layout, scoreview
from fogscout.app_layout import LayoutMemory
from fogscout.app_loadouts import SAMPLE, LoadoutsCard
from fogscout.app_overlay import OverlayTab
from fogscout.app_sysinfo import SysInfo
from fogscout.config import DEFAULTS
from fogscout.overlay_win32 import PictureOverlay

import test_uimodel
from test_info_apart import _DrawWin

app_root = test_uimodel.app_root                 # the same fixture (a program folder with maps for the App)

GAME = (0, 0, 1987, 1117)
MAP = (0, 0, 362, 397)                       # as measured in the recording of that round
LOADOUTS = (275, 529, 194, 202)
SMALL, BIG = (347, 402, 122, 98), (318, 402, 181, 158)      # the infos without and with the points
NAME = {"loadouts_pos": "name"}


def moved(box, shift):
    return (box[0] + shift[0], box[1] + shift[1], box[2], box[3])


def at(boxes, keep=(), o=None, game=GAME, fixed=(MAP,)):
    held = layout.held_at_list(o or NAME, dict(boxes).get("loadouts"), fixed, game)
    shift = layout.resolve(boxes, list(fixed), game, None, 9, keep=keep, held=held)
    return {n: moved(b, shift.get(n, (0, 0))) for n, b in boxes}


def test_the_infos_grown_by_the_points_do_not_push_the_loadouts_off_the_list():
    for keep in ((), {"text"}):                                  # automatic and dropped there by hand
        for box in (SMALL, BIG):
            got = at([("text", box), ("loadouts", LOADOUTS)], keep)
            assert got["loadouts"] == LOADOUTS
            assert not layout.boxes_overlap(got["text"], LOADOUTS) and not layout.boxes_overlap(got["text"], MAP)
            assert got["text"][1] == box[1] and got["text"][0] >= box[0]       # aside, not half a screen down


def test_what_does_not_touch_the_loadouts_stands_as_before():
    boxes = [("hud", (1700, 400, 200, 60)), ("text", (1700, 430, 180, 60)), ("loadouts", LOADOUTS)]
    assert at(boxes) == {n: moved(b, layout.resolve(boxes, [MAP], GAME, None, 9).get(n, (0, 0))) for n, b in boxes}


def test_loadouts_at_an_own_place_in_a_bar_or_on_the_map_are_not_held():
    game = (0, 0, 3440, 1440)
    assert layout.held_at_list({"loadouts_pos": "custom"}, LOADOUTS, [MAP], GAME) == {}
    assert layout.held_at_list(NAME, (100, 700, 200, 300), [], game) == {}           # in the black bar
    assert layout.held_at_list(NAME, (300, 300, 200, 200), [MAP], GAME) == {}        # on the map: they make way
    assert layout.held_at_list(NAME, None, [MAP], GAME) == {}
    assert layout.held_at_list({"loadouts_pos": "hud"}, LOADOUTS, [MAP], GAME) == {"loadouts": (LOADOUTS, "left")}


class _Overlay(PictureOverlay):
    """The overlay's content without a window."""
    def _push(self, pos=None): pass
    def _show_window(self): pass
    def _hide_window(self): pass
    def _apply_editing(self): pass
    def _raise(self): pass
    def _destroy_window(self): pass
    def hwnd(self): return 0
    def is_visible(self): return True


class _Placer(SysInfo, OverlayTab, LoadoutsCard, LayoutMemory):
    """The placing of map, infos and loadouts as in the App, in the user's window, without windows or threads."""

    def __init__(self, **o):
        self.settings = {"overlay": dict(DEFAULTS["overlay"], show_loadouts=True, loadouts_pos="name", fade=False,
                                         info_xy=[0.205, 0.43], info_pos="custom", show_score=True, **o),
                         "score_track": True, "sysinfo": "off"}
        self.root = SimpleNamespace(after=lambda *a: None, after_cancel=lambda *a: None)
        self.worker = SimpleNamespace(overlay_rect=MAP, info_rect=None, loadouts_rect=None, loadouts_wanted=False)
        self.overlay = _Overlay(self.root)
        self.overlay._frames, self.overlay._shown = [(Image.new("RGBA", (10, 10)), 0)], True
        self.info_win, self.loadouts_win = _DrawWin("INFOS"), _DrawWin("LOADOUTS")
        self.board, self._fades = None, {}
        self._el_orig, self._el_shift = {}, {}
        self.overlay.set_rec(True)

    def _game_rect(self):
        return GAME

    def _text_height(self, gh):
        return 430

    def _locked_names(self):
        return ()

    def _loadouts_board(self):
        return self.board, False

    def score(self, totals):
        self.overlay.set_score(scoreview.for_overlay(totals) if totals else ())

    def tick(self):
        self._el_orig = {}
        self._info_card(1117, 13, 0)
        self._info_place(MAP, *GAME, 13, False)
        self._loadouts_place()
        self._el_resolve()
        info = (*self.info_win.at, *self.info_win.size)
        lo = (*self.loadouts_win.at, *self.loadouts_win.size) if self.loadouts_win.shown else None
        assert self.worker.info_rect == info and self.worker.loadouts_rect == lo       # blacked out where they are
        return info, lo


def _read():
    rows = [dataclasses.replace(r, hud=(135 / 1987, (563 + 92 * i) / 1117, 56 / 1117))
            for i, r in enumerate(SAMPLE.others)]
    return dataclasses.replace(SAMPLE, rows=tuple(rows))


ZERO = {"objective": 0, "survival": 0, "altruism": 0, "boldness": 0}
FULL = {"objective": 10000, "survival": 7000, "altruism": 5200, "boldness": 1900}


def test_neither_the_loadouts_nor_the_infos_move_when_the_points_come():
    app = _Placer()
    app.overlay.set_timer("00:14")
    app.board = _read()
    seen = []
    for totals in ({}, ZERO, FULL):
        app.score(totals)
        for _ in range(3):
            info, lo = app.tick()
        assert not layout.boxes_overlap(info, lo) and not layout.boxes_overlap(info, MAP), (info, lo)
        seen.append((info, lo))
    assert seen[0][0][3] < seen[1][0][3]                                    # the points did make the infos taller
    assert len({lo for _i, lo in seen}) == 1                                # the loadouts stay …
    assert len({i[1] for i, _lo in seen}) == 1                              # … the infos grow where they are
    middles = [i[0] + i[2] / 2 for i, _lo in seen]
    assert max(middles) - min(middles) <= 1


def test_from_the_second_round_on_the_infos_stand_aside_before_the_loadouts_are_read():
    app = _Placer()
    app.overlay.set_timer("00:02")
    first = app.tick()[0]
    app.board = _read()
    aside = app.tick()[0]
    assert aside[0] > first[0]                                              # the first time they step aside once
    app.board = None                                                        # the next round, nothing read yet
    assert app.tick() == (aside, None)
    app.settings["overlay"]["show_loadouts"] = False                        # the element off: back to its place
    assert abs(app.tick()[0][0] - first[0]) <= 1


def test_the_whole_app_places_them_apart(app_root):
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.info_win, app.loadouts_win = _DrawWin("INFOS"), _DrawWin("LOADOUTS")
        app._game_rect = lambda: GAME
        app._force_until, app._forced = time.time() + 60, True
        app.settings["overlay"].update(show_loadouts=True, loadouts_pos="name", info_pos="custom",
                                       info_xy=[0.205, 0.43], fade=False, show_score=True)
        app.show_map("grim-pantry", 0, "auto")
        places = []
        for totals in ({}, ZERO, FULL):
            app._score_now = totals
            app._update_score()
            for _ in range(3):
                app._place_overlay()
            info, lo = (*app.info_win.at, *app.info_win.size), (*app.loadouts_win.at, *app.loadouts_win.size)
            assert app.loadouts_win.shown and not layout.boxes_overlap(info, lo), (info, lo)
            places.append(lo)
        assert len(set(places)) == 1
    finally:
        app.quit()
