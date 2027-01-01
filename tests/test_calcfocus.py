"""FSC-0125: who has the keys after a click in the card "Vorschläge" – and that the page stays where it is. A file of its own:
it needs the desktop to itself (tests/one_at_a_time.txt), the rest of the calculator's page does not."""
import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea, QComboBox  # noqa: E402

import test_calcpage  # noqa: E402
from fogscout import qt_boards  # noqa: E402
from test_calcpage import GAPS, NONE, TEAM, Desk  # noqa: E402

show = test_calcpage.show                        # the page with its controls (a fixture)


def _scroller(page, w):
    return next(a for a in page.findChildren(QAbstractScrollArea) if a.isAncestorOf(w) and a.inherits("QScrollArea"))


@pytest.mark.parametrize("width, height", [(1240, 860), (820, 700)])
@pytest.mark.parametrize("kind, then", [("fill", "Rückgängig"), ("swap", "Rückgängig"), ("show", "Vorschlag")])
def test_a_proposal_never_scrolls_the_page_and_keeps_the_keys(tmp_path, show, kind, then, width, height):
    """The button just clicked goes, or waits for new proposals: Qt gave the focus to the next button of the page and scrolled
    there – the number that had changed was out of sight, and the space bar would have pressed a stranger."""
    desk = Desk(tmp_path, GAPS)
    page = show(desk, 1.0, width, height)
    desk.advised()
    page.refresh()
    page.settle()
    view = page.view("advice")
    bar, row = _scroller(page, view).verticalScrollBar(), next(r for r in view.rows if r.kind == kind)
    _scroller(page, view).ensureWidgetVisible(row.button)
    page.settle()
    at, row._since = bar.value(), 0.0
    QTest.mouseClick(row.button, Qt.LeftButton)
    page.settle()
    focus = page.window().focusWidget
    assert bar.value() == at and (focus() is view or view.isAncestorOf(focus()))
    if then == "Rückgängig":
        assert focus().text() == then
    desk.advised()                                                                       # what is proposed now has come
    page.refresh()
    page.settle()
    first = next(r.button for r in view.rows if r.kind)
    assert bar.value() == at and focus() is first and first.isEnabled()
    if kind == "show":
        return
    view.rows[0]._since = 0.0
    QTest.mouseClick(first, Qt.LeftButton)                                               # taken back: a proposal is next
    page.settle()
    assert bar.value() == at and (focus() is view or view.isAncestorOf(focus()) and focus().isEnabled())


def test_the_keys_stay_on_a_proposal_while_nothing_was_clicked_and_elsewhere_when_they_are_there(tmp_path, show):
    desk = Desk(tmp_path, GAPS)
    page = show(desk)
    desk.advised()
    page.refresh()
    view, search = page.view("advice"), page.view("shelf").search
    view.rows[1].button.setFocus()
    page.view("advice")._show()
    assert page.window().focusWidget() is view.rows[1].button
    search.setFocus()
    desk._calc_advice_act(("swap",))
    page.refresh()
    desk.advised()
    page.refresh()
    assert page.window().focusWidget() is search


def _team_box(tmp_path, show, width, height=860, zoom=1.0, opened="assume"):
    """(calculator, page, its scroll bar, the choice "Survivor im Team", how far down the window that is)"""
    desk = Desk(tmp_path, GAPS)
    page = show(desk, zoom, width, height)
    desk._calc_open_card(opened) if opened else desk._calc_area_pick(desk.calc_area_ids[1])
    page.refresh()
    page.settle(12)
    box = next(b for b in page.findChildren(QComboBox) if b.accessibleName() == "Survivor im Team" and b.isVisible())
    area = _scroller(page, box)
    area.ensureWidgetVisible(box)
    box.setFocus()
    page.settle()
    return desk, page, area.verticalScrollBar(), box, lambda: box.mapTo(area.viewport(), QPoint(0, 0)).y()


def _choose(page, box, text):
    box.setCurrentText(text)
    box.activated.emit(box.currentIndex())
    page.refresh()
    page.settle()


@pytest.mark.parametrize("opened", ["assume", ""])
@pytest.mark.parametrize("width, height, zoom", [(560, 480, 1.0), (700, 860, 1.0), (900, 700, 1.0), (900, 700, 1.5), (1280, 720, 1.5)])
def test_the_choice_of_the_team_stays_where_it_is(tmp_path, show, width, height, zoom, opened):
    """One build more or less is often one row of cards more or less above it: it moved away under the mouse."""
    desk, page, _bar, box, where = _team_box(tmp_path, show, width, height, zoom, opened)
    high, at, seen = page.findChild(qt_boards.Desk).minimumHeight(), where(), set()
    for n in ("1", "2", "3", "4", "1", "4"):
        _choose(page, box, n)
        assert desk.calc_n_var.get() == n and where() == at, n
        seen.add(page.findChild(qt_boards.Desk).minimumHeight())
    assert len(seen) > 1 and high in seen                                                # there was something to follow


