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
    from fogscout import qt_media, qt_window
    if qt_media.heap_bug():
        pytest.skip("this Qt can crash here (QTBUG-153557) – the program plays through ffmpeg")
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


def test_a_position_from_before_a_jump_neither_moves_nor_ends_the_new_stretch(qapp, clip):
    """CI (windows, Media Foundation seeks later): after play(1.0, until=2.0) a position of the stretch before
    (5.5 s, past the new end) arrived first and ended the new stretch at once – such stale positions and their
    pictures are ignored until one near the jump comes."""
    from fogscout import qt_media
    view = qt_media.MediaView(to_height=180)
    seen, ended, pics = [], [], []
    view.position.connect(seen.append)
    view.ended.connect(lambda: ended.append(1))
    view.picture.connect(lambda t, img: pics.append(t))
    try:
        assert view.open(clip)
        view.play(5.0)
        assert _pump(qapp, lambda: seen and seen[-1] > 5.2)
        seen.clear()
        pics.clear()
        from PySide6.QtCore import QTimer
        real = view.player.setPosition
        view.player.setPosition = lambda ms: QTimer.singleShot(150, lambda: real(ms))   # a seek as late as MF's
        view.play(1.0, 2.0)
        _pump(qapp, lambda: False, 0.1)                                      # the old positions (~5.5 s) go on
        assert not ended and not seen
        assert _pump(qapp, lambda: ended, 10)                                # the real end of the new stretch
        assert seen and min(seen) >= 1.0 - qt_media.SEEK_SLACK_S and max(seen) < 3.0
        assert all(t < 3.0 for t in pics)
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


def test_windows_plays_through_ffmpeg_until_qt_has_the_heap_fix(monkeypatch):
    """1.57.203 (QTBUG-153557): Qt's Media Foundation player can take the whole program down (0xc0000374) – under
    Windows it is off below 6.12.2, and QtMultimedia is not even loaded; elsewhere and from 6.12.2 on it plays."""
    from fogscout import qt_media
    loads = []
    monkeypatch.setattr(qt_media, "_modules", lambda: loads.append(1) or (1, 2))
    monkeypatch.setattr(qt_media.sys, "platform", "win32")
    for version in ("6.11.2", "6.11.3", "6.12.1"):
        monkeypatch.setattr(qt_media, "qVersion", lambda v=version: v)
        assert qt_media.heap_bug() and not qt_media.available()
        assert qt_media.probe("x.mkv")["ok"] is False
    assert not loads
    for version in ("6.12.2", "6.13.0", "7.0.0"):
        monkeypatch.setattr(qt_media, "qVersion", lambda v=version: v)
        assert not qt_media.heap_bug() and qt_media.available()
    monkeypatch.setattr(qt_media.sys, "platform", "linux")
    monkeypatch.setattr(qt_media, "qVersion", lambda: "6.11.2")
    assert qt_media.available()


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


# ---- 1.57.110: the big editor plays plain stretches through QtMultimedia
def _editor(clip, tmp_path, **kw):
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, kw.pop("marks", []), str(tmp_path / "Clips"), sound=False, **kw)
    win.resize(1200, 800)
    win.show()
    return win


def _ready(app, win):
    assert _pump(app, lambda: win.preview._img is not None and (win.loading is None or win.loading.finished)
                 and win._pstate != "loading", 30)


def test_the_editor_plays_a_plain_stretch_through_qtmultimedia_into_its_own_preview(qapp, clip, tmp_path):
    """No ffmpeg player: Qt's pictures go into the editor's preview (censor boxes and drawings stay on top), the
    playhead follows in output time, the end of the cut ends the playback; closing lets go of the file."""
    from fogscout import clipedit
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        win.parts = [clipedit.Part(1.0, 2.5)]
        win.timeline.set_parts(win.parts)
        win._commit()
        win.goto(0.0)
        shown = []
        real = win.preview.set_frame
        win.preview.set_frame = lambda img, *a: (shown.append(img), real(img, *a))
        win.toggle_play()
        assert win.playing and win._mseg and win.player is None and win._mplayer is not None
        assert _pump(qapp, lambda: len(shown) >= 3 and win.pos > 0.2)
        from PySide6.QtGui import QImage
        assert isinstance(shown[0], QImage) and shown[0].height() <= clipedit.PREVIEW_H
        assert _pump(qapp, lambda: not win.playing, 10)
        assert win.pos == pytest.approx(win.timeline.total(), abs=0.25) and not win._mseg
        m = win._mplayer
    finally:
        win.close()
    assert m.path is None                                                    # the file was let go


