"""FSC-0087: the entries of recordings and clips that wait for their index when the program ends are there again at the next
start, with the links of their videos; and an index that was read only in part is neither written over nor says that a clip has
no video. No OBS, no ffmpeg, no thread, Google is not asked."""
import builtins
import json
import os

import pytest

from fogscout import app_youtube, filekey, fsops, obsrec, recindex, takeover, ytupload
import test_upload_drives
import test_upload_queue
from test_filekey import _moved
from test_upload_drives import _clips, _file, _recorder, _work
from test_upload_queue import Desk, _videos
from test_upload_rest import _lock_index, _sounds, _stored as _queued

sticks, fake, small = test_upload_drives.sticks, test_upload_queue.fake, test_upload_queue.small


def _start(tmp_path, volume="V", folder=""):
    """The program's recorder after a start: it knows what its file says and nothing else."""
    r = _recorder(volume)
    if folder:
        r.cfg = obsrec.Config(on=True, folder=folder)
    new = obsrec.Recorder(r._post, str(tmp_path / obsrec.WAITING))
    new.cfg, new._look_at_space, new.said = r.cfg, r._look_at_space, r.said
    return new


def _stored(tmp_path):
    with open(tmp_path / obsrec.WAITING, encoding="utf-8") as fh:
        return json.load(fh)["entries"]


def _links(r):
    return [d["id"] for k, d in r.said if d.get("what") == "link"]


@pytest.fixture
def both(monkeypatch):
    """Both indexes are locked while ``on[0]``."""
    on = _lock_index(monkeypatch)
    real = obsrec.save_index

    def save(*a):
        if on[0]:
            raise PermissionError(13, "locked")
        return real(*a)
    monkeypatch.setattr(obsrec, "save_index", save)
    return on


def _waits(r, at, what, **more):
    """The video of a ``what`` in ``at`` is finished, its entry waits. Returns its index name."""
    if what == "clip":
        path = _file(os.path.join(at, "Clips", "a.mp4"))
        r.add_clip(filekey.of_clip(path, filekey.clip_place(path)), label="Ormond", kind="instant", mix=True, tracks=3)
        _work(r)
        return "Clips/a.mp4"
    _file(os.path.join(at, "a.mkv"))
    r._entry_later(filekey.of(at, "a.mkv", filekey.place_at(at)),
                   obsrec.Recording(t=5.0, file="a.mkv", label="Ormond", marks=[3.0], extra={"tracks": 31}), **more)
    _work(r)
    return "a.mkv"


def _entries(at, what):
    return list(_clips(at).values()) if what == "clip" else obsrec.load_index(at)


@pytest.mark.parametrize("what", ["clip", "round"])
@pytest.mark.parametrize("then", ["there", "another letter", "away at first"])
def test_an_entry_and_its_link_are_there_after_the_next_start(tmp_path, both, sticks, what, then):
    at, now = str(tmp_path / "E"), str(tmp_path / "G")
    sticks["V"], r = at, _start(tmp_path)
    rel = _waits(r, at, what)
    ident = fsops.identity(os.stat(os.path.join(at, rel)))
    r.set_link(what, rel, "vid", ident, filekey.place_at(at))
    _work(r)
    assert _links(r) == [] and not _entries(at, what)
    r._command("quit", None)
    place, both[0] = filekey.place_at(at), False
    if then != "there":
        _moved(at, now)
        sticks["V"] = now if then == "another letter" else None
    r = _start(tmp_path)
    r.set_link(what, rel, "vid", ident, place)                # as the uploader tells it, at once
    while not r.cmds.empty():
        r._command(*r.cmds.get())
    assert _links(r) == []                                    # not done with it before the entry
    if then == "away at first":
        _work(r)
        assert _links(r) == [] and len(_stored(tmp_path)) == 1
        r = _start(tmp_path)                                  # and once more
        r.set_link(what, rel, "vid", ident, place)
        _work(r)
        assert _links(r) == []
        sticks["V"] = now
    _work(r)
    _work(r)
    (e,) = _entries(sticks["V"], what)
    assert (e.file, e.label, e.yt) == (os.path.basename(rel), "Ormond", "vid") and _links(r) == ["vid"]
    assert not r._late and _stored(tmp_path) == []
    if what == "clip":
        assert (e.kind, e.mix, e.tracks) == ("instant", True, 3)
    else:                                                     # nobody can tell for certain that it is that file still
        assert (e.t, e.marks) == (5.0, [3.0]) and obsrec.adopted(e) and "tracks" not in e.extra


@pytest.mark.parametrize("what", ["clip", "round"])
def test_an_entry_that_comes_after_the_start_leaves_the_other_lines(tmp_path, both, sticks, what):
    """FSC-0108: also those that cannot be read, through every change of the index after it."""
    at = str(tmp_path / "E")
    sticks["V"], r = at, _start(tmp_path)
    rel = _waits(r, at, what)
    path = os.path.join(at, "Clips", obsrec.CLIPS_INDEX) if what == "clip" else os.path.join(at, obsrec.INDEX)
    odd = b'{"t": 3.0, "file": "c.mkv", "yt": "ab'
    with open(path, "wb") as fh:
        fh.write(b'{"t": 1.0, "file": "b.mkv", "keep": true}\n' + odd + b'\n{"t": 2.0, "file": "d.mkv", "keep": true}\n')
    for name in ("b.mkv", "c.mkv", "d.mkv"):
        _file(os.path.join(os.path.dirname(path), name))
    r._command("quit", None)
    both[0] = False
    r = _start(tmp_path)
    _work(r)

    def names():
        with open(path, "rb") as fh:
            assert fh.read().split(b"\n").count(odd) == 1
        return {e.file for e in _entries(at, what)}
    assert names() == {"b.mkv", "d.mkv", os.path.basename(rel)}
    r.set_link(what, rel, "vid", fsops.identity(os.stat(os.path.join(at, rel))), filekey.place_at(at))
    _work(r)
    assert _links(r) == ["vid"] and len(names()) == 3
    r._delete_clip(os.path.basename(rel)) if what == "clip" else r._delete_one(5.0, rel)
    assert names() == {"b.mkv", "d.mkv"} and not os.path.exists(os.path.join(at, rel))


