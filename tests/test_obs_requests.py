"""FSC-0099: everything the recorder asks OBS, in its order, from the start of DBD to the end of the program – as it is today.
Each test drives the commands of the recorder's thread one after the other; nothing here waits for a clock."""
import json
import os
import threading
import time
from types import SimpleNamespace

import pytest

from fogscout import obsrec

import test_obsrec as base
import test_quit_recording

ROUND = {"t": 1000.0, "map_id": "coal-tower", "label": "Coal Tower", "role": "killer", "killer": "Nurse"}


@pytest.fixture(autouse=True)
def _no_clock(monkeypatch):
    """A slow computer must not change what is asked: no answer is late, nothing is saved too late, nothing is cut."""
    monkeypatch.setattr(obsrec, "TIMEOUT", 60.0)
    monkeypatch.setattr(obsrec, "LOOK_S", 60.0)
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 60.0)
    monkeypatch.setattr(obsrec, "REPLAY_POLL", 0.01)
    monkeypatch.setattr(obsrec, "EARLY_WAIT_S", 1e9)
    monkeypatch.setattr(obsrec, "rec_elapsed", lambda active, now=None: 5.0)      # the stand-in for OBS says 12.5 s
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    monkeypatch.setattr(obsrec.Recorder, "_launch_obs", lambda self: False)                      # OBS is never started here


class Talk:
    """A recorder and its OBS. ``after(command, arg)`` runs one command and gives back what OBS was asked meanwhile: per request its
    name and its values. Without other settings: no sound sources, no replay buffer, no seconds after the end."""

    def __init__(self, tmp_path, replay=False, **cfg):
        self.folder = str(tmp_path)
        self.obs = base.FakeObs(record_dir=self.folder, replay=replay)
        self.obs.start()
        cfg = {**dict(pre=False, instant=False, audio=False, tail_s=0, merge=False), **cfg}
        self.recorder, self.posted = base._recorder(self.obs, self.folder, **cfg)

    def said(self) -> list:
        out = [" ".join([kind, *(json.dumps(v, ensure_ascii=False) for v in data.values())]).replace(json.dumps(self.folder, ensure_ascii=False), "FOLDER")
               for kind, data in self.obs.requests]
        self.obs.requests.clear()
        return out

    def after(self, command, arg=None) -> list:
        self.recorder._command(command, arg)
        return self.said()


@pytest.fixture
def talk(tmp_path):
    made = []

    def start(**kw):
        made.append(Talk(tmp_path, **kw))
        return made[-1]
    yield start
    for t in made:
        t.obs.stop()


START = ["GetRecordStatus", "SetRecordDirectory FOLDER"]
# which source is on which track: asked before a recording starts and after it ended, only read
LOOK = ['GetProfileParameter "Output" "Mode"', 'GetProfileParameter "AdvOut" "RecTracks"', "GetInputList",
        'GetInputAudioTracks "Desktop-Audio"', 'GetInputAudioTracks "Fog Scout – DBD"', 'GetInputAudioTracks "Fog Scout – Discord"',
        'GetInputAudioTracks "Mic/Aux"']
SAVE = ["GetReplayBufferStatus", "GetLastReplayBufferReplay", "SaveReplayBuffer", "GetLastReplayBufferReplay"]


def _sources(first: bool) -> list:
    """The start of DBD with the sound sources: made the first time, found again afterwards."""
    out = ["GetInputList", "GetCurrentProgramScene"]
    for name, window in (("DBD", "DeadByDaylight:UnrealWindow:DeadByDaylight-Win64-Shipping.exe"),
                         ("Discord", "Discord:Chrome_WidgetWin_1:Discord.exe")):
        out += [f'CreateInput "Szene" "Fog Scout – {name}" "wasapi_process_output_capture" {{"window": "{window}", "priority": 2}} true'
                if first else 'GetSceneItemList "Szene"',
                f'GetInputPropertiesListPropertyItems "Fog Scout – {name}" "window"', f'SetInputMute "Fog Scout – {name}" false']
    out += ["GetSpecialInputs", 'SetInputMute "Desktop-Audio" true', 'SetInputMute "Mic/Aux" true']
    for name, own in (("Desktop-Audio", 0), ("Mic/Aux", 4), ("Fog Scout – DBD", 2), ("Fog Scout – Discord", 3)):
        tracks = json.dumps({str(n): n in (1, own) for n in range(1, 6)})
        out += [f'GetInputAudioTracks "{name}"', f'SetInputAudioTracks "{name}" {tracks}']
    return out + LOOK[:2] + ["GetInputList", "GetInputList"]


def test_a_round(talk):
    t = talk()
    assert t.after("game", True) == ["GetInputList", "GetInputList"]
    assert t.after("start", ROUND) == START + ["StartRecord"]
    assert t.after("relabel", {"label": "Coal Tower II"}) == t.after("mark") == []
    assert t.after("stop", {}) == ["StopRecord"]
    assert t.after("game", True) == t.after("game", False) == []


def test_a_round_with_its_own_tracks_and_the_replay_buffer(talk):
    t = talk(audio=True, instant=True)
    assert t.after("game", True) == _sources(True) + ["GetReplayBufferStatus", "StartReplayBuffer"]
    assert t.after("start", ROUND) == START + LOOK + ["StartRecord"]
    assert t.after("stop", {}) == ["StopRecord"] + LOOK
    assert t.after("game", False) == ["StopReplayBuffer"]
    assert t.after("game", True) == _sources(False) + ["GetReplayBufferStatus", "StartReplayBuffer"]


def test_a_replay_buffer_of_the_users_is_neither_started_nor_stopped(talk):
    t = talk(instant=True, replay=True)
    assert t.after("game", True) == ["GetInputList", "GetInputList", "GetReplayBufferStatus"]
    assert t.after("game", False) == []


def test_a_replay_buffer_that_does_not_start_is_asked_for_once(talk):
    t = talk(instant=True)
    t.obs.replay_fails = True
    assert t.after("game", True)[-2:] == ["GetReplayBufferStatus", "StartReplayBuffer"]
    for _ in range(3):
        t.recorder._next_check = 0.0
        t.recorder._recheck()
    assert t.said() == ["GetReplayBufferStatus"] * 3


