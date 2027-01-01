"""1.18.1: the big editor with the saving core (editorproject + projectsave): autosave, the view, no save during a
drag, close/reopen while a write is slow, the hand-over from the compact editor (F1), old projects only on a click,
ambiguous and deleted project files, Autosave off. Offscreen; skipped without imageio-ffmpeg. Waiting is pumping
until a condition holds – never a time limit on the work (the pump's own limit only ends a hung test)."""
import json
import os
import subprocess
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import obsrec, project, projectsave  # noqa: E402

FF = obsrec.ffmpeg_exe()
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")


@pytest.fixture(scope="module")
def clip(tmp_path_factory):
    path = str(tmp_path_factory.mktemp("edproj") / "2026-10-30 22-10 Badham – Trapper.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi",
                    "-i", "testsrc=duration=12:size=320x180:rate=30", "-c:v", "libx264", "-preset", "veryfast",
                    "-g", "30", "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    return path


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def reg(tmp_path):
    r = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    yield r
    r.wait_idle(10)
    r.stop()


def _pump(app, until=lambda: False, seconds=60):
    deadline = time.time() + seconds
    while time.time() < deadline and not until():
        app.processEvents()
        time.sleep(0.01)
    return until()


def _window(app, clip, tmp_path, reg, size=(1400, 860), **kw):
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False, registry=reg, **kw)
    win.resize(*size)
    win.show()
    assert _pump(app, lambda: win.preview._img is not None and (win.loading is None or win.loading.finished)
                 and win._pstate != "loading")
    return win


def _folder(tmp_path):
    return str(tmp_path / "Clips" / project.PROJECT_DIR)


def _files(tmp_path):
    try:
        return sorted(n for n in os.listdir(_folder(tmp_path)) if n.endswith(project.EXT))
    except OSError:
        return []


def _read(path):
    with open(path, "rb") as fh:
        return fh.read()


def _idle(app, win):
    """The window's newest state is on disk (or nothing was due) and the hash is known."""
    slot = win._slot
    return _pump(app, lambda: slot is not None and not win._pdirty and slot.pending is None and slot.in_flight is None
                 and slot.written_seq >= slot.latest_seq and (win._rec or {}).get("sha256"))


def _cut(win, at=3.0):
    win.goto(at)
    win.split_at_playhead()


def _close(app, win):
    win.close()
    _pump(app, lambda: False, 0.05)


def test_a_change_is_saved_by_itself_and_only_looking_writes_nothing(qapp, clip, tmp_path, reg):
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _idle(qapp, win)
        win.goto(5.0)                                                     # looking around is no change
        win._safety_net()
        win._save_due()
        assert reg.wait_idle(30) and _files(tmp_path) == []
        assert win.save_status.text() == "Neues Projekt"
        _cut(win)
        assert win._pdirty and win._save_timer.isActive()                # 1.5 s after the last change
        assert _pump(qapp, lambda: len(_files(tmp_path)) == 1) and _idle(qapp, win)
        data = json.loads(_read(os.path.join(_folder(tmp_path), _files(tmp_path)[0])))
        assert data["version"] == project.CURRENT and len(data["parts"]) == 2
        assert data["source"]["sha256"] == win._rec["sha256"] and data["source"]["size"] == os.path.getsize(clip)
        assert _pump(qapp, lambda: win.save_status.text().startswith("✓"))
        n = len(win._slot.written)
        for t in (1.0, 2.0, 7.0):                                        # seeks: no write
            win.goto(t)
            win._safety_net()
        assert reg.wait_idle(30) and len(win._slot.written) == n
    finally:
        _close(qapp, win)


def test_the_view_is_saved_on_close_and_comes_back(qapp, clip, tmp_path, reg):
    win = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win)
        win.timeline.zoom(4.0)
        win.goto(6.5)
        view = win._view()
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    saved = json.loads(_read(path))["view"]
    assert saved["pos"] == pytest.approx(6.5, abs=0.05) and saved["span"] == pytest.approx(view["span"], rel=0.01)
    again = _window(qapp, clip, tmp_path, reg, size=(1100, 860))    # another width: the same stretch in seconds
    try:
        assert _pump(qapp, lambda: again._project_loaded)
        assert again.pos == pytest.approx(6.5, abs=0.05) and not again.timeline.auto_fit
        span = again.timeline._track_width() / again.timeline.scale
        assert span == pytest.approx(view["span"], rel=0.05)
    finally:
        _close(qapp, again)


def test_nothing_is_saved_during_a_drag_and_once_after_it(qapp, clip, tmp_path, reg):
    win = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win)
        before = win._slot.latest_seq
        dragging = [True]
        win.preview.gesture_active = lambda: dragging[0]
        _cut(win, 6.0)                                                  # a change made while a drag is under way
        win._save_due()
        win._safety_net()
        win._submit(view_event=True)
        assert win._slot.latest_seq == before and win._save_after_gesture
        win._status_tick()
        assert win.save_status.text().startswith("●")                  # „Änderungen“ while the drag lasts
        dragging[0] = False                                             # released: one job
        win._save_due()
        assert win._slot.latest_seq == before + 1 and _idle(qapp, win)
    finally:
        _close(qapp, win)


def test_closing_while_the_writer_hangs_and_opening_again_keeps_the_newer_state(qapp, clip, tmp_path):
    """Point 3 with real windows: W1 closes while its write is held, W2 opens at once – it starts from the slot's
    newest state, never from the older file; the file ends as W2 left it."""
    gate, reached = threading.Event(), threading.Event()
    reg = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    w1 = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(w1)
        w1.save_project()
        assert _idle(qapp, w1)

        def hook(slot, n):
            if n == 0 and not gate.is_set():
                reached.set()
                gate.wait(60)
        reg.hook = hook
        _cut(w1, 8.0)                                                   # three clips now
        w1.save_project()
        assert reached.wait(60)
    finally:
        _close(qapp, w1)
    w2 = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: w2._slot is not None and w2._project_loaded)
        assert len(w2.parts) == 3                                        # the newer state, not the file's two clips
        _cut(w2, 10.0)
        w2.save_project()
        gate.set()
        assert _idle(qapp, w2) and reg.wait_idle(30)
        data = json.loads(_read(os.path.join(_folder(tmp_path), _files(tmp_path)[0])))
        assert len(data["parts"]) == 4 and len(_files(tmp_path)) == 1
    finally:
        gate.set()
        _close(qapp, w2)
        reg.wait_idle(10)
        reg.stop()


def test_the_hand_over_asks_before_it_replaces_a_saved_project(qapp, clip, tmp_path, reg):
    """F1: the compact editor's range over a saved project with other clips – the bar asks, the file stays byte for
    byte until „Bereich übernehmen“, the old state is kept as a backup, Strg+Z brings it back."""
    win = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    before = _read(path)
    again = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: again._project_loaded)
        again.take_over(1.0, 5.0, 2.0)
        assert again.notice.key == "take_over" and len(again.parts) == 2
        assert reg.wait_idle(30) and _read(path) == before
        again.notice.choose("keep")
        assert len(again.parts) == 2 and _read(path) == before
        again.take_over(1.0, 5.0, 2.0)
        again.notice.choose("take")
        assert [(round(p.start, 1), round(p.end, 1)) for p in again.parts] == [(1.0, 5.0)]
        assert _idle(qapp, again)
        backups = os.listdir(projectsave.backup_folder(path))
        assert any("-vor-uebergabe-" in n for n in backups)
        again.undo()
        assert len(again.parts) == 2
    finally:
        _close(qapp, again)


