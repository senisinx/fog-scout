"""FSC-0026: an official match without a round of this program counts as a round – exactly once, in memory only, and
only where its data say something. All data invented."""
import datetime
import json
import os
import sys
import types
from unittest.mock import MagicMock

import pytest

from fogscout import (charts, config, dashboard, history, i18n, official, overview, pace, records,
                      roundexport, roundreport, statsclaude)
from fogscout.app_charts import ChartsCard
from fogscout.app_stats import StatsTab
from fogscout.app_sysinfo import SysInfo
from fogscout.catalog import Catalog
from fogscout.history import Round
from fogscout.official import Match, Player

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- names the implementation may choose otherwise: change them here only
DELETED = "rounds_deleted"             # setting: the rounds deleted by hand, whose match must not come back
DELETED_MAX = 500
ORIGIN = "origin"                      # key of the export column "Herkunft"
ONLY = "nur Match-Daten"
NOTE = "ohne Fog Scout gespielt"


def only_of(j) -> list:
    return j.match_only


def is_only(r) -> bool:
    return r.match_only


T0 = datetime.datetime(2026, 11, 16, 12, 0).timestamp()          # a Monday noon, local time
COAL, SQUARE = "coal-tower", "mothers-dwelling"
NAMES = {COAL: "Coal Tower", SQUARE: "Mother's Dwelling"}


@pytest.fixture(autouse=True)
def german():
    before = i18n.current()
    i18n.set_language("de")
    yield
    i18n.set_language(before)


@pytest.fixture(scope="module")
def catalog():
    return Catalog(ROOT)


def match(t, seconds=600.0, map_id=COAL, role="killer", kills=2, escaped=True, bp=20000, **kw):
    if role == "killer":
        kw.setdefault("character", "The Nurse")
        opp = [Player(role="survivor", character=f"S{i}", status="SACRIFICED" if i < (kills or 0) else "ESCAPED")
               for i in range(4)]
        if kills is None:
            opp = [Player(role="survivor", character=f"S{i}", status="") for i in range(4)]
        status = ""
    else:
        kw.setdefault("character", "Meg Thomas")
        opp = [Player(role="killer", character="The Blight")]
        status = "" if escaped is None else "ESCAPED" if escaped else "SACRIFICED"
    kw.setdefault("opp", opp)
    return Match(t=float(t), map=kw.pop("map", NAMES.get(map_id, map_id)), seconds=float(seconds), role=role,
                 status=status, bp=bp, **kw)


def rnd(t, seconds=600.0, map_id=COAL, role="killer", **kw):
    if role == "killer":
        kw.setdefault("killer", "The Nurse")
    return Round(float(t), float(seconds), map_id, NAMES[map_id], role=role, source="auto", **kw)


class _Settings(dict):
    locked = False                                     # settings.json cannot be written now
    file = None                                        # what it holds

    def set(self, key, value):
        self[key] = value

    def save(self):
        if not self.locked:
            self.file = json.loads(json.dumps(self))
        return not self.locked


class _Table:
    def __init__(self):
        self.rows, self.marked = {}, ()

    def get_children(self):
        return tuple(self.rows)

    def delete(self, *ids):
        for i in ids:
            del self.rows[i]

    def free_iid(self, iid):
        return iid

    def exists(self, iid):
        return iid in self.rows

    def insert(self, _parent, _where, iid, values):
        self.rows[iid] = values

    def item(self, iid, _what):
        return self.rows[iid]

    def selection(self):
        return self.marked

    def selection_set(self, ids=()):
        self.marked = tuple(ids)


class _Widget:
    state = "normal"

    def configure(self, state=None, **_kw):
        self.state = state or self.state

    def instate(self, want):
        return (self.state == "disabled") == (want == ["disabled"])


class _Var:
    text = ""

    def get(self):
        return self.text

    def set(self, text):
        self.text = text


class Desk(StatsTab):
    """The statistics without a window: real files, real join, real rows; every other widget is a dummy."""

    def __init__(self, folder, catalog, rounds=(), matches=(), **settings):
        self.folder, self.catalog, self.settings, self.logs = str(folder), catalog, _Settings(settings), []
        self.settings.setdefault("overlay", {})
        for r in rounds:
            history.append(self._hist_path(), r)
        self.export(*matches)
        for name in ("stats_last", "stats_recent", "stats_farm", "stats_regs"):
            setattr(self, name, _Table())
        for name in ("stats_delete_btn", "stats_round_killer_cb", "stats_round_killer_btn", "stats_round_map_cb",
                     "stats_round_map_btn", "stats_play_btn", "stats_report_btn"):
            setattr(self, name, _Widget())
        self.stats_role_btns = [_Widget(), _Widget()]
        self.off_sum_var, self.off_check_var = _Var(), _Var()
        self._stats_last_limit, self._stats_filter_key, self._stats_mode_want = 100, None, ""
        self._stats_regions = self._stats_killers = self._stats_maps_f = self._stats_modes = []
        self._stats_periods, self._stats_roles, self._stats_parts = [("all", "all")], [("all", "all")], {}
        self._stats_ctx, self._off_script = None, 0
        self._hist, self._queue = None, {}

    def __getattr__(self, name):                       # only what is not there: a dummy widget
        if name.startswith("__") or name in ("_joined_cache", "_joined_ahead", "_join_thread", "_join_thread_key",
                                             "_session_from", "_today_cache", "_today_last", "_recording_for",
                                             "_charts_cache", "_off_index", "_record_key", "_record_made_of"):
            raise AttributeError(name)
        value = self.__dict__[name] = MagicMock()
        return value

    def _hist_path(self):
        return os.path.join(self.folder, history.FILE)

    def _official_path(self):
        return os.path.join(self.folder, official.FILE)

    def export(self, *matches):
        if matches:
            official.merge(self._official_path(), list(matches))

    def _log(self, text, _cat="System"):
        self.logs.append(text)

    def _inform(self, _title, text):
        self.logs.append(text)

    def _report_once(self, _key, text):
        raise AssertionError(text)

    def _ask(self, *_a, **_k):
        return True

    def _farming_hidden(self):
        return False

    def _stats_render_tab(self, page=None):
        pass

    def render(self):
        self._stats_render_all()
        return self._stats_ctx

    def delete(self, *ts):
        self.render()
        self._stats_part_last(self._stats_ctx)
        self.stats_last.selection_set([repr(float(t)) for t in ts])
        assert all(self.stats_last.exists(i) for i in self.stats_last.selection())
        self._stats_role_buttons()
        assert self.stats_delete_btn.state == "normal"
        self._stats_delete_round()


