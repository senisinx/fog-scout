"""Plays a recording or a clip with QtMultimedia (1.57.109, user: „die schnellste Option, Clips und Videos anzuzeigen
und abzuspielen“): picture and sound from one QMediaPlayer, in step, without an ffmpeg process per start and without
WAV pieces – the player above the clip and recording tiles (qt_clip.ClipWindow ``player_only``). Cutting, effects,
censor boxes and the big editor stay on the ffmpeg path (clipedit.FramePlayer): this player shows the file as it is.

Rules (CLAUDE.md, docs/regeln/obs.md „ffmpeg nur aus imageio-ffmpeg“): under Windows the **Media Foundation** backend
of Windows decodes (``BACKEND``, forced before QtMultimedia loads – Qt's own FFmpeg plugin and its avcodec DLLs are
never loaded, and the .exe leaves them out: installer/fogscout.spec ``UNUSED``). Only local files of the program's
own folders (``QUrl.fromLocalFile`` of an existing file – never a network address), nothing is written, no camera,
microphone or screen capture. Any failure (no decoder for the codec, e.g. HEVC/AV1 without the Windows extension;
no picture within ``FIRST_FRAME_S``) says ``failed`` once and the caller falls back to the ffmpeg path."""
from __future__ import annotations

import logging
import os
import sys

from PySide6.QtCore import QTimer, QUrl, Signal
from PySide6.QtWidgets import QVBoxLayout, QWidget

log = logging.getLogger(__name__)
BACKEND = "windows"                 # Windows' Media Foundation (hardware decoding, no FFmpeg DLLs of Qt)
SEEK_SLACK_S = 2.5                  # s: a position this close to a jump's target is the jump's (a key frame earlier)
FIRST_FRAME_S = 3.0                 # s: no picture after play() this long – the file is not for this player
_LOADED = None                      # (QtMultimedia, QtMultimediaWidgets) or False after a failed import


def _modules():
    """QtMultimedia, imported once – under Windows only after the backend is fixed (it is read when the first player
    is made). None when PySide6-Addons is missing (an older installation): the caller keeps the ffmpeg path."""
    global _LOADED
    if _LOADED is None:
        if sys.platform == "win32":
            os.environ["QT_MEDIA_BACKEND"] = BACKEND        # forced: a value from outside never picks FFmpeg
        try:
            from PySide6 import QtMultimedia, QtMultimediaWidgets
            _LOADED = (QtMultimedia, QtMultimediaWidgets)
        except ImportError as e:
            log.info("QtMultimedia nicht verfügbar (%s) – Abspielen über ffmpeg", type(e).__name__)
            _LOADED = False
    return _LOADED or None


def available() -> bool:
    return _modules() is not None


