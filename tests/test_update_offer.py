"""1.57.180: what the look after the start does with a new release – pop-up (default) or installing by itself."""
import json
import os
import sys
import threading
import types
import urllib.error

import pytest

from fogscout import app_settings, config, relupdate
from fogscout.capture import GameWindow

import test_audit_app

app = test_audit_app.app                    # the fixture there: the whole program, simulated


def _rel(build=200):
    return relupdate.Release(build, "9.9", f"build-{build}", "FogScout-Setup-9.9.exe", "u", 1, "s", sha256="ab")


@pytest.fixture
def offer(app, monkeypatch):
    """The program with a visible window; downloads and installs are only noted, timers only run by hand."""
    app.loads, app.installs = [], []
    monkeypatch.setattr(app, "_release_download", lambda: app.loads.append(app._release.build))
    monkeypatch.setattr(app, "_release_install", lambda path, sha="": app.installs.append((path, sha)))
    monkeypatch.setattr(app, "_update_wait", lambda: None)
    monkeypatch.setattr(app, "_game_rect", lambda: None)
    app.qt.show()
    app.game = None
    return app


def _dbd():
    return GameWindow(1, "DeadByDaylight", 0, 0, 2560, 1440)


def _found(app, rel=None, quiet=True):
    app._update_checked("available", "Update", True, rel or _rel(), quiet)


def _ready(app):
    app._release_ready("setup.exe", "9.9", 200, "ab")


def test_the_pop_up_is_the_default_and_one_click_installs(offer, monkeypatch):
    fronts = []
    monkeypatch.setattr(offer.qt, "bring_to_front", lambda: fronts.append(1))
    _found(offer)
    title, _text, retry, ok, _danger, cancel, unasked = offer._qt_question
    assert unasked and not fronts                               # 1.57.181: it takes nobody's focus
    assert (title, ok, cancel) == ("Update verfügbar", "Installieren", "Später") and retry and not offer.loads
    offer._qt_refresh(force=True)
    assert offer.qt.message.cancel.text() == "Später"
    offer._qt_answer(True)
    assert offer.loads == [200] and offer.installs == []
    _ready(offer)
    assert offer.installs == [("setup.exe", "ab")] and offer._qt_question is None       # no second question


def test_later_asks_no_more_in_this_run_and_the_button_still_asks_twice(offer):
    _found(offer)
    offer._qt_answer(False)
    offer._update_due()
    assert offer._qt_question is None and offer.loads == []
    _found(offer, quiet=False)                                  # "Jetzt nach Updates suchen": the button, no pop-up
    assert offer._qt_question is None
    _ready(offer)
    assert offer._qt_question[0] == "Update installieren" and offer.installs == []


def test_automatic_installs_without_a_click_but_a_build_only_once(offer):
    offer.settings.set("update_auto", True)
    _found(offer)
    assert offer.loads == [200] and offer._qt_question is None
    _ready(offer)
    assert offer.installs == [("setup.exe", "ab")]
    with open(offer.settings.path, encoding="utf-8") as fh:
        assert json.load(fh)["update_tried"] == 200              # on disk before the setup starts
    _found(offer)                                               # the setup failed and started Fog Scout again
    assert offer.loads == [200] and "nicht durchgelaufen" in offer._qt_question[1]
    offer._qt_answer(False)
    _found(offer, _rel(201))
    assert offer.loads == [200, 201]


def test_automatic_asks_when_the_try_cannot_be_kept_on_disk(offer, monkeypatch):
    offer.settings.set("update_auto", True)
    _found(offer)
    monkeypatch.setattr(offer.settings, "save", lambda: False)
    _ready(offer)
    assert offer.installs == [] and offer._qt_question[0] == "Update verfügbar"


@pytest.mark.parametrize("auto", [False, True])
def test_nothing_happens_while_dbd_runs_and_it_follows_after_two_quiet_looks(offer, auto):
    offer.settings.set("update_auto", auto)
    offer.game = _dbd()
    _found(offer)
    offer._update_due()
    assert offer._qt_question is None and offer.loads == []
    offer.game = None
    offer._update_due()
    assert offer._qt_question is None and offer.loads == []      # DBD may only be starting again
    offer._update_due()
    assert bool(offer._qt_question) is not auto and offer.loads == ([200] if auto else [])


