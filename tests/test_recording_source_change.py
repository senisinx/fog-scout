"""FSC-0099: who records changes (Recorder.use) between OBS and a made-up second source: what is on air keeps its source to its end,
never two at once, and the one before is asked nothing any more. Each test drives the commands of the recorder's thread itself."""
import ast
import inspect
import os
import threading
import time

import pytest

from fogscout import obsrec, obssource
from fogscout.obsrec import BUFFER, PAUSE, Named

import test_obs_requests
import test_quit_recording
from test_obs_requests import BY, ROUND, _posted

_no_clock, talk = test_obs_requests._no_clock, test_obs_requests.talk
obs, gate = test_quit_recording.obs, test_quit_recording.gate

ABLE = [(BUFFER, PAUSE), (BUFFER,), (PAUSE,), ()]


class Other:
    """Records without OBS. ``said()``: what it was asked since the last time. ``away``: why it cannot."""
    name = "own"

    def __init__(self, folder, can=(BUFFER, PAUSE), alone=lambda: True):
        self.folder, self.can, self.alone = folder, frozenset(can), alone
        self.asked, self.files, self.away, self.recording, self.buffered, self.stop_fails = [], 0, "", None, False, 0

    def said(self) -> list:
        out, self.asked[:] = list(self.asked), []
        return out

    def _ask(self, what, needs=None):
        assert needs is None or needs in self.can, what
        self.asked.append(what)

    def _file(self, name) -> str:
        self.files += 1
        path = os.path.join(self.folder, f"{name} {self.files}.mkv")
        with open(path, "wb") as f:
            f.write(b"\x1a\x45\xdf\xa3" + b"\0" * (obsrec.MIN_FILE_BYTES + 10))
        return path

    def open(self):
        if self.away:
            self._ask("away")
            raise obsrec.NotThere(self.away)
        return type("Connection", (), {"closed": False, "close": lambda c: None})()

    def stay_open(self, c):
        pass

    def ready(self, c, folder):
        return self.recording is None

    def start(self, c):
        self._ask("start")
        assert self.recording is None and self.alone(), "two at once"
        self.recording = self._file("own")

    def look(self, c, a):
        self._ask("look")

    def began(self, c, a, since):
        self._ask("began")
        return 0.0

    def pause(self, c, a, on):
        self._ask(f"pause {on}", PAUSE)
        return True

    def buffer(self, c):
        self._ask("buffer", BUFFER)
        return self.buffered

    def start_buffer(self, c):
        self._ask("start_buffer", BUFFER)
        self.buffered = True

    def stop_buffer(self, c):
        self._ask("stop_buffer", BUFFER)
        self.buffered = False

    def save_buffer(self, c, folder=None, hurry=False):
        self._ask("save_buffer", BUFFER)
        return self._file("before")

    def tracks(self, c):
        return Named(("pc", "mic"))

    saved_tracks = tracks

    def stop(self, c, a):
        self._ask("stop")
        if self.stop_fails:
            self.stop_fails -= 1
            raise obsrec.Refused("not now")
        path, self.recording = self.recording, None
        return path or ""

    def stop_beside(self, a, seconds):
        self._ask("stop_beside")
        return self.stop(None, a)

    def status(self):
        return {"state": "running", "bytes": 4711}


def _other(t, can=(BUFFER, PAUSE)) -> Other:
    return Other(t.folder, can, alone=lambda: t.obs.recording is None)


def _idle(t) -> list:
    """The idle look of the recorder's thread, with the game running: what OBS was asked."""
    t.recorder._idle_work()
    return t.said()


def _index(t) -> list:
    return obsrec.load_index(t.folder)


def test_the_source_has_a_module_of_its_own_and_every_name_stays_where_it_was():
    for name in ("ObsSource", "ObsError", "NotThere", "Refused", "AnswerLost", "BUFFER", "PAUSE", "BUFFER_OFF_CODE", "OUTPUT_SLACK_MS", "ANCHOR_MAX_S",
                 "buffer_missing", "start_shift", "_new_in"):
        assert getattr(obsrec, name) is getattr(obssource, name)
    asked = [n for n in ast.walk(ast.parse(inspect.getsource(obssource))) if isinstance(n, (ast.Import, ast.ImportFrom))]
    assert {n.module if isinstance(n, ast.ImportFrom) else n.names[0].name for n in asked} == {"__future__", "logging", "os"}


