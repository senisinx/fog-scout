"""1.46 (user: "Overlay-Steuerung grundlegend modernisieren … das Overlay-Fenster ist sehr klein"): the overlay
editor's App side – the list of elements (pick, eye, lock), the quick places, the lock in the preview and in the
game, the focus view, old settings without a lock, the switches that were never shown."""
import json
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import layout, layoutmem  # noqa: E402

import test_uimodel  # noqa: E402
from test_info_apart import _DrawWin  # noqa: E402

app_root = test_uimodel.app_root                 # the same fixture (a program folder with maps for the App)
GAME = (0, 0, 3440, 1440)


def _app(app_root):
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app._game_rect = lambda: GAME
    return app


def _layer(app, name):
    return {n: (x, y, w, h) for n, x, y, w, h in app._preview_data()["layers"]}.get(name)


def test_the_game_snap_distance_grows_with_the_game_picture():
    assert [layoutmem.snap_game_tol(h) for h in (1440, 1080, 2160, 200)] == [10, 8, 15, 4]
    # snap_on_screen without a tolerance takes the game's own one: 14 px off the centre snaps at 4K, not at 1080p
    big = layoutmem.snap_on_screen((0, 0, 3840, 2160), 0, [], (1920 - 50 - 14, 500, 100, 50))
    small = layoutmem.snap_on_screen((0, 0, 1920, 1080), 0, [], (960 - 50 - 14, 500, 100, 50))
    assert big[2] == 1920 and small[2] is None


def test_old_settings_get_no_locks_and_keep_every_place(app_root):
    """No new settings version: the defaults fill "locked"; positions and per-size layouts stay as they were."""
    old = {"settings_version": 13, "sysinfo": "custom", "sysinfo_pos": [0.98, 0.38],
           "overlay": {"anchor": "custom", "pos_x": 0.01, "pos_y": 0.2, "media_pos": "custom", "media_xy": [0.9, 0.8]},
           "layouts": {"3440x1440": {"overlay": {"anchor": "custom", "pos_x": 0.01}}}, "layout_key": "3440x1440"}
    with open(app_root / "settings.json", "w", encoding="utf-8") as fh:
        json.dump(old, fh)
    app = _app(app_root)
    try:
        o = app.settings["overlay"]
        assert o["locked"] == [] and app._locked_names() == set()
        assert (o["anchor"], o["pos_x"], o["pos_y"], o["media_xy"]) == ("custom", 0.01, 0.2, [0.9, 0.8])
        assert app.settings["sysinfo_pos"] == [0.98, 0.38] and app.settings["layouts"]["3440x1440"]["overlay"]
        o["locked"] = "map"                                  # a hand-edited, broken value: nothing locked
        assert app._locked_names() == set()
        o["locked"] = ["map", "nonsense"]
        assert app._locked_names() == {"map"}
    finally:
        app.quit()


def test_the_list_picks_shows_hides_and_locks_through_the_known_switches(app_root):
    from fogscout.app_qt import ui_shown
    app = _app(app_root)
    try:
        for key in ("ov.master", "ov.small_off", "ov.per_size_hint"):       # were registered but never shown
            assert ui_shown(app._qt_reg[key]), key
        data = app._elements_data()
        assert data["order"] == ["map", "text", "hud", "today", "music", "inputs", "loadouts", "charts",
                                 "timers", "duel"]                                          # 1.57.73, 1.57.116, 1.57.125
        assert data["rows"]["map"]["shown"] and not data["rows"]["inputs"]["shown"]
        assert data["rows"]["text"]["shown"] and data["rows"]["map"]["place"] == "automatisch"
        app._elements_act(("select", "music"))
        assert app._sel == "music" and app._elements_data()["selected"] == "music"
        app._elements_act(("show", "music", False))
        assert app.settings["overlay"]["show_media"] is False and not app.media_var.get()
        app._elements_act(("show", "music", True))
        assert app.settings["overlay"]["show_media"] is True
        side = app.settings["sysinfo"]
        app._elements_act(("show", "hud", False))
        assert app.settings["sysinfo"] == "off"
        app._elements_act(("show", "hud", True))
        assert app.settings["sysinfo"] == side                                 # back where it was
        app._elements_act(("show", "map", False))
        assert app.settings["overlay"]["show_map"] is False
        app._elements_act(("show", "map", True))
        app._elements_act(("show", "text", False))                         # 1.57.49: "Infos" have a switch too
        assert app.settings["overlay"]["show_info"] is False and not app.overlay.show_info
        assert not app._elements_data()["rows"]["text"]["shown"]
        app._elements_act(("show", "text", True))
        assert app.settings["overlay"]["show_info"] is True and app.overlay.show_info
        app._elements_act(("lock", "today", True))
        assert app.settings["overlay"]["locked"] == ["today"] and app._elements_data()["rows"]["today"]["locked"]
        app._elements_act(("lock", "today", False))
        assert app.settings["overlay"]["locked"] == []
        app._elements_act(("lock", "nonsense", True))
        assert app.settings["overlay"]["locked"] == []
    finally:
        app.quit()


