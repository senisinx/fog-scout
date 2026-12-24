"""Start: python -m fogscout [--simulate BILD|ORDNER] [--test BILD ...]"""
from __future__ import annotations

import argparse
import logging
import os
import sys
import time
import traceback

from . import __version__, i18n
from .i18n import _

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _data() -> str:
    """1.30.1 (.exe, stage 2): where the runtime files go – ROOT from start.bat (as before), the per-user data folder
    for the installed program (paths.data_root)."""
    from .paths import data_root
    return data_root(ROOT)


def _enable_dpi_awareness():
    """Physical pixels everywhere (window rects, capture, overlay). 1.38.16: here, not in capture – importing capture
    loads cv2 + numpy, which held the splash back (user's diagnosis: start steps "Log 0,48" / then "DPI")."""
    if sys.platform != "win32":
        return
    import ctypes
    try:
        f = ctypes.windll.user32.SetProcessDpiAwarenessContext
        f.argtypes = [ctypes.c_void_p]
        f.restype = ctypes.c_int
        if f(ctypes.c_void_p(-4)):          # PER_MONITOR_AWARE_V2
            return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
        return
    except (AttributeError, OSError):
        pass
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except (AttributeError, OSError):
        pass


class HomeFilter(logging.Filter):
    """1.38.57 (security review): the log is often pasted into issues – the home folder (it holds the account name)
    as "~" in the message and in the exception/stack text. Formats the record once here and keeps the result."""

    def filter(self, record):
        from .diagnose import home_masked
        try:
            msg = record.getMessage()
        except Exception:
            return True                              # a broken format: let logging report it as usual
        record.msg, record.args = home_masked(msg), None
        if record.exc_info and not record.exc_text:
            record.exc_text = logging.Formatter().formatException(record.exc_info)
        if record.exc_text:
            record.exc_text = home_masked(record.exc_text)
        if record.stack_info:
            record.stack_info = home_masked(record.stack_info)
        return True


LOG_KEPT = 3                                   # 1.57.60: earlier sessions' logs kept as fogscout.log.1 … .3


def _keep_old_logs(data):
    """1.57.60 (user's diagnosis after a restart: the log held 30 s of the new session, nothing of the round before):
    the last sessions' logs move on – fogscout.log → .1 → .2 → .3 (the oldest goes) – before the new one opens.
    Only renames (no link is followed: one of the names a link, nothing moves – the program runs elevated)."""
    from .fsops import is_link
    base = os.path.join(data, "fogscout.log")
    names = [base] + [f"{base}.{i}" for i in range(1, LOG_KEPT + 1)]
    try:
        if any(os.path.lexists(n) and is_link(n) for n in names):
            return
        for i in range(LOG_KEPT, 0, -1):
            if os.path.exists(names[i - 1]):
                os.replace(names[i - 1], names[i])
    except OSError:
        pass                                   # in use or read-only: the new log simply starts over, as before


def _linked_data(data: str) -> bool:
    """1.57.190 (review ELEVATED-2, reproduced): the installed program runs as administrator, its data folder belongs to
    the user – swapped for a junction, every file with a fixed name (settings, log, rounds) was written wherever it
    pointed; the checks below it (``fsops.plain_dir``) only look at the subfolders. Once the program runs, its open log
    keeps the folder from being swapped. start.bat's folder is the user's own checkout, and without administrator
    rights a link leads nowhere the user could not write anyway."""
    from .fsops import is_link
    from .launch import elevated
    return data != ROOT and elevated() and is_link(data)


