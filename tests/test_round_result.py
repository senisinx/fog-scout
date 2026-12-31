"""FSC-0097: one rule for every streak (fogscout/roundresult.py) and where it is used.

Every round, match and name in here is made up."""
import datetime
import json
import types

import pytest

from fogscout import app_sysinfo, dashboard, history, official, overview, records
from fogscout import roundresult as rule
from fogscout.app_stats import StatsTab

NOON = datetime.datetime(2026, 11, 2, 12).timestamp()
WORDS = {"escaped": "VE_Escaped", "dead": "VE_Sacrificed", "gave up": "VE_Surrendered", "gone": "VE_Disconnected"}


def s_hud(own, looks=40):
    return {"dead": 0, "escaped": int(own == "escaped"), "own": own, "looks": looks,
            "rows": [own, "healthy", "healthy", "healthy"]}


def k_hud(*rows, looks=40):
    return {"dead": rows.count("dead"), "escaped": rows.count("escaped"), "own": rows[0], "looks": looks,
            "rows": list(rows)}


def rnd(k=0, role="survivor", seconds=600.0, **more):
    if role == "killer":
        more.setdefault("killer", "The Invented")
    return history.Round(t=NOON + k * 900, seconds=seconds, map_id="yard", map="Quiet Yard", role=role, **more)


def survived(r, how="escaped", **more):
    return official.Match(t=r.t - 38, map="Quiet Yard", role="survivor", character="Survivor One", seconds=700.0,
                          status=WORDS[how], opp=[official.Player("killer", "The Invented")], **more)


def killed(r, *how, **more):
    return official.Match(t=r.t - 38, map="Quiet Yard", role="killer", character="The Invented", seconds=700.0, opp=[
        official.Player("survivor", f"Survivor {k}", WORDS[h]) for k, h in enumerate(how)], **more)


# ------------------------------------------------------------------ the table
@pytest.mark.parametrize("own, source, win", [
    ("hooked", rule.SURE, False), ("dead", rule.SURE, False), ("injured", rule.LIKELY, True),
    ("escaped", rule.LIKELY, True), ("downed", rule.LIKELY, False), ("carried", rule.LIKELY, False),
    ("healthy", rule.OPEN, None), (None, rule.OPEN, None)])
def test_a_survivor_by_the_last_state_of_the_own_row(own, source, win):
    call = rule.decide(rnd(hud=s_hud(own)))
    assert (call.source, call.win) == (source, win)
    assert call.counted is (win if source == rule.SURE else None)


@pytest.mark.parametrize("end, win", [("escaped", True), ("dead", False)])
@pytest.mark.parametrize("hud", [None, s_hud(None), s_hud("healthy"), s_hud("healthy", looks=3), s_hud("injured"),
                                 s_hud("downed"), s_hud("carried")])
def test_the_result_word_counts_whatever_the_row_only_makes_likely(end, win, hud):
    call = rule.decide(rnd(hud=hud, end=end))
    assert call == (rule.SURE, win, "word") and call.counted is win


@pytest.mark.parametrize("end, own, agree", [
    ("escaped", "hooked", False), ("escaped", "dead", False), ("dead", "escaped", False),
    ("dead", "hooked", True), ("dead", "dead", True), ("escaped", "escaped", True)])
def test_a_word_against_the_row_is_asked_without_a_guess(end, own, agree):
    call = rule.decide(rnd(hud=s_hud(own), end=end))
    assert call == ((rule.SURE, end == "escaped", "word") if agree else (rule.OPEN, None, "conflict"))


@pytest.mark.parametrize("rows, source, win, kills", [
    (("dead", "dead", "dead", "escaped"), rule.SURE, True, 3), (("dead", "dead", "dead", "dead"), rule.SURE, True, 4),
    (("dead", "dead", "dead", "injured"), rule.SURE, True, None),
    (("dead", "dead", "escaped", "escaped"), rule.SURE, False, 2),
    (("escaped", "escaped", "hooked", None), rule.SURE, False, None),
    (("dead", "dead", "hooked", "escaped"), rule.LIKELY, True, None),
    (("dead", "healthy", "injured", "hooked"), rule.OPEN, None, None)])
def test_a_killer_by_the_symbols_of_the_four_rows(rows, source, win, kills):
    call = rule.decide(rnd(role="killer", hud=k_hud(*rows)))
    assert (call.source, call.win) == (source, win)
    assert rule.exact_kills(k_hud(*rows)) == kills


