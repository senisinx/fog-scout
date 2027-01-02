"""Restart through start.bat after "Aktualisieren und neu starten" (the packaged program: its own .exe again).

The program starts a small helper (``python -m fogscout --restart``) and quits. The helper waits
until the program has really ended (its single-instance mutex is gone – so no package file is still
in use when pip updates it), then runs start.bat, which installs the update as on every start
(``DBDMS_FORCE_UPDATE=1``: also when "check for updates at start" is switched off).
"""
from __future__ import annotations

import contextlib
import os
import subprocess
import sys
import time

MUTEX_NAME = "Local\\FogScout.SingleInstance"
SHOW_EVENT = "Local\\FogScout.Show"      # a second start asks the running copy to show its window (1.65.1)
# anyone of this session may set/wait for it – the running copy is often an administrator (autostart task)
SHOW_EVENT_SDDL = "D:(A;;0x1F0003;;;WD)S:(ML;;NW;;;LW)"
# 1.57.201: an update setup says that it has its administrator rights (installer/fogscout.iss TellProgram). Only
# administrators, Windows and the user who made it may set it.
SETUP_EVENT = "Local\\FogScout.SetupReady"
SETUP_EVENT_SDDL = "D:P(A;;0x1F0003;;;BA)(A;;0x1F0003;;;SY)(A;;0x1F0003;;;OW)"
SHOW_ACK_S = 3.0                                # the running copy must take the request within this time
IS_WIN = sys.platform == "win32"
WAIT_S = 60.0                                   # the helper waits this long for the old copy to end


def end_now(code: int = 0):
    """The program's last step, everything saved and closed: gone at once. ``os._exit`` is ExitProcess on Windows: it ends
    the other threads wherever they are and then runs every library's own clean-up, and that crashed now and then
    (FSC-0145: 10 of 60 ends measured, none of 108 this way). Only ever this process: -1 is the handle each process has for itself."""
    if IS_WIN:
        with contextlib.suppress(Exception):
            import ctypes
            end = ctypes.WinDLL("kernel32").TerminateProcess
            end.argtypes, end.restype = (ctypes.c_void_p, ctypes.c_uint), ctypes.c_int
            end(ctypes.c_void_p(-1), code)
    os._exit(code)


def start_command() -> str:
    """cmd line that runs start.bat minimised – run in the program folder (cwd). 1.8.45: the folder is not on
    the command line: cmd reads "&" in it as a second command and expands "%…%"."""
    from .paths import system_exe
    comspec = system_exe("cmd.exe")                # 1.33.5 (review S5): never %COMSPEC% – the user's environment
    return f'"{comspec}" /d /c start "" /min "{comspec}" /d /c .\\start.bat'     # 1.38.57: /d = no AutoRun


def process_name() -> str:
    """The name Task Manager shows for the program: pythonw.exe from start.bat, the .exe itself when packaged."""
    return os.path.basename(sys.executable.replace("\\", "/")) if _frozen() else "pythonw.exe"


def _frozen() -> bool:
    from .paths import frozen
    return frozen()


def helper_args(python: str | None = None, update: bool = True, frozen: bool | None = None) -> list:
    """1.31 (.exe, stage 3): the packaged program is its own helper (``FogScout.exe --restart``) and has no
    start.bat that could install an update – it always restarts plainly."""
    if _frozen() if frozen is None else frozen:
        return [python or sys.executable, "--restart", "--no-update"]
    return [python or sys.executable, "-m", "fogscout", "--restart"] + ([] if update else ["--no-update"])


def spawn_helper(root: str, update: bool = True) -> bool:
    """Called by the program right before it quits."""
    if not IS_WIN:
        return False
    flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    subprocess.Popen(helper_args(update=update), cwd=root, creationflags=flags, close_fds=True)
    return True


WIN_ADMINS_SID, WIN_SYSTEM_SID = 26, 22    # WELL_KNOWN_SID_TYPE: BUILTIN\Administrators, LocalSystem
ERROR_ALREADY_EXISTS = 183


