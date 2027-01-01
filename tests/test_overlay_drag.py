"""1.44.1 (user: „nicht zufrieden mit dem Verschieben der UI-Elemente“ – springt, rastet falsch, fummelig): an
element put somewhere by hand keeps that place – the latest drop wins a collision, a map past the bar's edge is
free (its middle decides), a right click puts one element back, the edit frame is grabbable everywhere."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import layout, overlay_render  # noqa: E402
from fogscout.app_sysinfo import SysInfo  # noqa: E402

import test_uimodel  # noqa: E402

app_root = test_uimodel.app_root                 # the same fixture (a program folder with maps for the App)


def test_an_own_place_is_in_the_bar_only_with_its_middle_in_it():
    gw, gh = 3440, 1440
    bar = layout.bar_width(gw, gh)                                             # 440
    assert layout.bar_side("custom", 100, 200, 0, gw, bar) == "left"
    assert layout.bar_side("custom", 380, 200, 0, gw, bar) is None             # reaches in, middle outside: free
    assert layout.bar_side("custom", 300, 200, 0, gw, bar) == "left"           # middle at 400: still in it
    assert layout.bar_side("custom", gw - 300, 200, 0, gw, bar) == "right"
    assert layout.bar_side("custom", gw - 580, 200, 0, gw, bar) is None
    assert layout.bar_side("auto", 1500, 200, 0, gw, bar) == "left"            # the corners as before


def test_the_latest_drop_comes_first_when_elements_collide():
    s = object.__new__(SysInfo)
    s._el_shift = {"music": (0, 40), "today": (0, -10)}
    boxes = [("hud", (0, 0, 10, 10)), ("today", (0, 0, 10, 10)), ("music", (0, 0, 10, 10))]
    assert [n for n, _b in s._el_priority(boxes)] == ["hud", "today", "music"]   # nothing dropped: as before
    s._el_dropped("music")
    s._el_dropped("today")
    assert s._el_shift == {} and s._drop_order == ["today", "music"]
    assert [n for n, _b in s._el_priority(boxes)] == ["today", "music", "hud"]
    s._el_dropped("music")
    assert [n for n, _b in s._el_priority(boxes)] == ["music", "today", "hud"]
    shift = layout.resolve(s._el_priority([("today", (0, 0, 100, 50)), ("music", (0, 20, 100, 50))]), [],
                           (0, 0, 3440, 1440), None, 8)
    assert "music" not in shift and "today" in shift                            # the one just put there stays


def test_the_edit_frame_can_be_grabbed_everywhere_and_keeps_its_size():
    from PIL import Image
    pic = Image.new("RGBA", (120, 60), (0, 0, 0, 0))
    pic.putpixel((60, 30), (255, 255, 255, 255))
    out = overlay_render.add_border(pic, "HEUTE")
    assert out.size == (120, 60)
    assert out.getchannel("A").getextrema()[0] > 0                             # no pixel lets the mouse through
    assert out.getpixel((60, 30))[:3] == (255, 255, 255)                       # the content stays on top


def test_a_right_click_puts_one_element_back_and_a_drop_ticks_at_once(app_root):
    from fogscout.app import App
    from fogscout.config import DEFAULTS
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._game_rect = lambda: (0, 0, 3440, 1440)
        o = app.settings["overlay"]
        ticks = []
        real = app._tick_overlay
        app._tick_overlay = lambda **kw: (ticks.append(1), real(**kw))[1]
        app._music_own_place(0.3, 0.4)
        app._today_own_place(0.6, 0.2)
        assert o["media_pos"] == o["today_pos"] == "custom" and len(ticks) == 2
        assert app._drop_order[:2] == ["today", "music"]
        app._el_reset("music")
        assert o["media_pos"] == DEFAULTS["overlay"]["media_pos"] and o["media_xy"] == DEFAULTS["overlay"]["media_xy"]
        assert o["today_pos"] == "custom" and "music" not in app._drop_order        # the other stays
        app.undo_layout()
        assert o["media_pos"] == "custom"                                           # one undo step
        app.settings.set("sysinfo", "custom")
        app._el_reset("hud")
        assert app.settings.get("sysinfo") == DEFAULTS["sysinfo"]
        o["anchor"] = "custom"
        app._el_reset("map")
        assert o["anchor"] == "auto"
        app._el_reset("nothing")                                                    # unknown: ignored
    finally:
        app.quit()


# ---- 1.44.2: the preview on the page "Overlay"
import test_qt  # noqa: E402

qapp, keep = test_qt.qapp, test_qt.keep          # the same fixtures (a QApplication, widgets deleted after the test)


def test_a_drag_in_the_preview_keeps_only_its_newest_step():
    from fogscout.app_qt import QtShell, coalesce_slot
    import queue
    assert coalesce_slot("act", ("ov.preview", ("place", "music", 1, 2))) == ("ov.preview", "place", "music")
    assert coalesce_slot("act", ("ov.preview", ("limit", "left", "top", 3))) == ("ov.preview", "limit", "left", "top")
    assert coalesce_slot("act", ("ov.preview", ("select", "music"))) is None       # a click always counts
    assert coalesce_slot("act", ("ov.preview", ("nudge", 1, 0))) is None           # each arrow key counts
    assert coalesce_slot("answer", True) is None
    shell = object.__new__(QtShell)
    shell.events = queue.Queue()
    for i in range(60):
        shell._qt_post("act", ("ov.preview", ("place", "music", i, 0)))
    shell._qt_post("act", ("ov.preview", ("place", "hud", 5, 5)))
    shell._qt_post("act", ("ov.preview", ("select", "map")))
    queued = [shell.events.get_nowait() for _ in range(shell.events.qsize())]
    assert [q[1] for q in queued] == ["act_latest", "act_latest", "act"]           # one per element, in order
    assert shell._act_latest[queued[0][2]] == ("ov.preview", ("place", "music", 59, 0))   # the newest step


def test_a_drag_commits_once_per_pass_and_ends_where_the_mouse_let_go(app_root):
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app.toggle_edit()
        app._drain_events()
        commits = []
        pick = app._preview_pick_now
        app._preview_pick_now = lambda v: (commits.append(v), pick(v))[1]
        for i in range(60):                                  # the mouse moves faster than the window drains
            app._qt_post("act", ("ov.preview", ("place", "music", 2900 + i * 3, 900)))
            if i % 5 == 4:
                app._drain_events()
        app._drain_events()
        assert len(commits) == 12 and commits[-1] == ("place", "music", 2900 + 59 * 3, 900)   # was 60
        assert app.settings["overlay"]["media_pos"] == "custom"
    finally:
        app.quit()


def _view(keep, layers, pics, **extra):
    import queue
    from fogscout import qt_window
    posted = queue.Queue()
    view = keep(qt_window.PreviewView("ov.preview", lambda a, arg=None: posted.put((a, arg))))
    view.resize(1000, 460)
    data = {"screen": (3440, 1440), "bar": 440, "rect": (20, 20, 300, 400, 400), "opacity": 1.0, "pics": pics,
            "layers": layers, "editing": True}
    data.update(extra)
    view.show_state({"data": data, "visible": True})
    view.show()
    return view, posted, data


def test_the_preview_takes_the_mouse_on_the_visible_part_only(qapp, keep):
    from PIL import Image
    card = Image.new("RGBA", (600, 100), (0, 0, 0, 0))                  # a card padded to a wide column …
    card.paste(Image.new("RGBA", (200, 100), "white"), (400, 0))        # … visible only on its right third
    view, _posted, _d = _view(keep, [("map", 2000, 300, 300, 400), ("music", 1900, 600, 600, 100)],
                              {"map": Image.new("RGBA", (300, 400), "blue"), "music": card})
    assert view.layer_at(2350, 650)[0] == "music"
    assert view.layer_at(2100, 650)[0] == "map"                         # the map below the card's empty edge
    tiny = Image.new("RGBA", (10, 10), "white")
    view2, _p, _d = _view(keep, [("hud", 3000, 100, 10, 10)], {"hud": tiny})
    s = view2._frame()[2]
    assert view2.layer_at(3005 + 10 / s, 105)[0] == "hud"               # never smaller than HIT_MIN widget px


def test_the_preview_shows_where_a_dragged_element_lands_and_snaps_to_where_others_were(qapp, keep):
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    pics = {n: Image.new("RGBA", (200, 100), "white") for n in ("hud", "music")}
    layers = [("hud", 3100, 20, 300, 200), ("music", 3100, 300, 300, 100)]
    view, posted, data = _view(keep, layers, pics, selected="music")
    ox, oy, s = view._frame()

    def at(x, y):
        return QPoint(round(ox + x * s), round(oy + y * s))
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(3150, 320))
    assert view._snap_from == tuple(layers)
    QTest.mouseMove(view, at(3150, 1020))
    assert view._landing() is None                                    # the App has not answered yet: no frame
    moved = [("hud", 2600, 20, 300, 200), ("music", 3100, 900, 300, 100)]   # the App's places now (reflowed)
    view.show_state({"data": dict(data, layers=moved), "visible": True})
    assert view._landing() == ("music", 3100, 900, 300, 100)          # dashed frame: it lands there
    assert view._snap_from == tuple(layers)                           # snapping still to where the others were
    view.grab()                                                       # paints the frame
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(3150, 1020))
    assert view._landing() is None                                    # dropped: no frame any more
    sent = [posted.get_nowait() for _ in range(posted.qsize())]
    assert sent[-1][1][1][:2] == ("place", "music") and not any(v[1][1][0] == "select" for v in sent)


# ---- 1.45 (user: „fühlt sich eng an … überarbeite das Verschieben“): an own place is free
GAME = (0, 0, 3440, 1440)


def test_an_own_place_stays_beyond_the_limiter_lines():
    bands = {"left": (200, 1100), "right": (200, 1100)}                       # lines high in both bars
    cards = {"music": ((300, 120), "custom", [0.95, 0.95]), "today": ((300, 80), "bottom_right", None)}
    placed = layout.place_cards(GAME, cards, None, 17, bands=bands)
    assert placed["music"][1] + placed["music"][3] > 1100                      # below the lower line: stays
    assert placed["today"][1] + placed["today"][3] <= 1100                     # an automatic place keeps to them
    x, y = layout.info_xy("custom", (0, 0, 400, 500), (200, 60), GAME, 8, 17, [0.06, 0.97], bands=bands)
    assert y + 60 > 1100 and y + 60 <= 1440                                    # free, but inside the window
    # lines the user switched on still hold an own place (1.8.22: "Midwich ignoriert die Regel") …
    assert layout.own_bands({"bar_limits_on": True}, bands) is bands
    held = layout.place_cards(GAME, cards, None, 17, bands=bands, own_lines=bands)
    assert held["music"][1] + held["music"][3] <= 1100
    # … with the lines off nothing holds it
    assert layout.own_bands({"bar_limits_on": False}, bands) is None


def test_own_places_move_only_off_the_map_and_the_others_go_around_them():
    m = (17, 100, 400, 800)
    own = {"music", "today"}
    boxes = [("hud", (3100, 300, 300, 100)), ("today", (3100, 300, 300, 100)), ("music", (3100, 340, 300, 100))]
    shift = layout.resolve(boxes, [m], GAME, None, 8, keep=own)
    assert "today" not in shift and "music" not in shift                       # two own places may overlap
    assert shift["hud"] != (0, 0)                                              # the automatic one makes way
    assert layout.own_overlaps(boxes, own) == {"today", "music"}
    on_map = layout.resolve([("text", (40, 300, 200, 60))], [m], GAME, None, 8, keep={"text"})
    dx, dy = on_map["text"]                                                    # off the map (it would hide it):
    assert not layout.boxes_overlap((40 + dx, 300 + dy, 200, 60), m)           # to the nearest free spot
    o = {"today_pos": "custom", "media_pos": "below", "info_pos": "custom", "inputs_pos": "bottom_left"}
    assert layout.own_places(o, "custom") == {"hud", "today", "text"}


# ---- 1.45.1: comfort while dragging in the game
def test_a_dragged_element_snaps_to_the_centre_the_bars_and_the_other_elements():
    from fogscout.layoutmem import SNAP_GAME_PX, snap_on_screen
    game, bar = (100, 0, 3440, 1440), 440
    # centre of the window: an element 200 wide whose middle is 6 px off the window's middle
    x, y, lx, ly = snap_on_screen(game, bar, [], (100 + 1720 - 100 + 6, 500, 200, 80))
    assert (x, lx) == (100 + 1620, 100 + 1720) and ly is None and y == 500
    # the bar's inner edge, and the top of another element
    x, y, lx, ly = snap_on_screen(game, bar, [(150, 300, 120, 60)], (100 + 440 - 200 + 4, 296, 200, 80))
    assert (x, lx) == (100 + 240, 100 + 440) and (y, ly) == (300, 300)
    # too far from every line: nothing
    assert snap_on_screen(game, bar, [], (100 + 1000, 700 + SNAP_GAME_PX + 25, 37, 41))[2:] == (None, None)


def test_the_app_snaps_a_dragged_window_and_ctrl_z_undoes_in_the_game(app_root):
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app.worker.hud_rect = (60, 200, 300, 120)
        assert app.overlay.on_snap(63, 500, 280, 400) == (60, 500)        # left edge onto the system values
        assert app.overlay.on_snap(1300, 500, 50, 50) is None             # far from every line: free
        o = app.settings["overlay"]
        app._layout_mark()                                                # as a drop does
        app._music_own_place(0.3, 0.4)
        app.overlay.on_undo()                                             # Ctrl+Z in an overlay window …
        app._drain_events_now()                                           # … goes through the event queue
        assert o["media_pos"] != "custom" or o["media_xy"] != [0.3, 0.4]
    finally:
        app.quit()


def test_a_click_on_the_lines_joined_to_the_map_picks_infos_and_a_drag_still_moves_the_map(qapp, keep):
    """FSC-0082 (user: "wenn man auf ein Element klickt, soll es mich auch dahinführen"): the lines drawn with the
    map (timer, record, last round, points, note) are a part of the layer "map" – a click there posted
    ("select", "map") and the tab "Karte" opened. Now it picks "text" (tab "Infos"); what is grabbed and dragged is
    still the map, and its lock holds."""
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    pics = {"map": Image.new("RGBA", (300, 400), "blue")}
    layers = [("map", 2000, 300, 300, 400)]
    zones = {"text": ("map", 0, 300, 300, 100)}                       # the lowest quarter of the map's picture
    view, posted, data = _view(keep, layers, pics, zones=zones, selected="map")
    ox, oy, s = view._frame()

    def at(x, y):
        return QPoint(round(ox + x * s), round(oy + y * s))

    def acts():
        return [posted.get()[1][1] for _ in range(posted.qsize())]
    assert view.layer_at(2150, 650)[0] == "map"                       # the layer is the map's …
    assert view.pick_at(2150, 650) == "text" and view.pick_at(2150, 400) == "map"   # … the click means "Infos"
    assert view.pick_at(100, 100) is None
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(2150, 650))
    assert acts() == [("select", "text")] and view._grab[0] == "map"  # before: ("select", "map") was not even sent
    QTest.mouseMove(view, at(2250, 700))
    moved = acts()
    assert moved and all(a[:2] == ("place", "map") for a in moved)    # the drag moves the map
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(2250, 700))
    view.show_state({"data": dict(data, selected="text"), "visible": True})
    view._held = None
    assert view._part("text") == ("text", 2000, 600, 300, 100) and view._carrier("text") == "map"
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(2150, 650))
    assert acts() == []                                               # picked already: no tab is switched again
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(2150, 650))
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(2150, 400))
    assert acts() == [("select", "map")]                              # the map itself still leads to "Karte"
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(2150, 400))
    view._held = None
    view.show_state({"data": dict(data, locked=["map"]), "visible": True})
    assert view._locked("text") and view._locked("map")
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(2150, 650))
    assert acts() == [("select", "text")] and view._grab is None      # a locked map is not grabbed by its lines
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(2150, 650))
    # lines as an element of their own: their layer counts, the zone of an older look is ignored
    apart = [("map", 2000, 300, 300, 400), ("text", 2000, 720, 300, 80)]
    view2, posted2, _d = _view(keep, apart, dict(pics, text=Image.new("RGBA", (300, 80), "white")), zones=zones)
    assert view2.pick_at(2150, 650) == "map" and view2.pick_at(2150, 760) == "text" and view2._zone("text") is None
    view3, _p, _d = _view(keep, layers, pics)                         # no zone given: as before
    assert view3.pick_at(2150, 650) == "map"


def test_the_arrow_keys_move_the_map_while_its_joined_lines_are_picked():
    """FSC-0082: "Infos" picked while the lines are drawn with the map – the arrow keys move the map (before: the
    lines had no layer, nothing moved); a locked map stays."""
    from fogscout.app_layout import LayoutMemory
    s = object.__new__(LayoutMemory)
    data = {"layers": [("map", 100, 200, 300, 400), ("hud", 3000, 20, 200, 100)], "zones": {"text": ("map", 0, 300, 300, 100)}}
    placed, locked = [], set()
    s._preview_data = lambda: data
    s._preview_pick_now = placed.append
    s._el_locked = lambda name: name in locked
    s._sel = "text"
    s._nudge(10, -1)
    assert placed == [("place", "map", 110, 199)]
    s._sel = "hud"
    s._nudge(0, 5)
    assert placed[-1] == ("place", "hud", 3000, 25)
    locked.add("map")
    s._sel = "text"
    s._nudge(1, 1)
    assert len(placed) == 2
    data["zones"] = {}                                                # nothing drawn for it: nothing to move
    locked.clear()
    s._nudge(1, 1)
    assert len(placed) == 2


def test_picking_infos_opens_the_tab_infos():
    """The other half of the click (unchanged, kept from drifting): ("select", "text") opens "ov.info_f"."""
    from types import SimpleNamespace
    from fogscout import uimodel as ui
    s = object.__new__(SysInfo)
    opened = []
    s._sel, s.sel_var, s._sel_sync = "map", ui.StringVar(value=""), lambda: None
    s.qt = SimpleNamespace(open_tab=lambda page, tab: opened.append((page, tab)))
    s._select("text")
    s._select("map")
    assert opened == [("overlay", "ov.info_f"), ("overlay", "ov.look")] and s._sel == "map"


def test_the_real_elements_leave_the_preview_free_while_moving_in_the_program(app_root, monkeypatch):
    """User: „Beim verschieben kann es vorkommen dass das overlay eingeblendet wird und verhindert das man das Overlay
    verschieben kann weil das overlay darüber ist“ – while moving, the elements lie on top and take the mouse. At Fog Scout's own
    window they are away, with the game in front (or on another screen than the program) they are there to be grabbed."""
    from fogscout import app_place
    from fogscout.app import App
    from test_info_apart import _DrawWin
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        front, mine = [7], [(0, 0, 1708, 1389)]
        app._game_rect = lambda: (0, 0, 3440, 1440)
        monkeypatch.setattr(app, "_qt_hwnd", lambda: 7)
        monkeypatch.setattr(app_place, "foreground_root", lambda: front[0])
        monkeypatch.setattr(app_place, "shown_rect", lambda hwnd: mine[0] if hwnd == 7 else None)
        app.hud, app.today_win, app.info_win = _DrawWin("SYSTEM"), _DrawWin("HEUTE"), _DrawWin("INFOS")
        app.settings.set("sysinfo", "right")
        wins = {"map": app.overlay, "hud": app.hud, "today": app.today_win}

        def shown():
            app._tick_overlay(reschedule=False)
            return {n for n, w in wins.items() if w.shown}
        app.toggle_edit()                                        # „Anordnen“ in the program: nothing jumps over the preview
        assert app.overlay.editing and shown() == set() and not app.info_win.shown
        assert app.worker.overlay_rect is app.worker.hud_rect is app.worker.today_rect is None
        assert app._preview_data()["editing"]                    # moving goes on in the preview
        front[0] = 9                                             # the game (or an element taken in the game) in front
        assert shown() == set(wins) and app.hud.editing
        front[0] = 7
        assert shown() == set()
        mine[0] = (3440, 0, 1920, 1080)                          # the program on another screen: nothing is in the way
        assert shown() == set(wins)
        mine[0] = None                                           # in the info area
        assert shown() == set(wins)
        mine[0] = (0, 0, 1708, 1389)
        app._force_until = app_place.time.time() + 60            # „Overlay testen“ shows them all the same
        assert "map" in shown()
        app._force_until = 0
        assert shown() == set()
        app.toggle_edit()                                        # „Fertig“
        assert not app.overlay.editing and not app._arranging_here()
    finally:
        app.quit()


def test_the_elements_are_hidden_only_where_they_would_cover_the_program(monkeypatch):
    """The same rule without the whole program, so that it is looked at on Windows too."""
    import types
    from fogscout import app_place
    did = []

    class Place(app_place.OverlayPlacement):
        _stage_live = lambda self: stage[0]                                          # noqa: E731
        _overlay_off = lambda self: False                                            # noqa: E731
        _qt_hwnd = lambda self: 7                                                    # noqa: E731
        _game_rect = lambda self: (0, 0, 3440, 1440)                                 # noqa: E731

        def __getattr__(self, name):
            if name in ("_force_until", "_stage"):
                raise AttributeError(name)
            return lambda *a, **k: did.append((name, *a))
    p, stage, front, mine = object.__new__(Place), [False], [7], [(1732, 0, 1708, 1389)]
    p.settings = {"overlay": {}}
    p.worker = types.SimpleNamespace(overlay_rect=(1, 2, 3, 4), hud_rect=(1, 2, 3, 4))
    p.overlay = types.SimpleNamespace(editing=True)
    p._place_overlay_map = lambda: did.append(("placed",))
    monkeypatch.setattr(app_place, "foreground_root", lambda: front[0])
    monkeypatch.setattr(app_place, "shown_rect", lambda hwnd: mine[0])

    def placed():
        did.clear()
        p._place_overlay_steps()
        return ("placed",) in did
    assert not placed() and p.worker.overlay_rect is None and p.worker.hud_rect is None
    assert {("_fade_hide", n, False) for n in ("map", "hud", "today", "music", "charts", "timers", "duel")} <= set(did)
    assert {"_info_hide", "_inputs_hide", "_loadouts_hide", "_guides_place"} <= {d[0] for d in did}
    front[0] = 9                                               # the game is the active window
    assert placed() and not p._arrange_here
    front[0], mine[0] = 7, (3440, 0, 1920, 1080)               # the program is on another screen
    assert placed()
    p.settings["overlay"]["map_screen"], p._screens, p._screens_at = "2", [], app_place.time.time()
    monkeypatch.setattr(app_place.layout, "screen_pick", lambda *_a: (3440, 0, 1920, 1080))
    assert not placed()                                        # … where the map shows
    mine[0] = None                                             # not to be seen
    assert placed()
    mine[0], stage[0] = (0, 0, 1708, 1389), True               # the elements have a window of their own
    assert placed()
    stage[0], p.overlay.editing = False, False                 # not moving: as before
    assert placed()
    p.overlay.editing, p._force_until = True, app_place.time.time() + 60       # „Overlay testen“
    assert placed()
