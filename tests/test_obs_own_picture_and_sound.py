"""FSC-0127: in Fog Scout's own profile OBS records DBD in its full size, and its microphone and PC sound are there when they are switched
on – never a moment before. Every OBS in here is made up (test_obs_own_profile.Obs), every window too."""
import json
import types

import pytest
from test_obs_own_profile import CAMERA, HOME, OURS, Obs, recorder, stored

from fogscout import capture, obsoverlay, obsown, obsrec, sysinfo
from fogscout.i18n import _

MIC, DESKTOP = "Fog Scout – Mikrofon", "Fog Scout – PC-Ton"
WIDE, NEW = (3440, 1440), (1920, 1080)
picture_size = obsrec._picture_size


@pytest.fixture(autouse=True)
def quick(monkeypatch):
    monkeypatch.setattr(obsown, "POLL_S", 0.001)
    monkeypatch.setattr(obsown, "ARRIVE_S", 0.2)
    monkeypatch.setattr(sysinfo, "card_names", lambda: ["NVIDIA GeForce RTX 4070"])
    monkeypatch.setattr(obsrec, "_top_windows", lambda: [("OBS 33.0.3 - Profil: X", "Qt")])
    monkeypatch.setattr(obsrec, "SIZE_S", 0)
    size(monkeypatch, (2560, 1440))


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


def size(monkeypatch, wh):
    monkeypatch.setattr(obsrec, "_picture_size", lambda _screen: wh)


def canvas(obs, profile="Fog Scout"):
    v = obs.videos[profile]
    return (v["baseWidth"], v["baseHeight"]), (v["outputWidth"], v["outputHeight"])


def picture(obs):
    items = obs.collections["Fog Scout"]["scenes"]["Szene"]
    return next(i for i in items if i["sourceName"] == obsrec.WINDOW_SOURCE)["transform"]


def bounds(obs):
    return picture(obs)["boundsWidth"], picture(obs)["boundsHeight"]


def made(make_obs, tmp_path, **kw):
    """Ours is there, OBS is in the user's own set-up."""
    obs = make_obs(inputs=CAMERA)
    r = recorder(obs, tmp_path, **kw)
    r._command("own_make", None)
    return obs, r


def as_before(obs, tmp_path):
    """What an earlier version left: the size OBS gave, and no note of it."""
    obs.videos["Fog Scout"].update(baseWidth=1920, baseHeight=1080, outputWidth=1920, outputHeight=1080)
    picture(obs).update(boundsWidth=1920, boundsHeight=1080)
    path = tmp_path / obsown.FILE
    d = json.loads(path.read_text(encoding="utf-8"))
    del d["canvas"]
    path.write_text(json.dumps(d), encoding="utf-8")


# ------------------------------------------------------------------ the size
@pytest.mark.parametrize("window, want", [(WIDE, WIDE), ((1280, 720), (1280, 720)), ((5120, 1440), (4096, 1152))])
def test_a_new_profile_records_the_size_of_the_game(make_obs, tmp_path, monkeypatch, window, want):
    size(monkeypatch, window)
    theirs = Obs(tmp_path).users()
    obs, _r = made(make_obs, tmp_path)
    assert canvas(obs) == (want, want) and bounds(obs) == want and stored(tmp_path).canvas == want
    assert obs.videos["Fog Scout"]["fpsNumerator"] == 60
    assert int(obs.profiles["Fog Scout"][("SimpleOutput", "RecRBSize")]) == obsown.buffer_for(30, *want)[1]
    assert obs.videos["Main"] == dict(theirs)["Main"]                           # the user's own


def test_a_size_nobody_knows_leaves_the_one_of_obs(make_obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "_picture_size", lambda _screen: (0, 0))
    obs, _r = made(make_obs, tmp_path)
    assert canvas(obs) == (NEW, NEW) and bounds(obs) == NEW


