"""FSC-0094: the introduction over the window – its data and rules (tour), the layer (qt_tour) in a real window without the
App, and all of it in the program. The words of the trial chapter are the only ones there are until it gets its stations."""
import ast
import importlib
import os
import random
import sys
import types

import pytest

from fogscout import app_tour, config, tour

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZES = ((560, 480), (700, 1000), (959, 600), (960, 600), (1100, 760), (1366, 768), (1708, 1389), (1920, 1080), (3440, 1440))


def _apart(a, b):
    return a[0] + a[2] <= b[0] or b[0] + b[2] <= a[0] or a[1] + a[3] <= b[1] or b[1] + b[3] <= a[1]


# ------------------------------------------------------------------ data and rules (pure)
def test_the_stations_have_ids_of_their_own_and_nothing_is_offered_yet():
    chapters = tour.CHAPTERS + (tour.TRIAL,)
    ids = [s.id for c in chapters for s in c.stations]
    assert len(ids) == len(set(ids)) and len({c.id for c in chapters}) == len(chapters)
    for c in chapters:
        for s in c.stations:
            assert s.title and s.text and all(kind in tour.TARGET_KINDS and name for kind, name in s.targets), s.id
    assert tour.TRIAL not in tour.CHAPTERS and tour.chapter("trial") is None        # only a test can start it


def test_the_way_through_a_chapter():
    w = tour.Walk(tour.TRIAL)
    assert w.first and not w.last and w.total == 3 and not w.go(-1)
    assert w.go(1) and w.go(1) and w.last and not w.go(1) and w.station.id == "trial.stats"
    assert tour.Walk(tour.TRIAL, "trial.elements").index == 1
    assert tour.Walk(tour.TRIAL, "gone.with.another.version").index == 0


def test_what_is_remembered_and_what_is_not_known_is_passed_over():
    at = tour.changes(tour.INTRO, "at", "intro.maps")
    assert at == {"tour_state": "running", "tour_at": "intro.maps"}
    assert tour.changes(tour.INTRO, "done") == {"tour_state": "done", "tour_at": ""}
    assert tour.changes(tour.INTRO, "skipped") == {"tour_state": "skipped", "tour_at": ""}
    assert tour.changes(tour.INTRO, "broken") == {} == tour.changes("maps", "at", "maps.search") == tour.changes("maps", "broken")
    assert tour.changes("maps", "skipped", old_seen=["later"]) == {"tour_seen": ["later", "maps"]}
    assert tour.changes("maps", "done", old_seen=["maps"]) == {}
    assert tour.state("half") == "new" == tour.state(None) and tour.state("offer") == "offer"
    assert tour.seen(["trial", 3, "later"], (tour.TRIAL,)) == ["trial"] and tour.seen("trial", (tour.TRIAL,)) == []


def test_a_chapter_is_offered_once_and_never_beside_the_game():
    maps = tour.Chapter("maps", "Maps", tour.TRIAL.stations[:1], page="maps")
    s = {"tour_state": "done", "tour_seen": [], "tour_ask": True}
    ask = lambda page="maps", busy=False, asked=False, **kw: tour.offer(page, dict(s, **kw), busy, asked, (maps,))      # noqa: E731
    assert ask() is maps and ask(tour_state="skipped") is maps
    assert ask("stats") is None and ask(busy=True) is None and ask(asked=True) is None
    assert ask(tour_ask=False) is None and ask(tour_seen=["maps"]) is None
    assert ask(tour_state="new") is None and ask(tour_state="running") is None and ask(tour_state="offer") is None


def _need(least, wanted, pic=140):
    """A card whose words need less height the wider it is."""
    return lambda w, with_pic, _docked: (least, round(wanted * 380 / w) + 60 + (pic if with_pic else 0))


