"""The shortcuts, the start with Windows and the scheduled task of the installer.

1.57.196 (Saru: "Aktuell braucht Fog Scout ja Adminrechte beim Starten"): Fog Scout runs with the rights of the user.
Until then a scheduled task with "run with highest privileges" started it as administrator without asking – only the
capture of "Verbunden mit" needed that. Now Windows asks where rights are really needed: once per change of the server
regions (hostsedit) and by the setup itself.

    python -m fogscout.autostart install      icon + desktop and Start menu shortcut

  shortcuts                 straight to FogScout.exe or, from a checkout, start.bat (minimised console)
  start with Windows        a shortcut in the user's Startup folder ("tray") – the user may change it without rights
  task "Fog Scout - <user>" on demand, normal rights: only made with administrator rights (the setup). The setup starts
                            the program through it (never with its own rights), and taskbar buttons pinned from 1.57.191 to
                            1.57.195 run it. The logon task of before is removed, and so is the task "Fog Scout" of before
                            1.57.191: a button pinned then is pointed at the program (repair_pins).

From a checkout: cmd /d /c .\\start.bat [tray] in the program folder (working directory). 1.8.45: the folder is never
part of the command line – cmd would read "&" in it as a second command and expand "%…%".

Both shortcuts carry the program's AppUserModelID (appid.py). The Start menu one is needed for pinning
the running window: Windows looks for a shortcut with that ID there (not on the desktop) and pins it –
without one it pins .venv\\Scripts\\pythonw.exe (Python icon, starts nothing).
"""
from __future__ import annotations

import base64
import os
import re
import subprocess
import sys

from . import icon as icon_mod
from .appid import set_link_app_id
from .i18n import _

SETUP_VERSION = 12          # raise when task, shortcut or icon change: the program then renews them itself
# 1.57.191: the names of before – one pair for the whole PC. A second administrator account replaced the first one's
# tasks (Register-ScheduledTask -Force), its shortcuts then started Fog Scout as the other account. Since then each
# account has its own pair (task_name), the old pair is taken over once by the account it belongs to (legacy_script).
TASK = "Fog Scout"
TASK_AUTO = "Fog Scout (Autostart)"
USER_SEP = " - "            # "Fog Scout - Saru", "Fog Scout (Autostart) - Saru" (installer/fogscout.iss OwnTask)
LINK_NAME = "Fog Scout.lnk"
# 1.9: the program was "DbD Map Scout" until 1.8.91 – its tasks and shortcuts are removed when the new ones are made
OLD_TASK = "DbD Map Scout"
OLD_TASK_AUTO = "DbD Map Scout (Autostart)"
OLD_LINK_NAME = "DbD Map Scout.lnk"
IS_WIN = sys.platform == "win32"


_PS_QUOTES = re.compile("['\u2018\u2019\u201a\u201b]")


def _q(s: str) -> str:
    """PowerShell single-quoted literal. CR-008 (code review): PowerShell also ends such a literal at the typographic
    single quotes ‘ ’ ‚ ‛ (U+2018, U+2019, U+201A, U+201B) – a folder named "Sarus‘ Spiele" broke the script or ran
    the rest of the name as a command. Each of them is doubled like ' (two of a kind are one literal character)."""
    return "'" + _PS_QUOTES.sub(lambda m: m.group(0) * 2, str(s)) + "'"


def frozen_exe() -> str | None:
    """1.32: the packaged program's .exe (the tasks start it directly), None from start.bat."""
    from .paths import frozen
    return sys.executable if frozen() else None


def app_root(root: str) -> str:
    """The folder the tasks and shortcuts start in: the program folder from start.bat, the .exe's folder when packaged
    (root_dir is its _internal folder there)."""
    exe = frozen_exe()
    return os.path.dirname(os.path.abspath(exe)) if exe else root


