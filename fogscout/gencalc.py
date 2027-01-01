"""Calculator (pure; generators 1.51, every other area 1.52): how long Survivors with chosen perks need for a
Generator and what a Killer build does to that – and, for healing, movement, vaults, totems, chests, gates, hooks
and the Killer's own actions, the speed after diminishing returns with every modifier listed (``area_lines``), the
best next perk (``suggest``) – for the page "Rechner".

The numbers come from ``perkdata.json`` (Dead by Daylight Wiki, see THIRD_PARTY.md); nothing is read from the game.
A Generator is simulated from event to event instead of one formula, because the effects depend on the moment:
a toolbox runs empty, a kick sends the Survivors away while the Generator regresses, a block freezes it.

Rules used (all from the wiki, retrieved 2026-11-15):
- 90 Charges, 1 Charge/s per Survivor; every further Survivor on the same Generator costs each of them 15 % (co-op
  penalty: 2 → 85 % each, 3 → 70 %, 4 → 55 %).
- positive speed modifiers add up, negative ones multiply (1 + Σ bonus) · Π(1 − malus).
- who has the same number ``gen`` repairs together, each group at a Generator of its own (``parties``).
- diminishing returns (since patch 9.6.0): of several modifiers of one sign, the largest counts fully, the 2nd half,
  the 3rd a quarter, the 4th an eighth, every further 5 %. The wiki exempts only add-ons; the toolbox is counted
  (assumption, can be switched off together with the rule: ``Scenario.diminishing``).
- Skill Checks: 8 % chance per second (40 % with a toolbox), Great +1 % progress, a miss −10 % and 3 s without
  progress. Results use the expected value for the chosen share of Great/missed checks. 1.55.2: perks that change
  the odds (Deadline, One-Two-Three-Four!, Unnerving Presence: "+10 %") add percentage points to the chance per
  second – the wiki gives the odds as a chance per second (8 %, 40 % with a toolbox) and the perks' "+x %" in the
  same unit (assumption: added, not multiplied; relative, +10 % of 8 % would be 0.8 points and hardly a change).
  Technician and (1.56.5) Hex: Huntress Lullaby add to a miss's loss, Deadline halves it, Bardic Inspiration adds
  to every successful check.
- Kick: −5 %, then −0.25 Charges/s until Survivors repaired +5 % again; at most 8 regression events (instant losses
  of ≥ 2.5 %) per Generator.
- All five Generators: what a perk can do only so often in a Trial is counted for the Trial, not once more for every
  Generator (perkdata.json, ``trial``: Pain Resonance has 4 Tokens, Undone and Dead Man's Switch need a hook each time,
  12 at most; ``all_generators``: Grim Embrace blocks all of them at once, so every Survivor meets it once).
  Corrupt Intervention (``start_generators``) blocks 3 of the 7 Generators for the first 120 s: work goes on at the
  other four, only who needs a fifth one earlier waits for the rest of that time. (It ends sooner once a Survivor is
  downed – not counted, the wait is the longest possible one.)
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field, replace

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "perkdata.json")
DT = 0.05                     # s per step while a kicked Generator regresses (its rate changes with the time)
LIMIT_S = 3600.0              # a Generator that is not done after this is reported as never done
MIN_CHARGES = 10.0            # the requirement never goes below this (stacked reductions)
MAX_SURVIVORS = 4
WEIGHTS = (1.0, 0.5, 0.25, 0.125)     # diminishing returns: the largest modifier, the 2nd, 3rd, 4th …
LAST_WEIGHT = 0.05                    # … and every further one


@dataclass
class Data:
    mech: dict
    survivor: dict            # name -> entry
    killer: dict
    toolboxes: dict
    addons: dict
    not_modelled: list
    retrieved: str = ""
    source_state: str = ""
    areas: dict = field(default_factory=dict)        # id -> {"id", "side", "kind", "rows"}
    perks: dict = field(default_factory=dict)        # name -> entry with "effects" (every area but repair)
    medkits: dict = field(default_factory=dict)
    not_modelled_areas: list = field(default_factory=list)
    killers: dict = field(default_factory=dict)      # "The Trapper" -> {"speed", "mode", "alt"}
    killer_addons: dict = field(default_factory=dict)    # name -> {"killer", "effects"} (those that can be calculated)
    item_addons: dict = field(default_factory=dict)      # name -> {"item": "toolbox"/"medkit", "repair", "charges", …}
    killer_addon_lists: dict = field(default_factory=dict)   # Killer -> every add-on of the power (20 names)
    item_addon_lists: dict = field(default_factory=dict)     # kind of item -> every add-on that fits it
    items: dict = field(default_factory=dict)                # kind -> the items without a speed of their own


def load(path: str = FILE) -> Data:
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    return Data(raw["mechanics"], {e["name"]: e for e in raw["survivor"]}, {e["name"]: e for e in raw["killer"]},
                {e["name"]: e for e in raw["toolboxes"]}, {e["name"]: e for e in raw.get("addons", [])},
                list(raw.get("not_modelled", [])), raw.get("retrieved", ""), raw.get("source_state", ""),
                {a["id"]: a for a in raw.get("areas", [])}, {e["name"]: e for e in raw.get("perks", [])},
                {e["name"]: e for e in raw.get("medkits", [])}, list(raw.get("not_modelled_areas", [])),
                {e["name"]: e for e in raw.get("killers", [])}, {e["name"]: e for e in raw.get("killer_addons", [])},
                {e["name"]: e for e in raw.get("item_addons", [])},
                dict(raw.get("killer_addon_lists", {})), dict(raw.get("item_addon_lists", {})),
                dict(raw.get("items", {})))


@dataclass
class Survivor:
    perks: tuple = ()                 # perk names from Data.survivor / Data.perks (unknown names are ignored)
    toolbox: str = ""                 # a name from Data.toolboxes, "" = none
    part: bool = False                # Brand New Part on the toolbox (used on the Generator)
    medkit: str = ""                  # a name from Data.medkits, "" = none (healing others)
    addons: tuple = ()                # names from Data.item_addons (only those of the item in hand count)
    item: str = ""                    # another item in hand (flashlight, key, map, fog vial): no speed of its own
    stacks: float | None = None       # share of this Survivor's Tokens that count (None: Scenario.stacks)
    gen: int = 0                      # which Generator: those of one number are there together, nobody else gives or takes there


@dataclass
class Killer:
    perks: tuple = ()
    counts: dict = field(default_factory=dict)   # perk name -> how often / how many (default: the entry's "default")
    name: str = ""                    # a name from Data.killers ("" = any Killer: the three usual speeds)
    addons: tuple = ()                # names from Data.killer_addons (only those of this Killer count)


@dataclass
class Scenario:
    great: float = 0.5                # share of Skill Checks hit Great (the rest Good)
    miss: float = 0.0                 # share missed
    diminishing: bool = True
    kicks: int = 1                    # kicks on this Generator (0 = the Killer never comes)
    kick_at: float = 0.5              # the Killer comes when the Generator has this share of its progress
    away: float = 20.0                # s the Survivors stay away after a kick
    walk: float = 0.0                 # s between two Generators (five Generators)
    stacks: float = 1.0               # share of a Survivor perk's Tokens/stacks that count (at least one)

    def __post_init__(self):
        self.great = max(0.0, min(self.great, 1.0 - self.miss))    # 1.57.174: 100 % Great and 20 % missed were both


@dataclass
class Result:
    seconds: float | None             # None = not done within LIMIT_S
    rates: list                       # c/s of each repairing Survivor at the start (with skill checks, no toolbox end)
    events: int = 0                   # regression events the Generator took
    lost: float = 0.0                 # Charges lost to the Killer
    notes: list = field(default_factory=list)


def ranked(values, diminishing: bool = True) -> list:
    """The values (all of one sign, as positive numbers) after diminishing returns: largest first, weighted."""
    vals = sorted((v for v in values if v > 0), reverse=True)
    if not diminishing:
        return vals
    return [v * (WEIGHTS[i] if i < len(WEIGHTS) else LAST_WEIGHT) for i, v in enumerate(vals)]


def weights(values, diminishing: bool = True) -> list:
    """For each value (same order as given, sign ignored) the share of it that counts: the largest fully, …"""
    order = sorted(range(len(values)), key=lambda i: -abs(values[i]))
    out = [1.0] * len(values)
    if diminishing:
        for rank, i in enumerate(order):
            out[i] = WEIGHTS[rank] if rank < len(WEIGHTS) else LAST_WEIGHT
    return out


def _count(data: Data, killer: Killer, name: str) -> int:
    e = data.killer[name]
    try:
        return max(0, min(int(killer.counts.get(name, e.get("default", 1))), int(e.get("count", 99))))
    except (TypeError, ValueError):
        return int(e.get("default", 1))


def _known(data: Data, perks, table) -> list:
    out, seen = [], set()
    for p in perks:
        e = table.get(p)
        if not e:
            continue
        key = e.get("group", p)
        if key in seen:                                   # the same perk twice (Overzealous Dull/Hex): the better
            prev = next(i for i, x in enumerate(out) if x.get("group", x["name"]) == key)
            if e.get("value", 0) > out[prev].get("value", 0):
                out[prev] = e
            continue
        seen.add(key)
        out.append(e)
    return out


def slowdown_parts(data: Data, killer: Killer) -> list:
    """[(perk name, share)]: the Killer's repair-speed penalties (as positive shares), before diminishing returns."""
    out = []
    for e in _known(data, killer.perks, data.killer):
        n = _count(data, killer, e["name"])
        if e["kind"] == "slow" and n:
            v = min(e["per"] * n, e["max"])
            if e.get("full_at") and n >= e["full_at"]:
                v = e["full"]
            out.append((e["name"], v))
        elif e["kind"] == "slow_first" and n:
            out.append((e["name"], min(e["first"] + e["per"] * (n - 1), e["max"])))
    return out


