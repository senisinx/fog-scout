"""FSC-0081 (M2a): what the window shows of "Minimal / Alles" – with "Minimal" no way leads to what is hidden, nothing hidden
is built, filled or counted, and after "Alles" everything is as it was."""
import json
import os
import re
import sys
import time
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import test_scope  # noqa: E402
import test_settings_page  # noqa: E402
import test_uimodel  # noqa: E402
from fogscout import overview, scope, settingspec, settingstate  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402

qapp, keep = test_settings_page.qapp, test_settings_page.keep
app_root = test_uimodel.app_root
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOWN = ["overview", "maps", "settings"]


def _pages(region=False):
    return [k for k in scope.HIDDEN_PAGES if not (region and k == scope.SERVER)]


def _minimal(win, on=True, region=False):
    win.set_scope(on, _pages(region) if on else (), settingspec.gone(on, region))


@pytest.fixture
def win(qapp, keep):
    from fogscout import qt_window
    posted = []
    w = keep(qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg))))
    w.posted = posted
    w.resize(1200, 800)
    w.show()
    return w


def _ctrl(win, n):
    from PySide6.QtGui import QShortcut
    for s in win.findChildren(QShortcut):
        if s.key().toString() == f"Ctrl+{n}":
            s.activated.emit()
            return True
    return False


# ------------------------------------------------------------------ ways
def test_the_navigation_has_three_pages_and_their_keys(win):
    _minimal(win)
    assert win.nav_shown() == SHOWN
    for n, page in enumerate(SHOWN, 1):
        assert _ctrl(win, n) and win.current_key() == page
        assert f"{n}" in win.nav.item(win._nav_row(page)).toolTip()
    for n in range(4, 10):
        _ctrl(win, n)
        assert win.current_key() == "settings"
    assert not win.nav.groups                                   # no lines between three pages
    _minimal(win, region=True)
    assert win.nav_shown() == [*SHOWN[:2], *[k for k in win.nav_shown() if k not in SHOWN], "settings"]
    _minimal(win, False)
    assert len(win.nav_shown()) > 8 and win.nav.groups


def test_an_order_made_in_minimal_keeps_the_hidden_pages_in_theirs(win):
    _minimal(win, False)
    before = [k for k in win.nav_keys() if k in scope.HIDDEN_PAGES]
    _minimal(win)
    win.set_nav_order(["settings", "maps"] + [k for k in win.nav_keys() if k not in SHOWN])
    assert win.nav_shown().index("settings") < win.nav_shown().index("maps")
    _minimal(win, False)
    assert [k for k in win.nav_keys() if k in scope.HIDDEN_PAGES] == before


def test_every_way_ends_on_a_page_that_is_there(win, qapp):
    from PySide6.QtTest import QTest
    from fogscout import qt_window
    _minimal(win)
    for page, _name in qt_window.PAGES:
        win.posted.clear()
        win.show_page("overview")
        assert win.show_page(page) is (page not in scope.HIDDEN_PAGES)
        assert win.current_key() in SHOWN + ["help", "log"] and page not in win.gone or ("page_gone", page) in win.posted
        win.reveal(page, "nothing")
        win.open_tab(page, "nothing")
        assert win.current_key() not in win.gone
    for page in scope.HIDDEN_PAGES:
        assert page in {k for k, _n in qt_window.PAGES}
    # … and a row that is not there leads to the row that brings it back
    form = win.forms["settings"]
    for key in ("st.more.rec_on", "st.more.youtube", "st.more.official"):
        win.show_page("overview")
        win.reveal("settings", key)
        for _i in range(200):                                      # the jump comes a moment later
            if form.areas.tabs.currentWidget() is form.areas.bodies["st.tab.general"]:
                break
            QTest.qWait(20)
        assert win.current_key() == "settings" and form.areas.tabs.currentWidget() is form.areas.bodies["st.tab.general"], key
    win.reveal("settings", "st.lang")
    assert form.areas.leads_to("st.dark") and not form.areas.leads_to("st.more.rec_on") and not form.areas.leads_to("st.tab.rec")


def test_back_and_forward_pass_over_hidden_pages_and_an_open_one_gives_way(win, qapp):
    _minimal(win, False)
    for page in ("maps", "recordings", "settings", "stats"):
        win.show_page(page)
    _minimal(win)
    assert win.current_key() == "overview"
    seen = []
    while win.back_btn.isEnabled() and len(seen) < 20:
        win.back_btn.click()
        qapp.processEvents()
        seen.append(win.current_key())
    assert seen and set(seen) <= set(SHOWN)
    while win.forward_btn.isEnabled() and len(seen) < 40:
        win.forward_btn.click()
        qapp.processEvents()
        seen.append(win.current_key())
    assert set(seen) <= set(SHOWN) and len(seen) < 40


