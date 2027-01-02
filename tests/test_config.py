import json
import os

from fogscout import config


def test_a_broken_settings_file_is_kept_and_never_overwritten_with_defaults(tmp_path):
    """1.8.38 (QA audit): a file that could not be read gave the defaults – and the next save replaced the user's
    hotkeys, layouts and OBS password with them."""
    path = tmp_path / "settings.json"
    path.write_text('{"overlay": {"height": 0.7}, "hotkeys": ', encoding="utf-8")       # cut off
    s = config.Settings(str(path))
    assert s.load_error and s["overlay"]["height"] == config.DEFAULTS["overlay"]["height"]
    assert (tmp_path / "settings.json.broken").read_text(encoding="utf-8").startswith('{"overlay"')
    s.save()                                                                    # the copy stays as it was
    assert (tmp_path / "settings.json.broken").read_text(encoding="utf-8").endswith('"hotkeys": ')


def test_odd_values_in_the_settings_file_do_not_stop_the_start(tmp_path):
    """1.8.38: a string version raised TypeError (the program did not start), "overlay": null left None behind."""
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"settings_version": "8", "overlay": None, "sysinfo": "left"}), encoding="utf-8")
    s = config.Settings(str(path))
    assert not s.load_error and s["sysinfo"] == "left"
    assert s["overlay"] == config.DEFAULTS["overlay"] and s["settings_version"] == config.SETTINGS_VERSION
    path.write_text(json.dumps([1, 2]), encoding="utf-8")
    assert config.Settings(str(path)).load_error                            # no object at all: defaults, kept aside
    path.write_text(json.dumps({"settings_version": 2, "overlay": {"custom_x": None}}), encoding="utf-8")
    s = config.Settings(str(path))
    assert s.load_error and isinstance(s["overlay"], dict)                  # a broken migration: nothing half-merged


def test_the_backup_leaves_out_the_obs_password_and_the_spotify_token(tmp_path):
    """1.8.38: backups get shared and synced – the OBS password (plain text) and the token stay on this PC."""
    data = dict(config.DEFAULTS, rec_password="hunter2", spotify_token="dpapi:AAAA", sysinfo="left")
    out = tmp_path / "backup.json"
    config.export_settings(data, str(out))
    text = out.read_text(encoding="utf-8")
    assert "hunter2" not in text and "dpapi:AAAA" not in text and '"sysinfo": "left"' in text
    back = config.read_backup(str(out), {"rec_password": "mine", "spotify_token": "dpapi:MINE"})
    assert back["rec_password"] == "mine" and back["spotify_token"] == "dpapi:MINE"


def test_the_backup_leaves_out_this_pcs_own_values_and_an_old_backup_still_imports(tmp_path):
    """Review F-01: folders, setup path, window geometry … (LOCAL_KEYS) never go into a backup file – an
    import never took them anyway; secrets and the YouTube queue stay out, portable settings stay in, and an older
    backup that still holds local values imports with this PC's values kept."""
    data = dict(config.DEFAULTS, setup_root="C:/Example/FogScout", rec_folder="C:/Example/Recordings",
                shots_folder="D:/Example/Shots", official_dir="C:/Example/Downloads", qt_geometry="AbC=",
                rec_obs_before={"video": {"outputWidth": 1920}}, palette_recent=["a:scan"],
                rec_password="hunter2", youtube_queue=[{"rel": "Clips/a.mp4"}], sysinfo="left")
    out = tmp_path / "backup.json"
    config.export_settings(data, str(out))
    raw = json.loads(out.read_text(encoding="utf-8"))
    assert not set(raw) & set(config.LOCAL_KEYS)
    text = out.read_text(encoding="utf-8")
    assert "Example" not in text and "hunter2" not in text and "Clips/a.mp4" not in text
    assert raw["sysinfo"] == "left" and raw["hotkeys"] == config.DEFAULTS["hotkeys"] and "overlay" in raw
    old = dict(raw, setup_root="C:/Example/Old", rec_folder="C:/Example/OldRecordings")   # a backup from before the fix
    out.write_text(json.dumps(old), encoding="utf-8")
    here = {"setup_root": "D:/Example/Here", "rec_folder": "E:/Example/Recordings"}
    back = config.read_backup(str(out), here)
    assert back["setup_root"] == "D:/Example/Here" and back["rec_folder"] == "E:/Example/Recordings"
    assert back["sysinfo"] == "left"


