"""FSC-0099: a recording Fog Scout makes by itself is never spoken of as one of OBS – on the recordings page, in the overview, at the
foot of the navigation, in the settings, the messages and the diagnosis. With OBS every text stays what it was. A stand-in OBS
answers for both kinds; nothing here records."""
import ast
import importlib
import inspect
import json
import os
import string
import time

import pytest

from fogscout import app_recordings, app_settings, diagnose, obsrec, overview
from test_obs_requests import BY, ROUND, _on_start
from test_obsrec import _drain
import test_obs_requests
import test_uimodel

app_root, talk = test_uimodel.app_root, test_obs_requests.talk

KINDS = ["obs", "own"]
OBS_WORDS = ("OBS", "Spielaufnahme", "Wiederholungspuffer")


@pytest.fixture(params=KINDS)
def kind(request, monkeypatch):
    monkeypatch.setattr(obsrec.ObsSource, "name", request.param)
    return request.param


@pytest.fixture
def own(monkeypatch):
    monkeypatch.setattr(obsrec.ObsSource, "name", "own")


def _speaks_of_obs(text) -> bool:
    return any(w in text for w in OBS_WORDS)


def _texts(t, *kinds) -> list:
    return [d.get("text") or d.get("why") for k, d in _drain(t.posted) if k in kinds and (d.get("text") or d.get("why"))]


def _write(t, whole):
    with open(t.obs.recording, "wb") as f:
        f.write(b"\x1a\x45\xdf\xa3" + b"\0" * (obsrec.MIN_FILE_BYTES + 10) if whole else b"\0" * 10)


# ---- what the recorder says
@pytest.mark.parametrize("by", BY)
def test_a_recording_that_runs_already(talk, kind, by):
    t = talk()
    t.obs.recording = "other.mkv"
    t.after(*BY[by][:2])
    [said] = _texts(t, "status")
    assert _speaks_of_obs(said) is (kind == "obs") and t.recorder.status == said


def test_a_round_that_could_not_be_recorded(talk, kind):
    t = talk()
    t.recorder.cfg.port, port = 1, t.recorder.cfg.port
    t.after("start", ROUND)
    t.after("stop", {})
    t.recorder.cfg.port = port

    def refused(answer):
        answer["d"]["requestStatus"] = {"result": False, "code": 500, "comment": ""}
        return answer
    send = t.obs._send
    _on_start(t, refused)
    t.after("start", ROUND)
    t.after("stop", {})
    t.obs._send, t.obs.recording = send, None
    t.after("start", ROUND)
    t.obs.recording = None                                                   # it is over before the round is
    t.after("stop", {})
    lost = _texts(t, "lost")
    assert len(lost) == 3 and [_speaks_of_obs(s) for s in lost] == [kind == "obs"] * 3


@pytest.mark.parametrize("what", ["rec_pause", "stop"])
def test_something_else_is_recorded_meanwhile(talk, kind, what):
    t = talk()
    t.after("start", ROUND)
    t.recorder.active["gone"] = True
    t.after(what, True if what == "rec_pause" else {})
    said = [s for s in _texts(t, "status") if "schon zu Ende" in s]
    assert len(said) == 1 and _speaks_of_obs(said[0]) is (kind == "obs")


def test_a_recording_that_stops_in_the_round(talk, kind):
    t = talk()
    t.after("start", ROUND)
    t.obs.recording = None
    t.recorder._free_t = 0.0
    t.recorder._watchdog()
    [said] = _texts(t, "warn")
    assert _speaks_of_obs(said) is (kind == "obs")


@pytest.mark.parametrize("picture", ["schwarz", "eingefroren", "beschädigt"])
def test_a_bad_picture_never_leads_to_the_game_capture(talk, kind, monkeypatch, picture):
    """The game capture hooks into the game: Fog Scout neither does that nor names it, with OBS as little as by itself."""
    monkeypatch.setattr(obsrec, "picture_check", lambda path: picture)
    t = talk()
    t.after("start", ROUND)
    _write(t, picture != "beschädigt")
    t.after("stop", {})
    [said] = _texts(t, "warn")
    assert _speaks_of_obs(said) is (kind == "obs") and "Spielaufnahme" not in said
    assert ("Fenster-Vollbild" in said) is (picture == "schwarz" or (kind == "own" and picture == "eingefroren"))


@pytest.mark.parametrize("state", ["off", "not switched on", "nothing saved"])
def test_an_instant_clip_that_cannot_be_made(talk, kind, monkeypatch, state):
    t = talk(instant=True, replay={"off": False, "not switched on": None}.get(state, True))
    if state == "nothing saved":
        monkeypatch.setattr(obsrec.ObsSource, "save_buffer", lambda self, c, folder, hurry=False: "")
    t.after("clip", {})
    [why] = _texts(t, "clip")
    assert _speaks_of_obs(why) is (kind == "obs")


