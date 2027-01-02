"""Clip editor (1.5.1), the ffmpeg side: probing, single frames, the timeline's moments, cutting (stream copy and
frame exact), the sound stretch and the frame player – on a small clip ffmpeg generates itself. Skipped without
imageio-ffmpeg."""
import itertools
import os
import re
import subprocess
import sys
import threading
import time
import types

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, obsrec  # noqa: E402

FF = obsrec.ffmpeg_exe()
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
BRAKE_S = 120                    # FSC-0023: ends a test that hangs. No test measures speed with it: a busy PC starts an
#                                  ffmpeg seconds late, so the tests wait for what must happen, not for a time


def _until(app, happened, pause=0.02):
    """Turn the event loop until ``happened()`` is true; what it gave last (falsy: the brake pulled)."""
    end = time.monotonic() + BRAKE_S
    while not (got := happened()) and time.monotonic() < end:
        app.processEvents()
        time.sleep(pause)
    return got


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("clip") / "2026-10-17 21-40 Coal Tower – Nurse.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=12:size=320x180:rate=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=12",
                    "-c:v", "libx264", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", path], check=True, timeout=120)
    return path


@pytest.fixture(scope="module")
def two_track(tmp_path_factory):
    """A 1.8.5 recording with two audio tracks – track 1 with sound, track 2 (all but Discord) silent."""
    path = str(tmp_path_factory.mktemp("clip2") / "2026-10-18 20-10 Ormond – Nurse.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=6:size=320x180:rate=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-map", "0:v", "-map", "1:a", "-map", "2:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", path], check=True, timeout=120)
    return path


@pytest.fixture(scope="module")
def four_track(tmp_path_factory):
    """1.8.6: a recording as OBS writes it with the four tracks – 1 everything (loud), 2 game (loud, 440 Hz),
    3 Discord (quiet, −20 dB), 4 microphone (silent)."""
    path = str(tmp_path_factory.mktemp("clip4") / "2026-10-18 20-30 Ormond – Nurse.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=6:size=320x180:rate=30", "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=6", "-f", "lavfi", "-i", "sine=frequency=880:duration=6",
                    "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-filter_complex", "[3:a]volume=0.1[q]",
                    "-map", "0:v", "-map", "1:a", "-map", "2:a", "-map", "[q]", "-map", "4:a",
                    "-c:v", "libx264", "-preset", "veryfast", "-g", "30", "-pix_fmt", "yuv420p", "-c:a", "aac",
                    "-shortest", path], check=True, timeout=120)
    return path


def _max_volume(path, track=None):
    """Loudest moment of an audio track in dB (ffmpeg volumedetect); silence reads about -91 dB."""
    pick = [] if track is None else ["-map", f"0:a:{track}"]
    p = subprocess.run([FF, "-hide_banner", "-i", path, *pick, "-vn", "-af", "volumedetect", "-f", "null", "-"],
                       stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=60)
    import re
    m = re.search(rb"max_volume: (-?[\d.]+) dB", p.stderr)
    return float(m.group(1)) if m else None


def test_probe_reads_length_size_and_frame_rate(clip, tmp_path):
    info = clipedit.probe(clip, FF)
    assert info.ok and 11.5 <= info.duration <= 12.5 and (info.width, info.height) == (320, 180) and info.fps == 30
    assert info.audio_tracks == 1                                                   # 1.8.5
    assert not clipedit.probe(str(tmp_path / "nothing.mkv"), FF).ok
    assert clipedit.scaled(info, 90) == (160, 90) and clipedit.scaled(info, 540) == (320, 180)   # never upscaled
    assert clipedit.scaled(clipedit.Info(), 90)[1] == 90


def test_a_single_frame_comes_as_a_small_picture(clip):
    info = clipedit.probe(clip, FF)
    runs = []

    def run(args):
        runs.append(args)
        return subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, timeout=BRAKE_S).stdout
    img = clipedit.frame_at(clip, 7.5, height=90, info=info, ffmpeg=FF, run=run)
    assert img is not None and img.size == (160, 90) and img.mode == "RGB"
    # quick because ffmpeg jumps there (-ss before -i) and reads one picture – not a time: the start alone can take 5 s
    (args,) = runs
    assert 7.5 - clipedit.BOX_EDGE_S <= float(args[args.index("-ss") + 1]) <= 7.5 and args.index("-ss") < args.index("-i")
    assert args[args.index("-frames:v") + 1] == "1"
    assert clipedit.frame_at(clip, 7.5, info=clipedit.Info(), ffmpeg=FF) is None     # nothing known: no picture
    a, b = clipedit.frame_at(clip, 1.0, 90, info, FF), clipedit.frame_at(clip, 9.0, 90, info, FF)
    assert a.tobytes() != b.tobytes()                                              # testsrc moves: other moment


def test_timeline_moments_names_and_positions():
    assert clipedit.thumb_times(10.0, 4) == [1.25, 3.75, 6.25, 8.75]
    assert clipedit.fmt_pos(192.46) == "3:12.5" and clipedit.fmt_pos(0) == "0:00.0" and clipedit.fmt_pos(-1) == "0:00.0"
    name = clipedit.clip_name("D:\\DBD\\2026-10-17 21-40 Coal Tower – Nurse.mkv", 192.4, 220.0)
    assert name == "2026-10-17 21-40 Coal Tower – Nurse – Clip 3m12s-3m40s"
    assert "/" not in clipedit.clip_name("a/b:c.mkv", 0, 1)


def test_cutting_by_copy_and_frame_exact(clip, tmp_path):
    out = clipedit.unique_path(str(tmp_path), "clip", ".mp4")
    ok, why = clipedit.cut(clip, 4.2, 7.9, out, "copy", FF)
    assert ok and why == "" and os.path.getsize(out) > 1000
    d = clipedit.probe(out, FF).duration
    assert 3.4 <= d <= 5.2                                            # starts at the key frame before 4.2 (GOP 1 s)
    out2 = clipedit.unique_path(str(tmp_path), "clip", ".mp4")
    assert out2.endswith("clip (2).mp4")
    ok, why = clipedit.cut(clip, 4.2, 7.9, out2, "exact", FF)
    assert ok and 3.5 <= clipedit.probe(out2, FF).duration <= 3.9     # frame exact: 3.7 s
    ok, why = clipedit.cut(clip, 5.0, 4.0, str(tmp_path / "x.mp4"), "copy", FF)
    assert not ok and "Ende" in why
    ok, why = clipedit.cut(str(tmp_path / "missing.mkv"), 0, 1, str(tmp_path / "y.mp4"), "copy", FF)
    assert not ok and why and not os.path.exists(str(tmp_path / "y.mp4"))
    ok, why = clipedit.cut(clip, 0, 1, str(tmp_path / "z.mp4"), "copy", FF, run=lambda a: (1, b"boom"))
    assert not ok and why == "boom"


def test_the_sound_stretch_is_a_wav(clip):
    wav = clipedit.sound_wav(clip, 2.0, 4.0, FF)
    try:
        assert wav and os.path.getsize(wav) > 44100 * 2 * 2 * 1.9 and open(wav, "rb").read(4) == b"RIFF"
    finally:
        if wav:
            os.remove(wav)
    assert clipedit.sound_wav(clip, 4.0, 2.0, FF) is None


def test_a_clip_is_mixed_from_the_recordings_own_tracks(four_track, two_track, tmp_path):
    """1.8.6: ``mix`` picks and levels the sources from OBS's tracks – one source as it is stays a stream copy,
    a level or several sources re-encode only the sound (also with censor boxes and in the preview sound); a 1.8.5
    two-track file still gives all or all-but-Discord."""
    assert clipedit.probe(four_track, FF).audio_tracks == 4 and obsrec.audio_tracks(four_track, FF) == 4
    assert _max_volume(four_track, 1) > -20 and -45 < _max_volume(four_track, 2) < -30 and _max_volume(four_track, 3) < -80
    out = lambda n: str(tmp_path / f"{n}.mp4")                                 # noqa: E731
    ok, why = clipedit.cut(four_track, 1.0, 3.0, out("mic"), "copy", FF, mix={"dbd": 0, "discord": 0, "mic": 1.0})
    assert ok, why
    assert clipedit.probe(out("mic"), FF).audio_tracks == 1 and _max_volume(out("mic")) < -80      # microphone only: silent
    ok, why = clipedit.cut(four_track, 1.0, 3.0, out("disc"), "copy", FF, mix={"dbd": 0, "discord": 1.0, "mic": 0})
    assert ok, why
    assert -45 < _max_volume(out("disc")) < -30                                                     # Discord only, as recorded
    ok, why = clipedit.cut(four_track, 1.0, 3.0, out("half"), "copy", FF, mix={"dbd": 0.5, "discord": 0, "mic": 0})
    assert ok, why
    assert -27 < _max_volume(out("half")) < -21                                                     # the game at −6 dB
    ok, why = clipedit.cut(four_track, 1.0, 3.0, out("both"), "copy", FF, mix={"dbd": 1.0, "discord": 1.0, "mic": 1.0})
    assert ok, why
    assert clipedit.probe(out("both"), FF).audio_tracks == 1 and _max_volume(out("both")) > -20
    ok, why = clipedit.cut(four_track, 1.0, 3.0, out("none"), "copy", FF, mix={"dbd": 0, "discord": 0, "mic": 0})
    assert ok, why
    assert clipedit.probe(out("none"), FF).audio_tracks == 0                                        # no sound at all
    ok, why = clipedit.cut(four_track, 1.0, 2.0, out("exact"), "exact", FF, censor=[[0.1, 0.1, 0.3, 0.3]],
                           mix={"dbd": 0, "discord": 0, "mic": 1.0})
    assert ok, why
    assert clipedit.probe(out("exact"), FF).audio_tracks == 1 and _max_volume(out("exact")) < -80
    assert clipedit.sound_wav(four_track, 1.0, 2.0, FF, mix={"dbd": 0, "discord": 0, "mic": 0}, n_tracks=4) is None
    wav = clipedit.sound_wav(four_track, 1.0, 2.0, FF, mix={"dbd": 0, "discord": 1.0, "mic": 0}, n_tracks=4)
    try:
        assert wav and -45 < _max_volume(wav) < -30
    finally:
        if wav:
            os.remove(wav)
    ok, why = clipedit.cut(two_track, 1.0, 3.0, out("legacy"), "copy", FF, mix={"dbd": 1.0, "discord": 0})
    assert ok, why
    assert _max_volume(out("legacy")) < -80                                                         # 1.8.5 file: track 2


def test_the_clip_window_mixes_the_sound_only_with_the_tracks_for_it(clip, four_track, tmp_path):
    """1.8.6: a four-track recording gets a box and a level per source (remembered, applied to the mix), a
    one-track recording only the hint."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_app import application
    from fogscout import qt_editor
    app = application()
    settings = {}
    win = qt_editor.EditorWindow(four_track, [], str(tmp_path / "Clips"), sound=False,
                             mix_on={"discord": False}, mix_vol={"dbd": 120},
                             on_setting=lambda k, v: settings.__setitem__(k, v))
    try:
        win.show()
        assert win.mix_hint.isHidden() and all(win.mix_boxes[k].isEnabled() for k in ("dbd", "discord", "mic"))
        assert win.mix() == {"dbd": 1.2, "discord": 0.0, "mic": 1.0} and win.mix_values["dbd"].text() == "120 %"
        win.mix_boxes["discord"].setChecked(True)
        win.mix_sliders["mic"].setValue(0)
        assert win.mix() == {"dbd": 1.2, "discord": 1.0, "mic": 0.0}
        assert settings["clip_mix_on"] == {"dbd": True, "discord": True, "mic": True, "other": True}
        assert settings["clip_mix_vol"] == {"dbd": 120, "discord": 100, "mic": 0, "other": 100}
        assert "Ton neu gemischt" in win.size_label.text()
        win.mix_boxes["dbd"].setChecked(False)
        win.mix_boxes["discord"].setChecked(False)
        assert "ohne Ton" in win.size_label.text()
        # 1.8.18 (user: "Discord hört man gar nicht"): a source whose track is silent says so – here the microphone
        assert clipedit.track_levels(four_track, 4, FF)[3] <= clipedit.SILENT_DB < clipedit.track_levels(four_track, 4, FF)[2]
        _until(app, lambda: win._silent)
        assert win._silent == {"mic"} and "still" in win.mix_boxes["mic"].text()
        assert "still" not in win.mix_boxes["discord"].text() and win.mix_boxes["mic"].isEnabled()
        assert win.mix_hint.isHidden() and "Auf Spur 4 " in win.mix_boxes["mic"].toolTip()          # FSC-0110: at the source
        from PySide6.QtCore import QPoint, QPointF, Qt
        from PySide6.QtGui import QWheelEvent
        from PySide6.QtWidgets import QAbstractSlider, QComboBox, QWidget

        def _wheel(w):                              # 1.11.13: the wheel guard sits on each widget, not on the app
            pos = QPointF(w.rect().center())
            app.sendEvent(w, QWheelEvent(pos, QPointF(w.mapToGlobal(pos.toPoint())), QPoint(0, 0), QPoint(0, -120),
                                         Qt.NoButton, Qt.NoModifier, Qt.NoScrollPhase, False))

        boxes = [w for w in win.findChildren(QWidget) if isinstance(w, (QComboBox, QAbstractSlider))
                 and not w.inherits("QScrollBar")]
        assert len(boxes) >= 3 + len(win.mix_sliders) and win.mix_sliders["mic"].isEnabled()
        for w in boxes:
            before = w.currentIndex() if isinstance(w, QComboBox) else w.value()
            if isinstance(w, QAbstractSlider):
                w.setValue(before := w.maximum() // 2)
            _wheel(w)
            assert (w.currentIndex() if isinstance(w, QComboBox) else w.value()) == before
    finally:
        win.close()
        app.processEvents()
    assert clipedit.track_levels(clip, 1, FF) == {}                                  # one track: nothing to tell
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False)
    try:
        win.show()
        assert not win.mix_hint.isHidden() and win.mix_boxes["dbd"].isHidden() and win.mix() is None
        assert "Spur 1–4" in win.mix_hint.text()
    finally:
        win.close()
        app.processEvents()


def test_the_frame_player_streams_frames_at_the_files_pace_and_stops(clip):
    info = clipedit.probe(clip, FF)
    got, ended = [], threading.Event()
    pl = clipedit.FramePlayer(clip, 10.0, info, lambda t, img: got.append((t, img.size)), ended.set, height=90, ffmpeg=FF)
    t0 = time.monotonic()
    pl.start()
    assert ended.wait(BRAKE_S)
    took = time.monotonic() - t0
    assert got and got[0][1] == (160, 90) and abs(got[0][0] - 10.0) < 0.05 and got[-1][0] <= 12.1
    assert took >= 1.5                     # ~2 s of film took at least ~2 s (1.34.2, review W11: no upper limit – shared
    #                                        CI runners are slow at times; the wait above bounds it)
    # a stretch with an end, stopped early
    got, ended, running = [], threading.Event(), threading.Event()
    pl = clipedit.FramePlayer(clip, 1.0, info, lambda t, img: (got.append(t), running.set()), ended.set, end=8.0,
                              height=90, ffmpeg=FF)
    pl.start()
    assert running.wait(BRAKE_S)                              # it plays – ffmpeg may have needed seconds to start
    pl.stop()
    assert ended.wait(BRAKE_S) and got[-1] < 3.0


def test_the_clip_window_shows_frames_cuts_at_the_marks_and_saves(clip, tmp_path, monkeypatch):
    """1.5.1: the editor offscreen – thumbnails and a preview picture arrive from the threads, the range follows
    the first mark, I/O set start/end, the clip is written into "Clips" and reported."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)     # platform: conftest (offscreen on Linux only –
    # setting it here too made the Win32 window tests after this file run offscreen on Windows CI)
    from fogscout.qt_app import application
    from fogscout import qt_clip
    app = application()
    saved, settings, logs = [], {}, []
    clips = str(tmp_path / "Clips")
    monkeypatch.setattr(qt_clip, "LOAD_TIMEOUT_MS", 1000 * BRAKE_S)      # it must go by itself, not given up after 30 s
    win = qt_clip.ClipWindow(clip, [8.0], clips, mode="copy", sound=False, on_saved=saved.append, compact=True,
                             on_setting=lambda k, v: settings.__setitem__(k, v), log=lambda t, k="System": logs.append((t, k)))
    try:
        win.show()
        assert win.info.ok and win.timeline.marks == [8.0]
        assert (win.timeline.start, win.timeline.end) == (0.0, pytest.approx(min(win.info.duration, 18.0)))   # 20 s before … 10 s after
        assert win.loading is not None and win.loading.isVisible() and not win.loading.finished   # 1.8.3: loading screen
        assert win.loading.geometry() == win.rect() and win.loading.bar.maximum() == clipedit.THUMBS + 1
        _until(app, lambda: win.loading.finished)
        assert win.loading.finished and win.loading.isHidden()       # gone once picture and strip are in, not by timeout
        assert win.loading.done_n == clipedit.THUMBS + 1 and "Bildern" in win.loading.detail.text()
        assert len(win.timeline.thumbs) == clipedit.THUMBS and not win.preview.pixmap().isNull()
        win.goto(3.0)
        win.set_start()
        win.goto(6.5)
        win.set_end()
        assert (win.timeline.start, win.timeline.end) == (3.0, 6.5) and "3.5 s" in win.range_label.text()
        assert win.name_edit.text().endswith("Clip 0m03s-0m06s")
        win.next_mark()
        assert win.timeline.pos == 8.0
        win.mode_box.setCurrentIndex(1)
        assert settings == {"clip_mode": "exact"}
        win.mode_box.setCurrentIndex(0)
        win.save()
        _until(app, lambda: saved)
        assert saved and saved[0].startswith(clips) and saved[0].endswith(".mp4") and os.path.getsize(saved[0]) > 1000
        assert "Gespeichert" in win.status.text() and logs and logs[-1][1] == "System"
        # playback: frames come, the playhead moves, pause stops it
        win.goto(1.0)
        win.toggle_play()
        assert win.playing and win.player is not None
        _until(app, lambda: win.timeline.pos >= 1.3)
        assert win.timeline.pos >= 1.3
        win.toggle_play()
        assert not win.playing and win.player is None
    finally:
        win.close()
        app.processEvents()


