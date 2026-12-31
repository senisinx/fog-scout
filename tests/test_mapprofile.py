"""1.57.205 (user: "Map-Profil"): the own record on the chosen map of the maps page (mapprofile.py) – and the tiles'
line, which counts the same rounds per layout (the stored label is English, the shown one is not)."""
import os
import queue
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import i18n, mapprofile, official  # noqa: E402
from fogscout.catalog import MapEntry  # noqa: E402
from fogscout.dashboard import rounds_target  # noqa: E402
from fogscout.history import Round  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _round(t, map_id="coal", label="Coal Tower", role="killer", killer="The Nurse", seconds=600.0, **more):
    return Round(t=float(t), seconds=seconds, map_id=map_id, map=label, role=role,
                 killer=killer if role == "killer" else "", **more)


def _killer_match(t, kills):
    states = ["sacrificed"] * kills + ["escaped"] * (4 - kills)
    return official.Match(t=float(t), map="x", role="killer",
                          opp=[official.Player(role="survivor", status=s) for s in states])


def _survivor_match(t, escaped):
    return official.Match(t=float(t), map="x", role="survivor", status="escaped" if escaped else "sacrificed")


def _maps(**extra):
    maps = {"coal": MapEntry("coal", "MacMillan", {"en": "Coal Tower", "de": "Kohlelager"},
                             {1: "Coal Tower.webp", 2: "Coal Tower II.webp"}),
            "pit": MapEntry("pit", "MacMillan", {"en": "Suffocation Pit"}, {1: "Suffocation Pit.webp"}),
            "dark": MapEntry("dark", "Nowhere", {"en": "No Picture"}, {1: None})}
    maps.update(extra)
    return maps


# ---------------------------------------------------------------- which layout a round counts for
def test_each_normal_round_counts_once_for_the_layout_of_its_english_label():
    rounds = [_round(1, label="Coal Tower I"), _round(2, label="Coal Tower II"), _round(3, label="Coal Tower II"),
              _round(4, label="Coal Tower"),                   # saved before a second layout existed
              _round(5, map_id="", label="Suffocation Pit"),   # a line from before 1.35: found by its label
              _round(6, map_id="pit", label="Suffocation Pit"),
              _round(7, label="Coal Tower I", custom=True), _round(8, label="Coal Tower I", farming=True),
              _round(9, map_id="dark", label="No Picture"),    # no tile shows it
              _round(10, map_id="gone", label="Gone")]
    groups = mapprofile.by_layout(rounds, _maps())
    assert {k: [r.t for r in v] for k, v in groups.items()} == {("coal", 1): [1.0, 4.0], ("coal", 2): [2.0, 3.0],
                                                                ("pit", 1): [5.0, 6.0]}
    counted = [r for v in groups.values() for r in v]
    assert len(counted) == len({id(r) for r in counted}) == 6     # each round once: the sum over the layouts


def test_an_old_round_goes_to_the_first_layout_with_a_picture():
    """The round was saved as "X" while the map had one layout; an own picture made a second one since ("X I",
    "X II" – label() names the layout only when there are two). Before 1.57.205 such a round counted nowhere."""
    maps = _maps(own=MapEntry("own", "Mine", {"en": "Own Map"}, {1: None, 2: "user_maps/own.webp"}))
    groups = mapprofile.by_layout([_round(1, map_id="own", label="Own Map"),
                                   _round(2, map_id="own", label="Own Map I")], maps)   # layout I has no picture
    assert {k: len(v) for k, v in groups.items()} == {("own", 2): 2}


# ---------------------------------------------------------------- the profile of one layout
def test_a_layout_never_played_has_an_empty_profile():
    p = mapprofile.build([], {})
    assert p.rounds == 0 and p.tiles == [] and p.killers == [] and p.recent == []


def test_the_profile_counts_its_rounds_and_makes_up_no_result():
    rounds = [_round(1000), _round(5000, role="survivor", seconds=300.0)]
    p = mapprofile.build(rounds, {})
    assert p.rounds == 2
    runden, kills, escaped, length = p.tiles
    assert runden.value == "2" and runden.sub == "1 als Killer · 1 als Survivor"
    assert runden.open == rounds_target([1000.0, 5000.0])          # a click shows exactly these rounds
    assert kills.value == "–" and kills.sub == "noch kein Ergebnis"   # no official match: no result is made up
    assert escaped.value == "–"
    assert length.value == "07:30" and length.sub.startswith("zuletzt am ")


