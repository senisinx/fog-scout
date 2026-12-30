"""FSC-0080 «Bereich»: a stretch marked on the timeline is cut out, kept alone or gets another tempo – and what was cut off is in no
saved clip, compared picture by picture. Recordings are generated, nothing is sent."""
import bisect
import os
import random
import re
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QContextMenuEvent, QKeyEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from fogscout import annotate, clipedit, musictrack, project, qt_clip, qt_theme, qt_timeline, sequence, shorts  # noqa: E402
from fogscout.clipedit import Edit, Part  # noqa: E402

import test_editor  # noqa: E402
import test_montage  # noqa: E402

qapp, clip, FF = test_montage.qapp, test_editor.clip, test_editor.FF                        # the fixtures
_pump = test_montage._pump
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
FPS = 30.0
MIXED = [Part(0, 4), Part(6, 9, 2.0, reverse=True), Part(9, 9, hold=1.5), Part(2, 5, 0.5, zoom=((0, 0, 1, 1), (0.2, 0.2, 0.5, 0.5))),
         Part(1, 3, src=1)]


# ------------------------------------------------------------------ the arithmetic
def _pictures(parts, a=0.0, b=None, begins=None) -> set:
    """The (recording, number) of the pictures seen from output second ``a`` to ``b`` – looked up moment by moment.
    ``begins`` = when each picture of the file begins, None: on multiples of 1/FPS."""
    b = sequence.duration(parts) if b is None else b
    out, t = set(), a + 1e-4
    while t < b - 1e-4:
        i, src = sequence.source_at(parts, t)
        if parts[i].hold <= 0:
            out.add((parts[i].src, int(src * FPS + 1e-6) if begins is None else max(0, bisect.bisect_right(begins, src + 1e-6) - 1)))
        t += 1 / FPS / 9
    return out


def _written(parts) -> set:
    """… of those the export takes: a picture belongs to a clip when it begins in it."""
    return {(p.src, k) for p in parts if p.hold <= 0 for k in range(0, 400) if p.start - 1e-6 <= k / FPS < p.end - 1e-6}


def _lone(k):
    """The same mixed cut, but every clip from a stretch of its own: a picture is in one clip only."""
    return [Part(0, 4), Part(6, 9, 2.0, reverse=True), Part(9, 9, hold=1.5), Part(10, 13, 0.5), Part(1, 3, src=1)][:k]


def test_a_picture_seen_in_the_stretch_is_not_written_any_more():
    rnd = random.Random(80)
    for _i in range(150):
        parts = _lone(rnd.randint(1, 5))
        a, b = sorted(rnd.uniform(0, sequence.duration(parts)) for _j in range(2))
        if b - a < 0.1:
            continue
        cut, moves = sequence.take_out(parts, a, b, lambda _s: FPS)
        kept, _moves = sequence.keep_only(parts, a, b, lambda _s: FPS)
        assert not _written(cut) & _pictures(parts, a, b), (parts, a, b)
        assert not _written(kept) & (_pictures(parts, 0, a) | _pictures(parts, b)), (parts, a, b)
        lost = _written(parts) - _written(cut) - _pictures(parts, a, b)
        assert len(lost) <= 2 * 4 + 1                                                   # two remnants under 0.1 s, a picture
        assert sequence.duration(cut) == pytest.approx(sum(n for _a, _b, n in moves)) and clipedit.clean_parts(cut) == cut
        assert abs(sequence.duration(cut) - (sequence.duration(parts) - (b - a))) < 0.45                # (0.1 s at half speed: 0.2)


def test_what_is_cut_out_of_the_middle_leaves_both_sides():
    new, moves = sequence.take_out([Part(0, 10)], 4.0, 6.0)
    assert [(round(p.start, 3), round(p.end, 3)) for p in new] == [(0, 3.967), (6, 10)]
    assert sequence.moved(moves, 3.0) == 3.0 and sequence.moved(moves, 5.0) == pytest.approx(3.967, abs=0.001)
    assert sequence.moved(moves, 8.0) == pytest.approx(5.967, abs=0.001) and sequence.moved(moves, 10.0) == pytest.approx(7.967, abs=0.001)
    back, _m = sequence.take_out([Part(0, 10, 2.0, reverse=True)], 1.0, 2.0)                            # plays 10 → 0
    assert [(round(p.start, 3), round(p.end, 3), p.reverse) for p in back] == [(8, 10, True), (0, 5.967, True)]


