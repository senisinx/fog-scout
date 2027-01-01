"""Task Scheduler start (no UAC prompt), autostart, desktop shortcut and the tray icon."""
import base64
import os
import re
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import autostart as au  # noqa: E402
from fogscout.tray import Tray  # noqa: E402

ROOT = r"C:\Users\Player\Desktop\fog-scout"


# ------------------------------------------------------------------ tasks
def test_the_on_demand_task_runs_start_bat_with_normal_rights():
    s = au.task_script(ROOT, au.TASK)
    assert "-RunLevel Limited" in s and "Highest" not in s and "-LogonType Interactive" in s      # 1.57.196
    assert "New-ScheduledTaskTrigger" not in s and "-Trigger" not in s
    # via start.bat (updates/packages keep working), explicit cmd /c so the minimised console closes again
    # 1.38.57: /d on both cmd (no AutoRun from HKCU), the inner one by its full path
    assert re.search(r"""-Argument '/d /c start "" /min "[^"]*cmd\.exe" /d /c \.\\start\.bat'""", s)
    assert f"-TaskName '{au.TASK}'" in s and "-MultipleInstances Parallel" in s   # 1.57.189: a second click must reach the running copy


def test_the_start_with_windows_is_a_shortcut_in_the_startup_folder(monkeypatch):
    """1.57.196: no logon task (only administrators may change one) – the user's own Startup folder."""
    monkeypatch.setattr(au.icon_mod, "ensure_ico", lambda root: "")
    monkeypatch.setattr(au, "task_exists", lambda name: False)
    scripts = []
    monkeypatch.setattr(au, "powershell", lambda s: scripts.append(s) or (True, ""))
    assert au.set_autostart(ROOT, True)[0] and au.set_autostart(ROOT, False)[0]
    made, gone = scripts
    assert "GetFolderPath('Startup')" in made and "cmd.exe'" in made and "'/d /c .\\start.bat tray'" in made
    assert "ScheduledTask" not in made and "$s.WindowStyle = 7" in made
    assert "GetFolderPath('Startup')" in gone and "Remove-Item" in gone and "CreateShortcut" not in gone


def test_the_old_logon_task_goes_first_and_never_starts_the_program_twice(monkeypatch):
    monkeypatch.setattr(au.icon_mod, "ensure_ico", lambda root: "")
    there, allowed, scripts = {au.task_name(auto=True)}, [True], []

    def fake(script):
        scripts.append(script)
        if "Unregister" in script:
            if not allowed[0]:
                return False, "Access is denied."
            there.clear()
        return True, ""
    monkeypatch.setattr(au, "powershell", fake)
    monkeypatch.setattr(au, "task_exists", lambda name: name in there)
    assert au.set_autostart(ROOT, True)[0]
    assert "Unregister" in scripts[0] and "CreateShortcut" in scripts[1]         # administrator: replaced
    there.add(au.task_name(auto=True))
    allowed[0] = False
    scripts.clear()
    assert au.set_autostart(ROOT, True)[0] and len(scripts) == 1                  # not allowed: it does the job
    ok, msg = au.set_autostart(ROOT, False)
    assert not ok and msg == "Access is denied."                                  # switching off says why it stays


def test_the_shared_logon_task_of_before_counts_only_for_its_account(monkeypatch):
    """Found on a real PC before the release: the installed 1.57.189 has the shared task "Fog Scout (Autostart)" – a
    normal start would have made the shortcut beside it, and two copies would have started at the next logon."""
    owner = [True]
    monkeypatch.setattr(au, "task_exists", lambda name: name == au.TASK_AUTO)
    monkeypatch.setattr(au, "powershell", lambda s: (True, "mine" if owner[0] and "'Saru'" in s else ""))
    assert au.old_logon_task() == au.TASK_AUTO and au.autostart_on()
    owner[0] = False                                                     # another account's
    assert au.old_logon_task() == ""
    monkeypatch.setattr(au, "task_exists", lambda name: True)
    assert au.old_logon_task() == au.task_name(auto=True)