def slowdowns(data: Data, killer: Killer) -> list:
    """The Killer's repair-speed penalties (as positive shares), before diminishing returns."""
    return [v for _name, v in slowdown_parts(data, killer)]


def requirement(data: Data, team, first: bool = True, everyone=None) -> tuple:
    """(Charges this Generator needs, notes). ``first``: the one-time reductions (Specialist, Fast Track, Brand New
    Part) are spent on this Generator."""
    need, notes = float(data.mech["charges"]), []
    perks = [e for s in team for e in _known(data, s.perks, data.survivor)]
    # 1.57.174: ``everyone`` = the whole team – what holds for every Generator holds for those of the others as well
    e = next((e for s in everyone or team for e in _known(data, s.perks, data.survivor)
              if e["kind"] == "requirement_all"), None)
    if e is not None:
        need -= e["value"]
        notes.append(f"{e['name']}: −{e['value']:g}")
    if first:
        for e in perks:
            if e["kind"] == "requirement_once":
                need -= e["value"]
                notes.append(f"{e['name']}: −{e['value']:g}")
        for s in team:
            if s.toolbox and (s.part or any(a.get("part") for a in item_addons(data, s))):
                v = data.addons["Brand New Part"]["value"]
                need -= v
                notes.append(f"Brand New Part: −{v:g}")
    return max(MIN_CHARGES, need), notes


def _hyper(data: Data, team, great: float) -> list:
    """Per Survivor: the expected factor on a Great check's bonus (Hyperfocus: +30 % per Token, Tokens kept only
    while every check is Great – stationary share of each Token count)."""
    out = []
    for s in team:
        e = next((x for x in _known(data, s.perks, data.survivor) if x["kind"] == "great_scale"), None)
        if not e or great <= 0:
            out.append(1.0)
            continue
        share = _token_shares(int(e["tokens"]), great)
        out.append(sum(p * (1 + e["value"] * t) for t, p in enumerate(share)))
    return out


def _token_shares(cap: int, great: float) -> list:
    """Hyperfocus: the stationary share of each Token count 0…cap while a check is Great with share ``great``
    (a Token per Great check in a row, all lost on any other result)."""
    g = min(max(great, 0.0), 1.0)
    return [(1 - g) * g ** t for t in range(cap)] + [g ** cap]


def item_kind(data: Data, item: str) -> str:
    """"toolbox", "medkit", "flashlight", "key", "map", "fogvial" – or "" for no item."""
    if item in data.toolboxes:
        return "toolbox"
    if item in data.medkits:
        return "medkit"
    return next((kind for kind, names in data.items.items() if item in names), "")


def _two(chosen, allowed) -> list:
    """The add-ons that are in the two places: of those chosen the first two that fit, each once."""
    return [n for n in dict.fromkeys(chosen) if n in allowed][:2]


def item_addons(data: Data, s: Survivor) -> list:
    """The add-on entries of ``s`` that count: of the two add-ons that fit the item in hand (a toolbox's on a
    toolbox, a med-kit's on a med-kit) those with an effect the calculator knows."""
    kind = "toolbox" if s.toolbox in data.toolboxes else "medkit" if s.medkit in data.medkits else ""
    fit = data.item_addon_lists.get(kind, ())
    return [data.item_addons[n] for n in _two(s.addons, fit) if n in data.item_addons]


def tool_charges(data: Data, s: Survivor) -> float:
    """The Charges of the toolbox in hand with its add-ons (Scraps, Wire Spool); 0 without a toolbox."""
    if s.toolbox not in data.toolboxes:
        return 0.0
    return float(data.toolboxes[s.toolbox]["charges"]) + sum(a.get("charges", 0) for a in item_addons(data, s))


def addon_bonus_parts(data: Data, s: Survivor, toolbox_on: bool = True) -> list:
    """[(add-on name, share)]: the repair-speed bonus of the toolbox's add-ons – never ranked (patch notes 9.6.0:
    modifiers from add-ons are excluded from diminishing returns)."""
    if not (toolbox_on and s.toolbox in data.toolboxes):
        return []
    return [(a["name"], a["repair"]) for a in item_addons(data, s) if a.get("repair")]


def bonus_parts(data: Data, s: Survivor, team, toolbox_on: bool = True, buff: bool = False) -> list:
    """[(name, share)]: the positive repair-speed modifiers of Survivor ``s`` while ``team`` repairs the Generator."""
    k = len(team)
    own = _known(data, s.perks, data.survivor)
    out = []
    for e in own:
        kind = e["kind"]
        if kind == "self":
            out.append((e["name"], e["value"]))
        elif kind == "self_with_others" and k >= 2:
            out.append((e["name"], e["value"]))
    team_perks = [e for m in team for e in _known(data, m.perks, data.survivor)]
    for kind in ("team_per_other", "team", "team_timed"):          # one instance each, for everyone there
        e = next((x for x in team_perks if x["kind"] == kind), None)
        if not e:
            continue
        if kind == "team_per_other" and k >= 2:
            out.append((e["name"], min(e["value"] * (k - 1), e["max"])))
        elif kind == "team":
            out.append((e["name"], e["value"]))
        elif kind == "team_timed" and buff:
            out.append((e["name"], e["value"]))
    if toolbox_on and s.toolbox in data.toolboxes:
        out.append((s.toolbox, data.toolboxes[s.toolbox]["bonus"]))
    return out


def _bonuses(data: Data, s: Survivor, team, toolbox_on: bool, buff: bool) -> list:
    return [v for _name, v in bonus_parts(data, s, team, toolbox_on, buff)]


def speed(data: Data, s: Survivor, team, killer: Killer, scen: Scenario, toolbox_on: bool = True,
          buff: bool = False) -> float:
    """Charges per second Survivor ``s`` adds by repairing (without skill checks)."""
    k = len(team)
    pos = sum(ranked(_bonuses(data, s, team, toolbox_on, buff), scen.diminishing)) + \
        sum(v for _name, v in addon_bonus_parts(data, s, toolbox_on))
    neg = 1.0
    for v in ranked(slowdowns(data, killer), scen.diminishing):
        neg *= max(0.0, 1.0 - v)
    coop = max(0.0, 1.0 - data.mech["coop_penalty"] * (k - 1))
    return data.mech["repair_rate"] * (1.0 + pos) * neg * coop