def admin_owned(handle) -> bool:
    """The kernel object's owner is the Administrators group or SYSTEM (what a process with administrator rights
    creates); False when it cannot be read. 1.57.194: here for the restart helper and the show event too (was
    __main__._admin_owned)."""
    import ctypes
    from ctypes import wintypes
    if not handle:
        return False
    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    adv.GetSecurityInfo.argtypes = [wintypes.HANDLE, ctypes.c_int, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p),
                                    ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)]
    adv.GetSecurityInfo.restype = wintypes.DWORD
    adv.IsWellKnownSid.argtypes = [ctypes.c_void_p, ctypes.c_int]
    adv.IsWellKnownSid.restype = wintypes.BOOL
    k32.LocalFree.argtypes = [ctypes.c_void_p]
    owner, sd = ctypes.c_void_p(), ctypes.c_void_p()
    # SE_KERNEL_OBJECT = 6, OWNER_SECURITY_INFORMATION = 1
    if adv.GetSecurityInfo(handle, 6, 1, ctypes.byref(owner), None, None, None, ctypes.byref(sd)) != 0:
        return False
    try:
        return bool(owner.value and (adv.IsWellKnownSid(owner, WIN_ADMINS_SID) or
                                     adv.IsWellKnownSid(owner, WIN_SYSTEM_SID)))
    finally:
        k32.LocalFree(sd)


def _elevated() -> bool:
    from .launch import elevated
    return elevated()


def _program_running(name: str = MUTEX_NAME, elevated=None) -> bool:
    """The program's mutex is there. 1.57.194: a helper with administrator rights counts it only when an
    administrator owns it (as __main__.another_copy) – any program of the user could create the name and keep the
    restart waiting. ``elevated`` for tests; None = this process."""
    import ctypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.OpenMutexW.argtypes = [ctypes.c_uint32, ctypes.c_int, ctypes.c_wchar_p]
    k32.OpenMutexW.restype = ctypes.c_void_p
    h = k32.OpenMutexW(0x00100000, False, name)                # SYNCHRONIZE
    if not h:
        return ctypes.get_last_error() == 5    # access denied: it exists, owned by a copy with more rights
    try:
        if _elevated() if elevated is None else elevated:
            return admin_owned(h)
        return True
    finally:
        k32.CloseHandle(ctypes.c_void_p(h))


def _kernel32():
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateEventW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.BOOL, wintypes.LPCWSTR]
    k32.CreateEventW.restype = wintypes.HANDLE
    k32.OpenEventW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    k32.OpenEventW.restype = wintypes.HANDLE
    k32.SetEvent.argtypes = k32.ResetEvent.argtypes = k32.CloseHandle.argtypes = [wintypes.HANDLE]
    k32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    k32.WaitForSingleObject.restype = wintypes.DWORD
    return k32


def show_event_create(name: str = SHOW_EVENT, sddl: str = SHOW_EVENT_SDDL):
    """The running copy: a manual-reset event a second start (or the setup) sets (handle, or None)."""
    if not IS_WIN:
        return None
    import ctypes
    from ctypes import wintypes

    class SA(ctypes.Structure):
        _fields_ = [("nLength", wintypes.DWORD), ("lpSecurityDescriptor", ctypes.c_void_p),
                    ("bInheritHandle", wintypes.BOOL)]
    sd = ctypes.c_void_p()
    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    adv.ConvertStringSecurityDescriptorToSecurityDescriptorW.argtypes = [
        wintypes.LPCWSTR, wintypes.DWORD, ctypes.POINTER(ctypes.c_void_p), ctypes.c_void_p]
    sa = None
    if adv.ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl, 1, ctypes.byref(sd), None):
        sa = SA(ctypes.sizeof(SA), sd, False)
    k32 = _kernel32()
    h = k32.CreateEventW(ctypes.byref(sa) if sa else None, True, False, name)
    if h and ctypes.get_last_error() == ERROR_ALREADY_EXISTS and _elevated() and not admin_owned(h):
        # 1.57.194: the name was made by someone else before us (its rights are theirs) – not ours to wait on
        k32.CloseHandle(h)
        return None
    return h or None


def show_requested(handle) -> bool:
    """The running copy, in its timer: True once when a second start asked for the window."""
    if not handle:
        return False
    k32 = _kernel32()
    if k32.WaitForSingleObject(handle, 0) != 0:      # WAIT_OBJECT_0
        return False
    k32.ResetEvent(handle)                           # taken: the asking copy sees it was answered
    return True


def ask_running_copy_to_show(name: str = SHOW_EVENT, wait: float = SHOW_ACK_S, sleep=time.sleep) -> bool:
    """A second start: ask the running copy to show its window. True when it took the request within ``wait``
    seconds (it is alive); False when there is none or it does not answer (hung) – then the caller says so."""
    if not IS_WIN:
        return False
    k32 = _kernel32()
    h = k32.OpenEventW(0x00100002, False, name)      # SYNCHRONIZE | EVENT_MODIFY_STATE
    if not h:
        return False
    if _elevated() and not admin_owned(h):           # 1.57.194: not a copy with administrator rights made it
        k32.CloseHandle(h)
        return False
    try:
        try:                                         # let the running copy bring its window to the front
            import ctypes
            ctypes.windll.user32.AllowSetForegroundWindow(-1)
        except Exception:
            pass
        k32.SetEvent(h)
        deadline = time.time() + wait
        while time.time() < deadline:
            if k32.WaitForSingleObject(h, 0) != 0:   # reset by the running copy: it answered
                return True
            sleep(0.1)
        k32.ResetEvent(h)
        return False
    finally:
        k32.CloseHandle(h)


