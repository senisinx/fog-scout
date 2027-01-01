"""An update, a reset or an import wants the program to end and it runs on: an open editor saves and asks as before."""
import json
import os
import sys
import threading
from types import SimpleNamespace
from unittest import mock

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import app_settings, config, paths, projectsave, restart  # noqa: E402
from fogscout.app_recordings import RecordingsTab  # noqa: E402
import test_editor_project as ep  # noqa: E402

clip, qapp, reg, pytestmark = ep.clip, ep.qapp, ep.reg, ep.pytestmark


class _Shell(RecordingsTab, app_settings.SettingsTab):
    """What the ways to an end touch of the program, with one open editor."""
    youtube = qt = None

    def __init__(self, win, folder):
        from PySide6.QtCore import QTimer
        self.win, self.data_dir, self.root_dir, self.said, self.blocked = win, str(folder), str(folder), [], ""
        self.settings = config.Settings(str(folder / "settings.json"))
        self.root = SimpleNamespace(after=lambda ms, f: QTimer.singleShot(ms, f) or 1, after_cancel=lambda _j: None)
        self.upd_status = SimpleNamespace(set=self.said.append)

    def _editors(self):
        return [self.win]

    def _update_blocked(self):
        return self.blocked

    def _inform(self, _title, text):
        self.said.append(text)

    def _log(self, *_a):
        pass

    def _no_bar_defaults(self, _data):
        pass

    def _release_start(self, _setup, _log):
        return False                                         # „Nein“ when Windows asks

    def quit(self):
        pytest.fail("it was to run on")


def _full(*_a):
    raise OSError("full")


def _update(app, m):
    m.setattr(restart, "setup_still_ours", lambda *_a: True)
    m.setattr(paths, "app_update_dir", lambda: None)
    m.setattr(restart, "held_setup", lambda path, _sha: mock.MagicMock(__enter__=lambda _s: path, __exit__=lambda *_a: False))
    return lambda: app._release_install("setup.exe", "0")


def _update_gone(app, _m):
    return lambda: app._release_install(os.path.join(app.data_dir, "gone.exe"), "0")


def _restart(app, _m):
    return app.apply_update


def _reset(app, _m):
    return app._reset_all_settings_go


def _reset_no_copy(app, m):
    m.setattr(config, "save_before_reset", _full)
    return app._reset_all_settings_go


def _reset_not_saved(app, m):
    m.setattr(app.settings, "save", lambda: False)
    return app._reset_all_settings_go


def _import(app, _m):
    return lambda: app._import_settings_go("x.json", config.copy.deepcopy(config.DEFAULTS))


def _import_no_copy(app, m):
    m.setattr(config, "save_before_reset", _full)
    return _import(app, m)


WAYS = (_update, _update_gone, _restart, _reset, _reset_no_copy, _reset_not_saved, _import, _import_no_copy)


@pytest.fixture
def shell(qapp, clip, tmp_path, reg, monkeypatch):
    monkeypatch.setattr(projectsave, "_REGISTRY", [reg])
    monkeypatch.setattr(restart, "spawn_helper", lambda _root: False)
    monkeypatch.setattr("fogscout.askai._blocked", False)
    wins = []

    def make(autosave):
        wins.append(ep._window(qapp, clip, tmp_path, reg, autosave=autosave))
        assert ep._idle(qapp, wins[0])
        return _Shell(wins[0], tmp_path)
    yield make
    for w in wins:
        try:
            w._closing_asked = True
            w.close()
        except RuntimeError:                                 # closed and deleted already
            pass


@pytest.mark.parametrize("way", WAYS, ids=lambda f: f.__name__.strip("_"))
def test_what_is_cut_after_it_is_saved_on_closing(shell, qapp, tmp_path, reg, monkeypatch, way):
    app = shell(True)
    go = way(app, monkeypatch)
    go()
    assert ep._pump(qapp, lambda: app.said and "Editor" not in app.said[-1], 30), app.said
    ep._cut(app.win, 4.0)
    app.win.close()                                          # at once: nothing was saved by itself yet
    assert app.win._closed and reg.wait_idle(30)
    name, = ep._files(tmp_path)
    assert len(json.loads(ep._read(os.path.join(ep._folder(tmp_path), name)))["parts"]) == 2


@pytest.mark.parametrize("way", [_update, _reset, _import], ids=lambda f: f.__name__.strip("_"))
def test_without_autosave_closing_asks_again(shell, qapp, monkeypatch, way):
    app = shell(False)
    way(app, monkeypatch)()
    assert ep._pump(qapp, lambda: app.said and "Editor" not in app.said[-1], 30), app.said
    ep._cut(app.win, 4.0)
    app.win.close()
    assert not app.win._closed and app.win.notice.key == "close"


def test_a_round_that_began_while_the_editors_were_secured(shell, qapp, reg):
    """The update waits for the editor's state; by then it may not go on any more."""
    app, gate = shell(False), threading.Event()
    reg.hook = lambda _slot, _n: gate.wait(60)
    try:
        ep._cut(app.win, 3.0)
        app.win.save_project()                               # the disk is slow
        app.apply_update()
        assert app._secure_job is not None
        app.blocked = "a round runs"
        gate.set()
        assert ep._pump(qapp, lambda: app.said[-1] == app.blocked, 30)
    finally:
        gate.set()
    ep._cut(app.win, 6.0)
    app.win.close()
    assert not app.win._closed and app.win.notice.key == "close"


def test_at_the_end_of_the_program_an_editor_asks_nothing():
    from fogscout.app import App
    win = SimpleNamespace(_closing_asked=False)
    app = mock.MagicMock(_quitting=False, exit_watchdog=False)
    app._editors.return_value = [win]
    app._quit_phase1.return_value = False
    App.quit(app)
    assert not win._closing_asked                            # not secured yet
    app._quit_phase1.return_value = True
    App.quit(app)
    assert win._closing_asked and app._quitting
