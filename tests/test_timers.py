"""1.57.116: the overlay element "Timer" – the durations from perkdata.json, the countdown board, the card (never
breathes), the preview and the App placing it like the charts (in a bar, on nothing else) and starting it by hotkey."""
import json
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import charts, layout, timers  # noqa: E402
from fogscout.app_timers import look_of, picture  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402

WHOLE_APP = pytest.mark.skipif(sys.platform == "win32", reason="Linux: the Windows job tests the native parts")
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
        sizes.add(charts.draw(timers.rows(o, b, now), timers.card_width(o, 1440, 400), look).size)
    sizes.add(charts.draw(timers.rows(o, None, 0.0), timers.card_width(o, 1440, 400), look).size)
    assert len(sizes) == 1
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
