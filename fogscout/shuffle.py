"""Shuffle (user's wish): a random Killer and a random perk build – for when one cannot decide, or for a challenge.

Pure and local: the Killers are ``lobby.KILLERS``, the Survivor perks the names the loadout reader knows
(``loadoutnames.json``), the Killer perks ``perkdata.json`` → ``killer_perk_names`` (Dead by Daylight Wiki; a test
keeps it equal to the wiki state of ``tools/check_perkdata.py``). Nothing is read from the game or sent anywhere, and
nothing is chosen in the game – the result is only shown.

The Killer draw is a roulette: a Killer does not come again until every one had its turn (``used`` is kept in the
settings)."""
from __future__ import annotations

import json
import os
import random
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = 4                       # perks in a build


@lru_cache(maxsize=1)
def perk_names() -> dict:
    """{"S": [...], "K": [...]} – every perk's name, sorted; a side whose file cannot be read is empty."""
    out = {"S": [], "K": []}
    try:
        with open(os.path.join(HERE, "loadoutnames.json"), encoding="utf-8") as fh:
            out["S"] = sorted({str(v) for v in json.load(fh).get("perks", {}).values()})
    except (OSError, ValueError, AttributeError):
        pass
    try:
        with open(os.path.join(HERE, "perkdata.json"), encoding="utf-8") as fh:
            out["K"] = sorted({str(v) for v in json.load(fh).get("killer_perk_names", [])})
    except (OSError, ValueError, TypeError):
        pass
    return out


def killers() -> list:
    from .lobby import KILLERS
    return list(KILLERS)


def draw_killer(pool, used, rng=None):
    """(killer, used afterwards): one of ``pool`` that is not in ``used`` – when all had their turn the round starts
    again (never the one drawn last twice in a row). (None, []) for an empty pool."""
    rng = rng or random
    pool = list(dict.fromkeys(pool))
    if not pool:
        return None, []
    used = [k for k in dict.fromkeys(used or ()) if k in pool]
    left = [k for k in pool if k not in used]
    if not left:
        last = used[-1] if used else None
        used = []
        left = [k for k in pool if k != last] or pool
    pick = rng.choice(left)
    return pick, used + [pick]


def draw_perks(side: str, n: int = BUILD, rng=None) -> list:
    """``n`` different perks of the side ("S" / "K"), in alphabetical order; fewer when the list is shorter."""
    rng = rng or random
    names = perk_names().get(side, [])
    return sorted(rng.sample(names, min(n, len(names))))
