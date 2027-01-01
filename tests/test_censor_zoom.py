"""FSC-0039: a clip with a zoom – what is drawn over the picture in the editor lies in the saved clip where it was seen,
and the ride goes where its frames say. Compared are pictures: the finished video and what the preview draws. Generated
recordings (a grey one with one green mark), real ffmpeg, a drag with the mouse; nothing is sent."""
import importlib
import json
import os
import subprocess
import sys
import threading

import pytest
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from fogscout import clipedit, i18n, obsrec, project, qt_clip  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_check_pictures  # noqa: E402
import test_montage  # noqa: E402

FF = obsrec.ffmpeg_exe()
pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
qapp, reg, montage = test_montage.qapp, test_montage.reg, test_check_pictures.montage                    # the fixtures
_pump = test_montage._pump
MARK = (240 / 640, 180 / 360, 40 / 640, 24 / 360)                            # the "name", on the recording's own picture
AROUND = [MARK[0] - 0.01, MARK[1] - 0.01, MARK[2] + 0.02, MARK[3] + 0.02]     # a box that hides it
FULL, MIDDLE = (0.0, 0.0, 1.0, 1.0), (0.25, 0.25, 0.5, 0.5)
FIXED, RIDE = (MIDDLE, MIDDLE), (FULL, MIDDLE)
GREEN, PINK, YELLOW = (0, 220, 0), (255, 0, 255), (255, 210, 63)              # the mark, a suggestion, a drawing
BLACK = (0, 0, 0)                                                             # a box, as this file draws them


def _video(path, size=(640, 360), seconds=4, border=0):
    w, h = size
    x, y, mw, mh = (round(v) for v in (MARK[0] * w, MARK[1] * h, MARK[2] * w, MARK[3] * h))
    vf = f"drawbox=x={x}:y={y}:w={mw}:h={mh}:color=0x00dc00:t=fill"
    if border:
        vf += "".join(f",drawbox=x={at}:y=0:w={border}:h={h}:color=black:t=fill" for at in (0, w - border))
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    f"color=c=0x606060:s={w}x{h}:r=30:d={seconds}", "-vf", vf, "-c:v", "libx264", "-g", "30", "-crf", "10",
                    "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    return path


def _where(img, colour, off=110):
    """(left, top, right, bottom) in pixels of what has this colour in the picture, or None."""
    img = img.convert("RGB")
    bands = [band.point(lambda v, c=c: 255 if abs(v - c) < off else 0) for band, c in zip(img.split(), colour)]
    from PIL import ImageChops
    return ImageChops.multiply(ImageChops.multiply(bands[0], bands[1]), bands[2]).getbbox()


def _share(img, colour=GREEN, off=110):
    """The same in fractions of the picture: (x, y, w, h)."""
    box = _where(img, colour, off)
    return box and (box[0] / img.width, box[1] / img.height, (box[2] - box[0]) / img.width, (box[3] - box[1]) / img.height)


def _pil(image):
    image = image.convertToFormat(image.Format.Format_RGB888)
    return Image.frombytes("RGB", (image.width(), image.height()), bytes(image.constBits()), "raw", "RGB",
                           image.bytesPerLine())


def _drawn(win):
    """What the user sees: the preview with everything over it."""
    return _pil(win.preview.grab().toImage().scaled(win.preview.size()))


def _hidden(win):
    """Where the preview is black (the boxes): (x, y, w, h) in fractions of the picture on display."""
    f = win.preview.view_rect().toRect()
    return _share(_drawn(win).crop((f.left() + 1, f.top() + 1, f.right(), f.bottom())), BLACK, 40)


def _picture(win):
    """Only the picture that lies under it."""
    return _pil(win.preview._img)


def _wishes(win):
    """``win`` remembers the picture it asked for last: what _still waits for."""
    ask, paint = win._key_show, win.preview.set_frame

    def wish(*a):
        win.wished = a[-1]
        ask(*a)
        win.first_look = win.preview.shown == win.wished          # the key picture of a still: said to be the one, not yet exact

    def painted(*a):
        win.first_look = False
        paint(*a)
    win._key_show, win.preview.set_frame = wish, painted
    return win


def _still(qapp, win, seconds=0.7):
    """Nothing is asked for any more, and the picture on display is the one of the last wish – however long a busy computer
    takes to read it (a fixed time alone was too short there)."""
    assert _pump(qapp, lambda: win._want is None, 20)
    _pump(qapp, lambda: False, seconds)
    _pump(qapp, lambda: win.playing or win._want is None and not getattr(win, "first_look", False)
          and win.preview.shown == getattr(win, "wished", win.preview.shown), 30)


def _look(qapp, win, parts, at, style="black"):
    win.parts = list(parts)
    win.timeline.set_parts(win.parts)
    win._censor_on, win._censor_style = True, style
    win.preview.set_look(True, style)
    win._commit()
    win.goto(at)
    _still(qapp, win)


def _mode(qapp, win, name):
    win._set_mode(name)
    _still(qapp, win)


def _drag(win, a, b):
    a, b = QPoint(*a), QPoint(*b)
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, a)
    QTest.mouseMove(win.preview, b)
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, b)


def _drag_over_the_mark(win, pad=6):
    """By eye: from its upper left to its lower right, wherever it is seen."""
    left, top, right, bottom = _where(_drawn(win), GREEN)
    _drag(win, (left - pad, top - pad), (right + pad, bottom + pad))


def _export(win, tmp_path, seconds, mode="exact"):
    """Pictures of the finished clip."""
    out = str(tmp_path / f"out-{mode}.mp4")
    ok, why = clipedit.export(win.path, win.edit_plan(), out, mode, FF, info=win.info, **win._censor_args())
    assert ok, why
    info = clipedit.probe(out, FF)
    return [clipedit.frame_at(out, t, info.height, info, FF) for t in seconds]


