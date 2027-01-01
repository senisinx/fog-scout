"""Round history for the "Statistik" tab – pure logic plus a small JSON-lines file (rounds.jsonl).

One line per round that lasted at least MIN_SECONDS (tests and a map shown briefly by hand do not
count). Stored only locally, nothing leaves the PC. The file is a runtime file (gitignored).
"""
from __future__ import annotations

import json
import logging
import math
import os
import re
import threading
from dataclasses import dataclass, fields

from . import fsops, jsonlcache

log = logging.getLogger("fogscout")

FILE = "rounds.jsonl"
# red-team audit RS-001: what a stored start/length may be – the statistics turn both into local dates; a value
# outside (NaN, Infinity, 1e300 from a restored backup) made every render raise. Lines outside are skipped as broken.
LATEST_T = 4102444800.0          # 2100-01-01 – far beyond any round, inside what time.localtime takes everywhere
MAX_SECONDS = 7 * 86400.0        # a round (or a match on the page) is never this long
MAX_PING = 60000.0               # CR-009: a stored ping (ms) beyond a minute is broken, not slow
MAX_STALLS = 1_000_000           # CR-009: stalls of one round (a count)


def plausible(t, seconds=0.0) -> bool:
    """A start ``t`` (Unix seconds) and length ``seconds`` the program can show as dates; False for NaN too."""
    try:
        return 0.0 <= float(t) <= LATEST_T and 0.0 <= float(seconds) <= MAX_SECONDS
    except (TypeError, ValueError, OverflowError):
        return False
MIN_SECONDS = 60.0
KEEP = 5000                 # newest rounds kept when the file is tidied
# 1.50.6 (review): what the tidying takes out of the file goes to this file beside it first (same lines) – before, the
# oldest rounds were gone for good once there were more than KEEP. The statistics do not read it (their speed is why
# the file is kept short); "Alles sichern (ZIP)" packs it, "Alle Runden löschen" removes it.
ARCHIVE = "rounds-archive.jsonl"
# 1.55.5 (review F14): every read-change-write of the file holds this lock – a restore from a backup runs in a thread
# while the window's thread corrects rounds or saves the balance; without it the last writer won and the other
# change was gone. Re-entrant: a writer may call another one.
LOCK = threading.RLock()


@dataclass
class Round:
    t: float                # start (time.time())
    seconds: float
    map_id: str
    map: str                # label shown, incl. layout ("Coal Tower II")
    region: str = ""        # AWS region code of the game server, measured until 1.57.195 (with ping, stalls)
    source: str = ""        # auto | manual | scan
    wait: float | None = None   # seconds searched in the lobby until it was found (None: not seen / custom)
    role: str = ""          # killer | survivor | "" (unknown)
    custom: bool = False    # custom game (no queue)
    farming: bool = False   # 1.2.20: cross-play off in the lobby (not a normal round; see also normal())
    ping: float | None = None   # median ping (ms) to the server region during the round
    killer: str = ""        # own killer, read in the lobby ("The Nurse"); counts only while role == killer
    sys: dict | None = None     # system values during the round (sysinfo.SysRecorder: averages and maxima)
    stalls: int | None = None   # 1.11.9: receive gaps from the game server (None: not measured)
    stall_max: float | None = None   # … the longest one in seconds
    balance: int | None = None  # 1.13: bloodpoint balance read in the lobby after the round (bloodpoints.py), None: not read
    # how the banner decision that opened the round went (detector.Decision), None: not detected automatically –
    # the diagnosis follows the detection's health over the rounds (diagnose.detection_health)
    fit: float | None = None        # name fit of the decision (≈ 0 = a clean banner, below -3 unsure)
    frames: int | None = None       # pictures of the banner that were read up to the decision
    unsure: bool | None = None      # the decision was unsure (Accumulator.unsure_fit)
    latency: float | None = None    # seconds from the first sight of the banner to the decision
    load: float | None = None       # seconds from the lobby found to the end of the loading screen (None: not seen)
    est: float | None = None        # DBD's queue estimate ("EST.") when the search began, seconds (None: not read)
    score: dict | None = None       # 1.57.56: points per category counted from the score events ({category: points})
    chases: list | None = None      # 1.57.117: the 1v1 chases timed by hotkey, [[side, seconds]] (0 = own, 1 = opponent)
    verdict: str | None = None      # 1.57.118: the user's own word (VERDICTS) – official data wins over it
    # 1.57.134: the survivor list's last confirmed states at the round's end (hookstate) – only measured against the
    # stats page so far, shown nowhere: {"dead": n, "escaped": n, "own": state of row 0 | None, "looks": n}
    hud: dict | None = None
    end: str | None = None          # FSC-0097: what the result screen said of a survivor (ENDS), None: not read – never its text
    # 1.57.145: what happened when – kept for normal rounds only (a farming round's course says nothing). Seconds
    # since the round's start; never a player's name: ``events`` = the survivor list's changes and chase ends
    # [[second, kind, row 0–4]] (EVENT_KINDS, as "<file>.events.json" beside a recording), ``points`` = the score
    # events counted top right [[second, category, points, the game's own name of the event]]
    events: list | None = None
    points: list | None = None
    asks: bool | None = None        # FSC-0097: True: saved by a version that asks for an unclear result – older rounds never are
    # FSC-0026: True for a round made from an official match alone (official.alone), in memory only. No annotation on
    # purpose: that makes it no field of the dataclass, so it never reaches rounds.jsonl
    match_only = False


def own(rounds) -> list:
    """The rounds Fog Scout saw itself (FSC-0026: "Heute" and the session's summary count only these)."""
    return [r for r in rounds if not r.match_only]


_FIELDS = tuple(f.name for f in fields(Round))


def _dump(r: Round) -> str:
    """One stored line of a round – the same text as ``json.dumps(asdict(r), ensure_ascii=False)`` (fields in their
    order). 1.55.5 (review F2): asdict deep-copies every value and took ~60 % of a correction's rewrite at 5000 rounds."""
    return json.dumps({k: getattr(r, k) for k in _FIELDS}, ensure_ascii=False)


def should_record(seconds: float) -> bool:
    return seconds >= MIN_SECONDS


def normal(r: Round) -> bool:
    """A normal public round: neither a custom game nor a farming round (those count only in their own
    filter – not in the role filters, waiting times, records and results)."""
    return not (r.custom or r.farming)


