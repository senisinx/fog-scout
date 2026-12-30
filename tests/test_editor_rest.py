"""FSC-0068: small things of the editor – a tool belongs to the clip and the recording it was opened on, a drawing's time to its
own recording, a picture to the one who plays it, and what is saved by hand is tried at once. Generated recordings, real ffmpeg."""
import json
import threading

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import annotate, clipedit, shorts  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoomed  # noqa: E402
import test_picture_state as state  # noqa: E402
from test_censor_zoom import AROUND, FF, FIXED, _hint, _look, _picture, _project, _pump, _still  # noqa: E402

qapp, reg, editor, slow = zoomed.qapp, zoomed.reg, zoomed.editor, state.slow  # the fixtures
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")


def _zoom_tool(qapp, win, i=0):
    win.timeline.select(i)
    win._refresh()
    list(win.zoom_btns.values())[0].click()
    _still(qapp, win)
    assert win._zoom_edit == (i, 0) and win.preview.crop_edit


def _pull(win):
    f = win.preview.frame_rect()
    state._drag(win, (f.left() + 0.3 * f.width(), f.top() + 0.3 * f.height()),
                (f.left() + 0.6 * f.width(), f.top() + 0.6 * f.height()))


# ------------------------------------------------------------------ the frame of a clip
def test_the_crop_frame_works_after_a_look_at_a_moment_outside_the_clips(editor, qapp):
    win = editor()
    _look(qapp, win, [Part(0, 2, zoom=FIXED)], 1.0)
    win.goto_src(3.5)
    _still(qapp, win)
    assert win.preview.shown.seen is None
    win._set_mode("crop")
    _still(qapp, win)
    win.preview.set_crop((0.0, 0.0, 0.05, 0.05), None)                        # out of the way: a new frame is drawn
    _pull(win)
    assert win.preview.crop[2] > 0.2


def test_the_zoom_frame_ends_where_its_clip_does(editor, qapp):
    win = editor()
    parts = [Part(0, 2, zoom=FIXED), Part(2, 4)]
    _look(qapp, win, parts, 0.5)
    _zoom_tool(qapp, win)
    win.goto(1.5)                                                             # still in that clip
    assert win._zoom_edit == (0, 0)
    win.pos = 3.0                                                             # played on into the next one
    _pull(win)
    assert win.parts == parts and win._zoom_edit == (0, 0)
    win.timeline.seek.emit(3.0)                                               # the ruler
    _still(qapp, win)
    assert win._zoom_edit is None and not win.preview.crop_edit and win.pos == 3.0
    _pull(win)
    assert win.parts == parts


@pytest.mark.parametrize("which", [0, 1])
def test_the_zoom_frame_opens_on_each_clip(editor, qapp, which):
    win = editor()
    _look(qapp, win, [Part(0, 0.7), Part(0.7, 1.4, speed=1.1), Part(1.4, 2.1), Part(3, 3.04)], 0.0)
    for i in range(4):
        win.timeline.select(i)
        win._refresh()
        list(win.zoom_btns.values())[which].click()
        assert win._zoom_edit == (i, which)


def test_the_zoom_frame_waits_on_a_picture_of_another_recording(editor, qapp, tmp_path):
    win = state._two(editor, qapp, tmp_path)
    parts = [Part(0, 2, zoom=FIXED), Part(0, 1, src=1)]
    _look(qapp, win, parts, 0.5)
    _zoom_tool(qapp, win)
    win.goto_src(3.5, 1)                                                      # in no clip
    _still(qapp, win)
    assert win.preview.shown.src == 1
    _pull(win)
    assert win.parts == parts
    win.goto(0.5)
    _still(qapp, win)
    _pull(win)
    assert win.parts[0].zoom != FIXED


