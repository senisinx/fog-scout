"""FSC-0045: what is drawn in the editor belongs to the picture on the screen – its recording, its second, its part – and not
to what was asked for meanwhile. Reading a picture is held up here, as a slow drive does it. Generated recordings, real
ffmpeg, a drag with the mouse; nothing is sent."""
import io
import json
import threading

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from fogscout import clipedit, project, sequence, shorts  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_window as windowed  # noqa: E402
import test_censor_zoom as zoomed  # noqa: E402
from test_censor_zoom import AROUND, FF, FIXED, GREEN, MARK, _hint, _look, _picture, _project, _pump, _share, \
    _still, _video  # noqa: E402

qapp, reg, editor = zoomed.qapp, zoomed.reg, zoomed.editor                    # the fixtures
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")


@pytest.fixture
def slow(monkeypatch):
    """Call it: from then on no picture is read until ``go`` is set."""
    go = threading.Event()
    go.set()
    for name in ("frames_from", "frame_at"):
        def call(*a, real=getattr(clipedit, name), **k):
            assert go.wait(30)
            return real(*a, **k)
        monkeypatch.setattr(clipedit, name, call)
    yield go
    go.set()


def _hold(win, go):
    """What was read before is forgotten, so the next picture has to be read – and is not, yet."""
    _still(QApplication.instance(), win)
    with win._frames_lock:
        win._frames.clear()
    with win._key_lock:
        win._key_times, win._key_pics = [], []
    go.clear()


def _drag(win, a, b):
    a, b = QPoint(*(round(v) for v in a)), QPoint(*(round(v) for v in b))
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(win.preview, b)
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, b)


def _corners(win, pad=6):
    """Around the mark as it is seen on the picture on display, whatever that is."""
    x, y, w, h = _share(_picture(win), GREEN)
    f = win.preview.frame_rect()
    return ((f.left() + x * f.width() - pad, f.top() + y * f.height() - pad),
            (f.left() + (x + w) * f.width() + pad, f.top() + (y + h) * f.height() + pad))


def _over_the_mark(win, pad=6):
    _drag(win, *_corners(win, pad))


def _hides(box):
    """The box lies over the mark on the recording's own picture."""
    return box[0] <= MARK[0] and box[1] <= MARK[1] and box[0] + box[2] >= MARK[0] + MARK[2] \
        and box[1] + box[3] >= MARK[1] + MARK[3]


def _two(editor, qapp, tmp_path):
    """The first recording's clip from 0 to 2, then one second of the other."""
    win = editor()
    win.timeline.dropped.emit(_video(str(tmp_path / "b.mkv")))
    assert _pump(qapp, lambda: len(win.parts) == 2)
    _look(qapp, win, [Part(0, 2), Part(0, 1, src=1)], 1.0)
    win._censor_on = False
    win.preview.set_look(False, "black")
    return win


def _rect(qapp, win):
    win._set_mode("draw")
    win.draw_btns["rect"].setChecked(True)
    _still(qapp, win)


# ------------------------------------------------------------------ a tool on a picture that is not its own
@pytest.mark.parametrize("tool", ["censor", "draw", "crop"])
def test_a_tool_waits_for_the_picture_of_the_recording(editor, qapp, slow, tool):
    """From the short: its picture is composed – no place on it is one of the recording."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=((0.2, 0.25, 0.5, 0.5),) * 2)], 2.0)
    if tool == "crop":
        win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
        win.preview.set_crop((0.0, 0.0, 0.05, 0.05), None)                    # out of the way: a new frame is drawn
        win._commit()
        win._set_mode("select")
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win._short_set(shorts.ShortSpec(layout="crop"))
    win.short_view_box.setChecked(True)
    _still(qapp, win)
    assert win.preview._img.width() < win.preview._img.height()
    _hold(win, slow)
    win._set_mode(tool)
    if tool == "draw":
        win.draw_btns["rect"].setChecked(True)
    qapp.processEvents()
    assert win.preview._img.width() < win.preview._img.height()               # still the short's
    crop = win.preview.crop
    f = win.preview.frame_rect()
    _drag(win, (f.left() + 0.3 * f.width(), f.top() + 0.3 * f.height()), (f.right() - 0.3 * f.width(), f.bottom() - 0.3 * f.height()))
    assert not win.preview.boxes and not win.preview.shapes and win.preview.crop == crop and win.preview._drag is None
    slow.set()
    _still(qapp, win)
    assert win.preview._img.width() > win.preview._img.height()
    if tool == "crop":
        _over_the_mark(win)
        assert win.preview.crop != crop
        return
    _over_the_mark(win)                                                       # and then it works
    assert len(win.preview.boxes if tool == "censor" else win.preview.shapes) == 1
    assert tool == "draw" or _hides(win.preview.boxes[0])


def test_the_zoom_frame_waits_for_the_whole_picture(editor, qapp, slow):
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 0.0)
    win.timeline.select(0)
    win._refresh()
    _hold(win, slow)
    list(win.zoom_btns.values())[0].click()
    qapp.processEvents()
    win.preview.set_crop((0.0, 0.0, 0.05, 0.05), 640 / 360)                   # out of the way: a new frame is drawn
    _over_the_mark(win, 10)
    assert win.parts[0].zoom == FIXED
    slow.set()
    _still(qapp, win)
    win.preview.set_crop((0.0, 0.0, 0.05, 0.05), 640 / 360)
    _over_the_mark(win, 30)
    x, y, w, h = win.parts[0].zoom[0]
    assert (x, y, w, h) != FIXED[0] and x <= MARK[0] and x + w >= MARK[0] + MARK[2]


def test_the_crop_frame_waits_for_the_zoomed_picture(editor, qapp, slow):
    """The other way round: the crop is one of the zoomed picture, and the censor tool leaves the whole one on display."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    win._set_mode("censor")
    _still(qapp, win)
    _hold(win, slow)
    win._set_mode("crop")
    qapp.processEvents()
    win.preview.set_crop((0.0, 0.0, 0.05, 0.05), None)
    _over_the_mark(win, 10)
    assert win.preview.crop == (0.0, 0.0, 0.05, 0.05)
    slow.set()
    _still(qapp, win)
    _over_the_mark(win, 10)
    x, y, w, h = win.preview.crop
    mark = _share(_picture(win), GREEN)
    assert x <= mark[0] and y <= mark[1] and x + w >= mark[0] + mark[2] and y + h >= mark[1] + mark[3]