def test_the_discord_plan_fits_the_size_and_drops_resolution_when_room_is_short():
    info = clipedit.Info(duration=600, width=2560, height=1440, fps=60.0)
    kbps, h, fps = clipedit.discord_plan(30, 10, info)               # 30 s in 10 MB: ~2.3 Mbit/s
    assert 2000 <= kbps < 2500 and (h, fps) == (720, 30.0)
    assert (kbps + clipedit.AUDIO_KBPS) * 30 / 8 / 1024 < 10          # fits with room to spare
    assert clipedit.discord_plan(30, 500, info)[1:] == (1080, 60.0)   # Nitro: full HD, 60 fps
    assert clipedit.discord_plan(120, 10, info)[1] == 360             # two minutes in 10 MB: small picture
    small = clipedit.Info(duration=60, width=640, height=360, fps=24.0)
    assert clipedit.discord_plan(10, 500, small)[1:] == (360, 24.0)   # never bigger than the recording


def test_a_discord_cut_stays_under_its_target(clip, tmp_path):
    out = str(tmp_path / "d.mp4")
    ok, why = clipedit.cut(clip, 1.0, 9.0, out, "discord", target_mb=1, info=clipedit.probe(clip))
    assert ok, why
    assert os.path.getsize(out) < 1024 * 1024 and clipedit.probe(out).height <= 360


def test_the_clip_window_offers_discord_and_plays_just_the_clip(clip, tmp_path):
    """1.6.1: the format list has "Für Discord" with a target size (remembered), the size line says what comes
    out, "Clip ansehen" plays the clip and lands on its start again, the saved clip can be shown."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_app import application
    from fogscout import qt_clip
    app = application()
    saved, settings = [], {}
    win = qt_clip.ClipWindow(clip, [], str(tmp_path / "Clips"), mode="discord", sound=False, on_saved=saved.append,
                             on_setting=lambda k, v: settings.__setitem__(k, v), target_mb=25, compact=True)
    try:
        win.show()
        assert win.mode_box.currentData() == "discord" and not win.target_box.isHidden()
        assert win.target_box.currentData() == 25 and "unter 25 MB" in win.size_label.text()
        win.target_box.setCurrentIndex(0)
        assert settings == {"clip_target_mb": 10} and "unter 10 MB" in win.size_label.text()
        win.mode_box.setCurrentIndex(0)
        assert win.target_box.isHidden() and "MB" in win.size_label.text()
        win.goto(2.0)
        win.set_start()
        win.goto(3.0)
        win.set_end()
        win.watch_clip()
        assert win.playing and win.timeline.pos == 2.0
        _until(app, lambda: not win.playing)
        assert not win.playing and win.timeline.pos == 2.0             # back at the clip's start
        assert not win.show_btn.isEnabled()
        win.save()
        _until(app, lambda: saved)
        assert saved and win.show_btn.isEnabled() and "MB)" in win.status.text()
    finally:
        win.close()
        app.processEvents()


def test_the_strip_comes_from_parallel_key_frame_seeks(clip, monkeypatch):
    """1.8.3 (user: "das Laden optimieren"; 1.7.1 streamed one run over the whole file): thumb_strip fetches every
    picture of the strip as a key frame, several at once, at the strip size; the order is the order of finishing;
    a stop ends it early. frame_at(keyframe=True) gives the key frame at or before the moment."""
    info = clipedit.probe(clip, FF)
    times = clipedit.thumb_times(info.duration, clipedit.THUMBS)
    # "quick" = every worker reads at the same time: the first ones wait for each other here – read one after the other
    # they never meet (BrokenBarrierError). Not a time: each ffmpeg may start seconds late
    meet, nth, real = threading.Barrier(clipedit.THUMB_WORKERS), itertools.count(), clipedit.frame_at

    def frame_at(*a, **k):
        if next(nth) < clipedit.THUMB_WORKERS:
            meet.wait(BRAKE_S)
        return real(*a, **k)
    with monkeypatch.context() as m:
        m.setattr(clipedit, "frame_at", frame_at)
        got = list(clipedit.thumb_strip(clip, times, 54, info, FF))
    assert sorted(i for i, _img in got) == list(range(clipedit.THUMBS))
    assert all(img.size == (96, 54) and img.mode == "RGB" for _i, img in got)
    by_index = dict(got)
    assert by_index[0].tobytes() != by_index[clipedit.THUMBS - 1].tobytes()   # key frames every second: the picture moves
    quick = clipedit.frame_at(clip, 7.5, 54, info, FF, keyframe=True)        # key frames at whole seconds (-g 30)
    assert quick is not None and quick.size == (96, 54)
    assert quick.tobytes() == clipedit.frame_at(clip, 7.0, 54, info, FF).tobytes()   # = the key frame at 7.0, not 7.5
    last = clipedit.frame_at(clip, info.duration - 0.2, 54, info, FF, keyframe=True)   # past the last key frame: the
    assert last is not None and last.tobytes() == clipedit.frame_at(clip, 11.0, 54, info, FF).tobytes()   # last one
    assert list(clipedit.thumb_strip(clip, times[:1], 54, info, FF)) == []       # one moment: nothing to space
    stopped = list(clipedit.thumb_strip(clip, times, 54, info, FF, stop=lambda: True))
    assert stopped == []


def test_censor_boxes_are_hidden_in_the_saved_clip(clip, tmp_path):
    """1.7.2 (user: censor the names on the left): names_box lies bottom left of the 16:9 game picture (shifted
    by the bars of a wider frame), the filter graph names every box, a black box really is black in the saved
    clip and the picture outside it stays, "copy" becomes a re-encode."""
    assert clipedit.names_box(2560, 1440) == pytest.approx(clipedit.NAMES_BOX)
    wide = clipedit.names_box(3440, 1440)                          # ultrawide: the game picture starts at 440 px
    nx, _ny, nw, _nh = clipedit.NAMES_BOX
    assert wide[0] == pytest.approx(440 / 3440 + nx * 2560 / 3440) and wide[2] == pytest.approx(nw * 2560 / 3440)
    assert clipedit.box_px((0.5, 0.5, 0.25, 0.25), 321, 181) == (160, 90, 80, 46)   # even, inside the frame
    g = clipedit.censor_graph([(0.1, 0.1, 0.2, 0.2), (0.5, 0.5, 0.1, 0.1)], "pixel", 320, 180, "scale=-2:90")
    assert g.count("overlay") == 2 and g.endswith("scale=-2:90[vout]") and "flags=neighbor" in g
    assert "drawbox" in clipedit.censor_graph([(0, 0, 0.5, 0.5)], "black", 320, 180)
    assert "boxblur" in clipedit.censor_graph([(0, 0, 0.5, 0.5)], "blur", 320, 180)
    info = clipedit.probe(clip, FF)
    out = str(tmp_path / "censored.mp4")
    ok, why = clipedit.cut(clip, 2.0, 4.0, out, "copy", FF, info=info, censor=[(0.0, 0.5, 0.5, 0.5)],
                           censor_style="black")
    assert ok, why
    img = clipedit.frame_at(out, 1.0, 180, info=clipedit.probe(out, FF), ffmpeg=FF)
    assert img is not None
    assert max(img.getpixel((40, 150))) < 24 and max(img.getpixel((200, 150))) > 60     # black box left, colour right
    for style in ("pixel", "blur"):
        ok, why = clipedit.cut(clip, 2.0, 3.0, str(tmp_path / f"{style}.mp4"), "discord", FF, target_mb=5,
                               info=info, censor=[clipedit.names_box(320, 180)], censor_style=style)
        assert ok, why


def test_the_clip_window_censors_with_remembered_boxes(clip, tmp_path):
    """1.7.2: the window shows remembered boxes, "Namen links unten" adds one and switches the censoring on,
    the tool draws/removes boxes, every change is saved as a setting, and saving passes the boxes to cut()."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from fogscout.qt_app import application
    from fogscout import qt_clip, qt_editor
    app = application()
    settings, saved = {}, []
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), mode="copy", sound=False, on_saved=saved.append,
                                 on_setting=lambda k, v: settings.__setitem__(k, v), censor_on=False,
                                 censor_boxes=[[0.5, 0.5, 0.2, 0.2]])
    try:
        win.show()
        assert win.preview.boxes == [[0.5, 0.5, 0.2, 0.2]] and not win.preview.active
        win._add_names_box()
        assert len(win.preview.boxes) == 2 and win.censor_box.isChecked() and settings["clip_censor_on"] is True
        assert settings["clip_censor_boxes"][1][0] == pytest.approx(clipedit.NAMES_BOX[0], abs=1e-3)
        win.preview.selected = None
        win._add_names_box()                                  # 1.62.11: pressed again – no second box on the first
        assert len(win.preview.boxes) == 2 and win.preview.selected == 1
        assert "neu kodiert" in win.size_label.text()
        win.tool_btn.setChecked(True)
        win._tool_toggled()
        assert win.preview.editing
        _until(app, lambda: not win.preview.pixmap().isNull())   # drawing needs the picture on display
        assert not win.preview.pixmap().isNull()
        f = win.preview.frame_rect()                                 # draw a box by dragging on the picture

        def mouse(kind, fx, fy):
            pt = QPointF(f.left() + fx * f.width(), f.top() + fy * f.height())
            ev = QMouseEvent(kind, pt, pt, Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)
            getattr(win.preview, {QMouseEvent.Type.MouseButtonPress: "mousePressEvent",
                                  QMouseEvent.Type.MouseMove: "mouseMoveEvent",
                                  QMouseEvent.Type.MouseButtonRelease: "mouseReleaseEvent"}[kind])(ev)
        mouse(QMouseEvent.Type.MouseButtonPress, 0.1, 0.1)
        mouse(QMouseEvent.Type.MouseMove, 0.3, 0.25)
        mouse(QMouseEvent.Type.MouseButtonRelease, 0.3, 0.25)
        assert len(win.preview.boxes) == 3 and win.preview.boxes[2] == pytest.approx([0.1, 0.1, 0.2, 0.15], abs=0.02)
        assert win.preview.selected == 2
        win.preview.remove_selected()
        assert len(win.preview.boxes) == 2 and len(settings["clip_censor_boxes"]) == 2
        win.style_box.setCurrentIndex(2)
        assert settings["clip_censor_style"] == "black" and win.preview.style == "black"
        calls = []
        real_cut = clipedit.cut
        qt_clip.clipedit.cut = lambda *a, **k: (calls.append(k), real_cut(*a, **k))[1]
        try:
            win.goto(1.0)
            win.set_start()                                          # the clip begins at 1 s …
            win.goto(1.0)                                            # … 2 s of the recording is 1 s in now
            win.set_end()
            assert [(p.start, p.end) for p in win.parts] == [(1.0, 2.0)]
            win.save()
            _until(app, lambda: saved)
        finally:
            qt_clip.clipedit.cut = real_cut
        assert saved and calls and calls[0]["censor_style"] == "black" and len(calls[0]["censor"]) == 2
        win.censor_box.setChecked(False)
        assert win._censor_args() == {} and "neu kodiert" not in win.size_label.text()
    finally:
        win.close()
        app.processEvents()


