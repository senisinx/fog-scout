"""1.8.91 (user: "Mach für Export so ein Fenster, wo ich alles auswählen kann, Killer, Zeit etc."): export of rounds.

Pure logic for the dialog in app_export.py: a time range (presets or from/to typed as TT.MM.JJJJ HH:MM), the filters
(role, killer, map, region, custom games and farming rounds in or out), a choice of columns, and the two outputs –
a CSV file for Excel (semicolon, UTF-8 with BOM) or a plain text list, one line per round, for the clipboard.
"""
from __future__ import annotations

import csv
import json
import datetime
import io
import re
import time
from dataclasses import dataclass, field

from . import fsops, history, official
from .catalog import shown
from .i18n import N_, _
from .lobby import killer_label
from .textnorm import fmt_duration

# (key, label) – the order of the columns in the file and the list
COLUMNS = (("start", N_("Start")), ("end", N_("Ende")), ("duration", N_("Dauer")), ("map", N_("Map")),
           ("realm", N_("Realm")), ("role", N_("Rolle")), ("killer", N_("Killer")), ("kind", N_("Art")),
           ("wait", N_("Wartezeit")), ("region", N_("Region")), ("ping", N_("Ping (ms)")), ("kills", N_("Kills")),
           ("escaped", N_("Entkommen")), ("bp", N_("Bloodpoints")), ("opponents", N_("Gegner")),
           ("balance", N_("BP-Stand")),         # 1.13: balance read in the lobby after the round
           # 1.38.32 (project review F8): what the round and the match data knew but the export left out
           ("stalls", N_("Aussetzer")), ("fps", N_("Ø FPS")), ("mode", N_("Spielmodus")),
           ("character", N_("Eigener Charakter")), ("perks", N_("Eigene Perks")),
           ("origin", N_("Herkunft")))
DEFAULT_COLUMNS = ("start", "duration", "map", "role", "killer", "kills", "escaped", "bp")
PRESETS = (("day", N_("Heute")), ("yesterday", N_("Gestern")), ("7d", N_("Letzte 7 Tage")),
           ("30d", N_("Letzte 30 Tage")), ("week", N_("Diese Woche")), ("month", N_("Dieser Monat")),
           ("year", N_("Dieses Jahr")), ("all", N_("Alles")), ("custom", N_("Eigener Zeitraum")))
FORMATS = (("csv", N_("CSV-Datei (Excel)")), ("text", N_("Textliste (eine Zeile je Runde)")),
           ("json", N_("JSON (für eigene Auswertungen)")))      # 1.38.32
WHEN = "%d.%m.%Y %H:%M"
PREVIEW_LINES = 3


def fmt_when(t: float) -> str:
    return time.strftime(WHEN, time.localtime(t))


def parse_when(text: str, end: bool = False):
    """``text`` as the user types it: "23.10.2026 18:30", "23.10.2026" (midnight; ``end``: the end of that day),
    "18:30" (today) or "" (None = open). ValueError when it is none of these."""
    s = " ".join(str(text or "").split())
    if not s:
        return None
    now = datetime.datetime.now()
    for fmt, date_only, time_only in ((WHEN, False, False), ("%d.%m.%Y %H:%M:%S", False, False),
                                      ("%d.%m.%Y", True, False), ("%d.%m.%y %H:%M", False, False),
                                      ("%d.%m.%y", True, False), ("%H:%M", False, True)):
        try:
            d = datetime.datetime.strptime(s, fmt)
        except ValueError:
            continue
        if time_only:
            d = now.replace(hour=d.hour, minute=d.minute, second=0, microsecond=0)
        if date_only and end:
            d += datetime.timedelta(days=1)
        return d.timestamp()
    raise ValueError(s)


def preset_range(key: str, now: float):
    """(since, until) of a preset; until is exclusive, None = open. "custom" keeps what the user typed (None, None)."""
    if key == "yesterday":
        today = history.period_start("day", now)
        # 1.55.5 (review F9): the midnight before – the day after a clock change has 23 or 25 hours, not 86400 s
        return history.period_start("day", today - 1), today
    if key in history.PERIODS:
        return history.period_start(key, now), None
    return None, None


@dataclass
class Filter:
    since: float | None = None
    until: float | None = None           # exclusive
    role: str = "all"                    # all | killer | survivor
    killer: str | None = None
    map_label: str | None = None
    region: str | None = None            # history.NO_REGION = rounds without a known server
    custom: bool = True                  # custom games in
    farming: bool = True                 # farming rounds in


def select(rounds, f: Filter) -> list:
    out = []
    for r in rounds:
        if f.since is not None and r.t < f.since:
            continue
        if f.until is not None and r.t >= f.until:
            continue
        if r.custom and not f.custom:
            continue
        if r.farming and not r.custom and not f.farming:
            continue
        if f.role in ("killer", "survivor") and r.role != f.role:
            continue
        if f.killer and (r.killer != f.killer or r.role != "killer"):
            continue
        if f.map_label is not None and r.map != f.map_label:
            continue
        if f.region == history.NO_REGION:
            if r.region:
                continue
        elif f.region and r.region != f.region:
            continue
        out.append(r)
    return sorted(out, key=lambda r: r.t)


@dataclass
class Names:
    """How the App names things (the pure functions default to the raw values)."""
    role: object = field(default=lambda role: role or "")
    region: object = field(default=lambda code: code or "")
    realm: object = field(default=lambda map_id: "")


