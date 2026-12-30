"""tools/measure_results.py and tools/round_result.py: a round's own reading against the stats page.

Every round, match and name in here is made up."""
import datetime
import json
import os
import re
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import measure_results as tool  # noqa: E402
import round_result as rule  # noqa: E402
from fogscout import history, official, records  # noqa: E402

NOON = datetime.datetime(2026, 11, 2, 12).timestamp()
DAY = 86400
WORDS = {"escaped": "VE_Escaped", "dead": "VE_Sacrificed", "gave up": "VE_Surrendered", "left": "VE_LeftMatch"}


def survivor_hud(own, looks=40):
    return {"dead": 0, "escaped": int(own == "escaped"), "own": own, "looks": looks,
            "rows": [own, "healthy", "healthy", "healthy"]}


def killer_hud(*rows, looks=40):
    return {"dead": rows.count("dead"), "escaped": rows.count("escaped"), "own": rows[0], "looks": looks,
            "rows": list(rows)}


def a_round(t=NOON, role="survivor", **more):
    return history.Round(t=t, seconds=600.0, map_id="yard", map="Quiet Yard", role=role, **more)


def survived(t=NOON - 38, how="escaped", **more):
    return official.Match(t=t, map="Quiet Yard", role="survivor", character="Survivor One", seconds=700.0,
                          status=WORDS[how], opp=[official.Player("killer", "The Invented")], **more)


def killed(t=NOON - 38, dead=3, **more):
    return official.Match(t=t, map="Quiet Yard", role="killer", character="The Invented", seconds=700.0, opp=[
        official.Player("survivor", f"Survivor {k}", WORDS["dead" if k < dead else "escaped"]) for k in range(4)], **more)


def joined(rounds, matches, lost=(), **more):
    return tool.join(list(rounds), list(lost), list(matches), lambda name: None, **more)


def row(t, role, level, sign, farming=False):
    a, b = t.signs[farming, role][level, sign]
    c = a + b
    return c["n"], c["right"], c["wrong"], c["won"]


# ------------------------------------------------------------------ the rule
@pytest.mark.parametrize("own, source, win", [
    ("injured", rule.SURE, True), ("hooked", rule.SURE, False), ("dead", rule.SURE, False),
    ("escaped", rule.LIKELY, True), ("downed", rule.LIKELY, False), ("carried", rule.LIKELY, False),
    ("healthy", rule.OPEN, None), (None, rule.OPEN, None)])
def test_a_survivor_by_the_last_state_of_the_own_row(own, source, win):
    call = rule.screen("survivor", survivor_hud(own))
    assert (call.source, call.win) == (source, win)
    assert call.counted is (win if source == rule.SURE else None)


def test_every_state_a_round_can_store_has_its_place():
    assert set(rule.OWN_ROW) == set(history.HUD_STATES)
    assert set(tool.SIGNS) == set(rule.OWN_ROW) | set(rule.OTHER_SIGNS)


@pytest.mark.parametrize("rows, source, win, kills", [
    (("dead", "dead", "dead", "escaped"), rule.SURE, True, 3), (("dead", "dead", "dead", "dead"), rule.SURE, True, 4),
    (("dead", "dead", "escaped", "escaped"), rule.SURE, False, 2),
    (("escaped", "escaped", "hooked", None), rule.SURE, False, None),
    (("dead", "dead", "hooked", "escaped"), rule.LIKELY, True, None),
    (("dead", "healthy", "injured", "hooked"), rule.LIKELY, False, None)])
def test_a_killer_by_the_symbols_of_the_four_rows(rows, source, win, kills):
    call = rule.screen("killer", killer_hud(*rows))
    assert (call.source, call.win) == (source, win)
    assert rule.exact_kills(killer_hud(*rows)) == kills


@pytest.mark.parametrize("role, hud", [
    ("survivor", None), ("survivor", survivor_hud("dead", looks=19)), ("", survivor_hud("dead")),
    ("killer", killer_hud("dead", "dead", "dead", "dead", looks=19)), ("killer", {})])
def test_too_little_read_is_open(role, hud):
    assert rule.screen(role, hud)[:2] == (rule.OPEN, None)
    assert rule.exact_kills(hud) is None or role == ""


def test_the_page_comes_before_the_own_word_and_that_before_the_screen():
    r = a_round(hud=survivor_hud("hooked"), verdict="L")
    assert rule.decide(r, survived())[:2] == (rule.PAGE, True)
    r.verdict = "W"
    assert rule.decide(r)[:2] == (rule.HAND, True)
    r.verdict = None
    assert rule.decide(r)[:2] == (rule.SURE, False)
    r.hud = survivor_hud("healthy")
    assert rule.decide(r)[:2] == (rule.OPEN, None)


def test_a_round_the_user_took_out_counts_only_by_the_page():
    r = a_round(hud=survivor_hud("hooked"), verdict="X")
    assert rule.decide(r) == (rule.SKIPPED, None, "") and rule.decide(r).counted is None
    assert rule.decide(r, survived()).counted is True


