"""FSC-0045: what the big editor's preview shows is what the export has – the black bars of a montage, a ride on a still, a ride
of a very short clip, a drawing with times, the boxes on a short. Compared are pictures: the finished video and the preview.
Generated recordings (test_censor_zoom: a grey one with one green mark), real ffmpeg; nothing is sent."""
import hashlib
import os
import random
import re
import subprocess
import sys
import threading
import time
import types

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)

from fogscout import annotate, clipedit, shorts  # noqa: E402
from fogscout.clipedit import Edit, Part  # noqa: E402

import test_censor_window as window  # noqa: E402
import test_censor_zoom as zoom  # noqa: E402

pytestmark = pytest.mark.skipif(zoom.FF is None, reason="imageio-ffmpeg not installed")
qapp, reg, editor = zoom.qapp, zoom.reg, zoom.editor                                       # the fixtures
FF, GREEN, YELLOW, BLACK, PINK = zoom.FF, zoom.GREEN, zoom.YELLOW, zoom.BLACK, zoom.PINK
SIZES = {"16:9": (640, 360), "4:3": (480, 360), "21:9": (860, 360), "portrait": (360, 640)}
LEFT = ((0.2, 0.25, 0.5, 0.5),) * 2


@pytest.fixture
def two(editor, qapp, tmp_path):
    def make(first="16:9", other="4:3"):
        win = editor(zoom._video(str(tmp_path / "a.mkv"), SIZES[first]))
        win._media_off = True
        win.timeline.dropped.emit(zoom._video(str(tmp_path / "b.mkv"), SIZES[other]))
        assert zoom._pump(qapp, lambda: len(win.parts) == 2)
        return win
    return make


@pytest.fixture
def unhurried(monkeypatch):
    """The player waits for its pictures: on a busy computer it leaves out those that come late, sometimes nearly all."""
    calls = {}

    def monotonic():
        me = threading.current_thread()
        if me.name != "clip-player":
            return time.monotonic()
        calls[me] = calls.get(me, -2) + 1
        time.sleep(0.01)
        return max(0, calls[me]) / 30
    monkeypatch.setattr(clipedit, "time", types.SimpleNamespace(monotonic=monotonic, sleep=time.sleep, time=time.time,
                                                                perf_counter=time.perf_counter))


def _on_view(win, colour, off=110):
    """Where the colour is on what the user sees, in fractions of the picture on display."""
    f = win.preview.view_rect().toRect()
    return zoom._share(zoom._drawn(win).crop((f.left() + 1, f.top() + 1, f.right(), f.bottom())), colour, off)


def _short(qapp, win, layout="crop"):
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win._short_set(shorts.ShortSpec(layout=layout))
    win.short_view_box.setChecked(True)
    zoom._still(qapp, win)


# ------------------------------------------------------------------ the black bars of a montage
@pytest.mark.parametrize("ride", [None, LEFT, zoom.RIDE], ids=["no zoom", "zoom", "ride"])
@pytest.mark.parametrize("first, other", [("16:9", "4:3"), ("16:9", "21:9"), ("16:9", "portrait"), ("4:3", "16:9"),
                                          ("21:9", "16:9")])
