"""A video, a sound file and a picture among the clips are opened only as what their names stand for (obsrec.media_input):
every kind the program takes still opens, a text that lists other files or addresses does not. Only files made here;
the one address named is a listener of this test on 127.0.0.1. Skipped without imageio-ffmpeg."""
import ast
import collections
import logging
import os
import re
import socket
import subprocess
import sys
import threading

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, diagnose, medialib, musictrack, obsrec, project, recindex, ytupload  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
ROOT = os.path.join(os.path.dirname(__file__), "..")
PICTURES = (".gif", *recindex.STILL_EXTS)
VIDEOS = sorted({e for e in (*medialib.VIDEO_EXTS, *project.MEDIA_EXTS, *ytupload.VIDEO_EXTS, *recindex.VIDEO_EXTS,
                             *recindex.CLIP_EXTS) if e not in (".m3u8", *PICTURES)})
SOUNDS = sorted({*musictrack.AUDIO_EXTS, ".aiff"})
# two texts that name another file: a manifest and a list
MANIFEST = """<?xml version="1.0"?><MPD xmlns="urn:mpeg:dash:schema:mpd:2011" type="static" mediaPresentationDuration="PT2S"
profiles="urn:mpeg:dash:profile:isoff-on-demand:2011"><Period><AdaptationSet mimeType="video/mp4"><Representation id="1"
bandwidth="1000" width="320" height="180" codecs="avc1.42c00d"><BaseURL>{}</BaseURL></Representation></AdaptationSet>
</Period></MPD>"""
LIST = "ffconcat version 1.0\nfile '{}'\n"
PLAYLIST = "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:2\n#EXTINF:2.0,\n{}\n#EXT-X-ENDLIST\n"
PICTURE = ["-f", "lavfi", "-i", "testsrc=duration=2:size=160x90:rate=10"]
SOUND = ["-f", "lavfi", "-i", "sine=duration=2"]


def _make(path, *args) -> str:
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", *args, str(path)], check=True, timeout=120,
                   stdin=subprocess.DEVNULL)
    return str(path)


def _video(path) -> str:
    webm = ["-c:v", "libvpx", "-c:a", "libopus"] if str(path).endswith(".webm") else []
    return _make(path, *PICTURE, *SOUND, *webm)


# what OBS writes: H.264 and AAC, 320×180 at 30 pictures a second – some hundred packets in every container; the
# fragmented kinds with the flags OBS gives its "fragmented MP4/MOV"
OBS_CODECS = ["-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-bf", "2", "-g", "30", "-c:a", "aac"]
FRAGMENTED = ["-movflags", "frag_keyframe+empty_moov+delay_moov"]
OBS_KINDS = {"mkv": (".mkv", []), "mp4": (".mp4", []), "fragmented mp4": (".mp4", FRAGMENTED), "mov": (".mov", []),
             "fragmented mov": (".mov", FRAGMENTED), "ts": (".ts", []), "flv": (".flv", [])}


def _obs(path, seconds=4, *extra) -> str:
    return _make(path, "-f", "lavfi", "-i", f"testsrc=duration={seconds}:size=320x180:rate=30", "-f", "lavfi", "-i",
                 f"sine=duration={seconds}", *OBS_CODECS, *extra)


Reading = collections.namedtuple("Reading", "plain listed code guess told")


