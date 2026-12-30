"""FSC-0099: everything the recorder asks OBS, in its order, from the start of DBD to the end of the program – as it is today.
Each test drives the commands of the recorder's thread one after the other; nothing here waits for a clock."""
import json
import threading
import time

import pytest

from fogscout import obsrec

import test_obsrec as base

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
        out = [" ".join([kind, *(json.dumps(v, ensure_ascii=False) for v in data.values())]).replace(json.dumps(self.folder), "FOLDER")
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