def test_an_old_backup_is_migrated_like_an_old_settings_file(tmp_path):
    """1.55.3 (audit S-1): read_backup merged over the defaults and stamped the current version without running the
    migrations – a backup of version 8 brought back the old statistics tab order, the page "detect" in the
    navigation, the old clip sources and the record row the later versions removed."""
    old = dict(config.DEFAULTS, settings_version=8, setup_root="C:/Example/Old",
               tab_order={"stats": [3, 1, 2], "settings": [1, 0]}, nav_order=["overview", "detect", "maps"],
               card_order={"detect": [1, 0]}, rec_clip_sources=["dbd", "mic"],
               overlay=dict(config.DEFAULTS["overlay"], show_record=True))
    path = tmp_path / "backup.json"
    path.write_text(json.dumps(old), encoding="utf-8")
    back = config.read_backup(str(path), {"setup_root": "D:/Example/Here", "scope": ""})
    assert back["settings_version"] == config.SETTINGS_VERSION
    assert back["tab_order"] == {"settings": [1, 0]} and back["nav_order"] == ["overview", "maps"]
    assert "detect" not in back["card_order"]
    assert back["rec_clip_sources"] == config.DEFAULTS["rec_clip_sources"]
    assert back["overlay"]["show_record"] is False
    assert back["setup_root"] == "D:/Example/Here"                          # this PC's value, as before
    # the same file as settings.json: the same result (one migration path)
    loaded = config.Settings(str(path)).data
    assert {k: v for k, v in back.items() if k != "setup_root"} == {k: v for k, v in loaded.items() if k != "setup_root"}
    # a current backup is taken as it is
    path.write_text(json.dumps(dict(old, settings_version=config.SETTINGS_VERSION)), encoding="utf-8")
    assert config.read_backup(str(path), {})["nav_order"] == ["overview", "detect", "maps"]


def test_reset_data_keeps_only_the_pc_specific_values():
    """1.2.19: "Alle Einstellungen zurücksetzen" – defaults, the PC-specific keys and welcome_seen stay."""
    current = {"overlay": {"anchor": "custom", "height": 0.7}, "sysinfo": "left", "qt_geometry": "AAAA",
               "setup_version": 3, "setup_root": "C:/x", "official_dir": "D:/dl", "welcome_seen": True,
               "layouts": {"3440x1440": {}}, "layout_key": "3440x1440", "hotkeys": {"toggle_overlay": "ctrl+alt+q"}}
    data = config.reset_data(current)
    assert data["overlay"]["anchor"] == config.DEFAULTS["overlay"]["anchor"] and data["sysinfo"] == config.DEFAULTS["sysinfo"]
    assert data["hotkeys"] == config.DEFAULTS["hotkeys"]
    assert (data["qt_geometry"], data["setup_version"], data["setup_root"], data["official_dir"]) == ("AAAA", 3, "C:/x", "D:/dl")
    assert data["welcome_seen"] is True and data.get("layouts", {}) == config.DEFAULTS.get("layouts", {})
    assert config.reset_data({}).get("welcome_seen") in (None, False)


def test_old_settings_forget_the_detection_page(tmp_path):
    """1.8.78: the page "Erkennung" is gone – a saved navigation/card/tab order that names it is cleaned once."""
    import json
    from fogscout.config import Settings, SETTINGS_VERSION
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"settings_version": 9, "nav_order": ["log", "detect", "overview"],
                             "card_order": {"detect": {}, "settings": {"a": ["x"]}},
                             "tab_order": {"detect": {}, "overlay": {"t": ["a"]}}, "hotkeys": {}}))
    s = Settings(str(p))
    assert s["nav_order"] == ["log", "overview"] and s["card_order"] == {"settings": {"a": ["x"]}}
    assert s["tab_order"] == {"overlay": {"t": ["a"]}} and s["settings_version"] == SETTINGS_VERSION


