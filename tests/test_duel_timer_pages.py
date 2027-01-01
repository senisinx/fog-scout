"""FSC-0113: the pages "1v1" and "Timer" – every function is there and works, a value shown twice is one value, nothing moves
while a clock runs, and everything fits at every width. The pages are built from the program's own methods on a stand-in for
the App, with its real model, page and controls."""
import sys
import types

import pytest

from fogscout import duel, i18n, qt_theme, timers
from fogscout import uimodel as ui

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QScrollArea, QWidget  # noqa: E402

from fogscout.app import App  # noqa: E402
from fogscout.app_hotkeys import Hotkeys  # noqa: E402
from fogscout.app_overlay import OverlayTab  # noqa: E402
from fogscout.app_qt import QtShell, ui_act, ui_layout, ui_shown, ui_state  # noqa: E402
from fogscout.app_sysinfo import SysInfo  # noqa: E402
from fogscout.app_timers import TimersCard  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402
from layoutfit import misfits  # noqa: E402

KEYS = ("duel.on", "duel.me", "duel.them", "duel.stop_on_down", "timers.on", "timers.own_name", "timers.own_s", "timers.sound",
        "timers.auto_unhook", "timers.hook_row")


class Desk(TimersCard, SysInfo, OverlayTab, Hotkeys, QtShell):
    """What the two pages need of the App."""
    _scroll_tab, _slider = App._scroll_tab, App._slider

    def __init__(self, **overlay):
        import copy
        o = copy.deepcopy(DEFAULTS["overlay"])
        o.update({"show_duel": True, "show_timers": True, **overlay})
        self.settings = {"overlay": o, "hotkeys": {"chase_toggle": "f6", "chase_swap": "f7", "chase_reset": "f8", "timer_1": "f9",
                                                   "timer_4": "ctrl+shift+f12"}}
        self.nb, self._hk_rec, self.saved, self.shown = ui.Notebook(ui.Root()), None, 0, []
        self.qt = types.SimpleNamespace(show_page=self.shown.append)
        self._timer_board, self._chase = timers.TimerBoard(), timers.Chase()
        self.root = types.SimpleNamespace(after=lambda *a: None)
        place = ui.Frame(self.nb)
        self._timers_box_ui(place, o)
        self.tabs = {"duel": self._tab_duel(), "timers": self._tab_timers()}
        for tab in self.tabs.values():
            self.nb.add(tab)

    def _save_soon(self):
        self.saved += 1

    def _tick_overlay(self, reschedule=True):
        self._duel_page_tick()
        self._timers_page_tick()

    def _layout_mark(self):
        pass

    def _sel_sync(self):
        pass

    def _select(self, name):
        self.shown.append(name)

    def _chase_keep(self):
        pass


@pytest.fixture
def qapp():
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def show(qapp):
    """show(desk, "duel" | "timers", zoom, dark) → the page, on the screen. ``any_size``: not on it – Windows makes no window larger
    than the screen, and the one of a CI machine is small."""
    import shiboken6
    from fogscout import qt_window
    before, dark0, made = i18n.current(), qt_theme.current_dark(), []

    def build(desk, which, zoom=1.0, dark=True, any_size=False):
        qt_theme.set_dark(dark, zoom)
        reg = {}
        node = ui_layout(desk.tabs[which], reg)
        desk._qt_auto = reg

        def post(action, arg=None):
            if action == "act" and ui_shown(reg[arg[0]]):
                ui_act(reg[arg[0]], arg[1])
            elif action == "hk_record":
                desk._hk_begin(desk._hk_name(arg))
            desk._duel_page_tick()
            desk._timers_page_tick()
            page.show_states({k: ui_state(reg[k]) for k in page.controls if k in reg})
        page = qt_window.AutoPage(post, "1v1" if which == "duel" else "Timer", node)
        page.setStyleSheet(qt_theme.stylesheet(dark, zoom))
        made.append(page)
        page.reg, page.refresh = reg, lambda: post("")
        page.refresh()
        page.setAttribute(Qt.WA_DontShowOnScreen, any_size)
        page.resize(1000, 800)
        page.show()
        _settle(qapp)
        assert len([w for _k, w, _x in page.controls.values() if w.isVisibleTo(page)]) > 30
        return page
    yield build
    for page in made:
        if shiboken6.isValid(page):
            page.hide()
            shiboken6.delete(page)
    i18n.set_language(before)
    qt_theme.set_dark(dark0, 1.0)
    qapp.processEvents()