def _setup_logging(data=None):
    data = data or _data()
    moved = []
    if data == ROOT:                           # only a source checkout ever had the old name's files
        from .rename import migrate
        moved = migrate(ROOT)                  # 1.9: crash files/log/icon of the old name, before the log opens
    _keep_old_logs(data)
    # 1.57.69 (deep review SEC-04, reproduced): basicConfig(filename=…, filemode="w") opened the name even when it was
    # a link – the elevated program cut and overwrote its target at every start. Now never through a link; when the
    # name is one (or the file cannot be opened) there is no log file this session, the program still starts.
    from .fsops import open_own_for_write
    try:
        handler = logging.StreamHandler(open_own_for_write(os.path.join(data, "fogscout.log")))
    except OSError:
        handler = logging.NullHandler()
    logging.basicConfig(handlers=[handler], level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    for h in logging.getLogger().handlers:
        h.addFilter(HomeFilter())
    if moved:
        logging.getLogger("fogscout").info("Alte Dateien von DbD Map Scout übernommen: %s", ", ".join(moved))
    _enable_crash_log(data)


_crash_fh = None


def _enable_crash_log(root=ROOT):
    """1.8.66: a hard crash (Qt/C level – the process just goes) leaves no line in the log; faulthandler writes
    every thread's stack to diagnose.CRASH_FILE then. The last run's crash is kept first (diagnose.keep_crash) and
    "Diagnose kopieren" shows it."""
    global _crash_fh
    import faulthandler
    from .diagnose import CRASH_FILE, keep_crash
    from .fsops import open_own_for_write
    keep_crash(root)
    try:
        _crash_fh = open_own_for_write(os.path.join(root, CRASH_FILE))     # 1.57.69 (SEC-04): never through a link
        faulthandler.enable(_crash_fh, all_threads=True)
    except OSError:
        _crash_fh = None


def _crash_log_clear(root=ROOT):
    """A normal end: nothing crashed. On Windows faulthandler also writes C++ exceptions a library catches itself
    (Qt, pywinrt) – the file only stays when the process did not get here."""
    import faulthandler
    from .diagnose import CRASH_FILE
    global _crash_fh
    if _crash_fh is None:
        return
    faulthandler.disable()
    try:
        _crash_fh.close()
        os.remove(os.path.join(root, CRASH_FILE))
    except OSError:
        pass
    _crash_fh = None


_mutex = None
ERROR_ACCESS_DENIED = 5
ERROR_ALREADY_EXISTS = 183


_mutex_foreign = False                 # 1.57.151: the name was held by a program without administrator rights
WIN_ADMINS_SID, WIN_SYSTEM_SID = 26, 22    # WELL_KNOWN_SID_TYPE: BUILTIN\Administrators, LocalSystem


def another_copy(error: int, elevated: bool, admin_held: bool) -> bool:
    """Does CreateMutexW's ``error`` mean another copy runs? A copy running as administrator (autostart task,
    desktop shortcut) owns a mutex that a normal copy (start.bat double-clicked) may not open: ERROR_ACCESS_DENIED
    instead of ERROR_ALREADY_EXISTS – another copy, too. 1.57.151 (red-team round RT-03, reproduced): any program of
    the user could create the name first, and the program started as administrator then never ran (nor could the
    setup update it). A copy with administrator rights therefore yields only to a mutex an administrator owns
    (``admin_held``) – a normal program cannot make itself that owner. Pure."""
    if error not in (ERROR_ALREADY_EXISTS, ERROR_ACCESS_DENIED):
        return False
    return admin_held or not elevated


def _admin_owned(handle) -> bool:
    """The kernel object's owner is the Administrators group or SYSTEM (what a process with administrator rights
    creates); False when it cannot be read."""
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


def _claim_mutex(name: str, elevated=None) -> bool:
    """True if no other copy holds the single-instance mutex (``another_copy``). ``elevated`` for tests; None =
    this process."""
    global _mutex, _mutex_foreign
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateMutexW.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    k32.CreateMutexW.restype = wintypes.HANDLE
    _mutex = k32.CreateMutexW(None, False, name)
    error = ctypes.get_last_error()
    if error not in (ERROR_ALREADY_EXISTS, ERROR_ACCESS_DENIED):
        return True
    if elevated is None:
        from .launch import elevated as is_elevated
        elevated = is_elevated()
    if another_copy(error, elevated, _admin_owned(_mutex) if elevated else False):
        return False
    _mutex_foreign = True                 # said in the log once it is open (main)
    return True


def _message(text: str, error: bool = False):
    """A message box without a window of our own (Windows), else stderr."""
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, text, "Fog Scout", 0x10 if error else 0x40)
            return
        except Exception:
            pass
    print(text, file=sys.stderr)


