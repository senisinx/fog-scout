"""FSC-0132: rounds in a folder of their own go up like the others, and each link goes into the index of its folder. Google is the fake one of
test_ytupload, nothing is ever sent; no thread runs, the steps are driven by hand."""
import os
import time

import pytest

from fogscout import filekey, obsrec, recindex, recroots, ytupload as yt
import test_farming_folder
import test_upload_drives
from test_farming_folder import _awake, _file, _index, _spot
from test_upload_drives import _desk, _ticking
from test_upload_queue import _kept, _links

fake, small, sticks = test_upload_drives.fake, test_upload_drives.small, test_farming_folder.sticks
T, NAME, E = 1_790_000_000.0, "r.mkv", "e|rec"


@pytest.fixture
def two(tmp_path, sticks):
    """``two(…)``: the uploader and the app, with a round of the same name in both folders."""
    for i, v in enumerate("DE"):
        _file(os.path.join(sticks[v], NAME), 600 + i)
        recindex.save_index(sticks[v], [obsrec.Recording(t=T + i, file=NAME, end=T + 900, farming=v == "E", extra={"tracks": 1 + 2 * i})])

    def make(volume="D", farming="E", former=(), **kw):
        d = _desk(tmp_path, sticks[volume] or "", **kw)
        d.up._choose = lambda *_a: None
        app = _ticking(d, _cfg(volume, farming, former))
        _awake(app.recorder)
        r, post = app.recorder, app.recorder._post
        r._look_at_space = lambda **_k: None
        r._post = lambda kind, **k: k["then"]() if kind == "asked" else post(kind, **k)
        app.pump()
        app.tick()
        return d, app
    return make


def _cfg(volume="D", farming="E", former=()):
    return obsrec.Config(on=True, volume=volume, rel="Rec", farming=_spot(farming) if farming else recroots.Spot(), former=tuple(map(_spot, former)))


def _queue(app, at="", name=NAME, **kw):
    before, row = set(app._yt_queued), app._yt_key(name, at)
    app._yt_enqueue("round", name, "", "", "", 0.0, at=at, **kw)
    return row in app._yt_queued - before


def _yt(sticks, v):
    return _index(sticks[v])[NAME].yt


def _run(d, app, n=8):
    for _ in range(n):
        d.tick()
        app.pump()


# ------------------------------------------------------------------ whose upload, whose link
def test_two_rounds_of_one_name_go_up_and_each_gets_its_own_link(small, sticks, two):
    d, app = two()
    assert _queue(app, E) and app._yt_queued == {(E, NAME)}
    assert _queue(app) and app._yt_queued == {NAME, (E, NAME)} and not _queue(app, E)
    assert [(j.folder, j.ident.split("-")[0]) for j in d.up.jobs] == [(E, "601"), ("d|rec", "600")] and not d.up.elsewhere()
    app.pump()
    assert app._yt_queued == {NAME, (E, NAME)}                                         # as the queue tells it, too
    _run(d, app)
    assert (_yt(sticks, "E"), _yt(sticks, "D")) == ("vids1", "vids2") and [small.sessions[s]["size"] for s in ("s1", "s2")] == [601, 600]
    assert not d.up.jobs and not app._yt_queued and _links(d) == [] and not app.informed


def test_a_round_of_a_former_folder_goes_up_as_well(small, sticks, two):
    d, app = two(farming="F", former="E")
    assert _queue(app, E)
    _run(d, app)
    assert _yt(sticks, "E") == "vids1" and _yt(sticks, "D") == ""


def test_the_one_that_is_meant_is_taken_out_of_the_queue(sticks, two):
    d, app = two()
    _queue(app, E)
    _queue(app)
    app._yt_dequeue(NAME)
    assert [j.folder for j in d.up.jobs] == [E] and app._yt_queued == {(E, NAME)}
    _queue(app)
    app._yt_dequeue(NAME, E)
    assert [j.folder for j in d.up.jobs] == ["d|rec"] and app._yt_queued == {NAME}


