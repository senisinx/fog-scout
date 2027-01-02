"""FSC-0087: one key per file (filekey) – made in the thread that finished the file and handed on to its entry: a drive that gets
another letter, another folder that is chosen and a file that is replaced in between change nothing. No OBS, no ffmpeg run."""
import os
import queue
import shutil
import threading
import time
import types

import pytest

from fogscout import clipedit, filekey, fsops, obsrec, recindex
from fogscout.app_recordings import RecordingsTab
import test_clip_window
import test_files_of_others
import test_upload_drives
from test_obsrec import _drain, _instant
from test_upload_drives import _clips, _file, _recorder, _work
from test_upload_queue import Desk, _linking
from test_upload_rest import _lock_index, _put_in_its_place

fake, small = test_upload_drives.fake, test_upload_drives.small

sticks, clip, qapp, _no_save_left = (test_upload_drives.sticks, test_clip_window.clip, test_clip_window.qapp,
                                     test_clip_window._no_save_left)


class Disk:
    """While ``asks`` is a list: what this thread, the window's, asks the disk."""

    def __init__(self, monkeypatch):
        self.asks = None
        for mod, name in ((os, "stat"), (os, "lstat"), (os, "scandir"), (os, "listdir"), (os.path, "exists"), (os.path, "isfile"),
                          (os.path, "isdir"), (os.path, "getsize")):
            def ask(*a, _real=getattr(mod, name), _name=name, **k):
                if self.asks is not None and threading.current_thread() is threading.main_thread():
                    self.asks.append((_name, a))
                return _real(*a, **k)
            monkeypatch.setattr(mod, name, ask)

    def watch(self, do, *args):
        self.asks = []
        try:
            do(*args)
            return self.asks
        finally:
            self.asks = None


@pytest.fixture
def disk(monkeypatch):
    return Disk(monkeypatch)


def _moved(folder, to):
    for _i in range(50):                                      # a thread of the editor may still read there
        try:
            return os.rename(folder, to)
        except PermissionError:
            time.sleep(0.1)
    os.rename(folder, to)


def _other_drive(at, *names):
    """Another drive has the letter ``at``, with clips of the same names, which are uploaded."""
    for n in names:
        _file(os.path.join(at, "Clips", n), 50)
    obsrec.save_clips(obsrec.clips_dir(at), [obsrec.Clip(file=n, t=1.0, label="Haddonfield", yt="link") for n in names])


HOW = ["another letter", "another letter, looked at", "another folder"]


def _meanwhile(how, tmp_path, r, sticks, at, *names):
    """What happens between the end of the export and the window's next turn. Returns (the clip's folder now, the other one)."""
    if how == "another folder":
        other = str(tmp_path / "other")
        _other_drive(other, *names)
        sticks["W"], r.cfg = other, obsrec.Config(on=True, volume="W", rel="DBD")
        assert r.folder() == other
        return at, other
    now = str(tmp_path / "G")
    _moved(at, now)
    _other_drive(at, *names)
    sticks.update(V=now, W=at)
    if how == "another letter, looked at":
        chosen, r.cfg = r.cfg, obsrec.Config(on=True, volume="W", rel="DBD")
        assert r.folder() == at
        r.cfg = chosen
    return now, at


def _in_its_own_index(mine, other, *names):
    assert {n: c.label for n, c in _clips(mine).items()} == dict.fromkeys(names, "Ormond")
    assert {n: (c.label, c.yt) for n, c in _clips(other).items()} == dict.fromkeys(names, ("Haddonfield", "link"))
    return True


# ------------------------------------------------------------------ the marks as single clips
@pytest.mark.parametrize("how", HOW)
def test_the_clips_of_the_marks_get_their_entries_in_their_own_folder(tmp_path, monkeypatch, sticks, disk, how):
    at = str(tmp_path / "E")
    path = _file(os.path.join(at, "r.mkv"))
    sticks["V"], r, widget = at, _recorder(), types.SimpleNamespace(winfo_manager=lambda: "", set=lambda _t: None)
    widget.configure = widget.pack = lambda **_k: None
    app = types.SimpleNamespace(
        recorder=r, settings={}, events=queue.Queue(), _log=lambda *_a: None, rec_marks_btn=widget, rec_job_var=widget,
        rec_job_cancel_btn=widget, _rec_editable=lambda _r: path, _rec_protect=lambda *_a: False,
        _rec_selected=lambda: obsrec.Recording(t=5.0, file="r.mkv", label="Ormond", marks=[60.0, 200.0]))
    for name in ("_rec_marks_progress", "_rec_marks_done"):
        setattr(app, name, types.MethodType(getattr(RecordingsTab, name), app))
    monkeypatch.setattr(clipedit, "probe", lambda _p: types.SimpleNamespace(ok=True, duration=300.0, audio_tracks=0))
    monkeypatch.setattr(clipedit, "cut", lambda _p, _s, _e, out, *_a, **_k: (bool(_file(out)), ""))
    RecordingsTab._rec_marks_clips(app)
    for t in threading.enumerate():
        if t.name == "mark-clips":
            t.join(30)
    names = os.listdir(os.path.join(at, "Clips"))
    assert len(names) == 2
    mine, other = _meanwhile(how, tmp_path, r, sticks, at, *names)
    asked = []
    while not app.events.empty():
        _kind, do, args = app.events.get()
        asked += disk.watch(do, *args)
    assert asked == []
    _work(r)
    assert _in_its_own_index(mine, other, *names) and not r._late


