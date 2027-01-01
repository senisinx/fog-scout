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

from fogscout import app_settings, capture, config, diagnose, fsops, i18n, launch, obsown, obsrec, obssetup, spotify
from fogscout import uimodel as ui
from fogscout.app_settings import SettingsTab
from fogscout.obssetup import (ADMIN, AGAIN, CANCELLED, CLOSE, CONNECT, DONE, FILE_BAD, NO_OBS, NO_PASSWORD, OPEN, PORTABLE, START,
                               TIMEOUT, TYPED, WAIT)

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


def opens_when_on(pc):
    if pc.file.exists() and pc.read()["server_enabled"]:
        pc.is_running = True


def cancels(pc):
    pc.setup.cancel()


def first_start(pc):
    """OBS at its very first start: it makes a password and keeps it."""
    pc.is_running = True
    pc.file.write_text(json.dumps({**FULL, **pc.read()}), encoding="utf-8")


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(obssetup, "POLL_S", 0.0)
    monkeypatch.setattr(obssetup, "LOOK_S", 0.0)
    monkeypatch.setattr(fsops, "REPLACE_WAIT_S", 0.0)
    monkeypatch.setattr(app_settings, "is_admin", lambda: False)            # the runners of GitHub are administrators

    def never(*_a, **_k):
        raise AssertionError("a test starts a program")
    monkeypatch.setattr(launch, "start_program", never)


# ------------------------------------------------------------------ the table of the order
# Closed, it looks four times (SETTLE_S, one second each here) and once more right before the write – twice for a new file.
def test_obs_closed_only_the_switch_changes_and_the_login_is_taken_over(tmp_path):
    raw = []

    def keep(pc):
        raw.append(pc.read()["server_enabled"])
    pc = Pc(tmp_path, FULL, False, *[keep] * 6, opens)
    end = pc.run()
    assert (end.why, end.port, end.password, end.written) == (DONE, 4460, SECRET, True)
    assert raw == [False] * 5 + [True]                                      # it may just be closing: not at once
    assert pc.read() == {**FULL, "server_enabled": True} and list(pc.read()) == list(FULL)
    assert pc.said == [WAIT, OPEN, CONNECT] and pc.files() == [os.path.join(*obssetup.FILE)]


ODD = ("{\r\n\t\"später\" :1e400,\"b\":  1e-400 , \"c\": 1.10,\"d\": \"\\u00e4 \\\"server_enabled\\\": false\",\n\n"
       "\"server_enabled\"\t:\r\n false, \"server_password\":\"" + SECRET + "\"   }\n \n")


@pytest.mark.parametrize("text", [ODD, json.dumps(FULL), json.dumps(FULL, indent=4, ensure_ascii=False)])
def test_nothing_but_five_bytes_of_the_file_change(tmp_path, text):
    before = text.encode("utf-8")
    pc = Pc(tmp_path, before, False, *[opens_when_on] * 20)
    assert pc.run().why == DONE
    after = pc.file.read_bytes()
    differ = [i for i, (a, b) in enumerate(zip(before, after)) if a != b]
    assert len(after) == len(before) and differ == list(range(differ[0], differ[0] + 5))
    assert before[differ[0]:][:5] == b"false" and after[differ[0]:][:5] == b"true "
    assert pc.files() == [os.path.join(*obssetup.FILE)]


@pytest.mark.parametrize("text", ["{}", '{"x": {"server_enabled": false}}', '{"server_enabled": false, "x": {"server_enabled": false}}',
                                  '{"server_\\u0065nabled": false}'])
@pytest.mark.parametrize("running", [False, True])
def test_without_one_plain_switch_in_it_the_file_is_left_alone(tmp_path, text, running):
    pc = Pc(tmp_path, text.encode(), running)
    assert pc.run().why == FILE_BAD and pc.file.read_bytes() == text.encode() and CLOSE not in pc.said


def test_obs_never_started_makes_a_file_with_the_switch_alone_and_reads_the_password_later(tmp_path):
    seen = []
    pc = Pc(tmp_path, None, False, *[nothing] * 6, lambda pc: seen.append(pc.read()), nothing, first_start)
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
    pc = Pc(tmp_path, FULL, True, keep, keep, keep, closes, *[keep] * 4, *[nothing] * 3, opens)
    end = pc.run()
    assert set(raw) == {json.dumps(FULL).encode()}                          # untouched while it ran and right after
    assert end.why == DONE and pc.said == [CLOSE, WAIT, OPEN, CONNECT] and pc.read()["server_enabled"] is True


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
    b"", b"{", b"[]", b"null", b'"x"', b"\xff\xfe{}", b"\xef\xbb\xbf{}", b"[" * 5000, b'{"later": NaN, "server_enabled": true}',
    b'{"server_enabled": false, "server_enabled": false}', b'{"server_enabled": false, "x": {"a": 1, "a": 2}}',
    json.dumps({**FULL, "server_enabled": True}).encode() + b" " * obssetup.MAX_BYTES])
def test_a_file_that_is_not_whole_or_not_known_is_left_alone(tmp_path, raw):
    pc = Pc(tmp_path, raw)
    assert pc.run().why == FILE_BAD and pc.file.read_bytes() == raw


