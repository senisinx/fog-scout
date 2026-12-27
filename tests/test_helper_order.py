"""FSC-0025: the admin helper gets an order of fixed words instead of files, and answers with its exit code alone.

No test reaches the real hosts file: hosts_path() is a copy or conftest's lock, the helper as a program runs only
through hostsedit_guarded.py, nothing is ever started with "runas" and the DNS cache of Windows stays as it is."""
import ast
import builtins
import ctypes
import itertools
import os
import pathlib
import queue
import shutil
import subprocess
import sys
import threading
import time
import types

import pytest

from fogscout import __main__ as entry
from fogscout import hostsedit, regions

WIN = sys.platform == "win32"
windows = pytest.mark.skipif(not WIN, reason="a process handle of Windows")
HERE = pathlib.Path(__file__).resolve().parent
GUARDED = HERE / "hostsedit_guarded.py"
GUARD = 77
PLAIN = b"127.0.0.1 localhost\r\n192.168.1.10 nas.local # caf\xe9\r\n"

# Written out on purpose: what is blocked must not be compared with the program's own table.
VISIBLE = ("eu-central-1 eu-west-1 eu-west-2 us-east-1 us-east-2 us-west-1 us-west-2 ca-central-1 sa-east-1 "
           "ap-northeast-1 ap-northeast-2 ap-south-1 ap-southeast-1 ap-east-1 ap-southeast-2").split()
OTHERS = ("eu-north-1 eu-west-3 eu-south-1 af-south-1 me-south-1 ap-northeast-3 ap-southeast-5 ap-southeast-7 "
          "cn-north-1 cn-northwest-1").split()
SERVICE = {"ap-east-1": "ec2.ap-east-1.amazonaws.com", "cn-north-1": "gamelift.cn-north-1.amazonaws.com.cn",
           "cn-northwest-1": "gamelift.cn-northwest-1.amazonaws.com.cn"}


def names_of(codes):
    return {n for c in codes for n in (SERVICE.get(c, f"gamelift.{c}.amazonaws.com"), f"gamelift-ping.{c}.api.aws")}


def blocked(data: bytes) -> set:
    return {line.split()[1] for line in data.decode("latin-1").splitlines() if line.startswith("0.0.0.0 ")}


# ------------------------------------------------------------------ the names these tests take for granted
def helper(*words) -> int:
    """The helper in this process: hostsedit.main(argv) returns the exit code."""
    return hostsedit.main(["hostsedit.py", *words])


def run_job(allowed, **more) -> dict:
    """regions.run_job(allowed, hwnd=None, waiting=None): the allowed regions, None = release all."""
    return regions.run_job(allowed, **more)


def outcome(code) -> dict:
    """regions.outcome(code) – {"ok": True, "changed": …} or {"ok": False, "error": text}."""
    return regions.outcome(code)


def order_of(allowed) -> list:
    """regions.order(allowed): the three words for the command line."""
    return regions.order(allowed)


# ------------------------------------------------------------------ fixtures
@pytest.fixture(autouse=True)
def nothing_real(monkeypatch):
    """Neither the DNS cache nor "runas", whatever a test does."""
    real = getattr(ctypes, "WinDLL", None)

    def dll(name, *a, **k):
        if str(name).lower() in ("dnsapi", "shell32"):
            pytest.fail(f"{name} was asked for")
        return real(name, *a, **k)
    if real:
        monkeypatch.setattr(ctypes, "WinDLL", dll)
    monkeypatch.setattr(hostsedit, "flush_dns", lambda: True)


@pytest.fixture
def hosts(tmp_path, monkeypatch):
    f = tmp_path / "etc" / "hosts"
    f.parent.mkdir()
    f.write_bytes(PLAIN)
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: str(f))
    return f


def backup_of(hosts):
    return hosts.with_name("hosts.fogscout-backup")


class Broken:
    """An open file on which one thing fails. ``left``: bytes that still get through."""

    def __init__(self, fh, method, left=0, error=None):
        self.__dict__.update(_fh=fh, _method=method, _left=left, _error=error or OSError(28, "no space"))

    def __getattr__(self, name):
        real = getattr(self._fh, name)
        if name != self._method:
            return real

        def fail(*a):
            if name == "write" and self._left:
                self._fh.write(a[0][:self._left])
                self._fh.flush()
            if name == "close":
                real()
            raise self._error
        return fail

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        if self._method == "close":
            self._fh.close()
            if _a[0] is None:
                raise self._error
        self._fh.close()

    def __iter__(self):
        return iter(self._fh)


@pytest.fixture
def opening(monkeypatch):
    """``opening(when, answer)``: open() of a file for which ``when(path, mode)`` holds gives ``answer(real file)``."""
    real, rules = builtins.open, []

    def fake(file, mode="r", *a, **k):
        for when, answer in rules:
            if when(str(file), mode):
                return answer(lambda: real(file, mode, *a, **k))
        return real(file, mode, *a, **k)
    monkeypatch.setattr(builtins, "open", fake)
    return lambda when, answer: rules.append((when, answer))


def raising(error):
    def answer(_real):
        raise error
    return answer


def win_error(number):
    """As Windows reports it: 32 and 33 arrive as PermissionError too."""
    e = PermissionError(13, "in use")
    e.winerror = number
    return e


# ------------------------------------------------------------------ 1: the old order is not understood any more
def test_1_two_paths_open_nothing(tmp_path, monkeypatch):
    job, res = tmp_path / "job.json", tmp_path / "result.json"
    job.write_text('{"action": "release", "block": [], "allowed": [], "remove_foreign": true}', encoding="utf-8")
    res.write_bytes(b"")
    opened = []
    monkeypatch.setattr(builtins, "open", lambda f, *a, **k: opened.append(str(f)) or pytest.fail(f"opened {f}"))
    monkeypatch.setattr(os, "open", lambda f, *a, **k: opened.append(str(f)) or pytest.fail(f"opened {f}"))
    assert helper(str(job), str(res)) == 2 and opened == []


# ------------------------------------------------------------------ 2: a valid order
def test_2_allow_again_and_release(hosts):
    assert helper("v2", "allow", "eu-central-1,eu-west-1") == 10
    now = hosts.read_bytes()
    assert blocked(now) == names_of(set(VISIBLE + OTHERS) - {"eu-central-1", "eu-west-1"}) and len(blocked(now)) == 46
    assert now.startswith(PLAIN)
    assert helper("v2", "allow", "eu-central-1,eu-west-1") == 11 and hosts.read_bytes() == now
    assert helper("v2", "release", "all") == 10 and hosts.read_bytes() == PLAIN
    assert helper("v2", "release", "all") == 11
    assert backup_of(hosts).read_bytes() == PLAIN


def test_2_lines_of_other_programs_for_these_servers_go(hosts):
    hosts.write_bytes(PLAIN + b"0.0.0.0 gamelift.eu-west-1.amazonaws.com\r\n")
    assert helper("v2", "allow", "eu-west-1") == 10
    assert "gamelift.eu-west-1.amazonaws.com" not in blocked(hosts.read_bytes())