def test_an_old_project_is_loaded_only_on_a_click_and_its_file_stays(qapp, clip, tmp_path, reg):
    from fogscout import annotate, clipedit, sequence
    old = project.project_path(str(tmp_path / "Clips"), clip)
    state = sequence.EditState([clipedit.Part(1.0, 4.0), clipedit.Part(6.0, 9.0)], None, "none",
                               [annotate.Shape("arrow", [(0.1, 0.1), (0.3, 0.3)])], 0.0, 0.0, [], False, "pixel")
    assert project.save(old, project.to_dict(state, clip, "Alt", {}))
    raw = _read(old)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert win.notice.key == "legacy" and len(win.parts) == 1        # not loaded by itself
        assert win.notice.isVisible()
        win._escape()                                                    # Esc never answers the bar
        assert win.notice.key == "legacy"
        win.notice.choose("load_legacy")
        assert len(win.parts) == 2 and len(win.preview.shapes) == 1 and win.name_edit.text() == "Alt"
        assert _pump(qapp, lambda: len(_files(tmp_path)) == 2) and _idle(qapp, win)
        new = [n for n in _files(tmp_path) if "--" in n]
        data = json.loads(_read(os.path.join(_folder(tmp_path), new[0])))
        assert data["source"]["migrated_from"] == os.path.basename(old) and data["source"]["verified"] == "user"
        assert _read(old) == raw                                         # the old file byte for byte
        assert "Zuordnung nicht geprüft" in win.save_status.text()
    finally:
        _close(qapp, win)


def _clips(tmp_path):
    return sorted(len(json.loads(_read(os.path.join(_folder(tmp_path), n)))["parts"]) for n in _files(tmp_path))


def _saved(qapp, clip, tmp_path, reg, *cuts, hashed=True):
    """A window that cut, saved and was closed."""
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert not hashed or _pump(qapp, lambda: win._rec.get("sha256"))      # without it it is not opened by itself
        for at in cuts:
            _cut(win, at)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)


@pytest.mark.parametrize("first", [False, True])
def test_a_save_that_ends_while_the_next_window_reads_is_shown(qapp, clip, tmp_path, monkeypatch, first):
    """Neither in memory any more nor in what was read: the window showed the state before and wrote it back. ``first`` =
    the project's first save, the folder was still empty when it was looked through."""
    from fogscout import qt_editor
    gate = threading.Event()
    reg = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)

    def then_saved(real):
        def call(*a):
            got = real(*a)
            if not first or threading.current_thread().name == "project-lookup":        # others look through the folder too
                gate.set()
                assert reg.wait_idle(30)
            return got
        return call
    w1 = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: (w1._rec or {}).get("sha256"))
        _cut(w1)
        if not first:
            w1.save_project()
            assert _idle(qapp, w1)
        reg.hook = lambda _slot, n: gate.wait(60) if n == 0 else None
        _cut(w1, 8.0)
        w1.goto(6.0)
        w1.save_project()
    finally:
        _close(qapp, w1)
    if first:
        monkeypatch.setattr(project, "scan", then_saved(project.scan))
    else:
        monkeypatch.setattr(qt_editor.EditorWindow, "_read_entry", then_saved(qt_editor.EditorWindow._read_entry))
    w2 = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: w2._slot is not None and w2._pstate == "bound")
        assert gate.is_set() and len(w2.parts) == 3 and w2.pos == pytest.approx(6.0, abs=0.01)
        _cut(w2, 10.0)
        w2.save_project()
        assert _idle(qapp, w2) and w2._slot.status == "saved" and _clips(tmp_path) == [4]
    finally:
        gate.set()
        _close(qapp, w2)
        reg.wait_idle(10)
        reg.stop()


@pytest.fixture
def unhashed(clip, tmp_path):
    """A copy of the recording whose hash stays unknown, as while a round is played."""
    import shutil

    from fogscout import filehash
    h = filehash.hasher()
    h.set_paused(True)
    h.set_paused = lambda on: None          # the tick of an App an earlier test left behind let it go on
    yield shutil.copy(clip, str(tmp_path / "runde.mkv"))
    del h.set_paused
    h.set_paused(False)


def test_begin_anew_leaves_the_project_that_was_found_alone(qapp, unhashed, tmp_path, reg):
    """It was open a moment ago and is still known by the recording."""
    _saved(qapp, unhashed, tmp_path, reg, 3.0, 8.0, hashed=False)
    name = _files(tmp_path)[0]
    old = _read(os.path.join(_folder(tmp_path), name))
    win = _window(qapp, unhashed, tmp_path, reg)
    try:
        assert win.notice.key == "verify"
        win.notice.choose("new")
        assert len(win.parts) == 1
        _cut(win, 5.0)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    assert _read(os.path.join(_folder(tmp_path), name)) == old and _clips(tmp_path) == [2, 3]


def test_nothing_is_exported_before_the_project_is_known(qapp, unhashed, tmp_path, reg, monkeypatch):
    _saved(qapp, unhashed, tmp_path, reg, 3.0, 8.0, hashed=False)
    win = _window(qapp, unhashed, tmp_path, reg)
    asked = []
    monkeypatch.setattr(win, "_unhidden", lambda *a: asked.append(a) or True)          # stands right before the work
    try:
        assert win.notice.key == "verify"
        win._inspector_refresh()
        assert not any(b.isEnabled() for b in (win.save_btn, win.export_btn, win.still_btn))
        win.export_for("set")
        win.save()
        win.save_still(1.0)
        assert asked == []
        win.notice.choose("load_unverified")
        assert all(b.isEnabled() for b in (win.save_btn, win.export_btn, win.still_btn))
        win.save_still(1.0)
        assert len(asked) == 1
    finally:
        win._closing_asked = True
        win.close()


def _open_early(qapp, clip, tmp_path, reg, until):
    """A window whose recording is there, its project not yet."""
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False, registry=reg)
    win.show()
    assert _pump(qapp, lambda: win.preview._img is not None and until())
    return win


def test_nothing_is_exported_while_the_project_is_looked_for(qapp, clip, tmp_path, reg, monkeypatch):
    from fogscout import qt_editor
    _saved(qapp, clip, tmp_path, reg, 3.0)
    gate, begun, asked, real = threading.Event(), threading.Event(), [], project.scan

    def scan(*a):
        if threading.current_thread().name == "project-lookup":
            begun.set()
            gate.wait(60)
        return real(*a)
    monkeypatch.setattr(project, "scan", scan)
    monkeypatch.setattr(qt_editor.EditorWindow, "_unhidden", lambda *a: asked.append(a) or True)
    win = _open_early(qapp, clip, tmp_path, reg, begun.is_set)
    buttons = win.save_btn, win.export_btn, win.still_btn
    try:
        win._refresh()
        assert win._pstate == "loading" and not any(b.isEnabled() for b in buttons)
        win.export_last()
        win.save()
        win.save_still(1.0)
        assert asked == []
        gate.set()
        assert _pump(qapp, lambda: win._pstate == "bound")
        assert len(win.parts) == 2 and all(b.isEnabled() for b in buttons)
    finally:
        gate.set()
        _close(qapp, win)


