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


def test_the_perks_are_the_wikis_each_on_its_side_and_none_that_never_came():
    """Will to Live, Artefact Hunter, Last Standing, Overconfidence and Tough Runner stood among the Killer perks:
    everything the loadout reader did not know was taken for one, and perks that were never in the game came too."""
    with open(os.path.join(ROOT, "tools", "perkdata_wiki.json"), encoding="utf-8") as fh:
        wiki = json.load(fh)
    names = shuffle.perk_names()
    for side in ("S", "K"):
        assert set(names[side]) == {n for n, s in wiki["sides"].items() if s == side} - set(wiki["unused"])
    assert set(names["S"]) | set(names["K"]) | set(wiki["unused"]) == set(wiki["perks"])
    assert "Will to Live" in names["S"] and not {"In the Dark", "Overconfidence", "Tough Runner"} & set(names["K"])
    with open(os.path.join(ROOT, "fogscout", "loadoutnames.json"), encoding="utf-8") as fh:
        read = set(json.load(fh)["perks"].values())
    assert read <= set(names["S"])                             # what the loadout reader knows is a Survivor's