def test_the_retouch_style_paints_the_box_over_from_its_surroundings(clip, tmp_path):
    """1.7.3 (user: "retouch, make it unrecognisable"): delogo hides the box without a visible block; a box at
    the frame edge is moved EDGE_PX inwards (delogo refuses boxes touching the edge); the preview knows the style."""
    g = clipedit.censor_graph([(0.0, 0.5, 0.5, 0.5)], "retouch", 320, 180)
    assert g.startswith("[0:v]delogo=x=2:y=90:w=160:h=88[c0]") and g.endswith("null[vout]")
    info = clipedit.probe(clip, FF)
    out = str(tmp_path / "retouch.mp4")
    ok, why = clipedit.cut(clip, 2.0, 3.0, out, "copy", FF, info=info, censor=[clipedit.names_box(320, 180)],
                           censor_style="retouch")
    assert ok, why
    before = clipedit.frame_at(clip, 2.5, 180, info=info, ffmpeg=FF)
    after = clipedit.frame_at(out, 0.5, 180, info=clipedit.probe(out, FF), ffmpeg=FF)
    x, y, w, h = clipedit.box_px(clipedit.names_box(320, 180), 320, 180)
    inside = sum(abs(a - b) for px in ((x + w // 2, y + h // 2),) for a, b in zip(before.getpixel(px), after.getpixel(px)))
    outside = sum(abs(a - b) for a, b in zip(before.getpixel((250, 60)), after.getpixel((250, 60))))
    assert inside > 30 and outside < 30                     # changed inside the box, untouched outside
    assert "retouch" in clipedit.CENSOR_STYLES


def test_marking_a_recording_shows_the_compact_editor_beside_the_table(four_track, tmp_path):
    """1.8.8 (user: "click on it and a preview comes where I can play it and quickly edit, sound tracks on/off"):
    marking a row puts a compact clip editor beside the recordings table – picture, sources on/off, start/end,
    save; another row replaces it, no row hides it, "Grosser Editor" opens the full window at the same range."""
    if sys.platform == "win32":
        pytest.skip("Linux: the whole program offscreen (like tests/test_uimodel.py)")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    import json
    import shutil
    from PySide6.QtWidgets import QApplication
    from fogscout.app import App
    from fogscout.app_qt import ui_shown
    root = os.path.join(os.path.dirname(__file__), "..")
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.abspath(os.path.join(root, name)), tmp_path / name)
    (tmp_path / "sim").mkdir()
    folder = tmp_path / "rec"
    folder.mkdir()
    shutil.copy(four_track, folder / "one.mkv")
    t1 = time.time() - 600
    obsrec.save_index(str(folder), [obsrec.Recording(t=t1, file="one.mkv", label="Ormond", end=t1 + 6, size=1,
                                                     marks=[2.0])])
    (tmp_path / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder),
                                                       "welcome_seen": True, "clips_view": "list", "rounds_view": "list",   # 1.57.83/84
                                                       "clip_mix_on": {"discord": False}}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    import threading
    probed = []                                                 # 1.12.3: (thread, ffmpeg really run?)
    real_run = clipedit._probe
    clipedit._probe = lambda *a: probed.append(threading.current_thread()) or real_run(*a)
    clipedit._PROBED.clear()
    try:
        qapp = QApplication.instance()
        app._rec_render()
        host = app.qt.host(str(app.rec_host))
        assert host is not None and host.content is None and not ui_shown(app.rec_host)
        app.rec_table.selection_set(repr(t1))
        app.rec_table.event_generate("<<TreeviewSelect>>")
        assert host.content is None                                 # 1.8.11: built a moment later
        _until(qapp, lambda: host.content is not None)
        ed = host.content
        assert ed is not None and ed.compact and not ed.isWindow() and ui_shown(app.rec_host)
        assert ed.info.audio_tracks == 4 and ed.mix() == {"dbd": 1.0, "discord": 0.0, "mic": 1.0}
        # 1.12.3 (audit): ffmpeg ran in the window's thread for every marked row – now in a thread, and only once
        assert len(probed) == 1 and probed[0] is not threading.main_thread()
        assert ed.mix_boxes["dbd"].isVisibleTo(ed) and not ed.mix_sliders["dbd"].isVisibleTo(ed)   # on/off only
        assert ed.expand_btn is not None and not hasattr(ed, "open_btn")      # the folder button: the tab has one
        app._rec_buttons()                                          # the same row again: the same editor
        assert host.content is ed
        ed.timeline.set_range(1.0, 3.0)
        ed.goto(2.0)
        ed.expand_btn.click()
        full = app._clip_windows[-1]
        assert full is not ed and full.isWindow() and not full.compact
        _until(qapp, lambda: full._pstate != "loading")   # 1.18.1: the hand-over waits for the project lookup
        assert [(p.start, p.end) for p in full.parts] == [(1.0, 3.0)] and full.pos == pytest.approx(1.0)   # 1.16: one clip
        assert len(probed) == 1 and full.info == ed.info and full.info is not ed.info    # the kept probe, a copy
        full.close()
        app.rec_table.selection_remove(repr(t1))
        app.rec_table.event_generate("<<TreeviewSelect>>")
        qapp.processEvents()
        assert host.content is None and not ui_shown(app.rec_host)
    finally:
        clipedit._probe = real_run
        app.quit()


def test_the_timeline_menu_sets_start_and_end_and_saves_a_still(clip, tmp_path):
    """1.8.10: right click on the strip – the clip starts/ends there, the playhead goes there, a still picture of
    that moment lands as PNG next to the clips."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QContextMenuEvent
    from fogscout.qt_app import application
    from PIL import Image
    from fogscout import qt_clip
    app = application()
    clips = str(tmp_path / "Clips")
    win = qt_clip.ClipWindow(clip, [], clips, sound=False, compact=True)
    try:
        win.show()
        tl = win.timeline
        tl.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Mouse, QPoint(tl.width() // 2, 20),
                                              tl.mapToGlobal(QPoint(tl.width() // 2, 20))))
        labels = [a.text() for a in tl._menu.actions() if not a.isSeparator()]
        assert len(labels) == 4 and labels[1].startswith("Clip beginnt hier  (0:0")
        tl._menu.close()
        tl.picked.emit("start", 2.0)
        tl.picked.emit("end", 5.0)
        assert (tl.start, tl.end) == (2.0, 5.0)
        tl.picked.emit("end", 1.0)                                 # before the start: ignored
        assert tl.end == 5.0
        tl.picked.emit("still", 3.0)
        _until(app, lambda: "Standbild gespeichert" in win.status.text())
        files = os.listdir(clips)
        assert len(files) == 1 and files[0].endswith(".png") and "Bild 0-03.0" in files[0]
        assert Image.open(os.path.join(clips, files[0])).size == (320, 180)       # full size of the recording
        assert win.show_btn.isEnabled()
    finally:
        win.close()
        app.processEvents()


def test_a_source_obs_did_not_have_says_so_instead_of_silent(four_track, tmp_path):
    """1.8.23 (user's pick 3): the recording's index entry names the sources OBS had – a silent track of a source
    that was not there (microphone off, no background source) is not reported as "OBS recorded nothing"."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_app import application
    from fogscout import qt_clip
    app = application()
    win = qt_clip.ClipWindow(four_track, [], str(tmp_path / "Clips"), sound=False, sources=["dbd", "discord"],
                             compact=True)
    try:
        win.show()
        _until(app, lambda: win._absent)
        assert win._absent == {"mic"} and not win._silent
        assert "in OBS aus" in win.mix_boxes["mic"].text() and "still" not in win.mix_boxes["mic"].text()
        assert win.mix_hint.isHidden()                       # nothing is wrong with OBS here
        assert win.mix_boxes["mic"].isEnabled()
    finally:
        win.close()
        app.processEvents()


@pytest.mark.parametrize("begins", ["before", "meanwhile"])
def test_no_whole_recording_is_read_while_a_round_runs_and_it_is_read_after_it(four_track, tmp_path, monkeypatch, begins):
    """FSC-0138: the player read the key pictures and the levels of a recording just opened on into the round that began. Both wait,
    or break off, and are there once the round is over; only what was read whole is kept."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_clip
    from fogscout.qt_app import application
    app, cache = application(), str(tmp_path / "cache" / "analysis")
    runs, pictures, levels, began = [begins == "before"], [], [], threading.Event()
    read, run = clipedit._key_run, clipedit._run_cancellable

    def pics(*a, **k):
        pictures.append("began")
        for item in read(*a, **k):
            end = time.monotonic() + BRAKE_S
            while begins == "meanwhile" and len(pictures) == 1 and not levels and time.monotonic() < end:      # both are reading …
                time.sleep(0.02)
            if begins == "meanwhile" and len(pictures) == 1:            # … after the first picture a round begins
                runs[0] = True
                began.set()
            pictures.append("picture")
            yield item

    def sound(cmd, *a, **k):
        if threading.current_thread().name == "clip-levels":
            levels.append(a[1])
            if begins == "meanwhile" and len(levels) == 1:              # it reads as the round begins
                assert began.wait(BRAKE_S)
                return None if a[1].is_set() else run(cmd, *a, **k)     # as _run_cancellable, in a file this short too
        return run(cmd, *a, **k)
    monkeypatch.setattr(clipedit, "_key_run", pics)
    monkeypatch.setattr(clipedit, "_run_cancellable", sound)
    real, ready, waits, over = qt_clip.ClipBase._strip_wait, threading.Event(), set(), qt_clip.ClipBase._round_over

    def waiting(self):
        name = threading.current_thread().name
        if runs[0]:
            waits.add(name)
        try:
            return over(self)
        finally:
            waits.discard(name)
    monkeypatch.setattr(qt_clip.ClipBase, "_round_over", waiting)
    monkeypatch.setattr(qt_clip.ClipBase, "_strip_wait", lambda self: (ready.wait(20), real(self)))
    win = qt_clip.ClipWindow(four_track, [], str(tmp_path / "Clips"), sound=False, player_only=True, analysis_dir=cache)
    win.round_now = lambda: runs[0]                     # as the App says it, once the window is made
    ready.set()
    try:
        win.show()
        _until(app, lambda: win._strip_over.is_set())
        assert _until(app, lambda: waits == {"clip-keys", "clip-levels"})
        assert (pictures == [] and levels == []) is (begins == "before")
        assert clipedit.keys_cached(cache, four_track) is None and not win._own_quiet[0]
        begun = pictures.count("began")
        runs[0] = False
        _until(app, lambda: clipedit.keys_cached(cache, four_track) is not None and win._own_quiet[0])
        assert pictures.count("began") == begun + 1 and len(levels) == (1 if begins == "before" else 2)
        assert win._key_times == clipedit.keys_cached(cache, four_track)[0]                 # each picture once
    finally:
        win.close()
        app.processEvents()


def test_threads_never_touch_qt_and_a_closed_editor_ignores_them(clip, four_track, tmp_path):
    """1.8.66 (user: "das Programm crasht ab und zu, wenn ich Videos öffne"): the worker threads emitted Qt signals
    of a QObject; a window closed while a thread still sent a frame, the strip or the levels gave "Signal source has
    been deleted" (seen in a stress run: another recording picked in the preview, the editor shut), and a deletion
    inside the emit took the whole program down. Now the threads only queue; the window's timer runs the handlers in
    the GUI thread, a closed window runs none – the same stress (many editors opened and dropped while their strip,
    levels, scrub and playback threads run) leaves no exception in any thread."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import QCoreApplication, QEvent, QObject
    from fogscout import qt_clip, qt_window
    from fogscout.qt_pages import HostView
    app = qt_window.application()
    win = qt_clip.ClipWindow(clip, [], str(tmp_path / "Clips"), sound=False, compact=True)
    assert not isinstance(win.bridge, QObject)                       # nothing Qt for the threads to hit
    seen = []
    win.bridge.handlers["levels"] = [lambda levels: seen.append((levels, threading.current_thread()))]
    t = threading.Thread(target=lambda: win.bridge.levels.emit({1: -5.0}))
    t.start()
    t.join()
    assert seen == []                                                # queued, not run in the thread
    _until(app, lambda: seen)
    assert seen == [({1: -5.0}, threading.main_thread())]            # the window's pump ran it in the GUI thread
    win.close()
    win.bridge.levels.emit({1: -6.0})
    for _ in range(10):
        app.processEvents()
        time.sleep(0.02)
    assert len(seen) == 1                                            # closed: pictures, levels … run no more
    saved = []
    win.on_saved = saved.append                                      # a save that ends after the window closed
    threading.Thread(target=lambda: win.bridge.saved.emit(True, str(tmp_path / "late.mp4"), "")).start()
    _until(app, lambda: saved)
    assert saved == [str(tmp_path / "late.mp4")]                     # still reaches the clips list
    errors = []
    old_hook = threading.excepthook
    threading.excepthook = lambda a: errors.append(f"{a.thread.name}: {a.exc_type.__name__}: {a.exc_value}")
    host = HostView()
    try:
        host.show()
        for n in range(12):                                           # the preview beside the recordings table
            w = qt_clip.ClipWindow((clip, four_track)[n % 2], [], str(tmp_path / "Clips"), sound=False, compact=True)
            host.set_content(w)
            if n % 3 == 0:
                w.toggle_play()
            end = time.time() + 0.05 * (n % 4)
            while time.time() < end:
                app.processEvents()
                time.sleep(0.005)
            QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        host.set_content(None)
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
        # let the dropped editors' threads run out
        _until(app, lambda: not any(th.name.startswith("clip-") for th in threading.enumerate()))
    finally:
        threading.excepthook = old_hook
        host.close()
        app.processEvents()
    assert errors == []


def test_marking_a_clip_shows_the_compact_editor_beside_the_clips_table(four_track, tmp_path):
    """1.11.4 (user: "Clips soll ebenfalls eine Vorschau wie normale Videos erhalten"): marking a clip puts the
    compact editor beside the clips table like a recording – with the sources of the recording the clip came from;
    a still hides it; "Grosser Editor" opens the full editor at the same range; leaving the tab stops it."""
    if sys.platform == "win32":
        pytest.skip("Linux: the whole program offscreen (like tests/test_uimodel.py)")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    import json
    import shutil
    from PySide6.QtWidgets import QApplication
    from fogscout.app import App
    from fogscout.app_qt import ui_shown
    root = os.path.join(os.path.dirname(__file__), "..")
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.abspath(os.path.join(root, name)), tmp_path / name)
    (tmp_path / "sim").mkdir()
    folder = tmp_path / "rec"
    cdir = folder / obsrec.CLIPS_DIR
    cdir.mkdir(parents=True)
    shutil.copy(four_track, cdir / "one.mkv")
    (cdir / "still.png").write_bytes(b"\x89PNG\r\n\x1a\n")
    t1 = time.time() - 600
    obsrec.save_index(str(folder), [obsrec.Recording(t=t1, file="gone.mkv", label="Ormond", end=t1 + 6, size=1,
                                                     extra={"sources": ["dbd", "discord", "mic"]})])
    obsrec.save_clips(str(cdir), [obsrec.Clip(file="one.mkv", t=t1 + 100, kind="instant", source=t1, label="Ormond",
                                              role="killer", killer="The Nurse", seconds=6.0),
                                  obsrec.Clip(file="still.png", t=t1 + 200, kind="still", source=t1, label="Ormond")])
    (tmp_path / "settings.json").write_text(json.dumps({"rec_on": True, "rec_folder": str(folder),
                                                       "welcome_seen": True, "clips_view": "list", "rounds_view": "list",   # 1.57.83/84
                                                       "clip_mix_on": {"discord": False}}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        qapp = QApplication.instance()
        app._rec_render()
        host = app.qt.host(str(app.clip_host))
        assert host is not None and host.content is None and not ui_shown(app.clip_host)
        rows = {app._clip_rows[i].file: i for i in app.clip_table.get_children()}
        app.clip_table.selection_set(rows["one.mkv"])
        app.clip_table.event_generate("<<TreeviewSelect>>")
        assert host.content is None                                 # built a moment later, like a recording
        _until(qapp, lambda: host.content is not None)
        ed = host.content
        assert ed is not None and ed.compact and not ed.isWindow() and ui_shown(app.clip_host)
        assert ed.info.audio_tracks == 4 and ed.mix() == {"dbd": 1.0, "discord": 0.0, "mic": 1.0}
        assert ed.expand_btn is not None
        app._clip_buttons()                                         # the same row again: the same editor
        assert host.content is ed
        ed.timeline.set_range(1.0, 3.0)
        ed.goto(2.0)
        ed.expand_btn.click()
        full = app._clip_windows[-1]
        assert full is not ed and full.isWindow() and not full.compact
        _until(qapp, lambda: full._pstate != "loading")   # 1.18.1: the hand-over waits for the project lookup
        assert [(p.start, p.end) for p in full.parts] == [(1.0, 3.0)]
        full.close()
        app.clip_table.selection_set(rows["still.png"])                   # a still: nothing to play
        app.clip_table.event_generate("<<TreeviewSelect>>")
        qapp.processEvents()
        assert host.content is None and not ui_shown(app.clip_host)
        app.clip_table.selection_set(rows["one.mkv"])
        app.clip_table.event_generate("<<TreeviewSelect>>")
        _until(qapp, lambda: host.content is not None)
        assert host.content is not None
        app._rec_preview_stop()                                     # leaving the tab stops the clip preview too
        assert not host.content.playing
    finally:
        app.quit()


# ------------------------------------------------------------------ 1.12: the edit plan
def test_the_tempo_chain_and_the_parts_are_cleaned():
    assert clipedit.atempo(1.0) == "anull" and clipedit.atempo(2.0) == "atempo=2"
    assert clipedit.atempo(0.25) == "atempo=0.5,atempo=0.5" and clipedit.atempo(4.0) == "atempo=2,atempo=2"
    parts = clipedit.clean_parts([clipedit.Part(8, 9), clipedit.Part(1, 1.05), clipedit.Part(2, 30, 9.0)], 12)
    assert [(p.start, p.end, p.speed) for p in parts] == [(8, 9, 1.0), (2, 12, 4.0)]   # 1.16: the play order stays
    e = clipedit.Edit([clipedit.Part(0, 4, 2.0), clipedit.Part(6, 8)])
    assert e.seconds() == pytest.approx(4.0) and not e.simple()
    assert clipedit.Edit([clipedit.Part(0, 4)]).simple()


def test_the_graph_cuts_parts_crops_draws_and_fades_in_that_order():
    info = clipedit.Info(12, 320, 180, 30, 1)
    e = clipedit.Edit([clipedit.Part(2, 4), clipedit.Part(6, 10, 2.0)], crop=(0.25, 0, 0.5, 1.0), fade_in=0.5,
                      fade_out=1.0)
    g, v, a, enc = clipedit.edit_graph(e, info, shape_inputs=[(1, 3.0, 5.0)])
    assert v == "[vout]" and a == "[aend]" and "libx264" in enc
    # the parts are 2 s apart: one input from 2 s, split and cut per part; the drawing at 3–5 s of the recording
    # shows from 1 s of that input, in part 1 (2–4 s) and not at all in part 2 (6–10 s)
    assert "[0:v]split=2[sv0][sv1]" in g and "[0:a:0]asplit=2[sa0][sa1]" in g
    assert "[sv0]trim=start=0.000:end=2.000000[vt0]" in g and "[sv1]trim=start=4.000:end=8.000000[vt1]" in g
    assert "[vt0][1:v]overlay=0:0:format=auto:enable='between(t,0.998,3.035)'" in g and "[vt1][1:v]" not in g
    placed, _v, _a, _e = clipedit.edit_graph(e, info, shape_inputs=[(1, None, None, 40, 12)])
    assert "[vt0][1:v]overlay=40:12:format=auto[vs0_0]" in placed             # a drawing cut to its size, at its spot
    assert "[vt1][1:v]overlay=40:12:format=auto[vs1_0]" in placed             # … in every part when always shown
    assert g.index("[vt0][1:v]overlay") < g.index("crop=160:180:80:0[vcr0]") < g.index("[vcr0]setpts")   # drawn on
    assert "[vcr0]setpts=(PTS-STARTPTS)/1[v0]" in g and "[vcr1]setpts=(PTS-STARTPTS)/2[v1]" in g   # the whole picture
    assert "[sa1]atrim=start=4.000:end=8.000000,asetpts=PTS-STARTPTS,atempo=2[a1]" in g and "concat=n=2:v=1:a=1" in g
    far, _v, _a, _e = clipedit.edit_graph(clipedit.Edit([clipedit.Part(0, 2), clipedit.Part(9, 11)]), info,
                                          shape_inputs=[(2, 1.0, 9.5)])
    assert "split" not in far and "trim=start" not in far                     # 7 s apart: an input each, to its end
    assert "[0:v]trim=end=2.000000[vt0];[vt0][2:v]overlay=0:0:format=auto:enable='between(t,0.998,9.535)'" in far
    assert "[vt1][2:v]overlay=0:0:format=auto:enable='between(t,0.000,0.535)'" in far   # that input starts at 9 s
    assert "fade=t=in:st=0:d=0.500" in g and "fade=t=out:st=3.000:d=1.000" in g and "afade=t=out" in g
    gif, _v, a2, enc2 = clipedit.edit_graph(e, info, mode="gif")
    assert a2 is None and "palettegen" in gif and enc2 == [] and "asetpts" not in gif
    d, _v, _a, enc3 = clipedit.edit_graph(clipedit.Edit([clipedit.Part(0, 4, 0.5)]), info, mode="discord")
    assert "scale=-2:" in d and "-b:v" in enc3


def test_an_edit_with_parts_tempo_crop_drawings_and_fades_is_written(clip, tmp_path):
    """1.12: two parts (the second twice as fast), cut to 9:16-ish, an arrow for a second, faded – one mp4 of the
    right length and size with sound."""
    from fogscout import annotate
    e = clipedit.Edit([clipedit.Part(1, 3), clipedit.Part(5, 9, 2.0)], crop=(0.25, 0.0, 0.5, 1.0),
                      shapes=[annotate.Shape("arrow", [(0.3, 0.3), (0.6, 0.6)], t0=1.5, t1=2.5)],
                      fade_in=0.3, fade_out=0.3)
    out = str(tmp_path / "edit.mp4")
    ok, why = clipedit.export(clip, e, out, "copy", FF)
    assert ok, why
    info = clipedit.probe(out, FF)
    assert info.width == 160 and info.height == 180 and info.audio_tracks == 1
    assert info.duration == pytest.approx(4.0, abs=0.25)                      # 2 s + 4 s at double speed
    frame = clipedit.frame_at(out, 0.75, 180, info, FF)                       # 1.75 s of the recording: arrow on
    plain = clipedit.frame_at(clip, 1.75, 180, None, FF).crop((80, 0, 240, 180))
    assert frame is not None and plain is not None
    assert sum(abs(x - y) for x, y in zip(frame.convert("L").tobytes(), plain.convert("L").tobytes())) > 50_000


def test_drawings_go_to_ffmpeg_cut_to_their_size_and_land_on_their_spot(clip, tmp_path):
    """1.12 optimisation: each drawing is a PNG only as large as the drawing, laid at its spot (a full-size picture
    per drawing cost ffmpeg as much again); an empty text is left out. The arrow still lands where annotate draws
    it on the whole picture."""
    from PIL import Image, ImageChops
    from fogscout import annotate
    arrow = annotate.Shape("arrow", [(0.55, 0.2), (0.8, 0.7)], "#ff4d4d", 0.02)
    e = clipedit.Edit([clipedit.Part(1, 3)], shapes=[arrow, annotate.Shape("text", [(0.1, 0.1)], text="  ")])
    info = clipedit.probe(clip, FF)
    seen = []

    def run(args):
        pngs = [args[i + 1] for i, a in enumerate(args) if a == "-i" and args[i + 1].endswith(".png")]
        seen.extend(Image.open(p).size for p in pngs)
        seen.append(next(args[i + 1] for i, a in enumerate(args) if a == "-filter_complex"))
        import subprocess
        r = subprocess.run(args, capture_output=True)
        return r.returncode, r.stderr
    out = str(tmp_path / "drawn.mp4")
    ok, why = clipedit.export(clip, e, out, "exact", FF, run=run, info=info)
    assert ok, why
    (pw, ph), graph = seen
    x0, y0, _x1, _y1 = annotate.layer(info.width, info.height, [arrow]).getbbox()
    assert pw < info.width // 2 and ph < info.height and f"overlay={x0}:{y0}:" in graph
    frame = clipedit.frame_at(out, 1.0, 180, None, FF).convert("RGB")
    plain = clipedit.frame_at(clip, 2.0, 180, None, FF).convert("RGB")
    want = annotate.draw(plain, [arrow]).convert("RGB")
    mask = annotate.layer(*frame.size, [arrow]).getchannel("A").point(lambda v: 255 if v > 200 else 0)

    def off(a, b):                                                       # mean difference where the arrow is
        d = ImageChops.difference(a, b).convert("L")
        return sum(ImageChops.multiply(d, mask).tobytes()) / max(1, mask.histogram()[255])
    assert off(frame, want) < off(frame, plain) / 3                     # the arrow, and in the right place


def test_a_gif_and_a_simple_edit(clip, tmp_path):
    gif = str(tmp_path / "clip.gif")
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(2, 4)], fade_in=0.2), gif, "gif", FF, gif_h=120)
    assert ok, why
    with open(gif, "rb") as fh:
        assert fh.read(6) in (b"GIF89a", b"GIF87a")
    from PIL import Image
    im = Image.open(gif)
    assert im.size[1] == 120 and getattr(im, "n_frames", 1) > 20
    simple = str(tmp_path / "simple.mkv")
    calls = []
    real = clipedit.cut
    try:
        clipedit.cut = lambda *a, **k: calls.append(a[4]) or real(*a, **k)
        ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(0, clipedit.probe(clip, FF).duration)]), simple, "copy", FF)
        assert ok and calls == ["copy"]                                      # the whole recording: stream copy as before
        ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(2, 5)]), simple, "copy", FF)
    finally:
        clipedit.cut = real
    assert ok and calls == ["copy", "exact"]                                 # FSC-0080: shortened, so exactly


