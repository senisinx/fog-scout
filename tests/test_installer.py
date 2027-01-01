"""1.32 (.exe, stage 4): the installer – tasks and shortcuts that start the .exe, --install-tasks/--remove-tasks, the
one-time takeover of a start.bat installation (copy only) and the Inno Setup script."""
import os
import re
import sys

import pytest

from fogscout import __main__ as entry
from fogscout import autostart, paths, takeover

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def installed_exe(tmp_path, monkeypatch):
    app = tmp_path / "Fog Scout & Co"
    app.mkdir()
    exe = app / "FogScout.exe"
    exe.write_bytes(b"MZ")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(exe))
    return app, exe


def _checkout(folder, settings='{"ui_language": "en"}'):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "start.bat").write_text("@echo off\n", encoding="utf-8")
    (folder / "fogscout").mkdir(exist_ok=True)
    (folder / "settings.json").write_text(settings, encoding="utf-8")
    return folder


# ------------------------------------------------------------------ tasks and shortcuts start the .exe

def test_the_tasks_of_the_installed_program_start_the_exe_directly(installed_exe):
    app, exe = installed_exe
    assert autostart.frozen_exe() == str(exe) and autostart.app_root(ROOT) == str(app)
    task = autostart.task_script(str(app), autostart.TASK, str(exe))
    assert "-Execute " + autostart._q(str(exe)) in task and "-Argument" not in task
    assert "cmd.exe" not in task and "start.bat" not in task and "-RunLevel Limited" in task
    assert "-WorkingDirectory " + autostart._q(str(app)) in task        # "&" in the folder: only a literal
    link = autostart.shortcut_script("", str(exe), "Startup", str(exe), tray=True)
    assert f"$s.TargetPath = {autostart._q(str(exe))}" in link and "$s.Arguments = '--tray'" in link
    assert f"$s.WorkingDirectory = {autostart._q(str(app))}" in link and "$s.WindowStyle = 1" in link


def test_install_points_tasks_and_shortcuts_at_the_exe(installed_exe, monkeypatch):
    app, exe = installed_exe
    scripts = []
    monkeypatch.setattr(autostart, "powershell", lambda s, timeout=60.0: scripts.append(s) or (True, "x.lnk"))
    monkeypatch.setattr(autostart, "set_link_app_id", lambda path: None)
    monkeypatch.setattr(autostart.icon_mod, "ensure_ico", lambda root: pytest.fail("no icon file in Program Files"))
    ok, _msg = autostart.install(os.path.join(str(app), "_internal"), admin=True)
    assert ok
    task = next(s for s in scripts if "Register-ScheduledTask" in s)
    assert autostart._q(str(exe)) in task and autostart._q(str(app)) in task
    links = [s for s in scripts if "CreateShortcut" in s]
    assert len(links) == 2 and all(f"$s.IconLocation = {autostart._q(str(exe) + ',0')}" in s for s in links)
    assert all(f"$s.TargetPath = {autostart._q(str(exe))}" in s and "schtasks" not in s for s in links)


def test_uninstall_removes_the_tasks_and_every_shortcut():
    script = autostart.uninstall_script()
    assert script.count("Unregister-ScheduledTask") == 1 and "Get-ScheduledTask -TaskPath '\\'" in script
    # 1.57.191: the program is gone for every account – each account's pair and the shared one of before
    pattern = re.search(r"-match '([^']+)'", script).group(1)
    for name in (autostart.TASK, autostart.TASK_AUTO, autostart.task_name(), autostart.task_name(auto=True),
                 autostart.task_name(user="Admin"), autostart.task_name(auto=True, user="Admin")):
        assert re.match(pattern, name), name
    for other in ("Fog Scouting", "My Fog Scout", "Fog Scout (Autostart)x", "Fog Scout -"):
        assert not re.match(pattern, other), other
    assert "'Desktop'" in script and "'Programs'" in script and "'Startup'" in script and autostart._q(autostart.LINK_NAME) in script
    assert "Remove-Item" in script and "FogScout" not in script.replace("Fog Scout", "")    # no data folder


def test_installed_means_the_installer_left_its_uninstaller(installed_exe):
    app, exe = installed_exe
    assert not paths.installed()
    (app / "unins000.exe").write_bytes(b"MZ")
    assert paths.installed()
    assert autostart.relaunch_command() == f'"{exe}"'


def test_install_tasks_notes_the_start_bat_folder_and_keeps_autostart_off(tmp_path, monkeypatch):
    old = _checkout(tmp_path / "old")
    data = tmp_path / "data"
    data.mkdir()
    (data / "settings.json").write_text('{"autostart": false}', encoding="utf-8")
    monkeypatch.setattr(entry, "_data", lambda: str(data))
    monkeypatch.setattr(takeover, "task_folder", lambda name: str(old) if name == autostart.TASK else None)
    calls = []
    monkeypatch.setattr(autostart, "install", lambda root, admin=False: calls.append("install") or (True, ""))
    monkeypatch.setattr(autostart, "set_autostart", lambda root, on: calls.append(("auto", on)) or (True, ""))
    assert entry.install_tasks() == 0
    assert calls == ["install"]                                    # switched off before: stays off
    assert (data / takeover.SOURCE_FILE).read_text(encoding="utf-8") == str(old)
    (data / "settings.json").unlink()
    calls.clear()
    assert entry.install_tasks() == 0 and calls == ["install", ("auto", True)]     # a first install: on
    monkeypatch.setattr(autostart, "install", lambda root, admin=False: (False, "no"))
    assert entry.install_tasks() == 1