def test_autostart_is_the_shortcut_or_the_old_task(monkeypatch, tmp_path):
    from fogscout import paths
    monkeypatch.setattr(paths, "known_folder", lambda name: str(tmp_path) if name == "Startup" else "")
    there = set()
    monkeypatch.setattr(au, "task_exists", lambda name: name in there)
    assert not au.autostart_on()
    there.add(au.task_name(auto=True))
    assert au.autostart_on()
    there.clear()
    (tmp_path / au.LINK_NAME).write_bytes(b"x")
    assert au.autostart_on()


def test_paths_with_quotes_stay_one_literal():
    s = au.task_script(r"C:\Users\O'Brien\dbd", au.TASK)
    assert "O''Brien" in s                                    # PowerShell single-quote escaping


def test_remove_only_existing_task():
    s = au.remove_script(au.TASK_AUTO)
    assert "Get-ScheduledTask" in s and "Unregister-ScheduledTask" in s and "-Confirm:$false" in s


def test_the_shortcut_starts_the_program_itself():
    s = au.shortcut_script(ROOT, ROOT + r"\fogscout.ico")
    assert "schtasks" not in s and "cmd.exe'" in s and "'/d /c .\\start.bat'" in s    # 1.57.196: no task needed
    assert "$s.WindowStyle = 7" in s and "fogscout.ico,0'" in s
    assert "GetFolderPath('Desktop')" in s
    assert "GetFolderPath('Programs')" in au.shortcut_script(ROOT, "", "Programs")


def test_shortcut_gets_the_program_app_id(monkeypatch, tmp_path):
    """Pinned shortcut and running window must share one AppUserModelID (one taskbar button, own icon)."""
    import fogscout.icon as icon
    monkeypatch.setattr(icon, "ensure_ico", lambda root: "")
    start = r"C:\Users\Player\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Fog Scout.lnk"
    desk = r"C:\Users\Player\Desktop\Fog Scout.lnk"

    def fake(script):
        if "CreateShortcut" not in script:
            return True, ""
        return True, start if "GetFolderPath('Programs')" in script else desk
    monkeypatch.setattr(au, "powershell", fake)
    seen = []
    monkeypatch.setattr(au, "set_link_app_id", lambda path: seen.append(path) or True)
    ok, msg = au.install(str(tmp_path))
    # Start menu: Windows pins that shortcut for the running window (none there -> pythonw.exe is pinned)
    assert ok and seen == [start, desk] and desk in msg


def test_powershell_is_encoded(monkeypatch):
    seen = {}

    def fake_run(args, **kw):
        seen["args"], seen["kw"] = args, kw
        return types.SimpleNamespace(returncode=0, stdout="ok\n", stderr="")
    monkeypatch.setattr(au.subprocess, "run", fake_run)
    ok, out = au.powershell("Write-Output 'ä \" $x'")
    assert ok and out == "ok"
    enc = seen["args"][seen["args"].index("-EncodedCommand") + 1]
    script = base64.b64decode(enc).decode("utf-16-le").splitlines()
    assert script == ["[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)", "Write-Output 'ä \" $x'"]
    assert "-NonInteractive" in seen["args"] and seen["kw"]["encoding"] == "utf-8"   # 1.57.69 (WIN-01): UTF-8 both ways


# ------------------------------------------------------------------ tray
class _FakePystray:
    def __init__(self):
        lib = self
        self.icons = []

        class MenuItem:
            def __init__(self, text, action, default=False, visible=lambda item: True):
                self.text, self.action, self.default, self.visible = text, action, default, visible

        class Menu:
            SEPARATOR = object()

            def __init__(self, *items):
                self.items = items

        class Icon:
            def __init__(self, name, image, title, menu):
                self.name, self.image, self.title, self.menu = name, image, title, menu
                self.running = False
                lib.icons.append(self)

            def run_detached(self):
                self.running = True

            def stop(self):
                self.running = False

        self.module = types.SimpleNamespace(MenuItem=MenuItem, Menu=Menu, Icon=Icon)