def test_the_clip_window_saves_parts_with_tempo_a_crop_a_drawing_and_a_gif(clip, tmp_path):
    """1.12 (user: "Bearbeitungstool top machen mit allen Funktionen"), 1.16 on the timeline: two clips (the second
    twice as fast), a 9:16 crop, an arrow from the playhead on, fades – the window's plan becomes one mp4 of the
    right length; a GIF too."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_app import application
    from fogscout import annotate, qt_editor
    app = application()
    saved = []
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), mode="copy", sound=False, on_saved=saved.append)
    try:
        win.show()
        win.parts = [clipedit.Part(1.0, 3.0), clipedit.Part(5.0, 9.0)]
        win.timeline.set_parts(win.parts)
        win._commit()
        assert [(p.start, p.end) for p in win.parts] == [(1.0, 3.0), (5.0, 9.0)]
        assert "2 Clip(s)" in win.seq_label.text() and win.timeline.total() == pytest.approx(6.0)
        win.timeline.select(1)
        win.speed_box.setCurrentIndex(win.speed_box.findData(2.0))
        assert win.parts[1].speed == 2.0 and win.edit_plan().seconds() == pytest.approx(4.0)
        win.crop_box.setCurrentIndex(win.crop_box.findData("9:16"))
        assert win.preview.crop is not None and win.preview.crop_edit and win.mode == "crop"
        win._set_mode("draw")                           # another tool ends the crop tool
        assert not win.preview.crop_edit and win.mode == "draw"
        win.goto(0.5)                                                    # 1.5 s of the recording
        win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
        win.preview._new_shape(annotate.Shape("arrow", [(0.4, 0.3), (0.5, 0.6)]))
        shape = win.preview.shapes[0]
        assert (shape.t0, shape.t1) == (1.5, 2.5)                          # from the playhead, for a second
        win.fade_out_box.setCurrentIndex(win.fade_out_box.findData(0.5))
        plan = win.edit_plan()
        assert plan.crop and len(plan.shapes) == 1 and plan.fade_out == 0.5 and not plan.simple()
        assert "neu kodiert" in win.size_label.text() and "Ausschnitt" in win.size_label.text()
        _until(app, lambda: win._pstate != "loading")                     # FSC-0080: no export before the project is known
        win.save()
        _until(app, lambda: saved)
        assert saved and saved[0].endswith(".mp4"), win.status.text()
        info = clipedit.probe(saved[0], FF)
        assert info.duration == pytest.approx(4.0, abs=0.3) and info.height == 180 and info.width < 120
        assert win.saved_seconds[saved[0]] == pytest.approx(4.0)
        win.mode_box.setCurrentIndex(win.mode_box.findData("gif"))
        win.set_page("export")
        assert win.gif_box.isVisibleTo(win) and "GIF" in win.size_label.text()
        win.save()
        _until(app, lambda: len(saved) >= 2)
        assert len(saved) == 2 and saved[1].endswith(".gif"), win.status.text()
    finally:
        win.close()
        app.processEvents()


def test_the_sound_line_beside_the_recordings_table_keeps_its_hint_below_the_sources(clip, four_track, tmp_path):
    """1.12.2 (user's screenshot: "Silent in this recording …" squeezed into a column of single words beside the
    sources, the format box cut off): the hint goes into a line of its own below the sources (indented to them), or
    beside the label when there are no sources; the format box shows its whole (short) name, the long one is the
    item's tip. Every source box sits in the window – a box added to a layout after it was placed got no parent."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import Qt
    from fogscout.qt_app import application
    from fogscout import qt_clip
    app = application()
    win = qt_clip.ClipWindow(four_track, [], str(tmp_path / "Clips"), sound=False, compact=True)
    try:
        win.resize(600, 820)
        win.show()
        _until(app, lambda: win._silent)
        app.processEvents()
        assert win._silent == {"mic"} and not win.mix_hint.isHidden()
        for box in win.mix_boxes.values():
            assert box.window() is win and box.isVisibleTo(win)
        top = lambda w: w.mapTo(win, w.rect().topLeft())                     # noqa: E731
        assert top(win.mix_hint).y() > top(win.mix_boxes["dbd"]).y() + win.mix_boxes["dbd"].height() // 2
        assert abs(top(win.mix_hint).x() - top(win.mix_boxes["dbd"]).x()) <= 12   # indented to the sources
        assert win.mix_hint.width() > 300 and win.mix_hint.height() < 4 * win.fontMetrics().height()
        box = win.mode_box
        assert box.currentText() == qt_clip._(qt_clip.MODE_LABELS["copy"]) == "Schnell (ohne Neukodieren)"
        assert box.itemData(0, Qt.ToolTipRole).startswith("Schnell (die ganze Aufnahme ohne Neukodieren")
        assert box.fontMetrics().horizontalAdvance(box.currentText()) < box.width()   # not cut off
    finally:
        win.close()
        app.processEvents()
    win = qt_clip.ClipWindow(clip, [], str(tmp_path / "Clips"), sound=False, compact=True)
    try:
        win.resize(600, 820)
        win.show()
        app.processEvents()
        label, hint = win.mix_label, win.mix_hint
        assert not hint.isHidden() and hint.window() is win
        assert abs(label.mapTo(win, label.rect().center()).y() - hint.mapTo(win, hint.rect().topLeft()).y()) \
            < 2 * win.fontMetrics().height()                                  # beside the label, not a line below
    finally:
        win.close()
        app.processEvents()


# ------------------------------------------------------------------ review fixes (ffmpeg)
def _recording_run(seen):
    """A run hook that notes each ffmpeg command line and runs it."""
    def run(args):
        seen.append(list(args))
        r = subprocess.run(args, capture_output=True, timeout=300)
        return r.returncode, r.stderr
    return run


def _graph(args):
    return args[args.index("-filter_complex") + 1]


def _inputs(args):
    return [args[i + 1] for i, a in enumerate(args) if a == "-i"]


def test_an_edit_keeps_the_frame_rate_of_the_recording(clip, tmp_path):
    """Review fix: setpts leaves the frame rate unknown and ffmpeg fell back to 25 fps – a fade, a crop, a drawing,
    a second part or a tempo turned a 60-fps round into a 25-fps clip with frames dropped."""
    for name, e in (("fade", clipedit.Edit([clipedit.Part(1, 4)], fade_in=0.5)),
                    ("slow", clipedit.Edit([clipedit.Part(1, 3, 0.5)])),
                    ("parts", clipedit.Edit([clipedit.Part(1, 3), clipedit.Part(5, 7)]))):
        out = str(tmp_path / f"{name}.mp4")
        ok, why = clipedit.export(clip, e, out, "copy", FF)
        assert ok, why
        info = clipedit.probe(out, FF)
        assert info.fps == 30 and info.duration == pytest.approx(e.seconds(), abs=0.1), name


