"""Recordings and clips take a free name and never the place of another file; only what the recorder made or read itself is
replaced or removed. Made-up files in the test's folder, a stand-in for OBS."""
import errno
import os
import subprocess
import sys
import threading
import time
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fogscout import fsops, obsrec  # noqa: E402
from test_obsrec import ROOMY, FakeObs, _clip_of, _drain, _instant, _recorder  # noqa: E402

THEIRS = b"another file"
R = obsrec.Recorder


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(obsrec, "RENAME_WAIT", 0.0)
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: ROOMY)


def put(path, data=THEIRS):
    with open(path, "wb") as f:
        f.write(data)
    return str(path)


def read(path):
    with open(path, "rb") as f:
        return f.read()


@pytest.fixture
def taken_once(monkeypatch):
    """The name a file is to get is taken in the moment before the rename – once; the names it happened to."""
    real, taken = fsops.create_exclusive, []

    def move(src, dst):
        if not taken:
            taken.append(put(dst))
        return real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", move)
    return taken


# ------------------------------------------------------------------ the names
def test_a_taken_name_leads_to_the_next_free_one(tmp_path, taken_once):
    src = put(tmp_path / "a.mkv", b"mine")
    dest = tmp_path / "sub"
    dest.mkdir()
    got = R._move_new(src, str(dest), "r.mkv")
    assert got == str(dest / "r (2).mkv") and read(got) == b"mine" and not os.path.exists(src)
    assert read(taken_once[0]) == THEIRS


def test_a_fixed_name_that_is_taken_leaves_both_files(tmp_path):
    src, dst = put(tmp_path / "a", b"mine"), put(tmp_path / "b")
    assert R._move(src, dst) == src and read(src) == b"mine" and read(dst) == THEIRS


def test_a_name_that_is_always_taken_or_a_locked_file_ends(tmp_path, monkeypatch):
    src, tries = put(tmp_path / "a.mkv", b"mine"), []

    def always(_src, dst):
        tries.append(put(dst))
        raise FileExistsError(errno.EEXIST, "there", dst)
    monkeypatch.setattr(fsops, "create_exclusive", always)
    assert R._move_new(src, str(tmp_path), "r.mkv") == src and len(set(tries)) == obsrec.FREE_NAMES
    tries.clear()

    def locked(_src, dst):
        tries.append(dst)
        raise PermissionError(errno.EACCES, "held", dst)
    monkeypatch.setattr(fsops, "create_exclusive", locked)
    assert R._move_new(src, str(tmp_path), "s.mkv", 3) == src and len(tries) == 3 and read(src) == b"mine"


def _filed(tmp_path, pre=False):
    """A round of now filed away by the recorder; its entries."""
    posted = []
    r = R(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), merge=False)
    now = obsrec.time.time()
    rec = {"t": now, "since": now - 5, "label": "Coal Tower", "role": "killer", "killer": "Nurse"}
    if pre:
        rec["pre"] = put(tmp_path / "Replay_1.mkv", b"pre" * 2000)
    r._file_away(rec, put(tmp_path / "obs.mkv", b"round" * 2000))
    return obsrec.load_index(str(tmp_path))


def test_a_round_whose_name_was_taken_is_filed_under_the_next(tmp_path, taken_once):
    (e,) = _filed(tmp_path)
    assert read(taken_once[0]) == THEIRS
    assert e.file.endswith(" (2).mkv") and read(tmp_path / e.file) == b"round" * 2000


def test_a_pre_roll_whose_name_was_taken_is_filed_under_the_next(tmp_path, monkeypatch):
    real, taken = fsops.create_exclusive, []

    def move(src, dst):
        if "(Vorlauf)" in dst and not taken:
            taken.append(put(dst))
        return real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", move)
    (e,) = _filed(tmp_path, pre=True)
    assert read(taken[0]) == THEIRS and e.pre.endswith("(Vorlauf) (2).mkv") and read(tmp_path / e.pre) == b"pre" * 2000
    assert read(tmp_path / e.file) == b"round" * 2000


def test_a_round_moved_to_farming_takes_the_next_name(tmp_path, taken_once):
    put(tmp_path / "a.mkv", b"mine")
    obsrec.save_index(str(tmp_path), [obsrec.Recording(t=100.0, file="a.mkv")])
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), farming_sub=True)
    r._set_farming(100.0, True)
    (e,) = obsrec.load_index(str(tmp_path))
    assert e.file == obsrec.FARMING_DIR + "/a (2).mkv" and read(tmp_path / e.file) == b"mine"
    assert read(taken_once[0]) == THEIRS


# ------------------------------------------------------------------ the instant clip
def test_the_kept_buffer_takes_the_next_name_and_is_listed(tmp_path, monkeypatch, taken_once):
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=lambda args: (1, b"Conversion failed!"))
    d = _drain(posted)[-1][1]
    cdir = tmp_path / obsrec.CLIPS_DIR
    assert read(taken_once[0]) == THEIRS and d["ok"] and d["file"].endswith("(Sofort-Clip) (2).mkv")
    assert read(d["path"]) != THEIRS and [c.file for c in obsrec.load_clips(str(cdir))] == [d["file"]]


def test_a_file_where_the_cut_is_written_is_neither_the_clip_nor_removed(tmp_path, monkeypatch):
    seen = []

    def cut(args):
        seen.append(put(args[-1]))
        return 0, b"File '%s' already exists. Exiting.\n" % args[-1].encode()
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    assert read(seen[0]) == THEIRS and d["whole"] and read(d["path"]) != THEIRS


def test_the_cut_is_written_into_a_new_folder_that_goes_again(tmp_path, monkeypatch):
    cdir = str(tmp_path / obsrec.CLIPS_DIR)
    seen = []

    def cut(args):
        own = os.path.dirname(args[-1])
        seen.append((os.path.dirname(own), os.listdir(own)))
        put(args[-1], b"the cut")
        return 0, b""
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    assert seen == [(cdir, [])] and read(d["path"]) == b"the cut" and d["whole"] is False and d["seconds"] == 45
    assert sorted(os.listdir(cdir)) == sorted([d["file"], obsrec.CLIPS_INDEX])


