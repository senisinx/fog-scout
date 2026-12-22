"""1.57.174: what the second look at the audit's own fixes found – each of these failed before."""
import dataclasses
import json
import os
import sys
import threading
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import backups, catalog, clipedit, config, discordrpc, history, inputs, layout, obsrec, official  # noqa: E402
from fogscout import projectsave, recindex, statsclaude, takeover, ytupload as yt  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T0 = 1_700_000_000.0


def _recs(folder, *entries):
    recs = [recindex.Recording(**e) for e in entries]
    for n in {n for r in recs for n in (r.file, r.pre) if n}:
        (folder / n).write_bytes(b"x" * 100)
    recindex.save_index(str(folder), recs)
    return recs


def _recorder(folder):
    said = []
    r = obsrec.Recorder(lambda kind, **k: said.append((kind, k)))                   # not started
    r.folder = lambda: str(folder)
    r._look_at_space = lambda **_k: None
    r.said = said
    return r


class _Obs:
    def __init__(self, **state):
        self.state, self.asked = state, []

    def request(self, what, _data=None):
        self.asked.append(what)
        if what == "GetRecordStatus":
            return {"outputActive": self.state["on"], "outputDuration": self.state["ms"]}
        if what == "StartRecord":
            raise obsrec.ObsError("refused", code=500)
        return {}

    def close(self):
        pass


# ---------------------------------------------------------------- recorder
def test_a_refused_start_is_not_taken_for_a_lost_answer(tmp_path):
    """The user pressed record in OBS just before: refused – and their recording was taken for the round's."""
    r, c = _recorder(tmp_path), _Obs(on=True, ms=0)
    r._client = lambda: c
    with pytest.raises(obsrec.ObsError):
        r._start_record(c)
    assert "GetRecordStatus" not in c.asked


def test_the_users_own_recording_is_not_paused(tmp_path):
    r, c = _recorder(tmp_path), _Obs(on=True, ms=4000)
    r._client = lambda: c
    r.active = {"t": T0, "since": T0, "seen_ms": 60000}
    r._pause(True)
    assert "PauseRecord" not in c.asked and r.active is None and not r.paused
    r.active = {"t": T0, "since": obsrec.time.time() - 60}                        # never looked at, a minute old
    r._pause(True)
    assert "PauseRecord" not in c.asked and r.active is None
    r.active, c.state["ms"] = {"t": T0, "since": T0, "seen_ms": 3000}, 9000
    r._pause(True)
    assert "PauseRecord" in c.asked and r.paused


def test_a_video_two_entries_name_counts_once(tmp_path):
    recs = _recs(tmp_path, dict(t=T0, file="a.mkv", keep=True), dict(t=T0 + 1, file="a.mkv", keep=True),
                 dict(t=T0 + 2, file="c.mkv"))
    left, deleted = recindex.prune(str(tmp_path), recs, 250, 0, free=10 ** 12)      # 200 bytes on the disk
    assert not deleted and len(left) == 3 and recindex.used_bytes(left) == 200


def test_a_farming_mark_leaves_a_shared_video_where_it_is(tmp_path):
    _recs(tmp_path, dict(t=T0, file="a.mkv"), dict(t=T0 + 1, file="a.mkv", keep=True), dict(t=T0, file="b.mkv"))
    r = _recorder(tmp_path)
    r.cfg.farming_sub = True
    r._set_farming(T0, True, "a.mkv")
    assert (tmp_path / "a.mkv").exists()
    r._set_farming(T0, True, "b.mkv")                                              # the one meant, not the first
    assert not (tmp_path / "b.mkv").exists() and (tmp_path / obsrec.FARMING_DIR / "b.mkv").exists()


def _lock(monkeypatch, name, on):
    real = open

    def locked(path, *a, **k):
        if on[0] and os.path.basename(str(path)) == name:
            raise PermissionError(13, "locked")
        return real(path, *a, **k)
    monkeypatch.setattr(recindex, "LOCKED_WAIT_S", 0)
    monkeypatch.setattr(recindex, "open", locked, raising=False)