def test_a_recording_of_another_format_is_shown_with_its_bars(two, qapp, tmp_path, unhurried, first, other, ride):
    win = two(first, other)
    zoom._look(qapp, win, [Part(0, 0.5), Part(0, 1.5, src=1, zoom=ride)], 1.0)
    win.preview.set_boxes([[0.02, 0.02, 0.08, 0.1]])
    real = zoom._export(win, tmp_path, [1.0])[0]
    assert zoom._picture(win).size[0] / zoom._picture(win).size[1] == pytest.approx(real.width / real.height, abs=0.01)
    assert zoom._share(zoom._picture(win)) == pytest.approx(zoom._share(real), abs=0.012)
    assert _on_view(win, GREEN) == pytest.approx(zoom._share(real), abs=0.012)
    assert _on_view(win, BLACK, 40) == pytest.approx(zoom._share(real, BLACK, 40), abs=0.012)          # the bars and the box
    played = [p for t, p, _d in zoom._playing(qapp, win) if t > 0.7]
    assert played and all(p.size == zoom._picture(win).size for p in played)
    if ride is not zoom.RIDE:
        assert zoom._share(played[len(played) // 2]) == pytest.approx(zoom._share(real), abs=0.012)


@pytest.mark.parametrize("ride", [None, LEFT], ids=["no zoom", "zoom"])
def test_what_is_drawn_on_it_lies_there_in_the_clip(two, qapp, tmp_path, ride):
    """A box, a rectangle and the crop frame; the box also past the picture, out on the bar."""
    win = two()
    zoom._look(qapp, win, [Part(0, 1), Part(0, 3, src=1, zoom=ride)], 2.0)
    win._censor_on = False
    win.preview.set_look(False, "black")
    zoom._mode(qapp, win, "draw")
    win.draw_btns["rect"].setChecked(True)
    zoom._drag_over_the_mark(win, 14)
    zoom._mode(qapp, win, "select")
    line = zoom._share(zoom._export(win, tmp_path, [2.0])[0], YELLOW, 90)
    assert line and _on_view(win, YELLOW, 90) == pytest.approx(line, abs=0.02)
    win.crop_box.setCurrentIndex(win.crop_box.findData("free"))
    win.preview.set_crop((0.25, 0.2, 0.5, 0.6))
    win._commit()
    zoom._still(qapp, win)
    x, y, w, h = zoom._share(zoom._picture(win))
    assert zoom._share(zoom._export(win, tmp_path, [2.0])[0]) == pytest.approx(
        ((x - 0.25) / 0.5, (y - 0.2) / 0.6, w / 0.5, h / 0.6), abs=0.02)
    win.preview.set_crop(None)
    win._commit()
    win.preview.set_shapes([])
    win._censor_on = True
    zoom._mode(qapp, win, "censor")
    left, top, right, bottom = zoom._where(zoom._drawn(win), GREEN)
    zoom._drag(win, (left - 6, top - 6), (int(win.preview.view_rect().right()) - 2, bottom + 6))
    x, _y, w, _h = win.preview.boxes[0][:4]
    assert x + w == pytest.approx(1.0, abs=0.01)
    assert zoom._where(zoom._export(win, tmp_path, [2.0])[0], GREEN) is None


def test_the_place_is_the_one_ffmpeg_takes():
    """Every size of a recording against every other: reckoned here, measured there (clipedit.fitted)."""
    sizes = [(640, 360), (480, 360), (860, 360), (360, 640), (1720, 720), (1280, 1024), (1366, 768), (854, 480), (202, 360)]
    for own in sizes:
        for into in sizes[:6]:
            infos = [clipedit.Info(1.0, *s, 30.0, 0) for s in (own, into)]
            assert clipedit.fit_place(own, into) == pytest.approx(clipedit.fitted(*infos, FF), abs=1e-9), (own, into)


def test_a_short_of_a_montage_has_them_too(two, qapp, tmp_path):
    win = two()
    zoom._look(qapp, win, [Part(0, 1), Part(0, 3, src=1)], 2.0)
    _short(qapp, win, "blur")
    assert zoom._share(zoom._picture(win)) == pytest.approx(zoom._share(zoom._export(win, tmp_path, [2.0], "shorts")[0]), abs=0.015)


# ------------------------------------------------------------------ a ride on a still
def test_a_still_with_a_ride_moves(editor, qapp, tmp_path, unhurried):
    win = editor()
    zoom._look(qapp, win, [Part(1, 1, hold=2.0, zoom=zoom.RIDE), Part(0, 1)], 0.0)
    win.preview.set_boxes([[0.6, 0.6, 0.06, 0.08]])
    times = (0.1, 0.5, 1.0, 1.9)
    real = zoom._export(win, tmp_path, times)
    for t, picture in zip(times, real):
        win.goto(t)
        zoom._still(qapp, win)
        assert zoom._share(zoom._picture(win)) == pytest.approx(zoom._share(picture), abs=0.012), t
        assert _on_view(win, BLACK, 40) == pytest.approx(zoom._share(picture, BLACK, 40), abs=0.012), t
    played = [(t, p) for t, p, _d in zoom._playing(qapp, win) if t < 1.95]
    assert len(played) > 10                                                   # not one picture for all of it
    for t, picture in played[::len(played) // 6]:
        assert zoom._share(picture) == pytest.approx(zoom._wanted(zoom.RIDE, t / 2), abs=0.012), t


def test_a_still_with_a_ride_goes_on_from_the_middle(editor, qapp, unhurried, monkeypatch):
    """Played from there on to its end, and what comes after it is played too."""
    win = editor()
    zoom._look(qapp, win, [Part(1, 1, hold=2.0, zoom=zoom.RIDE), Part(0, 1)], 1.5)
    seen, real = [], win.preview.set_frame

    def set_frame(img, *a, **k):
        real(img, *a, **k)
        if win.playing:
            seen.append((win.pos, zoom._pil(img)))
    win.preview.set_frame = set_frame
    made, player = [], clipedit.FramePlayer                    # what the window leaves out on a slow computer counts too

    def counting(path, start, info, on_frame, on_end, **k):
        return player(path, start, info, lambda t, img: (made.append(bool(k.get("hold"))), on_frame(t, img)), on_end, **k)
    monkeypatch.setattr(clipedit, "FramePlayer", counting)
    win._media_off = True
    win.toggle_play()
    assert zoom._pump(qapp, lambda: not win.playing, 30)
    still = [(t, p) for t, p in seen if t < 1.95]
    assert still and seen[-1][0] > 2.5
    assert zoom._share(still[0][1]) == pytest.approx(zoom._wanted(zoom.RIDE, still[0][0] / 2), abs=0.012)
    assert zoom._share(still[-1][1]) == pytest.approx(zoom._wanted(zoom.RIDE, still[-1][0] / 2), abs=0.012)
    assert made.count(True) >= 14                                             # 1.5 to 2.0 s are 15 pictures: to the end of it


# ------------------------------------------------------------------ a ride of a very short clip
CORNERS = ((0.0, 0.0, 0.1, 0.1), (0.9, 0.0, 0.1, 0.1))


def test_a_ride_of_a_fifth_of_a_second_is_shown_where_it_is(tmp_path):
    """Ten times large, half a millisecond of its length is some 15 pixels."""
    path = str(tmp_path / "strip.mp4")                                        # (an .mkv keeps the times of its pictures in whole ms)
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=c=0x606060:s=960x540:r=30:d=1",
                    "-vf", "drawbox=x=614:y=20:w=20:h=16:color=0x00dc00:t=fill", "-c:v", "libx264", "-crf", "6", "-pix_fmt", "yuv444p",
                    path], check=True, timeout=120)
    info, part, out = clipedit.probe(path, FF), Part(0, 0.20049, zoom=CORNERS), str(tmp_path / "o.mp4")
    ok, why = clipedit.export(path, Edit([part]), out, "exact", FF, info=info)
    assert ok, why
    real = clipedit.frame_at(out, 4 / 30, 540, clipedit.probe(out, FF), FF)
    shown = clipedit.frame_at(path, 4 / 30, 540, info, FF, vf=clipedit.preview_filters(part, 960, 540, t0=4 / 30, still=True))
    left, right = zoom._where(real, GREEN), zoom._where(shown, GREEN)
    assert abs((left[0] + left[2]) - (right[0] + right[2])) / 2 <= 4           # their middles


@pytest.mark.parametrize("back", [False, True], ids=["forwards", "backwards"])
@pytest.mark.parametrize("start", [0.0, 1.2345])
@pytest.mark.parametrize("seconds", [0.10049, 0.5005, 3.00051])
def test_the_boxes_go_with_the_ride_as_the_filter_reckons_it(seconds, start, back):
    """The part of the picture the boxes are drawn on, against the numbers in the export's own filter."""
    part = Part(start, start + seconds, zoom=CORNERS, reverse=back)
    info = clipedit.Info(10.0, 960, 540, 30.0, 0)
    graph = clipedit.edit_graph(Edit([part]), info)[0]
    off, dur = map(float, re.search(r"clip\(\(t-([\d.-]+)\)/([\d.]+),0,1\)", graph).groups())
    for i in range(1, 60):
        t = start + seconds * i / 60
        k = min(max((t - round(start, 3) - off) / dur, 0.0), 1.0)
        x = 0.9 * (1 - k if back else k)
        assert abs(clipedit.preview_seen(part, 960, 540, t)[0] - x) * 9600 <= 2.1, t       # (the picture has even places)


# ------------------------------------------------------------------ a drawing with times
def _shape(t0, t1, **kw):
    return annotate.Shape("line", [(0.45, 0.2), (0.75, 0.2)], kw.pop("colour", "#000000"), 0.2, t0=t0, t1=t1, **kw)


@pytest.mark.parametrize("rate", ["30", "60", "30000/1001"])
def test_a_drawing_is_on_the_picture_its_time_was_chosen_on(tmp_path, rate):
    """From here on, until here: chosen between two pictures it is on the one that was on display."""
    path = window._numbered(str(tmp_path / "n.mkv"), rate)
    info, bare, other = clipedit.probe(path, FF), [], []
    for t in (0.5, 0.5 + 40.5 / info.fps, 1.21, 1.5 + 0.2 / info.fps):
        shown = window._number(clipedit.frame_at(path, t, 80, info=info, ffmpeg=FF))
        for span in ((0.0, t), (t, 2.4), (t, None), (None, t)):
            out = str(tmp_path / "d.mp4")
            ok, why = clipedit.export(path, Edit([Part(0.4996, 2.0)], shapes=[_shape(*span)]), out, "exact", FF, info=info)
            assert ok, why
            drawn = {window._number(p): p.getpixel((160, 16)) < 125 for p in window._pictures(out)}
            bare += [] if drawn[shown] else [(span, round(t, 4))]
            other.append((span, drawn))
    assert bare == []
    for span, drawn in other:                                                 # and the preview says the same of every picture
        assert [n for n, on in drawn.items() if on != clipedit.shape_shows(_shape(*span), n / info.fps, info.fps)] == [], span


def test_a_drawing_is_on_a_still_as_a_box_is(tmp_path):
    path = window._numbered(str(tmp_path / "n.mkv"), "30")
    info = clipedit.probe(path, FF)
    at = 0.5 + 0.4 / 30
    for span, on in (((0.0, at - 0.2 / 30), True), ((at + 0.2 / 30, 2.0), True), ((0.0, 0.3), False), ((0.8, 2.0), False)):
        out = str(tmp_path / "s.mp4")
        ok, why = clipedit.export(path, Edit([Part(at, at, hold=0.5)], shapes=[_shape(*span)]), out, "exact", FF, info=info)
        assert ok, why
        assert {p.getpixel((160, 16)) < 125 for p in window._pictures(out)} == {on}, span
        assert clipedit.shape_shows(_shape(*span), at, 30.0, still=True) == on


@pytest.mark.parametrize("part", [Part(0, 3), Part(1.01, 1.01, hold=2.0)], ids=["clip", "still"])
def test_the_preview_shows_a_drawing_when_the_clip_has_it(editor, qapp, tmp_path, part):
    win = editor()
    at = 1.0 if part.hold else 1.01                                           # (between two pictures)
    zoom._look(qapp, win, [part], at)
    for span in ((1.012, None), (None, 1.008), (1.2, None), (None, 0.8)):
        win.preview.set_shapes([_shape(*span, colour="#ffd23f")])
        win._commit()
        zoom._still(qapp, win)
        real = zoom._export(win, tmp_path, [at])[0]
        assert bool(zoom._where(zoom._drawn(win), YELLOW, 90)) == bool(zoom._where(real, YELLOW, 90)), span


# ------------------------------------------------------------------ many boxes
def test_a_cut_with_very_many_boxes(tmp_path):
    """Longer than a command line may be on Windows; the folder for it is gone afterwards."""
    path = zoom._video(str(tmp_path / "a.mkv"))
    info, runs = clipedit.probe(path, FF), []

    def run(args):
        runs.append((args, os.path.dirname(args[args.index("-/filter_complex") + 1]) if "-/filter_complex" in args else ""))
        p = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=240)
        return p.returncode, p.stderr
    many = [[*zoom.AROUND, i / 200, (i + 1) / 200] for i in range(800)]
    out = str(tmp_path / "o.mp4")
    ok, why = clipedit.cut(path, 0.2, 3.8, out, "exact", FF, info=info, censor=many, censor_style="black", run=run)
    assert ok, why
    (_args, folder), = runs
    assert folder and not os.path.exists(folder)
    made = clipedit.probe(out, FF)
    assert [zoom._where(clipedit.frame_at(out, t, 360, made, FF), GREEN) for t in (0.2, 1.8, 3.4)] == [None] * 3
    clipedit.cut(path, 0.5, 2.5, out, "exact", FF, info=info, censor=many[100:103], run=lambda a: runs.append((a, "")) or (1, b""))
    assert "-filter_complex" in runs[-1][0]                                   # a short one stays where it was


