"""Quitting while a round runs asks first (user, 31.12.2026) – only the user's own click does, never a restart or the end of Windows'
session. No window: the App's own methods on a stand-in."""
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import askai  # noqa: E402
from fogscout.app import App  # noqa: E402
from fogscout.app_qt import QtShell  # noqa: E402


class Program(QtShell):
    _quit_asked = App._quit_asked

    def __init__(self, hist=True, game=True, window=True):
        self._hist, self.game, self._quitting = {"t": 1.0} if hist else None, object() if game else None, False
        self.qt = MagicMock() if window else None
        self._qt_refresh, self.quit = MagicMock(), MagicMock()


@pytest.fixture(autouse=True)
def _questions():
    yield
    askai.questions_again()


@pytest.mark.parametrize("way", ["window", "tray"])
def test_a_running_round_is_asked_about_and_the_answer_counts(way):
    app = Program()

    def click():
        askai.end_questions()                                     # as the click itself does
        app._qt_event("quit") if way == "window" else App._quit_asked(app)
    click()
    assert not app.quit.called and app.qt.bring_to_front.called and not askai._ending
    title, _text, _again, ok, danger, other = app._qt_question[:6]
    assert title == "Runde läuft noch" and ok == "Trotzdem beenden" and danger and other == "Weiterlaufen lassen"
    click()                                                       # twice is one question
    assert not app._qt_later
    app._qt_answer(False)
    assert not app.quit.called and app._qt_question is None
    click()
    app._qt_answer(True)
    assert app.quit.call_count == 1 and not app._confirmed


def test_the_round_ended_while_the_question_stood_there():
    app = Program()
    app._qt_event("quit")
    app._hist = None
    app._qt_answer(True)
    assert app.quit.call_count == 1 and not app._confirmed


@pytest.mark.parametrize("kw", [{"hist": False}, {"game": False}, {"window": False}])
def test_nothing_is_asked_without_a_round_the_game_or_a_window(kw):
    app = Program(**kw)
    app._qt_event("quit")
    assert app.quit.call_count == 1 and getattr(app, "_qt_question", None) is None


def test_the_end_of_the_windows_session_is_never_held_up():
    app = Program()
    app._qt_event("quit", True)
    assert app.quit.call_count == 1 and getattr(app, "_qt_question", None) is None


@pytest.mark.parametrize("ends", [True, False])
def test_the_window_says_whether_windows_ends_the_session(monkeypatch, ends):
    from fogscout import qt_window
    said, event = [], MagicMock()
    monkeypatch.setattr(qt_window, "QApplication", SimpleNamespace(instance=lambda: SimpleNamespace(isSavingSession=lambda: ends)))
    qt_window.MainWindow.closeEvent(SimpleNamespace(allow_close=False, _post=lambda *a: said.append(a)), event)
    assert said == [("quit", True if ends else None)] and event.ignore.called
