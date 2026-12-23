"""How fast a killer's rounds begin (1.57.179): the time to the first hit, down and hook – pure, no Qt.

From ``history.Round.events`` (the survivor list's changes, seconds since the map banner). The list is read from
pixels and a look can miss a change, so a time only counts when nothing says an earlier one was missed: a hook needs
a down before it, a down a hit (a down straight from healthy is its own hit)."""
from __future__ import annotations

import statistics
from dataclasses import dataclass

from .history import normal

KINDS = ("hit", "down", "hook")
MIN_ROUNDS = 3             # fewer rounds of a killer or map give no median
RECENT = 10                # "the last ten rounds" …
MIN_BEFORE = 10            # … are compared once as many lie before them


@dataclass(frozen=True)
class Pace:
    n: int                 # rounds with this time
    median: float
    low: float             # half of the rounds lie between low …
    high: float            # … and high


def firsts(r) -> dict:
    """{"hit"/"down"/"hook": second} of one round – only what is known."""
    first = {}
    for t, kind, _row in r.events or ():
        if kind in KINDS and t < first.get(kind, float("inf")):
            first[kind] = float(t)
    out = {}
    if "hook" in first:
        out["hook"] = first["hook"]
    before_hook = first.get("hook", float("inf"))
    if first.get("down", float("inf")) <= before_hook and "down" in first:
        out["down"] = first["down"]
    hit = min((first[k] for k in ("hit", "down") if k in first), default=None)
    if hit is not None and hit <= before_hook:
        out["hit"] = hit
    return out


def killer_rounds(rounds) -> list:
    """[(round, its firsts)] of the normal killer rounds with a course, oldest first – what all below take, so a
    round's events are gone through once per drawing."""
    found = [(r, firsts(r)) for r in rounds if r.role == "killer" and r.events and normal(r)]
    return sorted((x for x in found if x[1]), key=lambda x: x[0].t)


def paces(rounds, at_least: int = 1) -> dict:
    """{"hit"/"down"/"hook": Pace or None} over ``rounds`` (killer_rounds)."""
    out = {}
    for kind in KINDS:
        v = sorted(f[kind] for _r, f in rounds if kind in f)
        if len(v) < max(1, at_least):
            out[kind] = None
            continue
        q = statistics.quantiles(v, n=4, method="inclusive") if len(v) > 1 else (v[0],) * 3
        out[kind] = Pace(len(v), statistics.median(v), q[0], q[2])
    return out


def groups(rounds, key) -> tuple:
    """([(name, rounds, paces)] of the groups with MIN_ROUNDS, most rounds first; how many groups have fewer)."""
    by = {}
    for x in rounds:
        name = key(x[0])
        if name:
            by.setdefault(name, []).append(x)
    rows = [(name, len(rs), paces(rs, MIN_ROUNDS)) for name, rs in by.items() if len(rs) >= MIN_ROUNDS]
    return sorted(rows, key=lambda x: (-x[1], str(x[0]))), len(by) - len(rows)


def recent(rounds):
    """(paces of the last RECENT rounds, paces of those before) – None until there are enough to compare."""
    if len(rounds) < RECENT + MIN_BEFORE:
        return None
    return paces(rounds[-RECENT:], MIN_ROUNDS), paces(rounds[:-RECENT], MIN_ROUNDS)
