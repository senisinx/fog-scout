"""FSC-0100: "OBS einrichten" (obssetup, SettingsTab.obs_setup_start). Every file, port and password in here is made up and
lies in a folder of the test; conftest fails a test that reaches the settings of a real OBS."""
import ast
import json
import logging
import os
import pathlib
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

import test_uimodel
from test_obsrec import FakeObs

from fogscout import app_settings, config, diagnose, fsops, i18n, obsrec, obssetup, spotify
from fogscout import uimodel as ui
from fogscout.app_settings import SettingsTab
from fogscout.obssetup import (ADMIN, AGAIN, CANCELLED, CLOSE, CONNECT, DONE, FILE_BAD, NO_OBS, NO_PASSWORD, OPEN, PORTABLE,
                               TIMEOUT, TYPED)

SECRET = "zQ7-made-up-Kx9"                                  # looks like nothing else in a text
FULL = {"alerts_enabled": True, "auth_required": True, "first_load": False, "server_enabled": False, "server_password": SECRET,
        "server_port": 4460, "of_a_later_obs": {"a": [1, 2.5, None], "b": "äöü"}}


class Pc:
    """A PC with OBS: its folder for settings, whether OBS is open, and what the user does meanwhile (``then``: one step
    each time the setup looks whether OBS runs)."""

    def __init__(self, tmp_path, content=FULL, running=False, *then):
        self.root = tmp_path / "Roaming"
        self.root.mkdir()
        self.file = self.root.joinpath(*obssetup.FILE)
        if content is not None:
            self.file.parent.mkdir(parents=True)
            self.file.write_bytes(content if isinstance(content, bytes) else json.dumps(content).encode("utf-8"))
        self.is_running, self.then, self.said, self.probed, self.now = running, list(then), [], [], 0.0
        self.exe = tmp_path / "Programs" / "obs-studio" / "bin" / "64bit" / "obs64.exe"
        self.exe.parent.mkdir(parents=True)
        self.answers = lambda port, password: self.is_running and self.read()["server_enabled"]
        self.setup = obssetup.Setup(self.running, self.probe, lambda: str(self.exe), lambda: False, self.said.append,
                                    lambda: str(self.root), self.clock)

    def clock(self):
        self.now += 1.0
        return self.now

    def running(self):
        if self.then:
            self.then.pop(0)(self)
        return self.is_running

    def probe(self, port, password):
        self.probed.append((port, password))
        return self.answers(port, password)

    def read(self):
        return json.loads(self.file.read_text(encoding="utf-8"))

    def run(self):
        return self.setup.run()

    def files(self):
        return sorted(str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file())


def nothing(pc):
    pass


def opens(pc):
    pc.is_running = True


def closes(pc):
    pc.is_running = False


def first_start(pc):
    """OBS at its very first start: it makes a password and keeps it."""
    pc.is_running = True
    pc.file.write_text(json.dumps({**FULL, **pc.read()}), encoding="utf-8")


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(obssetup, "POLL_S", 0.0)
    monkeypatch.setattr(obssetup, "LOOK_S", 0.0)
    monkeypatch.setattr(fsops, "REPLACE_WAIT_S", 0.0)


# ------------------------------------------------------------------ the table of the order
def test_obs_closed_only_the_switch_changes_and_the_login_is_taken_over(tmp_path):
    pc = Pc(tmp_path, FULL, False, nothing, nothing, nothing, nothing, opens)
    end = pc.run()
    assert (end.why, end.port, end.password, end.written) == (DONE, 4460, SECRET, True)
    assert pc.read() == {**FULL, "server_enabled": True} and list(pc.read()) == list(FULL)
    assert pc.said == [OPEN, CONNECT] and pc.files() == [os.path.join(*obssetup.FILE)]


def test_obs_never_started_makes_a_file_with_the_switch_alone_and_reads_the_password_later(tmp_path):
    seen = []
    pc = Pc(tmp_path, None, False, nothing, nothing, lambda pc: seen.append(pc.read()), nothing, first_start)
    end = pc.run()
    assert seen == [{"server_enabled": True}]
    assert (end.why, end.port, end.password) == (DONE, 4460, SECRET) and pc.probed == [(4460, SECRET)]


