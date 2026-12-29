"""FSC-0087: what is in use – waiting for its upload or open in an editor – is protected as one file in one recordings folder,
whichever is chosen and whatever letter its drive has. No OBS, no ffmpeg run, no window: the recorder's steps are driven by hand."""
import os
from types import SimpleNamespace as N

import pytest

from fogscout import filekey, fsops, inputs, obsrec, recindex, ytupload as yt
from fogscout.app_recordings import RecordingsTab
from fogscout.editormontage import MontageMixin
import test_upload_drives
from test_upload_drives import _file, _recorder, _work

sticks = test_upload_drives.sticks
HOW = ["farming days", "room", "by hand"]


def _folder(path, *names, **kw):
    """A recordings folder with old farming recordings ``names``."""
    for n in names:
        _file(os.path.join(path, *n.split("/")))
    obsrec.save_index(path, [obsrec.Recording(t=1000.0 + i, end=1700.0 + i, file=n, farming=True, **kw) for i, n in enumerate(names)])
    return path


def _choose(r, volume):
    r.cfg, r._folder_hit = obsrec.Config(on=True, volume=volume, rel="DBD", farming_days=1), None


def _tidy(r, how):
    """All that may go goes. Returns what is left in the folder of now."""
    folder = r.folder()
    if how == "farming days":
        r._expire_farming(force=True)
    elif how == "room":
        obsrec.save_index(folder, r._prune(folder, obsrec.load_index(folder), 1, "new.mkv")[0])
    else:
        for e in obsrec.load_index(folder):
            r._delete_one(e.t, e.file)
    names = [e.file for e in obsrec.load_index(folder)]
    assert all(os.path.exists(os.path.join(folder, *n.split("/"))) for n in names)
    return names


def _app(r, *jobs, windows=()):
    app = N(youtube=N(ready=True, jobs=[yt.Job(rel=rel, folder=place) for place, rel in jobs]), _yt_queued=set(), recorder=r,
            _clip_windows=list(windows))
    RecordingsTab._rec_protect(app)
    return app


# ------------------------------------------------------------------ a waiting upload and the recordings of its name
@pytest.mark.parametrize("how", HOW)
def test_a_waiting_upload_counts_in_its_own_folder_whichever_is_chosen(tmp_path, sticks, how):
    a, b = _folder(str(tmp_path / "A"), "x.mkv", "y.mkv"), _folder(str(tmp_path / "B"), "x.mkv")
    sticks.update(V=a, W=b)
    r = _recorder("W", farming_days=1)
    _app(r, (filekey.place_at(a), "x.mkv"))
    assert _tidy(r, how) == []                                # the other folder's recording of that name
    _choose(r, "V")                                           # its own one is chosen, and the window has not said anything yet
    assert _tidy(r, how) == ["x.mkv"]


@pytest.mark.parametrize("place", ["", "path"])
@pytest.mark.parametrize("how", HOW)
def test_an_upload_whose_folder_is_not_known_for_certain_counts_in_any(tmp_path, sticks, how, place):
    b = _folder(str(tmp_path / "B"), "x.mkv", "y.mkv")
    sticks["W"], r = b, _recorder("W", farming_days=1)
    _app(r, (place and filekey.place_of("", "", str(tmp_path / "A")), "x.mkv"))
    assert _tidy(r, how) == ["x.mkv"]


@pytest.mark.parametrize("how", HOW)
def test_folders_without_a_volume_are_told_apart_by_their_paths(tmp_path, sticks, how):
    """As in the network."""
    a, b = (_folder(str(tmp_path / n), "x.mkv", "y.mkv") for n in "AB")
    r = _recorder(farming_days=1)
    r.cfg = obsrec.Config(on=True, folder=b, farming_days=1)
    _app(r, (filekey.place_at(a), "x.mkv"))
    assert _tidy(r, how) == []
    r.cfg = obsrec.Config(on=True, folder=a, farming_days=1)
    assert _tidy(r, how) == ["x.mkv"]