def test_without_a_folder_for_the_cut_the_buffer_is_kept(tmp_path, monkeypatch):
    real = os.mkdir

    def full(path, *a, **k):
        if os.path.basename(path).startswith(".cut."):
            raise OSError(errno.ENOSPC, "No space left on device")
        return real(path, *a, **k)
    monkeypatch.setattr(os, "mkdir", full)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    d = _drain(posted)[-1][1]
    assert d["ok"] and d["whole"] and os.path.getsize(d["path"])


def test_a_buffer_swapped_during_the_cut_is_not_removed(tmp_path, monkeypatch):
    def cut(args):
        src = args[args.index("-i") + 1].removeprefix("file:")
        os.replace(src, src + ".moved")
        put(src)
        swapped.append(src)
        put(args[-1], b"the cut")
        return 0, b""
    swapped = []
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    assert read(d["path"]) == b"the cut" and read(swapped[0]) == THEIRS
    assert d["whole"] is True and d["mix"] is False                  # of whose video it is, nobody knows: not by itself


def test_a_buffer_swapped_during_a_cut_that_fails_stays_where_it_is(tmp_path, monkeypatch):
    def cut(args):
        src = args[args.index("-i") + 1].removeprefix("file:")
        os.replace(src, src + ".moved")
        swapped.append(put(src))
        return 1, b"Conversion failed!"
    swapped = []
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    cdir = str(tmp_path / obsrec.CLIPS_DIR)
    assert d["ok"] is False and d["why"] and read(swapped[0]) == THEIRS
    assert not obsrec.load_clips(cdir) and not [n for n in os.listdir(cdir) if n != obsrec.CLIPS_INDEX]


def test_a_buffer_swapped_while_its_length_is_looked_at_stays_too(tmp_path, monkeypatch):
    def look(path, *a, **k):
        if tried and not swapped:                                    # the look after the cut that failed
            os.replace(path, path + ".moved")
            swapped.append(put(path))
        return 300.0
    tried, swapped = [], []
    monkeypatch.setattr(obsrec, "media_duration", look)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=lambda args: (tried.append(1) or 1, b"Conversion failed!"))
    assert _drain(posted)[-1][1]["ok"] is False and read(swapped[0]) == THEIRS


# ------------------------------------------------------------------ how long the cut is
def _lengths(monkeypatch, clip, buffer):
    monkeypatch.setattr(obsrec, "media_duration", lambda path, *a, **k: clip if obsrec.CLIPS_DIR in path else buffer)


GAP = obsrec.BUFFER_SLACK_S + getattr(obsrec, "KEY_GAP_S", 20)


@pytest.mark.parametrize("clip, buffer, whole", [
    (45.0, 300.0, False), (30.0, 30.0, False),                       # as asked; a buffer shorter than that
    (45.0 + GAP, 300.0, False), (46.0 + GAP, 300.0, True),           # from the key frame before; from before that
    (47.0, None, False), (48.0, None, True)])                        # the end of the buffer was not known to ffmpeg
def test_a_cut_much_longer_than_asked_is_a_whole_buffer(tmp_path, monkeypatch, clip, buffer, whole):
    _lengths(monkeypatch, clip, buffer)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    d = _drain(posted)[-1][1]
    (c,) = obsrec.load_clips(str(tmp_path / obsrec.CLIPS_DIR))
    assert d["ok"] and d["whole"] is whole and d["file"].endswith(".mp4") and c.file == d["file"]
    assert d["seconds"] == (int(clip) if whole else 45) == c.seconds
    assert not [n for n in os.listdir(tmp_path) if n.startswith("Replay_")]        # all of it is in the clip


@pytest.fixture
def certain(monkeypatch):
    """The sound of the buffer is known: the tracks are where the mix takes them from, for as long as it reaches back."""
    monkeypatch.setattr(R, "_reaches", staticmethod(lambda *a: True))
    monkeypatch.setattr(obsrec, "tracks_fit", lambda *a: True)


@pytest.mark.parametrize("swap", [False, True])
def test_a_buffer_swapped_while_it_is_looked_at_after_the_cut_is_no_clip_as_asked(tmp_path, monkeypatch, certain, swap):
    """48 s instead of 45: right when the buffer has a length – and that is then asked of another file. Not uploaded by itself."""
    swapped = []

    def look(path, *a, **k):
        if obsrec.CLIPS_DIR in path:
            return 48.0
        if swap and not swapped:
            os.replace(path, path + ".moved")
            swapped.append(put(path))
        return 300.0
    monkeypatch.setattr(obsrec, "media_duration", look)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=5)
    d = _drain(posted)[-1][1]
    assert d["ok"] and d["whole"] is swap and d["mix"] is not swap
    assert not swap or read(swapped[0]) == THEIRS


def test_a_clip_much_longer_than_asked_keeps_what_is_known_of_its_sound(tmp_path, monkeypatch, certain):
    """It does not go up by itself, but by hand – which asks for the sound."""
    _lengths(monkeypatch, 80.0, 300.0)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=5)
    d = _drain(posted)[-1][1]
    (c,) = obsrec.load_clips(str(tmp_path / obsrec.CLIPS_DIR))
    assert d["whole"] is True and d["mix"] is True and c.mix


@pytest.mark.parametrize("none", [None, 0.0])
def test_a_cut_without_a_length_is_none_and_the_buffer_is_kept(tmp_path, monkeypatch, none):
    _lengths(monkeypatch, none, 300.0)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    d = _drain(posted)[-1][1]
    assert d["ok"] and d["whole"] and d["file"].endswith(".mkv") and d["seconds"] == 300
    assert sorted(os.listdir(tmp_path / obsrec.CLIPS_DIR)) == sorted([d["file"], obsrec.CLIPS_INDEX])


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("known", [True, False], ids=["with a length", "without one"])
def test_a_buffer_without_a_length_is_not_taken_for_a_cut_with_real_ffmpeg(tmp_path, monkeypatch, known):
    ff, src = obsrec.ffmpeg_exe(), str(tmp_path / "Replay_real.mkv")
    rc, err = obsrec._run([ff, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=duration=30:size=64x64:rate=10",
                           "-c:v", "mpeg4", "-g", "20", *([] if known else ["-live", "1"]), src], timeout=120)
    assert rc == 0 and (obsrec.media_duration(src) is not None) is known, err
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, clip_s=5)
        monkeypatch.setattr(r, "_save_replay", lambda c: src)
        r._instant_clip({"label": "Coal Tower"})
    finally:
        obs.stop()
    d = _drain(posted)[-1][1]
    long = obsrec.media_duration(d["path"])
    assert d["ok"] and d["whole"] is (not known) and (long < 8 if known else long > 29 and d["seconds"] >= 29)