@pytest.mark.parametrize("what", ["clip", "round"])
def test_an_entry_written_right_before_the_end_is_not_written_again(tmp_path, both, what):
    """The program ends after the index was written and before the file says so."""
    at = str(tmp_path / "rec")
    r = _start(tmp_path, folder=at)
    _waits(r, at, what)
    before, both[0] = (tmp_path / obsrec.WAITING).read_bytes(), False
    _work(r)
    (e,) = _entries(at, what)
    e.yt = "vid"
    (obsrec.save_clips if what == "clip" else obsrec.save_index)(obsrec.clips_dir(at) if what == "clip" else at, [e])
    (tmp_path / obsrec.WAITING).write_bytes(before)
    r = _start(tmp_path, folder=at)
    _work(r)
    assert _entries(at, what) == [e] and not r._late and _stored(tmp_path) == []
    if what == "round":
        assert e.extra == {"tracks": 31}


def test_a_clip_finished_after_the_end_waits_over_the_next_start_too(tmp_path, both):
    """Its round is asked for again then."""
    at, name = str(tmp_path / "rec"), "2026-12-01 20-15 Ormond – Survivor (Sofort-Clip).mp4"
    path = _file(os.path.join(at, "Clips", name))
    r = _start(tmp_path, folder=at)
    r._rest_clip(name, filekey.of_clip(path, filekey.clip_place(path)))
    _work(r)
    assert [e["what"] for e in _stored(tmp_path)] == ["rest"] and not _clips(at)
    both[0] = False
    r = _start(tmp_path, folder=at)
    _work(r)
    c = _clips(at)[name]
    assert (c.kind, c.label, c.role) == ("instant", "Ormond", "survivor") and not r._late and _stored(tmp_path) == []


def test_a_drive_that_drops_out_while_an_entry_is_written_costs_nothing(tmp_path, both, monkeypatch):
    at, real, off = str(tmp_path / "rec"), os.stat, [False]
    r = _start(tmp_path, folder=at)
    _waits(r, at, "round")
    both[0] = False

    def look(p, *a, **k):
        if off[0] and str(p).endswith("a.mkv"):
            raise FileNotFoundError(2, "gone", p)
        return real(p, *a, **k)
    monkeypatch.setattr(os, "stat", look)
    readable = obsrec.readable
    monkeypatch.setattr(obsrec, "readable", lambda f: not off[0] and readable(f))
    monkeypatch.setattr(r, "_at", lambda place: at)
    off[0] = True
    _work(r)
    assert len(r._late) == 1 == len(_stored(tmp_path))
    off[0] = False
    _work(r)
    assert [e.file for e in obsrec.load_index(at)] == ["a.mkv"] and _stored(tmp_path) == []


def test_a_joined_round_takes_the_place_of_its_first_entry_after_the_next_start(tmp_path, both):
    at = str(tmp_path / "rec")
    _file(os.path.join(at, "first.mkv"))
    recindex.save_index(at, [obsrec.Recording(t=5.0, file="first.mkv", pre="pre.mkv", keep=True)])
    _waits(_start(tmp_path, folder=at), at, "round", first="first.mkv")
    both[0] = False
    _work(_start(tmp_path, folder=at))
    (e,) = obsrec.load_index(at)
    assert (e.file, e.pre, e.marks, e.keep) == ("a.mkv", "", [3.0], True)


@pytest.mark.parametrize("what", ["clip", "round"])
def test_another_file_of_that_name_gets_no_entry_after_the_next_start(tmp_path, both, sticks, what):
    at = sticks["V"] = str(tmp_path / "rec")
    rel = _waits(_start(tmp_path), at, what)
    _file(os.path.join(at, *rel.split("/")), 70)
    both[0] = False
    r = _start(tmp_path)
    _work(r)
    assert not _entries(at, what) and not r._late and _stored(tmp_path) == []


@pytest.mark.parametrize("what", ["clip", "round"])
@pytest.mark.parametrize("there", ["another file", "none"])
def test_an_entry_of_a_folder_known_by_its_path_only_waits_for_its_own_file(tmp_path, both, sticks, what, there):
    """Another drive may have that path by now: nothing is written in it, and nothing is given up."""
    at, off, other = str(tmp_path / "E"), str(tmp_path / "off"), str(tmp_path / "other")
    r = _start(tmp_path, folder=at)
    rel = _waits(r, at, what)
    ident = fsops.identity(os.stat(os.path.join(at, *rel.split("/"))))
    r._command("quit", None)
    both[0] = False
    _moved(at, off)
    os.makedirs(os.path.join(at, "Clips"))
    if there == "another file":
        _file(os.path.join(at, *rel.split("/")), 70)
    r = _start(tmp_path, folder=at)
    r.set_link(what, rel, "vid", ident, filekey.place_at(at))
    _work(r)
    assert not _entries(at, what) and r.waiting == 1 == len(_stored(tmp_path)) and _links(r) == []
    _moved(at, other)
    _moved(off, at)
    _work(r)
    _work(r)
    (e,) = _entries(at, what)
    assert (e.label, e.yt) == ("Ormond", "vid") and not r._late and _stored(tmp_path) == []