# ---- nothing is recorded
@pytest.mark.parametrize("can", ABLE)
def test_with_nothing_on_air_it_changes_at_once_and_obs_is_asked_nothing_more(talk, monkeypatch, can):
    monkeypatch.setattr(obsrec, "ANCHOR_AFTER_S", 1e9)           # else it asks when the file began as soon as a second is over
    t = talk(instant=True, pre=True, audio=True, window=True, overlay=True, overlay_file="x.png", scenes=True, scene_lobby="Lobby", scene_match="Szene",
             obs_start=True)
    t.after("game", True)
    assert t.obs.replay and "OBS" in t.recorder.status
    other, keeps = _other(t, can), BUFFER in can
    _posted(t)
    assert t.after("use", other) == ["StopReplayBuffer"] and other.said() == []                # ours
    met, connect = [], obsrec.ObsClient.connect
    others = set(threading.enumerate()) - {threading.current_thread()}      # a recorder another test left behind may still ask its OBS
    monkeypatch.setattr(obsrec.ObsClient, "connect", lambda c: threading.current_thread() in others or met.append(1) or connect(c))
    assert t.recorder.status == "" and [d["text"] for _k, d in _posted(t, "status")] == [""]
    assert obsrec.by_itself(t.recorder) and [obsrec.able(t.recorder, x) for x in (BUFFER, PAUSE)] == [x in can for x in (BUFFER, PAUSE)]
    assert _idle(t) == [] and other.said() == (["buffer", "start_buffer"] if keeps else [])
    assert t.recorder.status == "Bereit" and t.recorder.obs_ready is True
    for command, arg in (("scene", "lobby"), ("overlay", (1, 2, 3, 4)), ("audio", None), ("poll", None), ("config", obsrec.replace(t.recorder.cfg, tail_s=1)),
                         ("quality", {"video": {"outputWidth": 1920, "outputHeight": 1080}}), ("config", t.recorder.cfg)):
        assert t.after(command, arg) == _idle(t) == [], command
    other.said()
    assert t.after("start", ROUND) == [] and other.said() == (["buffer", "save_buffer"] if keeps else []) + ["start"]
    assert t.after("clip", {}) == [] and other.said() == (["buffer", "save_buffer"] if keeps else [])
    t.recorder._next_check = t.recorder._free_t = 0.0
    assert _idle(t) == [] and other.said() == ["look"] + (["buffer"] if keeps else [])
    assert t.after("rec_pause", True) == t.after("rec_pause", False) == [] and other.said() == (["pause True", "pause False"] if PAUSE in can else [])
    assert t.after("stop", {}) == [] and other.said() == ["stop"]
    assert [r.extra["own"] for r in _index(t)] == [["pc", "mic"]]
    assert t.after("game", False) == [] and other.said() == (["stop_buffer"] if keeps else [])
    assert t.after("quit") == [] and other.said() == met == []                                 # no connection either


def test_a_buffer_of_the_users_runs_on(talk):
    t = talk(instant=True, replay=True)
    t.after("game", True)
    assert t.after("use", _other(t)) == [] and t.obs.replay


@pytest.mark.parametrize("how", ["away", "refused"])
def test_a_buffer_that_cannot_be_ended_does_not_hold_the_change_up(talk, how):
    t = talk(instant=True)
    t.after("game", True)
    if how == "away":
        t.recorder.cfg.port = 1
    else:
        test_obs_requests._on(t, "StopReplayBuffer", test_obs_requests._no)
    t.after("use", _other(t))
    assert obsrec.by_itself(t.recorder) and t.after("game", False) == []


def test_without_the_game_nobody_is_asked_until_it_starts(talk):
    t = talk()
    other = _other(t)
    assert t.after("use", other) == _idle(t) == other.said() == []
    assert t.after("game", True) == [] and t.recorder.status == "Bereit" and other.said() == []       # no seconds before are wanted
    t.after("game", False)
    assert t.after("use", t.recorder.obs) == _idle(t) == []
    assert t.after("game", True) == ["GetInputList", "GetInputList"] and "OBS" in t.recorder.status


# ---- a recording is on air
MOMENTS = ["recording", "paused", "seconds after"]


def _runs(t, by, moment):
    """A recording of the source that records now; what ends it."""
    start, meta, stop, end = BY[by]
    t.after(start, meta)
    if moment == "paused":
        t.after("rec_pause", True)
    if moment == "seconds after" and by == "round":
        t.after(stop, end)
        return lambda: _over(t)
    return lambda: t.after(stop, end) + (_over(t) if by == "round" else [])


