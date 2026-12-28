"""FSC-0061 (looking through 1.61.9 in seven languages): texts that were cut off in a small window or with large text –
the records' tiles, the setup assistant, the round report's legend, the timers' choices."""
import pytest

from fogscout import i18n, qt_theme

LANGS = ("de", "en", "it", "ru", "zh", "ja", "ko")
LONG = "D:\\" + "Aufnahmen_von_Dead_by_Daylight_" * 4


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def keep(qapp):
    """Qt widgets of a test, deleted right after it (tests/test_qt.py)."""
    import shiboken6
    widgets = []
    yield lambda w: widgets.append(w) or w
    for w in widgets:
        if shiboken6.isValid(w):
            if hasattr(w, "apply_theme"):
                w.apply_theme(True, 1.0)              # the text zoom counts for the whole program – also the next test
            w.hide()
            shiboken6.delete(w)
    qapp.processEvents()


@pytest.fixture
def lang():
    """Sets the language of the texts; the one from before afterwards."""
    before = i18n.current()
    yield i18n.set_language
    i18n.set_language(before)


def _settle(qapp):
    for _i in range(6):
        qapp.processEvents()


def _window(keep, zoom=1.0):
    from fogscout import qt_window
    win = keep(qt_window.MainWindow(lambda a, arg=None: None))
    win.apply_theme(True, zoom)
    return win


def _whole(label) -> bool:
    """The label's text fits into it: every word in its width, every line in its height."""
    from PySide6.QtCore import QRect, Qt
    room = label.contentsRect()
    flags = int(Qt.TextWordWrap) if label.wordWrap() else 0
    need = label.fontMetrics().boundingRect(QRect(0, 0, room.width(), 9999), flags, label.text())
    return need.width() <= room.width() + 1 and need.height() <= room.height() + 1


def test_the_words_of_a_records_tile_wrap(qapp, keep):
    """K1: "83% entkommen" ended at the edge of its tile; a word wider than the tile takes fewer columns."""
    from fogscout.dashboard import Tile
    from fogscout.qt_views import TilesView
    view = keep(TilesView())
    view.setStyleSheet('QLabel[class="kpi"] { font-size: 26px; }')
    tiles = [Tile("Meiste Runden", "6"), Tile("Beste Woche", "83% entkommen", "ab 23.11.26", 0.83, wrap=True)] * 2
    view.show_state({"data": tiles, "visible": True})
    view.show()
    value = view._tiles[1][1].value
    word = value.fontMetrics().horizontalAdvance("entkommen")
    line = value.fontMetrics().horizontalAdvance("83% entkommen")
    pad = 2 * qt_theme.PAD_CARD[0]
    # two lines, just so, and a word wider than its tile
    for tile_w, columns in ((line + pad - 6, 2), (max(150, word + pad + 6), 2), (word + pad - 10, 1)):
        view.resize(2 * tile_w + 12, 600)
        _settle(qapp)
        assert _whole(value) and view._grid.cols_for(view.width()) == columns, (tile_w, value.width(), word, line)
    view.show_state({"data": [Tile("Beste Runde", "1.38 Mio.")] * 4, "visible": True})      # the others stay on one line
    assert not value.wordWrap() and not view._tiles[0][1].value.wordWrap() and not view._grid.whole_words


@pytest.mark.parametrize("code", LANGS)
@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_the_setup_assistant_fits_a_small_window(qapp, keep, lang, code, zoom):
    """K2, K4, K5: no step scrolls sideways – the game languages, a long heading, a long folder –, and the list beside
    them shows its names and "… von 8 angesehen" whole."""
    from PySide6.QtWidgets import QScrollArea
    from fogscout import qt_pages
    from fogscout.appconst import HOTKEY_LABELS
    from fogscout.i18n import _
    from fogscout.qt_common import soft_wrap
    lang(code)
    win = _window(keep, zoom)
    win.resize(600, 700)
    win.show()
    win.show_setup(True)
    shown = {f"det.lang.{c}": {"text": c.upper()} for c in qt_pages.GAME_LANGS}
    shown |= {f"st.hk.{k}.label": {"text": _(dict(HOTKEY_LABELS)[k])} for k in qt_pages.SETUP_HOTKEYS}
    shown |= {f"st.hk.{k}": {"text": "Ctrl+Alt+M"} for k in qt_pages.SETUP_HOTKEYS}
    shown |= {"st.more.rec_dir": {"text": _("Aufnahmeordner wählen …")}, "st.more.rec_folder": {"text": soft_wrap(LONG)}}
    win.show_states("setup", {k: {"enabled": True, "visible": True, **v} for k, v in shown.items()})
    s = win.setup
    side = set()
    for i, page in enumerate(s.pages):
        s.go(i)
        _settle(qapp)
        assert [sa.horizontalScrollBar().maximum() for sa in page.findChildren(QScrollArea)] == [0], i + 1
        assert _whole(s.seen_label)
        assert all(r.width() >= r.sizeHint().width() for r in s.rows)
        side.add(s.steps.x())
    assert len(side) == 1                                      # the list keeps its width from step to step


