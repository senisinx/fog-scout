"""1.57.216 (legal review R-03): recordings hold the voices of others – Discord is off for a new setup, whoever had it
keeps it, and the note "everyone in the call must agree" comes once."""
import json
import os
import subprocess
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import app_settings, config, obsrec  # noqa: E402
from fogscout.app_settings import SettingsTab  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _load(tmp_path, **stored):
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"hotkeys": {}, "overlay": {}, **stored}), encoding="utf-8")
    return config.Settings(str(p))


# ---------------------------------------------------------------- the setting
def test_a_new_setup_records_no_discord(tmp_path):
    s = config.Settings(str(tmp_path / "settings.json"))
    assert s.fresh and s["rec_audio_discord"] is False and s["rec_audio_mic"] is False and s["rec_audio_dbd"] is True
    assert obsrec.Config().audio_discord is False
    # … and it stays off once the file is there (a file of this version is not migrated)
    assert s.save() and config.Settings(s.path)["rec_audio_discord"] is False
    assert _load(tmp_path, settings_version=config.SETTINGS_VERSION)["rec_audio_discord"] is False


@pytest.mark.parametrize("version", [1, 5, 10, 13])
def test_whoever_had_discord_on_by_default_keeps_it(tmp_path, version):
    """The file without the key: the version it comes from used the default, on. The program stores every value, so
    this is a file from before the switch existed."""
    s = _load(tmp_path, settings_version=version, rec_on=True)
    assert s["rec_audio_discord"] is True and s["settings_version"] == config.SETTINGS_VERSION
    assert s.save() and config.Settings(s.path)["rec_audio_discord"] is True        # and after the next start


@pytest.mark.parametrize("version", [6, 13, config.SETTINGS_VERSION])
@pytest.mark.parametrize("chosen", [True, False])
def test_a_stored_choice_stays_as_it_is(tmp_path, version, chosen):
    s = _load(tmp_path, settings_version=version, rec_audio_discord=chosen)
    assert s["rec_audio_discord"] is chosen


def test_an_unusable_old_value_counts_as_the_old_default(tmp_path):
    assert _load(tmp_path, settings_version=13, rec_audio_discord="ja")["rec_audio_discord"] is True


@pytest.mark.parametrize("stored,want", [({}, True), ({"rec_audio_discord": True}, True),
                                         ({"rec_audio_discord": False}, False)])
def test_an_imported_backup_brings_its_own_setting(tmp_path, stored, want):
    """An older backup without the key meant "on"; whether the note was shown is this PC's own (never exported)."""
    p = tmp_path / "backup.json"
    p.write_text(json.dumps({"hotkeys": {}, "overlay": {}, "settings_version": 13, "rec_voices_told": True, **stored}),
                 encoding="utf-8")
    here = dict(config.DEFAULTS)
    got = config.read_backup(str(p), here)
    assert got["rec_audio_discord"] is want and got["rec_voices_told"] is False
    assert config.read_backup(str(p), dict(here, rec_voices_told=True))["rec_voices_told"] is True
    config.export_settings(dict(here, rec_voices_told=True), str(p))
    stored = json.loads(p.read_text(encoding="utf-8"))
    assert "rec_voices_told" not in stored and stored["rec_audio_discord"] is False


# ---------------------------------------------------------------- the note
class _Var:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class _Settings(dict):
    set = dict.__setitem__


class _Window:
    visible = small = False

    def isVisible(self):
        return self.visible

    def isMinimized(self):
        return self.small


class _App:
    """The parts of the program the note needs – the methods are the real ones."""
    VOICES_WAIT_MS, _voices_waiting, _voices_obs = (SettingsTab.VOICES_WAIT_MS, SettingsTab._voices_waiting,
                                                    SettingsTab._voices_obs)
    _voices_due, _voices_check, _voices_tell = (SettingsTab._voices_due, SettingsTab._voices_check,
                                                SettingsTab._voices_tell)
    _rec_audio_changed, _rec_clip_source_changed = SettingsTab._rec_audio_changed, SettingsTab._rec_clip_source_changed

    def __init__(self, **settings):
        self.settings = _Settings(config.DEFAULTS, **settings)
        self.rec_audio_vars = {k: _Var(self.settings["rec_audio_" + k]) for k in ("dbd", "discord", "desktop", "mic")}
        self.rec_clip_src_vars = {k: _Var(k in self.settings["rec_clip_sources"]) for k in obsrec.SOURCES}
        self.notes, self.timers, self._qt_question, self.qt = [], [], None, _Window()
        self.root = self.recorder = self
        self.obs_ready = True                                 # as obsrec.Recorder's: OBS answered

    def after(self, ms, fn):
        self.timers.append(fn)

    def apply_audio(self):
        pass

    def _rec_setting(self):
        pass

    def _yt_sound_now(self):
        pass

    def _save_soon(self):
        pass

    def _inform(self, title, text):
        self.notes.append((title, text))