def test_a_copy_of_a_round_that_waits_is_not_queued_once_more(sticks, two):
    d, app = two()
    a, b = (os.path.join(sticks[v], NAME) for v in "DE")
    _file(b, 600)
    st = os.stat(a)
    os.utime(b, ns=(st.st_atime_ns, st.st_mtime_ns))
    assert _queue(app, E) and not _queue(app) and [j.folder for j in d.up.jobs] == [E]


def test_a_video_that_waits_for_its_link_blocks_only_its_own_folder(sticks, two):
    d, app = two()
    d.up.told = {"v": {"rel": NAME, "kind": "round", "id": "v", "url": "", "ident": "600-1", "folder": "d|rec"}}
    assert app._yt_linking(NAME) and not app._yt_linking(NAME, E)
    assert not _queue(app) and _queue(app, E)


def test_a_round_that_is_being_deleted_there_is_not_queued(sticks, two):
    d, app = two()
    app.recorder.deleting = lambda name: name == (E, NAME)
    assert not _queue(app, E) and app._yt_queued == set() and _queue(app)


def test_no_folder_is_asked_for_with_every_tick(sticks, two):
    d, app = two()
    _queue(app, E)
    app._youtube_tick()
    asked, seen = [], app.recorder.others.seen
    app.recorder.others.seen = lambda: asked.append(1) or seen()
    app.recorder.folder = lambda: asked.append(2)
    app._yt_folder_at = time.time()
    for _ in range(3):
        app._youtube_tick()
    assert asked == [] and app._yt_sent[3] == ((sticks["E"], E),)


def test_a_round_that_is_open_or_queued_there_is_kept_there_only(sticks, two):
    d, app = two()
    _queue(app, E)
    names = {(j.folder, j.rel) for j in d.up.jobs}
    assert app.recorder._inside(sticks["E"], E)(names) and not app.recorder._inside(sticks["D"], "d|rec")(names)


def test_the_queue_of_an_earlier_start_knows_the_folder(small, sticks, two):
    d, app = two()
    _queue(app, E)
    d, app = two()                                                                      # the next start
    assert [(j.folder, j.known) for j in d.up.jobs] == [(E, False)] and app._yt_queued == {(E, NAME)} and not d.up.elsewhere()
    _run(d, app)
    assert _yt(sticks, "E") == "vids1"


def test_the_sound_of_a_round_is_told_by_the_index_of_its_folder(sticks, two):
    d, app = two()
    _queue(app, E)
    _queue(app)
    d, app = two()
    d.up.one_sound = True
    for job in d.up.jobs:
        d.up._proof(job)
    assert {j.folder: j.tracks for j in d.up.jobs} == {E: 3, "d|rec": 1}
    os.rename(os.path.join(sticks["E"], recindex.INDEX), os.path.join(sticks["E"], "x"))
    d.up.jobs[0].known = False
    with pytest.raises(yt.YouTubeError) as e:                                           # it waits for its own
        d.up._proof(d.up.jobs[0])
    assert e.value.kind == "wait"


def test_no_copy_is_made_inside_any_folder_with_recordings(sticks, two):
    d, _app = two()
    assert d.up._cache_ok()
    d.up.cache = os.path.join(sticks["E"], "cache")
    os.makedirs(d.up.cache)
    assert not d.up._cache_ok()


# ------------------------------------------------------------------ what is known of an upload
def test_what_is_known_of_an_upload_outlives_another_normal_folder(sticks, two):
    """A wait after a mistake would have ended with every change, and it was sent again at once."""
    d, app = two()
    _queue(app, E)
    _queue(app)
    for job in d.up.jobs:
        d.up._sent[d.up._id(job)], d.up._stuck[d.up._id(job)], d.up._waits[d.up._id(job)] = 5, (5, 1), (time.time() + 99, "w", True, 99.0)
    app.tick()
    assert len(d.up._sent) == len(d.up._waits) == 2
    app.choose(_cfg("F"))
    assert set(d.up._sent) == set(d.up._stuck) == set(d.up._waits) == {(E, NAME)}
    app.choose(_cfg("F", farming=""))                                                   # not one of them any more
    assert not d.up._sent and not d.up._waits and {j.folder for j in d.up.elsewhere()} == {"d|rec", E}


