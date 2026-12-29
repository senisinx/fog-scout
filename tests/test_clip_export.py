"""1.62.9: what a clip sounds and looks like when its recordings differ – in their tracks, their pictures a second and the order
of their scenes. Only files made here; the parts with real ffmpeg are skipped without imageio-ffmpeg."""
import os
import re
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, musictrack, obsrec  # noqa: E402
from fogscout.clipedit import Edit, Part  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
TONES = {"dbd": 500, "discord": 900, "mic": 1500, "other": 2300}                 # what is on track 2, 3, 4 and 5
OFF = dict.fromkeys(obsrec.SOURCES, 0.0)


def _ff(*args):
    p = subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", *map(str, args)], stdin=subprocess.DEVNULL,
                       capture_output=True, timeout=120)
    assert p.returncode == 0, p.stderr[-600:]


def _recording(path, rate=30, tones=(500,), seconds=6, picture="testsrc"):
    ins = [a for t in tones for a in ("-f", "lavfi", "-i", f"sine=frequency={t}:duration={seconds}")]
    _ff("-f", "lavfi", "-i", f"{picture}=duration={seconds}:size=160x90:rate={rate}", *ins, "-map", "0:v",
        *[a for i in range(len(tones)) for a in ("-map", f"{i + 1}:a")], "-c:v", "libx264", "-preset", "ultrafast",
        "-pix_fmt", "yuv420p", "-c:a", "aac", path)
    return str(path)


@pytest.fixture(scope="module")
def two(tmp_path_factory):
    """A recording with every source on its own track (the first: all of them) and one of another round with only the mix."""
    if FF is None:
        pytest.skip("imageio-ffmpeg not installed")
    d = tmp_path_factory.mktemp("two")
    return [_recording(d / "a.mkv", tones=(300, *TONES.values())),
            _recording(d / "b.mkv", tones=(700,), picture="testsrc2")]


def _loud(path, start, end):
    """The loudest moment of ``start``..``end`` in dB, -91 = silence, None = no sound at all."""
    err = subprocess.run([FF, "-hide_banner", "-ss", str(start), "-to", str(end), "-i", path, "-vn", "-af", "volumedetect", "-f",
                          "null", "-"], stdin=subprocess.DEVNULL, capture_output=True, timeout=60).stderr.decode()
    m = re.search(r"max_volume: (-?[\d.]+) dB", err)
    return float(m[1]) if m else None


def _asked(path, answer=(1, b"no"), how=clipedit.cut, **kw):
    seen = []

    def run(args):
        seen.append([str(a) for a in args])
        return answer
    return how(path, run=run, ffmpeg=FF, **kw), seen


# ---- the sound of a recording that has only the mix
@needs_ffmpeg
@pytest.mark.parametrize("music", [False, True])
def test_with_every_source_off_nothing_of_a_montage_is_heard(two, tmp_path, music):
    out, edit = str(tmp_path / "m.mp4"), Edit([Part(1, 3), Part(1, 3, src=1)], sources=two)
    if music:                                                       # the user's own track is no part of it
        _ff("-f", "lavfi", "-i", "sine=duration=3", tmp_path / "s.wav")
        edit.music = musictrack.MusicSpec([musictrack.AudioClip(str(tmp_path / "s.wav"), 0.0, 0.0, 1.0)])
    ok, why = clipedit.export(two[0], edit, out, "exact", FF, mix=OFF)
    assert ok, why
    if music:
        assert _loud(out, 0.1, 0.9) > -60.0 and _loud(out, 2.2, 3.8) == -91.0
    else:
        assert clipedit.probe(out, FF).audio_tracks == 0


@needs_ffmpeg
def test_with_every_source_off_a_clip_of_one_track_is_silent_too(two, tmp_path):
    out = str(tmp_path / "c.mp4")
    for info in (None, clipedit.Info(0, 0, 0, 0, 0)):               # also when nothing is known of the file
        (_got, seen) = _asked(two[1], start=1, end=2, out=out, mix=OFF, info=info)
        assert "-an" in seen[0]
    assert clipedit.sound_wav(two[1], 1, 2, FF, mix=OFF, n_tracks=1) is None


@pytest.mark.parametrize("n, mix, graph", [
    (1, None, "0:a?"), (0, None, "0:a?"), (1, {"dbd": 1.0}, "0:a?"), (1, {**OFF, "mic": 0.3}, "0:a?"), (1, OFF, None), (1, {}, None),
    (0, OFF, None), (5, OFF, None), (2, OFF, None), (5, {**OFF, "mic": 1.0}, "0:a:3")])