def test_a_gif_is_made_in_two_runs_and_is_never_longer_than_the_limit(clip, tmp_path):
    """Review fix: in one run palettegen held back every frame until the end (~32 MB per second of GIF, a whole
    round in GIF mode was one click and GBs); now the palette comes first (a PNG), then the GIF – and a GIF longer
    than GIF_MAX_S is refused before ffmpeg runs, with a reason the editor shows."""
    seen = []
    gif = str(tmp_path / "two.gif")
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(2, 4)]), gif, "gif", FF, run=_recording_run(seen),
                              gif_h=90)
    assert ok, why
    first, second = seen
    assert "palettegen" in _graph(first) and "paletteuse" not in _graph(first)
    pal = first[-1]
    assert pal.endswith(".png") and first[first.index("-update") + 1] == "1"
    assert "paletteuse" in _graph(second) and "palettegen" not in _graph(second) and pal in _inputs(second)
    assert not os.path.exists(pal)                                           # temporary, removed afterwards
    from PIL import Image
    assert Image.open(gif).size[1] == 90
    calls = []
    long = clipedit.Info(duration=600, width=320, height=180, fps=30, audio_tracks=1)
    for e in (clipedit.Edit([clipedit.Part(10, 100)]),                        # a whole stretch of a round
              clipedit.Edit([clipedit.Part(10, 30, 0.25)])):                  # 20 s in slow motion = 80 s of GIF
        ok, why = clipedit.export(clip, e, str(tmp_path / "long.gif"), "gif", FF, run=calls.append, info=long)
        assert not ok and f"höchstens {clipedit.GIF_MAX_S:g} s" in why
    assert calls == [] and not os.path.exists(str(tmp_path / "long.gif"))


def test_a_gif_fades_from_and_to_black_instead_of_turning_transparent(clip, tmp_path):
    """Review fix: palettegen asks for RGBA, and a fade on RGBA fades the alpha too – the faded-in frames came out
    transparent (the chat background shows through) and the fade-out froze on grey instead of reaching black."""
    from PIL import Image, ImageStat
    gif = str(tmp_path / "fade.gif")
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(2, 4)], fade_in=0.5, fade_out=0.5), gif, "gif", FF,
                              gif_h=90)
    assert ok, why
    im = Image.open(gif)

    def frame(i):
        im.seek(i)
        f = im.convert("RGBA")
        return f.getchannel("A").getextrema()[0], ImageStat.Stat(f.convert("L")).mean[0]
    alpha, light = frame(0)
    assert alpha == 255 and light < 20                                       # opaque black, not see-through
    n = im.n_frames
    assert all(frame(i)[0] == 255 for i in range(n))
    tail = [frame(i)[1] for i in (n - 3, n - 2, n - 1)]
    assert tail[0] > tail[1] > tail[2]                                       # still darkening at the very end


def test_overlapping_parts_and_far_scenes_are_inputs_of_their_own(clip, tmp_path, monkeypatch):
    """Review fix: one input split n ways queued every frame two parts share as a raw picture (a part added twice:
    GBs) and decoded the whole gap between two parts (two scenes far apart: the whole round). Now overlapping parts
    and scenes further apart than JOIN_GAP_S are read from their own start for their own length; the clip still
    shows the right moments."""
    seen = []
    e = clipedit.Edit([clipedit.Part(1, 4), clipedit.Part(1, 4), clipedit.Part(2, 3, 0.5)], fade_in=0.2)
    out = str(tmp_path / "overlap.mp4")
    ok, why = clipedit.export(clip, e, out, "exact", FF, run=_recording_run(seen))
    assert ok, why
    [args] = seen
    assert _inputs(args) == [clip, clip, clip] and "split" not in _graph(args) and "trim=start" not in _graph(args)
    seeks = [(args[i + 1], args[i + 3]) for i, a in enumerate(args) if a == "-ss"]
    assert seeks == [("1.000", "3.000"), ("1.000", "3.000"), ("2.000", "1.000")]
    info = clipedit.probe(out, FF)
    assert info.duration == pytest.approx(8.0, abs=0.15) and info.fps == 30   # 3 + 3 + 1 s at half speed
    src = clipedit.probe(clip, FF)

    def diff(a, b):
        return sum(abs(x - y) for x, y in zip(a.convert("L").tobytes(), b.convert("L").tobytes()))

    def at(t):
        return clipedit.frame_at(clip, t, 180, src, FF)
    got = clipedit.frame_at(out, 4.5, 180, info, FF)                          # second part, 1.5 s in: 2.5 s
    assert diff(got, at(2.5)) < diff(got, at(1.5))
    got = clipedit.frame_at(out, 7.0, 180, info, FF)                          # third part, 1 s in at half speed: 2.5 s
    assert diff(got, at(2.5)) < diff(got, at(3.0))
    seen.clear()
    monkeypatch.setattr(clipedit, "JOIN_GAP_S", 5.0)                         # whatever the default: the clip is 12 s
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(0.5, 1.5), clipedit.Part(10, 11)]),
                              str(tmp_path / "far.mp4"), "exact", FF, run=_recording_run(seen),
                              censor=[clipedit.names_box(320, 180)])
    assert ok, why
    assert [(a, seen[0][i + 1]) for i, a in enumerate(seen[0]) if a in ("-ss", "-t")] == [
        ("-ss", "0.500"), ("-t", "1.000"), ("-ss", "10.000"), ("-t", "1.000")]   # not 0.5 s on for 10.5 s


def test_a_gif_clip_is_edited_in_fast_mode_by_re_encoding_it(clip, tmp_path):
    """Review fix: the mp4 muxer cannot hold the gif codec, so "Schnell" (stream copy) failed on every GIF clip with
    a raw ffmpeg error – a GIF source is re-encoded as in "Genau"."""
    gif = str(tmp_path / "Clips" / "a.gif")
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(2, 4)]), gif, "gif", FF, gif_h=90)
    assert ok, why
    assert not clipedit.copyable(gif) and clipedit.copyable(clip)
    out = str(tmp_path / "Clips" / "from-gif.mp4")
    ok, why = clipedit.export(gif, clipedit.Edit([clipedit.Part(0, 1.5)]), out, "copy", FF)
    assert ok, why
    info = clipedit.probe(out, FF)
    assert info.ok and info.height == 90 and info.duration == pytest.approx(1.5, abs=0.2)


def test_the_editors_gifs_are_listed_and_deletable_but_foreign_gifs_are_not(tmp_path):
    """Review fix: .gif was not a clip extension – an editor GIF that missed its index entry (the compact editor
    replaced mid-save, the index not written, a quit) never showed up and could not be deleted. It is told by the
    program's own name pattern like an mp4; someone else's GIF stays unlisted and untouched."""
    folder = str(tmp_path)
    cdir = obsrec.clips_dir(folder)
    os.makedirs(cdir)
    recs = [obsrec.Recording(t=100.0, file="2026-10-17 21-40 Coal Tower – Nurse.mkv", label="Coal Tower",
                             role="killer", killer="Nurse")]
    obsrec.save_index(folder, recs)
    mine, foreign = "2026-10-17 21-40 Coal Tower – Nurse – Clip 0m10s-0m40s.gif", "holiday.gif"
    for n in (mine, foreign):
        with open(os.path.join(cdir, n), "wb") as f:
            f.write(b"GIF89a")
    [c] = obsrec.list_clips(cdir, recs)
    assert (c.file, c.kind, c.adopted, c.source, c.killer) == (mine, "clip", True, 100.0, "Nurse")
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    r.folder = lambda: folder
    r._delete_clip(foreign)
    r._delete_clip(mine)
    assert os.listdir(cdir) == [foreign]
    assert [d["file"] for k, d in posted if k == "changed" and d.get("what") == "clip_delete"] == [mine]


def test_a_failing_temp_folder_or_drive_is_an_answer_not_a_dead_save_thread(clip, tmp_path, monkeypatch):
    """Review fix: an OSError while preparing the drawings (%TEMP% full or not writable) or making the clips folder
    escaped export/cut, killed the editor's save thread and left it on "Kodiere …" forever."""
    from PIL import Image
    from fogscout import annotate
    arrow = clipedit.Edit([clipedit.Part(1, 2)], shapes=[annotate.Shape("arrow", [(0.1, 0.1), (0.5, 0.5)])])

    def full(*_a, **_k):
        raise OSError(28, "No space left on device")
    with monkeypatch.context() as m:
        m.setattr(clipedit.tempfile, "mkdtemp", full)
        ok, why = clipedit.export(clip, arrow, str(tmp_path / "a.mp4"), "exact", FF)
    assert not ok and "No space left" in why
    made = []
    real = clipedit.tempfile.mkdtemp

    def mkdtemp(**kw):
        made.append(real(dir=str(tmp_path), **kw))
        return made[-1]
    with monkeypatch.context() as m:
        m.setattr(clipedit.tempfile, "mkdtemp", mkdtemp)
        m.setattr(Image.Image, "save", full)
        ok, why = clipedit.export(clip, arrow, str(tmp_path / "b.mp4"), "exact", FF)
    assert not ok and "No space left" in why and made and not os.path.exists(made[0])   # temp folder cleaned up
    blocked = tmp_path / "a file"
    blocked.write_bytes(b"x")
    ok, why = clipedit.cut(clip, 1, 2, str(blocked / "c.mp4"), "copy", FF)  # the clips folder cannot be made
    assert not ok and why
    ok, why = clipedit.export(clip, arrow, str(blocked / "d.mp4"), "exact", FF)
    assert not ok and why


def test_discord_mode_takes_a_recording_with_an_odd_height(tmp_path):
    """Review fix: the Discord size kept an odd source height (scale=-2:179), which x264 refuses for 4:2:0."""
    assert clipedit.discord_plan(10, 50, clipedit.Info(10, 853, 479, 30))[1] == 478
    src = str(tmp_path / "odd.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=4:size=321x179:rate=30", "-c:v", "libx264", "-preset", "veryfast",
                    "-pix_fmt", "yuv444p", src], check=True, timeout=120)
    for name, e in (("parts", clipedit.Edit([clipedit.Part(0.5, 1.5), clipedit.Part(2, 3)])),
                    ("one", clipedit.Edit([clipedit.Part(0.5, 2)]))):
        out = str(tmp_path / f"{name}.mp4")
        ok, why = clipedit.export(src, e, out, "discord", FF, target_mb=50)
        assert ok, why
        assert clipedit.probe(out, FF).height == 178


def _many_rides(n=60):
    ride = ((0.0, 0.0, 1.0, 1.0), (0.25, 0.25, 0.5, 0.5))
    return clipedit.Edit([clipedit.Part(k / 30, k / 30 + 0.1, zoom=ride) for k in range(n)])


@pytest.mark.parametrize("mode", ["exact", "gif", "discord"])
def test_a_clip_of_many_parts_with_a_ride_is_written(clip, tmp_path, monkeypatch, mode):
    """FSC-0039: its filters alone are longer than a command line may be on Windows (WinError 206) – they go through a file
    in the export's own temporary folder, every run of a GIF and the second try for Discord as well. Nothing stays."""
    import subprocess
    temp = tmp_path / "temp ä%d"
    temp.mkdir()
    monkeypatch.setattr(clipedit.tempfile, "tempdir", str(temp))
    seen = []

    def run(args):
        seen.append(args)
        r = subprocess.run(args, capture_output=True)
        if mode == "discord" and len(seen) == 1:                              # too large: once more, smaller
            with open(args[-1], "ab") as fh:
                fh.write(bytes(3 * 1024 * 1024))
        return r.returncode, r.stderr
    out = str(tmp_path / ("many.gif" if mode == "gif" else "many.mp4"))
    ok, why = clipedit.export(clip, _many_rides(), out, mode, FF, run=run, target_mb=2.0)
    assert ok, why
    assert len(seen) == (1 if mode == "exact" else 2)
    assert all(len(subprocess.list2cmdline(args)) < 32000 for args in seen)
    assert clipedit.probe(out, FF).duration == pytest.approx(6.0, abs=0.4)
    assert os.listdir(temp) == []


@pytest.mark.parametrize("how", ["fails", "too slow", "cannot start", "stopped"])
def test_the_file_with_the_filters_goes_with_a_failed_export_too(clip, tmp_path, monkeypatch, how):
    import subprocess
    temp = tmp_path / "temp"
    temp.mkdir()
    monkeypatch.setattr(clipedit.tempfile, "tempdir", str(temp))
    there = []

    class Stopped(Exception):
        pass

    def run(args):
        there.extend(name for _f, _d, names in os.walk(temp) for name in names)
        if how == "too slow":
            raise subprocess.TimeoutExpired("ffmpeg", 1)
        if how == "cannot start":
            raise OSError("no")
        if how == "stopped":
            raise Stopped
        return 1, b"no"
    try:
        ok, _why = clipedit.export(clip, _many_rides(), str(tmp_path / "o.mp4"), "exact", FF, run=run)
        assert not ok and how != "stopped"
    except Stopped:
        assert how == "stopped"
    assert there and os.listdir(temp) == [] and not os.path.exists(tmp_path / "o.mp4")


def test_a_short_filter_graph_stays_in_the_command(clip, tmp_path):
    seen = []
    clipedit.export(clip, _many_rides(2), str(tmp_path / "o.mp4"), "exact", FF,
                    run=lambda args: (seen.append(args), (1, b""))[1])
    assert "scale=" in seen[0][seen[0].index("-filter_complex") + 1]


def test_drawings_and_the_gif_palette_survive_a_percent_sign_in_the_temp_folder(clip, tmp_path, monkeypatch):
    """Review fix: ffmpeg read the drawings' PNGs with image2, which takes "%d" in a path (a user name in %TEMP%)
    for a numbered sequence – every clip with a drawing failed."""
    from fogscout import annotate
    odd = tmp_path / "x%dx"
    odd.mkdir()
    monkeypatch.setattr(clipedit.tempfile, "tempdir", str(odd))
    arrow = annotate.Shape("arrow", [(0.1, 0.1), (0.5, 0.5)])
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(1, 2)], shapes=[arrow]), str(tmp_path / "a.mp4"),
                              "exact", FF)
    assert ok, why
    ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(1, 2)], shapes=[arrow]), str(tmp_path / "a.gif"),
                              "gif", FF, gif_h=90)
    assert ok, why
    assert os.listdir(str(odd)) == []                                        # temporary files removed


def test_a_clip_gets_its_name_only_once_it_is_whole(clip, tmp_path):
    """Review fix: ffmpeg wrote straight to the clip's name, so the clips table listed the half-written file (upload,
    delete, preview offered for it). Now it writes "<name>.tmp", which the clips list never takes, and renames it
    after success; a failure leaves nothing; a second save meanwhile picks another name."""
    cdir = tmp_path / "Clips"
    recs = [obsrec.Recording(t=100.0, file=os.path.basename(clip))]
    name = clipedit.clip_name(clip, 1, 3)
    seen = []

    def run(args):
        listed = lambda: sorted(c.file for c in obsrec.list_clips(str(cdir), recs))   # noqa: E731
        seen.append((args[-1], listed()))
        r = subprocess.run(args, capture_output=True, timeout=300)
        seen.append((args[-1], listed()))                                    # written, not yet renamed
        return r.returncode, r.stderr
    for ext, mode, e in ((".mp4", "copy", clipedit.Edit([clipedit.Part(1, 3)])),               # cut()
                         (".mp4", "exact", clipedit.Edit([clipedit.Part(1, 3)], fade_in=0.3)),  # an edit
                         (".gif", "gif", clipedit.Edit([clipedit.Part(1, 3)]))):                # GIF, two runs
        out = clipedit.unique_path(str(cdir), name, ext)
        seen.clear()
        ok, why = clipedit.export(clip, e, out, mode, FF, run=run, gif_h=90)
        assert ok, why
        written = seen[-1][0]
        assert written == out + clipedit.PART_EXT and obsrec.adopt_clip(os.path.basename(written), recs) is None
        assert all(os.path.basename(out) not in listed for _w, listed in seen)   # never listed while written
        assert os.path.getsize(out) > 0 and not os.path.exists(written)
        assert os.path.basename(out) in [c.file for c in obsrec.list_clips(str(cdir), recs)]
    busy = str(cdir / (name + ".mkv" + clipedit.PART_EXT))
    open(busy, "wb").close()                                                 # another save is writing that name
    assert clipedit.unique_path(str(cdir), name, ".mkv").endswith(name + " (2).mkv")
    bad = str(cdir / "bad.mp4")

    def fails(args):
        with open(args[-1], "wb") as f:                                      # ffmpeg wrote a little, then failed
            f.write(b"x")
        return 1, b"boom"
    ok, why = clipedit.cut(clip, 1, 2, bad, "exact", FF, run=fails)
    assert not ok and why == "boom" and not os.path.exists(bad) and not os.path.exists(bad + clipedit.PART_EXT)


