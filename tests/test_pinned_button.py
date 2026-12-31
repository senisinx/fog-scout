"""A taskbar button pinned before 1.57.191 runs the task "Fog Scout", which is gone – it is pointed at the program.
Only in folders of the test: the real taskbar is never read or changed."""
import os
import sys

import pytest

from fogscout import app_settings, appid, paths
from fogscout import autostart as au

windows = pytest.mark.skipif(sys.platform != "win32", reason="Windows shortcuts")
RUN = '/run /tn "%s"'
SCH = r"C:\Windows\System32\schtasks.exe"


@pytest.fixture
def pins(tmp_path, monkeypatch):
    """(folder, make, read): shortcuts in a folder of the test; ``there`` = the tasks that exist."""
    folder, there = tmp_path / "Task Bär & Co", set()
    folder.mkdir()
    monkeypatch.setattr(au, "account", lambda: "Jörg")
    monkeypatch.setattr(au, "task_exists", lambda name: name in there)
    monkeypatch.setattr(au.icon_mod, "ensure_ico", lambda root: "")
    monkeypatch.setattr(paths, "known_folder", lambda name: pytest.fail("the real folder"))
    q = au._q

    def make(name, target, args):
        ok, out = au.powershell(f"$s = (New-Object -ComObject WScript.Shell).CreateShortcut({q(str(folder / name))})\n"
                                f"$s.TargetPath = {q(target)}\n$s.Arguments = {q(args)}\n$s.WindowStyle = 7\n$s.Save()", timeout=180)       # prepares the test; a runner took over 60 s once
        assert ok, out
        return folder / name

    def read(link):
        ok, out = au.powershell(f"$s = (New-Object -ComObject WScript.Shell).CreateShortcut({q(str(link))})\n"
                                "$s.TargetPath; $s.Arguments; $s.WorkingDirectory; $s.WindowStyle")
        assert ok, out
        return (out.splitlines() + [""] * 4)[:4]
    return folder, make, read, there


@windows
def test_a_button_whose_task_is_gone_starts_the_program_and_no_other_is_touched(pins, tmp_path):
    folder, make, read, there = pins
    there.add("Fog Scout - Jörg")
    dead = [make("Fog Scout.lnk", SCH, RUN % "Fog Scout"), make("Fog Scout (2).lnk", SCH, RUN % "DbD Map Scout")]
    others = [make("a.lnk", SCH, RUN % "Fog Scout - Jörg"),                      # its task is there
              make("b.lnk", SCH, RUN % "Fog Scout - Anna"),                      # another account's
              make("c.lnk", SCH, RUN % "Fog Scout Backup"), make("d.lnk", SCH, RUN % "Fog Scout" + " /i"),
              make("e.lnk", r"C:\Windows\System32\cmd.exe", RUN % "Fog Scout"),
              make("f.lnk", r"C:\Windows\System32\notepad.exe", "")]
    (folder / "g.lnk").write_bytes((RUN % "Fog Scout").encode("utf-16-le"))      # no shortcut at all
    (folder / "h.txt").write_bytes(dead[0].read_bytes())
    before = {p: p.read_bytes() for p in folder.iterdir() if p not in dead}
    root = tmp_path / "fog-scout"
    root.mkdir()
    assert sorted(au.repair_pins(str(root), str(folder))) == sorted(map(str, dead))
    for link in dead:
        target, args, where, style = read(link)
        assert target.lower().endswith(r"\cmd.exe") and args == au.bat_args() and where == str(root) and style == "7"
        assert appid.link_app_id(str(link)) == appid.APP_ID
    assert {p: p.read_bytes() for p in folder.iterdir() if p not in dead} == before and len(others) == 6
    assert au.repair_pins(str(root), str(folder)) == []                          # once is enough


@windows
def test_the_installed_program_is_started_directly(pins, tmp_path, monkeypatch):
    folder, make, read, _there = pins
    exe = tmp_path / "Fog Scout" / "FogScout.exe"
    exe.parent.mkdir()
    exe.write_bytes(b"")
    monkeypatch.setattr(au, "frozen_exe", lambda: str(exe))
    link = make("Fog Scout.lnk", SCH, RUN % "Fog Scout - Jörg")                  # its own task, removed by somebody
    assert au.repair_pins(str(exe.parent / "_internal"), str(folder)) == [str(link)]
    assert read(link) == [str(exe), "", str(exe.parent), "1"]