def test_the_editor_loads_the_file_into_the_player_before_the_first_play(qapp, clip, tmp_path, monkeypatch):
    """1.57.149 (measured on a 3440×1440 recording): the first play waited 1.5 s for Media Foundation to load the
    file. The player gets the file about a second after the clip is on screen – once, not while something plays,
    and not at all where Qt cannot play (the ffmpeg way)."""
    from fogscout import qt_editor
    monkeypatch.setattr(qt_editor.EditorWindow, "MEDIA_WARM_MS", 50)
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        assert _pump(qapp, lambda: win._mplayer is not None and win._mplayer.path == clip, 10)
        m = win._mplayer
        assert not win.playing and not m.playing()                   # loaded, nothing started
        win._media_warm()
        assert win._mplayer is m                                     # never a second player
        win.goto(0.0)
        win.toggle_play()
        assert win.playing and win._mseg and win._mplayer is m       # the play uses the loaded one
        assert _pump(qapp, lambda: m.frames > 0, 10)
    finally:
        win.close()
    assert m.path is None
    off = _editor(clip, tmp_path)
    try:
        off._media_off = True
        _ready(qapp, off)
        off._media_warm()
        assert off._mplayer is None
    finally:
        off.close()


def test_a_stretch_with_an_effect_plays_the_ffmpeg_way_and_the_cut_goes_on_from_one_to_the_other(qapp, clip, tmp_path):
    """Clip 1 plain (Qt), clip 2 with colour (ffmpeg, its filters): the playback hands over between them."""
    from fogscout import clipedit
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        win.parts = [clipedit.Part(1.0, 1.8), clipedit.Part(4.0, 4.8, color=(0.1, 1.2, 1.0))]
        win.timeline.set_parts(win.parts)
        win._commit()
        win.goto(0.0)
        ways = []
        orig = win._played_at

        def spy(t):
            orig(t)
            ways.append("qt" if win._mseg else "ffmpeg")
        win._played_at = spy
        win.toggle_play()
        assert _pump(qapp, lambda: not win.playing, 15)
        assert "qt" in ways and "ffmpeg" in ways and ways.index("qt") < ways.index("ffmpeg")
    finally:
        win.close()


def test_what_qt_cannot_show_goes_the_ffmpeg_way(qapp, clip, tmp_path):
    """Reverse, still, zoom, the short's canvas, music on A2, an input card, a sound mix below full volume and any
    tempo but the file's own stay with ffmpeg, which knows all of them."""
    from types import SimpleNamespace
    from fogscout import clipedit
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)

        def seg(**kw):
            p = clipedit.Part(1.0, 3.0, **kw)
            return (p.start, p.end, p.speed, 0.0, p)
        assert win._media_fits(seg())
        for bad in (seg(reverse=True), seg(color=(0.1, 1.0, 1.0)), seg(zoom=((0, 0, 1, 1), (0, 0, .5, .5))),
                    seg(speed=2.0), seg(speed=0.5)):                         # CI windows: MF showed no ×4 picture
            assert not win._media_fits(bad), bad
        still = clipedit.Part(1.0, 1.0, hold=2.0)
        assert not win._media_fits((1.0, 1.0, 1.0, 0.0, still, 2.0))
        win._short_view = True
        assert not win._media_fits(seg())
        win._short_view = False
        win._play_music = lambda s: ("spec", 0.0, 2.0, 2.0)
        assert not win._media_fits(seg())
        del win._play_music
        win._input_spec, win._input_has = SimpleNamespace(on=True), lambda: True
        assert not win._media_fits(seg())
        win._input_spec = None
        win._sound_wanted = lambda: True
        win.mix = lambda: {"game": 1.0, "discord": 0.5}
        assert not win._media_fits(seg())
        win.mix = lambda: {"game": 1.0, "discord": 1.0}
        assert win._media_fits(seg())
    finally:
        win.close()


