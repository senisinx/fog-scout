"""FSC-0080 «Nur hier zensieren»: the next new box counts for the marked stretch of the clip and hides there every picture; no other
box is touched, nothing is remembered for the next clip. Compared are the pictures of the finished clip. Generated recordings
with a green name on a pink ground, nothing is sent."""
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import clipedit, hudnames, sequence  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_box_formats as formats  # noqa: E402
import test_censor_zoom as zoom  # noqa: E402
import test_kept_boxes as boxes  # noqa: E402

needs_ffmpeg = boxes.needs_ffmpeg
qapp, reg, editor, settings, opened, video = (boxes.qapp, boxes.reg, boxes.editor, boxes.settings, boxes.opened, formats.video)
ALWAYS = [0.7, 0.1, 0.2, 0.2]


# ------------------------------------------------------------------ the seconds
def test_every_picture_of_the_stretch_is_in_a_window_and_no_other_place_of_the_clip():
    rnd, pad = random.Random(4), 0.07
    for _i in range(300):
        parts = []
        for _j in range(rnd.randint(1, 5)):
            a, src = rnd.uniform(0, 30), rnd.randint(0, 1)
            parts.append(Part(a, a, hold=rnd.uniform(0.2, 2), src=src) if rnd.random() < 0.2 else
                         Part(a, a + rnd.uniform(0.2, 9), rnd.choice([0.5, 1.0, 4.0]), reverse=rnd.random() < 0.3, src=src))
        total = sequence.duration(parts)
        a, b = sorted(rnd.uniform(0, total) for _j in range(2))
        got = sequence.windows(parts, a, b, pad)
        seen = [(parts[i].src, s) for i, s in (sequence.source_at(parts, a + (b - a) * k / 1500) for k in range(1501))]     # (a clip may be 0.05 s)
        for src, s in seen:
            assert any(w == src and lo <= s <= hi for w, lo, hi in got)
        for k in range(61):
            i, s = sequence.source_at(parts, total * k / 60)
            if any(lo + 4.2 * pad < s < hi - 4.2 * pad for _w, lo, hi in got):
                assert any(abs(s - o) < (b - a) * 4 / 1500 + 4.2 * pad for _w, o in seen), (parts, a, b, s)


def test_what_was_cut_out_in_between_makes_no_second_box():
    parts = [Part(0, 10), Part(20, 30)]
    assert sequence.windows(parts, 5.0, 15.0, 0.1) == [(0, 4.9, 25.1)]
    assert sequence.windows([*parts, Part(12, 14)], 5.0, 15.0, 0.1) == [(0, 4.9, 10.1), (0, 19.9, 25.1)]       # seen elsewhere
    assert sequence.windows([Part(0, 9), Part(3, 8, src=1)], 8.0, 11.0, 0.0) == [(0, 8.0, 9.0), (1, 3.0, 5.0)]
    assert sequence.windows([Part(4, 4, hold=3.0)], 1.0, 2.0, 0.1) == [(0, 3.9, 4.1)]
    assert sequence.windows([Part(0, 8, 2.0, reverse=True)], 1.0, 2.0, 0.1) == [(0, 3.8, 6.2)]


# ------------------------------------------------------------------ in the window
def _here(qapp, win, a, b):
    """«Nur hier zensieren» for the output seconds ``a``..``b``."""
    win.timeline.set_range((a, b))
    win.range_censor()
    zoom._still(qapp, win)


def _bare(win, tmp_path, count=None) -> list:
    """Which pictures of the finished clip show the name."""
    out = str(tmp_path / "here.mp4")
    ok, why = clipedit.export(win._src_path(win.parts[0]), win.edit_plan(), out, "exact", zoom.FF, info=win.info, **win._censor_args())
    assert ok, why
    info = clipedit.probe(out, zoom.FF)
    return [k for k in range(round(info.duration * info.fps) if count is None else count)
            if zoom._where(clipedit.frame_at(out, k / info.fps, info.height, info, zoom.FF), zoom.GREEN) is not None]


@needs_ffmpeg
def test_a_box_drawn_for_a_stretch_hides_it_there_and_only_there(opened, qapp, settings, tmp_path):
    win = opened([ALWAYS])
    before, kept = win._state(), [list(b) for b in boxes._kept(settings)]
    _here(qapp, win, 1.0, 2.0)
    assert win.mode == "censor" and win.page == "censor" and 1.0 <= win.pos <= 2.0 and "0:01.0" in win.status.text()
    assert win.preview.draws and win.tool_btn.isChecked() and win._state() == before
    zoom._drag_over_the_mark(win)
    assert win.preview.boxes[0] == ALWAYS and len(win.preview.boxes) == 2
    assert clipedit.box_window(win.preview.boxes[1]) == pytest.approx((1.0, 2.0), abs=0.15)
    assert win.timeline.range is None and "nur von" in win.status.text()
    assert win.preview.selected == 1                                                        # Entf is for it now
    assert [list(b) for b in boxes._kept(settings)] == kept                                 # nothing for the next clip
    bare = _bare(win, tmp_path)
    assert not {k for k in bare if 30 <= k <= 60} and bare[0] == 0 and {k for k in range(120) if k < 26 or k > 64} <= set(bare)
    win.undo()
    assert win._state() == before
    win.redo()
    win._set_mode("censor")
    win.preview.set_editing(True)
    f = win.preview.view_rect()
    at = [(round(f.x() + v * f.width()), round(f.y() + v * f.height())) for v in (0.05, 0.2)]
    zoom._drag(win, *at)
    assert len(win.preview.boxes) == 3 and len(win.preview.boxes[-1]) == 4                                                  # the one after it as always


