"""FSC-0100: Fog Scout's own profile and its own scene collection in OBS (obsown, Recorder._own_…). Every OBS in here is made up:
an imitation with profiles, collections and outputs that behaves like OBS 33 where it matters. No OBS runs, no file of OBS is read."""
import contextlib
import copy
import json
import pathlib
import queue
import threading
import time

import pytest
from test_obsrec import FakeObs

from fogscout import obsown, obsrec, recquality, sysinfo
from fogscout.obsown import (AWAY, BACK, BUSY, CHOSEN, DISK, FAILED, GONE, HELD, INSIDE, LATER, MISSING, OTHER, OUTSIDE, READY, STAYS, Own, State)

HOME = ("Main", "My scenes")
OURS = ("Fog Scout", "Fog Scout")
MOVES = ("SetCurrentProfile", "SetCurrentSceneCollection", "CreateProfile", "CreateSceneCollection")
READS = ("GetProfileList", "GetSceneCollectionList", "GetRecordStatus", "GetStreamStatus", "GetVirtualCamStatus",
         "GetReplayBufferStatus", "GetProfileParameter")
CAMERA = {"Camera": {"muted": False}}


class Obs(FakeObs):
    """FakeObs with profiles and scene collections. As OBS: a value counts for the outputs only when OBS comes into the profile,
    an encoder it has not got becomes the processor's then, and while a collection is changed it answers "not ready"."""

    def __init__(self, record_dir, inputs=(), encoders=("nvenc", "x264")):
        self.at = list(HOME)
        self.made = []                                          # the profiles and collections made here on a request: ours
        self.profiles = {HOME[0]: {}}
        self.collections = {HOME[1]: {"inputs": {}, "scenes": {}}}
        self.videos = {HOME[0]: {}}
        self.stream, self.cam = False, None
        self.encoders, self.wait = encoders, 0
        self.moved_busy, self.count, self.at_request = [], 0, None
        super().__init__(record_dir=str(record_dir))
        self.profile = {("Output", "Mode"): "Advanced", ("AdvOut", "RecTracks"): "31", ("Audio", "SampleRate"): "44100",
                        ("Audio", "ChannelSetup"): "Mono"}
        self.inputs = dict({"Desktop-Audio": {"muted": False}, "Mic/Aux": {"muted": False}}, **copy.deepcopy(dict(inputs)))
        self.replay = None

    profile = property(lambda s: s.profiles[s.at[0]], lambda s, v: s.profiles.__setitem__(s.at[0], v))
    video = property(lambda s: s.videos[s.at[0]], lambda s, v: s.videos.__setitem__(s.at[0], v))
    inputs = property(lambda s: s.collections[s.at[1]]["inputs"], lambda s, v: s.collections[s.at[1]].__setitem__("inputs", v))
    scenes = property(lambda s: s.collections[s.at[1]]["scenes"], lambda s, v: s.collections[s.at[1]].__setitem__("scenes", v))

    @property
    def busy(self):
        return bool(self.recording or self.stream or self.cam or self.replay)

    def users(self):
        """Everything that is the user's, to compare it afterwards – also what has a name like ours and was not made on our request."""
        return copy.deepcopy([(k, v) for part in (self.profiles, self.collections, self.videos) for k, v in part.items()
                              if not any(v is m for m in self.made)])

    def come_into(self, name):
        self.at[0] = name
        if self.profile.get(("SimpleOutput", "RecEncoder"), "x264") not in self.encoders:
            self.profile[("SimpleOutput", "RecEncoder")] = "x264"
        if not self.replay:
            self.replay = False if self.profile.get(("SimpleOutput", "RecRB")) == "true" else None

    def more(self, kind, data):
        self.count += 1
        if self.at_request is not None:
            said = self.at_request(self.count, kind)
            if said is not None:
                return said, {}
        if kind in MOVES and self.busy:
            self.moved_busy.append(kind)
        if self.wait and kind.startswith("Get"):
            self.wait -= 1
            return 207, {}
        if kind == "GetProfileList":
            return 100, {"currentProfileName": self.at[0], "profiles": list(self.profiles)}
        if kind == "GetSceneCollectionList":
            return 100, {"currentSceneCollectionName": self.at[1], "sceneCollections": list(self.collections)}
        if kind == "GetStreamStatus":
            return 100, {"outputActive": self.stream}
        if kind == "GetVirtualCamStatus":
            return (604, {}) if self.cam is None else (100, {"outputActive": self.cam})
        if kind == "CreateProfile":
            name = data["profileName"]
            if name in self.profiles:
                return 601, {}
            self.profiles[name] = {}
            self.videos[name] = {"baseWidth": 1920, "baseHeight": 1080, "outputWidth": 1280, "outputHeight": 720,
                                 "fpsNumerator": 30, "fpsDenominator": 1}
            self.made += [self.profiles[name], self.videos[name]]
            self.come_into(name)
            return 100, {}
        if kind == "SetCurrentProfile":
            if data["profileName"] not in self.profiles:
                return 600, {}
            self.come_into(data["profileName"])
            return 100, {}
        if kind in ("CreateSceneCollection", "SetCurrentSceneCollection"):
            name, new = data["sceneCollectionName"], kind.startswith("Create")
            if new == (name in self.collections):
                return 601 if new else 600, {}
            if new:
                self.collections[name] = {"inputs": {}, "scenes": {}}
                self.made.append(self.collections[name])
            self.at[1], self.wait = name, 2
            return 100, {}
        if kind == "GetInputSettings" and data["inputName"] not in self.inputs:
            return 600, {}
        if kind == "GetSpecialInputs":
            return 100, {k: n for k, n in (("desktop1", "Desktop-Audio"), ("mic1", "Mic/Aux")) if n in self.inputs}
        return None


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(obsown, "POLL_S", 0.001)
    monkeypatch.setattr(obsown, "ARRIVE_S", 0.2)
    monkeypatch.setattr(sysinfo, "card_names", lambda: ["NVIDIA GeForce RTX 4070"])
    monkeypatch.setattr(obsrec, "_top_windows", lambda: [("OBS 33.0.3 - Profil: X", "Qt")])
    monkeypatch.setattr(obsrec, "SIZE_S", 0)
    monkeypatch.setattr(obsrec, "_picture_size", lambda _screen: (2560, 1440))


@pytest.fixture
def make_obs(tmp_path):
    made = []

    def make(**kw):
        made.append(Obs(tmp_path, **kw))
        made[-1].start()
        return made[-1]
    yield make
    for o in made:
        o.stop()


@pytest.fixture
def fresh(make_obs):
    """OBS is there for nothing else."""
    return make_obs()


@pytest.fixture
def shared(make_obs):
    """The user has a source of their own in it."""
    return make_obs(inputs=CAMERA)


class Line:
    """One request as FakeObs.serve reads it from a socket, without one: thousands of them in a moment."""

    def __init__(self, *messages):
        self.messages, self.said = list(messages), []

    def recv(self, _n):
        return b"GET / HTTP/1.1\r\nSec-WebSocket-Key: x\r\n\r\n"

    def sendall(self, _data):
        pass

    settimeout = close = lambda *_a: None


@pytest.fixture
def near(monkeypatch, make_obs):
    """The recorder's own client, but its messages go to the made-up OBS directly. For the tests that go through every single request;
    all the others here talk over 127.0.0.1."""
    there = {}

    class Near(obsrec.ObsClient):
        def connect(self):
            if self.port not in there or there[self.port].stop_flag:
                raise obsrec.ObsError("not there")
            self._sock, self._said = Line(), []
            return self

        def _send(self, obj):
            self._sock_or_fail()
            line = Line({"op": 1, "d": {}}, json.loads(json.dumps(obj)))
            try:
                there[self.port].serve(line)
            except OSError:                                     # after its last message, or a connection the test cuts
                pass
            self._said = [m for m in line.said if m["op"] == 7]

        def _read(self):
            if not self._said:
                raise obsrec.ObsError("cut")
            return json.loads(json.dumps(self._said.pop()))

    def read(obs, conn):
        if not conn.messages:
            raise OSError("closed")
        return conn.messages.pop(0)
    monkeypatch.setattr(Obs, "_read", read)
    monkeypatch.setattr(Obs, "_send", lambda obs, conn, obj: conn.said.append(obj))
    monkeypatch.setattr(obsrec, "ObsClient", Near)
    monkeypatch.setattr(obsown, "POLL_S", 0)
    monkeypatch.setattr(obsown.fsops, "write_atomic", lambda path, data: pathlib.Path(path).write_bytes(data))     # waits for no disk

    def make(**kw):
        obs = make_obs(**kw)
        there[obs.port] = obs
        return obs
    return make


def recorder(obs, tmp_path, **kw):
    """Fog Scout as it starts: its file is the one an earlier start left."""
    posted = queue.Queue()
    r = obsrec.Recorder(lambda kind, **d: posted.put((kind, d)), own=str(tmp_path / obsown.FILE))
    r.cfg = obsrec.Config(on=True, port=obs.port, folder=str(tmp_path), **kw)
    r.posted = posted
    return r


@contextlib.contextmanager
def without_obs(r):
    """Nobody answers (test_an_obs_that_is_not_there asks a port with nobody behind it: Windows takes two seconds for that)."""
    def nobody():
        raise obsrec.ObsError("not there")
    r._client = nobody
    yield
    del r._client


def said(r) -> list:
    out = []
    while not r.posted.empty():
        kind, d = r.posted.get()
        if kind == "obs_own":
            out.append(d["what"])
    return out


def look(r):
    """The idle look, now."""
    r._own_next = 0.0
    r._own_due()


def moves(obs, since=0):
    return [(k, next(iter(d.values()))) for k, d in obs.requests[since:] if k in MOVES]