# ------------------------------------------------------------------ 3: anything else
WRONG = [
    (), ("v2",), ("v2", "allow"), ("v2", "allow", "eu-west-1", "more"), ("v2", "release"), ("v2", "release", "all", "x"),
    ("v1", "allow", "eu-west-1"), ("V2", "allow", "eu-west-1"), ("", "allow", "eu-west-1"),
    ("v2", "Allow", "eu-west-1"), ("v2", "block", "eu-west-1"), ("v2", "", "eu-west-1"),
    ("v2", "allow", ""), ("v2", "allow", "all"), ("v2", "allow", "EU-WEST-1"), ("v2", "allow", " eu-west-1"),
    ("v2", "allow", "eu-west-1 "), ("v2", "allow", "eu-west-1,"), ("v2", "allow", ",eu-west-1"),
    ("v2", "allow", "eu-west-1, us-east-1"), ("v2", "allow", "eu-west-1;us-east-1"), ("v2", "allow", "eu-west-1\n"),
    ("v2", "allow", "eu-west-1,eu-west-1"), ("v2", "allow", "eu-west-1,eu-central-1"), ("v2", "allow", ",".join(VISIBLE)),
    ("v2", "allow", "eu-north-1"), ("v2", "allow", "eu-west-1,mars-1"), ("v2", "allow", "gamelift.eu-west-1.amazonaws.com"),
    ("v2", "allow", r"C:\Windows\win.ini"), ("v2", "allow", "eu-west-\u0661"), ("v2", "release", "eu-west-1"),
    ("v2", "release", ""), ("v2", "release", "ALL"), ("v2", "allow", "eu-west-1" * 5000)]


@pytest.mark.parametrize("words", WRONG, ids=lambda w: " ".join(w)[:50].encode("ascii", "replace").decode() or "nothing")
def test_3_an_order_that_is_not_exactly_one_of_ours_asks_for_no_path(words, monkeypatch):
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: pytest.fail("the path was asked for"))
    assert helper(*words) == 2


# ------------------------------------------------------------------ 4: where it failed
def _is(hosts, mode):
    return lambda path, m: path == str(hosts) and m == mode


BEFORE = {
    "read, denied": (20, "rb", PermissionError(13, "denied")), "read, gone": (21, "rb", FileNotFoundError(2, "gone")),
    "read, in use": (22, "rb", win_error(32)), "read, locked": (22, "rb", win_error(33)),
    "read, other": (24, "rb", OSError(5, "input/output")), "open, denied": (20, "r+b", PermissionError(13, "denied")),
    "open, gone": (21, "r+b", FileNotFoundError(2, "gone")), "open, in use": (22, "r+b", win_error(32)),
    "open, other": (24, "r+b", OSError(5, "input/output")), "not foreseen": (24, "r+b", RuntimeError("?"))}


@pytest.mark.parametrize("what", BEFORE)
def test_4_a_failure_before_the_first_byte_leaves_the_file_as_it_was(what, hosts, opening):
    code, mode, error = BEFORE[what]
    opening(_is(hosts, mode), raising(error))
    assert helper("v2", "allow", "eu-west-1") == code
    assert pathlib.Path(hosts).stat().st_size == len(PLAIN)
    with os.fdopen(os.open(hosts, os.O_RDONLY | getattr(os, "O_BINARY", 0)), "rb") as fh:
        assert fh.read() == PLAIN


@pytest.mark.parametrize("method, left", [("write", 0), ("write", 40), ("truncate", 0), ("flush", 0), ("close", 0)])
def test_4_a_failure_from_the_first_write_on_never_says_unchanged(method, left, hosts, opening):
    opening(_is(hosts, "r+b"), lambda real: Broken(real(), method, left))
    assert helper("v2", "allow", "eu-west-1") == 30


def test_4_the_disk_does_not_confirm(hosts, monkeypatch):
    here = []

    def sync(fd):                                                # the backup's own is let through
        if os.path.samestat(os.fstat(fd), os.stat(hosts)):
            here.append(fd)
            raise OSError(5, "input/output")
    monkeypatch.setattr(os, "fsync", sync)
    assert helper("v2", "allow", "eu-west-1") == 30 and here


def test_4_somebody_changes_it_right_after(hosts, monkeypatch):
    real = hostsedit.read_text
    seen = []

    def read(path=None):
        seen.append(path)
        return real(path) + ("1.2.3.4 other\r\n" if len(seen) > 1 else "")
    monkeypatch.setattr(hostsedit, "read_text", read)
    assert helper("v2", "allow", "eu-west-1") == 31


def test_4_it_cannot_be_read_again(hosts, monkeypatch):
    real = hostsedit.read_text
    seen = []

    def read(path=None):
        seen.append(path)
        if len(seen) > 1:
            raise PermissionError(13, "denied")
        return real(path)
    monkeypatch.setattr(hostsedit, "read_text", read)
    assert helper("v2", "allow", "eu-west-1") == 32 and len(blocked(hosts.read_bytes())) == 48


def test_4_something_not_foreseen_after_the_first_write(hosts, opening):
    opening(_is(hosts, "r+b"), lambda real: Broken(real(), "write", 40, error=RuntimeError("?")))
    assert helper("v2", "allow", "eu-west-1") == 39


@pytest.mark.parametrize("written", [True, False])
def test_4_the_read_only_mark_that_does_not_come_back_is_told(written, hosts, opening, monkeypatch):
    """_set_readonly(path, on) – before, whether it worked was asked nowhere. It never turns a failure into a success."""
    calls = []

    def mark(_path, on):
        calls.append(on)
        if on:
            raise OSError(5, "refused")
        return True
    monkeypatch.setattr(hostsedit, "_set_readonly", mark)
    if not written:
        opening(_is(hosts, "r+b"), lambda real: Broken(real(), "write", 40))
    flushed = []
    monkeypatch.setattr(hostsedit, "flush_dns", lambda: flushed.append(1))
    assert helper("v2", "allow", "eu-west-1") == (39 if written else 30) and calls == [False, True]
    assert flushed == [1]                                        # 1.61.11: what was written counts for Windows at once


def test_4_the_file_is_never_emptied_before_it_is_written(hosts, opening):
    """1.50.5 (review): "wb" emptied it first. A shorter text still ends where it should."""
    modes = []
    opening(lambda path, mode: path == str(hosts) and modes.append(mode), None)
    assert helper("v2", "allow", "eu-west-1") == 10
    size = hosts.stat().st_size
    assert helper("v2", "release", "all") == 10 and hosts.read_bytes() == PLAIN and len(PLAIN) < size
    assert modes.count("r+b") == 2 and set(modes) == {"rb", "r+b"}


@windows
def test_4_a_read_only_file_is_written_and_read_only_again(hosts):
    os.chmod(hosts, 0o444)
    try:
        assert helper("v2", "allow", "eu-west-1") == 10 and not os.stat(hosts).st_mode & 0o200
    finally:
        os.chmod(hosts, 0o666)


OTHERS_LINE = b"192.168.1.20 printer.local\r\n"


