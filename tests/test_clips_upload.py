"""FSC-0133: clips in a folder of their own go up like the others, and each link goes into the index of its folder. Google is the fake one of
test_ytupload, nothing is ever sent; no thread runs, the steps are driven by hand."""
import os

import pytest

from fogscout import filekey, obsrec, recroots
from fogscout.recindex import Clip, clips_dir, load_clips, save_clips
import test_farming_upload
from test_farming_folder import _awake, _file, _spot
from test_farming_upload import _desk, _run, _ticking

fake, small, sticks = test_farming_upload.fake, test_farming_upload.small, test_farming_upload.sticks
T, NAME, REL, F = 1_790_000_000.0, "c.mp4", "Clips/c.mp4", "f|rec"


@pytest.fixture
def two(tmp_path, sticks):
    """``two(…)``: the uploader and the app, with a clip of the same name in both folders."""
    for i, v in enumerate("DF"):
        _file(os.path.join(clips_dir(sticks[v]), NAME), 600 + i)
        save_clips(clips_dir(sticks[v]), [Clip(file=NAME, t=T + i, mix=v == "F")])

    def make(clips="F", former=(), **kw):
        d = _desk(tmp_path, sticks["D"], **kw)
        d.up._choose = lambda *_a: None
        app = _ticking(d, obsrec.Config(on=True, volume="D", rel="Rec", clips=_spot(clips) if clips else recroots.Spot(),
                                        clips_former=tuple(map(_spot, former))))
        _awake(app.recorder)
        r, post = app.recorder, app.recorder._post
        r._look_at_space = lambda **_k: None
        r._post = lambda kind, **k: k["then"]() if kind == "asked" else post(kind, **k)
        app.pump()
        app.tick()
        return d, app
    return make


def _queue(app, at="", **kw):
    before, row = set(app._yt_queued), app._yt_key(REL, at)
    app._yt_enqueue("clip", REL, "", "", "", 0.0, at=at, **kw)
    return row in app._yt_queued - before


def _yt(sticks, v):
    return load_clips(clips_dir(sticks[v]))[0].yt


def test_two_clips_of_one_name_go_up_and_each_gets_its_own_link(small, sticks, two):
    d, app = two()
    assert _queue(app, F) and _queue(app) and not _queue(app, F) and app._yt_queued == {REL, (F, REL)}
    assert [(j.folder, j.ident.split("-")[0]) for j in d.up.jobs] == [(F, "601"), ("d|rec", "600")] and not d.up.elsewhere()
    _run(d, app)
    assert (_yt(sticks, "F"), _yt(sticks, "D")) == ("vids1", "vids2") and [small.sessions[s]["size"] for s in ("s1", "s2")] == [601, 600]
    assert not d.up.jobs and not app._yt_queued and not app.informed


@pytest.mark.parametrize("clips, former", [("F", ()), ("", ("F",))])
def test_one_just_made_there_goes_up_by_itself(small, sticks, two, clips, former):
    d, app = two(clips, former)
    app._yt_takes_clips = lambda: True
    path = os.path.join(clips_dir(sticks["F"]), NAME)
    app._yt_auto_clip(path, "", "", "", T, key=filekey.of_clip(path, F), mix=True)
    assert [(j.folder, j.rel) for j in d.up.jobs] == [(F, REL)]
    _run(d, app)
    assert _yt(sticks, "F") == "vids1" and _yt(sticks, "D") == ""


def test_one_of_a_folder_that_is_none_of_ours_does_not(sticks, two):
    d, app = two("")
    app._yt_takes_clips = lambda: True
    path = os.path.join(clips_dir(sticks["F"]), NAME)
    app._yt_auto_clip(path, "", "", "", T, key=filekey.of_clip(path, F))
    assert not d.up.jobs


def test_an_upload_waits_for_its_drive(small, sticks, two):
    d, app = two()
    there = sticks["F"]
    _queue(app, F)
    sticks["F"] = None
    app.tick()
    _run(d, app, 3)
    assert small.inserts == 0 and [j.folder for j in d.up.jobs] == [F] and not d.told("failed") and not d.up.elsewhere()
    sticks["F"] = there
    app.recorder.others.look()
    d.up._waits.clear()
    app.tick()
    _run(d, app)
    assert _yt(sticks, "F") == "vids1" and not d.up.jobs


def test_deleting_one_takes_only_that_one_out_of_the_queue(sticks, two):
    d, app = two()
    _queue(app, F)
    _queue(app)
    app._yt_dequeue(REL, F)
    assert [j.folder for j in d.up.jobs] == ["d|rec"] and app._yt_queued == {REL}


def test_the_sound_of_a_clip_is_told_by_the_index_of_its_folder(sticks, two):
    d, app = two()
    _queue(app, F, mix=True)
    _queue(app, mix=True)
    d, app = two()                                                                      # the next start
    d.up.one_sound = True
    there, here = d.up.jobs
    d.up._proof(there)
    assert there.folder == F and there.mix
    try:
        d.up._proof(here)
    except obsrec.SoundUnknown:
        pass
    assert here.folder == "d|rec" and not here.mix                                      # of that one nobody knows it