@pytest.mark.parametrize("what", ["clip", "rest", "round"])
def test_an_entry_keeps_the_volume_of_its_folder_when_only_its_path_was_chosen(tmp_path, both, sticks, what):
    at, off = str(tmp_path / "E"), str(tmp_path / "off")
    sticks["V"], r = at, _start(tmp_path, folder=at)
    if what == "rest":
        path = _file(os.path.join(at, "Clips", "2026-12-01 20-15 Ormond – Survivor (Sofort-Clip).mp4"))
        r._rest_clip(os.path.basename(path), filekey.of_clip(path, filekey.clip_place(path)))
        _work(r)
    else:
        path = os.path.join(at, *_waits(r, at, what).split("/"))
    r._command("quit", None)
    assert [n["place"] for n in _stored(tmp_path)] == [filekey.place_at(at)] and "|" in filekey.place_at(at)
    _moved(at, off)
    sticks["V"], sticks["W"], both[0] = None, at, False
    _file(path, 70)                                           # another drive has the path, with a file of that name
    r = _start(tmp_path, folder=at)
    _work(r)
    assert not _entries(at, "clip" if what == "rest" else what) and r.waiting == 1
    sticks["V"] = off
    _work(r)
    assert [e.label for e in _entries(off, "clip" if what == "rest" else what)] == ["Ormond"] and not r._late


@pytest.mark.parametrize("what", ["clip", "rest", "round"])
def test_an_entry_noted_by_its_path_never_takes_the_volume_that_has_the_path_later(tmp_path, both, sticks, what):
    at, off, listed = str(tmp_path / "E"), str(tmp_path / "off"), "clip" if what == "rest" else what
    r = _start(tmp_path, folder=at)
    if what == "rest":
        path = _file(os.path.join(at, "Clips", "2026-12-01 20-15 Ormond – Survivor (Sofort-Clip).mp4"))
        r._rest_clip(os.path.basename(path), filekey.of_clip(path, filekey.clip_place(path)))
        _work(r)
    else:
        path = os.path.join(at, *_waits(r, at, what).split("/"))
    noted = [n["place"] for n in _stored(tmp_path)]
    r._command("quit", None)
    _moved(at, off)
    sticks["W"], both[0] = at, False
    _file(path, 70)
    for _start_again in range(2):                             # the other drive's folder is the chosen one now
        r = _start(tmp_path, volume="W")
        _work(r)
        assert [n["place"] for n in _stored(tmp_path)] == noted == [filekey.place_of("", "", at)] and not _entries(at, listed)
    sticks["W"] = None
    _moved(at, str(tmp_path / "other"))
    _moved(off, at)
    r = _start(tmp_path, folder=at)
    _work(r)
    assert [e.label for e in _entries(at, listed)] == ["Ormond"] and not r._late


# ------------------------------------------------------------------ cleaning up after a start
@pytest.fixture
def full(monkeypatch):
    """The drive is full: making room takes all it may take."""
    monkeypatch.setattr(recindex.shutil, "disk_usage", lambda _p: recindex.shutil._ntuple_diskusage(100, 100, 0))


def _tidy(r, how):
    r.protect([])
    r._expire_farming(force=True) if how == "farming" else r._make_room()


@pytest.mark.parametrize("volume", [True, False])
def test_making_up_for_an_older_round_never_takes_the_one_filed_last(tmp_path, both, sticks, full, volume):
    at = str(tmp_path / "rec")
    if volume:
        sticks["V"] = at
    r = _start(tmp_path, folder=at)
    _waits(r, at, "round")                                    # t = 5
    for name in ("old.mkv", "last.mkv"):
        _file(os.path.join(at, name))
    both[0] = False
    recindex.save_index(at, [obsrec.Recording(t=1.0, file="old.mkv"), obsrec.Recording(t=9.0, file="last.mkv")])
    r = _start(tmp_path, folder=at)
    r.protect([])
    _work(r)                                                  # its own entry does not put the room off
    assert sorted(e.file for e in obsrec.load_index(at)) == ["a.mkv", "last.mkv"] == sorted(n for n in os.listdir(at) if n.endswith(".mkv"))


def test_room_is_put_off_while_another_round_waits_there(tmp_path, both, full, monkeypatch):
    at = str(tmp_path / "rec")
    r = _start(tmp_path, folder=at)
    _waits(r, at, "round")
    for name in ("old.mkv", "b.mkv", "last.mkv"):
        _file(os.path.join(at, name))
    r._entry_later(filekey.of(at, "b.mkv", filekey.place_at(at)), obsrec.Recording(t=6.0, file="b.mkv"))
    both[0], real, off = False, os.stat, [True]
    recindex.save_index(at, [obsrec.Recording(t=1.0, file="old.mkv"), obsrec.Recording(t=9.0, file="last.mkv")])

    def look(p, *a, **k):
        if off[0] and str(p).endswith("b.mkv"):
            raise PermissionError(13, "locked", p)
        return real(p, *a, **k)
    monkeypatch.setattr(os, "stat", look)
    r = _start(tmp_path, folder=at)
    r.protect([])
    _work(r)
    assert sorted(e.file for e in obsrec.load_index(at)) == ["a.mkv", "last.mkv", "old.mkv"] and r.waiting == 1
    off[0] = False
    _work(r)
    assert "old.mkv" not in os.listdir(at) and r.waiting == 0


