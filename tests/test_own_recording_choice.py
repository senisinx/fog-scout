"""FSC-0099: who records – OBS, or Fog Scout itself. It is Fog Scout only after the user chose it and read what that means; nothing else
ever switches it on. Nothing here records: DBD's window is not looked for (``simulate``), and OBS is a stand-in."""
import copy
import json
import socket

import pytest

from fogscout import config, obsrec, ownrec
import test_uimodel

app_root = test_uimodel.app_root
KEYS = {"rec_source": "obs", "rec_own_told": False, "rec_own_pc": True, "rec_own_dbd": False, "rec_own_other": False, "rec_own_mic_id": "", "rec_own_mic_name": "",
        "rec_own_discord": False, "rec_own_mic": False, "rec_own_clip_pc": None}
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
        stored = {"settings_version": config.SETTINGS_VERSION, "welcome_seen": True, "rec_on": True, "rec_folder": str(app_root / "rec"), "rec_voices_told": True, **settings}
        (app_root / "settings.json").write_text(json.dumps({k: v for k, v in stored.items() if v is not ...}), encoding="utf-8")
        made.append(App(str(app_root), simulate=str(app_root / "sim")))
        _work(made[-1].recorder)
        return made[-1]
    yield go
    for app in made:
        app.recorder.active = None
        if app._qt_question is not None:
            app._qt_answer(False)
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