def test_a_file_qt_cannot_play_hands_the_editor_to_ffmpeg_from_the_playhead(qapp, clip, tmp_path):
    from fogscout import clipedit
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        win.parts = [clipedit.Part(0.0, 6.0)]
        win.timeline.set_parts(win.parts)
        win._commit()
        win.goto(1.0)
        win.toggle_play()
        assert _pump(qapp, lambda: win._mplayer.frames > 0 and win.pos > 1.1)
        win._mplayer._fail("no decoder")
        assert win._media_off and win._mplayer is None
        assert win.playing and win.player is not None and win._seg[0] >= 1.0   # ffmpeg from where it was
    finally:
        win.close()


# ---- 1.57.110: the strip of an earlier opening (cache/analysis)
def test_the_strip_is_kept_and_comes_back_only_for_the_same_file(tmp_path):
    from PIL import Image
    from fogscout import clipedit
    video = tmp_path / "round.mkv"
    video.write_bytes(b"x" * 5000)
    cache = str(tmp_path / "cache" / "analysis")
    pics = {i: Image.new("RGB", (192, 108), (i * 10, 50, 90)) for i in range(4)}
    clipedit.strip_keep(cache, str(video), 4, {0: pics[0]}, None)          # incomplete: not kept
    assert clipedit.strip_cached(cache, str(video), 4) is None
    clipedit.strip_keep(cache, str(video), 4, pics, (0.1, 0.0, 0.8, 1.0))
    got, box = clipedit.strip_cached(cache, str(video), 4)
    assert sorted(got) == [0, 1, 2, 3] and got[2].size == (192, 108) and box == pytest.approx((0.1, 0.0, 0.8, 1.0))
    assert abs(got[3].getpixel((5, 5))[0] - 30) <= 4                        # the picture, through JPEG
    assert clipedit.strip_cached(cache, str(video), 5) is None              # another strip length
    os.utime(video, ns=(1, 1))                                             # the recording changed
    assert clipedit.strip_cached(cache, str(video), 4) is None


def test_a_broken_or_foreign_strip_entry_is_not_used(tmp_path):
    import base64
    import json
    from fogscout import clipedit
    video = tmp_path / "round.mkv"
    video.write_bytes(b"y" * 5000)
    cache = str(tmp_path / "cache" / "analysis")
    os.makedirs(cache)
    file = clipedit._analysis_file(cache, str(video), "strip", f"2|{clipedit.THUMB_SRC_H}")
    with open(file, "w", encoding="utf-8") as fh:
        fh.write("{not json")
    assert clipedit.strip_cached(cache, str(video), 2) is None and not os.path.exists(file)   # removed
    png = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"0" * 40).decode()
    with open(file, "w", encoding="utf-8") as fh:
        json.dump({"thumbs": [png, png], "box": None}, fh)
    assert clipedit.strip_cached(cache, str(video), 2) is None               # only JPEGs it wrote itself
    with open(file, "w", encoding="utf-8") as fh:
        json.dump({"thumbs": ["a", "b"], "box": [0, 0, 2, 1]}, fh)            # a box outside 0…1
    assert clipedit.strip_cached(cache, str(video), 2) is None