def _killer_effects(data: Data, killer: Killer) -> dict:
    perks = {e["name"]: e for e in _known(data, killer.perks, data.killer)}
    fx = {"pop": 0, "pop_value": 0.0, "instant": [], "undone": 0, "blocks": 0.0, "start_block": 0.0, "brine": None,
          "overcharge": None, "ruin": 1.0}
    for name, e in perks.items():
        n = _count(data, killer, name)
        kind = e["kind"]
        if kind == "kick_loss":
            fx["pop"] = n
            fx["pop_value"] = e["value"]            # 1.55.2: from perkdata.json, no longer typed in here
        elif kind == "instant":
            fx["instant"] += [e["value"]] * n
        elif kind == "undone":
            fx["undone"] = n
            fx["undone_e"] = e
        elif kind == "block" and n:
            if name.startswith("Corrupt"):
                fx["start_block"] = e["seconds"]
            else:
                fx["blocks"] += e["seconds"] * n
        elif kind == "regress_mult":
            fx["brine"] = e
        elif kind == "overcharge":
            fx["overcharge"] = e
        elif kind == "ruin":
            fx["ruin"] = e["value"]
    return fx


def skill_checks(data: Data, team, killer: Killer | None = None, great: float = 0.0) -> list:
    """1.55.2: per Survivor of ``team`` (all at one Generator) what the perks change about Skill Checks: (added
    chance per second, share of the Generator a missed check costs, extra share every successful check grants).
    A Killer perk can add to both (Unnerving Presence: the chance, Hex: Huntress Lullaby: a miss's cost).
    One-Two-Three-Four! and Bardic Inspiration count once (the stronger of two copies), Bardic only for the others.
    Hyperfocus adds its trigger odds per Token (``chance_per_token``) as the expected value over the Token counts
    at the share ``great`` of Great checks (the same model as ``_hyper``)."""
    killer = killer or Killer()
    own = [_known(data, s.perks, data.survivor) for s in team]
    shared = max((e["value"] for es in own for e in es if e["kind"] == "team_check_chance"), default=0.0)
    enemy = sum(e["value"] for e in _known(data, killer.perks, data.killer) if e["kind"] == "enemy_check_chance")
    enemy_fail = sum(e["value"] for e in _known(data, killer.perks, data.killer)     # 1.56.5: Hex: Huntress Lullaby
                     if e["kind"] == "enemy_check_fail")
    out = []
    for i, es in enumerate(own):
        chance = shared + enemy + sum(e["value"] for e in es if e["kind"] == "check_chance")
        for e in es:
            if e["kind"] == "great_scale" and e.get("chance_per_token") and great > 0:
                chance += sum(p * e["chance_per_token"] * t
                              for t, p in enumerate(_token_shares(int(e["tokens"]), great)))
        fail = data.mech["fail_loss"] + sum(e["value"] for e in es if e["kind"] == "check_fail") + enemy_fail
        for e in es:
            fail *= e.get("fail_mult", 1.0)
        bonus = max((e["value"] for j, x in enumerate(own) if j != i for e in x
                     if e["kind"] == "others_check_bonus"), default=0.0)
        out.append((chance, fail, bonus))
    return out


def _check_chance(data: Data, tool_on: bool, quiet: bool, added: float) -> float:
    """The chance per second of a Skill Check for one Survivor: the base odds (the toolbox's while it is in use)
    plus what the perks add – none with a toolbox whose add-on (Instructions) takes the regular checks away."""
    if tool_on and quiet:
        return 0.0
    m = data.mech
    return min(1.0, (m["skill_check_chance_toolbox"] if tool_on else m["skill_check_chance"]) + added)


def check_chances(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None) -> list:
    """1.56.4: per Survivor of ``team`` (all at one Generator, at its start) (chance per second of a Skill Check
    without the perks, with them) – exactly what ``one_generator`` counts with, for the page to show."""
    scen = scen or Scenario()
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    out = []
    for s, (added, _fail, _bonus) in zip(team, skill_checks(data, team, killer, scen.great)):
        tool_on = tool_charges(data, s) > 0
        quiet = any(a.get("no_checks") for a in item_addons(data, s))
        out.append((_check_chance(data, tool_on, quiet, 0.0), _check_chance(data, tool_on, quiet, added)))
    return out


def check_values(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None) -> list:
    """1.56.4: per Survivor of ``team`` what else the perks make of a Skill Check, each as (without the perks, with
    them) in shares of the Generator: {"fail": what a missed check costs (Technician, Deadline), "great": what a
    Great check adds (Hyperfocus: the expected value at the share of Great checks), "extra": what every successful
    check adds on top (Bardic Inspiration)} – the numbers ``one_generator`` counts with."""
    scen = scen or Scenario()
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    m = data.mech
    hyper = _hyper(data, team, scen.great)
    return [{"fail": (m["fail_loss"], fail), "great": (m["great_bonus"], m["great_bonus"] * hyper[i]),
             "extra": (0.0, bonus)}
            for i, (_added, fail, bonus) in enumerate(skill_checks(data, team, killer, scen.great))]


def one_generator(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None,
                  first: bool = True, buff_s: float = 0.0, tool: list | None = None, everyone=None) -> Result:
    """One Generator repaired by everyone in ``team`` together; the Killer kicks ``scen.kicks`` times when it reaches
    ``scen.kick_at``. ``buff_s``: seconds of Friendly Competition left from the Generator before; ``tool``: the Charges
    left in each toolbox (used up in place); ``everyone``: the whole team, when only a part of it repairs here."""
    killer = killer or Killer()
    scen = scen or Scenario()
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    if not team:
        return Result(None, [])
    m = data.mech
    need, notes = requirement(data, team, first, everyone)
    fx = _killer_effects(data, killer)
    steadfast = max((e["regression"] for s in team for e in _known(data, s.perks, data.survivor)
                     if e["kind"] == "team" and e.get("regression")), default=0.0)     # 1.55.2: from perkdata.json
    hyper = _hyper(data, team, scen.great)
    great_c = m["great_bonus"] * need
    checks = skill_checks(data, team, killer, scen.great)
    if tool is None:
        tool = [tool_charges(data, s) for s in team]
    quiet = [any(a.get("no_checks") for a in item_addons(data, s)) for s in team]     # Instructions: no checks

    memo = {}

    def rates(buff: bool):
        """(progress per second, toolbox drain per Survivor) at this moment, skill checks included – the same for
        every step until a toolbox runs empty or a timed bonus ends (memo)."""
        key = (buff,) + tuple(c > 0 for c in tool)
        if key not in memo:
            memo[key] = _rates(buff)
        return memo[key]

    def _rates(buff: bool):
        total, drain, pause = 0.0, [], 0.0
        for i, s in enumerate(team):
            v = speed(data, s, team, killer, scen, tool[i] > 0, buff)
            chance = _check_chance(data, tool[i] > 0, quiet[i], checks[i][0])
            fail_c, extra_c = checks[i][1] * need, checks[i][2] * need
            total += v + chance * (scen.great * great_c * hyper[i] + max(0.0, 1.0 - scen.miss) * extra_c -
                                   scen.miss * fail_c)
            pause += chance * scen.miss * m["fail_pause"]
            drain.append(v)
        return total * max(0.1, 1.0 - pause), drain

    start_rates = [round(speed(data, s, team, killer, scen, True, buff_s > 0), 4) for s in team]
    t, prog, events, lost, kicks_done = fx["start_block"], 0.0, 0, 0.0, 0
    if fx["start_block"]:
        notes.append(f"Corrupt Intervention: +{fx['start_block']:g} s")
    instant = list(fx["instant"])

    def lose(share: float) -> float:
        nonlocal prog, events, lost
        if events >= m["regression_events"]:
            return 0.0
        c = min(prog, share * need)
        prog -= c
        lost += c
        if share >= m["event_min_loss"]:
            events += 1
        return c

    while prog < need:
        if t > LIMIT_S:
            return Result(None, start_rates, events, lost, notes)
        if kicks_done < scen.kicks and scen.kicks > 0 and prog >= scen.kick_at * need \
                and events < m["regression_events"]:
            # the Killer arrives: the Survivors leave, the Generator is kicked and may take perk effects
            kicks_done += 1
            loss = m["kick_loss"] + (fx["pop_value"] if kicks_done <= fx["pop"] else 0.0)
            oc = fx["overcharge"]
            if oc:
                loss += oc["value"]
            block = 0.0
            if kicks_done == 1 and fx["undone"]:
                e = fx["undone_e"]
                loss += e["value"] * fx["undone"]
                block += e["block"] * fx["undone"]
            lose(loss)
            while instant and events < m["regression_events"]:
                lose(instant.pop(0))
            if kicks_done == 1:
                block += fx["blocks"]
            wait = max(scen.away, block)
            # blocked part: frozen; afterwards regression until the Survivors are back
            free = max(0.0, wait - block)
            step, done = DT, 0.0
            while done < free and prog > 0:
                mult = 1.0                                 # relative to the default rate
                if fx["brine"] and done + block < fx["brine"]["seconds"]:
                    mult *= fx["brine"]["value"]
                if oc and done + block < oc["seconds"]:
                    mult *= oc["from"] + (oc["to"] - oc["from"]) * (done + block) / oc["seconds"]
                mult = max(mult, fx["ruin"])
                mult *= 1.0 - steadfast
                c = min(prog, m["regression_rate"] * mult * step)
                prog -= c
                lost += c
                done += step
            t += wait
            buff_s = max(0.0, buff_s - wait)
            continue
        # 1.52: repairing runs at one rate until something changes – the Generator is done, the Killer comes, a
        # toolbox is empty, a timed bonus ends – so the time jumps to the nearest of these instead of taking
        # thousands of DT steps (measured: a render of the page 4–5 times faster, the same seconds)
        gain, drain = rates(buff_s > 0)
        ahead = []                                     # (seconds until it happens, what, which toolbox)
        if gain > 0:
            ahead.append(((need - prog) / gain, "done", 0))
            goal = scen.kick_at * need
            if kicks_done < scen.kicks and events < m["regression_events"] and prog < goal:
                ahead.append(((goal - prog) / gain, "kick", 0))
        for i, d in enumerate(drain):
            if tool[i] > 0 and d > 0:
                ahead.append((tool[i] / d, "tool", i))
        if buff_s > 0:
            ahead.append((buff_s, "buff", 0))
        if not ahead:                                  # no progress and nothing that would change that
            return Result(None, start_rates, events, lost, notes)
        dt, what, which = min(ahead)
        t += dt
        if what == "done":
            tool[:] = [max(0.0, c - d * dt) for c, d in zip(tool, drain)]
            break
        prog = scen.kick_at * need if what == "kick" else max(0.0, prog + gain * dt)
        for i, d in enumerate(drain):
            if tool[i] > 0:
                tool[i] = 0.0 if what == "tool" and i == which else max(0.0, tool[i] - d * dt)
        buff_s = 0.0 if what == "buff" else max(0.0, buff_s - dt)
    return Result(round(t, 2), start_rates, events, round(lost, 2), notes)


