"""FSC-0110: a censor box and a marked drawing are made larger and smaller by their border, on every side and corner; inside it
they are moved. The preview both editors share, and once each editor itself. Invented pictures; nothing is sent."""
import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage, QMouseEvent  # noqa: E402

from fogscout import annotate, obsrec, qt_clip  # noqa: E402
from fogscout.annotate import Shape  # noqa: E402

import test_box_click  # noqa: E402
import test_image_window  # noqa: E402

qapp, reg, editor, win = test_box_click.qapp, test_box_click.reg, test_box_click.editor, test_box_click.win      # the fixtures
app, opened = test_image_window.app, test_image_window.opened
SIDES = [(gx, gy) for gx in (-1, 0, 1) for gy in (-1, 0, 1) if gx or gy]
NAMED = {(-1, -1): "upper left", (0, -1): "top", (1, -1): "upper right", (-1, 0): "left", (1, 0): "right",
         (-1, 1): "lower left", (0, 1): "bottom", (1, 1): "lower right"}
sides = pytest.mark.parametrize("side", SIDES, ids=[NAMED[s] for s in SIDES])
CURSOR = {(1, 1): Qt.SizeFDiagCursor, (-1, -1): Qt.SizeFDiagCursor, (1, -1): Qt.SizeBDiagCursor, (-1, 1): Qt.SizeBDiagCursor,
          (1, 0): Qt.SizeHorCursor, (-1, 0): Qt.SizeHorCursor, (0, 1): Qt.SizeVerCursor, (0, -1): Qt.SizeVerCursor}
BOX = [0.3, 0.3, 0.3, 0.3]
WINDOW = [1.0, 3.0]


@pytest.fixture
def view(qapp):
    v = qt_clip.PreviewView()
    v.resize(804, 454)
    img = QImage(1600, 900, QImage.Format_RGB888)
    img.fill(QColor("#405060"))
    v.set_frame(img)
    v.said = []
    v.boxes_changed.connect(lambda: v.said.append("boxes"))
    v.shapes_changed.connect(lambda: v.said.append("shapes"))
    return v


def _send(v, kind, pt, held=Qt.LeftButton):
    e = QMouseEvent(kind, QPointF(pt), v.mapToGlobal(QPointF(pt)), Qt.NoButton if kind == QMouseEvent.MouseMove else Qt.LeftButton,
                    held, Qt.NoModifier)
    {QMouseEvent.MouseButtonPress: v.mousePressEvent, QMouseEvent.MouseMove: v.mouseMoveEvent,
     QMouseEvent.MouseButtonRelease: v.mouseReleaseEvent}[kind](e)


def _drag(v, a, by, release=True):
    a = QPointF(a)
    b = a + QPointF(*by)
    _send(v, QMouseEvent.MouseButtonPress, a)
    _send(v, QMouseEvent.MouseMove, (a + b) / 2)
    _send(v, QMouseEvent.MouseMove, b)
    if release:
        _send(v, QMouseEvent.MouseButtonRelease, b, Qt.NoButton)


def _over(v, pt):
    _send(v, QMouseEvent.MouseMove, pt, Qt.NoButton)
    return v.cursor().shape()


def _on(r, side, off=0.0) -> QPointF:
    """On the border ``side`` of ``r``, a third along it where it is no corner; ``off`` px outside."""
    x = {-1: r.left() - off, 0: r.left() + r.width() / 3, 1: r.right() + off}[side[0]]
    y = {-1: r.top() - off, 0: r.top() + r.height() / 3, 1: r.bottom() + off}[side[1]]
    return QPointF(x, y)


def _pulled(box, side, dx, dy) -> list:
    """(x, y, w, h) with this side moved by (dx, dy), the other one where it was."""
    x, y, w, h = box[:4]
    return [x + (dx if side[0] < 0 else 0), y + (dy if side[1] < 0 else 0), w + side[0] * dx, h + side[1] * dy]