# ------------------------------------------------------------------ the editor
@pytest.mark.parametrize("what", ["clip", "still"])
@pytest.mark.parametrize("how", HOW)
def test_what_the_editor_saved_gets_its_entry_in_its_own_folder(qapp, clip, tmp_path, monkeypatch, sticks, disk, how, what):
    from PIL import Image
    from fogscout import qt_clip
    from test_upload_editor import _App, _pump
    app = _App(tmp_path)
    path = shutil.copy(clip, app.folder)
    sticks["V"], app.recorder = app.folder, _recorder()
    monkeypatch.setattr(clipedit, "export", lambda _p, _e, out, *_a, **_k: (bool(_file(out)), ""))
    app.round = lambda: obsrec.Recording(t=5.0, file=os.path.basename(path), label="Ormond")
    win = app.open(path, compact=True)
    asked, on_saved = [], win.on_saved
    win.on_saved = lambda out: asked.append(disk.watch(on_saved, out))
    try:
        assert _pump(qapp, lambda: win.info.ok and win.preview._img is not None and (win.loading is None or win.loading.finished))
        if what == "clip":
            win.save()
        else:
            monkeypatch.setattr(clipedit, "frame_at", lambda *_a, **_k: Image.new("RGB", (64, 36)))
            win.save_still(1.0)
        [job] = [j for j in qt_clip._SAVES if j.win is win]
        job.thread.join(30)                                   # it is there, and the window has not heard of it yet
        name = os.path.basename(job.out)
        mine, other = _meanwhile(how, tmp_path, app.recorder, sticks, app.folder, name)
        assert _pump(qapp, lambda: asked)
        _work(app.recorder)
        assert _in_its_own_index(mine, other, name) and not app.recorder._late and asked == [[]]
        assert _clips(mine)[name].kind == what
    finally:
        win._closing_asked = True
        win.close()
        _pump(qapp, lambda: False, 0.1)


# ------------------------------------------------------------------ a round
def _round(at, **kw):
    now = time.time()
    return {"t": now, "since": now - 9, "label": "Ormond", "marks": [3.0], **kw}, _file(os.path.join(at, "obs.mkv"), 300000, b"\x1aE\xdf\xa3")


def test_a_round_whose_drive_drops_out_while_it_is_entered_gets_its_entry(tmp_path, monkeypatch, sticks):
    at, off, real = str(tmp_path / "E"), str(tmp_path / "off"), obsrec.save_index
    os.makedirs(at)
    sticks["V"], r = at, _recorder(merge=False)

    def save(folder, recs):
        if sticks["V"] == at:
            os.rename(at, off)
            sticks["V"] = None
        real(folder, recs)
    monkeypatch.setattr(obsrec, "save_index", save)
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    r._file_away(*_round(at))
    _work(r)
    assert not os.path.exists(at) and len(r._late) == 1
    sticks["V"] = off                                         # back, with another letter
    _work(r)
    [e] = obsrec.load_index(off)
    assert (e.label, e.marks) == ("Ormond", [3.0]) and os.path.exists(os.path.join(off, e.file)) and not r._late


def test_the_index_of_a_drive_that_took_the_letter_stays_as_it_is(tmp_path, monkeypatch, sticks):
    """The drives are changed while pre-roll and round are joined."""
    at, now = str(tmp_path / "E"), str(tmp_path / "G")
    pre = _file(os.path.join(at, "Replay_1.mkv"), 300000, b"\x1aE\xdf\xa3")
    sticks["V"], r = at, _recorder(merge=True)
    theirs = [obsrec.Recording(t=1.0, file="b.mkv", label="Haddonfield", yt="link")]

    def join(_dest, pre_path, final):
        os.rename(at, now)
        _file(os.path.join(at, "b.mkv"))
        obsrec.save_index(at, theirs)
        sticks.update(V=now, W=at)
        return final, os.path.basename(pre_path), 0.0, False
    monkeypatch.setattr(r, "_join", join)
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    r._file_away(*_round(at, pre=pre))
    _work(r)
    assert [(e.file, e.label, e.yt) for e in obsrec.load_index(at)] == [("b.mkv", "Haddonfield", "link")]
    [e] = obsrec.load_index(now)
    assert e.label == "Ormond" and e.extra["merge_failed"] is True and not r._late


@pytest.mark.parametrize("there", [True, False])
def test_a_round_that_could_not_be_looked_at_never_takes_another_entry(tmp_path, sticks, there):
    at = str(tmp_path / "E")
    _file(os.path.join(at, "a.mkv"))
    sticks["V"], r = at, _recorder()
    if there:
        obsrec.save_index(at, [obsrec.Recording(t=1.0, file="a.mkv", label="Haddonfield")])
    r._entry_later(filekey.FileKey(filekey.place_at(at), "a.mkv", filekey.NOT_SEEN), obsrec.Recording(t=5.0, file="a.mkv", label="Ormond"))
    _work(r)
    [e] = obsrec.load_index(at)
    assert e.label == ("Haddonfield" if there else "Ormond") and not r._late
    assert obsrec.adopted(e)                                  # nobody knows whose video it is: never cleaned up


