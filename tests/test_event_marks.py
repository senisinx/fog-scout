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
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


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


def test_a_mark_takes_the_look_that_first_showed_the_change_not_the_one_that_confirmed_it():
    """1.57.143 (user: the marks sat 1.5–3 s late in the clip; measured on three rounds of 03.12.2026): the tracker
    keeps the time of the first look of a confirmed state or stage, the app stamps the mark with it."""
    from fogscout import hookstate as hs
    t = hs.Tracker()
    healthy = [(hs.HEALTHY, 0)] * 4
    t.feed(10.0, healthy)
    t.feed(10.5, healthy)
    t.feed(11.0, [(hs.DOWNED, 0)] + healthy[1:])
    t.feed(11.3, [(None, None)] + healthy[1:])                           # a look without the row changes nothing
    assert ("down", 0) in t.feed(11.5, [(hs.DOWNED, 0)] + healthy[1:])
    assert t.state_at[0] == 11.0
    t.feed(20.0, [(hs.HOOKED, 1)] + healthy[1:])
    events = t.feed(20.5, [(hs.HOOKED, 1)] + healthy[1:])
    assert ("stage", 0) in events and t.stage_at[0] == 20.0 and t.state_at[0] == 20.0

    from fogscout import app_timers
    a = SimpleNamespace()
    now = time.time()
    prev = (1, (0, 0, 0, 0), ("downed", "healthy", "healthy", "healthy"))
    d = {"gen": 1, "stages": [1, 0, 0, 0], "states": ["hooked", "healthy", "healthy", "healthy"],
         "events": [("down", 1)], "state_at": [now - 1.0, now - 2.0, None, None], "stage_at": [now - 0.5, None]}
    got = app_timers.TimersCard._game_changes(a, prev, d)
    assert [(k, row) for _t, k, row in got] == [("hook", 1), ("down", 2)]
    assert got[0][0] == now - 0.5 and got[1][0] == now - 2.0
    d.update(state_at=[now + 99, True, "x"], stage_at=None)                        # never a future or foreign time
    assert all(now <= t_ <= time.time() for t_, _k, _r in app_timers.TimersCard._game_changes(a, prev, d))


def test_the_recording_start_follows_the_first_frame_obs_wrote(obs, tmp_path):
    """1.57.143: "since" was when StartRecord answered; GetRecordStatus's outputDuration says when the file began –
    once, before any pause; marks, input changes and events already taken move with it; a start far off is kept."""
    assert obsrec.start_shift({"outputActive": True, "outputDuration": 12500}, 100.0, 111.0) == pytest.approx(1.5)
    assert obsrec.start_shift({"outputActive": True, "outputDuration": 12500}, 100.0, 140.0) is None   # > MAX
    for bad in ({}, {"outputActive": False, "outputDuration": 5000}, {"outputActive": True, "outputPaused": True,
                "outputDuration": 5000}, {"outputActive": True, "outputDuration": 0},
                {"outputActive": True, "outputDuration": "x"}, None):
        assert obsrec.start_shift(bad, 100.0, 105.0) is None
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    r._begin({"t": 1.0, "label": "Coal Tower"})
    a = r.active
    a["since"] = time.time() - 11.0                                # OBS has 12.5 s: the file began 1.5 s earlier
    since = a["since"]
    a["marks"] = [3.0]
    a["inputs"] = [(4.0, 7)]
    a["events"] = [(5.0, "hook", 1)]
    r._anchor()
    assert a["anchored"] and since - a["since"] == pytest.approx(1.5, abs=0.2)
    assert a["marks"][0] == pytest.approx(4.5, abs=0.2) and a["inputs"][0][0] == pytest.approx(5.5, abs=0.2)
    assert a["events"][0][0] == pytest.approx(6.5, abs=0.2) and a["events"][0][1:] == ("hook", 1)
    moved = a["since"]
    r._anchor()                                                    # once only
    assert a["since"] == moved
    r._finish({})
    r._begin({"t": 2.0, "label": "B"})
    b = r.active
    b["since"] = time.time() - 60.0                                # far off: no start delay – kept, tried no more
    b["pauses"] = []
    for _n in range(obsrec.ANCHOR_TRIES):
        r._anchor()
    assert b["anchored"] and abs(b["since"] - (time.time() - 60.0)) < 1.0
    r._finish({})
    r._begin({"t": 3.0, "label": "C"})
    r.active["since"] -= 11.0
    r.active["pauses"] = [(1.0, 2.0)]                              # paused before: outputDuration lacks the pause
    before = r.active["since"]
    r._anchor()
    assert r.active["since"] == before and not r.active.get("anchored")
    r._finish({})


