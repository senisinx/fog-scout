"""FSC-0107: a montage of several picture formats – each censor box hides its place on the first recording's picture and, on a
recording of another format, the same of the game too: in every export, a still, the preview and what an AI is shown. Compared are
pictures. Generated recordings with one green mark in the game picture on a pink ground; nothing is sent."""
import os
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QMouseEvent  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from fogscout import askai, clipedit, hudnames, keptboxes, sequence  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402
import test_check_pictures as check  # noqa: E402

pytestmark = pytest.mark.skipif(zoom.FF is None, reason="imageio-ffmpeg not installed")
qapp, reg, editor, montage = zoom.qapp, zoom.reg, zoom.editor, check.montage                 # the fixtures
GREEN, PINK = zoom.GREEN, zoom.PINK
SIZES = {"16:9": (640, 360), "21:9": (860, 360), "4:3": (480, 360)}                          # 4:3: the game lies in its middle
NAME = (0.10, 0.07, 0.08, 0.08)                                                              # in the game picture
PAIRS = [(a, b) for a in SIZES for b in SIZES if a != b]
ORDERS = pytest.mark.parametrize("first, other", [("21:9", "16:9"), ("16:9", "21:9")])
ALL = pytest.mark.parametrize("first, other", PAIRS)


def _info(shape):
    return clipedit.Info(4.0, *SIZES[shape], 30.0, 0)


def _at(shape):
    """Where the mark is in a picture of ``shape``."""
    (w, h), (x, y, nw, nh) = SIZES[shape], NAME
    gx, gy, gw, gh = hudnames.game_rect(w, h)
    return [(gx + x * gw) / w, (gy + y * gh) / h, nw * gw / w, nh * gh / h]


def _box(shape, *window):
    """A box drawn close around it."""
    x, y, w, h = _at(shape)
    return [x - 0.012, y - 0.012, w + 0.024, h + 0.024, *window]


@pytest.fixture(scope="module")
def video(tmp_path_factory):
    folder, made = tmp_path_factory.mktemp("formats"), {}

    def make(shape, bars=False):
        """``bars``: what is not the game is black, as on a screen; else the whole picture is pink."""
        if (shape, bars) not in made:
            w, h = SIZES[shape]
            gx, gy, gw, gh = (round(v) for v in hudnames.game_rect(w, h))
            x, y, bw, bh = (round(v * s) for v, s in zip(_at(shape), (w, h, w, h)))
            ground = (0, 0, w, h) if not bars else (gx, gy, gw, gh)
            draw = "".join("drawbox=x={}:y={}:w={}:h={}".format(*at) + f":color={c}:t=fill," for at, c in
                           ((ground, "0xff00ff"), ((x, y, bw, bh), "0x00dc00")))
            path = str(folder / f"{shape.replace(':', '-')}{'-bars' * bars}.mkv")
            subprocess.run([zoom.FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:r=30:d=4",
                            "-vf", draw.rstrip(","), "-c:v", "libx264", "-g", "30", "-crf", "10", "-pix_fmt", "yuv444p", path],
                           check=True, timeout=120)
            made[shape, bars] = path
        return made[shape, bars]
    return make


def _bare(tmp_path, paths, parts, censor, seconds, mode="exact", **kw):
    """The seconds of the finished clip whose picture shows the mark; none is hidden as a whole."""
    out = str(tmp_path / f"out-{mode}.{'gif' if mode == 'gif' else 'mp4'}")
    ok, why = clipedit.export(paths[0], clipedit.Edit(parts, sources=paths, **kw), out, mode, zoom.FF, censor=censor, censor_style="black")
    assert ok, why
    info = clipedit.probe(out, zoom.FF)
    pictures = [clipedit.frame_at(out, t, info.height, info, zoom.FF) for t in seconds]
    assert all(zoom._where(p, PINK) for p in pictures)
    return [t for t, p in zip(seconds, pictures) if zoom._where(p, GREEN)]


BOTH_PARTS, SEEN = [Part(0, 1), Part(0, 1, src=1)], [0.1, 0.5, 0.9, 1.1, 1.5, 1.9]