def test_a_page_without_a_result_leaves_it_to_the_user_never_to_the_screen():
    r = a_round(hud=survivor_hud("injured"))
    unknown = survived()
    unknown.status = "VE_SomethingNew"
    assert rule.decide(r, unknown)[:2] == (rule.OPEN, None)
    r.verdict = "L"
    assert rule.decide(r, unknown)[:2] == (rule.HAND, False)


@pytest.mark.parametrize("what", ["custom", "farming"])
@pytest.mark.parametrize("verdict", [None, "W", "L"])
def test_custom_and_farming_rounds_never_have_a_result(what, verdict):
    r = a_round(hud=survivor_hud("injured"), verdict=verdict, **{what: True})
    assert rule.decide(r) == (rule.NEVER, None, "") and rule.decide(r).counted is None
    if what == "farming":
        assert rule.decide(r, survived()).counted is None


def test_the_page_says_whether_it_was_a_custom_game():
    assert rule.decide(a_round(verdict="W"), survived(custom=True)).source == rule.NEVER
    assert rule.decide(a_round(custom=True), survived()).source == rule.PAGE


# ------------------------------------------------------------------ rounds and matches
def test_a_round_and_a_match_over_it_that_do_not_belong_together_are_one_round():
    j = joined([a_round(hud=survivor_hud("injured"))], [survived(t=NOON + 200)])
    assert [(p[0].t, p[1]) for p in j.pairs] == [(NOON, None)] and j.over == 1
    assert dict(tool.tally(j.pairs).sources) == {rule.SURE: 1}


def test_a_match_of_its_own_counts_once_and_is_no_measurement():
    j = joined([a_round()], [survived(), survived(t=NOON + 3000, how="dead")])
    t = tool.tally(j.pairs)
    assert dict(t.sources) == {rule.PAGE: 2}
    assert row(t, "survivor", rule.OPEN, "no_reading") == (1, 0, 0, 1)


def test_a_round_whose_end_was_not_seen_counts_only_with_its_match():
    lost = [history.Round(t=NOON, seconds=0.0, map_id="", map=""), history.Round(t=NOON + DAY, seconds=0.0, map_id="", map="")]
    j = joined([], [survived()], lost)
    assert dict(tool.tally(j.pairs).sources) == {rule.PAGE: 1} and j.lost == 1


def test_a_second_round_inside_a_match_is_left_out():
    j = joined([a_round(), a_round(t=NOON + 300)], [survived()])
    assert len(j.pairs) == 1 and j.ghosts == 1


def test_right_and_wrong_are_counted_by_sign_and_role():
    rounds, matches = [], []
    for k, (own, how) in enumerate([("injured", "escaped"), ("injured", "gave up"), ("hooked", "dead"),
                                    ("healthy", "escaped"), ("healthy", "left"), ("downed", "escaped")]):
        rounds.append(a_round(NOON + k * 3000, hud=survivor_hud(own)))
        matches.append(survived(NOON + k * 3000 - 38, how))
    rounds.append(a_round(NOON + 30000, "killer", hud=killer_hud("dead", "dead", "dead", "escaped"), verdict="L"))
    matches.append(killed(NOON + 30000 - 38, dead=2))
    t = tool.tally(joined(rounds, matches).pairs)
    assert row(t, "survivor", rule.SURE, "injured") == (2, 1, 1, 1)
    assert row(t, "survivor", rule.SURE, "hooked") == (1, 1, 0, 0)
    assert row(t, "survivor", rule.OPEN, "healthy") == (2, 0, 0, 1)
    assert row(t, "survivor", rule.LIKELY, "downed") == (1, 0, 1, 1)
    assert row(t, "killer", rule.SURE, "dead_rows") == (1, 0, 1, 0)
    assert row(t, "killer", "exact", "") == (1, 0, 1, 0)
    assert row(t, "killer", rule.HAND, "") == (1, 1, 0, 0)


def test_farming_is_measured_apart_and_custom_not_at_all():
    rounds = [a_round(NOON, hud=survivor_hud("hooked"), farming=True), a_round(NOON + 3000, hud=survivor_hud("hooked")),
              a_round(NOON + 6000, hud=survivor_hud("hooked"), region="made-up-1"),
              a_round(NOON + 9000, hud=survivor_hud("hooked"), custom=True)]
    matches = [survived(r.t - 38, "dead", custom=r.custom) for r in rounds]
    t = tool.tally(joined(rounds, matches, region="made-up-1").pairs)
    assert row(t, "survivor", rule.SURE, "hooked") == (1, 1, 0, 0)
    assert row(t, "survivor", rule.SURE, "hooked", farming=True) == (2, 2, 0, 0)
    assert t.sources[rule.NEVER] == 3 and set(t.signs) == {(False, "survivor"), (True, "survivor")}
    rounds = [a_round(NOON, hud=survivor_hud("hooked"))]
    assert set(tool.tally(joined(rounds, matches[:1], partners=["The Invented"]).pairs).signs) == {(True, "survivor")}