def by_size(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None) -> list:
    """[(number of Survivors, Result without the Killer, Result with the Killer)] for the first 1 … n Survivors."""
    scen = scen or Scenario()
    calm = Scenario(**{**scen.__dict__, "kicks": 0})
    out = []
    for k in range(1, min(len(team), MAX_SURVIVORS) + 1):
        out.append((k, one_generator(data, team[:k], Killer(), calm),
                    one_generator(data, team[:k], killer, scen)))
    return out


def _next_generator(data: Data, killer: Killer, used: dict, once: bool) -> Killer:
    """The Killer's build as it meets one more of the five Generators: what the Trial allows only so often is taken
    from what is left (``used``, kept up to date), what blocks all Generators at once is met only with ``once``. The
    block at the start is no matter of one Generator (``_start_wait``)."""
    counts = dict(killer.counts)
    for e in _known(data, killer.perks, data.killer):
        name = e["name"]
        if e.get("start_generators") or (e.get("all_generators") and not once):
            counts[name] = 0
        elif "trial" in e:
            counts[name] = min(_count(data, killer, name), e["trial"] - used.get(name, 0))
            used[name] = used.get(name, 0) + counts[name]
    return replace(killer, counts=counts)


def _start_wait(data: Data, killer: Killer, number: int, now: float) -> float:
    """Seconds until the Generator ``number`` (0 = the first anyone begins) can be repaired at ``now``: the ones
    that are free are taken first, the rest is blocked from the start (Corrupt Intervention)."""
    return max((e["seconds"] - now for e in _known(data, killer.perks, data.killer) if e.get("start_generators") and
                number >= data.mech["generators"] - e["start_generators"] and e["seconds"] > now), default=0.0)


def parties(team) -> list:
    """The indexes of those who repair together (``Survivor.gen``), the largest group first."""
    groups = {}
    for i, s in enumerate(team):
        groups.setdefault(s.gen, []).append(i)
    return sorted(groups.values(), key=lambda g: (-len(g), g[0]))


def splits(n: int) -> list:
    """Every way ``n`` Survivors can share out, from all together to each alone: (4,), (3, 1), (2, 2), (2, 1, 1), (1, 1, 1, 1)."""
    def rest(left, most):
        if not left:
            return [()]
        return [(k, *r) for k in range(min(left, most), 0, -1) for r in rest(left - k, k)]
    return rest(n, n)


def numbered(gens) -> list:
    """The same groups, their Generators numbered in the order of the Survivors: [3, 0, 3] → [0, 1, 0]."""
    seen = {}
    return [seen.setdefault(g, len(seen)) for g in gens]


def one_time(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None) -> float | None:
    """Seconds of one Generator for the largest group that repairs together, of several as large the quickest."""
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    groups = parties(team)
    times = [one_generator(data, [team[i] for i in g], killer, scen, everyone=team).seconds for g in groups if len(g) == len(groups[0])]
    return min((t for t in times if t is not None), default=None)


def five_together(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None,
                  gens: int = 5) -> float | None:
    """Seconds until ``gens`` Generators are done when the team repairs together, one after the other – or in
    groups (``parties``), each at one of its own."""
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    return _five(data, team, parties(team), killer, scen, gens) if team else None


def five_split(data: Data, team, killer: Killer | None = None, scen: Scenario | None = None,
               gens: int = 5) -> float | None:
    """Seconds until ``gens`` Generators are done when every Survivor repairs alone."""
    return _five(data, team, [[i] for i in range(len(team))], killer, scen, gens) if team else None


def _five(data: Data, team, groups, killer, scen, gens: int) -> float | None:
    """Every group takes the next free Generator when it is done (list scheduling). The one-time reductions go to its first
    one, a toolbox is used up once (1.57.174: every Generator began with a full one), Friendly Competition carries over from
    one Generator of a group to its next."""
    killer, scen, used = killer or Killer(), scen or Scenario(), {}
    free, buffs, firsts = [0.0] * len(groups), [0.0] * len(groups), [True] * len(groups)
    tools = [[tool_charges(data, team[i]) for i in g] for g in groups]
    carry_s = [max((e["seconds"] for i in g for e in _known(data, team[i].perks, data.survivor) if e["kind"] == "team_timed"), default=0.0)
               if len(g) >= 2 else 0.0 for g in groups]
    finish = 0.0
    for number_ in range(gens):
        k = min(range(len(groups)), key=lambda j: free[j])
        wait = _start_wait(data, killer, number_, free[k])
        r = one_generator(data, [team[i] for i in groups[k]], _next_generator(data, killer, used, firsts[k]), scen, first=firsts[k],
                          buff_s=max(0.0, buffs[k] - wait), tool=tools[k], everyone=team)
        if r.seconds is None:
            return None
        firsts[k], buffs[k] = False, max(0.0, carry_s[k] - scen.walk)
        finish = max(finish, free[k] + wait + r.seconds)
        free[k] += wait + r.seconds + scen.walk
    return round(finish, 1)


def fmt(seconds) -> str:
    """"1:23" for the table, "–" when never done."""
    if seconds is None:
        return "–"
    s = int(round(seconds))
    return f"{s // 60}:{s % 60:02d}"


