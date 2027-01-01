"""FSC-0124: what stands under the player of the recordings page where the window leaves room: what is known of the round, only
that, and what happened in it, a click away in the video. Invented rounds."""
import json
import os
import subprocess
import sys
import time
from types import SimpleNamespace

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
from fogscout import history, moments, obsrec, official, recindex, roundreport  # noqa: E402
from fogscout.i18n import _  # noqa: E402
from fogscout.lobby import killer_label  # noqa: E402

FF = obsrec.ffmpeg_exe()
needs_ffmpeg = pytest.mark.skipif(FF is None, reason="imageio-ffmpeg not installed")
GAME = [(12.0, "hit", 2), (31.0, "down", 2), (55.0, "hook", 2), (90.0, "gone", 1)]


def _round(**kw):
    return history.Round(**{**dict(t=1000.0, seconds=688.0, map_id="m1", map="Coal Tower", source="auto", wait=94.0, role="killer",
                                   killer="The Nurse", sys={"gpu_temp": 66.4, "fps": 119.0}, score={"brutality": 7400, "sacrifice": 10000}), **kw})


def _match(**kw):
    p = lambda *names: [[n.lower(), n] for n in names]                         # noqa: E731
    return official.Match(**{**dict(t=1038.0, map="Coal Tower", role="killer", character="The Nurse", seconds=650, bp=31250,
                                    opp=[official.Player("survivor", "Meg Thomas", "KILLED")] * 4, perks=p("Corrupt Intervention", "NO WAY OUT"),
                                    addons=p("Heavy Panting"), offering=["o", "Bloody Party Streamers"], power=["p", "Last Breath"]), **kw})


# ---- what is known
def test_only_what_is_known_is_said():
    assert roundreport.facts(None) == []
    assert roundreport.facts(_round(wait=None, sys=None, score=None), _match(bp=0, perks=[], addons=[], offering=[])) == []
    got = dict(roundreport.facts(_round(), _match()))
    assert got == {_("Wartezeit"): "01:34", _("Bloodpoints"): "31k", _("Punkte"): f"{_('Brutalität')} 7.4k · {_('Opferung')} MAX",
                   _("Perks"): "Corrupt Intervention · No Way Out", _("Add-ons"): "Heavy Panting", _("Opfergabe"): "Bloody Party Streamers",
                   _("Systemwerte"): "FPS 119 · GPU 66 °C"}
    survivor = dict(roundreport.facts(_round(role="survivor"), _match(role="survivor", power=["p", "Commodious Toolbox"])))
    assert survivor[_("Item")] == "Commodious Toolbox"


def test_the_events_are_told_in_seconds_of_the_file():
    lines = roundreport.video_lines(GAME, [40.0], "survivor")
    assert [(t, kind) for t, kind, _what, _who in lines] == [(12.0, "hit"), (31.0, "down"), (40.0, "mark"), (55.0, "hook"), (90.0, "gone")]
    assert lines[0][2:] == (_("Treffer"), _("Survivor {n}", n=2)) and lines[2][2:] == (_("F8-Marke"), "") and lines[-1][3] == _("Du")
    assert roundreport.video_lines([], [], "") == [] == roundreport.video_lines(None, None, "")


@pytest.fixture
def page():
    """The recordings page's part of the App, without the App."""
    from fogscout import app_recordings, app_stats

    class Page(app_recordings.RecordingsTab):
        _official_result = app_stats.StatsTab._official_result
        catalog = SimpleNamespace(maps={"m1": SimpleNamespace(realm_title="The MacMillan Estate")})
        settings = {"map_notes": {"m1": "Totem im Turm\nKeller Mitte"}}
        rounds, off = [], {}

        def __init__(self):
            pass

        def _joined(self):
            return SimpleNamespace(rounds=self.rounds, off=self.off)

        def _killer_of(self, name):
            return name

        def _role_name(self, role):
            return {"killer": "Killer", "survivor": "Survivor"}.get(role, "")
    return Page()