def _append_line(path: str, line: str) -> None:
    """One line at the end. 1.8.38: a file cut off mid-line (crash, power loss while writing) first gets its
    line break – else the new round was glued to the broken line and both were lost."""
    with fsops.open_own_for_append(path) as fh:
        if fh.tell() > 0:
            fh.seek(-1, os.SEEK_END)
            if fh.read(1) != b"\n":
                fh.write(b"\n")
        fh.write((line + "\n").encode("utf-8"))


def archive_path(path: str, name: str) -> str:
    """The archive file ``name`` beside the data file ``path``."""
    return os.path.join(os.path.dirname(os.path.abspath(path)), name)


def _archived_tail(path: str, size: int) -> list:
    """What the complete lines say (with a start time ``t``) in the last ``size`` bytes of the archive file ``path``."""
    out = []
    try:
        with open(path, "rb") as fh:
            end = fh.seek(0, os.SEEK_END)
            fh.seek(max(0, end - size))
            chunk = fh.read()
    except OSError:
        return out
    if end > size:
        chunk = chunk[chunk.find(b"\n") + 1:]            # the first line is cut: left out
    for raw in chunk.split(b"\n"):
        try:
            d = json.loads(raw.decode("utf-8"))
            if isinstance(d, dict):
                float(d["t"])
                out.append(d)
        except (ValueError, KeyError, TypeError, UnicodeDecodeError, RecursionError):
            continue
    return out


def archive_lines(path: str, lines) -> None:
    """1.50.6: ``lines`` at the end of the archive file ``path``, on the disk before the caller drops them from its
    own file (OSError when not). 1.55.5 (review F7): when the caller's rewrite failed after the archive was written,
    its next tidying hands over the same lines again – lines that already stand in the archive's end (as many bytes as
    these lines) are left out. FSC-0047: only the same ones, not all of the same ``t`` – one completed or corrected
    meanwhile was lost. Only the end is compared, not "older than the newest archived line":
    a restore can bring rounds older than those, and they must still reach the archive."""
    lines = list(lines)
    if not lines:
        return
    seen = _archived_tail(path, sum(len(line.encode("utf-8")) + 1 for line in lines) + 1)
    if seen:
        def there(line):
            try:
                return json.loads(line) in seen
            except (ValueError, RecursionError):
                return False
        lines = [line for line in lines if not there(line)]
        if not lines:
            return
    with fsops.open_own_for_append(path) as fh:
        if fh.tell() > 0:
            fh.seek(-1, os.SEEK_END)
            if fh.read(1) != b"\n":
                fh.write(b"\n")
        fh.write("".join(line + "\n" for line in lines).encode("utf-8"))
        fh.flush()
        os.fsync(fh.fileno())


def append(path: str, rnd: Round) -> None:
    with LOCK:
        _append_line(path, _dump(rnd))
        _tidy(path)


def _slack() -> int:
    """1.55.5 (review F1): how far the file may grow past KEEP before it is tidied (5 % of it, 250 at KEEP = 5000).
    Trimmed to exactly KEEP, every further round rewrote the whole file (~150 ms in the window's thread)."""
    return KEEP // 20


def _tidy(path: str) -> None:
    """Keep the file from growing forever: once it holds more than KEEP + _slack() rounds, rewrite it with the
    newest KEEP – one rewrite per _slack() new rounds, not one per round."""
    try:
        with LOCK:
            if os.path.getsize(path) < (KEEP + _slack()) * 200:
                return
            if len(_LINES.items(path)) <= KEEP + _slack():     # counted without copying every round
                return
            rounds = load(path, strict=True)
            kept = rounds[-KEEP:]
            lost = _lost_lines(path, strict=True)
            # 1.55.5 (review F5): lost-round lines older than the kept rounds go to the archive too (were dropped)
            old = [(r.t, _dump(r)) for r in rounds[:-KEEP]] + \
                [(d["t"], json.dumps(d, ensure_ascii=False)) for d in lost if d["t"] < kept[0].t]
            # first into the archive – when that cannot be written (OSError), nothing is taken out
            archive_lines(archive_path(path, ARCHIVE), [line for _t, line in sorted(old, key=lambda x: x[0])])
            _rewrite(path, kept, [d for d in lost if d["t"] >= kept[0].t])
    except OSError:
        pass


def _rewrite(path: str, rounds, lost, stored: dict | None = None, changed=()) -> None:
    """Write rounds and lost-round lines (as ``_lost_lines()`` returns them) back in time order (atomic).
    1.57.36 (user's diagnosis: "Ereignis bloodpoints 81 ms" – one balance rewrote 1814 rounds, ~25 of 29 ms here
    went to dumping every one of them again): ``stored`` = {start: [line as stored, …]} (``_file_lines``) – a round
    not in ``changed`` keeps its stored line as it is; only the changed ones (and any without one) are dumped."""
    _rescue_unreadable(path)
    changed = {id(r) for r in changed}
    count = {}
    for r in rounds:
        count[r.t] = count.get(r.t, 0) + 1
    # a start whose stored lines are not exactly its rounds (a broken line beginning with it): all dumped anew
    stored = {t: list(ls) for t, ls in (stored or {}).items() if len(ls) == count.get(t)}

    def line(r):
        own = stored[r.t].pop(0) if stored.get(r.t) else None    # the file's order: each round of one start its own
        return own if own is not None and id(r) not in changed else _dump(r)
    lines = [(r.t, line(r)) for r in rounds] + \
        [(d["t"], json.dumps(d, ensure_ascii=False)) for d in lost]
    text = "".join(line + "\n" for _t, line in sorted(lines, key=lambda x: x[0]))
    data = text.encode("utf-8")
    fsops.write_atomic(path, data)   # 1.38.5: fsync'ed temp file + one replace (was its own copy)
    # 1.38.24 (PERF-1): the cache knows the new file – after set_result_role / set_balance (twice per round) every
    # load parsed the whole file again, and the statistics' join followed on the window's thread
    _LINES.prime(path, data, sorted(rounds, key=lambda r: r.t))


REJECTED = ".rejected"      # 1.57.70 (deep review DATA-01): lines no reader could take, kept beside the file