@pytest.fixture
def editor(qapp, reg, tmp_path):
    windows = []

    def make(path=None, **kw):
        win = test_montage._window(qapp, path or _video(str(tmp_path / "a.mkv")), tmp_path, reg, **kw)
        windows.append(win)
        return _wishes(win)

    def close(win):
        windows.remove(win)
        win._closing_asked = True
        win.close()
        _pump(qapp, lambda: False, 0.2)
        assert reg.wait_idle(20)
    make.close = close
    yield make
    for win in list(windows):
        close(win)


# ------------------------------------------------------------------ by hand
CLIPS = {"fixed": ([Part(0, 4, zoom=FIXED)], 2.0), "ride": ([Part(0, 4, zoom=RIDE)], 3.0),
         "ride backwards": ([Part(0, 2, zoom=RIDE, reverse=True)], 1.5), "still": ([Part(1, 1, hold=2.0, zoom=FIXED)], 1.0),
         "none": ([Part(0, 4)], 2.0)}


@pytest.mark.parametrize("how", list(CLIPS))
def test_a_box_drawn_over_a_name_hides_it_in_the_clip(editor, qapp, tmp_path, how):
    parts, at = CLIPS[how]
    win = editor()
    _look(qapp, win, parts, at)
    assert _where(_export(win, tmp_path, [at])[0], GREEN)                     # it is in the clip
    _mode(qapp, win, "censor")
    _drag_over_the_mark(win)
    assert len(win.preview.boxes) == 1 and _where(_drawn(win), GREEN) is None
    total = win.timeline.total()
    assert [_where(p, GREEN) for p in _export(win, tmp_path, [total * k for k in (0.05, 0.3, 0.6, 0.9)])] == [None] * 4


def test_the_same_in_a_short(editor, qapp, tmp_path):
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    assert _where(_export(win, tmp_path, [2.0], "shorts")[0], GREEN)
    _mode(qapp, win, "censor")
    _drag_over_the_mark(win)
    assert _where(_export(win, tmp_path, [2.0], "shorts")[0], GREEN) is None


def test_the_same_in_the_second_recording_of_a_montage(editor, qapp, tmp_path):
    win = editor()
    win.timeline.dropped.emit(_video(str(tmp_path / "b.mkv"), (480, 360)))
    assert _pump(qapp, lambda: len(win.parts) == 2)
    _look(qapp, win, [Part(0, 1), Part(0, 3, src=1, zoom=FIXED)], 2.0)
    _mode(qapp, win, "censor")
    _drag_over_the_mark(win)
    assert _where(_drawn(win), GREEN) is None and _where(_export(win, tmp_path, [2.0])[0], GREEN) is None


@pytest.mark.parametrize("how", ["fixed", "ride", "none"])
def test_a_rectangle_drawn_around_a_name_is_around_it_in_the_clip(editor, qapp, tmp_path, how):
    parts, at = CLIPS[how]
    win = editor()
    _look(qapp, win, parts, at)
    win._censor_on = False
    win.preview.set_look(False, "black")
    win._set_mode("draw")
    win.draw_btns["rect"].setChecked(True)
    _still(qapp, win)
    _drag_over_the_mark(win, 14)
    assert len(win.preview.shapes) == 1
    picture = _export(win, tmp_path, [at])[0]
    mark, line = _where(picture, GREEN, 90), _where(picture, YELLOW, 90)
    assert mark and line and line[0] < mark[0] and line[1] < mark[1] and line[2] > mark[2] and line[3] > mark[3]
    assert line[2] - line[0] < 2.5 * (mark[2] - mark[0])                      # around it, not around everything
    _mode(qapp, win, "select")                                                # and so it is shown, zoomed as well
    mark, line = _where(_drawn(win), GREEN, 90), _where(_drawn(win), YELLOW, 90)
    assert mark and line and line[0] < mark[0] and line[1] < mark[1] and line[2] > mark[2] and line[3] > mark[3]
    assert line[2] - line[0] < 2.5 * (mark[2] - mark[0])


def test_a_ride_backwards_is_shown_from_its_last_picture_on():
    """While playing, the player counts forwards: its first picture is the last one of the stretch."""
    class Window:
        _seg_source, _held_since = qt_clip.ClipBase._seg_source, staticmethod(qt_clip.ClipBase._held_since)

        def _shown_part(self, part):
            return part

        def _src_info(self, part):
            return clipedit.Info(4.0, 640, 360, 30.0, 0)
    seg = (0.0, 2.0, 1.0, 0.0, Part(0, 2, zoom=RIDE, reverse=True))
    first, last = (qt_clip.ClipBase._play_seen(Window(), seg, t) for t in (0.0, 2.0 - 1 / 30))
    assert first == pytest.approx(FULL, abs=0.01) and last == pytest.approx(MIDDLE, abs=0.01)
    seg = (0.5, 1.21, 1.0, 0.0, Part(0.5, 1.21, reverse=True))                # between two frames: never before the clip
    assert qt_clip.ClipBase._seg_source(Window(), 0.5 + 21 / 30, seg) == 0.5


