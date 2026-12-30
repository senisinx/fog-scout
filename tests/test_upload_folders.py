"""FSC-0087: an upload and the link of its video belong to one file in one recordings folder, whichever is chosen. Google is the
fake one of test_ytupload, nothing is ever sent; no thread runs, the steps are driven by hand."""
import json
import os
import random
import shutil
import time
import types

import pytest

from fogscout import filekey, fsops, obsrec, tooltip, ytupload as yt
from fogscout import uimodel as ui
import test_upload_drives
from test_upload_drives import _at, _cfg, _clips, _desk, _file, _ticking
from test_upload_queue import REL, Crash, _clip_entry, _kept, _links, _until_step, _videos

fake, small, sticks = test_upload_drives.fake, test_upload_drives.small, test_upload_drives.sticks
THEN = 1_700_000_000 * 10 ** 9                                # when the files of the stored queues were written


@pytest.fixture
def two(tmp_path):
    """Two recordings folders, each with a clip of the same name and its entry."""
    folders = [str(tmp_path / name) for name in "AB"]
    for i, folder in enumerate(folders):
        _file(os.path.join(folder, REL), 600 + i)
        _clip_entry(_at(folder), kind="clip")
    return folders


def _yt_in(folder):
    return _clips(folder)["a.mp4"].yt


def _app_on(tmp_path, folder, cfg=None):
    d = _desk(tmp_path, folder)
    d.up._choose = lambda *_a: None                           # the choice of the sound is another matter
    return d, _ticking(d, cfg or _cfg(False, folder, ""))


def _queue(app):
    """By hand, with the tables up to date: nothing of the folder of now waits under that name."""
    app._yt_queued = {r["rel"] for r in app.youtube.rows() if filekey.maybe_same(r.get("folder", ""), app.recorder.place)}
    return app._yt_enqueue("clip", REL, "", "", "", 0.0)


# ------------------------------------------------------------------ another recordings folder is chosen
def test_uploads_wait_until_their_folder_is_chosen_again(small, tmp_path, two):
    a, b = two
    d, app = _app_on(tmp_path, a)
    assert _queue(app)
    app.choose(_cfg(False, b, ""))
    app.pump()
    d.tick(3)
    assert small.inserts == 0 and d.stored() == [REL] and not d.told("failed")
    assert "1 warten, bis ihr Aufnahmeordner wieder gewählt ist" in d.up.status
    assert REL not in app._yt_queued and _queue(app)          # the other folder's clip of that name goes up meanwhile
    d.tick(5)
    app.pump()
    assert (_yt_in(a), _yt_in(b), small.inserts) == ("", "vids1", 1)
    assert [j.folder for j in d.up.jobs] == [filekey.place_of("", "", a)]
    assert small.sessions["s1"]["size"] == 601
    app.choose(_cfg(False, a, ""))
    app.pump()
    assert REL in app._yt_queued
    d.run()
    assert "warten, bis" not in d.up.status
    app.pump()
    assert (_yt_in(a), _yt_in(b), small.inserts) == ("vids2", "vids1", 2) and not d.up.jobs and _links(d) == []


def test_nothing_is_queued_when_the_folder_changes_at_that_moment(tmp_path, two):
    """The file looked at would be of one folder, the upload of the other."""
    a, b = two
    d, app = _app_on(tmp_path, a)
    look = app._yt_ident
    app._yt_ident = lambda *args: (look(*args), app.choose(_cfg(False, b, "")))[0]
    assert not _queue(app) and not d.up.jobs and d.up.cmds.empty() and REL not in app._yt_queued
    del app._yt_ident
    assert _queue(app) and [j.folder for j in d.up.jobs] == [filekey.place_of("", "", b)]


def test_an_upload_begun_in_one_folder_goes_on_when_that_is_chosen_again(small, tmp_path, two):
    a, b = two
    d, app = _app_on(tmp_path, a)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    real, yt.TICK_BUDGET_S = yt.TICK_BUDGET_S, 0.0            # one chunk a tick
    try:
        d.tick()
        assert d.up.jobs[0].session and 0 < len(small.sessions["s1"]["data"]) < 600
        app.choose(_cfg(False, b, ""))
        d.tick(3)
        assert 0 < len(small.sessions["s1"]["data"]) < 600 and not d.told("failed")
        app.choose(_cfg(False, a, ""))
        d.run()
    finally:
        yt.TICK_BUDGET_S = real
    app.pump()
    assert small.inserts == 1 and _yt_in(a) == "vids1" and _yt_in(b) == ""