def _rescue_unreadable(path: str) -> None:
    """1.57.70 (deep review DATA-01, reproduced): ``_rewrite`` writes only what could be read – a round line with one
    odd value vanished from the statistics and the next correction (set_balance, twice per round) deleted it for
    good. Lines that are neither a round nor a lost round go to ``<file>.rejected`` first. Cheap in the normal case:
    the lines are counted against the rounds the cache already parsed; only a difference reads them all."""
    try:
        with open(path, "rb") as fh:
            lines = [raw for raw in fh.read().split(b"\n") if raw.strip()]
    except FileNotFoundError:                     # 1.57.173: locked = OSError, the rewrite does not happen
        return
    # 1.57.174 (audit): the lost rounds of the file, not of what is written – one added hid one unreadable line
    if len(lines) == len(_LINES.items(path)) + len(_lost_lines(path, strict=True)):
        return
    bad = []
    for raw in lines:
        try:
            text = raw.decode("utf-8")
            if _round_line(text) is not None:
                continue
            d = json.loads(text)
            if isinstance(d, dict) and d.get("lost") and plausible(float(d["t"])):
                continue
        except (ValueError, KeyError, TypeError, UnicodeDecodeError, ArithmeticError, RecursionError):
            pass
        bad.append(raw.decode("utf-8", "replace").rstrip("\r"))
    if bad:
        _append_line(path + REJECTED, "\n".join(bad))
        log.info("Verlauf: %d unlesbare Zeile(n) nach %s verschoben", len(bad), os.path.basename(path) + REJECTED)


LOST_KEYS = ("map_id", "region", "source", "wait", "role", "custom", "farming", "killer", "ping", "sys",   # since 1.35/1.43
             "fit", "frames", "unsure", "latency", "load", "est")    # the optional facts of a round, kept for a rescue


def append_lost(path: str, t: float, map_label: str, reason: str, **known) -> None:
    """A round whose end was not detected (not counted): kept as its own line so the statistics can
    say how many rounds are missing – with what was known about it (``LOST_KEYS``), so it can still
    count once the official match data brings its length. load() skips these lines."""
    rec = {"lost": True, "t": t, "map": map_label, "reason": reason}
    rec.update({k: v for k, v in known.items() if k in LOST_KEYS and v not in (None, "")})
    with LOCK:
        _append_line(path, json.dumps(rec, ensure_ascii=False))


def has_start(path: str, t: float, lost: bool = False) -> bool:
    """1.57.192: a round (or lost-round line) with this start is in the file – a write tried again after an OSError
    must not add it twice. OSError when the file cannot be read."""
    if not os.path.exists(path):
        return False
    if lost:
        return any(d["t"] == t for d in _lost_lines(path, strict=True))
    return any(r.t == t for r in load(path, strict=True))


_START = re.compile(r'^\{"t": (-?[0-9][0-9.eE+-]*)[,}]')   # a stored round line begins with its start (_dump)


def _file_lines(path: str) -> tuple:
    """1.57.36: (``_lost_lines``, {start: [line, …]}) in one reading – the stored round lines in the file's order,
    their start read from the line's beginning, never parsed whole; a line not beginning so is left out (dumped
    anew by ``_rewrite``)."""
    stored = {}
    return _lost_lines(path, stored, strict=True), stored


def _lost_lines(path: str, stored: dict | None = None, strict: bool = False) -> list:
    """The lost-round lines as stored (dicts with a float ``t``), oldest first. ``stored`` (1.57.36): gets the
    round lines by their start (``_file_lines``). ``strict``: see ``load``."""
    out = []
    try:
        # 1.12.3: errors="replace" – a line cut inside a character (crash while appending) raised from the loop
        # itself, outside the per-line try: every correction failed until the file was repaired by hand
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"lost"' not in line:           # quick skip: parsing all 5000 rounds took ~50 ms
                    m = _START.match(line) if stored is not None else None
                    if m:
                        try:
                            stored.setdefault(float(m.group(1)), []).append(line.rstrip("\r\n"))
                        except ValueError:
                            pass
                    continue
                try:
                    d = json.loads(line)
                    if isinstance(d, dict) and d.get("lost"):
                        d["t"] = float(d["t"])
                        if plausible(d["t"]):          # red-team RS-001: a lost round of a restored backup too
                            out.append(d)
                except (ValueError, KeyError, TypeError, ArithmeticError, RecursionError):     # CR-009: also 10**400
                    continue
    except OSError as e:
        if strict and not isinstance(e, FileNotFoundError):
            raise
        return []
    return out


def load_lost(path: str) -> list:
    """[(t, map label, reason)] of the rounds that were not counted, oldest first."""
    return [(d["t"], str(d.get("map") or ""), str(d.get("reason") or "")) for d in _lost_lines(path)]


def load_lost_rounds(path: str, strict: bool = False) -> list:
    """The rounds that were not counted as Round objects without a length (``seconds`` = 0);
    lines from before 1.35 only know time and map label (``map_id`` = "")."""
    out = []
    for d in _lost_lines(path, strict=strict):
        out.append(Round(t=d["t"], seconds=0.0, map_id=str(d.get("map_id") or ""),
                         map=str(d.get("map") or d.get("map_id") or ""), region=str(d.get("region") or ""),
                         source=str(d.get("source") or ""),
                         wait=_num(d.get("wait"), 0.0, MAX_SECONDS),         # CR-009: finite, no bool, no 1e308
                         role=str(d.get("role") or "") if d.get("role") in ROLES else "",
                         custom=bool(d.get("custom")), farming=bool(d.get("farming")),
                         ping=_num(d.get("ping"), 0.0, MAX_PING),
                         killer=str(d.get("killer") or ""), sys=_sys(d.get("sys")), **_stalls(d), **_extra(d)))
    return out


def _num(v, low: float = 0.0, high: float = math.inf):
    """A stored optional number: a finite int/float within [low, high] as float, else None (bool is no number)."""
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    try:
        if not math.isfinite(v) or not low <= v <= high:
            return None
        return float(v)
    except OverflowError:          # 1.57.70 (deep review DATA-01): math.isfinite(10**400) raises – it broke every join
        return None