def test_who_records_voices_already_is_told_once_when_the_window_is_there():
    app = _App(rec_on=True, rec_audio_discord=True)
    app._voices_check()                                       # in the notification area: later
    assert not app.notes and not app.settings["rec_voices_told"] and len(app.timers) == 1
    app.qt.visible, app._qt_question = True, ("Update", "x", None)
    app.timers.pop()()                                        # another message stands there: later
    assert not app.notes and len(app.timers) == 1
    app._qt_question = None
    app.timers.pop()()
    assert [t for t, _x in app.notes] == ["Stimmen in der Aufnahme"] and app.settings["rec_voices_told"] is True
    assert app.settings["rec_audio_discord"] is True          # told, never changed
    app._voices_check()
    app._voices_tell()
    assert len(app.notes) == 1 and not app.timers


@pytest.mark.parametrize("ready", [None, False])
def test_the_note_waits_until_obs_is_connected(ready):
    """1.61.12 (user): it stood there after the start although OBS was not running."""
    import time
    app = _App(rec_on=True, rec_audio_discord=True)
    app.qt.visible, app.obs_ready = True, ready
    for _look in range(3):
        app._voices_check()
        assert not app.notes and app._voices_waiting and len(app.timers) == 1
        app.timers.clear()
    app._obs_state, app._obs_state_t = {"connected": False}, time.time()      # the recordings page asked: not there
    app._voices_check()
    assert not app.notes
    app._obs_state = {"connected": True}
    app.timers.pop()()
    assert len(app.notes) == 1 and not app._voices_waiting and not app.timers


def test_the_note_comes_after_the_game_when_obs_answered_only_while_it_ran():
    """The recorder knows OBS while DBD runs – the program's window is mostly closed then."""
    app = _App(rec_on=True, rec_audio_discord=True)
    app._voices_check()                                       # DBD runs, OBS answers, no window
    app.obs_ready, app.qt.visible = None, True                # DBD is closed, the window opened
    app.timers.pop()()
    assert len(app.notes) == 1


@pytest.mark.parametrize("settings,due", [
    ({}, False), ({"rec_on": True}, False),                                  # the new setup: only the game
    ({"rec_audio_discord": True}, False),                                    # nothing is recorded
    ({"rec_on": True, "rec_audio": False}, True),                            # OBS's own setting: desktop and microphone
    ({"rec_on": True, "rec_audio_mic": True}, True), ({"rec_on": True, "rec_audio_discord": True}, True),
    ({"rec_on": True, "rec_audio_desktop": True}, True)])                    # plays Discord too
def test_the_note_is_for_recordings_with_voices(settings, due):
    assert _App(**settings)._voices_due() is due


@pytest.mark.parametrize("where,key,on,told", [
    ("audio", "discord", True, True), ("audio", "mic", True, True), ("audio", "desktop", True, True),
    ("audio", "dbd", True, False), ("audio", "discord", False, False),
    ("clip", "discord", True, True), ("clip", "mic", True, True), ("clip", "dbd", True, False),
    ("clip", "mic", False, False)])
def test_switching_a_voice_on_brings_the_note(where, key, on, told):
    """Also before the recordings are switched on, and for the sources of the F8 clip."""
    app = _App()
    {"audio": app.rec_audio_vars, "clip": app.rec_clip_src_vars}[where][key].value = on
    call = app._rec_audio_changed if where == "audio" else app._rec_clip_source_changed
    call(key)
    call(key)
    assert len(app.notes) == (1 if told else 0) and app.settings["rec_voices_told"] is told


def test_the_note_names_the_clips_youtube_and_how_to_take_discord_out():
    text = app_settings.VOICES_NOTE()
    assert "wenn alle im Gespräch einverstanden sind" in text and "Pflicht" in text
    for word in ("Discord", "Mikrofon", "Desktop-Ton", "F8", "YouTube", "Clip-Editor", "eigene Spur"):
        assert word in text, word


def test_the_youtube_box_promises_no_upload_without_voices():
    """FSC-0021: the chosen sources stay in the one track, Discord and the microphone too – title and tooltip say so."""
    from fogscout import tooltip
    tip = tooltip.TIPS["Nur den hörbaren Ton hochladen"]
    assert "Discord und Mikrofon bleiben also darin" in tip and "ohne Stimmen" not in tip


def test_a_round_that_is_not_uploaded_says_so_in_the_window():
    """FSC-0021: asked for by right-click – the reason in the log alone was easily missed (a clip goes by itself: log)."""
    from fogscout.app_youtube import YouTubeUpload
    said, logged = [], []
    app = types.SimpleNamespace(_inform=lambda title, text: said.append(text), _log=lambda text, kind: logged.append(text))
    for kind in ("clip", "round"):
        YouTubeUpload._youtube_event(app, "failed", {"rel": f"{kind}.mkv", "kind": kind, "why": "nicht trennen"})
    assert len(logged) == 2 and len(said) == 1 and "round.mkv" in said[0] and "nicht trennen" in said[0]