def test_one_that_waits_holds_up_no_other(small, sticks, two):
    d, app = two()
    _queue(app, E)
    _queue(app)
    d.up._waits[(E, NAME)] = (time.time() + 99, "w", True, 99.0)
    for _ in range(6):
        d.drain()
        d.up._tick()
        app.pump()
    assert (_yt(sticks, "D"), _yt(sticks, "E")) == ("vids1", "") and [j.folder for j in d.up.jobs] == [E]


# ------------------------------------------------------------------ the drive
@pytest.mark.parametrize("letter", ["free", "of another drive"])
def test_an_upload_waits_for_its_drive_and_goes_up_as_soon_as_it_is_back(small, tmp_path, sticks, two, letter):
    d, app = two()
    folder = sticks["E"]
    _queue(app, E)
    if letter == "free":
        sticks["E"] = None
        app.tick()
    else:                                                                               # it was seen there last: nobody noticed yet
        seen = app.recorder.others.seen()
        app.recorder.others.seen = lambda: seen
        sticks["E"], sticks["F"] = None, folder
        os.replace(_file(tmp_path / "x", 777), os.path.join(folder, NAME))
    _run(d, app, 3)
    assert small.inserts == 0 and [j.folder for j in d.up.jobs] == [E] and not d.told("failed") and not d.up.elsewhere()
    assert "Aufnahmeordner nicht da" in d.up.status and (E, NAME) in app._yt_queued
    if letter == "free":
        d.up._tick()
        assert (E, NAME) in d.up._waits
        sticks["E"] = folder
        app.tick()
        assert not d.up._waits
        _run(d, app)
        assert _yt(sticks, "E") == "vids1"


def test_an_upload_waits_when_its_drive_goes_just_before_it_is_opened(small, sticks, two):
    d, app = two()
    folder, find = sticks["E"], d.up._find
    _queue(app, E)

    def found(job):
        path = find(job)
        sticks["E"] = None
        app.recorder.others.look()
        app.tick()
        return path
    d.up._find = found
    _run(d, app, 3)
    assert small.inserts == 0 and [j.folder for j in d.up.jobs] == [E] and not d.told("failed") and "Aufnahmeordner nicht da" in d.up.status
    d.up._find, sticks["E"] = find, folder
    app.tick()
    _run(d, app)
    assert _yt(sticks, "E") == "vids1" and not d.up.jobs


def test_a_video_whose_drive_went_keeps_its_link_until_it_is_back(small, sticks, two):
    d, app = two()
    folder = sticks["E"]
    _queue(app, E)
    for _ in range(9):
        if not d.up.told:
            d.tick()
    sticks["E"] = None
    app.tick()
    app.pump()
    assert [x["folder"] for x in _kept(d.store)["links"]] == [E] and _yt(sticks, "D") == ""
    assert app.recorder._late and not app.recorder._ends_with_us(app.recorder._late[0])
    sticks["E"] = folder
    app.tick()
    app.pump()
    app.pump()
    assert _yt(sticks, "E") == "vids1" and _links(d) == [] and _yt(sticks, "D") == ""


def test_the_recorder_asks_no_other_drive_for_a_link_and_none_in_a_round(sticks, two, monkeypatch):
    d, app = two()
    r, asked, woken = app.recorder, [], []
    seen = r.others.seen()
    r.others.seen = lambda: seen
    r.others.wake = lambda places, then: woken.append((places, then))
    for where, name in ((filekey, "place_at"), (obsrec, "folder_at")):
        monkeypatch.setattr(where, name, lambda p, _f=getattr(where, name): asked.append(p) or _f(p))
    r.in_round = lambda: True
    r.set_link("round", NAME, "v1", "", E)
    app.pump()
    assert not woken and not asked and len(r._late) == 1
    r.in_round = lambda: False
    app.pump()
    assert [p for p, _then in woken] == [[E]] and not asked and not r._late
    r.in_round = lambda: True                                                           # one began while the drive woke up
    woken.pop()[1]()
    app.pump()
    assert _yt(sticks, "E") == "" and len(r._late) == 1
    r.in_round = lambda: False
    app.pump()
    woken.pop()[1]()
    looks, posts, post = [], [], r._post
    r._post = lambda kind, **k: posts.append(k) or post(kind, **k)
    r.others.look = lambda: looks.append(1)
    r.others.wake = lambda places, then: pytest.fail("it is awake")
    app.pump()
    assert _yt(sticks, "E") == "v1" and _yt(sticks, "D") == "" and looks == [1] and posts[0]["place"] == E
    assert set(asked) == {sticks["E"]}                                                   # its folder, and no letter after letter