def test_game_events_of_one_moment_sit_side_by_side_and_the_shapes_are_larger(qapp):
    """1.57.143 (user: "die Zeichen … zu klein"): shapes GAME_R across (was 2.8), events at one pixel next to each
    other – each with its own tooltip – instead of one hiding the other."""
    from fogscout import qt_timeline, sequence
    assert qt_timeline.GAME_R >= 5 and qt_timeline.GAME_Y + qt_timeline.GAME_R <= qt_timeline.RULER_H
    tl = qt_timeline.SequenceTimeline()
    tl.resize(900, 300)
    tl.set_duration(60.0)
    tl.set_parts([sequence.Part(0.0, 60.0)])
    tl.set_game_marks(0, [(20.0, "unhook", 1), (20.0, "down", 2), (40.0, "hook", 3)])
    spots = tl.game_spots()
    assert len(spots) == 3
    (x1, e1), (x2, e2) = spots[0], spots[1]
    assert x2 - x1 >= 2 * qt_timeline.GAME_R and {e1[1], e2[1]} == {"unhook", "down"}
    assert (x1 + x2) / 2 == pytest.approx(tl._x(20.0), abs=0.01)
    assert tl.game_mark_at(x1, qt_timeline.GAME_Y)[1] == e1[1] and tl.game_mark_at(x2, qt_timeline.GAME_Y)[1] == e2[1]
    tl.set_game_marks(0, [(30.0, "hit", 1), (30.3, "down", 1)])           # a second apart: touching – apart now
    (x1, _e1), (x2, _e2) = tl.game_spots()
    assert x2 - x1 >= 2 * qt_timeline.GAME_R
    many = [(50.0, "down", 1)] * (qt_timeline.GAME_SPREAD + 1)             # zoomed far out: a crowd stays put
    tl.set_game_marks(0, many)
    assert {round(x, 3) for x, _e in tl.game_spots()} == {round(tl._x(50.0), 3)}


def test_the_role_from_the_list_corrects_the_lobbys_before_the_round_is_closed():
    """1.57.143: the round opened with the lobby's role (killer, queued meanwhile); the list said survivor – the round
    and its recording get survivor and lose the killer, with a line in the log; nothing told: unchanged."""
    from fogscout import app_stats
    logged = []
    a = SimpleNamespace(_hist={"t": 1.0, "role": "killer", "killer": "The Hillbilly"},
                        _log=lambda text, cat: logged.append((text, cat)), _role_name=lambda r: r, settings={})
    hud = app_stats.StatsTab._hud_event
    hud(a, {"states": ["escaped", "healthy", "dead", "healthy"], "looks": 9, "role": "survivor"})
    assert a._hist["role"] == "survivor" and a._hist["killer"] == "" and a._hist["hud"]["looks"] == 9
    assert len(logged) == 1 and "survivor" in logged[0][0]
    hud(a, {"states": ["healthy"] * 4, "role": "survivor"})                    # the same: no second line
    hud(a, {"states": ["healthy"] * 4, "role": None})
    hud(a, {"states": ["healthy"] * 4, "role": "spectator"})
    assert a._hist["role"] == "survivor" and len(logged) == 1
    b = SimpleNamespace(_hist={"t": 2.0, "role": "survivor", "killer": ""}, _log=lambda *x: logged.append(x),
                        _role_name=lambda r: r, settings={})
    hud(b, {"states": ["healthy"] * 4, "role": "killer"})
    assert b._hist["role"] == "killer" and b._hist["killer"] == ""            # which killer: not known
    hud(SimpleNamespace(_hist=None, _log=None, _role_name=None), {"role": "killer"})      # no round: nothing


def test_the_round_itself_keeps_its_course_with_or_without_a_recording():
    """1.57.145: at the round's end the game's events go to the round (seconds since its start) as well as to the
    recorder; the score events of the final count join them; a farming round keeps neither."""
    from fogscout import app_stats, history
    handed = []
    a = SimpleNamespace(_game_log=[(1012.34, "down", 3), (1004.0, "hit", 3), (1020.0, "note", 0)],
                        recorder=SimpleNamespace(events=handed.append))
    rec = {"t": 1000.0}
    app_stats.StatsTab._game_round_end(a, rec)
    assert rec["events"] == [[4.0, "hit", 3], [12.3, "down", 3]] and a._game_log is None
    assert len(handed) == 1 and len(handed[0]) == 3              # the recorder still gets everything noted
    empty = {"t": 1000.0}
    app_stats.StatsTab._game_round_end(a, empty)                 # nothing seen: nothing stored, nothing handed on
    assert empty["events"] is None and len(handed) == 1
    b = SimpleNamespace(_hist={"t": 1000.0}, _log=lambda *x: None, _update_score=lambda: None)
    app_stats.StatsTab._score_event(b, {"final": True, "totals": {"boldness": 2182},
                                        "log": [(1051.0, "boldness", 1432, "CHASED"), (1051.0, "boldness", 750, "ESCAPED")]})
    assert b._hist["points"] == [[51.0, "boldness", 1432, "CHASED"], [51.0, "boldness", 750, "ESCAPED"]]
    assert history._points(b._hist["points"]) == b._hist["points"]                  # what is written loads again
