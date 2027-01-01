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
def _switch(page):
    from PySide6.QtWidgets import QPushButton
    return page.scope_switch.seg.findChildren(QPushButton)


def test_the_first_page_changes_the_scope_with_one_click(app_root, monkeypatch):
    """The user: "a switch right on the first page" – there and back, and what it waits for stands below the title."""
    app = test_scope._app(app_root, monkeypatch, test_scope._usual())
    try:
        app.qt.show()
        app.qt.show_page("overview")
        app._qt_refresh(force=True)
        page = app.qt.overview
        small, full = _switch(page)
        assert full.isChecked() and not small.isChecked() and page.scope_note.isHidden()

        def click(b):
            b.click()
            for _i in range(3):
                app._poll()
            app._qt_refresh(force=True)
        click(small)
        assert app._minimal() and small.isChecked() and app.qt.nav_shown() == SHOWN and app.qt.current_key() == "overview"
        click(full)
        assert not app._minimal() and full.isChecked() and "stats" in app.qt.nav_shown()
        monkeypatch.setattr(app, "_scope_busy", lambda: ("round",))
        click(small)
        assert not app._minimal() and small.isChecked() and page.scope_note.isVisible() and "sobald" in page.scope_note.text()
        click(full)                                             # taken back
        assert full.isChecked() and page.scope_note.isHidden()
    finally:
        app.quit()


@pytest.mark.parametrize("lang", ["de", "en", "it", "ru", "zh", "ja", "ko"])
def test_the_switch_has_its_room_in_every_window(qapp, keep, lang):
    from PySide6.QtCore import QPoint, QRect
    from fogscout import i18n, qt_theme, qt_window
    old = qt_theme.current_dark(), qt_theme.current_zoom()
    i18n.set_language(lang)
    w = None
    try:
        for zoom in (1.0, 1.5):
            w = keep(qt_window.MainWindow(lambda a, arg=None: None))
            w.apply_theme(True, zoom)
            w.show()
            w.overview.update_page(overview.Overview(scope="all", scope_note=i18n._("Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.")))
            for size in ((round(560 * zoom), round(480 * zoom)), (1708, 1389)):
                w.resize(*size)
                for _i in range(5):
                    qapp.processEvents()
                page = w.overview
                place = lambda x: QRect(x.mapTo(page, QPoint(0, 0)), x.size())                                      # noqa: E731
                seg, title = place(page.scope_switch.seg), place(page.subtitle)
                for b in _switch(page):
                    assert b.width() >= b.sizeHint().width() and b.text()
                assert page.rect().contains(seg) and not seg.intersects(title), (zoom, size, seg, title)
                assert seg.bottom() < place(page.scope_note).top() <= place(page.scope_note).bottom() < place(page.map_card).top()
                words = page.scope_note.words
                assert words.height() >= words.heightForWidth(words.width()) and not page.scope_note.sign.pixmap().isNull()
                assert page.scope_note.width() >= page.map_card.width() - 1                  # as wide as the cards below it
                if size[0] > 1500:
                    assert seg.left() > title.left() + 300 and seg.right() > page.width() - 80                     # at the right end
    finally:
        if w is not None:
            w.apply_theme(*old)
        i18n.set_language("de")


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


# ------------------------------------------------------------------ search, introduction, help, news, setup
def _turn(app, n=6):
    from PySide6.QtWidgets import QApplication
    for _ in range(n):
        app._poll()
        QApplication.processEvents()
        app._qt_refresh(force=True)
        QApplication.processEvents()


def _seen(app, key):
    """The control of the settings comes on display (its area opens a moment later)."""
    until = time.monotonic() + 5
    w = app.qt.forms["settings"].controls[key][1]
    while not w.isVisibleTo(app.qt) and time.monotonic() < until:
        _turn(app, 1)
        time.sleep(0.01)
    return w.isVisibleTo(app.qt)


