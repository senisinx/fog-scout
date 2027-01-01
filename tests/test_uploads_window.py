"""The window of what waits for YouTube (qt_uploads), opened by a click on the line „YouTube“ at the navigation's foot; what it says
of each upload comes from the queue itself (app_youtube._yt_list)."""
import os
import time
from types import SimpleNamespace

import pytest

from fogscout import ytupload
from fogscout.app_youtube import YouTubeUpload

SIZES = ((560, 480), (700, 1000), (1100, 760), (1708, 715), (1708, 1389), (3440, 1440))


@pytest.fixture(scope="module")
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


@pytest.fixture
def win(qapp, monkeypatch):
    import shiboken6
    from PySide6.QtCore import Qt
    from fogscout import qt_theme, qt_window
    monkeypatch.setattr(qt_theme, "_zoom", qt_theme.current_zoom())
    monkeypatch.setattr(qt_theme, "_dark", qt_theme.current_dark())
    palette, posted = qapp.palette(), []
    w = qt_window.MainWindow(lambda a, arg=None: posted.append((a, arg)))
    w.posted = posted
    w.setAttribute(Qt.WA_DontShowOnScreen)                    # it may be larger than the screen
    w.apply_theme(True, 1.0)
    w.resize(1100, 760)
    w.show()
    _settle(qapp)
    yield w
    w.hide()
    shiboken6.delete(w)
    qapp.processEvents()
    qapp.setPalette(palette)


def _settle(qapp):
    for _i in range(6):
        qapp.processEvents()


class Page(YouTubeUpload):
    """What the mixin needs of the App."""

    def __init__(self, win, tmp_path, *jobs):
        self.qt, self.log = win, []
        self.youtube = ytupload.Uploader(lambda *_a: None, store=str(tmp_path / "queue.json"))      # not started: driven by hand
        self.youtube._load()
        self.youtube._folder_is(str(tmp_path), "V|rec")
        self.youtube.jobs = list(jobs)
        self._yt_queued = {j.rel for j in jobs}
        self.data_dir, self._hist = str(tmp_path / "data"), None
        self.recorder = SimpleNamespace(place="V|rec")
        self.game, self._queue, self.round = None, None, False

    def _round_running(self):
        return self.round

    def _log(self, text, _tag):
        self.log.append(text)


def _job(rel, **more):
    return ytupload.Job(rel=rel, title=f"Clip: {os.path.splitext(os.path.basename(rel))[0]}", folder=more.pop("folder", "V|rec"), **more)


def _button(layer, name):
    from PySide6.QtWidgets import QPushButton
    return next(b for b in layer.card.findChildren(QPushButton) if b.accessibleName() == name)


def test_each_upload_says_what_it_waits_for(win, qapp, tmp_path):
    a, b, c, d, e, f = (_job("Clips/a.mp4"), _job("Clips/b.mp4", hide=True), _job("Clips/c.mp4", held=True), _job("d.mkv", folder="W|else"),
                        _job("Clips/e.mp4", video="abcDEF12345"), _job("Clips/f.mp4"))
    app = Page(win, tmp_path, a, b, c, d, e, f)
    up = app.youtube
    up._busy, app._yt_sent_pct = a, 40
    up.status = "YouTube: lädt hoch (40 %)"
    up._waits[up._id(b)] = (time.time() + 60, "wartet, bis DBD geschlossen ist (Namen verdecken)", True, 60.0)
    up._waits[up._id(f)] = (time.time() - 1, "alt", True, 60.0)
    told = app._yt_list()
    assert told.headline == "5 Videos warten" and told.note == ""                    # the one that goes up says it itself
    assert [(r.words, r.level, r.pct, r.out) for r in told.rows] == [
        ("lädt hoch (40 %)", "ok", 40, True),
        ("wartet, bis DBD geschlossen ist (Namen verdecken)", "warn", None, True),
        ("wartet auf deine Antwort", "warn", None, True),
        ("wartet, bis sein Aufnahmeordner wieder gewählt ist", "warn", None, True),
        ("ist auf YouTube, die Playlist fehlt noch", "ok", None, False),
        ("wartet", "idle", None, True)]
    assert [r.file for r in told.rows][:2] == ["a.mp4", "b.mp4 · Namen werden verdeckt"]
    up._busy, app._yt_sent_pct, up.status = None, None, "YouTube: 5 in der Warteschlange – wartet, bis Lobby und Runde vorbei sind"
    assert app._yt_list().note == ""                                                 # one of them says why already
    up._waits.clear()
    assert app._yt_list().note == "Wartet, bis Lobby und Runde vorbei sind"
    up.status = "YouTube: nicht verbunden"
    assert app._yt_list().note == "Nicht verbunden"


