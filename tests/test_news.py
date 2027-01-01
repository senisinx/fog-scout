"""FSC-0122: "Was ist neu" – the window after an update (qt_news), without the App and in it. The notes: test_whatsnew.py."""
import json
import os
import sys
import types

import pytest

from fogscout import __version__, config, whatsnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = ((560, 480), (700, 1000), (959, 600), (1100, 760), (1280, 720), (1708, 1389), (3440, 1440))
OLD = [("1.64", "Alt", "Ein Satz. " * 30), ("1.63", "Älter", "• eins\n• zwei")] * 8


@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def win(qapp, monkeypatch):
    import shiboken6
    from PySide6.QtCore import Qt
    from fogscout import qt_news, qt_theme, qt_window
    monkeypatch.setattr(qt_theme, "_zoom", qt_theme.current_zoom())
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    monkeypatch.setattr(qt_news, "SETTLE_S", 0.0)
    palette, posted = qapp.palette(), []
    w = qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)))
    w.posted = posted
    w.setAttribute(Qt.WA_DontShowOnScreen)                    # it may be larger than the screen
    w.apply_theme(True, 1.0)
    w.resize(1100, 760)
    w.show()
    _settle(qapp)
    yield w
    w.news.close_news()
    w.hide()
    shiboken6.delete(w)
    qapp.processEvents()
    qapp.setPalette(palette)


def _settle(qapp):
    for _i in range(6):
        qapp.processEvents()


def _release(lang="de"):
    return whatsnew.newest(ROOT, lang, "1.65")


def _open(w, qapp, lang="de"):
    w.news.open(_release(lang), lambda: OLD)
    _settle(qapp)
    w.posted.clear()
    return w.news


def _answers(w):
    return [arg for what, arg in w.posted if what == "news"]


@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_it_fits_every_window_in_every_language(win, qapp, zoom):
    """The card stays in the window, its buttons can be seen, no word is cut off; what does not fit scrolls, only downwards."""
    from PySide6.QtWidgets import QLabel
    win.apply_theme(True, zoom)
    for lang in whatsnew.NAMES:
        n = _open(win, qapp, lang)
        for size in SIZES:
            win.resize(*size)
            _settle(qapp)
            at = (lang, size, zoom)
            assert n.rect() == n.parent().rect() and n.rect().contains(n.card.geometry()), at
            for b in (n.go, n.older):
                spot = b.rect().translated(b.mapTo(n.card, b.rect().topLeft()))
                assert b.isVisible() and n.card.rect().contains(spot) and b.width() >= b.sizeHint().width(), at
            assert n.scroll.widget().width() <= n.scroll.viewport().width(), at
            for label in n.card.findChildren(QLabel):
                if label.isVisible() and label.text():
                    need = label.heightForWidth(label.width()) if label.wordWrap() else label.sizeHint().height()
                    assert label.height() >= need - 1, (*at, label.text())
                    if not label.wordWrap():
                        assert label.width() >= label.sizeHint().width(), (*at, label.text())
        n.close_news()


def test_a_large_window_shows_all_of_it_without_scrolling(win, qapp):
    n = _open(win, qapp)
    for size in ((1708, 1389), (3440, 1440)):
        win.resize(*size)
        _settle(qapp)
        assert n.scroll.verticalScrollBar().maximum() == 0
        tiles = [t for _g, ws in n._grids[:1] for t in ws]
        assert len(tiles) == 4 and tiles[0].y() == tiles[1].y() < tiles[2].y() and tiles[0].width() == tiles[1].width()


def test_the_buttons_say_where_to_go(win, qapp):
    from PySide6.QtWidgets import QPushButton
    for i, tile in enumerate(_release().tiles):
        n = _open(win, qapp)
        go = n.card.findChildren(QPushButton, "newsgo")[i]
        assert go.accessibleName().endswith(tile.title) and go.accessibleDescription() == tile.text
        go.click()
        assert _answers(win) == [tile.place] and n.isHidden() and n.release is None
        go.click()                                            # the second half of a double click
        assert len(_answers(win)) == 1
    n = _open(win, qapp)
    n.go.click()
    assert _answers(win) == [""]


def test_a_click_meant_for_the_page_does_not_answer_it(win, qapp, monkeypatch):
    from fogscout import qt_news
    monkeypatch.setattr(qt_news, "SETTLE_S", 60.0)
    n = _open(win, qapp)
    n.go.click()
    assert _answers(win) == [] and n.isVisible()


