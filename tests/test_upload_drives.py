"""FSC-0073: which folder, which file and which moment is meant – recordings and clips that wait for an index, links and uploads
when the drive gets another letter, another folder is chosen, an index cannot be read or a round begins. Google is the fake
one, no thread runs."""
import json
import os
import queue
import sys
import time
import types

import pytest

from fogscout import filekey, obsrec, recindex, ytupload as yt
from fogscout.app_recordings import RecordingsTab
from fogscout.worker import Event
import test_upload_queue
from test_upload_queue import REL, Desk, _clip_entry, _linking, _links, _measures, _videos, _yt_of
from test_upload_rest import _key, _lock_index, _put_in_its_place, _sounds, _stored, born

fake, small = test_upload_queue.fake, test_upload_queue.small
MB = 1024 ** 2


@pytest.fixture
def sticks(monkeypatch):
    """Drives with a volume name: ``sticks["V"]`` = the recordings folder on that volume now, None = pulled."""
    where, real = {}, obsrec.find_folder
    monkeypatch.setattr(obsrec, "find_folder", lambda volume, rel, last:
                        next((where[v] for v in where if v.lower() == volume.lower()), None) if volume else real("", rel, last))
    monkeypatch.setattr(filekey, "volume_of", lambda path: next(
        ((v, "DBD") for v, f in where.items() if f and os.path.normcase(f) == os.path.normcase(path)), ("", path)))
    return where


def _round_key(folder, name):
    return filekey.of(folder, name, filekey.place_at(folder))


def _recorder(volume="V", **cfg):
    said = []
    r = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    r.cfg, r._look_at_space, r.said = obsrec.Config(on=True, volume=volume, rel="DBD", **cfg), lambda **_k: None, said
    return r


def _work(r):
    """The commands that wait, then everything that waits for an index."""
    while not r.cmds.empty():
        r._command(*r.cmds.get())
    r._late_steps(force=True)


def _clips(folder):
    return {c.file: c for c in obsrec.load_clips(obsrec.clips_dir(folder))}


def _file(path, size=100, fill=b"\0"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(fill * size)
    return path


# ------------------------------------------------------------------ whether a file is gone
@pytest.mark.parametrize("kept", [False, True])
def test_a_recording_in_a_folder_that_cannot_be_looked_into_keeps_its_entry(tmp_path, monkeypatch, kept):
    folder, closed = str(tmp_path / "rec"), [True]
    path = _file(os.path.join(folder, "Farming", "a.mkv"))
    recs = [obsrec.Recording(t=1.0, file="Farming/a.mkv", yt="vid", keep=kept, farming=True)]

    def inside(p):
        return closed[0] and os.path.normcase(str(p)).startswith(os.path.normcase(os.path.dirname(path)))
    for mod, name in ((os, "stat"), (os, "scandir"), (os, "listdir")):
        def look(p=".", *a, _real=getattr(mod, name), **k):
            if not isinstance(p, int) and inside(p):
                raise PermissionError(5, "no access")
            return _real(p, *a, **k)
        monkeypatch.setattr(mod, name, look)
    exists = os.path.exists
    monkeypatch.setattr(os.path, "exists", lambda p: not inside(p) and exists(p))
    left, deleted = recindex.prune(folder, recs, limit=0, reserve=0, free=10 ** 9)
    assert [(r.file, r.yt) for r in left] == [("Farming/a.mkv", "vid")] and not deleted
    closed[0] = False
    os.remove(path)                                           # control: gone for certain
    assert recindex.prune(folder, recs, limit=0, reserve=0, free=10 ** 9) == ([], [])


def test_a_recording_whose_folder_was_deleted_is_gone(tmp_path):
    folder = str(tmp_path / "rec")
    os.makedirs(folder)
    assert recindex.prune(folder, [obsrec.Recording(t=1.0, file="Farming/a.mkv")], limit=0, reserve=0, free=10 ** 9) == ([], [])
    assert recindex._gone(folder, os.path.join(folder, "Farming", "a.mkv"))
    assert not recindex._gone(str(tmp_path / "away"), str(tmp_path / "away" / "Farming" / "a.mkv"))


def _held(path):
    """Another program has the file open and lets it be deleted: the name stays until it closes it. Returns the closing."""
    import ctypes
    from ctypes import wintypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateFileW.restype = wintypes.HANDLE
    k.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD,
                              wintypes.HANDLE]
    k.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k.CreateFileW(path, 0x80000000, 7, None, 3, 0, None)          # GENERIC_READ, shared for all, OPEN_EXISTING
    assert h not in (None, wintypes.HANDLE(-1).value)
    return lambda: k.CloseHandle(h)


@pytest.mark.parametrize("how", ["prune", "prune_farming"])
@pytest.mark.parametrize("why", ["its folder cannot be listed", pytest.param("it is open elsewhere", marks=pytest.mark.skipif(
    sys.platform != "win32", reason="only Windows keeps the name of a deleted file that is open"))])