# ---------------------------------------------------------------------------------------------------------------
# Every other area (1.52): healing, movement, vaults, totems, chests, gates, hooks, the Killer's own actions.
# One rule for all of them (wiki "Dead by Daylight Maths", patch notes 9.6.0): speed = (1 + Σ bonus) · Π(1 − malus),
# each sign after diminishing returns – status effects (Haste, Hindered) included, negative modifiers ranked only
# among those of one role. For Haste together with Hindered the wiki gives no formula of its own; the action-speed
# rule is used (assumption, the page says so).
# ---------------------------------------------------------------------------------------------------------------
KILLER = -1                          # the subject "the Killer" (Survivors are 0 … 3)
REPAIR = "repair"


@dataclass
class Part:
    """One modifier of a line: where it comes from, what it says and what of it counts."""
    source: str                       # perk or item name
    value: float                      # nominal share, signed (+0.5, −0.2); 0 for a cap
    weight: float = 1.0               # share that counts after diminishing returns
    when: str = ""                    # condition code ("" = always): injured, gates, boon, hex, trigger, tokens …
    seconds: float = 0.0              # lasts this long (0 = as long as the condition holds)
    stacks: int = 0                   # Tokens/stacks counted in ``value`` (0 = none)
    side: str = "S"                   # whose perk it is
    cap: float | None = None          # the sum of all bonuses is limited to this (Hex: Under Your Thumb)
    exempt: bool = False              # from an add-on: counts fully, is not ranked (patch notes 9.6.0)
    beaten: str = ""                  # does not count: this one of its group does (Exhaustion, Mangled)

    @property
    def counted(self) -> float:
        return 0.0 if self.beaten else self.value * self.weight


@dataclass
class Line:
    """One row of an area for one subject: the base value, the speed factor and the result."""
    area: str
    row: str
    subject: int                      # Survivor index or KILLER
    kind: str                         # "time" (s, lower is faster) or "speed" (m/s)
    base: float | None                # None: only the factor is known
    mult: float
    result: float | None
    parts: list = field(default_factory=list)
    label: str = ""                   # the wiki's own name of the row (a Killer's mode: "Cloaked"), else ""


def acts_in(data: Data, entry: dict, area_id: str) -> bool:
    """The perk has an effect on at least one row of the area."""
    tags = {t for r in data.areas.get(area_id, {}).get("rows", ()) for t in r["tags"]}
    return any(tags & set(f["tags"]) for f in entry.get("effects", ()))


def perk_names(data: Data, side: str, area_id: str) -> list:
    """The perks of a side ("S"/"K") that do something in the area, sorted (repair: the generator lists)."""
    if area_id == REPAIR:
        names = data.survivor if side == "S" else data.killer
    else:
        names = [n for n, e in data.perks.items() if e["side"] == side and acts_in(data, e, area_id)]
    return sorted(names, key=str.lower)


def max_stacks(data: Data, name: str) -> int:
    """The most Tokens a perk's effects count (0 = it has none)."""
    return max((int(f.get("max_n", 0)) for f in data.perks.get(name, {}).get("effects", ())), default=0)


def _effect_value(f: dict, n: int) -> float:
    if "per" not in f:
        return float(f.get("value", 0.0))
    n = max(0, min(int(n), int(f.get("max_n", n))))
    if f.get("full_at") and n >= f["full_at"]:
        return float(f["full"])
    if "first" in f:                                   # the first Token counts differently (Hex: Pentimento)
        return float(f["first"] + f["per"] * (n - 1)) if n >= 1 else 0.0
    v = float(f.get("value", 0.0)) + f["per"] * n
    return max(v, -f["max"]) if "max" in f and v < 0 else min(v, f["max"]) if "max" in f else v


def _stack_count(data: Data, name: str, f: dict, side: str, killer: Killer, scen: Scenario,
                 owner: Survivor | None = None) -> int:
    top = int(f.get("max_n", 0))
    if not top:
        return 0
    if side == "K":
        try:
            had = killer.counts.get(name)               # not in the build yet (calcadvice, shelf): what it gets when it is put in
            return max(0, min(int((data.killer[name].get("default", 1) if name in data.killer else top) if had is None else had), top))
        except (TypeError, ValueError):
            return top
    share = owner.stacks if owner is not None and owner.stacks is not None else scen.stacks   # 1.55: per Survivor
    return max(1, min(top, int(round(top * share))))


def _holds(data: Data, s: Survivor, item) -> bool:
    """The Survivor has an item of this kind in hand ("medkit"; True means the same, "toolbox")."""
    return s.toolbox in data.toolboxes if item == "toolbox" else s.medkit in data.medkits


def killer_addons(data: Data, killer: Killer) -> list:
    """The add-on entries that count: of the two add-ons of the chosen Killer those with an effect the calculator
    knows (an add-on without one still takes its place)."""
    fit = data.killer_addon_lists.get(killer.name, ())
    return [data.killer_addons[n] for n in _two(killer.addons, fit) if n in data.killer_addons]


def killer_addon_names(data: Data, killer_name: str) -> list:
    """Every add-on of a Killer's power (1.54: also those the calculator cannot work out), sorted."""
    return sorted(data.killer_addon_lists.get(killer_name, ()), key=str.lower)


def item_addon_names(data: Data, item: str) -> list:
    """Every add-on that fits an item name (toolbox, med-kit, flashlight, key, map, fog vial), sorted."""
    return sorted(data.item_addon_lists.get(item_kind(data, item), ()), key=str.lower)


def item_names(data: Data) -> list:
    """Every item a Survivor can carry: toolboxes, med-kits, then those without a speed of their own."""
    return list(data.toolboxes) + list(data.medkits) + [n for kind in ("flashlight", "key", "map", "fogvial")
                                                        for n in data.items.get(kind, ())]


def plain_addons(data: Data, item: str = "", addons=(), killer: Killer | None = None) -> list:
    """The chosen add-ons (of an item, or of the Killer) that are in a place but change nothing the calculator
    works out."""
    if killer is not None:
        fit, known = data.killer_addon_lists.get(killer.name, ()), data.killer_addons
        return [n for n in _two(killer.addons, fit) if n not in known]
    return [n for n in _two(addons, data.item_addon_lists.get(item_kind(data, item), ())) if n not in data.item_addons]


def area_rows(data: Data, area_id: str, killer: Killer | None = None) -> list:
    """The rows of an area. The Killer's movement with a Killer chosen: that Killer's own speed (and the speeds
    of the power's modes as the wiki lists them – shown, no perk is applied to them) instead of the three usual."""
    area = data.areas.get(area_id) or {}
    rows = list(area.get("rows", ()))
    k = data.killers.get(killer.name) if killer else None
    if area_id != "k_move" or not k:
        return rows
    out = [{"id": "kbase", "base": k["speed"], "tags": ["kmove"], "label": k.get("mode", "")}]
    out += [{"id": f"kalt{i}", "base": v, "tags": ["kpower"], "label": label}
            for i, (v, label) in enumerate(k.get("alt", ()))]
    return out + [r for r in rows if "carry" in r["tags"]]


