"""FSC-0094: the chapter of the big clip editor – the introduction's layer over that window (qt_tour.EditorTour), the question in
the corner of its picture and the way back to it in the key help. Without the App; the question's rules with it: test_first_start."""
import json
import shutil
import types
import weakref

import pytest
import test_editor
from test_editor import FF, _freed, _pump, _window
from test_tour import _fits

from fogscout import project, tour

clip = test_editor.clip
qapp = test_editor.qapp

pytestmark = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
STATIONS = [s.id for s in tour.EDITOR.stations]


@pytest.fixture
def make(qapp, clip, tmp_path, monkeypatch):
    """Editors as the App opens them, never on the screen (they may be larger than that) unless a test is about shortcuts,
    which only an active window has; all closed at the end."""
    from PySide6.QtCore import Qt
    from fogscout import qt_editor, qt_theme
    monkeypatch.setattr(qt_theme, "_zoom", 1.0)
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    made, hidden = [], [True]

    class Editor(qt_editor.EditorWindow):
        def __init__(self, *args, **kw):
            super().__init__(*args, **kw)
            self.setAttribute(Qt.WA_DontShowOnScreen, hidden[-1])

    monkeypatch.setattr(qt_editor, "EditorWindow", Editor)

    def one(zoom=1.0, dark=True, name="a", active=False, **kw):
        hidden.append(not active)
        qt_theme._zoom, qt_theme._dark = zoom, dark
        path = str(tmp_path / f"{name}.mkv")
        shutil.copy(clip, path)
        kw.setdefault("marks", [3.0])
        w = _window(qapp, path, tmp_path, dark=dark, qss=qt_theme.stylesheet(dark, zoom), **kw)
        assert _pump(qapp, lambda: w._pstate == "bound" and not w._tour_asks)
        w.told = []
        w.tour_told = lambda action, arg: w.told.append((action, arg))
        w.tour_motion = lambda: False                        # still, unless a test is about the movement
        made.append(w)
        return w
    one.made = made
    yield one
    for w in made:
        w._closing_asked = True
        w.close()


@pytest.fixture
def win(make):
    w = make()
    w.activateWindow()
    w.setFocus()
    return w


def _state(w):
    """What a chapter must never touch."""
    from fogscout import qt_clip
    return {"project": project.content_dict(w._state(), w._project_extra()), "past": list(w.history._past), "keys": list(w.history._keys),
            "future": list(w.history._future), "pos": w.pos, "marked": w.timeline.selection, "zoom": w.timeline.scale, "mode": w.mode,
            "page": w.page, "back": w._back, "scrolled": w.insp_area.verticalScrollBar().value(), "dirty": w._pdirty,
            "panels": [b.isChecked() for b in (w.lib_btn, w.insp_btn, w.tl_btn)], "sizes": (w.vsplit.sizes(), w.hsplit.sizes()),
            "saving": len(qt_clip._SAVES)}


def _settled(qapp, w):
    """The card has gone where it goes."""
    from PySide6.QtCore import QVariantAnimation
    _pump(qapp, seconds=0.05)
    assert _pump(qapp, lambda: not w.tour._soon_timer.isActive() and w.tour._anim.state() != QVariantAnimation.Running, 5)


def _walk(qapp, w):
    """Start the chapter and look at each of its stations: (id, the widget it points at)."""
    assert w.tour_start()
    while w._tour_runs():
        _settled(qapp, w)
        s = w.tour.walk.station
        yield s.id, w.tour._spot(s)[0]
        w.tour.go(1)


def _key_events():
    """Every key the help names: (what it does, key, modifiers) – the shortcuts among them as the keyboard sends them."""
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeySequence
    from fogscout import qt_editor
    for _group, rows in qt_editor.SHORTCUTS:
        for _keys, _what, checks in rows:
            for chk in checks:
                if len(chk) == 3:
                    yield chk[-1], Qt.Key(chk[0]), Qt.KeyboardModifier(chk[1])
                else:
                    combo = QKeySequence(chk[0])[0]
                    yield chk[-1], combo.key(), combo.keyboardModifiers()


# ------------------------------------------------------------------ the stations
@pytest.mark.parametrize("size, zoom, dark", (((1024, 640), 1.0, True), ((1024, 640), 1.5, False), ((1708, 1389), 1.0, False),
                                              ((1708, 1389), 1.5, True), ((3440, 1440), 1.0, True), ((3440, 1440), 1.5, True)))