def test_a_deletion_that_succeeded_counts_whatever_is_seen_afterwards(tmp_path, monkeypatch, how, why):
    """No second recording goes for the room of the first one, and the first one's entry goes with it."""
    folder, names, size = str(tmp_path / "rec"), ["Farming/a.mkv", "b.mkv", "c.mkv"], os.path.getsize
    for n in names:
        _file(os.path.join(folder, n))
    monkeypatch.setattr(os.path, "getsize", lambda p: 45 * 1024 * MB if str(p).endswith(".mkv") else size(p))
    recs = [obsrec.Recording(t=1.0 + i, file=n, farming=i == 0) for i, n in enumerate(names)]
    close = _held(os.path.join(folder, names[0])) if why == "it is open elsewhere" else lambda: None
    if why == "its folder cannot be listed":
        listdir = os.listdir

        def look(p="."):
            if os.path.basename(str(p)) == "Farming":
                raise PermissionError(5, "no access")
            return listdir(p)
        monkeypatch.setattr(os, "listdir", look)
    try:
        left, deleted = recindex.prune(folder, recs, limit=100 * 1024 * MB, reserve=0, free=10 ** 15) if how == "prune" else \
            recindex.prune_farming(folder, recs, 7)
    finally:
        close()
    assert deleted == names[:1] and [r.file for r in left] == names[1:]
    assert [os.path.exists(os.path.join(folder, n)) for n in names] == [False, True, True]


@pytest.mark.parametrize("how", ["prune", "prune_farming"])
def test_a_recording_that_could_not_be_deleted_keeps_its_entry(tmp_path, monkeypatch, how):
    """The drive drops out while it is deleted, or there is no access: nothing was deleted, no entry goes."""
    folder = str(tmp_path / "rec")
    for error in (FileNotFoundError(3, "the drive is away"), PermissionError(13, "no access")):
        _file(os.path.join(folder, "a.mkv"))
        recs, real, away = [obsrec.Recording(t=1.0, file="a.mkv", farming=True, yt="vid")], (os.stat, os.listdir), []

        def delete(*_a):
            away.append(1)
            raise error

        def look(p=".", *a, _real=None, **k):
            if away and os.path.normcase(str(p)).startswith(os.path.normcase(folder)):
                raise type(error)(*error.args)
            return _real(p, *a, **k)
        with monkeypatch.context() as m:
            m.setattr(recindex.fsops, "delete_inside", delete)
            m.setattr(os, "stat", lambda *a, **k: look(*a, _real=real[0], **k))
            m.setattr(os, "listdir", lambda *a, **k: look(*a, _real=real[1], **k))
            left, deleted = recindex.prune(folder, recs, limit=1, reserve=0, free=10 ** 15) if how == "prune" else \
                recindex.prune_farming(folder, recs, 7)
        assert away and not deleted and [(r.file, r.yt) for r in left] == [("a.mkv", "vid")]


# ------------------------------------------------------------------ clips whose entry does not say their kind
def test_a_clip_without_a_kind_is_listed_with_the_clips(tmp_path):
    cdir = obsrec.clips_dir(str(tmp_path))
    for n in ("old.mp4", "new.mp4", "f8.mp4"):
        _file(os.path.join(cdir, n))
    with open(os.path.join(cdir, obsrec.CLIPS_INDEX), "w", encoding="utf-8") as fh:
        for d in ({"file": "old.mp4", "t": 1.0}, {"file": "new.mp4", "t": 2.0, "kind": "clip"},
                  {"file": "f8.mp4", "t": 3.0, "kind": "instant"}):
            fh.write(json.dumps(d) + "\n")
    for _again in range(2):                                   # the second time as the program wrote it
        clips = obsrec.list_clips(cdir, [])
        assert [c.file for c in obsrec.select_clips(clips, kind="clip")] == ["new.mp4", "old.mp4"]
        assert [c.file for c in obsrec.select_clips(clips, kind="instant")] == ["f8.mp4"]
        assert next(c for c in clips if c.file == "old.mp4").kind == ""      # its length is still looked at before it goes up
        obsrec.save_clips(cdir, obsrec.load_clips(cdir))


# ------------------------------------------------------------------ what waits belongs to one folder, whatever letter it has
def _big(monkeypatch):
    """Every video counts as 900 MB."""
    real = os.path.getsize
    monkeypatch.setattr(os.path, "getsize", lambda p: 900 * MB if str(p).endswith(".mkv") else real(p))


@pytest.mark.parametrize("letters", [1, 2])
def test_the_recording_filed_last_stays_when_an_older_entry_follows_the_drive(tmp_path, monkeypatch, sticks, letters):
    _big(monkeypatch)
    old, new = str(tmp_path / "E"), str(tmp_path / "F")
    for n in ("a.mkv", "b.mkv"):
        _file(os.path.join(old, n))
    sticks["V"], r, on = old, _recorder(limit_gb=1), _lock_index(monkeypatch, "save_index")
    r._entry_later(_round_key(old, "a.mkv"), obsrec.Recording(t=1.0, file="a.mkv"))
    on[0] = False
    r._filed[r._place(r.folder())] = "b.mkv"                  # as _file_away notes it
    obsrec.save_index(old, [obsrec.Recording(t=2.0, file="b.mkv")])
    if letters == 2:
        os.rename(old, new)
        sticks["V"] = new
    r._late_steps(force=True)
    assert os.path.exists(os.path.join(sticks["V"], "b.mkv")) and "b.mkv" in [x.file for x in obsrec.load_index(sticks["V"])] and not r._late


def test_the_recording_filed_last_stays_when_another_folder_is_chosen_meanwhile(tmp_path, monkeypatch, sticks):
    _big(monkeypatch)
    old, new = str(tmp_path / "E"), str(tmp_path / "F")
    for n in ("a.mkv", "b.mkv"):
        _file(os.path.join(old, n))
    sticks.update(V=old, W=str(tmp_path / "G"))
    r, on = _recorder(limit_gb=1), _lock_index(monkeypatch, "save_index")
    r._entry_later(_round_key(old, "a.mkv"), obsrec.Recording(t=1.0, file="a.mkv"))
    on[0] = False
    r._filed[r._place(r.folder())] = "b.mkv"
    obsrec.save_index(old, [obsrec.Recording(t=2.0, file="b.mkv")])
    os.makedirs(sticks["W"])
    r.cfg = obsrec.Config(on=True, volume="W", rel="DBD", limit_gb=1)
    os.rename(old, new)
    sticks["V"] = new
    r._late_steps(force=True)
    assert os.path.exists(os.path.join(new, "b.mkv")) and not r._late and not obsrec.load_index(sticks["W"])


