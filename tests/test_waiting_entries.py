"""FSC-0087: the entries of recordings and clips that wait for their index when the program ends are there again at the next
start, with the links of their videos; and an index that was read only in part is neither written over nor says that a clip has
no video. No OBS, no ffmpeg, no thread, Google is not asked."""
import builtins
import json
import os

import pytest

from fogscout import filekey, fsops, obsrec, recindex, takeover
import test_upload_drives
from test_filekey import _moved
from test_upload_drives import _clips, _file, _recorder, _work
from test_upload_rest import _lock_index

sticks = test_upload_drives.sticks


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


def test_another_file_of_that_name_gets_no_entry_after_the_next_start(tmp_path, both):
    at = str(tmp_path / "rec")
    for what in ("clip", "round"):
        rel = _waits(_start(tmp_path, folder=at), at, what)
        _file(os.path.join(at, *rel.split("/")), 70)
        both[0] = False
        r = _start(tmp_path, folder=at)
        _work(r)
        assert not _entries(at, what) and not r._late and _stored(tmp_path) == []
        both[0] = True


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