def test_tray_menu_posts_actions_to_the_ui_thread(monkeypatch):
    fake = _FakePystray()
    monkeypatch.setitem(sys.modules, "pystray", fake.module)
    posted = []
    t = Tray(posted.append)
    assert t.start() and t.active
    icon = fake.icons[0]
    assert icon.running and icon.image.size == (64, 64)
    items = [i for i in icon.menu.items if i is not fake.module.Menu.SEPARATOR]
    assert [i.text for i in items] == ["Fenster öffnen", "Karte ein/aus", "Statistik", "Aufnahmen", "Beenden"]
    assert items[0].default                                          # double click opens the window
    for i in items:
        i.action(icon, i)
    assert posted == ["open", "toggle", "page:stats", "page:recordings", "quit"]   # only posted, never Qt from here
    t.set_title("Fog Scout – " + "x" * 200)
    assert len(icon.title) == 127
    t.stop()
    assert not icon.running and not t.active


def test_tray_menu_names_only_pages_that_are_there(monkeypatch):
    """FSC-0081: with "Minimal" two lines less; rebuilt when that changes."""
    fake = _FakePystray()
    monkeypatch.setitem(sys.modules, "pystray", fake.module)
    t = Tray(lambda a: None, minimal=True)
    t.update_menu()                                                  # no icon yet: harmless
    assert t.start()
    icon, rebuilt = fake.icons[0], []
    icon.update_menu = lambda: rebuilt.append(1)
    shown = lambda: [i.text for i in icon.menu.items if i is not fake.module.Menu.SEPARATOR and i.visible(i)]     # noqa: E731
    assert shown() == ["Fenster öffnen", "Karte ein/aus", "Beenden"]
    t.minimal = False
    t.update_menu()
    assert rebuilt == [1] and shown() == ["Fenster öffnen", "Karte ein/aus", "Statistik", "Aufnahmen", "Beenden"]
    t.stop()


def test_tray_without_package(monkeypatch):
    monkeypatch.setitem(sys.modules, "pystray", None)
    t = Tray(lambda a: None)
    assert not t.start() and not t.active and t.error
    t.set_title("x")                                                 # harmless
    t.stop()


# ------------------------------------------------------------------ automatic setup
def test_setup_needed_on_first_run_move_or_update():
    v = au.SETUP_VERSION
    assert au.needs_setup(None, None, ROOT)                       # first run
    assert not au.needs_setup(v, ROOT, ROOT)                       # all in place: nothing to do
    assert au.needs_setup(v - 1, ROOT, ROOT)                        # update changed the setup
    assert au.needs_setup(v, ROOT + "-old", ROOT)                  # folder moved


def test_ensure_replaces_the_elevated_tasks_of_before(monkeypatch):
    """1.57.196: a start with administrator rights came from a task of before – made again with normal rights even when
    the setup is up to date; without rights only a new setup renews the shortcuts."""
    monkeypatch.setattr(au, "IS_WIN", True)
    calls, old = [], {"task": False, "auto": False}
    monkeypatch.setattr(au, "install", lambda root, admin=False: calls.append(admin) or (True, "ok"))
    monkeypatch.setattr(au, "elevated_task", lambda name: old["task"])
    monkeypatch.setattr(au, "task_exists", lambda name: old["auto"] and name == au.task_name(auto=True))
    v = au.SETUP_VERSION
    assert au.ensure(ROOT, None, None) == (True, "ok") and calls == [False]
    assert au.ensure(ROOT, v, ROOT) is None and au.ensure(ROOT, v, ROOT, True) is None and calls == [False]
    for key in old:
        old[key] = True
        assert au.ensure(ROOT, v, ROOT) is None                               # normal rights: cannot change it
        assert au.ensure(ROOT, v, ROOT, True) == (True, "ok") and calls.pop() is True
        old[key] = False


def test_autostart_is_on_unless_switched_off(monkeypatch):
    from fogscout.config import DEFAULTS
    assert DEFAULTS["autostart"] is True                                      # user's wish: always on
    monkeypatch.setattr(au, "IS_WIN", True)
    calls = []
    monkeypatch.setattr(au, "set_autostart", lambda root, on: calls.append(on) or (True, ""))
    present = [False]
    monkeypatch.setattr(au, "autostart_on", lambda: present[0])
    assert au.ensure_autostart(ROOT, False) is None and calls == []           # switched off: stays off
    assert au.ensure_autostart(ROOT, True) == (True, "") and calls == [True]  # missing: set up again
    present[0] = True
    assert au.ensure_autostart(ROOT, True) is None and calls == [True]        # already there
    assert au.ensure_autostart(ROOT, True, renew=True) and calls == [True, True]      # a new setup: renewed