@pytest.mark.parametrize("what", ["clip", "round", "link"])
def test_what_waits_for_a_drive_is_not_written_to_the_one_that_got_its_letter(tmp_path, sticks, monkeypatch, what):
    """The drive is pulled, another one with the same folder and files of the same names gets its letter."""
    letter, away = str(tmp_path / "E"), str(tmp_path / "pulled")
    _file(os.path.join(letter, "Clips", "a.mp4"))
    _file(os.path.join(letter, "a.mkv"))
    _clip_entry(_at(letter), kind="clip")
    sticks["V"], r, on = letter, _recorder(), _lock_index(monkeypatch, "save_index" if what == "round" else "save_clips")
    assert r.folder() == letter
    if what == "clip":
        r.add_clip(_key(os.path.join(letter, "Clips", "a.mp4")), kind="clip", label="Ormond")
    elif what == "round":
        r._entry_later(_round_key(letter, "a.mkv"), obsrec.Recording(t=5.0, file="a.mkv"))
    else:
        r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    on[0] = False
    assert len(r._late) == 1
    os.rename(letter, away)
    sticks["V"] = None
    _file(os.path.join(letter, "Clips", "a.mp4"), 50)
    _file(os.path.join(letter, "a.mkv"), 50)
    _clip_entry(_at(letter), kind="clip", yt="other", label="Haddonfield")
    _work(r)
    c = _clips(letter)["a.mp4"]
    assert (c.yt, c.label) == ("other", "Haddonfield") and not obsrec.load_index(letter) and len(r._late) == 1
    sticks["V"] = away                                        # back, with another letter
    _work(r)
    c = _clips(away)["a.mp4"]
    assert not r._late and {"clip": c.label == "Ormond", "link": c.yt == "vid",
                            "round": [x.file for x in obsrec.load_index(away)] == ["a.mkv"]}[what]


def _at(folder):
    return types.SimpleNamespace(folder=folder)


# ------------------------------------------------------------------ the entry of a clip
@pytest.mark.parametrize("volumes", [True, False])
@pytest.mark.parametrize("seen", [True, False])
def test_a_clip_saved_in_one_folder_never_replaces_the_one_of_another(tmp_path, sticks, volumes, seen):
    """``seen``: the drive drops out only after the clip was handed over."""
    a, b, off = str(tmp_path / "A"), str(tmp_path / "B"), str(tmp_path / "off")
    out = _file(os.path.join(a, "Clips", "a.mp4"))
    _file(os.path.join(b, "Clips", "a.mp4"), 50)
    _clip_entry(_at(b), yt="link", label="Haddonfield")
    sticks.update(V=a, W=b)
    first, second = ((obsrec.Config(on=True, volume=v, rel="DBD") for v in "VW") if volumes else
                     (obsrec.Config(on=True, folder=f) for f in (a, b)))
    r, key = _recorder(), _key(out)
    r.cfg = first
    assert r.folder() == a
    if seen:
        r.add_clip(key, kind="clip", label="Ormond", mix=True)
    os.rename(a, off)
    sticks["V"] = None
    if not seen:
        r.add_clip(key, kind="clip", label="Ormond", mix=True)
    _work(r)
    r.configure(second)
    _work(r)
    c = _clips(b)["a.mp4"]
    assert (c.yt, c.label, c.mix) == ("link", "Haddonfield", False) and len(r._late) == 1
    os.rename(off, a)
    sticks["V"] = a
    _work(r)
    assert _clips(a)["a.mp4"].label == "Ormond" and _clips(a)["a.mp4"].mix and not r._late
    assert _clips(b)["a.mp4"].label == "Haddonfield"


@pytest.mark.parametrize("seen", [True, False])
def test_another_file_under_the_name_of_a_waiting_clip_keeps_its_own_entry(tmp_path, sticks, seen):
    a = str(tmp_path / "A")
    out = _file(os.path.join(a, "Clips", "a.mp4"))
    sticks["V"], r = a, _recorder()
    r.folder()
    key = _key(out)
    if seen:
        r.add_clip(key, label="Ormond", mix=True)
    sticks["V"] = None
    r._folder_hit = None
    os.rename(a, a + " off")
    if not seen:
        r.add_clip(key, label="Ormond", mix=True)
    _work(r)
    assert len(r._late) == 1
    os.rename(a + " off", a)
    sticks["V"] = a
    _file(out, 50)
    _clip_entry(_at(a), yt="link", label="Haddonfield")
    _work(r)
    c = _clips(a)["a.mp4"]
    assert (c.yt, c.label, c.mix) == ("link", "Haddonfield", False) and not r._late


def test_a_clip_that_waits_keeps_the_time_it_was_saved_at(tmp_path, sticks, monkeypatch):
    a, clock = str(tmp_path / "A"), [1000.0]
    out = _file(os.path.join(a, "Clips", "a.mp4"))
    monkeypatch.setattr(obsrec.time, "time", lambda: clock[0])
    sticks["V"] = a
    key, sticks["V"], r = _key(out), None, _recorder()
    r.add_clip(key)
    for clock[0] in (1020.0, 1060.0):
        _work(r)
    sticks["V"] = a
    _work(r)
    assert _clips(a)["a.mp4"].t == 1000.0