def test_the_pop_up_waits_behind_what_is_new(offer, monkeypatch):
    """Two questions on top of each other: the pop-up comes once the page is free."""
    monkeypatch.setattr(offer.qt, "_covered", lambda: True)
    _found(offer)
    for _n in range(3):
        offer._update_due()
    assert offer._qt_question is None and offer.loads == []
    monkeypatch.setattr(offer.qt, "_covered", lambda: False)
    offer._update_due()
    offer._update_due()
    assert offer._qt_question is not None and offer._qt_question[0] == "Update verfügbar"


def test_a_round_that_began_during_the_download_holds_the_installation(offer):
    offer.settings.set("update_auto", True)
    _found(offer)
    offer._hist = {"t": 1.0}
    _ready(offer)
    assert offer.installs == []
    offer._hist = None
    offer._update_due()
    offer._update_due()
    assert offer.installs == [("setup.exe", "ab")]


def test_switched_off_while_it_loads_the_pop_up_asks_instead(offer):
    offer.settings.set("update_auto", True)
    _found(offer)
    offer.settings.set("update_auto", False)
    _ready(offer)
    assert offer.installs == [] and offer._qt_question[0] == "Update verfügbar"


def test_in_the_notification_area_only_a_note_until_the_window_opens(offer, monkeypatch):
    notes = []
    monkeypatch.setattr(offer.toast, "show", lambda *a, **k: notes.append(a))
    offer.qt.hide()
    _found(offer)
    offer._update_due()
    assert len(notes) == 1 and offer._qt_question is None
    offer.qt.show()
    offer._update_due()
    assert offer._qt_question[0] == "Update verfügbar"


def test_a_small_window_shows_the_steps_instead_of_the_big_one(offer, monkeypatch):
    """1.57.181 (Saru: after a click on "Installieren" it looked as if nothing happened)."""
    _found(offer)
    offer._qt_answer(True)
    w = offer._upd_win
    assert w.isVisible() and not offer.qt.isVisible() and w.head.text() == "Wird heruntergeladen"
    offer._dispatch(("status_upd", "Lade Update … 35 %", 35, (52 * 1024 ** 2, 149 * 1024 ** 2)))
    assert w.percent.text() == "35 %" and w.share == 35 and w.step == 0 and w.line.text() == "52 von 149 MB"
    said = []
    monkeypatch.setattr(offer, "_release_install", lambda path, sha="": said.append((w.step, w.line.text()))
                        or offer.upd_status.set("nicht gestartet"))
    _ready(offer)
    assert said[0][0] == 2 and "schliesst sich" in said[0][1] and w.share == 100 and not w.percent.isVisible()
    assert w.failed and w.head.text() == "Update unterbrochen" and w.line.text() == "nicht gestartet"
    assert w.close_btn.isVisible() and w.retry_btn.isVisible()
    w.close_btn.click()
    assert offer._upd_win is None and offer.qt.isVisible() and not offer.toast.shown


def test_the_update_window_closed_early_brings_the_big_one_back_and_the_download_goes_on(offer):
    _found(offer)
    offer._qt_answer(True)
    offer._dispatch(("status_upd", "Lade Update … 35 %", 35))
    offer._upd_win.close()
    assert offer.qt.isVisible() and offer.toast.win.line.text() == "Lade Update … 35 %"
    offer._dispatch(("status_upd", "Lade Update … 40 %", 40))
    assert offer.toast.win.line.text() == "Lade Update … 40 %"
    offer.toast.close()                                         # clicked away: it stays away
    offer._dispatch(("status_upd", "Lade Update … 45 %", 45))
    assert offer.toast.win is None
    offer._release_failed("kein Netz")
    assert offer.toast.win.line.text() == "kein Netz" and offer.toast.win.state == "err" and offer._upd_agreed is None


def test_the_update_window_says_that_it_waits_and_hides_no_tray_start(offer, monkeypatch):
    from fogscout import restart
    _found(offer)
    offer._qt_answer(True)
    offer.game = _dbd()
    _ready(offer)
    assert offer.installs == [] and "sobald DBD" in offer._upd_win.line.text()
    started = []
    monkeypatch.setattr(app_settings, "IS_WIN", True)
    monkeypatch.setattr(restart, "_shell_open", lambda path, args: started.append(args) or True)
    offer._release_start("setup.exe", None)
    assert "/tray=1" not in started[0]                          # hidden behind this window, not in the tray
    offer._upd_win.close()