def test_an_older_file_brings_nothing_of_it_and_takes_nothing(tmp_path):
    """The program before this one kept keys it did not know: whoever imported a file with them had them in the settings."""
    old = {**copy.deepcopy(config.DEFAULTS), **CHOSEN, "rec_own_pc": False, "rec_own_discord": True, "rec_own_mic": True, "rec_own_clip_pc": True,
           "settings_version": 14}
    assert {k: config._load(copy.deepcopy(old))[k] for k in KEYS} == KEYS
    now = config._load({**old, "settings_version": config.SETTINGS_VERSION})
    assert {k: now[k] for k in KEYS} == {k: old[k] for k in KEYS}                  # chosen in this one: it stays
    path = str(tmp_path / "a.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump({**copy.deepcopy(config.DEFAULTS), "settings_version": 14}, fh)
    assert {k: config.read_backup(path, now)[k] for k in KEYS} == {k: old[k] for k in KEYS}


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
        assert chosen == obsrec.SOURCES and obsrec.chosen_for(chosen, obsrec.Named()) == ("dbd", "discord", "mic") and obsrec.chosen_for(chosen) == obsrec.SOURCES
        for tracks, there in ((("mix", "pc", "mic"), ["mic"]), (("mix", "dbd", "other"), ["dbd", "other"])):      # the PC's only by its own switch
            assert obsrec.own_taken(len(tracks), obsrec.chosen_for(chosen, obsrec.Named(tracks)), obsrec.Named(tracks)) == there
    chosen = obsrec.clip_choice({"rec_clip_sources": ["mic"], "rec_own_clip_pc": True})
    assert obsrec.chosen_for(chosen, obsrec.Named()) == ("pc", "mic") and obsrec.chosen_for(chosen) == ("mic",)
    assert obsrec.clip_choice({}) == ()


# ---- OBS is not talked to
def test_nothing_is_asked_of_obs(start, monkeypatch):
    """Every tick that makes the program talk to OBS is on."""
    app = start(**CHOSEN, rec_scenes=True, rec_scene_lobby="a", rec_scene_match="b", rec_overlay=True, rec_window=True, rec_audio=True,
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


# ---- the choice on the page
def _pick(app, which):
    """As a click on the choice does it: the value first, then the event."""
    app.rec_source_var.set(app._rec_sources[which])
    app._rec_source_picked()


def _asked(app):
    app._qt_refresh(force=True)
    return app._qt_question


@pytest.mark.parametrize("how", ["cancel", "closed", "nothing yet"])
def test_without_a_yes_it_stays_obs(start, how):
    app = start(rec_audio_discord=True)
    before = copy.deepcopy(app.settings.data)
    _pick(app, "own")
    title, text = _asked(app)[:2]
    assert title == "Fog Scout nimmt selbst auf" and app.rec_source_var.get() == "OBS"
    if how != "nothing yet":
        app._qt_answer(False)
        assert app._qt_question is None
    app._rec_setting()
    _work(app.recorder)
    assert {k: app.settings[k] for k in KEYS} == KEYS and not _own(app) and app._own_source is None
    assert {k: v for k, v in app.settings.data.items() if before.get(k) != v and not k.startswith("qt_")} == {}


@pytest.mark.parametrize("clips, own_clip, more", [(["dbd", "discord", "mic", "other"], True, False), (["dbd"], False, True), (["dbd", "discord"], False, True),
                                                  (["other"], False, False), ([], False, False)], ids=lambda v: "+".join(v) or "none" if isinstance(v, list) else None)
def test_what_is_said_before_it_is_switched_on_and_what_that_changes(start, clips, own_clip, more):
    app = start(rec_clip_sources=clips, rec_audio_discord=True, rec_audio_mic=True)
    before = copy.deepcopy(app.settings.data)
    _pick(app, "own")
    text = _asked(app)[1]
    for words in ("auch Musik", "Nur den Ton des Spiels nimmt es auf, wenn du", "Discord im Browser, TeamSpeak", "alle im Gespräch einverstanden", "strafbar",
                  "„Fenster-Vollbild“", "bis rund 3,3 GB", "Aufnahmeordner", "löscht", "Die Videos bleiben in deinem Ordner"):
        assert words in text, words
    assert ("Für Clips hattest du nur den Spielton gewählt" in text) is more
    assert not any(w in text for w in ("Spielaufnahme", "erlaubt", "geprüft", "sicher vor"))
    app._qt_answer(True)
    _work(app.recorder)
    assert _own(app) and app.rec_source_var.get() == app._rec_sources["own"] and app.rec_own_clip_var.get() is own_clip
    assert {k: v for k, v in app.settings.data.items() if before.get(k) != v and not k.startswith("qt_")} == {**CHOSEN, "rec_own_clip_pc": own_clip}
    _pick(app, "obs")                                                             # and back: nothing is asked, now or later
    _work(app.recorder)
    assert not _own(app) and app._qt_question is None and app.settings["rec_source"] == "obs" and app.settings["rec_own_told"] is True
    _pick(app, "own")
    _work(app.recorder)
    assert _own(app) and app._qt_question is None and app.settings["rec_own_clip_pc"] is own_clip


def test_another_choice_for_clips_of_obs_is_asked_about_again(start):
    """The PC's sound in clips was said of the choice before: with only the game chosen meanwhile it is not in them."""
    app = start()
    _pick(app, "own")
    app._qt_answer(True)
    assert app.settings["rec_own_clip_pc"] is True and app._mix_on_first().get("pc") is None
    _pick(app, "obs")
    app.rec_clip_src_vars["mic"].set(False)
    app._rec_clip_source_changed("mic")
    assert app.settings["rec_own_clip_pc"] is True                               # nothing to do with it
    app.rec_clip_src_vars["other"].set(False)
    app._rec_clip_source_changed("other")
    assert app.settings["rec_own_clip_pc"] is None and "pc" not in app.recorder.cfg.clip_sources and "pc" not in app.youtube._sound[1]
    _pick(app, "own")
    assert not obsrec.own_wanted(app.settings) and "Für Clips hattest du nur den Spielton gewählt" in _asked(app)[1]
    app._qt_answer(True)
    _work(app.recorder)
    assert _own(app) and app.settings["rec_own_clip_pc"] is False and "pc" not in app.recorder.cfg.clip_sources
    assert app._mix_on_first()["pc"] is False                                     # nor in what the editor makes
    app.settings.set("clip_mix_on", {"pc": True})
    assert app._mix_on_first()["pc"] is True                                      # until it is switched on there


@pytest.mark.parametrize("on", [True, False])
def test_obs_is_asked_nothing_when_recording_is_off(start, monkeypatch, on):
    app = start(**CHOSEN, rec_on=on, rec_own_clip_pc=True)
    app._rec_source_seen()
    asked = []
    monkeypatch.setattr(app.recorder, "poll", lambda: asked.append(1))
    _pick(app, "obs")
    _work(app.recorder)
    app._rec_source_seen()
    assert not _own(app) and bool(asked) is on


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_note_fits_the_screen_and_enter_does_not_agree(start, zoom):
    app = start(ui_zoom=zoom, rec_clip_sources=["dbd"])
    app.qt.show()
    _pick(app, "own")
    assert _asked(app)
    box = app.qt.message
    room = box.screen().availableGeometry()
    assert box.isVisible() and box.height() <= room.height() and box.width() <= room.width()
    assert box.text.height() >= box.text.heightForWidth(box.text.width())        # nothing of it is cut off
    assert box.cancel.isDefault() and not box.ok.isDefault()
    app._qt_answer(False)
    app._inform("Kurz", "Ein Satz.")
    app._qt_refresh(force=True)
    assert box.width() == box.WIDTH


def test_the_note_on_voices_seen_with_obs_does_not_stand_for_it(start):
    app = start(rec_voices_told=True)
    _pick(app, "own")
    assert _asked(app) is not None and not _own(app)


def test_the_box_of_the_page_itself_goes_back_to_obs(start):
    """With the real combo box: after "Abbrechen" it does not go on naming Fog Scout."""
    app = start()
    app.qt.show_page("settings")
    app._qt_refresh(force=True)
    box = app.qt._page("settings").controls["st.more.rec_source"][1]
    assert [box.itemText(i) for i in range(box.count())] == ["OBS", "Fog Scout (ohne OBS) · neu"]
    for yes, now in ((False, 0), (True, 1)):
        box.setCurrentIndex(1)
        box.activated.emit(1)
        app._poll()
        app._qt_refresh(force=True)
        assert app._qt_question is not None and not _own(app)
        app._qt_answer(yes)
        app._poll()
        app._qt_refresh(force=True)
        assert box.currentIndex() == now and obsrec.own_wanted(app.settings) is yes


# what only OBS can do, and what only the own recording has
ONLY_OBS = {"rec_link_hint", "rec_obs_start", "rec_scenes", "rec_scene_lobby", "rec_scene_match", "rec_scenes_hint", "rec_buffer", "rec_window",
            "rec_overlay", "rec_ov_hint", "rec_ov_map", "rec_audio", "rec_audio_dbd", "rec_audio_discord", "rec_audio_desktop", "rec_audio_mic", "rec_tracks",
            "rec_tracks_hint", "rec_clip_dbd", "rec_clip_other"}
ONLY_OWN = {"rec_own_pc", "rec_own_dbd", "rec_own_other", "rec_own_discord", "rec_own_mic", "rec_own_device", "rec_own_hint", "rec_own_picture", "rec_own_clip_pc", "rec_source_hint"}
BOTH = {"rec_source", "rec_on", "rec_dir", "rec_limit", "rec_early", "rec_tail", "rec_pre", "rec_merge", "rec_instant", "rec_clip", "rec_clip_discord",
        "rec_clip_mic", "rec_autosave", "rec_farming", "rec_text"}


def _seen(app, page="settings", tab="st.tab.rec") -> set:
    """What the page shows of the recording, with every fold open."""
    app.qt.show_page(page)
    app._qt_refresh(force=True)
    form = app.qt._page(page)
    kind, tabs, body = form.controls[tab]
    tabs.setCurrentWidget(body)
    app._qt_refresh(force=True)
    from PySide6.QtWidgets import QPushButton
    for b in body.findChildren(QPushButton, "fold"):
        if b.__dict__["_dbdms_fold"].isHidden():
            b.click()
    return {k.rsplit(".", 1)[1] for k, (_kind, w, _x) in form.controls.items() if k.startswith("st.more.rec_") and w.isVisibleTo(body)}


def _rec_tab():
    from fogscout import qt_window
    [tab] = [frame for item in qt_window.SPECS["settings"] if item[0] == "tabs" for frame, label, _rows in item[1] if label == "Aufnahmen"]
    return tab


def test_the_page_shows_what_counts_for_whoever_records(start):
    app = start(rec_scenes=True, rec_overlay=True, rec_window=True, rec_audio_mic=True)
    values = {k: app.settings[k] for k in config.DEFAULTS if k.startswith("rec_") and k not in KEYS}
    seen = _seen(app, tab=_rec_tab())
    assert ONLY_OBS | BOTH <= seen and not ONLY_OWN & seen
    _pick(app, "own")
    app._qt_answer(True)
    _work(app.recorder)
    app._rec_source_seen()
    seen = _seen(app, tab=_rec_tab())
    assert ONLY_OWN - {"rec_own_other"} | BOTH <= seen and not (ONLY_OBS | {"rec_own_other"}) & seen
    shown = [w.cget("text") for k, w in app._qt_reg.items() if k.startswith("st.more.rec_") and k.rsplit(".", 1)[1] in seen]
    said = [t for t in shown if "OBS" in t and t != app._rec_sources["own"]]
    assert len(said) == 1 and "Nur mit OBS gehen" in said[0] and not any("Spielaufnahme" in t or "Wiederholungspuffer" in t for t in shown)
    assert {k: app.settings[k] for k in values} == values                         # what is hidden keeps its value
    _pick(app, "obs")
    _work(app.recorder)
    assert _seen(app, tab=_rec_tab()) >= ONLY_OBS | BOTH


def test_with_obs_the_page_has_nothing_new_but_the_choice(start):
    """The rows of before, in their order; the box and its first tick are named without OBS (the choice says it)."""
    app = start()
    seen = _seen(app, tab=_rec_tab())
    assert seen & (ONLY_OWN | {"rec_source"}) == {"rec_source"} and app.rec_source_var.get() == "OBS"
    reg = app._qt_reg
    assert reg["st.more.rec"].cget("text") == "Aufnahmen" and reg["st.more.rec_on"].cget("text") == "Jede Runde aufnehmen"
    assert reg["st.more.rec_pre"].cget("text") == "Vorlauf aus dem OBS-Wiederholungspuffer sichern" and "Probeaufnahme" in reg["st.more.rec_text"].cget("text")
    assert "OBS muss laufen" in reg["st.more.rec_on"]._dbdms_tip() and "Wiederholungspuffer" in reg["st.more.rec_pre"]._dbdms_tip()


def test_a_change_within_a_recording_counts_from_the_next(start):
    app = start(**CHOSEN, rec_own_clip_pc=True)
    app._rec_source_seen()
    assert app.rec_source_hint_var.get().startswith("Nimmt nur das DBD-Fenster auf.") and "nächsten" not in app.rec_source_hint_var.get()
    app.recorder.active = {"since": 1.0, "marks": []}
    _pick(app, "obs")
    _work(app.recorder)
    app._rec_source_seen()
    assert _own(app) and app.rec_source_hint_var.get() == "Gilt ab der nächsten Aufnahme."
    assert app.rec_state_var.get() == "Wartet auf DBD"                            # the card speaks of who records now
    app.recorder.active = None
    app.recorder._change_source()
    app._rec_source_seen()
    assert not _own(app) and app.rec_source_hint_var.get() == "" and app.rec_state_var.get() == "Warte auf OBS …"


def test_who_records_is_locked_while_a_recording_runs(start):
    """The user's wish: nobody switches between OBS and Fog Scout under a recording. It opens again when the recording's end has come,
    also when OBS is gone and never answers the stop – just then one may want the other one."""
    app = start()
    app.qt.show_page("settings")
    said = "Während einer Aufnahme lässt sich das nicht umstellen."
    boxes = [app._qt_reg[k] for k in ("st.more.rec_source", "st.more.obs_own")]

    def look(locked):
        app._rec_source_seen()
        app._qt_refresh(force=True)
        assert [str(b.cget("state")) for b in boxes] == ["disabled" if locked else "readonly"] * 2
        assert (said in app.rec_source_hint_var.get()) is locked
        assert app.qt._page("settings").controls["st.more.rec_source"][1].isEnabled() is not locked
    look(False)
    app.recorder.active = {"since": 1.0, "marks": []}
    look(True)
    app.recorder._pending = ({}, float("inf"))                 # the round is over, its stop waits for OBS
    look(False)
    app.recorder._pending = None
    look(True)
    app.recorder.active["gone"] = True                         # OBS does not record any more
    look(False)
    app.recorder.active = None
    look(False)


def test_what_was_said_of_the_one_is_not_left_for_the_other(start):
    app = start()
    app._rec_event("status", {"text": "OBS nicht erreichbar", "ok": False, "err": True})
    lines = (app.rec_status_label, app.obs_status_label)
    assert [w.cget("text") for w in lines] == ["OBS nicht erreichbar"] * 2
    _pick(app, "own")
    app._qt_answer(True)
    _work(app.recorder)
    app._rec_event("status", {"text": "Bereit", "ok": True})
    assert [w.cget("text") for w in lines] == ["Bereit", ""] and app.obs_status_label._dbdms_level == ""
    _pick(app, "obs")
    _work(app.recorder)
    app._rec_event("status", {"text": "Verbunden", "ok": True})
    assert [w.cget("text") for w in lines] == ["Verbunden"] * 2


def test_the_switches_for_its_sound(start):
    app = start(**CHOSEN, rec_own_clip_pc=False, rec_voices_told=False)
    app.rec_own_vars["discord"].set(True)
    app._rec_own_changed("discord")
    assert app.settings["rec_own_discord"] is True and app.settings["rec_voices_told"] is True and app._qt_question[0] == "Stimmen in der Aufnahme"
    assert app.recorder._source._chosen() == ("pc", "discord")
    app.rec_own_vars["pc"].set(False)
    app._rec_own_changed("pc")
    assert app.settings["rec_own_pc"] is False and app.recorder._source._chosen() == ("discord",)
    app.rec_own_clip_var.set(True)
    app._rec_own_clip_changed()
    _work(app.recorder)
    assert app.settings["rec_own_clip_pc"] is True and "pc" in app.recorder.cfg.clip_sources and "pc" in app.youtube._sound[1]
    clip = {k: str(app._qt_reg["st.more." + k].cget("state")) for k in ("rec_own_clip_pc", "rec_clip_discord", "rec_clip_mic")}
    assert clip == dict.fromkeys(clip, "normal")          # also what is not recorded any more: an older recording has it, and may go up
    app.rec_own_vars["pc"].set(True)
    app._rec_own_changed("pc")
    assert str(app._qt_reg["st.more.rec_own_clip_pc"].cget("state")) == "normal"
    app.rec_instant_var.set(False)
    app._rec_setting()
    assert str(app._qt_reg["st.more.rec_own_clip_pc"].cget("state")) == "disabled"


# ---- the words
def test_which_microphone_is_chosen_and_told_at_once(start):
    """Test round 1.65 (user): who records with Fog Scout can choose the microphone."""
    app = start(**CHOSEN, rec_own_mic=True)
    box = app._qt_reg["st.more.rec_own_device"]
    assert box.cget("values") == ["Standard von Windows"] and app.rec_mic_var.get() == "Standard von Windows"
    app._mics_found = [("a", "Mikrofon (Headset)"), ("b", "Mikrofon (Tisch)"), ("c", "Mikrofon (Tisch)")]
    app._mics_look()
    assert box.cget("values") == ["Standard von Windows", "Mikrofon (Headset)", "Mikrofon (Tisch)", "Mikrofon (Tisch) (2)"]
    app.rec_mic_var.set("Mikrofon (Tisch) (2)")
    app._rec_mic_picked()
    assert (app.settings["rec_own_mic_id"], app.settings["rec_own_mic_name"]) == ("c", "Mikrofon (Tisch)")
    assert app.recorder._source._microphone == "c"                                # before the recorder's thread gets to it
    app._mics_found = [("a", "Mikrofon (Headset)")]
    app._mics_look()                                                              # pulled out: it stays chosen, and that is said
    assert box.cget("values")[-1] == app.rec_mic_var.get() == "Mikrofon (Tisch) (nicht angeschlossen)"
    app.rec_mic_var.set("Standard von Windows")
    app._rec_mic_picked()
    assert app.settings["rec_own_mic_id"] == "" == app.recorder._source._microphone and len(box.cget("values")) == 2
    assert str(box.cget("state")) == "readonly"
    app.rec_own_vars["mic"].set(False)
    app._rec_own_changed("mic")
    assert str(box.cget("state")) == "disabled"


def test_the_words_follow_whoever_records(start):
    """No tooltip of what is shown, and no note, speaks of OBS as the one that records while Fog Scout does."""
    from fogscout import app_settings
    app = start(**CHOSEN, rec_own_clip_pc=True, rec_voices_told=False)
    seen = _seen(app, tab=_rec_tab())
    reg = app._qt_reg
    tips = {k: (tip() or "") if callable(tip := getattr(reg["st.more." + k], "_dbdms_tip", None)) else "" for k in seen - {"label"}}
    for k in ("rec_on", "rec_dir", "rec_early", "rec_instant", "rec_pre", "rec_clip_mic", "rec_clip_discord", "rec_own_pc", "rec_own_mic", "rec_own_clip_pc"):
        assert tips[k], k
    named = {k: t for k, t in tips.items() if "OBS" in t or "Spielaufnahme" in t or "Wiederholungspuffer" in t}
    assert set(named) <= {"rec_on"} and "OBS braucht es dafür nicht" in tips["rec_on"]
    assert "Musik" in tips["rec_own_pc"] and "einverstanden" in tips["rec_own_mic"]
    app._voices_tell()
    text = app._qt_question[1]
    assert text == app_settings.VOICES_NOTE(True) and "OBS" not in text and "PC-Ton" in text and "einverstanden" in text
    assert app.yt_voices_var.get().endswith("An Musik können andere Rechte haben.")
    app._qt_answer(False)
    _pick(app, "obs")
    assert "Musik" not in app.yt_voices_var.get() and "Wiederholungspuffer von OBS" in reg["st.more.rec_instant"]._dbdms_tip()


def test_nothing_promises_what_nobody_granted():
    """RECHT-001: no text of the program calls the own recording allowed, checked or safe from a ban."""
    from fogscout import app_settings
    note = app_settings.OWN_NOTE(True) + app_settings.VOICES_NOTE(True)
    assert not any(w in note.lower() for w in ("erlaubt", "geprüft", "sperre", "anti-cheat", "behaviour", "spielaufnahme"))


@pytest.mark.parametrize("lang", ["en", "it", "ru", "zh", "ja", "ko"])
def test_the_note_is_there_in_every_language(lang, monkeypatch):
    from fogscout import app_settings, i18n
    german = app_settings.OWN_NOTE(True).split("\n\n")
    monkeypatch.setattr(app_settings, "_", lambda text, **kw: i18n.table(lang)[text])
    other = app_settings.OWN_NOTE(True).split("\n\n")
    assert len(other) == len(german) == 6 and not set(other) & set(german)
    assert "Discord" in other[1] and "TeamSpeak" in other[1] and "F8" in other[3] and "YouTube" in other[4]
    assert "3,3" in other[3] or "3.3" in other[3]


# ---- FSC-0141: the game's sound alone
def _dbd(app, on):
    app.rec_own_vars["dbd"].set(on)
    app._rec_own_changed("dbd")
    app._qt_refresh(force=True)


def test_the_games_sound_is_off_until_what_it_means_was_read(start):
    app = start(**CHOSEN)
    _dbd(app, True)
    title, text = app._qt_question[:2]
    assert title == "Nur der Ton von DBD" and "Prozessnummer" in text and "weder geprüft noch ausdrücklich erlaubt" in text and "Gerade läuft" not in text
    assert not app.rec_own_vars["dbd"].get() and app.settings["rec_own_dbd"] is False and app.recorder._source._chosen() == ("pc",)
    app._qt_answer(False)
    app._poll()
    assert app.settings["rec_own_dbd"] is False and app.rec_own_vars["pc"].get() and app.recorder._source._chosen() == ("pc",)
    _dbd(app, True)
    app._qt_answer(True)
    app._poll()
    assert app.settings["rec_own_dbd"] is True and app.settings["rec_own_pc"] is False and app.recorder._source._chosen() == ("dbd",)
    assert app.rec_own_vars["dbd"].get() and not app.rec_own_vars["pc"].get()


def test_the_games_sound_and_the_pcs_take_turns(start):
    app = start(**CHOSEN, rec_own_dbd=True, rec_own_pc=True, rec_own_mic=True)                 # a file somebody wrote by hand
    assert app.recorder._source._chosen() == ("dbd", "mic") and not app.rec_own_vars["pc"].get()
    _dbd(app, False)
    assert app.recorder._source._chosen() == ("mic",)                                          # the PC's does not come back unseen
    app.rec_own_vars["pc"].set(True)
    app._rec_own_changed("pc")
    assert app._qt_question is None and app.settings["rec_own_dbd"] is False and app.recorder._source._chosen() == ("pc", "mic")
    app.settings.set("rec_own_dbd", False)
    _dbd(app, False)
    assert app.recorder._source._chosen() == ("pc", "mic")                                     # off is off, and asks nothing


def test_within_a_recording_it_is_said_what_changing_over_costs(start, monkeypatch):
    app = start(**CHOSEN)
    monkeypatch.setattr(type(app.recorder), "held", property(lambda self: True))
    _dbd(app, True)
    assert "Gerade läuft eine Aufnahme" in app._qt_question[1]


def test_clips_have_the_switch_of_what_is_recorded(start):
    app = start(**CHOSEN)
    seen = _seen(app, tab=_rec_tab())
    assert "rec_own_clip_pc" in seen and "rec_clip_dbd" not in seen
    app = start(**CHOSEN, rec_own_dbd=True)
    seen = _seen(app, tab=_rec_tab())
    assert {"rec_clip_dbd", "rec_own_other"} <= seen and not {"rec_own_clip_pc", "rec_clip_other"} & seen


def test_the_background_is_there_only_beside_the_games_sound(start):
    """FSC-0142: off until it is chosen, and off again with the game's sound: neither comes back unseen."""
    app = start(**CHOSEN, rec_own_other=True)                                                  # a file somebody wrote by hand
    assert app.settings["rec_own_other"] is False and "rec_own_other" not in _seen(app, tab=_rec_tab())
    _dbd(app, True)
    app._qt_answer(True)
    app._poll()
    assert app.recorder._source._chosen() == ("dbd",)
    app.rec_own_vars["other"].set(True)
    app._rec_own_changed("other")
    assert app.settings["rec_own_other"] is True and app.recorder._source._chosen() == ("dbd", "other")
    assert {"rec_own_other", "rec_clip_other"} <= _seen(app, tab=_rec_tab())
    _dbd(app, False)
    assert app.recorder._source._chosen() == () and app.settings["rec_own_other"] is False and not app.rec_own_vars["other"].get()
    assert not {"rec_own_other", "rec_clip_other"} & _seen(app, tab=_rec_tab())


def test_a_backup_does_not_switch_the_games_sound_on(tmp_path):
    assert "rec_own_dbd" in config.OWN_KEYS and config.DEFAULTS["rec_own_dbd"] is False
