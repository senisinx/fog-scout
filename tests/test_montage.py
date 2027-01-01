"""1.22 (user: "Mehrere Aufnahmen" → Montage: Clips aus verschiedenen Runden hintereinander, eigene Liste
„Montagen“, Format wie die erste Aufnahme): parts of several recordings (Part.src), project format 6, the export
graph (each part fitted to the first recording's picture, silence for a recording without sound), a real export of
two different recordings, and the editor/app. Real ffmpeg / Qt parts are skipped without imageio-ffmpeg / PySide6."""
import json
import os
import subprocess
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import annotate, clipedit, obsrec, project, sequence  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

FF = obsrec.ffmpeg_exe()


def test_a_clip_keeps_its_recording_through_split_hold_and_move():
    parts = [Part(0, 4), Part(10, 14, src=1)]
    out, j = sequence.split(parts, 6.0)
    assert [p.src for p in out] == [0, 1, 1] and (out[1].end, out[2].start) == (12.0, 12.0)
    out, j = sequence.insert_hold(parts, 5.0, 2.0)
    assert out[j].src == 1 and out[j].hold == 2.0
    assert [p.src for p in sequence.move(parts, 1, 0)] == [1, 0]
    assert sequence.occurrences(parts, 2.0) == [2.0] and sequence.occurrences(parts, 12.0, source=1) == [6.0]
    assert sequence.occurrences(parts, 2.0, source=1) == []
    st = sequence.EditState(parts, sources=["a.mkv", "b.mkv"])
    assert st.copy().sources == ["a.mkv", "b.mkv"] and st.copy().sources is not st.sources


def test_format_6_keeps_the_montage_and_a_single_recording_keeps_its_hash():
    shape = annotate.Shape("arrow", [(0.1, 0.1), (0.3, 0.3)], t0=11.0, t1=13.0, src=1)
    st = sequence.EditState([Part(0, 4), Part(10, 14, src=1)], shapes=[shape], sources=["a.mkv", "b.mkv"])
    d = project.to_dict2(project.content_dict(st, {"name": "m"}), "a" * 32, {"kind": "montage"}, {}, None)
    assert d["version"] == project.CURRENT == 8 and d["sources"] == ["a.mkv", "b.mkv"]    # 1.41: format 8
    back = project.validate(json.loads(json.dumps(d)), 60.0, [], durations=[60.0, 12.0])[0]
    assert [(p.start, p.end, p.src) for p in back.parts] == [(0.0, 4.0, 0), (10.0, 12.0, 1)]   # held to its file
    assert back.shapes[0].src == 1 and back.shapes[0].t1 == 12.0 and back.sources == ["a.mkv", "b.mkv"]
    plain = sequence.EditState([Part(0, 4)])
    assert "sources" not in project.content_dict(plain)
    d["parts"].append([1, 2, 1.0, {"src": 7}])                        # a clip of no recording of the montage
    assert len(project.validate(d, 60.0, [], durations=[60.0, 12.0])[0].parts) == 2
    assert project.file_name_montage("Beste Runden: Nurse", "f" * 32).startswith("Beste Runden_ Nurse--ffffffffff")


def test_one_recording_gives_the_old_graph_and_a_montage_fits_each_part():
    info = clipedit.Info(60.0, 640, 272, 30.0, 1)
    one = clipedit.edit_graph(clipedit.Edit([Part(0, 2), Part(4, 6)]), info)[0]
    assert "pad=640:272" not in one and "anullsrc" not in one and "aresample" not in one
    assert [g[:3] for g in clipedit.source_inputs([Part(0, 2), Part(4, 6)])] == \
        [(0, a, b) for a, b, _m in clipedit.part_inputs([Part(0, 2), Part(4, 6)])]
    small = clipedit.Info(30.0, 320, 180, 25.0, 0)                  # another size and rate, no sound
    edit = clipedit.Edit([Part(0, 2), Part(3, 5, src=1), Part(4, 6)], sources=["a", "b"])
    g, _v, a, _enc = clipedit.edit_graph(edit, info, infos=[info, small])
    assert [(s, m) for s, _a, _b, m in clipedit.source_inputs(edit.parts)] == [(0, [0, 2]), (1, [1])]   # per file
    assert "[1:v]trim=end=2.000000[vt1];[vt1]scale=640:272:force_original_aspect_ratio=decrease" in g and "pad=640:272" in g
    assert "fps=30,format=yuv420p[vn1]" in g and "anullsrc=r=48000:cl=stereo,atrim=duration=2.000[a1]" in g
    assert "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[an0]" in g and a == "[aend]"
    shape_inputs = [(3, None, None, 0, 0, 1)]                       # drawn on the second recording only
    g = clipedit.edit_graph(edit, info, shape_inputs=shape_inputs, infos=[info, small])[0]
    assert g.count("[3:v]overlay") == 1 and "[vn1]" in g
    assert not clipedit.Edit([Part(3, 5, src=1)]).simple()


def _video(path, size, rate, seconds, sound=True):
    a = ["-f", "lavfi", "-i", f"sine=duration={seconds}"] if sound else []
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"testsrc2=size={size}:rate={rate}:duration={seconds}", *a, "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", *(["-c:a", "aac", "-shortest"] if sound else []), path],
                   check=True, timeout=120)


@pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
def test_a_real_montage_of_two_different_recordings(tmp_path):
    a, b = str(tmp_path / "a.mp4"), str(tmp_path / "b.mp4")
    _video(a, "640x272", 30, 4)
    _video(b, "320x180", 25, 4, sound=False)
    edit = clipedit.Edit([Part(0, 2), Part(1, 3, src=1), Part(2, 3, 2.0)], sources=[a, b])
    out = str(tmp_path / "m.mp4")
    ok, why = clipedit.export(a, edit, out, "exact", FF)
    assert ok, why
    got = clipedit.probe(out, FF)
    assert (got.width, got.height, round(got.fps)) == (640, 272, 30) and got.audio_tracks == 1
    assert got.duration == pytest.approx(4.5, abs=0.2)
    mid = clipedit.frame_at(out, 3.0, 272, got, FF)                    # the second recording, fitted with borders
    assert max(mid.getpixel((5, 136))) < 30 and max(mid.getpixel((320, 136))) > 30
    edit = clipedit.Edit([Part(0, 2), Part(1, 3, src=1)], sources=[a, str(tmp_path / "weg.mp4")])
    ok, why = clipedit.export(a, edit, str(tmp_path / "x.mp4"), "exact", FF)
    assert not ok and "weg.mp4" in why


def test_the_hasher_answers_every_window_that_asked_for_a_file(tmp_path):
    from fogscout import filehash
    f = tmp_path / "rec.mkv"
    f.write_bytes(b"x" * 1000)
    h = filehash.Hasher(filehash.Cache(str(tmp_path / "cache.json")))
    got = []
    h.request(str(f), lambda r: got.append(("a", r["kind"])))
    h.request(str(f), lambda r: got.append(("b", r["kind"])))       # the same file again: both get the answer
    assert len(h._jobs) == 1
    h.start()
    import time
    end = time.time() + 30
    while len(got) < 2 and time.time() < end:
        time.sleep(0.01)
    h.stop()
    assert sorted(got) == [("a", "done"), ("b", "done")]


# ---- the editor
@pytest.fixture
def qapp():
    if FF is None:
        pytest.skip("imageio-ffmpeg not installed")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def reg(tmp_path):
    from fogscout import projectsave
    r = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    yield r
    r.wait_idle(10)
    r.stop()


def _pump(app, until=lambda: False, seconds=60):
    import time
    deadline = time.time() + seconds
    while time.time() < deadline and not until():
        app.processEvents()
        time.sleep(0.01)
    return until()


def _window(app, clip, tmp_path, reg, **kw):
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False, registry=reg, **kw)
    win.resize(1400, 860)
    win.show()
    assert _pump(app, lambda: win.preview._img is not None and (win.loading is None or win.loading.finished)
                 and win._pstate != "loading")
    return win


def _montage_files(tmp_path):
    folder = tmp_path / "Clips" / project.MONTAGE_DIR
    return sorted(str(folder / n) for n in os.listdir(folder) if n.endswith(project.EXT)) if folder.is_dir() else []


def test_a_drop_on_v1_makes_a_montage_that_saves_and_opens_again(qapp, tmp_path, reg):
    a = str(tmp_path / "2026-11-02 21-00 Midwich – Pinhead.mp4")
    b = str(tmp_path / "2026-11-02 21-30 Ormond – Nurse.mp4")
    _video(a, "320x180", 30, 6)
    _video(b, "320x180", 30, 5)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-i", b, "-vf", "negate", "-c:a", "copy",
                    str(tmp_path / "neg.mp4")], check=True, timeout=120)
    os.replace(str(tmp_path / "neg.mp4"), b)                                # a picture unlike the first one's
    win = _window(qapp, a, tmp_path, reg)
    try:
        win.timeline.dropped.emit(b)
        assert _pump(qapp, lambda: len(win.parts) == 2)
        assert win._montage and win.sources == [a, b] and win.parts[1].src == 1
        assert win.timeline.source_duration(1) == pytest.approx(5.0, abs=0.2)
        assert win.notice.key == "montage"
        first = win.preview._img.copy()
        win.goto(7.0)                                                       # inside the second recording's clip
        assert _pump(qapp, lambda: win.preview._img is not None and win.preview._img != first)
        plan = win.edit_plan()
        assert plan.sources == [a, b] and plan.montage()
        win.undo()
        assert len(win.parts) == 1 and win._montage
        win.redo()
        assert _pump(qapp, lambda: len(_montage_files(tmp_path)) == 1 and win._slot.written_seq >= win._slot.latest_seq)
        saved = _montage_files(tmp_path)[0]
        with open(saved, encoding="utf-8") as fh:
            data = json.load(fh)
        assert data["version"] == project.CURRENT and data["sources"] == [a, b] and data["source"]["kind"] == "montage"
        assert not os.path.isdir(tmp_path / "Clips" / project.PROJECT_DIR) or \
            not any(n.endswith(project.EXT) for n in os.listdir(tmp_path / "Clips" / project.PROJECT_DIR))
    finally:
        win._closing_asked = True
        win.close()
        _pump(qapp, seconds=0.1)
    reg.wait_idle(10)
    again = _window(qapp, a, tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: again._montage and len(again.parts) == 2)
        assert again.sources == [a, b] and again.parts[1].src == 1 and again.save_btn.isEnabled()
    finally:
        again._closing_asked = True
        again.close()
        _pump(qapp, seconds=0.1)
    reg.wait_idle(10)
    # the pictures of the strip that were being made when it closed hold the file until they are done (< 0.1 s each)
    assert _pump(qapp, lambda: not any(t.name.startswith(("clip-thumb", "montage-strip")) for t in threading.enumerate()),
                 seconds=20)
    os.rename(b, b + ".weg")                                                # the second recording is gone
    gone = _window(qapp, a, tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: gone._montage and len(gone.parts) == 2)
        assert gone._missing == {1} and not gone.save_btn.isEnabled() and gone.notice.key == "src_missing"
        gone.timeline.select(1)
        gone.delete_selected()                                              # without its clips: export again
        assert gone.save_btn.isEnabled()
    finally:
        gone._closing_asked = True
        gone.close()
        _pump(qapp, seconds=0.1)