@pytest.fixture
def desk(tmp_path, catalog):
    def make(rounds=(), matches=(), **settings):
        return Desk(tmp_path, catalog, rounds, matches, **settings)
    return make


def starts(rounds) -> list:
    return sorted(r.t - T0 for r in rounds)


FIRST = rnd(T0 - 86400)                 # yesterday: the program was in use before the matches below


# ------------------------------------------------------------------ 1. which match counts alone, and as what
def test_a_match_without_a_round_counts_once_with_what_the_page_knows(desk):
    d = desk([FIRST], [match(T0, 700, SQUARE), match(T0 + 1000, 500, role="survivor"),
                       match(T0 + 2000, 400, custom=True)])
    j = d._joined()
    a, b, c = only_of(j)
    assert len(j.rounds) == 4 and [is_only(r) for r in j.rounds] == [False, True, True, True]
    assert (a.t, a.seconds, a.map_id, a.role, a.killer, a.custom, a.farming) == \
        (T0, 700, SQUARE, "killer", "The Nurse", False, False)
    assert a.map == d.catalog.maps[SQUARE].label(1)
    assert b.map == d.catalog.maps[COAL].label(1) != "Coal Tower"           # the public layout, as correct_maps names it
    assert (b.role, b.killer) == ("survivor", "") and c.custom
    assert all(j.off[id(r)].t == r.t for r in only_of(j))
    assert all(getattr(a, k) is None for k in ("wait", "ping", "load", "est", "sys", "stalls", "balance", "chases",
                                               "events", "points", "hud", "verdict", "score"))
    assert a.region == ""


def test_killer_names_and_unknown_maps_follow_the_rules_of_tied_rounds(desk):
    from fogscout.textnorm import fold
    d = desk([FIRST], [match(T0, character="GRIZZLY"), match(T0 + 1000, map="A Map Of Tomorrow"),
                       match(T0 + 2000, character="The Newcomer"), match(T0 + 3000, character="Smudge")],
             killer_aliases={fold("GRIZZLY"): "The Hillbilly"})
    a, b, c, e = only_of(d._joined())
    assert a.killer == "The Hillbilly" and (b.map_id, b.map) == ("", "A Map Of Tomorrow")
    assert c.killer == "The Newcomer" and e.killer == ""          # not a killer's name: none, as for a tied round


def test_only_the_own_killer_is_taken_and_a_tied_round_keeps_its_lobby_reading(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0, character="Smudge"),
                                     match(T0 + 2000, role="survivor", character="The Newcomer")])
    tied, alone = d._joined().rounds[1:]
    assert (tied.killer, is_only(tied)) == ("The Nurse", False) and (alone.killer, is_only(alone)) == ("", True)


def test_only_a_farming_partner_makes_it_farming(desk):
    d = desk([FIRST], [match(T0), match(T0 + 1000, custom=True), match(T0 + 2000, role="survivor")],
             farming_opponents=["S1"], farming_region="ap-southeast-1")
    assert [r.farming for r in only_of(d._joined())] == [True, False, False]


FULL = {"Brutality": 10000, "Deviousness": 10000, "Hunter": 10000, "Sacrifice": 10000}


def _farming(rounds) -> list:
    return [r.farming for r in rounds]


def test_a_run_of_short_matches_against_the_same_characters_is_farming(desk):
    """Decision of the owner (TASK-003): with match data alone a run counts as farming at once. By farming_runs' own
    limits: three in a row, up to 240 s each, at most 900 s apart, at least two of the same survivors."""
    d = desk([FIRST], [match(T0 + i * 400, 240) for i in range(3)]
             + [match(T0 + 10000 + i * 400, 241) for i in range(3)]              # too long
             + [match(T0 + 20000 + i * 400, 200) for i in range(2)]              # only two
             + [match(T0 + 30000 + i * 1101, 200) for i in range(3)])            # the pause is too long
    assert _farming(only_of(d._joined())) == [True] * 3 + [False] * 8