def test_an_editor_opened_again_takes_the_strip_from_the_cache(qapp, clip, tmp_path, monkeypatch):
    """1.57.110 (measured ~0.9 s at every opening): the second editor on the same recording reads no strip picture
    with ffmpeg – they come from cache/analysis, as many as before."""
    from fogscout import clipedit
    cache = str(tmp_path / "cache" / "analysis")
    first = _editor(clip, tmp_path, analysis_dir=cache)
    try:
        _ready(qapp, first)
        assert _pump(qapp, lambda: len(first.timeline.thumbs) >= first.timeline.n_thumbs)
        assert _pump(qapp, lambda: any(n.startswith("strip-") for n in os.listdir(cache)) if os.path.isdir(cache)
                     else False)
        n = len(first.timeline.thumbs)
    finally:
        first.close()

    def no_ffmpeg(*_a, **_k):
        raise AssertionError("strip read again")
    monkeypatch.setattr(clipedit, "thumb_strip", no_ffmpeg)
    again = _editor(clip, tmp_path, analysis_dir=cache)
    try:
        assert _pump(qapp, lambda: len(again.timeline.thumbs) >= n)
        assert again._load_state["thumbs"] >= n
    finally:
        again.close()


def test_the_editor_cut_plays_through_when_seeks_land_late_and_positions_never_come(qapp, clip, tmp_path):
    """CI (windows, Media Foundation): the jump to the next stretch lands late, positions come rarely and a frame's
    time is not the file's – the playback ran on the old position (playhead past the end) or showed nothing of a
    stretch. Here all three are made so (seek 150 ms late, no positionChanged, frames without the file's time;
    [5–7 s, 0–2 s] – the clip is 8 s): both stretches show pictures, in order, and the clock ends each in time."""
    from PySide6.QtCore import QTimer
    from fogscout import clipedit
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        win.parts = [clipedit.Part(5.0, 7.0), clipedit.Part(0.0, 2.0)]
        win.timeline.set_parts(win.parts)
        win._commit()
        win.goto(0.0)
        m = win._media_player()
        m.player.positionChanged.disconnect(m._moved)                       # positions never come
        real = m.player.setPosition
        m.player.setPosition = lambda ms: QTimer.singleShot(150, lambda: real(ms))

        class NoFileTime:                                                    # MF: a frame's time is not the file's
            def __init__(self, f):
                self.f = f

            def isValid(self):
                return self.f.isValid()

            def toImage(self):
                return self.f.toImage()

            def startTime(self):
                return 123456
        m.sink.videoFrameChanged.disconnect(m._frame)
        m.sink.videoFrameChanged.connect(lambda f: m._frame(NoFileTime(f)))
        seen = []
        orig = win._played_at

        def spy(t):
            orig(t)
            seen.append((win._seg[0], round(win.pos, 2)))
        win._played_at = spy
        win.toggle_play()
        assert _pump(qapp, lambda: not win.playing, 25)
        starts = [s for s, _p in seen]
        assert 5.0 in starts and 0.0 in starts and starts.index(5.0) < starts.index(0.0), starts[:5]
        assert max(p for _s, p in seen) <= 4.05 and win.pos == pytest.approx(4.0, abs=0.25)
    finally:
        win.close()


def test_a_stretch_ends_on_time_even_without_any_picture_or_position(qapp, clip):
    """CI (windows): a stretch whose pictures and positions never came was never "landed" and the playback hung –
    the jump lands after SETTLE_S by a timer and the stretch ends by its length."""
    from fogscout import qt_media
    view = qt_media.MediaView(to_height=180)
    ended = []
    view.ended.connect(lambda: ended.append(time.perf_counter()))
    try:
        view.player.positionChanged.disconnect(view._moved)
        view.sink.videoFrameChanged.disconnect(view._frame)
        assert view.open(clip)
        view.play(0.0)                                                       # the file loads first
        assert _pump(qapp, lambda: view._landed is not None or view._pending is None and view.playing(), 10)
        view.play(2.0, 2.6)
        t0 = time.perf_counter()
        assert _pump(qapp, lambda: ended, 5)
        assert 0.5 <= ended[0] - t0 < 3.0                                    # 0.6 s after landing (≤ SETTLE_S)
    finally:
        view.release()
        view.close()