@pytest.mark.parametrize("broken", ["a field", "all of it", "the search"])
def test_the_window_can_be_used_whatever_is_wrong_with_the_project(qapp, clip, tmp_path, reg, monkeypatch, broken):
    from fogscout import qt_editor
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    if broken == "a field":
        data = json.loads(_read(path))
        data["encoding"] = {"codec": "h264", "height": float("inf")}
        if "extra" in data:
            data["extra"]["encoding"] = data["encoding"]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh)
    elif broken == "all of it":
        real, first = qt_editor.EditorWindow._apply, []

        def apply(self, state):
            if not first:
                first.append(1)
                self.parts = []
                raise RuntimeError("made up")
            real(self, state)
        monkeypatch.setattr(qt_editor.EditorWindow, "_apply", apply)
    else:
        def scan(*_a):
            raise RuntimeError("made up")
        monkeypatch.setattr(project, "scan", scan)
    held = _read(path)
    reg.slots.clear()                                                     # the program was started anew
    win = _open_early(qapp, clip, tmp_path, reg, lambda: True)
    try:
        assert _pump(qapp, lambda: win._pstate != "loading", 15)
        assert win._pstate == "bound" and win.parts and win.history is not None
        assert all(b.isEnabled() for b in (win.save_btn, win.export_btn, win.still_btn))
        if broken == "a field":
            assert len(win.parts) == 2 and win._encoding.height == 0      # the rest of it is there
        else:
            assert len(win.parts) == 1 and win.notice.key == "broken" and _read(path) == held
    finally:
        _close(qapp, win)


def test_the_project_that_was_loaded_is_the_one_written(qapp, unhashed, tmp_path, reg):
    """Two of one recording: loaded unchecked is the one that was not open a moment ago – and written anew is neither."""
    _saved(qapp, unhashed, tmp_path, reg, 3.0, 8.0, hashed=False)
    name = _files(tmp_path)[0]
    old = _read(os.path.join(_folder(tmp_path), name))
    closed = reg.slots[0]
    data = json.loads(old)
    data["id"], data["parts"] = project.new_id(), [[0.0, 6.0, 1.0]]
    with open(os.path.join(_folder(tmp_path), "0" + project.EXT), "w", encoding="utf-8") as fh:      # the first in the folder
        json.dump(data, fh)
    win = _window(qapp, unhashed, tmp_path, reg)
    try:
        assert win.notice.key == "verify"
        win.notice.choose("load_unverified")
        win.notice.choose("pick:0")                                           # which of the two is for the user to say
        assert len(win.parts) == 1 and win._slot.pid == data["id"]
        _cut(win)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0)
        assert _read(os.path.join(_folder(tmp_path), name)) == old and _clips(tmp_path) == [2, 3]
        reg.slots[:] = [closed] + [s for s in reg.slots if s is not closed]
        closed.retry_at = reg.clock() + 600                                   # it stays: a write is due once more
        closed.keys.add("hash")                                               # known in the closed window, here since a moment
        win._rec["sha256"] = "hash"
        win._detach(None)
        assert win._slot is not closed and win._slot.pid is None
        win._rec["sha256"] = closed.retry_at = None
    finally:
        _close(qapp, win)


def test_begin_anew_beside_an_open_window_saves_nothing(qapp, unhashed, tmp_path, reg):
    """As before: only what closed windows left is let go."""
    w1 = _window(qapp, unhashed, tmp_path, reg)
    try:
        _cut(w1)
        w1.save_project()
        assert _pump(qapp, lambda: w1._slot.written_seq >= w1._slot.latest_seq > 0)
        w2 = _window(qapp, unhashed, tmp_path, reg)
        try:
            assert w2.notice.key == "verify"
            w2.notice.choose("new")
            assert w2.notice.key == "open_elsewhere" and w2._slot is None
        finally:
            _close(qapp, w2)
        assert w1._slot in reg.slots and w1._src_key() in w1._slot.keys and _clips(tmp_path) == [2]
    finally:
        _close(qapp, w1)


def test_a_file_written_after_the_folder_was_looked_through_is_saved_on(qapp, clip, tmp_path, reg, monkeypatch):
    """What was read counts, not what the look through the folder saw: the save was refused as another hand's change."""
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    real = project.scan

    def scan(folder):
        got = real(folder)
        if threading.current_thread().name == "project-lookup":
            data = json.loads(_read(path))
            data["parts"] = [[0.0, 3.0, 1.0], [3.0, 8.0, 1.0], [8.0, 11.0, 1.0]]
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh)
        return got
    monkeypatch.setattr(project, "scan", scan)
    reg.slots.clear()                                                         # nothing is left of the window before
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded) and len(win.parts) == 3
        _cut(win, 10.0)
        win.save_project()
        assert _idle(qapp, win) and win._slot.status == "saved" and _clips(tmp_path) == [4]
    finally:
        _close(qapp, win)


def test_a_file_that_cannot_be_read_just_now_is_still_the_closed_windows(qapp, clip, tmp_path, monkeypatch):
    """A write puts the file aside for a moment: what is found then goes on with the state that is being written."""
    from fogscout import qt_editor
    gate, reached = threading.Event(), threading.Event()
    reg = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    _saved(qapp, clip, tmp_path, reg, 3.0)

    def hook(_slot, n):
        if n == 0:
            reached.set()
            gate.wait(60)
    w1 = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: w1._project_loaded)
        reg.hook = hook
        _cut(w1, 8.0)
        w1.save_project()
        assert reached.wait(60)
    finally:
        _close(qapp, w1)
    monkeypatch.setattr(qt_editor.EditorWindow, "_read_entry", lambda *_a: (None, None))
    w2 = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: w2._slot is not None and w2._pstate == "bound")
        assert len(w2.parts) == 3
    finally:
        gate.set()
        _close(qapp, w2)
        reg.wait_idle(10)
        reg.stop()


def test_two_project_files_of_the_recording_open_none(qapp, clip, tmp_path, reg):
    win = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    first = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    data = json.loads(_read(first))
    data["id"] = project.new_id()
    data["parts"] = [[0.0, 2.0, 1.0]]
    with open(os.path.join(_folder(tmp_path), project.file_name2(clip, data["id"])), "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    again = _window(qapp, clip, tmp_path, reg)
    try:
        assert again.notice.key == "ambiguous" and len(again.parts) == 1 and not again._project_loaded
        assert "pick" in again.notice.buttons and again.notice.buttons["pick"].menu() is not None
        again.notice.choose("pick:1")
        assert again._project_loaded and len(again.parts) in (1, 2)
    finally:
        _close(qapp, again)


def test_a_deleted_project_file_is_never_made_again(qapp, clip, tmp_path, reg):
    win = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win)
        path = win._slot.path
        os.remove(path)                                                  # deleted outside Fog Scout
        _cut(win, 8.0)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.status == "missing" and win.notice.key == "missing")
        assert reg.wait_idle(30) and not os.path.exists(path)
        local = os.listdir(str(tmp_path / "local"))
        assert any(".fehlt." in n for n in local)
        assert _pump(qapp, lambda: "fehlt" in win.save_status.text())    # the line may follow the bar by one look
        win.notice.choose("ignore")                                      # „Nicht wiederherstellen“: no project now
        assert win._slot is not None and win._slot.pid is None and not os.path.exists(path)
    finally:
        _close(qapp, win)