def test_a_profile_made_before_is_put_right_when_obs_comes_into_it(make_obs, tmp_path, monkeypatch):
    obs, r = made(make_obs, tmp_path, clip_s=60)
    as_before(obs, tmp_path)
    theirs = obs.users()
    size(monkeypatch, WIDE)
    r = recorder(obs, tmp_path, clip_s=60)
    assert obs.profiles["Fog Scout"][("SimpleOutput", "RecRBSize")] == "580"
    r._command("game", True)
    assert tuple(obs.at) == OURS and canvas(obs) == (WIDE, WIDE) and bounds(obs) == WIDE and stored(tmp_path).canvas == WIDE
    assert int(obs.profiles["Fog Scout"][("SimpleOutput", "RecRBSize")]) == obsown.buffer_for(60, *WIDE)[1] > 580
    asked = [k for k, _d in obs.requests]
    assert asked.index("SetVideoSettings", asked.index("SetVideoSettings") + 1) < asked.index("StartReplayBuffer")
    assert obs.users() == theirs


@pytest.mark.parametrize("noted", [True, False])
@pytest.mark.parametrize("base, out", [((2560, 1080), (2560, 1080)), (NEW, (1280, 720)), (WIDE, NEW)])
def test_a_size_the_user_chose_in_ours_stays(make_obs, tmp_path, monkeypatch, noted, base, out):
    size(monkeypatch, WIDE)
    obs, r = made(make_obs, tmp_path)
    if not noted:
        as_before(obs, tmp_path)
    obs.videos["Fog Scout"].update(baseWidth=base[0], baseHeight=base[1], outputWidth=out[0], outputHeight=out[1])
    r = recorder(obs, tmp_path)
    size(monkeypatch, (2560, 1440))
    r._command("game", True)
    assert tuple(obs.at) == OURS and canvas(obs) == (base, out)


def test_an_output_obs_cut_to_its_encoder_is_still_ours(make_obs, tmp_path, monkeypatch):
    size(monkeypatch, (1366, 768))
    obs, r = made(make_obs, tmp_path)
    obs.videos["Fog Scout"]["outputWidth"] = 1364                               # as OBS 33 does
    size(monkeypatch, WIDE)
    r._command("game", True)
    assert canvas(obs) == (WIDE, WIDE)


def test_another_window_is_followed_at_the_next_start_of_the_game(make_obs, tmp_path, monkeypatch):
    """Also a smaller one, and the picture with it."""
    size(monkeypatch, WIDE)
    obs, r = made(make_obs, tmp_path)
    size(monkeypatch, (2560, 1600))
    r._command("game", True)
    assert canvas(obs) == ((2560, 1600), (2560, 1600)) and bounds(obs) == (2560, 1600)


def test_without_the_window_a_size_that_was_set_stays(make_obs, tmp_path, monkeypatch):
    size(monkeypatch, (1280, 720))
    obs, r = made(make_obs, tmp_path)
    monkeypatch.setattr(obsrec, "_picture_size", lambda screen: WIDE if screen else (0, 0))
    r._command("game", True)
    assert canvas(obs) == ((1280, 720), (1280, 720))


@pytest.mark.parametrize("runs", ["recording", "stream", "cam", "replay"])
def test_the_size_is_never_changed_while_obs_puts_something_out(make_obs, tmp_path, monkeypatch, runs):
    obs = make_obs()                                                            # nothing else in it: OBS stays in ours
    r = recorder(obs, tmp_path)
    r._command("own_make", None)
    size(monkeypatch, WIDE)
    n = len(obs.requests)
    setattr(obs, runs, "by hand.mkv" if runs == "recording" else True)
    r.own.enter(r._client(), 90)
    assert obs.profiles["Fog Scout"][("SimpleOutput", "RecRBTime")] == "100"     # longer clips are asked for all the same
    assert "SetVideoSettings" not in [k for k, _d in obs.requests[n:]] and stored(tmp_path).canvas == (2560, 1440)
    setattr(obs, runs, None if runs in ("recording", "cam") else False)
    r.own.enter(r._client(), 30)
    assert canvas(obs) == (WIDE, WIDE)