def test_no_source_means_no_sound_whatever_the_file_has(n, mix, graph):
    assert obsrec.audio_graph(n, mix) == ("", graph)


@pytest.mark.parametrize("n", [0, 1, 2, 5])
def test_an_instant_clip_without_a_source_is_silent_whatever_the_buffer_has(n):
    for sources in ((), ("nonsense",)):
        assert obsrec.clip_sound_args(n, sources) == (["-map", "0:v", "-an"], ["-c", "copy"])


def test_the_instant_clip_of_a_buffer_with_one_track_stays_as_it_is():
    """With every source chosen: the one track holds them all. FSC-0076: with some, it plays silent and has the track behind."""
    assert obsrec.clip_sound_args(1, obsrec.SOURCES) == (["-map", "0"], ["-c", "copy"])
    for sources in (("dbd",), ("mic",)):
        assert obsrec.clip_sound_args(1, sources)[0] == ["-filter_complex", "[0:a:0]volume=0[aout]", "-map", "0:v", "-map", "[aout]", "-map", "0:a"]


@pytest.mark.parametrize("n, mix, heard", [
    (1, {**OFF, "dbd": 1.0}, ["discord", "mic", "other"]), (1, {"dbd": 1.0, "discord": 0.0}, ["discord"]),
    (1, dict.fromkeys(obsrec.SOURCES, 0.4), []), (1, OFF, []), (1, None, []), (0, {**OFF, "dbd": 1.0}, []),
    (2, {**OFF, "dbd": 1.0}, ["discord", "mic", "other"]), (2, {**OFF, "discord": 1.0}, ["dbd", "mic", "other"]), (2, {**OFF, "mic": 1.0}, []),
    (3, {**OFF, "dbd": 1.0}, ["discord", "mic", "other"]), (5, {**OFF, "dbd": 1.0}, ["discord", "mic", "other"])])
def test_what_is_switched_off_and_heard_all_the_same(n, mix, heard):
    assert obsrec.heard_anyway(n, mix) == heard


# ---- pictures
def _gray(path):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         stdin=subprocess.DEVNULL, capture_output=True, timeout=120, check=True).stdout
    return [raw[i:i + 14400] for i in range(0, len(raw), 14400)]


def _unencoded(args):
    """Runs an export with its pictures written as they leave the filters: compared to the byte, a
    second lossy encode is no part of the question (8 pictures in a row differed once in CI, never again here)."""
    args = [str(a) for a in args]
    i, j = args.index("-c:v"), args.index("-c:a")
    args[i:j] = ["-c:v", "rawvideo", "-pix_fmt", "yuv420p"]
    k = args.index("-movflags")
    del args[k:k + 2]
    args[args.index("mp4", k)] = "nut"
    p = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
    return p.returncode, p.stderr


@needs_ffmpeg
@pytest.mark.parametrize("first, second", [(30, 50), (30, 25), (30, 60), (60, 30), (60, 50), (30, "60000/1001")])
def test_scenes_that_share_an_input_show_the_same_pictures_at_another_rate_too(tmp_path, monkeypatch, first, second):
    a = _recording(tmp_path / "a.mkv", first, seconds=3)
    b = _recording(tmp_path / "b.mkv", second, seconds=30, picture="testsrc2")
    for d in (0.0, 0.0134, 0.0268, 0.0335):
        scenes = [(3.02 + d, 3.5), (9.02 + d, 9.5), (15.02 + d, 15.5), (21.02 + d, 21.5)]
        edit, made = Edit([Part(1, 2)] + [Part(s, e, src=1) for s, e in scenes], sources=[a, b]), []
        for name, room in (("wide", 0), ("narrow", 1)):
            monkeypatch.setattr(clipedit, "CMD_MAX", room)                       # never room: one input for all of b's
            made.append(str(tmp_path / f"{name}.mp4"))
            ok, why = clipedit.export(a, edit, made[-1], "exact", FF, run=_unencoded)
            assert ok, why
        wide, narrow = map(_gray, made)
        assert len(wide) == len(narrow) == sum(clipedit.part_frames(edit.parts, first))
        assert [i for i, (x, y) in enumerate(zip(wide, narrow)) if x != y] == [], f"d = {d}"


