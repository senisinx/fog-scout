"""1.31 (.exe, stage 3): the packaged program (PyInstaller, ``sys.frozen``) is its own elevated helper, restarts its
own .exe, sets up no start.bat tasks and runs a self-check; the build is pinned and checked in CI."""
import json
import os
import re
import sys

import pytest

from fogscout import __main__ as entry
from fogscout import autostart, regions, restart, selftest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = r"C:\Program Files\Fog Scout\FogScout.exe"


@pytest.fixture
def packaged(monkeypatch):
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", EXE)


def test_from_start_bat_the_helpers_stay_isolated_scripts():
    exe, params = regions.helper_command("hostsedit", [r"C:\T\job.json", r"C:\T\res.json"])
    assert exe == regions._python_exe()
    script = os.path.join(ROOT, "fogscout", "hostsedit.py")
    assert params == f'-I -S "{script}" "C:\\T\\job.json" "C:\\T\\res.json"'
    assert os.path.isfile(script)


def test_the_packaged_program_is_its_own_helper(packaged):
    assert regions.helper_command("hostsedit", ["a b.json", "c.json"]) == (EXE, '--helper hostsedit "a b.json" "c.json"')
    assert regions.helper_command("hostsedit", ["j", "r"]) == (EXE, '--helper hostsedit "j" "r"')
    with pytest.raises(ValueError):
        regions.helper_command("cmd", ["x"])                 # only the helper, never anything else


def test_the_helper_entry_runs_only_the_helper(monkeypatch):
    assert entry.HELPER_MODULES == regions.HELPERS
    assert entry.run_helper([]) == 2 and entry.run_helper(["update"]) == 2 and entry.run_helper(["../x"]) == 2
    assert entry.run_helper(["hostsedit"]) == 2                # wrong argument count: usage, nothing written
    assert entry.run_helper(["netwatch", "a", "b"]) == 2       # 1.57.196: gone with "Verbunden mit"
    monkeypatch.setattr(sys, "argv", ["FogScout.exe", "--helper", "hostsedit"])
    with pytest.raises(SystemExit) as stop:                    # before argparse, the mutex, the log and the window
        entry.main()
    assert stop.value.code == 2


def test_the_helper_entry_writes_the_hosts_file_like_the_script(tmp_path, monkeypatch):
    if sys.platform == "win32":
        pytest.skip("tests never touch the real hosts file (hosts_path ignores the test variable on Windows)")
    from fogscout import hostsedit
    hosts = tmp_path / "hosts"
    hosts.write_text("127.0.0.1 localhost\n", encoding="latin-1")
    monkeypatch.setenv("DBDMS_HOSTS_FILE", str(hosts))
    monkeypatch.setattr(hostsedit, "flush_dns", lambda: False)
    name = hostsedit.MANAGED[0]
    work = tmp_path / (hostsedit.WORK_PREFIX + "abcd_123")      # FSC-0003: the helper writes nowhere else
    work.mkdir()
    job, res = work / hostsedit.JOB_NAME, work / hostsedit.RESULT_NAME
    job.write_text(json.dumps({"action": "block", "block": [name], "allowed": [], "remove_foreign": True}), encoding="utf-8")
    res.write_text("", encoding="utf-8")       # made by the normal program first (regions.run_job); 1.33.5: the
    #                                            elevated helper only writes a plain file that is already there
    assert entry.run_helper(["hostsedit", str(job), str(res)]) == hostsedit.EXIT_CHANGED
    assert json.loads(res.read_text(encoding="utf-8"))["ok"]
    text = hosts.read_text(encoding="latin-1")
    assert hostsedit.BEGIN in text and name in text and "localhost" in text


def test_the_packaged_program_restarts_its_own_exe_without_an_update(packaged):
    assert restart.helper_args() == [EXE, "--restart", "--no-update"]
    assert restart.helper_args(update=True) == [EXE, "--restart", "--no-update"]   # no start.bat to install one
    started = []
    os.environ["DBDMS_FORCE_UPDATE"] = "1"
    try:
        assert restart.wait_and_start(r"C:\Program Files\Fog Scout", running=lambda: False,
                                      run=lambda cmd, env: started.append((cmd, env)))
    finally:
        os.environ.pop("DBDMS_FORCE_UPDATE", None)
    (cmd, env), = started
    assert cmd == [EXE] and "DBDMS_FORCE_UPDATE" not in env
    assert restart.process_name() == "FogScout.exe"


def test_from_start_bat_the_restart_is_unchanged():
    assert restart.helper_args("pythonw.exe", frozen=False) == ["pythonw.exe", "-m", "fogscout", "--restart"]
    started = []
    assert restart.wait_and_start(ROOT, running=lambda: False, run=lambda cmd, env: started.append(cmd), frozen=False)
    assert started == [restart.start_command()]
    assert restart.process_name() == "pythonw.exe"