def _close(app, win):
    win._closing_asked = True
    win.close()
    from fogscout import qt_clip                             # a save that is done but not handed over yet names its recordings
    _pump(app, lambda: not any(job.win is win for job in qt_clip._SAVES), seconds=5)       # to every test after this one
    _pump(app, seconds=0.1)


@pytest.fixture
def three(qapp, tmp_path, reg):
    """Three recordings and the saved montage of the first two: (paths, file)."""
    paths = [str(tmp_path / f"{n}.mp4") for n in "abc"]
    for p in paths:
        _video(p, "320x180", 30, 4)
    win = _window(qapp, paths[0], tmp_path, reg)
    try:
        win.timeline.dropped.emit(paths[1])
        assert _pump(qapp, lambda: len(win.parts) == 2)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30)
    return paths, _montage_files(tmp_path)[0]


def _saved_montage(path):
    with open(path, encoding="utf-8") as fh:
        d = json.load(fh)
    return d["sources"], [(p[3] if len(p) > 3 else {}).get("src", 0) for p in d["parts"]]


@pytest.mark.parametrize("which", [(0,), (1,), (0, 1)])
def test_a_montage_goes_on_with_recordings_that_went_to_another_folder(qapp, tmp_path, reg, three, which):
    """FSC-0132: into the folder for farming rounds, or out of it. Once it is saved the file says where they are."""
    from types import SimpleNamespace
    from fogscout import recroots
    paths, saved = three
    root, now = recroots.Root(str(tmp_path / "E"), "e|rec", recroots.FARMING), list(paths[:2])
    os.makedirs(root.folder)
    for k in which:
        now[k] = os.path.join(root.folder, os.path.basename(paths[k]))

        def went(k=k):                                      # the pictures of the strip may hold it for a moment
            try:
                if not os.path.exists(now[k]):
                    os.replace(paths[k], now[k])
            except OSError:
                return False
            return True
        assert _pump(qapp, went, 20)
    with open(saved, encoding="utf-8") as fh:
        data = json.load(fh)
    recs = [SimpleNamespace(file=os.path.basename(now[k]), root=root) for k in which]
    moved = recroots.moved(data["sources"], data["source"], recs, str(tmp_path))
    assert moved == {paths[k]: now[k] for k in which}
    win = _window(qapp, now[0], tmp_path, reg, montage_file=saved, montage_moved=moved)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound" and len(win.parts) == 2)
        assert win.sources == now and not win._missing and win.save_btn.isEnabled() and win.edit_plan().sources == now
        win.goto(1.0)
        win.split_at_playhead()
        win.save_project()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0)
    finally:
        _close(qapp, win)
    assert reg.wait_idle(30) and _saved_montage(saved) == (now, [0, 0, 1])


@pytest.mark.parametrize("running", [False, True])
def test_a_montage_shows_clips_and_recordings_of_one_state(qapp, tmp_path, reg, three, monkeypatch, running):
    """A third recording is being saved while the montage is opened again: its save ends after the recordings were looked
    at (``running``: only after the montage was loaded with all its recordings)."""
    from fogscout import qt_editor
    paths, saved = three
    gate, reached = threading.Event(), threading.Event()

    def hook(_slot, n):
        if n == 0:
            reached.set()
            gate.wait(60)
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound" and len(win.parts) == 2)
        reg.hook = hook
        win.timeline.dropped.emit(paths[2])
        assert _pump(qapp, lambda: len(win.parts) == 3)
        win.save_project()
        assert reached.wait(60)
    finally:
        _close(qapp, win)
    real = qt_editor.EditorWindow._montage_opened

    def opened(self, *a):
        if not running:
            gate.set()
            assert reg.wait_idle(30)
        real(self, *a)
        assert running or gate.is_set()
        if self._pstate == "bound":
            gate.set()
    monkeypatch.setattr(qt_editor.EditorWindow, "_montage_opened", opened)
    again = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: again._pstate == "bound" and len(again.parts) == 3)
        assert again.sources == paths and [p.src for p in again.parts] == [0, 1, 2] and len(again.infos) == 3
        again.goto(1.0)
        again.split_at_playhead()
        again.save_project()
        assert _pump(qapp, lambda: again._slot.written_seq >= again._slot.latest_seq > 0)
    finally:
        gate.set()
        _close(qapp, again)
    assert reg.wait_idle(30) and _saved_montage(saved) == (paths, [0, 0, 1, 2])


def test_a_montage_gets_its_newer_rescue_copy_with_its_recordings(qapp, tmp_path, reg, three, monkeypatch):
    from types import SimpleNamespace

    from fogscout import projectsave
    paths, saved = three
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound" and len(win.parts) == 2)
        with monkeypatch.context() as m:
            m.setattr(projectsave, "write_guarded",
                      lambda *a, **k: SimpleNamespace(kind="busy", tmp=None, error=None, backup=None))
            win.timeline.dropped.emit(paths[2])
            assert _pump(qapp, lambda: len(win.parts) == 3)
            win.save_project()
            assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0)
            reg.stop()                                                      # the program ends here
    finally:
        _close(qapp, win)
    assert _saved_montage(saved) == (paths[:2], [0, 1])
    later = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    again = _window(qapp, paths[0], tmp_path, later, montage_file=saved)
    try:
        assert _pump(qapp, lambda: again._pstate == "bound" and len(again.parts) == 3, seconds=20)
        assert again.sources == paths and [p.src for p in again.parts] == [0, 1, 2]
        assert _pump(qapp, lambda: again._slot.written_seq >= again._slot.latest_seq > 0)       # saved by itself
    finally:
        _close(qapp, again)
        assert later.wait_idle(30)
        later.stop()
    assert _saved_montage(saved) == (paths, [0, 1, 2])


