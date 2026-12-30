"""FSC-0073: the queue of the YouTube upload, the links in the indexes and cleaning up beside them, when a drive drops out or
gets another letter, a file is replaced, or the program ended in between. Google is the fake one, no thread runs."""
import http.client
import json
import os
import shutil
import threading
import time
import types

import pytest

from fogscout import filekey, fsops, obsrec, recindex, ytupload as yt
from fogscout.app_recordings import RecordingsTab
import test_upload_queue
from test_upload_queue import (REL, Desk, _app, _clip_entry, _copies, _entry_again, _linking, _links, _measures, _videos, _write,
                               _yt_of)

fake, small = test_upload_queue.fake, test_upload_queue.small
OLD = time.time() - 30 * 86400
born = pytest.mark.skipif(not hasattr(os.stat(__file__), "st_birthtime_ns"), reason="this system does not say when a file was made")


@pytest.fixture
def drive(monkeypatch):
    """``drive.off``: folders of a drive that does not answer – listing and opening fails, and nothing is there."""
    d = types.SimpleNamespace(off=set())

    def gone(path):
        full = os.path.normcase(os.path.abspath(str(path)))
        return any(full.startswith(os.path.normcase(os.path.abspath(f))) for f in d.off)
    for mod, name, answer in ((os.path, "exists", False), (os.path, "isfile", False), (os.path, "isdir", False),
                              (os, "scandir", None), (os, "stat", None), (os.path, "getsize", None), (os, "listdir", None)):
        real = getattr(mod, name)

        def look(path=".", *a, _real=real, _answer=answer, **k):
            if d.off and not isinstance(path, int) and gone(path):
                if _answer is None:
                    raise FileNotFoundError(3, "the drive is away")
                return _answer
            return _real(path, *a, **k)
        monkeypatch.setattr(mod, name, look)
    return d


def _key(path):
    """The key of the clip ``path`` as the thread that wrote it makes it."""
    return filekey.of_clip(path, filekey.clip_place(path))


def _lock_index(monkeypatch, name="save_clips"):
    """Writing that index fails while ``on[0]``."""
    on, real = [True], getattr(obsrec, name)

    def save(*a):
        if on[0]:
            raise PermissionError(13, "locked")
        return real(*a)
    monkeypatch.setattr(obsrec, name, save)
    return on


# ------------------------------------------------------------------ cleaning up
def _expired(d, *names):
    """The app with the real recorder, whose farming days are over for the recordings ``names``."""
    app = _linking(d)
    app._clip_windows, app._yt_asked = [], set()
    app._rec_protect = types.MethodType(RecordingsTab._rec_protect, app)
    app.recorder.cfg = obsrec.Config(on=True, folder=d.folder, farming_days=7)
    app.recorder._look_at_space = lambda **_k: None
    os.makedirs(d.folder, exist_ok=True)
    for n in names:
        with open(os.path.join(d.folder, n), "wb") as fh:
            fh.write(b"\0" * 100)
    obsrec.save_index(d.folder, [obsrec.Recording(t=OLD + i, file=n, farming=True) for i, n in enumerate(names)])
    return app


def _entries(d):
    return [r.file for r in obsrec.load_index(d.folder)]


@pytest.mark.parametrize("fails", [False, True])
def test_a_recording_whose_deletion_has_begun_is_not_queued(tmp_path, monkeypatch, fails):
    d = Desk(tmp_path)
    app = _expired(d, "a.mkv", "b.mkv")
    real, said = recindex._delete_entry, []

    def delete(folder, r, *a):                                # the click comes between the last question and the deletion
        if r.file == "a.mkv":
            said.append(app._yt_enqueue("round", "a.mkv", "", "", "", 0.0))
        return False if fails else real(folder, r, *a)
    monkeypatch.setattr(recindex, "_delete_entry", delete)
    app.recorder._expire_farming(force=True)
    assert said == [False] and not d.up.jobs and not app._yt_queued and "a.mkv" in app.informed[0]
    assert _entries(d) == (["a.mkv", "b.mkv"] if fails else [])
    if fails:                                                 # over: from now on it can be queued again
        assert app._yt_enqueue("round", "a.mkv", "", "", "", 0.0) and [j.rel for j in d.up.jobs] == ["a.mkv"]


