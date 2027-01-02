"""FSC-0094: the first start – the short setup, what happens when it is left half-way, the introduction after it – and one
card at a time on the overview."""
import json
import os
import subprocess
import sys
import time
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import app_tour, config, official, overview, tour  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NOW = config.SETTINGS_VERSION
CARDS = ("ask", "hint", "discover")


@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def _start(root, tray=False, **settings):
    """The program as a user starts it; ``settings``: what its file holds before (none: as the last start left it)."""
    from fogscout.app import App
    if settings:
        (root / "settings.json").write_text(json.dumps(settings), encoding="utf-8")
    app = App(str(root), simulate=str(root / "sim"), start_in_tray=tray)
    app._game_checked = float("inf")                        # a pretended game is not looked for again
    app.qt.tour._window_now = lambda: (True, False, True)
    if not tray:
        _turn(app)
    return app


def _turn(app, n=4):
    for _i in range(n):
        app._drain_events()
        app.qapp.processEvents()
        app._qt_refresh()
        app.qapp.processEvents()


def _until(app, true, *args):
    end = time.monotonic() + 10
    while not true(*args) and time.monotonic() < end:
        _turn(app, 1)
        time.sleep(0.01)


def _stored(root):
    return json.loads((root / "settings.json").read_text(encoding="utf-8"))


def _playing(app, on):
    app.simulate, app.game = (None, types.SimpleNamespace(minimized=True)) if on else (app.simulate or "sim", None)


def _shown(app):
    """The cards on the overview, as the window shows them."""
    page = app.qt.overview
    return [n for n, w in (("ask", page.ask), (page.hint._hint and page.hint._hint.key, page.hint),
                           ("discover", page.disc_card)) if not w.isHidden()]


def _match_file(folder, matches):
    """What the userscript saves."""
    (folder / "fogscout-matches-1.json").write_text(json.dumps({"format": official.FORMAT, "version": 1, "matches": matches}), encoding="utf-8")


def _click(app, button):
    app.qt.overview.hint._since = 0.0                       # not the second half of a double click
    button.click()
    _turn(app)


# ---------------------------------------------------------------- who sees the setup
def test_a_new_user_gets_the_setup_and_then_the_introduction(app_root):
    app = _start(app_root)
    q = app.qt
    try:
        assert q.current_key() == "setup" and app.settings.get("tour_state") == "new" and not q.tour.running()
        for _i in range(5):
            assert q.setup.next.text() == "Weiter"
            q.setup.next.click()
        assert q.setup.next.text() == "Fertig"
        q.setup.next.click()
        _turn(app)
        assert q.tour.running() and q.tour.walk.station.id == "intro.welcome" and q.setup_btn.isHidden()
        assert app.settings.get("welcome_seen") and not app.settings.get("setup_open")
        q.tour.end("skipped")
        _turn(app)
        assert app.settings.get("tour_state") == "skipped" and _shown(app) == ["match"]
    finally:
        app.quit()
    app = _start(app_root)
    try:
        assert app.qt.current_key() == "overview" and not app.qt.tour.running() and _shown(app) == ["match"]
    finally:
        app.quit()


def test_skipping_the_setup_is_enough_for_the_introduction(app_root):
    app = _start(app_root)
    try:
        app.qt.setup.skip.click()
        _turn(app)
        assert app.qt.tour.running() and _stored_after(app)["welcome_seen"]
    finally:
        app.quit()


def _stored_after(app):
    app.settings.save()
    return json.loads(open(app.settings.path, encoding="utf-8").read())


def test_a_setup_closed_half_way_comes_again(app_root):
    app = _start(app_root)
    try:
        assert app.qt.current_key() == "setup"
        app.qt.setup.next.click()
    finally:
        app.quit()
    assert _stored(app_root)["qt_geometry"] and not _stored(app_root)["welcome_seen"]
    for _i in range(2):                                     # as often as it is closed
        app = _start(app_root)
        try:
            assert app.qt.current_key() == "setup" and app.qt.setup.steps.currentIndex() == 0
            app.qt.show_page("overview")
            _turn(app)
            assert not app.qt.setup_btn.isHidden() and _shown(app) == []      # not finished: nothing else is offered
        finally:
            app.quit()
    app = _start(app_root)
    app.qt.setup.skip.click()
    _turn(app)
    app.quit()
    app = _start(app_root)
    try:
        assert app.qt.current_key() == "overview"
        assert app.settings.get("tour_state") == "running" and not app.qt.tour.running()
        assert _shown(app) == ["match"]
        _click(app, app.qt.overview.hint.no)
        assert _shown(app) == ["tour"] and app.qt.overview.hint.title.text() == "Einführung fortsetzen?"
    finally:
        app.quit()


@pytest.mark.parametrize("old", ({"welcome_seen": True}, {"qt_geometry": "AAAA"}, {"qt_geometry": "AAAA", "settings_version": 15},
                                 {"qt_geometry": "AAAA", "settings_version": NOW}))
def test_who_used_the_program_before_sees_no_setup(app_root, old):
    app = _start(app_root, **old)
    try:
        assert app.qt.current_key() == "overview" and not app.qt.tour.running() and app.qt.setup_btn.isHidden()
        assert app.settings.get("tour_state") == ("offer" if old.get("settings_version") != NOW else "new")
        assert len(_shown(app)) == 1
    finally:
        app.quit()


def test_a_broken_file_starts_as_before(app_root):
    (app_root / "settings.json").write_text("{broken", encoding="utf-8")
    app = _start(app_root)
    try:
        assert app.settings.load_error and app.qt.current_key() == "setup"
        app.qt.setup.skip.click()
        _turn(app)
        assert app.qt.current_key() == "overview" and not app.qt.tour.running()     # perhaps an old user: only offered
    finally:
        app.quit()