def test_a_locked_index_gets_the_round_later(tmp_path, monkeypatch):
    _recs(tmp_path, dict(t=T0, file="old.mkv"))
    (tmp_path / "obs.mkv").write_bytes(b"v" * 100)
    on = [True]
    _lock(monkeypatch, recindex.INDEX, on)
    r = _recorder(tmp_path)
    r._file_away({"t": T0 + 9, "since": T0 + 9, "label": "Coal Tower", "map_id": "coal", "marks": [3.0]},
                 str(tmp_path / "obs.mkv"))
    r._late_steps(force=True)                                                      # locked still
    on[0] = False
    r._late_steps(force=True)
    got = {x.t: x for x in recindex.load_index(str(tmp_path))}
    assert set(got) == {T0, T0 + 9} and got[T0 + 9].marks == [3.0] and not r._late


def test_a_locked_clip_index_gets_the_clip_later(tmp_path, monkeypatch):
    clips = tmp_path / obsrec.CLIPS_DIR
    clips.mkdir()
    (clips / "a.mp4").write_bytes(b"v")
    (clips / "b.mp4").write_bytes(b"v")
    r = _recorder(tmp_path)
    r._add_clip({"file": "a.mp4"})
    on = [True]
    _lock(monkeypatch, recindex.CLIPS_INDEX, on)
    r._add_clip({"file": "b.mp4", "label": "x"})                                   # raised: no "clip saved" either
    r._set_link("clip", "Clips/b.mp4", "vid")                                      # uploaded before it was entered
    on[0] = False
    r._late_steps(force=True)
    assert {c.file: c.yt for c in recindex.load_clips(str(clips))} == {"a.mp4": "", "b.mp4": "vid"}
    r._set_link("clip", "Clips/none.mp4", "vid")                                   # no entry, none on its way
    assert not r._late


def test_a_late_entry_is_measured_pruned_and_only_for_its_own_video(tmp_path):
    r = _recorder(tmp_path)
    for name in ("a.mkv", "b.mkv"):
        (tmp_path / name).write_bytes(b"v" * 100)
        r._entry_later(str(tmp_path), recindex.Recording(t=T0, file=name))
    os.replace(tmp_path / "b.mkv", tmp_path / "moved.mkv")
    (tmp_path / "b.mkv").write_bytes(b"the user's own")

    def broken():
        raise UnicodeEncodeError("utf-8", "x", 0, 1, "surrogate")
    r._late.insert(0, (0.0, broken, ""))                                           # takes none of the others with it
    r._late_steps(force=True)
    assert [(x.file, x.size) for x in recindex.load_index(str(tmp_path))] == [("a.mkv", 100)]


def test_a_lock_while_the_pre_roll_is_joined_keeps_the_new_marks(tmp_path, monkeypatch):
    (tmp_path / "obs.mkv").write_bytes(b"v" * 100)
    r = _recorder(tmp_path)
    real, calls = obsrec.save_index, []

    def save(folder, recs):
        calls.append(1)
        if len(calls) == 2:
            raise PermissionError(13, "locked")
        real(folder, recs)
    monkeypatch.setattr(obsrec, "save_index", save)
    r._file_away({"t": T0, "since": T0, "label": "x", "map_id": "x", "marks": [3.0], "inputs": [(1.0, 1)]},
                 str(tmp_path / "obs.mkv"))
    r._late_steps(force=True)
    (got,) = recindex.load_index(str(tmp_path))
    assert got.inputs and got.size == 100


@pytest.mark.parametrize("fps, ended", [(30.0, 40.0), (5.0, 11.0)])
def test_a_box_a_key_frame_before_the_start_makes_the_cut_exact(tmp_path, fps, ended):
    seen = []
    info = clipedit.Info(duration=120.0, width=320, height=180, fps=fps)
    clipedit.cut(str(tmp_path / "a.mp4"), 60.0, 70.0, str(tmp_path / "o.mp4"), "copy", "ffmpeg", info=info,
                 run=lambda a: (seen.append(a), (1, b""))[1], censor=[(0.0, 0.5, 0.2, 0.2, ended - 5, ended)])
    assert "copy" not in seen[0]                       # OBS allows 20 s between key frames, 250 frames without a value