def _read_as(path, tmp_path) -> Reading:
    """The kind ffmpeg reads ``path`` as with a plain ``-i`` and the kind it reads it as the way the program opens
    it (None: not at all), the exit code of the plain reading (1 when it read the file: no output was named) –
    and, for the message of a failed check, what it said both times: its guess, the exit codes, the last lines."""
    def ask(*args):
        p = subprocess.run([FF, "-hide_banner", *args], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, timeout=60)
        text = diagnose.home_masked(p.stderr.decode("utf-8", "replace").replace(str(tmp_path), "<tmp>"))
        kind = re.search(r"^Input #0, (\S+), from ", text, re.M)
        return (kind.group(1) if kind else None, p.returncode,
                [line.strip() for line in text.splitlines() if line.strip()])
    plain, code, said = ask("-i", path)
    listed, code_listed, said_listed = ask(*obsrec.media_input(path))
    guess = " | ".join(line for line in ask("-loglevel", "debug", "-i", path)[2]
                       if "probed with" in line or "low score" in line)
    told = "\n".join([f"{os.path.basename(FF)}, {os.path.basename(path)}: {os.path.getsize(path)} bytes",
                      f"read with -i: {plain}, exit code {code}", *("  " + line for line in said[-6:]),
                      "its guess: " + guess,
                      f"read as the program opens it: {listed}, exit code {code_listed}",
                      *("  " + line for line in said_listed[-6:])])
    return Reading(plain, listed, code, guess, told)


def _compared(reading: Reading, what: str, windows: bool = sys.platform == "win32") -> str:
    """The rule of the checks with real files: whatever ffmpeg reads with a plain ``-i``, the program reads as the
    same – if not, a failure everywhere. A file made here that this ffmpeg does not read at all leaves nothing to
    compare: a failure with the ffmpeg the program ships (Windows), elsewhere the check is skipped and says which
    ffmpeg, which file and which exit code. Returns what ffmpeg said, for the messages of the checks after it."""
    if reading.plain is None and not windows:
        pytest.skip(f"{os.path.basename(FF)} itself does not read {what}: exit code {reading.code}, "
                    f"its guess: {reading.guess or 'none'}")
    assert reading.plain is not None, "ffmpeg itself does not read the file made here:\n" + reading.told
    assert reading.listed == reading.plain, "the program does not read what ffmpeg reads:\n" + reading.told
    return reading.told


def _text(path, text) -> str:
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return str(path)


@pytest.fixture
def other(tmp_path):
    """Another video next to the files of a test, larger than theirs (320×180): what a text could name."""
    return _make(tmp_path / "other.mp4", "-f", "lavfi", "-i", "testsrc=duration=2:size=320x180:rate=10", *SOUND,
                 "-movflags", "+frag_keyframe+empty_moov+default_base_moof")


class Listener:
    """A port of this PC that counts who connects (``hits``); nothing is ever sent."""

    def __init__(self):
        self.server = socket.socket()
        self.server.bind(("127.0.0.1", 0))
        self.server.listen(8)
        self.server.settimeout(0.1)
        self.port, self.hits, self._done = self.server.getsockname()[1], 0, threading.Event()
        self._thread = threading.Thread(target=self._count, daemon=True)
        self._thread.start()

    def _count(self):
        while not self._done.is_set():
            try:
                conn, _addr = self.server.accept()
            except OSError:
                continue
            self.hits += 1
            conn.close()

    def close(self):
        self._done.set()
        self._thread.join()
        self.server.close()


@pytest.fixture
def listener():
    port = Listener()
    yield port
    port.close()


def _refused(path, tmp_path):
    """Every reader says "no video" for ``path`` and writes nothing."""
    assert not clipedit._probe(path, FF).ok
    assert obsrec.media_duration(path) is None and obsrec.audio_tracks(path) == 0
    assert obsrec._gray_look(FF, path, 0.5) == b"" and not clipedit._waveform(path, FF, 10, 60, None)
    with pytest.raises(ytupload.YouTubeError):
        ytupload.sound_tracks(path)
    out = str(tmp_path / "out.mp4")
    assert not clipedit.cut(path, 0.0, 1.0, out, mode="exact")[0] and not os.path.exists(out)
    assert not os.path.exists(out + obsrec.PART_EXT)


# ---- what the program takes still opens
@needs_ffmpeg
@pytest.mark.parametrize("ext", VIDEOS)
def test_every_kind_of_video_still_opens(tmp_path, ext):
    path = _video(tmp_path / f"a{ext}")
    told = _compared(_read_as(path, tmp_path), f"a{ext} with the codecs ffmpeg picks for it")
    info = clipedit._probe(path, FF)
    assert info.ok and (info.width, info.height) == (160, 90) and info.audio_tracks == 1, told
    assert clipedit.frame_at(path, 0.5, 90, info, FF).size == (160, 90)
    assert obsrec.media_duration(path) == pytest.approx(2, abs=0.3) and obsrec.audio_tracks(path) == 1
    assert ytupload.sound_tracks(path)[0] == 1