# ------------------------------------------------------------------ the link of an upload
def _desk(tmp_path, folder, **kw):
    d = Desk(tmp_path, start=False)
    d.folder = str(folder)
    d.up.configure(True, test_upload_queue.CID, test_upload_queue.SECRET, "private", test_upload_queue.spotify.protect("ref-ok"),
                   sources=obsrec.SOURCES, **kw)
    return d


def _ticking(d, cfg):
    """The app with the real recorder and its look-up of the folder; ``choose(cfg)``: other settings."""
    app = _linking(d)
    app._yt_sent, app._yt_folder, app._yt_folder_at = None, (None, ""), 0.0
    app._round_running = lambda: False
    del app.recorder.folder

    def tick():
        app._yt_folder_at = 0.0
        app._youtube_tick()
        d.drain()

    def choose(new):
        app.recorder.cfg = new
        d.folder = app.recorder.folder()
        tick()
    app.tick, app.choose = tick, choose
    choose(cfg)
    return app


def _cfg(volumes, folder, volume):
    return obsrec.Config(on=True, volume=volume, rel="DBD") if volumes else obsrec.Config(on=True, folder=str(folder))


@pytest.mark.parametrize("restart", [False, True])
def test_a_file_whose_link_waits_is_not_queued_under_the_new_letter_of_its_drive(small, tmp_path, monkeypatch, sticks, restart):
    old, new = tmp_path / "E", tmp_path / "F"
    _file(str(old / REL), 1000)
    _clip_entry(_at(str(old)), kind="clip")
    sticks["V"], d, on = str(old), _desk(tmp_path, old), _lock_index(monkeypatch)
    app = _ticking(d, _cfg(True, old, "V"))
    d.up.add(d.job())
    d.run()
    app.pump()
    os.rename(old, new)
    sticks["V"] = str(new)
    if restart:
        d = _desk(tmp_path, new)
        app = _ticking(d, _cfg(True, new, "V"))
    d.folder = str(new)
    app._yt_queued = set()
    app.tick()
    app.pump()
    assert app._yt_linking(REL) and app._yt_enqueue("clip", REL, "", "", "", 0.0) is False and not d.up.jobs
    on[0] = False
    app.pump()
    app.pump()
    assert _yt_of(d) == "vids1" and _links(d) == [] and not app._yt_linking(REL) and small.inserts == 1


@pytest.mark.parametrize("volumes", [True, False])
@pytest.mark.parametrize("restart", [False, True])
def test_two_files_of_the_same_name_in_two_folders_both_get_their_link(small, tmp_path, monkeypatch, sticks, volumes, restart):
    a, b = tmp_path / "A", tmp_path / "B"
    for f, size in ((a, 1000), (b, 1100)):
        _file(str(f / REL), size)
        _clip_entry(_at(str(f)), kind="clip")
    sticks.update(V=str(a), W=str(b))
    d, on = _desk(tmp_path, a), _lock_index(monkeypatch)
    app = _ticking(d, _cfg(volumes, a, "V"))
    d.up.add(d.job())
    d.run()
    app.pump()
    app.choose(_cfg(volumes, b, "W"))
    app.pump()
    assert not app._yt_linking(REL)                           # another file: it can go up
    d.up.add(d.job())
    d.run()
    app.pump()
    assert sorted(x[2] for x in _links(d)) == ["vids1", "vids2"]
    if restart:
        d = _desk(tmp_path, b)
        app = _ticking(d, _cfg(volumes, b, "W"))
    app.pump()
    on[0] = False
    app.pump()
    if restart:                                               # the first one waits until its folder is chosen again
        assert [x[2] for x in _links(d)] == ["vids1"]
        app.choose(_cfg(volumes, a, "V"))
        app.pump()
    assert [_clips(str(f))["a.mp4"].yt for f in (a, b)] == ["vids1", "vids2"] and _links(d) == []


def test_a_folder_chosen_again_has_its_waiting_link_at_once(small, tmp_path, monkeypatch):
    """Before the upload thread has been told of the change."""
    a, b = tmp_path / "A", tmp_path / "B"
    for f in (a, b):
        _file(str(f / REL), 1000)
        _clip_entry(_at(str(f)), kind="clip")
    _lock_index(monkeypatch)
    d = _desk(tmp_path, a)
    app = _ticking(d, _cfg(False, a, ""))
    d.up.add(d.job())
    d.run()
    app.choose(_cfg(False, b, ""))
    assert not app._yt_linking(REL)
    app.recorder.cfg = _cfg(False, a, "")
    assert app._yt_linking(REL)


def test_a_link_for_another_folder_is_not_shown_at_the_file_of_the_same_name(small, tmp_path, monkeypatch):
    a, b = tmp_path / "A", tmp_path / "B"
    for f, size in ((a, 1000), (b, 1100)):
        _file(str(f / REL), size)
        _clip_entry(_at(str(f)), kind="clip")
    d, on = _desk(tmp_path, a), _lock_index(monkeypatch)
    app = _ticking(d, _cfg(False, a, ""))
    d.up.add(d.job())
    d.run()
    app.pump()
    app.choose(_cfg(False, b, ""))
    app._clip_rows = {"row": _clips(str(b))["a.mp4"]}
    on[0] = False
    app.pump()
    assert app._clip_rows["row"].yt == "" == _clips(str(b))["a.mp4"].yt and _clips(str(a))["a.mp4"].yt == "vids1"


