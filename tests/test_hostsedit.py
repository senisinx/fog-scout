"""FSC-0003 (second review, TRIAGE-001): the admin helper – what it opens with the right to write, which jobs it takes,
what its exit code says. The number in a test's name is the finding's. No test reaches the real hosts file: here
hosts_path() is a copy or conftest's lock, and the helper as a program runs only through hostsedit_guarded.py."""
import ast
import ctypes
import json
import os
import pathlib
import subprocess
import sys
import types

import pytest

from fogscout import hostsedit, regions

WIN = sys.platform == "win32"
windows = pytest.mark.skipif(not WIN, reason="the Windows way of opening")
NAME = hostsedit.MANAGED[0]
SECTION = f"127.0.0.1 localhost\r\n\r\n{hostsedit.BEGIN}\r\n0.0.0.0 {NAME}\r\n{hostsedit.END}\r\n".encode()
RELEASE = {"action": "release", "block": [], "allowed": [], "remove_foreign": True}
BLOCK = {"action": "block", "block": [NAME], "allowed": ["eu-west-1"], "remove_foreign": True}
GUARDED = pathlib.Path(__file__).with_name("hostsedit_guarded.py")
GENERIC_WRITE = 0x40000000


@pytest.fixture
def result_file(tmp_path):
    f = tmp_path / "fogscout-region-abcd_123" / "result.json"
    f.parent.mkdir()
    f.write_bytes(b"")
    return f


@pytest.fixture
def hosts(tmp_path, monkeypatch):
    """A copy that has our section."""
    f = tmp_path / "hosts copy"
    f.write_bytes(SECTION)
    monkeypatch.setattr(hostsedit, "hosts_path", lambda: str(f))
    monkeypatch.setattr(hostsedit, "flush_dns", lambda: True)
    return f


# ------------------------------------------------------------------ 2: looked at first, the right to write after that
class Kernel:
    """kernel32 that notes what is opened, and with which rights. ``answer``: {function: stand-in for the real one}."""

    def __init__(self, real, opened, answer):
        self.__dict__.update(_real=real, _opened=opened, _answer=answer)

    def __getattr__(self, name):
        return Function(name, getattr(self._real, name), self._opened, self._answer.get(name))


class Function:
    def __init__(self, name, real, opened, answer):
        self.__dict__.update(_name=name, _real=real, _opened=opened, _answer=answer)

    def __setattr__(self, key, value):                           # argtypes, restype
        setattr(self._real, key, value)

    def __call__(self, *a):
        if self._name in ("CreateFileW", "ReOpenFile"):
            self._opened.append((self._name, a[1]))
        return self._answer(self._real, *a) if self._answer else self._real(*a)


@pytest.fixture
def kernel(monkeypatch):
    opened, answer, real = [], {}, ctypes.WinDLL if WIN else None
    monkeypatch.setattr(ctypes, "WinDLL", lambda name, **k: Kernel(real(name, **k), opened, answer)
                        if name == "kernel32" else real(name, **k), raising=False)
    return types.SimpleNamespace(opened=opened, answer=answer)


@windows
@pytest.mark.parametrize("what", ["name", "folder", "content", "second name", "linked folder"])
def test_2_a_refused_file_is_never_opened_with_the_right_to_write(what, tmp_path, result_file, kernel, dir_link):
    path = result_file
    if what == "name":
        path = result_file.with_name("other.json")
        path.write_bytes(b"")
    elif what == "folder":
        path = tmp_path / "result.json"
        path.write_bytes(b"")
    elif what == "content":
        path.write_bytes(b"keep")
    elif what == "second name":
        os.link(path, tmp_path / "second")
    else:
        (tmp_path / "other").mkdir()
        (tmp_path / "other" / "result.json").write_bytes(b"")
        dir_link(tmp_path / "other", tmp_path / "fogscout-region-zzzzzzzz")
        path = tmp_path / "fogscout-region-zzzzzzzz" / "result.json"
    with pytest.raises(PermissionError):
        hostsedit._open_result(str(path))
    assert kernel.opened and not any(rights & GENERIC_WRITE for _f, rights in kernel.opened)


def _dos_device(target):
    def answer(_real, _name, buf, _n):
        buf.value = target
        return len(target) + 2
    return answer


@windows
@pytest.mark.parametrize("target, kind", [
    ("\\Device\\LanmanRedirector\\;X:000000000001\\server\\share", 4),       # a network drive
    ("\\??\\C:\\Users", 3), ("\\??\\UNC\\server\\share", 4),                 # subst: Windows calls the first one "fixed"
    ("\\Device\\HarddiskVolume9", 2), ("\\Device\\CdRom0", 5)])              # a stick, a disc