def test_with_autosave_off_only_a_local_state_is_kept_and_closing_asks(qapp, clip, tmp_path, reg):
    win = _window(qapp, clip, tmp_path, reg, autosave=False)
    try:
        assert _idle(qapp, win)
        _cut(win)
        win._save_due()
        assert reg.wait_idle(30) and _files(tmp_path) == []
        assert any(".wiederherstellung." in n for n in os.listdir(str(tmp_path / "local")))
        assert win.save_status.text().startswith("Autosave aus")
        win.close()
        assert win.isVisible() and win.notice.key == "close"             # asked, not closed
        assert list(win.notice.buttons) == ["save_close", "close_anyway", "ignore"]
        win.notice.choose("ignore")
        assert win.isVisible()
        win.save_project()                                               # Strg+S writes the project
        assert _idle(qapp, win) and len(_files(tmp_path)) == 1
        win.close()
        assert not win.isVisible() or win._closed
    finally:
        if win.isVisible():
            win._closing_asked = True
            _close(qapp, win)


# ---- the App: quitting in two phases, the update, the setting (C5)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@pytest.fixture
def app_root(tmp_path, monkeypatch):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("USERPROFILE", str(tmp_path / "home"))
    return tmp_path


def _held(monkeypatch):
    """The program's registry with its writer and its rescue copies held until ``gate`` is set."""
    gate = threading.Event()
    reg = projectsave.registry()
    reg.hook = lambda slot, n: gate.wait(60) if n == 0 else None
    real = projectsave.Registry.rescue_now

    def slow(self, *a, **k):
        gate.wait(60)
        return real(self, *a, **k)
    monkeypatch.setattr(projectsave.Registry, "rescue_now", slow)
    return gate, reg


def _app_editor(app, clip, tmp_path):
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False)
    win.resize(1400, 860)
    win.show()
    assert _pump(app.root.qapp, lambda: win.preview._img is not None and win._pstate != "loading")
    app._clip_windows.append(win)
    return win


def test_quitting_waits_until_the_editor_states_are_safe_and_never_ends_with_one_unsaved(app_root, clip, tmp_path,
                                                                                         monkeypatch):
    from fogscout import app as app_mod
    from fogscout.app import App
    timers = []
    real_timer = threading.Timer
    monkeypatch.setattr(app_mod.threading, "Timer", lambda *a, **k: timers.append(a) or real_timer(3600, lambda: None))
    gate, reg = _held(monkeypatch)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    app.exit_watchdog = True
    win = None
    try:
        qapp = app.root.qapp
        win = _app_editor(app, clip, tmp_path)
        _cut(win)
        app.quit()
        assert not app._quitting and timers == []                     # phase 1: no watchdog, no os._exit yet
        assert reg.unsecured() and win._closing_asked
        from fogscout import app_recordings
        app._secure_since = time.monotonic() - app_recordings.SECURE_ASK_S - 1     # as if it hung for long
        assert _pump(qapp, lambda: app.qt.message.isVisible(), 10)
        assert app._qt_question[0] == "Editor-Projekte nicht gesichert" and not app._quitting
        app.qt.message.cancel.click()                                 # Cancel: the program runs on
        assert _pump(qapp, lambda: app._qt_question is None) and not app._quitting
        assert not app.qt.message.isVisible()
        assert not win._closing_asked                                 # closing the editor asks again (1.57.173)
        gate.set()                                                    # the disk is back
        app.quit()                                                    # quitting again: secured, then it ends
        assert _pump(qapp, lambda: app._quitting) and len(timers) == 1
        assert not reg.unsecured()
    finally:
        gate.set()
        if win is not None and not app._quitting:
            win._closing_asked = True
            win.close()
        app.quit()


def test_going_on_without_saving_is_the_users_choice(app_root, clip, tmp_path, monkeypatch):
    from fogscout import app_recordings
    from fogscout.app import App
    gate, reg = _held(monkeypatch)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    try:
        qapp = app.root.qapp
        win = _app_editor(app, clip, tmp_path)
        _cut(win)
        app.quit()
        app._secure_since = time.monotonic() - app_recordings.SECURE_ASK_S - 1
        assert _pump(qapp, lambda: app.qt.message.isVisible(), 10)
        app.qt.message.ok.click()                                     # OK: end without those states
        assert _pump(qapp, lambda: app._quitting) and not app.qt.message.isVisible()
    finally:
        gate.set()
        app.quit()


def test_an_update_waits_for_the_editor_states(app_root, clip, tmp_path, monkeypatch):
    from fogscout import restart
    from fogscout.app import App
    spawned = []
    monkeypatch.setattr(restart, "spawn_helper", lambda root: spawned.append(root) or False)
    gate, reg = _held(monkeypatch)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    win = None
    try:
        qapp = app.root.qapp
        win = _app_editor(app, clip, tmp_path)
        _cut(win)
        app.apply_update()
        assert spawned == [] and "Update wartet" in app.upd_status.get()
        gate.set()
        assert _pump(qapp, lambda: spawned == [str(app_root)])         # secured: the update goes on by itself
    finally:
        gate.set()
        if win is not None:
            win._closing_asked = True
            win.close()
        app.quit()


def test_the_autosave_setting_reaches_the_open_editors(app_root, clip, tmp_path):
    from fogscout.app import App
    app = App(str(app_root), simulate=str(app_root / "sim"))
    win = None
    try:
        win = _app_editor(app, clip, tmp_path)
        assert win._autosave
        app.editor_autosave_var.set(False)
        app._editor_autosave_changed()
        assert not win._autosave and app.settings.get("editor_autosave") is False
        assert win.save_status.text().startswith("Autosave aus")
        app.editor_autosave_var.set(True)
        app._editor_autosave_changed()
        assert win._autosave and app.settings.get("editor_autosave") is True
    finally:
        if win is not None:
            win.close()
        app.quit()


def test_the_library_reads_the_project_heads_in_a_thread(tmp_path, monkeypatch):
    """CR-011 (code review): every activation of the editor read every project file in the window's thread."""
    import threading
    from types import SimpleNamespace
    from fogscout import qt_editor
    threads, got, shown = [], [], []
    monkeypatch.setattr(qt_editor.project, "scan",
                        lambda folder: threads.append(threading.current_thread().name) or [])
    item = SimpleNamespace(path=str(tmp_path / "a.mkv"), project=None)
    done = threading.Event()
    s = SimpleNamespace(media=lambda: [item], clips_dir=str(tmp_path), path=str(tmp_path / "a.mkv"), _closed=False,
                        bridge=SimpleNamespace(library=SimpleNamespace(emit=lambda n: (got.append(n), done.set()))),
                        library=SimpleNamespace(set_items=lambda items, current=None: shown.append(list(items))))
    s._mark_library = lambda names: qt_editor.EditorWindow._mark_library(s, names)
    qt_editor.EditorWindow._fill_library(s)
    assert done.wait(10)
    assert threads == ["library-scan"] and got == [set()] and shown and item.project is False