@pytest.mark.parametrize("row", ["path", "no folder"])
def test_links_stored_by_an_earlier_version_are_still_written(small, tmp_path, monkeypatch, sticks, row):
    old, new = tmp_path / "E", tmp_path / "F"
    path = _file(str(old / REL), 1000)
    _clip_entry(_at(str(old)), kind="clip")
    kept = {"rel": REL, "kind": "clip", "id": "vid"}
    if row == "path":
        kept.update(ident=yt.identity(os.stat(path)), folder=str(old))
    with open(tmp_path / yt.QUEUE_FILE, "w", encoding="utf-8") as fh:
        json.dump({"jobs": [], "quota": {}, "links": [kept]}, fh)
    sticks["V"], d, on = str(old), _desk(tmp_path, old), _lock_index(monkeypatch)
    app = _ticking(d, _cfg(True, old, "V"))
    assert app._yt_linking(REL)
    os.rename(old, new)                                       # the letter changes while it waits
    sticks["V"], d.folder = str(new), str(new)
    app.tick()
    app.pump()
    assert app._yt_linking(REL)
    on[0] = False
    app.pump()
    assert _yt_of(d) == "vid" and _links(d) == []


def test_a_stored_link_that_does_not_say_which_file_waits_for_its_own_folder(small, tmp_path):
    a, b = tmp_path / "A", tmp_path / "B"
    for f in (a, b):
        _file(str(f / REL))
        _clip_entry(_at(str(f)), kind="clip")
    with open(tmp_path / yt.QUEUE_FILE, "w", encoding="utf-8") as fh:
        json.dump({"jobs": [], "quota": {}, "links": [{"rel": REL, "kind": "clip", "id": "vid", "folder": str(a)}]}, fh)
    d = _desk(tmp_path, b)
    app = _ticking(d, _cfg(False, b, ""))
    app.pump()
    assert _yt_of(d) == "" and len(_links(d)) == 1 and not app._yt_linking(REL)
    app.choose(_cfg(False, a, ""))
    app.pump()
    assert _yt_of(d) == "vid" and _links(d) == []


# ------------------------------------------------------------------ an index that cannot be read says nothing
ROUND = ("round", "r.mkv", {"tracks": 0b11111}, {"extra": {"tracks": 0b11111}}, {"extra": {}})
CLIP = ("clip", REL, {"mix": True}, {"mix": True}, {"mix": False})


@pytest.mark.parametrize("how", ["locked", "missing", "gone while it is read"])
@pytest.mark.parametrize("kind, rel, row, entry, other", [ROUND, CLIP])
def test_a_stored_upload_waits_for_an_index_that_cannot_be_read(small, tmp_path, monkeypatch, kind, rel, row, entry, other, how):
    made = _sounds(monkeypatch)
    _stored(tmp_path, rel, kind=kind, **row).index(kind, os.path.basename(rel), **entry)
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    away, real = [True], recindex._open_index

    def look(path, strict):
        if away[0]:
            raise PermissionError(13, "locked") if how == "locked" else FileNotFoundError(2, "gone")
        return real(path, strict)
    monkeypatch.setattr(recindex, "_open_index", look)
    index = os.path.join(d.folder, obsrec.INDEX) if kind == "round" else \
        os.path.join(obsrec.clips_dir(d.folder), obsrec.CLIPS_INDEX)
    if how == "missing":
        os.rename(index, index + ".x")
    for _i in range(3 * yt.MAX_ATTEMPTS):
        d.tick()
    [job] = d.up.jobs
    assert job.attempts == 0 and small.inserts == 0 and not made and not d.told("failed") and "Index" in d.up.status
    away[0] = False
    if how == "missing":
        os.rename(index + ".x", index)
    d.run()
    assert _videos(small) == 1 == len(made)


@pytest.mark.parametrize("kind, rel, row, entry, other", [ROUND, CLIP])
@pytest.mark.parametrize("empty", [False, True])
def test_an_index_that_can_be_read_and_proves_no_sound_ends_the_upload(small, tmp_path, monkeypatch, kind, rel, row, entry, other, empty):
    made = _sounds(monkeypatch)
    _stored(tmp_path, rel, kind=kind, **row).index(kind, *(() if empty else (os.path.basename(rel),)), **other)
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    d.run()
    assert small.inserts == 0 and not made and not d.up.jobs and [x["rel"] for x in d.told("failed")] == [rel]


def test_the_length_of_a_clip_waits_for_its_index_too(small, tmp_path, monkeypatch):
    _measures(monkeypatch, 15.0)
    d, real, away = Desk(tmp_path), obsrec.load_clips, [True]
    os.makedirs(obsrec.clips_dir(d.folder))
    _clip_entry(d, kind="instant", seconds=15.0)
    d.up.add(d.job(kind="clip", look=True))

    def load(*a, **k):
        if away[0]:
            raise PermissionError(13, "locked")
        return real(*a, **k)
    monkeypatch.setattr(obsrec, "load_clips", load)
    for _i in range(3 * yt.MAX_ATTEMPTS):
        d.tick()
    assert d.up.jobs[0].attempts == 0 and small.inserts == 0
    away[0] = False
    d.run()
    assert _videos(small) == 1