def test_task_command_line_never_carries_the_folder():
    """1.8.45: cmd reads "&" in a folder name as a second command and expands "%…%" – the folder goes only into
    -WorkingDirectory (a PowerShell literal), the command line runs .\\start.bat from there."""
    import re
    root = r"C:\Spiele & Tools\100% dbd"
    s = au.task_script(root, au.TASK)
    arg = re.search(r"-Argument '([^']*)'", s).group(1)
    assert re.fullmatch(r'/d /c start "" /min "[^"&%]*cmd\.exe" /d /c \.\\start\.bat', arg), arg
    assert f"-WorkingDirectory '{os.path.abspath(root)}'" in s
    for tray, tail in ((False, ""), (True, " tray")):                         # 1.57.196: the shortcuts too
        s = au.shortcut_script(root, "", tray=tray)
        assert re.search(r"\$s\.Arguments = '([^']*)'", s).group(1) == ".".join(("/d /c ", "\\start", "bat")) + tail
        assert f"$s.WorkingDirectory = '{os.path.abspath(root)}'" in s


def test_the_tray_dot_shows_the_state():
    """1.3.6: green = map on display, yellow = doubtful, red = problem, grey = waiting, none = no DBD."""
    from fogscout import status
    st = lambda **kw: status.user_state(**{"game_found": True, **kw})
    assert status.tray_dot(st(has_map=True)) == "ok"
    assert status.tray_dot(st(has_map=True, menu_paused=True)) == "ok"
    assert status.tray_dot(st(has_map=True), unsure=True) == "warn"
    assert status.tray_dot(st(worker_status="Aufnahme ist schwarz")) == "err"
    assert status.tray_dot(st()) == "idle"
    assert status.tray_dot(st(has_map=True, hidden_after_match=True)) == "idle"
    assert status.tray_dot(status.user_state(game_found=False), game_found=False) is None


def test_the_tray_icon_changes_only_when_the_state_does():
    from fogscout import icon, theme
    plain, green = icon.draw_status(64, None), icon.draw_status(64, theme.DOT["ok"])
    assert plain.tobytes() == icon.draw(64).tobytes()
    r, g, b, a = green.getpixel((50, 50))                    # the dot, bottom right
    assert a == 255 and g > r and g > b
    assert green.getpixel((10, 10)) == plain.getpixel((10, 10))
    t = Tray(lambda a: None)
    t._icon = types.SimpleNamespace(icon=None)
    t.set_status("ok")
    first = t._icon.icon
    t.set_status("ok")
    assert t._icon.icon is first and first.getpixel((50, 50))[1] > 150
    t.set_status("err")
    assert t._icon.icon is not first and t._icon.icon.getpixel((50, 50))[0] > 150


def test_install_removes_the_old_name_s_tasks_and_shortcuts_first(monkeypatch, tmp_path):
    """1.9: until 1.8.91 the tasks and shortcuts said "DbD Map Scout" – they go when the new ones are made, nothing
    else does, and a failure there never stops the setup."""
    import fogscout.icon as icon
    monkeypatch.setattr(icon, "ensure_ico", lambda root: "")
    scripts = []

    def fake(script):
        scripts.append(script)
        if "Remove-Item" in script:
            return False, "access denied"                       # best effort: the setup goes on
        return True, r"C:\x\Fog Scout.lnk" if "CreateShortcut" in script else ""
    monkeypatch.setattr(au, "powershell", fake)
    monkeypatch.setattr(au, "set_link_app_id", lambda path: True)
    for old in icon.OLD_FILES:                                     # the icons only the old shortcuts showed
        (tmp_path / old).write_bytes(b"\0")
    ok, _msg = au.install(str(tmp_path), admin=True)
    assert ok and len(scripts) == 4 and not any((tmp_path / old).exists() for old in icon.OLD_FILES)
    first = scripts[0]
    assert "Unregister-ScheduledTask" in first and "'DbD Map Scout'" in first and "'DbD Map Scout (Autostart)'" in first
    assert "'DbD Map Scout.lnk'" in first and "Remove-Item -LiteralPath" in first
    assert "Register-ScheduledTask" not in first and "Fog Scout" not in first
    assert "Register-ScheduledTask -TaskName 'Fog Scout - Saru'" in scripts[3]
    assert all("CreateShortcut" in s and "'Fog Scout.lnk'" in s for s in scripts[1:3])
    scripts.clear()
    assert au.install(str(tmp_path))[0] and not any("Register-ScheduledTask -" in s for s in scripts)   # normal rights