@pytest.mark.parametrize("tool", ["censor", "text"])
def test_a_click_before_the_picture_counts_for_nothing(editor, qapp, slow, tool):
    """Pressed on the short, and the recording's picture comes before the button is let go; a text is set with the press."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 2.0)
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win.short_view_box.setChecked(True)
    _still(qapp, win)
    _hold(win, slow)
    win._set_mode("censor" if tool == "censor" else "draw")
    if tool == "text":
        win.draw_btns["text"].setChecked(True)
    qapp.processEvents()
    c = win.preview.frame_rect().center().toPoint()
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, c)
    slow.set()
    _still(qapp, win)
    QTest.mouseMove(win.preview, c + QPoint(60, 60))
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, c + QPoint(60, 60))
    assert not win.preview.boxes and not win.preview.shapes


def test_a_box_being_drawn_ends_with_the_picture_it_is_drawn_on(editor, qapp):
    """The short is switched on while the mouse is held down."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 2.0)
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win._set_mode("censor")
    _still(qapp, win)
    a, b = (QPoint(*(round(v) for v in at)) for at in _corners(win))
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(win.preview, b)
    assert win.preview._drag is not None
    win.short_view_box.setChecked(True)
    _still(qapp, win)
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, b)
    assert not win.preview.boxes and win.preview._drag is None


# ------------------------------------------------------------------ which recording, which second
@pytest.mark.parametrize("when", ["always", "from here"])
def test_a_drawing_belongs_to_the_picture_it_is_drawn_on(editor, qapp, tmp_path, when):
    """A moment outside every clip is shown, and the playhead stays where it was – in the other recording."""
    win = _two(editor, qapp, tmp_path)
    _rect(qapp, win)
    win.draw_when_box.setCurrentIndex(0 if when == "always" else 1)
    win.goto_src(3.0, 1)
    _still(qapp, win)
    _over_the_mark(win, 14)
    shape, = win.preview.shapes
    assert shape.src == 1
    if when == "always":
        assert (shape.t0, shape.t1) == (None, None)
    else:
        assert shape.t0 == pytest.approx(3.0, abs=0.05) and shape.t1 > 3.0
    assert shape in win.preview._shown_shapes()


def test_a_drawing_on_the_picture_before_belongs_to_that_one(editor, qapp, tmp_path, slow):
    """The playhead is in the second recording already, its picture is not there yet."""
    win = _two(editor, qapp, tmp_path)
    _rect(qapp, win)
    win.draw_when_box.setCurrentIndex(1)
    _hold(win, slow)
    win.goto(2.5)
    qapp.processEvents()
    _over_the_mark(win, 14)
    shape, = win.preview.shapes
    assert shape.src == 0 and shape.t0 == pytest.approx(1.0, abs=0.05)


def test_the_picture_changes_while_a_drawing_is_drawn(editor, qapp, tmp_path, slow):
    """It belongs to the one the mouse was pressed on."""
    win = _two(editor, qapp, tmp_path)
    _rect(qapp, win)
    _hold(win, slow)
    win.goto(2.5)
    a, b = (QPoint(*(round(v) for v in at)) for at in _corners(win, 14))
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    slow.set()
    _still(qapp, win)
    QTest.mouseMove(win.preview, b)
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, b)
    shape, = win.preview.shapes
    assert shape.src == 0


# ------------------------------------------------------------------ the player
def _play(qapp, win):
    win._media_off = True                     # the ffmpeg player is meant; Qt's plays plain stretches where it can
    before = win.preview._img
    win.toggle_play()
    assert _pump(qapp, lambda: win.player is not None and getattr(win.player, "pictured", False)
                 and win.preview._img is not before, 20)                      # read, and shown: that comes a moment later
    return win.player


