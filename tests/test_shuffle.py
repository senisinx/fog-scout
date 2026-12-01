"""1.57.120: the shuffle – a random Killer (a roulette: none twice before all had a turn) and random perk builds."""
import json
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import shuffle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_the_killer_roulette_gives_everyone_a_turn_before_it_starts_over():
    pool = ["a", "b", "c", "d"]
    rng = random.Random(7)
    used, seen = [], []
    for _ in range(4):
        pick, used = shuffle.draw_killer(pool, used, rng)
        seen.append(pick)
    assert sorted(seen) == pool and used == seen
    pick, used = shuffle.draw_killer(pool, used, rng)          # a new round – never the last one again at once
    assert pick != seen[-1] and used == [pick]
    assert shuffle.draw_killer([], ["a"]) == (None, [])
    assert shuffle.draw_killer(["a"], ["a"], rng) == ("a", ["a"])
    pick, used = shuffle.draw_killer(pool, ["gone", "a", "a"], rng)   # a Killer no longer known, a double
    assert pick != "a" and used == ["a", pick]


def test_a_build_is_four_different_perks_of_the_side():
    rng = random.Random(3)
    for side in ("S", "K"):
        names = shuffle.perk_names()[side]
        assert len(names) > 150
        for _ in range(20):
            picks = shuffle.draw_perks(side, rng=rng)
            assert len(picks) == shuffle.BUILD == len(set(picks)) and set(picks) <= set(names)
    assert shuffle.draw_perks("?") == []
    assert not set(shuffle.perk_names()["S"]) & set(shuffle.perk_names()["K"])
    assert len(shuffle.killers()) > 35


def test_the_killer_perk_names_are_the_wikis_perks_that_are_no_survivor_perks():
    """The guard: after ``tools/check_perkdata.py --accept`` saw a new perk, perkdata.json's list follows."""
    with open(os.path.join(ROOT, "tools", "perkdata_wiki.json"), encoding="utf-8") as fh:
        wiki = set(json.load(fh)["perks"])
    names = shuffle.perk_names()
    assert set(names["K"]) == wiki - set(names["S"])
