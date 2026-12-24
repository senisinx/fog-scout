"""1.33.3: start programs that are not Fog Scout's own – OBS, Explorer, the browser, a file's own program.

The packaged program (PyInstaller, ``paths.frozen()``) changes its own process so that its libraries are found in
``_internal``: the bootloader points the DLL search at that folder (``SetDllDirectoryW``) and the PySide6 runtime hook
puts it in front of ``PATH`` and sets ``QT_PLUGIN_PATH``/``QML2_IMPORT_PATH``. A program started from here inherits all
of it. Saru's update to 1.33.2 stopped at ``_internal\\msvcp140.dll``: OBS, started by Fog Scout ("OBS automatisch
starten"), had loaded the C++ runtime from Fog Scout's folder instead of Windows' – it held the file and ran with a
runtime it was never built against (and, being a Qt program too, saw our Qt plugin folder).

Everything that starts another program goes through here (``open_url``, ``open_path``, ``show_in_folder``,
``start_program``; ``tests/test_launch.py`` keeps it that way): while it starts, the DLL search is Windows' own and
the environment is the one Fog Scout was started with. From a source checkout (start.bat) nothing changes.
Standard library only (spotify.py and ytupload.py use it).
"""
from __future__ import annotations

import contextlib
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser

QT_VARS = ("QT_PLUGIN_PATH", "QML2_IMPORT_PATH")     # PyInstaller's pyi_rth_pyside6 sets them to the bundle
_LOCK = threading.RLock()                             # the process-wide state is changed by one start at a time


def bundle_dir() -> str:
    """The packaged program's ``_internal`` folder – "" when running from source."""
    return str(getattr(sys, "_MEIPASS", "") or "") if getattr(sys, "frozen", False) else ""


def _inside(path: str, folder: str) -> bool:
    if not path or not folder:
        return False
    p = os.path.normcase(os.path.abspath(path)).rstrip("\\/")
    f = os.path.normcase(os.path.abspath(folder)).rstrip("\\/")
    return p == f or p.startswith(f + os.sep)


def child_env(environ=None, bundle: str | None = None) -> dict:
    """The environment for another program: without the bundle's folders in ``PATH``, without the Qt variables that
    point into the bundle and without PyInstaller's own ``_PYI_*`` variables. Unchanged from source."""
    env = dict(os.environ if environ is None else environ)
    bundle = bundle_dir() if bundle is None else bundle
    if not bundle:
        return env
    for key in list(env):
        upper = key.upper()
        if upper == "PATH":
            parts = [p for p in env[key].split(os.pathsep) if p and not _inside(p, bundle)]
            env[key] = os.pathsep.join(parts)
        elif upper in QT_VARS:
            if all(_inside(p, bundle) for p in env[key].split(os.pathsep) if p):
                del env[key]
        elif upper.startswith("_PYI_") or upper == "_MEIPASS2":
            del env[key]
    return env


# 1.38.21 (audit SEC-2): variables any program of the user can set in HKCU\Environment and that steer this process
# or its children when it runs as administrator – which certificates TLS trusts (the update check), what Python
# imports (PYTHONPATH/PYTHONHOME for the helpers started with sys.executable), what git does (hooks, fsmonitor,
# sslCAInfo), where Qt loads plugins from. Proxies stay: a proxy alone cannot break TLS, and some PCs need one.
# 1.55.4 (audit SEC-1): also OPENSSL_* – OPENSSL_CONF can make OpenSSL load a provider/engine DLL into the elevated
# process (read when hashlib or ssl is first imported), OPENSSL_MODULES/OPENSSL_ENGINES name where it loads them
# from – and SSLKEYLOGFILE, with which every TLS context appends its session keys to a file the user chose.
# 1.57.174 (audit, reproduced): also .NET's – the elevated PowerShell (scheduled task, shortcuts) loaded the DLL named
# in COR_PROFILER_PATH – and every Qt variable but QT_KEEP: Qt loaded the DLL named in QT_OPENGL_DLL.
UNSAFE_PREFIXES = ("SSL_CERT_", "PYTHON", "GIT_", "OPENSSL_", "COR_", "CORECLR_", "COMPLUS_", "DOTNET_", "QML")
UNSAFE_NAMES = ("REQUESTS_CA_BUNDLE", "CURL_CA_BUNDLE", "SSLKEYLOGFILE")
# Qt variables that only choose a size or one of Qt's own parts (the platform: CI runs the elevated program offscreen)
QT_KEEP = ("QT_QPA_PLATFORM", "QT_SCALE_FACTOR", "QT_SCALE_FACTOR_ROUNDING_POLICY", "QT_SCREEN_SCALE_FACTORS",
           "QT_AUTO_SCREEN_SCALE_FACTOR", "QT_ENABLE_HIGHDPI_SCALING", "QT_FONT_DPI")