def test_the_page_follows_nothing_that_is_out_of_view_nor_another_width(tmp_path, show):
    _desk, page, bar, box, _where = _team_box(tmp_path, show, 700)
    bar.setValue(0)
    page.settle()
    _choose(page, box, "1")
    assert bar.value() == 0
    _choose(page, box, "4")
    assert bar.value() == 0
    bar.setValue(bar.maximum() // 2)
    page.view("shelf").search.setFocus()
    page.settle()
    _scroller(page, box).ensureWidgetVisible(page.view("shelf").search)
    at = bar.value()
    page.resize(820, 860)
    page.settle()
    assert bar.value() == at


def test_a_speed_is_never_broken_at_its_slash():
    from PySide6.QtGui import QFont, QTextLayout
    from fogscout.qt_calc import in_one_piece
    from fogscout.qt_window import application
    application()

    def lines(text):
        font, out = QFont(), set()
        for width in range(40, 260, 3):
            lay = QTextLayout(text, font)
            lay.beginLayout()
            while (line := lay.createLine()).isValid():
                line.setLineWidth(width)
                out.add(text[line.textStart():line.textStart() + line.textLength()].strip())
            lay.endLayout()
        return out
    text = "4.00 m/s wird 6.00 m/s."
    assert not any(x.startswith(("s", "m/")) for x in lines(in_one_piece(text)))


def test_a_choice_of_the_assumptions_never_narrows_itself(tmp_path, show):
    """Qt sets a box that adjusts to its contents to their width 20 ms after they changed, until the next layout."""
    import time
    from PySide6.QtWidgets import QComboBox, QPushButton
    from fogscout import qt_calc, qt_window
    from fogscout.qt_common import _label
    from PySide6.QtWidgets import QVBoxLayout, QWidget
    app, cell, box = qt_window.application(), QWidget(), QComboBox()
    box.setSizeAdjustPolicy(QComboBox.AdjustToContents)                       # as qt_pages.make_control makes it
    lay = QVBoxLayout(cell)
    for w in (_label("Survivor im Team"), box, _label("So viele")):
        lay.addWidget(w)
    row, seen = qt_calc.levers([cell], QPushButton("Alle Annahmen")), []
    try:
        row.setAttribute(Qt.WA_DontShowOnScreen)
        row.resize(600, 120)
        row.show()
        app.processEvents()
        wide = box.width()
        box.resizeEvent = lambda e: seen.append(e.size().width())
        box.addItems(["1", "2", "3", "4"])
        end = time.monotonic() + 0.2
        while time.monotonic() < end:
            app.processEvents()
            time.sleep(0.002)
        assert wide > 150 and not [w for w in seen if w < wide]
    finally:
        row.close()
        row.deleteLater()


def test_ctrl_c_and_ctrl_v_are_for_what_is_under_the_mouse(tmp_path, show):
    """The user: „warum kann man nicht mit normalen ctrl c ctrl v arbeiten?“, „und auch das ich von unten der perk liste kopieren kann“."""
    from PySide6.QtCore import QPoint
    desk = Desk(tmp_path, TEAM)
    page = show(desk)
    builds, shelf = page.view("builds"), page.view("shelf")
    nowhere = QPoint(-5000, -5000)

    def middle(w):
        return w.mapToGlobal(w.rect().center())

    def perks(i):
        return [v.get() for v in desk.calc_surv[i][0]]
    one, three = builds.cards[1], builds.cards[3]
    QTest.mouseClick(three.places[0], Qt.LeftButton)                                    # the keyboard is there, the mouse is not
    first = perks(0)[0]
    builds.keys("copy", middle(one.places[0]))
    assert desk._calc_clip == ("perk", "S", first) and perks(2)[2] == NONE
    builds.keys("paste", middle(three.places[2]))
    assert perks(2)[2] == first
    at = next(i for i, r in enumerate(shelf.list.model().rows) if not isinstance(r, qt_boards.Heading) and r[0] not in perks(2))
    index = shelf.list.model().index(at, 0)
    name = index.data(Qt.UserRole)[0]
    shelf.search.setFocus()
    builds.keys("copy", shelf.list.viewport().mapToGlobal(shelf.list.visualRect(index).center()))
    assert desk._calc_clip == ("perk", "S", name) and not shelf.search.hasFocus()
    builds.keys("paste", middle(three.places[1]))
    assert perks(2)[1] == name
    desk._calc_place_act(("place", 2, "perk", 3))                                       # the mouse is over nothing: the place picked
    page.refresh()
    one.setFocus()
    desk._calc_clip = ("perk", "S", "Kindred")
    builds.keys("paste", nowhere)
    assert perks(2)[3] == "Kindred"
    page.window()._covered = lambda: True                                                # the introduction lies over the page
    desk._calc_clip, was = ("perk", "S", "Adrenaline"), perks(2)
    assert "Adrenaline" not in (*was, first)
    builds.keys("paste", middle(three.places[3]))
    assert perks(2) == was
    builds.keys("copy", middle(one.places[0]))
    assert desk._calc_clip == ("perk", "S", "Adrenaline")
    del page.window()._covered
    desk._calc_clip = None                                                              # … and the keys themselves
    page.window().activateWindow()
    page.settle()
    builds.cards[3].places[3].setFocus()
    QTest.keyClick(page.window().windowHandle(), Qt.Key_C, Qt.ControlModifier)
    assert desk._calc_clip is not None
    texts = [a.text() for a in shelf.menu(shelf.list.model().index(at, 0)).actions()]
    assert texts[0] == "Einsetzen" and texts[1].endswith(" kopieren")
