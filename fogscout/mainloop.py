"""The program's main loop (since 1.57: Qt's event loop – Tk is gone).

``MainLoop`` offers what the App and the overlays used from Tk's root: ``after(ms, fn)`` / ``after_cancel(job)``
timers, the clipboard, the system beep and the screen size. Timers run on the main thread; an exception in one
goes to ``on_error`` instead of ending the program. On Windows Qt's loop also dispatches the messages of the
program's own Win32 windows (overlay, system values), as Tcl's did before.
"""
from __future__ import annotations

import collections
import sys
import time
import traceback

from PySide6.QtCore import QTimer
from PySide6.QtGui import QGuiApplication

IS_WIN = sys.platform == "win32"
SLOW_MS = 30                # a timer callback this long, or this late, is noted for the diagnosis (window lag)
SLOW_KEPT = 40
WORST_KEPT = 10            # 1.8.69: the longest since the start – in a match the tick's 30–48 ms push out the rest


def _name(fn) -> str:
    """Readable name of a callback: "App._tick_overlay", lambdas by where they were written."""
    name = getattr(fn, "__qualname__", None) or type(fn).__name__
    if name.endswith("<lambda>"):
        code = getattr(fn, "__code__", None)
        if code is not None:
            name += f" ({code.co_filename.rsplit('/', 1)[-1].rsplit(chr(92), 1)[-1]}:{code.co_firstlineno})"
    return name


class MainLoop:
    def __init__(self, qapp, on_error=None):
        self.qapp = qapp
        self.on_error = on_error
        self._jobs = set()                  # running single-shot timers (a QTimer without a reference is lost)
        # (time, what, took ms, late ms) of slow or late callbacks – "Diagnose kopieren" shows them
        self.slow = collections.deque(maxlen=SLOW_KEPT)
        self.worst = []                     # the WORST_KEPT longest of them since the start, longest first
        self.clock = time.perf_counter      # 1.13.1: the clock the lag measurement reads – tests feed their own

    def after(self, ms, fn):
        t = QTimer()
        t.setSingleShot(True)
        due = self.clock() + max(0, int(ms)) / 1000
        t.timeout.connect(lambda: self._fire(t, fn, due))
        self._jobs.add(t)
        t.start(max(0, int(ms)))
        return t

    @staticmethod
    def _release(t):
        """1.16.1 (audit, measured): the lambda above holds the timer and the timer's connection holds the lambda –
        a cycle through Qt that Python's collector never sees, so every ``after`` left one QTimer behind (24 per
        second at the 50-ms poll and the 250-ms tick ≈ 2.9 KB each ≈ 250 MB per hour of running). Breaking the
        connection frees both; deleteLater lets Qt drop the object in the loop."""
        if t is None:
            return
        try:
            t.timeout.disconnect()
        except (RuntimeError, TypeError):           # already gone, or never connected
            pass
        try:
            t.deleteLater()
        except RuntimeError:
            pass

    def note(self, what: str, took_ms: float, late_ms: float = 0.0):
        """Remember something that held up the window (also used for the App's events)."""
        if took_ms >= SLOW_MS or late_ms >= 2 * SLOW_MS:
            entry = (time.time(), what, took_ms, late_ms)
            self.slow.append(entry)
            self.worst.append(entry)
            self.worst.sort(key=lambda e: -max(e[2], e[3]))
            del self.worst[WORST_KEPT:]

    def after_cancel(self, job):
        if job is not None:
            try:
                job.stop()
            except RuntimeError:                    # the Qt object is gone already
                pass
            self._jobs.discard(job)
            self._release(job)

    def _fire(self, t, fn, due=None):
        self._jobs.discard(t)
        self._release(t)
        start = self.clock()
        try:
            fn()
        except Exception:
            if self.on_error is not None:
                self.on_error(traceback.format_exc())
            else:
                traceback.print_exc()
        late = (start - due) * 1000 if due is not None else 0.0      # the loop was busy elsewhere (paint, Qt …)
        self.note(_name(fn), (self.clock() - start) * 1000, late)

    def clipboard_set(self, text: str):
        QGuiApplication.clipboard().setText(text)

    def clipboard_files(self, paths):
        """1.8.60: files onto the clipboard (qt_common.copy_files)."""
        from .qt_common import copy_files
        copy_files(paths)

    def bell(self):
        if IS_WIN:
            try:
                import winsound
                winsound.MessageBeep()
                return
            except Exception:
                pass
        from PySide6.QtWidgets import QApplication
        QApplication.beep()

    def screen_size(self) -> tuple[int, int]:
        """Primary screen in physical pixels (the program is DPI aware on Windows: window rectangles are too)."""
        if IS_WIN:
            try:
                import ctypes
                u = ctypes.windll.user32
                return int(u.GetSystemMetrics(0)), int(u.GetSystemMetrics(1))
            except Exception:
                pass
        s = QGuiApplication.primaryScreen()
        if s is None:
            return 1920, 1080
        g = s.geometry()
        return round(g.width() * s.devicePixelRatio()), round(g.height() * s.devicePixelRatio())

    def mainloop(self):
        return self.qapp.exec()

    def quit(self):
        """End the loop now. Not QApplication.quit(): in Qt 6 that first asks every window to close, and the control
        window refuses (its X means "quit through the App") – the loop would never end."""
        for t in list(self._jobs):
            t.stop()
        self._jobs.clear()
        self.qapp.exit(0)