def _ask_yes(text: str) -> bool:
    """A yes/no message box without a window of our own (Windows); False elsewhere (nothing to click)."""
    if sys.platform == "win32":
        try:
            import ctypes
            return ctypes.windll.user32.MessageBoxW(None, text, "Fog Scout", 0x14) == 6    # MB_YESNO|ICONERROR, IDYES
        except Exception:
            pass
    print(text, file=sys.stderr)
    return False


def _start_failed(text: str, settings_path: str, ask=None):
    """1.57.70 (deep review STAB-01): a start that failed – with a settings.json there, the user may start over with
    the defaults (the file is kept as settings.json.broken); before, a bad value stopped every start, the autostart
    too, and the only way out was to find and delete the file by hand. Nothing else is retried in this process (the
    half-built window, threads and hotkeys of the first try)."""
    head = _("Start fehlgeschlagen:") + "\n\n" + text[-1500:]
    if not os.path.isfile(settings_path):
        _message(head, error=True)
        return
    if (ask or _ask_yes)(head + "\n\n" + _("Einstellungen auf Standard zurücksetzen? Die alte Datei bleibt als "
                                           "settings.json.broken erhalten. Danach Fog Scout neu starten.")):
        from .config import keep_and_reset
        ok = keep_and_reset(settings_path)
        logging.getLogger("fogscout").info("Einstellungen nach fehlgeschlagenem Start zurückgesetzt: %s", ok)
        if not ok:
            _message(_("Die Einstellungen konnten nicht zurückgesetzt werden."), error=True)


def _single_instance() -> bool:
    """Only one running copy (a second one could not register the hotkeys)."""
    if sys.platform != "win32":
        return True
    from .restart import MUTEX_NAME, ask_running_copy_to_show, process_name
    if not _claim_mutex(MUTEX_NAME):
        if ask_running_copy_to_show():            # 1.65.1: the running copy brings its window to the front
            return False
        _message(_("Fog Scout läuft bereits, reagiert aber nicht (oder ist gerade beim Beenden).\n\n"
                   "Kurz warten und nochmal starten. Hilft das nicht: im Task-Manager unter „Details“ "
                   "„{exe}“ (Fog Scout) beenden.", exe=process_name()))
        return False
    return True