def test_an_error_in_the_introduction_does_not_stop_anything(app_root, monkeypatch):
    app = _start(app_root)
    try:
        monkeypatch.setattr(app.qt.tour, "begin", lambda *a, **k: 1 / 0)
        app.qt.setup.skip.click()
        _turn(app)
        assert app.qt.current_key() == "overview" and app.settings.get("tour_state") == "offer" and app.settings.get("welcome_seen")
        monkeypatch.setattr(overview, "one_card", lambda *a, **k: 1 / 0)
        app._qt_refresh(force=True)
        assert _shown(app) == []
    finally:
        app.quit()


# ---------------------------------------------------------------- in the notification area, while playing
def test_started_in_the_tray_the_setup_waits_for_the_window(app_root):
    app = _start(app_root, tray=True)
    q = app.qt
    try:
        _turn(app)
        # without a notification area (Linux) it starts minimized
        assert (not q.isVisible() or q.isMinimized()) and not q.tour.running()
        _playing(app, True)
        _turn(app)
        app._show_main()
        _turn(app)
        assert q.isVisible() and q.current_key() == "overview" and not q.setup_btn.isHidden() and _shown(app) == []
        q.hide()
        _turn(app)
        assert q.current_key() == "overview"
        _playing(app, False)
        _turn(app)
        app._show_main()
        _turn(app)
        assert q.current_key() == "setup"                       # the next opening
        q.show_page("maps")
        q.hide()
        _turn(app)
        app._show_main()
        _turn(app)
        assert q.current_key() == "maps"                        # seen and left: it does not jump in again
    finally:
        app.quit()


def test_opened_in_the_moment_the_game_is_found_the_overview_is_there(app_root, monkeypatch):
    """The window is asked for before the next look at the setup, or before the next look for the game at all."""
    app = _start(app_root, tray=True)
    try:
        _turn(app)
        app.simulate = None                                     # ``game`` still says: none
        monkeypatch.setattr(app_tour, "find_game_window", lambda *_a: types.SimpleNamespace(minimized=False))
        app._show_main()
        assert app.qt.isVisible() and app.qt.current_key() == "overview"
    finally:
        app.quit()


def test_put_aside_in_the_tray_the_setup_never_opens_the_server_page(app_root, monkeypatch):
    """The first row of the navigation is what the user put there – opening "server" pings, and nobody clicked."""
    from fogscout.app import App
    measured = []
    monkeypatch.setattr(App, "srv_measure", lambda self, *a, **k: measured.append(1))
    app = _start(app_root, tray=True, settings_version=NOW, setup_open=True, qt_geometry="x", nav_order=["server", "maps"])
    try:
        _turn(app)
        _playing(app, True)
        _turn(app)
        assert app.qt.current_key() == "overview" and not measured
    finally:
        app.quit()


def test_closed_in_the_tray_without_a_look_the_setup_is_still_due(app_root):
    _start(app_root, tray=True).quit()
    app = _start(app_root)
    try:
        assert app.qt.current_key() == "setup"
    finally:
        app.quit()


@pytest.mark.parametrize("what", ("game", "game just now", "round"))
def test_while_playing_the_introduction_is_only_offered(app_root, monkeypatch, what):
    app = _start(app_root)
    try:
        if what == "game":
            _playing(app, True)
        elif what == "game just now":                           # ``game`` does not know it yet
            app.simulate = None
            monkeypatch.setattr(app_tour, "find_game_window", lambda *_a: types.SimpleNamespace(minimized=False))
        else:
            app._hist = {"t": time.time()}
        app.qt.setup.skip.click()
        _turn(app)
        assert not app.qt.tour.running() and app.settings.get("tour_state") == "offer"
        app._hist = None
        _playing(app, False)
        _turn(app)
        assert not app.qt.tour.running() and _shown(app) == ["match"]
    finally:
        app._hist = None
        app.quit()


# ---------------------------------------------------------------- the last page of the setup
def test_every_line_of_the_last_page_leads_to_its_place(app_root, monkeypatch):
    app = _start(app_root)
    q = app.qt
    shown = []
    reveal = q.reveal
    monkeypatch.setattr(q, "reveal", lambda page, key: shown.append((page, key)) or reveal(page, key))
    try:
        ways = q.setup.pages[5].ways
        q.setup.go(5)
        ways["match"].click()
        _turn(app)
        assert q.match_guide.isVisible() and q.current_key() == "setup"
        q.match_guide.leave()
        _turn(app)
        assert q.match_guide is None and app._mguide is None
        ways["obs"].click()                                                                # a window of its own
        _turn(app)
        assert app._guide[0] == "obs" and app._guide[1].winfo_exists() and q.current_key() == "setup"
        app._guide[1].destroy()
        assert app.settings.get("welcome_seen") and not app.settings.get("setup_open")     # used: it does not come again
        for way, key, there in (("rec", "st.more.rec", "st.more.rec_source"),
                                ("links", "st.links", "st.links")):
            ways[way].click()
            _turn(app)
            assert q.current_key() == "settings" and shown[-1] == ("settings", key)
            _until(app, q.forms["settings"].controls[there][1].isVisibleTo, q)                 # its tab opens a moment later
            assert q.forms["settings"].controls[there][1].isVisibleTo(q), way
            q.setup_btn.click()                                                             # and back to where one was
            _turn(app)
            assert q.current_key() == "setup" and q.setup.steps.currentIndex() == 5
        ways["server"].click()
        _turn(app)
        assert q.current_key() == "server"
        q.setup_btn.click()
        q.setup.next.click()
        _turn(app)
        assert q.tour.running()                                                             # "Fertig" as ever
    finally:
        app.quit()


def test_nothing_of_the_long_setup_is_lost():
    """What its four optional steps held stands in the settings."""
    from fogscout import qt_window
    keys = qt_window.page_keys("settings")
    assert keys >= {"st.more.install", "st.more.script", "st.more.off_notify", "st.more.off_open", "st.more.rec_source", "st.more.rec_dir",
                    "st.more.rec_on", "st.more.rec_own_pc", "st.more.rec_port", "st.more.rec_pw", "st.more.rec_test",
                    "st.more.rec_obs_start", "st.more.sp_login", "st.more.yt_login", "st.more.cl_key"}