def test_the_seconds_after_the_end_and_the_next_round_in_them(talk):
    t = talk(tail_s=3600)
    t.after("start", ROUND)
    assert t.after("stop", {}) == [] and t.obs.recording
    assert t.after("start", dict(ROUND, t=2000.0)) == ["StopRecord"] + START + ["StartRecord"]
    t.after("stop", {})
    t.recorder._pending = (t.recorder._pending[0], 0.0)                                       # the seconds are over
    t.recorder._due()
    assert t.said() == ["StopRecord"] and not t.obs.recording


def test_an_early_start_is_named_by_the_banner_without_a_request(talk):
    t = talk(audio=True, instant=True, pre=True)
    t.after("game", True)
    assert t.after("early", {"t": 900.0}) == START + LOOK + ["StartRecord"]                    # no pre-roll: it began before the round
    assert t.after("early", {"t": 950.0, "spawn": True}) == t.after("start", ROUND) == []
    assert t.after("stop", {}) == ["StopRecord"] + LOOK


def test_an_early_start_without_a_match(talk):
    t = talk()
    assert t.after("early", {"t": 900.0}) == START + ["StartRecord"]
    assert t.after("early_off") == ["StopRecord"]
    assert t.after("early_off") == []


@pytest.mark.parametrize("delay", [0, 3])
def test_the_pre_roll_is_saved_before_the_recording_starts(talk, delay):
    """OBS names the file once it is written: it is asked until then."""
    t = talk(audio=True, pre=True)
    t.after("game", True)
    t.obs.replay_delay = delay
    assert t.after("start", ROUND) == START + SAVE + ["GetLastReplayBufferReplay"] * max(0, delay - 1) + LOOK + ["StartRecord"]


def test_no_pre_roll_when_the_replay_buffer_does_not_run(talk):
    assert talk(pre=True).after("start", ROUND) == START + ["GetReplayBufferStatus", "StartRecord"]


def test_an_instant_clip_during_a_round_and_without_one(talk):
    t = talk(audio=True, instant=True)
    t.after("game", True)
    assert t.after("clip", {}) == SAVE + LOOK
    t.after("start", ROUND)
    assert t.after("clip", {}) == SAVE + LOOK and t.obs.recording
    t.obs.replay = False
    assert t.after("clip", {}) == ["GetReplayBufferStatus"]
    t.obs.replay = None                                                                       # not switched on in OBS
    assert t.after("clip", {}) == ["GetReplayBufferStatus"]


def test_a_recording_by_hand_takes_the_round_in(talk):
    t = talk(audio=True, instant=True, pre=True)
    t.after("game", True)
    assert t.after("rec_start", {}) == START + LOOK + ["StartRecord"]
    assert t.after("rec_start", {}) == t.after("start", ROUND) == t.after("stop", {}) == []
    assert t.after("rec_stop") == ["StopRecord"] + LOOK
    assert t.after("rec_stop") == []


def test_what_the_user_records_in_obs_is_left_alone(talk):
    t = talk()
    t.obs.recording = "own.mkv"
    assert t.after("start", ROUND) == t.after("rec_start", {}) == ["GetRecordStatus"]
    assert t.after("stop", {}) == t.after("rec_stop") == t.after("quit") == []
    assert t.obs.recording == "own.mkv"


def test_a_pause(talk):
    t = talk()
    assert t.after("rec_pause", True) == []
    t.after("start", ROUND)
    assert t.after("rec_pause", True) == ["GetRecordStatus", "PauseRecord"]
    assert t.after("rec_pause", True) == []
    assert t.after("rec_pause", False) == ["GetRecordStatus", "ResumeRecord"]
    t.obs.paused = True                                                                       # paused in OBS meanwhile
    assert t.after("rec_pause", True) == ["GetRecordStatus", "PauseRecord", "GetRecordStatus"]
    assert t.after("stop", {}) == ["GetRecordStatus", "StopRecord"]                            # its length is known: still ours?


def test_quitting_in_a_round(talk):
    """The tracks are not looked at any more: nothing may hold the end of the program up."""
    t = talk(audio=True, instant=True)
    t.after("game", True)
    t.after("start", ROUND)
    assert t.after("quit") == ["StopRecord", "StopReplayBuffer"]


def test_quitting_while_the_recorder_is_busy_stops_obs_only_once(talk, monkeypatch):
    monkeypatch.setattr(obsrec, "QUIT_GRACE_S", 0.01)
    monkeypatch.setattr(obsrec, "QUIT_STOP_S", 60.0)
    t = talk(instant=True)
    r = t.recorder
    t.after("game", True)
    t.after("start", ROUND)
    r._left_at = time.monotonic()
    r._leaving.set()
    beside = threading.Thread(target=r._stop_beside, daemon=True)
    beside.start()
    end = time.monotonic() + 60
    while r._stopped is None and time.monotonic() < end:
        time.sleep(0.01)
    assert t.said() == ["StopRecord"]
    assert t.after("start", ROUND) == []                                                       # nothing starts any more
    assert t.after("quit") == ["StopReplayBuffer"]
    beside.join(60)
    assert not beside.is_alive() and t.said() == [] and len(obsrec.load_index(t.folder)) == 1


def test_the_answer_to_the_stop_counts_when_the_connection_does_not_close(talk, monkeypatch):
    """Beside the recorder's thread: OBS has said where the file is, only the connection's end goes wrong."""
    t = talk()
    t.after("start", ROUND)
    real = obsrec.ObsClient.request

    class Stuck:
        def __init__(self, sock):
            self.sock = sock

        def __getattr__(self, name):
            return getattr(self.sock, name)

        def close(self):
            self.sock.close()
            raise OSError("made up")

    def request(client, kind, data=None):
        out = real(client, kind, data)
        if kind == "StopRecord":
            client._sock = Stuck(client._sock)
        return out
    monkeypatch.setattr(obsrec.ObsClient, "request", request)
    path = t.recorder._source.stop_beside(t.recorder._air, 60.0)
    assert path and t.said() == ["StopRecord"] and not t.obs.recording


def test_quitting_without_a_round(talk):
    assert talk().after("quit") == []


def test_obs_is_away_when_the_game_and_the_round_start(talk):
    t = talk(instant=True)
    port, t.recorder.cfg.port = t.obs.port, 1
    assert t.after("game", True) == t.after("start", ROUND) == t.after("stop", {}) == []
    t.recorder.cfg.port = port
    t.recorder._next_check = 0.0
    t.recorder._recheck()                                                                      # it is there now
    assert t.said() == ["GetInputList", "GetInputList", "GetReplayBufferStatus", "StartReplayBuffer"]
    t.recorder._next_check = 0.0
    t.recorder._recheck()
    assert t.said() == ["GetReplayBufferStatus"]
    assert t.after("start", ROUND) == START + ["StartRecord"]


