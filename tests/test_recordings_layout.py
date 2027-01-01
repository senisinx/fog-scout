"""FSC-0111: the recordings page in one view – who stands where in every window (qt_recpage.split), nothing cut off and nothing on
top of its neighbour from 560 to 3440 px, nothing that moves while a round plays or a recording starts, every function within two
clicks. Invented rounds in a throwaway folder."""
import os
import shutil
import subprocess
import sys
import threading
import time

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import obsrec  # noqa: E402
from fogscout.qt_recpage import GAP, PIC_H, split  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
PLAYER = dict(chrome=215, sides=28, least=430, column=230)       # about what the page's own parts need at text zoom 1.0


# ---- who stands where
def test_every_width_and_height_has_one_answer_and_it_fits():
    for aspect in (16 / 9, 43 / 18, 4 / 3):
        for width in range(440, 3300, 7):
            for room in range(150, 1300, 23):
                beside, wide, pic = split(width, room, room + 230, aspect, **PLAYER)
                assert PLAYER["least"] <= wide or not beside
                if beside:
                    assert wide <= width - GAP - PLAYER["column"] and pic >= PIC_H and pic + PLAYER["chrome"] <= room
                    assert pic * aspect <= wide - PLAYER["sides"] + aspect                      # the whole picture, no grey frame
                else:
                    assert wide == width and pic + PLAYER["chrome"] <= room + 230 or pic == 60


def test_the_players_width_follows_the_picture_and_the_window_only():
    half = split(1440, 1130, 1350, 16 / 9, **PLAYER)
    assert half[0] and half[1] == 1440 - GAP - PLAYER["column"]              # half a wide screen: one column, a wide player
    whole = split(3180, 1180, 1400, 16 / 9, **PLAYER)
    assert whole[0] and whole[2] == 1180 - PLAYER["chrome"] and whole[1] == round(whole[2] * 16 / 9) + PLAYER["sides"]
    wider = split(3180, 1180, 1400, 43 / 18, **PLAYER)
    assert wider[2] == whole[2] and wider[1] > whole[1]                     # another shape is another width, at the same height


def test_a_higher_window_never_takes_the_tiles_from_the_players_side():
    for width in range(900, 3300, 50):
        seen = [split(width, room, room + 230, 16 / 9, **PLAYER)[0] for room in range(200, 1300, 10)]
        first = seen.index(True) if True in seen else len(seen)
        assert not any(seen[:first])
        if width >= 1300:
            assert all(seen[first:])


@pytest.mark.parametrize("playing", [True, False])
@pytest.mark.parametrize("wanted", [True, False])
def test_the_game_alone_is_never_shown_by_the_player_that_has_the_whole_picture_only(playing, wanted):
    """QtMultimedia had begun before the black borders were known, and stayed."""
    from types import SimpleNamespace
    from fogscout.qt_recpage import PlayerLook
    done = []

    class View:
        def __init__(self, hidden):
            self.hidden = hidden

        def isHidden(self):                      # noqa: N802
            return self.hidden

        def hide(self):
            self.hidden = True

        def show(self):
            self.hidden = False
    win = SimpleNamespace(media=View(False), preview=View(True), playing=playing, _play_to=7.5)
    win._stop_player = lambda: (done.append("stop"), setattr(win, "_play_to", None))
    win.toggle_play = lambda: done.append(("play", win._play_to))
    look = SimpleNamespace(win=win, only_part=lambda: wanted)
    PlayerLook._own_picture(look)
    assert (win.media.hidden, win.preview.hidden) == ((True, False) if wanted else (False, True))
    assert done == (["stop", ("play", 7.5)] if wanted and playing else [])


def test_the_player_comes_into_view_however_late_the_page_is_high_enough():
    """«Teilen» in the smallest window: the page was tried ten times, then it stayed at the top. The user's own scrolling wins."""
    from types import SimpleNamespace
    import shiboken6
    from PySide6.QtWidgets import QAbstractSlider, QScrollArea, QVBoxLayout, QWidget
    from fogscout import qt_window
    from fogscout.qt_recpage import PlayerSplit
    qapp, area, body = qt_window.application(), QScrollArea(), QWidget()
    area.setWidget(body)
    above, part = QWidget(), PlayerSplit()
    lay = QVBoxLayout(body)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(0)
    lay.addWidget(above)
    lay.addWidget(part)
    above.setFixedHeight(300)
    part._arrange = lambda: None
    for _i in range(2):
        card = QWidget()
        card.content = SimpleNamespace(look=None)
        part.add(card)
    try:
        area.resize(560, 480)
        body.resize(540, 500)                        # not as high yet as what it is to show
        area.show()
        qapp.processEvents()
        part.cards[1].setGeometry(0, 0, 540, 680)
        part._more, bar = 100, area.verticalScrollBar()
        part._bring()
        _pump(qapp, lambda: False, 0.5)
        assert bar.value() == bar.maximum() < 60
        body.resize(540, 1231)
        assert _pump(qapp, lambda: bar.value() == 300 + 680 - area.viewport().height(), 5)
        body.resize(540, 520)                        # and when it shrinks for a moment
        body.resize(540, 1231)
        assert _pump(qapp, lambda: bar.value() == 300 + 680 - area.viewport().height(), 5)
        _pump(qapp, lambda: not part._calm.isActive(), 5)
        bar.triggerAction(QAbstractSlider.SliderToMinimum)
        assert not part._owed
        body.resize(540, 1300)
        _pump(qapp, lambda: False, 0.1)
        assert bar.value() == 0                      # the user has scrolled: from here on the page is theirs
        part._bring()                                # … and without „Teilen“ as soon as it was seen
        assert _pump(qapp, lambda: bar.value() == 300 + 680 - area.viewport().height(), 5)
        part._more = 0
        assert _pump(qapp, lambda: not part._owed, 5)
    finally:
        area.close()
        shiboken6.delete(area)                       # left to the garbage collector it crashed at the end of the process