def _censor(v, *boxes, marked=0):
    v.set_editing(True)
    v.boxes, v.selected = [list(b) for b in boxes], marked


@sides
@pytest.mark.parametrize("off", [-3, 0, 6])
@pytest.mark.parametrize("what", ["all of it", "zoomed", "black bars", "not marked"])
def test_a_box_is_pulled_by_every_side(view, side, off, what):
    view.seen = (0.2, 0.2, 0.6, 0.6) if what == "zoomed" else None
    view.fit = (0.125, 0.0, 0.75, 1.0) if what == "black bars" else None
    _censor(view, BOX + WINDOW, marked=None if what == "not marked" else 0)
    rec = view.recording_rect()
    at = _on(view._box_rect(BOX), side, off)
    assert _over(view, at) == CURSOR[side]
    _drag(view, at, (30, 18))
    assert view.boxes[0][:4] == pytest.approx(_pulled(BOX, side, 30 / rec.width(), 18 / rec.height()), abs=1e-6)
    assert view.boxes[0][4:] == WINDOW and view.said == ["boxes"] and view.selected == 0


@sides
def test_a_box_stays_in_the_picture_and_does_not_vanish(view, side):
    _censor(view, BOX)
    at = _on(view._box_rect(BOX), side, -3)
    _drag(view, at, (side[0] * 900, side[1] * 900))
    x, y, w, h = view.boxes[0]
    assert (x, x + w) == pytest.approx((0 if side[0] < 0 else 0.3, 1 if side[0] > 0 else 0.6))
    assert (y, y + h) == pytest.approx((0 if side[1] < 0 else 0.3, 1 if side[1] > 0 else 0.6))
    view.boxes = [list(BOX)]
    _drag(view, at, (side[0] * -900, side[1] * -900))
    x, y, w, h = view.boxes[0]
    assert (w, h) == pytest.approx((view.MIN_BOX if side[0] else 0.3, view.MIN_BOX if side[1] else 0.3))
    assert (x + w if side[0] < 0 else x, y + h if side[1] < 0 else y) == pytest.approx((0.6 if side[0] < 0 else 0.3, 0.6 if side[1] < 0 else 0.3))


@pytest.mark.parametrize("size", [(12, 8), (24, 14), (300, 12)])
def test_a_small_box_can_still_be_moved(view, size):
    rec = view.recording_rect()
    box = [0.4, 0.4, size[0] / rec.width(), size[1] / rec.height()]
    _censor(view, box)
    r = view._box_rect(box)
    for at in (r.center(), r.center() + QPointF(size[0] / 5, size[1] / 5)):
        view.boxes = [list(box)]
        assert _over(view, at) == Qt.SizeAllCursor
        _drag(view, at, (40, 20))
        assert view.boxes[0] == pytest.approx([box[0] + 40 / rec.width(), box[1] + 20 / rec.height(), *box[2:]], abs=1e-6)


def test_the_marked_box_comes_first_and_a_box_before_the_border_of_another(view):
    lower, upper = [0.3, 0.3, 0.3, 0.3], [0.4, 0.5, 0.3, 0.3]
    _censor(view, lower, upper)
    at = _on(view._box_rect(lower), (0, 1)) + QPointF(view._box_rect(lower).width() / 3, 0)                # it lies under the other one
    assert view._box_rect(upper).contains(at)
    _drag(view, at, (0, 20))
    assert view.boxes[0][3] > 0.3 and view.boxes[1] == upper
    beside = [0.6, 0.3, 0.2, 0.3]                                                                          # right beside it, on top
    _censor(view, lower, beside, marked=None)
    at = _on(view._box_rect(lower), (1, 0), -7)
    _drag(view, at, (0, 20))
    assert view.boxes[1] == beside and view.boxes[0] == pytest.approx([0.3, 0.3 + 20 / view.recording_rect().height(), 0.3, 0.3])