# ------------------------------------------------------------------ the boxes on a short
@pytest.mark.parametrize("layout", ["crop", "blur"])
@pytest.mark.parametrize("ride", [None, zoom.FIXED], ids=["no zoom", "zoom"])
def test_the_short_shows_the_boxes(editor, qapp, tmp_path, layout, ride, unhurried):
    win = editor()
    zoom._look(qapp, win, [Part(0, 2, zoom=ride)], 1.0)
    win.preview.set_boxes([[0.45, 0.4, 0.1, 0.2], [*zoom.AROUND, 0.5, 1.5]])
    win._commit()
    _short(qapp, win, layout)
    real = zoom._export(win, tmp_path, [1.0], "shorts")[0]
    want = zoom._share(real, BLACK, 20)
    assert want and zoom._share(zoom._picture(win), BLACK, 20) == pytest.approx(want, abs=0.02)
    assert zoom._where(zoom._picture(win), GREEN) is None
    if ride is None and layout == "blur":
        bare = [t for t, p, _d in zoom._playing(qapp, win) if zoom._where(p, GREEN)]
        assert bare and all(t < 0.51 or t > 1.49 for t in bare)


def test_the_boxes_of_a_short_follow_what_is_changed(editor, qapp):
    win = editor()
    zoom._look(qapp, win, [Part(0, 4)], 2.0)
    win.preview.set_boxes([zoom.AROUND])
    win._commit()
    _short(qapp, win, "blur")
    assert zoom._where(zoom._picture(win), GREEN) is None
    win._censor_toggled(False)
    zoom._still(qapp, win)
    assert zoom._where(zoom._picture(win), GREEN)
    win.undo()
    zoom._still(qapp, win)
    assert zoom._where(zoom._picture(win), GREEN) is None