def test_one_recording_out_of_order_leaves_the_others_their_shared_inputs():
    parts = [Part(s, s + 0.2, src=i) for i in range(50) for s in (1, 10, 19, 28)]
    parts[0], parts[1] = parts[1], parts[0]
    assert len(clipedit.source_inputs(parts, most=clipedit.MAX_INPUTS)) == 200
    got = clipedit.source_inputs(parts, most=1)
    assert len(got) == 4 + 49 and [len(g[3]) for g in got if g[0] == 0] == [1] * 4
    assert sorted(i for g in got for i in g[3]) == list(range(200))


@needs_ffmpeg
def test_a_montage_with_one_recording_out_of_order_still_fits(two, tmp_path, monkeypatch):
    parts = [Part(5.5, 5.6), Part(0.1, 0.2)] + [Part(s, s + 0.1, src=1) for s in (0.1, 5.5)]
    monkeypatch.setattr(clipedit, "JOIN_GAP_S", 1.0)
    edit, out = Edit(parts, sources=two), str(tmp_path / "m.mp4")
    _got, (wide,) = _asked(two[0], how=clipedit.export, edit=edit, out=out)
    first = next(i for i, a in enumerate(wide) if a.endswith("filter_complex"))
    monkeypatch.setattr(clipedit, "CMD_MAX", len(subprocess.list2cmdline(wide[:first])) + clipedit.CMD_REST - 1)
    _got, (narrow,) = _asked(two[0], how=clipedit.export, edit=edit, out=out)
    assert (wide.count("-i"), narrow.count("-i")) == (4, 3)
    ok, why = clipedit.export(two[0], edit, out, "exact", FF)
    assert ok, why


# ---- music that begins in the last picture
@needs_ffmpeg
@pytest.mark.parametrize("end, at", [(2.02, 1.015), (2.02, 1.0), (2.012, 1.005)])      # 1.02 s are 31 pictures = 1.033 s
def test_music_near_the_end_of_a_clip_does_not_stop_the_export(two, tmp_path, end, at):
    _ff("-f", "lavfi", "-i", "sine=duration=5", tmp_path / "s.wav")
    edit, out = Edit([Part(1, end)], fade_in=0.1), str(tmp_path / "m.mp4")
    edit.music = musictrack.MusicSpec([musictrack.AudioClip(str(tmp_path / "s.wav"), at, 0.0, 2.0)])
    ok, why = clipedit.export(two[0], edit, out, "exact", FF)
    assert ok, why


# ---- cut() without its caller's help
@needs_ffmpeg
@pytest.mark.parametrize("known", [False, True])
def test_a_box_is_looked_for_at_the_recordings_own_rate(tmp_path, known):
    path = _recording(tmp_path / "r.mkv", 25)
    box = [0, 0, 1, 1, 1.040, 5]                                    # at 25 a second the clip's last picture is the one at 1.04
    _got, (args,) = _asked(path, start=0.402, end=1.004, out=str(tmp_path / "c.mp4"), mode="exact", censor=[box],
                           censor_style="black", info=clipedit.probe(path, FF) if known else None)
    assert any("drawbox" in a for a in args)


@needs_ffmpeg
def test_a_box_does_not_bring_the_other_tracks_into_the_clip(two, tmp_path):
    for i, boxes in enumerate((None, [[0, 0, 0.5, 0.5]])):
        out = str(tmp_path / f"{i}.mp4")
        ok, why = clipedit.cut(two[0], 1, 2, out, "exact", FF, censor=boxes, info=clipedit.probe(two[0], FF))
        assert ok, why
        assert clipedit.probe(out, FF).audio_tracks == 1
    silent = str(tmp_path / "s.mkv")
    _ff("-f", "lavfi", "-i", "testsrc=duration=3:size=160x90:rate=30", "-pix_fmt", "yuv420p", silent)
    ok, why = clipedit.cut(silent, 1, 2, str(tmp_path / "s.mp4"), "exact", FF, censor=[[0, 0, 0.5, 0.5]])
    assert ok, why


@pytest.mark.parametrize("begins, how", [(20.99, "libx264"), (21.02, "copy")])
def test_a_box_a_second_after_the_end_leaves_a_copy_a_copy(tmp_path, begins, how):
    info = clipedit.Info(30.0, 160, 90, 30.0, 1)
    args = []
    clipedit.cut("r.mkv", 19, 20, str(tmp_path / "c.mp4"), "copy", "ffmpeg", run=lambda a: args.extend(a) or (1, b""),
                 censor=[[0, 0, 0.5, 0.5, begins, 25]], info=info)
    assert how in args