def test_a_picture_the_user_placed_stays_where_it_is(make_obs, tmp_path, monkeypatch):
    obs, r = made(make_obs, tmp_path)
    picture(obs).update(positionX=100)
    size(monkeypatch, WIDE)
    r._command("game", True)
    assert canvas(obs) == (WIDE, WIDE) and picture(obs)["positionX"] == 100 and bounds(obs) == (2560, 1440)


def test_a_size_obs_refuses_does_not_stop_the_recording(make_obs, tmp_path, monkeypatch):
    obs, r = made(make_obs, tmp_path)
    size(monkeypatch, WIDE)
    obs.at_request = lambda _n, kind: 500 if kind == "SetVideoSettings" else None
    assert r.own.enter(r._client(), 90) == (obsown.IN, "")
    assert obs.profiles["Fog Scout"][("SimpleOutput", "RecRBTime")] == "100"     # the rest is done all the same
    r._command("game", True)
    assert tuple(obs.at) == OURS and r._ready and stored(tmp_path).canvas == (2560, 1440)
    r._begin({"t": 1.0, "label": "A"})
    assert obs.recording


@pytest.mark.parametrize("bad", [[1, 2, 3], [1.5, 2], ["a", "b"], [-1, 2], 7])
def test_a_note_that_is_no_size_is_not_believed(bad):
    d = json.loads(json.dumps({k: getattr(obsown.State(), k) for k in obsown.State.__dataclass_fields__}))
    assert obsown.read_state(json.dumps(d).encode()) == obsown.State()
    with pytest.raises((ValueError, TypeError)):
        obsown.read_state(json.dumps(dict(d, canvas=bad)).encode())


def test_the_size_is_that_of_the_game_or_of_its_screen(monkeypatch):
    seen = types.SimpleNamespace(width=3440, height=1440, minimized=False, monitor=(1920, 0, 3440, 1400))
    monkeypatch.setattr(capture, "find_game_window", lambda *_a: seen)
    monkeypatch.setattr(capture, "monitors", lambda: [(0, 0, 1920, 1080), (1920, 0, 3440, 1440)])
    monkeypatch.setattr(capture, "_screen_metrics", lambda: (1920, 1080))
    assert picture_size(False) == (3440, 1440)
    seen.width, seen.height = 2560, 1080
    assert picture_size(False) == (2560, 1080)
    seen.width, seen.height = 160, 28                                          # what Windows says of a minimized one
    assert picture_size(False) == (3440, 1440)
    seen.minimized, seen.width, seen.height = True, 2560, 1080
    assert picture_size(False) == (3440, 1440)
    monkeypatch.setattr(capture, "find_game_window", lambda *_a: None)
    assert picture_size(True) == (1920, 1080) and picture_size(False) == (0, 0)
    monkeypatch.setattr(capture, "find_game_window", lambda *_a: 1 / 0)
    assert picture_size(True) == (0, 0)


def test_a_window_that_is_still_growing_is_measured_again(make_obs, tmp_path, monkeypatch):
    monkeypatch.setattr(capture, "monitors", lambda: [(0, 0, *WIDE)])
    obs, r = made(make_obs, tmp_path)
    sizes = [(1280, 720), (1600, 900), WIDE, (800, 600)]
    monkeypatch.setattr(obsrec, "_picture_size", lambda _screen: sizes.pop(0))
    r._command("game", True)
    assert canvas(obs) == (WIDE, WIDE) and sizes == [(800, 600)]                # it fills its screen: asked no more
    sizes[:] = [(1280, 720), (1280, 720), WIDE]
    assert r._own_size(False) == (1280, 720) and sizes == [WIDE]
    sizes[:] = [(900 + n, 700) for n in range(50)]
    assert r._own_size(False) == (900 + obsrec.SIZE_TRIES, 700)                 # never without end
    sizes[:] = [WIDE, (1, 1)]
    monkeypatch.setattr(capture, "monitors", lambda: [])
    assert r._own_size(False) == WIDE and len(sizes) == 1                       # what our canvas has already