def test_a_locked_element_is_not_moved_in_the_preview_but_can_be_put_back(app_root):
    app = _app(app_root)
    try:
        o = app.settings["overlay"]
        app.toggle_edit()
        app._lock_toggle("music", True)
        before = (o["media_pos"], list(o["media_xy"]))
        app._preview_pick(("place", "music", 100, 100))
        app._select("music")
        app._preview_pick(("nudge", 10, 0))
        app._preview_pick(("resize", "music", 10 ** 6))
        app._anchor_cell(("cell", 0, 0))
        assert (o["media_pos"], list(o["media_xy"])) == before and o.get("media_scale", 1.0) == 1.0
        assert app._anchors_data()["enabled"] is False and app._preview_data()["locked"] == ["music"]
        app._lock_toggle("music", False)
        app._preview_pick(("place", "music", 100, 100))
        assert o["media_pos"] == "custom"
        app._lock_toggle("music", True)
        app._el_reset("music")                                 # the usual place: allowed while locked
        assert o["media_pos"] != "custom"
        app.toggle_edit()
    finally:
        app.quit()


def test_a_locked_window_stays_click_through_while_moving(app_root):
    """In the game: the windows of locked elements are not made grabbable (Qt overlay: transparent for input)."""
    from PySide6.QtCore import Qt
    app = _app(app_root)
    try:
        app.toggle_edit()
        assert app.overlay.editing and app.overlay.grabbable()
        app._lock_toggle("map", True)
        assert app.overlay.editing and not app.overlay.grabbable()          # the moving mode stays on
        if hasattr(app.overlay, "win"):                                    # QtOverlay (Linux)
            assert app.overlay.win.windowFlags() & Qt.WindowTransparentForInput
        app._lock_toggle("map", False)
        assert app.overlay.grabbable()
        app._lock_toggle("map", True)
        app.toggle_edit()
        app.toggle_edit()                                                  # on again: still locked
        assert not app.overlay.grabbable()
        assert app._el_editable("hud") and not app._el_editable("map")
        app.toggle_edit()
        assert not app._el_editable("hud")
    finally:
        app.quit()


def test_the_quick_places_put_every_kind_of_element_where_it_says(app_root):
    """Map corners = its preset anchors; map edges/centre, system values and cards = own places at the cell (with
    the margin) – each one undo step; the grid shows the cell the element is at."""
    app = _app(app_root)
    try:
        o = app.settings["overlay"]
        m = int(GAME[3] * o["margin"])
        app._select("map")
        assert app._anchors_data()["cell"] == "auto"
        app._anchor_cell(("cell", 2, 2))
        assert o["anchor"] == "bottom-right" and app._anchors_data()["cell"] == (2, 2)
        app._anchor_cell(("cell", 1, 0))
        assert o["anchor"] == "custom"
        x, y, w, h = _layer(app, "map")
        assert abs(x + w / 2 - GAME[2] / 2) <= 3 and abs(y - m) <= 10     # the map refits to its room there
        assert app._anchors_data()["cell"] == (1, 0)
        app._select("hud")
        app._anchor_cell(("cell", 0, 2))
        assert app.settings["sysinfo"] == "custom"
        x, y, w, h = _layer(app, "hud")
        assert abs(x - m) <= 3 and abs(y + h - (GAME[3] - m)) <= 3
        app._select("music")
        app._anchor_cell(("cell", 2, 1))
        assert o["media_pos"] == "custom"
        x, y, w, h = _layer(app, "music")
        assert abs(x + w - (GAME[2] - m)) <= 3 and abs(y + h / 2 - GAME[3] / 2) <= 3
        assert app._anchors_data()["cell"] == (2, 1)
        assert layout.own_places(o, app.settings["sysinfo"]) >= {"hud", "music"}
        app.undo_layout()                                      # one step each
        assert o["media_pos"] != "custom"
        app._anchor_cell(("auto",))                            # music is picked: back to its usual place
        app._select("hud")
        app._anchor_cell(("auto",))
        assert app.settings["sysinfo"] != "custom"
    finally:
        app.quit()