# ------------------------------------------------------------------ review fixes (ffmpeg), second pass
def test_many_parts_share_a_few_inputs_and_still_show_the_right_moments(clip, tmp_path):
    """Review fix (second pass): one input per part kept a decoder per part open for the whole run – memory grew with
    every part (measured 3440x1440: 2 parts 1.1 GB, 20 parts 5 GB). Parts one after the other now share an input
    (split, then cut per part: nothing is queued, the gap only decoded), far-apart scenes get one of their own only
    up to MAX_INPUTS (the longest gaps first), and overlapping parts still never share one."""
    import random
    P = clipedit.Part
    seq = [P(1 + 2 * i, 2 + 2 * i) for i in range(20)]
    assert clipedit.part_inputs(seq) == [(1, 40, list(range(20)))]
    far = [P(0, 1), P(30, 31), P(32, 33), P(100, 101), P(300, 301), P(320, 321)]   # gaps 29, 1, 67, 199, 19
    assert clipedit.MAX_INPUTS == 4 and clipedit.JOIN_GAP_S < 19
    assert clipedit.part_inputs(far) == [(0, 1, [0]), (30, 33, [1, 2]), (100, 101, [3]), (300, 321, [4, 5])]
    over = [P(0, 10), P(0, 10), P(2, 4, 0.5), P(11, 12)]                     # a lane is used again once free
    assert clipedit.part_inputs(over) == [(0, 12, [0, 3]), (0, 10, [1]), (2, 4, [2])]
    rnd = random.Random(7)
    for _ in range(300):
        parts = clipedit.clean_parts([P(a, a + rnd.uniform(0.2, 30), rnd.choice(clipedit.SPEEDS))
                                      for a in (rnd.uniform(0, 600) for _i in range(rnd.randint(1, 25)))])
        got = clipedit.part_inputs(parts)
        assert sorted(i for _s, _e, idx in got for i in idx) == list(range(len(parts)))   # each part once
        depth = max(sum(q.start <= p.start < q.end for q in parts) for p in parts)
        assert len(got) <= max(clipedit.MAX_INPUTS, depth)
        for start, end, idx in got:
            # 1.16: the parts come in play order – inside an input they are ordered by their place in the recording
            assert idx == sorted(idx, key=lambda i: (parts[i].start, parts[i].end))
            assert start == parts[idx[0]].start and end == max(parts[i].end for i in idx)
            assert all(parts[a].end <= parts[b].start + 1e-6 for a, b in zip(idx, idx[1:]))   # never overlapping
    seen = []
    parts = [P(0.5 + 1.4 * i, 1.5 + 1.4 * i) for i in range(8)]              # 8 scenes of 1 s, 0.4 s apart
    out = str(tmp_path / "many.mp4")
    ok, why = clipedit.export(clip, clipedit.Edit(parts, fade_in=0.2), out, "exact", FF, run=_recording_run(seen))
    assert ok, why
    [args] = seen
    g = _graph(args)
    assert _inputs(args) == [clip] and "[0:v]split=8" in g and "asplit=8" in g     # one decoder, not eight
    assert g.count("]trim=start=") == 8 and g.count("atrim=start=") == 8
    info = clipedit.probe(out, FF)
    assert info.duration == pytest.approx(8.0, abs=0.15) and info.fps == 30
    src = clipedit.probe(clip, FF)

    def diff(a, b):
        return sum(abs(x - y) for x, y in zip(a.convert("L").tobytes(), b.convert("L").tobytes()))

    def at(t):
        return clipedit.frame_at(clip, t, 180, src, FF)
    for t_out, t_src in ((3.5, 4.7 + 0.5), (6.25, 8.9 + 0.25)):            # part 3 at 0.5 s, part 6 at 0.25 s
        got = clipedit.frame_at(out, t_out, 180, info, FF)
        assert diff(got, at(t_src)) < min(diff(got, at(t_src - 0.6)), diff(got, at(t_src + 0.6)))


def test_a_gif_just_over_the_limit_says_by_how_much(clip, tmp_path):
    """Review fix (second pass): the refusal rounded the length to whole seconds – a 60.3-s GIF read "dieser Clip
    60 s", exactly the limit. Rounded up to a tenth now."""
    long = clipedit.Info(duration=600, width=320, height=180, fps=30, audio_tracks=1)
    for end, shown in ((70.06, "60.1"), (70.3, "60.3"), (70.5, "60.5")):
        calls = []
        ok, why = clipedit.export(clip, clipedit.Edit([clipedit.Part(10, end)]), str(tmp_path / "x.gif"), "gif", FF,
                                  run=calls.append, info=long)
        assert not ok and calls == [] and f"dieser Clip {shown} s" in why, why


def test_a_clip_left_as_tmp_by_a_quit_gets_its_name_or_goes(clip, tmp_path):
    """Review fix (second pass): ffmpeg writes "<clip>.tmp" and the save renames it – a quit or an update restart
    mid-save (the save thread gone, ffmpeg finishing on its own) left the finished clip as an invisible ".tmp" for
    good. The recorder looks for such files of ours nobody writes any more: whole → named and listed, cut short →
    removed; someone else's file, a save still running and a file written a moment ago stay untouched."""
    folder = str(tmp_path)
    cdir = obsrec.clips_dir(folder)
    os.makedirs(cdir)
    recs = [obsrec.Recording(t=100.0, file=os.path.basename(clip))]
    obsrec.save_index(folder, recs)

    def named(a, b, ext=".mp4"):
        return os.path.join(cdir, clipedit.clip_name(clip, a, b) + ext)

    def dies(args):                                                          # the program quits after ffmpeg
        r = subprocess.run(args, capture_output=True, timeout=300)
        if args[-1].endswith(obsrec.PART_EXT):                               # (a GIF's palette run before)
            assert obsrec.part_key(args[-1]) in obsrec.PARTS_WRITING          # a running save is known
            raise SystemExit
        return r.returncode, r.stderr
    for out, mode in ((named(1, 3), "exact"), (named(4, 6, ".gif"), "gif")):
        with pytest.raises(SystemExit):
            clipedit.export(clip, clipedit.Edit([clipedit.Part(1, 3)], fade_in=0.3), out, mode, FF, run=dies, gif_h=90)
        assert os.path.getsize(out + obsrec.PART_EXT) > 0 and not os.path.exists(out)
    assert not obsrec.PARTS_WRITING and obsrec.list_clips(cdir, recs) == []
    mp4 = open(named(1, 3) + obsrec.PART_EXT, "rb").read()
    gif = open(named(4, 6, ".gif") + obsrec.PART_EXT, "rb").read()
    assert obsrec.whole(named(1, 3) + obsrec.PART_EXT) and obsrec.whole(named(4, 6, ".gif") + obsrec.PART_EXT)
    files = {named(7, 9) + obsrec.PART_EXT: mp4[:len(mp4) // 2],               # ffmpeg killed: cut short
             named(9, 11, ".gif") + obsrec.PART_EXT: gif[:-1],
             os.path.join(cdir, "holiday.mp4" + obsrec.PART_EXT): mp4,          # someone else's
             named(2, 4) + obsrec.PART_EXT: mp4,                                # a save of this process writes it
             named(3, 5) + obsrec.PART_EXT: mp4,                                # written a moment ago
             named(5, 7): mp4, named(5, 7) + obsrec.PART_EXT: mp4}               # the name is taken meanwhile
    for p, data in files.items():
        with open(p, "wb") as f:
            f.write(data)
    assert obsrec.whole(named(7, 9) + obsrec.PART_EXT) is False and obsrec.whole(named(9, 11, ".gif")
                                                                                 + obsrec.PART_EXT) is False
    assert obsrec.whole(clip) is None and obsrec.whole(str(tmp_path / "gone.mp4")) is None
    old = time.time() - obsrec.PART_STALE_S - 60
    for p in os.listdir(cdir):
        if p.endswith(obsrec.PART_EXT) and p != os.path.basename(named(3, 5)) + obsrec.PART_EXT:
            os.utime(os.path.join(cdir, p), (old, old))
    busy = obsrec.part_key(named(2, 4) + obsrec.PART_EXT)
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))
    r.folder = lambda: folder
    obsrec.PARTS_WRITING.add(busy)
    try:
        r._settle_parts()
        r._settle_parts()                                                    # once a PARTS_CHECK_S
    finally:
        obsrec.PARTS_WRITING.discard(busy)
    given = sorted({d["file"] for k, d in posted if k == "changed" and d.get("what") == "clip"})
    expect = sorted(os.path.basename(p) for p in (named(1, 3), named(4, 6, ".gif"),
                                                  named(5, 7)[:-len(".mp4")] + " (2).mp4"))
    assert given == expect
    assert sorted(os.listdir(cdir)) == sorted(expect + [obsrec.CLIPS_INDEX,
        os.path.basename(named(5, 7)), "holiday.mp4" + obsrec.PART_EXT,
        os.path.basename(named(2, 4)) + obsrec.PART_EXT, os.path.basename(named(3, 5)) + obsrec.PART_EXT])
    listed = {c.file: c for c in obsrec.list_clips(cdir, recs)}
    assert set(expect) <= set(listed) and not any(listed[n].adopted for n in expect)        # FSC-0087: in the index now


def test_a_finished_clip_is_renamed_again_when_the_drive_holds_it_for_a_moment(clip, tmp_path, monkeypatch):
    """Review note (second pass): a virus scanner may hold a new file for a moment on Windows – the rename after the
    encode failed once and the whole encode was deleted. It is tried again for a moment now; a rename that keeps
    failing still leaves no half file behind."""
    real, fails = os.replace, []

    def held(src, dst):
        if src.endswith(clipedit.PART_EXT) and len(fails) < 2:
            fails.append(src)
            raise PermissionError(32, "used by another process")
        return real(src, dst)
    monkeypatch.setattr(clipedit.time, "sleep", lambda _s: None)
    monkeypatch.setattr(os, "replace", held)
    out = str(tmp_path / "a.mp4")
    ok, why = clipedit.cut(clip, 1, 2, out, "copy", FF)
    assert ok, why
    assert len(fails) == 2 and os.path.getsize(out) > 0 and not os.path.exists(out + clipedit.PART_EXT)

    def never(src, dst):
        raise PermissionError(32, "used by another process")
    monkeypatch.setattr(os, "replace", never)
    out = str(tmp_path / "b.mp4")
    ok, why = clipedit.cut(clip, 1, 2, out, "copy", FF)
    assert not ok and "another process" in why
    assert not os.path.exists(out) and not os.path.exists(out + clipedit.PART_EXT)


# ------------------------------------------------------------------ 1.16: the timeline's needs
def test_parts_keep_their_play_order_and_still_share_inputs(clip, tmp_path):
    """1.16 (the editor's timeline: clips can be moved): a part from later in the recording may play first. The
    inputs are grouped by where the parts lie in the recording; the concat follows the play order."""
    later_first = [clipedit.Part(8, 10), clipedit.Part(1, 3)]
    assert clipedit.part_inputs(later_first) == [(1, 10, [1, 0])]           # one input, both parts from it
    info = clipedit.Info(12, 320, 180, 30, 1)
    g, _v, _a, _e = clipedit.edit_graph(clipedit.Edit(later_first), info)
    assert "[sv0]trim=start=7.000:end=9.000000[vt0]" in g and "[sv1]trim=start=0.000:end=2.000000[vt1]" in g
    assert "[vf0][af0][vf1][af1]concat=n=2" in g                            # part 0 (8–10 s) plays first
    out = str(tmp_path / "reordered.mp4")
    ok, why = clipedit.export(clip, clipedit.Edit(later_first), out, "exact", FF)
    assert ok, why
    assert clipedit.probe(out, FF).duration == pytest.approx(4.0, abs=0.3)


def test_the_waveform_follows_the_sound_and_the_preview_sound_takes_tempo_and_volume(clip, tmp_path):
    wave = clipedit.waveform(clip, 12.0, FF)
    assert 12 * clipedit.WAVE_PER_S - 2 <= len(wave) <= 12 * clipedit.WAVE_PER_S + 2
    assert max(wave) == pytest.approx(1.0, abs=0.05) and min(wave) >= 0.0       # a steady sine: all loud
    assert clipedit.waveform(str(tmp_path / "missing.mkv"), 12.0, FF) == []
    wav = clipedit.sound_wav(clip, 1.0, 3.0, FF, speed=2.0)
    assert wav is not None
    try:
        assert 1.0 * 44100 * 4 * 0.8 < os.path.getsize(wav) < 1.0 * 44100 * 4 * 1.2 + 100   # half as long at ×2
    finally:
        os.remove(wav)
    assert clipedit.sound_wav(clip, 1.0, 3.0, FF, volume=0.0) is None
    quiet = clipedit.sound_wav(clip, 1.0, 2.0, FF, volume=0.25)
    loud = clipedit.sound_wav(clip, 1.0, 2.0, FF)
    try:
        import wave
        import numpy as np

        def peak(path):
            with wave.open(path, "rb") as w:                          # ffmpeg's WAV has a LIST chunk: not 44 bytes
                return np.abs(np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)).max()
        assert peak(quiet) == pytest.approx(peak(loud) * 0.25, rel=0.1)
    finally:
        os.remove(quiet)
        os.remove(loud)


def test_the_frame_player_runs_faster_at_a_higher_tempo(clip, monkeypatch):
    info = clipedit.probe(clip, FF)
    # the player's own clock: it moves on only while the player waits for a picture's moment (a real one also counts
    # what ffmpeg and a busy PC take – the test then measured those)
    now = [100.0]
    monkeypatch.setattr(clipedit, "time", types.SimpleNamespace(monotonic=lambda: now[0]))

    class Stop(threading.Event):
        def wait(self, timeout=None):
            now[0] += timeout
            return self.is_set()
    seen, ended = [], threading.Event()
    pl = clipedit.FramePlayer(clip, 0.0, info, lambda t, img: seen.append((t, now[0])), ended.set, end=2.0,
                              ffmpeg=FF, speed=4.0)
    pl._stop = Stop()
    pl.start()
    assert ended.wait(BRAKE_S)
    assert seen and seen[-1][0] >= 1.5
    assert seen[-1][1] - seen[0][1] == pytest.approx((seen[-1][0] - seen[0][0]) / 4)   # 2 s of source in half a second


