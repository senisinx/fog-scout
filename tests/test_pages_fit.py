"""FSC-0116: every page fits the window, from the smallest one (560×480) to a full screen (3440×1440), at 100 and 150 %
text: nothing is cut, no page scrolls sideways, a wide window is used – and a width at which an arrangement changes never
makes it flip to and fro. Geometry only: no pictures compared, no time limits. The whole program runs on Linux only
(CI); the parts below run everywhere, inside a parent widget (Windows clips a window to the screen)."""
import importlib.util
import os
import sys
import time

import pytest

from layoutfit import cut_on
import test_maps_page
from test_maps_page import _settle
from test_qt import fake_app

maps_page = test_maps_page.maps                          # the fixture with a filled maps page
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = {1.0: ((560, 480), (900, 700), (1280, 720), (1366, 768), (1920, 1080), (1708, 1389), (3440, 1440)),
         1.5: ((900, 700), (1280, 720), (1366, 768), (1920, 1080), (1708, 1389), (3440, 1440))}


# ------------------------------------------------------------------ the whole program
def _tool():
    spec = importlib.util.spec_from_file_location("screenshots", os.path.join(ROOT, "tools", "screenshots.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def program(tmp_path):
    """``start(zoom)`` -> the program with rounds of three weeks, never on the screen."""
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
    from fogscout import history
    from fogscout.app import App
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    now, apps = time.time(), []
    for i in reversed(range(40)):
        name = ("Mount Ormond Resort", "Father Campbell's Chapel", "Coal Tower")[i % 3]
        history.append(str(tmp_path / "rounds.jsonl"), history.Round(
            now - i * 43_000, 600 + i, ("ormond", "chapel", "coal")[i % 3], name,
            role="killer" if i % 2 else "survivor", killer="The Skull Merchant", wait=60 + i, asks=True))   # FSC-0097: with its question

    def start(zoom):
        (tmp_path / "settings.json").write_text('{"welcome_seen": true, "ui_zoom": %s}' % zoom, encoding="utf-8")
        app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
        apps.append(app)

        def settle(turns=5):
            for _i in range(turns):
                app._drain_events()                  # (not _poll: each call of it starts a timer chain of its own)
                QApplication.instance().processEvents()

        def go(key):
            app.qt.show_page(key)
            settle()
            app._qt_refresh(force=True)
            settle()
            return app.qt._page(key)
        app.settle, app.go = settle, go
        app.qt.setAttribute(Qt.WA_DontShowOnScreen)
        app.qt.show()
        app.qt.build_all()
        settle()
        return app
    yield start
    for app in apps:
        app.quit()


@pytest.mark.parametrize("zoom", sorted(SIZES))
def test_no_page_and_no_tab_cuts_anything_in_any_window(program, zoom):
    from fogscout import qt_window
    tool, app, found = _tool(), program(zoom), []
    for size in SIZES[zoom]:
        app.qt.resize(*size)
        app.settle()
        for key, _label in qt_window.PAGES:
            page = app.go(key)
            for parts in tool._leaves(page, key):
                tool._open_folds(page)
                app._qt_refresh(force=True)
                app.settle()
                found += [(size, *parts, what) for what in cut_on(page)]
    assert not found, "\n".join(map(str, found))


@pytest.mark.parametrize("zoom", sorted(SIZES))
def test_a_page_stands_still_at_every_width(program, zoom):
    """The window's edge dragged from the smallest window to a full screen and back: after each step the page settles –
    a scroll bar that comes with one arrangement never brings the other one back."""
    app, moved = program(zoom), []
    for key in ("overview", "maps", "overlay", "stats", "settings", "calc"):
        page = app.go(key)
        widths = range(round(560 * (zoom if zoom > 1 else 1)), 3441, 113)
        for width in (*widths, *reversed(widths)):
            app.qt.resize(width, 900)
            if _moves(page, lambda: app.settle(12)):
                moved.append((key, width))
    assert not moved


def _places(page):
    from PySide6.QtWidgets import QWidget
    return [(id(w), w.geometry().getRect()) for w in page.findChildren(QWidget) if w.isVisibleTo(page)]


def _moves(page, settle) -> bool:
    """Whether the page goes on changing: something that came late (a slow computer) is over at the next look, an
    arrangement that flips to and fro never is."""
    settle()
    before = _places(page)
    for _i in range(4):
        settle()
        now = _places(page)
        if now == before:
            return False
        before = now
    return True


# ------------------------------------------------------------------ the parts, everywhere
@pytest.fixture
def stage():
    """``put(widget, zoom)`` -> the widget inside a parent of its own; ``settle()``. Zoom and widgets put back."""
    pytest.importorskip("PySide6")
    import shiboken6
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QWidget
    from fogscout import qt_common, qt_theme, qt_window
    qapp, holders = qt_window.application(), []
    old = qt_theme.current_dark(), qt_theme.current_zoom()

    def put(widget, zoom=1.0):
        holder = QWidget()
        holder.setAttribute(Qt.WA_DontShowOnScreen)
        widget.setParent(holder)
        holders.append(holder)
        qt_theme.set_dark(True, zoom)
        widget.setStyleSheet(qt_theme.stylesheet(True, zoom))
        qt_common.rezoom(widget, zoom)
        holder.show()
        widget.show()
        return widget

    def settle(turns=12):
        for _i in range(turns):
            qapp.processEvents()
    put.settle = settle
    yield put
    for holder in holders:
        if shiboken6.isValid(holder):
            holder.hide()
            shiboken6.delete(holder)
    qt_theme.set_dark(*old)
    qapp.processEvents()


def _boxes(n, width=100, height=40):
    from PySide6.QtWidgets import QWidget
    out = []
    for _i in range(n):
        w = QWidget()
        w.setMinimumSize(width, height)
        out.append(w)
    return out


def _overview(stage, zoom=1.0):
    from fogscout import overview, qt_pages
    page = stage(qt_pages.OverviewPage(lambda *a: None), zoom)
    page.update_page(overview.overview_model(fake_app(), time.time(), is_win=True), None, lambda k, label: "")
    return page


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_overview_never_cuts_a_button_and_pairs_its_cards_in_a_full_screen(stage, zoom):
    """A1: at 150 % «Aufnahmen einrichten …» was cut left and right. B10: a full screen has the cards in pairs, the half
    screen has not."""
    from fogscout import qt_layouts
    page = _overview(stage, zoom)
    for width in (560, 673, 760, 900, 1200, 1454, 3190):
        page.resize(round(width * (zoom if width < 700 else 1)), 1200)
        stage.settle()
        assert cut_on(page) == [], width
    pairs = [g for g in page.findChildren(qt_layouts.TileGrid) if g.min_width == round(page.PAIR_W * zoom)]
    assert pairs and all(g.last_spans for g in pairs)
    for grid in pairs:
        shown = len(grid._shown())
        assert grid.cols_for(1454) == 1 and grid.cols_for(round(2 * page.PAIR_W * zoom) + 12) == min(2, shown)


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_switches_of_the_overview_keep_their_longest_word_in_the_same_columns(stage, zoom):
    """Another font has wider words: «Automatische» was cut, and so was the state under a switch, at 150 %."""
    page = _overview(stage, zoom)
    first, last = page.switches[0], page.switch_states[-1]
    first.setText("Kartenerkennungsautomatik einschalten")
    last.setText("nur mit Bildschirmaufnahme unter Windows")
    last.show()
    for width in range(round(560 * zoom), 2000, 61):
        page.resize(width, 1200)
        stage.settle(6)
        assert cut_on(page) == [], width
        assert len({g.cols_for(900) for _head, g in page.switch_grids}) == 1


def test_the_last_card_of_a_row_takes_what_is_left(stage):
    from PySide6.QtWidgets import QWidget
    from fogscout.qt_layouts import TileGrid
    box = QWidget()
    grid = TileGrid(box, min_width=380, columns=2, spacing=12)
    grid.last_spans, grid.more = True, (900, 3)
    cards = _boxes(3)
    for c in cards:
        grid.addWidget(c)
    stage(box).resize(1012, 400)
    stage.settle()
    assert [c.width() for c in cards] == [500, 500, 1012]                     # two, and one across
    box.resize(3 * 900 + 24, 400)
    stage.settle()
    assert len({c.y() for c in cards}) == 1 and cards[0].width() == 900        # a full screen: all three
    grid.least_of = lambda: 700                                                # a chart that needs more room
    box.resize(1012, 400)
    stage.settle()
    assert [c.width() for c in cards] == [1012] * 3


def _table(stage, names, columns=4, zoom=1.0):
    from fogscout import qt_views
    t = stage(qt_views.Table(".t", lambda *a: None), zoom)
    cols = [("#0", "Map", "w")] + [(f"c{i}", f"Spalte {i}", "e") for i in range(columns)]
    t.show_state({"visible": True, "columns": cols, "colours": {}, "selection": [], "selectable": False, "stretch": 0,
                  "rows": [(f"r{i}", 0, n, ["12"] * columns, [], False) for i, n in enumerate(names)]})
    return t


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_a_table_keeps_the_names_whole_and_its_rows_together(stage, zoom):
    """A2: the names were squeezed to «Midwi…» – now the table scrolls inside itself. B7: in a full screen the first
    number stands near the name, not 1500 px away."""
    from fogscout import qt_views
    name = "Father Campbell's Chapel"
    t = _table(stage, [name, "Midwich"], 9, zoom)
    t.resize(420, 300)
    stage.settle()
    need = t.fontMetrics().horizontalAdvance(name)
    assert t.columnWidth(0) >= need and t.horizontalScrollBar().maximum() > 0
    t.resize(3100, 300)
    stage.settle()
    spare = round(qt_views.SPARE * zoom)
    assert need <= t.columnWidth(0) <= t._natural[0] + 2 * spare
    assert all(t.columnWidth(i) <= t._natural[i] + spare for i in range(1, 9)) and not t.horizontalScrollBar().maximum()


def test_a_low_window_has_a_lower_table(stage):
    """A5: at 560×480 the note and «Exportieren …» stood below the window's edge."""
    t = _table(stage, ["Coal Tower"] * 30)
    t.set_low(True)
    assert t.minimumHeight() == t.LOW_MIN_H and t.sizeHint().height() <= t.LOW_MIN_H
    t.set_low(False)
    assert t.minimumHeight() == t.MIN_H


def test_the_links_of_the_statistics_share_a_line_where_there_is_room(stage):
    """B9: the filters, the two links and the way back had a line each. Never one of them hidden or on another one."""
    from PySide6.QtWidgets import QWidget
    from fogscout.qt_layouts import HeadRows
    box = QWidget()
    head = HeadRows(box)
    filters, links, back = _boxes(3)
    filters.setMinimumWidth(400)
    links.setMinimumWidth(200)
    for w in (filters, links, back):
        head.addWidget(w)
    stage(box)
    for width, rows in ((900, [filters, back]), (450, [filters, back]), (400, [filters, back]), (299, None)):
        box.resize(width, 300)
        stage.settle()
        rects = [w.geometry() for w in (filters, links, back)]
        assert not any(a.intersects(b) for i, a in enumerate(rects) for b in rects[i + 1:]), width
        beside = [w for w in (filters, back) if w.y() == links.y()]
        assert beside == ([filters] if width == 900 else [back] if rows else []), width


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_two_diagrams_of_one_part_stand_side_by_side_in_a_wide_window(stage, zoom):
    """B8, and never one so narrow that its dates run into each other."""
    from fogscout import qt_views
    chart = stage(qt_views.Chart(), zoom)
    seen = []
    for width in range(400, 3200, 50):
        chart.resize(width, 300)
        chart._panels_n = None
        seen.append(chart.across())
        assert chart.across() == 1 or width / chart.across() >= chart.BESIDE_W * zoom
    assert seen == sorted(seen) and seen[0] == 1


def test_the_settings_use_up_to_three_columns(stage):
    """B4: a full screen left two thirds of itself empty; one or two cards are never stretched."""
    from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout
    from fogscout import qt_pages

    def column(n):
        col = qt_pages.CardColumn(None, row_w=760, columns=3)
        for i in range(n):
            card = QFrame()
            card.setFixedHeight(120)
            head = QHBoxLayout()
            QVBoxLayout(card).addLayout(head)
            col.add(str(i), card, head)
        return stage(col)

    def used(col):
        return len({c.parentWidget() for _i, c in col.cards})
    col = column(6)
    counts = []
    for width in (500, 1090, 1108, 1420, 1660, 1666, 2300):
        col.resize(width, 900)
        stage.settle()
        counts.append(used(col))
        assert all(c.width() <= 760 for _i, c in col.cards)
        order = [(c.parentWidget().x(), c.y()) for _i, c in col.cards]
        assert order == sorted(order)                             # still read down, then to the right
    assert counts == [1, 1, 2, 2, 2, 3, 3] or counts == sorted(counts) and set(counts) == {1, 2, 3}
    few = column(2)
    few.resize(2300, 900)
    stage.settle()
    assert used(few) == 2 and all(c.width() <= 760 for _i, c in few.cards)


def _editor(stage, zoom=1.0):
    from fogscout import qt_window
    page = stage(qt_window.FormPage(lambda *a: None, "Overlay", qt_window.SPECS["overlay"], "overlay"), zoom)
    order = ("map", "text", "hud", "today", "music", "inputs", "loadouts", "charts", "timers", "duel")
    page.show_states({"ov.elements": {"visible": True, "data": {     # (with an empty row above it the page is laid out differently)
        "order": order, "selected": "map", "rows": {n: {"shown": True, "size": 100} for n in order}}}})
    return page, page.editor


def _picture(ed):
    """(px left empty beside, above and below the picture, its width) in the canvas – a 21:9 screen unless one is known."""
    sw, sh = ed.canvas._data.get("screen") or (21, 9)
    k = min(ed.canvas.width() / sw, ed.canvas.height() / sh)
    return ed.canvas.width() - k * sw, ed.canvas.height() - k * sh, k * sw


@pytest.mark.parametrize("zoom", [1.0, 1.5])
@pytest.mark.parametrize("screen", [(3440, 1440), (1920, 1080)])
def test_nothing_stands_empty_beside_the_picture_of_the_overlay_page(stage, zoom, screen):
    """FSC-0128 (user: "wieder links und rechts viel Platz"): FSC-0123 still held the picture to a share of a low window's
    height – 871 px wide in a column of 1170. Draft "B": the picture fills its place at every size; what a low window
    leaves beside it is the settings'."""
    from fogscout import qt_overlay
    page, ed = _editor(stage, zoom)
    page.show_states({"ov.preset_state": {"visible": True, "text": "Keine Vorlage angewendet. Eine Vorlage ändert sich nie. " * 3}})
    ed.canvas._data = {**ed.canvas._data, "screen": screen}
    seen = set()
    for width, height in ((560, 480), (700, 700), (800, 700), (1050, 600), (1050, 708), (1300, 700), (1508, 687), (1508, 1000),
                          (1508, 1361), (1240, 1440), (2300, 1100), (3240, 1408)):
        page.resize(width, height)
        assert not _moves(page, stage.settle), (width, height)
        beside, above, _w = _picture(ed)
        assert beside <= 2 and above <= 6, (width, height, beside, above)
        c, i, r = ed.canvas_box.geometry(), ed.inspector.geometry(), ed.rail.geometry()
        assert r.width() == ed.width() and r.bottom() < c.top()
        seen.add(ed.mode())
        assert not any(p.isVisible() and not q.isHidden() and p.geometry().intersects(q.geometry())
                       for p, q in ((ed.canvas_box, ed.inspector), (ed.canvas_box, ed.under), (ed.under, ed.inspector)))
        if ed.mode() == "beside":                                               # all of it in the window, nothing between
            assert i.left() - c.right() - 1 == qt_overlay.GAP and i.right() == ed.width() - 1 and i.top() == c.top()
            assert i.width() >= round(qt_overlay.SETTINGS_W * zoom) and ed.under.geometry().top() > c.bottom()
            assert c.width() >= qt_overlay.picture_least(zoom)
            if c.width() > qt_overlay.picture_least(zoom):
                assert ed.height() <= ed._view_height() + 1, (width, height)
        else:
            assert c.width() == ed.width() and i.top() > c.bottom() and i.height() >= qt_overlay.SETTINGS_H
    assert seen == {"narrow", "below", "beside"}


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_picture_of_the_overlay_page_follows_a_window_that_only_gets_lower(stage, zoom):
    page, ed = _editor(stage, zoom)
    page.resize(round(1454 * zoom), round(1000 * zoom))
    stage.settle()
    before = ed.canvas_box.width()
    page.resize(round(1454 * zoom), round(640 * zoom))
    stage.settle()
    assert ed.mode() == "beside" and ed.canvas_box.width() < before and max(_picture(ed)[:2]) <= 6
    assert ed.canvas_box.width() + ed.inspector.width() + 10 == ed.width()


def test_the_groups_of_an_elements_settings_stand_in_columns_where_there_is_room(stage):
    """FSC-0128: read down one column, then the next; each at least block_columns wide."""
    from fogscout.qt_layouts import BlockColumns
    page, ed = _editor(stage)
    grid = next(g for g in (ed.tabs.widget(ed.tabs.currentIndex()).findChildren(BlockColumns)))
    counts = []
    for width, height in ((900, 1300), (1300, 1300), (1508, 1361)):
        page.resize(width, height)
        stage.settle()
        at = [it.geometry() for it in grid._shown()]
        assert not any(a.intersects(b) for i, a in enumerate(at) for b in at[i + 1:]), width
        assert [(r.x(), r.y()) for r in at] == sorted((r.x(), r.y()) for r in at)
        assert all(r.width() >= min(grid.min_width, grid.geometry().width()) for r in at)
        counts.append(len({r.x() for r in at}))
    assert counts == sorted(counts) and counts[0] == 1 and counts[-1] >= 2, counts


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_overlay_page_stands_still_at_every_size_while_the_window_is_dragged(stage, zoom):
    page, ed = _editor(stage, zoom)
    for k in range(24):
        page.resize(round((900 + 7 * k) * zoom), 760 - 9 * k)
        stage.settle(4)
        first = ed.canvas_box.geometry().getRect()
        stage.settle(8)
        assert ed.canvas_box.geometry().getRect() == first, k


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_overlay_page_changes_once_at_each_width_and_then_stands_still(stage, zoom):
    from PySide6.QtWidgets import QWidget
    from fogscout import qt_overlay
    page, ed = _editor(stage, zoom)
    parts = {id(w) for w in page.findChildren(QWidget)}              # (compared below while all of them still live)
    for edge in (round(qt_overlay.COLUMNS_FROM * zoom), qt_overlay.beside_from(zoom)):
        page.resize(edge, round(700 * zoom))
        stage.settle()
        off = page.width() - ed.width()                    # what the page has beside the editor
        widths = range(edge + off - 4, edge + off + 5)
        for turn in (widths, reversed(widths)):
            modes = []
            for width in turn:
                page.resize(width, round(700 * zoom))
                assert not _moves(page, stage.settle), width
                modes.append(ed.mode())
            assert len(set(modes)) == 2 and sum(a != b for a, b in zip(modes, modes[1:])) == 1
    assert parts <= {id(w) for w in page.findChildren(QWidget)}                # moved, never built again


def test_small_realms_share_a_line_in_their_order(stage):
    """B2: every realm began a line of its own; the order and the size of the tiles stay."""
    from PySide6.QtWidgets import QWidget
    from fogscout.qt_layouts import TileGroups
    box = QWidget()
    lay = TileGroups(box, min_width=150, columns=16, spacing=12)
    groups = [(_boxes(1, 80, 20)[0], _boxes(n)) for n in (2, 2, 5, 1)]
    for head, tiles in groups:
        lay.add_group(head, tiles)
    stage(box)
    for width in (150, 320, 700, 1454, 3190):
        box.resize(width, 1500)
        stage.settle()
        everything = [w for head, tiles in groups for w in (head, *tiles)]
        rects = [w.geometry() for w in everything]
        assert not any(a.intersects(b) for i, a in enumerate(rects) for b in rects[i + 1:]), width
        assert all(r.right() < width for r in rects) and len({t.width() for _h, ts in groups for t in ts}) == 1
        heads = [(h.y(), h.x()) for h, _t in groups]
        assert heads == sorted(heads)
        for head, tiles in groups:
            assert head.x() == tiles[0].x() and head.geometry().bottom() < tiles[0].y()
    assert len({h.y() for h, _t in groups}) == 1                               # a full screen: one line


def test_a_low_window_lets_the_rows_of_the_maps_scroll_with_the_tiles(maps_page):
    """B3: at 560×480 the search and the choices left 120 px for the maps. The keyboard stays where it was."""
    from PySide6.QtWidgets import QApplication
    from fogscout import qt_maps
    page = maps_page()
    page.resize(560, qt_maps.LOW_H + 100)
    _settle(page)
    page.search.setFocus()
    active = QApplication.focusWidget() is page.search          # (a window that is never shown may not get it)
    order = [w for w in (page.search, *(t for _r, _h, ts in page._groups for t in ts))]
    high = page.grid_scroll.viewport().height()
    assert not page._low and not page.grid_scroll.widget().isAncestorOf(page.search)
    page.resize(560, 440)
    _settle(page)
    assert page._low and page.grid_scroll.widget().isAncestorOf(page.search)
    assert page.grid_scroll.viewport().height() > high - 260 and page.grid_scroll.viewport().height() >= 300
    assert not active or QApplication.focusWidget() is page.search
    ring, w = [], page.search
    for _i in range(500):
        ring.append(w)
        w = w.nextInFocusChain()
        if w is page.search:
            break
    assert [w for w in ring if w in order] == order                            # Tab: the search, then the tiles
    page.resize(560, qt_maps.LOW_H + 100)
    _settle(page)
    assert not page._low and not page.grid_scroll.widget().isAncestorOf(page.search)
    for height in (*range(qt_maps.LOW_H - 3, qt_maps.LOW_H + 4), *range(qt_maps.LOW_H + 3, qt_maps.LOW_H - 4, -1)):
        page.resize(560, height)
        assert not _moves(page, lambda: _settle(page))
        assert page._low == (height < qt_maps.LOW_H)
