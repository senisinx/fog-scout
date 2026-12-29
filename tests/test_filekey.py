"""FSC-0087: one key per file (filekey) – made in the thread that finished the file and handed on to its entry: a drive that gets
another letter, another folder that is chosen and a file that is replaced in between change nothing. No OBS, no ffmpeg run."""
import os
import queue
import shutil
import threading
import time
import types

import pytest

from fogscout import clipedit, fsops, obsrec
from fogscout.app_recordings import RecordingsTab
import test_clip_window
import test_files_of_others
import test_upload_drives
from test_obsrec import _drain, _instant
from test_upload_drives import _clips, _file, _recorder, _work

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
        rec_job_cancel_btn=widget, _rec_editable=lambda _r: path,
        _rec_selected=lambda: obsrec.Recording(t=5.0, file="r.mkv", label="Ormond", marks=[60.0, 200.0]))
    for name in ("_rec_marks_progress", "_rec_marks_done"):
        setattr(app, name, types.MethodType(getattr(RecordingsTab, name), app))
    monkeypatch.setattr(clipedit, "probe", lambda _p: types.SimpleNamespace(ok=True, duration=300.0))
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
        [job] = qt_clip._SAVES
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
    from fogscout import filekey
    at = str(tmp_path / "E")
    _file(os.path.join(at, "a.mkv"))
    sticks["V"], r = at, _recorder()
    if there:
        obsrec.save_index(at, [obsrec.Recording(t=1.0, file="a.mkv", label="Haddonfield")])
    r._entry_later(filekey.FileKey(filekey.place_at(at), "a.mkv", filekey.NOT_SEEN), obsrec.Recording(t=5.0, file="a.mkv", label="Ormond"))
    _work(r)
    assert [e.label for e in obsrec.load_index(at)] == ["Haddonfield" if there else "Ormond"] and not r._late


# ------------------------------------------------------------------ F8, and what a program that ended left
def test_a_file_that_took_the_name_of_an_instant_clip_is_not_entered_as_the_clip(tmp_path, monkeypatch):
    """Replaced between the cut and the entry."""
    real, clips = fsops.delete_inside, tmp_path / "Clips"

    def delete(folder, path):                                 # the buffer goes, between the two
        for n in os.listdir(clips):
            if n.endswith(".mp4"):
                _file(str(clips / n), 77)
        return real(folder, path)
    monkeypatch.setattr(fsops, "delete_inside", delete)
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    assert d["ok"] and os.path.getsize(d["path"]) == 77 and obsrec.load_clips(str(clips)) == []


def test_an_instant_clip_that_is_not_touched_is_entered(tmp_path, monkeypatch):
    posted, _calls = _instant(tmp_path, monkeypatch, "ffmpeg")
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    [c] = obsrec.load_clips(str(tmp_path / "Clips"))
    assert (c.file, c.kind) == (d["file"], "instant")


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


# ------------------------------------------------------------------ the key
def test_a_key_is_only_certain_for_a_file_in_the_folder_it_was_written_to(tmp_path, sticks):
    from fogscout import filekey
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
    from fogscout import filekey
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
    from fogscout import filekey
    folder = str(tmp_path)
    path = _file(os.path.join(folder, "Clips", "a.mp4"))
    r, on = _recorder(), test_upload_drives._lock_index(monkeypatch)
    r.cfg = obsrec.Config(on=True, folder=folder)
    r.add_clip(filekey.of_clip(path, filekey.clip_place(path)), label="Ormond")
    r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    on[0] = False
    _work(r)
    _work(r)
    assert (_clips(folder)["a.mp4"].label, _clips(folder)["a.mp4"].yt) == ("Ormond", "vid") and not r._late
