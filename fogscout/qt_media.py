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

from PySide6.QtCore import Q_ARG, QMetaObject, Qt, QTimer, QUrl, Signal, qVersion
from PySide6.QtWidgets import QVBoxLayout, QWidget

from .diagnose import head
from .qt_common import later

log = logging.getLogger(__name__)
BACKEND = "windows"                 # Windows' Media Foundation (hardware decoding, no FFmpeg DLLs of Qt)
SEEK_SLACK_S = 2.5                  # s: a position this close to a jump's target is the jump's (a key frame earlier)
SETTLE_S = 0.25                     # s: a jump counts as landed after this at the latest (no position came near it)
POS_EVERY_S = 0.1                   # s: ``position`` from the pictures at most this often
FIRST_FRAME_S = 3.0                 # s: no picture after play() this long – the file is not for this player
DISPOSE_WAIT_S = 2.0                # s: a disposed view waits this long at most for its player to let the file go
SLOW_PICTURE_S = 0.04               # s: a picture for the editor's preview may cost this much of the window's thread …
SLOW_PICTURES = 3                   # … this many slower ones in a row: this size is not for this player (``_cost``)
SLOW_SIZES = set()                  # (width, height) of files whose pictures were too slow – until the program ends
_PARKED = []                        # views disposed but not deleted yet (dispose): kept alive until NoMedia
_LOADED = None                      # (QtMultimedia, QtMultimediaWidgets) or False after a failed import


HEAP_FIX = (6, 12, 2)               # the first Qt whose Media Foundation player does not damage the heap (heap_bug)


def heap_bug() -> bool:
    """1.57.203 (QTBUG-153557): in Qt's Media Foundation backend a thread of Windows replaces the picture format while
    the window's thread copies it – freed twice, 0xc0000374, the whole program gone. Seen twice in the Windows CI and
    reproduced (native stack: processEvents → windowsmediaplugin → free); nothing in Python can lock it, and it does
    not depend on how a view is deleted. Fixed upstream on 2026-12-18 (e1b63b5877), in no 6.11 release and not in
    6.12.1. When Qt is raised: check that the fix is in it."""
    if sys.platform != "win32":
        return False
    return tuple(int(n) for n in qVersion().split(".")[:3]) < HEAP_FIX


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
    """False: every caller plays the ffmpeg way (the package is missing, or this Qt can crash – ``heap_bug``)."""
    return not heap_bug() and _modules() is not None