# ---------------------------------------------------------------- settings
def _load(tmp_path, **stored):
    f = tmp_path / "settings.json"
    f.write_text(json.dumps(stored), encoding="utf-8")
    return config.Settings(str(f))


@pytest.mark.parametrize("ver", (1, 9, 15))
def test_the_migration_offers_the_introduction_to_who_was_here_before(tmp_path, ver):
    for old in ({"welcome_seen": True}, {"qt_geometry": "AAAA"}):
        st = _load(tmp_path, settings_version=ver, nav_order=["overview", "maps"], **old)
        assert st.get("tour_state") == "offer" and st.get("official_hint") is True and st.get("setup_open") is False
        assert st.get("settings_version") == 17 and bool(st.get("welcome_seen")) == ("welcome_seen" in old)
    assert _load(tmp_path, settings_version=ver, ui_language="de").get("tour_state") == "new"
    for state in ("running", "skipped", "done"):
        assert _load(tmp_path, settings_version=ver, welcome_seen=True, tour_state=state).get("tour_state") == state


def test_the_migration_changes_nothing_else(tmp_path, monkeypatch):
    old = {"settings_version": 15, "welcome_seen": True, "ui_zoom": 1.25, "map_notes": {"coal": "x"}, "rec_on": True}
    new = _load(tmp_path, **old).data
    monkeypatch.setattr(config, "_tour_of_before", lambda data, ver: None)
    before = _load(tmp_path, **old).data
    assert {k for k in new if new[k] != before[k]} == {"tour_state"}


def test_the_names_of_the_states_are_the_introductions():
    assert config.TOUR_WAY == tour.STATES


def test_a_backup_never_takes_the_introduction_back(tmp_path):
    f = tmp_path / "backup.json"
    whole = {"overlay": {}, "hotkeys": {}}

    def imported(here, **there):
        f.write_text(json.dumps(dict(whole, **there)), encoding="utf-8")
        got = config.read_backup(str(f), dict(config.DEFAULTS, **here))
        return got["tour_state"], got["tour_seen"], got["tour_ask"], got["official_hint"]
    ended = {"tour_state": "done", "tour_seen": ["intro"], "tour_ask": False, "official_hint": False}
    for old in ({"settings_version": 12, "welcome_seen": True}, {"settings_version": 15, "tour_state": "new", "tour_seen": []},
                {"settings_version": NOW, "tour_state": "offer", "tour_ask": True, "official_hint": True}, {"tour_state": 7}):
        assert imported(ended, **old) == ("done", ["intro"], False, False), old
        assert imported(dict(ended, tour_state="skipped"), **old)[0] == "skipped"
        assert imported({"tour_state": "running"}, **old)[0] == "running"
    # a new one says how far this user was on the other PC
    new = {"settings_version": NOW, "tour_state": "done", "tour_seen": ["intro", "maps"], "tour_ask": False, "official_hint": False}
    assert imported({}, **new) == ("done", ["intro", "maps"], False, False)
    assert imported({"tour_seen": ["stats"]}, **new)[1] == ["stats", "intro", "maps"]
    assert imported({}, **dict(new, tour_state="running"))[0] == "offer"                 # its station is not in the backup
    # an old one in the middle of the first setup: this PC's window size does not make it one who was here before
    assert imported({"qt_geometry": "x", "setup_open": True}, settings_version=12)[0] == "new"
    assert imported({"qt_geometry": "x", "setup_open": True}, settings_version=12, welcome_seen=True)[0] == "new"
    f.write_text(json.dumps(dict(whole, **new, setup_open=True, tour_at="x")), encoding="utf-8")
    got = config.read_backup(str(f), dict(config.DEFAULTS, tour_at="y"))
    assert got["setup_open"] is False and got["tour_at"] == "y"                         # this PC's own


def test_a_backup_neither_ends_nor_repeats_the_setup_here(tmp_path):
    f = tmp_path / "backup.json"
    for here, there, want in (({"setup_open": True}, True, False), ({"welcome_seen": True}, False, True), ({}, True, True), ({}, False, False)):
        f.write_text(json.dumps({"overlay": {}, "hotkeys": {}, "settings_version": NOW, "welcome_seen": there}), encoding="utf-8")
        got = config.read_backup(str(f), dict(config.DEFAULTS, **here))
        assert (got["welcome_seen"], got["setup_open"]) == (want, bool(here.get("setup_open"))), (here, there)


def test_a_reset_leaves_the_introduction_and_the_hint():
    kept = config.reset_data(dict(config.DEFAULTS, tour_state="skipped", official_hint=False, setup_open=True))
    assert kept["tour_state"] == "skipped" and kept["official_hint"] is False and kept["setup_open"] is True
    old = config.reset_data({"settings_version": 14, "welcome_seen": True})             # a file that could not be started with
    assert old["tour_state"] == "offer" and config.reset_data({})["tour_state"] == "new"


# ---------------------------------------------------------------- one card at a time
ALL = {"overlay": {}, "tour_state": "offer", "official_hint": True}


def test_every_card_alone_and_the_order_of_all():
    match = [object()]
    assert overview.one_card(ALL, ask=object()) == "ask"
    assert overview.one_card(ALL) == "match"
    assert overview.one_card(ALL, matches=match) == "tour" == overview.one_card(dict(ALL, official_hint=False))
    for state in tour.ENDS:
        assert overview.one_card(dict(ALL, tour_state=state), matches=match) == "discover"
    for state in ("new", "running", "odd"):
        assert overview.one_card(dict(ALL, tour_state=state), matches=match) == "tour"
    used = dict(ALL, tour_state="done", discover_dismissed=[k for k, *_r in overview.DISCOVER])
    assert overview.one_card(used, matches=match) == ""
    for busy in ({"in_round": True}, {"touring": True}):
        assert overview.one_card(ALL, **busy) == "" and overview.one_card(ALL, ask=object(), **busy) == "ask"
    assert overview.one_card(dict(ALL, setup_open=True)) == ""