def _settle(qapp):
    for _i in range(5):
        qapp.processEvents()


def _of(page, desk, key):
    """The Qt control of the model widget registered as ``key``."""
    return page.controls[str(desk._qt_reg[key])][1]


def _button(page, text):
    return next(w for kind, w, _x in page.controls.values() if kind == "button" and w.text() == text)


def _click(w):
    QTest.mouseClick(w, Qt.LeftButton)


@pytest.fixture
def clock(monkeypatch):
    """The time the pages see."""
    from fogscout import app_timers
    now = [1000.0]
    monkeypatch.setattr(app_timers.time, "time", lambda: now[0])
    return now


def _round(desk, clock, a, b):
    for seconds in (a, b):
        desk.chase_toggle()
        clock[0] += seconds
        desk.chase_toggle()
        desk.chase_swap()


# ------------------------------------------------------------------ nothing is lost
def test_the_keys_of_the_search_are_all_there():
    desk = Desk()
    assert [k for k in KEYS if k not in desk._qt_reg] == []


def test_the_1v1_page_does_with_the_mouse_what_the_hotkeys_do(qapp, show, clock):
    desk = Desk()
    page = show(desk, "duel")
    _click(_button(page, "Chase starten"))
    assert desk._chase.running()
    clock[0] += 12
    _click(_button(page, "Chase stoppen"))
    assert not desk._chase.running() and desk._chase.times[0] == pytest.approx(12)
    _click(_button(page, "Seite wechseln"))
    assert desk._chase.side == 1
    _click(_button(page, "Zurücksetzen"))
    assert desk._chase.times == [None, None] and desk._chase.side == 0
    _click(_of(page, desk, "duel.on").box)
    assert desk.settings["overlay"]["show_duel"] is False
    _click(_of(page, desk, "duel.stop_on_down").box)
    assert desk.settings["overlay"]["chase_stop_on_down"] is True


def test_the_names_are_written_on_the_board_itself(qapp, show):
    desk = Desk()
    page = show(desk, "duel")
    me, them = _of(page, desk, "duel.me"), _of(page, desk, "duel.them")
    assert (me.placeholderText(), them.placeholderText()) == ("ICH", "GEGNER") and "12" in me.toolTip()
    me.setFocus()
    QTest.keyClicks(me, "Marlene")
    assert desk.settings["overlay"]["duel_me"] == "Marlene" and me.text() == "Marlene"
    assert duel.names(desk.settings["overlay"]) == ("MARLENE", "GEGNER")


def test_the_timers_page_does_with_the_mouse_what_the_hotkeys_do(qapp, show, clock):
    desk = Desk(timer_slots=["bt", "ds", "", "otr"])
    page = show(desk, "timers")
    starts = [w for kind, w, _x in page.controls.values() if kind == "button" and w.objectName() == "boardsign"]
    assert len(starts) == timers.SLOTS and all(w.text() and w.toolTip() == w.text() for w in starts)
    _click(starts[1])
    clock[0] += 5
    assert desk._timer_board.left(1, clock[0]) == pytest.approx(timers.presets()["ds"].seconds - 5)
    _click(_button(page, "Alle zurücksetzen"))
    assert desk._timer_board.left(1, clock[0]) is None
    for key, name in (("timers.on", "show_timers"), ("timers.sound", "timers_sound"), ("timers.auto_unhook", "timers_auto_unhook"),
                      ("timers.hook_row", "hook_row"), ("timers.backdrop", "timers_backdrop")):
        was = desk.settings["overlay"].get(name, name in ("timers_sound", "timers_backdrop"))
        _click(_of(page, desk, key).box)
        assert desk.settings["overlay"][name] is not was, key