def clean_elevated_environment(environ, bundle: str = "") -> dict:
    """``environ`` without the variables above; the Qt plugin variables stay only when they point into the bundle
    (PyInstaller's runtime hook sets them – from source they are never ours). Pure."""
    out = {}
    for key, value in environ.items():
        upper = key.upper()
        if upper in QT_VARS:
            if not (bundle and all(_inside(p, bundle) for p in value.split(os.pathsep) if p)):
                continue
        elif (upper.startswith(UNSAFE_PREFIXES) or upper in UNSAFE_NAMES
              or (upper.startswith("QT_") and upper not in QT_KEEP)):
            continue
        out[key] = value
    return out


def harden_start_environment() -> list:
    """At the very start of the elevated program: drop those variables from the process (its own TLS context is
    built later and reads SSL_CERT_*/SSLKEYLOGFILE; OpenSSL reads OPENSSL_CONF once, when hashlib or ssl is first
    imported – so this runs before either; children inherit the rest). Returns the names dropped; [] when not
    elevated."""
    if not elevated():
        return []
    with _LOCK:
        clean = clean_elevated_environment(os.environ, bundle_dir())
        gone = [k for k in os.environ if k not in clean]
        for key in gone:
            del os.environ[key]
        # 1.55.4 (audit SEC-1): paths only after the cleaning – it imports secrets → hashlib, and OpenSSL reads
        # OPENSSL_CONF at that very moment (measured: the config was loaded with the old order)
        from . import paths                   # (paths only needs the standard library at import)
        if paths.installed():
            # 1.38.57 (security review): a user-level DBDMS_DATA_DIR would redirect where the elevated, installed
            # program writes. Only installed: CI runs the bare FogScout.exe --selftest elevated with it set.
            for key in [k for k in os.environ if k.upper() == paths.ENV]:
                del os.environ[key]
                gone.append(key)
    return sorted(gone)


LOAD_LIBRARY_SEARCH_DEFAULT_DIRS = 0x1000    # the program's folder, System32 and AddDllDirectory folders – no PATH


def restrict_dll_search(bundle: str | None = None) -> bool:
    """1.57.63 (security review SEC-62-2): the packaged program's DLL search without PATH and the current folder.
    Windows' standard search ends with PATH, and the user's PATH holds folders any program of the user may write to
    (%LOCALAPPDATA%\\Microsoft\\WindowsApps): a library that loads an optional DLL by bare name (OpenCV did, 1.57.62)
    ran a DLL from there with the administrator rights of the scheduled task. After this, a bare name is looked for in
    the .exe's folder, ``_internal`` (the bundle) and System32 only. Python itself already loads its modules this
    way; per process, so programs started from here keep Windows' own search. Only the packaged program (a source
    checkout's folder is the user's anyway); True when set."""
    bundle = bundle_dir() if bundle is None else bundle
    if sys.platform != "win32" or not bundle:
        return False
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.AddDllDirectory.argtypes = [wintypes.LPCWSTR]
    k32.AddDllDirectory.restype = ctypes.c_void_p
    k32.SetDefaultDllDirectories.argtypes = [wintypes.DWORD]
    k32.SetDefaultDllDirectories.restype = wintypes.BOOL
    if not k32.AddDllDirectory(os.path.abspath(bundle)):
        return False                                   # without the bundle in the search nothing would load
    return bool(k32.SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_DEFAULT_DIRS))