def test_a_run_of_both_kinds_marks_the_matches_alone_only(desk):
    """The run is found over all rounds – own, rescued and from match data; an own round stays as it is."""
    d = desk([FIRST, rnd(T0 + 438, 162)], [match(T0 + i * 400, 200) for i in range(3)])
    history.append_lost(d._hist_path(), T0 + 838, "Coal Tower", "x", map_id=COAL)
    j = d._joined()
    assert [(is_only(r), r.farming) for r in j.rounds[1:]] == [(True, True), (False, False), (False, False)]
    assert j.short_runs == [] and d._stats_farm_candidates() == []       # two own rounds alone were never a run


def test_the_suggestions_for_own_rounds_stay_as_they_are(desk):
    """Own rounds are suggested and never marked; a match alone beside their run changes nothing about it."""
    own = [FIRST] + [rnd(T0 + i * 400 + 38, 162) for i in range(3)] + [rnd(T0 + 9038)]
    ms = [match(T0 + i * 400, 200) for i in range(3)] + [match(T0 + 9000, score=dict(FULL))]
    d = desk(own, ms)
    before = [r.t for r in d._stats_farm_candidates()]
    assert before == [r.t for r in own[1:]] and not any(_farming(d._joined().rounds))
    d.export(match(T0 + 1200, 200), match(T0 + 12000, score=dict(FULL)))
    j = d._joined()
    assert [r.t for r in d._stats_farm_candidates()] == before
    assert _farming(only_of(j)) == [True, True] and not any(_farming(r for r in j.rounds if not is_only(r)))


def test_full_scores_are_farming_and_a_custom_game_never_is(desk):
    d = desk([FIRST], [match(T0, score=dict(FULL)), match(T0 + 1000, score={**FULL, "Hunter": 9999}),
                       match(T0 + 2000, score=dict(FULL), custom=True)]
             + [match(T0 + 10000 + i * 400, 200, custom=True) for i in range(3)])
    assert _farming(only_of(d._joined())) == [True] + [False] * 5


def test_a_custom_game_is_no_part_of_a_run(desk):
    d = desk([FIRST], [match(T0 + i * 400, 200, custom=i == 1) for i in range(3)])
    assert _farming(only_of(d._joined())) == [False] * 3


def test_detected_farming_is_not_stored_and_its_waiting_time_stays_unknown(desk):
    d = desk([FIRST], [match(T0 + i * 400, 200) for i in range(3)])
    with open(d._hist_path(), "rb") as fh:
        before = fh.read()
    d.render()
    assert [d._wait_text(r) for r in only_of(d._joined())] == ["–"] * 3
    with open(d._hist_path(), "rb") as fh:
        assert fh.read() == before


def test_a_tied_match_counts_with_its_round_only(desk):
    """The detection rate (tied, candidates, rescued) stays as it is."""
    d = desk([rnd(T0 + 38, 560)], [match(T0), match(T0 + 1000)])
    j = d._joined()
    assert len(j.rounds) == 2 and starts(only_of(j)) == [1000]
    assert len(j.tied) == 1 and len(j.candidates) == 1 and j.rescued == []
    seen, missed = official.detection(j.matches, {id(m) for m in j.tied.values()}, T0 - 180)
    assert (len(seen), len(missed)) == (1, 1)
    assert j.overlapped == []                                    # tied is no overlap: the check says nothing of it


@pytest.mark.parametrize("seconds, counts", [(0, False), (59, False), (60, True)])
def test_a_match_shorter_than_a_round_does_not_count(desk, seconds, counts):
    assert len(only_of(desk([FIRST], [match(T0, seconds)])._joined())) == counts


@pytest.mark.parametrize("before, counts", [(181, False), (179, True)])
def test_matches_before_the_first_round_do_not_count(desk, before, counts):
    d = desk([rnd(T0, map_id=SQUARE)], [match(T0 - before, 100)])       # too far for link(), over before the round
    assert len(only_of(d._joined())) == counts


def test_without_any_round_no_match_counts(desk):
    j = desk((), [match(T0)])._joined()
    assert only_of(j) == [] and j.rounds == []


def test_a_lost_round_is_a_first_round_too(desk):
    d = desk()
    history.append_lost(d._hist_path(), T0 - 5000, "Coal Tower", "x", map_id=COAL)
    d.export(match(T0))
    assert starts(only_of(d._joined())) == [0]


@pytest.mark.parametrize("late, map_id", [(120, SQUARE), (200, COAL)])
def test_a_match_link_misses_does_not_count_beside_its_own_round(desk, late, map_id):
    d = desk([FIRST, rnd(T0 + late, 480, map_id)], [match(T0)])
    j = d._joined()
    assert not j.tied and len(j.rounds) == 2 and only_of(j) == []
    d._official_check_render()                                          # … and the check says how many
    lines = [x for x in d.off_check_var.text.splitlines() if "berschneide" in x]
    assert len(lines) == 1 and "1" in lines[0]


def test_an_old_script_is_told_with_the_link_first_and_a_newer_one_never(desk):
    """FSC-0094: the script on "main" may be newer than the program."""
    d = desk((), [match(T0)])
    path = os.path.join(os.path.dirname(official.__file__), official.SCRIPT)
    bundled = official.script_version(path)
    for version, told in ((bundled - 1, True), (bundled, False), (bundled + 1, False), (0, False)):
        d._off_script = version
        d._official_check_render()
        lines = [x for x in d.off_sum_var.text.splitlines() if "veraltet" in x]
        assert bool(lines) is told and all("Skript installieren" in x for x in lines), version