@pytest.mark.parametrize("how", ["rescue copy", "running save"])
def test_a_newer_state_of_a_montage_says_which_recordings_it_was_made_of(qapp, tmp_path, reg, three, monkeypatch, how):
    """The third recording is only in the newer state, and another file lies there by now."""
    from types import SimpleNamespace

    from fogscout import projectsave
    paths, saved = three
    gate, reached = threading.Event(), threading.Event()

    def hook(_slot, n):
        if n == 0:
            reached.set()
            gate.wait(60)
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound" and len(win.parts) == 2)
        with monkeypatch.context() as m:
            if how == "rescue copy":
                m.setattr(projectsave, "write_guarded",
                          lambda *a, **k: SimpleNamespace(kind="busy", tmp=None, error=None, backup=None))
            win.timeline.dropped.emit(paths[2])
            assert _pump(qapp, lambda: len(win.parts) == 3 and win._items[2].get("sha256"))
            if how == "running save":
                reg.hook = hook
            win.goto(1.0)
            win.split_at_playhead()
            win.save_project()
            if how == "rescue copy":
                assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq > 0)
                reg.stop()                                                  # the program ends here
            else:
                assert reached.wait(60)
    finally:
        _close(qapp, win)
    _video(paths[2], "320x180", 30, 5)
    later = reg if how == "running save" else projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    again = _window(qapp, paths[0], tmp_path, later, montage_file=saved)
    try:
        assert _pump(qapp, lambda: again._pstate == "bound" and len(again.parts) == 4, seconds=20)
        assert _pump(qapp, lambda: again.notice.key == "src_changed", seconds=20) and "c.mp4" in again.notice.text.text()
    finally:
        gate.set()
        _close(qapp, again)
        later.wait_idle(30)
        later.stop()


@pytest.fixture
def waiting(qapp, tmp_path, reg, three):
    """The montage's third recording is in a save that has not ended: (paths, file, gate that lets it end)."""
    paths, saved = three
    gate, reached = threading.Event(), threading.Event()

    def hook(_slot, n):
        if n == 0:
            reached.set()
            gate.wait(60)
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound" and len(win.parts) == 2)
        reg.hook = hook
        win.timeline.dropped.emit(paths[2])
        assert _pump(qapp, lambda: len(win.parts) == 3)
        win.save_project()
        assert reached.wait(60)
    finally:
        _close(qapp, win)
    yield paths, saved, gate
    gate.set()


def _looks(monkeypatch, before):
    """``before(window, n)`` runs before the n-th look at a montage file and its recordings."""
    from fogscout import qt_editor
    real, n = qt_editor.EditorWindow._montage_look, []

    def look(self, *a):
        n.append(1)
        before(self, len(n))
        real(self, *a)
    monkeypatch.setattr(qt_editor.EditorWindow, "_montage_look", look)
    return n


def _opening(app, clip, tmp_path, reg, saved):
    """The montage's window, not waited for."""
    from fogscout import qt_editor
    win = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), sound=False, registry=reg, montage_file=saved)
    win.resize(1400, 860)
    win.show()
    return win


@pytest.mark.parametrize("end", ["found", "unreadable", "error", "closed"])
def test_nothing_is_edited_while_a_montage_is_looked_at_again(qapp, tmp_path, reg, waiting, monkeypatch, end):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest

    from fogscout import editormontage, qt_editor
    paths, saved, _gate = waiting
    real, answers = qt_editor.EditorWindow._montage_opened, []

    def opened(self, *a):
        answers.append(a)
        if len(answers) != 2:
            real(self, *a)
    monkeypatch.setattr(qt_editor.EditorWindow, "_montage_opened", opened)
    monkeypatch.setattr(editormontage, "AGAIN_S", (0,))

    def before(_win, n):
        if n == 2 and end == "unreadable":
            monkeypatch.setattr(editormontage, "open", _no_open, raising=False)
        elif n == 2 and end == "error":
            monkeypatch.setattr(editormontage, "_identity", None)
    _looks(monkeypatch, before)
    win = _opening(qapp, paths[0], tmp_path, reg, saved)
    try:
        assert _pump(qapp, lambda: len(answers) == 2, seconds=20)
        clips = list(win.parts)
        assert _whole(win)                                                  # an export has no half of it either
        assert win._edit_locked() and not win.undo_btn.isEnabled()
        assert not any(w.isEnabled() for w in (win.timeline, win.tl_split_btn, win.split_btn, win.inspector, win.name_edit,
                                               win.music_add_btn, win.project_btn, win.tool_btn, win.crop_btn, *win.draw_btns.values()))
        win.goto(1.0)
        for key in (Qt.Key_S, Qt.Key_I, Qt.Key_O, Qt.Key_P, Qt.Key_Delete):
            QTest.keyClick(win, key)
        QTest.keyClick(win, Qt.Key_B, Qt.ControlModifier)
        assert not win._take_ops([{"op": "remove", "from": 0.0, "to": 1.0}], "{n} {seconds}")
        win.timeline.dropped.emit(paths[1])
        win.save_project()
        assert _pump(qapp, seconds=0.2) is False and win.parts == clips and not win.history.can_undo()
        if end == "closed":
            win.close()
            assert win._closed
            return
        real(win, *answers[1])
        assert not win._edit_locked() and win._pstate == "bound"
        assert all(w.isEnabled() for w in (win.timeline, win.inspector, win.name_edit, win.project_btn,
                                           win.tool_btn, win.crop_btn, *win.draw_btns.values()))
        assert len(win.parts) == (3 if end == "found" else 1)
        win.goto(1.0)
        QTest.keyClick(win, Qt.Key_S)
        assert len(win.parts) == (4 if end == "found" else 2)
    finally:
        _close(qapp, win)