def task_script(root: str, name: str, exe: str | None = None) -> str:
    """PowerShell that (re)creates the on-demand task for the current user – with normal rights (1.57.196). ``exe``
    (1.32): the packaged program, started directly in its folder."""
    root = os.path.abspath(root)
    if exe:
        action = f"$a = New-ScheduledTaskAction -Execute {_q(os.path.abspath(exe))} -WorkingDirectory {_q(root)}"
    else:
        # "start" alone would run the .bat with cmd /K – its (minimised) console would stay open afterwards.
        # Explicit cmd /c closes it. 1.8.45: start.bat by its name in the working directory (-WorkingDirectory,
        # which start passes on) – a folder with "&" or "%" on the command line broke the task.
        # 1.38.57 (security review): /d on both cmd – without it cmd runs HKCU\\…\\Command Processor\\AutoRun first,
        # which any program of the user may set, with the task's administrator rights; the inner cmd by its full path
        # too ("start" would look in the working directory first)
        cmd = _system_exe('cmd.exe')
        arg = f'/d /c start "" /min "{cmd}" /d /c .\\start.bat'
        # 1.33.5 (review S5): cmd.exe by the path Windows gives, not the SystemRoot variable – the elevated task would run
        # whatever a normal program set that variable to
        action = (f"$a = New-ScheduledTaskAction -Execute {_q(_system_exe('cmd.exe'))} -Argument {_q(arg)} "
                  f"-WorkingDirectory {_q(root)}")
    lines = [
        "$ErrorActionPreference = 'Stop'",
        "$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name",
        action,
        "$p = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Limited",
        "$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries "
        # 1.57.189 (Saru: "bei mir startet Fog Scout nicht"): Parallel, not IgnoreNew – the installed program itself is
        # the task's running instance, so Windows dropped every further click on the shortcut without a word. The
        # second copy must start: it asks the running one for its window and ends (__main__._single_instance)
        "-ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances Parallel",
    ]
    lines.append(f"Register-ScheduledTask -TaskName {_q(name)} -Action $a -Principal $p -Settings $s -Force "
                 "| Out-Null")
    return "\n".join(lines)


def remove_script(name: str) -> str:
    return (f"$t = Get-ScheduledTask -TaskName {_q(name)} -ErrorAction SilentlyContinue\n"
            f"if ($t) {{ Unregister-ScheduledTask -TaskName {_q(name)} -Confirm:$false }}")


def remove_old_script() -> str:
    """1.9: PowerShell that removes the tasks and shortcuts of the old program name (nothing else)."""
    lines = [remove_script(OLD_TASK), remove_script(OLD_TASK_AUTO)]
    for folder in ("Desktop", "Programs"):
        lines.append(f"$old = Join-Path ([Environment]::GetFolderPath({_q(folder)})) {_q(OLD_LINK_NAME)}")
        lines.append("if (Test-Path -LiteralPath $old) { Remove-Item -LiteralPath $old -Force }")
    return "\n".join(lines)


def account() -> str:
    """The user part of the account this process runs as ("Saru" of "PC\\Saru") – "" when unknown. From Windows
    (GetUserNameExW), never from the environment (USERNAME is the user's to set for the elevated program)."""
    name = process_user()
    return name.strip().rsplit("\\", 1)[-1].strip()


def task_name(auto: bool = False, user: str | None = None) -> str:
    """1.57.191: this account's task – the on-demand one or (``auto``) the logon one; the old shared name when the
    account is unknown. A Windows account name holds none of the characters a task name may not (\\ / : * ? " < > |)."""
    user = account() if user is None else user
    base = TASK_AUTO if auto else TASK
    return base + USER_SEP + user if user else base


def legacy_script(user: str) -> str:
    """1.57.191: PowerShell that removes the old shared tasks (TASK/TASK_AUTO) when they belong to ``user`` (the user
    part of their principal, case ignored like same_user) and writes "auto" when the logon task was among them.
    Another account's old task stays – that account takes it over at its next start."""
    lines = []
    for name, mark in ((TASK, ""), (TASK_AUTO, "auto")):
        lines += [f"$t = Get-ScheduledTask -TaskName {_q(name)} -ErrorAction SilentlyContinue",
                  "if ($t -and ([string]$t.Principal.UserId).Split('\\')[-1] -ieq " + _q(user) + ") {",
                  f"  Unregister-ScheduledTask -TaskName {_q(name)} -Confirm:$false",
                  f"  Write-Output {_q(mark)}" if mark else "  Write-Output 'task'",
                  "}"]
    return "\n".join(lines)


def take_over_legacy(user: str | None = None, run=None) -> bool:
    """Removes this account's old shared tasks (needs administrator rights). True when the logon task was one of them.
    Unknown account: nothing is touched."""
    user = account() if user is None else user
    if not user:
        return False
    ok, out = (run or powershell)(legacy_script(user))
    return ok and "auto" in out.split()