@pytest.mark.parametrize("own", [True, False])
def test_a_recording_is_moved_to_farming_unless_its_own_upload_waits(tmp_path, sticks, own):
    a, b = (_folder(str(tmp_path / n), "x.mkv") for n in "AB")
    sticks.update(V=a, W=b)
    r = _recorder("W", farming_sub=True)
    _app(r, (filekey.place_at(b if own else a), "x.mkv"))
    r._set_farming(1000.0, True)
    assert [e.file for e in obsrec.load_index(b)] == ["x.mkv" if own else "Farming/x.mkv"]


def test_only_the_file_that_is_being_deleted_comes_too_late(tmp_path, monkeypatch, sticks):
    a, b = (_folder(str(tmp_path / n), "x.mkv") for n in "AB")
    sticks.update(V=a, W=b)
    r, said, delete = _recorder("W", farming_days=1), [], fsops.delete_inside

    def deleting(*args):
        said.extend(r.deleting((place, "x.mkv")) for place in (filekey.place_at(a), filekey.place_at(b), ""))
        said.extend(r.deleting(os.path.join(f, "x.mkv")) for f in (a, b))
        return delete(*args)
    monkeypatch.setattr(fsops, "delete_inside", deleting)
    r._expire_farming(force=True)
    assert said == [False, True, True, False, True] and not r.deleting((filekey.place_at(b), "x.mkv"))


# ------------------------------------------------------------------ an editor and the letter of its drive
@pytest.mark.parametrize("taken", [False, True])
@pytest.mark.parametrize("how", HOW)
def test_what_is_open_in_an_editor_stays_when_its_drive_gets_another_letter(tmp_path, sticks, how, taken):
    """``taken``: another drive has the old letter since, and its folder was looked at."""
    at, now = _folder(str(tmp_path / "E"), "x.mkv", "y.mkv"), str(tmp_path / "G")
    sticks["V"], r = at, _recorder(farming_days=1)
    assert r.folder() == at
    windows = [N(path=os.path.join(at, "x.mkv"))]
    app = _app(r, windows=windows)
    os.rename(at, now)
    sticks["V"] = now
    if taken:
        sticks["W"] = _folder(at, "z.mkv")
        _choose(r, "W")
        assert r.folder() == at
    _choose(r, "V")
    app._clip_windows.append(N(path=os.path.join(now, "none.mkv")))       # another one is opened: told anew
    RecordingsTab._rec_protect(app)
    assert _tidy(r, how) == ["x.mkv"]
    windows = app._clip_windows = []
    RecordingsTab._rec_protect(app)
    assert _tidy(r, how) == []


# ------------------------------------------------------------------ opening what is being deleted
def _editor_app(tmp_path, monkeypatch, *names):
    """The page with the real recorder; its editors are only noted."""
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_clip, qt_editor
    from test_upload_editor import _App
    app = _App(tmp_path)
    app.opened, app.logs = [], []
    for mod, name in ((qt_clip, "ClipWindow"), (qt_editor, "EditorWindow")):
        monkeypatch.setattr(mod, name, lambda path, *_a, **_k: app.opened.append(path) or N(path=path, info=N(ok=False)))
    app._log = lambda text, *_a: app.logs.append(text)
    _folder(app.folder, *names)
    app.recorder = _recorder(None, farming_days=1)
    app.recorder.cfg = obsrec.Config(on=True, folder=app.folder, farming_days=1)
    return app


def _while_deleting(monkeypatch, name, do):
    """``do()`` between the last question whether ``name`` is in use and its deletion."""
    real = recindex._delete_entry

    def delete(folder, r, *a):
        if r.file == name:
            do()
        return real(folder, r, *a)
    monkeypatch.setattr(recindex, "_delete_entry", delete)