def test_what_may_be_up_is_asked_about_whatever_folder_is_chosen(small, tmp_path, two):
    """The last bytes went out, the program ended before the answer: another folder does not keep Google from being asked."""
    a, b = two
    d, app = _app_on(tmp_path, a)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    d.run()
    row = {**_job_row("", ident=yt.identity(os.stat(os.path.join(a, REL)))), "folder": filekey.place_of("", "", a), "ended": True,
           "size": 600, "session": small.base + "/upload/youtube/v3/videos?uploadType=resumable&upload_id=s1"}
    with open(d.store, "w", encoding="utf-8") as fh:
        json.dump({"format": yt.QUEUE_FORMAT, "jobs": [row], "quota": {}, "sound": SOUND, "links": []}, fh)
    d, app = _app_on(tmp_path, b)
    assert not d.up.elsewhere()
    d.run()
    app.pump()
    assert (_yt_in(b), small.inserts, _videos(small)) == ("", 1, 1) and not d.up.jobs and _links(d) == [(REL, "clip", "vids1")]
    app.choose(_cfg(False, a, ""))
    app.pump()
    assert _yt_in(a) == "vids1" and _links(d) == []


def test_uploads_of_a_drive_that_is_not_there_are_not_taken_for_another_folder(small, tmp_path, sticks, two):
    a, _b = two
    sticks["V"] = a
    d, app = _app_on(tmp_path, a, obsrec.Config(on=True, folder=a))      # chosen by its path; the key of a file names the volume
    d.up.add(yt.Job(rel=REL, title="T", ident=yt.identity(os.stat(os.path.join(a, REL))), folder=filekey.place_at(a)))
    assert not d.up.elsewhere() and "|" in d.up.jobs[0].folder
    os.rename(a, a + " off")
    sticks["V"] = None
    d, _app = _app_on(tmp_path, a)
    d.up.set_state(False, obsrec.SOURCES, a)                  # (the app says None as long as it is away)
    d.tick(2)
    assert "Aufnahmeordner nicht da" in d.up.status and not d.up.elsewhere()
    os.makedirs(a)                                            # another drive has that path now
    d.tick(2)
    assert len(d.up.elsewhere()) == 1 and not d.told("failed") and d.stored() == [REL]


# ------------------------------------------------------------------ taking them out
@pytest.fixture
def card(monkeypatch):
    """The button of the card, as the settings make it."""
    def make(app):
        app.asked = []
        app._ask = lambda title, text, go, **kw: app.asked.append((title, text, go, kw))
        app.yt_elsewhere_btn = ui.Button(ui.Frame(None), text="x", command=app._yt_elsewhere_ask)
        app._yt_elsewhere_show()
        return lambda: bool(app.yt_elsewhere_btn.winfo_manager())
    return make


def test_one_button_takes_the_uploads_of_other_folders_out(small, tmp_path, two, card):
    a, b = two
    _file(os.path.join(a, "Clips", "b.mp4"), 700)
    d, app = _app_on(tmp_path, a)
    shown = card(app)
    for rel in (REL, "Clips/b.mp4"):
        assert app._yt_enqueue("clip", rel, "", "", "", 0.0)
    app.pump()
    assert not shown()                                        # none waits for its folder
    app.choose(_cfg(False, b, ""))
    app.pump()
    assert shown() and _queue(app)                            # one of the folder of now, too
    app._yt_elsewhere_ask()
    [(_title, text, go, _kw)] = app.asked
    assert "2 Uploads" in text and "Dateien selbst bleiben" in text and len(d.up.jobs) == 3
    go()
    d.drain()
    app.pump()
    assert [(j.rel, j.folder) for j in d.up.jobs] == [(REL, filekey.place_of("", "", b))] and d.stored() == [REL]
    assert not shown() and all(os.path.isfile(os.path.join(a, rel)) for rel in (REL, "Clips/b.mp4"))
    assert any("2 Uploads anderer Ordner" in t for t in app.logs) and not any(a in t for t in app.logs)
    app._yt_elsewhere_ask()
    assert len(app.asked) == 1                                # nothing to ask about


def test_what_the_question_was_not_about_stays(small, tmp_path, two, card):
    """The folder is chosen again before the answer."""
    a, b = two
    d, app = _app_on(tmp_path, a)
    card(app)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    app.choose(_cfg(False, b, ""))
    app.pump()
    app._yt_elsewhere_ask()
    app.choose(_cfg(False, a, ""))
    app.asked[0][2]()
    assert d.stored() == [REL]


def test_the_card_is_built_before_the_queue_is_there(small, tmp_path, two, card):
    """At the start of the program."""
    _d, app = _app_on(tmp_path, two[0])
    del app.youtube
    assert not card(app)()


def test_the_button_is_in_the_card_and_explained():
    from fogscout.qt_window import SPECS
    assert "st.more.yt_elsewhere" in repr(SPECS["settings"])
    assert tooltip.TIPS["Uploads anderer Ordner herausnehmen …"]


def test_a_clip_of_one_folder_is_taken_out_alone(small, tmp_path, two):
    a, b = two
    d, app = _app_on(tmp_path, a)
    _queue(app)
    app.choose(_cfg(False, b, ""))
    assert _queue(app) and len(d.up.jobs) == 2
    app._yt_dequeue(REL)
    assert [j.folder for j in d.up.jobs] == [filekey.place_of("", "", a)]