def stored(tmp_path) -> State:
    path = tmp_path / obsown.FILE
    return obsown.read_state(path.read_bytes()) if path.exists() else State()


def forget(tmp_path):
    (tmp_path / obsown.FILE).unlink(missing_ok=True)


# ------------------------------------------------------------------ made
def test_ours_are_made_filled_and_tried_out(fresh, tmp_path):
    before = fresh.users()
    r = recorder(fresh, tmp_path, clip_s=60)
    r._command("own_make", None)
    assert said(r) == [STAYS]
    assert moves(fresh) == [("CreateProfile", "Fog Scout"), ("CreateSceneCollection", "Fog Scout"),
                            ("SetCurrentProfile", "Main"), ("SetCurrentProfile", "Fog Scout")]      # away and back
    assert fresh.at == list(OURS) and fresh.replay is False and not fresh.moved_busy
    assert {k for k, _d in fresh.requests} == {*READS, *MOVES[:1], *MOVES[2:], "GetInputList", "GetSpecialInputs", "GetVideoSettings",
                                               "SetProfileParameter", "SetVideoSettings", "GetCurrentProgramScene", "GetInputSettings",
                                               "GetSceneItemList", "CreateInput", "SetSceneItemTransform"}          # docs/regeln/obs.md
    assert [(n, i["inputKind"]) for n, i in fresh.inputs.items()] == [(obsrec.WINDOW_SOURCE, "window_capture")]
    assert fresh.inputs[obsrec.WINDOW_SOURCE]["inputSettings"][obsown.KEY] == stored(tmp_path).mark
    assert fresh.scenes["Szene"][0]["transform"]["boundsWidth"] == 2560
    mark = stored(tmp_path).mark
    assert len(mark) == 32 and fresh.profiles["Fog Scout"] == {
        ("FogScout", "Setup"): mark, ("Audio", "SampleRate"): "44100", ("Audio", "ChannelSetup"): "Mono",
        ("Output", "Mode"): "Simple", ("SimpleOutput", "RecQuality"): "HQ", ("SimpleOutput", "RecTracks"): "31",
        ("SimpleOutput", "RecRB"): "true", ("SimpleOutput", "RecRBTime"): "70", ("SimpleOutput", "RecRBSize"): "580",
        ("SimpleOutput", "RecEncoder"): "nvenc"}
    assert fresh.video == {"baseWidth": 2560, "baseHeight": 1440, "outputWidth": 2560, "outputHeight": 1440,
                           "fpsNumerator": 60, "fpsDenominator": 1}
    assert fresh.users() == before
    assert stored(tmp_path) == State("Fog Scout", "Fog Scout", mark, HOME, True, True, "in", False, True, (2560, 1440))


def test_an_obs_with_something_else_in_it_goes_back_at_once(shared, tmp_path):
    before = shared.users()
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [READY] and tuple(shared.at) == HOME and shared.users() == before
    assert stored(tmp_path).place == "out" and not stored(tmp_path).half


def test_an_encoder_obs_does_not_have_is_no_failure(make_obs, tmp_path):
    obs = make_obs(encoders=("x264",))
    r = recorder(obs, tmp_path)
    r._command("own_make", None)
    assert said(r) == [STAYS] and obs.profile[("SimpleOutput", "RecEncoder")] == "x264"


def test_sound_obs_brings_along_is_muted_in_ours(fresh, tmp_path):
    r = recorder(fresh, tmp_path)
    was = fresh.more

    def more(kind, data):
        said_ = was(kind, data)
        if kind == "CreateSceneCollection":
            fresh.inputs.update({"Desktop-Audio": {"muted": False}, "Mic/Aux": {"muted": False}})
        return said_
    fresh.more = more
    r._command("own_make", None)
    assert {n: i["muted"] for n, i in fresh.inputs.items()} == {"Desktop-Audio": True, "Mic/Aux": True, obsrec.WINDOW_SOURCE: False}


@pytest.mark.parametrize("name", ["Fog Scout", "fog scout"])
def test_a_name_that_is_there_already_is_not_ours(shared, tmp_path, name):
    shared.profiles[name], shared.videos[name] = {("Output", "Mode"): "Advanced"}, {}
    shared.collections[name] = {"inputs": dict(CAMERA), "scenes": {}}
    theirs = copy.deepcopy((shared.profiles[name], shared.collections[name]))
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    assert shared.at == ["Fog Scout 2", "Fog Scout 2"]
    assert (shared.profiles[name], shared.collections[name]) == theirs
    assert not any(name in m for m in moves(shared))


