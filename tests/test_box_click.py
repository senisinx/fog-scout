"""FSC-0080 package A: a click on a censor box takes the tool „Zensieren“ and moves the box at once; a right click opens
its menu there. The real editor window with generated recordings; nothing is sent."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, QPointF, Qt  # noqa: E402
from PySide6.QtGui import QContextMenuEvent, QMouseEvent  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402

from fogscout import clipedit, obsrec  # noqa: E402
from fogscout.clipedit import Part  # noqa: E402

import test_censor_zoom as zoom  # noqa: E402

pytestmark = pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
qapp, reg, editor = zoom.qapp, zoom.reg, zoom.editor                                        # the fixtures
BOX = [0.3, 0.3, 0.2, 0.2]


@pytest.fixture
def win(editor, qapp):
    w = editor()
    zoom._look(qapp, w, [Part(0, 4)], 2.0)
    w.preview.add_box(BOX)
    w.preview.selected = None
    w.saved = []
    w.on_setting = lambda k, v: w.saved.append((k, v))
    assert w.mode == "select" and not w.preview.editing
    return w


def _middle(win, i=0) -> QPoint:
    return win.preview._box_rect(win.preview.boxes[i]).center().toPoint()


def _menu(win, at, close=True):
    """The entries of the menu a right click there opens ({text: QAction}), None = no menu; it stays open without ``close``."""
    win._menu = None
    win.preview.contextMenuEvent(QContextMenuEvent(QContextMenuEvent.Mouse, at, win.preview.mapToGlobal(at)))
    if win._menu is None:
        return None
    if close:
        win._menu.close()
    return {a.text(): a for a in win._menu.actions() if a.text()}


def _pick(win, name):
    _menu(win, _middle(win))[name].trigger()


def _moved(win, by, i=0):
    f, was = win.preview.recording_rect(), BOX
    return win.preview.boxes[i][:4] == pytest.approx([was[0] + by[0] / f.width(), was[1] + by[1] / f.height(), *was[2:]], abs=0.006)


def test_a_click_on_a_box_takes_the_tool_and_marks_it(win):
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, _middle(win))
    assert win.mode == "censor" and win.preview.editing
    assert win.preview.selected == 0 and win.preview.boxes == [BOX]
    assert win.sections["censor"].isVisibleTo(win)                                          # its section comes with it


def test_the_same_press_moves_the_box_one_undo_step(win):
    at = _middle(win)
    zoom._drag(win, (at.x(), at.y()), (at.x() + 60, at.y() + 30))
    assert _moved(win, (60, 30)) and win.mode == "censor"
    win.undo()
    assert win.preview.boxes == [BOX]


def test_a_click_beside_the_box_changes_nothing(win):
    """It opens «Hier einfügen» (test_editor_insert) – the box, the tool and the selection stay."""
    f = win.preview.view_rect()
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, QPoint(int(f.right()) - 20, int(f.bottom()) - 20))
    win._menu.close()
    assert win.mode == "select" and win.preview.boxes == [BOX] and win.preview.selected is None


def test_a_box_that_is_not_seen_now_is_not_clicked(win):
    win.preview.set_box_window(0, (3.0, 4.0))                                               # the picture is second 2
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, _middle(win))
    assert win.mode == "select" and win.preview.selected is None and win.preview.boxes == [[*BOX, 3.0, 4.0]]
    entries = _menu(win, _middle(win))                        # that of free picture, not that of the box
    assert "Zensurkasten" in entries and not {"Löschen", "Gilt ab hier"} & entries.keys()


@pytest.mark.parametrize("mode", ["draw", "crop"])
def test_with_another_tool_the_mouse_stays_its_own(win, qapp, mode):
    zoom._mode(qapp, win, mode)
    at = _middle(win)
    assert _menu(win, at) is None
    zoom._drag(win, (at.x(), at.y()), (at.x() + 40, at.y() + 40))
    assert win.mode == mode and win.preview.boxes == [BOX]
    assert win.preview.shapes if mode == "draw" else win.preview.crop


def test_in_a_zoomed_clip_the_first_click_only_takes_the_tool(editor, qapp):
    """With the tool the whole picture comes: the place under the mouse is another one then."""
    win = editor()
    zoom._look(qapp, win, [Part(0, 4, zoom=zoom.FIXED)], 2.0)
    box = [0.4, 0.4, 0.2, 0.2]
    win.preview.add_box(box)
    at = _middle(win)
    zoom._drag(win, (at.x(), at.y()), (at.x() + 60, at.y() + 30))
    assert win.mode == "censor" and win.preview.selected == 0 and win.preview.boxes == [box]
    zoom._still(qapp, win)
    at = _middle(win)
    zoom._drag(win, (at.x(), at.y()), (at.x() + 60, at.y() + 30))                           # now it moves
    assert win.preview.boxes[0][0] > 0.41


def test_the_upper_one_of_two_boxes_is_meant(win):
    win.preview.add_box([0.35, 0.35, 0.2, 0.2])
    win.preview.selected = None
    at = win.preview._box_rect([0.4, 0.4, 0.0, 0.0]).topLeft().toPoint()
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    assert win.preview.selected == 1


def test_the_box_seen_is_taken_not_one_of_another_time_above_it(win):
    """With the tool on every box is there, also one that does not apply at this second: the press took that one."""
    later = [0.35, 0.35, 0.3, 0.3, 3.0, 4.0]                         # the picture is the one at second 2
    win.preview.add_box(later)
    win.preview.selected = None
    at = _middle(win)
    assert win.preview._box_rect(later).contains(QPointF(at))
    zoom._drag(win, (at.x(), at.y()), (at.x() + 40, at.y() + 20))
    assert win.preview.selected == 0 and _moved(win, (40, 20)) and win.preview.boxes[1] == later
    win.preview.remove_selected()
    assert win.preview.boxes == [later]


def test_nothing_is_taken_while_the_recording_is_checked_against_a_project(win):
    """The project's boxes replace these in a moment: a change made meanwhile would be gone without a word."""
    win._pstate = "verify"
    at = _middle(win)
    zoom._drag(win, (at.x(), at.y()), (at.x() + 40, at.y() + 20))
    assert win.mode == "select" and win.preview.boxes == [BOX] and _menu(win, at) is None
    win._pstate = "bound"
    QTest.mouseClick(win.preview, Qt.LeftButton, Qt.NoModifier, at)
    assert win.mode == "censor"