@needs_ffmpeg
@pytest.mark.parametrize("kind", OBS_KINDS)
def test_what_obs_writes_still_opens(tmp_path, kind):
    """A recording as OBS writes it – H.264 with AAC in each of its containers, also the fragmented ones."""
    ext, extra = OBS_KINDS[kind]
    path = _obs(tmp_path / f"a{ext}", 4, *extra)
    told = _compared(_read_as(path, tmp_path), f"a{ext} as OBS writes it ({kind})")
    info = clipedit._probe(path, FF)
    assert info.ok and (info.width, info.height) == (320, 180) and info.audio_tracks == 1, told
    assert clipedit.frame_at(path, 2.0, 180, info, FF).size == (320, 180)
    assert obsrec.media_duration(path) == pytest.approx(4, abs=0.3) and obsrec.audio_tracks(path) == 1
    assert ytupload.sound_tracks(path)[0] == 1


def _outcome(reading, windows) -> tuple:
    try:
        _compared(reading, "a.ts as OBS writes it (ts)", windows)
    except AssertionError as e:
        return "failed", str(e)
    except pytest.skip.Exception as e:
        return "skipped", str(e)
    return "passed", ""


@pytest.mark.parametrize("windows", [True, False])
def test_a_check_is_skipped_only_where_ffmpeg_itself_does_not_read_the_file(monkeypatch, windows):
    """The rule of _compared, without ffmpeg: skipped only when the plain reading failed and only off Windows; a
    file ffmpeg reads and the program refuses, or reads as another kind, fails everywhere."""
    monkeypatch.setattr(sys.modules[__name__], "FF", os.path.join("bin", "ffmpeg-linux-x86_64-v7.0.2"))
    guess = "Format mpegts probed with size=2048 and score=50"
    assert _outcome(Reading("mpegts", "mpegts", 1, guess, "said"), windows) == ("passed", "")
    assert _compared(Reading("mpegts", "mpegts", 1, guess, "said"), "a.ts", windows) == "said"
    kind, why = _outcome(Reading(None, None, -11, guess, "said"), windows)
    if windows:
        assert kind == "failed" and why.startswith("ffmpeg itself does not read the file made here:\n")
    else:
        assert kind == "skipped" and why == ("ffmpeg-linux-x86_64-v7.0.2 itself does not read a.ts as OBS writes it "
                                             "(ts): exit code -11, its guess: " + guess)
    for plain, listed in (("mpegts", None), ("concat", None), ("mpegvideo", "mpegts")):
        kind, why = _outcome(Reading(plain, listed, 1, guess, "said"), windows)
        assert kind == "failed" and why.startswith("the program does not read what ffmpeg reads:\n")
    assert _outcome(Reading(None, None, -11, "", "said"), False)[1].endswith("exit code -11, its guess: none")


@pytest.mark.parametrize("windows", [True, False])
def test_a_reading_that_ends_without_a_word_is_told_with_its_exit_code(tmp_path, monkeypatch, windows):
    """An ffmpeg that knows the kind and then ends with nothing said (no ffmpeg runs here): the reading holds the
    exit code and the guess, and the check built on it fails on Windows and is skipped elsewhere."""
    asked = []

    def run(args, **kw):
        asked.append(args[2:])
        said = b"[mpegts @ 0x1] Format mpegts probed with size=2048 and score=50\n" if "debug" in args else b""
        return subprocess.CompletedProcess(args, -11, b"", said)
    monkeypatch.setattr(sys.modules[__name__], "FF", os.path.join("bin", "ffmpeg-linux-x86_64-v7.0.2"))
    monkeypatch.setattr(subprocess, "run", run)
    path = _text(tmp_path / "a.ts", "x" * 300)
    reading = _read_as(path, tmp_path)
    assert asked == [["-i", path], obsrec.media_input(path), ["-loglevel", "debug", "-i", path]]
    assert reading[:4] == (None, None, -11, "[mpegts @ 0x1] Format mpegts probed with size=2048 and score=50")
    assert reading.told.splitlines() == [
        "ffmpeg-linux-x86_64-v7.0.2, a.ts: 300 bytes", "read with -i: None, exit code -11",
        "its guess: " + reading.guess, "read as the program opens it: None, exit code -11"]
    kind, why = _outcome(reading, windows)
    assert kind == ("failed" if windows else "skipped") and "exit code -11" in why