def test_no_at_the_windows_prompt_is_said_in_the_update_window(offer, monkeypatch):
    """1.57.201: nothing is reported while Windows asks; with "No" the window says why and Fog Scout stays."""
    class Start:
        state = "wait"

        def poll(self):
            return self.state

        def close(self):
            pass
    _found(offer)
    offer._qt_answer(True)
    waits, start = [], Start()
    monkeypatch.setattr(offer.root, "after", lambda ms, fn: waits.append(fn))

    def install(path, sha256=""):
        offer._upd_start, offer._release_busy = (start, type("H", (), {"close": lambda s: None})()), True
        offer.upd_status.set("Windows fragt")
        offer._release_wait(path)
    monkeypatch.setattr(offer, "_release_install", install)
    _ready(offer)
    assert "Mit „Ja“ geht es weiter" in offer._upd_win.line.text() and not offer._upd_win.failed
    assert offer._upd_win.head.text() == "Warten auf deine Zustimmung"
    start.state = "gone"
    waits.pop()()
    assert offer._upd_win.failed and "Administratorrechten" in offer._upd_win.line.text()
    assert not offer._quitting and offer._upd_start is None and not offer._release_busy
    offer._upd_win.close()


def _update_window(on_retry=None, zoom=1.0, version="9.9"):
    from fogscout.splash import UpdateWindow
    return UpdateWindow(version, True, zoom, None, on_retry)


def test_the_update_window_says_how_much_is_here_and_how_long_it_takes(offer, monkeypatch):
    """FSC-0119: from the speed of this download, not from its first seconds, and anew when it starts again."""
    from fogscout import splash
    now, mb = [100.0], 1024 ** 2
    monkeypatch.setattr(splash.time, "monotonic", lambda: now[0])
    w = _update_window()

    def at(t, got):
        now[0] = 100.0 + t
        w.say("x", 0, got, (got * mb, 100 * mb))
        return w.line.text()
    assert at(0, 0) == "0 von 100 MB" and at(1, 10) == "10 von 100 MB"
    assert at(4, 20) == "20 von 100 MB  ·  noch etwa 20 s"                      # 5 MB/s: 16 s, in steps of five
    assert at(200, 40) == "40 von 100 MB  ·  noch etwa 5 min"
    w.say("GitHub antwortet nicht – neuer Versuch 2 von 3 …")
    assert w.line.text().startswith("GitHub antwortet nicht")
    assert at(201, 5) == "5 von 100 MB" and at(211, 55) == "55 von 100 MB  ·  noch etwa 10 s"
    assert at(212, 100) == "100 von 100 MB"
    w.close()


def test_try_again_fetches_the_setup_or_starts_the_one_that_is_here(offer, monkeypatch):
    from fogscout import restart
    _found(offer)
    offer._qt_answer(True)
    w = offer._upd_win
    offer._release_failed("kein Netz")
    assert w.failed and w.retry_btn.isVisible() and w.focusWidget() is w.retry_btn
    monkeypatch.setattr(restart, "setup_still_ours", lambda *a: False)
    w.retry_btn.click()
    assert offer.loads == [200, 200] and offer._upd_win is w and not w.failed and not w.retry_btn.isVisible()
    asked = []
    monkeypatch.setattr(offer, "_release_install", lambda path, sha="": asked.append((path, sha))
                        or offer.upd_status.set("nicht gestartet"))
    _ready(offer)
    assert w.failed and len(asked) == 1
    monkeypatch.setattr(restart, "setup_still_ours", lambda path, sha, folder: sha == "ab" and path.startswith(folder))
    w.retry_btn.click()                                         # "Nein" at Windows' prompt: nothing is fetched again
    assert offer.loads == [200, 200] and len(asked) == 2 and asked[1][1] == "ab" and w.failed
    offer._release_busy = True                                  # one download at a time, whatever is clicked
    w.retry_btn.click()
    assert offer.loads == [200, 200] and len(asked) == 2
    offer._release_busy = False
    w.close()