def modifiers(data: Data, area_id: str, row: dict, subject: int, team, killer: Killer | None = None,
              scen: Scenario | None = None) -> list:
    """The Parts acting on ``row`` for ``subject`` (a Survivor index or KILLER), weighted by diminishing returns."""
    killer, scen = killer or Killer(), scen or Scenario()
    tags = set(row["tags"])
    found = []                                            # (Part, group)

    def take(name: str, wanted: tuple, holder: Survivor | None = None, owner: Survivor | None = None):
        """``holder``: who does the row (an item in hand may switch an effect off); ``owner``: whose perk it is
        (their Tokens count)."""
        e = data.perks.get(name)
        if not e:
            return
        for f in e["effects"]:
            if f["to"] not in wanted or not tags & set(f["tags"]):
                continue
            if f.get("no_item") and holder is not None and _holds(data, holder, f["no_item"]):
                continue
            n = _stack_count(data, name, f, e["side"], killer, scen, owner)
            v = _effect_value(f, n)
            if not v and "cap" not in f:
                continue
            found.append((Part(name, v, 1.0, f.get("when", ""), float(f.get("seconds", 0.0)), n, e["side"],
                               f.get("cap")), f.get("group", "")))

    def take_addons(wanted: str):
        """The Killer's add-ons: counted fully and never ranked; where an add-on only strengthens an effect of the
        power, the power's own value comes with it (ranked like any modifier, once)."""
        for e in killer_addons(data, killer):
            for f in e["effects"]:
                if f["to"] != wanted or not tags & set(f["tags"]):
                    continue
                power = f.get("power", "")
                found.append((Part(power or e["name"], float(f["value"]), 1.0, f.get("when", ""),
                                   float(f.get("seconds", 0.0)), 0, "K", None, not power),
                              "power:" + power if power else f.get("group", "")))

    if subject == KILLER:
        for name in dict.fromkeys(killer.perks):
            take(name, ("self",))
        take_addons("self")
        owners = {}                                                           # a perk of two Survivors: once,
        for s in team:                                                        # with the Tokens of the first
            for p in s.perks:
                owners.setdefault(p, s)
        for name, owner in owners.items():
            take(name, ("enemy",), owner=owner)
    else:
        me = team[subject]
        for name in dict.fromkeys(me.perks):
            take(name, ("self", "team"), me, me)
        mine = set(me.perks)
        others = {}
        for i, s in enumerate(team):
            if i != subject:
                for p in s.perks:
                    others.setdefault(p, s)
        for name, owner in others.items():
            take(name, ("others",) if name in mine else ("others", "team"), me, owner)
        for name in dict.fromkeys(killer.perks):
            take(name, ("enemy",))
        take_addons("enemy")
        mine = item_addons(data, me)
        if me.medkit in data.medkits:
            if "altruistic" in tags:
                found.append((Part(me.medkit, data.medkits[me.medkit]["bonus"]), ""))
            if "heal" in tags:                             # with the kit in hand: healing others and oneself
                found += [(Part(a["name"], a["heal"], exempt=True), "") for a in mine if a.get("heal")]
        if "sabotage" in tags and me.toolbox in data.toolboxes:
            if data.toolboxes[me.toolbox].get("sabotage"):
                found.append((Part(me.toolbox, data.toolboxes[me.toolbox]["sabotage"]), ""))
            found += [(Part(a["name"], a["sabotage"], exempt=True), "") for a in mine if a.get("sabotage")]
    parts, groups, lost = [], {}, []
    for part, group in found:                             # of one group (Exhaustion perks) only the strongest
        if group:
            best = groups.get(group)
            if best is None or abs(part.value) > abs(best.value) or \
                    (abs(part.value) == abs(best.value) and part.exempt and not best.exempt):
                # the strongest; of two equal ones the add-on's (Mangled from a perk and an add-on: the effect is
                # there once, and an add-on's is never lowered)
                groups[group] = part
                part = best
            if part is not None:
                lost.append((part, group))
        else:
            parts.append(part)
    parts += list(groups.values())
    for part, group in lost:                              # 1.54.1: stays in the breakdown, named as not counting
        if part.source != groups[group].source:           # (before, a chosen perk was simply gone); the power's own
            part.beaten, part.weight = groups[group].source, 0.0     # value named by two add-ons is one thing
            parts.append(part)
    for sign, side in ((1, None), (-1, "S"), (-1, "K")):  # negative modifiers: ranked within their role
        same = [p for p in parts if p.cap is None and not p.exempt and not p.beaten and
                (p.value > 0 if sign > 0 else p.value < 0 and p.side == side)]
        for p, w in zip(same, weights([p.value for p in same], scen.diminishing)):
            p.weight = w
    parts.sort(key=lambda p: (p.value < 0, -abs(p.value)))
    return parts


def factor(parts) -> float:
    """The speed factor of a list of Parts: (1 + Σ bonus, capped) · Π(1 − malus)."""
    pos = sum(p.counted for p in parts if p.value > 0)
    caps = [p.cap for p in parts if p.cap is not None and not p.beaten]
    if caps:
        pos = min(pos, min(caps))
    out = 1.0 + pos
    for p in parts:
        if p.value < 0:
            out *= max(0.0, 1.0 + p.counted)
    return out


def metres(line, part) -> float | None:
    """1.55: what a timed speed modifier is worth in metres on this line – the base speed times the share of
    the factor it brings (as it counts now, after diminishing returns and a cap) times its seconds. None where
    that says nothing (no speed, no duration, not counting)."""
    if line.kind != "speed" or not line.base or not part.seconds or part.beaten or part.cap is not None:
        return None
    rest = [p for p in line.parts if p is not part]
    return line.base * (factor(line.parts) - factor(rest)) * part.seconds


def _can(data: Data, s: Survivor, row: dict) -> bool:
    """The Survivor can do what the row is about with what is in hand: healing oneself needs the med-kit,
    sabotage the toolbox (or Saboteur) – with another item in hand the row is left out. Empty hands: the row
    stays (the item it needs is assumed)."""
    needs = row.get("needs", "")
    if not needs:
        return True
    held = "toolbox" if s.toolbox in data.toolboxes else "medkit" if s.medkit in data.medkits else \
        "other" if s.item else ""
    if held in ("", needs):
        return True
    return needs == "toolbox" and "Saboteur" in s.perks


def area_lines(data: Data, area_id: str, team, killer: Killer | None = None, scen: Scenario | None = None) -> list:
    """Every row of the area for every subject (each Survivor of ``team``, or the Killer)."""
    area = data.areas.get(area_id)
    if not area or area.get("kind") == REPAIR:
        return []
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    subjects = [KILLER] if area["side"] == "K" else list(range(len(team)))
    out = []
    rows = area_rows(data, area_id, killer)
    for subject in subjects:
        for row in rows:
            if subject != KILLER and not _can(data, team[subject], row):
                continue
            parts = modifiers(data, area_id, row, subject, team, killer, scen)
            mult = factor(parts)
            base = row.get("base")
            if base is None or mult <= 0:
                result = None
            else:
                result = base * mult if area["kind"] == "speed" else base / mult
            out.append(Line(area_id, row["id"], subject, area["kind"], base, mult, result, parts,
                            row.get("label", "")))
    return out


def repair_parts(data: Data, team, index: int, killer: Killer | None = None, scen: Scenario | None = None) -> list:
    """The repair-speed modifiers of Survivor ``index`` while those who repair together do (``parties``), as Parts (toolbox
    on, no timed bonus) – the same numbers ``speed`` multiplies."""
    killer, scen = killer or Killer(), scen or Scenario()
    here = next(g for g in parties(team) if index in g)
    pos = [Part(n, v) for n, v in bonus_parts(data, team[index], [team[i] for i in here])]
    neg = [Part(n, -v, side="K") for n, v in slowdown_parts(data, killer)]
    for group in (pos, neg):
        for p, w in zip(group, weights([p.value for p in group], scen.diminishing)):
            p.weight = w
    pos += [Part(n, v, exempt=True) for n, v in addon_bonus_parts(data, team[index])]
    for group in (pos, neg):
        group.sort(key=lambda p: -abs(p.value))
    return pos + neg


@dataclass
class Tip:
    """A perk worth adding: who would take it, and what it changes."""
    name: str
    side: str                         # "S" or "K"
    who: int                          # the Survivor index it was tried on (KILLER for a Killer perk)
    gain: float                       # relative change of the metric (0.12 = 12 %)
    row: str                          # the row it changes most ("" = the Generator)
    before: float | None
    after: float | None
    subject: int = KILLER             # whose row ``row`` is (the taker's own when the perk changes one of theirs)


def _with_perk(team, i: int, name: str) -> list:
    out = list(team)
    s = team[i]
    out[i] = replace(s, perks=tuple(s.perks) + (name,))
    return out


def _line_change(old: Line, new: Line) -> float:
    return new.mult / old.mult - 1.0 if old.mult > 0 else 0.0