def _kernel32():
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.GetDllDirectoryW.argtypes = [wintypes.DWORD, wintypes.LPWSTR]
    k32.GetDllDirectoryW.restype = wintypes.DWORD
    k32.SetDllDirectoryW.argtypes = [wintypes.LPCWSTR]
    k32.SetDllDirectoryW.restype = wintypes.BOOL
    return k32


def dll_directory() -> str:
    """What SetDllDirectoryW set for this process ("" = Windows' own search; always "" outside Windows)."""
    if sys.platform != "win32":
        return ""
    import ctypes
    buf = ctypes.create_unicode_buffer(32768)
    n = _kernel32().GetDllDirectoryW(len(buf), buf)
    return buf.value if n else ""


@contextlib.contextmanager
def clean_process():
    """While a program is started: Windows' own DLL search and the clean environment (``child_env``) – also for
    starts that take no environment (``os.startfile``, ``webbrowser``, ShellExecute). Restored right after."""
    bundle = bundle_dir()
    if not bundle:
        yield
        return
    with _LOCK:
        saved = dict(os.environ)
        clean = child_env(saved, bundle)
        k32 = _kernel32() if sys.platform == "win32" else None
        old_dir = dll_directory() if k32 else ""
        try:
            for key in [k for k in saved if k not in clean]:
                del os.environ[key]
            for key, value in clean.items():
                if saved.get(key) != value:
                    os.environ[key] = value
            if k32:
                # 1.33.5 (review S8): "" rather than None – None would put the current folder back into the
                # search of every thread while the program starts; "" leaves it out and is all a child inherits
                k32.SetDllDirectoryW("")
            yield
        finally:
            if k32:
                k32.SetDllDirectoryW(old_dir or None)
            for key in [k for k in os.environ if k not in saved]:
                del os.environ[key]
            for key, value in saved.items():
                if os.environ.get(key) != value:
                    os.environ[key] = value


