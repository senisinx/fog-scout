"""Control window (Qt): colours, the overview model (pure) and the window itself (offscreen on Linux)."""
import queue
import time
import os
from types import SimpleNamespace

import pytest

from fogscout import history, i18n, official, overview, qt_theme, theme
from fogscout.roundtimer import RoundTimer


# ------------------------------------------------------------------ colours
def test_qt_uses_the_original_palette():
    css = qt_theme.stylesheet(True)
    for colour in (theme.DARK["bg"], theme.DARK["panel"], theme.DARK["accent"], theme.DARK["border"]):
        assert colour in css
    assert qt_theme.stylesheet(False) != css
    assert "font-size: 26px" in qt_theme.stylesheet(True, 2.0)          # zoom 200 %: 13 px -> 26 px
    assert qt_theme.hex_colour((134, 239, 172, 255)) == "#86efac"
    assert qt_theme.rgba("#3fb950", 0.5) == "rgba(63, 185, 80, 128)"
    # 1.22.3: the pill takes the state colour of its mode (theme.DOT was 2.2:1 on white)
    assert qt_theme.STATE[True]["ok"] in qt_theme.pill_style("ok", True)
    assert qt_theme.STATE[False]["ok"] in qt_theme.pill_style("ok", False)


# ------------------------------------------------------------------ overview model
class _Map:
    custom = False

    def label(self, v):
        return "Coal Tower" + (" II" if v == 2 else "")

    shown_label = label                  # 1.50: the name in the UI language – this fake has only the one


def fake_app(**kw):
    """The attributes and helpers overview_model() reads from App."""
    rounds = kw.pop("rounds", [])
    j = SimpleNamespace(rounds=rounds, off={})
    app = SimpleNamespace(
        current=None, source=None, catalog=SimpleNamespace(maps={"coal": _Map()}, realm_display=lambda m: "MacMillan"),
        _detail="", _worker_status="", _worker_problem=False,
        settings={"auto_detect": True, "sysinfo": "off", "welcome_seen": True},
        game=None, simulate=False, user_visible=True, hidden_after_match=False, round_over=False, menu_paused=False,
        overlay=SimpleNamespace(has_map=lambda: app.current is not None, floors=lambda: []),
        round=RoundTimer(), _hist=None,
        _queue={"state": "idle"}, _unsure=None, _unknown=None, _floor=None, _layouts=lambda: [1], _layout_unsure=False,
        _queue_text=lambda now: "", _killer_of=lambda n: n, _role_name=lambda r: {"killer": "Killer"}.get(r, r),
        _official_result=lambda m, r=None: "–", _joined=lambda: j, sysmon=SimpleNamespace(active=False, snapshot=None))
    for k, v in kw.items():
        setattr(app, k, v)
    return app


def test_overview_without_a_map():
    o = overview.overview_model(fake_app(), time.time(), is_win=True)
    assert o.map_label == "" and o.status_kind == "idle" and "Wartet auf DBD" in o.status_text
    # 1.66.3: buttons that can do nothing now are not there (were greyed out); "Map wählen" leads to the maps
    assert o.actions["scan"][0] and o.actions["choose"] == (True, "Map wählen …")
    assert o.actions["rotate"] is None and o.actions["toggle"] is None and o.actions["reject"] is None
    assert o.actions["confirm"] is None and o.actions["layout"] is None
    assert [f.title for f in o.facts] == ["Rundenzeit", "Rolle"]
    assert o.today[0].value == "0" and o.today[0].sub == "Noch keine Runden heute" and o.rounds == []
    # 1.2.15: dead ends get a button – no stats data ever leads to the setup
    # 1.8.75: without a round today only this line and the setup tile – not four tiles with "–"; the tile only while the line at
    # the top does not offer the same
    assert o.hint.key == "match" and len(o.today) == 1 and o.today_note == ""
    app = fake_app()
    app.settings["official_hint"] = False
    o = overview.overview_model(app, time.time(), is_win=True)
    assert o.hint is None or o.hint.key != "match"
    assert o.today[1].action == "official_setup" and len(o.today) == 2 and o.today_note == ""
    assert "aus" in o.system_note                                   # system values switched off


def test_overview_with_a_map_in_a_round():
    now = time.time()
    app = fake_app(current=("coal", 2), source="auto", _detail="automatisch erkannt (97%)",
                   _layouts=lambda: [1, 2], _queue={"state": "lobby", "role": "killer", "killer": "The Oni"},
                   rounds=[history.Round(max(now - 600, history.period_start("day", now)), 540, "coal", "Coal Tower",
                                         role="killer", killer="The Oni")])
    app.round.detected(now - 65)
    o = overview.overview_model(app, now, is_win=True)
    assert o.map_label == "Coal Tower II" and o.map_line == "MacMillan · automatisch erkannt (97%)"
    assert o.status_kind == "ok" and o.actions["reject"][0] and o.actions["rotate"][0] and o.actions["choose"] is None
    assert o.actions["layout"][1].startswith("Layout II von II")
    timer, who = o.facts
    assert timer.value == "01:05" and who.value == "Oni"
    assert o.today[0].value == "1" and [tuple(r[:2]) for r in o.rounds] == [("Kohlelager", "Oni · 09:00")]


def test_overview_doubt_and_unknown():
    app = fake_app(current=("coal", 1), source="auto", _unsure={"shown": True, "label": "Coal Tower", "name": "COAL"},
                   _unknown=("SHATTERED SQUARE", ""))
    o = overview.overview_model(app, time.time(), is_win=True)
    assert o.actions["confirm"] == (True, "Stimmt") and "COAL" in o.note
    assert "SHATTERED SQUARE" in o.unknown


def test_overview_system_values():
    from fogscout.sysinfo import Snapshot
    now = time.time()
    snap = Snapshot(gpu_temp=88, gpu_load=97, gpu_power=220, cpu_load=51, vram_used=6, vram_total=12, t=now,
                    throttle="thermal")
    app = fake_app(sysmon=SimpleNamespace(active=True, snapshot=snap))
    app.settings["sysinfo"] = "right"
    o = overview.overview_model(app, now, is_win=True)
    names = [r[0] for r in o.system]
    assert names == ["CPU", "GPU", "VRAM"] and o.system[1][1] == "88 °C · 97 % · 220 W"   # 1.7.5: HUD order
    assert [r[3] for r in o.system] == ["", "err", ""] and o.system[2][2] == 0.5 and "DROSSELT" in o.system_note
    snap.gpu_temp, snap.vram_used, snap.ram_used, snap.ram_total = 78, 10.5, 31, 32
    assert [r[3] for r in overview.system(app, now, True)[0]] == ["", "warn", "warn", "err"]
    assert overview.overview_model(app, now, is_win=False).system == []          # not on Windows


# ------------------------------------------------------------------ the window (offscreen / Windows)
@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def keep(qapp):
    """Qt widgets of a test, deleted right after it: none may live on until the interpreter shuts down (the
    Windows job ended with a crash after all tests had passed when they did)."""
    import shiboken6
    widgets = []
    yield lambda w: widgets.append(w) or w
    for w in widgets:
        if shiboken6.isValid(w):
            w.hide()
            shiboken6.delete(w)
    qapp.processEvents()


def test_the_bars_of_the_system_card_are_grey_until_something_is_hot_or_full(qapp, keep):
    """1.65 (user: "farben machen keinen sinn hier"): the usual bars had the accent – red in a red theme, beside a
    yellow one for the warm graphics card."""
    from fogscout import qt_theme, qt_window
    qt_theme.set_theme("red")
    try:
        win = keep(qt_window.MainWindow(lambda a, arg=None: None))
        win.apply_theme(True, 1.0)
        c, page = qt_theme.colours(True), win.overview
        o = overview.overview_model(fake_app(), time.time(), is_win=True)
        o.system = [("CPU", "31 %", .31, ""), ("GPU", "76 °C", .9, "warn"), ("RAM", "31 / 32 GB", .97, "err")]
        win.show_model(o)
        sheets = [bar.styleSheet() for _n, _v, bar, _c in page.sys_rows]
        assert [k for s in sheets for k in ("handle", "warn", "err") if c[k] in s] == ["handle", "warn", "err"]
        assert not any(c["accent"] in s for s in sheets)
        assert [v.property("state") or "" for _n, v, _b, _c in page.sys_rows] == ["", "warn", "err"]
        o.system = [("CPU", "31 %", .31, "")] * 3
        win.show_model(o)                                            # it cooled down
        assert all(c["handle"] in bar.styleSheet() and not v.property("state") for _n, v, bar, _c in page.sys_rows)
    finally:
        qt_theme.set_theme("gold")


def test_window_shows_the_model_and_posts_clicks(qapp, keep):
    from PIL import Image
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.apply_theme(True, 1.0)
    now = time.time()
    app = fake_app(current=("coal", 1), source="auto", _thumb_rev=1)
    app.round.detected(now - 5)
    o = overview.overview_model(app, now, is_win=True)
    win.show_model(o, Image.new("RGBA", (300, 400), (200, 0, 0, 255)), lambda k, label: "tip " + k)
    page = win.overview
    assert page.map_name.text() == "Coal Tower" and page.facts[0].value.text() == "00:05"
    assert page.thumb.pixmap() is not None and not page.thumb.pixmap().isNull()
    assert page.buttons["layout"].isHidden() and page.buttons["scan"].toolTip() == "tip scan"
    page.buttons["rotate"].click()
    win.nav.setCurrentRow([k for k, _l in qt_window.PAGES].index("server"))   # another page: the App fills it
    win.close()                                                      # closing = quitting, through the App
    assert [posted.get_nowait() for _i in range(3)] == [("rotate", None), ("page", "server"), ("quit", None)]
    text = win.geometry_b64()
    assert text and win.restore_b64(text) and not win.restore_b64("kein base64")
    o.log_alert = True
    win.show_model(o)
    assert win._log_alert and win.nav.item(len(qt_window.PAGES) - 1).text() == "Log"   # amber dot in the icon
    win.allow_close = True
    win.close()


def test_pixmap_from_pil_keeps_the_shape(qapp):
    from PIL import Image
    from fogscout import qt_window
    pm = qt_window.pixmap_from_pil(Image.new("RGBA", (100, 200)), 50, ratio=2.0)
    assert (pm.width(), pm.height()) == (50, 100) and pm.devicePixelRatio() == 2.0


# ------------------------------------------------------------------ hand-made pages (SPECS)
def _registered_keys():
    """Keys passed to self._reg("…") / _slider(key=…) in the App's source (f-strings with one loop over known names expanded)."""
    import ast
    import glob
    import os
    from fogscout.app import LANGS
    from fogscout.charts import IDS as CHART_IDS
    from fogscout.timers import SLOT_KEYS as TIMER_SLOTS
    from fogscout.app_hotkeys import HOTKEY_LABELS
    pkg = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout")
    keys = set()
    for path in glob.glob(os.path.join(pkg, "app*.py")):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "_slider":
                keys.update(k.value.value for k in n.keywords if k.arg == "key" and isinstance(k.value, ast.Constant))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "_reg" and n.args:
                a = n.args[0]
                if isinstance(a, ast.Constant):
                    keys.add(a.value)
                elif isinstance(a, ast.JoinedStr):
                    pattern = "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in a.values)
                    names = [k for k, _l in HOTKEY_LABELS] + ["lobby_notify", "lobby_remind", "notify_background_only",
                                                              "bp_cap_notify", "session_notify",    # 1.13, 1.38.27
                                                              "banner_missed_notify",
                                                              "official_remind",                     # 1.57.130
                                                              "show_map", "focus", "caption", "timer", "server",
                                                              "waiting", "floors", "record", "notes", "transparent",
                                                              "streak",                              # 1.57.118
                                                              "last_round", "score"] + \
                        [code for code, _l in LANGS] + ["chart_" + c for c in CHART_IDS] + \
                        list(TIMER_SLOTS)                                       # 1.57.116: ov.timer_<slot>
                    keys.update(pattern.format(k) for k in names)
    return keys


def test_every_control_of_the_hand_made_pages_exists():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    missing = qt_window.page_keys() - _registered_keys()
    assert not missing, sorted(missing)
    assert {"ov.caption", "st.dark", "st.hk.reject_map"} <= qt_window.page_keys()
    assert qt_window.page_keys("overview") == set()
    from fogscout.app import LANGS
    assert qt_window.GAME_LANGS == tuple(code for code, _l in LANGS)


def test_the_page_overlay_says_position_once_on_the_tab_of_the_map(qapp, keep):
    """FSC-0138: a heading "Position" stood right above the row "Position"."""
    from PySide6.QtWidgets import QLabel
    from fogscout import qt_window
    page = keep(qt_window.FormPage(lambda a, arg=None: None, "Overlay", qt_window.SPECS["overlay"]))
    page.show_states({"ov.anchor.label": {"text": "Position", "visible": True}})
    body = page.controls["ov.look"][2]
    assert [w.text() for w in body.findChildren(QLabel)].count("Position") == 1


def test_form_page_shows_states_and_posts_clicks(qapp, keep):
    from fogscout import qt_window
    posted = queue.Queue()
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.put((a, arg)), "Overlay", qt_window.SPECS["overlay"]))
    states = {"ov.pos": {"text": "Position"}, "ov.caption": {"text": "Map-Namen", "value": False, "enabled": True,
                                                             "visible": True, "tip": "Tipp"},
              "ov.anchor": {"value": "oben links", "values": ["automatisch", "oben links"], "enabled": True,
                            "visible": True},
              "ov.sel_size": {"value": 36.0, "lo": 15.0, "hi": 90.0, "label": "Grösse", "text": "36 %", "visible": True},
              "ov.map_size_reset": {"text": "Zurücksetzen", "visible": False, "enabled": True},
              "ov.pos_hint": {"text": "", "visible": True}}
    page.show_states(states)
    kind, check, _x = page.controls["ov.caption"]
    assert check.text() == "Map-Namen" and not check.isChecked() and check.toolTip() == "Tipp"
    combo = page.controls["ov.anchor"][1]
    assert combo.currentText() == "oben links" and combo.count() == 2
    name, slider, value = page.controls["ov.sel_size"][2]
    assert (slider.minimum(), slider.maximum(), slider.value(), value.text()) == (15, 90, 36, "36 %")
    assert page.controls["ov.map_size_reset"][1].isHidden() and page.controls["ov.pos_hint"][1].isHidden()
    kind, tabs, body = page.controls["ov.pos"]                 # 1.66.4: the cards of the page are tabs
    index = tabs.indexOf(body)                                 # 1.7.6: addressed by widget – tabs can be moved
    assert kind == "tab" and tabs.tabText(index) == "Allgemein" and tabs.count() == 11  # 1.2.12: one per element (1.57.73 Diagramme, 1.57.116 Timer, 1.57.125 1v1)
    assert [tabs.tabText(i) for i in range(11)] == ["Karte", "Infos", "Systemwerte", "Heute", "Musik", "Eingaben",
                                                    "Loadouts", "Diagramme", "Timer", "1v1", "Allgemein"]
    page.show_states({"ov.sys": {"text": "Systemwerte", "visible": False}})
    assert not tabs.isTabVisible(tabs.indexOf(page.controls["ov.sys"][2])) and tabs.isTabVisible(index)
    assert posted.empty()                                   # showing a state never sends anything back
    check.click()
    combo.activated.emit(0)
    slider.setValue(50)
    assert [posted.get_nowait() for _i in range(3)] == [("act", ("ov.caption", True)), ("act", ("ov.anchor", "automatisch")),
                                                        ("act", ("ov.sel_size", 50))]


def test_the_maps_page_has_realm_chips_and_the_chosen_map_beside_the_tiles(qapp, keep):
    """1.57.82 (draft A "Raster mit Detail"): the chosen map stands beside the tiles – on a narrow page instead of
    them – with what its tile says; Esc or "Schliessen" closes it. 1.57.103 (draft B): "Alle · Zuletzt · Favoriten"
    as chips in one line (as big as they are), the realms in a choice box beside them."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QListView
    from fogscout import qt_maps, qt_window
    posted = queue.Queue()
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.put((a, arg))))
    items = [(f"Realm mit langem Namen {i}", f"Map {i}", f"m{i}", 1) for i in range(12)]
    page.resize(1100, 700)
    page.show()
    page.show_maps(items, None, {}, [], marks={("m0", 1): ("7 Runden · Ø 2,9 Kills · Grösse 120 %", "", True,
                                                           "Grösse 120 %")})
    qapp.processEvents()
    r = page.realms
    assert r.flow() == QListView.LeftToRight and not r.isWrapping() and r.count() == 2      # Alle, Favoriten
    rects = [r.visualItemRect(r.item(i)) for i in range(r.count())]
    assert len({q.top() for q in rects}) == 1                                 # one line of chips
    assert max(q.bottom() for q in rects) <= r.height() and max(q.right() for q in rects) <= r.width()
    assert page.realm_keys() == [f"Realm mit langem Namen {i}" for i in range(12)]
    assert page.realm_pick.itemText(1) == "Realm mit langem Namen 0 (1)"
    assert not page.detail_open() and page.detail.isHidden() and page.grid_scroll.isVisible()
    page.open_big(("m0", 1))
    page.show_preview(("m0", 1, "Map 0", "Realm 0", None, ""))
    assert page.detail_open() and page.detail.isVisible() and page.grid_scroll.isVisible()
    # 1.57.205: the pane shows the map's own values only – its rounds are in the profile below (mapprofile)
    assert page.detail.width() == qt_maps.DETAIL_W and page.p_info.text() == "Grösse 120 %"
    assert page.p_back.text() == "Schliessen"
    page.resize(qt_maps.DETAIL_BESIDE - 60, 700)                              # narrow: the map instead of the tiles
    qapp.processEvents()
    assert page.detail.isVisible() and page.grid_scroll.isHidden()
    QTest.keyClick(page, Qt.Key_Escape)
    assert not page.detail_open() and page.detail.isHidden() and page.grid_scroll.isVisible()
    page.show_preview(("m1", 1, "Map 1", "Realm 1", None, ""))                # a map without a mark: no line
    assert page.p_info.isHidden()


def test_maps_page_lists_by_realm_and_posts_the_pick(qapp, keep, tmp_path):
    """1.66.4 (variant A): realms left with counts, "Alle Maps" / "Zuletzt gespielt" on top, the tiles of the
    chosen realm; the realm of the shown map first; the search shows all realms."""
    from PIL import Image
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    posted = queue.Queue()
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.put((a, arg))))
    items = [("MacMillan", "Coal Tower", "coal", 1), ("MacMillan", "Suffocation Pit", "pit", 1),
             ("Autohaven", "Azarov's Resting Place", "azarov", 1)]
    pic = tmp_path / "coal.png"
    Image.new("RGBA", (300, 600), "red").save(pic)
    page.show_maps(items, ("pit", 1), {("coal", 1): str(pic)}, ["azarov"])
    rows = [page.realms.item(i).text() for i in range(page.realms.count())]
    assert rows == ["Alle Maps\t3", "Zuletzt gespielt\t1", "Favoriten\t0"]
    assert page.realm_keys() == ["MacMillan", "Autohaven"]
    assert page.realm_pick.currentData() == "MacMillan" and page.realms.currentRow() < 0   # the shown map's realm
    assert Qt.UserRole
    shown = lambda: {t.key for t in page.visible_tiles()}                               # noqa: E731
    assert shown() == {("coal", 1), ("pit", 1)} and page._tiles[("pit", 1)].property("current")
    assert set(page._tiles) == {("coal", 1), ("pit", 1), ("azarov", 1)}       # 1.8.72: every map has its tile
    page.load_all()
    assert not page._tiles[("coal", 1)].pic.pixmap().isNull()
    page.realms.setCurrentRow(1)
    assert shown() == {("azarov", 1)} and page.visible_tiles()[0] is not page._tiles[("azarov", 1)]  # own tile
    page.realms.setCurrentRow(0)
    assert len(page.visible_tiles()) == 3
    page.search.setText("coal")
    page.show_in_game(("coal", 1))
    page._pick_first()                                                 # Enter right after typing: waits for the hits
    assert [posted.get_nowait() for _i in range(2)] == [("search", "coal"), ("show_map", ("coal", 1))]
    page.search_known("coa")                                           # an answer to the text before: not yet
    page.show_maps(items, ("pit", 1), {}, ["azarov"], found={("azarov", 1)})
    assert posted.empty()
    page.search_known("coal")
    page.show_maps(items, ("pit", 1), {}, ["azarov"], found={("coal", 1)})
    assert posted.get_nowait() == ("show_map", ("coal", 1)) and posted.empty()


def test_maps_page_shows_a_map_big_after_a_click(qapp, keep):
    from PIL import Image
    from fogscout import qt_window
    posted = queue.Queue()
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.put((a, arg))))
    page.resize(900, 700)
    items = [("MacMillan", "Coal Tower", "coal", 1), ("MacMillan", "Suffocation Pit", "pit", 1)]
    page.show_maps(items, ("pit", 1))
    assert posted.empty() and not page.detail_open()          # marking the shown map is no click
    page.clicked(("coal", 1))
    page.show_in_game(("coal", 1))                                     # a double click: no big view
    page._clicker.timeout.emit()
    assert posted.get_nowait() == ("show_map", ("coal", 1)) and not page.detail_open()
    page.clicked(("coal", 1))
    page._clicker.timeout.emit()
    assert posted.get_nowait() == ("map_preview", ("coal", 1)) and page.detail_open()
    page.show_preview(("coal", 1, "Coal Tower", "The MacMillan Estate", Image.new("RGBA", (200, 400), "red")))
    assert page.p_name.text() == "Coal Tower" and page.p_show.isEnabled()
    assert page.p_pic.pixmap() is not None and not page.p_pic.pixmap().isNull()
    page.p_show.click()
    assert posted.get_nowait() == ("show_map", ("coal", 1))
    page.p_back.click()
    assert not page.detail_open()


# ------------------------------------------------------------------ pages built from a tab of the UI model
NODE = {"kind": "box", "key": ".t", "side": "top", "row": False, "children": [
    {"kind": "big", "key": ".t.sum", "side": "top"},
    {"kind": "box", "key": ".t.row", "side": "top", "row": True, "children": [
        {"kind": "button", "key": ".t.row.clear", "side": "left"},
        {"kind": "combo", "key": ".t.row.by", "side": "right"}]},
    {"kind": "tabs", "key": ".t.nb", "side": "top", "children": [
        {"kind": "box", "key": ".t.nb.a", "side": "top", "row": False, "children": [
            {"kind": "table", "key": ".t.nb.a.tree", "side": "top"}]},
        {"kind": "box", "key": ".t.nb.b", "side": "top", "row": False, "children": [
            {"kind": "chart", "key": ".t.nb.b.chart", "side": "top"}]}]}]}


def test_auto_page_shows_a_tab(qapp, keep):
    from fogscout import qt_window
    posted = queue.Queue()
    page = keep(qt_window.AutoPage(lambda a, arg=None: posted.put((a, arg)), "Statistik", NODE))
    assert page.visible_keys() >= {".t.sum", ".t.row.clear", ".t.nb.a.tree"}
    assert ".t.nb.b.chart" not in page.visible_keys()            # the other tab is not read
    states = {".t.sum": {"text": "4 Runden", "visible": True},
              ".t.row.clear": {"text": "Verlauf löschen", "enabled": True, "visible": True, "tip": ""},
              ".t.nb": {"tabs": ["Maps", "Verlauf"], "index": 0, "visible": True},
              ".t.nb.a.tree": {"visible": True, "selectable": True, "selection": ["I002"],
                               "columns": [("#0", "Region", "w"), ("ping", "Ping", "e")],
                               "colours": {"p_bad": "#e06c6c"},
                               "rows": [("g:eu", 0, "☑ Europa", [], [], True),
                                        ("I002", 1, "Frankfurt", ["31 ms"], ["p_bad"], False)]}}
    page.show_states(states)
    tw = page.controls[".t.nb"][1]
    assert [tw.tabText(i) for i in range(tw.count())] == ["Maps", "Verlauf"]
    table = page.controls[".t.nb.a.tree"][1]
    eu = table.topLevelItem(0)
    assert eu.text(0) == "☑ Europa" and eu.child(0).text(1) == "31 ms" and eu.child(0).isSelected()
    assert posted.empty()
    table.itemClicked.emit(eu.child(0), 0)
    table._sort(1)
    tw.setCurrentIndex(1)
    assert [posted.get_nowait() for _i in range(3)] == [("act", (".t.nb.a.tree", ("click", "I002"))),
                                                        ("act", (".t.nb.a.tree", ("sort", "ping"))),
                                                        ("act", (".t.nb", 1))]
    assert ".t.nb.b.chart" in page.visible_keys()


def test_filling_tabs_take_the_page_and_tick_boxes_show(qapp, keep):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QScrollArea
    from fogscout import qt_window
    node = {"kind": "box", "key": ".s", "side": "top", "row": False, "children": [
        {"kind": "tabs", "key": ".s.nb", "side": "top", "fill": True, "children": [
            {"kind": "box", "key": ".s.nb.a", "side": "top", "row": False, "children": [
                {"kind": "table", "key": ".s.nb.a.tree", "side": "top", "fit": False}]}]},
        {"kind": "table", "key": ".s.regions", "side": "top", "fit": True}]}
    page = keep(qt_window.AutoPage(lambda a, arg=None: None, "Statistik", node))
    tw = page.controls[".s.nb"][1]
    assert isinstance(tw.widget(0), QScrollArea)               # the tab's page scrolls, the filters stay
    assert not any(sa.isAncestorOf(tw) for sa in page.findChildren(QScrollArea))   # the page itself does not
    regions = page.controls[".s.regions"][1]
    page.show_states({".s.regions": {"visible": True, "selectable": True, "selection": [], "colours": {},
                                     "columns": [("#0", "Region", "w"), ("ping", "Ping", "e")], "stretch": 0,
                                     "widths": [215, 78],
                                     "rows": [("g:eu", 0, "Europa", [], ["group", "check:part"], True),
                                              ("r:fra", 1, "Frankfurt", ["31 ms"], ["check:on"], False),
                                              ("r:dub", 1, "Irland", ["40 ms"], ["check:off"], False)]}})
    eu = regions.topLevelItem(0)
    assert [eu.checkState(0), eu.child(0).checkState(0), eu.child(1).checkState(0)] == \
        [Qt.PartiallyChecked, Qt.Checked, Qt.Unchecked]
    assert regions.maximumHeight() < 300                      # as tall as its three rows, no empty box
    assert regions.columnWidth(1) >= 78                       # the model's width: room for "31 ms"


def test_a_table_with_tick_boxes_is_wide_enough_for_its_names_and_follows_its_font(qapp, keep):
    """1.55.7 (audit V-3, 150 % in a small window): the server regions ended in "…" while the hosts column had room –
    Qt's size hint leaves the style sheet's tick box out, and the widths were measured before the style sheet's
    font. The name column has room for name, indent and tick box; a bigger font (zoom) widens it again."""
    from fogscout.qt_views import CHECK_SLACK, Table
    t = keep(Table(".srv", lambda *a: None))
    t.setStyleSheet("QTreeWidget { font-size: 13px; }")
    name = "USA West (N. Kalifornien) und noch etwas länger"
    t.show_state({"visible": True, "selectable": True, "selection": [], "colours": {}, "stretch": 1,
                  "columns": [("#0", "Region", "w"), ("state", "hosts-Datei", "w")], "widths": [100, 120],
                  "rows": [("g:us", 0, "Amerika", [""], ["group", "check:part"], True),
                           ("r:usw", 1, name, ["–"], ["check:on"], False)]})
    small = t.columnWidth(0)
    assert small >= t.fontMetrics().horizontalAdvance(name) + t.indentation() + CHECK_SLACK
    t.setStyleSheet("QTreeWidget { font-size: 20px; }")       # the text zoom changed while the window runs
    qapp.processEvents()
    assert t.columnWidth(0) >= t.fontMetrics().horizontalAdvance(name) + t.indentation() + CHECK_SLACK > small


def test_a_tab_row_too_wide_even_when_dense_shortens_its_titles(qapp, keep):
    """1.55.7 (audit V-2, settings at 150 % in a 1100-px window): the six tabs did not fit even with the dense
    padding and the last one sat cut behind scroll arrows. Then the titles end in "…" (whole title on hover);
    with room again the row is as before."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QWidget
    from fogscout.qt_pages import FitTabs
    tabs = keep(FitTabs())
    titles = ["Allgemein", "Erkennung", "Hotkeys", "Match-Daten", "Aufnahmen", "Verbindungen"]
    for t in titles:
        tabs.addTab(QWidget(), t)
    natural = tabs.tabBar().sizeHint().width()
    tabs.resize(natural + 50, 200)
    tabs._dense_fit()
    assert tabs.tabBar().usesScrollButtons() and not tabs.tabBar().property("dense")
    tabs.resize(natural - tabs.tabBar().count() * FitTabs.DENSE_SAVES + 10, 200)     # dense is enough
    tabs._dense_fit()
    assert tabs.tabBar().property("dense") and tabs.tabBar().usesScrollButtons()
    tabs.resize(natural // 2, 200)                                                    # not even dense
    tabs._dense_fit()
    bar = tabs.tabBar()
    assert not bar.usesScrollButtons() and bar.elideMode() == Qt.ElideRight
    assert [bar.tabToolTip(i) for i in range(bar.count())] == titles
    tabs.resize(natural + bar.count() * FitTabs.DENSE_SAVES + 50, 200)   # (no style sheet here: dense saves nothing)
    tabs._dense_fit()
    assert bar.usesScrollButtons() and not bar.property("dense") and not bar.tabToolTip(0)


def test_cards_can_be_put_in_own_order(qapp, keep):
    """Drag a card at its grip: the others make room, the new order is posted and comes back after a restart;
    an order that does not fit (other version) shows the built-in one."""
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    posted = queue.Queue()
    spec = (("card", "a", (("hint", "a.t"),)), ("card", "b", (("hint", "b.t"),)), ("card", "c", (("hint", "c.t"),)),
            ("row", (("button", "more"), ("stretch",))), ("card", "d", (("hint", "d.t"),)))
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.put((a, arg)), "Einstellungen", spec, "settings"))
    page.resize(700, 900)
    page.show()
    qapp.processEvents()
    first, second = page.columns                              # the "more" button splits the cards
    assert first.ids() == ["a", "b", "c"] and second.ids() == ["d"]
    card_c = dict(first.cards)["c"]
    grip = card_c.findChild(qt_window.Grip)
    assert grip is not None
    from PySide6.QtCore import QPoint
    from PySide6.QtTest import QTest
    top = dict(first.cards)["a"]
    QTest.mousePress(grip, Qt.LeftButton, Qt.NoModifier, QPoint(8, 9))     # the mouse at the grip
    assert card_c.property("dragging") is True
    target = grip.mapFromGlobal(first.mapToGlobal(top.geometry().topLeft()))
    QTest.mouseMove(grip, target)                                          # up to the top
    QTest.mouseRelease(grip, Qt.LeftButton, Qt.NoModifier, target)
    assert first.ids() == ["c", "a", "b"] and card_c.property("dragging") is False
    assert posted.get_nowait() == ("card_order", ("settings", 0, ["c", "a", "b"]))
    first.begin(card_c)
    first.end()                                                # picked up and put down: nothing to save
    assert posted.empty()
    page.apply_order({"0": ["b", "c", "a"]})
    assert first.ids() == ["b", "c", "a"]
    page.apply_order({"0": ["b", "x", "a"]})                   # unknown card: built-in order
    assert first.ids() == ["a", "b", "c"]