def test_a_recording_queued_while_another_one_is_deleted_stays(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    app = _expired(d, "a.mkv", "b.mkv")
    real, said = recindex._delete_entry, []

    def delete(folder, r, *a):
        said.append(app._yt_enqueue("round", "b.mkv", "", "", "", 0.0))
        return real(folder, r, *a)
    monkeypatch.setattr(recindex, "_delete_entry", delete)
    app.recorder._expire_farming(force=True)
    assert said == [True] and _entries(d) == ["b.mkv"] and os.listdir(d.folder).count("b.mkv") == 1


@pytest.mark.parametrize("protect", [(), ("a.mkv",)])
def test_a_drive_that_is_away_for_a_moment_keeps_the_entries(tmp_path, drive, protect):
    d = Desk(tmp_path)
    _expired(d, "a.mkv", "b.mkv")
    recs = obsrec.load_index(d.folder)
    drive.off.add(d.folder)
    left, deleted = recindex.prune(d.folder, recs, limit=1, reserve=0, free=10 ** 9, protect=protect)
    assert [r.file for r in left] == ["a.mkv", "b.mkv"] and not deleted
    drive.off.clear()
    os.remove(os.path.join(d.folder, "b.mkv"))                # control: really gone
    left, deleted = recindex.prune(d.folder, recs, limit=0, reserve=0, free=10 ** 9, protect=protect)
    assert [r.file for r in left] == ["a.mkv"] and not deleted


def test_a_file_in_use_that_is_not_seen_keeps_its_entry(tmp_path):
    d = Desk(tmp_path)
    _expired(d, "a.mkv", "b.mkv")
    recs = obsrec.load_index(d.folder)
    for n in ("a.mkv", "b.mkv"):
        os.remove(os.path.join(d.folder, n))
    left, _deleted = recindex.prune(d.folder, recs, limit=1, reserve=0, free=10 ** 9, protect=("a.mkv",))
    assert [r.file for r in left] == ["a.mkv"]


@pytest.mark.parametrize("how", ["prune", "prune_farming"])
def test_a_drive_that_goes_while_it_is_deleted_from_keeps_the_entry(tmp_path, monkeypatch, drive, how):
    d = Desk(tmp_path)
    _expired(d, "a.mkv")

    def delete(_folder, _path):
        drive.off.add(d.folder)
        raise FileNotFoundError(3, "the drive is away")
    monkeypatch.setattr(recindex.fsops, "delete_inside", delete)
    recs = obsrec.load_index(d.folder)
    left, deleted = recindex.prune(d.folder, recs, limit=1, reserve=0, free=10 ** 9) if how == "prune" else \
        recindex.prune_farming(d.folder, recs, 7)
    assert [r.file for r in left] == ["a.mkv"] and not deleted


# ------------------------------------------------------------------ what waits for an index
def test_of_two_links_for_a_file_the_newer_one_stays(small, tmp_path, monkeypatch):
    d = Desk(tmp_path)
    d.job()
    _clip_entry(d)
    app, on = _linking(d), _lock_index(monkeypatch)
    app.recorder.set_link("clip", REL, "first")
    app.pump()
    on[0] = False
    app.recorder.set_link("clip", REL, "second")              # written at once, the first one still waits
    app.pump()
    app.pump()
    assert _yt_of(d) == "second" and not app.recorder._late


@pytest.mark.parametrize("known", [False, True])
def test_a_clip_saved_while_the_drive_is_away_gets_its_entry_later(tmp_path, drive, known):
    """``known``: the folder was found, and does not answer; else it was not found."""
    d = Desk(tmp_path)
    d.job()
    app, key = _linking(d), _key(os.path.join(d.folder, REL))
    drive.off.add(d.folder)
    app.away = not known
    app.recorder.add_clip(key, kind="clip", label="Coal Tower", seconds=12.0, mix=True)
    app.pump()
    app.recorder.set_link("clip", REL, "vid")                 # uploaded meanwhile: waits for the entry
    app.pump()
    drive.off.clear()
    app.away = False
    app.pump()
    app.pump()
    [c] = obsrec.load_clips(obsrec.clips_dir(d.folder))
    assert (c.file, c.kind, c.label, c.seconds, c.mix, c.yt) == ("a.mp4", "clip", "Coal Tower", 12.0, True, "vid")
    assert abs(c.t - time.time()) < 60 and not app.recorder._late
    app.recorder.add_clip(_key(os.path.join(d.folder, "Clips", "none.mp4")))                    # control: not there, and the drive answers
    app.pump()
    assert not app.recorder._late and len(obsrec.load_clips(obsrec.clips_dir(d.folder))) == 1


def test_without_a_folder_chosen_no_clip_waits(tmp_path):
    """It is in the Clips folder beside its recording, and so is its entry."""
    d = Desk(tmp_path)
    d.job()
    r = obsrec.Recorder(lambda *_a, **_k: None)
    r.cfg = obsrec.Config(on=True)
    r._add_clip({}, _key(os.path.join(d.folder, REL)))
    assert not r._late and [c.file for c in obsrec.load_clips(obsrec.clips_dir(d.folder))] == ["a.mp4"]


@pytest.mark.parametrize("what", ["link", "clip", "round"])
def test_what_waits_for_an_index_follows_the_drive_to_its_new_letter(tmp_path, monkeypatch, what):
    d, new = Desk(tmp_path), str(tmp_path / "other letter")
    d.job()
    d.job("r.mkv")
    if what != "clip":
        _clip_entry(d)
    r = obsrec.Recorder(lambda *_a, **_k: None)
    r.cfg, r._look_at_space = obsrec.Config(on=True, volume="Stick", rel="DBD"), lambda **_k: None
    monkeypatch.setattr(obsrec, "find_folder", lambda *_a: next((f for f in (d.folder, new) if os.path.isdir(f)), None))
    monkeypatch.setattr(filekey, "volume_of", lambda _path: ("Stick", "DBD"))
    on = _lock_index(monkeypatch, "save_index" if what == "round" else "save_clips")
    if what == "link":
        r._set_link("clip", REL, "vid")
    elif what == "clip":
        r._add_clip({}, _key(os.path.join(d.folder, REL)))
    else:
        r._entry_later(filekey.of(d.folder, "r.mkv", filekey.place_at(d.folder)), obsrec.Recording(t=5.0, file="r.mkv"))
    assert len(r._late) == 1
    os.rename(d.folder, new)
    on[0] = False
    r._late_steps(force=True)
    clips = obsrec.load_clips(obsrec.clips_dir(new))
    assert not r._late and not os.path.exists(d.folder)
    if what == "round":
        assert [x.file for x in obsrec.load_index(new)] == ["r.mkv"]
    else:
        assert [(c.file, c.yt) for c in clips] == [("a.mp4", "vid" if what == "link" else "")]


# ------------------------------------------------------------------ one upload of a file at a time
def test_a_file_whose_last_bytes_are_out_is_not_queued_beside_it(small, tmp_path, monkeypatch):
    """Taken out of the queue while Google's answer is due, and queued again before it came."""
    d = Desk(tmp_path)
    d.index("clip", "a.mp4")
    app, said, real = _linking(d), [], yt.send_chunk

    def send(access, session, path, start, size, **k):
        if start + yt.CHUNK >= size and not said:
            app._yt_queued = {REL}
            app._yt_dequeue(REL)
            said.append(app._yt_enqueue("clip", REL, "", "", "", 0.0))
        return real(access, session, path, start, size, **{**k, "stop": lambda: False})      # it is out already
    monkeypatch.setattr(yt, "send_chunk", send)
    d.up.add(d.job())
    d.run()
    assert said == [False] and _videos(small) == 1 and not d.up.jobs and "vielleicht schon oben" in app.logs[-1]


def test_a_file_whose_link_waits_for_the_index_is_not_queued(small, tmp_path):
    d = Desk(tmp_path)
    d.index("clip", "a.mp4")
    app = _linking(d)
    d.up.add(d.job())
    d.run()
    app._yt_asked = {REL}
    assert app._yt_enqueue("clip", REL, "", "", "", 0.0) is False and not d.up.jobs and "schon oben" in app.informed[0]
    app.pump()
    assert _yt_of(d) == "vids1" and app._yt_enqueue("clip", REL, "", "", "", 0.0) is True         # asked for once more


# ------------------------------------------------------------------ a link belongs to one file in one folder
def _moved_to(d, folder):
    """The user chose another recordings folder."""
    d.folder = folder
    d.up.set_state(False, obsrec.SOURCES, folder)
    d.drain()


@pytest.mark.parametrize("restart", [False, True])
@pytest.mark.parametrize("there", ["another file", "a copy", "a copy, and the first folder is gone"])
def test_a_link_goes_only_into_the_entry_of_its_own_file(small, tmp_path, monkeypatch, there, restart):
    """Another folder is chosen while the link waits, and ``there`` has its name in it. A copy gets it only when the file it
    was uploaded from is not to be found."""
    same = there != "another file"
    d = Desk(tmp_path)
    d.up.add(d.job())
    d.run()                                                   # up; the program did not come to writing the link
    _clip_entry(d)
    first, other = d.folder, str(tmp_path / "other")
    os.makedirs(obsrec.clips_dir(other))
    if same:
        shutil.copy2(os.path.join(first, REL), os.path.join(other, REL))
    else:
        with open(os.path.join(other, REL), "wb") as fh:
            fh.write(b"another one")
    if "gone" in there:
        os.rename(first, first + " away")
        same = "gone"
    if restart:
        d = Desk(tmp_path, start=False)
        d.up.configure(True, "", "", "private", "", one_sound=False, sources=obsrec.SOURCES)
    d.events.clear()
    d.folder = other
    _clip_entry(d)
    app = _linking(d)
    _moved_to(d, other)
    app.pump()
    assert _yt_of(d) == ("vids1" if same == "gone" else "") and not app.recorder._late
    assert not any("hochgeladen" in t for t in app.logs)      # it came up earlier, not now
    assert _links(d) == ([] if same == "gone" else [(REL, "clip", "vids1")])
    assert not d.up.linking(REL)                              # another file can go up
    assert d.up.twin(REL, yt.identity(os.stat(os.path.join(other, REL)))) is (same is True)       # a copy cannot, unasked
    if same == "gone":
        os.rename(first + " away", first)
    _moved_to(d, first)
    app.pump()
    assert _yt_of(d) == ("" if same == "gone" else "vids1") and _links(d) == []


def test_a_link_that_waited_without_a_folder_is_not_written_into_the_next_one(small, tmp_path):
    d = Desk(tmp_path)
    d.up.add(d.job())
    d.run()
    _clip_entry(d)
    app, other = _linking(d), str(tmp_path / "other")
    app.away = True
    app.pump()
    assert app.recorder._late
    first, d.folder = d.folder, other
    os.makedirs(obsrec.clips_dir(other))
    with open(os.path.join(other, REL), "wb") as fh:
        fh.write(b"another one")
    _clip_entry(d)
    app.away, app.recorder.cfg = False, obsrec.Config(on=True, folder=other)
    _moved_to(d, other)
    app.pump()
    assert _yt_of(d) == "" and _links(d) == []                # … but into the one it waited for
    d.folder = first
    assert _yt_of(d) == "vids1"


# ------------------------------------------------------------------ the file that was meant
def _put_in_its_place(path):
    """Another file of the same size and time under the same name."""
    st = os.stat(path)
    time.sleep(0.05)                 # made in the same tick of the clock, both would say the same time
    with open(path + ".new", "wb") as fh:
        fh.write(b"y" * st.st_size)
    os.utime(path + ".new", ns=(st.st_atime_ns, st.st_mtime_ns))
    os.replace(path + ".new", path)
    now = os.stat(path)
    assert (now.st_size, now.st_mtime_ns) == (st.st_size, st.st_mtime_ns)


@born
def test_another_file_of_the_same_size_and_time_does_not_go_up(small, tmp_path):
    d = Desk(tmp_path)
    d.up.add(d.job())
    _put_in_its_place(os.path.join(d.folder, REL))
    d.run()
    assert small.inserts == 0 and d.told("failed")


@born
@pytest.mark.parametrize("kind", ["clip", "round"])
def test_the_yes_is_not_for_another_file_of_the_same_size_and_time(tmp_path, kind):
    d = Desk(tmp_path)
    app, rel, click = _entry_again(d, kind)
    d.job(rel)
    click()
    _put_in_its_place(os.path.join(d.folder, rel))
    app._qt_answer(True)
    assert not d.up.jobs and "inzwischen eine andere" in app.informed[0]


def test_a_file_queued_by_an_older_version_is_still_known(small, tmp_path):
    d = Desk(tmp_path)
    st = os.stat(os.path.join(d.folder, d.job().rel))
    d.up.add(d.job(ident=f"{st.st_size}-{st.st_mtime_ns}"))
    d.up.add(d.job("Clips/b.mp4", ident=f"{st.st_size}-{st.st_mtime_ns + 1}"))
    d.run()
    assert [x["rel"] for x in d.told("done")] == [REL] and [x["rel"] for x in d.told("failed")] == ["Clips/b.mp4"]
    assert fsops.same_file("1-2-3", "1-2-3") and not fsops.same_file("1-2-3", "1-2") and not fsops.same_file("1-2", "1-23-4")
    assert not fsops.same_file("", "1-2-3")


@pytest.mark.parametrize("kind", ["clip", "round"])
@pytest.mark.parametrize("when", ["asking", "answering"])
def test_a_file_that_cannot_be_opened_is_not_queued_again(tmp_path, monkeypatch, kind, when):
    d = Desk(tmp_path)
    app, rel, click = _entry_again(d, kind)
    d.job(rel)
    real, locked = fsops.open_inside, [when == "asking"]

    def look(*a):
        if locked[0]:
            raise PermissionError(13, "locked")
        return real(*a)
    monkeypatch.setattr(yt.fsops, "open_inside", look)
    app._qt_question = None
    click()
    if when == "answering":
        locked[0] = True
        app._qt_answer(True)
    else:
        assert app._qt_question is None
    assert not d.up.jobs and len(app.informed) == 1 and "nicht lesbar" in app.informed[0]


def test_the_answer_queues_the_very_file_through_the_real_way(small, tmp_path):
    d = Desk(tmp_path)
    app, rel, click = _entry_again(d, "clip")
    ident = d.job().ident
    click()
    app._qt_answer(True)
    assert [(j.rel, j.ident) for j in d.up.jobs] == [(REL, ident)]
    d.run()
    assert _videos(small) == 1


# ------------------------------------------------------------------ what the queue's file says of a sound
def _sounds(monkeypatch):
    """The sound each copy is made of."""
    _copies(monkeypatch)
    made, write = [], yt.write_copy

    def copy(src, dst, sound, *a, **k):
        made.append(sound)
        return write(src, dst, sound, *a, **k)
    monkeypatch.setattr(yt, "write_copy", copy)
    return made


def _stored(tmp_path, rel, **row):
    d = Desk(tmp_path, start=False)
    _write(tmp_path, {"rel": rel, "title": "T", "ident": d.job(rel).ident, "look": False, **row},
           sound={"one_sound": True, "sources": ["dbd"]})
    return d


def test_the_sound_of_a_stored_round_is_the_one_of_its_entry(small, tmp_path, monkeypatch):
    made = _sounds(monkeypatch)
    _stored(tmp_path, "r.mkv", kind="clip", mix=True).index("round", "r.mkv", extra={"tracks": 0b11111})
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    d.run()
    assert _videos(small) == 1 and made == [obsrec.one_sound("round", 5, ("dbd",), 0b11111)] != [("", "0:a:0")]


@pytest.mark.parametrize("kind, rel, row, entry", [
    ("round", "r.mkv", {"tracks": 0b11111}, {}),              # the entry does not say what is on the tracks
    ("round", "r.mkv", {"tracks": 0b11111}, None),            # no entry
    ("clip", REL, {"mix": True}, {"mix": False}),
    ("clip", REL, {"mix": True}, None)])
def test_a_stored_upload_whose_entry_proves_no_sound_stays(small, tmp_path, monkeypatch, kind, rel, row, entry):
    made = _sounds(monkeypatch)
    d = _stored(tmp_path, rel, kind=kind, **row)
    d.index(kind, os.path.basename(rel) if entry is not None else "other" + os.path.splitext(rel)[1], **(entry or {}))
    d = Desk(tmp_path, one_sound=True, sources=("dbd",))
    d.run()
    assert small.inserts == 0 and not made and [x["rel"] for x in d.told("failed")] == [rel]


# ------------------------------------------------------------------ how long a clip may be
def _index_lines(d, *lines):
    with open(os.path.join(obsrec.clips_dir(d.folder), obsrec.CLIPS_INDEX), "w", encoding="utf-8") as fh:
        fh.write("".join(json.dumps(x) + "\n" for x in lines))


@pytest.mark.parametrize("rewritten", [False, True])
@pytest.mark.parametrize("lines", [
    [{"seconds": 15.0}], [{"kind": 5, "seconds": 15.0}], [{"kind": None}],
    [{"kind": "clip", "seconds": 120.0}, {"kind": "instant", "seconds": 15.0}],
    [{"kind": "instant", "seconds": 120.0}, {"kind": "instant", "seconds": 15.0}]])
def test_a_clip_is_taken_for_an_editors_only_when_every_entry_says_so(small, tmp_path, monkeypatch, lines, rewritten):
    _measures(monkeypatch, 120.0)
    d = Desk(tmp_path)
    d.up.add(d.job(kind="clip", look=True))
    _index_lines(d, *({"file": "a.mp4", "t": 1.0, **x} for x in lines))
    if rewritten:                                             # by another change of the index
        cdir = obsrec.clips_dir(d.folder)
        obsrec.save_clips(cdir, obsrec.load_clips(cdir, strict=True))
    d.run()
    assert small.inserts == 0 and "nicht geschnitten" in d.told("failed")[0]["why"]


# ------------------------------------------------------------------ the queue's file
def test_of_two_rows_the_one_whose_end_went_out_counts(tmp_path):
    session = {"rel": REL, "ident": "1-1", "session": "https://www.googleapis.com/upload/youtube/v3/videos?upload_id=x"}
    ended = {"rel": REL, "ident": "1-1", "ended": True}
    for rows in ([session, ended], [ended, session]):
        assert [j.ended for j in yt._once(yt.Job.from_dict(r) for r in rows)] == [True]


def test_the_end_waits_for_a_write_that_is_under_way(tmp_path, monkeypatch):
    """Nothing is known to be unsaved: the first write of the change is just being done."""
    d = Desk(tmp_path)
    monkeypatch.setattr(yt, "FLUSH_LOCK_S", 0.05)
    held, free = threading.Event(), threading.Event()

    def writing():
        with d.up._lock:
            held.set()
            free.wait(20)
            d.up.unsaved = "PermissionError"
    t = threading.Thread(target=writing, daemon=True)
    t.start()
    held.wait(20)
    assert not d.up.unsaved and d.up.flush() is False
    monkeypatch.setattr(yt, "FLUSH_LOCK_S", 20.0)
    done = []
    end = threading.Thread(target=lambda: done.append(d.up.flush()), daemon=True)
    end.start()
    free.set()
    end.join(20)
    assert done == [True] and not d.up.unsaved                # what failed meanwhile was written once more


def test_an_upload_counts_for_the_day_it_goes_out_however_long_the_write_took(tmp_path, monkeypatch):
    noon = 1_800_000_000.0
    clock, steps = [noon], [86400.0, 86400.0, 86400.0]
    d = Desk(tmp_path)
    monkeypatch.setattr(yt, "time", types.SimpleNamespace(**{k: getattr(time, k) for k in ("strftime", "gmtime", "localtime")},
                                                         time=lambda: clock[0]))
    write = fsops.write_atomic

    def slow(path, data):
        write(path, data)
        clock[0] += steps.pop() if steps else 0.0
    monkeypatch.setattr(yt.fsops, "write_atomic", slow)
    d.up._count(1)
    assert d.up.quota.day == yt.quota_day(clock[0]) == yt.quota_day(noon + 3 * 86400) and d.up.quota.uploads == 1


def test_with_the_days_units_used_up_no_playlists_are_asked_for(small, tmp_path, monkeypatch):
    small.scope = f"{yt.SCOPE} {yt.SCOPE_MANAGE}"
    d, pages = Desk(tmp_path, playlist=True), []
    real = yt._call

    def call(url, *a, **k):
        if not url.startswith(yt.ENDPOINTS["playlists"]):
            return real(url, *a, **k)
        pages.append(url)
        if len(pages) == 2:
            raise yt.YouTubeError("quotaExceeded (HTTP 403)", "quota", "quotaExceeded")
        return 200, {}, json.dumps({"items": [{"id": f"P{len(pages)}"}], "nextPageToken": "x"}).encode()
    monkeypatch.setattr(yt, "_call", call)
    d.up.list_playlists()
    d.drain()
    used = d.up.quota.used
    d.up.list_playlists()
    d.drain()
    assert len(pages) == 2 and d.up.quota.used == used
    assert d.told("playlists")[-1] == {"ok": False, "why": "Tageskontingent aufgebraucht", "items": []}


# ------------------------------------------------------------------ words that are not the program's
WORDS = "words of somebody else"


@pytest.mark.parametrize("body", [
    {"error": {"message": WORDS, "errors": [{"reason": WORDS}]}}, {"error": {"message": WORDS}},
    {"error": WORDS, "error_description": WORDS}, {"error": "invalid_grant", "error_description": WORDS}])
def test_an_error_of_google_is_told_by_its_known_reason_or_its_number(body):
    e = yt._error(400, json.dumps(body).encode())
    assert WORDS not in str(e) + e.reason and "HTTP 400" in str(e)


@pytest.mark.parametrize("error, told", [
    (http.client.BadStatusLine(WORDS), "BadStatusLine"), (ValueError(WORDS), "ValueError"),
    (yt.urllib.error.URLError(WORDS), "URLError"), (yt.urllib.error.URLError(ConnectionRefusedError(10061, "refused")), "refused")])
def test_a_broken_connection_is_told_by_its_kind(monkeypatch, error, told):
    def fail(*_a, **_k):
        raise error
    monkeypatch.setattr(yt, "OPENER", types.SimpleNamespace(open=fail))
    with pytest.raises(yt.YouTubeError) as e:
        yt._call("https://www.googleapis.com/x")
    assert e.value.kind == "net" and told in str(e.value) and WORDS not in str(e.value)


@pytest.mark.parametrize("error, told", [(WORDS, "?"), ("access_denied", "access_denied")])
def test_a_refused_login_is_told_by_its_known_reason(tmp_path, error, told):
    d = Desk(tmp_path)
    d.up._login = types.SimpleNamespace(done=lambda: True, error=error, code=None, stop=lambda: None)
    d.up._finish_login()
    assert WORDS not in d.up.status and f"({told})" in d.up.status


def test_an_unexpected_error_is_told_by_its_kind(tmp_path, monkeypatch):
    d = Desk(tmp_path)

    def tick():
        d.up._leaving = True
        d.up.quit()
        raise RuntimeError(WORDS)
    monkeypatch.setattr(d.up, "_tick", tick)
    d.up.run()
    said = [t for t, _ok in d.told("status")]
    assert any("RuntimeError" in t for t in said) and not any(WORDS in t for t in said)


# ------------------------------------------------------------------ the list of the clips
def test_a_clip_listed_while_its_index_was_locked_is_not_offered_for_upload(tmp_path, monkeypatch):
    d = Desk(tmp_path)
    name = "2026-10-17 21-40 Coal Tower (Sofort-Clip).mp4"
    d.job("Clips/" + name)
    cdir = obsrec.clips_dir(d.folder)
    obsrec.save_clips(cdir, [obsrec.Clip(file=name, t=1.0, yt="vid", kind="instant")])
    app = _app(d)
    app._yt_ready = lambda: True

    def offered():
        [c] = obsrec.list_clips(cdir, [])
        return c.yt, [RecordingsTab._clip_uploadable(app, c, again) for again in (False, True)]
    with monkeypatch.context() as m:
        m.setattr(recindex, "_open_index", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
        assert offered() == ("", [False, False])
    assert offered() == ("vid", [False, True])
    obsrec.save_clips(cdir, [])                               # control: an index that says nothing of it
    assert offered() == ("", [True, False])
    obsrec.save_clips(cdir, obsrec.list_clips(cdir, []))
    assert "unread" not in open(os.path.join(cdir, obsrec.CLIPS_INDEX), encoding="utf-8").read()