@pytest.mark.parametrize("ready", [True, False])
def test_obs_open_with_its_server_on_is_only_read(tmp_path, ready):
    pc = Pc(tmp_path, {**FULL, "server_enabled": True}, ready, *([] if ready else [nothing, nothing, opens]))
    before = pc.file.read_bytes(), pc.file.stat().st_mtime_ns
    end = pc.run()
    assert (end.why, end.port, end.password, end.written) == (DONE, 4460, SECRET, False)
    assert (pc.file.read_bytes(), pc.file.stat().st_mtime_ns) == before


def test_obs_open_with_its_server_off_is_asked_to_be_closed_and_it_goes_on_by_itself(tmp_path):
    raw = []

    def keep(pc):
        raw.append(pc.file.read_bytes())
    pc = Pc(tmp_path, FULL, True, keep, keep, keep, closes, *[keep] * 3, *[nothing] * 5, opens)
    end = pc.run()
    assert set(raw) == {json.dumps(FULL).encode()}                          # untouched while it ran and right after
    assert end.why == DONE and pc.said == [CLOSE, OPEN, CONNECT] and pc.read()["server_enabled"] is True


@pytest.mark.parametrize("more", [{"auth_required": False}, {"server_password": ""},
                                  {"auth_required": False, "server_enabled": True}])
@pytest.mark.parametrize("running", [False, True])
def test_a_server_without_a_password_is_never_switched_on(tmp_path, more, running):
    pc = Pc(tmp_path, {**FULL, **more}, running)
    before = pc.file.read_bytes()
    assert pc.run().why == NO_PASSWORD and pc.file.read_bytes() == before and not pc.probed
    assert "ohne Passwort" in obssetup.text(NO_PASSWORD) and "Von Hand" in obssetup.text(NO_PASSWORD)


def test_as_administrator_nothing_is_even_looked_at(tmp_path):
    pc = Pc(tmp_path)
    pc.setup.elevated = lambda: True
    pc.setup.folder = pc.setup.exe = pc.setup.running = None
    assert pc.run() == obssetup.End(ADMIN) and pc.read() == FULL


@pytest.mark.parametrize("raw", [
    b"", b"{", b"[]", b"null", b'"x"', b"\xff\xfe{}", b"\xef\xbb\xbf{}", b"[" * 5000, b'{"later": NaN}',
    b'{"server_enabled": false, "server_enabled": false}', b'{"x": {"a": 1, "a": 2}}',
    b"{}" + b" " * obssetup.MAX_BYTES])
def test_a_file_that_is_not_whole_or_not_known_is_left_alone(tmp_path, raw):
    pc = Pc(tmp_path, raw)
    assert pc.run().why == FILE_BAD and pc.file.read_bytes() == raw


@pytest.mark.parametrize("key, value", [
    ("server_enabled", "false"), ("server_enabled", 0), ("server_enabled", None), ("auth_required", 1), ("auth_required", None),
    ("server_port", "4455"), ("server_port", 4455.0), ("server_port", True), ("server_port", 0), ("server_port", 65536),
    ("server_password", 5), ("server_password", None), ("server_password", "a\nb")])
def test_a_value_of_the_wrong_kind_is_left_alone(tmp_path, key, value):
    pc = Pc(tmp_path, {**FULL, key: value})
    before = pc.file.read_bytes()
    assert pc.run().why == FILE_BAD and pc.file.read_bytes() == before


def _link(link, target, folder):
    if sys.platform == "win32" and folder:
        done = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True)
        assert done.returncode == 0
        return
    try:
        os.symlink(target, link, target_is_directory=folder)
    except OSError:
        pytest.skip("no right to make a symlink")