def test_the_installer_entries_run_before_anything_else(monkeypatch):
    seen = []
    monkeypatch.setattr(entry, "install_tasks", lambda: seen.append("install") or 0)
    monkeypatch.setattr(entry, "remove_tasks", lambda: seen.append("remove") or 1)
    for arg, code in (("--install-tasks", 0), ("--remove-tasks", 1)):
        monkeypatch.setattr(sys, "argv", ["FogScout.exe", arg])
        with pytest.raises(SystemExit) as stop:
            entry.main()
        assert stop.value.code == code
    assert seen == ["install", "remove"]


# ------------------------------------------------------------------ takeover of a start.bat installation

def test_the_task_folder_survives_any_path():
    script = takeover.task_folder_script("Fog Scout")
    assert "Get-ScheduledTask -TaskName 'Fog Scout'" in script and "ToBase64String" in script
    import base64
    path = "C:\\Spiele & Tools\\O'Brien – Fog Scout"
    out = base64.b64encode(path.encode("utf-8")).decode()
    assert takeover.task_folder("Fog Scout", run=lambda s: (True, out + "\r\n")) == path
    assert takeover.task_folder("Fog Scout", run=lambda s: (True, "")) is None
    assert takeover.task_folder("Fog Scout", run=lambda s: (False, "boom")) is None
    assert takeover.task_folder("Fog Scout", run=lambda s: (True, "%%%")) is None


def test_only_a_real_start_bat_installation_is_offered_once(tmp_path):
    data = tmp_path / "data"
    assert not takeover.record(str(data), str(tmp_path / "nothing"))
    half = tmp_path / "half"
    half.mkdir()
    (half / "start.bat").write_text("", encoding="utf-8")
    assert not takeover.record(str(data), str(half))                     # no settings: nothing to take over
    old = _checkout(tmp_path / "old")
    assert takeover.record(str(data), str(old))
    assert takeover.pending(str(data)) == str(old)
    takeover.finish(str(data))
    assert takeover.pending(str(data)) is None and not (data / takeover.SOURCE_FILE).exists()
    assert not takeover.record(str(data), str(old))                       # asked once: never again


def test_no_offer_when_the_exe_already_has_settings(tmp_path):
    data = tmp_path / "data"
    old = _checkout(tmp_path / "old")
    takeover.record(str(data), str(old))
    (data / "settings.json").write_text("{}", encoding="utf-8")
    assert takeover.pending(str(data)) is None


def test_the_takeover_copies_and_never_changes_the_original(tmp_path):
    old = _checkout(tmp_path / "old")
    (old / "rounds.jsonl").write_text('{"map": "a"}\n', encoding="utf-8")
    (old / "official.jsonl").write_text("{}\n", encoding="utf-8")
    (old / "backup").mkdir()
    (old / "backup" / "rounds-2026-11-01.jsonl").write_text("x", encoding="utf-8")
    (old / "user_maps" / "Realm").mkdir(parents=True)
    (old / "user_maps" / "Realm" / "Own.webp").write_bytes(b"RIFF")
    for skip in ("fogscout.log", "diagnose.txt"):
        (old / skip).write_text("no", encoding="utf-8")
    (old / "cache").mkdir()
    (old / "cache" / "big.webp").write_bytes(b"x")
    before = {p: p.read_bytes() for p in old.rglob("*") if p.is_file()}
    data = tmp_path / "data"
    data.mkdir()
    (data / "rounds.jsonl").write_text("mine\n", encoding="utf-8")           # never overwritten
    done = takeover.copy(str(old), str(data))
    assert done == ["official.jsonl", "backup/", "user_maps/", "settings.json"]      # settings last (H-1)
    assert (data / "rounds.jsonl").read_text(encoding="utf-8") == "mine\n"
    assert (data / "user_maps" / "Realm" / "Own.webp").read_bytes() == b"RIFF"
    assert not (data / "cache").exists() and not (data / "fogscout.log").exists()
    assert {p: p.read_bytes() for p in old.rglob("*") if p.is_file()} == before


def test_the_takeover_follows_no_link_and_stops_at_its_bounds(tmp_path, monkeypatch):
    """1.38.57 (security review): links (junctions on Windows) are never followed – the copy runs with the installer's
    rights – and the folders are copied only up to MAX_FILES / MAX_BYTES."""
    old = _checkout(tmp_path / "old")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "secret.txt").write_text("s", encoding="utf-8")
    (old / "user_maps").mkdir()
    for i in range(4):
        (old / "user_maps" / f"m{i}.webp").write_bytes(b"RIFF")
    try:
        os.symlink(outside, old / "user_maps" / "linked", target_is_directory=True)
        os.symlink(outside, old / "backup", target_is_directory=True)
        os.symlink(outside / "secret.txt", old / "user_maps" / "file.webp")
    except (OSError, NotImplementedError):
        pytest.skip("no symlinks")
    monkeypatch.setattr(takeover, "MAX_FILES", 2)
    data = tmp_path / "data"
    done = takeover.copy(str(old), str(data))
    assert done == ["user_maps/", "settings.json"]
    copied = sorted(p.name for p in (data / "user_maps").iterdir())
    assert len(copied) == 2 and all(n.startswith("m") for n in copied)
    assert not (data / "backup").exists() and not list(data.rglob("secret.txt"))
    assert takeover._linked(str(old / "backup")) and not takeover._linked(str(old / "user_maps"))


