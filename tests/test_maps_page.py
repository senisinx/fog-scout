"""The maps page at every text zoom, in every language and in the narrowest window (1.57.207): nothing is cut, nothing
lies on something else, and the page never arranges itself inside a resize. Geometry only – no pictures compared, no
time limits."""
import sys

import pytest

from fogscout import i18n, mapprofile

from test_mapprofile import _round

ITEMS = [("The MacMillan Estate", "Coal Tower", "coal", 1), ("The MacMillan Estate", "Suffocation Pit", "pit", 1),
         ("Autohaven Wreckers", "Azarov's Resting Place", "azarov", 1),
         ("Crotus Prenn Asylum", "Father Campbell's Chapel", "chapel", 1)]
WINDOWS = (1600, 1100, 700)         # window widths looked at – and the narrowest one the program allows at the zoom


@pytest.fixture
def maps(monkeypatch):
    """``make(lang)`` -> a maps page in that language with realms, tiles and one map chosen, inside a parent widget (a
    window of its own cannot be wider than the screen on Windows); ``zoom(page, z)`` = what the window does on a zoom
    change. Language, zoom and mode are put back, the widgets deleted."""
    pytest.importorskip("PySide6")
    import shiboken6
    from PySide6.QtWidgets import QWidget
    from fogscout import qt_common, qt_theme, qt_window
    qapp = qt_window.application()
    before = i18n.current()
    monkeypatch.setattr(qt_theme, "_zoom", qt_theme.current_zoom())      # set_dark below: undone after the test
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    holders = []

    def make(lang="de"):
        i18n.set_language(lang)
        holder = QWidget()
        page = qt_window.MapsPage(lambda a, arg=None: None)
        page.setParent(holder)
        holders.append(holder)
        page.resize(1100, 700)
        holder.show()
        page.show_maps(ITEMS, None, {}, ["coal"], favs={"pit"})
        page.show_preview(("coal", 1, "Coal Tower", "The MacMillan Estate", None, "",
                           mapprofile.build([_round(1000), _round(2000, role="survivor")], {})))
        page.qapp = qapp
        return page

    def zoom(page, z):
        qt_theme.set_dark(True, z)                                       # the order of MainWindow.apply_theme
        page.setStyleSheet(qt_theme.stylesheet(True, z))
        qt_common.rezoom(page, z)

    make.zoom = zoom
    yield make
    for holder in holders:
        if shiboken6.isValid(holder):
            holder.hide()
            shiboken6.delete(holder)
    i18n.set_language(before)
    qapp.processEvents()


def _settle(page):
    for _i in range(3):                     # the arrangement comes right after the resize, then its layout
        page.qapp.processEvents()


class _WideScreen:
    """Stands in for the main window on a screen wide enough for any window: keeps what _min_size sets."""
    least = None

    def screen(self):
        return self

    def availableGeometry(self):                # noqa: N802 – Qt's name
        return self

    def width(self):
        return 100000

    def height(self):
        return 100000

    def setMinimumSize(self, w, h):             # noqa: N802 – Qt's name
        self.least = (w, h)


def _least_window() -> int:
    """The narrowest window the program allows at the zoom that is set – the window's own rule
    (qt_window.MainWindow._min_size: 560 px, more with larger text), asked without building a window."""
    from fogscout import qt_window
    asked = _WideScreen()
    qt_window.MainWindow._min_size(asked)
    return asked.least[0]


def _windows() -> list:
    """The window widths looked at with the zoom that is set: WINDOWS, none of them narrower than the program allows
    (at 150 % there is no 700 px window), and the narrowest one."""
    least = _least_window()
    return sorted({max(w, least) for w in WINDOWS} | {least}, reverse=True)


def _page_width(window: int) -> int:
    """The page's width in a window that wide: the navigation beside it shows only icons below NAV_COMPACT_BELOW."""
    from fogscout import qt_window
    return window - (qt_window.nav_compact_w() if window < qt_window.NAV_COMPACT_BELOW else qt_window.nav_w())


def _rect(widget, top):
    from PySide6.QtCore import QPoint, QRect
    return QRect(widget.mapTo(top, QPoint(0, 0)), widget.size())


