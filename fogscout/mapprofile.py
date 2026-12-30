"""Map profile (user: "Map-Profil"): what the own history says about one map – shown with the chosen map on the
maps page. Pure: rounds (history.Round) and their official matches in, texts and tiles out; nothing is read or
written.

Counted are normal rounds only (no custom game, no farming round). ``by_layout`` gives each round its layout once –
the tiles' line (App._qt_marks) and the profile take the same rounds from it. Kills and escapes come from the
official match tied to a round only; a round without one counts for rounds and length."""
from __future__ import annotations

import time
from dataclasses import dataclass, field

from . import history, official
from .dashboard import Tile, rounds_target
from .i18n import _
from .textnorm import fmt_duration

KILLERS_KEPT = 4          # rows "Killer auf dieser Map"
RECENT_KEPT = 5           # rows "Letzte Runden"
OPEN_MAX = 200            # start times a click on "Runden" hands to the statistics (the newest)


@dataclass
class Profile:
    rounds: int = 0
    tiles: list = field(default_factory=list)       # [dashboard.Tile]
    killers: list = field(default_factory=list)     # [(killer, rounds text, result text)], most played first
    recent: list = field(default_factory=list)      # [(when, who, result, length)], newest first


def _tiled(m) -> list:
    """The layouts of map ``m`` that have a picture (a tile on the maps page), smallest first."""
    return [v for v in sorted(m.variants) if m.variants[v]]


def by_layout(rounds, maps: dict) -> dict:
    """{(map_id, variant): [rounds, oldest first]} of the normal rounds – each round exactly once. ``maps``: the
    catalog's maps. The layout is the one with a picture whose English label (Map.label, what rounds.jsonl keeps) is
    the round's ``map``; no label fits (saved as "X" before an own picture made a second layout "X II" – label()
    names the layout only when there are two) → the first layout with a picture, as official.correct_maps takes
    label(1). A line without ``map_id`` (before 1.35) is found by its label. Rounds of a map without any picture are
    left out (no tile shows them)."""
    by_label = {}
    for mid, m in maps.items():
        for v in sorted(m.variants):
            by_label.setdefault(m.label(v), mid)
    out = {}
    for r in sorted(rounds, key=lambda r: r.t):
        if not history.normal(r):
            continue
        mid = r.map_id or by_label.get(r.map)
        m = maps.get(mid)
        tiled = _tiled(m) if m is not None else []
        if not tiled:
            continue
        v = next((v for v in tiled if m.label(v) == r.map), tiled[0])
        out.setdefault((mid, v), []).append(r)
    return out


def kills_of(rounds, off: dict) -> list:
    """[(round, kills)] of the killer rounds whose official match says how many."""
    out = []
    for r in rounds:
        m = off.get(id(r)) if r.role == "killer" else None
        k = official.kills(m) if m is not None else None
        if k is not None:
            out.append((r, k))
    return out


def _when(t: float) -> str:
    return time.strftime("%d.%m. %H:%M", time.localtime(t))


def _avg(values) -> str:
    return f"{sum(values) / len(values):.1f}"


def build(mine, off: dict, killer_name=str, result=None) -> Profile:
    """The profile of one layout from ``mine`` (its rounds as ``by_layout`` gives them) and ``off`` ({id(round):
    official match}, as App._joined gives them). ``killer_name``: the shown name of a killer, ``result(match or
    None, round)``: the text of the column „Ergebnis“ (App._official_result)."""
    mine = sorted(mine, key=lambda r: r.t)
    if not mine:
        return Profile()
    as_killer = [r for r in mine if r.role == "killer"]
    as_surv = [r for r in mine if r.role == "survivor"]
    kills = kills_of(as_killer, off)
    escapes = [official.escaped(off[id(r)]) for r in as_surv if id(r) in off]
    escapes = [e for e in escapes if e is not None]
    tiles = [Tile(_("Runden"), str(len(mine)),
                  _("{k} als Killer · {s} als Survivor", k=len(as_killer), s=len(as_surv)),
                  open=rounds_target([r.t for r in mine[-OPEN_MAX:]]))]
    if kills:
        ks = [k for _r, k in kills]
        four = sum(1 for k in ks if k == 4)
        tiles.append(Tile(_("Ø Kills"), _avg(ks), _("{n} Runden · {four}× 4K", n=len(ks), four=four),
                          frac=sum(ks) / len(ks) / 4))
    else:
        tiles.append(Tile(_("Ø Kills"), "–", _("noch kein Ergebnis")))
    if escapes:
        share = sum(1 for e in escapes if e) / len(escapes)
        tiles.append(Tile(_("Entkommen"), f"{share:.0%}", _("{n} Runden", n=len(escapes)), frac=share))
    else:
        tiles.append(Tile(_("Entkommen"), "–", _("noch kein Ergebnis")))
    lengths = [r.seconds for r in mine if r.seconds > 0]
    tiles.append(Tile(_("Ø Dauer"), fmt_duration(sum(lengths) / len(lengths)) if lengths else "–",
                      _("zuletzt am {date}", date=time.strftime("%d.%m.%y", time.localtime(mine[-1].t)))))
    groups = {}
    for r in as_killer:
        if r.killer:
            groups.setdefault(r.killer, []).append(r)
    by_round = {id(r): k for r, k in kills}
    killers = []
    for name, rs in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])):
        ks = [by_round[id(r)] for r in rs if id(r) in by_round]
        killers.append((killer_name(name), _("{n} Runden", n=len(rs)),
                        _("Ø {kills} Kills", kills=_avg(ks)) if ks else "–"))
    recent = []
    for r in reversed(mine[-RECENT_KEPT:]):
        who = (killer_name(r.killer) if r.killer else _("Killer")) if r.role == "killer" else \
            _("Survivor") if r.role == "survivor" else "–"
        if r.match_only:                                     # FSC-0047: marked as in the statistics
            who += " · " + _("nur Match-Daten")
        recent.append((_when(r.t), who, result(off.get(id(r)), r) if result else "–",
                       fmt_duration(r.seconds) if r.seconds > 0 else "–"))
    return Profile(len(mine), tiles, killers[:KILLERS_KEPT], recent)