def test_the_takeover_writes_through_no_link_in_the_data_folder(tmp_path, dir_link):
    """1.57.190 (review ELEVATED-1, reproduced): backup/ in the data folder swapped for a junction got the copies."""
    old = _checkout(tmp_path / "old")
    (old / "backup").mkdir()
    (old / "backup" / "x.txt").write_text("x", encoding="utf-8")
    data, outside = tmp_path / "data", tmp_path / "outside"
    data.mkdir()
    outside.mkdir()
    dir_link(outside, data / "backup")
    with pytest.raises(OSError):
        takeover.copy(str(old), str(data))
    assert list(outside.iterdir()) == [] and not (data / "settings.json").exists()


def test_the_first_start_asks_once_and_takes_over_on_yes(tmp_path):
    old = _checkout(tmp_path / "old")
    data = tmp_path / "data"
    takeover.record(str(data), str(old))
    questions = []
    assert entry.offer_takeover(str(data), ask=lambda text: questions.append(text) or True) == ["settings.json"]
    assert str(old) in questions[0] and "unverändert" in questions[0]
    assert (data / "settings.json").read_text(encoding="utf-8") == '{"ui_language": "en"}'
    assert entry.offer_takeover(str(data), ask=lambda text: pytest.fail("asked twice")) == []


def test_no_means_no_and_is_not_asked_again(tmp_path):
    old = _checkout(tmp_path / "old")
    data = tmp_path / "data"
    takeover.record(str(data), str(old))
    assert entry.offer_takeover(str(data), ask=lambda text: False) == []
    assert not (data / "settings.json").exists() and (data / takeover.MARKER).exists()
    assert entry.offer_takeover(str(data), ask=lambda text: pytest.fail("asked twice")) == []


# ------------------------------------------------------------------ the Inno Setup script and its CI check

def _iss():
    with open(os.path.join(ROOT, "installer", "fogscout.iss"), encoding="utf-8") as fh:
        return fh.read()


def test_the_installer_goes_to_program_files_for_everyone_and_keeps_the_data():
    iss = _iss()
    assert "DefaultDirName={autopf}\\Fog Scout" in iss and "PrivilegesRequired=admin" in iss
    assert "DisableDirPage=auto" in iss         # 1.57.158: the user chooses; an update keeps its folder
    assert re.search(r"^AppId=\{\{[0-9A-F-]{36}\}$", iss, re.M)              # never change: upgrades find it
    from fogscout import restart
    assert restart.MUTEX_NAME == "Local\\FogScout.SingleInstance"
    assert f"MutexName = '{restart.MUTEX_NAME}'" in iss and "CheckForMutexes(MutexName)" in iss
    assert "'--install-tasks'" in iss and 'Parameters: "--remove-tasks"' in iss     # 1.57.191: --install-tasks in [Code]
    assert "skipifsilent" in iss and '/run /tn ""{code:OwnTask}""' in iss    # first start through the task
    assert "{localappdata}" not in iss.lower()                                  # the data folder stays
    deleted = re.findall(r'^Type: (\w+); Name: "([^"]+)"$', iss.split("[UninstallDelete]", 1)[1].split("[", 1)[0], re.M)
    assert deleted == [("files", "{app}\\update\\*"), ("dirifempty", "{app}\\update")]   # 1.34: only the setup copy
    assert "[InstallDelete]" not in iss and "filesandordirs" not in iss and "\nAppMutex=" not in iss   # 1.33.2
    assert "..\\build\\fogscout\\fogscout.ico" in iss                          # written by the spec (workpath)


def test_a_folder_of_the_users_choice_is_checked_and_locked_before_anything_is_copied():
    """1.57.158 (user: "beim Installieren auswählen können wo … aktuell immer auf C"): the folder page is back.
    1.38.21 (audit SEC-3) had taken it away, because a folder the user may write to lets any program replace the
    .exe the task starts with highest rights – so outside Program Files the setup takes only a new or empty folder
    on a fixed drive with access rights and locks it first. The real thing runs in CI (build.yml)."""
    iss = _iss()
    code = iss.split("[Code]", 1)[1].split("[CustomMessages]", 1)[0]
    app_id = re.search(r"^AppId=\{(\{[0-9A-F-]{36}\})$", iss, re.M).group(1)
    assert "Uninstall\\%s_is1'" % app_id in code                 # an update is known by the folder HKLM names
    prepare = code.split("function PrepareToInstall", 1)[1].split("end;", 1)[0]
    assert "FolderProblem(WizardDirValue)" in prepare and "SecureFolder(WizardDirValue)" in prepare   # /DIR= too
    assert "(CurPageID = wpSelectDir) and (not WizardSilent)" in code and "FolderProblem(WizardDirValue)" in code.split("NextButtonClick")[1]
    problem = code.split("function FolderProblem", 1)[1].split("\nend;", 1)[0]
    for check in ("InProgramFiles(Dir)", "HasAccessRights(Dir)", "IsOwnFolder(Dir)", "FogIsLink(Dir)", "FogIsEmptyDir(Dir)"):
        assert check in problem, check
    assert "FogDriveFixed" in code and "FogPersistentAcls" in code           # no exFAT, USB or network drive
    secure = code.split("function SecureFolder", 1)[1].split("\nend;", 1)[0]
    assert secure.index("RemoveDir(Dir)") < secure.index("CreateDir(Dir)") < secure.index("/setowner")
    assert secure.index("/setowner *S-1-5-32-544") < secure.index("' + FolderRights")
    rights = re.search(r"FolderRights = '([^']+)'", code).group(1)
    assert rights == ("/inheritance:r /grant:r *S-1-5-32-544:(OI)(CI)F *S-1-5-18:(OI)(CI)F "
                      "*S-1-5-32-545:(OI)(CI)RX")                             # everybody else: read and run
    assert "{sys}\\icacls.exe" in code and "[InstallDelete]" not in iss.replace("no [InstallDelete]", "")
    for code_ in ("de", "en", "it", "ru", "zh", "ja", "ko"):
        for name in ("FogScoutFolderEmpty", "FogScoutFolderDrive", "FogScoutFolderRights"):
            assert re.search(r"^%s\.%s=\S" % (code_, name), iss, re.M), (code_, name)
    with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as fh:
        wf = fh.read()
    for check in ("Setup hat einen Ordner mit Inhalt angenommen", 'Assert-Locked "Nach der Installation"',
                  'Assert-Locked "Nach dem Update"', "AreAccessRulesProtected"):
        assert check in wf, check
    from fogscout import paths                       # the update copy still trusts Program Files only
    import inspect
    assert 'known_folder("ProgramFiles")' in inspect.getsource(paths.app_update_dir)