def test_what_is_drawn_before_the_new_picture_is_there_is_right_too(editor, qapp, tmp_path, monkeypatch):
    """The tool takes the zoom away, but reading that picture takes a while: until then the zoomed one is on display."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    go = threading.Event()
    frames_from, frame_at = clipedit.frames_from, clipedit.frame_at

    def later(real):
        def call(*a, **k):
            assert go.wait(20)
            return real(*a, **k)
        return call
    monkeypatch.setattr(clipedit, "frames_from", later(frames_from))
    monkeypatch.setattr(clipedit, "frame_at", later(frame_at))
    try:
        win._set_mode("censor")
        qapp.processEvents()
        _drag_over_the_mark(win)
        boxes = [list(b) for b in win.preview.boxes]
    finally:
        go.set()
    _still(qapp, win)
    if boxes:                                                                 # or nothing can be drawn until then
        assert _where(_drawn(win), GREEN) is None and _where(_export(win, tmp_path, [2.0])[0], GREEN) is None


def test_with_the_tool_on_everything_the_clip_shows_can_be_reached(editor, qapp, tmp_path):
    """„Ohne schwarze Ränder“ shows its part large – with a zoom, that is another part of the recording than the clip's."""
    win = editor(_video(str(tmp_path / "bars.mkv"), border=80))
    assert _pump(qapp, lambda: win.crop_box.currentData() == "content" and win.preview.crop, 30)
    zoom = (0.0, 0.25, 0.5, 0.5)
    _look(qapp, win, [Part(0, 4, zoom=(zoom, zoom))], 2.0)
    x, y, w, h = win.edit_plan().crop
    shown = (zoom[0] + x * zoom[2], zoom[1] + y * zoom[3], w * zoom[2], h * zoom[3])        # of the recording, in the clip
    _mode(qapp, win, "censor")
    area = win.preview.view_rect().toRect().adjusted(1, 1, -1, -1)              # from corner to corner of the picture
    _drag(win, (area.left(), area.top()), (area.right(), area.bottom()))
    (bx, by, bw, bh), = (b[:4] for b in win.preview.boxes)
    assert bx <= shown[0] + 0.01 and by <= shown[1] + 0.01
    assert bx + bw >= shown[0] + shown[2] - 0.01 and by + bh >= shown[1] + shown[3] - 0.01


# ------------------------------------------------------------------ what the preview shows
def _stuck(win, seen):
    """Where a playback stands that did not come to its end (once on GitHub, 31.12.2026: neither the picture nor ffmpeg was known)."""
    pl = win.player
    proc = getattr(pl, "_proc", None)
    code = None if proc is None else proc.poll()
    return (f"{len(seen)} pictures seen, at {win.pos:.2f} of {win.timeline.total():.2f} s, queue {len(win._queue)}, "
            f"player {None if pl is None else (pl.is_alive(), round(pl.position, 2))}, "
            f"ffmpeg {'not started' if proc is None else 'still running' if code is None else f'ended with {code}'}")


def _playing(qapp, win):
    """[(output second, picture, what is seen)] while it plays from the beginning."""
    seen = []
    real = win.preview.set_frame

    def set_frame(img, *a, **k):
        real(img, *a, **k)
        if win.playing:
            seen.append((win.pos, _pil(img), _drawn(win)))
    win.preview.set_frame = set_frame
    try:
        win.goto(0.0)
        _still(qapp, win)
        win.toggle_play()
        while win.playing and win.pos <= win.timeline.total() - 0.15:         # FSC-0130: slowly on a busy computer, but it goes on
            n = len(seen)
            assert _pump(qapp, lambda: not win.playing or len(seen) > n, 30), _stuck(win, seen)
        if win.playing:
            win.toggle_play()
    finally:
        del win.preview.set_frame
    assert seen                                                               # a still is one picture, all along
    return seen


@pytest.mark.parametrize("how", list(CLIPS))
def test_a_box_that_is_right_hides_the_name_in_the_preview_too(editor, qapp, tmp_path, how):
    """As „Text finden“, the names' boxes and the AI set it: on the recording's own picture."""
    parts, at = CLIPS[how]
    win = editor()
    _look(qapp, win, parts, at)
    assert _where(_drawn(win), GREEN)
    win.preview.set_boxes([AROUND])
    assert _where(_drawn(win), GREEN) is None
    assert _where(_export(win, tmp_path, [at])[0], GREEN) is None
    if how in ("fixed", "ride"):                                              # in real time: not for every clip
        assert [round(t, 2) for t, _p, drawn in _playing(qapp, win) if _where(drawn, GREEN)] == []


# parts of the recording's picture with the boxes in question: the list bottom left, the names while spectating
@pytest.mark.parametrize("button,zoom", [("names_btn", (0.0, 0.45, 0.5, 0.5)), ("spectate_btn", (0.0, 0.2, 0.55, 0.55))],
                         ids=["names", "spectating"])
def test_the_boxes_of_the_buttons_lie_in_the_preview_where_the_clip_has_them(editor, qapp, tmp_path, button, zoom):
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=(zoom, zoom))], 2.0)
    getattr(win, button).click()
    assert win.preview.boxes and win.preview.editing                          # FSC-0080: marked, with its tool
    win._set_mode("select")
    _still(qapp, win)
    assert _hidden(win) == pytest.approx(_share(_export(win, tmp_path, [2.0])[0], BLACK, 40), abs=0.012)


def test_a_box_of_the_ai_check_hides_the_name_in_the_preview_and_in_the_clip(editor, qapp, montage, tmp_path):
    win, ask = montage([_video(str(tmp_path / "a.mkv"))])
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    ask(findings=[{"at": 2.0, "kind": "name", "why": "", "box": AROUND}])
    win.finding_pick(0)
    _still(qapp, win)
    mark, frame = _where(_drawn(win), GREEN), _where(_drawn(win), PINK)
    assert mark and frame and frame[0] <= mark[0] and frame[1] <= mark[1]
    win.take_text()
    _mode(qapp, win, "select")
    assert _hidden(win) == pytest.approx(((AROUND[0] - 0.25) * 2, (AROUND[1] - 0.25) * 2, AROUND[2] * 2, AROUND[3] * 2),
                                         abs=0.012)
    assert _where(_drawn(win), GREEN) is None and _where(_export(win, tmp_path, [2.0])[0], GREEN) is None


@pytest.mark.parametrize("mode", ["select", "censor"])
def test_text_that_was_found_is_framed_where_it_is_seen(editor, qapp, tmp_path, mode):
    class Finder:
        def available(self):
            return True

        def find(self, img, existing):
            return [list(_share(img))]
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    win._finder = Finder()
    win.find_text()
    assert _pump(qapp, lambda: win.preview.suggest)
    _mode(qapp, win, mode)
    drawn = _drawn(win)
    mark, frame = _where(drawn, GREEN), _where(drawn, PINK)
    assert mark and frame and max(abs(frame[0] - mark[0]), abs(frame[1] - mark[1])) <= 4
    win.take_text()
    assert _where(_export(win, tmp_path, [2.0])[0], GREEN) is None