# ------------------------------------------------------------------ what an earlier version stored
@pytest.mark.parametrize("turned", [False, True])
def test_uploads_taken_over_from_the_settings_keep_that_their_end_went_out(small, tmp_path, turned):
    rows = [{"rel": REL, "ident": "1-1", "session": "https://www.googleapis.com/upload/youtube/v3/videos?upload_id=x", "size": 9},
            {"rel": REL, "ident": "1-1", "ended": True}]
    d = Desk(tmp_path, rows[::-1] if turned else rows)
    assert [(j.rel, j.ended) for j in d.up.jobs] == [(REL, True)]
    d.up.release({REL: d.job().ident})
    d.run()
    assert small.inserts == 0 and [x["maybe"] for x in d.told("failed")] == [True]


@born
def test_an_upload_stored_with_less_of_its_file_is_bound_to_the_very_file_from_the_first_piece_on(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    full = d.job().ident
    d.up.add(d.job(ident="-".join(full.split("-")[:2])))
    seen, send = [], yt.start_upload

    def start(*a):
        with open(d.store, encoding="utf-8") as fh:
            seen.append(json.load(fh)["jobs"][0]["ident"])
        return send(*a)
    monkeypatch.setattr(yt, "start_upload", start)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)             # one piece at a time
    d.tick()
    assert seen == [full] and d.up.jobs and small.inserts == 1
    _put_in_its_place(os.path.join(d.folder, REL))
    d.run()
    assert not _videos(small) and [x["rel"] for x in d.told("failed")] == [REL]


@born
def test_a_copy_stored_with_less_of_its_file_is_bound_to_the_very_file_too(small, tmp_path, monkeypatch):
    made = _sounds(monkeypatch)
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    d.index("round", "r.mkv", extra={"tracks": 0b11111})
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    d.up.add(d.job("r.mkv", kind="round", tracks=0b11111))
    d.tick()
    [job] = d.up.jobs
    full = job.copy_ident
    job.copy_ident = "-".join(full.split("-")[:2])
    d.tick()
    assert job.copy_ident == full and len(made) == 1 and small.inserts == 1


# ------------------------------------------------------------------ no upload begins once a round has begun
def _playing(d, state="idle"):
    """The app beside the game: ``state`` as the detection told it last; what it found since lies in ``events``."""
    app = _ticking(d, _cfg(False, d.folder, ""))
    app.game, app._queue, app.events = object(), {"state": state}, queue.Queue()
    d.up.hold_back = app._yt_round_runs
    return app


def test_the_pause_is_told_before_the_drive_is_asked(small, tmp_path):
    d = _desk(tmp_path, tmp_path / "rec")
    d.up.add(d.job())
    app = _playing(d)
    d.up.hold_back = lambda: False                            # only what the tick itself tells
    app._queue, real = {"state": "lobby"}, app.recorder.where

    def slow():
        d.run(5)                                              # the thread goes on meanwhile
        return real()
    app.recorder.where = slow
    app._yt_folder_at = 0.0
    app._youtube_tick()
    d.run(5)
    assert small.inserts == 0 and d.up.paused and d.up.folder == d.folder
    app._queue = {"state": "idle"}
    app.tick()
    d.run()
    assert _videos(small) == 1


@pytest.mark.parametrize("how", ["told", "found"])
def test_a_round_that_begins_while_the_upload_is_counted_stops_it(small, tmp_path, monkeypatch, how):
    d = _desk(tmp_path, tmp_path / "rec")
    d.up.add(d.job())
    app, count, began = _playing(d), d.up._count, []

    def counting(*a):
        count(*a)
        if not began:
            began.append(1)
            d.up.set_paused(True) if how == "told" else app.events.put(Event("detected", {}))
    monkeypatch.setattr(d.up, "_count", counting)
    d.run(5)
    assert small.inserts == 0 and len(d.up.jobs) == 1 and not d.told("failed")
    app.events = queue.Queue()
    d.up.set_paused(False)
    d.run()
    assert _videos(small) == 1


@pytest.mark.parametrize("found", [Event("detected", {}), Event("match_loading", {}), Event("match_start", {}), Event("queue", {"what": "search"}),
                                   Event("queue", {"what": "found"})])
def test_what_the_detection_found_counts_before_the_window_comes_to_it(small, tmp_path, monkeypatch, found):
    d = _desk(tmp_path, tmp_path / "rec")
    d.up.add(d.job())
    app = _playing(d)
    app.events.put(("ui", "x"))
    app.events.put(Event("queue", {"what": "cancel"}))        # nothing of a round: the first pieces go out
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    d.tick()
    [job] = d.up.jobs
    sent = d.up._sent[job.rel]
    assert small.inserts == 1 and sent > 0
    app.events.put(found)
    d.run(5)
    assert d.up._sent[job.rel] == sent and job.session and not d.told("failed")
    app.events = queue.Queue()
    d.run()
    assert _videos(small) == 1 == small.inserts


def test_only_the_one_to_go_up_at_once_does_so_during_a_round(small, tmp_path, monkeypatch):
    d = _desk(tmp_path, tmp_path / "rec")
    other = str(tmp_path / "rec" / "Clips" / "other.mp4")
    _file(other)
    d.up.add(d.job("Clips/other.mp4"))
    d.up.add(d.job())
    app = _playing(d, "lobby")
    app.tick()
    first, job = d.up.jobs
    d.run(5)
    assert small.inserts == 0 and d.up.paused
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    d.up.hurry(job, True)
    d.drain()
    d.tick()
    sent = d.up._sent[job.rel]
    assert small.inserts == 1 and sent > 0 and not first.session                   # queued later, and first all the same
    d.up._busy = job                                          # a round begins, or ends: nothing to it …
    d.up.set_paused(True)
    assert not d.up._must_stop()
    d.up.set_state(False, d.up.sources, d.up.folder, d.up.place)
    assert not d.up._must_stop()
    d.up.set_state(False, ("mic",), d.up.folder, d.up.place)
    assert d.up._must_stop()                                  # … another sound is
    d.up._busy = None
    while not d.up.cmds.empty():
        d.up.cmds.get_nowait()
    d.up.hurry(job, False)                                    # it waits again
    d.drain()
    d.run(5)
    assert d.up._sent[job.rel] == sent and _videos(small) == 0
    d.up.hurry(job, True)
    d.drain()
    d.run()
    assert _videos(small) == 1 == small.inserts and d.up.jobs == [first]