# ------------------------------------------------------------------ how long a drawing is shown
def test_a_drawing_gets_no_time_of_another_recording(editor, qapp, tmp_path):
    win = state._two(editor, qapp, tmp_path)
    win.goto(0.5)
    _still(qapp, win)
    win._set_mode("draw")
    win.preview._new_shape(annotate.Shape("rect", [(0.2, 0.2), (0.4, 0.4)]))
    drawn = win.preview.shapes[0]
    assert (drawn.src, drawn.t0) == (0, 0.5)
    win.goto(2.8)                                                             # the other one's 0.8 s
    _still(qapp, win)
    win.preview.shape_sel = 0
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
    assert (drawn.src, drawn.t0, drawn.t1) == (0, 0.5, 3.5)
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(None))       # all the time: that needs none
    assert (win.preview.shapes[0].t0, win.preview.shapes[0].t1) == (None, None)


def test_the_time_chosen_on_a_first_look_counts_once_its_picture_is_there(editor, qapp, monkeypatch):
    win = editor()
    _look(qapp, win, [Part(0, 4)], 0.5)
    win._set_mode("draw")
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
    win.preview._new_shape(annotate.Shape("rect", [(0.2, 0.2), (0.4, 0.4)]))
    win.preview._new_shape(annotate.Shape("rect", [(0.5, 0.5), (0.6, 0.6)]))
    always = win.preview.shapes[1]
    always.t0 = always.t1 = None
    drawn, go, real = win.preview.shapes[0], threading.Event(), clipedit.frames_from

    def later(*a, **k):
        assert go.wait(30)
        return real(*a, **k)
    monkeypatch.setattr(clipedit, "frames_from", later)
    with win._frames_lock, win._key_lock:
        win._frames.clear()
        win._key_times, win._key_pics = [], []
    before = win.preview._img
    try:
        win._scrub_edge(2.5)
        assert _pump(qapp, lambda: win.preview._img is not before, 10) and win.preview.shown.t is None
        assert win.preview._shown_shapes() == [always]                        # when it is shown is not known yet
        win.preview.shape_sel = 0
        win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(3.0))
        assert (drawn.t0, drawn.t1) == (0.5, 1.5)
    finally:
        go.set()
    _still(qapp, win)
    assert (win.preview.shapes[0].t0, win.preview.shapes[0].t1) == (2.5, 4.0)
    win._scrub_edge(1.0)                                                      # once
    _still(qapp, win)
    assert win.preview.shapes[0].t0 == 2.5


# ------------------------------------------------------------------ pictures
@pytest.mark.parametrize("how", ["outside the clips", "an edge"])
def test_the_short_shows_every_moment_in_its_own_form(editor, qapp, how):
    win = editor()
    _look(qapp, win, [Part(0, 2)], 1.0, "pixel")
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win._short_set(shorts.ShortSpec(layout="crop"))
    win.short_view_box.setChecked(True)
    _still(qapp, win)
    before = _picture(win)
    if how == "an edge":
        win._scrub_edge(3.0)
    else:
        win.goto_src(3.0)
    _still(qapp, win)
    after = _picture(win)
    assert after.size == before.size and win.preview.shown.short
    real = clipedit.frame_at(win.path, 3.0, clipedit.PREVIEW_H, win.info, FF, vf=win._short_vf(), size=win._play_size())
    small = [p.convert("L").resize((27, 48)).tobytes() for p in (after, real)]
    assert max(abs(a - b) for a, b in zip(*small)) < 12


def test_a_late_picture_of_the_player_before_takes_the_place_of_none(editor, qapp, slow):
    win = editor()
    _look(qapp, win, [Part(1, 1, hold=2.0), Part(0, 4)], 0.0)
    state._hold(win, slow)
    win.toggle_play()
    before = win.player
    win._stop_player()
    win.toggle_play()
    img = _picture(win)
    red = img.copy()
    red.paste((255, 0, 0), (0, 0, *img.size))
    win.bridge.drain()
    win.bridge.played.emit(win.player, 1.0, red, win.path, None)
    win.bridge.played.emit(before, 1.0, img, win.path, None)                  # both before the window looks again
    win.bridge.drain()
    assert _picture(win).getpixel((5, 5)) == (255, 0, 0)