@pytest.mark.parametrize("mode", ["censor", "draw"])
def test_a_tool_shows_the_whole_picture_and_the_zoom_is_back_without_it(editor, qapp, mode):
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    zoomed = _share(_picture(win))
    assert zoomed == pytest.approx((0.25, 0.5, 0.125, 2 * MARK[3]), abs=0.01)
    _mode(qapp, win, mode)
    assert _share(_picture(win)) == pytest.approx(MARK, abs=0.01)
    assert all(_share(p) == pytest.approx(MARK, abs=0.01) for _t, p, _d in _playing(qapp, win))
    win.goto(2.0)
    _mode(qapp, win, "select")
    assert _share(_picture(win)) == pytest.approx(zoomed, abs=0.005)


def test_a_zoom_that_comes_or_goes_while_the_tool_is_on(editor, qapp):
    """The tool stays on: the whole picture, whatever is changed or undone; without it what the clip has then."""
    win = editor()
    _look(qapp, win, [Part(0, 4)], 2.0)
    _mode(qapp, win, "censor")
    win._fx_set(0, None, zoom=FIXED)
    _still(qapp, win)
    assert _share(_picture(win)) == pytest.approx(MARK, abs=0.01)
    win.undo()
    _still(qapp, win)
    assert _share(_picture(win)) == pytest.approx(MARK, abs=0.01) and not win.parts[0].zoom
    win.redo()
    _mode(qapp, win, "select")
    assert win.parts[0].zoom and _share(_picture(win)) == pytest.approx((0.25, 0.5, 0.125, 2 * MARK[3]), abs=0.01)


def test_the_crop_frame_of_a_zoomed_clip_stays_where_the_export_cuts(editor, qapp, tmp_path):
    """It lies on the zoomed picture: a guard, right before and after."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 2.0)
    win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
    win.preview.set_crop((0.2, 0.4, 0.5, 0.5))
    win._commit()
    _still(qapp, win)
    x, y, w, h = _share(_picture(win))
    want = ((x - 0.2) / 0.5, (y - 0.4) / 0.5, w / 0.5, h / 0.5)
    assert _share(_export(win, tmp_path, [2.0])[0]) == pytest.approx(want, abs=0.015)


# ------------------------------------------------------------------ the ride
def _wanted(zoom, u):
    (x0, y0, w0, h0), (x1, y1, w1, h1) = zoom
    x, y, w, h = (a + (b - a) * u for a, b in ((x0, x1), (y0, y1), (w0, w1), (h0, h1)))
    return (MARK[0] - x) / w, (MARK[1] - y) / h, MARK[2] / w, MARK[3] / h


RIDES = {"in": RIDE, "out": (MIDDLE, FULL), "to a corner": (FULL, (0.3, 0.4, 0.25, 0.25)),
         "pan": (MIDDLE, (0.3, 0.4, 0.5, 0.5))}


@pytest.mark.parametrize("how", list(RIDES))
def test_a_ride_goes_where_its_frames_say(editor, qapp, tmp_path, how):
    """The middle of the mark, all along, in the clip and while playing."""
    win = editor()
    _look(qapp, win, [Part(0, 4, zoom=RIDES[how])], 0.0)
    times = (0.2, 1.0, 2.0, 3.0, 3.8)
    seen = list(zip(times, _export(win, tmp_path, times)))
    played = _playing(qapp, win) if how == "in" else []                        # in real time: once
    seen += [(t, p) for t, p, _d in played[::max(1, len(played) // 8)]]
    for t, picture in seen:
        (x, y, w, h), (wx, wy, ww, wh) = _share(picture), _wanted(RIDES[how], t / 4)
        off = max(abs(x + w / 2 - wx - ww / 2) * 640, abs(y + h / 2 - wy - wh / 2) * 360)
        assert off <= 2.5, (how, round(t, 2), round(off, 1))                  # pixels: one picture of the ride and rounding


# ------------------------------------------------------------------ projects from before
KNOWN = {"format", "version", "id", "saved", "rev", "source", "view", "name", "parts", "crop", "crop_key", "shapes",
         "fade_in", "fade_out", "censor", "extra", "sources"}                 # what format 8 had before FSC-0039
HINT = ("Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. Bitte prüfe "
        "jeden Kasten vor dem Export.")


def _project(qapp, editor, tmp_path, parts, boxes, on=True):
    """A project file as the version before wrote it: whatever it does not know is not in it."""
    path = _video(str(tmp_path / "a.mkv"))
    win = editor(path)
    _look(qapp, win, parts, 1.0)
    win._censor_on = on
    win.preview.set_boxes(boxes)
    win._commit()
    win.save_project()
    assert _pump(qapp, lambda: win._slot is not None and win._slot.written_seq >= win._slot.latest_seq
                 and not win._pdirty and win._slot.in_flight is None and win._slot.path)
    file = win._slot.path
    editor.close(win)
    _before(win._reg, file)
    return path, file


def _before(reg, file, **change):
    """``file`` as a version before FSC-0039 left it – in an earlier session: nothing remembers what was in it."""
    for slot in list(reg.slots):
        slot.thread.join(10)
    reg._prune()
    assert not reg.slots
    with open(file, encoding="utf-8") as fh:
        data = json.load(fh)
    data = {k: v for k, v in {**data, **change}.items() if k in KNOWN}
    with open(file, "w", encoding="utf-8") as fh:
        json.dump(data, fh)


def _bytes(file):
    with open(file, "rb") as fh:
        return fh.read()


def _hint(win):
    return win.notice.isVisible() and win.notice.text.text() == HINT


def _content(file):
    """What the project is about – without the time, the counter and the view."""
    with open(file, encoding="utf-8") as fh:
        data = json.load(fh)
    return {k: v for k, v in data.items() if k in KNOWN - {"saved", "rev", "view", "source"}}


@pytest.mark.parametrize("on", [True, False], ids=["censored", "boxes off"])
def test_an_old_project_with_a_zoom_and_boxes_says_once_that_they_may_lie_elsewhere(editor, qapp, reg, tmp_path, on):
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND], on)
    win = editor(path)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    assert win.preview.boxes == [pytest.approx(AROUND, abs=1e-4)]                       # nothing is moved
    win.notice.choose("ok")
    assert reg.wait_idle(20)
    editor.close(win)
    again = editor(path)
    _pump(qapp, lambda: False, 1.0)
    assert not _hint(again) and again.preview.boxes == [pytest.approx(AROUND, abs=1e-4)]


def test_the_hint_waits_for_the_question_about_the_stretch(editor, qapp, tmp_path):
    path, _file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path)
    _pump(qapp, lambda: False, 0.5)
    if _hint(win):                                                            # the question is asked while it is there
        win.take_over(1.0, 3.0, 2.0)
        assert win.notice.key == "take_over"
        win.notice.choose("keep")
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"


@pytest.mark.parametrize("parts,boxes", [([Part(0, 3)], [AROUND]), ([Part(0, 4, zoom=FIXED)], [])],
                         ids=["no zoom", "no boxes"])
def test_another_old_project_says_nothing_and_is_not_changed(editor, qapp, reg, tmp_path, parts, boxes):
    path, file = _project(qapp, editor, tmp_path, parts, boxes)
    before = _bytes(file)
    win = editor(path)
    _pump(qapp, lambda: False, 1.0)
    assert not win.notice.isVisible() and not win._pdirty
    editor.close(win)
    assert _bytes(file) == before


def test_the_hint_stays_until_it_is_answered(editor, qapp, reg, tmp_path):
    """Work goes on and is saved, the window closes: nobody has said that the boxes were looked at."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    before = _content(file)
    win._fx_set(0, None, color=(0.1, 1.0, 1.0))
    win.goto(3.0)
    win.project_flush()                                                       # as when the program ends
    editor.close(win)
    assert _content(file) != before
    again = editor(path)
    assert _pump(qapp, lambda: _hint(again), 5), "no hint"