def test_a_file_in_use_stops_the_setup_before_the_first_file_is_replaced():
    """1.57.199 (VM test): an update broken off at a file in use left the new FogScout.exe with the old _internal –
    Inno Setup does not bring replaced files back. The real thing runs in CI (build.yml)."""
    iss = _iss()
    code = iss.split("[Code]", 1)[1].split("[CustomMessages]", 1)[0]
    prepare = code.split("function PrepareToInstall", 1)[1].split("end;", 1)[0]
    assert (prepare.index("FolderProblem(WizardDirValue)") < prepare.index("LockedProblem(WizardDirValue)")
            < prepare.index("SecureFolder(WizardDirValue)"))                  # before anything is changed
    locked = code.split("function LockedProblem", 1)[1].split("\nend;", 1)[0]
    assert "'FogScout.exe'" in locked and "'_internal'" in locked
    assert "update" not in locked                                              # the setup itself runs from there
    assert "FogOpenExisting = 3;" in code and "FogSharingViolation = 32;" in code      # never creates a file
    for lang in ("de", "en", "it", "ru", "zh", "ja", "ko"):
        assert re.search(r"^%s\.FogScoutFileInUse=[^\n]*%%1" % lang, iss, re.M), lang
    with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as fh:
        assert "file in use, nothing changed: $($dll.FullName)" in fh.read()


def test_without_the_task_the_setup_starts_the_program_as_the_signed_in_user():
    """CR-015 (code review, H-4): installed with another administrator's account there is no task "Fog Scout" –
    schtasks /run failed silently after the setup and after an update. Each start through the task is checked
    (TaskExists) and has a start of the .exe as the original user beside it."""
    iss = _iss()
    run = iss.split("[Run]", 1)[1].split("\n[", 1)[0]
    lines = [ln for ln in run.splitlines() if ln.startswith("Filename:") and "--install-tasks" not in ln]
    task = [ln for ln in lines if "schtasks.exe" in ln]
    exe = [ln for ln in lines if ln.startswith('Filename: "{app}\\FogScout.exe"')]
    assert [ln.rsplit("Check: ", 1)[1] for ln in task] == ["TaskExists", "IsUpdateWithTask"]
    assert [ln.rsplit("Check: ", 1)[1] for ln in exe] == ["NoTask", "IsUpdateInTray", "IsUpdateNoTask"]      # 1.57.196: --tray itself
    assert all("runasoriginaluser" in ln for ln in exe)
    assert "function TaskExists: Boolean;" in iss and "Result := TaskThere(OwnTask(''));" in iss
    assert "'/query /tn \"' + Name + '\"'" in iss
    deinit = iss.split("procedure DeinitializeSetup();", 1)[1]
    assert "if IsUpdateInTray and TaskThere(OwnTask('auto')) then" in deinit and "'--tray'" in deinit     # 1.57.181/196
    assert "if TaskExists then" in deinit and "ExecAsOriginalUser(" in deinit


def test_ci_builds_installs_checks_and_uninstalls_the_setup():
    with open(os.path.join(ROOT, ".github", "workflows", "build.yml"), encoding="utf-8") as fh:
        wf = fh.read()
    assert re.search(r"INNO_SHA256: [0-9a-f]{64}", wf) and "Get-FileHash -Algorithm SHA256" in wf
    assert "github.com/jrsoftware/issrc/releases/download/" in wf
    assert "installer\\fogscout.iss" in wf and "/DAppVersion=" in wf
    for check in ('Get-ScheduledTask -TaskName "Fog Scout"', '"--tray"', '"Limited"', "Fog Scout.lnk",
                  "selftest-installed.json", "unins000.exe", "nach der Deinstallation"):
        assert check in wf, check
    assert "FogScout-Setup-${{ github.sha }}" in wf


# ------------------------------------------------------------------ 1.33.1 stability audit (H-1, H-4)

def test_a_failed_takeover_is_not_marked_done_and_is_asked_again(tmp_path, monkeypatch):
    """Audit H-1: before, `finally: finish()` marked the takeover done even when copying failed – no second try."""
    old = _checkout(tmp_path / "old")
    (old / "rounds.jsonl").write_text("r\n", encoding="utf-8")
    data = tmp_path / "data"
    takeover.record(str(data), str(old))
    real = takeover._copy_file

    def broken(s, d):
        if s.endswith("rounds.jsonl"):
            raise PermissionError("no access")
        return real(s, d)
    monkeypatch.setattr(takeover, "_copy_file", broken)
    with pytest.raises(OSError):
        entry.offer_takeover(str(data), ask=lambda text: True)
    assert not (data / takeover.MARKER).exists() and takeover.pending(str(data)) == str(old)
    assert not (data / "settings.json").exists()                       # settings come last: nothing half-taken
    monkeypatch.setattr(takeover, "_copy_file", real)
    assert entry.offer_takeover(str(data), ask=lambda text: True) == ["rounds.jsonl", "settings.json"]
    assert (data / takeover.MARKER).exists() and takeover.pending(str(data)) is None