def _row_problems(widgets, top) -> list:
    """What is wrong with widgets that share a row of ``top``: one narrower than it asks for, one outside, two that
    lie on each other. ``widgets``: [(name, widget, least width)]."""
    found = [f"{name} is {w.width()} px, needs {least}" for name, w, least in widgets if w.width() < least]
    rects = [(name, _rect(w, top)) for name, w, _least in widgets]
    found += [f"{name} leaves its place ({r.left()}–{r.right()} of {top.width()})" for name, r in rects
              if r.left() < 0 or r.right() > top.width() - 1]
    found += [f"{a} lies on {b}" for i, (a, ra) in enumerate(rects) for b, rb in rects[i + 1:] if ra.intersects(rb)]
    return found


def _last_row(page) -> tuple:
    """The button below the tiles and the text beside it – found by what they say (they have no names)."""
    from PySide6.QtWidgets import QLabel, QPushButton
    button = next(b for b in page.findChildren(QPushButton) if b.text() == i18n._("Kartenbild hinzufügen …"))
    said = i18n._("eigenes Bild für eine Map (Hintergrund wird entfernt)")
    return button, next(w for w in page.findChildren(QLabel) if w.text() == said)


def _own_font(page) -> bool:
    """The text is in the program's own font (the style sheet names 'Segoe UI …': Windows) – under Linux none of the
    named fonts exists and Qt takes the system's, a wider one in the CI."""
    return page.p_show.fontInfo().family().startswith("Segoe UI")


def _problems(page, chosen: bool) -> list:
    """Everything that is cut or overlaps on the page as it stands (empty: nothing)."""
    found = []
    if chosen:                              # the pane's row of buttons: each as wide as its text, inside the pane
        buttons = [("close", page.p_back), ("favourite", page.p_fav), ("show", page.p_show)]
        found += _row_problems([(n, b, b.sizeHint().width()) for n, b in buttons], page.detail)
        if page.p_scroll.horizontalScrollBar().maximum():
            found.append("the pane scrolls sideways")
        if _rect(page.detail, page).right() > page.width() - 1:
            found.append("the pane leaves the page")
    # the chips are one line whatever the width: in the program's own font they fit into their row in every window it
    # allows – looked at against the row. In a wider font they may reach into the page's margin: against the page
    top = [("chips", page.realms), ("realm choice", page.realm_pick), ("search", page.search)]
    found += _row_problems([(n, w, w.minimumSizeHint().width()) for n, w in top],
                           page.realms.parentWidget() if _own_font(page) else page)
    button, text = _last_row(page)          # the last row: the button whole, the text beside or below it whole
    found += _row_problems([("add picture", button, button.sizeHint().width()),
                            ("its text", text, text.minimumSizeHint().width())], page)
    if text.wordWrap() and text.height() < text.heightForWidth(text.width()):
        found.append(f"the text beside 'add picture' is {text.height()} px high, needs "
                     f"{text.heightForWidth(text.width())}")
    if _rect(page.hint, page).intersects(_rect(button, page).united(_rect(text, page))):
        found.append("the last row lies on the hint")
    return found


@pytest.mark.parametrize("lang", i18n.CODES)
def test_nothing_on_the_maps_page_is_cut_at_any_zoom_in_any_language(maps, lang):
    """1.57.207: the pane beside the tiles was 340 px and the page switched at 760 px whatever the text zoom – its
    buttons were cut (Russian at 100 %, German from 110 %); at 700 px the realms' choice lay on the chips; in the
    narrowest window the text beside "Kartenbild hinzufügen …" was cut. Every zoom of ZOOMS, from a wide window to
    the narrowest one the program allows at that zoom – the chips are one line whatever the width, a window the
    program never has says nothing about them."""
    from fogscout import qt_theme
    page = maps(lang)
    found = []
    for z in qt_theme.ZOOMS:
        maps.zoom(page, z)
        for window in _windows():
            page.resize(_page_width(window), 700)
            for chosen in (True, False):
                page.open_big(("coal", 1)) if chosen else page.close_big()
                _settle(page)
                where = f"{lang} {z:.0%} window {window} px (page {page.width()}), " \
                        f"{'a map chosen' if chosen else 'tiles'}: "
                found += [where + p for p in _problems(page, chosen)]
        assert page.width() == _page_width(_least_window())              # the narrowest window was looked at
    assert not found, "\n".join(found)