def test_a_button_that_would_do_nothing_cannot_be_pressed(qapp, show):
    """With "In game" off, or no timer chosen in a row, they looked ready and a click did nothing."""
    desk = Desk(timer_slots=["bt", "ds", "otr", ""])
    desk._tick_overlay()
    buttons = [*desk.duel_btns, *desk.timer_start_btns, desk.timers_clear_btn]
    off = lambda: [b.cget("state") == "disabled" for b in buttons]  # noqa: E731
    assert off() == [not s for s in (1, 1, 1, *timers.slots(desk.settings["overlay"]), 1)] and off()[6]
    for var, changed in ((desk.duel_on_var, desk._duel_on_changed), (desk.timers_on_var, desk._timers_on_changed)):
        var.set(False)
        changed()
    assert all(off())
    desk.duel_on_var.set(True)
    desk._duel_on_changed()
    assert not any(off()[:3]) and all(off()[3:])


def test_the_own_timers_name_and_seconds_stand_in_its_rows_only_while_a_slot_counts_it(qapp, show):
    desk = Desk(timer_slots=["bt", "own", "ds", "own"], timer_own_name="GEN", timer_own_s=75)
    page = show(desk, "timers")
    names = [_of(page, desk, "timers.own_name" + x) for x in ("", ".2", ".3", ".4")]
    assert [w.isVisibleTo(page) for w in names] == [False, True, False, True]
    names[1].setFocus()
    names[1].selectAll()
    QTest.keyClicks(names[1], "TOTEM")
    page.refresh()
    assert desk.settings["overlay"]["timer_own_name"] == "TOTEM" and names[3].text() == "TOTEM"
    combo = next(w for kind, w, _x in page.controls.values() if kind == "combo" and w.accessibleName() == "Timer 1")
    combo.activated.emit(combo.findText("Eigener Timer"))
    _settle(qapp)
    assert desk.settings["overlay"]["timer_slots"][0] == "own" and names[0].isVisibleTo(page)


@pytest.mark.parametrize("which", ("duel", "timers"))
def test_a_hotkey_is_recorded_on_its_own_key(qapp, show, monkeypatch, which):
    asked = []
    monkeypatch.setattr(Desk, "_hk_begin", lambda self, key: (asked.append(key), setattr(self, "_hk_rec", key)))
    desk = Desk()
    page = show(desk, which)
    chips = [(k, w) for k, (kind, w, _x) in page.controls.items() if kind == "hotkey"]
    want = ["chase_toggle", "chase_swap", "chase_reset"] if which == "duel" else ["timer_1", "timer_2", "timer_3", "timer_4", "timer_clear"]
    for key, w in chips:
        _click(w)
    assert asked == want and not desk._chase.running()                   # the key's cap never presses its button
    assert chips[-1][1].text() == "…" and chips[0][1].text() == ("F6" if which == "duel" else "F9")
    assert len({w.width() for _k, w in chips}) == (1 if which == "timers" else len({w.width() for _k, w in chips}))
    desk.hk_status.set("schon vergeben")
    page.refresh()
    assert any(w.text() == "schon vergeben" for kind, w, _x in page.controls.values() if kind == "hint")
    desk.settings["overlay"]["show_" + which] = False                      # switched off: that is said first
    page.refresh()
    assert any(w.text().startswith("Aus – ") and w.text().endswith("schon vergeben") for kind, w, _x in page.controls.values()
               if kind == "hint")


def test_the_search_offers_the_settings_not_the_times(qapp, show, clock):
    from fogscout.qt_window import SEARCH_KINDS
    desk = Desk()
    _round(desk, clock, 60, 45)
    page = show(desk, "duel")
    words = {(extra[0] if kind == "slider" else w).text() for kind, w, extra in page.controls.values() if kind in SEARCH_KINDS}
    assert {"Letzte Runden", "Chase starten", "Position", "Deckkraft", "Bei einem Down stoppen", "Im Spiel"} <= words
    assert not [t for t in words if ":" in t or "Punkt geholt" in t]


@pytest.mark.parametrize("which", ["duel", "timers"])
def test_every_button_says_in_its_tooltip_what_it_does_here(qapp, which):
    from fogscout import tooltip
    desk = Desk()
    tooltip.attach_all(desk.tabs[which])
    assert tooltip.missing(desk.tabs[which]) == []
    if which == "duel":                                                    # not the one of the overlay page's button of that name
        assert [b._dbdms_tip() for b in desk.duel_btns] == [
            tooltip.TIPS[k] for k in ("Chase starten/stoppen", "Chase: andere Seite", "Chase zurücksetzen")]