def test_a_reading_names_both_kinds_and_keeps_the_last_lines(tmp_path, monkeypatch):
    """ffmpeg reads the file, the program's way does not (no ffmpeg runs here): both in the reading, a failure."""
    def run(args, **kw):
        if "-format_whitelist" in args:
            return subprocess.CompletedProcess(args, 234, b"", b"".join(b"line %d\n" % n for n in range(9)))
        return subprocess.CompletedProcess(
            args, 1, b"", ("Input #0, mpegts, from '%s':\nAt least one output file must be specified\n"
                           % os.path.join(str(tmp_path), "a.ts")).encode())
    monkeypatch.setattr(sys.modules[__name__], "FF", "ffmpeg-win-x86_64-v7.1.exe")
    monkeypatch.setattr(subprocess, "run", run)
    reading = _read_as(_text(tmp_path / "a.ts", "x"), tmp_path)
    assert reading[:4] == ("mpegts", None, 1, "") and str(tmp_path) not in reading.told
    assert reading.told.splitlines()[1:] == [
        "read with -i: mpegts, exit code 1", "  Input #0, mpegts, from '<tmp>" + os.sep + "a.ts':",
        "  At least one output file must be specified", "its guess: ",
        "read as the program opens it: None, exit code 234", *(f"  line {n}" for n in range(3, 9))]
    assert [_outcome(reading, w)[0] for w in (True, False)] == ["failed", "failed"]


@needs_ffmpeg
def test_every_kind_the_program_names_is_one_this_ffmpeg_reads():
    """The names in the lists are those of this ffmpeg's own readers (``-demuxers``) – a reader that went by another
    name in the ffmpeg of another system would refuse its files there."""
    out = subprocess.run([FF, "-hide_banner", "-demuxers"], stdin=subprocess.DEVNULL, capture_output=True,
                         timeout=60).stdout.decode("utf-8", "replace")
    known = {name for line in out.splitlines() for name in (line.split()[1].split(",") if len(line.split()) > 2 else ())}
    asked = set((obsrec.MEDIA_FORMATS + "," + obsrec.PICTURE_FORMATS + ",concat").split(","))
    assert asked <= known, sorted(asked - known)


@needs_ffmpeg
@pytest.mark.parametrize("ext", SOUNDS)
def test_every_kind_of_sound_still_opens(tmp_path, ext):
    path = _make(tmp_path / f"a{ext}", *SOUND)
    assert obsrec.media_duration(path) == pytest.approx(2, abs=0.3)
    assert len(clipedit._waveform(path, FF, 10, 60, None)) >= 15


@needs_ffmpeg
@pytest.mark.parametrize("ext", PICTURES)
def test_the_pictures_among_the_clips_are_looked_at_as_before(tmp_path, ext):
    """The clips' tiles ask the same loader for the editor's GIFs and stills as for the videos: a GIF gives its
    picture, a still its size (it has no length, so no picture is taken from it – as before)."""
    path = _make(tmp_path / f"a{ext}", *PICTURE, *([] if ext == ".gif" else ["-frames:v", "1", "-update", "1"]))
    info = clipedit._probe(path, FF)
    assert (info.width, info.height) == (160, 90) and info.ok is (ext != ".png")
    if ext == ".gif":
        assert info.duration == pytest.approx(2, abs=0.3)
        assert clipedit.frame_at(path, 0.5, 90, info, FF, keyframe=True).size == (160, 90)


