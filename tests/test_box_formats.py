"""FSC-0086: a censor box remembered on one picture format hides the same of the game on another one – 3440x1440 to 1920x1080
and back, in the big editor, the small one and „Schnell teilen“. Compared are the pictures of the finished clip. Generated
recordings with one green mark in the game picture; nothing is sent."""
import os
import shutil
import subprocess
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, config, keptboxes  # noqa: E402

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import qt_clip  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402
import test_kept_boxes as boxes  # noqa: E402

needs_ffmpeg = boxes.needs_ffmpeg
qapp, reg, editor, settings, opened, page = (boxes.qapp, boxes.reg, boxes.editor, boxes.settings, boxes.opened, boxes.page)   # fixtures
SIZES = {"16:9": (640, 360), "21:9": (860, 360)}                                             # as 1920x1080 and 3440x1440
PART = {k: clipedit.game_part(*size) for k, size in SIZES.items()}
NAME = (0.10, 0.40, 0.08, 0.08)                                                              # in the game picture
BOTH = pytest.mark.parametrize("made, new", [("21:9", "16:9"), ("16:9", "21:9")])


def _at(shape, name=NAME):
    """Where that is in a picture of ``shape``."""
    part = PART[shape]
    return [(1 - part) / 2 + name[0] * part, name[1], name[2] * part, name[3]]


def _names(shape):
    return [round(v, 4) for v in clipedit.names_box(*SIZES[shape])]


@pytest.fixture
def video(tmp_path):
    """A recording of ``shape`` with a green name; a pink ground tells what is not hidden."""
    def make(shape, name=NAME):
        w, h = SIZES[shape]
        x, y, bw, bh = (round(v * s) for v, s in zip(_at(shape, name), (w, h, w, h)))
        path = str(tmp_path / f"{shape.replace(':', '-')}.mkv")
        subprocess.run([zoom.FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", f"color=c=0xff00ff:s={w}x{h}:r=30:d=4",
                        "-vf", f"drawbox=x={x}:y={y}:w={bw}:h={bh}:color=0x00dc00:t=fill", "-c:v", "libx264", "-g", "30", "-crf", "10",
                        "-pix_fmt", "yuv444p", path], check=True, timeout=120)
        return path
    return make


@pytest.fixture
def small(qapp, tmp_path, settings):
    made = []

    def make(path, player=False):
        win = qt_clip.ClipWindow(path, [], str(tmp_path / "Clips"), sound=False, player_only=player, censor_on=True, censor_style="black",
                                 censor_boxes=boxes._entries(settings), on_setting=settings.__setitem__)
        win.kept_now = lambda: boxes._entries(settings)
        win.resize(900, 800)
        win.show()
        made.append(win)
        assert zoom._pump(qapp, lambda: win.preview._img is not None, 30)
        if player:
            win.share_btn.click()
        return win
    yield make
    for win in made:
        win.close()


def _hides(win, tmp_path, shape, name=NAME, spare=4):
    """The clip shows nothing of the name, and black is there and only little beside it."""
    img = zoom._export(win, tmp_path, [2.0])[0]
    assert zoom._where(img, zoom.GREEN) is None
    left, top, right, bottom = zoom._where(img, zoom.BLACK, 40)
    x, y, w, h = (v * s for v, s in zip(_at(shape, name), (img.width, img.height) * 2))
    assert x - spare <= left <= x and right - spare <= x + w <= right and y - spare <= top <= y and bottom - spare <= y + h <= bottom


# ---- at the pixel
@needs_ffmpeg
@BOTH
@pytest.mark.parametrize("kind", ["big", "small", "share"])
def test_what_was_hidden_there_is_hidden_here(opened, small, video, settings, tmp_path, made, new, kind):
    first = opened([], video(made))
    x, y, w, h = _at(made)
    first.preview.add_box([x - 0.002, y - 0.004, w + 0.004, h + 0.008])                       # drawn close around it
    _hides(first, tmp_path, made, spare=6)
    assert [e[4:] for e in boxes._entries(settings)] == [[PART[made]]]
    before = boxes._entries(settings)
    win = opened(path=video(new)) if kind == "big" else small(video(new), kind == "share")
    _hides(win, tmp_path, new, spare=6)
    assert boxes._entries(settings) == before and "älteren Version" not in win.status.text()  # looking changes nothing


@needs_ffmpeg
@BOTH
def test_the_names_box_of_an_older_version_hides_the_names(opened, video, settings, tmp_path, made, new):
    """The setting as older versions left it: only the place."""
    at_edge = [clipedit.NAMES_BOX[0], clipedit.NAMES_BOX[1], 0.02, 0.05]                      # the first name begins there
    settings["clip_censor_boxes"] = [_names(made)]
    win = opened(path=video(new, at_edge))
    assert win.preview.boxes == [pytest.approx(_names(new), abs=0.0003)] and "älteren Version" not in win.status.text()
    assert zoom._where(zoom._export(win, tmp_path, [2.0])[0], zoom.GREEN) is None
    win._add_names_box()                                                                     # it is there already
    assert len(win.preview.boxes) == 1 and len(boxes._entries(settings)) == 1