def test_2_a_drive_that_is_not_a_disk_of_this_pc_is_refused_before_anything_is_opened(target, kind, result_file, kernel):
    kernel.answer.update(QueryDosDeviceW=_dos_device(target), GetDriveTypeW=lambda _real, _root: kind)
    with pytest.raises(PermissionError):
        hostsedit._open_result(str(result_file))
    assert kernel.opened == []


@windows
def test_2_an_object_that_lies_on_no_fixed_volume_is_not_opened_for_writing(result_file, kernel):
    """The drive letter is fine, a link inside the path led elsewhere: the object itself is asked."""
    kernel.answer["GetDriveTypeW"] = lambda real, root: 4 if root.startswith("\\\\?\\Volume") else real(root)
    with pytest.raises(PermissionError):
        hostsedit._open_result(str(result_file))
    assert [f for f, _rights in kernel.opened] == ["CreateFileW"] and not kernel.opened[0][1] & GENERIC_WRITE


@windows
def test_2_the_right_to_write_goes_to_the_object_that_was_looked_at(tmp_path, result_file, kernel, dir_link):
    """Between the two steps the path is made to lead to another file, just as empty and named alike."""
    way = tmp_path / "way"
    dir_link(result_file.parent, way)
    foreign = tmp_path / "fogscout-region-zzzzzzzz"
    foreign.mkdir()
    (foreign / "result.json").write_bytes(b"")

    def swap(real, *a):
        os.rmdir(way)                                            # the junction only
        dir_link(foreign, way)
        return real(*a)
    kernel.answer["ReOpenFile"] = swap
    with hostsedit._open_result(str(way / "result.json")) as fh:
        fh.write("{}")
    assert result_file.read_bytes() == b"{}" and (way / "result.json").read_bytes() == b""
    assert [f for f, _rights in kernel.opened] == ["CreateFileW", "ReOpenFile"]


@windows
@pytest.mark.parametrize("change", ["content", "second name", "moved"])
def test_2_what_changed_between_the_two_steps_is_seen(change, tmp_path, result_file, kernel):
    now = tmp_path / "moved.json" if change == "moved" else result_file

    def meanwhile(real, *a):
        if change == "content":
            result_file.write_bytes(b"keep")
        elif change == "second name":
            os.link(result_file, tmp_path / "second")
        else:
            os.rename(result_file, now)
        return real(*a)
    kernel.answer["ReOpenFile"] = meanwhile
    with pytest.raises(PermissionError):
        hostsedit._open_result(str(result_file))
    assert now.read_bytes() == (b"keep" if change == "content" else b"")
    os.remove(now)                                               # and no handle was left open


# ------------------------------------------------------------------ 3: only a complete job
def _run(tmp_path, data: bytes, result) -> tuple:
    job = tmp_path / "job.json"
    job.write_bytes(data)
    return hostsedit.main(["hostsedit.py", str(job), str(result)]), json.loads(result.read_text(encoding="utf-8"))


def _without(key):
    return {k: v for k, v in RELEASE.items() if k != key}


@pytest.mark.parametrize("data", [
    b"", b"{}", b"[]", b"null", b"5", b'"release"', b"not json",
    *(json.dumps(_without(k)).encode() for k in RELEASE),
    *(json.dumps(j).encode() for j in (
        dict(RELEASE, more=1), dict(RELEASE, action="other"), dict(RELEASE, action=""), dict(RELEASE, action=None),
        dict(RELEASE, block=None), dict(RELEASE, block={}), dict(RELEASE, block=""), dict(RELEASE, remove_foreign=1),
        dict(RELEASE, remove_foreign="false"), dict(RELEASE, allowed="eu-west-1"), dict(RELEASE, allowed=["eu-west-1"]),
        dict(RELEASE, block=[NAME]),                             # says release and names servers
        dict(BLOCK, block=[]),                                   # says block and names none
        dict(BLOCK, block=[NAME, 5]), dict(BLOCK, block=[[NAME]]), dict(BLOCK, block=[NAME] * 1000),
        dict(BLOCK, allowed=["mars-1"]), dict(BLOCK, allowed=["eu-west-1"] * 2), dict(BLOCK, allowed=[{}]))),
    json.dumps(RELEASE).encode()[:-1] + b', "block": []}',       # one key twice
    json.dumps(RELEASE).encode() + b" " * 65536,                 # too long
    b"\xef\xbb\xbf" + json.dumps(RELEASE).encode(), json.dumps(RELEASE).encode("utf-16"),
    json.dumps(RELEASE).encode()[:-1] + b', "\xff": 1}', b"[" * 60000],
    ids=lambda d: d[:40].decode("latin-1") + f" ({len(d)})")