def test_a_round_filed_in_another_folder_does_not_give_up_the_last_one_here(tmp_path, both, sticks, full):
    at = sticks["V"] = str(tmp_path / "rec")
    _waits(_start(tmp_path), at, "round")
    for name in ("old.mkv", "last.mkv"):
        _file(os.path.join(at, name))
    both[0] = False
    recindex.save_index(at, [obsrec.Recording(t=1.0, file="old.mkv"), obsrec.Recording(t=9.0, file="last.mkv")])
    r = _start(tmp_path)
    r._filed[filekey.place_at(str(tmp_path / "other"))] = "z.mkv"             # known by its path only
    r.protect([])
    _work(r)
    _tidy(r, "room")
    assert sorted(n for n in os.listdir(at) if n.endswith(".mkv")) == ["a.mkv", "last.mkv"]


@pytest.mark.parametrize("how", ["room", "farming"])
def test_nothing_is_cleaned_up_where_a_round_of_an_earlier_start_still_waits(tmp_path, both, full, how):
    """Its first version is listed already, and its file was not looked at yet."""
    at = str(tmp_path / "rec")
    for name in ("first.mkv", "x.mkv", "new.mkv"):
        _file(os.path.join(at, name))
    listed = [obsrec.Recording(t=t, file=n, farming=True) for t, n in ((5.0, "first.mkv"), (1.0, "x.mkv"), (9.0, "new.mkv"))]
    recindex.save_index(at, listed)
    _waits(_start(tmp_path, folder=at), at, "round", first="first.mkv")
    r = _start(tmp_path, folder=at)
    r.cfg = obsrec.Config(on=True, folder=at, farming_days=1)
    r.protect([])
    r._restore()
    if how == "room":
        r._prune(at, obsrec.load_index(at), 0, "new.mkv")
    _tidy(r, how)
    assert {"first.mkv", "x.mkv", "new.mkv"} <= set(os.listdir(at))
    both[0] = False
    _work(r)
    _tidy(r, how)
    assert not os.path.exists(os.path.join(at, "x.mkv"))      # now it goes


def test_a_round_whose_folder_is_not_certain_stops_no_cleaning_up_but_its_names_stay(tmp_path, both, full, monkeypatch):
    at = str(tmp_path / "rec")
    monkeypatch.setattr(filekey, "volume_of", lambda path: ("", path))
    _waits(_start(tmp_path, folder=at), at, "round")
    both[0] = False
    _file(os.path.join(at, "a.mkv"), 70)
    _file(os.path.join(at, "x.mkv"))
    _file(os.path.join(at, "new.mkv"))
    recindex.save_index(at, [obsrec.Recording(t=t, file=n) for t, n in ((1.0, "a.mkv"), (2.0, "x.mkv"), (9.0, "new.mkv"))])
    r = _start(tmp_path, folder=at)
    r.protect([])
    _work(r)
    r._prune(at, obsrec.load_index(at), 0, "new.mkv")
    assert r.waiting == 1 and not os.path.exists(os.path.join(at, "x.mkv")) and os.path.exists(os.path.join(at, "a.mkv"))


# ------------------------------------------------------------------ links and entries of one name
@pytest.mark.parametrize("told", ["at once", "while others have their turn"])
def test_a_link_waits_for_an_entry_whose_place_is_known_by_another_name(tmp_path, both, sticks, told):
    at = str(tmp_path / "rec")
    _file(os.path.join(at, "Clips", "a.mp4"))
    recindex.save_clips(obsrec.clips_dir(at), [obsrec.Clip(file="a.mp4", t=1.0, label="Haddonfield")])
    sticks["V"] = at
    rel = _waits(_start(tmp_path), at, "clip")                # its volume is noted
    ident, both[0] = fsops.identity(os.stat(os.path.join(at, *rel.split("/")))), False
    r = _start(tmp_path, folder=at)                           # and only the path is chosen now
    r._restore()
    if told == "at once":
        r._set_link("clip", rel, "vid", ident, filekey.place_at(at))
    else:
        r._later(lambda: r._set_link("clip", rel, "vid", ident, filekey.place_at(at)), (at, "other"),
                 r._note("clip", filekey.FileKey(at, "other", "1-1"), {}))
        r._late.reverse()
        r._late_steps(force=True)
    assert _links(r) == []
    _work(r)
    _work(r)
    assert (_clips(at)["a.mp4"].label, _clips(at)["a.mp4"].yt) == ("Ormond", "vid") and _links(r) == ["vid"]