def test_a_waiting_quit_is_dropped_with_its_test(app_root, clip, tmp_path, monkeypatch):
    """1.57.110 (CI): a quit that waits for an unsaved editor is remembered in DEFERRED and _secure_drop ends it –
    its timer then never quits the App later (tests/conftest.py drops every one after its test)."""
    from fogscout import app_recordings
    from fogscout.app import App
    gate, reg = _held(monkeypatch)
    app = App(str(app_root), simulate=str(app_root / "sim"))
    win = None
    try:
        qapp = app.root.qapp
        win = _app_editor(app, clip, tmp_path)
        _cut(win)
        app.quit()
        assert app in app_recordings.DEFERRED and app._secure_job is not None and not app._quitting
        app._secure_drop()
        assert app not in app_recordings.DEFERRED and app._secure_job is None and app._secure_then is None
        gate.set()
        _pump(qapp, lambda: False, 0.5)                               # secured now – but nothing quits by itself
        assert not app._quitting
    finally:
        gate.set()
        if win is not None and not app._quitting:
            win._closing_asked = True
            win.close()
        app.quit()


# ---- 1.57.173: states lost, brought back or kept too often (code review, each one reproduced)
def _local(tmp_path):
    return [n for n in os.listdir(str(tmp_path / "local")) if n.endswith(".json")]


def _again(tmp_path):
    """The program started anew: a registry of its own over the same local copies."""
    return projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)


def test_with_autosave_off_a_state_is_kept_locally_once(qapp, clip, tmp_path, reg, monkeypatch):
    """The safety net (every 5 s) made another copy of the same state each time. One per state; a copy that could not
    be written is tried again and holds up quitting (project_unsecured)."""
    win = _window(qapp, clip, tmp_path, reg, autosave=False)
    try:
        assert _idle(qapp, win)
        win._safety_net()                                                    # only opened: nothing to keep
        assert reg.wait_idle(20) and _local(tmp_path) == []
        _cut(win)
        for _i in range(5):
            win._safety_net()
            assert reg.wait_idle(20)
        assert len(_local(tmp_path)) == 1 and not win.project_unsecured()
        folder = reg.local_folder
        monkeypatch.setattr(reg, "local_folder", lambda: None)               # disk away
        _cut(win, 6.0)
        win._safety_net()
        assert reg.wait_idle(20) and win.project_unsecured()
        monkeypatch.setattr(reg, "local_folder", folder)
        win._safety_net()
        assert reg.wait_idle(20) and not win.project_unsecured() and len(_local(tmp_path)) == 2
    finally:
        win._closing_asked = True
        _close(qapp, win)


def test_an_older_local_copy_never_answers_for_a_newer_project_state(qapp, clip, tmp_path, reg, monkeypatch):
    """Autosave off: the local copies counted by themselves (3) and the project's first save got 1 – "secured" while it
    was still being written."""
    win = _window(qapp, clip, tmp_path, reg, autosave=False)
    gate = threading.Event()
    try:
        assert _idle(qapp, win)
        for at in (3.0, 5.0, 7.0):
            _cut(win, at)
            win._safety_net()
            assert reg.wait_idle(20)
        assert win._slot.rescued_seq >= 3 and not reg.unsecured()
        reg.hook = lambda slot, n: gate.wait(60)
        _cut(win, 9.0)
        win.save_project()
        assert reg.unsecured() == [win._slot]
    finally:
        gate.set()
        win._closing_asked = True
        _close(qapp, win)


def test_quitting_with_autosave_off_and_an_open_change_ends(qapp, clip, tmp_path, reg, monkeypatch):
    """Each attempt to quit handed the state over again, waited for that copy and began anew: Fog Scout never ended
    (72 attempts and 148 files in 8 s)."""
    from types import SimpleNamespace
    from PySide6.QtCore import QTimer
    from fogscout.app_recordings import RecordingsTab as Tab
    monkeypatch.setattr(projectsave, "_REGISTRY", [reg])
    win = _window(qapp, clip, tmp_path, reg, autosave=False)
    ended, tries = [], []

    class App:
        _editors_secure, _quit_phase1, _secure_poll = Tab._editors_secure, Tab._quit_phase1, Tab._secure_poll
        root = SimpleNamespace(after=lambda ms, f: QTimer.singleShot(ms, f) or 1, after_cancel=lambda j: None)

        def _editors(self):
            return [win]

        def _log(self, *a):
            pass

        def _secure_give_up(self):
            ended.append("asked")

        def quit(self):
            tries.append(1)
            if self._quit_phase1(self.quit):
                ended.append("quit")
    try:
        assert _idle(qapp, win)
        _cut(win)
        app = App()
        app.quit()
        assert _pump(qapp, lambda: ended, 30) and ended == ["quit"] and len(tries) <= 2
        assert len(_local(tmp_path)) == 1
    finally:
        win._closing_asked = True
        _close(qapp, win)


@pytest.mark.parametrize("autosave", [True, False])
def test_a_deleted_project_is_written_again_on_request(qapp, clip, tmp_path, reg, autosave):
    """"Projekt wiederherstellen" said "Gespeichert" and wrote nothing: the state had been handed over before."""
    win = _window(qapp, clip, tmp_path, reg, autosave=autosave)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win) and len(_files(tmp_path)) == 1
        os.remove(win._slot.path)
        _cut(win, 6.0)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.status == "missing") and reg.wait_idle(30)
        win._notice_choice("missing", "restore_file")
        assert _idle(qapp, win) and win._slot.status == "saved" and len(_files(tmp_path)) == 1
        assert len(win.parts) == 3
    finally:
        _close(qapp, win)
    again = _again(tmp_path)
    win = _window(qapp, clip, tmp_path, again)
    try:
        assert _pump(qapp, lambda: win._project_loaded) and len(win.parts) == 3
        assert win.notice.key != "local"                         # the copy from then is no news any more
    finally:
        _close(qapp, win)
        again.wait_idle(10)
        again.stop()


def test_a_first_save_that_failed_is_offered_at_the_next_start(qapp, clip, tmp_path, reg):
    """Its rescue copy bears the id of a project that has no file – nothing looked for it. Offered by its recording,
    and gone from the offers once there is a project."""
    win = _window(qapp, clip, tmp_path, reg)
    os.makedirs(str(tmp_path / "Clips"), exist_ok=True)
    with open(_folder(tmp_path), "w"):                           # a file where the project folder belongs
        pass
    _cut(win)
    win.save_project()
    assert _pump(qapp, lambda: win._slot.rescued_seq > 0)
    _close(qapp, win)
    reg.stop()
    os.remove(_folder(tmp_path))
    again = _again(tmp_path)
    win = _window(qapp, clip, tmp_path, again)
    try:
        assert _pump(qapp, lambda: win.notice.key == "local") and len(win.parts) == 1
        rec = dict(win._rec, qfp="something else")               # another recording of that name: not its state
        assert projectsave.local_of_recording(str(tmp_path / "local"), rec, clip) is None
        win.notice.choose("restore_local")
        assert len(win.parts) == 2
        win.save_project()
        assert _idle(qapp, win) and len(_files(tmp_path)) == 1
    finally:
        _close(qapp, win)
        again.wait_idle(10)
        again.stop()