def test_results_come_from_the_official_matches_and_the_last_column_from_the_app():
    rounds = [_round(1000), _round(2000), _round(3000, killer="The Wraith"), _round(4000, role="survivor"),
              _round(5000, role="survivor"), _round(6000, verdict="L")]   # the last one has no match
    off = {id(rounds[0]): _killer_match(1000, 4), id(rounds[1]): _killer_match(2000, 2),
           id(rounds[2]): _killer_match(3000, 3), id(rounds[3]): _survivor_match(4000, True),
           id(rounds[4]): _survivor_match(5000, False)}
    seen = []

    def result(m, r):
        seen.append((m, r))
        return "?" if m is None else "x"
    p = mapprofile.build(rounds, off, killer_name=lambda k: k.replace("The ", ""), result=result)
    _runden, kills, escaped, _length = p.tiles
    assert kills.value == "3.0" and kills.sub == "3 Runden · 1× 4K" and kills.frac == 0.75
    assert escaped.value == "50%" and escaped.sub == "2 Runden" and escaped.frac == 0.5
    assert p.killers == [("Nurse", "3 Runden", "Ø 3.0 Kills"), ("Wraith", "1 Runden", "Ø 3.0 Kills")]
    assert [r[1:3] for r in p.recent] == [("Nurse", "?"), ("Survivor", "x"), ("Survivor", "x"), ("Wraith", "x"),
                                          ("Nurse", "x")]            # newest first, RECENT_KEPT of them
    assert seen[0] == (None, rounds[5])                              # the round goes along (own result by hand)


def test_the_lists_are_capped():
    killers = ["The Nurse", "The Wraith", "The Trapper", "The Spirit", "The Blight", "The Hag"]
    rounds = [_round(1000 * i, killer=killers[i % len(killers)]) for i in range(1, 300)]
    p = mapprofile.build(rounds, {})
    assert len(p.killers) == mapprofile.KILLERS_KEPT and len(p.recent) == mapprofile.RECENT_KEPT
    assert len(p.tiles[0].open.split(",")) == mapprofile.OPEN_MAX


# ---------------------------------------------------------------- the app: tiles and profile, German window
@pytest.fixture
def german():
    before = i18n.current()
    i18n.set_language("de")
    yield
    i18n.set_language(before)


def _shell(rounds, off=None):
    pytest.importorskip("PySide6")
    from fogscout.app_qt import QtShell
    from fogscout.app_stats import StatsTab
    from fogscout.catalog import Catalog

    class Shell:
        _qt_marks = QtShell._qt_marks
        _qt_map_items = QtShell._qt_map_items
        _qt_search_text = QtShell._qt_search_text
        _qt_layout_rounds = getattr(QtShell, "_qt_layout_rounds", None)
        _qt_map_profile = getattr(QtShell, "_qt_map_profile", None)
        _official_result = StatsTab._official_result

        def _joined(self):
            return self.j
    s = Shell()
    s.catalog = Catalog(ROOT)
    s.settings = {"overlay": {}}
    s.j = types.SimpleNamespace(rounds=rounds, off=off or {})
    return s


def _coal_rounds():
    return [_round(1, map_id="coal-tower", label="Coal Tower I"), _round(2, map_id="coal-tower", label="Coal Tower I"),
            _round(3, map_id="coal-tower", label="Coal Tower II"), _round(4, map_id="coal-tower", label="Coal Tower"),
            _round(5, map_id="coal-tower", label="Coal Tower I", custom=True)]


def test_the_tiles_count_the_rounds_in_a_german_window(german):
    """Before 1.57.205 the tiles matched the stored (English) label with the shown one – "Kohlelager I" – and showed
    no rounds in any window but an English one."""
    s = _shell(_coal_rounds())
    items = [it for it in s._qt_map_items(search=False) if it[2] == "coal-tower"]
    assert [label for _r, label, _m, _v in items] == ["Kohlelager I", "Kohlelager II"]
    marks = s._qt_marks(items)
    assert marks[("coal-tower", 1)][0] == "3 Runden" and marks[("coal-tower", 2)][0] == "1 Runden"


def test_tile_and_profile_show_the_same_rounds(german):
    rounds = _coal_rounds()
    s = _shell(rounds, {id(rounds[0]): _killer_match(1, 3)})
    items = [it for it in s._qt_map_items(search=False) if it[2] == "coal-tower"]
    marks = s._qt_marks(items)
    for v, n in ((1, 3), (2, 1)):
        prof = s._qt_map_profile("coal-tower", v)
        assert prof.rounds == n and marks[("coal-tower", v)][0].startswith(f"{n} Runden")
    assert marks[("coal-tower", 1)][0] == "3 Runden · Ø 3.0 Kills"
    assert s._qt_map_profile("coal-tower", 1).tiles[1].value == "3.0"
    assert marks[("coal-tower", 1)][3] == ""                          # the detail pane: own values only (none)


def test_the_profile_is_built_once_per_state_of_the_history(german):
    s = _shell(_coal_rounds())
    first = s._qt_map_profile("coal-tower", 1)
    assert s._qt_map_profile("coal-tower", 1) is first                 # the same object: the page does nothing
    s.j = types.SimpleNamespace(rounds=_coal_rounds() + [_round(9, map_id="coal-tower", label="Coal Tower I")], off={})
    again = s._qt_map_profile("coal-tower", 1)
    assert again is not first and again.rounds == 4                    # a new round: the profile follows


# ---------------------------------------------------------------- the maps page
@pytest.fixture
def page():
    pytest.importorskip("PySide6")
    import shiboken6
    from fogscout import qt_window
    qapp = qt_window.application()
    posted = queue.Queue()
    p = qt_window.MapsPage(lambda a, arg=None: posted.put((a, arg)))
    p.posted = posted
    p.qapp = qapp
    yield p
    if shiboken6.isValid(p):
        p.hide()
        shiboken6.delete(p)
    qapp.processEvents()