def test_only_a_real_overlap_counts_as_one(desk):
    """End and start on the same second do not overlap; a long round is seen behind a later short one."""
    d = desk([rnd(T0, 1000, SQUARE), rnd(T0 + 3000, 4000, SQUARE), rnd(T0 + 3500, 100, SQUARE)],
             [match(T0 + 1000, 2000), match(T0 + 5000, 300)])
    assert starts(only_of(d._joined())) == [1000]


def test_a_rescued_round_overlaps_too_and_a_false_one_does_not(desk):
    d = desk([rnd(T0 + 10038), rnd(T0 + 10300, 3000, SQUARE)],           # the second: seen in the middle of a match
             [match(T0, 900), match(T0 + 400, 300), match(T0 + 10000), match(T0 + 12000)])
    history.append_lost(d._hist_path(), T0 + 38, "Coal Tower", "x", map_id=COAL)
    j = d._joined()
    assert len(j.rescued) == 1 and len(j.phantoms) == 1
    assert starts(only_of(j)) == [12000]


def test_a_tied_lost_round_without_a_length_leaves_the_match_and_its_note_goes(desk):
    d = desk([FIRST], [match(T0, 70)])
    history.append_lost(d._hist_path(), T0 + 38, "Coal Tower", "x", map_id=COAL)
    j = d._joined()
    assert official.rescued_seconds(j.candidates[1], j.matches[0]) is None and len(j.tied) == 1
    assert starts(only_of(j)) == [0]
    assert not any("Nicht gezählt" in x for x in d.render().notes[0])
    history.append_lost(d._hist_path(), T0 + 9000, "Coal Tower", "x", map_id=COAL)       # another one: still said
    assert any("Nicht gezählt: 1 " in x for x in d.render().notes[0])


# ------------------------------------------------------------------ 2. never twice, never stored
@pytest.mark.parametrize("way", ["written", "lost", "restored"])
def test_a_round_that_comes_later_takes_the_place_of_its_match(desk, tmp_path, way):
    d = desk([FIRST], [match(T0), match(T0 + 2000)])
    assert len(d._joined().rounds) == 3
    late = rnd(T0 + 38, 560)
    if way == "written":
        history.append(d._hist_path(), late)
    elif way == "lost":
        history.append_lost(d._hist_path(), late.t, late.map, "x", map_id=COAL)
    else:
        other = tmp_path / "copy"
        other.mkdir()
        history.append(str(other / history.FILE), late)
        with open(other / history.FILE, encoding="utf-8") as fh, open(d._hist_path(), "a", encoding="utf-8") as out:
            out.write(fh.read())
    j = d._joined()
    assert len(j.rounds) == 3 and starts(only_of(j)) == [2000]


def test_an_export_that_comes_later_adds_only_what_was_missing(desk):
    d = desk([FIRST, rnd(T0 + 38, 560)])
    assert len(d._joined().rounds) == 2
    d.export(match(T0), match(T0 + 2000))
    d.export(match(T0), match(T0 + 2000))                                # the page's file once more
    assert len(d._joined().rounds) == 3


def test_nothing_of_it_is_stored(desk):
    d = desk([FIRST], [match(T0)])
    with open(d._hist_path(), "rb") as fh:
        before = fh.read()
    r = only_of(d._joined())[0]
    d.render()
    with open(d._hist_path(), "rb") as fh:
        assert fh.read() == before
    assert "match_only" not in json.loads(history._dump(r)) and not is_only(FIRST)
    history.set_role_many(d._hist_path(), [FIRST.t], "survivor")          # a correction writes the file anew
    assert len(history.load(d._hist_path())) == 1


def test_a_long_history_is_joined_without_looking_at_every_pair(tmp_path, catalog):
    """Rounds and matches apart from them: twice as many are about twice the work, not four times. Counted in lines of the
    program that ran – how long it takes says more about the PC."""
    def lines(count):
        folder = tmp_path / str(count)
        folder.mkdir()
        with open(folder / history.FILE, "w", encoding="utf-8") as fh:
            fh.writelines(history._dump(rnd(T0 + i * 2000 + 38, 500)) + "\n" for i in range(count))
        d = Desk(folder, catalog)
        official.write_kept(d._official_path(), [match(T0 + i * 2000 + 1000, 500) for i in range(count)], [])
        d._joined()
        os.utime(d._hist_path(), (1, 1))                                 # joined again, the lines are known
        ran = 0

        def count_line(_frame, event, _arg):
            nonlocal ran
            ran += event == "line"
            return count_line
        before = sys.gettrace()
        sys.settrace(count_line)
        try:
            j = d._joined()
        finally:
            sys.settrace(before)
        assert len(j.rounds) == 2 * count                                # none of them is tied
        return ran
    few, many = lines(400), lines(800)
    assert few > 400 and many < 2.5 * few, (few, many)


# ------------------------------------------------------------------ 3. evaluations that would be wrong
def _mixed(desk, farming=False):
    """Three own rounds with everything measured, one match alone (the same bloodpoints and length)."""
    own = [rnd(T0 + i * 2000 + 38, 560, wait=120.0, region="eu-central-1", ping=30.0, stalls=1, balance=100000,
               load=20.0, est=60.0, sys={"gpu_temp": 60.0, "gpu_temp_max": 70.0}, chases=[[0, 30.0]],
               events=[[50, "hit", 1], [70, "down", 1], [90, "hook", 1]]) for i in range(3)]
    d = desk(own, [match(T0 + i * 2000) for i in range(4)], farming_opponents=["S1"] if farming else [])
    j = d._joined()
    assert len(j.rounds) == 4 and len(only_of(j)) == 1
    mine = [r for r in j.rounds if not is_only(r)]
    return d, j, mine