def run_test(paths, languages):
    """Offline check: run the detector on screenshots and print what it reads."""
    import cv2
    import numpy as np
    from .catalog import Catalog
    from .detector import ROI, BannerReader
    from .ocr import Recognizer
    cat = Catalog(ROOT, languages)
    from .ocr import ModelPool
    from .textnorm import MAIN, MODEL_FILES
    models = os.path.join(ROOT, "models")
    reader = BannerReader(Recognizer(os.path.join(models, MODEL_FILES[MAIN])), cat, ModelPool(models))
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(os.path.join(p, f) for f in os.listdir(p)
                            if f.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".webp")))
        else:
            files.append(p)
    for f in files:
        img = cv2.imdecode(np.fromfile(f, dtype=np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            print(f"{f}: kann nicht gelesen werden")
            continue
        h, w = img.shape[:2]
        roi = img[int(ROI[1] * h):int(ROI[3] * h), int(ROI[0] * w):int(ROI[2] * w)]
        sep, res = reader.read(roi, w, h)
        if sep is None:
            print(f"{os.path.basename(f)}: kein Map-Banner gefunden")
        elif res is None:
            print(f"{os.path.basename(f)}: Banner gefunden, aber kein Text lesbar")
        else:
            m = cat.maps[res.best[0]]
            ok = "OK " if res.name_fit >= -9 else "?? "
            print(f"{os.path.basename(f)}: {ok}{m.label(res.best[1])}  (gelesen: '{res.name_text}' / "
                  f"'{res.realm_text}', Passung {res.name_fit:.1f}, {res.ms:.0f} ms)")


def _log_thread_deaths():
    """1.16.1 (audit): an exception that ends a thread goes to sys.stderr by default – under pythonw.exe that is
    None and the traceback is thrown away (faulthandler only covers crashes of the C level). Into the log instead,
    with the thread's name, so a dead recorder, uploader or player thread is at least visible there."""
    import threading
    logger = logging.getLogger("fogscout")

    def hook(args):
        logger.error("Thread %s beendet durch Ausnahme", getattr(args.thread, "name", "?"),
                     exc_info=(args.exc_type, args.exc_value, args.exc_traceback))
    threading.excepthook = hook


UNCAUGHT_GAP_S = 60.0                            # one log entry per kind of uncaught error and minute


def _log_uncaught(clock=time.monotonic):
    """1.38.4: an exception in a Qt handler (a click, a timer) reaches sys.excepthook – by default that writes to
    sys.stderr, which is None under pythonw.exe and in the .exe: the error vanished without a trace. Into the log
    instead, with the traceback; the same error (type, file, line where it was raised) at most once per
    UNCAUGHT_GAP_S, the next entry says how often it came meanwhile. Never a dialog. Ctrl+C keeps the old hook."""
    logger = logging.getLogger("fogscout")
    old = sys.excepthook
    seen = {}                                    # key -> [last logged, repeats since, first repeat wall time]

    def hook(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            old(exc_type, exc, tb)
            return
        frames = traceback.extract_tb(tb) if tb is not None else []
        where = (frames[-1].filename, frames[-1].lineno) if frames else ("?", 0)
        key = (exc_type.__name__,) + where
        now = clock()
        entry = seen.get(key)
        if entry is not None and now - entry[0] < UNCAUGHT_GAP_S:
            if not entry[1]:
                entry[2] = time.strftime("%H:%M")
            entry[1] += 1
            return
        again = f" ({entry[1]}× seit {entry[2]})" if entry is not None and entry[1] else ""
        seen[key] = [now, 0, ""]
        logger.error("Unerwarteter Fehler%s", again, exc_info=(exc_type, exc, tb))
    sys.excepthook = hook


HELPER_MODULES = ("hostsedit", "netwatch")      # = regions.HELPERS (test_frozen)


def run_helper(argv) -> int:
    """1.31 (.exe, stage 3): ``FogScout.exe --helper <name> <file> <file>`` – the packaged program has no loose .py
    files, so the elevated helpers (regions.helper_command) are the program itself with this first argument. Only the
    two helpers, only their own two file arguments; nothing else of the program starts (no window, no mutex, no log)."""
    if not argv or argv[0] not in HELPER_MODULES:
        return 2
    if argv[0] == "hostsedit":
        from . import hostsedit as helper
    else:
        from . import netwatch as helper
    return helper.main([argv[0] + ".py", *argv[1:]])


def _autostart_wanted(data: str) -> bool:
    """The user's choice in settings.json (default on) – a reinstall keeps an autostart that was switched off."""
    import json
    try:
        with open(os.path.join(data, "settings.json"), encoding="utf-8") as fh:
            return json.load(fh).get("autostart", True) is not False
    except (OSError, ValueError, AttributeError, RecursionError):
        return True


def install_tasks() -> int:
    """1.32 (.exe, stage 4): ``FogScout.exe --install-tasks`` – run by the installer with administrator rights. Notes a
    start.bat installation the task "Fog Scout" ran until now (takeover, offered at the first start), then points the
    tasks and the Start menu/desktop shortcuts at the .exe; the logon task unless autostart was switched off."""
    from . import autostart, takeover
    if not autostart.for_session_user():
        # 1.33.1 (audit H-4): elevated with another administrator's credentials – nothing in that account; one Start
        # menu shortcut for everybody instead (no task: Windows asks when an administrator function is used)
        exe = autostart.frozen_exe()
        ok = bool(exe) and autostart.powershell(autostart.common_shortcut_script(exe))[0]
        return 0 if ok else 1
    data = _data()
    if not _linked_data(data):
        # 1.57.191: the start.bat installation's task – this account's own or the old shared one
        takeover.record(data, takeover.task_folder(autostart.task_name()) or takeover.task_folder(autostart.TASK))
    ok, _msg = autostart.install(ROOT)
    if ok:
        autostart.take_over_legacy()        # 1.57.191: only now – the new task is there
    if ok and _autostart_wanted(data):
        ok, _msg = autostart.set_autostart(ROOT, True)
    return 0 if ok else 1


def remove_tasks() -> int:
    """1.32: ``FogScout.exe --remove-tasks`` – the uninstaller: tasks and shortcuts go, the data folder stays."""
    from . import autostart
    release_regions()
    return 0 if autostart.uninstall()[0] else 1


def release_regions() -> bool:
    """1.50.5 (review): the uninstaller takes Fog Scout's own section out of the hosts file – before, blocked server
    regions stayed blocked after the program was gone, with nothing left to show why. Only the own section
    (``remove_foreign`` off: entries of other programs stay), through the same code as the Server tab; a failure
    never stops the uninstallation."""
    try:
        from . import hostsedit
        return bool(hostsedit.apply_job({"block": [], "remove_foreign": False}).get("ok"))
    except Exception:
        return False


def offer_takeover(data: str, ask=None) -> list:
    """1.32: the first start of the .exe without own settings – copy a start.bat installation's data on request
    (takeover.py; asked once, the original only read). ``ask(text) -> bool`` for tests. Returns what was copied."""
    from . import takeover
    folder = takeover.pending(data)
    if not folder:
        return []
    text = _("Fog Scout wurde bisher über start.bat genutzt:\n{folder}\n\nEinstellungen, Runden, Match-Daten, "
             "Sicherungen und eigene Kartenbilder in die installierte Version übernehmen? Der alte Ordner bleibt "
             "unverändert.", folder=folder)
    if not (ask or _ask_yes_no)(text):
        takeover.finish(data)                    # "No": never asked again
        return []
    try:
        takeover.make_room(data)
        copied = takeover.copy(folder, data)     # 1.33.1 (audit H-1): an OSError leaves the note – asked again
    except OSError:
        takeover.broken_off(data)
        raise
    takeover.finish(data)
    return copied


def _autostart_as_taken(data: str) -> bool:
    """1.57.174 (audit): the installer made the logon task before the settings were taken over – switched off there, it
    is removed again. True when it was."""
    from . import autostart
    if _autostart_wanted(data) or not autostart.task_exists(autostart.task_name(auto=True)):
        return False
    return bool(autostart.set_autostart(ROOT, False)[0])


def _ask_yes_no(text: str) -> bool:
    if sys.platform != "win32":
        return False
    import ctypes
    return ctypes.windll.user32.MessageBoxW(None, text, "Fog Scout", 0x4 | 0x20) == 6     # MB_YESNO|QUESTION, IDYES


def main():
    from .launch import harden_start_environment, restrict_dll_search
    restrict_dll_search()                         # 1.57.63 (SEC-62-2): the .exe's DLL search without PATH, first of all
    dropped = harden_start_environment()          # 1.38.21: first of all – as administrator, no SSL_CERT_*/PYTHON*/GIT_*
    if len(sys.argv) > 1 and sys.argv[1] == "--helper":      # before anything else: runs with administrator rights
        sys.exit(run_helper(sys.argv[2:]))
    if len(sys.argv) == 2 and sys.argv[1] in ("--install-tasks", "--remove-tasks"):   # 1.32: the installer
        sys.exit(install_tasks() if sys.argv[1] == "--install-tasks" else remove_tasks())
    from .starttime import StartClock
    clock = StartClock()                          # 1.35: the start's phases (log line, diagnosis, self-check)
    ap = argparse.ArgumentParser(prog="fogscout")
    ap.add_argument("--simulate", help="Screenshots statt Bildschirm verwenden (Datei oder Ordner)")
    ap.add_argument("--test", nargs="+", help="Nur testen: Screenshots auswerten und Ergebnis ausgeben")
    ap.add_argument("--lang", default="en,de", help="Sprachen für --test, z.B. en,de")
    ap.add_argument("--tray", action="store_true", help="im Infobereich starten (Autostart mit Windows)")
    ap.add_argument("--restart", action="store_true", help=argparse.SUPPRESS)   # helper of the update button
    ap.add_argument("--no-update", action="store_true", help=argparse.SUPPRESS)  # with --restart: plain restart
    ap.add_argument("--selftest", metavar="RESULT", help=argparse.SUPPRESS)      # 1.31: CI checks the packaged .exe
    args = ap.parse_args()

    if args.selftest:
        from .selftest import main as selftest
        sys.exit(selftest(ROOT, args.selftest, clock))

    if args.restart:
        from .restart import wait_and_start
        wait_and_start(ROOT, update=not args.no_update)
        return

    if args.test:
        run_test(args.test, [l.strip() for l in args.lang.split(",") if l.strip()])
        return

    from .appid import set_process_app_id
    set_process_app_id()                          # before the first window: own taskbar button and icon
    data = _data()
    i18n.init_from_settings(os.path.join(data, "settings.json"))
    clock.step("Einstellungen")                   # 1.38.15: steps inside the phases (diagnosis "Schritte:")
    if _linked_data(data):
        _message(_("Der Datenordner {folder} ist eine Verknüpfung auf einen anderen Ordner. Fog Scout läuft mit "
                   "Administratorrechten und schreibt deshalb nicht hinein.\n\nBitte die Verknüpfung entfernen und die "
                   "Dateien in einen normalen Ordner an dieser Stelle legen.", folder=data), error=True)
        sys.exit(1)
    if not _single_instance():
        return
    clock.step("Einzelinstanz")
    taken = []
    if data != ROOT:                              # 1.32: the installed program – a start.bat installation to take over
        try:
            taken = offer_takeover(data)
        except OSError as e:
            _message(_("Übernahme fehlgeschlagen: {error}", error=e), error=True)
        if taken:
            i18n.init_from_settings(os.path.join(data, "settings.json"))     # the taken-over language
            _autostart_as_taken(data)
    _setup_logging(data)
    if _mutex_foreign:
        logging.getLogger("fogscout").warning(
            "Der Name der laufenden Kopie war von einem Programm ohne Administratorrechte belegt – übergangen")
    if taken:
        logging.getLogger("fogscout").info("Aus der start.bat-Installation übernommen: %s", ", ".join(taken))
    if dropped:
        logging.getLogger("fogscout").info("Umgebungsvariablen beim Start als Administrator verworfen: %s",
                                           ", ".join(dropped))
    _log_thread_deaths()
    _log_uncaught()
    clock.step("Log")
    _enable_dpi_awareness()
    clock.step("DPI")
    splash = None
    if not args.tray:                             # 1.14.2: the splash screen – not for the silent start in the tray
        from .splash import start as splash_start
        splash = splash_start(data, __version__, clock=clock)
    clock.mark("splash")
    try:
        from .app import App
        clock.mark("loaded")
        app = App(ROOT, simulate=args.simulate, start_in_tray=args.tray,
                  progress=splash.progress if splash is not None else None, data_dir=data, start_clock=clock)
        clock.mark("built")
        if splash is not None:
            splash.finish()                       # fades while the window comes up (App.run pumps the events)
        app.exit_watchdog = True                  # a quit that hangs ends the process anyway
        app.run()
    except Exception:
        if splash is not None:
            splash.close()                        # never over the error message
        text = traceback.format_exc()
        logging.getLogger("fogscout").error(text)
        _start_failed(text, os.path.join(data, "settings.json"))
        sys.exit(1)
    # 1.65.1 (user: after an update the program did not come back, a click said "läuft bereits"): end the
    # process now. Settings are saved in App.quit; a thread that does not stop (tray icon, window capture)
    # or a hang while Python shuts down would keep the process – and its single-instance mutex – alive.
    logging.getLogger("fogscout").info("Beendet.")
    _crash_log_clear(data)
    logging.shutdown()
    os._exit(0)


if __name__ == "__main__":
    main()