def test_the_picture_a_still_holds_is_read_once(editor, qapp, monkeypatch):
    win = editor()
    _look(qapp, win, [Part(1, 1, hold=2.0), Part(2, 2, hold=2.0), Part(0, 1)], 0.2)
    read, real = [], clipedit.frame_at

    def count(path, t, *a, **k):
        if k.get("held"):
            read.append(t)
        return real(path, t, *a, **k)
    monkeypatch.setattr(clipedit, "frame_at", count)
    first = _picture(win).tobytes()
    for at in (0.6, 1.1, 1.7):
        win.goto(at)
        _still(qapp, win, 0.1)
    assert read == [] and _picture(win).tobytes() == first and win.preview.shown.still
    win.goto(2.5)                                                             # the next one
    _still(qapp, win)
    assert read == [2]
    win._fx_set(1, None, color=(0.2, 1.0, 1.0))                               # … which looks otherwise now
    win.goto(2.6)
    _still(qapp, win)
    assert read == [2, 2] and _picture(win).tobytes() != first
    win.goto(0.5)                                                             # one is kept, not all of them
    _still(qapp, win)
    assert read == [2, 2, 1] and _picture(win).tobytes() == first


# ------------------------------------------------------------------ saving
def _broken(_slot, _step):
    raise OSError("the drive")


def test_saving_by_hand_is_tried_at_once_after_one_that_failed(editor, qapp, reg, tmp_path):
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4)], [])
    win = editor(path, autosave=False)
    win._fx_set(0, None, color=(0.1, 1.0, 1.0))
    reg.hook = _broken
    win.save_project()
    assert _pump(qapp, lambda: win._slot.retry_at is not None and win._slot.in_flight is None, 10)
    reg.hook = None
    win.save_project()
    assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq, 5)          # not in a quarter of a minute
    with open(file, encoding="utf-8") as fh:
        assert json.load(fh)["parts"][0][3].get("color")
    seq = win._slot.latest_seq
    win.save_project()
    assert win._slot.latest_seq == seq                                        # nothing is new, and all is in the file


def test_quitting_ends_the_playback_first(editor, qapp, reg, tmp_path, monkeypatch):
    """The playhead moved on with each round of saving, and each was a new state to save."""
    from types import SimpleNamespace
    from fogscout import app_recordings, projectsave
    path, _file = _project(qapp, editor, tmp_path, [Part(0, 4)], [])
    win = editor(path, autosave=True)
    win.goto(0.0)
    state._play(qapp, win)
    monkeypatch.setattr(projectsave, "_REGISTRY", [reg])
    app_recordings.RecordingsTab._editors_secure(SimpleNamespace(_editors=lambda: [win]), flush=True)
    assert not win.playing and win.player is None


def test_the_answer_in_a_rescue_copy_goes_into_the_project(editor, qapp, reg, tmp_path):
    """„Verstanden“ reached the local copy only: the state taken from there and saved puts it into the file."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    reg.hook = _broken
    win.notice.choose("ok")
    assert _pump(qapp, lambda: win._slot.retry_at is not None and win._slot.in_flight is None and win._slot.rescued_seq, 10)
    with win._slot.cv:
        win._slot.retry_at = win._slot.latest = None                          # the program ended there
        win._slot.written_seq = win._slot.latest_seq = 0
    editor.close(win)
    reg.hook = None
    reg.slots.clear()
    win = editor(path, autosave=False)
    _pump(qapp, lambda: False, 1.0)
    assert not _hint(win) and "Rettungskopie" in win.status.text()
    win.save_project()
    assert _pump(qapp, lambda: win._slot.written_seq >= win._slot.latest_seq, 10)
    with open(file, encoding="utf-8") as fh:
        assert json.load(fh).get("boxes_checked") is True