@pytest.mark.parametrize("compact", [True, False])
@pytest.mark.parametrize("late", ["x.mkv", "y.mkv", ""])
def test_a_recording_whose_deletion_has_begun_is_not_opened(tmp_path, monkeypatch, late, compact):
    """``late``: the one that is being deleted; a montage of both is opened then. "" = another one is."""
    app, got = _editor_app(tmp_path, monkeypatch, "x.mkv", "y.mkv", "z.mkv"), []
    x, y = (os.path.join(app.folder, n) for n in ("x.mkv", "y.mkv"))

    def click():
        win = app._clip_window(app.round(), x, others=[y], **({"compact": True} if compact else {}))
        got.append(win)
        app._clip_windows.extend(w for w in [win] if w is not None)
        app._rec_protect()                                    # the next tick
    order = {"x.mkv": 0, "y.mkv": 1, "": 2}[late]
    if order:                                                 # it goes first
        recs = obsrec.load_index(app.folder)
        recs[order].t = 1.0
        obsrec.save_index(app.folder, recs)
    _while_deleting(monkeypatch, late or "z.mkv", click)
    app.recorder._expire_farming(force=True)
    left = [e.file for e in obsrec.load_index(app.folder)]
    if late:
        assert got == [None] and not app.opened and app.logs == ["Datei fehlt: x.mkv"] and left == []
    else:
        assert app.opened == [x] and sorted(left) == ["x.mkv", "y.mkv"] and not app.logs


def test_a_recording_that_could_not_be_deleted_can_be_opened_again(tmp_path, monkeypatch):
    app, got = _editor_app(tmp_path, monkeypatch, "x.mkv"), []
    x = os.path.join(app.folder, "x.mkv")

    def held(*_a):
        got.append(app._clip_window(app.round(), x))
        raise PermissionError(13, "open elsewhere")
    monkeypatch.setattr(fsops, "delete_inside", held)
    app.recorder._expire_farming(force=True)
    assert got == [None] and app._clip_window(app.round(), x) is not None and app.opened == [x]


def test_the_clips_of_the_marks_are_not_begun_from_a_recording_that_is_being_deleted(tmp_path, monkeypatch):
    app = _editor_app(tmp_path, monkeypatch, "x.mkv")
    app._mark_job, app._rec_selected = None, lambda: obsrec.Recording(t=1000.0, file="x.mkv", marks=[3.0])
    app._rec_editable = lambda _r: os.path.join(app.folder, "x.mkv")
    app.rec_marks_btn = N(configure=lambda **_k: pytest.fail("begun"))
    _while_deleting(monkeypatch, "x.mkv", app._rec_marks_clips)
    app.recorder._expire_farming(force=True)
    assert app._mark_job is None and app.logs == ["Datei fehlt: x.mkv"] and obsrec.load_index(app.folder) == []


@pytest.mark.parametrize("what", ["recording", "clip", "library", "montage", "montage file", "beside a recording", "beside a clip"])
def test_nothing_is_shown_when_it_came_too_late(tmp_path, monkeypatch, what):
    app, x = _editor_app(tmp_path, monkeypatch, "x.mkv", "y.mkv"), None
    x, y = (os.path.join(app.folder, n) for n in ("x.mkv", "y.mkv"))
    hidden, host, r = [], N(content=None), obsrec.Recording(t=1000.0, file="x.mkv")
    model = N(pack=lambda **_k: pytest.fail("shown"), pack_forget=lambda: hidden.append(1))
    host.set_content = lambda w: hidden.append(w)
    app.qt, app._hist, app._probe_seq = N(host=lambda _m: host), None, {}
    app._editor_show = lambda *_a: pytest.fail("shown")
    app._rec_editable = app._clip_editable = lambda *_a, **_k: x
    app._clip_source = app._rec_jump_take = lambda _c: r
    app._rec_preview_place = app._clip_preview_place = lambda: (model, {})
    app._recs_as_tiles = app._clips_as_tiles = app._rec_on_display = lambda: False
    app._rec_preview_t, app._clip_preview_key = (r.t, r.file), r.file
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    app.recorder.deleting = lambda _p: True
    if what == "recording":
        app._rec_clip(at=(0, 1, 0), r=r)
    elif what == "clip":
        app._clip_edit(at=(0, 1, 0), c=N(file="x.mkv", kind="clip"))
    elif what == "library":
        app._editor_open(N(path=x, kind="file", marks=[], name="x", round_t=0.0), replacing=N(close=lambda: pytest.fail("closed")))
    elif what == "montage":
        app._montage_new([(x, [], r), (y, [], r)])
    elif what == "montage file":
        monkeypatch.setattr("fogscout.project.montage_sources", lambda _d: [x, y])
        app._montage_open(_file(str(tmp_path / "m.json"), 1, b"1"))
    elif what == "beside a recording":
        app._rec_preview_build(host, r, x, N(ok=True))
    else:
        app._clip_preview_build(host, r, x, N(ok=True))
    assert not app.opened and app.logs == ["Datei fehlt: x.mkv"] and hidden == ([None, 1] if "beside" in what else [])


