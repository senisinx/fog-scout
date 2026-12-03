"""1.57.135: what the game showed in a round (hooks, unhooks, downs, dead/escaped, chase ends) next to its recording
as "<file>.events.json" – like the input file: seconds of the file, the pre-roll in front, moved and deleted with the
recording, only our own format read; the editor lists them as moments and draws them on the ruler."""
import json
import os
import time
from types import SimpleNamespace

import pytest

from fogscout import moments, obsrec, recindex

from test_obsrec import FakeObs, _drain, _fake_ffmpeg, _recorder


@pytest.fixture
def obs(tmp_path):
    srv = FakeObs(record_dir=str(tmp_path))
    srv.start()
    yield srv
    srv.stop()


def test_the_suffix_is_one_and_only_our_own_files_are_read(tmp_path):
    assert recindex.EVENTS_SUFFIX == moments.EVENTS_SUFFIX == obsrec.EVENTS_SUFFIX
    good = tmp_path / "a.mkv.events.json"
    good.write_bytes(moments.dump_game([(9.0, "down", 2), (3.5, "hook", 1), (4.0, "name", 1)]))
    assert moments.load_game(str(good)) == [(3.5, "hook", 1), (9.0, "down", 2)]       # unknown kinds never written
    for bad in ({"events": [[1, "hook", 1]]}, {"format": "other", "events": [[1, "hook", 1]]}, [1],
                {"format": moments.EVENTS_FORMAT, "events": [[1, "hook", 5], [-1, "hook", 1], [True, "hook", 1],
                                                            [1, "Meg", 1], [1, "hook"], ["1", "hook", 1]]}):
        p = tmp_path / "bad.events.json"
        p.write_text(json.dumps(bad))
        assert moments.load_game(str(p)) == []
    (tmp_path / "big.events.json").write_bytes(b" " * (moments.MAX_GAME_BYTES + 1))
    assert moments.load_game(str(tmp_path / "big.events.json")) == []
    assert moments.load_game(str(tmp_path / "missing.json")) == [] and moments.load_game("") == []


def test_a_moment_near_a_game_event_takes_its_kind_and_an_f8_mark_still_wins():
    wave = [0.0] * 2000
    found = moments.find([], wave, 20, [], 100, game=[(30.0, "hook", 1), (70.0, "down", 3)])
    assert [(round(p), k) for _a, _b, p, _s, k in found] == [(30, "hook"), (70, "down")]
    found = moments.find([], wave, 20, [], 100, game=[(40.0, "hit", 2)])                 # 1.57.139
    assert [k for *_r, k in found] == ["hit"]
    found = moments.find([], wave, 20, [31.0], 100, game=[(30.0, "hook", 1)])
    assert [k for *_r, k in found] == ["mark"]
    assert moments.find([], [], 20, [], 100) == []


def _round(r):
    r._begin({"t": 1.0, "label": "Coal Tower", "role": "killer", "killer": "Nurse"})
    r.active["since"] -= 50                                         # 50 s into the round …
    now = time.time()
    r._events([(now - 60, "hook", 1), (now - 40, "hook", 2), (now - 10, "down", 3)])   # one before the start


def test_the_events_are_written_next_to_the_file_with_the_pre_roll_in_front(tmp_path, monkeypatch):
    run, _calls = _fake_ffmpeg()
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    srv = FakeObs(record_dir=str(tmp_path), replay=True)
    srv.start()
    try:
        r, posted = _recorder(srv, str(tmp_path), pre=True, merge=True)
        _round(r)
        r._finish({})
        rec = obsrec.load_index(str(tmp_path))[0]
        assert rec.events == rec.file + moments.EVENTS_SUFFIX
        got = moments.load_game(obsrec.rel_path(str(tmp_path), rec.events))
        assert [(k, row) for _t, k, row in got] == [("hook", 2), ("down", 3)]
        assert 9 <= got[0][0] - rec.pre_s <= 11 and 39 <= got[1][0] - rec.pre_s <= 41
        _drain(posted)
    finally:
        srv.stop()