def test_the_shortcut_and_the_window_start_the_same_and_show_one_icon(monkeypatch, tmp_path):
    """1.9.1 (user's screenshot: the Python icon on the taskbar after the rename): the window carries relaunch
    properties with the start command and the versioned icon file – what the shortcuts carry too. 1.57.196: the start
    command is the program itself, not its task."""
    from fogscout import icon
    from fogscout import paths
    monkeypatch.setenv("SystemRoot", r"C:\Elsewhere")             # 1.33.5: never taken from the environment
    cmd = au.relaunch_command()
    exe = paths.system_exe("cmd.exe")
    assert cmd.startswith(f'"{exe}" /d /c start "" /min "{exe}" /d /c "') and cmd.endswith('start.bat"')
    assert "Elsewhere" not in cmd and "schtasks" not in cmd
    assert au.SETUP_VERSION == 12                                 # 1.57.196: shortcuts without the task
    assert icon.FILE == "fogscout-3.ico" and icon.FILE not in icon.OLD_FILES
    s = au.shortcut_script(ROOT, os.path.join(ROOT, icon.FILE))
    assert "fogscout-3.ico,0'" in s


def test_powershell_finds_its_modules_only_in_windows_own_folder(monkeypatch):
    """1.38.57 (security review): the elevated PowerShell searched modules in the user's Documents first (and in
    whatever PSModulePath HKCU\\Environment holds) – an own "ScheduledTasks" there would have run with our rights.
    Now only System32's module folder, and the task cmdlets are imported from there by their full path."""
    env = au.powershell_env({"PSModulePath": "C:\\Users\\x\\Documents\\WindowsPowerShell\\Modules",
                             "psmodulepath": "C:\\evil", "PATH": "x"})
    assert [k for k in env if k.upper() == "PSMODULEPATH"] == ["PSModulePath"]
    assert env["PSModulePath"] == au.system_modules() and "system32" in env["PSModulePath"].lower()
    assert env["PATH"] == "x"
    seen = {}

    class R:
        returncode, stdout, stderr = 0, "ok", ""

    def fake_run(args, **kw):
        seen["script"] = base64.b64decode(args[-1]).decode("utf-16-le")
        seen["env"] = kw["env"]
        return R()
    monkeypatch.setattr(au.subprocess, "run", fake_run)
    au.powershell(au.task_script(ROOT, au.TASK))
    first = seen["script"].splitlines()[0]
    assert first.startswith("Import-Module -Name '") and first.endswith("ScheduledTasks.psd1' -ErrorAction Stop")
    assert seen["env"]["PSModulePath"] == au.system_modules()


@pytest.mark.parametrize("quote", ["'", "\u2018", "\u2019", "\u201a", "\u201b"])
def test_a_path_with_any_single_quote_of_powershell_stays_one_literal(quote):
    """CR-008 (code review): PowerShell 5.1 ends a single-quoted literal at ‘ ’ ‚ ‛ as well – each is doubled."""
    path = f"C:\\Users\\x\\Saru{quote}; Remove-Item C:\\ #\\Fog Scout"
    lit = au._q(path)
    inner = lit[1:-1]
    # every quote character inside comes in pairs: the literal never ends early
    for run in re.findall("['\u2018\u2019\u201a\u201b]+", inner):
        assert len(run) % 2 == 0
    assert inner.replace(quote * 2, quote) == path