@pytest.mark.parametrize("key, value", [
    ("first_load", 0), ("first_load", None), ("first_load", "true"), ("server_enabled", "false"), ("server_enabled", 0), ("server_enabled", None), ("auth_required", 1), ("auth_required", None),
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


@pytest.mark.parametrize("content", [FULL, None, {**FULL, "server_enabled": True}])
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


@pytest.mark.parametrize("on", [False, True])
@pytest.mark.parametrize("hard", [True, False])
def test_never_through_a_linked_file(tmp_path, hard, on):
    pc = Pc(tmp_path, {**FULL, "server_enabled": on}, on)
    other = tmp_path / "other.json"
    pc.file.rename(other)
    os.link(other, pc.file) if hard else _link(pc.file, other, False)
    assert pc.run().why == FILE_BAD and json.loads(other.read_text(encoding="utf-8")) == {**FULL, "server_enabled": on}


@pytest.mark.parametrize("name", ["portable_mode", "portable_mode.txt", "obs_portable_mode", "obs_portable_mode.txt"])
def test_a_portable_obs_is_set_up_by_hand(tmp_path, name):
    pc = Pc(tmp_path)
    (pc.exe.parents[2] / name).write_bytes(b"")
    assert pc.run().why == PORTABLE and pc.read() == FULL and "Von Hand" in obssetup.text(PORTABLE)


def test_without_obs_there_is_its_address(tmp_path):
    pc = Pc(tmp_path)
    pc.setup.exe = lambda: None
    assert pc.run().why == NO_OBS and pc.read() == FULL and obssetup.text(NO_OBS).split()[-1] == "obsproject.com."


# ------------------------------------------------------------------ somebody else at the same time
def test_obs_opened_right_before_the_replace_nothing_is_written(tmp_path):
    pc = Pc(tmp_path)
    before = pc.file.read_bytes()
    pc.then = [*[nothing] * 4, opens, cancels]
    end = pc.run()
    assert pc.file.read_bytes() == before and not end.written and pc.said == [WAIT, CLOSE]
    assert pc.files() == [os.path.join(*obssetup.FILE)]                     # no temp file left


def test_obs_opened_while_it_was_written_is_no_success(tmp_path):
    """It read the old file: its server stays off. What is told is what stands there, then that OBS has to be opened again."""
    pc = Pc(tmp_path, FULL, False, *[nothing] * 5, opens, *[nothing] * 30, closes, nothing, nothing, opens)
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
    assert pc.run().why == DONE and pc.said == [WAIT, CONNECT, AGAIN, OPEN, CONNECT]


@pytest.mark.parametrize("missing", [False, True])
def test_a_file_written_by_somebody_else_meanwhile_is_not_lost(tmp_path, monkeypatch, missing):
    pc = Pc(tmp_path, None if missing else FULL, False)
    theirs, name = {**FULL, "server_port": 4999}, "write_new" if missing else "overwrite_inside"
    first, real = [], getattr(fsops, name)

    def write(*args):
        if not first:
            first.append(1)
            pc.file.write_text(json.dumps(theirs), encoding="utf-8")
        return real(*args)
    monkeypatch.setattr(fsops, name, write)
    pc.then = [opens_when_on] * 30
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
        if pc.read()["server_enabled"]:
            pc.file.write_text(json.dumps(FULL), encoding="utf-8")
    pc.then = [back] * 100
    assert pc.run().why == FILE_BAD


@pytest.mark.parametrize("how", ["not allowed", "half of it", "not flushed", "somewhere else"])
def test_a_write_that_fails_is_taken_back_and_leaves_no_other_file(tmp_path, monkeypatch, how):
    pc, failed, write, fsync = Pc(tmp_path), [], os.write, os.fsync
    before = pc.file.read_bytes()

    def bad_write(fd, data):
        if data != b"true ":
            return write(fd, data)
        failed.append(1)
        if how == "not allowed":
            raise PermissionError("x")
        return write(fd, data[:3]) if how == "half of it" else write(fd, b"xxxxx" if how == "somewhere else" else data)

    def bad_fsync(fd):
        if how == "not flushed" and len(failed) == 1:
            failed.append(1)
            raise OSError(5, "x")
        fsync(fd)
    monkeypatch.setattr(fsops, "os", SimpleNamespace(**{**vars(os), "write": bad_write, "fsync": bad_fsync}))
    end = pc.run()
    assert failed and end.why == FILE_BAD and not end.written and pc.file.read_bytes() == before
    assert pc.files() == [os.path.join(*obssetup.FILE)]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own locks")
def test_while_it_writes_others_can_read_the_file_but_not_change_it(tmp_path):
    pc, tried, other = Pc(tmp_path), [], tmp_path / "new.json"
    other.write_bytes(b"{}")

    def still():
        tried.append(json.loads(pc.file.read_text(encoding="utf-8")) == FULL)      # OBS takes a file it cannot read for none
        for change in (lambda: pc.file.write_bytes(b"x"), pc.file.unlink, lambda: pc.file.rename(tmp_path / "x"),
                       lambda: os.replace(other, pc.file)):
            with pytest.raises(PermissionError):
                change()
        return True
    obssetup.switch_on(str(pc.root), obssetup.look(str(pc.root)), still)
    assert tried == [True] and pc.read() == {**FULL, "server_enabled": True}
    with open(pc.file, "r+b"), pytest.raises(fsops.Changed):                       # somebody is at it: not now
        fsops.overwrite_inside(str(pc.root), str(pc.file), pc.file.read_bytes(), 0, b"x", lambda: True)


def test_the_place_of_the_write_is_looked_at_once_more(tmp_path):
    """The folder became a link, the file got a second name or grew after it was read."""
    pc = Pc(tmp_path)
    found, folder, away = obssetup.look(str(pc.root)), pc.file.parent, tmp_path / "away"
    folder.rename(away)
    _link(folder, away, True)
    with pytest.raises((obssetup.Unfit, OSError)):
        obssetup.switch_on(str(pc.root), found, lambda: True)
    with pytest.raises(fsops.NotInside):
        fsops.overwrite_inside(str(pc.root), str(pc.file), found.raw, found.at, obssetup.ON, lambda: True)
    os.rmdir(folder) if sys.platform == "win32" else os.unlink(folder)
    away.rename(folder)
    os.link(pc.file, tmp_path / "second")
    with pytest.raises(fsops.NotInside):
        obssetup.switch_on(str(pc.root), found, lambda: True)
    os.unlink(tmp_path / "second")
    pc.file.write_bytes(found.raw + b" ")
    with pytest.raises(fsops.Changed):
        obssetup.switch_on(str(pc.root), found, lambda: True)
    assert pc.file.read_bytes() == found.raw + b" "


# ------------------------------------------------------------------ is OBS closed?
@pytest.mark.parametrize("windows, is_open", [([("OBS 33.0.3 - Profil: X", "Qt")], True), ([("Explorer", "x")], False), ([], True), (None, True)])
def test_without_a_whole_list_of_windows_obs_counts_as_open(monkeypatch, windows, is_open):
    def top_windows(strict=False):
        assert strict
        if windows is None:
            raise OSError("EnumWindows")
        return windows
    monkeypatch.setattr(capture, "top_windows", top_windows)
    assert SettingsTab._obs_open() is is_open


@pytest.mark.skipif(sys.platform != "win32", reason="Windows only")
def test_a_list_that_windows_broke_off_is_an_error_only_when_asked(monkeypatch):
    monkeypatch.setattr(capture, "user32", SimpleNamespace(EnumWindows=lambda cb, lp: 0))
    assert capture.top_windows() == []                                      # as before, for whoever starts OBS
    with pytest.raises(OSError):
        capture.top_windows(strict=True)


# ------------------------------------------------------------------ it opens OBS itself
def opener(pc, *steps):
    """What ``pc.setup`` starts OBS with: (first start?, was OBS closed, seconds since the window was gone). ``steps``: one for each start."""
    pc.opened = []

    def start(exe, first):
        assert exe == str(pc.exe)
        pc.opened.append((first, pc.is_running))
        steps[len(pc.opened) - 1](pc)
    pc.setup.start = start
    return pc


def breaks(_pc):
    raise PermissionError("made up")


def test_it_opens_obs_once_after_the_switch_and_connects(tmp_path):
    pc = opener(Pc(tmp_path), opens)
    end = pc.run()
    assert (end.why, end.password) == (DONE, SECRET) and pc.opened == [(False, False)] and pc.said == [WAIT, START, CONNECT]


def test_an_obs_that_never_ran_is_opened_so_that_its_own_window_is_seen(tmp_path):
    pc = opener(Pc(tmp_path, None), first_start)
    assert pc.run().why == DONE and pc.opened == [(True, False)]


def test_closed_with_its_server_on_it_is_opened_only_when_it_has_surely_ended(tmp_path):
    pc = opener(Pc(tmp_path, {**FULL, "server_enabled": True}, True, nothing, closes), opens)
    pc.answers = lambda *a: bool(pc.opened)
    gone, real = [], pc.setup.running

    def running():
        up = real()
        gone.append(pc.now) if not up else gone.clear()
        return up
    pc.setup.running = running
    was = pc.setup.start

    def start(*a):
        assert pc.now - gone[0] >= obssetup.SETTLE_S and gone[-1] == pc.now       # and it was looked at right before
        was(*a)
    pc.setup.start = start
    assert pc.run().why == DONE and len(pc.opened) == 1 and pc.said == [CONNECT, WAIT, START, CONNECT]


def test_open_with_its_server_off_it_is_never_closed_and_then_opened(tmp_path):
    pc = opener(Pc(tmp_path, FULL, True, nothing, nothing, closes), opens)
    assert pc.run().why == DONE and pc.said == [CLOSE, WAIT, START, CONNECT] and pc.opened == [(False, False)]


@pytest.mark.parametrize("enabled", [False, True])
def test_while_obs_is_open_or_that_is_not_certain_nothing_is_opened(tmp_path, enabled):
    pc = opener(Pc(tmp_path, {**FULL, "server_enabled": enabled}, True))
    pc.answers = lambda *a: False
    assert pc.run().why == TIMEOUT and pc.opened == [] and START not in pc.said


def test_opened_by_the_user_in_the_last_moment_it_is_not_opened_again(tmp_path):
    pc = opener(Pc(tmp_path, {**FULL, "server_enabled": True}, False, *[nothing] * 4, opens))
    assert pc.run().why == DONE and pc.opened == []


@pytest.mark.parametrize("how", ["admin", "portable", "none", "no password", "cancelled", "cancelled late"])
def test_where_nothing_is_set_up_nothing_is_opened(tmp_path, how):
    pc = opener(Pc(tmp_path, {**FULL, "server_enabled": True, "auth_required": how != "no password"}))
    if how == "admin":
        pc.setup.elevated = lambda: True
    elif how == "portable":
        (pc.exe.parents[2] / "portable_mode").write_bytes(b"")
    elif how == "none":
        pc.setup.exe = lambda: None
    elif how.startswith("cancelled"):
        pc.then = [*[nothing] * (4 if how == "cancelled late" else 0), cancels]
    assert pc.run().why == {"admin": ADMIN, "portable": PORTABLE, "none": NO_OBS, "no password": NO_PASSWORD}.get(how, CANCELLED)
    assert pc.opened == [] and START not in pc.said


def test_a_start_that_fails_leaves_it_to_the_user(tmp_path):
    pc = opener(Pc(tmp_path), breaks)
    pc.setup.said = lambda what: (pc.said.append(what), opens(pc) if what == OPEN else None)
    assert pc.run().why == DONE and len(pc.opened) == 1 and pc.said == [WAIT, START, OPEN, CONNECT]


@pytest.mark.parametrize("seen", [True, False])
def test_an_obs_that_goes_again_at_once_is_not_opened_a_second_time(tmp_path, seen):
    pc = opener(Pc(tmp_path), opens if seen else nothing)
    pc.answers = lambda *a: False
    real = pc.setup.probe
    pc.setup.probe = lambda *a: (closes(pc), real(*a))[1]                   # its window was there for one look
    assert pc.run().why == TIMEOUT and len(pc.opened) == 1 and pc.said[-1] == OPEN


def test_the_click_and_the_start_of_dbd_together_open_obs_once(monkeypatch):
    r, started, now = obsrec.Recorder(lambda kind, **d: None), [], [100.0]
    r.start_obs = lambda exe, *args: started.append((exe, *args))
    monkeypatch.setattr(obsrec, "time", SimpleNamespace(**{**vars(time), "monotonic": lambda: now[0]}))
    r.open_obs("a", True)
    r.open_obs("a")
    r.open_obs("a", dbd=True)
    assert started == [("a", ())]
    now[0] += obsrec.OBS_OPENING_S
    r.open_obs("a", dbd=True)
    r.open_obs("a")
    assert started == [("a", ()), ("a",)]
    r.open_obs("a", dbd=True)                                               # DBD started again: as always
    assert len(started) == 3

    def bad(*a):
        raise OSError("made up")
    now[0] += obsrec.OBS_OPENING_S
    ends = [None]
    r.start_obs = lambda exe, *args: SimpleNamespace(poll=lambda: ends[0])
    r.open_obs("a")
    r.start_obs = bad                                                       # a slow start: no window yet, but it is there
    now[0] += 10 * obsrec.OBS_OPENING_S
    r.open_obs("a", dbd=True)
    ends[0] = 0
    with pytest.raises(OSError):
        r.open_obs("a")
    r.start_obs = lambda exe, *args: started.append("again")                # one that failed does not count
    r.open_obs("a")
    assert started[3:] == ["again"]


def test_it_starts_in_the_tray_but_the_very_first_time_with_its_window(monkeypatch, tmp_path):
    ran = []
    monkeypatch.setattr(launch, "start_program", lambda cmd, *a, **k: ran.append(cmd))
    exe = str(tmp_path / "obs64.exe")
    obsrec.Recorder._start_obs_process(exe)
    obsrec.Recorder._start_obs_process(exe, ())
    assert ran == [[exe, "--minimize-to-tray"], [exe]]


# ------------------------------------------------------------------ the waiting
@pytest.mark.parametrize("running, enabled, said", [(True, False, CLOSE), (False, True, OPEN), (True, True, CONNECT)])
def test_the_waiting_ends_and_can_be_cancelled(tmp_path, running, enabled, said):
    pc = Pc(tmp_path, {**FULL, "server_enabled": enabled}, running)
    pc.answers = lambda *a: False
    assert pc.run().why == TIMEOUT and pc.said[0] == said and obssetup.WAIT_S <= pc.now < obssetup.WAIT_S + 10
    pc.setup, pc.now = obssetup.Setup(pc.running, pc.probe, lambda: str(pc.exe), lambda: False, lambda what: pc.setup.cancel(),
                                      lambda: str(pc.root), pc.clock), 0.0
    assert pc.run().why == CANCELLED and pc.now < 10


@pytest.mark.parametrize("content, looks", [(FULL, 4), (None, 4), (None, 5)])
def test_after_the_cancel_nothing_is_written(tmp_path, content, looks):
    pc = Pc(tmp_path, content, False, *[nothing] * looks, cancels)          # right before the write
    before = pc.files() and pc.file.read_bytes()
    assert pc.run() == obssetup.End(CANCELLED) and (pc.files() and pc.file.read_bytes()) == before


def test_a_cancel_right_after_the_write_says_that_the_server_is_on(tmp_path):
    pc = Pc(tmp_path, FULL, False, *[nothing] * 5, cancels)
    assert pc.run() == obssetup.End(CANCELLED, True) and pc.read()["server_enabled"] is True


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
        self.opened = []
        self.recorder = SimpleNamespace(open_obs=self.does_not_open)

    def does_not_open(self, exe, first):                    # the user has to do it
        self.opened.append((exe, first))
        raise OSError("made up")
        for var in (self.rec_port_var, self.rec_pw_var):
            var.trace_add("write", lambda *a: self._rec_setting())

    def _rec_cfg(self):
        return obsrec.Config(port=int(self.rec_port_var.get() or 4455), password=self.rec_pw_var.get())

    def _rec_setting(self):                                 # the two that matter here, as SettingsTab has them
        if self._rec_hold:
            return
        if self.rec_port_var.get().isdigit() and int(self.rec_port_var.get()) != self._rec_port_unsaved:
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
    monkeypatch.setattr(obssetup, "SETTLE_S", 0.05)
    pc = Pc(tmp_path)
    monkeypatch.setattr(obssetup.paths, "known_folder", lambda name: str(pc.root) if name == "RoamingAppData" else "")
    monkeypatch.setattr(obsrec, "obs_exe", lambda: str(pc.exe))
    monkeypatch.setattr(capture, "top_windows", lambda strict=False: [("OBS 33.0.3 - Profil: X" if pc.is_running else "Explorer", "Qt")])
    d = Desk(tmp_path)
    d.pc = pc
    yield d
    d.obs_setup_cancel()
    d.drain(lambda: d._obs_setup is None)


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


def test_the_click_opens_the_obs_that_was_found_by_the_way_of_the_recorder(desk, obs):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port}), encoding="utf-8")
    desk.recorder.open_obs = lambda *a: (desk.opened.append(a), opens(desk.pc))
    desk.obs_setup_start()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.opened == [(str(desk.pc.exe), False)] and kept(desk) == (obs.port, SECRET)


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
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == "Abgebrochen." and kept(desk) == (4455, "typed before") and not desk.tests