def test_the_newer_of_two_links_stays(sticks, two):
    d, app = two()
    r = app.recorder
    r.in_round = lambda: True
    r.set_link("round", NAME, "old", "", E)
    r.set_link("round", NAME, "new", "", E)
    app.pump()
    r.in_round = lambda: False
    app.pump()
    app.pump()
    assert _yt(sticks, "E") == "new"


# ------------------------------------------------------------------ the window of what waits
def test_the_window_of_what_waits_knows_each_folder(sticks, two, monkeypatch):
    """Two uploads of one name: each picture from its own folder, and the one that is meant is taken out. No drive is asked."""
    d, app = two()
    _queue(app, E)
    _queue(app)
    app._yt_list_show = lambda: None
    asked, stat = [], os.stat
    with monkeypatch.context() as m:
        m.setattr(filekey, "place_at", lambda path: asked.append(path) or "")
        m.setattr(os, "stat", lambda p, *a, **k: (asked.append(p) if str(p).startswith(sticks["E"]) else None, stat(p, *a, **k))[1])
        there, here = app._yt_list().rows
    assert asked == []
    assert (there.path, here.path) == (os.path.join(sticks["E"], NAME), os.path.join(sticks["D"], NAME)) and there.out
    app._yt_list_do("out", there.key)
    assert [j.folder for j in d.up.jobs] == ["d|rec"] and app._yt_queued == {NAME}


def test_one_that_goes_up_at_once_is_not_stopped_by_a_round(sticks, two):
    d, app = two()
    _queue(app, E)
    [job] = d.up.jobs
    while not d.up.cmds.empty():
        d.up._command(*d.up.cmds.get())
    d.up._busy, job.now = job, True
    more = tuple((b.folder, b.place) for b in d.up._more)
    d.up.set_state(True, d.up.sources, d.up.folder, d.up.place, more)
    assert more and not d.up._must_stop()
    d.up.set_state(True, d.up.sources, d.up.folder, d.up.place, ())                             # that folder is another one now
    assert d.up._must_stop()


def test_beside_a_round_no_picture_wakes_another_drive(sticks, two, tmp_path, monkeypatch):
    """The window was open already when the round began, and both pictures are still to come."""
    from types import SimpleNamespace
    from fogscout import qt_library
    _d, app = two()
    asked, here, there = [], os.path.join(sticks["D"], NAME), os.path.join(sticks["E"], NAME)
    monkeypatch.setattr(qt_library, "_cache_key", lambda p: asked.append(p) or (p, 1, 1))
    loader = qt_library.ThumbLoader(str(tmp_path / "cache"), None, busy=lambda: True, elsewhere=app._yt_elsewhere)
    loader._todo = [(there, 1.0), (here, 1.0)]
    os.makedirs(tmp_path / "cache")
    open(loader._file((here, 1, 1)), "wb").close()
    assert loader._next() == (here, 1.0) and asked == [here] and loader._todo == [(there, 1.0)]
    made = []
    monkeypatch.setattr(qt_library, "ThumbLoader", lambda *_a, **k: made.append(k))
    app.data_dir, app.qt = str(tmp_path), SimpleNamespace(devicePixelRatioF=lambda: 1.0, open_uploads=lambda *_a: None)
    app._yt_list_open()
    assert made[0]["elsewhere"](there) and not made[0]["elsewhere"](here)