def test_a_corner_reaches_along_both_of_its_sides(view):
    _censor(view, BOX)
    for side in CURSOR:
        if all(side):
            assert _over(view, _on(view._box_rect(BOX), side, -8)) == CURSOR[side]
    assert _over(view, _on(view._box_rect(BOX), (1, 0), -8)) == Qt.SizeAllCursor


def test_a_press_well_beside_a_box_draws_a_new_one(view):
    _censor(view, BOX)
    at = _on(view._box_rect(BOX), (1, 0), 12)
    assert _over(view, at) == Qt.CrossCursor
    _drag(view, at, (60, 60))
    assert len(view.boxes) == 2 and view.boxes[0] == BOX


def test_esc_leaves_the_box_as_it_was(view):
    _censor(view, BOX)
    _drag(view, _on(view._box_rect(BOX), (-1, 0)), (40, 0), release=False)
    assert view._boxes_shown()[0] != BOX and view.boxes[0] == BOX and view.cancel_gesture()
    _send(view, QMouseEvent.MouseButtonRelease, QPointF(5, 5), Qt.NoButton)
    assert view.boxes == [BOX] and view.said == []


# ---- drawings
PTS = {"arrow": [(0.6, 0.6), (0.3, 0.3)], "line": [(0.3, 0.6), (0.6, 0.3)], "rect": [(0.3, 0.3), (0.6, 0.6)],
       "ellipse": [(0.6, 0.3), (0.3, 0.6)], "free": [(0.3, 0.4), (0.45, 0.3), (0.6, 0.5), (0.4, 0.6)]}


def _draw(v, shape, tool="rect"):
    v.set_shape_tool(tool)
    v.set_shapes([shape])
    v.shape_sel = 0


def _span(shape) -> list:
    return list(qt_clip.PreviewView._span(shape))


@sides
@pytest.mark.parametrize("kind", PTS)
@pytest.mark.parametrize("what", ["all of it", "zoomed", "black bars"])
def test_a_drawing_is_pulled_by_every_side(view, kind, side, what):
    view.seen = (0.2, 0.2, 0.6, 0.6) if what == "zoomed" else None
    view.fit = (0.125, 0.0, 0.75, 1.0) if what == "black bars" else None
    view.now = 2.0
    shape = Shape(kind, list(PTS[kind]), "#4dabff", 0.006, t0=1.0, t1=3.0)
    _draw(view, shape)
    rec, at = view.recording_rect(), _on(view._shape_rect(shape), side)
    at_its_end = kind == "line" and side in ((1, -1), (-1, 1)) and what != "zoomed"                       # the corner of a line is its end
    assert _over(view, at) == (Qt.PointingHandCursor if at_its_end else CURSOR[side])
    _drag(view, at, (30, 18))
    new, = view.shapes
    assert _span(new) == pytest.approx(_pulled([0.3, 0.3, 0.3, 0.3], side, 30 / rec.width(), 18 / rec.height()), abs=1e-6)
    assert (new.kind, new.colour, new.size, new.t0, new.t1, len(new.pts)) == (kind, "#4dabff", 0.006, 1.0, 3.0, len(shape.pts))
    assert view.said == ["shapes"] and view.shape_sel == 0 and shape.pts == PTS[kind]
    was = [a[0] < b[0] for a, b in zip(shape.pts, shape.pts[1:])]
    assert [a[0] < b[0] for a, b in zip(new.pts, new.pts[1:])] == was                                      # it points where it did


@pytest.mark.parametrize("kind", PTS)
def test_a_drawing_on_its_line_is_moved(view, kind):
    shape = Shape(kind, list(PTS[kind]), size=0.006)
    _draw(view, shape)
    rec = view.recording_rect()
    x, y = {"rect": (0.3, 0.45), "ellipse": (0.45, 0.302), "free": (0.375, 0.35)}.get(kind, (0.45, 0.45))
    at = QPointF(rec.left() + x * rec.width() + (kind == "rect"), rec.top() + y * rec.height())
    assert _over(view, at) == Qt.SizeAllCursor
    _drag(view, at, (30, 18))
    assert [p for p in view.shapes[0].pts] == [pytest.approx((x + 30 / rec.width(), y + 18 / rec.height())) for x, y in shape.pts]