@pytest.mark.parametrize("link", ["of that file", "of a file not told", "of another file"])
def test_a_link_waits_for_an_entry_of_an_uncertain_folder_that_may_be_of_its_file(tmp_path, both, sticks, link):
    at, off = str(tmp_path / "E"), str(tmp_path / "off")
    _file(os.path.join(at, "Clips", "a.mp4"))
    recindex.save_clips(obsrec.clips_dir(at), [obsrec.Clip(file="a.mp4", t=1.0, label="Haddonfield")])
    rel = _waits(_start(tmp_path, folder=at), at, "clip")
    ident, both[0] = fsops.identity(os.stat(os.path.join(at, *rel.split("/")))), False
    _moved(at, off)
    other = _file(os.path.join(at, "Clips", "a.mp4"), 70)     # another drive has the path
    recindex.save_clips(obsrec.clips_dir(at), [obsrec.Clip(file="a.mp4", t=2.0, label="Coal Tower")])
    r = _start(tmp_path, folder=at)
    _work(r)
    assert r.waiting == 1
    if link == "of another file":
        r._set_link("clip", rel, "vid", fsops.identity(os.stat(other)), filekey.place_at(at))
        assert _links(r) == ["vid"] == [_clips(at)["a.mp4"].yt] and r.waiting == 1
        return
    _moved(at, str(tmp_path / "other"))
    _moved(off, at)
    r._set_link("clip", rel, "vid", ident if link == "of that file" else "", filekey.place_at(at))
    assert _links(r) == [] and not _clips(at)["a.mp4"].yt
    _work(r)
    _work(r)
    assert (_clips(at)["a.mp4"].label, _clips(at)["a.mp4"].yt) == ("Ormond", "vid") and _links(r) == ["vid"]


# ------------------------------------------------------------------ "not found" for a moment, a file broken in part
def test_a_file_of_waiting_entries_that_is_gone_for_a_moment_is_read_later(tmp_path, both, monkeypatch):
    at, path, left, real = str(tmp_path / "rec"), str(tmp_path / obsrec.WAITING), [1], builtins.open
    rel = _waits(_start(tmp_path, folder=at), at, "clip")

    def look(p, *a, **k):
        if p == path and left[0]:
            left[0] = 0
            raise FileNotFoundError(2, "gone", p)
        return real(p, *a, **k)
    monkeypatch.setattr(builtins, "open", look)
    both[0], r = False, _start(tmp_path, folder=at)
    r._restore()
    r._set_link("clip", rel, "vid")
    assert _links(r) == [] and len(_stored(tmp_path)) == 1
    _work(r)
    _work(r)
    assert _clips(at)["a.mp4"].yt == "vid" and _links(r) == ["vid"]


@pytest.mark.parametrize("what", ["clip", "round"])
def test_a_video_that_is_gone_for_a_moment_keeps_its_entry_waiting(tmp_path, both, sticks, monkeypatch, what):
    """Its folder answers, the file does not."""
    at = sticks["V"] = str(tmp_path / "rec")
    r, real, off = _start(tmp_path), os.stat, [True]
    name = os.path.basename(_waits(r, at, what))
    both[0] = False

    def look(p, *a, **k):
        if off[0] and str(p).endswith(name):
            raise FileNotFoundError(2, "gone", p)
        return real(p, *a, **k)
    monkeypatch.setattr(os, "stat", look)
    monkeypatch.setattr(os.path, "exists", lambda p: not (off[0] and str(p).endswith(name)))
    _work(r)
    assert len(r._late) == 1 == len(_stored(tmp_path))
    off[0] = False
    _work(r)
    assert len(_entries(at, what)) == 1 and not r._late


@pytest.mark.parametrize("how", ["one entry", "cut off", "too big"])
def test_the_whole_entries_of_a_broken_file_wait_again(tmp_path, both, monkeypatch, how):
    at, path = str(tmp_path / "rec"), tmp_path / obsrec.WAITING
    r = _start(tmp_path, folder=at)
    _waits(r, at, "clip")
    _waits(r, at, "round")
    data = path.read_bytes()
    if how == "one entry":
        path.write_bytes(data.replace(b"]}\n", b',\n{"what": "round", "rel": "b.mkv"}]}\n'))
    elif how == "cut off":
        path.write_bytes(data.replace(b"]}\n", b',\n{"what": "round", "re'))
    else:
        monkeypatch.setattr(recindex, "WAITING_MAX", len(data) + 200)
        monkeypatch.setattr(obsrec, "WAITING_MAX", len(data) + 200)
        path.write_bytes(data.replace(b"]}\n", b',\n{"what": "' + b"x" * 5000))
    said, asked, real = path.read_bytes(), [], builtins.open

    class Read:
        def __init__(self, fh):
            self.fh = fh

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            self.fh.close()

        def read(self, n=-1):
            asked.append(n)
            return self.fh.read(n)
    monkeypatch.setattr(builtins, "open", lambda p, *a, **k: Read(real(p, *a, **k)) if p == str(path) else real(p, *a, **k))
    r = _start(tmp_path, folder=at)
    r._restore()
    with real(str(path) + ".broken", "rb") as fh:
        assert fh.read() == said
    assert r.waiting == 2 and (how != "too big" or -1 not in asked)
    monkeypatch.undo()
    assert len(_stored(tmp_path)) == 2


@pytest.mark.parametrize("broken", [0, 1, 2])
def test_one_broken_line_costs_no_other_entry(tmp_path, both, broken):
    at, path = str(tmp_path / "rec"), tmp_path / obsrec.WAITING
    r = _start(tmp_path, folder=at)
    r._restore()
    for i in range(3):
        _file(os.path.join(at, f"{i}.mkv"))
        r._entry_later(filekey.of(at, f"{i}.mkv", filekey.place_at(at)), obsrec.Recording(t=float(i + 1), file=f"{i}.mkv"))
    lines = path.read_bytes().split(b"\n")
    lines[broken] = lines[broken].replace(b'"what": "round"', b'"what" "round"')
    path.write_bytes(b"\n".join(lines))
    r = _start(tmp_path, folder=at)
    r._restore()
    assert r.waiting == 2 == len(_stored(tmp_path)) and os.path.exists(str(path) + ".broken")