def _full(folder):
    """The drive is full: cleaning up takes all it may."""
    obsrec.prune(folder, obsrec.load_index(folder), limit=1, reserve=0, free=10 ** 9)
    return sorted(n for n in os.listdir(folder) if n.endswith(".mkv"))


@pytest.mark.parametrize("why", ["not looked at", "another number", "not looked at, entered at once"])
def test_a_recording_that_is_not_known_for_certain_is_listed_and_never_cleaned_up(tmp_path, monkeypatch, sticks, why):
    at = str(tmp_path / "E")
    sticks["V"], r, extra = at, _recorder(merge=False), {"sources": ["dbd"], "tracks": 31}
    if why == "not looked at, entered at once":
        rec, path = _round(at, sources=["dbd"], tracks=31)
        monkeypatch.setattr(filekey, "of", lambda _f, rel, before: filekey.FileKey(before, rel, filekey.NOT_SEEN))
        monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
        r._file_away(rec, path)
    else:
        path = _file(os.path.join(at, "a.mkv"))
        if why == "another number":                           # all else is the same
            monkeypatch.setattr(fsops, "identity", lambda st: f"{st.st_size}-{st.st_mtime_ns}")
            key = filekey.of(at, "a.mkv", filekey.place_at(at))
            _put_in_its_place(path)
        else:
            key = filekey.FileKey(filekey.place_at(at), "a.mkv", filekey.NOT_SEEN)
        r._entry_later(key, obsrec.Recording(t=5.0, file="a.mkv", label="Ormond", marks=[3.0], extra=extra))
        _work(r)
    [e] = obsrec.load_index(at)
    assert (e.label, e.marks, e.extra) == ("Ormond", [3.0], {"sources": ["dbd"], "adopted": True}) and not r._late
    assert _full(at) == [e.file]


@pytest.mark.parametrize("known", [True, False])
def test_an_entry_that_waited_leaves_the_others_of_its_name_as_they_are(tmp_path, sticks, known):
    """The video was taken in by hand meanwhile, or an old entry names it."""
    at = str(tmp_path / "E")
    _file(os.path.join(at, "a.mkv"))
    sticks["V"], r = at, _recorder(limit_gb=1)
    key = filekey.of(at, "a.mkv", filekey.place_at(at)) if known else filekey.FileKey(filekey.place_at(at), "a.mkv", filekey.NOT_SEEN)
    theirs = obsrec.Recording(t=1.0, file="a.mkv", marks=[7.0], yt="link", extra={"adopted": True})
    obsrec.save_index(at, [theirs])
    r._entry_later(key, obsrec.Recording(t=5.0, file="a.mkv", label="Ormond", marks=[3.0]))
    _work(r)
    first, *ours = obsrec.load_index(at)
    assert (first.t, first.marks, first.yt, first.extra) == (1.0, [7.0], "link", {"adopted": True})
    assert [(e.label, e.marks) for e in ours] == ([("Ormond", [3.0])] if known else []) and not r._late
    assert _full(at) == ["a.mkv"]


def test_an_entry_that_waited_keeps_what_was_said_of_its_first_version(tmp_path, sticks):
    at = str(tmp_path / "E")
    _file(os.path.join(at, "a.mkv"))
    sticks["V"], r = at, _recorder()
    obsrec.save_index(at, [obsrec.Recording(t=5.0, file="a.mkv", keep=True, yt="link", extra={"adopted": True})])
    r._entry_later(filekey.of(at, "a.mkv", filekey.place_at(at)), obsrec.Recording(t=5.0, file="a.mkv", marks=[3.0], extra={"tracks": 1}))
    _work(r)
    [e] = obsrec.load_index(at)
    assert (e.keep, e.yt, e.marks, e.extra) == (True, "link", [3.0], {"adopted": True, "tracks": 1})


# ------------------------------------------------------------------ the drive changes while a round is filed
def _changed(tmp_path, sticks, at, *files):
    """Another drive has the letter from now on, with ``files`` and an index of its own. Returns the round's folder now."""
    now = str(tmp_path / "G")
    _moved(at, now)
    os.makedirs(at)
    for n in files:
        _file(os.path.join(at, n), 50)
    recindex.save_index(at, [obsrec.Recording(t=1.0, file="b.mkv", label="Haddonfield", yt="link")])
    sticks.update(V=now, W=at)
    return now


BESIDE = {"inputs": [(1.0, 5)], "events": [(2.0, "hook", 1)]}