def _freeze(player):
    """It reads nothing more, and playback goes on."""
    over = threading.Event()
    player.on_end = over.set                                                  # its last word (join() and is_alive() are broken
    player.stop()                                                             # by its ``_stop`` before Python 3.13)
    assert over.wait(10)


def test_a_picture_of_the_playback_before_is_not_shown(editor, qapp):
    """Stopped and started again with a tool on: what the first player had read is of another part of the picture."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 0.0)
    old = _play(qapp, win)
    late = _picture(win)
    win._stop_player()
    win._set_mode("censor")
    new = _play(qapp, win)
    assert new is not old
    _freeze(new)
    qapp.processEvents()
    before, at = win.preview._img, win.pos
    old.on_frame(3.5, late)
    _pump(qapp, lambda: False, 0.2)
    assert win.playing and win.preview._img is before and win.pos == at and win.preview.seen is None


def test_a_still_of_the_playback_before_is_not_shown(editor, qapp, slow):
    win = editor()
    _look(qapp, win, [Part(1, 1, hold=2.0, zoom=FIXED), Part(0, 4, zoom=FIXED)], 0.0)
    _hold(win, slow)
    win.toggle_play()                                                         # its picture is being read
    assert win.player is not None and not win.player.stopped
    first = win.player
    real = win.bridge.played.emit
    sent = []
    win.bridge.played.emit = lambda *a: sent.append(a)
    slow.set()
    assert _pump(qapp, lambda: sent, 10)
    win.bridge.played.emit = real
    win._stop_player()
    win._set_mode("censor")
    win.toggle_play()
    assert win.player is not first
    before = win.preview._img
    qapp.processEvents()
    win.bridge.clear()
    real(*sent[0])
    win.bridge.drain()
    assert win.preview._img is before


def test_the_thread_that_reads_a_still_holds_nothing_of_qt(editor, qapp, slow):
    """It may be the last to let go of what it holds, while the window is closed. A slot of a plain object would be
    disconnected there and then: PySide holds a lock of Qt and waits for the GIL, the window being deleted holds the GIL
    and waits for that lock – the editor froze, or the program ended (Linux and Windows)."""
    import weakref

    from PySide6.QtCore import QObject
    win = editor()
    _look(qapp, win, [Part(1, 1, hold=2.0), Part(0, 4)], 0.0)
    _hold(win, slow)
    win.toggle_play()
    reader, = (t for t in threading.enumerate() if t.name == "clip-still")
    held = [c.cell_contents for c in reader._target.__closure__]
    assert any(h is win.player for h in held)
    for h in held:
        assert not isinstance(h, QObject)
        assert not any(isinstance(v, QObject) for v in getattr(h, "__dict__", {}).values()), type(h)
    assert weakref.getweakrefcount(win.player) == 0                           # PySide's own, for a slot: none of its methods is one


def test_stills_in_a_row_are_played_one_after_the_other(editor, qapp):
    win = editor()
    _look(qapp, win, [Part(1, 1, hold=0.4), Part(2, 2, hold=0.4), Part(0, 1)], 0.0)
    win.toggle_play()
    first = win.player
    assert _pump(qapp, lambda: win.player is not None and win.player is not first, 20)
    assert first.stopped and win.playing and win.pos > 0.39 and win._hold_timer.isActive()
    assert _pump(qapp, lambda: win.pos > 0.9, 20)                             # and on into the clip after them
    win._stop_player()
    at = win.pos
    _pump(qapp, lambda: False, 0.2)
    assert not win._hold_timer.isActive() and win.pos == at


def test_a_player_says_what_it_was_started_with(editor, qapp):
    """The part of the picture is the one its filters leave, whatever the tools say by the time it is read."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 0.0)
    pl = _play(qapp, win)
    seen, late = win.preview.seen, _picture(win)
    assert seen == pytest.approx(FIXED[0], abs=0.01)
    _freeze(pl)
    qapp.processEvents()
    win.preview.whole = True
    pl.on_frame(1.0, late)
    _pump(qapp, lambda: False, 0.2)
    assert win.playing and win.preview.seen == seen


# ------------------------------------------------------------------ „Verstanden“
@pytest.mark.parametrize("how", ["taken back", "kept"])
def test_the_answer_goes_with_the_next_save(editor, qapp, reg, tmp_path, how):
    """Autosave off, „Verstanden“ with a change that is not in the project: it is written with Ctrl+S – also when the change
    was taken back before and nothing else is new."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 30), "no hint"
    win._fx_set(0, None, color=(0.1, 1.0, 1.0))
    win.notice.choose("ok")
    if how == "taken back":
        win.undo()
    win.save_project()
    assert reg.wait_idle(20)
    with open(file, encoding="utf-8") as fh:
        data = json.load(fh)
    assert data.get("boxes_checked") is True and bool(data["parts"][0][3].get("color")) == (how == "kept")
    editor.close(win)
    win = editor(path, autosave=False)
    _pump(qapp, lambda: False, 1.0)
    assert not _hint(win)


def test_without_an_answer_a_save_of_nothing_writes_nothing(editor, qapp, reg, tmp_path):
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 30), "no hint"
    win._fx_set(0, None, color=(0.1, 1.0, 1.0))
    win.undo()
    win.save_project()
    assert reg.wait_idle(20)
    with open(file, encoding="utf-8") as fh:
        assert not json.load(fh).get("boxes_checked")


def test_the_answer_waits_for_a_save_that_failed(editor, qapp, reg, tmp_path):
    """The file could not be written: the next save says it again – also when nothing else is new."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 30), "no hint"

    def broken(_slot, _step):
        raise OSError("the drive")
    reg.hook = broken
    win.notice.choose("ok")
    assert _pump(qapp, lambda: win._slot.retry_at is not None and win._slot.in_flight is None, 10)
    reg.hook = None
    win.save_project()
    assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq, 20)
    with open(file, encoding="utf-8") as fh:
        assert json.load(fh).get("boxes_checked") is True
    win.save_project()
    assert win._manual_seq is None and win._check_open is None                # once is enough