def test_it_follows_the_queue_and_takes_out_the_one_meant(win, qapp, tmp_path):
    a, b, twin = _job("Clips/a.mp4"), _job("Clips/b.mp4"), _job("Clips/b.mp4", folder="W|else")
    app = Page(win, tmp_path, a, b, twin)
    win._foot_row_clicked("youtube")
    assert win.posted[-1] == ("uploads", None)
    app._yt_list_open()
    _settle(qapp)
    layer = win.uploads
    assert layer.isVisible() and win._covered() and layer.title.text() == "3 Videos warten"
    assert layer._rows[(id(a), a.rel)][1] is None
    app.youtube._busy, app._yt_sent_pct, app.youtube.status = a, 7, "YouTube: lädt hoch (7 %)"
    app._yt_list_show()                                       # built anew: a bar comes
    state, bar, steps = layer._rows[(id(a), a.rel)]
    app._yt_sent_pct, app.youtube.status = 55, "YouTube: lädt hoch (55 %)"
    app._yt_list_show()
    assert layer._rows[(id(a), a.rel)] == (state, bar, steps) and bar.value() == 55 and state.text() == "lädt hoch (55 %)"
    app._yt_list_do("out", (id(twin), twin.rel))
    assert app.youtube.jobs == [a, b] and app._yt_queued == {a.rel, b.rel}            # the same name in the folder of now still waits
    _button(layer, "Herausnehmen: Clip: b").click()
    assert win.posted[-1] == ("uploads", ("out", (id(b), b.rel)))
    app._yt_list_do(*win.posted[-1][1])
    app._yt_list_do(*win.posted[-1][1])                      # a second click on it
    assert app.youtube.jobs == [a] and app._yt_queued == {a.rel} and len(app.log) == 2
    app.youtube._busy, app._yt_sent_pct = None, None
    app._yt_list_do("out", (id(a), a.rel))
    _settle(qapp)
    assert layer.title.text() == "Kein Video wartet" and not layer._rows and layer.isVisible()
    a.video = "abcDEF12345"
    app.youtube.jobs = [a]
    app._yt_list_do("out", (id(a), a.rel))                         # it is up: nothing to take back
    assert app.youtube.jobs == [a]


def _steps(row):
    return [(s.name, s.state) for s in row.steps]


def test_each_step_has_its_circle_and_its_tick(win, qapp, tmp_path, monkeypatch):
    """Test round 2.0, the user: „evtl progress machen das vor jedem schritt ein kreis ist der sich dreht und sobald fertig ist ein
    hacken kommt und dann zum nächsten punkt springt“."""
    a, b = _job("Clips/a.mp4", hide=True), _job("Clips/b.mp4")
    app = Page(win, tmp_path, a, b)
    up = app.youtube
    up.manage, up.playlists = True, {"clip": "PL1"}
    assert [r.steps for r in app._yt_list().rows] == [(), ()]                         # they only wait
    app._yt_list_open()
    layer = win.uploads
    assert not layer._turning.isActive()
    up._busy, up.status = a, "YouTube: bereitet den Upload vor (Namen verdecken)"

    def shown():
        app._yt_list_show()
        _settle(qapp)
        row = next(r for r in layer.release.rows if r.title == "Clip: a")
        state, bar, steps = layer._rows[row.key]
        assert [(w.text(), s.state) for s, w in steps] == [(s.name + (f" · {s.far}" if s.far else ""), s.state) for s in row.steps]
        runs = any(s.state == "run" for s in row.steps)
        assert layer._turning.isActive() == runs and state.isVisible() != runs       # the step that runs says it
        return _steps(row)
    assert shown() == [("Namen verdecken", "run"), ("Hochladen", "todo"), ("In die Playlist", "todo")]
    a.far = 35
    assert shown()[0] == ("Namen verdecken", "run") and layer._rows[(id(a), a.rel)][2][0][1].text() == "Namen verdecken · 35 %"
    a.far, a.copy = None, "0011223344556677.mp4"                           # one in which they can be read (the switch came later): no tick
    assert shown() == [("Namen verdecken", "run"), ("Hochladen", "todo"), ("In die Playlist", "todo")]
    up._checked.add((a.copy,))
    a.copy_cover, app._yt_sent_pct, up.status = "boxes", 40, "YouTube: lädt hoch (40 %)"
    assert shown() == [("Namen verdecken", "done"), ("Hochladen", "run"), ("In die Playlist", "todo")]
    assert layer._rows[(id(a), a.rel)][2][1][1].text() == "Hochladen · 40 %"
    up._busy, app._yt_sent_pct = None, None                                          # a round began: what is done stays done
    assert shown() == [("Namen verdecken", "done"), ("Hochladen", "todo"), ("In die Playlist", "todo")]
    up._busy = a
    monkeypatch.setattr(up, "_playlist_step", lambda job, _access: None)
    up._uploaded(a, "abcDEF12345", "")                        # the copy goes, what it was for is known
    assert a.copy == ""
    assert shown() == [("Namen verdecken", "done"), ("Hochladen", "done"), ("In die Playlist", "run")]
    up._busy, up.jobs = None, [b]
    assert shown() == [("Namen verdecken", "done"), ("Hochladen", "done"), ("In die Playlist", "done")]       # it stays in sight
    row = layer.release.rows[0]
    assert row.words == "ist auf YouTube" and not row.out and row.now == "" and layer.title.text() == "1 Video wartet"
    layer.leave()
    app._yt_seen = None                                       # (the next tick)
    app._yt_list_open()
    assert [r.title for r in win.uploads.release.rows] == ["Clip: b"]                  # opened again: only what waits


