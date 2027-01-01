"""Measure the rules of fogscout/roundresult.py: what the screen said about a round against the stats page.

    .venv\\Scripts\\python tools\\measure_results.py rounds.jsonl official.jsonl --maps maps.json

Reads the files named and no others, writes none, and prints numbers only: no name, no time of a round, no path.
Rounds and matches are tied, and double ones left out, by the program's own functions (fogscout/official.py).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import os
import sys
from types import SimpleNamespace

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from fogscout import history, official, records  # noqa: E402
from fogscout import roundresult as rule  # noqa: E402
from fogscout.textnorm import fold  # noqa: E402

DAY_STARTS = 6 * 3600         # a night's rounds belong to the day before
GOAL_ROUNDS, GOAL_WRONG = 100, 0.02
SIGNS = {"word": "Ergebniswort", "injured": "eigene Zeile verletzt", "hooked": "eigene Zeile am Haken", "dead": "eigene Zeile tot",
         "escaped": "eigene Zeile entkommen", "downed": "eigene Zeile am Boden", "carried": "eigene Zeile getragen",
         "healthy": "eigene Zeile gesund", "dead_rows": "3 oder mehr Zeilen tot",
         "escaped_rows": "2 oder mehr Zeilen entkommen", "list_win": "übrige Liste, Sieg",
         "list_loss": "übrige Liste, Niederlage", "conflict": "Wort und Zeile widersprechen sich",
         "no_row": "Zeile nicht gelesen",
         "few_looks": "zu wenige Blicke", "no_reading": "keine Lesung"}
LEVELS = {rule.SURE: "sicher", rule.LIKELY: "wahrscheinlich", rule.OPEN: "offen"}
SOURCES = {rule.PAGE: "Stats-Seite", rule.HAND: "von Hand", **LEVELS, rule.SKIPPED: "nicht zählen",
           rule.NEVER: "nie (Custom, Farming)"}


def map_ids(path):
    """The function link() asks for a map's id; without a maps.json no two maps count as different."""
    if not path:
        return lambda name: None
    with open(path, encoding="utf-8") as fh:
        maps = json.load(fh)["maps"]
    index = official.map_index({m["id"]: SimpleNamespace(id=m["id"], names=m.get("names") or {},
                                                         aliases=m.get("aliases")) for m in maps})
    return lambda name: index.get(fold(name))


def join(rounds, lost, matches, map_id, region="", partners=()) -> SimpleNamespace:
    """Every round once, as the statistics count them (app_stats._official_join): ``pairs`` [(round, match or None)]."""
    def farmed(m):
        return not m.custom and bool(official.opponent_names(m) & set(partners))

    every = rounds + lost
    for r in every:
        r.map_id = r.map_id or map_id(r.map) or ""
        r.farming = r.farming or bool(region and r.region == region)
    tied, _other = official.link(every, matches, map_id)
    ghosts = official.phantoms(rounds, tied)
    pairs = [(r, tied.get(i)) for i, r in enumerate(rounds) if i not in ghosts]
    for i in range(len(rounds), len(every)):                 # its end was never seen: counts with the page's length
        seconds = official.rescued_seconds(every[i], tied[i]) if i in tied else None
        if seconds is not None:
            every[i].seconds = seconds
            pairs.append((every[i], tied[i]))
    for r, m in pairs:
        r.farming = r.farming or (m is not None and farmed(m))
    first = min((r.t for r in every), default=None)
    solo, over = official.alone(matches, {id(m) for _r, m in pairs if m is not None}, [r for r, _m in pairs], map_id,
                                None if first is None else first - official.LINK_AFTER)
    for m in solo:
        r = history.Round(m.t, m.seconds, map_id(m.map) or "", m.map, role=m.role, custom=m.custom)
        r.match_only, r.farming = True, farmed(m) or (not m.custom and official.full_score(m))
        pairs.append((r, m))
    for r in official.farming_runs([(r, m) for r, m in pairs if m is not None and not m.custom]):
        r.farming = r.farming or r.match_only
    return SimpleNamespace(pairs=pairs, over=len(over), ghosts=len(ghosts), lost=sum(not r.seconds for r in lost))


def halves(times) -> dict:
    """{day: 0 or 1}: the days played, in turn – a day is never split, and both halves see every program version."""
    return {day: n % 2 for n, day in enumerate(sorted({records._day(t - DAY_STARTS) for t in times}))}


