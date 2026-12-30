"""FSC-0099: who records – OBS, or Fog Scout itself. It is Fog Scout only after the user chose it and read what that means; nothing else
ever switches it on. Nothing here records: DBD's window is not looked for (``simulate``), and OBS is a stand-in."""
import copy
import json
import socket

import pytest

from fogscout import config, obsrec, ownrec
import test_uimodel

app_root = test_uimodel.app_root
KEYS = {"rec_source": "obs", "rec_own_told": False, "rec_own_pc": True, "rec_own_discord": False, "rec_own_mic": False, "rec_own_clip_pc": None}
CHOSEN = {"rec_source": "own", "rec_own_told": True}


@pytest.fixture
def start(app_root, monkeypatch):
    """start(**settings): the program with these settings; its recorder does only what a test gives it, and opens no connection."""
    from fogscout.app import App
    (app_root / "rec").mkdir()
    made = []
    monkeypatch.setattr(obsrec.Recorder, "start", lambda self: None)
    monkeypatch.setattr(obsrec.Recorder, "poll", lambda self: None)
    monkeypatch.setattr(obsrec.Recorder, "quit", lambda self, *a, **k: None)
    monkeypatch.setattr(obsrec.Recorder, "join", lambda self, *a, **k: None)

    def go(**settings):
        stored = {"welcome_seen": True, "rec_on": True, "rec_folder": str(app_root / "rec"), "rec_voices_told": True, **settings}
        (app_root / "settings.json").write_text(json.dumps({k: v for k, v in stored.items() if v is not ...}), encoding="utf-8")
        made.append(App(str(app_root), simulate=str(app_root / "sim")))
        _work(made[-1].recorder)
        return made[-1]
    yield go
    for app in made:
        app.recorder.active = None
        app.quit()


def _work(recorder):
    """What waits for the recorder's thread, done here."""
    while not recorder.cmds.empty():
        recorder._command(*recorder.cmds.get())


def _own(app) -> bool:
    return obsrec.by_itself(app.recorder)


# ---- the keys
def test_nobody_gets_it_without_choosing_it(start):
    assert {k: config.DEFAULTS[k] for k in KEYS} == KEYS and set(KEYS) <= set(config.LOCAL_KEYS)
    app = start(rec_audio_discord=True, rec_audio_mic=True)                       # settings from before
    assert {k: app.settings[k] for k in KEYS} == KEYS and not _own(app) and app.recorder._source is app.recorder.obs
    assert app._own_source is None and not app.recorder.cfg.own_told and not app.recorder._own_used


@pytest.mark.parametrize("stored, own", [
    (CHOSEN, True), ({"rec_source": "own"}, False), ({"rec_source": "own", "rec_own_told": 1}, False), ({"rec_own_told": True}, False),
    ({"rec_source": "obs", "rec_own_told": True}, False), ({"rec_source": "OWN", "rec_own_told": True}, False)],
    ids=["chosen", "not confirmed", "not a yes", "told only", "obs again", "no such one"])
def test_only_a_choice_that_was_confirmed_counts_at_the_start(start, stored, own):
    app = start(**stored)
    assert _own(app) is own and isinstance(app.recorder._source, ownrec.OwnSource) is own
    assert app.recorder.cfg.own_told is (stored.get("rec_own_told") is True)       # what a crash left is looked for all the same


def test_a_file_with_settings_never_switches_it_on(tmp_path):
    """Neither the choice nor a sound of it, nor recording itself where Fog Scout is the one that would."""
    here = copy.deepcopy(config.DEFAULTS)
    there = {**here, **CHOSEN, "rec_on": True, "rec_own_discord": True, "rec_own_mic": True, "rec_own_clip_pc": True}
    path = str(tmp_path / "a.json")
    config.export_settings(there, path)
    with open(path, encoding="utf-8") as fh:
        assert not set(json.load(fh)) & set(KEYS)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(there, fh)                                                      # one that was written by hand
    assert {k: config.read_backup(path, here)[k] for k in KEYS} == KEYS
    mine = {**here, **CHOSEN, "rec_on": False, "rec_own_mic": True}
    got = config.read_backup(path, mine)
    assert got["rec_on"] is False and got["rec_own_mic"] is True and got["rec_own_discord"] is False and got["rec_source"] == "own"
    assert config.read_backup(path, {**here, "rec_on": False})["rec_on"] is True   # with OBS as ever


def test_a_reset_leaves_obs(start):
    app = start(**CHOSEN, rec_own_discord=True, rec_own_clip_pc=True)
    assert {k: config.reset_data(app.settings.data)[k] for k in KEYS} == KEYS