def test_a_strip_that_waited_for_its_turn_starts_nothing_after_the_editor_closed(monkeypatch):
    asked, closed = [], [False]
    monkeypatch.setattr(clipedit, "frame_at", lambda *_a, **_k: asked.append(1))
    for _ in range(clipedit.THUMB_WORKERS):                                        # another editor has every slot
        clipedit._STRIP_SLOTS.acquire()
    info = clipedit.Info(duration=60.0, width=320, height=180, fps=30.0)
    t = threading.Thread(target=lambda: list(clipedit.thumb_strip("a.mp4", [1.0, 2.0, 3.0], info=info, ffmpeg="ffmpeg",
                                                                  stop=lambda: closed[0])))
    t.start()
    closed[0] = True
    for _ in range(clipedit.THUMB_WORKERS):
        clipedit._STRIP_SLOTS.release()
    t.join(20)
    assert not t.is_alive() and not asked


def test_the_error_output_of_ffmpeg_is_closed_by_the_thread_that_reads_it(monkeypatch):
    """Closed by the other one in the middle of a read, Python ended with an access violation."""
    import io
    closed, done = [], threading.Event()

    class Err(io.BytesIO):
        def close(self):
            if not self.closed:
                closed.append(threading.current_thread().name)
                super().close()
                done.set()
    proc = types.SimpleNamespace(stdout=io.BytesIO(b""), stderr=Err(b"pts_time:1.0\n"), kill=lambda: None,
                                 wait=lambda timeout=None: 0)
    monkeypatch.setattr(clipedit.subprocess, "Popen", lambda *_a, **_k: proc)
    assert list(clipedit._key_run("a.mp4", 0, None, 4, 4, "ffmpeg", lambda: False)) == []
    assert done.wait(10) and closed == ["clip-keys-time"]


# ---------------------------------------------------------------- upload
def test_google_saying_used_up_ends_the_day():
    q = yt.Quota()
    assert q.allows(T0, 0)
    q.exhaust(T0)
    assert not q.allows(T0, 0) and not yt.Quota.from_dict(dataclasses.asdict(q)).allows(T0, 0)
    assert q.allows(T0 + 2 * 86400, 0)


def test_only_a_clip_of_todays_folder_counts_as_one(tmp_path):
    from fogscout.app_youtube import YouTubeUpload
    new = tmp_path / "new"
    app = types.SimpleNamespace(recorder=types.SimpleNamespace(folder=lambda: str(new)))
    app._in_clips = lambda p: YouTubeUpload._in_clips(app, p)
    assert not app._in_clips(str(tmp_path / "old" / obsrec.CLIPS_DIR / "a.mp4"))
    assert app._in_clips(str(new / obsrec.CLIPS_DIR / "a.mp4"))


# ---------------------------------------------------------------- start, takeover, discord
def test_deep_settings_do_not_stop_the_setup_of_the_tasks(tmp_path):
    from fogscout import __main__ as main
    (tmp_path / "settings.json").write_text("[" * 200_000, encoding="utf-8")
    assert main._autostart_wanted(str(tmp_path)) is True


def test_the_second_takeover_keeps_the_rounds_of_both(tmp_path):
    src, dst = tmp_path / "a", tmp_path / "b"
    src.mkdir()
    dst.mkdir()
    (src / "rounds.jsonl").write_text('{"t": 1.0, "map": "old"}\n{"t": 2.0, "map": "x"}\n', encoding="utf-8")
    (dst / "rounds.jsonl").write_text('{"t": 2.0, "map": "own"}\n{"t": 3.0, "map": "new"}\n', encoding="utf-8")
    assert "rounds.jsonl" not in takeover.copy(str(src), str(dst))                 # no broken try: as before
    takeover.broken_off(str(dst))
    assert "rounds.jsonl" in takeover.copy(str(src), str(dst))
    got = [json.loads(x)["map"] for x in (dst / "rounds.jsonl").read_text(encoding="utf-8").splitlines()]
    assert got == ["old", "own", "new"]


def test_a_deep_answer_of_the_pipe_is_a_bad_one():
    body = b"[" * 200_000
    ipc = discordrpc.Ipc.__new__(discordrpc.Ipc)
    parts = [__import__("struct").pack("<ii", 1, len(body)), body]
    ipc._read = lambda _n: parts.pop(0)
    with pytest.raises(discordrpc.IpcError):
        ipc.recv()