def _no_open(*_a, **_k):
    raise PermissionError(13, "in use")


def _whole(win):
    """Every clip has its recording: what the window shows is one state."""
    return all(p.src < len(win.sources) == len(win.infos) == len(win._items) for p in win.parts)


def test_a_montage_that_cannot_be_read_again_leaves_no_half_of_it(qapp, tmp_path, reg, waiting, monkeypatch):
    from fogscout import editormontage
    paths, saved, gate = waiting
    monkeypatch.setattr(editormontage, "AGAIN_S", (0,))
    with monkeypatch.context() as m:
        looks = _looks(m, lambda _w, n: n == 2 and m.setattr(editormontage, "open", _no_open, raising=False))
        win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert len(looks) == 2 and win._pstate == "bound" and win.notice.key == "broken"
        assert _whole(win) and win.sources == paths[:1] and len(win.parts) == 1 and win._slot.pid is None
        win.goto(1.0)
        win.split_at_playhead()
        win.save_project()
        gate.set()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0) and win._slot.path != saved
        assert _saved_montage(win._slot.path) == (paths[:1], [0, 0])
    finally:
        gate.set()
        _close(qapp, win)
    assert reg.wait_idle(30) and _saved_montage(saved) == (paths, [0, 1, 2])         # the newer state is where it was
    again = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert again.sources == paths and [p.src for p in again.parts] == [0, 1, 2]
    finally:
        _close(qapp, again)


def test_the_recordings_of_a_montage_are_in_use_while_they_are_looked_at_again(qapp, tmp_path, reg, waiting, monkeypatch):
    """FSC-0087: the file is older than the state in the save that runs."""
    from fogscout import qt_editor
    paths, saved, gate = waiting
    real, wanted = qt_editor.EditorWindow._montage_look, []
    monkeypatch.setattr(qt_editor.EditorWindow, "_montage_look", lambda self, *a: (real(self, *a), wanted.append(self.wanted)))
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert len(wanted) == 2 and wanted[1] == paths == win.sources and win.wanted == []
    finally:
        gate.set()
        _close(qapp, win)


def test_a_montage_that_cannot_be_loaded_leaves_only_the_first_recording(qapp, tmp_path, reg, three, monkeypatch):
    from fogscout import qt_editor
    paths, saved = three
    monkeypatch.setattr(qt_editor.EditorWindow, "_read_entry", lambda *_a: (None, None))
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert win.notice.key == "broken" and _whole(win) and win.sources == paths[:1] and len(win.parts) == 1
        win._safety_net()
        assert reg.wait_idle(30) and _montage_files(tmp_path) == [saved]    # no project of its own without a change
    finally:
        _close(qapp, win)


def test_a_montage_put_aside_at_the_first_look_is_read_a_moment_later(qapp, tmp_path, reg, three, monkeypatch):
    import builtins

    from fogscout import editormontage
    paths, saved = three
    tries = []

    def once(*a, **k):
        tries.append(1)
        if len(tries) == 1:
            raise FileNotFoundError(2, "put aside")
        return builtins.open(*a, **k)
    monkeypatch.setattr(editormontage, "open", once, raising=False)
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert win._project_loaded and win.sources == paths[:2] and len(win.parts) == 2 and win.notice.key is None
    finally:
        _close(qapp, win)


@pytest.mark.parametrize("what, look", [("id", 2), ("first", 1), ("first", 2)])
def test_a_montage_that_became_another_one_is_neither_shown_nor_written(qapp, tmp_path, reg, waiting, monkeypatch, what,
                                                                       look):
    paths, saved, gate = waiting
    with open(saved, encoding="utf-8") as fh:
        data = json.load(fh)
    if what == "id":
        data["id"] = project.new_id()
    else:
        data["sources"] = [paths[2], paths[1]]
        data["source"]["items"].reverse()
    data["parts"] = [[0.0, 1.5, 1.0], [0.0, 2.5, 1.0, {"src": 1}]]
    foreign = json.dumps(data).encode("utf-8")

    def before(_win, n):
        if n == look:
            with open(saved, "wb") as fh:
                fh.write(foreign)
    looks = _looks(monkeypatch, before)
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert len(looks) == look and win._pstate == "bound" and win.notice.key == "replaced"
        assert _whole(win) and win.sources == paths[:1] and len(win.parts) == 1 and win._slot.pid is None
        win.goto(1.0)
        win.split_at_playhead()
        win.save_project()
        gate.set()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0) and win._slot.path != saved
    finally:
        gate.set()
        _close(qapp, win)
    assert reg.wait_idle(30)
    with open(saved, "rb") as fh:
        assert fh.read() == foreign


