"""1.35 (user's release of 3.11.2026: "zusammengefasste Rundenwerte (keine Namen, keine Rohdaten) für
Statistik-Fragen"): what a statistics question sends to Claude and how the answer is read. Pure, no Qt, no network.

``summary`` folds the joined rounds (App._joined: own rounds + official matches) into counts and rates per group –
role, own killer, map, opposing killer, server region, time of day, weekday. Never a single round, never a time
stamp finer than the day of the first and last round, never a player name (the official file holds none; only the
character a player played is used, as a group), never a path, server address, file name or song title. FSC-0022: a
group is named only as this program's own lists name it (``known``) – a killer's name is read from the screen and could
be any text there; all others of a kind are one group (OTHER). Groups with
fewer than ``MIN_GROUP`` rounds are left out, at most ``MAX_GROUPS`` per kind (the most played). And no value of a single
round can be worked out from all that is sent (``_Sent``): not from a total minus groups, nor from groups that overlap.

Claude answers with one text (SCHEMA); the App shows it as plain text only (qt_common.PlainLabel), nothing runs."""
from __future__ import annotations

import collections
import functools
import json
import statistics
import time

import numpy as np

from . import history, official
from .textnorm import fold

MAX_QUESTION = 300               # characters of the question sent at most
MAX_ANSWER = 1200                # characters of the answer shown at most
MAX_GROUPS = 25                  # groups per kind at most (the most played)
MIN_GROUP = 2                    # a group with fewer rounds is left out (one round would be raw data)
MAX_TOKENS = 4096
HOURS = (("night", 0, 6), ("morning", 6, 12), ("afternoon", 12, 18), ("evening", 18, 24))
ROLES = ("killer", "survivor")
OTHER = "other"                  # the one group of everything whose name this program does not know
WEEKDAYS = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")

SYSTEM = ("You answer questions about a player's own Dead by Daylight statistics for Fog Scout, a desktop "
          "companion app. You get a JSON summary of the player's rounds: only counts, averages and rates per group "
          "(role, own killer, map, opposing killer, server region, time of day, weekday, the player's own perks). "
          "With 'this_week' and 'last_week' it is two such summaries to compare. 'kills' is the average "
          "number of survivors killed per killer match (0–4), 'escape' the share of survivor matches escaped, "
          "'n' the number of rounds, 'n_official' how many of them have official match data (kills, escapes and "
          "bloodpoints only exist for those). The group 'other' holds everything whose name the app does not know, and "
          "in 'by_role' the roles with too few rounds. A group or a value that is missing had too few rounds to be "
          "shown; it is not zero. "
          "Answer in the language of the question in at most five short "
          "sentences, with the numbers that support the answer. Base everything on the summary; if it does not "
          "contain what the question needs, say so plainly. Do not invent rounds, players or numbers.")

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["answer"],
          "properties": {"answer": {"type": "string"}}}


def _r(v, digits=2):
    return None if v is None else round(float(v), digits)


class _Group:
    """The rounds of a group; per value those that have it: {number of the round: its value}."""
    __slots__ = ("rounds", "official", "seconds", "kills", "escapes", "bp", "wait", "ping")

    def __init__(self):
        for name in self.__slots__:
            setattr(self, name, {})

    @property
    def n(self) -> int:
        return len(self.rounds)

    def add(self, i: int, r, m):
        self.rounds[i] = 1
        if r.seconds:
            self.seconds[i] = float(r.seconds)
        if r.wait is not None:
            self.wait[i] = float(r.wait)
        if r.ping is not None:
            self.ping[i] = float(r.ping)
        if m is None:
            return
        self.official[i] = 1
        k = official.kills(m)
        if k is not None:
            self.kills[i] = k
        e = official.escaped(m)
        if e is not None:
            self.escapes[i] = 1.0 if e else 0.0
        if m.bp:
            self.bp[i] = float(m.bp)


