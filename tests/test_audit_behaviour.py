"""1.57.174: what the audit of the whole program found in detection, overlay, window and calculator – each of these
failed before."""
import json
import os
import sys
import time
import types

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import (corpus, detector, discordrpc, fsops, gencalc, history, hookstate, hotkeys, i18n, inputs, lobby,  # noqa: E402
                      medialib, obsrec, official, overview, relupdate, roundexport, shorts, spotify, statsclaude,
                      takeover, ticktime, timers)

T0 = 1_700_000_000.0


# ---------------------------------------------------------------- detection
def _look(scores, best, fit=-0.2, text="COAL TOWER"):
    return detector.FrameResult({(m, 1): s for m, s in scores.items()}, (best, 1), text, "", fit)


def test_a_name_that_cannot_be_read_in_one_look_neither_wins_nor_is_ruled_out():
    acc = detector.Accumulator()
    acc.add(_look({"a": -30.0, "b": -2.0, "long": -np.inf}, "b"), hold=True)     # the picture cut off once
    p = acc.map_posterior()
    assert max(p, key=p.get) == "b" and p["long"] <= p["b"]
    for _i in range(4):
        acc.add(_look({"a": -40.0, "b": -40.0, "long": -1.0}, "long"), hold=True)
    p = acc.map_posterior()
    assert max(p, key=p.get) == "long"                                          # four clean looks count


def test_a_map_missing_from_a_look_gains_nothing_by_it():
    acc = detector.Accumulator()
    acc.add(_look({"a": -2.0, "b": -1.0, "c": -9.0}, "b"), hold=True)
    for _i in range(4):
        acc.add(_look({"b": -1.0, "c": -9.0}, "b"), hold=True)
    acc.add(_look({"b": -1.0, "c": -9.0, "new": -8.0}, "b"), hold=True)
    p = acc.map_posterior()
    assert max(p, key=p.get) == "b"


def test_the_endgame_part_reaches_the_rows_below_the_bar_at_every_height():
    for h in (1080, 1440, 1600, 2160, 2880):
        _x, y, _w, bh = hookstate.endgame_box(round(h * 16 / 9), h)
        assert y + bh >= round(hookstate.EG_BELOW[1] * h)


def test_a_search_cancelled_after_one_look_leaves_nothing_for_the_next():
    q = lobby.QueueTracker()
    for t in (0, 1):
        q.update(lobby.LobbyView("play", 0.0), T0 + t)
    q.update(lobby.LobbyView("cancel", 0.0, "", "00:34 EST. 02:00"), T0 + 5)
    assert q._starts or q._killers
    for t in (10, 11):
        q.update(lobby.LobbyView("play", 0.0), T0 + t)
    assert not q._starts and not q._killers and q.state == "idle"


def test_a_corpus_picture_without_its_side_file_does_not_stay(tmp_path, monkeypatch):
    real = fsops.write_new

    def write_new(path, data):
        if path.endswith(".json"):
            raise OSError("disk full")
        return real(path, data)
    monkeypatch.setattr(fsops, "write_new", write_new)
    img = np.zeros((1440, 2560, 3), np.uint8)
    res = types.SimpleNamespace(name_text="x", realm_text="", name_fit=0.0, realm_fit=None, best=("a", 1), scores={}, ms=1.0)
    dec = types.SimpleNamespace(map_id="a", variant=1, unsure=False, probability=1.0)
    with pytest.raises(OSError):
        corpus.save(str(tmp_path), img, detector.Separator(700, 1000, 1500, 0.2, 2.0), res, dec, (2560, 1440), False, None, ["en"], "1")
    left = [f for _b, _d, fs in os.walk(tmp_path) for f in fs]
    assert left == []


# ---------------------------------------------------------------- inputs, hotkeys, timers
def test_the_input_log_is_only_kept_while_the_recording_wants_it():
    r = inputs.Reader(poll=lambda: inputs.EMPTY)
    r._log = [(1.0, 3)]
    r.keep(False)
    assert r.take_log() == []
    assert r._keep is False


def test_a_damaged_input_file_is_no_input_file(tmp_path):
    p = tmp_path / "a.inputs.json"
    p.write_text("[" * 200_000, encoding="utf-8")
    assert inputs.load(str(p)) == []
    p.write_text(json.dumps({"format": inputs.FILE_FORMAT, "events": [[10 ** 400, 1]]}), encoding="utf-8")
    assert inputs.load(str(p)) == []