def test_remnants_and_stills():
    new, _m = sequence.take_out([Part(0, 5), Part(5, 8)], 0.05, 5.0)
    assert new == [Part(5, 8)]                                                          # 0.05 s would not be exported
    new, _m = sequence.take_out([Part(2, 2, hold=3.0)], 1.0, 2.5)
    assert [p.hold for p in new] == [1.0, 0.5]
    new, _m = sequence.keep_only([Part(0, 5), Part(5, 8)], 5.0, 8.0)
    assert new == [Part(5, 8)]                                                          # on the cuts nothing is touched
    assert sequence.take_out([Part(0, 5)], 0.0, 5.0)[0] == []


@pytest.mark.parametrize("reverse", [False, True])
def test_a_zoom_goes_on_where_it_was(reverse):
    zoom = ((0.0, 0.0, 1.0, 1.0), (0.5, 0.5, 0.5, 0.5))
    p = Part(0, 10, zoom=zoom, reverse=reverse)
    for new in (sequence.take_out([p], 2.5, 7.5)[0], [q for q in sequence.range_speed([p], 2.5, 7.5, 2.0)[0] if q.speed == 1.0]):
        assert new[0].zoom[0] == zoom[0] and new[1].zoom[1] == zoom[1]
        assert new[0].zoom[1] == pytest.approx((0.125, 0.125, 0.875, 0.875), abs=0.002)
        assert new[1].zoom[0] == pytest.approx((0.375, 0.375, 0.625, 0.625), abs=0.002)


def test_another_tempo_loses_nothing():
    rnd = random.Random(81)
    for _i in range(150):
        a, b = sorted(rnd.uniform(0, sequence.duration(MIXED)) for _j in range(2))
        new, moves = sequence.range_speed(MIXED, a, b, 4.0)
        assert sum(p.end - p.start for p in new) == pytest.approx(sum(p.end - p.start for p in MIXED))
        assert [p.hold for p in new if p.hold] == [1.5] and clipedit.clean_parts(new) == new
        assert sequence.duration(new) == pytest.approx(sequence.moved(moves, sequence.duration(MIXED)))
        assert sum(b - a for a, b, _n in moves) == pytest.approx(sequence.duration(MIXED))
    new, moves = sequence.range_speed([Part(0, 10)], 2.0, 6.0, 2.0)
    assert new == [Part(0, 2), Part(2, 6, 2.0), Part(6, 10)] and sequence.moved(moves, 4.0) == 3.0 and sequence.moved(moves, 8.0) == 6.0
    assert sequence.range_speed([Part(0, 10)], 0.04, 9.95, 2.0)[0] == [Part(0, 10, 2.0)]                # no remnants


def test_the_subtitles_move_along():
    parts, spans = [Part(0, 10)], [(1.0, 2.0), (3.0, 5.0), (4.2, 5.8), (5.0, 7.0), (8.0, 9.0), (12.0, 13.0)]
    _new, moves = sequence.take_out(parts, 4.0, 6.0)
    got = sequence.move_spans(moves, 10.0, spans)
    assert got[2] is None and [g for g in got if g] == [pytest.approx(s, abs=0.04) for s in ((1, 2), (3, 4), (4, 5), (6, 7), (10, 11))]
    _new, moves = sequence.range_speed(parts, 4.0, 6.0, 4.0)
    got = sequence.move_spans(moves, 10.0, [*spans, (4.0, 4.3)])
    assert None not in got and got[2] == pytest.approx((4.05, 4.45)) and got[4] == pytest.approx((6.5, 7.5))
    assert got[-1] == pytest.approx((4.0, 4.075))