def _texts(lines):
    return [[w.full_text() for w in line] for line in lines if not line[0].isHidden()]


def _click(widget):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    pos = QPointF(5, 5)
    return QMouseEvent(QEvent.MouseButtonRelease, pos, pos, Qt.LeftButton, Qt.LeftButton, Qt.NoModifier)


def test_the_chosen_map_carries_its_profile(page):
    rounds = [_round(1000), _round(2000, role="survivor")]
    prof = mapprofile.build(rounds, {id(rounds[0]): _killer_match(1000, 4)}, result=lambda m, r: "4K" if m else "–")
    page.resize(1100, 700)
    page.show()
    page.open_big(("coal", 1))
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, "", prof))
    page.qapp.processEvents()
    assert page.p_stats.isVisible() and page.p_empty.isHidden()
    assert [b.value.text() for b in page.p_tiles] == ["2", "4.0", "–", "10:00"]
    assert _texts(page.p_killers) == [["The Nurse", "1 Runden", "Ø 4.0 Kills"]]
    assert [line[1:3] for line in _texts(page.p_recent)] == [["Survivor", "–"], ["The Nurse", "4K"]]
    while not page.posted.empty():
        page.posted.get_nowait()
    page.p_tiles[0].mouseReleaseEvent(_click(page.p_tiles[0]))          # „Runden“ opens these rounds in the statistics
    assert page.posted.get_nowait() == ("tile_open", rounds_target([1000.0, 2000.0]))
    sa = page.p_scroll
    assert sa.horizontalScrollBar().maximum() == 0                       # nothing wider than the pane


@pytest.mark.parametrize("width", [560, 860, 1100, 1700])
def test_how_the_last_rounds_ended_is_never_cut_off(page, width):
    """Test round 1.65: "probably escaped" ended in dots beside the role."""
    rounds = [_round(1000), _round(2000, role="survivor")]
    prof = mapprofile.build(rounds, {}, result=lambda m, r: "vermutlich entkommen")
    page.resize(width, 700)
    page.show()
    page.open_big(("coal", 1))
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, "", prof))
    page.qapp.processEvents()
    seen = [line[2] for line in page.p_recent if not line[2].isHidden()]
    assert len(seen) == 2 and all(w.text() == w.full_text() == "vermutlich entkommen" for w in seen)
    assert all(line[2].y() >= line[1].geometry().bottom() for line in page.p_recent[:2])


def test_the_same_profile_again_changes_nothing(page, monkeypatch):
    prof = mapprofile.build([_round(1000)], {})
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, "", prof))
    calls = []
    monkeypatch.setattr(page.p_tiles[0], "show_fact", lambda t: calls.append(t))
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, "", mapprofile.build([_round(1000)], {})))
    assert calls == []                                                   # equal content: the page does nothing


def test_a_map_without_rounds_says_so_and_a_preview_without_profile_still_works(page):
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, "", mapprofile.Profile()))
    assert page.p_stats.isHidden() and not page.p_empty.isHidden()
    assert page.p_empty.text() == "Noch keine Runde auf dieser Map gespielt."
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, ""))   # six fields (no profile): nothing shown
    assert page.p_stats.isHidden() and page.p_empty.isHidden()


def test_the_profile_stands_beside_the_picture_only_in_a_wide_pane(page, monkeypatch):
    from PySide6.QtWidgets import QBoxLayout
    from fogscout import qt_maps, qt_theme
    monkeypatch.setattr(qt_theme, "_zoom", 1.0)                         # another test may have left 150 %
    page.show()
    page.open_big(("coal", 1))
    page.show_preview(("coal", 1, "Coal Tower", "MacMillan", None, "", mapprofile.build([_round(1)], {})))
    for width, beside in ((1100, False), (qt_maps.DETAIL_BESIDE - 10, True), (560, False)):
        page.resize(width, 700)
        page.qapp.processEvents()
        assert (page.p_media.direction() == QBoxLayout.LeftToRight) == beside, width
        assert page.p_pic.height() >= qt_maps.PIC_MIN_H                   # the picture is never squeezed
        assert page.p_scroll.horizontalScrollBar().maximum() == 0


def test_a_long_result_ends_in_dots_with_the_whole_text_as_tooltip(page):
    from PySide6.QtWidgets import QWidget
    from fogscout.qt_maps import ElideLabel
    holder = QWidget()                     # inside a parent: Windows keeps a window of its own at least 120 px wide
    w = ElideLabel()
    w.setParent(holder)
    w.set_full_text("Niederlage (von Hand)")
    holder.show()
    try:
        w.resize(40, 20)
        page.qapp.processEvents()
        assert w.text().endswith("…") and w.toolTip() == "Niederlage (von Hand)"
        w.resize(400, 20)
        page.qapp.processEvents()
        assert w.text() == "Niederlage (von Hand)" and w.toolTip() == ""
    finally:                               # closed also when a check fails: no window is left for the next tests
        holder.close()
        holder.deleteLater()
