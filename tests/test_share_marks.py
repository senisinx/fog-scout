"""FSC-0080 package K: the row of signs above the strip of the small editor and the tiles' player – F8 marks and what the game
showed; a click makes the clip around one. Generated recordings and events."""
import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import moments, obsrec, qt_theme  # noqa: E402

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QEvent, QPoint, Qt  # noqa: E402
from PySide6.QtGui import QColor, QHelpEvent, QImage, QPainter  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QToolTip  # noqa: E402

from fogscout import qt_clip, qt_timeline  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
qapp = zoom.qapp
ROW = qt_clip.Timeline.SIGN_H // 2


@pytest.fixture
def strip(qapp):
    made = []

    def make(seconds, marks=(), game=(), width=1014):
        tl = qt_clip.Timeline()
        tl.set_duration(seconds)
        tl.set_range(0.0, seconds)
        tl.set_signs(marks, game)
        tl.resize(width, tl.minimumHeight())
        tl.show()
        made.append(tl)
        return tl
    yield make
    for tl in made:
        tl.close()


@pytest.fixture(params=[True, False], ids=["tile", "list"])
def shown(request, qapp, tmp_path):
    made = []

    def make(marks=(), events=None, seconds=60):
        path = zoom._video(str(tmp_path / "r.mkv"), size=(160, 90), seconds=seconds)
        if events is not None:
            with open(path + moments.EVENTS_SUFFIX, "w", encoding="utf-8") as fh:
                fh.write(events if isinstance(events, str) else json.dumps({"format": moments.EVENTS_FORMAT, "events": events}))
        win = qt_clip.ClipWindow(path, list(marks), str(tmp_path / "Clips"), sound=False, player_only=request.param)
        win.resize(900, 760)
        win.show()
        made.append(win)
        assert zoom._pump(qapp, lambda: win.preview._img is not None, 30)
        return win
    yield make
    for win in made:
        win.close()


def _click(tl, t, y=ROW):
    QTest.mouseClick(tl, Qt.LeftButton, Qt.NoModifier, QPoint(round(tl._x(t)), y))


@needs_ffmpeg
def test_a_click_makes_the_clip_around_the_sign(shown):
    win = shown(marks=[5.0], events=[[30.0, "hook", 2], [57.0, "chase", 0]])
    tl = win.timeline
    assert [[h[1] for h in hits] for _x, hits in tl.signs()] == [["mark"], ["hook"], ["chase"]]
    for t, want in ((30.0, (10.0, 40.0)), (5.0, (0.0, 15.0)), (57.0, (37.0, 60.0))):           # never beyond the recording
        _click(tl, t)
        assert (tl.start, tl.end) == pytest.approx(want, abs=0.05) and tl.pos == tl.start
    assert "0:37" in win.range_label.text()
    assert win.edit_plan().seconds() == pytest.approx(23.0, abs=0.05)


@needs_ffmpeg
@pytest.mark.parametrize("events", [None, "{", "[]", json.dumps({"format": "x", "events": [[1, "hook", 1]]}),
                                    [["a", "hook", 1], [3.0, "weg", 1], [4.0, ["hook"], 1], [5.0, {}, 1]]],
                         ids=["none", "broken", "a list", "another", "unknown"])
def test_without_a_file_of_events_only_the_marks_are_there(shown, events):
    win = shown(marks=[10.0], events=events, seconds=30)
    assert [hits for _x, hits in win.timeline.signs()] == [[(10.0, "mark", 0)]]


@needs_ffmpeg
def test_a_clip_without_any_has_no_row(shown):
    win = shown(seconds=5)
    assert win.timeline.signs() == [] and win.timeline.TOP == qt_clip.Timeline.TOP
    _click(win.timeline, 3.0, 4)
    assert win.timeline.pos == pytest.approx(3.0, abs=0.05) and (win.timeline.start, win.timeline.end) == (0.0, pytest.approx(5.0, abs=0.1))


def test_signs_too_close_are_one_with_a_number(strip):
    game = [(100.0, "hook", 1), (103.0, "unhook", 1), (109.0, "down", 2), (600.0, "hit", 3)]
    tl, got = strip(1200, marks=[101.0, 1199.0], game=game), []
    assert [len(hits) for _x, hits in tl.signs()] == [4, 1, 1]
    tl.marked.connect(lambda *a: got.append(a))
    _click(tl, 104.0)
    _click(tl, 600.0)
    assert got == [(100.0, 109.0), (600.0, 600.0)]
    tl.hide()
    tl.resize(20000, tl.height())                                                  # room for each
    assert [len(hits) for _x, hits in tl.signs()] == [1] * 6