def wait_and_start(root: str, timeout: float = WAIT_S, running=None, run=None, update: bool = True,
                   stuck=None, frozen: bool | None = None) -> bool:
    """Helper process: wait for the program to end, then run start.bat. ``running``/``run`` for tests.
    ``update`` False: a plain restart – start.bat's update follows the user's setting. The packaged program
    (1.31) starts its own .exe again instead, never with an update."""
    running = running or _program_running
    deadline = time.time() + timeout
    while running():
        if time.time() > deadline:                             # still running: never a second copy …
            (stuck or _stuck_message)()                        # … but say so instead of nothing at all
            return False
        time.sleep(0.3)
    env = dict(os.environ, DBDMS_FORCE_UPDATE="1") if update else dict(os.environ)
    if not update:
        env.pop("DBDMS_FORCE_UPDATE", None)
    env.pop("DBDMS_UPDATED", None)       # left by start.bat after an earlier update: would skip this one
    run = run or (lambda cmd, env: subprocess.Popen(cmd, cwd=root, env=env,
                                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)))
    if _frozen() if frozen is None else frozen:
        env.pop("DBDMS_FORCE_UPDATE", None)
        run([sys.executable], env)                              # a list: no shell, the path is never parsed
        return True
    run(start_command(), env)
    return True


def _file_sha256(path: str) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def setup_still_ours(path: str, sha256: str, folder: str) -> bool:
    """1.33.2: right before the update starts – only our own setup name in the update folder (``folder``), and still
    the file that was checked after the download (same SHA-256); anything else is never started."""
    from .relupdate import SETUP
    path = os.path.abspath(path)
    if (os.path.normcase(os.path.dirname(path)) != os.path.normcase(os.path.abspath(folder))
            or not SETUP.match(os.path.basename(path))):
        return False
    try:
        return len(sha256) == 64 and os.path.isfile(path) and _file_sha256(path) == sha256.lower()
    except OSError:
        return False


COPY_CHUNK = 1 << 20


@contextlib.contextmanager
def staged_setup(path: str, sha256: str, dest: str):
    """1.34 (review S1): the checked setup copied into ``dest`` – the program folder's ``update``, where only
    administrators write – hashed while copying, and (Windows) held open there with share mode "read" until the
    caller has started it: nobody can change or delete it between the check and the start. Yields its path.
    ValueError when the copy is not the release's file; PermissionError/OSError when ``dest`` cannot be written
    (then nothing is left there)."""
    import hashlib
    from . import fsops
    name = os.path.basename(path)
    os.makedirs(dest, exist_ok=True)
    final = os.path.join(dest, name)
    tmp = fsops.tmp_name(final)
    h = hashlib.sha256()
    try:
        with open(path, "rb") as src, open(tmp, "xb") as out:
            for block in iter(lambda: src.read(COPY_CHUNK), b""):
                h.update(block)
                out.write(block)
            out.flush()
            os.fsync(out.fileno())
        if len(sha256) != 64 or h.hexdigest() != sha256.lower():
            raise ValueError("setup changed since the download")
        os.replace(tmp, final)                       # an older copy of the same version goes: the folder is ours
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise
    lock = _hold_for_start(final)
    try:
        if _file_sha256(final) != sha256.lower():    # read again while nobody else can write it
            raise ValueError("setup changed after the copy")
        yield final
    finally:
        if lock is not None:
            lock()


@contextlib.contextmanager
def held_setup(path: str, sha256: str):
    """1.38.57 (security review): the way without the admin folder (not elevated) starts the download itself, which
    lies in the user's folder – held with share mode "read" like ``staged_setup`` and hashed again under that hold,
    so nothing can swap it while Windows asks for administrator rights. ValueError when it changed."""
    lock = _hold_for_start(path)
    try:
        if len(sha256) != 64 or _file_sha256(path) != sha256.lower():
            raise ValueError("setup changed since the download")
        yield path
    finally:
        if lock is not None:
            lock()