@pytest.mark.parametrize("leaving", [False, True])
def test_after_a_failed_cut_the_buffer_is_measured_shortly_and_not_while_leaving(tmp_path, monkeypatch, leaving):
    asked = []
    monkeypatch.setattr(obsrec, "media_duration", lambda path, *a, **k: asked.append((path, k.get("timeout"))) or 300.0)
    made = []
    init = R.__init__
    monkeypatch.setattr(R, "__init__", lambda self, post: (init(self, post), made.append(self))[0])

    def cut(args):
        if leaving:
            made[-1].quit()                                          # from the window, while the recorder is busy here
        return 1, b"Conversion failed!"
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    looks = [t for path, t in asked if obsrec.CLIPS_DIR not in path]
    assert d["ok"] and d["whole"] and d["seconds"] == (0 if leaving else 300)
    assert looks[1 if len(looks) > 1 else 0:] == ([] if leaving else [5.0])


@pytest.mark.parametrize("length", [45.0, 60.0])
def test_a_cut_done_while_leaving_is_not_followed_by_a_second_look(tmp_path, monkeypatch, made, length):
    """Without it a clip that may be too long is taken for one: it does not go up by itself."""
    asked = []
    monkeypatch.setattr(obsrec, "media_duration", lambda path, *a, **k: asked.append(path) or length)

    def cut(args):
        made[-1].quit()
        put(args[-1], b"clip")
        return 0, b""
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    assert d["ok"] and d["file"].endswith(".mp4") and d["whole"] is (length > 45) and len(asked) == 1


@pytest.fixture
def made(monkeypatch):
    """The recorders made since, to quit them from the window's side while they are busy."""
    out, init = [], R.__init__
    monkeypatch.setattr(R, "__init__", lambda self, post: (init(self, post), out.append(self))[0])
    return out


SAYS = "import sys; sys.stderr.write('  Duration: 00:00:{}.00, start\\n' + '  Stream #0:1: Audio: aac\\n' * 5)"
RUNS = ["the tracks", "how far it reaches", "the cut", "how long the clip is", "how long the buffer is"]


@pytest.mark.parametrize("hangs", range(len(RUNS)), ids=RUNS)
def test_quitting_does_not_wait_for_an_ffmpeg_that_hangs(tmp_path, monkeypatch, made, hangs):
    """The program waits a few seconds for the recorder, which has a recording of OBS to stop and to file. The buffer is a
    clip all the same, whole when it was not cut."""
    monkeypatch.setattr(obsrec, "CLIP_QUIT_S", 0.5, raising=False)
    monkeypatch.setattr(obsrec, "tracks_fit", lambda *a: True)
    monkeypatch.setattr(R, "_written_tracks", lambda self, c: 31)
    monkeypatch.setattr(R, "_sure_for", lambda self, t: 900.0)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    real, started = subprocess.Popen, []

    def popen(args, *a, **k):
        n = len(started)
        if n == hangs:
            code = "import time; time.sleep(60)"
            threading.Timer(0.2, made[-1].quit).start()
        elif args[-2] == "-i":
            code = SAYS.format(48)
        else:
            put(args[-1], b"clip")
            code = "pass"
        started.append(real([sys.executable, "-I", "-S", "-c", code], *a, **k))
        return started[-1]
    monkeypatch.setattr(obsrec.subprocess, "Popen", popen)
    obs = FakeObs(record_dir=str(tmp_path), replay=True)
    obs.start()
    try:
        r, posted = _recorder(obs, str(tmp_path), pre=False, instant=True, clip_s=45)
        begun = time.monotonic()
        r._instant_clip({"label": "Coal Tower"})
        took = time.monotonic() - begun
    finally:
        obs.stop()
    d = _drain(posted)[-1][1]
    # generous: a busy PC needs its time for five Pythons; one that waits needs the 30 s of a probe at least
    assert took < 20 and len(started) == hangs + 1 and started[-1].wait(5) is not None
    assert d["ok"] and d["whole"] is True and os.path.exists(d["path"])
    assert d["file"].endswith(".mp4" if hangs == 4 else ".mkv")
    assert sorted(os.listdir(tmp_path / obsrec.CLIPS_DIR)) == sorted([d["file"], obsrec.CLIPS_INDEX])


def test_a_run_that_can_be_stopped_says_what_ffmpeg_said():
    def go(code, stop, timeout=20):
        return obsrec._run([sys.executable, "-I", "-S", "-c", code], timeout, stop)
    talk = "import sys; sys.stderr.write('x' * 300000); sys.exit(3)"        # more than a pipe holds
    rc, err = go(talk, lambda: False)
    assert (rc, len(err)) == (3, 300000)
    begun = time.monotonic()
    assert go("import time; time.sleep(25)", lambda: False, 0.5)[0] == 1 and go(talk, lambda: True)[0] == 1
    assert obsrec._run(["no such program.exe"], 5, lambda: False)[0] == 1 and time.monotonic() - begun < 15


@pytest.mark.parametrize("ffmpeg", ["ffmpeg", None], ids=["cut failed", "no ffmpeg"])
def test_a_whole_buffer_says_so_with_its_own_length(tmp_path, monkeypatch, ffmpeg):
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: 299.6)
    posted, _calls = _instant(tmp_path, monkeypatch, ffmpeg, cut=lambda args: (1, b"Conversion failed!"))
    d = _drain(posted)[-1][1]
    want = 299 if ffmpeg else 0                                      # without ffmpeg: not known
    (c,) = obsrec.load_clips(str(tmp_path / obsrec.CLIPS_DIR))
    assert d["ok"] and d["whole"] is True and d["mix"] is False and d["seconds"] == want == c.seconds and not c.mix