class _Sent:
    """FSC-0022 (6): what may be sent so that nobody can work out the value of a single round. Each number is a sum (or
    an average, whose count is sent or known) over the rounds that have the value; whoever adds and subtracts such sums
    gets the value of round i exactly when the row "only i" is a combination of the rows sent. So per value the rows sent
    so far are kept as an orthonormal basis, and ``near`` says for each round how much of its own row lies in it (1 = all
    of it). A row that would bring one round to 1 is not sent. This covers a total minus any groups, and groups that
    overlap (perks) with all their unions. It asks for MIN_GROUP = 2: "no single round"."""

    def __init__(self, count: int):
        self._count, self._bases = count, {}

    def may(self, value: str, rounds) -> bool:
        """Whether ``value`` of these rounds may be sent as well – if so it counts as sent."""
        if len(rounds) < MIN_GROUP:
            return False
        size_now, basis, near = self._bases.get(value) or (0, np.zeros((16, self._count)), np.zeros(self._count))
        row = np.zeros(self._count)
        row[list(rounds)] = 1.0
        for _twice in range(2):                          # the second pass takes away what rounding left
            row -= (basis[:size_now] @ row) @ basis[:size_now]
        size = float(row @ row)
        if size < 1e-9:                                  # follows from what is sent already: nothing new
            return True
        row /= size ** 0.5
        then = near + row * row
        if then.max() > 1 - 1e-6:
            return False
        if size_now == len(basis):
            basis = np.concatenate([basis, np.zeros_like(basis)])
        basis[size_now] = row
        self._bases[value] = (size_now + 1, basis, then)
        return True

    def values(self, g: _Group) -> dict | None:
        """The group as it is sent; None = not at all. 1.57.174 (audit): every value needs MIN_GROUP rounds of its own –
        kills only exist for killer matches, escapes for survivor ones."""
        if not self.may("n", g.rounds):
            return None
        d = {"n": g.n}
        if self.may("n_official", g.official):
            d["n_official"] = len(g.official)
        if self.may("minutes", g.seconds):
            d["minutes"] = _r(statistics.fmean(g.seconds.values()) / 60, 1)
        if self.may("kills", g.kills):
            d["kills"] = _r(statistics.fmean(g.kills.values()))
            # with the share of 4K matches the average also gives the kills of all others together
            below = [i for i, k in g.kills.items() if k < 4]
            if not below or self.may("below 4", below):
                d["four_k"] = _r(1 - len(below) / len(g.kills))
        if self.may("escape", g.escapes):
            d["escape"] = _r(statistics.fmean(g.escapes.values()))
        if self.may("bp", g.bp):
            d["bp"] = int(statistics.fmean(g.bp.values()))
        if self.may("queue_s", g.wait):
            d["queue_s"] = int(statistics.median(g.wait.values()))
        if self.may("ping_ms", g.ping):
            d["ping_ms"] = int(statistics.median(g.ping.values()))
        return d


@functools.lru_cache(maxsize=1)
def _lists() -> dict:
    """{kind of name: {folded name: the name as it is sent}} – only from the program's own lists."""
    from . import catalog, lobby, regions, shuffle
    killers = {fold(k): k for k in lobby.KILLERS}
    killers |= {fold(k.removeprefix("The ")): k for k in lobby.KILLERS}
    killers |= {fold(skin): k for skin, k in lobby.SKINS.items()}
    perks = shuffle.perk_names()
    return {"killer": killers, "map": {fold(m): m for m in catalog.known_labels()},
            "region": {fold(c): c for c in regions.NAMES},
            "killer_perk": {fold(p): p for p in perks["K"]}, "survivor_perk": {fold(p): p for p in perks["S"]}}


def known(what: str, name) -> str:
    """FSC-0022 (F06): the name as this program's list has it, OTHER for any other text, "" for none. ``what``: killer,
    map, region, killer_perk, survivor_perk."""
    text = str(name or "").strip()
    return _lists()[what].get(fold(text), OTHER) if text else ""


def _table(groups: dict, sent: _Sent) -> dict:
    """The groups of one kind that may be sent, the most played first – so of two that may not both go, the larger one
    does."""
    ranked = sorted(((k, g) for k, g in groups.items() if g.n >= MIN_GROUP), key=lambda kg: (-kg[1].n, kg[0]))
    out = {str(k): sent.values(g) for k, g in ranked[:MAX_GROUPS]}
    return {k: v for k, v in out.items() if v is not None}


def _opposing_killer(m):
    """The killer a survivor match was against (the character only – never a name)."""
    if m is None or m.role != "survivor":
        return ""
    return next((p.character for p in m.opp if p.role == "killer" and p.character), "")