def test_without_the_game_a_note_comes_from_windows_else_in_the_own_window(monkeypatch):
    """1.57.185 (Saru: "Kann man die Meldungen nicht die von Windows machen?"): while DBD runs Windows swallows its
    notifications – then, or when Windows cannot take one, the own window shows it."""
    from types import SimpleNamespace
    from fogscout import app_lobby, tray
    monkeypatch.setattr(app_lobby, "IS_WIN", False)
    monkeypatch.setattr(tray, "windows_shows_notes", lambda: True)
    sent, own, bells = [], [], []

    class A(app_lobby.LobbyInfo):
        settings, simulate, game = {"notify_background_only": False}, None, None
        toast = SimpleNamespace(show=lambda title, text: own.append(title))
        root = SimpleNamespace(bell=lambda: bells.append(1))
    a = A()
    a.tray = tray.Tray(lambda action: None)
    a._note("ohne Symbol", "x")                                   # no icon in the notification area
    assert own == ["ohne Symbol"] and not sent
    a.tray._icon = SimpleNamespace(notify=lambda text, title: sent.append((title, text)))
    a._note("still", "x")
    a._notify("mit Ton", "y")
    assert sent == [("still", "x"), ("mit Ton", "y")] and own == ["ohne Symbol"] and not bells    # Windows' own sound
    a._note("lang", "ä" * (tray.MAX_TEXT + 1))                    # never cut off
    a.game = object()
    a._note("im Spiel", "x")
    a._notify("Lobby gefunden", "y")
    assert len(sent) == 2 and own == ["ohne Symbol", "lang", "im Spiel", "Lobby gefunden"] and len(bells) == 1
    a.game = None
    monkeypatch.setattr(tray, "windows_shows_notes", lambda: False)
    a._notify("Vollbild", "x")                                    # 1.57.214: a note without hurry waits (own tests)
    a.tray._icon = SimpleNamespace(notify=lambda text, title: 1 / 0)
    monkeypatch.setattr(tray, "windows_shows_notes", lambda: True)
    a._note("Fehler", "x")
    assert own[-2:] == ["Vollbild", "Fehler"]


class _Notes:
    """App's notes with a fake Windows (``w.state``), clock (``w.t``), game and own window; ``w.go(s)`` lets time pass."""
    def __init__(self, monkeypatch):
        from types import SimpleNamespace
        from fogscout import app_lobby, tray
        self.t, self.state, self.front, self.jobs = 0.0, 2, False, []
        self.sent, self.own, self.order = [], [], []

        def shows():
            monkeypatch.setattr(tray, "_state", self.state)
            return self.state == 5
        monkeypatch.setattr(tray, "windows_shows_notes", shows)
        monkeypatch.setattr(app_lobby, "IS_WIN", False)
        monkeypatch.setattr(app_lobby, "time", SimpleNamespace(monotonic=lambda: self.t, time=lambda: 1000.0 + self.t))
        monkeypatch.setattr(app_lobby, "foreground_root", lambda: 1)
        monkeypatch.setattr(app_lobby, "is_game_window", lambda h: self.front)

        class A(app_lobby.LobbyInfo):
            settings, simulate, game = {"notify_background_only": False}, None, None
        self.a = A()
        self.a.toast = SimpleNamespace(show=lambda title, text: self.own.append((self.t, title)))
        self.a.root = SimpleNamespace(bell=lambda: None,
                                      after=lambda ms, fn: self.jobs.append((self.t + ms / 1000, fn)))
        self.a.tray = tray.Tray(lambda action: None)
        self.a.tray._icon = SimpleNamespace(notify=lambda text, title: self.sent.append((self.t, title)))

    def go(self, seconds):
        end = self.t + seconds
        while self.jobs and min(j[0] for j in self.jobs) <= end:
            job = min(self.jobs, key=lambda j: j[0])
            self.jobs.remove(job)
            self.t = job[0]
            job[1]()
        self.t = end