def test_the_hint_with_the_autosave_off(editor, qapp, reg, tmp_path):
    """The answer is kept, and nothing else gets into the project with it."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    before = _content(file)
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    win._fx_set(0, None, color=(0.1, 1.0, 1.0))
    win.notice.choose("ok")                                                   # with a change that is not in the project
    assert reg.wait_idle(20) and _content(file) == before
    editor.close(win)
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    win.notice.choose("ok")
    assert reg.wait_idle(20) and _content(file) == before
    editor.close(win)
    win = editor(path, autosave=False)
    _pump(qapp, lambda: False, 1.0)
    assert not _hint(win)


@pytest.mark.parametrize("how", ["the answer", "a change saved"])
def test_a_fade_longer_than_half_the_clip_stays_in_the_project(editor, qapp, reg, tmp_path, how):
    """2 s in a clip of 3 s count as 1.5 s (project.validate) – no choice of the list, so it was „aus“ and saved as that."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 3, zoom=FIXED)], [AROUND])
    _before(reg, file, fade_in=2.0, fade_out=2.0)
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    assert (win._state().fade_in, win._state().fade_out) == (1.5, 1.5) and win.fade_in_box.currentText() == "1.5 s"
    if how == "the answer":
        win.notice.choose("ok")
    else:
        win._fx_set(0, None, color=(0.1, 1.0, 1.0))
        win.save_project()
    assert reg.wait_idle(20)
    with open(file, encoding="utf-8") as fh:
        data = json.load(fh)
    assert (data["fade_in"], data["fade_out"]) == (1.5, 1.5) and bool(data["parts"][0][3].get("color")) == (how != "the answer")