def test_tearing_the_playback_down_goes_through_the_event_loop(qapp, clip):
    """CI (linux, native stack of a hang, 7 of 24 loaded runs): stop()/setSource() called from Python held the GIL
    while a Qt thread of the backend, destroying an object, waited for it – and the window's thread waited for that
    thread's mutex. release() and _fail() only queue these calls; Qt runs them from the event loop, GIL free (the
    same loaded runs afterwards: 0 of 40 hung)."""
    from fogscout import qt_media
    view = qt_media.MediaView(to_height=180)
    calls = []
    real = qt_media.QMetaObject.invokeMethod
    try:
        assert view.open(clip)
        view.play(0.0)
        assert _pump(qapp, lambda: view.frames > 2)
        qt_media.QMetaObject.invokeMethod = lambda obj, slot, kind, *a: (calls.append((slot, kind)),
                                                                         real(obj, slot, kind, *a))[1]
        view.release()
        assert ("stop", qt_media.Qt.QueuedConnection) in calls
        assert ("setSource", qt_media.Qt.QueuedConnection) in calls
        calls.clear()
        view.open(clip)
        assert calls == [("setSource", qt_media.Qt.QueuedConnection)]
    finally:
        qt_media.QMetaObject.invokeMethod = real
        view.release()
        view.close()
    with open(os.path.join(ROOT, "fogscout", "qt_media.py"), encoding="utf-8") as fh:
        source = fh.read()
    assert "self.player.stop()" not in source and "self.player.setSource(" not in source


def test_a_disposed_view_lets_the_file_go_before_it_is_deleted_and_never_reaches_its_window(qapp, clip):
    """1.57.137 (CI windows (3.14), run 46971432105: after probe() deleted its view right behind the queued
    stop/setSource, the next view crashed in processEvents() with a heap corruption, 0xc0000374): dispose() releases,
    leaves the window, stays alive (qt_media._PARKED) until the player says NoMedia – at most DISPOSE_WAIT_S – and is
    deleted only then; its signals no longer reach the window; a second dispose() changes nothing."""
    from PySide6.QtWidgets import QWidget
    from shiboken6 import isValid
    from fogscout import qt_media
    window = QWidget()
    view = qt_media.MediaView(window, to_height=180)
    told = []
    view.ended.connect(lambda: told.append("ended"))
    view.failed.connect(told.append)
    assert view.open(clip)
    view.play(0.0)
    assert _pump(qapp, lambda: view.frames > 2)
    view.dispose()
    view.dispose()
    assert view in qt_media._PARKED and qt_media._PARKED.count(view) == 1
    assert view.parent() is None and view.path is None
    window.deleteLater()                                       # the window goes at once – the view does not
    qapp.processEvents()
    assert isValid(view.player)
    view.ended.emit()
    view._fail("late")
    assert told == []
    assert _pump(qapp, lambda: view not in qt_media._PARKED, qt_media.DISPOSE_WAIT_S + 5)
    assert _pump(qapp, lambda: not isValid(view), 5)


def test_probe_disposes_its_view(qapp, clip, monkeypatch):
    from fogscout import qt_media
    gone = []
    monkeypatch.setattr(qt_media.MediaView, "dispose", lambda self: (gone.append(self), self.release()))
    res = qt_media.probe(clip)
    assert res["ok"] and len(gone) == 1


# ---- 1.57.167: pictures too slow for the window's thread (user: the big editor froze on 3440×1440 while DBD ran)
def test_pictures_too_slow_for_the_window_hand_the_playback_to_ffmpeg_and_the_size_is_remembered(qapp, monkeypatch):
    from fogscout import qt_media
    monkeypatch.setattr(qt_media, "SLOW_SIZES", set())
    view = qt_media.MediaView(to_height=180)
    failed = []
    view.failed.connect(failed.append)
    try:
        slow, fast = qt_media.SLOW_PICTURE_S * 3, qt_media.SLOW_PICTURE_S / 4
        for cost in (slow, slow, fast, slow, slow):                # never SLOW_PICTURES in a row: one hiccup is none
            view._cost(cost, (3440, 1440))
        assert not failed and not qt_media.too_slow(3440, 1440)
        view._cost(slow, (3440, 1440))
        assert failed == ["slow pictures"] and qt_media.too_slow(3440, 1440)
        assert not qt_media.too_slow(1920, 1080)                   # only the size that was slow
        view._cost(slow, (3440, 1440))
        assert len(failed) == 1                                    # said once
    finally:
        view.close()