@needs_ffmpeg
@pytest.mark.parametrize("kind", ["big", "small", "share"])
def test_another_box_of_an_older_version_stays_where_it_is_and_the_user_is_told(opened, small, video, settings, kind):
    settings["clip_censor_boxes"] = [boxes.A]
    win = opened(path=video("21:9")) if kind == "big" else small(video("21:9"), kind == "share")
    assert win.preview.boxes == [boxes.A] and "älteren Version" in win.status.text()
    assert boxes._entries(settings) == [boxes.A]
    if kind == "big":
        boxes._move(win, boxes.A, boxes.C)                                                   # put right: known from now on
        assert boxes._entries(settings) == [boxes.C + [PART["21:9"]]]
        assert "älteren Version" not in opened(path=video("16:9")).status.text()


# ---- from the small editor to the big one, and two of them
@needs_ffmpeg
def test_the_big_editor_goes_on_with_the_boxes_of_the_small_one(page, settings, video):
    os.replace(video("21:9"), os.path.join(page.app.folder, "Clips" if _is_clip(page) else "", "a.mkv"))
    entry = [round(v, 4) for v in _at("16:9")] + [1.0]
    settings.update(clip_censor_boxes=[entry[:4]], clip_censor_formats=[entry])
    win = page.big(page.beside(page.a))
    assert win.preview.boxes == [keptboxes.here(entry, PART["21:9"])] and boxes._entries(settings) == [entry]
    boxes._move(win, win.preview.boxes[0], boxes.C)                                          # it is still that entry
    assert boxes._entries(settings) == [boxes.C + [PART["21:9"]]]


def _is_clip(page):
    return os.path.exists(os.path.join(page.app.folder, "Clips", "a.mkv"))


@needs_ffmpeg
def test_windows_of_two_formats_share_one_box(opened, video, settings):
    wide, normal = opened([], video("21:9")), opened(path=video("16:9"))
    wide.preview.add_box(_at("21:9"))
    normal.preview.add_box(_at("16:9"))                                                      # the same place of the game
    assert len(boxes._entries(settings)) == 1
    later = opened(path=normal.path)
    assert len(later.preview.boxes) == 1
    later.preview.selected = 0
    later._remove_box()
    assert boxes._entries(settings) == []
    later.undo()
    assert len(boxes._entries(settings)) == 1


# ---- the rules
@BOTH
def test_there_and_back_is_the_same_place(made, new):
    for x in range(0, 95, 5):
        for w in (0.02, 0.05, 0.2, 0.6):
            box = [x / 100, 0.2, round(min(w, 1 - x / 100), 4), 0.1]
            there = keptboxes.here(box + [PART[made]], PART[new])
            assert 0 <= there[0] and there[0] + there[2] <= 1.0001 and there[1::2] == box[1::2]
            back = keptboxes.here(there + [PART[new]], PART[made])
            game = (1 - PART[made]) / 2                                                      # what lies in the game picture
            left, right = max(box[0], game), min(box[0] + box[2], 1 - game)
            assert right <= left or (back[0] <= left + 1e-9 and right <= back[0] + back[2] + 1e-9), box


def test_a_box_beside_the_game_picture_covers_both_places_it_can_mean():
    """The window of another program at the left edge of a 21:9 screen, 100 of 3440 pixels from it, 200 wide."""
    left, _y, width, _h = keptboxes.here([100 / 3440, 0.1, 200 / 3440, 0.1, 0.7442], 1.0)
    assert left <= 100 / 2560 and left + width >= 300 / 2560                                 # as many pixels from the edge
    right, _y, width, _h = keptboxes.here([3140 / 3440, 0.1, 200 / 3440, 0.1, 0.7442], 1.0)
    assert right <= 2260 / 2560 and right + width >= 2460 / 2560


@pytest.mark.parametrize("own, part", [(1.0, 0.7442), (0.7442, 1.0), (0.7442, 0.5), (0.5, 0.7442)])
def test_what_goes_from_edge_to_edge_does_so_everywhere(own, part):
    assert keptboxes.here([0.0, 0.9, 1.0, 0.1, own], part) == [0.0, 0.9, 1.0, 0.1]
    assert keptboxes.here([0.0, 0.9, 0.3, 0.1, own], part)[0] == 0.0


def test_no_box_of_any_format_is_left_out():
    kept = [[x / 50, 0.1, 0.02, 0.1, part] for x in range(50) for part in (1.0, 0.7442, 0.5)]
    for part in (1.0, 0.7442, 0.5):
        there = keptboxes.shown(kept, part)
        for e in kept:
            assert keptboxes.here(e, part)[2] > 0 and clipedit.has_box(there, keptboxes.here(e, part))