@pytest.mark.parametrize("zoom", [0.9, 1.0, 1.5])
def test_the_update_window_fits_its_words_in_every_language(offer, zoom):
    from PySide6.QtWidgets import QApplication, QLabel, QPushButton
    from fogscout import i18n
    from fogscout.i18n import _
    from fogscout.splash import MARGIN
    before = i18n.current()
    try:
        for code in i18n.CODES:
            i18n.set_language(code)
            w = _update_window(lambda: None, zoom)
            w.show()
            for words in ("", _("Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind."),
                          _("Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter."), None):
                if words is None:
                    w.fail(_("Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). "
                             "Erneut versuchen oder das Setup selbst starten:\n{path}", path="C:\\Ordner" * 12))
                else:
                    w.say(words, 1)
                QApplication.processEvents()
                w.layout().activate()
                shown = [x for x in w.findChildren(QLabel) + w.findChildren(QPushButton) if x.isVisible()]
                for x in shown:
                    assert w.rect().adjusted(MARGIN, MARGIN, -MARGIN, -MARGIN).contains(x.geometry()), (code, x.text())
                    if isinstance(x, QLabel) and x.wordWrap():
                        assert x.heightForWidth(x.width()) <= x.height(), (code, x.text())
                    else:
                        assert x.sizeHint().width() <= x.width(), (code, x.text())
                rows = [x.geometry() for x in shown]
                assert not any(a.intersects(b) for i, a in enumerate(rows) for b in rows[i + 1:]), code
            w.close()
    finally:
        i18n.set_language(before)


def test_a_failed_look_after_the_start_is_tried_again_then_logged(offer, monkeypatch):
    """1.57.181: started with Windows the network may not be there yet – one look only, nothing said, no update."""
    waits, looks, logs = [], [], []
    monkeypatch.setattr(offer, "check_update", lambda quiet=False: looks.append(quiet))
    monkeypatch.setattr(offer.root, "after", lambda ms, fn=None, *a: (waits.append(ms), fn()))
    monkeypatch.setattr(offer, "_log", lambda msg, kind="": logs.append(msg))
    for _n in offer.RELEASE_RETRY_MS:
        offer._update_checked("error", "kein Netz", False, None, True)
    assert waits == list(offer.RELEASE_RETRY_MS) and looks == [True] * len(waits) and not logs
    offer._update_checked("error", "kein Netz", False, None, True)
    assert logs == ["kein Netz"] and len(looks) == len(waits)
    offer._update_checked("error", "kein Netz", False, None, False)             # by a click: said at once, no retry
    assert len(logs) == 2 and len(looks) == len(waits)


class _Looks(app_settings.SettingsTab):
    """Only what the answer of a look touches – without the whole program, so it runs under Windows too."""

    def __init__(self):
        self.looks, self.waits, self.logs = [], [], []
        nothing = lambda *a, **k: None                                           # noqa: E731
        self.upd_btn = self.upd_status = self.upd_apply_btn = types.SimpleNamespace(
            state=nothing, set=nothing, pack=nothing, pack_forget=nothing)
        self.root = types.SimpleNamespace(after=lambda ms, fn: (self.waits.append(ms), fn()))

    def check_update(self, quiet=False):
        self.looks.append(quiet)

    def _log(self, text, cat="System"):
        self.logs.append(text)


def test_a_failed_look_after_the_start_is_followed_by_three_more_at_most():
    """FSC-0049: PRIVACY.md and the rules say "up to three more tries" – that number stands here, it is not read from
    the program's list of waits. However often the look fails: three more, each after a wait, then only the log."""
    tab = _Looks()
    for _n in range(12):
        tab._update_checked("error", "kein Netz", False, None, True)
    assert tab.looks == [True, True, True] and len(tab.waits) == 3 and all(ms > 0 for ms in tab.waits)
    assert tab.logs == ["kein Netz"] * 9


class _Starts(app_settings.SettingsTab):
    """The look for a release as the program runs it – its own check_update, _update_look_begin and _update_checked;
    the thread runs at once, the event loop's turn is the call itself, the timers wait to be run by hand."""

    def __init__(self, root, mode):
        nothing = lambda *a, **k: None                                           # noqa: E731
        self.upd_btn = self.upd_status = self.upd_apply_btn = types.SimpleNamespace(
            state=nothing, set=nothing, pack=nothing, pack_forget=nothing)
        self.root_dir, self.logs, self.timers = root, [], []
        self.settings = {"auto_update": True, "update_auto": mode == "auto"}
        self.root = types.SimpleNamespace(after=lambda ms, fn: self.timers.append((ms, fn)))
        self.events = types.SimpleNamespace(put=self._turn)

    def _turn(self, ev):
        if ev[0] == "upd_check":
            self._update_checked(*ev[1:])
        else:
            assert ev[0] == "call"
            ev[1](*ev[2])

    def _log(self, text, cat="System"):
        self.logs.append(text)