@pytest.mark.parametrize("content", [FULL, None])
@pytest.mark.parametrize("depth", [0, 1, 2, 3, 4])
def test_never_through_a_linked_folder(tmp_path, depth, content):
    """``depth``: the folder above Roaming, Roaming, obs-studio, plugin_config, obs-websocket."""
    home = tmp_path / "home"
    home.mkdir()
    pc = Pc(home, content)
    folder = [home, pc.root, *(pc.root.joinpath(*obssetup.FILE[:n]) for n in (1, 2, 3))][depth]
    away = tmp_path / "elsewhere"
    if folder.exists():
        folder.rename(away)
    else:
        folder.parent.mkdir(parents=True, exist_ok=True)
        away.mkdir()
    _link(folder, away, True)
    before = {p: p.read_bytes() for p in away.rglob("*") if p.is_file()}
    assert pc.run().why == FILE_BAD
    assert {p: p.read_bytes() for p in away.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("hard", [True, False])
def test_never_through_a_linked_file(tmp_path, hard):
    pc = Pc(tmp_path)
    other = tmp_path / "other.json"
    pc.file.rename(other)
    os.link(other, pc.file) if hard else _link(pc.file, other, False)
    assert pc.run().why == FILE_BAD and json.loads(other.read_text(encoding="utf-8")) == FULL


@pytest.mark.parametrize("name", ["portable_mode", "portable_mode.txt", "obs_portable_mode", "obs_portable_mode.txt"])
def test_a_portable_obs_is_set_up_by_hand(tmp_path, name):
    pc = Pc(tmp_path)
    (pc.exe.parents[2] / name).write_bytes(b"")
    assert pc.run().why == PORTABLE and pc.read() == FULL and "Von Hand" in obssetup.text(PORTABLE)


def test_without_obs_there_is_its_address(tmp_path):
    pc = Pc(tmp_path)
    pc.setup.exe = lambda: None
    assert pc.run().why == NO_OBS and pc.read() == FULL and "obsproject.com" in obssetup.text(NO_OBS)


# ------------------------------------------------------------------ somebody else at the same time
def test_obs_opened_right_before_the_replace_nothing_is_written(tmp_path):
    pc = Pc(tmp_path)
    before = pc.file.read_bytes()
    pc.then = [nothing, opens, lambda pc: pc.setup.cancel()]
    end = pc.run()
    assert pc.file.read_bytes() == before and not end.written and pc.said == [CLOSE]
    assert pc.files() == [os.path.join(*obssetup.FILE)]                     # no temp file left


def test_obs_opened_while_it_was_written_is_no_success(tmp_path):
    """It read the old file: its server stays off. What is told is what stands there, then that OBS has to be opened again."""
    pc = Pc(tmp_path, FULL, False, nothing, nothing, opens, *[nothing] * 30, closes, nothing, nothing, opens)
    fresh = []
    pc.answers = lambda *a: bool(fresh)
    real, closed = pc.running, []

    def running():
        up = real()
        if not up and pc.probed:
            closed.append(1)
        if up and closed:
            fresh.append(1)
        return up
    pc.setup.running = running
    assert pc.run().why == DONE and pc.said == [CONNECT, AGAIN, OPEN, CONNECT]


@pytest.mark.parametrize("missing", [False, True])
def test_a_file_written_by_somebody_else_meanwhile_is_not_lost(tmp_path, monkeypatch, missing):
    pc = Pc(tmp_path, None if missing else FULL, False)
    theirs, real = {**FULL, "server_port": 4999}, fsops.write_tmp
    first = []

    def write_tmp(path, data):
        if not first:
            first.append(1)
            pc.file.write_text(json.dumps(theirs), encoding="utf-8")
        return real(path, data)
    monkeypatch.setattr(fsops, "write_tmp", write_tmp)
    pc.then = [nothing] * 8 + [opens]
    end = pc.run()
    assert (end.why, end.port) == (DONE, 4999) and pc.read() == {**theirs, "server_enabled": True}
    assert pc.files() == [os.path.join(*obssetup.FILE)]


def test_a_look_in_the_middle_of_obs_s_own_saving_is_taken_again(tmp_path, monkeypatch):
    pc = Pc(tmp_path, {**FULL, "server_enabled": True}, True)
    real, looks = obssetup.look, []

    def look(folder):
        looks.append(1)
        if len(looks) < 3:
            raise obssetup.Unfit("half of it")
        return real(folder)
    monkeypatch.setattr(obssetup, "look", look)
    assert pc.run().why == DONE


def test_a_switch_that_never_stays_on_ends_it(tmp_path):
    pc = Pc(tmp_path)

    def back(pc):
        pc.file.write_text(json.dumps(FULL), encoding="utf-8")
    pc.then = [nothing, nothing, back] * 20
    assert pc.run().why == FILE_BAD


@pytest.mark.parametrize("error", [PermissionError("x"), OSError(28, "full")])
def test_a_file_that_cannot_be_written_stays_whole(tmp_path, monkeypatch, error):
    pc = Pc(tmp_path)

    def replace(*_a):
        raise error
    monkeypatch.setattr(fsops.os, "replace", replace)
    end = pc.run()
    assert end.why == FILE_BAD and not end.written and pc.read() == FULL
    assert pc.files() == [os.path.join(*obssetup.FILE)]


def test_write_atomic_asks_right_before_every_try(tmp_path, monkeypatch):
    target, asked = tmp_path / "x", []
    target.write_bytes(b"old")

    def replace(*_a):
        raise PermissionError("in use")
    with pytest.raises(fsops.Changed):
        fsops.write_atomic(str(target), b"new", lambda: False)
    assert target.read_bytes() == b"old" and os.listdir(tmp_path) == ["x"]
    fsops.write_atomic(str(target), b"new", lambda: True)
    assert target.read_bytes() == b"new"
    monkeypatch.setattr(fsops.os, "replace", replace)
    with pytest.raises(fsops.Changed):
        fsops.write_atomic(str(target), b"newer", lambda: asked.append(1) or len(asked) < 3)
    assert len(asked) == 3 and target.read_bytes() == b"new"


# ------------------------------------------------------------------ the waiting
@pytest.mark.parametrize("running, enabled, said", [(True, False, CLOSE), (False, True, OPEN), (True, True, CONNECT)])
def test_the_waiting_ends_and_can_be_cancelled(tmp_path, running, enabled, said):
    pc = Pc(tmp_path, {**FULL, "server_enabled": enabled}, running)
    pc.answers = lambda *a: False
    assert pc.run().why == TIMEOUT and pc.said[0] == said and obssetup.WAIT_S <= pc.now < obssetup.WAIT_S + 10
    pc.setup, pc.now = obssetup.Setup(pc.running, pc.probe, lambda: str(pc.exe), lambda: False, lambda what: pc.setup.cancel(),
                                      lambda: str(pc.root), pc.clock), 0.0
    assert pc.run().why == CANCELLED and pc.now < 10


def test_a_login_that_comes_with_the_cancel_is_not_taken(tmp_path):
    pc = Pc(tmp_path, {**FULL, "server_enabled": True}, True)
    pc.answers = lambda *a: pc.setup.cancel() or True
    assert pc.run() == obssetup.End(CANCELLED)


def test_the_text_says_that_the_server_was_left_on():
    for why in (TIMEOUT, CANCELLED, TYPED, FILE_BAD):
        assert obssetup.LEFT_ON in obssetup.text(why, True) and obssetup.LEFT_ON not in obssetup.text(why)
    assert obssetup.LEFT_ON not in obssetup.text(DONE, True)


# ------------------------------------------------------------------ the click in the settings
class Desk(SettingsTab):
    """What the click needs of the program: real settings, a real connection to a made-up OBS, no window."""

    def __init__(self, tmp_path):
        self.settings = config.Settings(str(tmp_path / "settings.json"))
        self.root, self.data_dir, self.logs, self.queue, self.tests = None, str(tmp_path), [], [], []
        self.obs_setup_var, self.obs_setup_btn_var = ui.StringVar(value=""), ui.StringVar(value="OBS einrichten")
        self.obs_setup_label = ui.Label(None, textvariable=self.obs_setup_var)
        self.rec_port_var, self.rec_pw_var = ui.StringVar(value="4455"), ui.StringVar(value="typed before")
        self._rec_pw_loaded = "typed before"
        self.settings.set("rec_port", 4455)
        self.settings.set("rec_password", spotify.protect("typed before"))
        self.events = SimpleNamespace(put=self.queue.append)
        for var in (self.rec_port_var, self.rec_pw_var):
            var.trace_add("write", lambda *a: self._rec_setting())

    def _rec_cfg(self):
        return obsrec.Config(port=int(self.rec_port_var.get()), password=self.rec_pw_var.get())

    def _rec_setting(self):                                 # the two that matter here, as SettingsTab has them
        self.settings.set("rec_port", int(self.rec_port_var.get()))
        if self.rec_pw_var.get() != self._rec_pw_loaded:
            self._rec_pw_loaded = self.rec_pw_var.get()
            self.settings.set("rec_password", spotify.protect(self._rec_pw_loaded))

    def _rec_test(self):
        self.tests.append(self._obs_login())

    def _log(self, text, cat="System"):
        self.logs.append((cat, text))

    def drain(self, until, seconds=20.0):
        end = time.monotonic() + seconds
        while not until():
            assert time.monotonic() < end, "nothing more came"
            while self.queue:
                kind, call, args = self.queue.pop(0)
                assert kind == "call"
                call(*args)
            time.sleep(0.01)


@pytest.fixture
def desk(tmp_path, monkeypatch):
    monkeypatch.setattr(obssetup, "POLL_S", 0.02)
    pc = Pc(tmp_path)
    monkeypatch.setattr(obssetup.paths, "known_folder", lambda name: str(pc.root) if name == "RoamingAppData" else "")
    monkeypatch.setattr(obsrec, "obs_exe", lambda: str(pc.exe))
    monkeypatch.setattr(obsrec, "_top_windows", lambda: [("OBS 33.0.3 - Profil: X", "Qt")] if pc.is_running else [])
    d = Desk(tmp_path)
    d.pc = pc
    yield d
    d.obs_setup_cancel()


@pytest.fixture
def obs():
    server = FakeObs(password=SECRET)
    server.start()
    yield server
    server.stop_flag = True
    server.srv.close()
    server.join(5)


def kept(d):
    return d.settings.get("rec_port"), app_settings.read_password(d.settings.get("rec_password"))[0]


def test_one_click_connects_and_only_then_takes_the_login_over(desk, obs):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port}), encoding="utf-8")
    source = desk.settings.get("rec_source")
    desk.obs_setup_start()
    desk.drain(lambda: desk.obs_setup_var.get() == obssetup.text(OPEN))
    assert kept(desk) == (4455, "typed before") and desk.pc.read()["server_enabled"] is True
    desk.pc.is_running = True
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == obssetup.text(DONE) and kept(desk) == (obs.port, SECRET)
    assert desk.tests == [(obs.port, SECRET)] and [r for r, _d in obs.requests] == ["GetVersion"]
    assert app_settings.is_protected(desk.settings.get("rec_password"))
    assert desk.settings.get("rec_source") == source and not desk.settings.get("rec_on")