def test_focus_ends_when_the_overlay_page_is_left(app_root):
    app = _app(app_root)
    try:
        calls = []
        app.qt.set_focus_nav = lambda on: calls.append(on)
        app.qt.show_page("overlay")
        app._qt_post("act", ("ov.focus_mode", None))           # the button on the page
        app._drain_events()
        assert app._editor_focus and calls[-1] is True
        from fogscout.app_qt import ui_state
        assert ui_state(app._qt_reg["ov.focus_mode"])["pressed"] is True
        assert ui_state(app._qt_reg["ov.edit"])["pressed"] is False
        app._qt_post("page", "stats")
        app._drain_events()
        assert not app._editor_focus and calls[-1] is False
    finally:
        app.quit()


def test_the_quick_place_is_read_from_one_look_at_the_preview(app_root):
    """1.53 (CI failure "assert None == (1, 0)" in the test above): the preview's sample picture is loaded in a
    thread. ``_anchors_data`` took the element's place from one look at the preview and the size for the nine
    quick places from later looks – when the picture arrived in between (the map grows from its lines alone to
    the whole card), place and size did not fit and the grid showed no cell. Now one look serves both."""
    import threading
    app = _app(app_root)
    try:
        app._preview_data()
        for t in threading.enumerate():                    # the sample picture is there
            if t.name == "preview-sample":
                t.join(20)
        real = app._preview_pic
        assert real is not None
        app._preview_pic, app._preview_token = None, object()             # as if the thread were still loading
        app._select("map")
        app._anchor_cell(("cell", 1, 0))
        assert app._anchors_data()["cell"] == (1, 0)
        look, calls = app._preview_data, []

        def arriving():
            """The picture arrives after the first look of the call."""
            calls.append(1)
            data = look()
            app._preview_pic = real
            return data
        app._preview_data = arriving
        assert app._anchors_data()["cell"] == (1, 0) and len(calls) == 1
        app._preview_data = look
        assert _layer(app, "map")[2] > 300 and app._anchors_data()["cell"] == (1, 0)    # and with the picture
        # 1.53.1 (the test above failed once more): putting an element at a quick place took the place from one
        # look and set it with the size of another – with the picture arriving in between the map landed 88 px
        # off the middle. One look for both.
        app._preview_pic, app._preview_token = None, object()
        app._anchor_cell(("cell", 2, 2))
        del calls[:]
        app._preview_data = arriving
        app._anchor_cell(("cell", 1, 0))
        app._preview_data = look
        x, _y, w, _h = _layer(app, "map")
        assert w > 300 and abs(x + w / 2 - GAME[2] / 2) <= 3, (x, w)
        assert app._anchors_data()["cell"] == (1, 0)
    finally:
        app.quit()


def test_infos_off_hide_every_line_and_keep_them_for_later():
    """1.57.49 (user: "Ein/Aus-Knopf für jedes Overlay-Element"): "Infos" off draw no timer, server, record, last round
    or note – not even the placeholder in moving mode – and switched on again they are back without a new set_*."""
    from fogscout import layout
    from fogscout.overlay_win32 import PictureOverlay
    ov = PictureOverlay(None)
    ov.set_timer("3:27")
    ov.set_server("Frankfurt", 31.4)
    ov.set_record("Ø 2,8 Kills")
    ov.set_memo(("Notiz",))
    ov.set_last(("Zuletzt hier",))
    assert ov.has_info() and ov.info_picture(20) is not None
    ov.set_show_info(False)
    assert not ov.has_info() and ov.info_picture(20, placeholder="0:00") is None
    ov.set_timer("3:28")                                         # the App keeps setting them meanwhile
    ov.set_note("unsicher")                                      # the amber warning is no info: it stays
    assert ov._note == "unsicher" and not ov._timer
    ov.set_show_info(True)
    assert (ov._timer, ov._server, ov._ping, ov._record, ov._memo, ov._last) == \
        ("3:28", "Frankfurt", 31, "Ø 2,8 Kills", ("Notiz",), ("Zuletzt hier",))
    o = {"info_pos": "below", "show_map": True}
    assert layout.info_apart(o) and not layout.info_apart(dict(o, show_info=False))   # no room kept for them