def test_a_killer_s_round_ignores_a_word():
    """The role may be corrected after the word was stored."""
    assert rule.decide(rnd(role="killer", end="dead")).source == rule.OPEN
    assert rule.decide(rnd(role="killer", end="dead", hud=k_hud("dead", "dead", "dead", "dead"))).counted is True


@pytest.mark.parametrize("role, hud, end", [
    ("survivor", None, None), ("survivor", s_hud("dead", looks=19), None), ("", s_hud("dead"), "dead"),
    ("killer", k_hud("dead", "dead", "dead", "dead", looks=19), None), ("killer", {}, None), ("killer", None, None)])
def test_too_little_read_is_open(role, hud, end):
    assert rule.screen(role, hud, end)[:2] == (rule.OPEN, None)


def test_every_state_a_round_can_store_has_its_place():
    assert set(rule.OWN_ROW) == set(history.HUD_STATES)
    assert {rule.screen("survivor", None, e).source for e in history.ENDS} == {rule.SURE}
    assert {rule.own(rnd(verdict=v)).source for v in history.VERDICTS} == {rule.HAND, rule.SKIPPED}


# ------------------------------------------------------------------ what comes first
def test_page_then_hand_then_screen():
    r = rnd(hud=s_hud("hooked"), verdict="L")
    assert rule.decide(r, survived(r))[:2] == (rule.PAGE, True)
    r.verdict = "W"
    assert rule.decide(r)[:2] == (rule.HAND, True)                  # against what the screen says for sure
    r.verdict = None
    assert rule.decide(r)[:2] == (rule.SURE, False)
    r.hud = s_hud("injured")
    assert rule.decide(r)[:2] == (rule.LIKELY, True)
    r.end = "dead"
    assert rule.decide(r)[:2] == (rule.SURE, False)
    assert rule.decide(r, survived(r)).counted is True


def test_a_round_the_user_took_out_counts_only_by_the_page():
    r = rnd(hud=s_hud("hooked"), end="dead", verdict="X")
    assert rule.decide(r) == (rule.SKIPPED, None, "") and records.result(r) is None
    assert records.result(r, survived(r)) is True


def test_a_lost_connection_counts_as_a_win_until_the_page_says_otherwise():
    """The list shows the same symbol for it as for a kill, the page does not count it as one."""
    r = rnd(role="killer", hud=k_hud("dead", "dead", "dead", "injured"))
    m = killed(r, "dead", "dead", "gone", "escaped")
    assert official.kills(m) == 2
    assert records.result(r) is True and records.result(r, m) is False


def test_a_page_without_a_result_leaves_it_to_the_user_never_to_the_screen():
    r = rnd(hud=s_hud("hooked"), end="dead")
    unknown = survived(r)
    unknown.status = "VE_SomethingNew"
    assert rule.decide(r, unknown)[:2] == (rule.OPEN, None)
    r.verdict = "L"
    assert rule.decide(r, unknown)[:2] == (rule.HAND, False)
    r.verdict = "X"
    assert rule.decide(r, unknown).source == rule.SKIPPED


@pytest.mark.parametrize("what", ["custom", "farming"])
@pytest.mark.parametrize("verdict", [None, "W", "L"])
def test_custom_and_farming_rounds_never_have_a_result(what, verdict):
    r = rnd(hud=s_hud("hooked"), end="dead", verdict=verdict, **{what: True})
    assert rule.decide(r) == (rule.NEVER, None, "") and records.result(r) is None
    assert what == "custom" or records.result(r, survived(r)) is None
    setattr(r, what, False)                                         # the mark goes: the same rule at once
    assert records.result(r) is (verdict == "W")


def test_the_page_says_whether_it_was_a_custom_game():
    r = rnd(verdict="W")
    assert rule.decide(r, survived(r, custom=True)).source == rule.NEVER
    r.custom = True
    assert rule.decide(r, survived(r)).source == rule.PAGE


def test_a_lost_round_has_no_result_before_its_match():
    r = rnd(seconds=0.0, verdict="W", hud=s_hud("hooked"))
    assert rule.decide(r).source == rule.NEVER and rule.decide(r, survived(r)).source == rule.PAGE


def test_a_custom_game_won_by_hand_is_no_killer_s_best_streak():
    rounds = [rnd(k, "killer", verdict="W", custom=k < 3) for k in range(4)]
    assert records.killer_bests(rounds, {}) == [("The Invented", 1, 1)]
    assert [records.result(r) for r in rounds] == [None, None, None, True]
    assert records.killer_bests(rounds[:3], {}) == []
    assert {t.title: t.value for t in records.tiles(rounds, [])}["Sieg-Serie (Killer)"] == "1"