@pytest.mark.parametrize("farming", [False, True])
def test_bloodpoints_per_hour_with_waiting_leave_it_out_all_others_count_it(desk, farming):
    d, j, mine = _mixed(desk, farming)
    whole, part = ([(r, j.off[id(r)]) for r in rs] for rs in (j.rounds, mine))
    a, b = dashboard.bp_rate(whole), dashboard.bp_rate(part)
    assert a.per_hour_waiting == pytest.approx(b.per_hour_waiting) == pytest.approx(60000 * 3600 / (1800 + 360))
    assert (a.rounds, a.bp, a.per_round) == (4, 80000, 20000) and a.per_hour == pytest.approx(80000 * 3600 / 2400)
    tiles = dashboard.bp_tiles(whole)
    assert "4 Runden" in tiles[0].sub and dict(dashboard.bp_rows(whole))["Alle"].rounds == 4


def test_only_matches_alone_have_no_rate_with_waiting_and_keep_the_other(desk):
    j = desk([FIRST], [match(T0)])._joined()
    b = dashboard.bp_rate([(r, j.off[id(r)]) for r in only_of(j)])
    assert b.per_hour_waiting is None and b.per_hour == pytest.approx(120000) and b.rounds == 1


def test_the_region_table_leaves_it_out_the_filter_without_region_shows_it(desk):
    _d, j, mine = _mixed(desk)
    assert history.per_region(j.rounds) == history.per_region(mine)
    assert [row[0] for row in history.per_region(j.rounds)] == ["eu-central-1"]
    assert history.select(j.rounds, region=history.NO_REGION) == only_of(j)
    own_without = rnd(T0)
    assert history.per_region([own_without])[0][:2] == (history.NO_REGION, 1)         # an own one stays


def test_its_waiting_time_is_unknown_not_instant(desk):
    d, j, _mine = _mixed(desk, farming=True)
    r = only_of(j)[0]
    names = roundexport.Names()
    assert r.farming and d._wait_text(r) == "–" and roundexport.cell("wait", r, j.off[id(r)], names) == ""
    own = rnd(T0, farming=True)
    assert d._wait_text(own) == roundexport.cell("wait", own, None, names) == "sofort"


def test_the_check_of_the_round_end_leaves_it_out(desk):
    """Its length is the page's: always 0 s off, so it would pull the median to 0."""
    d = desk([rnd(T0 + 38, 572)], [match(T0), match(T0 + 2000), match(T0 + 4000)])
    d._official_check_render()
    line = next(x for x in d.off_check_var.text.splitlines() if x.startswith("Rundenende erkannt"))
    assert "+10 s" in line and "(1 Runden" in line


def test_what_was_never_measured_changes_nothing(desk):
    _d, j, mine = _mixed(desk)
    both = [([r for r in rs], [(r, j.off[id(r)]) for r in rs]) for rs in (j.rounds, mine)]
    for f in (history.wait_summary, history.ping_by_region, history.sys_peaks, history.sys_average,
              history.chase_summary, lambda rs: history.wait_by(rs, "weekday"), lambda rs: dashboard.wait_trend(rs, "day"),
              lambda rs: history.regions_at(rs, T0), lambda rs: dashboard.balance_trend(rs, "day"),
              lambda rs: pace.paces(pace.killer_rounds(rs)), lambda rs: [roundreport.has_course(r) for r in rs].count(True)):
        assert f(both[0][0]) == f(both[1][0])
    assert dashboard.connection(both[0][1]) == dashboard.connection(both[1][1]) != []


def test_it_is_never_suggested_as_farming(desk):
    full = {f"DBD_SlasherScoreCat_{x}": 10000 for x in "ABCD"}
    d = desk([FIRST], [match(T0 + i * 300, 200, score=full) for i in range(4)])
    assert len(only_of(d._joined())) == 4 and d._stats_farm_candidates() == []


def test_the_ai_summary_counts_it_and_gets_no_new_field(desk):
    _d, j, mine = _mixed(desk)
    a, b = statsclaude.summary(j.rounds, j.off), statsclaude.summary(mine, j.off)
    assert (a["rounds"], b["rounds"]) == (4, 3) and a["all"]["n"] == 4
    assert set(a) <= set(b) and set(a["all"]) <= set(b["all"])
    assert a["all"]["queue_s"] == b["all"]["queue_s"] == 120


# ------------------------------------------------------------------ 4. records
def _tiles(j):
    return {t.title: t for t in records.tiles(j.rounds, [(r, j.off[id(r)]) for r in j.rounds if id(r) in j.off])}


def test_streaks_count_it_and_an_unknown_result_neither_extends_nor_breaks(desk):
    d = desk([rnd(T0 + 38)], [match(T0, kills=4), match(T0 + 2000, kills=None), match(T0 + 4000, kills=3),
                              match(T0 + 6000, role="survivor"), match(T0 + 8000, role="survivor", escaped=None),
                              match(T0 + 10000, role="survivor")])
    t = _tiles(d._joined())
    assert t["Sieg-Serie (Killer)"].value == "2" and t["Entkommen-Serie"].value == "2"
    assert t["Beste Serie mit einem Killer"].value == "2"