@needs_ffmpeg
def test_a_picture_is_no_video_and_a_video_no_picture(tmp_path):
    """Each only under its own kind of name."""
    gif, video = _make(tmp_path / "a.gif", *PICTURE), _video(tmp_path / "a.mkv")
    os.replace(gif, tmp_path / "b.mp4")
    os.replace(video, tmp_path / "b.gif")
    assert not clipedit._probe(str(tmp_path / "b.mp4"), FF).ok and not clipedit._probe(str(tmp_path / "b.gif"), FF).ok


# ---- a text that lists other files is none of them
@needs_ffmpeg
@pytest.mark.parametrize("name", ["a.mp4", "a.mkv", "a.mov", "a.webm", "a.ts", "a.mp3", "a.wav", "a.gif", "a.png",
                                  "a.m3u8"])
@pytest.mark.parametrize("text", [MANIFEST, LIST], ids=["manifest", "list"])
def test_a_text_that_names_another_file_is_no_video(tmp_path, other, name, text):
    _refused(_text(tmp_path / name, text.format("other.mp4")), tmp_path)


@needs_ffmpeg
@pytest.mark.parametrize("name", ["a.mp4", "a.mkv", "a.mp3", "a.m3u8"])
@pytest.mark.parametrize("text", [MANIFEST, PLAYLIST], ids=["manifest", "playlist"])
def test_no_address_in_a_file_is_ever_called(tmp_path, listener, name, text):
    path = _text(tmp_path / name, text.format("http://127.0.0.1:%d/a.mp4" % listener.port))
    _refused(path, tmp_path)
    assert not clipedit.probe(path, FF).ok and clipedit.frame_at(path, 0.0, 90, clipedit.Info(2.0, 160, 90), FF) is None
    assert listener.hits == 0


@needs_ffmpeg
def test_a_playlist_is_not_opened_even_with_its_parts_beside_it(tmp_path):
    """OBS can record as a playlist with parts; the program reads no such list – its parts could be anywhere."""
    _video(tmp_path / "part.ts")
    _refused(_text(tmp_path / "a.m3u8", PLAYLIST.format("part.ts")), tmp_path)


# ---- lists the program writes itself
@needs_ffmpeg
def test_joining_real_parts_still_works(tmp_path):
    a, b, out = _video(tmp_path / "it's a.mkv"), _video(tmp_path / "b.mkv"), str(tmp_path / "out.mkv")
    assert obsrec.merge_files([a, b], out) and obsrec.media_duration(out) == pytest.approx(4, abs=0.4)


@needs_ffmpeg
@pytest.mark.parametrize("first", [True, False])
@pytest.mark.parametrize("text", [MANIFEST, LIST], ids=["manifest", "list"])
def test_a_part_of_a_joined_recording_is_never_read_as_a_list(tmp_path, other, first, text):
    real, fake = _video(tmp_path / "a.mkv"), _text(tmp_path / "b.mkv", text.format("other.mp4"))
    pre, rnd = (fake, real) if first else (real, fake)
    before = _bytes(pre, rnd)
    assert not obsrec.merge_files([pre, rnd], str(tmp_path / "out.mkv"))
    assert obsrec.Recorder._join(str(tmp_path), pre, rnd) == (rnd, os.path.basename(pre), 0.0, False)
    assert _bytes(pre, rnd) == before                                               # both as they were …
    assert sorted(os.listdir(tmp_path)) == ["a.mkv", "b.mkv", "other.mp4"]          # … and nothing else is left


def _bytes(*paths) -> list:
    out = []
    for path in paths:
        with open(path, "rb") as f:
            out.append(f.read())
    return out


