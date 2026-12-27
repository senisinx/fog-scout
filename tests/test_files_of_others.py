"""Recordings and clips take a free name and never the place of another file; only what the recorder made or read itself is
replaced or removed. Made-up files in the test's folder, a stand-in for OBS."""
import errno
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fogscout import fsops, obsrec  # noqa: E402
from test_obsrec import _clip_of, _drain, _instant  # noqa: E402

THEIRS = b"another file"
R = obsrec.Recorder


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(obsrec, "RENAME_WAIT", 0.0)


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
    assert go(then) == (rnd, os.path.basename(pre), 0.0, False)
    assert {p: read(p) for p in (pre, rnd) if os.path.exists(p)} == left
    (kept,) = _joined_files(tmp_path)
    assert read(tmp_path / kept) == b"preround"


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