def _search(app, query):
    """What the search lists for ``query``."""
    from fogscout import palette
    app._qt_event("palette_open")
    return palette.rank(query, [e.prepare() for e in app.qt._palette_entries], app.settings.get("palette_recent") or [])


def _set_by_user(app) -> str:
    """The settings but for the window's place, which the window saves by itself a moment after it was shown."""
    return json.dumps({k: v for k, v in app.settings.data.items() if k != "qt_geometry"}, sort_keys=True, default=str)


def test_the_search_finds_what_is_there_and_says_where_the_rest_went(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    q = app.qt
    asked = []
    monkeypatch.setattr(overview, "last_rounds", lambda *a, **k: asked.append(a) or [])
    try:
        hits = _search(app, "Statistik")
        assert [(e.kind, e.title) for e in hits] == [("only", "Statistik")] and "Umfang" in hits[0].sub
        assert set(dict.keys(q.forms)) <= {"settings", "log"}                        # reading the pages built none of the hidden ones
        for word, title in (("Spotify", "Verbindungen"), ("Aufnahme starten", "Aufnahme starten"), ("Systemwerte", "Overlay"),
                            ("Lobby gefunden", "Lobby gefunden"), ("Rechner", "Rechner")):
            hits = _search(app, word)
            assert hits and {e.kind for e in hits} == {"only"} and hits[0].title == title and len(hits) <= 3, (word, hits)
        for word in ("Deckkraft", "Hotkeys", "Midwich", "Schriftgrösse", "Maps", "Einstellungen"):
            hits = _search(app, word)
            assert hits and "only" not in {e.kind for e in hits}, word               # what is there goes first, alone
        hits = _search(app, "Loadouts")
        assert hits[0].kind == "setting" and "Loadouts der Mitspieler" in [e.title for e in hits] and "only" not in {e.kind for e in hits}
        q.show_page("overview")
        app._palette_event("palette_pick", (hits[0].id, False))
        _turn(app)
        assert q.current_key() == "settings" and _seen(app, "mp.loadouts")
        assert not {e.kind for e in _search(app, "")} & {"only", "round"} and not asked       # no round is looked up for it
        before = _set_by_user(app)
        q.show_page("overview")
        shown = []
        monkeypatch.setattr(q, "reveal", lambda page, key: shown.append((page, key)))
        app._palette_event("palette_pick", ("o:Statistik", False))
        assert shown == [("settings", "st.scope")] and q.current_key() == "settings"
        assert _set_by_user(app) == before and app._minimal()
        assert app.set_scope("all") == app.DONE
        hits = _search(app, "Statistik")
        assert ("page", "Statistik") in {(e.kind, e.title) for e in hits} and "only" not in {e.kind for e in q._palette_entries} and asked
    finally:
        app.quit()


@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("language", ["de", "ru", "ja"])
def test_both_lines_of_a_hit_and_the_keys_below_are_whole(win, qapp, zoom, language):
    from PySide6.QtGui import QFontMetrics

    from fogscout import i18n, qt_theme
    from fogscout.palette import Entry
    old, spoken = (qt_theme.current_dark(), qt_theme.current_zoom()), i18n.current()
    i18n.set_language(language)
    try:
        win.apply_theme(True, zoom)
        box = win.palette
        win.resize(560, 480)
        win.show()
        box.open([Entry("only", "o:x", i18n._("Statistik"), i18n._("Umstellen unter Einstellungen → Allgemein → Umfang."), action="scope")],
                 text=i18n._("Statistik"))
        qapp.processEvents()
        assert box.rows.count() == 2 and not box.rows.verticalScrollBar().isVisible()
        high = QFontMetrics(box.rows.font()).height()
        assert high >= 15 * zoom
        assert box.rows.sizeHintForRow(1) - 8 >= 2 * high - 4, (box.rows.sizeHintForRow(1), high)
        assert box.hint.height() >= box.hint.heightForWidth(box.hint.width())
        box.open([Entry(kind, f"{kind}:{i}", "Map", "Map") for kind in ("page", "setting", "map") for i in range(4)], text="Map")
        win.resize(560, 420)
        qapp.processEvents()
        assert box.rows.verticalScrollBar().isVisible() and not box.rows.horizontalScrollBar().isVisible()
        assert box.rows.visualItemRect(box.rows.item(1)).width() == box.rows.viewport().width()
        assert box.card.rect().contains(box.hint.geometry()) and box.rows.geometry().bottom() < box.hint.geometry().top()
        box.close_palette()
    finally:
        i18n.set_language(spoken)
        win.apply_theme(*old)


def test_an_entry_picked_after_the_scope_changed_does_not_run(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(rec_folder="", tour_state="done"))
    q = app.qt
    try:
        app._qt_event("palette_open")
        found = next(e.id for e in q._palette_entries if e.kind == "setting" and e.title == "Lobby gefunden")
        assert app.set_scope("minimal") == app.DONE
        ran, shown = [], []
        for name in ("record_toggle", "mark_clip", "_palette_ask_fixed", "_show_round", "_help_open"):
            monkeypatch.setattr(app, name, lambda *a, name=name: ran.append(name))
        monkeypatch.setattr(q, "reveal", lambda page, key: shown.append(key))
        from fogscout import palette
        late = [("action", "record", None), ("action", "clip", None), ("action", "claude_week", None), ("action", "tour.stats", None),
                ("page", "page", "stats"), ("round", "round", 1.0), ("setting", "found", app._palette_by_id[found].arg)]
        for kind, action, arg in late:
            shown.clear()
            app._palette_run(palette.Entry(kind, "x", "x", action=action, arg=arg), False)
            assert shown == ["st.scope"] and not ran, action
    finally:
        app.quit()


def test_the_field_of_the_settings_says_it_too(win, qapp):
    page = win._form("settings").areas
    _minimal(win)
    win.show_page("settings")
    page.find.setText("spotify")
    qapp.processEvents()
    assert "Verbindungen" in page.empty.text() and "„Alles“" in page.empty.text()
    page.find.setText("qqqqq")
    qapp.processEvents()
    assert page.empty.text() == "Nichts gefunden."
    _minimal(win, False)
    page.find.setText("spotify")
    qapp.processEvents()
    assert page.empty.isHidden()


@pytest.mark.parametrize("size", [(1708, 1389), (560, 480)])
def test_the_introduction_shows_only_what_is_there(app_root, monkeypatch, size):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal", tour_state="done", ui_motion="off"))
    q = app.qt
    try:
        q.show()
        q.resize(*size)
        _turn(app)
        from fogscout import tour
        for chapter, want in (("intro", ["welcome", "overview", "maps", "search", "end_minimal"]), ("overview", ["map", "switches"]),
                              ("maps", ["find", "style"])):
            assert app._tour_start(chapter)
            seen = []
            while q.tour.running():
                _turn(app)
                station = q.tour.walk.station
                seen.append(station.id.split(".")[1])
                assert not station.page or q.page_there(station.page)
                assert q.tour.place.hole is not None or not station.counted, station.id
                if not q.tour.walk.go(0) and len(seen) >= q.tour.walk.total:
                    q.tour.end()
                    break
                q.tour.go(1)
            assert seen == want
        assert "Match-Daten" not in tour.chapter("intro").stations[-1].text and "Handbuch" in tour.chapter("intro").stations[-1].text
        app._help_open("tour.stats")
        assert not q.tour.running()
    finally:
        app.quit()


def test_help_offers_only_what_is_there(win, qapp):
    from fogscout import tour
    _minimal(win)
    win._help_clicked()
    rows = win._help.rows
    assert "match" not in rows and {k for k in rows if k.startswith("tour.")} == {"tour.overview", "tour.maps", "tour.settings", "tour.log"}
    assert rows["scope"].accessibleName() == "Umfang" and "Loadouts" in rows["scope"].accessibleDescription()
    win._help.close()
    _minimal(win, False)
    win._help_clicked()
    rows = win._help.rows
    assert "match" in rows and "scope" not in rows and len([k for k in rows if k.startswith("tour.")]) == len([c for c in tour.CHAPTERS if c.page])
    win._help.close()


def test_the_line_of_the_help_leads_to_the_row(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    try:
        app.qt.show()
        app._qt_event("help", "scope")
        _turn(app)
        assert app.qt.current_key() == "settings" and _seen(app, "st.scope")
    finally:
        app.quit()


def test_the_news_keep_every_tile_and_the_buttons_of_what_is_there(win, qapp):
    from PySide6.QtWidgets import QLabel, QPushButton
    from fogscout import whatsnew
    tiles = [whatsnew.Tile(place, f"Titel {place}", "Ein Satz.") for place in whatsnew.PLACES]
    for minimal, region in ((True, False), (True, True), (False, False)):
        _minimal(win, minimal, region)
        there = []
        for tile in tiles:
            box = win.news._tile(tile, 1.0)
            words = [w.text() for w in box.findChildren(QLabel)]
            assert tile.title in words and tile.text in words
            button = box.findChildren(QPushButton)
            assert bool(button) is not ("Nur bei „Alles“" in words)
            there += [tile.place] if button else []
        assert there == (["maps", "server", "settings"] if region else ["maps", "settings"] if minimal else list(whatsnew.PLACES))


def test_news_answered_after_the_change_lead_to_the_row(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="minimal"))
    shown = []
    try:
        for name in ("_match_guide_open", "_guide_open"):
            monkeypatch.setattr(app, name, lambda *a: pytest.fail("opened"))
        monkeypatch.setattr(app.qt, "reveal", lambda page, key: shown.append(key))
        for place in ("match", "obs", "rec", "stats"):
            app._news_go(place)
        assert shown == ["st.scope"] * 4
        app._news_go("maps")
        assert app.qt.current_key() == "maps"
        app._news_go("")
        assert app.qt.current_key() == "maps"
    finally:
        app.quit()


def test_the_setup_asks_and_shows_the_steps_of_the_answer(app_root, monkeypatch):
    app = test_scope._app(app_root, monkeypatch, test_scope._usual(scope="", tour_state="done"))
    q = app.qt
    try:
        app.settings.data["welcome_seen"] = False               # the first start (test_scope's program had its own)
        app.scope_choice_var.set(app._scope_chosen())
        q.show()
        q.show_setup(True)
        _turn(app)
        s = q.setup
        s.next.click()
        _turn(app)
        cards = [s.pages[1].controls[k][1] for k in ("st.scope_minimal", "st.scope_all")]
        assert [c.text() for c in cards] == ["Minimal", "Alles"] and not any(c.isChecked() for c in cards)
        assert s.where.text() == "Schritt 2 von 6" and s.rows[5].isVisibleTo(s)
        unsaid = s.pages[1].controls["st.scope_open"][1]
        assert "„Alles“" in unsaid.text() and unsaid.isVisibleTo(s)
        until = time.monotonic() + 20
        while s.wants_map() and time.monotonic() < until:       # a real map, read in a thread
            _turn(app, 1)
            time.sleep(0.02)
        assert all(c.pic is not None and c.pic is app._preview_sample() for c in s.scenes) and [c.more for c in s.scenes] == [False, True]
        cards[0].click()
        _turn(app)
        assert app._minimal() and [c.isChecked() for c in cards] == [True, False] and not unsaid.isVisibleTo(s)
        assert s.where.text() == "Schritt 2 von 5" and s.bar.maximum() == 5 and s.seen_label.text() == "2 von 5 angesehen"
        assert s.rows[5].isHidden() and all(w.isHidden() for w in s.optional) and s.rows[4].text() == "Programmstart"
        cards[0].click()                                        # the chosen one again: nothing changes
        _turn(app)
        assert app._minimal() and cards[0].isChecked()
        gone = [s.pages[2].controls[k][1] for k in ("ov.sysinfo", "ov.today", "ov.media")] + [
            s.pages[4].controls[k][1] for k in ("st.lobby_notify", "st.notify_background_only")]
        assert not any(w.isVisibleTo(s.pages[2]) or w.isVisibleTo(s.pages[4]) for w in gone)
        for step in (3, 4, 5):
            assert s.next.text() == "Weiter"
            s.next.click()
            _turn(app)
            assert s.where.text() == f"Schritt {step} von 5"
        assert s.next.text() == "Fertig" and s.pages[4].controls["st.autostart"][1].isVisibleTo(s)
        s.back.click()
        assert s.steps.currentIndex() == 3
        s.rows[1].click()
        cards[1].click()
        _turn(app)
        assert not app._minimal() and s.where.text() == "Schritt 2 von 6" and not s.rows[5].isHidden() and s.rows[4].text() == "Start und Meldungen"
        assert gone[0].isVisibleTo(s.pages[2]) and gone[3].isVisibleTo(s.pages[4])
        s.skip.click()
        _turn(app)
        assert app.settings.get("scope") == "all"
    finally:
        app.quit()


def test_who_was_here_before_is_not_asked_and_finds_the_choice_marked(app_root, monkeypatch):
    usual = {k: v for k, v in test_scope._usual().items() if k != "scope"}
    app = test_scope._app(app_root, monkeypatch, usual)
    q = app.qt
    try:
        assert q.current_key() != "setup" and not app._minimal() and scope.named(app.settings) == "all"
        q.show()
        q.show_setup(True)
        q.setup.go(1)
        _turn(app)
        cards = [q.setup.pages[1].controls[k][1] for k in ("st.scope_minimal", "st.scope_all")]
        assert [c.isChecked() for c in cards] == [False, True]
        app.settings.data.update(scope="", welcome_seen=True)          # went on without a choice: "Alles" is what there is since
        app._minimal_follow()
        _turn(app)
        assert [c.isChecked() for c in cards] == [False, True] and not app.scope_open.get()
    finally:
        app.quit()


@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("language", ["de", "ru", "it"])
def test_the_choice_of_the_setup_is_whole_at_every_size(win, qapp, zoom, language):
    from PIL import Image
    from fogscout import i18n, qt_pages, qt_theme
    old, spoken = (qt_theme.current_dark(), qt_theme.current_zoom()), i18n.current()
    try:
        i18n.set_language(language)
        win.apply_theme(True, zoom)
        s = qt_pages.SetupPage(lambda *a: None)
        s.setStyleSheet(win.styleSheet())
        from fogscout.qt_common import rezoom
        rezoom(s, zoom)
        page = s.pages[1]
        page.show_states({"st.scope_minimal": {"text": i18n._("Minimal"), "value": True}, "st.scope_all": {"text": i18n._("Alles"), "value": False}})
        s.go(1)
        s.show()
        for w, h in ((560, 480), (900, 700), (1280, 720), (1920, 1080), (3440, 1440)):
            s.resize(round(w * (zoom if w < 900 else 1)) - 60, h)
            for _ in range(6):
                qapp.processEvents()
            for key in ("st.scope_minimal", "st.scope_all"):
                card = page.controls[key][1]
                for label in (card.name, card.what):
                    assert label.height() >= label.heightForWidth(label.width()) and card.rect().contains(label.geometry()), (w, key)
                assert card.width() >= 200
                other = page.controls["st.scope_all"][1]
                beside = other.geometry().top() == page.controls["st.scope_minimal"][1].geometry().top()
                assert card.scene.isVisibleTo(s) is beside                       # below each other: words only, both seen at once
                if beside:
                    assert card.scene.geometry().bottom() < card.name.geometry().top() and card.scene.width() > 2 * card.scene.height() > 200
                    card.scene.pic = Image.new("RGB", (300, 480))
                    assert not card.grab().isNull()
                else:
                    assert other.mapTo(s, other.rect().bottomLeft()).y() < h or h < 481
        s.close()
    finally:
        i18n.set_language(spoken)
        qt_theme.set_dark(*old)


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