def _extra(d: dict) -> dict:
    """The optional facts of a stored line (decision quality, loading time, EST) – None when missing or not
    plausible, so lines from before these fields, and a hand-edited or broken value, load as "not known"."""
    frames = d.get("frames")
    unsure = d.get("unsure")
    return {"fit": _num(d.get("fit"), -1e6, 1e6),
            "frames": frames if isinstance(frames, int) and not isinstance(frames, bool) and frames >= 0 else None,
            "unsure": unsure if isinstance(unsure, bool) else None,
            "latency": _num(d.get("latency")), "load": _num(d.get("load")), "est": _num(d.get("est"))}


def _stalls(d: dict) -> dict:
    """1.11.9: stalls / stall_max of a stored line, None when missing or not numbers."""
    n, m = d.get("stalls"), d.get("stall_max")
    ok = isinstance(n, int) and not isinstance(n, bool) and 0 <= n <= MAX_STALLS
    return {"stalls": n if ok else None,
            "stall_max": _num(m, 0.0, MAX_SECONDS) if ok else None}           # CR-009: finite


def _round_line(line: str):
    """One stored line → Round, None for a lost round's line (load_lost_rounds) or another dict."""
    d = json.loads(line)
    if not isinstance(d, dict) or d.get("lost"):
        return None
    t, seconds = float(d["t"]), float(d["seconds"])
    if not plausible(t, seconds):     # 1.46.4: json reads NaN/Infinity; red-team RS-001: and 1e300 is finite
        raise ValueError("start or length is not a date the program can show")
    return Round(t=t, seconds=seconds, map_id=str(d["map_id"]),
                 map=str(d.get("map") or d["map_id"]), region=str(d.get("region") or ""),
                 source=str(d.get("source") or ""),
                 wait=_num(d.get("wait"), 0.0, MAX_SECONDS),                 # CR-009: finite, no bool
                 role=str(d.get("role") or "") if d.get("role") in ROLES else "",
                 custom=bool(d.get("custom")), farming=bool(d.get("farming")),
                 ping=_num(d.get("ping"), 0.0, MAX_PING),
                 killer=str(d.get("killer") or ""), sys=_sys(d.get("sys")), **_stalls(d),
                 balance=_balance(d.get("balance")), score=_score(d.get("score")), chases=_chases(d.get("chases")),
                 verdict=d.get("verdict") if d.get("verdict") in VERDICTS else None, hud=_hud(d.get("hud")),
                 end=d.get("end") if d.get("end") in ENDS else None, asks=True if d.get("asks") is True else None,
                 events=_events(d.get("events")), points=_points(d.get("points")),
                 **_extra(d))


SCORE_MAX = 100_000           # 1.57.56: a category's points in a round – the cap is 10 000; anything above is broken


def _score(v) -> dict | None:
    """1.57.56: the stored points per category – only known categories with whole numbers 0..SCORE_MAX."""
    if not isinstance(v, dict):
        return None
    from .scoreevents import CATEGORIES
    out = {k: n for k, n in v.items() if k in CATEGORIES and isinstance(n, int) and not isinstance(n, bool)
           and 0 <= n <= SCORE_MAX}
    return out or None


HUD_STATES = ("healthy", "injured", "downed", "carried", "hooked", "dead", "escaped")   # = hookstate.STATES (no numpy here)


def _hud(v) -> dict | None:
    """1.57.134: the stored end of the survivor list – counts 0..4, a known state or None for row 0; else None.
    1.57.147: optionally ``rows`` = the last state of each of the four rows (a known state or None); a broken
    ``rows`` is dropped, the rest stays."""
    if not isinstance(v, dict):
        return None
    counts = {k: v.get(k) for k in ("dead", "escaped", "looks")}
    if not all(isinstance(n, int) and not isinstance(n, bool) and n >= 0 for n in counts.values()):
        return None
    if counts["dead"] + counts["escaped"] > 4 or v.get("own") not in HUD_STATES + (None,):
        return None
    out = {**counts, "own": v.get("own")}
    rows = v.get("rows")
    if isinstance(rows, list) and len(rows) == 4 and all(s in HUD_STATES + (None,) for s in rows):
        out["rows"] = list(rows)
    return out


VERDICTS = ("W", "L", "X")    # 1.57.118: Round.verdict; FSC-0097: "X" = the user does not want the round counted
ENDS = ("escaped", "dead")    # FSC-0097: Round.end
MAX_CHASES = 50               # 1.57.117: chases kept per round – more is a broken line


def _chases(v) -> list | None:
    """1.57.117: the stored 1v1 chases – pairs [side 0/1, seconds 0..MAX_SECONDS], at most MAX_CHASES; else None."""
    if not isinstance(v, list):
        return None
    out = []
    for e in v[:MAX_CHASES]:
        if isinstance(e, (list, tuple)) and len(e) == 2 and e[0] in (0, 1) and not isinstance(e[0], bool):
            s = _num(e[1], 0.0, MAX_SECONDS)
            if s is not None:
                out.append([int(e[0]), s])
    return out or None


EVENT_KINDS = ("hook", "unhook", "down", "hit", "gone", "chase")    # = moments.GAME_KINDS (moments needs numpy)
MAX_EVENTS = 400              # 1.57.145: events kept per round (a long round has ~40) – more is a broken line
MAX_POINTS = 300              # … and score events (~50 in a round)
POINT_NAME = re.compile(r"[A-Z0-9]{0,32}\Z")     # an event's name as scorecount folds it ("SAFEHOOKRESCUE")


def _events(v) -> list | None:
    """1.57.145: the stored course of the survivor list – [second 0..MAX_SECONDS, a known kind, row 0–4], at most
    MAX_EVENTS, in time order; else None."""
    if not isinstance(v, list):
        return None
    out = []
    for e in v[:MAX_EVENTS]:
        if (isinstance(e, (list, tuple)) and len(e) == 3 and e[1] in EVENT_KINDS and isinstance(e[2], int)
                and not isinstance(e[2], bool) and 0 <= e[2] <= 4):
            s = _num(e[0], 0.0, MAX_SECONDS)
            if s is not None:
                out.append([s, e[1], e[2]])
    return sorted(out, key=lambda e: e[0]) or None