# ------------------------------------------------------------------ one value, two places
@pytest.mark.parametrize("which", ("duel", "timers"))
def test_place_size_and_opacity_are_the_ones_of_the_overlay_page(qapp, show, which):
    desk = Desk()
    page, o = show(desk, which), desk.settings["overlay"]
    pos = _of(page, desk, which + ".pos")
    pos.activated.emit(1)
    assert getattr(desk, which + "_pos_var").get() == pos.itemText(1) and desk._qt_reg[f"ov.{which}_pos"].get() == pos.itemText(1)
    desk._qt_reg[f"ov.{which}_pos"]._opts["textvariable"].set(pos.itemText(0))          # chosen over there
    page.refresh()
    assert pos.currentText() == pos.itemText(0)
    size, see = (page.controls[str(desk._qt_reg[which + x])][2] for x in (".size", ".opacity"))
    size[1].setValue(120)
    see[1].setValue(60)
    assert (o[which + "_scale"], o[which + "_opacity"]) == (1.2, 0.6)
    desk._set_size(which, 90)
    desk._sel = which
    desk.opacity_var = ui.DoubleVar(value=70)
    desk._opacity_changed()
    page.refresh()
    assert (size[1].value(), see[1].value()) == (90, 70) and see[2].text().startswith("70")
    assert (o[which + "_scale"], o[which + "_opacity"]) == (0.9, 0.7)                   # following does not write
    _click(_button(page, "Im Overlay …"))
    assert desk.shown == [which, "overlay"]


# ------------------------------------------------------------------ the last rounds
def test_the_last_rounds_are_kept_until_reset_and_only_in_memory(qapp, show, clock):
    desk = Desk(duel_me="Marlene")
    page = show(desk, "duel")
    view = next(w for kind, w, _x in page.controls.values() if kind == "rounds")
    for a, b in ((44, 51.7), (30, 30), (62.5, 57)):
        _round(desk, clock, a, b)
    page.refresh()
    rows = view._data["rows"]
    assert [r[0] for r in rows] == [3, 2, 1] and [r[3] for r in rows] == [0, -1, 1]
    assert view.words(rows[0]) == ("Runde 3", "1:02.5", "0:57.0", "Punkt: MARLENE")
    assert view.words(rows[1])[3] == "Unentschieden" and view.words(rows[2])[3] == "Punkt: GEGNER"
    assert "1:02.5" in view.accessibleDescription()
    for _n in range(timers.CHASE_KEEP + 3):
        _round(desk, clock, 10, 20)
    assert len(desk._chase.rounds) == timers.CHASE_KEEP and desk._chase.rounds[0][0] == timers.CHASE_KEEP + 6
    assert "rounds" not in str(desk.settings)
    desk.chase_reset()
    assert desk._chase.rounds == []


def test_a_tall_window_shows_more_rounds(qapp, show):
    page = show(Desk(), "duel", any_size=True)
    view = next(w for kind, w, _x in page.controls.values() if kind == "rounds")
    page.resize(1500, 700)
    _settle(qapp)
    few = view.shown()
    page.resize(1500, 1389)
    _settle(qapp)
    assert few == 3 and view.shown() == 6


@pytest.mark.parametrize("which", ("duel", "timers"))
def test_a_wide_row_draws_its_symbol_and_score_larger(qapp, show, which):
    from fogscout.qt_boards import Row, Score, Sign
    page = show(Desk(), which, any_size=True)

    def seen(width):
        page.resize(width, 1389)
        _settle(qapp)
        signs = [w for w in page.findChildren(QWidget) if isinstance(w, (Score, Sign)) and w.isVisibleTo(page)]
        rows = [r for r in page.findChildren(Row) if any(r.isAncestorOf(w) for w in signs)]
        assert all(w.height() <= r.height() for r in rows for w in signs if r.isAncestorOf(w))
        return max(w.width() for w in signs), max(r.height() for r in rows)
    small, large = seen(560), seen(1500)
    assert small[0] == 58 and large[0] == 84
    assert which == "timers" or large[1] <= 140             # as in the draft: the board leaves room for the cards below
    assert seen(560) == small


