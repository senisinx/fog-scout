"""1.35 (user's release of 3.11.2026: "zusammengefasste Rundenwerte (keine Namen, keine Rohdaten) für
Statistik-Fragen"): what a statistics question sends to Claude and how the answer is read. Pure, no Qt, no network.

``summary`` folds the joined rounds (App._joined: own rounds + official matches) into counts and rates per group –
role, own killer, map, opposing killer, server region, time of day, weekday. Never a single round, never a time
stamp finer than the day of the first and last round, never a player name (the official file holds none; only the
character a player played is used, as a group), never a path, server address, file name or song title. FSC-0022: a
group is named only as this program's own lists name it (``known``) – a killer's name is read from the screen and could
be any text there; all others of a kind are one group (OTHER). Groups with
fewer than ``MIN_GROUP`` rounds are left out, at most ``MAX_GROUPS`` per kind (the most played).

Claude answers with one text (SCHEMA); the App shows it as plain text only (qt_common.PlainLabel), nothing runs."""
from __future__ import annotations

import functools
import json
import statistics
import time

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
          "bloodpoints only exist for those). The group 'other' holds everything whose name the app does not know. "
          "Answer in the language of the question in at most five short "
          "sentences, with the numbers that support the answer. Base everything on the summary; if it does not "
          "contain what the question needs, say so plainly. Do not invent rounds, players or numbers.")

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["answer"],
          "properties": {"answer": {"type": "string"}}}


def _r(v, digits=2):
    return None if v is None else round(float(v), digits)


class _Group:
    __slots__ = ("n", "seconds", "kills", "escapes", "bp", "wait", "ping", "official")

    def __init__(self):
        self.n = 0
        self.seconds, self.kills, self.escapes, self.bp, self.wait, self.ping = [], [], [], [], [], []
        self.official = 0

    def add(self, r, m):
        self.n += 1
        if r.seconds:
            self.seconds.append(float(r.seconds))
        if r.wait is not None:
            self.wait.append(float(r.wait))
        if r.ping is not None:
            self.ping.append(float(r.ping))
        if m is None:
            return
        self.official += 1
        k = official.kills(m)
        if k is not None:
            self.kills.append(k)
        e = official.escaped(m)
        if e is not None:
            self.escapes.append(1.0 if e else 0.0)
        if m.bp:
            self.bp.append(float(m.bp))

    def out(self) -> dict:
        """1.57.174 (audit): every value needs MIN_GROUP rounds of its own – kills only exist for killer matches,
        escapes for survivor ones: a group of one of each sent both rounds' own results."""
        d = {"n": self.n}
        if self.official:
            d["n_official"] = self.official
        if len(self.seconds) >= MIN_GROUP:
            d["minutes"] = _r(statistics.fmean(self.seconds) / 60, 1)
        if len(self.kills) >= MIN_GROUP:
            d["kills"] = _r(statistics.fmean(self.kills))
            d["four_k"] = _r(sum(1 for k in self.kills if k >= 4) / len(self.kills))
        if len(self.escapes) >= MIN_GROUP:
            d["escape"] = _r(statistics.fmean(self.escapes))
        if len(self.bp) >= MIN_GROUP:
            d["bp"] = int(statistics.fmean(self.bp))
        if len(self.wait) >= MIN_GROUP:
            d["queue_s"] = int(statistics.median(self.wait))
        if len(self.ping) >= MIN_GROUP:
            d["ping_ms"] = int(statistics.median(self.ping))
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


def _counts(g: _Group) -> tuple:
    """How many rounds stand behind each value of a group (``out``): rounds, official, length, kills, escapes, BP,
    wait, ping."""
    return (g.n, g.official, len(g.seconds), len(g.kills), len(g.escapes), len(g.bp), len(g.wait), len(g.ping))


def _thin(counts) -> bool:
    return any(0 < c < MIN_GROUP for c in counts)