# ------------------------------------------------------------------ folders known by their volume, and one by its path only
@pytest.fixture
def three(tmp_path, sticks):
    """A and B on drives of their own, C on one that does not say its volume: each with another clip of the same name."""
    folders = [str(tmp_path / name) for name in "ABC"]
    for i, folder in enumerate(folders):
        _file(os.path.join(folder, REL), 600 + i)
        _clip_entry(_at(folder), kind="clip")
    sticks["V"], sticks["W"] = folders[:2]
    return folders


def _job_in(folder, place):
    return yt.Job(rel=REL, title="T", ident=yt.identity(os.stat(os.path.join(folder, REL))), folder=place)


def test_taking_one_out_never_takes_those_of_other_folders(small, tmp_path, three):
    a, b, c = three
    d, app = _app_on(tmp_path, c)
    for folder in (a, b):
        d.up.add(_job_in(folder, filekey.place_at(folder)))
    app._yt_mirror(d.up.rows())
    assert REL not in app._yt_queued                          # the clip of C is another one
    assert app._yt_enqueue("clip", REL, "", "", "", 0.0) and len(d.up.jobs) == 3
    app._yt_dequeue(REL)
    assert [j.folder for j in d.up.jobs] == [filekey.place_at(a), filekey.place_at(b)]
    app._yt_queued = {REL}                                    # the tables were not up to date
    app._yt_dequeue(REL)
    assert len(d.up.jobs) == 2


def test_taken_out_is_taken_out_right_after_the_drive_is_back(small, tmp_path, three, sticks):
    """The folder is chosen by its path, the upload names the volume, and the thread has not looked again."""
    a = three[0]
    d, app = _app_on(tmp_path, a)
    d.up.add(_job_in(a, filekey.place_at(a)))
    d.up.set_state(False, obsrec.SOURCES, None, app.recorder.place)
    d.drain()
    app._yt_mirror(d.up.rows())
    assert REL in app._yt_queued
    app._yt_dequeue(REL)
    assert not d.up.jobs and REL not in app._yt_queued


def test_one_of_two_drives_with_one_letter_is_taken_out(small, tmp_path, three):
    """One upload is known by the path only, the other by the volume that has this path now."""
    a, b, _c = three
    d, app = _app_on(tmp_path, b)
    d.up.jobs = [_job_in(a, filekey.place_of("", "", b)), _job_in(b, filekey.place_at(b))]
    app._yt_queued = {REL}
    app._yt_dequeue(REL)
    assert [j.ident for j in d.up.jobs] == [yt.identity(os.stat(os.path.join(a, REL)))]
    d.up.jobs = [_job_in(a, filekey.place_of("", "", b)), _job_in(a, filekey.place_at(b))]
    app._inform = lambda *_a: None
    app._yt_queued = {REL}
    app._yt_dequeue(REL)                                      # neither is this file: nothing is said to be done
    assert len(d.up.jobs) == 2 and REL in app._yt_queued and "nicht herausgenommen" in app.logs[-1]


def test_a_clip_goes_up_when_the_volume_was_not_known_at_first(small, tmp_path, three, sticks):
    a = three[0]
    sticks["V"] = None
    d, app = _app_on(tmp_path, a)
    sticks["V"] = a
    app._yt_takes_clips = lambda: True
    path = os.path.join(a, REL)
    app._yt_auto_clip(path, "", "", "", 1.0, key=filekey.of_clip(path, filekey.clip_place(path)))
    assert "|" in filekey.place_at(a) and [j.folder for j in d.up.jobs] == [app.recorder.place]
    d.run()
    app.pump()
    assert _yt_in(a) == "vids1"


@pytest.mark.parametrize("volumes", [True, False])
def test_a_drive_that_is_away_is_not_another_folder(small, tmp_path, three, sticks, volumes):
    a = three[0]
    d, app = _app_on(tmp_path, a, _cfg(volumes, a, "V") if not volumes else obsrec.Config(on=True, volume="V", rel="A"))
    sticks["V"] = a
    d.up.add(_job_in(a, app.recorder.place))
    os.rename(a, a + " off")
    sticks["V"] = None
    d.up.set_state(False, obsrec.SOURCES, None, app.recorder.place)      # what the app says then (Recorder.where)
    d.tick(2)
    assert not d.up.elsewhere() and d.stored() == [REL] and not d.told("failed")


def test_a_file_moved_to_another_folder_stays_the_upload_of_its_own(small, tmp_path, three, sticks):
    a, b, _c = three
    d, app = _app_on(tmp_path, a)
    place = filekey.place_at(a)
    d.up.add(_job_in(a, place))
    os.replace(os.path.join(a, REL), os.path.join(b, REL))
    app.choose(_cfg(False, b, ""))                            # by its path; the drive says its volume
    d.tick(3)
    assert "|" in place and [j.folder for j in d.up.jobs] == [place] and small.inserts == 0


def test_the_folder_a_job_turns_out_to_be_of_is_stored_at_once(small, tmp_path, two):
    a, _b = two
    d, _app = _app_on(tmp_path, a)
    d.up.add(yt.Job(rel=REL, title="T", ident=yt.identity(os.stat(os.path.join(a, REL)))))
    [job] = d.up.jobs
    with open(os.path.join(a, REL), "rb") as fh:
        d.up._bind(job, "ident", fh)
    assert _kept(d.store)["jobs"][0]["folder"] == filekey.place_of("", "", a)