def test_the_old_instant_clip_sound_default_follows_the_new_one(tmp_path):
    """1.11.4 (user: "es soll auch Discord-Sound etc. beinhalten in Clips"): F8 clips keep every source by default;
    a settings file still on the 1.8.6 default (game + microphone) is moved along once, an own choice stays."""
    import json
    from fogscout import obsrec
    from fogscout.config import DEFAULTS, Settings, SETTINGS_VERSION
    assert DEFAULTS["rec_clip_sources"] == list(obsrec.SOURCES) == ["dbd", "discord", "mic", "other"]
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"settings_version": 10, "rec_clip_sources": ["dbd", "mic"], "hotkeys": {}}))
    s = Settings(str(p))
    assert s["rec_clip_sources"] == ["dbd", "discord", "mic", "other"] and s["settings_version"] == SETTINGS_VERSION
    p.write_text(json.dumps({"settings_version": 10, "rec_clip_sources": ["dbd"], "hotkeys": {}}))
    assert Settings(str(p))["rec_clip_sources"] == ["dbd"]
    p.write_text(json.dumps({"settings_version": 11, "rec_clip_sources": ["dbd", "mic"], "hotkeys": {}}))
    assert Settings(str(p))["rec_clip_sources"] == ["dbd", "mic"]                 # chosen after 1.11.4: kept


def test_the_kills_average_on_the_map_card_is_off_once_and_can_come_back(tmp_path):
    """1.11.11 (user: "entferne das Avg-Kill, damit falls es stockt nicht noch eine Zeile entsteht"): the record
    chip ("Ø 2.0 Kills · 3 Runden") is off by default and switched off once in older files – the amber "Verbindung
    stockt" then fits the chip row; ticked again afterwards, it stays on."""
    import json
    from fogscout.config import DEFAULTS, Settings
    assert DEFAULTS["overlay"]["show_record"] is False
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"settings_version": 11, "overlay": {"show_record": True}, "hotkeys": {}}))
    assert Settings(str(p))["overlay"]["show_record"] is False
    p.write_text(json.dumps({"settings_version": 12, "overlay": {"show_record": True}, "hotkeys": {}}))
    assert Settings(str(p))["overlay"]["show_record"] is True


def test_a_save_that_fails_says_so_once_in_the_log(tmp_path, caplog):
    """1.12.3 (audit): a failed save (disk full, file locked) was swallowed without a word."""
    import logging
    from fogscout import config
    s = config.Settings(str(tmp_path / "gone" / "settings.json"))     # the folder does not exist: every save fails
    with caplog.at_level(logging.WARNING):
        s.save()
        s.save()
    assert len([r for r in caplog.records if "nicht gespeichert" in r.getMessage()]) == 1
    os.makedirs(tmp_path / "gone")
    s.save()
    assert os.path.exists(tmp_path / "gone" / "settings.json") and not s._save_failed


def test_a_saved_order_of_the_statistics_tabs_is_dropped_once_for_the_new_groups(tmp_path):
    """1.12.7: Bloodpoints and Farming left "Sonstiges" for a group of their own, System moved to the maps – a
    saved tab order counts tabs by position and would put the wrong ones first, so it is dropped once (others stay)."""
    import json
    from fogscout.config import Settings, SETTINGS_VERSION
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"settings_version": 12, "tab_order": {"stats": {"x": ["2", "0", "1"]},
                                                                   "overlay": {"t": ["a"]}}, "hotkeys": {}}))
    s = Settings(str(p))
    assert s["tab_order"] == {"overlay": {"t": ["a"]}} and s["settings_version"] == SETTINGS_VERSION
    p.write_text(json.dumps({"settings_version": 13, "tab_order": {"stats": {"x": ["1", "0"]}}, "hotkeys": {}}))
    assert Settings(str(p))["tab_order"] == {"stats": {"x": ["1", "0"]}}           # ordered after 1.12.7: kept