def test_moved_card_keeps_the_page_still_and_tabs_in_shown_order(qapp, keep):
    """1.62.2 (user: Updates at position 2, a click made the page jump down): a button that disables itself
    took the focus by click and passed it on in the tab order of creation – to a card far below."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QPushButton, QScrollArea
    from fogscout import qt_window
    posted = queue.Queue()
    spec = tuple(("card", k, (("button", k + ".b"),) + tuple(("hint", f"{k}.h{i}") for i in range(12)))
                 for k in "abcd")
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.put((a, arg)), "Einstellungen", spec, "settings"))
    page.resize(700, 400)
    page.show()
    for k in "abcd":
        page.controls[k + ".h0"][1].setText("Zeile\n" * 4)
    page.apply_order({"0": ["a", "d", "b", "c"]})
    qapp.processEvents()
    button = page.controls["d.b"][1]
    assert isinstance(button, QPushButton) and not button.focusPolicy() & Qt.ClickFocus
    bar = page.findChildren(QScrollArea)[0].verticalScrollBar()
    bar.setValue(0)
    button.clicked.connect(lambda: button.setEnabled(False))   # like "Jetzt nach Updates suchen"
    QTest.mouseClick(button, Qt.LeftButton, Qt.NoModifier, QPoint(5, 5))
    qapp.processEvents()
    assert bar.value() == 0
    chain, w = [], page.controls["a.b"][1]
    for _ in range(4):
        chain.append(w)
        w = w.nextInFocusChain()
        while not isinstance(w, QPushButton):
            w = w.nextInFocusChain()
    assert chain == [page.controls[k + ".b"][1] for k in "adbc"]


def test_chart_draws_columns_and_a_line(qapp, keep):
    from fogscout import qt_window
    chart = keep(qt_window.Chart())
    chart.resize(600, 400)
    bars = [(2.5, "KW 40", "2,5 Kills · 4 Runden"), (None, "KW 41", ""), (3.0, "KW 42", "3,0 Kills · 2 Runden")]
    temps = [(71.0, "Mo", "71 °C"), (74.0, "Di", "74 °C")]
    chart.show_state({"dark": True, "panels": ("killer", "temp"), "data": {
        "killer": {"title": "Killer", "empty": "", "ticks": [(0, "0"), (4, "4")], "max": 4, "bars": bars,
                   "last": "3,0"},
        "temp": {"title": "GPU", "empty": "", "ticks": [(70, "70")], "max": 76, "min": 70, "bars": temps,
                 "last": "74 °C", "kind": "line"}}})
    img = chart.grab().toImage()
    assert not img.isNull() and len(chart._hits) == 4               # 2 columns + 2 points, hover areas
    assert chart.minimumHeight() == 2 * (chart.PANEL_H + 10)


def test_questions_and_notes_open_a_small_window_to_answer(qapp, keep):
    """1.8.44 (user: a small window to confirm instead of the bar at the top): OK/Cancel and notes in MessageBox –
    application-modal, opened with show() (no exec()), waiting while the main window is hidden."""
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    box = win.message
    win.show_question(("Verlauf löschen", "Alle <Runden> löschen?", True))
    assert box.isHidden()                                   # the window is in the tray: it waits
    win.show()
    win.show_question(("Verlauf löschen", "Alle <Runden> löschen?", True))
    assert box.isVisible() and box.windowModality() == Qt.ApplicationModal
    assert box.heading.text() == "Verlauf löschen" and box.text.text() == "Alle <Runden> löschen?"
    assert box.text.textFormat() == Qt.PlainText and not box.cancel.isHidden()
    win.show_question(("Verlauf löschen", "Alle <Runden> löschen?", True))     # the next refresh: no second answer
    box.ok.click()
    assert box.isHidden() and posted.get_nowait() == ("answer", True)
    box.ok.click()                                          # answered once only
    assert posted.empty()
    win.show_question(None)
    win.show_question(("Hinweis", "Nur zur Info", False), activate=False)      # DBD in front: no focus taken
    assert box.isVisible() and box.cancel.isHidden() and box.testAttribute(Qt.WA_ShowWithoutActivating)
    box.reject()                                            # Esc / X
    assert box.isHidden() and posted.get_nowait() == ("answer", False)
    win.show_question(None)
    win.show_question(("Frage", "Weg damit?", True))
    win.show_question(None)                                 # taken back by the program: no answer
    assert box.isHidden() and posted.empty()
    win.allow_close = True
    win.close()


def test_ask_runs_the_action_again_after_ok():
    from fogscout.app_qt import QtShell
    calls = []

    class Shell(QtShell):
        qt = SimpleNamespace(bring_to_front=lambda: None)
        _qt_question = None

        def _qt_refresh(self, force=False):
            pass

        def clear(self):
            if self._ask("Verlauf löschen", "Sicher?", self.clear):
                calls.append("cleared")

    s = Shell()
    s.clear()
    assert calls == [] and s._qt_question[0] == "Verlauf löschen"
    s._qt_answer(False)
    assert calls == [] and s._qt_question is None
    s.clear()
    s._qt_answer(True)
    assert calls == ["cleared"] and s._qt_question is None


# ------------------------------------------------------------------ detection, log, hotkeys, files
def test_log_view_colours_and_escapes(qapp, keep):
    from fogscout import qt_window
    log = keep(qt_window.LogView())
    log.show_state({"dark": True, "lines": [("12:00:01", "Fehler", "<kaputt>"), ("12:00:02", "System", "Bereit.")]})
    text = log.toPlainText()
    assert "<kaputt>" in text and "Bereit." in text and text.index("kaputt") < text.index("Bereit")
    log.show_state({"dark": True, "lines": [("12:00:01", "Fehler", "<kaputt>"), ("12:00:02", "System", "Bereit.")]})



def test_an_empty_table_and_an_empty_log_say_why(qapp, keep):
    """1.24.3 (phase 2): a table whose filters hide every row draws the model's words (``empty``) instead of a
    blank box, a table with rows does not; the log names search and categories when no line is left."""
    from fogscout import qt_window
    t = keep(qt_window.Table("t", lambda a, arg=None: None))
    t.resize(400, 200)
    cols = [("a", "A", "w")]
    t.show_state({"columns": cols, "rows": [], "empty": "Nichts passt."})
    t.show()
    qapp.processEvents()
    assert t._empty == "Nichts passt." and not t.grab().toImage().isNull()
    t.show_state({"columns": cols, "rows": [("r1", 0, "", ["x"], [], False)], "empty": ""})
    assert t._empty == "" and t.topLevelItemCount() == 1
    log = keep(qt_window.LogView())
    log.show_state({"lines": [], "dark": True, "rev": 1})
    assert log.document().isEmpty() and log.placeholderText().startswith("Keine Zeilen – das Log ist leer")


def test_log_view_appends_new_lines_and_rebuilds_only_when_needed(qapp, keep):
    from fogscout import qt_window
    log = keep(qt_window.LogView())
    a, b, c = ("12:00:01", "System", "eins"), ("12:00:02", "System", "zwei"), ("12:00:03", "Fehler", "drei")
    log.show_state({"dark": True, "rev": 0, "lines": [a, b]})
    doc = log.document()
    first = doc.firstBlock()
    log.show_state({"dark": True, "rev": 0, "lines": [a, b, c]})
    assert doc.blockCount() == 3 and doc.firstBlock() == first          # appended, the old lines untouched
    assert log.toPlainText().splitlines()[-1].endswith("drei")
    log.show_state({"dark": True, "rev": 1, "lines": [c]})               # filter changed: shown anew
    assert log.toPlainText().strip().endswith("drei") and "eins" not in log.toPlainText()
    many = [(f"12:{i // 60:02d}:{i % 60:02d}", "System", f"Zeile {i}") for i in range(500)]
    log.show_state({"dark": True, "rev": 2, "lines": many})
    assert doc.blockCount() <= qt_window.LogView.MAX_LINES               # never more than the last 400


def test_table_updates_values_in_place(qapp, keep):
    from fogscout import qt_window
    t = keep(qt_window.Table(".t", lambda a, arg=None: None))
    cols = [("#0", "Region", "w"), ("ping", "Ping", "e")]
    rows = [("g:eu", 0, "Europa", [], [], True), ("r:fra", 1, "Frankfurt", ["31 ms"], ["p_good"], False)]
    colours = {"p_good": "#7cc47f", "p_bad": "#e06c6c"}
    t.show_state({"columns": cols, "rows": rows, "colours": colours, "selection": [], "selectable": True})
    fra = t.topLevelItem(0).child(0)
    rows2 = [rows[0], ("r:fra", 1, "Frankfurt", ["95 ms"], ["p_bad"], False)]
    t.show_state({"columns": cols, "rows": rows2, "colours": colours, "selection": ["r:fra"], "selectable": True})
    assert t.topLevelItem(0).child(0) is fra                             # same item: no rebuild
    assert fra.text(1) == "95 ms" and fra.foreground(1).color().name() == "#e06c6c" and fra.isSelected()
    rows3 = rows2 + [("r:lon", 1, "London", ["40 ms"], [], False)]
    t.show_state({"columns": cols, "rows": rows3, "colours": colours, "selection": [], "selectable": True})
    assert t.topLevelItem(0).childCount() == 2                           # another row: built anew

def test_hotkey_button_sends_the_keys_while_recording(qapp, keep):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    b = keep(qt_window.HotkeyButton("st.hk.rotate_map", lambda a, arg=None: posted.put((a, arg))))
    QTest.keyClick(b, Qt.Key_K, Qt.ControlModifier)                 # not recording: nothing
    assert posted.empty()
    b.click()
    QTest.keyClick(b, Qt.Key_Control)                               # a modifier alone: still waiting
    QTest.keyClick(b, Qt.Key_K, Qt.ControlModifier | Qt.AltModifier)
    QTest.keyClick(b, Qt.Key_F5)
    assert [posted.get_nowait() for _i in range(3)] == [
        ("hk_record", "st.hk.rotate_map"), ("hk_key", ("st.hk.rotate_map", ["ctrl", "alt"], "k", None)),
        ("hk_key", ("st.hk.rotate_map", [], "F5", None))]
    b.show_recording(True)
    b.show_recording(False)                                         # the App saved it: stop sending keys
    QTest.keyClick(b, Qt.Key_M, Qt.ControlModifier | Qt.AltModifier)
    assert posted.empty()


def test_auto_page_lays_out_a_grid(qapp, keep):
    from fogscout import qt_window
    node = {"kind": "card", "key": ".l", "row": False, "grid": True, "children": [
        {"kind": "check", "key": f".l.c{i}", "cell": (i // 5, i % 5)} for i in range(9)]}
    page = keep(qt_window.AutoPage(lambda a, arg=None: None, "Erkennung", node))
    page.show_states({f".l.c{i}": {"text": f"L{i}", "value": i < 2, "enabled": True, "visible": True}
                      for i in range(9)})
    checks = [page.controls[f".l.c{i}"][1] for i in range(9)]
    assert [c.isChecked() for c in checks[:3]] == [True, True, False] and checks[8].text() == "L8"


def test_a_long_explanation_of_a_model_page_is_shut_behind_a_fold(qapp, keep):
    """1.38.13 (plan stage 3, D4): the statistics' 300–500-character footers were always open; a model label marked
    ``ui.folded`` sits shut behind "Erklärung" (qt_pages.make_fold, the same fold as on the hand-made pages) and
    the search's way of going there (_open_tabs) opens it."""
    from fogscout import qt_window, uimodel
    from fogscout.app_qt import ui_layout
    assert uimodel.folded(uimodel.Label(None, text="x"))._dbdms_fold == "Erklärung"
    node = {"kind": "card", "key": ".c", "row": False, "grid": False, "children": [
        {"kind": "label", "key": ".c.a", "side": "top"},
        {"kind": "hint", "key": ".c.b", "side": "top", "fold": "Erklärung"}]}
    page = keep(qt_window.AutoPage(lambda a, arg=None: None, "Statistik", node))
    page.show_states({".c.a": {"text": "oben", "visible": True}, ".c.b": {"text": "lang " * 80, "visible": True}})
    page.resize(700, 400)
    page.show()
    qapp.processEvents()
    top, hint = page.controls[".c.a"][1], page.controls[".c.b"][1]
    from PySide6.QtWidgets import QPushButton
    fold = [b for b in page.findChildren(QPushButton, "fold")]
    assert len(fold) == 1 and fold[0].text() == "Erklärung"
    assert top.isVisible() and not hint.isVisible()
    qt_window._open_tabs(hint)
    qapp.processEvents()
    assert hint.isVisible()
    # the model carries the mark into the node
    root = uimodel.Frame(None)
    uimodel.folded(uimodel.Label(root, text="lang", style="Dim.TLabel")).pack()
    n = ui_layout(root, {})
    assert n["children"][0]["fold"] == "Erklärung"


def test_file_choice_is_not_modal(qapp, keep):
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.choose_file("save", "Einstellungen exportieren", "x.json")
    dlg = win._file_dialog
    assert not dlg.isModal() or dlg.windowModality() != 2               # never application-modal
    dlg.reject()
    assert posted.get_nowait() == ("file", (None, None))


def test_each_file_window_answers_the_one_who_asked(qapp, keep, tmp_path):
    """2.0: two clicks before the window was there opened two; the first answer, a no too, took the place of the other's."""
    from fogscout import qt_common, qt_window
    from fogscout.app_qt import QtShell
    posted, got = queue.Queue(), []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    app = SimpleNamespace(qt=win)
    QtShell._qt_file(app, "dir", "Clips", str(tmp_path), lambda p: got.append(("clips", p)))
    first = win._file_dialog
    QtShell._qt_file(app, "dir", "Farming", str(tmp_path), lambda p: got.append(("farming", p)))
    assert win._file_dialog is first and sum(d is first for d in qt_common._files_open) == len(qt_common._files_open) == 1
    first.filesSelected.emit([str(tmp_path)])
    first.reject()
    QtShell._qt_file(app, "dir", "Farming", str(tmp_path), lambda p: got.append(("farming", p)))
    assert win._file_dialog is not first
    win._file_dialog.filesSelected.emit([str(tmp_path)])
    win._file_dialog.reject()
    while not posted.empty():
        action, arg = posted.get_nowait()
        assert action == "file"
        arg[0](arg[1])
    assert got == [("clips", str(tmp_path)), ("farming", str(tmp_path))]


@pytest.mark.parametrize("win, own, admin, native", [(True, False, False, True), (True, True, False, False), (True, False, True, False),
                                                     (False, False, False, False)])
def test_whose_file_window_opens(qapp, keep, monkeypatch, win, own, admin, native):
    """Test round 2.0: the one of Windows – never with administrator rights, and not where the user wants ours."""
    from PySide6.QtWidgets import QFileDialog, QWidget
    from fogscout import launch, qt_common
    monkeypatch.setattr(qt_common, "sys", SimpleNamespace(platform="win32" if win else "linux"))
    monkeypatch.setattr(launch, "elevated", lambda: admin)
    monkeypatch.setattr(qt_common, "OWN_FILES", [own])
    dlg = qt_common.ask_file(keep(QWidget()), "open", "x", "", "* (*.*)", lambda p: None)
    assert dlg.testOption(QFileDialog.DontUseNativeDialog) is not native
    dlg.reject()


@pytest.mark.parametrize("theme_name", list(qt_theme.THEMES))
def test_the_writing_on_oled_black_is_softer_and_still_clear(theme_name):
    """Test round 2.0: no stronger contrast than in the dark design, and the quieter lines stay quieter."""
    try:
        qt_theme.set_theme(theme_name)
        dark = qt_theme.colours(True)
        qt_theme.set_theme(theme_name, oled=True)
        oled = qt_theme.colours(True)
    finally:
        qt_theme.set_theme("gold")
    on = lambda c, k: qt_theme.contrast(c[k], c["bg"])                              # noqa: E731
    assert 9 < on(oled, "fg") <= on(dark, "fg") and on(oled, "fg") > on(oled, "dim") + 2 and on(oled, "head") > on(oled, "fg")


@pytest.mark.parametrize("own", ("",) + qt_theme.SWATCHES + ("#ffffff", "#000000", "#ffff00", "#000080"))
def test_oled_black_is_almost_black_and_every_word_on_it_can_be_read(own):
    """FSC-0138: the user chose "Sehr dunkles Grau statt Schwarz" – every surface is darker than in the dark design, none is black
    (a pixel that is off), and what is written there keeps its contrast with every theme and own colour."""
    try:
        for name in ("custom",) if own else qt_theme.THEMES:
            qt_theme.set_theme(name, False, own or None)
            dark = qt_theme.colours(True)
            qt_theme.set_theme(name, True, own or None)
            c = qt_theme.colours(True)
            for k in ("bg", "panel", "field", "card", "nav", "nav_sel", "bar", "btn", "btn_hover", "hover"):
                red, green, blue = (int(c[k][i:i + 2], 16) for i in (1, 3, 5))
                assert min(red, green, blue) >= 12 and (name == "table" or qt_theme.contrast(c[k], "#000000") < qt_theme.contrast(dark[k], "#000000")), (name, k)
            for ink in ("fg", "head", "dim", "accent", *qt_theme.STATE_KINDS, "danger"):
                for bg in ("bg", "panel", "field", "card", "nav"):
                    assert qt_theme.contrast(c[ink], c[bg]) >= qt_theme.MIN_CONTRAST, (name, ink, bg)
            for bg in ("btn", "btn_hover", "sel_bg"):
                assert min(qt_theme.contrast(c[k], c[bg]) for k in ("fg", "dim", "danger")) >= qt_theme.MIN_CONTRAST, (name, bg)
    finally:
        qt_theme.set_theme("gold")


def test_nothing_calls_oled_black_true_black():
    """… and the small picture to choose it by shows its own colours."""
    from fogscout import i18n, qt_rows, settingspec, tooltip
    assert qt_rows.LOOKS[2][:2] == (qt_theme.OLED["bg"], qt_theme.OLED["card"])
    [row] = [i[2] for i in settingspec.GENERAL[0][4] if i[0] == "item" and "OLED" in i[2]]
    for lang, almost in (("de", "fast schwarz"), ("en", "almost black"), ("it", "quasi ner"), ("ru", "почти чёрн"), ("zh", "近黑色"), ("ja", "ほぼ黒"), ("ko", "거의 검은색")):
        for text in (row, tooltip.TIPS["OLED-Schwarz"]):
            assert almost in (i18n.table(lang)[text] if lang != "de" else text), (lang, text)


def test_a_file_window_answers_once_and_none_stays_behind(qapp, keep, tmp_path, monkeypatch):
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QWidget
    from fogscout import qt_common
    monkeypatch.chdir(tmp_path)
    (tmp_path / "in").mkdir()
    (tmp_path / "in" / "a.mp4").write_bytes(b"x")
    picked, parent = [], keep(QWidget())
    for mode, want in (("open", str(tmp_path / "in" / "a.mp4")), ("many", [str(tmp_path / "in" / "a.mp4")]), ("dir", str(tmp_path / "in"))):
        dlg = qt_common.ask_file(parent, mode, "x", str(tmp_path), "" if mode == "dir" else "* (*.*)", picked.append)
        os.chdir(tmp_path / "in")                                 # as the window of Windows may do
        dlg.filesSelected.emit([want] if mode != "many" else want)
        dlg.reject()
        assert picked == [want] and os.getcwd() == str(tmp_path)
        picked.clear()
    places = {"docs": str(tmp_path / "docs"), "home": str(tmp_path / "in")}
    monkeypatch.setattr(qt_common, "QStandardPaths", SimpleNamespace(DocumentsLocation="docs", HomeLocation="home", writableLocation=places.get))
    for there in ("home", "docs"):                                # without documents: the user's folder, never the program's
        picked.clear()
        dlg = qt_common.ask_file(parent, "save", "x", "a.zip", "ZIP (*.zip)", picked.append, suffix="zip")
        assert dlg.defaultSuffix() == "zip" and os.path.samefile(dlg.directory().absolutePath(), places[there])
        if there == "home":
            dlg.reject()
            (tmp_path / "docs").mkdir()
    picked.clear()
    qt_common.close_files()                                       # the program ends
    assert picked == [None] and qt_common._files_open == []
    dlg = qt_common.ask_file(parent, "open", "x", "", "* (*.*)", picked.append)
    dlg.done(1)                                                   # something without a path: a phone, an address
    assert picked == [None, None] and qt_common._files_open == []
    other = QWidget()
    qt_common.ask_file(other, "open", "x", "", "* (*.*)", picked.append)
    os.chdir(tmp_path / "in")
    dlg = qt_common.ask_file(parent, "open", "x", "", "* (*.*)", picked.append)      # a second one meanwhile
    other.deleteLater()                                           # the editor of the first is closed
    qapp.sendPostedEvents(None, QEvent.DeferredDelete)
    assert os.getcwd() == str(tmp_path) and picked == [None, None] and qt_common._files_open == [dlg]
    qt_common.close_files()
    assert picked == [None] * 3 and os.getcwd() == str(tmp_path)


def test_no_file_window_stops_the_program():
    """exec() and Qt's getOpenFileName run a loop of their own in the window's thread; every place asks through ask_file."""
    import ast
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout")
    for name in sorted(n for n in os.listdir(root) if n.endswith(".py")):
        with open(os.path.join(root, name), encoding="utf-8") as fh:
            text = fh.read()
        if "QFileDialog" in text:
            assert name == "qt_common.py", name
            assert not [n.attr for n in ast.walk(ast.parse(text)) if isinstance(n, ast.Attribute)
                        and (n.attr.startswith(("getOpen", "getSave", "getExisting")) or n.attr in ("exec", "exec_"))]


def test_hotkey_from_the_window_is_checked():
    from fogscout.app_hotkeys import Hotkeys
    seen = []

    class H(Hotkeys):
        _hk_rec, _hk_mods = "rotate_map", set()

        def _hk_key(self, e):
            seen.append((set(self._hk_mods), e.keysym, e.keycode))

    h = H()
    h._hk_qt_key("rotate_map", ["ctrl", "alt"], "k", None)
    h._hk_qt_key("scan_now", ["ctrl"], "s", None)                    # not the one recording: ignored
    assert seen == [({"ctrl", "alt"}, "k", None)]


def test_every_way_of_changing_a_hotkey_leaves_one_hotkey_thread():
    """1.55.3 (audit B2): the right-click "Standard"/"Aus" (_hk_set) started a new hotkey thread without stopping
    the running one – two threads registered the same keys. Every path stops and joins the old one first."""
    from fogscout.app_hotkeys import Hotkeys
    from fogscout.config import DEFAULTS

    class Thread:
        def __init__(self):
            self.alive, self.stops, self.joined = True, 0, False

        def is_alive(self):
            return self.alive

        def stop(self):
            self.stops += 1
            self.alive = False

        def join(self, timeout=None):
            self.joined = True

    class Var:
        def set(self, v):
            pass

    class Button:
        def configure(self, **kw):
            pass

    class H(Hotkeys):
        def __init__(self):
            self.settings = {"hotkeys": dict(DEFAULTS["hotkeys"])}
            self._hk_rec, self._hk_mods, self.hk_status = None, set(), Var()
            self.hk_buttons = {k: Button() for k in DEFAULTS["hotkeys"]}
            self.threads = []
            self.hotkeys = self._start_hotkeys()

        def _start_hotkeys(self):
            self.threads.append(Thread())
            return self.threads[-1]

        def _save_soon(self):
            pass

        def _log(self, *a):
            pass

    key = next(iter(DEFAULTS["hotkeys"]))
    for change in (lambda h: h._hk_set(key, "off"), lambda h: h._hk_set(key, "default"), lambda h: h._hk_defaults(),
                   lambda h: (h._hk_begin(key), h._hk_stop(save=True, combo="ctrl+alt+f9"))):
        h = H()
        change(h)
        assert [t.alive for t in h.threads] == [False, True]          # the old one ended, one runs
        assert h.threads[0].stops == 1 and h.threads[0].joined and h.hotkeys is h.threads[1]


# ------------------------------------------------------------------ dialogs
def test_dialog_window_mirrors_and_closes_both_ways(qapp, keep):
    from PIL import Image
    from fogscout import qt_window
    posted = queue.Queue()
    node = {"kind": "box", "key": ".d", "row": False, "children": [
        {"kind": "radio", "key": ".d.new"}, {"kind": "entry", "key": ".d.name"},
        {"kind": "combo", "key": ".d.realm"}, {"kind": "image", "key": ".d.after"},
        {"kind": "button", "key": ".d.save"}]}
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.open_dialog(".d", "Kartenbild hinzufügen", node)
    dlg = win.dialogs[".d"]
    pic = Image.new("RGBA", (80, 120), (200, 0, 0, 255))
    win.show_dialog_states(".d", {
        ".d.new": {"text": "Neue Map", "value": True, "enabled": True, "visible": True},
        ".d.name": {"value": "Shattered Square", "enabled": True, "visible": True},
        ".d.realm": {"value": "Ormond", "values": ["Autohaven"], "editable": True, "enabled": True, "visible": True},
        ".d.after": {"text": "Ergebnis", "pil": pic, "visible": True},
        ".d.save": {"text": "Speichern", "enabled": True, "visible": True}})
    c = dlg.page.controls
    assert c[".d.new"][1].isChecked() and c[".d.name"][1].text() == "Shattered Square"
    assert c[".d.realm"][1].isEditable() and c[".d.realm"][1].currentText() == "Ormond"
    assert not c[".d.after"][1].pixmap().isNull()
    assert posted.empty()
    c[".d.name"][1].textEdited.emit("Shattered Sq")
    c[".d.new"][1].click()
    assert [posted.get_nowait() for _i in range(2)] == [("act", (".d.name", "Shattered Sq")), ("act", (".d.new", None))]
    win.close_dialog(".d")                                    # closed by the App (saved): no echo back
    assert posted.empty() and ".d" not in win.dialogs
    win.open_dialog(".d", "x", node)
    win.dialogs[".d"].reject()                                # Esc / X: the model's dialog goes too
    assert posted.get_nowait() == ("dlg_close", ".d")


def test_icons_grow_with_the_text_zoom_and_stay_on_their_column(qapp, keep):
    """1.55.7 (audit V-4, no decision against it in HISTORY): the navigation's icons and the drawn signs kept their
    100 % size at 150 % text – small beside the words. They grow with the zoom (rounded); the compass and the state
    dot stay centred on the icons' column (1.24.7)."""
    from PySide6.QtWidgets import QPushButton
    from fogscout import qt_window
    from fogscout.qt_common import set_glyph
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1200, 800)
    win.show()
    button = keep(QPushButton("Knopf"))
    try:
        for zoom in (1.0, 1.5):
            win.apply_theme(True, zoom)
            qapp.processEvents()
            side = round(qt_window.NAV_ICON * zoom)
            assert win.nav.iconSize().width() == side == qt_window.nav_icon_px()
            img = qt_window.nav_icon("maps", "#c9a227", 2.0).toImage()
            assert img.width() == 2 * side
            set_glyph(button, "search")
            assert button.iconSize().width() == round(qt_theme.ICON["m"] * zoom)
            for sign in (win.brand_icon, win.status_btn.dot):
                assert abs(sign.mapTo(win, sign.rect().center()).x() - qt_window.nav_sign_x()) <= 1, zoom
    finally:
        win.apply_theme(True, 1.0)


def test_the_element_list_ends_long_texts_in_an_ellipsis(qapp, keep):
    """1.55.7 (audit V-1, 150 % in a small window): the overlay element list cut its texts in the middle of a word.
    A text that does not fit is drawn ending in "…" (the whole text stays the label's and the row's name), and the
    chips share the width by what their names need (FSC-0128)."""
    from fogscout import qt_overlay
    label = keep(qt_overlay._ElideLabel("automatisch · 100 % und noch viel mehr Text"))
    full = label.fontMetrics().horizontalAdvance(label.text())
    assert label.minimumSizeHint().width() < full / 4
    label.resize(full // 3, 30)
    assert not label.grab().isNull() and label.text().endswith("Text")
    rail = keep(qt_overlay.ElementRail(".ov.rail", lambda *a: None))
    rail.show_state({"visible": True, "data": {"order": ("map", "text", "hud", "today"), "rows": {}}})
    rail.set_compact(True)
    row = rail._rows["map"]
    assert row.accessibleName() == row.title.text() and row.eye.accessibleName().startswith(row.title.text() + ": ")
    assert row.sizePolicy().horizontalPolicy() == qt_overlay.QSizePolicy.Ignored
    need = [rail._rows[n].chip_width() for n in ("general", "map", "text", "hud")]
    need[0] = max(need[0], rail._rows["today"].chip_width())              # the fifth one stands below the first
    assert [rail.grid.columnStretch(c) for c in range(rail.COMPACT_COLS)] == need
    assert rail.cols_for(5000) == 5 and rail.cols_for(400) == max(2, 400 // round(rail.CHIP_W))
    rail.set_compact(False)
    assert row.sizePolicy().horizontalPolicy() == qt_overlay.QSizePolicy.Preferred


def test_navigation_icons_are_drawn_alike(qapp, keep):
    """Own line icons (not font characters, which came out in different sizes): every page one, same box, and the
    log's gets an amber dot while there is an unseen error."""
    from fogscout import qt_window
    for key, _label in qt_window.PAGES:
        img = qt_window.nav_icon(key, "#c9a227", 2.0).toImage()
        assert (img.width(), img.height()) == (2 * qt_window.NAV_ICON, 2 * qt_window.NAV_ICON)
        assert any(img.pixelColor(x, y).alpha() > 0 for x in range(0, img.width(), 2) for y in range(0, img.height(), 2))
    plain = qt_window.nav_icon("log", "#9ba1a9").toImage()
    alert = qt_window.nav_icon("log", "#9ba1a9", alert=True).toImage()
    assert plain != alert
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    assert all(not win.nav.item(i).icon().isNull() for i in range(win.nav.count()))
    assert [win.nav.item(i).text() for i in range(win.nav.count())][-1] == "Log"
    win.show_log_alert(True)
    assert win.nav.item(win.nav.count() - 1).text() == "Log"           # the dot is in the icon, not in the text


def _dash_data():
    """Rounds with official matches: Nurse on Coal Tower 3 kills ×2, Oni on The Game once (too few for a cell),
    one survivor round escaped."""
    from fogscout.official import Match, Player

    def km(r, n):
        return Match(t=r.t, map=r.map, role="killer", character=r.killer, bp=30000,
                     opp=[Player("survivor", "", "DEAD" if i < n else "ESCAPED") for i in range(4)])
    rs = [history.Round(t=100.0 + i, seconds=600, map_id=m, map=m, role=role, killer=k)
          for i, (m, role, k) in enumerate([("Coal Tower", "killer", "The Nurse"), ("Coal Tower", "killer", "The Nurse"),
                                            ("The Game", "killer", "The Oni"), ("The Game", "survivor", "")])]
    pairs = [(rs[0], km(rs[0], 3)), (rs[1], km(rs[1], 3)), (rs[2], km(rs[2], 4)),
             (rs[3], Match(t=rs[3].t, map="The Game", role="survivor", status="ESCAPED"))]
    return rs, pairs


def test_dashboard_model():
    from fogscout import dashboard
    rs, pairs = _dash_data()
    d = dashboard.build(rs, pairs)
    titles = [t.title for t in d.tiles]
    assert titles[:3] == ["Runden", "Ø Kills", "Entkommen"] and d.tiles[0].value == "4"
    assert d.tiles[1].value == "3.33" and abs(d.tiles[1].frac - 10 / 12) < 1e-9 and d.tiles[2].value == "100%"
    assert [m for m, _n, _r in d.maps] == ["Coal Tower", "The Game"] and d.maps_max == 2
    assert "Ø 3.0 Kills" in d.maps[0][2] and "100% entkommen" in d.maps[1][2]
    assert d.rows == ["Coal Tower"] and d.columns == ["The Nurse"]          # Oni: one round – no cell, no column
    assert d.cells == {("Coal Tower", "The Nurse"): (3.0, 2)}
    assert dashboard.build([], []).empty and dashboard.short_killer("The Nurse") == "Nurse"
    assert dashboard.play_time(7200) == "2,0 h" and ":" in dashboard.play_time(600)


def test_the_dashboard_has_no_tile_that_would_only_say_nothing():
    """1.24.2 (phase 2 audit): without match data the tiles Ø Kills, Entkommen, Ø Bloodpoints and Bloodpoints pro
    Stunde are left out (they said "–"), no waiting time no "Ø Wartezeit"; only killer rounds: no "Entkommen"."""
    from fogscout import dashboard
    rs, pairs = _dash_data()
    assert [t.title for t in dashboard.tiles(rs, [])] == ["Runden", "Ø Rundendauer"]
    assert all(t.value != "–" for t in dashboard.tiles(rs, []))
    killers = [(r, m) for r, m in pairs if r.role == "killer"]
    titles = [t.title for t in dashboard.tiles([r for r, _m in killers], killers)]
    assert "Ø Kills" in titles and "Entkommen" not in titles and "Ø Bloodpoints" in titles
    assert "Filter zurücksetzen" in dashboard.build([], []).empty


def test_the_settings_are_rows_and_say_how_each_connection_is(qapp, keep):
    """1.57.89 (draft B of the settings): a switch stands at the right end of its row, a choice too. FSC-0118: they end at
    one line, a column is at most COLUMN_MAX wide; "Verbindungen" has one row per connection – off, not set up, or its state."""
    from PySide6.QtCore import QPoint
    from fogscout import overview, qt_settings, qt_window
    page = keep(qt_window.FormPage(lambda a, arg=None: None, "Einstellungen", qt_window.SPECS["settings"], "settings"))
    page.resize(1400, 900)
    page.show()
    page.show_states({"st.tray": {"text": "Beim Minimieren in den Infobereich", "value": True, "visible": True},
                      "st.dark.label": {"text": "Darstellung", "visible": True},
                      "st.dark": {"value": "Dunkel", "values": ["Hell", "Dunkel"], "visible": True, "enabled": True}})
    qapp.processEvents()
    def span(w):
        left = w.mapTo(page, QPoint(0, 0)).x()
        return left, left + w.width()
    rows = page.areas.rows
    ends = set()
    for key in ("st.tray", "st.dark"):
        w = page.controls[key][1]
        row = qt_window._setting_row(w)
        assert row in rows.values() and w.isVisibleTo(row)
        assert span(w)[0] > span(row.name)[1] and span(w)[0] > span(row)[0] + row.width() // 2      # after its name, at the right
        ends.add(span(w)[1])
        assert row.width() <= qt_settings.COLUMN_MAX + 2 * qt_settings.EDGE
    assert len(ends) == 1                                                       # … all at one line
    assert {f"st.link.{k}" for k, _n in overview.LINKS} <= qt_window.page_keys("settings")

    def app(**settings):
        return SimpleNamespace(settings=settings,
                               spotify=SimpleNamespace(state="login_needed"), youtube=SimpleNamespace(state="linked"),
                               recorder=SimpleNamespace(recording=True, space=None))
    rows = {k: (words, level) for k, _n, words, level in overview.connections(app())}
    assert set(rows.values()) == {("aus", "off")} and list(rows) == ["obs", "spotify", "youtube", "claude"]
    rows = {k: (words, level) for k, _n, words, level in overview.connections(app(
        rec_on=True, spotify_on=True, youtube_on=True, youtube_client_id="y",
        claude_stats=True))}
    assert rows == {"obs": ("nimmt auf", "ok"), "spotify": ("nicht eingerichtet", "warn"),
                    "youtube": ("verbunden", "ok"), "claude": ("nicht eingerichtet", "warn")}    # no key


def test_the_tick_boxes_of_the_settings_are_switches(qapp, keep):
    """1.57.88 (draft B of the settings): on the settings page a tick box is the on / off switch of the overview
    and the overlay's list – the same state and clicks; other hand-made pages keep their tick boxes."""
    from PySide6.QtWidgets import QCheckBox
    from fogscout import qt_overlay, qt_pages, qt_rows, qt_window
    posted = []
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.append((a, arg)), "Einstellungen",
                                   qt_window.SPECS["settings"], "settings"))
    checks = {k: w for k, (kind, w, _x) in page.controls.items() if kind == "check"}
    assert len(checks) > 20 and all(isinstance(w, (qt_rows.TickButton, qt_overlay.SwitchButton)) for w in checks.values())
    chip = checks["st.more.rec_ov_map"]                       # 1.57.187: several choices in a row are ticks (FSC-0118)
    page.show_states({"st.more.rec_ov_map": {"text": "Karte", "value": True, "visible": True}})
    assert isinstance(chip, qt_rows.TickButton) and chip.isChecked() and chip.accessibleName() == "Karte"
    on = chip.sizeHint()
    chip.click()
    assert posted[-1] == ("act", ("st.more.rec_ov_map", False)) and chip.sizeHint() == on
    w = checks["st.tray"]
    page.show_states({"st.tray": {"text": "Beim Minimieren in den Infobereich", "value": True, "visible": True}})
    assert w.isChecked() and w.text() == "Beim Minimieren in den Infobereich"
    w.click()
    assert posted[-1] == ("act", ("st.tray", False))
    assert qt_pages.SWITCH_PAGES == ("settings", "overlay")   # FSC-0128: the overlay page's too
    plain, _x = qt_pages.make_control("check", "x", lambda *a: None)
    assert isinstance(keep(plain).box, QCheckBox)


def test_the_look_kartentisch_and_cards_without_an_outline():
    """1.57.86 ("Gold bleibt, Kartentisch dazu", "weniger Kästen"): the theme "table" changes surfaces and text too
    (with OLED black only text and accent); a card has an outline only where its fill hardly differs from the
    page; the settings' open area stands on the page, not in a second box."""
    import re
    try:
        qt_theme.set_theme("table")
        dark, light = qt_theme.colours(True), qt_theme.colours(False)
        assert dark["bg"] == "#141b1b" and dark["accent"] == "#d99a3c" and light["bg"] == "#ece6d6"
        assert qt_theme.contrast(dark["fg"], dark["card"]) >= 7 and qt_theme.contrast(light["fg"], light["card"]) >= 7
        qt_theme.set_theme("table", oled=True)
        oled = qt_theme.colours(True)
        assert oled["bg"] == qt_theme.OLED["bg"] and oled["card"] == qt_theme.OLED["card"] and oled["accent"] == "#d99a3c"

        def edge(css):
            return re.search(r'QFrame\[class="card"\] \{ background: [^;]+; border: 1px solid ([^;]+);', css).group(1)
        assert edge(qt_theme.stylesheet(True)) == oled["border"]              # OLED: the fill is nearly the page's
        qt_theme.set_theme("gold")
        assert edge(qt_theme.stylesheet(True)) == "transparent"
        assert edge(qt_theme.stylesheet(False)) == qt_theme.colours(False)["border"]     # light: white on near white
        assert 'QTabWidget#formtabs[list="true"]::pane { background: transparent' in qt_theme.stylesheet(True)
    finally:
        qt_theme.set_theme("gold")
    from fogscout import qt_window
    assert "st.table" in qt_window.page_keys("settings")