def _buttons_more(page) -> int:
    """How much wider than DETAIL_W (at the zoom that is set) the pane's row of buttons needs it: the row's least
    width, the card's margins and its frame. 0: they fit – German at 100 % in the program's own font."""
    from fogscout import qt_maps, qt_theme
    card = page.detail.layout()
    m, edge = card.contentsMargins(), page.detail.contentsMargins()
    need = card.itemAt(0).layout().minimumSize().width() + m.left() + m.right() + edge.left() + edge.right()
    return max(0, need - round(qt_maps.DETAIL_W * qt_theme.current_zoom()))


def test_at_100_percent_the_pane_and_its_threshold_are_as_before(maps):
    """AC-02: German at 100 % – 340 px beside the tiles from a 760 px page on, as since 1.57.82. That is so in the
    program's own font (Segoe UI: Windows); in a wider one (Linux takes the system's) the buttons need more than
    340 px, and pane and threshold are wider by exactly that."""
    from fogscout import qt_maps
    page = maps("de")
    maps.zoom(page, 1.0)
    page.open_big(("coal", 1))
    _settle(page)
    more = _buttons_more(page)
    assert more == 0 or not _own_font(page), more
    for width, beside in ((qt_maps.DETAIL_BESIDE + more, True), (qt_maps.DETAIL_BESIDE + more - 1, False),
                          (1100 + more, True)):
        page.resize(width, 700)
        _settle(page)
        assert page.grid_scroll.isVisible() == beside, (width, more)
        assert (page.detail.width() == qt_maps.DETAIL_W + more) == beside, (width, more)
        assert not _problems(page, True), (width, more)


def test_the_pane_follows_a_zoom_changed_while_it_is_open(maps):
    """The buttons grow with the text: the pane is at once as wide as they need, without a resize of the page."""
    from fogscout import qt_maps
    page = maps("ru")
    maps.zoom(page, 1.0)
    page.resize(1600, 700)
    page.open_big(("coal", 1))
    _settle(page)
    for z in (1.5, 0.9, 1.25):
        maps.zoom(page, z)
        _settle(page)
        assert page.detail.width() >= round(qt_maps.DETAIL_W * z) and page.grid_scroll.isVisible(), z
        assert not _problems(page, True), z


def _column(page) -> tuple:
    """The page's column – head, top row, map styles, tiles and pane, hint, last row – and where its body is. FSC-0116:
    in a low window (qt_maps.LOW_H) the rows are above and below the tiles in what scrolls, only the head is here."""
    lay = page._column
    items = [lay.itemAt(i) for i in range(lay.count())]
    body = next(i for i, it in enumerate(items) if it.layout() and it.layout().indexOf(page.grid_scroll) >= 0)
    return lay, items, body


def _height_needed(item) -> int:
    """The least height of a column's item at the width it has (a row that wraps: the height of its lines)."""
    low, width = item.minimumSize().height(), item.geometry().width()
    if not item.hasHeightForWidth():
        return low
    return max(low, item.layout().minimumHeightForWidth(width) if item.layout() else item.heightForWidth(width))


def test_a_low_window_takes_the_room_from_the_tiles_not_from_the_rows(maps, monkeypatch):
    """1.57.207: the rows wrap, so a narrow page is taller than before. In a window too low for it the tiles give way
    (with a map chosen: what scrolls in the pane) – Qt squeezed the tallest rows instead: the second line under the
    title and the realms' choice were covered. Heights from the layout itself, whatever the font. (FSC-0116: with the rows in their place – under LOW_H
    they scroll with the tiles: tests/test_pages_fit.py.)"""
    from fogscout import qt_maps
    monkeypatch.setattr(qt_maps, "LOW_H", 0)
    page = maps("ru")
    for z in (1.0, 1.5):
        maps.zoom(page, z)
        for chosen in (False, True):
            page.open_big(("coal", 1)) if chosen else page.close_big()
            page.resize(_page_width(_least_window()), 700)
            _settle(page)
            lay, items, body = _column(page)
            rows = [it for i, it in enumerate(items) if i != body]
            edge = lay.contentsMargins()
            pane = page.detail.layout().contentsMargins()
            least = (pane.top() + page.p_show.sizeHint().height() + page.detail.layout().spacing() + pane.bottom()
                     if chosen else 0)                                   # the pane's buttons stay whole
            page.resize(page.width(), sum(_height_needed(it) for it in rows) + lay.spacing() * (len(items) - 1)
                        + edge.top() + edge.bottom() + least + 10)       # 10 px are left for the tiles
            _settle(page)
            assert page.hint.parentWidget().height() == page.height()    # the column is as tall as the page
            where = f"{z:.0%}, {'a map chosen' if chosen else 'tiles'}"
            assert min(it.geometry().height() - _height_needed(it) for it in rows) >= 0, where     # no row squeezed
            assert all(a.geometry().bottom() < b.geometry().top() for a, b in zip(items, items[1:])), where
            assert items[body].geometry().height() >= 1, where
            if chosen:
                assert all(b.height() >= b.minimumSizeHint().height() for b in (page.p_back, page.p_fav, page.p_show))