def test_the_menu_is_the_one_of_the_upper_box(win):
    win.preview.add_box([0.35, 0.35, 0.2, 0.2])
    _menu(win, win.preview._box_rect([0.4, 0.4, 0.0, 0.0]).topLeft().toPoint())["Löschen"].trigger()
    assert win.preview.boxes == [BOX]


def test_the_menu_limits_and_frees_the_box_at_the_picture_shown(win, qapp):
    lines = _menu(win, _middle(win))
    assert list(lines) == ["Löschen", "Gilt ab hier", "Gilt bis hier", "Gilt immer", "Art (alle Kästen)"]
    assert win.mode == "censor" and win.preview.selected == 0
    assert not lines["Gilt immer"].isEnabled()                                              # it does already
    _pick(win, "Gilt ab hier")
    assert clipedit.box_window(win.preview.boxes[0])[0] == 2.0
    _pick(win, "Gilt immer")
    assert win.preview.boxes == [BOX]
    _pick(win, "Gilt bis hier")
    assert win.preview.boxes[0][4:] == [0.0, 2.0]
    win.undo()
    assert win.preview.boxes == [BOX]


def test_the_menu_deletes_the_box_under_the_mouse_with_undo(win):
    win.preview.add_box([0.6, 0.6, 0.2, 0.2])                                               # marked, but not meant
    line = _menu(win, _middle(win))["Löschen"]
    win.preview.set_boxes(win.preview.boxes)                                                # the mark went meanwhile
    line.trigger()
    assert win.preview.boxes == [[0.6, 0.6, 0.2, 0.2]]
    win.undo()
    assert win.preview.boxes == [BOX, [0.6, 0.6, 0.2, 0.2]]


