"""FSC-0115: the calculator's shelf – every perk of the game with what it changes, what the chosen ones bring, how the
number comes about, and the saved builds."""
import json
import os
import random
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fogscout import config, perkinfo, shuffle  # noqa: E402
from fogscout import gencalc as g  # noqa: E402

D = g.load()
S, K, Sc = g.Survivor, g.Killer, g.Scenario
TEAM = [S(("Déjà Vu", "Resilience", "Hyperfocus", "Prove Thyself"), "Commodious Toolbox", addons=("Wire Spool", "Socket Swivels")),
        S(("Fast Track", "Déjà Vu", "Deadline"), "Engineer's Toolbox"), S(("Bardic Inspiration", "Resilience")), S()]
KILLER = K(("Pop Goes the Weasel", "Scourge Hook: Pain Resonance", "Deadlock / No Holds Barred"), {}, "The Nurse")


def shelf(area, metric, who, kind="perk", names=None, team=TEAM, killer=KILLER, subject=0):
    names = names or g.shelf_perks(D, "K" if who == g.KILLER else "S")
    return g.shelf(D, area, metric, team, killer, Sc(), who, kind, names, subject)


def test_the_shelf_has_every_perk_of_the_game_and_says_what_each_is():
    for side, who in (("S", 3), ("K", g.KILLER)):
        names = g.shelf_perks(D, side)
        playable = [n for n in perkinfo.names(side) if n != "Overzealous"]          # (in two forms)
        assert set(playable) <= set(names) and len(names) == len(set(names))
        for area in D.areas:
            metric = g.metrics(D, area, KILLER)[0]
            found = shelf(area, metric, who)
            assert sorted(e.name for e in found) == sorted(names)                   # nothing is hidden
            for e in found:
                cls = perkinfo.catalogue().get(e.name, {}).get("class", "calculated")
                assert (e.state in ("open", "none")) == (cls != "calculated"), e
                assert (e.delta != 0) == (e.state in ("acts", "row")), e
    assert {"Overzealous (Dull Totem)", "Overzealous (Hex Totem)"} <= set(g.shelf_perks(D, "S"))


def test_both_names_of_a_pair_are_counted():
    for name, real in (("Deadlock", "Deadlock / No Holds Barred"), ("No Holds Barred", "Deadlock / No Holds Barred"),
                       ("Cull the Weak", "Dying Light / Cull the Weak"), ("Sole Survivor", "Down to the Last"),
                       ("Scourge Hook: Gift of Pain", "Scourge Hook: Weeping Wounds"), ("Prove Thyself", "Prove Thyself"),
                       ("Batteries Included", "Batteries Included"), ("no such perk", "no such perk")):
        assert g.calc_name(D, name) == real
    for n, e in perkinfo.catalogue().items():
        if e["class"] == "calculated" and n != "Overzealous":
            real = g.calc_name(D, n)
            assert real in D.survivor or real in D.killer or real in D.perks, n
    by = {e.name: e for e in shelf("repair", "all", g.KILLER)}
    assert by["Scourge Hook: Gift of Pain"].delta == by["Scourge Hook: Weeping Wounds"].delta > 0


def test_the_shelf_sorts_by_what_helps_the_side_whose_place_it_is():
    found = shelf("repair", "all", 3)
    before = g.five_together(D, TEAM, KILLER, Sc())
    after = g.five_together(D, TEAM[:3] + [S((found[0].name,))], KILLER, Sc())
    assert found[0].state == "acts" and found[0].delta == pytest.approx(after - before) and found[0].good
    acts = [e.delta for e in found if e.state == "acts"]
    assert acts == sorted(acts) and [e.state for e in found[:len(acts)]] == ["acts"] * len(acts)
    zero = next(e for e in found if e.name == "Prove Thyself")                       # somebody else brought it already
    assert zero.state == "zero" and zero.delta == 0
    worst = shelf("repair", "all", g.KILLER)
    assert worst[0].delta > worst[1].delta > 0 and not worst[0].good
    # the Killer's own areas: what makes the Killer faster comes first on the Killer's shelf
    best = shelf("k_action", "break", g.KILLER)
    assert best[0].delta < 0 and best[0].good and best[0].subject == g.KILLER


def test_the_shelf_shows_the_number_of_the_chosen_survivor_or_says_whose_it_is():
    found = {e.name: e for e in shelf("heal", "heal_other", 3, subject=3)}
    assert found["Botany Knowledge"].subject == 3 and found["Botany Knowledge"].delta < 0
    rows = [e for e in found.values() if e.state == "row"]                           # they change another row
    assert rows and all(e.row != "heal_other" for e in rows)
    others = [e for e in found.values() if e.state == "acts" and e.subject != 3]
    assert others and all(e.row == "heal_other" for e in others)                     # … and they somebody else's time
    assert found["Prove Thyself"].state == "area"                                    # it has a number, on Generators
    # a row without a base value: the change of the speed itself, more is faster
    pick = {e.name: e for e in shelf("k_action", "pickup", g.KILLER)}
    assert any(e.state == "acts" and e.delta > 0 and e.good for e in pick.values())