def test_the_editor_takes_the_ffmpeg_path_for_a_size_that_was_too_slow(qapp, clip, tmp_path, monkeypatch):
    from fogscout import clipedit, qt_media
    monkeypatch.setattr(qt_media, "SLOW_SIZES", {(320, 180)})
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        win._media_warm()
        assert win._mplayer is None and win._media_off             # no player is made, not even ahead of the play
        win.parts = [clipedit.Part(0.0, 6.0)]
        win.timeline.set_parts(win.parts)
        win._commit()
        win.goto(1.0)
        win.toggle_play()
        assert win.playing and win.player is not None and win._mplayer is None
    finally:
        win.close()


def test_the_readers_of_the_whole_file_wait_for_the_strip_and_never_longer_than_the_window_lives(qapp, clip, tmp_path):
    import threading
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        assert _pump(qapp, win._strip_over.is_set)                 # the strip is there: levels and waveform may read
        win._strip_over = threading.Event()                        # a strip that never comes …
        done = threading.Event()
        threading.Thread(target=lambda: (win._strip_wait(), done.set()), daemon=True).start()
        assert not done.wait(0.5)
    finally:
        win.close()
    assert done.wait(5)                                            # … ends the wait with the window


def test_opening_the_big_editor_stops_the_player_above_the_tiles():
    """Two players on one recording (the tile's and the editor's) – the tile's stops before the editor shows."""
    from types import SimpleNamespace
    from fogscout.app_recordings import RecordingsTab
    order = []
    win = SimpleNamespace(isMinimized=lambda: False, show=lambda: order.append("show"), raise_=lambda: None,
                          activateWindow=lambda: None)
    app = SimpleNamespace(_rec_preview_stop=lambda: order.append("stop"), _clip_windows_prune=lambda: None,
                          _clip_windows=[], _editors=list)
    RecordingsTab._editor_show(app, win)
    assert order == ["stop", "show"] and app._clip_windows == [win]


# ---- 1.57.168: a jump shows the key picture before it at once (user: a click took a while to change the picture)
def test_the_key_pictures_are_the_files_key_frames_with_their_own_seconds(clip):
    import io
    from PIL import Image, ImageChops, ImageStat
    from fogscout import clipedit
    info = clipedit.probe(clip, FF)
    got = sorted(clipedit.key_pictures(clip, info, FF))
    times = [t for t, _ in got]
    assert len(times) == 8 and all(abs(t - i) < 0.05 for i, t in enumerate(times))     # -g 30 at 30 fps: every second
    w, h = clipedit.scaled(info, clipedit.SCRUB_H)
    for t, jpeg in (got[0], got[5]):                                                    # … and each is that moment
        mine = Image.open(io.BytesIO(jpeg))
        assert mine.format == "JPEG" and mine.size == (w, h)
        exact = clipedit.frame_at(clip, t, clipedit.SCRUB_H, info, FF)
        assert ImageStat.Stat(ImageChops.difference(mine.convert("RGB"), exact)).mean[0] < 12
    far = clipedit.frame_at(clip, times[5], clipedit.SCRUB_H, info, FF)
    first = Image.open(io.BytesIO(got[0][1])).convert("RGB")
    assert ImageStat.Stat(ImageChops.difference(first, far)).mean[0] > 1                # not one picture for all
    assert list(clipedit.key_pictures(clip, info, FF, stop=lambda: True)) == []


def test_the_key_picture_before_a_moment_and_none_when_it_is_too_far():
    from fogscout import clipedit
    times = [0.0, 4.0, 8.0, 30.0]
    assert clipedit.key_before(times, 0.0) == 0 and clipedit.key_before(times, 3.99) == 0
    assert clipedit.key_before(times, 4.0) == 1 and clipedit.key_before(times, 9.5) == 2
    assert clipedit.key_before(times, 8.0 + clipedit.SCRUB_NEAR_S + 0.1) is None        # a hole: nothing stands for it
    assert clipedit.key_before([], 3.0) is None and clipedit.key_before([5.0], 3.0) is None