def test_a_step_asks_for_the_room_of_its_bold_name(qapp, keep, monkeypatch):
    """K4: the step on display stands in bold – "Запуск и уведомления" needs more room then."""
    from PySide6.QtGui import QFont, QFontMetrics
    from fogscout.qt_pages import StepRow
    row = keep(StepRow("Запуск и уведомления", False))
    assert row._bold().bold()
    bold = QFont(row.font())
    bold.setPixelSize(40)                          # a bold font for certain wider than the plain one, on every system
    monkeypatch.setattr(StepRow, "_bold", lambda self: bold)
    assert row.sizeHint().width() - 36 > QFontMetrics(bold).horizontalAdvance(row.text())     # 36: sign and margins


def test_the_game_languages_take_fewer_columns_in_a_narrow_window(qapp, keep):
    """K2: five columns where they fit, down the first and then the next; fewer in a narrow page."""
    from fogscout import qt_pages
    win = _window(keep)
    win.resize(1100, 760)
    win.show()
    win.show_setup(True)
    win.show_states("setup", {f"det.lang.{c}": {"text": c.upper(), "enabled": True, "visible": True} for c in qt_pages.GAME_LANGS})
    _settle(qapp)
    grid = win.setup.pages[0].findChild(qt_pages._CellGrid)
    assert grid.shown == 5
    grid.arrange(grid._need(3))
    assert grid.shown == 3
    grid.arrange(grid._need(3) - 1)
    assert grid.shown == 2
    grid.arrange(10)
    assert grid.shown == 1
    order = [grid.grid.itemAtPosition(i, 0).widget() for i in range(len(grid.cells))]
    assert order == grid.cells
    grid.arrange(None)
    assert grid.shown == 5 and grid.grid.itemAtPosition(0, 1).widget() is grid.cells[3]


def test_the_legend_of_the_round_report_wraps(qapp, keep, lang):
    """K3: every sign and word stands inside the page, on more lines where it is narrow; the page gives the height."""
    from fogscout import roundreport
    from fogscout.history import Round
    from fogscout.qt_views import CourseView
    events = [[10.0, "hit", 1], [20.0, "down", 1], [30.0, "hook", 1], [50.0, "unhook", 1], [160.0, "gone", 2]]
    course = roundreport.course(Round(1000.0, 200.0, "coal", "Coal Tower", role="survivor", events=events))
    for code in LANGS:
        lang(code)
        v = keep(CourseView("k", None))
        v.show_state({"data": course, "dark": True})
        fm = v.fontMetrics()
        one = v._legend(fm, 5000)
        assert {e[3] for e in one} == {0} and v.heightForWidth(5000) == v.minimumHeight()
        end = max(x + 2 * v.R + 6 + fm.horizontalAdvance(word) for _k, word, x, _line in one)
        width = int(end) - 20                                  # not all of them fit
        rows = v._legend(fm, width)
        assert [e[:2] for e in rows] == [e[:2] for e in one] and max(e[3] for e in rows) >= 1
        assert all(x + 2 * v.R + 6 + fm.horizontalAdvance(word) <= width for _k, word, x, _line in rows)
        assert v.heightForWidth(width) == v.minimumHeight() + max(e[3] for e in rows) * v.LANE
        assert v.hasHeightForWidth() and v.sizePolicy().hasHeightForWidth()


@pytest.mark.parametrize("zoom", (1.0, 1.5))
@pytest.mark.parametrize("code", LANGS)
def test_the_choice_of_a_timer_shows_its_longest_name(qapp, keep, lang, code, zoom):
    """K4: "Защита после снятия с крюка (все выжившие)" was cut; the timers' choices take the room it needs."""
    from PySide6.QtWidgets import QStyle, QStyleOptionComboBox
    from fogscout import qt_window, timers
    from fogscout.app_timers import CHOICE_PX, CHOICE_PX_MAX
    from fogscout.i18n import _
    lang(code)
    win = _window(keep, zoom)
    node = {"kind": "card", "key": ".c", "row": False, "grid": False, "children": [
        {"kind": "box", "key": ".c.r", "row": True, "grid": False, "side": "top", "children": [
            {"kind": "combo", "key": ".c.r.a", "side": "left", "px": CHOICE_PX, "px_max": CHOICE_PX_MAX, "whole": True},
            {"kind": "button", "key": ".c.r.b", "side": "left"}, {"kind": "button", "key": ".c.r.d", "side": "left"}]}]}
    page = qt_window.AutoPage(lambda a, arg=None: None, "Timer", node)
    page.setParent(win.stack)
    names = [_(name) for _key, name in timers.choices()]
    w = page.controls[".c.r.a"][1]
    longest = max(names, key=w.fontMetrics().horizontalAdvance)
    page.show_states({".c.r.a": {"values": names, "value": longest, "enabled": True, "visible": True},
                      ".c.r.b": {"text": "Start", "enabled": True, "visible": True},
                      ".c.r.d": {"text": "– aus –", "enabled": True, "visible": True}})
    page.resize(round(530 * zoom), 400)
    win.show()
    page.show()
    _settle(qapp)
    assert w.currentText() == longest
    o = QStyleOptionComboBox()
    w.initStyleOption(o)
    room = w.style().subControlRect(QStyle.CC_ComboBox, o, QStyle.SC_ComboBoxEditField, w).width()
    assert w.fontMetrics().horizontalAdvance(longest) <= room + 1
    assert round(CHOICE_PX * zoom) <= w.width() <= round(CHOICE_PX_MAX * zoom)