def test_every_station_finds_its_target_and_fits(qapp, make, size, zoom, dark):
    w = make(zoom, dark)
    w.resize(*size)
    _pump(qapp, seconds=0.1)
    before, way = _state(w), []
    want = [w.tl_panel, w.preview, w.transport, w.inspector, w.save_btn]
    for sid, spot in _walk(qapp, w):
        _fits(w, sid)
        hole, way = w.tour.place.hole, way + [spot]
        if sid == "editor.buttons":                          # the five of the playback, start, end and the whole cut
            from PySide6.QtCore import QRect
            assert all(QRect(*hole).contains(QRect(b.mapTo(w, b.rect().topLeft()), b.size()))
                       for b in (w.b_start, w.play_btn, w.watch_btn)), hole
        if sid == "editor.more":
            assert w.page == "more" and w.more_search.isVisible()
    assert way == want and _state(w) == before and w.told[-1] == ("tour", ("done", "editor", STATIONS[-1]))


def test_folded_panels_stay_folded_and_the_way_to_them_is_shown(qapp, make):
    w = make()
    for b in (w.insp_btn, w.tl_btn):
        b.click()
    _pump(qapp, seconds=0.1)
    before = _state(w)
    assert not w.insp_btn.isChecked() and not w.tl_btn.isChecked()
    assert dict(_walk(qapp, w)) == dict(zip(STATIONS, (w.tl_btn, w.preview, w.transport, w.all_btn, w.save_btn)))
    assert _state(w) == before


def test_a_tool_in_use_is_not_put_away(qapp, win):
    win._set_mode("crop")
    _pump(qapp, seconds=0.1)
    before = _state(win)
    assert before["mode"] == "crop" and before["page"] != "more"
    assert dict(_walk(qapp, win))["editor.more"] is win.page_bar
    assert _state(win) == before


def test_the_column_is_put_back_where_it_was(qapp, win):
    win.resize(1024, 640)
    win.set_page("censor")
    _pump(qapp, seconds=0.1)
    bar = win.insp_area.verticalScrollBar()
    assert bar.maximum() > 20
    bar.setValue(20)
    before = _state(win)
    assert before["scrolled"] == 20
    list(_walk(qapp, win))
    assert _state(win) == before


def test_nothing_of_the_chapter_is_kept_with_the_panels(qapp, make):
    """Setting editor_layout: the page the chapter opened is not the one of the next editor."""
    kept = []
    w = make(on_setting=lambda key, value: kept.append((key, json.dumps(value, sort_keys=True))))
    _pump(qapp, lambda: not w._layout_timer.isActive(), 5)
    w.set_page("sound")
    assert _pump(qapp, lambda: bool(kept) and not w._layout_timer.isActive(), 5)
    before = kept[-1]
    w.tour_start()
    w.tour.go(1), w.tour.go(1), w.tour.go(1)
    assert w.page == "more"
    w._layout_changed()
    assert _pump(qapp, lambda: not w._layout_timer.isActive(), 5) and kept[-1] == before
    w.tour.end()
    assert _pump(qapp, lambda: not w._layout_timer.isActive(), 5) and kept[-1] == before and w.page == "sound"