@pytest.mark.parametrize("kind", ["arrow", "line"])
@pytest.mark.parametrize("end", [0, 1])
def test_an_end_goes_where_it_is_pulled(view, kind, end):
    shape = Shape(kind, [(0.3, 0.4), (0.6, 0.4)])                                                          # level: no height to change
    _draw(view, shape)
    rec, at = view.recording_rect(), QPointF(*view._shape_ends(shape)[end])
    assert _over(view, at) == Qt.PointingHandCursor
    _drag(view, at, (10, 40))
    x, y = shape.pts[end]
    assert view.shapes[0].pts[end] == pytest.approx((x + 10 / rec.width(), y + 40 / rec.height())) and view.shapes[0].pts[1 - end] == shape.pts[1 - end]
    _draw(view, shape)
    other = shape.pts[1 - end]
    _drag(view, at, ((other[0] - x) * rec.width(), 0))                                                     # onto the other one
    assert abs(view.shapes[0].pts[0][0] - view.shapes[0].pts[1][0]) > annotate.MIN_SIDE


def test_a_level_line_has_no_height_to_pull(view):
    shape = Shape("line", [(0.3, 0.4), (0.6, 0.4)])
    _draw(view, shape)
    r = view._shape_rect(shape)
    assert view._shape_edge(QPointF(r.center().x(), r.top() - 5)) is None and view._shape_edge(QPointF(r.right() + 5, r.top())) == (1, 0)


@pytest.mark.parametrize("kind", ["rect", "text"])
@sides
def test_a_drawing_neither_vanishes_nor_leaves_the_picture(view, kind, side):
    shape = Shape(kind, [(0.3, 0.3), (0.6, 0.6)] if kind == "rect" else [(0.4, 0.4)], size=0.006 if kind == "rect" else 0.05, text="Fog")
    for out in (1, -1):
        _draw(view, shape)
        _drag(view, _on(view._shape_rect(shape), side), (side[0] * out * 900, side[1] * out * 900))
        new, = view.shapes
        assert annotate.from_dict(annotate.to_dict(new)) == new                                            # an opened project has the very same
        if kind == "text":
            assert annotate.TEXT_LIMITS[0] <= new.size <= annotate.TEXT_LIMITS[1] and new.size != shape.size
        else:
            x, y, w, h = _span(new)
            assert min(w, h) >= annotate.MIN_SIDE - 1e-9 and min(x, y) >= -1e-9 and max(x + w, y + h) <= 1 + 1e-9


@sides
def test_a_text_grows_and_its_other_side_stays(view, side):
    shape = Shape("text", [(0.4, 0.4)], size=0.08, text="Fog Scout")
    _draw(view, shape, "text")
    was = view._shape_rect(shape)
    at = _on(was, side)
    assert _over(view, at) == CURSOR[side]
    _drag(view, at, (side[0] * was.width() / 2, side[1] * was.height() / 2))
    new, = view.shapes
    now = view._shape_rect(new)
    assert new.size == pytest.approx(0.12, abs=0.003) and new.text == "Fog Scout"
    assert (now.right() if side[0] < 0 else now.left()) == pytest.approx(was.right() if side[0] < 0 else was.left(), abs=0.01)
    assert (now.bottom() if side[1] < 0 else now.top()) == pytest.approx(was.bottom() if side[1] < 0 else was.top(), abs=0.01)
    _drag(view, now.center(), (20, 10))
    assert view.shapes[0].size == new.size and view.shapes[0].pts != new.pts                               # inside: moved


def test_a_drawing_partly_outside_stays_where_it_is_and_goes_no_further():
    shape = Shape("rect", [(-0.1, 0.3), (0.6, 1.2)])
    assert annotate.resized(shape, -1, 1, -0.5, 0.5, 800, 450).pts == [pytest.approx(p) for p in shape.pts]
    assert annotate.resized(Shape("rect", [(0.3, 0.3), (0.6, 0.6)]), -1, -1, -0.5, -0.5, 800, 450).pts == [(0.0, 0.0), (0.6, 0.6)]
    assert annotate.resized(Shape("rect", []), 1, 1, 0.5, 0.5, 800, 450).pts == []