def test_the_taskbar_button_of_the_packaged_program_starts_the_exe(packaged, monkeypatch):
    # 1.57.71: "installed" was read from the real disk – on a PC with Fog Scout installed at EXE's folder the test saw
    # unins000.exe and failed; both cases are set here
    from fogscout import paths
    monkeypatch.setattr(paths, "installed", lambda: False)
    assert autostart.relaunch_command() == f'"{EXE}"'
    monkeypatch.setattr(paths, "installed", lambda: True)
    assert autostart.relaunch_command() == f'"{EXE}"'      # 1.57.196: installed as well – no task, no rights


def test_the_packaged_program_renews_its_own_tasks_and_checks_releases_not_git(packaged, monkeypatch):
    """1.32: the installed .exe renews its tasks like start.bat did (they start the .exe – autostart.app_root); git
    fetch needs a checkout – updates come with stage 5."""
    from fogscout import app_settings
    calls, events = [], []
    monkeypatch.setattr(app_settings.autostart, "ensure", lambda root, *a: calls.append(("ensure", root)))
    monkeypatch.setattr(app_settings.autostart, "ensure_autostart", lambda *a, **k: calls.append("auto"))
    monkeypatch.setattr(app_settings.autostart, "autostart_on", lambda: True)
    monkeypatch.setattr(app_settings, "installed", lambda: True)
    monkeypatch.delenv("DBDMS_DATA_DIR", raising=False)
    monkeypatch.setattr(app_settings, "is_admin", lambda: False)          # 1.57.196: a normal start does it
    monkeypatch.setattr(app_settings, "IS_WIN", True)

    class Var:
        v = ""

        def set(self, v):
            self.v = v

    class Fake(app_settings.SettingsTab):
        def __init__(self):
            self.settings = {"autostart": True}
            self.simulate = None
            self.root_dir = ROOT
            self.events = type("Q", (), {"put": staticmethod(events.append)})()
            self.upd_status = Var()
            self.upd_btn = type("B", (), {"state": staticmethod(lambda s: calls.append(("btn", tuple(s))))})()
            self.upd_apply_btn = type("B", (), {"pack_forget": staticmethod(lambda: None)})()

    fake = Fake()
    fake._setup_then_read_autostart()
    assert ("ensure", ROOT) in calls and "auto" in calls
    (kind, exists, can_change, info), = events
    assert kind == "autostart" and exists is True and can_change is True
    calls.clear()                                                   # 1.33: the release check (no git) in a thread
    from fogscout import relupdate
    monkeypatch.setattr(relupdate, "check", lambda root: calls.append(("release", root)) or
                        ("current", "aktuell", False, None))
    monkeypatch.setattr(app_settings.threading, "Thread", lambda target, **k: type("T", (), {"start": staticmethod(target)})())
    fake.check_update()
    assert ("release", ROOT) in calls and events[-1] == ("upd_check", "current", "aktuell", False, None, False)


def test_the_self_check_passes_from_the_source_checkout(tmp_path):
    out = tmp_path / "selftest.json"
    assert selftest.main(ROOT, str(out)) == 0, out.read_text(encoding="utf-8")
    res = json.loads(out.read_text(encoding="utf-8"))
    assert res["ok"] and not res["failed"] and res["frozen"] is False
    assert any(p.startswith("Module: ") for p in res["passed"])


def test_the_self_check_names_what_is_missing(tmp_path):
    res = selftest.run(str(tmp_path))                          # an empty folder: no maps, models, fonts …
    assert not res["ok"]
    assert any(f.startswith("Dateien: ") and "maps.json" in f for f in res["failed"])
    assert any(f.startswith("OCR: ") for f in res["failed"])


def _spec():
    with open(os.path.join(ROOT, "installer", "fogscout.spec"), encoding="utf-8") as fh:
        return fh.read()


def test_the_build_carries_every_file_the_self_check_needs():
    spec = _spec()
    tops = {f.split("/")[0] for f in selftest.FILES}
    for top in tops - {"fogscout"}:
        assert f'"{top}"' in spec, top
    assert '"fonts"' in spec and '"matchexport.user.js"' in spec and '"maps"' in spec
    assert 'collect_data_files("imageio_ffmpeg", subdir="binaries")' in spec
    assert "console=False" in spec and "uac_admin=False" in spec and "upx=False" in spec
    assert re.search(r'name="FogScout"', spec)


def test_the_exe_is_built_and_checked_in_ci():
    with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as fh:
        wf = fh.read()
    assert "runs-on: windows-latest" in wf and "permissions:\n  contents: read" in wf
    assert "-r requirements-build.txt" in wf and "--no-deps -r requirements-extra.txt" in wf
    assert "--only-binary=:all:" in wf
    assert "installer/fogscout.spec" in wf and "--selftest" in wf and '"--helper", "hostsedit"' in wf
    assert "retention-days: 14" in wf
    build_job = wf[wf.index("\n  exe:"):wf.index("\n  release:")]
    assert "contents: write" not in build_job and "gh release" not in build_job   # the build itself publishes nothing