@windows
def test_windows_is_asked_nothing_when_no_button_runs_a_task_of_ours(pins, monkeypatch):
    folder, make, _read, _there = pins
    make("a.lnk", r"C:\Windows\System32\notepad.exe", "")
    monkeypatch.setattr(au, "powershell", lambda *a: pytest.fail("PowerShell"))
    monkeypatch.setattr(au, "task_exists", lambda name: pytest.fail("schtasks"))
    assert au.repair_pins(str(folder), str(folder)) == [] == au.repair_pins(str(folder), str(folder / "gone"))


@windows
def test_a_button_that_cannot_be_written_stays_as_it_is(pins, tmp_path):
    folder, make, _read, _there = pins
    link, other = make("a.lnk", SCH, RUN % "Fog Scout"), make("b.lnk", SCH, RUN % "Fog Scout")
    was = link.read_bytes()
    os.chmod(link, 0o444)
    try:
        assert au.repair_pins(str(tmp_path), str(folder)) == [str(other)] and link.read_bytes() == was
    finally:
        os.chmod(link, 0o666)


def test_the_folder_is_the_one_windows_names(tmp_path, monkeypatch):
    monkeypatch.setattr(au, "IS_WIN", True)
    seen = []
    monkeypatch.setattr(paths, "known_folder", lambda name: seen.append(name) or "")
    assert au.repair_pins(str(tmp_path)) == [] and seen == ["UserPinned"]


@pytest.mark.parametrize("own_folder", [False, True])
def test_every_start_looks_after_the_setup_and_never_with_a_data_folder_of_its_own(monkeypatch, own_folder):
    calls = []
    for name in ("ensure", "repair_pins", "ensure_autostart"):
        monkeypatch.setattr(au, name, lambda *a, _n=name, **k: calls.append(_n))
    monkeypatch.setattr(app_settings, "IS_WIN", True)
    monkeypatch.setattr(app_settings, "is_admin", lambda: False)
    monkeypatch.delenv("DBDMS_DATA_DIR", raising=False)
    if own_folder:
        monkeypatch.setenv("DBDMS_DATA_DIR", "x")

    class Fake:
        simulate, root_dir, settings = False, "root", {}
        _read_autostart = staticmethod(lambda: calls.append("read"))
    app_settings.SettingsTab._setup_then_read_autostart(Fake())
    assert calls == (["read"] if own_folder else ["ensure", "repair_pins", "ensure_autostart", "read"])


def test_settings_that_cannot_be_read_switch_no_start_with_windows_on(monkeypatch):
    """Locked at the start they are the defaults: "autostart" is on there, whatever the user chose."""
    calls = []
    for name in ("ensure", "repair_pins", "ensure_autostart"):
        monkeypatch.setattr(au, name, lambda *a, _n=name, **k: calls.append(_n))
    monkeypatch.setattr(app_settings, "IS_WIN", True)
    monkeypatch.setattr(app_settings, "is_admin", lambda: False)
    monkeypatch.delenv("DBDMS_DATA_DIR", raising=False)

    class Locked(dict):
        locked = True

    class Fake(app_settings.SettingsTab):
        simulate, root_dir, settings = False, "root", Locked(autostart=True)

        def __init__(self):
            pass

        def _read_autostart(self):
            calls.append("read")
    Fake()._setup_then_read_autostart()
    assert calls == ["read"]


@pytest.mark.parametrize("locked", [False, True])
def test_no_look_for_a_release_while_the_settings_cannot_be_read(tmp_path, monkeypatch, locked):
    later = []
    monkeypatch.setattr(app_settings, "frozen", lambda: True)
    monkeypatch.setattr(paths, "app_update_dir", lambda: "")

    class Stored(dict):
        pass
    Stored.locked = locked

    class Fake(app_settings.SettingsTab):
        data_dir, _upd_look, settings = str(tmp_path), None, Stored(auto_update=True)
        root = type("R", (), {"after": staticmethod(lambda ms, fn: later.append(ms))})

        def __init__(self):
            pass
    Fake()._release_check_at_start()
    assert later == ([] if locked else [Fake.RELEASE_CHECK_DELAY_MS])