def test_the_card_never_covers_its_target_and_stays_in_the_window():
    rnd = random.Random(94)
    for _i in range(6000):
        zoom = rnd.choice((.9, 1.0, 1.25, 1.5))
        w, h = rnd.randint(560, 3440), rnd.randint(480, 1440)
        if zoom > 1:
            w, h = max(w, round(560 * zoom)), max(h, round(480 * zoom))
        x, y = rnd.randint(-4, w - 10), rnd.randint(-4, h - 10)
        t = (x, y, rnd.randint(8, w), rnd.randint(8, h))
        p = tour.arrange((w, h), t, _need(round(150 * zoom), round(rnd.randint(90, 420) * zoom)), zoom, w < 960)
        what = (w, h, zoom, t, p)
        cx, cy, cw, ch = p.card
        assert cx >= 0 and cy >= 0 and cx + cw <= w and cy + ch <= h and ch >= min(150 * zoom, h - 40) - 1, what
        assert p.hole is not None and _apart(p.card, p.hole) and p.hole[2] > 0 and p.hole[3] > 0, what
        pad = round(tour.PAD * zoom)
        assert p.hole[0] >= t[0] - pad and p.hole[1] >= t[1] - pad, what                    # only ever a part of the target
        assert p.hole[0] + p.hole[2] <= t[0] + t[2] + pad and p.hole[1] + p.hole[3] <= t[1] + t[3] + pad, what


def test_without_a_target_the_card_stands_in_the_middle_and_the_picture_goes_first():
    for size in SIZES:
        p = tour.arrange(size, None, _need(150, 200), 1.0, size[0] < 960)
        assert p.hole is None and abs(2 * p.card[0] + p.card[2] - size[0]) <= 1 and abs(2 * p.card[1] + p.card[3] - size[1]) <= 1
        assert p.picture
    low = tour.arrange((1000, 420), None, _need(150, 300), 1.0)
    assert not low.picture and low.card[3] == 360                                           # all of its words
    lower = tour.arrange((1000, 300), None, _need(150, 300), 1.0)
    assert not lower.picture and lower.card[3] == 270                                       # … which scroll here


def test_the_whole_target_goes_before_the_picture():
    wide_and_low = (300, 330, 640, 200)
    p = tour.arrange((960, 600), wide_and_low, _need(150, 150), 1.0)
    assert p.hole[3] == 200 + 2 * tour.PAD and not p.picture                                # above it, without the picture


# ------------------------------------------------------------------ settings
def test_the_settings_of_the_introduction_and_what_a_reset_and_a_backup_do(tmp_path):
    import json
    assert [config.DEFAULTS[k] for k in ("tour_state", "tour_at", "tour_seen", "tour_ask", "ui_motion")] == ["new", "", [], True, "auto"]
    now = dict(config.DEFAULTS, tour_state="done", tour_seen=["maps"], tour_ask=False, tour_at="x", ui_motion="off", welcome_seen=True)
    out = tmp_path / "backup.json"
    config.export_settings(now, str(out))
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["tour_state"] == "done" and saved["ui_motion"] == "off" and "tour_at" not in saved
    kept = config.reset_data(now)
    assert (kept["tour_state"], kept["tour_seen"], kept["tour_ask"]) == ("done", ["maps"], False)
    assert kept["ui_motion"] == "auto"                       # an ordinary choice: back to the default
    for k in ("tour_state", "tour_at", "tour_seen", "tour_ask", "ui_motion"):
        saved.pop(k, None)                                   # a backup from before the introduction
    out.write_text(json.dumps(saved), encoding="utf-8")
    back = config.read_backup(str(out), now)
    assert (back["tour_state"], back["tour_seen"], back["tour_ask"], back["tour_at"]) == ("done", ["maps"], False, "x")
    assert config.read_backup(str(out), dict(config.DEFAULTS))["tour_state"] == "new"


def test_odd_stored_values_read_as_the_defaults(tmp_path):
    import json
    f = tmp_path / "settings.json"
    f.write_text(json.dumps({"tour_state": 3, "tour_at": [], "tour_seen": "x", "tour_ask": "no", "ui_motion": None}), encoding="utf-8")
    s = config.Settings(str(f))
    assert [s.get(k) for k in ("tour_state", "tour_at", "tour_seen", "tour_ask", "ui_motion")] == ["new", "", [], True, "auto"]
    many = [f"c{i}" for i in range(20)]
    f.write_text(json.dumps({"tour_seen": many}), encoding="utf-8")
    assert config.Settings(str(f)).get("tour_seen") == many
    assert config.TOUR_KEPT == tour.SEEN_KEPT


def test_less_movement_is_the_users_word_and_else_what_windows_says(monkeypatch):
    for windows in (True, False):
        monkeypatch.setattr(app_tour, "windows_animates", lambda windows=windows: windows)
        assert app_tour.motion_on("on") and not app_tour.motion_on("off")
        assert app_tour.motion_on("auto") is windows and app_tour.motion_on("nonsense") is windows
    monkeypatch.undo()
    assert app_tour.windows_animates() in (True, False)      # Windows' own value is read without an error