def test_a_takeover_that_broke_off_completes_on_the_next_run(tmp_path):
    """A crash mid-copy leaves only a temp file beside the target – never a half file under the real name."""
    old = _checkout(tmp_path / "old")
    (old / "rounds.jsonl").write_text("all rounds\n", encoding="utf-8")
    data = tmp_path / "data"
    data.mkdir()
    from fogscout import fsops
    leftover = fsops.tmp_name(str(data / "rounds.jsonl"))
    with open(leftover, "w", encoding="utf-8") as fh:
        fh.write("all ro")                                            # the crash
    assert not (data / "rounds.jsonl").exists()
    assert takeover.copy(str(old), str(data)) == ["rounds.jsonl", "settings.json"]
    assert (data / "rounds.jsonl").read_text(encoding="utf-8") == "all rounds\n"
    assert takeover.copy(str(old), str(data)) == []                    # repeated: idempotent, nothing overwritten


def test_existing_targets_and_broken_sources_are_left_alone(tmp_path):
    old = _checkout(tmp_path / "old", settings="{broken json")         # only copied, never read
    data = tmp_path / "data"
    data.mkdir()
    (data / "settings.json").write_text('{"mine": 1}', encoding="utf-8")
    assert takeover.copy(str(old), str(data)) == []
    assert (data / "settings.json").read_text(encoding="utf-8") == '{"mine": 1}'
    data2 = tmp_path / "data2"
    assert takeover.copy(str(old), str(data2)) == ["settings.json"]
    assert (data2 / "settings.json").read_text(encoding="utf-8") == "{broken json"
    assert [p.name for p in data2.iterdir() if p.name.endswith(".tmp")] == []


@pytest.mark.skipif(sys.platform == "win32" or os.geteuid() == 0, reason="chmod does not stop root")
def test_an_unreadable_source_raises_and_leaves_no_temp_file(tmp_path):
    old = _checkout(tmp_path / "old")
    (old / "official.jsonl").write_text("x\n", encoding="utf-8")
    os.chmod(old / "official.jsonl", 0)
    data = tmp_path / "data"
    try:
        with pytest.raises(PermissionError):
            takeover.copy(str(old), str(data))
    finally:
        os.chmod(old / "official.jsonl", 0o644)
    assert [p.name for p in data.iterdir()] == []


def test_another_administrator_gets_no_tasks_but_everybody_a_start_menu_entry(installed_exe, tmp_path, monkeypatch):
    """Audit H-4: UAC answered with another administrator's credentials – the installer process is that
    administrator. Tasks, shortcuts and the takeover note would land in the wrong account; instead one Start menu
    shortcut for all users straight to the .exe."""
    app, exe = installed_exe
    monkeypatch.setattr(autostart, "session_user", lambda: "PC\\Saru")
    monkeypatch.setattr(autostart, "process_user", lambda: "PC\\Admin")
    scripts = []
    monkeypatch.setattr(autostart, "powershell", lambda s, timeout=60.0: scripts.append(s) or (True, "x.lnk"))
    monkeypatch.setattr(autostart, "install", lambda root, admin=False: pytest.fail("tasks in the admin account"))
    monkeypatch.setattr(takeover, "record", lambda *a: pytest.fail("takeover note in the admin profile"))
    monkeypatch.setattr(entry, "_data", lambda: pytest.fail("data folder of the admin"))
    assert entry.install_tasks() == 0
    (script,) = scripts
    assert "CommonPrograms" in script and autostart._q(str(exe)) in script and "schtasks" not in script
    assert "'CommonPrograms'" in autostart.uninstall_script()          # the uninstaller removes it again


def test_the_same_person_still_gets_tasks_and_shortcuts(monkeypatch):
    assert autostart.same_user("PC\\Saru", "pc\\saru") and autostart.same_user("MicrosoftAccount\\saru", "PC\\Saru")
    assert not autostart.same_user("PC\\Saru", "PC\\Admin") and not autostart.same_user("", "PC\\Saru")
    assert autostart.for_session_user("PC\\Saru", "PC\\SARU")
    assert autostart.for_session_user("", "PC\\Admin") and autostart.for_session_user("PC\\Saru", "")   # unknown: as before
    assert not autostart.for_session_user("PC\\Saru", "PC\\Admin")


def test_the_uninstaller_never_touches_the_data_folder():
    iss = _iss()
    assert "{localappdata}" not in iss.lower() and "{userappdata}" not in iss.lower()
    section = iss.split("[UninstallDelete]", 1)[1].split("\n[", 1)[0]          # 1.34: only {app}\update
    assert all(n.startswith("{app}\\update") for n in re.findall(r'Name: "([^"]+)"', section))
    assert "FogScout" not in autostart.uninstall_script().replace("Fog Scout", "")


def test_an_own_program_folder_goes_with_the_uninstall_only_when_empty():
    """1.57.202: a folder outside Program Files (made by [Code] SecureFolder) stayed behind empty after the uninstall –
    it is logged by [Dirs] with uninsalwaysuninstall (removed only when empty), no other folder, no permissions."""
    iss = _iss()
    section = iss.split("\n[Dirs]", 1)[1].split("\n[", 1)[0]
    entries = [ln for ln in section.splitlines() if ln.strip() and not ln.startswith(";")]
    assert entries == ['Name: "{app}"; Flags: uninsalwaysuninstall']
    assert "Permissions:" not in section and "uninsneveruninstall" not in iss


