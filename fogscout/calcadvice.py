"""What the calculator's page proposes and says in a sentence (pure, FSC-0125): the free places filled, a weak perk swapped, where
a perk that does nothing here does act, which assumption changes the result most, and what stands behind the number. All of it
is counted with gencalc on perkdata.json – a condition counts as met there, so every proposal names the condition of its perk
(``condition``). "Good", never "the best build": places are filled one after the other, not all combinations are tried.

``advise`` takes a few hundred of those counts (0.3–0.6 s for four empty builds): it runs in a thread and asks ``stop`` between
two of them. It reads what it was given and changes nothing."""
from __future__ import annotations

from dataclasses import dataclass, field, replace

from . import gencalc as g
from . import perkinfo

SLOTS = 4
LEAST = {"gen": 0.05, "swap": 1.0}       # s on Generators: what a perk must bring to be proposed for a free place / in place of another
SWAP_SHARE = 0.01                        # … and elsewhere the share of the number a swap must change
LITTLE = 0.02                            # a chosen perk that brings less than this share of the number "brings little"


class Stopped(Exception):
    """The state changed while it was counted: nobody wants this answer any more."""


@dataclass
class Fill:
    """The free places of one side: what goes where, one after the other."""
    side: str                            # "S" / "K"
    who: tuple                           # the builds that were filled
    free: int                            # their free places
    puts: list = field(default_factory=list)          # [(build, perk)]
    before: float | None = None
    after: float | None = None


@dataclass
class Swap:
    """One chosen perk for another."""
    who: int
    slot: int
    old: str
    new: str
    before: float
    after: float
    weight: float = 1.0                  # what of the old one counts (0.5: diminishing returns)
    bigger: str = ""                     # … because of this larger one


@dataclass
class Elsewhere:
    """A chosen perk that does nothing here, and what it does in the area where it does most."""
    who: int
    slot: int
    name: str
    area: str
    row: str
    without: float | None
    now: float | None
    subject: int


@dataclass
class Lever:
    """An assumption, and what its next value up or down would change."""
    key: str
    index: int                           # of the value in its choices
    delta: float


@dataclass
class Advice:
    fill: Fill | None = None
    swap: Swap | None = None
    elsewhere: Elsewhere | None = None


def shown(name: str) -> str:
    """The game's name of what is counted under two ("Dying Light / Cull the Weak" → "Dying Light")."""
    return name.split(" / ")[0]


def same(data: g.Data, name: str) -> str:
    """What makes two choices the same perk (the two kinds of Overzealous, the two names of one perk)."""
    entry = data.survivor.get(name) or data.killer.get(name) or {}
    return entry.get("group") or perkinfo.origin(shown(name))


# ------------------------------------------------------------------ where a perk acts
def works_in(data: g.Data, name: str) -> list:
    """The areas in which the perk changes a number, in the order of the page."""
    real, out = g.calc_name(data, name), []
    for area in data.areas:
        if (real in data.survivor or real in data.killer) if area == g.REPAIR else \
                real in data.perks and g.acts_in(data, data.perks[real], area):
            out.append(area)
    return out


def counts(data: g.Data, team, killer: g.Killer) -> dict:
    """{area: how many of the chosen perks – of both sides – act there}."""
    out = dict.fromkeys(data.areas, 0)
    for name in [n for s in team for n in s.perks] + list(killer.perks):
        for area in works_in(data, name):
            out[area] += 1
    return out


def condition(data: g.Data, name: str, area: str, row: str = "") -> list:
    """When the perk acts there, as [(code of perkdata.json, Tokens, seconds)] – [] = always. Generators have no codes of their
    own: ``(perk, 0, 0)`` for the page's words."""
    real = g.calc_name(data, name)
    if area == g.REPAIR:
        return [(real, 0, 0.0)]
    rows = [r for r in data.areas.get(area, {}).get("rows", ()) if not row or r["id"] == row]
    tags, out = {t for r in rows for t in r["tags"]}, []
    for f in data.perks.get(real, {}).get("effects", ()):
        if tags & set(f["tags"]):
            bit = (f.get("when", ""), int(f.get("max_n", 0)), float(f.get("seconds", 0) or 0))
            if (bit[0] or bit[2]) and bit not in out:
                out.append(bit)
    return out


