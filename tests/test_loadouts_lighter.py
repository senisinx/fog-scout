"""The reading of the loadouts does nothing twice – and reads exactly what it read before. Counted, never timed."""
import os
import sys

import cv2
import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fogscout import loadouts  # noqa: E402
from fogscout.loadouts import GLYPH, LateLine, Reader, Votes  # noqa: E402
from test_loadouts import _crop_frame  # noqa: E402


@pytest.fixture(scope="module")
def menu():
    return _crop_frame("real_menu_crop.webp", True)


@pytest.fixture(scope="module")
def hud():
    return _crop_frame("real_hud_crop_1.jpg", False)


def _content(board):
    """Everything a board holds, the pictures too."""
    return board and (board.size, board.pitch, board.killer, [
        (r.perks, r.item, r.addons, r.offering, r.own, r.sure, r.line, r.face.tobytes(),
         [p is not None and p.tobytes() for p in r.pics]) for r in board.rows])


# ------------------------------------------------------------------ the drawings of a place, all at once
def _one_by_one(frame, squares, floor):
    """The drawings as they were made before: each square for itself."""
    out = []
    for x0, y0, x1, y1 in squares:
        small = cv2.resize(frame[y0:y1, x0:x1], (GLYPH, GLYPH), interpolation=cv2.INTER_AREA)
        low = np.minimum(np.minimum(small[..., 0], small[..., 1]), small[..., 2]).astype(np.float32) / 255
        out.append(np.clip((low - floor) / 0.5, 0, 1).ravel())
    return np.array(out, dtype=np.float32)


@pytest.mark.parametrize("floor", [loadouts.GLYPH_LOW, loadouts.SOFT_LOW])
@pytest.mark.parametrize("side", [19.3, 32, 47.5, 64, 71])
def test_the_drawings_are_the_same_bit_for_bit(menu, monkeypatch, side, floor):
    squares, resize = [], cv2.resize

    def spy(part, *a, **k):
        at = (part.__array_interface__["data"][0] - menu.__array_interface__["data"][0]) // 3
        y, x = divmod(at, menu.shape[1])
        squares.append((x, y, x + part.shape[1], y + part.shape[0]))
        return resize(part, *a, **k)
    monkeypatch.setattr(cv2, "resize", spy)
    got = loadouts._cuts(menu, 1433.4, 341.7, side, reach=2, floor=floor)
    monkeypatch.undo()
    want = _one_by_one(menu, squares, floor)
    assert len(got) == 75 and got.dtype == want.dtype and got.tobytes() == want.tobytes() and got.max() > 0.5


def test_the_drawings_of_a_place_are_worked_out_at_once(menu, monkeypatch):
    calls, real = [], loadouts._white
    monkeypatch.setattr(loadouts, "_white", lambda small, floor: (calls.append(small.shape), real(small, floor))[1])
    monkeypatch.setattr(loadouts, "_glyph", lambda *_a: pytest.fail("one by one again"))
    assert len(loadouts._cuts(menu, 1433, 341, 60, reach=2)) == 75 and calls == [(75 * GLYPH, GLYPH, 3)]
    assert loadouts._cuts(menu, -500, 341, 60).shape == (0, GLYPH * GLYPH) and len(calls) == 1


# ------------------------------------------------------------------ how dark a picture is
def test_the_middle_brightness_is_counted_and_the_same(monkeypatch):
    rng = np.random.default_rng(7)
    pictures = [rng.integers(0, top, (9, n), np.uint8) for top in (2, 3, 40, 256) for n in range(1, 30)]
    pictures += [np.zeros((4, 4), np.uint8), np.array([[0, 7]], np.uint8), np.array([[255, 0, 254]], np.uint8)]
    want = [float(np.median(p[p > 0])) if p.any() else 0.0 for p in pictures]
    assert any(v % 1 for v in want)                       # between two of them as well
    monkeypatch.setattr(np, "median", lambda *_a, **_k: pytest.fail("sorted again"))
    assert [loadouts._median(p) for p in pictures] == want
    assert loadouts.dim_gamma(np.full((720, 1280, 3), 20, np.uint8)) > 1.0