def test_names_that_went_up_readable_get_no_tick(tmp_path):
    """The switch came on while the last bytes went out, or the program was started again since: nothing is said of the names."""
    up = ytupload.Uploader(lambda *_a: None, store=str(tmp_path / "queue.json"))
    a = _job("Clips/a.mp4", hide=True)
    assert up.steps(a) == [("names", "todo"), ("send", "todo")]
    a.video = "abcDEF12345"
    assert up.steps(a) == [("send", "done")]
    b = _job("Clips/b.mp4", copy="0011223344556677.mp4")
    assert up.steps(b) == [("send", "todo")]                  # a copy of the last start: nobody knows yet whether it is there
    h = _job("Clips/h.mp4", hide=True, copy="8899aabbccddeeff.mp4", copy_cover="boxes")
    assert up.steps(h) == [("names", "todo"), ("send", "todo")]
    up._checked |= {("0011223344556677.mp4",), ("8899aabbccddeeff.mp4",)}
    assert up.steps(h) == [("names", "done"), ("send", "todo")]
    assert up.steps(b) == [("sound", "done"), ("send", "todo")]
    b = ytupload.Job.from_dict({"rel": "Clips/b.mp4", "hide": True, "copy": "../x", "copy_cover": "boxes"})        # a damaged file
    up._has, up._playlist_step, up._tell = (lambda _j: True), (lambda *_a: None), (lambda *_a: None)
    up._uploaded(b, "abcDEF12345", "")
    assert up.steps(b) == [("send", "done")]

    class Late(ytupload.Job):                                 # the thread sets it while the window asks
        @property
        def video(self):
            self.__dict__["asked"] = self.__dict__.get("asked", 0) + 1
            return "abcDEF12345" if self.__dict__["asked"] > 1 else ""

        @video.setter
        def video(self, _v):
            pass
    late = Late(rel="Clips/d.mp4", hide=True, folder="V|rec")
    late.__dict__["asked"] = 0
    assert up.steps(late) == [("names", "todo"), ("send", "todo")]
    d = _job("Clips/d.mp4")                                   # a copy with one track was begun, then the choice was taken back
    d.made, up.one_sound = "sound", False
    assert up._copy_of(d, "x", 1, None) is False and up.steps(d) == [("send", "todo")]
    c = _job("Clips/c.mp4", hide=True, edited=True)           # hidden in the editor already
    assert up.steps(c) == [("send", "todo")]


def test_a_step_that_failed_has_no_tick_and_what_was_taken_out_is_gone(win, qapp, tmp_path):
    a, b = _job("Clips/a.mp4"), _job("Clips/b.mp4")
    app = Page(win, tmp_path, a, b)
    up = app.youtube
    up.manage, up.playlists = True, {"clip": "PL1"}
    app._yt_list_open()
    a.video, up.jobs = "abcDEF12345", []
    app._youtube_event("playlist", {"rel": a.rel, "kind": "clip", "ok": False, "playlist": "PL1", "why": "gibt es nicht mehr"})
    app._yt_list_show()
    _settle(qapp)
    assert [(r.title, _steps(r)) for r in win.uploads.release.rows] == [("Clip: a", [("Hochladen", "done"), ("In die Playlist", "miss")])]
    sign, words = win.uploads._rows[(id(a), a.rel)][2][1]
    assert sign.state == "miss" and sign.toolTip() == words.toolTip() == "gibt es nicht mehr" and not win.uploads._turning.isActive()