@pytest.mark.parametrize("taken", [False, True])
@pytest.mark.parametrize("when", ["before the entry", "while it is joined"])
def test_what_belongs_to_a_round_is_written_beside_it(tmp_path, monkeypatch, sticks, when, taken):
    """``taken``: files of those names are there already, and are somebody else's."""
    from fogscout import inputs, moments
    at = str(tmp_path / "E")
    pre = _file(os.path.join(at, "Replay_1.mkv"), 300000, b"\x1aE\xdf\xa3")
    sticks["V"], r = at, _recorder(merge=True)
    rec, path = _round(at, pre=pre, **BESIDE)
    if taken:
        name = obsrec.file_name(rec["t"], "Ormond", "", ".mkv")
        for end in (inputs.INPUTS_SUFFIX, moments.EVENTS_SUFFIX):
            _file(os.path.join(at, name + end), 7)

    def look(_p):
        if when == "before the entry":
            _changed(tmp_path, sticks, at)

    def join(_dest, pre_path, final):
        if when == "while it is joined":
            _changed(tmp_path, sticks, at)
        return final, os.path.basename(pre_path), 0.0, False
    monkeypatch.setattr(obsrec, "picture_check", look)
    monkeypatch.setattr(r, "_join", join)
    r._file_away(rec, path)
    now = str(tmp_path / "G")
    _work(r)
    assert os.listdir(at) == [obsrec.INDEX] and not r._late
    [e] = obsrec.load_index(now)
    beside = {n: os.path.getsize(os.path.join(now, n)) for n in os.listdir(now) if n.endswith(".json")}
    if taken:
        assert (e.inputs, e.events) == ("", "") and list(beside.values()) == [7, 7]
    else:
        assert beside.keys() == {e.inputs, e.events} and inputs.load(os.path.join(now, e.inputs)) == BESIDE["inputs"]
        assert moments.load_game(os.path.join(now, e.events)) == BESIDE["events"]


@pytest.mark.parametrize("when", ["after the entry", "while it is deleted"])
@pytest.mark.parametrize("how", ["filed", "made up for", "farming days"])
def test_cleaning_up_stops_when_another_drive_gets_the_letter(tmp_path, monkeypatch, sticks, how, when):
    at, now, old = str(tmp_path / "E"), str(tmp_path / "G"), ["b.mkv", "c.mkv"]
    for n in old:
        _file(os.path.join(at, n))
    sticks["V"], r = at, _recorder(merge=False, limit_gb=1, farming_days=7)
    r._farming_t = 0.0 if how == "farming days" else time.time()
    monkeypatch.setattr(r, "_expire_farming", r._expire_farming if how == "farming days" else lambda **_k: None)
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    obsrec.save_index(at, [obsrec.Recording(t=1.0 + i, file=n, farming=True) for i, n in enumerate(old)])
    done, size, delete, save, load = [], os.path.getsize, fsops.delete_inside, obsrec.save_index, obsrec.load_index
    monkeypatch.setattr(os.path, "getsize", lambda p: 900 * 1024 ** 2 if str(p).endswith(".mkv") else size(p))

    def change():
        if sticks["V"] == at:
            _changed(tmp_path, sticks, at, *old)

    def deleting(folder, path):
        delete(folder, path)
        if when == "while it is deleted":
            change()

    def after(real):
        def do(*a, **k):
            out = real(*a, **k)
            done.append(1)
            if when == "after the entry" and len(done) == (2 if how == "filed" else 1):      # (a round is entered twice)
                change()
            return out
        return do
    monkeypatch.setattr(fsops, "delete_inside", deleting)
    if how == "farming days":                                 # nothing is written before it
        monkeypatch.setattr(obsrec, "load_index", after(load))
        r._expire_farming(force=True)
    else:
        rec, path = _round(at)
        if how == "made up for":
            os.rename(path, os.path.join(at, "a.mkv"))
            r._entry_later(filekey.of(at, "a.mkv", filekey.place_at(at)), obsrec.Recording(t=5.0, file="a.mkv", label="Ormond"))
        monkeypatch.setattr(obsrec, "save_index", after(save))
        if how == "made up for":
            r._late_steps(force=True)
        else:
            r._file_away(rec, path)
    assert sticks["V"] == now and [(e.file, e.label, e.yt) for e in load(at)] == [("b.mkv", "Haddonfield", "link")]
    assert [n for n in old if os.path.exists(os.path.join(at, n))] == old
    _work(r)
    r._folder_hit = None
    r._expire_farming(force=True)
    assert [e.label for e in load(now)] == ([] if how == "farming days" else ["Ormond"]) and not r._late
    assert [n for n in old if os.path.exists(os.path.join(at, n))] == old


@pytest.mark.parametrize("what", ["filed last", "open in an editor"])
def test_what_is_protected_stays_so_when_its_folder_is_found_by_the_volume(tmp_path, monkeypatch, sticks, what):
    """The folder was chosen without its volume; its drive comes back with another letter."""
    at, now = str(tmp_path / "E"), str(tmp_path / "G")
    r, on = _recorder(merge=False, limit_gb=1), _lock_index(monkeypatch, "save_index")
    r.cfg = obsrec.Config(on=True, folder=at, merge=False, limit_gb=1)
    os.makedirs(at)
    sticks["V"], size = at, os.path.getsize
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    first = time.time()
    r._file_away(*_round(at, t=first, label="Ormond"))
    on[0] = False
    monkeypatch.setattr(os.path, "getsize", lambda p: 900 * 1024 ** 2 if str(p).endswith(".mkv") else size(p))
    if what == "open in an editor":
        _file(os.path.join(at, "c.mkv"))
        obsrec.save_index(at, [obsrec.Recording(t=1.0, file="c.mkv", label="Coal Tower")])
        r.protect({os.path.join(at, "c.mkv")})
    else:
        r._file_away(*_round(at, t=first - 60, label="Haddonfield"))
    assert len(r._late) == 1
    before = {e.label for e in obsrec.load_index(at)}
    _moved(at, now)
    sticks["V"] = now
    _work(r)
    assert not r._late and {e.label for e in obsrec.load_index(now)} == before | {"Ormond"}
    assert all(os.path.exists(os.path.join(now, e.file)) for e in obsrec.load_index(now))