def test_the_overview_shows_one_card_and_the_next_when_it_is_clicked_away(app_root, monkeypatch):
    asked = overview.Question("Coal Tower: entkommen?", 1.0, [("Ja", "W", ""), ("Nein", "L", "")])
    app = _start(app_root, settings_version=NOW, welcome_seen=True, tour_state="offer")
    page = app.qt.overview
    try:
        monkeypatch.setattr(overview, "round_question", lambda app, now: asked)
        app._qt_refresh(force=True)
        assert _shown(app) == ["ask"]
        monkeypatch.setattr(overview, "round_question", lambda app, now: None)
        app._qt_refresh(force=True)
        assert _shown(app) == ["match"] and page.hint.title.text() == "Genaue Kills und Escapes"
        _click(app, page.hint.no)
        assert _shown(app) == ["tour"] and page.hint.title.text() == "Neu: kurze Einführung" and page.hint.yes.text() == "Zeigen"
        page.hint.no.click()                                    # the second half of a double click
        _turn(app)
        assert _shown(app) == ["tour"]
        _click(app, page.hint.no)
        assert _shown(app) == ["discover"] and app.settings.get("tour_state") == "skipped"
        app._qt_event("discover_off", None)
        _turn(app)
        assert _shown(app) == []
    finally:
        app.quit()


def test_a_button_held_down_while_the_card_changes_answers_nothing(app_root):
    app = _start(app_root, settings_version=NOW, welcome_seen=True, tour_state="offer")
    try:
        assert _shown(app) == ["match"]
        app.qt.overview.hint.no.pressed.emit()
        app.settings.set("official_hint", False)                # a file of matches came
        _turn(app)
        assert _shown(app) == ["tour"]
        app.qt.overview.hint._since = 0.0
        app.qt.overview.hint.no.clicked.emit()
        _turn(app)
        assert _shown(app) == ["tour"] and app.settings.get("tour_state") == "offer"
        _click(app, app.qt.overview.hint.no)
        assert app.settings.get("tour_state") == "skipped"
    finally:
        app.quit()


def test_the_hint_of_the_introduction_starts_and_continues_it(app_root):
    app = _start(app_root, settings_version=NOW, welcome_seen=True, tour_state="offer", official_hint=False)
    q = app.qt
    try:
        assert not q.tour.running()
        _click(app, q.overview.hint.yes)
        assert q.tour.running() and q.tour.walk.station.id == "intro.welcome" and _shown(app) == []
        q.tour.next.click()
        _turn(app)
        at = q.tour.walk.station.id
    finally:
        app.quit()
    app = _start(app_root)
    q = app.qt
    try:
        assert not q.tour.running() and _shown(app) == ["tour"] and q.overview.hint.yes.text() == "Weitermachen"
        _click(app, q.overview.hint.yes)
        assert q.tour.running() and q.tour.walk.station.id == at != "intro.welcome"
    finally:
        app.quit()


def test_the_hint_about_the_match_data(app_root):
    """TESTFAELLE-001 F1 to F3."""
    (app_root / "dl").mkdir()
    app = _start(app_root, settings_version=NOW, welcome_seen=True, tour_state="done", official_dir=str(app_root / "dl"))
    try:
        assert _shown(app) == ["match"]
        _click(app, app.qt.overview.hint.yes)
        assert app.qt.match_guide.isVisible() and _shown(app) == ["match"]                       # not done yet: it stays
        app.qt.match_guide.leave()
        _match_file(app_root / "dl", [])                        # the page had none yet: set up all the same
        app._official_take()
        _turn(app)
        assert _shown(app) == ["discover"] and app.settings.get("official_hint") is False
    finally:
        app.quit()
    app = _start(app_root)
    try:
        assert _shown(app) == ["discover"]                      # F2: also after a restart
        app.settings.set("official_hint", True)
        app._qt_refresh(force=True)
        assert _shown(app) == ["match"]
        _click(app, app.qt.overview.hint.no)
        assert _shown(app) == ["discover"] and _stored_after(app)["official_hint"] is False
        app._qt_reg["st.more.off_guide"].invoke()               # F3: the way through the settings stays
        assert app.qt.match_guide.isVisible()
    finally:
        app.quit()


def test_stored_matches_are_enough_without_a_hint(app_root):
    official.merge(str(app_root / official.FILE), [official.Match(time.time() - 9000, "The Game", role="killer", seconds=600)])
    app = _start(app_root, settings_version=15, welcome_seen=True)
    try:
        assert _shown(app) == ["tour"] and app.settings.get("official_hint") is True
    finally:
        app.quit()


@pytest.mark.parametrize("size", ((560, 480), (900, 700), (1708, 1389)))
@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_the_hint_and_the_last_page_fit(app_root, size, zoom):
    from PySide6.QtWidgets import QScrollArea
    app = _start(app_root, settings_version=NOW, welcome_seen=True, tour_state="offer", ui_zoom=zoom, ui_language="ru")
    q = app.qt
    try:
        q.resize(round(size[0] * zoom), round(size[1] * zoom))
        for hint in ("match", "tour"):
            app.settings.set("official_hint", hint == "match")
            app._qt_refresh(force=True)
            _turn(app)
            line = q.overview.hint
            assert line._hint.key == hint
            for w in (line.title, line.text):
                assert w.width() >= 100 and w.height() >= w.heightForWidth(w.width())
            for b in (line.yes, line.no):
                assert b.width() >= b.sizeHint().width() and b.toolTip()
                assert line.rect().contains(b.mapTo(line, b.rect().bottomRight()))
        q.show_setup(True)
        q.setup.go(5)
        _turn(app)
        page = q.setup.pages[5]
        for sa in page.findChildren(QScrollArea):
            assert sa.horizontalScrollBar().maximum() == 0
        for b in page.ways.values():
            assert b.width() >= b.sizeHint().width()
    finally:
        app.quit()