@pytest.mark.parametrize("size", [(2560, 1440), (1920, 1080)])
def test_system_values_without_a_black_bar_go_above_the_map_or_say_why_nothing_shows(app_root, size):
    """FSC-0088: on 16:9 "Rechts oben" shows nothing in the match – the switches (list and overview) put them right
    above the map, a place picked by hand says that it is not visible; on ultrawide everything stays."""
    app = _app(app_root)
    try:
        app._game_rect = lambda: (0, 0, *size)
        for last, want in (("", "above"), ("right", "above"), ("left", "above"), ("above", "above"),
                           ("custom", "custom")):
            for switch in (lambda: app._el_show_switch("hud", True), lambda: app.quick_switch("sysinfo", True)):
                app.settings.set("sysinfo", "off")
                app._sysinfo_last = last
                switch()
                assert app.settings["sysinfo"] == want, last
        assert "schwarzer Rand" not in app.sysinfo_hint_var.get()
        app.settings.set("sysinfo", "right")
        app._sysinfo_status()
        assert "kein schwarzer Rand" in app.sysinfo_hint_var.get()
        app.settings["overlay"].update(show_today=True, show_media=True, today_pos="custom", show_charts=False)
        rows = app._elements_data()["rows"]
        assert rows["hud"]["nowhere"] and rows["music"]["nowhere"]
        assert not rows["today"]["nowhere"]                      # its own place needs no bar
        assert not rows["map"]["nowhere"] and not rows["charts"]["nowhere"]         # needs none / switched off
        app._game_rect = lambda: GAME
        app._bar_options_tick()                                  # another window: the hint goes by itself
        assert "schwarzer Rand" not in app.sysinfo_hint_var.get()
        assert not any(r["nowhere"] for r in app._elements_data()["rows"].values())
        app.settings.set("sysinfo", "off")
        app._sysinfo_last = "right"
        app._el_show_switch("hud", True)
        assert app.settings["sysinfo"] == "right"
    finally:
        app.quit()


def test_system_values_switched_on_without_a_black_bar_are_really_shown(app_root):
    """FSC-0088, with real drawing windows: "Rechts oben" is not shown on 2560×1440 (the case), the switch's place is."""
    from fogscout import sysinfo
    from test_info_apart import _DrawWin
    app = _app(app_root)
    try:
        app._game_rect = lambda: (0, 0, 2560, 1440)
        app.settings["overlay"]["fade"] = False
        app.hud = _DrawWin("SYSTEM")
        app._force_until, app._forced = time.time() + 30, True
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=40, gpu_temp=60, gpu_load=50)
        app.show_map("shattered-square", 1, "auto")
        app.settings.set("sysinfo", "right")
        for _ in range(3):
            app._place_overlay()
        assert not app.hud.shown
        app._el_show_switch("hud", False)
        app._el_show_switch("hud", True)
        for _ in range(3):
            app._place_overlay()
        assert app.hud.shown and app.worker.hud_rect is not None
        x, y, w, h = (*app.hud.at, *app.hud.size)
        assert 0 <= x and x + w <= 2560 and 0 <= y and y + h <= 1440
        assert not layout.boxes_overlap((x, y, w, h), app._last_place)
    finally:
        app.quit()