def test_obs_goes_away_in_a_round_and_comes_back(talk):
    """The round stays ours until OBS says that nothing is recorded any more."""
    t = talk()
    t.after("start", ROUND)
    port, t.recorder.cfg.port = t.obs.port, 1
    assert t.after("stop", {}) == [] and t.recorder.active is not None
    t.recorder.cfg.port, t.obs.recording = port, None
    t.recorder._pending = (t.recorder._pending[0], 0.0)
    t.recorder._due()
    assert t.said() == ["StopRecord", "GetRecordStatus"] and t.recorder.active is None


def test_obs_is_busy_when_the_round_ends(talk):
    t = talk()
    t.after("start", ROUND)
    t.obs.stop_fails = 1
    assert t.after("stop", {}) == ["StopRecord", "GetRecordStatus"] and t.recorder.active is not None
    t.recorder._pending = (t.recorder._pending[0], 0.0)
    t.recorder._due()
    assert t.said() == ["StopRecord"] and t.recorder.active is None


# ---- a start that goes wrong: who has the recording afterwards?
BY = {"round": ("start", ROUND, "stop", {}), "by hand": ("rec_start", {}, "rec_stop", None)}
NOT_STARTED, NOT_THERE = "OBS hat die Aufnahme nicht gestartet", "OBS nicht erreichbar"


def _on_start(t, does):
    """``does(answer)`` instead of the answer to StartRecord: a changed answer, None = the connection breaks."""
    send = t.obs._send

    def instead(conn, obj):
        if obj["d"].get("requestType") == "StartRecord":
            obj = does(obj)
            if obj is None:
                raise OSError("the answer is lost")
        send(conn, obj)
    t.obs._send = instead


def _told(t) -> list:
    """What was posted, without the state of the drive."""
    out = []
    while not t.posted.empty():
        kind, data = t.posted.get_nowait()
        if kind in ("started", "saved", "lost"):
            out.append((kind, data.get("text", "").removeprefix("Die Runde wurde nicht aufgenommen: ")))
        elif data.get("err"):
            out.append(("error", ""))
    return out


@pytest.mark.parametrize("by", BY)
def test_the_answer_to_the_start_is_lost_and_obs_records(talk, by):
    """It is ours: nobody else would stop it."""
    start, meta, stop, end = BY[by]
    t = talk()
    _on_start(t, lambda answer: None)
    assert t.after(start, meta) == START + ["StartRecord", "GetRecordStatus"]
    assert t.obs.recording and t.recorder.active is not None and _told(t) == [("started", "")]
    assert t.after(stop, end) == ["StopRecord"]
    assert t.obs.recording is None and len(obsrec.load_index(t.folder)) == 1 and _told(t) == [("saved", "")]


@pytest.mark.parametrize("by", BY)
@pytest.mark.parametrize("why", ["it records nothing", "it is gone"])
def test_the_answer_to_the_start_is_lost_and_nothing_is_known_to_record(talk, by, why):
    start, meta, stop, end = BY[by]
    t = talk()

    def lost(answer):
        if why == "it is gone":
            t.recorder.cfg.port = 1
        else:
            t.obs.recording = None
    _on_start(t, lost)
    assert t.after(start, meta) == START + ["StartRecord"] + ["GetRecordStatus"] * (why == "it records nothing")
    assert t.recorder.active is None and _told(t) == [("error", "")]
    assert t.after(stop, end) == []
    assert _told(t) == ([("error", ""), ("lost", NOT_STARTED)] if by == "round" else [])


@pytest.mark.parametrize("by", BY)
def test_a_start_obs_refuses_is_not_asked_about(talk, monkeypatch, by):
    """The user began a recording of their own just before: it is theirs, although OBS records."""
    monkeypatch.setattr(base, "FakeObs", test_quit_recording.Obs)                              # a second connection is answered too
    start, meta, stop, end = BY[by]
    t = talk()

    def refused(answer):
        t.obs.recording = "own.mkv"
        answer["d"]["requestStatus"] = {"result": False, "code": 500, "comment": "The output is already running."}
        return answer
    _on_start(t, refused)
    assert t.after(start, meta) == START + ["StartRecord"]
    assert t.recorder.active is None and _told(t) == [("error", "")]
    assert t.after(stop, end) == t.after("quit") == [] and t.obs.recording == "own.mkv"
    assert _told(t) == ([("error", ""), ("lost", NOT_STARTED)] if by == "round" else [])


@pytest.mark.parametrize("by", BY)
def test_a_recording_that_runs_already_is_no_failure(talk, by):
    start, meta, stop, end = BY[by]
    t = talk()
    t.obs.recording = "own.mkv"
    assert t.after(start, meta) == ["GetRecordStatus"] and "nimmt schon auf" in t.recorder.status
    assert t.after(stop, end) == [] and _told(t) == [] and t.obs.recording == "own.mkv"


@pytest.mark.parametrize("by", BY)
def test_obs_is_away_at_the_start(talk, by):
    start, meta, stop, end = BY[by]
    t = talk()
    t.recorder.cfg.port = 1
    assert t.after(start, meta) == [] and t.recorder.active is None and _told(t) == [("error", "")]
    assert t.after(stop, end) == []
    assert _told(t) == ([("error", ""), ("lost", NOT_THERE)] if by == "round" else [])


@pytest.mark.parametrize("by", BY)
def test_an_obs_that_cannot_set_the_folder_records_all_the_same(talk, by):
    start, meta, stop, end = BY[by]
    t = talk()
    send = t.obs._send

    def old(conn, obj):
        if obj["d"].get("requestType") == "SetRecordDirectory":
            obj["d"]["requestStatus"] = {"result": False, "code": 204, "comment": "Unknown request."}
        send(conn, obj)
    t.obs._send = old
    assert t.after(start, meta) == START + ["StartRecord"] and _told(t) == [("started", "")]
    assert t.after(stop, end) == ["StopRecord"] and _told(t) == [("saved", "")]


@pytest.mark.parametrize("by", BY)
def test_a_look_at_the_tracks_that_breaks_the_connection_does_not_keep_the_recording_from_starting(talk, by):
    start, meta, stop, end = BY[by]
    t = talk(audio=True)
    t.after("game", True)
    send, broken = t.obs._send, []

    def once(conn, obj):
        if obj["d"].get("requestType") == "GetInputAudioTracks" and not broken:
            broken.append(1)
            raise OSError("the answer is lost")
        send(conn, obj)
    t.obs._send = once
    assert t.after(start, meta) == START + LOOK[:4] + ["StartRecord"] and t.recorder.active is not None
    assert t.after(stop, end) == ["StopRecord"]                                                # not known what is where: not compared