def test_the_last_seconds_that_do_not_run_along(talk, kind):
    t = talk(instant=True)
    t.obs.replay_fails = True
    t.after("game", True)
    _drain(t.posted)
    t.recorder._next_check = 0.0
    t.recorder._recheck()
    [said] = _texts(t, "warn")
    assert _speaks_of_obs(said) is (kind == "obs")


def test_only_what_deals_with_obs_itself_names_it():
    """Every other text of the recorder goes through obsrec.words."""
    about_obs = {"_test", "_launch_obs", "_setup", "_quality", "_audio", "_video", "_overlay_video", "_scene", "_input_tracks", "_refit",
                 "_look_at_picture", "_hush", "_video_source", "_trial_try"}
    recorder = next(n for n in ast.parse(inspect.getsource(obsrec)).body if isinstance(n, ast.ClassDef) and n.name == "Recorder")
    named = {}
    for f in recorder.body:
        for n in ast.walk(f):
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_" and n.args and isinstance(n.args[0], ast.Constant):
                if _speaks_of_obs(n.args[0].value):
                    named.setdefault(f.name, n.args[0].value)
    assert set(named) == about_obs


def test_the_words_for_the_own_recording_never_name_obs_in_any_language():
    def holes(s):
        return {name for _t, name, _f, _c in string.Formatter().parse(s) if name}
    texts = [*obsrec.OWN_WORDS.values(), *app_recordings.OWN_CAUSES.values()]
    assert all(_speaks_of_obs(k) for k in obsrec.OWN_WORDS) and not any(_speaks_of_obs(s) for s in texts)
    assert all(holes(own) <= holes(obs) for obs, own in obsrec.OWN_WORDS.items())
    for lang in ("en", "it", "ru", "zh", "ja", "ko"):
        table = next(v for v in vars(importlib.import_module(f"fogscout.i18n_{lang}")).values() if isinstance(v, dict) and len(v) > 500)
        assert not any("OBS" in table[s] for s in texts), lang


# ---- the card
READY = {"connected": True, "recording": False, "buffer": True, "buffer_s": 60, "width": 1920, "height": 1080, "fps": 60.0, "encoder": "NVENC H.264"}


@pytest.mark.parametrize("d, state, level", [
    (None, "Wartet auf DBD", ""), ({"connected": False, "error": ""}, "Wartet auf DBD", ""),
    ({"connected": False, "error": "window"}, "Aufnahme nicht möglich", "err"), ({"connected": False, "error": "other"}, "Aufnahme nicht möglich", "err"),
    (READY, "Bereit · die letzten 60 s für F8 laufen mit", ""), ({**READY, "buffer": False}, "Bereit", ""), ({**READY, "buffer": None}, "Bereit", ""),
    ({**READY, "recording": True, "ours": True, "seconds": 5.0}, "Nimmt auf · 00:05", "ok")],
    ids=["nothing yet", "no game", "no picture", "something new", "ready", "ready without F8", "cannot do F8", "records"])
def test_the_card_of_the_own_recording(d, state, level):
    lines = app_recordings.rec_card_text(d, 0.0, 300, own=True)
    assert lines[0] == state and not any(_speaks_of_obs(s) for s in lines) and app_recordings.rec_card_level(d, True, True, True) == level
    assert lines[2] == "" and bool(lines[1]) is bool(d and (d.get("error") or d.get("connected")))
    for kind in app_recordings.OWN_CAUSES:
        assert app_recordings.rec_card_text({"connected": False, "error": kind}, own=True)[1] == app_recordings.OWN_CAUSES[kind]


@pytest.fixture
def app(app_root):
    """The program with recording switched on; its recorder asks nobody."""
    from fogscout.app import App
    (app_root / "rec").mkdir()
    (app_root / "settings.json").write_text(json.dumps({"welcome_seen": True, "rec_on": True, "rec_folder": str(app_root / "rec"),
                                                        "rec_voices_told": True}), encoding="utf-8")
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app.recorder.poll = lambda: None
    app.toasts = []
    app._clip_toast = lambda title, text, seconds=3: app.toasts.append((title, text))
    app.nb.select(str(app.tab_recordings))
    yield app
    app.recorder.active = None
    app.quit()


def _shown(app) -> dict:
    return {name: bool(getattr(app, name).winfo_manager()) for name in ("rec_obs_btn", "rec_start_btn", "rec_pause_btn", "rec_f8_btn")}