@needs_ffmpeg
def test_the_longest_of_the_three_words_takes_room_from_the_others(tmp_path):
    """«Поделиться» was cut in the smallest window: a third of the width was not enough for it, the whole row was."""
    from fogscout import qt_clip, qt_window
    qapp, path = qt_window.application(), str(tmp_path / "a.mkv")
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=10:d=2", path], check=True)
    facts = dict(title="Coal Tower", sub="", keep=False, can_youtube=True, on_keep=None, on_menu=None, on_youtube=None)
    win = qt_clip.ClipWindow(path, [], str(tmp_path), player_only=True, on_step=lambda d: None, on_close=lambda: None, facts=facts)
    try:
        look = win.look
        look.acts[0].setText("Ein sehr langes Wort")
        look.chrome()
        need = sum(b.sizeHint().width() for b in look.acts) + 2 * 8 + 2 * look.SIDE
        assert need < look.least_width()
        win.resize(need + 2, 700)
        win.layout().activate()
        qapp.processEvents()
        assert all(b.width() >= b.minimumSizeHint().width() for b in look.acts)
        win.resize(look.least_width() + 60, 700)
        win.layout().activate()
        assert max(b.width() for b in look.acts) - min(b.width() for b in look.acts) <= 1       # with room: as wide as each other
    finally:
        win.close()


# ---- the whole page
@pytest.fixture
def app_root(tmp_path):
    if sys.platform == "win32":
        pytest.skip("whole app on Linux only (CI) - here it would touch the system; native parts: tests/test_windows.py")
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    return tmp_path


STATE = dict(connected=True, recording=False, ours=False, paused=False, seconds=83, bytes=210 * 2 ** 20, buffer=True, buffer_s=30,
             width=3440, height=1440, fps=60, encoder="NVENC AV1", disk_free=1340 * 10 ** 9, label="Coal Tower", marks=1)


@pytest.fixture
def opened(app_root, tmp_path, monkeypatch):
    """``opened(zoom, lang)`` → the App with the recordings page open: seven rounds, one format, black borders left and right."""
    from fogscout import i18n
    from fogscout.app import App
    from PySide6.QtWidgets import QApplication
    apps, before = [], i18n.language() if hasattr(i18n, "language") else "de"

    def go(zoom=1.0, lang="de"):
        folder = str(tmp_path / "rec")
        os.makedirs(os.path.join(folder, obsrec.CLIPS_DIR))
        src = os.path.join(folder, "r0.mkv")
        subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=476x268:r=10:d=8", "-vf",
                        "pad=640:268:82:0:black", "-c:v", "libx264", "-g", "10", "-pix_fmt", "yuv420p", src], check=True)
        data = open(src, "rb").read()
        now, recs = time.time(), []
        for i in range(7):
            with open(os.path.join(folder, f"r{i}.mkv"), "wb") as fh:
                fh.write(data)
            recs.append(obsrec.Recording(t=now - 3600 * (i + 1), file=f"r{i}.mkv", label=("Coal Tower", "Father Campbell's Chapel")[i % 2],
                                         role="survivor", end=now - 3600 * (i + 1) + 8, size=len(data), keep=i == 1,
                                         marks=[2.0, 5.0] if i == 0 else []))
        obsrec.save_index(folder, recs)
        monkeypatch.setenv("DBDMS_LANG", lang)
        i18n.set_language(lang)
        app = App(str(app_root), simulate=str(app_root / "sim"))
        apps.append(app)
        monkeypatch.setattr(app.recorder, "folder", lambda: folder)
        app._rec_card_tick = lambda: None
        app.settings.set("rec_on", True)
        app.settings.set("ui_zoom", zoom)
        app._qt_theme()
        app.pump = lambda until=lambda: False, s=0.15: _pump(QApplication.instance(), until, s)
        app.qt.resize(1708, 1389)
        app.qt.show()
        app.qt.show_page("recordings")
        app.obs = lambda **d: (app._rec_card_state({**STATE, **d}), app._qt_refresh(force=True))
        app._rec_render(force=True)
        app.obs()
        app.pump()
        app.split = _split(app)
        return app
    yield go
    for app in apps:
        app.quit()
    i18n.set_language(before)


def _pump(qapp, until, s):
    end = time.monotonic() + s
    while time.monotonic() < end and not until():
        qapp.processEvents()
        time.sleep(0.002)
    return until()


def _split(app):
    from fogscout.qt_recpage import PlayerSplit
    return next(w for w in app.qt.findChildren(PlayerSplit) if w.isVisible())


def _pick(app, i=0):
    """The tile ``i`` clicked, its player there and the recording's borders known."""
    path = app._rec_tiles[i][0]
    app._rec_tile_picked(path)
    assert app.pump(lambda: getattr(app.split.player(), "path", None) == path and app.split.player().look._box is not None, 40)
    app.pump()
    return app.split.player()


def _size(app, w, h):
    app.qt.resize(w, h)
    body, seen, calm = app.split.page().widget(), None, 0
    for _i in range(200):                    # what is laid out a moment later (a line more or less above the tiles)
        app.pump(s=0.003)
        now = body.size(), app.split.geometry(), [c.geometry() for c in app.split.cards]
        calm, seen = calm + 1 if now == seen else 0, now
        if calm >= 5:
            return
    raise AssertionError(f"never comes to rest at {w}×{h}")


def _widths(app) -> set:
    """Every width the player has from now on."""
    from PySide6.QtCore import QEvent, QObject
    seen, card = {app.split.cards[1].width()}, app.split.cards[1]

    class See(QObject):
        def eventFilter(self, _w, e):
            if e.type() == QEvent.Resize:
                seen.add(e.size().width())
            return False
    card._see = See(card)
    card.installEventFilter(card._see)
    return seen


def _faults(app, at) -> list:
    from layoutfit import misfits
    from PySide6.QtCore import QPoint, QRect
    from fogscout.qt_recpage import TabArea
    page, player = app.split.page(), app.split.player() if app.split.isVisible() else None
    body = page.widget()
    out = [f"{at}: {m}" for m in misfits(body)]
    if page.horizontalScrollBar().maximum() or any(a.horizontalScrollBar().maximum() for a in body.findChildren(TabArea) if a.isVisible()):
        out.append(f"{at}: scrolls sideways")
    area = next(a for a in body.findChildren(TabArea) if a.isVisible())
    if area.widget().height() > area.viewport().height() + 1:
        out.append(f"{at}: the tab holds more than it shows ({area.widget().height()} > {area.viewport().height()})")
    if player is None:
        return out
    app.split.player_in_view()
    seen = QRect(0, 0, page.viewport().width(), page.viewport().height())
    for name, w in (("picture", player.preview), ("play", player.play_btn)):
        r = QRect(w.mapTo(page.viewport(), QPoint(0, 0)), w.size())
        if not seen.adjusted(-1, -1, 1, 1).contains(r):
            out.append(f"{at}: {name} is not in view {r} of {seen}")
    shown = player.preview.view_rect()
    if player.preview.height() - shown.height() > 6:
        out.append(f"{at}: grey above the picture {shown} in {player.preview.size()}")
    if app.split.beside() and app.split.cards[0].width() < app.split.cards[0].content.column_width():
        out.append(f"{at}: not one full column of tiles")
    return out