def test_the_look_is_one_choice_and_the_colour_only_squares():
    """1.57.85 (draft B): light / dark / OLED black is one choice, the colour is picked on the squares only – the
    first square is the standard look itself, any other the own accent; "Über" holds the version and the check."""
    from fogscout import app_settings, config, qt_theme, qt_window
    keys = qt_window.page_keys("settings")
    assert {"st.dark", "st.dark.label", "st.swatches", "st.about", "st.version", "st.more.selftest"} <= keys
    assert not {"st.oled", "st.theme", "st.theme.label"} & keys
    assert [k for k, _l in app_settings.APPEARANCES] == ["light", "dark", "oled"]

    class Var:
        def __init__(self, v):
            self.v = v

        def get(self):
            return self.v

        def set(self, v):
            self.v = v
    calls = []
    s = SimpleNamespace(settings=config.Settings.__new__(config.Settings), dark_var=Var(True), oled_var=Var(False),
                        appearance_var=Var("OLED-Schwarz"), theme_var=Var("Gold (Standard)"),
                        swatches=SimpleNamespace(current=None),
                        _appearances=[("light", "Hell"), ("dark", "Dunkel"), ("oled", "OLED-Schwarz")],
                        _themes=[("gold", "Gold (Standard)"), ("red", "Blutrot"), ("table", "Kartentisch"),
                                 ("custom", "Eigene Farbe")], table_var=Var(False),
                        _dark_changed=lambda: calls.append("dark"), _save_soon=lambda: None,
                        _apply_theme=lambda: calls.append("theme"))
    s.settings.data = {"dark_mode": True, "oled_black": False, "color_theme": "red"}
    for name in ("_appearance", "_appearance_changed", "_theme_changed", "_swatch_picked", "_swatch_mark"):
        setattr(s, name, getattr(app_settings.SettingsTab, name).__get__(s))
    assert s._appearance() == "dark"
    s._appearance_changed()
    assert s.dark_var.get() and s.oled_var.get() and s.settings.get("oled_black") and calls == ["dark"]
    s.appearance_var.set("Hell")
    s._appearance_changed()
    assert not s.dark_var.get() and not s.oled_var.get() and not s.settings.get("oled_black")
    s._swatch_mark()
    assert s.swatches.current is None                           # a named theme set before: no ring
    s._swatch_picked(qt_theme.SWATCHES[3])
    assert s.settings.get("color_theme") == "custom" and s.swatches.current == qt_theme.norm_hex(qt_theme.SWATCHES[3])
    s._swatch_picked(qt_theme.SWATCHES[0])                      # the first square: the standard look itself
    assert s.settings.get("color_theme") == "gold" and s.swatches.current == qt_theme.norm_hex(qt_theme.SWATCHES[0])
    s._table_changed = app_settings.SettingsTab._table_changed.__get__(s)      # 1.57.86: the look "Kartentisch"
    s.table_var.set(True)
    s._table_changed()
    assert s.settings.get("color_theme") == "table" and s.swatches.current is None
    s._swatch_picked(qt_theme.SWATCHES[2])                      # a square leaves it
    assert s.settings.get("color_theme") == "custom" and not s.table_var.get()


def test_the_settings_areas_are_a_list_beside_the_open_one(qapp, keep):
    """1.57.78 (draft B "Liste links"): the tabs of the settings as a list – a row per shown tab, a click opens it,
    dragging a row moves the tab (the hidden tab bar stays the truth, so order and search work as before)."""
    from PySide6.QtWidgets import QLabel
    from fogscout import qt_window
    from fogscout.qt_pages import FitTabs, TabList
    assert qt_window.SPECS["settings"][0][0] == "tabs" and qt_window.SPECS["settings"][0][2] == "areas"
    tabs = keep(FitTabs())
    for name in ("Allgemein", "Hotkeys", "Auf && ab"):
        tabs.addTab(QLabel(name), name)
    lst = keep(TabList(tabs))
    assert tabs.tabBar().isHidden()
    assert [lst.item(i).text() for i in range(lst.count())] == ["Allgemein", "Hotkeys", "Auf & ab"]
    assert lst.currentRow() == 0
    lst.setCurrentRow(2)
    assert tabs.currentIndex() == 2
    tabs.setCurrentIndex(1)
    assert lst.currentRow() == 1
    tabs.setTabVisible(0, False)
    lst.sync()
    assert lst.item(0).isHidden() and not lst.item(1).isHidden()
    tall = lst.height()
    tabs.setTabVisible(0, True)
    lst.sync()
    assert lst.height() > tall                                   # as tall as its rows
    moved = []
    tabs.tabBar().tabMoved.connect(lambda a, b: moved.append((a, b)))
    lst._moved(None, 0, 0, None, 3)                               # the first row dropped below the last
    assert moved and [lst.item(i).text() for i in range(lst.count())] == ["Hotkeys", "Auf & ab", "Allgemein"]
    assert tabs.tabText(2) == "Allgemein" and tabs.currentIndex() == 2 == lst.currentRow()


def test_the_first_statistics_page_shows_the_trend_and_when_you_play():
    """1.57.77 (draft A "Eine Seite"): how much was played over time and by weekday × time of day – from the rounds
    alone, without match data; every bucket between the first and the last round is there."""
    import datetime
    from fogscout import dashboard
    day = datetime.datetime(2026, 11, 2, 20, 15).timestamp()             # a Monday evening
    rs = [history.Round(t=day + d * 86400 + i * 900, seconds=600, map_id="m", map="Coal Tower", role="killer")
          for d, n in ((0, 3), (2, 1)) for i in range(n)]
    trend = dashboard.play_trend(rs, "day")
    assert [(n, label) for n, label, _tip in trend] == [(3, "02.11."), (0, "03.11."), (1, "04.11.")]
    assert trend[0][2] == "Mo 02.11.: 3 Runden"
    assert [n for n, _l, _t in dashboard.play_trend(rs, "week")] == [4] and dashboard.play_trend([], "day") == []
    g = dashboard.play_grid(rs)
    assert g.rows == ["Montag", "Mittwoch"] and g.columns == ["18–21"] and g.count and g.top == 3.0
    assert g.cells == {("Montag", "18–21"): (3.0, 3), ("Mittwoch", "18–21"): (1.0, 1)} and g.n == 4
    d = dashboard.build(rs, [])
    assert len(d.trend) == 3 and d.trend_title == "Verlauf – Runden pro Tag"      # under four weeks: days
    assert d.times.rows == g.rows
    late = rs + [history.Round(t=day + 40 * 86400, seconds=600, map_id="m", map="Coal Tower", role="killer")]
    assert dashboard.build(late, []).trend_title == "Verlauf – Runden pro Woche"
    assert dashboard.build(late, [], unit="hour").trend_title == "Verlauf – Runden pro Stunde"


def test_a_round_without_a_local_time_does_not_break_the_first_page(monkeypatch):
    """Windows CI: datetime.timestamp() of the first day of 1970 raises OSError (a round with t = 100) – such a
    round is left out of the trend and the times of play, the page is drawn."""
    from fogscout import dashboard, official
    real = official.bucket_start

    def start(t, unit):
        if t < 86400:
            raise OSError(22, "Invalid argument")
        return real(t, unit)
    monkeypatch.setattr(official, "bucket_start", start)
    old = history.Round(t=100.0, seconds=600, map_id="m", map="Coal Tower", role="killer")
    new = history.Round(t=1_800_000_000.0, seconds=600, map_id="m", map="Coal Tower", role="killer")
    assert dashboard.play_trend([old], "day") == []
    assert [n for n, _l, _t in dashboard.play_trend([old, new], "day")] == [1]
    assert dashboard.build([old], []).trend == [] and dashboard.build([old, new], []).tiles


def test_every_block_of_the_dashboard_has_details(qapp, keep):
    """1.57.77: "Details" of a block posts ("open", part) – App._dash_clicked opens that part of the statistics;
    the trend hides with a single column, the times of play without rounds."""
    import datetime
    from fogscout import dashboard, qt_window
    posted = queue.Queue()
    v = keep(qt_window.DashboardView("stats.dash", lambda a, arg=None: posted.put((a, arg))))
    assert sorted(v.details) == ["Form", "Killer", "Maps", "Verlauf"]
    day = datetime.datetime(2026, 11, 2, 20, 15).timestamp()
    rs = [history.Round(t=day + d * 86400, seconds=600, map_id="m", map="Coal Tower", role="killer") for d in (0, 2)]
    v.resize(900, 900)
    v.show()
    v.show_state({"data": dashboard.build(rs, []), "dark": True})
    qapp.processEvents()
    assert v.trend_card.isVisible() and v.times_card.isVisible() and v.trend_title.text() == "Verlauf – Runden pro Tag"
    v.trend.repaint()
    v.times.repaint()
    assert [t for _r, t in v.trend._hits] == ["Mo 02.11.: 1 Runden", "Di 03.11.: 0 Runden", "Mi 04.11.: 1 Runden"]
    assert sorted(t for _r, t, _m, _k in v.times._hits) == ["Mittwoch · 18–21: 1 Runden", "Montag · 18–21: 1 Runden"]
    for part in ("Verlauf", "Maps", "Form", "Killer"):
        v.details[part].click()
        assert posted.get_nowait() == ("act", ("stats.dash", ("open", part)))
    v.show_state({"data": dashboard.build(rs[:1], []), "dark": False})
    assert v.trend_card.isHidden() and v.times_card.isVisible()
    assert not keep(qt_window.DashboardView()).details                    # nowhere to post: no button


def test_details_of_a_block_open_that_part_of_the_statistics():
    """1.57.77: the parts "Details" names exist under these titles (App._dash_clicked → _stats_select)."""
    import os
    import re
    src = open(os.path.join(os.path.dirname(os.path.dirname(__file__)), "fogscout", "app_stats.py"),
               encoding="utf-8").read()
    titles = set(re.findall(r'_stats_page\(_\("([^"]+)"\)', src))
    assert {"Verlauf", "Maps", "Form", "Killer"} <= titles
    assert 'value[0] == "open"' in src


def test_dashboard_view_draws_tiles_bars_and_heatmap(qapp, keep):
    from fogscout import dashboard, qt_window
    rs, pairs = _dash_data()
    v = keep(qt_window.DashboardView())
    v.resize(900, 700)
    v.show_state({"data": dashboard.build(rs, pairs), "dark": True})
    v.show()
    img = v.grab().toImage()
    assert not img.isNull() and not v.tiles_box.isHidden() and not v.heat.isHidden()
    assert v.tiles[0][1].value.text() == "4" and v.tiles[5][0].isVisible()
    assert len(v.heat._hits) == 1 and "Nurse" in v.heat._hits[0][1] and "2 Runden" in v.heat._hits[0][1]
    v.show_state({"data": dashboard.build([], []), "dark": True})
    assert v.tiles_box.isHidden() and not v.empty.isHidden()
    assert qt_window.heat_colour(4, dark=True) != qt_window.heat_colour(0, dark=True)
    assert qt_window.ink_on(qt_window.heat_colour(4, dark=False)).name() == "#f0efec"   # light ink on dark blue


def test_a_wrapping_row_works_its_height_out_once_and_again_when_something_in_it_changes(qapp, keep):
    """1.54.1 (measured: the calculator's page asked its rows 14 571 times for their height while it was first
    shown – 588 times now): the height for a width is kept until Qt says that the row changed. A kept height
    must never outlive a change: another text, a hidden control, one more control."""
    from PySide6.QtCore import QRect
    from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget
    from fogscout.qt_layouts import FlowRow, TileGrid
    host = keep(QWidget())
    box = QVBoxLayout(host)
    row = FlowRow()                                      # nested, like the rows of every page
    box.addLayout(row)
    buttons = [QPushButton(f"Knopf {i}") for i in range(4)]
    for b in buttons:
        row.addWidget(b)
    asked = []
    place = row._place
    row._place = lambda rect, apply: asked.append(apply) or place(rect, apply)
    fresh = lambda w: place(QRect(0, 0, w, 0), False)
    width = row.sizeHint().width() + 20
    host.resize(width + 40, 300)
    host.show()
    qapp.processEvents()
    del asked[:]
    one_line = row.heightForWidth(width)
    assert [row.heightForWidth(width) for _i in range(50)] == [one_line] * 50
    assert asked.count(False) <= 1                                            # worked out once, not 51 times
    buttons[0].setText("Ein sehr langer Text, mit dem die Zeile nicht mehr in eine Zeile passt")
    qapp.processEvents()
    assert row.heightForWidth(width) == fresh(width) > one_line               # another text: wraps now
    for b in buttons[1:]:
        b.hide()
    qapp.processEvents()
    assert row.heightForWidth(width) == fresh(width) < 2 * one_line           # hidden: one line again
    for b in buttons[1:]:
        b.show()
    row.addWidget(QPushButton("Noch ein Knopf"))
    assert row.heightForWidth(width) == fresh(width)                          # one more control: at once
    qapp.processEvents()
    assert row.heightForWidth(width) == fresh(width) and row.heightForWidth(4000) == one_line
    for w in range(200, 260):                                                 # a window being dragged
        assert row.heightForWidth(w) == fresh(w)
    assert len(row._heights) <= 9
    grid = TileGrid(min_width=100, columns=4)
    box.addLayout(grid)
    tiles = [QPushButton(f"Kachel {i}") for i in range(4)]
    for t in tiles:
        grid.addWidget(t)
    qapp.processEvents()
    two_rows = grid.heightForWidth(230)
    assert two_rows == grid._place(QRect(0, 0, 230, 0), False) > grid.heightForWidth(900)
    tiles[2].hide(), tiles[3].hide()
    qapp.processEvents()
    assert grid.heightForWidth(230) == grid._place(QRect(0, 0, 230, 0), False) < two_rows


def test_a_row_hands_its_spare_width_to_the_controls_that_may_grow(qapp, keep):
    """1.55 (review: the calculator's choices cut most names, with 800 px free beside them): what is left of a
    row's width goes to the controls with a limit to grow to – equally, none past its limit, nothing when the
    row wraps – and a row without such a control is laid out as before."""
    from PySide6.QtCore import QRect
    from PySide6.QtWidgets import QComboBox, QPushButton, QWidget
    from fogscout.qt_layouts import FlowRow
    host = keep(QWidget())
    row = FlowRow(host)
    boxes = [QComboBox() for _i in range(2)]
    for b, top in zip(boxes, (260, 220)):
        b.setFixedWidth(170)
        b.setMaximumWidth(top)
        b._grow_to = top
        row.addWidget(b)
    button = QPushButton("Knopf")
    row.addWidget(button)
    natural = row.sizeHint().width()
    host.resize(natural, 100)
    row.setGeometry(QRect(0, 0, natural, 100))
    assert [b.width() for b in boxes] == [170, 170] and button.width() == button.sizeHint().width()
    row.setGeometry(QRect(0, 0, natural + 60, 100))                            # 60 px spare: 30 each
    assert [b.width() for b in boxes] == [200, 200] and button.width() == button.sizeHint().width()
    row.setGeometry(QRect(0, 0, natural + 120, 100))                           # the second stops at its limit
    assert [b.width() for b in boxes] == [240, 220]
    row.setGeometry(QRect(0, 0, natural + 2000, 100))
    assert [b.width() for b in boxes] == [260, 220] and boxes[1].x() == boxes[0].x() + 260 + 8
    assert row.heightForWidth(natural + 2000) == row.heightForWidth(natural)   # one line either way
    row.setGeometry(QRect(0, 0, 300, 200))                                     # too narrow: wraps, nobody grows
    assert [b.width() for b in boxes] == [170, 170] and boxes[1].y() > boxes[0].y()
    plain = FlowRow(keep(QWidget()))
    others = [QPushButton(f"Knopf {i}") for i in range(3)]
    for b in others:
        plain.addWidget(b)
    plain.setGeometry(QRect(0, 0, plain.sizeHint().width() + 500, 100))
    assert [b.width() for b in others] == [b.sizeHint().width() for b in others]   # no limit set: as before


def test_narrow_window_wraps_instead_of_cutting_off(qapp, keep):
    """1.59.1 (user's screenshots): rows of controls wrap, tiles take fewer columns, tick box texts wrap, the
    navigation shows only icons – nothing wider than the window."""
    from PySide6.QtWidgets import QPushButton, QWidget
    from fogscout import qt_window
    from fogscout.qt_layouts import FlowRow, TileGrid, WrapCheck
    host = keep(QWidget())
    row = FlowRow(host)
    row.right = 1
    buttons = [QPushButton(f"Knopf Nummer {i}") for i in range(5)]
    for b in buttons:
        row.addWidget(b)
    wide, narrow = row.sizeHint().width() + 50, 260
    assert row.heightForWidth(wide) < row.heightForWidth(narrow)              # wraps into more lines
    host.resize(wide, 200)
    row.setGeometry(host.rect())
    assert buttons[-1].geometry().right() == wide - 1                         # one line: the last one right
    assert row.minimumSize().width() <= max(b.sizeHint().width() for b in buttons)
    grid = TileGrid(keep(QWidget()), min_width=150, columns=6)
    for _i in range(4):
        grid.addWidget(QWidget())
    assert grid.cols_for(1200) == 4 and grid.cols_for(500) == 2 and grid.cols_for(100) == 1   # 2 × 2, not 3 + 1
    check = keep(WrapCheck())
    check.setText("Etagen (Midwich) untereinander zeigen (aus: nur die untere) " * 3)
    assert check.minimumSizeHint().width() < 300                              # the text wraps
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1200, 800)
    win.show()
    qapp.processEvents()
    assert win.nav.maximumWidth() == qt_window.nav_w() and win.nav.item(0).text()
    win.resize(780, 800)
    qapp.processEvents()
    assert win.nav.maximumWidth() == qt_window.nav_compact_w() and not win.nav.item(0).text() and win.nav.item(0).toolTip()
    # 1.38.11: the navigation grows with the text zoom (fixed 190 px cut „Einstellungen“ at 1.5)
    try:
        win.resize(1200, 800)
        qapp.processEvents()
        win.apply_theme(True, 1.5)
        assert win.nav.maximumWidth() == round(qt_window.NAV_W * 1.5) == qt_window.nav_w()
        assert win.status_btn.maximumWidth() == round(qt_window.NAV_W * 1.5)
        assert win.minimumWidth() == min(840, max(560, win.screen().availableGeometry().width()))   # 1.57.200
    finally:
        win.apply_theme(True, 1.0)
    assert win.nav.maximumWidth() == qt_window.NAV_W


def test_the_smallest_window_grows_with_the_text_up_to_the_screen(qapp, monkeypatch):
    """FSC-0007: since 1.57.200 the smallest window is wider with larger text, but it stayed 480 px high – at 150 %
    the maps page with a map chosen and the setup assistant were squeezed in it. Both sides follow the text now, at
    most to the screen (the height less the window's frame: with its title bar it stays on the screen) and never
    below 560×480; at 100 % and with smaller text nothing changes. The window's own rule, asked with a screen of the
    test's: numbers only, whatever the font."""
    from fogscout import qt_theme, qt_window

    class Asked:
        def __init__(self, screen):
            self.size, self.least = screen, None

        def screen(self):
            return self

        def availableGeometry(self):                # noqa: N802 – Qt's name
            return self

        def width(self):
            return self.size[0]

        def height(self):
            return self.size[1]

        def setMinimumSize(self, w, h):             # noqa: N802 – Qt's name
            self.least = (w, h)

    def least(zoom, screen=(3440, 1400)):
        monkeypatch.setattr(qt_theme, "_zoom", zoom)
        asked = Asked(screen)
        qt_window.MainWindow._min_size(asked)
        return asked.least
    assert least(1.0) == least(0.9) == (560, 480)
    assert [least(z) for z in (1.1, 1.25, 1.5)] == [(616, 528), (700, 600), (840, 720)]
    assert all(least(z) == (round(560 * max(1.0, z)), round(480 * max(1.0, z))) for z in qt_theme.ZOOMS)
    frame = qt_window.FRAME_H
    assert least(1.5, (1920, 720 + frame)) == (840, 720)                                       # at most the screen:
    assert least(1.5, (1366, 728)) == (840, 728 - frame) and least(1.5, (800, 600)) == (800, 600 - frame)
    assert least(1.25, (1280, 672)) == (700, 600) and least(1.5, (1280, 672)) == (840, 672 - frame)
    assert least(1.5, (1920, 500)) == (840, 480) and least(1.5, (400, 300)) == (560, 480)      # … never below 100 %


def test_a_saved_window_smaller_than_the_smallest_one_opens_at_the_smallest_size(qapp, keep):
    """FSC-0007: the settings hold the window as it was left – 560×480, saved at 100 %, is smaller than the smallest
    window at 150 %. It opens without an error at the smallest size, in the order of the program's start: the
    theme with its zoom first, then the saved geometry."""
    from fogscout import qt_window
    small = keep(qt_window.MainWindow(lambda a, arg=None: None))
    small.resize(560, 480)
    saved = small.geometry_b64()
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    try:
        win.apply_theme(True, 1.5)
        screen = win.screen().availableGeometry()
        least = (win.minimumWidth(), win.minimumHeight())
        assert least == (min(840, max(560, screen.width())), min(720, max(480, screen.height() - qt_window.FRAME_H)))
        assert win.restore_b64(saved)
        win.show()
        qapp.processEvents()
        assert (win.width(), win.height()) == least
    finally:
        win.apply_theme(True, 1.0)
    assert (win.minimumWidth(), win.minimumHeight()) == (560, 480)


