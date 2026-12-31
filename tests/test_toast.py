"""FSC-0121: the program's own notes bottom right (toast) – a sign and a colour say what a note is about, every language fits,
and the detection is told where it is, its shadow included."""
from __future__ import annotations

import ast
import os
from pathlib import Path

import pytest

pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt                                   # noqa: E402
from PySide6.QtGui import QGuiApplication                       # noqa: E402

from fogscout import i18n, qt_icons, qt_theme, toast            # noqa: E402

SOURCES = Path(toast.__file__).parent
LONG = "Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen auf dem Bildschirm."


class Loop:
    """The timers of mainloop.MainLoop, never due."""
    def __init__(self):
        self.jobs = []

    def after(self, ms, call):
        self.jobs.append((ms, call))
        return len(self.jobs)

    def after_cancel(self, job):
        self.jobs[job - 1] = None


@pytest.fixture
def note():
    from fogscout.qt_app import application
    application()
    before = qt_theme.current_dark(), qt_theme.current_zoom()
    t = toast.Toast(Loop())
    t.rects = []
    t.on_rect = t.rects.append
    yield t
    t.close()
    qt_theme.set_dark(*before)


def said_titles():
    """The titles the program gives its notes, as they stand in the source."""
    found = set()
    for path in SOURCES.glob("app*.py"):
        for call in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Attribute) and call.args):
                continue
            name, of = call.func.attr, ast.unparse(call.func.value)
            if name in ("_notify", "_note", "_clip_toast") or name == "show" and of.endswith("toast"):
                found |= {n.args[0].value for n in ast.walk(call.args[0]) if isinstance(n, ast.Call)
                          and ast.unparse(n.func) == "_" and isinstance(n.args[0], ast.Constant)}
    return found


def test_every_note_has_its_own_sign_and_no_kind_is_left_over():
    said = said_titles() | {"Sitzung beendet"}                  # overview.session_text says that one
    assert len(said) > 15 and said == set(toast.KINDS)
    for state, sign in toast.KINDS.values():
        assert state in qt_theme.STATE_KINDS and sign in qt_icons.GLYPHS


@pytest.mark.parametrize("code", i18n.CODES)
def test_a_title_says_its_kind_in_every_language(code):
    i18n.set_language(code)
    words = [i18n._(title) for title in toast.KINDS]
    assert len(set(words)) == len(words)                        # else one would wear the other's colour
    assert [toast.kind_of(w) for w in words] == list(toast.KINDS.values())
    assert toast.kind_of("etwas anderes") == ("info", "bell")


@pytest.mark.parametrize("zoom", [min(qt_theme.ZOOMS), 1.0, max(qt_theme.ZOOMS)])
@pytest.mark.parametrize("code", i18n.CODES)
def test_the_words_of_every_note_fit(note, code, zoom):
    i18n.set_language(code)
    qt_theme.set_dark(True, zoom)
    for title in toast.KINDS:
        for text in ("", i18n._(LONG, keys="Strg+Alt+M")):
            note.show(i18n._(title), text)
            w = note.win
            for lbl in (w.head, w.line):
                if lbl.isHidden():
                    continue
                assert lbl.height() >= lbl.heightForWidth(lbl.width()), (code, zoom, title)
                word = max(lbl.text().split() or [""], key=lbl.fontMetrics().horizontalAdvance)
                assert code in ("zh", "ja") or lbl.fontMetrics().horizontalAdvance(word) <= lbl.contentsRect().width(), word
                assert w._card().contains(lbl.geometry()) and lbl.geometry().bottom() < w._foot().top()
            assert w.line.isHidden() == (not text)


def test_a_note_never_takes_the_focus_and_shows_no_markup(note):
    note.show("Updates", "<b>fett</b>")
    w = note.win
    assert w.windowFlags() & Qt.WindowDoesNotAcceptFocus and w.testAttribute(Qt.WA_ShowWithoutActivating)
    assert w.head.textFormat() == w.line.textFormat() == Qt.PlainText and "<b>" in w.line.text()