# ------------------------------------------------------------------ stored rounds
def test_a_round_from_an_older_version_follows_the_same_rule(tmp_path):
    path = tmp_path / history.FILE
    lines = [{"role": "survivor", "hud": {"dead": 1, "escaped": 0, "own": "hooked", "looks": 90}},
             {"role": "survivor", "hud": {"dead": 0, "escaped": 0, "own": "healthy", "looks": 90}},
             {"role": "killer", "hud": {"dead": 0, "escaped": 2, "own": "hooked", "looks": 90}},      # no "rows" yet
             {"role": "survivor"}, {"role": "survivor", "verdict": "W"}]
    path.write_text("".join(json.dumps({"t": NOON + k, "seconds": 300, "map_id": "x", **d}) + "\n"
                            for k, d in enumerate(lines)), encoding="utf-8")
    assert [records.result(r) for r in history.load(str(path))] == [False, None, False, None, True]


def test_taken_out_is_stored_and_anything_unknown_dropped(tmp_path):
    path = str(tmp_path / history.FILE)
    for k in range(2):
        history.append(path, rnd(k))
    assert history.set_verdict(path, NOON, "X").verdict == "X"
    assert [r.verdict for r in history.load(path)] == ["X", None]
    with pytest.raises(ValueError):
        history.set_verdict(path, NOON, "Y")
    history.set_role(path, NOON, "killer")                          # a rewrite keeps it
    assert history.load(path)[0].verdict == "X"
    with open(path, "a", encoding="utf-8") as fh:
        for v in ("Y", "x", 1, True, ["X"], {}):
            fh.write(json.dumps({"t": NOON + 5000, "seconds": 300, "map_id": "x", "verdict": v}) + "\n")
    assert [r.verdict for r in history.load(path)][2:] == [None] * 6


# ------------------------------------------------------------------ the same number everywhere
def many():
    """Survivor: escaped (page), escaped (word), likely, escaped (hand), taken out, farming and custom losses, escaped
    (word) – 4 in a row; killer: lost (page), won (screen), won (hand), a guess without a result, won (page) – 3."""
    s = [rnd(0), rnd(1, end="escaped"), rnd(2, hud=s_hud("injured")), rnd(3, verdict="W"), rnd(4, verdict="X"),
         rnd(5, end="dead", farming=True), rnd(6, verdict="L", custom=True), rnd(7, end="escaped")]
    k = [rnd(10, "killer", verdict="W"), rnd(11, "killer", hud=k_hud("dead", "dead", "dead", "healthy")),
         rnd(12, "killer", verdict="W"), rnd(13, "killer", hud=k_hud("dead", "healthy", "healthy", "hooked")),
         rnd(14, "killer")]
    off = {id(s[0]): survived(s[0]), id(k[0]): killed(k[0], "dead", "escaped", "escaped", "escaped"),
           id(k[4]): killed(k[4], "dead", "dead", "dead", "escaped")}
    return s, k, off


@pytest.mark.parametrize("role, best", [("survivor", 4), ("killer", 3)])
def test_overlay_today_overview_table_and_records_say_the_same(role, best):
    s, k, off = many()
    rounds = s if role == "survivor" else k                         # the session's latest role is the one shown
    pairs = [(r, off[id(r)]) for r in rounds if id(r) in off]
    title = "Entkommen-Serie" if role == "survivor" else "Sieg-Serie (Killer)"
    now = rounds[-1].t + 700
    run = records.role_streak(rounds, off, role, "The Invented")
    assert (run.best, run.current) == (best, best)
    text = records.streak_text(rounds, off, role, "The Invented")
    assert text.endswith(f"Serie {best} · Rekord {best}")
    j = types.SimpleNamespace(rounds=rounds, off=off)
    row = app_sysinfo.today_rows(j, now, "normal", streak=True)[-1]
    assert str(best) in row[1][0]
    statistics = {t.title: t for t in dashboard.tiles(rounds, pairs)}[title]
    page = {t.title: t for t in records.tiles(rounds, pairs)}
    assert statistics.value == page[title].value == str(best)
    assert statistics.open == page[title].open
    if role == "killer":
        assert records.killer_streaks(rounds, off)["The Invented"] == run
        assert page["Beste Serie mit einem Killer"].value == str(best)