@pytest.mark.parametrize("combo", ["ctrl+ß", "ctrl+ü", "ctrl+²", "ctrl+٣"])
def test_a_letter_without_a_key_of_its_own_is_refused(combo):
    with pytest.raises(ValueError):
        hotkeys.parse(combo)


def test_changing_one_timer_leaves_the_others_running():
    b = timers.TimerBoard()
    b.start(0, 60, T0)
    b.start(1, 60, T0)
    b.clear(0)
    assert b.left(0, T0 + 1) is None and b.left(1, T0 + 1)


def test_the_cpu_share_of_ten_minutes_covers_ten_minutes():
    c = ticktime.CpuShare()
    for i in range(5 * 600 + 1):                              # five looks a second; busy in the first five minutes
        c.note(i / 5, min(i / 5, 300.0) * 0.5)
    assert c.percent(600) == pytest.approx(25.0, abs=1) and c.percent(60) == pytest.approx(0.0, abs=0.5)


# ---------------------------------------------------------------- window
def test_questions_come_one_after_the_other():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app_qt import QtShell
    app = types.SimpleNamespace(done=[])
    put = lambda title, fn: QtShell._qt_put_question(app, (title, "?", fn, None, False))      # noqa: E731
    put("install", lambda: app.done.append("install"))
    put("delete", lambda: app.done.append("delete"))
    QtShell._qt_answer(app, True)                             # the OK was for the question on the screen
    assert app.done == ["install"] and app._qt_question[0] == "delete"
    QtShell._qt_answer(app, False)
    assert app.done == ["install"] and app._qt_question is None


def test_the_event_names_of_the_diagnosis_hold_no_typed_text():
    from fogscout.app import _event_name
    assert _event_name(("ui", "ask", "why do I lose against Nurse")) == "ui ask"
    assert _event_name(("ui", "page", "stats")) == "ui page stats"
    assert _event_name(("detected", {"map_id": "x"})) == "detected"


def test_an_entry_is_replaced_in_one_step():
    from fogscout import uimodel as ui
    v, seen = ui.StringVar(value="old"), []
    v.trace_add("write", lambda *_a: seen.append(v.get()))
    ui.Entry(None, textvariable=v).replace("new")
    assert seen == ["new"]


def test_all_rows_go_at_once_and_new_ones_come():
    from fogscout import uimodel as ui
    t = ui.Treeview(None, columns=("a",))
    for i in range(20):
        t.insert("", "end", iid=str(i), values=(i,))
    t.insert("3", "end", iid="kid", values=("k",))
    t.selection_set("5")
    t.delete(*t.get_children())
    assert t.get_children() == () and t.selection() == () and not t.exists("kid")
    t.insert("", "end", iid="1", values=("new",))
    assert [r[0] for r in t.rows()] == ["1"]


def test_a_name_that_got_its_ending_later_never_takes_an_existing_file(tmp_path):
    (tmp_path / "a.txt.zip").write_bytes(b"mine")
    assert fsops.with_ext(str(tmp_path / "a.txt"), ".zip") == str(tmp_path / "a.txt (2).zip")
    assert fsops.with_ext("b.ZIP", ".zip") == "b.ZIP"


def test_a_thin_strip_gives_no_giant_preview():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PIL import Image

    from fogscout import picturedlg
    p = picturedlg.preview(Image.new("RGBA", (10_000, 10)))
    assert p.width <= picturedlg.PREVIEW_W and p.height >= 1


def test_settings_nested_too_deep_do_not_stop_the_start(tmp_path):
    p = tmp_path / "settings.json"
    p.write_text("[" * 200_000, encoding="utf-8")
    before = i18n.language() if hasattr(i18n, "language") else None
    try:
        assert i18n.init_from_settings(str(p))
    finally:
        if before:
            i18n.set_language(before)


# ---------------------------------------------------------------- takeover, updates, connections
def _checkout(tmp_path):
    src, dst = tmp_path / "old", tmp_path / "data"
    (src / "fogscout").mkdir(parents=True)
    (src / "backup").mkdir()
    dst.mkdir()
    (src / "start.bat").write_text("x")
    (src / "backup" / "a.json").write_text("1")
    (src / "settings.json").write_text('{"autostart": false}')
    takeover.record(str(dst), str(src))
    return src, dst