def test_the_settings_list_goes_above_the_tab_when_both_do_not_fit(qapp, keep):
    """1.57.200: in a small window (or with large text) the list of tabs beside the open tab was wider than the page;
    then it stands above it, wrapping, every name readable – and beside it again once there is room. A tab lower
    than the list starts at the top, not in its middle."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1200, 800)
    win.show()
    win.show_page("settings")
    page = win.forms["settings"]
    areas = page.areas
    names, tabs = areas.list, areas.tabs
    there = [i for i in range(names.count()) if not names.item(i).isHidden()]             # "Karte im Spiel": "Minimal" only
    from PySide6.QtCore import QPoint

    def rows():
        for _ in range(6):
            qapp.processEvents()
        return {names.visualItemRect(names.item(i)).top() for i in there}
    def place(w):
        return w.mapTo(areas, QPoint(0, 0))
    assert len(rows()) == len(there) and place(areas.scroll).x() >= names.width()
    tabs.setCurrentIndex(tabs.count() - 1)                                 # "Über": lower than the list
    rows()
    assert place(areas.head).y() == 0
    win.resize(560, 800)
    tops = rows()
    assert place(areas.scroll).x() == 0 and len(tops) < len(there)
    rects = [names.visualItemRect(names.item(i)) for i in there]
    assert all(names.viewport().rect().contains(r) for r in rects)         # nothing of the list is cut off
    assert place(areas.head).y() >= names.height()
    win.resize(1200, 800)
    assert len(rows()) == len(there) and place(areas.scroll).x() >= names.width()


def test_a_checked_button_keeps_the_weight_of_its_text():
    """1.57.200: Qt keeps the width of the plain text – bolder when checked, "Üblicher Platz" lost its first and
    last letter."""
    import re
    from fogscout import qt_theme
    qss = qt_theme.stylesheet(True) if hasattr(qt_theme, "stylesheet") else qt_theme.qss(True)
    rules = re.findall(r'QPushButton\[class="(?:seg|toggle)"\]:checked[^{]*\{([^}]*)\}', qss)
    assert rules and not any("font" in r for r in rules)


ZOOM_NODE = {"kind": "box", "key": ".c", "side": "top", "row": False, "children": [
    {"kind": "box", "key": ".c.cols", "side": "top", "row": False, "beside": 900, "children": [
        {"kind": "box", "key": ".c.cols.a", "side": "top", "row": True, "children": [
            {"kind": "label", "key": ".c.cols.a.name", "side": "left", "px": 120},
            {"kind": "combo", "key": ".c.cols.a.perk", "side": "left", "px": 174, "px_max": 260}]},
        {"kind": "box", "key": ".c.cols.b", "side": "top", "row": False, "children": [
            {"kind": "label", "key": ".c.cols.b.out", "side": "top"}]}]}]}


def _zoom_sizes(page):
    from PySide6.QtWidgets import QComboBox
    from fogscout.qt_pages import SideBySide
    combo = page.controls[".c.cols.a.perk"][1]
    assert isinstance(combo, QComboBox)
    sb = page.findChild(SideBySide, "beside")
    return (page.controls[".c.cols.a.name"][1].width(), combo.minimumWidth(), combo.maximumWidth(),
            combo.__dict__.get("_grow_to"), combo.view().minimumWidth(), sb.BESIDE_FROM, sb.side_max)


def test_a_zoom_change_while_running_sizes_the_pages_like_a_fresh_start(qapp, keep):
    """1.55.7 (audit U-2): widths the model gives in px (the calculator's names and choices, its two columns) were
    set once at build with the zoom of that moment – after a switch to 150 % they stayed at 100 % and cut the texts.
    A runtime switch gives the same widths as a window started at 150 %; and an open dialog takes the new style
    sheet (U-3: it kept the old theme until it was closed)."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None, layouts={"calc": ZOOM_NODE}))
    try:
        win.apply_theme(True, 1.0)
        page = win.forms["calc"]
        small = _zoom_sizes(page)
        dlg_node = {"kind": "box", "key": ".d", "side": "top", "row": False, "children": [
            {"kind": "label", "key": ".d.text", "side": "top"}]}
        win.open_dialog("dlg", "Dialog", dlg_node)
        dark_qss = win.dialogs["dlg"].styleSheet()
        win.apply_theme(False, 1.5)
        switched = _zoom_sizes(page)
        assert win.dialogs["dlg"].styleSheet() == win._qss != dark_qss
        fresh_win = keep(qt_window.MainWindow(lambda a, arg=None: None, layouts={"calc": ZOOM_NODE}))
        fresh_win.apply_theme(False, 1.5)
        fresh = _zoom_sizes(fresh_win.forms["calc"])
        assert switched == fresh != small
        assert fresh[:2] == (round(120 * 1.5), round(174 * 1.5)) and fresh[5] == round(900 * 1.5)
        win.close_dialog("dlg")
    finally:
        win.apply_theme(True, 1.0)
    assert _zoom_sizes(page) == small


def test_setup_assistant_goes_through_its_steps(qapp, keep):
    """1.60: first start = three steps (language, overlay, keys) with the widgets of the pages; done or skipped
    posts setup_done; the navigation leads away from it."""
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.show_setup(True)
    assert win.current_key() == "setup" and win.stack.currentWidget() is win.setup
    s = win.setup
    assert s.steps.currentIndex() == 0 and not s.back.isEnabled() and s.next.text() == "Weiter"
    assert qt_window.page_keys("setup") >= {"det.lang.en", "ov.anchor", "ov.test", "st.hk.toggle_overlay"}
    win.show_states("setup", {"det.lang.en": {"text": "EN", "value": True, "enabled": True, "visible": True}})
    assert s.pages[0].controls["det.lang.en"][1].isChecked()
    s.next.click()
    s.next.click()
    assert s.steps.currentIndex() == 2 and s.next.text() == "Weiter"
    s.next.click()
    s.next.click()                                            # 1.30: "Start und Meldungen"
    assert qt_window.page_keys("setup") >= {"st.autostart", "st.tray", "st.lobby_notify"}
    # FSC-0094: match data, recordings, connections and server are lines of one last page that lead there
    assert [title for title, _items in qt_window.SETUP] == ["Sprache", "Umfang", "Overlay", "Hotkeys", "Start und Meldungen", "Weiteres einrichten"]
    s.next.click()
    assert s.steps.currentIndex() == 5 and s.next.text() == "Fertig"
    assert list(s.pages[5].ways) == ["match", "rec", "obs", "links", "server"]
    for b in s.pages[5].ways.values():
        assert b.toolTip() and b.accessibleName() != b.text()
        b.click()
    assert [posted.get_nowait() for _i in range(5)] == [("setup_go", k) for k in s.pages[5].ways]
    s.next.click()
    s.skip.click()
    assert [posted.get_nowait()[0] for _i in range(2)] == ["setup_done", "setup_done"]
    win.show_page("stats")
    assert win.current_key() == "stats" and win.stack.currentWidget() is not win.setup


def _front(win):
    """``win`` has the keyboard for Qt, whatever window of another program is in the foreground (FSC-0023: with the
    suite's own windows beside it that changes at any moment, and no widget of ``win`` has the focus then). Right
    before each look at the focus; which widget gets it is still the window's own doing."""
    from PySide6.QtWidgets import QApplication
    QApplication.setActiveWindow(win)


def test_search_finds_a_setting_and_lights_its_card(qapp, keep):
    """1.26: the navigation's field opens the palette (the App fills the pages on palette_open); a setting picked
    there opens its page and tab and lights it up (go_to_found, as before)."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.resize(1100, 800)
    win.show()
    qapp.processEvents()
    assert posted.empty()                                     # opening the window does not focus the search
    QTest.mouseClick(win.search, Qt.LeftButton)               # 1.28: the click opens it (focus alone no more)
    qapp.processEvents()
    assert ("palette_open", None) in [posted.get_nowait() for _i in range(posted.qsize())]   # App fills the pages
    _front(win)
    assert win.palette.isVisible() and win.palette.field.hasFocus()
    win.show_states("overlay", {"ov.caption": {"text": "Map-Namen über der Karte anzeigen", "value": False,
                                               "enabled": True, "visible": True},
                                "ov.look": {"text": "Darstellung", "visible": True}})
    win.update_search_index()
    hits = [e for e in win._found if e.startswith("Map-Namen über")]
    assert hits == ["Map-Namen über der Karte anzeigen  ·  Overlay"]
    win.palette_entries(win.setting_entries())
    win.palette.field.setText("map namen")
    QTest.keyClick(win.palette.field, Qt.Key_Return)
    assert ("palette_pick", ("s:" + hits[0], False)) in [posted.get_nowait() for _i in range(posted.qsize())]
    assert not win.palette.isVisible()
    win.go_to_found(hits[0])                                  # what the App does with that pick
    assert win.current_key() == "overlay"
    qapp.processEvents()
    tabs = win.forms["overlay"].controls["ov.look"][1]      # 1.66.4: on another tab – that tab is opened
    assert tabs.currentWidget() is win.forms["overlay"].controls["ov.look"][2] and tabs.property("found") is True


def _completions(win, text):
    from fogscout import palette
    return [e.arg for e in palette.rank(text, win.setting_entries(), limit=999)]


def test_the_search_knows_other_words_both_languages_and_tells_twins_apart(qapp, keep):
    """1.8.38 (QA audit: "autostart", "Größe", "shortcut", "color" found nothing; "Position" three times on the
    overlay page, only the first reachable; "Overlay" matched everything). 1.26: through the palette's ranking."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1100, 800)
    win.show()
    qapp.processEvents()
    win.show_states("overlay", {
        "ov.caption": {"text": "Map-Namen über der Karte anzeigen", "value": False, "enabled": True, "visible": True},
        "ov.map_size_reset": {"text": "Eigene Grösse zurücksetzen", "visible": True, "enabled": True},
        "ov.sysinfo.label": {"text": "Position", "visible": True},
        "ov.today_pos.label": {"text": "Position", "visible": True},
        "ov.media_pos.label": {"text": "Position", "visible": True}})
    win.show_states("settings", {"st.autostart": {"text": "Mit Windows starten (im Infobereich, ohne Windows-Abfrage)",
                                                  "value": True, "enabled": True, "visible": True}})
    win.update_search_index()
    assert any(e.startswith("Mit Windows starten") for e in _completions(win, "autostart"))
    assert any(e.startswith("Eigene Grösse") for e in _completions(win, "Größe"))      # ß ↔ ss
    assert any(e.startswith("Eigene Grösse") for e in _completions(win, "groesse"))    # … and oe
    assert any(e.startswith("Map-Namen über") for e in _completions(win, "map name above"))   # the English name
    positions = sorted(e for e in win._found if e.startswith("Position"))
    assert len(positions) == 3 and len(set(positions)) == 3 and all("(" in e for e in positions)
    every = len(win._found)
    assert len(_completions(win, "Overlay")) < every / 2                   # the page name is not searched
    assert any(e.startswith("Musik") for e in _completions(win, "Musik"))  # a tab of the overlay page
    assert _completions(win, "qqqxyz") == []


def test_open_tab_shows_an_elements_settings(qapp, keep):
    """1.2.12 (analysis point 10): a click on an element in the preview opens its tab of the overlay page."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    tabs = win.forms["overlay"].controls["ov.music_f"][1]
    assert tabs.currentIndex() == 0
    win.open_tab("overlay", "ov.music_f")
    assert tabs.currentWidget() is win.forms["overlay"].controls["ov.music_f"][2]
    win.open_tab("overlay", "ov.sys")
    assert tabs.currentWidget() is win.forms["overlay"].controls["ov.sys"][2]
    win.open_tab("overlay", "ov.caption")                     # not a tab: nothing happens
    win.open_tab("stats", "ov.sys")
    assert tabs.currentWidget() is win.forms["overlay"].controls["ov.sys"][2]


def test_tiles_view_shows_the_system_averages(qapp, keep):
    from fogscout import qt_window
    from fogscout.app_stats import sys_tiles
    view = keep(qt_window.TilesView())
    tiles = sys_tiles({"n": 17, "gpu_temp": 76.2, "gpu_load": 75, "throttle_rounds": 2, "throttle_s": 95})
    assert [t.value for t in tiles] == ["76 °C", "75 %", "2 von 17"]
    view.show_state({"data": tiles, "visible": True})
    shown = [box.value.text() for card, box in view._tiles if not card.isHidden()]
    assert shown == ["76 °C", "75 %", "2 von 17"]
    view.show_state({"data": [], "visible": True})
    assert view.isHidden()


def test_preview_draws_the_screen_and_posts_a_click(qapp, keep):
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    view = keep(qt_window.PreviewView("ov.preview", lambda a, arg=None: posted.put((a, arg))))
    view.resize(1000, 419)
    pic, hud = Image.new("RGBA", (300, 400), "blue"), Image.new("RGBA", (200, 100), "white")
    data = {"screen": (3440, 1440), "bar": 440, "rect": (26, 17, 388, 603, 603),
            "layers": [("map", 26, 17, 300, 400), ("hud", 3200, 17, 200, 100)], "pics": {"map": pic, "hud": hud},
            "opacity": 0.85, "editing": True}
    view.show_state({"data": data, "visible": True})
    assert view.heightForWidth(1000) == view.MAX_H + view._note_h()   # capped; 1.8.8: + the note strip (moving)
    shot = view.grab().toImage()                              # paints every layer (1.64: real pictures)
    ox, oy, s = view._frame()
    r = shot.devicePixelRatio()
    assert shot.pixelColor(round((ox + 3300 * s) * r), round((oy + 60 * s) * r)).lightness() > 150     # the white "hud" layer
    assert set(view._pix) == {"map", "hud"}
    ox, oy, s = view._frame()
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, QPoint(round(ox + 3000 * s), round(oy + 900 * s)))
    assert posted.empty()                     # 1.44.2: an empty spot no longer moves the map there
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, QPoint(round(ox + 3300 * s), round(oy + 60 * s)))
    assert posted.get_nowait() == ("act", ("ov.preview", ("select", "hud")))


def test_preview_drags_the_element_under_the_mouse(qapp, keep):
    """1.64.1 (user: "nur die Map moven, nicht das andere"): the element under the mouse is grabbed and its corner
    follows the mouse. 1.44.2: an empty spot moves nothing (it put the map there), a second click on the picked
    element does not pick it again (that switched the settings tab each time)."""
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    view = keep(qt_window.PreviewView("ov.preview", lambda a, arg=None: posted.put((a, arg))))
    view.resize(1000, 419)
    pics = {n: Image.new("RGBA", (200, 100), "white") for n in ("map", "hud", "music")}
    data = {"screen": (3440, 1440), "bar": 440, "rect": (20, 20, 300, 400, 400), "opacity": 1.0, "pics": pics,
            "layers": [("map", 20, 20, 300, 400), ("hud", 3100, 20, 300, 200), ("music", 3100, 300, 300, 100)]}
    view.show_state({"data": data, "visible": True})
    view.show()
    ox, oy, s = view._frame()
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, QPoint(round(ox + 3150 * s), round(oy + 320 * s)))
    assert posted.get_nowait() == ("act", ("ov.preview", ("select", "music")))    # picks it (1.64.9) …
    assert posted.empty()                                     # … moves nothing before "Mit der Maus verschieben"
    view.show_state({"data": dict(data, editing=True), "visible": True})
    view.grab()                                               # frame + note "Verschieben aktiv"
    ox, oy, s = view._frame()

    def at(x, y):
        return QPoint(round(ox + x * s), round(oy + y * s))
    assert view.layer_at(3150, 320)[0] == "music" and view.layer_at(1700, 700) is None
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(3150, 320))      # grab the music card …
    assert posted.get_nowait()[1][1] == ("select", "music")
    assert posted.empty()                                                    # … no jump on the press
    QTest.mouseMove(view, at(3150, 1020))
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(3150, 1020))
    action, (key, (what, name, x, y)) = posted.get_nowait()
    assert (what, name) == ("place", "music") and abs(x - 3100) < 8 and abs(y - 1000) < 8
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, at(1700, 700))     # empty spot: nothing moves
    assert posted.empty()
    view.show_state({"data": dict(data, editing=True, selected="music"), "visible": True})
    QTest.mouseClick(view, Qt.LeftButton, Qt.NoModifier, at(3150, 320))     # the picked one again: no new pick
    assert posted.empty()


def test_preview_sizes_the_picked_element_by_its_corner_and_the_wheel(qapp, keep):
    """1.64.9 (user: pick something and size it right there instead of three sliders)."""
    from PIL import Image
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    view = keep(qt_window.PreviewView("ov.preview", lambda a, arg=None: posted.put((a, arg))))
    view.resize(1000, 419)
    pics = {n: Image.new("RGBA", (200, 100), "white") for n in ("map", "music")}
    data = {"screen": (3440, 1440), "bar": 440, "rect": (20, 20, 300, 400, 400), "opacity": 1.0, "pics": pics,
            "layers": [("map", 20, 20, 300, 400), ("music", 3100, 300, 300, 100)], "editing": True,
            "selected": "music"}
    view.show_state({"data": data, "visible": True})
    view.show()
    view.grab()                                               # draws the corner
    ox, oy, s = view._frame()

    def at(x, y):
        return QPoint(round(ox + x * s), round(oy + y * s))
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(3400, 400))     # the music card's corner
    QTest.mouseMove(view, at(3400, 500))                                       # twice as tall
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(3400, 500))
    action, (key, (what, name, h)) = posted.get_nowait()
    assert (what, name) == ("resize", "music") and abs(h - 200) < 10
    assert posted.empty()                                     # the corner neither picks nor moves anything else

    def wheel(pt, dy, mods=Qt.ControlModifier):
        e = QWheelEvent(QPointF(pt), QPointF(view.mapToGlobal(pt)), QPoint(0, 0), QPoint(0, dy), Qt.NoButton,
                        mods, Qt.NoScrollPhase, False)
        qapp.sendEvent(view, e)
        return e.isAccepted()
    # 1.3.2 (user: the plain wheel kept changing sizes while scrolling the page): only Ctrl + wheel sizes
    assert not wheel(at(100, 100), 120, Qt.NoModifier) and posted.empty()
    assert wheel(at(100, 100), 120)                           # Ctrl + wheel over the map: bigger
    assert posted.get_nowait()[1][1][:2] == ("resize", "map")
    assert not wheel(at(1700, 700), 120) and posted.empty()   # empty spot: the page scrolls
    view.show_state({"data": dict(data, editing=False), "visible": True})
    assert not wheel(at(100, 100), 120) and posted.empty()    # not moving: the wheel never sizes anything


def _contrast(a, b):
    def lum(h):
        h = h.lstrip("#")
        rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        f = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


@pytest.mark.parametrize("key", list(qt_theme.THEMES))
def test_colour_themes_stay_readable(key):
    """1.62: every theme in dark and light – accent text on cards and text on accent buttons >= 4.5:1, text on
    the background >= 7:1; unknown themes fall back to gold."""
    for oled in (False, True):
        _check_theme(key, oled)
    qt_theme.set_theme("nope")
    assert qt_theme.colours(True)["accent"] == theme.DARK["accent"]
    qt_theme.set_theme("blue", oled=True)
    assert qt_theme.colours(True)["bg"] == qt_theme.OLED["bg"] != qt_theme.colours(False)["bg"]
    qt_theme.set_theme("gold")


@pytest.mark.parametrize("colour", qt_theme.SWATCHES + ("#ffffff", "#000000", "#808080", "#ffff00", "#000080",
                                                     "#0ff", "nonsense"))
def test_own_colour_is_made_readable(colour):
    """1.63: any colour (palette or "Eigene Farbe …") – same checks as the built-in themes, the hover too, white
    text on the selection; a colour that is readable already stays as it is."""
    from fogscout.theme import DARK
    qt_theme.set_theme("custom", custom=colour)
    for oled in (False, True):
        _check_theme("custom", oled, custom=colour)
    try:
        for oled in (False, True):
            qt_theme.set_theme("custom", oled, colour)
            for dark in (True, False):
                c = qt_theme.colours(dark)
                assert _contrast(c["accent"], c["bg"]) >= 4.5 and _contrast(c["accent"], c["nav"]) >= 4.5
                assert _contrast(c["on_accent"], c["accent_hover"]) >= 4.5
                assert _contrast("#ffffff", c["select"]) >= 4.5
    finally:
        qt_theme.set_theme("gold")
    assert qt_theme.derive_accent("#c9a227", True, DARK["panel"], DARK["bg"])["accent"] == "#c9a227"
    assert qt_theme.norm_hex("nonsense") is None and qt_theme.norm_hex("#ABC") == "#aabbcc"


def test_swatches_ring_the_chosen_colour_and_post_clicks(qapp, keep):
    import queue as _q
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = _q.Queue()
    view = keep(qt_window.SwatchView("st.swatches", lambda a, arg=None: posted.put((a, arg))))
    view.resize(500, 80)
    view.show_state({"values": [("#c9a227", "a"), ("#2f8fe0", "b")], "current": "#2f8fe0", "dark": True})
    view.show()
    qapp.processEvents()
    gold, blue = view._buttons
    assert "transparent" in gold.styleSheet() and "transparent" not in blue.styleSheet()
    QTest.mouseClick(gold, Qt.LeftButton)
    assert posted.get_nowait() == ("act", ("st.swatches", "#c9a227"))
    view._pick()                                               # "Eigene Farbe …": a non-modal dialog
    assert view._dialog.isVisible()
    view._dialog.colorSelected.emit(qt_window.QColor("#123456"))
    assert posted.get_nowait() == ("act", ("st.swatches", "#123456"))
    view._dialog.close()


def _check_theme(key, oled, custom=None):
    qt_theme.set_theme(key, oled, custom)
    try:
        for dark in (True, False):
            c = qt_theme.colours(dark)
            assert _contrast(c["accent"], c["card"]) >= 4.5, (key, dark)
            assert _contrast(c["on_accent"], c["accent"]) >= 4.5, (key, dark)
            assert _contrast(c["fg"], c["bg"]) >= 7, (key, dark)
            assert c["accent"] in qt_theme.stylesheet(dark)
            # 1.22.3 (audit): the hover of an accent button, the state colours (also on their pill tint), the
            # editor's playhead and marks – the light mode had white on white and 2.0–2.5:1 here
            assert _contrast(c["on_accent"], c["accent_hover"]) >= 4.5, (key, dark, "hover")
            for kind in qt_theme.STATE_KINDS:
                for bg in ("card", "bg", "field", "panel"):
                    assert _contrast(c[kind], c[bg]) >= 4.5, (key, dark, kind, bg)
                tint = qt_theme.blend(c[kind], c["card"], qt_theme.PILL_TINT)
                assert _contrast(c[kind], tint) >= 4.5, (key, dark, kind, "pill")
            for token in ("playhead", "mark"):
                for bg in ("field", "panel"):
                    assert _contrast(c[token], c[bg]) >= 3, (key, dark, token, bg)
            assert _contrast(c["on_select"], c["select"]) >= 4.5, (key, dark, "select")
            assert c["press"] != c["btn_hover"], (key, dark, "pressed looks like hover")
            # 1.23.1 (review): the editor's media library marks the selected row with sel_bg – more than hover
            assert _contrast(c["sel_bg"], c["panel"]) > _contrast(c["hover"], c["panel"]), (key, dark, "selection")
    finally:
        qt_theme.set_theme("gold")


def test_the_style_sheets_take_sizes_from_the_scales():
    """1.23 (audit, prompt.md, Phase 3): font sizes, radii and card margins come from qt_theme.TYPE / RADIUS /
    PAD_CARD – a new rule with a size of its own shows up here. Exceptions: a radius of half an element's own size
    (the editor's round play button 36 px, slider handle 14 px, colour swatch 22 px)."""
    import os
    import re
    from fogscout import qt_editor
    for zoom in (1.0, 1.25):
        for css in (qt_theme.stylesheet(True, zoom), qt_editor.editor_qss(qt_theme.colours(True), zoom)):
            sizes = {int(v) for v in re.findall(r"font-size: (\d+)px", css)}
            assert sizes <= {max(8, round(t * zoom)) for t in qt_theme.TYPE.values()}, (zoom, sizes)
            radii = {int(v) for v in re.findall(r"border-radius: (\d+)px", css)}
            assert radii <= set(qt_theme.RADIUS.values()) | {18, 7, 11}, radii
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout")
    for name in os.listdir(root):
        if name.endswith(".py"):
            with open(os.path.join(root, name), encoding="utf-8") as fh:
                assert "setContentsMargins(14, 12, 14, 12)" not in fh.read(), name     # qt_theme.PAD_CARD


def test_a_colour_is_made_readable_on_the_card_of_the_mode_shown():
    """1.22.3: the facts' value colours – a DOT status colour becomes the mode's own, a pastel overlay colour
    (ping, temperature) keeps its hue and gets dark enough on a light card."""
    from fogscout.theme import DOT
    for dark in (True, False):
        c = qt_theme.colours(dark)
        assert qt_theme.readable(DOT["warn"], dark) == c["warn"]
        for pastel in ("#7ee787", "#ffd166", (255, 140, 120, 255)):
            got = qt_theme.readable(pastel, dark)
            assert _contrast(got, c["card"]) >= 4.5, (dark, pastel, got)
    assert qt_theme.readable("#1b1c1e", False) == "#1b1c1e"            # readable already: unchanged


def test_today_rows_for_the_black_bar():
    """1.62: block "today" below the system values – rounds and play time; kills/escaped only with stats data."""
    from fogscout.app_sysinfo import today_rows
    now = time.time()
    rounds = [history.Round(history.period_start("day", now) + 60, 600, "coal", "Coal Tower", role="killer"),
              history.Round(history.period_start("day", now) - 3600, 600, "coal", "Coal Tower", role="killer")]
    rows = today_rows(SimpleNamespace(rounds=rounds, off={}), now)
    text = ["".join(t for t, _c in row) for row in rows]
    assert text == ["HEUTE 1 RUNDEN · 10:00", "NORMAL 1"]     # yesterday's round does not count


def test_today_tells_normal_and_farming_rounds_apart():
    """1.8.56 (user): normal rounds with their escape rate and count, farming rounds (cross-play off) with their
    count and Ø bloodpoints – in the card "today" and on the overview page."""
    from fogscout import official
    from fogscout.app_sysinfo import today_rows
    now = time.time()
    day = history.period_start("day", now)
    rs = [history.Round(day + 60 * i, 600, "coal", "Coal Tower", role="survivor") for i in range(4)] \
        + [history.Round(day + 600 + 60 * i, 600, "coal", "Coal Tower", role="killer", farming=True) for i in range(2)]
    off = {id(rs[0]): official.Match(day, "Coal Tower", role="survivor", status="ESCAPED", bp=20000),
           id(rs[1]): official.Match(day, "Coal Tower", role="survivor", status="SACRIFICED", bp=10000),
           id(rs[4]): official.Match(day, "Coal Tower", role="killer", bp=30000),
           id(rs[5]): official.Match(day, "Coal Tower", role="killer", bp=40000)}
    j = SimpleNamespace(rounds=rs, off=off, matches=list(off.values()))
    text = ["".join(t for t, _c in row) for row in today_rows(j, now)]
    # 1.8.87: bloodpoints per hour of match time (70k in 2 × 600 s) instead of Ø per round
    assert text == ["HEUTE 6 RUNDEN · 1:00:00", "NORMAL 4 · ENTKOMMEN 50%", "FARMING 2 · BP/H 210k"]
    only_normal = SimpleNamespace(rounds=rs[2:4], off={}, matches=[])
    assert ["".join(t for t, _c in row) for row in today_rows(only_normal, now)][1:] == ["NORMAL 2"]
    app = SimpleNamespace(_joined=lambda: j, settings={})
    facts, _note = overview.today(app, now)
    farm = [f for f in facts if f.title == "Farming"]
    assert farm and farm[0].value == "210k/h" and farm[0].sub == "2 Farming-Runden · Ø 35k BP"
    assert [f for f in facts if f.title == "Entkommen"][0].sub == "2 Survivor-Runden · 4 normal"


def test_the_today_card_asks_about_rounds_that_look_like_farming():
    """1.8.88: the tile "Farming?" with the button "Farming prüfen …" appears when the statistics have candidates
    (StatsTab._stats_farm_candidates) – with rounds today and on an empty day; never without candidates or the
    helper (fake apps)."""
    now = time.time()
    day = history.period_start("day", now)
    rs = [history.Round(day + 60 * i, 120, "coal", "Coal Tower", role="survivor") for i in range(3)]
    j = SimpleNamespace(rounds=rs, off={}, matches=[])
    app = SimpleNamespace(_joined=lambda: j, settings={}, _stats_farm_candidates=lambda: rs)
    facts, _note = overview.today(app, now)
    ask = facts[-1]
    assert (ask.title, ask.value, ask.sub) == ("Farming?", "3", "Runden sehen nach Farming aus")
    assert (ask.action, ask.action_label) == ("farm_suggest", "Farming prüfen …")
    app._stats_farm_candidates = lambda: []
    assert not [f for f in overview.today(app, now)[0] if f.title == "Farming?"]
    empty = SimpleNamespace(_joined=lambda: SimpleNamespace(rounds=[], off={}, matches=[1]), settings={},
                            _stats_farm_candidates=lambda: rs[:1])
    facts, note = overview.today(empty, now)
    assert note == "" and [f.title for f in facts] == ["Runden", "Farming?"] and facts[1].value == "1"
    assert overview.farming_question(SimpleNamespace()) is None


def test_today_follows_what_is_played_now():
    """1.8.57 (user): while farming the card shows only farming, else only normal – the open round decides, then
    the lobby / search with cross-play read, then the last round; the row stays even with no round of that kind."""
    from fogscout.app_sysinfo import today_mode, today_rows
    from fogscout.lobby import Found
    now = time.time()
    day = history.period_start("day", now)
    normal = history.Round(day + 60, 600, "coal", "Coal Tower", role="survivor")
    farm = history.Round(day + 900, 600, "coal", "Coal Tower", role="killer", farming=True)
    idle = {"state": "idle"}
    assert today_mode(None, idle, None, True) == "normal"
    assert today_mode(None, idle, farm, True) == "farming"                  # between rounds: the last one
    assert today_mode(None, idle, farm, False) == "normal"                  # setting off: never farming
    assert today_mode({"farming": False}, idle, farm, True) == "normal"     # the open round decides
    assert today_mode({"farming": True, "custom": True}, idle, normal, True) == "farming"   # instant lobby
    lobby = {"state": "lobby", "found": Found(t=now, wait=None, role="killer", killer="", custom=True,
                                              crossplay_off=True)}
    assert today_mode(None, lobby, normal, True) == "farming"               # cross-play off in the new lobby
    unread = {"state": "lobby", "found": Found(t=now, wait=None, role="killer", killer="", crossplay_off=None)}
    assert today_mode(None, unread, farm, True) == "farming"                # unread: the last round still
    assert today_mode(None, {"state": "search", "crossplay_off": False}, farm, True) == "normal"
    j = SimpleNamespace(rounds=[normal, farm], off={})
    text = lambda mode: ["".join(t for t, _c in row) for row in today_rows(j, now, mode)]
    assert text("farming") == ["HEUTE 2 RUNDEN · 20:00", "FARMING 1"]
    assert text("normal") == ["HEUTE 2 RUNDEN · 20:00", "NORMAL 1"]
    assert text(None)[1:] == ["NORMAL 1", "FARMING 1"]
    assert ["".join(t for t, _c in row) for row in today_rows(SimpleNamespace(rounds=[normal], off={}), now,
                                                               "farming")][1:] == ["FARMING 0"]


def test_old_oled_theme_becomes_the_switch(tmp_path):
    """1.62.0 had OLED as a theme: it becomes gold + the OLED switch (1.62.1)."""
    import json
    from fogscout.config import Settings
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"settings_version": 3, "color_theme": "oled"}), encoding="utf-8")
    s = Settings(str(path))
    assert s["color_theme"] == "gold" and s["oled_black"] is True


def test_the_mouse_wheel_scrolls_the_page_not_a_setting(qapp):
    """User: scrolling the page with the mouse wheel changed some random field (combo box, slider). 1.11.13: the
    guard sits on each such widget (``guard_wheel``), see test_the_mouse_wheel_never_changes_a_setting_on_any_page."""
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtWidgets import QComboBox, QScrollArea, QSlider, QVBoxLayout, QWidget
    from fogscout.qt_window import guard_wheel
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    body = QWidget()
    lay = QVBoxLayout(body)
    combo, slider = guard_wheel(QComboBox()), guard_wheel(QSlider())
    combo.addItems(["a", "b", "c"])
    slider.setRange(0, 100)
    slider.setValue(50)
    lay.addWidget(combo)
    lay.addWidget(slider)
    body.setMinimumHeight(3000)
    sa.setWidget(body)
    sa.resize(300, 200)
    sa.show()
    qapp.processEvents()

    def wheel(w):
        e = QWheelEvent(QPointF(5, 5), QPointF(w.mapToGlobal(QPoint(5, 5))), QPoint(0, 0), QPoint(0, -120),
                        Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False)
        qapp.sendEvent(w, e)

    wheel(combo)
    wheel(slider)
    assert combo.currentIndex() == 0 and slider.value() == 50
    assert sa.verticalScrollBar().value() > 0                         # the page scrolled instead
    sa.close()


def test_preview_snaps_while_dragging_and_moves_by_arrow_keys(qapp, keep):
    """1.65: a dragged element snaps to the centre line (Alt: free); arrow keys move the picked one."""
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    view = keep(qt_window.PreviewView("ov.preview", lambda a, arg=None: posted.put((a, arg))))
    view.resize(1000, 419)
    pics = {n: Image.new("RGBA", (200, 100), "white") for n in ("map", "music")}
    data = {"screen": (3440, 1440), "bar": 440, "rect": (20, 20, 300, 400, 400), "opacity": 1.0, "pics": pics,
            "layers": [("map", 20, 20, 300, 400), ("music", 3100, 300, 300, 100)], "editing": True,
            "selected": "music"}
    view.show_state({"data": data, "visible": True})
    view.show()
    ox, oy, s = view._frame()

    def at(x, y):
        return QPoint(round(ox + x * s), round(oy + y * s))
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(3150, 320))      # grab the music card at (50, 20)
    QTest.mouseMove(view, at(1625, 800))                                       # its centre near the middle line
    _a, (_k, (what, name, x, y)) = posted.queue[-1]
    assert (what, name) == ("place", "music") and abs(x + 150 - 1720) < 1     # centre exactly on 1720
    assert abs(view._layer("music")[1] - x) < 1               # 1.65.2: drawn there at once, not after the App
    view.grab()                                                                # draws the guide line
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(1625, 800))
    while not posted.empty():
        posted.get_nowait()
    view.setFocus()
    QTest.keyClick(view, Qt.Key_Left)
    QTest.keyClick(view, Qt.Key_Down, Qt.ShiftModifier)
    assert [posted.get_nowait()[1][1] for _i in range(2)] == [("nudge", -1, 0), ("nudge", 0, 10)]
    view.show_state({"data": dict(data, editing=False), "visible": True})
    QTest.keyClick(view, Qt.Key_Left)
    assert posted.empty()                                     # not moving: arrow keys do nothing


def test_fact_box_shows_its_action_button(qapp, keep):
    """1.2.15: a fact with an action gets a small button that posts the action; without one it is hidden."""
    from fogscout import overview, qt_window
    posted = []
    box = keep(qt_window.FactBox(bar=True, post=posted.append))
    box.show_fact(overview.Fact("Server", "–", "aus", action="server_page", action_label="Server-Tab öffnen"))
    assert not box.link.isHidden() and box.link.text() == "Server-Tab öffnen" and box.link.toolTip()
    box.link.click()
    assert posted == ["server_page"]
    box.show_fact(overview.Fact("Server", "Frankfurt"))
    assert box.link.isHidden()
    plain = keep(qt_window.FactBox())                          # dashboard tiles: no post, never a button
    plain.show_fact(overview.Fact("x", action="server_page", action_label="y"))
    assert plain.link.isHidden()


def test_reveal_opens_the_page_and_lights_the_card(qapp, keep):
    """1.2.15: MainWindow.reveal(page, key) – the overview's "Match-Daten einrichten" lands on the card."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.show()
    win.reveal("settings", "st.more.official")
    assert win.current_key() == "settings"
    for _i in range(5):
        qapp.processEvents()
        time.sleep(0.03)
    head = win.forms["settings"].controls["st.more.official"][1]
    card = head.parentWidget()
    while card is not None and card.property("class") not in ("card", "setrow"):       # FSC-0118: its group
        card = card.parentWidget()
    assert card is not None and card.property("found") is True
    tabs = qt_window._tab_of(head)                                      # 1.8.90: on the tab "Match-Daten", opened
    assert tabs and tabs[0][0].currentWidget() is tabs[0][1] and tabs[0][0].tabText(tabs[0][0].currentIndex()) == "Match-Daten"
    win.reveal("settings", "no.such.key")                     # unknown key: nothing happens


def test_dashboard_clicks_post_the_map_and_the_cell(qapp, keep):
    """1.2.16: a click on a map bar posts ("map", name), on a heatmap cell ("cell", map, killer) – the App turns
    them into the map / killer filter of the statistics."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout import dashboard, qt_window
    posted = queue.Queue()
    view = keep(qt_window.DashboardView("stats.dash", lambda a, arg=None: posted.put((a, arg))))
    d = dashboard.Dashboard(tiles=[], maps=[("Coal Tower", 6, "Ø 2.4"), ("Gas Heaven", 3, "")], maps_max=6,
                            rows=["Coal Tower"], columns=["Nurse"], cells={("Coal Tower", "Nurse"): (3.0, 4)})
    view.resize(700, 500)
    view.show()
    view.show_state({"data": d, "dark": True})
    qapp.processEvents()
    QTest.mouseClick(view.maps, Qt.LeftButton, pos=QPoint(20, int(qt_window.MapBars.ROW * 1.5)))
    assert posted.get_nowait() == ("act", ("stats.dash", ("map", "Gas Heaven")))
    view.heat.repaint()                                       # the cells' rectangles come from painting
    qapp.processEvents()
    assert view.heat._hits, "the heatmap painted its cell"
    rect = view.heat._hits[0][0]
    QTest.mouseClick(view.heat, Qt.LeftButton, pos=rect.center().toPoint())
    assert posted.get_nowait() == ("act", ("stats.dash", ("cell", "Coal Tower", "Nurse")))
    QTest.mouseClick(view.maps, Qt.LeftButton, pos=QPoint(20, qt_window.MapBars.ROW * 5))   # below the rows
    assert posted.empty()
    plain = keep(qt_window.DashboardView())                   # without post: no cursor, no clicks
    assert plain.maps.cursor().shape() != Qt.PointingHandCursor


def test_map_tiles_show_marks_and_a_context_menu(qapp, keep):
    """1.2.18: a tile carries rounds / Ø kills and the map's own settings; the right click offers show, rotate,
    reset (only with own values) and replace picture, each posting ("map_action", (action, key))."""
    from fogscout import qt_window
    posted = queue.Queue()
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.put((a, arg))))
    items = [("MacMillan", "Coal Tower", "coal", 1), ("MacMillan", "Suffocation Pit", "pit", 1)]
    marks = {("coal", 1): ("6 Runden · Ø 2.4 Kills · 90°", "6 Runden · Ø 2.4 Kills · 90°\nEigene …", True)}
    page.show_maps(items, None, marks=marks)
    coal, pit = page._tiles[("coal", 1)], page._tiles[("pit", 1)]
    assert coal.info.text().startswith("6 Runden") and coal.info.toolTip().endswith("Eigene …") and pit.info.text() == ""
    entries = page.menu_entries(("coal", 1))
    assert [a for a, _l, _e in entries] == ["show", "fav", "rotate", "size_reset", "picture", "styles",
                                            "note"]                        # 1.38.10: the map styles as a submenu
    assert all(e for _a, _l, e in entries)
    assert [e for _a, _l, e in page.menu_entries(("pit", 1))] == [True, True, True, False, True, True, True]
    page.open_menu(("coal", 1), coal.mapToGlobal(coal.rect().center()))
    acts = page._menu.actions()
    assert [a.text() for a in acts][:3] == ["Anzeigen", "Favorit an/aus", "Drehen"]       # 1.57.103: the star
    acts[1].trigger()
    assert posted.get_nowait() == ("map_action", ("fav", ("coal", 1)))
    acts[2].trigger()
    assert posted.get_nowait() == ("map_action", ("rotate", ("coal", 1)))
    styles = next(a.menu() for a in acts if a.menu() is not None)
    assert next(a.text() for a in acts if a.menu() is not None) == "Map-Stile"
    sub = [a for a in styles.actions() if not a.isSeparator()]
    assert [a.text() for a in sub] == ["Dunkel", "Grau", "Grau mit Rand", "Lila dunkel", "Lila transparent",
                                       "Alle auf einmal"]
    sub[3].trigger()
    assert posted.get_nowait() == ("map_action", ("style:lilac", ("coal", 1)))
    sub[-1].trigger()
    assert posted.get_nowait() == ("map_action", ("style:all", ("coal", 1)))
    page._menu.close()
    page.show_maps(items, None, marks={})                      # marks gone: the line empties
    assert coal.info.text() == ""


def test_the_assistant_clears_the_navigation_and_shows_the_preview(qapp, keep):
    """1.2.19: no page stays highlighted behind the assistant; step 2 carries the overlay preview and the
    system values / today / music switches; a hotkey button's right click posts hk_menu."""
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.show_page("stats")
    win.show_setup(True)
    assert win.nav.currentRow() == -1 and win.current_key() == "setup"
    assert qt_window.page_keys("setup") >= {"ov.preview", "ov.sysinfo", "ov.today", "ov.media"}
    win.show_setup(False)
    assert win.nav.currentRow() == 0 and win.current_key() == "overview"
    btn = win.forms["settings"].controls["st.hk.toggle_overlay"][1]
    btn._post("hk_menu", ("st.hk.toggle_overlay", "off"))
    assert ("hk_menu", ("st.hk.toggle_overlay", "off")) in [posted.get_nowait() for _i in range(posted.qsize())]


def test_maps_page_switches_the_map_style(qapp, keep):
    """1.3.3 (user: "im Maps eine Option, normale Maps anzuzeigen, quasi zu wechseln"): Original / Dunkel on the
    maps page post the style; the shown style is checked."""
    from fogscout import qt_window
    posted = []
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.append((a, arg))))
    page.show_maps([("MacMillan Estate", "Coal Tower", "coal", 1)], None, {}, [], {}, "dark")
    assert page.style_btns["dark"].isChecked() and not page.style_btns["classic"].isChecked()
    page.style_btns["classic"].click()
    assert posted[-1] == ("map_style", "classic")
    page.show_maps([("MacMillan Estate", "Coal Tower", "coal", 1)], None, {}, [], {}, "classic")
    assert page.style_btns["classic"].isChecked() and not page.style_btns["dark"].isChecked()


def test_style_buttons_switch_at_once_and_pages_can_be_warmed(qapp, keep):
    """1.3.4 (user: "Farbe wechselt erst nach 1 s"): Original / Dunkel are one exclusive group – a click shows at
    once, without waiting for the App; warm_page lays out the hidden pages without errors (1.50.4: warm_pages, the
    whole window in one call, was only used here – the App warms one page per step)."""
    from fogscout import qt_window
    posted = []
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.append((a, arg))))
    page.show_maps([("MacMillan Estate", "Coal Tower", "coal", 1)], None, {}, [], {}, "classic")
    page.style_btns["dark"].click()
    assert page.style_btns["dark"].isChecked() and not page.style_btns["classic"].isChecked()
    page.style_btns["dark"].click()                                      # a second click keeps it on
    assert page.style_btns["dark"].isChecked() and posted[-1] == ("map_style", "dark")
    win = keep(qt_window.MainWindow(lambda *a: None))
    for key in list(win.forms):
        win.warm_page(key)


def test_a_theme_change_styles_the_page_on_display_first(qapp, keep):
    """1.3.4: the style sheet goes to the visible page at once and to the hidden ones one by one (or when opened) –
    on the whole window Qt repolished all 1236 widgets (≈ 250 ms per theme/zoom click)."""
    from fogscout import qt_theme, qt_window
    win = keep(qt_window.MainWindow(lambda *a: None))
    win.apply_theme(True, 1.0)
    win._stale.clear()                                            # as if the idle restyling had finished
    for i in range(win.stack.count()):
        win.stack.widget(i).setStyleSheet(win._qss)
    win.apply_theme(False, 1.0)
    light = qt_theme.stylesheet(False, 1.0)
    assert win.styleSheet() == "" and win.stack.currentWidget().styleSheet() == light
    stats = win._pages["stats"]
    assert stats in win._stale and stats.styleSheet() != light
    assert not win._style_timer.isActive()                       # hidden window: nothing restyled while idle
    win.show_page("stats")
    stats = win._pages["stats"]                                   # built by the visit
    assert stats.styleSheet() == light and stats not in win._stale
    while win._stale:
        win._style_next()
    assert all(win.stack.widget(i).styleSheet() == light for i in range(win.stack.count()))


def test_columns_can_be_hidden_by_a_right_click_on_the_heading(qapp, keep):
    """1.3.6: the heading's menu hides columns (one always stays), the name's part of the spare room moves to a shown
    one (FSC-0116: it is shared, nobody takes all of it); the choice goes to the App and comes back on the next start."""
    from fogscout import qt_window
    posted = []
    t = keep(qt_window.Table(".nb.f3.treeview9", lambda a, arg=None: posted.append((a, arg))))
    cols = [("map", "Map", "w"), ("n", "Runden", "e"), ("kills", "Ø Kills", "e")]
    rows = [("a", 0, "", ["Gas Heaven", "3", "2.1"], [], False)]
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": False})
    t._toggle_column("kills", False)
    assert t.isColumnHidden(2) and posted[-1] == ("table_cols", ("map|n|kills", ["kills"]))
    t._toggle_column("map", False)                             # the stretching column: another one stretches
    assert t.isColumnHidden(0) and t._stretch_now == 1
    assert t.header().sectionResizeMode(1) == t.header().ResizeMode.Interactive
    assert t.columnWidth(1) > t._natural[1]
    t._show_all_columns()
    assert not any(t.isColumnHidden(i) for i in range(3)) and posted[-1] == ("table_cols", ("map|n|kills", []))
    t.set_hidden_map({"map|n|kills": ["map", "n", "kills"]})    # an old setting hiding everything: all shown
    assert not any(t.isColumnHidden(i) for i in range(3))
    t.set_hidden_map({"map|n|kills": ["n"], "other|cols": ["x"]})
    rows2 = rows + [("b", 0, "", ["Coal Tower", "1", "–"], [], False)]
    t.show_state({"columns": cols, "rows": rows2, "colours": {}, "selection": [], "selectable": False})
    assert t.isColumnHidden(1)                                  # stays hidden when the table is built anew
    fresh = keep(qt_window.Table(".nb.f4.treeview12", lambda a, arg=None: None))   # next start: set before rows
    fresh.set_hidden_map({"map|n|kills": ["n"]})
    fresh.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": False})
    assert fresh.isColumnHidden(1) and not fresh.isColumnHidden(0)
    t._column_menu(t.header().rect().center())                 # the menu itself opens without error


def test_a_multi_select_table_posts_the_whole_selection(qapp, keep):
    """1.5.4 (user: mark several rows and set them as farming): selectmode "extended" -> ExtendedSelection; the
    table posts the selected ids as one list and never a single "click" (that would reset a Ctrl-click)."""
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    posted = []
    t = keep(qt_window.Table(".nb.f3.treeview9", lambda a, arg=None: posted.append((a, arg))))
    cols = [("map", "Map", "w"), ("n", "Runden", "e")]
    rows = [(f"r{i}", 0, "", [f"Map {i}", str(i)], [], False) for i in range(3)]
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": True, "multi": True})
    assert t.selectionMode() == t.SelectionMode.ExtendedSelection
    items = [t.topLevelItem(i) for i in range(3)]
    items[0].setSelected(True)
    items[2].setSelected(True)
    sel = [a for a in posted if a[0] == "act" and a[1][1][0] == "select"]
    assert sel and sorted(sel[-1][1][1][1]) == ["r0", "r2"]
    posted.clear()
    t._clicked(items[1], 0)
    assert posted == []                                          # no single click in multi mode
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": ["r1"], "selectable": True, "multi": True})
    assert [i.data(0, Qt.UserRole) for i in t.selectedItems()] == ["r1"]   # the model's selection wins
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": True})
    assert t.selectionMode() == t.SelectionMode.SingleSelection
    t._clicked(items[1], 0)
    assert posted[-1] == ("act", (".nb.f3.treeview9", ("click", "r1")))


