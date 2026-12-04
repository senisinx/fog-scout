"""1.57.116: the overlay element "Timer" – the durations from perkdata.json, the countdown board, the card (never
breathes), the preview and the App placing it like the charts (in a bar, on nothing else) and starting it by hotkey."""
import json
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import charts, layout, timers  # noqa: E402
from fogscout.app_timers import card_size, draw, look_of, picture  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402

WHOLE_APP = pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_the_durations_come_from_the_data_file_with_their_wiki_entry():
    """Highest tier as the wiki has it (read 2026-12-01) – a perk the tool watches has its name in the entry."""
    p = timers.presets()
    assert {k: v.seconds for k, v in p.items()} == {"unhook": 10, "bt": 20, "ds": 60, "otr": 40, "grip": 30}
    with open(os.path.join(ROOT, "fogscout", "perkdata.json"), encoding="utf-8") as fh:
        raw = json.load(fh)["timers"]
    assert all(e.get("patch") and e.get("source") for e in raw)
    assert {e["id"] for e in raw if "perk" in e} == {"bt", "ds", "otr", "grip"}       # the basekit has no perk
    assert set(p) == set(timers.LABELS)


def test_the_slots_take_known_timers_only_and_the_own_one_is_clamped():
    o = {}
    assert timers.slots(o) == timers.DEFAULT_SLOTS
    assert timers.slots({"timer_slots": ["ds", "nonsense", 3]}) == ["ds", "", "", ""]
    assert timers.slots({"timer_slots": "ds"}) == timers.DEFAULT_SLOTS
    assert timers.own_seconds({"timer_own_s": 99999}) == 3600 and timers.own_seconds({"timer_own_s": "x"}) == 90
    assert timers.own_seconds({"timer_own_s": 0}) == 1
    assert timers.own_name({"timer_own_name": "  pallet   stun  "}) == "PALLET S"
    assert timers.own_name({}) == "TIMER"
    assert timers.slots(DEFAULTS["overlay"]) == DEFAULTS["overlay"]["timer_slots"]


def test_the_board_counts_down_holds_at_zero_rings_once_and_starts_again():
    b = timers.TimerBoard()
    assert b.left(0, 0.0) is None and not b.running(0.0)
    b.start(0, 10, 100.0)
    assert b.left(0, 104.2) == pytest.approx(5.8) and b.running(104.2)
    assert b.rang(105.0) == []
    assert b.left(0, 111.0) == 0.0 and b.rang(111.0) == [0] and b.rang(112.0) == []      # once
    assert b.left(0, 110.0 + timers.DONE_HOLD_S + 0.1) is None                         # back to idle
    b.start(1, 30, 200.0)
    b.start(1, 30, 210.0)                                                               # a second press: again
    assert b.left(1, 215.0) == pytest.approx(25.0)
    b.start(9, 30, 0.0)                                                                 # no such slot
    b.start(2, 0, 0.0)                                                                  # no time
    assert b.left(9, 1.0) is None and b.left(2, 1.0) is None
    b.clear()
    assert b.left(1, 215.0) is None and not b.running(215.0)


def test_the_clock_rounds_up_and_keeps_its_form():
    assert [timers.clock(s) for s in (0, 0.2, 9.0, 59.4, 60, 3600)] == ["0:00", "0:01", "0:09", "1:00", "1:00",
                                                                      "60:00"]


def test_the_rows_are_one_per_slot_set_and_the_same_timer_twice_is_numbered():
    o = {"timer_slots": ["ds", "", "ds", "own"], "timer_own_name": "gens", "timer_own_s": 45}
    b = timers.TimerBoard()
    b.start(2, 60, 0.0)
    rows = timers.rows(o, b, 12.5)
    assert [r.title for r in rows] == ["DS 1", "DS 2", "GENS"]
    assert rows[0].value == "–" and rows[0].data == ()
    assert rows[1].value == "0:48" and rows[1].data == (47.5,) and rows[1].hi == 60
    assert rows[2].hi == 45
    assert timers.rows({"timer_slots": ["", "", "", ""]}, b, 0.0) == []
    assert timers.sample(DEFAULTS["overlay"])[0].value != "–"                           # the preview shows one running