# ---------------------------------------------------------------- a page opened for the first time
ROUND = {"t": 1.7e9, "seconds": 600, "map_id": "coal-tower", "map": "Coal Tower", "source": "auto"}
KNOWS = {"settings_version": NOW, "welcome_seen": True, "tour_state": "done", "official_hint": False}


def _open(app, page):
    app.qt.show_page("overview")
    _turn(app)
    app.qt.show_page(page)
    _turn(app)
    return app.qt.chapter_card.chapter


def _answer(app, button):
    app.qt.chapter_card._since = 0.0                        # not a click meant for the page
    button.click()
    _turn(app)


def test_a_page_opened_for_the_first_time_asks_once_per_start(app_root):
    app = _start(app_root, **KNOWS)
    q = app.qt
    try:
        assert q.chapter_card.chapter is None               # the overview does not ask, nor does the log
        q.show_page("log")
        _turn(app)
        assert q.chapter_card.chapter is None
        assert _open(app, "maps") == "maps" and q.chapter_card.isVisible() and not q.tour.running()
        for page in ("overlay", "stats", "recordings", "maps"):
            assert _open(app, page) is None, page           # one question per start, answered or not
        assert app.settings.get("tour_seen") == [] and app.settings.get("tour_ask") is True
    finally:
        app.quit()
    app = _start(app_root)                                  # nobody answered: at the next start again
    try:
        assert _open(app, "maps") == "maps"
        _answer(app, app.qt.chapter_card.later)
        assert app.settings.get("tour_seen") == ["maps"] and not app.qt.tour.running()
    finally:
        app.quit()
    app = _start(app_root)
    try:
        assert _open(app, "maps") is None                   # answered: not again, the other pages still ask
        assert _open(app, "stats") == "stats"
        _answer(app, app.qt.chapter_card.never)
        assert app.settings.get("tour_ask") is False
    finally:
        app.quit()
    app = _start(app_root)
    try:
        assert _open(app, "overlay") is None
    finally:
        app.quit()


def test_show_starts_the_chapter_and_it_can_be_repeated(app_root):
    app = _start(app_root, ui_motion="off", **KNOWS)
    q = app.qt
    try:
        assert _open(app, "overlay") == "overlay"
        _answer(app, q.chapter_card.yes)
        assert q.tour.running() and q.tour.walk.station.id == "overlay.arrange" and q.chapter_card.isHidden()
        while q.tour.running():
            q.tour.go(1)
            _turn(app)
        assert q.current_key() == "overlay" and app.settings.get("tour_seen") == ["overlay"]
        for c in (c for c in tour.CHAPTERS if c.page):      # again and again, by "Hilfe" and by the search
            for _i in range(2):
                app._qt_event("help", "tour." + c.id)
                _turn(app)
                assert q.tour.running() and q.tour.walk.chapter is c and q.current_key() == c.page
                q.tour.end()
            entry = next(e for e in app._palette_actions() if e.action == "tour." + c.id)
            assert c.title in entry.title
            app._palette_run(entry, False)
            assert q.tour.running() and q.tour.walk.chapter is c
            q.tour.end()
        _turn(app)
        assert sorted(app.settings.get("tour_seen")) == sorted(c.id for c in tour.CHAPTERS if c.page) and app.settings.get("tour_state") == "done"
        q.show_setup(True)
        app._qt_event("help", "tour.maps")                  # over the setup: that is put aside
        assert q.tour.running() and q.current_key() == "maps"
        q.tour.end()
    finally:
        app.quit()


@pytest.mark.parametrize("settings", ({"tour_state": "new"}, {"tour_state": "offer"}, {"tour_state": "running", "tour_at": "intro.maps"},
                                      {"tour_ask": False}, {"tour_seen": ["maps"]}, {"rounds": 1}))
def test_who_is_not_asked(app_root, settings):
    """The introduction is not over, no question is wanted, it was answered – or rounds are stored: that user knows the pages."""
    settings = dict(KNOWS, **settings)
    if settings.pop("rounds", 0):
        (app_root / "rounds.jsonl").write_text(json.dumps(ROUND) + "\n", encoding="utf-8")
    app = _start(app_root, **settings)
    try:
        assert _open(app, "maps") is None and not app._chapter_asked
    finally:
        app.quit()


def test_a_new_user_is_asked_also_after_the_first_rounds(app_root):
    """Who plays before opening the pages has rounds stored by then, and does not know the pages yet."""
    app = _start(app_root)
    try:
        app.qt.setup.skip.click()
        _turn(app)
        app.qt.tour.end()
        _turn(app)
        assert app.settings.get("tour_new") is True and "das erste Mal" in app._tour_facts()["pages"]
    finally:
        app.quit()
    (app_root / "rounds.jsonl").write_text(json.dumps(ROUND) + "\n", encoding="utf-8")
    app = _start(app_root)
    try:
        assert app._joined().rounds and _open(app, "maps") == "maps"
    finally:
        app.quit()


def test_who_was_here_before_does_not_become_new(tmp_path):
    f = tmp_path / "backup.json"
    f.write_text(json.dumps({"overlay": {}, "hotkeys": {}, "settings_version": NOW, "tour_new": True}), encoding="utf-8")
    assert config.read_backup(str(f), dict(config.DEFAULTS))["tour_new"] is False           # this PC's own
    assert config.reset_data(dict(config.DEFAULTS, tour_new=True))["tour_new"] is True


