"""FSC-0047: which round an official match belongs to and how the statistics show it. The desk (statistics without a
window, real files) is the one of test_match_only. All data invented."""
import sys
import time
import types

import pytest

import test_match_only as base
from fogscout import history, mapprofile, official, overview, records, roundexport
from fogscout.catalog import round_map
from fogscout.official import Player
from test_match_only import COAL, FIRST, SQUARE, T0, match, only_of, rnd, starts

catalog, desk, german = base.catalog, base.desk, base.german           # its fixtures


# ------------------------------------------------------------------ which round has the match
def _lost(d, t, map_id=COAL):
    history.append_lost(d._hist_path(), t, base.NAMES[map_id], "x", map_id=map_id)


@pytest.mark.parametrize("late", [-60, 0, 45, 90])
def test_the_complete_round_has_the_match_and_not_the_lost_one_beside_it(desk, late):
    d = desk([FIRST, rnd(T0 + late, 555)], [match(T0)])
    _lost(d, T0 + 38)
    j = d._joined()
    assert starts(j.rounds) == [-86400, late] and j.rescued == [] and only_of(j) == []
    assert [j.off[id(r)].t for r in j.rounds if id(r) in j.off] == [T0]


@pytest.mark.parametrize("t, map_id", [(-61, COAL), (45, SQUARE), (-5000, COAL)])
def test_a_round_that_does_not_fit_leaves_the_match_to_the_lost_one(desk, t, map_id):
    d = desk([FIRST, rnd(T0 + t, 30, map_id)], [match(T0)])
    _lost(d, T0 + 38)
    j = d._joined()
    assert starts(j.rescued) == [38] and starts(j.rounds) == sorted([-86400, t, 38])


def test_a_round_after_the_end_of_the_match_does_not_get_it(desk):
    d = desk([FIRST, rnd(T0 + 85, 300)], [match(T0, 70)])
    _lost(d, T0 + 20)
    j = d._joined()
    assert starts(j.rounds) == [-86400, 0, 85] and starts(only_of(j)) == [0]


def test_two_lost_rounds_and_two_complete_ones_each_have_their_own(desk):
    d = desk([FIRST, rnd(T0 + 50, 500), rnd(T0 + 1050, 500)], [match(T0), match(T0 + 1000)])
    _lost(d, T0 + 38)
    _lost(d, T0 + 1038)
    j = d._joined()
    assert starts(j.rounds) == [-86400, 50, 1050] and len(j.off) == 2


def test_an_end_noticed_late_does_not_hide_the_next_match(desk):
    d = desk([FIRST, rnd(T0 + 38, 663)], [match(T0), match(T0 + 700, map_id=SQUARE)])
    j = d._joined()
    assert starts(j.rounds) == [-86400, 38, 700] and j.overlapped == []


def test_a_round_without_a_match_still_covers_what_it_covers(desk):
    j = desk([FIRST, rnd(T0 + 500, 663)], [match(T0 + 700, map_id=SQUARE)])._joined()
    assert starts(j.rounds) == [-86400, 500] and len(j.overlapped) == 1


# ------------------------------------------------------------------ what a match says
def test_an_opponent_without_a_role_makes_the_result_unknown_and_not_smaller(desk):
    known = [Player(role="survivor", character="A", status="ESCAPED")]
    m = match(T0, opp=known + [Player(character=c, status="SACRIFICED") for c in "BCD"])
    assert official.kills(m) is None and records.result(rnd(T0), m) is None
    assert official.kills(match(T0, opp=known * 2)) == 0                 # another mode has other groups
    j = desk([FIRST], [m])._joined()
    assert starts(only_of(j)) == [0]                                     # the round counts


# ------------------------------------------------------------------ rounds without a map
def test_the_average_of_clean_games_leaves_out_what_has_no_result():
    m = match(T0, role="killer", kills=2)
    whole = official.parse({"format": official.FORMAT, "script": 5, "matches": [m]}, T0 + 9e4)[0][0] if isinstance(m, dict) else m
    assert len(official.clean_kills([(None, whole)])) == 1
    import dataclasses
    part = dataclasses.replace(whole, opp=[whole.opp[0], *(dataclasses.replace(p, role="") for p in whole.opp[1:])])
    assert official.kills(part) is None and official.clean_kills([(None, part)]) == []


def test_the_filter_for_rounds_without_a_map_shows_those(desk):
    d = desk([FIRST], [match(T0, map=""), match(T0 + 1000, map_id=SQUARE)])
    d.stats_map_var = base._Var()
    d.render()
    assert dict(d._stats_maps_f)[""] == "Unbekannte Map"
    d.stats_map_var.set("Unbekannte Map")
    c = d.render()
    assert starts(c.rounds) == [0] and d.stats_map_var.get() == "Unbekannte Map"
    rounds = d._joined().rounds
    assert starts(history.select(rounds, map_label="")) == [0] and len(history.select(rounds)) == 3
    assert starts(roundexport.select(rounds, roundexport.Filter(map_label=""))) == [0]
    assert len(roundexport.select(rounds, roundexport.Filter())) == 3
    assert round_map("") == "Unbekannte Map" and round_map("Some Own Map") == "Some Own Map"
    d.stats_map_var.set("Alle Maps")
    d.render()
    d._stats_part_last(d._stats_ctx)
    assert "Unbekannte Map" in d.stats_last.item(repr(T0), "values")