def test_a_montage_changed_elsewhere_gets_the_clips_kept_here_only_when_asked(qapp, tmp_path, reg, three, monkeypatch):
    from fogscout import projectsave
    paths, saved = three
    win = _window(qapp, paths[0], tmp_path, reg, montage_file=saved)
    try:
        assert _pump(qapp, lambda: win._pstate == "bound" and len(win.parts) == 2)
        with open(saved, encoding="utf-8") as fh:
            data = json.load(fh)
        data["parts"][0][1] = 1.5
        foreign = json.dumps(data).encode("utf-8")
        with open(saved, "wb") as fh:
            fh.write(foreign)
        win.timeline.dropped.emit(paths[2])
        assert _pump(qapp, lambda: len(win.parts) == 3)
        win.save_project()
        assert _pump(qapp, lambda: win._slot.status == "conflict" and win._slot.rescued_seq >= win._slot.latest_seq)
        reg.stop()                                                          # the program ends here
    finally:
        _close(qapp, win)
    later = projectsave.Registry(data_dir=str(tmp_path / "local"), sleep=lambda s: None)
    again = _window(qapp, paths[0], tmp_path, later, montage_file=saved)
    try:
        assert again.sources == paths[:2] and len(again.parts) == 2 and again.notice.key == "rescue"
        again._safety_net()
        assert later.wait_idle(30)
        with open(saved, "rb") as fh:
            assert fh.read() == foreign
        reached, gate = threading.Event(), threading.Event()
        later.hook = lambda _slot, n: n == 0 and (reached.set(), gate.wait(60))
        again.goto(0.5)
        again.split_at_playhead()                                           # a save that ends while it is looked at again
        again.save_project()
        assert reached.wait(60) and again.notice.key == "rescue"
        real = again._montage_look

        def look(*a):
            gate.set()
            assert later.wait_idle(30)
            real(*a)
        monkeypatch.setattr(again, "_montage_look", look)
        again.notice.choose("restore_rescue")
        assert _pump(qapp, lambda: again._pstate == "bound" and len(again.parts) == 3, seconds=20)
        assert again.sources == paths and _whole(again)
        assert _pump(qapp, lambda: again._slot.written_seq >= again._slot.latest_seq > 0 and not again._pdirty)
    finally:
        _close(qapp, again)
        assert later.wait_idle(30)
        later.stop()
    assert _saved_montage(saved) == (paths, [0, 1, 2])
    assert not [n for n in os.listdir(tmp_path / "local") if ".rettung." in n]


def _with_tracks(path, n):
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=4",
                    "-f", "lavfi", "-i", "sine=duration=4", "-map", "0:v", *["-map", "1:a"] * n, "-c:v", "libx264", "-preset",
                    "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)], check=True, timeout=120)
    return str(path)


def test_a_yes_counts_for_the_recordings_and_sources_that_were_shown(qapp, tmp_path, reg, monkeypatch):
    """A source switched off, or another recording of the same name, between the question and the answer: asked again."""
    for sub in ("one", "two", "three"):
        (tmp_path / sub).mkdir()
    a = _with_tracks(tmp_path / "a.mkv", 5)
    same = [_with_tracks(tmp_path / sub / "b.mkv", 1) for sub in ("one", "two")]
    more = [_with_tracks(tmp_path / "three" / f"{n}.mkv", 1) for n in "cde"]
    made = []
    monkeypatch.setattr(clipedit, "export", lambda path, edit, out, *a, **k: made.append(k["mix"]) or (False, "test"))
    win = _window(qapp, a, tmp_path, reg)

    def put_in(path):
        n = len(win.parts)
        win.timeline.dropped.emit(path)
        assert _pump(qapp, lambda: len(win.parts) == n + 1)

    def yes(goes):
        n = len(made)
        win.notice.choose("export_anyway")
        if goes:
            assert _pump(qapp, lambda: len(made) == n + 1, seconds=20)
        else:
            assert win.notice.key == "still_heard" and len(made) == n
    try:
        for key in obsrec.SOURCES:
            win.mix_boxes[key].setChecked(key != "discord")
        put_in(same[0])
        win.export_btn.click()
        assert win.notice.key == "still_heard"
        win.mix_boxes["mic"].setChecked(False)
        yes(False)
        assert win.notice.text.text().endswith(": Discord, Mikrofon.")
        yes(True)                                                           # the one shown now
        texts = []
        for path in same[1:] + more:
            if path == more[-1]:                                            # in place of the one before
                win.timeline.select(len(win.parts) - 1)
                win.delete_selected()
            put_in(path)
            win.export_btn.click()
            assert win.notice.key == "still_heard", path
            texts.append(win.notice.text.text())
            yes(True)
        assert texts[-1] == texts[-2] and len(made) == 5                    # it reads alike and is about another one
        win.export_btn.click()                                                # nothing new: not asked
        assert win.notice.key != "still_heard" and _pump(qapp, lambda: len(made) == 6, seconds=20)
    finally:
        _close(qapp, win)