def test_what_was_entered_before_stays_when_it_fails_or_is_cancelled(desk, obs, monkeypatch):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port, "server_enabled": True,
                                        "server_password": "not this one"}), encoding="utf-8")
    desk.pc.is_running = True
    monkeypatch.setattr(obssetup, "WAIT_S", 0.5)
    desk.obs_setup_start()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == obssetup.text(TIMEOUT) and desk.logs[-1][0] == "Fehler"
    monkeypatch.setattr(obssetup, "WAIT_S", 600.0)
    desk.obs_setup_start()
    run = desk._obs_setup[0]
    desk.obs_setup_start()                                                  # a second click starts no second run
    assert desk._obs_setup[0] is run
    desk.obs_setup_cancel()
    assert desk.obs_setup_var.get() == "Abgebrochen." and desk._obs_setup is None
    desk.drain(lambda: not any(t.name == "obs-setup" for t in threading.enumerate()))
    desk.drain(lambda: not desk.queue)
    assert desk.obs_setup_var.get() == "Abgebrochen." and kept(desk) == (4455, "typed before") and not desk.tests


def test_the_button_starts_it_and_then_cancels_it(desk, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(app_settings, "time", SimpleNamespace(monotonic=lambda: now[0]))
    desk.obs_setup_click()
    assert desk._obs_setup is not None and desk.obs_setup_btn_var.get() == "Abbrechen"
    now[0] += 0.3
    desk.obs_setup_click()                                                  # a double click: no cancel
    assert desk._obs_setup is not None
    now[0] += 1.0
    desk.obs_setup_click()
    assert desk._obs_setup is None and desk.obs_setup_btn_var.get() == "OBS einrichten"
    assert desk.obs_setup_var.get().startswith("Abgebrochen.")
    desk.obs_setup_click()                                                  # and once more, at once
    assert desk._obs_setup is not None


def test_how_it_ended_has_its_colour_and_the_button_its_words_back(desk, monkeypatch):
    level = lambda: getattr(desk.obs_setup_label, "_dbdms_level", "")                                       # noqa: E731
    monkeypatch.setattr(obsrec, "obs_exe", lambda: None)
    desk.obs_setup_click()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == obssetup.text(NO_OBS) and level() == "warn"
    assert desk.obs_setup_btn_var.get() == "OBS einrichten"


def test_a_login_typed_meanwhile_is_not_overwritten(desk, obs):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port, "server_enabled": True}), encoding="utf-8")
    desk.obs_setup_start()
    desk.drain(lambda: desk.obs_setup_var.get() == obssetup.text(OPEN))
    desk.rec_pw_var.set("typed now")
    desk.pc.is_running = True
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == obssetup.text(TYPED) and kept(desk) == (4455, "typed now")