@needs_ffmpeg
@pytest.mark.parametrize("kind", [*OBS_KINDS, "mkv without a length"])
def test_a_pre_roll_and_its_round_become_one_file(tmp_path, caplog, kind):
    """Each container OBS writes, joined as the recorder joins: the round's file holds both, the pre-roll is gone.
    Also a recording without a length in its head (OBS ended while it wrote: only .mkv has none then)."""
    ext, extra = OBS_KINDS.get(kind, (".mkv", ["-live", "1"]))
    pre, rnd = _obs(tmp_path / f"a (Vorlauf){ext}", 4, *extra), _obs(tmp_path / f"a{ext}", 2, *extra)
    for part in (pre, rnd):                    # parts this ffmpeg does not read are no join to judge (_compared)
        _compared(_read_as(part, tmp_path), f"{os.path.basename(part)} as OBS writes it ({kind})")
    assert (obsrec.media_duration(pre) is None) is (kind == "mkv without a length")
    with caplog.at_level(logging.INFO, logger=obsrec.log.name):
        file, pre_left, pre_s, joined = obsrec.Recorder._join(str(tmp_path), pre, rnd)
    said = [diagnose.home_masked(r.getMessage().replace(str(tmp_path), "<tmp>")) for r in caplog.records]
    assert (file, pre_left, joined) == (rnd, "", True), said             # what ffmpeg said, if it did not join
    assert os.listdir(tmp_path) == [os.path.basename(rnd)]
    assert pre_s == (0.0 if kind == "mkv without a length" else pytest.approx(4, abs=0.3))
    assert obsrec.media_duration(rnd) == pytest.approx(6, abs=0.4) and obsrec.audio_tracks(rnd) == 1


@needs_ffmpeg
@pytest.mark.parametrize("case", ["no video", "held"])
def test_a_join_without_all_of_the_round_leaves_both_files(tmp_path, monkeypatch, case):
    """ffmpeg ends its joining with 0 also when it could not read the round: a small file that is no video, or a
    short one something else holds for that moment. The pre-roll alone never becomes the round."""
    pre = _obs(tmp_path / "a (Vorlauf).mkv", 4)
    if case == "no video":
        rnd = str(tmp_path / "a.mkv")
        with open(rnd, "wb") as f:
            f.write(bytes(2000))
    else:
        rnd, real = _obs(tmp_path / "a.mkv", 1), obsrec._run

        def held(args, timeout=obsrec.FFMPEG_TIMEOUT):
            if "concat" not in args:
                return real(args, timeout=timeout)
            os.rename(rnd, rnd + ".held")
            try:
                return real(args, timeout=timeout)
            finally:
                os.rename(rnd + ".held", rnd)
        monkeypatch.setattr(obsrec, "_run", held)
    before = _bytes(pre, rnd)
    assert obsrec.Recorder._join(str(tmp_path), pre, rnd) == (rnd, os.path.basename(pre), 0.0, False)
    assert _bytes(pre, rnd) == before and sorted(os.listdir(tmp_path)) == ["a (Vorlauf).mkv", "a.mkv"]


@needs_ffmpeg
@pytest.mark.parametrize("theirs", ["a text", "a video"])
def test_a_file_that_takes_the_joined_name_meanwhile_is_not_touched(tmp_path, monkeypatch, theirs):
    """Between the look for the joined file's name and ffmpeg's start another file takes that name – a text, or a
    video as long as both parts: ffmpeg leaves it (-n). It is not the round, and not the program's to remove."""
    folder = tmp_path / "rec"
    folder.mkdir()
    pre, rnd = _obs(folder / "a (Vorlauf).mkv", 4), _obs(folder / "a.mkv", 2)
    held = _bytes(_obs(tmp_path / "theirs.mkv", 6))[0] if theirs == "a video" else b"not a recording"
    real, taken = obsrec._run, []

    def run(args, timeout=obsrec.FFMPEG_TIMEOUT):
        if "concat" in args:
            with open(args[-1], "xb") as f:
                f.write(held)
            taken.append(args[-1])
        return real(args, timeout=timeout)
    monkeypatch.setattr(obsrec, "_run", run)
    before, out = _bytes(pre, rnd), str(folder / "out.mkv")
    assert not obsrec.merge_files([pre, rnd], out)
    assert taken == [out] and _bytes(out, pre, rnd) == [held, *before]
    assert sorted(os.listdir(folder)) == ["a (Vorlauf).mkv", "a.mkv", "out.mkv"]
    os.remove(out)
    assert obsrec.Recorder._join(str(folder), pre, rnd) == (rnd, os.path.basename(pre), 0.0, False)
    assert len(taken) == 2 and _bytes(taken[1], pre, rnd) == [held, *before]
    assert sorted(os.listdir(folder)) == sorted(["a (Vorlauf).mkv", "a.mkv", os.path.basename(taken[1])])