def test_the_question_waits_for_a_free_moment(app_root):
    """Each thing that is against it, alone: no question; and one that comes up while it stands there takes it away."""
    app = _start(app_root, **KNOWS)
    q = app.qt

    def setup(on):
        q._setup_open = on

    def message(on):
        if on:
            app._ask("Frage", "Wirklich?", lambda: None)
        else:
            app._qt_event("answer", False)
            q.message.hide()

    def round_(on):
        app._hist = types.SimpleNamespace() if on else None

    def arranging(on):
        app.overlay._editing = on

    def guide(on):
        app._guide_open("obs") if on else app._guide[1].destroy()
    against = {"dbd": lambda on: _playing(app, on), "round": round_, "setup": setup, "setup kept": lambda on: app.settings.set("setup_open", on),
               "message": message, "arranging": arranging, "guide": guide}
    try:
        for name, turn in against.items():
            q.show_page("overview")
            app._chapter_page = ""
            turn(True)
            q.show_page("maps")
            app._qt_event("page", "maps")
            app._chapter_offer()
            assert q.chapter_card.chapter is None and not app._chapter_asked, name
            turn(False)
            app._chapter_offer()
            assert q.chapter_card.chapter is None, name     # not later either: the page is in use by now
            app._qt_event("page", "maps")
            app._chapter_offer()
            assert q.chapter_card.chapter == "maps", name
            turn(True)
            app._chapter_offer()
            assert q.chapter_card.chapter is None and q.chapter_card.isHidden(), name
            turn(False)
            app._chapter_asked = False                      # the next one
        assert app.settings.get("tour_seen") == []
    finally:
        app._hist = None
        app.quit()


def test_the_question_looks_for_the_game_once_more(app_root, monkeypatch):
    app = _start(app_root, **KNOWS)
    try:
        app.simulate = None                                     # ``game`` still says: none
        app._game_checked = float("inf")
        monkeypatch.setattr(app_tour, "find_game_window", lambda *_a: types.SimpleNamespace(minimized=False))
        assert _open(app, "maps") is None and not app._chapter_asked
        monkeypatch.setattr(app_tour, "find_game_window", lambda *_a: None)
        assert _open(app, "maps") == "maps"
    finally:
        app.quit()


def test_never_in_the_session_of_the_introduction(app_root):
    app = _start(app_root, **dict(KNOWS, tour_state="offer"))
    try:
        app._qt_event("help", "tour")
        assert app.qt.tour.running()
        app.qt.tour.end()
        _turn(app)
        assert app.settings.get("tour_state") == "skipped" and _open(app, "maps") is None
    finally:
        app.quit()
    app = _start(app_root)
    try:
        assert _open(app, "maps") == "maps"
        app.qt.focus_search()                               # the search over it: it is gone afterwards
        _turn(app)
        assert app.qt.chapter_card.isHidden()
    finally:
        app.quit()


@pytest.mark.parametrize("rounds", (0, 30))
@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_the_chapters_point_at_the_real_pages(app_root, rounds, zoom):
    """Empty and with rounds, wide and as narrow as it gets: every station finds what it is about; no setting changes."""
    if rounds:
        (app_root / "rounds.jsonl").write_text("".join(json.dumps(dict(ROUND, t=time.time() - 9000 * (i + 1))) + "\n" for i in range(rounds)),
                                               encoding="utf-8")
    app = _start(app_root, ui_motion="off", ui_zoom=zoom, **KNOWS)
    q = app.qt
    pages = []
    event = app._qt_event
    app._qt_event = lambda a, arg=None: (pages.append(arg) if a == "page" else None, event(a, arg))[1]
    want = {"overlay": ["ov.preview", "place", "own", "bar"], "maps": ["find", "tile", "styles"],
            "stats": ["stats_dash", "stats_bar", "stats_records_btn", "help"] if rounds else ["stats_empty", "stats_empty", "help"],
            "recordings": ["rec_setup_btn"] * 4, "overview": ["map", "ops", "switches", "today"], "duel": ["duel_board", "duel_keys", "duel_place"],
            "timers": ["timers_card", "timers_keys", "timers_auto", "timers_place"],
            "calc": ["calc_builds", "calc_builds", "calc_shelf", "calc_answer", "calc_head"],
            "server": ["srv_cards", "srv_apply_btn", "srv_release_btn"], "log": ["log_text", "log_top", "log_diagnose_btn"]}
    try:
        for size in ((1708, 1389), (round(560 * zoom), round(480 * zoom))):
            q.resize(*size)
            _turn(app)
            own = ("qt_geometry", "tour_seen", "srv_ping_seen")               # the last: what the page "server" measured
            kept = {k: v for k, v in app.settings.data.items() if k not in own}
            want["settings"] = ["areas", "find" if size[0] == 1708 else "changed", "st.more.archive"]       # no room for the field
            for c in (c for c in tour.CHAPTERS if c.page):
                assert app._tour_start(c.id)
                got = []
                while q.tour.running():
                    _turn(app, 6)
                    s, place = q.tour.walk.station, q.tour.place
                    assert place.hole is not None, (s.id, size)
                    spot = q.tour._spot(s)[0]
                    got.append(next(n for k, n in s.targets if (f := q.tour._find(k, n, s.page or q.current_key())) and f[0] is spot))
                    q.tour.go(1)
                assert got == want[c.id], size
            _turn(app)
            assert {k: v for k, v in app.settings.data.items() if k not in own} == kept
        assert pages.count("server") == 2                   # it pings: opened by its own chapter alone, once in each size
    finally:
        app.quit()


OWN = {"rec_source": "own", "rec_own_told": True}
FULL = ["rec_card", "rec_tiles_host", "rec_clips_tab", "rec_top_label"]