def test_items_and_add_ons_stand_on_the_shelf_too():
    team = TEAM[:3] + [S((), "Toolbox")]
    items = {e.name: e for e in shelf("repair", "all", 3, "item", g.item_names(D))}
    assert items["Commodious Toolbox"].delta < 0
    assert items["First Aid Kit"].state == "area" and items[D.items["flashlight"][0]].state == "plain"
    addons = {e.name: e for e in shelf("repair", "all", 3, "addon", g.item_addon_names(D, "Toolbox"), team)}
    assert addons["Brand New Part"].delta < 0 and set(addons) == set(D.item_addon_lists["toolbox"])
    power = shelf("move", "run", g.KILLER, "addon", g.killer_addon_names(D, "The Nurse"))
    assert len(power) == 20 and any(e.state == "plain" for e in power)


def test_what_the_chosen_things_bring_is_the_number_without_them():
    now = g.five_together(D, TEAM, KILLER, Sc())
    found = g.gains(D, "repair", "all", TEAM, KILLER, Sc())
    assert len(found) == 4 + 3 + 2 + 3 + 2 + 2                                      # perks, items, add-ons – each once
    sizes = [abs(x.effect.delta) for x in found if x.effect.state == "acts"]
    assert sizes == sorted(sizes, reverse=True)
    one = next(x for x in found if (x.who, x.kind, x.slot) == (2, "perk", 0))
    less = g.five_together(D, TEAM[:2] + [S(("Resilience",))] + TEAM[3:], KILLER, Sc())
    assert one.effect.name == "Bardic Inspiration" and one.effect.delta == pytest.approx(now - less) and one.effect.good
    pain = next(x for x in found if x.effect.name == "Scourge Hook: Pain Resonance")
    assert pain.who == g.KILLER and pain.effect.delta > 0 and not pain.effect.good
    tool = next(x for x in found if (x.who, x.kind) == (0, "item"))                  # taken out with its add-ons
    bare = g.five_together(D, [S(TEAM[0].perks)] + TEAM[1:], KILLER, Sc())
    assert tool.effect.delta == pytest.approx(now - bare)
    assert g.gains(D, "repair", "all", [S()], K(), Sc()) == []


def test_the_steps_lead_from_nobody_having_anything_to_the_number_on_display():
    for metric in g.METRICS:
        bars = g.steps(D, "repair", metric, TEAM, KILLER, Sc())
        assert [b.kind for b in bars] == ["base", "perks", "tools", "kick", "perk", "perk", "perk", "total"]
        assert all(a.end == b.start for a, b in zip(bars[:-1], bars[1:-1]))
        assert bars[-1].start == 0 and bars[-1].end == bars[-2].end == g.number(D, "repair", metric, TEAM, KILLER, Sc())
        calm = {"all": g.five_together, "split": g.five_split, "one": lambda *a: g.one_generator(*a).seconds}[metric]
        assert bars[0].end == calm(D, [S()] * 4, None, Sc(kicks=0)) and bars[2].end == calm(D, TEAM, None, Sc(kicks=0))
    assert [b.kind for b in g.steps(D, "repair", "all", [S()], K(), Sc(kicks=0))] == ["base", "total"]
    bars = g.steps(D, "heal", "heal_other", [S(("Botany Knowledge",), medkit="First Aid Kit")], K(), Sc())
    assert [b.kind for b in bars] == ["base", "perks", "tools", "total"] and bars[0].end == 16.0
    assert g.steps(D, "k_action", "pickup", TEAM, KILLER, Sc()) == []               # no base value, no bars
    assert g.steps(D, "repair", "no such", TEAM, KILLER, Sc())[-1].end == g.five_together(D, TEAM, KILLER, Sc())


def test_saved_builds_are_only_what_is_a_build(tmp_path):
    good = {"name": "Gen", "side": "S", "perks": ["Prove Thyself"], "item": "Toolbox", "addons": ["Scraps"]}
    odd = [good, dict(good, name=" gen "), dict(good, side="X"), dict(good, name=3), dict(good, name="No", perks=[], item="", addons=[]),
           dict(good, name="A" * 500, perks=["a", 3, None, "b", "c", "d", "e"], item=["x"], addons="Scraps"), 7, None, "x",
           dict(good, side="K", item="The Nurse")]
    clean = g.clean_builds(odd)
    assert [b["name"] for b in clean] == ["Gen", "A" * g.NAME_MAX, "Gen"] and clean[0] == good
    assert clean[1]["perks"] == ["a", "b", "c", "d"] and clean[1]["item"] == "" and clean[1]["addons"] == []
    assert all(g.clean_builds(x) == [] for x in (None, {}, "x", 4))
    assert len(g.clean_builds([dict(good, name=str(i)) for i in range(500)])) == g.BUILDS_MAX
    # … and that is what the settings take from a foreign file
    for stored, want in ((odd, clean), ({"a": 1}, []), ("x", [])):
        path = tmp_path / "settings.json"
        path.write_text(json.dumps({"calc_builds": stored, "calc_steps": "yes"}), encoding="utf-8")
        s = config.Settings(str(path))
        assert s.get("calc_builds") == want and s.get("calc_steps") is False
    assert config.reset_data({"calc_builds": clean})["calc_builds"] == clean         # the user's own, a reset keeps them


def test_a_rolled_build_never_has_both_names_of_one_perk():
    rng = random.Random(1)
    for side in ("S", "K"):
        for _ in range(3000):
            picks = shuffle.draw_perks(side, rng=rng)
            assert len({perkinfo.origin(p) for p in picks}) == len(picks) == 4, picks