# ------------------------------------------------------------------ in the window
@pytest.fixture
def win(qapp, clip, tmp_path):
    w = test_editor._window(qapp, clip, tmp_path, marks=[3.0])
    w.goto(5.0)
    yield w
    w._closing_asked = True
    w.close()


def _drag(win, a, b, held=Qt.ShiftModifier, y=None, release=True):
    """The mouse along the timeline from output second ``a`` to ``b``."""
    tl = win.timeline
    y = round(tl._v_rect().center().y()) if y is None else y
    p, q = (QPoint(round(tl._x(t)), y) for t in (a, b))
    win._menu = None
    QTest.mousePress(tl, Qt.LeftButton, held, p)
    QTest.mouseMove(tl, (p + q) / 2)
    QTest.mouseMove(tl, q)
    if release:
        QTest.mouseRelease(tl, Qt.LeftButton, held, q)


def _lines(menu) -> dict:
    return {a.text(): a for a in menu.actions() if a.text()}


def _mark(win, a, b):
    _drag(win, a, b)
    win._menu.close()
    assert win.timeline.range == pytest.approx((a, b), abs=0.1)


def _key(win, key):
    win.keyPressEvent(QKeyEvent(QKeyEvent.Type.KeyPress, key, Qt.NoModifier))


@needs_ffmpeg
def test_with_the_button_a_drag_marks_a_stretch_and_the_menu_cuts_it_out(win):
    total, before = win.timeline.total(), win._state()
    win.tl_range_btn.click()
    assert win.timeline.marking and win.timeline.range is None
    _drag(win, 2.0, 6.0, held=Qt.NoModifier)
    assert not win.tl_range_btn.isChecked() and not win.timeline.marking                    # for one drag
    assert not win.status.text()                                                            # … and its hint goes with it
    assert win.timeline.range == pytest.approx((2.0, 6.0), abs=0.1) and win.timeline.selection is None
    assert list(_lines(win._menu)) == ["Rausschneiden", "Nur das behalten", "Nur hier zensieren", "Tempo ändern"]
    assert win._state() == before and not win.history.can_undo()                            # marking changes nothing
    win._menu.close()
    _lines(win._menu)["Rausschneiden"].trigger()
    assert len(win.parts) == 2 and win.timeline.total() == pytest.approx(total - 4, abs=0.15)
    assert win.timeline.range is None and win.pos == pytest.approx(2.0, abs=0.1)
    win.undo()
    assert win._state() == before
    win.redo()
    assert len(win.parts) == 2


@needs_ffmpeg
def test_with_shift_it_goes_without_the_button_and_the_other_two_lines_work(win):
    _drag(win, 6.0, 2.0)                                                                    # also from right to left
    assert win.timeline.range == pytest.approx((2.0, 6.0), abs=0.1)
    win._menu.close()
    _lines(win._menu)["Nur das behalten"].trigger()
    assert len(win.parts) == 1 and win.timeline.total() == pytest.approx(4.0, abs=0.15)
    win.undo()
    _drag(win, 2.0, 6.0)
    win._menu.close()
    tempo = _lines(win._menu)["Tempo ändern"].menu()
    assert [a.text() for a in tempo.actions() if a.isChecked()] == [win.speed_box.itemText(win.speed_box.findData(1.0))]
    _lines(tempo)[win.speed_box.itemText(win.speed_box.findData(2.0))].trigger()
    assert [p.speed for p in win.parts] == [1.0, 2.0, 1.0]
    win.undo()
    assert len(win.parts) == 1


@needs_ffmpeg
def test_a_click_with_shift_stays_a_click(win):
    tl = win.timeline
    QTest.mouseClick(tl, Qt.LeftButton, Qt.ShiftModifier, QPoint(round(tl._x(7.0)), round(tl._v_rect().center().y())))
    assert tl.range is None and tl.selection == 0 and win.pos == pytest.approx(7.0, abs=0.05)