# ------------------------------------------------------------------ one picture, each size and place once
def test_no_size_and_no_place_is_tried_twice_in_one_picture(menu, hud, monkeypatch):
    """The look right after the menu was shut: first the sizes near the known one, then all of them."""
    reader = Reader()
    assert reader.read(menu) is not None and reader._known
    sizes, places = [], []
    match, hits = cv2.matchTemplate, Reader._perk_hits

    def counted(picture, drawing, method, *a, **k):
        sizes.append((picture.shape, float(picture.sum()), drawing.shape[0]))
        return match(picture, drawing, method, *a, **k)

    def looked(self, frame, size, peaks):
        places.append((size, tuple(peaks)))
        return hits(self, frame, size, peaks)
    monkeypatch.setattr(loadouts, "_lift_dim", lambda frame: frame)       # one picture, not its lifted copy as well
    monkeypatch.setattr(loadouts, "_red_band", lambda frame: None)
    monkeypatch.setattr(cv2, "matchTemplate", counted)
    monkeypatch.setattr(Reader, "_perk_hits", looked)
    assert reader.read(hud) is None and reader.last.endswith("kein Perk")
    assert len(sizes) == len(loadouts.SIZES) == len(set(sizes)) and len(places) == len(set(places)) >= 2
    assert reader._fits is None and reader._hits is None                  # nothing of it is kept for the next picture


@pytest.mark.parametrize("name", ["real_menu_crop.webp", "real_menu_eyes.webp", "real_menu_killer_3440.webp"])
def test_what_is_kept_within_a_picture_changes_nothing(name, menu, hud, monkeypatch):
    pictures = [menu, hud, _crop_frame(name, True), np.roll(menu, 9, axis=0)]
    light = Reader()
    got = [(_content(light.read(p)), light.last) for p in pictures]
    monkeypatch.setattr(Reader, "_search", Reader._look)                  # as before: everything anew
    plain = Reader()
    assert [(_content(plain.read(p)), plain.last) for p in pictures] == got and got[0][0] and got[2][0]


# ------------------------------------------------------------------ the rows' text, when it is needed
NAMES = ["", "MEG THOMAS Zorblax", "JAKE PARK Mirelda", "ACE VISCONTI Quenby"]


def _round(menu, looks, later):
    """The votes of a round whose menu looks read ``looks`` (per look: the text of each other survivor's row), what was
    read before the menu was shut and after it, and what stands beside each survivor in the end."""
    asked, votes, reader = [], Votes(), Reader()
    for texts in looks:
        todo = iter(texts)

        def text(cut):
            answer = next(todo)

            def ocr(_cut):
                asked.append(answer)
                if answer is None:
                    raise RuntimeError("no text")
                return answer
            return LateLine(cut, ocr) if later else ocr(cut)
        votes.note(reader.read(menu, text=text))
    before, grid, shown = len(asked), loadouts.list_grid(3440, 1440), []
    gx, gy, step, side = grid
    for read in ({1: "Mirelda", 2: "Quenby", 3: "Zorblax"}, {1: "Mirelda", 2: "Quenby", 3: "Zorblax"}):
        shown.append(votes.name_rows(grid))
        votes.place_by_names(read, grid)
        shown.append(votes.board().key())
    return shown, [votes._line(p) for p in votes._people], before, len(asked) - before


@pytest.mark.parametrize("looks,late", [
    ([NAMES[1:]] * 5, 3),                                                 # every look reads them: only the last one's
    ([NAMES[1:], ["MEG THOMAS Zorblax", "", "ACE VISCONTI Quenby"]], 4),     # … the one before, where it read nothing
    ([NAMES[1:], [None, "JAKE PARK Mirelda", "other"]], 4),                # … or the recogniser failed
    ([["", "", ""]] * 2, 6)])
def test_the_names_are_read_once_when_the_menu_is_shut(menu, looks, late):
    at_once, lines, every_look, _none = _round(menu, looks, later=False)
    assert every_look == 3 * len(looks)
    got, same, in_menu, after = _round(menu, looks, later=True)
    assert got == at_once and same == lines and lines[0] == ""
    assert in_menu == 0 and after == late
    if any(lines):
        assert got[0] and got[1] != got[3]                                # the names place somebody


def test_a_line_is_read_once_and_lets_its_picture_go():
    asked = []
    line = LateLine(np.zeros((4, 4, 3), np.uint8), lambda cut: asked.append(cut.shape) or "Zorblax")
    assert line and loadouts.line_text(line) == line.read() == "Zorblax" and asked == [(4, 4, 3)] and line._cut is None
    assert "Zorblax" not in repr(line) and loadouts.line_text("as it is") == "as it is"


def test_the_real_loop_reads_the_names_once(tmp_path, monkeypatch):
    """The program's own loop, the menu open for several looks: each other survivor's line is read at most once."""
    from test_scope import _counted, _usual
    made, read = [], []

    class Counted(LateLine):
        def __init__(self, cut, ocr):
            made.append(1)
            super().__init__(cut, lambda _cut: read.append(1) or "MEG THOMAS Zorblax")
    monkeypatch.setattr(loadouts, "LateLine", Counted)
    seen = _counted(tmp_path, monkeypatch, _usual(scope="minimal", minimal_loadouts=True))
    assert seen["hud"] > 0 and len(made) >= 6 and 0 < len(read) <= 3, (seen, len(made), len(read))