def test_the_key_pictures_are_kept_and_only_a_sound_entry_comes_back(clip, tmp_path):
    import json
    from fogscout import clipedit
    cache = str(tmp_path / "cache" / "analysis")
    got = sorted(clipedit.key_pictures(clip, None, FF))
    times, pics = [t for t, _ in got], [j for _, j in got]
    assert clipedit.keys_cached(cache, clip) is None
    clipedit.keys_keep(cache, clip, times, pics)
    back = clipedit.keys_cached(cache, clip)
    assert back is not None and back[1] == pics and [round(t, 3) for t in times] == back[0]
    file = clipedit._analysis_file(cache, clip, "keys", f"{clipedit.SCRUB_H}|{clipedit.KEYS_KEPT}")
    for bad in ({"times": [1.0, 0.5], "pics": ["", ""]}, {"times": [0.0], "pics": ["bm90IGEganBlZw=="]},
                {"times": [0.0], "pics": []}, {"times": ["0"], "pics": ["/9j/"]}):
        if os.path.exists(file):                                       # a broken one was removed when read
            os.remove(file)
        with open(file, "w", encoding="utf-8") as fh:
            json.dump(bad, fh)
        assert clipedit.keys_cached(cache, clip) is None


def test_a_jump_shows_the_key_picture_at_once_and_the_exact_one_takes_its_place(qapp, clip, tmp_path):
    win = _editor(clip, tmp_path, analysis_dir=str(tmp_path / "cache" / "analysis"))
    try:
        _ready(qapp, win)
        assert _pump(qapp, lambda: len(win._key_times) == 8, 30)
        shown = []
        real = win.preview.set_frame
        win.preview.set_frame = lambda img, *a, **k: (shown.append((img.width(), img.height())), real(img, *a, **k))[1]
        win.goto(5.4)                                                  # a jump: a picture before goto returns …
        assert len(shown) == 1 and win._key_shown == 5.4
        win._show_frame(1.0, win._frames[next(iter(win._frames))])     # … an earlier wish's picture is not drawn
        assert len(shown) == 1
        assert _pump(qapp, lambda: len(shown) >= 2)                    # … and the exact one follows
        assert shown[-1][1] == 180                                     # (this clip is 180 px tall itself)
        n = len(shown)
        win.step_frame(1)                                              # a step beside it: no key picture
        assert win._key_shown is None
        assert _pump(qapp, lambda: len(shown) > n)
        from fogscout import clipedit
        kept = clipedit._analysis_file(str(tmp_path / "cache" / "analysis"), clip, "keys",
                                       f"{clipedit.SCRUB_H}|{clipedit.KEYS_KEPT}")
        assert _pump(qapp, lambda: os.path.isfile(kept), 30)           # read to its end: kept for the next opening
    finally:                                                           # (closed before ffmpeg ended: rightly not kept)
        win.close()


def test_the_moment_under_the_mouse_is_read_ahead_and_the_click_there_needs_no_ffmpeg_run(qapp, clip, tmp_path,
                                                                                           monkeypatch):
    from fogscout import clipedit
    win = _editor(clip, tmp_path)
    try:
        _ready(qapp, win)
        tl = win.timeline
        x = float(round(tl._x(5.2)))
        tl._skim_to(x)                                                 # the mouse rests there …
        at = tl._t(x)
        key = (win.path, (), None, clipedit.frame_key(at, win.info.fps))
        assert _pump(qapp, lambda: key in win._frames, 20)             # … and its exact picture is read, unseen
        assert abs(win.pos - at) > 1.0                                 # the playhead has not moved
        runs = []
        monkeypatch.setattr(clipedit, "frames_from", lambda *a, **k: runs.append(a) or iter(()))
        monkeypatch.setattr(clipedit, "frame_at", lambda *a, **k: runs.append(a))
        shown = []
        real = win.preview.set_frame
        win.preview.set_frame = lambda img, *a, **k: (shown.append(1), real(img, *a, **k))[1]
        assert tl._click_x(x + 0.4) == x and tl._click_x(x + 30) == x + 30     # a click lands on the hover line
        win.goto(tl._t(tl._click_x(x + 0.4)))
        assert _pump(qapp, lambda: shown, 5) and not runs              # from the cache: no ffmpeg in between
        assert win._key_shown is None                                  # and no key picture before it
        win.toggle_play()
        tl._skim_to(float(round(tl._x(2.0))))
        _pump(qapp, lambda: False, 0.4)
        assert win._ahead is None                                      # nothing is read ahead while it plays
    finally:
        win.close()