def test_records_and_the_statistics_tooltip_say_what_the_page_has_not_confirmed():
    s, k, off = many()
    rounds, pairs = s + k, [(r, off[id(r)]) for r in s + k if id(r) in off]
    mark = "Serie 4 · 3 vom Bildschirm oder von Hand · 1 offen"
    page = {t.title: t for t in records.tiles(rounds, pairs)}
    assert page["Entkommen-Serie"].sub.endswith("\n" + mark)
    won = "Serie 3 · 2 vom Bildschirm oder von Hand · 1 offen"
    assert page["Sieg-Serie (Killer)"].sub.endswith("\n" + won)
    assert page["Beste Serie mit einem Killer"].sub.endswith("\n" + won)
    tile = {t.title: t for t in dashboard.tiles(rounds, pairs)}["Entkommen-Serie"]
    assert tile.tip == mark and "vom Bildschirm" not in tile.sub
    assert "Bildschirm" not in records.streak_text(rounds, off, "survivor") and "offen" not in records.streak_text(
        rounds, off, "survivor")                                    # the overlay's line keeps its width


def test_a_streak_of_the_page_alone_carries_no_mark_and_open_rounds_outside_do_not_count():
    r = [rnd(k) for k in range(5)]
    off = {id(x): survived(x) for x in r[1:3]}
    items = records.calls(r, off, "survivor")                       # open, page, page, open, open
    assert records.marks(items) == (0, 0) and records.marks_text(items) == ""
    assert records.marks(records.calls(r[:1], {}, "survivor")) == (0, 0)


def test_averages_and_the_card_s_own_line_stay_with_the_stats_page():
    s, k, off = many()
    rounds = s + k
    pairs = [(r, off[id(r)]) for r in rounds if id(r) in off]
    tiles = {t.title: t for t in dashboard.tiles(rounds, pairs)}
    assert tiles["Ø Kills"].value == "2.00" and tiles["Entkommen"].value == "100%"
    page = {t.title: t for t in records.tiles(rounds, pairs)}
    assert page["Beste Woche als Survivor"].value == page["Beste Woche als Killer"].value == "–"
    assert "Schnellste 4K" not in page
    groups = records.record_groups(pairs, lambda r: r.map_id)
    assert len(groups["yard"]) == 3


# ------------------------------------------------------------------ words
def say(r, m=None):
    return StatsTab._official_result(None, m, r)


def test_the_result_column_says_how_sure_it_is():
    assert say(rnd(hud=s_hud("hooked"))) == "tot (laut Liste)"
    assert say(rnd(end="escaped", hud=s_hud("healthy"))) == "entkommen (laut Ergebnis)"
    assert say(rnd(hud=s_hud("injured"))) == "wahrscheinlich entkommen"
    assert say(rnd(role="killer", hud=k_hud("dead", "dead", "dead", "injured"))) == "3K (laut Liste)"
    assert say(rnd(role="killer", hud=k_hud("dead", "dead", "hooked", "escaped"))) == "wahrscheinlich 3K"
    assert say(rnd(hud=s_hud("healthy"))) == say(rnd()) == say(rnd(end="escaped", hud=s_hud("dead"))) == "–"
    assert say(rnd(verdict="W")) == "Sieg (von Hand)" and say(rnd(verdict="X", end="dead")) == "zählt nicht (von Hand)"
    assert say(rnd(end="dead", custom=True)) == say(None) == "–"
    r = rnd(end="dead")
    assert say(r, survived(r)) == "entkommen"


def test_the_overview_s_last_rounds_use_the_same_words():
    r = rnd(end="dead")
    app = types.SimpleNamespace(_joined=lambda: types.SimpleNamespace(rounds=[r], off={}), _role_name=lambda x: x,
                                _official_result=lambda m, r=None: say(r, m))
    assert "tot (laut Ergebnis)" in overview.last_rounds(app)[0].text


# ------------------------------------------------------------------ the diagnosis
def test_the_diagnosis_compares_by_how_sure_the_screen_was():
    r = [rnd(0, end="escaped"), rnd(1, hud=s_hud("hooked")), rnd(2, hud=s_hud("injured")), rnd(3, hud=s_hud("healthy")),
         rnd(4), rnd(5, end="dead", farming=True), rnd(6, end="dead", custom=True),
         rnd(7, "killer", hud=k_hud("dead", "dead", "dead", "dead"))]
    tied = {i: survived(x) for i, x in enumerate(r[:7])}
    tied[2] = survived(r[2], "gave up")
    tied[7] = killed(r[7], "dead", "dead", "dead", "dead")
    assert rule.check(r, tied) == {"survivor": {"sure": (1, 2), "likely": (0, 1), "open": 1},
                                   "killer": {"sure": (1, 1), "likely": (0, 0), "open": 0}}