def test_the_card_never_breathes_whatever_runs():
    """Idle, running, at 0:00 or at 60:00 – the same size; only the size setting changes it."""
    o = dict(DEFAULTS["overlay"], timer_slots=["unhook", "bt", "ds", "own"], timer_own_s=3600)
    look = look_of(o, (201, 162, 39, 255))
    sizes = set()
    for now in (0.0, 1.0, 9.9, 20.0, 59.0, 3599.0):
        b = timers.TimerBoard()
        for i, s in enumerate((10, 20, 60, 3600)):
            b.start(i, s, 0.0)
        sizes.add(draw(o, timers.rows(o, b, now), timers.card_width(o, 1440, 400), look).size)
    sizes.add(draw(o, timers.rows(o, None, 0.0), timers.card_width(o, 1440, 400), look).size)
    assert len(sizes) == 1 and sizes == {card_size(timers.rows(o, None, 0.0), timers.card_width(o, 1440, 400))}
    bigger = dict(o, timers_scale=1.5)
    assert timers.card_width(bigger, 1440, 1000) > timers.card_width(o, 1440, 1000)
    assert timers.card_width(bigger, 1440, 100) == 100                                   # never wider than the room
    for style in charts.LOOKS:
        assert picture(dict(o, timers_look=style), timers.sample(o), 1440, 400, "#c9a227").size == \
            next(iter(sizes))


def test_the_preview_stacks_the_timers_in_a_bar_on_nothing_else():
    from fogscout import preview
    o = dict(DEFAULTS["overlay"], show_timers=True)
    items = timers.sample(o)
    out, map_rect = preview.layers(3440, 1440, o, "right", [], None, None, "", {}, 0.36, timers=(
        lambda gh, avail: picture(o, items, gh, avail, "#c9a227")))
    boxes = {n: (x, y, img.width, img.height) for n, img, x, y in out}
    assert "timers" in boxes
    x, y, w, h = boxes["timers"]
    bar = layout.bar_width(3440, 1440)
    assert x + w <= bar or x >= 3440 - bar
    for n, b in boxes.items():
        if n != "timers":
            assert not layout.boxes_overlap(boxes["timers"], b), n


@WHOLE_APP
def test_the_app_starts_a_timer_by_hotkey_shows_it_in_a_bar_and_hides_it_with_the_switch(tmp_path):
    """The App with real drawing windows: a hotkey starts slot 2 (Decisive Strike), the card stands in a black bar on
    no other element and counts down; the hotkey does nothing with the element off; the switch hides the card and
    the worker no longer blacks it out."""
    from fogscout.app import App
    from test_info_apart import _DrawWin
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "right", "overlay": {
        "show_timers": True, "fade": False}}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win, app.timers_win = _DrawWin("HEUTE"), _DrawWin("MUSIK"), _DrawWin("TIMER")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30                    # "Overlay testen": no DBD window needed
        app._forced = True
        app.show_map("shattered-square", 1, "auto")
        app._hist = {"t": time.time() - 30, "map_id": "shattered-square", "role": "killer"}
        app._hotkey("timer_3")
        assert app._timer_board.left(2, time.time()) == pytest.approx(60, abs=1)
        for _ in range(3):
            app._place_overlay()
        win = app.timers_win
        assert win.shown and win.size[0] > 0 and app.worker.timers_rect is not None
        x, y, w, h = (*win.at, *win.size)
        bar = layout.bar_width(3440, 1440)
        assert x + w <= bar or x >= 3440 - bar
        assert 0 <= y and y + h <= 1440
        for other in (app.hud, app.today_win, app.media_win, app.info_win):
            if other.shown:
                assert not layout.boxes_overlap((x, y, w, h), (*other.at, *other.size))
        assert not layout.boxes_overlap((x, y, w, h), app._last_place)
        app._hotkey("timer_clear")
        assert app._timer_board.left(2, time.time()) is None
        app._el_show_switch("timers", False)
        assert app.settings["overlay"]["show_timers"] is False
        app._hotkey("timer_1")
        assert app._timer_board.left(0, time.time()) is None                            # off: the key does nothing
        app._hist = None
        app._place_overlay()
        assert not win.shown and app.worker.timers_rect is None
    finally:
        app.quit()


