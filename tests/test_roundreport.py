"""1.57.176: the round report – the course of a round as lanes, and where a moment is in the round's recording."""
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fogscout import roundreport  # noqa: E402
from fogscout.history import Round  # noqa: E402

EVENTS = [[10.0, "hit", 1], [20.0, "down", 1], [30.0, "hook", 1], [50.0, "unhook", 1], [70.0, "hit", 2],
          [90.0, "down", 2], [100.0, "hook", 2], [160.0, "gone", 2]]


def _round(**kw):
    d = dict(role="survivor", events=[list(e) for e in EVENTS], points=[[12.0, "boldness", 250, "CHASED"]])
    return Round(1000.0, 200.0, "coal", "Coal Tower", **{**d, **kw})


def test_a_round_becomes_lanes_and_a_missed_unhook_claims_no_time_on_the_hook():
    c = roundreport.course(_round())
    assert [n for n, *_r in c.rows] == ["Du", "Survivor 2", "Survivor 3", "Survivor 4"]
    assert c.rows[0][2] == [(30.0, 50.0)] and c.rows[1][2] == [(100.0, 160.0)] and c.rows[2][1:] == ([], [])
    assert c.points == [("Kühnheit", [(12.0, 250, "CHASED")])]
    assert roundreport.course(_round(role="killer")).rows[0][0] == "Survivor 1"          # a killer is not in the list
    assert roundreport.hooked([(5, "hook"), (60, "hook"), (70, "unhook")]) == [(5, 70)]              # two stages
    assert roundreport.hooked([(5, "hook"), (190, "hit"), (200, "gone")]) == []       # the unhook was missed: no end
    assert roundreport.hooked([(5, "hook")]) == []
    assert roundreport.course(_round(events=None, points=None)) is None
    only = roundreport.course(_round(events=None))
    assert only.rows == [] and only.points and roundreport.tiles(_round(events=None)) == []


def test_the_first_events_and_the_table_rows():
    r = _round()
    assert [(t.value, t.sub) for t in roundreport.tiles(r)] == [("00:10", "2 erkannt"), ("00:20", "2 erkannt"),
                                                                ("00:30", "2 erkannt")]
    assert roundreport.lines(r)[0] == (10.0, "Treffer", "Du") and len(roundreport.lines(r)) == len(EVENTS)


def test_a_moment_is_found_in_the_recording_also_after_a_pause_and_with_a_lead():
    """The file's second = the round's + a shift that differs per recording (OBS started early, pre-roll) and gets
    smaller with a pause; a jump lands LEAD_S before the event."""
    game = [(t + 35.2, k, w) for t, k, w in EVENTS]
    assert roundreport.video_second(20.0, EVENTS, game) == pytest.approx(20 + 35.2 - roundreport.LEAD_S)
    assert roundreport.video_second(2.0, EVENTS, game, lead=0) == pytest.approx(37.2)              # before the first
    paused = [(t + 35.2 - (15 if t > 60 else 0), k, w) for t, k, w in EVENTS]
    assert roundreport.video_second(90.0, EVENTS, paused, lead=0) == pytest.approx(110.2)
    late = [(t - 25.0, k, w) for t, k, w in EVENTS if t > 25]                                       # started late
    assert roundreport.video_second(90.0, EVENTS, late, lead=0) == pytest.approx(65.0)
    assert roundreport.video_second(1.0, EVENTS, late, lead=0) == 0.0


def test_no_jump_is_guessed_when_the_lists_do_not_fit():
    assert roundreport.video_second(20.0, EVENTS, []) is None
    assert roundreport.video_second(20.0, None, [(1.0, "hit", 1)]) is None
    other = [(5.0, "gone", 4), (9.0, "gone", 3), (11.0, "hit", 1), (12.0, "hook", 4)]
    assert roundreport.video_second(20.0, EVENTS, other) is None
    growing = [(t * 2, k, w) for t, k, w in EVENTS]                                  # not one recording's clock
    assert roundreport.video_second(20.0, EVENTS, growing) is None


def test_the_jump_waits_for_its_recording_and_is_used_once():
    from fogscout.app_recordings import RecordingsTab
    a = types.SimpleNamespace(_rec_jump=(1000.0, 51.0))
    take = RecordingsTab._rec_jump_take
    assert take(a, types.SimpleNamespace(t=7.0)) is None and a._rec_jump            # the one marked before: not its
    assert take(a, types.SimpleNamespace(t=1000.0)) == 51.0
    assert take(a, types.SimpleNamespace(t=1000.0)) is None
    a._show_round_recording = lambda t: False                                       # hidden by the page's filters
    assert RecordingsTab._show_round_recording_at(a, 1000.0, 5) is False and a._rec_jump is None


def test_the_timeline_draws_and_a_click_names_its_second():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from fogscout.qt_app import application
    from fogscout.qt_views import CourseView
    app = application()
    sent = []
    v = CourseView("k", lambda what, value: sent.append((what, value)))
    v.show_state({"data": roundreport.course(_round()), "dark": True})
    v.resize(700, v.minimumHeight())
    v.show()
    app.processEvents()
    v.grab()
    assert len(v._hits) == len(EVENTS) + 1
    x, y, h, t, tip = next(q for q in v._hits if q[3] == 30.0)
    assert "Haken" in tip and "Du" in tip
    QTest.mouseClick(v, Qt.LeftButton, Qt.NoModifier, QPoint(round(x) + 2, round(y + h / 2)))
    assert sent == [("act", ("k", 30.0))]
    QTest.mouseClick(v, Qt.LeftButton, Qt.NoModifier, QPoint(2, 5))                   # on a name: nothing
    assert len(sent) == 1
    v.show_state({"data": None, "dark": True})
    assert v.isHidden()
    v.deleteLater()