@pytest.mark.parametrize("how", ["being written", "waiting", "failed"])
def test_the_answer_never_takes_the_place_of_a_save_that_was_asked_for(editor, qapp, reg, tmp_path, how):
    """Autosave off: Ctrl+S with a change, the change taken back, „Verstanden“ – all before the file is written."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    win = editor(path, autosave=False)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    go, reached = threading.Event(), threading.Event()

    def hook(_slot, step):
        if step == 0:
            reached.set()
            if how == "failed":
                raise OSError("the drive")
            assert go.wait(30)
    reg.hook = hook
    try:
        if how == "waiting":                                                  # an earlier save keeps the writer busy
            win._fx_set(0, None, color=(0.2, 1.0, 1.0))
            win.save_project()
            assert reached.wait(10)
            win.undo()
        win._fx_set(0, None, color=(0.1, 1.0, 1.0))
        win.save_project()
        assert reached.wait(10)
        if how == "failed":                                                   # it is tried again later
            assert _pump(qapp, lambda: win._slot.retry_at is not None and win._slot.in_flight is None, 10)
        else:
            assert (win._slot.pending is not None) == (how == "waiting")
        win.undo()
        assert win.parts[0].color is None
        win.notice.choose("ok")
        assert win._slot.latest.content["parts"][0][3].get("color") == [0.1, 1.0, 1.0]
    finally:
        go.set()
    if how == "failed":
        return
    assert reg.wait_idle(20)
    with open(file, encoding="utf-8") as fh:
        assert json.load(fh)["parts"][0][3].get("color") == [0.1, 1.0, 1.0]


def test_the_hint_of_a_project_that_may_only_be_read(editor, qapp, reg, tmp_path):
    """From a newer version: said each time, never written."""
    path, file = _project(qapp, editor, tmp_path, [Part(0, 4, zoom=FIXED)], [AROUND])
    _before(reg, file, version=project.CURRENT + 1)
    before = _bytes(file)
    for _n in range(2):
        win = editor(path)
        assert _pump(qapp, lambda: _hint(win), 5), "no hint"
        win.notice.choose("ok")
        assert reg.wait_idle(20)
        editor.close(win)
        assert _bytes(file) == before


def test_the_hint_of_a_montage(editor, qapp, reg, tmp_path):
    path = _video(str(tmp_path / "a.mkv"))
    win = editor(path)
    win.timeline.dropped.emit(_video(str(tmp_path / "b.mkv")))
    assert _pump(qapp, lambda: len(win.parts) == 2)
    _look(qapp, win, [Part(0, 1), Part(0, 3, src=1, zoom=FIXED)], 2.0)
    win.preview.set_boxes([AROUND])
    win._commit()
    win.save_project()
    assert _pump(qapp, lambda: win._slot.has_file and win._slot.written_seq >= win._slot.latest_seq and not win._pdirty)
    file = win._slot.path
    editor.close(win)
    _before(win._reg, file)
    win = editor(path, montage_file=file)
    assert _pump(qapp, lambda: _hint(win), 5), "no hint"
    win.notice.choose("ok")
    assert reg.wait_idle(20)
    editor.close(win)
    win = editor(path, montage_file=file)
    assert _pump(qapp, lambda: win._montage and len(win.parts) == 2)
    _pump(qapp, lambda: False, 1.0)
    assert not _hint(win)


def test_the_hint_is_there_in_every_language():
    for code in i18n.CODES:
        if code != "de":
            table = importlib.import_module(f"fogscout.i18n_{code}")
            words = getattr(table, "EN" if code == "en" else "T").get(HINT)
            assert words and words != HINT, code


# ------------------------------------------------------------------ FSC-0029 (11): a suggestion belongs to its picture
class _Reading:
    """The preview's pictures of ``path`` are read only when ``go`` is set; ``broken``: they cannot be read at all."""

    def __init__(self, monkeypatch, path, broken=False):
        self.go, self.asked, frames_from, frame_at = threading.Event(), threading.Event(), clipedit.frames_from, \
            clipedit.frame_at

        def ours(p):
            return os.path.normcase(p) == os.path.normcase(path)

        def wait():
            self.asked.set()
            assert self.go.wait(30)

        def frames(p, *a, **k):
            if ours(p):
                wait()
                if broken:
                    return
            yield from frames_from(p, *a, **k)

        def frame(p, *a, **k):
            if ours(p):
                wait()
                if broken:
                    return None
            return frame_at(p, *a, **k)
        monkeypatch.setattr(clipedit, "frames_from", frames)
        monkeypatch.setattr(clipedit, "frame_at", frame)


@pytest.fixture
def findings(qapp, montage, tmp_path):
    """A montage of two recordings that has been checked: finding 0 is one of the first, finding 1 one of the second."""
    paths = [test_check_pictures._recording(tmp_path, n, test_check_pictures.NORMAL) for n in "ab"]
    win, ask = montage(paths)
    _wishes(win)
    ask(findings=[{"at": at, "kind": "name", "why": "", "box": [0.2, 0.2, 0.1, 0.1]} for at in (1.5, 5.5)])
    return win, paths


def _of(win):
    return test_check_pictures._which(_picture(win))


@pytest.mark.parametrize("there,to", [(0.5, 1), (4.5, 0)], ids=["first to second", "second to first"])
def test_a_suggestion_is_not_shown_over_the_other_recording(findings, qapp, monkeypatch, there, to):
    win, paths = findings
    win.goto(there)
    _still(qapp, win)
    assert _of(win) == "ab"[1 - to]
    reading = _Reading(monkeypatch, paths[to])
    try:
        win._key_times, win._key_pics = [], []                                 # no small picture at once either
        win.finding_pick(to)
        assert _pump(qapp, reading.asked.is_set, 20)
        _pump(qapp, lambda: False, 0.3)
        assert _of(win) == "ab"[1 - to]                                       # the picture is still the other one's
        assert _where(_drawn(win), PINK, 60) is None and not win.text_take_btn.isEnabled()
        win.take_text()                                                       # nobody has seen what it hides
        assert win.preview.boxes == []
    finally:
        reading.go.set()
    if not win.preview.suggest:
        win.finding_pick(to)
    assert _pump(qapp, lambda: _of(win) == "ab"[to], 20)
    assert _where(_drawn(win), PINK, 60) and win.text_take_btn.isEnabled()
    win.take_text()
    assert len(win.preview.boxes) == 1


def test_text_found_in_one_recording_is_not_offered_over_the_other(findings, qapp, monkeypatch):
    win, _paths = findings

    class Finder:
        def available(self):
            return True

        def find(self, img, existing):
            return [[0.2, 0.2, 0.1, 0.1]]
    win._finder = Finder()
    win.goto(0.5)
    _still(qapp, win)
    win.find_text()
    assert _pump(qapp, lambda: win.preview.suggest) and _where(_drawn(win), PINK, 60)
    win.goto(4.5)
    _still(qapp, win)
    assert _of(win) == "b" and _where(_drawn(win), PINK, 60) is None and not win.text_take_btn.isEnabled()
    win.take_text()
    assert win.preview.boxes == []
    monkeypatch.setattr(win, "_claude_ask_with", lambda **_k: "key")
    monkeypatch.setattr(clipedit, "frame_at", lambda *_a, **_k: None)         # nothing could be sent anyway
    win.claude_text_names()                                                   # nor asked about with this picture
    assert not win._claude_busy
    monkeypatch.undo()
    win.goto(1.0)                                                             # another second of its own recording
    _still(qapp, win)
    assert _where(_drawn(win), PINK, 60) and win.text_take_btn.isEnabled()