@pytest.mark.parametrize("backup", [None, b"# the original\r\n"])
@pytest.mark.parametrize("when", ["before the backup", "after the backup", "same length"])
def test_4_what_another_program_writes_meanwhile_is_not_lost(when, backup, hosts, opening, monkeypatch):
    """Read, then somebody saves, then we would write what we had read: their entry was gone from the file – and from a
    backup made just now. Nothing is written, and no backup of the old state stays from this run."""
    if backup:
        backup_of(hosts).write_bytes(backup)
    theirs = PLAIN.replace(b"192.168.1.10", b"192.168.1.99") if when == "same length" else PLAIN + OTHERS_LINE
    modes = []

    def save():
        with os.fdopen(os.open(hosts, os.O_WRONLY | os.O_TRUNC | getattr(os, "O_BINARY", 0)), "wb") as fh:
            fh.write(theirs)
    if when == "before the backup":
        real = hostsedit.build
        monkeypatch.setattr(hostsedit, "build", lambda *a, **k: (save(), real(*a, **k))[1])
    else:
        real = hostsedit._set_readonly
        monkeypatch.setattr(hostsedit, "_set_readonly", lambda path, on: (on or save(), real(path, on))[1])
    opening(lambda path, mode: path == str(hosts) and modes.append(mode), None)
    assert helper("v2", "allow", "eu-west-1") == 26
    assert hosts.read_bytes() == theirs
    assert sorted(x.name for x in hosts.parent.iterdir()) == ["hosts"] + ["hosts.fogscout-backup"] * bool(backup)
    assert not backup or backup_of(hosts).read_bytes() == backup
    assert modes.count("r+b") == (when != "before the backup")   # looked at through the file it would write to
    monkeypatch.undo()                                           # both fixtures' and this test's: set again what is needed
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: str(hosts))
    monkeypatch.setattr(hostsedit, "flush_dns", lambda: True)
    assert helper("v2", "allow", "eu-west-1") == 10              # once more, by hand: with their entry
    assert hosts.read_bytes().startswith(theirs) and backup_of(hosts).read_bytes() == (backup or theirs)


def between(monkeypatch, do):
    """``do`` right before the hosts file is opened for writing: after the backup, before the second look."""
    real = hostsedit._set_readonly
    monkeypatch.setattr(hostsedit, "_set_readonly", lambda path, on: (on or do(), real(path, on))[1])


@pytest.mark.parametrize("backup", [None, b"# the original\r\n"])
@pytest.mark.parametrize("changed", [False, True])
@pytest.mark.parametrize("error, code", [(PermissionError(13, "no"), 20), (FileNotFoundError(2, "gone"), 21),
                                         (win_error(32), 22), (OSError(5, "disk"), 24), (ValueError("x"), 24)])
@pytest.mark.parametrize("where", ["read-only mark", "open"])
def test_4_nothing_written_so_no_backup_of_this_run_stays(where, error, code, changed, backup, hosts, opening, monkeypatch):
    """A backup made just now while another program saved would pass for the original ever after (review, second round)."""
    if backup:
        backup_of(hosts).write_bytes(backup)
    now = PLAIN + OTHERS_LINE * changed

    def do():
        hosts.write_bytes(now)
        if where == "read-only mark":
            raise error
    between(monkeypatch, do)
    if where == "open":
        opening(lambda path, mode: path == str(hosts) and mode == "r+b", raising(error))
    assert helper("v2", "allow", "eu-west-1") == code
    assert hosts.read_bytes() == now
    assert backup_of(hosts).exists() == bool(backup) and (not backup or backup_of(hosts).read_bytes() == backup)


@pytest.mark.parametrize("code", [30, 31, 32, 39])
def test_4_once_writing_has_begun_the_backup_of_this_run_stays(code, hosts, monkeypatch):
    real = hostsedit._write
    monkeypatch.setattr(hostsedit, "_write", lambda *a: (real(*a), code)[1])
    assert helper("v2", "allow", "eu-west-1") == code
    assert backup_of(hosts).read_bytes() == PLAIN and hosts.read_bytes() != PLAIN


@pytest.mark.parametrize("how", ["another file, other bytes", "another file, same bytes", "same file, other bytes", "a folder"])
def test_4_a_backup_somebody_put_there_meanwhile_stays(how, hosts, tmp_path, monkeypatch):
    place, theirs = backup_of(hosts), PLAIN if "same bytes" in how else b"# their archive\r\n"

    def do():
        hosts.write_bytes(PLAIN + OTHERS_LINE)
        if how == "same file, other bytes":
            with open(place, "r+b") as fh:
                fh.write(theirs)
                fh.truncate()
            return
        os.rename(place, tmp_path / "ours")                      # kept, so its number is not given out again
        place.mkdir() if how == "a folder" else place.write_bytes(theirs)
    between(monkeypatch, do)
    assert helper("v2", "allow", "eu-west-1") == 26
    assert place.is_dir() if how == "a folder" else place.read_bytes() == theirs


def test_4_a_backup_that_does_not_go_away_changes_nothing_about_the_answer(hosts, monkeypatch):
    real = hostsedit._set_readonly
    monkeypatch.setattr(hostsedit, "_set_readonly", lambda path, on: (hosts.write_bytes(PLAIN + OTHERS_LINE), real(path, on))[1])

    def refuse(_path):
        raise PermissionError(13, "in use")
    monkeypatch.setattr(os, "remove", refuse)
    assert helper("v2", "allow", "eu-west-1") == 26 and hosts.read_bytes() == PLAIN + OTHERS_LINE


def test_4_the_read_only_mark_comes_back_when_nothing_was_written(hosts, monkeypatch):
    calls = []

    def mark(_path, on):
        calls.append(on)
        if not on:
            with open(hosts, "ab") as fh:
                fh.write(OTHERS_LINE)
        return True
    monkeypatch.setattr(hostsedit, "_set_readonly", mark)
    assert helper("v2", "allow", "eu-west-1") == 26 and calls == [False, True]
    assert hosts.read_bytes() == PLAIN + OTHERS_LINE


# ------------------------------------------------------------------ 5: every code has its words
CODES = (2, 20, 21, 22, 23, 24, 25, 26, 27, 30, 31, 32, 39)
STRANGE = (0, 1, 5, 259, 0xC0000005, None)


def test_5_ten_and_eleven_are_the_only_successes():
    assert outcome(10) == {"ok": True, "changed": True} and outcome(11) == {"ok": True, "changed": False}
    assert all(outcome(c)["ok"] is False and "changed" not in outcome(c) for c in CODES + STRANGE)


def test_5_every_code_has_one_text_of_its_own_and_shows_its_number():
    texts = {c: outcome(c)["error"] for c in CODES}
    assert len({t.replace(str(c), "#") for c, t in texts.items()}) == len(CODES)
    assert all(str(c) in t for c, t in texts.items()), texts
    assert {c for c, t in texts.items() if "unverändert" in t.lower()} == {2, 20, 22, 23, 24, 25, 27}