@needs_ffmpeg
def test_the_edges_take_hold_of_cuts_marks_and_the_playhead(win):
    tl = win.timeline
    win.goto(6.0)
    win.split_at_playhead()
    win.goto(8.0)
    off = (qt_timeline.SNAP_PX - 2) / tl.scale
    _drag(win, 3.0 + off, 6.0 - off)
    assert tl.range == (3.0, 6.0)                                                           # an F8 mark, a cut
    win._menu.close()
    _drag(win, 6.0 + off, 8.0 + off)
    assert tl.range == (6.0, 8.0)                                                           # a cut, the playhead
    win._menu.close()
    win.range_cut()
    assert win.parts[0] == Part(0, 6)                                                       # nothing of the clip before


@needs_ffmpeg
def test_it_may_begin_right_at_the_playhead(win):
    win.goto(5.0)
    _drag(win, 5.0, 7.0)
    assert win.timeline.range == pytest.approx((5.0, 7.0), abs=0.1) and win.timeline.range[0] == 5.0 and win.pos == 5.0


@needs_ffmpeg
def test_del_cuts_the_marked_stretch_and_without_one_what_it_always_did(win, qapp):
    win.goto(5.0)
    win.split_at_playhead()
    _mark(win, 1.0, 3.0)
    assert win.tl_delete_btn.isEnabled()
    _key(win, Qt.Key_Delete)
    assert len(win.parts) == 3
    win.undo()
    tl = win.timeline
    for leave in (lambda: _key(win, Qt.Key_Escape), lambda: tl.select(None) or QTest.mouseClick(
            tl, Qt.LeftButton, Qt.NoModifier, QPoint(round(tl._x(4.0)), round(tl._v_rect().center().y())))):
        _mark(win, 1.0, 3.0)
        leave()
        assert tl.range is None
        tl.select(None)
        _key(win, Qt.Key_Delete)                                                            # nothing is marked: nothing goes
        assert len(win.parts) == 2
        tl.select(1)
        _key(win, Qt.Key_Delete)
        assert len(win.parts) == 1 and win.parts[0].end == pytest.approx(5.0)
        win.undo()


@needs_ffmpeg
def test_del_means_the_drawing_again_once_the_stretch_is_left(win):
    win.goto(5.0)
    win.preview.put_shape(annotate.Shape("rect", [(0.3, 0.3), (0.6, 0.6)]), 0)
    win.preview.mark_shape(0)
    assert win.preview.shape_marked() is not None
    _mark(win, 1.0, 3.0)
    assert win.preview.shape_marked() is None                                               # one thing at a time
    _key(win, Qt.Key_Escape)
    win.preview.mark_shape(0)
    _key(win, Qt.Key_Delete)
    assert not win.preview.shapes and len(win.parts) == 1


@needs_ffmpeg
def test_del_cuts_the_stretch_and_leaves_the_censor_box_marked_before(win):
    win._set_mode("censor")
    win.preview.add_box([0.1, 0.1, 0.2, 0.2])
    win.preview.add_box([0.6, 0.6, 0.2, 0.2])
    assert win.preview.editing and win.preview.selected is not None
    boxes = [list(b) for b in win.preview.boxes]
    _mark(win, 1.0, 3.0)
    assert win.preview.selected is None
    _key(win, Qt.Key_Delete)
    assert len(win.parts) == 2 and [list(b) for b in win.preview.boxes] == boxes


@needs_ffmpeg
def test_del_and_a_change_during_the_drag_take_nothing_with_them(win):
    win.timeline.select(0)
    before = win._state()
    _drag(win, 2.0, 6.0, release=False)
    _key(win, Qt.Key_Delete)
    assert win._state() == before and win.timeline.gesture_active()
    win.timeline.set_parts([Part(0, 1)])                                                    # its seconds are others now
    assert not win.timeline.gesture_active() and win.timeline.range is None


@needs_ffmpeg
def test_a_stretch_over_everything_never_empties_the_timeline(win):
    before = win._state()
    win.timeline.set_range((0.0, win.timeline.total()))
    _key(win, Qt.Key_Delete)
    assert win._state() == before and "mindestens ein Stück" in win.status.text()
    win.timeline.set_range((0.03, win.timeline.total() - 0.03))                             # what is left is too short
    _key(win, Qt.Key_Delete)
    assert win._state() == before
    win.timeline.set_range((0.0, win.timeline.total()))
    win.range_keep()
    assert win.parts == before.parts