# ------------------------------------------------------------------ 1.57.117: the 1v1 chase clock
def test_the_chase_clock_runs_one_side_swaps_and_keeps_the_last_times():
    c = timers.Chase()
    assert not c.running() and c.now(0, 5.0) is None
    assert c.toggle(10.0) is None and c.running()
    assert c.now(0, 25.5) == pytest.approx(15.5)
    assert c.toggle(30.0) == pytest.approx(20.0) and not c.running()
    c.swap(31.0)
    assert c.side == 1
    c.toggle(40.0)
    c.swap(52.0)                                           # a running chase is stopped and counted first
    assert c.side == 0 and c.times == [pytest.approx(20.0), pytest.approx(12.0)]
    assert c.take_done() == [(0, 20.0), (1, 12.0)] and c.take_done() == []
    c.toggle(0.0)
    assert c.toggle(99999.0) == timers.CHASE_MAX_S                 # a forgotten stop does not count for hours
    c.reset()
    assert c.side == 0 and c.times == [None, None] and not c.running()


def test_the_chase_figures_and_tones():
    assert [timers.chase_clock(s) for s in (0, 9.94, 61.25, 3600)] == ["0:00.0", "0:09.9", "1:01.2", "60:00.0"]
    assert timers.chase_tone(50, 48.3) == "good" and timers.chase_tone(41, 48.3) == "warn"
    assert timers.chase_tone(30, 48.3) == "bad" and timers.chase_tone(30, None) == "" == timers.chase_tone(None, 3)


def test_the_score_counts_each_pair_of_chases_for_the_longer_one():
    """1.57.125: both sides chased once – the longer chase wins the pair; a tie gives nobody a point; reset clears it."""
    c = timers.Chase()
    c.toggle(0.0)
    c.toggle(40.0)                                         # me: 40 s
    assert c.score == [0, 0]
    c.swap(41.0)
    c.toggle(50.0)
    c.toggle(80.0)                                         # opponent: 30 s
    assert c.score == [1, 0]
    c.swap(81.0)
    c.toggle(90.0)
    c.toggle(110.0)                                        # me: 20 s
    c.swap(111.0)
    c.toggle(120.0)
    c.toggle(145.0)                                        # opponent: 25 s
    assert c.score == [1, 1]
    c.swap(146.0)
    c.toggle(150.0)
    c.toggle(160.0)
    c.swap(161.0)
    c.toggle(170.0)
    c.toggle(180.0)                                        # 10 s each: nobody
    assert c.score == [1, 1]
    c.reset()
    assert c.score == [0, 0] and c.times == [None, None]


def test_the_1v1_board_never_breathes_and_stands_at_the_top():
    from fogscout import duel
    o = dict(DEFAULTS["overlay"])
    h = duel.height(o, 1440)
    sizes = set()
    c = timers.Chase()
    sizes.add(duel.picture(c, 0.0, h).size)                # nothing yet
    sizes.add(duel.picture(*duel.sample(), h).size)
    c.toggle(0.0)
    c.score = [12, 99]
    sizes.add(duel.picture(c, 3599.9, h).size)             # 59:59.9 running, big score
    sizes.add(duel.picture(c, 3599.9, h, labels=("A" * 12, "B" * 12), editing=False).size)
    assert len(sizes) == 1 and next(iter(sizes)) == duel.size(h) == (int(h * duel.WIDTH), int(h * duel.TALL))
    assert duel.height(dict(o, duel_scale=2.0), 1440) == 2 * h and duel.height(dict(o, duel_scale=9), 1440) == 2 * h
    game = (440, 0, 2560, 1440)                            # the 16:9 picture inside a 3440 window
    x, y = duel.xy("top", game, (480, 108))
    assert x == 440 + (2560 - 480) // 2 and y == int(1440 * duel.TOP)
    assert y > 50                                          # below DBD's Endgame bar (y 44…50, hookstate.EG_BAND)
    assert duel.xy("custom", game, (480, 108), [0.0, 0.0]) == (440, 0)      # never outside the window
    assert duel.names(o) == ("ICH", "GEGNER")
    assert duel.names(dict(o, duel_me="  saru  ", duel_them="x" * 30)) == ("SARU", "X" * duel.NAME_CHARS)