def _points(v) -> list | None:
    """1.57.145: the stored score events – [second, a known category, points 0..SCORE_MAX, name], at most
    MAX_POINTS, in time order; a name that is not the game's folded text loads as ""; else None."""
    if not isinstance(v, list):
        return None
    from .scoreevents import CATEGORIES
    out = []
    for e in v[:MAX_POINTS]:
        if (isinstance(e, (list, tuple)) and len(e) == 4 and e[1] in CATEGORIES and isinstance(e[2], int)
                and not isinstance(e[2], bool) and 0 <= e[2] <= SCORE_MAX):
            s = _num(e[0], 0.0, MAX_SECONDS)
            if s is not None:
                name = e[3] if isinstance(e[3], str) and POINT_NAME.match(e[3]) else ""
                out.append([s, e[1], e[2], name])
    return sorted(out, key=lambda e: e[0]) or None


def course(start: float, items, limit: int) -> list | None:
    """1.57.145: ``items`` [(wall time, …)] of a round that began at ``start`` as stored rows [second, …] – in time
    order, seconds to a tenth, nothing from before the start, at most ``limit``; None when nothing is left."""
    out = []
    for it in items or ():
        t = it[0]
        if isinstance(t, (int, float)) and not isinstance(t, bool) and math.isfinite(t) and t >= start:
            out.append([round(t - start, 1), *it[1:]])
    out.sort(key=lambda e: e[0])
    return out[:limit] or None


MAX_BALANCE = 100_000_000        # the game's own cap: 5 million


def _balance(v) -> int | None:
    """1.13: the stored bloodpoint balance – a whole number ≥ 0, else None."""
    return v if isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= MAX_BALANCE else None


_LINES = jsonlcache.LineCache(_round_line)   # 1.11.10: a new round parses one line, not the whole file


def load(path: str, strict: bool = False) -> list:
    """All rounds, oldest first; broken lines and lines of lost rounds are skipped. Fresh objects each call
    (1.11.10: parsed from a cache that reads only the lines added since the last call). ``strict`` (1.57.173): a file
    that is there but cannot be read raises OSError – for every reading whose result is written back."""
    return [jsonlcache.clone(r) for r in _LINES.items(path, strict)]


def _sys(d):
    """System values of a round as stored: only numbers, None without any."""
    if not isinstance(d, dict):
        return None
    out = {}
    for k, v in d.items():
        v = _num(v, -1e15, 1e15)                                  # CR-009: finite numbers only
        if v is not None:
            out[str(k)] = v
    return out or None


def clear(path: str) -> bool:
    """Delete all rounds, the archived ones too (1.50.6). 1.57.174 (audit): False when a file could not be deleted –
    then nothing after it is touched, and the page says so (it said "deleted" with the rounds still there)."""
    with LOCK:
        for p in (path, archive_path(path, ARCHIVE)):
            try:
                os.remove(p)
            except FileNotFoundError:
                pass
            except OSError as e:
                log.warning("Verlauf nicht gelöscht: %s %s", type(e).__name__, e.errno)
                return False
    return True


def summary(rounds) -> dict:
    total = sum(r.seconds for r in rounds)
    return {"count": len(rounds), "total": total, "avg": total / len(rounds) if rounds else 0.0}


def chase_summary(rounds, side: int = 0) -> dict:
    """1.57.117: the 1v1 chases of one side timed in these rounds – count, average and the longest (seconds)."""
    times = [s for r in rounds for sd, s in (r.chases or ()) if sd == side]
    return {"count": len(times), "avg": sum(times) / len(times) if times else 0.0, "longest": max(times, default=0.0)}


def today(rounds, now: float) -> dict:
    """Today at a glance (calendar day, all filters off): rounds, killer/survivor, play time, average wait,
    most played killer, median ping; 1.8.56 ``normal`` / ``farming`` = public rounds / farming rounds (cross-play
    off) apart."""
    since = period_start("day", now)
    farming = select(rounds, since=since, role="farming")     # 1.8.56: apart from the others (1.11.5: by farming=False)
    rs = select(rounds, since=since, farming=False)
    waits = [r.wait for r in rs if r.wait is not None and normal(r)]
    killers = killers_used(rs)
    return {"count": len(rs) + len(farming), "total": sum(r.seconds for r in rs + farming),
            "killer": sum(1 for r in rs if r.role == "killer" and normal(r)),
            "survivor": sum(1 for r in rs if r.role == "survivor" and normal(r)),
            "normal": sum(1 for r in rs if normal(r)),
            "custom": sum(1 for r in rs if r.custom),          # 1.38.52: for the parts under "Runden"
            "farming": len(farming),
            "wait": sum(waits) / len(waits) if waits else None,
            "top_killer": killers[0] if killers else "",
            "ping": median([r.ping for r in rs if r.ping is not None])}


def roles_per_map(rounds) -> dict:
    """{map label: (killer rounds, survivor rounds)} – custom games and unknown roles count for neither
    (1.11.5: farming rounds count; whoever wants them out leaves them out of ``rounds``, select(farming=False))."""
    out = {}
    for r in rounds:
        k, s = out.get(r.map, (0, 0))
        if not r.custom and r.role == "killer":
            k += 1
        elif not r.custom and r.role == "survivor":
            s += 1
        out[r.map] = (k, s)
    return out


def per_map(rounds) -> list:
    """[(map label, rounds, average s, longest s)], most played first."""
    groups = {}
    for r in rounds:
        groups.setdefault(r.map, []).append(r.seconds)
    rows = [(m, len(s), sum(s) / len(s), max(s)) for m, s in groups.items()]
    return sorted(rows, key=lambda row: (-row[1], row[0].lower()))


# ------------------------------------------------------------------ filters (tab Statistik)
PERIODS = ("all", "day", "7d", "30d", "week", "month", "year")   # 7d/30d since 1.2.16
NO_REGION = "-"


def period_start(period: str, now: float):
    """Start of the current calendar day / week (Monday) / month / year in local time; None = all. "7d" / "30d"
    (1.2.16): midnight 6 / 29 days ago – today and the six / twenty-nine days before it."""
    import datetime
    if period not in PERIODS or period == "all":
        return None
    d = datetime.datetime.fromtimestamp(now).replace(hour=0, minute=0, second=0, microsecond=0)
    if period in ("7d", "30d"):
        d -= datetime.timedelta(days=6 if period == "7d" else 29)
    elif period == "week":
        d -= datetime.timedelta(days=d.weekday())
    elif period == "month":
        d = d.replace(day=1)
    elif period == "year":
        d = d.replace(month=1, day=1)
    return d.timestamp()