def test_3_anything_but_a_complete_job_changes_nothing(data, tmp_path, hosts, result_file):
    code, res = _run(tmp_path, data, result_file)
    assert code == 1 and hosts.read_bytes() == SECTION and res["ok"] is False
    assert res["error"].startswith("Der Auftrag an das Hilfsprogramm")
    assert sorted(p.name for p in tmp_path.iterdir()) == ["fogscout-region-abcd_123", "hosts copy", "job.json"]   # no backup


def test_3_a_job_that_cannot_be_read_is_not_blamed_on_the_hosts_file(tmp_path, hosts, result_file, monkeypatch):
    """Before, "no permission to write the hosts file"."""
    import builtins
    real = builtins.open

    def denied(file, *a, **k):
        if str(file).endswith("job.json"):
            raise PermissionError(13, "denied")
        return real(file, *a, **k)
    monkeypatch.setattr(builtins, "open", denied)
    assert hostsedit.main(["hostsedit.py", str(tmp_path / "job.json"), str(result_file)]) == 1
    assert "nicht lesbar" in json.loads(result_file.read_text(encoding="utf-8"))["error"]


def test_3_what_the_program_asks_for_is_a_complete_job(tmp_path, hosts, result_file):
    code, res = _run(tmp_path, json.dumps(dict(BLOCK, block=regions.block_list(["eu-west-1"]))).encode(), result_file)
    assert res["ok"] and res["changed"] and hosts.read_bytes().count(b"0.0.0.0") > 40
    result_file.write_bytes(b"")
    code2, res = _run(tmp_path, json.dumps(RELEASE).encode(), result_file)
    assert res["ok"] and res["changed"] and hosts.read_bytes() == b"127.0.0.1 localhost\r\n" and code == code2


def test_3_the_server_tab_and_the_uninstaller_send_complete_jobs(monkeypatch):
    from fogscout import __main__ as entry
    from fogscout.app_server import ServerTab
    sent = []
    app = types.SimpleNamespace(_srv_busy=False, srv_sel={"eu-west-1"}, srv_state={"own": True}, _ask=lambda *a, **k: True,
                                srv_apply=None, srv_release=None, _srv_run=lambda job, label: sent.append(job))
    ServerTab.srv_apply(app)
    ServerTab.srv_release(app)
    monkeypatch.setattr(hostsedit, "apply_job", lambda job: sent.append(job) or {"ok": True})
    assert entry.release_regions()
    assert [j["action"] for j in sent] == ["block", "release", "release"] and all(map(hostsedit.job_ok, sent))
    assert [j["remove_foreign"] for j in sent] == [True, True, False]


# ------------------------------------------------------------------ 4, 14: the exit code says what happened
@pytest.fixture
def helper_here(tmp_path, monkeypatch):
    """run_job's elevated way with the helper in this process: no UAC, no other program."""
    temp = tmp_path / "temp"
    temp.mkdir()
    monkeypatch.setattr(regions, "IS_WIN", True)
    monkeypatch.setattr(regions, "_already_elevated", lambda: False)
    monkeypatch.setattr(regions.tempfile, "tempdir", str(temp))

    def use(run):
        monkeypatch.setattr(regions, "_run_elevated", lambda _n, job, res, *_a: (None, run(job, res)))
    use(lambda job, res: hostsedit.main(["hostsedit.py", job, res]))
    yield use
    assert list(temp.iterdir()) == []                            # whatever happened: nothing stays behind


def test_4_changed_and_unchanged_come_back_when_the_result_file_does_not(hosts, helper_here, monkeypatch):
    """A temporary folder the helper refuses (finding 14: a network drive) costs the words, never the truth."""
    def refused(_path):
        raise PermissionError(13, "not a local drive")
    monkeypatch.setattr(hostsedit, "_open_result", refused)
    assert regions.run_job(dict(RELEASE)) == {"ok": True, "changed": True}
    assert regions.run_job(dict(RELEASE)) == {"ok": True, "changed": False}
    res = regions.run_job(dict(RELEASE, block=["evil.example"], action="block"))
    assert res["ok"] is False and "kein Ergebnis" in res["error"]