def test_nothing_happens_without_the_click():
    """No other place of the program starts it, and nobody but obssetup names OBS's folder for settings."""
    package = pathlib.Path(obssetup.__file__).parent
    calls, names = [], []
    for path in sorted(package.glob("*.py")):
        source = path.read_text(encoding="utf-8")
        calls += [path.name for node in ast.walk(ast.parse(source)) if isinstance(node, ast.Attribute)
                  and node.attr in ("Setup", "switch_on") and getattr(node.value, "id", "") == "obssetup"]
        names += [path.name] if "plugin_config" in source else []
    assert calls == ["app_settings.py"] and names == ["obssetup.py"]


def test_the_folder_comes_from_windows_never_from_the_environment(monkeypatch):
    asked = []
    monkeypatch.setattr(obssetup.paths, "known_folder", lambda name: asked.append(name) or "somewhere")
    assert obssetup.roaming() == "somewhere" and asked == ["RoamingAppData"]
    source = pathlib.Path(obssetup.__file__).read_text(encoding="utf-8")
    assert not any(word in source for word in ("environ", "getenv", "expanduser", "expandvars"))


# ------------------------------------------------------------------ the password
def test_the_password_stands_nowhere_but_encrypted_in_the_settings(desk, obs, caplog, tmp_path):
    caplog.set_level(logging.DEBUG)
    seen = []
    desk.obs_setup_var.trace_add("write", lambda *a: seen.append(desk.obs_setup_var.get()))
    for more in ({}, {"auth_required": False}, {"server_port": "x"}, {"server_enabled": True, "server_port": obs.port}):
        desk.pc.file.write_text(json.dumps({**FULL, **more}), encoding="utf-8")
        desk.pc.is_running = bool(more)
        desk.obs_setup_start()
        desk.drain(lambda: desk._obs_setup is None or desk.obs_setup_var.get() == obssetup.text(OPEN))
        seen.append(repr(desk.queue) + repr(desk._obs_setup))
        desk.obs_setup_cancel()
    desk.pc.file.write_bytes(json.dumps(FULL).encode()[:-1])                # cut off: a JSON error holds the whole text
    desk.pc.is_running = False
    desk.obs_setup_start()
    desk.drain(lambda: desk._obs_setup is None)
    assert kept(desk) == (obs.port, SECRET)
    desk.settings.save()
    config.export_settings(desk.settings.data, str(tmp_path / "backup.json"))
    desk.pc.file.write_text(json.dumps(FULL), encoding="utf-8")
    found = obssetup.look(str(desk.pc.root))
    texts = [*seen, repr(desk.logs), caplog.text, repr(found), repr(obssetup.End(DONE, True, 1, SECRET)),
             *((tmp_path / name).read_text(encoding="utf-8") for name in ("settings.json", "backup.json"))]
    assert found.password == SECRET and SECRET not in "\n".join(texts)