def test_a_takeover_that_failed_is_offered_again_although_the_program_ran(tmp_path, monkeypatch):
    from fogscout import __main__ as main
    src, dst = _checkout(tmp_path)
    real = takeover._copy_file
    monkeypatch.setattr(takeover, "_copy_file", lambda s, d: (_ for _ in ()).throw(OSError("locked")))
    with pytest.raises(OSError):
        main.offer_takeover(str(dst), ask=lambda _t: True)
    monkeypatch.setattr(takeover, "_copy_file", real)
    (dst / "settings.json").write_text('{"defaults": 1}')                      # written when the program ended
    assert takeover.pending(str(dst)) == str(src)
    assert "settings.json" in main.offer_takeover(str(dst), ask=lambda _t: True)
    assert json.loads((dst / "settings.json").read_text()) == {"autostart": False}
    assert (dst / "settings.json.vor-uebernahme").exists() and takeover.pending(str(dst)) is None


def test_a_folder_that_cannot_be_listed_stops_the_takeover(tmp_path, monkeypatch):
    src, dst = _checkout(tmp_path)
    real = os.scandir

    def scandir(path="."):
        if str(path).endswith("backup"):
            raise PermissionError("not now")
        return real(path)
    monkeypatch.setattr(os, "scandir", scandir)
    with pytest.raises(OSError):
        takeover.copy(str(src), str(dst))
    assert not (dst / "settings.json").exists()


def test_a_setup_copy_cut_off_is_cleared_away(tmp_path):
    name = "FogScout-Setup-1.2.3.exe"
    left = fsops.tmp_name(str(tmp_path / name))
    open(left, "wb").close()
    (tmp_path / ".notes.txt.1.ab12.tmp").write_text("mine")
    assert relupdate.clean_update_folder(str(tmp_path)) == 1
    assert os.listdir(tmp_path) == [".notes.txt.1.ab12.tmp"]


def _run_commands(thread, *cmds):
    for c in cmds:
        thread.cmds.put(c)
    thread.cmds.put(("quit", None))
    thread._tick = lambda: None
    thread.run()


def test_spotifys_pause_survives_a_change_of_the_settings():
    s = spotify.SpotifyLink(lambda *_a: None)
    s.on, s.client_id, s._refresh, s._retry_at = True, "a" * 32, "tok", 9e9
    _run_commands(s, ("config", (True, "a" * 32, "")))
    assert s._retry_at == 9e9
    s2 = spotify.SpotifyLink(lambda *_a: None)
    s2.on, s2.client_id, s2._retry_at = True, "a" * 32, 9e9
    _run_commands(s2, ("config", (True, "b" * 32, "")))
    assert s2._retry_at == 0.0


def test_another_discord_id_ends_the_old_connection():
    p = discordrpc.Presence(lambda *_a: None)
    p.on, p.client_id, p._ipc = True, "1", object()
    gone = []
    p._disconnect = lambda clear=False: gone.append(p.client_id)
    _run_commands(p, ("config", (True, "1", True, True)))
    assert gone == ["1"]                                                       # only the end of the thread
    gone.clear()
    _run_commands(p, ("config", (True, "2", True, True)))
    assert gone == ["1", "2"]


# ---------------------------------------------------------------- recordings, statistics
def test_a_mark_stands_where_the_key_was_pressed():
    r = obsrec.Recorder(lambda *_a, **_k: None)
    r.active = {"since": time.time() - 100.0}
    r.mark()
    cmd, wall = r.cmds.get_nowait()
    assert cmd == "mark" and abs(wall - time.time()) < 5
    r._mark(wall - 30.0)                                                       # the thread was busy for 30 s
    assert r.active["marks"][0] == pytest.approx(70.0, abs=1.0)


def test_only_the_subtitle_of_the_moment_is_drawn(monkeypatch):
    from PIL import Image
    spec = shorts.ShortSpec(subs=[shorts.Sub(i, i + 1, f"text {i}") for i in range(50)])
    drawn = []
    monkeypatch.setattr(shorts, "text_picture", lambda t, *_a: drawn.append(t))
    shorts.paste_texts(Image.new("RGB", (90, 160)), spec, 7.5)
    assert drawn == ["text 7"]