@needs_ffmpeg
def test_only_one_thing_is_marked_and_a_change_forgets_the_stretch(win):
    tl = win.timeline
    win._music_set(musictrack.MusicSpec(clips=[musictrack.AudioClip(win.path, 0.0, 0.0, 4.0)]))
    for mark in (lambda: tl.select(0), lambda: tl.select_music(0), lambda: (win.goto(5.0), win.split_at_playhead()), win.undo):
        tl.set_range((1.0, 3.0))
        assert tl.range == (1.0, 3.0) and tl.selection is None and tl.music_sel is None
        mark()
        assert tl.range is None
    tl.set_range((1.0, 3.0))
    win.goto(2.0)                                                                           # looking is no change
    assert tl.range == (1.0, 3.0)


@needs_ffmpeg
def test_a_right_click_in_it_offers_the_same_and_a_stale_menu_does_nothing(win):
    tl = win.timeline
    _mark(win, 1.0, 3.0)
    at = QPoint(round(tl._x(2.0)), round(tl._v_rect().center().y()))
    tl.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Mouse, at, tl.mapToGlobal(at)))
    menu = win._menu
    menu.close()
    assert "Rausschneiden" in _lines(menu) and tl.range is not None
    tl.set_range((4.0, 6.0))
    before = win._state()
    _lines(menu)["Rausschneiden"].trigger()
    assert win._state() == before
    beside = QPoint(round(tl._x(8.0)), at.y())
    tl.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Mouse, beside, tl.mapToGlobal(beside)))
    tl._menu.close()
    assert "Hier teilen" in _lines(tl._menu)


@needs_ffmpeg
def test_esc_lets_go_of_the_drag_and_of_the_button(win):
    _drag(win, 2.0, 6.0, release=False)
    _key(win, Qt.Key_Escape)
    assert win.timeline.range is None and not win.timeline.gesture_active() and win._menu is None
    QTest.mouseRelease(win.timeline, Qt.LeftButton)
    assert win.timeline.range is None and win._menu is None
    win.tl_range_btn.click()
    _key(win, Qt.Key_Escape)
    assert not win.tl_range_btn.isChecked() and not win.timeline.marking


@needs_ffmpeg
def test_subtitles_move_the_music_runs_on_and_it_is_one_step(win):
    win._short = shorts.ShortSpec(subs=[shorts.Sub(1.0, 2.0, "a"), shorts.Sub(3.2, 4.8, "b"), shorts.Sub(7.0, 8.0, "c")])
    win._music_set(musictrack.MusicSpec(clips=[musictrack.AudioClip(win.path, 2.0, 0.0, 6.0)]))
    before, music = win._state(), win._music_state()
    win.timeline.set_range((3.0, 5.0))
    win.range_cut()
    assert [s.text for s in win._short.subs] == ["a", "c"] and win._short.subs[1].t0 == pytest.approx(5.0, abs=0.04)
    assert win.timeline.subs == [(s.t0, s.t1) for s in win._short.subs]
    assert win._music_state() == music and "1" in win.status.text()
    win.undo()
    assert win._state() == before and [s.text for s in win._short.subs] == ["a", "b", "c"]


@needs_ffmpeg
def test_a_still_has_no_tempo(win):
    win.goto(5.0)
    win.insert_hold()
    st, i = sequence.starts(win.parts), next(i for i, p in enumerate(win.parts) if p.hold)
    _drag(win, st[i], st[i + 1])
    win._menu.close()
    assert not _lines(win._menu)["Tempo ändern"].isEnabled()
    before = win._state()
    win.range_tempo(2.0)
    assert win._state() == before


