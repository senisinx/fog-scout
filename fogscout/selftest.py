"""1.31 (.exe, stage 3): ``FogScout.exe --selftest <result.json>`` – does the packaged program have everything it needs?

CI builds the program with PyInstaller on Windows and runs this once without a window: a module PyInstaller missed (a
lazy import, a namespace package such as winrt), a data file that did not make it into the folder (maps, models, fonts,
the userscript, HISTORY.md) or ffmpeg from imageio-ffmpeg would otherwise only show on the user's PC. The same check
runs from the source checkout in the test suite (tests/test_selftest.py), so it never drifts from the program.

Nothing is written but the result file, nothing is sent, nothing of the game is touched; the data folder is never
read (settings, rounds). The result: {"ok": bool, "version", "frozen", "root", "passed": [...], "failed": [...]}.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

# files the program reads from its own folder (root_dir) – relative paths
FILES = ("maps.json", "HISTORY.md", "HISTORY.de.md", "HISTORY.it.md", "HISTORY.ru.md", "HISTORY.zh.md",
         "HISTORY.ja.md", "HISTORY.ko.md", "models/ch_PP-OCRv4_rec_infer.onnx",
         "models/ch_PP-OCRv4_det_infer.onnx",
         # 1.49: the models of the other scripts, each with its character list
         "models/PP-OCRv5_mobile_rec.onnx", "models/PP-OCRv5_mobile_rec.txt",
         "models/cyrillic_PP-OCRv5_mobile_rec.onnx", "models/cyrillic_PP-OCRv5_mobile_rec.txt",
         "models/korean_PP-OCRv5_mobile_rec.onnx", "models/korean_PP-OCRv5_mobile_rec.txt",
         "fogscout/matchexport.user.js", "fogscout/perkdata.json", *(f"fogscout/perktexts/{lang}.json" for lang in ("de", "en", "it", "ru", "zh", "ja", "ko")),
         "fogscout/loadoutnames.json", "fogscout/loadout_hidden_offering.png", "fogscout/score_icons.png", "fogscout/perkicons/IconPerks_proveThyself.png",
         "fogscout/fonts/FiraSans-ExtraBold.ttf", "fogscout/fonts/Inter-Regular.otf",
         "fogscout/fonts/Inter-Medium.otf", "fogscout/fonts/Inter-SemiBold.otf", "fogscout/fonts/Inter-Bold.otf",
         # 1.57.217: the terms and the license texts the setup has to bring
         "LICENSE", "THIRD_PARTY.md", "licenses/GPL-3.0.txt", "licenses/LGPL-3.0.txt", "licenses/ffmpeg.txt",
         "licenses/Qt-third-party.txt")
# third-party modules imported lazily somewhere (only Windows: the ones start.bat installs only there)
LIBRARIES = ("numpy", "cv2", "onnxruntime", "PIL.Image", "mss", "PySide6.QtCore", "PySide6.QtGui", "PySide6.QtWidgets",
             "PySide6.QtMultimedia", "PySide6.QtMultimediaWidgets", "imageio_ffmpeg")
WIN_LIBRARIES = ("pystray", "winrt.windows.foundation", "winrt.windows.media.control", "winrt.windows.storage.streams",
                 "windows_capture")
MIN_MODULES = 100           # fogscout has 125 modules (1.31); far fewer means PyInstaller left the package out


class Checks:
    def __init__(self):
        self.passed: list[str] = []
        self.failed: list[str] = []

    def run(self, name: str, fn) -> None:
        try:
            note = fn()
        except Exception as e:                       # every failure is one line of the result
            self.failed.append(f"{name}: {type(e).__name__}: {e}")
            return
        self.passed.append(f"{name}: {note}" if note else name)


def _files(root: str) -> str:
    from . import __version__, whatsnew
    news = [f"{whatsnew.NEWS}/{__version__}.md"] if whatsnew.parse_version(__version__) >= whatsnew.parse_version(
        whatsnew.NEWS_FROM) else []                  # the card "Neu seit …" (FSC-0114)
    missing = [f for f in (*FILES, *news) if not os.path.isfile(os.path.join(root, *f.split("/")))]
    if missing:
        raise FileNotFoundError(", ".join(missing))
    return f"{len(FILES)} Dateien"


def _map_pictures(root: str) -> str:
    from .catalog import Catalog
    cat = Catalog(root, ("en", "de"))
    paths = {p for m in cat.maps.values() for p in m.variants.values() if p}
    missing = sorted(p for p in paths if not os.path.isfile(os.path.join(cat.maps_dir, p)))
    if missing:
        raise FileNotFoundError(f"{len(missing)} Kartenbilder fehlen, z. B. {missing[0]}")
    if len(cat.maps) < 40:                                  # 45 maps in 1.31
        raise ValueError(f"nur {len(cat.maps)} Maps im Katalog")
    return f"{len(cat.maps)} Maps, {len(paths)} Bilder"


def _modules() -> str:
    import importlib
    import pkgutil
    from . import __path__ as package_path
    names = sorted(m.name for m in pkgutil.iter_modules(package_path) if m.name != "__main__")
    if len(names) < MIN_MODULES or "app" not in names or "hostsedit" not in names:
        raise ImportError(f"nur {len(names)} Module von fogscout gefunden")
    bad = []
    for name in names:
        try:
            importlib.import_module(f"{__package__}.{name}")
        except Exception as e:
            bad.append(f"{name} ({type(e).__name__}: {e})")
    if bad:
        raise ImportError("; ".join(bad))
    return f"{len(names)} Module"


def _libraries() -> str:
    import importlib
    names = LIBRARIES + (WIN_LIBRARIES if sys.platform == "win32" else ())
    bad = []
    for name in names:
        try:
            importlib.import_module(name)
        except Exception as e:
            bad.append(f"{name} ({type(e).__name__}: {e})")
    if bad:
        raise ImportError("; ".join(bad))
    return f"{len(names)} Bibliotheken"


def _telemetry() -> str:
    if os.environ.get("ORT_DISABLE_TELEMETRY") != "1":       # set by fogscout/__init__.py (CLAUDE.md)
        raise RuntimeError("ORT_DISABLE_TELEMETRY ist nicht 1")
    return ""


def _ocr(root: str) -> str:
    import numpy as np
    from .fullscan import TextDetector
    from .ocr import Recognizer
    from .textnorm import MAIN, MODEL_FILES
    sizes = []
    for model, name in MODEL_FILES.items():           # 1.49: every recognition model loads and fits its list
        rec = Recognizer(os.path.join(root, "models", name), threads=1)
        probs = rec.probs(np.full((48, 200, 3), 255, np.uint8))
        if probs.ndim != 2 or probs.shape[1] != len(rec.chars):
            raise ValueError(f"{model}: unerwartete Ausgabe {probs.shape}, {len(rec.chars)} Zeichen")
        sizes.append(len(rec.chars) if model == MAIN else f"{model} {len(rec.chars)}")
    TextDetector(os.path.join(root, "models", "ch_PP-OCRv4_det_infer.onnx"), threads=1)
    return f"{sizes[0]} Zeichen" + (" · " + ", ".join(sizes[1:]) if sizes[1:] else "")


def _ffmpeg() -> str:
    from .obsrec import ffmpeg_exe
    exe = ffmpeg_exe()
    if not exe:
        raise FileNotFoundError("ffmpeg von imageio-ffmpeg fehlt")
    r = subprocess.run([exe, "-hide_banner", "-version"], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg -version: Code {r.returncode}")
    return (r.stdout.decode("utf-8", "replace").splitlines() or [""])[0][:60]


def _qt() -> str:
    from .qt_app import application
    app = application()
    from PySide6.QtGui import QFontDatabase
    families = QFontDatabase.families()
    if not any("Fira" in f for f in families):              # qt_app loads FiraSans from fogscout/fonts
        raise FileNotFoundError("Schrift Fira Sans nicht geladen")
    return app.platformName()


def _launch() -> str:
    """1.33.3: what another program would get from the packaged program – Windows' DLL search, no bundle in PATH, no
    Qt folders of ours (OBS, started by Fog Scout, had loaded _internal\\msvcp140.dll and held it)."""
    from . import launch
    bundle = launch.bundle_dir()
    if not bundle:
        return "aus dem Quellcode"
    before = launch.dll_directory()
    with launch.clean_process():
        during = launch.dll_directory()
        env = dict(os.environ)
    left = [p for p in env.get("PATH", "").split(os.pathsep) if launch._inside(p, bundle)]
    qt = [k for k in launch.QT_VARS if k in env and launch._inside(env[k].split(os.pathsep)[0], bundle)]
    if during or left or qt:
        raise RuntimeError(f"DLL-Suche {during!r}, PATH {left}, Qt {qt}")
    if launch.dll_directory() != before:
        raise RuntimeError("DLL-Suche danach nicht zurückgesetzt")
    return "Bundle bei Fog Scout" if before else "ohne eigene DLL-Suche"


def _playback() -> str:
    """1.57.109: the player above the tiles (qt_media) – in the .exe Qt's Media Foundation plugin is there and Qt's
    FFmpeg plugin and libraries are not (installer/fogscout.spec UNUSED); a one-second test video made with the
    imageio-ffmpeg executable is played until its first picture, and none of Qt's FFmpeg DLLs got loaded. A PC
    without Media Foundation (Windows N without the Media Feature Pack) only notes it: the player falls back to
    ffmpeg."""
    import tempfile
    from . import launch, qt_media
    from .obsrec import ffmpeg_exe
    bundle = launch.bundle_dir()
    if bundle and sys.platform == "win32":
        plugins = os.path.join(bundle, "PySide6", "plugins", "multimedia")
        if not os.path.isfile(os.path.join(plugins, "windowsmediaplugin.dll")):
            raise FileNotFoundError("windowsmediaplugin.dll fehlt")
        extra = [n for n in ("ffmpegmediaplugin.dll",) if os.path.exists(os.path.join(plugins, n))]
        extra += [n for n in qt_media.QT_FFMPEG_DLLS if os.path.exists(os.path.join(bundle, "PySide6", n))]
        if extra:
            raise RuntimeError("Qt-FFmpeg im Bundle: " + ", ".join(extra))
    if qt_media.heap_bug():                     # 1.57.203: never played with this Qt – nor here
        return "über ffmpeg (Fehler in dieser Qt-Version)"
    if not qt_media.available():
        raise ImportError("QtMultimedia fehlt")
    folder = tempfile.mkdtemp(prefix="fogscout-play-")
    try:
        video = os.path.join(folder, "probe.mkv")
        subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                        "-i", "testsrc=duration=1:size=320x180:rate=30", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        video], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       timeout=60, check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        res = qt_media.probe(video)
    finally:
        import shutil
        shutil.rmtree(folder, ignore_errors=True)
    loaded = qt_media.qt_ffmpeg_loaded()
    if loaded:
        raise RuntimeError("Qt-FFmpeg geladen: " + ", ".join(loaded))
    if not res["ok"]:
        return f"Rückfall auf ffmpeg ({res['reason'][:60]})"
    return f"erstes Bild nach {res['first_ms']} ms"


PROBE_DLL = "fogscout-pathprobe.dll"


def _dll_search() -> str:
    """1.57.63 (SEC-62-2): a DLL that only a PATH folder holds is not loaded by bare name – checked with a copy of
    Windows' version.dll in a fresh folder put in front of PATH (the packaged program; from source Windows' own
    search stays)."""
    from . import launch
    if sys.platform != "win32" or not launch.bundle_dir():
        return "aus dem Quellcode"
    import ctypes
    import shutil
    import tempfile
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.LoadLibraryW.argtypes = [wintypes.LPCWSTR]
    k32.LoadLibraryW.restype = ctypes.c_void_p
    k32.FreeLibrary.argtypes = [ctypes.c_void_p]
    from .paths import system_dir
    system = os.path.join(system_dir(), "version.dll")        # from Windows, never from the environment
    folder = tempfile.mkdtemp(prefix="fogscout-probe-")
    old = os.environ.get("PATH", "")
    try:
        shutil.copyfile(system, os.path.join(folder, PROBE_DLL))
        os.environ["PATH"] = folder + os.pathsep + old
        handle = k32.LoadLibraryW(PROBE_DLL)
        if handle:
            k32.FreeLibrary(handle)
            raise RuntimeError("eine DLL aus PATH wurde geladen")
    finally:
        os.environ["PATH"] = old
        shutil.rmtree(folder, ignore_errors=True)
    return "ohne PATH"


def run(root: str, clock=None) -> dict:
    """1.35: ``clock`` (starttime.StartClock of __main__) – the result says how long the .exe took to reach Python
    and to import every module (the bulk of a real start's loading), so CI shows Windows numbers for every build."""
    import time
    from . import __version__
    from .paths import frozen
    c = Checks()
    c.run("Dateien", lambda: _files(root))
    c.run("Kartenbilder", lambda: _map_pictures(root))
    c.run("Bibliotheken", _libraries)
    t0 = time.perf_counter()
    c.run("Module", _modules)
    modules_ms = round((time.perf_counter() - t0) * 1000)
    c.run("Telemetrie aus", _telemetry)
    c.run("OCR", lambda: _ocr(root))
    c.run("ffmpeg", _ffmpeg)
    c.run("Qt", _qt)
    c.run("Abspielen", _playback)
    c.run("Programme starten", _launch)
    c.run("DLL-Suche", _dll_search)
    start = {"modules_ms": modules_ms}
    if clock is not None and clock.before is not None:
        start["python_ms"] = round(clock.before * 1000)
    return {"ok": not c.failed, "version": __version__, "frozen": frozen(), "root": root,
            "passed": c.passed, "failed": c.failed, "start": start}


def _masked(value):
    """The result as it is written: the home folder as "~" in every text of it (paths, what an error said)."""
    from .diagnose import home_masked
    if isinstance(value, dict):
        return {k: _masked(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_masked(v) for v in value]
    return home_masked(value) if isinstance(value, str) else value


def main(root: str, out: str, clock=None) -> int:
    """Write the result to ``out`` (a windowed .exe has no console); 0 = everything there."""
    try:
        res = run(root, clock)
    except Exception as e:                                  # the check itself broke: still a result file
        res = {"ok": False, "failed": [f"Selbsttest: {type(e).__name__}: {e}"], "passed": []}
    # V-002 (code review): the program runs as administrator and ``out`` lies in the user's data folder – a link or
    # a second hard link planted there was written through by open(); now a new temp file takes the name
    from . import fsops
    fsops.write_atomic(out, json.dumps(_masked(res), ensure_ascii=False, indent=1).encode("utf-8"))
    return 0 if res["ok"] else 1


# ---------------------------------------------------------------- 1.38.33 (project review F10): from the running program
CHILD_TIMEOUT_S = 180


def child_args(out: str, frozen: bool | None = None, python: str | None = None) -> list:
    """The command that runs this check as its own process (the running program must not import every module, open
    a second QApplication or bend its own environment for it): the .exe itself, or this Python with -E."""
    import sys
    from .paths import frozen as is_frozen
    exe = python or sys.executable
    if is_frozen() if frozen is None else frozen:
        return [exe, "--selftest", out]
    return [exe, "-E", "-m", "fogscout", "--selftest", out]


def run_child(root: str, out: str, timeout: float = CHILD_TIMEOUT_S, run=None) -> dict:
    """Run the check as a child process and read its result file; a broken or hung child is a failed result."""
    import subprocess
    from . import fsops
    run = run or subprocess.run
    folder = os.path.dirname(os.path.abspath(out))
    if fsops.linked_root(folder, 2):                       # V-002: never through a cache folder swapped for a link
        return {"ok": False, "failed": ["Selbsttest: Ergebnisordner ist ein Link"], "passed": []}
    try:
        fsops.delete_inside(folder, out)                   # the last run's result (a link there is left alone)
    except OSError:
        pass
    try:
        run(child_args(out), cwd=root, timeout=timeout, capture_output=True,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return {"ok": False, "failed": [f"Selbsttest: nach {timeout:.0f} s abgebrochen"], "passed": []}
    except OSError as e:
        return {"ok": False, "failed": [f"Selbsttest: {type(e).__name__}: {e}"], "passed": []}
    try:
        with open(out, encoding="utf-8") as fh:
            res = json.load(fh)
    except (OSError, ValueError) as e:
        return {"ok": False, "failed": [f"Selbsttest: kein Ergebnis ({type(e).__name__})"], "passed": []}
    return res if isinstance(res, dict) else {"ok": False, "failed": ["Selbsttest: Ergebnis unlesbar"], "passed": []}