# ---- ObsSource: is what OBS records still ours?
@pytest.mark.parametrize("entry, status, after", [
    ({}, {"outputActive": True, "outputDuration": 12500}, {"seen_ms": 12500}),
    ({"seen_ms": 14500}, {"outputActive": True, "outputDuration": 12500}, {"seen_ms": 14500}),          # not much shorter: the same one
    ({"seen_ms": 14501}, {"outputActive": True, "outputDuration": 12500}, {"seen_ms": 14501, "gone": True}),
    ({"seen_ms": 9000}, {"outputActive": False, "outputDuration": 0}, {"seen_ms": 9000, "gone": True}),
    ({"seen_ms": 9000}, {}, {"seen_ms": 9000}), ({"seen_ms": 9000}, None, {"seen_ms": 9000}),           # says nothing
    ({}, {"outputActive": True, "outputDuration": True}, {})])
def test_what_a_look_says_about_our_recording(entry, status, after):
    obsrec.ObsSource.note(entry, status)
    assert entry == after


@pytest.mark.parametrize("ms, another", [(2999, True), (3000, False), (12500, False)])
def test_a_recording_never_looked_at_is_ours_when_it_is_about_as_long(monkeypatch, ms, another):
    """Ours runs for 5 s (_no_clock)."""
    class Obs:
        def request(self, kind, data=None):
            return {"outputActive": True, "outputDuration": ms}
    assert obsrec.ObsSource(None).foreign(Obs(), {"since": 1.0}, unseen=True) is another
    assert obsrec.ObsSource(None).foreign(Obs(), {"since": 1.0}) is False


@pytest.mark.parametrize("what", ["StartRecord", "StopRecord"])
@pytest.mark.parametrize("error", [obsrec.NotThere, obsrec.Refused, obsrec.AnswerLost])
def test_what_goes_wrong_at_a_start_or_a_stop_is_one_of_three(talk, what, error):
    t = talk()
    source, at = t.recorder._source, {"port": t.obs.port, "password": ""}
    send = t.obs._send

    def instead(conn, obj):
        if obj["d"].get("requestType") == what:
            t.obs.recording = "ours.mkv" if what == "StopRecord" else None
            if error is obsrec.AnswerLost:
                raise OSError("the answer is lost")
            obj["d"]["requestStatus"] = {"result": False, "code": 500, "comment": "No."}
        send(conn, obj)
    t.obs._send = instead
    if error is obsrec.NotThere:
        t.recorder.cfg.port = at["port"] = 1
    with pytest.raises(obsrec.ObsError) as e:
        if what == "StopRecord":
            source.stop_beside(at, 60.0)
        else:
            c = source.open()
            try:
                source.start(c)
            finally:
                c.close()
    assert type(e.value) is error


@pytest.mark.parametrize("seconds, each", [(1.5, 1.5), (1000.0, 60.0)])
def test_the_stop_beside_the_recorder_has_its_time_for_everything_together(monkeypatch, seconds, each):
    asked = []

    def connect(client):
        asked.append((client._until is not None, client.timeout, client.port, client.password))
        raise obsrec.ObsError("not there")
    monkeypatch.setattr(obsrec.ObsClient, "connect", connect)
    with pytest.raises(obsrec.NotThere):
        obsrec.ObsSource(None).stop_beside({"port": 7, "password": "made up"}, seconds)
    assert asked == [(True, each, 7, "made up")]


# ---- what is asked while a recording runs, about the replay buffer, and what happens when no answer comes
def _on(t, kind, does, times=1):
    """``does(answer)`` instead of the next ``times`` answers to ``kind``: a changed answer, None = the connection breaks."""
    send, left = t.obs._send, [times]

    def instead(conn, obj):
        if obj["d"].get("requestType") == kind and left[0]:
            left[0] -= 1
            obj = does(obj)
            if obj is None:
                raise OSError("the answer is lost")
        send(conn, obj)
    t.obs._send = instead


def _no(answer):
    """OBS refuses, for no reason of ours."""
    answer["d"]["requestStatus"] = {"result": False, "code": 500, "comment": "No."}
    return answer


def _posted(t, *kinds) -> list:
    out = []
    while not t.posted.empty():
        kind, data = t.posted.get_nowait()
        if kind in kinds:
            out.append((kind, data))
    return out


def _look(t) -> list:
    """The next look of the watchdog at a running recording."""
    t.recorder._free_t = 0.0
    t.recorder._watchdog()
    return t.said()


def test_a_running_recording_is_looked_at_and_its_end_is_told_once(talk):
    t = talk()
    t.after("start", ROUND)
    assert _look(t) == ["GetRecordStatus"] and t.recorder.active["seen_ms"] == 12500
    t.recorder._watchdog()
    assert t.said() == []                                                                      # not before the next look is due
    _on(t, "GetRecordStatus", lambda answer: None)
    assert _look(t) == ["GetRecordStatus"] and not t.recorder.active.get("gone")               # no answer: nothing is known
    port, t.recorder.cfg.port = t.obs.port, 1
    assert _look(t) == [] and not t.recorder.active.get("gone")
    t.recorder.cfg.port, t.obs.recording = port, None
    _posted(t)
    assert _look(t) == _look(t) == ["GetRecordStatus"] and t.recorder.active["gone"]
    assert len(_posted(t, "warn")) == 1


@pytest.mark.parametrize("by", BY)
def test_a_full_drive_starts_nothing_and_ends_what_runs(talk, monkeypatch, by):
    start, meta, stop, end = BY[by]
    t, free = talk(), [obsrec.MIN_FREE - 1]
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda path: type("Usage", (), {"total": 9 * obsrec.MIN_FREE, "used": 0, "free": free[0]})())
    assert t.after(start, meta) == [] and "fast voll" in t.recorder.status and t.after(stop, end) == []
    free[0] = obsrec.MIN_FREE
    assert t.after(start, meta) == START + ["StartRecord"] and _look(t) == ["GetRecordStatus"]
    free[0] = obsrec.MIN_FREE - 1
    assert _look(t) == ["GetRecordStatus", "StopRecord"]                                       # is it still ours? (it was looked at)
    assert t.recorder.active is None and len(obsrec.load_index(t.folder)) == 1