def test_the_navigation_and_the_overlay_tabs_can_be_reordered_and_remembered(qapp, keep):
    """1.7.6 (user: "move the windows on the left and the tab rows as I like"): set_nav_order puts the pages into
    the saved order (missing ones follow), switching pages works by key, a drag posts the new order; the overlay
    page's tabs follow apply_tab_order, open_tab still finds its tab, a drag posts tab_order, {} restores."""
    from PySide6.QtCore import QModelIndex
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    built = [k for k, _l in qt_window.PAGES]
    win.set_nav_order(["log", "stats", "nonsense"])
    assert win.nav_keys() == ["log", "stats"] + [k for k in built if k not in ("log", "stats")]
    assert win.current_key() == "overview" and win.nav.currentRow() == win.nav_keys().index("overview")
    win.show_page("stats")
    assert win.current_key() == "stats" and win.nav.currentRow() == 1 and win.stack.currentWidget() is win._pages["stats"]
    win.nav.setCurrentRow(0)
    assert win.current_key() == "log" and win.stack.currentWidget() is win._pages["log"]
    assert win.nav.item(0).text() == "Log" and not win.nav.item(0).icon().isNull()
    while not posted.empty():
        posted.get()
    assert win.nav.model().moveRow(QModelIndex(), 0, QModelIndex(), 3)      # what a drag does
    assert ("nav_order", win.nav_keys()) in [posted.get() for _ in range(posted.qsize())]
    assert win.nav_keys()[:2] == ["stats", "overview"] and win.current_key() == "log"
    win.set_nav_order([])
    assert win.nav_keys() == built and win.current_key() == "log"
    # the overlay page's tab row
    form = win.forms["overlay"]
    tabs_id, tabs, ids = form._tabsets[0]
    frames = list(ids)
    assert tabs_id == frames[0] and tabs.tabBar().isMovable()
    form.apply_tab_order({tabs_id: list(reversed(frames))})
    assert form._tab_ids(tabs, ids) == list(reversed(frames))
    assert [tabs.tabText(i) for i in range(tabs.count())] == ["Allgemein", "1v1", "Timer", "Diagramme", "Loadouts", "Eingaben",
                                                              "Musik", "Heute", "Systemwerte", "Infos", "Karte"]
    win.open_tab("overlay", frames[0])
    assert tabs.currentWidget() is form.controls[frames[0]][2]
    form.show_states({"ov.sys": {"text": "Systemwerte", "visible": False}})
    assert not tabs.isTabVisible(tabs.indexOf(form.controls["ov.sys"][2]))
    while not posted.empty():
        posted.get()
    tabs.tabBar().moveTab(0, 1)
    assert ("tab_order", ("overlay", tabs_id, form._tab_ids(tabs, ids))) in [posted.get() for _ in range(posted.qsize())]
    form.apply_tab_order({tabs_id: ["ov.look", "bogus"]})          # no permutation: built-in order
    assert form._tab_ids(tabs, ids) == frames


def test_the_setup_assistant_survives_the_navigation_getting_focus(qapp, keep):
    """1.8.2: on the first start the navigation list got the keyboard focus and – Qt's list view picks the first
    row when none is current – left the setup assistant about a second after it came up."""
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.show_setup(True)
    win.show()
    qapp.processEvents()
    win.nav.setFocus()
    qapp.processEvents()
    assert win.nav.hasFocus() and win.nav.currentRow() == -1
    assert win.current_key() == "setup" and win.stack.currentWidget() is win.setup
    win.nav.setCurrentRow(0)                                   # a real choice still leaves the assistant
    assert win.current_key() == "overview" and win.stack.currentWidget() is win._pages["overview"]


def test_the_search_finds_settings_on_another_tab_and_opens_it(qapp, keep):
    """1.8.2/1.8.90: a setting on a settings tab that is not open (Spotify on "Verbindungen") is found; going there
    opens the settings page and that tab. A control hidden for another reason stays out of the index."""
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.resize(1100, 800)
    win.show()
    qapp.processEvents()
    win.show_states("settings", {"st.more.spotify": {"text": "Spotify", "visible": True},
                                 "st.more.sp_on": {"text": "„Als nächstes“ aus Spotify zeigen", "value": False,
                                                   "enabled": True, "visible": True}})
    win.show_states("overlay", {"ov.map_size_reset": {"text": "Eigene Grösse zurücksetzen", "visible": False,
                                                      "enabled": True}})
    win.update_search_index()
    hit = next(e for e in win._found if e.startswith("„Als nächstes“ zeigen"))
    assert "aus spotify" in win._search_hits()[hit][3]          # FSC-0118: a short name on show, found by the full one too
    assert win._found[hit][2] is False                          # reachable through its tab: not folded
    assert not any(e.startswith("Eigene Grösse zurücksetzen") for e in win._found)
    assert any(e.startswith("Verbindungen") for e in win._found)   # the tabs themselves are found too
    while not posted.empty():
        posted.get_nowait()
    win.go_to_found(hit)
    assert win.current_key() == "settings"
    for _i in range(5):
        qapp.processEvents()
        time.sleep(0.03)
    w = win.forms["settings"].controls["st.more.sp_on"][1]
    tabs = qt_window._tab_of(w)
    assert tabs and tabs[0][0].currentWidget() is tabs[0][1]
    assert not any(a == "more_open" for a, _x in [posted.get_nowait() for _i in range(posted.qsize())])


def test_the_settings_page_is_split_into_tabs_with_its_cards(qapp, keep):
    """1.8.90 (user: "Bei Settings ist es riesig geworden"): areas, each group on the expected one. FSC-0118: eight of them, and
    what only counts with the row above lies under it."""
    from fogscout import qt_window
    page = keep(qt_window.FormPage(lambda a, arg=None: None, "Einstellungen", qt_window.SPECS["settings"], "settings"))
    tabs = {k: c for k, c in page.controls.items() if c[0] == "tab"}
    tw = next(iter(tabs.values()))[1]
    assert [tw.tabText(i) for i in range(tw.count()) if tw.isTabVisible(i)] == ["Allgemein", "Erkennung", "Meldungen", "Aufnahmen",
                                                          "Match-Daten", "Verbindungen", "Hotkeys", "Über"]
    where = {}
    for key, (kind, head, _x) in page.controls.items():
        if kind == "title":
            t = qt_window._tab_of(head)
            where[key] = tw.tabText(tw.indexOf(t[0][1])) if t else None
    recs = ["st.more.rec", "st.rec.when", "st.rec.picture", "st.rec.sound", "st.rec.clips", "st.rec.cleanup"]
    assert where == {"st.map": "Karte im Spiel", "st.map_loadouts": "Karte im Spiel", "st.look": "Allgemein", "st.start": "Allgemein", "st.updates": "Allgemein",
                     "st.more.backup": "Allgemein",
                     "st.detect": "Erkennung", "st.det_tech": "Erkennung", "st.langs": "Erkennung", "st.more.own": "Erkennung", "st.notify": "Meldungen",
                     "st.hotkeys": "Hotkeys", "st.more.official": "Match-Daten", "st.more.farming": "Match-Daten",
                     **{k: "Aufnahmen" for k in recs},
                     "st.more.obs": "Verbindungen", "st.more.spotify": "Verbindungen",
                     "st.more.youtube": "Verbindungen", "st.more.claude": "Verbindungen",                                                 # 1.10
                     "st.about": "Über", "st.contact": "Über", "st.links": "Verbindungen"}                                                                                                  # 1.57.85
    from PySide6.QtWidgets import QWidget

    def below(key):
        """The names of the rows ``key`` lies under, the outermost first."""
        w, names = page.controls[key][1], []
        rows = {r: r for r in page.areas.rows.values()}
        row = qt_window._setting_row(w)
        if row in rows:
            names.append(row.name.text())
        while w is not None:
            up = next((r for r in rows if w in (r.body, r.__dict__.get("open_body_w"))), None)
            names += [up.name.text()] if up is not None else []
            w = w.parentWidget()
        return names[::-1]
    # 1.29.1 (user: "unübersichtlich, was gehört zu was"): an option that only counts with the one above lies under it
    for key, path in {"st.more.rec_merge": ["Sekunden davor mitspeichern", "Mit der Runde zu einer Datei verbinden"],
                      "st.more.rec_ov_map": ["Overlay ins Video"], "st.more.rec_audio_dbd": ["Ton"],
                      "st.more.rec_clip_notify": ["Sofort-Clip mit F8", "Kurze Meldung zeigen"], "st.more.rec_clip_dbd": ["Sofort-Clip mit F8"],
                      "st.more.yt_pl_clip": ["YouTube", "In Playlists einsortieren"]}.items():
        assert below(key) == path, (key, below(key))
    for key in ("st.more.rec_pre", "st.more.rec_window", "st.more.rec_overlay", "st.more.rec_audio", "st.more.rec_instant"):
        assert len(below(key)) == 1, key
    assert isinstance(page.controls["st.more.rec_on"][1], QWidget)
    # 1.28 (user: "warum ist OBS nicht in Verbindungen"): port, password and the test sit in "OBS-Verbindung"
    obs_tab = tw.widget([tw.tabText(i) for i in range(tw.count())].index("Verbindungen"))
    rec_tab = tw.widget([tw.tabText(i) for i in range(tw.count())].index("Aufnahmen"))
    for key in ("st.more.rec_port", "st.more.rec_pw", "st.more.rec_test", "st.more.obs_status"):
        w = page.controls[key][1]
        assert obs_tab.isAncestorOf(w) and not rec_tab.isAncestorOf(w), key
    assert rec_tab.isAncestorOf(page.controls["st.more.rec_on"][1])


def test_the_overlay_editor_has_a_tool_bar_list_canvas_and_inspector_in_four_widths(qapp, keep):
    """1.46 (user: "das Overlay-Fenster ist sehr klein … ein vollwertiger Overlay-Editor"): the page is an editor –
    tool bar, list of elements, the canvas, the inspector of the element picked (before: preview + tools | tabs)."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QLabel
    from fogscout import qt_overlay, qt_window
    page = keep(qt_window.FormPage(lambda a, arg=None: None, "Overlay", qt_window.SPECS["overlay"], "overlay"))
    ed = page.editor
    assert isinstance(ed, qt_overlay.OverlayEditor)
    assert ed.bar.isAncestorOf(page.controls["ov.edit"][1]) and ed.bar.isAncestorOf(page.controls["ov.focus_mode"][1])
    # FSC-0082: "Speichern" beside "Vorlage anwenden", the presets' status line below the row – the bar's width
    save, line, row = (page.controls[k][1] for k in ("ov.preset_save", "ov.preset_state", "ov.preset_apply"))
    assert ed.bar.isAncestorOf(save) and ed.bar.isAncestorOf(line) and line.wordWrap()
    page.resize(1500, 860)
    page.show()
    page.show_states({"ov.preset_state": {"visible": True, "text": "Layout für 1920×1080, automatisch geladen · "
                                                                    "Vorlage: Breit · geändert, nicht gespeichert."},
                      "ov.preset_save": {"visible": True, "text": "Speichern", "enabled": False}})
    qapp.processEvents()
    assert "automatisch geladen" in line.text() and not save.isEnabled()
    assert line.geometry().top() >= row.geometry().bottom() and line.width() > ed.bar.width() * 0.8
    # FSC-0128 (user picked draft "B"): the tools stand at the right end of the page's title, not in a bar of their own
    title = next(w for w in page.findChildren(QLabel) if w.property("class") == "h1")
    top = lambda w: w.mapTo(page, w.rect().topLeft())                                         # noqa: E731
    assert not ed.isAncestorOf(ed.bar) and top(ed.bar).x() > top(title).x() and top(ed.bar).y() < top(title).y() + title.height()
    assert ed.rail.isAncestorOf(page.controls["ov.elements"][1])
    assert ed.canvas is page.controls["ov.preview"][1] and ed.canvas_box.isAncestorOf(ed.canvas)
    assert ed.element_box.isAncestorOf(page.controls["ov.anchors"][1])
    assert ed.element_box.isAncestorOf(page.controls["ov.sel_size"][1]) and ed.inspector.isAncestorOf(ed.tabs)
    assert ed.tabs.tabBar().isHidden() and ed.tabs.count() == 11        # the list picks the tab, not a tab row
    assert not ed.canvas.hasHeightForWidth()                           # fills its place – no 380-px cap
    # FSC-0128 (draft "B"): the elements in a row on top, the picture below it; the settings of the element picked below the
    # picture where the window is high enough, else at its right with the quick place and size under the picture
    def placed(mode):                     # the parts where the mode puts them
        r, c, i = (w.geometry() for w in (ed.rail, ed.canvas_box, ed.inspector))
        if not r.bottom() < c.top() or r.width() != ed.width():
            return False
        if mode == "beside":
            return (c.right() < i.left() and c.bottom() < ed.under.geometry().top() and i.top() == c.top()
                    and ed.under.isAncestorOf(ed.element_box) and i.bottom() >= ed.under.geometry().bottom())
        e, o = ed.element_box.geometry(), ed.own_box.geometry()
        return (c.bottom() < i.top() and c.width() == ed.width() and ed.inspector.isAncestorOf(ed.element_box)
                and (o.isEmpty() or (e.right() < o.left() if mode == "below" else e.bottom() < o.top())))
    page.setAttribute(Qt.WA_DontShowOnScreen, True)                    # Windows clips a window to the runner's screen
    for width, height, mode in ((2400, 860, "beside"), (1500, 1400, "below"), (1500, 860, "beside"), (1000, 860, "below"), (700, 860, "narrow")):
        page.resize(width, height)
        for _i in range(8):                                            # until the page's height has followed
            qapp.processEvents()
        assert ed.mode() == ed.mode_for(ed.width()) == mode and placed(mode), (width, ed.width(), ed.mode())
    # 1.57.157 (user: "bei den Loadouts-Einstellungen, also beim Overlay allgemein, bitte das Aufklappen
    # entfernen"): no fold – every element's own settings are shown at once
    assert not hasattr(ed, "more_btn") and not ed.own_box.isHidden()
    from PySide6.QtWidgets import QPushButton
    assert all(getattr(b, "_dbdms_fold", None) is not ed.own_box for b in page.findChildren(QPushButton))
    for name in ("ov.loadouts_f", "ov.look", "ov.info_f"):
        ed.tabs.setCurrentWidget(page.controls[name][2])
        qapp.processEvents()
        assert not ed.own_box.isHidden() and page.controls[name][2].isVisibleTo(ed), name
    keys = qt_window.page_keys("overlay")
    assert {"ov.preview", "ov.undo", "ov.elements", "ov.anchors", "ov.focus_mode", "ov.master"} <= keys
    assert "ov.sel" not in keys                                          # the list replaced the choice


def test_the_presets_line_costs_the_page_only_what_it_is_tall(qapp, keep):
    """FSC-0082: the presets' status line wraps. The bar's size hint alone is the height of a narrow column of
    text – the stage lost more than the line took and the editor ended above the page's lower edge. A text that grows
    by a line takes it from the preview only where that is above its share of the page; below it the picture keeps its
    column's width and the page is a line longer (FSC-0123)."""
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    page = keep(qt_window.FormPage(lambda a, arg=None: None, "Overlay", qt_window.SPECS["overlay"], "overlay"))
    ed = page.editor
    text = "Layout für 1920×1080, automatisch geladen · Vorlage: Breit · geändert, nicht gespeichert."

    def heights(said):
        page.show_states({"ov.preset_state": {"visible": True, "text": said}})
        for _ in range(6):
            qapp.processEvents()
        return ed.mode(), ed.bar.height(), ed.canvas_box.height(), ed.height()
    page.setAttribute(Qt.WA_DontShowOnScreen)                            # Windows makes no window larger than the screen
    longer = text + " Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt die jetzige Anordnung hinein." * 2
    page.resize(1024, 720)
    page.show()
    first = heights(text)
    more = heights(longer)
    assert more[1] > first[1] and more[0] == first[0] == "below" and more[2:] == first[2:], (first, more)      # it scrolls
    assert heights(text) == first                                        # and back
    page.resize(1500, 760)                                               # the settings beside the picture: all in the window
    first = heights(text)
    more = heights(longer * 2)
    lost = more[1] - first[1]
    assert more[0] == first[0] == "beside" and lost > 0 and 0 <= first[3] - more[3] <= lost, (first, more)
    assert first[2] - lost <= more[2] <= first[2] and heights(text) == first, (first, more)


def test_the_element_list_shows_the_state_and_posts_its_acts(qapp, keep):
    """1.46: one row per element (+ "Allgemein"): its place and size, a lock and (1.57.49) an on / off switch – also
    for "Infos"; a click picks it."""
    from fogscout import qt_overlay
    posted = queue.Queue()
    rail = keep(qt_overlay.ElementRail("ov.elements", lambda a, arg=None: posted.put((a, arg))))
    rows = {"map": {"shown": True, "own": True, "place": "eigener Platz", "size": 36, "locked": True},
            "music": {"shown": False, "own": False, "place": "automatisch", "size": 100, "locked": False},
            "text": {"shown": True, "place": "automatisch", "size": 100}}
    rail.show_state({"visible": True, "data": {"order": ["map", "text", "music"], "rows": rows,
                                               "selected": "music", "editing": False}})
    rail.show()
    row = rail.rows()
    assert list(row) == ["general", "map", "text", "music"]                  # user, 31.12.2026: „Allgemein“ first, on the page and for Tab
    assert [rail.grid.itemAtPosition(k, 0).widget() for k in range(4)] == list(row.values())
    assert row["map"].info.text() == "eigener Platz · 36 %" and row["music"].info.text() == "ausgeblendet"
    assert row["music"].property("selected") and not row["map"].property("selected")
    assert row["map"].lock.property("on") and not row["music"].eye.isChecked() and row["map"].eye.isChecked()
    assert not row["text"].eye.isHidden() and row["text"].eye.isChecked() and row["general"].eye is None
    assert isinstance(row["music"].eye, qt_overlay.SwitchButton) and not row["music"].eye.grab().isNull()
    row["map"].lock.click()
    row["music"].eye.click()
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    QTest.mouseClick(row["text"], Qt.LeftButton, Qt.NoModifier, QPoint(5, 5))
    QTest.mouseClick(row["general"], Qt.LeftButton, Qt.NoModifier, QPoint(5, 5))
    got = [posted.get_nowait()[1] for _i in range(4)]
    assert got == [("ov.elements", ("lock", "map", False)), ("ov.elements", ("show", "music", True)),
                   ("ov.elements", ("select", "text")), ("ov.elements", ("general",))]
    rail.set_compact(True)                                    # a narrower page: the rows as chips, 4 per line
    assert rail.grid.columnCount() == 4


def test_the_quick_places_show_where_the_element_is_and_post_a_cell(qapp, keep):
    """1.46: 3×3 cells and "Üblicher Platz"; the cell the element is at is checked; locked = disabled."""
    from fogscout import qt_overlay
    posted = queue.Queue()
    grid = keep(qt_overlay.AnchorGrid("ov.anchors", lambda a, arg=None: posted.put((a, arg))))
    grid.show_state({"visible": True, "data": {"name": "hud", "cell": [2, 0], "enabled": True}})
    assert grid.cells[(2, 0)].isChecked() and not grid.auto.isChecked()
    assert sum(b.isChecked() for b in grid.cells.values()) == 1
    grid.cells[(1, 2)].click()
    grid.auto.click()
    assert [posted.get_nowait()[1] for _i in range(2)] == [("ov.anchors", ("cell", 1, 2)), ("ov.anchors", ("auto",))]
    assert grid.cells[(2, 0)].isChecked() and not grid.cells[(1, 2)].isChecked()   # the App's answer decides
    grid.show_state({"visible": True, "data": {"name": "hud", "cell": "auto", "enabled": False}})
    assert grid.auto.isChecked() and not grid.screen.isEnabled() and not grid.auto.isEnabled()
    assert "entsperren" in grid.note.text()


def test_the_editor_canvas_says_what_the_mouse_does_and_tab_and_esc_work(qapp, keep):
    """1.46: the status line follows the mouse without the App; Tab picks the next element, Esc ends moving, a
    locked element is not grabbed."""
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.put((a, arg)), "Overlay", qt_window.SPECS["overlay"],
                                   "overlay"))
    ed, view = page.editor, page.editor.canvas
    page.resize(1500, 860)
    page.show()
    pics = {n: Image.new("RGBA", (300, 200), "white") for n in ("map", "music")}
    data = {"screen": (3440, 1440), "bar": 440, "rect": (20, 20, 300, 200, 200), "opacity": 1.0, "pics": pics,
            "layers": [("map", 20, 20, 300, 200), ("music", 3000, 1100, 300, 200)], "editing": True,
            "selected": "map", "locked": ["music"], "layout_key": "3440x1440"}
    page.show_states({"ov.preview": {"visible": True, "data": data},
                      "ov.elements": {"visible": True, "data": {"order": ["map", "music"], "rows": {},
                                                                "selected": "map", "editing": True,
                                                                "layout": "3440x1440"}}})
    qapp.processEvents()
    assert "Anordnen aktiv" in ed.status.text()
    assert not hasattr(ed, "layout_label")          # FSC-0082: the size stands in the presets' line, once
    assert ed.canvas_box.property("editing")
    ox, oy, s = view._frame()
    at = lambda x, y: QPoint(round(ox + x * s), round(oy + y * s))          # noqa: E731

    def move(p, buttons=Qt.NoButton):     # sent to the view: QTest.mouseMove moves the real cursor (no event when
        from PySide6.QtCore import QEvent, QPointF     # an earlier test left it there)
        from PySide6.QtGui import QMouseEvent
        QApplication.sendEvent(view, QMouseEvent(QEvent.MouseMove, QPointF(p), QPointF(view.mapToGlobal(p)),
                                                 Qt.NoButton, buttons, Qt.NoModifier))
    from PySide6.QtWidgets import QApplication
    move(at(100, 100))
    assert ed.status.text().startswith("Karte: ziehen")
    move(at(3100, 1150))
    assert "gesperrt" in ed.status.text()
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(3100, 1150))
    move(at(2000, 700), Qt.LeftButton)
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(2000, 700))
    assert not [a for a in list(posted.queue) if a[1][1][0] == "place"]       # the locked card stayed
    while not posted.empty():
        posted.get_nowait()
    view.setFocus()
    QTest.keyClick(view, Qt.Key_Tab)
    QTest.keyClick(view, Qt.Key_Backtab)
    QTest.keyClick(view, Qt.Key_Escape)
    got = [posted.get_nowait()[1] for _i in range(3)]
    assert got == [("ov.preview", ("select", "music")), ("ov.preview", ("select", "music")), ("ov.edit", None)]


def test_focus_hides_the_side_panels_and_keeps_the_navigation_narrow(qapp, keep):
    """1.46: "Fokus" – only tool bar and canvas, the navigation narrow; a resize keeps it narrow; Esc ends it."""
    from fogscout import qt_window
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    win.resize(1500, 900)
    win.show()
    win.show_page("overlay")
    qapp.processEvents()
    page = win.forms["overlay"]
    ed = page.editor
    assert not win._nav_compact
    win.set_focus_nav(True)
    page.show_states({"ov.focus_mode": {"visible": True, "text": "Fokus", "pressed": True}})
    assert win._nav_compact and ed.rail.isHidden() and ed.inspector.isHidden() and ed.focus_on()
    assert page.controls["ov.focus_mode"][1].isChecked()
    win.resize(1600, 900)
    qapp.processEvents()
    assert win._nav_compact                                  # a wide window does not undo the focus
    posted.clear()
    ed._escape()
    assert posted == [("act", ("ov.focus_mode", None))]
    win.set_focus_nav(False)
    page.show_states({"ov.focus_mode": {"visible": True, "text": "Fokus", "pressed": False}})
    assert not win._nav_compact and not ed.rail.isHidden() and not ed.inspector.isHidden()
    assert not page.controls["ov.focus_mode"][1].isChecked()


def test_a_tab_the_app_opens_for_its_pick_is_not_reported_back(qapp, keep):
    """1.46 (found by the start test: it hung): the App opens the tab of the element it picked (open_tab); the
    editor must not send that back as a pick – with a stale pick on a page not shown, both sent picks back and forth
    for ever."""
    from fogscout import qt_window
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    page = win.forms["overlay"]
    page.show_states({"ov.elements": {"visible": True, "data": {"order": ["map", "hud", "music"], "rows": {},
                                                                "selected": "map"}}})
    posted.clear()
    for frame in ("ov.sys", "ov.music_f", "ov.look", "ov.pos"):
        win.open_tab("overlay", frame)
        assert page.controls[frame][1].currentWidget() is page.controls[frame][2]
    assert not [p for p in posted if p[0] == "act" and p[1][0] == "ov.elements"]


def test_a_tab_opened_by_the_search_picks_its_element(qapp, keep):
    """1.46: the inspector's tab row is hidden – a tab opened by the search (or open_tab) picks its element in the
    list, "Allgemein" lights the list's last row."""
    from fogscout import qt_window
    posted = []
    page = keep(qt_window.FormPage(lambda a, arg=None: posted.append((a, arg)), "Overlay", qt_window.SPECS["overlay"],
                                   "overlay"))
    page.show_states({"ov.elements": {"visible": True, "data": {"order": ["map", "hud"], "rows": {},
                                                                "selected": "map"}}})
    kind, tabs, body = page.controls["ov.sys"]
    tabs.setCurrentWidget(body)
    assert posted[-1] == ("act", ("ov.elements", ("select", "hud")))
    tabs.setCurrentWidget(page.controls["ov.pos"][2])
    assert posted[-1] == ("act", ("ov.elements", ("general",)))
    assert page.editor.rail_view.rows()["general"].property("selected")


def test_a_right_click_on_a_row_marks_it_and_asks_for_the_menu(qapp, keep):
    """1.8.10: right click on a row of a table with actions – the row is marked first (click / whole selection),
    then the App is asked for the menu at the mouse; tables without actions keep the plain behaviour.
    1.8.12: through real context-menu events on the viewport – the scroll area hands them to the table itself,
    the viewport's customContextMenuRequested of 1.8.10 never fired (the tests called _row_menu directly)."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtGui import QContextMenuEvent
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = []
    t = keep(qt_window.Table(".nb.f9.treeview1", lambda a, arg=None: posted.append((a, arg))))
    cols = [("map", "Map", "w"), ("n", "Runden", "e")]
    rows = [("a", 0, "", ["Gas Heaven", "3"], [], False), ("b", 0, "", ["Coal Tower", "1"], [], False)]
    t.resize(400, 300)
    t.show()
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": True, "menu": True})
    qapp.processEvents()

    def menu_at(p):                                                # what Qt sends after a right click
        qapp.sendEvent(t.viewport(), QContextMenuEvent(QContextMenuEvent.Mouse, p, t.viewport().mapToGlobal(p)))

    pos = t.visualItemRect(t.topLevelItem(1)).center()
    menu_at(pos)
    assert posted[0] == ("act", (".nb.f9.treeview1", ("click", "b")))
    kind, (key, (what, xy)) = posted[1]
    assert kind == "act" and what == "menu" and len(xy) == 2
    posted.clear()
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": ["a", "b"], "selectable": True,
                  "multi": True, "menu": True})
    menu_at(t.visualItemRect(t.topLevelItem(0)).center())     # part of the marking: it stays
    assert [p[1][1][0] for p in posted] == ["menu"]
    posted.clear()
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": True})
    menu_at(pos)                                               # no actions: nothing
    assert posted == []
    # 1.8.11: a real right click – Qt marks the row on the press already; the App must still hear of it (the
    # menu acted on the old row and the marking jumped back)
    for multi, told in ((False, ("click", "b")), (True, ("select", ["b"]))):
        posted.clear()
        t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": ["a"], "selectable": True,
                      "menu": True, "multi": multi})
        qapp.processEvents()
        QTest.mousePress(t.viewport(), Qt.RightButton, Qt.NoModifier, pos)
        QTest.mouseRelease(t.viewport(), Qt.RightButton, Qt.NoModifier, pos)
        menu_at(pos)
        acts = [p[1][1] for p in posted]
        assert acts.count(told) == 1 and acts[-1][0] == "menu", (multi, acts)
    posted.clear()
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": ["a", "b"], "selectable": True,
                  "menu": True, "multi": True})
    qapp.processEvents()
    top = t.visualItemRect(t.topLevelItem(0)).center()
    QTest.mousePress(t.viewport(), Qt.RightButton, Qt.NoModifier, top)
    QTest.mouseRelease(t.viewport(), Qt.RightButton, Qt.NoModifier, top)
    menu_at(top)                                               # inside a marking of two: both stay
    assert [p[1][1][0] for p in posted] == ["menu"]
    posted.clear()                                                 # the menu key: the current row
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": ["b"], "selectable": True, "menu": True})
    t.setCurrentItem(t.topLevelItem(1))
    qapp.sendEvent(t, QContextMenuEvent(QContextMenuEvent.Keyboard, QPoint(0, 0), t.mapToGlobal(QPoint(0, 0))))
    assert [p[1][1][0] for p in posted] == ["menu"]
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    menu = win.popup_menu([("x", "Eins", True), None, ("y", "Zwei", False, True)], (10, 10))
    acts = [a for a in menu.actions() if not a.isSeparator()]
    assert [a.text() for a in acts] == ["Eins", "Zwei"] and not acts[1].isEnabled() and acts[1].isChecked()
    acts[0].trigger()
    assert posted[-1] == ("menu_act", "x")
    menu.close()


def test_the_notification_window_tells_where_it_is_so_the_detection_skips_it(qapp):
    """1.8.13: the toast (F8 clip, lobby found) sits bottom right – where the lobby button is read; it reports its
    place in screen pixels while shown and None once closed (worker.toast_rect, blacked out like the overlay)."""
    from fogscout.mainloop import MainLoop
    from fogscout.toast import Toast
    rects = []
    t = Toast(MainLoop(qapp))
    t.on_rect = rects.append
    t.show("Clip gespeichert", "30 s", 5)
    qapp.processEvents()
    x, y, w, h = rects[-1]
    assert w > 300 and h > 40
    t.close()
    assert rects[-1] is None and not t.shown


def test_the_preview_draws_the_limiter_lines_and_drags_them_in_moving_mode(qapp, keep):
    """1.8.14 (user: "Limiter … oben und unten" in both black bars): the lines of each bar are drawn; in moving
    mode a line is grabbed before the element under it and dragged – with "both alike" the other bar's line
    follows at once."""
    from PIL import Image
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    view = keep(qt_window.PreviewView("ov.preview", lambda a, arg=None: posted.put((a, arg))))
    view.resize(1000, 459)
    data = {"screen": (3440, 1440), "bar": 440, "rect": (20, 150, 300, 400, 400), "opacity": 1.0,
            "pics": {"map": Image.new("RGBA", (200, 100), "white")}, "layers": [("map", 20, 150, 300, 400)],
            "limits": {"left": (144, 1296), "right": (115, 1325)}, "limits_same": True}
    view.show_state({"data": data, "visible": True})
    view.show()
    assert len(view._limit_lines()) == 4
    view.grab()                                               # drawn without moving mode too
    view.show_state({"data": dict(data, editing=True), "visible": True})
    view.grab()
    ox, oy, s = view._frame()

    def at(x, y):
        return QPoint(round(ox + x * s), round(oy + y * s))
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(100, 147))       # on the left top line (over the map)
    assert view._limit == ("left", "top") and posted.empty()                  # the line, not the map
    QTest.mouseMove(view, at(100, 300))
    action, (key, (what, side, which, y)) = posted.get_nowait()
    assert (what, side, which) == ("limit", "left", "top") and abs(y - 300) < 5
    lines = {(sd, w): yy for sd, w, _x0, _x1, yy in view._limit_lines()}
    assert lines[("right", "top")] == lines[("left", "top")]                  # "both alike": the other follows
    view.grab()
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(100, 300))
    assert view._limit is None
    QTest.mousePress(view, Qt.LeftButton, Qt.NoModifier, at(1700, 147))      # over the game picture: no line
    assert view._limit is None
    QTest.mouseRelease(view, Qt.LeftButton, Qt.NoModifier, at(1700, 147))


# ------------------------------------------------------------------ maps page 1.8.72: one grid, pictures from a thread, keys
def _grid_items(realms=4, maps=7):
    return [(f"Realm {r}", f"Map {r}-{i}", f"m{r}_{i}", 1) for r in range(realms) for i in range(maps)]


def test_the_grid_is_laid_out_right_while_its_pictures_still_load(qapp, keep, tmp_path):
    """1.8.72 (seen in a screenshot of the first visit: the tiles piled up on the headings until a resize): a tile
    added to the visible grid was shown by Qt's queued show, so the first layout pass counted it as hidden and
    the scroll area sized the grid to its viewport – with the pictures loading, nothing laid it out again."""
    from PIL import Image
    from fogscout import qt_theme, qt_window
    from fogscout.qt_maps import TILE_H
    pics = []
    for i in range(3):
        p = tmp_path / f"{i}.png"
        Image.new("RGBA", (600, 400), (40 * i, 0, 0, 255)).save(p)
        pics.append(str(p))
    items = _grid_items()
    page = keep(qt_window.MapsPage(lambda a, arg=None: None))
    page.setStyleSheet(qt_theme.stylesheet(True))
    page.resize(1090, 760)
    page.show()
    page.show_maps(items, None, {(m, v): pics[hash(m) % 3] for _r, _l, m, v in items}, [], {}, "classic")
    for _i in range(5):
        qapp.processEvents()
    rows = sorted({t.geometry().y() for t in page.visible_tiles()})
    assert len(rows) == 8 and all(b - a >= TILE_H for a, b in zip(rows, rows[1:]))   # two rows per realm
    assert page.grid_scroll.widget().height() >= 8 * TILE_H
    page.load_all()
    assert all(not t.pic.pixmap().isNull() for t in page.visible_tiles())
    pm = page._tiles[("m0_0", 1)].pic.pixmap()
    from fogscout.qt_maps import TILE_PIC, TILE_W
    assert pm.width() / pm.devicePixelRatio() <= TILE_W - 24 and pm.height() / pm.devicePixelRatio() <= TILE_PIC - 8


def test_the_search_and_the_realm_list_show_and_hide_the_tiles_instead_of_building_them_anew(qapp, keep):
    """1.8.72 (measured: a cleared search built 56 tiles anew – 336 ms until the grid stood still, now 19 ms):
    the tiles stay, with their pictures; the realm list keeps every realm while a search runs."""
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    posted = []
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.append((a, arg))))
    items = _grid_items(3, 2)
    page.show_maps(items, ("m1_0", 1), {}, ["m2_1", "m0_0"], {}, "classic")
    tiles = dict(page._tiles)
    assert len(tiles) == 6 and page.realm_pick.currentData() == "Realm 1" and Qt.UserRole
    assert [t.key for t in page.visible_tiles()] == [("m1_0", 1), ("m1_1", 1)]
    page.show_maps(items, ("m1_0", 1), {}, ["m2_1", "m0_0"], {}, "classic", found={("m0_1", 1), ("m2_0", 1)})
    assert [t.key for t in page.visible_tiles()] == [("m0_1", 1), ("m2_0", 1)]     # every realm, the hits only
    assert page._tiles == tiles                                                      # the same widgets
    assert [page.realms.item(i).text() for i in range(page.realms.count())] == \
        ["Alle Maps\t6", "Zuletzt gespielt\t2", "Favoriten\t0"]
    assert page.realm_keys() == ["Realm 0", "Realm 1", "Realm 2"]
    page._pick_first()                                                               # Enter: the first hit
    assert posted[-1] == ("show_map", ("m0_1", 1))
    page.show_maps(items, ("m1_0", 1), {}, ["m2_1", "m0_0"], {}, "classic", found=None)
    assert [t.key for t in page.visible_tiles()] == [("m1_0", 1), ("m1_1", 1)] and page._tiles == tiles
    page.realms.setCurrentRow(1)                                                     # "Zuletzt gespielt": own tiles
    assert [t.key for t in page.visible_tiles()] == [("m2_1", 1), ("m0_0", 1)]
    assert not any(t in tiles.values() for t in page.visible_tiles()) and page._tiles == tiles
    page.show_maps(items, ("m1_0", 1), {}, ["m0_0"], {}, "classic")                  # the list changed: made anew
    assert [t.key for t in page.visible_tiles()] == [("m0_0", 1)] and page._tiles == tiles
    page.realms.setCurrentRow(0)
    assert len(page.visible_tiles()) == 6
    page.show_maps(items + [("Realm 3", "Map 3-0", "m3_0", 1)], None, {}, [], {}, "classic")   # a new map: rebuilt
    assert len(page._tiles) == 7 and page._tiles[("m0_0", 1)] is not tiles[("m0_0", 1)]


def test_a_search_without_a_hit_says_so_and_offers_to_clear_it(qapp, keep):
    """1.24.1 (phase 2 audit: a search without a hit left an empty grid): a line names the search and what it looks
    at, "Suche leeren" empties the field – that posts the empty search like the field's own clear button."""
    from fogscout import qt_window
    posted = []
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.append((a, arg))))
    items = _grid_items(2, 2)
    page.show_maps(items, None, {}, [], {}, "classic")
    assert page.no_hits.isHidden()
    page.search.setText("xyz")
    page.show_maps(items, None, {}, [], {}, "classic", found=set())
    assert not page.no_hits.isHidden() and page.visible_tiles() == []
    assert "„xyz“" in page.no_hits_text.text() and page.no_hits_clear.toolTip()
    assert page.no_hits_clear.property("glyph") == "close"
    page.no_hits_clear.click()
    assert page.search.text() == "" and posted[-1] == ("search", "")
    page.show_maps(items, None, {}, [], {}, "classic", found=None)
    assert page.no_hits.isHidden() and len(page.visible_tiles()) == 4
    page.show_maps(items, None, {}, [], {}, "classic", found={("m1_0", 1)})            # a hit: no line
    assert page.no_hits.isHidden() and [t.key for t in page.visible_tiles()] == [("m1_0", 1)]


