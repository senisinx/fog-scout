"""1.62: a montage of many scenes. Windows ends a command line at 32767 characters (WinError 206), and every input has a
decoder that keeps pictures of its own. Only files made here; the parts with real ffmpeg are skipped without imageio-ffmpeg."""
import os
import re
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import annotate, clipedit, inputs, inputtrack, musictrack, obsrec, shorts  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
WINDOWS_MAX = 32766
TEXT = "Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte verteilen."


@pytest.fixture(scope="module")
def recordings(tmp_path_factory):
    """50 recordings of 40 s with a name as long as the program gives (one small file under 50 names)."""
    if FF is None:
        pytest.skip("imageio-ffmpeg not installed")
    folder = tmp_path_factory.mktemp("Dead by Daylight Aufnahmen")
    paths = [str(folder / f"2026-12-27 21-{i:02d} Father Campbell's Chapel – Singularity.mkv") for i in range(50)]
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=40:size=160x90:rate=10",
                    "-f", "lavfi", "-i", "anoisesrc=duration=40:seed=1:amplitude=0.3", "-c:v", "libx264", "-preset", "ultrafast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", paths[0]], check=True, timeout=120, stdin=subprocess.DEVNULL)
    for p in paths[1:]:
        os.link(paths[0], p)
    return paths


def _montage(recordings, per, n=50, back=False, starts=None, length=0.2):
    starts = starts or [1 + 9 * k for k in range(per)]
    parts = [Part(a, a + length, src=s) for s in range(n) for a in (starts[::-1] if back else starts)]
    return clipedit.Edit(parts, sources=recordings[:n])


def _asked(recordings, edit, tmp_path, answer=(1, b"no"), mode="exact", **kw):
    seen = []

    def run(args):
        seen.append(list(args))
        if isinstance(answer, BaseException):
            raise answer
        return answer
    return clipedit.export(recordings[0], edit, str(tmp_path / "m.mp4"), mode, FF, run=run, **kw), seen


def _too_short_for(recordings, edit, tmp_path, mode="exact") -> int:
    """A CMD_MAX one character too small for the inputs of ``edit``."""
    _got, (args,) = _asked(recordings, edit, tmp_path, mode=mode)
    first = next(i for i, a in enumerate(args) if a.endswith("filter_complex"))
    return len(subprocess.list2cmdline(args[:first])) + clipedit.CMD_REST - 1


def _pictures(path):
    return subprocess.run([FF, "-v", "error", "-i", path, "-map", "0:v", "-f", "framemd5", "-"], stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=120).stdout


@pytest.mark.parametrize("per", [3, 4])
def test_the_command_of_150_and_200_scenes_is_short_enough_for_windows(recordings, tmp_path, monkeypatch, per):
    monkeypatch.setattr(clipedit, "CMD_MAX", WINDOWS_MAX, raising=False)
    _got, seen = _asked(recordings, _montage(recordings, per), tmp_path)
    assert len(seen) == 1 and len(subprocess.list2cmdline(seen[0])) <= WINDOWS_MAX
    assert seen[0].count("-i") >= 100 and seen[0].count("-format_whitelist") == seen[0].count("-i")
    assert {seen[0][i + 1] for i, a in enumerate(seen[0]) if a == "-format_whitelist"} == {"matroska"}


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows has this limit")
def test_150_scenes_are_written_on_windows(recordings, tmp_path):
    out = str(tmp_path / "m.mp4")
    ok, why = clipedit.export(recordings[0], _montage(recordings, 3), out, "exact", FF)
    assert ok, why
    assert clipedit.probe(out, FF).duration == pytest.approx(30.0, abs=0.1)
    assert os.listdir(tmp_path) == ["m.mp4"]