def test_nothing_hidden_is_built_until_it_is_there(win):
    _minimal(win)
    while win.build_next():
        pass
    win.build_all()
    assert set(dict.keys(win.forms)) == {"settings"} and win.host("rec.preview") is None
    _minimal(win, False)
    assert "overlay" in win.pending_pages()
    win.build_all()
    assert {"settings", "overlay"} <= set(dict.keys(win.forms))


# ------------------------------------------------------------------ the settings
def test_every_row_of_the_settings_is_either_there_or_hidden():
    every = {settingspec.row_id(it) for _a, it in settingspec.rows(settingspec.PAGE)}
    for region in (False, True):
        gone = settingspec.gone(True, region)
        assert {r for r in gone if not r.startswith("st.hk.")} <= every and gone < every | gone
        assert not gone & settingspec.MAP_ROWS and "st.scope" not in gone
        assert (scope.SERVER in gone) is not region
    assert settingspec.gone(False) == settingspec.MAP_ROWS < every


@pytest.mark.parametrize("region", [False, True])
def test_the_settings_show_what_is_there_and_no_empty_area(win, region):
    form = win.forms["settings"]
    areas = form.areas
    _minimal(win, region=region)
    win.show_page("settings")
    there = [areas.tabs.tabText(i) for i in range(areas.tabs.count()) if areas.tabs.isTabVisible(i)]
    assert there == ["Karte im Spiel", "Allgemein", "Erkennung", "Meldungen"] + ["Verbindungen"] * region + ["Hotkeys", "Über"]
    gone = settingspec.gone(True, region)
    for rid, row in areas.rows.items():
        assert row.gone is (rid in gone)
    for body in areas.bodies.values():
        assert body.gone or any(not r.gone for r in body.rows())
    _minimal(win, False)
    assert "Karte im Spiel" not in [areas.tabs.tabText(i) for i in range(areas.tabs.count()) if areas.tabs.isTabVisible(i)]


def test_what_is_hidden_is_not_counted():
    gone = settingspec.gone(True)
    keys = dict.fromkeys(DEFAULTS["hotkeys"], "")
    hidden = sorted(k for k in scope.HIDDEN_HOTKEYS if k in keys)[:2]
    keys.update({"toggle_overlay": "F7", hidden[0]: "F8", hidden[1]: "F8"})
    full, less = settingstate.hotkey_facts(keys), settingstate.hotkey_facts(keys, gone)
    assert full["used"] == 3 and full["double"] == 1
    assert less["used"] == 1 and less["double"] == 0 and less["total"] < full["total"]
    app = SimpleNamespace(settings={**json.loads(json.dumps(DEFAULTS)), "hotkeys": {**DEFAULTS["hotkeys"], "toggle_overlay": "F7", hidden[0]: "F8"}})
    assert {c.id for c in settingstate.changes(app, {})} == {"st.hk.toggle_overlay", "st.hk." + hidden[0]}
    assert {c.id for c in settingstate.changes(app, {}, gone)} == {"st.hk.toggle_overlay"}