def _anchored(t, ago=5.0) -> list:
    """The look for the beginning of the file, ``ago`` seconds after the start; the time is held."""
    t.recorder.active["since"] = obsrec.time.time() - ago
    t.recorder._anchor()
    return t.said()


@pytest.fixture
def still(monkeypatch):
    """time.time() of the recorder does not move."""
    monkeypatch.setattr(obsrec, "time", type("Time", (), {"time": staticmethod(lambda: 50000.0), "monotonic": staticmethod(time.monotonic),
                                                          "sleep": staticmethod(time.sleep), "strftime": staticmethod(time.strftime),
                                                          "localtime": staticmethod(time.localtime)}))


def test_the_marks_move_to_where_the_file_began(talk, still):
    """OBS records for 12.5 s, the answer to the start came 5 s ago."""
    t = talk()
    t.after("start", ROUND)
    t.recorder.active.update(marks=[1.0], inputs=[(2.0, "x")], events=[(3.0, "k", "r")])
    assert _anchored(t, 0.9) == []                                                             # too early
    assert _anchored(t) == ["GetRecordStatus"]
    a = t.recorder.active
    assert (a["since"], a["marks"], a["inputs"], a["events"]) == (50000.0 - 12.5, [8.5], [(9.5, "x")], [(10.5, "k", "r")])
    assert a["seen_ms"] == 12500 and _anchored(t) == []                                        # once


def test_the_beginning_is_looked_for_three_times_at_most(talk, still):
    t = talk()
    t.after("start", ROUND)
    _on(t, "GetRecordStatus", lambda answer: None)
    assert _anchored(t) == ["GetRecordStatus"]
    port, t.recorder.cfg.port = t.obs.port, 1
    assert _anchored(t) == []
    t.recorder.cfg.port = port
    _on(t, "GetRecordStatus", _no)
    assert _anchored(t) == ["GetRecordStatus"] and _anchored(t) == []
    assert t.recorder.active["since"] == 50000.0 - 5.0 and _told(t) == [("started", "")]       # no word about it


@pytest.mark.parametrize("why", ["paused in OBS", "over", "far away"])
def test_a_beginning_that_cannot_be_told_moves_nothing(talk, still, why):
    t = talk()
    t.after("start", ROUND)
    t.obs.paused = why == "paused in OBS"
    if why == "over":
        t.obs.recording = None
    assert _anchored(t, 25.0 if why == "far away" else 5.0) == ["GetRecordStatus"]
    a = t.recorder.active
    assert not a.get("anchored") and a["since"] == 50000.0 - (25.0 if why == "far away" else 5.0) and bool(a.get("gone")) is (why == "over")


def test_after_a_pause_the_beginning_is_not_looked_for(talk, still):
    t = talk()
    t.after("start", ROUND)
    t.after("rec_pause", True)
    assert _anchored(t) == []
    t.after("rec_pause", False)
    assert _anchored(t) == []


@pytest.mark.parametrize("on", [True, False])
def test_another_recording_is_not_paused(talk, on):
    t = talk()
    t.after("start", ROUND)
    if not on:
        t.after("rec_pause", True)
    t.recorder.active["seen_ms"] = 99000                                                       # ours was longer
    assert t.after("rec_pause", on) == ["GetRecordStatus"]
    assert t.recorder.active is None and t.recorder.paused is False and "etwas anderes" in t.recorder.status and t.obs.recording
    assert t.after("stop", {}) == []


def test_the_end_of_a_recording_that_is_over_does_not_end_the_next_one(talk):
    t = talk(tail_s=1000)
    t.after("start", ROUND)
    assert t.after("stop", {}) == []                                                           # the seconds after the end
    t.recorder.active["seen_ms"] = 99000                                                       # ours was longer: this one is the user's
    assert t.after("rec_pause", True) == ["GetRecordStatus"] and t.recorder.active is None
    t.obs.recording = None
    assert t.after("rec_start", {}) == START + ["StartRecord"]
    if t.recorder._pending is not None:
        t.recorder._pending = (t.recorder._pending[0], 0.0)                                    # they are over
    t.recorder._due()
    assert t.said() == [] and t.obs.recording and t.recorder.active["manual"]


@pytest.mark.parametrize("what", ["away", "refused", "lost"])
def test_a_pause_obs_does_not_make_is_none(talk, what):
    t = talk()
    t.after("start", ROUND)
    _told(t)
    if what == "away":
        t.recorder.cfg.port = 1
    else:
        def runs_on(answer):
            t.obs.paused = False
            return _no(answer) if what == "refused" else None
        _on(t, "PauseRecord", runs_on)
    said = {"away": [], "refused": ["GetRecordStatus", "PauseRecord", "GetRecordStatus"], "lost": ["GetRecordStatus", "PauseRecord"]}
    assert t.after("rec_pause", True) == said[what]
    assert t.recorder.active.get("paused_at") is None
    assert t.recorder.paused is False and _told(t) == [("error", "")]


@pytest.mark.parametrize("at", ["GetReplayBufferStatus", "SaveReplayBuffer", "GetLastReplayBufferReplay"])
@pytest.mark.parametrize("how", ["lost", "refused"])
def test_a_round_is_recorded_when_its_pre_roll_cannot_be_saved(talk, at, how):
    """A connection that broke is noticed by the look at the tracks and opened again before the start."""
    t = talk(audio=True, pre=True, replay=True)
    t.after("game", True)
    _told(t)
    if at == "GetLastReplayBufferReplay":                                                      # the look after it, not the one before
        first = []
        _on(t, at, lambda answer: answer if not first and not first.append(1) else None if how == "lost" else _no(answer), times=2)
    else:
        _on(t, at, _no if how == "refused" else lambda answer: None)
    asked = SAVE[:{"GetReplayBufferStatus": 1, "SaveReplayBuffer": 3}.get(at, 4)] + (LOOK if how == "refused" else [])
    assert t.after("start", ROUND) == START + asked + ["StartRecord"]
    assert t.recorder.active["pre"] == "" and _told(t) == [("started", "")]
    assert t.after("stop", {}) == ["StopRecord"] + (LOOK if how == "refused" else []) and _told(t) == [("saved", "")]