def test_a_project_waiting_in_a_temp_file_is_written(monkeypatch):
    """The whole way through _write: the content the disk "already holds" – but only as a temp file."""
    wrote = []
    monkeypatch.setattr(projectsave, "write_guarded", lambda *a, **k: (wrote.append(k["pending_tmp"]),
                                                                       types.SimpleNamespace(kind="ok"))[1])
    slot = types.SimpleNamespace(status="saved", has_file=True, disk_content_hash="A", baseline_hash="", disk_view=None,
                                 pending_tmp="t", session_backup_done=True, last_laufend=0.0, path="p", base_hash="b",
                                 disk_meta={}, written_seq=0, disk_seq=0, cv=threading.Condition())
    job = types.SimpleNamespace(content_hash="A", view_event=False, view=None, source={}, seq=2)
    reg = types.SimpleNamespace(clock=lambda: 0.0, key=b"", writer="w", _data=lambda *_a: b"", _hook=None, _wait=None,
                                _settle=lambda *_a: None, _clean_local=lambda _s: 0)
    projectsave.Registry._write(reg, slot, job)
    assert wrote == ["t"]


# ---------------------------------------------------------------- window, statistics
def test_the_ok_belongs_to_what_stood_there_when_it_was_clicked():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.app_qt import QtShell
    app = types.SimpleNamespace(done=[], events=__import__("queue").Queue())
    app.qt = types.SimpleNamespace(_question=("saved", "ok", False), show_question=lambda _q: None)
    app._qt_refresh = lambda **_k: None
    app._qt_answer = lambda *a: QtShell._qt_answer(app, *a)
    QtShell._qt_put_question(app, ("saved", "ok", None, None, False))
    QtShell._qt_post(app, "answer", True)                                          # clicked …
    QtShell._qt_put_question(app, ("install", "?", lambda: app.done.append(1), None, False))
    app.qt._question = ("install", "?", True)                                      # … and drawn before it is handled
    _ui, action, arg = app.events.get_nowait()
    QtShell._qt_event(app, action, arg)
    assert not app.done and app._qt_question[0] == "install"


def test_a_history_locked_at_the_start_does_not_end_it():
    from fogscout.app_stats import StatsTab
    tries = []

    def join(snap=None, strict=True):
        tries.append(strict)
        if strict:
            raise PermissionError(13, "locked")
        return "empty"
    app = types.SimpleNamespace(_joined_key=lambda: 1, catalog=None, _official_join=join, _report_once=lambda *_a: None)
    assert StatsTab._joined(app) == "empty" and StatsTab._joined(app) == "empty"
    assert tries == [True, False] * 2                                              # asked again, nothing kept


def test_lost_rounds_of_a_locked_history_are_not_none(tmp_path):
    (tmp_path / "rounds.jsonl").mkdir()                                            # cannot be opened as a file
    assert history.load_lost_rounds(str(tmp_path / "rounds.jsonl")) == []
    with pytest.raises(OSError):
        history.load_lost_rounds(str(tmp_path / "rounds.jsonl"), strict=True)


def test_an_archive_left_over_can_still_be_cleared(tmp_path):
    from fogscout.app_stats import StatsTab
    (tmp_path / history.ARCHIVE).write_text("{}\n", encoding="utf-8")
    said, asked = [], []
    app = types.SimpleNamespace(data_dir=str(tmp_path), _hist_path=lambda: str(tmp_path / history.FILE),
                                _inform=lambda *a: said.append(a), _ask=lambda *a, **k: asked.append(a), _stats_clear=None)
    StatsTab._stats_clear(app)
    assert asked and not said


@pytest.mark.parametrize("name, ok", [("Hex: Ruin", True), ("Scourge Hook: Pain Resonance", True), ("C: x", False),
                                      ("C:x", False), ("host:80", False)])
def test_perks_with_a_colon_reach_the_summary(name, ok):
    assert bool(statsclaude._LABEL.fullmatch(name)) is ok