def _both(recordings, edit, tmp_path, monkeypatch, mode="exact"):
    """The commands of ``edit`` with all the room and with too little for its inputs, and the files they wrote."""
    asked, made = [], []
    for name, room in (("wide", 0), ("narrow", _too_short_for(recordings, edit, tmp_path, mode))):
        monkeypatch.setattr(clipedit, "CMD_MAX", room)

        def run(args):
            i = next(k for k, a in enumerate(args) if a.endswith("filter_complex"))
            graph = args[i + 1]
            if args[i].startswith("-/"):
                with open(graph, encoding="utf-8") as fh:
                    graph = fh.read()
            asked.append((args, graph))
            p = subprocess.run(args, stdin=subprocess.DEVNULL, capture_output=True, timeout=120)
            return p.returncode, p.stderr
        made.append(str(tmp_path / f"{name}.mp4"))
        ok, why = clipedit.export(recordings[0], edit, made[-1], mode, FF, run=run)
        assert ok, why
    return asked, made


@needs_ffmpeg
@pytest.mark.parametrize("starts, length", [((1, 10, 19, 28), 0.2), ((1.02, 10.025, 20.025, 30.025), 0.288)])
def test_with_less_room_the_scenes_of_a_recording_share_inputs_and_the_pictures_stay_the_same(recordings, tmp_path, monkeypatch,
                                                                                              starts, length):
    # the second: scenes that end just before a picture (they lie at 0.021, 0.121 …), which an input of its own still gives
    edit = _montage(recordings, 4, n=3, starts=starts, length=length)
    asked, made = _both(recordings, edit, tmp_path, monkeypatch)
    assert [args.count("-i") for args, _g in asked] == [12, 9]
    pictures = [_pictures(p) for p in made]
    assert pictures[0] == pictures[1] and pictures[0].count(b"\n0,") == sum(clipedit.part_frames(edit.parts, 10))


@needs_ffmpeg
def test_drawings_titles_music_and_the_card_stay_where_they_were_with_less_room(recordings, tmp_path, monkeypatch):
    """They are the inputs after the recordings', whose number is known last."""
    song = str(tmp_path / "song.wav")
    subprocess.run([FF, "-loglevel", "error", "-f", "lavfi", "-i", "sine=duration=5", song], check=True, timeout=60,
                   stdin=subprocess.DEVNULL)
    edit = _montage(recordings, 4, n=3)
    edit.shapes = [annotate.Shape("arrow", [(0.2, 0.2), (0.6, 0.6)], src=1), annotate.Shape("rect", [(0.1, 0.1), (0.9, 0.9)])]
    edit.short = shorts.ShortSpec("blur", "Title", 1, [shorts.Sub(0.5, 1.5, "one")])
    edit.music = musictrack.MusicSpec([musictrack.AudioClip(song, 0.0, 0.0, 2.0)])
    edit.inputs = (inputtrack.InputSpec(on=True), {0: [(1.0, inputs.encode(inputs.InputState(frozenset({"w"}))))]})
    asked, made = _both(recordings, edit, tmp_path, monkeypatch, "shorts")
    for (args, graph), recorded in zip(asked, (12, 9)):
        files = [os.path.basename(args[k + 1]) for k, a in enumerate(args) if a == "-i"]
        assert files[recorded:] == ["shape0.png", "shape1.png", "text0.png", "text1.png", "song.wav", "cards.txt"]
        assert all(f"[{recorded + k}:v]overlay=" in graph for k in (0, 1, 2, 3, 5)) and f"[{recorded + 4}:a" in graph
        assert not re.search(rf"\[{recorded + 6}:", graph)
    assert _pictures(made[0]) == _pictures(made[1])


@needs_ffmpeg
def test_filters_the_command_has_no_room_for_go_into_a_file(recordings, tmp_path, monkeypatch):
    edit = _montage(recordings, 4, n=3)
    _got, (args,) = _asked(recordings, edit, tmp_path)
    assert "-filter_complex" in args                                     # short enough for the command itself …
    monkeypatch.setattr(clipedit, "CMD_MAX", len(subprocess.list2cmdline(args)) - 1)
    _got, (fewer,) = _asked(recordings, edit, tmp_path)
    assert fewer.count("-i") == 12 and "-/filter_complex" in fewer       # … but not together with the rest of it