def _fed(monkeypatch, costs):
    """The player fed with pictures that take ``costs`` seconds each to make, on a clock of its own → it, [(its time, the clock)]."""
    now, read, left = [100.0], [100.0], list(costs)
    monkeypatch.setattr(clipedit, "time", types.SimpleNamespace(monotonic=lambda: now[0]))
    monkeypatch.setattr(clipedit.subprocess, "Popen", lambda *_a, **_k: types.SimpleNamespace(
        stdout=None, kill=lambda: None, wait=lambda _s: None))

    class Stop(threading.Event):
        def wait(self, timeout=None):
            now[0] += timeout
            return self.is_set()

    class Fed(clipedit.FramePlayer):
        def _read(self, n):
            if not left:
                return b""
            now[0] = max(now[0], read[0] + left.pop(0))        # ffmpeg makes the next one while the player waits
            read[0] = now[0]
            return bytes(n)
    seen = []
    pl = Fed("a.mkv", 0.0, clipedit.Info(len(costs) / 30, 64, 36, 30.0, 0), lambda t, img: seen.append((t, now[0])), lambda: None,
             ffmpeg="ffmpeg")
    pl._stop = Stop()
    pl.run()
    return pl, seen


@pytest.mark.parametrize("pace", [0.95, 0.5, 0.25])
def test_the_picture_goes_on_when_ffmpeg_is_slower_than_real_time(monkeypatch, pace):
    """FSC-0130: more slowly, up to the end, and it never stands still for long."""
    pl, seen = _fed(monkeypatch, [1 / 30 / pace] * 120)
    assert pl.slow and len(seen) >= 100 and seen[-1][0] == pl.position == pytest.approx(119 / 30)
    assert max(b[1] - a[1] for a, b in zip(seen, seen[1:])) <= pl.PATIENCE_S + 2 / 30 / pace
    late = [k for k, (a, b) in enumerate(zip(seen, seen[1:])) if b[0] - a[0] > 1.5 / 30]
    assert len(late) == 1                                                     # left out once, then every picture is shown
    assert seen[-1][1] - seen[0][1] == pytest.approx(119 / 30 / pace, abs=0.1)     # as fast as they come


@pytest.mark.parametrize("stall", [0.3, 1.5])
def test_a_single_stall_of_the_picture_is_caught_up(monkeypatch, stall):
    """… and it is in time with the sound again."""
    pl, seen = _fed(monkeypatch, [1 / 300] * 40 + [stall] + [1 / 90] * 200)
    assert not pl.slow and seen[-1][0] == pytest.approx(240 / 30)
    assert seen[-1][1] - seen[0][1] == pytest.approx(240 / 30, abs=0.001)
    assert 241 - len(seen) <= stall * 30 * 1.5 + 2                            # what it had to leave out for that


def test_a_player_in_time_shows_every_picture(monkeypatch):
    pl, seen = _fed(monkeypatch, [1 / 30 / 1.1] * 120)
    assert not pl.slow and len(seen) == 120 and seen[-1][1] - seen[0][1] == pytest.approx(119 / 30)


def test_a_closed_editor_stops_its_ffmpeg_analysis_and_leaves_no_process(clip, monkeypatch):
    """1.16.2 (A16): levels and waveform ran ffmpeg with subprocess.run – a closed editor waited for it up to 180 /
    300 s. _run_cancellable ends it when ``cancel`` is set and reaps it; the results are the same as before."""
    started = []
    real, here = subprocess.Popen, threading.current_thread()

    def popen(*a, **k):
        p = real(*a, **k)
        if threading.current_thread() is here:       # not the look for encoders a window of an earlier test began
            started.append(p)
        return p

    monkeypatch.setattr(clipedit.subprocess, "Popen", popen)
    cancel = threading.Event()
    forever = [FF, "-hide_banner", "-loglevel", "error", "-re", "-f", "lavfi", "-i", "anullsrc", "-f", "null", "-"]
    threading.Timer(0.3, cancel.set).start()
    assert clipedit._run_cancellable(forever, 600, cancel) is None              # a run that would never end
    assert started[-1].poll() is not None                                      # killed and reaped, not left running
    assert clipedit._run_cancellable(forever, 0.5) is None and started[-1].poll() is not None   # too slow: same
    cancel.clear()
    assert len(clipedit.waveform(clip, 12.0, FF, cancel=cancel)) >= 12 * clipedit.WAVE_PER_S - 2   # not set: as before
    assert all(p.poll() is not None for p in started)
    assert clipedit._run_cancellable([os.path.join("no", "such", "ffmpeg")], 5) is None


def test_a_burst_gives_frame_at_s_pictures_in_one_run(clip):
    """1.40: frames_from reads several pictures in one ffmpeg run – each the very picture frame_at gives for its
    frame (the first = frame_at(t)), keyed by frame_key; a stop ends it."""
    info = clipedit.probe(clip, FF)
    got = list(clipedit.frames_from(clip, 2.5, 5, 54, info, FF))
    assert [k for k, _img in got] == [75, 76, 77, 78, 79] and clipedit.frame_key(2.5, 30) == 75
    for k, img in got:
        assert img.tobytes() == clipedit.frame_at(clip, k / 30, 54, info, FF).tobytes(), k
    assert clipedit.frame_key(2.51, 30) == 76 and clipedit.frame_key(0.0, 30) == 0
    assert list(clipedit.frames_from(clip, 2.5, 5, 54, info, FF, stop=lambda: True)) == []
    assert list(clipedit.frames_from(clip, 2.5, 0, 54, info, FF)) == []


def test_the_time_an_export_may_take_grows_with_its_length():
    """1.50.6 (review): one fixed hour ended the export of a long recording with nothing saved."""
    assert clipedit.export_timeout(30) == clipedit.EXPORT_MIN_S == 3600.0
    assert clipedit.export_timeout(4 * 3600) == 4 * 3600 * clipedit.EXPORT_PER_SECOND > 3600.0
    assert clipedit.export_timeout(None) == clipedit.export_timeout("x") == clipedit.export_timeout(-5) == 3600.0


def test_part_frames_follow_the_timeline_within_half_a_frame():
    """1.55.8 (E-3): the frames each part fills, rounded from the running sum of the timeline – however many parts,
    the clip is the timeline's length within half a frame; every part keeps at least one frame."""
    parts = [clipedit.Part(i * 0.37, i * 0.37 + 0.31, 1.5) for i in range(30)]
    counts = clipedit.part_frames(parts, 30.0)
    assert sum(counts) == round(clipedit.Edit(parts).seconds() * 30) == 186 and set(counts) <= {6, 7}
    assert clipedit.part_frames([clipedit.Part(0, 2), clipedit.Part(5, 5, hold=1.3)], 30.0) == [60, 39]
    assert clipedit.part_frames([clipedit.Part(0, 0.1, 4.0)] * 3, 30.0) == [1, 1, 1]       # shorter than a frame
    for fps in (25.0, 29.97, 60.0):
        many = [clipedit.Part(0, 0.1 + k * 0.013, (0.5, 1.5, 4.0)[k % 3]) for k in range(50)]
        assert abs(sum(clipedit.part_frames(many, fps)) / fps - clipedit.Edit(many).seconds()) <= 0.5 / fps


def _stream_seconds(path, which):
    e = subprocess.run([FF, "-hide_banner", "-i", path, "-map", which, "-f", "null", "-"], capture_output=True,
                       timeout=120).stderr.decode()
    h, m, s = re.findall(r"time=(\d+):(\d+):([\d.]+)", e)[-1]
    return int(h) * 3600 + int(m) * 60 + float(s)


def test_many_short_fast_parts_end_with_the_timeline_and_the_fade(clip, tmp_path):
    """1.55.8 (E-3): 30 parts of 0.31 s at ×1.5 – each cut to whole frames, then tempo, then concat – came out
    6.33 s for a 6.2-s timeline and the last frames of the 0.5-s fade-out were black (the fade ended before the
    file). Now the file has the timeline's frames and the fade ends on the last one."""
    e = clipedit.Edit([clipedit.Part(i * 0.37, i * 0.37 + 0.31, 1.5) for i in range(30)], fade_out=0.5)
    out = str(tmp_path / "drift.mp4")
    ok, why = clipedit.export(clip, e, out, "exact", FF)
    assert ok, why
    p = subprocess.run([FF, "-hide_banner", "-i", out, "-vf", "signalstats,metadata=print:key=lavfi.signalstats.YAVG",
                        "-f", "null", "-"], capture_output=True, timeout=120).stderr.decode()
    yavg = [float(v) for v in re.findall(r"YAVG=([\d.]+)", p)]
    assert len(yavg) == round(e.seconds() * 30) == 186                         # the timeline's frames, no more
    assert abs(_stream_seconds(out, "0:a:0") - e.seconds()) <= 1 / 30 + 0.025  # sound as long (AAC frames)
    assert yavg[-1] > 18 and yavg[-2] > yavg[-1]                               # still fading on the last frame
    assert yavg[-1] < yavg[-16] < yavg[-30]


def test_the_preview_sound_comes_in_pieces_one_after_the_other():
    """1.55.8 (P-1): the sound of a long stretch is made in pieces – a short first one (the picture waits for it), then
    longer ones – edge to edge, on the millisecond, each with its output time; backwards stays one piece."""
    chunks = clipedit.sound_chunks(100.0, 1300.0)
    assert chunks[0] == (100.0, 100.0 + clipedit.SOUND_FIRST_S, 0.0)
    assert all(a == pb for (_a0, pb, _o0), (a, _b, _o) in zip(chunks, chunks[1:]))          # no gap, no overlap
    assert chunks[-1][1] == 1300.0 and all(b - a <= clipedit.SOUND_CHUNK_S + clipedit.SOUND_TAIL_S
                                           for a, b, _o in chunks)
    assert [o for _a, _b, o in chunks] == pytest.approx([a - 100.0 for a, _b, _o in chunks])
    fast = clipedit.sound_chunks(0.0, 100.0, speed=2.0)                  # output seconds: the pieces are twice the source
    assert fast[0][:2] == (0.0, 30.0) and fast[1][2] == pytest.approx(15.0)
    assert clipedit.sound_chunks(0.0, 17.0) == [(0.0, 17.0, 0.0)]        # a short tail rides with the piece before
    assert clipedit.sound_chunks(0.0, 600.0, reverse=True) == [(0.0, 600.0, 0.0)]
    assert clipedit.sound_chunks(5.0, 5.0) == [] and clipedit.sound_chunks(0.0, 4.0) == [(0.0, 4.0, 0.0)]
    odd = clipedit.sound_chunks(0.0123, 9.87, first=1.0, rest=2.0, tail=0.3)
    assert all(round(b, 3) == b for _a, b, _o in odd) and odd[-1][1] == 9.87


def _pcm(path):
    import array
    import wave
    with wave.open(path, "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (44100, 2, 2)
        data = array.array("h", w.readframes(w.getnframes()))
    return data[0::2]                                                       # the left channel


def test_the_pieces_of_the_sound_line_up_with_the_whole_stretch(tmp_path):
    """1.55.8 (P-1): each piece, read back, holds exactly the samples the whole stretch has at its output time – laid
    one after the other at their offsets, the sound runs on as one WAV would (no shift at the edges)."""
    src = str(tmp_path / "noise.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc=duration=12:size=160x90:rate=30", "-f", "lavfi", "-i",
                    "anoisesrc=d=12:c=pink:r=48000:a=0.5:s=7", "-c:v", "libx264", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", src], check=True, timeout=120)
    whole = clipedit.sound_wav(src, 1.0, 10.0, FF)
    chunks = clipedit.sound_chunks(1.0, 10.0, first=1.5, rest=2.5, tail=0.5)
    pieces = [clipedit.sound_wav(src, a, b, FF) for a, b, _o in chunks]
    try:
        full = _pcm(whole)
        assert len(chunks) == 4 and abs(len(full) - 9.0 * 44100) <= 64
        total = 0
        for (a, b, off), wav in zip(chunks, pieces):
            got = _pcm(wav)
            assert abs(len(got) - (b - a) * 44100) <= 64, (a, b, len(got))
            at = round(off * 44100)
            probe = got[2000:6000]                                         # inside the piece (resampler edges)
            errs = {lag: sum(abs(x - y) for x, y in zip(probe, full[at + 2000 + lag:at + 6000 + lag]))
                    for lag in range(-40, 41)}
            best = min(errs, key=errs.get)
            assert abs(best) <= 1 and errs[best] < 0.1 * errs[20], (off, best)   # where the whole one has it
            total += len(got)
        assert abs(total - len(full)) <= 64 * len(chunks)
        for a, b, _off in clipedit.sound_chunks(1.0, 10.0, 2.0, first=1.5, rest=2.5, tail=0.5):   # ×2: atempo
            fast = clipedit.sound_wav(src, a, b, FF, speed=2.0)
            pieces.append(fast)
            assert abs(len(_pcm(fast)) - (b - a) / 2.0 * 44100) <= 0.015 * 44100       # its output length
    finally:
        for w in [whole, *pieces]:
            if w:
                os.remove(w)


def test_waveform_and_track_levels_are_kept_until_the_recording_changes(four_track, tmp_path, monkeypatch):
    """1.55.8: reopening a long recording decoded its whole sound again for the waveform and the track levels (a
    10-min file with four tracks: ~0.5 s + ~1.8 s each time). Now both are kept under the data folder, named by the
    recording's quick fingerprint, its mtime and the parameters – the second opening reads them; a changed file, a
    broken cache file or an analysis that failed or was cancelled is never taken (or kept); unused ones are pruned."""
    import shutil
    from fogscout import thumbs
    rec = str(tmp_path / "round.mkv")
    shutil.copyfile(four_track, rec)
    cache = str(tmp_path / "data" / "cache" / "analysis")
    wave = clipedit.waveform(rec, 6.0, FF, cache_dir=cache)
    levels = clipedit.track_levels(rec, 4, FF, cache_dir=cache)
    assert len(wave) >= 6 * clipedit.WAVE_PER_S - 2 and set(levels) == {0, 1, 2, 3}
    files = sorted(os.listdir(cache))
    assert len(files) == 2 and files[0].startswith("levels-") and files[1].startswith("wave-")
    runs = []
    real = clipedit._run_cancellable
    monkeypatch.setattr(clipedit, "_run_cancellable", lambda *a, **k: runs.append(a) or real(*a, **k))
    assert clipedit.waveform(rec, 6.0, FF, cache_dir=cache) == wave                    # read back, no ffmpeg
    assert clipedit.track_levels(rec, 4, FF, cache_dir=cache) == levels and runs == []
    assert clipedit.waveform(rec, 6.0, FF, per_s=10, cache_dir=cache) != wave and len(runs) == 1   # other bins
    with open(rec, "ab") as fh:                                                         # the recording changes
        fh.write(b"\0" * 16)
    clipedit.track_levels(rec, 4, FF, cache_dir=cache)
    assert len(runs) == 2 and len(os.listdir(cache)) == 4
    for name in os.listdir(cache):                                                      # broken entries: anew
        with open(os.path.join(cache, name), "w", encoding="utf-8") as fh:
            fh.write("[\"x\"")
    assert clipedit.track_levels(rec, 4, FF, cache_dir=cache) == pytest.approx(levels) and len(runs) == 3
    assert clipedit.track_levels(rec, 4, FF, cache_dir=cache) == pytest.approx(levels) and len(runs) == 3   # mended
    other = str(tmp_path / "other.mkv")
    shutil.copyfile(four_track, other)
    os.utime(other, ns=(1, 1))
    cancel = threading.Event()
    cancel.set()
    clipedit.waveform(other, 6.0, FF, cancel=cancel, cache_dir=cache)                  # closed meanwhile: not kept
    monkeypatch.setattr(clipedit, "_run_cancellable", lambda *a, **k: None)            # failed / cancelled
    assert clipedit.waveform(other, 6.0, FF, cache_dir=cache) == []
    assert clipedit.track_levels(other, 4, FF, cache_dir=cache) == {} and len(os.listdir(cache)) == 4
    monkeypatch.setattr(clipedit, "_run_cancellable", real)
    assert clipedit.waveform(rec, 6.0, FF, cache_dir=None) == wave                      # no folder: as before
    old = os.path.join(cache, sorted(os.listdir(cache))[0])
    os.utime(old, (1, 1))
    os.makedirs(os.path.join(cache, "keep.png"))                                        # never anything but ours
    assert thumbs.prune(cache, exts=(".json",)) == 1 and not os.path.exists(old)


# ---- "Marken als einzelne Clips speichern"
def test_each_mark_becomes_the_stretch_up_to_it_as_long_as_the_instant_clip():
    spans = clipedit.mark_spans([5.0, 1.0, 0.3, 5.0, 11.5, 20.0, True, "x"], 3, duration=12.0)
    # 0.3 s is too short; 5.0 once; 20.0 lies behind the end of the file: up to the end
    assert spans == [(0.0, 1.0), (2.0, 5.0), (8.5, 11.5), (9.0, 12.0)]
    assert clipedit.mark_spans([40.0], 30) == [(10.0, 40.0)]                 # length unknown: as marked
    assert clipedit.mark_spans([], 30) == []


def test_marks_are_cut_one_clip_each_and_a_second_run_makes_only_what_is_missing(clip, tmp_path):
    cdir = str(tmp_path / "Clips")
    spans = clipedit.mark_spans([3.0, 9.0], 2, duration=12.0)
    seen = []
    res = clipedit.cut_marks(clip, spans, cdir, progress=lambda d, n: seen.append((d, n)))
    assert [(os.path.basename(o), s, e, st) for o, s, e, st, _err in res] == [
        ("2026-10-17 21-40 Coal Tower – Nurse – Clip 0m01s-0m03s.mp4", 1.0, 3.0, "made"),
        ("2026-10-17 21-40 Coal Tower – Nurse – Clip 0m07s-0m09s.mp4", 7.0, 9.0, "made")]
    assert seen == [(1, 2), (2, 2)]
    assert sorted(os.listdir(cdir)) == sorted(os.path.basename(o) for o, *_r in res)      # no .tmp left
    for out, *_r in res:
        info = clipedit.probe(out)
        assert info.ok and 1.5 <= info.duration <= 3.5                   # copy mode: from the key frame before
        assert obsrec.adopt_clip(os.path.basename(out), []) is not None   # a name the clips list knows as ours
    os.remove(res[0][0])                                                  # the user deleted one clip
    again = clipedit.cut_marks(clip, spans, cdir)
    assert [st for *_r, st, _err in again] == ["made", "there"]
    stop = threading.Event()
    stop.set()
    assert clipedit.cut_marks(clip, spans, cdir, cancel=stop) == []       # cancelled before the first cut


def _tone(path, track, hz):
    """How loud ``hz`` is in the audio track ``track`` of ``path`` (RMS, 0 to 1)."""
    import numpy
    raw = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-i", path, "-map", f"0:a:{track}", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = numpy.frombuffer(raw, "f4")
    return abs(numpy.dot(x, numpy.exp(-2j * numpy.pi * hz * numpy.arange(len(x)) / 8000))) / max(1, len(x))


TONES = {"dbd": 300, "discord": 700, "mic": 1100, "other": 1700}


@pytest.fixture(scope="module")
def voices(tmp_path_factory):
    """A round with the mix and a tone for each source behind it."""
    out = str(tmp_path_factory.mktemp("voices") / "2026-10-17 21-40 Coal Tower.mkv")
    tones = [a for hz in TONES.values() for a in ("-f", "lavfi", "-i", f"sine=frequency={hz}:duration=8")]
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=8:size=160x90:rate=30", *tones,
                    "-filter_complex", "[1:a][2:a][3:a][4:a]amix=inputs=4:normalize=0[m]", "-map", "0:v", "-map", "[m]",
                    "-map", "1:a", "-map", "2:a", "-map", "3:a", "-map", "4:a", "-c:v", "libx264", "-g", "30", "-c:a", "aac", out], check=True)
    return out