def test_the_setup_shows_the_terms_in_the_chosen_language():
    """1.47 (as Fog Translate): seven setup languages; de/en are exactly the two halves of LICENSE, every other
    language a complete translation that names the English text as the one that applies. All UTF-8 with BOM (Inno
    Setup reads them as ANSI otherwise); the message of a running Fog Scout exists in every language."""
    with open(os.path.join(ROOT, "LICENSE"), encoding="utf-8-sig") as fh:
        de, en = fh.read().split("\nDEUTSCH\n", 1)[1].split("\nENGLISH\n", 1)
    iss = _iss()
    assert "LicenseFile=" not in iss
    codes = re.findall(r'^Name: "(\w+)"; MessagesFile: "[^"]+"; LicenseFile: "terms\\terms_(\w+)\.txt"$', iss, re.M)
    assert codes == [(c, c) for c in ("de", "en", "it", "ru", "zh", "ja", "ko")]
    for lang in ("German", "Italian", "Russian", "ChineseSimplified", "Japanese", "Korean"):
        assert "compiler:Languages\\%s.isl" % lang in iss
    for code, _same in codes:
        assert re.search(r"^%s\.FogScoutRunning=\S" % code, iss, re.M), code
        with open(os.path.join(ROOT, "installer", "terms", "terms_%s.txt" % code), "rb") as fh:
            raw = fh.read()
        assert raw.startswith(b"\xef\xbb\xbf"), code
        text = raw[3:].decode("utf-8").replace("\r\n", "\n")      # a Windows checkout has CRLF line ends
        assert text.startswith("Fog Scout – ") and "Copyright (c) 2026 senisinx." in text.splitlines()[1], code
        assert re.findall(r"^(\d)\. ", text, re.M) == list("123456"), code
        assert all(name in text.split("\n2. ")[0] for name in ("YouTube", "Twitch")), code       # 2.0: what may be shown to others
        for name in ("GitHub", "Behaviour Interactive", "Dead by Daylight", "Easy Anti-Cheat", "THIRD_PARTY.md"):
            assert name in " ".join(text.split()), (code, name)          # de/en wrap their lines
        if code == "en":
            assert text.split("\n", 2)[2] == en
        elif code == "de":
            assert text.split("\n", 2)[2].rstrip("\n") == de.rstrip("\n")
        else:
            assert "LICENSE" in text.split("\n6. ", 1)[1].split("\n", 1)[1], code     # the English text applies


# ------------------------------------------------------------------ 1.57.191: release and installation

from fogscout.autostart import take_over_legacy as _real_take_over_legacy     # before conftest replaces it


def _wf(name="build.yml"):
    with open(os.path.join(ROOT, ".github", "workflows", name), encoding="utf-8") as fh:
        return fh.read()


def _release_job():
    return _wf().split("\n  release:\n", 1)[1]


def test_build_info_is_the_last_file_the_setup_writes():
    """An update broken off midway (a file in use) left the new build-info.json beside the old libraries – the update
    check (relupdate.own_build) then took the program for up to date. The wildcard leaves it out, it comes last."""
    files = [ln for ln in _iss().split("[Files]", 1)[1].split("\n[", 1)[0].splitlines() if ln.startswith("Source:")]
    assert len(files) == 2
    assert 'Source: "..\\dist\\FogScout\\*"' in files[0] and 'Excludes: "\\_internal\\build-info.json"' in files[0]
    assert files[1].startswith('Source: "..\\dist\\FogScout\\_internal\\build-info.json"; DestDir: "{app}\\_internal"')
    assert "ignoreversion" in files[1] and "skipifsourcedoesntexist" in files[1]
    from fogscout import relupdate
    assert relupdate.INFO_FILE == "build-info.json"
    with open(os.path.join(ROOT, "installer", "fogscout.spec"), encoding="utf-8") as fh:
        assert '"build-info.json"), "."' in fh.read()                   # where the spec puts it: _internal


def test_the_release_only_moves_forward():
    """Re-running an older run of Build (its tag was deleted with its release) would publish an older build as the
    newest and delete the real one. Before anything is published the run number must be above every build-<N>; the
    run number counts per workflow file, so the file keeps its name."""
    assert os.path.isfile(os.path.join(ROOT, ".github", "workflows", "build.yml"))
    wf = _wf()
    assert re.search(r"^name: Build$", wf, re.M)
    job = _release_job()
    check = job.index("nur ein neuerer Build, nur ein geprüfter Commit")
    assert check < job.index("actions/attest-build-provenance") < job.index("gh release create")
    step = job[check:job.index("actions/attest-build-provenance")]
    assert 'capture("^build-(?<n>[0-9]{1,9})$")?' in step and "max // 0" in step
    assert 'if [ "$RUN" -le "$newest" ]; then' in step and "exit 1" in step
    assert step.index("gibt es schon") < step.index("-le")             # a re-run of the newest one: nothing to do
    from fogscout import relupdate
    assert relupdate.TAG.pattern == r"^build-(\d{1,9})$"               # the tags the program compares