def test_a_late_picture_of_the_other_recording_changes_nothing(findings, qapp, monkeypatch):
    """Asked for before the click, read after it: it is not put under the suggestion."""
    win, paths = findings
    win.goto(4.5)
    _still(qapp, win)
    win._key_times, win._key_pics = [], []
    first = _Reading(monkeypatch, paths[0])
    win.goto(1.5)                                                             # the same second of its recording: read on
    assert _pump(qapp, first.asked.is_set, 20)
    second = _Reading(monkeypatch, paths[1])
    try:
        win.finding_pick(1)
        first.go.set()
        assert _pump(qapp, second.asked.is_set, 20)
        _pump(qapp, lambda: False, 0.3)
        assert _of(win) == "b" or _where(_drawn(win), PINK, 60) is None
    finally:
        first.go.set()
        second.go.set()
    _still(qapp, win)
    assert _of(win) == "b" and _where(_drawn(win), PINK, 60)


def test_a_picture_that_cannot_be_read_shows_no_suggestion(findings, qapp, monkeypatch):
    win, paths = findings
    win.goto(0.5)
    _still(qapp, win)
    reading = _Reading(monkeypatch, paths[1], broken=True)
    reading.go.set()
    win.finding_pick(1)
    assert _pump(qapp, reading.asked.is_set, 20)
    win.wished = win.preview.shown                                            # its picture never comes
    _still(qapp, win)
    assert _where(_drawn(win), PINK, 60) is None and not win.text_take_btn.isEnabled()
    win.take_text()
    assert win.preview.boxes == []


# ------------------------------------------------------------------ FSC-0131: every place of a name, not only the boxes
ELSEWHERE = [0.45, 0.3, 0.1, 0.08]
NAMES = {"list": (0.11, 0.55, 0.05, 0.03), "last one of a small HUD": (0.11, 0.745, 0.05, 0.03), "top, while watching": (0.48, 0.055, 0.04, 0.02)}