@pytest.mark.parametrize("changed", [True, False])
def test_4_the_words_of_the_result_file_come_with_a_success(changed, hosts, helper_here):
    if not changed:
        hosts.write_bytes(b"127.0.0.1 localhost\r\n")
    res = regions.run_job(dict(RELEASE))
    assert res["ok"] and res["changed"] is changed and bool(res["backup"]) is changed


@pytest.mark.parametrize("answer", [b"", b"{", b"[]", b"[" * 60000, b'{"ok": true, "changed": true}', b'{"ok": "no", "error": 5}',
                                    b"\xff"])
@pytest.mark.parametrize("code", [0, 1, 2, 5, 0xC0000005, None])
def test_4_no_success_without_the_exit_code_of_one(answer, code, helper_here):
    """0 is what a process ends with that is not our helper."""
    def run(_job, res):
        pathlib.Path(res).write_bytes(answer)
        return code
    helper_here(run)
    res = regions.run_job(dict(RELEASE))
    assert res["ok"] is False and res["error"] and not res.get("changed")


def test_4_a_result_file_that_contradicts_the_exit_code_is_not_believed():
    lie = {"ok": True, "changed": True, "backup": "x", "cancelled": True}
    assert regions.outcome(hostsedit.EXIT_SAME, lie) == {"ok": True, "changed": False}
    assert regions.outcome(hostsedit.EXIT_CHANGED, {"ok": False, "error": "no"}) == {"ok": True, "changed": True}
    assert regions.outcome(hostsedit.EXIT_FAILED, dict(lie, ok=False, error="why")) == {"ok": False, "error": "why"}
    assert len({0, hostsedit.EXIT_FAILED, hostsedit.EXIT_USAGE, hostsedit.EXIT_CHANGED, hostsedit.EXIT_SAME}) == 5


# ------------------------------------------------------------------ 5: only its own files are taken away again
@pytest.mark.parametrize("there", ["job.json", "result.json"])
def test_5_a_file_run_job_did_not_make_stays(there, tmp_path, monkeypatch):
    work = tmp_path / "fogscout-region-abcd_123"
    work.mkdir()
    (work / there).write_bytes(b"somebody's")
    monkeypatch.setattr(regions, "_already_elevated", lambda: False)
    monkeypatch.setattr(regions.tempfile, "mkdtemp", lambda **k: str(work))
    monkeypatch.setattr(regions, "_run_elevated", lambda *a: pytest.fail("started"))
    with pytest.raises(FileExistsError):
        regions.run_job(dict(RELEASE))
    assert [p.name for p in work.iterdir()] == [there] and (work / there).read_bytes() == b"somebody's"


# ------------------------------------------------------------------ 7: the helper as a program never gets to the hosts file
def _guarded(*args):
    return subprocess.run([sys.executable, "-I", "-S", str(GUARDED), *map(str, args)], capture_output=True, timeout=60)


@pytest.mark.parametrize("way", ["path", "dir", "open"])
def test_7_the_guard_ends_the_process_before_the_hosts_file(way):
    import hostsedit_guarded
    r = _guarded("--reach", way)
    assert r.returncode == hostsedit_guarded.GUARD and not r.stderr


def test_7_no_test_starts_the_helper_without_the_guard():
    """Every function of the tests that has to do with the helper's command and starts a program names the guard."""
    starts = []
    for f in sorted(pathlib.Path(__file__).parent.glob("*.py")):
        src = f.read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(src)) if "subprocess." in src else ():
            text = ast.get_source_segment(src, node) if isinstance(node, ast.FunctionDef) else ""
            if ("hostsedit.py" in text or "helper_command" in text or "GUARDED" in text) and "subprocess." in text:
                starts.append((f.name, node.name, "GUARDED" in text))
    assert len(starts) >= 3 and all(guarded for _f, name, guarded in starts), starts


# ------------------------------------------------------------------ 11: the way of the other systems
@pytest.mark.parametrize("failing", ["fstat", "lstat", "realpath"])
def test_11_a_check_that_fails_leaves_no_file_open(failing, result_file, monkeypatch):
    monkeypatch.setattr(hostsedit, "sys", types.SimpleNamespace(platform="linux"))
    fds, real_open = [], os.open

    def note(*a, **k):
        fds.append(real_open(*a, **k))
        return fds[-1]

    def fail(*_a, **_k):
        raise OSError(5, "no answer")
    with monkeypatch.context() as m:
        m.setattr(os, "open", note)
        m.setattr(os.path if failing == "realpath" else os, failing, fail)
        with pytest.raises(OSError, match="no answer"):
            hostsedit._open_result(str(result_file))
    assert len(fds) == 1
    with pytest.raises(OSError):                                 # closed
        os.fstat(fds[0])