def test_a_profile_without_our_mark_is_never_written_to(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    shared.profiles["Fog Scout"] = {("Output", "Mode"): "Advanced"}          # deleted in OBS, and one of the user's has the name
    r._command("game", True)
    assert said(r)[-1] == MISSING and tuple(shared.at) == HOME
    r._command("game", False)
    r._command("own_make", None)
    assert said(r)[-1] == READY and stored(tmp_path).profile == "Fog Scout 2"
    assert shared.profiles["Fog Scout"] == {("Output", "Mode"): "Advanced"}


def test_values_obs_does_not_take_are_a_failure(shared, tmp_path):
    before, was = shared.users(), shared.more

    def more(kind, data):
        said_ = was(kind, data)
        if kind == "SetCurrentProfile" and data["profileName"] == "Fog Scout":
            shared.profile[("SimpleOutput", "RecTracks")] = "1"
        return said_
    shared.more = more
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [FAILED] and tuple(shared.at) == HOME and shared.users() == before and not stored(tmp_path).made


def test_an_obs_without_a_buffer_in_ours_is_a_failure(shared, tmp_path):
    shared.at_request = lambda n, kind: 604 if kind == "GetReplayBufferStatus" else None
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [FAILED] and tuple(shared.at) == HOME and not stored(tmp_path).made


def test_a_profile_obs_refused_is_not_called_ours(shared, tmp_path):
    shared.at_request = lambda n, kind: 702 if kind == "CreateProfile" else None
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [FAILED] and (stored(tmp_path).profile, stored(tmp_path).mark) == ("", "")


def test_a_click_that_failed_leaves_ours_for_the_next_game(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    r._command("game", False)
    shared.replay = False
    shared.at[1] = HOME[1]                                      # half way out by the user's own hand
    shared.at_request = lambda n, kind: 702 if kind == "GetSpecialInputs" else None
    r._command("own_make", None)
    shared.at_request = None
    assert said(r)[-1] == FAILED and tuple(shared.at) == HOME and stored(tmp_path).place == "out"
    shared.replay = None
    r._command("game", True)
    assert said(r)[-1] == INSIDE and tuple(shared.at) == OURS


def test_nothing_is_asked_while_fog_scout_records(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    r._command("game", False)
    r.active, n = {"by hand": True}, len(shared.requests)
    look(r)
    assert len(shared.requests) == n and tuple(shared.at) == OURS
    r.active, shared.replay = None, False
    look(r)
    assert tuple(shared.at) == HOME


def test_what_cannot_be_kept_is_not_begun(shared, tmp_path, monkeypatch):
    def full(path, data):
        raise OSError("disk full")
    monkeypatch.setattr(obsown.fsops, "write_atomic", full)
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [DISK] and not moves(shared) and "SetProfileParameter" not in [k for k, _d in shared.requests]


def test_with_fog_scout_recording_by_itself_there_is_none(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._source = type("Own", (), {"name": "own", "can": frozenset()})()
    r._command("own_make", None)
    assert said(r) == [OTHER] and not shared.requests


def test_an_obs_that_is_not_there(tmp_path, fresh):
    """Nothing was done in OBS: what counted before the click counts again."""
    r = recorder(fresh, tmp_path)
    r.cfg.port = 1
    r._command("own_make", None)
    assert said(r) == [AWAY] and stored(tmp_path) == State() and not fresh.requests
    r.own.want()
    r._command("own_want", True)
    r._command("own_make", None)
    assert said(r) == [AWAY] and stored(tmp_path) == State(wanted=True)


# ------------------------------------------------------------------ with DBD, and after it
def test_obs_goes_in_with_dbd_and_back_when_its_buffer_has_ended(shared, tmp_path):
    before = shared.users()
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    n = len(shared.requests)
    r._command("game", True)
    assert tuple(shared.at) == OURS and shared.replay is True and stored(tmp_path).place == "in"
    assert moves(shared, n) == [("SetCurrentProfile", "Fog Scout"), ("SetCurrentSceneCollection", "Fog Scout")]
    r._command("game", False)
    shared.replay = True                                        # it is still being ended
    look(r)
    assert tuple(shared.at) == OURS
    shared.replay = False
    look(r)
    assert tuple(shared.at) == HOME and shared.users() == before and not shared.moved_busy
    assert said(r) == [READY, INSIDE, READY]
    n = len(shared.requests)
    look(r)
    assert len(shared.requests) == n                            # nothing is asked any more


def test_an_obs_that_is_only_for_fog_scout_stays(fresh, tmp_path):
    r = recorder(fresh, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    r._command("game", False)
    n = len(fresh.requests)
    look(r)
    assert tuple(fresh.at) == OURS and not moves(fresh, n)
    n = len(fresh.requests)
    look(r)
    assert len(fresh.requests) == n
    fresh.profiles["Second"] = {}                               # the user made something of their own meanwhile
    r._command("game", True)
    r._command("game", False)
    look(r)
    assert tuple(fresh.at) == HOME


def test_in_there_it_is_always_the_window_and_the_users_choice_of_sound(shared, tmp_path):
    r = recorder(shared, tmp_path, window=False, audio=False, audio_mic=False, scenes=True, scene_lobby="A",
                 scene_match="B")
    plain = r.cfg
    r._command("own_make", None)
    r._command("game", True)
    kinds = [i.get("inputKind") for i in shared.inputs.values()]
    assert obsrec.WINDOW_SOURCE in shared.inputs and obsrec.GAME_SOURCE not in shared.inputs
    assert "game_capture" not in kinds
    assert obsrec.AUDIO_APPS["dbd"][0] in shared.inputs and obsrec.AUDIO_APPS["discord"][0] not in shared.inputs
    assert (r.cfg.window, r.cfg.audio, r.cfg.scenes) == (True, True, False)
    r._command("config", plain)                                 # the same settings again change nothing
    assert r.cfg.window
    r._command("game", False)
    look(r)
    assert r.cfg == plain
    n = len(shared.requests)
    shared.at = list(HOME)
    r.own._state = State()
    r._command("game", True)                                    # and in the user's set-up everything is as chosen
    assert "CreateInput" not in [k for k, _d in shared.requests[n:]]


def test_a_changed_setting_counts_in_there_too(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    r._command("config", obsrec.replace(r._plain, clip_s=120))
    r._next_check = 0.0
    r._recheck()
    assert r.cfg.clip_s == 120 and r.cfg.window
    assert shared.profile[("SimpleOutput", "RecRBTime")] == "130" and int(shared.profile[("SimpleOutput", "RecRBSize")]) > 580
    assert obsrec.GAME_SOURCE not in shared.inputs


def test_a_longer_buffer_of_the_users_stays(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    shared.profiles["Fog Scout"][("SimpleOutput", "RecRBTime")] = "300"
    r._command("game", True)
    assert shared.profile[("SimpleOutput", "RecRBTime")] == "300"


@pytest.mark.parametrize("what", ["recording", "stream", "cam", "replay"])
def test_nothing_moves_while_obs_is_busy(shared, tmp_path, what):
    r = recorder(shared, tmp_path)
    setattr(shared, what, True)
    r._command("own_make", None)
    assert said(r) == [BUSY] and not moves(shared) and tuple(shared.at) == HOME
    setattr(shared, what, None if what == "replay" else False)
    r._command("own_make", None)
    setattr(shared, what, True)
    n = len(shared.requests)
    r._command("game", True)
    assert not moves(shared, n) and BUSY in said(r)
    assert r._ready                                             # the round is recorded as it is without ours


@pytest.mark.parametrize("to", [("Second", HOME[1]), (HOME[0], "Stream"), ("Second", "Stream")])
def test_a_place_the_user_chose_in_obs_stays(shared, tmp_path, to):
    shared.profiles["Second"], shared.videos["Second"] = {}, {}
    shared.collections["Stream"] = {"inputs": {}, "scenes": {}}
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    for inside in (False, True):                                # chosen before DBD, or while it runs
        if inside:
            r._command("own_make", None)
            r._command("game", True)
            shared.replay = False
        shared.at = list(to)
        n = len(shared.requests)
        r._command("game", not inside)
        look(r)
        assert tuple(shared.at) == to and not moves(shared, n) and said(r)[-1] == CHOSEN
        r._command("game", False)
        r._command("game", True)
        look(r)
        r._command("game", False)
        shared.replay = None
        assert tuple(shared.at) == to and not moves(shared, n)          # and nothing moves by itself any more
        shared.at = list(HOME)


def test_the_user_in_ours_by_their_own_choice_is_not_taken_out(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    shared.at = list(OURS)
    shared.replay = False
    n = len(shared.requests)
    r._command("game", True)
    assert r.cfg.window                                         # what counts in there counts
    r._command("game", False)
    look(r)
    assert tuple(shared.at) == OURS and not moves(shared, n)


# ------------------------------------------------------------------ the way back
def test_the_way_back(fresh, tmp_path):
    before = fresh.users()
    r = recorder(fresh, tmp_path)
    r._command("own_make", None)
    r._command("own_back", None)
    assert said(r) == [STAYS, BACK] and tuple(fresh.at) == HOME and fresh.users() == before
    assert set(fresh.profiles) == {"Main", "Fog Scout"} and "Fog Scout" in fresh.collections       # ours are left there
    n = len(fresh.requests)
    r._command("game", True)
    assert tuple(fresh.at) == HOME and not moves(fresh, n)
    r._command("game", False)
    r._command("own_make", None)                                # the same ones again
    assert said(r)[-1] == STAYS and stored(tmp_path).profile == "Fog Scout" and len(fresh.profiles) == 2


def test_the_way_back_waits_for_obs(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    r._command("own_back", None)
    assert said(r)[-1] == LATER and tuple(shared.at) == OURS
    look(r)
    assert tuple(shared.at) == OURS and not shared.moved_busy
    r._command("game", False)
    look(r)
    assert tuple(shared.at) == HOME and said(r)[-1] == BACK and stored(tmp_path).place == ""


def test_the_way_back_with_obs_closed(fresh, tmp_path):
    r = recorder(fresh, tmp_path)
    r._command("own_make", None)
    with without_obs(r):
        r._command("own_back", None)
    assert said(r)[-1] == LATER
    r = recorder(fresh, tmp_path)                               # both were started again
    assert r.own.words() == LATER
    look(r)
    assert tuple(fresh.at) == HOME and said(r) == [BACK]


def test_a_former_profile_that_is_gone_is_said_and_not_guessed(fresh, tmp_path):
    r = recorder(fresh, tmp_path)
    r._command("own_make", None)
    del fresh.profiles["Main"]
    fresh.profiles["Other"] = {}
    n = len(fresh.requests)
    r._command("own_back", None)
    assert said(r)[-1] == GONE and tuple(fresh.at) == OURS and not moves(fresh, n)


def test_ours_deleted_in_obs_are_said_and_made_anew_only_on_a_click(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    del shared.collections["Fog Scout"]
    r._command("game", True)
    assert said(r)[-1] == MISSING and tuple(shared.at) == HOME and "Fog Scout" not in shared.collections
    r._command("game", False)
    r._command("own_make", None)
    assert said(r)[-1] == READY and "Fog Scout" in shared.collections


# ------------------------------------------------------------------ whatever happens at any single request
def session(r, obs, part):
    """The requests of one part of it: made, in, out."""
    obs.count, start = 0, len(obs.requests)
    if part == "make":
        r._command("own_make", None)
    elif part == "in":
        r._command("game", True)
    else:
        look(r)
    return obs.requests[start:]


def quiet(obs, tmp_path):
    """Neither the buffer nor what is set up in the user's own scenes is what this is about."""
    return recorder(obs, tmp_path, buffer_auto=False, audio=False)


def prepared(make_obs, tmp_path, part):
    obs = make_obs(inputs=CAMERA)
    for name in ("Second",):
        obs.profiles[name], obs.videos[name] = {("Output", "Mode"): "Simple"}, {}
        obs.collections[name] = {"inputs": {}, "scenes": {}}
    r = quiet(obs, tmp_path)
    if part != "make":
        r._command("own_make", None)
    if part == "out":
        r._command("game", True)
        r._command("game", False)
    said(r)
    return obs, r


def steps(make_obs, tmp_path, part):
    """How many requests that part takes – only those about ours."""
    obs, r = prepared(make_obs, tmp_path, part)
    asked = [k for k, _d in session(r, obs, part)]
    forget(tmp_path)
    return asked.index("GetInputList") if part == "in" else len(asked)


def settled(obs, r, tmp_path, users):
    """OBS is where the user had it, nothing of theirs is touched, and the next click brings ours in order."""
    obs.at_request = None
    r._command("game", False)
    for _n in range(3):
        look(r)
    assert tuple(obs.at) == HOME and not stored(tmp_path).half and obs.users() == users and not obs.moved_busy
    r._command("own_make", None)
    r._command("game", True)
    assert obs.at[0].startswith("Fog Scout") and obs.at[1].startswith("Fog Scout") and r.cfg.window
    assert obs.profile[("SimpleOutput", "RecTracks")] == "31" and obs.profile[("FogScout", "Setup")] == stored(tmp_path).mark
    assert obs.inputs[obsrec.WINDOW_SOURCE]["inputSettings"][obsown.KEY] == stored(tmp_path).mark
    r._command("game", False)
    look(r)
    assert tuple(obs.at) == HOME and obs.users() == users


@pytest.mark.parametrize("part", ["make", "in", "out"])
@pytest.mark.parametrize("how", ["refused", "cut before", "cut after"])
@pytest.mark.parametrize("again", [False, True])
def test_any_request_may_fail(near, tmp_path, part, how, again):
    """``again``: Fog Scout and OBS were started anew before it goes on."""
    for n in range(1, steps(near, tmp_path, part) + 1):
        obs, r = prepared(near, tmp_path, part)
        users = obs.users()

        def fault(count, kind, n=n, obs=obs):
            if count == n:
                if how == "refused":
                    return 702
                if how == "cut after":
                    obs.at_request = None
                    obs.more(kind, obs.requests[-1][1])
                raise OSError("gone")
        obs.at_request = fault
        session(r, obs, part)
        if again:
            r = quiet(obs, tmp_path)
            obs.wait = 0
        settled(obs, r, tmp_path, users)
        forget(tmp_path)
        obs.stop()


def bring_sound(obs):
    """As an OBS that puts its desktop sound and its microphone into a new collection."""
    was = obs.more

    def more(kind, data):
        said_ = was(kind, data)
        if kind == "CreateSceneCollection":
            obs.inputs.update({"Desktop-Audio": {"muted": False}, "Mic/Aux": {"muted": False}})
        return said_
    obs.more = more


@pytest.mark.parametrize("how", ["both", "twin", "scenes"])
@pytest.mark.parametrize("part", ["make", "in", "out"])
def test_the_user_may_choose_another_place_at_any_moment(near, tmp_path, part, how):
    """"twin": that profile is a copy of ours, made in OBS – our mark is in it as well. "scenes": only another collection."""
    for n in range(1, steps(near, tmp_path, part) + 1 + 6 * (part == "make")):      # 6: two sources brought along
        obs, r = prepared(near, tmp_path, part)
        bring_sound(obs)
        obs.collections["Second"]["inputs"] = {"Desktop-Audio": {"muted": False}, "Mic/Aux": {"muted": False}}

        def chosen(count, kind, n=n, obs=obs):
            if count == n:
                if how == "twin":
                    obs.profiles["Second"] = {**obs.profiles.get("Fog Scout", {}), ("SimpleOutput", "RecRBTime"): "300"}
                if how != "scenes":
                    obs.come_into("Second")
                obs.expected = obs.users()
                obs.at[1] = "Second"
                obs.since, obs.before = len(obs.requests), moves(obs, obs.start)
        obs.start = len(obs.requests)
        obs.at_request = chosen
        session(r, obs, part)
        obs.at_request = None
        r._command("game", False)
        for _n in range(3):
            look(r)
        # the move that was under way already when it was chosen – after the last question – may still come; after it there is none
        late = any(k in MOVES for k, _d in obs.requests[obs.since - 1:obs.since + 1]) and obs.requests[obs.since - 1][0] in (
            *MOVES, "GetRecordStatus")
        assert late or tuple(obs.at)[how == "scenes":] == ("Second", "Second")[how == "scenes":], (n, obs.requests[obs.since - 1])
        # (chosen before the first move of the click: then that is where the user came from; to their own profile OBS may still go back)
        later = [m for m in moves(obs, obs.since + 1) if how != "scenes" or not late and m != ("SetCurrentProfile", "Main")]
        assert not later or part == "make" and not obs.before and not late, n
        if not late:
            kind, data = obs.requests[obs.since - 1]             # … and one value that was on its way
            theirs = [v for k, v in obs.expected if k == "Second"]                  # profile, collection, video
            if how == "scenes" and kind in ("SetProfileParameter", "SetVideoSettings"):
                pass                                            # ours is still on air
            elif kind == "CreateInput":
                theirs[1].update(inputs={**theirs[1]["inputs"], data["inputName"]: {**data, "muted": False}},
                                 scenes={"Szene": [{"sourceName": data["inputName"], "sceneItemId": 1, "sceneItemEnabled": True}]})
            elif kind == "SetProfileParameter":
                theirs[0][(data["parameterCategory"], data["parameterName"])] = data["parameterValue"]
            elif kind == "SetInputMute":
                theirs[1]["inputs"][data["inputName"]]["muted"] = data["inputMuted"]
            elif kind == "SetVideoSettings":
                theirs[2].update(data)
            assert obs.users() == obs.expected, (n, kind)
        assert not stored(tmp_path).half
        forget(tmp_path)
        obs.stop()


@pytest.mark.parametrize("part", ["make", "in", "out"])
def test_a_recording_may_begin_at_any_moment(near, tmp_path, part):
    for n in range(1, steps(near, tmp_path, part) + 1):
        obs, r = prepared(near, tmp_path, part)
        users = obs.users()

        def begins(count, kind, n=n, obs=obs):
            if count == n:
                obs.recording, obs.since = "by hand.mkv", len(obs.requests)
        obs.at_request = begins
        session(r, obs, part)
        look(r)
        late = obs.requests[obs.since - 1][0] in MOVES           # between the question and the move there is nothing to ask
        assert len(obs.moved_busy) == (1 if late else 0) and not moves(obs, obs.since), n
        obs.recording, obs.moved_busy = None, []
        settled(obs, r, tmp_path, users)
        forget(tmp_path)
        obs.stop()


def test_a_start_in_the_middle_of_a_game_goes_on(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    n = len(shared.requests)
    r = recorder(shared, tmp_path)                              # Fog Scout ended while DBD ran, and was started again
    assert r.own.words() == INSIDE
    r._command("game", True)
    assert tuple(shared.at) == OURS and not moves(shared, n) and r.cfg.window
    r._command("game", False)
    shared.replay = False                                       # not started by this Fog Scout: it ends when the user ends it
    look(r)
    assert tuple(shared.at) == HOME


def test_a_start_after_the_game_brings_obs_back(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    shared.replay = False
    r = recorder(shared, tmp_path)
    look(r)
    assert tuple(shared.at) == HOME


def test_obs_is_looked_for_only_while_its_window_is_open(shared, tmp_path, monkeypatch):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    r._command("game", False)
    monkeypatch.setattr(obsrec, "_top_windows", lambda: [("Explorer", "Qt")])
    n = len(shared.requests)
    look(r)
    assert len(shared.requests) == n


# ------------------------------------------------------------------ the user's own scenes, while ours is chosen
def everything(tmp_path) -> dict:
    """Settings with which Fog Scout sets up all it can."""
    picture = tmp_path / "overlay.png"
    picture.write_bytes(b"x")
    return dict(window=True, audio=True, audio_discord=True, audio_mic=True, overlay=True, overlay_file=str(picture),
                scenes=True, scene_lobby="Lobby", scene_match="Match")


def played(r, obs):
    """A whole game with all that may come from the settings, the overlay and the round; what was asked meanwhile."""
    n = len(obs.requests)
    r._command("game", True)
    for cmd, arg in (("audio", None), ("overlay", (0.1, 0.1, 0.2, 0.2)), ("scene", "match"),
                     ("config", obsrec.replace(r._plain or r.cfg, clip_s=r.cfg.clip_s + 1)), ("audio", None)):
        r._command(cmd, arg)
        r._next_check = 0.0
        r._recheck()
    obs.scene = "Lobby"
    r._command("scene", "match")
    r._command("game", False)
    return obs.requests[n:]


def writes(requests) -> list:
    return [k for k, _d in requests if k in obsrec.SCENE_WRITES]


def with_sources(shared, tmp_path):
    """The user's collection as an earlier Fog Scout left it: its sources are in there."""
    r = recorder(shared, tmp_path, **everything(tmp_path))
    assert {"CreateInput", "SetInputMute", "SetInputAudioTracks", "SetCurrentProgramScene"} <= set(writes(played(r, shared)))
    shared.replay, shared.scene = None, "Szene"                 # the scene they are in
    return recorder(shared, tmp_path, **everything(tmp_path))


def busy(shared, r):
    r._command("own_make", None)
    shared.stream = True


def busy_at_the_click(shared, r):
    shared.stream = True
    r._command("own_make", None)


def chosen(shared, r):
    shared.profiles["Second"], shared.videos["Second"] = {}, {}
    r._command("own_make", None)
    shared.at[0] = "Second"
    r._command("game", True)
    r._command("game", False)
    shared.at, shared.replay = list(HOME), None


def missing(shared, r):
    r._command("own_make", None)
    del shared.profiles["Fog Scout"]
    r._command("game", True)
    r._command("game", False)
    shared.replay = None


def gone(shared, r):
    """The collection the user came from has another name now."""
    r._command("own_make", None)
    r._command("game", True)
    r._command("game", False)
    shared.collections["Renamed"] = shared.collections.pop(HOME[1])
    shared.replay = False
    look(r)
    shared.at, shared.replay = [HOME[0], "Renamed"], None


def failed(shared, r):
    shared.at_request = lambda n, kind: 702 if kind == "CreateProfile" else None
    r._command("own_make", None)
    shared.at_request = None


def away(shared, r):
    """The second click; with the first one alone it is as before that (test_an_obs_that_is_not_there)."""
    failed(shared, r)
    with without_obs(r):
        r._command("own_make", None)


@pytest.mark.parametrize("again", [False, True])
@pytest.mark.parametrize("why, word", [(busy, BUSY), (busy_at_the_click, BUSY), (chosen, CHOSEN), (missing, MISSING), (gone, GONE),
                                       (failed, FAILED), (away, AWAY)])
def test_nothing_is_set_up_in_the_users_scenes_while_ours_is_chosen(shared, tmp_path, why, word, again):
    r = with_sources(shared, tmp_path)
    why(shared, r)
    if why is not busy:
        assert word in said(r) and r.own.words() == OUTSIDE
    users = shared.users()
    for _n in range(2):                                         # nor with the game after that
        if again:
            r = recorder(shared, tmp_path, **everything(tmp_path))
        asked = played(r, shared)
        assert writes(asked) == [] and shared.users() == users
        assert ("StartReplayBuffer" in [k for k, _d in asked]) == (shared.replay is not None)
        assert not {OUTSIDE, BUSY}.isdisjoint(said(r))
    shared.stream = False
    r._command("own_back", None)                                # the user's click: as it was before ours
    r.cfg = obsrec.replace(r.cfg, audio_discord=False)
    assert "SetInputMute" in writes(played(r, shared)) and stored(tmp_path).wanted is False


def test_a_round_is_recorded_all_the_same_and_it_is_said_how(shared, tmp_path):
    r = with_sources(shared, tmp_path)
    busy(shared, r)
    r._command("game", True)
    assert "nicht eingerichtet" not in r.status and "Ton" not in r.status and (r.cfg.audio, r.cfg.window) == (False, False)
    assert r.status.startswith("OBS bereit") and obsown.text(BUSY) + " " + obsown.AS_IT_IS in r.status
    n = len(shared.requests)
    r._command("start", {"t": 1.0, "label": "Map"})
    assert shared.recording and "SetRecordDirectory" in [k for k, _d in shared.requests[n:]] and writes(shared.requests[n:]) == []


@pytest.mark.parametrize("why", [None, busy, failed])
def test_a_recording_by_hand_without_the_game(shared, tmp_path, why):
    r, wanted = with_sources(shared, tmp_path), why is not None
    if wanted:
        why(shared, r)
    r._sound_due, n = True, len(shared.requests)
    r._command("rec_start", {"t": 1.0})
    assert shared.recording and bool(writes(shared.requests[n:])) is not wanted


def test_a_profile_with_our_name_that_is_not_ours_is_left_alone_too(shared, tmp_path):
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    shared.profiles["Fog Scout"] = {("Output", "Mode"): "Advanced"}
    shared.at, users = list(OURS), copy.deepcopy(shared.collections)
    asked = played(r, shared)
    assert MISSING in said(r) and writes(asked) == [] and shared.collections == users


def test_under_a_recording_of_ours_nothing_moves(shared, tmp_path):
    """Also when OBS says that it does not record: the round is not over yet."""
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    r.active, n = {"t": 1.0}, len(shared.requests)
    r._game, r._next_check = True, 0.0
    r._recheck()
    assert not moves(shared, n) and writes(shared.requests[n:]) == [] and said(r)[-1] == BUSY


def test_before_obs_was_seen_nothing_counts_for_the_users_scenes(shared, tmp_path):
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    with without_obs(r):
        r._command("game", True)
    assert not (r.cfg.audio or r.cfg.window or r.cfg.overlay or r.cfg.scenes)
    status, n, shared.scene = r.status, len(shared.requests), "Lobby"
    r._command("scene", "match")
    r._command("audio", None)
    assert r.status == status and len(shared.requests) == n


def test_who_leaves_while_it_is_being_made_chose_that(shared, tmp_path):
    """… also in the last moment, when only the sound OBS brought along is left."""
    bring_sound(shared)
    shared.profiles["Second"], shared.videos["Second"] = {}, {}
    seen = []

    def goes(_n, kind):
        seen.append(kind)
        if seen.count("GetSpecialInputs") == 1 and kind == "GetSpecialInputs":
            shared.at[0] = "Second"
    shared.at_request = goes
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [CHOSEN] and shared.at[0] == "Second"


def test_the_settings_hear_whether_ours_is_chosen(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("own_back", None)
    told = [r.posted.get() for _n in range(r.posted.qsize())]
    assert [(d["what"], d["wanted"]) for kind, d in told if kind == "obs_own"] == [(READY, True), (BACK, False)]


def test_fog_scouts_own_recording_goes_by_the_settings_as_they_are(shared, tmp_path):
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    plain, own = r.cfg, type("Own", (), {"name": "own", "can": frozenset(), "buffer": lambda *_a: None, "open": lambda s: s,
                                         "close": lambda s: None})()
    r._command("game", True)
    assert r.cfg != plain
    r._command("use", own)                                      # chosen while DBD runs …
    assert r.cfg == plain
    r._game_changed(False)
    r._game_changed(True)                                       # … and the next game
    assert r.cfg == plain and obsrec.by_itself(r)


def test_a_way_back_obs_does_not_answer_holds_up_no_recording_of_our_own(shared, tmp_path, monkeypatch):
    """FSC-0138: a change of the profile broke off, and OBS hangs in the next one. A round or F8 waited for the 30 s such a change may take,
    though Fog Scout records without OBS. Cut short, it is half done still and ends with a later look."""
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r.own._save(half=True, place="")
    shared.at = list(OURS)
    r._source = type("Own", (), {"name": "own", "can": frozenset(), "buffer": lambda *_a: None})()
    monkeypatch.setattr(obsrec, "OWN_SHORT_S", 0.5, raising=False)
    going = threading.Event()
    shared.at_request = lambda _n, kind: going.wait(60) and None if kind in MOVES else None
    try:
        began = time.monotonic()
        look(r)
        took = time.monotonic() - began
        assert took < 15 and stored(tmp_path).half and r._own_next > time.time()
    finally:
        going.set()
        shared.at_request = None

    def home():
        look(r)
        return not stored(tmp_path).half
    end = time.monotonic() + 30
    while not home() and time.monotonic() < end:
        time.sleep(0.05)
    assert tuple(shared.at) == HOME and not stored(tmp_path).half and r.own.within is None


def test_a_way_back_that_waits_sets_up_nothing_either(shared, tmp_path):
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    shared.stream = True
    r._command("own_back", None)
    assert said(r)[-1] == LATER
    shared.at = [OURS[0], HOME[1]]                              # half way by the user's own hand
    n = len(shared.requests)
    r._command("audio", None)
    r._next_check = 0.0
    r._recheck()
    assert writes(shared.requests[n:]) == [] and r._own_where == obsown.OUT


def test_the_sources_are_never_set_up_where_the_user_went(near, tmp_path):
    """The user leaves ours at any single request while they are set up in there."""
    n, asked = 1, 2
    while n < asked:
        obs = near(inputs=CAMERA)
        obs.profiles["Second"], obs.videos["Second"] = {}, {}
        obs.collections["Second"] = {"inputs": {name: {"muted": False} for name in ("Desktop-Audio", "Mic/Aux", *obsrec.OWN_SOURCES)},
                                     "scenes": {}}
        r = recorder(obs, tmp_path, **everything(tmp_path))
        r._command("own_make", None)

        def goes(count, kind, n=n, obs=obs):
            if count == n:
                obs.at, obs.late = ["Second", "Second"], kind
                obs.expected = obs.users()
        obs.count, obs.at_request, start = 0, goes, len(obs.requests)
        r._command("game", True)
        for cmd, arg in (("overlay", (0.1, 0.1, 0.2, 0.2)), ("audio", None)):
            r._command(cmd, arg)
        asked = obs.count
        if obs.late not in obsrec.SCENE_WRITES and obs.late not in MOVES:
            assert obs.users() == obs.expected, (n, obs.late)
        assert len([k for k, _d in obs.requests[start + n:] if k in obsrec.SCENE_WRITES]) == 0 or obs.late in MOVES, (n, obs.late)
        obs.at_request = None
        r._command("game", False)
        forget(tmp_path)
        obs.stop()
        n += 1
    assert n > 60


@pytest.mark.parametrize("how", ["setting", "cut", "started by hand"])
@pytest.mark.parametrize("window", [True, False])
def test_in_ours_it_stays_the_window_under_a_recording(shared, tmp_path, how, window):
    r = recorder(shared, tmp_path, window=window, audio=False, audio_discord=False, scenes=True)
    r._command("own_make", None)
    r._command("game", True)
    n = len(shared.requests)
    if how == "started by hand":                                # … and DBD starts anew under it
        shared.recording, r.active = "by hand.mkv", {"t": 1.0}
        r._game_changed(True)
    else:
        r._command("start", {"t": 1.0, "label": "Map"})
    if how == "setting":
        r._command("config", obsrec.replace(r._plain, audio_discord=True))
        assert (r.cfg.window, r.cfg.scenes) == (True, False)        # at once, not only after the next look
    elif how == "cut":
        r._ready = False
    r._next_check = 0.0
    r._recheck()
    assert r.active and r._ready and tuple(shared.at) == OURS and not moves(shared, n)
    assert (r.cfg.window, r.cfg.audio, r.cfg.scenes) == (True, True, False)
    assert (obsrec.AUDIO_APPS["discord"][0] in shared.inputs) == (how == "setting")         # what the user switches on counts
    items = [i for part in shared.scenes.values() for i in part if i["sourceName"] == obsrec.WINDOW_SOURCE]
    assert items and all(i["sceneItemEnabled"] for i in items) and obsrec.GAME_SOURCE not in shared.inputs


def test_a_game_capture_of_before_is_hidden_in_the_users_scenes(shared, tmp_path):
    home = shared.collections[HOME[1]]
    home["inputs"][obsrec.GAME_SOURCE] = {"inputKind": "game_capture", "muted": False}
    home["scenes"]["Szene"] = [{"sourceName": obsrec.GAME_SOURCE, "sceneItemId": 1, "sceneItemEnabled": True}]
    r = recorder(shared, tmp_path, window=True)
    r._command("game", True)
    shown = {i["sourceName"]: i["sceneItemEnabled"] for i in shared.scenes["Szene"]}
    assert tuple(shared.at) == HOME and not shown[obsrec.GAME_SOURCE] and shown[obsrec.WINDOW_SOURCE]


# ------------------------------------------------------------------ from the click on, and what is not ours
def refuses(obs, *kinds, code=702, only=None):
    """OBS says no to these. ``only(data)``: which of them."""
    obs.at_request = lambda n, kind: code if kind in kinds and (only is None or only(obs.requests[-1][1])) else None


def test_the_users_scenes_are_left_alone_from_the_click_on(shared, tmp_path):
    """DBD starts, or runs already, while the set-up still waits for OBS."""
    r = with_sources(shared, tmp_path)
    users = shared.users()
    r._command("own_want", True)
    assert stored(tmp_path) == State(wanted=True)                                       # also when Fog Scout ends now
    assert writes(played(r, shared)) == [] and shared.users() == users
    said(r)
    r._command("own_want", False)                                                       # cancelled: as it was before
    assert said(r) == [""] and stored(tmp_path) == State() and "SetInputMute" in writes(played(r, shared))
    r._command("game", True)
    n = len(shared.requests)
    r._command("own_want", True)
    for cmd, arg in (("audio", None), ("overlay", (0.1, 0.1, 0.2, 0.2)), ("scene", "match"),
                     ("config", obsrec.replace(r._plain, clip_s=77))):
        r._command(cmd, arg)
        r._next_check = 0.0
        r._recheck()
    assert writes(shared.requests[n:]) == [] and "Ton in OBS" not in r.status
    r._command("own_want", False)
    r._recheck()
    assert "SetInputMute" in writes(shared.requests[n:]) and r.cfg.scenes


@pytest.mark.parametrize("before", [False, True])
@pytest.mark.parametrize("asked", ["GetProfileList", "GetSceneCollectionList"])
def test_a_connection_cut_before_the_first_change_leaves_the_choice_before_it(shared, tmp_path, asked, before):
    r = with_sources(shared, tmp_path)
    if before:
        r.own.want()

    def cut(_n, kind):
        if kind == asked:
            raise OSError("gone")
    shared.at_request = cut
    r._command("own_want", True)
    r._command("own_make", None)
    assert said(r) == [AWAY] and not moves(shared) and stored(tmp_path) == State(wanted=before)
    shared.at_request = None
    assert ("SetInputMute" in writes(played(r, shared))) is not before


def test_a_click_that_came_to_nothing_leaves_the_choice_before_it(shared, tmp_path):
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    r._command("own_want", True)
    r._command("own_want", False)
    assert said(r) == [READY, READY] and stored(tmp_path).wanted and stored(tmp_path).place == "out"
    r._command("own_want", True)
    r._command("own_back", None)                                # a later click counts more
    r._command("own_want", False)
    assert said(r) == [BACK] and not stored(tmp_path).wanted
    r._command("own_want", False)                               # without one before it: nothing
    assert said(r) == []


@pytest.mark.parametrize("when", ["before the game", "in ours", "under a recording"])
def test_a_collection_with_our_name_that_is_not_ours_is_never_written_to(shared, tmp_path, when):
    r = with_sources(shared, tmp_path)
    r._command("own_make", None)
    if when != "before the game":
        r._command("game", True)
    shared.collections["Renamed"] = shared.collections.pop("Fog Scout")
    shared.collections["Fog Scout"] = {"inputs": {**copy.deepcopy(CAMERA), "Desktop-Audio": {"muted": False}, "Mic/Aux": {"muted": False},
                                                  obsrec.WINDOW_SOURCE: {"inputKind": "window_capture", "muted": False}},
                                       "scenes": {}}
    users, n = shared.users(), len(shared.requests)
    assert "Fog Scout" in [k for k, _v in users]
    if when == "under a recording":
        r.active = {"t": 1.0}
    if when == "before the game":
        asked = played(r, shared)
        assert MISSING in said(r) and tuple(shared.at) == HOME
    else:
        for cmd, arg in (("audio", None), ("overlay", (0.1, 0.1, 0.2, 0.2)), ("config", obsrec.replace(r._plain, audio_mic=False))):
            r._command(cmd, arg)
            r._next_check = 0.0
            r._recheck()
        asked = shared.requests[n:]
    assert writes(asked) == [] and shared.users() == users
    r.active, shared.replay = None, None
    r._command("game", False)
    r._command("own_make", None)
    look(r)
    assert stored(tmp_path).collection == "Fog Scout 2" and shared.users() == users
    assert tuple(shared.at) == ((HOME[0], "Fog Scout") if when == "in ours" else HOME)        # there they were at the click


def test_the_user_in_a_collection_with_our_name_comes_back_to_it(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    shared.collections["Fog Scout"] = {"inputs": copy.deepcopy(CAMERA), "scenes": {}}
    shared.at = theirs = [HOME[0], "Fog Scout"]
    theirs, users = tuple(theirs), shared.users()
    r._command("own_make", None)
    assert said(r)[-1] == READY and tuple(shared.at) == theirs == stored(tmp_path).before and shared.users() == users
    assert stored(tmp_path).collection == "Fog Scout 2"


@pytest.mark.parametrize("how", ["before", "after"])
def test_a_collection_that_broke_off_before_its_mark_is_not_taken_up(near, tmp_path, how):
    obs = near(inputs=CAMERA)

    def cut(_n, kind):
        if kind == "CreateSceneCollection":
            obs.at_request = None
            if how == "after":
                obs.more(kind, obs.requests[-1][1])
            raise OSError("gone")
    obs.at_request = cut
    r = quiet(obs, tmp_path)
    r._command("own_make", None)
    assert stored(tmp_path).collection == "Fog Scout" and not stored(tmp_path).made
    if how == "before":                                         # it was never made; the user makes one of that name
        obs.collections["Fog Scout"] = {"inputs": {**copy.deepcopy(CAMERA), "Mic/Aux": {"muted": False}}, "scenes": {}}
    look(r)
    users, left = obs.users(), copy.deepcopy(obs.collections["Fog Scout"])
    r._command("own_make", None)
    assert said(r)[-1] == READY and obs.users() == users and obs.collections["Fog Scout"] == left and tuple(obs.at) == HOME
    assert stored(tmp_path).collection == "Fog Scout 2" and stored(tmp_path).profile == "Fog Scout"


# ------------------------------------------------------------------ the way back in the middle of a game
@pytest.mark.parametrize("late", [False, True])
def test_after_the_way_back_the_users_settings_count_at_once(shared, tmp_path, late):
    """``late``: OBS was busy at the click and goes back by the idle look."""
    r = recorder(shared, tmp_path, audio=False, window=False, buffer_auto=False)
    plain = r.cfg
    r._command("own_make", None)
    r._command("game", True)
    assert r.cfg.audio and r._picture_scene and r._routed is not None
    shared.stream = late
    r._command("own_back", None)
    if late:
        shared.stream = False
        look(r)
    assert said(r)[-1] == BACK and tuple(shared.at) == HOME
    assert r.cfg == plain and r._picture_scene is None and r._routed is None and not r._own_sound
    users, n = shared.users(), len(shared.requests)
    r._command("config", obsrec.replace(plain, tracks=not plain.tracks))
    r._command("audio", None)
    r._next_check = 0.0
    r._recheck()
    assert writes(shared.requests[n:]) == [] and shared.users() == users


# ------------------------------------------------------------------ what is switched off is muted first
def loud_in_ours(shared, tmp_path, **kw):
    """The microphone was on in the game before, and is switched off since."""
    shared.collections[HOME[1]]["inputs"].pop("Desktop-Audio")
    r = recorder(shared, tmp_path, audio_mic=True, audio_discord=True, **kw)
    bring_sound(shared)
    r._command("own_make", None)
    r._command("game", True)
    r._command("game", False)
    shared.replay = False
    look(r)
    ours = shared.collections["Fog Scout"]["inputs"]
    assert not ours["Mic/Aux"]["muted"] and not ours[obsrec.AUDIO_APPS["discord"][0]]["muted"]
    r._command("config", obsrec.replace(r.cfg, audio_mic=False, audio_discord=False))
    return r, ours


@pytest.mark.parametrize("how", ["refused", "cut"])
@pytest.mark.parametrize("name", ["Mic/Aux", obsrec.AUDIO_APPS["discord"][0]])
def test_in_ours_nothing_is_recorded_before_what_is_off_is_muted(shared, tmp_path, name, how):
    r, ours = loud_in_ours(shared, tmp_path)

    def no(_n, kind):
        if kind == "SetInputMute" and shared.requests[-1][1]["inputName"] == name:
            if how == "cut":
                raise OSError("gone")
            return 702
    shared.at_request, n = no, len(shared.requests)
    r._command("game", True)
    assert r.status.startswith("Aufnahme nicht möglich: Ton in OBS") and tuple(shared.at) == OURS
    for _n in range(2):
        r._command("start", {"t": 1.0, "label": "Map"})
        r._command("rec_start", {"t": 1.0})
        r._next_check = min(r._next_check, 0.0)
        r._recheck()
    assert not {"StartReplayBuffer", "StartRecord"} & {k for k, _d in shared.requests[n:]} and not r.active
    assert not ours[name]["muted"] and r._next_check < obsrec.time.time() + obsrec.RECHECK_S / 2        # again soon
    r._command("stop", {})
    assert "Runde wurde nicht aufgenommen: Ton in OBS" in r.status
    shared.at_request, r._next_check = None, 0.0
    r._recheck()
    assert ours["Mic/Aux"]["muted"] and ours[obsrec.AUDIO_APPS["discord"][0]]["muted"] and shared.replay is True
    r._command("start", {"t": 2.0, "label": "Map"})
    assert shared.recording and r.active


def test_a_recording_by_hand_in_ours_is_no_round_that_was_lost(fresh, tmp_path):
    """OBS stays in ours without DBD, and has another state than the settings."""
    bring_sound(fresh)
    r = recorder(fresh, tmp_path)
    r._command("own_make", None)
    fresh.inputs["Mic/Aux"]["muted"] = False
    refuses(fresh, "SetInputMute")
    r._command("rec_start", {"t": 1.0})
    assert not fresh.recording and "Ton in OBS" in r.status and r._missed is None
    fresh.at_request = None
    r._command("rec_start", {"t": 1.0})
    assert fresh.recording and fresh.inputs["Mic/Aux"]["muted"]


def test_a_buffer_of_ours_ends_when_a_source_cannot_be_muted(shared, tmp_path):
    r = recorder(shared, tmp_path, audio_mic=True)
    bring_sound(shared)
    r._command("own_make", None)
    r._command("game", True)
    assert shared.replay is True
    refuses(shared, "SetInputMute", only=lambda d: d["inputName"] == "Mic/Aux")
    r._command("config", obsrec.replace(r._plain, audio_mic=False))
    r._recheck()
    assert shared.replay is False and not r._ready
    shared.at_request, r._next_check, n = None, 0.0, len(shared.requests)
    r._recheck()                                                # docs/regeln/obs.md: it is started once for each start of DBD
    assert r._ready and "StartReplayBuffer" not in [k for k, _d in shared.requests[n:]] and obsrec.SECONDS_OFF() in r.status


def test_in_the_users_profile_a_round_is_recorded_as_before(shared, tmp_path):
    r = recorder(shared, tmp_path)
    refuses(shared, "SetInputMute")
    shared.replay = False
    r._command("game", True)
    r._command("start", {"t": 1.0, "label": "Map"})
    assert shared.recording and shared.replay is True


# ------------------------------------------------------------------ never a game capture under the name of the window capture
@pytest.mark.parametrize("ours", [False, True])
@pytest.mark.parametrize("kind", ["game_capture", None])
@pytest.mark.parametrize("there", ["hidden", "not in the scene"])
def test_a_window_source_of_another_kind_is_never_shown(shared, tmp_path, ours, kind, there):
    r = recorder(shared, tmp_path, window=True, buffer_auto=False)
    if ours:                                                    # with our mark in its settings
        r._command("own_make", None)
        source = shared.collections["Fog Scout"]
        source["inputs"][obsrec.WINDOW_SOURCE]["inputKind"] = kind
    else:
        source = shared.collections[HOME[1]]
        source["inputs"][obsrec.WINDOW_SOURCE] = {"inputKind": kind, "muted": False}
        source["scenes"]["Szene"] = [{"sourceName": obsrec.WINDOW_SOURCE, "sceneItemId": 1, "sceneItemEnabled": False}]
    if there == "hidden":
        source["scenes"]["Szene"][0]["sceneItemEnabled"] = False
    else:
        source["scenes"]["Szene"].clear()
    n = len(shared.requests)
    r._command("game", True)
    assert r._own_where == (obsown.IN if ours else "") and "keine Fensteraufnahme" in r.status and r._picture_scene is None
    assert not [i for i in shared.scenes["Szene"] if i["sourceName"] == obsrec.WINDOW_SOURCE and i["sceneItemEnabled"]]
    assert not [d for k, d in shared.requests[n:] if k == "SetInputSettings" and d["inputName"] == obsrec.WINDOW_SOURCE]


# ------------------------------------------------------------------ a move is never asked for twice without a look
@pytest.mark.parametrize("kind", ["SetCurrentProfile", "SetCurrentSceneCollection", "CreateProfile", "CreateSceneCollection"])
@pytest.mark.parametrize("then", ["stream", "choice", "nothing"])
def test_a_move_obs_was_not_ready_for_is_looked_at_again(near, tmp_path, kind, then):
    obs = near(inputs=CAMERA)
    obs.collections["Stream"] = {"inputs": {}, "scenes": {}}
    r = quiet(obs, tmp_path)
    if kind.startswith("Set"):
        r._command("own_make", None)
        said(r)
    seen = []

    def not_ready(_n, asked):
        if asked == kind:
            seen.append(asked)
            if len(seen) == 1:
                if then == "stream":
                    obs.stream = True
                elif then == "choice":
                    obs.at[1] = "Stream"
                return 207
    obs.at_request = not_ready
    r._command("game" if kind.startswith("Set") else "own_make", True)
    if then == "nothing":
        assert len(seen) >= 2 and {BUSY, CHOSEN, FAILED}.isdisjoint(said(r))
        return
    assert len(seen) == 1 and not obs.moved_busy and said(r)[-1] in ((BUSY, LATER) if then == "stream" else (CHOSEN,))
    assert then == "stream" or obs.at[1] == "Stream"


def test_a_collection_chosen_while_ours_are_made_stays(shared, tmp_path):
    """Our profile is there, our collection not yet."""
    shared.collections["Stream"] = {"inputs": {}, "scenes": {}}

    def chosen_now(_n, kind):
        if kind == "SetProfileParameter":
            shared.at[1] = "Stream"
    shared.at_request = chosen_now
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    assert said(r) == [CHOSEN] and shared.at[1] == "Stream" and "Fog Scout" not in shared.collections


# ------------------------------------------------------------------ our buffer keeps OBS from going back
def in_game(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._command("game", True)
    assert shared.replay is True and r._buffer_ours
    said(r)
    return r


def test_a_buffer_obs_did_not_stop_is_asked_again(shared, tmp_path):
    r = in_game(shared, tmp_path)
    refuses(shared, "StopReplayBuffer")
    r._command("game", False)
    look(r)
    assert shared.replay is True and tuple(shared.at) == OURS
    look(r)
    assert HELD not in said(r)                                  # it is ours: nothing for the user to do
    shared.at_request = None
    r._own_next = 0.0
    r._idle_work()
    assert not shared.replay and tuple(shared.at) == HOME and said(r) == [READY]


@pytest.mark.parametrize("who", ["fog scout", "the user"])
def test_a_buffer_ended_for_minimal_with_the_second_stop_starts_again(shared, tmp_path, who):
    """FSC-0138: OBS refused the first stop, and the second counted as none: back on "Alles" F8 was gone until the next DBD start. What
    the user ended meanwhile stays off."""
    r = in_game(shared, tmp_path)

    def asked():
        return [k for k, _d in shared.requests].count("StartReplayBuffer")
    n = asked()
    refuses(shared, "StopReplayBuffer")
    r._command("rest", True)
    assert r._buffer_over and shared.replay is True
    shared.at_request = None
    if who == "the user":
        shared.replay = False
        c = r._client()
        try:
            assert r._buffer_state(c) is False                  # the recordings page asked
        finally:
            c.close()
    r._own_next = 0.0
    r._idle_work()
    assert not shared.replay and not r._buffer_over
    r._command("game", True)
    assert asked() == n + (who == "fog scout") and bool(shared.replay) is (who == "fog scout")
    shared.replay = False                                       # once for each such stop, not more often
    r._next_check = 0
    r._recheck()
    assert asked() == n + (who == "fog scout")


def test_one_the_user_started_while_ours_was_still_to_be_stopped_goes_on(shared, tmp_path):
    """The recordings page asked meanwhile and heard that ours had ended."""
    r = in_game(shared, tmp_path)
    refuses(shared, "StopReplayBuffer")
    r._command("game", False)
    assert r._buffer_over
    shared.at_request, shared.replay = None, False              # the user stopped it
    c = r._client()
    try:
        assert r._buffer_state(c) is False
    finally:
        c.close()
    shared.replay, n = True, len(shared.requests)               # … and starts one of their own
    r._idle_work()
    assert shared.replay is True and "StopReplayBuffer" not in [k for k, _d in shared.requests[n:]]


def test_a_buffer_obs_did_not_stop_is_asked_again_after_the_click_on_the_way_back(shared, tmp_path):
    r = in_game(shared, tmp_path)
    r._command("own_back", None)
    assert said(r) == [LATER] and shared.replay is True
    refuses(shared, "StopReplayBuffer")
    r._command("game", False)
    shared.at_request = None
    r._own_next = 0.0
    r._idle_work()
    assert not shared.replay and tuple(shared.at) == HOME and said(r)[-1] == BACK


def test_a_connection_cut_at_the_stop_is_opened_again(shared, tmp_path):
    r = in_game(shared, tmp_path)

    def cut(_n, kind):
        if kind == "StopReplayBuffer":
            shared.at_request = None
            raise OSError("gone")
    shared.at_request = cut
    r._command("game", False)
    look(r)
    assert not shared.replay and tuple(shared.at) == HOME


def test_one_the_user_started_after_ours_had_ended_is_not_stopped(shared, tmp_path):
    r = in_game(shared, tmp_path)

    def ended(_n, kind):
        if kind == "StopReplayBuffer":
            shared.replay = False
            return 501
    shared.at_request = ended
    r._command("game", False)
    shared.at_request, shared.replay, n = None, True, len(shared.requests)
    for _n in range(3):
        r._own_next = 0.0
        r._idle_work()
    assert shared.replay is True and "StopReplayBuffer" not in [k for k, _d in shared.requests[n:]] and HELD in said(r)


@pytest.mark.parametrize("when", ["at the end", "in the game", "started anew"])
def test_a_buffer_not_known_to_be_ours_is_left_to_the_user(shared, tmp_path, when):
    """OBS was not reached for a moment: the one that answers afterwards may be another one."""
    r = in_game(shared, tmp_path)
    if when == "started anew":
        r = recorder(shared, tmp_path)
        r._game = False
    else:
        with without_obs(r):
            if when == "in the game":
                r._next_check = 0.0
                r._recheck()
            else:
                r._command("game", False)
        r._command("game", False)
    n = len(shared.requests)
    for told in ([], [HELD], []):                               # once, and not while one may just be ending
        r._own_next = 0.0
        r._idle_work()
        assert said(r) == told
    assert shared.replay is True and "StopReplayBuffer" not in [k for k, _d in shared.requests[n:]] and tuple(shared.at) == OURS
    shared.replay = False                                       # the user did it
    look(r)
    assert tuple(shared.at) == HOME and said(r) == [READY]


def test_an_obs_that_was_busy_when_dbd_started_stays_for_this_game(shared, tmp_path):
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    shared.stream = True
    r._command("game", True)
    assert said(r)[-1] == BUSY
    shared.stream, n = False, len(shared.requests)
    r._command("config", obsrec.replace(r._plain, clip_s=99))
    r._recheck()
    assert r._ready and tuple(shared.at) == HOME and not moves(shared, n) and obsown.text(BUSY) in r.status
    r._command("game", False)
    r._command("game", True)
    assert tuple(shared.at) == OURS


def test_a_recording_that_kept_obs_where_it_is_does_not_count_for_the_whole_game(shared, tmp_path):
    """Only looked at under a recording of ours: that is no "busy when DBD started"."""
    r = recorder(shared, tmp_path)
    r._command("own_make", None)
    r._game, r.active, r._next_check = True, {"t": 1.0}, 0.0
    r._recheck()
    assert tuple(shared.at) == HOME
    r.active, r._ready, r._next_check = None, False, 0.0
    r._recheck()
    assert tuple(shared.at) == OURS


def test_a_recording_that_ran_when_dbd_started_keeps_obs_there_for_this_game(shared, tmp_path):
    r = recorder(shared, tmp_path, buffer_auto=False)
    r._command("own_make", None)
    r._command("rec_start", {"t": 1.0})
    assert r.active and shared.recording
    r._command("game", True)
    r._command("rec_stop", None)
    r._finish({})
    assert r.active is None and not shared.recording
    r._command("config", obsrec.replace(r._plain, clip_s=99))
    r._recheck()
    assert r._ready and tuple(shared.at) == HOME
    r._command("game", False)
    r._command("game", True)
    assert tuple(shared.at) == OURS


# ------------------------------------------------------------------ in the middle of something
def test_a_command_under_way_at_the_click_writes_nothing_more(shared, tmp_path):
    """The recorder's thread hears of the click only after the command it is at."""
    r = with_sources(shared, tmp_path)
    r._command("game", True)
    shared.inputs["Mic/Aux"]["muted"] = True
    clicked = []

    def click(_n, kind):
        if kind == "GetInputList" and not clicked:
            clicked.append(len(shared.requests))
            r.own_want(True)
    shared.at_request = click
    r._command("audio", None)
    assert clicked and writes(shared.requests[clicked[0]:]) == []
    shared.at_request = None
    while not r.cmds.empty():
        r._command(*r.cmds.get())
    assert stored(tmp_path) == State(wanted=True) and not r._own_hold.is_set()
    r._command("own_want", False)
    r._recheck()
    assert "SetInputMute" in writes(shared.requests[clicked[0]:])


def test_a_connection_cut_after_the_way_back_leaves_nothing_of_ours_behind(shared, tmp_path):
    r = recorder(shared, tmp_path, audio=False, window=False, buffer_auto=False)
    plain = r.cfg
    r._command("own_make", None)
    r._command("game", True)
    assert r.cfg.audio
    shared.stream = True
    r._command("own_back", None)
    shared.stream = False

    def cut(_n, kind):                                          # the first question after OBS is there
        if tuple(shared.at) == HOME and not stored(tmp_path).half:
            raise OSError("gone")
    shared.at_request = cut
    r._next_check = 0.0
    r._recheck()
    assert tuple(shared.at) == HOME and r.cfg == plain and r._routed is None
    shared.at_request, users, n = None, shared.users(), len(shared.requests)
    r._command("config", obsrec.replace(plain, tracks=not plain.tracks))
    r._command("audio", None)
    r._recheck()
    assert writes(shared.requests[n:]) == [] and shared.users() == users


@pytest.mark.parametrize("name", ["Mic/Aux", obsrec.AUDIO_APPS["discord"][0]])
def test_a_buffer_begun_after_the_user_went_into_ours_has_nothing_that_is_off(shared, tmp_path, name):
    r, ours = loud_in_ours(shared, tmp_path)
    shared.stream, shared.replay = True, None
    r._command("game", True)
    assert r._ready and tuple(shared.at) == HOME and not r._buffer_tried
    shared.stream = False
    shared.at[1] = "Fog Scout"                                  # the user, in OBS
    shared.come_into("Fog Scout")
    refuses(shared, "SetInputMute", only=lambda d: d["inputName"] == name)
    r._next_check = 0.0
    r._recheck()
    assert not shared.replay and "Ton in OBS" in r.status
    shared.at_request, r._next_check = None, 0.0
    r._recheck()
    assert shared.replay is True and all(ours[k]["muted"] for k in ("Mic/Aux", obsrec.AUDIO_APPS["discord"][0]))


def test_a_choice_while_obs_answers_not_ready_before_a_move_counts(near, tmp_path):
    """The last question before a move is asked again: where OBS is was seen before that."""
    obs = near(inputs=CAMERA)
    obs.collections["Stream"] = {"inputs": {}, "scenes": {}}
    r = quiet(obs, tmp_path)
    r._command("own_make", None)
    said(r)
    seen = []

    def not_ready(_n, kind):
        if obs.at[0] == OURS[0] and kind == "GetRecordStatus":          # before the second move
            seen.append(kind)
            if len(seen) == 2:
                obs.at[1] = "Stream"
            if len(seen) <= 2:
                return 207
    obs.at_request = not_ready
    r._command("game", True)
    assert len(seen) >= 2 and obs.at[1] == "Stream" and moves(obs)[-1] == ("SetCurrentProfile", "Fog Scout")
    assert said(r)[-1] == CHOSEN


# ------------------------------------------------------------------ everybody else
def test_without_ours_not_one_request_is_new(make_obs, tmp_path):
    """A whole game with and without the file's place: the same requests, one by one."""
    lists = []
    for own in ("", str(tmp_path / obsown.FILE)):
        obs = make_obs(inputs=CAMERA)
        obs.profile[("SimpleOutput", "RecRB")] = "true"
        obs.replay = False
        users = obs.users()
        r = recorder(obs, tmp_path, pre=False)
        r.own = Own(own)
        for cmd, arg in (("test", None), ("game", True), ("audio", None), ("start", {"t": 1.0, "label": "Map"}), ("poll", None),
                         ("rec_stop", None), ("quality", {"profile": [("AdvOut", "RecRescale", "false")]}), ("game", False)):
            r._command(cmd, arg)
            r._idle_work()
        lists.append(obs.requests)
        assert obs.at == list(HOME) and users[0][0] == "Main"
        assert {"GetProfileList", "GetSceneCollectionList", *MOVES}.isdisjoint(k for k, _d in obs.requests)
    assert lists[0] == lists[1] and len(lists[0]) > 30


def test_the_quality_button_leaves_ours_alone(shared, tmp_path):
    r = recorder(shared, tmp_path, buffer_auto=False)
    r._command("own_make", None)
    r._command("game", True)
    was = copy.deepcopy(shared.profile)
    while not r.posted.empty():
        r.posted.get()
    r._command("quality", {"profile": [("SimpleOutput", "RecQuality", "Stream")], "restore": True})
    assert shared.profile == was and "obs_quality" not in [r.posted.get()[0] for _n in range(r.posted.qsize())]


# ------------------------------------------------------------------ the tracks of the simple mode
@pytest.mark.parametrize("quality, form, tracks, mask", [
    ("HQ", "hybrid_mp4", "31", 31), ("Small", "mkv", "3", 3), ("Stream", "mkv", "31", 0), ("Lossless", "mkv", "31", 0),
    ("HQ", "flv", "31", 0), ("", "mkv", "31", 0), ("HQ", "mkv", "", 0)])
def test_the_simple_mode_writes_the_tracks_it_has_ticked(fresh, tmp_path, quality, form, tracks, mask):
    fresh.profile = {("Output", "Mode"): "Simple", ("AdvOut", "RecTracks"): "31", ("SimpleOutput", "RecQuality"): quality,
                     ("SimpleOutput", "RecFormat2"): form, ("SimpleOutput", "RecTracks"): tracks}
    r = recorder(fresh, tmp_path)
    c = r._client()
    try:
        told = r._profile_tracks(c)
    finally:
        c.close()
    assert obsrec.rec_track_mask(*told) == mask
    assert (obsrec.profile_hint(*told) == "") == (mask == 31)


def test_a_round_in_ours_knows_its_tracks(shared, tmp_path):
    r = recorder(shared, tmp_path, audio_discord=True, pre=False)
    r._command("own_make", None)
    r._command("game", True)
    shared.inputs[obsrec.WINDOW_SOURCE]["video"] = True         # a picture has no sound
    r._command("start", {"t": 1.0, "label": "Map"})
    assert r.active["tracks"] == 31 and "dbd" in r.active["sources"]
    r._command("rec_stop", None)


# ------------------------------------------------------------------ the small things
def test_the_encoder_follows_the_card():
    assert [obsown.encoder_for(c) for c in (["NVIDIA GeForce RTX 4070", "Intel(R) UHD"], ["AMD Radeon RX 7800"], ["Radeon Pro"],
                                            ["Intel(R) Arc(TM) 140V"], ["Something"], [])] == ["nvenc", "amd", "amd", "qsv", "x264", "x264"]


def test_the_buffer_holds_the_clip_and_never_too_much_memory():
    assert obsown.buffer_for(30, 1920, 1080) == (40, 512)
    assert obsown.buffer_for(60, 2560, 1440) == (70, 580)
    assert obsown.buffer_for(120, 3840, 2160) == (130, 2048)


def test_a_picture_larger_than_obs_takes_is_made_smaller_as_a_whole():
    assert obsown.output_for(2560, 1440) == (2560, 1440)
    assert obsown.output_for(5120, 1440) == (4096, 1152)


@pytest.mark.parametrize("raw", [b"", b"{}", b"[]", b"\xff", b'{"profile": 1}',
                                 *(json.dumps({**dict(profile="Main", collection="", mark="", before=["a", "b"], only=False, made=True,
                                                      place="in", half=False, wanted=True), key: value}).encode()
                                   for key, value in (("before", ["a"]), ("before", ["a", 1]), ("place", "there"), ("mark", None),
                                                      ("wanted", 1), ("half", "")))])
def test_a_broken_file_is_none(tmp_path, raw):
    (tmp_path / obsown.FILE).write_bytes(raw)
    own = Own(str(tmp_path / obsown.FILE))
    assert own.state == State() and own.words() == ""


def test_every_word_has_its_text():
    words = {v for k, v in vars(obsown).items() if k.isupper() and isinstance(v, str) and v.islower() and len(v) < 10} - {
        obsown.IN, obsown.OUT}
    assert set(obsown.TEXTS) == words and obsown.GOOD < words and FAILED in words
    assert recquality.SIMPLE_BEST == "HQ"