def test_the_yes_to_an_old_upload_says_the_folder_too(small, tmp_path, two):
    a, _b = two
    _store(tmp_path, [_job_row(ident="", held=True)])
    d, app = _app_on(tmp_path, a)
    d.up.set_paused(True)
    app._yt_held_answer(True)
    [row] = _kept(d.store)["jobs"]
    assert (row["folder"], row["ident"], row["held"]) == (filekey.place_of("", "", a), yt.identity(os.stat(os.path.join(a, REL))), False)


def test_another_folder_is_told_to_the_uploads_at_once(small, tmp_path, two):
    a, b = two
    _d, app = _app_on(tmp_path, a)
    app._youtube_tick()
    app.recorder.cfg = _cfg(False, b, "")
    app._youtube_tick()                                       # the look-up of a moment ago was the other folder's
    assert app._yt_sent[2] == (b, filekey.place_of("", "", b))


def test_a_clip_of_the_folder_before_is_not_sent_by_itself(small, tmp_path, three, monkeypatch):
    a, _b, c = three
    d, app = _app_on(tmp_path, a)
    app._yt_takes_clips = lambda: True
    path = os.path.join(a, REL)
    app.recorder.cfg = _cfg(False, c, "")                     # chosen, and the thread has not heard of it
    app._yt_auto_clip(path, "", "", "", 1.0, key=filekey.of_clip(path, filekey.clip_place(path)))
    assert not d.up.jobs
    app.tick()
    app._yt_auto_clip(path, "", "", "", 1.0, key=filekey.of_clip(path, filekey.clip_place(path)))
    assert not d.up.jobs


def test_what_is_to_do_is_seen_in_one_look(small, tmp_path, two, monkeypatch):
    """The window adds an upload of another folder just then."""
    a, b = two
    d, _app = _app_on(tmp_path, a)
    d.up.add(_job_in(a, filekey.place_of("", "", a)))
    late, real = _job_in(b, filekey.place_of("", "", b)), d.up._away

    def away(job):
        if late not in d.up.jobs:
            d.up.jobs = d.up.jobs + [late]
        return real(job)
    monkeypatch.setattr(d.up, "_away", away)
    assert late not in d.up._mine()


# ------------------------------------------------------------------ one file, one upload
def test_a_copy_does_not_go_up_while_the_last_answer_for_its_twin_is_due(small, tmp_path, two):
    a, b = two
    shutil.copy2(os.path.join(a, REL), os.path.join(b, REL))
    d, app = _app_on(tmp_path, a)
    job = _job_in(a, filekey.place_of("", "", a))
    job.ended, d.up._busy = True, job                         # taken out of the queue meanwhile
    app.choose(_cfg(False, b, ""))
    assert not _queue(app) and not d.up.jobs


@pytest.mark.parametrize("when", ["queued", "up, its link waits"])
def test_a_copy_in_another_folder_does_not_go_up_unasked(small, tmp_path, two, monkeypatch, when):
    a, b = two
    shutil.copy2(os.path.join(a, REL), os.path.join(b, REL))
    d, app = _app_on(tmp_path, a)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    if when != "queued":
        d.run()
        d.events.clear()                                      # the program did not come to writing the link
    app.choose(_cfg(False, b, ""))
    if when == "queued":
        app.pump()
    assert not _queue(app) and any("anderen Aufnahmeordner" in t for t in app.logs)
    d.run(5)
    assert _videos(small) == (0 if when == "queued" else 1)


def test_the_yes_to_one_upload_more_counts_in_another_folder_too(small, tmp_path, two):
    a, b = two
    shutil.copy2(os.path.join(a, REL), os.path.join(b, REL))
    d, app = _app_on(tmp_path, a)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    app.choose(_cfg(False, b, ""))
    app._yt_queued = set()
    assert app._yt_enqueue("clip", REL, "", "", "", 0.0, ident=yt.identity(os.stat(os.path.join(b, REL)))) and len(d.up.jobs) == 2


def test_two_jobs_that_turn_out_to_be_one_file_become_one(small, tmp_path, two):
    a, _b = two
    ident = yt.identity(os.stat(os.path.join(a, REL)))
    d = _desk(tmp_path, a)
    d.up.jobs = [yt.Job(rel=REL, ident=ident, folder=filekey.place_of("", "", a)), yt.Job(rel=REL, ident=ident)]
    d.up.set_state(False, obsrec.SOURCES, a)
    d.run()
    assert small.inserts == 1 and not d.up.jobs


# ------------------------------------------------------------------ the link
def test_a_link_goes_into_its_own_folder_at_the_end_and_only_there(small, tmp_path, two):
    """The program ends with another folder chosen: the entry there of that name is another file's."""
    a, b = two
    d, app = _app_on(tmp_path, a)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    d.run()
    d.events.clear()
    app.choose(_cfg(False, b, ""))
    d.events.clear()
    app.youtube.is_alive = lambda: False
    app._yt_quit()
    app.pump()
    assert _yt_in(b) == "" and _links(d) == [(REL, "clip", "vids1")]
    d, app = _app_on(tmp_path, a)
    app.pump()
    assert (_yt_in(a), _yt_in(b), _links(d)) == ("vids1", "", [])