def test_only_the_marked_drawing_is_pulled(view):
    shape = Shape("rect", list(PTS["rect"]))
    _draw(view, shape)
    view.shape_sel = None
    at = _on(view._shape_rect(shape), (1, 1), 4)
    assert view._shape_edge(at) is None and _over(view, at) == Qt.CrossCursor
    _drag(view, at, (40, 40))
    assert len(view.shapes) == 2 and view.shapes[0] == shape


def test_a_drawing_taken_away_while_it_is_pulled_ends_the_drag(view):
    shape = Shape("rect", list(PTS["rect"]))
    _draw(view, shape)
    _drag(view, _on(view._shape_rect(shape), (1, 0)), (40, 0), release=False)
    assert view._drag and view._shown_shapes()[0] != shape and view.shapes == [shape]
    assert view.remove_selected_shape() and view._drag is None
    _send(view, QMouseEvent.MouseMove, QPointF(300, 300))
    assert view.shapes == []


def test_the_grips_are_drawn_over_the_border(view):
    """On all four corners of the marked one; a small box keeps its single one."""
    def lit(r):
        img = view.grab().toImage()
        k = img.width() / view.width()
        ground = QColor("#405060")
        return [QColor(img.pixel(int((x + dx) * k), int((y + dy) * k))) != ground
                for x, dx in ((r.left(), -3), (r.right(), 3)) for y, dy in ((r.top(), -3), (r.bottom(), 3))]
    _censor(view, BOX)
    assert lit(view._box_rect(BOX)) == [True] * 4
    view.selected = None
    assert lit(view._box_rect(BOX)) == [False, False, False, True]
    small = [0.3, 0.3, 0.03, 0.05]
    _censor(view, small)
    assert lit(view._box_rect(small)) == [False, False, False, True]
    shape = Shape("ellipse", list(PTS["ellipse"]))
    _draw(view, shape)
    assert lit(view._shape_rect(shape)) == [True] * 4


# ---- in the editors
@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
def test_one_pull_is_one_undo_step_in_the_clip_editor(win):
    pv, box = win.preview, list(test_box_click.BOX)
    _drag(pv, _on(pv._box_rect(box), (-1, 0), -2), (-30, 0))                                              # without the tool too
    assert win.mode == "censor" and pv.boxes[0][:4] == pytest.approx(_pulled(box, (-1, 0), -30 / pv.recording_rect().width(), 0), abs=1e-6)
    win.undo()
    assert pv.boxes == [box]
    win._set_mode("select")
    pv.put_shape(Shape("rect", [(0.6, 0.6), (0.8, 0.8)]), 0)
    was = pv.shapes[0]
    at = _on(pv._shape_rect(was), (1, 1))
    assert _over(pv, at) == Qt.SizeFDiagCursor
    _drag(pv, at, (-20, -20))
    assert pv.shapes[0].pts[0] == was.pts[0] and pv.shapes[0].pts[1][0] < 0.8 and win.mode == "select"
    win.undo()
    assert pv.shapes == [was]


def test_one_pull_is_one_undo_step_in_the_picture_editor(opened):
    win = opened()
    c = win.canvas
    win.draw_btns["rect"].click()
    f = c.recording_rect()
    _drag(c, QPointF(f.left() + 0.3 * f.width(), f.top() + 0.3 * f.height()), (0.3 * f.width(), 0.3 * f.height()))
    was, = c.shapes
    _drag(c, _on(c._shape_rect(was), (0, -1)), (0, -20))
    assert c.shapes[0].pts[1] == was.pts[1] and c.shapes[0].pts[0][1] < was.pts[0][1] and len(c.shapes) == 1
    win.undo()
    assert c.shapes == [was]