def suggest(data: Data, area_id: str, team, killer: Killer | None = None, scen: Scenario | None = None,
            slots: int = 4, top: int = 3) -> dict:
    """{"S": [Tip], "K": [Tip]}: for each side the perks (not chosen yet, a free slot given) that help it most in
    this area – Survivors: faster, the Killer: slower Survivors (or a faster Killer in the Killer's own areas).
    Generators: shown on one Generator, a Killer perk ranked by what it costs on all five (``Tip.gain``)."""
    killer, scen = killer or Killer(), scen or Scenario()
    team = [s for s in team if isinstance(s, Survivor)][:MAX_SURVIVORS]
    out = {"S": [], "K": []}
    if not team or area_id not in data.areas:
        return out
    killer_area = data.areas[area_id]["side"] == "K"
    free, seen = [], set()
    for i, s in enumerate(team):                          # equal builds: the perk is tried on the first only
        build = (tuple(s.perks), s.toolbox, s.part, s.medkit, tuple(s.addons), s.item, s.stacks, s.gen)
        if len(s.perks) < slots and build not in seen:
            seen.add(build)
            free.append(i)
    kill_free = len(killer.perks) < slots

    if area_id == REPAIR:
        base = one_time(data, team, killer, scen)
        if base is None:
            return out
        best = {}
        for name in data.survivor:
            group = data.survivor[name].get("group", name)
            for i in free:
                if any(data.survivor.get(p, {}).get("group", p) == group for p in team[i].perks):
                    continue
                t = one_time(data, _with_perk(team, i, name), killer, scen)
                if t is not None and t < base - 0.05 and (name not in best or t < best[name].after):
                    best[name] = Tip(name, "S", i, (base - t) / base, "", base, t, i)
        out["S"] = sorted(best.values(), key=lambda x: -x.gain)[:top]
        if kill_free:
            tips, five = [], five_together(data, team, killer, scen)
            for name in data.killer:
                if name in killer.perks:
                    continue
                more = replace(killer, perks=tuple(killer.perks) + (name,))
                t = one_time(data, team, more, scen)
                if t is None or t <= base + 0.05:
                    continue
                # ranked by what it costs on all five: a block that is there once, at the start, is not worth its
                # seconds on every Generator (Corrupt Intervention stood first for that)
                late = five_together(data, team, more, scen)
                if five and late is not None and late > five + 0.05:
                    tips.append(Tip(name, "K", KILLER, (late - five) / five, "", base, t))
            out["K"] = sorted(tips, key=lambda x: -x.gain)[:top]
        return out

    lines = area_lines(data, area_id, team, killer, scen)

    def tip(name: str, side: str, who: int, new_lines, want_more: bool):
        changes = [(_line_change(a, b), a, b) for a, b in zip(lines, new_lines)]
        total = sum(c for c, _a, _b in changes)
        if (total if want_more else -total) < 1e-6:
            return None
        sign = 1 if want_more else -1
        own = [x for x in changes if x[1].subject == who and sign * x[0] > 1e-9]       # the taker's own rows first
        c, a, b = max(own or changes, key=lambda x: sign * x[0])
        return Tip(name, side, who, abs(total) / max(1, len({ln.subject for ln in lines})), a.row, a.result, b.result,
                   a.subject)

    best = {}
    for name in perk_names(data, "S", area_id):
        for i in free:
            if name in team[i].perks:
                continue
            t = tip(name, "S", i, area_lines(data, area_id, _with_perk(team, i, name), killer, scen),
                    want_more=not killer_area)
            if t and (name not in best or t.gain > best[name].gain):
                best[name] = t
    out["S"] = sorted(best.values(), key=lambda x: -x.gain)[:top]
    if kill_free:
        tips = []
        for name in perk_names(data, "K", area_id):
            if name in killer.perks:
                continue
            t = tip(name, "K", KILLER,
                    area_lines(data, area_id, team, replace(killer, perks=tuple(killer.perks) + (name,)), scen),
                    want_more=killer_area)
            if t:
                tips.append(t)
        out["K"] = sorted(tips, key=lambda x: -x.gain)[:top]
    return out


# ---------------------------------------------------------------------------------------------------------------
# The page's shelf (FSC-0115): what every perk, item and add-on changes about the one number on display, what the chosen
# ones bring, and how the number comes about step by step. All of it is counted with the functions above.
# ---------------------------------------------------------------------------------------------------------------
METRICS = ("all", "split", "one")    # Generators: all five together, everyone alone, a single one
SAME = 0.005                         # a smaller difference (s, m/s, share) is none


def calc_name(data: Data, name: str) -> str:
    """The name under which the calculator knows a perk: its own, that of the pair it is counted with ("Deadlock" →
    "Deadlock / No Holds Barred") or of the perk it is the same as (perkinfo.origin); else the name as it is."""
    from . import perkinfo
    tables = (data.survivor, data.killer, data.perks)
    for wanted in dict.fromkeys((name, perkinfo.origin(name))):
        if any(wanted in t for t in tables):
            return wanted
        pair = next((n for t in tables for n in t if wanted in n.split(" / ")), "")
        if pair:
            return pair
    return name


def shelf_perks(data: Data, side: str) -> list:
    """Every perk of the side that is in the game, sorted – a perk the calculator has in several forms ("Overzealous
    (Dull Totem)") once per form."""
    from . import perkinfo
    forms = {}
    for n, e in (data.survivor if side == "S" else data.killer).items():
        if e.get("group"):
            forms.setdefault(e["group"], []).append(n)
    out = []
    for n in perkinfo.names(side):
        out += forms.get(n) or [n]
    return sorted(out, key=str.lower)


def metrics(data: Data, area_id: str, killer: Killer | None = None) -> list:
    """What the big number of the area can be: METRICS for Generators, else the area's rows."""
    return list(METRICS) if area_id == REPAIR else [r["id"] for r in area_rows(data, area_id, killer)]


def carry(data: Data, s: Survivor, item: str) -> Survivor:
    """``s`` with this item in hand ("" = none)."""
    kind = item_kind(data, item)
    return replace(s, toolbox=item if kind == "toolbox" else "", medkit=item if kind == "medkit" else "",
                   item=item if kind not in ("", "toolbox", "medkit") else "")


def put(data: Data, team, killer: Killer, who: int, kind: str, name: str) -> tuple:
    """(team, Killer) with one more thing in the build of ``who``: a "perk", an "item" or an "addon"."""
    old = killer if who == KILLER else team[who]
    if kind == "perk":
        new = replace(old, perks=tuple(old.perks) + (calc_name(data, name),))
    elif kind == "addon":
        new = replace(old, addons=tuple(old.addons) + (name,))
    else:
        new = carry(data, old, name)
    return (team, new) if who == KILLER else ([new if i == who else s for i, s in enumerate(team)], killer)


def _numbers(data: Data, area_id: str, metric: str, team, killer: Killer | None, scen: Scenario) -> dict:
    """{(subject, row): value} of the area now – for Generators the one number of ``metric``; a row without a base value
    has its speed factor."""
    if area_id == REPAIR:
        fn = {"split": five_split, "one": one_time}.get(metric, five_together)
        return {(0, REPAIR): fn(data, team, killer, scen)}
    return {(ln.subject, ln.row): ln.mult if ln.base is None else ln.result
            for ln in area_lines(data, area_id, team, killer, scen)}


def number(data: Data, area_id: str, metric: str, team, killer: Killer | None = None, scen: Scenario | None = None,
           subject: int = 0) -> float | None:
    """The number on display: seconds, m/s or – without a base value – the speed factor; None = none."""
    found = _numbers(data, area_id, metric, team, killer or Killer(), scen or Scenario())
    if area_id == REPAIR:
        return found[(0, REPAIR)]
    return found.get((KILLER if data.areas[area_id]["side"] == "K" else subject, metric))


@dataclass
class Effect:
    """What one thing changes about the number on display (``delta``: with it minus without it)."""
    name: str
    state: str = ""                   # "acts", "zero" (counted, changes nothing now), "row" (changes ``row`` instead), "area"
                                      # (has a number in other areas), "open" / "none" (perkinfo), "plain" (no speed at all)
    delta: float = 0.0
    subject: int = 0                  # whose number it is (KILLER, else a Survivor – another one when only theirs changes)
    row: str = ""
    good: bool = True                 # for the one who does what the number is about: faster