def bat_args(tray: bool = False) -> str:
    """cmd.exe's arguments for a checkout: start.bat by its name in the working directory (/d: no AutoRun)."""
    return "/d /c .\\start.bat" + (" tray" if tray else "")


def relaunch_command() -> str:
    """1.9.1: what the taskbar runs for a pinned button of the window – the same program as the shortcuts."""
    exe = frozen_exe()
    if exe:
        return f'"{exe}"'
    cmd = _system_exe("cmd.exe")
    bat = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "start.bat")
    return f'"{cmd}" /d /c start "" /min "{cmd}" /d /c "{bat}"'


def shortcut_script(root: str, icon: str, folder: str = "Desktop", exe: str | None = None, tray: bool = False) -> str:
    """PowerShell: a shortcut in ``folder`` ("Desktop", "Programs" = Start menu, "Startup" = with Windows,
    "CommonPrograms" = for all users) straight to the program; ``tray``: starts in the notification area."""
    return "\n".join(["$ErrorActionPreference = 'Stop'",
                      f"$lnk = Join-Path ([Environment]::GetFolderPath({_q(folder)})) {_q(LINK_NAME)}",
                      "$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)",
                      *_link_lines(root, icon, exe, tray)])


def _link_lines(root: str, icon: str, exe: str | None, tray: bool = False) -> list:
    """PowerShell: the shortcut ``$s`` (the file ``$lnk``) starts the program; saved, and its path written out."""
    if exe:
        target, args, root = os.path.abspath(exe), "--tray" if tray else "", os.path.dirname(os.path.abspath(exe))
    else:
        target, args = _system_exe("cmd.exe"), bat_args(tray)
    lines = [
        f"$s.TargetPath = {_q(target)}",
        f"$s.Arguments = {_q(args)}",
        f"$s.WorkingDirectory = {_q(os.path.abspath(root))}",
        f"$s.WindowStyle = {1 if exe else 7}",             # start.bat's console minimised
        f"$s.Description = {_q('Fog Scout - Map-Overlay fuer Dead by Daylight')}",
    ]
    if icon:
        lines.append(f"$s.IconLocation = {_q(os.path.abspath(icon) + ',0')}")
    return lines + ["$s.Save()", "Write-Output $lnk"]


def pins_script(links, tasks, root: str, icon: str, exe: str | None = None) -> str:
    """PowerShell: those of the shortcuts ``links`` that do nothing but run one of ``tasks`` start the program itself."""
    ours = ", ".join(_q(f'/run /tn "{name}"') for name in tasks)
    return "\n".join(["$ErrorActionPreference = 'Stop'", "$shell = New-Object -ComObject WScript.Shell",
                      f"foreach ($lnk in @({', '.join(map(_q, links))})) {{ try {{", "$s = $shell.CreateShortcut($lnk)",
                      f"if ($s.TargetPath -ine {_q(_system_exe('schtasks.exe'))} -or @({ours}) -cnotcontains $s.Arguments.Trim()) "
                      "{ continue }", *_link_lines(root, icon, exe), "} catch { } }"])


def repair_pins(root: str, folder: str | None = None) -> list:
    """A taskbar button is a shortcut of its own (User Pinned\\TaskBar). One pinned before 1.57.191 runs the task "Fog Scout",
    which is gone since each account has its own: a click did nothing. Only shortcuts that run a task of ours which is not
    there (any more) are changed, everything else in the folder is only looked at. Returns the changed ones."""
    if folder is None:
        from .paths import known_folder
        pinned = known_folder("UserPinned")
        folder = os.path.join(pinned, "TaskBar") if pinned else ""
    if not IS_WIN or not folder:
        return []
    found = {}
    try:
        files = [e for e in os.scandir(folder) if e.name.lower().endswith(".lnk") and e.is_file(follow_symlinks=False)]
    except OSError:
        return []
    names = dict.fromkeys((TASK, task_name(), OLD_TASK))
    for entry in files:
        try:
            with open(entry.path, "rb") as fh:
                data = fh.read(65536)
        except OSError:
            continue
        runs = [n for n in names if f'/run /tn "{n}"'.encode("utf-16-le") in data]       # as Fog Scout wrote it
        if runs:
            found[entry.path] = runs
    gone = [n for n in names if any(n in runs for runs in found.values()) and not task_exists(n)]
    if not gone:
        return []
    ok, out = powershell(pins_script(sorted(found), gone, app_root(root), _icon_of(app_root(root)), frozen_exe()))
    changed = [p for p in out.splitlines() if p in found] if ok else []
    for path in changed:
        set_link_app_id(path)
    return changed