@pytest.mark.parametrize("at", ["GetReplayBufferStatus", "SaveReplayBuffer", "GetLastReplayBufferReplay"])
def test_a_round_is_recorded_without_a_look_at_the_tracks_when_the_connection_broke_at_its_pre_roll(talk, at):
    t = talk(pre=True, replay=True)
    _on(t, at, lambda answer: None)
    asked = SAVE[:{"GetReplayBufferStatus": 1, "SaveReplayBuffer": 3}.get(at, 2)]
    assert t.after("start", ROUND) == START + asked + ["StartRecord"]
    assert t.obs.recording and t.recorder.active["pre"] == "" and _told(t) == [("started", "")]
    assert t.after("stop", {}) == ["StopRecord"] and _told(t) == [("saved", "")]


@pytest.mark.parametrize("how", ["lost", "refused"])
def test_what_the_buffer_was_before_need_not_be_known(talk, how):
    """Refused: the replay is saved all the same. Lost: so is the connection."""
    t = talk(instant=True, replay=True)
    _on(t, "GetLastReplayBufferReplay", _no if how == "refused" else lambda answer: None)
    assert t.after("clip", {}) == (SAVE if how == "refused" else SAVE[:2])
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [how == "refused"]


@pytest.mark.parametrize("at", ["GetReplayBufferStatus", "SaveReplayBuffer", "away"])
def test_an_instant_clip_always_gets_an_answer(talk, at):
    t = talk(instant=True, replay=True)
    if at == "away":
        t.recorder.cfg.port = 1
    else:
        _on(t, at, lambda answer: None)
    assert t.after("clip", {}) == ([] if at == "away" else SAVE[:1 if at == "GetReplayBufferStatus" else 3])
    [(_kind, d)] = _posted(t, "clip")
    assert d["ok"] is False and d["why"]


def test_a_replay_that_never_comes_is_not_the_one_from_before(talk, monkeypatch):
    """OBS names the old file for as long as it is asked."""
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 0.2)
    t = talk(instant=True, pre=True, replay=True)
    old = t.obs.last_replay
    with open(old, "wb") as fh:
        fh.write(b"old")
    t.obs.replay_delay = 10 ** 6
    asked = t.after("clip", {})
    assert asked[:4] == SAVE and set(asked[4:]) <= {"GetLastReplayBufferReplay"}
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [False] and open(old, "rb").read() == b"old"
    asked = t.after("start", ROUND)
    assert asked[:6] == START + SAVE and asked[-1] == "StartRecord" and t.recorder.active["pre"] == ""


def _slow_replay(t, steps, name="Replay long.mp4"):
    """OBS writes a big buffer: the file grows with every look, and it is named only when it is whole (``steps``: how many looks)."""
    path, left, t.saved = os.path.join(t.folder, name), [steps], 0
    t.obs.replay_delay = 10 ** 6

    def grow(answer):
        if not any(k == "SaveReplayBuffer" for k, _d in t.obs.requests[t.saved:]):
            return answer                                     # asked before the saving
        with open(path, "ab") as fh:
            fh.write(b"x" * 1000)
        left[0] -= 1
        if left[0] <= 0:
            t.obs._pending, t.obs.last_replay = None, path
        return answer
    return path, grow


@pytest.mark.parametrize("what", ["clip", "start"])
def test_a_long_buffer_is_waited_for_while_it_still_grows(talk, monkeypatch, what):
    """Test round 2.0: 448 MB took OBS 4.4 s, Fog Scout gave up after 4.0 – the clip was lost, the file stayed."""
    t = talk(instant=True, pre=True, replay=True)
    now = [1000.0]                                            # every look costs 0.5 s
    clock = SimpleNamespace(**{k: getattr(time, k) for k in ("time", "strftime", "localtime", "time_ns", "perf_counter")},
                            monotonic=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + 0.5))
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 4.0)
    monkeypatch.setattr(obsrec, "time", clock)
    path, grow = _slow_replay(t, 15)                          # 7.5 s
    _on(t, "GetLastReplayBufferReplay", grow, 10 ** 6)
    t.obs.last_replay = ""
    if what == "clip":
        t.after("clip", {})
        [(_kind, d)] = _posted(t, "clip")
        assert d["ok"] is True and now[0] - 1000.0 >= 7
    else:
        t.after("start", ROUND)
        assert t.recorder.active["pre"] == path


def test_a_buffer_that_stops_growing_is_given_up(talk, monkeypatch):
    t = talk(instant=True, replay=True)
    now = [0.0]
    clock = SimpleNamespace(**{k: getattr(time, k) for k in ("time", "strftime", "localtime", "time_ns", "perf_counter")},
                            monotonic=lambda: now[0], sleep=lambda s: now.__setitem__(0, now[0] + 0.5))
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 4.0)
    monkeypatch.setattr(obsrec, "time", clock)
    _path, grow = _slow_replay(t, 10 ** 6)
    _on(t, "GetLastReplayBufferReplay", grow, 10)             # 5 s, then nothing more comes
    t.after("clip", {})
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [False] and 6 <= now[0] <= 8
    os.remove(_path)
    _on(t, "GetLastReplayBufferReplay", grow, 10 ** 6)        # … and one that never ends
    begun = now[0]
    t.after("clip", {})
    assert [d["ok"] for _k, d in _posted(t, "clip")][-1] is False and 29 <= now[0] - begun <= 32
    os.remove(_path)
    _on(t, "GetLastReplayBufferReplay", grow, 10 ** 6)        # … and a round begins meanwhile: it does not wait for the clip that long
    begun = now[0]
    t.recorder.cmds.put(("start", ROUND))
    assert t.recorder._save_replay(t.recorder._client()) == "" and 9 <= now[0] - begun <= 12
    t.recorder.cmds.get_nowait()
    os.remove(_path)
    _on(t, "GetLastReplayBufferReplay", grow, 10 ** 6)        # … and the program is quit meanwhile: it waits for OBS only so long
    begun, t.recorder._left_at = now[0], now[0]
    t.recorder._leaving.set()
    assert t.recorder._save_replay(t.recorder._client()) == "" and now[0] - begun <= 3


def test_a_replay_named_by_the_event_is_taken_too(talk):
    t = talk(instant=True, replay=True)
    new = t.folder + "/Replay_event.mkv"

    def event(answer):
        with open(new, "wb") as fh:
            fh.write(b"new")
        t.obs._pending = None
        t.obs.last_replay = ""
        t.obs.__class__._send(conns[-1], {"op": 5, "d": {"eventType": "ReplayBufferSaved", "eventData": {"savedReplayPath": new}}})
        return answer
    conns, serve = [], t.obs.serve
    t.obs.serve = lambda conn: conns.append(conn) or serve(conn)
    _on(t, "SaveReplayBuffer", event)
    assert t.after("clip", {}) == SAVE and [d["ok"] for _k, d in _posted(t, "clip")] == [True]


