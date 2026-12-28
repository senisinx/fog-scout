"""1.38: the HUD's name places (hudnames) – measured on the user's screenshots, no Claude."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import clipedit, hudnames, imageedit  # noqa: E402

DATA = os.path.join(os.path.dirname(__file__), "data", "end", "spectate.jpg")
NAMES_PX = (336, 297, 432, 497)          # the pixelated names in spectate.jpg (1720×720), left, top, right, bottom
TOP_NAME_PX = (825, 15, 885, 45)         # the watched player's name


def _inside(rect_px, box, size):
    x0, y0, x1, y1 = rect_px
    w, h = size
    bx, by, bw, bh = box
    return bx * w <= x0 and by * h <= y0 and (bx + bw) * w >= x1 and (by + bh) * h >= y1


def test_the_spectate_and_the_match_boxes_cover_the_names_of_the_users_screenshot():
    from PIL import Image
    size = Image.open(DATA).size
    assert size == (1720, 720)
    left, top = hudnames.boxes("spectate", size)
    assert _inside(NAMES_PX, left, size) and _inside(TOP_NAME_PX, top, size)
    match, = hudnames.boxes("match", size)
    assert _inside(NAMES_PX, match, size)                  # 1.62.11: before, the upper names sat above the match box
    assert match == pytest.approx(clipedit.names_box(*size), abs=1e-3)   # the same box as the clip editor's


def test_a_remembered_names_box_of_an_older_version_becomes_todays():
    """1.62.11: the editor puts remembered boxes on every next clip – the box the button set until 1.62.10 would
    go on leaving the first name readable. It is replaced in a frame of any width; a box the user moved or drew
    stays, and nothing appears twice."""
    from fogscout import clipedit

    def old(width, height):
        gw = min(width, height * 16 / 9)
        x, y, w, h = clipedit.OLD_NAMES_BOX
        return [round(v, 4) for v in ((width - gw) / 2 / width + x * gw / width, y, w * gw / width, h)]

    for size in ((1920, 1080), (2560, 1440), (3440, 1440), (5120, 1440), (1440, 1080)):
        new = [round(v, 4) for v in clipedit.names_box(*size)]
        got = clipedit.renewed_boxes([old(*size)])
        assert len(got) == 1 and all(abs(a - b) <= 0.0002 for a, b in zip(got[0], new)), (size, got, new)
        assert clipedit.renewed_boxes([old(*size), new]) == got, size       # never the same box twice
        assert clipedit.renewed_boxes([new, old(*size)]) == [new], size
    moved = [0.014, 0.5, 0.26, 0.32]
    sized = [0.004, 0.5, 0.26, 0.30]
    drawn = [0.5, 0.5, 0.2, 0.2]
    timed = [0.004, 0.5, 0.26, 0.32, 1.0, 2.0]
    assert clipedit.renewed_boxes([moved, sized, drawn]) == [moved, sized, drawn]
    assert clipedit.renewed_boxes([drawn] * 5 + [list(clipedit.NAMES_BOX)] * 2) == [drawn] * 5 + [list(clipedit.NAMES_BOX)] * 2
    got = clipedit.renewed_boxes([timed])                    # a box limited to a while keeps its seconds
    assert got[0][4:] == [1.0, 2.0] and got[0][:4] == clipedit.renewed_boxes([timed[:4]])[0]
    assert clipedit.renewed_boxes([timed[:4], timed]) == clipedit.renewed_boxes([timed[:4]]) + got
    new = list(clipedit.NAMES_BOX)
    assert clipedit.has_box([drawn, new], [v + 0.0003 for v in new]) and not clipedit.has_box([drawn], new)
    assert not clipedit.has_box([new + [1.0, 2.0]], new) and clipedit.has_box([new + [1.0, 2.0]], new + [1.0, 2.0])
    assert clipedit.renewed_boxes(None) == [] and clipedit.renewed_boxes([]) == []
    assert clipedit.renewed_boxes([[0.004, 0.5, 0, 0.32], ["a", 0.5, 0.26, 0.32]]) == [[0.004, 0.5, 0, 0.32],
                                                                                     ["a", 0.5, 0.26, 0.32]]


def test_the_match_box_covers_every_row_of_the_survivor_list():
    """1.62.11 (user: "den eigenen namen zensiert es nicht"): the box began at half the height, the list's first
    row (the own name) lies above that. Both places are measured – this keeps them together: the name beside every
    portrait of loadouts.HUD_LIST (loadouts.HUD_NAME, as high as the portrait) lies inside the box, in a 16:9 and in
    an ultrawide picture – and the portraits stay free (user: "Charakter Bilder dürfen drin bleiben")."""
    from fogscout import loadouts
    x, y, step, side = loadouts.HUD_LIST
    near, _up, far, _down = loadouts.HUD_NAME
    for size in ((2560, 1440), (3440, 1440), (1920, 1080)):
        w, h = size
        gx, _gy, gw, _gh = hudnames.game_rect(w, h)
        box, = hudnames.boxes("match", size)
        for row in range(4):
            cx, cy, s = gx + x * gw, (y + row * step) * h, side * h
            assert _inside((cx + near * s, cy - s / 2, cx + far * s, cy + s / 2), box, size), (size, row)
        assert box[0] * w >= gx + x * gw + side * h / 2 - 1, size               # right of the portraits
    assert clipedit.NAMES_BOX[1] + clipedit.NAMES_BOX[3] <= 0.73       # … and it ends above the generator counter


def test_the_boxes_follow_the_game_picture_in_any_window():
    wide = hudnames.boxes("spectate", (3440, 1440))[0]        # black bars left and right
    full = hudnames.boxes("spectate", (2560, 1440))[0]        # 16:9 only
    narrow = hudnames.boxes("spectate", (1440, 1440))[0]      # bars top and bottom
    assert full == pytest.approx((0.085, 0.395, 0.10, 0.31))
    assert wide[0] == pytest.approx((440 + 0.085 * 2560) / 3440, abs=1e-3) and wide[1] == full[1]
    assert narrow[0] == full[0] and narrow[1] == pytest.approx((315 + 0.395 * 810) / 1440, abs=1e-3)
    assert hudnames.boxes("lobby", (100, 100)) == []


def test_boxes_already_there_are_not_added_twice():
    b = hudnames.boxes("spectate", (3440, 1440))
    once = hudnames.add([], b)
    assert hudnames.add(once, b) == once and len(once) == 2


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def test_the_image_editor_places_them_on_a_turned_picture_too(qapp, tmp_path):
    from PIL import Image
    from fogscout.qt_image import ImageWindow
    path = tmp_path / "shot.png"
    Image.new("RGB", (1720, 720), (90, 80, 60)).save(path)
    win = ImageWindow(str(path), str(tmp_path / "out"))
    try:
        win._names_spectate()
        straight = list(win.edit.censor)
        assert straight == [imageedit.clamp_box(b) for b in hudnames.boxes("spectate", (1720, 720))]
        win._names_spectate()                                  # twice: nothing new, no undo step
        assert win.edit.censor == straight and len(win.undo_stack) == 1
        win.undo()
        win.turn(1)                                            # a quarter turn first, then the names
        win._names_spectate()
        want = imageedit.turned(imageedit.ImageEdit(censor=straight), 1, (1720, 720)).censor
        got = [v for b in win.edit.censor for v in b]
        assert got == pytest.approx([v for b in want for v in b], abs=1e-3)
    finally:
        win.close()