def shares(data: g.Data, area: str, team, killer: g.Killer, scen: g.Scenario) -> dict:
    """{perk: (what of it counts after diminishing returns, the larger one before it)} for those that do not count fully
    anywhere in the area."""
    best = {}
    groups = [g.repair_parts(data, team, i, killer, scen) for i in range(len(team))] if area == g.REPAIR else \
        [ln.parts for ln in g.area_lines(data, area, team, killer, scen)]
    for parts in groups:
        for p in parts:
            if p.exempt or p.cap is not None:
                continue
            weight = 0.0 if p.beaten else p.weight
            if weight > best.get(p.source, (-1.0, ""))[0]:
                more = [x for x in parts if x is not p and (x.value > 0) == (p.value > 0) and x.weight > p.weight and not x.exempt
                        and x.cap is None]
                best[p.source] = (weight, p.beaten or (min(more, key=lambda x: x.weight).source if more else ""))
    return {n: v for n, v in best.items() if v[0] < 1.0}


def share_in(data: g.Data, area: str, team, killer: g.Killer, scen: g.Scenario, who: int, name: str) -> tuple:
    """(what of ``name`` counts in the build of ``who``, the order it stands in there: ((source, what of it counts), …), the largest
    first – a teammate's perk for the whole team is in it). What does nothing to its own build is looked for in the others'."""
    lines = [(i, g.repair_parts(data, team, i, killer, scen)) for i in range(len(team))] if area == g.REPAIR else \
        [(ln.subject, ln.parts) for ln in g.area_lines(data, area, team, killer, scen)]
    found = [(i == who, p, parts) for i, parts in lines for p in parts if p.source == name]
    if any(own for own, _p, _parts in found):
        found = [x for x in found if x[0]]
    best = None
    for _own, p, parts in found:
        if p.exempt or p.cap is not None:
            return 1.0, ()
        weight = 0.0 if p.beaten else p.weight
        if best is None or weight > best[0]:
            row = [x for x in parts if (x.value > 0) == (p.value > 0) and not x.exempt and x.cap is None and not x.beaten]
            best = (weight, tuple((x.source, x.weight) for x in sorted(row, key=lambda x: -x.weight)))
    return best or (1.0, ())


# ------------------------------------------------------------------ proposals
def _better(data: g.Data, area: str, metric: str, who: int, old, new) -> float:
    """How much the change helps the side of ``who``: positive = it does."""
    if old is None or new is None:
        return 0.0
    delta = new - old
    if abs(delta) < 1e-9:
        return 0.0
    faster = g.goes_faster(data, area, metric, delta)
    return abs(delta) if faster == g.wants_fast(data, area, who) else -abs(delta)


def _names(data: g.Data, area: str, side: str) -> list:
    return [shown(n) for n in g.perk_names(data, side, area)]


def _holders(area: str, team, who: int) -> tuple:
    """The builds the proposals are for: on Generators the whole team works on one number, elsewhere everyone has their own."""
    if who == g.KILLER:
        return (g.KILLER,)
    return tuple(range(len(team))) if area == g.REPAIR else (who,)


def _perks(team, killer, who: int) -> tuple:
    return killer.perks if who == g.KILLER else team[who].perks


def _with(team, killer, who: int, perks: tuple) -> tuple:
    if who == g.KILLER:
        return team, replace(killer, perks=perks)
    return [replace(s, perks=perks) if i == who else s for i, s in enumerate(team)], killer


def room(area: str, team, killer: g.Killer, who: int) -> tuple:
    """The free perk places: (of the builds the proposals are for, of the others on that side)."""
    free = {i: max(0, SLOTS - len(_perks(team, killer, i))) for i in ((g.KILLER,) if who == g.KILLER else range(len(team)))}
    mine = sum(free[i] for i in _holders(area, team, who))
    return mine, sum(free.values()) - mine