def _least_height() -> int:
    """The lowest window the program allows at the zoom that is set (as _least_window: the window's own rule)."""
    from fogscout import qt_window
    asked = _WideScreen()
    qt_window.MainWindow._min_size(asked)
    return asked.least[1]


@pytest.mark.parametrize("lang", i18n.CODES)
def test_the_smallest_window_is_high_enough_for_the_page_with_larger_text(maps, lang):
    """FSC-0007: the smallest window grew wider with the text (1.57.200) but stayed 480 px high. At 150 % with a map
    chosen the page needed 511 to 545 px (measured in the seven languages): the line under the title and the realms'
    choice were squeezed, and of the pane 1 px was left above its buttons. The page is as high as the window.
    Heights from the layout itself; with another font than the program's (Linux) the rows may be too high. The
    zooms above 100 %: there the window grows now and leaves 79 px and more to spare (measured) – at 100 % it is the
    560×480 it always was (the Russian page with a map chosen fits with 15 px to spare)."""
    from fogscout import qt_theme
    page = maps(lang)
    for z in (z for z in qt_theme.ZOOMS if z > 1.0):
        maps.zoom(page, z)
        for chosen in (False, True):
            page.open_big(("coal", 1)) if chosen else page.close_big()
            page.resize(_page_width(_least_window()), _least_height())
            _settle(page)
            lay, items, body = _column(page)
            rows = [it for i, it in enumerate(items) if i != body]
            least = lay.totalMinimumHeightForWidth(page.width())
            found = [f"the page is {page.height()} px, needs {least}"] if page.height() < least else []
            found += [f"a row is {it.geometry().height()} px, needs {_height_needed(it)}" for it in rows
                      if it.geometry().height() < _height_needed(it)]
            found += ["two rows lie on each other" for a, b in zip(items, items[1:])
                      if a.geometry().bottom() >= b.geometry().top()]
            if chosen:
                found += [f"a button of the pane is {b.height()} px, needs {b.minimumSizeHint().height()}"
                          for b in (page.p_back, page.p_fav, page.p_show) if b.height() < b.minimumSizeHint().height()]
            where = f"{z:.0%}, {page.width()}×{page.height()}, {'a map chosen' if chosen else 'tiles'}"
            assert not found or not _own_font(page), (where, found)