def _over(t) -> list:
    """The seconds after the round are over."""
    t.recorder._pending = (t.recorder._pending[0], 0.0)
    t.recorder._due()
    return t.said()


@pytest.mark.parametrize("can", ABLE)
@pytest.mark.parametrize("moment", MOMENTS)
@pytest.mark.parametrize("by", BY)
def test_what_obs_records_stays_with_obs_to_its_end(talk, by, moment, can):
    t = talk(instant=True, audio=True, tail_s=3600)
    t.after("game", True)
    end, other = _runs(t, by, moment), _other(t, can)
    t.said()
    assert t.after("use", other) == [] and not obsrec.by_itself(t.recorder) and t.obs.recording and other.said() == []
    assert t.after("clip", {})[:1] == ["GetReplayBufferStatus"]
    assert [a for a in end() if not a.startswith("Get")] == ["StopRecord", "StopReplayBuffer"] and t.obs.recording is None and len(_index(t)) == 1
    assert obsrec.by_itself(t.recorder) and t.recorder.active is None and not t.recorder.paused and other.recording is None
    assert "Gespeichert" in t.recorder.status or t.recorder.status == "Bereit"
    assert _idle(t) == [] and t.recorder.status == "Bereit"
    other.said()
    end = _runs(t, by, "recording")
    assert other.recording and t.said() == [] and t.recorder.active["tracks"] == Named(("pc", "mic")) and t.recorder.active["sources"] is None
    assert end() == [] and other.said()[-1] == "stop" and len(_index(t)) == 2
    assert t.after("game", False) == t.after("quit") == []


@pytest.mark.parametrize("can", ABLE)
@pytest.mark.parametrize("moment", MOMENTS)
@pytest.mark.parametrize("by", BY)
def test_what_the_other_one_records_stays_with_it_to_its_end(talk, by, moment, can):
    t = talk(instant=True, tail_s=3600)
    other = _other(t, can)
    t.after("use", other)
    t.after("game", True)
    end = _runs(t, by, moment)
    other.said()
    assert t.after("use", t.recorder.obs) == other.said() == [] and obsrec.by_itself(t.recorder) and other.recording
    end()
    assert other.said() == ["stop"] + (["stop_buffer"] if BUFFER in can else []) and not other.buffered and not obsrec.by_itself(t.recorder)
    t.said()
    t.recorder._next_check = 0.0
    _idle(t)
    assert "OBS bereit" in t.recorder.status and t.obs.replay                                  # set up, its buffer started
    end = _runs(t, by, "recording")
    assert t.obs.recording and not isinstance(t.recorder.active["tracks"], Named)
    end()
    assert len(_index(t)) == 2 and ["own" in r.extra for r in sorted(_index(t), key=lambda r: r.end)] == [True, False]
    assert t.after("game", False) == ["StopReplayBuffer"] and other.said() == []


@pytest.mark.parametrize("by", BY)
def test_obs_is_silenced_before_it_records_for_the_first_time_after_the_change(talk, by):
    """A recording that begins before the next look set OBS up; with the switches as they are now."""
    t = talk(audio=True)
    t.after("game", True)
    other = _other(t)
    t.after("use", other)
    t.after("config", obsrec.replace(t.recorder.cfg, audio_mic=False, audio_desktop=False, audio_discord=False))
    t.after("use", t.recorder.obs)
    t.said()
    asked = t.after(BY[by][0], BY[by][1])
    begun = asked.index("StartRecord")
    muted = [i for i, a in enumerate(asked) if a.startswith("SetInputMute") and a.endswith("true")]
    assert len(muted) == 3 and max(muted) < begun, asked
    _runs(t, by, "recording")
    t.after(BY[by][2], BY[by][3])
    t.said()
    t.recorder._pending = None
    assert not t.recorder._sound_due


def test_a_round_in_the_seconds_after_the_last_one_is_the_first_of_the_other_source(talk):
    t = talk(tail_s=3600)
    t.after("game", True)
    t.after("start", ROUND)
    t.after("stop", {})
    other = _other(t)
    assert t.after("use", other) == []
    assert t.after("start", dict(ROUND, t=2000.0)) == ["StopRecord"] and other.said() == ["start"] and t.recorder.active["t"] == 2000.0
    assert _idle(t) == [] and "Nimmt die Runde auf" in t.recorder.status                        # set up now, the round is still what is said