def test_one_damaged_montage_leaves_the_others_in_the_library(tmp_path):
    from fogscout import project
    good = {"format": project.FORMAT, "name": "good", "parts": [[0, 5, 1]],
            "source": {"files": [{"rel": "a.mkv"}, {"rel": "b.mkv"}]}, "sources": [{"rel": "a.mkv"}, {"rel": "b.mkv"}]}
    monkey = project.montage_sources
    try:
        project.montage_sources = lambda d: [1, 2]
        (tmp_path / ("bad" + project.EXT)).write_text(json.dumps({**good, "parts": 7}), encoding="utf-8")
        (tmp_path / ("good" + project.EXT)).write_text(json.dumps(good), encoding="utf-8")
        assert len(medialib.montage_items(str(tmp_path))) == 2
    finally:
        project.montage_sources = monkey


def test_a_line_break_in_a_csv_cell_starts_no_new_row():
    text = roundexport.csv_text(["a"], [["ok\r=cmd()"], ["x\r\n=1"]])
    assert "\r" not in text.replace("\n", "")


def test_the_same_match_twice_is_one_and_nothing_new_is_not_written(tmp_path):
    p = str(tmp_path / "official.jsonl")
    m = official.Match(t=T0, map="Coal Tower")
    assert official.merge(p, [m, official.Match(t=T0 + 0.2, map="Coal Tower")])[0] == 1
    before = os.stat(p).st_mtime_ns
    os.utime(p, ns=(before - 10 ** 9, before - 10 ** 9))
    assert official.merge(p, official.load(p)) == (0, None)
    assert os.stat(p).st_mtime_ns == before - 10 ** 9


def test_the_summary_for_claude_names_no_path_or_address():
    rounds = [history.Round(t=T0 + i * 900, seconds=600, map_id="", map=name, role="killer", killer="Nurse")
              for i in range(8) for name in ("Coal Tower", r"C:\Users\x\Maps", "10.0.0.7")]
    out = json.dumps(statsclaude.summary(rounds, {}))
    assert "Coal Tower" in out and "Users" not in out and "10.0.0.7" not in out


def test_the_session_of_another_day_is_not_todays():
    r = history.Round(t=T0, seconds=600, map_id="a", map="A", role="killer")
    j = types.SimpleNamespace(rounds=[r], off={}, matches=[])
    assert overview.session_text(j, T0 + 90_000, since=T0 - 10) is not None
    assert overview.session_text(j, T0 + 90_000, since=T0 + 80_000) is None


def test_a_stored_balance_beyond_the_games_is_none():
    assert history._balance(5_000_000) == 5_000_000 and history._balance(10 ** 12) is None


# ---------------------------------------------------------------- calculator
def _data():
    return gencalc.load()


def test_a_toolbox_is_used_up_once_for_five_generators():
    d, calm = _data(), gencalc.Scenario(great=0.0, kicks=0)
    box = next(n for n in d.toolboxes if "Commodious" in n)
    s, bare = gencalc.Survivor((), box), gencalc.Survivor(())
    one = gencalc.one_generator(d, [s], None, calm).seconds
    five = gencalc.five_together(d, [s], None, calm)
    none = gencalc.five_together(d, [bare], None, calm)
    saved = gencalc.one_generator(d, [bare], None, calm).seconds - one
    assert five == pytest.approx(gencalc.five_split(d, [s], None, calm), abs=0.2)
    assert none - five < 2 * saved                                              # before: five times


def test_what_holds_for_every_generator_holds_when_they_split_up():
    d, calm = _data(), gencalc.Scenario(great=0.0, kicks=0)
    perk = next(n for n, e in d.survivor.items() if e["kind"] == "requirement_all")
    a, b = gencalc.Survivor((perk,)), gencalc.Survivor(())
    assert gencalc.five_split(d, [a, b], None, calm, gens=2) == gencalc.five_split(d, [a, a], None, calm, gens=2)


def test_great_and_missed_checks_are_never_more_than_all():
    s = gencalc.Scenario(great=1.0, miss=0.2)
    assert s.great == pytest.approx(0.8) and gencalc.Scenario(great=0.5, miss=0.2).great == 0.5


def test_the_ok_of_a_message_is_no_answer_to_the_question_that_took_its_place():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app_qt import QtShell
    app = types.SimpleNamespace(done=[])
    QtShell._qt_put_question(app, ("saved", "ok", None, None, False))
    app._qt_on_screen = app._qt_question                                       # drawn, clicked – and meanwhile:
    QtShell._qt_put_question(app, ("delete", "?", lambda: app.done.append("delete"), None, True))
    QtShell._qt_answer(app, True)
    assert app.done == [] and app._qt_question[0] == "delete"
    app._qt_on_screen = app._qt_question
    QtShell._qt_answer(app, True)
    assert app.done == ["delete"]