def _big(monkeypatch):
    size = os.path.getsize
    monkeypatch.setattr(os.path, "getsize", lambda p: 900 * 1024 ** 2 if str(p).endswith(".mkv") else size(p))


def test_the_round_filed_last_stays_protected_when_an_older_one_is_moved(tmp_path, monkeypatch, sticks):
    """The older one was filed while the folder was known by its path only."""
    at, later = str(tmp_path / "E"), time.time()
    os.makedirs(at)
    r, on = _recorder(merge=False, limit_gb=1), _lock_index(monkeypatch, "save_index")
    on[0], r.cfg = False, obsrec.Config(on=True, folder=at, merge=False)
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    r._file_away(*_round(at, t=later - 7200, label="Coal Tower"))
    sticks["V"], r.cfg = at, obsrec.Config(on=True, volume="V", rel="DBD", merge=False)
    r._folder_hit, on[0] = None, True
    r._file_away(*_round(at, t=later, label="Ormond"))        # waits
    on[0] = False
    r._file_away(*_round(at, t=later - 3600, label="Haddonfield"))
    r._set_farming(later - 7200, True)
    r.cfg = obsrec.Config(on=True, volume="V", rel="DBD", merge=False, limit_gb=1)
    _big(monkeypatch)
    _work(r)
    assert {"Haddonfield", "Ormond"} <= {e.label for e in obsrec.load_index(at)} and not r._late
    assert all(os.path.exists(os.path.join(at, *e.file.split("/"))) for e in obsrec.load_index(at))


def test_the_round_filed_last_stays_protected_when_one_is_filed_on_another_drive(tmp_path, monkeypatch, sticks):
    """The folder is known by its path only, and another drive has that path for a while."""
    at, now, later = str(tmp_path / "E"), str(tmp_path / "G"), time.time()
    os.makedirs(at)
    sticks["V"], r, on = at, _recorder(), _lock_index(monkeypatch, "save_index")
    r.cfg = obsrec.Config(on=True, folder=at, merge=False)
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    r._file_away(*_round(at, t=later, label="Ormond"))        # waits
    on[0] = False
    r._file_away(*_round(at, t=later - 3600, label="Haddonfield"))
    _moved(at, now)
    os.makedirs(at)
    sticks.update(V=now, W=at)
    r._file_away(*_round(at, t=later - 60, label="Coal Tower"))
    r.cfg = obsrec.Config(on=True, folder=at, merge=False, limit_gb=1)
    _big(monkeypatch)
    _work(r)
    assert {e.label for e in obsrec.load_index(now)} == {"Haddonfield", "Ormond"} and not r._late
    assert all(os.path.exists(os.path.join(now, e.file)) for e in obsrec.load_index(now))


def test_nothing_more_is_deleted_once_the_folder_could_not_be_told(tmp_path, monkeypatch, sticks):
    at, names = str(tmp_path / "E"), ["a.mkv", "b.mkv", "c.mkv"]
    for n in names:
        _file(os.path.join(at, n))
    sticks["V"], r, recs = at, _recorder(), [obsrec.Recording(t=1.0 + i, file=n) for i, n in enumerate(names)]
    _big(monkeypatch)
    place, real, asked = filekey.place_at(at), filekey.place_at, []

    def place_at(folder):
        asked.append(1)
        return "" if len(asked) == 1 else real(folder)
    monkeypatch.setattr(filekey, "place_at", place_at)
    left, deleted = r._clean(recindex.prune, at, recs, 2 * 1024 ** 3, place, r._used(at))
    assert (left, deleted) == (recs, []) and all(os.path.exists(os.path.join(at, n)) for n in names)


def test_cleaning_up_after_a_round_asks_which_drive_is_there(tmp_path, sticks):
    """The drive went a moment ago; the one that got its letter has recordings of its own."""
    at = str(tmp_path / "E")
    os.makedirs(at)
    sticks["V"], r = at, _recorder(farming_days=1)
    assert r.folder() == at
    _changed(tmp_path, sticks, at, "b.mkv")
    recindex.save_index(at, [obsrec.Recording(t=1.0, file="b.mkv", farming=True)])
    sticks["V"] = None
    r._expire_farming(force=True)
    assert os.path.exists(os.path.join(at, "b.mkv")) and len(obsrec.load_index(at)) == 1