def test_it_stands_in_the_corner_and_grows_upwards(note):
    area = QGuiApplication.primaryScreen().availableGeometry()
    note.show("Updates", "Lade Update … 35 %")
    w = note.win
    low = w.height()
    assert (w.geometry().right(), w.geometry().bottom()) == (area.right(), area.bottom())
    assert len(note.rects) == 1
    note.say("Updates", "Ein langer Satz, der sicher mehr als eine einzige Zeile in diesem kleinen Fenster braucht. " * 2)
    high = w.height()
    assert high > low and w.geometry().bottom() == area.bottom() and len(note.rects) == 2
    x, y, width, height = note.rects[-1]
    ratio = w.devicePixelRatioF()
    assert x <= w.x() * ratio and y <= w.y() * ratio and width >= w.width() * ratio and height >= w.height() * ratio
    note.say("Updates", "kurz")                                 # it does not jump up and down with every line
    assert w.height() == high and len(note.rects) == 2
    note.say("YouTube", "eine andere")
    assert w.line.text() == "kurz"
    note.close()
    assert note.rects[-1] is None and not note.shown


def test_a_note_stands_above_the_button_of_the_lobby(note):
    """Over "READY" a click only closed the note, and the lobby could not be read."""
    from types import SimpleNamespace

    from fogscout.app_lobby import LobbyInfo
    from fogscout.lobby import BUTTON_ZONE, _right_box
    screen = QGuiApplication.primaryScreen()
    full, ratio = screen.geometry(), screen.devicePixelRatio()
    W, H = round(full.width() * ratio), round(full.height() * ratio)
    app = SimpleNamespace(game=SimpleNamespace(left=0, top=0, width=W, height=H, minimized=False))
    note.clear_of = lambda: LobbyInfo._note_clear_of(app)
    for zoom in (1.0, max(qt_theme.ZOOMS)):
        qt_theme.set_dark(True, zoom)
        note.show("Lobby startet gleich", "Noch 10 s")
        for text in ("Noch 10 s", LONG, LONG * 2):
            note.say("Lobby startet gleich", text)
            x, y, w, h = note.rects[-1]                                 # what is blacked out for the detection
            bx, by, bw, bh = _right_box(BUTTON_ZONE, W, H)
            assert y + h <= by and x + w > bx, (zoom, text)
            assert note.win.y() >= screen.availableGeometry().top()
    low = screen.availableGeometry().bottom()
    for game in (None, SimpleNamespace(left=0, top=0, width=W, height=H, minimized=True),
                 SimpleNamespace(left=W, top=0, width=W, height=H, minimized=False)):       # closed, minimised, on the other screen
        app.game = game
        note.show("Clip gespeichert ✓", "a")
        assert note.win.geometry().bottom() == low


def test_the_line_at_the_foot_is_the_time_that_is_left(note, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(toast.time, "monotonic", lambda: now[0])
    note.show("Updates", "a", 8)
    w = note.win
    assert w.left() == 1.0 and note.loop.jobs[-1][0] == 8000
    now[0] += 6
    assert w.left() == pytest.approx(.25)
    note.say("Updates", "b", 10)                                # another line stays its own time
    assert w.left() == 1.0
    now[0] += 60
    assert w.left() == 0.0
    w.grab()                                                    # and it is drawn to its end


@pytest.mark.parametrize("dark", [True, False])
def test_the_colour_of_a_note_is_what_it_means(note, dark):
    qt_theme.set_dark(dark, 1.0)
    colours = qt_theme.colours(dark)

    def foot(title, **more):
        note.show(title, "a", **more)
        w, spot = note.win, note.win._foot().center().toPoint()
        ratio = w.grab().devicePixelRatio()
        return w.grab().toImage().pixelColor(int(spot.x() * ratio), int(spot.y() * ratio)).name()
    assert foot("Lobby gefunden") == colours["ok"]
    assert foot("Lobby startet gleich") == colours["warn"]
    assert foot("Runde nicht aufgenommen") == colours["err"]
    assert foot("Updates") == colours["info"]
    assert foot("Updates", kind="err") == colours["err"]        # an update that stopped