def test_the_row_is_above_the_pictures_and_a_number_in_the_middle_of_its_events(strip):
    tl = strip(1200, marks=[100.0, 112.0], game=[(1300.0, "hit", 1)])              # what is after the recording's end is not shown
    (x, hits), = tl.signs()
    assert [h[0] for h in hits] == [100.0, 112.0] and x == pytest.approx((tl._x(100.0) + tl._x(112.0)) / 2)
    assert tl._strip().top() >= tl.SIGN_H and tl.minimumHeight() - tl.TOP == strip(1200).minimumHeight() - qt_clip.Timeline.TOP
    tl.set_signs([], [])
    assert tl.TOP == qt_clip.Timeline.TOP


@pytest.mark.parametrize("every", [1, 4, 7, 19, 33])
def test_in_a_long_round_no_sign_lies_on_another_and_none_is_lost(strip, every):
    game = [(float(t), "hit", 1) for t in range(0, 1200, every)]
    tl = strip(1200, marks=[600.0], game=game)
    signs = tl.signs()
    at = [x for x, _hits in signs]
    assert all(b - a >= tl.SIGN_W - 0.01 for a, b in zip(at, at[1:]))
    assert sorted(h for _x, hits in signs for h in hits) == sorted(game + [(600.0, "mark", 0)])
    assert at[0] >= 0 and at[-1] <= tl.width()


@needs_ffmpeg
def test_the_clip_around_a_sign_begins_at_the_playhead_and_plays_nothing(shown):
    """What plays ends there: the user looks where the clip begins, and cuts from there."""
    win = shown(events=[[30.0, "hook", 2]])
    win.goto(1.0)
    win.toggle_play()
    assert win.playing
    _click(win.timeline, 30.0)
    assert not win.playing and win.timeline.pos == pytest.approx(10.0, abs=0.05)
    win.share_btn.click()
    assert (win.timeline.start, win.timeline.end) == pytest.approx((10.0, 40.0), abs=0.05) and "30.0" in win.strip.range.text()


def test_a_handle_under_a_sign_is_still_there(strip):
    tl, got = strip(100, marks=[50.0]), []
    tl.marked.connect(lambda *a: got.append(a))
    tl.set_range(50.0, 90.0)
    _click(tl, 50.0)
    assert got == [(50.0, 50.0)] and tl._drag is None and (tl.start, tl.end) == (50.0, 90.0)
    x, y = round(tl._x(50.0)), tl.TOP + 20
    QTest.mousePress(tl, Qt.LeftButton, Qt.NoModifier, QPoint(x, y))
    QTest.mouseMove(tl, QPoint(round(tl._x(30.0)), y))
    QTest.mouseRelease(tl, Qt.LeftButton, Qt.NoModifier, QPoint(round(tl._x(30.0)), y))
    assert len(got) == 1 and tl.start == pytest.approx(30.0, abs=0.2) and tl.end == 90.0


def test_the_tooltip_names_each_of_them(strip, monkeypatch):
    told = []
    monkeypatch.setattr(QToolTip, "showText", lambda _at, text, *_a: told.append(text))
    tl = strip(1200, marks=[101.0], game=[(100.0, "hook", 2)] + [(700.0 + n / 10, "hit", 1) for n in range(20)])

    def over(t, y=ROW):
        at = QPoint(round(tl._x(t)), y)
        tl.event(QHelpEvent(QEvent.ToolTip, at, tl.mapToGlobal(at)))
    over(100.5)
    assert told == ["Haken · Survivor 2 · 1:40.0\nF8-Marke · 1:41.0"]
    over(701.0)
    assert len(told[1].split("\n")) == tl.SIGNS_TOLD + 1 and told[1].endswith("+ 8 weitere")
    over(400.0)
    over(100.5, tl.TOP + 20)
    assert len(told) == 2


@pytest.mark.parametrize("dark", [True, False], ids=["dark", "light"])
def test_each_sign_looks_as_in_the_big_editor(qapp, dark):
    c = qt_theme.colours(dark)
    for kind in ("mark", *moments.GAME_KINDS):
        tl = qt_clip.Timeline(dark)
        tl.set_duration(10)
        tl.set_signs([5.0] if kind == "mark" else [], [] if kind == "mark" else [(5.0, kind, 1)])
        img = QImage(24, tl.SIGN_H, QImage.Format_RGB32)
        img.fill(QColor(c["panel"]))
        want = img.copy()
        p = QPainter(img)
        p.setRenderHint(QPainter.Antialiasing)
        p.translate(12 - tl._x(5.0), 0)
        tl._paint_signs(p, c)
        p.end()
        p = QPainter(want)
        p.setRenderHint(QPainter.Antialiasing)
        if kind == "mark":
            qt_timeline.paint_mark(p, c, 12, tl.SIGN_H / 2 - 3.5)
        else:
            qt_timeline.paint_game(p, c, 12, kind, tl.SIGN_H / 2)
        p.end()
        colour = QColor(c["mark"] if kind == "mark" else c[qt_timeline.GAME_LOOK[kind][1]])
        assert img == want and any(img.pixelColor(x, y) == colour for x in range(24) for y in range(tl.SIGN_H)), kind
        tl.close()