def _with_names(path, size=(640, 360), game=None):
    """Green where DBD writes names, on a grey game picture of ``game`` pixels in the middle of a black one."""
    (w, h), (gw, gh) = size, game or size
    x0, y0 = (w - gw) // 2, (h - gh) // 2
    vf = f"drawbox=x={x0}:y={y0}:w={gw}:h={gh}:color=0x606060:t=fill" + "".join(
        f",drawbox=x={round(x0 + x * gw)}:y={round(y0 + y * gh)}:w={round(a * gw)}:h={round(b * gh)}:color=0x00dc00:t=fill"
        for x, y, a, b in NAMES.values())
    subprocess.run([FF, "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=black:s={w}x{h}:r=30:d=4", "-vf", vf, "-c:v", "libx264",
                    "-g", "30", "-crf", "10", "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    return path


def _green(path):
    info = clipedit.probe(path, FF)
    return [_where(clipedit.frame_at(path, t * info.duration, info.height, info, FF), GREEN) for t in (0.02, 0.3, 0.6, 0.95)]


def _written(qapp, win, mode="exact"):
    win.mode_box.setCurrentIndex(win.mode_box.findData(mode))
    win.save()
    assert _pump(qapp, lambda: win._last_out and not any(j.win is win for j in qt_clip._SAVES), 120), win.status.text()
    out, win._last_out = win._last_out, None
    return out


@pytest.mark.parametrize("how", ["crop", "zoom", "ride", "one of two", "short"])
def test_a_cut_or_zoomed_export_hides_every_place_of_a_name(editor, qapp, tmp_path, how):
    """The user, 31.12.2026: "A: selbst verdecken". One box somewhere else was enough before, and the names went up readable."""
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    near = (0.0, 0.0, 0.8, 0.8)
    parts = {"zoom": [Part(0, 4, zoom=(near, near))], "ride": [Part(0, 4, zoom=(FULL, near))],
             "one of two": [Part(0, 2), Part(2, 4, zoom=(near, near))]}.get(how, [Part(0, 4)])
    _look(qapp, win, parts, 1.0)
    win.preview.set_boxes([ELSEWHERE])
    if how == "crop":
        win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
        win.preview.set_crop(near, None)
    out = _written(qapp, win, "shorts" if how == "short" else "exact")
    assert win.saved_edited == {out: True} and win.saved_open == {out: False} and _green(out) == [None] * 4
    assert i18n._("Die Survivor-Liste und der Name oben sind darin verdeckt.") in win.status.text()


@pytest.mark.parametrize("here", [True, False])
def test_a_zoomed_export_without_a_box_does_not_go_up_with_the_wrong_places_hidden(editor, qapp, tmp_path, here):
    """On with no box: the upload took it for a clip as recorded. Off in this window only: nothing is hidden here, so it stays."""
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    _look(qapp, win, [Part(0, 4, zoom=((0.0, 0.0, 0.8, 0.8),) * 2)], 1.0)
    win.preview.set_boxes([])
    win._censor_on, win.mix_now, win._unhidden = here, {"clip_censor_on": True}.get, lambda *_a: False
    out = _written(qapp, win)
    assert win.saved_edited == {out: here} and win.saved_open == {out: not here}
    assert _green(out) == [None] * 4 if here else all(_green(out))


def test_a_clip_that_was_cut_already_does_not_go_up_by_itself(editor, qapp, tmp_path):
    """Zoomed with the switch off, then opened and exported again with it on: it looked like a recording, and the upload hid the
    places of one."""
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    _look(qapp, win, [Part(0, 4, zoom=((0.0, 0.0, 0.8, 0.8),) * 2)], 1.0)
    win._censor_on = False
    first = _written(qapp, win)
    assert win.saved_moved == {first: True} and win.saved_open == {first: False} and win.saved_edited == {first: True}
    again, asked = editor(first), []
    again.moved_now = lambda p: asked.append(p) or p == first
    for zoom in (None, FIXED):
        _look(qapp, again, [Part(0, 3, zoom=zoom)], 1.0)
        again.preview.set_boxes([ELSEWHERE])
        out = _written(qapp, again)
        assert again.saved_moved[out] and again.saved_open[out] and again.saved_edited[out] is False and asked


def _dark(path, at):
    """Is the picture of ``path`` black at ``at`` (fractions)?"""
    info = clipedit.probe(path, FF)
    img = clipedit.frame_at(path, 1.0, info.height, info, FF).convert("RGB")
    return max(img.getpixel((int(at[0] * img.width), int(at[1] * img.height)))) < 24


@pytest.mark.parametrize("known", [True, False])
@pytest.mark.parametrize("on", [True, False])
def test_a_short_made_of_a_short_gets_no_second_boxes(editor, qapp, tmp_path, known, on):
    """Test round 1.65: "zensur box der namen ist hier riesig" – the places of a game picture over the whole height of the short."""
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    _look(qapp, win, [Part(0, 4)], 1.0)
    win.preview.set_boxes([ELSEWHERE])
    first = _written(qapp, win, "shorts")
    below, names = (0.17, 0.69), [None] * 4                       # under the game picture, where the list would lie were it all of it
    assert win.saved_hid == {first: True} and _green(first) == names and not _dark(first, below)
    again = editor(first)
    again.moved_now, again.hid_now = lambda p: False, (lambda p: p == first) if known else None
    _look(qapp, again, [Part(0, 3)], 1.0)
    again.preview.set_boxes([] if known else [ELSEWHERE])
    again._censor_on = on
    out = _written(qapp, again, "shorts")                         # with no box and nobody asked
    assert _green(out) == names and _dark(out, below) is (on and not known)
    if known:
        assert (again.saved_hid, again.saved_edited, again.saved_open, again.saved_moved) == \
            ({out: True}, {out: True}, {out: False}, {out: False}) and not again._names_free()


def test_beside_a_recording_the_hidden_clip_is_left_alone(editor, qapp, tmp_path, monkeypatch):
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    asked = []
    monkeypatch.setattr(win, "_src_path", lambda part=None: win.path if part is None or part.start < 2 else "done.mp4")
    monkeypatch.setattr(win, "_name_places", lambda paths, job: asked.append(list(paths)))
    win.hid_now = lambda p: p == "done.mp4"
    monkeypatch.setattr(win, "_save_check", lambda: lambda: True)
    monkeypatch.setattr(clipedit, "export", lambda *a, **k: (False, "not written here"))
    _look(qapp, win, [Part(0, 2, zoom=FIXED), Part(2, 4)], 1.0)
    win.preview.set_boxes([ELSEWHERE])
    assert not win._hid_already()
    win.save(purpose="youtube")
    assert _pump(qapp, lambda: asked and not any(j.win is win for j in qt_clip._SAVES), 60)
    assert asked == [[win.path]] and set(win.saved_hid.values()) == {False}


@pytest.mark.parametrize("ok", [True, False])
def test_an_editor_closed_during_its_export_says_what_becomes_of_it(qapp, reg, tmp_path, monkeypatch, ok):
    """Test round 1.65: "macht es Sinn da eine meldung aufzupoppen? die aufnahme wird trotzdem erstellt auch wenn man es schliesst"."""
    win = _wishes(test_montage._window(qapp, _video(str(tmp_path / "a.mkv")), tmp_path, reg))      # closed here, and then it is gone
    go, told = threading.Event(), []
    monkeypatch.setattr(clipedit, "export", lambda *a, **k: (go.wait(30) and ok, "" if ok else "full"))
    win.on_away = lambda what, text: told.append((what, text))
    _look(qapp, win, [Part(0, 2)], 1.0)
    win._censor_on = False
    win.save(purpose="youtube")
    name = os.path.basename(next(j.out for j in qt_clip._SAVES if j.win is win))
    assert not told
    win.close()
    assert win._closed and [w for w, _t in told] == ["goes on"] and name in told[0][1]
    go.set()
    assert _pump(qapp, lambda: len(told) > 1, 30)
    assert told[1] == (("saved", name) if ok else ("failed", i18n._("Clip nicht gespeichert: {why}", why="full"))) and len(told) == 2


def test_a_recording_replaced_during_the_search_is_not_exported(editor, qapp, tmp_path, monkeypatch):
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 1.0)
    win.preview.set_boxes([ELSEWHERE])
    asked = []
    monkeypatch.setattr(win, "_save_check", lambda: lambda: not asked)
    monkeypatch.setattr(win, "_name_places", lambda *_a: asked.append(1) or {})
    win.mode_box.setCurrentIndex(win.mode_box.findData("exact"))
    win.save()
    assert _pump(qapp, lambda: asked and not any(j.win is win for j in qt_clip._SAVES), 60)
    assert not win._last_out and i18n._("eine Aufnahme wurde inzwischen ersetzt") in win.status.text()


def test_borders_cut_off_by_the_editor_itself_are_left_to_the_upload(editor, qapp, tmp_path):
    """The editor chose „Ohne schwarze Ränder“, that counted as a cut, and the names went to YouTube readable."""
    win = editor(_with_names(str(tmp_path / "b.mkv"), game=(480, 270)))
    assert _pump(qapp, lambda: win.crop_box.currentData() == "content", 30)
    _look(qapp, win, [Part(0, 4)], 1.0)
    win.preview.set_boxes([ELSEWHERE])
    out = _written(qapp, win)
    assert win.saved_edited == {out: False} and win.saved_open == {out: False} and all(_green(out))


def test_an_export_that_does_not_find_the_places_is_not_sent(editor, qapp, tmp_path, monkeypatch):
    from fogscout import uploadcover

    def unsure(*_a):
        raise uploadcover.Unsure("dark")
    monkeypatch.setattr(uploadcover, "look", unsure)
    win = editor(_with_names(str(tmp_path / "n.mkv")))
    _look(qapp, win, [Part(0, 4, zoom=FIXED)], 1.0)
    win.preview.set_boxes([ELSEWHERE])
    out = _written(qapp, win)
    assert win.saved_edited == {out: False} and win.saved_open == {out: True}