def test_a_lost_match_breaks_the_streak(desk):
    d = desk([rnd(T0 + 38)], [match(T0, kills=4), match(T0 + 2000, kills=0), match(T0 + 4000, kills=4)])
    assert _tiles(d._joined())["Sieg-Serie (Killer)"].value == "1"


def test_week_day_session_and_length(desk):
    d = desk([rnd(T0 + 38, 560)], [match(T0 + i * 1000, 900 if i == 3 else 600) for i in range(5)])
    t = _tiles(d._joined())
    assert "5 Runden" in t["Beste Woche als Killer"].sub and t["Meiste Runden an einem Tag"].value == "5"
    assert "5 Runden" in t["Längste Sitzung"].sub and t["Längste Runde"].value == "15:00"


def test_the_best_week_needs_results(desk):
    d = desk([rnd(T0 + 38)], [match(T0 + i * 1000, kills=2 if i else None) for i in range(5)])
    assert _tiles(d._joined())["Beste Woche als Killer"].value == "–"                 # four of five are not enough


def test_fastest_4k_and_best_bloodpoints(desk):
    d = desk([rnd(T0 + 38)], [match(T0, kills=4), match(T0 + 2000, 300, kills=4, bp=0), match(T0 + 4000, kills=1, bp=50000)])
    j = d._joined()
    assert _tiles(j)["Schnellste 4K"].value == "05:00"
    pairs = [(r, j.off[id(r)]) for r in j.rounds]
    best = next(t for t in dashboard.bp_tiles(pairs) if t.title == "Beste Runde")
    assert best.value == dashboard._bp(50000) and dashboard.bp_rate(pairs).rounds == 2       # bp 0: not known


def test_the_overlay_lines_count_it(desk):
    d = desk([rnd(T0 + 38)], [match(T0, kills=3), match(T0 + 2000, kills=4), match(T0 + 4000, kills=4)])
    assert "3 Runden" in d._record_text(COAL, "killer", "The Nurse")
    assert "Rekord 3" in d._streak_text("killer", "The Nurse")
    assert "4K" in d._last_round_texts(COAL)[0]


# ------------------------------------------------------------------ 5. "today" and the summary after playing: not
NOW = T0 + 3 * 2000 + 700


def _evening(desk, **kw):
    d = desk([rnd(T0 + i * 2000 + 38, 560, wait=60.0, **kw) for i in range(3)],
             [match(T0 + i * 2000, kills=3) for i in range(4)])
    j = d._joined()
    assert len(j.rounds) == 4
    return d, j, types.SimpleNamespace(rounds=[r for r in j.rounds if not is_only(r)], off=j.off, matches=j.matches)


def test_the_tile_today_shows_own_rounds_only(desk, monkeypatch):
    d, _j, own = _evening(desk)
    monkeypatch.setattr(overview, "recordings", lambda app: None)
    tiles, note = overview.today(d, NOW)
    assert tiles[0].value == "3" and "4K: 0 von 3" in [t.sub for t in tiles if t.title == "Ø Kills"][0]
    app = types.SimpleNamespace(_joined=lambda: own)
    assert overview.today(app, NOW) == (tiles, note)


def test_a_day_with_matches_alone_says_no_rounds_today(desk, monkeypatch):
    d = desk([FIRST], [match(T0)])
    monkeypatch.setattr(overview, "recordings", lambda app: None)
    assert overview.today(d, NOW)[0][0].value == "0"


def test_the_overlay_card_today_and_its_streak(desk):
    from fogscout.app_sysinfo import today_rows
    _d, j, own = _evening(desk)
    rows = today_rows(j, NOW, None, True)
    assert rows == today_rows(own, NOW, None, True)
    assert "3 RUNDEN" in rows[0][1][0] and "3 × SIEG" in rows[-1][1][0]


def test_the_averages_of_the_card_are_those_of_own_rounds(desk):
    from fogscout.app_sysinfo import today_rows
    j = desk([rnd(T0 + 38)], [match(T0, kills=4), match(T0 + 2000, kills=0)])._joined()
    assert len(only_of(j)) == 1 and "4.0" in [text for text, _colour in today_rows(j, NOW)[1]]


def test_a_match_alone_does_not_switch_the_card_to_farming(desk, monkeypatch):
    """Between rounds the kind of the last round decides (today_mode): of the last own one."""
    d = desk([rnd(T0 + 38)], [match(T0), match(T0 + 2000, opp=[Player(role="survivor", character="Partner",
                                                                    status="ESCAPED")])],
             farming_opponents=["Partner"], farming_crossplay=True)
    j = d._joined()
    assert only_of(j)[0].farming
    rows = SysInfo._today_rows(d, NOW)
    assert any("NORMAL" in part[0] for row in rows for part in row)
    assert not any("FARMING" in part[0] for row in rows for part in row)