def test_no_other_run_begins_before_the_cancelled_one_has_ended(desk, monkeypatch):
    busy, go, runs = threading.Event(), threading.Event(), []

    def answers(port, password):
        runs.append(threading.current_thread())
        busy.set()
        assert go.wait(20)
        return True
    monkeypatch.setattr(desk, "_obs_answers", answers, raising=False)
    desk.pc.file.write_text(json.dumps({**FULL, "server_enabled": True}), encoding="utf-8")
    desk.pc.is_running = True
    desk.obs_setup_start()
    assert busy.wait(20)
    began = time.monotonic()
    desk.obs_setup_cancel()
    assert time.monotonic() - began < 1.0                                   # the window never waits for it
    old = desk._obs_setup[0]
    assert desk.obs_setup_var.get() == obssetup.text(WAIT)
    desk.obs_setup_start()
    desk.obs_setup_click()
    assert desk._obs_setup[0] is old and len(runs) == 1
    go.set()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == "Abgebrochen." and kept(desk) == (4455, "typed before")
    desk.obs_setup_start()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == obssetup.text(DONE)


def test_a_cancel_of_a_run_that_was_just_done_counts(desk, obs):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port, "server_enabled": True}), encoding="utf-8")
    desk.pc.is_running = True
    desk.obs_setup_start()
    end = time.monotonic() + 20
    while not any(args[-1] == obssetup.End(DONE, False, obs.port, SECRET) for _k, _c, args in desk.queue) and time.monotonic() < end:
        time.sleep(0.01)
    desk.obs_setup_cancel()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == "Abgebrochen." and kept(desk) == (4455, "typed before")