def _offline(monkeypatch, failure):
    """GitHub cannot be reached: every request ends with ``failure``. Returns (the requests, relupdate's waits)."""
    asked, waits = [], []

    class Offline:
        def open(self, req, timeout=None):
            asked.append(req.full_url)
            raise failure
    monkeypatch.setattr(relupdate, "_opener", Offline)
    monkeypatch.setattr(relupdate, "SLEEP", waits.append)
    monkeypatch.setattr(app_settings, "frozen", lambda: True)
    monkeypatch.setattr(app_settings.threading, "Thread", lambda target, **k: types.SimpleNamespace(start=target))
    return asked, waits


FAILURES = [TimeoutError("timed out"), ConnectionResetError("reset"),
            urllib.error.URLError(TimeoutError("timed out")),
            urllib.error.HTTPError(relupdate.API, 504, "Gateway Time-out", {}, None)]


@pytest.mark.parametrize("failure", FAILURES, ids=["timeout", "reset", "no answer", "504"])
@pytest.mark.parametrize("mode", ["ask", "auto"])
def test_without_a_network_the_start_asks_github_four_times_and_no_more(tmp_path, monkeypatch, mode, failure):
    """FSC-0049: PRIVACY.md and the rules promise one look after the start and up to three more tries. Counted is
    what goes to GitHub – the look set to install by itself begins while the program loads, the other after the
    start; every later look is the program's own timer."""
    asked, waits = _offline(monkeypatch, failure)
    tab = _Starts(str(tmp_path), mode)
    if mode == "auto":
        tab._update_look_begin()
    else:
        tab.check_update(quiet=True)
    looks = 1
    while tab.timers:
        tab.timers.pop(0)[1]()
        looks += 1
    assert looks == 4 and asked == [relupdate.API] * 4 and waits == [] and len(tab.logs) == 1


def test_a_look_by_a_click_is_still_tried_again(tmp_path, monkeypatch):
    asked, waits = _offline(monkeypatch, TimeoutError("timed out"))
    tab = _Starts(str(tmp_path), "ask")
    tab.check_update()
    assert len(asked) == len(relupdate.RETRY_WAITS_S) + 1 and waits == list(relupdate.RETRY_WAITS_S)
    assert not tab.timers and len(tab.logs) == 1


@pytest.mark.parametrize("shown", [True, False])
def test_the_setup_is_told_when_the_program_was_in_the_notification_area(offer, monkeypatch, shown):
    from fogscout import restart
    started = []
    monkeypatch.setattr(app_settings, "IS_WIN", True)
    monkeypatch.setattr(restart, "_shell_open", lambda path, args: started.append(args) or True)
    offer.qt.setVisible(shown)
    assert offer._release_start("setup.exe", None)
    assert ("/tray=1" in started[0]) is not shown


def test_the_choice_is_kept_and_never_comes_from_a_file(offer, tmp_path):
    assert offer._update_mode() == "ask"
    for label, mode in (("Automatisch installieren", "auto"), ("Nicht suchen", "off"), ("Pop-up zeigen", "ask")):
        offer.update_mode_var.set(label)
        offer._update_mode_changed()
        assert offer._update_mode() == mode and offer.settings["auto_update"] is (mode != "off")
    path = tmp_path / "backup.json"
    path.write_text(json.dumps(dict(config.DEFAULTS, update_auto=True)), encoding="utf-8")
    assert config.read_backup(str(path), {})["update_auto"] is False
    assert config.reset_data({"update_auto": True})["update_auto"] is False


def test_the_installed_program_shows_the_choice_and_start_bat_the_tick_box(tmp_path, monkeypatch):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only")
    from fogscout.app import App
    from fogscout.app_qt import ui_state
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    for packed in (False, True):
        monkeypatch.setattr(app_settings, "frozen", lambda p=packed: p)
        a = App(str(tmp_path), simulate=str(tmp_path / "sim"))
        try:
            shown = {k: ui_state(a._qt_reg[k]).get("visible") for k in ("st.update", "st.update_mode")}
            assert shown == {"st.update": not packed, "st.update_mode": packed}
        finally:
            a.quit()