def too_slow(width: int, height: int) -> bool:
    """1.57.167: pictures of this size were too slow to hand to the editor's preview (``MediaView._cost``) – the
    editor takes the ffmpeg path for such a file from the start."""
    return (int(width or 0), int(height or 0)) in SLOW_SIZES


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
        self._loading = False               # "asked"/"loading": a new source is on its way (setSource is queued)
        self._seek_to = None                # s: the last jump's target (the stretch's start)
        self._seek_at = 0.0                 # monotonic time of the jump
        self._landed = None                 # monotonic time the jump counted as landed (None: not yet) – from then
        #                                     on the playhead is the clock's: start + elapsed × rate (CI, windows:
        #                                     Media Foundation reports positions late and rarely and its frames carry
        #                                     no time of the file – neither may move or end a stretch)
        self._rate = 1.0
        self._last_pos = 0.0
        self._done = False                  # ``ended`` was said for this play()
        self._broken = False
        self._slow = 0                      # pictures in a row that cost more than SLOW_PICTURE_S
        self.player.positionChanged.connect(self._moved)
        self.player.mediaStatusChanged.connect(self._status)
        self.player.errorOccurred.connect(lambda _e, text: self._fail(text or "error"))
        self.sink.videoFrameChanged.connect(self._frame)
        self._watch = QTimer(self)
        self._watch.setSingleShot(True)
        self._watch.timeout.connect(lambda: self.frames or self._fail("no picture"))
        self._settle = QTimer(self)         # a jump lands after SETTLE_S at the latest – also without any picture
        self._settle.setSingleShot(True)    # or position (CI windows: neither came for a ×4 stretch – it hung)
        self._settle.timeout.connect(lambda: self._landed is None and self.playing() and self._land())
        self._stop_at = QTimer(self)        # the end of the stretch by the clock (its output length)
        self._stop_at.setSingleShot(True)
        self._stop_at.setTimerType(Qt.PreciseTimer)
        self._stop_at.timeout.connect(self._end)

    # ---- what the caller does
    def open(self, path: str) -> bool:
        """The file to play – only an existing local file (never a URL); False when it is not one."""
        if not path or not os.path.isfile(path):
            return False
        if path != self.path:
            self.path = path
            self._loading = "asked"             # until its LoadedMedia: a play() waits for it (_pending)
            self._later("setSource", QUrl.fromLocalFile(os.path.abspath(path)))
        return True

    def _later(self, slot: str, *args):
        """CI (linux, a native stack of the hang): stop()/setSource() tear the playback down, and a Qt thread of
        the backend then destroyed an object whose PySide wrapper waited for Python's GIL – while the window's
        thread held the GIL inside stop() and waited for that thread's mutex. Such calls go through the event loop
        (queued, no Python on the way): Qt runs them while the GIL is free."""
        QMetaObject.invokeMethod(self.player, slot, Qt.QueuedConnection,
                                 *[Q_ARG(type(a), a) for a in args])

    def set_rate(self, rate: float):
        """1.57.110: the clip's tempo (×0.5 … ×4, J/K/L) – Qt plays faster or slower, the sound with it."""
        self._rate = max(0.1, float(rate or 1.0))
        self.player.setPlaybackRate(self._rate)

    def play(self, start: float, until: float | None = None):
        if self._broken or self.path is None:
            return
        self.until = until
        self._last_pic = 0.0
        import time
        self._seek_to = max(0.0, start)
        self._seek_at = time.monotonic()
        self._landed = None
        self._stop_at.stop()
        self._settle.stop()
        self._done = False                  # ``ended`` once per play()
        self.frames = 0
        self._watch.start(int(FIRST_FRAME_S * 1000))
        st = self._mm.QMediaPlayer.MediaStatus
        if self._loading or self.player.mediaStatus() in (st.NoMedia, st.LoadingMedia):
            self._pending = max(0.0, start)             # measured: setPosition while loading is dropped – it played
            return                                      # from 0; _status starts it at LoadedMedia
        self._pending = None
        self.player.setPosition(int(max(0.0, start) * 1000))
        self._settle.start(int(SETTLE_S * 1000))
        self.player.play()

    def pause(self):
        self._watch.stop()
        self._stop_at.stop()
        self._settle.stop()
        self._pending = None
        self._landed = None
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
        self._stop_at.stop()
        self._settle.stop()
        self._pending = None
        self._landed = None
        self._loading = False
        self._later("stop")
        self._later("setSource", QUrl())
        self.path = None

    def dispose(self):
        """1.57.137: the view goes for good – the file is let go (``release``: stop and an empty source, queued), and
        the view with its player is deleted only once the player says NoMedia, at most DISPOSE_WAIT_S later. Until
        then it hangs on no window (a closing window deleted its children with it) and Python keeps it (``_PARKED``).
        CI (windows (3.14), run 46971432105): ``probe`` deleted its view right after the queued stop/setSource and
        the next view crashed in processEvents() with a heap corruption (0xc0000374) – Media Foundation still tore
        the old stream down on its own threads while Qt deleted the objects under it. (1.57.203: that was a guess and
        not the cause – the same crash came with views that were never deleted, see ``heap_bug``.)"""
        if self in _PARKED:
            return
        self.release()
        self._broken = True                 # no "failed" from the teardown, and nothing reaches the closed window
        import warnings
        with warnings.catch_warnings():     # PySide warns about a signal nothing was connected to
            warnings.simplefilter("ignore", RuntimeWarning)
            for sig in (self.position, self.ended, self.failed, self.picture):
                try:
                    sig.disconnect()
                except (RuntimeError, TypeError):
                    pass                    # nothing was connected
        self.hide()
        if self.parent() is not None:
            self.setParent(None)
        _PARKED.append(self)
        no_media = self._mm.QMediaPlayer.MediaStatus.NoMedia
        self.player.mediaStatusChanged.connect(lambda s: s == no_media and self._disposed())
        later(int(DISPOSE_WAIT_S * 1000), self, self._disposed)

    def _disposed(self):
        if self in _PARKED:
            _PARKED.remove(self)
            self.deleteLater()

    # ---- Qt's signals
    def _land(self):
        """The jump counts as landed: the clock of the stretch starts, and its end is timed by its output length."""
        import time
        self._settle.stop()
        self._landed = time.monotonic()
        self._seek_at = self._landed
        if self.until is not None:
            self._stop_at.start(max(0, int((self.until - self._seek_to) / self._rate * 1000)))

    def _now(self) -> float:
        """Media second of the playhead – by the clock since the landing (start + elapsed × rate)."""
        import time
        if self._landed is None:
            return self._seek_to or 0.0
        t = self._seek_to + (time.monotonic() - self._landed) * self._rate
        return min(t, self.until) if self.until is not None else t

    def _end(self):
        if not self._done:
            self._done = True
            if self.until is not None and self._landed is not None:
                self.position.emit(self.until)      # the playhead at the end, not where the last picture left it
            self.pause()
            self.ended.emit()

    def _frame(self, frame):
        self.frames += 1
        if self._pending is not None or self._done or not frame.isValid() or not self.playing():
            return
        if self._landed is None:
            import time
            if time.monotonic() - self._seek_at < SETTLE_S:
                return                                          # maybe a picture from before the jump: dropped
            self._land()
        t = self._now()
        import time
        now = time.monotonic()
        if now - self._last_pos >= POS_EVERY_S:
            self._last_pos = now
            self.position.emit(t)
        if not self.to_height or now - self._last_pic < self._gap * 0.9:
            return                                              # at most fps_cap pictures a second to the preview
        self._last_pic = now
        began = time.perf_counter()
        img = frame.toImage()
        if img.isNull():
            return
        size = (img.width(), img.height())
        if img.height() > self.to_height:
            from PySide6.QtCore import Qt
            img = img.scaledToHeight(self.to_height, Qt.SmoothTransformation)
        self.picture.emit(t, img)
        self._cost(time.perf_counter() - began, size)

    def _cost(self, seconds: float, size: tuple):
        """1.57.167 (user: the big editor froze on a 3440×1440 recording while DBD ran – measured there: 130–170 ms
        per picture in the window's thread, read from Media Foundation's frame either way (toImage or map), 4 pictures
        a second and a window that no longer answered; the ffmpeg path hands over small pictures from its own
        process). SLOW_PICTURES in a row above SLOW_PICTURE_S: ``failed`` – the caller plays on over ffmpeg – and
        the size is remembered (``too_slow``), so the next editor does not try again."""
        self._slow = self._slow + 1 if seconds > SLOW_PICTURE_S else 0
        if self._slow >= SLOW_PICTURES:
            SLOW_SIZES.add((int(size[0]), int(size[1])))
            self._fail("slow pictures")

    def _moved(self, ms):
        """Qt's positions only say that a jump has landed (one near its target) – they never move or end a stretch
        (late ones from before a jump did both, CI windows)."""
        if self._pending is not None or self._landed is not None or self._seek_to is None or not self.playing():
            return
        if abs(ms / 1000.0 - self._seek_to) <= SEEK_SLACK_S:
            self._land()

    def _status(self, status):
        st = self._mm.QMediaPlayer.MediaStatus
        if status == st.LoadingMedia and self._loading:
            self._loading = "loading"           # the queued setSource has run – its LoadedMedia counts
            return
        if status == st.LoadedMedia and self._loading:
            if self._loading != "loading":
                return                          # from a stop() queued before it (same file): not the new load
            self._loading = False
        if status == st.LoadedMedia and self._pending is not None:
            start, self._pending = self._pending, None
            self.player.setPosition(int(start * 1000))
            import time
            self._seek_at = time.monotonic()
            self._settle.start(int(SETTLE_S * 1000))
            self.player.play()
        elif status == st.EndOfMedia:
            if self.until is None or self._landed is not None:  # a late one from before a jump ends nothing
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
            self._later("stop")
        except RuntimeError:                # the C++ side already went with the window
            return
        log.info("Abspielen mit QtMultimedia nicht möglich (%s) – weiter über ffmpeg", head(reason, 80))
        self.failed.emit(head(reason, 400))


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
    view.dispose()                          # 1.57.137: deleted once the player has let the file go
    app.processEvents()
    return {"ok": first is not None, "first_ms": None if first is None else round((first - t0) * 1000),
            "reason": (failed or [""])[0] if first is None else ""}