def _table(groups: dict, ref: _Group | None = None, partition: bool = True) -> dict:
    """1.57.194: ``ref`` = the rounds the kind is taken from (all rounds, or the killer/survivor rounds), also sent or
    derivable. A partition (each round in at most one group): what the shown groups leave of ``ref`` – per value –
    is 0 or at least MIN_GROUP rounds, else the smallest shown group goes too (one hidden round was ``ref`` minus the
    shown groups: its own values). Not a partition (perks: a round in several groups): each shown group leaves 0 or at
    least MIN_GROUP rounds of ``ref`` outside it, else it goes."""
    kept = [(k, g) for k, g in groups.items() if k and g.n >= MIN_GROUP]
    kept.sort(key=lambda kg: (-kg[1].n, kg[0]))
    kept = kept[:MAX_GROUPS]
    if ref is not None:
        whole = _counts(ref)
        if partition:
            while kept and _thin([a - sum(_counts(g)[i] for _k, g in kept) for i, a in enumerate(whole)]):
                kept.pop()                                   # the smallest (sorted by rounds)
        else:
            kept = [(k, g) for k, g in kept if not _thin([a - b for a, b in zip(whole, _counts(g))])]
    return {str(k): g.out() for k, g in kept}


def _opposing_killer(m):
    """The killer a survivor match was against (the character only – never a name)."""
    if m is None or m.role != "survivor":
        return ""
    return next((p.character for p in m.opp if p.role == "killer" and p.character), "")


def summary(rounds, off: dict, include_farming: bool = True) -> dict:
    """The summary Claude sees. ``rounds``: history.Round (App._joined().rounds), ``off``: id(round) -> its
    official.Match. Custom games never count; farming rounds only with ``include_farming``.

    FSC-0022 (F14): what is sent may leave no single round over. The kinds of a role hold that against the rounds of the
    role – so they go only when the role itself holds it against all rounds (``by_role``); else "all" minus a killer's
    rounds was the one survivor round. A role played once would take the other one's tables with it: that round is
    left out of the whole summary instead."""
    used = [r for r in rounds if not r.custom and (include_farming or not r.farming)]
    roles = {id(r): _role(r, off.get(id(r))) for r in used}
    played = [roles[id(r)] for r in used]
    enough_of = [r for r in used if played.count(roles[id(r)]) >= MIN_GROUP]
    if len(enough_of) >= MIN_GROUP:
        used = enough_of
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
    by_role = {"killer": _Group(), "survivor": _Group()}       # 1.57.194: what the role's kinds are taken from
    for r in used:
        m = off.get(id(r))
        role = roles[id(r)]
        lt = time.localtime(r.t)
        keys = {"by_role": role or "unknown",
                "by_region": known("region", r.region),
                "by_time_of_day": next(name for name, a, b in HOURS if a <= lt.tm_hour < b),
                "by_weekday": WEEKDAYS[lt.tm_wday]}
        if role == "killer":
            keys["killer_by_own_killer"] = known("killer", r.killer or (m.character if m is not None else ""))
            keys["killer_by_map"] = known("map", r.map)
        elif role == "survivor":
            keys["survivor_by_map"] = known("map", r.map)
            keys["survivor_by_opposing_killer"] = known("killer", _opposing_killer(m))
        total.add(r, m)
        if role in by_role:
            by_role[role].add(r, m)
        for kind, key in keys.items():
            if key:
                kinds[kind].setdefault(key, _Group()).add(r, m)
        if m is not None and role in ROLES:                      # 1.36: the own loadout only (official data)
            for perk in {known(role + "_perk", _name(p)) for p in m.perks or ()} - {"", OTHER}:
                kinds[role + "_by_own_perk"].setdefault(perk, _Group()).add(r, m)
    out["all"] = total.out()
    for kind, groups in kinds.items():                         # by_role comes first
        role = kind.split("_")[0]
        if role in ROLES and role not in out.get("by_role", {}):
            continue
        ref = by_role.get(role, total)
        table = _table(groups, ref, partition=not kind.endswith("_own_perk"))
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

