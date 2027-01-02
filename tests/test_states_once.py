"""FSC-0140: the control window shows states that did not change only once a second while nobody touches it – and on
every tick, as before, after a click, a key, a mouse move, a report of a page, on another page and with other states."""
import time
from types import SimpleNamespace

import pytest


@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def window(qapp, monkeypatch):
    """A window with a clock of the test's own and a settings page that counts how often it is told its states."""
    import shiboken6
    from fogscout import qt_window
    clock = SimpleNamespace(t=1000.0)
    monkeypatch.setattr(qt_window, "time", SimpleNamespace(monotonic=lambda: clock.t, perf_counter=time.perf_counter,
                                                           time=time.time))
    posted = []
    win = qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)))
    form = win._form("settings")
    real, told = form.show_states, []
    form.show_states = lambda states: told.append(dict(states)) or real(states)
    shown = []
    win._states_shown = lambda: shown.append(1)
    win.show_page("settings")
    yield SimpleNamespace(win=win, form=form, told=told, shown=shown, clock=clock, posted=posted, mod=qt_window)
    win.hide()
    shiboken6.delete(win)
    qapp.processEvents()


STATES = {"st.tray": {"text": "Beim Minimieren in den Infobereich", "value": True, "visible": True}}


def _ticks(w, n, states=STATES, step=0.25):
    """``n`` ticks of the App, a quarter of a second apart; how many of them reached the page."""
    before = len(w.told)
    for _ in range(n):
        w.clock.t += step
        w.win.show_states("settings", dict(states))
    return len(w.told) - before


def _quiet(w):
    """Past the time in which every tick still shows, with the states on display."""
    w.clock.t += w.mod.STATES_SETTLE_S
    w.win.show_states("settings", dict(STATES))


def test_unchanged_states_reach_an_untouched_page_once_a_second(window):
    w = window
    assert w.mod.STATES_KEEP_S == 1.0 and w.mod.STATES_SETTLE_S == 2.0
    assert _ticks(w, 4) == 4                        # the page was just opened: every tick, as before
    _quiet(w)
    assert _ticks(w, 12) == 3                       # three seconds: three times, not twelve
    assert len(w.shown) == 4 + 1 + 12               # the window's own part after each of them, shown or not
    assert w.told[-1] == STATES


def test_other_states_are_shown_with_the_tick_that_brings_them(window):
    w = window
    _ticks(w, 1)
    _quiet(w)
    other = {"st.tray": dict(STATES["st.tray"], value=False)}
    assert _ticks(w, 2) == 0
    assert _ticks(w, 1, other) == 1 and w.told[-1] == other
    assert _ticks(w, 7, other) == 7                             # a page may need some ticks to settle: as before
    assert _ticks(w, 8, other) == 2                             # … for STATES_SETTLE_S, then quiet again
    assert _ticks(w, 1) == 1 and w.told[-1] == STATES            # and back
    w.clock.t += w.mod.STATES_SETTLE_S
    more = dict(STATES, **{"st.dark.label": {"text": "Darstellung", "visible": True}})
    assert _ticks(w, 1, more) == 1                              # one key more
    w.clock.t += w.mod.STATES_SETTLE_S
    assert _ticks(w, 1) == 1                                    # one key less


def test_after_a_touch_every_tick_shows_again(window):
    from PySide6.QtCore import QEvent, QObject, QPointF, Qt
    from PySide6.QtGui import QKeyEvent, QMouseEvent
    w = window
    handle = w.win._mouse_of = QObject()
    events = [QMouseEvent(QEvent.MouseMove, QPointF(5, 5), QPointF(5, 5), Qt.NoButton, Qt.NoButton, Qt.NoModifier),
              QMouseEvent(QEvent.MouseButtonRelease, QPointF(5, 5), QPointF(5, 5), Qt.LeftButton, Qt.NoButton, Qt.NoModifier),
              QKeyEvent(QEvent.KeyPress, Qt.Key_A, Qt.NoModifier), QEvent(QEvent.Wheel), QEvent(QEvent.Resize)]
    for e in events:
        _ticks(w, 1)
        _quiet(w)
        assert _ticks(w, 2) == 0
        assert w.win.eventFilter(handle, e) is False               # the event itself goes on
        assert _ticks(w, 7) == 7, e.type()                         # for STATES_SETTLE_S: as before
        assert _ticks(w, 8) == 2                                   # then quiet again
    _quiet(w)
    for e in (QEvent(QEvent.Timer), QEvent(QEvent.UpdateRequest), QEvent(QEvent.Paint)):
        w.win.eventFilter(handle, e)                               # what comes without anybody
    w.win.eventFilter(QObject(), events[0])                        # and what is not this window's
    assert _ticks(w, 3) == 0


def test_what_a_page_reports_counts_as_a_touch(window):
    w = window
    _ticks(w, 1)
    _quiet(w)
    assert _ticks(w, 2) == 0
    w.win._post("st.tray", True)                                   # a switch of the page
    assert w.posted[-1] == ("st.tray", True)
    assert _ticks(w, 7) == 7


def test_another_page_and_a_page_built_anew_are_shown_at_once(window):
    w = window
    _ticks(w, 1)
    _quiet(w)
    assert _ticks(w, 2) == 0
    w.win.show_states("overlay", {})                               # the App went to another page and came back
    assert _ticks(w, 7) == 7
    _quiet(w)
    assert _ticks(w, 2) == 0
    form, states, at = w.win._states_seen["settings"]
    w.win._states_seen["settings"] = (object(), states, at)        # the page was built anew (language, scope)
    assert _ticks(w, 1) == 1


def test_a_page_that_failed_is_told_again_with_the_next_tick(window):
    w = window
    _ticks(w, 1)
    _quiet(w)
    real = w.form.show_states
    other = {"st.tray": dict(STATES["st.tray"], value=False)}

    def fails(states):
        raise RuntimeError("no")
    w.form.show_states = fails
    w.clock.t += 0.25
    with pytest.raises(RuntimeError):
        w.win.show_states("settings", other)
    w.form.show_states = real
    w.clock.t += w.mod.STATES_SETTLE_S                          # even when nothing else asks for it
    assert _ticks(w, 1, other) == 1 and w.told[-1] == other


def test_the_clock_going_back_shows_at_once(window):
    w = window
    _ticks(w, 1)
    _quiet(w)
    w.win.touched = w.clock.t - 10
    w.win._states_seen["settings"] = w.win._states_seen["settings"][:2] + (w.clock.t + 50,)
    assert _ticks(w, 1) == 1