ROLES = ("killer", "survivor")


def select(rounds, since=None, region=None, role="all", killer=None, map_label=None, farming=None) -> list:
    """Rounds from ``since`` on; ``region``: None = all, NO_REGION = rounds without a known server;
    ``role``: all | killer | survivor | custom (custom games only) | farming (1.2.20: farming rounds only);
    ``farming`` (1.11.5, user: "die Filterung von Farming find ich kacke"): None = farming rounds count like
    any other round, False = leave them out (the switch "Farming ausblenden"), True = only them (like role
    "farming"); 1.2.20–1.11.4 every role filter but "farming" left them out. ``killer``: None = all, else only
    killer rounds with this killer; ``map_label`` (1.2.16): only this map (the label as the tables group it)."""
    out = [r for r in rounds if since is None or r.t >= since]
    if map_label is not None:                 # FSC-0047: "" = the rounds without a map
        out = [r for r in out if r.map == map_label]
    if killer:
        out = [r for r in out if r.killer == killer and r.role == "killer" and not r.custom]
    if role == "farming" or farming is True:  # a custom game is never a farming round
        out = [r for r in out if r.farming and not r.custom]
    elif farming is False:
        out = [r for r in out if not (r.farming and not r.custom)]
    if role == "custom":
        out = [r for r in out if r.custom]
    elif role in ROLES:
        out = [r for r in out if r.role == role and not r.custom]
    if region == NO_REGION:
        out = [r for r in out if not r.region]
    elif region:
        out = [r for r in out if r.region == region]
    return out


def regions_used(rounds) -> list:
    """Region codes that occur, most rounds first (for the filter list)."""
    counts = {}
    for r in rounds:
        if r.region:
            counts[r.region] = counts.get(r.region, 0) + 1
    return sorted(counts, key=lambda c: (-counts[c], c))


def killers_used(rounds) -> list:
    """Killers of the killer rounds, most rounds first (for the filter list)."""
    counts = {}
    for r in rounds:
        if r.killer and r.role == "killer" and not r.custom:
            counts[r.killer] = counts.get(r.killer, 0) + 1
    return sorted(counts, key=lambda k: (-counts[k], k))


def per_killer(rounds) -> list:
    """[(killer, rounds, average s, most played map)] of the killer rounds, most rounds first."""
    groups = {}
    for r in rounds:
        if r.killer and r.role == "killer" and not r.custom:
            groups.setdefault(r.killer, []).append(r)
    rows = []
    for k, rs in groups.items():
        top = per_map(rs)[0][0]
        rows.append((k, len(rs), sum(r.seconds for r in rs) / len(rs), top))
    return sorted(rows, key=lambda row: (-row[1], row[0]))


def per_region(rounds) -> list:
    """[(region code or NO_REGION, rounds, average s, share 0..1)], most rounds first. Without the rounds from match
    data alone: nobody measured their region, they would only lower the shares of the others."""
    groups = {}
    rounds = own(rounds)
    for r in rounds:
        groups.setdefault(r.region or NO_REGION, []).append(r.seconds)
    total = len(rounds) or 1
    rows = [(c, len(s), sum(s) / len(s), len(s) / total) for c, s in groups.items()]
    return sorted(rows, key=lambda row: (-row[1], row[0] == NO_REGION, row[0]))


# ------------------------------------------------------------------ waiting time in the lobby
HOUR_BLOCK = 3              # time of day in blocks of 3 hours (00–03, 03–06, …)


def wait_summary(rounds) -> dict:
    """Waiting times of rounds that have one (public matches whose search was seen)."""
    w = sorted(r.wait for r in rounds if r.wait is not None and normal(r))
    if not w:
        return {"count": 0, "avg": 0.0, "median": 0.0, "min": 0.0, "max": 0.0}
    # 1.55.5 (review F8): median() – an even count took the upper middle value instead of the mean of both
    return {"count": len(w), "avg": sum(w) / len(w), "median": median(w), "min": w[0], "max": w[-1]}


def _wait_key(r, by):
    import datetime
    d = datetime.datetime.fromtimestamp(r.t)
    if by == "weekday":
        return d.weekday()                                   # 0 = Monday
    if by == "hour":
        return d.hour // HOUR_BLOCK * HOUR_BLOCK             # start hour of the block
    return r.region or NO_REGION


def wait_by(rounds, by: str) -> list:
    """[(key, rounds, average wait s, shortest s)] – weekday 0..6 and hour blocks in calendar order,
    regions by shortest average wait (the answer to "where/when do I find a match fastest?")."""
    groups = {}
    for r in rounds:
        if r.wait is not None and normal(r):
            groups.setdefault(_wait_key(r, by), []).append(r.wait)
    rows = [(k, len(w), sum(w) / len(w), min(w)) for k, w in groups.items()]
    if by == "region":
        return sorted(rows, key=lambda row: (row[0] == NO_REGION, row[2]))
    return sorted(rows)


def load_by(rounds, by: str) -> list:
    """Time from the lobby found to the end of the loading screen (``Round.load``), grouped ``by`` "map" (the map
    label) or "region" (code, NO_REGION without one): [(key, rounds, average s, median s)], longest average first –
    NO_REGION last. Every round with a loading time counts (custom games have none); the page's filters decide
    which rounds come in."""
    groups = {}
    for r in rounds:
        if r.load is not None:
            key = r.map if by == "map" else (r.region or NO_REGION)
            groups.setdefault(key, []).append(r.load)
    rows = [(k, len(v), sum(v) / len(v), median(v)) for k, v in groups.items()]
    return sorted(rows, key=lambda row: (row[0] == NO_REGION, -row[2], str(row[0])))


EST_NEAR_S = 60.0           # a real wait within this of DBD's estimate counts as "met" (±1 min)


def est_accuracy(rounds) -> list:
    """How far the real wait (``Round.wait``) was from DBD's estimate (``Round.est``) per role: [(role, rounds,
    median of wait − estimate in s (positive: longer than estimated), share within ±EST_NEAR_S 0..1)] for "killer",
    "survivor" (only those with rounds) and "" = all of them. Only public rounds with both values (``normal``)."""
    groups = {}
    for r in rounds:
        if r.wait is not None and r.est is not None and normal(r):
            diff = r.wait - r.est
            groups.setdefault("", []).append(diff)
            if r.role in ROLES:
                groups.setdefault(r.role, []).append(diff)
    return [(k, len(groups[k]), median(groups[k]), sum(1 for d in groups[k] if abs(d) <= EST_NEAR_S) / len(groups[k]))
            for k in ROLES + ("",) if k in groups]