def test_an_undone_change_does_not_come_back_from_its_rescue_copy(qapp, clip, tmp_path, reg, monkeypatch):
    """The project file was busy: the change went to a rescue copy. Undone, the file already held the state – and the
    copy, newer than the file, was taken over at the next opening."""
    from types import SimpleNamespace
    win = _window(qapp, clip, tmp_path, reg)
    try:
        _cut(win)
        win.save_project()
        assert _idle(qapp, win)
        real = projectsave.write_guarded
        monkeypatch.setattr(projectsave, "write_guarded",
                            lambda *a, **k: SimpleNamespace(kind="busy", tmp=None, error=None, backup=None))
        pos = win.pos
        _cut(win, 6.0)
        win._save_due()
        assert _pump(qapp, lambda: win._slot.rescued_seq > 0)
        assert any(".rettung." in n for n in _local(tmp_path))
        win.undo()
        win.goto(pos)
        monkeypatch.setattr(projectsave, "write_guarded", real)
        win._save_due()
        assert _idle(qapp, win) and len(win.parts) == 2
        assert not any(".rettung." in n for n in _local(tmp_path))
        # a copy still being written when the file was confirmed goes as well
        job = projectsave.Job(win._slot.written_seq, win._slot.latest.content, None, False, win._source())
        reg.rescue_now(win._slot, job, "rettung")
        assert not any(".rettung." in n for n in _local(tmp_path))
    finally:
        _close(qapp, win)


class _Held:
    """A registry whose write stops at ``step`` (0 = before it, 5 = the file is put aside) until ``go``."""

    def __init__(self, tmp_path, **kw):
        self.gate, self.reached, self.step = threading.Event(), threading.Event(), None
        self.reg = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None, hook=self._hook, **kw)

    def _hook(self, _slot, n):
        if n == self.step:
            self.reached.set()
            self.gate.wait(60)

    def go(self):
        self.gate.set()
        assert self.reg.wait_idle(30)

    def stop(self):
        self.gate.set()
        self.reg.wait_idle(10)
        self.reg.stop()


@pytest.fixture
def held(tmp_path):
    h = _Held(tmp_path)
    yield h
    h.stop()


def _other(path, clip, **source):
    """The project file ``path`` as another project of one clip: (bytes, id)."""
    data = json.loads(_read(path))
    data["id"], data["parts"] = project.new_id(), [[0.0, 6.0, 1.0]]
    data["source"].update(source)
    return json.dumps(data).encode("utf-8"), data["id"]


def _closing(qapp, clip, tmp_path, held, step, before=lambda: None):
    """A window with the saved project cuts once more (three clips) and is closed while that write stands at ``step``."""
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        before()
        held.step = step
        _cut(win, 8.0)
        win.save_project()
        assert held.reached.wait(60)
    finally:
        _close(qapp, win)


@pytest.mark.parametrize("other", ["id and recording", "recording", "id"])
def test_a_file_that_became_another_project_is_neither_loaded_nor_written(qapp, clip, tmp_path, reg, monkeypatch, other):
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    foreign, _pid = _other(path, clip, **({} if other == "id" else {"sha256": "ab" * 32, "qfp": "other", "size": 77,
                                                                    "file": "other.mkv"}))
    if other == "recording":
        data = json.loads(foreign)
        data["id"] = json.loads(_read(path))["id"]
        foreign = json.dumps(data).encode("utf-8")
    real = project.scan

    def scan(folder):
        got = real(folder)
        if threading.current_thread().name == "project-lookup":
            with open(path, "wb") as fh:
                fh.write(foreign)
        return got
    monkeypatch.setattr(project, "scan", scan)
    reg.slots.clear()
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound")
        assert win.notice.key == "replaced" and not win._project_loaded
        _cut(win, 5.0)
        win.save_project()
        assert _idle(qapp, win) and win._slot.path != path
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30) and _read(path) == foreign and len(_files(tmp_path)) == 2


@pytest.mark.parametrize("done", [False, True])
def test_a_project_put_aside_by_its_save_is_not_passed_over(qapp, clip, tmp_path, held, monkeypatch, done):
    """Two of one recording, the look through the folder sees one. ``done`` = the save ends right after the look."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    pid = json.loads(_read(path))["id"]
    raw, _id = _other(path, clip)
    second = os.path.join(_folder(tmp_path), "0" + project.EXT)

    def add():
        with open(second, "wb") as fh:
            fh.write(raw)
    _closing(qapp, clip, tmp_path, held, 5, add)
    assert not os.path.exists(path)
    if done:
        real = project.scan

        def scan(folder):
            got = real(folder)
            if threading.current_thread().name == "project-lookup":
                held.go()
            return got
        monkeypatch.setattr(project, "scan", scan)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound")
        assert win.notice.key == "ambiguous" and len(win.parts) == 1 and win._slot.pid is None
        win.notice.choose("pick:1")
        assert win._slot.pid == pid and win._slot.path == path and len(win.parts) == 3
        held.go()
        _cut(win, 10.0)
        win.save_project()
        assert _idle(qapp, win) and win._slot.status == "saved"
    finally:
        _close(qapp, win)
    held.go()
    data = json.loads(_read(path))
    assert _read(second) == raw and data["id"] == pid and len(data["parts"]) == 4


@pytest.mark.parametrize("known", [True, False])
def test_an_old_state_never_goes_over_one_that_could_not_be_read(qapp, clip, tmp_path, held, monkeypatch, known):
    """The save ends after the file was read, the second read fails: the state the slot holds is shown – without one,
    nothing is written over the file."""
    from fogscout import qt_editor
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    _closing(qapp, clip, tmp_path, held, 0)
    slot = next(s for s in held.reg.slots if s.path == path)
    slot.retry_at = held.reg.clock() + 600                                    # it stays known
    real, reads = qt_editor.EditorWindow._read_entry, []

    def read(self, entry):
        reads.append(entry)
        if len(reads) > 1:
            return None, None
        got = real(self, entry)
        held.go()
        if not known:
            slot.latest = None
        return got
    monkeypatch.setattr(qt_editor.EditorWindow, "_read_entry", read)
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert len(reads) == 2 and win._slot is slot and len(win.parts) == (3 if known else 2)
        newest = _read(path)
        _cut(win, 10.0)
        win.save_project()
        assert _pump(qapp, lambda: slot.status == "conflict" or slot.written_seq >= slot.latest_seq)
        if known:
            assert slot.status == "saved" and _clips(tmp_path) == [4]
        else:
            assert slot.status == "conflict" and _read(path) == newest
        slot.retry_at = None
    finally:
        _close(qapp, win)


def _busy(*_a, **_k):
    from types import SimpleNamespace
    return SimpleNamespace(kind="busy", tmp=None, error=None, backup=None)


def test_a_rescue_copy_never_goes_over_a_newer_state_that_waits(qapp, clip, tmp_path, held, monkeypatch):
    """File 1, rescue copy 2, the write of 3 is running."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    real = projectsave.write_guarded
    win = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        monkeypatch.setattr(projectsave, "write_guarded", _busy)
        _cut(win, 6.0)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0 and win._slot.in_flight is None)
        monkeypatch.setattr(projectsave, "write_guarded", real)
        held.step = 0
        _cut(win, 9.0)
        win.save_project()
        assert held.reached.wait(60)
    finally:
        _close(qapp, win)
    again = _window(qapp, clip, tmp_path, held.reg)
    try:
        assert _pump(qapp, lambda: again._project_loaded and again._pstate == "bound")
        assert len(again.parts) == 4
    finally:
        _close(qapp, again)
    held.go()
    assert _clips(tmp_path) == [4]


