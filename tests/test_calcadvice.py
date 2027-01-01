"""FSC-0125: what the calculator proposes (calcadvice.py, pure) – the free places filled, a weak perk swapped, the area where a
perk acts, the assumptions that matter, the building blocks of the sentence. Every proposal must keep what it promises when its
perks are put in, and must be able to say when its perks act."""
from dataclasses import replace

import pytest

from fogscout import app_calc, calcadvice, gencalc
from fogscout.gencalc import KILLER, REPAIR, Killer, Scenario, Survivor

DATA = gencalc.load()
TEAM = [Survivor(perks=("Prove Thyself", "Resilience", "We'll Make It")), Survivor(perks=("Fast Track", "Hyperfocus")),
        Survivor(perks=("Deadline",)), Survivor()]
TRAPPER = Killer(perks=("Pop Goes the Weasel", "Scourge Hook: Pain Resonance"), name="The Trapper")
CHOICES = {"great": ((0.0, 0.5, 1.0), 1), "kicks": ((0, 1, 2), 1), "away": ((0, 10, 20, 30), 2), "walk": ((0, 5), 0)}


def put_in(team, killer, puts):
    for who, name in puts:
        name = gencalc.calc_name(DATA, name)
        if who == KILLER:
            counts = dict(killer.counts, **{name: int(DATA.killer[name].get("default", 1)) if name in DATA.killer
                                            else gencalc.max_stacks(DATA, name) or 1})     # as App._calc_put does
            killer = replace(killer, perks=killer.perks + (name,), counts=counts)
        else:
            team = [replace(s, perks=s.perks + (name,)) if i == who else s for i, s in enumerate(team)]
    return team, killer


def first_row(area, killer=TRAPPER):
    return gencalc.metrics(DATA, area, killer)[0]


@pytest.mark.parametrize("area", list(DATA.areas))
def test_an_empty_killer_is_filled_with_what_stands_there_afterwards(area):
    """Dying Light, Pentimento and Thanatophobia were promised with every Token and put in with their usual number."""
    for metric in gencalc.metrics(DATA, area, Killer()):
        got = calcadvice.fill(DATA, area, metric, TEAM, Killer(), Scenario(), KILLER)
        if got is not None:
            _team, killer = put_in(list(TEAM), Killer(), got.puts)
            assert gencalc.number(DATA, area, metric, TEAM, killer, Scenario(), 0) == pytest.approx(got.after), (metric, got.puts)


@pytest.mark.parametrize("who", [0, KILLER])
@pytest.mark.parametrize("area", list(DATA.areas))
def test_filled_places_bring_what_was_said_in_every_area(area, who):
    metric, team, scen = first_row(area), list(TEAM), Scenario()
    got = calcadvice.fill(DATA, area, metric, team, TRAPPER, scen, who)
    assert team == TEAM and TRAPPER.perks == ("Pop Goes the Weasel", "Scourge Hook: Pain Resonance")       # nothing was changed
    if got is None:
        return
    assert 0 < len(got.puts) <= got.free and {w for w, _n in got.puts} <= set(got.who)
    after, killer = put_in(team, TRAPPER, got.puts)
    assert all(len(b.perks) <= calcadvice.SLOTS for b in (*after, killer))
    for b in (*after, killer):                               # no perk twice in a build, under whatever name
        assert len({calcadvice.same(DATA, p) for p in b.perks}) == len(b.perks)
    assert all(area in calcadvice.works_in(DATA, name) for _w, name in got.puts)
    assert gencalc.number(DATA, area, metric, after, killer, scen, max(0, who)) == pytest.approx(got.after)
    better = gencalc.goes_faster(DATA, area, metric, got.after - got.before) == gencalc.wants_fast(DATA, area, who)
    assert better and got.before == pytest.approx(gencalc.number(DATA, area, metric, team, TRAPPER, scen, max(0, who)))


def test_on_generators_the_whole_team_is_filled_elsewhere_only_the_one_picked():
    got = calcadvice.fill(DATA, REPAIR, "all", TEAM, TRAPPER, Scenario(), 1)
    assert got.who == (0, 1, 2, 3) and got.free == 10 and {w for w, _n in got.puts} == {0, 1, 2, 3}
    assert calcadvice.fill(DATA, "heal", first_row("heal"), TEAM, TRAPPER, Scenario(), 3).who == (3,)


def test_nothing_is_proposed_where_every_place_is_taken():
    full = [Survivor(perks=("Prove Thyself", "Kindred", "Bond", "Adrenaline"))]
    killer = Killer(perks=("Pop Goes the Weasel", "Hex: Ruin", "Bitter Murmur", "Whispers"))
    for who in (0, KILLER):
        assert calcadvice.fill(DATA, REPAIR, "all", full, killer, Scenario(), who) is None


def test_without_a_killer_and_without_a_perk_it_still_counts():
    got = calcadvice.advise(DATA, REPAIR, "all", [Survivor()], Killer(), Scenario(), 0)
    assert got.fill.free == 4 and got.fill.after < got.fill.before and got.swap is None and got.elsewhere is None
    alone = {n for _w, n in got.fill.puts}
    assert not alone & {"Prove Thyself", "Teamwork: Full Circuit"}                       # nobody there to work with
    assert calcadvice.advise(DATA, REPAIR, "all", [Survivor()], Killer(), Scenario(), KILLER).fill.after > got.fill.before