@pytest.mark.parametrize("when", ["while asked", "while it waits", "while it waits, closed"])
def test_a_yes_counts_for_the_files_that_lay_there(qapp, tmp_path, reg, monkeypatch, when):
    """Another recording takes the place of the one asked about – same name, same folder."""
    from fogscout import qt_clip
    a, b = _with_tracks(tmp_path / "a.mkv", 5), _with_tracks(tmp_path / "b.mkv", 1)
    new, made = _with_tracks(tmp_path / "new.mkv", 1), []
    monkeypatch.setattr(clipedit, "export", lambda *a, **k: made.append(1) or (False, "test"))
    win, enter = _window(qapp, a, tmp_path, reg), qt_clip.EXPORTS.enter

    def swap(job=None):
        while os.path.exists(new):
            try:
                os.replace(new, b)
            except PermissionError:                                          # its pictures are being read
                time.sleep(0.02)
        if job is not None:
            enter(job)
    try:
        for key in obsrec.SOURCES:
            win.mix_boxes[key].setChecked(key != "discord")
        win.timeline.dropped.emit(b)
        assert _pump(qapp, lambda: len(win.parts) == 2)
        win.export_btn.click()
        assert win.notice.key == "still_heard"
        if when == "while asked":
            swap()
            win.notice.choose("export_anyway")
            assert win.notice.key == "still_heard"
        else:
            monkeypatch.setattr(qt_clip.EXPORTS, "enter", swap)              # its turn comes, and it is another file
            win.notice.choose("export_anyway")
            assert win.notice.key != "still_heard"
            if when.endswith("closed"):
                win._closed = True
                assert _pump(qapp, lambda: not qt_clip._SAVES, seconds=20) and not made and win.notice.key != "still_heard"
                return
            win.timeline.select(0)                                           # the timeline goes on while it waits: no export of that
            win.delete_selected()
            assert _pump(qapp, lambda: not qt_clip._SAVES, seconds=20) and not made and win.notice.key != "still_heard"
            assert "eine Aufnahme wurde inzwischen ersetzt" in win.status.text()
            win.undo()
            win.export_btn.click()                                           # asked for again
            assert win.notice.key == "still_heard"
        assert not made and not qt_clip._SAVES
        win.notice.choose("export_anyway")                                   # now it is about the one that lies there
        assert _pump(qapp, lambda: made == [1] and not qt_clip._SAVES, seconds=20) and win.notice.key != "still_heard"
    finally:
        win._closed = False
        _close(qapp, win)


@pytest.fixture
def beside(qapp, tmp_path, reg, monkeypatch):
    """A saved montage in its window whose project file is changed (``conflict``) or gone (``missing``): (window, what was
    exported, ``turn``: that happens, ``ticks``: the state is looked at again)."""
    made, wins = [], []
    monkeypatch.setattr(clipedit, "export", lambda *a, **k: made.append(1) or (False, "test"))
    a, b = _with_tracks(tmp_path / "a.mkv", 5), _with_tracks(tmp_path / "b.mkv", 1)

    def turn(win, how):
        path = win._slot.path
        if how == "missing":
            os.remove(path)
        else:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
            data["parts"][0][1] = 1.5
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh)
        win.goto(1.0)
        win.split_at_playhead()
        win.save_project()
        assert _pump(qapp, lambda: win._slot.status == how and win._slot.rescued_seq >= win._slot.latest_seq)

    def make(censor, discord, **kw):
        win = _window(qapp, a, tmp_path, reg, **kw)
        wins.append(win)
        for key in obsrec.SOURCES:
            win.mix_boxes[key].setChecked(discord or key != "discord")
        win.timeline.dropped.emit(b)
        assert _pump(qapp, lambda: len(win.parts) == 2)
        win.censor_box.setChecked(censor)
        win.preview.boxes = []                                  # the one on the names, too, that comes with the switch
        win.save_project()
        assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq > 0)
        win.notice.clear()
        return win, made, turn, lambda: [win._status_tick() for _n in range(3)]
    yield make
    for win in wins:
        _close(qapp, win)


YES = {"no_box": "unhidden", "still_heard": "export_anyway"}
both = pytest.mark.parametrize("how", ["conflict", "missing"])


@both
@pytest.mark.parametrize("first", ["the project", "the question"])
@pytest.mark.parametrize("key", list(YES))
def test_what_the_project_has_to_say_waits_for_the_answer(beside, qapp, key, first, how):
    """The question about the export stays until it is answered – with no or with yes –, then the bar speaks of the project."""
    win, made, turn, ticks = beside(censor=key == "no_box", discord=key == "no_box")
    if first == "the project":
        turn(win, how)
        ticks()
        assert win.notice.key == how
        win.export_btn.click()
    else:
        win.export_btn.click()
        turn(win, how)
    text = win.notice.text.text()
    ticks()
    assert win.notice.key == key and YES[key] in win.notice.buttons and win.notice.text.text() == text
    win.notice.choose("ignore")
    assert win.notice.key == how and win.notice.isVisibleTo(win) and not made
    win.export_btn.click()
    ticks()
    win.notice.choose(YES[key])
    assert win.notice.key == how
    assert _pump(qapp, lambda: made == [1], seconds=20)
    ticks()
    assert win.notice.key == how and win._slot.status == how


@both
def test_two_questions_in_a_row_keep_what_the_project_has_to_say(beside, qapp, how):
    win, made, turn, ticks = beside(censor=True, discord=False)
    turn(win, how)
    seen = []
    win.export_btn.click()
    while win.notice.key in YES and len(seen) < 3:
        seen.append(win.notice.key)
        ticks()
        assert win.notice.key == seen[-1]
        win.notice.choose(YES[seen[-1]])
    assert sorted(seen) == sorted(YES) and win.notice.key == how
    assert _pump(qapp, lambda: made == [1], seconds=20)


def test_the_last_word_of_the_project_is_the_one_that_waits(beside):
    win, _made, turn, ticks = beside(censor=True, discord=True)
    turn(win, "conflict")
    win.export_btn.click()
    ticks()
    win._slot.status = "missing"
    ticks()
    win.notice.choose("ignore")
    assert win.notice.key == "missing" and "restore_file" in win.notice.buttons


def test_what_was_settled_meanwhile_is_not_said_after_a_later_question(beside):
    """The window was about to close while a question was open: what waited behind it is over then."""
    win, _made, turn, ticks = beside(censor=True, discord=True, autosave=False)
    turn(win, "conflict")
    win.export_btn.click()
    ticks()
    assert not win._project_close_ok() and win.notice.key == "close"
    win._slot.status = "saved"
    win.notice.choose("ignore")
    ticks()
    assert win.notice.key is None
    win.export_btn.click()
    win.notice.choose("ignore")
    assert win.notice.key is None