def test_another_role_than_the_pages_is_reported():
    rounds = [a_round(NOON, "killer", hud=killer_hud("dead", "dead", "dead", "dead")), a_round(NOON + 3000),
              a_round(NOON + 6000, "")]
    t = tool.tally(joined(rounds, [survived(r.t - 38) for r in rounds]).pairs)
    assert dict(t.roles) == {"other": 1, "same": 1, "none": 1, "risk": 1}


def test_a_day_is_never_split_and_a_night_belongs_to_the_day_before():
    evening, night, noon, third = NOON + 11 * 3600, NOON + 14 * 3600, NOON + DAY, NOON + 9 * DAY
    half = tool.halves([evening, night, noon, third])
    assert [half[records._day(t - tool.DAY_STARTS)] for t in (evening, night, noon, third)] == [0, 0, 1, 0]


def test_the_goal_was_set_before():
    from collections import Counter
    assert tool.goal("survivor", Counter(n=100, wrong=2)).endswith("erfüllt")
    assert tool.goal("survivor", Counter(n=100, wrong=3)).endswith("verfehlt")
    assert tool.goal("survivor", Counter(n=99)).endswith("zu wenige Runden")
    assert tool.goal("killer", Counter(n=60)).endswith("erfüllt")
    assert tool.goal("killer", Counter(n=60, wrong=1)).endswith("verfehlt")
    assert tool.goal("killer", Counter()).endswith("zu wenige Runden")


# ------------------------------------------------------------------ the files
@pytest.fixture
def files(tmp_path):
    """Made-up files with everything a stored line can be; the folder's name must not come out either."""
    folder = tmp_path / "SecretFolder"
    folder.mkdir()
    lines = [json.dumps({"t": NOON - 5 * DAY, "seconds": 600, "map_id": "yard", "map": "Quiet Yard"}), "", "{broken",
             "[1, 2]", json.dumps({"t": NOON + 3 * DAY, "lost": True, "map": "Quiet Yard", "reason": "x"}),
             history._dump(a_round(hud=survivor_hud("hooked"), killer="The Invented")),
             history._dump(a_round(NOON + DAY, hud={"own": "flying", "looks": "many"}))]
    (folder / "rounds.jsonl").write_text("\n".join(lines) + "\n{\"t\": 17", encoding="utf-8")
    matches = [survived(NOON - 5 * DAY - 38), survived(how="dead"), survived(NOON + DAY - 38)]
    (folder / "official.jsonl").write_text("\n\nnothing\n" + "".join(
        json.dumps({**vars(m), "opp": [vars(p) for p in m.opp]}) + "\n" for m in matches), encoding="utf-8")
    (folder / "maps.json").write_text(json.dumps({"maps": [{"id": "yard", "names": {"en": "Quiet Yard"}}]}), encoding="utf-8")
    return folder


def run(folder, capfd, *more):
    code = tool.main([str(folder / "rounds.jsonl"), str(folder / "official.jsonl"), *more])
    out, err = capfd.readouterr()
    return code, out, err


def test_old_empty_and_broken_lines_do_no_harm(files, capfd):
    code, out, err = run(files, capfd, "--maps", str(files / "maps.json"))
    assert code == 0 and err == ""
    assert re.search(r"eigene Zeile am Haken +1 +1 +0 +0 \|", out)
    assert re.search(r"keine Lesung +2 +0 +0 +2 \|", out)            # from before the list was read, and a broken reading
    assert "jede einmal gezählt: 3" in out and "1 Runden ohne erkanntes Ende" in out


def test_only_numbers_come_out_and_nothing_is_written(files, capfd):
    before = {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in files.iterdir()}
    _code, out, err = run(files, capfd, "--maps", str(files / "maps.json"), "--farming-with", "Nobody Known",
                          "--farming-region", "made-up-1")
    for word in ("Quiet", "yard", "Invented", "Survivor One", "Nobody", "made-up", "SecretFolder", "jsonl", "\\", "/",
                 "2026", str(int(NOON)), "12:00"):
        assert word not in out + err, word
    assert {p.name: (p.read_bytes(), p.stat().st_mtime_ns) for p in files.iterdir()} == before


def test_a_file_that_cannot_be_read_is_told_without_its_name(files, capfd):
    (files / "rounds.jsonl").unlink()
    code, out, err = run(files, capfd)
    assert code == 2 and "Nicht lesbar" in out and "SecretFolder" not in out + err and "rounds" not in out + err


def test_empty_files_give_an_empty_result(files, capfd):
    for name in ("rounds.jsonl", "official.jsonl"):
        (files / name).write_bytes(b"")
    code, out, _err = run(files, capfd)
    assert code == 0 and "jede einmal gezählt: 0" in out


def test_only_the_rounds_since_a_day(files, capfd):
    day = datetime.date.fromtimestamp(NOON).isoformat()
    assert "jede einmal gezählt: 2" in run(files, capfd, "--since", day)[1]


def test_the_program_does_not_use_it_yet():
    for name in os.listdir(os.path.join(ROOT, "fogscout")):
        if name.endswith(".py"):
            with open(os.path.join(ROOT, "fogscout", name), encoding="utf-8") as fh:
                assert not re.search(r"\b(round_result|measure_results)\b", fh.read()), name