@needs_ffmpeg
def test_a_join_that_failed_is_cleared_away_whatever_the_files_are_called(tmp_path, monkeypatch):
    """The folder and both recordings are named like ffmpeg's sentence about a file it leaves alone, and the join
    fails for another reason (the round is no video): what ffmpeg began is removed as ever, both files stay."""
    folder = tmp_path / "File 'x' already exists. Exiting"
    folder.mkdir()
    pre = _obs(folder / "File 'a' already exists. Exiting (Vorlauf).mkv", 4)
    rnd = str(folder / "File 'a' already exists. Exiting.mkv")
    with open(rnd, "wb") as f:
        f.write(bytes(2000))
    real, began = obsrec._run, []

    def run(args, timeout=obsrec.FFMPEG_TIMEOUT):
        try:
            return real(args, timeout=timeout)
        finally:
            if "concat" in args:
                began.append(os.path.getsize(args[-1]))
    monkeypatch.setattr(obsrec, "_run", run)
    before = _bytes(pre, rnd)
    assert obsrec.Recorder._join(str(folder), pre, rnd) == (rnd, os.path.basename(pre), 0.0, False)
    assert len(began) == 1 and began[0] > 1000                       # ffmpeg had written the pre-roll under the name
    assert _bytes(pre, rnd) == before and sorted(os.listdir(folder)) == sorted(map(os.path.basename, (pre, rnd)))


@needs_ffmpeg
def test_the_list_of_the_input_cards_pictures_opens_as_pictures(tmp_path):
    """The export writes the pictures of the input card and a list of them: that list opens with the kinds of a
    picture – with the kinds of a recording it would not."""
    from fogscout import inputs
    from fogscout.inputtrack import InputSpec
    w = inputs.encode(inputs.InputState(keys=frozenset({"w"})))
    edit = clipedit.Edit([clipedit.Part(0, 2)], inputs=(InputSpec(on=True, layout="keyboard"), {0: [(0.0, w), (1.0, 0)]}))
    args = []
    clipedit._card_pictures(edit, clipedit.Info(2.0, 320, 180), "exact", str(tmp_path), args)
    lst = args[-1]

    def opens(a) -> bool:
        return subprocess.run([FF, "-hide_banner", "-loglevel", "error", *a, "-f", "null", "-"], timeout=120,
                              stdin=subprocess.DEVNULL, capture_output=True).returncode == 0
    assert args == obsrec.media_input(lst, "png_pipe,image2") and opens(args)
    assert not opens(obsrec.media_input(lst, obsrec.MEDIA_FORMATS))
    assert sorted(os.listdir(tmp_path)) == ["card0.png", "card1.png", "cards.txt"]


@needs_ffmpeg
def test_the_copy_for_an_upload_is_made_from_a_video_only(tmp_path, other):
    video, copy = _video(tmp_path / "a.mkv"), str(tmp_path / "copy.mkv")
    ytupload.write_copy(video, copy, (None, "0:a:0"), 2.0)
    assert ytupload.sound_tracks(copy)[0] == 1
    fake, none = _text(tmp_path / "b.mkv", MANIFEST.format("other.mp4")), str(tmp_path / "none.mkv")
    with pytest.raises(ytupload.YouTubeError):
        ytupload.write_copy(fake, none, (None, "0:a:0"), 2.0)
    assert not os.path.exists(none)