def test_quitting_ends_though_the_project_file_cannot_be_written(editor, qapp, reg, tmp_path, monkeypatch):
    """„Verstanden“ is in a local copy, the project file stays locked: quitting asks again once all is safe – and then it is."""
    from types import SimpleNamespace
    from fogscout import app_recordings, projectsave
    path, _file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path, autosave=True)
    assert _pump(qapp, lambda: _hint(win), 30), "no hint"

    def broken(_slot, _step):
        raise OSError("the drive")
    reg.hook = broken
    win.notice.choose("ok")
    assert _pump(qapp, lambda: win._slot.retry_at is not None and win._slot.in_flight is None, 10)
    monkeypatch.setattr(projectsave, "_REGISTRY", [reg])
    app = SimpleNamespace(_editors=lambda: [win])

    def secure(flush):
        return app_recordings.RecordingsTab._editors_secure(app, flush=flush)
    rounds = 0
    while not secure(True) and rounds < 5:                                    # App.quit: asked again after each wait
        rounds += 1
        assert _pump(qapp, lambda: secure(False), 10), "not safe"
    assert rounds < 5
    seq = win._slot.latest_seq
    win.save_project()                                                        # Ctrl+S is still an attempt of its own
    assert win._slot.latest_seq > seq
    reg.hook = None


# ------------------------------------------------------------------ the second is the one of the picture on the screen
def _timed(win, window=()):
    win.preview.set_boxes([[*AROUND, *window]])
    win.preview.selected = 0


def test_from_here_and_until_here_mean_the_picture_on_the_screen(editor, qapp, slow):
    """The playhead is at 3.5 s, its picture is still being read: the one of 1 s is what the user sees."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 1.0)
    _timed(win, (0.0, 2.0))
    _hold(win, slow)
    win.goto(3.5)
    assert zoomed._where(zoomed._drawn(win), GREEN) is None                   # hidden at 1 s, so hidden on its picture
    _timed(win, (3.0, 4.0))
    assert zoomed._where(zoomed._drawn(win), GREEN)                           # and bare where the clip shows it
    _timed(win)
    win.box_from_here()
    assert win.preview.boxes[0][4] == 1.0
    _timed(win)
    win.box_until_here()
    assert win.preview.boxes[0][4:] == [0.0, 1.0]
    slow.set()
    _still(qapp, win)
    assert zoomed._where(zoomed._drawn(win), GREEN)
    win.box_from_here()
    assert win.preview.boxes[0][4] == 3.5


def test_a_drawing_is_shown_with_the_picture_it_belongs_to(editor, qapp, slow, tmp_path):
    win = _two(editor, qapp, tmp_path)
    _rect(qapp, win)
    _over_the_mark(win, 14)
    _hold(win, slow)
    win.goto(2.5)                                                             # the other recording
    assert len(win.preview._shown_shapes()) == 1
    slow.set()
    _still(qapp, win)
    assert win.preview._shown_shapes() == []


def test_a_key_picture_has_its_own_second(editor, qapp, slow):
    """A jump shows the small key picture before the moment at once."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 0.5)
    assert _pump(qapp, lambda: len(win._key_times) >= 4, 20)
    keys = list(win._key_times), list(win._key_pics)
    _rect(qapp, win)
    _timed(win, (3.4, 4.0))
    _hold(win, slow)
    win._key_times, win._key_pics = keys
    win.goto(3.5)
    assert win._key_shown == 3.5 and win.preview.shown.t == pytest.approx(3.0, abs=0.01)
    assert not win.preview._box_on(win.preview.boxes[0])
    _timed(win)
    win.box_from_here()
    assert win.preview.boxes[0][4] == pytest.approx(3.0, abs=0.01)
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
    _over_the_mark(win, 14)
    assert win.preview.shapes[0].t0 == pytest.approx(3.0, abs=0.01)
    slow.set()
    _still(qapp, win)
    assert win.preview.shown.t == 3.5