def test_a_link_without_its_folder_blocks_the_name_until_the_file_is_found(small, tmp_path, two):
    a, b = two
    ident = yt.identity(os.stat(os.path.join(a, REL)))
    _store(tmp_path, links=[{"rel": REL, "kind": "clip", "id": "vid", "ident": ident, "folder": ""}])
    d, app = _app_on(tmp_path, b)
    app.pump()
    assert _yt_in(b) == "" and app._yt_linking(REL) and not _queue(app)
    app.choose(_cfg(False, a, ""))
    assert _kept(d.store)["links"][0]["folder"] == filekey.place_of("", "", a)       # known from now on
    app.pump()
    assert (_yt_in(a), _yt_in(b), _links(d)) == ("vid", "", [])


def test_the_file_of_the_queue_may_be_read_only_after_the_folder_is_known(small, tmp_path, two, monkeypatch):
    a, _b = two
    ident = yt.identity(os.stat(os.path.join(a, REL)))
    _store(tmp_path, links=[{"rel": REL, "kind": "clip", "id": "vid", "ident": ident, "folder": ""}])
    locked, real = [True], open

    def opening(path, *args, **kw):
        if locked[0] and str(path).endswith(yt.QUEUE_FILE):
            raise PermissionError(13, "locked")
        return real(path, *args, **kw)
    monkeypatch.setattr("builtins.open", opening)
    d, app = _app_on(tmp_path, a)
    app.tick()
    d.tick(2)
    assert d.up.folder == a and not d.up.ready
    locked[0] = False
    d.tick(2)
    app.pump()
    assert _yt_in(a) == "vid" and _links(d) == []


def test_two_links_of_one_name_both_stay(small, tmp_path, two, monkeypatch):
    """Two folders, two files with one name, the same size and time: neither link takes the other's place."""
    a, b = two
    for folder in two:
        _file(os.path.join(folder, REL), 600)
        os.utime(os.path.join(folder, REL), ns=(THEN, THEN))
    d = _desk(tmp_path, a)
    app = _ticking(d, _cfg(False, a, ""))
    for folder, video in zip(two, ("vidA", "vidB")):
        d.up._note(yt._done_event(yt.Job(rel=REL, video=video, ident=yt.identity(os.stat(os.path.join(folder, REL))),
                                         folder=filekey.place_of("", "", folder))))
    assert sorted(d.up.told) == ["vidA", "vidB"]
    d.up._save()
    for folder in (b, a):
        app.choose(_cfg(False, folder, ""))
        app.pump()
        assert _yt_in(folder) == ("vidA" if folder == a else "vidB")
    assert _yt_in(b) == "vidB" and _links(d) == []


def test_a_link_is_not_written_for_another_file_that_has_the_name_by_now(small, tmp_path, two):
    a, _b = two
    d, app = _app_on(tmp_path, a)
    app._yt_enqueue("clip", REL, "", "", "", 0.0)
    d.run()
    _file(os.path.join(a, REL), 77)
    app.pump()
    assert _yt_in(a) == "" and _links(d) == [] and not app._yt_linking(REL)          # its own file is certainly gone


@pytest.mark.parametrize("first", ["the link", "the app"])
def test_a_link_follows_its_recording_into_the_farming_folder(small, tmp_path, monkeypatch, first):
    """The recording is marked as farming, and moved, while its link is due."""
    folder = str(tmp_path / "A")
    ident = yt.identity(os.stat(_file(os.path.join(folder, "r.mkv"), 600)))
    obsrec.save_index(folder, [obsrec.Recording(t=5.0, file="r.mkv")])
    place = filekey.place_of("", "", folder)
    _store(tmp_path, links=[{"rel": "r.mkv", "kind": "round", "id": "vid", "ident": ident, "folder": place}])
    d, app = _app_on(tmp_path, folder)
    app.recorder.cfg.farming_sub, app.recorder._protected = True, frozenset()
    app.recorder._look_at_space = lambda **_k: None
    late = d.events[:]
    d.events.clear()
    app.recorder.set_farming(5.0, True)
    if first == "the app":
        app.pump()
        assert [x["rel"] for x in _kept(d.store)["links"]] == ["Farming/r.mkv"]
        d = _desk(tmp_path, folder)                           # the next start
        app = _ticking(d, _cfg(False, folder, ""))
    else:
        d.events.extend(late)
    app.pump()
    [r] = obsrec.load_index(folder)
    assert (r.file, r.yt) == ("Farming/r.mkv", "vid") and _links(d) == []