# ------------------------------------------------------------------ the overview
def test_the_overview_counts_no_round_for_what_it_does_not_show(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        asked = []                                              # (an error alone would only stand in the log)

        def no(*a, **k):
            asked.append(1)
            raise AssertionError("asked for something hidden")
        for name in ("today", "week", "days", "charts", "last_rounds", "system", "ops"):
            monkeypatch.setattr(overview, name, no)
        for name in ("_joined", "_rec_index", "_tiles_prewarm"):
            monkeypatch.setattr(app, name, no)
        app.qt.show()                                           # hidden it would not be filled at all
        o = overview.overview_model(app, time.time(), True)
        assert [s.key for s in o.switches] == ["map", "timer", "detect"] and not o.ops and not o.rounds and o.discover is None
        app._qt_refresh(force=True)
        app._settings_facts({})
        while not app.__dict__.get("_warm_rests"):              # the warm-up to its end
            app._qt_warm()
        assert set(dict.keys(app.qt.forms)) == {"settings", "log"}
        app.qt.show_page("settings")
        app._qt_refresh(force=True)
        assert overview.status_rows(app, time.time(), True) == [] and not asked
        monkeypatch.undo()
    finally:
        app.quit()


def test_the_warm_up_goes_on_when_everything_is_there_again(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        while not app.__dict__.get("_warm_rests"):
            app._qt_warm()
        later = []
        monkeypatch.setattr(app.root, "after", lambda ms, fn=None, *a: later.append(fn))
        assert app.set_scope("all") == app.DONE
        assert app._qt_warm in later and app.qt.pending_pages()
        for _ in range(200):
            app._qt_warm()
        assert not app.qt.pending_pages() and app.qt.nav_shown() != SHOWN
    finally:
        app.quit()


def test_the_switches_are_those_of_the_overlay_page(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    now = lambda: {s.key: s.on for s in overview.switches(app)}                          # noqa: E731
    o = app.settings["overlay"]
    try:
        assert now() == {"map": True, "timer": True, "detect": True}
        for key, var, there in (("map", app.show_map_var, lambda: o["show_map"]), ("timer", app.timer_show_var, lambda: o["show_timer"]),
                                ("detect", app.auto_var, lambda: app.settings["auto_detect"])):
            app.quick_switch(key, False)
            assert now()[key] is False and var.get() is False and there() is False, key
            app.quick_switch(key, True)
            assert now()[key] is True and var.get() is True and there() is True, key
        app.timer_show_var.set(False)                                # the box of the overlay page
        app._overlay_flags_changed()
        assert now()["timer"] is False
        app._el_show_switch("text", False)                            # "Infos" as a whole off
        app.quick_switch("timer", True)
        assert now()["timer"] is True and o["show_info"] is True and o["show_timer"] is True
        for key in ("rec", "sysinfo", "today", "media", "inputs"):
            app.quick_switch(key, True)
        assert app.settings["sysinfo"] == "off" and not o["show_today"]
    finally:
        app.quit()


def test_the_area_of_the_map_sets_the_map_whatever_is_picked(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        o = app.settings["overlay"]
        for picked in ("media", "map"):
            app._el_sel = picked if hasattr(app, "_el_sel") else None
            app.map_opacity_var.set(55 if picked == "media" else 70)
            app._set_opacity("map", float(app.map_opacity_var.get()))
            assert round(o["opacity"] * 100) == (55 if picked == "media" else 70)
        size = app._sel_range("loadouts")[2]
        height = o["height"]
        app._set_size("loadouts", size + 10)
        assert o["height"] == height and round(app._sel_range("loadouts")[2]) == round(size + 10)
        app._minimal_follow()
        assert app.minimal_loadouts_size.get() == round(size + 10) and app.map_opacity_var.get() == 70
        apart, with_loadouts = app._map_frames
        assert not apart.winfo_manager() and not with_loadouts.winfo_manager()
        o["map_screen"] = "2"
        app.minimal_loadouts_var.set(True)
        app._minimal_loadouts_changed()
        assert apart.winfo_manager() and with_loadouts.winfo_manager() and app.worker.loadouts_wanted
        app.minimal_loadouts_var.set(False)
        app._minimal_loadouts_changed()
        assert not with_loadouts.winfo_manager() and not app.worker.loadouts_wanted
    finally:
        app.quit()


def test_the_row_changes_the_scope_and_says_when_it_waits(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(tour_state="done"))
    try:
        assert app.qt.nav_shown() != SHOWN and app.scope_var.get() == "Alles" and not app.tray.minimal
        rebuilt = []
        monkeypatch.setattr(app.tray, "update_menu", lambda: rebuilt.append(app.tray.minimal))
        app.qt.show_page("stats")
        app.scope_var.set("Minimal")
        app._scope_picked()
        assert app.qt.nav_shown() == SHOWN and app.qt.current_key() == "overview" and rebuilt == [True]
        assert app.scope_note.get() == ""
        app.qt.hide()                                           # in the tray nothing is filled, the pages follow all the same
        assert app.set_scope("all") == app.DONE and app.qt.nav_shown() != SHOWN
        assert app.set_scope("minimal") == app.DONE and app.qt.nav_shown() == SHOWN
        app.round.start_t, app.round.end_t = time.time() - 60, None
        monkeypatch.setattr(app, "set_scope", lambda mode: app.FAILED)
        app.scope_var.set("Alles")
        app._scope_picked()
        assert app.scope_note.get().startswith("Der Umfang konnte nicht") and app.scope_var.get() == "Minimal"
        monkeypatch.undo()
    finally:
        app.quit()


def test_a_way_to_a_hidden_page_is_answered_at_the_foot(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        app._qt_event("page_gone", "stats")
        app._qt_refresh(force=True)
        assert "Statistik" in app._gone_note[1] and "„Alles“" in app._gone_note[1]
        assert "Statistik" in app.qt.status_btn.toolTip() + app.qt.status_btn.accessibleName() + " ".join(
            w.text() for w in app.qt.status_btn.findChildren(type(app.qt.overview.subtitle)))
        app._gone_note = (0.0, app._gone_note[1])
        app._qt_refresh(force=True)
        # broken detection is said there, with "Minimal" too
        from fogscout.status import State
        monkeypatch.setattr(app, "_user_state", lambda: State("err", "Bild nicht lesbar"))
        app._qt_refresh(force=True)
        assert "Bild nicht lesbar" in " ".join(w.text() for w in app.qt.status_btn.findChildren(type(app.qt.overview.subtitle)))
        monkeypatch.undo()
    finally:
        app.quit()


def test_the_connections_are_there_while_a_region_is_set(app_root, monkeypatch):
    from fogscout import regions
    code = regions.REGIONS[0][0]
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        assert "server" not in app.qt.nav_shown()
        app.settings.data["regions_selected"] = [code]
        app._qt_refresh(force=True)
        assert app.qt.page_there("server") and not app.qt.forms["settings"].areas.rows[scope.SERVER].gone
        assert app.qt.show_page("server") and app.qt.current_key() == "server"
        app.settings.data["regions_selected"] = []
        app._qt_refresh(force=True)
        assert app.qt.current_key() == "server"                       # not taken away while it is open
        app.qt.show_page("overview")
        app._qt_refresh(force=True)
        assert not app.qt.page_there("server")
    finally:
        app.quit()


def test_the_words_of_the_pages_name_nothing_that_is_not_there(win):
    maps, page = win.maps, win.overview
    before = maps.p_note_head.text(), maps.p_note.toolTip(), page.subtitle.text(), page.switch_title.text()
    _minimal(win)
    assert "Timer" not in maps.p_note_head.text() and "Spiel" not in maps.p_note.toolTip() and "Runden" not in page.subtitle.text()
    assert page.switch_title.text() == "Im Spiel"
    assert all(w.isHidden() for w in (page.today_box, page.sys_card, page.last_card))
    _minimal(win, False)
    assert (maps.p_note_head.text(), maps.p_note.toolTip(), page.subtitle.text(), page.switch_title.text()) == before


def test_the_picture_of_the_map_is_made_larger_where_it_is_shown_larger(app_root, monkeypatch):
    from PIL import Image
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        full = Image.new("RGBA", (2000, 1000))
        assert app._thumb_of(full).size == (960, 480)
        assert app.set_scope("all") == app.DONE
        assert app._thumb_of(full).size == (480, 240)
    finally:
        app.quit()


def test_the_way_back_stands_first_in_its_area():
    """Found without scrolling, with either scope."""
    first = next(item for area, item in settingspec.rows(settingspec.SPEC) if area == "st.tab.general")
    assert settingspec.row_id(first) == "st.scope" and not {"st.scope"} & (settingspec.gone(True) | settingspec.gone(False))


# ------------------------------------------------------------------ pictures of the page
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_large_picture_fits_at_every_size_of_the_window(win, qapp, zoom):
    """Beside the words or above them, whole, and never larger than the page."""
    from PIL import Image
    from fogscout import qt_theme
    old = qt_theme.current_dark(), qt_theme.current_zoom()
    try:
        win.apply_theme(True, zoom)
        _minimal(win)
        page = win.overview
        for shape in ((800, 800), (960, 540), (500, 900)):
            o = overview.Overview(headline="Midwich Elementary School", thumb_rev=1,
                                  switches=[overview.Switch(k, k, True) for k in ("map", "timer", "detect")])
            page._thumb_pic = Image.new("RGB", shape)
            sizes = ((560, 480), (900, 700), (1280, 720), (1366, 768), (1920, 1080), (1708, 1389), (3440, 1440))
            for w, h in sizes + sizes[::-1]:                    # larger and smaller again
                win.setMinimumSize(0, 0)
                win.resize(round(w * (zoom if w < 900 else 1)), h)
                page._show_switches(o.switches)
                page._thumb_h = 0
                for _ in range(4):
                    page._fit_map()
                    qapp.processEvents()
                card, pic = page.map_card.rect(), page.thumb.geometry()
                assert card.contains(pic) and pic.width() >= 120, (shape, w, h)
                assert page.scroll.horizontalScrollBar().maximum() == 0, (shape, w, h)
                ratio = page.thumb.pixmap().deviceIndependentSize()
                assert abs(ratio.width() / ratio.height() - shape[0] / shape[1]) < 0.03
        _minimal(win, False)
        assert page.thumb.width() == page.thumb.height() and page.switch_card.parentWidget() is not page.map_card
    finally:
        qt_theme.set_dark(*old)


def test_the_texts_for_the_scope_are_in_every_language():
    from fogscout import i18n
    src = open(os.path.join(ROOT, "fogscout", "app_minimal.py"), encoding="utf-8").read()
    words = set(re.findall(r'\bN?_\("([^"]+)"', src))
    assert len(words) > 10
    for lang in ("en", "it", "ru", "zh", "ja", "ko"):
        table = i18n.table(lang) if hasattr(i18n, "table") else __import__(f"fogscout.i18n_{lang}", fromlist=["x"])
        table = table if isinstance(table, dict) else next(v for v in vars(table).values() if isinstance(v, dict) and len(v) > 500)
        assert not [w for w in words if w not in table], lang