def test_a_closed_window_takes_no_more_key_pictures(clip, tmp_path, monkeypatch):
    """FSC-0139: a window let go of its key pictures when it closed, and the thread still reading filled them again –
    from ffmpeg as from the cache."""
    import threading
    import types
    from fogscout import clipedit
    from fogscout.qt_clip import ClipBase
    win = types.SimpleNamespace(_closed=False, info=clipedit.probe(clip, FF), ffmpeg=FF, path=clip,
                                _analysis_dir=str(tmp_path / "none"), _key_lock=threading.Lock(), _key_times=[],
                                _key_pics=[], _strip_wait=lambda: None, _round_over=lambda: True,
                                _round_runs=lambda: False)

    def closing(*a, **k):                                           # closed between two pictures
        yield 1.0, b"one"
        win._closed, win._key_times, win._key_pics = True, [], []
        yield 2.0, b"two"
    monkeypatch.setattr(clipedit, "key_pictures", closing)
    ClipBase._key_loop(win)
    assert win._key_times == [] and win._key_pics == []
    monkeypatch.setattr(clipedit, "keys_cached", lambda *a: ([1.0], [b"kept"]))
    ClipBase._key_loop(win)
    assert win._key_times == [] and win._key_pics == []


def test_key_pictures_with_a_stretch_that_broke_off_are_shown_but_not_kept(clip, tmp_path, monkeypatch):
    """1.57.173 (code review, reproduced: 90 of 120 pictures, a gap of a minute, also at every later opening): four
    ffmpeg runs read the file side by side; when one of them ended early, what the others had read was kept as the
    whole file's key pictures. Kept is only a file every run read to its end."""
    import threading
    import types
    from fogscout import clipedit
    from fogscout.qt_clip import ClipBase
    monkeypatch.setattr(clipedit, "probe", lambda *a, _p=clipedit.probe: _p(*a))
    info = clipedit.probe(clip, FF)
    cache = str(tmp_path / "cache" / "analysis")

    def opened():
        win = types.SimpleNamespace(_closed=False, info=info, ffmpeg=FF, path=clip, _analysis_dir=cache,
                                    _key_lock=threading.Lock(), _key_times=[], _key_pics=[], _strip_wait=lambda: None,
                                    _round_over=lambda: True, _round_runs=lambda: False)
        ClipBase._key_loop(win)
        return len(win._key_times)
    real = clipedit._key_run

    def broken(*a):                                                 # three pictures, then ffmpeg is gone
        for i, item in enumerate(real(*a[:7])):
            if i == 3:
                return
            yield item
    monkeypatch.setattr(clipedit, "_key_run", broken)
    assert opened() == 3 and clipedit.keys_cached(cache, clip) is None
    monkeypatch.setattr(clipedit, "_key_run", real)
    assert opened() == 8 and len(clipedit.keys_cached(cache, clip)[0]) == 8         # read again, whole: kept
    os.remove(clipedit._analysis_file(cache, clip, "keys", f"{clipedit.SCRUB_H}|{clipedit.KEYS_KEPT}"))
    monkeypatch.setattr(clipedit, "SCRUB_MAX", 5)                   # more pictures than are held: not the whole file
    assert opened() == 5 and clipedit.keys_cached(cache, clip) is None