def test_with_a_second_not_known_the_tools_wait(editor, qapp, monkeypatch):
    """The first quick look at a moment is some key picture before it."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 0.5)
    _rect(qapp, win)
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
    _timed(win)
    _over_the_mark(win, 30)
    drawn = win.preview.shapes[0]
    assert drawn.t0 == 0.5
    go, real = threading.Event(), clipedit.frames_from

    def later(*a, **k):
        assert go.wait(30)
        return real(*a, **k)
    monkeypatch.setattr(clipedit, "frames_from", later)
    before = win.preview._img
    with win._frames_lock, win._key_lock:
        win._frames.clear()
        win._key_times, win._key_pics = [], []
    try:
        win._scrub_edge(2.5)
        assert _pump(qapp, lambda: win.preview._img is not before, 10)
        assert win.preview.shown.t is None
        win.box_from_here()
        win.box_until_here()
        assert len(win.preview.boxes[0]) == 4
        _over_the_mark(win, 14)
        assert len(win.preview.shapes) == 1
        win.preview.shape_sel = 0
        win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(3.0))
        win._draw_when(0)
        assert (drawn.t0, drawn.t1) == (0.5, 1.5)
        _timed(win, (0.0, 0.1))
        assert win.preview._box_on(win.preview.boxes[0])                      # in doubt it is drawn
    finally:
        go.set()
    _still(qapp, win)
    _timed(win)
    win.box_from_here()
    win._draw_when(0)
    assert win.preview.boxes[0][4] == 2.5 and (drawn.t0, drawn.t1) == (2.5, 4.0)


# ------------------------------------------------------------------ the picture lies elsewhere while a box is dragged
@pytest.mark.parametrize("what", ["move", "resize", "new"])
def test_a_drag_ends_when_the_whole_picture_comes(editor, qapp, slow, what):
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    win.preview.set_boxes([] if what == "new" else [AROUND])
    _hold(win, slow)
    win._set_mode("censor")
    qapp.processEvents()
    assert win.preview.seen is not None                                       # still the zoomed one
    r = win.preview._box_rect(AROUND)
    a = QPoint(round(r.right()), round(r.bottom())) if what == "resize" else r.center().toPoint()
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(win.preview, a + QPoint(3, 3))
    assert win.preview._drag is not None and win.preview._drag[0] == what
    slow.set()
    _still(qapp, win)
    assert win.preview.seen is None and win.preview._drag is None
    QTest.mouseMove(win.preview, a + QPoint(12, 6))
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, a + QPoint(12, 6))
    assert win.preview.boxes == ([] if what == "new" else [AROUND])


def test_a_drag_goes_on_when_the_next_picture_lies_where_the_one_before_did(editor, qapp, slow):
    win = editor()
    _look(qapp, win, [Part(0, 4)], 2.0)
    win.preview.set_boxes([AROUND])
    win._set_mode("censor")
    _hold(win, slow)
    win.goto(3.0)
    a = win.preview._box_rect(AROUND).center().toPoint()
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(win.preview, a + QPoint(5, 0))
    slow.set()
    _still(qapp, win)
    QTest.mouseMove(win.preview, a + QPoint(30, 0))
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, a + QPoint(30, 0))
    assert win.preview.boxes[0][0] > AROUND[0] + 0.02


# ------------------------------------------------------------------ a still and a box from its second on
def _reopened(parts, boxes):
    """As a project file keeps them."""
    state = project.EditState(parts, boxes=boxes, censor_on=True)
    data = json.loads(json.dumps(project.to_dict2(project.content_dict(state), project.new_id(), {}, {"seq": 1}, None)))
    state = project.validate(data, 60.0, [Part(0, 60)])[0]
    return state.parts, state.boxes


@pytest.mark.parametrize("fps", [30.0, 60.0, 50.0, 60000 / 1001])
@pytest.mark.parametrize("how", ["from here", "until here"])
def test_a_box_set_on_a_still_reaches_it_in_the_opened_project_too(fps, how):
    lost = []
    for n in range(1, int(20 * fps)):
        t = n / fps
        parts, i = sequence.insert_hold([Part(0, 60)], t, 2.0)
        at = parts[i].start
        box = [0.1, 0.1, 0.2, 0.2, *((at, 60.0) if how == "from here" else (0.0, at))]
        saved, boxes = _reopened(parts, [box])
        still = next(p for p in saved if p.hold > 0)
        if not clipedit.boxes_in([box], at, at, still=True, fps=fps) \
                or not clipedit.boxes_in(boxes, still.start, still.end, still=True, fps=fps):
            lost.append(t)
    assert lost == []


def test_a_box_hides_a_still_as_it_hides_its_picture():
    """Between two frames the later one is held: what hides that one in the running clip hides the still. The one before is
    another picture."""
    box = [0.1, 0.1, 0.2, 0.2, 31 / 30, 5.0]
    assert clipedit.still_hides(box, 1.02) and clipedit.still_hides(box, 31 / 30) and not clipedit.still_hides(box, 1.0)
    box = [0.1, 0.1, 0.2, 0.2, 0.0, 1.0]
    assert clipedit.still_hides(box, 1.0) and not clipedit.still_hides(box, 1.1)
    assert clipedit.still_hides(box[:4], 7.0)


@pytest.mark.parametrize("opened", ["new", "opened again"])
@pytest.mark.parametrize("how", ["from the next", "until the one before"])
@pytest.mark.parametrize("rate", ["30", "50", "60", "30000/1001"])
@pytest.mark.parametrize("ext", ["mp4", "mkv"])
def test_a_still_in_the_clip_is_hidden_as_its_picture_is(tmp_path, ext, rate, how, opened):
    """The clip holds the picture of a whole millisecond, which may be the next one: what is seen there counts. Eight stills
    and a box for each, on its own place, one picture beside."""
    path, out = windowed._numbered(str(tmp_path / f"n.{ext}"), rate, 1.0), str(tmp_path / "o.mp4")
    info = clipedit.probe(path, FF)
    fps, at = info.fps, [5, 7, 8, 11, 13, 14, 17, 20]
    parts = [Part(n / fps, n / fps, hold=0.2) for n in at]
    boxes = [[k / 8, 0.0, 0.125, 0.4, *(((n + 1) / fps, 60.0) if how == "from the next" else (0.0, (n - 1) / fps))]
             for k, n in enumerate(at)]
    if opened == "opened again":
        parts, boxes = _reopened(parts, boxes)
    ok, why = clipedit.export(path, clipedit.Edit(parts), out, "exact", FF, info=info, censor=boxes, censor_style="black")
    assert ok, why
    pictures, each = windowed._pictures(out), max(1, int(round(0.2 * fps)))
    for k, n in enumerate(at):
        img = pictures[k * each + each // 2]
        held, hidden = windowed._number(img), img.getpixel((40 * k + 20, 16)) < 60
        assert held in (n, n + 1)
        begin, end = clipedit.box_hides(boxes[k], fps)
        assert hidden or not begin <= held / fps <= end, (n, held)
        assert hidden == clipedit.still_hides(boxes[k], parts[k].start, fps)          # what the preview asks
        far = [*boxes[k][:4], *(((n + 2) / fps, 60.0) if how == "from the next" else (0.0, (n - 2) / fps))]
        assert not clipedit.still_hides(far, parts[k].start, fps)                      # one too many, never two


@pytest.mark.parametrize("ext", ["mp4", "mkv"])
def test_the_editor_shows_a_box_on_a_still_as_the_clip_has_it(editor, qapp, tmp_path, ext):
    """A box from the next picture on, where the millisecond is the next one's."""
    win, out = editor(windowed._numbered(str(tmp_path / f"n.{ext}"), "30")), str(tmp_path / "o.mp4")
    _look(qapp, win, [Part(5 / 30, 5 / 30, hold=2.0), Part(1, 2)], 0.5)
    win.preview.set_boxes([[0.25, 0.0, 0.25, 0.4, 6 / 30, 2.0]])
    ok, why = clipedit.export(win.path, win.edit_plan(), out, "exact", FF, info=win.info, **win._censor_args())
    assert ok, why
    assert windowed._pictures(out)[15].getpixel((120, 16)) < 60

    def hidden():
        f, img = win.preview.view_rect(), zoomed._drawn(win).convert("L")
        return img.getpixel((round(f.left() + 0.375 * f.width()), round(f.top() + 0.2 * f.height()))) < 60
    assert hidden()
    win.timeline.scrubbed.emit(5 / 30, 0, 2.0)
    _still(qapp, win)
    assert hidden() and win.preview.shown.still