def test_a_short_of_a_montage_hides_the_place_of_the_other_format_too(editor, qapp, tmp_path):
    """keptboxes.on_picture: the same place of the game."""
    a, b = zoom._video(str(tmp_path / "a.mkv")), zoom._video(str(tmp_path / "b.mkv"), (860, 360))
    win = editor(a)
    win.timeline.dropped.emit(b)
    assert zoom._pump(qapp, lambda: len(win.parts) == 2)
    zoom._look(qapp, win, [Part(0, 1), Part(0, 3, src=1)], 2.0)
    win.preview.set_boxes([[0.55, 0.4, 0.1, 0.1]])
    win._commit()
    _short(qapp, win, "blur")
    want = zoom._share(zoom._export(win, tmp_path, [2.0], "shorts")[0], BLACK, 20)
    assert want and zoom._share(zoom._picture(win), BLACK, 20) == pytest.approx(want, abs=0.02)


@pytest.mark.parametrize("rate, start, window", [(60, 0.0, (0.0, 1.0)), (30, 0.0, (1.1, 1.5)), (60, 0.108, (0.507, 1.01))])
def test_a_short_never_shows_a_picture_hidden_that_the_clip_has_open(editor, qapp, tmp_path, unhurried, rate, start, window):
    """At the ends of a box's time, on single pictures and while it plays: rather one that is open, never one too many."""
    path = str(tmp_path / "r.mp4")
    subprocess.run([FF, "-loglevel", "error", "-y", "-i", zoom._video(str(tmp_path / "g.mkv")), "-vf", f"fps={rate}", "-c:v",
                    "libx264", "-g", "30", "-crf", "10", "-pix_fmt", "yuv420p", path], check=True, timeout=120)
    win = editor(path)
    zoom._look(qapp, win, [Part(start, 2.0)], 0.5)
    win.preview.set_boxes([[*zoom.AROUND, *window]])
    win._commit()
    _short(qapp, win, "blur")
    out = str(tmp_path / "s.mp4")
    ok, why = clipedit.export(win.path, win.edit_plan(), out, "shorts", FF, info=win.info, **win._censor_args())
    assert ok, why
    info = clipedit.probe(out, FF)
    clip = {k: zoom._where(img.resize((270, 480)), GREEN) is None for k, img in
            clipedit.frames_from(out, 0.0, 200, info.height, info, FF)}
    edges = [round((t - start) * rate) + d for t in window for d in range(-3, 5)]
    seen = {}
    for k in sorted({k for k in edges if 0 <= k < len(clip) - 1}):
        win.goto(k / rate)
        zoom._still(qapp, win)
        seen[k] = zoom._where(zoom._picture(win), GREEN) is None
    played = {round(t * rate): zoom._where(p, GREEN) is None for t, p, _d in zoom._playing(qapp, win)}
    for shown in (seen, played):
        assert True in shown.values() and False in shown.values()
        assert [k for k, hidden in shown.items() if hidden and not any(clip.get(k + d, True) for d in ((0,) if not start else (-1, 0, 1)))] == []
        assert sum(clip.get(k, False) and not hidden for k, hidden in shown.items()) <= 4       # it does show the boxes


