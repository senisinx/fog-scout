"""The compact clip editor beside the recordings and clips tables and what every editor shares (1.5.1, user's
wish: cut rounds "wie in Medal"): a preview picture (PreviewView, the canvas of the picture editor too), the strip
with thumbnails (Timeline), playback (frames streamed by ffmpeg, the sound by Windows from a WAV of the same
stretch), the F8 marks, "Clip speichern" (stream copy or frame exact, see clipedit.cut) into the folder "Clips"
next to the recordings. 1.16: the big editor is qt_editor.EditorWindow (timeline with tracks, library, inspector);
ClipBase here holds the machinery both use.

All ffmpeg work runs in threads (clipedit); results come back over the bridge (_Bridge). The compact window is a
plain QWidget the App puts beside the tables (app_recordings._rec_preview_build)."""
from __future__ import annotations

import contextlib
import errno
import logging
import math
import os
import subprocess
import threading
from collections import OrderedDict
from dataclasses import replace
from typing import NamedTuple
import time

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, QSignalBlocker, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QImage, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit,
                               QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSlider, QToolTip, QVBoxLayout, QWidget)

from . import annotate, clipedit, encoders, filekey, fsops, imageedit, keptboxes, launch, moments, obsrec, qt_media, qt_theme
from .diagnose import Told, home_masked
from .editorparts import SourceBox
from .i18n import N_, _
from .qt_common import Bridge, Channel, Menu, TitleRow, _label, copy_files, drop_sign, guard_wheel, steady_text
from .qt_layouts import FlowRow
from .qt_share import ONE_TRACK

log = logging.getLogger("fogscout")

CENSOR_SIGNS = {"pixel": "pixels", "blur": "blur", "black": "solid", "retouch": "brush"}
SOURCE_SIGNS = {"pc": "volume", "dbd": "gamepad", "discord": "headphones", "mic": "mic", "other": "desktop"}
CENSOR_LABELS = {"pixel": N_("Verpixelt"), "blur": N_("Verwischt"), "black": N_("Schwarz"),
                 "retouch": N_("Retusche (aus der Umgebung übermalt)")}   # 1.7.2, retouch 1.7.3
MARK_BEFORE_S, MARK_AFTER_S = 20.0, 10.0          # a clip around an F8 mark (on opening, „Clip um Marke“)
PLAYER_PREVIEW_H = 320                           # 1.57.93: picture height of the player above the clip tiles
COMPACT_PREVIEW_H = 360                          # 1.8.8: picture height of the preview beside the recordings
CELLS_H = 1440                                    # FSC-0126: the picture height the preview counts a box's blocks for
MIX_MAX = 150                                    # 1.8.6: a source may be raised to 150 %
SOURCE_LABELS = {"pc": N_("PC-Ton"), "dbd": N_("Spiel"), "discord": N_("Discord"), "mic": N_("Mikrofon"), "other": N_("Hintergrund")}
SOURCE_TIPS = {"dbd": N_("Nur der Ton von Dead by Daylight – OBS-Spur 2."),
               "discord": N_("Discord-Sprachchat – OBS-Spur 3. Aus = der Clip hat keinen Discord-Ton."),
               "mic": N_("Dein Mikrofon – OBS-Spur 4 (nur, wenn es in OBS aufgenommen wird)."),
               "other": N_("Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) – OBS-Spur 5. Der "
                           "Desktop-Ton von Windows enthält auch DBD und Discord und liegt nur auf Spur 1.")}
# FSC-0099: … of a recording made without OBS
OWN_TIPS = {"pc": N_("Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme."),
            "dbd": N_("Nur der Ton von Dead by Daylight."),
            "other": N_("Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere "
                        "Sprachprogramme."),
            "discord": N_("Discord-Sprachchat. Aus = der Clip hat keinen Discord-Ton."),
            "mic": N_("Dein Mikrofon. Aus = der Clip hat keinen Ton vom Mikrofon.")}
# FSC-0092: why a slider is locked, and what a playback without its sound says
LEVEL_LEGACY = N_("Discord hat hier keine eigene Tonspur: Es geht nur an oder aus.")
LEVEL_WHOLE = N_("Das Spiel hat hier keine eigene Tonspur: Solange es an ist, gilt seine Lautstärke für den ganzen Ton.")
SILENT_PREVIEW = N_("Der Ton lässt sich hier nicht abspielen. Das Bild läuft weiter, der Export ist davon nicht betroffen.")
SLOW_PREVIEW = N_("Zu langsam für Echtzeit: Das Bild läuft langsamer und ohne Ton weiter, der Export ist davon nicht betroffen.")
ABSENT_TIPS = {"other": N_("In OBS gab es bei dieser Aufnahme keine Hintergrund-Quelle. Für Spotify, Browser & Co. "
                           "in OBS je Programm eine Anwendungs-Audioaufnahme anlegen – das Programm legt sie auf "
                           "Spur 5."),
               "dbd": N_("Diese Tonquelle war bei der Aufnahme unter Einstellungen → Aufnahmen "
                         "ausgeschaltet.")}
# 1.12.2: short names in the box (the long ones were cut off beside the recordings table), the long ones as tips
MODE_LABELS = {"copy": N_("Schnell (ohne Neukodieren)"), "exact": N_("Genau (neu kodiert)"),
               "discord": N_("Für Discord (Zielgrösse)"), "gif": N_("GIF (ohne Ton)"),
               "shorts": N_("Short / TikTok (9:16)")}                                     # 1.20
MODE_TIPS = {"copy": N_("Schnell (die ganze Aufnahme ohne Neukodieren, Gekürztes wird genau geschnitten)"),
             "exact": N_("Genau (Bild neu kodiert, dauert etwas)"),
             "discord": N_("Für Discord (passt unter die Zielgrösse)"),
             "gif": N_("GIF (ohne Ton, für Chats)"),                                    # 1.12
             "shorts": N_("Hochformat 1080×1920 für YouTube Shorts und TikTok, höchstens 3 min")}      # 1.20
PURPOSE_LABELS = {"discord": "Discord, 10 MB", "nitro": "Discord Nitro, 500 MB", "youtube": "YouTube", "short": "Short",   # FSC-0080
                  "fast": MODE_LABELS["copy"], "exact": MODE_LABELS["exact"],
                  "discord25": "Discord, 25 MB", "discord50": "Discord, 50 MB", "gif": MODE_LABELS["gif"]}
HEIGHT_LABELS = {0: N_("Wie aufgenommen"), 1440: "1440p", 1080: "1080p", 720: "720p"}   # 1.15: export height
SPEED_LABELS = {0.25: "×0.25", 0.5: "×0.5", 0.75: "×0.75", 1.0: N_("normal"), 1.5: "×1.5", 2.0: "×2", 4.0: "×4"}
CONTENT_LABEL = N_("Ohne schwarze Ränder")      # 1.12.6: crop to the game part, offered when the recording has borders
CROP_LABELS = {"none": N_("Kein Ausschnitt"), "free": N_("Frei"), "16:9": "16:9", "9:16": N_("9:16 (Hochformat)"),
               "1:1": "1:1", "4:5": "4:5"}
DRAW_TOOLS = (("arrow", N_("Pfeil")), ("line", N_("Linie")), ("rect", N_("Rahmen")), ("ellipse", N_("Kreis")),
              ("free", N_("Freihand")), ("text", N_("Text")))
SIZE_LABELS = (N_("Dünn"), N_("Mittel"), N_("Dick"), N_("Sehr dick"))
SHOW_FOR = ((None, N_("Immer")), (1.0, N_("1 s ab Abspielkopf")), (3.0, N_("3 s ab Abspielkopf")),
            (5.0, N_("5 s ab Abspielkopf")), (10.0, N_("10 s ab Abspielkopf")))
KEY_HINT = N_("Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg 1 Bild · I/O Start/Ende · A Abschnitt · M Marke · "
              "Pos1/Ende Anfang/Schluss · Entf Kasten/Zeichnung weg · Esc schliessen")
STEP_SMALL, STEP_BIG = 1.0, 5.0
LOAD_TIMEOUT_MS = 30000           # 1.8.3: the loading screen gives up after this and frees the window
PREVIEW_MIN = (640, 360)
VIEWER_BG = "#0e0f11"             # 1.16: the editor's viewer around the picture (dark whatever the theme, like players)
PUMP_MS = 15                      # 1.8.66: how often the window takes what its threads produced
CLOSED_PUMP_MS = 200              # how often the saves of closed editors are looked after (_drain_closed)
SAVE_TIMEOUT_S = 3600             # one ffmpeg run of a save at least this long (1.50.6: clipedit.export_timeout)
STOP_WAIT_S = 2.0                 # quitting waits this long for the stopped saves to tidy up (within QUIT_WATCHDOG_S)


def has_output() -> bool:
    """FSC-0092: Windows has something to play sound on. Where that cannot be asked: yes."""
    try:
        import ctypes
        return ctypes.windll.winmm.waveOutGetNumDevs() > 0
    except (AttributeError, OSError):
        return True


def _qimage(img) -> QImage:
    """PIL RGB -> QImage (copied: the PIL buffer may go)."""
    img = img.convert("RGB")
    w, h = img.size
    return QImage(img.tobytes(), w, h, w * 3, QImage.Format_RGB888).copy()


_Channel = Channel                # 1.38.3: moved to qt_common (the image editor uses it too)


class Choice(QComboBox):
    """A choice box whose open list is as wide as its longest entry (FSC-0080: the box itself may be narrower)."""

    def showPopup(self):
        view = self.view()
        view.ensurePolished()
        view.setMinimumWidth(view.sizeHintForColumn(0) + 2 * view.frameWidth() + view.verticalScrollBar().sizeHint().width())
        super().showPopup()


class _Bridge(Bridge):
    """What the worker threads hand to the window. 1.8.66 (user: "das Programm crasht ab und zu, wenn ich Videos
    öffne"): this was a QObject whose signals the threads emitted – a window closed (another recording picked in
    the preview, the editor shut) while a thread still sent a frame, the strip or the levels raised "Signal source
    has been deleted", and when the deletion fell into the emit itself the whole program went down. Now the threads
    touch no Qt object at all: they append to a plain locked queue, the window's QTimer (dies with it) drains it."""
    NAMES = ("frame",        # scrub picture (t, PIL)
             "played",       # playback picture (t, PIL)
             "thumb",        # strip picture (index, PIL)
             "ended",        # the player that ended
             "saved",        # ok, path, why
             "sound",        # wav path (or None) ready for a playback from t
             "chunk",        # 1.55.8: a further piece of the playback's sound ready (wav or None, round, index)
             "strip_done",   # 1.8.3: the thumbnail thread is through (all it could get)
             "still",        # 1.8.10: a still picture saved (ok, path)
             "levels",       # 1.8.18: {track index: loudest moment in dB}
             "content",      # 1.12.6: the game part of a recording with black borders (x, y, w, h)
             "encoders",     # 1.15: {ffmpeg encoder: works} once the self-tests are through
             "wave",         # 1.16: the loudness along the recording (clipedit.waveform) for the audio track
             "project",      # 1.18.1: the recording's identity and the project files found (editorproject)
             "hash",         # 1.18.1: the full SHA-256 of the recording (filehash.Hasher: done/progress/…)
             "music",        # 1.21: a file for the own audio track measured (path, output second or None, seconds)
             "montage",      # 1.22: a montage's recordings (kind, …): added, opened, thumb, wave, hash
             "claude",       # 1.27: Claude's answer to a wish in the editor (editorclaude)
             "moments",      # 1.39.2: the dark pictures at the start/end looked at (editormoments)
             "textfind",     # 1.41.1: text boxes found on the still at the playhead (textfind) or why not
             "save_progress",  # FSC-0080: how far the running export is (path, percent)
             "silent",       # FSC-0092: the sound of the playback (its round) could not be made
             "save_turn",    # 1.42.2: a queued export's turn came (path) – ffmpeg starts now
             "save_again",   # FSC-0085: the graphics card gave up on this export (path) – the CPU begins anew
             "library")      # CR-011: the names of the recordings with a project file (qt_editor, read in a thread)
    LATEST = ("frame", "played", "save_progress")      # only the newest of a batch is drawn

    def of_kind(self, name, args):
        return (name, args[0]) if name == "played" else name        # FSC-0068: a late picture of the player before: not for this one's
    AFTER_CLOSE = ("saved", "still")  # a save that ends after the window closed still reaches the clips list
    LABEL = "Clip-Editor"