def test_what_was_written_beside_a_round_already_is_named_in_its_entry(tmp_path, monkeypatch, sticks):
    """Its folder could not be told right after the first one was written."""
    from fogscout import inputs, moments
    at = str(tmp_path / "E")
    os.makedirs(at)
    sticks["V"], r = at, _recorder(merge=False)
    rec, path = _round(at, **BESIDE)
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: None)
    write, real, off = r._write_inputs, filekey.place_at, [False]

    def written(*a):
        name = write(*a)
        off[0] = not seen
        seen.append(1)
        return name

    def place_at(folder):
        if off[0]:
            off[0] = False
            return ""
        return real(folder)
    seen = []
    monkeypatch.setattr(r, "_write_inputs", written)
    monkeypatch.setattr(filekey, "place_at", place_at)
    r._file_away(rec, path)
    assert len(r._late) == 1
    _work(r)
    [e] = obsrec.load_index(at)
    assert inputs.load(os.path.join(at, e.inputs)) == BESIDE["inputs"] and moments.load_game(os.path.join(at, e.events)) == BESIDE["events"]
    assert e.inputs and e.events and not r._late


def test_a_link_that_is_due_with_the_entry_of_its_clip_finds_it(tmp_path, monkeypatch, sticks):
    at = str(tmp_path / "E")
    path = _file(os.path.join(at, "Clips", "a.mp4"))
    sticks["V"], r, on = at, _recorder(), _lock_index(monkeypatch)
    r.add_clip(filekey.of_clip(path, filekey.clip_place(path)), label="Ormond")
    r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    r._late.sort(key=lambda x: x[2] is not None)              # the entry had to wait once more, behind the link
    assert [x[2] is None for x in r._late] == [True, False]
    on[0] = False
    _work(r)
    _work(r)
    assert (_clips(at)["a.mp4"].label, _clips(at)["a.mp4"].yt) == ("Ormond", "vid") and not r._late


def test_a_link_goes_to_the_last_recording_of_its_name(tmp_path, sticks):
    at = str(tmp_path / "E")
    path = _file(os.path.join(at, "a.mkv"))
    sticks["V"], r = at, _recorder()
    obsrec.save_index(at, [obsrec.Recording(t=1.0, file="a.mkv", yt="first"), obsrec.Recording(t=5.0, file="a.mkv")])
    r.set_link("round", "a.mkv", "vid", fsops.identity(os.stat(path)))
    _work(r)
    assert [e.yt for e in obsrec.load_index(at)] == ["first", "vid"]


# ------------------------------------------------------------------ F8, and what a program that ended left
def _taken(tmp_path, monkeypatch):
    """Another file gets the name of the instant clip, between the cut and the entry."""
    real, clips = fsops.delete_inside, tmp_path / "Clips"

    def delete(folder, path):                                 # the buffer goes, between the two
        for n in os.listdir(clips):
            if n.endswith(".mp4"):
                _file(str(clips / n), 77)
        return real(folder, path)
    monkeypatch.setattr(fsops, "delete_inside", delete)


def test_a_file_that_took_the_name_of_an_instant_clip_is_not_entered_as_the_clip(tmp_path, monkeypatch):
    clips = tmp_path / "Clips"
    _taken(tmp_path, monkeypatch)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    assert d["ok"] and os.path.getsize(d["path"]) == 77 and obsrec.load_clips(str(clips)) == []


def test_an_instant_clip_that_is_not_touched_is_entered(tmp_path, monkeypatch):
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    [c] = obsrec.load_clips(str(tmp_path / "Clips"))
    assert (c.file, c.kind) == (d["file"], "instant")


@pytest.mark.parametrize("what", ["instant", "editor"])
@pytest.mark.parametrize("then", ["as it was made", "another file", "not looked at"])
def test_only_the_clip_that_was_made_goes_up_by_itself(small, tmp_path, monkeypatch, what, then):
    from fogscout.app_settings import SettingsTab
    d = Desk(tmp_path)
    d.folder = str(tmp_path)
    d.up.set_state(False, obsrec.SOURCES, d.folder)
    app = _linking(d)
    app.settings["youtube_on"], app._yt_asked = True, set()
    app._killer_of = str
    app._clip_toast = app._rec_card_clip_saved = lambda *_a: None
    if then == "not looked at":
        monkeypatch.setattr(filekey, "of", lambda _f, rel, before: filekey.FileKey(before, rel, filekey.NOT_SEEN))
    if what == "instant":
        if then == "another file":
            _taken(tmp_path, monkeypatch)
        posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
        [said] = [x for k, x in _drain(posted) if k == "clip"]
        SettingsTab._rec_event(app, "clip", said)
        name = said["file"]
    else:
        name, out = "a.mp4", _file(str(tmp_path / "Clips" / "a.mp4"))
        win = types.SimpleNamespace(saved_mix={out: True}, saved_shared={}, saved_seconds={out: 3.0},
                                    saved_key={out: filekey.of_clip(out, filekey.clip_place(out))})
        if then == "another file":
            _file(out, 77)
        RecordingsTab._clip_saved(app, obsrec.Recording(t=5.0, file="r.mkv"), out, win)
    assert [j.rel for j in d.up.jobs] == ([f"Clips/{name}"] if then != "not looked at" else [])
    assert any("nicht eingereiht" in t and name in t for t in app.logs) is (then == "not looked at")
    if then == "another file":                                # seen by the upload's thread: the window asks no disk
        d.run()
        assert small.inserts == 0 and [x["rel"] for x in d.told("failed")] == [f"Clips/{name}"] and not d.up.jobs