@pytest.mark.parametrize("others, name, left", [
    (["other.mkv"], "", 1), (["Farming/r.mkv"], "Farming/r.mkv", 0), (["other.mkv", "Farming/r (2).mkv"], "Farming/r (2).mkv", 0),
    (["Farming/r.mkv", "Farming/r (2).mkv"], "", 1), (["other.mkv", "Farming/r (2) (2).mkv"], "Farming/r (2) (2).mkv", 0),
    (["other.mkv", "r (2).mkv"], "", 0)])
def test_a_link_of_a_moved_recording_never_goes_to_another_round(small, tmp_path, others, name, left):
    """Same size and time, and the link is one of an older version: only the name tells them apart, or nothing does."""
    folder = str(tmp_path / "A")
    for rel in others:
        path = _file(os.path.join(folder, *rel.split("/")), 600)
        os.utime(path, ns=(THEN, THEN))
    obsrec.save_index(folder, [obsrec.Recording(t=5.0 + i, file=rel) for i, rel in enumerate(others)])
    place = filekey.place_of("", "", folder)
    _store(tmp_path, links=[{"rel": "r.mkv", "kind": "round", "id": "vid", "ident": OLD, "folder": place}])
    d, app = _app_on(tmp_path, folder)
    app.pump()
    assert {r.file: r.yt for r in obsrec.load_index(folder)} == {rel: "vid" if rel == name else "" for rel in others}
    assert len(_links(d)) == (left if len(others) > 1 else 0)


def test_a_link_for_a_copy_is_no_other_after_the_drive_was_away(small, tmp_path, two, monkeypatch):
    a, b = two
    d, app = _app_on(tmp_path, b)
    rec, late, said = app.recorder, [], []
    monkeypatch.setattr(rec, "_later", lambda job, *_a, **_k: late.append(job))
    monkeypatch.setattr(rec, "_post", lambda *a, **k: said.append(k))
    ident, at = yt._unborn(yt.identity(os.stat(os.path.join(a, REL)))), rec._at      # as Uploader.links says it of a copy
    monkeypatch.setattr(rec, "_at", lambda _place: None)
    rec._set_link("clip", REL, "vid", ident, "")
    monkeypatch.setattr(rec, "_at", at)
    os.makedirs(tmp_path / "C" / "Clips")
    shutil.copy2(os.path.join(a, REL), str(tmp_path / "C" / "Clips"))
    _clip_entry(_at(str(tmp_path / "C")), kind="clip")
    app.recorder.cfg = _cfg(False, tmp_path / "C", "")        # chosen meanwhile: not asked about
    late.pop()()
    assert not said and not late and _yt_in(b) == _yt_in(str(tmp_path / "C")) == ""      # B has no copy: nothing is confirmed


# ------------------------------------------------------------------ queues an earlier version stored
SOUND = {"one_sound": False, "sources": list(obsrec.SOURCES)}
OLD = f"600-{THEN}"                                           # an identity as versions before 1.63.13 may have noted it


def _job_row(folder=None, **kw):
    """A row as 1.63.12 wrote it: without ``folder``."""
    return {"rel": REL, "kind": "clip", "title": "T", "description": "", "added": 1.0, "session": "", "size": 0, "attempts": 0,
            "video": "", "ident": OLD, "tracks": 0, "copy": "", "copy_ident": "", "copy_mix": "", "mix": False, "ended": False,
            "held": False, "look": False, **kw}


def _store(tmp_path, jobs=(), links=()):
    text = json.dumps({"jobs": list(jobs), "quota": {}, "sound": SOUND, "links": list(links)}, indent=2)
    path = tmp_path / yt.QUEUE_FILE
    path.write_text(text, encoding="utf-8")
    return text


def _aged(folder):
    path = os.path.join(folder, REL)
    _file(path, 600)
    os.utime(path, ns=(THEN, THEN))
    return path


def test_a_stored_upload_is_bound_to_the_folder_its_file_is_in(small, tmp_path, two):
    a, b = two
    now = yt.identity(os.stat(_aged(a)))
    before = _store(tmp_path, [_job_row()])
    d, app = _app_on(tmp_path, a)
    [row] = _kept(d.store)["jobs"]
    assert (row["folder"], row["ident"]) == (filekey.place_of("", "", a), now)
    assert (tmp_path / (yt.QUEUE_FILE + ".before")).read_text(encoding="utf-8") == before
    assert set(_job_row()) < set(row) and small.inserts == 0  # everything an earlier version reads is there still
    app.choose(_cfg(False, b, ""))
    d.tick(2)
    assert small.inserts == 0 and d.stored() == [REL]
    app.choose(_cfg(False, a, ""))
    d.run()
    app.pump()
    assert (_yt_in(a), _yt_in(b), small.inserts) == ("vids1", "", 1)


def test_a_stored_upload_of_another_file_is_refused(small, tmp_path, two):
    _store(tmp_path, [_job_row()])
    d, _app = _app_on(tmp_path, two[0])
    d.run()
    assert small.inserts == 0 and [x["rel"] for x in d.told("failed")] == [REL] and not d.up.jobs