# ------------------------------------------------------------------ the export
@ALL
@pytest.mark.parametrize("bars", [False, True], ids=["whole", "bars"])
def test_the_name_is_hidden_in_every_recording(video, tmp_path, first, other, bars):
    paths = [video(first, bars), video(other, bars)]
    assert _bare(tmp_path, paths, BOTH_PARTS, None, SEEN) == SEEN                            # it is in both
    assert _bare(tmp_path, paths, BOTH_PARTS, [_box(first)], SEEN) == []
    assert _bare(tmp_path, paths, BOTH_PARTS[::-1], [_box(first)], SEEN) == []               # the other one is seen first
    assert _bare(tmp_path, paths, BOTH_PARTS[1:], [_box(first)], [0.1, 0.9]) == []           # only the other one is left


@ALL
def test_the_place_of_the_first_recording_is_hidden_as_before(video, tmp_path, first, other):
    """A box that was drawn on the other one's picture goes on hiding there what it did."""
    paths = [video(first), video(other)]
    assert not [t for t in _bare(tmp_path, paths, BOTH_PARTS, [_box(other)], SEEN) if t > 1]


@ORDERS
@pytest.mark.parametrize("mode", ["copy", "gif", "discord", "shorts"])
def test_the_same_in_every_kind_of_export(video, tmp_path, first, other, mode):
    paths = [video(first), video(other)]
    assert _bare(tmp_path, paths, BOTH_PARTS, None, SEEN, mode) == SEEN
    assert _bare(tmp_path, paths, BOTH_PARTS, [_box(first)], SEEN, mode) == []
    if mode == "gif":                                                                        # its few colours may leave out the green
        out = str(tmp_path / "out-gif.gif")
        info = clipedit.probe(out, zoom.FF)
        img = clipedit.frame_at(out, 1.5, info.height, info, zoom.FF).convert("RGB")
        x, y, w, h = check._fitted_px(img.size, SIZES[other])
        mx, my, mw, mh = _at(other)
        assert max(img.getpixel((round(x + (mx + mw / 2) * w), round(y + (my + mh / 2) * h)))) < 40


@ORDERS
def test_a_time_counts_for_both_places(video, tmp_path, first, other):
    paths, box = [video(first), video(other)], [_box(first, 1.0, 2.0)]
    parts = [Part(0, 3, src=1)]
    assert _bare(tmp_path, paths, parts, box, [0.5, 0.9, 1.1, 1.5, 1.95, 2.2, 2.9]) == [0.5, 0.9, 2.2, 2.9]
    stills = [Part(0.5, 0.5, hold=1.0, src=1), Part(1.5, 1.5, hold=1.0, src=1), Part(2.5, 2.5, hold=1.0, src=1)]
    assert _bare(tmp_path, paths, stills, box, [0.5, 1.5, 2.5]) == [0.5, 2.5]


@ORDERS
def test_a_crop_and_a_zoom_change_nothing_in_it(video, tmp_path, first, other):
    paths, parts = [video(first), video(other)], [Part(0, 1), Part(0, 1, src=1, zoom=((0.0, 0.0, 0.6, 0.6),) * 2)]
    assert _bare(tmp_path, paths, parts, None, SEEN, crop=(0.0, 0.0, 0.9, 0.9)) == SEEN
    assert _bare(tmp_path, paths, parts, [_box(first)], SEEN, crop=(0.0, 0.0, 0.9, 0.9)) == []


# ------------------------------------------------------------------ the rule
SAME = [((3440, 1440), (2580, 1080)), ((1920, 1080), (1280, 720)), ((1920, 1080), (1366, 768)), ((1440, 1080), (640, 480))]


@pytest.mark.parametrize("sizes", SAME, ids=str)
def test_in_one_format_nothing_changes(monkeypatch, sizes):
    """Neither the boxes nor a letter of what ffmpeg is told."""
    infos = [clipedit.Info(9.0, *size, 30.0, 1) for size in sizes]
    boxes = [(0.1, 0.0, 0.05, 0.08), (0.55555, 0.4, 0.2, 0.2, 1.0, 2.0), (0.0, 0.9, 1.0, 0.1), (0.85, 0.2, 0.15, 0.1)]
    assert keptboxes.on_picture(boxes, *infos) == [list(b) for b in boxes]
    edit = clipedit.Edit([Part(0, 3), Part(1, 4, src=1), Part(1.5, 1.5, hold=1.0, src=1)], sources=["a", "b"])

    def graph():
        return clipedit.edit_graph(edit, infos[0], censor=boxes, infos=infos)
    now = graph()
    monkeypatch.setattr(keptboxes, "on_picture", lambda b, first, own: b)
    assert graph() == now