# ------------------------------------------------------------------ days
def _app(j):
    return types.SimpleNamespace(_joined=lambda: j, _role_name=lambda r: r, _official_result=lambda *_a: "–")


def test_the_charts_begin_at_midnight_also_when_the_clocks_change(desk, monkeypatch):
    """29 days of 24 hours before today's midnight are not a midnight then: an hour of the first day was missing."""
    now = time.mktime((2026, 11, 16, 12, 0, 0, 0, 0, -1))
    real = history.period_start
    first = real("day", now) - 29 * 86400 - 3600
    monkeypatch.setattr(history, "period_start", lambda p, n: first if p == "30d" else real(p, n))
    j = desk([rnd(first - 60), rnd(first + 60), rnd(now - 60)])._joined()
    assert overview.charts(_app(j), now).roles == [("killer", 2, "")]


def test_a_day_to_come_is_not_counted_as_today(desk):
    now = time.mktime((2026, 11, 16, 12, 0, 0, 0, 0, -1))
    j = desk([rnd(now - 60), rnd(now - 86400), rnd(now + 2 * 86400), rnd(now + 400 * 86400)])._joined()
    bars = overview.days(_app(j), now)["rounds"]["bars"]
    assert [b[0] for b in bars[-2:]] == [1, 1] and sum(b[0] or 0 for b in bars) == 2


# ------------------------------------------------------------------ streaks
def test_a_custom_game_neither_extends_nor_breaks_a_streak():
    off = {}

    def played(i, kills, **kw):
        r = rnd(T0 + i * 1000, **kw)
        off[id(r)] = match(T0 + i * 1000, kills=kills, custom=r.custom)
        return r
    rounds = [played(0, 4), played(1, 4, custom=True), played(2, 0, custom=True), played(3, 4), played(4, 4, farming=True)]
    s = records.role_streak(rounds, off, "killer", "The Nurse")
    assert (s.best, s.current, s.rounds) == (2, 2, 2)
    tiles = {t.title: t for t in records.tiles(rounds, [(r, off[id(r)]) for r in rounds])}
    assert tiles["Sieg-Serie (Killer)"].value == tiles["Beste Serie mit einem Killer"].value == "2"


def test_a_custom_escape_is_none_of_the_streak():
    pairs = [(rnd(T0 + i, role="survivor", custom=i == 1), match(T0 + i, role="survivor", escaped=True, custom=i == 1))
             for i in range(3)]
    assert {t.title: t.value for t in records.tiles([r for r, _m in pairs], pairs)}["Entkommen-Serie"] == "2"


def test_the_best_streak_is_the_first_of_the_longest():
    hits = [None, True, False, True, True, None, False, True, True, False]
    items = [(float(t), h) for t, h in enumerate(hits)]
    assert records.streak_rounds(items[::-1]) == [3.0, 4.0]
    assert records.streak_rounds([]) == records.streak_rounds([(1.0, False), (2.0, None)]) == []
    assert records.streak_rounds([(2.0, True), (1.0, True)]) == [1.0, 2.0]


def test_a_long_streak_is_copied_once():
    """Counted, not timed: the items in the lists it holds from line to line – copying the run with every round made
    them grow with the square of the rounds."""
    n, made, seen = 400, [0], {}

    def trace(frame, _event, _arg):
        if frame.f_code is not records.streak_rounds.__code__:
            return None
        for v in frame.f_locals.values():
            if isinstance(v, list) and seen.get(id(v)) is not v:
                seen[id(v)] = v                                          # kept: an id is never used twice
                made[0] += len(v)
        return trace
    before = sys.gettrace()
    sys.settrace(trace)
    try:
        best = records.streak_rounds([(float(t), True) for t in range(n)])
    finally:
        sys.settrace(before)
    assert len(best) == n and made[0] <= 5 * n


# ------------------------------------------------------------------ from match data alone: said everywhere
def test_the_profile_of_a_map_marks_rounds_from_match_data_alone(desk):
    j = desk([rnd(T0 - 900)], [match(T0), match(T0 + 900, role="survivor", escaped=True)])._joined()
    who = [row[1] for row in mapprofile.build(j.rounds, j.off).recent]
    assert who == ["Survivor · nur Match-Daten", "The Nurse · nur Match-Daten", "The Nurse"]


def test_the_line_about_the_last_round_here_marks_it_too(desk):
    d = desk([rnd(T0 - 900)])
    assert not any("nur Match-Daten" in t for t in d._last_round_texts(COAL))
    d.export(match(T0, kills=4))
    own, only = d._last_round_texts(COAL, T0 - 1), d._last_round_texts(COAL)
    assert only[0].endswith("4K · nur Match-Daten") and "nur Match-Daten" not in own[0]
    assert only[0] in only[1:] and max(map(len, only)) == max(map(len, own))   # as wide before as after
