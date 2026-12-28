"""FSC-0045: what is drawn in the editor belongs to the picture on the screen – its recording, its second, its part – and not
to what was asked for meanwhile. Reading a picture is held up here, as a slow drive does it. Generated recordings, real
ffmpeg, a drag with the mouse; nothing is sent."""
import json
import threading

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from fogscout import clipedit, shorts  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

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
    win.mode_btns["draw"].setChecked(True)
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
        win.mode_btns["select"].setChecked(True)
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win._short_set(shorts.ShortSpec(layout="crop"))
    win.short_view_box.setChecked(True)
    _still(qapp, win)
    assert win.preview._img.width() < win.preview._img.height()
    _hold(win, slow)
    win.mode_btns[tool].setChecked(True)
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
    win.mode_btns["censor"].setChecked(True)
    _still(qapp, win)
    _hold(win, slow)
    win.mode_btns["crop"].setChecked(True)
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
    win.mode_btns["censor" if tool == "censor" else "draw"].setChecked(True)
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
    win.mode_btns["censor"].setChecked(True)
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
    win.toggle_play()
    assert _pump(qapp, lambda: win.player is not None and getattr(win.player, "pictured", False), 20)
    return win.player


def _freeze(player):
    """It reads nothing more, and playback goes on."""
    player.on_end = lambda: None
    player.stop()
    player.join(10)


def test_a_picture_of_the_playback_before_is_not_shown(editor, qapp):
    """Stopped and started again with a tool on: what the first player had read is of another part of the picture."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 0.0)
    old = _play(qapp, win)
    late = _picture(win)
    win._stop_player()
    win.mode_btns["censor"].setChecked(True)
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
    win.mode_btns["censor"].setChecked(True)
    win.toggle_play()
    assert win.player is not first
    before = win.preview._img
    qapp.processEvents()
    win.bridge.clear()
    real(*sent[0])
    win.bridge.drain()
    assert win.preview._img is before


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
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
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
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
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
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"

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