class MediaView(QWidget):
    """The picture of a QMediaPlayer (QVideoWidget: drawn by Qt, no copy per frame through Python) with its sound.
    ``position(seconds)`` while it plays, ``ended()`` at ``until`` or the end of the file, ``failed(reason)`` once
    when the file cannot be played here. Seconds everywhere; all signals in the window's thread (Qt's own)."""
    position = Signal(float)
    ended = Signal()
    failed = Signal(str)
    picture = Signal(float, object)         # 1.57.110: (seconds, QImage) with ``to_height`` – the editor's preview

    def __init__(self, parent=None, to_height: int | None = None, fps_cap: float = 30.0):
        """``to_height`` (1.57.110, the big editor): no picture of its own – each frame (at most ``fps_cap`` a
        second) goes out as a QImage of that height through ``picture``, so the editor's preview draws it with its
        censor boxes, drawings and crop frame on top (measured: ~9 ms per picture in the window's thread)."""
        super().__init__(parent)
        mm, mw = _modules()
        self.player = mm.QMediaPlayer(self)
        self.audio = mm.QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        self.to_height = to_height
        self._gap = 1.0 / max(1.0, float(fps_cap))
        self._last_pic = 0.0
        if to_height:
            self.video = None
            self.sink = mm.QVideoSink(self)
            self.player.setVideoOutput(self.sink)
        else:
            lay = QVBoxLayout(self)
            lay.setContentsMargins(0, 0, 0, 0)
            self.video = mw.QVideoWidget(self)
            lay.addWidget(self.video)
            self.player.setVideoOutput(self.video)
            self.sink = self.video.videoSink()
        self._mm = mm
        self.path = None
        self.until = None                   # s: playback stops here (None = the end of the file)
        self.frames = 0                     # pictures shown since the last play() (tests, the first-frame check)
        self._pending = None                # s: where to start once the file is loaded (a seek before is ignored)
        self._seek_to = None                # s: the last jump – until a position near it arrives, older ones are stale
        self._done = False                  # ``ended`` was said for this play()
        self._broken = False
        self.player.positionChanged.connect(self._moved)
        self.player.mediaStatusChanged.connect(self._status)
        self.player.errorOccurred.connect(lambda _e, text: self._fail(text or "error"))
        self.sink.videoFrameChanged.connect(self._frame)
        self._watch = QTimer(self)
        self._watch.setSingleShot(True)
        self._watch.timeout.connect(lambda: self.frames or self._fail("no picture"))

    # ---- what the caller does
    def open(self, path: str) -> bool:
        """The file to play – only an existing local file (never a URL); False when it is not one."""
        if not path or not os.path.isfile(path):
            return False
        if path != self.path:
            self.path = path
            self.player.setSource(QUrl.fromLocalFile(os.path.abspath(path)))
        return True

    def set_rate(self, rate: float):
        """1.57.110: the clip's tempo (×0.5 … ×4, J/K/L) – Qt plays faster or slower, the sound with it."""
        self.player.setPlaybackRate(max(0.1, float(rate or 1.0)))

    def play(self, start: float, until: float | None = None):
        if self._broken or self.path is None:
            return
        self.until = until
        self._last_pic = 0.0
        self._seek_to = max(0.0, start)     # CI (windows): Media Foundation seeks later – a position of the stretch
        #                                     before (past this ``until``) arrived first and ended the new one at once
        self._done = False                  # ``ended`` once per play()
        self.frames = 0
        self._watch.start(int(FIRST_FRAME_S * 1000))
        st = self._mm.QMediaPlayer.MediaStatus
        if self.player.mediaStatus() in (st.NoMedia, st.LoadingMedia):
            self._pending = max(0.0, start)             # measured: setPosition while loading is dropped – it played
            return                                      # from 0; _status starts it at LoadedMedia
        self._pending = None
        self.player.setPosition(int(max(0.0, start) * 1000))
        self.player.play()

    def pause(self):
        self._watch.stop()
        self._pending = None
        if self.player.playbackState() == self._mm.QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()

    def set_sound(self, on: bool, volume: float = 1.0):
        self.audio.setMuted(not on)
        self.audio.setVolume(max(0.0, min(1.0, float(volume))))

    def seconds(self) -> float:
        return self.player.position() / 1000.0

    def playing(self) -> bool:
        """Playing or about to (the file still loads and the start waits for it)."""
        return (self._pending is not None
                or self.player.playbackState() == self._mm.QMediaPlayer.PlaybackState.PlayingState)

    def release(self):
        """The file is let go (Windows keeps it open while it is the source – a recording could not be moved or
        deleted): before the window closes and when the page is left."""
        self._watch.stop()
        self._pending = None
        self.player.stop()
        self.player.setSource(QUrl())
        self.path = None

    # ---- Qt's signals
    def _fresh(self, t: float) -> bool:
        """Is media second ``t`` (a position or a frame's own time) of the stretch asked for? After a jump Media
        Foundation still delivers some of the stretch before: anything outside [target − SEEK_SLACK_S, until +
        SEEK_SLACK_S] is from there. One near the target shows the jump has landed – from then on all count."""
        if self._seek_to is None:
            return True
        hi = (self.until if self.until is not None else float("inf")) + SEEK_SLACK_S
        if not self._seek_to - SEEK_SLACK_S <= t <= hi:
            return False
        if t <= self._seek_to + SEEK_SLACK_S:
            self._seek_to = None
        return True

    def _end(self):
        if not self._done:
            self._done = True
            self.pause()
            self.ended.emit()

    def _frame(self, frame):
        self.frames += 1
        if self._pending is not None or not frame.isValid():
            return
        us = frame.startTime()                                  # the frame's own media time (µs; −1 unknown)
        t = us / 1e6 if us is not None and us >= 0 else self.player.position() / 1000.0
        if not self._fresh(t):
            return                                              # a picture from before the jump
        if self.until is not None and t >= self.until and self.playing():
            self._end()                                         # positions may come rarely (MF): the frame says it
            return
        if not self.to_height:
            return
        import time
        now = time.monotonic()
        if now - self._last_pic < self._gap * 0.9:              # at most fps_cap pictures a second to the preview
            return
        self._last_pic = now
        img = frame.toImage()
        if img.isNull():
            return
        if img.height() > self.to_height:
            from PySide6.QtCore import Qt
            img = img.scaledToHeight(self.to_height, Qt.SmoothTransformation)
        self.picture.emit(t, img)

    def _moved(self, ms):
        t = ms / 1000.0
        if self._pending is not None or not self.playing() or self._done:
            return                                      # the 0 of a file still loading is not the playhead
        if not self._fresh(t):
            return                                      # from before the jump
        self.position.emit(t)
        if self.until is not None and t >= self.until:
            self._end()

    def _status(self, status):
        st = self._mm.QMediaPlayer.MediaStatus
        if status == st.LoadedMedia and self._pending is not None:
            start, self._pending = self._pending, None
            self.player.setPosition(int(start * 1000))
            self.player.play()
        elif status == st.EndOfMedia:
            self._watch.stop()
            self._end()
        elif status == st.InvalidMedia:
            self._fail("invalid media")

    def _fail(self, reason: str):
        if self._broken:
            return
        self._broken = True
        self._watch.stop()
        try:
            self.player.stop()
        except RuntimeError:                # the C++ side already went with the window
            return
        log.info("Abspielen mit QtMultimedia nicht möglich (%s) – weiter über ffmpeg", reason[:80])
        self.failed.emit(reason)