# ------------------------------------------------------------------ bars and figures
def test_a_bar_is_the_share_of_the_longer_time(clock):
    desk = Desk(timer_slots=["own", "", "", ""], timer_own_s=40)
    assert desk._duel_share(0) == (0.0, "side0")
    _round(desk, clock, 60, 45)
    assert desk._duel_share(0) == (1.0, "side0") and desk._duel_share(1) == (pytest.approx(0.75), "side1")
    assert desk._timer_share(0) == (0.0, "accent")
    desk.timer_start(0)
    clock[0] += 10
    assert desk._timer_share(0) == (pytest.approx(0.75), "accent")


@pytest.mark.parametrize("which", ("duel", "timers"))
@pytest.mark.parametrize("width", (520, 1000, 2300))
def test_nothing_moves_while_a_clock_runs(qapp, show, clock, which, width):
    from fogscout.qt_boards import Figure, KeyButton
    desk = Desk(timer_slots=["bt", "own", "ds", "otr"], timer_own_s=3600)
    page = show(desk, which)
    page.resize(width, 900)
    _settle(qapp)

    def places():
        return [(w.mapTo(page, w.rect().topLeft()), w.size()) for w in page.findChildren(QWidget)
                if w.isVisibleTo(page) and not isinstance(w.parentWidget(), KeyButton)], \
            [w._size for w in page.findChildren(Figure)]
    page.refresh()
    _settle(qapp)
    before = places()
    desk.chase_toggle()
    for n in range(timers.SLOTS):
        desk.timer_start(n)
    for step in (0.3, 9.8, 1.0, 60, 11.1, 599):
        clock[0] += step
        if step == 60:
            desk.chase_toggle()
            desk.chase_swap()
            desk.chase_toggle()
        page.refresh()
        _settle(qapp)
        assert places() == before, step
    desk.chase_reset()
    _round(desk, clock, 60, 45)                                            # the longest a side can say
    page.refresh()
    _settle(qapp)
    assert places() == before


# ------------------------------------------------------------------ it fits
WIDTHS = [*range(560, 3440, 40), 3440]


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("which", ("duel", "timers"))
@pytest.mark.parametrize("code, zoom", [("de", 1.0), ("de", 1.5), ("ru", 1.0), ("ru", 1.5), ("it", 1.0), ("it", 1.5), ("ja", 1.5)])
def test_the_page_fits_at_every_width(qapp, show, clock, which, code, zoom):
    i18n.set_language(code)
    desk = Desk(timer_slots=["unhook", "own", "ds", "own"], timer_own_name="WWWWWWWW", timer_own_s=3600, duel_me="W" * 12,
                duel_them="W" * 12, chase_stop_on_down=True)
    _round(desk, clock, 754.3, 700)
    page = show(desk, which, zoom, any_size=True)
    area = page.findChild(QScrollArea)
    bad = {}
    for window in WIDTHS:
        if window < 560 * zoom:                                      # (the smallest window grows with the text)
            continue
        width = window - round((200 if window >= 1100 * zoom else 62) * zoom)      # the navigation beside it
        page.resize(width, 900)
        assert page.width() == width
        _settle(qapp)
        found = misfits(area.widget())
        if area.widget().width() > area.viewport().width():
            found.append(f"scrolls sideways: {area.widget().width()} > {area.viewport().width()}")
        found += [f"below its card: {type(w).__name__} {w.geometry()}" for w in area.widget().findChildren(QWidget)
                  if w.isVisibleTo(page) and w.parentWidget() is not None and type(w).__module__.endswith("qt_boards")
                  and w.geometry().bottom() > w.parentWidget().height() + 1]
        found += [f"cut in height: {w.text()[:30]!r}" for w in area.widget().findChildren(QWidget)
                  if w.isVisibleTo(page) and getattr(w, "wordWrap", lambda: False)() and w.heightForWidth(w.width()) > w.height() + 1]
        if found:
            bad[window] = found[:4]
    assert bad == {}


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own fonts")
@pytest.mark.parametrize("zoom", (1.0, 1.5))
@pytest.mark.parametrize("code", [c for c, _n in i18n.LANGUAGES if c != "auto"])
def test_the_choice_of_a_timer_shows_its_longest_name(qapp, show, code, zoom):
    """K4, B6: "Защита после снятия с крюка (все выжившие)" was cut, in English and Italian too: all its words are read, on two
    lines where there is no room for one."""
    from fogscout.i18n import _
    i18n.set_language(code)
    desk = Desk(timer_slots=["unhook"] * 4)
    page = show(desk, "timers", zoom)
    page.resize(round(498 * zoom), 800)
    _settle(qapp)
    combo = next(w for kind, w, _x in page.controls.values() if kind == "combo" and w.objectName() == "boardname")
    names = [_(text) for _k, text in timers.choices()]
    for name in names:
        combo.activated.emit(combo.findText(name))
        _settle(qapp)
        assert combo.lines().replace("\n", " ") == name


