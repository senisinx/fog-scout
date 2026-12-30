"""What decides whether a round counts as won or lost: one rule for every streak (pure).

Measured by tools/measure_results.py and used by nothing else so far. Written so that the file can move into fogscout/
as it is: it only asks the program's own functions and holds no copy of their numbers.
"""
from __future__ import annotations

from typing import NamedTuple

from fogscout import official, records

PAGE, HAND, SURE = "page", "hand", "sure"          # these count: the stats page, the user's own word, the screen
LIKELY, OPEN = "likely", "open"                    # these do not: the user is asked
SKIPPED, NEVER = "skipped", "never"                # "do not count this one"; custom and farming rounds
COUNTS = (PAGE, HAND, SURE)

# the last state of the own row in the survivor list -> (how far it can be trusted, escaped)
OWN_ROW = {"injured": (SURE, True), "hooked": (SURE, False), "dead": (SURE, False),
           "escaped": (LIKELY, True), "downed": (LIKELY, False), "carried": (LIKELY, False), "healthy": (OPEN, None)}
OTHER_SIGNS = {"dead_rows": SURE, "escaped_rows": SURE, "list_win": LIKELY, "list_loss": LIKELY, "no_row": OPEN,
               "few_looks": OPEN, "no_reading": OPEN}


class Call(NamedTuple):
    source: str               # one of the words above
    win: bool | None          # with LIKELY only a guess to show, never to count
    sign: str = ""            # what on the screen said so (OWN_ROW, OTHER_SIGNS), "" when it was not the screen

    @property
    def counted(self):
        """The result a streak may use: True, False or None (this round neither extends nor ends one)."""
        return self.win if self.source in COUNTS else None


def screen(role, hud) -> Call:
    """The survivor list's last states alone (``Round.hud``), for a round of ``role``."""
    if role not in official.ROLES.values() or not isinstance(hud, dict):
        return Call(OPEN, None, "no_reading")
    if (hud.get("looks") or 0) < official.HUD_MIN_LOOKS:
        return Call(OPEN, None, "few_looks")
    if role == "survivor":
        level, win = OWN_ROW.get(hud.get("own"), (OPEN, None))
        return Call(level, win, hud["own"] if hud.get("own") in OWN_ROW else "no_row")
    if (hud.get("dead") or 0) >= records.WIN_KILLS:
        return Call(SURE, True, "dead_rows")
    if 4 - (hud.get("escaped") or 0) < records.WIN_KILLS:
        return Call(SURE, False, "escaped_rows")
    res = official.hud_result(role, hud)
    if res is None:
        return Call(OPEN, None, "no_row")
    win = records.won(role, kills=res[1])
    return Call(LIKELY, win, "list_win" if win else "list_loss")


def exact_kills(hud):
    """The kills when each of the four rows ended with a symbol of its own (dead, escaped), else None."""
    rows = hud.get("rows") if isinstance(hud, dict) and (hud.get("looks") or 0) >= official.HUD_MIN_LOOKS else None
    return rows.count("dead") if rows and all(s in ("dead", "escaped") for s in rows) else None


def decide(r, m=None) -> Call:
    """Round ``r`` with its official match ``m`` (None: there is none): the page, else the user's own word, else what
    the screen says for sure, else open. A custom or farming round never has a result."""
    if r.farming or (r.custom if m is None else m.custom):
        return Call(NEVER, None)
    win = None if m is None else records.won(m.role, official.kills(m), official.escaped(m))
    if win is not None:
        return Call(PAGE, win)
    if r.verdict in ("W", "L"):
        return Call(HAND, r.verdict == "W")
    if r.verdict == "X":
        return Call(SKIPPED, None)
    return screen(r.role, r.hud) if m is None else Call(OPEN, None)     # the page has it but names no result: no guess
