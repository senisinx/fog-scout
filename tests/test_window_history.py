"""FSC-0012: back and forward between the pages of the control window – the history itself (pure) and the window: every
way to a page or section lands in it once, going back brings page and section, buttons, keys, mouse and search do the
same, and nothing of it reaches another window."""
import types

import pytest

from fogscout.qt_common import HISTORY_MAX, PageHistory

A, B, C = ("a", ()), ("b", ("b.1",)), ("b", ("b.2",))


# ------------------------------------------------------------------ the history (pure)
def test_a_new_place_drops_what_lay_ahead_and_the_same_place_counts_once():
    h = PageHistory(A)
    assert h.find(-1) is None and h.find(1) is None
    for p in (B, B, C):
        h.visit(p)
    assert h.places == [A, B, C] and h.top == C
    assert h.go(h.find(-1)) == B and h.go(h.find(-1)) == A and h.find(-1) is None
    assert h.places == [A, B, C]                             # going adds nothing
    h.visit(A)                                               # where it stands: what lies ahead stays
    assert h.go(h.find(1)) == B
    h.visit(("c", ()))
    assert h.places == [A, B, ("c", ())] and h.find(1) is None


def test_the_history_keeps_the_last_fifty_places():
    h = PageHistory(A)
    for n in range(80):
        h.visit(("p", (str(n),)))
    assert HISTORY_MAX == 50 and len(h.places) == 50
    assert h.places[0] == ("p", ("30",)) and h.top == ("p", ("79",))


def test_correcting_a_place_keeps_what_lies_ahead_and_never_doubles():
    h = PageHistory(A)
    h.visit(B)
    h.correct(C)
    assert h.places == [A, C]
    h.visit(A)
    h.go(1)
    h.correct(B)
    assert h.places == [A, B, A] and h.top == B
    h.correct(A)                                             # now like both its neighbours
    assert h.places == [A] and h.top == A


def test_places_that_lead_nowhere_are_passed_over():
    h = PageHistory(A)
    h.visit(B)
    h.visit(C)
    assert h.find(-1, lambda p: p != B) == 0
    assert h.find(-1, lambda p: False) is None


# ------------------------------------------------------------------ the window
@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def _node(key):
    """A page of the model with a notebook in a notebook (like the statistics)."""
    label = lambda k: {"kind": "label", "key": k}                                          # noqa: E731
    inner = lambda k: {"kind": "tabs", "key": k, "children": [label(k + ".0"), label(k + ".1")]}      # noqa: E731
    return {"kind": "box", "key": key, "children": [
        {"kind": "tabs", "key": "nb", "children": [inner("nb0"), inner("nb1")]}]}


@pytest.fixture
def win(qapp):
    import shiboken6
    from fogscout import qt_window
    # a question another test left open in this process is application-modal: it blocks every window's keys and mouse
    # (Linux CI, several test files in one process) – as in test_qt
    while (left := qapp.activeModalWidget()) is not None:
        left.hide()
        assert qapp.activeModalWidget() is not left
    posted = []
    w = qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)), layouts={"stats": _node("stats")})
    w.posted = posted
    w.resize(1100, 760)
    w.show()
    qapp.processEvents()
    yield w
    w.hide()
    shiboken6.delete(w)
    qapp.processEvents()


def _wait(qapp, ms=0):
    from PySide6.QtTest import QTest
    qapp.processEvents()
    if ms:
        QTest.qWait(ms)
    qapp.processEvents()


def _tab(win, page, key):
    _kind, tw, body = win.forms[page].controls[key]
    tw.setCurrentWidget(body)


def _model(win, qapp, outer, inner):
    """The App's state of the statistics: which tab its model has open."""
    tabs = lambda i: {"tabs": ["x", "y"], "index": i}                                      # noqa: E731
    win.show_states("stats", {"nb": tabs(outer), "nb0": tabs(inner), "nb1": tabs(inner)})
    _wait(qapp)


def _buttons(win):
    return win.back_btn.isEnabled(), win.forward_btn.isEnabled()