def elevated() -> bool:
    """Windows: this process runs with administrator rights (the scheduled task, UAC); False elsewhere."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def _explorer() -> str:
    from .paths import windows_dir                 # 1.33.5 (review S4): by its full path, not searched for
    return os.path.join(windows_dir(), "explorer.exe")


def _through_users_shell(target: str):
    """1.38.21 (audit SEC-1): from the elevated program, a URL or file is handed to ``explorer.exe``, which passes
    it to the user's running shell – the browser or the file's program then starts with the user's own rights.
    ShellExecute from this process (``webbrowser``, ``os.startfile``) would start it elevated and reads the
    handler from ``HKCU\\Software\\Classes`` first, a key every program of the user may write: a known way from
    user to administrator without a prompt (the same threat model as S4/S5 in 1.33.5).

    1.57.171 (Saru: "Connect to YouTube" only opened File Explorer): the target goes **in quotes**. explorer.exe
    reads its own command line and ends an unquoted argument at "=" or "," (its ``/select,`` and ``/root=``
    switches) – a login address (``…/auth?client_id=…&…``) was no address to it any more and it opened "Documents"
    instead of the browser. Measured on Windows 11 with a local server: unquoted → the folder, quoted → the whole
    address arrives. A list cannot say that (``list2cmdline`` quotes only for spaces), so the command line is
    written here: explorer by its full path, the target the one quoted argument – it must not hold a quote and
    not be longer than ``EXPLORER_MAX`` (explorer cuts it there)."""
    if '"' in target or len(target) > EXPLORER_MAX:       # OSError: what os.startfile's callers already expect
        raise OSError("explorer.exe cannot take this target (a quote in it, or too long)")
    return subprocess.Popen(f'"{_explorer()}" "{target}"', env=child_env())   # noqa: S603


# 1.57.171: explorer.exe keeps only the first 259 characters of its argument (MAX_PATH; measured: of a 364 character
# address the browser asked for exactly 259) – a login address (Google ~460, Spotify ~320) would arrive without its
# ``state``/``code_challenge``. An address longer than SHELL_MAX (well below the cut) goes as an Internet shortcut
# file (``_link_file``).
EXPLORER_MAX = 259
SHELL_MAX = 200
LINK_DIR = ("cache", "open")              # below the per-user data folder
LINK_KEEP_S = 60.0                        # the shell has read the file long before; older ones go at the next link
_LINK_NAME = re.compile(r"link-[0-9a-f]{16}\.url")


def _link_file(url: str) -> str:
    """A long web address as an Internet shortcut (``.url``) the user's shell opens with the default browser – the
    file's path is short, the address inside it whole (measured: 456 characters arrive unchanged). Written new into
    ``<data folder>/cache/open`` (never through a link: ``fsops.plain_dir``); files of earlier logins older than
    ``LINK_KEEP_S`` go first. 1.57.182 (Saru: "Connect to …" opened File Explorer again): the path comes back with "\\"
    only – Qt names the data folder with "/", and explorer.exe opens "Documents" for such a path (measured).
    The address is one line of plain ASCII – a line break would add keys to the file.
    OSError when there is no such folder or the address does not fit a shortcut."""
    from . import fsops, paths
    if not url.isascii() or any(ord(c) < 0x20 or ord(c) == 0x7f for c in url):
        raise OSError("the address does not fit an Internet shortcut")
    root = paths.user_data_dir()
    if not root:
        raise OSError("no per-user data folder for the shortcut")
    folder = os.path.join(root, *LINK_DIR)
    if not fsops.plain_dir(folder, len(LINK_DIR)):
        raise OSError("the shortcut folder is a link")
    now = time.time()
    for name in os.listdir(folder):
        old = os.path.join(folder, name)
        try:
            if _LINK_NAME.fullmatch(name) and now - os.path.getmtime(old) > LINK_KEEP_S:
                fsops.delete_inside(folder, old)
        except OSError:
            pass                                          # still open somewhere: the next link takes it
    path = os.path.join(folder, f"link-{os.urandom(8).hex()}.url")     # not secrets: it loads hashlib → OpenSSL (SEC-1)
    fsops.write_new(path, f"[InternetShortcut]\r\nURL={url}\r\n".encode("ascii"))
    return os.path.normpath(path)


def open_url(url: str, *args, **kwargs) -> bool:
    """``webbrowser.open`` without handing the bundle to the browser; elevated: through the user's shell (a long
    address – a login – as a shortcut file, OSError when that cannot be written)."""
    with clean_process():
        if elevated():
            url = str(url).replace('"', "%22")            # a quote is %22 in an address anyway
            if not url.lower().startswith(("http://", "https://")):
                return False                              # only web addresses leave this way
            _through_users_shell(url if len(url) <= SHELL_MAX else _link_file(url))
            return True
        return webbrowser.open(url, *args, **kwargs)


def open_path(path: str) -> None:
    """A file or folder with its own program (Windows: ``os.startfile``; raises OSError like it); elevated:
    through the user's shell."""
    with clean_process():
        if elevated():
            _through_users_shell(os.path.normpath(path))
            return
        os.startfile(path)                                    # noqa: S606 – the user's own program for the file


def show_in_folder(path: str):
    """Windows Explorer with the file marked (nothing else runs the file)."""
    with clean_process():
        from .paths import windows_dir             # 1.33.5 (review S4): by its full path, not searched for
        return subprocess.Popen([os.path.join(windows_dir(), "explorer.exe"), "/select,",   # noqa: S603
                                 os.path.normpath(path)], env=child_env())


def start_program(args: list, cwd: str | None = None, creationflags: int = 0):
    """Another program, detached (OBS)."""
    with clean_process():
        return subprocess.Popen(args, cwd=cwd, close_fds=True, creationflags=creationflags,   # noqa: S603
                                env=child_env())