# ------------------------------------------------------------------ the layer in a window, without the App
@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def _node():
    """The statistics as the model describes them: a notebook, the tiles on its second page."""
    label = lambda k: {"kind": "label", "key": k}                                          # noqa: E731
    return {"kind": "box", "key": "stats", "children": [{"kind": "tabs", "key": "nb", "children": [
        label("first"), {"kind": "box", "key": "second", "children": [label("dash"), label("empty")]}]}]}


@pytest.fixture
def win(qapp, monkeypatch):
    """The window, never on the screen (it may be larger than that); ``win.seen`` = what the layer hears about it."""
    import shiboken6
    from PySide6.QtCore import Qt
    from fogscout import qt_theme, qt_window
    while (left := qapp.activeModalWidget()) is not None:    # a question another test left open
        left.hide()
    monkeypatch.setattr(qt_theme, "_zoom", qt_theme.current_zoom())
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    monkeypatch.setattr(qt_theme, "_oled", False)
    palette = qapp.palette()
    posted = []
    w = qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)), layouts={"stats": _node()})
    w.setAttribute(Qt.WA_DontShowOnScreen)
    w.posted, w.seen = posted, types.SimpleNamespace(active=True, minimised=False, exposed=True, motion=False)
    w.tour._window_now = lambda: (w.seen.active, w.seen.minimised, w.seen.exposed)
    w.tour.motion = lambda: w.seen.motion                    # still, unless a test is about the movement
    w.tour.model_key = {"stats_dash": "dash", "stats_empty": "empty"}.get
    w.apply_theme(True, 1.0)
    w.resize(1708, 1389)
    w.show()
    _settle(qapp)
    _state(w)
    yield w
    w.tour.end()
    w.hide()
    shiboken6.delete(w)
    qapp.processEvents()
    qapp.setPalette(palette)


def _state(w, dash=True):
    """What the App pushes: the elements of the overlay, words in the labels of the statistics."""
    order = ["map", "info", "hud", "today", "media", "inputs", "loadouts", "charts"]
    w._form("overlay").show_states({"ov.elements": {"visible": True, "data": {"order": order, "rows": {}, "sel": "map"}}})
    form = w._form("stats")
    form.controls["dash"][1].setText("Runden " * 30)
    form.controls["dash"][1].setVisible(dash)
    form.controls["empty"][1].setVisible(not dash)


def _settle(qapp, n=6):
    for _i in range(n):
        qapp.processEvents()