def summary(rounds, off: dict, include_farming: bool = True) -> dict:
    """The summary Claude sees. ``rounds``: history.Round (App._joined().rounds), ``off``: id(round) -> its
    official.Match. Custom games never count; farming rounds only with ``include_farming``.

    FSC-0022 (6, 20): every round that counts is in ``rounds`` and "all"; roles with fewer than MIN_GROUP rounds are one
    group together (OTHER). What is sent gives no single round away (``_Sent``): "all" first, then the roles, then the
    kinds in this order – a group or a value that would is left out."""
    used = [r for r in rounds if not r.custom and (include_farming or not r.farming)]
    roles = {id(r): _role(r, off.get(id(r))) for r in used}
    played = collections.Counter(roles[id(r)] for r in used)
    out = {"rounds": len(used)}
    if len(used) < MIN_GROUP:
        # 1.55.4 (audit SEC-4): MIN_GROUP held only for the groups – with one round "all" (and the first/last day)
        # were that round's own values. Below MIN_GROUP only the count goes (enough() then says: too few rounds)
        return out
    days = sorted(time.strftime("%Y-%m-%d", time.localtime(r.t)) for r in used)
    out["first_day"], out["last_day"] = days[0], days[-1]
    out["farming_rounds"] = sum(1 for r in used if r.farming)
    kinds = {"by_role": {}, "killer_by_own_killer": {}, "killer_by_map": {}, "survivor_by_map": {},
             "survivor_by_opposing_killer": {}, "by_region": {}, "by_time_of_day": {}, "by_weekday": {},
             "killer_by_own_perk": {}, "survivor_by_own_perk": {}}
    total = _Group()
    for i, r in enumerate(used):
        m = off.get(id(r))
        role = roles[id(r)]
        lt = time.localtime(r.t)
        keys = {"by_role": (role or "unknown") if played[role] >= MIN_GROUP else OTHER,
                "by_region": known("region", r.region),
                "by_time_of_day": next(name for name, a, b in HOURS if a <= lt.tm_hour < b),
                "by_weekday": WEEKDAYS[lt.tm_wday]}
        if role == "killer":
            keys["killer_by_own_killer"] = known("killer", r.killer or (m.character if m is not None else ""))
            keys["killer_by_map"] = known("map", r.map)
        elif role == "survivor":
            keys["survivor_by_map"] = known("map", r.map)
            keys["survivor_by_opposing_killer"] = known("killer", _opposing_killer(m))
        total.add(i, r, m)
        for kind, key in keys.items():
            if key:
                kinds[kind].setdefault(key, _Group()).add(i, r, m)
        if m is not None and role in ROLES:                      # 1.36: the own loadout only (official data)
            for perk in {known(role + "_perk", _name(p)) for p in m.perks or ()} - {""}:
                kinds[role + "_by_own_perk"].setdefault(perk, _Group()).add(i, r, m)
    sent = _Sent(len(used))
    out["all"] = sent.values(total)
    for kind, groups in kinds.items():
        table = _table(groups, sent)
        if table:
            out[kind] = table
    return out


def _role(r, m) -> str:
    role = r.role or (m.role if m is not None else "")
    return role if role in ROLES else ""


def enough(data: dict) -> bool:
    """1.55.4: a summary (or ``week``) holds values worth sending – at least one part reached MIN_GROUP rounds."""
    parts = [data[k] for k in ("this_week", "last_week") if isinstance(data.get(k), dict)] or [data]
    return any("all" in p for p in parts)


def _name(item) -> str:
    """A loadout entry's name ([id, name] in the official file) – never anything about another player."""
    if isinstance(item, (list, tuple)) and len(item) >= 2 and isinstance(item[1], str):
        return item[1].strip()[:60]
    return ""


def week(rounds, off: dict, now: float) -> dict:
    """1.36: this calendar week (Monday to now) and the week before, each summed up like ``summary``."""
    start = history.period_start("week", now)
    this = [r for r in rounds if start <= r.t <= now]
    before = history.period_start("week", start - 1)     # 1.55.5 (review F10): not start − 7 × 24 h (clock change)
    last = [r for r in rounds if before <= r.t < start]
    return {"this_week": summary(this, off), "last_week": summary(last, off)}


def blocks(question: str, data: dict) -> list:
    """1.36: what is sent, as two text blocks – the summary marked for the API's cache (a follow-up question within five
    minutes reads it at a twentieth of the price), the question after it."""
    return [{"type": "text", "text": "Statistics summary:\n" + json.dumps(data, ensure_ascii=False, sort_keys=True),
             "cache_control": {"type": "ephemeral"}},
            {"type": "text", "text": "Question: " + str(question or "").strip()[:MAX_QUESTION]}]


def answer(data: dict) -> str:
    """The answer's text, whitespace folded, at most MAX_ANSWER characters ("" = nothing usable)."""
    return " ".join(str(data.get("answer") or "").split())[:MAX_ANSWER]


def private_words(data: dict) -> set:
    """For the tests: every string value the summary holds (keys and values) – checked against names and paths."""
    found = set()

    def walk(v):
        if isinstance(v, dict):
            for k, x in v.items():
                found.add(str(k))
                walk(x)
        elif isinstance(v, (list, tuple)):
            for x in v:
                walk(x)
        elif isinstance(v, str):
            found.add(v)
    walk(data)
    return found