def test_the_tiles_are_walked_with_the_keyboard(qapp, keep):
    """1.8.72: the arrows move between the tiles on display, Enter shows a map big, Ctrl+Enter in the game."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtCore import QEvent
    from fogscout import qt_window
    posted = []
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.append((a, arg))))
    page.resize(1090, 760)
    page.show()
    items = _grid_items(2, 7)
    page.show_maps(items, None, {}, [], {}, "classic")
    for _i in range(5):
        qapp.processEvents()

    def key(tile, k, mod=Qt.NoModifier):
        tile.keyPressEvent(QKeyEvent(QEvent.KeyPress, k, mod))
    first = page._tiles[("m0_0", 1)]
    first.setFocus(Qt.OtherFocusReason)
    key(first, Qt.Key_Right)
    assert qapp.focusWidget() is page._tiles[("m0_1", 1)]
    key(page._tiles[("m0_1", 1)], Qt.Key_Down)
    below = qapp.focusWidget()
    assert below.key[0] in ("m0_5", "m0_6", "m1_0", "m1_1") and below.geometry().y() > first.geometry().y()
    key(below, Qt.Key_Up)
    assert qapp.focusWidget().geometry().y() == first.geometry().y()
    key(first, Qt.Key_Left)                                              # nothing before the first: stays
    key(page._tiles[("m0_2", 1)], Qt.Key_Return)
    assert posted[-1] == ("map_preview", ("m0_2", 1)) and page.detail_open()
    page.close_big()
    key(page._tiles[("m0_3", 1)], Qt.Key_Return, Qt.ControlModifier)
    assert posted[-1] == ("show_map", ("m0_3", 1))
    page.pick("Realm 1")                                                 # a realm without the focused tile
    key(first, Qt.Key_Right)                                             # hidden: no move, no error
    assert page._tiles[("m1_0", 1)] in page.visible_tiles()


def test_the_window_shows_the_keyboard_focus():
    """1.8.72: a focused button, tick box or tile looked exactly like an unfocused one."""
    css = qt_theme.stylesheet(True)
    for rule in ("QPushButton:focus", "QPushButton#primary:focus", 'QFrame[class="tile"]:focus',
                 "QCheckBox::indicator:focus"):
        assert rule in css


def test_the_pages_are_built_when_first_needed_and_keep_the_users_order(qapp, keep):
    """1.8.72 (measured: the eleven pages took ~250 ms of the 400 ms App() before the window showed): only the
    overview and the maps are made with the window; a form page comes with its first visit, ``forms[key]``, the
    search (build_all) or the idle warm-up (build_next) – with the card/tab order and the style sheet given
    meanwhile, in place of its stand-in in the stack."""
    from fogscout import qt_window
    from fogscout.qt_pages import FormPage
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)), None, {"log": NODE}))
    assert dict(win.forms) == {} and "overlay" not in win.forms and win.forms.get("overlay") is None
    pending = win.pending_pages()
    assert pending[:2] == ["overlay", "settings"] and "log" in pending and "stats" not in pending   # no layout
    first = [key for key, _title, _groups in qt_window.SPECS["settings"][0][1]]      # FSC-0118: the areas are dragged
    assert len(first) >= 2
    first.remove("st.tab.map")                                                # an order from before this area was there
    win.set_tab_order({"settings": {first[0]: list(reversed(first))}})
    win.apply_theme(True, 1.0)
    stand_in = win._pages["settings"]
    win.show_page("settings")                                                 # the visit builds it
    page = win.forms["settings"]
    assert isinstance(page, FormPage) and win.stack.currentWidget() is page and win._pages["settings"] is page
    assert win.stack.indexOf(page) == win.stack.indexOf(stand_in) or win.stack.indexOf(stand_in) == -1
    [(_id, tw, ids)] = page._tabsets
    assert page._tab_ids(tw, ids) == ["st.tab.map", *reversed(first)] and page.styleSheet() == win._qss
    assert posted[-1] == ("page", "settings") and "settings" not in win.pending_pages()
    assert win.forms["overlay"] is win.forms["overlay"] and win.stack.indexOf(win.forms["overlay"]) >= 0
    n = len(win.pending_pages())
    assert n and win.build_next() and len(win.pending_pages()) == n - 1
    win.build_all()
    assert win.pending_pages() == [] and not win.build_next() and isinstance(win.forms["log"], qt_window.AutoPage)
    assert set(win.forms) == {k for k, _l in qt_window.PAGES if k in qt_window.SPECS} | {"log"}
    win._style_next()                                                         # no stand-in left in the queue
    assert all(w in win._pages.values() or w is win.setup for w in win._stale)
    win.show_states("server", {})                                             # a page without layout: nothing
    assert isinstance(win.visible_keys("log"), set)
    win2 = keep(qt_window.MainWindow(lambda a, arg=None: None, None, {"log": NODE}))
    assert win2.host(".nowhere") is None and "log" in win2.pending_pages()         # no page holds it: not built
    host_node = {"kind": "box", "key": ".r", "side": "top", "row": False, "children": [
        {"kind": "host", "key": ".r.host", "side": "top"}]}
    win3 = keep(qt_window.MainWindow(lambda a, arg=None: None, None, {"log": NODE, "recordings": host_node}))
    assert win3.host(".r.host") is not None and "recordings" not in win3.pending_pages()   # built for it …
    assert "log" in win3.pending_pages()                                                  # … only that page


def test_the_overview_offers_quick_switches_for_what_is_set_up():
    """1.14 (user: "in der Übersicht Knöpfe … wo man schnell Sachen ausschalten kann (OBS-Aufnahmen etc.)"): one
    tick box per feature with its current state; recordings only once OBS has a folder or is on, a connection
    (Spotify, YouTube) only with a client id."""
    app = fake_app()
    sw = {s.key: s for s in overview.switches(app)}
    # 1.57.128: group by group – detection and recording, visible in the game, connections
    assert list(sw) == ["detect", "notify", "sysinfo", "today", "media", "inputs", "timers", "duel"]
    assert [s.group for s in sw.values()] == ["Erkennung und Aufnahme"] * 2 + ["Im Spiel sichtbar"] * 6
    assert not sw["timers"].on and not sw["duel"].on                         # 1.57.127: off by default
    assert sw["detect"].on and sw["notify"].on and not sw["sysinfo"].on
    assert sw["today"].on and sw["media"].on and not sw["inputs"].on and all(s.enabled for s in sw.values())
    assert [s.label for s in sw.values()] == ["Automatische Erkennung", "Lobby-Meldung",
                                              "Systemwerte im Spiel", "„Heute“ im Spiel", "Musik im Spiel",
                                              "Eingaben im Spiel", "Timer im Spiel", "1v1-Anzeigetafel"]
    app.settings.update({"rec_folder": "D:\\Aufnahmen", "spotify_client_id": "abc",
                         "youtube_client_id": "x.apps.googleusercontent.com", "sysinfo": "right", "youtube_on": True,
                         "overlay": {"show_today": False}})
    sw = {s.key: s for s in overview.switches(app)}
    assert list(sw) == ["detect", "rec", "notify", "sysinfo", "today", "media", "inputs", "timers", "duel",
                        "spotify", "youtube"]
    assert not sw["rec"].on and sw["sysinfo"].on and not sw["today"].on
    assert not sw["spotify"].on and sw["youtube"].on
    app.settings["rec_folder"], app.settings["rec_on"] = "", True             # on without a folder: still shown
    assert [s.key for s in overview.switches(app)][1] == "rec"
    app.recorder = SimpleNamespace(space=SimpleNamespace(t=0))                 # the tile "Aufnahmen" reads it
    o = overview.overview_model(app, time.time(), is_win=True)
    assert [s.key for s in o.switches] == list(sw)


def test_the_overview_shows_the_quick_switches_and_posts_only_a_click(qapp, keep):
    """1.14: the card "Schnell ein/aus" – boxes with label, tooltip and state from the model; a click posts
    ("switch", (key, on)); the model setting a box posts nothing; a feature no longer set up hides its box."""
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.apply_theme(True, 1.0)
    now = time.time()
    app = fake_app(recorder=SimpleNamespace(space=SimpleNamespace(t=0)))
    app.settings["rec_folder"] = "D:\\Aufnahmen"
    win.show_model(overview.overview_model(app, now, is_win=True))
    page = win.overview
    assert not page.switch_card.isHidden()
    shown = [w for w in page.switches if not w.isHidden()]
    assert [w.text() for w in shown] == ["Automatische Erkennung", "Aufnahmen mit OBS", "Lobby-Meldung",
                                         "Systemwerte im Spiel", "„Heute“ im Spiel",
                                         "Musik im Spiel", "Eingaben im Spiel", "Timer im Spiel", "1v1-Anzeigetafel"]
    # 1.57.128: a heading per group, every box in the grid of its group
    assert [h.text() for h, _g in page.switch_grids] == ["Erkennung und Aufnahme", "Im Spiel sichtbar"]
    assert [g.count() for _h, g in page.switch_grids] == [3, 6]
    assert shown[0].isChecked() and not shown[1].isChecked() and "OBS" in shown[1].toolTip()
    shown[1].click()
    assert posted.get_nowait() == ("switch", ("rec", True))
    shown[0].click()
    assert posted.get_nowait() == ("switch", ("detect", False))
    app.settings.update({"rec_on": True, "auto_detect": False})
    win.show_model(overview.overview_model(app, now, is_win=True))
    assert shown[1].isChecked() and not shown[0].isChecked() and posted.empty()
    app.settings.update({"rec_on": False, "rec_folder": ""})
    win.show_model(overview.overview_model(app, now, is_win=True))
    assert [w.text() for w in page.switches if not w.isHidden()][1] == "Lobby-Meldung"
    assert shown[7].text() == "1v1-Anzeigetafel" and [g.count() for _h, g in page.switch_grids] == [2, 7]
    assert len(page.switches) == 9 and page.switches[8].isHidden()          # boxes by position: the last one rests


def test_each_feature_says_whether_it_works_now_and_what_is_missing():
    """1.24.1 (phase 2: "Schnell ein/aus" had no state – is OBS there, is HWiNFO missing, is Spotify signed in?):
    overview.switch_state gives (level, words) from what the program knows anyway; level is never the only sign –
    there are always words; nothing known = nothing said."""
    st = overview.switch_state
    app = fake_app()
    assert st(app, "detect", False) == ("off", "aus") and st(app, "rec", False) == ("off", "aus")
    assert st(app, "detect", True) == ("off", "wartet auf DBD")
    app.game = object()
    assert st(app, "detect", True) == ("ok", "aktiv")
    app._worker_status, app._worker_problem = "Bildaufnahme fehlgeschlagen", True
    assert st(app, "detect", True) == ("err", "Fehler – Details im Log")
    assert st(app, "rec", True) == ("", "")                                    # no recorder: nothing to say
    app.recorder = SimpleNamespace(recording=False, space=SimpleNamespace(t=1.0, folder=""))
    app.settings["rec_folder"] = "D:\\Aufnahmen"
    assert st(app, "rec", True) == ("warn", "Platte nicht angeschlossen")
    app.settings["rec_folder"] = ""
    assert st(app, "rec", True) == ("warn", "kein Ordner gewählt")
    app.recorder.space.folder = "D:\\Aufnahmen"
    app._obs_state, app._obs_state_t = {"connected": False}, time.time()
    assert st(app, "rec", True) == ("warn", "OBS nicht erreichbar")
    app._obs_state = {"connected": True}
    assert st(app, "rec", True) == ("ok", "bereit")
    app._obs_state_t = time.time() - overview.OBS_STATE_FRESH_S - 5           # stale (page closed, OBS started
    assert st(app, "rec", True) == ("off", "wartet auf DBD")                    # since): no old answer, and
    app.recorder.obs_ready = False                                              # 1.24.5: never "bereit" unknown –
    assert st(app, "rec", True) == ("warn", "OBS nicht verbunden")              # the recorder's own answer while
    app.recorder.obs_ready = True                                               # DBD runs
    assert st(app, "rec", True) == ("ok", "bereit")
    app.recorder.recording = True
    assert st(app, "rec", True) == ("ok", "nimmt auf")
    assert st(app, "sysinfo", True, is_win=False) == ("off", "nur unter Windows")
    assert st(app, "sysinfo", True) == ("off", "wartet auf DBD")
    app.sysmon = SimpleNamespace(active=True, hwinfo_seen=False, snapshot=None)
    assert st(app, "sysinfo", True) == ("ok", "aktiv")                         # 1.24.5: no reading yet – no claim
    app.sysmon.snapshot = SimpleNamespace(t=time.time(), hwinfo=False)
    assert st(app, "sysinfo", True) == ("ok", "aktiv")                         # not HWINFO_WAIT_S yet
    app._hwinfo_told = True                                                     # the moment the log says it
    assert st(app, "sysinfo", True) == ("warn", "HWiNFO fehlt")
    app._hwinfo_told = False
    app.sysmon.snapshot.hwinfo, app.sysmon.hwinfo_seen = True, True
    assert st(app, "sysinfo", True) == ("ok", "aktiv")
    app.sysmon.snapshot.hwinfo = False                                          # closed mid-session: said at once
    assert st(app, "sysinfo", True) == ("warn", "HWiNFO fehlt")
    app.media = SimpleNamespace(error="")
    assert st(app, "media", True) == ("", "")
    app.media.error = "OSError: nicht verfügbar"
    assert st(app, "media", True) == ("warn", "Mediensteuerung nicht verfügbar")
    app.spotify = SimpleNamespace(state="login_needed")
    app.youtube = SimpleNamespace(state="linked")
    assert st(app, "spotify", True) == ("warn", "Anmeldung nötig") and st(app, "youtube", True) == ("ok", "verbunden")
    app.spotify.state = "off"
    assert st(app, "spotify", True) == ("", "") and st(app, "notify", True) == ("", "")
    for level, words in (st(app, k, True) for k in ("detect", "rec", "sysinfo", "media")):
        assert level and words                                                 # never a colour without words
    sw = {s.key: s for s in overview.switches(app)}
    assert (sw["detect"].level, sw["detect"].state) == ("err", "Fehler – Details im Log")
    assert (sw["notify"].level, sw["notify"].state) == ("", "an")                # 1.24.7: on says "an"


def test_the_feature_card_writes_the_state_under_each_box(qapp, keep):
    """1.24.1: the words of switch_state under the box's text, the level as the label's property "state" (colour
    from the theme); a box with nothing to say has no empty line."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.apply_theme(True, 1.0)
    app = fake_app()
    win.show_model(overview.overview_model(app, time.time(), is_win=True))
    page = win.overview
    labels = {w.key: lab for w, lab in zip(page.switches, page.switch_states) if not w.isHidden()}
    assert page.switch_card.findChild(type(labels["detect"]), None) is not None
    assert labels["detect"].text() == "wartet auf DBD" and labels["detect"].property("state") == "off"
    assert not labels["detect"].isHidden() and labels["notify"].text() == "an"   # 1.24.7: on says "an"
    win.show()
    qapp.processEvents()
    box = next(w for w in page.switches if w.key == "notify")                     # under the box's text: the
    assert labels["notify"].contentsMargins().left() == box.label.x()             # indent of WrapCheck's label
    app.game = object()
    win.show_model(overview.overview_model(app, time.time(), is_win=True))
    assert labels["detect"].text() == "aktiv" and labels["detect"].property("state") == "ok"


def test_the_overview_drops_tiles_that_would_only_say_nothing():
    """1.24.1 (phase 2 audit: six of ten tiles said "–" without match data): set up but nothing for today – no
    "Ø Kills"/"Entkommen" tile; no waiting time and no ping – no "Ø Wartezeit"; never set up – the one tile that
    leads to the setup stays. The week leaves out what neither week has."""
    now = time.time()
    day = history.period_start("day", now)
    rnd = history.Round(max(now - 600, day), 540, "coal", "Coal Tower", role="killer", killer="The Oni")
    app = fake_app(rounds=[rnd])
    # match data set up, none today (1.57.130: a real match – the overview counts the rounds after the newest)
    app._joined().matches = [official.Match(day - 86400, "Coal Tower")]
    tiles, _note = overview.today(app, now)
    assert [t.title for t in tiles] == ["Runden"]
    app._joined().matches = []                                                # never set up: the way there stays
    tiles, _note = overview.today(app, now)
    assert [t.title for t in tiles] == ["Runden", "Stats-Seite"] and tiles[1].action == "official_setup"
    rnd.wait = 95.0
    tiles, _note = overview.today(app, now)
    assert [t.title for t in tiles] == ["Runden", "Stats-Seite", "Ø Wartezeit"]
    rnd.farming = True                                                        # farming without BP: the count
    tiles, _note = overview.today(app, now)
    assert (tiles[2].title, tiles[2].value, tiles[2].sub) == ("Farming", "1", "Runden · BP/h erst mit Match-Daten")
    rnd.farming = False                                                       # the week counts normal rounds only
    tiles, _note = overview.week(app, now)
    assert [t.title for t in tiles] == ["Runden", "Ø Wartezeit"]


def test_the_splash_screen_shows_the_start_and_fades_away(qapp, keep, tmp_path):
    """1.14.2 (user: "während dem Starten der App soll ein Ladebildschirm kommen, der sehr modern aussieht"): the
    card takes the theme from settings.json before the App exists, shows the steps (the bar never runs backwards),
    paints, and finish() fades it away once events are pumped; without a readable file: dark, gold."""
    import json
    from fogscout import qt_theme, splash
    (tmp_path / "settings.json").write_text(json.dumps({"dark_mode": False, "color_theme": "blue"}), encoding="utf-8")
    try:
        assert splash.theme_from_file(str(tmp_path / "settings.json")) is False
        assert qt_theme.colours(False)["accent"] == qt_theme.THEMES["blue"][1][False]["accent"]
        assert splash.theme_from_file(str(tmp_path / "nope.json")) is True
        assert qt_theme.colours(True)["accent"] == qt_theme.PALETTE[True]["accent"]
        s = splash.start(str(tmp_path), "9.9")
        assert s is not None
        keep(s)
        assert s.isVisible() and s.dark is False and 0 < s.fraction < 0.1 and s.text == "Wird gestartet …"
        s.progress(0.5, "Lade Maps …")
        assert s.fraction == 0.5 and s.text == "Lade Maps …"
        s.progress(0.2, "zurück")                                        # the bar never runs backwards
        assert s.fraction == 0.5 and s.text == "zurück"
        s.progress("kaputt", "")
        assert s.fraction == 0.5
        pm = s.grab()
        assert not pm.isNull() and round(pm.deviceIndependentSize().width()) == splash.CARD_W + 2 * splash.MARGIN
        s.finish()
        assert s.fraction == 1.0
        deadline = time.time() + 10
        while s.isVisible() and time.time() < deadline:                 # the fade needs the event loop
            qapp.processEvents()
            time.sleep(0.01)
        assert not s.isVisible()
        s.finish()                                                       # a second call does nothing
    finally:
        qt_theme.set_theme("gold")


def test_the_overview_compares_this_week_with_the_last_one(qapp, keep):
    """1.8.83 (UI review idea 6): a tile row "Diese Woche" – rounds, Ø kills, escapes, Ø wait and bloodpoints of
    Monday until now, each with last week's value and the change; hidden while neither week has a round."""
    from fogscout import official, qt_window
    start = history.period_start("week", time.time())
    now = start + 2.5 * 86400           # Wednesday: on a Monday before 2 o'clock this week's rounds were still to come
    rounds, off = [], {}

    def add(t, role, wait, match):
        r = history.Round(t, 600, "coal", "Coal Tower", role=role, wait=wait)
        rounds.append(r)
        off[id(r)] = match
    dead = [official.Player(role="survivor", character="Meg Thomas", status="Sacrificed") for _i in range(4)]
    add(start + 3600, "killer", 60, official.Match(t=start + 3600 - 38, map="Coal Tower", role="killer",
                                                   seconds=600, bp=30000, opp=dead))
    add(start + 7200, "survivor", 120, official.Match(t=start + 7200 - 38, map="Coal Tower", role="survivor",
                                                      seconds=600, bp=20000, status="Escaped", opp=[]))
    add(start - 86400, "killer", 30, official.Match(t=start - 86400 - 38, map="Coal Tower", role="killer",
                                                    seconds=600, bp=25000, opp=dead[:2] + [
                                                        official.Player(role="survivor", character="Feng Min",
                                                                        status="Escaped")] * 2))
    app = fake_app(rounds=rounds)
    app._joined = lambda: SimpleNamespace(rounds=rounds, off=off, matches=list(off.values()))
    o = overview.overview_model(app, now, is_win=True)
    tiles = {f.title: f for f in o.week}
    assert list(tiles) == ["Runden", "Ø Kills", "Entkommen", "Ø Wartezeit", "Bloodpoints"]
    assert tiles["Runden"].value == "2" and tiles["Runden"].sub == "Vorwoche 1 · ▲ 1"
    assert tiles["Ø Kills"].value == "4.0" and tiles["Ø Kills"].sub == "Vorwoche 2.0 · ▲ 2.0"
    assert tiles["Entkommen"].value == "100%" and tiles["Entkommen"].sub == "Vorwoche –"
    assert tiles["Ø Wartezeit"].value == "01:30" and tiles["Ø Wartezeit"].sub == "Vorwoche 00:30 · ▲ 01:00"
    assert tiles["Bloodpoints"].value == "50k" and tiles["Bloodpoints"].sub == "Vorwoche 25k · ▲ 25k"
    assert "Vorwoche" in o.week_note
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.apply_theme(True, 1.0)
    win.show_model(o)
    page = win.overview
    assert not page.week_title.isHidden() and [c.isHidden() for c in page.week_cards] == [False] * 5
    assert page.week_tiles[0].value.text() == "2" and page.week_tiles[4].sub.text() == "Vorwoche 25k · ▲ 25k"
    assert overview.overview_model(fake_app(), now, is_win=True).week == []        # nothing: no row
    win.show_model(overview.overview_model(fake_app(), now, is_win=True))
    assert page.week_title.isHidden() and all(c.isHidden() for c in page.week_cards)


def test_the_overview_says_when_hwinfo_is_missing():
    """1.8.86: the system card names the values HWiNFO would add while it is not running; nothing once it was seen."""
    from fogscout.sysinfo import Snapshot
    now = time.time()
    snap = Snapshot(cpu_load=10, t=now)
    app = fake_app(sysmon=SimpleNamespace(active=True, snapshot=snap, hwinfo_seen=False))
    app.settings["sysinfo"] = "right"
    assert "HWiNFO" in overview.overview_model(app, now, is_win=True).system_note
    app.sysmon.hwinfo_seen = True
    assert overview.overview_model(app, now, is_win=True).system_note == ""


def _wheel(w):
    """One notch of the mouse wheel over ``w``, as Qt delivers it."""
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtWidgets import QApplication
    pos = QPointF(w.rect().center())
    ev = QWheelEvent(pos, QPointF(w.mapToGlobal(pos.toPoint())), QPoint(0, 0), QPoint(0, -120), Qt.NoButton,
                     Qt.NoModifier, Qt.NoScrollPhase, False)
    QApplication.sendEvent(w, ev)


def test_the_mouse_wheel_never_changes_a_setting_on_any_page(qapp, keep):
    """1.64.8: the wheel scrolls the page, never a combo box or slider. 1.11.13: the guard sits on those widgets
    (``qt_common.guard_wheel``), no longer on the whole application, where every Qt event went through Python –
    so every combo box and slider of every page must have it."""
    from PySide6.QtWidgets import QAbstractSlider, QAbstractSpinBox, QComboBox, QWidget
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1200, 800)
    win.build_all()
    widgets = [w for w in win.findChildren(QWidget) if isinstance(w, (QComboBox, QAbstractSlider, QAbstractSpinBox))
               and not w.inherits("QScrollBar")]
    assert sum(isinstance(w, QComboBox) for w in widgets) >= 10 and sum(
        isinstance(w, QAbstractSlider) for w in widgets) >= 3
    for w in widgets:
        if isinstance(w, QComboBox):
            w.clear()
            w.addItems(["a", "b", "c"])
            w.setCurrentIndex(1)
            _wheel(w)
            assert w.currentIndex() == 1, w.objectName() or w
        else:
            w.setRange(0, 100)
            w.setValue(50)
            _wheel(w)
            assert w.value() == 50, w.objectName() or w
    win.allow_close = True
    win.close()


def test_the_overview_charts_the_rounds_of_the_last_two_weeks(qapp, keep):
    """1.11.14 (user picked "Übersicht: freie Fläche nutzen"): a chart of the rounds per day over the last 14 days
    below the cards, today the last column with its value; no card while none of those days has a round."""
    from fogscout import qt_window
    now = time.time()
    app = fake_app()
    assert overview.days(app, now) == {}
    o = overview.overview_model(app, now, is_win=False)
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.show_model(o)
    assert win.overview.days_card.isHidden()
    day = history.period_start("day", now)
    app = fake_app(rounds=[history.Round(day + 3600, 600, "coal", "Coal Tower", role="killer"),
                  history.Round(day + 7200, 600, "coal", "Coal Tower", role="survivor"),
                  history.Round(day - 3 * 86400 + 3600, 600, "coal", "Coal Tower", role="killer"),
                  history.Round(day - 20 * 86400, 600, "coal", "Coal Tower", role="killer")])      # too old
    d = overview.days(app, now)["rounds"]
    assert len(d["bars"]) == overview.DAYS and d["bars"][-1][0] == 2 and d["bars"][-4][0] == 1
    assert sum(1 for b in d["bars"] if b[0]) == 2 and d["last"] == "2" and d["max"] == 2
    assert "2 Runden (1 Killer, 1 Survivor)" in d["bars"][-1][2]
    o = overview.overview_model(app, now, is_win=False)
    win.show_model(o)
    assert not win.overview.days_card.isHidden()
    win.allow_close = True
    win.close()


def test_a_danger_button_is_readable_in_every_theme():
    """1.12.3: buttons that delete or reset data (uimodel.danger) have red text – readable (4.5:1) on the button in
    each state, dark, light and OLED, whatever the accent; disabled they look like any disabled button."""
    try:
        for key in qt_theme.THEMES:
            for oled in (False, True):
                qt_theme.set_theme(key, oled)
                for dark in (True, False):
                    c = qt_theme.colours(dark)
                    for bg in ("btn", "btn_hover", "press", "card"):
                        assert _contrast(c["danger"], c[bg]) >= 4.5, (key, oled, dark, bg)
    finally:
        qt_theme.set_theme("gold")
    qss = qt_theme.stylesheet(True)
    assert "QPushButton#danger {" in qss and "QPushButton#danger:disabled" in qss


def test_danger_buttons_get_their_style_from_the_model():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_app import application
    from fogscout import uimodel as ui
    from fogscout.app_qt import ui_state
    from fogscout.qt_pages import make_control, show_control
    application()
    root = ui.Frame()
    plain, gone = ui.Button(root, text="Exportieren"), ui.danger(ui.Button(root, text="Verlauf löschen"))
    assert "danger" not in ui_state(plain) and ui_state(gone)["danger"] is True
    for model, name in ((plain, ""), (gone, "danger")):
        w, extra = make_control("button", str(model), lambda *a: None)
        show_control("button", w, extra, ui_state(model))
        assert w.objectName() == name


def test_a_question_that_deletes_says_so_and_keeps_the_data_on_enter(qapp, keep):
    """1.23 (audit, prompt.md): the questions said "OK" and OK was the default, also before deleting – the button
    names the action now, and when data goes it is red and Cancel takes Enter and the focus (Qt makes the focused
    button of a dialog its default – autoDefault – so the focus is what Enter presses)."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.show()
    box = win.message
    win.show_question(("Aufnahme löschen", "x.mkv von der Platte löschen?", True, "Löschen", True))
    assert box.ok.text() == "Löschen" and box.ok.objectName() == "danger"
    assert box.cancel.isDefault() and not box.ok.isDefault() and box.focusWidget() is box.cancel
    box.reject()
    assert posted.get_nowait() == ("answer", False)
    win.show_question(None)
    box.ok.setFocus()
    win.show_question(("Clip löschen", "c.mp4 von der Platte löschen?", True, "Löschen", True), activate=False)
    QTest.keyClick(box.ok, Qt.Key_Return)                   # 1.23.1: DBD in front, focus still on the red button
    assert posted.get_nowait() == ("answer", False)         # … Enter cancels all the same (no autoDefault)
    win.show_question(None)
    win.show_question(("Serverregionen anwenden", "…", True, "Anwenden", False))
    assert box.ok.text() == "Anwenden" and box.ok.objectName() == "primary" and box.focusWidget() is box.ok
    QTest.keyClick(box.ok, Qt.Key_Return)                   # no data goes: Enter = the action
    assert posted.get_nowait() == ("answer", True)
    win.show_question(None)
    win.show_question(("Serverregionen anwenden", "…", True, "Anwenden", False))
    win.show_question(None)
    win.show_question(("Update verfügbar", "…", True, "Installieren", False, "Später", True))      # 1.57.181: by itself
    assert box.testAttribute(Qt.WA_ShowWithoutActivating) and box.cancel.isDefault()
    assert box.focusWidget() is not box.ok                  # not active on Windows: Cancel or nothing, never this one
    QTest.keyClick(box.ok, Qt.Key_Return)                   # Enter meant for something else installs nothing
    assert posted.get_nowait() == ("answer", False)
    win.show_question(None)
    win.show_question(("Hinweis", "Nur zur Info", False))        # a note: "OK", whatever came before
    assert box.ok.text() == "OK" and box.focusWidget() is box.ok
    win.allow_close = True
    win.close()


def test_a_tile_button_ends_in_dots_when_the_tile_is_narrow(qapp, keep):
    """1.23 (audit, seen at 1280 px): the overview tile's "Match-Daten einrichten …" was cut on both sides; it
    ends in "…" now and shows whole when there is room."""
    from PySide6.QtGui import QFontDatabase
    from fogscout.qt_views import ElideButton
    # 1.23.1: with DejaVu Sans (the CI's font) elidedText cut the last character at exactly the size hint
    for family in [f for f in ("DejaVu Sans", "Inter") if f in QFontDatabase.families()]:
        for size in range(10, 18):
            b = keep(ElideButton())
            b.show()
            b.setStyleSheet(f"QPushButton {{ font-family: '{family}'; font-size: {size}px; padding: 6px 14px; }}")
            b.set_full_text("Match-Daten einrichten …")
            b.resize(b.sizeHint())
            assert b.text() == "Match-Daten einrichten …", (family, size, b.text())
    b = keep(ElideButton())
    b.show()
    b.setStyleSheet(qt_theme.stylesheet(True))
    b.set_full_text("Match-Daten einrichten …")
    b.resize(b.sizeHint())
    assert b.text() == "Match-Daten einrichten …"
    assert b.minimumSizeHint().width() < b.sizeHint().width() // 2       # the layout may make it narrow …
    b.resize(90, b.height())
    assert b.text().endswith("…") and b.text() != "Match-Daten einrichten …" and b.text()[0] == "M"   # … cut at the end
    assert b.full_text() == "Match-Daten einrichten …"


def test_a_double_click_or_enter_on_a_row_posts_open_only_where_the_model_has_an_action(qapp, keep):
    """1.23 (audit, prompt.md): double-click / Enter = the row's main action (Aufnahmen, Clips: play) – a table
    without one (statistics) stays as it was."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = []
    t = keep(qt_window.Table(".nb.f9.treeview2", lambda a, arg=None: posted.append((a, arg))))
    cols = [("map", "Map", "w")]
    rows = [("a", 0, "", ["Gas Heaven"], [], False), ("b", 0, "", ["Coal Tower"], [], False)]
    t.resize(300, 200)
    t.show()
    for open_on in (False, True):
        posted.clear()
        t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": True,
                      "open": open_on})
        qapp.processEvents()
        pos = t.visualItemRect(t.topLevelItem(1)).center()
        QTest.mouseDClick(t.viewport(), Qt.LeftButton, Qt.NoModifier, pos)
        QTest.mouseRelease(t.viewport(), Qt.LeftButton, Qt.NoModifier, pos)      # else it stays down for the next test
        opened = [arg for a, arg in posted if a == "act" and arg[1][0] == "open"]
        assert opened == ([(".nb.f9.treeview2", ("open", "b"))] if open_on else []), posted


def test_a_disabled_primary_button_does_not_look_active_and_shows_the_focus(qapp):
    """1.22.3 (audit): the ID rule QPushButton#primary outranked :disabled – a disabled primary button kept the
    accent fill and looked clickable; the focus of an ID-styled button (rowplay) was invisible."""
    from PySide6.QtWidgets import QPushButton
    from PySide6.QtGui import QColor
    for dark in (True, False):
        c = qt_theme.colours(dark)
        qss = qt_theme.stylesheet(dark)
        shots = []
        for enabled in (True, False):
            b = QPushButton("Anwenden")
            b.setObjectName("primary")
            b.setEnabled(enabled)
            b.setStyleSheet(qss)
            b.resize(140, 36)
            shots.append(b.grab().toImage().pixelColor(8, 18))     # the padding, not the text
        on, off = shots
        accent = QColor(c["accent"])
        assert on == accent, (dark, on.name())
        assert off != accent, (dark, off.name())
    qss = qt_theme.stylesheet(True)
    for rule in ("QPushButton#primary:disabled", "QPushButton#primary:pressed", "QPushButton#rowplay:focus",
                 "QPushButton#navsearchbtn:focus"):
        assert rule in qss, rule