def _system_exe(*parts: str) -> str:
    """1.33.5 (review S4/S5): Windows' own programs by full path – never through PATH or the current folder."""
    from .paths import system_exe
    return system_exe(*parts)


def system_modules() -> str:
    """Windows PowerShell's own module folder (System32, only administrators write it)."""
    return _system_exe("WindowsPowerShell", "v1.0", "Modules")


def powershell_env(environ=None) -> dict:
    """1.38.57 (security review): the environment of the (often elevated) PowerShell – its module search path only
    Windows' own folder. The user's PSModulePath (Documents\\WindowsPowerShell\\Modules first, or anything set in
    HKCU\\Environment) would let a program of the user put its own "ScheduledTasks" module in front."""
    env = dict(os.environ if environ is None else environ)
    # 1.57.174 (audit, reproduced): nor the .NET variables – COR_PROFILER_PATH is a DLL PowerShell would load
    for k in [k for k in env if k.upper() == "PSMODULEPATH"
              or k.upper().startswith(("COR_", "CORECLR_", "COMPLUS_", "DOTNET_"))]:
        del env[k]
    env["PSModulePath"] = system_modules()
    return env


def powershell(script: str, timeout: float = 60.0):
    """Run a PowerShell script (encoded: no quoting trouble). Returns (ok, output). 1.38.57: the scheduled-task
    cmdlets come from Windows' own module by its full path (imported first), never from a module search."""
    tasks = _system_exe("WindowsPowerShell", "v1.0", "Modules", "ScheduledTasks", "ScheduledTasks.psd1")
    # 1.57.69 (deep review WIN-01, reproduced on a German Windows): PowerShell wrote its output in the OEM code page,
    # Python read it as ANSI – one "ü" (0x81 in cp850) and the whole output, the error message too, came back empty.
    # Now UTF-8 on both sides (the line follows the module import, which stays first); a byte that still does not
    # fit becomes "�" instead of losing the text.
    utf8 = "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new($false)\n"
    if "ScheduledTask" in script:
        script = f"Import-Module -Name {_q(tasks)} -ErrorAction Stop\n" + utf8 + script
    else:
        script = utf8 + script
    enc = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    try:
        r = subprocess.run([_system_exe("WindowsPowerShell", "v1.0", "powershell.exe"), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
                            "-EncodedCommand", enc], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, env=powershell_env(), creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired) as e:
        return False, str(e)
    out = (r.stdout or "").strip() or (r.stderr or "").strip()
    return r.returncode == 0, out