def test_a_box_on_a_smaller_picture_lies_inside_the_one_of_the_clip():
    g = random.Random(45)
    boxes = [([0.5017, 0.4, 0.2, 0.2], (3840, 2160), (960, 540))]
    for _i in range(3000):
        own = g.choice([(3840, 2160), (2560, 1440), (3440, 1440), (1920, 1080), (640, 360), (1290, 540)])
        x, y = g.random() * 0.95, g.random() * 0.95
        boxes.append(([x, y, g.random() * (1 - x), g.random() * (1 - y)], own, (round(own[0] * 540 / own[1] / 2) * 2, 540)))
    for box, own, small in boxes:
        x, y, w, h = clipedit.box_px(box, *own)
        inside = clipedit.box_inside([*box, 1.0, 2.0], own, small)
        kx, ky = small[0] / own[0], small[1] / own[1]
        if inside is None:
            assert w * kx < 4 or h * ky < 4
            continue
        a, b, c, d = clipedit.box_px(inside, *small)
        assert inside[4:] == [1.0, 2.0] and c > 0 and d > 0
        assert x * kx - 1e-6 <= a < x * kx + 2 and (x + w) * kx - 2 < a + c <= (x + w) * kx + 1e-6, (box, own)
        assert y * ky - 1e-6 <= b < y * ky + 2 and (y + h) * ky - 2 < b + d <= (y + h) * ky + 1e-6, (box, own)