def tally(pairs) -> SimpleNamespace:
    """``signs`` {(farming, role): {row: [Counter of half 0, of half 1]}}, ``roles``, ``sources``, ``unknown``."""
    out = SimpleNamespace(signs={}, roles=collections.Counter(), sources=collections.Counter(), unknown=0)
    half = halves([r.t for r, _m in pairs])
    for r, m in pairs:
        out.sources[rule.decide(r, m).source] += 1
        if m is None or m.custom or r.match_only:
            continue
        kills = official.kills(m)
        truth = records.won(m.role, kills, official.escaped(m))
        if truth is None:
            out.unknown += 1
            continue
        call = rule.screen(m.role, r.hud, r.end)
        rows = [((call.source, call.sign), call.win)]
        if r.verdict in ("W", "L"):
            rows.append(((rule.HAND, ""), r.verdict == "W"))
        for key, said in rows:
            table = out.signs.setdefault((r.farming, m.role), {})
            c = table.setdefault(key, [collections.Counter(), collections.Counter()])[half[records._day(r.t - DAY_STARTS)]]
            c.update(n=1, won=truth, right=said is truth, wrong=said is (not truth))
        exact = rule.exact_kills(r.hud) if m.role == "killer" else None
        if exact is not None:
            c = table.setdefault(("exact", ""), [collections.Counter(), collections.Counter()])
            c[half[records._day(r.t - DAY_STARTS)]].update(n=1, won=truth, right=exact == kills, wrong=exact != kills)
        if not r.farming:
            other = "" if not r.role else "same" if r.role == m.role else "other"
            out.roles[other or "none"] += 1
            out.roles["risk"] += other == "other" and rule.screen(r.role, r.hud, r.end).source == rule.SURE
    return out


def cells(counters) -> str:
    return " |".join(f"{c['n']:6}{c['right']:8}{c['wrong']:7}{c['won']:9}"
                     for c in (counters[0] + counters[1], *counters))


def goal(role, c) -> str:
    """The aim set before measuring: survivors at most 2 % wrong in 100 rounds or more, killers none wrong."""
    met = c["wrong"] <= (GOAL_WRONG * c["n"] if role == "survivor" else 0)
    few = c["n"] < (GOAL_ROUNDS if role == "survivor" else 1)
    return "Ziel «sicher»: " + ("verfehlt" if not met else "zu wenige Runden" if few else "erfüllt")


def report(j, t) -> list:
    out = []
    for farming, role in sorted(t.signs):
        table = t.signs[farming, role]
        out += ["", f"{role.capitalize()}, {'Farming' if farming else 'normale Runden'}",
                f"{'':46}" + " |".join(f"{'Runden':>6}{'richtig':>8}{'falsch':>7}{'gewonnen':>9}" for _ in range(3))
                + "   (alle | Hälfte 1 | Hälfte 2)"]
        for level, name in LEVELS.items():
            rows = {sign: c for (lv, sign), c in table.items() if lv == level}
            total = [sum((c[h] for c in rows.values()), collections.Counter()) for h in (0, 1)]
            out.append(f"{name:46}{cells(total)}")
            out += [f"  {SIGNS[s]:44}{cells(rows[s])}" for s in SIGNS if s in rows]
            if level == rule.SURE and not farming:
                out.append("  " + goal(role, total[0] + total[1]))
        for key, name in ((rule.HAND, "von Hand"), ("exact", "genaue Kills (alle vier Zeilen mit Endsymbol)")):
            if (key, "") in table:
                out.append(f"{name:46}{cells(table[key, ''])}")
    out += ["", f"Rolle der Runde gegen die Stats-Seite: gleich {t.roles['same']}, anders {t.roles['other']}, keine "
            f"{t.roles['none']}; mit der anderen Rolle wären {t.roles['risk']} «sicher»",
            f"Stats-Seite ohne klares Ergebnis: {t.unknown}", "",
            f"Runden, jede einmal gezählt: {sum(t.sources.values())}"]
    out += [f"  {name:24}{t.sources[source]:6}" for source, name in SOURCES.items()]
    out.append(f"Nicht gezählt: {j.over} Matches unter einer eigenen Runde, {j.ghosts} Runden mitten in einem Match, "
               f"{j.lost} Runden ohne erkanntes Ende")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Ergebnis laut Bildschirm gegen die Stats-Seite, nur Zahlen")
    ap.add_argument("rounds", help="rounds.jsonl (eine Kopie genügt)")
    ap.add_argument("official", help="official.jsonl")
    ap.add_argument("--maps", help="maps.json: beim Zuordnen auch die Karte vergleichen")
    ap.add_argument("--since", type=datetime.date.fromisoformat, help="nur Runden ab diesem Tag, JJJJ-MM-TT")
    ap.add_argument("--farming-region", default="", help="Serverregion, deren Runden als Farming gelten")
    ap.add_argument("--farming-with", action="append", default=[], help="Figur eines Farming-Partners (mehrfach möglich)")
    args = ap.parse_args(argv)
    try:
        for path in (args.rounds, args.official):
            with open(path, "rb"):                           # the program takes a missing file for an empty one
                pass
        j = join(history.load(args.rounds, strict=True), history.load_lost_rounds(args.rounds, strict=True),
                 official.load(args.official, strict=True), map_ids(args.maps), args.farming_region, args.farming_with)
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(f"Nicht lesbar: eine der angegebenen Dateien ({type(e).__name__})")      # never the message: it has the path
        return 2
    if args.since:
        start = datetime.datetime.combine(args.since, datetime.time()).timestamp()
        j.pairs = [p for p in j.pairs if p[0].t >= start]
    print("\n".join(report(j, tally(j.pairs))).strip())
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