def test_the_cards_of_today_and_waiting(desk):
    d, j, own = _evening(desk)
    assert charts.today_outcomes(j.rounds, j.off, NOW) == charts.today_outcomes(own.rounds, own.off, NOW)
    assert len(charts.today_outcomes(j.rounds, j.off, NOW)) == 3
    d._charts_role = lambda: "killer"
    d._charts_cache = None
    got = ChartsCard._charts_from_history(d, NOW)
    assert len(got["wait"].data) == 3 and len(got["kills"].data) == 3
    assert len(got["form"].data) == 4                                 # the form is no "today": counts it


def test_the_summary_after_playing(desk):
    _d, j, own = _evening(desk)
    assert overview.session_text(j, NOW) == overview.session_text(own, NOW)
    assert "3 Runden" in overview.session_text(j, NOW)[1]
    alone = types.SimpleNamespace(rounds=only_of(j), off=j.off)
    assert overview.session_text(alone, NOW) is None


def test_week_days_last_rounds_and_sessions_count_it(desk, monkeypatch):
    d, j, _own = _evening(desk)
    tiles, _note = overview.week(d, NOW)
    assert tiles[0].value == "4"
    assert overview.days(d, NOW)["rounds"]["last"] == "4"
    d._recording_for = lambda t: None
    assert len(overview.last_rounds(d)) == 4
    assert [len(s.rounds) for s in records.session_rows(j.rounds, j.off)] == [4]


# ------------------------------------------------------------------ 6. to be told apart, not to be edited
def _marked(texts) -> list:
    return [ONLY in t for t in texts]


def test_every_list_of_rounds_says_so(desk):
    d = desk([rnd(T0 + 38, farming=True)], [match(T0), match(T0 + 2000)], farming_opponents=["S1"])
    c = d.render()
    d._stats_part_last(c)
    d._stats_recent_rows(c)
    d._stats_part_farming(c)
    assert _marked(v[4] for v in d.stats_last.rows.values()) == [True, False]              # newest first
    assert _marked(v[3] for v in d.stats_recent.rows.values()) == [True, False]
    assert _marked(v[4] for v in d.stats_farm.rows.values()) == [True, False]
    d._recording_for = lambda t: None
    assert _marked(r.text for r in overview.last_rounds(d)) == [True, False]


def test_the_note_counts_those_of_the_selection(desk):
    d = desk([FIRST], [match(T0), match(T0 + 2000), match(T0 + 4000, role="survivor")])
    assert [x for x in d.render().notes[1] if NOTE in x][0].startswith("3 ×")
    d._stats_roles = [("all", "all"), ("survivor", "surv")]
    d.stats_role_var = _Var()
    d.stats_role_var.set("surv")
    assert [x for x in d.render().notes[1] if NOTE in x][0].startswith("1 ×")


def test_no_note_without_one(desk):
    assert not any(NOTE in x for x in desk([FIRST]).render().notes[1])


def test_the_export_names_the_origin_in_a_column_of_its_own(desk):
    j = desk([FIRST], [match(T0)])._joined()
    assert dict(roundexport.COLUMNS)[ORIGIN] == "Herkunft" and ORIGIN not in roundexport.DEFAULT_COLUMNS
    assert roundexport.table(j.rounds, j.off, [ORIGIN], roundexport.Names()) == [["Fog Scout"], [ONLY]]
    assert roundexport.DEFAULT_COLUMNS == ("start", "duration", "map", "role", "killer", "kills", "escaped", "bp")


@pytest.mark.parametrize("marked, edit, delete", [((0,), False, True), ((-1,), True, True), ((0, -1), False, True)])
def test_it_can_be_deleted_but_not_corrected(desk, marked, edit, delete):
    """Buttons and right click (its items follow the delete button today)."""
    d = desk([FIRST], [match(T0)])
    d._stats_part_last(d.render())
    rows = d.stats_last.get_children()
    d.stats_last.selection_set([rows[i] for i in marked])
    d._stats_role_buttons()
    fields = [*d.stats_role_btns, d.stats_round_killer_cb, d.stats_round_killer_btn, d.stats_round_map_cb,
              d.stats_round_map_btn]
    assert {w.state != "disabled" for w in fields} == {edit} and (d.stats_delete_btn.state == "normal") == delete
    d._recording_for = lambda t: None
    items = {i[0]: i[2] for i in d._stats_last_menu_items() if i}
    assert {items[k] for k in ("killer", "survivor", "custom", "farming", "won", "lost")} == {edit}
    assert items["delete"] == delete


def test_a_rescued_round_still_cannot_be_deleted(desk):
    d = desk([FIRST], [match(T0)])
    history.append_lost(d._hist_path(), T0 + 38, "Coal Tower", "x", map_id=COAL)
    d._stats_part_last(d.render())
    d.stats_last.selection_set([repr(T0 + 38)])
    d._stats_role_buttons()
    assert d.stats_delete_btn.state == "disabled"


# ------------------------------------------------------------------ 7. deleted by hand: the match does not come back
def test_the_match_of_a_deleted_round_does_not_come_back(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)])
    d.delete(T0 + 38)
    assert starts(d._joined().rounds) == [-86400, 2000]


@pytest.mark.parametrize("offset, map_id", [(38, COAL), (-50, COAL), (170, COAL), (80, SQUARE)])
def test_a_round_deleted_before_its_match_was_read(desk, offset, map_id):
    """The gap of the plan: no match yet, so the round's own time is held against later matches – by link()'s rules
    (the same map: 60 s before to 180 s after the start, another one: up to 90 s after)."""
    d = desk([FIRST, rnd(T0 + offset, map_id=map_id)])
    d.delete(T0 + offset)
    d.export(match(T0), match(T0 + 2000))
    assert starts(d._joined().rounds) == [-86400, 2000]