@ALL
def test_both_places_are_there_once_and_for_the_same_seconds(first, other):
    boxes = [_box(first), _box(first, 1.0, 2.0)]
    got = keptboxes.on_picture(boxes, _info(first), _info(other))
    assert got[:2] == boxes and [b[4:] for b in got] == [[], [1.0, 2.0]] * 2
    x, y, w, h = _at(other)
    for bx, by, bw, bh in (b[:4] for b in got[2:]):
        assert bx <= x and by <= y and bx + bw >= x + w and by + bh >= y + h
        assert 0 <= bx and 0 <= by and bx + bw <= 1.0001 and by + bh <= 1.0001
    assert keptboxes.on_picture([*boxes, got[2]], _info(first), _info(other)).count(got[2]) == 1
    assert keptboxes.on_picture(boxes, _info(first), _info(first)) == boxes
    assert keptboxes.on_picture(boxes, _info(first), clipedit.Info(0, 0, 0, 0, 0)) == boxes  # one that is missing


# ------------------------------------------------------------------ the editor
@pytest.fixture
def two(editor, qapp, video):
    """The big editor with both recordings and a box around the mark of the first one."""
    def make(first, other, *window, boxes=None):
        win = editor(video(first))
        win._media_off = True
        win.preview.set_boxes([_box(first, *window)] if boxes is None else boxes)
        win.timeline.dropped.emit(video(other))
        assert zoom._pump(qapp, lambda: len(win.parts) == 2)
        win.told = win.status.text()
        zoom._look(qapp, win, [Part(0, 2), Part(0, 2, src=1)], 3.0)
        return win
    return make


@ALL
def test_the_preview_shows_it(two, qapp, first, other):
    win = two(first, other)
    assert "zwei Stellen" in win.told
    for at in (3.0, 1.0):
        win.goto(at)
        zoom._still(qapp, win)
        assert zoom._where(zoom._picture(win), GREEN) and zoom._where(zoom._drawn(win), GREEN) is None
    assert win.preview.boxes == [_box(first)] == win._state().boxes                          # nothing of it is kept


@ORDERS
def test_the_preview_shows_it_while_it_plays(two, qapp, first, other):
    win = two(first, other)
    seen = zoom._playing(qapp, win)
    assert any(at > 2.2 for at, _picture, _drawn in seen) and all(zoom._where(p, GREEN) for _at, p, _drawn in seen)
    assert [at for at, _picture, drawn in seen if zoom._where(drawn, GREEN)] == []


@ORDERS
def test_the_preview_shows_it_only_at_its_time(two, qapp, first, other):
    win = two(first, other, 0.5, 1.0)
    for at, bare in ((2.2, True), (2.7, False), (3.5, True)):
        win.goto(at)
        zoom._still(qapp, win)
        assert bool(zoom._where(zoom._drawn(win), GREEN)) == bare
    zoom._look(qapp, win, [Part(0.7, 0.7, hold=1.0, src=1), Part(1.5, 1.5, hold=1.0, src=1)], 0.5)
    assert zoom._where(zoom._drawn(win), GREEN) is None
    win.goto(1.5)
    zoom._still(qapp, win)
    assert zoom._where(zoom._drawn(win), GREEN)


def _mouse(widget, kind, at, buttons=Qt.LeftButton):
    button = Qt.NoButton if kind == QEvent.MouseMove else Qt.LeftButton
    QApplication.sendEvent(widget, QMouseEvent(kind, QPointF(at), QPointF(widget.mapToGlobal(at)), button, buttons, Qt.NoModifier))