def test_the_card_offers_what_the_recording_can_do(kind, app, monkeypatch):
    app._rec_event("obs_status", READY)
    assert _shown(app) == {"rec_obs_btn": False, "rec_start_btn": True, "rec_pause_btn": False, "rec_f8_btn": True}
    app.recorder.active = {"since": time.time(), "marks": []}
    app._rec_event("obs_status", {**READY, "recording": True, "seconds": 60.0, "bytes": 90_000_000})
    assert _shown(app)["rec_pause_btn"] and str(app.rec_f8_btn.cget("state")) == "normal"
    monkeypatch.setattr(obsrec.ObsSource, "can", frozenset())
    app._rec_card_render()
    assert not _shown(app)["rec_pause_btn"] and str(app.rec_f8_btn.cget("state")) == "disabled"
    monkeypatch.undo()
    app._rec_card_render()
    assert _shown(app)["rec_pause_btn"]


def test_the_sliders_offer_the_values_of_obs_only_with_obs(kind, app, monkeypatch):
    app.settings.set("rec_obs_before", {"x": "y"})
    app._rec_event("obs_status", READY)
    asked = []
    monkeypatch.setattr(app, "_context_menu", lambda items, pos, act: asked.append(items))
    app._rec_values_menu()
    ids = {i[0] for i in asked[0] if i} - {None}
    assert ids == ({"better", "undo", "obs"} if kind == "obs" else set()) and any(i and i[1] for i in asked[0])
    assert any(_speaks_of_obs(i[1]) for i in asked[0] if i) is (kind == "obs")


def test_the_card_leads_to_the_connection_only_with_obs(kind, app):
    app._rec_event("obs_status", {"connected": False, "error": "window"})
    assert _shown(app)["rec_obs_btn"] is (kind == "obs") and not (_shown(app)["rec_start_btn"] or _shown(app)["rec_f8_btn"])
    assert _speaks_of_obs(app.rec_state_var.get() + app.rec_live_var.get()) is (kind == "obs")


def test_the_pause_key_says_that_it_cannot(kind, app, monkeypatch):
    asked = []
    monkeypatch.setattr(app.recorder, "record_pause", lambda on: asked.append(on))
    app.recorder.active = {"since": time.time(), "marks": []}
    monkeypatch.setattr(obsrec.ObsSource, "can", frozenset())
    app.record_pause_toggle()
    assert asked == [] and app.toasts == [("Diese Aufnahme lässt sich nicht pausieren.", "")]


def test_the_texts_of_the_page_and_the_messages(kind, app, monkeypatch):
    told = []
    monkeypatch.setattr(app, "_inform", lambda title, text: told.append(text))
    monkeypatch.setattr(app.recorder, "instant_clip", lambda **k: None)
    app._rec_render(force=True)
    app.mark_clip()
    app._rec_unindexed({"folder": "x", "busy": True})
    app.recorder.active = {"since": time.time(), "marks": []}
    said = [app.rec_empty_var.get(), app.rec_offer_label.cget("text"), app.toasts[-1][1], app._update_blocked(), *told]
    app._restart_blocked("x")
    said.append(told[-1])
    assert len(told) == 2 and all(said) and [_speaks_of_obs(s) for s in said] == [kind == "obs"] * len(said), said