@pytest.mark.parametrize("zoom", (1.0, 1.5))
@pytest.mark.parametrize("name, settings, files, want", (
    ("obs", {"rec_on": True}, True, FULL), ("obs away", {"rec_on": True}, True, FULL), ("obs records", {"rec_on": True}, True, FULL),
    ("own", dict(OWN, rec_on=True), True, FULL), ("own records", dict(OWN, rec_on=True), True, FULL),
    ("list", {"rec_on": True, "rounds_view": "list"}, True, FULL[:1] + ["rec_rounds_tab"] + FULL[2:]),
    ("none yet", {"rec_on": True}, False, ["rec_card", "rec_empty_label", "rec_empty_label", "rec_top_label"]),
    ("own, none yet", dict(OWN, rec_on=True), False, ["rec_card", "rec_empty_label", "rec_empty_label", "rec_top_label"]),
    ("off", {"rec_on": False}, False, ["rec_setup_btn"] * 4)))
def test_the_chapter_of_the_recordings_changes_nothing(app_root, monkeypatch, name, settings, files, want, zoom):
    """Every station finds its target, and afterwards settings, index, files and the recorder are what they were."""
    from fogscout import obsrec
    folder = app_root / "Aufnahmen"
    (folder / "Clips").mkdir(parents=True)
    if files:
        recs = []
        for i in range(9):
            t = time.time() - 9000 * (i + 1)
            (folder / f"r{i}.mkv").write_bytes(b"x" * 100)
            recs.append(obsrec.Recording(t=t, file=f"r{i}.mkv", label="Coal Tower", role="killer", killer="nurse", end=t + 600, size=100, keep=i == 2))
        obsrec.save_index(str(folder), recs)
        (folder / "Clips" / "a.mp4").write_bytes(b"x" * 100)
    app = _start(app_root, ui_motion="off", ui_zoom=zoom, **dict(KNOWS, rec_folder=str(folder), **settings) if settings["rec_on"] else dict(KNOWS, **settings))
    q, asked = app.qt, []
    monkeypatch.setattr(app.recorder, "folder", lambda: str(folder) if settings["rec_on"] else None)
    for what in ("start", "stop", "mark", "instant_clip", "pause", "delete"):
        if hasattr(app.recorder, what):
            monkeypatch.setattr(app.recorder, what, lambda *a, what=what, **k: asked.append(what))
    for what in ("_ask", "_guide_open", "record_toggle", "mark_clip", "_rec_play", "_rec_delete", "_rec_keep"):
        monkeypatch.setattr(app, what, lambda *a, what=what, **k: asked.append(what))
    app._rec_poll_t = float("inf")                           # what OBS says is told here
    d = {"obs away": {"connected": False, "error": "x"}, "obs records": {"connected": True, "recording": True, "seconds": 65.0},
         "own records": {"connected": True, "recording": True, "seconds": 65.0}}.get(name)
    if name.endswith("records"):
        app.recorder.active = {"t": time.time(), "file": "", "marks": [], "mark": object()}      # its thread gives it one (_on_air)
    disk = lambda: {str(p.relative_to(folder)): (p.read_bytes(), p.stat().st_mtime_ns) for p in folder.rglob("*") if p.is_file()}      # noqa: E731
    kept = lambda: {k: v for k, v in app.settings.data.items() if k not in ("qt_geometry", "tour_seen")}                                # noqa: E731
    recorder = lambda: (repr(app.recorder.active), app.recorder._source, app.recorder.cfg)                                                 # noqa: E731
    try:
        q.show_page("recordings")
        _turn(app)
        q.chapter_card.close_card()
        for size in ((1708, 1389), (round(560 * zoom), round(480 * zoom))):
            q.resize(*size)
            if d:
                app._rec_card_state(d)
            app._rec_render(force=True)
            app._qt_refresh(force=True)
            _turn(app)
            before = disk(), kept(), recorder(), app.rec_nb.select(), app._rec_preview_t
            assert app._tour_start("recordings")
            got = []
            while q.tour.running():
                _turn(app, 6)
                s = q.tour.walk.station
                assert q.tour.place.hole is not None, (s.id, size)
                spot = q.tour._spot(s)[0]
                got.append(next(n for k, n in s.targets if (f := q.tour._find(k, n, s.page)) and f[0] is spot))
                q.tour.go(1)
            _turn(app)
            assert got == want, size
            assert (disk(), kept(), recorder(), app.rec_nb.select(), app._rec_preview_t) == before and q.message.isHidden()
        assert asked == [] and app.settings.get("tour_seen") == ["recordings"]
    finally:
        app.recorder.active = None
        monkeypatch.undo()
        app.quit()


def test_the_window_that_connects_obs_goes_before_a_running_chapter(app_root):
    app = _start(app_root, **KNOWS)
    q = app.qt
    try:
        assert _open(app, "recordings") == "recordings"
        app._guide_open("obs")
        _turn(app)
        assert q.chapter_card.chapter is None and app._guide_shown() and app.settings.get("tour_seen") == []
        app._guide[1].destroy()
        assert not app._guide_shown() and app._tour_start("recordings")
        q.tour.go(1)
        app._guide_open("obs")
        _turn(app)
        assert not q.tour.running() and q.tour.isHidden() and app._guide_shown() and q.current_key() == "recordings"
        assert app._tour_start("recordings")                 # asked for while it stands beside: it is shown
        q.tour.end()
    finally:
        app.quit()


# ---------------------------------------------------------------- the big clip editor, a window of its own (FSC-0094)
def _editor(app, folder, name="a"):
    """A recording opened in the big editor, as the table does; back when it could have asked."""
    from fogscout import obsrec
    ff = obsrec.ffmpeg_exe()
    if ff is None:
        pytest.skip("imageio-ffmpeg not installed")
    path = str(folder / f"{name}.mkv")
    if not os.path.exists(path):
        subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=2:size=320x180:rate=30",
                        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    win = app._clip_window(obsrec.Recording(t=1.0, file=f"{name}.mkv"), path)
    app._editor_show(win)
    _until(app, lambda: win._pstate == "bound" and not win._tour_asks)
    assert not win._tour_asks
    return win