def test_a_stored_upload_without_its_file_waits_for_the_yes(small, tmp_path, two):
    a, _b = two
    _store(tmp_path, [_job_row(ident="")])
    d, app = _app_on(tmp_path, a)
    d.tick(3)
    assert small.inserts == 0 and d.up.held() == [REL]
    app._yt_held_answer(True)
    d.run()
    app.pump()
    assert small.inserts == 1 and _yt_in(a) == "vids1"


@pytest.mark.parametrize("ident", [OLD, ""])
def test_a_stored_link_with_its_name_only_goes_as_it_did(small, tmp_path, two, ident):
    """1.62.11 stored name and video; with an identity it is written only for that file."""
    a, b = two
    _aged(a)
    _store(tmp_path, links=[{"rel": REL, "kind": "clip", "id": "vid", **({"ident": ident} if ident else {})}])
    d, app = _app_on(tmp_path, a)
    assert app._yt_linking(REL)
    app.pump()
    assert (_yt_in(a), _yt_in(b), _links(d)) == ("vid", "", []) and not app._yt_linking(REL)


def test_a_stored_link_that_names_a_path_is_bound_to_the_drive_with_its_file(small, tmp_path, sticks, two):
    a, _b = two
    _aged(a)
    _store(tmp_path, links=[{"rel": REL, "kind": "clip", "id": "vid", "ident": OLD, "folder": filekey.place_of("", "", a)}])
    os.rename(a, a + " off")
    _file(os.path.join(a, REL), 601)                          # another drive has the letter
    _clip_entry(_at(a), kind="clip")
    sticks.update(V=a + " off", W=a)
    d, app = _app_on(tmp_path, a, _cfg(True, a, "W"))
    app.pump()
    assert _yt_in(a) == "" and app._yt_linking(REL) and len(_links(d)) == 1
    app.choose(_cfg(True, a, "V"))
    assert _kept(d.store)["links"][0]["folder"].endswith("|dbd" if os.name == "nt" else "|DBD")
    app.pump()
    assert _yt_in(a + " off") == "vid" and _yt_in(a) == "" and _links(d) == []


def test_the_queue_of_an_earlier_version_is_kept_once(small, tmp_path, two):
    a, _b = two
    _aged(a)
    first = _store(tmp_path, [_job_row()])
    kept = tmp_path / (yt.QUEUE_FILE + ".before")
    _app_on(tmp_path, a)
    assert kept.read_text(encoding="utf-8") == first
    _store(tmp_path, [_job_row(title="later")])               # the earlier version ran once more
    d, _app = _app_on(tmp_path, a)
    assert kept.read_text(encoding="utf-8") == first and d.up.jobs[0].title == "later" and _kept(d.store)["format"] == yt.QUEUE_FORMAT


def test_without_its_copy_the_queue_of_an_earlier_version_is_not_written_over(small, tmp_path, two, monkeypatch):
    a, _b = two
    _aged(a)
    text, real = _store(tmp_path, [_job_row()]), fsops.keep_copy

    def no(*_a):
        raise PermissionError(13, "full")
    monkeypatch.setattr(fsops, "keep_copy", no)
    d, app = _app_on(tmp_path, a)
    d.tick(3)
    assert (tmp_path / yt.QUEUE_FILE).read_text(encoding="utf-8") == text and small.inserts == 0 and d.up.unsaved
    monkeypatch.setattr(fsops, "keep_copy", real)
    d.run()
    app.pump()
    assert small.inserts == 1 and _yt_in(a) == "vids1"


# ------------------------------------------------------------------ the window asks no drive
def test_a_clip_that_was_just_made_is_queued_without_asking_the_disk(small, tmp_path, two, monkeypatch):
    a, b = two
    d, app = _app_on(tmp_path, a)
    app.settings["youtube_on"], d.up._refresh = True, "r"
    out = os.path.join(a, REL)
    key = filekey.of_clip(out, filekey.clip_place(out))
    other = filekey.FileKey(filekey.place_of("", "", b), REL, key.ident)
    mine, asked = os.path.normcase(str(tmp_path / "A")), []

    def watch(mod, name):
        real = getattr(mod, name)

        def look(path=".", *args, **kw):
            if isinstance(path, (str, os.PathLike)) and os.path.normcase(os.fspath(path)).startswith(mine):
                asked.append(name)
            return real(path, *args, **kw)
        monkeypatch.setattr(mod, name, look)
    for mod, name in ((os, "stat"), (os, "scandir"), (os, "listdir"), (os.path, "isdir"), (os.path, "isfile"), (os.path, "exists"),
                      (os.path, "getsize"), (filekey, "volume_of")):
        watch(mod, name)
    app._yt_auto_clip(out, "", "", "", 1.0, key=other)        # made in a folder that is not chosen any more
    assert not d.up.jobs
    app._yt_auto_clip(out, "", "", "", 1.0, key=key)
    assert [(j.rel, j.ident, j.folder) for j in d.up.jobs] == [(REL, key.ident, key.place)] and not asked
    app._yt_ident(REL)
    assert asked                                              # control
    d.run()
    app.pump()
    assert _yt_in(a) == "vids1"