def regions_at(rounds, now: float, min_rounds: int = 3) -> tuple:
    """1.38.31 (project review F7): which region found matches fastest at this time of day – the rounds of the
    same HOUR_BLOCK (local time) with a known region and waiting time, per region: (code, rounds, median wait s,
    Ø ping ms or None), regions with at least ``min_rounds`` only, shortest median wait first. Returns
    (block start hour, rows). Pure."""
    import datetime
    block = datetime.datetime.fromtimestamp(now).hour // HOUR_BLOCK * HOUR_BLOCK
    groups = {}
    for r in rounds:
        if r.wait is None or not r.region or not normal(r) or _wait_key(r, "hour") != block:
            continue
        groups.setdefault(r.region, []).append(r)
    rows = []
    for code, rs in groups.items():
        if len(rs) < min_rounds:
            continue
        pings = [r.ping for r in rs if r.ping is not None]
        rows.append((code, len(rs), median(r.wait for r in rs), sum(pings) / len(pings) if pings else None))   # 1.55.5 (F8)
    return block, sorted(rows, key=lambda row: (row[2], row[0]))


def _change(path: str, ts, fn) -> list:
    """1.55.5 (review F2): apply ``fn(round) -> bool`` (True: changed) to the rounds that started at the times ``ts``
    and rewrite the file once – marking k rounds was k full rewrites. Returns the changed rounds in the order of
    ``ts`` (each once); nothing changed = nothing written."""
    with LOCK:
        rounds = load(path, strict=True)
        at = {}
        for r in rounds:
            at.setdefault(r.t, r)
        done, seen = [], set()
        for t in ts:
            hit = at.get(t) or next((r for r in rounds if abs(r.t - t) < 1e-6), None)
            if hit is None or id(hit) in seen:
                continue
            seen.add(id(hit))
            if fn(hit):
                done.append(hit)
        if done:
            if fn is _drop:
                gone = {id(r) for r in done}
                rounds = [r for r in rounds if id(r) not in gone]
            lost, stored = _file_lines(path)
            _rewrite(path, rounds, lost, stored, done)
        return done


def _first(changed: list):
    return changed[0] if changed else None


def _drop(_r) -> bool:
    return True


def set_role_many(path: str, ts, role: str) -> list:
    """Correct the role of the rounds that started at ``ts`` (role: killer | survivor | custom); one rewrite.
    Returns the rounds found (also those that had that role already)."""
    if role not in ROLES + ("custom",):
        raise ValueError(role)

    def change(hit):
        hit.custom = role == "custom"
        hit.role = "" if hit.custom else role       # the waiting time stays (ignored for custom games): undo-able
        return True
    return _change(path, ts, change)


def set_role(path: str, t: float, role: str):
    """Correct the role of the round that started at ``t`` (role: killer | survivor | custom).
    Rewrites the file; returns the changed round or None."""
    return _first(set_role_many(path, [t], role))


def set_verdict(path: str, t: float, verdict: str | None, was=...):
    """1.57.118: the user's own word (VERDICTS, None = none) on the round that started at ``t``. Returns the
    changed round, or None (no such round / already so). FSC-0097: ``was``: only while it still says this – the
    question on the overview never writes over a word given elsewhere since it was drawn."""
    if verdict is not None and verdict not in VERDICTS:
        raise ValueError(verdict)

    def change(hit):
        if hit.verdict == verdict or (was is not ... and hit.verdict != was):
            return False
        hit.verdict = verdict
        return True
    return _first(_change(path, [t], change))


def set_result_role(path: str, t: float, role: str):
    """1.11.8: the role the result screen showed a moment after the round was saved – only the role changes (a
    custom game stays one, farming stays). Returns the changed round, or None (no such round / already that role)."""
    if role not in ROLES:
        raise ValueError(role)

    def change(hit):
        if hit.role == role:
            return False
        hit.role = role
        return True
    return _first(_change(path, [t], change))


def set_balance(path: str, t: float, balance: int):
    """1.13: the bloodpoint balance read in the lobby after the round that started at ``t`` (it is saved at its
    end, the lobby comes later). Returns the changed round, or None (no such round / already that value)."""
    if not isinstance(balance, int) or isinstance(balance, bool) or balance < 0:
        raise ValueError(balance)

    def change(hit):
        if hit.balance == balance:
            return False
        hit.balance = balance
        return True
    return _first(_change(path, [t], change))


def set_verdict_many(path: str, ts, verdict: str | None) -> list:
    """1.57.131: set_verdict for the rounds that started at ``ts`` in one rewrite; returns the rounds changed."""
    if verdict is not None and verdict not in VERDICTS:
        raise ValueError(verdict)

    def change(hit):
        if hit.verdict == verdict:
            return False
        hit.verdict = verdict
        return True
    return _change(path, ts, change)


def set_farming_many(path: str, ts, farming: bool) -> list:
    """1.2.20: mark / unmark the rounds that started at ``ts`` as farming rounds (the role stays).
    1.5.5: marking a round as farming also drops "custom game" – a farming round is a public round, and a
    custom game is never counted as farming (select()). One rewrite; returns the rounds found."""
    def change(hit):
        hit.farming = bool(farming)
        if farming:
            hit.custom = False
        return True
    return _change(path, ts, change)


def set_farming(path: str, t: float, farming: bool):
    """set_farming_many for one round: the changed round or None."""
    return _first(set_farming_many(path, [t], farming))


def delete_many(path: str, ts) -> list:
    """Remove the rounds that started at ``ts`` (e.g. false detections); one rewrite. Returns the removed rounds."""
    return _change(path, ts, _drop)


def delete(path: str, t: float):
    """Remove the round that started at ``t`` (e.g. a false detection). Returns the removed round or None."""
    return _first(delete_many(path, [t]))