def test_a_recording_says_what_its_round_was(page):
    r = _round()
    page.rounds, page.off = [r], {id(r): _match()}
    rec = recindex.Recording(t=1000.0, file="r.mkv", map_id="m1", label="Coal Tower", role="killer", end=1700.0, size=3 * 1024 ** 3)
    info = page._round_info(rec, rec.t)
    got = dict(info["rows"])
    assert got[_("Ergebnis")] == "4K" and got[_("Killer")] == killer_label("The Nurse") and got[_("Dauer")] == "11:28" and got[_("Grösse")] == "3.0 GB"
    assert got[_("Map")].endswith("The MacMillan Estate") and got[_("Notiz")] == "Totem im Turm · Keller Mitte" and info["role"] == "killer"
    assert _("Rolle") not in got and _("Item") not in got
    assert "Meg Thomas" not in str(info)                      # who else was there is not told, only how many died


def test_a_survivors_round_names_the_killer_met(page):
    r = _round(role="survivor", killer="")
    page.rounds = [r]
    page.off = {id(r): _match(role="survivor", character="Meg Thomas", status="ESCAPED", power=[],
                              opp=[official.Player("killer", "The Nurse")])}
    got = dict(page._round_info(recindex.Recording(t=1000.0, file="r.mkv", map_id="m1", label="Coal Tower", role="survivor"), 1000.0)["rows"])
    assert got[_("Rolle")] == "Survivor · Meg Thomas" and got[_("Killer")] == killer_label("The Nurse")


def test_without_a_round_only_the_file_speaks(page):
    rec = recindex.Recording(t=1000.0, file="r.mkv", end=1700.0, size=2 ** 20, label="")
    got = dict(page._round_info(rec, rec.t)["rows"])
    assert set(got) == {_("Dauer"), _("Grösse"), _("Datum")} and got[_("Dauer")] == "11:40"


def test_a_clip_has_its_own_length_and_its_rounds_facts(page):
    r = _round()
    page.rounds, page.off = [r], {id(r): _match()}
    clip = recindex.Clip(file="c.mkv", t=9000.0, source=1000.0, map_id="m1", label="Coal Tower", role="killer", seconds=42.0, size=2 ** 20)
    got = dict(page._round_info(clip, clip.source)["rows"])
    assert got[_("Dauer")] == "00:42" and got[_("Ergebnis")] == "4K" and _("Perks") in got
    got = dict(page._round_info(recindex.Clip(file="c.mkv", t=9000.0, label="Clip", seconds=42.0, size=2 ** 20), 0.0)["rows"])
    assert set(got) == {_("Dauer"), _("Grösse"), _("Datum")}