def test_a_project_loaded_by_hand_gets_its_newer_rescue_copy(qapp, unhashed, tmp_path, reg, monkeypatch):
    """Quit while the file was busy: the last state is in the rescue copy only – the next save removes that."""
    _saved(qapp, unhashed, tmp_path, reg, 3.0, hashed=False)
    win = _window(qapp, unhashed, tmp_path, reg)
    try:
        win.notice.choose("load_unverified")
        with monkeypatch.context() as m:
            m.setattr(projectsave, "write_guarded", _busy)
            _cut(win, 8.0)
            win.save_project()
            assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0)
            reg.stop()                                                        # the program ends here
    finally:
        _close(qapp, win)
    assert _clips(tmp_path) == [2] and any(".rettung." in n for n in _local(tmp_path))
    later = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    again = _window(qapp, unhashed, tmp_path, later)
    try:
        assert again.notice.key == "verify"
        again.notice.choose("load_unverified")
        assert len(again.parts) == 3
    finally:
        _close(qapp, again)
        assert later.wait_idle(30)
        later.stop()
    assert _clips(tmp_path) == [3]


def test_a_state_from_memory_never_goes_over_a_newer_file(qapp, clip, tmp_path, reg, monkeypatch):
    """The closed window's slot holds the second save, the file has a third one by now; it is read once, then not."""
    from fogscout import qt_editor
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        slot = win._slot
        _cut(win, 5.0)
        win.save_project()
        assert _idle(qapp, win)
        slot.retry_at = reg.clock() + 600                                     # it stays known
    finally:
        _close(qapp, win)
    held = slot.latest
    assert slot.written_seq == slot.latest_seq == held.seq
    data = json.loads(_read(path))
    data["rev"]["seq"], data["parts"] = held.seq + 1, [[0.0, 2.0, 1.0], [2.0, 4.0, 1.0], [4.0, 6.0, 1.0], [6.0, 8.0, 1.0]]
    newest = json.dumps(data).encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(newest)
    real, reads = qt_editor.EditorWindow._read_entry, []

    def read(self, entry):
        reads.append(entry)
        return real(self, entry) if len(reads) == 1 else (None, None)
    monkeypatch.setattr(qt_editor.EditorWindow, "_read_entry", read)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert len(reads) == 2 and win._slot is slot and len(win.parts) == 4 and _read(path) == newest
        _cut(win, 1.0)
        win.save_project()
        assert _pump(qapp, lambda: slot.written_seq >= slot.latest_seq > held.seq + 1) and slot.status == "saved"
        assert _clips(tmp_path) == [5]
        slot.retry_at = None
    finally:
        _close(qapp, win)


def _changed_elsewhere(path, **rev):
    """Another program saved the project: one clip."""
    data = json.loads(_read(path))
    data["parts"] = [[0.0, 6.0, 1.0]]
    data["rev"].update(rev)
    raw = json.dumps(data).encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(raw)
    return raw


def _rescued(qapp, clip, tmp_path, monkeypatch, how):
    """A program that ended with its last state (three clips) in a rescue copy only, and the project file changed
    elsewhere: before that save (``conflict``; ``counted elsewhere``: by a PC whose numbers are far ahead; ``and
    back``: the file is as before by now) or after the
    program ended (``later``). ``no base``: the copy does not say what it
    was made from (written by 1.61.13) and the file is as it was. (file, its bytes)"""
    reg = _again(tmp_path)
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    before, clash = _read(path), how in ("conflict", "and back", "counted elsewhere")
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        with monkeypatch.context() as m:
            if how in ("conflict", "and back"):
                raw = _changed_elsewhere(path)
            elif how == "counted elsewhere":
                raw = _changed_elsewhere(path, seq=99, writer="another PC")
            else:
                m.setattr(projectsave, "write_guarded", _busy)
            _cut(win, 8.0)
            win.save_project()
            assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0)
            assert win._slot.status == ("conflict" if clash else "error")
            reg.stop()                                                        # the program ends here
    finally:
        _close(qapp, win)
    if how == "later":
        raw = _changed_elsewhere(path)
    elif how == "and back":
        raw = before
        with open(path, "wb") as fh:
            fh.write(raw)
    elif how == "no base":
        raw = _read(path)
        for n in _local(tmp_path):
            data = json.loads(_read(str(tmp_path / "local" / n)))
            data["local"].pop("base", None)
            text = json.dumps(data).encode("utf-8")
            with open(str(tmp_path / "local" / n), "wb") as fh:
                fh.write(text)
            with open(str(tmp_path / "local" / n) + projectsave.SIDECAR_EXT, "wb") as fh:
                fh.write(projectsave.sidecar_bytes(n, projectsave.sha(text), len(text), reg.writer, "rettung", reg.key))
    return path, raw


HOWS = pytest.mark.parametrize("how", ["conflict", "and back", "counted elsewhere", "later", "no base"])


@HOWS
def test_a_rescue_copy_of_another_state_of_the_file_is_offered(qapp, clip, tmp_path, monkeypatch, how):
    path, raw = _rescued(qapp, clip, tmp_path, monkeypatch, how)
    reg = _again(tmp_path)
    win = _window(qapp, clip, tmp_path, reg)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert len(win.parts) == len(json.loads(raw)["parts"]) and win.notice.key == "rescue"
        win._safety_net()
        win._save_due()
        assert reg.wait_idle(30) and _read(path) == raw                       # nothing by itself
        win.notice.choose("restore_rescue")
        assert len(win.parts) == 3
        assert _idle(qapp, win) and _clips(tmp_path) == [3]
        assert not any(".rettung." in n for n in _local(tmp_path))            # it is in the project now
    finally:
        _close(qapp, win)
        reg.wait_idle(10)
        reg.stop()


@HOWS
def test_a_rescue_copy_that_was_not_taken_stays(qapp, clip, tmp_path, monkeypatch, how):
    path, raw = _rescued(qapp, clip, tmp_path, monkeypatch, how)
    copies = sorted(n for n in _local(tmp_path) if ".rettung." in n)
    assert copies
    n = len(json.loads(raw)["parts"])
    for more, at in enumerate((1.0, 2.0), 1):                                  # two starts of the program, a save in each
        reg = _again(tmp_path)
        win = _window(qapp, clip, tmp_path, reg)
        try:
            assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
            assert (win.notice.key == "rescue") is (more == 1)
            if more == 1:
                win.notice.show_notice("other", "x", [("ok", "ok")])          # something else takes the bar
                win.notice.choose("ok")
                win._status_tick()
                assert win.notice.key == "rescue"
                win.notice.choose("ignore")
                win._status_tick()
                assert win.notice.key is None
            _cut(win, at)
            win.save_project()
            assert _idle(qapp, win) and _clips(tmp_path) == [n + more]
        finally:
            _close(qapp, win)
            assert reg.wait_idle(30)
            reg.stop()
        assert sorted(x for x in _local(tmp_path) if ".rettung." in x) == copies