def test_the_bundle_leaves_out_only_what_is_never_used():
    """1.35.1: the spec drops Qt's software OpenGL, Qt's translations and OpenCV's video plugin (~65 MB unpacked) –
    valid only while the program uses none of them. Using one of these means taking it out of UNUSED again."""
    spec = _spec()
    for name in ("opengl32sw.dll", "/translations/", "opencv_videoio_ffmpeg"):
        assert f'"{name}"' in spec, name
    # 1.57.109: Qt Multimedia's FFmpeg backend and its libraries – the player uses Media Foundation (qt_media)
    for name in ("ffmpegmediaplugin", "/avcodec-", "/avformat-", "/avutil-", "/swresample-", "/swscale-"):
        assert f'"{name}"' in spec, name
    assert "a.binaries = [e for e in a.binaries if used(e)]" in spec and "a.datas = [e for e in a.datas if used(e)]" in spec
    needs = re.compile(r"QTranslator|QOpenGL|QtOpenGL|QtQuick|QQuick|QtQml|VideoCapture|VideoWriter")
    pkg = os.path.join(ROOT, "fogscout")
    for name in sorted(os.listdir(pkg)):
        if name.endswith(".py"):
            with open(os.path.join(pkg, name), encoding="utf-8") as fh:
                hit = needs.search(fh.read())
            assert hit is None, f"{name} uses {hit.group(0)} – the spec leaves it out of the .exe"


def test_the_running_program_checks_its_installation_in_a_child_process(tmp_path):
    """1.38.33 (project review F10): "Installation prüfen" runs the self-check as its own process – the .exe itself
    or this Python with -E – and reads its result file; a missing, broken or hung child is a failed result."""
    import json
    import subprocess
    from fogscout import selftest
    out = str(tmp_path / "selftest.json")
    assert selftest.child_args(out, frozen=True, python="C:/FS/FogScout.exe") == ["C:/FS/FogScout.exe", "--selftest", out]
    assert selftest.child_args(out, frozen=False, python="py") == ["py", "-E", "-m", "fogscout", "--selftest", out]
    seen = {}

    def ok(args, **kw):
        seen.update(args=args, cwd=kw["cwd"], timeout=kw["timeout"])
        with open(args[-1], "w", encoding="utf-8") as fh:
            json.dump({"ok": True, "passed": ["Dateien", "OCR: 4 ms"], "failed": []}, fh)
    assert selftest.run_child("/root", out, run=ok)["passed"] == ["Dateien", "OCR: 4 ms"]
    assert seen["cwd"] == "/root" and seen["args"][-1] == out and seen["timeout"] == selftest.CHILD_TIMEOUT_S
    assert selftest.run_child("/root", out, run=lambda args, **kw: None)["failed"][0].startswith("Selbsttest: kein")

    def hang(args, **kw):
        raise subprocess.TimeoutExpired(args, kw["timeout"])
    assert "abgebrochen" in selftest.run_child("/root", out, timeout=3, run=hang)["failed"][0]


def test_the_self_check_really_runs_as_a_child_from_the_source_tree(tmp_path):
    """The real command, from the source checkout: the child writes a result with every check named."""
    import os
    import sys
    from fogscout import selftest
    pytest.importorskip("onnxruntime")
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = str(tmp_path / "r.json")
    res = selftest.run_child(root, out, timeout=300, run=lambda args, **kw: __import__("subprocess").run(
        [sys.executable] + args[1:], env=dict(os.environ, QT_QPA_PLATFORM="offscreen"), **kw))
    names = [p.split(":", 1)[0] for p in res["passed"]] + [f.split(":", 1)[0] for f in res["failed"]]
    assert {"Dateien", "Kartenbilder", "Module", "OCR", "Qt"} <= set(names), res


def test_the_self_check_never_writes_through_a_link_in_the_data_folder(tmp_path, dir_link, file_link):
    """V-002 (code review): the elevated program's check wrote its result with open() – a link planted at
    cache/selftest.json pointed the write at any file; a cache folder swapped for a link is not used at all."""
    import json as _json
    from fogscout import selftest
    victim = tmp_path / "victim.txt"
    victim.write_text("keep me")
    cache = tmp_path / "data" / "cache"
    cache.mkdir(parents=True)
    out = cache / "selftest.json"
    file_link(victim, out)                                    # where the system allows a file link (else: plain)

    def child(args, **kw):
        from fogscout import fsops
        fsops.write_atomic(args[-1], _json.dumps({"ok": True, "passed": ["Dateien"], "failed": []}).encode())
    res = selftest.run_child(str(tmp_path), str(out), run=child)
    assert res["passed"] == ["Dateien"] and victim.read_text() == "keep me" and not os.path.islink(out)
    linked = tmp_path / "data2"
    linked.mkdir()
    (tmp_path / "elsewhere").mkdir()
    dir_link(tmp_path / "elsewhere", linked / "cache")         # a junction on Windows
    res = selftest.run_child(str(tmp_path), str(linked / "cache" / "selftest.json"), run=child)
    assert res["ok"] is False and "Link" in res["failed"][0]