app_root = test_uimodel.app_root


def test_the_whole_program_takes_it_over_and_its_diagnosis_does_not_tell_it(app_root, tmp_path_factory, monkeypatch, obs):
    from fogscout.app import App
    pc = Pc(tmp_path_factory.mktemp("obs"), {**FULL, "server_enabled": True, "server_port": obs.port}, True)
    monkeypatch.setattr(obssetup.paths, "known_folder", lambda name: str(pc.root) if name == "RoamingAppData" else "")
    monkeypatch.setattr(obsrec, "obs_exe", lambda: str(pc.exe))
    monkeypatch.setattr(obsrec, "_top_windows", lambda: [("OBS 33.0.3", "Qt")])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.obs_setup_start()
        end = time.monotonic() + 20
        while app._obs_setup is not None and time.monotonic() < end:
            app._drain_events()
            time.sleep(0.01)
        assert app.obs_setup_var.get() == obssetup.text(DONE)
        assert (app.rec_port_var.get(), app.rec_pw_var.get()) == (str(obs.port), SECRET)
        assert app_settings.read_password(app.settings.get("rec_password")) == (SECRET, True)
        app.settings.save()
        told = diagnose.collect(app) + (app_root / "settings.json").read_text(encoding="utf-8")
        assert "OBS" in told and SECRET not in told
    finally:
        app.quit()


