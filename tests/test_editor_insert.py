"""FSC-0080: a click on free picture opens «Hier einfügen», and what is put in lies where the picture was
clicked – compared in the exported clip. The real editor window with generated recordings; nothing is sent."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QEvent, QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QContextMenuEvent, QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QLabel, QWidgetAction  # noqa: E402

from fogscout import annotate, editorinsert, i18n, obsrec, qt_theme  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402

pytestmark = pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
qapp, reg, editor = zoom.qapp, zoom.reg, zoom.editor                                        # the fixtures
FREE = (0.6, 0.7)                                                                           # beside the green mark
LINES = ["Zensurkasten", "Text", "Pfeil", "Rahmen", "Standbild"]


@pytest.fixture
def win(editor, qapp):
    w = editor()
    zoom._look(qapp, w, [Part(0, 4)], 2.0)
    assert w.mode == "select"
    return w


def _at(win, place=FREE) -> QPoint:
    """The spot of the window that shows ``place`` of the recording."""
    r = win.preview.recording_rect()
    return QPointF(r.left() + place[0] * r.width(), r.top() + place[1] * r.height()).toPoint()


def _place(win, at) -> tuple:
    return win.preview._to_frac(QPointF(at))


def _click(win, at):
    win._menu = None
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    return win._menu


def _right(win, at):
    win._menu = None
    win.preview.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Mouse, at, win.preview.mapToGlobal(at)))
    return win._menu


def _lines(menu) -> dict:
    return {a.text(): a for a in menu.actions() if a.text()}


def _insert(win, name, at=None):
    menu = _click(win, at or _at(win))
    line = _lines(menu)[name]
    menu.close()
    line.trigger()


def _middle(box):
    return pytest.approx((box[0] + box[2] / 2, box[1] + box[3] / 2), abs=0.01)


def test_a_click_on_free_picture_opens_the_menu(win):
    before = win._state()
    menu = _click(win, _at(win))
    assert list(_lines(menu)) == LINES and all(a.isEnabled() for a in _lines(menu).values())
    head = next(a for a in menu.actions() if isinstance(a, QWidgetAction)).defaultWidget()
    assert isinstance(head, QLabel) and head.text() == "Hier einfügen"
    menu.close()
    assert win._state() == before and win.mode == "select" and not win.history.can_redo()
    assert list(_lines(_right(win, _at(win)))) == LINES                                     # the right button: the same one
    win._menu.close()


def test_a_drag_or_a_click_beside_the_picture_opens_none(win, qapp):
    at = _at(win)
    win._menu = None
    zoom._drag(win, (at.x(), at.y()), (at.x() + 60, at.y() + 5))
    assert win._menu is None and win.preview.boxes == []
    win.resize(win.width() + 200, win.height())               # wide enough for a black bar beside the picture
    qapp.processEvents()
    v = win.preview.view_rect()
    beside = QPoint(int(v.left()) - 6, int(v.center().y()))
    assert win.preview.rect().contains(beside)
    assert _click(win, beside) is None and _right(win, beside) is None


def test_the_box_lies_where_the_click_was_and_can_be_moved(win, tmp_path):
    win.censor_box.setChecked(True)
    win.censor_box.setChecked(False)
    win.preview.clear_boxes()                                                              # on brought the one on the names
    before = win._state()
    _insert(win, "Zensurkasten")
    box, = win.preview.boxes
    assert _middle(box) == FREE and win.mode == "censor" and win.preview.selected == 0 and win._censor_on
    assert zoom._share(zoom._export(win, tmp_path, [2.0])[0], zoom.BLACK, 40) == pytest.approx(box[:4], abs=0.02)
    at = _at(win)
    zoom._drag(win, (at.x(), at.y()), (at.x() - 40, at.y() - 20))
    assert len(win.preview.boxes) == 1 and win.preview.boxes[0] != box
    win.undo()
    assert win.preview.boxes == [box]
    win.undo()                                                                             # one step with its switch
    assert win._state() == before and win.preview.boxes == [] and not win.censor_box.isChecked()


@pytest.mark.parametrize("name,kind", [("Pfeil", "arrow"), ("Rahmen", "rect")])
def test_a_drawing_lies_where_the_click_was_and_can_be_moved(win, tmp_path, name, kind):
    before = win._state()
    _insert(win, name)
    shape, = win.preview.shapes
    assert shape.kind == kind and win.mode == "select" and win.preview.shape_sel == 0
    (ax, ay), (bx, by) = shape.pts
    if kind == "arrow":
        assert (bx, by) == pytest.approx(FREE, abs=0.01)                                    # its tip
    else:
        assert _middle((ax, ay, bx - ax, by - ay)) == FREE
    x, y, w, h = zoom._share(zoom._export(win, tmp_path, [2.1])[0], zoom.YELLOW, 70)
    if kind == "arrow":
        assert (x + w, y) == pytest.approx(FREE, abs=0.03)
    else:
        assert _middle((x, y, w, h)) == FREE
    grip = _at(win, ((ax + bx) / 2, (ay + by) / 2) if kind == "arrow" else (ax, (ay + by) / 2))
    zoom._drag(win, (grip.x(), grip.y()), (grip.x() - 50, grip.y()))
    assert win.preview.shapes[0].pts[0][0] < ax - 0.03 and len(win.preview.shapes) == 1 and win.mode == "select"
    win.undo()
    win.undo()
    assert win._state() == before and win.preview.shapes == []


def test_the_text_waits_for_its_words_in_the_field(win, qapp):
    win.insp_btn.setChecked(False)
    win.draw_text.setText("von vorhin")
    before = win._state()
    win.activateWindow()
    _insert(win, "Text")
    shape, = win.preview.shapes
    assert (shape.kind, shape.text) == ("text", "Text") and shape.pts[0] == pytest.approx(FREE, abs=0.01)
    assert win.draw_text.isVisibleTo(win) and win.page == "textzoom" and win.draw_text.selectedText() == "Text"
    if qapp.focusWindow() is not None:                                                     # else no window has the keys just now
        assert qapp.focusWidget() is win.draw_text
    QTest.keyClicks(win.draw_text, "Los")
    assert win.preview.shapes[0].text == "Los"
    win.undo()                                                                             # the words are one step with it
    assert win._state() == before


def test_the_still_stands_at_the_moment_of_the_click(win, qapp):
    menu = _click(win, _at(win))
    win.goto(3.0)                                                                          # the playhead goes on meanwhile
    zoom._still(qapp, win)
    menu.close()
    _lines(menu)["Standbild"].trigger()
    assert [(p.start, p.end, p.hold) for p in win.parts] == [(0, 2.0, 0), (2.0, 2.0, 2.0), (2.0, 4, 0)]


def test_a_drawing_belongs_to_the_picture_that_was_clicked(win, qapp):
    """The menu stands open while the playhead goes on: the drawing gets the second of the picture under the mouse."""
    menu = _click(win, _at(win))
    was = win._picture_at()[0]
    win.goto(3.5)
    zoom._still(qapp, win)
    menu.close()
    _lines(menu)["Rahmen"].trigger()
    assert win.preview.shapes[0].t0 == pytest.approx(was, abs=0.01)


@pytest.mark.parametrize("name", ["Zensurkasten", "Pfeil", "Rahmen", "Text"])
def test_in_a_zoomed_clip_it_lies_where_it_was_seen(editor, qapp, name):
    """The green mark is clicked in a clip that shows a quarter of the picture."""
    win = editor()
    zoom._look(qapp, win, [Part(0, 4, zoom=zoom.FIXED)], 2.0)
    left, top, right, bottom = zoom._where(zoom._drawn(win), zoom.GREEN)
    _insert(win, name, QPoint((left + right) // 2, (top + bottom) // 2))
    mark = (zoom.MARK[0] + zoom.MARK[2] / 2, zoom.MARK[1] + zoom.MARK[3] / 2)
    if name == "Zensurkasten":
        assert _middle(win.preview.boxes[0]) == mark and win.preview.boxes[0][2] == pytest.approx(0.08)   # as large as seen
    else:
        pts = win.preview.shapes[0].pts
        got = pts[0] if name == "Text" else pts[1] if name == "Pfeil" else [(a + b) / 2 for a, b in zip(*pts)]
        assert tuple(got) == pytest.approx(mark, abs=0.01)


@pytest.mark.parametrize("place", [(0.01, 0.01), (0.99, 0.99), (0.01, 0.99), (0.99, 0.01)])
def test_at_the_edge_everything_stays_in_the_picture(win, place):
    for name in ("Zensurkasten", "Pfeil", "Rahmen", "Text"):
        win._set_mode("select")
        win.preview.set_shapes([])
        win.preview.clear_boxes()
        _insert(win, name, _at(win, place))
    x, y, w, h = win.preview.boxes[0][:4] if win.preview.boxes else editorinsert.box_at(place, (0, 0, 1, 1), editorinsert.BOX)
    assert x >= 0 and y >= 0 and x + w <= 1.0001 and y + h <= 1.0001
    for pts in (editorinsert.arrow_to(place, (0, 0, 1, 1)), win.preview.shapes[0].pts):
        assert all(0 <= v <= 1 for p in pts for v in p)
    r = win.preview.recording_rect()
    x0, y0, x1, y1 = annotate.text_box(win.preview.shapes[0], int(r.width()), int(r.height()))
    assert x1 <= r.width() + 4 and y1 <= r.height() + 4


@pytest.mark.parametrize("mode", ["draw", "crop"])
def test_with_a_drawing_tool_or_the_crop_there_is_none(win, qapp, mode):
    zoom._mode(qapp, win, mode)
    assert _click(win, _at(win)) is None and _right(win, _at(win)) is None and win.mode == mode


def test_with_the_box_tool_only_the_right_button_opens_it(win, qapp):
    zoom._mode(qapp, win, "censor")
    assert _click(win, _at(win)) is None and win.preview.boxes == []
    menu = _right(win, _at(win))
    menu.close()
    _lines(menu)["Rahmen"].trigger()
    assert win.mode == "select" and len(win.preview.shapes) == 1


def test_there_is_none_on_a_short_in_the_full_screen_and_while_the_project_is_checked(win, qapp):
    win.mode_box.setCurrentIndex(win.mode_box.findData("shorts"))
    win.short_view_box.setChecked(True)
    zoom._still(qapp, win)
    assert _click(win, _at(win)) is None and _right(win, _at(win)) is None
    win.short_view_box.setChecked(False)
    zoom._still(qapp, win)
    win._pstate = "verify"
    assert _click(win, _at(win)) is None and _right(win, _at(win)) is None
    win._pstate = "bound"
    win._fullscreen = (True,) * 5
    assert _click(win, _at(win)) is None
    win._fullscreen = None
    win.parts = []
    assert _click(win, _at(win)) is None


def test_without_a_second_only_what_needs_none_is_offered(win):
    """A picture whose second is not known: no drawing for a while there."""
    win.preview.shown = win.preview.shown._replace(t=None)
    on = {k: a.isEnabled() for k, a in _lines(_click(win, _at(win))).items()}
    win._menu.close()
    assert on == {"Zensurkasten": True, "Text": False, "Pfeil": False, "Rahmen": False, "Standbild": True}
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(None))                      # «Immer» needs none
    assert all(a.isEnabled() for a in _lines(_click(win, _at(win))).values())
    win._menu.close()


def test_a_playback_stops_at_the_click(win, qapp):
    win._media_off = True
    win.goto(1.0)
    zoom._still(qapp, win)
    win.toggle_play()
    assert zoom._pump(qapp, lambda: win.playing and win.pos > 1.2, 10)
    menu = _click(win, _at(win))
    seen = win._picture_at()[0]
    assert not win.playing and menu is not None
    menu.close()
    _lines(menu)["Rahmen"].trigger()
    assert win.preview.shapes[0].t0 <= seen and seen - win.preview.shapes[0].t0 <= editorinsert.NEAR_S
    win.goto(win.pos)
    zoom._still(qapp, win)
    assert win.preview._shown_shapes() == win.preview.shapes                                # … and is there on its own picture


def test_a_click_on_a_drawing_takes_it(win):
    _insert(win, "Rahmen")
    win._escape()
    assert win.preview.shape_marked() is None
    win.set_page("find")
    (x, y), _b = win.preview.shapes[0].pts
    assert _click(win, _at(win, (x, y + 0.1))) is None                                       # no menu on it
    assert win.preview.shape_sel == 0 and win.mode == "select" and win.page == "textzoom"
    assert _click(win, _at(win, (0.6, 0.7))) is not None and win.preview.shape_sel is None    # its empty inside is free picture
    win._menu.close()


def test_delete_takes_the_marked_drawing_and_else_the_clip(win, qapp):
    win.split_at_playhead()
    zoom._still(qapp, win)
    _insert(win, "Rahmen")
    QTest.keyClick(win, Qt.Key_Delete)
    assert win.preview.shapes == [] and len(win.parts) == 2
    _insert(win, "Rahmen")
    win.timeline.select(1)
    win.timeline.selected.emit(1)                                                          # a clip was clicked after it
    QTest.keyClick(win, Qt.Key_Delete)
    assert len(win.preview.shapes) == 1 and len(win.parts) == 1


def test_delete_never_takes_a_drawing_that_is_not_seen(win, qapp):
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
    _insert(win, "Rahmen")
    win.goto(3.8)
    zoom._still(qapp, win)
    QTest.keyClick(win, Qt.Key_Delete)
    assert len(win.preview.shapes) == 1


def test_a_drawing_lies_above_a_box_for_the_mouse_too(win):
    win.preview.add_box([0.4, 0.4, 0.4, 0.4])
    win.preview.selected = None
    win.preview.put_shape(annotate.Shape("line", [(0.3, 0.6), (0.9, 0.6)]), 0)
    win.preview.mark_shape(None)
    _click(win, _at(win, (0.6, 0.6)))
    assert win.mode == "select" and win.preview.shape_sel == 0
    _click(win, _at(win, (0.6, 0.75)))
    assert win.mode == "censor" and win.preview.selected == 0


def test_a_click_beside_the_open_menu_only_closes_it(win, qapp):
    for menu in (_click(win, _at(win)), (win.preview.add_box([0.1, 0.1, 0.2, 0.2]), _right(win, _at(win, (0.2, 0.2))))[1]):
        assert menu.testAttribute(Qt.WA_NoMouseReplay)
        menu.close()


@pytest.mark.parametrize("of_a_box", [False, True])
def test_the_press_that_closes_a_menu_does_nothing_to_the_picture(win, of_a_box):
    """Windows gives one press to the open menu and then, the same one, to what lies under it."""
    if of_a_box:
        win.preview.add_box([0.1, 0.1, 0.2, 0.2])
    spot = _at(win, (0.1, 0.9))
    menu = _right(win, _at(win, (0.2, 0.2))) if of_a_box else _click(win, _at(win))
    mode, boxes, marked, glob = win.mode, [list(b) for b in win.preview.boxes], win.preview.selected, win.preview.mapToGlobal(spot)
    win._menu = None

    def press(widget, when, kind=QEvent.MouseButtonPress, held=Qt.LeftButton):
        e = QMouseEvent(kind, QPointF(widget.mapFromGlobal(glob)), QPointF(glob), Qt.LeftButton, held, Qt.NoModifier)
        e.setTimestamp(when)
        QApplication.sendEvent(widget, e)

    press(menu, 5000)
    assert not menu.isVisible()
    press(win.preview, 5000)
    press(win.preview, 5090, QEvent.MouseButtonRelease, Qt.NoButton)
    assert win._menu is None and (win.mode, win.preview.boxes, win.preview.selected) == (mode, boxes, marked)
    win._set_mode("select")
    press(win.preview, 5400)                                                                # the next one is a click again
    press(win.preview, 5490, QEvent.MouseButtonRelease, Qt.NoButton)
    assert win._menu is not None
    win._menu.close()


def test_the_mouse_shows_what_can_be_taken(win):
    _insert(win, "Rahmen")
    (x, y), _b = win.preview.shapes[0].pts

    def over(place):
        at = QPointF(_at(win, place))
        win.preview.mouseMoveEvent(QMouseEvent(QMouseEvent.MouseMove, at, win.preview.mapToGlobal(at), Qt.NoButton,
                                               Qt.NoButton, Qt.NoModifier))
        return win.preview.cursor().shape()
    assert over((x, y + 0.1)) == Qt.SizeAllCursor and over((0.1, 0.1)) == Qt.ArrowCursor


def test_a_small_remembered_box_at_the_top_can_be_taken(win, qapp):
    """Its label lies below it – over it nothing of the box was left for the mouse (FSC-0084 M1)."""
    pv, zoom_was = win.preview, qt_theme.current_zoom()
    r = pv.recording_rect()
    box = [0.4, 0.0, 0.1, 14 / r.height()]
    pv.add_box(box)
    pv.selected, pv.last_time = None, [tuple(pv.boxes[0])]
    try:
        qt_theme.set_dark(True, 1.5)
        (_i, tag, _x), = pv._tags()
        assert not tag.intersects(pv._box_rect(pv.boxes[0])) and pv.view_rect().contains(tag)
        at = pv._box_rect(pv.boxes[0]).center().toPoint()
        zoom._drag(win, (at.x(), at.y()), (at.x() + 40, at.y() + 60))
        assert pv.boxes[0][1] > 0.05 and win.mode == "censor"
    finally:
        qt_theme.set_dark(True, zoom_was)


def test_only_the_big_editor_has_the_menu(qapp):
    from fogscout.qt_clip import PreviewView
    pv = PreviewView()
    got = []
    pv.free_click.connect(lambda *a: got.append(a))
    pv.resize(320, 180)
    pv.set_frame(zoom.qt_clip.QImage(32, 18, zoom.qt_clip.QImage.Format_RGB888))
    QTest.mouseClick(pv, Qt.LeftButton, Qt.NoModifier, QPoint(100, 100))
    assert got == [] and pv._free is None and QApplication.startDragDistance() > 0


def test_a_drawing_tool_leaves_nothing_marked_for_the_pointer(win, qapp):
    """Back from the drawing tool Entf means the clip, not the last drawing."""
    zoom._mode(qapp, win, "draw")
    at = _at(win)
    zoom._drag(win, (at.x(), at.y()), (at.x() - 80, at.y() - 40))
    assert win.preview.shape_marked() is win.preview.shapes[0]
    win._set_mode("select")
    assert win.preview.shape_marked() is None


def test_the_panel_changes_only_a_drawing_that_is_seen(win, qapp):
    win.draw_when_box.setCurrentIndex(win.draw_when_box.findData(1.0))
    _insert(win, "Rahmen")
    colour = win.preview.shapes[0].colour
    other = next(c for c in win.colour_btns if c != colour)
    win.goto(3.8)
    zoom._still(qapp, win)
    win._draw_colour(other)
    win._draw_remove()
    assert [s.colour for s in win.preview.shapes] == [colour]
    win.goto(win.preview.shapes[0].t0)
    zoom._still(qapp, win)
    win._draw_colour(other)
    assert [s.colour for s in win.preview.shapes] == [other]


def test_a_click_that_became_another_tool_opens_nothing(win):
    """Pressed on free picture, then a key took a tool before the button was let go."""
    at = _at(win)
    win._menu = None
    QTest.mousePress(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    win._set_mode("crop")
    QTest.mouseRelease(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    assert win._menu is None


def test_beside_the_new_box_the_first_click_ends_its_tool(win):
    _insert(win, "Zensurkasten")
    assert _click(win, _at(win, (0.1, 0.9))) is None and win.mode == "select" and len(win.preview.boxes) == 1
    assert _click(win, _at(win, (0.1, 0.9))) is not None
    win._menu.close()


@pytest.mark.parametrize("lang", i18n.CODES)
def test_the_menu_speaks_every_language(win, lang):
    try:
        i18n.set_language(lang)
        names = list(_lines(_click(win, _at(win))))
        win._menu.close()
        assert len(names) == 5 and all(names) and (names == LINES) == (lang == "de")
    finally:
        i18n.set_language("de")