def _hold_for_start(path: str):
    """Windows: a handle with share mode READ – others may read and run the file, never write, rename or delete it.
    Returns the function that lets go; None elsewhere."""
    if not IS_WIN:
        return None
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD,
                              wintypes.DWORD, wintypes.HANDLE]
    k.CreateFileW.restype = wintypes.HANDLE
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k.CreateFileW(path, 0x80000000, 0x1, None, 3, 0x80, None)     # GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING
    if h is None or h in (-1, 2 ** 64 - 1, 2 ** 32 - 1):
        raise ctypes.WinError(ctypes.get_last_error())
    return lambda: k.CloseHandle(h)


class SetupStart:
    """1.57.201: a setup started without administrator rights. It asks for them itself, so its start always works;
    whether the user agreed is known only later: the elevated setup sets ``event`` ("ready"), or the process that
    asked ends without that ("gone": declined, or the setup failed)."""

    def __init__(self, process, event):
        self.process, self.event = process, event

    def poll(self) -> str:
        """"ready" | "gone" | "wait"."""
        k32 = _kernel32()
        gone = k32.WaitForSingleObject(self.process, 0) == 0      # first: an event set just before the end still counts
        if k32.WaitForSingleObject(self.event, 0) == 0:
            return "ready"
        return "gone" if gone else "wait"

    def close(self):
        k32 = _kernel32()
        for h in (self.process, self.event):
            if h:
                k32.CloseHandle(h)
        self.process = self.event = None


def _shell_open(path: str, args: list):
    """ShellExecute "open": the setup asks for administrator rights itself when this process has none. False = Windows
    did not start it; True = it runs; a SetupStart = it runs and asks now (1.57.201: found in the VM – the answer
    "No" came after Fog Scout had already quit).
    1.38.57 (security review): already elevated, the setup is started directly (CreateProcess with its full path)
    – the shell would look up how to open an .exe in HKCU\\Software\\Classes first, which any program of the user
    may change, and run that with our rights."""
    import ctypes
    from .launch import clean_process, elevated
    if elevated():
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        try:
            with clean_process():
                subprocess.Popen(f'"{path}" ' + " ".join(args), executable=path, cwd=os.path.dirname(path),
                                 creationflags=flags, close_fds=True)
        except OSError:
            return False
        return True
    from ctypes import wintypes

    class INFO(ctypes.Structure):
        _fields_ = [("cbSize", wintypes.DWORD), ("fMask", wintypes.ULONG), ("hwnd", wintypes.HWND),
                    ("lpVerb", wintypes.LPCWSTR), ("lpFile", wintypes.LPCWSTR), ("lpParameters", wintypes.LPCWSTR),
                    ("lpDirectory", wintypes.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", wintypes.HINSTANCE),
                    ("lpIDList", ctypes.c_void_p), ("lpClass", wintypes.LPCWSTR), ("hkeyClass", wintypes.HKEY),
                    ("dwHotKey", wintypes.DWORD), ("hIcon", wintypes.HANDLE), ("hProcess", wintypes.HANDLE)]
    shell = ctypes.WinDLL("shell32", use_last_error=True)
    shell.ShellExecuteExW.argtypes = [ctypes.POINTER(INFO)]
    shell.ShellExecuteExW.restype = wintypes.BOOL
    event = show_event_create(SETUP_EVENT, SETUP_EVENT_SDDL)
    if event:
        _kernel32().ResetEvent(event)
    info = INFO(cbSize=ctypes.sizeof(INFO), fMask=0x40 | 0x100 | 0x400,     # NOCLOSEPROCESS, NOASYNC, NO_UI
                lpVerb="open", lpFile=path, lpParameters=" ".join(args), lpDirectory=os.path.dirname(path), nShow=1)
    with clean_process():                    # 1.33.3: the setup gets Windows' DLL search, not the bundle's
        ok = bool(shell.ShellExecuteExW(ctypes.byref(info)))
    started = SetupStart(info.hProcess, event)
    if ok and event and info.hProcess:
        return started
    started.close()                          # not started, or nothing to watch it by: as before
    return ok


def _stuck_message():
    """The old copy did not end (1.65.1, user: after an update the program did not come back)."""
    try:
        import ctypes
        from .i18n import _
        ctypes.windll.user32.MessageBoxW(None, _(
            "Fog Scout konnte nicht neu gestartet werden: Die alte Kopie läuft noch im Hintergrund.\n\n"
            "Im Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden und das Programm neu "
            "starten.", exe=process_name()), "Fog Scout", 0x30)
    except Exception:
        pass