# ------------------------------------------------------------------ deleting by hand
def _by_hand(tmp_path):
    """A recorder that is not started, with one round (and its pre-roll) and one clip; ``said`` = its events."""
    folder = tmp_path / "rec"
    for n in ("r.mkv", "pre.mkv", REL):
        _file(str(folder / n))
    said = []
    r = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    r.cfg = obsrec.Config(on=True, folder=str(folder))
    r._look_at_space = lambda **_k: None
    obsrec.save_index(str(folder), [obsrec.Recording(t=1.0, file="r.mkv", pre="pre.mkv")])
    obsrec.save_clips(obsrec.clips_dir(str(folder)), [obsrec.Clip(file="a.mp4", t=1.0, kind="clip")])
    return r, folder, said


def _entries(folder):
    return ([x.file for x in obsrec.load_index(str(folder))], [c.file for c in obsrec.load_clips(obsrec.clips_dir(str(folder)))])


@pytest.mark.parametrize("which", ["queued", "open", "not known yet"])
@pytest.mark.parametrize("rel", ["r.mkv", "pre.mkv", REL])
def test_a_file_in_use_is_not_deleted_by_hand(tmp_path, rel, which):
    r, folder, said = _by_hand(tmp_path)
    r.protect({"queued": [rel], "open": [str(folder / rel)], "not known yet": None}[which])
    r._command(*(("clip_delete", ("a.mp4",)) if rel == REL else ("delete", (1.0, "r.mkv"))))
    assert all((folder / n).exists() for n in ("r.mkv", "pre.mkv", REL)) and _entries(folder) == (["r.mkv"], ["a.mp4"])
    [d] = [d for kind, d in said if kind == "warn"]
    assert ("a.mp4" if rel == REL else "r.mkv") in d["text"]
    assert ("Warteschlange" if which == "not known yet" else "Editor") in d["text"]
    r.protect(())
    r._command(*(("clip_delete", ("a.mp4",)) if rel == REL else ("delete", (1.0, "r.mkv"))))
    assert not (folder / rel).exists() and _entries(folder) == (([], ["a.mp4"]), (["r.mkv"], []))[rel == REL]


@pytest.mark.parametrize("rel", ["r.mkv", REL])
def test_a_file_that_is_just_being_deleted_by_hand_is_not_queued(tmp_path, monkeypatch, rel):
    r, _folder, _said = _by_hand(tmp_path)
    seen, delete = [], recindex.fsops.delete_inside
    monkeypatch.setattr(recindex.fsops, "delete_inside", lambda *a: (seen.append(r.deleting(rel)), delete(*a)))
    r._command(*(("clip_delete", ("a.mp4",)) if rel == REL else ("delete", (1.0, "r.mkv"))))
    assert seen and all(seen) and not r.deleting(rel)


def test_by_hand_only_files_of_the_programs_kinds_are_deleted(tmp_path):
    r, folder, _said = _by_hand(tmp_path)
    for n in ("notes.txt", "Clips/notes.txt", "x.mkv"):
        _file(str(folder / n))
    obsrec.save_index(str(folder), [obsrec.Recording(t=1.0, file="notes.txt"), obsrec.Recording(t=2.0, file="x.mkv", pre="notes.txt")])
    obsrec.save_clips(obsrec.clips_dir(str(folder)), [obsrec.Clip(file="notes.txt", t=1.0, kind="clip")])
    r._command("delete", (1.0, "notes.txt"))
    r._command("delete", (2.0, "x.mkv"))
    r._command("clip_delete", ("notes.txt",))
    assert (folder / "notes.txt").exists() and (folder / "Clips" / "notes.txt").exists() and not (folder / "x.mkv").exists()


@pytest.mark.parametrize("kind", ["clip", "round"])
def test_the_recorder_knows_what_is_in_use_before_it_deletes(kind):
    order = []
    app = types.SimpleNamespace(_ask=lambda *a, **k: True, _rec_protect=lambda: order.append("in use"),
                                _rec_preview_stop=lambda: order.append("stopped"), recorder=types.SimpleNamespace(
        meant=lambda _rel: None, delete=lambda *a: order.append("delete"), delete_clip=lambda *a: order.append("delete")),
        _clip_rel=RecordingsTab._clip_rel, _clip_selected=lambda: obsrec.Clip(file="a.mp4"), _rec_selected=lambda: obsrec.Recording(t=1.0, file="r.mkv"),
        _clip_delete=None, _rec_delete=None, _clips_selected=lambda: [1], _recs_selected=lambda: [1])
    (RecordingsTab._clip_delete if kind == "clip" else RecordingsTab._rec_delete)(app)
    assert order == ["in use", "stopped", "delete"]