def test_only_an_item_as_we_fit_it_is_fitted_again():
    tf = {"boundsType": "OBS_BOUNDS_SCALE_INNER", "alignment": 5, "boundsAlignment": 0, "boundsWidth": 1920, "boundsHeight": 1080,
          "positionX": 0, "positionY": 0}
    assert obsoverlay.fitted_to({"sceneItemTransform": tf}, *NEW)
    for change in ({"boundsWidth": 1900}, {"positionY": 9}, {"rotation": 90}, {"cropLeft": 5}, {"boundsType": "OBS_BOUNDS_NONE"}):
        assert not obsoverlay.fitted_to({"sceneItemTransform": dict(tf, **change)}, *NEW)
    assert not obsoverlay.fitted_to({"sceneItemTransform": tf, "sceneItemLocked": True}, *NEW)


# ------------------------------------------------------------------ the sound
def heard(obs, name) -> bool:
    """A source is in the recording: not muted, and shown in the scene."""
    there = obs.collections.get("Fog Scout", {"inputs": {}, "scenes": {}})
    return name in there["inputs"] and not there["inputs"][name]["muted"] and any(
        i["sourceName"] == name and i["sceneItemEnabled"] for items in there["scenes"].values() for i in items)


def watch(obs, names=(MIC, DESKTOP)) -> list:
    """What was heard before each request from now on, with the tracks it was on."""
    log = []

    def look(_n, kind):
        there = obs.collections.get("Fog Scout", {"inputs": {}})["inputs"]
        log.append((kind, {n: tuple(t for t in "123456" if (there[n].get("tracks") or dict.fromkeys("123456", True))[t])
                           for n in names if heard(obs, n)}))
    obs.at_request = look
    return log


@pytest.mark.parametrize("key, name, kind, tracks", [("mic", MIC, "wasapi_input_capture", "14"), ("desktop", DESKTOP, "wasapi_output_capture", "1")])
def test_what_is_switched_on_is_heard_in_ours(make_obs, tmp_path, key, name, kind, tracks):
    obs, r = made(make_obs, tmp_path, **{"audio_" + key: True})
    theirs, log = obs.users(), watch(obs)
    r._command("game", True)
    source = obs.collections["Fog Scout"]["inputs"][name]
    assert source["inputKind"] == kind and source["inputSettings"] == {"device_id": "default", obsown.KEY: key} and heard(obs, name)
    assert {n for n in (MIC, DESKTOP) if n in obs.inputs} == {name}
    first = next(i for i, (_k, on) in enumerate(log) if on)
    assert all(on == {name: tuple(tracks) + ("6",)} for _k, on in log[first:])   # never on the track of the game or of Discord
    assert first < [k for k, _on in log].index("StartReplayBuffer")
    assert ("mic" in r._routed) == (key == "mic") and obs.users() == theirs
    steps = [(k, d.get("inputMuted")) for k, d in obs.requests if d.get("inputName") == name]      # the order of docs/regeln/obs.md
    at = steps.index(("CreateInput", None))
    assert [d["sceneItemEnabled"] for k, d in obs.requests if k == "CreateInput" and d["inputName"] == name] == [False]
    assert steps[at + 1:at + 4] == [("SetInputMute", True), ("SetInputAudioTracks", None), ("SetInputMute", False)]


def test_what_is_switched_off_is_not_even_made(make_obs, tmp_path):
    obs, r = made(make_obs, tmp_path)
    r._command("game", True)
    r._begin({"t": 1.0, "label": "A"})
    assert obs.recording and not {MIC, DESKTOP} & set(obs.inputs)


@pytest.mark.parametrize("key, name", [("mic", MIC), ("desktop", DESKTOP)])
def test_switched_off_again_it_is_muted_before_anything_is_kept_or_recorded(make_obs, tmp_path, key, name):
    obs, r = made(make_obs, tmp_path, **{"audio_" + key: True})
    r._command("game", True)
    r._command("game", False)
    assert heard(obs, name)
    log = watch(obs)
    r = recorder(obs, tmp_path)                                                 # a new start of Fog Scout, with it switched off
    r._command("game", True)
    r._begin({"t": 1.0, "label": "A"})
    kinds = [k for k, _on in log]
    assert obs.recording and not heard(obs, name)
    assert all(not on for k, on in log[kinds.index("StartReplayBuffer"):])
    obs.inputs[name]["muted"] = False                                           # by hand in OBS, and the next round begins
    r._finish({})
    n = len(log)
    r._begin({"t": 2.0, "label": "B"})
    assert all(not on for k, on in log[n:] if k == "StartRecord") and not heard(obs, name)