@pytest.mark.parametrize("code", STRANGE)
def test_5_an_end_that_is_not_ours_is_unclear(code):
    text = outcome(code)["error"].lower()
    assert "unklar" in text and "unverändert" not in text and (str(code).lower() in text) is (code is not None)


def test_5_the_words_are_there_in_every_language():
    from fogscout import i18n
    german = {c: outcome(c)["error"] for c in CODES + (0,)}
    try:
        for lang in ("en", "it", "ja", "ko", "ru", "zh"):
            i18n.set_language(lang)
            same = [c for c, t in german.items() if outcome(c)["error"] == t]
            assert same == [], (lang, same)
    finally:
        i18n.set_language("de")


# ------------------------------------------------------------------ 6: no files
def test_6_the_order_needs_no_folder_and_no_file(hosts, monkeypatch):
    import tempfile
    for name in ("mkdtemp", "mkstemp", "NamedTemporaryFile", "TemporaryDirectory"):
        monkeypatch.setattr(tempfile, name, lambda *a, **k: pytest.fail("a temporary file"))
    monkeypatch.setattr(regions, "IS_WIN", True)
    monkeypatch.setattr(regions, "_already_elevated", lambda: False)
    asked = []

    def start(name, args, hwnd=None):
        asked.append((name, list(args)))
        return None, {"ok": False, "cancelled": True, "error": "no"}
    monkeypatch.setattr(regions, "start_elevated", start)
    assert run_job(["eu-central-1", "eu-west-1"])["cancelled"] and run_job(None)["cancelled"]
    assert asked == [("hostsedit", ["v2", "allow", "eu-central-1,eu-west-1"]), ("hostsedit", ["v2", "release", "all"])]


# ------------------------------------------------------------------ 7: it takes longer
class Kernel:
    """kernel32 for regions: ``waits`` is what WaitForSingleObject says, one after the other."""

    def __init__(self, waits, code=10):
        self.waits, self.code, self.closed, self.times = list(waits), code, [], []

    def WaitForSingleObject(self, _h, ms):
        self.times.append(ms)
        return self.waits.pop(0) if self.waits else 0

    def GetExitCodeProcess(self, _h, ref):
        if self.code is None:
            return 0
        ref._obj.value = self.code
        return 1

    def CloseHandle(self, h):
        self.closed.append(h)
        return 1


@pytest.fixture
def started(monkeypatch):
    def use(waits, code=10):
        k = Kernel(waits, code)
        monkeypatch.setattr(regions, "IS_WIN", True)
        monkeypatch.setattr(regions, "_already_elevated", lambda: False)
        monkeypatch.setattr(regions, "start_elevated", lambda *a, **kw: (4711, None))
        monkeypatch.setattr(regions, "_kernel32", lambda: k)
        return k
    return use


@windows
@pytest.mark.parametrize("code, ok", [(10, True), (30, False)])
def test_7_after_the_waiting_time_the_real_result_still_comes(code, ok, started):
    k, said = started([0x102, 0], code), []                      # WAIT_TIMEOUT, then ended
    res = run_job(["eu-west-1"], waiting=lambda: said.append(len(k.times)))
    assert res == outcome(code) and res["ok"] is ok
    assert said == [1] and k.times[0] == 90_000 and k.closed == [4711]


@windows
def test_7_no_interim_word_when_it_is_quick(started):
    k, said = started([0], 11), []
    assert run_job(None, waiting=lambda: said.append(1)) == {"ok": True, "changed": False}
    assert said == [] and k.closed == [4711]


@windows
@pytest.mark.parametrize("waits, code", [([0xFFFFFFFF], 10), ([0x102, 0xFFFFFFFF], 10), ([0], None)])
def test_7_a_wait_that_fails_is_unclear_not_unchanged(waits, code, started):
    k = started(waits, code)
    res = run_job(["eu-west-1"])
    assert res["ok"] is False and "unklar" in res["error"] and k.closed == [4711]


@windows
def test_7_started_but_no_handle_is_unclear(monkeypatch):
    class Fn:
        def __call__(self, *_a):
            return 1                                             # Windows says it worked, and names no process
    shell = types.SimpleNamespace(ShellExecuteExW=Fn())
    real = ctypes.WinDLL
    monkeypatch.setattr(ctypes, "WinDLL", lambda name, *a, **k: shell if name == "shell32" else real(name, *a, **k))
    monkeypatch.setattr(regions, "_already_elevated", lambda: False)
    res = run_job(["eu-west-1"])
    assert res["ok"] is False and "unklar" in res["error"]


# the Server tab while it waits
class Button:
    def __init__(self):
        self.off = False

    def state(self, words):
        self.off = words == ["disabled"]


class Var:
    def __init__(self):
        self.v = ""

    def set(self, v):
        self.v = v

    def get(self):
        return self.v


@pytest.fixture
def tab(monkeypatch):
    """ServerTab without a window; ``tab.pump()`` does what the program's loop does with the events."""
    from fogscout import app_server
    monkeypatch.setattr(app_server.ui, "level", lambda *a, **k: None)
    monkeypatch.setattr(regions, "current_state", lambda text=None: {
        "regions": dict.fromkeys(VISIBLE, "frei"), "own": True, "myc": False, "foreign": 0})
    monkeypatch.setattr(regions, "measure_all", lambda *a, **k: {})

    class Tab(app_server.ServerTab):
        def __init__(self):
            self._srv_busy, self._srv_last_ping, self.game, self.log = False, 0.0, None, []
            self.srv_btns = [Button(), Button(), Button()]       # ping, apply, release
            self.srv_status, self.srv_best, self.srv_pending, self.srv_summary = Var(), Var(), Var(), Var()
            self.srv_status_label, self.srv_cards = object(), types.SimpleNamespace(data=[])
            self.srv_ping, self.srv_sel, self.srv_state = {}, {"eu-west-1"}, {"own": True}
            self.settings = types.SimpleNamespace(get=lambda *a: None, set=lambda *a: None)
            self.events = queue.Queue()

        _save_soon = _inform = _regions_now_text = lambda self, *a, **k: ""
        _main_hwnd = lambda self: None                           # noqa: E731
        _ask = lambda self, *a, **k: True                        # noqa: E731

        def _log(self, text, _level=""):
            self.log.append(text)

        def pump(self, until, wait=5.0):
            end = time.time() + wait
            while time.time() < end:
                try:
                    ev = self.events.get(timeout=0.05)
                except queue.Empty:
                    continue
                {"srv_job": self._srv_job_done, "srv_ping": self._srv_ping_done,
                 "srv_wait": getattr(self, "_srv_waiting", lambda *a: None)}[ev[0]](*ev[1:])
                if ev[0] == until:
                    return
            pytest.fail(f"no {until}")

        def gate(self):
            """An event a stand-in waits for; the end of the test sets it at the latest."""
            self.gates.append(threading.Event())
            return self.gates[-1]

        @property
        def off(self):
            return [b.off for b in self.srv_btns]
    there = set(threading.enumerate())
    t = Tab()
    t.gates = []
    yield t
    # Before monkeypatch takes the stand-ins back (this fixture asked for it, so it goes first): a thread that lived on
    # would find the real run_job – and with it the real hosts file. Nothing here may outlive its test.
    for g in t.gates:
        g.set()
    # So without a limit: one that gave up would let monkeypatch go on (--timeout ends a run that hangs).
    for x in threading.enumerate():
        if x not in there and x.name in ("hosts", "ping"):
            x.join()