def test_a_replay_is_waited_for_until_its_file_is_there(talk):
    """OBS may name the new file before it has written it."""
    t = talk(instant=True, replay=True)
    new, looks = t.folder + "/Replay_late.mkv", []

    def late(answer):
        looks.append(1)
        if len(looks) > 1:                                                                     # the first look is the one before
            answer["d"]["responseData"] = {"savedReplayPath": new}
        if len(looks) == 4:
            with open(new, "wb") as fh:
                fh.write(b"new")
        return answer
    _on(t, "GetLastReplayBufferReplay", late, times=4)
    t.obs.replay_delay = 10 ** 6
    assert t.after("clip", {}) == SAVE + ["GetLastReplayBufferReplay"] * 2
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [True]


def _users_replay(t, folder="") -> str:
    """The replay the user saved a moment ago: OBS names it for as long as ours is not written."""
    old = (folder or t.folder) + "/Replay_old.mkv"
    with open(old, "wb") as fh:
        fh.write(b"old")
    t.obs.last_replay = old
    return old


@pytest.mark.parametrize("what", ["clip", "start"])
def test_a_replay_that_was_there_before_is_not_ours(talk, what):
    """OBS does not say which one was the last: ours is the one whose file was not there when it was asked for."""
    t = talk(instant=True, pre=True, replay=True)
    old = _users_replay(t)
    t.obs.replay_delay = 3
    _on(t, "GetLastReplayBufferReplay", _no)
    asked = SAVE + ["GetLastReplayBufferReplay"] * 2
    assert t.after(what, ROUND) == (asked if what == "clip" else START + asked + ["StartRecord"])
    if what == "clip":
        assert [d["ok"] for _k, d in _posted(t, "clip")] == [True] and not os.path.exists(t.folder + "/Replay_1.mkv")
    else:
        assert os.path.basename(t.recorder.active["pre"]) == "Replay_1.mkv"
    assert open(old, "rb").read() == b"old"


@pytest.mark.parametrize("why", ["never", "event", "elsewhere", "unread"])
def test_a_replay_that_may_be_the_users_is_left_alone(talk, tmp_path_factory, monkeypatch, why):
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 0.2)
    t = talk(instant=True, replay=True)
    old = _users_replay(t, str(tmp_path_factory.mktemp("elsewhere")) if why == "elsewhere" else "")
    t.obs.replay_delay = 10 ** 6
    conns, serve, listdir = [], t.obs.serve, os.listdir
    t.obs.serve = lambda conn: conns.append(conn) or serve(conn)

    def refused(answer):
        if why == "event":                                                                     # it was saved right then
            t.obs.__class__._send(conns[-1], {"op": 5, "d": {"eventType": "ReplayBufferSaved", "eventData": {"savedReplayPath": old}}})
        return _no(answer)
    _on(t, "GetLastReplayBufferReplay", refused)
    if why == "unread":
        def unread(path="."):
            if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(t.folder)):
                raise PermissionError(path)
            return listdir(path)
        monkeypatch.setattr(os, "listdir", unread)
    asked = t.after("clip", {})
    assert asked[:4] == SAVE and set(asked[4:]) <= {"GetLastReplayBufferReplay"}
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [False] and open(old, "rb").read() == b"old"


@pytest.mark.parametrize("when", ["before", "then", "named, then"])
@pytest.mark.parametrize("ours", [True, False])
def test_a_replay_the_user_saved_a_moment_before_is_not_ours(talk, monkeypatch, when, ours):
    """OBS tells of it while F8 asks its first questions, or writes on it still when ours is asked for. It was cut and deleted."""
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 0.5)
    t = talk(instant=True, replay=True)
    old = _users_replay(t)
    conns, serve, t.obs.replay_delay = [], t.obs.serve, 3 if ours else 10 ** 6
    t.obs.serve = lambda conn: conns.append(conn) or serve(conn)
    if when == "then":
        t.obs.last_replay = ""

    def told(answer):
        t.obs.__class__._send(conns[-1], {"op": 5, "d": {"eventType": "ReplayBufferSaved", "eventData": {"savedReplayPath": old}}})
        return answer
    _on(t, "GetReplayBufferStatus" if when == "before" else "SaveReplayBuffer", told)
    t.after("clip", {})
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [ours] and open(old, "rb").read() == b"old"
    assert not os.path.exists(t.folder + "/Replay_1.mkv")


@pytest.mark.parametrize("ours", [True, False])
def test_such_a_replay_is_not_put_before_a_round_either(talk, monkeypatch, ours):
    monkeypatch.setattr(obsrec, "REPLAY_WAIT", 0.5)
    t = talk(pre=True, replay=True)
    old = _users_replay(t)
    conns, serve, t.obs.replay_delay = [], t.obs.serve, 3 if ours else 10 ** 6
    t.obs.serve = lambda conn: conns.append(conn) or serve(conn)

    def told(answer):
        t.obs.__class__._send(conns[-1], {"op": 5, "d": {"eventType": "ReplayBufferSaved", "eventData": {"savedReplayPath": old}}})
        return answer
    _on(t, "SaveReplayBuffer", told)
    t.after("start", ROUND)
    assert os.path.basename(t.recorder.active["pre"]) == ("Replay_1.mkv" if ours else "") and open(old, "rb").read() == b"old"


def test_a_replay_written_over_the_last_one_is_ours(talk):
    """OBS set to one name for every replay: the path stays, the file is another."""
    t = talk(instant=True, replay=True)
    old = _users_replay(t)
    t.obs.replay_delay = 10 ** 6
    conns, serve = [], t.obs.serve
    t.obs.serve = lambda conn: conns.append(conn) or serve(conn)

    def over(answer):
        with open(old, "wb") as fh:
            fh.write(b"ours, longer")
        t.obs.__class__._send(conns[-1], {"op": 5, "d": {"eventType": "ReplayBufferSaved", "eventData": {"savedReplayPath": old}}})
        return answer
    _on(t, "SaveReplayBuffer", over)
    t.after("clip", {})
    assert [d["ok"] for _k, d in _posted(t, "clip")] == [True]


def _again(t) -> list:
    """The next look while DBD runs."""
    t.recorder._next_check = 0.0
    t.recorder._recheck()
    return t.said()