# ------------------------------------------------------------------ pre-roll and round into one
@pytest.fixture
def join(tmp_path, monkeypatch):
    """join(during) – _join of two made-up files; ``during()`` runs while ffmpeg reads them."""
    pre, rnd = put(tmp_path / "a (Vorlauf).mkv", b"pre"), put(tmp_path / "a.mkv", b"round")

    def go(during):
        def merge(parts, out, ffmpeg=None, run=None):
            put(out, b"".join(map(read, parts)))
            during()
            return True
        monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
        monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: 3.0)
        monkeypatch.setattr(obsrec, "merge_files", merge)
        return R._join(str(tmp_path), pre, rnd)
    return go, pre, rnd


def _joined_files(folder):
    return [n for n in os.listdir(folder) if "(zusammen " in n]


def test_the_two_files_that_were_read_become_one(join, tmp_path):
    go, pre, rnd = join
    assert go(lambda: None) == (rnd, "", 3.0, True)
    assert read(rnd) == b"preround" and os.listdir(tmp_path) == ["a.mkv"]


@pytest.mark.parametrize("which", ["round", "pre-roll"])
@pytest.mark.parametrize("how", ["swapped", "gone", "written on"])
def test_a_part_that_is_another_file_now_stops_the_join(join, tmp_path, which, how):
    """Nothing is replaced or removed, and the joined video stays: it may be the only copy of the round."""
    go, pre, rnd = join
    path = rnd if which == "round" else pre

    def during():
        if how == "written on":
            with open(path, "ab") as f:
                f.write(b"!")
            return
        os.replace(path, path + ".moved")
        if how == "swapped":
            put(path)
    left = {}

    def then():
        during()
        left.update((p, read(p)) for p in (pre, rnd) if os.path.exists(p))
    got = go(then)
    assert {p: read(p) for p in (pre, rnd) if os.path.exists(p)} == left
    (kept,) = _joined_files(tmp_path)
    assert read(tmp_path / kept) == b"preround"
    assert got == (str(tmp_path / kept), "", 3.0, True)                      # the recorder's own file, no other name


@pytest.mark.parametrize("which", ["round", "pre-roll"])
@pytest.mark.parametrize("locked", [False, True], ids=["", "index locked"])
def test_the_entry_of_such_a_round_names_the_joined_video_only(tmp_path, monkeypatch, which, locked):
    theirs, posted = [], []

    def merge(parts, out, ffmpeg=None, run=None):
        put(out, b"".join(map(read, parts)))
        path = parts[which == "round"]
        os.replace(path, path + ".moved")
        theirs.append(put(path))
        if locked:
            monkeypatch.setattr(obsrec, "save_index", no)
        return True

    def no(*_a):
        raise PermissionError(errno.EACCES, "held")
    save = obsrec.save_index
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: 3.0)
    monkeypatch.setattr(obsrec, "merge_files", merge)
    monkeypatch.setattr(obsrec, "check_file", lambda *_a: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda *_a: None)
    r = R(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), merge=True)
    now = obsrec.time.time()
    r._file_away({"t": now, "since": now - 5, "label": "Coal Tower", "marks": [10.0], "inputs": [(1.0, 65)],
                  "pre": put(tmp_path / "Replay_1.mkv", b"pre")}, put(tmp_path / "obs.mkv", b"round"))
    if locked:
        monkeypatch.setattr(obsrec, "save_index", save)
        r._late_steps(force=True)
    (e,) = obsrec.load_index(str(tmp_path))
    assert "(zusammen " in e.file and read(tmp_path / e.file) == b"preround" and e.pre == ""
    assert e.marks == [13.0] and e.pre_s == 3.0 and "merge_failed" not in e.extra
    assert e.inputs == e.file + ".inputs.json" and (tmp_path / e.inputs).exists()
    assert [d["file"] for k, d in posted if k == "saved"][-1] == e.file
    left, deleted = obsrec.prune(str(tmp_path), [e], limit=1, reserve=0, free=10 ** 12)
    assert not left and e.file in deleted and read(theirs[0]) == THEIRS       # making room never takes theirs


# ------------------------------------------------------------------ little room on the drive
@pytest.mark.parametrize("locked", [False, True], ids=["", "index locked"])
@pytest.mark.parametrize("kw", [{"free": 8 * 2 ** 30}, {"free": 3 * 2 ** 40, "limit": 1}], ids=["reserve", "limit"])
def test_the_recording_just_filed_is_not_the_one_that_makes_room(tmp_path, monkeypatch, kw, locked):
    put(tmp_path / "old.mkv", b"old")
    obsrec.save_index(str(tmp_path), [obsrec.Recording(t=100.0, end=1000.0, file="old.mkv")])
    free, posted, save, tries = kw["free"], [], obsrec.save_index, []
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: SimpleNamespace(total=4 * 2 ** 40, used=0, free=free))
    real = obsrec.prune
    monkeypatch.setattr(obsrec, "prune", lambda f, recs, limit, **k: real(f, recs, kw.get("limit", limit), **k))

    def save_index(*a):
        tries.append(1)
        if locked and len(tries) == 1:
            raise PermissionError(errno.EACCES, "held")
        save(*a)
    monkeypatch.setattr(obsrec, "save_index", save_index)
    r = R(lambda kind, **d: posted.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), merge=False)

    def round_(n):
        now = obsrec.time.time() + n
        r._file_away({"t": now, "since": now - 9, "label": f"Map {n}"}, put(tmp_path / f"obs{n}.mkv", b"round" * 2000))
        r._late_steps(force=True)
        return [e.file for e in obsrec.load_index(str(tmp_path))]
    (first,) = round_(1)                                             # the older one went for it
    assert read(tmp_path / first) == b"round" * 2000 and not (tmp_path / "old.mkv").exists()
    (second,) = round_(2)                                            # and it goes for the next
    assert "Map 2" in second and os.path.exists(tmp_path / second) and not os.path.exists(tmp_path / first)