def test_earlier_versions_and_back(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    n = _open(win, qapp)
    n.older.click()
    _settle(qapp)
    assert n.title.text() == "Frühere Versionen" and n.older.text() == "Zurück" and win.focusWidget() is n.older
    bar = n.scroll.verticalScrollBar()
    assert bar.maximum() > 0
    QTest.keyClick(n.older, Qt.Key_Down)
    assert 0 < bar.value() < bar.maximum() and win.focusWidget() is n.older
    QTest.keyClick(n.older, Qt.Key_Up)
    assert bar.value() == 0
    QTest.keyClick(n.older, Qt.Key_End)
    assert bar.value() == bar.maximum()
    QTest.keyClick(n.older, Qt.Key_Escape)                    # back first, then away
    _settle(qapp)
    assert n.title.text() == _release().headline and _answers(win) == []
    QTest.keyClick(n.older, Qt.Key_Escape)
    assert _answers(win) == [""] and n.isHidden()


def test_the_keys_stay_in_it(win, qapp):
    """Tab goes round in its buttons and scrolls to them, Enter takes one, nothing below hears a key or the mouse."""
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    win.resize(560, 480)
    n = _open(win, qapp)
    assert win.focusWidget() is n.go
    seen = []
    for _i in range(7):
        QTest.keyClick(win.focusWidget(), Qt.Key_Tab)
        _settle(qapp)
        w = win.focusWidget()
        seen.append(w)
        if n.scroll.isAncestorOf(w):
            assert n.scroll.viewport().rect().contains(w.mapTo(n.scroll.viewport(), w.rect().center()))
    assert len(set(seen)) == 6 and seen[5] is n.go and seen[6] is seen[0]
    QTest.keyClick(n.go, Qt.Key_Backtab)
    page = win.current_key()
    win._go_by_hand(-1)
    assert win.current_key() == page and n.isVisible()
    QTest.keyClick(win.focusWidget(), Qt.Key_Return)
    assert len(_answers(win)) == 1


def test_another_page_or_the_search_is_an_answer(win, qapp):
    for what in (lambda: win.nav_jump(1), win.focus_search, lambda: win.show_setup(True)):
        n = _open(win, qapp)
        what()
        assert n.isHidden() and _answers(win) == [""]
        win.palette.hide()
        win.show_setup(False)
        win.show_page("overview")
        _settle(qapp)


def test_the_focus_goes_back_and_a_new_look_keeps_it_open(win, qapp):
    win.show_page("maps")
    _settle(qapp)
    win.maps.search.setFocus()
    n = _open(win, qapp)
    n.older.click()
    win.apply_theme(False, 1.25)
    _settle(qapp)
    assert n.isVisible() and win.focusWidget() is n.older and n.title.text() == "Frühere Versionen"
    n.close_news()
    assert win.focusWidget() is win.maps.search and _answers(win) == []


def test_the_introduction_does_not_start_over_it(win, qapp):
    from fogscout import tour
    _open(win, qapp)
    assert not win.tour.begin(tour.CHAPTERS[0])


# ------------------------------------------------------------------ in the program
@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def _start(root, seen, note=True, **settings):
    from fogscout.app import App
    if note:
        (root / "news").mkdir(exist_ok=True)
        text = "tiles: calc\n" + "".join(f"## {c}\n### Kopf\n- **Neu** – Satz.\n- Rest.\n" for c in whatsnew.NAMES)
        (root / "news" / f"{__version__}.md").write_text(text, encoding="utf-8")
    values = {"settings_version": config.SETTINGS_VERSION, "welcome_seen": True, "tour_state": "done", **settings}
    if seen is not None:
        values["seen_version"] = seen
    (root / "settings.json").write_text(json.dumps(values), encoding="utf-8")
    app = App(str(root), simulate=str(root / "sim"))
    app.qt.show()
    return app


def _tick(app):
    from PySide6.QtWidgets import QApplication
    QApplication.processEvents()
    app._qt_refresh(force=True)
    QApplication.processEvents()


def test_after_an_update_it_comes_once(app_root):
    app = _start(app_root, "1.0")
    try:
        _tick(app)
        news = app.qt.news
        assert news.release is not None and news.title.text() == "Kopf" and app.settings["seen_version"] == "1.0"
        app._qt_event("news", "")
        news.close_news()
        _tick(app)
        assert news.release is None and app.settings["seen_version"] == __version__
        app._help_open("news")                                # and any time again
        assert news.release is not None
        app._qt_event("help", "tour")
        assert news.release is None and app.qt.tour.running()
    finally:
        app.quit()


@pytest.mark.parametrize("seen, note", ((None, True), (__version__, True), ("99.0", True), ("1.0", False), ("kaputt", True)))
def test_a_first_start_or_nothing_new_shows_nothing(app_root, seen, note):
    app = _start(app_root, seen, note)
    try:
        _tick(app)
        assert app.qt.news.release is None and app.settings["seen_version"] == __version__
    finally:
        app.quit()


def test_it_waits_for_the_game_and_for_what_is_open(app_root, monkeypatch):
    from fogscout import app_tour
    app = _start(app_root, "1.0")
    news = app.qt.news
    try:
        monkeypatch.setattr(app_tour.TourMixin, "_playing", lambda self, now=False: True)
        _tick(app)
        assert news.release is None
        monkeypatch.setattr(app_tour.TourMixin, "_playing", lambda self, now=False: False)
        app.qt.hide()
        _tick(app)
        assert news.release is None                           # in the notification area
        app.qt.show()
        app.settings.set("setup_open", True)
        _tick(app)
        assert news.release is None                           # the setup is not finished
        app.settings.set("setup_open", False)
        _tick(app)
        assert news.release is not None
        monkeypatch.setattr(app_tour.TourMixin, "_playing", lambda self, now=False: True)
        _tick(app)
        assert news.release is None and app.settings["seen_version"] == "1.0"      # not answered: it comes again
        monkeypatch.setattr(app_tour.TourMixin, "_playing", lambda self, now=False: False)
        _tick(app)
        assert news.release is not None
        app._qt_event("news", "")
        news.close_news()
        monkeypatch.setattr(app_tour.TourMixin, "_playing", lambda self, now=False: True)
        app._help_open("news")
        _tick(app)
        assert news.release is not None                       # asked for beside the game: it stays
    finally:
        app.quit()


@pytest.mark.parametrize("front, seen", ((False, False), (True, True)))
def test_a_scan_that_opens_the_maps_page_is_no_answer(app_root, monkeypatch, front, seen):
    """Only the realm was read from the screen: the program opens the list of its maps. Who had the window in front knows it."""
    from fogscout import app_tour
    app = _start(app_root, "1.0")
    news, clock = app.qt.news, [1000.0]
    try:
        monkeypatch.setattr(app_tour, "time", types.SimpleNamespace(monotonic=lambda: clock[0]))
        monkeypatch.setattr(app.qt, "isActiveWindow", lambda: front)
        for _i in range(8):
            _tick(app)
            clock[0] += 0.5
        assert news.release is not None
        app._search_maps("Coldwind")
        for _i in range(3):
            _tick(app)
            assert news.release is None and app.qt.current_key() == "maps"            # nothing lies over the list
        assert app.settings["seen_version"] == (__version__ if seen else "1.0")
        app._news_check()                                     # the next start
        _tick(app)
        assert (news.release is None) == seen
    finally:
        app.quit()


class _Window:
    """What the App needs of its window for "Was ist neu"."""
    def __init__(self):
        self.front, self.shut = False, []
        self.news = types.SimpleNamespace(release="1.65", close_news=self._close, leave=lambda: self.shut.append("leave"))
        self.isActiveWindow = lambda: self.front

    def _close(self, stay=False):
        self.news.release = None
        self.shut.append(stay)


def _told(monkeypatch, steps, came=True):
    """After ``steps`` of (seconds, in front) the program opens a page: (was it put aside, does it still come in this start)."""
    from fogscout import app_tour
    clock = [50.0]
    monkeypatch.setattr(app_tour, "time", types.SimpleNamespace(monotonic=lambda: clock[0]))
    app = app_tour.TourMixin.__new__(type("A", (app_tour.TourMixin,), {"_playing": lambda self, now=False: False}))
    app.qt, app._news_due, app._news_came, app._news_looked, app._news_at = _Window(), True, came, 0.0, clock[0]
    for seconds, front in steps:
        clock[0] += seconds
        app.qt.front = front
        app._news_tick()
    app._news_aside()
    return app.qt.shut == [True], app._news_due


def test_what_counts_as_seen(monkeypatch):
    quarter = lambda n, front: [(0.25, front)] * n            # noqa: E731
    assert _told(monkeypatch, []) == (True, False)
    assert _told(monkeypatch, quarter(40, False)) == (True, False)                     # it lay behind another program
    assert _told(monkeypatch, quarter(8, True)) == (True, False)
    assert _told(monkeypatch, quarter(20, True)) == (False, True)                      # show_page closes it: an answer
    assert _told(monkeypatch, quarter(7, True) + quarter(40, False) + quarter(7, True)) == (False, True)      # twice a look
    assert _told(monkeypatch, [(600.0, True)]) == (True, False)                        # the program stood still meanwhile
    assert _told(monkeypatch, [], came=False) == (False, True)                         # asked for under "Hilfe"


def test_every_place_opens_something(app_root, monkeypatch):
    app = _start(app_root, __version__)
    said = []
    try:
        monkeypatch.setattr(app, "_reveal_rec", lambda *a: said.append("rec"))
        monkeypatch.setattr(app, "_guide_open", lambda key: said.append(key))
        monkeypatch.setattr(app, "_match_guide_open", lambda: said.append("match"))
        for place in whatsnew.PLACES:
            app._qt_event("news", place)
            assert said[-1:] == [place] or app.qt.current_key() == place, place
    finally:
        app.quit()