def test_the_button_in_the_settings_and_in_the_window_are_one(app_root, tmp_path_factory, monkeypatch):
    from fogscout import tooltip
    from fogscout.app import App
    pc = Pc(tmp_path_factory.mktemp("obs"))
    monkeypatch.setattr(obssetup.paths, "known_folder", lambda name: str(pc.root) if name == "RoamingAppData" else "")
    monkeypatch.setattr(obsrec, "obs_exe", lambda: str(pc.exe))
    monkeypatch.setattr(obsrec, "_top_windows", lambda: [])
    opened = []
    monkeypatch.setattr(app_settings.launch, "open_url", opened.append)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app._obs_setup is None and pc.read() == FULL                 # nothing by itself, also not at the start
        app._guide_open("obs")
        below = [w for w in test_uimodel._walk(app._guide[1]) if isinstance(w, ui.Button)]
        twin = next(w for w in below if w.cget("text") == "OBS einrichten")
        button = app._qt_reg["st.more.obs_setup"]
        app._guide_tick()
        assert twin._dbdms_primary and app._guide[2][0][1].get() == "offen"
        twin.invoke()
        end = time.monotonic() + 20
        while app.obs_setup_var.get() != obssetup.text(OPEN) and time.monotonic() < end:
            app._drain_events()
            time.sleep(0.01)
        app._guide_tick()
        assert app.obs_setup_var.get() == obssetup.text(OPEN) and pc.read() == {**FULL, "server_enabled": True}
        for w in (twin, button):
            assert w.cget("text") == "Abbrechen" and "Hört auf" in w._dbdms_tip()
        assert not twin._dbdms_primary                                      # the accent never leads to "Abbrechen"
        assert obssetup.text(OPEN) in [w.cget("text") for w in test_uimodel._walk(app._guide[1]) if isinstance(w, ui.Label)]
        app._obs_setup_at = 0.0
        button.invoke()
        assert twin.cget("text") == "OBS einrichten" and "WebSocket-Server geht an" in twin._dbdms_tip()
        assert app.obs_setup_var.get() == obssetup.text(CANCELLED, True)
        app._obs_tested = app._obs_login()                                  # the test of the connection went well
        app._guide_tick()
        assert app._guide[2][0][1].get() == "erledigt" and app._guide[3].get() == "Alle Schritte erledigt."
        app._qt_reg["st.more.obs_page"].invoke()
        assert opened == ["https://obsproject.com/download"] and tooltip.missing(app.ui_root) == []
    finally:
        app.obs_setup_cancel()
        app.quit()


def test_the_page_has_the_button_the_link_and_the_line_with_the_connection_to_obs():
    from fogscout import settingspec
    row = next(item for area, item in settingspec.rows(settingspec.SPEC) if settingspec.row_id(item) == "st.link.obs")
    keys = list(settingspec.keys([row]))
    assert {"st.more.obs_setup", "st.more.obs_page", "st.more.obs_setup_state"} <= set(keys)
    assert keys.index("st.more.obs_setup") < keys.index("st.more.rec_port") < keys.index("st.more.rec_test")


def test_every_text_is_there_in_every_language():
    before = i18n.current()
    try:
        for language in ("en", "it", "ru", "zh", "ja", "ko"):
            i18n.set_language(language)
            for what, parts in obssetup.TEXTS.items():
                assert all(i18n._(part) != part for part in parts), (language, what)
    finally:
        i18n.set_language(before)
