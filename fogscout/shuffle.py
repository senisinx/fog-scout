"""Shuffle (user's wish): a random Killer and a random perk build – for when one cannot decide, or for a challenge.

Pure and local: the Killers are ``lobby.KILLERS``, the perks of both sides those of ``perkinfo.catalogue`` that are in
the game (Dead by Daylight Wiki; a test keeps it equal to the wiki state of ``tools/check_perkdata.py``). Nothing is read from the game or sent anywhere, and
nothing is chosen in the game – the result is only shown.

The Killer draw is a roulette: a Killer does not come again until every one had its turn (``used`` is kept in the
settings)."""
from __future__ import annotations

import random
from functools import lru_cache

BUILD = 4                       # perks in a build


@lru_cache(maxsize=1)
def perk_names() -> dict:
    """{"S": [...], "K": [...]} – every perk of the game, sorted; empty when the file cannot be read."""
    from . import perkinfo
    return {side: perkinfo.names(side) for side in ("S", "K")}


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
    """``n`` different perks of the side ("S" / "K"), in alphabetical order; fewer when the list is shorter. A perk with
    two names (perkinfo.origin: "Will to Live" and "Decisive Strike") comes under one of them at most."""
    from .perkinfo import origin
    rng = rng or random
    names, out = perk_names().get(side, []), {}
    for name in rng.sample(names, len(names)):
        out.setdefault(origin(name), name)
        if len(out) >= n:
            break
    return sorted(out.values())