# ---- what the recorder is told
@pytest.mark.parametrize("pc", [True, False])
@pytest.mark.parametrize("discord", [True, False])
@pytest.mark.parametrize("mic", [True, False])
def test_the_recorder_gets_the_tracks_of_its_own_switches(start, pc, discord, mic):
    """Those for OBS say the opposite."""
    app = start(**CHOSEN, rec_own_pc=pc, rec_own_discord=discord, rec_own_mic=mic, rec_audio_discord=not discord, rec_audio_mic=not mic)
    want = tuple(t for t, on in (("pc", pc), ("discord", discord), ("mic", mic)) if on)
    assert app.recorder._source._chosen() == want
    assert (app.recorder.cfg.audio_discord, app.recorder.cfg.audio_mic) == (not discord, not mic)


def test_switching_off_counts_before_the_recorder_gets_to_it(start):
    app = start(**CHOSEN, rec_own_discord=True, rec_pre=True)
    source = app.recorder._source
    assert source._allowed and source._chosen() == ("pc", "discord")
    app.settings.set("rec_own_discord", False)
    app._rec_setting()
    assert source._chosen() == ("pc",) and source._allowed and not app.recorder.cmds.empty()
    app.rec_on_var.set(False)
    app._rec_setting()
    assert not source._allowed
    app.rec_on_var.set(True)
    app._rec_setting()
    assert source._allowed
    app.settings.set("rec_source", "obs")
    app._rec_setting()
    assert not source._allowed and _own(app)                                      # … the recorder has not heard of it yet
    _work(app.recorder)
    assert not _own(app)
    app.settings.set("rec_source", "own")
    app._rec_setting()
    _work(app.recorder)
    assert app.recorder._source is source and source._allowed


def test_the_window_is_the_one_of_the_game_and_none_without_it(start, monkeypatch):
    from fogscout import app_settings
    app, asked = start(**CHOSEN), []
    monkeypatch.setattr(app_settings, "find_game_window", lambda known: asked.append(known) or "window")
    assert app._own_window() is None and asked == []                              # pictures are played instead of the screen
    app.simulate, app.game = None, "known"
    assert app._own_window() == "window" and asked == ["known"]
    app.simulate, app.game = "x", None


def test_clips_and_uploads_take_the_sound_of_the_pc_only_when_it_was_chosen_for_them():
    every = {"rec_clip_sources": list(obsrec.SOURCES)}
    for own_pc in (None, False, 1):
        chosen = obsrec.clip_choice({**every, "rec_own_clip_pc": own_pc})
        assert chosen == obsrec.SOURCES and obsrec.chosen_for(chosen, True) == ("discord", "mic") and obsrec.chosen_for(chosen, False) == obsrec.SOURCES
    chosen = obsrec.clip_choice({"rec_clip_sources": ["mic"], "rec_own_clip_pc": True})
    assert obsrec.chosen_for(chosen, True) == ("dbd", "mic", "other") and obsrec.chosen_for(chosen, False) == ("mic",)
    assert obsrec.clip_choice({}) == ()


# ---- OBS is not talked to
def test_nothing_is_asked_of_obs(start, monkeypatch):
    """Every tick that makes the program talk to OBS is on."""
    app = start(**CHOSEN, rec_scenes=True, rec_scene_lobby="a", rec_scene_match="b", rec_overlay=True, rec_window=True, rec_game=True, rec_audio=True,
                rec_audio_discord=True, rec_audio_mic=True, rec_obs_start=True, rec_early=True, rec_pre=True, rec_instant=True)
    asked, scenes = [], []
    monkeypatch.setattr(obsrec.ObsClient, "connect", lambda self: asked.append("connect") or (_ for _ in ()).throw(obsrec.NotThere("window")))
    monkeypatch.setattr(socket, "create_connection", lambda *a, **k: asked.append(a))
    monkeypatch.setattr(obsrec.Recorder, "_launch_obs", lambda self: asked.append("start"))
    monkeypatch.setattr(app.recorder, "scene", lambda state: scenes.append(state))
    app.simulate, app.game, app._scene_sent = None, object(), None
    try:
        app._scene_tick()
        app._overlay_feed()
        for command, arg in (("game", True), ("audio", None), ("scene", "match"), ("overlay", (0, 0, 9, 9)), ("early", {}), ("start", {"t": 1.0, "label": "x"}),
                             ("clip", {"label": "x"}), ("stop", {}), ("poll", None), ("game", False)):
            app.recorder._command(command, arg)
            app.recorder._next_check = 0.0
            app.recorder._idle_work()
    finally:
        app.simulate, app.game = "x", None
    assert asked == [] and scenes == []