QT_FFMPEG_DLLS = ("avcodec-61.dll", "avformat-61.dll", "avutil-59.dll", "swresample-5.dll", "swscale-8.dll")


def qt_ffmpeg_loaded() -> list:
    """Windows: Qt's FFmpeg libraries this process has loaded – must stay empty (``BACKEND``; the self-test and
    tests/test_windows.py check it). Elsewhere always empty (the backend there is only for the tests)."""
    if sys.platform != "win32":
        return []
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
    k32.GetModuleHandleW.restype = ctypes.c_void_p
    return [n for n in QT_FFMPEG_DLLS if k32.GetModuleHandleW(n)]


def probe(path: str, wait_s: float = 8.0) -> dict:
    """Play ``path`` silently in a hidden-size view until the first picture (self-test, tests, measuring): {"ok",
    "first_ms" (play() → first picture), "reason"}. Needs the QApplication."""
    import time
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None or not available():
        return {"ok": False, "first_ms": None, "reason": "QtMultimedia fehlt"}
    view = MediaView()
    view.resize(320, 180)
    view.show()
    view.set_sound(False)
    failed = []
    view.failed.connect(failed.append)
    t0 = time.perf_counter()
    first = None
    if view.open(path):
        view.play(0.0)
        deadline = t0 + wait_s
        while time.perf_counter() < deadline and not failed:
            app.processEvents()
            if view.frames:
                first = time.perf_counter()
                break
            time.sleep(0.002)
    else:
        failed.append("keine Datei")
    view.release()
    view.close()
    view.deleteLater()
    app.processEvents()
    return {"ok": first is not None, "first_ms": None if first is None else round((first - t0) * 1000),
            "reason": (failed or [""])[0] if first is None else ""}