@pytest.fixture
def slow(tab, monkeypatch):
    """A helper that ends when the test says so, or with it."""
    end, runs = tab.gate(), []

    def run(allowed, hwnd=None, waiting=None, **_k):
        runs.append(allowed)
        if waiting:
            waiting()
        end.wait(10)
        return {"ok": True, "changed": True}
    monkeypatch.setattr(regions, "run_job", run)
    return types.SimpleNamespace(end=end, runs=runs)


def test_7_while_the_helper_still_works_only_the_ping_is_free(tab, slow):
    tab.srv_apply()
    assert tab.off == [True, True, True]
    tab.pump("srv_wait")
    assert tab.off == [False, True, True] and "arbeitet noch" in tab.srv_status.get()
    tab.srv_sel = {"eu-west-1"}                                  # the refresh took over what the file says: all
    tab.srv_apply()
    assert tab._srv_job == "late"
    tab.srv_release()
    assert slow.runs == [["eu-west-1"]]                          # no second one
    slow.end.set()
    tab.pump("srv_job")
    assert tab.off == [False, False, False] and "Übernommen" in tab.srv_status.get()
    assert slow.runs == [["eu-west-1"]]


def test_7_a_ping_meanwhile_gives_nothing_else_free(tab, slow):
    """Ping and helper share one mark today: the end of the ping would unlock "apply" under the running helper."""
    tab.srv_apply()
    tab.pump("srv_wait")
    tab.srv_measure()
    tab.pump("srv_ping")
    assert tab.off == [False, True, True]
    tab._srv_refresh()                                           # the page is opened again
    assert tab.off == [False, True, True]
    tab.srv_release()
    assert len(slow.runs) == 1
    slow.end.set()
    tab.pump("srv_job")
    assert tab.off == [False, False, False]


def test_7_the_helper_ends_while_a_ping_runs(tab, slow, monkeypatch):
    ping = tab.gate()
    monkeypatch.setattr(regions, "measure_all", lambda *a, **k: ping.wait(10) and {})
    tab.srv_apply()
    tab.pump("srv_wait")
    tab.srv_measure()
    slow.end.set()
    tab.pump("srv_job")
    ping.set()
    tab.pump("srv_ping")
    assert tab.off == [False, False, False]


def test_7_the_waiting_thread_does_not_hold_the_program_open(tab, slow):
    tab.srv_apply()
    tab.pump("srv_wait")
    mine = [t for t in threading.enumerate() if t.name == "hosts"]
    assert mine and all(t.daemon for t in mine)


def test_7_the_result_of_the_helper_does_not_end_a_ping_that_runs(tab, slow, monkeypatch):
    ping, pings = tab.gate(), []
    monkeypatch.setattr(regions, "measure_all", lambda *a, **k: pings.append(1) or ping.wait(10) and {})
    tab.srv_apply()
    tab.pump("srv_wait")
    tab.srv_measure()
    slow.end.set()
    tab.pump("srv_job")
    tab.srv_measure()                                            # no second one beside it
    assert tab.off[0] is True
    ping.set()
    tab.pump("srv_ping")
    assert pings == [1] and tab.off == [False, False, False]


@pytest.mark.parametrize("elevated", [True, False])
def test_7_windows_is_announced_only_when_it_asks(elevated, tab, slow, monkeypatch):
    asked = []
    monkeypatch.setattr(regions, "_already_elevated", lambda: elevated)
    tab._ask = lambda _title, text, *a, **k: asked.append(text)  # answered with no
    tab.srv_apply()
    tab.srv_release()
    assert len(asked) == 2 and slow.runs == []
    assert all(("Windows fragt" in t) is not elevated and "DBD neu starten" in t for t in asked)


def test_7_the_program_passes_the_interim_word_on():
    """app.py is where the events arrive; the tab above does without it."""
    source = (HERE.parent / "fogscout" / "app.py").read_text(encoding="utf-8")
    assert 'ev[0] == "srv_wait":\n            self._srv_waiting()' in source


# ------------------------------------------------------------------ 8: administrator already
def test_8_an_elevated_program_uses_the_same_codes_and_never_runas(hosts, opening, monkeypatch):
    monkeypatch.setattr(regions, "IS_WIN", True)
    monkeypatch.setattr(regions, "_already_elevated", lambda: True)
    monkeypatch.setattr(regions, "start_elevated", lambda *a, **k: pytest.fail("runas while elevated"))
    assert run_job(["eu-west-1"]) == outcome(10) and run_job(["eu-west-1"]) == outcome(11)
    assert run_job(None) == outcome(10) and hosts.read_bytes() == PLAIN
    opening(_is(hosts, "r+b"), raising(PermissionError(13, "denied")))
    assert run_job(["eu-west-1"]) == outcome(20)


# ------------------------------------------------------------------ 9: only our servers, and no real DNS call (rs_012)
def test_9_no_order_can_name_another_server(hosts):
    for evil in ("windowsupdate.microsoft.com", "eu-west-1\r\n1.2.3.4 evil", "eu-west-1,evil.com", "EU-WEST-1 evil.com"):
        assert helper("v2", "allow", evil) == 2
        assert hosts.read_bytes() == PLAIN
    assert helper("v2", "allow", "eu-west-1") == 10
    assert blocked(hosts.read_bytes()) == names_of(set(VISIBLE + OTHERS) - {"eu-west-1"})


# ------------------------------------------------------------------ 9b: what others wrote between the marks stays
KINDS = {"own": (hostsedit.BEGIN, hostsedit.END), "old name": (hostsedit.OLD_BEGIN, hostsedit.OLD_END),
         "Make Your Choice": (hostsedit.MYC_MARK, hostsedit.MYC_MARK)}
EU_1, US_1 = "gamelift.eu-west-1.amazonaws.com", "gamelift.us-east-1.amazonaws.com"
# what stands between the marks -> what is left of it
THEIRS = {
    "entry": ("192.168.1.20\tprinter.local  # office ", "192.168.1.20\tprinter.local  # office "),
    "mixed": (f"192.168.1.20 printer.local {US_1} nas.local # both", "192.168.1.20 printer.local nas.local # both"),
    "comment": ("  # my own note", "  # my own note"),
    "comment naming a server": (f"# {US_1} was slow", f"# {US_1} was slow"),
    "comment naming the tool": ("# Make Your Choice: ask Kim", "# Make Your Choice: ask Kim"),
    "switched off": (f"#192.168.1.20 {US_1}", f"#192.168.1.20 {US_1}"),
    "latin-1": ("192.168.1.20 b\xfcro.local # Ger\xe4t \x85 \x0c \xff", "192.168.1.20 b\xfcro.local # Ger\xe4t \x85 \x0c \xff"),
    "half a line": ("192.168.1.20", "192.168.1.20"),
}
# read as latin-1 these bytes are white space for Python, in UTF-8 they are part of a letter ("Åland", "à la carte")
ODD = {"85": "\xc3\x85land.local", "a0": "\xc3\xa0.local", "1c": "a\x1cb.local", "1d": "a\x1db.local", "1e": "a\x1eb.local",
       "1f": "a\x1fb.local"}