@pytest.mark.parametrize("key, name, theirs", [("mic", MIC, "Mic/Aux"), ("desktop", DESKTOP, "Desktop-Audio")])
def test_the_one_of_obs_is_used_and_never_both(make_obs, tmp_path, key, name, theirs):
    obs, r = made(make_obs, tmp_path, **{"audio_" + key: True})
    obs.collections["Fog Scout"]["inputs"][theirs] = {"muted": True}
    r._command("game", True)
    assert name not in obs.inputs and not obs.inputs[theirs]["muted"]
    r._command("game", False)
    del obs.collections["Fog Scout"]["inputs"][theirs]
    r._command("game", True)
    r._own_next = 0.0
    r._ready = False
    r._setup(quiet=True)
    assert heard(obs, name)
    obs.inputs[theirs] = {"muted": True}                                        # switched on in OBS meanwhile
    r._ready = False
    r._setup(quiet=True)
    assert not heard(obs, name) and not obs.inputs[theirs]["muted"]


def test_a_microphone_the_user_put_into_ours_is_enough(make_obs, tmp_path):
    obs, r = made(make_obs, tmp_path, audio_mic=True)
    obs.collections["Fog Scout"]["inputs"]["My mic"] = {"muted": False, "inputKind": "wasapi_input_capture"}
    r._command("game", True)
    assert MIC not in obs.inputs and r._ready


@pytest.mark.parametrize("later", [True, False])
def test_what_breaks_off_while_it_is_made_is_never_heard_by_mistake(make_obs, tmp_path, later):
    """``later``: whether it is still switched on when OBS is there again."""
    n = 0
    while True:
        n += 1
        obs, r = made(make_obs, tmp_path, audio_mic=True)
        log, count = watch(obs), 0
        look = obs.at_request

        def fails(k, kind, n=n, look=look):
            nonlocal count
            look(k, kind)
            count += "CreateInput" in [a for a, _on in log] and kind.startswith(("Set", "Create"))
            return 500 if count == n else None
        obs.at_request = fails
        r._command("game", True)
        over = count < n
        obs.at_request = look
        r = recorder(obs, tmp_path, audio_mic=later)
        del log[:]
        r._command("game", True)
        r._begin({"t": 1.0, "label": "A"})
        assert heard(obs, MIC) == later and obs.recording, n
        assert all(set(on.get(MIC, "")) <= set("146") for _k, on in log), n
        obs.stop()
        (tmp_path / obsown.FILE).unlink()
        if over:
            break
    assert n > 5


def test_in_the_users_own_set_up_nothing_is_made_and_the_status_says_what_is_missing(make_obs, tmp_path):
    obs = make_obs()
    del obs.inputs["Mic/Aux"], obs.inputs["Desktop-Audio"]
    r = recorder(obs, tmp_path, audio=True, audio_mic=True, audio_desktop=True)
    r._command("game", True)
    assert not {MIC, DESKTOP} & set(obs.inputs) and "kein Mikrofon" in r.status
    obs.inputs["My mic"] = {"muted": False, "inputKind": "wasapi_input_capture"}
    r._ready = False
    r._setup(quiet=True)
    assert "kein Mikrofon" not in r.status
    del obs.inputs["My mic"]
    r.cfg.audio_mic = r._ready = False
    r._setup(quiet=True)
    assert "kein Mikrofon" not in r.status


@pytest.mark.parametrize("discord", [True, False])
def test_the_pc_sound_says_when_it_has_discord_all_the_same(make_obs, tmp_path, discord):
    obs, r = made(make_obs, tmp_path, audio_desktop=True, audio_discord=discord)
    r._command("game", True)
    told = _("„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.")
    assert heard(obs, DESKTOP) and (told in r.status) == (not discord)