def test_home_and_end_stay_on_the_rows_of_the_navigation_that_are_shown(qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    win = qt_window.MainWindow(lambda *_a: None)
    try:
        win.nav_jump(1)
        QTest.keyClick(win.nav, Qt.Key_End)
        assert win.current_key() == win.nav_shown()[-1]
        QTest.keyClick(win.nav, Qt.Key_Home)
        assert win.current_key() == win.nav_shown()[0]
    finally:
        win.allow_close = True
        win.close()


def test_ctrl_and_a_number_opens_the_page_in_that_row_of_the_navigation(qapp):
    """1.17: Ctrl+1 … Ctrl+9 = the n-th row of the navigation – its own order, also out of the setup assistant;
    the rows say their key on hover. 1.57.81: the n-th row it shows (the log has none). FSC-0120: Ctrl+0 = the tenth."""
    from fogscout import qt_window
    win = qt_window.MainWindow(lambda a, arg=None: None)
    try:
        keys = win.nav_shown()
        win._nav_texts()
        assert len(keys) == qt_window.NAV_KEYS and win.nav.item(8).toolTip() == "Strg+9" and win.nav.item(9).toolTip() == "Strg+0"
        from PySide6.QtGui import QShortcut
        ways = {s.key().toString(): s for s in win.findChildren(QShortcut)}
        ways["Ctrl+0"].activated.emit()
        assert win.current_key() == keys[9] == "settings"
        ways["Ctrl+9"].activated.emit()
        assert win.current_key() == keys[8] == "server"
        win.nav_jump(3)
        assert win.current_key() == keys[3]
        win.set_nav_order(["log", "settings"] + [k for k in win.nav_keys() if k not in ("log", "settings")])
        win.nav_jump(0)
        assert win.current_key() == "settings"                  # the log's row is hidden: not counted
        assert "Strg+1" in win.nav.item(1).toolTip() and win.nav.item(0).toolTip() == ""
        win.show_setup(True)
        win.nav_jump(1)
        assert not win._setup_on and win.current_key() == win.nav_shown()[1]
        win.nav_jump(99)                                        # no such row: nothing happens
        win.nav_jump(len(win.nav_shown()))                      # one past the shown rows: nothing either
        assert win.current_key() == win.nav_shown()[1]
    finally:
        win.allow_close = True
        win.close()


def test_the_navigation_shows_every_page_but_the_log_in_groups(qapp, keep):
    """1.57.81: the log has no row in the navigation, it opens from the foot – also in another order and after a drag.
    FSC-0120 (Saru: "server hochnehmen", draft B): the server has its row again and still opens from the settings too; a line parts
    the groups, as long as the order is the built-in one."""
    from PySide6.QtCore import QModelIndex
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1280, 800)
    win.show()
    hidden = lambda: [win.nav.item(r).data(0x0100) for r in range(win.nav.count()) if win.nav.isRowHidden(r)]  # noqa: E731
    assert win.nav_shown() == ["overview", "maps", "overlay", "duel", "timers", "stats", "recordings", "calc", "server", "settings"]
    assert hidden() == ["log"] and len(win.nav_keys()) == 11

    def high():
        qapp.processEvents()
        rows = [win.nav.item(win._nav_row(k)) for k in win.nav_shown()]
        plain = min(win.nav.visualItemRect(i).height() for i in rows)
        assert {win.nav.row_rect(i).height() for i in rows} == {plain}          # the row itself is as high as any other
        return [i.data(0x0100) for i in rows if win.nav.visualItemRect(i).height() > plain]
    groups = list(qt_window.NAV_GROUPS)
    assert high() == groups == ["maps", "stats", "server"]
    assert win.nav.model().moveRow(QModelIndex(), 1, QModelIndex(), 4)          # what a drag does
    assert high() == [] and hidden() == ["log"]
    win.set_nav_order([])
    assert high() == groups
    win.set_nav_order(["server", "settings", "calc"])
    assert hidden() == ["log"] and win.nav_shown()[:3] == ["server", "settings", "calc"] and high() == []
    win.show_page("settings")
    link = win.forms["settings"].tab_links["server"]
    assert link.accessibleName().startswith("Spielserver") and "Server" in link.toolTip()
    win.reveal("settings", "st.links")                      # FSC-0118: a row of "Verbindungen"
    for _i in range(5):
        qapp.processEvents()
        time.sleep(0.03)
    assert link.isVisible()
    link.click()
    assert win.current_key() == "server" and win.nav.currentItem().data(0x0100) == "server"
    win.nav_foot.log_btn.click()
    assert win.current_key() == "log" and win.nav_foot.log_btn.property("on")
    win.show_page("maps")
    assert not win.nav_foot.log_btn.property("on")