def test_the_obs_password_is_stored_protected_and_an_old_clear_one_still_works(tmp_path, monkeypatch):
    """1.16.2 (A14): rec_password like the Spotify/YouTube secrets (spotify.protect: DPAPI on Windows, encoded
    elsewhere). A clear-text password from before is read as it is and protected on the start; one that cannot
    be decrypted here gives an empty field and a log line – never the stored value, never the password itself."""
    from types import SimpleNamespace
    from fogscout import app_settings, spotify
    from fogscout.app_settings import SettingsTab, read_password
    assert read_password("") == ("", True) and read_password(None) == ("", True)
    assert read_password("hunter2") == ("hunter2", True)                       # before 1.16.2: clear text
    assert read_password(spotify.protect("hunter2")) == ("hunter2", True)
    assert read_password("dpapi:@@not-base64") == ("", False)
    assert read_password("plain:@@not-base64") == ("", False)

    def host(stored):
        s = config.Settings(str(tmp_path / "settings.json"))
        s.set("rec_password", stored)
        h = SimpleNamespace(settings=s, logged=[], saved=[])
        h._log = lambda text, cat="System": h.logged.append((cat, text))
        h._save_soon = lambda: h.saved.append(1)
        return h

    h = host("hunter2")
    assert SettingsTab._rec_password_load(h) == "hunter2" and h.saved and not h.logged
    stored = h.settings.get("rec_password")
    assert app_settings.is_protected(stored) and "hunter2" not in stored and read_password(stored)[0] == "hunter2"
    h = host(stored)                                                          # protected already: left as it is
    assert SettingsTab._rec_password_load(h) == "hunter2" and not h.saved and h.settings.get("rec_password") == stored
    h = host("dpapi:AAAA")                                                    # another PC / user account
    assert SettingsTab._rec_password_load(h) == "" and [c for c, _t in h.logged] == ["Fehler"]
    assert "AAAA" not in h.logged[0][1]



def test_the_backup_leaves_out_the_youtube_queue_and_an_import_keeps_this_pcs(tmp_path):
    """1.28 (audit F10): the queue holds upload session URIs and recording paths – not in a file passed on."""
    queue = [{"rel": "Clips/a.mp4", "session": "https://www.googleapis.com/upload/youtube/v3/videos?upload_id=X"}]
    data = dict(config.DEFAULTS, youtube_queue=queue)
    path = str(tmp_path / "backup.json")
    config.export_settings(data, path)
    text = open(path, encoding="utf-8").read()
    assert "youtube_queue" not in text and "upload_id" not in text and "hotkeys" in text
    mine = [{"rel": "Clips/mine.mp4"}]
    merged = config.read_backup(path, dict(config.DEFAULTS, youtube_queue=mine))
    assert merged["youtube_queue"] == mine


def test_claude_switches_and_recent_picks_of_the_wrong_type_read_as_their_defaults(tmp_path):
    """1.28 (audit F11): a hand-edited "claude_on": "false" was a true value – Claude on against the user's will;
    palette_recent with numbers or lists in it broke the palette's ranking."""
    from fogscout import palette
    assert config.RECENT_KEPT == palette.RECENT_KEPT
    for bad, want in (("false", False), (5, False), (None, False), ([True], False), (True, True)):
        p = tmp_path / f"s{abs(hash(repr(bad)))}.json"
        p.write_text(json.dumps({"claude_on": bad, "claude_editor": bad}), encoding="utf-8")
        s = config.Settings(str(p))
        assert s.get("claude_on") is want and s.get("claude_editor") is want, bad
    p = tmp_path / "recent.json"
    for bad, want in (("a:scan", []), ([[1]], []), (["a:scan", 3, None, "p:stats"], ["a:scan", "p:stats"]),
                      ({"a": 1}, []), (["x"] * 20, ["x"] * config.RECENT_KEPT)):
        p.write_text(json.dumps({"palette_recent": bad}), encoding="utf-8")
        assert config.Settings(str(p)).get("palette_recent") == want, bad
    p.write_text(json.dumps({"palette_recent": ["a:scan"], "claude_on": True, "rec_port": "4455"}), encoding="utf-8")
    s = config.Settings(str(p))
    assert s.get("palette_recent") == ["a:scan"] and s.get("claude_on") is True
    assert s.get("rec_port") == config.DEFAULTS["rec_port"] and s.fixed == ["rec_port"]   # 1.57.70 (STAB-01): every
    # key with a default is checked against its type now – a port as text is no port (before: only the TYPED keys)