# 1.57.188 (Saru: an update set to install by itself should come "direkt beim Aufstarten", not after the window)
def _start(tmp_path, monkeypatch, look, tray=False, game=None, **settings):
    """The installed program from its first line to the first turns of the event loop; ``look`` stands for GitHub."""
    from fogscout import app_settings as mod, relupdate
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        if not os.path.exists(tmp_path / name):
            os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir(exist_ok=True)
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "update_auto": True, **settings}),
                                            encoding="utf-8")
    monkeypatch.setattr(mod, "frozen", lambda: True)
    monkeypatch.setattr(relupdate, "check", lambda _root, **_k: look())      # FSC-0049: retry=False comes with it
    monkeypatch.setattr(App, "_release_download", lambda self: self.__dict__.setdefault("loads", []).append(self._release.build))
    monkeypatch.setattr(App, "_game_rect", lambda self: setattr(self, "game", game))
    monkeypatch.setattr(App, "UPDATE_START_WAIT_S", 0.3 if look is _slow else 20)
    a = App(str(tmp_path), simulate=str(tmp_path / "sim"), start_in_tray=tray)
    a.__dict__.setdefault("loads", [])
    return a


def _new():
    return "available", "Update", True, _rel()


_LOOKED = threading.Event()         # FSC-0023: the test has seen the window – only now the slow GitHub answers


def _slow():
    """After the start in any case: with a fixed 1.5 s a PC that builds the program slower had the answer before the
    window's turn – then the update rightly comes first and the window waits."""
    _LOOKED.wait(60)
    return _new()


def _turns(app, until, seconds=60):
    import time
    end = time.monotonic() + seconds
    while not until() and time.monotonic() < end:
        app._poll()
        time.sleep(0.01)
    assert until()


@pytest.fixture
def start(tmp_path, monkeypatch):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only")
    apps = []
    _LOOKED.clear()

    def go(look, **k):
        apps.append(_start(tmp_path, monkeypatch, look, **k))
        return apps[-1]
    yield go
    _LOOKED.set()
    for a in apps:
        a.quit()


def test_automatic_installs_before_the_big_window_shows(start):
    app = start(_new)
    assert not app.qt.isVisible()
    _turns(app, lambda: app.loads)
    assert app.loads == [200] and app._upd_win.isVisible() and not app.qt.isVisible()
    app._release_failed("kein Netz")                            # nobody clicked: the program comes up by itself
    assert app._upd_win is None and app.qt.isVisible() and app.toast.win.line.text() == "kein Netz"


@pytest.mark.parametrize("case", ["current", "offline", "slow", "tried", "dbd", "ask"])
def test_the_big_window_shows_at_once_when_nothing_is_installed_first(start, case):
    looks = {"current": lambda: ("current", "aktuell", False, None), "offline": lambda: ("error", "kein Netz", False, None),
             "slow": _slow}
    app = start(looks.get(case, _new), game=object() if case == "dbd" else None,
                update_tried=200 if case == "tried" else 0, update_auto=case != "ask")
    assert app.qt.isVisible() and app._upd_win is None
    if case == "ask":
        assert app._upd_look is None                            # the pop-up has its own time after the start
        return
    _LOOKED.set()
    _turns(app, lambda: not app._upd_checking)
    assert app.qt.isVisible() and app._upd_win is None and app.loads == ([200] if case == "slow" else [])
    assert (app._qt_question is not None) is (case == "tried") and app._upd_retry == (1 if case == "offline" else 0)


def test_dbd_started_in_that_moment_brings_the_big_window(start):
    app = start(_new)
    app._game_rect = lambda: setattr(app, "game", object())
    _turns(app, lambda: not app._upd_checking)
    assert app.qt.isVisible() and app.loads == [] and app._upd_held


def test_started_in_the_notification_area_no_window_comes_up(start):
    app = start(_new, tray=True)
    app.qt.hide()                                               # without a tray (offscreen) it starts minimised
    _turns(app, lambda: app.loads)
    assert app._upd_win is None and not app.qt.isVisible() and app.toast.win is not None