def fill(data: g.Data, area: str, metric: str, team, killer: g.Killer, scen: g.Scenario, who: int, subject: int = 0,
         stop=None) -> Fill | None:
    """The free places of ``who``'s side filled: always the perk that helps most now, until none helps any more. None without
    a free place or without a perk that helps."""
    holders = _holders(area, team, who)
    free = sum(max(0, SLOTS - len(_perks(team, killer, i))) for i in holders)
    if not free:
        return None
    names = _names(data, area, "K" if who == g.KILLER else "S")
    now = g.number(data, area, metric, team, killer, scen, subject)
    out = Fill("K" if who == g.KILLER else "S", holders, free, [], now, now)
    least = LEAST["gen"] if area == g.REPAIR else g.SAME
    while len(out.puts) < free:
        best, tried = None, []
        for i in holders:
            build = killer if i == g.KILLER else team[i]
            if len(build.perks) >= SLOTS or build in tried:  # of equal builds the first
                continue
            tried.append(build)
            have = {same(data, p) for p in build.perks}
            for name in names:
                if same(data, name) in have:
                    continue
                if stop is not None and stop():
                    raise Stopped
                t, k = _with(team, killer, i, tuple(build.perks) + (g.calc_name(data, name),))
                value = g.number(data, area, metric, t, k, scen, subject)
                gain = _better(data, area, metric, who, out.after, value)
                if gain >= least and (best is None or gain > best[0] + 1e-9):
                    best = (gain, i, name, value, t, k)
        if best is None:
            break
        _gain, i, name, out.after, team, killer = best
        out.puts.append((i, name))
    return out if out.puts else None


def swap(data: g.Data, area: str, metric: str, team, killer: g.Killer, scen: g.Scenario, who: int, subject: int = 0,
         stop=None) -> Swap | None:
    """The one chosen perk whose change for another helps most – only one that acts here but brings little or counts in part;
    what does nothing here is there for something else (``elsewhere``)."""
    names = _names(data, area, "K" if who == g.KILLER else "S")
    now, parts = g.number(data, area, metric, team, killer, scen, subject), shares(data, area, team, killer, scen)
    if now is None:
        return None
    least, best = LEAST["swap"] if area == g.REPAIR else max(g.SAME, SWAP_SHARE * abs(now)), None
    for i in _holders(area, team, who):
        perks = _perks(team, killer, i)
        for slot, old in enumerate(perks):
            if area not in works_in(data, old):
                continue
            rest = perks[:slot] + perks[slot + 1:]
            weight, bigger = parts.get(old, (1.0, ""))
            brings = _better(data, area, metric, who, g.number(data, area, metric, *_with(team, killer, i, rest), scen, subject), now)
            if weight >= 1.0 and brings >= LITTLE * abs(now):
                continue
            have = {same(data, p) for p in perks}
            for name in names:
                if same(data, name) in have:
                    continue
                if stop is not None and stop():
                    raise Stopped
                t, k = _with(team, killer, i, perks[:slot] + (g.calc_name(data, name),) + perks[slot + 1:])
                value = g.number(data, area, metric, t, k, scen, subject)
                gain = _better(data, area, metric, who, now, value)
                if gain >= least and (best is None or gain > best[0] + 1e-9):
                    best = (gain, Swap(i, slot, shown(old), name, now, value, weight, shown(bigger)))
    return best[1] if best else None


def elsewhere(data: g.Data, area: str, team, killer: g.Killer, scen: g.Scenario, who: int) -> Elsewhere | None:
    """The first chosen perk – of the build picked, then of the others of its side – that does nothing here but something in
    another area, there on the row where it does most."""
    order = [g.KILLER] if who == g.KILLER else [who] + [i for i in range(len(team)) if i != who]
    for i in order:
        perks = _perks(team, killer, i)
        for slot, name in enumerate(perks):
            areas = works_in(data, name)
            if area in areas or not areas:
                continue
            t, k = _with(team, killer, i, perks[:slot] + perks[slot + 1:])
            best = None
            for a in areas:
                rows = g.metrics(data, a, killer)
                e = g.shelf(data, a, rows[0], t, k, scen, i, "perk", [name], max(0, i))[0]
                if e.state not in ("acts", "row"):
                    continue
                row = e.row if a != g.REPAIR else rows[0]
                was, now = (g.number(data, a, row, *x, scen, max(0, e.subject)) for x in ((t, k), (team, killer)))
                size = abs(e.delta / was) if was else 0.0
                if best is None or size > best[0]:
                    best = (size, Elsewhere(i, slot, shown(name), a, row, was, now, e.subject))
            if best:
                return best[1]
    return None


