"""The player above the clip and recording tiles through QtMultimedia (1.57.109, qt_media): it plays picture and sound
from one QMediaPlayer, moves the strip, pauses on its own picture, gives the file back when the page is left, and a
file it cannot play falls back to the ffmpeg path. Offscreen; under Linux Qt's FFmpeg backend decodes (only here –
under Windows Media Foundation, tests/test_windows.py). Skipped without imageio-ffmpeg or PySide6-Addons."""
import ast
import os
import subprocess
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import obsrec  # noqa: E402

FF = obsrec.ffmpeg_exe()
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("media") / "2026-10-17 21-40 Coal Tower – Nurse – Clip.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=8:size=320x180:rate=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=8",
                    "-c:v", "libx264", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", path], check=True, timeout=120)
    return path


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtMultimedia", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def _pump(app, until, seconds=15):
    deadline = time.time() + seconds
    while time.time() < deadline and not until():
        app.processEvents()
        time.sleep(0.005)
    return until()


def _player(clip, tmp_path, marks=(), **kw):
    from fogscout import qt_clip
    win = qt_clip.ClipWindow(clip, list(marks), str(tmp_path / "Clips"), sound=False, compact=True, player_only=True,
                             **kw)
    win.resize(640, 480)
    win.show()
    return win


def test_the_player_above_the_tiles_plays_through_qtmultimedia_and_gives_the_file_back(qapp, clip, tmp_path):
    """Play: the media view shows instead of the scrub picture, no ffmpeg player and no WAV start, the strip
    follows; pause keeps the view (its picture is the playhead's); a click on the strip goes back to the scrub
    picture; leaving the page lets go of the file."""
    win = _player(clip, tmp_path)
    try:
        assert win.media is not None and win.info.ok
        win.toggle_play()
        assert win.playing and win.player is None and win._wav is None
        assert win.media.isVisibleTo(win) and not win.preview.isVisibleTo(win)
        assert _pump(qapp, lambda: win.media.frames > 3 and win.timeline.pos > 0.3)
        assert win.pos_label.text().startswith("0:00.") or win.pos_label.text().startswith("0:01.")
        win.toggle_play()                                                    # pause
        assert not win.playing and win.media.isVisibleTo(win) and not win.media.playing()
        at = win.timeline.pos
        assert at > 0.3
        win.goto(1.0)                                                        # a click on the strip
        assert win.preview.isVisibleTo(win) and not win.media.isVisibleTo(win) and win.timeline.pos == 1.0
        win.toggle_play()
        assert _pump(qapp, lambda: win.media.frames > 0)
        win.stop()                                                           # the page was left
        assert win.media.path is None and not win.playing
        assert win.preview.isVisibleTo(win) and not win.media.isVisibleTo(win)   # a still, no black box
        win.toggle_play()                                                    # plays again from the playhead
        assert win.playing and win.media.path == clip
        assert _pump(qapp, lambda: win.timeline.pos > 1.2)
    finally:
        win.stop()
        win.close()


def test_playback_starts_where_the_playhead_is_even_while_the_file_still_loads(qapp, clip, tmp_path):
    """Measured (1.57.109): a seek right after the file was set was dropped by Qt and the player started at 0 –
    the start now waits for LoadedMedia, and no position from before reaches the strip."""
    from fogscout import qt_media
    view = qt_media.MediaView()
    seen = []
    view.position.connect(seen.append)
    try:
        assert view.open(clip)
        view.play(5.0)
        assert _pump(qapp, lambda: len(seen) >= 3)
        assert min(seen) >= 4.9, seen[:5]
    finally:
        view.release()
        view.close()


def test_autoplay_starts_the_media_player_and_it_stops_at_the_end_of_the_range(qapp, clip, tmp_path):
    """``autoplay`` (a clicked tile) plays at once; a range ending before the file ends stops there."""
    win = _player(clip, tmp_path, marks=[3.0], autoplay=True)               # a mark: 0 … 3 + MARK_AFTER_S (8 s file)
    try:
        assert win.playing and win.media.isVisibleTo(win)
        win.stop()
        win.timeline.set_range(0.0, 1.0)
        win.goto(0.2)
        win.toggle_play()
        assert win.media.until == pytest.approx(1.0)
        assert _pump(qapp, lambda: not win.playing, 10)
        assert 0.9 <= win.timeline.pos <= 1.5
    finally:
        win.stop()
        win.close()


def test_a_file_qtmultimedia_cannot_play_falls_back_to_ffmpeg(qapp, clip, tmp_path):
    """A failure (codec without a decoder, no picture in time) hands over to the FramePlayer from the playhead, for
    this window – the media view is gone and the scrub picture is back."""
    win = _player(clip, tmp_path)
    try:
        win.toggle_play()
        assert _pump(qapp, lambda: win.media.frames > 0)
        media = win.media
        media._fail("no decoder")                                           # what errorOccurred would do
        assert win.media is None and media.isHidden() and win.preview.isVisibleTo(win)
        assert win.playing and win.player is not None                        # the ffmpeg path took over
        win.toggle_play()
        assert not win.playing
        win.toggle_play()                                                    # and stays for this window
        assert win.player is not None
    finally:
        win.stop()
        win.close()


def test_the_view_opens_only_existing_local_files(qapp, tmp_path):
    from fogscout import qt_media
    view = qt_media.MediaView()
    try:
        for bad in ("", "https://example.com/a.mp4", str(tmp_path / "missing.mkv"), str(tmp_path)):
            assert view.open(bad) is False and view.path is None
    finally:
        view.release()
        view.close()


def test_without_qtmultimedia_the_player_keeps_the_ffmpeg_path(clip, tmp_path, monkeypatch):
    """An installation without PySide6-Addons (start.bat before the next dependency update): no media view."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_media, qt_window
    qt_window.application()
    monkeypatch.setattr(qt_media, "available", lambda: False)
    win = _player(clip, tmp_path)
    try:
        assert win.media is None
        win.toggle_play()
        assert win.playing and win.player is not None
    finally:
        win.stop()
        win.close()


def test_windows_gets_the_media_foundation_backend_before_qtmultimedia_loads(monkeypatch):
    """docs/regeln/obs.md: ffmpeg only from imageio-ffmpeg – under Windows QT_MEDIA_BACKEND is forced to Windows'
    own Media Foundation (a value from outside never picks Qt's FFmpeg plugin) before the first import."""
    from fogscout import qt_media
    monkeypatch.setattr(qt_media, "_LOADED", None)
    monkeypatch.setattr(qt_media.sys, "platform", "win32")
    monkeypatch.setenv("QT_MEDIA_BACKEND", "ffmpeg")
    qt_media._modules()
    assert os.environ["QT_MEDIA_BACKEND"] == "windows" == qt_media.BACKEND


def test_the_media_module_uses_only_local_file_urls():
    """Never a network address: every QUrl in qt_media is QUrl.fromLocalFile(…) or the empty QUrl() of release."""
    with open(os.path.join(ROOT, "fogscout", "qt_media.py"), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            f = node.func
            if isinstance(f, ast.Name) and f.id == "QUrl":
                assert not node.args, ast.dump(node)
            if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id == "QUrl":
                assert f.attr == "fromLocalFile", f.attr
