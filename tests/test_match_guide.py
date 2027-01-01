"""FSC-0095: the guide that sets up the match data – one step at a time, green only for a file that was read, no page while
DBD runs, help when nothing arrives, and a card in the main window (FSC-0124) that fits in every size and language."""
import json
import os
import sys
import time
from types import SimpleNamespace

import pytest

from fogscout import config, i18n, matchguide, official
from fogscout.matchguide import STEPS, Guide

T0 = 1_767_200_000.0
LANGS = ("de", "en", "it", "ru", "zh", "ja", "ko")


def _write(folder, data, name="fogscout-matches.json"):
    path = os.path.join(str(folder), name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(data if isinstance(data, str) else json.dumps(data))
    return path


def _taken(**kw):
    return SimpleNamespace(**{**dict(files=0, matches=0, new=0, undeleted=[], script=7, foreign=[], unreadable=[]), **kw})


def _greens(g, playing=False):
    return [text for level, text in matchguide.news(g, playing) if level == "ok"]


# ---------------------------------------------------------------------------- the steps
def test_one_step_at_a_time_and_none_before_the_last_looks_checked():
    g = Guide()
    seen = []
    for _i in range(20):
        seen.append(g.step)
        g.copied = g.address = g.opened = True
        assert not _greens(g) and matchguide.title(g) == i18n._(matchguide.TITLES[g.step])
        if g.step == "browser":
            assert not g.can_go_on()                     # the steps after it depend on the choice
            g.go_on()
            assert g.step == "browser"
            g.choose("edge")
        g.go_on()
    assert tuple(dict.fromkeys(seen)) == STEPS and g.step == "wait" and g.waits()
    for _i in range(20):
        g.go_back()
    assert g.step == STEPS[0] and g.browser == "edge"


@pytest.mark.parametrize("saved", [None, {}, [], "wait", {"browser": 3, "step": 99}, {"browser": "netscape", "step": "wait"},
                                   {"step": "login"}, {"browser": ["chrome"], "step": ["wait"]}, {"browser": "edge", "step": "x"}])
def test_a_broken_place_starts_at_the_front(saved):
    g = Guide(saved)
    assert g.step == STEPS[0] and matchguide.title(g)


def test_it_goes_on_where_it_was_left_and_starts_anew_once_it_is_done():
    g = Guide()
    g.go_on()
    g.choose("firefox")
    g.go_on()
    again = Guide(json.loads(json.dumps(g.state())))
    assert (again.step, again.browser) == ("switch", "firefox")
    again.took(_taken(files=1, matches=3, new=3))
    assert again.state() == {"browser": "firefox", "step": STEPS[0]}


def test_the_switch_has_a_step_of_its_own_and_both_names_for_chrome_and_edge():
    for browser, _name in matchguide.BROWSERS:
        g = Guide({"browser": browser, "step": "switch"})
        words = " ".join(matchguide.points(g))
        if browser != "firefox":
            assert "Allow User Scripts" in words and "Developer mode" in words
        address = matchguide.SWITCH[browser][0]
        assert address in words and bool(address) is (browser != "other")
    assert "Schritt 3" in matchguide.HELP[0] and STEPS[2] == "switch"          # … and it is the first thing to look at


def test_the_place_stays_on_this_pc_and_out_of_a_shared_backup(tmp_path):
    data = {**config.DEFAULTS, "official_guide": {"browser": "edge", "step": "login"}, "official_dir": "D:/x"}
    config.export_settings(data, str(tmp_path / "s.json"))
    out = json.loads((tmp_path / "s.json").read_text(encoding="utf-8"))
    assert "official_guide" not in out and "official_dir" not in out


# ---------------------------------------------------------------------------- what makes it green
def _look(g, folder, store):
    return g.took(official.take_downloads(str(folder), str(store), T0))


@pytest.fixture
def place(tmp_path):
    (tmp_path / "dl").mkdir()
    return tmp_path / "dl", tmp_path / "official.jsonl"


def _data(n, script=7):
    from test_official import entry, export
    return export(*[entry(T0 - 5000 - 900 * i) for i in range(n)], script=script)


def test_only_a_file_that_was_read_is_green(place):
    folder, store = place
    g = Guide({"browser": "chrome", "step": "wait"}, script=7)
    g.page_opened(True)
    g.copied = True
    for i in range(100):
        g.tick(i * 4.0, False)
    assert not _look(g, folder, store) and not _greens(g)
    foreign = _write(folder, {"format": "something"}, "fogscout-matches (1).json")
    assert not _look(g, folder, store) and not _greens(g) and os.path.exists(foreign)
    assert any("fogscout-matches (1).json" in t for level, t in matchguide.news(g) if level == "warn")
    os.remove(foreign)
    path = _write(folder, _data(12))
    assert _look(g, folder, store) and not os.path.exists(path)
    assert _greens(g) == [i18n._("{n} Matches gelesen, davon {new} neu.", n=12, new=12)] and not g.waits()
    assert matchguide.title(g) == i18n._("Geschafft")


def test_known_matches_and_an_empty_page_are_said_for_what_they_are(place):
    folder, store = place
    _write(folder, _data(3))
    official.take_downloads(str(folder), str(store), T0)
    _write(folder, _data(3))
    g = Guide({"browser": "chrome", "step": "wait"})
    assert _look(g, folder, store) and _greens(g) == [i18n._("{n} Matches gelesen. Alle waren schon bekannt.", n=3)]
    _write(folder, _data(0))
    g = Guide({"browser": "chrome", "step": "wait"})
    assert _look(g, folder, store) and "0" not in _greens(g)[0]


def test_a_half_written_file_waits_for_the_next_look(place):
    folder, store = place
    g = Guide({"browser": "chrome", "step": "wait"})
    path = _write(folder, '{"format": "fogscout-mat')
    assert not _look(g, folder, store) and matchguide.news(g) == []              # once is nothing to report
    assert not _look(g, folder, store) and matchguide.news(g)[0][0] == "warn"
    _write(folder, _data(2), os.path.basename(path))
    assert _look(g, folder, store) and len(_greens(g)) == 1


def test_a_file_that_cannot_be_deleted_is_told_once():
    g = Guide({"browser": "chrome", "step": "wait"}, script=7)
    stuck = dict(files=1, matches=4, undeleted=[("x", "locked")])
    assert g.took(_taken(new=4, **stuck))
    first = matchguide.news(g)
    assert [level for level, _t in first] == ["ok", "warn"]
    assert not g.took(_taken(new=0, **stuck)) and matchguide.news(g) == first     # read again: no other news


def test_an_old_script_is_green_and_says_so():
    g = Guide({"browser": "chrome", "step": "wait"}, script=7)
    g.took(_taken(files=1, matches=4, new=4, script=5))
    assert [level for level, _t in matchguide.news(g)] == ["ok", "warn"]


def test_a_newer_script_is_not_called_old():
    g = Guide({"browser": "chrome", "step": "wait"}, script=7)
    g.took(_taken(files=1, matches=4, new=4, script=9))
    assert [level for level, _t in matchguide.news(g)] == ["ok"]


def test_who_stopped_at_tampermonkey_in_an_older_version_goes_on_there():
    g = Guide({"browser": "edge", "step": "tampermonkey"})
    assert (g.step, g.browser) == ("browser", "edge") and matchguide.points(g)


def test_the_browser_is_chosen_and_tampermonkey_opened_on_one_page(app):
    """Test round 1.65: the click on the browser led to nothing one could see, and „Tampermonkey öffnen“ was not found."""
    g = app._mguide
    g.go_to("browser")
    app._match_guide_show()
    assert ("open", "tampermonkey") not in app.win.acts and matchguide.points(g) == []
    app.win.acts["browser", "chrome"].click()
    app._match_guide_show()
    b = app.win.acts["open", "tampermonkey"]
    assert g.step == "browser" and b.isEnabled() and b.text() == "Tampermonkey öffnen" and matchguide.points(g)
    app.game = SimpleNamespace(rect=(0, 0, 10, 10))
    app._match_guide_show()
    b = app.win.acts["open", "tampermonkey"]
    assert not b.isEnabled() and b.text() == "Tampermonkey öffnen (nach dem Spiel)"
    for step in STEPS[:-1]:
        app.at(step)
        assert app.win.on.text() == "Weiter"


def test_a_file_that_comes_early_leads_to_the_end():
    g = Guide({"browser": "chrome", "step": "tampermonkey"})
    assert g.took(_taken(files=1, matches=4, new=4)) and g.step == "wait" and _greens(g)


# ---------------------------------------------------------------------------- nothing arrives
def test_the_help_comes_after_two_minutes_outside_the_game():
    g = Guide({"browser": "chrome", "step": "wait"})
    g.page_opened(True)
    clock = 0.0
    g.tick(clock, False)

    def wait(seconds, playing=False):
        nonlocal clock
        for _i in range(int(seconds)):
            clock += 1.0
            g.tick(clock, playing)
    wait(100)
    clock += 7200                                             # the PC slept
    g.tick(clock, False)
    g.tick(clock - 500, False)                                # a clock that goes back
    g.tick(clock, False)
    assert not g.help_due()
    g.page_opened(True)                                       # opened again: it counts from there
    wait(119)
    assert not g.help_due()
    wait(600, playing=True)
    assert not g.help_due()
    wait(1)
    assert g.help_due()
    g.took(_taken(files=1, matches=1, new=1))
    assert not g.help_due()


def test_the_help_comes_at_once_when_the_page_did_not_open():
    g = Guide({"browser": "chrome", "step": "wait"})
    g.page_opened(False)
    assert g.help_due() and matchguide.news(g)[0][0] == "err"


def test_the_help_names_the_folder_and_what_is_wrong_with_it(tmp_path):
    lines = matchguide.help_points(str(tmp_path), matchguide.folder_problem(str(tmp_path)))
    assert [level for level, _t in lines] == [""] * len(matchguide.HELP) and str(tmp_path) in lines[-1][1]
    gone = str(tmp_path / "gone")
    lines = matchguide.help_points(gone, matchguide.folder_problem(gone))
    assert lines[0][0] == "err" and gone in lines[0][1]
    file = tmp_path / "file"
    file.write_text("x")
    assert matchguide.folder_problem(str(file)) in ("gone", "closed")


# ---------------------------------------------------------------------------- connected to the program
class _Board:
    text = ""

    def clipboard_set(self, text):
        self.text = text


@pytest.fixture
def qapp(monkeypatch):
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    monkeypatch.setenv("QT_QPA_PLATFORM", os.environ.get("QT_QPA_PLATFORM", "offscreen"))
    from fogscout import qt_app
    return qt_app.application()                   # with the program's font: what runs later in this process measures with it


@pytest.fixture
def app(qapp, tmp_path, monkeypatch):
    """The program's part of it, without the program: its window is the real one."""
    import shiboken6
    from PySide6.QtCore import Qt
    from fogscout import app_stats, launch, qt_theme, qt_window
    from fogscout.official import FolderWatch, OpenAfterGame
    monkeypatch.setattr(qt_theme, "_zoom", qt_theme.current_zoom())
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    palette = qapp.palette()

    class App(app_stats.StatsTab):
        def __init__(self):
            self.settings = config.Settings(str(tmp_path / "settings.json"))
            self.data_dir, self.root = str(tmp_path), _Board()
            self.qt = qt_window.MainWindow(self._qt_post)
            self.qt.setAttribute(Qt.WA_DontShowOnScreen)              # it may be larger than the screen
            self.qt.apply_theme(True, 1.0)
            self.qt.resize(1100, 760)
            self.qt.show()
            self.game, self.simulate, self._mguide = None, False, None
            self._off_open = self._session_end = self._off_remind = OpenAfterGame()
            self._off_watch, self._off_next, self._off_fast_until = FolderWatch(), 0.0, 0.0
            self._off_script, self._off_told = 0, set()
            self.opened, self.logs, self.asked, self.toasts, self.said = [], [], [], [], []
            self.nb = SimpleNamespace(select=lambda: "")
            self.tab_stats = self.tab_settings = "x"

        def _qt_post(self, action, arg=None):
            if action == "mguide":
                self._match_guide_act(*arg)

        def _save_soon(self):
            pass

        def _log(self, text, kind=""):
            self.logs.append((text, kind))

        def _inform(self, *a):
            self.said.append(a)

        def _official_toast(self, text):
            self.toasts.append(text)

        def _qt_file(self, mode, title, initial, callback):
            self.asked.append((mode, initial, callback))

        @property
        def win(self):
            return self.qt.match_guide

        def at(self, step, browser="chrome"):
            self._mguide.choose(browser)
            self._mguide.go_to(step)
            self._match_guide_show()
            return self.win.acts
    a = App()
    monkeypatch.setattr(app_stats, "find_game_window", lambda: None)       # (a real one may be open on this PC)
    monkeypatch.setattr(launch, "open_url", lambda url, *x, **k: a.opened.append(url) or True)
    a._match_guide_open()
    yield a
    a.qt.close_match_guide()
    a.qt.hide()
    shiboken6.delete(a.qt)
    qapp.processEvents()
    qapp.setPalette(palette)


def test_while_dbd_runs_no_button_of_the_guide_opens_a_page(app):
    """Every step, every browser, the help too: each button is pressed, whatever it is for."""
    def press_all():
        pressed = set()
        for browser, _name in matchguide.BROWSERS:
            for step in STEPS:
                app._mguide.page_opened(False)                # the help is on display
                for act in list(app.at(step, browser)):
                    for press in (lambda: app._qt_post("mguide", act),         # on its way when the game started
                                  lambda: app.win.acts[act].click()):
                        app._mguide.page_opened(False)
                        app.at(step, browser)
                        if act in app.win.acts:
                            press()
                            pressed.add(act)
        return {value for what, value in pressed if what == "open"}
    app.game = SimpleNamespace(rect=(0, 0, 10, 10))
    assert press_all() == set(matchguide.LINKS) and app.opened == []
    app.at("login")
    assert not app.win.acts["open", "stats"].isEnabled()
    assert ("warn", i18n._(matchguide.AFTER_GAME)) in matchguide.news(app._mguide, True)
    app.game = None
    app._official_tick()                                      # the game ended: free again without a click
    assert app.win.acts["open", "stats"].isEnabled()
    press_all()
    assert set(app.opened) == set(matchguide.LINKS.values())


def test_the_simulation_is_no_game(app):
    app.game, app.simulate = SimpleNamespace(), True
    app.at("login")["open", "stats"].click()
    assert app.opened == [official.URL]


def test_the_last_step_looks_every_three_seconds_only_while_it_is_seen_and_no_game_runs(app, monkeypatch):
    from fogscout import app_stats
    now, looks = [T0], []
    monkeypatch.setattr(app_stats.time, "time", lambda: now[0])
    monkeypatch.setattr(app, "_official_take", lambda: looks.append(now[0]))

    def looked(seconds=60):
        looks.clear()
        for _i in range(seconds * 4):
            now[0] += 0.25
            app._official_tick()
        return len(looks)
    app.at("login")
    looked()
    assert looked() <= 3
    app._off_next = now[0] + 19
    app.at("wait")
    assert looked(4) == 1                                     # at once, not when the slow beat is over
    assert 18 <= looked() <= 21
    app.game = SimpleNamespace()
    assert looked() <= 4
    app.game = None
    app.qt.hide()                                             # in the notification area
    looked(20)
    assert looked() <= 3
    app.qt.show()
    assert looked() >= 18
    app._mguide.took(_taken(files=1, matches=1, new=1))
    looked(20)
    assert looked() <= 3


def test_a_file_in_the_folder_makes_the_open_guide_green(app):
    app.at("switch")
    _write(app._official_folder(), _data(5))
    app._off_next = 0.0
    app._official_tick()
    app._official_tick()
    assert app._mguide.step == "wait" and _greens(app._mguide) and app.win.pic.done
    assert app.settings.get("official_guide")["step"] == STEPS[0]
    assert [t for t in app.toasts if "5" in t]                # the message as before


def test_the_folder_is_chosen_in_the_help_and_given_back(app, tmp_path):
    other = tmp_path / "other"
    other.mkdir()
    foreign = _write(other, '{"a": 1}', "mine.json")
    _write(other, _data(4))
    app._mguide.page_opened(False)
    app.at("wait")["folder", None].click()
    mode, _initial, chosen = app.asked[0]
    assert mode == "dir" and app.settings.get("official_dir") == ""            # not answered (or cancelled): as it was
    app._off_next = time.time() + 19
    chosen(str(other))
    assert app.settings.get("official_dir") == os.path.normpath(str(other)) and app._off_next == 0.0
    assert ("folder", "") in app.win.acts
    app._official_tick()
    assert _greens(app._mguide) and open(foreign).read() == '{"a": 1}' and sorted(os.listdir(other)) == ["mine.json"]
    app._match_guide_act("folder", "")
    assert app.settings.get("official_dir") == ""
    app._match_guide_folder(official.downloads_dir())                          # Windows' own one is no choice
    assert app.settings.get("official_dir") == ""


def test_a_chosen_folder_that_is_gone_is_said_at_once(app, tmp_path):
    app.settings.set("official_dir", str(tmp_path / "stick"))
    app.at("wait")
    assert ("folder", None) in app.win.acts and ("folder", "") in app.win.acts
    (tmp_path / "stick").mkdir()
    app._mguide_look = 0.0
    app._official_tick()
    assert ("folder", None) not in app.win.acts


def test_the_script_is_installed_by_its_link_and_never_looks_checked(app, monkeypatch):
    """FSC-0094: the link is the first button, copying the second; the program only opens the address."""
    from fogscout import launch
    acts = app.at("script")
    assert list(acts) == [("open", "script"), ("script", None)]
    acts["open", "script"].click()
    assert app.opened == [official.SCRIPT_URL] and not _greens(app._mguide) and app._mguide.step == "script"
    assert matchguide.news(app._mguide)[0] == ("", i18n._(matchguide.COPY_NOTE))
    for broken in (lambda url: False, lambda url: 1 / 0):
        monkeypatch.setattr(launch, "open_url", broken)
        app.win.acts["open", "script"].click()
        assert matchguide.news(app._mguide)[0] == ("err", i18n._(matchguide.NOT_OPENED))
        app.win.acts["script", None].click()                  # the other way: what to do with it now
        assert matchguide.news(app._mguide)[0] == ("", i18n._(matchguide.COPIED)) and not _greens(app._mguide)
    g = app._mguide
    g.took(_taken(files=1, matches=4, new=4, script=0))
    app.at("wait")
    assert not app.win.acts                                    # up to date: nothing to install
    g.script = 7
    for version, sentences in ((6, 1), (5, 1), (4, 2)):       # up to 4 it had another name: the new one comes beside it
        g.result = None
        g.took(_taken(files=1, matches=4, new=4, script=version))
        assert [level for level, _t in matchguide.news(g)] == ["ok"] + ["warn"] * sentences
    assert "DbD Map Scout – match export" in matchguide.news(g)[-1][1]
    g.result = matchguide.Result(4, 4, old_script=True)
    assert ("open", "script") in app.at("wait")                # outdated: the link is there at once, and says when it fails
    app.win.acts["open", "script"].click()
    assert [level for level, _t in matchguide.news(g)] == ["ok", "warn", "err"]


def test_the_button_of_the_settings_opens_the_script_but_never_while_dbd_runs(app, monkeypatch):
    from fogscout import app_stats, launch
    app.game = SimpleNamespace(rect=(0, 0, 10, 10))
    app._official_install_script()
    assert app.opened == [] and app.said == [(i18n._("Skript installieren"), i18n._(matchguide.AFTER_GAME))]
    app._official_copy_script()                               # copying opens nothing: it goes on
    assert "==UserScript==" in app.root.text and app.opened == []
    app.game = None
    monkeypatch.setattr(app_stats, "find_game_window", lambda: SimpleNamespace())        # started this very second
    app._official_install_script()
    app._match_guide_link("stats")
    assert app.opened == [] and app.said[-1][1] == i18n._(matchguide.AFTER_GAME)
    monkeypatch.setattr(app_stats, "find_game_window", lambda: None)
    app._official_install_script()
    assert app.opened == [official.SCRIPT_URL] and "Installieren" in app.said[-1][1]
    monkeypatch.setattr(launch, "open_url", lambda url: 1 / 0)
    app._official_install_script()
    assert app.said[-1][1] == i18n._(matchguide.NOT_OPENED) and app.logs


def test_the_script_and_the_addresses_are_copied(app, monkeypatch):
    app.at("script")["script", None].click()
    assert "==UserScript==" in app.root.text and app._mguide.copied is True
    for step, browser, text in (("browser", "edge", matchguide.SITE), ("switch", "edge", "edge://extensions"),
                                ("switch", "firefox", "about:addons"), ("login", "edge", official.URL)):
        next(b for a, b in app.at(step, browser).items() if a[0] == "copy").click()
        assert app.root.text == text and app._mguide.address and app._mguide.copied is None
        app._mguide.go_back()
        assert not app._mguide.address
    monkeypatch.setattr(official, "SCRIPT", "missing.js")
    app.at("script")["script", None].click()
    assert app._mguide.copied is False and matchguide.news(app._mguide)[0][0] == "err" and app.logs


def test_a_page_that_does_not_open_brings_the_help(app, monkeypatch):
    from fogscout import launch
    for broken in (lambda url: False, lambda url: 1 / 0):
        monkeypatch.setattr(launch, "open_url", broken)
        app.at("login")["open", "stats"].click()
        assert app._mguide.opened is False
        app.at("wait")
        assert ("step", "switch") in app.win.acts


def test_closing_keeps_the_step_and_opening_again_goes_on_there(app):
    app.at("script", "edge")
    app.win.close_btn.click()
    assert app._mguide is None and app.win is None and app._match_guide_tick() is False
    app._match_guide_open()
    assert (app._mguide.step, app._mguide.browser) == ("script", "edge")
    first = app.win
    app._match_guide_open()                                   # already open: the same one
    assert app.win is first


def test_the_keyboard_goes_through_it(app, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    win = app.win
    _settle(qapp)
    assert app.qt.focusWidget() is win.on
    QTest.keyClick(win.on, Qt.Key_Return)
    assert app._mguide.step == "browser" and not win.on.isEnabled() and app.qt.focusWidget() is win.back
    win.acts["browser", "edge"].click()
    win.acts["browser", "edge"].click()                       # once more: still the chosen one
    assert win.on.isEnabled() and win.acts["browser", "edge"].isChecked()
    win.acts["browser", "edge"].setFocus()
    QTest.keyClick(win.acts["browser", "edge"], Qt.Key_Return)                 # Enter goes on, wherever the focus is
    assert app._mguide.step == "switch"
    QTest.keyClick(app.qt.focusWidget(), Qt.Key_Escape)
    assert app._mguide is None and app.settings.get("official_guide") == {"browser": "edge", "step": "switch"}


# ---------------------------------------------------------------------------- in the main window (FSC-0124)
def _settle(qapp):
    for _i in range(6):
        qapp.processEvents()


def test_it_is_a_card_over_the_page_and_no_window(app, qapp):
    """The page stays below it, darkened; no other window opens, and a click beside the card does nothing."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    app.win.leave()
    _settle(qapp)
    before = {id(w) for w in qapp.topLevelWidgets() if w.isVisible()}            # what other tests left behind
    page = app.qt.current_key()
    app._match_guide_open()
    win = app.win
    _settle(qapp)
    tops = [w for w in qapp.topLevelWidgets() if w.isVisible() and id(w) not in before]
    assert not win.isWindow() and win.window() is app.qt and not app.qt.dialogs and tops == []
    assert win.geometry() == app.qt.centralWidget().rect() and app.qt.current_key() == page
    left, top = win.card.x(), win.card.y()
    assert left == win.width() - win.card.geometry().right() - 1 and abs(top - (win.height() - win.card.geometry().bottom() - 1)) <= 1
    below = app.qt.centralWidget().childAt(QPoint(20, 300))
    assert below is win                                       # the mouse does not reach the page
    QTest.mouseClick(win, Qt.LeftButton, Qt.NoModifier, QPoint(5, 5))
    assert win.isVisible() and app._mguide.step == STEPS[0]


def test_all_steps_have_one_size(app, qapp):
    """The card does not jump from step to step where there is room."""
    app.qt.resize(1708, 1389)
    _settle(qapp)
    seen = set()
    for step in STEPS:
        app.at(step)
        _settle(qapp)
        seen.add((app.win.card.geometry().getRect(), app.win.foot.geometry().getRect()))
        assert app.win.pic.isVisible() and app.win.area.verticalScrollBar().maximum() == 0
    assert len(seen) == 1


def test_going_to_the_browser_and_back_changes_nothing(app, qapp):
    """Another program in front, minimised, in the notification area, DBD in front: the same step, the same card."""
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication
    app.at("switch", "edge")
    win = app.win
    win.acts["copy", "switch"].setFocus()
    for away, back in ((lambda: QApplication.sendEvent(app.qt, QEvent(QEvent.WindowDeactivate)),
                        lambda: QApplication.sendEvent(app.qt, QEvent(QEvent.WindowActivate))),
                       (app.qt.showMinimized, app.qt.showNormal), (app.qt.hide, app.qt.show),
                       (lambda: setattr(app, "game", SimpleNamespace(rect=(0, 0, 10, 10))), lambda: setattr(app, "game", None))):
        away()
        _settle(qapp)
        app._match_guide_tick()
        back()
        _settle(qapp)
        app._match_guide_tick()
        assert app.win is win and win.isVisible() and (app._mguide.step, app._mguide.browser) == ("switch", "edge")
        assert app.qt.focusWidget() is win.acts["copy", "switch"]


def test_the_keys_stay_in_the_guide(app, qapp):
    """Tab goes round in its buttons, down and up scroll; the focus goes back to where it was."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    app.win.leave()
    app.qt.show_page("maps")
    _settle(qapp)
    app.qt.maps.search.setFocus()
    app._match_guide_open()
    win = app.win
    app._mguide.page_opened(False)
    app.at("wait")
    app.qt.resize(560, 480)
    _settle(qapp)
    seen = []
    for _i in range(len(win.acts) + 4):
        QTest.keyClick(app.qt.focusWidget(), Qt.Key_Tab)
        seen.append(app.qt.focusWidget())
    stops = [*win.acts.values(), win.back, win.on, win.close_btn]
    assert set(seen) == set(stops) and seen[0] is seen[len(stops)]
    QTest.keyClick(app.qt.focusWidget(), Qt.Key_Backtab)
    assert app.qt.focusWidget() is seen[-2]
    page = app.qt.current_key()
    app.qt._go_by_hand(-1)                                    # back in the history: it belongs to the page below
    assert app.qt.current_key() == page and win.isVisible()
    bar = win.area.verticalScrollBar()
    win.acts["step", "switch"].setFocus()
    if bar.maximum():
        bar.setValue(0)
        QTest.keyClick(win.acts["step", "switch"], Qt.Key_Down)
        assert bar.value() > 0 and app.qt.focusWidget() is win.acts["step", "switch"]
    win.close_btn.setFocus()
    QTest.keyClick(win.close_btn, Qt.Key_Return)              # on the cross Enter closes
    assert app.win is None and app.qt.focusWidget() is app.qt.maps.search


def test_a_button_that_goes_leaves_the_keys_with_the_guide(app, qapp):
    """The step changes by itself when the file arrives: Esc has to work all the same."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    app.at("switch")["copy", "switch"].setFocus()
    _write(app._official_folder(), _data(5))
    app._off_next = 0.0
    app._official_tick()
    _settle(qapp)
    assert app._mguide.step == "wait" and app.win.isAncestorOf(app.qt.focusWidget())
    QTest.keyClick(app.qt.focusWidget(), Qt.Key_Escape)
    assert app.win is None and app._mguide is None


def test_another_page_or_the_search_puts_it_away_with_its_step(app, qapp):
    for what in (lambda: app.qt.nav_jump(1), app.qt.focus_search, lambda: app.qt.show_setup(True)):
        app.at("login", "firefox")
        what()
        assert app.win is None and app._mguide is None
        assert app.settings.get("official_guide") == {"browser": "firefox", "step": "login"}
        app.qt.palette.hide()
        app.qt.show_setup(False)
        app.qt.show_page("overview")
        _settle(qapp)
        app._match_guide_open()
        assert app._mguide.step == "login"


def test_it_and_the_other_cards_are_never_on_top_of_each_other(app, qapp):
    from fogscout import tour, whatsnew
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app.win.leave()
    app.qt.news.open(whatsnew.newest(root, "de", "2.0"), lambda: [])
    app._match_guide_open()
    assert app.qt.news.release is None and app.win.isVisible()
    app.win.leave()
    assert app.qt.tour.begin(tour.CHAPTERS[0])
    app._match_guide_open()
    assert not app.qt.tour.running() and app.win.isVisible()


def test_a_question_lies_over_it_and_it_stays(app, qapp):
    """MessageBox is a card in the window too: it comes on top, and afterwards the guide is as it was."""
    win = app.win
    box = app.qt.message
    box.ask("Titel", "Frage?", True)
    _settle(qapp)
    assert box.isVisible() and win.isVisible() and app.qt.childAt(box.mapTo(app.qt, box.rect().center())) is not win
    box.hide()
    assert win.isVisible() and app._mguide.step == STEPS[0]


def test_a_new_look_keeps_it_open(app, qapp):
    app.at("switch")
    was = app.win.card.width()
    app.qt.apply_theme(False, 1.5)
    _settle(qapp)
    assert app.win.isVisible() and app.win.card.width() > was and app._mguide.step == "switch"


# ---------------------------------------------------------------------------- the window
def _states():
    for step in STEPS:
        for browser in ("chrome", "firefox", "other") if step == "switch" else ("chrome",):
            yield f"{step} {browser}", step, browser, False, None
    yield "login in the game", "login", "chrome", True, None
    yield "script in the game", "script", "chrome", True, None
    yield "script copied", "script", "chrome", False, lambda g: setattr(g, "copied", True)
    yield "script did not open", "script", "chrome", False, lambda g: setattr(g, "no_script_page", True)
    yield "help", "wait", "chrome", False, lambda g: g.page_opened(False)
    yield "old script copied", "wait", "chrome", True, lambda g: (
        g.took(_taken(files=1, matches=30, new=12, script=3)), setattr(g, "copied", True))
    yield "read", "wait", "chrome", False, lambda g: g.took(_taken(files=1, matches=30, new=12, script=3, undeleted=[("a", "b")]))


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("lang", LANGS)
def test_every_step_fits_from_the_smallest_window_on(qapp, lang, zoom, monkeypatch):
    from PySide6.QtCore import QPoint, QRect, Qt
    from PySide6.QtGui import QFontDatabase
    from PySide6.QtWidgets import QWidget
    from layoutfit import cut_on, misfits
    from fogscout import qt_matchguide, qt_theme
    fonts = os.path.join(os.environ.get("WINDIR", "C:/Windows"), "Fonts")
    for name in ("segoeui.ttf", "seguisb.ttf", "segoeuib.ttf", "msyh.ttc", "YuGothM.ttc", "malgun.ttf"):
        QFontDatabase.addApplicationFont(os.path.join(fonts, name))
    was, old = i18n.current(), (qt_theme.current_dark(), qt_theme.current_zoom())
    faults = []
    try:
        i18n.set_language(lang)
        qt_theme.set_dark(True, zoom)
        host = QWidget()
        host.setAttribute(Qt.WA_DontShowOnScreen)
        host.show()
        win = qt_matchguide.MatchGuideLayer(host, host, lambda *a: None)
        win.setStyleSheet(qt_theme.stylesheet(True, zoom))
        win.open()
        for name, step, browser, playing, prepare in _states():
            g = Guide({"browser": browser, "step": step}, stored=3, script=7)
            if prepare:
                prepare(g)
            win.show_guide(g, playing, "C:\\Users\\Beispiel\\Ein ziemlich langer Ordnername\\" + "Unterordner" * 5, "", True)
            for w, h in ((560, 480), (640, 900), (1000, 560), (1250, 708), (1708, 1389), (3440, 1440)):
                host.resize(w, h)
                for _i in range(3):
                    qapp.processEvents()
                bad = misfits(win.area.widget()) + cut_on(win.card)
                if not win.rect().contains(win.card.geometry()):
                    bad.append("the card is not in the window")
                for b in (win.back, win.on, win.close_btn):   # always in sight, whatever the step says
                    if not win.card.rect().contains(QRect(b.mapTo(win.card, QPoint(0, 0)), b.size())) or not b.isVisible():
                        bad.append(f"{b.text()} is not in sight")
                body = win.area.widget()
                if body.height() < body.layout().totalHeightForWidth(body.width()) - 1:
                    bad.append("the text is cut at the foot")
                if win.title.height() < win.title.heightForWidth(win.title.width()) - 1:
                    bad.append("the title is cut")
                scrolls = win.area.verticalScrollBar().maximum() > 0
                if scrolls and win.pic.isVisible():
                    bad.append("the picture takes the room the words need")
                if scrolls and h >= 700 and (w >= 1000 or name != "help"):        # only in a small window
                    bad.append("scrolls")
                if h > 1000 and not win.pic.isVisible():
                    bad.append("no picture although there is room")
                faults += [f"{name} {w}x{h}: {b}" for b in bad]
        win.shut()
        host.close()
    finally:
        i18n.set_language(was)
        qt_theme.set_dark(*old)
    assert faults == []


@pytest.mark.parametrize("look", ["dark", "light", "oled"])
def test_the_pictures_take_the_colours_of_the_theme_and_only_a_read_file_is_green(qapp, look, monkeypatch):
    from PySide6.QtGui import QColor
    from fogscout import qt_matchguide, qt_theme
    old = (qt_theme.current_dark(), qt_theme.current_zoom())
    try:
        qt_theme.set_theme("gold", look == "oled")
        qt_theme.set_dark(look != "light", 1.0)
        c = qt_theme.colours(look != "light")
        ok = QColor(c["ok"]).rgb()
        signs, glyph = [], qt_matchguide.Picture._glyph
        monkeypatch.setattr(qt_matchguide.Picture, "_glyph", lambda self, p, name, *a: (signs.append(name),
                                                                                        glyph(self, p, name, *a)))
        pic = qt_matchguide.Picture()
        pic.resize(340, 130)
        for step in STEPS:
            for done in (False, True):
                pic.show_step(step, done)
                signs.clear()
                img = pic.grab().toImage()
                seen = {img.pixel(x, y) for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)}
                assert len(seen) > 5 and (ok in seen) is (step == "wait" and done), (step, done)
                assert ("check" in signs) is (step == "wait" and done), (step, done)
    finally:
        qt_theme.set_theme("gold")
        qt_theme.set_dark(*old)


def test_the_browsers_look_like_a_choice_and_it_says_that_one_is_needed(app):
    """They were grey words without a frame, and „Weiter“ was dead without a word why."""
    from PySide6.QtWidgets import QLabel
    app._mguide.go_to("browser")
    app._match_guide_show()
    win, says = app.win, i18n._(matchguide.CHOOSE)
    words = lambda: [w.text() for w in win.area.widget().findChildren(QLabel)]          # noqa: E731
    offers = [b for (what, _v), b in win.acts.items() if what == "browser"]
    assert len(offers) == 4 and not any(b.isChecked() for b in offers) and not win.on.isEnabled()
    assert says in words() and says in win.on.toolTip()

    def frame(b):                                             # the colour of its left edge and of its ground, on the card's
        img = b.grab().toImage()
        return img.pixelColor(0, img.height() // 2), img.pixelColor(4, img.height() // 2)
    ground = win.area.widget().grab().toImage().pixelColor(1, win.area.widget().height() - 2)
    for b in offers:
        edge, inside = frame(b)
        assert edge != ground and inside != ground, b.text()
    offers[1].click()
    app._match_guide_show()
    offers = [b for (what, _v), b in app.win.acts.items() if what == "browser"]
    assert [b.isChecked() for b in offers] == [False, True, False, False] and win.on.isEnabled()
    assert says not in words() and says not in win.on.toolTip() and frame(offers[1]) != frame(offers[0])


def test_every_button_says_what_it_does(app):
    app._mguide.page_opened(False)
    for browser, _name in matchguide.BROWSERS:
        for step in STEPS:
            for b in [*app.at(step, browser).values(), app.win.back, app.win.on, app.win.close_btn]:
                assert (b.text() or b.accessibleName()) and b.toolTip(), (step, b.text())


@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def test_the_settings_open_it_and_the_old_ways_stay(app_root):
    from fogscout import tooltip
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    failed, seen = [], []

    def open_it():
        reg = app._qt_reg
        for key in ("st.more.off_guide", "st.more.install", "st.more.script", "st.more.resave", "st.more.structure",
                    "st.more.off_open", "st.more.off_notify"):
            assert key in reg, key
        reg["st.more.off_guide"].invoke()
        win = app.qt.match_guide
        assert win.isVisible() and app._mguide.step == STEPS[0] and tooltip.missing(app.ui_root) == []
        win.on.click()

    def look():
        win = app.qt.match_guide
        assert app._mguide.step == "browser" and ("browser", "edge") in win.acts
        width = win.card.width()
        app.qt.apply_theme(False, 1.5)                        # it follows the text size while it is open
        assert win.card.width() > width or win.card.width() == win.width() - 20
        win.leave()

    def closed():
        assert app._mguide is None and app.qt.match_guide is None
        assert app.settings.get("official_guide")["step"] == "browser"
        seen.append(1)

    def step(todo):
        try:
            todo[0]()
            app.root.after(400, lambda: step(todo[1:])) if todo[1:] else app.quit()
        except BaseException as e:                            # a failed check ends the program (else the loop runs on)
            failed.append(e)
            app.quit()
    app.root.after(300, lambda: step([open_it, look, closed]))
    app.run()
    if failed:
        raise failed[0]
    assert seen == [1]
