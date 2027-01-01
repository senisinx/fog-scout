"""FSC-0097: what decides whether a round counts as won or lost – the one rule of every streak (pure).

Stored are observations only (the survivor list's end ``Round.hud``, the result word ``Round.end``, the user's click
``Round.verdict``); the answer is worked out anew at each reading, so a better rule holds for old rounds too. How
often each sign was right is measured by tools/measure_results.py, which asks this same function.
"""
from __future__ import annotations

from typing import NamedTuple

from . import official

WIN_KILLS = 3             # 1.57.118 (user: "3K oder mehr"): a killer round counts as a win for the streaks from here

PAGE, HAND, SURE = "page", "hand", "sure"          # these count: the stats page, the user's own word, the screen
LIKELY, OPEN = "likely", "open"                    # these do not: the user is asked
SKIPPED, NEVER = "skipped", "never"                # "do not count this one"; custom, farming and lost rounds
COUNTS = (PAGE, HAND, SURE)

ASK_AFTER_S = 10.0        # after a round's end: the late looks at the result screen are done by then
ASK_DAYS = 7              # an older round is not asked about any more, it stays open

# the last state of the own row in the survivor list -> (how far it can be trusted, escaped)
OWN_ROW = {"injured": (LIKELY, True), "hooked": (SURE, False), "dead": (SURE, False),
           "escaped": (LIKELY, True), "downed": (LIKELY, False), "carried": (LIKELY, False), "healthy": (OPEN, None)}
# every other sign -> how far it can be trusted. "dead_rows": the page does not count a survivor who lost the
# connection as a kill, the list shows the same symbol (1 round of 17) – the page wins once it is read
OTHER_SIGNS = {"word": SURE, "dead_rows": SURE, "escaped_rows": SURE, "list_win": LIKELY, "list_loss": OPEN,
               "conflict": OPEN, "no_row": OPEN, "few_looks": OPEN, "no_reading": OPEN}


class Call(NamedTuple):
    source: str               # one of the words above
    win: bool | None          # with LIKELY only a guess to show, never to count
    sign: str = ""            # what on the screen said so (OWN_ROW, OTHER_SIGNS), "" when it was not the screen

    @property
    def counted(self):
        """The result a streak may use: True, False or None (this round neither extends nor ends one)."""
        return self.win if self.source in COUNTS else None


def won(role: str, kills=None, escaped=None):
    """1.57.118: a win for the streaks – killer: at least WIN_KILLS kills, survivor: escaped; None = not known."""
    if role == "killer":
        return None if kills is None else kills >= WIN_KILLS
    if role == "survivor":
        return escaped
    return None


def _call(sign: str, win=None) -> Call:
    level = OTHER_SIGNS[sign]
    return Call(level, None if level == OPEN else win, sign)


def _row(role, hud) -> Call:
    """The survivor list's last states alone (``Round.hud``)."""
    if not isinstance(hud, dict):
        return _call("no_reading")
    if (hud.get("looks") or 0) < official.HUD_MIN_LOOKS:
        return _call("few_looks")
    if role == "survivor":
        own = hud.get("own")
        return Call(*OWN_ROW[own], own) if own in OWN_ROW else _call("no_row")
    if (hud.get("dead") or 0) >= WIN_KILLS:
        return _call("dead_rows", True)
    if 4 - (hud.get("escaped") or 0) < WIN_KILLS:
        return _call("escaped_rows", False)
    kills = official.hud_kills(hud)
    if kills is None:
        return _call("no_row")
    win = won(role, kills)
    return _call("list_win" if win else "list_loss", win)


def screen(role, hud, end=None) -> Call:
    """What the screen said of a round played as ``role``: the result word (``Round.end``, survivors only – a killer's
    screen names no result) and the survivor list's last states (``Round.hud``). A word against a symbol that says the
    opposite for good (hooked, dead, escaped) leaves the round open; a row that is only likely gives way to it."""
    if role not in official.ROLES.values():
        return _call("no_reading")
    row = _row(role, hud)
    if role != "survivor" or end not in ("escaped", "dead"):
        return row
    win = end == "escaped"
    if row.win is (not win) and (row.source == SURE or row.sign == "escaped"):
        return _call("conflict")
    return _call("word", win)


def exact_kills(hud):
    """The kills when each of the four rows ended with a symbol of its own (dead, escaped), else None."""
    rows = hud.get("rows") if isinstance(hud, dict) and (hud.get("looks") or 0) >= official.HUD_MIN_LOOKS else None
    return rows.count("dead") if rows and all(s in ("dead", "escaped") for s in rows) else None


def own(r) -> Call:
    """Round ``r`` without the stats page: the user's own word, else what the screen says."""
    if r.verdict in ("W", "L"):
        return Call(HAND, r.verdict == "W")
    if r.verdict == "X":
        return Call(SKIPPED, None)
    return screen(r.role, r.hud, r.end)


def decide(r, m=None) -> Call:
    """Round ``r`` with its official match ``m`` (None: there is none): the page, else the user's own word, else what
    the screen says for sure, else open. A custom or farming round never has a result, whoever says so, nor has a lost
    round (its end was not seen: no length) before its match is known."""
    if r.farming or (r.custom if m is None else m.custom) or (m is None and not r.seconds):
        return Call(NEVER, None)
    win = None if m is None else won(m.role, official.kills(m), official.escaped(m))
    if win is not None:
        return Call(PAGE, win)
    call = own(r)
    return call if m is None or call.source in (HAND, SKIPPED) else Call(OPEN, None)    # the page names none: no guess


def questions(rounds, off: dict, now: float) -> list:
    """The rounds the user is asked about, newest first: [(round, Call)] – normal ones with a role and without a match,
    saved by a version that asks (``Round.asks``), whose result does not count by itself; from ASK_AFTER_S after their
    end for ASK_DAYS. ``rounds`` in time order, ``off``: id(round) -> its official match."""
    out = []
    for r in reversed(rounds):
        if r.t < now - (ASK_DAYS + 1) * 86400:              # called several times a second: not through all the years
            break
        if (not r.asks or r.match_only or r.role not in official.ROLES.values() or id(r) in off
                or not ASK_AFTER_S <= now - (r.t + r.seconds) <= ASK_DAYS * 86400):
            continue
        call = decide(r)
        if call.source in (LIKELY, OPEN):
            out.append((r, call))
    return out


def check(rounds, tied) -> dict:
    """The screen (``screen``) against the stats page over the normal rounds with a match, for the diagnosis:
    {role: {SURE: (same, counted), LIKELY: (same, counted), OPEN: rounds}}. ``tied``: index -> match."""
    out = {role: {SURE: [0, 0], LIKELY: [0, 0], OPEN: 0} for role in ("killer", "survivor")}
    for i, m in tied.items():
        r = rounds[i]
        real = won(m.role, official.kills(m), official.escaped(m))
        if real is None or m.custom or r.custom or r.farming or (r.hud is None and r.end is None):
            continue
        call = screen(m.role, r.hud, r.end)
        if call.source == OPEN:
            out[m.role][OPEN] += 1
        else:
            out[m.role][call.source][0] += call.win is real
            out[m.role][call.source][1] += 1
    return {role: {k: v if k == OPEN else tuple(v) for k, v in d.items()} for role, d in out.items()}