@pytest.mark.parametrize("known", [True, False], ids=["", "the files in use known later"])
def test_an_entry_made_up_for_later_does_not_take_the_newest_recording(tmp_path, monkeypatch, known):
    """The index was locked when the first round ended. The second is filed; then the first gets its entry, with a full drive."""
    gb = 2 ** 30
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda p: SimpleNamespace(total=100 * gb, used=0, free=8 * gb))
    monkeypatch.setattr(obsrec, "check_file", lambda *a: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    save, locked = obsrec.save_index, [True]

    def save_index(*a):
        if locked:
            raise PermissionError(errno.EACCES, "held")
        save(*a)
    monkeypatch.setattr(obsrec, "save_index", save_index)
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), merge=False)
    if not known:
        r.protect(None)
    now = time.time()
    for n in (1, 2):
        r._file_away({"t": now + n, "since": now - 9, "label": f"Map {n}"}, put(tmp_path / f"obs{n}.mkv", b"round" * 2000))
        locked.clear()
    r._late_steps(force=True)
    r.protect(())
    r._make_room()
    left = [e.file for e in obsrec.load_index(str(tmp_path))]
    assert any("Map 2" in f for f in left) and all(os.path.exists(tmp_path / f) for f in left)


@pytest.mark.parametrize("moves", [(True,), (True, False)], ids=["to farming", "and back"])
def test_the_newest_recording_is_kept_under_its_new_name_too(tmp_path, monkeypatch, moves):
    """As above, and the second round is moved before the first one gets its entry."""
    gb = 2 ** 30
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda p: SimpleNamespace(total=100 * gb, used=0, free=8 * gb))
    monkeypatch.setattr(obsrec, "check_file", lambda *a: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    save, locked = obsrec.save_index, [True]

    def save_index(*a):
        if locked:
            raise PermissionError(errno.EACCES, "held")
        save(*a)
    monkeypatch.setattr(obsrec, "save_index", save_index)
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), merge=False, farming_sub=True)
    now = time.time()
    for n in (1, 2):
        r._file_away({"t": now + n, "since": now - 9, "label": f"Map {n}"}, put(tmp_path / f"obs{n}.mkv", b"round" * 2000))
        locked.clear()
    (name,) = [e.file for e in obsrec.load_index(str(tmp_path))]
    put(tmp_path / name.replace("Map", "Other"))                      # another one's file: nothing to do with it
    for on in moves:
        if not on:
            put(tmp_path / name)                                      # its old name is taken: it comes back as "(2)"
        r._set_farming(now + 2, on)
    r._late_steps(force=True)
    (left,) = [e.file for e in obsrec.load_index(str(tmp_path)) if "Map 2" in e.file]
    assert left != name and read(tmp_path / left) == b"round" * 2000


@pytest.mark.parametrize("then", ["moved", "filed"])
def test_the_newest_recording_of_one_folder_is_not_that_of_another(tmp_path, monkeypatch, then):
    """The first round waits for its entry, the second is filed. The recordings go to another folder now, where one has the same
    name: it is moved, or the next round is filed there. Then the first round gets its entry in the folder of before."""
    gb = 2 ** 30
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda p: SimpleNamespace(total=100 * gb, used=0, free=8 * gb))
    monkeypatch.setattr(obsrec, "check_file", lambda *a: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    save, locked = obsrec.save_index, [True]

    def save_index(*a):
        if locked:
            raise PermissionError(errno.EACCES, "held")
        save(*a)
    monkeypatch.setattr(obsrec, "save_index", save_index)
    one, two = tmp_path / "one", tmp_path / "two"
    r = R(lambda *a, **k: None)
    now = time.time()

    def file(folder, n):
        folder.mkdir(exist_ok=True)
        r.cfg = obsrec.Config(on=True, folder=str(folder), merge=False, farming_sub=True)
        r._file_away({"t": now + n, "since": now - 9, "label": f"Map {n}"}, put(folder / f"obs{n}.mkv", b"round" * 2000))
    file(one, 1)
    locked.clear()
    file(one, 2)
    (name,) = [e.file for e in obsrec.load_index(str(one))]
    two.mkdir()
    put(two / name)
    save(str(two), [obsrec.Recording(t=now - 99, file=name)])
    if then == "moved":
        r.cfg = obsrec.Config(on=True, folder=str(two), merge=False, farming_sub=True)
        r._set_farming(now - 99, True)
        assert [e.file for e in obsrec.load_index(str(two))] == [f"{obsrec.FARMING_DIR}/{name}"]
    else:
        file(two, 3)                                                  # with a full drive the older one goes for it
        (e,) = obsrec.load_index(str(two))
        assert "Map 3" in e.file and not os.path.exists(two / name)
    r._late_steps(force=True)
    assert name in [e.file for e in obsrec.load_index(str(one))] and read(one / name) == b"round" * 2000


@pytest.mark.parametrize("on", [True, False])
@pytest.mark.parametrize("stays", [True, False])
def test_what_belongs_to_a_video_moves_only_with_it(tmp_path, monkeypatch, on, stays):
    """Another recording of that name lies in the other folder: its inputs and events would be the wrong ones."""
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), farming_sub=True)
    (tmp_path / obsrec.FARMING_DIR).mkdir()
    here, there = ("", obsrec.FARMING_DIR + "/") if on else (obsrec.FARMING_DIR + "/", "")
    names = {"file": here + "Map 1.mkv", "inputs": here + "Map 1.mkv.inputs.json", "events": here + "Map 1.mkv.events.json"}
    for n in names.values():
        put(tmp_path / n, b"mine")
    obsrec.save_index(str(tmp_path), [obsrec.Recording(t=5.0, farming=not on, **names)])
    real = fsops.create_exclusive

    def move(src, dst):
        if stays and src.endswith(".mkv"):
            raise PermissionError(errno.EACCES, "held", src)
        return real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", move)
    r._set_farming(5.0, on)
    (e,) = obsrec.load_index(str(tmp_path))
    want = names if stays else {k: there + os.path.basename(n) for k, n in names.items()}
    assert e.farming is on and {k: getattr(e, k) for k in names} == want
    assert all(read(tmp_path / n) == b"mine" for n in want.values()) and len(_videos(tmp_path)) == 1
    stays = False                                                     # let go: asked for again, all of it follows
    r._set_farming(5.0, on)
    (e,) = obsrec.load_index(str(tmp_path))
    assert {getattr(e, k) for k in names} == {there + os.path.basename(n) for n in names.values()}