def test_the_navigation_fits_a_low_window(qapp, keep):
    """FSC-0120: with a row and three lines more "Einstellungen" slid out of sight in a low window. First the lines move together,
    then the rows, then the lines go – and all come back with the room."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.apply_theme(True, 1.0)
    win.show()
    nav = win.nav

    def at(room):
        """(rows' height, lines' height) with so much room for the list."""
        nav.setMinimumHeight(0)
        nav.setFixedHeight(room + nav.height() - nav.viewport().height())
        for _i in range(3):
            qapp.processEvents()
        rows = [nav.item(win._nav_row(k)) for k in win.nav_shown()]
        assert nav.viewport().height() == room
        assert sum(nav.visualItemRect(i).height() for i in rows) <= room and nav.visualItemRect(rows[-1]).bottom() < room
        return nav.row_rect(rows[0]).height(), nav.gap("maps")
    win.resize(1280, 1000)
    qapp.processEvents()
    plain = nav.row_rect(nav.item(0)).height()
    high, line = 10 * plain, qt_window.NAV_GAP
    assert at(high + 3 * line) == (plain, line)
    assert at(high + 3 * 8) == (plain, 8)
    low, least = (plain - n for n in qt_window.NAV_TIGHT[1:])
    assert at(high) == (low, line)
    assert at(10 * low + 2) == (low, 0)
    assert at(10 * least + 2) == (least, 0)
    assert at(high + 3 * line) == (plain, line)
    win.set_nav_order(["maps"])                             # an order of one's own has no lines: the rows need nothing for them
    assert at(high) == (plain, 0)


def test_the_name_column_is_never_squeezed_below_its_contents(qapp, keep):
    """1.17: statistics › System has 15 columns – in a table narrower than them Qt squeezed the stretching name
    column to "Ba…"; now it keeps its natural width (the table scrolls sideways). FSC-0116: in a wide table the room
    that is left is shared – the name gets two parts, every other column one, none more than SPARE px a part."""
    from fogscout import qt_window
    t = keep(qt_window.Table(".nb.sys", lambda a, arg=None: None))
    cols = [("grp", "Wann/Wo", "w")] + [(f"c{i}", f"Spalte {i}", "e") for i in range(14)]
    rows = [(f"r{i}", 0, "", [name] + ["–"] * 14, [], False)
            for i, name in enumerate(("Badham Preschool I", "Mount Ormond Resort", "Coal Tower"))]
    t.resize(700, 300)
    t.show()
    t.show_state({"columns": cols, "rows": rows, "colours": {}, "selection": [], "selectable": False, "stretch": 0})
    qapp.processEvents()
    need = t.header().fontMetrics().horizontalAdvance("Mount Ormond Resort")
    assert t.columnWidth(0) >= need
    assert t.header().sectionResizeMode(0) == t.header().ResizeMode.Interactive
    # a table whose columns fit (not a wider window: Windows clamps a window to the screen of the CI runner)
    few = keep(qt_window.Table(".nb.few", lambda a, arg=None: None))
    few.resize(700, 300)
    few.show()
    few.show_state({"columns": cols[:3], "rows": [(r[0], 0, "", r[3][:3], [], False) for r in rows], "colours": {},
                    "selection": [], "selectable": False, "stretch": 0})
    qapp.processEvents()
    from fogscout import qt_theme, qt_views
    grown = [few.columnWidth(i) - few._natural[i] for i in range(3)]
    assert few.columnWidth(0) >= need and grown[0] == 2 * grown[1] == 2 * grown[2] > 0
    assert grown[1] <= round(qt_views.SPARE * qt_theme.current_zoom())


def test_the_play_button_of_an_overview_round_shows_only_with_a_recording(qapp, keep):
    """1.17.1: ▶ only on a row whose round has a recording – also while the window was never shown (isVisible() is
    False then: every row kept its ▶); a click on the row posts ov_round, ▶ posts ov_recording."""
    from fogscout import overview
    from fogscout.qt_pages import RoundRowView
    posted = []
    rows = [keep(RoundRowView(lambda a, arg=None: posted.append((a, arg)))) for _i in range(2)]
    rows[0].show_round(overview.RoundRow("Coal Tower", "Nurse", 10.0, None))
    rows[1].show_round(overview.RoundRow("Coal Tower", "Nurse", 20.0, "/r/a.mkv"))
    assert rows[0].play.isHidden() and not rows[1].play.isHidden()
    rows[1].show_round(overview.RoundRow("Dead Sands", "Survivor", 30.0, None))          # refilled without one
    assert rows[1].play.isHidden()
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    ev = QMouseEvent(QMouseEvent.Type.MouseButtonPress, QPointF(5, 5), QPointF(5, 5), Qt.LeftButton, Qt.LeftButton,
                     Qt.NoModifier)
    rows[0].mousePressEvent(ev)
    rows[0].show_round(overview.RoundRow("Coal Tower", "Nurse", 10.0, "/r/b.mkv"))
    rows[0].play.click()
    assert posted == [("ov_round", 10.0), ("ov_recording", 10.0)]


def test_a_hint_works_its_height_out_once_per_width_and_again_for_another_text_or_font(qapp, keep):
    """1.55 (measured: Qt lays a wrapping text out anew for every question – 75 µs for a long hint, asked 1 700
    times while the calculator's page was first shown): the height is kept per width. It must never outlive the
    text or the font it was worked out for."""
    from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
    from fogscout import qt_pages
    host = keep(QWidget())
    lay = QVBoxLayout(host)
    hint = qt_pages.HintLabel()
    lay.addWidget(hint)
    hint.setText("Ein Hinweis, der so lang ist, dass er in einem schmalen Fenster über mehrere Zeilen läuft. " * 3)
    host.resize(500, 400)
    host.show()
    qapp.processEvents()
    fresh = lambda w: QLabel.heightForWidth(hint, min(w, hint._cap()) if hint._capped else w)
    asked = []
    real = QLabel.heightForWidth
    try:
        qt_pages.QLabel.heightForWidth = lambda self, w: asked.append(w) or real(self, w)
        first = hint.heightForWidth(300)
        assert [hint.heightForWidth(300) for _i in range(40)] == [first] * 40 and asked == [300]
    finally:
        qt_pages.QLabel.heightForWidth = real
    assert first == fresh(300) > hint.heightForWidth(480) == fresh(480)        # narrower: more lines
    hint.setText("Kurz.")
    assert hint.heightForWidth(300) == fresh(300) < first                      # another text: at once
    hint.setText("Ein Hinweis, der so lang ist, dass er in einem schmalen Fenster über mehrere Zeilen läuft. " * 3)
    assert hint.heightForWidth(300) == first
    font = hint.font()
    font.setPixelSize(font.pixelSize() * 2 if font.pixelSize() > 0 else 30)
    hint.setFont(font)
    qapp.processEvents()
    assert hint.heightForWidth(300) == fresh(300) > first                      # another font: worked out again
    for w in range(200, 240):                                                  # a window being dragged
        assert hint.heightForWidth(w) == fresh(w)
    assert len(hint._heights) <= 9


def test_a_long_hint_on_its_own_line_wraps_at_a_readable_width_and_shows_every_line(qapp, keep):
    """1.17.1: a hint alone in a column wraps at about HINT_CHARS characters instead of running across the card, its
    height is that of the capped width (the page's layouts ask with the full width – the last lines were cut);
    beside a button in a row it still takes the room."""
    from PySide6.QtWidgets import QHBoxLayout, QPushButton, QVBoxLayout, QWidget
    from fogscout import qt_pages
    text = "Lorem ipsum dolor sit amet, consectetur adipiscing elit. " * 12
    col = keep(QWidget())
    v = QVBoxLayout(col)
    alone = qt_pages.HintLabel()
    alone.setText(text)
    v.addWidget(alone)
    row = QHBoxLayout()
    v.addLayout(row)
    row.addWidget(QPushButton("Ordner wählen …"))
    beside = qt_pages.HintLabel()
    beside.setText("/ein/langer/pfad/zum/aufnahmeordner")
    row.addWidget(beside, 1)
    col.resize(1800, 600)
    col.show()
    qapp.processEvents()
    cap = alone.fontMetrics().averageCharWidth() * qt_pages.HINT_CHARS
    assert alone.width() <= cap < 1800 and alone.maximumWidth() == cap
    assert alone.heightForWidth(1800) == alone.heightForWidth(cap) > alone.fontMetrics().height() * 3
    assert alone.height() >= alone.heightForWidth(cap)                  # every line has room
    assert beside.maximumWidth() > 10000 and beside.width() > cap / 2   # in a row: no cap


def test_page_keys_never_get_in_the_way_of_typing(qapp, keep):
    """1.17.1: Ctrl+1 … Ctrl+9 open pages, but digits typed into the search field or a spin box stay there (no page
    change); no key sequence is bound twice in the window."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QShortcut
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QSpinBox
    from fogscout import qt_pages, qt_window
    # 1.38.30: a question another test left open (MessageBox is application-modal) blocks every window's shortcuts –
    # the test then failed only after tests/test_uimodel.py in a full run
    for w in qapp.topLevelWidgets():
        if isinstance(w, qt_pages.MessageBox) and w.isVisible():
            w.hide()
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.show()
    win.activateWindow()
    qapp.processEvents()
    keys = [k.toString() for s in win.findChildren(QShortcut) for k in s.keys()]
    assert len(keys) == len(set(keys)), sorted(k for k in keys if keys.count(k) > 1)
    start = win.current_key()
    win.focus_search()                                        # 1.26: typing happens in the palette's field
    QTest.keyClicks(win.palette.field, "123")
    assert win.palette.field.text() == "123" and win.current_key() == start
    win.palette.close_palette()
    spin = QSpinBox(win.overview)
    spin.setRange(0, 999)
    spin.show()
    spin.setFocus()
    spin.selectAll()
    QTest.keyClicks(spin, "42")
    assert spin.value() == 42 and win.current_key() == start
    QTest.keyClick(win, Qt.Key_3, Qt.ControlModifier)
    qapp.processEvents()
    assert win.current_key() == win.nav_keys()[2]
    win.allow_close = True
    win.close()


def test_the_navigation_folds_to_its_icons_on_the_arrow_and_shows_obs_and_the_server(qapp, keep):
    """1.57.80 (draft D "Einklappbar"): under the state a row each for OBS and the server, "Log" and an arrow – it
    folds the navigation to its icons (remembered: posts nav_collapse) and opens it again; folded, the rows are
    dots with the words as hover text."""
    from fogscout import qt_window
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    win.resize(1280, 800)
    win.show()
    win.show_status("wait", "Wartet auf das nächste Match")
    win.show_status_rows([("OBS", "nimmt auf", "err"), ("Server", "Frankfurt · 28 ms", "ok")])
    foot = win.nav_foot
    shown = [(n.text(), w.text()) for r, _d, n, w in foot.rows if not r.isHidden()]
    assert shown == [("OBS", "nimmt auf"), ("Server", "Frankfurt · 28 ms")]      # 1.57.92: headings
    assert all(r.isVisible() and w.isVisible() and not d.pixmap().isNull() for r, d, _n, w in foot.rows[:2])
    assert foot.rows[0][2].isVisible()                       # the heading over the state
    win.show_status_rows([("OBS", "OBS nicht erreichbar – bitte den WebSocket-Server einschalten", "warn"),
                          ("Server", "Frankfurt · 28 ms", "ok")])
    long = foot.rows[0]                                      # too long – cut with "…"; 1.57.92: the heading stays
    assert long[2].isVisible() and long[3].text().endswith("…") and "WebSocket" in long[0].toolTip()
    assert long[3].fontMetrics().horizontalAdvance(long[3].text()) <= qt_window.nav_w()
    win.show_status_rows([("OBS", "nimmt auf", "err"), ("Server", "Frankfurt · 28 ms", "ok")])
    assert foot.rows[0][1].pixmap().toImage() != foot.rows[1][1].pixmap().toImage()      # red and green
    assert foot.fold_btn.property("glyph") == "nav_in" and foot.log_btn.isVisible() and not win._nav_compact
    foot.log_btn.click()
    assert win.current_key() == "log"
    foot.fold_btn.click()
    assert win._nav_compact and win._nav_user and posted[-1] == ("nav_collapse", True)
    assert foot.width() == win.nav.width() == qt_window.nav_compact_w() and foot.fold_btn.property("glyph") == "nav_out"
    assert foot.log_btn.isHidden() and all(n.isHidden() and w.isHidden() for _r, _d, n, w in foot.rows[:2])
    assert foot.rows[1][0].toolTip() == "Server: Frankfurt · 28 ms"
    win.resize(1500, 800)                                   # a wide window does not open it again
    qapp.processEvents()
    assert win._nav_compact
    foot.fold_btn.click()
    assert not win._nav_compact and posted[-1] == ("nav_collapse", False) and foot.width() == qt_window.nav_w()
    win.set_nav_collapsed(True)                             # the setting at the start
    assert win._nav_compact and ("nav_collapse", True) != posted[-1]
    win.set_nav_collapsed(False)
    win.resize(900, 700)                                    # too narrow for the names: narrow whatever the choice
    qapp.processEvents()
    assert win._nav_compact and not win._nav_user
    foot.fold_btn.click()
    assert win._nav_compact and posted[-1] == ("nav_collapse", False)
    win.show_status_rows([("OBS", "aus", "off")])           # one row: the other is hidden
    assert foot.rows[0][0].isVisible() and foot.rows[1][0].isHidden()


def test_the_rows_of_obs_and_the_server_say_what_is_on():
    """1.57.80: overview.status_rows – off, recording; 1.57.196: the regions allowed instead of the server's ping."""
    from fogscout import overview
    app = SimpleNamespace(settings={"rec_on": False}, recorder=SimpleNamespace(recording=False))
    rows = overview.status_rows(app, 0.0, True)
    assert rows[0] == ("OBS", "aus", "off") and rows[1][0] == "Server"
    app.settings["rec_on"], app.recorder.recording = True, True
    assert overview.status_rows(app, 0.0, True)[0] == ("OBS", "nimmt auf", "err")


def test_an_upload_that_waits_has_a_row_of_its_own(qapp, keep):
    """Test round 1.65: nothing showed that something still has to go to YouTube."""
    from fogscout import overview, qt_window
    app = SimpleNamespace(settings={"rec_on": False}, recorder=SimpleNamespace(recording=False), _yt_queued=set(), _yt_up=set(),
                          youtube=SimpleNamespace(status="wartet, solange DBD läuft"))
    assert len(overview.status_rows(app, 0.0, True)) == 2
    app._yt_queued = {"a.mkv", "b.mkv"}
    assert overview.status_rows(app, 0.0, True)[2] == ("YouTube", "2 Videos warten", "warn", "wartet, solange DBD läuft")
    app._yt_up = {"a.mkv"}
    assert overview.upload_row(app)[1] == "1 Video wartet"
    app._yt_sent_pct = 40
    assert overview.upload_row(app)[1:3] == ("lädt hoch, 40 %", "ok")
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    win.resize(1280, 800)
    win.show()
    win.show_status_rows(overview.status_rows(app, 0.0, True))
    row = win.nav_foot.rows[2]
    assert row[0].isVisible() and row[3].text() == "lädt hoch, 40 %" and "wartet, solange DBD läuft" in row[0].toolTip()
    win._foot_row_clicked("youtube")                                     # what waits, not the connections (test_uploads_window)
    assert posted[-1] == ("uploads", None)
    app._yt_up = {"a.mkv", "b.mkv"}
    win.show_status_rows(overview.status_rows(app, 0.0, True))
    assert row[0].isHidden()


def test_the_navigation_shows_the_name_and_the_state_on_every_page(qapp, keep):
    """1.24 (phase 2): the program's name above the navigation, and what it does now at its foot – a dot in the
    state's colour and the words (never colour alone); narrow, only the dot with the words as hover text. A click
    or Enter opens the overview. Before, only the overview showed the state."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    win.resize(1280, 800)
    win.show()
    assert win.brand_name.text() == "Fog Scout" and not win.brand_icon.pixmap().isNull()
    win.show_page("log")
    win.show_status("wait", "Wartet auf das nächste Match")
    st = win.status_btn
    assert st.text.text().replace("\n", " ") == "Wartet auf das nächste Match" and not st.dot.pixmap().isNull()
    assert "Übersicht öffnen" in st.toolTip()
    QTest.mouseClick(st, Qt.LeftButton)
    assert win.current_key() == "overview"
    win.show_page("log")
    st.setFocus()
    QTest.keyClick(st, Qt.Key_Return)
    assert win.current_key() == "overview"
    # 1.24.5 (review): two lines at most (the whole text is the tooltip), a problem has its own sign – not only
    # its colour
    long = "Die Erkennung ist abgestürzt – bitte Fog Scout neu starten. " * 3
    win.show_status("err", long.strip())
    assert st.text.text().count("\n") <= 1 and st.text.text().endswith("…") and st._shown[-1] == "warning"
    assert long.strip() in st.toolTip()
    from fogscout import qt_icons, qt_theme                   # 1.24.6: what is drawn, not only what was asked
    colour = qt_theme.dot_colour("err", True)
    ratio = win.devicePixelRatioF() or 1.0
    assert st.dot.pixmap().toImage() == qt_icons.pixmap("warning", colour, qt_theme.ICON["s"], ratio).toImage()
    assert st.dot.pixmap().toImage() != qt_icons.pixmap("record", colour, qt_theme.ICON["s"], ratio).toImage()
    fm, width = st.text.fontMetrics(), qt_window.nav_w() - 58     # 1.24.6: a first word wider than the column (1.24.7: margins 26 + 10)
    win.show_status("err", "Bildschirmaufnahmeverbindungsfehlermeldung fehlgeschlagen: Zugriff verweigert")
    first = st.text.text().split("\n")[0]
    assert first.endswith("…") and fm.horizontalAdvance(first) <= width
    win.show_status("wait", "Wartet auf das nächste Match")
    assert st._shown[-1] == "record"
    win.resize(900, 700)                                    # narrow: icons only
    qapp.processEvents()
    assert win._nav_compact and st.text.isHidden() and not win.brand_name.isVisible()
    assert "Wartet auf das nächste Match" in st.toolTip()
    assert not win.overview.status_line.isHidden()          # 1.24.5: the overview says it in words again
    win.show_model(overview.overview_model(fake_app(), time.time(), is_win=True))     # 1.24.6: and which words
    line = win.overview.status_line
    assert line.text() and "Wartet auf DBD" in line.text() and line.property("state") == ""
    win.resize(1280, 800)
    qapp.processEvents()
    assert win.overview.status_line.isHidden()
    win.allow_close = True
    win.close()


def test_signs_made_before_the_theme_follow_it_and_another_screen_scale(qapp, keep):
    """1.24.5 (review): the overview and the maps page are built before App sets the theme – their drawn signs
    (Zurück, Suche leeren, the rounds' ▶) kept the dark colours in the light mode. apply_theme draws them again
    (qt_common.refresh_glyphs), and so does a change of the screen's pixel ratio (QEvent.DevicePixelRatioChange)."""
    from PySide6.QtCore import QEvent
    from fogscout import qt_common, qt_theme, qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    back = win.maps.p_back
    dark = qt_theme.current_dark()
    try:
        win.apply_theme(True, 1.0)
        assert back._glyph_key[-1][0] is True
        win.apply_theme(False, 1.0)
        assert back._glyph_key[-1][0] is False and win.maps.no_hits_clear._glyph_key[-1][0] is False
        win.show_status("ok", "Coal Tower")
        drawn = win.status_btn._shown
        win.status_btn._shown = ("stale",)                    # what a screen change has to replace
        calls = []                                            # 1.24.6: navigation icons and every glyph too
        real_nav, real_refresh = win._nav_icons, qt_common.refresh_glyphs
        win._nav_icons = lambda: (calls.append("nav"), real_nav())
        qt_common.refresh_glyphs = lambda root: (calls.append("glyphs"), real_refresh(root))
        back._glyph_key = None                                # a sign drawn for another screen
        try:
            type(qapp).sendEvent(win, QEvent(QEvent.DevicePixelRatioChange))
            qapp.processEvents()
        finally:
            qt_common.refresh_glyphs = real_refresh
        assert win.status_btn._shown == drawn and calls == ["nav", "glyphs"] and back._glyph_key is not None
    finally:
        win.apply_theme(dark, 1.0)
        win.allow_close = True
        win.close()


def test_a_model_button_can_be_the_main_action_and_carry_a_drawn_sign(qapp):
    """1.24 (phase 2): ui.primary (accent fill) and ui.glyph (qt_icons sign before the text, instead of Unicode
    signs like ▸ ↻) reach the Qt button; the sign is set again only when it, the mode or the accent changed."""
    from fogscout import uimodel as ui
    from fogscout.app_qt import ui_state
    from fogscout.qt_pages import make_control, show_control
    root = ui.Frame()
    b = ui.glyph(ui.primary(ui.Button(root, text="Auswahl anwenden")), "check")
    st = ui_state(b)
    assert st["primary"] is True and st["glyph"] == "check"
    w, extra = make_control("button", str(b), lambda *a: None)
    show_control("button", w, extra, st)
    assert w.objectName() == "primary" and w.property("glyph") == "check" and not w.icon().isNull()
    key = w._glyph_key
    show_control("button", w, extra, st)
    assert w._glyph_key is key                               # unchanged: not drawn again
    ui.glyph(b, "chevron_down")
    show_control("button", w, extra, ui_state(b))
    assert w.property("glyph") == "chevron_down"
    # 1.24.5: the key is the theme's inputs (qt_theme.look_key), not its palette – another mode still redraws
    from fogscout import qt_theme
    key, dark = w._glyph_key, qt_theme.current_dark()
    try:
        qt_theme.set_dark(not dark)
        show_control("button", w, extra, ui_state(b))
        assert w._glyph_key != key and not w.icon().isNull()
    finally:
        qt_theme.set_dark(dark)


def test_a_model_label_level_reaches_the_qt_property(qapp):
    """1.24.6 (second review): ui.level must end as the Qt property "state" the style sheet colours by – the tests
    only read the model's attribute."""
    from fogscout import uimodel as ui
    from fogscout.app_qt import ui_state
    from fogscout.qt_pages import make_control, show_control
    lab = ui.level(ui.Label(ui.Frame(), text="OBS nicht erreichbar"), "err")
    w, extra = make_control("label", str(lab), lambda *a: None)
    show_control("label", w, extra, ui_state(lab))
    assert w.property("state") == "err"
    ui.level(lab, "")
    show_control("label", w, extra, ui_state(lab))
    assert w.property("state") == ""


def test_every_page_says_what_it_is_for_under_its_title():
    """1.24 (phase 2): one line under each page's title (qt_common.PAGE_SUBTITLES), for all eight pages."""
    from fogscout import qt_window
    from fogscout.qt_common import PAGE_SUBTITLES
    assert set(PAGE_SUBTITLES) == {k for k, _l in qt_window.PAGES}


def test_the_new_signs_are_drawn(qapp):
    """1.24 (phase 2): the signs that replace ↻ ▸ ▾ ✕ ★ ⚑ ⚠ ● ← ↗ draw something at every size."""
    from fogscout import qt_icons
    for name in ("star", "warning", "chevron_left", "chevron_right", "chevron_down", "chevron_up", "rotate", "record", "back",
                 "external", "close", "play", "search"):
        img = qt_icons.pixmap(name, "#ffffff", 20).toImage()
        lit = sum(1 for x in range(img.width()) for y in range(img.height()) if img.pixelColor(x, y).alpha() > 100)
        assert lit > 10, name


def test_the_overview_draws_a_main_action_only_when_the_player_has_to_act():
    """1.24 (phase 2): "Scannen" was always the accent button – a fallback, not the next step. Now: "Stimmt" while a
    doubtful map waits for the player, "Map wählen …" while the automatic detection is off, otherwise none."""
    # 1.24.5: a real "now" – 1000.0 (1970) broke datetime.timestamp() on the Windows runner (OSError 22)
    now = time.time()
    app = fake_app()
    o = overview.overview_model(app, now, True)
    assert o.primary is None and o.actions["scan"][0]                  # the map comes by itself
    app.settings["auto_detect"] = False
    assert overview.overview_model(app, now, True).primary == "choose"
    app = fake_app(current=("coal", 1), source="auto")
    app._unsure = {"shown": True, "label": "Coal Tower", "name": "COAL"}
    assert overview.overview_model(app, now, True).primary == "confirm"


def test_the_overview_fixes_of_the_visual_qa(qapp, keep):
    """1.24.7 (visual QA of phase 2): every fact of „Heute“ gets a tile (five fixed widgets dropped the sixth and
    seventh); two week tiles keep the width of a full row; the tile „Stats-Seite“ has no big "–" and a short
    button; the compass and the status sign sit on the column of the navigation's icons."""
    from PySide6.QtCore import QRect
    from PySide6.QtWidgets import QWidget
    from fogscout import qt_window
    from fogscout.qt_layouts import TileGrid
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.apply_theme(True, 1.0)
    win.resize(1400, 900)
    win.show()
    o = overview.overview_model(fake_app(), time.time(), is_win=True)
    o.today = [overview.Fact(f"T{i}", str(i)) for i in range(7)]
    win.show_model(o)
    qapp.processEvents()
    page = win.overview
    assert sum(not c.isHidden() for c in page.tile_cards) == 7
    setup = overview._setup_fact()
    assert setup.value == "" and setup.action_label == "Einrichten …"
    o.today = [setup]
    win.show_model(o)
    assert page.tiles[0].value.isHidden() and not page.tiles[0].link.isHidden()
    grid = TileGrid(min_width=170, columns=5, stretch=False)
    holder = keep(QWidget())
    holder.setLayout(grid)
    for _i in range(2):
        grid.addWidget(QWidget())
    grid.setGeometry(QRect(0, 0, 1000, 200))
    assert grid.itemAt(0).widget().width() == (1000 - 4 * 12) // 5
    nav_icon_centre = qt_window.NAV_SIGN_X
    brand = win.brand_icon
    assert abs(brand.mapTo(win, brand.rect().center()).x() - nav_icon_centre) <= 1
    dot = win.status_btn.dot
    assert abs(dot.mapTo(win, dot.rect().center()).x() - nav_icon_centre) <= 1


def test_placeholders_grips_and_handles_are_readable_in_every_theme(qapp, keep):
    """1.25 (audit): with `color` in the style sheet Qt drew placeholder text as the text colour at 50 % (3.3:1 in
    light mode) – the sheet now names the dim colour; scroll handles, card grips and map bars use the token `handle`
    (>= 3:1 on page and card, they were 1.1–2.8:1). Every theme, light/dark/OLED and an own colour."""
    from PySide6.QtGui import QPalette
    from fogscout import qt_window
    try:
        for key, custom in [(k, None) for k in qt_theme.THEMES] + [("custom", "#22ccaa")]:
            for dark, oled in ((False, False), (True, False), (True, True)):
                qt_theme.set_theme(key, oled, custom)
                c = qt_theme.colours(dark)
                for bg in (c["bg"], c["card"]):
                    assert qt_theme.contrast(c["handle"], bg) >= qt_theme.HANDLE_CONTRAST, (key, dark, oled)
                    assert qt_theme.contrast(c["dim"], bg) >= 4.5, (key, dark, oled)
        qt_theme.set_theme("gold")
        win = keep(qt_window.MainWindow(lambda a, arg=None: None))
        win.apply_theme(False, 1.0)
        win.show()
        qapp.processEvents()
        from PySide6.QtWidgets import QLabel, QLineEdit
        field = QLineEdit(win)                               # styled by the window's sheet (sets `color`)
        field.setPlaceholderText("x")
        field.ensurePolished()
        got = field.palette().color(QPalette.PlaceholderText)
        assert got.name() == qt_theme.colours(False)["dim"] and got.alpha() == 255
        win.search_keys.ensurePolished()                     # 1.38.55: the search button's "Ctrl+F" sign is dim
        got = win.search_keys.palette().color(QPalette.WindowText)
        # 1.54.1: failed once on Windows (dark dim instead of light, the same commit passed in the re-run and under
        # 3.14) – no window of this test ever had a dark sheet. What it says should it happen again: which sheet
        # the navigation has, whether the application has one, and the application's own colours
        light, darker = qt_theme.colours(False)["dim"], qt_theme.colours(True)["dim"]
        sheet = win._side.styleSheet()
        if got.name() != light:                              # again on Windows 3.14 (1.63.30): said in full, pytest cut it off
            now = [got.name()]
            for step in (qapp.processEvents, lambda: win.search_keys.style().polish(win.search_keys)):
                step()
                now.append(win.search_keys.palette().color(QPalette.WindowText).name())
            others = {(w.property("class"), w.palette().color(QPalette.WindowText).name()) for w in win._side.findChildren(QLabel)}
            new = QLabel("n", win._side)                     # the whole navigation, or this one label?
            new.setProperty("class", "dim")
            new.ensurePolished()
            now += [new.palette().color(QPalette.WindowText).name(), sorted(map(str, others))]
            win._side.setStyleSheet(sheet + " ")             # … and is it over once Qt reads the sheet anew?
            now += [w.palette().color(QPalette.WindowText).name() for w in (win.search_keys, new)]
            pytest.fail(repr([now, light, darker, sheet == win._qss, light in sheet, darker in sheet, len(qapp.styleSheet()),
                              qapp.palette().color(QPalette.WindowText).name(),
                              qapp.palette().color(QPalette.PlaceholderText).name(), len(win.search_keys.styleSheet()),
                              win.search_keys.property("class")]))
    finally:
        qt_theme.set_theme("gold")


def test_the_search_box_is_a_button_with_a_hand_and_the_keyboard(qapp, keep):
    """1.38.55 (Saru: the arrow stayed over the search field and a click opened the big search anyway): the box
    above the navigation is a button – hand cursor, reachable with Tab, Enter/click open the palette once."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QPushButton
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.resize(1100, 800)
    win.show()
    qapp.processEvents()
    assert isinstance(win.search, QPushButton) and win.search.objectName() == "navsearch"
    assert win.search.cursor().shape() == Qt.PointingHandCursor
    assert win.search.focusPolicy() == Qt.TabFocus
    assert win.search.text() == "Suchen …" and win.search_keys.text() == "Strg+F"
    win.search.setFocus()
    QTest.keyClick(win.search, Qt.Key_Space)
    qapp.processEvents()
    opens = [a for a, _arg in (posted.get_nowait() for _i in range(posted.qsize())) if a == "palette_open"]
    assert opens == ["palette_open"] and win.palette.isVisible()


def test_status_signs_are_drawn_glyphs_with_words(qapp, keep):
    """1.25 (audit: ★ ⚑ ▶ were the window's last Unicode symbols): the model's _dbdms_signs columns get a delegate
    that draws the glyphs; the cell keeps its text and says it in words as the tooltip."""
    from fogscout import qt_views
    assert qt_views.sign_words("★  ⚑2  ▶…") == "behalten (nie aufgeräumt) · 2 Marken · wartet auf den YouTube-Upload"
    assert qt_views.sign_words("▶") == "auf YouTube" and qt_views.sign_words("") == ""
    assert qt_views.sign_words("⚑1") == "1 Marke"                        # not "1 Marken"
    t = keep(qt_views.Table("rec", lambda *a: None))
    cols = [("when", "Wann", "w"), ("status", "Status", "w")]
    t.show_state({"columns": cols, "rows": [("a", 0, "", ["heute", "★  ⚑2"], [], True)], "signs": ["status"]})
    assert isinstance(t.itemDelegateForColumn(1), qt_views.SignsDelegate) and t.itemDelegateForColumn(0) is None
    assert t.topLevelItem(0).text(1) == "★  ⚑2"                        # sorting and copying keep the text
    t.resize(300, 200)
    t.show()
    qapp.processEvents()
    assert not t.grab().isNull()                                      # paints without error
    t.show_state({"columns": cols + [("x", "X", "w")], "rows": [("a", 0, "", ["heute", "", ""], [], True)]})
    assert t.itemDelegateForColumn(1) is None                         # a table without signs: plain cells


def test_the_hotkeys_tab_lists_every_hotkey_once_in_groups():
    """1.25: the hotkeys in groups (map, detection, recordings, 1.57.116 timers) – none lost, none twice, the keys
    unchanged."""
    from fogscout import qt_window
    keys = [k for _title, group in qt_window.HOTKEY_GROUPS for k in group]
    assert sorted(keys) == sorted(["toggle_overlay", "next_variant", "scan_now", "prev_map", "next_map", "bigger",
                                   "smaller", "edit_position", "rotate_map", "next_floor", "reject_map", "mark_clip",
                                   "record_toggle", "record_pause",
                                   "timer_1", "timer_2", "timer_3", "timer_4", "timer_clear",
                                   "chase_toggle", "chase_swap", "chase_reset", "streak_win", "streak_loss"])
    spec = str(qt_window.SPECS["settings"])
    [hotkeys] = [groups for key, _title, groups in qt_window.SPECS["settings"][0][1] if key == "st.tab.hotkeys"]
    assert all(spec.count(f"'st.hk.{k}'") == 1 for k in keys) and len([g for g in hotkeys if g[0] == "group"]) >= 4


def test_claudes_answer_is_plain_text_wraps_long_runs_and_keeps_lines(qapp, keep):
    """1.28 (audit F5): an answer from outside is never rendered – "<b>…</b>" and a link show as typed –, a run of
    2000 characters without a space stays inside the card, and an answer of two lines keeps its two lines."""
    from PySide6.QtCore import Qt
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1100, 800)
    win.show()
    win.focus_search()
    qapp.processEvents()
    p = win.palette
    html = "<b>fett</b> <a href='https://example.com'>Link</a>"
    p.show_answer(html, [])
    qapp.processEvents()
    assert p.answer.textFormat() == Qt.PlainText and "<b>fett</b>" in p.answer.text()
    assert p.answer.textInteractionFlags() & Qt.LinksAccessibleByMouse == Qt.NoTextInteraction
    p.show_answer("A" * 2000, [])
    qapp.processEvents()
    assert p.answer.width() <= p.card.width() and p.answer.sizeHint().width() <= p.card.width()
    p.show_answer("Erste Zeile\nZweite Zeile", [])
    qapp.processEvents()
    one = p.answer.fontMetrics().lineSpacing()
    assert "Zweite Zeile" in p.answer.text() and p.answer.heightForWidth(p.answer.width()) >= 2 * one


def test_soft_wrap_breaks_only_runs_without_spaces():
    from fogscout.qt_common import ZWSP, soft_wrap
    assert soft_wrap("kurz und gut") == "kurz und gut"
    long = soft_wrap("x" * 70, run=32)
    assert long.replace(ZWSP, "") == "x" * 70 and long.count(ZWSP) == 2
    assert soft_wrap("") == "" and soft_wrap(None) == ""


def test_one_click_in_the_search_field_opens_the_palette_once(qapp, keep):
    """1.28 (audit F7): the click's FocusIn and MouseButtonPress opened it twice – two palette_open, the App filled
    the pages twice."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    posted = queue.Queue()
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.put((a, arg))))
    win.resize(1100, 800)
    win.show()
    qapp.processEvents()
    QTest.mouseClick(win.search, Qt.LeftButton)
    for _i in range(5):
        qapp.processEvents()
    got = [posted.get_nowait()[0] for _i in range(posted.qsize())]
    assert got.count("palette_open") == 1 and win.palette.isVisible()


def test_the_palette_keeps_the_keyboard_and_gives_the_focus_back(qapp, keep):
    """1.28 (audit F14): Shift+Tab stays in the field (the focus never goes behind the dark), Esc gives the focus
    back to the widget that had it; field, list, card and rows have names a screen reader reads."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import palette, qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1100, 800)
    win.show()
    qapp.processEvents()
    before = win.nav                                          # the navigation had the keyboard
    win.activateWindow()
    before.setFocus(Qt.OtherFocusReason)
    qapp.processEvents()
    _front(win)
    assert qapp.focusWidget() is before
    win.focus_search()
    qapp.processEvents()
    p = win.palette
    _front(win)
    assert p.field.hasFocus()
    QTest.keyClick(p.field, Qt.Key_Backtab, Qt.ShiftModifier)
    qapp.processEvents()
    _front(win)
    assert p.field.hasFocus() and p.isVisible()
    QTest.keyClick(p.field, Qt.Key_Escape)
    qapp.processEvents()
    _front(win)
    assert not p.isVisible() and qapp.focusWidget() is before
    assert p.field.accessibleName() and p.rows.accessibleName() and p.card.accessibleName()
    win.palette_entries([palette.Entry("page", "p:stats", "Statistik", "Seite")])
    win.focus_search()
    p.field.setText("stat")
    rows = [p.rows.item(i) for i in range(p.rows.count()) if p.rows.item(i).flags() & Qt.ItemIsSelectable]
    assert rows and rows[0].data(Qt.DisplayRole) == "Statistik · Seite"
    assert rows[0].data(Qt.AccessibleTextRole) == "Statistik · Seite"
    p.close_palette()


def test_the_features_card_lines_its_switches_up_in_equal_columns(qapp, keep):
    """1.28.3 (user: "nicht alles sauber in einer Reihe"): the boxes of „Funktionen“ sit in columns of one width,
    the rows start at the same x – before, each box was as wide as its text (FlowRow)."""
    from fogscout import overview, qt_pages
    page = keep(qt_pages.OverviewPage(lambda a, arg=None: None))
    names = ["Automatische Erkennung", "Aufnahmen mit OBS", "Lobby-Meldung", "Spielserver anzeigen",
             "Systemwerte im Spiel", "„Heute“ im Spiel", "Musik im Spiel", "Spotify „Als nächstes“", "YouTube-Upload"]
    page._show_switches([overview.Switch(key=f"k{i}", label=t, on=True, state="an") for i, t in enumerate(names)])
    page.switch_card.setVisible(True)
    page.resize(900, 600)
    page.show()
    for _i in range(5):
        qapp.processEvents()
    items = [w.parentWidget() for w in page.switches[:len(names)]]
    widths = {it.width() for it in items}
    assert len(widths) == 1                                              # one column width
    xs = sorted({it.x() for it in items})
    rows = {}
    for it in items:
        rows.setdefault(it.y(), []).append(it.x())
    assert len(rows) > 1 and all(sorted(r) == xs[:len(r)] for r in rows.values())   # every row on the same columns


def test_a_long_message_is_never_cut_off_at_the_bottom(qapp, keep):
    """1.29 (offscreen screenshot of the OBS quality steps): adjustSize measured the wrapped text for a wider line
    than MessageBox.WIDTH leaves it – the last line of a long text fell under the buttons. The box is as tall as its
    layout needs for its width, so the text gets the height it needs."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.show()
    box = win.message
    text = "\n".join("• " + "Voreinstellung: P5: Langsam (gute Qualität), Tuning: Hohe Qualität, Mehrfachdurchlauf"
                     for _ in range(14))
    win.show_question(("Aufnahmequalität", text, True))
    qapp.processEvents()
    assert box.isVisible()
    assert box.height() >= box.layout().totalHeightForWidth(box.width())
    assert box.text.height() >= box.text.heightForWidth(box.text.width())
    box.cancel.click()


def test_long_explanations_wait_behind_a_fold_that_the_search_opens(qapp, keep):
    """1.29.1 (user: "unübersichtlich"): the long explanations of the settings (OBS, Spotify, YouTube,
    Claude, match data, farming) are shut behind "Erklärung" – one click opens them, and the search still finds and
    opens one (reveal goes through the fold like through a tab)."""
    from PySide6.QtWidgets import QPushButton
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.show()
    page = win.forms["settings"]
    page.show_states({"st.more.farm_text": {"text": "Farming ist …", "visible": True}})       # an empty one is not there
    for key in ("st.more.rec_text", "st.more.sp_text", "st.more.yt_text", "st.more.cl_text",
                "st.more.off_text", "st.more.farm_text"):
        w = page.controls[key][1]
        assert qt_window._folds_of(w), key
        assert qt_window._reachable(w, page), key                       # the search may go there
    w = page.controls["st.more.yt_text"][1]
    body = qt_window._folds_of(w)[0]
    assert not body.isVisibleTo(body.parentWidget())
    btn = next(b for b in page.findChildren(QPushButton, "fold") if b.__dict__.get("_dbdms_fold") is body)
    assert btn.property("glyph") == "chevron_down"
    win.reveal("settings", "st.more.yt_text")
    qapp.processEvents()
    qt_window._open_tabs(w)                                             # what the delayed reveal does
    assert body.isVisibleTo(body.parentWidget()) and btn.property("glyph") == "chevron_up"
    btn.click()
    assert not body.isVisibleTo(body.parentWidget())


def test_a_tile_with_a_target_is_clickable_and_lights_its_card(qapp, keep):
    """1.38.53 (user: "auf Rounds 8 heute klicken soll es mir diese zeigen"): a FactBox whose fact has ``open`` posts
    ("tile_open", key) on a click or Enter, takes the Tab focus and marks its card (QSS [link="true"]: border on
    hover); without ``open`` a click posts nothing and the card is no link."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QVBoxLayout
    from fogscout import qt_views
    from fogscout.qt_common import _card
    got = []
    card = keep(_card())
    box = qt_views.FactBox(post=lambda a, arg=None: got.append((a, arg)))
    QVBoxLayout(card).addWidget(box)
    card.show()
    box.show_fact(overview.Fact("Runden", "8", "8× Killer", open="day:last:all"))
    assert card.property("link") == "true" and box.focusPolicy() == Qt.TabFocus and box.toolTip()
    QTest.mouseClick(box, Qt.LeftButton)
    QTest.keyClick(box, Qt.Key_Return)
    assert got == [("tile_open", "day:last:all")] * 2
    box.show_fact(overview.Fact("Runden", "8"))
    QTest.mouseClick(box, Qt.LeftButton)
    assert len(got) == 2 and card.property("link") == "false" and box.focusPolicy() == Qt.NoFocus


def test_statistics_tiles_with_a_target_post_their_click(qapp, keep):
    """1.38.54: the statistics' key figure tiles (TilesView) pass the window's post to their FactBox – a tile with
    ``open`` posts ("tile_open", key), one without stays a plain display."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import dashboard, qt_views
    got = []
    view = keep(qt_views.TilesView(post=lambda a, arg=None: got.append((a, arg))))
    view.show()
    view.show_state({"data": [dashboard.Tile("Längste Runde", "25:00", open="rounds:1.0"), dashboard.Tile("BP-Stand", "1 Mio.")]})
    (_c1, first), (_c2, second) = view._tiles
    QTest.mouseClick(first, Qt.LeftButton)
    QTest.mouseClick(second, Qt.LeftButton)
    assert got == [("tile_open", "rounds:1.0")]


def test_the_overview_shows_the_big_line_the_three_columns_and_switches(qapp, keep):
    """1.57.76 (user picked the drafts B and C): without a map the big line says what the game does; "Betrieb" shows
    one column per Op, its button posts the Op's action; the functions are on / off switches; the day's numbers wait
    below a fold."""
    from fogscout import qt_overlay, qt_pages
    posted = queue.Queue()
    page = keep(qt_pages.OverviewPage(lambda a, arg=None: posted.put((a, arg))))
    o = overview.Overview(headline="In der Lobby", map_line="Killer-Suche")
    o.ops = [overview.Op("Erkennung", "bereit", "ok", (("Fenster", "3440 × 1440"),)),
             overview.Op("Aufnahme", "aus", "off", (), "rec_setup", "Aufnahmen einrichten …"),
             overview.Op("PC und Verbindung", "heiss", "err", (("FPS", "96"), ("Server", "Frankfurt · 28 ms")),
                         "tile_open", "Aufnahmen öffnen", "page:recordings")]
    o.switches = [overview.Switch("detect", "Automatische Erkennung", True, level="ok", state="aktiv")]
    page.update_page(o)
    assert page.map_name.text() == "In der Lobby" and page.map_title.isHidden()
    assert not page.ops_card.isHidden() and len(page.op_views) == 3
    first, second, third = page.op_views
    assert (first["title"].text(), first["state"].text(), first["state"].property("state")) == ("Erkennung", "bereit", "ok")
    assert first["button"].isHidden() and first["rows"][0][1].text() == "3440 × 1440" and first["rows"][1][0].isHidden()
    second["button"].click()
    third["button"].click()
    assert [posted.get_nowait(), posted.get_nowait()] == [("rec_setup", None), ("tile_open", "page:recordings")]
    assert third["state"].property("state") == "err"
    box = page.switches[0]
    assert isinstance(box.box, qt_overlay.SwitchButton) and box.isChecked() and box.text() == "Automatische Erkennung"
    box.click()
    assert posted.get_nowait() == ("switch", ("detect", False))
    assert not hasattr(page, "more_body") and not page.today_note.isHidden()     # 1.57.92: no fold – always open
    o.map_label = o.headline = "Coal Tower"
    page.update_page(o)
    assert page.map_name.text() == "Coal Tower" and not page.map_title.isHidden()


def test_the_overview_draws_charts_of_the_last_weeks_and_hides_the_ones_without_data(qapp):
    """1.57.92 (user: "Bau verschiedene Diagramme ein"): overview.Charts → four cards (when, maps, roles, kills);
    a card without data is not shown, one role alone or one killer round is no chart."""
    import queue
    from fogscout import dashboard, overview, qt_pages
    page = qt_pages.OverviewPage(queue.Queue().put)
    o = overview.Overview()
    page.update_page(o)
    assert all(c.isHidden() for c in (page.times_card, page.maps_card, page.roles_card, page.kills_card))
    grid = dashboard.Grid(rows=["Montag"], columns=["18–21"], cells={("Montag", "18–21"): (3.0, 3)}, top=3.0,
                          count=True, legend="3 Runden", n=3)
    o.charts = overview.Charts(times=grid, maps=[("Kohlelager", 3, "")], maps_max=3,
                               roles=[("Killer", 2, ""), ("Survivor", 1, "")], roles_max=2,
                               kills=[(4, "26.11.", "a"), (2, "27.11.", "b")])
    page.update_page(o)
    assert not any(c.isHidden() for c in (page.times_card, page.maps_card, page.roles_card, page.kills_card))
    o.charts = overview.Charts(maps=[("Kohlelager", 1, "")], roles=[("Killer", 1, "")], kills=[(4, "27.11.", "a")])
    page.update_page(o)
    assert not page.maps_card.isHidden()
    assert page.times_card.isHidden() and page.roles_card.isHidden() and page.kills_card.isHidden()


def test_the_foot_of_the_navigation_is_a_list_of_three_entries_with_a_small_heading(qapp):
    """1.57.92 (user on the foot of the side bar: "gefällt mir nicht", then picked draft C "Liste mit Beschriftung"):
    the state, OBS and the server are three entries – the dot on the icons' column, a small heading, the words on a
    line of their own; a long state is cut (tooltip: all of it); folded, only the dots."""
    from fogscout import qt_window
    foot = qt_window.NavFoot(lambda: None, lambda: None)
    foot.show_rows([("OBS", "bereit", "ok"), ("Server", "Frankfurt · 28 ms", "ok")], False, False, True)
    row, dot, name, words = foot.rows[0]
    assert (name.text(), words.text()) == ("OBS", "bereit") and name.property("class") == "navlab"
    assert not name.isHidden() and not words.isHidden() and not dot.pixmap().isNull()
    assert foot.rows[1][3].text() == "Frankfurt · 28 ms" and foot.rows[1][2].text() == "Server"   # whole: own line
    foot.show_rows([("OBS", "OBS nicht erreichbar – bitte den WebSocket-Server einschalten", "warn")], False, False,
                   True)
    assert words.text().endswith("…") and "WebSocket" in row.toolTip() and not name.isHidden()
    assert words.fontMetrics().horizontalAdvance(words.text()) <= qt_window.nav_w()
    foot.show_rows([("OBS", "bereit", "ok")], True, True, True)
    assert name.isHidden() and words.isHidden() and foot.log_btn.isHidden() and foot.rows[1][0].isHidden()
    foot.show_rows([], False, False, True)
    assert foot.rows_box.isHidden()
    st = qt_window.NavStatus(lambda: None)                   # the state: the same form, heading "Status"
    st.show_state("#4fd06a", "Im Match: Coal Tower", False)
    assert st.label.text() == "Status" and not st.label.isHidden() and st.text.text() == "Im Match: Coal Tower"
    assert st.layout().contentsMargins().left() == foot._lay.contentsMargins().left()      # one column of signs
    st.show_state("#4fd06a", "Im Match: Coal Tower", True)
    assert st.label.isHidden() and st.text.isHidden()


def test_the_cards_of_the_settings_stand_in_two_columns_in_a_wide_window(qapp, keep):
    """1.57.93 (user, on the settings in a wide window: "ich mag es nicht das es nicht ausgefüllt wird und soviel
    schwarz bleibt"): a CardColumn with a row width shows its cards in two columns once two fit – the first cards
    left, the rest right, about equally high, each at most the row width; narrow, one column as before. The order
    stays one list: a card dragged into the other column lands in it, and the order is posted."""
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout
    from fogscout import qt_pages
    orders = []
    col = keep(qt_pages.CardColumn(orders.append, row_w=400))
    for name, h in (("a", 200), ("b", 100), ("c", 100), ("d", 60)):
        card = QFrame()
        card.setFixedHeight(h)
        head = QHBoxLayout()
        QVBoxLayout(card).addLayout(head)
        col.add(name, card, head)
    by = dict(col.cards)
    side = lambda n: "right" if by[n].parentWidget() is col._cols[1][0] else "left"     # noqa: E731
    col.resize(500, 600)
    col.show()
    qapp.processEvents()
    assert not col.two and {side(n) for n in "abcd"} == {"left"} and col._cols[1][0].isHidden()
    col.resize(812, 600)
    qapp.processEvents()
    assert col.two and [side(n) for n in "abcd"] == ["left", "right", "right", "right"]      # 212 beside 296
    assert col.ids() == ["a", "b", "c", "d"] and col.maximumWidth() == 812
    assert by["a"].width() <= 400 and by["b"].x() == 0 and col._cols[1][0].x() >= by["a"].width()
    col.begin(by["a"])                                         # "a" to the foot of the right column
    col.drag_to(col.mapToGlobal(QPoint(col.width() - 20, col.height() - 2)))
    col.end()
    assert col.ids() == ["b", "c", "d", "a"] and orders == [["b", "c", "d", "a"]]
    assert side("a") == "right" and side("b") == "left"
    col.apply(["a", "b", "c", "d"])                            # a saved order: the same list, split anew
    assert [side(n) for n in "abcd"] == ["left", "right", "right", "right"]
    col.resize(500, 600)
    qapp.processEvents()
    assert not col.two and {side(n) for n in "abcd"} == {"left"}
    plain = keep(qt_pages.CardColumn())                        # other pages: one column, however wide
    plain.resize(2000, 300)
    assert not plain.two and plain.maximumWidth() > 5000


def test_a_place_of_a_build_opens_a_list_with_a_search(qapp, keep):
    """1.57.96 (review of the calculator: up to 87 perks only to be scrolled through): a click on a place opens a
    popup – a search field over the entries; typing narrows them, Enter takes the first shown, and the page hears
    of it as of any choice (``activated``)."""
    from fogscout import qt_pages
    combo = keep(qt_pages.SlotCombo("Perk 1"))
    combo.addItems(["—", "Botany Knowledge", "Prove Thyself", "Resilience", "Hex: Ruin"])
    picked = []
    combo.activated.connect(picked.append)
    combo.show()
    combo.showPopup()
    picker = combo.picker
    assert isinstance(picker, qt_pages.SlotPicker) and picker.shown() == [combo.itemText(i) for i in range(5)]
    picker.search.setText("PROVE")
    assert picker.shown() == ["Prove Thyself"] and picker.list.currentItem().text() == "Prove Thyself"
    picker.search.setText("e i")                               # every word, anywhere in the name
    assert picker.shown() == ["Resilience", "Hex: Ruin"]
    assert picker.list.currentItem().text() == "Resilience"
    picker.search.setText("zzz")
    assert picker.shown() == []
    picker.take()                                              # nothing shown: nothing is taken
    assert picked == [] and combo.currentIndex() == 0
    picker.search.setText("ruin")
    picker.take()
    assert picked == [4] and combo.currentText() == "Hex: Ruin" and not combo.empty()
    combo.showPopup()                                          # again: the chosen entry is the current one
    assert combo.picker.list.currentItem().text() == "Hex: Ruin"
    combo.picker.take(combo.picker.list.item(0))               # "—": the place is empty again
    assert picked == [4, 0] and combo.empty()


def test_the_foot_entries_lead_to_their_page_and_the_log_marks_its_button(qapp, keep):
    """1.57.96: a click on "OBS" at the foot of the navigation asks for the OBS connection in the settings, one on
    "Server" opens the server page (FSC-0120: a row of its own again); the log has none and marks its button."""
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from fogscout import qt_window
    posted = []
    win = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    win.resize(1280, 800)
    win.show()
    win.show_status_rows([("OBS", "bereit", "ok"), ("Server", "Frankfurt · 28 ms", "ok")])

    def click(row):
        e = QMouseEvent(QEvent.MouseButtonRelease, QPointF(4, 4), QPointF(4, 4), Qt.LeftButton, Qt.NoButton,
                        Qt.NoModifier)
        win.nav_foot.eventFilter(row, e)
    click(win.nav_foot.rows[0][0])
    assert ("rec_setup_obs", None) in posted
    click(win.nav_foot.rows[1][0])
    assert win.stack.currentWidget() is win._page("server")
    assert win.nav.currentItem() is win.nav.item(win._nav_row("server")) and not win.nav.currentItem().isHidden()
    win.show_page("log")
    assert win.nav_foot.log_btn.property("on") is True
    win.show_page("maps")
    assert not win.nav_foot.log_btn.property("on")


def test_the_setup_assistant_put_aside_can_be_continued(qapp, keep):
    """1.57.96 (user: "wenn man beim Einrichtungsassistent den Tab wechselt, kommt man nicht mehr zurück"): leaving
    the assistant through the navigation only puts it aside – "Einrichtung fortsetzen" above the navigation brings
    it back at the step it was on; finished or skipped, the button is gone."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1280, 800)
    win.show()
    assert win.setup_btn.isHidden()
    win.show_setup(True)
    assert win.stack.currentWidget() is win.setup and win.setup_btn.isHidden()       # on display: no button
    win.setup.go(3)
    win.show_page("maps")                                      # away through the navigation
    assert win.stack.currentWidget() is not win.setup and not win.setup_btn.isHidden()
    assert win.setup_btn.text() == "Einrichtung fortsetzen"
    win.setup_btn.click()
    assert win.stack.currentWidget() is win.setup and win.setup.steps.currentIndex() == 3
    assert win.setup_btn.isHidden()
    win.show_setup(False, done=True)                           # finished or skipped
    assert win.setup_btn.isHidden()
    win.show_page("stats")
    assert win.setup_btn.isHidden()
    win.show_setup(True)                                       # "Einrichtung starten" again: from the first step
    assert win.setup.steps.currentIndex() == 0


@pytest.mark.parametrize("code", i18n.CODES)
def test_the_setup_says_that_the_overview_switches_the_scope_too(code):
    """FSC-0138: it named only the row of the settings; the same switch stands on top of the overview."""
    from fogscout import qt_pages
    said = [item[1] for item in dict(qt_pages.SETUP)["Umfang"] if item[0] == "note"]
    i18n.set_language(code)
    try:
        assert len(said) == 1 and i18n._("Übersicht").lower() in i18n._(said[0]).lower() and i18n._("Umfang") in i18n._(said[0])
    finally:
        i18n.set_language("de")


def test_the_setup_assistant_lists_its_steps_and_ticks_the_seen_ones(qapp, keep):
    """1.57.98 (user chose "B"): beside the steps a list of all of them – a click jumps there, a step once seen gets a
    tick (also when left by a jump), the optional ones stand below "Optional"; a resume keeps the ticks, a new run
    of the assistant starts without."""
    from fogscout import qt_pages, qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1280, 800)
    win.show()
    win.show_setup(True)
    page = win.setup
    assert [r.text() for r in page.rows] == [t for t, _items in qt_pages.SETUP]
    assert [r.optional for r in page.rows] == [t in qt_pages.SETUP_OPTIONAL for t, _items in qt_pages.SETUP]
    assert all(t in [s for s, _i in qt_pages.SETUP] for t in qt_pages.SETUP_OPTIONAL)
    assert page.rows[0].isChecked() and page.rows[0].done and not page.rows[1].done
    assert page.bar.value() == 1 and page.seen_label.text() == "1 von 6 angesehen"
    page.rows[4].click()                                       # jump straight to "Start und Meldungen"
    assert page.steps.currentIndex() == 4 and page.rows[4].isChecked() and not page.rows[0].isChecked()
    assert [r.done for r in page.rows] == [True, False, False, False, True, False]
    page.next.click()
    assert page.steps.currentIndex() == 5 and page.bar.value() == 3
    win.show_page("maps")
    win.setup_btn.click()                                      # resumed: the ticks stay
    assert page.steps.currentIndex() == 5 and page.bar.value() == 3
    win.show_setup(False, done=True)
    win.show_setup(True)                                       # a new run: only the first step seen
    assert page.steps.currentIndex() == 0 and page.bar.value() == 1
    assert [r.done for r in page.rows] == [True] + [False] * 5



def test_maps_can_be_marked_as_favourites_and_tiles_share_the_width(qapp, keep):
    """1.57.103 (user picked draft B): the star in the detail pane or the right click marks a map; the chip
    "Favoriten" shows only those (none yet: a line says how); a realm from the choice box; the tiles of a full row
    share the width instead of leaving it empty on the right."""
    from fogscout import qt_maps, qt_window
    posted = []
    page = keep(qt_window.MapsPage(lambda a, arg=None: posted.append((a, arg))))
    items = _grid_items(3, 7)
    page.resize(1300, 760)
    page.show()
    page.show_maps(items, None, {}, [], {}, "classic", favs=set())
    page.pick(qt_maps.FAVS)
    assert page.visible_tiles() == [] and page.no_hits.isVisible() and "Favoriten" in page.no_hits_text.text()
    assert page.no_hits_clear.isHidden()
    page.show_maps(items, None, {}, [], {}, "classic", favs={"m2_3", "m0_1"})
    assert [t.key for t in page.visible_tiles()] == [("m0_1", 1), ("m2_3", 1)] and page.no_hits.isHidden()
    assert page.realms.item(1).text() == "Favoriten\t2"
    page.open_big(("m0_1", 1))
    page.show_preview(("m0_1", 1, "Map", "Realm 0", None, ""))
    assert page.p_fav.isChecked()
    page.p_fav.click()
    assert posted[-1] == ("map_action", ("fav", ("m0_1", 1)))
    page.close_big()
    page.realm_pick.setCurrentIndex(page.realm_pick.findData("Realm 2"))
    page.realm_pick.activated.emit(page.realm_pick.currentIndex())
    assert {t.key[0] for t in page.visible_tiles()} == {f"m2_{i}" for i in range(7)}
    assert page.realms.currentRow() < 0
    qapp.processEvents()
    row = [t for t in page.visible_tiles() if t.geometry().y() == page.visible_tiles()[0].geometry().y()]
    span = row[-1].geometry().right() - row[0].geometry().left()
    assert len(row) >= 5 and span >= page.grid_scroll.viewport().width() - 40     # the row is filled
    assert all(t.width() >= qt_maps.TILE_W for t in row)


def test_the_region_tiles_show_the_ping_and_post_a_click(qapp):
    """1.57.197: a tile per region – name, ping ("…" while a measurement runs without a value); the state only
    as tooltip; green = active, grey = blocked, outlined = picked (user: "unklar was erlaubt ist
    und was gesperrt"). A click on a tile or a continent's name posts its id, the tile itself changes only with the
    next state. Another order keeps the same tiles."""
    from fogscout.qt_views import RegionCards
    posted = []
    w = RegionCards("k", lambda a, arg=None: posted.append((a, arg)))
    data = [{"id": "g:Europa", "title": "Europa", "check": "part", "rows": [
        {"id": "r:a", "name": "A", "check": True, "ms": 79, "busy": False, "best": True, "state": "erlaubt",
         "active": True, "sign": "check"},
        {"id": "r:b", "name": "B", "check": False, "ms": 135, "busy": False, "best": False, "state": "wird gesperrt",
         "active": True},
        {"id": "r:c", "name": "C", "check": False, "ms": None, "busy": True, "best": False, "state": "gesperrt",
         "sign": "lock"}]}]
    w.resize(900, 300)
    w.show()
    w.show_state({"data": data, "dark": True})
    title, grid, tiles = w._groups["g:Europa"]
    a, b, c = tiles["r:a"], tiles["r:b"], tiles["r:c"]
    assert title.text() == "Europa" and b.toolTip() == "wird gesperrt"
    assert a.isChecked() and not b.isChecked() and a.ms.text() == "79 ms" and c.ms.text() == "…"
    assert [t.sign.sign for t in (a, b, c)] == ["check", "", "lock"]        # 1.57.198 (user: unclear what is on)
    assert [t.property("on") for t in (a, b, c)] == ["active", "active", ""]
    assert a.accessibleName() == "A, 79 ms, erlaubt, schnellste"
    b.click()
    assert posted[-1] == ("act", ("k", "r:b")) and not b.isChecked()
    title.click()
    assert posted[-1] == ("act", ("k", "g:Europa"))
    turned = [dict(data[0], rows=[dict(data[0]["rows"][1], check=True, name="B" * 60)] + data[0]["rows"][::2])]
    w.show_state({"data": turned})
    assert list(tiles) == ["r:b", "r:a", "r:c"] and tiles["r:b"] is b and b.isChecked()
    assert grid.count() == 3 and grid.min_width >= b.full_width()          # the longest name is never cut
    w.grab()



def test_a_search_hit_among_an_elements_own_settings_is_shown(qapp, keep):
    """1.57.106 (draft "D"): the element's own settings sat behind "Mehr Einstellungen" – the search found them (also
    in the tab of another element) and going there opened the fold. 1.57.157: no fold any more – the search still
    finds them and going there shows the setting."""
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.resize(1500, 900)
    win.show()
    qapp.processEvents()
    win.show_states("overlay", {"ov.map_size_reset": {"text": "Eigene Grösse zurücksetzen", "visible": True,
                                                       "enabled": True}})
    win.show_page("overlay")
    win.update_search_index()
    ed = win.forms["overlay"].editor
    hit = next(e for e in win._found if e.startswith("Eigene Grösse"))
    win.go_to_found(hit)
    qapp.processEvents()
    assert win.forms["overlay"].controls["ov.map_size_reset"][1].isVisibleTo(ed)


def test_the_window_of_its_own_draws_every_element_where_it_was_placed(qapp, keep):
    """1.57.160 (user: "separates Fenster anzeigen, wo dann alle Overlays reinkommen"): the elements' pictures are
    drawn where they lie in the rectangle they were placed in, with their opacity, on black; an unchanged key
    draws nothing anew; closing it by hand tells the app, closing it from the app does not."""
    from PIL import Image
    from fogscout.qt_overlay import StageWindow
    told = []
    win = keep(StageWindow(on_close=lambda: told.append("close"), on_changed=lambda: told.append("moved")))
    win.resize(400, 300)
    win.show()
    qapp.processEvents()
    w, h = win.device_size()
    assert (w, h) == (round(400 * win.devicePixelRatioF()), round(300 * win.devicePixelRatioF()))
    red, green = Image.new("RGBA", (40, 30), (255, 0, 0, 255)), Image.new("RGB", (20, 20), (0, 255, 0))
    origin = (-30000, -30000)
    els = [(red, (-30000 + 10, -30000 + 20), 1.0), (green, (-30000 + 100, -30000 + 50), 0.5),
           (None, (0, 0), 1.0), (red, (-30000, -30000), 0.0)]                 # no picture / faded out: not drawn
    assert win.set_elements(els, origin, key=("a",)) is True
    assert win.shown_items() == [(10, 20, 40, 30, 1.0), (100, 50, 20, 20, 0.5)]
    assert win.set_elements(els, origin, key=("a",)) is False                 # the same: nothing drawn anew
    qapp.processEvents()
    r = win.devicePixelRatioF()
    shot = win.grab().toImage()
    px = lambda x, y: shot.pixelColor(round(x / r * shot.devicePixelRatio()), round(y / r * shot.devicePixelRatio()))  # noqa: E731
    assert (px(20, 30).red(), px(20, 30).green()) == (255, 0)                 # the first element
    assert px(105, 55).green() in range(120, 136) and px(105, 55).red() == 0  # half-opaque green on black
    assert (px(300, 200).red(), px(300, 200).green(), px(300, 200).blue()) == (0, 0, 0)
    # "Optimier das ganze": with the size all elements take, they are drawn in the middle, as big as the window allows
    assert win.fit() == 1.0
    assert win.set_elements([(red, (0, 0), 1.0)], (0, 0), key=("b",), size=(40, 30)) is True
    f = win.fit()
    assert abs(f - min(w * win.FILL / 40, h * win.FILL / 30)) < 1e-6 and f > 1
    qapp.processEvents()
    shot = win.grab().toImage()
    assert (px(w / 2, h / 2).red(), px(w / 2, h / 2).green()) == (255, 0)     # the one element fills the middle
    assert px(w / 2, 2).red() == 0 and px(w / 2, h - 3).red() == 0            # a rim stays free
    assert win.set_elements([(red, (0, 0), 1.0)], (0, 0), key=("b",), size=(40, 30)) is False
    text = win.geometry_b64()
    assert text and win.restore_b64(text) and not win.restore_b64("") and not win.restore_b64("%%%")
    assert "moved" in told and "close" not in told
    win.close()
    assert told.count("close") == 1                                           # by hand: back to the game
    other = keep(StageWindow(on_close=lambda: told.append("close")))
    other.closing_from_app = True
    other.close()
    assert told.count("close") == 1