@needs_ffmpeg
def test_hiding_comes_on_with_the_box_in_one_step(opened, qapp):
    win = opened()
    win.censor_box.setChecked(False)
    before = win._state()
    _here(qapp, win, 1.0, 2.0)
    assert not win.censor_box.isChecked()
    zoom._drag_over_the_mark(win)
    assert win.censor_box.isChecked() and win._state().censor_on and len(win.preview.boxes[0]) == 6
    win.undo()
    assert win._state() == before


@needs_ffmpeg
@pytest.mark.parametrize("parts", [[Part(0, 4, 2.0)], [Part(0, 4, reverse=True)], [Part(2, 4), Part(0, 2)], [Part(0, 1.5), Part(1, 1, hold=1.0), Part(2, 4)]],
                         ids=["fast", "backwards", "swapped", "still"])
def test_every_picture_of_the_stretch_is_hidden(opened, qapp, tmp_path, parts):
    win = opened()
    zoom._look(qapp, win, parts, 0.5)
    _here(qapp, win, 0.7, 1.7)
    zoom._drag_over_the_mark(win)
    bare = _bare(win, tmp_path)
    assert bare and not {k for k in bare if 0.7 * 30 - 1 < k <= 1.7 * 30}


@needs_ffmpeg
def test_the_buttons_put_theirs_for_the_stretch_too(opened, qapp):
    win = opened()
    _here(qapp, win, 1.0, 2.0)
    win._add_names_box()
    assert len(win.preview.boxes) == 1 and len(win.preview.boxes[0]) == 6
    _here(qapp, win, 3.0, 3.5)                                                              # another stretch: another box
    win._add_names_box()
    assert [round(b[4]) for b in win.preview.boxes] == [1, 3]
    n = len(hudnames.boxes("spectate", (win.info.width, win.info.height)))
    _here(qapp, win, 1.0, 2.0)
    win._add_spectate_boxes()
    assert len(win.preview.boxes) == 2 + n and all(len(b) == 6 for b in win.preview.boxes)
    win.undo()
    assert len(win.preview.boxes) == 2


@needs_ffmpeg
def test_a_box_that_counts_everywhere_stays_one(opened, qapp):
    win = opened()
    win._add_names_box()
    there = [list(b) for b in win.preview.boxes]
    _here(qapp, win, 1.0, 2.0)
    win._add_names_box()
    assert win.preview.boxes == there and "gilt überall" in win.status.text() and win._only is None


@needs_ffmpeg
def test_left_without_a_box_the_next_one_counts_everywhere(opened, qapp):
    win = opened()
    for leave in (win._escape, lambda: win._set_mode("select"), lambda: win.timeline.set_range(None), lambda: win.timeline.set_range((0.5, 3.0))):
        _here(qapp, win, 1.0, 2.0)
        assert win._only is not None
        leave()
        assert win._only is None
        win.preview.boxes = []
        win._add_names_box()
        assert len(win.preview.boxes[0]) == 4
        win.preview.clear_boxes()


@needs_ffmpeg
@pytest.mark.parametrize("on", [0.5, 3.0])
def test_in_a_montage_of_two_formats_the_name_is_hidden_in_both(opened, qapp, video, tmp_path, on):
    """Drawn on the picture of either one, it lies over the same of the game in the other."""
    win = opened(path=video("21:9"))
    win.timeline.dropped.emit(video("16:9"))
    assert zoom._pump(qapp, lambda: len(win.parts) == 2)
    zoom._look(qapp, win, [Part(0, 2), Part(0, 2, src=1)], on)
    win.timeline.set_range((0.0, 4.0))
    win.range_censor()
    zoom._still(qapp, win)
    assert win.pos == on
    shape = "16:9" if on > 2 else "21:9"
    x, y, w, h = formats._at(shape)
    win.preview.add_box([x - 0.01, y - 0.01, w + 0.02, h + 0.02])
    assert len(win.preview.boxes) == 2 and win.preview.boxes[0][:4] != win.preview.boxes[1][:4]
    assert win.preview.selected == (on > 2)                                                 # the one of the picture on display
    out = str(tmp_path / "m.mp4")
    edit = win.edit_plan()
    ok, why = clipedit.export(win.path, edit, out, "exact", zoom.FF, info=win.info, **win._censor_args())
    assert ok, why
    info = clipedit.probe(out, zoom.FF)
    for t in (0.0, 1.0, 1.9, 2.1, 3.0, 3.9):
        assert zoom._where(clipedit.frame_at(out, t, info.height, info, zoom.FF), zoom.GREEN) is None, t