@ORDERS
def test_the_second_place_follows_the_box_and_cannot_be_taken(two, qapp, first, other):
    win = two(first, other)
    pv, boxes = win.preview, [_box(first)]
    middle = pv._box_rect(pv.also(boxes, 1)[0]).center()
    assert len(pv.also(boxes, 1)) == 1 and pv.also(boxes, 0) == []
    assert pv._box_at(middle) is None and pv.boxes_seen() == [0]
    win._set_mode("censor")
    zoom._still(qapp, win)
    assert zoom._where(zoom._drawn(win), GREEN) is None
    pv.end_drawing()                                                                         # only what is there can be moved
    start, end = middle, middle + QPointF(60, 40)
    for a, b in ((start, end), (pv._box_rect(boxes[0]).center(), pv._box_rect(boxes[0]).center() + QPointF(0, 60))):
        assert pv.boxes == boxes
        for kind, at, held in ((QEvent.MouseButtonPress, a, Qt.LeftButton), (QEvent.MouseMove, b, Qt.LeftButton)):
            _mouse(pv, kind, at.toPoint(), held)
        moving = zoom._where(zoom._drawn(win), GREEN)
        _mouse(pv, QEvent.MouseButtonRelease, b.toPoint(), Qt.NoButton)
        if a is start:
            assert moving is None
            win._set_mode("censor")
            pv.end_drawing()
    assert moving and pv.boxes != boxes and len(pv.boxes) == 1                               # dragged away: so is the second place
    win.undo()
    assert pv.boxes == boxes and zoom._where(zoom._drawn(win), GREEN) is None


@ORDERS
@pytest.mark.parametrize("held", [False, True], ids=["running", "still"])
def test_a_saved_still_hides_it(two, qapp, tmp_path, first, other, held):
    win = two(first, other, 0.5, 1.0)
    for t, bare in ((0.7, False), (1.5, True)):
        folder, before = str(tmp_path / "Clips"), set()
        if os.path.isdir(folder):
            before = {n for n in os.listdir(folder) if n.endswith(".png")}
        win.save_still(t, Part(t, t, hold=1.0, src=1) if held else Part(0, 2, src=1))
        assert zoom._pump(qapp, lambda: "gespeichert" in win.status.text() and
                          {n for n in os.listdir(folder) if n.endswith(".png")} - before, 60)
        new, = {n for n in os.listdir(folder) if n.endswith(".png")} - before
        with zoom.Image.open(os.path.join(folder, new)) as img:
            assert img.size == SIZES[other] and bool(zoom._where(img, GREEN)) == bare
        win.status.setText("")


def test_the_words_for_another_format_come_only_with_one(two):
    assert "zwei Stellen" not in two("21:9", "16:9", boxes=[]).told
    assert "zwei Stellen" in two("16:9", "4:3").told                                         # bars above and below


# ------------------------------------------------------------------ what an AI is shown, and the local search
@pytest.fixture
def shown(monkeypatch):
    """The pictures made for a question."""
    pictures, real = [], askai.image_block

    def image_block(img, *a):
        pictures.append(img.copy())
        return real(img, *a)
    monkeypatch.setattr(askai, "image_block", image_block)
    return pictures


@ORDERS
@pytest.mark.parametrize("call", ["claude_check", "claude_highlights", "claude_short"])
def test_no_picture_of_a_question_shows_it(montage, video, shown, first, other, call):
    win, ask = montage([video(first), video(other)])
    ask(call)
    bare, all_of_them = [bool(zoom._where(p, GREEN)) for p in shown], len(shown)
    assert all(bare) and all_of_them > 3
    shown.clear()
    win.preview.set_boxes([_box(first)])
    win._censor_on, win._censor_style = False, "black"                                       # hidden there also while it is off
    win._commit()
    ask(call)
    assert len(shown) == all_of_them and not any(zoom._where(p, GREEN) for p in shown) and all(zoom._where(p, PINK) for p in shown)