def task_exists(name: str) -> bool:
    if not IS_WIN:
        return False
    try:
        r = subprocess.run([_system_exe("schtasks.exe"), "/Query", "/TN", name], capture_output=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=15)
        return r.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def elevated_task(name: str) -> bool:
    """The task ``name`` is there and still starts with administrator rights (made before 1.57.196)."""
    if not IS_WIN:
        return False
    try:
        r = subprocess.run([_system_exe("schtasks.exe"), "/Query", "/TN", name, "/XML"], capture_output=True,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return r.returncode == 0 and b"HighestAvailable" in r.stdout.replace(b"\0", b"")


def _mine(name: str) -> bool:
    """The old shared task ``name`` (before 1.57.191) is there and belongs to this account."""
    user = account()
    if not user or not task_exists(name):
        return False
    ok, out = powershell(f"$t = Get-ScheduledTask -TaskName {_q(name)} -ErrorAction SilentlyContinue\n"
                         f"if ($t -and ([string]$t.Principal.UserId).Split('\\')[-1] -ieq {_q(user)}) "
                         "{ Write-Output 'mine' }")
    return ok and "mine" in out.split()


def old_logon_task() -> str:
    """The logon task of before 1.57.196 that starts Fog Scout for this account – its own or the shared one –, "" =
    none."""
    name = task_name(auto=True)
    if task_exists(name):
        return name
    return TASK_AUTO if _mine(TASK_AUTO) else ""


def startup_link() -> str:
    """The shortcut that starts Fog Scout with Windows – "" when the folder is unknown."""
    from .paths import known_folder
    folder = known_folder("Startup")
    return os.path.join(folder, LINK_NAME) if folder else ""


def autostart_on() -> bool:
    """Starts with Windows: the shortcut in the Startup folder, or still the logon task of before 1.57.196."""
    link = startup_link()
    return bool(link and os.path.isfile(link)) or bool(old_logon_task())


def _icon_of(root: str) -> str:
    """The .exe carries its icon (Program Files stays untouched); a checkout has a file."""
    exe = frozen_exe()
    if exe:
        return exe
    try:
        return icon_mod.ensure_ico(root)
    except OSError:
        return ""


def set_autostart(root: str, on: bool):
    """Create or remove the shortcut in the Startup folder. Returns (ok, message). The logon task of before goes first
    – only administrators may remove it: as long as it is there it does the job, and a shortcut besides it would
    start the program twice."""
    root = app_root(root)
    for _i in range(2):                 # its own and the shared one
        old = old_logon_task()
        if not old:
            break
        ok, out = powershell(remove_script(old))
        if task_exists(old):
            return (True, "") if on else (False, out if not ok and out else _("Die alte Autostart-Aufgabe entfernt nur "
                                                                              "das Setup oder ein Administrator."))
    if on:
        return powershell(shortcut_script(root, _icon_of(root), "Startup", frozen_exe(), tray=True))
    return powershell(remove_link_script("Startup"))


def remove_link_script(folder: str) -> str:
    return (f"$lnk = Join-Path ([Environment]::GetFolderPath({_q(folder)})) {_q(LINK_NAME)}\n"
            "if (Test-Path -LiteralPath $lnk) { Remove-Item -LiteralPath $lnk -Force }")


def ensure_autostart(root: str, wanted: bool, renew: bool = False):
    """Autostart is on unless the user switched it off in the settings: create the shortcut if it is missing or
    (``renew``) the setup of the program just ran again. Returns None (nothing to do) or (ok, output)."""
    if not IS_WIN or not wanted or (autostart_on() and not renew):
        return None
    return set_autostart(root, True)


def needs_setup(saved_version, saved_root, root: str) -> bool:
    """Should the program create or renew icon and shortcuts? First run, other folder (moved) or a newer setup after an
    update. A shortcut the user deleted on purpose is not brought back on every start."""
    same_root = bool(saved_root) and os.path.normcase(os.path.abspath(saved_root)) == \
        os.path.normcase(os.path.abspath(root))
    return not (same_root and saved_version == SETUP_VERSION)


def ensure(root: str, saved_version, saved_root, admin: bool = False):
    """Called at program start. Returns None (nothing to do) or (ok, message). ``admin``: this start has administrator
    rights – probably through a task of before 1.57.196, which is then made one with normal rights (the logon task is
    replaced by ensure_autostart)."""
    if not IS_WIN:
        return None
    old = admin and (elevated_task(task_name()) or bool(old_logon_task()) or _mine(TASK))
    if not old and not needs_setup(saved_version, saved_root, app_root(root)):
        return None
    ok, msg = install(root, admin)
    if ok and admin:
        take_over_legacy()
    return ok, msg


def install(root: str, admin: bool = False):
    """Icon, desktop and Start menu shortcut; with administrator rights (``admin``) also the on-demand task. Returns
    (ok, message). The old shared tasks stay: the caller takes them over (take_over_legacy) once this worked."""
    exe = frozen_exe()
    root = app_root(root)
    icon = _icon_of(root)
    powershell(remove_old_script())                 # 1.9: the old name's tasks and shortcuts (best effort) …
    for old in () if exe else icon_mod.OLD_FILES:   # … and the icons only they showed (1.9.1: also 1.9's file)
        try:
            os.remove(os.path.join(root, old))
        except OSError:
            pass
    links = []
    for folder in ("Programs", "Desktop"):        # Start menu first: pinning the running window uses it
        ok, out = powershell(shortcut_script(root, icon, folder, exe))
        if not ok:
            return False, _("Verknüpfung konnte nicht angelegt werden: {error}", error=out)
        set_link_app_id(out)      # same ID as the program: pinned shortcut and window share one button
        links.append(out)
    if admin:
        ok, out = powershell(task_script(root, task_name(), exe))
        if not ok:
            return False, _("Aufgabe konnte nicht angelegt werden: {error}", error=out)
    return True, _("Verknüpfung erstellt: {path}", path=links[-1])


def same_user(a: str, b: str) -> bool:
    """1.33.1 (audit H-4): two account names (DOMAIN\\user) are the same account – Windows ignores case. Only the user
    part counts: the domain of a local or Microsoft account can be spelled differently by the two Windows functions,
    and a false "different" would cost a normal installation its tasks."""
    def user(name):
        return name.strip().rsplit("\\", 1)[-1].casefold()
    return bool(a) and bool(b) and user(a) == user(b)


def session_user() -> str:
    """DOMAIN\\user of the Windows session this process runs in (the person at the screen) – "" if unknown. Only
    account information of the session (WTSQuerySessionInformationW), no process is opened."""
    if not IS_WIN:
        return ""
    import ctypes
    from ctypes import wintypes
    wts = ctypes.WinDLL("wtsapi32", use_last_error=True)
    wts.WTSQuerySessionInformationW.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.c_int,
                                                ctypes.POINTER(wintypes.LPWSTR), ctypes.POINTER(wintypes.DWORD)]
    wts.WTSQuerySessionInformationW.restype = wintypes.BOOL
    wts.WTSFreeMemory.argtypes = [ctypes.c_void_p]

    def query(kind):
        buf, size = wintypes.LPWSTR(), wintypes.DWORD()
        if not wts.WTSQuerySessionInformationW(None, 0xFFFFFFFF, kind, ctypes.byref(buf), ctypes.byref(size)):
            return ""
        try:
            return buf.value or ""
        finally:
            wts.WTSFreeMemory(buf)
    user, domain = query(5), query(7)                 # WTSUserName, WTSDomainName; WTS_CURRENT_SESSION
    return f"{domain}\\{user}" if user else ""