@pytest.fixture
def farming_round(tmp_path, monkeypatch):
    """farming_round(held, quitting, merge) – a farming round with a pre-roll is filed while what ``held`` names cannot be moved.
    (recorder, its entry)."""
    monkeypatch.setattr(obsrec, "check_file", lambda *a: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: 3.0)

    def merge_files(parts, out, *a, **k):
        put(out, b"".join(read(p) for p in parts))
        return True
    monkeypatch.setattr(obsrec, "merge_files", merge_files)                  # a test may let it fail
    real, holding = fsops.create_exclusive, []

    def move(src, dst):
        if os.path.basename(src) in holding:
            raise PermissionError(errno.EACCES, "held", src)
        return real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", move)

    def go(held, quitting=False, merge=False, folder=tmp_path, at=None):
        at = at or folder
        r = R(lambda *a, **k: None)
        r.cfg = obsrec.Config(on=True, folder=str(folder), merge=merge, farming_sub=True)
        r._quitting, holding[:] = quitting, held
        now = time.time()
        r._file_away({"t": now, "since": now - 9, "label": "Map", "farming": True, "marks": [4.0], "pre": put(at / "Replay.mkv", b"pre"),
                      "inputs": [(1.0, 87)], "events": [(2.0, "hook", 1)]}, put(at / "obs.mkv", b"round"))
        holding.clear()
        return r, (obsrec.load_index(str(folder)) or [None])[-1]
    return go


SUB = obsrec.FARMING_DIR + "/"


@pytest.mark.parametrize("quitting", [False, True])
@pytest.mark.parametrize("held", [["obs.mkv"], ["Replay.mkv"], ["obs.mkv", "Replay.mkv"]], ids=["round", "pre-roll", "both"])
def test_a_farming_round_that_cannot_be_moved_is_listed_where_it_lies(tmp_path, farming_round, held, quitting):
    _r, e = farming_round(held, quitting)
    where = "" if "obs.mkv" in held else SUB
    assert e.farming and e.marks == [4.0] and read(tmp_path / e.file) == b"round" and read(tmp_path / e.pre) == b"pre"
    assert (e.file == "obs.mkv") is ("obs.mkv" in held) and e.file.startswith(where)
    assert (e.pre == "Replay.mkv") is ("Replay.mkv" in held) and (held == ["Replay.mkv"] or e.pre.startswith(where))
    assert (e.inputs, e.events) == (e.file + ".inputs.json", e.file + ".events.json")
    assert os.path.exists(tmp_path / e.inputs) and os.path.exists(tmp_path / e.events)


@pytest.mark.parametrize("held", [["obs.mkv"], ["Replay.mkv"], ["obs.mkv", "Replay.mkv"]], ids=["round", "pre-roll", "both"])
def test_a_farming_round_that_cannot_be_moved_is_joined_where_it_lies(tmp_path, farming_round, held):
    _r, e = farming_round(held, merge=True)
    assert read(tmp_path / e.file) == b"preround" and (e.pre, e.marks, e.pre_s) == ("", [7.0], 3.0)
    assert (e.file == "obs.mkv") is ("obs.mkv" in held) and len(_videos(tmp_path)) == 1


def test_a_pre_roll_that_stayed_is_named_where_it_lies_when_the_join_fails(tmp_path, farming_round, monkeypatch):
    monkeypatch.setattr(obsrec, "merge_files", lambda *a, **k: False)
    _r, e = farming_round(["Replay.mkv"], merge=True)
    assert e.pre == "Replay.mkv" and read(tmp_path / e.pre) == b"pre" and e.file.startswith(SUB) and read(tmp_path / e.file) == b"round"


@pytest.mark.parametrize("quits", [False, True])
def test_what_belongs_to_a_video_is_not_waited_for_long_when_the_program_quits(tmp_path, monkeypatch, quits):
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), farming_sub=True)
    for n in ("Map 1.mkv", "Map 1.mkv.inputs.json"):
        put(tmp_path / n, b"mine")
    obsrec.save_index(str(tmp_path), [obsrec.Recording(t=5.0, file="Map 1.mkv", inputs="Map 1.mkv.inputs.json")])
    real, tries = fsops.create_exclusive, []

    def move(src, dst):
        if src.endswith(".json"):
            tries.append(src)
            if quits:
                r._leaving.set()
            raise PermissionError(errno.EACCES, "held", src)
        return real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", move)
    r._set_farming(5.0, True)
    (e,) = obsrec.load_index(str(tmp_path))
    assert (e.file, e.inputs) == (SUB + "Map 1.mkv", "Map 1.mkv.inputs.json")
    assert len(tries) == obsrec.QUIT_RENAME_TRIES if quits else len(tries) > obsrec.QUIT_RENAME_TRIES


def test_a_file_on_another_drive_lies_nowhere_in_the_folder(tmp_path):
    other = "Q:" if not str(tmp_path).upper().startswith("Q:") else "R:"
    assert R._lies(str(tmp_path), other + os.sep + "Map 1.mkv") is None
    assert R._lies(str(tmp_path), str(tmp_path / "Map 1.mkv")) == ("", str(tmp_path), str(tmp_path / "Map 1.mkv"))


def test_a_round_outside_the_folder_or_too_deep_in_it_is_only_told(tmp_path, farming_round):
    ours, other, deep = tmp_path / "ours", tmp_path / "other", tmp_path / "ours" / "a" / "b"
    for d in (ours, other, deep):
        d.mkdir(parents=True, exist_ok=True)
    for at in (other, deep):
        _r, e = farming_round(["obs.mkv"], folder=ours, at=at)
        assert e is None and read(at / "obs.mkv") == b"round"