class _SaveJob:
    """A clip or still being saved in a thread. It outlives the window that started it: a compact editor beside
    the tables is deleted when another row is picked, its pump with it – the result then comes through
    ``_drain_closed`` and still reaches the log and the clips list (else: no index entry, no automatic upload, a GIF
    the program never listed). ``run`` is clipedit's ``run`` with ffmpeg as a child ``stop`` can end: quitting must
    not leave ffmpeg writing on its own (half file, temp folder of the drawings) – clipedit removes both when the
    run fails."""

    def __init__(self, win, out: str):
        self.win, self.out = win, out
        self.thread = None
        self.stopped = False
        self.timeout = SAVE_TIMEOUT_S                     # 1.50.6: longer for a long result (clipedit.export_timeout)
        self._at = ""                                     # FSC-0087: clip_place(out) right before it is written
        self._meant = filekey.clip_place(out) if os.path.isabs(out) else ""      # FSC-0133: … and when it was asked for
        self.hid = False                                  # FSC-0131: it hides every place of a name itself (_name_places)
        self.copies = False                               # FSC-0080: its file goes onto the clipboard once it is there
        self.seconds, self.on_progress = 0.0, None        # … (percent) of a result this long, called from a thread
        self.gave_up = False                              # FSC-0085: the last run ended for its graphics-card encoder …
        self.card_why, self.by_cpu = "", False            # … with these words; the window knows that the CPU does it now
        self._proc = None
        self._lock = threading.Lock()

    def begins(self):
        """FSC-0087: the file is written now (its thread says so, and ``done`` when it has its name)."""
        self._at = filekey.clip_place(self.out)
        if self._meant and self._at != self._meant:      # another drive has that letter by now
            raise OSError(errno.ENODEV, _("Clip-Laufwerk nicht angeschlossen."))

    def done(self):
        self.win.saved_key[self.out] = filekey.of_clip(self.out, self._at)

    def _read_progress(self, out):
        """FSC-0080: what ffmpeg's ``-progress`` writes, as percent of the result."""
        last = None
        with out:
            for line in out:
                key, _sep, value = line.decode("ascii", "replace").strip().partition("=")
                if key == "out_time_us" and value.isdigit():               # "N/A" before the first picture
                    now = min(99, int(int(value) / 1e4 / self.seconds))
                    if now != last:
                        last = now
                        self.on_progress(now)

    def run(self, args):
        self.gave_up = False
        told = self.on_progress is not None and self.seconds > 0
        if told:
            args = [args[0], "-progress", "pipe:1", "-nostats", *args[1:]]
        with self._lock:
            if self.stopped:
                return 1, b""
            self._proc = proc = subprocess.Popen(args, stdin=subprocess.DEVNULL,
                                                 stdout=subprocess.PIPE if told else subprocess.DEVNULL, stderr=subprocess.PIPE,
                                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        reader = None
        if told:                                        # read over there, communicate() has the rest
            out, proc.stdout = proc.stdout, None
            reader = threading.Thread(target=self._read_progress, args=(out,), name="clip-progress", daemon=True)
            reader.start()
        try:
            _out, err = proc.communicate(timeout=self.timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            raise                                       # clipedit reports it like its own timeout
        self.gave_up = encoders.gave_up(args, proc.returncode, (err or b"").decode("utf-8", "replace"))
        if reader is not None and self.gave_up:
            reader.join(2)                              # none of its percents after the second try began
        return proc.returncode, err or b""

    def run_out(self, args):
        """CR-018: like ``run`` for a command whose stdout is the result (a still: clipedit.frame_at) – stoppable
        by ``stop``; the bytes, or None when stopped, failed or too slow."""
        with self._lock:
            if self.stopped:
                return None
            try:
                self._proc = proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                                     stderr=subprocess.DEVNULL,
                                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except OSError:
                return None
        try:
            out, _err = proc.communicate(timeout=min(self.timeout, 30))
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.communicate()
            return None
        return out if proc.returncode == 0 else None

    def stop(self):
        with self._lock:
            self.stopped = True
            proc = self._proc
        if proc is not None and proc.poll() is None:
            try:
                proc.kill()
            except OSError:
                pass


class _ExportQueue:
    """1.42.2 (editor package E4): the exports of all editors one after another, in the order they were asked for –
    a click while one runs queues instead of waiting for the button; two ffmpeg encodes side by side only shared the
    cores. A stopped job leaves at once (``enter`` looks at ``stopped`` while it waits)."""

    def __init__(self):
        self._cond = threading.Condition()
        self._order = []

    def join(self, job) -> int:
        """In line; how many are before it."""
        with self._cond:
            self._order.append(job)
            return len(self._order) - 1

    def enter(self, job, wait: float = 0.5):
        """Blocks until ``job`` is first in line (or stopped)."""
        with self._cond:
            while self._order and self._order[0] is not job and not job.stopped:
                self._cond.wait(wait)

    def leave(self, job):
        with self._cond:
            if job in self._order:
                self._order.remove(job)
            self._cond.notify_all()

    def ahead(self, job) -> int:
        with self._cond:
            return self._order.index(job) if job in self._order else -1


EXPORTS = _ExportQueue()
REPLACED = "replaced"             # why an export did not begin: what the user said yes to is no longer so (_save_check)
_SAVES = []                       # the _SaveJob of every editor still running or not yet handed over (GUI thread)
_closed_pumping = False


def running_saves() -> list:
    """The files the clip editors are still writing (the App holds back an update restart meanwhile)."""
    return [job.out for job in list(_SAVES)]         # (FSC-0133: asked by the recorder's thread, too)


def saving_sources() -> set:
    """1.57.174 (audit): the recordings the running and waiting exports read – their editor may be closed already, and
    the cleanup deleted the recording before its export's turn came."""
    out = set()
    for job in _SAVES:
        out.update(p for p in [getattr(job.win, "path", None), *(getattr(job.win, "sources", None) or ())]
                   if isinstance(p, str) and p)
    return out


def stop_saves(wait: float = STOP_WAIT_S) -> list:
    """The program quits: every running save is stopped (ffmpeg ended; clipedit removes the half file and its temp
    folder), its thread gets up to ``wait`` s in all, then each result goes to its editor – a save that was done
    anyway still reaches the clips list. Returns the files of the saves stopped."""
    jobs = list(_SAVES)
    for job in jobs:
        job.stop()
    deadline = time.monotonic() + wait
    for job in jobs:
        if job.thread is not None:
            job.thread.join(max(0.0, deadline - time.monotonic()))
    wins = []
    for job in jobs:
        if all(w is not job.win for w in wins):
            wins.append(job.win)
    for w in wins:
        w._drain()
    return [job.out for job in jobs]


def _forget_save(win, out):
    """The result of ``win``'s save of ``out`` was handled: off the list (the job, or None)."""
    for job in _SAVES:
        if job.win is win and job.out == out:
            _SAVES.remove(job)
            return job
    return None


def _watch_closed():
    global _closed_pumping
    if not _closed_pumping:
        _closed_pumping = True
        QTimer.singleShot(CLOSED_PUMP_MS, _drain_closed)


def _drain_closed():
    """The results of editors closed while saving (their own pump may be gone with them); again while any runs."""
    global _closed_pumping
    wins = []
    for job in _SAVES:
        if job.win._closed and all(w is not job.win for w in wins):
            wins.append(job.win)
    for w in wins:
        w._drain()
    if any(job.win._closed for job in _SAVES):
        QTimer.singleShot(CLOSED_PUMP_MS, _drain_closed)
    else:
        _closed_pumping = False


class Timeline(QWidget):
    """Thumbnail strip with the start/end range, the playhead and the marks. Drag the handles or the playhead,
    click to seek, wheel = ±1 s (Ctrl: ±0.1 s)."""
    HANDLE = 7
    TOP = 12
    SIGN_W = 16                           # FSC-0080: px of a sign, or of the number that stands for several
    SIGN_H = 18                           # … of their row above the strip
    SIGNS_TOLD = 12                       # … lines in the tooltip of a number
    marked = Signal(float, float)         # … a sign was clicked: the seconds of its first and last event
    changed = Signal()                    # start/end moved
    seek = Signal(float)                  # the user wants this moment
    picked = Signal(str, float)           # 1.8.10: a line of the right-click menu, at that moment

    def __init__(self, dark=True):
        super().__init__()
        self.duration = 1.0
        self.pos = 0.0
        self.start, self.end = 0.0, 1.0
        self.marks, self.game = [], []    # … game: [(second, kind, row)] (moments.load_game)
        self.below = 0                    # FSC-0111: px of their row under the strip, 0 = it is above it
        self.parts = []                   # 1.12: [(start, end)] of the parts kept – bands above the strip
        self.thumbs = {}
        self.n_thumbs = clipedit.THUMBS
        self.view = None                  # 1.12.6: the game part of each picture (x, y, w, h), None = all of it
        self.dark = dark
        self._drag = None                 # "start" / "end" / "pos"
        self._before = None               # … and (start, end, pos) at the press
        self.setMinimumHeight(clipedit.THUMB_H + self.TOP + 4)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)

    # ---- data
    def set_duration(self, d: float):
        self.duration = max(0.1, float(d))
        self.end = min(self.end, self.duration) if self.end > 0 else self.duration
        self.update()

    def set_signs(self, marks, game):
        """FSC-0080: the F8 marks and what the game showed, a row above the strip while there are any."""
        self.marks, self.game = list(marks), list(game)
        if self.below:
            return self.update()
        self.TOP = self.SIGN_H + 5 if self.marks or self.game else type(self).TOP
        self.setMinimumHeight(clipedit.THUMB_H + self.TOP + 4)
        self.update()

    def set_signs_below(self):
        """FSC-0111: their row is under the strip, and there without any too: another round is not another height."""
        self.below = self.SIGN_H
        self.setMinimumHeight(clipedit.THUMB_H + self.TOP + 4 + self.below)

    def signs(self) -> list:
        """[(x, [(second, kind, row)])] from left to right; kind "mark" = an F8 mark. Those that would touch are one."""
        out = []
        for hit in sorted([(m, "mark", 0) for m in self.marks] + self.game):
            if not 0 <= hit[0] <= self.duration:
                continue
            if out and self._x(hit[0]) - out[-1][0] < self.SIGN_W:
                group = out[-1][1] + [hit]
                out[-1] = ((self._x(group[0][0]) + self._x(hit[0])) / 2, group)
            else:
                out.append((self._x(hit[0]), [hit]))
        return out

    def sign_at(self, x: float, y: float):
        """The events of the sign under (x, y), or None."""
        y -= self._sign_top()
        near = [(abs(at - x), hits) for at, hits in self.signs() if abs(at - x) <= self.SIGN_W / 2] if 0 <= y < self.SIGN_H else []
        return min(near, key=lambda n: n[0])[1] if near else None

    def event(self, e):
        if e.type() == QEvent.ToolTip:
            hits = self.sign_at(e.pos().x(), e.pos().y())
            if hits:
                from .qt_timeline import game_words
                lines = [game_words(h) for h in hits[:self.SIGNS_TOLD]]
                if len(hits) > self.SIGNS_TOLD:
                    lines.append(_("+ {n} weitere", n=len(hits) - self.SIGNS_TOLD))
                QToolTip.showText(e.globalPos(), "\n".join(lines), self)
            else:
                QToolTip.hideText()
            return True
        return super().event(e)

    def set_range(self, start: float, end: float):
        start = min(max(0.0, start), self.duration)
        end = min(max(start + 0.1, end), self.duration)
        if (start, end) != (self.start, self.end):
            self.start, self.end = start, end
            self.update()
            self.changed.emit()

    def set_position(self, t: float):
        self.pos = min(max(0.0, t), self.duration)
        self.update()

    def set_thumb(self, i: int, img):
        self.thumbs[i] = _qimage(img)
        self.update()

    def set_view(self, box):
        self.view = tuple(box) if box else None
        self.update()

    def tiles(self) -> list:
        """1.12.6: [(target rect, thumbnail index)] along the strip – pictures side by side in their own shape (the
        game part, ``view``), each the thumbnail nearest its middle; the last one cut at the end. They were squeezed
        into THUMBS equal cells: in the narrower left column of the big editor a 21:9 round became slivers."""
        img = next(iter(self.thumbs.values()), None)
        r = self._strip()
        if img is None or r.width() < 2 or r.height() < 2:
            return []
        _x, _y, vw, vh = self.view or (0.0, 0.0, 1.0, 1.0)
        step = max(8.0, r.height() * img.width() * vw / max(1.0, img.height() * vh))
        n = max(1, self.n_thumbs)
        out, x = [], r.left()
        while x < r.right() - 0.5:
            mid = (x + step / 2 - r.left()) / r.width()
            out.append((QRectF(x, r.top(), min(step, r.right() - x), r.height()), min(n - 1, max(0, int(mid * n)))))
            x += step
        return out

    # ---- geometry
    def _strip(self) -> QRectF:
        return QRectF(self.HANDLE, self.TOP, self.width() - 2 * self.HANDLE, self.height() - self.TOP - 2 - self.below)

    def _sign_top(self) -> int:
        return self.height() - self.below if self.below else 0

    def _x(self, t: float) -> float:
        r = self._strip()
        return r.left() + r.width() * (t / self.duration)

    def _t(self, x: float) -> float:
        r = self._strip()
        return min(max(0.0, (x - r.left()) / max(1.0, r.width()) * self.duration), self.duration)

    # ---- drawing
    def paintEvent(self, e):
        c = qt_theme.colours(self.dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self._strip()
        p.fillRect(r, QColor(c["field"]))
        vx, vy, vw, vh = self.view or (0.0, 0.0, 1.0, 1.0)
        gap = QColor(c["field"])
        for target, i in self.tiles():
            img = self.thumbs.get(i)
            if img is None:
                continue
            sw, sh = img.width() * vw, img.height() * vh          # the game part, the last tile its left share
            full = r.height() * sw / max(1.0, sh)
            p.drawImage(target, img, QRectF(img.width() * vx, img.height() * vy, sw * target.width() / full, sh))
            p.fillRect(QRectF(target.right() - 1, r.top(), 1, r.height()), gap)
        shade = QColor(0, 0, 0, 150)
        p.fillRect(QRectF(r.left(), r.top(), self._x(self.start) - r.left(), r.height()), shade)
        p.fillRect(QRectF(self._x(self.end), r.top(), r.right() - self._x(self.end), r.height()), shade)
        accent = QColor(c["accent"])
        band = QColor(accent)
        band.setAlpha(150)
        for a, b in self.parts:                               # 1.12: the parts kept, a band each at the top
            p.fillRect(QRectF(self._x(a), r.top() - 5, max(2.0, self._x(b) - self._x(a)), 4), band)
        self._paint_signs(p, c)
        p.setPen(QPen(accent, 2))
        p.setBrush(accent)
        for t in (self.start, self.end):                      # handles
            x = self._x(t)
            p.drawRoundedRect(QRectF(x - self.HANDLE / 2, r.top() - 2, self.HANDLE, r.height() + 4), 2, 2)
        p.setPen(QPen(accent, 2))
        p.drawLine(self._x(self.start), r.top(), self._x(self.end), r.top())
        p.drawLine(self._x(self.start), r.bottom(), self._x(self.end), r.bottom())
        p.setPen(QPen(QColor("#ffffff"), 2))                  # playhead
        x = self._x(self.pos)
        p.drawLine(x, r.top() - 4, x, r.bottom() + 2)
        p.end()

    def _paint_signs(self, p, c):
        """FSC-0080: the shapes and colours of the big editor's ruler; a number for those too close to each other."""
        from .qt_timeline import paint_game, paint_mark
        middle, font = self._sign_top() + self.SIGN_H / 2, QFont(self.font())
        font.setPixelSize(10)
        font.setBold(True)
        for x, hits in self.signs():
            if len(hits) > 1:
                p.setPen(QPen(QColor(c["dim"]), 1))
                p.setBrush(QColor(c["panel"]))
                box = QRectF(x - self.SIGN_W / 2 + 0.5, middle - 7, self.SIGN_W - 1, 14)
                p.drawRoundedRect(box, 4, 4)
                p.setPen(QColor(c["fg"]))
                p.setFont(font)
                p.drawText(box, Qt.AlignCenter, str(len(hits)) if len(hits) < 100 else "+")
            elif hits[0][1] == "mark":
                paint_mark(p, c, x, middle - 3.5)
            else:
                paint_game(p, c, x, hits[0][1], middle)

    # ---- mouse
    def _hit(self, x: float):
        for name, t in (("start", self.start), ("end", self.end)):
            if abs(self._x(t) - x) <= self.HANDLE:
                return name
        return "pos"

    def contextMenuEvent(self, e):
        """1.8.10: right click on the strip: the clip starts/ends here, the playhead here, a still picture."""
        if self.duration <= 0:
            return
        t = self._t(e.pos().x())
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        for ident, label in (("seek", _("Abspielkopf hierher")), ("start", _("Clip beginnt hier")),
                             ("end", _("Clip endet hier")), (None, None), ("still", _("Standbild hier speichern"))):
            if ident is None:
                menu.addSeparator()
                continue
            menu.addAction(f"{label}  ({clipedit.fmt_pos(t)})").triggered.connect(
                lambda _c=False, i=ident: self.picked.emit(i, t))
        self._menu = menu
        menu.popup(e.globalPos())

    def mousePressEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        hits = self.sign_at(e.position().x(), e.position().y())
        if hits:                                              # FSC-0080: a handle may be right under it
            self.marked.emit(hits[0][0], hits[-1][0])
            return
        self._drag, self._before = self._hit(e.position().x()), (self.start, self.end, self.pos)
        self.mouseMoveEvent(e)

    def cancel_gesture(self) -> bool:
        """FSC-0080 (Esc): the drag under way ends, all is where it was at the press; False when there was none."""
        if self._drag is None:
            return False
        self._drag = None
        start, end, pos = self._before
        self.set_range(start, end)
        self.seek.emit(pos)
        return True

    def mouseMoveEvent(self, e):
        if self._drag is None:
            return
        t = self._t(e.position().x())
        if self._drag == "start":
            self.set_range(min(t, self.end - 0.1), self.end)
            self.seek.emit(self.start)
        elif self._drag == "end":
            self.set_range(self.start, max(t, self.start + 0.1))
            self.seek.emit(self.end)
        else:
            self.set_position(t)
            self.seek.emit(t)

    def mouseReleaseEvent(self, e):
        self._drag = None

    def wheelEvent(self, e):
        step = 0.1 if e.modifiers() & Qt.ControlModifier else STEP_SMALL
        d = e.angleDelta().y()
        if d:
            t = self.pos + (step if d > 0 else -step)
            self.set_position(t)
            self.seek.emit(self.pos)
        e.accept()


class Shown(NamedTuple):
    """FSC-0045: what a picture for the preview is of – said when it is asked for, and it comes with the picture. The playhead
    and the tools may be elsewhere by the time it is there."""
    t: float | None             # the second of the recording; None = a picture before the one asked for, how far is not known
    src: int = 0                # which one of a montage
    seen: tuple | None = None   # the part (x, y, w, h) of its picture a zoom leaves, None = all of it
    short: bool = False         # composed for a short: no place on it is one of the recording
    still: float = 0.0          # a clip that holds one picture: the pictures a second of its recording (still_hides)
    head: float | None = None   # the player's picture: the playhead's second then (beside ``t``, see the editor's _box_now)
    no: int = 0                 # the wish it answers (_scrub counts them), 0 = none: a player's
    fit: tuple | None = None    # where the recording's picture lies in it, black around that (a montage), None = everywhere


class PreviewView(QWidget):
    """1.7.2: the picture, letterboxed on a dark rounded area, with the censor boxes drawn over it the way the
    saved clip will look (pixel blocks / blur / black). With the tool on (``editing``) a drag on free picture
    draws a new box, a drag inside a box moves it, its bottom-right corner resizes it, a click picks it."""
    _selected = None
    boxes_changed = Signal()
    box_marked = Signal()                 # FSC-0110: another box is marked, or none
    drawing_ended = Signal()                  # FSC-0080: „Kasten zeichnen“ has its box (one_box) …
    beside_boxes = Signal()                   # … and then a press beside the boxes: the tool is over
    crop_changed = Signal()               # 1.12: the crop box was drawn/moved/resized
    shapes_changed = Signal()             # 1.12: a drawing was added/moved
    shape_picked = Signal(int)            # 1.12: a drawing was clicked (-1: none)
    view_changed = Signal()               # 1.12.6: the part of the picture on display changed (zoom to the crop)
    source_changed = Signal()             # FSC-0039: the picture on display is one of another recording
    box_pressed = Signal(int)             # FSC-0080 (``box_click``): a box was clicked without the tool – it is wanted
    box_menu = Signal(int, object)        # … and right-clicked, at this place of the screen (QPoint)
    free_click = Signal(object, object)   # … free picture was clicked: what ``new_spot`` said of it, the place (QPoint)
    HANDLE = 10
    EDGE = 5                              # FSC-0110: px inside a border that still drag it (outside it: EDGE_OUT)
    EDGE_OUT = 8
    MIN_BOX = 0.01                        # fractions of the picture: smaller drags are dropped

    def __init__(self, dark=True):
        super().__init__()
        self.dark = dark
        self._img = None                  # QImage of the frame
        self.frame_src = None             # FSC-0039: the recording it is of (path; None: not said) …
        self.seen = None                  # … and the part of that one's picture it shows (a zoom), None = all of it
        self.fit = None                   # FSC-0045: … and where in it that lies (Shown.fit)
        self.rate = lambda src: 0.0       # … the pictures a second of recording ``src``, 0 = not known
        self.shown = None                 # FSC-0045: Shown of it (None: not said), and whether the tool that is on may
        self.accepts = lambda: True       # … be used on it (the clip editor: not before the tool's own picture is there)
        self.whole = False                # … a tool is on in a cut with a zoom: all of the picture, no crop view either
        self._scaled = None               # (size, QImage) cache of the frame at the drawn size
        self.took_away = False            # boxes_changed: the user took one away (remove_selected, clear_boxes)
        self.boxes = []                   # [[x, y, w, h] …] fractions of the picture
        self.also = lambda boxes, src: []         # FSC-0107: what ``boxes`` hide besides on a picture of recording ``src``: only seen
        self.limit = None                 # FSC-0080: box → what is put for it (the editor: „Nur hier zensieren“)
        self.only_new = False             # … it waits for its box: a press in the picture draws that one, whatever lies there
        self.suggest_of = None
        self.suggest_src = None           # FSC-0039: the recording whose picture they were found in (path; None: any)
        self.suggest = []                 # 1.41.1: text found (textfind) – numbered, dashed, not yet boxes
        self.style = "pixel"
        self.active = False               # boxes are applied when saving (and shown applied here)
        self.editing = False              # the tool is on: boxes can be drawn/moved
        self.draws, self.one_box = False, False      # FSC-0080: … a press beside them draws one; … then it is over (end_drawing)
        self.box_click = False            # FSC-0080: without a tool a click on a box counts too (the clip editor)
        self.last_time = []               # FSC-0080: remembered boxes this clip got – labelled while they lie there
        self.selected = None
        self._drag = None                 # (kind, press point, original box)
        self._edge = (1, 1)               # FSC-0110: … the side it drags (_edge_at), of an arrow or a line: ("end", which one)
        # 1.12: the crop box and the drawings (annotate.Shape), both in fractions of the picture
        self.crop = None                  # (x, y, w, h) or None
        self.crop_ratio = None            # width/height in pixels the box keeps (None: free)
        self.crop_edit = False            # the crop tool is on
        self.overlays = True              # 1.20: False = the picture shown is a composed short (no boxes, crop, drawings)
        self.zoom_crop = False            # 1.12.6: show only the crop box, large (the clip editor's "no black borders")
        self.shapes = []
        self.shape_tool = None            # annotate kind to draw, None = off
        self.shape_sel = None             # index of the picked drawing
        self.pen = {"colour": annotate.COLOURS[0], "size": annotate.DEFAULT_SIZE, "text_size": annotate.TEXT_SIZE,
                    "text": ""}
        self.now = None                   # seconds of the recording on display: drawings of other times hide
        self.new_times = lambda: (None, None)   # (t0, t1) a new drawing gets (the clip editor: from the picture shown)
        self.new_src = lambda: 0                # 1.22: the montage recording a new drawing belongs to
        self.now_src = 0                        # 1.22: the recording shown (drawings of others stay hidden)
        self.new_spot = lambda place, room: None   # FSC-0080: what a click on free picture means (None: nothing)
        self.closing = None               # (time, place on the screen) of the press that closed a menu over the picture
        self._free = None                 # (press point, spot) of a press on free picture, until the button is let go
        self._layer = None                # (key, QImage) of the drawings at the drawn size
        self.source_size = None           # (w, h) of the real picture when the frame is a smaller copy of it
        self.bare = False                 # FSC-0111: no frame around the picture (the recordings page's player)
        self.plain = False                # 1.16: the editor's viewer – a flat dark area instead of the card frame
        self.setMinimumSize(*PREVIEW_MIN)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setFocusPolicy(Qt.NoFocus)
        self.setMouseTracking(True)

    # ---- data
    def pixmap(self) -> QPixmap:
        return QPixmap.fromImage(self._img) if self._img is not None else QPixmap()

    def set_frame(self, img: QImage, src=None, shown: Shown | None = None):
        """The picture to show. FSC-0039: ``src`` = the recording it is of (None: the same as before), ``shown`` = its second
        and part – both belong to this picture, not to the playhead: the next one takes a moment to be read. FSC-0045: so do
        the boxes and drawings of its second, and a drag ends when the picture under the mouse lies elsewhere now."""
        lay = self.recording_rect()
        self._img, self._scaled = img, None
        self.shown = shown
        self.seen = tuple(shown.seen) if shown is not None and shown.seen else None
        self.fit = tuple(shown.fit) if shown is not None and shown.fit else None
        if shown is not None:
            self.now, self.now_src = shown.t, shown.src
        now = self.recording_rect()
        if any(abs(a - b) > 2.0 for a, b in zip(lay.getCoords(), now.getCoords())):      # a small key picture: rounding
            self.cancel_gesture()
        self.set_source(src or self.frame_src)
        self.update()

    def set_source(self, src):
        if src != self.frame_src:
            self.frame_src = src
            self.source_changed.emit()

    def set_suggest(self, boxes, owner=None, src=None):
        """1.41.1: the text boxes found (fractions), drawn numbered over the picture; [] = none. FSC-0028: ``owner``
        (askai.Shown) = the answer they are from, None = found here. FSC-0039: ``src`` = the recording they lie on."""
        self.suggest_of, self.suggest_src = owner, src
        self.suggest = [list(map(float, b[:6] if len(b) >= 6 else b[:4])) for b in boxes]   # 1.42: may carry a window
        self.update()

    def suggest_fits(self) -> bool:
        """FSC-0039: the picture on display is one of the recording the suggestions belong to."""
        return self.suggest_src is None or self.suggest_src == self.frame_src

    def set_boxes(self, boxes):
        self.boxes = [list(map(float, b)) for b in boxes if len(b) in (4, 6)]     # 1.41: (6 = with a time window)
        self.selected = None
        self.update()

    def _boxes_shown(self) -> list:
        """1.18: the boxes as drawn – the one being moved or resized where the mouse has it (the list itself keeps
        the original until the release, so a save in between never sees half a drag)."""
        if self._drag and self._drag[0] in ("move", "resize") and len(self._drag) > 3 \
                and self.selected is not None and 0 <= self.selected < len(self.boxes):
            shown = list(self.boxes)
            shown[self.selected] = self._drag[3]
            return shown
        return self.boxes

    def gesture_active(self) -> bool:
        """1.18: a drag (crop, drawing, box) is under way."""
        return bool(self._drag)

    def cancel_gesture(self) -> bool:
        """1.18 (Esc): a drag under way ends and leaves nothing behind – no signal, so no undo step; False when there
        was none. The release that follows finds no drag and does nothing."""
        self._free = None
        if not self._drag:
            return False
        self._drag = None
        self._preview_new = None
        self.update()
        return True

    def set_editing(self, on: bool):
        self.editing = bool(on)
        self.setCursor(Qt.CrossCursor if self.editing else Qt.ArrowCursor)
        self.draws = self.editing
        if not self.editing:
            self.selected = None
        self.update()

    def end_drawing(self):
        """FSC-0080 (``one_box``): the box is there – it can be moved, sized and removed; a press beside it draws no other."""
        if self.one_box and self.draws:
            self.draws = False
            self.setCursor(Qt.ArrowCursor)
            self.drawing_ended.emit()

    def set_look(self, active: bool, style: str):
        self.active, self.style = bool(active), style
        self.update()

    TAG = 20                              # height of the label of a remembered box and width of its × (at 100 % text)

    def _tags(self) -> list:
        """FSC-0080: [(index, label, ×) …] of the boxes that are where the last clip left them, as they are drawn; none while
        the crop or a drawing tool is on."""
        if not self.last_time or self._img is None or not self.overlays or self.crop_edit or self.shape_tool:
            return []
        view, out, tall = self.picture_rect(), [], qt_theme.icon_px(self.TAG)
        wide = min(view.width(), QFontMetrics(self._tag_font()).horizontalAdvance(self._tag_text()) + 12 + tall)
        if tall > min(wide, view.height()):                      # no room for the × in the picture
            return []
        moved = self.selected if self._drag and self._drag[0] in ("move", "resize") and len(self._drag) > 3 else None
        for i, box in enumerate(self.boxes):
            r = self._box_rect(box)
            if i == moved or len(box) != 4 or not r.intersects(view) or not clipedit.has_box(self.last_time, box):
                continue
            top = r.top() - tall
            if top < view.top():                                 # no room above: in the box, below a small one
                small = r.height() < tall + 3 * self.HANDLE and r.bottom() + self.HANDLE + tall <= view.bottom()
                top = r.bottom() + self.HANDLE if small else min(max(r.top(), view.top()), view.bottom() - tall)
            tag = QRectF(max(view.left(), min(r.left(), view.right() - wide)), top, wide, tall)
            out.append((i, tag, QRectF(tag.right() - tall, top, tall, tall)))
        return out

    def _tag_text(self) -> str:
        """Test round 2.0 ("muss ich die entfernen davor?"): with the censoring off the boxes are only kept – the label says so."""
        return _("vom letzten Mal") if self.active else _("verdeckt nichts")

    def _tag_font(self):
        font = QFont(self.font())
        font.setPixelSize(qt_theme.icon_px(qt_theme.TYPE["small"]))
        return font

    def _tag_at(self, pt):
        """(index, on its ×) of the label at ``pt``, None beside them."""
        return next(((i, cross.contains(pt)) for i, tag, cross in reversed(self._tags()) if tag.contains(pt)), None)

    def _paint_tags(self, p):
        for _i, tag, cross in self._tags():
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(18, 20, 24, 225))
            p.drawRoundedRect(tag, 4, 4)
            p.setPen(QColor("#f2f3f5"))
            p.setFont(self._tag_font())
            text = tag.adjusted(7, 0, -cross.width(), 0)
            p.drawText(text, Qt.AlignVCenter | Qt.AlignLeft,
                       QFontMetrics(self._tag_font()).elidedText(self._tag_text(), Qt.ElideRight, int(text.width()) + 1))
            c = cross.center()
            p.setPen(QPen(QColor("#f2f3f5"), 1.4))
            p.drawLine(QPointF(c.x() - 3.5, c.y() - 3.5), QPointF(c.x() + 3.5, c.y() + 3.5))
            p.drawLine(QPointF(c.x() - 3.5, c.y() + 3.5), QPointF(c.x() + 3.5, c.y() - 3.5))

    def _press_tag(self, pt) -> bool:
        """FSC-0080: a press on a label: its × takes the box away, the rest marks the box; True when it was one."""
        hit = self._tag_at(pt)
        if hit is None:
            return False
        i, cross = hit
        if cross:
            self.selected = i
            self.remove_selected()
        elif self.box_click:
            self.box_pressed.emit(i)
            self.selected = i if self.editing and i < len(self.boxes) else None
            self.update()
        return True

    def _over_tag(self, pt) -> bool:
        """The mouse over a label: a hand on its ×, which says what it does."""
        hit = self._tag_at(pt) if not self._drag else None
        self.setToolTip(_("Entfernen, auch für die nächsten Clips.") if hit and hit[1] else "")
        if hit is None:
            return False
        self.setCursor(Qt.PointingHandCursor if hit[1] else Qt.ArrowCursor)
        return True

    @property
    def selected(self):
        """The marked box (its index) or None."""
        return self._selected

    @selected.setter
    def selected(self, i):
        if i != self._selected:
            self._selected = i
            self.box_marked.emit()

    def add_box(self, box, select=True):
        self.add_boxes([box], select)

    def add_boxes(self, boxes, select=True):
        """One step, however many. ``limit`` says for how long a new one counts (FSC-0080)."""
        for box in boxes:
            box = list(map(float, box))
            self.boxes += [box] if self.limit is None else self.limit(box)
        if select:
            self.selected = len(self.boxes) - 1
            self.end_drawing()
        self.update()
        self.boxes_changed.emit()

    def remove_selected(self) -> bool:
        if self.selected is None or not (0 <= self.selected < len(self.boxes)):
            return False
        del self.boxes[self.selected]
        self.selected = None
        self._removed()
        return True

    def _removed(self):
        self.update()
        self.took_away = True
        try:
            self.boxes_changed.emit()
        finally:
            self.took_away = False

    def boxes_seen(self) -> list:
        """FSC-0080: the boxes (indices) that are drawn now, in the part of the picture that is shown: with the tool all of them,
        else those of this moment; none on a short."""
        view = self.picture_rect()
        return [i for i, b in enumerate(self.boxes)
                if (self.editing or self._box_on(b)) and self._box_rect(b).intersects(view)] if self.overlays else []

    def clear_boxes(self):
        if self.boxes:
            self.boxes, self.selected = [], None
            self._removed()

    # ---- 1.12: crop and drawings
    def image_size(self) -> tuple:
        if self.source_size:
            return self.source_size
        return (self._img.width(), self._img.height()) if self._img is not None else (16, 9)

    def set_crop(self, box, ratio=None):
        was = self.view
        self.crop = tuple(box) if box else None
        self.crop_ratio = ratio
        self._view_moved(was)

    def set_crop_edit(self, on: bool):
        was = self.view
        self.crop_edit = bool(on)
        if on:
            self.set_editing(False)
            self.set_shape_tool(None)
        self.setCursor(Qt.CrossCursor if on else Qt.ArrowCursor)
        self._view_moved(was)

    def set_zoom_crop(self, on: bool):
        was = self.view
        self.zoom_crop = bool(on)
        self._view_moved(was)

    def set_whole(self, on: bool):
        was = self.view
        self.whole = bool(on)
        self._view_moved(was)

    @property
    def view(self):
        """1.12.6: the part of the picture on display (x, y, w, h), None = all of it. The crop box while
        ``zoom_crop`` is on – but not while the crop tool is: its frame needs the picture around it, nor with ``whole``."""
        if self.zoom_crop and self.crop and not self.crop_edit and not self.whole:
            return self.crop
        return None

    def _view_moved(self, was):
        self.update()
        if self.view != was:
            self.view_changed.emit()

    def set_shapes(self, shapes):
        self.shapes = list(shapes)
        self.shape_sel = None if self.shape_sel is None or self.shape_sel >= len(self.shapes) else self.shape_sel
        self._layer = None
        self._end_shape_move()
        self.update()

    def _end_shape_move(self):
        """The drawings were replaced or one removed (Entf, undo) while one is dragged: that drag ends – it held the
        old drawing and wrote it back at its index on every move (TypeError once the index was gone)."""
        if self._drag and self._drag[0] in self.SHAPE_DRAGS:
            self._drag = None

    SHAPE_DRAGS = ("shape_move", "shape_size")

    def set_shape_tool(self, kind):
        self.shape_tool = kind
        if not kind:
            self.shape_sel = None                             # FSC-0080: no mark is seen, so none is there
        if kind:
            self.crop_edit = False
            if self.editing:
                self.set_editing(False)
        self.setCursor(Qt.CrossCursor if kind else Qt.ArrowCursor)
        self.update()

    def set_now(self, t, src: int = 0):
        if t != self.now or src != self.now_src:
            self.now, self.now_src = t, src
            self.update()

    def selected_shape(self):
        return self.shapes[self.shape_sel] if self.shape_sel is not None and self.shape_sel < len(self.shapes) else None

    def replace_selected_shape(self, shape):
        if self.selected_shape() is not None:
            self.shapes[self.shape_sel] = shape
            self._layer = None
            self.update()
            self.shapes_changed.emit()

    def shape_marked(self):
        """FSC-0080: the picked drawing as far as it is marked in the picture: with a drawing tool, with the pointer only at
        its own time – Entf never takes one that is not seen."""
        sel = self.selected_shape()
        if sel is None or self.shape_tool:
            return sel
        free = self.box_click and self.overlays and not self.editing and not self.crop_edit
        return sel if free and any(s is sel for s in self._shown_shapes()) else None

    def mark_shape(self, i):
        if i != self.shape_sel:
            self.shape_sel = i
            self.update()

    def remove_selected_shape(self) -> bool:
        if self.selected_shape() is None:
            return False
        del self.shapes[self.shape_sel]
        self.shape_sel = None
        self._layer = None
        self._end_shape_move()
        self.update()
        self.shapes_changed.emit()
        self.shape_picked.emit(-1)
        return True

    def _shown_shapes(self):
        shapes = self.shapes
        if self._drag and self._drag[0] in self.SHAPE_DRAGS and len(self._drag) > 3 \
                and self.shape_sel is not None and 0 <= self.shape_sel < len(shapes):
            shapes = list(shapes)                             # 1.18: the drawing as it is being moved
            shapes[self.shape_sel] = self._drag[3]
        # FSC-0068: with a second not known (Shown.t) only those that are there all the time
        shown = [s for s in shapes if s.src == self.now_src
                 and (s.t0 is s.t1 is None if self.now is None else self._shape_on(s))]
        drawing = getattr(self, "_preview_new", None)
        return shown + [drawing] if drawing is not None else shown

    def _shape_on(self, shape) -> bool:
        """The clip has the drawing on the picture on display."""
        still = self.shown.still if self.shown is not None else 0.0
        rate = still or self.rate(self.now_src)
        return clipedit.shape_shows(shape, self.now, rate, bool(still)) if rate else shape.shown_at(self.now)

    def _active_shape(self):
        """The drawing being drawn or moved right now (None without a drag)."""
        kind = self._drag[0] if self._drag else None
        if kind == "shape_new":
            return getattr(self, "_preview_new", None)
        if kind in self.SHAPE_DRAGS and self.shape_sel is not None and 0 <= self.shape_sel < len(self.shapes):
            return self._drag[3] if len(self._drag) > 3 else self._drag[2]
        return None

    @staticmethod
    def _shape_image(size, shapes) -> QImage:
        img = annotate.layer(size.width(), size.height(), shapes)
        return QImage(img.tobytes(), img.width, img.height, img.width * 4, QImage.Format_RGBA8888).copy()

    def _big_enough(self, w, h) -> bool:
        """FSC-0069: 0.03 - 0.02 is a little less than 0.01."""
        return min(w, h) >= self.MIN_BOX - 1e-9

    def _crop_box_for(self, x0, y0, x1, y1) -> tuple:
        """A crop box from the corner that stays (``x0``, ``y0``) and the mouse (fractions), held to ``crop_ratio``
        (the width leads). A box under MIN_BOX comes back empty – the release drops it (clamp_box raised it to a
        1 % box of the wrong shape)."""
        x, y, w, h = min(x0, x1), min(y0, y1), abs(x1 - x0), abs(y1 - y0)
        if self.crop_ratio:
            iw, ih = self.image_size()
            h = w * iw / (self.crop_ratio * ih)
            room = y0 if y1 < y0 else 1.0 - y0                # above / below the corner that stays
            if h > room:                                      # too tall for the room: the height leads (upwards
                h = room                                      # too – clamp_box cut only h there, 9:16 became 0.8)
                w = h * ih * self.crop_ratio / iw
            y = y0 - h if y1 < y0 else y0
            x = x0 - w if x1 < x0 else x0
        if not self._big_enough(w, h):
            return x, y, 0.0, 0.0
        return imageedit.clamp_box((x, y, w, h), self.MIN_BOX)

    def resizeEvent(self, e):
        """The picture lies elsewhere from now on (full screen, another size of the window): a drag begun before would mix
        both places."""
        self.cancel_gesture()
        super().resizeEvent(e)

    # ---- geometry
    def frame_rect(self) -> QRectF:
        """Where the picture lies (aspect kept, centred); 16:9 while there is no picture yet. 1.12.6: with a
        ``view`` that part fills the area and the rest of the picture lies beyond the edges (not drawn) – all
        fractions (boxes, drawings, the crop) stay fractions of the whole picture."""
        area = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        iw, ih = (self._img.width(), self._img.height()) if self._img is not None else (16, 9)
        if iw <= 0 or ih <= 0:
            return area
        vx, vy, vw, vh = self.view or (0.0, 0.0, 1.0, 1.0)
        s = min(area.width() / (iw * vw), area.height() / (ih * vh))
        w, h = iw * s, ih * s
        return QRectF(area.center().x() - (vx + vw / 2) * w, area.center().y() - (vy + vh / 2) * h, w, h)

    def view_rect(self) -> QRectF:
        """1.12.6: the part of the widget that shows picture (the whole frame_rect without a view)."""
        view = self.view
        return self._on_frame(view) if view else self.frame_rect()

    def fitted_rect(self) -> QRectF:
        """FSC-0045: where the frame shows the recording's picture – not on the black bars beside it."""
        return self._on_frame(self.fit) if self.fit else self.frame_rect()

    def picture_rect(self) -> QRectF:
        """… as far as that is on display."""
        view = self.view_rect()
        return view.intersected(self.fitted_rect()) if self.fit else view

    def set_box_window(self, i: int, window):
        """1.41: box ``i`` hides only between the seconds ``window`` = (t0, t1) of the recording, None = always."""
        if not 0 <= i < len(self.boxes):
            return
        box = self.boxes[i][:4] + ([float(window[0]), float(window[1])] if window else [])
        if box != self.boxes[i]:
            self.boxes[i] = box
            self.boxes_changed.emit()
            self.update()

    def recording_rect(self) -> QRectF:
        """FSC-0039: where the whole picture of the recording would lie – larger than the frame when that shows only a part
        of it (``seen``). Censor boxes, suggestions and drawings are fractions of this one, as in the export; the crop
        is one of the frame (the export cuts after the zoom)."""
        f = self.fitted_rect()
        if self.seen is None:
            return f
        x, y, w, h = self.seen
        rw, rh = f.width() / w, f.height() / h
        return QRectF(f.left() - x * rw, f.top() - y * rh, rw, rh)

    @staticmethod
    def _part_of(f, box) -> QRectF:
        x, y, w, h = box[:4]
        return QRectF(f.left() + x * f.width(), f.top() + y * f.height(), w * f.width(), h * f.height())

    def _on_frame(self, box) -> QRectF:
        return self._part_of(self.frame_rect(), box)

    def _box_rect(self, box) -> QRectF:
        return self._part_of(self.recording_rect(), box)

    def _to_frac(self, pt) -> tuple:
        """The mouse in fractions of the recording's picture (the crop tool: of the frame); beside it: of its edge."""
        f = self.frame_rect()
        vx, vy, vw, vh = self.view or (0.0, 0.0, 1.0, 1.0)          # 1.12.6: never into the part not shown
        x = min(max(vx, (pt.x() - f.left()) / max(1.0, f.width())), vx + vw)
        y = min(max(vy, (pt.y() - f.top()) / max(1.0, f.height())), vy + vh)
        if self.fit and not self.crop_edit:
            fx, fy, fw, fh = self.fit
            x, y = min(max(0.0, (x - fx) / fw), 1.0), min(max(0.0, (y - fy) / fh), 1.0)
        if self.seen is None or self.crop_edit:
            return x, y
        sx, sy, sw, sh = self.seen
        return sx + x * sw, sy + y * sh

    # ---- drawing
    def _frame_scaled(self, size, view=None):
        """The frame at the drawn ``size`` – 1.12.6: of the ``view`` part only (a zoomed picture is not scaled up
        whole to cut most of it away)."""
        key = (size, view)
        if self._scaled is None or self._scaled[0] != key:
            img = self._img
            if view:
                x, y, w, h = view
                img = img.copy(QRectF(x * img.width(), y * img.height(), w * img.width(), h * img.height()).toRect())
            self._scaled = (key, img.scaled(size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))
        return self._scaled[1]

    def paintEvent(self, e):
        c = qt_theme.colours(self.dark)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        # 1.12.5: black only behind the picture – around it the card colour, so a dark frame no longer reads as one
        # big black box (user's screenshot of the big editor at 0:00 of a round)
        if self.plain:
            p.fillRect(self.rect(), QColor(VIEWER_BG))
        elif not self.bare:
            p.setPen(QPen(QColor(c["border"]), 1))
            p.setBrush(QColor(c["card"]))
            p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 8, 8)
        p.setPen(Qt.NoPen)
        f = self.frame_rect()
        vr = self.view_rect()
        p.fillRect(vr, QColor("#000000"))
        if self._img is None:
            p.end()
            return
        size = f.toRect().size()
        shown = vr.toRect().size()
        if size.width() < 2 or size.height() < 2 or shown.width() < 2 or shown.height() < 2:
            p.end()
            return
        scaled = self._frame_scaled(shown, self.view)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        if self.view or self.seen:
            p.setClipRect(vr)                                   # 1.12.6: a zoomed picture stops at its part
        p.drawImage(vr.topLeft(), scaled)
        if not self.overlays:                           # 1.20: the composed short – the source's boxes do not fit it
            p.end()
            return
        if self.fit:
            p.setClipRect(self.picture_rect())          # FSC-0045: nothing of it on the bars, as in the export
        accent = QColor(c["accent"])
        boxes = self._boxes_shown()
        for box in self.also(boxes, self.shown.src if self.shown is not None else self.now_src):
            if self._box_on(box):
                r = self._box_rect(box)
                if self.active:
                    self._draw_censored(p, scaled, r, vr)
                if self.editing or not self.active:
                    p.setPen(QPen(QColor(255, 255, 255, 120), 1, Qt.DotLine))
                    p.setBrush(Qt.NoBrush)
                    p.drawRect(r)
        for i, box in enumerate(boxes):
            now = self._box_on(box)                             # 1.41: a windowed box only then
            if not now and not self.editing:
                continue
            r = self._box_rect(box)
            if self.active and now:
                self._draw_censored(p, scaled, r, vr)
            if self.editing or not self.active:
                pen = QPen(accent if i == self.selected else QColor(255, 255, 255, 170), 2 if i == self.selected else 1)
                if not self.active or not now:
                    pen.setStyle(Qt.DashLine if self.active or now else Qt.DotLine)
                p.setPen(pen)
                p.setBrush(Qt.NoBrush)
                p.drawRect(r)
                if self.editing:
                    colour = accent if i == self.selected else QColor(255, 255, 255, 200)
                    self._paint_grips(p, r, colour, all_of_them=i == self.selected)
        self._paint_tags(p)
        if self.suggest and self.suggest_fits():         # 1.41.1: „Text finden“ – numbered, not hidden yet
            p.setBrush(Qt.NoBrush)
            for n, box in enumerate(self.suggest, 1):
                r = self._box_rect(box)
                p.setPen(QPen(QColor(255, 0, 255), 2, Qt.DashLine))
                p.drawRect(r)
                p.setPen(QColor(255, 0, 255))                    # right of the box: stacked lines stay apart
                p.drawText(QPointF(r.right() + 4, r.center().y() + 4), str(n))
        if self.editing and self._drag and self._drag[0] == "new":
            p.setPen(QPen(accent, 1, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(self._box_rect(self._drag[2]))
        self._paint_shapes(p, accent)
        if self.fit:
            p.setClipRect(vr)
        self._paint_crop(p, f, accent)
        p.end()

    def _box_on(self, box) -> bool:
        """The box hides something in the picture on display (all do when its second is not known)."""
        if self.now is None:
            return True
        still = self.shown.still if self.shown is not None else 0.0
        return clipedit.still_hides(box, self.now, still) if still else clipedit.box_active(box, self.now)

    def _paint_shapes(self, p, accent):
        """1.12: the drawings as the clip/picture will show them (annotate draws them at the shown size). The ones
        that stay still are kept as one picture; only the drawing under the mouse is drawn again on each move. FSC-0039:
        on a zoomed picture they are stretched with it, as in the export (drawn that large they took hundreds of MB)."""
        rec, f = self.recording_rect(), self.fitted_rect()
        size = f.toRect().size()
        shown = self._shown_shapes()
        active = self._active_shape()
        still = [s for s in shown if s is not active]
        if still:
            key = (size.width(), size.height(), repr(still))
            if self._layer is None or self._layer[0] != key:
                self._layer = (key, self._shape_image(size, still))
            self._draw_layer(p, f, rec, self._layer[1])
        if active is not None and any(s is active for s in shown):
            self._draw_layer(p, f, rec, self._shape_image(size, [active]))
        sel = active if active is not None and self._drag and self._drag[0] in self.SHAPE_DRAGS else self.selected_shape()
        if sel is not None and (sel is active or self.shape_marked() is not None):
            r = self._shape_rect(sel)
            p.setPen(QPen(accent, 1, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(r)
            self._paint_grips(p, r, accent, wide=annotate.sides(sel))
            for x, y in self._shape_ends(sel):
                p.drawEllipse(QPointF(x, y), self.HANDLE / 2, self.HANDLE / 2)

    def _shape_rect(self, shape) -> QRectF:
        """The dashed border of a drawing, where it is drawn."""
        rec, f = self.recording_rect(), self.fitted_rect()
        x0, y0, x1, y1 = annotate.bounds(shape, int(f.width()), int(f.height()))
        kx, ky = rec.width() / max(1.0, f.width()), rec.height() / max(1.0, f.height())
        return QRectF(rec.left() + x0 * kx, rec.top() + y0 * ky, (x1 - x0) * kx, (y1 - y0) * ky)

    def _shape_ends(self, shape) -> list:
        rec = self.recording_rect()
        return [(rec.left() + x * rec.width(), rec.top() + y * rec.height()) for x, y in annotate.ends(shape)]

    def _paint_grips(self, p, r, colour, all_of_them=True, wide=(True, True)):
        """FSC-0110: small squares where a border is dragged – at the corners, on a side that is long enough in its middle too.
        A small box keeps the one it had: more of them would hide it."""
        p.setBrush(colour)
        p.setPen(Qt.NoPen)
        if not all_of_them or min(r.width(), r.height()) < 3 * self.HANDLE:
            at = [(r.right(), r.bottom())]
        else:
            at = [(x, y) for x in (r.left(), r.right()) for y in (r.top(), r.bottom())]
            if wide[1] and r.width() >= 8 * self.HANDLE:
                at += [(r.center().x(), r.top()), (r.center().x(), r.bottom())]
            if wide[0] and r.height() >= 8 * self.HANDLE:
                at += [(r.left(), r.center().y()), (r.right(), r.center().y())]
        for x, y in at:
            p.drawRect(QRectF(x - self.HANDLE / 2, y - self.HANDLE / 2, self.HANDLE, self.HANDLE))

    def _draw_layer(self, p, f, rec, img):
        if self.seen is None:
            p.drawImage(f.topLeft(), img)
        else:
            p.drawImage(rec, img)

    def _paint_crop(self, p, f, accent):
        """1.12: outside the crop box darkened; with the tool on its frame and four corner handles. 1.12.6: nothing
        while the view is the crop – the picture shown is the clip."""
        box = self._drag[2] if self._drag and self._drag[0].startswith("crop") else self.crop
        if not box or self.view is not None or self.whole:    # FSC-0039: the frame is one of the zoomed picture
            return
        r = self._on_frame(box)
        shade = QColor(0, 0, 0, 170 if self.crop_edit else 150)
        for part in (QRectF(f.left(), f.top(), f.width(), r.top() - f.top()),
                     QRectF(f.left(), r.bottom(), f.width(), f.bottom() - r.bottom()),
                     QRectF(f.left(), r.top(), r.left() - f.left(), r.height()),
                     QRectF(r.right(), r.top(), f.right() - r.right(), r.height())):
            if part.width() > 0 and part.height() > 0:
                p.fillRect(part, shade)
        p.setPen(QPen(accent if self.crop_edit else QColor(255, 255, 255, 160), 2))
        p.setBrush(Qt.NoBrush)
        p.drawRect(r)
        if self.crop_edit:
            p.setBrush(accent)
            p.setPen(Qt.NoPen)
            for cx, cy in ((r.left(), r.top()), (r.right(), r.top()), (r.left(), r.bottom()), (r.right(), r.bottom())):
                p.drawRect(QRectF(cx - self.HANDLE / 2, cy - self.HANDLE / 2, self.HANDLE, self.HANDLE))

    def _draw_censored(self, p, scaled, r, f):
        """The box as the clip will show it: coarse blocks, a blur, or black (same rules as clipedit.censor_graph).
        ``scaled`` is the picture drawn at ``f`` (1.12.6: the view part at view_rect)."""
        if self.style == "black":
            p.fillRect(r, QColor("#000000"))
            return
        src = QRectF(r.left() - f.left(), r.top() - f.top(), r.width(), r.height()).toRect() \
            .intersected(scaled.rect())
        if src.width() < 2 or src.height() < 2:
            return
        if self.style == "retouch":        # delogo-like: a smooth fill from the pixels around the box
            m = max(2, min(src.width(), src.height()) // 6)
            around = scaled.copy(src.adjusted(-m, -m, m, m).intersected(scaled.rect()))
            look = around.scaled(2, 2, Qt.IgnoreAspectRatio, Qt.SmoothTransformation) \
                .scaled(src.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
            p.drawImage(QRectF(src).translated(f.left(), f.top()).topLeft(), look)
            return
        part = scaled.copy(src)
        k = CELLS_H / max(1.0, self.recording_rect().height())              # FSC-0126: as many blocks as the export makes
        if self.style == "blur" and not imageedit.too_flat(r.width() * k, r.height() * k, CELLS_H):
            small = part.scaled(max(1, src.width() // 6), max(1, src.height() // 6), Qt.IgnoreAspectRatio,
                                Qt.SmoothTransformation)
            look = small.scaled(src.size(), Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
        else:
            across, down = imageedit.pixel_cells(r.width() * k, r.height() * k, CELLS_H)
            small = part.scaled(max(1, round(across * src.width() / r.width())), max(1, round(down * src.height() / r.height())),
                                Qt.IgnoreAspectRatio, Qt.SmoothTransformation)        # … of a box half out of view its half
            look = small.scaled(src.size(), Qt.IgnoreAspectRatio, Qt.FastTransformation)
        p.drawImage(QRectF(src).translated(f.left(), f.top()).topLeft(), look)

    # ---- mouse (tool on)
    def _hit(self, pt, only=None):
        if self.only_new and self.draws:
            return None, None
        order = list(reversed(range(len(self.boxes)))) if only is None else [only]
        if self.selected in order and self._edge_at(self._box_rect(self.boxes[self.selected]), pt):
            return "resize", self.selected            # FSC-0110: the marked one shows its grips: they come first
        for i in order:
            r = self._box_rect(self.boxes[i])
            if r.contains(pt):
                return "resize" if self._edge_at(r, pt) else "move", i
        # beside all of them: just outside a border
        return next((("resize", i) for i in order if self._edge_at(self._box_rect(self.boxes[i]), pt)), (None, None))

    def _edge_at(self, r, pt, inside=None):
        """FSC-0110: which border of ``r`` a press at ``pt`` drags: (-1/0/1 left/neither/right, the same for up and down); None
        in its middle and away from it. At least half of a small one is left to move it by."""
        out = self.EDGE_OUT
        if not r.adjusted(-out, -out, out, out).contains(pt):
            return None

        def side(v, lo, hi, reach):
            reach = min(reach, (hi - lo) / 4)
            return -1 if v < lo + reach else 1 if v > hi - reach else 0
        reach = self.EDGE if inside is None else inside
        gx, gy = side(pt.x(), r.left(), r.right(), reach), side(pt.y(), r.top(), r.bottom(), reach)
        cx, cy = side(pt.x(), r.left(), r.right(), self.HANDLE), side(pt.y(), r.top(), r.bottom(), self.HANDLE)
        if inside is None and cx and cy:
            return cx, cy                             # a corner reaches further along both of its sides
        return (gx or gy and cx, gy or gx and cy) if gx or gy else None

    @staticmethod
    def _edge_cursor(edge):
        if edge is None or edge[0] == "end":
            return Qt.PointingHandCursor if edge else Qt.SizeAllCursor
        gx, gy = edge
        return Qt.SizeHorCursor if not gy else Qt.SizeVerCursor if not gx else Qt.SizeFDiagCursor if gx == gy else Qt.SizeBDiagCursor

    def _shape_edge(self, pt):
        """FSC-0110: what of the marked drawing a press at ``pt`` drags: ("end", which one) of an arrow or a line, else the side
        of its dashed border (_edge_at); None on the drawing itself and away from it."""
        shape = self.shape_marked()
        if shape is None or self._img is None or not any(s is shape for s in self._shown_shapes()):
            return None
        ends = self._shape_ends(shape)
        if ends:
            reach = min(self.HANDLE, math.dist(*ends) / 4)
            near = min((0, 1), key=lambda i: math.dist(ends[i], (pt.x(), pt.y())))
            if math.dist(ends[near], (pt.x(), pt.y())) <= reach:
                return "end", near
        r = self._shape_rect(shape)
        m = 0 if shape.kind == "text" else (r.width() - self._box_rect(self._span(shape)).width()) / 2
        edge = self._edge_at(r, pt, min(self.EDGE, m / 2) if m else None)
        wide = annotate.sides(shape)
        edge = (edge[0] * wide[0], edge[1] * wide[1]) if edge else (0, 0)
        return edge if any(edge) else None

    @staticmethod
    def _span(shape) -> tuple:
        xs, ys = [x for x, _y in shape.pts], [y for _x, y in shape.pts]
        return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)

    def _press_shape_edge(self, pt) -> bool:
        edge = self._shape_edge(pt)
        if edge is None:
            return False
        self._edge = edge
        self._drag = ("shape_size", self._to_frac(pt), self.shapes[self.shape_sel], self.shapes[self.shape_sel])
        self.shape_picked.emit(self.shape_sel)
        self.update()
        return True

    def _box_at(self, pt):
        """FSC-0080: the topmost box the user sees at ``pt`` (an index), None without one or while the crop or a drawing
        tool is on – the mouse is theirs. Without the censor tool a box is seen only at its own time."""
        if self._img is None or self.crop_edit or self.shape_tool or not self.overlays or not self.accepts() \
                or not self.picture_rect().contains(pt):
            return None
        for i in reversed(range(len(self.boxes))):
            if self._box_rect(self.boxes[i]).contains(pt) and (self.editing or self._box_on(self.boxes[i])):
                return i
        return None

    def contextMenuEvent(self, e):
        """FSC-0080: right click on a box (``box_menu``); elsewhere there is none."""
        i, spot = None, None
        if self.box_click and not self._drag:
            tag = self._tag_at(QPointF(e.pos())) if self.accepts() else None
            i = tag[0] if tag else self._box_at(QPointF(e.pos()))
            spot = self._spot_at(QPointF(e.pos())) if i is None else None
        if i is not None:
            self.box_menu.emit(i, e.globalPos())
        elif spot is not None:
            self.free_click.emit(spot, e.globalPos())
        else:
            super().contextMenuEvent(e)

    def _spot_at(self, pt):
        """FSC-0080: ``new_spot`` of the picture at ``pt``; None beside it, while the crop or a drawing tool is on and when
        nothing can be put on this picture."""
        view = self.picture_rect()
        if self._img is None or self.crop_edit or self.shape_tool or not self.overlays or not self.accepts() \
                or not view.contains(pt):
            return None
        rec = self.recording_rect()
        room = view.intersected(rec)
        return self.new_spot(self._to_frac(pt), ((room.left() - rec.left()) / rec.width(), (room.top() - rec.top()) / rec.height(),
                                                 room.width() / rec.width(), room.height() / rec.height()))

    def _press_shape(self, pt) -> bool:
        """FSC-0080: a press on a drawing with the pointer takes it: marked, and moved by the same press."""
        mine = self.box_click and self.overlays and self.shapes and self.picture_rect().contains(pt)
        if mine and self._press_shape_edge(pt):
            return True
        i = self._shape_hit(pt) if mine else None
        if i is None:
            return False
        self.shape_sel = i
        self._drag = ("shape_move", self._to_frac(pt), self.shapes[i], self.shapes[i])
        self.shape_picked.emit(i)
        self.update()
        return True

    def _press_box(self, pt) -> bool:
        """FSC-0080: a press without a tool – on a box it asks for the tool (``box_pressed``) and picks the box; True when
        the same press may drag it. Not when the tool brought another picture (a zoomed clip shows its whole one with
        it): under the mouse is something else then."""
        i = self._box_at(pt) if self.box_click else None
        if i is None:
            return False
        before = self.whole, self.recording_rect()
        self.box_pressed.emit(i)
        if not self.editing or i >= len(self.boxes):
            return False
        self.selected = i
        self.update()
        return (self.whole, self.recording_rect()) == before

    def _crop_hit(self, pt):
        if not self.crop:
            return None
        r = self._on_frame(self.crop)
        for name, (cx, cy) in (("crop_tl", (r.left(), r.top())), ("crop_tr", (r.right(), r.top())),
                               ("crop_bl", (r.left(), r.bottom())), ("crop_br", (r.right(), r.bottom()))):
            if abs(pt.x() - cx) <= self.HANDLE and abs(pt.y() - cy) <= self.HANDLE:
                return name
        return "crop_move" if r.contains(pt) else None

    def _shape_hit(self, pt):
        f = self.recording_rect()
        x, y = pt.x() - f.left(), pt.y() - f.top()
        shown = set(id(s) for s in self._shown_shapes())
        for i in reversed(range(len(self.shapes))):
            s = self.shapes[i]
            if id(s) in shown and annotate.hit(s, x, y, int(f.width()), int(f.height())):
                return i
        return None

    def _press_extra(self, pt) -> bool:
        """1.12: a press for the crop tool or a drawing tool; True when taken."""
        if self.crop_edit:
            kind = self._crop_hit(pt)
            fx, fy = self._to_frac(pt)
            if kind is None:
                if not self.frame_rect().contains(pt):
                    return True
                self._drag = ("crop_new", (fx, fy), (fx, fy, 0.0, 0.0))
            else:
                self._drag = (kind, (fx, fy), tuple(self.crop))
            self.update()
            return True
        if self.shape_tool:
            if self._press_shape_edge(pt) or not self.view_rect().contains(pt):
                return True
            fx, fy = self._to_frac(pt)
            i = self._shape_hit(pt)
            of = self.new_times(), self.new_src()             # FSC-0045: of the picture the mouse was pressed on
            if i is not None:
                self.shape_sel = i
                self._drag = ("shape_move", (fx, fy), self.shapes[i], self.shapes[i])   # 1.18: (…, original, moved copy)
                self.shape_picked.emit(i)
            elif self.shape_tool == "text":
                shape = annotate.Shape("text", [(fx, fy)], self.pen["colour"], self.pen["text_size"],
                                       self.pen["text"] or _("Text"))
                self._new_shape(shape, of)
            else:
                pts = [(fx, fy)] if self.shape_tool == "free" else [(fx, fy), (fx, fy)]
                self._drag = ("shape_new", (fx, fy), annotate.Shape(self.shape_tool, pts, self.pen["colour"],
                                                                    self.pen["size"]), of)
            self.update()
            return True
        return False

    def put_shape(self, shape, src):
        """FSC-0080: a finished drawing of the recording ``src``, marked."""
        self._new_shape(shape, ((shape.t0, shape.t1), src))

    def _new_shape(self, shape, of=None):
        times, src = of or (self.new_times(), self.new_src())
        if shape.t0 is None and shape.t1 is None:
            shape.t0, shape.t1 = times
        shape.src = src
        self.shapes.append(shape)
        self.shape_sel = len(self.shapes) - 1
        self._layer = None
        self.update()
        self.shapes_changed.emit()
        self.shape_picked.emit(self.shape_sel)

    def _move_extra(self, pt) -> bool:
        if not self._drag or not (self._drag[0].startswith("crop") or self._drag[0].startswith("shape")):
            return False
        kind, (px, py), orig = self._drag[:3]
        fx, fy = self._to_frac(pt)
        if kind == "crop_new":
            f = self.frame_rect()                             # a click (a pixel of hand jitter) is no new box
            moved = abs(fx - px) * f.width() + abs(fy - py) * f.height()
            far = moved >= QApplication.startDragDistance()
            self._drag = (kind, (px, py), self._crop_box_for(px, py, fx, fy) if far else (px, py, 0.0, 0.0))
        elif kind == "crop_move":
            x, y, w, h = orig
            self._drag = (kind, (px, py), imageedit.clamp_box((x + fx - px, y + fy - py, w, h), self.MIN_BOX))
        elif kind.startswith("crop_"):
            x, y, w, h = orig
            ax = x + w if kind in ("crop_tl", "crop_bl") else x           # the opposite corner stays
            ay = y + h if kind in ("crop_tl", "crop_tr") else y
            self._drag = (kind, (px, py), self._crop_box_for(ax, ay, fx, fy))
        elif kind == "shape_move":
            if self.shape_sel is None or not 0 <= self.shape_sel < len(self.shapes):
                self._drag = None                             # the drawing is gone
            else:                                             # 1.18: the list keeps the original until release
                self._drag = (kind, (px, py), orig, orig.moved(fx - px, fy - py))
        elif kind == "shape_size":
            if self.shape_sel is None or not 0 <= self.shape_sel < len(self.shapes):
                self._drag = None
            else:
                self._drag = (kind, (px, py), orig, self._shape_sized(orig, fx - px, fy - py))
        elif kind == "shape_new":
            if orig.kind == "free":
                if math.dist(orig.pts[-1], (fx, fy)) > 0.003:
                    orig.pts.append((fx, fy))
            else:
                orig.pts[1] = (fx, fy)
            self._preview_new = orig
        self.update()
        return True

    def _shape_sized(self, shape, dx, dy):
        gx, gy = self._edge
        if gx == "end":
            x, y = shape.pts[gy]
            new = annotate.with_end(shape, gy, min(max(x + dx, min(0.0, x)), max(1.0, x)), min(max(y + dy, min(0.0, y)), max(1.0, y)))
            return new if new is not shape else self._drag[3] if len(self._drag) > 3 else shape
        f = self.fitted_rect()                        # as its border is drawn (_shape_rect)
        return annotate.resized(shape, gx, gy, dx, dy, max(1, int(f.width())), max(1, int(f.height())))

    def _release_extra(self) -> bool:
        if not self._drag or not (self._drag[0].startswith("crop") or self._drag[0].startswith("shape")):
            return False
        drag = self._drag
        kind, _p, box = drag[:3]
        self._drag = None
        self._preview_new = None
        if kind.startswith("crop"):
            if self._big_enough(*box[2:4]):
                self.crop = tuple(box)
                self.crop_changed.emit()
        elif kind == "shape_new":
            a = box.pts[0]
            far = max(math.dist(a, q) for q in box.pts) if len(box.pts) > 1 else 0.0
            if far > 0.01:
                self._new_shape(box, drag[3])
        elif kind in self.SHAPE_DRAGS:
            moved = drag[3] if len(drag) > 3 else box
            if moved is not box and self.shape_sel is not None and 0 <= self.shape_sel < len(self.shapes):
                self.shapes[self.shape_sel] = moved
                self._layer = None
                self.shapes_changed.emit()
        self.update()
        return True

    def mousePressEvent(self, e):
        closing, self.closing = self.closing, None
        if e.button() != Qt.LeftButton or self._img is None or not self.accepts():
            return
        if closing == (e.timestamp(), e.globalPosition().toPoint()):
            return
        if self._press_extra(e.position()) or self._press_tag(e.position()):
            return
        pt, picked = e.position(), None
        self._free = None
        if not self.editing:
            if self._press_shape(pt):
                return
            if self.box_click and self._box_at(pt) is None:
                self.mark_shape(None)
                spot = self._spot_at(pt)
                self._free = (pt, spot) if spot is not None else None
                return
            if not self._press_box(pt):
                return
            picked = self.selected                  # the box seen when it was pressed: the tool shows those of other times too
        kind, i = self._hit(pt, picked)
        if kind is None:
            if not self.view_rect().contains(pt):
                return
            if self.one_box and not self.draws:
                self.beside_boxes.emit()
                return
            fx, fy = self._to_frac(pt)
            self.selected = None
            self._drag = ("new", (fx, fy), [fx, fy, 0.0, 0.0])
        else:
            self.selected = i
            self._edge = self._edge_at(self._box_rect(self.boxes[i]), pt) or (1, 1)
            self._drag = (kind, self._to_frac(pt), list(self.boxes[i]))
        self.update()

    def mouseMoveEvent(self, e):
        if self._move_extra(e.position()):
            return
        if not self.editing:
            if self._over_tag(e.position()):
                return
            pt = e.position()
            if self.shape_tool:
                edge = self._shape_edge(pt) if self.accepts() else None
                over = edge is not None or self.accepts() and self._shape_hit(pt) is not None
                self.setCursor(self._edge_cursor(edge) if over else Qt.CrossCursor)
            elif (self.box_click or self.last_time) and not self.crop_edit:
                self.setCursor(self._pointer_cursor(pt) if self.box_click else Qt.ArrowCursor)
            return
        if self._drag is None:
            if self._over_tag(e.position()):
                return
            kind, i = self._hit(e.position())
            self.setCursor(self._edge_cursor(self._edge_at(self._box_rect(self.boxes[i]), e.position()) if kind == "resize" else None)
                           if kind else Qt.CrossCursor if self.draws else Qt.ArrowCursor)
            return
        kind, (px, py), orig = self._drag[:3]
        fx, fy = self._to_frac(e.position())
        if kind == "new":
            x0, y0 = min(px, fx), min(py, fy)
            self._drag = (kind, (px, py), [x0, y0, abs(fx - px), abs(fy - py)])
        elif kind == "move":
            w, h = orig[2], orig[3]
            x = min(max(0.0, orig[0] + fx - px), 1.0 - w)
            y = min(max(0.0, orig[1] + fy - py), 1.0 - h)
            self._drag = (kind, (px, py), orig, [x, y, w, h] + orig[4:])   # 1.18: the original until release
        else:
            x, w = self._side_dragged(orig[0], orig[2], self._edge[0], fx - px)
            y, h = self._side_dragged(orig[1], orig[3], self._edge[1], fy - py)
            self._drag = (kind, (px, py), orig, [x, y, w, h] + orig[4:])
        self.update()

    def _side_dragged(self, at, size, side, d) -> tuple:
        """(place, size) of a box along one direction with its near (-1) or far side (1) dragged by ``d``: the other side stays."""
        if side < 0:
            new = max(min(at + d, at + size - self.MIN_BOX), 0.0)
            return new, at + size - new
        return at, min(max(self.MIN_BOX, size + d), 1.0 - at) if side else size

    def _pointer_cursor(self, pt):
        """Without a tool: what a press at ``pt`` would do."""
        if self.shapes and self.overlays and self.accepts():
            edge = self._shape_edge(pt) if self.picture_rect().contains(pt) else None
            if edge is not None or self._shape_hit(pt) is not None:
                return self._edge_cursor(edge)
        i = self._box_at(pt)
        return Qt.ArrowCursor if i is None else self._edge_cursor(self._edge_at(self._box_rect(self.boxes[i]), pt))

    def mouseReleaseEvent(self, e):
        free, self._free = self._free, None
        if free is not None and e.button() == Qt.LeftButton and self.accepts() and self._drag is None \
                and (e.position() - free[0]).manhattanLength() < QApplication.startDragDistance():
            self.free_click.emit(free[1], e.globalPosition().toPoint())
            return
        if self._drag is not None and not self.accepts():     # FSC-0045: another picture or tool came under the mouse
            self._drag = self._preview_new = None
            self.update()
            return
        if self._release_extra():
            return
        if self._drag is None:
            return
        drag = self._drag
        kind, _p, box = drag[:3]
        self._drag = None
        if kind == "new":
            if self._big_enough(*box[2:4]):
                self.add_box(box)
            else:
                self.update()
            return
        self.update()
        if len(drag) > 3 and self.selected is not None and 0 <= self.selected < len(self.boxes) \
                and drag[3] != self.boxes[self.selected]:
            self.boxes[self.selected] = list(drag[3])
            self.boxes_changed.emit()


class LoadingScreen(QWidget):
    """1.8.3 (user's wish): a screen over the editor while the clip loads – the first picture and the strip of
    thumbnails come from ffmpeg threads and took a few seconds on long recordings, during which the window
    looked broken (black picture, empty strip). Shows the file name and a bar; ``finish()`` fades it away."""

    def __init__(self, parent, name: str, total: int):
        super().__init__(parent)
        self.total = max(1, total)
        self.done_n = 0
        self.finished = False
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet("LoadingScreen { background: rgba(14, 15, 18, 215); }")
        outer = QVBoxLayout(self)
        outer.addStretch()
        row = QHBoxLayout()
        row.addStretch()
        card = QFrame()
        card.setProperty("class", "card")
        card.setMinimumWidth(380)
        cl = QVBoxLayout(card)
        cl.setContentsMargins(22, 18, 22, 18)
        cl.setSpacing(8)
        self.title = QLabel(_("Clip wird geladen …"))
        self.title.setProperty("class", "kpi")
        cl.addWidget(self.title)
        self.name = QLabel(name)
        self.name.setProperty("class", "dim")
        self.name.setWordWrap(True)
        cl.addWidget(self.name)
        self.bar = QProgressBar()
        self.bar.setRange(0, self.total)
        self.bar.setValue(0)
        self.bar.setTextVisible(False)
        cl.addWidget(self.bar)
        self.detail = QLabel("")
        self.detail.setProperty("class", "dim")
        self.detail.setWordWrap(True)
        cl.addWidget(self.detail)
        row.addWidget(card)
        row.addStretch()
        outer.addLayout(row)
        outer.addStretch()
        self.progress(0, _("Vorschaubild und Zeitleiste kommen aus der Aufnahme."))

    def progress(self, n: int, text: str):
        self.done_n = min(self.total, n)
        self.bar.setValue(self.done_n)
        self.detail.setText(text)

    def finish(self, late: bool = False):
        """Done (or given up): the screen goes away; ``late`` = the timeout, not completion."""
        if self.finished:
            return
        self.finished = True
        self.hide()
        if late:
            self.detail.setText(_("Lädt länger als erwartet – das Fenster ist trotzdem bedienbar."))


# 1.18.1: settings a project keeps (an export choice changed = the project changed)
CONTENT_SETTINGS = frozenset(("clip_mode", "clip_target_mb", "clip_mix_on", "clip_mix_vol", "clip_codec", "clip_quality",
                              "clip_height", "clip_hw", "clip_censor_on", "clip_censor_style", "clip_censor_boxes"))


NAMES_TOUCHED = 0.25              # less of the survivor list's place than this under boxes: none is meant for the names
_HELD_WAVS = set()                # 1.55.8: played WAVs Windows did not let go of yet (removed with the next one)


def seg_part(seg):
    """1.19: the clip (clipedit.Part) a playback stretch belongs to – the big editor puts it 5th; None else."""
    return seg[4] if seg is not None and len(seg) > 4 else None


class _Hold:
    """1.19: plays a still – stands in for a FramePlayer (``stop``); the window's timer moves the playhead for
    ``seconds`` (ClipBase._hold_tick), then the window gets ``ended`` like after a player. FSC-0045: nothing of Qt in
    here, no QTimer and no method of it as a slot – the thread that reads the still holds it too and may be the last to
    let go. PySide then undid the connection in that thread and held a lock of Qt while it waited for the GIL; the
    window being deleted held the GIL and waited for that lock (the editor froze while closing)."""
    TICK_MS = 40

    def __init__(self, seconds: float):
        self.seconds, self.stopped = max(0.0, float(seconds)), False
        self.t0 = time.monotonic()

    def stop(self):
        self.stopped = True


class _Halt:
    """FSC-0138: ends a read of a whole recording (``is_set``) when the window closes or a round begins – and stays set: what was
    broken off ``round`` starts again after it."""
    def __init__(self, win):
        self._win, self.round = win, False

    def is_set(self) -> bool:
        self.round = self.round or self._win._round_runs()
        return self.round or self._win._closed


class ClipBase(QWidget):
    """What every editor of one recording shares (1.16: split out of ClipWindow when the big editor became
    qt_editor.EditorWindow): the file and its facts, the bridge from the ffmpeg threads, the scrub/strip/level
    threads, playback (frames from a FramePlayer, the sound as a WAV through Windows), saving a clip or a still in
    a thread that outlives the window, the export choices (format, encoding, sound mix) and the censor state.
    ``on_saved(path)`` / ``on_setting(key, value)`` / ``log(text, kind)`` come from the App. A subclass builds the
    widgets (``_build``), says what is saved (``edit_plan``), where the playhead is (``goto``, ``_played_at``) and
    what plays from it (``_segments``)."""
    compact = False

    def __init__(self, path: str, marks: list, clips_dir: str, mode: str = "copy", sound: bool = True,
                 on_saved=None, on_setting=None, log=None, dark=True, qss: str = "", title: str = "",
                 target_mb: int = clipedit.DEFAULT_TARGET_MB, censor_on: bool = False, censor_style: str = "pixel",
                 censor_boxes=(), kept_known=None, mix_on=None, mix_vol=None, parent=None, sources=None, info=None, encoding=None,
                 flags=Qt.Window, analysis_dir: str | None = None, sound_known=None):
        super().__init__(parent, flags)
        self._analysis_dir = analysis_dir   # 1.55.8: waveform and track levels kept there (clipedit._analysis_file)
        self.path, self.marks, self.clips_dir = path, sorted(float(m) for m in marks or ()), clips_dir
        self.out_now = None               # FSC-0133: (then) → False, or True and then(the folder for clips, None = away) a moment later …
        self.out_dir = clips_dir          # … where the one being saved goes; projects and montages stay in ``clips_dir``
        self._out = self._out_asked = None     # … (that answer, is it away), while it is used; asked and not answered yet
        self._beside = set()              # … what went into ``clips_dir`` because the other one was away
        self.on_saved, self.on_setting, self.log = on_saved, on_setting, (log or (lambda text, kind="System": None))
        self.saved_seconds = {}           # 1.8.13: out path -> length of the clip (the clips list shows it)
        self.saved_within = {}            # FSC-0099: out path -> Clip.within
        self.saved_shared = {}            # FSC-0080: out path -> exported for Discord
        self.saved_edited = {}            # FSC-0126: out path -> Clip.edited
        self.saved_open = {}              # FSC-0131: … whether names may be readable in it where no upload would hide them
        self.saved_moved = {}             # … out path -> Clip.moved
        self.moved_now = None             # … (path) → names lie elsewhere in this clip already (Clip.moved)
        self.saved_hid = {}               # … out path -> Clip.hid
        self.hid_now = None               # … (path) → this clip hid every place of a name itself (Clip.hid)
        self.on_away = None               # ("goes on" | "saved" | "failed", text) → what is said of an export once this window is closed
        self._places = {}                 # … recording -> the places of names on its picture (_name_places)
        self.saved_key = {}               # FSC-0087: out path -> which file it is (filekey), set by the thread that wrote it
        self.purpose_now = None           # FSC-0080: () → the setting clip_purpose, as another editor may have changed it
        self._save_failed = None                         # what the status said of the last export that failed
        self._purpose, self._save_line = "", None        # … without that; the line about the export the status shows
        self.saved_mix = {}               # FSC-0021: out path -> its sound is certainly the chosen one (_sound_certain)
        self.sound_known = sound_known    # … (path) -> what the indexes say of its tracks (the App: _sound_known)
        self._masks = {}                  # FSC-0076: {recording: the OBS tracks it has, as this window reads them} (_mask) …
        self._masks_of = {}               # … (which file lay there then, is it a clip with a certain sound) …
        self._within = {}                 # … (FSC-0099: Clip.within) …
        self._moved = set()               # … and the recordings the index said something else of later (_masks_follow)
        self.round_now = None             # … () → a round is running: nothing starts by itself beside it, no whole recording is read
        self.mix_now = None               # (key) → the setting clip_mix_on / clip_mix_vol, as another editor may have changed it
        self._heard_ok = None             # 1.62.9: what may be heard though it is off, as the user said yes to it (_heard)
        self.dark = dark
        self.info = info if info is not None else clipedit.probe(path)   # 1.12.3: the previews probe in a thread
        self.ffmpeg = clipedit.ffmpeg_exe()
        self.bridge = _Bridge()
        self._pump = QTimer(self)             # 1.8.66: hands the threads' results to the window (GUI thread)
        self._pump.setInterval(PUMP_MS)
        self._pump.timeout.connect(self._drain)
        self._pump.start()
        self.player = None
        self.playing = False
        self._wav = None
        self._chunks = []                   # 1.55.8: the pieces of the stretch's sound (clipedit.sound_chunks) …
        self._chunk_next = None             # … the next one made (index, wav) until its moment comes
        self._chunk_round = 0               # … and which playback they belong to (a stop makes late ones stale)
        self._sound_t0 = 0.0                # perf_counter time the first piece started
        self._sound_due = None              # 1.57.203: the player whose first picture starts the sound
        self._chunk_timer = QTimer(self)    # starts the next piece at its moment (GUI thread)
        self._chunk_timer.setSingleShot(True)
        self._chunk_timer.setTimerType(Qt.PreciseTimer)
        self._chunk_timer.timeout.connect(self._chunk_play)
        self._hold_timer = QTimer(self)     # moves the playhead while a still plays (_Hold)
        self._hold_timer.setInterval(_Hold.TICK_MS)
        self._hold_timer.timeout.connect(self._hold_tick)
        self._want = None                   # latest scrub moment asked for: (t, quick first look?)
        self._first_look = True             # 1.8.3: the first picture comes as a key frame at once, exact after
        self._scrub_lock = threading.Condition()
        self._frames = OrderedDict()        # 1.40: exact pictures decoded lately {(path, vf, size, frame key): image}
        self._frames_lock = threading.Lock()   # CR-005: the scrub thread fills it, closing clears it
        self._key_lock = threading.Lock()   # 1.57.168: small pictures of the key frames of self.path (clipedit
        self._key_times, self._key_pics = [], []    # .key_pictures): seconds ascending and their JPEG bytes
        self._key_shown = None              # the moment a key picture stands for until its exact picture is read
        self._asked_t = None                # the moment asked for last (a jump is far from it)
        self._asked_no = self._played_no = 0        # FSC-0064: wishes so far; those before the last playback
        self._ahead = None                  # 1.57.169: a moment to read ahead while nothing is asked for (_read_ahead)
        self._held = None                   # FSC-0068: (what, image) of the still read last, the scrub thread's own
        self._last_key = None               # … and the frame shown last (stepping back reads the pictures before it)
        self._closed = False
        self._cancel = threading.Event()    # 1.16.2: set on close – long ffmpeg analyses (levels, waveform) stop
        self._target_mb = int(target_mb) if target_mb in clipedit.TARGETS_MB else clipedit.DEFAULT_TARGET_MB
        self._last_out = None               # 1.6.1: the clip saved last (Explorer button)
        self._play_to = None                # 1.6.1: "Clip ansehen" plays start..end, then back to the start
        self._queue = []                    # 1.16: the stretches still to play after the current one
        self._seg = None                    # (src start, src end, speed, output start) of the stretch playing
        self._volume = 1.0                  # 1.16: the preview's own volume (the editor's slider)
        self._censor_on, self._censor_style = bool(censor_on), censor_style        # 1.7.2: remembered boxes
        # 1.15: encoder, quality and picture height of a re-encoded clip; the hardware encoders this PC has come
        # from encoders.detect (once per program run, in a thread – the first editor shows the CPU until then)
        self._encoding = encoding if isinstance(encoding, encoders.Encoding) else encoders.Encoding(hw="auto")
        self._avail = encoders.known(self.ffmpeg)
        self._part = clipedit.game_part(self.info.width, self.info.height)    # FSC-0086: the boxes lie where they do …
        entries = keptboxes.remembered(censor_boxes)                           # … in a recording of another format
        exact = {tuple(keptboxes.place(b)): list(b[:4]) for b in (censor_boxes or ()) if isinstance(b, (list, tuple)) and clipedit._numbers(b[:4])}
        self._censor_boxes = [exact.get(tuple(b), b) for b in keptboxes.shown(entries, self._part)]     # (hand_over: as drawn)
        # FSC-0080: the boxes remembered for the next clip are changed, never replaced by this clip's (_boxes_changed)
        self.kept_now = None                # () → the setting as it is now: another editor may have changed it
        self._kept = [list(e) for e in entries]                           # … without that, as this window knows it
        self._keep = keptboxes.KeptBoxes(self._censor_boxes, entries if kept_known is None else kept_known, self._part)  # … whose
        self._boxes_seen, self._this_clip_only = [], False
        # 1.8.6: sound mix; FSC-0099: the PC's sound only once it was chosen itself (_is_on)
        self._mix_on = {k: bool((mix_on or {}).get(k, True)) for k in obsrec.EVERY_SOURCE if k in obsrec.SOURCES or k in (mix_on or {})}
        self._mix_vol = {k: int((mix_vol or {}).get(k, 100) or 0) for k in obsrec.EVERY_SOURCE if k in obsrec.SOURCES or k in (mix_vol or {})}
        self._lost = self._own_lost()
        self._muted = self._plays_quiet()   # FSC-0080: a recording with one track: this clip has no sound (clip_sound)
        self._sound_set = set()             # … what was chosen in this window: sources, "clip" = clip_sound (sound_over)
        self._own = obsrec.track_sources(self.info.audio_tracks, self._mask(path))      # the sources of the window's recording …
        self._sources, self._has_sound, self._alone = self._own, self.info.audio_tracks > 0, True     # … and of all (_tracks_now)
        self._own_quiet = set(), set()      # _silent and _absent of the window's recording
        self._silent = set()                # 1.8.18: sources whose own track holds nothing in this recording
        # 1.8.23: the sources OBS had on their own track when the round was recorded (None = not known: older
        # recordings) – a silent track of a source that was not there says "keine Quelle", not "still"
        self._sound_lost, self._sound_told = None, False          # FSC-0092: the playback without its sound; it was said
        self._recorded = None if sources is None else set(sources)
        self._absent = set()
        self._content = None                # 1.12.6: the game part when the recording has black borders
        self.setObjectName("page")
        self.setWindowTitle(title or _("Clip bearbeiten – {name}", name=os.path.basename(path)))
        if qss:
            self.setStyleSheet(qss)
        self.sound_box = QCheckBox(_("Ton beim Abspielen"))
        self.sound_box.setChecked(bool(sound))
        self.sound_box.setToolTip(_("Beim Abspielen den Ton der Aufnahme mitlaufen lassen (Windows)."))
        self.sound_box.toggled.connect(lambda v: self._setting("clip_sound", bool(v)))
        self._build(mode, sound)
        self.setFocusPolicy(Qt.StrongFocus)
        self.loading = None                 # 1.8.3: LoadingScreen until picture + strip are there
        self._load_state = {"frame": False, "strip": False, "thumbs": 0}
        self.preview.set_boxes(self._censor_boxes)
        self.preview.last_time = [list(b) for b in self._censor_boxes] if self._labels_boxes() else []
        self._boxes_seen = [list(b) for b in self.preview.boxes]
        self._boxes_given = [keptboxes.place(b) for b in self.preview.boxes]     # FSC-0080: … not drawn here (boxes_over)
        self._censor_set = self._censor_said = 0      # how often hiding was switched on here; … when another window heard of it
        self.preview.set_look(self._censor_on, self._censor_style)
        self._boxes_to_check()
        if not self.info.ok or not self.ffmpeg:
            self.status.setText(_("Datei nicht lesbar oder ffmpeg fehlt – keine Vorschau."))
            self.save_btn.setEnabled(False)
            self._ready(False)
            return
        self.loading = LoadingScreen(self, os.path.basename(path), self.timeline.n_thumbs + 1)
        self.loading.setGeometry(self.rect())
        self.loading.raise_()
        self._load_timer = QTimer(self)
        self._load_timer.setSingleShot(True)
        self._load_timer.timeout.connect(self._load_late)
        self._load_timer.start(LOAD_TIMEOUT_MS)
        self._ready(True)
        self._start_threads()

    def _load_late(self):
        if self.loading is not None:
            self.loading.finish(late=True)

    # ---- hooks of the subclasses
    def _build(self, mode, sound):
        raise NotImplementedError

    def _ready(self, ok: bool):
        """The file is (not) readable: set up the timeline and the first position."""

    def edit_plan(self) -> clipedit.Edit:
        raise NotImplementedError

    def goto(self, t: float):
        raise NotImplementedError

    def _segments(self) -> list:
        """What plays from the playhead on: [(source start, source end, tempo, output time at its start)]."""
        raise NotImplementedError

    def _played_at(self, t: float):
        """The playback is at source second ``t`` of the stretch playing: move the playhead."""

    def _show_pos(self):
        pass

    def _content_found(self, box):
        """1.12.6: the recording has black borders around the game – the strip shows the game part."""
        self._content = tuple(box)
        self.timeline.set_view(self._content)

    # ---- small builders
    def _btn(self, row, text, slot, tip=""):
        b = QPushButton(text)
        b.setFocusPolicy(Qt.NoFocus)                      # the keys stay with the window
        b.clicked.connect(slot)
        if tip:
            b.setToolTip(tip)
        row.addWidget(b)
        return b

    @staticmethod
    def _card(title, head=True):
        """A card like the main window's, with its title (not on a tab page: the tab names it); returns
        (frame, its layout)."""
        card = QFrame()
        card.setProperty("class", "card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 10 if head else 12, 14, 12)
        lay.setSpacing(8 if not head else 6)
        if head:
            lay.addWidget(TitleRow(title))
        return card, lay

    @staticmethod
    def _choice() -> QComboBox:
        """A choice box: no mouse wheel (guard_wheel), no keyboard focus – like the buttons the keys stay with the
        window. A box picked with the mouse kept the focus and took the window's keys: Home/End set the tempo to
        ×0.25/×4 or the crop to none/4:5, letters picked an item ("A" on a fade: "aus"), Space opened it."""
        box = guard_wheel(Choice())
        box.setFocusPolicy(Qt.NoFocus)
        return box

    def _combo(self, row, items, current, tip, slot):
        """A choice box of (data, label) with ``current`` picked (see _choice)."""
        box = self._choice()
        for data, label in items:
            box.addItem(label, data)
        idx = next((i for i, (d, _l) in enumerate(items) if d == current), 0)
        box.setCurrentIndex(idx)
        box.setToolTip(tip)
        box.currentIndexChanged.connect(slot)
        if row is not None:
            row.addWidget(box)
        return box

    def _mode_boxes(self, mode):
        """The format box with its two companions (target size for Discord, height for a GIF)."""
        self.mode_box = self._choice()
        self.mode_box.setSizeAdjustPolicy(QComboBox.AdjustToContents)
        for key in clipedit.MODES:
            self.mode_box.addItem(_(MODE_LABELS[key]), key)
            self.mode_box.setItemData(self.mode_box.count() - 1, _(MODE_TIPS[key]), Qt.ToolTipRole)
        self.mode_box.setCurrentIndex(max(0, list(clipedit.MODES).index(mode) if mode in clipedit.MODES else 0))
        self.mode_box.currentIndexChanged.connect(self._mode_changed)
        self.target_box = self._choice()
        for mb in clipedit.TARGETS_MB:
            self.target_box.addItem(_("≤ {n} MB", n=mb), mb)
        self.target_box.setCurrentIndex(list(clipedit.TARGETS_MB).index(self._target_mb))
        self.target_box.setToolTip(_("Discord: ohne Nitro 10 MB, Nitro Basic 50 MB, Nitro 500 MB."))
        self.target_box.currentIndexChanged.connect(self._target_changed)
        self.gif_box = self._choice()                                               # 1.12: GIF height
        for gh in clipedit.GIF_HEIGHTS:
            self.gif_box.addItem(f"{gh}p", gh)
        self.gif_box.setCurrentIndex(list(clipedit.GIF_HEIGHTS).index(clipedit.DEFAULT_GIF_H))
        self.gif_box.setToolTip(_("Höhe des GIFs – kleiner = kleinere Datei (Discord, Chats)."))
        self.gif_box.currentIndexChanged.connect(lambda _i: self._show_size())

    def _encoding_row(self):
        """1.15: codec, encoder (CPU or a graphics-card encoder that passed its self-test), quality and picture
        height of a re-encoded clip – the arguments go to encoders.Encoding; a stream-copied clip ignores them."""
        row = QHBoxLayout() if self.compact else FlowRow(spacing=8)
        self.enc_label = QLabel(_("Kodierung"))
        row.addWidget(self.enc_label)
        self.codec_box = self._choice()
        for key in encoders.CODECS:
            self.codec_box.addItem(encoders.CODEC_LABELS[key], key)
        self.codec_box.setToolTip(_("H.264 spielt überall; HEVC (H.265) ist bei gleicher Qualität etwa ein Drittel "
                                    "kleiner, braucht aber einen neueren Player."))
        self.hw_box = self._choice()
        self.hw_box.setToolTip(_("Womit der Clip kodiert wird: die Grafikkarte (NVENC, AMF, Quick Sync – nur, wenn "
                                 "ffmpeg sie hier wirklich ansprechen kann) belastet den Prozessor kaum; "
                                 "„Automatisch“ nimmt die erste, die geht."))
        self.quality_box = self._choice()
        for key in encoders.QUALITIES:
            self.quality_box.addItem(_(encoders.QUALITY_LABELS[key]), key)
        self.quality_box.setToolTip(_("Schnell: kleiner und schneller, sichtbar weicher. Ausgewogen: wie bisher. "
                                      "Hoch: grösser, nahe am Original."))
        self.height_box = self._choice()
        for key, label in HEIGHT_LABELS.items():
            self.height_box.addItem(_(label) if key == 0 else label, key)
        self.height_box.setToolTip(_("Bildhöhe des Clips – kleiner als die Aufnahme verkleinert, nie vergrössert."))
        self._encoding_fill()
        for box in (self.codec_box, self.hw_box, self.quality_box, self.height_box):
            row.addWidget(box)
            box.currentIndexChanged.connect(self._encoding_changed)
        self.enc_widgets = (self.enc_label, self.codec_box, self.hw_box, self.quality_box, self.height_box)
        if self.compact:
            row.addStretch()
        return row

    def _encoding_fill(self):
        """The boxes show self._encoding; the encoder box offers what this PC has (and "Automatisch")."""
        e = self._encoding
        boxes = (self.codec_box, self.hw_box, self.quality_box, self.height_box)
        for box in boxes:
            box.blockSignals(True)
        try:
            self.codec_box.setCurrentIndex(max(0, self.codec_box.findData(e.codec)))
            self.hw_box.clear()
            self.hw_box.addItem(_(encoders.HW_LABELS["auto"]), "auto")
            for key, label in encoders.hw_choices(self._avail, e.codec):
                self.hw_box.addItem(_(label) if key == "" else label, key)
            i = self.hw_box.findData(e.hw)
            self.hw_box.setCurrentIndex(i if i >= 0 else 0)
            self.quality_box.setCurrentIndex(max(0, self.quality_box.findData(e.quality)))
            self.height_box.setCurrentIndex(max(0, self.height_box.findData(int(e.height or 0))))
        finally:
            for box in boxes:
                box.blockSignals(False)

    def _encoding_changed(self, _i=None):
        e = encoders.Encoding(self.codec_box.currentData() or "h264", self.quality_box.currentData() or "balanced",
                              int(self.height_box.currentData() or 0),
                              self.hw_box.currentData() if self.hw_box.currentData() is not None else "auto")
        if e.codec != self._encoding.codec:                   # HEVC may have other hardware encoders than H.264
            self._encoding = e
            self._encoding_fill()
        self._encoding = e
        for key, value in (("clip_codec", e.codec), ("clip_quality", e.quality), ("clip_height", int(e.height)),
                           ("clip_hw", e.hw)):
            self._setting(key, value)
        self._show_size()

    def _encoders_known(self, avail):
        """The self-tests are through: the encoder box offers the graphics-card encoders that work."""
        self._avail = dict(avail or {})
        if not self._closed and hasattr(self, "hw_box"):
            self._encoding_fill()
            self._show_size()

    def encoding(self) -> encoders.Encoding:
        """What the save will encode with: the wish resolved against this PC's encoders (CPU until known)."""
        return self._encoding.resolve(self._avail)

    # ---- 1.8.6: the sound mix (like Medal – each source on its own OBS track, on/off and a level each)
    def _mix_row(self, stacked=False):
        """The label and the sources in a row, the hint in a line of its own below them (1.12.2: beside them it
        squeezed the row into a column of single words next to the recordings table); with no sources to pick the
        hint stands beside the label (``_mix_fill`` moves it). ``stacked`` (1.12.5, the big editor's side column):
        the label on top, one source per line (name, level, value), the hint below."""
        lines = QVBoxLayout()
        lines.setSpacing(4 if stacked else 2)
        self.mix_label = QLabel(_("Ton im Clip"))
        self.mix_boxes, self.mix_sliders, self.mix_values = {}, {}, {}
        self.clip_sound = QCheckBox(_("Ton der Aufnahme"))       # FSC-0080: with one track there is nothing to mix: on or off
        self.clip_sound.setFocusPolicy(Qt.NoFocus)
        self.clip_sound.setToolTip(_("Aus = der Clip hat keinen Ton."))
        self.clip_sound.toggled.connect(self._clip_sound_set)
        if stacked:
            self._mix_top = self._mix_below = None        # the hint stays below
            g = self.mix_grid = QGridLayout()             # FSC-0110: every slider begins and ends at the same place
            g.setHorizontalSpacing(10)
            g.setVerticalSpacing(2)
            g.setColumnStretch(1, 1)
            for n, key in enumerate(obsrec.SOURCES, 1):           # the first line is the PC's (_mix_pc)
                box = SourceBox(SOURCE_SIGNS[key], qt_theme.colours(self.dark), self.devicePixelRatioF())
                sl = guard_wheel(QSlider(Qt.Horizontal))
                sl.setRange(0, MIX_MAX)
                sl.setToolTip(_("Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen)."))
                sl.setAccessibleName(_(SOURCE_LABELS[key]))
                val = QLabel("")
                val.setProperty("class", "dim")
                val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.mix_boxes[key], self.mix_sliders[key], self.mix_values[key] = box, sl, val
                for col, w in enumerate((box, sl, val)):
                    g.addWidget(w, n, col)
            self.mix_hint = QLabel(_(ONE_TRACK))
            self.mix_hint.setProperty("class", "dim")
            self.mix_hint.setWordWrap(True)
            lines.addWidget(self.mix_label)
            lines.addLayout(g)
            lines.addWidget(self.clip_sound)
            lines.addWidget(self.mix_hint)
            self._mix_fill()
            for key in obsrec.SOURCES:
                self.mix_boxes[key].toggled.connect(self._mix_changed)
                self.mix_sliders[key].valueChanged.connect(lambda v, k=key: self._mix_slid(k))
                self.mix_sliders[key].sliderReleased.connect(self._mix_changed)
            return lines
        row = self._mix_top = QHBoxLayout()
        row.addWidget(self.mix_label)
        row.addWidget(self.clip_sound)
        for key in obsrec.SOURCES:
            box = QCheckBox(_(SOURCE_LABELS[key]))
            box.setToolTip(_(SOURCE_TIPS[key]))
            sl = guard_wheel(QSlider(Qt.Horizontal))
            sl.setRange(0, MIX_MAX)
            sl.setFixedWidth(80)
            sl.setToolTip(_("Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen)."))
            val = QLabel("")
            val.setProperty("class", "dim")
            val.setMinimumWidth(38)
            self.mix_boxes[key], self.mix_sliders[key], self.mix_values[key] = box, sl, val
            row.addWidget(box)
            row.addWidget(sl)
            row.addWidget(val)
            row.addSpacing(8)
        self.mix_hint = QLabel(_(ONE_TRACK))
        self.mix_hint.setProperty("class", "dim")
        self.mix_hint.setWordWrap(True)
        row.addStretch()
        self._mix_below = QHBoxLayout()
        lines.addLayout(row)
        lines.addLayout(self._mix_below)
        self._mix_fill()
        for key in obsrec.SOURCES:
            self.mix_boxes[key].toggled.connect(self._mix_changed)
            self.mix_sliders[key].valueChanged.connect(lambda v, k=key: self._mix_slid(k))
            self.mix_sliders[key].sliderReleased.connect(self._mix_changed)
        return lines

    def _is_on(self, key) -> bool:
        """The switch of ``key``. FSC-0099: the PC's sound has the game and the background in one – never chosen itself, it is off
        when one of them is."""
        if key in self._mix_on:
            return self._mix_on[key]
        return key in obsrec.own_sources([k for k in obsrec.SOURCES if self._mix_on[k] and self._mix_vol[k] > 0])

    def _level(self, key) -> int:
        return self._mix_vol.get(key, 100)

    def offered(self, key) -> bool:
        """There is a switch for the source: of a recording made by OBS all of them, as before; FSC-0099: of one made without
        it only those it has."""
        return key in self._sources or bool(self._sources) and key in obsrec.SOURCES and not self._all_own()

    def _all_own(self) -> bool:
        return all(isinstance(self._mask(path), obsrec.Named) for path, _info in self._used())

    def _mix_pc(self):
        """FSC-0099: the switch for the PC's sound, before the others – made when the first recording with one is here."""
        key, top = obsrec.PC, self._mix_top
        box = QCheckBox(_(SOURCE_LABELS[key])) if top is not None else \
            SourceBox(SOURCE_SIGNS[key], qt_theme.colours(self.dark), self.devicePixelRatioF())
        sl, val = guard_wheel(QSlider(Qt.Horizontal)), QLabel("")
        sl.setRange(0, MIX_MAX)
        sl.setAccessibleName(_(SOURCE_LABELS[key]))
        sl.setToolTip(_("Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen)."))
        val.setProperty("class", "dim")
        if top is None:
            val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            for col, w in enumerate((box, sl, val)):
                self.mix_grid.addWidget(w, 0, col)
        else:
            sl.setFixedWidth(80)
            val.setMinimumWidth(38)
            at = top.indexOf(self.clip_sound) + 1
            for k, w in enumerate((box, sl, val)):
                top.insertWidget(at + k, w)
        self.mix_boxes[key], self.mix_sliders[key], self.mix_values[key] = box, sl, val
        box.toggled.connect(self._mix_changed)
        sl.valueChanged.connect(lambda _v: self._mix_slid(key))
        sl.sliderReleased.connect(self._mix_changed)

    def _mix_place_hint(self):
        """No sources: the hint beside the label (before the row's stretch); else in the line below, indented to
        where the sources begin."""
        top, below = getattr(self, "_mix_top", None), getattr(self, "_mix_below", None)
        if top is None or below is None:
            return
        top.removeWidget(self.mix_hint)
        below.removeWidget(self.mix_hint)
        if self._sources:
            below.setContentsMargins(self.mix_label.sizeHint().width() + top.spacing(), 0, 0, 0)
            below.addWidget(self.mix_hint, 1)
        else:
            top.insertWidget(top.count() - 1, self.mix_hint, 1)

    def _mix_fill(self):
        """Controls for the sources the file has on their own tracks; none → only the hint. A source whose track
        is silent in the whole recording says so (1.8.18) – OBS recorded nothing there. Showing what is set is no
        change of it: the first box shown would take the others from what the controls had before."""
        if obsrec.PC in self._sources and obsrec.PC not in self.mix_boxes:
            self._mix_pc()
        quiet = [QSignalBlocker(w) for w in (*self.mix_boxes.values(), *self.mix_sliders.values(), self.clip_sound)]
        try:
            self._mix_show()
        finally:
            for q in quiet:
                q.unblock()

    def _mix_show(self):
        self.clip_sound.setVisible(self._one_track() or self._muted)      # off stays off, and seen, when others join
        self.clip_sound.setChecked(not self._muted)
        self._mix_place_hint()
        for key in self.mix_boxes:
            box, sl, val = self.mix_boxes[key], self.mix_sliders[key], self.mix_values[key]
            have = key in self._sources
            for w in (box, sl, val):
                w.setVisible(self.offered(key) and (w is box or not self.compact))   # compact: on/off only
                w.setEnabled(have and not self._muted)
            box.setChecked(have and self._is_on(key))
            silent = key in self._silent
            if key in self._absent:                                # 1.8.23: nothing there to record
                box.setText(_("{name} – keine Quelle", name=_(SOURCE_LABELS[key])) if key == "other"
                            else _("{name} – in OBS aus", name=_(SOURCE_LABELS[key])))
                box.setToolTip(_(ABSENT_TIPS.get(key, ABSENT_TIPS["dbd"])))
            else:
                box.setText(_("{name} – still", name=_(SOURCE_LABELS[key])) if silent else _(SOURCE_LABELS[key]))
                box.setToolTip(_(OWN_TIPS[key]) if key in OWN_TIPS and (key == obsrec.PC or self._all_own())
                               else _("Auf Spur {n} ist in der ganzen Aufnahme nichts zu hören.", n=obsrec.SOURCE_TRACKS[key][1])
                               if silent else _(SOURCE_TIPS[key]))
            if isinstance(box, SourceBox):                         # FSC-0110: the state small below the name, why in the tip
                absent = key in self._absent
                box.show_state(_(SOURCE_LABELS[key]), (_("keine Quelle") if key == "other" else _("in OBS aus")) if absent else
                               _("nichts aufgenommen") if silent else "")
                if silent and not absent and not self._all_own():
                    box.setToolTip(box.toolTip() + "\n" + _("OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der "
                                                            "Aufnahme, nicht stumm, Spur angehakt."))
            sl.setValue(self._level(key) if have else 100)
            val.setText(f"{sl.value()} %" if have else "")
        self._mix_note()

    def _mix_locks(self) -> list:
        """FSC-0092: a slider that changes nothing in any recording of the clip is locked and says why – also, once each, for
        the line about the sound. Its value stays what it was."""
        mix, used, why = self.mix(), [(info.audio_tracks, self._mask(path)) for path, info in self._used()], []
        for key in self._sources:
            counts = any(obsrec.level_counts(n, key, mix, mask) for n, mask in used)
            text = "" if counts else _(LEVEL_LEGACY if self._sources[key] == obsrec.LEGACY else LEVEL_WHOLE)
            self.mix_sliders[key].setEnabled(counts and not self._muted)
            self.mix_values[key].setEnabled(counts and not self._muted)
            self.mix_sliders[key].setToolTip(text or _("Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen)."))
            if text and text not in why:
                why.append(text)
        return [] if self.compact or self._muted else why         # compact: no sliders there

    def _mix_note(self):
        """The line about the sound, by the switches as they are now."""
        lines = self.sound_notes() + self._mix_locks()
        silent = bool(self._silent) and not isinstance(self.mix_boxes["dbd"], SourceBox)       # (there each source says it itself)
        if silent and self._all_own():
            lines.append(_("Still in dieser Aufnahme: {names}.",
                           names=", ".join(_(SOURCE_LABELS[k]) for k in obsrec.NAMED_SOURCES if k in self._silent)))
        elif silent:
            names = ", ".join(_("{name} (Spur {n})", name=_(SOURCE_LABELS[k]), n=obsrec.SOURCE_TRACKS[k][1])
                              for k in obsrec.SOURCES if k in self._silent)
            lines.append(_("Still in dieser Aufnahme: {names} – OBS hat dort nichts aufgenommen. In OBS "
                           "prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.", names=names))
        elif not lines and not self._sources:
            lines.append(self.one_track_text())
        self.mix_hint.setText("\n".join(lines))
        self.mix_hint.setVisible(bool(lines))

    def sound_notes(self) -> list:
        """FSC-0076: a sentence for each source that is off otherwise, has no switch here and is in the sound all the same."""
        there = {s for path, info in self._used() if not isinstance(self._mask(path), obsrec.Named)       # (one_track_text)
                 for s in self._mixed_in(path, info)}
        return [_("Eine Tonspur: {source} ist hier mit drin, obwohl du es sonst ausschaltest.", source=_(SOURCE_LABELS[s]))
                for s in obsrec.SOURCES if s in there]

    def one_track_text(self) -> str:
        """Why there are no switches."""
        if not self._all_own():
            return _(ONE_TRACK)
        return _("Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste.") if self._has_sound else \
            _("Diese Aufnahme hat keinen Ton.")

    def _mixed_in(self, path, info) -> list:
        """The sources that are off and without a switch, but in what is taken of ``path`` (obsrec.mixed_in). Of a clip whose sound
        is certain nothing is said: it was made of what was chosen – unless that was changed in this window."""
        mask, off = self._mask(path), self._off()
        if self._masks_of.get(path, (None, False))[1]:
            off &= self._sound_set
        return [s for s in obsrec.mixed_in(info.audio_tracks, self.mix(), mask) if s in off and s not in self._sources]

    def _off(self) -> set:
        """The sources that are switched off, whether there is a switch for them now or not."""
        return {s for s in obsrec.EVERY_SOURCE if not self._is_on(s) or self._level(s) <= 0}

    def _plays_quiet(self) -> bool:
        """FSC-0076: an instant clip that plays silent (obsrec.Behind) is opened as it is: its sound comes back with
        „Ton der Aufnahme“. FSC-0099: so is a recording made without OBS when nobody knows what is on its tracks and a source
        is off."""
        return self._own_lost() or isinstance(self._mask(self.path), obsrec.Behind) and not getattr(self, "_montage", False)

    def _own_lost(self) -> bool:
        """… and that is so now, in a window that is no montage (which asks: _heard)."""
        mask = self._mask(self.path)
        return (isinstance(mask, obsrec.Named) and not mask.fits(self.info.audio_tracks)
                and not self._off().isdisjoint(obsrec.NAMED_SOURCES) and not getattr(self, "_montage", False))

    def _mix_slid(self, key):
        self.mix_values[key].setText(f"{self.mix_sliders[key].value()} %")
        if not self.mix_sliders[key].isSliderDown():              # keyboard / wheel: no release comes
            self._mix_changed()

    def mix(self):
        """{source: volume} for cut()/sound_wav() – None when the recording has no tracks to pick from (and its one is on)."""
        if self._muted and self._has_sound:
            return dict.fromkeys(obsrec.SOURCES, 0.0)
        if not self._sources:
            return None
        return {k: (self.mix_sliders[k].value() / 100.0 if self.mix_boxes[k].isChecked() else 0.0)
                for k in obsrec.EVERY_SOURCE if k in self._sources}

    def _mix_changed(self, *_a):
        """What was changed here goes into the settings, and only that: another window may have changed the rest."""
        if not self._sources:
            return
        if obsrec.PC in self._sources:                            # from now on what its own switch says
            self._mix_on.setdefault(obsrec.PC, self._is_on(obsrec.PC))
            self._mix_vol.setdefault(obsrec.PC, 100)
        for setting, have, shown in (("clip_mix_on", self._mix_on, {k: b.isChecked() for k, b in self.mix_boxes.items()}),
                                     ("clip_mix_vol", self._mix_vol, {k: s.value() for k, s in self.mix_sliders.items()})):
            new = {k: v for k, v in shown.items() if k in self._sources and v != have[k]}
            if new:
                have.update(new)
                self._sound_set.update(new)
                self._setting(setting, {**(have if self.mix_now is None else self.mix_now(setting) or {}), **new})
        self._mix_note()
        self._show_size()
        if self.playing and self._sound_wanted():                 # hear the change at once
            self._heard_anew()

    def _one_track(self) -> bool:
        return not self._sources and self._has_sound

    def _mask(self, path) -> int:
        """FSC-0076: which OBS tracks ``path`` has, as the index says (obsrec.track_sources), 0 = not known."""
        if path not in self._masks and self.sound_known is not None:
            at = obsrec._idents(path)[0]
            self._masks[path], certain = self._mask_now(path)
            self._masks_of[path] = at, certain
        return self._masks.get(path, 0)

    def _mask_now(self, path) -> tuple:
        """(which tracks the index says now, is it a clip with a certain sound). FSC-0099: where it says nothing, what the file
        calls its tracks – good for the switches, no proof for an upload."""
        kind, proof, *more = self.sound_known(path) or ("", 0)
        if kind == "clip":
            self._within[path] = more[1] if len(more) > 1 else ()
        return (proof, False) if kind == "round" else ((more[0] if more else 0) or self._titled(path), kind == "clip" and proof is True)

    def _titled(self, path):
        infos = dict(zip(getattr(self, "sources", None) or (), getattr(self, "infos", None) or ()))
        titles = getattr(self.info if path == self.path else infos.get(path), "titles", ())
        return obsrec.named(titles) if titles else 0

    def _masks_follow(self):
        """Before an export: a recording the index says other tracks of by now is taken by those, in the mix and in the question
        about it (_heard) – but its sound is not certain any more. What the index no longer says stays as it was."""
        for path in self._masks if self.sound_known is not None else ():
            now = self._mask_now(path)[0]
            if now and (type(now), now) != (type(self._masks[path]), self._masks[path]):
                self._masks[path] = now
                self._moved.add(path)
                if path == self.path:
                    self._own = obsrec.track_sources(self.info.audio_tracks, now)
        self._tracks_follow()

    def _used(self) -> list:
        """[(recording, its info)] of what the clip is made of now."""
        return [(self.path, self.info)]

    def _tracks_now(self) -> tuple:
        """(the sources there are switches for, is there any sound, is it the window's recording alone)."""
        return self._own, self.info.audio_tracks > 0, True

    def _tracks_follow(self):
        """The switches are those of the recordings the clip is made of now. FSC-0099: where they went because nobody knows any more
        what is on the tracks, the clip is silent, as if it was opened now."""
        lost, self._lost = self._lost, self._own_lost()
        if self._lost and not lost:
            self._muted = True
            self._mix_fill()
        now = self._tracks_now()
        if now != (self._sources, self._has_sound, self._alone):
            self._sources, self._has_sound, self._alone = now
            self._quiet_follow()
        else:
            self._mix_note()

    def _quiet_follow(self):
        """What is silent in the window's recording may be heard in another one: said only while there is no other."""
        self._silent, self._absent = self._own_quiet if self._alone else (set(), set())
        self._mix_fill()

    def _heard(self, purpose=None) -> dict:
        """1.62.9: {recording (its whole path): (sources, others, which file lies there)}: what is off may be heard there all the
        same – a montage has one mix, a recording may have only one track, or (FSC-0076) nobody knows what is on its tracks –,
        and the ``others`` are on, but the recording has them on no track of their own. What is off counts without a switch
        for it too. Not in an export without sound (a GIF, „Ton der Aufnahme“ off). At last: is it an instant clip that plays
        silent (obsrec.Behind), whose sound a montage would bring back unasked – whatever is on here?"""
        mix, heard = self.mix(), {}
        montage = getattr(self, "_montage", False)
        if self._export_as(purpose)[0] == "gif" or mix is None and not montage or self._muted:
            return heard
        off = self._off()
        whole = None if mix is None else {**dict.fromkeys(off, 0.0), **obsrec.with_pc(mix)}
        for p in self.edit_plan().parts:
            if p.hold > 0:
                continue
            at, n = self._src_path(p), self._src_info(p).audio_tracks
            mask = self._mask(at)
            within = obsrec.own_within(n, mix, mask, self._within.get(at, ())) if not isinstance(mask, obsrec.Named) else ()
            sources = (tuple(dict.fromkeys([*obsrec.heard_anyway(n, whole, mask), *obsrec.switched_off(within, mix)])),
                       tuple(obsrec.not_there(n, mix, set(obsrec.SOURCES) - off, mask)))
            if mix is None and isinstance(mask, obsrec.Named) and not mask.fits(n):       # its first track is taken, whatever it is
                sources = tuple(s for s in obsrec.NAMED_SOURCES if s in off), ()
            back = montage and not sources[0] and isinstance(mask, obsrec.Behind) \
                and obsrec.audio_graph(n, mix, mask=mask)[1] is not None
            if any(sources) or back:
                path = os.path.abspath(at)
                heard[path] = (*sources, obsrec._idents(path)[0], back)
        return heard

    @staticmethod
    def _heard_question(heard: dict) -> str:
        """The question about ``heard`` in words – shortened: two of them may read alike."""
        by_sources, lines = {}, []
        for k in (0, 1, 3):
            for path, about in heard.items():
                if about[k]:
                    by_sources.setdefault((k, () if k == 3 else about[k]), []).append(os.path.basename(path))
        for (k, sources), names in by_sources.items():
            more = " " + _("… und {n} weitere", n=len(names) - 3) if len(names) > 3 else ""
            said = {"files": ", ".join(names[:3]) + more, "sources": ", ".join(_(SOURCE_LABELS[s]) for s in sources)}
            if k == 3:
                lines.append(_("{files} ist stumm, weil sich der Ton nicht sicher trennen liess. Beim Export wäre er wieder zu hören, "
                               "auch was für diesen Clip ausgeschaltet war.", files=said["files"]))
                continue
            lines.append(_("Keine eigene Spur in {files}, von dort darum nicht im Clip: {sources}.", **said) if k else
                         _("In {files} lässt sich der Ton nicht trennen. Ausgeschaltet, dort aber vielleicht noch zu hören: {sources}.",
                           **said))
        return "\n".join(lines)

    def _heard_yes_text(self, heard: dict) -> tuple:
        """The button that says yes to it, and its info text. Beside other recordings the source may be heard from those."""
        if len(self._used()) > 1 or any(about[0] or about[3] for about in heard.values()):
            return _("Trotzdem exportieren"), ""
        return _("Ohne diesen Ton exportieren"), _("Exportiert den Clip, die genannten Quellen fehlen darin.")

    def _clip_sound_set(self, on):
        """FSC-0080: the sound of a recording with one track goes into the clip or not. It belongs to this clip – the big editor
        gets it (sound_over), its project keeps it –, the next one has its sound again."""
        self._muted = not on
        self._sound_set.add("clip")
        if self._sources:                                         # others joined it: their switches count again
            self._mix_fill()
        else:
            self._mix_note()
        self._show_size()
        self._changed()
        if self.playing and self._sound_wanted():
            self._heard_anew()

    def _heard_anew(self):
        """What plays goes on with the sound that is chosen now."""
        back = self._play_to
        self._stop_player()
        self._play_to = back
        self.toggle_play()

    def _setting(self, key, value):
        if self.on_setting:
            self.on_setting(key, value)
        if key in CONTENT_SETTINGS:
            self._changed()

    def _changed(self):
        """1.18.1: the project's content may have changed (the big editor saves it – editorproject)."""

    # ---- censoring (1.7.2)
    def _censor_args(self) -> dict:
        if self._censor_on and self.preview.boxes:
            return {"censor": [tuple(b) for b in self.preview.boxes], "censor_style": self._censor_style}
        return {}

    def _names_free(self) -> bool:
        """No box lies on the survivor list: what is called "hide names" would leave them readable."""
        return not self._hid_already() and clipedit.names_share(self.preview.boxes, self.info.width, self.info.height) < NAMES_TOUCHED

    def _hid(self, path) -> bool:
        return self.hid_now is not None and self.hid_now(path)

    def _hid_already(self) -> bool:
        """All this is made of are exports that hid every place of a name themselves: nothing is left to hide."""
        paths = set(map(self._src_path, self.edit_plan().parts))
        return bool(paths) and all(map(self._hid, paths))

    def _names_moved(self, edit, mode) -> bool:
        """FSC-0131: the names lie elsewhere in this export than in the recording. With hidden names it hides every place of a name
        itself then (_name_places). Else only the boxes are in it, and the upload hides the places in a copy: a box on the list alone
        is no proof (FSC-0126), the name at the top is seen while watching, and with a smaller HUD the last name lies below the list."""
        from . import uploadcover
        return mode != "gif" and (mode == "shorts" or not uploadcover.as_recorded(
            edit, (self.info.width or 16, self.info.height or 9), self._content))

    def _name_places(self, paths, job) -> dict | None:
        """{recording: its places} for that export (its thread; every recording is looked at once), None = they were not found."""
        from . import uploadcover
        for path in paths:
            if path in self._places:
                continue
            try:
                self._places[path] = uploadcover.export_places(path, clipedit.probe(path, self.ffmpeg).duration, self.ffmpeg, job.run_out)
            except (uploadcover.CoverError, OSError, ValueError) as e:
                log.info("Namensstellen für den Export nicht gefunden: %s", e if isinstance(e, uploadcover.CoverError) else type(e).__name__)
                return None
        return {p: self._places[p] for p in paths}

    def _labels_boxes(self) -> bool:
        """FSC-0080: remembered boxes carry a label here."""
        return True

    def _boxes_to_check(self):
        """FSC-0086: nobody knows for which picture format a box of older versions was made – the user sees it."""
        if self._labels_boxes() and self._keep.unsure():
            self.status.setText(_("Ein gemerkter Kasten stammt aus einer älteren Version – bitte prüfen, ob er hier richtig liegt. "
                                  "Einmal verschoben gilt er für jedes Bildformat."))

    def _kept_list(self) -> list:
        """The entries (keptboxes.remembered)."""
        return keptboxes.remembered(self.kept_now() if self.kept_now is not None else self._kept)

    def _keep_boxes(self, kept, new):
        if new != kept:
            self._kept = new
            boxes, formats = keptboxes.saved(new)
            self._setting("clip_censor_formats", formats)
            self._setting("clip_censor_boxes", boxes)

    def _boxes_changed(self):
        before, after = self._boxes_seen, [list(b) for b in self.preview.boxes]
        kept = self._kept_list()
        # 1.65 (user: "die sind wieder von alleine gekommen obwohl ich die entfernt habe"): taken away it is gone for the clips
        # after this one too; for this one only is an entry of the box's menu (_this_clip_only). What an AI takes out stays remembered.
        # One that was not remembered when the clip was opened (put there now, a project's) goes by whose it is (KeptBoxes).
        gone = [b for b in before if b not in after and len(b) == 4 and self._keep.near(self._keep.known, b)] if len(after) < len(before) else []
        forget = bool(gone) and self.preview.took_away and not self._this_clip_only
        new = self._keep.change(kept, before, after, forget)
        if any(self._keep.near(new, b) for b in gone):
            self.status.setText(_("Kasten nur in diesem Clip entfernt – beim nächsten ist er wieder da."))
        elif forget:
            self.status.setText(_("Kasten entfernt, auch für die nächsten Clips."))
        self._boxes_seen = after
        there = [keptboxes.place(b) for b in after]
        self._boxes_given = [p for p in self._boxes_given if p in there]           # FSC-0080: set there again it is a new one
        self._keep_boxes(kept, new)
        if after:
            self._hiding_answered()

    # ---- FSC-0080: a yes counts for what was asked about
    def _asks_about(self, made_of, *what):
        """A question comes up before a file is written: ``made_of(*what)`` = all that goes into it, as it is now."""
        self._question = made_of, what, made_of(*what)

    def _as_asked(self) -> bool:
        """Their yes: is it still the same file? Else nothing is written, the status says so."""
        made_of, what, then = self._question
        if made_of(*what) == then:
            return True
        self.status.setText(_("Der Schnitt hat sich inzwischen geändert – bitte noch einmal."))
        return False

    def _clip_of(self, purpose=None) -> tuple:
        """What an export for ``purpose`` is made of: the cut, the recordings, the format, the sound and what is hidden."""
        edit, (mode, target) = self.edit_plan(), self._export_as(purpose)
        files = [self._src_path(p) for p in edit.parts]
        return (edit, files, obsrec._idents(*files), mode, target or self._target_mb, self.gif_box.currentData(), self._encoding,
                self.mix(), self._censor_args())

    def _still_of(self, t, part=None) -> tuple:
        """The same for the picture at ``t``."""
        path = self._src_path(part)
        return t, path, obsrec._idents(path), self.edit_plan().crop, self._censor_args()

    def _unhidden(self, again, made_of, *what) -> bool:
        """FSC-0080: names are to be hidden and there is no box: nothing is written, the user is asked. ``again`` does what was
        to be done, after their yes to what is not hidden (_asks_about)."""
        if self._censor_on and not self.preview.boxes and not self._hid_already():
            self._asks_about(made_of, *what)
            self._ask_hiding(again)
            return True
        self._hiding_answered()
        return False

    def _ask_hiding(self, again):
        raise NotImplementedError

    def _hiding_answered(self):
        """That question is over: something hides them now, or nothing is to be hidden any more."""
        self._show_size()

    def _boxes_went(self, before, back: bool):
        """FSC-0080: undo (``back``) or redo took the boxes from ``before`` to where they are now: the remembered ones follow."""
        kept = self._kept_list()
        self._keep_boxes(kept, self._keep.went(kept, before, self.preview.boxes, back))

    def hand_over(self, kept, on: bool) -> dict:
        """FSC-0080: how „Grosser Editor …“ opens this clip: with what is hidden here, and what was remembered elsewhere (``kept``
        = the setting of now, ``on`` = hiding is switched on there) since this one was opened."""
        known, own = self._keep.known, [] if self._part is None else [self._part]
        there = known + [keptboxes.entry(b) + own for b in self.preview.boxes if len(b) == 4]   # drawn here: once, as drawn
        return {"censor_boxes": [list(b) + own for b in self.preview.boxes]
                + [e for e in kept if not self._keep.near(there, keptboxes.here(e, self._part))],
                "kept_known": known + kept, "censor_on": on or self._censor_on, "censor_style": self._censor_style}

    def boxes_over(self) -> tuple:
        """FSC-0080: … and the boxes made here that no other window took yet, as drawn; whether hiding is to be on there (for
        them, or since it was switched on here); what the other window calls once it has them."""
        new = [list(b) for b in self.preview.boxes if keptboxes.place(b) not in self._boxes_given]
        places = [keptboxes.place(b) for b in self.preview.boxes]

        def taken(said=self._censor_set):
            """Only what went over: what was done here since is still to come."""
            there = [keptboxes.place(b) for b in self.preview.boxes]
            self._boxes_given = [p for p in self._boxes_given + places if p in there]
            self._censor_said = max(self._censor_said, said)
        return new, self._censor_on and bool(new or self._censor_set > self._censor_said), taken

    def sound_over(self) -> tuple:
        """FSC-0080: … and with what sound (take_over): what is on, how loud, which of it was chosen here since another window
        took it – the rest is what the last clip had –, and what the other window calls once it has it."""
        def now():
            return ({**{k: self._is_on(k) for k in obsrec.EVERY_SOURCE}, "clip": not self._muted},       # (FSC-0099: the PC's too:
                    {k: self._level(k) for k in obsrec.EVERY_SOURCE})                                # it may have a switch there)
        on, vol = now()
        chosen = set(self._sound_set)

        def taken():
            """Only what went over, as in boxes_over."""
            on2, vol2 = now()
            self._sound_set -= {k for k in chosen if (on.get(k), vol.get(k)) == (on2.get(k), vol2.get(k))}
        return on, vol, chosen, taken

    # ---- threads
    def _start_threads(self):
        b = self.bridge
        b.frame.connect(self._show_frame)
        b.played.connect(self._from_player)
        b.thumb.connect(self.timeline.set_thumb)
        b.thumb.connect(self._thumb_loaded)
        b.strip_done.connect(lambda: self._loaded("strip"))
        b.ended.connect(self._player_ended)
        b.saved.connect(self._saved)
        b.save_turn.connect(self._save_turn)
        b.save_again.connect(self._save_again)
        b.save_progress.connect(self._save_progress)
        b.still.connect(self._still_saved)
        b.sound.connect(self._sound_ready)
        b.chunk.connect(self._chunk_ready)
        b.silent.connect(self._sound_failed)
        b.levels.connect(self._show_levels)
        b.content.connect(self._content_found)
        b.encoders.connect(self._encoders_known)
        if self._avail is None and self.ffmpeg:
            encoders.detect_async(self.ffmpeg, b.encoders.emit)
        # 1.57.167 (measured on a recording not read before, USB SSD: the strip 7.4 s alone, 10.3 s beside the levels
        # and the waveform, which each read the whole file): those wait until the strip is there (_strip_wait)
        self._strip_over = threading.Event()
        threading.Thread(target=self._scrub_loop, name="clip-scrub", daemon=True).start()
        if any(i >= 0 for i in self._own.values()):
            threading.Thread(target=self._level_loop, name="clip-levels", daemon=True).start()
        threading.Thread(target=self._thumb_loop, name="clip-thumbs", daemon=True).start()
        threading.Thread(target=self._key_loop, name="clip-keys", daemon=True).start()
        self._extra_threads()

    def _extra_threads(self):
        """A subclass starts what else it needs (the editor: the waveform)."""

    def _src_path(self, part=None) -> str:
        """1.22: the recording ``part`` comes from (a montage has several; here always the one)."""
        return self.path

    def _src_info(self, part=None):
        return self.info

    def _scrub(self, t: float, quick: bool | None = None, vf=None, part=None, seen=None):
        """Ask the scrub thread for the picture at source second ``t`` (1.19: ``vf`` = the clip's effects; 1.22:
        of ``part``'s recording; FSC-0039: ``seen`` = the part of its picture that ``vf`` leaves)."""
        size = self._play_size(part)
        still = (self._src_info(part).fps or 30.0) if getattr(part, "hold", 0) > 0 else 0.0
        self._asked_no += 1
        shown = Shown(t, getattr(part, "src", 0), seen, self._short_view, still, no=self._asked_no, fit=self._fit_shown(part))
        self._key_show(t, tuple(vf or ()), size, self._src_path(part), self._src_info(part), shown)
        with self._scrub_lock:
            self._want = (t, self._first_look if quick is None else quick, tuple(vf or ()), size,
                          self._src_path(part), self._src_info(part), shown)
            self._first_look = False
            self._scrub_lock.notify()

    KEY_JUMP_S = 0.5                                   # a moment this far from the last one asked for is a jump

    def _key_show(self, t, vf, size, path, info, shown=None):
        """1.57.168: a jump (a click on the timeline, dragging the playhead) shows the key picture before ``t`` at
        once – small and up to a key-frame interval early – and the exact picture takes its place when the scrub
        thread has read it (~0.5 s at 3440×1440). Not for a step beside the last moment (those pictures are read
        ahead), not with effects or a short's canvas (the key picture has neither), only the window's own recording;
        until its exact picture is there, pictures of earlier wishes are not drawn any more (_show_frame)."""
        last, self._asked_t = self._asked_t, t
        self._key_shown = None
        if vf or size is not None or path != self.path or self.playing \
                or (last is not None and abs(t - last) < self.KEY_JUMP_S):
            return
        with self._frames_lock:
            if (path, vf, size, clipedit.frame_key(t, info.fps)) in self._frames:
                return                                  # the exact picture is at hand
        with self._key_lock:
            i = clipedit.key_before(self._key_times, t)
            jpeg, at = (self._key_pics[i], self._key_times[i]) if i is not None else (None, None)
        if jpeg is None:
            return
        try:
            import io
            from .pictures import open_picture
            img = open_picture(io.BytesIO(jpeg)).convert("RGB")
        except (OSError, ValueError):
            return
        self._key_shown = t
        same = clipedit.frame_key(at, info.fps) in (clipedit.frame_key(t, info.fps), clipedit.frame_key(round(t, 3), info.fps))
        self._paint(img, path, shown and shown._replace(t=at, still=shown.still if same else 0.0))     # (a still's own picture)

    def _key_loop(self):
        """The key pictures of the recording, after the strip (the cache of an earlier opening, else read now –
        kept when the file was read to its end – 1.57.173: every stretch of it, and no picture left out; before, a
        stretch whose ffmpeg broke off left a gap for good)."""
        import bisect
        self._strip_wait()
        if self._closed or not self.info.ok or not self.ffmpeg:
            return
        kept = clipedit.keys_cached(self._analysis_dir, self.path)
        if kept is not None:
            with self._key_lock:
                if not self._closed:
                    self._key_times, self._key_pics = kept
            return
        whole, over = [], False
        while not whole and self._round_over():
            halt = _Halt(self)
            for t, jpeg in clipedit.key_pictures(self.path, self.info, self.ffmpeg, stop=halt.is_set,
                                                 whole=lambda: whole.append(True)):
                with self._key_lock:
                    if self._closed:
                        break
                    i = bisect.bisect_left(self._key_times, t)
                    if i < len(self._key_times) and self._key_times[i] == t:
                        continue
                    if len(self._key_times) >= clipedit.SCRUB_MAX:
                        over = True
                        continue
                    self._key_times.insert(i, t)
                    self._key_pics.insert(i, jpeg)
            if not halt.round:
                break
        if whole and not over and not self._closed:
            with self._key_lock:
                times, pics = list(self._key_times), list(self._key_pics)
            clipedit.keys_keep(self._analysis_dir, self.path, times, pics)

    def _scrub_loop(self):
        while not self._closed:
            with self._scrub_lock:
                while self._want is None and self._ahead is None and not self._closed:
                    self._scrub_lock.wait(0.5)
                want, self._want = self._want, None
                ahead = None
                if want is None:
                    ahead, self._ahead = self._ahead, None
            if want is None:
                if ahead is not None and not self._closed:
                    self._ahead_read(*ahead)
                continue
            t, quick, vf, size, path, info, shown = want
            if shown is not None and shown.still:       # a still: the very picture the export holds, never one of _frames
                held = path, vf, size, f"{t:.3f}"       # FSC-0068: the one read last is kept (0.4 s each at 3440×1440)
                img = self._held[1] if self._held is not None and self._held[0] == held else clipedit.frame_at(
                    path, t, clipedit.PREVIEW_H, info, self.ffmpeg, vf=vf, size=size, held=True)
                if img is not None and not self._closed:
                    self._held = held, img
                    self.bridge.frame.emit(t, img, path, shown)
                continue
            key = clipedit.frame_key(t, info.fps)
            with self._frames_lock:
                cached = self._frames.get((path, vf, size, key))
                if cached is not None:                  # 1.40: seen a moment ago (stepping, back and forth)
                    self._frames.move_to_end((path, vf, size, key))
            if cached is not None:
                self._last_key = key
                if not self._closed:
                    self.bridge.frame.emit(t, cached, path, shown)
                continue
            if quick:                                   # 1.8.3: the key frame at once (~40 ms), the exact frame after
                img = clipedit.frame_at(path, t, clipedit.PREVIEW_H, info, self.ffmpeg, keyframe=True, vf=vf,
                                        size=size)
                if img is not None and not self._closed:
                    self.bridge.frame.emit(t, img, path, shown and shown._replace(t=None, still=0.0))
                with self._scrub_lock:
                    if self._want is not None:          # a newer wish meanwhile: that one, not this exact frame
                        continue
            self._scrub_burst(t, key, vf, size, path, info, shown)

    def _read_ahead(self, t: float, vf=None, part=None):
        """1.57.169: the pictures from source second ``t`` on are read into the cache of exact pictures without
        being shown (the editor: the moment under the mouse on the timeline) – a jump there finds its picture at
        hand. Only while nothing is asked for; a wish or a newer moment ends the read."""
        with self._scrub_lock:
            self._ahead = (t, tuple(vf or ()), self._play_size(part), self._src_path(part), self._src_info(part))
            self._scrub_lock.notify()

    def _ahead_read(self, t, vf, size, path, info):
        key = clipedit.frame_key(t, info.fps)
        with self._frames_lock:
            if (path, vf, size, key) in self._frames:
                return
        for k, img in clipedit.frames_from(path, t, clipedit.BURST, clipedit.PREVIEW_H, info, self.ffmpeg, vf=vf,
                                           size=size, stop=lambda: self._closed or self._want is not None
                                           or self._ahead is not None):
            with self._frames_lock:
                if not self._closed:
                    self._frames[(path, vf, size, k)] = img
                while len(self._frames) > self.FRAMES_KEPT:
                    self._frames.popitem(last=False)

    FRAMES_KEPT = 40                                   # 1.40: ~60 MB of 540p pictures

    def _scrub_burst(self, t, key, vf, size, path, info, shown=None):
        """1.40: the exact picture at ``t`` and the pictures next to it in one ffmpeg run (clipedit.frames_from) –
        stepping on is instant then; stepping back (the last picture shown was later) reads the ones before ``t``.
        The wanted picture is shown as soon as it is decoded; a wish far away ends the run."""
        fps = info.fps or 30.0
        back = self._last_key is not None and key < self._last_key
        first = max(0, key - (clipedit.BURST - 1)) if back else key
        span = range(first, first + clipedit.BURST)

        def moved_away():
            w = self._want
            return self._closed or (w is not None and clipedit.frame_key(w[0], w[5].fps) not in span)
        done = False
        for k, img in clipedit.frames_from(path, first / fps if back else t, clipedit.BURST, clipedit.PREVIEW_H, info,
                                           self.ffmpeg, vf=vf, size=size, stop=moved_away):
            with self._frames_lock:
                if not self._closed:
                    self._frames[(path, vf, size, k)] = img
                while len(self._frames) > self.FRAMES_KEPT:
                    self._frames.popitem(last=False)
            if k == key and not self._closed:
                done = True
                self._last_key = key
                self.bridge.frame.emit(t, img, path, shown)
        if not done and not moved_away():               # the run ended early: the single picture as before
            img = clipedit.frame_at(path, t, clipedit.PREVIEW_H, info, self.ffmpeg, vf=vf, size=size)
            if img is not None:
                self._last_key = key
                self.bridge.frame.emit(t, img, path, shown)

    def _strip_wait(self):
        """A thread that reads the whole file waits for the strip (at most clipedit.STRIP_FIRST_S, or the close)."""
        end = time.monotonic() + clipedit.STRIP_FIRST_S
        while not self._closed and time.monotonic() < end and not self._strip_over.wait(0.2):
            pass

    def _round_runs(self) -> bool:
        return self.round_now is not None and bool(self.round_now())

    def _round_over(self) -> bool:
        """A thread that reads the whole file waits for the end of a running round; False = the window is closed."""
        while not self._closed and self._round_runs():
            self._cancel.wait(1.0)
        return not self._closed

    def _level_loop(self):
        self._strip_wait()
        while self._round_over():
            halt = _Halt(self)
            levels = clipedit.track_levels(self.path, self.info.audio_tracks, self.ffmpeg, cancel=halt,
                                           cache_dir=self._analysis_dir)
            if levels and not self._closed:
                self.bridge.levels.emit(levels)
            if levels or not halt.round:
                return

    def _show_levels(self, levels):
        """1.8.18: mark the sources whose own track is silent (a 1.8.5 file's Discord has no track of its own)."""
        silent = {k for k, i in self._own.items()
                  if i >= 0 and levels.get(i) is not None and levels[i] <= clipedit.SILENT_DB}
        absent = {k for k in silent if self._recorded is not None and k not in self._recorded}
        self._own_quiet = silent - absent, absent
        if silent - absent:
            log.info("Clip: stille Spuren: %s", ", ".join(sorted(silent - absent)))
        self._quiet_follow()

    def _thumb_loop(self):
        try:
            self._thumbs_read()
        finally:
            self._strip_over.set()

    def _thumbs_read(self):
        times = clipedit.thumb_times(self.info.duration, self.timeline.n_thumbs)
        n = len(times)
        kept = clipedit.strip_cached(self._analysis_dir, self.path, n)     # 1.57.110: the strip of an earlier opening
        if kept is not None:
            pics, box = kept
            for i in range(n):
                if self._closed:
                    return
                self.bridge.thumb.emit(i, pics[i])
            if box is not None and not self._closed:
                self.bridge.content.emit(box)
            if not self._closed:
                self.bridge.strip_done.emit()
            return
        got = {}                                     # 1.7.1: one ffmpeg run for the whole strip (key frames only)
        for i, img in clipedit.thumb_strip(self.path, times, clipedit.THUMB_SRC_H, self.info, self.ffmpeg,
                                           stop=lambda: self._closed):
            got[i] = img
            self.bridge.thumb.emit(i, img)
        for i, t in enumerate(times):                # whatever the run did not deliver: the old way
            if self._closed:
                return
            if i in got:
                continue
            img = clipedit.frame_at(self.path, t, clipedit.THUMB_SRC_H, self.info, self.ffmpeg)
            if img is not None and not self._closed:
                got[i] = img
                self.bridge.thumb.emit(i, img)
        box = self._find_content(times, got)
        if not self._closed:
            self.bridge.strip_done.emit()
            clipedit.strip_keep(self._analysis_dir, self.path, n, got, box)

    def _find_content(self, times, got):
        """1.12.6 (thread, PIL only): black borders from the strip's pictures, the edges on one sharper picture –
        the strip picture with the most game in it, fetched again at preview size (key frame, ~40 ms)."""
        box = clipedit.content_box(got.values())
        if box is None or self._closed:
            return None
        best = max(got, key=lambda i: sum(got[i].convert("L").point(lambda v: v > clipedit.CONTENT_DARK and 255)
                                          .histogram()[255:]))
        sharp = clipedit.frame_at(self.path, times[best], clipedit.PREVIEW_H, self.info, self.ffmpeg, keyframe=True)
        box = clipedit.refine_box(box, sharp)
        if not self._closed:
            self.bridge.content.emit(box)
        return box

    # ---- loading screen (1.8.3)
    def _thumb_loaded(self, _i, _img):
        self._load_state["thumbs"] += 1
        self._loaded(None)

    def _loaded(self, what):
        """A piece arrived (the first picture, the whole strip); the screen shows the count and goes when all is in."""
        if what:
            self._load_state[what] = True
        if self.loading is None or self.loading.finished:
            return
        st = self._load_state
        n = min(self.timeline.n_thumbs, st["thumbs"]) + (1 if st["frame"] else 0)
        self.loading.progress(n, _("{n} von {total} Bildern", n=n, total=self.timeline.n_thumbs + 1))
        if st["frame"] and st["strip"]:
            self.loading.finish()

    def resizeEvent(self, e):
        if self.loading is not None:
            self.loading.setGeometry(self.rect())
        super().resizeEvent(e)

    # ---- pictures
    def _show_frame(self, t, img, path=None, shown=None):
        late = shown is not None and 0 < shown.no <= self._played_no       # FSC-0064: asked for before the playback
        if not self.playing and not late and (self._key_shown is None or abs(t - self._key_shown) < 1e-6):
            self._paint(img, path, shown)       # 1.57.168: not an earlier wish's picture over the key picture
        self._loaded("frame")

    def _from_player(self, player, t, img, path, shown):
        """FSC-0045: a picture still queued when its playback was stopped and the next one began is not that one's."""
        if player is self.player:
            self._show_played(t, img, path, shown)

    def _show_played(self, t, img, path=None, shown=None):
        if self.playing:
            self._played_at(t)
            part = seg_part(self._seg) if self._seg is not None else None
            self.preview.set_now(self._seg_source(t), getattr(part, "src", 0))
            self._show_pos()
            self._paint(img, path, shown)
            self._sound_start()
            if self._chunks and getattr(self.player, "slow", False):
                self._sound_late()

    def _paint(self, img, path=None, shown=None):
        """FSC-0039: ``path`` = the recording the picture is of, ``shown`` = its second and the part of its picture."""
        self.preview.set_frame(_qimage(img), path, shown)

    # ---- playback
    def _sound_wanted(self) -> bool:
        return self.sound_box.isChecked() and os.name == "nt" and self._volume > 0

    def toggle_play(self):
        if self.playing:
            self._play_to = None
            self._stop_player()
            return
        segs = self._segments()
        if not segs:
            return
        self.playing, self._played_no = True, self._asked_no
        self._show_playing(True)
        self._queue = list(segs)
        self._next_segment()

    def _next_segment(self):
        """Start the next stretch of the queue (sound first when wanted, then the frames)."""
        if not self._queue:
            self._finish_playing()
            return
        self._seg = seg = self._queue.pop(0)
        start, end, speed, _out = seg[:4]
        part = seg_part(seg)
        if part is not None and part.hold > 0:                  # 1.19: a still – no sound, one picture held
            self._run_hold(seg)
            return
        back = bool(part is not None and part.reverse)
        if self._sound_wanted():
            # 1.55.8 (P-1): the sound in pieces – the picture waits for the first one only, the next ones are made
            # while it plays (until 1.55 the whole stretch first: 2–9 s and up to 423 MB for an uncut round)
            self._chunks = clipedit.sound_chunks(start, end, speed, back)
            self._chunk_round += 1
            if not self._chunks:                                # nothing left of the stretch: no sound to make
                self._run_player(seg)
                return
            a, b, _off = self._chunks[0]
            job, rnd = self._sound_job(seg, a, b, 0.0), self._chunk_round
            threading.Thread(target=lambda: self.bridge.sound.emit(job(), start, rnd), name="clip-sound",
                             daemon=True).start()
        else:
            self._run_player(seg)

    def _sound_job(self, seg, a, b, off):
        """1.55.8: a function (for a thread) that makes the sound of source ``a``..``b`` of stretch ``seg`` – ``off``
        output seconds after its start (the own track A2 under it from there)."""
        start, end, speed, _out = seg[:4]
        part = seg_part(seg)
        mix, n, vol, music = self.mix(), self._src_info(part).audio_tracks, self._volume, self._play_music(seg)
        if music is not None:                                   # (spec, output start, length, total) of this piece
            spec, w0, _wl, total = music
            music = (spec, w0 + off, (b - a) / max(speed, 1e-6), total)
        path, ffmpeg, back = self._src_path(part), self.ffmpeg, bool(part is not None and part.reverse)
        # the player plays the file as every other one does: of a silent instant clip the silent track, not what is behind it
        as_file = mix is None and getattr(self, "player_only", False) and not self.sharing
        mask = 0 if as_file else self._mask(path)
        bridge, rnd = self.bridge, self._chunk_round

        def job():
            try:
                return clipedit.sound_wav(path, a, b, ffmpeg, mix=mix, n_tracks=n, speed=speed, volume=vol, reverse=back,
                                          music=music, mask=mask, failed=lambda: bridge.silent.emit(rnd))
            except OSError:                                     # no temporary file to be had: the picture waits for an answer
                bridge.silent.emit(rnd)
                return None
        return job

    def _sound_failed(self, rnd):
        """FSC-0092: the playback ``rnd`` goes on without its sound."""
        self._sound_lost = rnd
        self._sound_say()

    def _sound_say(self):
        """… said once in this window, and only when the picture does play."""
        if self._sound_lost == self._chunk_round and self.playing and getattr(self.player, "pictured", False):
            self._tell_silent()

    def _tell_silent(self, why=SILENT_PREVIEW):
        if not self._sound_told:
            self._sound_told = True
            self.status.setText(_(why))

    def _sound_late(self):
        """FSC-0130: the picture comes more slowly than the sound runs, which cannot wait for it: no more sound in this stretch."""
        self._chunks_stop()
        self._hush()
        self._tell_silent(SLOW_PREVIEW)

    def _fetch_chunk(self, k):
        """1.55.8: make piece ``k`` of the playing stretch's sound in a thread (``chunk`` brings it back)."""
        if self._seg is None or not 0 < k < len(self._chunks):
            return
        a, b, off = self._chunks[k]
        job, rnd, bridge = self._sound_job(self._seg, a, b, off), self._chunk_round, self.bridge
        threading.Thread(target=lambda: bridge.chunk.emit(job(), rnd, k), name="clip-sound", daemon=True).start()

    def _chunk_ready(self, wav, rnd, k):
        """1.55.8: piece ``k`` is made – it starts when the sound before it ends (the first piece's clock: the pieces
        follow on as one WAV would, whatever the making took)."""
        if rnd != self._chunk_round or not self.playing or self._seg is None or self._chunk_next is not None:
            if wav:
                self._drop_wav(wav)
            return
        self._chunk_next = (k, wav)
        # 1.57.148 (CI under Python 3.12, twice on 03.12.2026: the third piece 10.5 ms before its moment): up to 3.12
        # time.monotonic ticks every 15.6 ms under Windows, so the clock read up to a tick early and the next piece
        # cut the end of the one before – perf_counter, and the wait rounded up, never down
        due = self._sound_t0 + self._chunks[k][2] - time.perf_counter()
        self._chunk_timer.start(max(0, math.ceil(due * 1000)))

    def _chunk_play(self):
        nxt, self._chunk_next = self._chunk_next, None
        if nxt is None or not self.playing:
            if nxt is not None and nxt[1]:
                self._drop_wav(nxt[1])
            return
        k, wav = nxt
        if wav:
            if self._play_wav(wav) is False:                    # stops the piece before (it is at its end)
                self._sound_failed(self._chunk_round)
            old, self._wav = self._wav, wav
            if old:
                self._drop_wav(old)
        self._fetch_chunk(k + 1)

    def _chunks_stop(self):
        """1.55.8: no further piece – the stretch ended or playback stopped; a piece made meanwhile is dropped."""
        self._chunk_round += 1
        self._sound_due = None
        self._chunk_timer.stop()
        self._chunks = []
        nxt, self._chunk_next = self._chunk_next, None
        if nxt is not None and nxt[1]:
            self._drop_wav(nxt[1])

    @staticmethod
    def _play_wav(wav) -> bool:
        try:
            import winsound
            winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except Exception:                                   # no sound device: the picture still plays
            return False
        return has_output()                                 # SND_ASYNC says nothing of it (measured: not even of a broken file)

    def _shown_part(self, part):
        """FSC-0039: ``part`` with the effects the preview shows while playing (the big editor's tools: no zoom)."""
        return part

    @staticmethod
    def _held_since(seg, t=None) -> float:
        """FSC-0045: how long the still of the stretch ``seg`` is held already where it starts, or at player time ``t``."""
        part = seg_part(seg)
        if part is None or part.hold <= 0:
            return 0.0
        return max(0.0, part.hold - (seg[5] if len(seg) > 5 else part.hold)) + (0.0 if t is None else t - seg[0])

    def _play_seen(self, seg, t, still: bool = False, part=None):
        """FSC-0039: the part of the recording's picture that _play_vf leaves in the one played at player time ``t``.
        FSC-0045: ``part`` = _shown_part when the player was started (the tools may have changed since)."""
        part = part if part is not None else self._shown_part(seg_part(seg))
        if part is None or not part.zoom:
            return None
        info = self._src_info(part)
        w, h = clipedit.scaled(info, clipedit.PREVIEW_H)
        return clipedit.preview_seen(part, w, h, self._seg_source(t, seg), still=still, at=self._held_since(seg, t), t0=seg[0])

    def _play_vf(self, part, t0, still: bool = False, at: float = 0.0) -> list:
        """The filters on the preview picture of ``part`` from source second ``t0`` (1.19: its effects; the big
        editor adds the short's canvas); ``at``: so far into a still."""
        if part is None:
            return []
        w, h = clipedit.scaled(self._src_info(part), clipedit.PREVIEW_H)
        return clipedit.preview_filters(self._shown_part(part), w, h, t0=t0, still=still, at=at)

    def _play_hides(self, part, t0) -> str:
        """FSC-0045: the filter that hides what is played of ``part`` from source second ``t0`` on (the big editor's short)."""
        return ""

    _short_view = False                                # 1.20: the preview shows the composed short (the big editor)

    def _play_size(self, part=None):
        """1.20: the size of the preview picture when its filters change it (the big editor: a short; FSC-0045: a montage's
        recording of another format), else None."""
        return None

    def _fit_shown(self, part):
        """FSC-0045: where the recording's picture lies in that (Shown.fit; the big editor's montage)."""
        return None

    def _play_music(self, seg):
        """1.21: the own audio track under a stretch's sound (the big editor's A2), else None."""
        return None

    def _seg_source(self, t, seg=None):
        """The second of the recording the picture played at player time ``t`` shows (1.19: backwards / still) – of
        ``seg``, else the stretch playing. FSC-0039: the one sum for the picture's part, the boxes and the drawings."""
        seg = seg if seg is not None else self._seg
        part = seg_part(seg) if seg is not None else None
        if part is None:
            return t
        if part.hold > 0:
            return part.start
        if not part.reverse:
            return t
        # the last picture of the stretch comes first: it begins one picture before the stretch's end
        fps = min(clipedit.FPS_CAP, self._src_info(part).fps or 30.0)
        return max(part.start, round(seg[1] - (t - seg[0]) - 1.0 / fps, 6))

    def _run_hold(self, seg):
        """1.19: a still in the preview – its picture once (with the clip's effects), the playhead runs on a timer
        for the still's (remaining) time, then the next stretch. FSC-0045: with a ride it is played like a stretch."""
        start, _end, _speed, _out = seg[:4]
        part = seg_part(seg)
        zoom = self._shown_part(part).zoom
        if zoom and zoom[0] != zoom[1]:
            self._run_player(seg)
            return
        left = seg[5] if len(seg) > 5 else part.hold
        holder = _Hold(left)
        self.player = holder
        vf = self._play_vf(part, start, still=True)
        path, info, ffmpeg, b, size = self._src_path(part), self._src_info(part), self.ffmpeg, self.bridge, \
            self._play_size(part)
        shown = Shown(start, part.src, self._play_seen(seg, start, still=True), self._short_view, info.fps or 30.0,
                      fit=self._fit_shown(part))

        def still():
            img = clipedit.frame_at(path, start, clipedit.PREVIEW_H, info, ffmpeg, vf=vf, size=size, held=True)
            if img is not None and not holder.stopped:
                b.played.emit(holder, start, img, path, shown)
        threading.Thread(target=still, name="clip-still", daemon=True).start()
        self._hold_timer.start()

    def _hold_tick(self):
        holder = self.player
        if not isinstance(holder, _Hold) or holder.stopped:
            self._hold_timer.stop()
            return
        done = time.monotonic() - holder.t0
        if self._seg is not None:
            self._played_at(self._seg[0] + min(done, holder.seconds))
        if done >= holder.seconds:
            holder.stop()
            self._hold_timer.stop()                             # before the next stretch, which may be a still again
            self._player_ended(holder)

    def _sound_ready(self, wav, start, rnd=None):
        # CR-005: a sound of an earlier playback (play – stop – play at the same second) is not this one's
        if not self.playing or self.player is not None or self._seg is None or abs(self._seg[0] - start) > 1e-6 \
                or (rnd is not None and rnd != self._chunk_round):
            if wav:
                self._drop_wav(wav)
            return
        self._wav = wav
        self._run_player(self._seg)
        self._sound_due = self.player                           # with its first picture (_sound_start)

    def _sound_start(self):
        """1.57.203: the first piece starts with the player's first picture – until then it started before ffmpeg
        did, and the sound ran ahead of the picture by that start (measured: 3440x1440 324 ms, 1080p 172 ms)."""
        pl = self._sound_due
        if pl is None or pl is not self.player or not getattr(pl, "pictured", False):
            return                                              # a picture of the player before it, still queued
        self._sound_due = None
        if self._wav and self._play_wav(self._wav) is False:
            self._sound_lost = self._chunk_round
        self._sound_say()
        self._sound_t0 = time.perf_counter()                    # 1.55.8: the clock of the further pieces
        self._fetch_chunk(1)

    def _run_player(self, seg):
        b = self.bridge
        start, end, speed, _out = seg[:4]
        part = seg_part(seg)
        vf, path, size = self._play_vf(part, start, at=self._held_since(seg)), self._src_path(part), self._play_size(part)
        with_fx = self._shown_part(part) if part is not None else None      # FSC-0045: as the filters, once
        short, fit, info, hold = self._short_view, self._fit_shown(part), self._src_info(part), 0.0
        if part is not None and part.hold > 0:
            hold, end = part.hold - self._held_since(seg), clipedit.read_range(part)[1]
        mine = []                    # CR-005: the end names this player, not whichever self.player is then

        def picture(t, img):
            mine[0].pictured = True
            b.played.emit(mine[0], t, img, path, Shown(self._seg_source(t, seg), getattr(part, "src", 0),
                                                       self._play_seen(seg, t, part=with_fx), short,
                                                       (info.fps or 30.0) if hold else 0.0, fit=fit))
        pl = clipedit.FramePlayer(path, start, info, picture,
                                  lambda: b.ended.emit(mine[0] if mine else None), end=end, ffmpeg=self.ffmpeg,
                                  speed=speed, vf=vf, reverse=bool(part is not None and part.reverse), size=size, hold=hold,
                                  hide=self._play_hides(part, start))
        mine.append(pl)
        self.player = pl
        pl.start()

    def _show_playing(self, on: bool):
        """The play button shows pause while playing."""
        if hasattr(self, "play_btn"):
            self.play_btn.setText(_("⏸ Pause") if on else _("▶ Abspielen"))

    def _stop_player(self):
        self.playing = False
        self._queue = []
        self._seg = None
        self._chunks_stop()
        self._show_playing(False)
        pl, self.player = self.player, None
        if pl is not None:
            pl.stop()
        self._hush()

    def _hush(self):
        """The piece of sound that is playing ends now."""
        if os.name == "nt":
            try:
                import winsound
                winsound.PlaySound(None, winsound.SND_PURGE)
            except Exception:
                pass
        if self._wav:
            self._drop_wav(self._wav)
            self._wav = None

    @staticmethod
    def _drop_wav(path):
        """Remove a played WAV; 1.55.8: one Windows still holds is tried again with the next (no piece left in
        %TEMP%)."""
        for p in [path, *_HELD_WAVS]:
            try:
                os.remove(p)
                _HELD_WAVS.discard(p)
            except FileNotFoundError:
                _HELD_WAVS.discard(p)
            except OSError:
                _HELD_WAVS.add(p)

    def _player_ended(self, player):
        if player is self.player and self.playing:            # ran to the end (not stopped by us)
            self.player = None
            self._chunks_stop()
            if self._wav:
                self._drop_wav(self._wav)
                self._wav = None
            if self._queue:
                self._next_segment()
            else:
                self._finish_playing()

    def _finish_playing(self):
        """The last stretch is over: back to where "Clip ansehen" started, else stay."""
        self._stop_player()
        back, self._play_to = self._play_to, None
        self._after_playing(back)

    def _after_playing(self, back):
        """The subclass puts the playhead where it belongs once playback ended (``back`` = return to here)."""

    # ---- saving
    def _copies(self, edit) -> bool:
        """„Schnell“ copies this one; what the recording is like is not known at first – then it is not said yet."""
        return edit.copies(self.info.duration) if self.info.ok else edit.simple()

    def _show_size(self):
        """1.6.1: what the chosen format makes of the clip – for Discord the picture size and frame rate."""
        mode = self.mode_box.currentData() if hasattr(self, "mode_box") else "copy"
        edit = self.edit_plan()
        if not edit.parts:
            self.size_label.setText(_("Keine Clips auf der Zeitleiste."))
            return
        secs = edit.seconds()
        parts = []                                                 # 1.8.8: joined by " · ", no dot in front
        if len(edit.parts) > 1 or abs(edit.parts[0].speed - 1.0) > 1e-6:
            parts.append(_("{n} Abschnitt(e), {length} s", n=len(edit.parts), length=f"{secs:.1f}"))
        if mode == "gif":
            gh = int(self.gif_box.currentData() or clipedit.DEFAULT_GIF_H) if hasattr(self, "gif_box") else 0
            parts.append(_("GIF {h}p, {fps} Bilder/s, ohne Ton", h=gh, fps=clipedit.GIF_FPS))
        elif mode == "shorts":                                     # 1.20
            from . import shorts
            parts.append(_("Short 1080×1920, {fps} fps", fps=f"{shorts.fps(self.info.fps):g}"))
            if secs > shorts.MAX_S + 0.05:
                parts.append(_("⚠ länger als {n} min – so nicht exportierbar", n=f"{shorts.MAX_S / 60:g}"))
        elif mode == "discord":
            if secs > clipedit.discord_max_seconds(self._target_mb):      # 1.57.193: was "unter N MB" anyway
                parts.append(_("⚠ zu lang für {mb} MB (höchstens {limit} s)", mb=self._target_mb,
                               limit=f"{int(clipedit.discord_max_seconds(self._target_mb))}"))
            else:
                kbps, h, fps = clipedit.discord_plan(secs, self._target_mb, self.info)
                parts.append(_("wird {h}p {fps} fps, ≈ {kbps} kbit/s, unter {mb} MB",
                               h=h, fps=f"{fps:g}", kbps=kbps, mb=self._target_mb))
        elif self.info.ok and getattr(self.info, "duration", 0) and mode != "gif":
            try:
                size = os.path.getsize(self.path) * secs / self.info.duration
            except OSError:
                size = 0
            if size:
                parts.append(_("etwa {mb} MB", mb=f"{max(1.0, size / 1024 ** 2):.0f}"))
        if self._censor_args() and mode == "copy":                 # 1.7.2: boxes need the picture re-encoded
            parts.append(_("mit Zensur neu kodiert (wie „Genau“)"))
        elif mode == "copy" and not edit.simple():                # 1.12: parts/tempo/crop/drawings/fades too
            parts.append(_("neu kodiert (wie „Genau“)"))
        elif mode == "copy" and not self._copies(edit):           # FSC-0080: nothing of what was cut off may show
            parts.append(_("gekürzt, wird darum genau geschnitten: Speichern dauert länger"))
        if edit.crop and self.info.ok:
            w, h, _x, _y = clipedit.crop_px(edit.crop, self.info.width, self.info.height)
            parts.append(_("Ausschnitt {w}×{h}", w=w, h=h))
        if mode == "copy" and hasattr(self, "mix_boxes"):          # 1.8.6: a mix re-encodes only the sound
            took = [obsrec.audio_graph(info.audio_tracks, self.mix(), mask=self._mask(path))      # … of every recording in it
                    for path, info in self._used() if info.audio_tracks > 0]
            if took and all(amap is None for _flt, amap in took):
                parts.append(_("ohne Ton"))
            elif any(flt for flt, _amap in took):
                parts.append(_("Ton neu gemischt"))
        reencoded = mode in ("exact", "discord", "shorts") or (mode == "copy" and (self._censor_args() or not self._copies(edit)))
        if reencoded and hasattr(self, "hw_box"):                  # 1.15: what will encode it
            parts.append(self.encoding().summary(_))
        self.size_label.setText(" · ".join(parts))

    def _mode_changed(self, _i, save=True):
        mode = self.mode_box.currentData()
        self.target_box.setVisible(mode == "discord")
        self.gif_box.setVisible(mode == "gif")
        for w in getattr(self, "enc_widgets", ()):               # 1.15: a GIF has no video encoder
            w.setVisible(mode != "gif")
        if mode == "shorts" and getattr(self, "height_box", None) is not None:
            self.height_box.setVisible(False)                     # 1.20: a short is always 1080×1920
        if save:
            self._setting("clip_mode", mode)
        self._show_size()

    def _target_changed(self, _i):
        self._target_mb = int(self.target_box.currentData() or clipedit.DEFAULT_TARGET_MB)
        self._setting("clip_target_mb", self._target_mb)
        self._show_size()

    def _default_name(self) -> str:
        edit = self.edit_plan()
        if not edit.parts:
            return clipedit.clip_name(self.path, 0.0, 0.0)
        return clipedit.clip_name(self.path, edit.parts[0].start, edit.parts[-1].end)

    def _sound_certain(self, edit, mix) -> bool:
        """FSC-0021: every recording a part of ``edit`` comes from has its sources where the mix takes them from
        (obsrec.edited_sound) – not only the first one. The user's own music is no part of the question."""
        known = {}
        for part in edit.parts:
            path, info = self._src_path(part), self._src_info(part)
            if info is None or not info.ok:
                return False
            if path not in known:
                known[path] = self.sound_known(path) if self.sound_known is not None else None
            if not obsrec.edited_sound(info.audio_tracks, mix, known[path], self._mask(path)):
                return False
            if path in self._moved or path in self._masks_of and self._masks_of[path][0] != obsrec._idents(path)[0]:
                return False                                      # FSC-0076: another choice, or another file, than was looked at
            if self._mixed_in(path, info):
                return False
        return bool(edit.parts)

    def _own_within(self, edit, mix) -> tuple:
        """FSC-0099: Clip.within of the clip made of ``edit``."""
        got = {s for p in edit.parts if p.hold <= 0 and self._src_info(p) is not None for s in obsrec.own_within(
            self._src_info(p).audio_tracks, mix, self._mask(self._src_path(p)), self._within.get(self._src_path(p), ()))}
        return tuple(s for s in obsrec.NAMED_SOURCES if s in got)

    def _box_in_hand(self) -> bool:
        """A box, crop or drawing is being dragged: the picture shows it where the mouse has it, an export would take the place
        before. Said in the status."""
        if not self.preview.gesture_active():
            return False
        self.status.setText(_("Gerade nicht möglich – erst die laufende Bearbeitung beenden."))
        return True

    # ---- FSC-0080: what the export is for
    def _purposes_set(self) -> bool:
        """The menu offers "as set in the section Export" too, and has a shortcut (the big editor)."""
        return False

    def _menu_btn(self):
        """The button the menu belongs to."""
        raise NotImplementedError

    def _purpose_text(self, purpose: str) -> str:
        if purpose == "set":
            text = self.mode_box.currentText()
            if self.mode_box.currentData() == "discord":
                text += f", {self._target_mb} MB"
            return _("Wie unter „Format und Qualität“ eingestellt: {format}", format=text)
        return _(PURPOSE_LABELS[purpose])

    def _last_purpose(self) -> str:
        last = self.purpose_now() if self.purpose_now is not None else self._purpose
        return last if last in clipedit.PURPOSES and self._offers(last) or last == "set" and self._purposes_set() else ""

    def _offers(self, purpose: str) -> bool:
        """The menu has a line for ``purpose``."""
        return True

    def export_for(self, purpose: str):
        """Export for ``purpose`` (clipedit.PURPOSES, "set" = in the format of the section Export), the next Ctrl+E too."""
        if not self.save_btn.isEnabled() or self._box_in_hand() \
                or self._unhidden(lambda: self.export_for(purpose), self._clip_of, purpose):
            return
        self._purpose = purpose
        self._setting("clip_purpose", purpose)
        self.save(purpose=None if purpose == "set" else purpose)

    def _export_menu(self):
        """„Exportieren“: the last choice first, then what clips are made for, the formats under „Datei …“."""
        menu, seconds, last = Menu(self), self.edit_plan().seconds(), self._last_purpose()
        menu.setAttribute(Qt.WA_DeleteOnClose)

        def entry(to, purpose, key=""):
            text = self._purpose_text(purpose)
            most = clipedit.purpose_max_s(purpose) if purpose != "set" else math.inf
            fits = seconds <= most + 0.05
            if not fits:
                text += " – " + _("zu lang (höchstens {limit} min)", limit=clipedit.fmt_pos(int(most))[:-2])
            name, comma, size = text.rpartition(", ")
            if fits and not key and comma and size.endswith("MB"):               # the size in a column of its own
                text, key = name, size
            line = to.addAction(text.replace("&", "&&") + ("\t" + key if key else ""))
            line.setEnabled(fits)
            line.triggered.connect(lambda _c=False: self.export_for(purpose))
        if last:
            entry(menu, last, _("Strg+E") if self._purposes_set() else "")
            menu.addSeparator()
        for purpose in ("discord", "nitro", "youtube", "short"):
            if purpose != last:
                entry(menu, purpose)
        menu.addSeparator()
        files = menu.addMenu(_("Datei …"))
        if self._purposes_set():
            entry(files, "set")
            files.addSeparator()
        for purpose in ("fast", "exact", "discord25", "discord50", "gif"):
            if self._offers(purpose):
                entry(files, purpose)
        self._menu_more(menu)
        self._menu, btn = menu, self._menu_btn()
        menu.setMinimumWidth(min(btn.width(), 260))
        at = btn.mapToGlobal(btn.rect().bottomRight())
        menu.popup(QPoint(at.x() - menu.sizeHint().width(), at.y() + 3))

    def _menu_more(self, menu):
        """A subclass adds what else belongs before sharing (the editor: where its check is)."""

    def _export_as(self, purpose=None) -> tuple:
        """(format, target size) of an export for ``purpose`` – without one, as set in the section Export. Whoever asks what will
        be written asks here, not the format box."""
        return clipedit.PURPOSES.get(purpose) or (self.mode_box.currentData() or "copy", None)

    def save(self, *, purpose=None):
        """Export the clip: in the format set, or (FSC-0080) for ``purpose`` (clipedit.PURPOSES) – what is set stays."""
        if self._box_in_hand():
            return
        name = clipedit.NAME_CHARS.sub("", self.name_edit.text()).strip() or self._default_name()
        mode, target = self._export_as(purpose)
        edit = self.edit_plan()                                   # 1.12: parts, tempo, crop, drawings, fades
        if not edit.parts:
            self.status.setText(_("Keine Clips auf der Zeitleiste."))
            return
        if self._unhidden(lambda: self.save(purpose=purpose), self._clip_of, purpose) \
                or not self._out_ready(lambda: self.save(purpose=purpose)):
            return
        out = clipedit.unique_path(self.out_dir, name, ".gif" if mode == "gif" else ".mp4",
                                   taken=[job.out for job in _SAVES])       # CR-005: queued exports' names too
        self.status.file = os.path.basename(out)          # what gives way in the status where it is short (StatusLine)
        self.status.setText(_("Schreibe {file} …", file=os.path.basename(out)))
        self.saved_seconds[out] = round(edit.seconds(), 1)
        self._beside |= {out} if self._out_away else set()

        target, info, mix = target or self._target_mb, self.info, self.mix()
        self.saved_mix[out] = self._sound_certain(edit, mix)
        self.saved_within[out] = self._own_within(edit, mix)
        self.saved_shared[out] = mode == "discord"
        censor = self._censor_args()
        # FSC-0126: hidden here, or on purpose not: the switch is off in the settings too, not only in this window (a project
        # brings its own). Else nothing was hidden: the upload does it
        hide = bool(self._censor_on or self.mix_now and self.mix_now("clip_censor_on"))
        made_of = list(dict.fromkeys(map(self._src_path, edit.parts)))
        bare = [p for p in made_of if not self._hid(p)]            # the others hid their names already, the places would lie anywhere
        before = self.moved_now is not None and any(map(self.moved_now, bare))      # a clip that was cut already: nobody knows where
        moved = bool(bare) and (before or self._names_moved(edit, mode))
        read = bare if hide and moved and not before and self._censor_on else []
        if read:                                                  # with no box of the user's too
            censor = {**censor, "censor_style": self._censor_style}
        self.saved_open[out], self.saved_moved[out] = hide and moved, moved            # … until its thread has the places
        self.saved_edited[out], self.saved_hid[out] = not hide or not bare, not bare
        masks = {p: m for p in map(self._src_path, edit.parts) if (m := self._mask(p))}
        if masks:                                                 # FSC-0076: which tracks the recordings have
            censor = {**censor, "masks": masks}
        gif_h = int(self.gif_box.currentData() or clipedit.DEFAULT_GIF_H)
        encoding = self.encoding()                                # 1.15: resolved now, the thread keeps it
        if mode == "shorts":                                      # 1.20: refused before ffmpeg starts
            from . import shorts
            if edit.seconds() > shorts.MAX_S + 0.05:
                self.saved_seconds.pop(out, None)
                self.status.setText(_("Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer "
                                      "schneiden.", limit=f"{shorts.MAX_S / 60:g}", seconds=f"{edit.seconds():.0f}"))
                return
        if mode != "copy" or censor or not self._copies(edit):
            self.status.setText(_("Kodiere {file} … ({how}, dauert etwas)", file=os.path.basename(out),
                                  how=encoding.summary(_)))
        still = self._save_check()
        job = _SaveJob(self, out)                         # outlives the window, stoppable on quit (_SaveJob)
        job.timeout = clipedit.export_timeout(edit.seconds())
        job.copies, job.seconds = purpose is not None and mode == "discord", edit.seconds()
        path, ffmpeg, bridge, avail = self.path, self.ffmpeg, self.bridge, self._avail
        job.on_progress = lambda percent: bridge.save_progress.emit(out, percent)
        ahead = EXPORTS.join(job)                         # 1.42.2: after the exports asked for before it
        if ahead:
            self.status.setText(_("{file} wartet – {n} Export(e) davor.", file=os.path.basename(out), n=ahead))
        self._save_line = self.status.text()

        more = {}

        def write(enc):
            job.begins()
            return clipedit.export(path, edit, out, mode, ffmpeg, run=job.run, target_mb=target,
                                   info=info, mix=mix, gif_h=gif_h, encoding=enc, **censor, **more)

        def work():
            try:
                EXPORTS.enter(job)
                if job.stopped:
                    ok, why = False, ""
                elif not still():                         # asked right before ffmpeg reads them
                    ok, why = False, REPLACED
                else:
                    if ahead:
                        bridge.save_turn.emit(out)
                    if read and (found := self._name_places(read, job)) is not None:
                        more["places"] = found
                        self.saved_open[out], self.saved_edited[out], self.saved_moved[out] = False, True, False
                        self.saved_hid[out] = job.hid = True
                    if job.stopped:
                        ok, why = False, ""
                    else:                                 # the search takes a moment: asked once more
                        ok, why = write(encoding) if not read or still() else (False, REPLACED)
                    if not ok and job.gave_up and not job.stopped:      # FSC-0085: once more, by the CPU
                        job.card_why = why or "ffmpeg"
                        if still():
                            bridge.save_again.emit(out)
                            ok, why = write(replace(encoding, hw="").resolve(avail))
                        else:
                            why = REPLACED
                    if ok:
                        job.done()
            except OSError as e:                          # its text names the file: not for the log
                log.error("Clip speichern: %s %s", type(e).__name__, e.errno)
                ok, why = False, e.strerror or type(e).__name__
            except Exception as e:                        # a result in any case: the save must not hang on
                log.exception("Clip speichern")
                ok, why = False, f"{type(e).__name__}: {e}"
            finally:
                EXPORTS.leave(job)
            bridge.saved.emit(ok, out, why)
        job.thread = threading.Thread(target=work, name="clip-save", daemon=True)
        _SAVES.append(job)
        job.thread.start()
        self._saving(True)

    def _out_ready(self, again) -> bool:
        """The folder a clip, a still goes into now is there (``out_dir``). FSC-0133: another one than ``clips_dir`` has its drive asked
        first, which may sleep: False, and ``again()`` once it has answered – what is on the timeline then counts, with all questions."""
        if self._out_asked:                                       # clicked once more meanwhile
            return False

        def there(folder):
            self._out_asked = None
            if self._closed:
                text = _("Clip nicht gespeichert: {why}", why=_("das Fenster wurde vorher geschlossen"))
                self.log(text, "Fehler")
                self._away("failed", text)
                return
            self._out = folder or self.clips_dir, not folder
            try:
                again()
            finally:
                self._out = None
        if self._out is None and self.out_now is not None:
            self._out_asked = True
            self.status.setText(_("Warte auf das Clip-Laufwerk …"))
            if self.out_now(there):
                return False
            self._out_asked = None
        (self.out_dir, self._out_away), self._out = self._out or (self.clips_dir, False), None
        try:
            os.makedirs(self.out_dir, exist_ok=True)
        except OSError as e:
            self.status.setText(_("Clips-Ordner nicht anlegbar: {error}", error=home_masked(e)))
            return False
        return True

    def _out_told(self, out) -> str:
        """What the log says of ``out``: the path, as ever; with a folder of their own for clips only the name."""
        return out if os.path.dirname(out) == getattr(self, "clips_dir", os.path.dirname(out)) and out not in getattr(self, "_beside", ()) \
            else os.path.basename(out)

    def _where(self, out) -> str:
        """FSC-0133: for the status, and logged: that ``out`` lies elsewhere than it was to. "" = it does not."""
        if out not in getattr(self, "_beside", ()):
            return ""
        text = Told(_("Das Clip-Laufwerk ist nicht angeschlossen. {file} liegt jetzt im normalen Aufnahmeordner unter „Clips“.",
                 file=os.path.basename(out)), os.path.basename(out))
        self.log(text, "Fehler")
        return " " + text

    def _save_check(self):
        """What the export's thread asks right before it begins: are the recordings still the files they were when it was asked
        for? What the user said yes to, and what is known of their tracks, is about those."""
        paths = list(dict.fromkeys(self._src_path(p) for p in self.edit_plan().parts))
        used = list(dict.fromkeys(map(os.path.abspath, paths)))
        there, masks = obsrec._idents(*used), {p: self._mask(p) for p in paths}
        if any(p in self._masks_of and self._masks_of[p][0] != obsrec._idents(p)[0] for p in paths):
            return lambda: False                                  # replaced since it was opened: its tracks may be others

        def still():
            if obsrec._idents(*used) != there:
                return False
            said = {p: self._mask_now(p)[0] for p in paths} if self.sound_known is not None else {}
            return all(not now or (type(now), now) == (type(masks[p]), masks[p]) for p, now in said.items())
        return still

    def _saving(self, on: bool):
        """A save started / ended: the subclass may show it (the editor's top bar)."""

    def save_still(self, t, part=None):
        """1.8.10: the picture at source second ``t`` in full size as PNG next to the clips (Clips/<round> – Bild
        m:ss.png). 1.12.7: cut like the clip when a crop is chosen – "Ohne schwarze Ränder" kept the borders. 1.22:
        of ``part``'s recording (a montage)."""
        if not self.info.ok or not self.ffmpeg or self._box_in_hand() \
                or self._unhidden(lambda: self.save_still(t, part), self._still_of, t, part) \
                or not self._out_ready(lambda: self.save_still(t, part)):
            return
        crop = self.edit_plan().crop
        name = clipedit.NAME_CHARS.sub("", "{} – {} {}".format(
            os.path.splitext(os.path.basename(self._src_path(part)))[0], _("Bild"),
            clipedit.fmt_pos(t).replace(":", "-")))
        out = clipedit.unique_path(self.out_dir, name, ".png", taken=running_saves())   # 1.57.174: two in a row
        self._beside |= {out} if self._out_away else set()
        path, info, ffmpeg, b = self._src_path(part), self._src_info(part), self.ffmpeg, self.bridge
        # 1.57.174 (audit): what the boxes hide in the clip is hidden in its still too – the PNG showed the names
        hide = self._censor_args()
        boxes, style = keptboxes.on_picture(hide.get("censor") or (), self.info, info), hide.get("censor_style", "")
        boxes = clipedit.boxes_in(boxes, t, t, still=True, fps=info.fps)
        job, held = _SaveJob(self, out), getattr(part, "hold", 0) > 0

        def work():
            ok = False
            try:
                img = clipedit.frame_at(path, t, info.height, info, ffmpeg, run=job.run_out, held=held)   # CR-018: stoppable
                if img is not None:
                    for box in boxes:
                        img = imageedit.censor_area(img, box,
                                                    style if style in imageedit.CENSOR_STYLES else "pixel")
                    if crop:                              # the same pixels as the clip's crop filter
                        w, h, x, y = clipedit.crop_px(crop, img.width, img.height)
                        img = img.crop((x, y, x + w, y + h))
                    job.begins()
                    fsops.write_atomic_stream(out, lambda fh: img.save(fh, "PNG"))
                    job.done()
                    ok = True
            except OSError as e:
                log.error("Standbild speichern: %s %s", type(e).__name__, e.errno)
            except Exception:                             # PIL: a result in any case
                log.exception("Standbild speichern")
            b.still.emit(ok, out)
        job.thread = threading.Thread(target=work, name="clip-still", daemon=True)
        _SAVES.append(job)
        job.thread.start()

    def _still_saved(self, ok, out):
        _forget_save(self, out)
        where = ""
        if ok:
            self._last_out, where = out, ClipBase._where(self, out)
        if not self._closed:                        # closed: a compact editor may be deleted, widgets and all
            self.show_btn.setEnabled(bool(self._last_out))
            self.status.setText(_("Standbild gespeichert: {file}", file=os.path.basename(out)) + (where and "." + where) if ok
                                else _("Standbild nicht gespeichert."))
        if ok:
            self.log(Told(_("Standbild gespeichert: {file}", file=ClipBase._out_told(self, out)), out, os.path.basename(out)), "System")
            if self.on_saved:                       # 1.8.13: stills are in the clips list too
                self.on_saved(out)

    def _save_turn(self, out):
        """1.42.2: a queued export starts now."""
        if not self._closed:
            self.status.file = os.path.basename(out)
            self._save_line = _("Kodiere {file} …", file=os.path.basename(out))
            self.status.setText(self._save_line)

    def _save_again(self, out):
        """FSC-0085: the graphics card gave up on the export, the CPU does it from the start."""
        for job in _SAVES:
            job.by_cpu = job.by_cpu or job.out == out
        if not self._closed:
            self.status.file = os.path.basename(out)
            self._save_line = _("Die Grafikkarte hat abgebrochen – kodiere {file} mit dem Prozessor …", file=os.path.basename(out))
            self.status.setText(self._save_line)
            self._saving(True)

    def _save_progress(self, out, percent):
        """FSC-0080: how far the export is – in the status only while that still speaks of it."""
        job = next((job for job in _SAVES if job.out == out), None)
        if not self._closed and self.status.text() == self._save_line and job is not None:
            text = _("Kodiere {file} mit dem Prozessor … {n} %", file=os.path.basename(out), n=percent) \
                if getattr(job, "by_cpu", False) else _("Kodiere {file} … {n} %", file=os.path.basename(out), n=percent)
            self._save_line = text
            self.status.setText(text)

    def _saved(self, ok, out, why):
        job = _forget_save(self, out)
        if job is not None and job.card_why:
            self.log(_("Export mit der Grafikkarte abgebrochen: {why}", why=job.card_why), "System")
        if job is not None and job.stopped and not ok:
            why = _("beim Beenden abgebrochen")
        elif why == REPLACED:                       # asked for anew by the user only: the timeline may be another one by now
            why = _("eine Aufnahme wurde inzwischen ersetzt")
        why = (why or "").replace(os.path.join(os.path.dirname(out), ""), "")       # FSC-0133: the folder is not for the log
        where = ""
        if ok:
            self._last_out, where = out, ClipBase._where(self, out)
        if not self._closed:                        # closed: a compact editor may be deleted, widgets and all
            self._saving(any(j.win is self and not j.out.lower().endswith(".png") for j in _SAVES))
            if ok:
                self.show_btn.setEnabled(True)
                self.status.file = os.path.basename(out)
                key = self.saved_key.get(out)       # FSC-0087: not the disk, it may sleep
                mb = (key.size if key is not None else 0) / 1024 ** 2
                line = self._saved_line(job, out, f"{mb:.1f}")
                if job is not None and job.card_why:
                    line += ("" if line.endswith((".", "。")) else ".") + " " + \
                        _("Der Prozessor hat übernommen.")
                if job is not None and job.hid:
                    line += ("" if line.endswith((".", "。")) else ".") + " " + \
                        _("Die Survivor-Liste und der Name oben sind darin verdeckt.")
                if where:
                    line += ("" if line.endswith((".", "。")) else ".") + where
                self.status.setText(line)
            else:
                self._save_failed = _("Clip nicht gespeichert: {why}", why=home_masked(why) or "ffmpeg")
                self.status.setText(self._save_failed)
        if self._closed and not (job is not None and job.stopped) and not out.lower().endswith(".png"):
            self._away("saved" if ok else "failed", where.strip() or os.path.basename(out) if ok else
                       _("Clip nicht gespeichert: {why}", why=home_masked(why) or "ffmpeg"))
        if ok:
            self.log(Told(_("Clip gespeichert: {file}", file=ClipBase._out_told(self, out)), out, os.path.basename(out)), "System")
            if self.on_saved:
                self.on_saved(out)
        else:
            self.log(_("Clip nicht gespeichert: {why}", why=why or "ffmpeg"), "Fehler")

    def _saved_line(self, job, out, mb) -> str:
        """What the status says of a clip that was written; FSC-0080: one for Discord is on the clipboard now."""
        file = os.path.basename(out)
        if job is None or not job.copies:
            return _("Gespeichert: {file} ({mb} MB)", file=file, mb=mb)
        if copy_files([out]):
            return _("Kopiert: {file} ({mb} MB) – im Chat mit Strg+V einfügen. Die Zwischenablage ist überschrieben.", file=file, mb=mb)
        return _("Gespeichert: {file} ({mb} MB) – nicht kopiert, die Zwischenablage ist belegt.", file=file, mb=mb)

    def _show_saved(self):
        if not self._last_out:
            return
        if os.name == "nt":
            launch.show_in_folder(self._last_out)
        else:
            self.status.setText(self._last_out)

    def _open_clips(self):
        ask = getattr(self, "out_now", None)
        if ask is None or not ask(lambda folder: self._closed or ClipBase._open_dir(self, folder or self.clips_dir)):
            ClipBase._open_dir(self, self.clips_dir)

    def _open_dir(self, folder):
        try:
            os.makedirs(folder, exist_ok=True)
            if os.name == "nt":
                launch.open_path(folder)                         # opens Explorer (1.33.3: without the bundle)
            else:
                self.status.setText(folder)
        except OSError as e:
            self.status.setText(home_masked(e))

    # ---- closing
    def stop(self):
        """1.8.8: stop playback (the recordings tab was left)."""
        if self.playing:
            self._play_to = None
            self._stop_player()

    def _drain(self):
        if self._closed:                    # closed: pictures, levels, playback go; a finished save still counts
            self.bridge.clear(keep=_Bridge.AFTER_CLOSE)
        self.bridge.drain()

    def _away(self, what, text):
        if self.on_away is not None:
            self.on_away(what, text)

    def closeEvent(self, e):
        if not self._closed:                        # test round 1.65: closed during an export, nothing said that it goes on
            names = [os.path.basename(j.out) for j in _SAVES if j.win is self and not j.stopped and not j.out.lower().endswith(".png")]
            if names:
                more = " " + _("… und {n} weitere", n=len(names) - 3) if len(names) > 3 else ""
                self._away("goes on", _("Der Clip wird auch ohne das Fenster fertig: {files}", files=", ".join(names[:3]) + more))
        self._closed = True
        self._cancel.set()
        self.bridge.clear(keep=_Bridge.AFTER_CLOSE)
        self._stop_player()
        with self._scrub_lock:
            self._scrub_lock.notify_all()
        if any(job.win is self for job in _SAVES):  # its result must come even when the window is deleted now
            _watch_closed()
        self._release()
        super().closeEvent(e)

    def _release(self):
        """1.16.1 (audit, measured: a closed editor kept ~28 MB – lambdas in its signal connections hold the window,
        a cycle through Qt the collector never clears): the pump slows to CLOSED_PUMP_MS (a closed editor drained
        67×/s on; a late save still arrives through it or through _drain_closed), the pictures and the strip go, the
        bridge keeps only the handlers a late save still needs."""
        self._pump.setInterval(CLOSED_PUMP_MS)
        for name in list(self.bridge.handlers):
            if name not in _Bridge.AFTER_CLOSE:
                self.bridge.handlers.pop(name, None)
        pv = getattr(self, "preview", None)
        if pv is not None:
            pv._img = pv._scaled = pv._layer = None
        with getattr(self, "_key_lock", None) or contextlib.nullcontext():
            self._key_times, self._key_pics = [], []        # FSC-0139: 4 MB until the collector comes by
        frames = getattr(self, "_frames", None)
        if frames is not None:
            with getattr(self, "_frames_lock", None) or contextlib.nullcontext():
                frames.clear()                          # 1.40: the cached scrub pictures go with the window
        tl = getattr(self, "timeline", None)
        if tl is not None:
            tl.thumbs.clear()
            if hasattr(tl, "wave"):
                tl.wave = []
            if hasattr(tl, "_layer"):
                tl._layer = None


class ClipWindow(ClipBase):
    """The compact editor beside the recordings and clips tables (1.8.8): the picture, the strip with start and
    end, playback, the clip's facts and saving – no window of its own (``parent`` = the table's host), no tools.
    "Grosser Editor" (``on_expand``) opens qt_editor.EditorWindow with the same range and position. Until 1.15
    this class was the big editor too (``compact`` False); that one is EditorWindow now."""
    compact = True

    def __init__(self, path: str, marks: list, clips_dir: str, mode: str = "copy", sound: bool = True,
                 compact: bool = True, parent=None, on_expand=None, autoplay: bool = False, player_only: bool = False,
                 on_step=None, on_close=None, start_at=None, facts=None, **kw):
        self.on_expand = on_expand
        self.facts, self.look = facts, None   # FSC-0111: what the page's player says about its round, and can do with it
        self.start_at = start_at              # 1.57.176: a moment of the round report – shown first, not the F8 mark
        self.on_step, self.on_close = on_step, on_close      # 1.57.96: the player's ‹ › and × (the page's tiles)
        self.autoplay = bool(autoplay)        # 1.57.93: above the clip tiles – plays as soon as the file is read
        self.sharing = False                  # FSC-0080: „Schnell teilen“ is open (qt_share.ShareStrip)
        self.uploads_now = None               # … () → videos of here go up to YouTube by themselves (_yt_takes_clips)
        self.player_only = bool(player_only)  # … and is only a player: the picture, the strip, playback, "Grosser
        #                                       Editor …" – the cards for cutting and saving stay away
        super().__init__(path, marks, clips_dir, mode, sound, parent=parent, flags=Qt.Widget, **kw)
        self._view_timer = QTimer(self)       # FSC-0080: the strip comes into view once the page has made room for it. One
        self._view_timer.setSingleShot(True)  # timer of the window: those of QTimer.singleShot crashed under Linux when Qt
        self._view_timer.setInterval(50)      # deleted them, in about every third run of the tests (PySide 6.11.2)
        self._view_timer.timeout.connect(self._strip_in_view)

    def _ready(self, ok: bool):
        if not ok:
            return
        self.timeline.set_duration(self.info.duration)
        self.timeline.set_signs(self.marks, moments.load_game(self.path + moments.EVENTS_SUFFIX))   # an exported clip has none
        self.timeline.set_range(0.0, self.info.duration)
        if self.look is not None:
            self.look.show_events()
        first = self.marks[0] if self.marks else 0.0
        if self.marks and self.start_at is None:              # a mark: the clip starts 20 s before it, ends 10 s after
            self.timeline.set_range(max(0.0, first - MARK_BEFORE_S), min(self.info.duration, first + MARK_AFTER_S))
        self._show_range()
        self.goto(self.timeline.start if self.start_at is None else self.start_at)
        if self.autoplay and not self.playing:
            self.toggle_play()

    def _labels_boxes(self) -> bool:
        return not self.player_only or self.sharing           # it saves nothing

    def mix(self):
        """1.57.203: the player above the tiles has no mix controls – the recording's own full sound (track 1), as
        with QtMultimedia; the mix is for exports, a source switched off there went silent here. FSC-0080: while „Schnell
        teilen“ is open it plays what will be exported: the switches there, never track 1 beside them. A source that has no
        switch there is off, whatever is remembered for it."""
        if self.player_only and not self.sharing:
            return None
        mix = super().mix()
        if self.sharing and self._sources:
            mix.update((key, 0.0) for key in mix if not self.strip.offers(key))
        return mix

    def _sound_wanted(self) -> bool:
        """„Schnell teilen“ plays what will be exported: „Ton beim Abspielen“ of the card, which is not seen there, does not
        make a clip with sound a silent one."""
        if not self.sharing:
            return super()._sound_wanted()
        return os.name == "nt" and self._volume > 0

    def _may_start(self) -> bool:
        """Playback may begin by itself: not beside a running round."""
        return self.round_now is None or not self.round_now()

    def _heard_anew(self):
        if self._may_start():
            super()._heard_anew()
        else:
            self._play_to = None
            self.goto(self.timeline.pos)

    def _loaded(self, what):
        """1.57.203: a player is ready with its first picture – the loading screen lay over the running video until
        the whole strip was read (seconds for a long recording)."""
        if self.player_only and what == "frame":
            self._load_state["strip"] = True
        super()._loaded(what)

    def _show_played(self, t, img, path=None, shown=None):
        super()._show_played(t, img, path, shown)
        if self.player_only and self.loading is not None and not self.loading.finished:
            self._loaded("frame")

    def show_at(self, t: float, play: bool = True):
        """1.57.176: the round report names a moment of the recording that is open here already."""
        self.goto(t)
        if play and self.info.ok and not self.playing:
            self.toggle_play()

    # ---- building
    def _build(self, mode, sound):
        """Everything below the preview: the strip, playback, the clip card and the save card side by side."""
        self.preview = PreviewView(self.dark)
        self.preview.boxes_changed.connect(self._boxes_changed)
        self.preview.setMinimumSize(320, 180)
        self.preview.setMaximumHeight(COMPACT_PREVIEW_H)
        self.timeline = Timeline(self.dark)
        self.timeline.seek.connect(self.goto)
        self.timeline.picked.connect(self._timeline_pick)
        self.timeline.changed.connect(self._show_range)
        self.timeline.marked.connect(self.range_around)
        row = self._transport_row()
        clip_card = self._clip_card()
        export_card = self._save_card(mode)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(10)
        self.media, self._no_output = None, False            # 1.57.109: QtMultimedia plays (qt_media)
        if self.player_only and qt_media.available():
            self.media = qt_media.MediaView()
            self.media.setMaximumHeight(PLAYER_PREVIEW_H)
            self.media.setMinimumSize(320, 180)
            self.media.position.connect(self._media_at)
            self.media.ended.connect(self._media_ended)
            self.media.failed.connect(self._media_failed)
            self.media.hide()
            lay.addWidget(self.media, 1)
        lay.addWidget(self.preview, 1)
        lay.addWidget(self.timeline)
        lay.addLayout(row)
        from .qt_share import ShareStrip
        self.strip, self._cards = ShareStrip(self), (clip_card, export_card)
        self.strip.hide()
        lay.addWidget(self.strip)
        lay.addWidget(clip_card)
        lay.addWidget(export_card)
        if self.player_only:
            self.strip.lay.addWidget(self.status)
            clip_card.hide()
            export_card.hide()
            self.preview.setMaximumHeight(PLAYER_PREVIEW_H)
            self.share_btn = self._share_btn(row)
            self.player_expand = self._btn(row, _("Grosser Editor …"), self._expand,
                                           _("Öffnet den Clip im grossen Editor – gleicher Bereich, gleiche Stelle."))
            if self.on_step is not None:
                self.player_prev = self._btn(row, "‹", lambda: self.on_step(-1), _("Die Kachel davor abspielen."))
                self.player_next = self._btn(row, "›", lambda: self.on_step(1), _("Die nächste Kachel abspielen."))
            if self.on_close is not None:
                self.player_close = self._btn(row, "×", self.on_close, _("Schliesst den Spieler."))
        if self.facts is not None:
            from .qt_recpage import PlayerLook
            self.look = PlayerLook(self, lay, row, self.facts)
            self.bridge.strip_done.connect(self._strip_read)
        self._mode_changed(self.mode_box.currentIndex(), save=False)

    # ---- FSC-0111: the player of the recordings page (qt_recpage.PlayerLook)
    def _content_found(self, box):
        super()._content_found(box)
        if self.look is not None:
            self.look.content_found(box)

    def _strip_read(self):
        """The whole strip is there: a recording without black borders has none from now on."""
        if self.look is not None and self._content is None:
            self.look.content_none()

    def set_facts(self, facts: dict):
        if self.look is not None:
            self.look.set_facts(facts)

    def _show_playing(self, on: bool):
        if self.look is not None:
            self.look.playing(on)
        else:
            super()._show_playing(on)

    def _transport_row(self):
        """Position left, playback in the middle."""
        row = QHBoxLayout()
        self.pos_label = QLabel("")
        self.pos_label.setProperty("class", "dim")
        row.addWidget(self.pos_label)
        row.addStretch()
        self.b_back5 = self._btn(row, "−5 s", lambda: self.step(-STEP_BIG), _("5 Sekunden zurück (Shift+←)"))
        self.play_btn = self._btn(row, _("▶ Abspielen"), self.toggle_play, _("Abspielen / Pause (Leertaste)"))
        self.play_btn.setObjectName("primary")
        self.play_btn.setMinimumWidth(120)
        self.b_fwd5 = self._btn(row, "+5 s", lambda: self.step(STEP_BIG), _("5 Sekunden vor (Shift+→)"))
        row.addStretch()
        return row

    def _clip_card(self):
        """The clip: its range, size and what saving does to it; "Clip ansehen", start/end/mark."""
        clip_card, cl = self._card(_("Clip"))
        self.range_label = QLabel("")
        self.range_label.setProperty("class", "big")
        cl.addWidget(self.range_label)
        self.size_label = QLabel("")
        self.size_label.setProperty("class", "dim")
        self.size_label.setWordWrap(True)
        cl.addWidget(self.size_label)
        wr = QHBoxLayout()
        self.watch_btn = self._btn(wr, _("▶ Clip ansehen"), self.watch_clip,
                                   _("Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück."))
        self._btn(wr, _("Start setzen"), self.set_start, _("Der Clip beginnt am Abspielkopf (Taste I)."))
        self._btn(wr, _("Ende setzen"), self.set_end, _("Der Clip endet am Abspielkopf (Taste O)."))
        self.mark_btn = self._btn(wr, _("Zur Marke ▸"), self.next_mark, _("Springt zur nächsten F8-Marke (Taste M)."))
        self.mark_btn.setEnabled(bool(self.marks))
        wr.addStretch()
        cl.addLayout(wr)
        return clip_card

    def _save_card(self, mode):
        """Name, format (target size / GIF height) and the playback-sound box in one row, the encoding, the sources
        on/off, save / show / big editor with the status beside them."""
        export_card, el = self._card(_("Speichern"))
        row2 = QHBoxLayout()
        row2.addWidget(QLabel(_("Name")))
        self.name_edit = QLineEdit()
        row2.addWidget(self.name_edit, 1)
        el.addLayout(row2)
        fmt = QHBoxLayout()
        fmt.addWidget(QLabel(_("Format")))
        self._mode_boxes(mode)
        fmt.addWidget(self.mode_box)
        fmt.addWidget(self.target_box)
        fmt.addWidget(self.gif_box)
        fmt.addWidget(self.sound_box)
        fmt.addStretch()
        el.addLayout(fmt)
        el.addLayout(self._encoding_row())                                          # 1.15: encoder, quality, size
        el.addLayout(self._mix_row(stacked=False))                                  # 1.8.6: the sound mix
        row3 = QHBoxLayout()
        self.save_btn = self._btn(row3, _("Clip speichern"), self.save, _("Schreibt den Ausschnitt als MP4 in den Ordner „Clips“ neben den Aufnahmen."))
        self.save_btn.setObjectName("primary")
        self.show_btn = self._btn(row3, _("Im Explorer zeigen"), self._show_saved, _("Zeigt den zuletzt gespeicherten Clip im Explorer."))
        self.show_btn.setEnabled(False)
        self._save_row = row3
        self.share_btn = None if self.player_only else self._share_btn(row3)
        self.expand_btn = self._btn(row3, _("Grosser Editor …"), self._expand,
                                    _("Öffnet den Clip im eigenen Fenster – mit Zensieren, Lautstärke je Tonquelle "
                                      "und allen Tasten."))
        self.status = _label(cls="dim", wrap=True)
        row3.addWidget(self.status, 1)
        el.addLayout(row3)
        return export_card

    def _expand(self):
        """1.8.8: compact preview → the full editor (same range and position); this one stops playing."""
        if self.playing:
            self._play_to = None
            self._stop_player()
        if self.on_expand is not None:
            self.on_expand(self.timeline.start, self.timeline.end, self.timeline.pos)

    # ---- FSC-0080: „Schnell teilen“
    def _share_btn(self, row):
        b = self._btn(row, _("Schnell teilen"), lambda: self.share(not self.sharing),
                      _("Namen zensieren, Ton wählen und den Ausschnitt gleich hier exportieren – ohne den grossen Editor."))
        b.setCheckable(True)
        drop_sign(b)
        return b

    def share(self, on: bool):
        """The strip opens or closes. QtMultimedia draws no censor boxes and plays track 1: while it is open the ffmpeg path
        plays, with both as they will be exported."""
        playing = self.playing
        if playing:
            self._play_to = None
            self._stop_player()
        self.sharing = bool(on)
        self.strip.as_card &= self.sharing
        self.strip.sync()
        self.share_btn.setChecked(self.sharing)
        if self.look is None:
            drop_sign(self.share_btn, up=self.sharing)
        self.strip.answered()
        self.strip.setVisible(self.sharing)
        if not self.player_only:                              # the strip has what the two cards have, but for the format
            for card in self._cards:
                card.setVisible(not self.sharing)
            if self.sharing:
                self.strip.lay.addWidget(self.status)
                for b in (self.share_btn, self.expand_btn):
                    self.strip.last.addWidget(b)
            else:
                for b in (self.share_btn, self.expand_btn):
                    self._save_row.addWidget(b)
                self._save_row.addWidget(self.status, 1)
            for b in (self.share_btn, self.expand_btn):       # a widget that gets another parent is hidden by Qt
                b.show()
        if self.sharing and self.look is None:                # the recordings page does it itself (PlayerSplit): this would move
            self._view_timer.start()                          # the tab's own area, which is only for a moment too low
        self.preview.last_time = [list(b) for b in self._censor_boxes] if self._labels_boxes() else []
        self._boxes_to_check()
        self._share_look()
        if self.info.ok:
            self.goto(self.timeline.pos)                      # the paused picture of the player has no boxes on it
            if playing and self._may_start():
                self.toggle_play()

    def _strip_in_view(self):
        """On a small window the strip opens below what is seen of the page."""
        page = self.parentWidget()
        while page is not None and not isinstance(page, QScrollArea):
            page = page.parentWidget()
        if page is not None and self.sharing:
            page.ensureWidgetVisible(self.strip, 0, 10)

    def _share_look(self):
        self.preview.set_look(self._censor_on, self._censor_style)
        self.preview.set_editing(self.sharing and self._censor_on)

    def share_censor(self, on: bool):
        """„Namen zensieren“: the setting of the big editor; without a box on the names there comes one, so that on hides them."""
        self._censor_on = bool(on)
        self._censor_set += self._censor_on
        self._setting("clip_censor_on", self._censor_on)
        self.strip.answered()
        if on and self._names_free():
            self.share_names_box()
        self._share_look()
        self._show_size()

    def share_names_box(self):
        self.preview.add_box(clipedit.names_box(self.info.width, self.info.height))

    def _menu_btn(self):
        return self.strip.export_btn

    def _export_menu(self):
        self.strip.sync()                                     # the upload may have been switched on or off meanwhile
        super()._export_menu()

    def _whole(self) -> bool:
        """The clip is the whole recording – all of it: a picture that was left off is one nobody wants in the file."""
        return self.timeline.start <= 0.001 and self.timeline.end >= (self.info.duration or 0.0) - 0.001

    def _offers(self, purpose):
        """Copied without encoding, a stretch begins at the key frame before it: with pictures and sound nobody looked at."""
        return purpose != "fast" or self._whole()

    def _export_as(self, purpose=None):
        return super()._export_as(purpose if purpose is None or self._offers(purpose) else "exact")

    def _ask_hiding(self, again):
        """In the strip: it opens for it, beside the picture and the switch the question is about."""
        self._open_strip()
        self.strip.ask(again)

    def _open_strip(self):
        """… with the sound of the card the question came from."""
        if not self.sharing:
            self.strip.as_card = not self.player_only
            self.share(True)

    def _hiding_answered(self):
        self.strip.answered()

    def save(self, *, purpose=None):
        """FSC-0076: a source that is off may be heard all the same (_heard): asked in the strip, as about the names."""
        self._masks_follow()
        heard = self._heard(purpose)
        if heard and heard != self._heard_ok:
            self._asks_about(self._clip_of, purpose)

            def again():
                self._heard_ok = heard
                self.save(purpose=purpose)
            self._open_strip()
            self.strip.ask_heard(self._heard_question(heard), again, *self._heard_yes_text(heard))
            return
        super().save(purpose=purpose)

    def _mix_show(self):
        super()._mix_show()
        if getattr(self, "strip", None) is not None:
            self.strip.sync()

    def _mix_changed(self, *a):
        super()._mix_changed(*a)
        self.strip.sound_changed()
        self.strip.sync()

    def _clip_sound_set(self, on):
        super()._clip_sound_set(on)
        self.strip.sync()

    def _saved(self, ok, out, why):
        super()._saved(ok, out, why)
        if not self._closed:
            self.strip.show_btn.setEnabled(bool(self._last_out))

    # ---- the plan and the position
    def edit_plan(self) -> clipedit.Edit:
        """What will be saved: the start/end range (no crop, drawings or fades beside the tables)."""
        tl = self.timeline
        return clipedit.Edit([clipedit.Part(tl.start, tl.end, 1.0)], None, [], 0.0, 0.0)

    def goto(self, t: float):
        """The playhead to source second ``t``: stops a playback, asks the scrub thread for the picture."""
        if self.playing:
            self._stop_player()
        if getattr(self, "media", None) is not None and self.media.isVisible():
            self.media.hide()                   # 1.57.109: a still from the scrub thread again
            self.preview.show()
        t = min(max(0.0, float(t)), self.info.duration or 0.0)
        self.timeline.set_position(t)
        self._show_pos()
        self._scrub(t)

    def _segments(self) -> list:
        start = self.timeline.pos
        end = self.timeline.end if start < self.timeline.end - 0.05 else self.info.duration
        return [(start, end, 1.0, start)]

    # ---- 1.57.109: playback through QtMultimedia (the player above the tiles; qt_media)
    def _media_ok(self) -> bool:
        return self.media is not None and self.info.ok and not self.sharing and not (self.look is not None and self.look.only_part())

    def toggle_play(self):
        if not self._media_ok():
            return super().toggle_play()
        if self.playing:
            self._play_to = None
            self._stop_player()
            return
        segs = self._segments()
        if not segs or not self.media.open(self.path):
            return super().toggle_play()
        start, end = segs[0][0], segs[0][1]
        self.playing, self._played_no = True, self._asked_no
        self._show_playing(True)
        self.media.set_sound(self.sound_box.isChecked(), self._volume)
        self._no_output = self._sound_wanted() and self.info.audio_tracks > 0 and not has_output()
        self.preview.hide()
        self.media.show()
        self.media.play(start, end if end < (self.info.duration or 0.0) - 0.05 else None)

    def _stop_player(self):
        if self.media is not None:
            self.media.pause()
        super()._stop_player()

    def _media_at(self, t):
        if self.playing:
            if self._no_output:
                self._tell_silent()
            self._played_at(t)
            self._show_pos()

    def _media_ended(self):
        if self.playing:
            self._finish_playing()

    def _media_failed(self, _reason):
        """The file is not for QtMultimedia (codec, no picture): the ffmpeg path from here on, for this window."""
        media, self.media = self.media, None
        at, was = self.timeline.pos, self.playing
        media.hide()
        self.preview.show()
        self.playing = False
        self._show_playing(False)
        self.goto(at)
        if was:
            super().toggle_play()

    def _after_playing(self, back):
        if self.media is not None and back is None and self.media.isVisible():
            self._show_pos()                    # the paused picture is the playhead's – no ffmpeg look needed
            return
        self.goto(back if back is not None else self.timeline.pos)

    def stop(self):
        super().stop()
        if self.media is not None:              # the page was left: the file is let go …
            self.media.release()
            if self.media.isVisible():          # … and the still of the playhead stands where the picture was
                self.goto(self.timeline.pos)

    def _release(self):
        self._view_timer.stop()
        if getattr(self, "media", None) is not None:          # 1.57.137: the player outlives the window until it
            m, self.media = self.media, None                  # has let the file go (qt_media.MediaView.dispose)
            m.dispose()
        super()._release()

    def _played_at(self, t):
        self.timeline.set_position(t)

    def step(self, seconds: float):
        self.goto(self.timeline.pos + seconds)

    def step_frame(self, n: int):
        self.goto(self.timeline.pos + n / max(1.0, self.info.fps))

    def set_start(self):
        self.timeline.set_range(self.timeline.pos, max(self.timeline.end, self.timeline.pos + 0.1))
        self._show_range()

    def set_end(self):
        self.timeline.set_range(min(self.timeline.start, self.timeline.pos - 0.1), self.timeline.pos)
        self._show_range()

    def next_mark(self):
        later = [m for m in self.marks if m > self.timeline.pos + 0.05]
        if later or self.marks:
            self.goto(later[0] if later else self.marks[0])

    def _show_pos(self):
        total = clipedit.fmt_pos(self.info.duration)
        steady_text(self.pos_label, f"{clipedit.fmt_pos(self.timeline.pos)} / {total}", like=f"{total} / {total}")

    def _show_range(self):
        tl = self.timeline
        self.range_label.setText(_("Clip: {start} – {end} ({length} s)", start=clipedit.fmt_pos(tl.start),
                                   end=clipedit.fmt_pos(tl.end), length=f"{tl.end - tl.start:.1f}"))
        self.strip.range.setText(self.range_label.text())
        self._show_size()
        if not self.name_edit.isModified() or not self.name_edit.text():
            self.name_edit.setText(clipedit.clip_name(self.path, tl.start, tl.end))
            self.name_edit.setCursorPosition(0)                  # 1.12.2: the start of the name, not its cut end
            self.name_edit.setModified(False)

    def watch_clip(self):
        """1.6.1: play the clip as it will be saved – from its start to its end, then back to its start."""
        tl = self.timeline
        self.goto(tl.start)
        self._play_to = tl.start
        self.toggle_play()

    def range_around(self, first: float, last: float):
        """FSC-0080: a sign was clicked – the clip starts 20 s before it and ends 10 s after, as with a mark on opening."""
        self.timeline.set_range(first - MARK_BEFORE_S, last + MARK_AFTER_S)
        self.goto(self.timeline.start)

    def _timeline_pick(self, ident, t):
        """1.8.10: the right-click menu of the strip."""
        tl = self.timeline
        if ident == "seek":
            self.goto(t)
        elif ident == "start" and t < tl.end - 0.1:
            tl.set_range(t, tl.end)
            self._show_range()
            self.goto(t)
        elif ident == "end" and t > tl.start + 0.1:
            tl.set_range(tl.start, t)
            self._show_range()
        elif ident == "still":
            self.save_still(t)

    # ---- keys
    def keyPressEvent(self, e):
        k, mods = e.key(), e.modifiers()
        big, frame = bool(mods & Qt.ShiftModifier), bool(mods & Qt.ControlModifier)
        if k == Qt.Key_Space:
            self.toggle_play()
        elif k == Qt.Key_Left:
            self.step_frame(-1) if frame else self.step(-(STEP_BIG if big else STEP_SMALL))
        elif k == Qt.Key_Right:
            self.step_frame(1) if frame else self.step(STEP_BIG if big else STEP_SMALL)
        elif k == Qt.Key_I:
            self.set_start()
        elif k == Qt.Key_O:
            self.set_end()
        elif k == Qt.Key_M:
            self.next_mark()
        elif k == Qt.Key_Home:
            self.goto(0.0)
        elif k == Qt.Key_End:
            self.goto(self.info.duration)
        elif k == Qt.Key_Escape:                              # one step per press; the page's player is not closed by it
            if self.preview.cancel_gesture() or self.timeline.cancel_gesture():
                pass
            elif self.sharing:
                self.share(False)
            elif self.isWindow():
                self.close()
        elif k == Qt.Key_Delete and self.sharing:             # never passed on: beside the tiles it deletes the clip
            self.preview.remove_selected()
        else:
            super().keyPressEvent(e)