def test_the_circle_turns_and_nothing_else_is_drawn(win, qapp, tmp_path, monkeypatch):
    a = _job("Clips/a.mp4", hide=True)
    app = Page(win, tmp_path, a)
    app.youtube._busy = a
    app._yt_list_open()
    _settle(qapp)
    layer, now = win.uploads, [100.0]
    from fogscout import qt_uploads
    monkeypatch.setattr(qt_uploads.time, "perf_counter", lambda: now[0])
    sign = layer._rows[(id(a), a.rel)][2][0][0]
    one = sign.grab().toImage()
    now[0] += qt_uploads.TURN_S / 3
    assert sign.grab().toImage() != one
    drawn = []
    monkeypatch.setattr(qt_uploads.StepSign, "update", lambda self, *_a: drawn.append(self))
    layer._turn_on()
    assert drawn == [sign]                                    # of two steps only the one that runs
    monkeypatch.setattr(win, "isMinimized", lambda: True)
    layer._turn_on()
    assert drawn == [sign]


def test_one_can_go_up_during_a_round_and_wait_again(win, qapp, tmp_path):
    """The user: „Bau noch eine Option ein das man das Video das man hochladen will auch hochladen kann wenn man in einer dbd runde
    bzw im spiel ist.“"""
    a, b, held, away = _job("Clips/a.mp4"), _job("Clips/b.mp4", hide=True), _job("Clips/c.mp4", held=True), _job("d.mkv", folder="W|else")
    own = _job("Clips/e.mp4", hide=True, edited=True)
    app = Page(win, tmp_path, a, b, held, away, own)
    assert [r.now for r in app._yt_list().rows] == [""] * 5   # nothing holds them up
    app.game = object()                                       # DBD is open: only names to be hidden wait for it
    assert [r.now for r in app._yt_list().rows] == ["", "now", "", "", ""]
    app.round = True
    app._yt_list_open()
    layer = win.uploads
    assert [r.now for r in layer.release.rows] == ["now", "now", "", "", "now"]
    _button(layer, "Jetzt hochladen: Clip: b").click()
    assert win.posted[-1] == ("uploads", ("now", (id(b), b.rel)))
    app._yt_list_do(*win.posted[-1][1])
    assert b.now and not a.now and layer._rows[(id(b), b.rel)][0].text() == "kommt gleich dran"
    _button(layer, "Nach der Runde: Clip: b").click()
    app._yt_list_do(*win.posted[-1][1])
    assert not b.now and app.youtube.jobs == [a, b, held, away, own] and not app.log
    assert ytupload.Job.from_dict({"rel": "Clips/a.mp4", "now": True}).now is False           # the next start waits again


def test_a_video_on_its_way_is_not_asked_to_go_up(win, qapp, tmp_path):
    a = _job("Clips/a.mp4", hide=True)
    app = Page(win, tmp_path, a)
    app.game, app.youtube._busy, app._yt_sent_pct = object(), a, None
    assert [r.now for r in app._yt_list().rows] == ["now"]         # its names are being hidden: that waits for DBD
    app._yt_sent_pct = 40
    assert [r.now for r in app._yt_list().rows] == [""]            # it goes up as it is
    a.now = True
    assert [r.now for r in app._yt_list().rows] == [""]
    app.round = True                                               # … but not beside a round
    assert [r.now for r in app._yt_list().rows] == ["wait"]
    a.now = False
    assert [r.now for r in app._yt_list().rows] == ["now"]