def test_the_reason_for_the_own_window_without_the_game_is_kept(monkeypatch, caplog):
    """1.57.214 (Saru: the own window came with DBD closed): kind and time in the log and the diagnostics."""
    import logging
    from types import SimpleNamespace
    w = _Notes(monkeypatch)
    icon, broken = w.a.tray._icon, SimpleNamespace(notify=lambda text, title: 1 / 0)
    with caplog.at_level(logging.INFO, logger="fogscout"):
        for state, ic, text, why in ((5, None, "geheim", "kein Symbol"), (5, icon, "ä" * 300, "Text zu lang"),
                                     (2, icon, "geheim", "Zustand 2"), (5, broken, "geheim", "Fehler ZeroDivisionError")):
            w.state, w.a.tray._icon, w.a.note_fallback = state, ic, None
            w.a._notify("Titel", text)
            assert why in w.a.note_fallback[1] and why in caplog.messages[-1] and w.a.note_fallback[0] == 1000.0
        w.a.note_fallback = None
        n = len(caplog.messages)
        w.a.game, w.state = object(), 2
        w.a._notify("Titel", "x")
        w.a._note("Titel", "x")
    assert w.a.note_fallback is None and len(caplog.messages) == n and not w.sent        # in the game: as wanted
    assert not any("geheim" in m or "ääää" in m for m in caplog.messages)                # never the note's text


def test_a_note_without_hurry_waits_for_windows(monkeypatch):
    from fogscout import app_lobby
    w = _Notes(monkeypatch)
    w.a._note("eins", "x")
    w.go(5.5)
    assert not w.sent and not w.own
    w.state = 5
    w.go(60)
    assert [t for _t, t in w.sent] == ["eins"] and not w.own and not w.jobs and w.a.note_fallback is None
    w.state = 2                                                   # Windows never takes it: one own window
    start = w.t
    w.a._note("zwei", "x")
    w.go(60)
    assert len(w.sent) == 1 and w.own == [(start + app_lobby.NOTE_WAIT_S, "zwei")] and not w.jobs
    assert "Zustand 2" in w.a.note_fallback[1]


def test_waiting_notes_keep_their_order_and_none_covers_another(monkeypatch):
    from fogscout import app_lobby
    w = _Notes(monkeypatch)
    w.a._note("eins", "x")
    w.go(1.5)
    w.state = 5
    w.a._note("zwei", "x")                                        # Windows takes notes again: still behind the first
    w.go(5)
    assert [t for _t, t in w.sent] == ["eins", "zwei"] and not w.own
    w.state = 2
    w.a._note("drei", "x")
    w.a._note("vier", "x")
    w.go(60)
    (t3, n3), (t4, n4) = w.own
    assert (n3, n4) == ("drei", "vier") and t4 - t3 >= app_lobby.NOTE_SHOWN_S and not w.jobs


def test_the_game_starting_ends_the_wait(monkeypatch):
    w = _Notes(monkeypatch)
    w.a._note("Match-Daten", "x")
    w.a._note("Update", "x", over_game=True)
    w.go(3)
    w.a.game, w.front = object(), True
    w.go(1)
    assert [t for _t, t in w.own] == ["Update"]                   # what never comes over the game waits on
    w.go(30)
    w.front = False
    w.go(1)
    assert [t for _t, t in w.own] == ["Update", "Match-Daten"] and not w.sent and not w.jobs
    w.go(10)                                                      # the own window is gone again
    w.a.game, w.front, w.own[:] = None, False, []
    w.a._note("eins", "x")
    w.a._note("zwei", "x")
    w.a.game = object()
    w.go(1)
    assert [t for _t, t in w.own] == ["eins"]                     # at once, not after the longest wait
    w.go(10)
    assert [t for _t, t in w.own] == ["eins", "zwei"] and w.a.note_fallback is None


def test_a_waiting_note_that_fails_does_not_stop_the_next(monkeypatch):
    w = _Notes(monkeypatch)
    show = w.a.toast.show
    w.a.toast.show = lambda title, text: 1 / 0 if title == "eins" else show(title, text)
    w.a._note("eins", "x")
    w.a._note("zwei", "x")
    w.go(60)
    assert [t for _t, t in w.own] == ["zwei"] and not w.jobs