def test_what_cannot_be_encrypted_changes_neither_of_the_stored_two(desk, obs, monkeypatch):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port, "server_enabled": True}), encoding="utf-8")
    desk.pc.is_running = True

    def protect(_secret):
        raise spotify.CannotProtect("no DPAPI")
    monkeypatch.setattr(spotify, "protect", protect)
    desk.obs_setup_start()
    desk.drain(lambda: desk._obs_setup is None)
    assert kept(desk) == (4455, "typed before")                             # both: the new port alone would lead nowhere
    assert desk._obs_typed() == (str(obs.port), SECRET) and desk.tests == [(obs.port, SECRET)]       # until the end of the program
    assert "gilt nur bis zum Beenden" in desk.obs_setup_var.get() and SECRET not in desk.obs_setup_var.get()
    desk._rec_setting()
    assert kept(desk) == (4455, "typed before")


def test_the_button_starts_it_and_then_cancels_it(desk, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(app_settings, "time", SimpleNamespace(monotonic=lambda: now[0]))
    desk.obs_setup_click()
    assert desk._obs_setup is not None and desk.obs_setup_btn_var.get() == "Abbrechen"
    now[0] += 0.3
    desk.obs_setup_click()                                                  # a double click: no cancel
    assert not desk._obs_setup[0].cancelled
    now[0] += 1.0
    desk.obs_setup_click()
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_btn_var.get() == "OBS einrichten"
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


@pytest.mark.parametrize("port, password", [("4455", "typed now"), ("", "typed before"), ("44", "typed before")])
def test_a_login_typed_meanwhile_is_not_overwritten(desk, obs, port, password):
    desk.pc.file.write_text(json.dumps({**FULL, "server_port": obs.port, "server_enabled": True}), encoding="utf-8")
    desk.obs_setup_start()
    desk.drain(lambda: desk.obs_setup_var.get() == obssetup.text(OPEN))
    desk.rec_pw_var.set(password)
    desk.rec_port_var.set(port)
    desk.pc.is_running = True
    desk.drain(lambda: desk._obs_setup is None)
    assert desk.obs_setup_var.get() == obssetup.text(TYPED) and desk._obs_typed() == (port, password) and not desk.tests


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
        desk.drain(lambda: desk._obs_setup is None)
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
    monkeypatch.setattr(capture, "top_windows", lambda strict=False: [("OBS 33.0.3", "Qt")])
    app = App(str(app_root), simulate=str(app_root / "sim"))
    logins, configure = set(), app.recorder.configure
    monkeypatch.setattr(app.recorder, "configure", lambda cfg: (logins.add((cfg.port, cfg.password)), configure(cfg)))
    try:
        app.obs_setup_start()
        end = time.monotonic() + 20
        while app._obs_setup is not None and time.monotonic() < end:
            app._drain_events()
            time.sleep(0.01)
        assert app.obs_setup_var.get() == obssetup.text(DONE)
        assert (app.rec_port_var.get(), app.rec_pw_var.get()) == (str(obs.port), SECRET)
        assert app_settings.read_password(app.settings.get("rec_password")) == (SECRET, True)
        assert app.settings.get("rec_port") == obs.port and logins == {(obs.port, SECRET)}      # never one new, one old
        app.settings.save()
        told = diagnose.collect(app) + (app_root / "settings.json").read_text(encoding="utf-8")
        assert "OBS" in told and SECRET not in told
    finally:
        app.quit()


def test_the_button_in_the_settings_and_in_the_window_are_one(app_root, tmp_path_factory, monkeypatch):
    from PySide6.QtWidgets import QApplication
    from fogscout import tooltip
    from fogscout.app import App
    pc = Pc(tmp_path_factory.mktemp("obs"))
    monkeypatch.setattr(obssetup.paths, "known_folder", lambda name: str(pc.root) if name == "RoamingAppData" else "")
    monkeypatch.setattr(obsrec, "obs_exe", lambda: str(pc.exe))
    monkeypatch.setattr(capture, "top_windows", lambda strict=False: [("Explorer", "x")])
    monkeypatch.setattr(obssetup, "SETTLE_S", 0.05)
    opened = []
    monkeypatch.setattr(app_settings.launch, "open_url", opened.append)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        for _i in range(10):
            app._drain_events()
            QApplication.instance().processEvents()
        assert app._obs_setup is None and pc.read() == FULL                 # nothing by itself, also not at the start
        app.settings.set("rec_on", True)
        app.settings.set("rec_folder", str(tmp_path_factory.mktemp("rec")))
        app._guide_open("obs")
        assert [r[0] for r in app._guide[2]] == ["folder", "sound", "choice", "auto", "values", "trial"]
        below = [w for w in test_uimodel._walk(app._guide[1]) if isinstance(w, ui.Button)]
        twin = next(w for w in below if w.cget("text") == "OBS einrichten")
        button = app._qt_reg["st.more.obs_setup"]
        app._guide_tick()
        assert twin._dbdms_primary and [r[1] and r[1].get() for r in app._guide[2]] == ["erledigt", None, None, "offen", "offen", "offen"]
        assert app.rec_port_var.get().isdigit()                             # a port stands there, but nothing has answered yet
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
        end = time.monotonic() + 20
        while app._obs_setup is not None and time.monotonic() < end:
            app._drain_events()
            time.sleep(0.01)
        assert twin.cget("text") == "OBS einrichten" and "WebSocket-Server geht an" in twin._dbdms_tip()
        assert app.obs_setup_var.get() == obssetup.text(CANCELLED, True)
        app._obs_tested = app._obs_login()                                  # the test of the connection went well
        app._guide_tick()
        states = [r[1] and r[1].get() for r in app._guide[2]]               # discord, microphone and the profile are a choice
        assert states == ["erledigt", None, None, "erledigt", "erledigt", "offen"]
        assert app._guide[3].get() == "5 von 6 Schritten erledigt" and app._guide[2][5][3]._dbdms_primary
        app._qt_reg["st.more.obs_page"].invoke()
        assert opened == ["https://obsproject.com/download"] and tooltip.missing(app.ui_root) == []
        app.obs_setup_start()
        run = app._obs_setup[0]
    finally:
        app.quit()
    assert run.cancelled                                                    # nothing is written after the program has ended


def test_the_trial_at_the_end_of_the_window(app_root, tmp_path_factory, monkeypatch):
    from fogscout import obstrial
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    asked = []
    monkeypatch.setattr(app.recorder, "trial", lambda known: asked.append(known))
    try:
        app.settings.set("rec_on", True)
        app.settings.set("rec_folder", str(tmp_path_factory.mktemp("rec")))
        app.settings.set("rec_audio_mic", False)
        app._guide_open("obs")
        assert not asked                                                    # only with the click …
        step, state, _label, button = app._guide[2][-1]
        labels = lambda: [w.cget("text") for w in test_uimodel._walk(app._guide[1]) if isinstance(w, ui.Label)]     # noqa: E731

        def said(what, **more):
            app._rec_event("obs_trial", {"what": what, **more})
            app._guide_tick()
            assert obstrial.text(what, **more) in labels()
            return state.get(), str(button.cget("state"))
        assert (step, state.get()) == ("trial", "offen")
        button.invoke()
        assert asked == [()] and app.obs_trial_var.get() == obstrial.text(obstrial.RUNS)
        assert said(obstrial.VOICES, names=("Headset",)) == ("offen", "normal")
        button.invoke()                                                     # … and a second one says that it may be heard
        assert asked.pop() == ("Headset",)
        app._guide_tick()
        assert str(button.cget("state")) == "disabled"
        app.obs_trial_click()
        assert len(asked) == 1
        assert said(obstrial.CHECKS) == ("offen", "disabled") and said(obstrial.BLACK) == ("offen", "normal")
        button.invoke()
        assert said(obstrial.LATER) == ("erledigt", "normal") and app._guide[3].get() == "Alle Schritte erledigt."
        app.settings.set("rec_audio_mic", True)                             # another recording than the one that was tried
        app._guide_tick()
        assert state.get() == "offen"
        app.settings.set("rec_audio_mic", False)
        app._guide_tick()
        assert state.get() == "erledigt"
        # what comes in the way before anything is asked of OBS; a trial that went well stays one
        for change, back, what in ((lambda: setattr(app, "_hist", {}), lambda: setattr(app, "_hist", None), obstrial.ROUND),
                                   (lambda: setattr(app, "_obs_own_busy", True), lambda: setattr(app, "_obs_own_busy", False), obstrial.WAIT),
                                   (lambda: app.obs_own_var.set("Eigenes Profil anlegen"),
                                    lambda: app.obs_own_var.set("Meine Einrichtung behalten"), obstrial.FIRST)):
            change()
            app.obs_trial_click()
            assert app.obs_trial_var.get() == obstrial.text(what) and len(asked) == 2, what
            back()
        app._guide_tick()
        assert state.get() == "erledigt"
        # the sound is the user's own business in OBS: that is said before the click
        assert app.obs_trial_note_var.get() == ""
        app.settings.set("rec_audio", False)
        app._guide_tick()
        assert "vielleicht auch dein Mikrofon" in app.obs_trial_note_var.get() and app.obs_trial_note_var.get() in labels()
        # the choice of the profile is locked here as it is in the settings
        twin = next(w for w in test_uimodel._walk(app._guide[1]) if isinstance(w, ui.Combobox))
        app._qt_reg["st.more.obs_own"].configure(state="disabled")
        app._obs_guide_tick(app._guide[2])
        assert str(twin.cget("state")) == "disabled" and list(twin.cget("values")) == ["Meine Einrichtung behalten", "Eigenes Profil anlegen"]
    finally:
        app.quit()


def test_it_says_when_it_opened_obs_and_in_what_profile():
    from types import SimpleNamespace
    from fogscout import toast
    from fogscout.app_settings import SettingsTab
    said = []
    app = SimpleNamespace(_note=lambda title, text, over_game=False: said.append((title, text, over_game)))
    SettingsTab._rec_event(app, "opened", {"ours": True, "problem": ""})
    SettingsTab._rec_event(app, "opened", {"ours": False, "problem": "Etwas fehlt."})
    assert said == [("Fog Scout hat OBS geöffnet", "OBS nutzt das Profil „Fog Scout“. Deine Runden werden aufgenommen.", True),
                    ("Fog Scout hat OBS geöffnet", "Deine Runden werden aufgenommen. Etwas fehlt.", True)]
    assert toast.kind_of(said[0][0]) == ("ok", "video")


def test_the_choice_and_the_way_back_in_the_whole_program(app_root, monkeypatch):
    from fogscout import tooltip
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        assert app.recorder.own.path == os.path.join(app.data_dir, "obs_own.json")
        choice, back = app._qt_reg["st.more.obs_own"], app._qt_reg["st.more.obs_back"]
        assert choice.get() == "Meine Einrichtung behalten" and not back.winfo_manager()
        assert "eigene Szenensammlung" in choice._dbdms_tip() and tooltip.missing(app.ui_root) == []
        sent = []
        monkeypatch.setattr(app.recorder, "own_back", lambda: sent.append("back"))
        app._rec_event("obs_own", {"what": obsown.READY, "wanted": True})
        assert choice.get() == "Eigenes Profil anlegen" and back.winfo_manager()
        assert app._qt_reg["st.more.obs_own_state"].cget("textvariable").get() == obsown.TEXTS[obsown.READY]
        app._rec_event("obs_own", {"what": obsown.CHOSEN, "wanted": True})      # the way back stays, and so does the choice
        assert choice.get() == "Eigenes Profil anlegen" and back.winfo_manager()
        back.invoke()
        assert sent == ["back"]
        app._rec_event("obs_own", {"what": obsown.BACK, "wanted": False})
        assert choice.get() == "Meine Einrichtung behalten" and not back.winfo_manager()
    finally:
        app.quit()


def test_the_real_settings_keep_the_stored_two_when_windows_cannot_encrypt(app_root, monkeypatch):
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        app.settings.set("rec_port", 4455)
        app.settings.set("rec_password", "stored before")

        def protect(_secret):
            raise spotify.CannotProtect("no DPAPI")
        with monkeypatch.context() as m:
            m.setattr(spotify, "protect", protect)
            assert not app._obs_login_take(4777, SECRET)
            app.rec_pre_var.set(not app.rec_pre_var.get())
            app._rec_setting()
        assert (app.settings.get("rec_port"), app.settings.get("rec_password")) == (4455, "stored before")
        assert app._obs_login() == (4777, SECRET)
        app.rec_pw_var.set("typed later")                                   # it can be encrypted again: both are stored
        assert app.settings.get("rec_port") == 4777 and app_settings.read_password(app.settings.get("rec_password")) == ("typed later", True)
    finally:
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


# ------------------------------------------------------------------ Fog Scout's own profile: the choice and the way back
class Rec:
    def __init__(self):
        self.asked = []

    def own_want(self, on):
        self.asked.append("want" if on else "want no more")

    def own_make(self):
        self.asked.append("make")

    def own_back(self):
        self.asked.append("back")


@pytest.fixture
def chooser(desk):
    """The desk with the choice, as the settings make it."""
    d = desk
    d._obs_owns = {"keep": "Meine Einrichtung behalten", "own": "Eigenes Profil anlegen"}
    d.obs_own_var, d.obs_own_state_var = ui.StringVar(value=d._obs_owns["keep"]), ui.StringVar(value="")
    d.obs_own_label, d.obs_back_btn = ui.Label(None), ui.Button(None)
    d.recorder = Rec()
    d.recorder.open_obs = d.does_not_open
    return d


def server_is_on(d, obs):
    """In one go, over what stands there: the run may be reading, and here it does not wait before it reads again (LOOK_S)."""
    new = json.dumps({**FULL, "server_port": obs.port, "server_enabled": True}).encode("utf-8")
    with open(d.pc.file, "r+b", buffering=0) as fh:
        fh.write(new.ljust(os.path.getsize(d.pc.file)))
    d.pc.is_running = True


def test_the_usual_choice_makes_nothing_in_obs(chooser, obs):
    server_is_on(chooser, obs)
    chooser.obs_setup_click()
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.tests and not chooser.recorder.asked and not chooser._obs_own_busy


def test_the_choice_alone_does_nothing_and_the_click_does(chooser, obs):
    server_is_on(chooser, obs)
    chooser.obs_own_var.set("Eigenes Profil anlegen")
    assert not chooser.recorder.asked
    chooser.obs_setup_click()
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.recorder.asked == ["want", "make"] and chooser._obs_own_busy
    chooser.obs_setup_click()                                   # they are being made: no second one
    assert chooser._obs_setup is None
    chooser._obs_own_said(obsown.READY, True)
    assert not chooser._obs_own_busy and chooser._obs_own_used and chooser._obs_own_picked()


def test_a_connection_that_works_needs_nothing_of_the_file(chooser, obs, monkeypatch):
    monkeypatch.setattr(obssetup.Setup, "run", lambda self: pytest.fail("the file of OBS was looked at"))
    chooser.rec_port_var.set(str(obs.port))
    chooser.rec_pw_var.set(SECRET)
    chooser.obs_own_var.set("Eigenes Profil anlegen")
    chooser.obs_setup_click()
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.recorder.asked == ["want", "make"] and chooser.rec_pw_var.get() == SECRET


def test_a_set_up_that_fails_makes_nothing(chooser, monkeypatch):
    monkeypatch.setattr(obsrec, "obs_exe", lambda: None)
    chooser.obs_own_var.set("Eigenes Profil anlegen")
    chooser.obs_setup_click()
    assert chooser.recorder.asked == ["want"]                   # at once, not only when OBS has answered
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.recorder.asked == ["want", "want no more"] and not chooser._obs_own_busy
    chooser._obs_own_said("", False)                            # what the recorder says to that: the choice stays for the next click
    assert chooser._obs_own_picked() and not chooser._obs_own_used and chooser.obs_own_state_var.get() == ""
    assert "" not in [line for _c, line in chooser.logs]


@pytest.mark.parametrize("at_click, asked", [("keep", []), ("own", ["want", "make"])])
def test_what_was_chosen_at_the_click_counts(chooser, obs, at_click, asked):
    chooser.pc.is_running = True                                # OBS is open, its server off: it waits
    chooser.pc.file.write_text(json.dumps({**FULL, "server_enabled": False}), encoding="utf-8")
    chooser.obs_own_var.set(chooser._obs_owns[at_click])
    chooser.obs_setup_click()
    chooser.drain(lambda: chooser.obs_setup_var.get() == obssetup.text(obssetup.CLOSE))
    chooser.obs_own_var.set(chooser._obs_owns["own" if at_click == "keep" else "keep"])
    server_is_on(chooser, obs)
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.tests and chooser.recorder.asked == asked


def test_the_way_back_ends_a_set_up_that_still_waits(chooser):
    chooser.pc.is_running = True
    chooser.pc.file.write_text(json.dumps({**FULL, "server_enabled": False}), encoding="utf-8")
    chooser._obs_own_said(obsown.OUTSIDE, True)
    chooser.obs_setup_click()
    chooser.obs_own_back()
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.recorder.asked == ["want", "back", "want no more"]


def test_back_by_the_button_and_by_the_choice(chooser, obs):
    chooser._obs_own_said(obsown.STAYS, True)
    chooser.obs_own_back()
    assert chooser.recorder.asked == ["back"]
    server_is_on(chooser, obs)
    chooser.obs_own_var.set("Meine Einrichtung behalten")
    chooser.obs_setup_click()
    chooser.drain(lambda: chooser._obs_setup is None)
    assert chooser.recorder.asked == ["back", "back"]


@pytest.mark.parametrize("used", [True, False])
@pytest.mark.parametrize("what", sorted(set(obsown.TEXTS) - {obsown.WORKING}))
def test_what_the_settings_say_of_it(chooser, what, used):
    chooser._obs_own_said(what, used)
    chooser._obs_own_said(what, used)
    assert chooser.obs_own_state_var.get() == obsown.TEXTS[what]
    assert len([1 for _c, line in chooser.logs if line == obsown.TEXTS[what]]) == 1
    assert chooser._obs_own_used == used and chooser._obs_own_picked() == used