@pytest.mark.parametrize("dark", (True, False))
def test_the_words_on_a_bar_can_be_read(qapp, dark):
    from fogscout import qt_boards
    was = qt_theme.current_dark()
    qt_theme.set_dark(dark, 1.0)
    try:
        c = qt_theme.colours(dark)
        for name in ("side0", "side1", "accent"):
            back = qt_boards.bar_colour(name)
            assert qt_theme.contrast(c["head"], back) >= 4.5, name
        for side in (0, 1):
            assert qt_theme.contrast(qt_theme.readable(qt_boards.side_colour(side), bg=c["field"]), c["field"]) >= 4.5
            assert qt_theme.contrast(qt_boards.side_colour(side), c["card"]) >= 4.5
    finally:
        qt_theme.set_dark(was, 1.0)


def test_the_cards_stand_by_the_width_of_the_page(qapp, show):
    page = show(Desk(), "duel", any_size=True)
    from fogscout.qt_boards import RowsCard

    def places(width, height):
        page.resize(width, height)
        _settle(qapp)
        return [w.geometry() for w in page.findChildren(RowsCard)]
    narrow = places(560, 900)
    assert len({r.x() for r in narrow}) == 1 and all(a.bottom() < b.y() for a, b in zip(narrow, narrow[1:]))
    board, last, place, auto = places(1500, 1300)
    assert board.width() == last.width() > 1400 and place.y() == auto.y() > last.bottom() and place.right() < auto.x()
    board, last, place, auto = places(3200, 1300)
    assert place.x() == auto.x() > board.right() and place.y() == board.y() and board.width() < 2100


@pytest.mark.parametrize("which", ("duel", "timers"))
@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_in_a_wide_window_no_row_is_a_wall(qapp, show, which, zoom):
    """The full screen: rows were 300 px high there and 1985 px wide, the name at one end and the time at the other."""
    from fogscout import qt_boards
    page = show(Desk(), which, zoom, any_size=True)
    plan = page.findChild(qt_boards.Plan)
    rows = [r for w in plan.main for r in w.findChildren(qt_boards.Row) if r._tall]
    assert rows
    for wide in (1920, 2310, 2560, 2620, 2900, 3240):
        page.resize(round(wide * zoom), round(1400 * zoom))
        _settle(qapp)
        columns = plan.columns(plan.width())
        assert columns == (3 if plan.width() >= 2600 * zoom else 2 if plan.width() >= 1900 * zoom else 1), wide
        if columns == 1:
            continue
        assert max(r.height() for r in rows) <= 170 * zoom and max(r.width() for r in rows) <= 1650 * zoom, wide
        assert min(r.height() for r in rows) >= qt_boards.px(46)
        cards = [w.geometry() for w in plan.main + plan.more]
        assert not any(a.intersects(b) for i, a in enumerate(cards) for b in cards[i + 1:]) and all(plan.rect().contains(g) for g in cards), wide
        if columns == 3:
            assert len({g.x() for g in cards}) == 3 and len({w.geometry().bottom() for w in plan.main}) == 1, wide


@pytest.mark.parametrize("which", ("duel", "timers"))
def test_a_window_of_half_the_screen_still_gives_its_height_to_the_rows(qapp, show, which):
    from fogscout import qt_boards
    page = show(Desk(), which, any_size=True)
    page.resize(1500, 1389)
    _settle(qapp)
    plan = page.findChild(qt_boards.Plan)
    assert plan.columns(plan.width()) == 1 and not any(r._beside for r in plan.findChildren(qt_boards.Row))