def test_a_replay_buffer_that_is_not_wanted_or_not_set_up_is_not_started(talk):
    t = talk(instant=True, buffer_auto=False)
    assert t.after("game", True) == ["GetInputList", "GetInputList"] and _again(t) == []
    t = talk(instant=True, replay=None)
    assert t.after("game", True)[2:] == ["GetReplayBufferStatus"] and "Wiederholungspuffer" in t.recorder.status
    assert _again(t) == ["GetReplayBufferStatus"] and t.after("game", False) == []


@pytest.mark.parametrize("how", ["lost", "refused"])
def test_a_start_of_the_buffer_that_goes_wrong_is_not_repeated_and_the_buffer_not_ours(talk, how):
    t = talk(instant=True)
    _on(t, "StartReplayBuffer", _no if how == "refused" else lambda answer: None)
    t.obs.replay_fails = True
    assert t.after("game", True)[2:] == ["GetReplayBufferStatus", "StartReplayBuffer"] and "bereit" in t.recorder.status
    assert _again(t) == _again(t) == ["GetReplayBufferStatus"]
    assert t.after("game", False) == []


def test_a_buffer_the_user_starts_after_ours_was_refused_is_theirs(talk):
    t = talk(instant=True)
    _on(t, "StartReplayBuffer", _no)
    t.obs.replay_fails = True
    t.after("game", True)
    t.obs.replay = True
    assert _again(t) == ["GetReplayBufferStatus"]
    assert t.after("game", False) == [] and t.obs.replay


def test_a_buffer_the_user_starts_after_ours_ended_is_theirs(talk):
    t = talk(instant=True)
    assert t.after("game", True)[2:] == ["GetReplayBufferStatus", "StartReplayBuffer"]
    assert _again(t) == ["GetReplayBufferStatus"]
    t.obs.replay = False                                                                       # stopped in OBS
    assert _again(t) == ["GetReplayBufferStatus"]
    t.obs.replay = True
    assert _again(t) == ["GetReplayBufferStatus"]
    assert t.after("game", False) == [] and t.obs.replay


def test_an_obs_that_was_restarted_gets_one_start_of_its_own(talk):
    t = talk(instant=True)
    t.after("game", True)
    port, t.recorder.cfg.port = t.obs.port, 1
    assert _again(t) == []
    t.recorder.cfg.port, t.obs.replay = port, False
    assert _again(t)[2:] == ["GetReplayBufferStatus", "StartReplayBuffer"]
    port, t.recorder.cfg.port = t.obs.port, 1
    assert _again(t) == []
    t.recorder.cfg.port = port
    assert _again(t)[2:] == ["GetReplayBufferStatus"] and t.after("game", False) == []         # one that runs by then is not ours


@pytest.mark.parametrize("how", ["lost", "refused", "away"])
def test_a_buffer_that_cannot_be_stopped_is_no_failure(talk, how):
    t = talk(instant=True)
    t.after("game", True)
    _told(t)
    if how == "away":
        t.recorder.cfg.port = 1
    else:
        _on(t, "StopReplayBuffer", _no if how == "refused" else lambda answer: None)
    assert t.after("game", False) == ([] if how == "away" else ["StopReplayBuffer"]) and _told(t) == []
    assert t.after("quit") == []


# ---- a source that cannot do everything (ObsSource.can)
def _cannot(t, *what):
    t.recorder._source.can = t.recorder._source.can - set(what)


def test_obs_can_do_everything_there_is():
    assert obsrec.ObsSource.can == {obsrec.BUFFER, obsrec.PAUSE}


def test_a_source_without_a_pause_is_not_asked_for_one(talk):
    t = talk()
    _cannot(t, obsrec.PAUSE)
    assert t.after("rec_pause", True) == [] and "Keine Aufnahme" in t.recorder.status
    t.after("start", ROUND)
    before = dict(t.recorder.active)
    assert t.after("rec_pause", True) == [] and t.recorder.status == "Diese Aufnahme lässt sich nicht pausieren."
    assert t.recorder.active == before and not t.recorder.paused and not _posted(t, "paused")
    assert t.after("stop", {}) == ["StopRecord"]


def test_a_source_that_keeps_nothing_before_a_recording_is_not_asked_for_it(talk):
    """Neither set up nor looked at, no pre-roll – and F8 gets an answer."""
    t = talk(instant=True, pre=True)
    _cannot(t, obsrec.BUFFER)
    assert t.after("game", True) == ["GetInputList", "GetInputList"] and _again(t) == []
    t.obs.replay = True
    assert t.after("start", ROUND) == START + ["StartRecord"] and t.recorder.active["pre"] == ""
    assert t.after("clip", {}) == [] and [(d["ok"], d["why"]) for _k, d in _posted(t, "clip")] == [(False, "mit dieser Aufnahme gibt es keine Sofort-Clips")]
    assert t.after("stop", {}) == ["StopRecord"] and t.after("game", False) == []


@pytest.mark.parametrize("ask", [
    lambda s, c: s.buffer(c), lambda s, c: s.start_buffer(c), lambda s, c: s.stop_buffer(c), lambda s, c: s.save_buffer(c), lambda s, c: s.look(c, {}),
    lambda s, c: s.began(c, {}, 1.0), lambda s, c: s.pause(c, {}, True)], ids=["buffer", "start_buffer", "stop_buffer", "save_buffer", "look", "began", "pause"])
@pytest.mark.parametrize("code, error", [(None, obsrec.AnswerLost), (500, obsrec.Refused)])
def test_everything_that_is_asked_goes_wrong_in_the_same_three_ways(ask, code, error):
    class Obs:
        events = []

        def request(self, kind, data=None):
            raise obsrec.ObsError("no", code)
    with pytest.raises(error) as e:
        ask(obsrec.ObsSource(None), Obs())
    assert type(e.value) is error and str(e.value) == "no" and e.value.code == code


def test_a_connection_that_was_closed_is_opened_again_or_nobody_is_there():
    class Obs:
        closed, asked = True, 0

        def connect(self):
            self.asked += 1
            if self.asked > 1:
                raise obsrec.ObsError("gone")
    c = Obs()
    obsrec.ObsSource.stay_open(c)
    with pytest.raises(obsrec.NotThere, match="gone"):
        obsrec.ObsSource.stay_open(c)
    c.closed = False
    obsrec.ObsSource.stay_open(c)
    assert c.asked == 2