@pytest.mark.parametrize("dark", [True, False])
def test_the_stretch_is_seen_over_the_tracks_of_the_game_only(qapp, dark):
    tl = qt_timeline.SequenceTimeline(dark)
    tl.resize(700, 230)
    tl.set_duration(10.0)
    tl.set_parts([Part(0, 10)])
    tl.set_music([musictrack.AudioClip("m.wav", 0.0, 0.0, 9.0)], {})
    tl.fit()
    plain = tl.grab().toImage()
    tl.set_range((3.0, 6.0))
    marked, k = tl.grab().toImage(), plain.width() / tl.width()

    def changed(t, y):
        x = round(tl._x(t) * k)
        return plain.pixelColor(x, round(y * k)) != marked.pixelColor(x, round(y * k))

    assert changed(4.0, tl._v_rect().center().y()) and changed(4.0, tl._a_rect().center().y())
    assert not changed(7.0, tl._v_rect().center().y()) and not changed(4.0, tl._m_rect().center().y())
    edge = marked.pixelColor(round((tl._x(3.0) + 1) * k), round(tl._v_rect().center().y() * k)).name()
    assert edge == qt_theme.colours(dark)["accent"].lower()


# ------------------------------------------------------------------ what is written
@pytest.fixture(scope="module")
def counted(tmp_path_factory):
    """Recordings whose pictures show their number (eight black or white stripes), stored out of order as a game's are."""
    if FF is None:
        pytest.skip("imageio-ffmpeg not installed")
    out = {}
    for ext in ("mkv", "mp4"):
        out[ext] = str(tmp_path_factory.mktemp("counted") / f"r.{ext}")
        subprocess.run([FF, "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=black:s=128x64:r=30:d=4,geq=lum='16+219*gt(bitand(N,pow(2,floor(X/16))),0)':cb=128:cr=128",
                        "-f", "lavfi", "-i", "sine=duration=4", "-c:v", "libx264", "-qp", "0", "-g", "30", "-bf", "4", "-b_strategy", "0",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", out[ext]], check=True)
    return out


def _begins(path) -> list:
    """When each picture of the file begins. (In an mkv with sound they lie beside the multiples of 1/30 s.)"""
    said = subprocess.run([FF, "-hide_banner", "-i", path, "-map", "0:v", "-vf", "showinfo", "-f", "null", "-"], stderr=subprocess.PIPE,
                          check=True).stderr.decode("utf-8", "replace")
    return [float(t) for t in re.findall(r"pts_time:([\d.]+)", said)]


def _numbers(path) -> list:
    raw = subprocess.run([FF, "-loglevel", "error", "-i", path, "-map", "0:v", "-vf", "extractplanes=y,scale=8:1:flags=area", "-f", "rawvideo",
                          "-pix_fmt", "gray", "-fps_mode", "passthrough", "-"], stdout=subprocess.PIPE, check=True).stdout
    return [sum((v > 125) << bit for bit, v in enumerate(raw[i:i + 8])) for i in range(0, len(raw), 8)]


@needs_ffmpeg
@pytest.mark.parametrize("ext", ["mkv", "mp4"])
@pytest.mark.parametrize("a, b", [(1.35, 4.0), (0.0, 2.0), (0.0, 2 + 1 / 30), (0.0, 2 + 2 / 30), (0.7, 2.31)])
def test_nothing_that_was_cut_off_is_in_a_fast_clip(counted, tmp_path, ext, a, b):
    out = str(tmp_path / "o.mp4")
    ok, why = clipedit.export(counted[ext], Edit([Part(a, b)]), out, "copy", FF)
    assert ok, why
    got = _numbers(out)
    inside = [k for k, t in enumerate(_begins(counted[ext])) if a - 6e-4 <= t < b - 1e-6]
    first, last = inside[0], inside[-1]
    assert first <= min(got) <= first + 1 and max(got) == last, (first, last, got[:3], got[-3:])
    assert got == sorted(got) and len(set(got)) >= last - first


@needs_ffmpeg
@pytest.mark.parametrize("parts, a, b", [([Part(0, 4)], 1.0, 3.0), ([Part(0, 4)], 0.0, 1.31), ([Part(0, 4)], 2.27, 4.0),
                                         ([Part(0, 4, 2.0)], 0.5, 1.2), ([Part(0, 4, reverse=True)], 1.0, 2.13)])
@pytest.mark.parametrize("ext", ["mkv", "mp4"])
def test_a_stretch_that_was_cut_out_is_in_no_format(counted, tmp_path, ext, parts, a, b):
    gone = {k for _s, k in _pictures(parts, a, b, _begins(counted[ext]))}
    new, _m = sequence.take_out(parts, a, b, lambda _s: 30.0)
    for mode in ("copy", "exact"):
        out = str(tmp_path / f"{mode}.mp4")
        ok, why = clipedit.export(counted[ext], Edit(new), out, mode, FF)
        assert ok, why
        got = _numbers(out)
        assert got and not set(got) & gone, (mode, sorted(set(got) & gone))


@needs_ffmpeg
def test_the_whole_recording_is_still_copied_and_so_are_the_clips_around_the_marks(counted, tmp_path, monkeypatch):
    real, modes = clipedit.cut, []
    monkeypatch.setattr(clipedit, "cut", lambda p, s, e, o, mode="copy", *x, **k: modes.append(mode) or real(p, s, e, o, mode, *x, **k))
    info = clipedit.probe(counted["mkv"], FF)
    for part in (Part(0, info.duration), Part(0, info.duration - 0.05), Part(0.05, info.duration)):
        assert clipedit.export(counted["mkv"], Edit([part]), str(tmp_path / "w.mp4"), "copy", FF)[0]
        assert Edit([part]).copies(info.duration) == (modes[-1] == "copy")
    assert modes == ["copy", "exact", "exact"] and not Edit([Part(0, 4)]).copies(0.0)
    assert len(_numbers(str(tmp_path / "w.mp4"))) >= 118
    clipedit.cut_marks(counted["mkv"], [(1.0, 3.0)], str(tmp_path / "marks"), FF)
    assert modes[-1] == "copy"


@needs_ffmpeg
@pytest.mark.parametrize("small", [True, False])
def test_the_window_says_so_before_it_saves(qapp, clip, tmp_path, small):
    from fogscout import qt_editor
    if small:
        w = qt_clip.ClipWindow(clip, [], str(tmp_path / "Clips"), mode="copy", sound=False, compact=True)
    else:
        w = qt_editor.EditorWindow(clip, [], str(tmp_path / "Clips"), mode="copy", sound=False)
    try:
        w.show()
        assert _pump(qapp, lambda: w.info.ok and w.preview._img is not None and getattr(w, "_pstate", "") != "loading")
        words = "gekürzt, wird darum genau geschnitten"
        whole = Edit([Part(0, w.info.duration)])
        for edit, said in ((whole, False), (Edit([Part(0, w.info.duration - 1)]), True), (Edit([Part(1, w.info.duration)]), True), (whole, False)):
            w.edit_plan = lambda e=edit: e
            w._show_size()
            assert (words in w.size_label.text()) == said
    finally:
        w._closing_asked = True
        w.close()


def test_the_right_side_begins_after_a_picture_that_began_before_the_edge():
    """The export is told milliseconds: 2.0004 s went out as 2.000 – with the picture that begins there, seen in the stretch."""
    assert sequence.take_out([Part(0, 4)], 0.0, 2.0004)[0][0].start == pytest.approx(2.001)
    for at in (2.0, 31 / 30, 1.033, 2.5):                                                   # the picture at the playhead stays
        assert sequence.take_out([Part(0, 4)], 0.0, at)[0][0].start == at


@needs_ffmpeg
@pytest.mark.parametrize("ext", ["mkv", "mp4"])
def test_the_picture_before_the_right_side_is_not_written(counted, tmp_path, ext):
    new, _m = sequence.take_out([Part(0, 4)], 0.0, 2.0004)
    out = str(tmp_path / "o.mp4")
    gone = [k for k, t in enumerate(_begins(counted[ext])) if t < 2.0004]
    ok, why = clipedit.export(counted[ext], Edit(new), out, "copy", FF)
    assert ok, why
    assert min(_numbers(out)) == gone[-1] + 1


@needs_ffmpeg
def test_a_still_keeps_its_picture_when_the_clip_before_it_was_shortened(counted, tmp_path):
    """Both are read from one input: its start and the still's second were rounded together, and the next picture was held."""
    out, at = str(tmp_path / "o.mp4"), 31 / 30
    parts, _m = sequence.take_out([Part(0, at), Part(at, at, hold=1.0), Part(at, 3)], 0.0, 5 / 30)
    assert len(parts) == 3 and len(clipedit.source_inputs(parts)) < 3
    ok, why = clipedit.export(counted["mp4"], Edit(parts), out, "exact", FF)
    assert ok, why
    got = _numbers(out)
    held = got.index(31)
    assert sorted(set(got[:held]))[-20:] == list(range(11, 31)) and got[held:held + 32] == [31] * 31 + [32]


@needs_ffmpeg
def test_played_backwards_in_two_tempos_it_does_not_begin_with_the_picture_past_its_end(counted, tmp_path):
    out, end = str(tmp_path / "o.mp4"), 62 / 30                                             # 2.066667 s: rounded it was 2.067
    parts, _m = sequence.range_speed([Part(0, end, reverse=True)], end / 2, end, 2.0)
    assert len(parts) == 2 and len(clipedit.source_inputs(parts)) == 1
    ok, why = clipedit.export(counted["mp4"], Edit(parts), out, "exact", FF)
    assert ok, why
    assert _numbers(out)[0] == max(_numbers(out)) == 61


def test_a_project_keeps_the_end_as_fine_as_the_export_takes_it():
    row = project._part_row(Part(1 / 3, 61 / 60))
    assert row[:2] == pytest.approx([1 / 3, 61 / 60], abs=1e-6)


def test_a_subtitle_made_short_by_a_tempo_is_still_there_after_opening():
    spec = shorts.ShortSpec(subs=[shorts.Sub(4.0, 4.08, "a"), shorts.Sub(5.0, 5.01, "b")])
    assert [(s.t0, s.t1, s.text) for s in shorts.from_dict(shorts.to_dict(spec)).subs] == [(4.0, 4.08, "a"), (5.0, 5.01, "b")]


@needs_ffmpeg
def test_no_subtitle_is_without_length_after_a_tempo(win):
    win._short = shorts.ShortSpec(subs=[shorts.Sub(4.0, 4.01, "a")])
    win.timeline.set_range((3.0, 6.0))
    win.range_tempo(4.0)
    sub = win._short.subs[0]
    assert sub.t1 - sub.t0 >= 0.0099 and shorts.from_dict(shorts.to_dict(win._short)).subs


def test_a_drawing_is_on_its_last_picture_also_where_a_tempo_begins():
    info = clipedit.Info(4.0, 640, 272, 30.0, 0)
    parts, _m = sequence.range_speed([Part(0, 4)], 0.0, 1.0, 2.0)
    g = clipedit.edit_graph(Edit(parts), info, shape_inputs=[(1, 0.0, 1.0)])[0]
    assert g.count("overlay=") == 2                                                         # shown_at takes the last moment in
    assert clipedit.edit_graph(Edit(parts), info, shape_inputs=[(1, 0.0, 0.9)])[0].count("overlay=") == 1


def test_a_small_picture_goes_to_the_cpu_also_when_it_was_only_shortened(tmp_path):
    calls = []

    def run(args):
        calls.append(args)
        return 1, b""

    for w, h, coder in ((100, 180, "libx264"), (1280, 720, "h264_nvenc")):
        clipedit.cut(str(tmp_path / "a.mp4"), 1.0, 3.0, str(tmp_path / "o.mp4"), "exact", "ffmpeg", run=run, info=clipedit.Info(4.0, w, h, 30.0, 1),
                     encoding=clipedit.Encoding(hw="nvenc"))
        assert calls[-1][calls[-1].index("-c:v") + 1] == coder