@both
def test_a_window_with_a_question_open_closes_as_before(beside, qapp, how):
    win, made, turn, ticks = beside(censor=True, discord=True)
    turn(win, how)
    win.export_btn.click()
    ticks()
    assert win._project_close_ok() and not made
    # closing hands the last state to the thread that writes the local copy
    assert _pump(qapp, lambda: win._slot.rescued_seq >= win._slot.latest_seq) and win._slot.status == how


def test_opening_a_project_takes_its_sound_and_changes_no_setting(qapp, tmp_path, reg):
    a, kept = _with_tracks(tmp_path / "a.mkv", 5), []
    win = _window(qapp, a, tmp_path, reg)
    try:
        for key in obsrec.SOURCES:
            win.mix_boxes[key].setChecked(True)
            win.mix_sliders[key].setValue(120)
        win._setting = lambda *a: kept.append(a)
        on = {"dbd": True, "discord": False, "mic": False, "other": True}
        vol = {"dbd": 50, "discord": 80, "mic": 30, "other": 100}
        win._apply_project_extra({"mix_on": on, "mix_vol": vol})
        assert (win._mix_on, win._mix_vol, kept) == (on, vol, [])
        assert {k: b.isChecked() for k, b in win.mix_boxes.items()} == on
        assert {k: s.value() for k, s in win.mix_sliders.items()} == vol
        assert win.mix_values["mic"].text() == "30 %" and win.mix() == {"dbd": 0.5, "discord": 0.0, "mic": 0.0, "other": 1.0}
        win.mix_boxes["mic"].setChecked(True)                               # by hand it counts and is remembered
        assert win._mix_on["mic"] and dict(kept)["clip_mix_on"]["mic"] is True
        win.mix_sliders["mic"].setValue(40)
        assert win._mix_vol["mic"] == 40 and dict(kept)["clip_mix_vol"]["mic"] == 40
    finally:
        _close(qapp, win)


def test_a_source_that_stays_audible_in_a_recording_is_asked_about_before_the_export(qapp, tmp_path, reg, monkeypatch):
    """The first recording has every source on its own track, the second only the mix: Discord is off, and there it is heard."""
    a, b = str(tmp_path / "a.mkv"), str(tmp_path / "b.mkv")
    for path, n in ((a, 5), (b, 1)):
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=4",
                        "-f", "lavfi", "-i", "sine=duration=4", "-map", "0:v", *["-map", "1:a"] * n, "-c:v", "libx264", "-preset",
                        "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", path], check=True, timeout=120)
    made = []
    monkeypatch.setattr(clipedit, "export", lambda path, edit, out, *a, **k: made.append(k["mix"]) or (False, "test"))
    win = _window(qapp, a, tmp_path, reg)

    def saved():
        """Exports begun by a press on the button (none while the bar asks)."""
        n = len(made)
        win.export_btn.click()
        asked = win.notice.key == "still_heard"
        assert asked or _pump(qapp, lambda: len(made) > n, seconds=20)
        return len(made) - n
    try:
        win.sound_known = lambda path: ("round", 31 if path == a else 1)
        for key in obsrec.SOURCES:
            win.mix_boxes[key].setChecked(key != "discord")
        assert saved() == 1                                                 # one recording with all its tracks: no question
        win.timeline.dropped.emit(b)
        assert _pump(qapp, lambda: len(win.parts) == 2) and win.notice.key == "montage"
        assert saved() == 0 and "b.mkv" in win.notice.text.text() and "a.mkv" not in win.notice.text.text()
        assert win.notice.text.text().endswith(": Discord.") and list(win.notice.buttons)[0] == "ignore"
        win.notice.choose("ignore")
        assert win.notice.key == "montage"                                  # what the bar had said before is back
        assert saved() == 0                                                 # not agreed to: asked again
        win.notice.choose("export_anyway")
        assert _pump(qapp, lambda: len(made) == 2, seconds=20) and made[-1]["discord"] == 0.0
        assert saved() == 1                                                 # once is enough …
        win.mix_boxes["mic"].setChecked(False)
        assert saved() == 0 and win.notice.text.text().endswith(": Discord, Mikrofon.")            # … for this
        win.mix_boxes["dbd"].setChecked(False)
        win.mix_boxes["other"].setChecked(False)
        assert saved() == 1 and win.notice.key == "montage"                 # nothing on: nothing is heard, no question
        for key in obsrec.SOURCES:
            win.mix_boxes[key].setChecked(True)
        assert saved() == 1
        win.mix_boxes["other"].setChecked(False)
        win.mode_box.setCurrentIndex(win.mode_box.findData("gif"))
        assert saved() == 1                                                 # a GIF has no sound
        n = len(made)
        for purpose in ("discord", "youtube", "short", "fast", "exact"):    # what is made counts, not the format set
            win.export_for(purpose)
            assert win.notice.key == "still_heard" and len(made) == n, purpose
            win.notice.choose("ignore")
        win.mode_box.setCurrentIndex(win.mode_box.findData("copy"))
        assert saved() == 0
        win.notice.choose("ignore")
        n = len(made)
        win.export_for("gif")
        assert win.notice.key != "still_heard" and _pump(qapp, lambda: len(made) == n + 1, seconds=20)
        win.timeline.select(1)
        win.delete_selected()
        assert saved() == 1                                                 # that recording is no longer in it
    finally:
        _close(qapp, win)