def cell(key: str, r, m, names: Names) -> str:
    if key == "start":
        return fmt_when(r.t)
    if key == "end":
        return fmt_when(r.t + r.seconds)
    if key == "duration":
        return fmt_duration(r.seconds)
    if key == "map":
        return shown(r.map)                    # 1.50: in the language of the user interface
    if key == "realm":
        return names.realm(r.map_id) if r.map_id else ""
    if key == "role":
        return names.role(r.role)
    if key == "killer":
        return killer_label(r.killer) if r.killer else ""
    if key == "kind":
        return _("Custom Game") if r.custom else _("Farming") if r.farming else _("Normal")
    if key == "wait":
        if r.wait is not None:
            return fmt_duration(r.wait)
        return _("sofort") if r.farming and not r.custom and not r.match_only else ""
    if key == "region":
        return names.region(r.region) if r.region else ""
    if key == "ping":
        return f"{r.ping:.0f}" if r.ping is not None else ""
    if key == "kills":
        k = official.kills(m) if m is not None else None
        return "" if k is None else str(k)
    if key == "escaped":
        e = official.escaped(m) if m is not None else None
        return "" if e is None else (_("ja") if e else _("nein"))
    if key == "bp":
        return str(m.bp) if m is not None and m.bp else ""
    if key == "opponents":
        return ", ".join(sorted(official.opponent_names(m))) if m is not None else ""
    if key == "balance":
        return str(r.balance) if r.balance is not None else ""
    if key == "stalls":
        return str(r.stalls) if r.stalls is not None else ""
    if key == "fps":
        fps = (r.sys or {}).get("fps")
        return f"{fps:.0f}" if fps else ""
    if key == "mode":
        mode = m.mode if m is not None else None
        return str(mode[1]) if isinstance(mode, list) and len(mode) > 1 and mode[1] else ""
    if key == "origin":
        return _("nur Match-Daten") if r.match_only else "Fog Scout"
    if key == "character":
        return m.character if m is not None and m.character else ""
    if key == "perks":
        perks = m.perks if m is not None else []
        return ", ".join(str(p[1]) for p in perks if isinstance(p, list) and len(p) > 1 and p[1])
    return ""


def table(rounds, off: dict, keys, names: Names) -> list:
    """[[cell, …] per round] for the chosen column ``keys``; ``off`` = {id(round): official match}."""
    return [[cell(k, r, off.get(id(r)), names) for k in keys] for r in rounds]


def header(keys) -> list:
    labels = dict(COLUMNS)
    return [_(labels[k]) for k in keys]


_FORMULA_START = ("=", "+", "-", "@", "\t", "\r")
_PLAIN_NUMBER = re.compile(r"[+-]?\d+(?:[.,]\d+)?")


def _inert(value) -> str:
    """1.55.5 (review F4): a cell Excel/LibreOffice would read as a formula (it starts with = + - @, a tab or CR) gets
    a leading ' – perks, character and mode come from downloaded files. Plain numbers ("-2", "+5") stay numbers."""
    s = " ".join(str(value).split("\r\n")) if "\r\n" in str(value) else str(value)
    s = s[:1] + s[1:].replace("\r", " ")     # 1.57.174: a CR inside ends the row for some programs – a new first cell
    if s.startswith(_FORMULA_START) and not _PLAIN_NUMBER.fullmatch(s):
        return "'" + s
    return s


def csv_text(head, rows) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, delimiter=";", lineterminator="\n")
    w.writerow([_inert(c) for c in head])
    w.writerows([_inert(c) for c in row] for row in rows)
    return buf.getvalue()


def text_lines(rows) -> list:
    """One line per round, the empty cells left out: "23.10.2026 18:32 · Coal Tower · Killer · Nurse"."""
    return [" · ".join(c for c in row if c) for row in rows]


def json_text(head, rows) -> str:
    """1.38.32 (F8): one object per round, the column titles as keys – for own evaluations (Python, Sheets, jq)."""
    return json.dumps([dict(zip(head, row)) for row in rows], ensure_ascii=False, indent=1) + "\n"


def text_of(fmt: str, head, rows) -> str:
    if fmt == "csv":
        return csv_text(head, rows)
    if fmt == "json":
        return json_text(head, rows)
    return "\n".join(text_lines(rows)) + ("\n" if rows else "")


SUFFIX = {"csv": ".csv", "text": ".txt", "json": ".json"}
PATTERN = {"csv": "CSV (*.csv)", "text": "Text (*.txt)", "json": "JSON (*.json)"}


def write(path: str, fmt: str, head, rows) -> int:
    """The CSV (UTF-8 with BOM, so Excel reads the umlauts), the text list or JSON into ``path``; rounds written."""
    text = text_of(fmt, head, rows)
    # 1.57.174 (audit): whole or not at all – a full disk left half a file where the last export had been
    fsops.write_atomic(path, text.encode("utf-8-sig" if fmt == "csv" else "utf-8"))
    return len(rows)


def preview(fmt: str, head, rows, limit: int = PREVIEW_LINES) -> str:
    if fmt == "json":
        lines = json_text(head, rows[:limit]).splitlines()
    else:
        lines = csv_text(head, rows[:limit]).splitlines() if fmt == "csv" else text_lines(rows[:limit])
    if len(rows) > limit:
        lines.append("…")
    return "\n".join(lines)