for _name, _odd in ODD.items():
    THEIRS[f"mixed {_name}"] = (f"192.168.1.20\t{US_1} {_odd}", f"192.168.1.20 {_odd}")
    THEIRS[f"entry {_name}"] = (f"192.168.1.20 {_odd} ", f"192.168.1.20 {_odd} ")
    THEIRS[f"only {_name}"] = (chr(int(_name, 16)),) * 2


def marked(kind, *between, end=True):
    first, last = KINDS[kind]
    ours = {"own": ["# Written by Fog Scout. Blocked names = x", "# allowed: x"],
            "old name": ["# Written by DbD Map Scout."], "Make Your Choice": ["# Edited by Make Your Choice (x)", "", f"# {EU_1}"] * end}[kind]
    lines = ["127.0.0.1 localhost", "", first, *ours, f"0.0.0.0 {EU_1}", *between, "", f"0.0.0.0 {US_1}"]
    return "\r\n".join(lines + [last] * end + ["10.0.0.9 after.local", ""]).encode("latin-1")


def left(data):
    return [x for x in data.decode("latin-1").split("\r\n") if x.strip(" \t")]


@pytest.mark.parametrize("what", THEIRS)
@pytest.mark.parametrize("kind", KINDS)
def test_9_a_line_of_somebody_else_between_the_marks_stays(kind, what, hosts):
    before, after = THEIRS[what]
    hosts.write_bytes(marked(kind, before, "192.168.1.21 second.local"))
    assert helper("v2", "release", "all") == 10
    released = hosts.read_bytes()
    assert left(released) == ["127.0.0.1 localhost", after, "192.168.1.21 second.local", "10.0.0.9 after.local"]
    assert helper("v2", "release", "all") == 11 and hosts.read_bytes() == released


@pytest.mark.parametrize("what", THEIRS)
@pytest.mark.parametrize("kind", KINDS)
def test_9_the_same_for_a_choice_and_the_file_does_not_grow(kind, what, hosts):
    before, after = THEIRS[what]
    hosts.write_bytes(marked(kind, before))
    assert helper("v2", "allow", "eu-west-1") == 10
    first = hosts.read_bytes()
    assert left(first)[:3] == ["127.0.0.1 localhost", after, "10.0.0.9 after.local"]
    assert left(first)[3] == hostsedit.BEGIN and left(first)[-1] == hostsedit.END
    assert helper("v2", "allow", "eu-west-1") == 11 and hosts.read_bytes() == first
    for _ in range(3):                                           # another choice and back: the very same bytes
        assert helper("v2", "allow", "us-east-1") == 10 and len(hosts.read_bytes()) == len(first)
        assert helper("v2", "allow", "eu-west-1") == 10 and hosts.read_bytes() == first


@pytest.mark.parametrize("what", THEIRS)
@pytest.mark.parametrize("kind", ["own", "old name"])
def test_9_the_uninstaller_leaves_them_as_well(kind, what, hosts):
    before, after = THEIRS[what]
    theirs = f"{hostsedit.MYC_MARK}\r\n0.0.0.0 {EU_1}\r\n\r\n10.0.0.8 x.local\r\n{hostsedit.MYC_MARK}\r\n"
    hosts.write_bytes(theirs.encode() + marked(kind, before))
    assert hostsedit.apply(None, remove_foreign=False) == 10
    new = hosts.read_bytes()
    assert new.startswith(theirs.encode())                       # Make Your Choice: not touched, to the byte
    assert left(new[len(theirs):]) == ["127.0.0.1 localhost", after, "10.0.0.9 after.local"]


@pytest.mark.parametrize("foreign", [True, False])
@pytest.mark.parametrize("what", THEIRS)
@pytest.mark.parametrize("kind", KINDS)
def test_9_without_the_end_mark_nothing_of_theirs_goes_either(kind, what, foreign, hosts):
    if kind == "Make Your Choice" and not foreign:
        pytest.skip("not touched at all then")
    before, after = THEIRS[what]
    hosts.write_bytes(marked(kind, before, end=False))
    assert hostsedit.apply(None, remove_foreign=foreign) == 10
    # the section ends at the first line that is not ours; what follows is treated like the rest of the file
    rest = [after] if foreign else [before, f"0.0.0.0 {US_1}"]
    assert left(hosts.read_bytes()) == ["127.0.0.1 localhost", *rest, "10.0.0.9 after.local"]


@pytest.mark.parametrize("what", THEIRS)
@pytest.mark.parametrize("kind", KINDS)
def test_9_what_is_said_about_the_file_fits(kind, what):
    text = marked(kind, THEIRS[what][0]).decode("latin-1")
    said, own = hostsedit.analyse(text), kind != "Make Your Choice"
    assert (said["own"], said["myc"]) == (own, not own)
    assert said["blocked_own" if own else "blocked_foreign"] == {EU_1, US_1}
    after = hostsedit.analyse(hostsedit.build(text, []))
    assert after == {"own": False, "myc": False, "blocked_own": set(), "blocked_foreign": set(),
                     "redirected_foreign": set(), "foreign_lines": 0}


@pytest.mark.parametrize("what", THEIRS)
def test_9_the_same_outside_of_any_section(what, hosts):
    before, after = THEIRS[what]
    hosts.write_bytes(f"127.0.0.1 localhost\r\n{before}\r\n0.0.0.0\t{EU_1}\r\n{before}\r\n".encode("latin-1"))
    assert helper("v2", "release", "all") == 10
    assert hosts.read_bytes() == f"127.0.0.1 localhost\r\n{after}\r\n{after}\r\n".encode("latin-1")
    assert helper("v2", "release", "all") == 11


@pytest.mark.parametrize("odd", ODD.values(), ids=ODD)
def test_9_a_name_with_such_a_byte_is_one_name(odd):
    text = f"10.0.0.8 {odd} {EU_1}\n10.0.0.9 {odd[:-6]}\xa0{US_1}\n"
    said = hostsedit.analyse(text)
    assert said["redirected_foreign"] == {EU_1} and said["foreign_lines"] == 1
    assert hostsedit.build(text, []) == f"10.0.0.8 {odd}\r\n10.0.0.9 {odd[:-6]}\xa0{US_1}\r\n"


def test_9_tabs_around_a_mark_and_an_odd_byte_before_a_comment(hosts):
    ours = f"\t{hostsedit.BEGIN} \t\r\n\t\r\n\t# allowed: x\r\n"
    hosts.write_bytes(f"{ours}\x85# allowed: theirs\r\n0.0.0.0 {EU_1}\r\n".encode("latin-1"))     # no end mark
    assert hostsedit.apply(None, remove_foreign=False) == 10
    assert hosts.read_bytes() == f"\x85# allowed: theirs\r\n0.0.0.0 {EU_1}\r\n".encode("latin-1")