def test_the_empty_library_of_the_editor(kind, app, tmp_path):
    from test_ytupload import FF
    if not FF:
        pytest.skip("needs ffmpeg")
    from fogscout import clipedit
    path = str(tmp_path / "a.mp4")
    assert obsrec._run([FF, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=1:size=160x90:rate=30", path], timeout=60)[0] == 0
    win = app._clip_window(obsrec.Recording(t=1.0, file="a.mp4"), path, info=clipedit.probe(path, FF))
    try:
        assert _speaks_of_obs(win.library.empty.text()) is (kind == "obs")
    finally:
        win.close()


# ---- overview, navigation, settings
def _overview(app) -> dict:
    [row] = [r for r in overview.connections(app) if r[0] == "obs"]
    return dict(foot=overview.status_rows(app, 0.0, True)[0], link=row[1:], switch=next(s.label for s in overview.switches(app) if s.key == "rec"),
                state=overview.switch_state(app, "rec", True))


def test_the_overview_and_the_foot_of_the_navigation(kind, app):
    app.recorder.space.t, app.recorder.space.folder = 1.0, "x"
    app._rec_card_state({"connected": False, "error": "window"})
    got = _overview(app)
    if kind == "obs":
        assert got == dict(foot=("OBS", "OBS nicht erreichbar", "warn"), link=("OBS", "OBS nicht erreichbar", "warn"),
                           switch="Aufnahmen mit OBS", state=("warn", "OBS nicht erreichbar"))
        return
    assert got == dict(foot=("Aufnahme", "nicht bereit", "warn"), link=("OBS", "nicht benutzt", "off"), switch="Aufnahmen mit Fog Scout",
                       state=("warn", "nicht bereit"))
    app._rec_card_state({"connected": False, "error": ""})
    assert _overview(app)["foot"] == ("Aufnahme", "wartet auf DBD", "off")
    app._obs_state, app.recorder._game, app.recorder._reachable = None, True, False
    assert _overview(app)["foot"] == ("Aufnahme", "nicht bereit", "warn")
    from fogscout import tooltip
    assert "Fog Scout nimmt" in tooltip.tip_for_label("Aufnahmen mit Fog Scout")


@pytest.mark.parametrize("words", ["OBS", "Aufnahme", "Recording"])
def test_a_click_at_the_foot_goes_by_the_entry_not_by_its_words(kind, app, monkeypatch, words):
    """FSC-0099: a heading may change with the source and the language."""
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    shown = []
    monkeypatch.setattr(app, "_reveal_rec", lambda card="st.more.rec": shown.append(card))
    monkeypatch.setattr(app.qt, "_post", lambda action, arg=None: app._qt_event(action, arg))
    app.qt.show_status_rows([(words, "bereit", "ok"), ("Server", "–", "off")])
    foot = app.qt.nav_foot
    for row, *_rest in foot.rows:
        foot.eventFilter(row, QMouseEvent(QEvent.MouseButtonRelease, QPointF(4, 4), QPointF(4, 4), Qt.LeftButton, Qt.NoButton, Qt.NoModifier))
    assert shown == ["st.more.obs" if kind == "obs" else "st.more.rec"] and app.qt.current_key() == "server"


def test_the_connection_to_obs_has_a_line_of_its_own(own, app, talk):
    """With OBS both boxes say the same (test_uimodel); a recording of one's own is not the state of OBS, nor the other way round."""
    def lines():
        return [(label.cget("textvariable").get(), label._dbdms_level) for label in (app.rec_status_label, app.obs_status_label)]
    app.recorder.test = lambda *a: None
    app._rec_event("status", {"text": "Aufnahme pausiert", "ok": True})
    app._rec_test()
    assert lines() == [("Aufnahme pausiert", "ok"), ("Verbinde mit OBS …", "")] and app.obs_status_var.get() == "Verbinde mit OBS …"
    t = talk()
    t.recorder.status = "Aufnahme pausiert"
    for port, level in ((t.recorder.cfg.port, "ok"), (1, "err")):
        t.recorder.cfg.port = port
        t.after("test", 1)
        for k, d in _drain(t.posted):
            app._rec_event(k, d)
        assert lines()[0] == ("Aufnahme pausiert", "ok") and "OBS" in lines()[1][0] and lines()[1][1] == level
    assert t.recorder.status == "Aufnahme pausiert"                         # the diagnosis tells what the recording does
    t.after("rec_stop")
    [(k, d)] = _drain(t.posted)
    app._rec_event(k, d)
    assert lines()[0] == ("Keine Aufnahme läuft", "ok")


def test_the_diagnosis_tells_numbers_and_kinds_only(kind, app, monkeypatch):
    monkeypatch.setattr(obsrec.ObsSource, "status", lambda self: {"state": "running", "why": "", "trouble": "encoder", "pictures": 600, "missing": 3,
                                                                  "file": r"C:\Users\somebody\x.mkv"}, raising=False)
    app.recorder.status = r"Gespeichert: C:\Users\somebody\x.mkv"
    app.recorder.active = {"since": time.time(), "marks": [], "tracks": obsrec.Named(("pc", "mic")), "label": "Coal Tower"}
    text = diagnose.collect(app)
    if kind == "obs":
        assert "OBS-Aufnahme: an=True" in text and "Eigene Aufnahme:" not in text
        return
    [line] = [x for x in text.splitlines() if x.startswith("Eigene Aufnahme:")]
    assert line == ("Eigene Aufnahme: an=True nimmt_auf=True Zustand=running Ende=– Fehler=encoder Encoder=– Bilder=600 fehlende_Bilder=3 "
                    "Tonspuren=2 wartende_Einträge=0")
    assert "OBS-Aufnahme:" not in text and "somebody" not in line


def test_nothing_is_wrong_without_a_source():
    """Stand-ins for the recorder know nothing of a source: OBS, and it can do everything."""
    assert not obsrec.by_itself(None) and obsrec.able(object(), obsrec.PAUSE) and app_settings.obsrec is obsrec and os.sep