def test_such_a_farming_round_is_treated_like_any_other_later(tmp_path, farming_round, monkeypatch):
    """By its flag, not by its folder: room is made with it first, its days end, it moves when asked to, it is not offered again."""
    r, e = farming_round(["obs.mkv"])
    folder = str(tmp_path)
    hours = time.time() + 3600
    assert "obs.mkv" not in [v[0] for v in obsrec.unindexed_videos(folder, obsrec.load_index(folder), hours)]
    assert "obs.mkv" in [v[0] for v in obsrec.unindexed_videos(folder, [], hours)]                # control
    r._set_farming(e.t, False)
    assert obsrec.load_index(folder)[0].file == "obs.mkv" and not obsrec.load_index(folder)[0].farming
    r._set_farming(e.t, True)
    (e,) = obsrec.load_index(folder)
    assert (e.file, e.inputs, e.events) == (SUB + "obs.mkv", SUB + "obs.mkv.inputs.json", SUB + "obs.mkv.events.json")


@pytest.mark.parametrize("how", ["room", "days"])
def test_such_a_farming_round_goes_first_and_after_its_days(tmp_path, farming_round, how):
    _r, e = farming_round(["obs.mkv"])
    folder, e.marks = str(tmp_path), []
    put(tmp_path / "older.mkv")
    old = obsrec.Recording(t=e.t - 86400 * 9, end=e.t - 86400 * 9 + 600, file="older.mkv")
    if how == "room":
        left, gone = obsrec.prune(folder, [old, e], limit=len(THEIRS), reserve=0, free=10 ** 9)
    else:
        left, gone = obsrec.prune_farming(folder, [old, e], 7, now=e.t + 86400 * 8)
    assert left == [old] and {"obs.mkv", e.pre, e.inputs, e.events} == set(gone) and os.path.exists(tmp_path / "older.mkv")


def _held(monkeypatch, r, when):
    """Every rename fails as for a file somebody holds; the program is quit at try number ``when``. Returns the tries."""
    tries = []

    def held(src, _dst):
        tries.append(src)
        if len(tries) == when:
            r.quit()
        raise PermissionError(errno.EACCES, "held", src)
    monkeypatch.setattr(fsops, "create_exclusive", held)
    return tries


@pytest.mark.parametrize("when", [0, 1, 10])
def test_quitting_ends_the_wait_for_a_file_somebody_holds(tmp_path, monkeypatch, when):
    """The recorder is at another command when the program is quit: it waits as briefly as it does while quitting, so that OBS is
    stopped in time – in all, however many files are to be moved. Each of them stays."""
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), farming_sub=True)
    names = {"file": "Map 1.mkv", "pre": "Map 1 (Vorlauf).mkv", "inputs": "Map 1.mkv.inputs.json"}
    for n in names.values():
        put(tmp_path / n, b"mine")
    obsrec.save_index(str(tmp_path), [obsrec.Recording(t=5.0, **names)])
    tries = _held(monkeypatch, r, when)
    if not when:
        r.quit()
    r._set_farming(5.0, True)
    assert max(when - 1, 0) + obsrec.QUIT_RENAME_TRIES <= len(tries) < max(when - 1, 0) + obsrec.QUIT_RENAME_TRIES + 2
    assert {os.path.basename(t) for t in tries} == {names["file"], names["pre"]}     # one try for each; the inputs stay with it
    (e,) = obsrec.load_index(str(tmp_path))
    assert e.farming and {k: getattr(e, k) for k in names} == names and all(read(tmp_path / n) == b"mine" for n in names.values())


def test_a_round_being_filed_when_the_program_is_quit_is_filed_all_the_same(tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "check_file", lambda *a: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    r = R(lambda *a, **k: None)
    r.cfg = obsrec.Config(on=True, folder=str(tmp_path), merge=False)
    tries, src = _held(monkeypatch, r, 3), put(tmp_path / "obs.mkv", b"round" * 2000)
    pre = put(tmp_path / "Replay.mkv", b"before" * 2000)
    r._file_away({"t": time.time(), "since": time.time() - 9, "label": "Map", "pre": pre}, src)
    assert tries == [src] * (2 + obsrec.QUIT_RENAME_TRIES) + [pre] and os.path.exists(pre)
    assert [e.file for e in obsrec.load_index(str(tmp_path))] == ["obs.mkv"] and os.path.exists(src)


MP4 = b"\0\0\0\x10ftypisom\0\0\0\0" + b"\0\0\0\x08moov"                       # whole, as far as recindex.whole looks


@pytest.fixture
def cut_held(tmp_path, monkeypatch, made):
    """cut_held(quits) – F8 with every source off; the cut goes well and somebody holds it. (posts, held, clips folder);
    ``held.clear()`` lets go."""
    real, held, tries = fsops.create_exclusive, [True], []

    def move(src, dst):
        if not held or not src.lower().endswith(".mp4"):
            return real(src, dst)
        tries.append(src)
        if quits_at and len(tries) == quits_at[0]:
            made[-1].quit()
        raise PermissionError(errno.EACCES, "held", src)
    quits_at = []

    def cut(args):
        put(args[-1], MP4)
        return 0, b""

    def go(quits):
        quits_at[:] = [1] if quits else []
        posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", streams=5, cut=cut, clip_sources=())
        assert len(tries) == (obsrec.QUIT_RENAME_TRIES if quits else obsrec.NAME_TRIES)
        return posted, held, tmp_path / obsrec.CLIPS_DIR
    monkeypatch.setattr(fsops, "create_exclusive", move)
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: 45.0)
    yield go
    obsrec.PARTS_WRITING.clear()


def _videos(folder):
    return sorted(f for _d, _s, fs in os.walk(folder) for f in fs if f.lower().endswith(obsrec.VIDEO_EXTS))


@pytest.mark.parametrize("quits", [False, True])
def test_a_cut_clip_somebody_holds_gets_its_name_later(tmp_path, made, cut_held, quits):
    posted, held, clips = cut_held(quits)
    r = made[-1]
    (part,) = _videos(tmp_path)                                       # the cut alone: the buffer was not kept for it
    assert part.endswith("(Sofort-Clip).mp4") and not [k for k, _d in _drain(posted) if k == "clip"]
    r._late_steps(force=True)                                         # held still
    assert _videos(tmp_path) == [part] and not [k for k, _d in _drain(posted) if k == "clip"]
    held.clear()
    r._late_steps(force=True)
    (d,) = [d for k, d in _drain(posted) if k == "clip"]
    assert d["ok"] and not d["whole"] and d["mix"] is True and d["file"] == part and d["path"] == str(clips / part)
    assert sorted(os.listdir(clips)) == sorted([part, obsrec.CLIPS_INDEX]) and read(clips / part) == MP4
    (c,) = obsrec.load_clips(str(clips))
    assert (c.file, c.kind, c.mix, c.label) == (part, "instant", True, "Coal Tower") and not r._late