def test_a_rescue_copy_nobody_answered_for_is_offered_again(qapp, clip, tmp_path, monkeypatch):
    """The playhead alone was written on closing – the file counted as the newer one from then on."""
    path, raw = _rescued(qapp, clip, tmp_path, monkeypatch, "conflict")
    for _start in range(2):
        reg = _again(tmp_path)
        win = _window(qapp, clip, tmp_path, reg)
        try:
            assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
            assert win.notice.key == "rescue"
            win.goto(5.0)
        finally:
            _close(qapp, win)
            assert reg.wait_idle(30)
            reg.stop()
        assert _read(path) == raw


def test_a_rescue_copy_of_the_save_the_file_holds_is_no_news(qapp, clip, tmp_path, held):
    """Quitting during a slow save: the state goes to a rescue copy as well, then the save ends."""
    _saved(qapp, clip, tmp_path, held.reg, 3.0)
    _closing(qapp, clip, tmp_path, held, 0)
    held.reg._clean_local = lambda _slot: 0                                   # the program is gone before it tidies up
    held.reg.secure_all()
    assert _pump(qapp, lambda: not held.reg.unsecured())
    held.go()
    assert _clips(tmp_path) == [3] and any(".rettung." in n for n in _local(tmp_path))
    later = _again(tmp_path)
    win = _window(qapp, clip, tmp_path, later)
    try:
        assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
        assert len(win.parts) == 3 and win.notice.key is None and not win._pdirty
    finally:
        _close(qapp, win)
        later.wait_idle(10)
        later.stop()


# ---- what the bar says of the project file, and its answers
def _said_of(qapp, clip, tmp_path, reg, how, autosave):
    """An open editor whose project file was changed (``conflict``) or removed (``missing``) elsewhere, after Strg+S."""
    _saved(qapp, clip, tmp_path, reg, 3.0)
    path = os.path.join(_folder(tmp_path), _files(tmp_path)[0])
    win = _window(qapp, clip, tmp_path, reg, autosave=autosave)
    assert _pump(qapp, lambda: win._project_loaded and win._pstate == "bound")
    if how == "conflict":
        _changed_elsewhere(path)
    else:
        os.remove(path)
    _cut(win, 8.0)
    win.save_project()
    assert _pump(qapp, lambda: win._slot.status == how and win.notice.key == how)
    return win, path


def _ticks(win, n=3):
    for _i in range(n):
        win._status_tick()


@pytest.mark.parametrize("autosave", [True, False])
def test_doing_nothing_about_a_project_changed_elsewhere_is_an_answer(qapp, clip, tmp_path, reg, autosave):
    win, _path = _said_of(qapp, clip, tmp_path, reg, "conflict", autosave)
    try:
        win.notice.buttons["nothing"].click()
        _ticks(win)
        assert win.notice.key is None and "ausserhalb geändert" in win.save_status.text()       # said there all the same
        _cut(win, 9.0)
        assert not autosave or _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq and not win._pdirty)
        assert reg.wait_idle(30)
        _ticks(win)
        assert win.notice.key is None                                    # Autosave does not ask again
        win._slot.status = "saved"                                       # settled …
        _ticks(win)
        win._slot.status = "conflict"                                    # … and changed elsewhere once more
        _ticks(win)
        assert win.notice.key == "conflict"
    finally:
        win._closing_asked = True
        _close(qapp, win)


@pytest.mark.parametrize("by", ["key", "button"])
@pytest.mark.parametrize("autosave", [True, False])
def test_saving_by_hand_offers_the_new_project_again(qapp, clip, tmp_path, reg, autosave, by):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    win, path = _said_of(qapp, clip, tmp_path, reg, "conflict", autosave)
    before = open(path, encoding="utf-8").read()
    try:
        win.notice.buttons["nothing"].click()
        _ticks(win)
        assert win.notice.key is None
        if by == "button":
            win.project_btn.click()
        else:
            QTest.keyClick(win, Qt.Key_S, Qt.ControlModifier)
        assert _pump(qapp, lambda: win.notice.key == "conflict")
        win.notice.buttons["nothing"].click()                            # an answer again …
        _ticks(win)
        assert win.notice.key is None
        win.save_project()                                               # … and asked for again
        _ticks(win)
        win.notice.buttons["as_new"].click()
        win.save_project()
        assert _pump(qapp, lambda: win._slot is not None and win._slot.status == "saved" and win._slot.has_file)
        assert len(_files(tmp_path)) == 2 and open(path, encoding="utf-8").read() == before     # the other one's stays as it is
    finally:
        win._closing_asked = True
        _close(qapp, win)


@pytest.mark.parametrize("answer", ["ignore", "close_anyway"])
@pytest.mark.parametrize("how", ["conflict", "missing"])
def test_the_question_about_closing_stays_until_it_is_answered(qapp, clip, tmp_path, reg, how, answer):
    win, _path = _said_of(qapp, clip, tmp_path, reg, how, False)
    try:
        win.close()
        _ticks(win)
        assert not win._closed and win.notice.key == "close" and "save_close" in win.notice.buttons
        win.notice.buttons[answer].click()
        assert win._closed == (answer == "close_anyway")
        if answer == "ignore":
            _ticks(win)
            assert win.notice.key == how                                 # nobody answered that one yet
    finally:
        if not win._closed:
            win._closing_asked = True
            _close(qapp, win)


def test_the_next_mark_passes_over_one_that_was_cut_out(qapp, clip, tmp_path, reg):
    """The playhead stayed before it, and every further click looked for the same one."""
    from fogscout import qt_editor
    from fogscout.clipedit import Part
    win = qt_editor.EditorWindow(clip, [2.0, 6.0, 10.0], str(tmp_path / "Clips"), sound=False, registry=reg)
    win.resize(1400, 860)
    win.show()
    try:
        assert _pump(qapp, lambda: win._pstate == "bound")

        def walk(*parts):
            win.parts = list(parts)
            win.timeline.set_parts(win.parts)
            win._commit()
            win.goto(0.0)
            out = []
            for _i in range(4):
                win.next_mark()
                out.append(win.pos)
            return out
        assert walk(Part(0.0, 12.0)) == pytest.approx([2.0, 6.0, 10.0, 2.0], abs=0.05)
        assert walk(Part(0.0, 5.0), Part(7.0, 12.0)) == pytest.approx([2.0, 8.0, 2.0, 8.0], abs=0.05)
        assert walk(Part(7.0, 12.0), Part(0.0, 5.0)) == pytest.approx([3.0, 7.0, 3.0, 7.0], abs=0.05)      # as they are played
        assert walk(Part(3.0, 5.0)) == [0.0] * 4 and "keinem Clip" in win.status.text()      # none is on it: its picture, as before
    finally:
        win._closing_asked = True
        _close(qapp, win)