@pytest.mark.parametrize("how", ["read", "taken over"])
def test_the_recorder_starts_whatever_becomes_of_the_file_of_waiting_entries(tmp_path, monkeypatch, how):
    said = b'{"format": 1, "entries": []}'
    (tmp_path / obsrec.WAITING).write_bytes(said)
    r = _start(tmp_path, folder=str(tmp_path / "rec"))
    monkeypatch.setattr(*((obsrec, "load_waiting") if how == "read" else (obsrec.Recorder, "_wait_again")),
                        lambda *_a: (_ for _ in ()).throw(MemoryError()))
    r.cmds.put(("quit", None))
    r.run()                                                   # comes to its end
    assert r.cmds.empty() and (tmp_path / obsrec.WAITING).read_bytes() == said


# ------------------------------------------------------------------ how often, how long
def test_the_file_is_written_once_for_all_that_have_their_turn(tmp_path, both, monkeypatch):
    at, r, made = str(tmp_path / "rec"), _start(tmp_path, folder=str(tmp_path / "rec")), []
    for i in range(6):
        _file(os.path.join(at, f"{i}.mkv"))
        r._entry_later(filekey.of(at, f"{i}.mkv", filekey.place_at(at)), obsrec.Recording(t=float(i), file=f"{i}.mkv"))
    r._restore()
    real = obsrec.waiting_bytes
    monkeypatch.setattr(obsrec, "waiting_bytes", lambda *a: made.append(1) or real(*a))
    r._late_steps(force=True)
    assert len(made) == 1 and r.waiting == 6 == len(_stored(tmp_path))
    both[0] = False
    r._late_steps(force=True)
    assert len(made) == 2 and _stored(tmp_path) == []