def test_another_file_in_the_place_of_a_cut_clip_is_not_taken_for_it(tmp_path, made, cut_held):
    posted, held, clips = cut_held(False)
    (part,) = _videos(tmp_path)
    (own,) = [n for n in os.listdir(clips) if n != obsrec.CLIPS_INDEX]
    put(clips / own / part, THEIRS)
    held.clear()
    made[-1]._late_steps(force=True)
    (d,) = [d for k, d in _drain(posted) if k == "clip"]
    assert obsrec.load_clips(str(clips)) == [] and not d["key"].is_file(os.stat(d["path"]))      # nor does it go up by itself


def test_a_cut_clip_that_never_got_its_name_gets_it_after_the_next_start(tmp_path, made, cut_held):
    _posted, held, clips = cut_held(True)
    (part,) = _videos(tmp_path)
    (own,) = [n for n in os.listdir(clips) if n != obsrec.CLIPS_INDEX]
    held.clear()
    later = time.time() + obsrec.PART_STALE_S + 5
    assert obsrec.settle_parts(str(tmp_path), later) == [] and _videos(clips / own) == [part]   # still waited for here
    obsrec.PARTS_WRITING.clear()                                      # the program was started anew
    assert obsrec.settle_parts(str(tmp_path)) == []                   # written just now
    put(clips / part)                                                 # and the name is another one's by now
    assert obsrec.settle_parts(str(tmp_path), later) == [part.replace(".mp4", " (2).mp4")]
    assert read(clips / part) == THEIRS and read(clips / part.replace(".mp4", " (2).mp4")) == MP4 and not (clips / own).exists()


@pytest.mark.parametrize("name, data, folder", [
    ("2026-12-01 20-00 Coal Tower (Sofort-Clip).mp4", MP4[:20], ".cut.77.0123abcd.tmp"), ("holiday.mp4", MP4, ".cut.77.0123abcd.tmp"),
    ("2026-12-01 20-00 Coal Tower (Sofort-Clip).mp4", MP4, "cut"), ("2026-12-01 20-00 Coal Tower (Sofort-Clip).mp4", MP4, ".cut.77.tmp")],
    ids=["cut short", "another name", "another folder", "nearly our folder"])
def test_what_is_no_whole_clip_of_ours_stays_where_it_is(tmp_path, name, data, folder):
    at = tmp_path / obsrec.CLIPS_DIR / folder
    at.mkdir(parents=True)
    put(at / name, data)
    assert obsrec.settle_parts(str(tmp_path), time.time() + obsrec.PART_STALE_S + 5) == [] and read(at / name) == data


@pytest.mark.parametrize("quits", [False, True])
def test_a_held_buffer_is_waited_for_only_while_the_program_runs(tmp_path, monkeypatch, made, quits):
    tries, real = [], fsops.create_exclusive

    def held(src, dst):
        if not src.lower().endswith(".mkv"):
            return real(src, dst)
        tries.append(src)
        if quits and len(tries) == 1:
            made[-1].quit()
        raise PermissionError(errno.EACCES, "held", src)
    monkeypatch.setattr(fsops, "create_exclusive", held)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=lambda args: (1, b"Conversion failed!"))
    d = _drain(posted)[-1][1]
    assert len(tries) == (obsrec.QUIT_RENAME_TRIES if quits else obsrec.RENAME_TRIES)
    assert d["ok"] and d["path"] == tries[0] and os.path.exists(tries[0])          # it stays where OBS put it


def test_a_pre_roll_swapped_after_the_replace_is_not_removed_nor_kept_in_the_entry(join, monkeypatch):
    go, pre, rnd = join
    real = os.replace

    def replace(src, dst):
        real(src, dst)
        if dst == rnd:
            real(pre, pre + ".moved")
            put(pre)
    monkeypatch.setattr(os, "replace", replace)
    assert go(lambda: None) == (rnd, "", 3.0, True) and read(rnd) == b"preround" and read(pre) == THEIRS


def test_a_locked_round_leaves_both_and_no_third_file(join, tmp_path, monkeypatch):
    go, pre, rnd = join

    def replace(src, dst):
        raise PermissionError(errno.EACCES, "held", dst)
    monkeypatch.setattr(os, "replace", replace)
    assert go(lambda: None) == (rnd, os.path.basename(pre), 0.0, False)
    assert read(rnd) == b"round" and read(pre) == b"pre" and not _joined_files(tmp_path)


def test_the_clips_own_name_taken_during_the_cut(tmp_path, monkeypatch):
    def cut(args):
        put(_clip_of(str(tmp_path), args))
        put(args[-1], b"the cut")
        return 0, b""
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg", cut=cut)
    d = _drain(posted)[-1][1]
    assert read(d["path"]) == b"the cut" and d["file"].endswith(" (2).mp4") and d["whole"] is False

# ------------------------------------------------------------------ the window
@pytest.mark.parametrize("whole, auto", [(True, True), (True, False), (False, True)])
def test_a_whole_buffer_is_told_and_never_uploaded_by_itself(whole, auto):
    from fogscout.app_settings import SettingsTab
    logs, shown, sent, card = [], [], [], []
    app = SimpleNamespace(settings={"youtube_on": auto}, _yt_ready=lambda: True, _log=lambda text, *a: logs.append(text),
                          _clip_toast=lambda *a: shown.append(a), _rec_card_clip_saved=card.append,
                          _yt_auto_clip=lambda name, *a, **k: sent.append(name), _rec_dirty=False)
    SettingsTab._rec_event(app, "clip", {"ok": True, "whole": whole, "file": "a.mkv", "path": "a.mkv", "seconds": 30})
    assert sent == ([] if whole else ["a.mkv"]) and card == ["a.mkv"] and app._rec_dirty
    assert (shown[0][0] == "Clip nicht geschnitten") == whole and any("a.mkv" in t for t in logs)
    assert any("nur von Hand" in t for t in logs) == (whole and auto)