@ORDERS
def test_the_picture_of_a_wish_and_of_the_found_texts_hide_it(montage, video, shown, qapp, first, other):
    win, _ask = montage([video(first), video(other)])
    win._censor_style = "black"
    win.preview.set_boxes([_box(first)])
    win.goto(6.0)
    zoom._still(qapp, win)
    assert sequence.source_at(win.parts, 6.0)[0] == 1
    win._claude_still_job(win._state())()
    win.preview.set_suggest([[0.6, 0.6, 0.1, 0.1]], src=win.sources[1])
    askai.OPENER.answer = {"names": [1]}
    win.claude_text_names()
    assert zoom._pump(qapp, lambda: not win._claude_busy, 60)
    assert len(shown) == 2 and [zoom._where(p, GREEN) for p in shown] == [None, None]


@ORDERS
def test_the_search_for_text_goes_by_the_boxes_one_sees(two, qapp, first, other):
    """What a box hides besides may cover a name there in part only: it is suggested still."""
    win, asked = two(first, other), []

    class Finder:
        def available(self):
            return True

        def find(self, _img, existing=()):
            asked.append([list(b) for b in existing])
            return []
    win._finder = Finder()
    win.find_text()
    assert zoom._pump(qapp, lambda: not win._text_busy, 30)
    assert asked == [[_box(first)]]


# ------------------------------------------------------------------ rare boxes and files
def test_windows_that_are_nearly_the_same_are_two_boxes():
    boxes = [[0.10, 0.30, 0.08, 0.06, 1.0018, 2], [0.20, 0.30, 0.06, 0.06, 1.0023, 2]]
    got = keptboxes.on_picture(boxes, clipedit.Info(9, 1920, 1080), clipedit.Info(9, 2560, 1080))
    assert [0.2, 0.3, 0.06, 0.06, 1.0018, 2] in got


def test_no_line_is_lost_where_bars_lie_above_and_below():
    box = [0.3, 0.495, 0.1, 0.01]
    _own, (_x, y, _w, h) = keptboxes.on_picture([box], clipedit.Info(9, 1440, 1080), clipedit.Info(9, 3840, 2160))
    assert y <= 0.5 - 0.005 / 0.75 and y + h >= 0.5 + 0.005 / 0.75


def test_a_broken_box_leaves_the_others_their_places():
    good, nan = [0.1, 0.2, 0.1, 0.1], [float("nan"), 0.2, 0.1, 0.1]
    got = keptboxes.on_picture([nan, good], clipedit.Info(9, 1920, 1080), clipedit.Info(9, 2560, 1080))
    assert len(got) == 3 and got[1] == good and got[2][0] == 0.2


@pytest.mark.parametrize("style", clipedit.CENSOR_STYLES)
@pytest.mark.parametrize("box", [[0.8698, 0.20, 0.0102, 0.10], [0.2, 0.99, 0.2, 0.01], [0.995, 0.995, 0.005, 0.005]], ids=str)
def test_a_box_that_is_thin_at_the_edge_can_be_exported(tmp_path, style, box):
    paths = [str(tmp_path / f"{n}.mkv") for n in "ab"]
    for path, size in zip(paths, ("640x270", "256x144")):
        subprocess.run([zoom.FF, "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=gray:s={size}:r=30:d=1", path],
                       check=True, timeout=60)
    ok, why = clipedit.export(paths[0], clipedit.Edit([Part(0, 0.5), Part(0, 0.5, src=1)], sources=paths), str(tmp_path / "out.mp4"),
                              "exact", zoom.FF, censor=[box], censor_style=style)
    assert ok, why


def test_a_recording_replaced_by_one_of_another_format_gives_no_picture(video, tmp_path):
    """Its pictures pressed into the old size showed the name beside the box – in a still and in what an AI is sent."""
    path = str(tmp_path / "round.mkv")
    shutil.copy(video("16:9"), path)
    info = clipedit.probe(path, zoom.FF)
    assert clipedit.frame_at(path, 1.0, 360, info, zoom.FF) is not None
    os.utime(path, (1, 1))                                                                   # only touched
    assert clipedit.frame_at(path, 1.0, 360, info, zoom.FF) is not None
    shutil.copy(video("21:9"), path)
    assert clipedit.frame_at(path, 1.0, 360, info, zoom.FF) is None
    assert clipedit.frame_at(path, 1.0, 360, clipedit.probe(path, zoom.FF), zoom.FF) is not None