def test_the_release_waits_for_the_tests_of_its_commit():
    """Only a commit whose run of tests.yml (push to main) is green is published – tools/release_checks.py finds that
    run, waits for it and reads its jobs (test_release_checks.py). FSC-0024: before, the checks of the commit were read
    once and known by their names alone. Reading runs needs actions: read, and nothing else is added to the rights."""
    job = _release_job()
    perms = re.sub(r" *#.*", "", job.split("permissions:", 1)[1].split("steps:", 1)[0])
    assert sorted(perms.split("\n")) == sorted(["", "      contents: write", "      actions: read", "      id-token: write",
                                                "      attestations: write", "    "])
    step = job[job.index("nur ein neuerer Build, nur ein geprüfter Commit"):job.index("actions/attest-build-provenance")]
    assert "check-runs" not in step
    lines = [line.strip() for line in step.splitlines()]
    assert lines.count("python3 tools/release_checks.py") == 1 and "set -euo pipefail" in lines   # its error ends the job
    # after the wait it is asked once more whether this is the newest build
    assert step.index("gibt es schon") < step.index("python3 tools/release_checks.py") < step.index("newest=")
    checkout = job[:job.index("actions/download-artifact")]
    assert "\n            tools/release_checks.py\n" in checkout
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import release_checks
    minutes = int(re.search(r"timeout-minutes: (\d+)", job).group(1))
    assert minutes * 60 >= release_checks.LIMIT + 10 * 60                # the wait, and the ten minutes it had before


def test_a_release_started_by_hand_is_not_pushed_out_by_a_merge():
    group = re.search(r"^concurrency:\n(?:  #.*\n)*  group: (.+)$", _wf(), re.M).group(1)
    assert "github.event_name" in group and "github.event.pull_request.number || github.ref" in group


def test_without_the_task_the_shortcuts_start_the_exe(installed_exe, monkeypatch):
    """A failing task never costs the shortcuts (they start the .exe); --install-tasks ends with 1, the setup says it."""
    app, exe = installed_exe
    scripts = []

    def fake(script, timeout=60.0):
        scripts.append(script)
        if "Register-ScheduledTask" in script:
            return False, "Access is denied."
        return True, r"C:\x\Fog Scout.lnk"
    monkeypatch.setattr(autostart, "powershell", fake)
    links = []
    monkeypatch.setattr(autostart, "set_link_app_id", lambda path: links.append(path))
    ok, msg = autostart.install(os.path.join(str(app), "_internal"), admin=True)
    assert not ok and "Access is denied." in msg
    direct = [s for s in scripts if "CreateShortcut" in s]
    assert [re.search(r"GetFolderPath\('(\w+)'\)", s).group(1) for s in direct] == ["Programs", "Desktop"]
    for s in direct:
        assert f"$s.TargetPath = {autostart._q(str(exe))}" in s and "schtasks" not in s
    assert len(links) == 2                                              # pinned shortcut and window: one button
    monkeypatch.setattr(entry, "_data", lambda: str(app))
    assert entry.install_tasks() == 1
    iss = _iss()
    run = iss.split("[Run]", 1)[1].split("\n[", 1)[0]
    assert "--install-tasks" not in "\n".join(ln for ln in run.splitlines() if not ln.startswith(";"))
    code = iss.split("[Code]", 1)[1]
    step = code.split("procedure CurStepChanged", 1)[1].split("\nend;", 1)[0]
    assert step.index("SecureUpdateFolder;") < step.index("InstallTasks;") < step.index("Installed := True;")
    tasks = code.split("procedure InstallTasks;", 1)[1].split("\nend;", 1)[0]
    assert "'--install-tasks'" in tasks and "(Code = 0)" in tasks
    assert "if not WizardSilent then" in tasks and "CustomMessage('FogScoutTasksFailed')" in tasks
    for lang in ("de", "en", "it", "ru", "zh", "ja", "ko"):
        for name in ("FogScoutTasks", "FogScoutTasksFailed"):
            assert re.search(r"^%s\.%s=\S" % (lang, name), iss, re.M), (lang, name)


def test_each_account_has_its_own_tasks():
    """Two administrator accounts on one PC replaced each other's task "Fog Scout" – the shortcuts of one started the
    program as the other. Each account has its own pair; setup, shortcuts and taskbar use the same name."""
    assert autostart.task_name() == "Fog Scout - Saru"
    assert autostart.task_name(auto=True) == "Fog Scout (Autostart) - Saru"
    assert autostart.task_name(user="") == autostart.TASK                 # unknown account: the name of before
    script = autostart.uninstall_script()
    assert "Unregister-ScheduledTask" in script
    iss = _iss()
    own = iss.split("function OwnTask(Param: String): String;", 1)[1].split("\nend;", 1)[0]
    assert "Result := Result + '%s' + GetUserNameString;" % autostart.USER_SEP in own
    legacy = iss.split("function LegacyTask(Param: String): String;", 1)[1].split("\nend;", 1)[0]
    assert "'%s'" % autostart.TASK_AUTO in legacy and "'%s'" % autostart.TASK in legacy
    run = iss.split("[Run]", 1)[1].split("\n[", 1)[0]
    assert '"/run /tn ""{code:OwnTask}"""' in run and "OwnTask|auto" not in run
    tray = next(ln for ln in run.splitlines() if ln.startswith("Filename") and "IsUpdateInTray" in ln)
    assert '"{app}\\FogScout.exe"; Parameters: "--tray"' in tray and "runasoriginaluser" in tray      # 1.57.196
    assert '/tn ""Fog Scout' not in run