def test_the_picked_claude_model_survives_a_restart(tmp_path):
    """1.38.17 (audit): _typed knew bool and list only – every str fell through to the default, so "haiku" or
    "sonnet" read back as "opus" at every start and each request cost the Opus price. A wrong type still reads as
    the default; a stored non-dict for a dict key too."""
    p = tmp_path / "model.json"
    for stored, want in (("haiku", "haiku"), ("sonnet", "sonnet"), ("opus", "opus"), (7, "opus"), (None, "opus"),
                         (["haiku"], "opus")):
        p.write_text(json.dumps({"claude_model": stored, "settings_version": config.SETTINGS_VERSION}),
                     encoding="utf-8")
        assert config.Settings(str(p)).get("claude_model") == want, stored
    p.write_text(json.dumps({"claude_spent": "3.5", "rec_obs_before": [1]}), encoding="utf-8")
    s = config.Settings(str(p))
    assert s.get("claude_spent") == config.DEFAULTS["claude_spent"]
    assert s.get("rec_obs_before") == config.DEFAULTS["rec_obs_before"]


def test_a_first_start_is_told_from_saved_settings_and_the_defaults_without_bars(tmp_path):
    """1.46.8 (user: "falls 1920×1080, soll das mit schwarzen Balken standardmässig aus sein"): ``fresh`` = no
    settings file yet; no_bar_defaults switches off what stands in the black bars and nothing else."""
    import copy
    from fogscout.config import DEFAULTS, Settings, no_bar_defaults
    p = tmp_path / "settings.json"
    s = Settings(str(p))
    assert s.fresh and s["sysinfo"] == "right" and s["overlay"]["show_today"] and s["overlay"]["show_media"]
    s.save()
    assert not Settings(str(p)).fresh
    data = no_bar_defaults(copy.deepcopy(DEFAULTS))
    assert data["sysinfo"] == "off" and not data["overlay"]["show_today"] and not data["overlay"]["show_media"]
    assert data["overlay"]["show_map"] and data["overlay"]["anchor"] == "auto"
    want = copy.deepcopy(DEFAULTS)
    want["sysinfo"] = "off"
    want["overlay"].update(show_today=False, show_media=False)
    assert data == want
    assert DEFAULTS["sysinfo"] == "right" and DEFAULTS["overlay"]["show_today"]      # the defaults themselves stay


def test_discords_keep_out_settings_are_dropped_on_load(tmp_path):
    """1.57.10 (user: "Entferne die Discord-Sperrflächen – drin soll nur Fog Scout sein"): an older file's
    keep_out_on/keep_out go on load, the rest of the overlay stays."""
    import json
    from fogscout.config import Settings
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"settings_version": 13, "overlay": {"keep_out_on": True, "keep_out": [[0, 0, 1, 1]],
                                                                    "opacity": 0.7}}), encoding="utf-8")
    s = Settings(str(path))
    assert "keep_out_on" not in s["overlay"] and "keep_out" not in s["overlay"] and s["overlay"]["opacity"] == 0.7


def test_a_readable_file_with_wrong_types_loads_the_defaults_for_those_keys(tmp_path):
    """1.57.70 (deep review STAB-01, 156 of 1 980 fuzzed files stopped every start): a value whose type does not
    fit its default, a number that is not finite or absurd, an out-of-range zoom – the default instead, the key
    named in ``fixed`` (the log says it); the rest of the file stays."""
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"ui_zoom": 1e9, "languages": 5, "log_categories": 1, "youtube_queue": 7,
                             "rec_port": "x", "overlay": {"opacity": [], "height": 0.4, "media_xy": [1, "a"]},
                             "dark_mode": "no", "ui_language": "en"}), encoding="utf-8")
    s = config.Settings(str(p))
    d = config.DEFAULTS
    assert s.load_error == "" and s["ui_language"] == "en" and s["overlay"]["height"] == 0.4
    assert (s["ui_zoom"], s["languages"], s["log_categories"], s["youtube_queue"], s["rec_port"], s["dark_mode"]) == \
        (d["ui_zoom"], d["languages"], d["log_categories"], d["youtube_queue"], d["rec_port"], d["dark_mode"])
    assert s["overlay"]["opacity"] == d["overlay"]["opacity"] and s["overlay"]["media_xy"] == d["overlay"]["media_xy"]
    assert sorted(s.fixed) == sorted(["ui_zoom", "languages", "log_categories", "youtube_queue", "rec_port",
                                      "overlay.opacity", "overlay.media_xy", "dark_mode"])
    p.write_text('{"settings_version": 1e999, "ui_zoom": 1.25}', encoding="utf-8")
    s = config.Settings(str(p))                                    # raised OverflowError before
    assert s.load_error == "" and s["ui_zoom"] == 1.25 and s.fixed == []
    p.write_text(json.dumps({"rec_port": 10 ** 400}), encoding="utf-8")
    assert config.Settings(str(p))["rec_port"] == d["rec_port"]
    p.write_text(json.dumps({"clip_height": 720, "overlay": {"hud_scale": 1.5}}), encoding="utf-8")
    s = config.Settings(str(p))                                    # pixels are no fraction: only overlay.height is
    assert s["clip_height"] == 720 and s["overlay"]["hud_scale"] == 1.5 and s.fixed == []