@needs_ffmpeg
def test_music_is_read_from_a_sound_file_only(tmp_path, other):
    song, fake = _make(tmp_path / "song.mp3", *SOUND), _text(tmp_path / "fake.mp3", MANIFEST.format("other.mp4"))
    for path, good in ((song, True), (fake, False)):
        spec = musictrack.MusicSpec([musictrack.AudioClip(path, 0.0, 0.0, 2.0)])
        p = subprocess.run([FF, "-hide_banner", "-loglevel", "error", *musictrack.input_args(spec, 0.0, 2.0), "-f", "null",
                            "-"], stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
        assert (p.returncode == 0) is good


# ---- the guard
OWN_FORMATS = ("lavfi", "png_pipe")          # inputs ffmpeg makes itself, and single PNGs the program just wrote
OWN_INPUTS = {                               # (file, function): the only places with an "-i" of their own
    ("fogscout/obsrec.py", "media_input"): "the one place that opens a file",
    ("fogscout/clipedit.py", "fitted"): "lavfi: a white picture ffmpeg makes itself",
    ("fogscout/clipedit.py", "export"): "png_pipe: drawings, texts and the palette, written into its own temp folder",
    ("fogscout/encoders.py", "works"): "lavfi: the encoders' self-test",
    ("fogscout/selftest.py", "_playback"): "lavfi: the self-test's own picture",
}


def _inputs(path: str):
    """(function, line, whether it stands behind ``-f`` + one of OWN_FORMATS) of every "-i" in a file; ``.count("-i")``
    opens nothing."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        tree, found = ast.parse(f.read()), []

    def visit(node, func):
        for child in ast.iter_child_nodes(node):
            inner = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else func
            if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) and child.func.attr == "count":
                continue
            if isinstance(child, ast.Constant):
                if child.value == "-i":
                    values = [e.value if isinstance(e, ast.Constant) else None for e in getattr(node, "elts", ())]
                    at = node.elts.index(child) if values else 0
                    found.append((inner, child.lineno, values[max(0, at - 2):at] in [["-f", f] for f in OWN_FORMATS]))
                continue
            visit(child, inner)
    visit(tree, None)
    return found


def test_every_file_ffmpeg_opens_goes_through_the_one_place():
    """No "-i" outside obsrec.media_input, but for the few inputs the program makes itself – each behind its fixed
    format. A new one fails here until it is reviewed and named."""
    seen, bad = set(), []
    for folder in ("fogscout", "tools"):
        for name in sorted(os.listdir(os.path.join(ROOT, folder))):
            if not name.endswith(".py"):
                continue
            path = f"{folder}/{name}"
            for func, line, own in _inputs(path):
                seen.add((path, func))
                if (path, func) not in OWN_INPUTS or not (own or func == "media_input"):
                    bad.append(f"{path}:{line} ({func})")
    assert bad == []
    assert set(OWN_INPUTS) - seen == set(), "a reviewed place is gone – take it off the list"


def test_the_one_place_names_a_fixed_list_for_every_file():
    for path in ("a.mp4", "A.MKV", "a.m3u8", "a.txt", "a", "a.gif.mp4"):
        assert obsrec.media_input(path) == ["-format_whitelist", obsrec.MEDIA_FORMATS, "-i", path]
    for path in ("a.gif", "A.PNG", "a.jpg"):
        assert obsrec.media_input(path) == ["-format_whitelist", obsrec.PICTURE_FORMATS, "-i", path]
    lists = obsrec.media_input("list.txt", parts=obsrec.MEDIA_FORMATS)
    assert lists == ["-f", "concat", "-safe", "0", "-format_whitelist", "concat," + obsrec.MEDIA_FORMATS, "-i", "list.txt"]
    for formats in (obsrec.MEDIA_FORMATS, obsrec.PICTURE_FORMATS):
        assert not {"concat", "hls", "dash", "webm_dash_manifest"} & set(formats.split(","))