def goes_faster(data: Data, area_id: str, row: str, delta: float) -> bool:
    if area_id == REPAIR:
        return delta < 0
    base = next((r.get("base") for r in data.areas[area_id]["rows"] if r["id"] == row), 1.0)
    return delta > 0 if data.areas[area_id]["kind"] == "speed" or base is None else delta < 0


def _effect(data: Data, area_id: str, metric: str, subject: int, name: str, before: dict, after: dict) -> Effect:
    """``subject``: whose number is on display; their own change counts first, then the largest of somebody else's in the
    same row, then the largest in another row."""
    if area_id == REPAIR:
        a, b = before[(0, REPAIR)], after[(0, REPAIR)]
        d = 0.0 if a is None or b is None else b - a
        return Effect(name, "acts" if abs(d) >= SAME else "zero", d, 0, "", d < 0)
    if data.areas[area_id]["side"] == "K":
        subject = KILLER
    moved = {k: after[k] - v for k, v in before.items()
             if v is not None and after.get(k) is not None and abs(after[k] - v) >= SAME}
    for state, keys in (("acts", [k for k in moved if k == (subject, metric)]), ("acts", [k for k in moved if k[1] == metric]),
                        ("row", list(moved))):
        if keys:
            who, row = max(keys, key=lambda k: abs(moved[k]))
            return Effect(name, state, moved[(who, row)], who, row, goes_faster(data, area_id, row, moved[(who, row)]))
    return Effect(name, "zero", 0.0, subject, metric)


def wants_fast(data: Data, area_id: str, who: int) -> bool:
    """The side of ``who`` is helped by what makes the number's subject faster."""
    return (who == KILLER) == (data.areas[area_id]["side"] == "K")


def shelf(data: Data, area_id: str, metric: str, team, killer: Killer, scen: Scenario, who: int, kind: str, names,
          subject: int = 0) -> list:
    """[Effect] of every name for a place of ``who`` that is empty in ``team``/``killer``, the most helpful first; what
    does not act here stays in the list and says so."""
    from . import perkinfo
    known = perkinfo.catalogue()
    before = _numbers(data, area_id, metric, team, killer, scen)
    fast, out = wants_fast(data, area_id, who), []
    for name in names:
        real = calc_name(data, name) if kind == "perk" else name
        if kind == "perk":
            if area_id == REPAIR:
                acts = real in data.survivor or real in data.killer
            else:
                acts = real in data.perks and acts_in(data, data.perks[real], area_id)
            if not acts:
                e = known.get(name) or known.get(real) or {}
                out.append(Effect(name, {"open": "open", "none": "none"}.get(e.get("class"), "area")))
                continue
        else:
            table = data.killer_addons if who == KILLER else \
                {**data.item_addons} if kind == "addon" else {**data.toolboxes, **data.medkits}
            if name not in table:
                out.append(Effect(name, "plain"))
                continue
        got = _effect(data, area_id, metric, subject, name, before,
                      _numbers(data, area_id, metric, *put(data, team, killer, who, kind, name), scen))
        if kind != "perk" and got.state == "zero":
            got.state = "area"                               # a med-kit at a Generator: its number is another area's
        out.append(got)
    order = {"acts": 0, "row": 1, "zero": 2, "area": 3, "open": 4, "none": 5, "plain": 5}

    def rank(e: Effect):
        helps = abs(e.delta) if e.good == fast else -abs(e.delta)
        return order[e.state], -helps if e.state == "acts" else 0.0, e.name.lower()
    return sorted(out, key=rank)


@dataclass
class Gain:
    """What a thing in a place brings now: the number with it minus the number without it."""
    who: int
    kind: str                         # "perk", "item", "addon"
    slot: int
    effect: Effect


def gains(data: Data, area_id: str, metric: str, team, killer: Killer, scen: Scenario, subject: int = 0) -> list:
    """[Gain] for everything chosen, the largest first. An item is taken out with its add-ons, as in the hand."""
    now, out = _numbers(data, area_id, metric, team, killer, scen), []
    holders = [(i, s) for i, s in enumerate(team)] + [(KILLER, killer)]
    for who, b in holders:
        def without(new):
            return _numbers(data, area_id, metric, [new if i == who else s for i, s in enumerate(team)],
                            new if who == KILLER else killer, scen)
        items = [("perk", i, n, lambda i=i: replace(b, perks=b.perks[:i] + b.perks[i + 1:])) for i, n in enumerate(b.perks)]
        if who != KILLER:
            item = b.toolbox or b.medkit or b.item
            items += [("item", 0, item, lambda: carry(data, replace(b, addons=()), ""))] if item else []
        items += [("addon", i, n, lambda i=i: replace(b, addons=b.addons[:i] + b.addons[i + 1:]))
                  for i, n in enumerate(b.addons)]
        for kind, slot, name, less in items:
            out.append(Gain(who, kind, slot, _effect(data, area_id, metric, subject, name, without(less()), now)))
    return sorted(out, key=lambda g: (g.effect.state != "acts", -abs(g.effect.delta) if g.effect.state == "acts" else 0.0))


@dataclass
class Step:
    """One bar of "So kommt die Zeit zustande": from ``start`` to ``end``."""
    kind: str                         # "base", "perks", "tools", "kick", "power" (the Killer's add-ons), "perk", "total"
    start: float
    end: float
    name: str = ""


def steps(data: Data, area_id: str, metric: str, team, killer: Killer, scen: Scenario, subject: int = 0) -> list:
    """How the number comes about: nobody has anything, then the Survivors' perks, their items, the Killer's visit, each of
    the Killer's perks in the order of the build. [] where there is no number (or a Generator is never done)."""
    row = next((r for r in area_rows(data, area_id, killer) if r["id"] == metric), None)
    if area_id != REPAIR and (row is None or row.get("base") is None):
        return []
    calm = replace(scen, kicks=0) if area_id == REPAIR else scen
    bare = [Survivor(stacks=s.stacks) for s in team]
    perks = [replace(b, perks=s.perks) for b, s in zip(bare, team)]
    nobody = replace(killer, perks=(), addons=())
    stages = [("base", "", bare, nobody, calm), ("perks", "", perks, nobody, calm), ("tools", "", team, nobody, calm)]
    if area_id == REPAIR and scen.kicks:
        stages.append(("kick", "", team, nobody, scen))
    if killer.addons and area_id != REPAIR:
        stages.append(("power", "", team, replace(killer, perks=()), scen))
    stages += [("perk", n, team, replace(killer, perks=killer.perks[:i + 1]), scen) for i, n in enumerate(killer.perks)]
    out, last = [], 0.0
    for kind, name, t, k, sc in stages:
        v = number(data, area_id, metric, t, k, sc, subject)
        if v is None:
            return []
        if kind != "base" and abs(v - last) < SAME and kind != "perk":
            continue                                       # nobody has one: no bar
        out.append(Step(kind, last, v, name))
        last = v
    return out + [Step("total", 0.0, last)]


BUILDS_MAX = 60                       # saved builds
NAME_MAX = 60


def clean_builds(raw) -> list:
    """The saved builds of the settings – [{"name", "side", "perks", "item" (the Killer's name), "addons"}] –, whatever a
    hand or a foreign file wrote there: only texts of a sensible length, each name once per side."""
    out, seen = [], set()
    for b in raw if isinstance(raw, list) else []:
        if not isinstance(b, dict) or b.get("side") not in ("S", "K"):
            continue
        name = " ".join(b["name"].split())[:NAME_MAX] if isinstance(b.get("name"), str) else ""

        def texts(key, most):
            got = b.get(key)
            return [t for t in got if isinstance(t, str) and 0 < len(t) <= 80][:most] if isinstance(got, list) else []
        perks, addons = texts("perks", 4), texts("addons", 2)
        item = b.get("item") if isinstance(b.get("item"), str) and len(b["item"]) <= 80 else ""
        if not name or (b["side"], name.lower()) in seen or not (perks or addons or item):
            continue
        seen.add((b["side"], name.lower()))
        out.append({"name": name, "side": b["side"], "perks": perks, "item": item, "addons": addons})
    return out[:BUILDS_MAX]