@pytest.mark.parametrize("what", ["of this session", "of an earlier start", "with inputs", "no file"])
def test_the_end_waits_only_for_what_would_be_lost(tmp_path, both, monkeypatch, what):
    at, naps, tries = str(tmp_path / "rec"), [], []
    r = _start(tmp_path, folder=at)
    monkeypatch.setattr(obsrec.Recorder, "_beside", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
    _waits(r, at, "round", **({"beside": {"inputs": [(1.0, 5)]}} if what == "with inputs" else {}))
    if what == "of an earlier start":
        r = _start(tmp_path, folder=at)
        r._restore()
    if what == "no file":
        r._waiting = ""
    real = r._index_later
    monkeypatch.setattr(r, "_index_later", lambda *a: tries.append(1) or real(*a))
    monkeypatch.setattr(obsrec.time, "sleep", naps.append)
    r._command("quit", None)
    assert len(tries) == {"of this session": 1, "of an earlier start": 0}.get(what, 3)
    assert sum(naps) == (0 if what.startswith("of ") else 1.5)


def test_what_the_file_has_already_stays_in_it_when_not_all_fit(tmp_path, monkeypatch):
    monkeypatch.setattr(recindex, "WAITING_MAX", 2000)
    r = _start(tmp_path, folder=str(tmp_path / "rec"))
    r._restore()
    for i in (40, 41, *range(20)):
        r._entry_later(filekey.FileKey("p", f"{i:02}.mkv", "1-1"), obsrec.Recording(t=float(i), file=f"{i:02}.mkv"))
    kept = {n["rel"] for n in _stored(tmp_path)}
    assert {"40.mkv", "41.mkv"} <= kept and 2 < len(kept) < r.waiting


def test_a_file_without_a_number_is_proved_by_nothing(tmp_path):
    st = os.stat(_file(str(tmp_path / "a.mkv")))
    none = os.stat_result([0 if i == 1 else v for i, v in enumerate(st)], {"st_mtime_ns": st.st_mtime_ns, "st_ctime_ns": st.st_ctime_ns})
    key = filekey.FileKey("p", "a.mkv", fsops.identity(none), none.st_ino)
    assert key.is_file(none) and not key.proves(none)
    assert filekey.of(str(tmp_path), "a.mkv", filekey.place_at(str(tmp_path))).proves(st)


# ------------------------------------------------------------------ the uploader asks
@pytest.mark.parametrize("what", ["clip", "round"])
def test_the_uploader_is_told_that_the_entry_of_a_file_still_waits(tmp_path, both, sticks, what):
    at = sticks["V"] = str(tmp_path / "rec")
    rel = _waits(_start(tmp_path, folder=at), at, what)
    ident, place = fsops.identity(os.stat(os.path.join(at, *rel.split("/")))), filekey.place_at(at)
    r, during = _start(tmp_path, folder=at), []
    assert r.awaited("anything.mkv", "1-1", place)            # nobody knows yet
    r._restore()
    assert r.awaited(rel, ident, place) and r.awaited(rel, ident, "") and r.awaited(rel, "", place)
    assert not r.awaited(rel, "1-1", place) and not r.awaited("b.mkv", ident, place) and not r.awaited(rel, ident, "w|dbd")
    both[0], real = False, r._at
    r._at = lambda p: during.append(r.awaited(rel, ident, place)) or real(p)
    _work(r)
    assert during and all(during) and not r.awaited(rel, ident, place)


@pytest.mark.parametrize("said", [b"{", b"[]", b'{"format": 2, "entries": []}', b'{"format": 1, "entries": [{"what": "clip"}]}',
                                  b'{"format": 1, "entries": [{"what": "round", "place": "p", "rel": "a", "ident": "1-1", "first": "", '
                                  b'"entry": 3}]}', b"\xff\xfe", b"[" * 200_000])
def test_a_broken_file_of_waiting_entries_is_put_aside(tmp_path, both, said):
    at, path = str(tmp_path / "rec"), tmp_path / obsrec.WAITING
    path.write_bytes(said)
    r = _start(tmp_path, folder=at)
    _waits(r, at, "clip")
    assert (tmp_path / (obsrec.WAITING + ".broken")).read_bytes() == said and len(_stored(tmp_path)) == 1 == r.waiting


def test_a_file_that_cannot_be_read_yet_is_not_written_over_and_no_link_is_done_with(tmp_path, both, monkeypatch):
    at, path, shut, real = str(tmp_path / "rec"), str(tmp_path / obsrec.WAITING), [True], builtins.open
    rel = _waits(_start(tmp_path, folder=at), at, "clip")
    before, both[0] = (tmp_path / obsrec.WAITING).read_bytes(), False

    def look(p, *a, **k):
        if shut[0] and p == path:
            raise PermissionError(13, "locked")
        return real(p, *a, **k)
    monkeypatch.setattr(builtins, "open", look)
    r = _start(tmp_path, folder=at)
    r.set_link("clip", rel, "vid")
    _file(os.path.join(at, "b.mkv"))
    r._entry_later(filekey.of(at, "b.mkv", filekey.place_at(at)), obsrec.Recording(t=6.0, file="b.mkv"))
    _work(r)
    shut[0] = False
    assert (tmp_path / obsrec.WAITING).read_bytes() == before and _links(r) == []
    _work(r)
    _work(r)
    assert _clips(at)["a.mp4"].yt == "vid" and [e.file for e in obsrec.load_index(at)] == ["b.mkv"] and _stored(tmp_path) == []


def test_the_file_says_nothing_of_what_was_pressed_and_is_written_only_when_something_changed(tmp_path, both, monkeypatch):
    at, writes, real = str(tmp_path / "rec"), [], fsops.write_atomic
    monkeypatch.setattr(fsops, "write_atomic", lambda p, d: (writes.append(os.path.basename(p)), real(p, d)))
    r = _start(tmp_path, folder=at)
    _work(r)
    assert not os.path.exists(tmp_path / obsrec.WAITING)      # nothing waits: no file
    _waits(r, at, "round", beside={"inputs": [(1.0, 4711)]})
    for _i in range(5):
        _work(r)
    assert writes.count(obsrec.WAITING) <= 2 and "4711" not in (tmp_path / obsrec.WAITING).read_text(encoding="utf-8")


def test_the_file_of_waiting_entries_stays_small(monkeypatch):
    monkeypatch.setattr(recindex, "WAITING_MAX", 1000)
    notes = [obsrec.Recorder._note("round", filekey.FileKey("p", f"{i}.mkv", "1-1"), {"file": f"{i}.mkv"}) for i in range(50)]
    data = recindex.waiting_bytes(notes)
    assert len(data) <= 1000 and 0 < len(json.loads(data)["entries"]) < 50


def test_a_link_comes_after_the_entry_that_replaces_an_older_one_of_that_name(tmp_path, both):
    at = str(tmp_path / "rec")
    _file(os.path.join(at, "Clips", "a.mp4"))
    recindex.save_clips(obsrec.clips_dir(at), [obsrec.Clip(file="a.mp4", t=1.0, label="Haddonfield")])
    r = _start(tmp_path, folder=at)
    rel = _waits(r, at, "clip")
    both[0] = False
    r.set_link("clip", rel, "vid", fsops.identity(os.stat(os.path.join(at, rel))), filekey.place_at(at))
    _work(r)
    _work(r)
    assert (_clips(at)["a.mp4"].label, _clips(at)["a.mp4"].yt) == ("Ormond", "vid") and _links(r) == ["vid"]


def test_the_takeover_brings_the_waiting_entries_too(tmp_path):
    src, dst = tmp_path / "src", tmp_path / "dst"
    src.mkdir()
    dst.mkdir()
    (src / obsrec.WAITING).write_bytes(b"x")
    assert takeover.WAITING == obsrec.WAITING and obsrec.WAITING in takeover.copy(str(src), str(dst))
    assert (dst / obsrec.WAITING).read_bytes() == b"x"


# ------------------------------------------------------------------ an index that was not read to its end
def _gone_for_a_moment(monkeypatch, path, how):
    """The drive drops out when the index is opened (or in the middle of it), and is back afterwards."""
    left, real, names = [1], builtins.open, os.listdir

    class Half:
        def __init__(self, fh):
            self.fh = fh

        def __enter__(self):
            return self

        def __exit__(self, *_a):
            self.fh.close()

        def __iter__(self):
            yield self.fh.readline()
            raise OSError(5, "device")

    def look(p, *a, **k):
        if left[0] > 0 and p == path:
            left[0] = 0
            if how == "in the middle":
                return Half(real(p, *a, **k))
            raise FileNotFoundError(2, "gone", p)
        return real(p, *a, **k)

    def listing(p="."):
        if how == "not even the folder" and not left[0] and os.path.normcase(p) == os.path.normcase(os.path.dirname(path)):
            left[0] = -1
            raise PermissionError(13, "gone", p)
        return names(p)
    monkeypatch.setattr(builtins, "open", look)
    monkeypatch.setattr(os, "listdir", listing)


@pytest.mark.parametrize("how", ["at the start", "in the middle", "not even the folder"])
@pytest.mark.parametrize("what", ["clip", "round"])
def test_an_index_that_is_gone_for_a_moment_is_not_replaced(tmp_path, monkeypatch, what, how):
    at = str(tmp_path / "rec")
    cdir, old = obsrec.clips_dir(at), ("x.mp4", "y.mp4")
    for n in old:
        _file(os.path.join(cdir if what == "clip" else at, n))
    os.makedirs(cdir, exist_ok=True)
    if what == "clip":
        recindex.save_clips(cdir, [obsrec.Clip(file=n, t=1.0 + i, yt="old") for i, n in enumerate(old)])
    else:
        recindex.save_index(at, [obsrec.Recording(t=1.0 + i, file=n, yt="old") for i, n in enumerate(old)])
    r = _start(tmp_path, folder=at)
    _gone_for_a_moment(monkeypatch, os.path.join(cdir, obsrec.CLIPS_INDEX) if what == "clip" else os.path.join(at, obsrec.INDEX), how)
    _waits(r, at, what)
    _work(r)
    assert sorted((e.file, e.yt) for e in _entries(at, what)) == [("a.mp4" if what == "clip" else "a.mkv", ""), *((n, "old") for n in old)]


@pytest.mark.parametrize("how", ["at the start", "in the middle"])
def test_a_clip_of_an_index_read_in_part_is_not_offered_for_a_first_upload(tmp_path, monkeypatch, how):
    """It is known by its name only: whether it has a video is in the part that was not read."""
    cdir, name = str(tmp_path / "Clips"), "2026-12-01 20-15 Ormond – Survivor (Sofort-Clip).mp4"
    _file(os.path.join(cdir, name))
    recindex.save_clips(cdir, [obsrec.Clip(file="x.mp4", t=1.0), obsrec.Clip(file=name, t=2.0, yt="vid")])
    path = os.path.join(cdir, obsrec.CLIPS_INDEX)
    size = os.path.getsize

    def no_size(p):
        if os.path.normcase(p) == os.path.normcase(path):
            raise OSError(5, "device")
        return size(p)
    with monkeypatch.context() as m:
        m.setattr(os.path, "getsize", no_size)
        _gone_for_a_moment(m, path, how)
        (c,) = obsrec.list_clips(cdir, [])
        assert (c.yt, c.unread) == ("", True)
    (c,) = obsrec.list_clips(cdir, [])
    assert (c.yt, c.unread) == ("vid", False)


def test_a_folder_without_an_index_is_empty_for_certain(tmp_path):
    at = str(tmp_path / "rec")
    assert obsrec.load_index(at, strict=True) == [] == obsrec.load_clips(obsrec.clips_dir(at), strict=True)
    name = "2026-12-01 20-15 Ormond – Survivor (Sofort-Clip).mp4"
    _file(os.path.join(at, "Clips", name))
    assert [(c.file, c.unread) for c in obsrec.list_clips(obsrec.clips_dir(at), [])] == [(name, False)]


@pytest.mark.parametrize("look", [False, True])
@pytest.mark.parametrize("told", ["before it was read", "while it waits"])
def test_an_upload_of_an_earlier_start_waits_for_the_entry_of_its_file(small, tmp_path, both, monkeypatch, told, look):
    _sounds(monkeypatch)
    at = str(tmp_path / "rec")
    monkeypatch.setattr(ytupload, "sound_tracks", lambda *_a, **_k: (1, 5.0, 0))
    _file(os.path.join(at, "Clips", "a.mp4"), test_upload_queue.SIZE)
    r = _start(tmp_path, folder=at)
    key = filekey.of_clip(os.path.join(at, "Clips", "a.mp4"), filekey.place_at(at))
    r.add_clip(key, label="Ormond", kind="instant", mix=True, seconds=5.0)
    _work(r)
    recindex.save_clips(obsrec.clips_dir(at), [obsrec.Clip(file="other.mp4", t=1.0)])
    _queued(tmp_path, "Clips/a.mp4", kind="clip", mix=True, look=look)
    r, d = _start(tmp_path, folder=at), Desk(tmp_path, one_sound=True, sources=("dbd",))
    d.up.awaited = r.awaited
    if told == "while it waits":
        r._restore()
    d.tick(ytupload.MAX_ATTEMPTS + 1)
    assert not d.told("failed") and d.stored() == ["Clips/a.mp4"] and small.inserts == 0
    both[0] = False
    _work(r)
    d.run()
    assert not d.told("failed") and _videos(small) == 1


def test_the_app_lets_the_uploader_ask_the_recorder(monkeypatch):
    class Up:
        ident = None

        def __init__(self, *_a, **_k):
            self.start = lambda: None
            self.rest = lambda _on: None
    monkeypatch.setattr(app_youtube.ytupload, "Uploader", Up)
    app = app_youtube.YouTubeUpload()
    app.events, app.data_dir, app.settings, app._youtube_setting = None, "", {"youtube_client_id": "x"}, lambda **_k: None
    app.recorder = _recorder()
    app.recorder.awaited = lambda *a: a
    app._youtube_init()
    assert app.youtube.awaited("a", "1-1", "p") == ("a", "1-1", "p")