def test_the_recordings_a_montage_is_still_reading_are_in_use(tmp_path, monkeypatch, sticks):
    """A drive that sleeps takes seconds; the window's own list has them only afterwards."""
    a = _folder(str(tmp_path / "A"), "x.mkv", "y.mkv", "z.mkv")
    sticks["V"], r = a, _recorder(farming_days=1)
    win = N(path=os.path.join(a, "x.mkv"), _pstate="new", info=N(ok=True), status=N(setText=lambda _t: None), ffmpeg="", _items=[{"size": 1}],
            bridge=N(montage=N(emit=lambda *_a: None)))
    monkeypatch.setattr("fogscout.editormontage.clipedit.probe", lambda *_a: N(ok=False))
    monkeypatch.setattr("fogscout.editormontage._identity", lambda *_a: {})
    win.sources, win.wanted = [win.path], []
    MontageMixin._montage_add_many(win, [(os.path.join(a, "y.mkv"), ())])
    _app(r, windows=[win])
    assert _tidy(r, "farming days") == ["x.mkv", "y.mkv"]


# ------------------------------------------------------------------ room that was not made while nothing was known
@pytest.mark.parametrize("letter", ["the same", "another", "another drive's"])
def test_room_not_made_is_made_once_whatever_letter_the_drive_has(tmp_path, monkeypatch, sticks, letter):
    at, now = _folder(str(tmp_path / "E"), "old.mkv", "new.mkv"), str(tmp_path / "G")
    sticks["V"], r = at, _recorder(farming_days=0)
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: N(total=9 ** 12, used=9 ** 12, free=1))
    r.protect(None)
    r._prune(at, obsrec.load_index(at), 0, "new.mkv")
    if letter == "another":
        os.rename(at, now)
        sticks["V"] = now
    elif letter == "another drive's":
        os.rename(at, now)
        sticks.update(V=None, W=_folder(at, "old.mkv", "new.mkv"))
        r.cfg = obsrec.Config(on=True, volume="W", rel="DBD")
    r.protect(())
    r._make_room()
    folder = now if letter == "another" else at
    left = ["old.mkv", "new.mkv"] if letter == "another drive's" else ["new.mkv"]
    assert [e.file for e in obsrec.load_index(folder)] == left
    if letter == "another drive's":                           # its own drive is back
        sticks["V"] = now
        _choose(r, "V")
        r._make_room()
        assert [e.file for e in obsrec.load_index(now)] == ["new.mkv"]
    assert not r._no_room


# ------------------------------------------------------------------ an entry that waited, and another file under its name
@pytest.mark.parametrize("why", ["not looked at", "another file"])
@pytest.mark.parametrize("whose", ["an older one", "its own"])
def test_an_entry_is_no_reason_to_delete_a_video_that_took_its_name(tmp_path, sticks, why, whose):
    at = str(tmp_path / "E")
    path = _file(os.path.join(at, "a.mkv"))
    sticks["V"], r = at, _recorder()
    key = filekey.of(at, "a.mkv", filekey.place_at(at))
    if why == "another file":
        _file(path, 7)
    else:
        key = filekey.FileKey(key.place, "a.mkv", filekey.NOT_SEEN)
    old = 1.0 if whose == "an older one" else 5.0
    obsrec.save_index(at, [obsrec.Recording(t=old, file="a.mkv", label="Haddonfield", extra={"tracks": 31, "sources": ["dbd"]})])
    r._entry_later(key, obsrec.Recording(t=5.0, file="a.mkv", label="Haddonfield"))
    _work(r)
    [e] = obsrec.load_index(at)
    assert (e.t, e.label) == (old, "Haddonfield") and obsrec.adopted(e) and "tracks" not in e.extra and not r._late
    obsrec.prune(at, [e], limit=1, reserve=0, free=10 ** 9)
    assert os.path.exists(path)