def process_user() -> str:
    """DOMAIN\\user this process runs as (with a UAC prompt answered by another administrator: that administrator)."""
    if not IS_WIN:
        return ""
    import ctypes
    from ctypes import wintypes
    sec = ctypes.WinDLL("secur32", use_last_error=True)
    size = wintypes.ULONG(512)
    buf = ctypes.create_unicode_buffer(size.value)
    if not sec.GetUserNameExW(2, buf, ctypes.byref(size)):        # NameSamCompatible
        return ""
    return buf.value


def for_session_user(session=None, process=None) -> bool:
    """1.33.1 (audit H-4): may --install-tasks set up tasks and shortcuts here? Only when the installer runs as the
    person at the screen. With another administrator's credentials in the UAC prompt the process is that
    administrator: tasks, shortcuts and the data folder would land in the wrong account. Unknown = assume yes (the
    behaviour before; never worse)."""
    s = session_user() if session is None else session
    p = process_user() if process is None else process
    return not (s and p) or same_user(s, p)


def common_shortcut_script(exe: str) -> str:
    """PowerShell: a Start menu shortcut for all users (used when the installer ran under another administrator's
    account, H-4 – the signed-in user gets own ones at the first start)."""
    return shortcut_script("", exe, "CommonPrograms", exe)


def uninstall_script() -> str:
    """1.32: PowerShell that removes the tasks and the shortcuts (the uninstaller, ``--remove-tasks``); 1.33.1 also
    the all-users shortcut of H-4. 1.57.191: the program is gone for every account – so are the tasks of every
    account (task_name) and the old shared pair."""
    pattern = r"^Fog Scout( \(Autostart\))?( - .+)?$"         # TASK, TASK_AUTO, each + USER_SEP + account
    lines = ["Get-ScheduledTask -TaskPath '\\' -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -match "
             + _q(pattern) + " } | ForEach-Object { Unregister-ScheduledTask -TaskName $_.TaskName -TaskPath '\\' "
             "-Confirm:$false }"]
    lines += [remove_link_script(folder) for folder in ("Desktop", "Programs", "CommonPrograms", "Startup")]
    return "\n".join(lines)


def uninstall():
    """Remove tasks and shortcuts. Returns (ok, output)."""
    return powershell(uninstall_script())


def main(argv) -> int:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if argv[:1] == ["install"]:
        ok, msg = install(root)
        print(msg)
        return 0 if ok else 1
    print("usage: python -m fogscout.autostart install")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