@pytest.mark.parametrize("who", [0, KILLER])
@pytest.mark.parametrize("area", list(DATA.areas))
def test_a_swap_brings_what_was_said_and_never_takes_what_is_there_for_something_else(area, who):
    metric, scen = first_row(area), Scenario()
    got = calcadvice.swap(DATA, area, metric, TEAM, TRAPPER, scen, who)
    if got is None:
        return
    perks = TRAPPER.perks if got.who == KILLER else TEAM[got.who].perks
    assert calcadvice.shown(perks[got.slot]) == got.old and area in calcadvice.works_in(DATA, got.old)
    new = perks[:got.slot] + (gencalc.calc_name(DATA, got.new),) + perks[got.slot + 1:]
    team = [replace(s, perks=new) if i == got.who else s for i, s in enumerate(TEAM)]
    killer = replace(TRAPPER, perks=new) if got.who == KILLER else TRAPPER
    assert gencalc.number(DATA, area, metric, team, killer, scen, max(0, who)) == pytest.approx(got.after)
    assert gencalc.goes_faster(DATA, area, metric, got.after - got.before) == gencalc.wants_fast(DATA, area, who)


def test_the_perk_that_counts_half_is_named_with_the_larger_one():
    got = calcadvice.swap(DATA, REPAIR, "all", TEAM, TRAPPER, Scenario(), 0)
    assert (got.who, got.old, got.weight, got.bigger) == (0, "Resilience", 0.5, "Prove Thyself")
    assert calcadvice.shares(DATA, REPAIR, TEAM, TRAPPER, Scenario()) == {"Resilience": (0.5, "Prove Thyself")}
    assert calcadvice.shares(DATA, REPAIR, TEAM, TRAPPER, Scenario(diminishing=False)) == {}


def test_a_perk_without_effect_here_is_shown_where_it_has_one():
    got = calcadvice.elsewhere(DATA, REPAIR, TEAM, TRAPPER, Scenario(), 0)
    assert (got.who, got.slot, got.name, got.area) == (0, 2, "We'll Make It", "heal")
    assert got.now < got.without and got.now == pytest.approx(gencalc.number(DATA, "heal", got.row, TEAM, TRAPPER, Scenario(), got.subject))
    nothing = [Survivor(perks=("Kindred",))]                 # acts on nothing that is counted: no place to show
    assert calcadvice.works_in(DATA, "Kindred") == [] and calcadvice.elsewhere(DATA, REPAIR, nothing, Killer(), Scenario(), 0) is None


def test_how_many_perks_act_in_each_area():
    many = calcadvice.counts(DATA, TEAM, TRAPPER)
    assert list(many) == list(DATA.areas) and many[REPAIR] == 7 and many["heal"] == 2 and many["k_attack"] == 0
    assert set(calcadvice.counts(DATA, [Survivor()], Killer()).values()) == {0}


def test_the_assumption_that_changes_most_comes_first_and_the_others_keep_out_of_range_steps():
    got = calcadvice.levers(DATA, "all", TEAM, TRAPPER, Scenario(), CHOICES)
    assert [x.key for x in got][0] == "kicks" and {x.key for x in got} == set(CHOICES)
    assert [abs(x.delta) for x in got] == sorted((abs(x.delta) for x in got), reverse=True)
    for x in got:
        values, at = CHOICES[x.key]
        changed = gencalc.number(DATA, REPAIR, "all", TEAM, TRAPPER, replace(Scenario(), **{x.key: values[x.index]}))
        assert abs(x.index - at) <= 1 and changed - gencalc.number(DATA, REPAIR, "all", TEAM, TRAPPER, Scenario()) == pytest.approx(x.delta)


def test_the_building_blocks_of_the_sentence():
    def blocks(team, killer, area=REPAIR, scen=None):
        scen, metric = scen or Scenario(), first_row(area, killer)
        return calcadvice.summary(DATA, area, metric, team, killer, scen, gencalc.gains(DATA, area, metric, team, killer, scen))
    x = blocks(TEAM, TRAPPER)
    assert x.best[0] == "Prove Thyself" and x.best[1] < 0 and x.worst[0] == "" and 0 < x.worst[1] < x.cost and (x.free, x.chosen) == (10, 6)
    calm = blocks(TEAM, Killer(), scen=Scenario(kicks=0))
    assert calm.worst == () and calm.cost == pytest.approx(0)
    empty = blocks([Survivor()] * 4, Killer())
    assert empty.best == () and (empty.free, empty.chosen) == (16, 0)
    assert blocks(TEAM, TRAPPER, "k_attack").free == 2       # the Killer's area: his places


def test_a_count_nobody_wants_any_more_ends_at_once():
    asked = []
    assert calcadvice.advise(DATA, REPAIR, "all", TEAM, TRAPPER, Scenario(), 0, stop=lambda: asked.append(1) or len(asked) > 3) is None
    assert len(asked) == 4


def test_every_perk_that_can_be_proposed_says_when_it_acts():
    """A condition counts as met: a proposal without it would promise too much."""
    for name in gencalc.perk_names(DATA, "S", REPAIR):
        entry = DATA.survivor[gencalc.calc_name(DATA, name)]
        assert app_calc.condition_text(DATA, name, REPAIR), (name, entry.get("when"))
    for name in gencalc.perk_names(DATA, "K", REPAIR):
        assert app_calc.condition_text(DATA, name, REPAIR, count=2), name
    for area in DATA.areas:
        if area == REPAIR:
            continue
        rows = {t for r in DATA.areas[area]["rows"] for t in r["tags"]}
        for side in "SK":
            for name in gencalc.perk_names(DATA, side, area):
                effects = [f for f in DATA.perks[gencalc.calc_name(DATA, name)].get("effects", ()) if rows & set(f["tags"])]
                if effects and any(f.get("when") for f in effects):
                    assert app_calc.condition_text(DATA, name, area), (area, name)
                assert all(f.get("when", "") in app_calc.WHEN or not f.get("when") for f in effects), (area, name)