def advise(data: g.Data, area: str, metric: str, team, killer: g.Killer, scen: g.Scenario, who: int, subject: int = 0,
           stop=None) -> Advice | None:
    """All proposals for the build picked (``who``; ``subject`` = whose number is on display), None when ``stop`` said
    that nobody wants them any more. A build of the other side that has nothing to give here: those of the area's own."""
    own = g.KILLER if data.areas[area]["side"] == "K" else subject
    try:
        for one in (who, own):
            out = Advice(fill(data, area, metric, team, killer, scen, one, subject, stop),
                         swap(data, area, metric, team, killer, scen, one, subject, stop),
                         elsewhere(data, area, team, killer, scen, one))
            if out.fill or out.swap or (one == g.KILLER) == (own == g.KILLER):
                break
        return out
    except Stopped:
        return None


# ------------------------------------------------------------------ the assumptions
def levers(data: g.Data, metric: str, team, killer: g.Killer, scen: g.Scenario, choices: dict, now: float | None = None) -> list:
    """[Lever] of the Generators' assumptions, the one that changes the result most first. ``choices``: {field of the
    Scenario: ([its values], index of the one chosen)}; the next value down and the next one up are tried."""
    if now is None:
        now = g.number(data, g.REPAIR, metric, team, killer, scen)
    out = []
    for key, (values, index) in choices.items():
        best = Lever(key, index, 0.0)
        for i in (index - 1, index + 1):
            if now is None or not 0 <= i < len(values):
                continue
            value = g.number(data, g.REPAIR, metric, team, killer, replace(scen, **{key: values[i]}))
            if value is not None and abs(value - now) > abs(best.delta):
                best = Lever(key, i, value - now)
        out.append(best)
    return sorted(out, key=lambda x: -abs(x.delta))


# ------------------------------------------------------------------ the sentence beside the number
@dataclass
class Summary:
    """The building blocks of the sentence: who brings most, what the other side costs, how many places are free."""
    best: tuple = ()                     # (name, delta): the largest help among what is chosen
    worst: tuple = ()                    # (name, delta): the largest hindrance; "" as the name = the kicks themselves
    cost: float = 0.0                    # Generators: what the Killer costs altogether
    free: int = 0                        # free perk places of the side the number is about
    chosen: int = 0                      # perks chosen on that side


def summary(data: g.Data, area: str, metric: str, team, killer: g.Killer, scen: g.Scenario, gains, subject: int = 0) -> Summary:
    """``gains``: gencalc.gains of the same state (what is chosen, with what it brings)."""
    mine = data.areas[area]["side"] == "K"
    builds = [killer] if mine else team
    out = Summary(free=sum(max(0, SLOTS - len(b.perks)) for b in builds), chosen=sum(len(b.perks) for b in builds))
    acts = [x for x in gains if x.effect.state == "acts" and abs(x.effect.delta) >= g.SAME]
    helps = [x for x in acts if x.effect.good]
    harms = [x for x in acts if not x.effect.good]
    if helps:
        x = max(helps, key=lambda x: abs(x.effect.delta))
        out.best = (shown(x.effect.name), x.effect.delta)
    if harms:
        x = max(harms, key=lambda x: abs(x.effect.delta))
        out.worst = (shown(x.effect.name), x.effect.delta)
    if area == g.REPAIR:
        calm = g.number(data, area, metric, team, None, replace(scen, kicks=0), subject)
        now = g.number(data, area, metric, team, killer, scen, subject)
        if calm is not None and now is not None:
            out.cost = now - calm
            bare = g.number(data, area, metric, team, replace(killer, perks=(), addons=()), scen, subject)
            kick = (bare - calm) if bare is not None and scen.kicks else 0.0
            if kick > 0.5 and kick >= (abs(out.worst[1]) if out.worst else 0.0):
                out.worst = ("", kick)
    return out