def test_the_shared_tasks_of_before_are_taken_over_once_by_their_account():
    script = autostart.legacy_script("Saru")
    for name in (autostart.TASK, autostart.TASK_AUTO):
        assert f"Get-ScheduledTask -TaskName {autostart._q(name)}" in script
        assert f"Unregister-ScheduledTask -TaskName {autostart._q(name)} -Confirm:$false" in script
    assert script.count("([string]$t.Principal.UserId).Split('\\')[-1] -ieq 'Saru'") == 2   # never another's
    assert autostart._q("O'Brien") in autostart.legacy_script("O'Brien")
    seen = []
    assert _real_take_over_legacy("Saru", run=lambda s: seen.append(s) or (True, "task\r\nauto\r\n"))
    assert not _real_take_over_legacy("Saru", run=lambda s: (True, "task\r\n"))
    assert not _real_take_over_legacy("Saru", run=lambda s: (False, "auto"))
    assert not _real_take_over_legacy("", run=lambda s: pytest.fail("an unknown account touches nothing"))
    assert seen == [script]


def test_the_old_shared_tasks_go_after_the_new_setup(monkeypatch):
    monkeypatch.setattr(autostart, "IS_WIN", True)
    monkeypatch.setattr(autostart, "task_exists", lambda name: False)
    calls = []
    monkeypatch.setattr(autostart, "take_over_legacy", lambda user=None, run=None: calls.append("legacy") or True)
    monkeypatch.setattr(autostart, "install", lambda root, admin=False: calls.append("install") or (True, "ok"))
    monkeypatch.setattr(autostart, "elevated_task", lambda name: False)
    assert autostart.ensure(ROOT, autostart.SETUP_VERSION - 1, ROOT, True) == (True, "ok")
    assert calls == ["install", "legacy"]                    # the old one goes after the new one is there
    calls.clear()
    assert autostart.ensure(ROOT, autostart.SETUP_VERSION - 1, ROOT) == (True, "ok") and calls == ["install"]


def test_the_old_shared_task_stays_when_the_new_one_cannot_be_made(monkeypatch):
    from fogscout import __main__ as main
    monkeypatch.setattr(autostart, "IS_WIN", True)
    monkeypatch.setattr(autostart, "task_exists", lambda name: False)
    monkeypatch.setattr(autostart, "elevated_task", lambda name: False)
    monkeypatch.setattr(autostart, "install", lambda root, admin=False: (False, "no"))
    monkeypatch.setattr(autostart, "take_over_legacy", lambda user=None, run=None: pytest.fail("the only task is gone"))
    assert autostart.ensure(ROOT, autostart.SETUP_VERSION - 1, ROOT, True) == (False, "no")
    monkeypatch.setattr(autostart, "for_session_user", lambda *a: True)
    monkeypatch.setattr(main, "_data", lambda: "data")
    monkeypatch.setattr(main, "_linked_data", lambda data: True)
    assert main.install_tasks() == 1


def test_a_folder_of_the_users_choice_gets_its_own_update_folder(tmp_path, monkeypatch, dir_link):
    """Installed outside Program Files there was no folder only administrators write to – the update ran from the
    user's download folder. The setup makes and locks <program folder>\\update in every installation; the program
    takes it there only when it is there and no link."""
    app = tmp_path / "Games" / "Fog Scout"
    app.mkdir(parents=True)
    (app / "FogScout.exe").write_bytes(b"")
    (app / "unins000.exe").write_bytes(b"")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(app / "FogScout.exe"))
    monkeypatch.setattr(paths, "known_folder", lambda name: str(tmp_path / "Program Files") if name == "ProgramFiles" else "")
    assert paths.app_update_dir() is None                               # the setup made none: UAC as before
    (app / "update").mkdir()
    assert paths.app_update_dir() == str(app / "update")
    (app / "update").rmdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    dir_link(elsewhere, app / "update")
    assert paths.app_update_dir() is None                               # never through a link
    code = _iss().split("[Code]", 1)[1]
    secure = code.split("procedure SecureUpdateFolder;", 1)[1].split("\nend;", 1)[0]
    assert "ExpandConstant('{app}\\update')" in secure and "FogIsLink(Dir)" in secure
    assert "/setowner *S-1-5-32-544" in secure and "' + FolderRights" in secure and "DelTree(Dir" in secure


def test_the_exe_and_the_setup_carry_a_version_resource():
    with open(os.path.join(ROOT, "installer", "fogscout.spec"), encoding="utf-8") as fh:
        spec = fh.read()
    assert "version=VERSION," in spec and "from fogscout import __version__" in spec
    for key, value in (("CompanyName", '"senisinx"'), ("FileDescription", '"Fog Scout"'), ("ProductName", '"Fog Scout"'),
                       ("OriginalFilename", '"FogScout.exe"'), ("FileVersion", "__version__"),
                       ("ProductVersion", "__version__")):
        assert f'StringStruct("{key}", {value})' in spec, key
    from fogscout import __version__
    assert all(p.isdigit() for p in __version__.split(".")) and len(__version__.split(".")) <= 4
    iss = _iss()
    for line in ("VersionInfoVersion={#AppVersion}", "VersionInfoCompany=senisinx", "VersionInfoProductName=Fog Scout",
                 "VersionInfoProductVersion={#AppVersion}", "VersionInfoOriginalFileName=FogScout-Setup-{#AppVersion}.exe"):
        assert re.search("^" + re.escape(line) + "$", iss, re.M), line
    wf = _wf()
    assert '(Get-Item "dist\\FogScout\\FogScout.exe").VersionInfo' in wf and "$vi.OriginalFilename -ne \"FogScout.exe\"" in wf
    assert '(Get-Item "dist\\FogScout-Setup-$version.exe").VersionInfo' in wf