def _asked(win):
    return win.tour_card.chapter if win.tour_card is not None else None


def _leave(app):
    """The editors first, each asked nothing: an open one would hold the program."""
    app._hist = None
    for win in app._editors():
        win._closing_asked = True
        win.close()
        assert win._closed
    app.quit()


def test_the_editor_asks_once_per_start_and_the_pages_not_beside_it(app_root):
    app = _start(app_root, **KNOWS)
    try:
        win = _editor(app, app_root)
        assert _asked(win) == "editor" and not win._tour_runs() and app.qt.chapter_card.chapter is None
        assert _open(app, "maps") is None                   # that was the one of this start
        other = _editor(app, app_root, "b")
        assert _asked(other) is None and _asked(win) is None and win.tour_card.isHidden()     # another clip goes first
        assert app.settings.get("tour_seen") == []
    finally:
        _leave(app)
    app = _start(app_root)                                  # nobody answered: at the next start again
    try:
        win = _editor(app, app_root)
        assert _asked(win) == "editor"
        win.tour_card._since = 0.0
        win.tour_card.yes.click()
        _turn(app)
        assert win._tour_runs() and not app.qt.tour.running() and app.settings.get("tour_seen") == ["editor"]
        for _s in tour.EDITOR.stations:
            win.tour.go(1)
        _turn(app)
        assert not win._tour_runs() and app.settings.get("tour_seen") == ["editor"] and app.settings.get("tour_state") == "done"
    finally:
        _leave(app)
    app = _start(app_root)
    try:
        assert app.settings.get("tour_seen") == ["editor"]
        win = _editor(app, app_root)
        assert _asked(win) is None and _open(app, "maps") == "maps"          # answered; the pages still ask
        app.qt.chapter_card.close_card()
        win.toggle_help()
        win.key_help.tour_btn.click()                       # and it can be seen again
        assert win._tour_runs()
        _editor(app, app_root, "b")
        assert not win._tour_runs()                         # another clip was opened
    finally:
        _leave(app)


@pytest.mark.parametrize("answer, seen, ask", (("later", ["editor"], True), ("never", ["editor"], False)))
def test_the_editors_question_is_answered_for_good(app_root, answer, seen, ask):
    app = _start(app_root, **KNOWS)
    try:
        win = _editor(app, app_root)
        win.tour_card._since = 0.0
        getattr(win.tour_card, answer).click()
        _turn(app)
        assert app.settings.get("tour_seen") == seen and app.settings.get("tour_ask") is ask and not win._tour_runs()
    finally:
        _leave(app)


@pytest.mark.parametrize("what", ("dbd", "round", "rounds", "no question", "answered", "new", "page"))
def test_when_the_editor_does_not_ask(app_root, what):
    """DBD, an open round, a user who knows the program – and the question of a page before it."""
    settings = dict(KNOWS, **{"no question": {"tour_ask": False}, "answered": {"tour_seen": ["editor"]}, "new": {"tour_state": "offer"}}.get(what, {}))
    if what == "rounds":
        (app_root / "rounds.jsonl").write_text(json.dumps(ROUND) + "\n", encoding="utf-8")
    app = _start(app_root, **settings)
    try:
        if what == "dbd":
            _playing(app, True)
        elif what == "round":
            app._hist = dict(ROUND, t=time.time())
        elif what == "page":
            assert _open(app, "maps") == "maps"
        win = _editor(app, app_root)
        assert _asked(win) is None and app._chapter_asked is (what == "page")
        _playing(app, False)
        app._hist = None
        win._tour_tick()
        assert _asked(win) is None                          # not later either: it is in use by now
    finally:
        _leave(app)


@pytest.mark.parametrize("what", ("dbd", "round"))
def test_the_editors_question_goes_when_a_round_begins(app_root, what):
    app = _start(app_root, **KNOWS)
    try:
        win = _editor(app, app_root)
        assert _asked(win) == "editor"
        if what == "dbd":
            _playing(app, True)
        else:
            app._hist = dict(ROUND, t=time.time())
        win._tour_tick()
        assert _asked(win) is None and win.tour_card.isHidden() and app.settings.get("tour_seen") == []
        _playing(app, False)
    finally:
        _leave(app)


def test_the_overview_offers_the_match_data_once(app_root):
    """The tile "Stats-Seite – nicht eingerichtet" says what the line at the top says: only one of them at a time."""
    app = _start(app_root, settings_version=NOW, welcome_seen=True, tour_state="skipped")

    def tile():
        return [f for f in overview.overview_model(app, time.time(), True).today if f.action == "official_setup"]
    try:
        app._qt_refresh(force=True)
        assert _shown(app) == ["match"] and not tile()
        _click(app, app.qt.overview.hint.no)
        app._qt_refresh(force=True)
        assert "match" not in _shown(app) and len(tile()) == 1
        app.settings.set("official_hint", True)
        app._qt_refresh(force=True)
        assert _shown(app) == ["match"] and not tile()          # … and the tiles kept from before are not changed by it
        app.settings.set("official_hint", False)
        app._qt_refresh(force=True)
        assert len(tile()) == 1
    finally:
        app.quit()


@pytest.mark.parametrize("choice, moves", [("off", False), ("on", True)])
def test_the_search_fades_in_only_where_the_window_may_move(app_root, choice, moves):
    app = _start(app_root, ui_motion=choice, **KNOWS)
    p = app.qt.palette
    try:
        for _n in range(2):
            app.qt.focus_search()
            assert (p._anim.state() == p._anim.State.Running) is moves and (p._fade.opacity() < 1) is moves
            p.close_palette()
        app.settings.set("ui_motion", "off")                     # read at every opening
        app.qt.focus_search()
        assert p._anim.state() == p._anim.State.Stopped and p._fade.opacity() == 1.0
    finally:
        app.quit()