def test_no_file_without_events_and_the_file_moves_and_goes_with_its_recording(obs, tmp_path):
    r, _posted = _recorder(obs, str(tmp_path), pre=False, farming_sub=True)
    r._begin({"t": 5.0, "label": "A"})
    r._finish({})
    assert obsrec.load_index(str(tmp_path))[0].events == ""                 # nothing to write: no file
    _round(r)
    r._finish({})
    rec = [x for x in obsrec.load_index(str(tmp_path)) if x.events][0]
    r._set_farming(rec.t, True)
    rec = [x for x in obsrec.load_index(str(tmp_path)) if x.t == rec.t][0]
    assert rec.file.startswith("Farming/") and rec.events == rec.file + moments.EVENTS_SUFFIX
    assert os.path.exists(obsrec.rel_path(str(tmp_path), rec.events))
    r._delete_one(rec.t)
    assert not [n for n in os.listdir(str(tmp_path / "Farming")) if n.endswith(moments.EVENTS_SUFFIX)]


def test_pruning_deletes_the_events_file_but_never_a_stranger_named_as_one(tmp_path):
    for n in ("a.mkv", "a.mkv.events.json", "b.mkv", "secret.txt"):
        (tmp_path / n).write_bytes(b"x" * 10)
    recs = [recindex.Recording(t=1.0, file="a.mkv", events="a.mkv.events.json"),
            recindex.Recording(t=2.0, file="b.mkv", events="secret.txt")]
    left, deleted = recindex.prune(str(tmp_path), recs, limit=1, free=10 ** 12)
    assert "a.mkv.events.json" in deleted and "secret.txt" not in deleted
    assert (tmp_path / "secret.txt").exists()
    assert recindex.deletable("x.events.json", companion=True) and not recindex.deletable("x.events.json")
    assert recindex.unindexed_videos(str(tmp_path), recs) == []


def test_the_app_notes_what_changed_in_the_list_and_hands_it_to_the_recording():
    """Stage up = hook, the worker's unhook/down, dead or escaped = gone, a chase end – rows 1–4, never names; only
    while a round is open; at its end to the recorder before the stop."""
    from fogscout import app_stats, app_timers, timers
    a = SimpleNamespace(_hist={"t": 1.0}, _game_log=[], _chase=timers.Chase())
    for name in ("_game_note", "_game_changes", "_chase_keep"):
        setattr(a, name, getattr(app_timers.TimersCard, name).__get__(a))
    first = {"gen": 1, "stages": [0, 1, 0, 0], "states": ["healthy", "hooked", "healthy", "healthy"], "events": []}
    a._game_note(a._game_changes(None, first))
    second = {"gen": 1, "stages": [0, 1, 0, 0], "states": ["injured", "injured", "downed", "dead"],
              "events": [("hit", 0), ("unhook", 1), ("down", 2)]}                    # 1.57.139: the hit too
    a._game_note(a._game_changes((1, tuple(first["stages"]), tuple(first["states"])), second))
    a._chase.toggle(time.time())
    a._chase.toggle(time.time() + 3)
    a._chase_keep()
    assert [(k, row) for _t, k, row in a._game_log] == [("hook", 2), ("hit", 1), ("unhook", 2), ("down", 3),
                                                       ("gone", 4), ("chase", 0)]
    handed = []
    a.recorder = SimpleNamespace(events=handed.append)
    app_stats.StatsTab._game_round_end(a)                      # the round closes: the log goes, then closes
    assert len(handed) == 1 and len(handed[0]) == 6 and a._game_log is None
    app_stats.StatsTab._game_round_end(a)
    assert len(handed) == 1
    closed = SimpleNamespace(_hist=None, _game_log=None)
    app_timers.TimersCard._game_note(closed, [(1.0, "hook", 1)])           # no round: nothing
    assert closed._game_log is None


def test_every_game_kind_has_a_word_and_a_shape():
    """1.57.139: a new kind (here "hit") needs its word in the editor and its own shape on the timeline."""
    from fogscout import editormoments, qt_timeline
    assert "hit" in moments.GAME_KINDS
    assert all(k in editormoments.KIND_WORDS for k in moments.GAME_KINDS)
    assert set(qt_timeline.GAME_LOOK) == set(moments.GAME_KINDS)
    assert len(set(qt_timeline.GAME_LOOK.values())) == len(qt_timeline.GAME_LOOK)      # no two kinds look alike