@pytest.mark.parametrize("size, part", [((1920, 1080), 1.0), ((3440, 1440), 0.7442), ((2560, 1080), 0.75), ((5120, 1440), 0.5),
                                        ((1920, 1200), 1.0), ((0, 0), None)])
def test_the_share_of_the_game_picture(size, part):
    assert clipedit.game_part(*size) == part


def test_a_box_that_is_not_wanted_any_more_goes_in_every_format():
    """Two entries put a box at this place of a 16:9 clip: the older one would bring it back."""
    wide = [round(v, 4) for v in _at("21:9")] + [PART["21:9"]]
    here = keptboxes.here(wide, 1.0)
    for other in (here, here + [1.0]):                                                       # not known for which one; for this
        kept = [wide, other, boxes.B + [1.0]]
        keep = keptboxes.KeptBoxes(keptboxes.shown(kept, 1.0), known=kept, part=1.0)
        new = keep.change(kept, [here, boxes.B], [boxes.B], forget=True)
        assert new == [boxes.B + [1.0]]
        assert sorted(keep.went(new, [boxes.B], [here, boxes.B], True)) == sorted(kept)


# ---- the setting
def test_older_versions_read_the_places_and_what_they_wrote_is_read_here():
    kept = [boxes.A + [1.0], boxes.B, boxes.C + [0.7442]]
    places, formats = keptboxes.saved(kept)
    assert places == [boxes.A, boxes.B, boxes.C] and all(len(b) == 4 for b in places)
    assert keptboxes.remembered(places, formats) == kept
    moved = [0.2, 0.2, 0.1, 0.1]                                                             # an older version moved one
    assert keptboxes.remembered([boxes.A, moved], formats) == [boxes.A + [1.0], moved]
    assert keptboxes.remembered(places, None) == [boxes.A, boxes.B, boxes.C]


@pytest.mark.parametrize("formats", [None, 7, "x", [1], [[0.1]], [["a", 0, 0, 0, 1.0]], [boxes.A + ["1"]], [boxes.A + [0]],
                                     [boxes.A + [None]], [boxes.A + [7]]], ids=str)
def test_a_damaged_format_leaves_the_box(formats):
    assert keptboxes.remembered([boxes.A], formats if isinstance(formats, list) else ()) == [boxes.A]


def test_the_settings_file_keeps_it(tmp_path):
    settings = config.Settings(str(tmp_path / "settings.json"))
    kept = [boxes.A + [1.0], boxes.C + [0.7442]]
    for key, value in zip(("clip_censor_boxes", "clip_censor_formats"), keptboxes.saved(kept)):
        settings.set(key, value)
    settings.save()
    assert boxes._entries(config.Settings(str(tmp_path / "settings.json"))) == kept


def test_old_names_boxes_of_two_formats_are_one_in_the_clip():
    old = [round(v, 4) for v in clipedit.OLD_NAMES_BOX]
    kept = keptboxes.remembered([old, _names("21:9"), _names("16:9")])
    assert [e[4] for e in kept] == [pytest.approx(PART["21:9"], abs=0.001), 1.0]
    for shape, part in PART.items():
        assert keptboxes.shown(kept, part) == [pytest.approx(_names(shape), abs=0.0003)]


@pytest.mark.parametrize("part", [0.00001, 0, -1, 1.5, float("nan"), None, "1", True], ids=str)
def test_a_damaged_format_is_as_if_it_were_not_known(part):
    for kept in (keptboxes.remembered([boxes.A], [boxes.A + [part]]), keptboxes.remembered([boxes.A + [part], None, 3])):
        assert kept == [boxes.A] and keptboxes.shown(kept, 1.0) == [boxes.A]


@needs_ffmpeg
def test_the_big_editor_has_the_box_exactly_as_it_was_drawn(page, settings):
    """Four digits are up to two pixels less at the edge."""
    compact, drawn = page.beside(page.a), [51 / 640, 0.2, 50 / 640, 0.2]
    compact.preview.add_box(list(drawn))
    win = page.big(compact)
    assert drawn in compact.preview.boxes and win.preview.boxes == compact.preview.boxes
    assert clipedit.box_px(win.preview.boxes[0], 1920, 1080)[::2] == (152, 152)
    boxes._move(win, win.preview.boxes[0], boxes.C)                                          # still its own entry
    assert [e[:4] for e in boxes._entries(settings)] == [boxes.C]


@needs_ffmpeg
@pytest.mark.parametrize("second, told", [("16:9", True), ("21:9", False)])
def test_a_montage_of_two_formats_asks_to_check_the_boxes(qapp, opened, video, settings, tmp_path, second, told):
    win = opened([_at("21:9")], video("21:9"))
    other = str(tmp_path / "other.mkv")
    os.replace(video(second), other) if told else shutil.copy(win.path, other)
    win._montage_added(other, clipedit.probe(other), None, (), None)
    assert "other.mkv" in win.status.text() and ("Zensur-Kästen" in win.status.text()) == told