@pytest.mark.parametrize("where", ["another drive", "in the network"])
def test_inputs_are_only_written_where_the_round_is(tmp_path, sticks, where):
    """Its folder was known by the path only, and its video could not be looked at."""
    at, r = str(tmp_path / "E"), _recorder()
    r.cfg = obsrec.Config(on=True, folder=at)
    _file(os.path.join(at, "a.mkv"))
    key = filekey.FileKey(filekey.place_at(at), "a.mkv", filekey.NOT_SEEN)
    r._entry_later(key, obsrec.Recording(t=5.0, file="a.mkv", label="Ormond"), beside={"inputs": [(1.0, 5)]})
    if where == "another drive":
        os.rename(at, str(tmp_path / "G"))
        _file(os.path.join(at, "a.mkv"))
        sticks["W"] = at
    _work(r)
    there = [n for n in os.listdir(at) if n.endswith(inputs.INPUTS_SUFFIX)]
    assert bool(there) is (where == "in the network") and not r._late
    [e] = obsrec.load_index(at)
    assert [e.inputs] == (there or [""]) and obsrec.adopted(e)


# ------------------------------------------------------------------ cleaning up that had to stop between a video and what is beside it
@pytest.mark.parametrize("why", ["for a moment", "drive away"])
@pytest.mark.parametrize("how", ["farming days", "room"])
def test_what_was_left_beside_a_deleted_video_goes_the_next_time(tmp_path, monkeypatch, sticks, how, why):
    beside = ["x.mkv" + inputs.INPUTS_SUFFIX, "x.mkv" + obsrec.EVENTS_SUFFIX]
    at, now = _folder(str(tmp_path / "E"), "x.mkv", inputs=beside[0], events=beside[1]), str(tmp_path / "G")
    for n in beside:
        _file(os.path.join(at, n))
    sticks["V"], r, delete, broken = at, _recorder(farming_days=1), fsops.delete_inside, []

    def deleting(folder, path):
        delete(folder, path)
        if path.endswith(".mkv") and not broken:
            broken.append(1)
            sticks["V"] = None
    monkeypatch.setattr(fsops, "delete_inside", deleting)

    def tidy(folder):
        if how == "farming days":
            r._expire_farming(force=True)
        else:
            recs = obsrec.load_index(folder)
            left, _deleted = r._prune(folder, recs, 1, "new.mkv", "v|dbd")
            obsrec.save_index(folder, left)
    tidy(at)
    assert sorted(os.listdir(at)) == sorted([obsrec.INDEX, *beside]) and [e.file for e in obsrec.load_index(at)] == ["x.mkv"]
    if why == "drive away":
        os.rename(at, now)
        at = now
    sticks["V"], r._folder_hit = at, None
    tidy(at)
    assert os.listdir(at) == [obsrec.INDEX] and obsrec.load_index(at) == [] and not r._half


def test_a_video_that_is_there_again_keeps_what_is_beside_it(tmp_path, sticks):
    name = "x.mkv" + inputs.INPUTS_SUFFIX
    at = _folder(str(tmp_path / "E"), "x.mkv", inputs=name)
    _file(os.path.join(at, name))
    sticks["V"], r = at, _recorder(farming_days=9 ** 9)
    r._half = {(filekey.place_at(at), "x.mkv")}
    r._expire_farming(force=True)
    assert os.path.exists(os.path.join(at, name)) and len(obsrec.load_index(at)) == 1 and not r._half