def test_the_look_in_the_menu_is_the_one_of_the_section(win):
    looks = _menu(win, _middle(win))["Art (alle Kästen)"].menu().actions()
    assert [a.text() for a in looks] == [win.style_box.itemText(n) for n in range(win.style_box.count())]
    assert [a.isChecked() for a in looks].index(True) == win.style_box.currentIndex()
    other = (win.style_box.currentIndex() + 1) % len(looks)
    looks[other].trigger()
    assert win.style_box.currentIndex() == other and win._censor_style == win.style_box.currentData()
    assert ("clip_censor_style", win._censor_style) in win.saved


def test_a_menu_left_open_never_changes_another_box(win):
    """The box went meanwhile and another one stands in its place."""
    lines = _menu(win, _middle(win))
    win.preview.set_boxes([[0.1, 0.1, 0.1, 0.1]])
    lines["Löschen"].trigger()
    assert win.preview.boxes == [[0.1, 0.1, 0.1, 0.1]]


def test_beside_the_boxes_there_is_no_menu_of_a_box(win):
    f = win.preview.view_rect()
    at = QPoint(int(f.right()) - 20, int(f.bottom()) - 20)
    assert "Gilt ab hier" in _menu(win, _middle(win))
    win._set_mode("select")
    for mode in ("select", "censor"):
        win._set_mode(mode)
        assert "Gilt ab hier" not in _menu(win, at) and "Standbild" in _menu(win, at)


def test_a_line_that_is_off_looks_off(win):
    """„Gilt immer“ of a box that does: paler than the line above it."""
    lines = _menu(win, _middle(win), close=False)
    menu, img = win._menu, win._menu.grab().toImage()
    k = img.width() / menu.width()

    def contrast(name):
        r = menu.actionGeometry(lines[name])
        light = [img.pixelColor(int(x), int(y)).lightness() for x in range(int(r.left() * k) + 8, int(r.right() * k) - 8)
                 for y in range(int(r.top() * k) + 4, int(r.bottom() * k) - 4)]
        return max(light) - min(light)
    assert contrast("Gilt immer") < 0.7 * contrast("Gilt bis hier")
    menu.close()


def test_the_menu_stops_the_playback_at_the_picture_seen(win, qapp):
    win._media_off = True
    win.goto(0.5)
    zoom._still(qapp, win)
    win.toggle_play()
    assert win.playing and zoom._pump(qapp, lambda: win.pos > 0.8, 30)
    lines = _menu(win, _middle(win), close=False)
    assert not win.playing
    win._menu.setAttribute(Qt.WA_DeleteOnClose, False)               # a window of another program closes an open menu
    zoom._pump(qapp, lambda: False, 0.7)                             # (a stopped playback wishes for no picture: nothing to wait for)
    lines["Gilt ab hier"].trigger()
    begins = clipedit.box_window(win.preview.boxes[0])[0]
    assert begins == pytest.approx(win.pos, abs=0.1) and begins > 0.7


def test_the_mouse_shows_where_a_box_can_be_taken(win):
    def over(x, y):
        at = QPointF(x, y)
        win.preview.mouseMoveEvent(QMouseEvent(QMouseEvent.MouseMove, at, win.preview.mapToGlobal(at), Qt.NoButton,
                                               Qt.NoButton, Qt.NoModifier))
        return win.preview.cursor().shape()
    at, f = _middle(win), win.preview.view_rect()
    assert over(at.x(), at.y()) == Qt.SizeAllCursor
    assert over(f.right() - 20, f.bottom() - 20) == Qt.ArrowCursor


def test_only_the_big_editor_takes_the_click(qapp):
    from fogscout.qt_clip import PreviewView
    assert PreviewView().box_click is False                                                 # the small one has no tool