def test_a_broken_gap_line_is_kept_aside(tmp_path):
    p = tmp_path / "official.jsonl"
    bad = '{"gap": true, "from": "x", "to": 5}'
    p.write_text(bad + "\n", encoding="utf-8")
    official._rescue_unreadable(str(p))
    assert bad in (tmp_path / ("official.jsonl" + history.REJECTED)).read_text(encoding="utf-8")


def test_a_restore_counts_what_it_added(tmp_path, monkeypatch):
    src, dst = tmp_path / "a", tmp_path / "b"
    src.mkdir()
    dst.mkdir()
    r = history.Round(t=T0, map_id="coal", map="Coal Tower", seconds=600, region="eu", source="auto")
    history._rewrite(str(src / history.FILE), [r], [])
    backups.archive(str(src), str(tmp_path / "x.zip"), {})
    (dst / history.FILE).write_text("", encoding="utf-8")
    real = backups._plan

    def plan(*a):
        out = real(*a)
        history._rewrite(str(dst / history.FILE), [r], [])                         # came in since the plan was made
        return out
    monkeypatch.setattr(backups, "_plan", plan)
    assert backups.restore(str(dst), str(tmp_path / "x.zip"))["rounds"] == 0


# ---------------------------------------------------------------- detection, overlay
def test_odd_own_names_in_the_settings_do_not_stop_the_start():
    got = config._load({"settings_version": config.SETTINGS_VERSION,
                        "user_aliases": {"coal-tower": None, "x": ["A NAME", 5], "y": "text"}})
    assert got["user_aliases"] == {"x": ["A NAME"]}


def test_an_own_name_beyond_the_limits_is_refused():
    mid = list(catalog.Catalog(ROOT).maps)[0]
    full = catalog.Catalog(ROOT, aliases={mid: [f"SOME NAME {i}" for i in range(catalog.MAX_ALIASES)]})
    assert full.alias_problem("ANOTHER NAME", mid) and full.alias_problem("Q" * (catalog.MAX_ALIAS + 1), mid)
    assert catalog.Catalog(ROOT).alias_problem("ANOTHER NAME", mid) is None


def test_a_look_from_before_the_switch_is_not_noted():
    r = inputs.Reader(poll=None)
    r._hwnd = 1
    r.keep(False)

    def poll(_h):
        r.keep(True)                                                               # ticked while the look ran
        return inputs.InputState(keys=frozenset({"w"}))
    r._poll = poll
    r.look()
    assert r.take_log() == []


@pytest.mark.parametrize("gw, w", [(3440, 401), (2560, 333), (1920, 250)])
def test_an_arrow_key_moves_by_its_pixel(gw, w):
    for x in range(0, gw - w + 1, 7):
        share = round(x / (gw - w), 4)
        assert layout.preview_place(gw, 1440, "custom", share, 0.0, 10, False, w, 100)[0] == x


def test_the_hooks_stay_after_the_map_was_corrected():
    from fogscout import timers
    from fogscout.app_timers import TimersCard
    app = types.SimpleNamespace(_hook_seen=(1, (1, 0, 0, 0), ("ok",) * 4), _hook_seen_t=T0, _hist={"t": T0}, _watch_gen=2)
    assert TimersCard._hook_row(app) == timers.hook_row((1, 0, 0, 0), ("ok",) * 4)
    app._hist = {"t": T0 + 900}
    assert TimersCard._hook_row(app) == timers.hook_row()


@pytest.mark.skipif(sys.platform != "win32", reason="the layered window is Windows only")
def test_a_picture_windows_refused_is_pushed_again(monkeypatch):
    from fogscout import overlay_win32 as ow
    ov = ow.Win32Overlay.__new__(ow.Win32Overlay)
    answers, pushed = ["error 8", 0], []
    monkeypatch.setattr(ow, "_surface", lambda _s: types.SimpleNamespace(push=lambda *a: (pushed.append(a), answers.pop(0))[1]))
    ov._prepared, ov._frame_i, ov._moving, ov._editing, ov._pos, ov._hwnd = [(b"", 1, 1, 0)], 0, False, False, (0, 0), 0
    ov.opacity = ov.fade = 1.0
    ov._shown, ov._key = True, "k"
    ov.show_at(5, 5)
    assert ov._pushed_key is None
    ov.show_at(5, 5)
    assert len(pushed) == 2 and ov._pushed_key == "k"