SIZES = [(560, 480), (900, 700), (1280, 720), (1366, 768), (1920, 1080), (1708, 1389), (3440, 1440)]


@needs_ffmpeg
@pytest.mark.parametrize("zoom, lang", [(1.0, "de"), (1.5, "ru"), (1.5, "it"), (1.0, "ru")])
def test_nothing_is_cut_off_in_any_window(opened, zoom, lang):
    app = opened(zoom, lang)
    faults = []
    for w, h in SIZES:                       # without a player first
        _size(app, w, h)
        faults += _faults(app, ("no player", w, h))
    _pick(app)
    for w, h in SIZES:
        for recording in (False, True):
            app.obs(recording=recording, ours=recording)
            _size(app, w, h)
            faults += _faults(app, (w, h, recording))
    there, back = {}, {}
    heights = (480, 620, 768, 1000, 1389)
    for seen, widths in ((there, range(560, 3441, 32)), (back, range(3440 - (3440 - 560) % 32, 559, -32))):
        for i, w in enumerate(widths):
            h = heights[(w // 32) % len(heights)]
            _size(app, w, h)
            seen[w, h] = app.split.beside(), app.split.cards[1].geometry().getRect()
            if seen is there:
                faults += _faults(app, (w, h))
    for h in range(480, 1400, 32):           # … and the height at one width, down and up again
        _size(app, 1366, h)
        there["h", h] = app.split.beside(), app.split.cards[1].geometry().getRect()
        faults += _faults(app, (1366, h))
    for h in range(480 + (1399 - 480) // 32 * 32, 479, -32):
        _size(app, 1366, h)
        back["h", h] = app.split.beside(), app.split.cards[1].geometry().getRect()
    assert not faults, "\n".join(map(str, faults[:25]))
    assert there == back                     # the window's size decides, not where it comes from


@needs_ffmpeg
def test_beside_the_tiles_from_a_flat_window_on_above_them_in_a_small_one(opened):
    app = opened()
    _pick(app)
    got = {}
    for w, h in SIZES:
        _size(app, w, h)
        got[w, h] = app.split.beside()
    assert got == {(560, 480): False, (900, 700): False, (1280, 720): True, (1366, 768): True, (1920, 1080): True, (1708, 1389): True,
                   (3440, 1440): True}
    _size(app, 1708, 1389)
    tiles = app.split.cards[0].content
    assert tiles.visualItemRect(tiles.item(0)).top() != tiles.visualItemRect(tiles.item(1)).top()     # one column
    assert app.split.cards[0].height() == app.split.height()               # down to the end of the page
    page = app.split.page()
    assert page.verticalScrollBar().maximum() == 0


@needs_ffmpeg
def test_half_a_wide_screen_keeps_them_side_by_side_with_large_words_too(opened):
    app = opened(1.5, "de")
    _pick(app)
    _size(app, 1708, 1389)
    assert app.split.beside()
    _size(app, 560, 480)
    assert not app.split.beside()


@needs_ffmpeg
def test_another_round_of_the_same_format_and_a_running_one_move_nothing(opened):
    app = opened()
    for size in ((1708, 1389), (3440, 1440), (900, 700)):
        _size(app, *size)
        win = _pick(app, 0)

        def places():
            w = app.split.player()
            return [app.split.cards[1].geometry().getRect(), app.split.cards[0].geometry().getRect()] + [
                x.geometry().getRect() for x in (w.preview, w.timeline, w.play_btn, w.look.volume, w.look.star, w.look.tube)]
        first = places()
        for t in (0.0, 1.1, 4.4, 7.7):
            win.timeline.set_position(t)
            win._show_pos()
            win._show_playing(t > 4)
            app.pump(s=0.02)
            assert places() == first
        for i in (1, 2, 0):                  # with a star, without marks, with marks
            app._rec_tile_picked(app._rec_tiles[i][0])
            widths = _widths(app)
            app.pump(s=0.6)
            assert widths == {first[0][2]}, (size, i)        # not for a moment either
            _pick(app, i)
            assert places() == first, (size, i)


@needs_ffmpeg
def test_opening_share_keeps_the_players_width(opened):
    app = opened()
    for size in SIZES:
        _size(app, *size)
        win = _pick(app)
        wide = app.split.cards[1].width()
        widths = _widths(app)
        win.share_btn.click()
        app.pump(s=0.3)
        assert win.strip.isVisible() and widths == {wide}, (size, widths, wide)     # not for a moment either
        view, bar, split_ = app.split.page().viewport(), app.split.page().verticalScrollBar(), app.split

        def bottom():
            return win.strip.mapTo(view, win.strip.rect().bottomLeft()).y()
        assert app.pump(lambda: 0 < bottom() <= view.height(), 15), (               # what it opened is seen
            size, bottom(), view.height(), bar.value(), bar.maximum(), split_.cards[1].height(), split_.beside(), split_._more,
            split_._owed, split_._show_it.isActive(), split_._again.isActive(), split_.isVisible())
        app.pump(s=0.3)
        assert 0 < bottom() <= view.height(), (size, bottom(), bar.value(), split_._owed)             # and stays there
        assert not _faults(app, size) or not app.split.beside()
        win.share_btn.click()
        app.pump(s=0.3)
        assert not win.strip.isVisible() and widths == {wide}, (size, widths, wide)


@needs_ffmpeg
@pytest.mark.parametrize("scrolled", [False, True])
def test_what_share_opened_stays_in_view_when_a_line_comes_above_it(opened, scrolled):
    """The page was at rest, then a line above the tiles came (GitHub's Linux, 31.12.2026): the strip's lower part was cut off.
    Whoever has scrolled since is left where they are."""
    from PySide6.QtWidgets import QAbstractSlider, QLabel
    app = opened()
    _size(app, 560, 480)
    win, page = _pick(app), app.split.page()
    win.share_btn.click()
    view, bar = page.viewport(), page.verticalScrollBar()

    def seen():
        return 0 < win.strip.mapTo(view, win.strip.rect().bottomLeft()).y() <= view.height()
    assert app.pump(seen, 15)
    app.pump(s=0.8)                          # at rest
    if scrolled:
        bar.triggerAction(QAbstractSlider.SliderToMinimum)
    line = QLabel("x")
    line.setFixedHeight(52)
    page.widget().layout().insertWidget(0, line)
    if not scrolled:
        assert app.pump(seen, 15), (bar.value(), bar.maximum(), app.split._owed, app.split._more)      # however long a busy PC takes …
    app.pump(s=0.3)
    assert (bar.value() == 0 and not seen()) if scrolled else seen(), (bar.value(), bar.maximum())   # … and it stays there


@needs_ffmpeg
@pytest.mark.parametrize("what", ["a jump was waiting", "the player got another height"])
def test_who_scrolls_is_not_taken_back_to_what_share_opened(opened, what):
    """GitHub's Linux, 01.01.2027: a moment after scrolling up the page jumped down again."""
    from PySide6.QtWidgets import QAbstractSlider
    app = opened()
    _size(app, 560, 480)
    win, page = _pick(app), app.split.page()
    win.share_btn.click()
    bar = page.verticalScrollBar()
    app.pump(s=0.8)
    assert app.split._more and bar.value() > 0
    if what == "a jump was waiting":
        app.split._page_changed(0, 0)
    bar.triggerAction(QAbstractSlider.SliderToMinimum)
    if what != "a jump was waiting":
        card = app.split.cards[1]
        card.resize(card.width(), card.height() + 9)              # what it has now is no longer what it was
        app.split._arrange()
    app.pump(s=0.5)
    assert bar.value() == 0


@needs_ffmpeg
def test_only_the_page_scrolls_to_what_share_opened(opened):
    """On a slow PC the tab's own area is still too low when the strip opens: scrolled inside, it looked as if the strip were
    in view, and with the area high enough it was gone."""
    from fogscout.qt_recpage import TabArea
    app = opened()
    _size(app, 560, 480)
    win, area = _pick(app), app.split.parentWidget()
    while not isinstance(area, TabArea):
        area = area.parentWidget()
    moved = []
    area.verticalScrollBar().valueChanged.connect(moved.append)
    area.setFixedHeight(app.split.page().viewport().height() - 80)      # as if its new height took its time
    win.share_btn.click()
    app.pump(s=0.3)
    assert win.strip.isVisible() and area.verticalScrollBar().maximum() > 0 and not moved
    area.setMinimumHeight(0)
    area.setMaximumHeight(16777215)
    view = app.split.page().viewport()
    assert app.pump(lambda: 0 < win.strip.mapTo(view, win.strip.rect().bottomLeft()).y() <= view.height(), 15)


@needs_ffmpeg
@pytest.mark.parametrize("lang", ["de", "ru"])
def test_the_start_of_a_recording_moves_nothing_on_the_page(opened, lang):
    app = opened(1.0, lang)
    nb = next(iter(app.qt.stack.currentWidget()._tabs))[1]
    for w in (560, 700, 900, 1100, 1280, 1366, 1708, 3440):
        app.obs()
        _size(app, w, 900)
        ready = nb.geometry().getRect()
        for d in (dict(recording=True, ours=True), dict(recording=True, ours=True, paused=True, seconds=4000, bytes=9 * 2 ** 30, marks=12)):
            monkey = type(app.recorder)
            old = monkey.__dict__.get("recording")
            monkey.recording = property(lambda s: True)
            try:
                app.obs(**d)
                app.pump()
                assert nb.geometry().getRect() == ready, (w, d)
                assert app.rec_mark_btn.winfo_manager() and app.rec_pause_btn.winfo_manager()
            finally:
                monkey.recording = old
    app.obs()
    assert not app.rec_mark_btn.winfo_manager() and not app.rec_pause_btn.winfo_manager()


# ---- every function is there
@needs_ffmpeg
def test_every_button_of_the_line_says_what_it_is_also_with_obs_away(opened):
    """Where the words have no room there is a sign – never an empty button."""
    app = opened()
    for obs in (dict(connected=False, error="x"), {}, dict(recording=True, ours=True)):
        for w in (560, 900, 1280, 1920):
            app.obs(**obs)
            _size(app, w, 900)
            app.obs(**obs)
            seen = {n: app.qt.forms["recordings"].controls[str(getattr(app, n))][1] for n in (
                "rec_obs_btn", "rec_start_btn", "rec_pause_btn", "rec_mark_btn", "rec_f8_btn", "rec_values_btn")}
            shown = {n: b for n, b in seen.items() if b.isVisible()}
            assert ("rec_obs_btn" in shown) == (obs.get("connected") is False)
            for n, b in shown.items():
                assert (b.text() or not b.icon().isNull()) and b.accessibleName(), (n, w)


def _menu(app, open_it):
    """The entries of the menu ``open_it`` opens: {id: (label, enabled)}, and how one is chosen."""
    got = []
    app._context_menu = lambda items, pos, act: got.append((items, act))
    try:
        open_it()
    finally:
        del app._context_menu
    items, act = got[-1]
    return {i[0]: i[1:] for i in items if i}, act


@needs_ffmpeg
def test_every_function_of_a_round_is_in_the_player_or_its_menu(opened, monkeypatch):
    app = opened()
    win = _pick(app)
    look, did = win.look, []
    for name in ("_rec_keep", "_rec_youtube", "_rec_explorer", "_rec_copy", "_rec_farming", "_rec_marks_clips", "_rec_delete", "_rec_clip"):
        monkeypatch.setattr(app, name, lambda *a, n=name: did.append(n))
    monkeypatch.setattr(app, "_rec_uploadable", lambda r, again=False: not again)
    app._rec_buttons()
    look.star.click()
    look.tube.click()
    win.player_expand.click()
    assert did == ["_rec_keep", "_rec_youtube", "_rec_clip"]
    entries, act = _menu(app, look.menu.click)
    assert {"play", "clip", "explorer", "copy", "keep", "farming", "marks_clips", "youtube", "delete"} <= set(entries)
    did.clear()
    for i in ("explorer", "copy", "farming", "marks_clips", "delete"):
        act(i)
    assert did == ["_rec_explorer", "_rec_copy", "_rec_farming", "_rec_marks_clips", "_rec_delete"]
    at = win.timeline.pos
    look.back.click()
    look.ahead.click()
    assert abs(win.timeline.pos - at) <= 5.1
    look.next.click()
    assert app.pump(lambda: app.split.player().path == app._rec_tiles[1][0], 20)
    app.split.player().look.prev.click()
    assert app.pump(lambda: app.split.player().path == app._rec_tiles[0][0], 20)
    app.split.player().look.close.click()
    app.pump()
    assert app.split.player() is None and app.split.cards[0].width() == app.split.width()       # no empty box


@needs_ffmpeg
def test_the_signs_of_the_page_open_what_was_a_button_before(opened, monkeypatch):
    app = opened()
    did = []
    for name in ("_rec_adopt_find", "rec_quality_open", "rec_quality_restore"):
        monkeypatch.setattr(app, name, lambda *a, n=name: did.append(n))
    monkeypatch.setattr(app, "_open", lambda path: did.append(path))
    monkeypatch.setattr(app, "_guide_open", did.append)
    entries, act = _menu(app, app.rec_page_menu.invoke)
    act("adopt")
    app.rec_folder_btn.invoke()
    app.settings.set("rec_obs_before", {"video": {"fps": 60}})
    app.obs(recording=True, ours=True, mode="Advanced", encoder_raw="jim_nvenc", seconds=60.0, bytes=int(6e6 / 8 * 60), width=2560, height=1440)
    values, act = _menu(app, app.rec_values_btn.invoke)
    assert values["better"][1] and any("2560×1440" in v[0] for v in values.values()) or "2560×1440" in app._rec_values_text
    for i in ("better", "undo", "obs"):
        act(i)
    assert did == ["_rec_adopt_find", app.recorder.folder(), "rec_quality_open", "rec_quality_restore", "obs"]
    assert app.recorder.folder() in app.rec_folder_btn._dbdms_tip()


@needs_ffmpeg
def test_a_filter_behind_more_is_told_outside_and_all_shows_everything_again(opened):
    app = opened()
    assert app.rec_more_btn.cget("text") == "Mehr" and not app.rec_reset_btn.winfo_manager()
    entries, act = _menu(app, app.rec_more_btn.invoke)
    assert {"farming", "only:marked", "only:kept", "only:bad"} <= set(entries)
    act("only:kept")
    assert app.rec_more_btn.cget("text") == "Mehr · 1" and [t[3] for t in app._rec_tiles] == ["★"]
    assert app.rec_reset_btn.winfo_manager()
    app.rec_reset_btn.invoke()
    assert len(app._rec_tiles) == 7 and app.rec_more_btn.cget("text") == "Mehr" and not app.rec_reset_btn.winfo_manager()
    act("farming")
    assert app.settings.get("hide_farming") is True and app.rec_more_btn.cget("text") == "Mehr · 1"
    act("farming")
    assert app.settings.get("hide_farming") is False


@needs_ffmpeg
def test_several_marked_rounds_offer_the_montage_and_the_table_keeps_its_buttons(opened, monkeypatch):
    app = opened()
    app._rec_tile_picked([t[0] for t in app._rec_tiles[:3]])
    assert "3" in app.rec_many_var.get() and app.rec_montage_btn.winfo_manager() and app.split.player() is None
    app.rec_view_var.set("Liste")
    app._rec_view_changed()
    app.rec_table.selection_set(app.rec_table.get_children()[0])
    app._rec_buttons()
    assert app.rec_sel_row.winfo_manager() and app.rec_table_foot.winfo_manager() and "00:02" in app.rec_marks_var.get()
    app.rec_view_var.set("Kacheln")
    app._rec_view_changed()
    assert not app.rec_sel_row.winfo_manager() and not app.rec_table_foot.winfo_manager()


@needs_ffmpeg
def test_a_bad_quality_is_seen_without_a_click(opened):
    app = opened()
    assert not app.rec_quality_label.winfo_manager()
    app.obs(recording=True, ours=True, mode="Advanced", encoder_raw="jim_nvenc", encoder="NVENC H.264", seconds=60.0,
            bytes=int(6e6 / 8 * 60), width=2560, height=1440)
    assert app.rec_quality_label.winfo_manager() and "matschig" in app.rec_quality_var.get()


# ---- the player remembers, and says why
@needs_ffmpeg
def test_only_the_game_and_the_volume_are_remembered(opened):
    app = opened()
    win = _pick(app)
    look = win.look
    whole, part = 640 / 268, 476 / 268
    assert look.only_part() and abs(look.aspect() - part) < 0.05 and win.preview.zoom_crop
    look.part.click()
    assert not look.only_part() and abs(look.aspect() - whole) < 0.01 and not win.preview.zoom_crop
    assert app.settings.get("player_part") is False
    look.volume.setValue(35)
    assert app.pump(lambda: app.settings.get("player_volume") == 35, 5) and abs(win._volume - 0.35) < 1e-9
    other = _pick(app, 1)
    assert not other.look.only_part() and other.look.volume.value() == 35 and abs(other._volume - 0.35) < 1e-9
    other.look.mute.click()
    assert other.look.volume.value() == 0
    other.look.mute.click()
    assert other.look.volume.value() == 35


@needs_ffmpeg
def test_a_recording_without_borders_has_no_switch_for_them(opened, monkeypatch):
    from fogscout import clipedit
    app = opened()
    _pick(app, 0)                            # one of the same size that has some
    monkeypatch.setattr(clipedit, "content_box", lambda pics: None)
    path = app._rec_tiles[2][0]
    app._rec_tile_picked(path)
    assert app.pump(lambda: getattr(app.split.player(), "path", None) == path and app.split.player()._strip_over.is_set(), 40)
    look = app.split.player().look
    app.pump(lambda: look._box is None, 20)
    app.pump()
    assert look._box is None and look.part.isHidden() and abs(look.aspect() - 640 / 268) < 0.01


@needs_ffmpeg
def test_the_locked_upload_says_why(opened, monkeypatch):
    app = opened()
    win = _pick(app)
    assert not win.look.tube.isEnabled() and "Verbindungen" in win.look.tube.toolTip()
    monkeypatch.setattr(app, "_yt_ready", lambda: True)
    app._rec_buttons()
    assert win.look.tube.isEnabled() and win.look.tube.toolTip() == "Auf YouTube hochladen"
    app._rec_selected().yt = "abc"
    app._rec_buttons()
    assert not win.look.tube.isEnabled() and "Schon auf YouTube" in win.look.tube.toolTip()


@needs_ffmpeg
def test_the_star_follows_the_recording(opened):
    app = opened()
    win = _pick(app)
    assert not win.look.star.isChecked()
    app._rec_selected().keep = True
    app._rec_buttons()
    assert win.look.star.isChecked() and win.look.star.toolTip() == "Nicht mehr behalten"


@needs_ffmpeg
def test_half_a_wide_screen_tells_the_round_under_the_player(opened):
    """FSC-0124: the page is full to its end; where the picture needs the height there is nothing (test_round_info.py: the rest)."""
    app = opened()
    win = _pick(app)
    _size(app, 1708, 1389)
    known = win.look.known
    assert known.isVisible() and app.split.cards[1].height() == app.split.height()
    assert known.events.count() == 2 and len(known.facts.rows) >= 4           # the two F8 marks; a recording always knows its file
    _size(app, 3440, 1440)
    assert not known.isVisible()


@needs_ffmpeg
def test_what_does_not_fit_there_scrolls_with_large_words_too(opened):
    """The facts are laid out before they are seen: they keep their own height then, with a bar – not squeezed to nothing."""
    app = opened(1.5, "de")
    win = _pick(app)
    known, info = win.look.known, {"head": "Runde", "role": "", "rows": [("Dauer", "Ein paar Worte mehr als sonst " * 3)] * 9}
    win.set_facts({**win.look.facts, "info": info})
    _size(app, 1708, 1389)
    facts = known.facts
    assert known.isVisible() and facts.height() >= facts.layout().totalHeightForWidth(facts.width()) > known.area.viewport().height()
    assert known.area.verticalScrollBar().maximum() > 0


@needs_ffmpeg
def test_a_mark_under_the_strip_is_clicked(opened):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    app = opened()
    win = _pick(app)
    tl, got = win.timeline, []
    tl.marked.connect(lambda a, b: got.append((a, b)))
    at = QPointF(tl._x(5.0), tl.height() - tl.below / 2)
    tl.mousePressEvent(QMouseEvent(QEvent.MouseButtonPress, at, tl.mapToGlobal(at), Qt.LeftButton, Qt.LeftButton, Qt.NoModifier))
    assert got == [(5.0, 5.0)]


@needs_ffmpeg
def test_nothing_new_is_read_while_a_round_runs(opened, monkeypatch):
    from fogscout import clipedit
    app = opened()
    win = _pick(app)
    win.stop()
    readers = {"clip-thumbs", "clip-keys", "clip-levels"}       # what opening it reads is read (the key pictures come after the strip)
    assert app.pump(lambda: win._strip_over.is_set() and not readers & {t.name for t in threading.enumerate()}, 60)
    app.pump(s=0.5)
    app._hist = {"t": time.time()}
    read, folder, real = [], app.recorder.folder(), subprocess.Popen
    for name in ("probe", "thumb_strip", "frame_at"):           # only this program's: the player of a test before may still read its own
        monkeypatch.setattr(clipedit, name, lambda path, *a, n=name, **k: read.append(n) if folder in str(path) else None)

    class Popen(real):                       # (the program tries its encoders in the background: that reads no recording)
        def __init__(self, args, *a, **k):
            if folder in str(args).replace("\\\\", "\\"):
                read.append("process")
            super().__init__(args, *a, **k)
    monkeypatch.setattr(subprocess, "Popen", Popen)
    for size in SIZES:
        _size(app, *size)
    win.look.part.click()
    win.look.volume.setValue(10)
    _menu(app, win.look.menu.click)
    _menu(app, app.rec_more_btn.invoke)
    app._rec_buttons()
    app.pump(s=0.4)
    app._hist = None
    assert read == []


@needs_ffmpeg
def test_a_tiles_words_end_in_dots_and_its_tooltip_has_all_of_them(opened):
    app = opened(1.5, "de")
    tiles = app.split.cards[0].content
    tip = tiles.item(1).toolTip()
    assert "Campbell" in tip and tip.endswith("r1.mkv")
    size = tiles.tile_size()
    from fogscout.qt_gallery import CAPTION_H
    assert size.height() - (size.width() - 28) / tiles.aspect >= CAPTION_H * 1.5


# ---- the other tabs
CLIPS, SHOTS, SCENES = 1, 2, 3


def _clips(app):
    """The tab „Clips“ with two videos (one shared, one of F8), a still and one without a map."""
    from PIL import Image
    cdir = os.path.join(app.recorder.folder(), obsrec.CLIPS_DIR)
    now, made = time.time(), []
    rounds = {r.file: r for r in app._rec_rows.values()}
    first = rounds[os.path.basename(app._rec_tiles[0][0])]
    for i, (name, kind, label) in enumerate((("a.mkv", "clip", "Father Campbell's Chapel"), ("b.mkv", "instant", "Coal Tower"),
                                             ("c.png", "still", "Coal Tower"), ("d.mkv", "clip", "Clip"))):
        to = os.path.join(cdir, name)
        Image.new("RGB", (320, 134)).save(to) if kind == "still" else shutil.copy(app._rec_tiles[i % 2][0], to)
        made.append(obsrec.Clip(file=name, t=now - i * 60, kind=kind, label=label, size=100, seconds=0 if kind == "still" else 8.0,
                                shared=i == 0, source=first.t if i < 2 else 0, role="killer", killer="huntress"))
    obsrec.save_clips(cdir, made)
    app.rec_nb.select(CLIPS)
    app._rec_render(force=True)
    app._qt_refresh(force=True)
    app.pump()
    app.split = _split(app)
    return [os.path.join(cdir, c.file) for c in made]


def _pick_clip(app, path):
    app._clip_tile_picked(path)
    assert app.pump(lambda: getattr(app.split.player(), "path", None) == path and app.split.player().look._box is not None, 40)
    app.pump()
    return app.split.player()


def _clip_cards(app):
    return app.split.beside(), app.split.cards[1].geometry().getRect()


@needs_ffmpeg
@pytest.mark.parametrize("zoom, lang", [(1.0, "de"), (1.5, "ru"), (1.5, "it")])
def test_the_clips_fit_any_window_as_the_rounds_do(opened, zoom, lang):
    app = opened(zoom, lang)
    paths, faults = _clips(app), []
    for marked in ([], [paths[2]], paths[:3]):                   # nothing, a still with its buttons, several
        app._clip_tile_picked(marked)
        for w, h in SIZES:
            _size(app, w, h)
            faults += _faults(app, (len(marked), w, h))
    _pick_clip(app, paths[0])
    there, back = {}, {}
    heights = (480, 620, 768, 1000, 1389)
    for seen, widths in ((there, range(560, 3441, 64)), (back, range(3440, 559, -64))):
        for w in widths:
            h = heights[(w // 32) % len(heights)]
            _size(app, w, h)
            seen[w, h] = _clip_cards(app)
            if seen is there:
                faults += _faults(app, (w, h))
    for w, h in SIZES:
        _size(app, w, h)
        faults += _faults(app, (w, h))
    assert not faults, "\n".join(map(str, faults[:25]))
    assert there == back


@needs_ffmpeg
def test_a_clip_stands_where_a_round_stands(opened):
    app = opened()
    _pick(app)
    rounds = {}
    for size in SIZES:
        _size(app, *size)
        rounds[size] = _clip_cards(app)
    paths = _clips(app)
    _pick_clip(app, paths[0])
    for size in SIZES:
        _size(app, *size)
        beside, (x, _y, w, h) = _clip_cards(app)
        assert beside == rounds[size][0] and abs(w - rounds[size][1][2]) <= 16, size      # (a line under the rounds' tiles)
        if beside:
            assert app.split.cards[0].height() == app.split.height()      # down to the end of the page
    first = [app.split.cards[0].geometry().getRect(), app.split.cards[1].geometry().getRect()]
    app._clip_tile_picked(paths[1])
    widths = _widths(app)
    app.pump(s=0.6)
    _pick_clip(app, paths[1])
    assert widths == {first[1][2]} and first == [c.geometry().getRect() for c in app.split.cards]


@needs_ffmpeg
@pytest.mark.parametrize("zoom, lang", [(1.0, "de"), (1.0, "ru"), (1.5, "ru"), (1.5, "it")])
def test_screenshots_and_scenes_fit_and_fill_any_window(opened, tmp_path, zoom, lang):
    from PIL import Image
    from fogscout.qt_recpage import TabArea
    app, faults = opened(zoom, lang), []
    own = tmp_path / "own pictures"
    own.mkdir()
    for i in range(9):
        Image.new("RGB", (320, 180), (20 * i, 40, 60)).save(own / f"{i}.jpg")
    app.settings.set("shots_folder", str(own))
    body = app.split.page().widget()
    for tab, last in ((SHOTS, lambda: app.qt.host(str(app.shot_host))), (SCENES, lambda: app.qt._page("recordings").controls[str(app.scene_table)][1])):
        app.rec_nb.select(tab)
        app._rec_render(force=True)
        app._shots_render()
        app._qt_refresh(force=True)
        app.pump()
        for picked in (False, True) if tab == SHOTS else (False,):
            app._shot_pick(app._shot_items[0].path if picked else None)
            app._qt_refresh(force=True)
            for w, h in [*SIZES, *((w, 700) for w in range(560, 1700, 64))]:
                _size(app, w, h)
                app.pump(lambda: not _faults(app, ""), 1)        # a tile's new height goes up through the page
                app.pump(s=0.03)
                faults += _faults(app, (tab, picked, w, h))
                area = next(a for a in body.findChildren(TabArea) if a.isVisible())
                if h > 1300 and last().height() < 0.6 * area.height():
                    faults.append(f"{tab, w, h}: {last().height()} of {area.height()} px used")
                if h > 1000 and app.split.page().verticalScrollBar().maximum():
                    faults.append(f"{tab, w, h}: the page scrolls in a high window")
    assert not faults, "\n".join(map(str, faults[:25]))


@needs_ffmpeg
def test_the_order_and_the_view_stand_beside_the_names_of_their_own_tab_only(opened):
    from PySide6.QtCore import QPoint, QRect
    from PySide6.QtWidgets import QTabWidget
    app = opened()
    tw = next(w for w in app.qt.findChildren(QTabWidget) if hasattr(w, "_dbdms_corners"))
    names = tw.tabBar()
    for tab in (0, SHOTS, SCENES):                       # „Clips“ was not open yet
        app.rec_nb.select(tab)
        app._qt_refresh(force=True)
        app.pump()
        assert sum(b.isVisible() for b in tw._dbdms_corners.boxes.values()) == (tab == 0), tab
    _clips(app)
    for width in (1366, 560):
        for tab in (0, CLIPS, SHOTS, SCENES, 0, SCENES, CLIPS):
            app.rec_nb.select(tab)
            app._qt_refresh(force=True)
            app.qt.resize(width, 700)
            app.pump(s=0.05)
            shown = [b for b in tw._dbdms_corners.boxes.values() if b.isVisible()]
            assert len(shown) == (1 if tab in (0, CLIPS) else 0), (width, tab)
            over = QRect(names.mapTo(tw, QPoint(0, 0)), names.tabRect(3).bottomRight())
            assert not any(over.intersects(QRect(b.mapTo(tw, QPoint(0, 0)), b.size())) for b in shown), (width, tab)


@needs_ffmpeg
def test_every_function_of_a_clip_is_in_the_player_or_its_menu(opened, monkeypatch):
    app = opened()
    paths = _clips(app)
    win = _pick_clip(app, paths[0])
    look, did = win.look, []
    assert look.star.isHidden() and look.title.text() and "Killer" not in look.title.text()
    for name in ("_clip_youtube", "_clip_explorer", "_clip_copy", "_clip_delete", "_clip_edit", "_clip_play", "_clip_round_show"):
        monkeypatch.setattr(app, name, lambda *a, n=name: did.append(n))
    assert not look.tube.isEnabled() and "Verbindungen" in look.tube.toolTip()
    monkeypatch.setattr(app, "_clip_uploadable", lambda c, again=False: not again)
    app._clip_buttons()
    look.tube.click()
    win.player_expand.click()
    entries, act = _menu(app, look.menu.click)
    assert {"play", "edit", "explorer", "copy", "round", "youtube", "delete"} <= set(entries) and entries["round"][1]
    for i in ("play", "explorer", "copy", "round", "delete"):
        act(i)
    assert did == ["_clip_youtube", "_clip_edit", "_clip_play", "_clip_explorer", "_clip_copy", "_clip_round_show", "_clip_delete"]
    look.next.click()
    assert app.pump(lambda: getattr(app.split.player(), "path", None) == paths[1], 20)
    app.split.player().look.close.click()
    app.pump()
    assert app.split.player() is None and app.split.cards[0].width() == app.split.width()


@needs_ffmpeg
def test_what_cannot_be_played_here_has_its_buttons_above_the_tiles(opened, monkeypatch):
    app = opened()
    paths = _clips(app)
    assert not app.clip_sel_row.winfo_manager() and not app.clip_sel_hint.winfo_manager()
    app._clip_tile_picked(paths[2])                          # a still
    app.pump()
    assert app.split.player() is None and app.clip_sel_row.winfo_manager()
    assert app.clip_delete_btn.cget("state") == "normal" and app.clip_edit_btn.cget("state") == "normal"
    _pick_clip(app, paths[0])
    assert not app.clip_sel_row.winfo_manager()
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    app.rec_nb.select(0)
    app._rec_tile_picked(app._rec_tiles[1][0])
    assert app.rec_sel_row.winfo_manager() and app.rec_delete_btn.cget("state") == "normal"


@needs_ffmpeg
def test_the_clips_filters_behind_more_and_the_montage(opened):
    app = opened()
    paths = _clips(app)
    assert app.clip_more_btn.cget("text") == "Mehr" and not app.clip_reset_btn.winfo_manager() and len(app._clip_tiles) == 4
    entries, act = _menu(app, app.clip_more_btn.invoke)
    assert set(entries) == {"farming", "shared", "kind:all", "kind:clip", "kind:instant", "kind:still"}
    act("shared")
    act("kind:clip")
    assert app.clip_more_btn.cget("text") == "Mehr · 2" and [t[0] for t in app._clip_tiles] == [paths[3]]
    assert app.settings.get("clips_hide_shared") is True and app.clip_reset_btn.winfo_manager()
    app.clip_reset_btn.invoke()
    assert len(app._clip_tiles) == 4 and app.clip_more_btn.cget("text") == "Mehr" and not app.clip_reset_btn.winfo_manager()
    act("farming")
    assert app.settings.get("hide_farming") is True and app.clip_more_btn.cget("text") == app.rec_more_btn.cget("text") == "Mehr · 1"
    act("farming")
    app._clip_tile_picked(paths[:2])
    assert app.clip_many_var.get() == "2 Clips markiert" and app.clip_montage_btn.winfo_manager() and app.split.player() is None
    app.clip_view_var.set("Liste")
    app._clip_view_changed()
    app.clip_table.selection_set("a.mkv")
    app._clip_buttons()
    assert app.clip_sel_row.winfo_manager() and app.clip_table_foot.winfo_manager() and not app.clip_montage_btn.winfo_manager()


@needs_ffmpeg
def test_the_line_on_top_and_the_folder_belong_to_the_open_tab(opened, monkeypatch):
    app, did = opened(), []
    monkeypatch.setattr(app, "_open", did.append)
    folder = app.recorder.folder()
    _clips(app)
    assert "4 von 4 Clips" in app.rec_top_var.get() and app.rec_folder_btn._dbdms_tip() == "Clips-Ordner öffnen\n" + obsrec.clips_dir(folder)
    app.rec_folder_btn.invoke()
    for tab in (0, SHOTS, SCENES):
        app.rec_nb.select(tab)
        assert "7 Aufnahmen" in app.rec_top_var.get() and app.rec_folder_btn._dbdms_tip().endswith(folder)
    app.rec_folder_btn.invoke()
    assert did == [obsrec.clips_dir(folder), folder]


@pytest.fixture
def reading(monkeypatch):
    """The key pictures are read as slowly as the file plays, as of a long one on a slow drive: (their ffmpegs, all that read a video)."""
    from fogscout import clipedit
    real, popen, keys, every = clipedit.media_input, subprocess.Popen, [], []

    class Popen(popen):
        def __init__(self, args, *a, **k):
            super().__init__(args, *a, **k)
            if not isinstance(args, str) and any(str(x).endswith(".mkv") for x in args):
                every.append(self)
                if "-re" in args:
                    keys.append(self)
    monkeypatch.setattr(clipedit, "media_input", lambda path: [*(["-re"] if threading.current_thread().name == "clip-keys" else []), *real(path)])
    monkeypatch.setattr(subprocess, "Popen", Popen)
    return keys, every


def _marked(app, kind, view, i):
    """(path, player) of the round or clip ``i``, marked as a tile or in the table."""
    clip = kind == "clip"
    paths = _clips(app) if clip else [t[0] for t in app._rec_tiles]
    if view == "list":
        (app.clip_view_var if clip else app.rec_view_var).set(dict(app._clip_views)["list"])
        (app._clip_view_changed if clip else app._rec_view_changed)()
    (app._clip_tile_picked if clip else app._rec_tile_picked)([paths[i]])
    assert app.pump(lambda: [w.path for w in app._previews()] == [paths[i]], 40)
    return paths[i], app._previews()[0]


def _said(app, monkeypatch):
    said, real = [], app.recorder._warn
    monkeypatch.setattr(app.recorder, "_warn", lambda text, *a, **k: (said.append(text), real(text, *a, **k)))
    return said


@needs_ffmpeg
@pytest.mark.parametrize("view", ["tiles", "list"])
@pytest.mark.parametrize("kind", ["clip", "round"])
def test_what_plays_and_is_read_here_can_be_deleted(opened, monkeypatch, reading, kind, view):
    """Test round 2.0: a click on a tile plays it, and while it played or was still read Windows refused to delete it – the program
    itself held it open, a long recording for longer than it was tried again."""
    app, (keys, every) = opened(), reading
    path, win = _marked(app, kind, view, 1 if kind == "clip" else 2)
    assert app.pump(lambda: keys, 40)
    if not win.playing:
        win.toggle_play()
    assert app.pump(lambda: win.playing, 20)
    monkeypatch.setattr(app, "_ask", lambda *a, **k: True)
    said = _said(app, monkeypatch)
    (app._clip_delete if kind == "clip" else app._rec_delete)()
    assert win._closed and app._previews() == []
    assert app.pump(lambda: not os.path.exists(path), obsrec.DELETE_FOR_S), said
    assert app.pump(lambda: all(p.poll() is not None for p in every), 5) and not said      # nobody reads on


@needs_ffmpeg
def test_the_player_of_another_recording_plays_on(opened, monkeypatch):
    """The yes counts for what was asked about, whatever plays by then."""
    app, asked = opened(), []
    gone, _win = _marked(app, "round", "tiles", 2)
    monkeypatch.setattr(app, "_ask", lambda _title, _text, yes, **k: bool(asked) or asked.append(yes))
    app._rec_delete()
    win = _pick(app, 1)
    asked[0]()
    assert app.pump(lambda: not os.path.exists(gone), obsrec.DELETE_FOR_S)
    app.pump(s=0.3)
    assert app._previews() == [win] and not win._closed and os.path.exists(win.path)


@needs_ffmpeg
@pytest.mark.parametrize("kind", ["clip", "round"])
def test_what_was_not_deleted_plays_again_with_a_click(opened, monkeypatch, kind):
    app = opened()
    path, win = _marked(app, kind, "tiles", 1 if kind == "clip" else 2)
    monkeypatch.setattr(app, "_ask", lambda *a, **k: True)
    monkeypatch.setattr(app.recorder, "_claim", lambda *a: False)          # it waits for its upload
    said = _said(app, monkeypatch)
    (app._clip_delete if kind == "clip" else app._rec_delete)()
    assert app.pump(lambda: said, 10) and os.path.exists(path) and win._closed
    (app._clip_tile_picked if kind == "clip" else app._rec_tile_picked)([path])
    assert app.pump(lambda: [w.path for w in app._previews()] == [path], 40) and not app._previews()[0]._closed