def test_the_maps_page_never_arranges_itself_inside_a_resize(maps, monkeypatch):
    """AC-04: a resize only notes that the arrangement is due (as qt_overlay does – rearranging a layout inside its
    own resize crashed Qt); it follows right after the event, once, and what is painted then is the new arrangement
    already. Nothing goes on arranging while the page only stands."""
    from PySide6.QtCore import QEvent, QObject
    from PySide6.QtWidgets import QBoxLayout
    from fogscout import qt_maps
    page = maps("de")
    maps.zoom(page, 1.0)
    page.open_big(("coal", 1))
    _settle(page)
    more = _buttons_more(page)                      # 0 in the program's own font: the threshold is DETAIL_BESIDE
    calls = []

    def spied(name):
        real = getattr(page, name)

        def spy(*args):
            frame, inside = sys._getframe(1), set()
            while frame is not None:
                inside.add(frame.f_code.co_name)
                frame = frame.f_back
            calls.append((name, sorted(inside & {"resizeEvent", "eventFilter"})))
            return real(*args)
        monkeypatch.setattr(page, name, spy)

    spied("_arrange_detail")
    spied("_arrange_profile")

    def state():
        return (page.grid_scroll.isVisible(), page.p_media.direction() == QBoxLayout.LeftToRight, page.detail.width())

    class Painted(QObject):
        seen = []

        def eventFilter(self, obj, e):              # noqa: N802 – Qt's name
            if e.type() == QEvent.Paint:
                self.seen.append(state())
            return False

    painted = Painted()
    page.detail.installEventFilter(painted)
    for width in (700, 1100, 560, 740, 1300, 600):  # instead of the tiles (profile beside the picture or below), beside
        del calls[:], painted.seen[:]
        was = state()
        page.resize(width, 700)
        assert not calls and state()[:2] == was[:2], width          # the resize itself arranged nothing
        page.qapp.processEvents()
        now = state()
        assert now[0] == (width >= qt_maps.DETAIL_BESIDE + more), width
        assert now[1] == (not now[0] and now[2] >= qt_maps.PROFILE_BESIDE), (width, now)
        assert all(seen == now for seen in painted.seen), (width, painted.seen, now)
        arranged = [c for c in calls if c[0] == "_arrange_detail"]
        assert len(arranged) == (now[:2] != was[:2]), (width, calls)  # once when it changes, else not at all
        assert not any(inside for _name, inside in calls), calls
        del calls[:]
        for _i in range(20):
            page.qapp.processEvents()
        assert not calls and state() == now, width                    # it stands: no timer keeps arranging


def test_keyboard_order_and_search_of_the_maps_page_are_as_before(maps):
    """The top row became a row that wraps and the search a field of its own class: Tab still goes chips → realm
    choice → search → map styles, the last row's button after the pane; "Suche leeren" empties and focuses it."""
    from PySide6.QtWidgets import QLineEdit
    page = maps("de")
    known = [page.realms, page.realm_pick, page.search, *page.style_btns.values(), page.no_hits_clear, page.p_back,
             page.p_fav, page.p_show, page.p_rotate, page.p_picture, page.p_note, _last_row(page)[0]]
    chain, w = [], page.nextInFocusChain()
    while w is not page:
        if any(w is k for k in known):
            chain.append(w)
        w = w.nextInFocusChain()
    assert [known.index(w) for w in chain] == list(range(len(known)))
    assert isinstance(page.search, QLineEdit) and page.search.isClearButtonEnabled()
    posted = []
    page._post = lambda a, arg=None: posted.append((a, arg))
    page.search.setText("coal")
    page.clear_search()
    assert posted == [("search", "coal"), ("search", "")] and page.search.text() == ""


def test_a_wrapped_row_fills_its_lines_only_when_asked(maps):
    """qt_layouts.FlowRow.fill_lines (1.57.207, off unless set): after a wrap an item that may grow takes the rest
    of its line – the maps page's search. Every other row keeps its items as wide as they ask, as before."""
    from PySide6.QtWidgets import QPushButton, QWidget
    from fogscout.qt_layouts import FlowRow
    page = maps("de")                       # only for the application and the cleaning up

    def row(fill):
        holder = QWidget(page)
        lay = FlowRow(holder, spacing=8)
        lay.fill_lines = fill
        a, b = QPushButton("a"), QPushButton("b")
        a.setFixedSize(120, 24)                 # both as high: their middles are on one line whatever the font
        b.setFixedHeight(24)
        b.natural_width = lambda: 60
        b._grow_to = 16777215
        lay.addWidget(a)
        lay.addWidget(b)
        return holder, a, b

    assert FlowRow().fill_lines is False
    for fill in (False, True):
        holder, a, b = row(fill)
        holder.setGeometry(0, 0, 150, 100)                             # 120 + 8 + 60 > 150: two lines
        holder.show()
        holder.layout().activate()
        assert a.y() < b.y() and b.x() == 0
        assert b.width() == (150 if fill else 60), fill
        holder.setGeometry(0, 0, 300, 100)                             # one line: the rest goes to b either way
        holder.layout().activate()
        assert a.y() + a.height() // 2 == b.y() + b.height() // 2 and b.width() == 300 - 120 - 8, fill