@pytest.mark.parametrize("size", [(2560, 1440), (3440, 1440)])
def test_the_flat_bar_stands_at_the_top_whatever_the_position_and_can_be_dragged(app_root, size):
    """FSC-0089: with and without black bars; the setting "Position" stays for the other views, "Eigene Position" counts."""
    from fogscout import sysinfo
    from test_info_apart import _DrawWin
    app = _app(app_root)
    try:
        app._game_rect = lambda: (0, 0, *size)
        app.settings["overlay"].update(fade=False, hud_view="bar")
        app.hud, app.today_win = _DrawWin("SYSTEM"), _DrawWin("HEUTE")
        app._force_until, app._forced = time.time() + 30, True
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=40, gpu_temp=60, gpu_load=50)
        app.show_map("shattered-square", 1, "auto")
        for side in ("right", "left", "above"):
            app.settings.set("sysinfo", side)
            for _ in range(3):
                app._place_overlay()
            x, y, w, h = (*app.hud.at, *app.hud.size)
            assert app.hud.shown and abs(x + w / 2 - size[0] / 2) <= 1 and y < size[1] * 0.05, side
            assert app.worker.hud_rect == (x, y, w, h)          # blacked out before the picture is read
            assert not layout.boxes_overlap((x, y, w, h), app._last_place)
            assert app.settings["sysinfo"] == side and not app._elements_data()["rows"]["hud"]["nowhere"]
            if app.today_win.shown:
                assert app.today_win.at[0] >= size[0] - layout.bar_width(*size)
        assert "oben in der Mitte" in app.sysinfo_hint_var.get()
        app._hud_own_place(0.0, 1.0)
        for _ in range(3):
            app._place_overlay()
        assert app.hud.at[0] == 0 and app.hud.at[1] > size[1] * 0.9
    finally:
        app.quit()


def test_the_preview_shows_the_system_values_above_the_map_without_black_bars():
    from PIL import Image

    from fogscout import preview
    from fogscout.config import DEFAULTS
    rows = [[("CPU ", (150, 156, 170, 255)), ("50 %", (255, 255, 255, 255))]]
    o = dict(DEFAULTS["overlay"], show_map=True)

    def names(side):
        pic = Image.new("RGBA", (400, 400), (90, 90, 90, 255))
        return [n for n, *_r in preview.layers(1280, 720, o, side, rows, None, pic, "", {}, 0.3)[0]]
    assert "hud" in names("above") and "hud" not in names("right")


def test_a_window_with_bars_above_and_below_is_not_without_bars():
    assert layout.no_bars(2560, 1440) and layout.no_bars(1920, 1080) and layout.no_bars(1920, 1200)
    assert not layout.no_bars(3440, 1440) and not layout.no_bars(1720, 1440) and not layout.no_bars(0, 0)


def test_the_preview_shows_the_floors_as_the_game_does(app_root):
    """2.0.1 (user: Midwich stands in the game with both floors one below the other, the preview showed one): the
    preview takes the picture and the size the overlay has now – all floors, or the one chosen."""
    app = _app(app_root)
    try:
        o = app.settings["overlay"]
        mid = next(m for m in app.catalog.maps if "midwich" in m.lower())
        app.show_map(mid, 1, "manual")
        assert app.overlay.stacked() == 2
        app.info_win = _DrawWin("INFOS")                   # Linux has no window for the lines beside the map

        def both(floors, **kw):
            o.update(dict(fade=False, anchor="top-left", height=0.36, same_size=False), **kw)
            app._force_until = time.time() + 30
            app._place_overlay()
            game, seen = app._last_place, _layer(app, "map")
            assert app.overlay.stacked() == floors
            assert max(abs(a - b) for a, b in zip(game, seen)) <= 4, (kw, game, seen)
            return seen
        two = both(2)
        assert two[3] > 1.8 * two[2]
        both(2, grow_past_bar=True)
        app._game_rect = lambda: (0, 0, 1920, 1080)        # no black bars: the slider alone decides
        both(2)
        both(2, same_size=True)
        app._game_rect = lambda: GAME
        o["grow_past_bar"] = False
        app.next_floor()                                   # the button: one floor alone
        one = both(1)
        assert one[2] == pytest.approx(two[2], abs=3) and one[3] < 0.6 * two[3]
        coal = next(m for m in app.catalog.maps if "coal" in m.lower())
        app.show_map(coal, 1, "manual")                    # a map without floors: as before
        assert app._preview_map() == (app._overview_thumb(), 1) and app._preview_floors is None
    finally:
        app.quit()