def test_an_early_recording_and_its_round_are_one(talk):
    t = talk()
    t.after("early", {"t": 1.0})
    other = _other(t)
    t.after("use", other)
    assert t.after("start", ROUND) == [] and t.obs.recording and t.recorder.active["map_id"] == "coal-tower"
    assert t.after("stop", {}) == ["StopRecord"] and other.said() == [] and obsrec.by_itself(t.recorder)


def test_the_source_told_last_counts_and_back_is_no_change(talk):
    t = talk(instant=True)
    t.after("game", True)
    t.after("start", ROUND)
    first, second = _other(t), _other(t)
    assert t.after("use", first) == t.after("use", second) == t.after("use", t.recorder.obs) == []
    assert t.after("stop", {}) == ["StopRecord"] and not obsrec.by_itself(t.recorder) and t.obs.replay
    said = t.recorder.status
    assert t.after("use", t.recorder.obs) == [] and t.recorder.status == said and t.obs.replay                # it is it already
    t.after("start", ROUND)
    t.after("use", first)
    t.after("use", second)
    assert t.after("stop", {}) == ["StopRecord", "StopReplayBuffer"]
    t.after("start", ROUND)
    assert second.recording and first.said() == []


def test_a_stop_that_fails_keeps_the_source_until_it_is_made(talk):
    t = talk()
    t.after("start", ROUND)
    other = _other(t)
    t.after("use", other)
    t.obs.stop_fails = 1
    t.after("stop", {})
    assert t.obs.recording and t.recorder.active is not None and not obsrec.by_itself(t.recorder)
    t.said()
    assert "StopRecord" in _over(t) and t.obs.recording is None and obsrec.by_itself(t.recorder) and len(_index(t)) == 1


@pytest.mark.parametrize("command", ["rec_pause", "stop"])
def test_a_recording_that_is_not_ours_any_more_ends_the_wait_too(talk, command):
    t = talk()
    t.after("start", ROUND)
    other = _other(t)
    t.after("use", other)
    t.recorder.active["seen_ms"] = 99000                                                       # ours was longer: this one is the user's
    assert t.after(command, True if command == "rec_pause" else {}) == ["GetRecordStatus"]
    assert t.obs.recording and t.recorder.active is None and obsrec.by_itself(t.recorder) and other.said() == []


# ---- the new one cannot
def test_a_source_that_cannot_is_told_and_no_other_one_records_instead(talk):
    t = talk(instant=True)
    t.after("game", True)
    other = _other(t)
    other.away = "window"
    t.after("use", other)
    _posted(t)
    assert _idle(t) == [] and _posted(t, "warn") == [] and t.recorder.status == "Wartet auf DBD"        # no error yet (test_own_source)
    t.recorder._no_window -= obsrec.WINDOW_WAIT_S
    t.recorder._next_check = 0.0
    assert _idle(t) == []
    assert [d["text"] for _k, d in _posted(t, "warn")] == ["Aufnahme nicht möglich: " + obsrec.OWN_CAUSES["window"]] and t.recorder.obs_ready is False
    t.recorder._next_check = 0.0
    assert _idle(t) == [] and _posted(t, "warn") == []                                         # once
    t.after("poll")
    [(_k, d)] = _posted(t, "obs_status")
    assert (d["connected"], d["error"]) == (False, "window")
    assert t.after("start", ROUND) == t.after("stop", {}) == t.after("rec_start", {}) == t.after("clip", {}) == []
    assert len(_posted(t, "lost")) == 1 and t.recorder.active is None and set(other.said()) == {"away"} and not t.obs.recording
    other.away, t.recorder._next_check = "", 0.0
    assert _idle(t) == [] and other.buffered and t.recorder.status == "Bereit"
    assert t.after("start", ROUND) == [] and other.recording


# ---- what is shown
def test_the_card_tells_of_the_source_that_records(talk):
    t = talk(instant=True)
    other = _other(t)

    def card():
        asked = t.after("poll")
        [(_k, d)] = _posted(t, "obs_status")
        return asked, d
    t.after("use", other)
    asked, d = card()
    assert asked == other.said() == [] and not d["connected"] and d["error"] == ""             # the game does not run
    t.after("game", True)
    _idle(t)
    asked, d = card()
    assert asked == [] and d["connected"] and d["buffer"] is True and not d["recording"] and not d["ours"]
    t.after("start", ROUND)
    t.after("rec_pause", True)
    t.after("use", t.recorder.obs)
    asked, d = card()
    assert asked == [] and (d["recording"], d["paused"], d["ours"], d["seconds"], d["bytes"], d["label"]) == (True, True, True, 5.0, 4711, "Coal Tower")
    t.after("stop", {})
    asked, d = card()
    assert asked[0] == "GetRecordStatus" and d["connected"] and not d["recording"] and d["encoder"]