@pytest.mark.parametrize("there", [True, False])
def test_so_does_the_pc_sound_of_the_users_own_set_up(make_obs, tmp_path, there):
    obs = make_obs()
    if not there:
        del obs.inputs["Desktop-Audio"]
    r = recorder(obs, tmp_path, audio=True, audio_desktop=True, audio_discord=False)
    r._command("game", True)
    told = _("„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.")
    assert (told in r.status) == there and DESKTOP not in obs.inputs


def test_the_trial_knows_ours_from_theirs(make_obs, tmp_path):
    """In ours they are muted as any other of ours; in the user's own set-up nobody mutes one with such a name."""
    obs, r = made(make_obs, tmp_path)
    obs.inputs[MIC] = {"muted": False, "inputKind": "wasapi_input_capture", "inputSettings": {obsown.KEY: "mic"}}
    c = r._client()
    assert MIC in r._voices(c, False) and MIC not in r._voices(c, True)


def in_ours(obs):
    """The user walks into our profile and collection by hand."""
    obs.at[:] = OURS


def renamed(obs, name, new):
    there = obs.collections["Fog Scout"]
    there["inputs"][new] = there["inputs"].pop(name)
    for items in there["scenes"].values():
        for i in items:
            i["sourceName"] = new if i["sourceName"] == name else i["sourceName"]


@pytest.mark.parametrize("key, name", [("mic", MIC), ("desktop", DESKTOP)])
def test_ours_under_another_name_still_follows_its_switch(make_obs, tmp_path, key, name):
    obs, r = made(make_obs, tmp_path, **{"audio_" + key: True})
    r._command("game", True)
    renamed(obs, name, "Headset")
    setattr(r.cfg, "audio_" + key, False)
    r._audio_now()
    assert not heard(obs, "Headset")
    setattr(r.cfg, "audio_" + key, True)
    r._audio_now()
    assert heard(obs, "Headset") and name not in obs.inputs                      # and no second one
    tracks = obs.inputs["Headset"]["tracks"]
    assert {t for t in "12345" if tracks[t]} == {"mic": {"1", "4"}, "desktop": {"1"}}[key]


def test_nothing_is_made_in_the_users_collection_after_they_left_ours_by_hand(make_obs, tmp_path):
    obs, r = made(make_obs, tmp_path)
    r._command("own_back", None)
    in_ours(obs)
    r._command("game", True)
    assert r._own_where == obsown.IN
    obs.at[:] = HOME
    del obs.inputs["Mic/Aux"]
    r.cfg.audio = r.cfg.audio_mic = True
    r._audio_now()
    assert MIC not in obs.inputs


@pytest.mark.parametrize("sound", [False, True])
def test_after_leaving_ours_by_hand_the_users_switch_for_the_sound_counts(make_obs, tmp_path, sound):
    """In ours the sound is always set. Back in their own, with that switched off, a click on the microphone opened the muted one
    of OBS and made two sources there."""
    obs, r = made(make_obs, tmp_path, audio=sound)
    r._command("own_back", None)
    obs.inputs["Mic/Aux"]["muted"] = True
    in_ours(obs)
    r._command("game", True)
    assert r._own_where == obsown.IN and r.cfg.audio
    obs.at[:] = HOME
    before = obs.users()
    (r._plain or r.cfg).audio_mic = r.cfg.audio_mic = True
    r._command("audio", None)
    assert obs.inputs["Mic/Aux"]["muted"] is not sound and (obs.users() == before) is not sound


@pytest.mark.parametrize("own", [True, False])
def test_switched_off_during_a_recording_by_hand_it_is_not_heard_any_more(make_obs, tmp_path, own):
    """Without DBD, too: OBS may stay in ours, and the microphone was on."""
    if own:
        obs, r = made(make_obs, tmp_path, audio_mic=True)
        r._command("game", True)
        name = MIC
    else:
        obs, name = make_obs(), "Mic/Aux"
        r = recorder(obs, tmp_path, audio=True, audio_mic=True)
        obs.inputs[name]["muted"] = False
    r._manual_start({"t": 1.0, "label": "A"})
    r._game = False
    assert obs.recording and not obs.inputs[name]["muted"]
    (r._plain or r.cfg).audio_mic = r.cfg.audio_mic = False
    r._command("audio", None)
    assert obs.recording and obs.inputs[name]["muted"]