def _until(qapp, what, ms=8000):
    from PySide6.QtTest import QTest
    for _i in range(ms // 10):
        if what():
            return True
        QTest.qWait(10)
    return False


def _reported(w):
    return [arg for a, arg in w.posted if a == "tour"]


def _fits(w, station):
    t = w.tour
    card = t.card.geometry()
    assert t.place is not None and (card.x(), card.y(), card.width(), card.height()) == t.place.card, station
    assert t.rect().contains(card), (station, card)
    assert t.place.hole is not None and _apart(t.place.card, t.place.hole), (station, t.place)
    parts = [p for p in (t.picture, t.title, t.scroll, t.dots, t.back, t.next, t.skip) if not p.isHidden()]
    for i, p in enumerate(parts):
        assert t.card.rect().contains(p.geometry()), (station, p.objectName(), p.geometry(), card)
        assert not any(p.geometry().intersects(o.geometry()) for o in parts[i + 1:]), (station, p, t.place)
    for b in (t.back, t.next, t.skip):
        assert b.isHidden() or (b.width() >= b.minimumSizeHint().width() and b.height() >= b.minimumSizeHint().height()), station
    assert not t.next.isHidden() and t.title.height() >= t.title.heightForWidth(t.title.width())
    whole = t.scroll.viewport().height() >= t.text.heightForWidth(t.scroll.viewport().width())
    assert whole or not t.place.picture, (station, "the picture stays although the words scroll")


@pytest.mark.parametrize("zoom", (1.0, 1.5))
def test_every_station_finds_its_target_and_fits_in_every_size(win, qapp, zoom):
    win.apply_theme(True, zoom)
    for w, h in SIZES:
        if w < 560 * zoom or h < 480 * zoom:
            continue
        win.resize(w, h)
        _settle(qapp)
        for chapter in tour.CHAPTERS + (tour.TRIAL,):
            assert win.tour.begin(chapter)
            for s in chapter.stations:
                _settle(qapp)
                assert win.tour.walk.station is s and (not s.page or win.current_key() == s.page)
                assert not s.targets or win.tour._spot(s) is not None, (s.id, w, h)
                if s.targets:
                    _fits(win, (s.id, w, h, zoom))
                win.tour.go(1)
            assert not win.tour.running() and win.tour.isHidden()


def test_the_layer_follows_size_text_size_theme_and_scrolling(win, qapp):
    t = win.tour
    assert t.begin(tour.TRIAL, "trial.elements")
    _settle(qapp)
    for change in (lambda: win.resize(1100, 760), lambda: win.resize(700, 600), lambda: win.apply_theme(False, 1.0),
                   lambda: win.apply_theme(True, 1.5), lambda: win.resize(1708, 1389), lambda: win.apply_theme(True, 1.0)):
        change()
        _settle(qapp)
        _fits(win, "after a change")
        spot, rect = t._spot(t.walk.station)
        shown = t._shown(spot, rect())
        hole = t.place.hole                                   # around the target as it stands now
        assert hole[0] >= shown[0] - 12 and hole[1] >= shown[1] - 12 and _apart(t.place.card, hole)
    before = t.place
    bar = next(b for b in (p.verticalScrollBar() for p in t._watched if hasattr(p, "verticalScrollBar")))
    win.resize(1100, 520)
    _settle(qapp)
    t._scrolls = 99                                           # not scrolled back by the tour
    was = t._shown(*[f() if callable(f) else f for f in t._spot(t.walk.station)])
    bar.setValue(max(0, bar.value() - 60) if bar.value() else 60)
    _settle(qapp)
    now = t._shown(*[f() if callable(f) else f for f in t._spot(t.walk.station)])
    assert now != was and t.place != before and _apart(t.place.card, t.place.hole)


def test_another_text_size_measures_the_card_at_once(win, qapp):
    assert win.tour.begin(tour.TRIAL)
    _settle(qapp)
    for zoom in (1.5, 1.0):
        win.apply_theme(True, zoom)                           # nothing processed yet
        assert win.tour.card.width() == round(tour.CARD_W * zoom) == win.tour.place.card[2]


def test_the_colours_are_the_themes_own(win, qapp):
    from fogscout import qt_theme
    t = win.tour
    assert t.begin(tour.TRIAL)
    looks = set()
    for dark, oled in ((True, False), (False, False), (True, True)):
        qt_theme._oled = oled
        win.apply_theme(dark, 1.0)
        _settle(qapp)
        t.picture.play(False)
        c = qt_theme.colours(dark)
        img = t.card.grab().toImage()
        z = img.devicePixelRatio()
        assert img.pixelColor(round(10 * z), round(t.card.height() / 2 * z)).name() == c["card"].lower()
        pic = t.picture.grab().toImage()
        assert pic.pixelColor(round(14 * z), round(t.picture.height() / 2 * z)).name() in (c["field"].lower(), c["bg"].lower())
        looks.add(pic.pixelColor(round(14 * z), round(t.picture.height() / 2 * z)).name())
    assert len(looks) == 3


def test_every_picture_can_be_drawn_and_every_station_has_one_of_them(win):
    from fogscout import qt_tour
    pic = win.tour.picture
    pic.resize(340, 136)
    for s in (s for c in tour.CHAPTERS + (tour.TRIAL,) for s in c.stations if s.picture):
        assert s.picture in qt_tour.SCENES, s.id
    for name in qt_tour.SCENES:
        pic.show_scene(name)
        frames = []
        for frame in (0.0, .3, .5, .7, 1.0):
            pic.frame = frame
            frames.append(bytes(pic.grab().toImage().constBits()))
        assert pic.name == name and len(set(frames)) >= 3, name      # drawn without an error, and it moves
    pic.show_scene("no such picture")
    assert pic.name == "" and not pic.playing()


# ---- a target that is not there, an error
def test_a_missing_target_puts_the_card_in_the_middle_and_says_so_once(win, qapp, caplog):
    _state(win, dash=False)
    win.forms["stats"].controls["empty"][1].setVisible(False)
    t = win.tour
    t._miss_timer.setInterval(0)
    assert t.begin(tour.TRIAL, "trial.stats")
    lines = lambda: [r for r in caplog.records if "trial.stats" in r.getMessage()]           # noqa: E731
    assert _until(qapp, lines)
    for _i in range(3):
        win.resize(win.width() - 40, win.height())
        _settle(qapp)
    p = t.place
    assert p.hole is None and abs(2 * p.card[0] + p.card[2] - t.width()) <= 1 and len(lines()) == 1
    t.go(-1)
    _settle(qapp)
    assert t.place.hole is not None
    t.go(1)
    _settle(qapp)
    assert len(lines()) == 1
    win.forms["stats"].controls["dash"][1].setVisible(True)                                 # it comes after all
    t.set_state(False, False)                                 # the App's next look
    _settle(qapp)
    assert t.place.hole is not None
    t.go(1)
    assert not t.running() and _reported(win)[-1][:2] == ("done", "trial")


def test_an_unknown_target_or_page_never_keeps_the_user(win, qapp):
    odd = tour.Chapter("odd", "x", tuple(tour.Station(f"odd.{i}", "x", "y", page, targets) for i, (page, targets) in enumerate((
        ("stats", (("model", "gone"),)), ("settings", (("key", "st.gone"),)), ("overview", (("part", "gone"),)),
        ("timers", (("part", "x"),)), ("", (("nav", "gone"),)), ("", (("nav", "server"),)), ("", ()), ("gone", (("key", "x"),))))))
    assert win.tour.begin(odd)
    for s in odd.stations:
        _settle(qapp)
        if not win.tour.running():
            break
        assert win.tour.walk.station is s and win.tour.place.hole is None, s.id
        win.tour.go(1)
    assert not win.tour.running() and win.current_key() == "overview" and win._hist_hold == 0


def test_an_error_closes_the_layer_and_nothing_else(win, qapp, caplog, monkeypatch):
    t = win.tour
    assert t.begin(tour.TRIAL)
    monkeypatch.setattr(t, "_shown", lambda *_a: 1 / 0)
    t.go(1)
    assert not t.running() and t.isHidden() and win.current_key() == "overview" and win._hist_hold == 0
    assert _reported(win)[-1] == ("broken", "trial", "trial.elements")
    assert any(r.exc_info for r in caplog.records)
    monkeypatch.undo()
    t._window_now = lambda: (True, False, True)
    assert t.begin(tour.TRIAL)                                # and it can be started again


# ---- history, tabs, focus, clicks
def test_afterwards_everything_is_as_it_was(win, qapp):
    win.show_page("maps")
    win.show_page("overview")
    win.show_page("stats")
    nb = win.forms["stats"].controls["nb"][1]
    assert nb.currentIndex() == 0
    win.show_page("maps")
    _settle(qapp)
    win.maps.search.setFocus()
    history, at = list(win.history.places), win.history.top
    for leave in (lambda: win.tour.end("skipped"), lambda: [win.tour.go(1) for _i in range(2)]):
        assert win.tour.begin(tour.TRIAL)
        _settle(qapp)
        for _i in range(2):
            win.tour.go(1)
            _settle(qapp)
        assert nb.currentIndex() == 1 and win.current_key() == "stats"      # its tab was opened for the target
        assert win.history.places == history
        win.tour.go(-1)
        _settle(qapp)
        win._go_by_hand(-1)                                   # Alt+Left, the mouse's side button: not now
        assert win.current_key() == "overlay" and win.tour.running()
        leave()
        _settle(qapp)
        assert win.current_key() == "maps" and nb.currentIndex() == 0 and win.tour.isHidden()
        assert win.history.places == history and win.history.top == at
        assert win.focusWidget() is win.maps.search
    win.go(-1)
    assert win.current_key() == "stats"


def test_nothing_below_can_be_clicked_or_turned(win, qapp):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    assert win.tour.begin(tour.TRIAL, "trial.elements")
    _settle(qapp)
    win.posted.clear()
    hole = win.tour.place.hole
    middle = QPoint(hole[0] + hole[2] // 2, hole[1] + hole[3] // 2)
    assert win.centralWidget().childAt(middle) is win.tour                 # the layer lies over the target, too
    for button in (Qt.LeftButton, Qt.RightButton):
        for spot in (middle, QPoint(40, 200), QPoint(win.tour.width() - 5, 5)):
            QTest.mouseClick(win.tour, button, Qt.NoModifier, spot)
            QTest.mouseDClick(win.tour, button, Qt.NoModifier, spot)
    _settle(qapp)
    assert win.posted == [] and win.tour.running() and win.current_key() == "overlay"


def test_keys_and_what_a_screen_reader_is_told(win, qapp):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    t = win.tour
    assert t.begin(tour.TRIAL)
    _settle(qapp)
    key = lambda k, w=None: (QTest.keyClick(w or win.focusWidget(), k), _settle(qapp))        # noqa: E731
    assert win.focusWidget() is t.next and t.back.isHidden()
    key(Qt.Key_Right)
    assert t.walk.index == 1 and win.focusWidget() is t.next
    assert t.card.accessibleName() == tour.TRIAL.stations[1].title and tour.TRIAL.stations[1].text in t.next.accessibleDescription()
    assert t.dots.accessibleName() == "Schritt 2 von 3" and all(b.text() and b.toolTip() for b in (t.back, t.next, t.skip))
    round_ = []
    for _i in range(3):
        key(Qt.Key_Tab)
        round_.append(win.focusWidget())
    assert round_ == [t.skip, t.back, t.next]
    key(Qt.Key_Backtab)
    assert win.focusWidget() is t.back
    key(Qt.Key_Return)                                        # the button that has the focus
    assert t.walk.index == 0 and win.focusWidget() is t.next
    key(Qt.Key_Left)
    assert t.walk.index == 0
    key(Qt.Key_Return)
    key(Qt.Key_Left)
    assert t.walk.index == 0
    key(Qt.Key_Escape)
    assert not t.running() and _reported(win)[-1][0] == "skipped"
    assert t.begin(tour.TRIAL, "trial.stats") and t.next.text() == "Fertig" and t.skip.isHidden()
    key(Qt.Key_Return)
    assert not t.running() and _reported(win)[-1][0] == "done"


def test_search_page_keys_and_the_setup_end_it(win, qapp):
    t = win.tour
    win.show_page("maps")
    history = list(win.history.places)
    assert t.begin(tour.TRIAL, "trial.stats")
    win.focus_search()                                        # Ctrl+F
    assert not t.running() and win.palette.isVisible() and win.current_key() == "maps" and _reported(win)[-1][0] == "skipped"
    assert not t.begin(tour.TRIAL)                            # and not behind the open search
    win.palette.close_palette()
    assert win.history.places == history
    assert t.begin(tour.TRIAL, "trial.stats")
    win.nav_jump(0)                                           # Ctrl+1
    assert not t.running() and win.current_key() == win.nav_shown()[0] and win.history.places == history + [(win.current_key(), ())]
    assert t.begin(tour.TRIAL, "trial.nav") and t.walk.station.page in ("", win.current_key())
    win.nav_jump(0)                                           # to the page that is there already
    assert not t.running() and win.current_key() == win.nav_shown()[0]
    assert t.begin(tour.TRIAL, "trial.elements")
    win.show_page("maps")                                     # somebody else opens a page: it stays
    assert not t.running() and win.current_key() == "maps" and win._hist_hold == 0 and win.history.top[0] == "maps"
    assert t.begin(tour.TRIAL, "trial.elements")
    win.show_setup(True)
    assert not t.running() and win.current_key() == "setup" and not t.begin(tour.TRIAL)
    win.show_setup(False)


# ---- movement
def _still(t):
    return not t.picture.playing() and t.picture.frame == 1.0 and t._anim.state() != t._anim.State.Running


def test_no_timer_runs_when_nobody_can_see_it(win, qapp):
    t = win.tour
    win.seen.motion = True
    assert t.begin(tour.TRIAL)
    _settle(qapp)
    from PySide6.QtCore import QEvent
    from PySide6.QtWidgets import QApplication
    tell = lambda kind: QApplication.sendEvent(win, QEvent(kind))                           # noqa: E731
    assert t.picture.playing()
    for name, off, on in (
            ("inactive", lambda: (setattr(win.seen, "active", False), tell(QEvent.WindowDeactivate)),
             lambda: (setattr(win.seen, "active", True), tell(QEvent.WindowActivate))),
            ("minimised", lambda: (setattr(win.seen, "minimised", True), tell(QEvent.WindowStateChange)),
             lambda: (setattr(win.seen, "minimised", False), tell(QEvent.WindowStateChange))),
            ("covered", lambda: (setattr(win.seen, "exposed", False), tell(QEvent.Hide)),
             lambda: (setattr(win.seen, "exposed", True), tell(QEvent.Show))),
            ("DBD in front", lambda: t.set_state(True, False), lambda: t.set_state(False, False)),
            ("a question", lambda: t.set_state(False, True), lambda: t.set_state(False, False))):
        off()
        assert _still(t), name
        t.go(1)                                               # the next station does not move either
        _settle(qapp)
        assert _still(t), name
        t.go(-1)
        on()
        _settle(qapp)
        assert t.picture.playing(), name
    win.seen.motion = False                                     # "Weniger Bewegung"
    t.go(1)
    assert _still(t) and t._shade == 1.0 and (t.card.x(), t.card.y()) == t.place.card[:2]
    t.end()
    assert _still(t) and not t._soon_timer.isActive() and not t._miss_timer.isActive()


def test_a_picture_plays_twice_and_then_no_timer_is_left(win, qapp, monkeypatch):
    from fogscout import qt_tour
    now = [100.0]
    monkeypatch.setattr(qt_tour, "time", types.SimpleNamespace(perf_counter=lambda: now[0]))
    t = win.tour
    win.seen.motion = True
    assert t.begin(tour.TRIAL)
    assert _until(qapp, lambda: t._anim.state() != t._anim.State.Running)
    pic, whole = t.picture, qt_tour.SCENES["detect"][0]
    pic.play(False)
    pic.play(True)
    now[0] += whole / 2
    pic._next()
    assert pic.playing() and 0 < pic.frame < 1
    now[0] += whole / 2 + qt_tour.REST_S + whole / 2          # in the second run
    pic._next()
    assert pic.playing() and 0 < pic.frame < 1
    now[0] += whole / 2
    pic._next()
    assert pic.finished and _still(t)
    t._motion_check()
    assert _still(t)                                          # not a third time
    t.go(1)
    _settle(qapp)
    assert pic.playing()                                      # another picture


def test_only_the_picture_is_drawn_while_it_plays(win, qapp):
    """The page behind the see-through layer costs most: a new frame must not reach it."""
    t = win.tour
    win.seen.motion = True
    assert t.begin(tour.TRIAL)
    assert _until(qapp, lambda: t._anim.state() != t._anim.State.Running and not t._soon_timer.isActive())
    _settle(qapp)
    drawn, real = [], type(t).paintEvent
    try:
        type(t).paintEvent = lambda self, e: (drawn.append(e.region().boundingRect()), real(self, e))[1]
        first = t.picture.frame
        assert _until(qapp, lambda: t.picture.frame > first + .05)
        _settle(qapp)
    finally:
        type(t).paintEvent = real
    assert drawn == []


# ------------------------------------------------------------------ named parts, buttons
def test_the_named_parts_exist(win):
    for page in (win.overview, win.maps):
        assert {name: page.part(name) is not None for name in page.PARTS} == dict.fromkeys(page.PARTS, True)
        assert page.part("gone") is None


def test_every_kind_of_target_is_found(win, qapp):
    """Also those no station uses yet: around the navigation, a card and a row of the settings behind another area."""
    st = [k for k, c in win._form("settings").controls.items() if c[0] == "check"]
    spots = [("nav", "search", ""), ("nav", "status", ""), ("nav", "log", ""), ("nav", "settings", ""), ("part", "map", "overview"),
             ("part", "tiles", "maps"), ("part", "search", "maps"), ("key", st[0], "settings"), ("key", st[-1], "settings")]
    ch = tour.Chapter("all", "x", tuple(tour.Station(f"all.{i}", "x", "y " * 30, p, ((k, n),)) for i, (k, n, p) in enumerate(spots)))
    for size in ((1708, 1389), (700, 620)):
        win.resize(*size)
        _settle(qapp)
        assert win.tour.begin(ch)
        for s in ch.stations:
            _settle(qapp)
            assert win.tour.place.hole is not None, (s.targets, size)
            _fits(win, (s.targets, size))
            win.tour.go(1)
        assert not win.tour.running()


def test_the_fixed_words_are_in_every_language(win):
    """The buttons and hints; the stations' own words follow with the real chapters."""
    from fogscout import i18n
    t = win.tour
    fixed = [t.back.text(), "Weiter", "Fertig", t.skip.text(), t.back.toolTip(), t.next.toolTip(), t.skip.toolTip(), "Schritt {n} von {total}"]
    with open(os.path.join(ROOT, "fogscout", "qt_tour.py"), encoding="utf-8") as fh:
        for node in ast.walk(ast.parse(fh.read())):
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "_" and isinstance(node.args[0], ast.Constant):
                fixed.append(node.args[0].value)
    for code in i18n.CODES:
        if code != "de":
            own = i18n.table("en") if code == "en" else importlib.import_module(f"fogscout.i18n_{code}").T      # not the English below it
            assert [w for w in fixed if w not in own] == [], code


# ------------------------------------------------------------------ the program
@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


def _app(root, **settings):
    import json
    from fogscout.app import App
    (root / "settings.json").write_text(json.dumps(dict({"welcome_seen": True}, **settings)), encoding="utf-8")
    app = App(str(root), simulate=str(root / "sim"))
    app.qt.tour._window_now = lambda: (True, False, True)
    app.qt.show()
    _turn(app)
    return app


def _turn(app, n=4):
    for _i in range(n):
        app._drain_events()
        app.qapp.processEvents()
        app._qt_refresh()
        app.qapp.processEvents()


def test_the_program_walks_through_and_no_setting_changes(app_root):
    import copy
    app = _app(app_root, ui_motion="off")
    try:
        assert not app.qt.tour.running() and not app._tour_start("trial") and not app._tour_start(tour.INTRO)     # nothing to reach
        told = []
        app._report_once = lambda key, text: told.append((key, text))
        for size in ((1200, 800), (700, 620)):
            app.qt.resize(*size)
            _turn(app)
            before = copy.deepcopy({k: v for k, v in app.settings.data.items() if k != "qt_geometry"})
            assert app._tour_start(tour.TRIAL)
            for s in tour.TRIAL.stations:
                _turn(app)
                assert app.qt.tour.walk.station is s and app.qt.tour.place.hole is not None, (s.id, size)
                _fits(app.qt, (s.id, size))
                app.qt.tour.go(1)
            _turn(app)
            after = {k: v for k, v in app.settings.data.items() if k != "qt_geometry"}
            assert after.pop("tour_seen") == ["trial"]
            before.pop("tour_seen")
            assert after == before and app.qt.current_key() == "overview" and told == []
    finally:
        app.quit()


def test_the_introduction_remembers_its_station(app_root):
    intro = tour.Chapter(tour.INTRO, "x", tour.TRIAL.stations)
    app = _app(app_root)
    try:
        assert app._tour_start(intro)
        app.qt.tour.go(1)
        _turn(app)
        assert (app.settings.get("tour_state"), app.settings.get("tour_at")) == ("running", "trial.elements")
        app.qt.tour.end()
        _turn(app)
        assert (app.settings.get("tour_state"), app.settings.get("tour_at"), app.settings.get("tour_seen")) == ("skipped", "", [])
        assert app._tour_start(intro, at="trial.stats") and app.qt.tour.walk.last
        app.qt.tour.go(1)
        _turn(app)
        assert app.settings.get("tour_state") == "done"
    finally:
        app.quit()


def test_it_waits_for_the_game_and_below_a_question(app_root, monkeypatch):
    app = _app(app_root, ui_motion="on")
    t = app.qt.tour
    front = {"on": False}
    monkeypatch.setattr(app_tour, "foreground_root", lambda: 1)
    monkeypatch.setattr(app_tour, "is_game_window", lambda _h: front["on"])
    try:
        # the program looks for the game's window itself once a second – here it stays with this one, wherever the test runs
        app._game_checked = float("inf")
        app.simulate, app.game = None, types.SimpleNamespace(minimized=True)
        assert not app._tour_start(tour.TRIAL, by_itself=True)             # nobody asked for it: not while DBD runs
        assert app._tour_start(tour.TRIAL)
        _turn(app)
        assert t.picture.playing()
        front["on"] = True
        app._tour_tick()
        assert _still(t) and t.walk.index == 0
        front["on"] = False
        app._tour_tick()
        assert t.picture.playing()
        app.simulate, app.game = str(app_root / "sim"), None
        app._ask("Frage", "Wirklich?", lambda: None)
        _turn(app)
        assert app.qt.message.isVisible() and _still(t) and t.running()
        t.go(1)
        assert t.walk.index == 0                                          # it waits
        app._qt_event("answer", False)
        app.qt.message.hide()
        _turn(app)
        assert t.picture.playing() and app.qt.focusWidget() is t.next
        app.qt.focus_search()
        assert not t.running() and app.qt.palette.isVisible()
    finally:
        app.quit()


def test_leaving_the_program_in_the_middle_keeps_the_station(app_root):
    import json
    app = _app(app_root)
    try:
        assert app._tour_start(tour.Chapter(tour.INTRO, "x", tour.TRIAL.stations), at="trial.elements")
        _turn(app)
    finally:
        app.quit()
    stored = json.loads((app_root / "settings.json").read_text(encoding="utf-8"))
    assert (stored["tour_state"], stored["tour_at"]) == ("running", "trial.elements")