# ---- under the player
@pytest.fixture
def shown(tmp_path, monkeypatch):
    """``shown(rows, game)`` → (the page's split, its player) of one invented recording."""
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QVBoxLayout, QWidget
    from fogscout import qt_clip, qt_theme, qt_window
    from fogscout.qt_recpage import PlayerSplit
    qapp, path = qt_window.application(), str(tmp_path / "a.mkv")
    old = qt_theme.current_dark(), qt_theme.current_zoom()
    subprocess.run([FF, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=2:d=100", path], check=True)
    made = []

    def go(rows=(("Dauer", "11:28"),) * 6, game=GAME, zoom=1.0):
        qt_theme.set_dark(True, zoom)
        with open(path + moments.EVENTS_SUFFIX, "w", encoding="utf-8") as fh:
            json.dump({"format": moments.EVENTS_FORMAT, "events": [list(g) for g in game]}, fh)
        facts = dict(title="Coal Tower", sub="", keep=False, can_youtube=True, on_keep=None, on_menu=None, on_youtube=None,
                     info=dict(head="Runde", rows=list(rows), role="killer"))
        win = qt_clip.ClipWindow(path, [], str(tmp_path), player_only=True, on_step=lambda d: None, on_close=lambda: None, facts=facts)
        part = PlayerSplit()
        part.setAttribute(Qt.WA_DontShowOnScreen)
        part.setStyleSheet(qt_theme.stylesheet(True, zoom))
        for content in (None, win):
            card = QWidget()
            lay = QVBoxLayout(card)
            lay.setContentsMargins(0, 0, 0, 0)
            card.content = content
            if content is not None:
                lay.addWidget(content)
            part.add(card)
        made.append((part, win))
        part.resize(1440, 1130)
        part.show()
        end = time.monotonic() + 40
        while time.monotonic() < end and not win.timeline.duration > 50:
            qapp.processEvents()
        part.settle = lambda: [qapp.processEvents() for _i in range(6)]
        part.settle()
        return part, win
    yield go
    for part, win in made:
        win.close()
        part.close()
    qt_theme.set_dark(*old)


def _spare(part, win):
    """px between the end of the player's card and the end of the page."""
    return part.height() - part.cards[1].height()


@needs_ffmpeg
def test_the_room_under_the_player_is_used_and_the_picture_keeps_its_size(shown):
    part, win = shown()
    known = win.look.known
    assert part.beside() and known.isVisible() and _spare(part, win) == 0
    pic = win.preview.height()
    from test_layout_items import _listed
    assert not [x for x in _listed() if x.widget() is not None and win.isAncestorOf(x.widget())]       # (the rare crash, qt_layouts.forget_items)
    assert [known.events.item(i).text() for i in range(4)][0].startswith("00:12") and known.events.count() == 4
    part.resize(1440, part.height() - known.height())         # just not enough any more: the video goes first
    part.settle()
    assert part.beside() and not known.isVisible() and win.preview.height() == pic
    part.resize(3180, 1180)
    part.settle()
    assert part.beside() and not known.isVisible()            # a whole wide screen: the picture has all the height
    part.resize(560, 480)
    part.settle()
    assert not part.beside() and not known.isVisible()
    part.resize(1440, 1130)
    part.settle()
    assert known.isVisible() and win.preview.height() == pic


@needs_ffmpeg
def test_nothing_known_leaves_the_page_as_it_was(shown):
    part, win = shown(rows=(), game=())
    assert part.beside() and not win.look.known.isVisible() and _spare(part, win) > 200


@needs_ffmpeg
def test_another_round_moves_nothing(shown):
    part, win = shown()
    places = lambda: [part.cards[1].geometry().getRect(), win.look.known.geometry().getRect(), win.preview.geometry().getRect()]      # noqa: E731
    first = places()
    for rows in ((("Dauer", "1"),), (("Perks", "Ein langes Wort · " * 40),) * 12):
        win.set_facts({**win.look.facts, "info": dict(head="Runde", rows=list(rows), role="")})
        part.settle()
        assert places() == first


@needs_ffmpeg
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_every_word_of_it_fits(shown, zoom):
    from PySide6.QtWidgets import QLabel
    from layoutfit import misfits
    rows = [("Bloodpoints", "31k"), ("Punkte", "Brutalität 7.4k · Hinterlist 5.2k · Jäger 8.0k · Opferung MAX")] * 5
    part, win = shown(rows=rows, zoom=zoom)
    known = win.look.known
    for width in (1000, 1200, 1440, 1700):
        part.resize(width, 1300)
        part.settle()
        assert known.isVisible() and misfits(known.facts) == [], width
        values = [w for w in known.facts.findChildren(QLabel) if w.isVisible() and w.height() > 5]
        assert len(values) == 2 * len(rows), width
        assert known.area.horizontalScrollBar().maximum() == 0 and known.facts.width() <= known.area.viewport().width()
        assert known.facts.height() >= known.facts.layout().totalHeightForWidth(known.facts.width()) - 1
        assert known.rect().contains(known.right.geometry()) and not known.left.geometry().intersects(known.right.geometry())


def test_new_columns_have_their_places_at_once():
    """Built while the events go away and the facts get their width: they lay over each other, or were cut off without a bar."""
    from fogscout import qt_theme, qt_window
    from fogscout.qt_recpage import RoundInfo
    qapp, old = qt_window.application(), (qt_theme.current_dark(), qt_theme.current_zoom())
    try:
        qt_theme.set_dark(True, 1.5)
        k = RoundInfo(lambda t: None)
        k.setStyleSheet(qt_theme.stylesheet(True, 1.5))
        rows = [("Dauer", "Ein paar Worte mehr als sonst " * 3)] * 12
        k.show_facts("Runde", rows)
        k.show_events([(1.0, "hit", "Treffer", "Du")])
        k.resize(989, 280)
        k.show()
        for _i in range(6):
            qapp.processEvents()
        assert k.facts._cols == 1 and k.area.verticalScrollBar().maximum() > 0
        k.show_events([])
        k.show_facts("Runde", rows[:5])
        assert k.facts.layout().totalHeightForWidth(900) > 0              # it does not count itself as empty
        for _i in range(6):
            qapp.processEvents()
        a, b = (k.facts._lay.itemAt(i).widget().geometry() for i in (0, 1))
        assert k.facts._cols == 2 and a.right() < b.left() and b.right() <= k.facts.width()
        k.close()
    finally:
        qt_theme.set_dark(*old)


@needs_ffmpeg
def test_a_click_on_an_event_goes_there_in_the_video(shown, monkeypatch):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    part, win = shown()
    events, went = win.look.known.events, []
    monkeypatch.setattr(win, "show_at", went.append)
    win.play_btn.setFocusPolicy(Qt.StrongFocus)
    win.play_btn.setFocus()
    QTest.mouseClick(events.viewport(), Qt.LeftButton, Qt.NoModifier, events.visualItemRect(events.item(2)).center())
    assert went == [55.0 - roundreport.LEAD_S] and part.focusWidget() is not events         # the player keeps its keys
    went.clear()
    events.setFocus(Qt.TabFocusReason)
    events.setCurrentRow(0)
    QTest.keyClick(events, Qt.Key_Down)
    QTest.keyClick(events, Qt.Key_Return)
    assert went == [31.0 - roundreport.LEAD_S]
    heard = []
    monkeypatch.setattr(win, "keyPressEvent", lambda e: heard.append(e.key()))
    QTest.keyClick(events, Qt.Key_Space)
    assert went == [31.0 - roundreport.LEAD_S] and events.currentRow() == 1
    went.clear()
    QTest.mouseClick(events.viewport(), Qt.LeftButton, Qt.NoModifier, events.visualItemRect(events.item(0)).center())
    events.show_lines([(2.0, "hit", "Treffer", "")])
    QTest.mouseClick(events.viewport(), Qt.LeftButton, Qt.NoModifier, events.visualItemRect(events.item(0)).center())
    assert went == [12.0 - roundreport.LEAD_S, 0.0]           # never before the beginning


@needs_ffmpeg
def test_a_new_player_stands_where_the_old_one_stood_from_its_first_moment_on(shown, tmp_path):
    """Another recording builds another player: it was laid out once without what is known of its round, so the picture was
    higher for a moment and the strip and the buttons lower. ``qt_pages.HostView`` is the App's way."""
    from PySide6.QtCore import QEvent, QObject, QPoint, Qt
    from PySide6.QtWidgets import QApplication
    from fogscout import qt_clip, qt_theme
    from fogscout.qt_pages import HostView
    from fogscout.qt_recpage import PlayerSplit
    _part, first = shown()
    part, seen, stood = PlayerSplit(), [], None
    part.setAttribute(Qt.WA_DontShowOnScreen)
    part.setStyleSheet(qt_theme.stylesheet(True, 1.0))
    for _i in range(2):
        part.add(HostView())
    part.resize(1440, 1130)
    part.show()

    def places(win):
        return [(w.mapTo(part, QPoint(0, 0)).y(), w.height()) for w in (win.preview, win.timeline, win.play_btn)]

    class See(QObject):
        def eventFilter(self, _w, e):
            if e.type() in (QEvent.Resize, QEvent.Move) and self.win.isVisible():
                seen.append((self.win.preview.height(), self.win.timeline.mapTo(part, QPoint(0, 0)).y()))
            return False
    try:
        for i in range(3):
            win = qt_clip.ClipWindow(first.path, [], str(tmp_path), player_only=True, on_step=lambda d: None, on_close=lambda: None,
                                     facts={**first.look.facts, "title": f"Runde {i}"}, parent=part.cards[1])
            see = See(win)
            see.win = win
            seen.clear()
            if i:
                win.preview.installEventFilter(see)
                win.timeline.installEventFilter(see)
            part.cards[1].set_content(win)
            if i:
                assert win.look.known.isVisible() and places(win) == stood                     # before anything can be painted
            end = time.monotonic() + 40
            while time.monotonic() < end and not win.timeline.duration > 50:
                QApplication.processEvents()
            for _i in range(6):
                QApplication.processEvents()
            stood = places(win)
            assert set(seen) <= {(stood[0][1], stood[1][0])}, i
    finally:
        part.cards[1].set_content(None)
        part.close()