def test_9_a_bare_name_as_a_comment_is_only_the_other_tools_way(hosts):
    hosts.write_bytes(marked("own", f"# {US_1}"))
    assert helper("v2", "release", "all") == 10
    assert left(hosts.read_bytes()) == ["127.0.0.1 localhost", f"# {US_1}", "10.0.0.9 after.local"]


def test_9_a_section_of_only_ours_still_leaves_nothing_behind(hosts):
    for kind in KINDS:
        hosts.write_bytes(marked(kind))
        assert helper("v2", "release", "all") == 10
        assert hosts.read_bytes() == b"127.0.0.1 localhost\r\n\r\n10.0.0.9 after.local\r\n"


# ------------------------------------------------------------------ 10: the backup is whole or not there
class Killed(BaseException):
    """The process ends here; what comes after in the helper must not count."""


def _half_copy(src, dst, *_a, **_k):
    with os.fdopen(os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0)), "wb") as fh:
        fh.write(PLAIN[:20])
    raise OSError(28, "no space")


def _copy_breaks(monkeypatch, opening, hosts):
    """However it copies: a function of shutil or a file it writes itself."""
    for name in ("copy", "copy2", "copyfile"):
        monkeypatch.setattr(shutil, name, _half_copy)
    opening(lambda path, mode: path != str(hosts) and os.path.dirname(path) == str(hosts.parent) and set(mode) & set("wxa"),
            lambda real: Broken(real(), "write", 20))


def test_10_a_copy_that_breaks_off_is_no_backup(hosts, opening, monkeypatch):
    with monkeypatch.context() as m:
        _copy_breaks(m, opening, hosts)
        assert helper("v2", "allow", "eu-west-1") == 23
    assert hosts.read_bytes() == PLAIN and not backup_of(hosts).exists() and not hosts.with_name(PART).exists()


def test_10_and_the_next_time_it_is_made_whole(hosts, monkeypatch):
    left = []
    real = {n: getattr(os, n) for n in ("rename", "replace", "link")}

    def killed(src, dst, *a, **k):
        if str(dst) == str(backup_of(hosts)):
            left.append(str(src))
            raise Killed
        return real["rename"](src, dst, *a, **k)
    with monkeypatch.context() as m:
        for name in real:
            m.setattr(os, name, killed)
        with pytest.raises(Killed):
            helper("v2", "allow", "eu-west-1")
    assert hosts.read_bytes() == PLAIN and not backup_of(hosts).exists() and left
    pathlib.Path(left[0]).write_bytes(b"half")                   # and it was not even whole
    assert helper("v2", "allow", "eu-west-1") == 10
    assert backup_of(hosts).read_bytes() == PLAIN
    assert sorted(p.name for p in hosts.parent.iterdir()) == ["hosts", "hosts.fogscout-backup"]


def test_10_a_copy_that_differs_is_no_backup(hosts, opening, monkeypatch):
    class Wrong:
        def __init__(self, fh):
            self.fh = fh

        def __getattr__(self, name):
            return (lambda data: self.fh.write(bytes(len(data)))) if name == "write" else getattr(self.fh, name)

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            self.fh.close()
    for name in ("copy", "copy2", "copyfile"):
        monkeypatch.setattr(shutil, name, lambda src, dst, *a, **k: pathlib.Path(dst).write_bytes(bytes(len(PLAIN))))
    opening(lambda path, mode: path != str(hosts) and os.path.dirname(path) == str(hosts.parent) and set(mode) & set("wxa"),
            lambda real: Wrong(real()))
    assert helper("v2", "allow", "eu-west-1") == 23
    assert hosts.read_bytes() == PLAIN and not backup_of(hosts).exists()


PART = "hosts.fogscout-backup.part"


def test_10_any_other_kind_of_link_in_that_place_counts_too(hosts, monkeypatch):
    """Windows has reparse points that look like a plain file (cloud files, app aliases)."""
    part, real = hosts.with_name(PART), os.lstat
    part.write_bytes(b"half")
    monkeypatch.setattr(os, "lstat", lambda p, *a, **k: types.SimpleNamespace(
        st_mode=0o100666, st_nlink=1, st_file_attributes=0x420) if str(p) == str(part) else real(p, *a, **k))
    assert helper("v2", "allow", "eu-west-1") == 25
    assert part.read_bytes() == b"half" and hosts.read_bytes() == PLAIN


def test_10_the_name_it_has_while_it_is_written_is_a_fixed_one(hosts, opening, monkeypatch):
    """FSC-0030 looks for this name in CI – by name, without listing the folder. Made new, never opened as it lies there."""
    seen, modes, real = [], [], os.fsync
    opening(lambda path, mode: path == str(hosts.with_name(PART)) and modes.append(mode), None)
    monkeypatch.setattr(os, "fsync", lambda fd: seen.append(sorted(p.name for p in hosts.parent.iterdir())) or real(fd))
    assert "hosts" + hostsedit.BACKUP_PART == PART and helper("v2", "allow", "eu-west-1") == 10
    assert seen[0] == ["hosts", PART] and modes == ["xb", "rb"]


def test_10_a_plain_rest_is_replaced(hosts):
    hosts.with_name(PART).write_bytes(b"half")
    assert helper("v2", "allow", "eu-west-1") == 10
    assert backup_of(hosts).read_bytes() == PLAIN and not hosts.with_name(PART).exists()


@pytest.mark.parametrize("what", ["folder", "junction", "second name", "link", "link to nothing"])
def test_10_something_else_in_that_place_stops_it_before_anything_is_written(what, hosts, tmp_path, monkeypatch, dir_link):
    part, other = hosts.with_name(PART), tmp_path / "other"
    other.mkdir()
    victim = other / "victim"
    victim.write_bytes(b"keep")
    if what == "folder":
        part.mkdir()
    elif what == "junction":
        dir_link(other, part)
    elif what == "second name":
        os.link(victim, part)
    else:
        try:
            part.symlink_to(victim if what == "link" else other / "none")
        except OSError:
            pytest.skip("symlinks need a privilege on Windows")
    before = sorted(p.name for p in hosts.parent.iterdir())
    monkeypatch.setattr(hostsedit, "_write", lambda *_a: pytest.fail("written"))
    assert helper("v2", "allow", "eu-west-1") == 25
    assert hosts.read_bytes() == PLAIN and victim.read_bytes() == b"keep" and os.listdir(other) == ["victim"]
    assert sorted(p.name for p in hosts.parent.iterdir()) == before
    assert PART in outcome(25)["error"]


@pytest.mark.parametrize("name", ["hosts.fogscout-backup", "hosts.dbdmapscout-backup"])
def test_10_a_backup_that_is_there_stays(name, hosts):
    there = hosts.with_name(name)
    there.write_bytes(b"# the original\r\n")
    assert helper("v2", "allow", "eu-west-1") == 10
    assert there.read_bytes() == b"# the original\r\n"
    assert sorted(p.name for p in hosts.parent.iterdir()) == ["hosts", name]