def test_the_last_pair_shows_win_and_lose_and_each_side_has_its_colour():
    """1.57.129 (user: "Win/Lose anzeigen nach Farben, linker Spieler andere Farbe als rechter"): a decided pair
    leaves its result until the next chase starts – the winner's time green, the loser's red; each side keeps its
    own colour (its edge of the board and its number of the score); a long name gives way to WIN / LOSE."""
    from fogscout import duel
    c = timers.Chase()
    c.toggle(0.0)
    c.toggle(40.0)                                         # me: 40 s – one side alone decides nothing
    assert c.result is None
    c.swap(41.0)
    c.toggle(50.0)
    c.toggle(80.0)                                         # opponent: 30 s
    assert c.result == 0 and c.score == [1, 0]
    h = 108
    pic = duel.picture(c, 81.0, h).convert("RGB")
    w = pic.width

    def has(colour, box):
        return any(max(abs(a - b) for a, b in zip(px, colour[:3])) < 30
                   for px in pic.crop(box).get_flattened_data())
    left, right = ((0, int(h * 0.45), w // 2 - int(h * 0.6), int(h * 0.95)),            # above the record row
                   (w // 2 + int(h * 0.6), int(h * 0.45), w, int(h * 0.95)))
    assert has(duel.WIN, left) and not has(duel.LOSE, left)               # my time green …
    assert has(duel.LOSE, right) and not has(duel.WIN, right)             # … the opponent's red
    assert pic.getpixel((2, h // 2)) == duel.SIDE_COLOURS[0][:3]          # each side's edge in its colour
    assert pic.getpixel((w - 3, h // 2)) == duel.SIDE_COLOURS[1][:3]
    assert duel.SIDE_COLOURS[0] != duel.SIDE_COLOURS[1] and not {duel.WIN, duel.LOSE} & set(duel.SIDE_COLOURS)
    c.toggle(90.0)                                         # the next chase starts: WIN / LOSE goes away
    assert c.result is None
    c.toggle(100.0)
    c.swap(101.0)
    c.toggle(110.0)
    c.toggle(120.0)                                        # 10 s each: a draw
    assert c.result == -1 and c.score == [1, 0]
    c.reset()
    assert c.result is None
    # a long name is cut so that it never runs into the score
    c.times, c.result = [52.4, 48.3], 1
    from PIL import ImageDraw, Image
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    font = duel._font(int(h * 0.17))
    cut = duel._fit(d, "W" * 12, font, 80)
    assert cut.endswith("…") and d.textlength(cut, font=font) <= 80 and duel._fit(d, "ICH", font, 80) == "ICH"
    assert duel.picture(c, 0.0, h, labels=("W" * 12, "M" * 12)).size == duel.size(h)


def test_the_old_chase_switch_becomes_the_element():
    from fogscout.config import _load
    assert _load({"overlay": {"chase_on": True}})["overlay"]["show_duel"] is True
    loaded = _load({"overlay": {"chase_on": False}})["overlay"]
    assert loaded["show_duel"] is False and "chase_on" not in loaded
    assert _load({"overlay": {"show_duel": True, "chase_on": False}})["overlay"]["show_duel"] is True


@WHOLE_APP
def test_the_app_counts_a_stopped_chase_for_the_open_round(tmp_path):
    from fogscout.app import App
    from fogscout.dashboard import tiles
    from fogscout import history
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "overlay": {
        "show_timers": True, "chase_on": True}}), encoding="utf-8")       # 1.57.125: becomes show_duel
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app._hist = {"t": time.time() - 120, "map_id": "shattered-square", "map": "Shattered Square",
                     "role": "survivor"}
        app._hotkey("chase_toggle")
        app._chase.started -= 33.0                         # as if it ran 33 s
        app._hotkey("chase_toggle")
        app._hotkey("chase_swap")
        assert app._chase.side == 1 and app._hist["chases"][0][0] == 0
        assert app._hist["chases"][0][1] == pytest.approx(33.0, abs=0.5)
        app._hist_close(time.time())
        got = history.load(app._hist_path())
        assert got and got[-1].chases[0][0] == 0
        assert any(t.title == "Ø Chase" for t in tiles(got, []))
        app.settings["overlay"]["show_duel"] = False
        app._hotkey("chase_toggle")
        assert not app._chase.running()                    # off: the key does nothing
    finally:
        app.quit()


def test_each_side_shows_its_record_under_its_time():
    """1.57.142 (user: "Win und Lose vom jeweiligen Spieler unter dem Timer"): under each time that side's record –
    its wins green, its losses red (wins = its score, losses = the other's); dim while no pair was decided; the
    board keeps its size whatever the record."""
    from fogscout import duel
    h = 108
    c = timers.Chase()
    c.score = [3, 0]
    pic = duel.picture(c, 0.0, h).convert("RGB")
    w, ph = pic.size

    def has(colour, box):
        return any(max(abs(a - b) for a, b in zip(px, colour[:3])) < 30
                   for px in pic.crop(box).get_flattened_data())
    left, right = (0, int(h * 0.95), w // 2, ph), (w // 2, int(h * 0.95), w, ph)
    assert has(duel.WIN, left) and has(duel.LOSE, right)                  # me: 3 won; the opponent: 3 lost
    blank = duel.picture(timers.Chase(), 0.0, h).convert("RGB")
    assert not any(max(abs(a - b) for a, b in zip(px, col[:3])) < 30
                   for col in (duel.WIN, duel.LOSE)
                   for px in blank.crop((0, int(h * 0.95), w, ph)).get_flattened_data())
    c.score = [99, 99]
    assert duel.picture(c, 0.0, h).size == duel.picture(timers.Chase(), 0.0, h).size == duel.size(h)


class _Board:
    """A window like HudWindow, as far as TimersCard._duel_place uses it."""
    def __init__(self):
        self.shown, self.editing, self.size, self.at, self.opacity, self._key = False, False, (0, 0), None, 1.0, None

    def set_editing(self, on):
        self.editing = bool(on)

    def set_picture(self, pic, key):
        self.size, self._key = pic.size, key

    def show_at(self, x, y):
        self.shown, self.at = True, (x, y)

    def hide(self):
        self.shown = False


def _duel_app(**overlay):
    from types import SimpleNamespace
    from fogscout.app_timers import TimersCard

    class Stub(TimersCard):
        def _el_locked(self, name):
            return False

        def _game_rect(self):
            return (0, 0, 3440, 1440)

        def _skin_accent(self):
            return "#c8a04a"

        def _fade_show(self, name, on, restart=False):
            pass

        def _fade_hide(self, name, on):
            self.duel_win.hide()

        def _el_show(self, name, win, x, y, size):
            win.show_at(x, y)
            return (int(x), int(y), int(size[0]), int(size[1]))

    app = Stub()
    app.settings = {"overlay": dict(DEFAULTS["overlay"], show_duel=True, **overlay)}
    app.overlay = SimpleNamespace(editing=False)
    app.worker = SimpleNamespace(duel_rect=None)
    app.duel_win, app.game, app._hist, app._forced = _Board(), object(), None, False
    app._chase = timers.Chase()
    return app


def test_the_1v1_board_stays_while_its_switch_is_on():
    """1.57.152 (user: "Das 1v1 Overlay soll immer angezeigt werden wenn es auf an ist und nicht wieder
    verschwinden"): no round open and the clock at rest (lobby, menus, after the round) – the board stands all the
    same, with the real clock, and the worker knows its box; only the switch and a missing DBD window take it away."""
    app = _duel_app()
    app._duel_place()
    win = app.duel_win
    assert win.shown and app.worker.duel_rect == win.at + win.size
    assert win._key[1] == (None, None) and win._key[4] == (0, 0)          # the real clock: nothing timed yet
    app._hist = {"t": time.time(), "map": "x"}                            # a round opens and closes again …
    app._duel_place()
    app._hist = None
    app._duel_place()
    assert win.shown and app.worker.duel_rect is not None                 # … the board never left
    app._chase.score = [2, 1]
    app._forced = True                                                    # "Overlay testen": still the real score
    app._duel_place()
    assert win._key[4] == (2, 1)
    app._forced = False
    app.game = None                                                       # DBD's window is gone: nothing to stand on
    app._duel_place()
    assert not win.shown and app.worker.duel_rect is None
    app.game = object()
    app._duel_place()
    assert win.shown
    app.settings["overlay"]["show_duel"] = False                          # the switch off
    app._duel_place()
    assert not win.shown and app.worker.duel_rect is None