def test_the_length_of_a_command_is_counted_as_windows_does(monkeypatch):
    monkeypatch.setattr(clipedit, "CMD_MAX", 10)
    assert not clipedit.too_long(["a" * 10]) and clipedit.too_long(["a" * 10], 1) and clipedit.too_long(["a" * 11])
    assert not clipedit.too_long(["\U0001f600" * 5]) and clipedit.too_long(["\U0001f600" * 6])            # two units each
    monkeypatch.setattr(clipedit, "CMD_MAX", 0)
    assert not clipedit.too_long(["a" * 99999])


def test_scenes_played_against_their_order_do_not_share_an_input_for_room(recordings, tmp_path, monkeypatch):
    """One input for both would keep the scene that lies before as raw pictures until the later one was played."""
    edit = _montage(recordings, 4, n=3, back=True)
    monkeypatch.setattr(clipedit, "CMD_MAX", _too_short_for(recordings, edit, tmp_path))
    _got, seen = _asked(recordings, edit, tmp_path)
    assert [a.count("-i") for a in seen] == [12]
    assert clipedit.in_order([Part(5, 6), Part(1, 2, src=1), Part(7, 8), Part(3, 4, src=1)])
    assert not clipedit.in_order([Part(5, 6), Part(1, 2, src=1), Part(3, 4)])


@pytest.mark.parametrize("parts", [1, 3])
def test_a_command_windows_does_not_take_is_said_in_words_and_leaves_nothing(recordings, tmp_path, parts):
    e = OSError(2, "Der Dateiname oder die Erweiterung ist zu lang")
    e.winerror = 206
    (ok, why), seen = _asked(recordings, _montage(recordings, parts, n=1), tmp_path, answer=e)    # one part: cut()
    assert (ok, why) == (False, TEXT) and len(seen) == 1 and os.listdir(tmp_path) == []
    other = OSError(13, "Zugriff verweigert")
    (ok, why), _seen = _asked(recordings, _montage(recordings, parts, n=1), tmp_path, answer=other)
    assert not ok and "Zugriff verweigert" in why


@pytest.mark.parametrize("n, threads", [(8, None), (9, "4"), (24, "4"), (25, "1")])
def test_many_inputs_take_few_threads_each(recordings, tmp_path, n, threads):
    _got, (args,) = _asked(recordings, _montage(recordings, 1, n=n), tmp_path)
    before = args[:len(args) - 1 - args[::-1].index("-i")]                          # the inputs, not the encoder
    assert [before[i + 1] for i, a in enumerate(before) if a == "-threads"] == ([threads] * n if threads else [])


@needs_ffmpeg
@pytest.mark.parametrize("name, kind", [("a.mkv", "matroska"), ("a.mp4", "mov"), ("a.mov", "mov"), ("a.flv", "flv"), ("a.avi", "avi"),
                                        ("b.mkv", "mov"), ("a.gif", "gif")])
def test_a_recording_is_opened_as_what_it_was_found_to_be_and_as_nothing_else(tmp_path, name, kind):
    path = str(tmp_path / name)
    subprocess.run([FF, "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=1:size=160x90:rate=10",
                    *(["-f", "mp4"] if name == "b.mkv" else []), path], check=True, timeout=60, stdin=subprocess.DEVNULL)
    assert clipedit.probe(path, FF).kind == kind
    args = obsrec.media_input(path, kind=kind)
    assert args == ["-format_whitelist", kind, "-i", path]

    def opens():
        return subprocess.run([FF, "-hide_banner", "-loglevel", "error", *args, "-f", "null", "-"], stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=60).returncode == 0
    assert opens()
    os.replace(path, str(tmp_path / "other.mkv"))                  # exchanged after it was looked at: a list of files
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("ffconcat version 1.0\nfile 'other.mkv'\n")
    assert not opens()


def test_a_kind_that_is_not_on_the_list_changes_nothing():
    for kind in ("", "concat", "hls", "dash", "matroska,concat", "png_pipe"):
        assert obsrec.media_input("a.mkv", kind=kind) == obsrec.media_input("a.mkv")
    assert obsrec.media_input("a.gif", kind="matroska") == obsrec.media_input("a.gif")