def test_a_clip_finished_after_the_program_had_ended_gets_an_entry(tmp_path, monkeypatch):
    folder, old = str(tmp_path), time.time() - obsrec.PART_STALE_S - 60
    cut, f8 = "2026-12-01 20-00 Coal Tower – Clip 0m01s-0m03s.mp4", "2026-12-01 20-00 Coal Tower – Nurse (Sofort-Clip).mp4"
    obsrec.save_index(folder, [obsrec.Recording(t=5.0, file="2026-12-01 20-00 Coal Tower.mkv", label="Coal Tower", map_id="coal-tower",
                                                role="killer", killer="Nurse")])
    for name in (cut + obsrec.PART_EXT, os.path.join(".cut.77.0123abcd.tmp", f8)):
        path = _file(os.path.join(folder, "Clips", name))
        with open(path, "wb") as fh:
            fh.write(test_files_of_others.MP4)
        os.utime(path, (old, old))
    r = _recorder()
    r.cfg = obsrec.Config(on=True, folder=folder)
    r._settle_parts()
    got = _clips(folder)
    assert {n: (c.kind, c.source, c.killer, c.mix, c.seconds) for n, c in got.items()} == {
        cut: ("clip", 5.0, "Nurse", False, 0.0), f8: ("instant", 5.0, "Nurse", False, 0.0)}
    assert all(abs(c.t - old) < 2 for c in got.values())
    r.set_link("clip", f"Clips/{cut}", "vid")                 # and keeps the link of its upload
    _work(r)
    assert _clips(folder)[cut].yt == "vid"


CUT = "2026-12-01 20-00 Coal Tower – Clip 0m01s-0m03s.mp4"


def _left_over(folder):
    """A clip the program did not come to naming, and its round. Returns the recorder that will."""
    old, path = time.time() - obsrec.PART_STALE_S - 60, _file(os.path.join(folder, "Clips", CUT + obsrec.PART_EXT))
    obsrec.save_index(folder, [obsrec.Recording(t=5.0, file="2026-12-01 20-00 Coal Tower.mkv", label="Coal Tower", map_id="coal-tower",
                                                farming=True)])
    with open(path, "wb") as fh:
        fh.write(test_files_of_others.MP4)
    os.utime(path, (old, old))
    r = _recorder()
    r.cfg = obsrec.Config(on=True, folder=folder)
    return r


def test_a_left_over_clip_never_takes_an_entry_that_is_there(tmp_path, monkeypatch):
    folder = str(tmp_path)
    r, entry = _left_over(folder), obsrec.Clip(file=CUT, t=1.0, kind="clip", label="Ormond", seconds=9.0, mix=True, yt="link")
    save, on = obsrec.save_clips, _lock_index(monkeypatch)
    r._settle_parts()
    assert len(r._late) == 1
    save(obsrec.clips_dir(folder), [entry])
    on[0] = False
    _work(r)
    assert _clips(folder) == {CUT: entry} and os.path.exists(os.path.join(folder, "Clips", CUT)) and not r._late


@pytest.mark.parametrize("what", ["editor", "instant"])
def test_a_left_over_clip_gets_a_name_no_entry_has(tmp_path, monkeypatch, what):
    """The file of the entry is gone; what is known of its sound says nothing of the new one."""
    folder, clips, name = str(tmp_path), str(tmp_path / "Clips"), CUT
    r = _left_over(folder)
    if what == "instant":
        name, own = "2026-12-01 20-00 Coal Tower (Sofort-Clip).mp4", os.path.join(clips, ".cut.77.0123abcd.tmp")
        os.makedirs(own)
        os.rename(os.path.join(clips, CUT + obsrec.PART_EXT), os.path.join(own, name))
    entry = obsrec.Clip(file=name, t=1.0, kind="clip", label="Ormond", mix=True, yt="link")
    obsrec.save_clips(clips, [entry])
    real, locked = recindex._open_index, [True]

    def opened(path, strict):
        if locked[0] and strict and os.path.basename(path) == obsrec.CLIPS_INDEX:
            raise PermissionError(13, "locked")
        return real(path, strict)
    monkeypatch.setattr(recindex, "_open_index", opened)
    r._settle_parts()                                         # which names are taken is not known: not now
    assert not [n for n in os.listdir(clips) if n.endswith(".mp4")] and not r._late
    locked[0], r._parts_t = False, 0.0
    r._settle_parts()
    _work(r)
    [c] = obsrec.list_clips(clips, obsrec.load_index(folder))
    assert (c.file, c.mix, c.yt, c.label) == (name.replace(".mp4", " (2).mp4"), False, "", "Coal Tower")
    assert _clips(folder)[name] == entry


def test_a_left_over_clip_waits_for_the_index_that_names_its_round(tmp_path, monkeypatch):
    folder, real, locked = str(tmp_path), recindex._open_index, [True]
    r = _left_over(folder)

    def opened(path, strict):
        if locked[0] and os.path.basename(path) == obsrec.INDEX:
            raise PermissionError(13, "locked")
        return real(path, strict)
    monkeypatch.setattr(recindex, "_open_index", opened)
    r._settle_parts()
    _work(r)
    locked[0] = False
    _work(r)
    [c] = obsrec.list_clips(obsrec.clips_dir(folder), obsrec.load_index(folder))
    assert (c.file, c.source, c.map_id, c.farming) == (CUT, 5.0, "coal-tower", True) and not r._late
    assert CUT in _clips(folder)


