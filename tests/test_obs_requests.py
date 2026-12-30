"""FSC-0099: everything the recorder asks OBS, in its order, from the start of DBD to the end of the program – as it is today.
Each test drives the commands of the recorder's thread one after the other; nothing here waits for a clock."""
import json
import threading
import time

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