def test_the_youtube_card_says_it_on_the_settings_and_in_the_assistant():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_pages, qt_window
    assert "'st.more.yt_voices'" in repr(qt_window.SPECS["settings"]) and "'st.more.yt_voices'" in repr(qt_pages.SETUP)


# ---------------------------------------------------------------- what the note promises about Discord
def test_without_discord_the_editors_file_has_none_and_the_f8_clip_keeps_its_track():
    """The editor maps only the mix (tracks 2, 4 and 5 – neither Discord's nor track 1 with everything); the F8 clip
    without Discord has it out of the first track, the tracks behind it stay (1.14.4) – the note says so."""
    mix = {"dbd": 1.0, "discord": 0.0, "mic": 1.0, "other": 1.0}
    graph, amap = obsrec.audio_graph(5, mix)
    assert amap == "[aout]" and "[0:a:2]" not in graph and "[0:a:0]" not in graph and graph.count("[0:a:") == 3
    maps, _codec = obsrec.clip_sound_args(5, ("dbd", "mic", "other"), 31)
    assert "[0:a:2]" not in maps[1] and "0:a:2" in maps


def _tone(path, track, hz):
    import re
    p = subprocess.run([obsrec.ffmpeg_exe(), "-hide_banner", "-i", path, "-map", f"0:a:{track}", "-af",
                        f"bandpass=f={hz}:width_type=h:w=60,bandpass=f={hz}:width_type=h:w=60,volumedetect",
                        "-f", "null", "-"], capture_output=True, stdin=subprocess.DEVNULL, timeout=120)
    return float(re.search(rb"mean_volume: (-?[\d.]+)", p.stderr).group(1))


def test_real_ffmpeg_takes_discord_out_of_a_recording(tmp_path):
    if obsrec.ffmpeg_exe() is None:
        pytest.skip("imageio-ffmpeg not installed")
    from fogscout import clipedit
    tones = {"dbd": 400, "discord": 1000, "mic": 2500, "other": 5000}
    src, out = str(tmp_path / "round.mkv"), str(tmp_path / "clip.mp4")
    args = [obsrec.ffmpeg_exe(), "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=160x90:rate=10:duration=3"]
    for hz in tones.values():
        args += ["-f", "lavfi", "-i", f"sine=frequency={hz}:duration=3"]
    subprocess.run(args + ["-filter_complex", "[1:a][2:a][3:a][4:a]amix=inputs=4:normalize=0[all]", "-map", "0:v",
                           "-map", "[all]", "-map", "1:a", "-map", "2:a", "-map", "3:a", "-map", "4:a", "-g", "10",
                           "-c:v", "libx264", "-c:a", "aac", src], check=True, stdin=subprocess.DEVNULL, timeout=120)
    assert obsrec.audio_tracks(src) == 5 and _tone(src, 0, tones["discord"]) > -40
    mix = {"dbd": 1.0, "discord": 0.0, "mic": 1.0, "other": 1.0}
    ok, why = clipedit.cut(src, 0, 3, out, "copy", mix=mix, info=clipedit.probe(src))
    assert ok, why
    assert obsrec.audio_tracks(out) == 1                                     # no track of Discord's behind it
    assert _tone(out, 0, tones["dbd"]) > -40 > -60 > _tone(out, 0, tones["discord"])


# ---------------------------------------------------------------- the whole program
@pytest.mark.parametrize("stored,told", [({"rec_on": True}, True), ({"rec_on": True, "settings_version": 14}, False)])
def test_the_program_tells_an_existing_user_after_the_start_and_a_new_one_nothing(tmp_path, monkeypatch, stored, told):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    import time
    from fogscout.app import App
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, **stored}), encoding="utf-8")
    monkeypatch.setattr(App, "CRASH_ASK_DELAY_MS", 50)
    monkeypatch.setattr("fogscout.overview.obs_connected", lambda _app: True)
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.qt.show()
        end = time.monotonic() + (10 if told else 1)
        while time.monotonic() < end and not app.settings["rec_voices_told"]:
            app.qapp.processEvents()
            time.sleep(0.01)
        assert app.settings["rec_voices_told"] is told and app.rec_audio_vars["discord"].get() is told
        if told:
            assert app._qt_question[:2] == ("Stimmen in der Aufnahme", app_settings.VOICES_NOTE())
        else:                                                                # … until Discord is switched on
            app._qt_reg["st.more.rec_audio_discord"].invoke()
            assert app.settings["rec_voices_told"] is True and app._qt_question[0] == "Stimmen in der Aufnahme"
            assert app.settings["rec_audio_discord"] is True
    finally:
        app.quit()