@pytest.mark.parametrize("how", ["its length", "a range"])
def test_the_edge_of_a_still_is_shown_as_the_still(editor, qapp, how):
    """The opened project has its second in milliseconds, the box begins finer: the clip hides it, so does the look at its edge."""
    win = editor()
    _look(qapp, win, [Part(1.033, 1.033, hold=2.0), Part(2, 4)], 3.0)
    _timed(win, (1.033333, 5.0))
    tl = win.timeline
    if how == "its length":
        tl._drag = ("trim_end", 0, list(tl.parts))
        tl._trim_to(0, "trim_end", tl.clip_rect(0).right() - 20)
    else:
        at = tl.clip_rect(0).center()
        tl._drag = ("range", 0.2, 0.2, at.toPoint())
        tl.mouseMoveEvent(QMouseEvent(QMouseEvent.MouseMove, at, tl.mapToGlobal(at), Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
        assert tl._drag[2] > 0.2
    _still(qapp, win)
    assert win.preview.shown.t == 1.033 and zoomed._where(zoomed._drawn(win), GREEN) is None
    tl._drag = None


def test_a_key_picture_that_is_the_still_is_shown_as_the_still(editor, qapp, slow):
    win = editor()
    _look(qapp, win, [Part(1.0, 1.0, hold=2.0), Part(2, 4)], 3.5)
    key = win.preview._img
    _timed(win, (1.0004, 5.0))
    _hold(win, slow)
    with win._key_lock:                                                       # the one at that very second
        raw = io.BytesIO()
        _picture(win).save(raw, "JPEG")
        win._key_times, win._key_pics = [1.0], [raw.getvalue()]
    win.goto(0.5)
    assert win.preview._img is not key and win.preview.shown.t == 1.0 and win.preview.shown.still
    assert win.preview._box_on(win.preview.boxes[0])


def test_a_saved_picture_hides_what_the_box_hides_at_its_own_frame_rate(editor, qapp, monkeypatch):
    win = editor()
    asked, real = [], clipedit.boxes_in
    monkeypatch.setattr(clipedit, "boxes_in", lambda *a, **k: asked.append(k) or real(*a, **k))
    monkeypatch.setattr(win.info, "fps", 60.0)
    win.save_still(1.0)
    assert asked == [{"still": True, "fps": 60.0}]
    assert _pump(qapp, lambda: win._last_out, 20)


@pytest.mark.parametrize("held", [False, True])
def test_a_saved_picture_is_the_one_on_the_screen(editor, qapp, tmp_path, held):
    """5/30 s of an .mp4: the export's whole milliseconds are the next picture there – of a still that one is shown."""
    from PIL import Image
    win, part = editor(windowed._numbered(str(tmp_path / "n.mp4"), "30")), Part(5 / 30, 5 / 30, hold=1.0) if held else Part(0, 2)
    _look(qapp, win, [part], 0.5 if held else 5 / 30)
    win._censor_on = False                                                    # on, without a box, it asks first
    _still(qapp, win)
    win.save_still(5 / 30, part)
    assert _pump(qapp, lambda: win._last_out, 20)
    with Image.open(win._last_out) as img:
        assert windowed._number(img.convert("RGB")) == windowed._number(_picture(win)) == 5 + held


@pytest.mark.parametrize("at, begin", [(1.033, 1.03333), (1.02, 1.03333), (1.067, 1.06667), (1.0, 1.03333)])
def test_the_preview_and_the_clip_hide_the_same_on_a_still(editor, qapp, tmp_path, monkeypatch, at, begin):
    win = editor()
    _look(qapp, win, [Part(at, at, hold=2.0), Part(2, 4)], 0.5)
    _timed(win, (begin, 1.5))
    _still(qapp, win)
    bare = at == 1.0
    assert bool(zoomed._where(zoomed._drawn(win), GREEN)) == bare
    assert bool(zoomed._where(zoomed._export(win, tmp_path, [1.0])[0], GREEN)) == bare
    first, show = [], win._show_played                                        # and while it is played: as its picture comes, for
    monkeypatch.setattr(win, "_show_played", lambda *a: (show(*a), first or first.append((win.preview.shown, zoomed._drawn(win)))))
    win.toggle_play()                                                         # on a busy computer the next part is on by the next look
    assert _pump(qapp, lambda: first, 20)
    shown, drawn = first[0]
    assert shown.still and shown.head is not None and bool(zoomed._where(drawn, GREEN)) == bare
    win._stop_player()


def test_a_picture_asked_for_before_the_playback_is_not_shown_after_it(editor, qapp, monkeypatch):
    """Read, but on its way for as long as the playback takes: after the pause it is an old one."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 1.0)
    read, go, real = threading.Event(), threading.Event(), clipedit.frames_from

    def late(*a, **k):
        for n, got in enumerate(real(*a, **k)):
            if n == 0 and not go.is_set():
                read.set()
                assert go.wait(60)
            yield got
    _hold(win, threading.Event())
    monkeypatch.setattr(clipedit, "frames_from", late)
    try:
        win.goto(1.2)
        assert _pump(qapp, read.is_set, 20)
        _play(qapp, win)
        assert _pump(qapp, lambda: win.pos > 1.9, 20)
        shown, paint = [], win._paint
        win.toggle_play()                                                     # the pause asks for the playhead's own
        monkeypatch.setattr(win, "_paint", lambda img, path=None, of=None: (shown.append(of.t), paint(img, path, of)))
        at = win._src_pos()
        go.set()
        assert _pump(qapp, lambda: at in shown, 20)
        assert shown == [at] and win.preview.shown.t == at
    finally:
        go.set()
    win.goto(at + 0.1)                                                        # dragging on: every picture counts again
    assert _pump(qapp, lambda: shown[-1] == pytest.approx(at + 0.1), 20)


def test_nor_in_the_small_player(qapp, tmp_path):
    """… whose playback has a view of its own; this one plays nothing (the real one is not for every version of Qt)."""
    from PySide6.QtWidgets import QWidget

    from fogscout import qt_clip

    class View(QWidget):
        def open(self, _path):
            return True

        def nothing(self, *_a):
            pass
        play = pause = set_sound = release = dispose = nothing
    path = _video(str(tmp_path / "a.mkv"))
    win = qt_clip.ClipWindow(path, [], str(tmp_path / "Clips"), sound=False, compact=True, player_only=True)
    try:
        win.resize(640, 480)
        win.show()
        if win.media is not None:
            win.media.dispose()
        win.media = View(win)
        win.goto(1.0)
        assert _pump(qapp, lambda: win.preview.shown is not None and win.preview.shown.t == 1.0, 20)
        old, img = win.preview.shown, win._frames[next(reversed(win._frames))]
        win.toggle_play()
        assert win.playing and win.player is None
        win.toggle_play()
        win.goto(2.0)
        assert _pump(qapp, lambda: win.preview.shown.t == 2.0, 20)
        win._key_shown = None
        win._show_frame(old.t, img, path, old)
        assert win.preview.shown.t == 2.0
    finally:
        win.close()
        qapp.processEvents()


# ------------------------------------------------------------------ the cut changes while it plays
@pytest.mark.parametrize("how", ["menu", "box", "still"])
def test_a_box_after_the_lengths_changed_while_playing(editor, qapp, how):
    """The player goes by the cut it was started with: with other lengths the playhead means another picture than it shows."""
    win = editor()
    parts = [Part(1, 1, hold=1.0), Part(0, 4)] if how == "still" else [Part(0, 4)]
    at = sequence.starts(parts)[len(parts) - 1] + 1.0
    _look(qapp, win, parts, at)
    _timed(win)
    win.preview.selected = 0
    _play(qapp, win)
    assert _pump(qapp, lambda: win.pos > at + 0.6, 20)
    if how == "menu":
        win._timeline_pick("speed", 2.0, 0)
    else:
        win.timeline.select(0)
        choice, value = (win.speed_box, 2.0) if how == "box" else (win.hold_box, 3.0)
        choice.setCurrentIndex(choice.findData(value))
    assert abs(sequence.duration(win.parts) - sequence.duration(parts)) > 0.5
    _pump(qapp, lambda: False, 0.2)
    seen = win.preview.shown.t
    for button in (win.box_from_here, win.box_until_here):
        _timed(win)
        button()
        assert len(win.preview.boxes[0]) == 6 and clipedit.box_active(win.preview.boxes[0], seen), button.__name__


@pytest.mark.parametrize("what", ["move", "resize", "new", "draw"])
@pytest.mark.parametrize("how", ["full", "back", "smaller"])
def test_a_drag_ends_when_the_viewer_changes_its_size(editor, qapp, how, what):
    win = editor()
    win.resize(1300, 800)
    _look(qapp, win, [Part(0, 4)], 1.0)
    if how == "back":
        win.toggle_fullscreen()
        _pump(qapp, lambda: False, 0.4)
    if what == "draw":
        _rect(qapp, win)
    else:
        win._set_mode("censor")
        _still(qapp, win)
    box = [0.3, 0.3, 0.3, 0.3]
    win.preview.set_boxes([] if what == "new" else [box])

    def at(x, y):
        f = win.preview.frame_rect()
        return QPoint(round(f.left() + x * f.width()), round(f.top() + y * f.height()))
    a = at(0.6, 0.6) if what == "resize" else at(0.45, 0.45)
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    assert win.preview.gesture_active()
    was, before = win.preview.size(), [list(b) for b in win.preview.boxes]
    if how == "smaller":
        win.resize(1000, 650)
    else:
        win.toggle_fullscreen()
    assert _pump(qapp, lambda: win.preview.size() != was, 10)
    _pump(qapp, lambda: False, 0.3)
    QTest.mouseMove(win.preview, a + QPoint(40, 0))
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, a + QPoint(40, 0))
    assert win.preview.boxes == before and not win.preview.shapes
    if what == "move":                                                        # the next drag is one again
        _drag(win, at(0.45, 0.45).toTuple(), at(0.55, 0.45).toTuple())
        assert win.preview.boxes[0][0] == pytest.approx(0.4, abs=0.02)


# ------------------------------------------------------------------ the pictures kept for the next look
@pytest.mark.parametrize("at", [1.0004, 0.3004, 5 / 30 + 0.0004])
@pytest.mark.parametrize("ext", ["mp4", "mkv"])
def test_a_box_from_a_kept_picture_on_hides_it(editor, qapp, tmp_path, ext, at):
    path = windowed._numbered(str(tmp_path / f"n.{ext}"), "30")
    win = editor(path)
    _look(qapp, win, [Part(0, 2)], 0.6)
    _timed(win)
    with win._frames_lock:
        win._frames.clear()
    win._last_key = None
    win.goto(at)
    _still(qapp, win)
    win.goto(clipedit.frame_key(at, 30) / 30)                                 # the next picture, kept from the read before
    _still(qapp, win)
    seen = windowed._number(_picture(win))
    win.preview.selected = 0
    win.box_from_here()
    assert clipedit.box_hides(win.preview.boxes[0], 30.0)[0] <= seen / 30


@pytest.mark.parametrize("at", [5 / 30, 7 / 30, 1.0004, 31 / 30 - 0.0004])
@pytest.mark.parametrize("ext", ["mp4", "mkv"])
def test_a_still_shows_the_picture_the_clip_holds(editor, qapp, tmp_path, ext, at):
    """… also right after the pictures around it were read."""
    path, out = windowed._numbered(str(tmp_path / f"n.{ext}"), "30"), str(tmp_path / "o.mp4")
    win, parts = editor(path), [Part(0, 2), Part(at, at, hold=60.0)]         # still played when a busy PC has read it
    _look(qapp, win, parts, at)
    _still(qapp, win)
    win.goto(2.5)
    _still(qapp, win)
    assert clipedit.export(path, clipedit.Edit([Part(at, at, hold=1.0)]), out, "exact", FF)[0]
    held = windowed._number(windowed._pictures(out)[5])
    assert windowed._number(_picture(win)) == held
    win.preview.shown = None                                                  # … and while it is played
    win.toggle_play()
    try:
        assert _pump(qapp, lambda: win.preview.shown is not None, 20) and win.playing
        assert win.preview.shown.still and windowed._number(_picture(win)) == held
    finally:
        win.goto(2.5)