def test_a_start_that_failed_can_start_over_with_the_defaults(tmp_path, monkeypatch):
    """1.57.70 (deep review STAB-01): a start that failed offers to reset settings.json (kept as .broken) – before,
    every start stopped at the same value and the file had to be found and deleted by hand."""
    from fogscout import __main__ as main
    shown = []
    monkeypatch.setattr(main, "_message", lambda text, error=False: shown.append(text))   # never a real message box
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"welcome_seen": True, "qt_geometry": "g", "hotkeys": {"x": "y"},
                             "map_notes": {"coal": "note"}}), encoding="utf-8")
    asked = []
    main._start_failed("Traceback …", str(p), ask=lambda text: asked.append(text) or False)
    assert len(asked) == 1 and "settings.json.broken" in asked[0] and not (tmp_path / "settings.json.broken").exists()
    main._start_failed("Traceback …", str(p), ask=lambda text: True)
    kept = json.loads((tmp_path / "settings.json.broken").read_text(encoding="utf-8"))
    now = json.loads(p.read_text(encoding="utf-8"))
    assert kept["hotkeys"] == {"x": "y"} and now["hotkeys"] == config.DEFAULTS["hotkeys"]
    assert now["welcome_seen"] and now["qt_geometry"] == "g" and now["map_notes"] == {}   # nothing of the bad file
    asked.clear()
    main._start_failed("Traceback …", str(tmp_path / "missing.json"), ask=lambda text: asked.append(text) or True)
    assert asked == [] and len(shown) == 1 and "Traceback" in shown[0]   # no settings: nothing to offer, only said


def test_resetting_all_settings_keeps_the_notes_and_saves_a_copy_first(tmp_path):
    """1.57.70 (deep review DATA-03): "Alle Einstellungen zurücksetzen" deleted the notes per map and killer and the
    editor's templates without a word, and the daily backup holds no settings. Now those stay, and a copy of the
    settings (as exported: no secrets) is written to backup/ first."""
    cur = config.reset_data({})
    cur.update({"map_notes": {"coal": "links"}, "killer_notes": {"Nurse": "x"}, "edit_templates": [{"n": 1}],
                "claude_key": "dpapi:secret", "ui_zoom": 1.25})
    data = config.reset_data(cur)
    assert data["map_notes"] == {"coal": "links"} and data["killer_notes"] == {"Nurse": "x"}
    assert data["edit_templates"] == [{"n": 1}] and data["ui_zoom"] == config.DEFAULTS["ui_zoom"]
    assert data["claude_key"] == config.DEFAULTS["claude_key"]
    assert config.reset_data(cur, keep_content=False)["map_notes"] == {}
    path = config.save_before_reset(cur, str(tmp_path / "backup"), now=1_780_000_000)
    saved = json.loads(open(path, encoding="utf-8").read())
    assert os.path.basename(path).startswith("settings-") and saved["ui_zoom"] == 1.25 and "claude_key" not in saved
    assert config.read_backup(path, {})["map_notes"] == {"coal": "links"}


def test_a_background_from_before_it_was_there_is_not_switched_on():
    """Second review of FSC-0142: a file of an older version that somebody wrote the switch into – it could not mean this."""
    old = {"settings_version": 16, "rec_source": "own", "rec_own_told": True, "rec_own_dbd": True, "rec_own_other": True}
    assert config._load(dict(old))["rec_own_other"] is False
    assert config._load(dict(old, settings_version=config.SETTINGS_VERSION))["rec_own_other"] is True
    assert config._load(dict(old, settings_version=config.SETTINGS_VERSION, rec_own_dbd=False))["rec_own_other"] is False