def test_the_editor_says_the_size_of_a_clip_without_asking_the_disk(two, monkeypatch):
    from fogscout import qt_clip
    out, said = os.path.join(two[0], REL), []
    key = filekey.FileKey("p", REL, f"{3 * 1024 ** 2}-1-1")
    win = types.SimpleNamespace(_closed=False, _saving=lambda _on: None, show_btn=types.SimpleNamespace(setEnabled=lambda _on: None),
                                status=types.SimpleNamespace(setText=said.append), _saved_line=lambda _job, _out, mb: mb,
                                saved_key={out: key}, log=lambda *_a: None, on_saved=None)
    monkeypatch.setattr(os.path, "getsize", lambda _p: said.append("asked"))
    qt_clip.ClipBase._saved(win, True, out, "")
    assert said == ["3.0"]


def test_a_key_knows_the_size_of_its_file(two):
    out = os.path.join(two[0], REL)
    assert filekey.of_clip(out, filekey.clip_place(out)).size == 600
    assert filekey.FileKey("p", REL, filekey.NOT_SEEN).size == 0


# ------------------------------------------------------------------ whenever it ends, whatever comes in between
@pytest.mark.parametrize("step", range(1, 56))
def test_the_program_may_end_at_any_step(small, tmp_path, two, monkeypatch, step):
    """Both folders have an upload before the first one begins: every video is up once, and its link in the entry of its own file."""
    a, b = two

    def stop(_where):
        raise Crash()
    seen = _until_step(monkeypatch, step, stop)

    def life():
        d, app = _app_on(tmp_path, a)
        for folder in (a, b):
            app.choose(_cfg(False, folder, ""))
            app.pump()
            if not _yt_in(folder) and not app._yt_linking(REL):
                _queue(app)
        for folder in (a, b, a, b):
            app.choose(_cfg(False, folder, ""))
            d.tick(6)
            app.pump()
        return d
    try:
        d = life()
    except Crash:
        d = life()
    life()
    done = {s["size"]: s["done"] for s in small.sessions.values() if s["done"]}
    assert _videos(small) == 2 and (_yt_in(a), _yt_in(b)) == (done[600], done[601]) and seen
    assert not _kept(d.store)["jobs"] and _links(d) == []
    assert step < 55 or len(seen) < step                      # control: the last one comes after the end


def test_whatever_the_order_each_file_goes_up_once_and_gets_its_link(small, tmp_path_factory, sticks, monkeypatch):
    """Folders chosen, drives pulled, the index locked, the program ended, in random order (the seed is fixed)."""
    locked, real, began = [False], obsrec.save_clips, time.perf_counter()

    def save(*args):
        if locked[0]:
            raise PermissionError(13, "locked")
        return real(*args)
    monkeypatch.setattr(obsrec, "save_clips", save)
    size = 1000
    for seed in range(12):
        rnd, root = random.Random(seed), tmp_path_factory.mktemp("w")
        sticks.clear()
        small.sessions.clear()
        small.inserts, queued, files = 0, set(), {}
        for name in "VW":
            size += 1
            folder = str(root / name)
            _file(os.path.join(folder, REL), size)
            _clip_entry(_at(folder), kind="clip")
            sticks[name], files[name] = folder, size
        volumes = rnd.random() < 0.7

        def cfg(name, root=root, volumes=volumes):
            return _cfg(volumes, root / name, name)

        def there(name, on, root=root):
            now = str(root / name)
            if bool(sticks[name]) != on:
                os.rename(*((now + " off", now) if on else (now, now + " off")))
                sticks[name] = now if on else None
        chosen = "V"
        d, app = _app_on(root, root / chosen, cfg(chosen))
        for _step in range(14):
            what = rnd.choice(("choose", "choose", "queue", "queue", "work", "work", "pump", "end", "drive", "index"))
            if what == "choose":
                chosen = rnd.choice("VW")
                app.choose(cfg(chosen))
            elif what == "queue" and sticks[chosen] and not _yt_in(sticks[chosen]) and not app._yt_linking(REL):
                app.tick()
                if _queue(app):
                    queued.add(chosen)
            elif what == "work":
                d.tick(rnd.randint(1, 3))
            elif what == "pump":
                app.pump()
            elif what == "end":
                d, app = _app_on(root, root / chosen, cfg(chosen))
            elif what == "drive":
                name = rnd.choice("VW")
                there(name, not sticks[name])
            elif what == "index":
                locked[0] = not locked[0]
            assert small.inserts <= len(queued), seed
        locked[0] = False
        for name in "VWVW":
            there("V", True)
            there("W", True)
            chosen = name
            app.choose(cfg(name))
            d.tick(6)
            app.pump()
        ups = {s["size"]: s["done"] for s in small.sessions.values()}
        assert small.inserts == len(queued) == len(ups) and all(ups.values()), seed
        assert {n: _yt_in(sticks[n]) for n in "VW"} == {n: ups.get(files[n], "") for n in "VW"}, seed
        assert not d.up.jobs and (not queued or _links(d) == []), seed
    print(f"{time.perf_counter() - began:.1f} s")