def set_killer_many(path: str, ts, killer: str) -> list:
    """Set the killer of the rounds that started at ``ts`` (also makes them killer rounds – e.g. a round
    wrongly counted as survivor has no name from the lobby); one rewrite. Returns the rounds found."""
    if not killer:
        raise ValueError(killer)

    def change(hit):
        hit.killer, hit.role, hit.custom = killer, "killer", False
        return True
    return _change(path, ts, change)


def set_killer(path: str, t: float, killer: str):
    """set_killer_many for one round: the changed round or None."""
    return _first(set_killer_many(path, [t], killer))


def set_map_many(path: str, ts, map_id: str, label: str) -> list:
    """1.38.26 (project review F3): the map of the rounds that started at ``ts`` – a wrongly read banner could not be
    corrected before (``official.correct_maps`` covers only some cases); one rewrite. Returns the changed rounds
    (not those that had that map already)."""
    if not map_id or not label:
        raise ValueError((map_id, label))

    def change(hit):
        if hit.map_id == map_id and hit.map == label:
            return False
        hit.map_id, hit.map = map_id, label
        return True
    return _change(path, ts, change)


def set_map(path: str, t: float, map_id: str, label: str):
    """set_map_many for one round: the changed round, or None (no such round / already that map)."""
    return _first(set_map_many(path, [t], map_id, label))


# ------------------------------------------------------------------ ping
def median(values):
    v = sorted(x for x in values if x is not None)
    if not v:
        return None
    n = len(v)
    return v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2


def ping_by_region(rounds) -> dict:
    """{region code: average of the rounds' ping}, only rounds with a measured ping."""
    groups = {}
    for r in rounds:
        if r.ping is not None and r.region:
            groups.setdefault(r.region, []).append(r.ping)
    return {c: sum(p) / len(p) for c, p in groups.items()}


# ------------------------------------------------------------------ system values (tab Statistik → System)
SYS_COLUMNS = ("gpu_temp", "gpu_temp_max", "gpu_hot_max", "cpu_temp", "cpu_temp_max", "gpu_load", "gpu_power",
               "vram_used_max", "throttle_s", "core_max", "cpu_power", "cpu_throttle_s", "fps", "fps_low")
SYS_PEAKS = ("gpu_temp_max", "gpu_hot_max", "gpu_mem_max", "cpu_temp_max", "gpu_power_max", "cpu_power_max",
             "vram_used_max", "ram_used_max", "throttle_s", "cpu_throttle_s")
SYS_SUMS = ("throttle_s", "cpu_throttle_s")      # added up over a group, not averaged
SYS_LOWS = ("fps_low",)         # the worst value is the lowest one (highest values: the round with the lowest)


def _sys_key(r, by: str):
    if by == "map":
        return r.map
    if by == "killer":
        return r.killer if r.role == "killer" and r.killer and not r.custom else None
    return _wait_key(r, by)


def sys_by(rounds, by: str) -> list:
    """[(key, rounds, {column: value})] for rounds with system values: averages of the round averages,
    maxima of the round maxima. Maps/killers hottest GPU first, weekday and hour blocks in calendar order."""
    groups = {}
    for r in rounds:
        if r.sys:
            key = _sys_key(r, by)
            if key is not None:
                groups.setdefault(key, []).append(r.sys)
    rows = []
    for key, items in groups.items():
        vals = {}
        for col in SYS_COLUMNS:
            got = [s[col] for s in items if col in s]
            if got:
                vals[col] = max(got) if col.endswith("_max") else sum(got) if col in SYS_SUMS else \
                    sum(got) / len(got)
        rows.append((key, len(items), vals))
    if by in ("map", "killer"):
        return sorted(rows, key=lambda row: (-row[2].get("gpu_temp", -1), -row[2].get("cpu_temp", -1), str(row[0])))
    return sorted(rows, key=lambda row: row[0])


def sys_peaks(rounds) -> list:
    """[(value key, highest value, round)] – the hottest / most loaded round of the selection."""
    out = []
    for key in SYS_PEAKS:
        best = max((r for r in rounds if r.sys and key in r.sys), key=lambda r: r.sys[key], default=None)
        if best is not None and (key not in SYS_SUMS or best.sys[key] > 0):      # "0 s throttled" is no record
            out.append((key, best.sys[key], best))
    for key in SYS_LOWS:
        worst = min((r for r in rounds if r.sys and key in r.sys), key=lambda r: r.sys[key], default=None)
        if worst is not None:
            out.append((key, worst.sys[key], worst))
    return out


def sys_average(rounds) -> dict:
    """Average of the round averages over the selection: {"gpu_temp": …, "cpu_temp": …, "n": rounds}."""
    items = [r.sys for r in rounds if r.sys]
    out = {"n": len(items)}
    for col in ("gpu_temp", "cpu_temp", "gpu_load", "cpu_load", "gpu_power", "core_max", "cpu_power", "fps", "fps_low"):
        got = [s[col] for s in items if col in s]
        if got:
            out[col] = sum(got) / len(got)
    throttled = [s["throttle_s"] for s in items if s.get("throttle_s")]
    out["throttle_rounds"], out["throttle_s"] = len(throttled), sum(throttled)
    known = [s["cpu_throttle_s"] for s in items if "cpu_throttle_s" in s]      # rounds with HWiNFO
    out["cpu_known"] = len(known)
    out["cpu_throttle_rounds"], out["cpu_throttle_s"] = sum(1 for v in known if v), sum(known)
    return out


def sys_trend(rounds, unit: str) -> list:
    """GPU temperature over time: [(bucket start, [round averages], [round maxima], [hot spot maxima])] per
    hour / day / week, empty buckets included (honest time axis), the newest MAX_BUCKETS. A slow rise over
    weeks points at dust, thermal paste or a fan."""
    from .official import bucket_of, bucket_span
    groups = {}
    for r in rounds:
        b = bucket_of(r.t, unit) if r.sys and "gpu_temp" in r.sys else None
        if b is not None:
            g = groups.setdefault(b, ([], [], []))
            g[0].append(r.sys["gpu_temp"])
            g[1].append(r.sys.get("gpu_temp_max", r.sys["gpu_temp"]))
            if "gpu_hot_max" in r.sys:
                g[2].append(r.sys["gpu_hot_max"])
    if not groups:
        return []
    return [(b, *groups.get(b, ([], [], []))) for b in bucket_span(min(groups), max(groups), unit)]   # CR-009