def test_a_left_over_clip_gets_no_entry_through_a_linked_folder(tmp_path, dir_link):
    folder, target = str(tmp_path / "rec"), str(tmp_path / "target")
    r = _left_over(folder)
    os.rename(os.path.join(folder, "Clips"), target)
    dir_link(target, os.path.join(folder, "Clips"))
    r._settle_parts()
    _work(r)
    assert os.listdir(target) == [CUT] and not r._late        # it has its name, as before


# ------------------------------------------------------------------ the key
def test_a_key_is_only_certain_for_a_file_in_the_folder_it_was_written_to(tmp_path, sticks):
    a = str(tmp_path / "A")
    path = _file(os.path.join(a, "Clips", "a.mp4"))
    sticks["V"] = a
    before = filekey.clip_place(path)
    key = filekey.of_clip(path, before)
    assert key.seen and key.is_file(os.stat(path)) and (key.place, key.rel) == (before, "Clips/a.mp4")
    assert key == filekey.of(a, "Clips/a.mp4", before)
    sticks.update(V=None, W=a)                                # another drive has the letter, with a file of that name
    late = filekey.of_clip(path, before)
    assert late.place == before and not late.seen and not late.is_file(os.stat(path))
    assert not filekey.of_clip(path + "x", filekey.clip_place(path)).seen


def test_a_key_names_the_folder_as_the_settings_do(tmp_path):
    """With this system's own volumes."""
    folder = str(tmp_path)
    r = _recorder()
    volume, rel = filekey.volume_of(folder)
    r.cfg = obsrec.Config(on=True, volume=volume, rel=rel, folder=folder)
    place = filekey.place_at(folder)
    assert place == r.place == r._named(place) and os.path.normcase(obsrec.folder_at(place)) == os.path.normcase(folder)
    r.cfg = obsrec.Config(on=True, folder=folder)             # chosen when the volume could not be read
    assert r._named(place) == r.place and r._named(filekey.place_at(folder + "x")) != r.place
    before = r.place
    assert r.folder()
    r.cfg = obsrec.Config(on=True, folder=folder + "x")       # another one is chosen: the first keeps its name
    assert r._named(place) == before != r.place


def test_a_link_waits_for_the_entry_of_its_clip_in_a_folder_known_by_its_path(tmp_path, monkeypatch):
    folder = str(tmp_path)
    path = _file(os.path.join(folder, "Clips", "a.mp4"))
    r, on = _recorder(), _lock_index(monkeypatch)
    r.cfg = obsrec.Config(on=True, folder=folder)
    r.add_clip(filekey.of_clip(path, filekey.clip_place(path)), label="Ormond")
    r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    on[0] = False
    _work(r)
    _work(r)
    assert (_clips(folder)["a.mp4"].label, _clips(folder)["a.mp4"].yt) == ("Ormond", "vid") and not r._late


@pytest.mark.parametrize("then", ["there", "another letter"])
def test_a_link_waits_for_the_entry_of_a_clip_whose_volume_was_not_read(tmp_path, monkeypatch, sticks, then):
    """The settings know it."""
    at, now = str(tmp_path / "E"), str(tmp_path / "G")
    path = _file(os.path.join(at, "Clips", "a.mp4"))
    key = filekey.of_clip(path, filekey.clip_place(path))
    assert "|" not in key.place
    sticks["V"], r, on = at, _recorder(), _lock_index(monkeypatch)
    assert r.folder() == at
    r.add_clip(key, label="Ormond")
    r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    assert not [d for k, d in r.said if d.get("what") == "link"]
    if then == "another letter":
        _moved(at, now)
        sticks["V"] = now
    on[0] = False
    _work(r)
    _work(r)
    c = _clips(sticks["V"])["a.mp4"]
    assert (c.label, c.yt) == ("Ormond", "vid") and not r._late


def test_a_link_waits_while_another_drive_has_the_path_its_folder_is_known_by(tmp_path, sticks):
    at, off = str(tmp_path / "E"), str(tmp_path / "off")
    path = _file(os.path.join(at, "Clips", "a.mp4"))
    sticks["V"], r = at, _recorder()
    r.cfg = obsrec.Config(on=True, folder=at)
    key = filekey.of_clip(path, filekey.clip_place(path))
    assert "|" in key.place
    _moved(at, off)                                           # pulled, and another one is there
    os.makedirs(os.path.join(at, "Clips"))
    sticks.update(V=None, W=at)
    r.add_clip(key, label="Ormond")
    r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    assert len(r._late) == 2 and not _clips(at)
    shutil.rmtree(at)
    _moved(off, at)
    sticks.update(V=at, W=None)
    _work(r)
    _work(r)
    assert (_clips(at)["a.mp4"].label, _clips(at)["a.mp4"].yt) == ("Ormond", "vid") and not r._late