@pytest.mark.parametrize("rounds, game", [(True, False), (False, False), (False, True)])
def test_a_recording_by_hand_has_the_sound_that_is_chosen_now(make_obs, tmp_path, rounds, game):
    """Without DBD, or with the rounds' recordings off, nobody had set it since the switch was changed."""
    obs = make_obs()
    r = recorder(obs, tmp_path, audio=True, audio_mic=False, audio_desktop=True)
    r.cfg.on = rounds
    if game:
        r._command("game", True)
    obs.inputs["Desktop-Audio"]["muted"] = True
    said = []
    obs.at_request = lambda _n, kind: said.append(obs.inputs["Mic/Aux"]["muted"]) if kind == "StartRecord" else None
    r._manual_start({"t": 1.0, "label": "A"})
    assert obs.recording and said == [True] and not obs.inputs["Desktop-Audio"]["muted"]


def test_a_recording_by_hand_leaves_the_users_sound_alone_while_ours_is_chosen(make_obs, tmp_path):
    obs, r = made(make_obs, tmp_path, audio=True, audio_mic=False)
    before = obs.users()
    r._manual_start({"t": 1.0, "label": "A"})
    assert obs.recording and obs.at == list(HOME) and obs.users() == before


def test_a_new_source_has_its_tracks_also_when_the_others_have_none_of_ours(make_obs, tmp_path):
    obs, r = made(make_obs, tmp_path, audio_mic=True, tracks=False)
    log = watch(obs)
    r._command("game", True)
    assert heard(obs, MIC) and all(set(on.get(MIC, "")) <= set("146") for _k, on in log)


def test_tracks_that_were_changed_are_right_before_it_is_heard_again(make_obs, tmp_path):
    obs, r = made(make_obs, tmp_path, audio_mic=True)
    r._command("game", True)
    r.cfg.audio_mic = False
    r._audio_now()
    obs.inputs[MIC]["tracks"] = dict.fromkeys("123456", True)
    log = watch(obs)
    r.cfg.audio_mic = True
    r._audio_now()
    assert heard(obs, MIC) and all(set(on.get(MIC, "")) <= set("146") for _k, on in log)


@pytest.mark.parametrize("there", [True, False])
def test_the_trial_tells_of_discord_in_our_pc_sound(make_obs, tmp_path, there):
    """docs/regeln/obs.md: they are told and click once more – also before the source is made."""
    obs, r = made(make_obs, tmp_path, audio_desktop=True)
    if there:
        r._command("game", True)
        r._command("game", False)
    in_ours(obs)
    c = r._client()
    assert (DESKTOP in obs.inputs) == there and r._voices(c, True) == [DESKTOP]
    r.cfg.audio_discord = r.cfg.audio_mic = True
    assert r._voices(c, True) == []


def test_a_size_of_the_users_stays_when_only_the_collection_was_gone(make_obs, tmp_path, monkeypatch):
    obs, r = made(make_obs, tmp_path)
    obs.videos["Fog Scout"].update(baseWidth=1600, baseHeight=900, outputWidth=1600, outputHeight=900)
    del obs.collections["Fog Scout"]
    size(monkeypatch, WIDE)
    r._command("own_make", None)
    assert canvas(obs) == ((1600, 900), (1600, 900)) and r.own.state.made and "Fog Scout" in obs.collections


def test_nothing_is_measured_while_obs_puts_something_out(make_obs, tmp_path, monkeypatch):
    """Measuring may take seconds, and a round may be waiting for this thread."""
    obs, r = made(make_obs, tmp_path)
    r._command("game", True)                                                    # our buffer runs from here on
    asked = []
    monkeypatch.setattr(obsrec, "_picture_size", lambda _screen: asked.append(1) or (1280, 720))
    r._ready = False
    r._setup(quiet=True)
    assert obs.replay and not asked