# ------------------------------------------------------------------ keys
def test_no_key_of_the_editor_does_anything_meanwhile(qapp, make, monkeypatch):
    """Every key of the help, sent to where the focus is and to the window itself, at every station."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_editor, qt_timeline
    calls, noted = [], []

    def spy(cls, name):                                       # before the window is made: its shortcuts take the method then
        orig = getattr(cls, name)
        monkeypatch.setattr(cls, name, lambda self, *a, **k: calls.append(name) if noted else orig(self, *a, **k))
    for target in {t for t, _k, _m in _key_events()} | {"toggle_help", "_set_mode"}:
        if target.startswith("tl:"):
            spy(qt_timeline.SequenceTimeline, target[3:])
        elif not target.startswith("mode:") and target != "help":
            spy(qt_editor.EditorWindow, target)
    win = make(active=True)
    win.activateWindow()
    win.setFocus()
    assert _pump(qapp, win.isActiveWindow, 10)
    win.goto(4.0)
    win.split_at_playhead()
    assert _pump(qapp, lambda: not win._pdirty and win._slot.has_file and win._slot.written_seq >= win._slot.latest_seq, 20)
    noted.append(1)
    presses = list(_key_events())
    assert len(presses) > 25
    QTest.keyClick(win, Qt.Key_S)                             # the keys do reach the editor else
    QTest.keyClick(win, Qt.Key_Z, Qt.ControlModifier)
    assert calls == ["split_at_playhead", "undo"], calls
    calls.clear()
    before = _state(win)
    own = (Qt.Key_Escape, Qt.Key_Space, Qt.Key_Left, Qt.Key_Right)       # the card's: its buttons, on and back, the end
    for i in range(len(STATIONS)):
        assert win.tour_start()
        for _n in range(i):
            win.tour.go(1)
        calls.clear()                                         # it stopped the playback itself
        page = win.page
        for what, key, mods in presses:
            if key in own and mods in (Qt.NoModifier, Qt.ShiftModifier):
                continue
            for to in (win.focusWidget(), win):
                QTest.keyClick(to, key, mods)
                assert calls == [] and win._tour_runs() and win.tour.walk.station.id == STATIONS[i], (what, key, mods, to)
                assert win.tour.isAncestorOf(win.focusWidget()) and win.page == page, (what, key)
        win.tour.end()
        assert _state(win) == before, STATIONS[i]
    win.tour_start()
    calls.clear()
    for key in (Qt.Key_Space, Qt.Key_Right):                  # … and the card's own only move the chapter
        QTest.keyClick(win.focusWidget(), key)
    assert win.tour.walk.station.id == STATIONS[2] and calls == []
    QTest.keyClick(win.focusWidget(), Qt.Key_Left)
    assert win.tour.walk.station.id == STATIONS[1] and calls == []
    QTest.keyClick(win.focusWidget(), Qt.Key_Escape)          # only the chapter
    assert not win._tour_runs() and calls == [] and _state(win) == before and win.isVisible()
    QTest.keyClick(win, Qt.Key_S)
    QTest.keyClick(win, Qt.Key_Z, Qt.ControlModifier)
    assert calls == ["split_at_playhead", "undo"]        # all of them work again


def test_a_shortcut_that_was_off_stays_off(qapp, win):
    from PySide6.QtGui import QShortcut
    cuts = win.findChildren(QShortcut)
    cuts[0].setEnabled(False)
    win.tour_start()
    assert not any(s.isEnabled() for s in cuts)
    win.tour.end()
    assert [s.isEnabled() for s in cuts] == [False] + [True] * (len(cuts) - 1)


def test_no_click_wheel_or_drop_reaches_the_editor(qapp, win):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    before = _state(win)
    win.tour_start()
    _settled(qapp, win)
    for w in (win.play_btn, win.preview, win.timeline, win.insp_btn):
        at = w.mapTo(win, w.rect().center())
        if not win.tour.card.geometry().contains(at):
            assert win.childAt(at) is win.tour, w
            QTest.mouseClick(win.childAt(at), Qt.LeftButton, pos=at)
            QTest.mouseClick(win.childAt(at), Qt.RightButton, pos=at)
    QTest.mouseClick(win.tour, Qt.LeftButton, pos=QPoint(3, 3))
    assert win._tour_runs()
    win.tour.end()
    assert _state(win) == before


def test_the_focus_comes_back(qapp, win):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    for w in (win.timeline, win.name_edit, win):
        w.setFocus()
        had = win.focusWidget()
        win.tour_start()
        assert win.focusWidget() is win.tour.next
        QTest.keyClick(win.tour.next, Qt.Key_Escape)
        assert win.focusWidget() is had, w
    win.focusWidget().clearFocus()                            # nobody had it: the keys are the editor's all the same
    win.tour_start()
    win.tour.end()
    assert win.focusWidget() is win


# ------------------------------------------------------------------ what goes on, what goes first
def test_the_playback_is_paused_and_not_begun_again(qapp, win):
    win.toggle_play()
    assert _pump(qapp, lambda: win.playing and win.pos > 0.2, 20)
    win.tour_start()
    assert not win.playing
    at = win.pos
    _pump(qapp, seconds=0.4)
    win.tour.end()
    _pump(qapp, seconds=0.2)
    assert not win.playing and win.pos == at


def test_what_was_changed_before_is_saved_meanwhile(qapp, win):
    win.goto(5.0)
    win.split_at_playhead()
    assert win._save_timer.isActive()
    win.tour_start()
    assert _pump(qapp, lambda: win._slot.has_file and not win._pdirty and win._slot.written_seq >= win._slot.latest_seq, 20)
    with open(win._slot.path, encoding="utf-8") as fh:
        assert len(json.load(fh)["parts"]) == 2
    assert win._tour_runs()


def test_a_question_of_the_project_goes_first(qapp, win):
    buttons = [("ok", "Gut", "")]
    before = _state(win)
    win.tour_start()
    for _i in range(3):
        win.tour.go(1)
    win.notice.show_notice("conflict", "Das Projekt wurde ausserhalb geändert.", buttons)
    now = _state(win)
    now["sizes"] = before["sizes"]                            # the bar takes some height
    assert not win._tour_runs() and win.notice.isVisible() and now == before
    assert not win.tour_start() and not win._tour_runs()      # not over it either
    win.toggle_help()
    assert not win.key_help.tour_btn.isEnabled()
    win.notice.clear("conflict")
    win._tour_tick()
    assert win.key_help.tour_btn.isEnabled() and win.tour_start()


def test_it_leaves_the_full_screen_view(qapp, win):
    win.toggle_fullscreen()
    assert win._fullscreen is not None
    win.tour_start()
    _settled(qapp, win)
    assert win._fullscreen is None and win.tour.place.hole is not None
    _fits(win, STATIONS[0])


@pytest.mark.parametrize("by", ("button", "alt+f4", "question"))
def test_an_editor_closed_in_the_middle_leaves_nothing(qapp, make, by):
    import threading
    from PySide6.QtCore import QTimer, Qt
    from PySide6.QtTest import QTest
    from fogscout import qt_tour
    other = make(name="b")
    before = set(threading.enumerate())
    w = make()
    w.setAttribute(Qt.WA_DeleteOnClose)
    if by == "question":
        w.tour_card = qt_tour.EditorCard(w, w, w._tour_post)
        w.tour_card.ask(tour.EDITOR)
    else:
        w.tour_motion = lambda: True
        w.tour_start()
        w.tour._window_now = lambda: (True, False, True)
        w.tour.go(1)
        w.tour._motion_check()
        assert w.tour.picture.playing()
    if by == "alt+f4":
        QTest.keyClick(w.focusWidget(), Qt.Key_F4, Qt.AltModifier)       # passed on: Windows makes the close of it
        assert w._tour_runs()
    w._closing_asked = True
    layer = w.tour or w.tour_card
    w.close()
    assert w._closed and not w._tour_runs() and layer.isHidden()
    assert not any(t.isActive() for t in layer.findChildren(QTimer))
    if w.tour is not None:
        assert w.told[-1] == ("tour", ("skipped", "editor", STATIONS[1])) and not w.tour.picture.playing()
    ref = weakref.ref(w)
    make.made.remove(w)
    del w, layer
    assert _freed(qapp, ref, before)
    assert other.tour_start() and other.tour.walk.station.id == STATIONS[0]          # the other one is untouched


def test_two_editors_have_a_chapter_each(qapp, make):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    a, b = make(), make(name="b")
    a.tour_start()
    b.goto(4.0)
    QTest.keyClick(b, Qt.Key_S)
    assert len(b.parts) == 2 and len(a.parts) == 1 and a._tour_runs() and not b._tour_runs()
    b.tour_start()
    a.tour.go(1)
    a.tour.end()
    assert b.tour.walk.station.id == STATIONS[0] and b._tour_runs()


# ------------------------------------------------------------------ the question and the key help
def _ask(w, chapter=tour.EDITOR):
    """As when it was just opened, by who is to be asked."""
    asked = []
    w.tour_offer = lambda: asked.append(1) or chapter
    w._tour_asks = True
    w._tour_tick()
    return asked


def test_the_question_takes_nothing_and_each_answer_is_told(qapp, win):
    from PySide6.QtCore import QRect
    before, focus = _state(win), win.focusWidget()
    for answer in ("later", "never", "yes"):
        win.told.clear()
        assert _ask(win) == [1]
        card = win.tour_card
        assert card.isVisible() and win.focusWidget() is focus and _state(win) == before
        preview = QRect(win.preview.mapTo(win, win.preview.rect().topLeft()), win.preview.size())
        assert preview.contains(card.geometry()), "over a control"
        assert "Editor" in card.title.text() and "Hilfe" not in card.text.text()
        getattr(card, answer).click()                         # a click meant for the picture
        assert card.isVisible() and win.told == []
        card._since = 0.0
        getattr(card, answer).click()
        assert card.isHidden() and win.told[0] == ("chapter", ("editor", "show" if answer == "yes" else answer))
        assert win._tour_runs() is (answer == "yes")
        win._tour_tick()
        assert card.isHidden()                                # not again in this window
    win.tour.end()
    assert win.focusWidget() is focus and _state(win) == before


def test_the_question_fits_in_every_language_and_size(qapp, make, monkeypatch):
    from fogscout import i18n
    had = i18n.current()
    try:
        for i, (zoom, size) in enumerate(((1.0, (1024, 640)), (1.5, (1024, 640)), (1.5, (1708, 1389)))):
            w = make(zoom, name=f"a{i}")
            w.resize(*size)
            for code in i18n.CODES:
                i18n.set_language(code)
                w.tour_card = None
                _ask(w)
                card = w.tour_card
                _pump(qapp, seconds=0.05)
                assert w.preview.geometry().width() >= card.width() and w.rect().contains(card.geometry()), (code, size)
                for part in (card.title, card.text, card.yes, card.later, card.never):
                    if not part.isHidden():
                        need = part.heightForWidth(part.width()) if part in (card.title, card.text) else part.minimumSizeHint().height()
                        assert part.height() >= need and card.rect().contains(
                            part.rect().translated(part.mapTo(card, part.rect().topLeft()))), (code, size, part.text())
                card.close_card()
    finally:
        i18n.set_language(had)


def test_when_the_question_is_not_asked_or_goes_again(qapp, win):
    win.notice.show_notice("x", "Frage", [("ok", "Gut", "")])
    assert _ask(win) == []                                    # not above a question – and not later
    win.notice.clear("x")
    win._tour_tick()
    assert win.tour_card is None
    win.tour_start()
    assert _ask(win) == []
    win.tour.end()
    win.tour_offer = lambda: None                             # the App says no
    win._tour_asks = True
    win._tour_tick()
    assert win.tour_card is None

    def busy(on):
        win.tour_busy = lambda: on

    def notice(on):
        win.notice.show_notice("x", "Frage", [("ok", "Gut", "")]) if on else win.notice.clear("x")

    def full(on):
        win.toggle_fullscreen()
    for turn in (busy, notice, full):
        win.told.clear()
        _ask(win)
        assert win.tour_card.isVisible()
        turn(True)
        win._tour_tick()
        assert win.tour_card.isHidden() and win.tour_card.chapter is None and win.told == [], turn
        turn(False)
        win._tour_tick()
        assert win.tour_card.isHidden()
    _ask(win)
    win.tour_stop()                                           # another clip was opened (App._editor_show)
    assert win.tour_card.isHidden() and win.told == []


def test_the_key_help_starts_it_again_and_again(qapp, win):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    for _i in range(3):
        QTest.keyClick(win, Qt.Key_Question, Qt.ShiftModifier)
        assert win.key_help.isVisible() and win.key_help.tour_btn.isEnabled()
        QTest.mouseClick(win.key_help.tour_btn, Qt.LeftButton)
        assert win.key_help.isHidden() and win._tour_runs() and win.tour.walk.station.id == STATIONS[0]
        QTest.keyClick(win.focusWidget(), Qt.Key_Escape)
        assert not win._tour_runs() and win.focusWidget() is win
    assert [a for _t, a in win.told if a[0] == "skipped"] == [("skipped", "editor", STATIONS[0])] * 3
    texts = [b.text() for b in win.topbar.findChildren(type(win.save_btn))]
    assert not any("Einführung" in t for t in texts)          # the bar at the top got no button


def test_an_error_closes_the_chapter_and_nothing_else(qapp, win, monkeypatch):
    before = _state(win)
    win.tour_start()
    monkeypatch.setattr(win, "tour_part", lambda name: 1 / 0)
    win.tour.go(1)
    assert not win._tour_runs() and win.told[-1][1][0] == "broken" and _state(win) == before
    monkeypatch.undo()
    assert win.tour_start()


def test_it_waits_until_the_recording_is_there(qapp, win):
    win.loading = types.SimpleNamespace(finished=False)
    assert not win.tour_may() and not win.tour_start()
    win.loading = None
    assert win.tour_start()