@pytest.mark.parametrize("name, code", [("hosts.fogscout-backup", 27), ("hosts.dbdmapscout-backup", 10)])
def test_10_a_folder_with_the_name_of_the_backup_is_none(name, code, hosts):
    """1.61.11: it counted as the backup, and the file was changed without one."""
    hosts.with_name(name).mkdir()
    assert helper("v2", "allow", "eu-west-1") == code
    if code == 10:                                               # nothing of ours is in the way of the name used today
        assert backup_of(hosts).read_bytes() == PLAIN
    else:
        assert hosts.read_bytes() == PLAIN and f"{name}," in outcome(27)["error"]
        assert sorted(p.name for p in hosts.parent.iterdir()) == ["hosts", name]


def test_10_a_backup_that_appears_meanwhile_is_not_replaced(hosts, monkeypatch):
    real = os.fsync

    def sync(fd):
        if not backup_of(hosts).exists():
            backup_of(hosts).write_bytes(b"# somebody was quicker\r\n")
        return real(fd)
    monkeypatch.setattr(os, "fsync", sync)
    helper("v2", "allow", "eu-west-1")
    assert backup_of(hosts).read_bytes() == b"# somebody was quicker\r\n"


# ------------------------------------------------------------------ the command line
def test_every_choice_makes_a_short_valid_order(monkeypatch):
    """All 32 766 choices of 1 to 14 regions, in whatever order the program keeps them."""
    asked = []

    def path():
        asked.append(1)
        raise FileNotFoundError(2, "no file in this test")
    monkeypatch.setattr(hostsedit, "hosts_path", path)
    longest = n = 0
    for size in range(1, 15):
        for some in itertools.combinations(VISIBLE, size):
            words = order_of(reversed(some))
            longest, n = max(longest, len(" ".join(words))), n + 1
            assert helper(*words) == 21, words                   # taken as valid: it went on to look for the file
    assert n == len(asked) == 32766 and longest <= 175
    assert order_of(None) == ["v2", "release", "all"]


def test_the_command_line_of_the_script_and_of_the_exe(monkeypatch):
    words = order_of(["eu-west-1", "us-east-1"])
    exe, params = regions.helper_command("hostsedit", words)
    script = os.path.join(os.path.dirname(os.path.abspath(hostsedit.__file__)), "hostsedit.py")
    assert params.replace('"', "") == f"-I -S {script} v2 allow eu-west-1,us-east-1"
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\Program Files\Fog Scout\FogScout.exe")
    exe, params = regions.helper_command("hostsedit", words)
    assert exe == sys.executable and params.replace('"', "") == "--helper hostsedit v2 allow eu-west-1,us-east-1"


def test_the_entry_of_the_exe_passes_the_order_on(hosts):
    assert entry.run_helper(["hostsedit", "v2", "allow", "eu-west-1"]) == 10
    assert entry.run_helper(["hostsedit", "v2", "release", "all"]) == 10
    assert entry.run_helper(["hostsedit"]) == entry.run_helper(["hostsedit", "job.json", "result.json"]) == 2


def test_the_uninstaller_takes_only_the_own_section_out(hosts):
    foreign = b"0.0.0.0 gamelift.us-west-2.amazonaws.com\r\n"
    section = f"\r\n{hostsedit.BEGIN}\r\n0.0.0.0 gamelift.eu-west-1.amazonaws.com\r\n{hostsedit.END}\r\n".encode()
    hosts.write_bytes(PLAIN + foreign + section)
    assert entry.release_regions() is True and hosts.read_bytes() == PLAIN + foreign
    hosts.unlink()
    assert entry.release_regions() is False


@windows
@pytest.mark.parametrize("code", [0, 1, 2, 10, 11, 20, 39])
def test_a_code_comes_through_a_real_process_handle(code):
    """FSC-0030, 9: a harmless child, not the helper and not elevated."""
    child = subprocess.Popen([regions._python_exe(), "-I", "-S", "-c", f"import sys; sys.exit({code})"])
    child.wait(60)
    assert regions.exit_code(int(child._handle)) == code


# ------------------------------------------------------------------ the guard (FSC-0030, 8)
def guarded(*args) -> subprocess.CompletedProcess:
    """The one place where a test starts the helper as a program."""
    return subprocess.run([sys.executable, "-I", "-S", str(GUARDED), *map(str, args)], capture_output=True, timeout=60)


@pytest.mark.parametrize("way", ["path", "dir", "open"])
def test_the_guard_ends_the_process_before_the_hosts_file(way):
    assert guarded("--reach", way).returncode == GUARD


def test_the_guard_is_there_before_the_script_is_loaded(tmp_path):
    early = tmp_path / "early.py"                                # says it opens the file, opens nothing
    early.write_text('import sys\nsys.audit("open", r"C:\\Windows\\System32\\drivers\\etc\\hosts", "r", 0)\n', encoding="utf-8")
    assert guarded("--load", early).returncode == GUARD


@pytest.mark.parametrize("words", [("v2", "allow", "eu-west-1"), ("v2", "release", "all")])
def test_a_valid_order_gets_as_far_as_the_guard(words):
    r = guarded(*words)
    assert r.returncode == GUARD and not r.stderr


@pytest.mark.parametrize("words", [(), ("job.json", "result.json"), ("v2", "allow", "eu-west-1,evil.com")])
def test_a_wrong_order_ends_as_a_program_too(words):
    r = guarded(*words)
    assert r.returncode == 2 and not r.stderr


def starters(source: str) -> list:
    """Functions that start a program and have to do with the helper – looked up in the syntax tree, words in a
    docstring or a plain text do not count."""
    out = []
    for f in ast.walk(ast.parse(source)):
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        calls = {(c.func.value.id, c.func.attr) for c in ast.walk(f) if isinstance(c, ast.Call)
                 and isinstance(c.func, ast.Attribute) and isinstance(c.func.value, ast.Name)}
        names = {n.id for n in ast.walk(f) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(f) if isinstance(n, ast.Attribute)}
        paths = {os.path.basename(n.value.replace("\\", "/")) for n in ast.walk(f)
                 if isinstance(n, ast.Constant) and isinstance(n.value, str) and "\n" not in n.value}
        if any(m == "subprocess" for m, _a in calls) and (names & {"GUARDED", "helper_command"}
                                                          or paths & {"hostsedit.py", "hostsedit_guarded.py"}):
            out.append(f.name)
    return out


def test_only_one_function_of_the_tests_starts_the_helper():
    found = [(p.name, name) for p in sorted(HERE.glob("*.py")) for name in starters(p.read_text(encoding="utf-8"))]
    assert found == [(pathlib.Path(__file__).name, "guarded")]


def test_the_search_for_other_starts_finds_one():
    assert starters('import subprocess\ndef f():\n    subprocess.run(["python", "fogscout/hostsedit.py", "v2"])\n') == ["f"]
    assert starters('import subprocess\ndef f():\n    """Not hostsedit.py."""\n    subprocess.run(["x"])\n') == []
    assert starters('def f():\n    return "hostsedit.py"\n') == []