def test_the_connection_to_obs_can_be_tried_without_a_word_about_its_buffer(talk):
    t = talk(pre=True, replay=True)
    other = _other(t)
    other.away = "admin"
    t.after("use", other)
    t.after("game", True)
    _posted(t)
    assert t.after("test", 1) == ["GetVersion", "GetRecordStatus"] and t.recorder.obs_ready is False           # of the other one
    [(_k, d)] = _posted(t, "status")
    assert d["obs"] and "OBS" in d["text"] and "Wiederholungspuffer" not in d["text"]


# ---- back at OBS while the game runs: its buffer is started once per start of the game (docs/regeln/obs.md)
def test_the_buffer_of_obs_is_not_started_twice_in_one_game_and_that_is_said(talk):
    t = talk(instant=True)
    t.after("game", True)
    t.after("use", _other(t))
    _idle(t)
    t.after("use", t.recorder.obs)
    _posted(t)
    assert "StartReplayBuffer" not in _idle(t) and "bis zum nächsten DBD-Start" in t.recorder.status
    t.recorder._next_check = 0.0
    assert _idle(t) == ["GetReplayBufferStatus"]
    t.after("game", False)
    assert "StartReplayBuffer" in t.after("game", True)


def test_an_obs_that_was_away_meanwhile_gets_a_start_of_its_own(talk):
    t = talk(instant=True)
    t.after("game", True)
    t.after("use", _other(t))
    port, t.recorder.cfg.port = t.recorder.cfg.port, 1
    t.after("use", t.recorder.obs)
    _posted(t)
    assert _idle(t) == [] and len(_posted(t, "warn")) == 1 and t.recorder.obs_ready is False
    t.recorder.cfg.port, t.recorder._next_check = port, 0.0
    assert "StartReplayBuffer" in _idle(t)


# ---- the end of the program
@pytest.mark.parametrize("first", ["obs", "own"])
@pytest.mark.parametrize("moment", MOMENTS)
def test_the_quit_ends_the_source_that_records(talk, first, moment):
    t = talk(instant=True, tail_s=3600)
    other = _other(t)
    if first == "own":
        t.after("use", other)
    t.after("game", True)
    _runs(t, "round", moment)
    t.said(), other.said()
    t.after("use", other if first == "obs" else t.recorder.obs)
    asked = [a for a in t.after("quit") if not a.startswith("Get")]
    assert (asked, other.said()) == ((["StopRecord", "StopReplayBuffer"], []) if first == "obs" else ([], ["stop", "stop_buffer"]))
    assert t.obs.recording is None and other.recording is None and len(_index(t)) == 1


@pytest.mark.parametrize("first", ["obs", "own"])
def test_the_quit_ends_it_beside_a_busy_recorder_too(obs, tmp_path, monkeypatch, gate, first):
    test_quit_recording._older(str(tmp_path))
    r, _told = test_quit_recording._recorder(obs, str(tmp_path), pre=False, farming_sub=True, merge=False)
    other = Other(str(tmp_path), alone=lambda: obs.recording is None)
    if first == "own":
        r.use(other)
    r.start()
    r.start_round(t=time.time(), label="Coal Tower")
    test_quit_recording._until(lambda: r._air is not None, "no recording")
    if first == "own":
        r._reachable = False                                          # it was not there a while ago
    r.use(other if first == "obs" else r.obs)
    test_quit_recording._until(lambda: r._next_source is not None)
    test_quit_recording._busy(r, gate, monkeypatch, "a rename")
    r.quit()
    test_quit_recording._until(lambda: obs.recording is None and other.recording is None, "it records on")
    assert r.is_alive()                                               # and is held still
    gate.open()
    r.join(30)
    assert not r.is_alive() and len(_index_of(tmp_path)) == 2
    assert obs.asked("StopRecord") == (first == "obs") and other.asked == ([] if first == "obs" else ["start", "stop_beside", "stop"])


def _index_of(folder) -> list:
    return obsrec.load_index(str(folder))