# ------------------------------------------------------------------ what the status line says
def test_the_status_line_tells_to_take_the_suggestions_only_where_it_can_be_done(two, qapp):
    class Finder:
        def available(self):
            return True

        def find(self, img, existing):
            return [list(zoom._share(img))]
    win = two()
    zoom._look(qapp, win, [Part(0, 2), Part(0, 2, src=1)], 1.0)
    win._finder = Finder()
    win.find_text()
    win.goto(3.0)                                                             # the playhead goes on to the other recording
    assert zoom._pump(qapp, lambda: win.preview.suggest)
    zoom._still(qapp, win)
    assert not win.preview.suggest_fits() and "a.mkv" in win.status.text() and "„Übernehmen“ verdeckt" not in win.status.text()
    win.goto(1.0)
    zoom._still(qapp, win)
    assert win.preview.suggest_fits() and "1 Textstellen gefunden" in win.status.text()
    win.goto(3.0)
    zoom._still(qapp, win)
    assert "a.mkv" in win.status.text()
    win.status.setText("etwas anderes")                                       # another message is left alone
    win.goto(1.0)
    zoom._still(qapp, win)
    assert win.status.text() == "etwas anderes"


# ------------------------------------------------------------------ projects from before
DRAWN = ("Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch angezeigt. Bitte prüfe "
         "jede Zeichnung vor dem Export.")


@pytest.mark.parametrize("ride, said", [(zoom.FIXED, True), (None, False)], ids=["zoom", "no zoom"])
def test_an_old_project_with_a_zoom_and_only_drawings_says_so_once(editor, qapp, reg, tmp_path, monkeypatch, ride, said):
    real = zoom._look

    def look(qapp, win, *a, **k):
        real(qapp, win, *a, **k)
        win.preview.set_shapes([_shape(None, None)])
    monkeypatch.setattr(zoom, "_look", look)
    path, file = zoom._project(qapp, editor, tmp_path, [Part(0, 3.5, zoom=ride)], [])
    win = editor(path)
    zoom._pump(qapp, lambda: win.notice.isVisible(), 3)
    assert win.preview.shapes and win.notice.isVisible() == said
    if not said:
        return
    assert win.notice.text.text() == DRAWN
    win.notice.choose("ok")
    assert reg.wait_idle(20)
    editor.close(win)
    again = editor(path)
    zoom._pump(qapp, lambda: False, 1.0)
    assert not again.notice.isVisible() and again.preview.shapes


# ------------------------------------------------------------------ the export is what it was
def test_a_clip_without_drawings_and_boxes_has_the_filters_it_had():
    """Word for word, as before FSC-0045."""
    info, other = clipedit.Info(4.0, 640, 360, 30.0, 0), clipedit.Info(4.0, 480, 360, 30.0, 0)
    parts = [Part(0, 1.00049, zoom=zoom.RIDE), Part(1, 1, hold=0.5, zoom=zoom.RIDE), Part(0, 2, src=1, zoom=LEFT)]
    graph = clipedit.edit_graph(Edit(parts, sources=["a", "b"]), info, infos=[info, other])[0]
    assert hashlib.sha256(graph.encode()).hexdigest() == "5e0a0c8c4752e95d26ca9c07ebff416db9362dee6fe050128f7d50bdc8d6b486", graph