def test_a_new_window_has_no_history_and_building_adds_none(win, qapp):
    assert win.history.places == [("overview", ())] and _buttons(win) == (False, False)
    win.set_tab_order({"settings": {"st.tab.general": ["st.tab.rec", "st.tab.general"]}})
    win.set_nav_order(["maps", "settings"])
    win.build_all()
    win.host("nothing")
    win.open_tab("overlay", "ov.pos")                       # its page is not on display
    for key in ("settings", "overlay", "stats"):
        win.show_states(key, {})
    _wait(qapp)
    assert win.history.places == [("overview", ())] and _buttons(win) == (False, False)


def test_every_way_to_a_page_lands_in_the_history_once(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    n = lambda: len(win.history.places)                                                    # noqa: E731
    row = win.nav.visualItemRect(win.nav.item(win._nav_row("maps"))).center()
    QTest.mouseClick(win.nav.viewport(), Qt.LeftButton, Qt.NoModifier, row)
    assert win.history.top == ("maps", ()) and n() == 2
    win.nav_jump(win.nav_shown().index("settings"))                                        # Ctrl+<n>
    _wait(qapp)
    assert win.history.top == ("settings", ("st.tab.general",)) and n() == 3
    win.forms["settings"].tab_links["server"].click()                                      # a page below a page
    assert win.history.top == ("server", ()) and n() == 4
    win.show_page("settings")                                                              # what "‹ Einstellungen" does
    _wait(qapp)
    assert win.history.top == ("settings", ("st.tab.general",)) and n() == 5
    names = win.forms["settings"].tab_list
    names.setCurrentRow([i for i in range(names.count()) if not names.item(i).isHidden()][1])                                        # the list on the left
    assert win.history.top == ("settings", ("st.tab.detect",)) and n() == 6
    win.show_page("settings")                                                              # where we are: nothing
    assert n() == 6
    win.status_btn._on_click()                                                             # the state at the foot
    win.nav_foot.log_btn.click()
    assert [p for p, _s in win.history.places[-2:]] == ["overview", "log"] and n() == 8


def test_a_jump_to_a_setting_is_one_place_with_its_tab(win, qapp):
    win.reveal("settings", "st.more.official")                                             # page and tab
    _wait(qapp, 120)
    assert win.history.places == [("overview", ()), ("settings", ("st.tab.data",))]
    win.reveal("settings", "st.more.obs")                                                  # another tab of that page
    _wait(qapp, 120)
    assert win.history.places[1:] == [("settings", ("st.tab.data",)), ("settings", ("st.tab.links",))]
    win.show_page("maps")
    win._found = {"x": ("settings", win.forms["settings"].controls["st.det_wgc"][1], True)}      # a search hit
    win.go_to_found("x")
    _wait(qapp, 250)
    assert win.history.places[3:] == [("maps", ()), ("settings", ("st.tab.detect",))]


def test_an_element_picked_on_the_overlay_page_is_a_place(win, qapp):
    win.show_page("overlay")
    win.open_tab("overlay", "ov.music_f")                                                  # in one go: one place
    _wait(qapp)
    assert win.history.places == [("overview", ()), ("overlay", ("ov.music_f",))]
    win.open_tab("overlay", "ov.sys")
    win.open_tab("overlay", "ov.sys")
    assert win.history.places[2:] == [("overlay", ("ov.sys",))]
    win.go(-1)
    assert win._place() == ("overlay", ("ov.music_f",)) and ("act", ("ov.elements", ("select", "music"))) in win.posted


def test_back_and_forward_bring_page_and_section_and_add_nothing(win, qapp):
    win.show_page("settings")
    _wait(qapp)
    _tab(win, "settings", "st.tab.rec")
    win.show_page("maps")
    _wait(qapp)
    places = list(win.history.places)
    assert len(places) == 4 and _buttons(win) == (True, False)
    for want in reversed(places[:-1]):
        win.go(-1)
        _wait(qapp)
        assert win._place() == want and win.stack.currentWidget() is win._page(want[0])
    assert _buttons(win) == (False, True)
    win.go(-1)                                                                             # nothing there: nothing
    assert win._place() == places[0]
    for want in places[1:]:
        win.go(1)
        _wait(qapp)
        assert win._place() == want
    assert win.history.places == places and _buttons(win) == (True, False)
    win.go(-1)
    win.show_page("log")                                                                   # elsewhere: no way ahead
    assert win.history.places == places[:3] + [("log", ())] and _buttons(win) == (True, False)


def test_a_section_that_is_gone_leads_to_its_page(win, qapp):
    win.show_page("settings")
    _wait(qapp)
    _tab(win, "settings", "st.tab.rec")
    win.show_page("maps")
    _wait(qapp)
    _kind, tw, body = win.forms["settings"].controls["st.tab.rec"]
    tw.setTabVisible(tw.indexOf(body), False)
    win.go(-1)
    _wait(qapp)
    assert win.current_key() == "settings" and tw.currentWidget() is not body
    assert win.history.top == win._place()
    win.history.places[win.history.at] = ("settings", ("st.tab.gone",))                    # one no version has
    win.show_page("maps")
    win.go(-1)
    assert win.current_key() == "settings"


def test_a_place_that_would_change_nothing_is_passed_over_and_greys_the_button(win, qapp):
    win.show_page("settings")
    _wait(qapp)
    _kind, tw, body = win.forms["settings"].controls["st.tab.rec"]
    win.history.places = [("settings", ("st.tab.rec",)), win._place()]
    win.history.at = 1
    win.show_states("settings", {})
    assert _buttons(win) == (True, False)
    tw.setTabVisible(tw.indexOf(body), False)                                              # gone while we are here
    win.show_states("settings", {})
    assert _buttons(win) == (False, False) and not win.can_go(-1)
    win.go(-1)
    assert win.history.at == 1


def test_the_apps_state_after_a_page_opened_belongs_to_that_place(win, qapp):
    """A page built from the model shows the tab the App has open only with its first state."""
    win.show_page("stats")
    _wait(qapp)
    _model(win, qapp, 1, 1)
    assert win.history.places == [("overview", ()), ("stats", ("nb#tab1", "nb1#tab1"))]
    _model(win, qapp, 0, 1)                                                                # later: a tile of the page
    assert win.history.places[2:] == [("stats", ("nb#tab0", "nb0#tab1"))]
    _model(win, qapp, 0, 1)
    assert len(win.history.places) == 3


def test_going_back_to_a_part_of_a_model_page_survives_the_apps_older_state(win, qapp):
    """Page and tab go to the App one after the other: in between it still shows the tab it had."""
    win.show_page("stats")
    _wait(qapp)
    _model(win, qapp, 0, 0)
    _model(win, qapp, 1, 1)
    win.show_page("maps")
    _wait(qapp)
    places = list(win.history.places)
    win.go(-1)
    win.go(-1)
    assert win._place() == places[1]
    assert ("act", ("nb", 0)) in win.posted
    _model(win, qapp, 1, 1)                                                                # not followed yet
    assert win.history.places == places and win.history.at == 1
    _model(win, qapp, 0, 0)
    assert win.history.places == places and win.history.at == 1 and win._goal is None
    assert _buttons(win) == (True, True)


def test_the_assistant_is_no_place_and_leaving_it_is_one_step(win, qapp):
    win.show_page("settings")
    _wait(qapp)
    win.show_setup(True)
    assert _buttons(win) == (False, False) and not win.can_go(-1)
    win.go(-1)
    assert win._setup_on
    win.show_page("maps")                                                                  # over the overview's row
    assert [p for p, _s in win.history.places] == ["overview", "settings", "maps"]
    win.show_setup(True, resume=True)
    win.nav_jump(win.nav_shown().index("maps"))
    assert len(win.history.places) == 3 and win.can_go(-1)
    win.show_setup(True)
    win.show_setup(False, done=True)
    assert win.history.top == ("overview", ()) and len(win.history.places) == 4


def _activate(win):
    """Shortcuts need the active window – another program may hold the foreground on a Windows desktop."""
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    win.activateWindow()
    if not QTest.qWaitForWindowActive(win, 1000):
        QApplication.setActiveWindow(win)


def _trail(win, qapp):
    win.show_page("maps")
    win.show_page("settings")
    _wait(qapp)


def test_the_buttons_go_back_and_forward_folded_too(win, qapp):
    _trail(win, qapp)
    for folded in (False, True, False):
        win.set_nav_collapsed(folded)
        _wait(qapp)
        for b in (win.back_btn, win.forward_btn):
            assert b.isVisible() and win._side.rect().contains(b.mapTo(win._side, b.rect().bottomRight()))
            assert b.toolTip() and b.accessibleName() and not b.icon().isNull()
        win.back_btn.click()
        assert win.current_key() == "maps" and _buttons(win) == (True, True)
        win.forward_btn.click()
        assert win.current_key() == "settings" and _buttons(win) == (True, False)


def test_alt_and_the_arrows_in_the_own_window_only(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    _trail(win, qapp)
    _activate(win)
    _wait(qapp)
    QTest.keyClick(win, Qt.Key_Left, Qt.AltModifier)
    assert win.current_key() == "maps"
    QTest.keyClick(win, Qt.Key_Right, Qt.AltModifier)
    assert win.current_key() == "settings"
    win.open_dialog("dlg", "Dialog", {"kind": "box", "key": "dlg", "children": [{"kind": "entry", "key": "dlg.e"}]})
    dlg = win.dialogs["dlg"]
    _wait(qapp)
    QTest.keyClick(dlg, Qt.Key_Left, Qt.AltModifier)
    QTest.mouseClick(dlg.windowHandle(), Qt.BackButton, Qt.NoModifier, dlg.rect().center())
    assert win.current_key() == "settings"
    win.close_dialog("dlg")


def test_a_field_that_knows_the_combination_keeps_it(win, qapp):
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QLineEdit

    class Field(QLineEdit):
        def event(self, e):
            if e.type() == QEvent.ShortcutOverride and e.modifiers() & Qt.AltModifier:
                e.accept()
                return True
            return super().event(e)
    _trail(win, qapp)
    _activate(win)
    f = Field(win)
    f.show()
    f.setFocus()
    _wait(qapp)
    QTest.keyClick(f, Qt.Key_Left, Qt.AltModifier)
    assert win.current_key() == "settings"
    # a hotkey being recorded: Alt+Left is the combination it waits for
    hk = win.forms["settings"].controls["st.hk.toggle_overlay"][1]
    _tab(win, "settings", "st.tab.hotkeys")
    hk.click()
    _wait(qapp)
    del win.posted[:]
    QTest.keyClick(hk, Qt.Key_Left, Qt.AltModifier)
    assert win._place() == ("settings", ("st.tab.hotkeys",))
    assert [a for a, _arg in win.posted] == ["hk_key"]


def test_the_mouse_side_buttons_work_over_lists_and_not_behind_the_search(win, qapp):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    _trail(win, qapp)
    over_nav = win.nav.viewport().mapTo(win, QPoint(20, 60))                               # a list takes every button
    press = lambda b, at=over_nav: QTest.mouseClick(win.windowHandle(), b, Qt.NoModifier, at)      # noqa: E731
    press(Qt.BackButton)
    assert win.current_key() == "maps"
    press(Qt.ForwardButton)
    assert win.current_key() == "settings"
    win.focus_search()
    _wait(qapp)
    press(Qt.BackButton)
    assert win.current_key() == "settings" and win.palette.isVisible()
    win.palette.close_palette()


def test_the_search_offers_the_way_that_exists(win, qapp, monkeypatch):
    from fogscout import app_palette, overview
    monkeypatch.setattr(overview, "actions", lambda _app: {})
    app = types.SimpleNamespace(qt=win, settings={}, _claude_stats_ready=lambda: False, _palette_there=lambda _a: True)
    offered = lambda: {e.action: e for e in app_palette.PaletteMixin._palette_actions(app)      # noqa: E731
                       if e.action in ("back", "forward")}
    assert offered() == {}
    _trail(win, qapp)
    assert {k: e.title for k, e in offered().items()} == {"back": "Zurück"}
    # _palette_run reads the App's other actions while it builds its table
    app = type("App", (), {"__getattr__": lambda self, name: (lambda *a: None)})()
    app.qt, app._palette_there = win, lambda *_a: True
    app_palette.PaletteMixin._palette_run(app, types.SimpleNamespace(action="back", arg=None), False)
    assert win.current_key() == "maps"
    app_palette.PaletteMixin._palette_run(app, types.SimpleNamespace(action="forward", arg=None), False)
    assert win.current_key() == "settings"