@pytest.mark.parametrize("mask", [0b11111, obsrec.Named((obsrec.MIX, "dbd", "discord", "mic", "other"))], ids=["obs", "own"])
@pytest.mark.parametrize("choice", [("dbd",), ("dbd", "mic"), ("dbd", "discord", "mic", "other"), ()])
def test_mark_clips_have_the_chosen_sound_only(voices, tmp_path, mask, choice):
    """FSC-0143: they had the recording's first track, which is everything – Discord and the microphone also where they are off."""
    info = clipedit.probe(voices)
    sound, said = obsrec.chosen_sound(info.audio_tracks, choice, mask)
    [(out, _s, _e, state, err)] = clipedit.cut_marks(voices, [(2.0, 5.0)], str(tmp_path), sound=sound)
    assert state == "made", err
    got = clipedit.probe(out)
    if not choice:
        assert got.audio_tracks == 0 and not said["quiet"]
        return
    heard = {s for s, hz in TONES.items() if _tone(out, 0, hz) > 0.01}
    assert heard == set(choice) and said["mix"] is True and not said["quiet"] and 2.5 <= got.duration <= 4.5
    if isinstance(mask, obsrec.Named):                                       # what is off is not in the file at all
        assert got.audio_tracks == (1 if len(choice) == 1 else 1 + len(choice)) == len(said["own"])


def test_the_chosen_sound_of_a_clip():
    """What cannot be told apart is silent and the entry says so; with everything wanted one track is as good as five."""
    everything = ("dbd", "discord", "mic", "other")
    (maps, _codec), said = obsrec.chosen_sound(1, ("dbd",), 1)
    assert "[0:a:0]volume=0[aout]" in maps and said["quiet"] and not said["mix"]
    assert obsrec.chosen_sound(1, everything, 1)[0][0] == ["-map", "0"] and not obsrec.chosen_sound(1, everything, None)[1]["quiet"]
    assert obsrec.chosen_sound(3, ("dbd",), None)[1]["quiet"]                # tracks nobody noted
    assert not obsrec.chosen_sound(0, ("dbd",), 1)[1]["quiet"]               # a recording without sound
    (maps, _codec), said = obsrec.chosen_sound(2, ("mic",), obsrec.Named(("dbd", "discord")))
    assert maps == ["-map", "0:v", "-an"] and said["quiet"] and said["own"] == []
    assert obsrec.chosen_sound(3, ("dbd",), obsrec.Named())[0][0] == ["-map", "0:v", "-an"]       # not known: nothing of it


def test_a_key_frame_is_read_with_one_thread():
    """The strip reads 12 at once: each took room for the pictures of every core. An exact picture is decoded up to: as ffmpeg chooses."""
    asked, info = [], clipedit.Info(60.0, 2560, 1440, 60.0, 1)
    for keyframe in (True, False):
        clipedit.frame_at("a.mkv", 7.5, 54, info, "ffmpeg", keyframe=keyframe, run=asked.append)
    at = asked[0].index("-threads")
    assert asked[0][at + 1] == "1" and at < asked[0].index("-i") and "-threads" not in asked[1]      # before -i: the decoder's


# ---- CR-005 (code review): the export queue and the playback threads
def test_a_name_reserved_by_a_queued_export_is_not_given_twice(tmp_path):
    first = clipedit.unique_path(str(tmp_path), "clip", ".mp4")
    second = clipedit.unique_path(str(tmp_path), "clip", ".mp4", taken=[first])
    assert first != second and second.endswith("clip (2).mp4")


def test_a_late_sound_of_an_earlier_playback_is_dropped(monkeypatch):
    pytest.importorskip("PySide6")
    from types import SimpleNamespace
    from fogscout import qt_clip
    dropped, ran = [], []
    s = SimpleNamespace(playing=True, player=None, _seg=(5.0, 9.0, 1.0, 0.0), _chunk_round=2,
                        _drop_wav=dropped.append, _play_wav=lambda w: None, _run_player=ran.append,
                        _fetch_chunk=lambda i: None, _wav=None)
    qt_clip.ClipBase._sound_ready(s, "old.wav", 5.0, 1)            # play – stop – play at the same second
    assert dropped == ["old.wav"] and ran == []
    qt_clip.ClipBase._sound_ready(s, "new.wav", 5.0, 2)
    assert s._wav == "new.wav" and ran == [s._seg]


def test_the_sound_starts_with_the_first_picture_of_its_own_player():
    """1.57.203: PlaySound came before ffmpeg had even started – the sound ran ahead of the picture by that start."""
    pytest.importorskip("PySide6")
    from types import SimpleNamespace
    from fogscout import qt_clip
    played, fetched = [], []
    s = SimpleNamespace(playing=True, player=None, _seg=(5.0, 9.0, 1.0, 0.0), _chunk_round=1, _wav=None, _sound_t0=0.0,
                        _drop_wav=lambda w: None, _play_wav=played.append, _fetch_chunk=fetched.append, _sound_say=lambda: None)
    s._run_player = lambda seg: setattr(s, "player", SimpleNamespace())
    qt_clip.ClipBase._sound_ready(s, "a.wav", 5.0, 1)
    qt_clip.ClipBase._sound_start(s)                                 # a late picture of the player before
    assert played == [] and fetched == []
    s.player.pictured = True
    qt_clip.ClipBase._sound_start(s)
    qt_clip.ClipBase._sound_start(s)                                 # every further picture: nothing more
    assert played == ["a.wav"] and fetched == [1] and s._sound_t0 > 0


def test_the_tile_player_plays_the_whole_sound_and_shows_the_picture_before_the_strip_is_read(four_track, tmp_path):
    """1.57.203: above the tiles the export mix does not apply (its controls are not there), and the loading screen
    goes with the first picture; the compact editor keeps both."""
    pytest.importorskip("PySide6.QtWidgets")
    from fogscout import qt_clip, qt_window
    qt_window.application()
    off = {"dbd": False, "discord": False, "mic": False}
    for player in (True, False):
        win = qt_clip.ClipWindow(four_track, [], str(tmp_path), sound=False, compact=True, player_only=player, mix_on=off)
        try:
            assert (win.mix() is None) == player
            win._load_state["strip"] = False
            win._loaded("frame")
            assert win.loading.finished == player
        finally:
            win.close()


def test_a_player_reports_its_own_end_not_the_current_players(monkeypatch):
    pytest.importorskip("PySide6")
    from types import SimpleNamespace
    from fogscout import qt_clip
    made, ended = [], []

    class Player:
        def __init__(self, path, start, info, on_frame, on_end, **kw):
            self.on_end = on_end
            made.append(self)

        def start(self):
            pass
    monkeypatch.setattr(qt_clip.clipedit, "FramePlayer", Player)
    s = SimpleNamespace(bridge=SimpleNamespace(played=SimpleNamespace(emit=lambda *a: None),
                                               ended=SimpleNamespace(emit=ended.append)),
                        _play_vf=lambda part, start, at: "", _play_hides=lambda part, start: "", _src_path=lambda part: "a.mkv",
                        _src_info=lambda part: None, ffmpeg="ffmpeg", _play_size=lambda part: None, player=None,
                        _held_since=lambda seg: 0.0, _short_view=False, _fit_shown=lambda part: None)
    qt_clip.ClipBase._run_player(s, (0.0, 5.0, 1.0, 0.0))
    qt_clip.ClipBase._run_player(s, (5.0, 9.0, 1.0, 0.0))
    made[0].on_end()                                                # the old player's thread ends late
    assert ended == [made[0]] and s.player is made[1]


# ---- CR-012 (code review)
def test_a_censor_box_that_ended_before_the_cut_neither_reencodes_nor_flashes(tmp_path):
    seen = []

    def run(args):
        seen.append(args)
        open(args[-1], "wb").write(b"x")
        return 0, b""
    src = tmp_path / "a.mkv"
    src.write_bytes(b"x")
    info = clipedit.Info(duration=100.0, width=1920, height=1080, fps=30.0)
    ok, _why = clipedit.cut(str(src), 50.0, 60.0, str(tmp_path / "o.mkv"), "copy", ffmpeg="ffmpeg", run=run,
                            info=info, censor=[[0.1, 0.1, 0.2, 0.2, 10.0, 20.0]])
    assert ok and "-filter_complex" not in seen[0] and "copy" in seen[0]            # stays a stream copy
    graph = clipedit.censor_graph([[0.1, 0.1, 0.2, 0.2, 10.0, 20.0], [0.1, 0.1, 0.2, 0.2]], "black", 100, 100,
                                  base=50.0)
    assert graph.count("drawbox") == 1 and "between(t,0.000,0.000)" not in graph


def test_a_player_whose_pipe_is_closed_under_it_just_ends():
    class Pipe:
        def read(self, n):
            raise ValueError("read of closed file")
    p = clipedit.FramePlayer.__new__(clipedit.FramePlayer)
    p._stop = threading.Event()
    p._proc = type("P", (), {"stdout": Pipe()})()
    assert p._read(10) == b""


def test_rows_with_the_same_start_get_their_own_ids():
    pytest.importorskip("PySide6")
    from fogscout import uimodel as ui
    t = ui.Treeview(None, columns=("a",))
    first = t.free_iid("1700000000.5")
    t.insert("", "end", iid=first, values=("x",))
    second = t.free_iid("1700000000.5")
    t.insert("", "end", iid=second, values=("y",))
    assert (first, second) == ("1700000000.5", "1700000000.5#2") and ui.iid_base(second) == "1700000000.5"


def test_i_and_o_trim_the_edges_a_backwards_clip_shows():
    pytest.importorskip("PySide6")
    from types import SimpleNamespace
    from fogscout import qt_editor
    from fogscout.clipedit import Part
    calls = []
    s = SimpleNamespace(parts=[Part(10.0, 20.0, reverse=True)], timeline=SimpleNamespace(set_parts=lambda p: None),
                        _commit=lambda: None, goto=lambda t: None, _still_untrimmable=lambda i: False,
                        _clip_at_playhead=lambda: (0, 15.0), _src_info=lambda p: SimpleNamespace(duration=100.0))
    real = qt_editor.sequence.trim
    qt_editor.sequence.trim = lambda parts, i, edge, src, total: calls.append(edge) or real(parts, i, edge, src, total)
    try:
        qt_editor.EditorWindow.set_start(s)
        assert calls == ["end"] and (s.parts[0].start, s.parts[0].end) == (10.0, 15.0)   # what plays first goes
        s.parts = [Part(10.0, 20.0, reverse=True)]
        qt_editor.EditorWindow.set_end(s)
        assert calls == ["end", "start"] and (s.parts[0].start, s.parts[0].end) == (15.0, 20.0)
    finally:
        qt_editor.sequence.trim = real


def test_the_player_above_the_clip_tiles_plays_at_once(clip, tmp_path):
    """1.57.93 (user: "bei den Clips wenn ich auf eins klicke soll es direkt abspielen im fenster"): a compact
    editor made with ``autoplay`` plays as soon as the file is read; without it, it waits for the button."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_app import application
    from fogscout import qt_clip
    application()
    clips = str(tmp_path / "Clips")
    plain = qt_clip.ClipWindow(clip, [], clips, sound=False, compact=True)
    auto = qt_clip.ClipWindow(clip, [], clips, sound=False, compact=True, autoplay=True, player_only=True)
    try:
        assert plain.info.ok and not plain.playing
        assert auto.info.ok and auto.playing
        # draft B "Gross oben": only a player – the cards for cutting and saving are away, "Grosser Editor …" in
        # the row of the playback; the editor beside the table keeps its cards
        assert auto.mode_box.isHidden() or not auto.mode_box.isVisibleTo(auto)
        assert auto.player_expand.text() == "Grosser Editor …" and not hasattr(plain, "player_expand")
        assert plain.mode_box.isVisibleTo(plain)
        assert auto.preview.maximumHeight() == qt_clip.PLAYER_PREVIEW_H
        auto.stop()
        assert not auto.playing
    finally:
        for w in (plain, auto):
            w.stop()
            w.close()
