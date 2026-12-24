"""Start without a UAC prompt, optionally with Windows (Task Scheduler), and the desktop shortcut.

A scheduled task with "run with highest privileges" starts the program as administrator
without asking; running an existing task needs no elevation. Creating or changing the
tasks does – the setup (verknuepfung_erstellen.bat) is elevated, and the program itself
runs elevated when started through the task.

    python -m fogscout.autostart install      (elevated) icon + task + desktop and Start menu shortcut

Tasks:
  "Fog Scout"               on demand; the shortcuts run it (schtasks /run)
  "Fog Scout (Autostart)"   at logon (20 s delay), starts in the notification area ("tray")
Both run: cmd /d /c start "" /min "<System32>\\cmd.exe" /d /c .\\start.bat [tray]  in the program folder (working directory) – so
updates and packages keep working, and the minimised console closes again (start alone would use cmd /K and
leave it open). 1.8.45: the folder is never part of the command line – cmd would read "&" in it as a second
command and expand "%…%" (the working directory is not parsed).

1.32 (.exe, stage 4): the installed program (``paths.installed()``) has the same tasks and shortcuts, but they run
FogScout.exe directly (``--tray`` at logon) in its own folder – no cmd, no console; the installer creates them with
``FogScout.exe --install-tasks`` and removes them with ``--remove-tasks`` on uninstall.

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

SETUP_VERSION = 11          # raise when task, shortcut or icon change: the program then renews them itself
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


def task_script(root: str, name: str, at_logon: bool, exe: str | None = None) -> str:
    """PowerShell that (re)creates one task for the current user, run level highest. ``exe`` (1.32): the packaged
    program, started directly in its folder."""
    root = os.path.abspath(root)
    if exe:
        action = f"$a = New-ScheduledTaskAction -Execute {_q(os.path.abspath(exe))}" + \
            (f" -Argument {_q('--tray')}" if at_logon else "") + f" -WorkingDirectory {_q(root)}"
    else:
        # "start" alone would run the .bat with cmd /K – its (minimised) console would stay open afterwards.
        # Explicit cmd /c closes it. 1.8.45: start.bat by its name in the working directory (-WorkingDirectory,
        # which start passes on) – a folder with "&" or "%" on the command line broke the task.
        # 1.38.57 (security review): /d on both cmd – without it cmd runs HKCU\\…\\Command Processor\\AutoRun first,
        # which any program of the user may set, with the task's administrator rights; the inner cmd by its full path
        # too ("start" would look in the working directory first)
        cmd = _system_exe('cmd.exe')
        arg = f'/d /c start "" /min "{cmd}" /d /c .\\start.bat' + (" tray" if at_logon else "")
        # 1.33.5 (review S5): cmd.exe by the path Windows gives, not the SystemRoot variable – the elevated task would run
        # whatever a normal program set that variable to
        action = (f"$a = New-ScheduledTaskAction -Execute {_q(_system_exe('cmd.exe'))} -Argument {_q(arg)} "
                  f"-WorkingDirectory {_q(root)}")
    lines = [
        "$ErrorActionPreference = 'Stop'",
        "$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name",
        action,
        "$p = New-ScheduledTaskPrincipal -UserId $user -LogonType Interactive -RunLevel Highest",
        "$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries "
        # 1.57.189 (Saru: "bei mir startet Fog Scout nicht"): Parallel, not IgnoreNew – the installed program itself is
        # the task's running instance, so Windows dropped every further click on the shortcut without a word. The
        # second copy must start: it asks the running one for its window and ends (__main__._single_instance)
        "-ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances Parallel",
    ]
    if at_logon:
        lines += ["$t = New-ScheduledTaskTrigger -AtLogOn -User $user",
                  "$t.Delay = 'PT20S'",
                  f"Register-ScheduledTask -TaskName {_q(name)} -Action $a -Principal $p -Settings $s -Trigger $t "
                  "-Force | Out-Null"]
    else:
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
    """Removes this account's old shared tasks (needs administrator rights). True when the old logon task was one of
    them – the caller makes the new one then. Unknown account: nothing is touched."""
    user = account() if user is None else user
    if not user:
        return False
    ok, out = (run or powershell)(legacy_script(user))
    return ok and "auto" in out.split()


def relaunch_command() -> str:
    """1.9.1: what the taskbar runs for a pinned button of the window – the same as the shortcuts (the task).
    1.31: a packaged program that was not installed (the folder from CI) has no task – its own .exe."""
    from .paths import frozen, installed
    if frozen() and not installed():
        return f'"{sys.executable}"'
    from .paths import system_exe
    return f'"{system_exe("schtasks.exe")}" /run /tn "{task_name()}"'


def shortcut_script(root: str, icon: str, folder: str = "Desktop") -> str:
    """Shortcut that runs the on-demand task (no UAC prompt); folder: "Desktop" or "Programs" (Start menu)."""
    run_args = '/run /tn "' + task_name() + '"'
    lines = [
        "$ErrorActionPreference = 'Stop'",
        f"$lnk = Join-Path ([Environment]::GetFolderPath({_q(folder)})) {_q(LINK_NAME)}",
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)",
        f"$s.TargetPath = {_q(_system_exe('schtasks.exe'))}",
        f"$s.Arguments = {_q(run_args)}",
        f"$s.WorkingDirectory = {_q(os.path.abspath(root))}",
        "$s.WindowStyle = 7",
        f"$s.Description = {_q('Fog Scout - Map-Overlay fuer Dead by Daylight')}",
    ]
    if icon:
        lines.append(f"$s.IconLocation = {_q(os.path.abspath(icon) + ',0')}")
    lines += ["$s.Save()", "Write-Output $lnk"]
    return "\n".join(lines)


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


def set_autostart(root: str, on: bool):
    """Create or remove the logon task (needs administrator rights). Returns (ok, message)."""
    name = task_name(auto=True)
    ok, out = powershell(task_script(app_root(root), name, True, frozen_exe()) if on else remove_script(name))
    return ok, out


def ensure_autostart(root: str, wanted: bool):
    """Autostart is on unless the user switched it off in the settings: create the logon task if it
    is missing (needs administrator rights). Returns None (nothing to do) or (ok, output)."""
    if not IS_WIN or not wanted or task_exists(task_name(auto=True)):
        return None
    return set_autostart(root, True)


def needs_setup(saved_version, saved_root, root: str, task_present: bool) -> bool:
    """Should the program (running as administrator) create or renew task, icon and shortcut?
    First run, other folder (moved), a newer setup after an update, or the task was removed.
    A shortcut the user deleted on purpose is not brought back on every start."""
    same_root = bool(saved_root) and os.path.normcase(os.path.abspath(saved_root)) == \
        os.path.normcase(os.path.abspath(root))
    return not (task_present and same_root and saved_version == SETUP_VERSION)


def ensure(root: str, saved_version, saved_root):
    """Called at program start when running as administrator. Returns None (nothing to do) or
    (ok, message). Also renews the logon task if the user switched autostart on earlier."""
    if not IS_WIN or not needs_setup(saved_version, saved_root, app_root(root), task_exists(task_name())):
        return None
    had_auto = task_exists(task_name(auto=True)) or task_exists(OLD_TASK_AUTO)    # 1.9: before install removes the old one
    ok, msg = install(root)
    if ok:
        had_auto = take_over_legacy() or had_auto    # 1.57.191: the old shared logon task was this account's
    if ok and had_auto:
        ok2, out = set_autostart(root, True)
        if not ok2:
            msg += " " + _("(Autostart nicht erneuert: {error})", error=out)
    return ok, msg


def install(root: str):
    """Icon, on-demand task, desktop and Start menu shortcut. Returns (ok, message). The old shared tasks stay: the
    caller takes them over (take_over_legacy) once this worked – a failure never leaves the account without a task."""
    exe = frozen_exe()
    root = app_root(root)
    if exe:                                         # 1.32: the .exe carries the icon; Program Files stays untouched
        icon = exe
    else:
        try:
            icon = icon_mod.ensure_ico(root)
        except OSError:
            icon = ""
    powershell(remove_old_script())                 # 1.9: the old name's tasks and shortcuts (best effort) …
    for old in () if exe else icon_mod.OLD_FILES:   # … and the icons only they showed (1.9.1: also 1.9's file)
        try:
            os.remove(os.path.join(root, old))
        except OSError:
            pass
    ok, out = powershell(task_script(root, task_name(), False, exe))
    if not ok:
        # 1.57.191: without the task the shortcuts (they run it) were missing too – the installed program then had
        # no entry at all. Instead shortcuts straight to the .exe (Windows asks for the rights at each start).
        if exe:
            for folder in ("Programs", "Desktop"):
                done, link = powershell(direct_shortcut_script(exe, folder))
                if done:
                    set_link_app_id(link)
        return False, _("Aufgabe konnte nicht angelegt werden: {error}", error=out)
    links = []
    for folder in ("Programs", "Desktop"):        # Start menu first: pinning the running window uses it
        ok, out = powershell(shortcut_script(root, icon, folder))
        if not ok:
            return False, _("Verknüpfung konnte nicht angelegt werden: {error}", error=out)
        set_link_app_id(out)      # same ID as the program: pinned shortcut and window share one button
        links.append(out)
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
    """PowerShell: a Start menu shortcut for all users straight to the .exe (no task – used when the installer ran
    under another administrator's account, H-4)."""
    return direct_shortcut_script(exe, "CommonPrograms")


def direct_shortcut_script(exe: str, folder: str) -> str:
    """PowerShell: a shortcut in ``folder`` ("CommonPrograms", 1.57.191 also "Programs"/"Desktop" when the task could
    not be made) straight to the .exe, without a task."""
    return "\n".join([
        "$ErrorActionPreference = 'Stop'",
        f"$lnk = Join-Path ([Environment]::GetFolderPath({_q(folder)})) {_q(LINK_NAME)}",
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut($lnk)",
        f"$s.TargetPath = {_q(os.path.abspath(exe))}",
        f"$s.WorkingDirectory = {_q(os.path.dirname(os.path.abspath(exe)))}",
        f"$s.IconLocation = {_q(os.path.abspath(exe) + ',0')}",
        f"$s.Description = {_q('Fog Scout - Map-Overlay fuer Dead by Daylight')}",
        "$s.Save()", "Write-Output $lnk"])


def uninstall_script() -> str:
    """1.32: PowerShell that removes both tasks and both shortcuts (the uninstaller, ``--remove-tasks``); 1.33.1 also
    the all-users shortcut of H-4. 1.57.191: the program is gone for every account – so are the tasks of every
    account (task_name) and the old shared pair."""
    pattern = r"^Fog Scout( \(Autostart\))?( - .+)?$"         # TASK, TASK_AUTO, each + USER_SEP + account
    lines = ["Get-ScheduledTask -TaskPath '\\' -ErrorAction SilentlyContinue | Where-Object { $_.TaskName -match "
             + _q(pattern) + " } | ForEach-Object { Unregister-ScheduledTask -TaskName $_.TaskName -TaskPath '\\' "
             "-Confirm:$false }"]
    for folder in ("Desktop", "Programs", "CommonPrograms"):
        lines.append(f"$lnk = Join-Path ([Environment]::GetFolderPath({_q(folder)})) {_q(LINK_NAME)}")
        lines.append("if (Test-Path -LiteralPath $lnk) { Remove-Item -LiteralPath $lnk -Force }")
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