def test_each_row_has_the_picture_of_its_video(win, qapp, tmp_path):
    """The user: „lieber das cover bild vom video nehmen statt dem standard“. Beside a round no picture is made, one that is made
    already is shown all the same, and not only once the one before it could be made."""
    from PIL import Image
    from fogscout.qt_library import _cache_key
    clips = tmp_path / "Clips"
    clips.mkdir()
    for name in "abc":
        (clips / f"{name}.mp4").write_bytes(b"no video " + name.encode())
    a, b, c, away = _job("Clips/a.mp4"), _job("Clips/b.mp4"), _job("Clips/c.mp4"), _job("Clips/d.mp4", folder="W|else")
    app = Page(win, tmp_path, a, b, c, away)
    app._hist = {"map": "x"}                                  # a round runs
    app._yt_list_open()
    loader, end = app._yt_pictures, time.monotonic() + 20
    while not loader._looked and time.monotonic() < end:      # it has seen that none of them is made yet
        time.sleep(0.01)
    assert loader._looked and len(loader._todo) == 3          # … and is not stuck with the first of them
    win.uploads.leave()
    for name, colour in (("b", (200, 30, 30)), ("c", (30, 30, 200))):                 # what the tiles of the page made before
        loader._store(Image.new("RGB", (528, 221), colour), loader._file(_cache_key(str(clips / f"{name}.mp4"))))
    app._yt_list_open()
    layer, end = win.uploads, time.monotonic() + 20
    while len(layer._pictures) < 2 and time.monotonic() < end:
        qapp.processEvents()
        time.sleep(0.01)
    assert set(layer._pictures) == {str(clips / "b.mp4"), str(clips / "c.mp4")} and layer._pump.isActive()
    assert set(layer._spots) == {str(clips / f"{name}.mp4") for name in "abc"}        # the one elsewhere keeps the sign

    def colour(job):
        spot = layer._spots[str(clips / os.path.basename(job.rel))]
        return spot.pixmap().toImage().pixelColor(spot.pixmap().width() // 2, spot.pixmap().height() // 2).getRgb()[:3]
    assert colour(b)[0] > 180 > 60 > colour(b)[2] and colour(c)[2] > 180 > 60 > colour(c)[0]
    app._yt_list_do("out", (id(b), b.rel))                         # built anew: the others keep theirs
    layer.look_changed()
    assert colour(c)[2] > 180 and layer._spots[str(clips / "c.mp4")].size() == layer._spots[str(clips / "a.mp4")].size()
    loader.stop()
    app._hist = None


@pytest.mark.parametrize("how", ["escape", "button", "page", "settings"])
def test_how_it_goes(win, qapp, tmp_path, how):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    app, asked = Page(win, tmp_path, _job("Clips/a.mp4")), []
    app._yt_list_open()
    app._yt_list_open()                                       # a second click: still one of them
    _settle(qapp)
    layer, win.reveal = win.uploads, lambda *place: asked.append(place)
    if how == "escape":
        QTest.keyClick(layer, Qt.Key_Escape)
    elif how == "page":
        win.show_page("maps")
    else:
        (layer.go if how == "button" else layer.older).click()
    assert win.uploads is None and not win._covered()
    assert asked == ([("settings", "st.more.yt_status")] if how == "settings" else [])
    app._yt_list_show()                                       # the next tick
    _settle(qapp)


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_nothing_is_squeezed_when_the_last_one_is_up(win, qapp, tmp_path, zoom):
    """Test round 1.65: open while the last upload ended, the head was pressed together and its two lines lay on each other."""
    from PySide6.QtWidgets import QLabel
    app = Page(win, tmp_path, _job("Clips/a.mp4"))
    win.apply_theme(True, zoom)
    app._yt_list_open()
    app.youtube.jobs = []
    app._yt_list_show()
    for size in SIZES:
        win.resize(*size)
        _settle(qapp)
        layer = win.uploads
        assert layer.title.text() == "Kein Video wartet" and "bis sie auf YouTube sind" in layer.note.text()
        assert layer.kicker.geometry().bottom() < layer.title.geometry().top(), size
        for w in layer.card.findChildren(QLabel):
            if w.isVisible():
                assert w.parentWidget().rect().contains(w.geometry()), (size, w.text())
                assert w.height() >= (w.heightForWidth(w.width()) if w.wordWrap() else w.minimumSizeHint().height()), (size, w.text())


@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_it_fits_every_window(win, qapp, tmp_path, zoom):
    from PySide6.QtWidgets import QLabel, QPushButton
    app = Page(win, tmp_path, _job("Clips/a.mp4", hide=True), *(_job(f"Clips/2026-12-31 22-3{i} Raccoon City Police Station East Wing.mp4") for i in range(5)))
    app.youtube.status = "YouTube: 6 in der Warteschlange – wartet, bis Lobby und Runde vorbei sind"
    win.apply_theme(True, zoom)
    app._yt_list_open()
    for size in SIZES:
        win.resize(*size)
        _settle(qapp)
        layer = win.uploads
        assert layer.rect().contains(layer.card.geometry()), size
        for w in layer.card.findChildren(QLabel) + layer.card.findChildren(QPushButton):
            if w.isVisible():
                box = w.parentWidget()
                assert box.rect().contains(w.geometry()), (size, w.text())
                assert w.width() >= w.minimumSizeHint().width() and w.height() >= (
                    w.heightForWidth(w.width()) if isinstance(w, QLabel) and w.wordWrap() else w.minimumSizeHint().height()), (size, w.text())
        assert layer.older.y() == layer.go.y(), size          # one line of buttons
        for state, _bar, _signs in layer._rows.values():              # the words have the room there is, not a narrow column
            assert state.width() > 0.45 * state.parentWidget().width(), size
        assert layer.scroll.widget().width() <= layer.scroll.viewport().width(), size