@pytest.mark.parametrize("offset, map_id", [(-70, COAL), (190, COAL), (100, SQUARE)])
def test_a_deleted_round_holds_back_no_match_it_would_not_be_tied_to(desk, offset, map_id):
    """A false round in the middle of a match, deleted: the match was played and counts."""
    d = desk([FIRST, rnd(T0 + offset, map_id=map_id)])
    d.delete(T0 + offset)
    d.export(match(T0))
    assert starts(d._joined().rounds) == [-86400, 0]


def test_one_deleted_round_holds_back_one_match_and_never_a_round(desk):
    """Two rounds of one match, the false one deleted: the other keeps its match. Two short matches in a row, one
    round deleted: only the nearer one stays away."""
    d = desk([FIRST, rnd(T0 + 38), rnd(T0 + 60), rnd(T0 + 5038, 60)], [match(T0)])
    d.delete(T0 + 60)
    d.delete(T0 + 5038)
    d.export(match(T0 + 5000, 60), match(T0 + 4900, 60))
    j = d._joined()
    assert starts(j.rounds) == [-86400, 38, 4900] and len(j.tied) == 1


def test_a_match_alone_can_be_deleted_for_good(desk, catalog):
    d = desk([FIRST], [match(T0), match(T0 + 2000)])
    with open(d._hist_path(), "rb") as fh:
        before = fh.read()
    d.delete(T0)
    assert starts(d._joined().rounds) == [-86400, 2000]                  # rounds.jsonl unchanged: joined anew all the same
    with open(d._hist_path(), "rb") as fh:
        assert fh.read() == before
    assert any("gelöscht" in x for x in d.logs)
    again = Desk(d.folder, catalog, **json.loads(json.dumps(d.settings)))   # the next start, settings from the file
    assert starts(again._joined().rounds) == [-86400, 2000]


def test_both_kinds_deleted_together(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000), match(T0 + 4000)])
    d.delete(T0 + 38, T0 + 2000)
    assert starts(d._joined().rounds) == [-86400, 4000] and "2 Runden gelöscht." in d.logs


def test_a_deleted_round_that_is_restored_counts_with_its_match(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0)])
    d.delete(T0 + 38)
    history.append(d._hist_path(), rnd(T0 + 38))
    j = d._joined()
    assert starts(j.rounds) == [-86400, 38] and len(j.tied) == 1


def test_a_deletion_that_failed_is_not_remembered(desk, monkeypatch):
    d = desk([FIRST, rnd(T0 + 38)])

    def locked(*_a, **_k):
        raise PermissionError(13, "locked")
    monkeypatch.setattr(history, "delete_many", locked)
    d.delete(T0 + 38)
    assert not d.settings.get(DELETED)


def test_the_newest_500_are_kept(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0)])
    d.settings.set(DELETED, [[T0 - 1e6 + i, COAL] for i in range(DELETED_MAX)])
    d.delete(T0 + 38)
    kept = d.settings.get(DELETED)
    assert len(kept) == DELETED_MAX and starts(d._joined().rounds) == [-86400]


def test_the_memory_stays_on_this_pc_and_survives_a_reset(tmp_path):
    """"lokal merken": not in an exported settings file, and not lost with "Alle Einstellungen zurücksetzen"."""
    data = {**config.DEFAULTS, DELETED: [[T0, COAL]]}
    assert config.DEFAULTS[DELETED] == [] and config.reset_data(data)[DELETED] == [[T0, COAL]]
    config.export_settings(data, str(tmp_path / "s.json"))
    assert DELETED not in json.loads((tmp_path / "s.json").read_text(encoding="utf-8"))
    assert DELETED in config.LOCAL_KEYS                                 # what the copy with the rounds (ZIP) leaves out


def test_a_damaged_memory_does_not_stop_the_statistics(desk):
    d = desk([FIRST], [match(T0), match(T0 + 2000)],
             **{DELETED: [None, 5, "x", [], ["a", COAL], [float("nan"), COAL], [T0, None], [True, COAL], [10 ** 400, COAL],
                         [float("inf"), COAL], [T0, COAL, 1], {"t": T0}, [T0 + 2000, COAL]]})
    assert starts(d._joined().rounds) == [-86400, 0]
    for broken in ("x", {"a": 1}, 7, None):
        d.settings.set(DELETED, broken)
        assert starts(d._joined().rounds) == [-86400, 0, 2000]
    d.delete(T0)
    assert d.settings.get(DELETED) == [[T0, COAL, "match"]]


def test_the_memory_is_saved_with_the_deletion(desk):
    """FSC-0047: on the disk with the deletion, and with the start of the match when it is known."""
    d = desk([FIRST, rnd(T0 + 38), rnd(T0 + 9038)], [match(T0)])
    d.delete(T0 + 38, T0 + 9038)
    assert d.settings.file[DELETED] == d.settings.get(DELETED) == [[T0, COAL, "match"], [T0 + 9038, COAL]]


def test_all_rounds_deleted_brings_no_match_back(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)])
    assert history.clear(d._hist_path())
    assert d._joined().rounds == []
    history.append(d._hist_path(), rnd(T0 + 9000))
    assert starts(d._joined().rounds) == [9000]