# ------------------------------------------------------------------ FSC-0087: what is decided at once, and what is asked first
@pytest.mark.parametrize("look", [False, True])
@pytest.mark.parametrize("how", ["no index", "locked", "read"])
def test_a_stored_clip_whose_sound_is_not_certain_ends_without_the_index(small, tmp_path, monkeypatch, how, look):
    made = _sounds(monkeypatch)
    d = _stored(tmp_path, REL, kind="clip", mix=False, look=look)
    if how != "no index":
        d.index("clip", os.path.basename(REL), mix=True)
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    if how == "locked":
        monkeypatch.setattr(recindex, "_open_index", lambda *a: (_ for _ in ()).throw(PermissionError(13, "locked")))
    d.tick(2)
    [told] = d.told("failed")
    assert told["rel"] == REL and told["why"] == yt.sound_unknown_text("clip") and not told["maybe"]
    assert not d.up.jobs and d.stored() == [] and small.inserts == 0 and not made


def test_without_the_box_a_stored_clip_goes_up_with_all_its_sound(small, tmp_path):
    _stored(tmp_path, REL, kind="clip", mix=False)
    d = Desk(tmp_path)
    if d.up.held():                                           # stored under another choice of the sound
        test_upload_queue._app(d)._yt_held_answer(True)
    d.run()
    assert _videos(small) == 1 and not d.told("failed")


@born
@pytest.mark.parametrize("less", [True, False], ids=["stored with less", "stored in full"])
def test_a_copy_replaced_after_it_was_looked_at_is_not_sent(small, tmp_path, monkeypatch, less):
    _sounds(monkeypatch)
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    d.index("round", "r.mkv", extra={"tracks": 0b11111})
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    d.up.add(d.job("r.mkv", kind="round", tracks=0b11111))
    copied, swapped, looked = d.up._sound_copy, [], []

    def copy(job, *a):
        if not looked:                                        # made, and the program ends before anything is sent
            looked.append(copied(job, *a))
            if less:
                job.copy_ident = "-".join(job.copy_ident.split("-")[:2])
            d.up._checked.clear()
        ready = copied(job, *a)
        if not swapped:
            swapped.append(job.copy)
            _put_in_its_place(os.path.join(d.up.cache, job.copy))
        return ready
    monkeypatch.setattr(d.up, "_sound_copy", copy)
    sent = []
    real = yt.send_chunk
    monkeypatch.setattr(yt, "send_chunk", lambda *a, **k: sent.append(d.up.jobs[0].copy) or real(*a, **k))
    d.tick()
    assert swapped and not sent and small.inserts == 0


def test_a_round_that_began_before_the_upload_went_out_costs_none_of_the_day(small, tmp_path, monkeypatch):
    d = _desk(tmp_path, tmp_path / "rec")
    d.up.add(d.job())
    app, count = _playing(d), d.up._count

    def counting(*a):
        count(*a)
        assert json.load(open(d.store, encoding="utf-8"))["quota"]["uploads"] == 1                # stored before it would go out
        app.events.put(Event("detected", {}))
    monkeypatch.setattr(d.up, "_count", counting)
    d.tick()
    assert small.inserts == 0 and d.up.quota.uploads == 0 and len(d.up.jobs) == 1
    assert json.load(open(d.store, encoding="utf-8"))["quota"]["uploads"] == 0
    monkeypatch.setattr(d.up, "_count", count)
    app.events = queue.Queue()
    d.run()
    assert _videos(small) == 1 == d.up.quota.uploads


def test_an_upload_taken_back_from_the_count_that_cannot_be_stored_has_counted(small, tmp_path, monkeypatch):
    d = _desk(tmp_path, tmp_path / "rec")
    d.up.add(d.job())
    app, count, write = _playing(d), d.up._count, yt.fsops.write_atomic

    def full(path, data):
        raise OSError(28, "no room")

    def counting(*a):
        count(*a)
        app.events.put(Event("detected", {}))
        monkeypatch.setattr(yt.fsops, "write_atomic", full)
    monkeypatch.setattr(d.up, "_count", counting)
    d.tick()
    assert small.inserts == 0 and d.up.quota.uploads == 1 and d.up.unsaved
    monkeypatch.setattr(yt.fsops, "write_atomic", write)
    d.tick()
    assert json.load(open(d.store, encoding="utf-8"))["quota"]["uploads"] == 1


@pytest.mark.parametrize("old", [None, "just begun", "lost"])
def test_a_round_is_known_before_the_history_is_written(small, tmp_path, monkeypatch, old):
    """The window is at the detected round and waits for the history's file: the upload waits as well."""
    from fogscout.app_stats import StatsTab
    d = _desk(tmp_path, tmp_path / "rec")
    d.up.add(d.job())
    app, seen = _playing(d), []

    def write():
        seen.append(app._yt_round_runs())
        d.run(5)
    now = time.time()
    app._hist = None if old is None else {"t": now - (5 if old == "just begun" else 900), "map": "Ormond", "map_id": "ormond", "source": "auto"}
    app._round_running = lambda: app._hist is not None
    app._hist_unsaved = [(now - 3600, False, write)]
    path = str(tmp_path / "rounds.jsonl")
    app.__dict__.update(
        catalog=types.SimpleNamespace(maps={}), _update_score=lambda: None, _sysrec=None, _hist_path=lambda: path, _log=lambda *a: None,
        bloodpoints=types.SimpleNamespace(round_started=lambda t: (_ for _ in ()).throw(StopIteration)))
    for name in ("_hist_write", "_hist_retry"):
        setattr(app, name, getattr(StatsTab, name).__get__(app))
    with pytest.raises(StopIteration):                        # what follows is about the lobby
        StatsTab._hist_open(app, "coal-tower", 1, "auto")
    assert seen == [True] and app._hist["map_id"] == "coal-tower" and app._hist_unsaved == []
    assert small.inserts == 0 and len(d.up.jobs) == 1
