"""Official match data from stats.deadbydaylight.com: kills, escapes and bloodpoints of the rounds (tab Statistik).

The program itself never goes online for this. The user's browser does: the own userscript
``matchexport.user.js`` (installed once in Tampermonkey & co.) saves the page's recent match
history – only the match fields below, no account or login data – as ``fogscout-matches.json``
into the download folder. ``take_downloads()`` reads such files (only with our format marker),
merges them into ``official.jsonl`` (one line per match, keyed by its start time) and deletes
them. Files without the marker are never touched.

The page lists the newest 30 matches only; a new batch that does not reach back to the newest
stored match leaves a gap (stored as its own line, shown in the statistics).

Matches are tied to the rounds of rounds.jsonl by map and start time (``link``). The status
names of the page are not documented: ``classify()`` sorts them by keywords, unknown ones are
shown in the statistics instead of guessed. Pure logic apart from the file handling.
"""
from __future__ import annotations

import bisect
import json
import logging
import math
import os
import re
import threading
from dataclasses import asdict, dataclass, field, fields
from functools import lru_cache

from . import fsops, history, jsonlcache
from .textnorm import fold

log = logging.getLogger(__name__)

FILE = "official.jsonl"
PREFIX = "fogscout-matches"          # file name the userscript downloads (browsers may add " (1)")
FORMAT = "fogscout-matches"          # marker inside the file
# 1.9: what userscript 1–4 (installed under the old program name) saves – read and deleted like our own files
OLD_PREFIX = "dbdmapscout-matches"
OLD_FORMAT = "dbdmapscout-matches"
URL = "https://stats.deadbydaylight.com/match-history"
# 1.8.46: opened with this hash, the userscript (from version STRUCTURE_SCRIPT) saves STRUCTURE_FILE once – the
# field names and types of the page's answer, no values; the program never reads it (it is for the user)
STRUCTURE_HASH = "#fogscout-structure"
STRUCTURE_FILE = "fogscout-structure.json"
STRUCTURE_SCRIPT = 5                    # 1.9: the hash carries the new name
# 1.8.52: opened with this hash, the userscript (from version RESAVE_SCRIPT) saves the matches once more although
# none is new (new install, lost file) – the program merges them, known ones count once
RESAVE_HASH = "#fogscout-resave"
RESAVE_SCRIPT = 5                       # 1.9: the hash carries the new name
SCRIPT = "matchexport.user.js"          # next to this module
MAX_FILE = 5_000_000                    # bytes; the page's 30 matches are ~20 kB
MAX_MATCHES = 500                       # per file
KEEP = 5000                             # newest matches kept in official.jsonl
ARCHIVE = "official-archive.jsonl"      # 1.50.6: older ones go here first (history.archive_lines), never just away
LOCK = threading.RLock()                # 1.55.5 (review F14): around every read-change-write (merge, restore)
PAGE_LIMIT = 30                         # the page gives the newest 30 matches only
EARLIEST = 1598918400.0                 # 2020-09-01: the page's stats begin here
# banner (rounds.jsonl) minus the page's start: measured +31 … +51 s, median +38 (user's data, Oct 2026)
LINK_TYPICAL = 38.0
LINK_BEFORE = 60.0                      # same map: banner at most this long before the start (clocks) …
LINK_AFTER = 180.0                      # … and this long after it
OTHER_MAP = (0.0, 90.0)                 # other map (detection wrong?): only this close
ROLES = {"VE_Slasher": "killer", "VE_Camper": "survivor"}
MIN_ROUND = 60.0                        # shorter rounds are not stored (history.MIN_SECONDS)

# Status of a survivor as the page names it / its picture (seen Oct 2026): ESCAPED / VE_Escaped,
# SACRIFICED / VE_Sacrificed, DEAD / VE_Killed, VE_SurrenderLoss / VE_SurrenderDraw (abandoned),
# ESCAPED / VE_SurrenderDraw (also abandoned: the page calls some abandons "escaped", a known bug of the
# page – the picture is right), VE_ManuallyLeftMatch (left the match). Lower case substrings; abandoning
# and leaving win when found in the name or the picture, otherwise the name decides (the picture only
# without a name); a name matching two kinds is unknown.
STATUS_KINDS = (("abandoned", ("surrender", "abandon")),
                ("gone", ("leftmatch", "disconnect", "quit")),
                ("escaped", ("escap",)),
                ("dead", ("sacrific", "killed", "dead", "died", "death", "bled", "mori")))


@dataclass
class Player:
    role: str = ""          # killer | survivor | ""
    character: str = ""
    status: str = ""        # status as the page names it (name / id), "" = none
    img: str = ""           # file name of the status picture (without folder and extension)


@dataclass
class Match:
    t: float                # start (unix seconds)
    map: str                # map name as the page shows it
    custom: bool = False
    role: str = ""          # own role: killer | survivor | ""
    character: str = ""     # own character ("The Nurse", "Meg Thomas" – as the page names it)
    seconds: float = 0.0    # own time in the match
    bp: int = 0
    status: str = ""        # own status (survivor)
    img: str = ""
    opp: list = field(default_factory=list)     # [Player]
    # 1.8.48 (userscript 3, the user's pick: own data and match infos; [] / "" / None from older files)
    mode: list = field(default_factory=list)     # [id, name] of the page's gameType
    event: str = ""                              # specialEventId
    map_key: str = ""                            # the page's map id
    duration: float = 0.0                        # the whole match (matchDuration)
    perks: list = field(default_factory=list)    # own loadout: [[id, name]] …
    addons: list = field(default_factory=list)
    offering: list = field(default_factory=list)  # [id, name] or []
    power: list = field(default_factory=list)    # killer power / survivor item: [id, name] or []
    emblems: list = field(default_factory=list)  # [[id, name, quality]]
    score: dict = field(default_factory=dict)    # {DBD_…ScoreCat_…: points}
    prestige: int | None = None
    level: int | None = None
    killer_status: str = ""


# ------------------------------------------------------------------ reading the userscript's file
def _text(v, limit=80) -> str:
    return v.strip()[:limit] if isinstance(v, str) else ""


def _num(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        return None
    return float(v)


def _status(d) -> tuple:
    """(status, picture name) of a status object as the userscript passes it on."""
    if not isinstance(d, dict):
        return "", ""
    key = ""
    for k in ("name", "status", "id", "key", "type", "label"):
        v = d.get(k)
        if isinstance(v, str) and v.strip():
            key = v.strip()[:60]
            break
        if isinstance(v, int) and not isinstance(v, bool):
            key = str(v)
            break
    img = d.get("image")
    stem = os.path.splitext(img.replace("\\", "/").rsplit("/", 1)[-1])[0][:60] if isinstance(img, str) else ""
    return key, stem


SCORE_KEY = re.compile(r"^DBD_(Camper|Slasher)ScoreCat_[A-Za-z]{1,40}$")


def _ref(v) -> list:
    """[id, name] of a perk, add-on, offering, power or mode; [] = none."""
    if not isinstance(v, dict):
        return []
    ref = [_text(v.get("id"), 80), _text(v.get("name"), 80)]
    return ref if any(ref) else []


def _refs(v, most) -> list:
    return [r for r in (_ref(x) for x in (v if isinstance(v, list) else [])[:most]) if r]


def _int(v, top=10 ** 6):
    n = _num(v)
    return int(n) if n is not None and 0 <= n < top else None


def _own_extra(me, d) -> dict:
    """1.8.48: the fields userscript 3 adds – own loadout, emblems, score, match infos."""
    lo = me.get("loadout") if isinstance(me.get("loadout"), dict) else {}
    emblems = [[_text(e.get("id"), 80), _text(e.get("name"), 80), _text(e.get("quality"), 20)]
               for e in (me.get("emblems") if isinstance(me.get("emblems"), list) else [])[:8] if isinstance(e, dict)]
    score = {k: float(v) for k, v in (me.get("score") if isinstance(me.get("score"), dict) else {}).items()
             if isinstance(k, str) and SCORE_KEY.match(k) and _num(v) is not None and 0 <= v < 1e7}
    duration = _num(d.get("duration"))
    return dict(mode=_ref(d.get("mode")), event=_text(d.get("event"), 80), map_key=_text(d.get("mapId"), 80),
                duration=duration if duration is not None and 0 <= duration < 86400 else 0.0,
                perks=_refs(lo.get("perks"), 4), addons=_refs(lo.get("addons"), 2), offering=_ref(lo.get("offering")),
                power=_ref(lo.get("power")), emblems=[e for e in emblems if any(e)], score=score,
                prestige=_int(me.get("prestige"), 1000), level=_int(me.get("level"), 1000),
                killer_status=_text(me.get("killerStatus"), 60))


def _player(d) -> Player:
    if not isinstance(d, dict):
        return Player()
    status, img = _status(d.get("status"))
    role = d.get("role")
    return Player(role=ROLES.get(role, "") if isinstance(role, str) else "", character=_text(d.get("character"), 60),
                  status=status, img=img)


def _match(d, now):
    if not isinstance(d, dict):
        return None
    t = _num(d.get("start"))
    if t is None or t < EARLIEST or (now is not None and t > now + 86400):
        return None
    me = d.get("player") if isinstance(d.get("player"), dict) else {}
    p = _player(me)
    seconds = _num(me.get("seconds"))
    bp = _num(me.get("bp"))
    opps = d.get("opponents") if isinstance(d.get("opponents"), list) else []
    return Match(t=t, map=_text(d.get("map")), custom=d.get("custom") is True, role=p.role, character=p.character,
                 seconds=max(0.0, seconds) if seconds is not None and seconds <= history.MAX_SECONDS else 0.0,
                 bp=int(bp) if bp is not None and 0 <= bp <= MAX_BP else 0,
                 status=p.status, img=p.img, opp=[_player(o) for o in opps[:8]], **_own_extra(me, d))


def _safe_match(d, now):
    """1.8.38: one match of an odd shape is skipped – it must not cost the others of the file."""
    try:
        return _match(d, now)
    except Exception as e:                       # all of its text: the log masks it, then nothing is cut
        log.warning("Offizielle Daten: ein Match übersprungen (%s: %s)", type(e).__name__, e)
        return None


def parse(data, now=None):
    """Matches of a file the userscript saved -> ([Match], script version). ValueError: not such a file."""
    if not isinstance(data, dict) or data.get("format") not in (FORMAT, OLD_FORMAT) \
            or not isinstance(data.get("matches"), list):
        raise ValueError("not a Fog Scout match file")
    out = [m for m in (_safe_match(d, now) for d in data["matches"][:MAX_MATCHES]) if m is not None]
    script = data.get("script")
    return out, script if isinstance(script, int) and not isinstance(script, bool) else 0


def script_version(path: str) -> int:
    """``@version`` of the bundled userscript (0 = unreadable)."""
    try:
        with open(path, encoding="utf-8") as fh:
            m = re.search(r"^//\s*@version\s+(\d+)", fh.read(4000), re.M)
    except OSError:
        return 0
    return int(m.group(1)) if m else 0


# ------------------------------------------------------------------ official.jsonl
MAX_PAIRS = 8                    # perks, add-ons, emblems of one stored match (the game: 4 / 2 / 4)
MAX_BP = 10_000_000              # a match gives some 100,000 at most; charts draw a tick per step up to the largest


def _match_line(line: str):
    """One stored line → Match, None for a gap line or another value."""
    d = json.loads(line)
    if not isinstance(d, dict) or d.get("gap"):
        return None
    t = float(d["t"])
    seconds = float(d.get("seconds") or 0)
    if not history.plausible(t, seconds):   # 1.46.4: NaN/Infinity; red-team RS-001: and values no date can hold
        raise ValueError("start or length is not a date the program can show")
    opp = [Player(**{k: str(o.get(k) or "") for k in ("role", "character", "status", "img")})
           for o in d.get("opp") or [] if isinstance(o, dict)]
    return Match(t=t, map=str(d.get("map") or ""), custom=bool(d.get("custom")),
                 role=str(d.get("role") or ""), character=str(d.get("character") or ""),
                 seconds=seconds, bp=min(max(int(d.get("bp") or 0), 0), MAX_BP),
                 status=str(d.get("status") or ""), img=str(d.get("img") or ""), opp=opp, **_stored_extra(d))


_LINES = jsonlcache.LineCache(_match_line)   # 1.11.10: parsed again only when the file changed


def load(path: str, strict: bool = False) -> list:
    """All stored matches, oldest first; broken lines and gap lines are skipped. Fresh objects each call (the
    lists inside – opponents, loadout – are shared with the cache and never changed in place). ``strict``: see
    jsonlcache.LineCache.items – for every reading whose result is written back. FSC-0047: a start that stands in the
    file twice is one match (``filled``: the later line, completed from the earlier one)."""
    one = {}
    for m in _LINES.items(path, strict):
        k = round(m.t)
        one[k] = filled(one[k], m) if k in one else jsonlcache.clone(m)
    return sorted(one.values(), key=lambda m: m.t)


def _stored_extra(d) -> dict:
    """1.8.48: the extra fields of a stored line (lines from before have none – the defaults)."""
    def pairs(v, width=2):
        # 1.57.174 (audit): as many as a match can have – 5000 perks in a damaged line made 12 million pairs
        return [[str(x) for x in r[:width]] for r in (v[:MAX_PAIRS] if isinstance(v, list) else [])
                if isinstance(r, list) and len(r) >= width]

    def pair(v):
        return [str(x) for x in v[:2]] if isinstance(v, list) and len(v) >= 2 else []

    def opt_int(v):     # CR-009: finite, no bool
        return int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) \
            and abs(v) < 1e9 else None

    def num(v):
        return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) else None

    score = d.get("score") if isinstance(d.get("score"), dict) else {}
    return dict(mode=pair(d.get("mode")), event=str(d.get("event") or ""), map_key=str(d.get("map_key") or ""),
                duration=min(max(num(d.get("duration")) or 0.0, 0.0), _max_round_s()),
                perks=pairs(d.get("perks")), addons=pairs(d.get("addons")),
                offering=pair(d.get("offering")), power=pair(d.get("power")), emblems=pairs(d.get("emblems"), 3),
                score={str(k): num(v) for k, v in score.items() if num(v) is not None},
                prestige=opt_int(d.get("prestige")), level=opt_int(d.get("level")),
                killer_status=str(d.get("killer_status") or ""))


def _plausible(t) -> bool:
    from .history import plausible
    return plausible(t)


def _max_round_s() -> float:
    from .history import MAX_SECONDS
    return MAX_SECONDS


def _gap_line(line: str):
    """A stored gap line -> (from, to), None for anything else (raises like json.loads and float)."""
    d = json.loads(line)
    if isinstance(d, dict) and d.get("gap"):
        a, b = float(d["from"]), float(d["to"])
        # CR-009: dates the program can show, in order (time.localtime raised on 1e300)
        if _plausible(a) and _plausible(b) and a <= b:
            return a, b
    return None


def load_gaps(path: str, strict: bool = False) -> list:
    """[(newest stored match before, oldest match of the next file)]: matches in between may be missing."""
    out = []
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:     # 1.12.3: see history._lost_lines
            for line in fh:
                if '"gap"' not in line:          # 1.16.2: quick skip – parsing 3000 matches took ~25 ms (settings page)
                    continue
                try:
                    gap = _gap_line(line)
                    if gap is not None:
                        out.append(gap)
                except (ValueError, KeyError, TypeError, ArithmeticError, RecursionError):
                    continue
    except OSError as e:
        if strict and not isinstance(e, FileNotFoundError):
            raise
        return []
    return out


def _write(path: str, matches, gaps) -> None:
    lines = [(m.t, json.dumps(asdict(m), ensure_ascii=False)) for m in matches] + \
        [(b, json.dumps({"gap": True, "from": a, "to": b})) for a, b in gaps]
    text = "".join(line + "\n" for _t, line in sorted(lines, key=lambda x: x[0]))
    fsops.write_atomic(path, text.encode("utf-8"))   # 1.38.5 (see history._rewrite)


def _known(v) -> int:
    """How much a stored value says: its texts and numbers that are not empty."""
    if isinstance(v, Player):
        return sum(map(bool, (v.role, v.character, v.status, v.img)))
    if isinstance(v, list):
        return sum(map(_known, v))
    return int(bool(v))


def _status_of(old, new) -> tuple:
    """(status, picture) of a match or a player from both: they belong together (the picture alone tells an abandon from
    an escape), so what only ``old`` knows is taken when the two do not contradict each other."""
    both = [(a, b) for a, b in ((old.status, new.status), (old.img, new.img)) if a and b]
    kinds = {classify(old.status, old.img), classify(new.status, new.img)} - {None}
    if any(a != b for a, b in both) or not both and len(kinds) > 1:
        return new.status, new.img
    return new.status or old.status, new.img or old.img


def _pairs(a: list, b: list, name) -> list | None:
    """The entries of ``a`` and ``b`` that are the same thing (``name`` of it), in the order of the longer list, as
    (of a or None, of b or None) – None when that is not certain."""
    if len(a) == len(b) and all(not name(x) or not name(y) or name(x) == name(y) for x, y in zip(a, b)):
        return list(zip(a, b))
    of_a, of_b = {name(x): x for x in a}, {name(y): y for y in b}
    if len(of_a) < len(a) or len(of_b) < len(b) or "" in of_a or "" in of_b:
        return None
    long, short = (of_a, of_b) if len(of_a) >= len(of_b) else (of_b, of_a)
    return [(of_a.get(k), of_b.get(k)) for k in long] if short.keys() <= long.keys() else None


def _list_of(a: list, b: list) -> list:
    """The list – opponents, perks, one [id, name] … – ``b`` with what only ``a`` knows of the same entries; when it is not
    certain which are the same, the one that says more."""
    if not a or not b:
        return a or b
    if all(isinstance(x, str) for x in a + b):                       # one [id, name]
        return [y or x for x, y in zip(a, b)] if len(a) == len(b) and (a[0] == b[0] or not (a[0] and b[0])) else b
    players = all(isinstance(x, Player) for x in a + b)
    if not players and not all(isinstance(x, list) and x for x in a + b):
        pairs = None
    else:
        pairs = _pairs(a, b, (lambda p: p.character) if players else (lambda r: r[0] or r[1]))
    if pairs is None:
        return a if _known(a) > _known(b) else b
    out = []
    for x, y in pairs:
        if x is None or y is None:
            out.append(x or y)
        elif players:
            status, img = _status_of(x, y)
            out.append(Player(y.role or x.role, y.character or x.character, status, img))
        else:
            out.append([v or u for u, v in zip(x, y)] if len(x) == len(y) else y)
    return out


def filled(old: Match, new: Match) -> Match:
    """FSC-0047: ``new`` with what only ``old`` (the same match) knows – an export that says less takes nothing away.
    A known value of ``new`` counts as before; empty, 0 or missing leaves the one of ``old``. Status: _status_of, lists:
    _list_of."""
    keep = {}
    for f in fields(Match):
        a, b = getattr(old, f.name), getattr(new, f.name)
        if isinstance(b, dict):
            b = {**a, **{k: v for k, v in b.items() if v or k not in a}}
        elif isinstance(b, list):
            b = _list_of(a, b)
        elif b is None or a and not b:                               # prestige 0 is a value, None is none
            b = a
        keep[f.name] = b
    keep["status"], keep["img"] = _status_of(old, new)
    return Match(**keep)


def merge(path: str, matches) -> tuple:
    """Add matches (a match already stored takes over what the newer copy knows: ``filled``). -> (new matches, gap or
    None).
    1.57.173 (reproduced: 100 stored matches gone): a file that could not be read for a moment counted as empty and
    was written anew with the new matches only – now OSError, and nothing is written."""
    with LOCK:
        stored = {round(m.t): m for m in load(path, strict=True)}
        gaps = load_gaps(path, strict=True)
        newest = max(stored) if stored else None
        new = len({round(m.t) for m in matches} - stored.keys())      # 1.57.174: a start twice in the file is one
        after = dict(stored)
        for m in matches:
            k = round(m.t)
            after[k] = filled(after[k], m) if k in after else m
        if not new and after == stored:
            return 0, None                                             # nothing new: not written again
        gap = None
        if newest is not None and len(matches) >= PAGE_LIMIT and min(m.t for m in matches) > newest:
            gap = (float(newest), min(m.t for m in matches))
            gaps.append(gap)
        write_kept(path, sorted(after.values(), key=lambda m: m.t), gaps)
        return new, gap


def _rescue_unreadable(path: str) -> None:
    """1.57.174 (audit): as history._rescue_unreadable – a stored line with one odd value was skipped by the reading
    and gone with the next rewrite; it goes to ``<file>.rejected`` first."""
    from . import history
    try:
        with open(path, "rb") as fh:
            lines = [raw for raw in fh.read().split(b"\n") if raw.strip()]
    except FileNotFoundError:
        return
    if len(lines) == len(_LINES.items(path, True)) + len(load_gaps(path, strict=True)):
        return
    bad = []
    for raw in lines:
        try:
            text = raw.decode("utf-8")
            if _match_line(text) is not None or _gap_line(text) is not None:
                continue
        except (ValueError, KeyError, TypeError, AttributeError, ArithmeticError, RecursionError):
            pass
        bad.append(raw.decode("utf-8", "replace").rstrip("\r"))
    if bad:
        history._append_line(path + history.REJECTED, "\n".join(bad))
        log.info("Offizielle Daten: %d unlesbare Zeile(n) nach %s verschoben", len(bad),
                 os.path.basename(path) + history.REJECTED)


def write_kept(path: str, ordered, gaps) -> list:
    """Write the matches ``ordered`` (oldest first) and ``gaps``: the newest KEEP stay in the file, older ones go to
    the archive first (when that cannot be written, nothing is taken out). Returns the matches kept in the file.
    1.55.5 (review F6): shared with backups.restore, which cut to KEEP without archiving."""
    kept = ordered[-KEEP:]
    with LOCK:
        _rescue_unreadable(path)
        if len(ordered) > KEEP:
            from . import history
            try:
                history.archive_lines(history.archive_path(path, ARCHIVE),
                                      [json.dumps(asdict(m), ensure_ascii=False) for m in ordered[:-KEEP]])
            except OSError:
                kept = ordered                               # not archived: nothing is taken out
        _write(path, kept, [g for g in gaps if kept and g[1] >= kept[0].t])
    return kept


def clear(path: str) -> None:
    from . import history
    for p in (path, history.archive_path(path, ARCHIVE)):    # 1.50.6: the archived matches go with them
        try:
            os.remove(p)
        except OSError:
            pass


# ------------------------------------------------------------------ download folder
def downloads_dir() -> str:
    """The user's download folder (Windows: known folder "Downloads", wherever it was moved to)."""
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes

            class GUID(ctypes.Structure):
                _fields_ = [("Data1", wintypes.DWORD), ("Data2", wintypes.WORD), ("Data3", wintypes.WORD),
                            ("Data4", ctypes.c_ubyte * 8)]
            folder = GUID(0x374DE290, 0x123F, 0x4565, (ctypes.c_ubyte * 8)(0x91, 0x64, 0x39, 0xC4, 0x92, 0x5E, 0x46, 0x7B))
            buf = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(folder), 0, None, ctypes.byref(buf)) == 0:
                path = buf.value
                ctypes.windll.ole32.CoTaskMemFree(buf)
                if path:
                    return path
        except Exception:
            pass
    return os.path.join(os.path.expanduser("~"), "Downloads")


def pending(folder: str) -> list:
    """Files of the userscript in ``folder``: fogscout-matches.json, … (1).json, oldest first."""
    try:
        with os.scandir(folder) as it:
            found = [e for e in it if e.name.lower().startswith((PREFIX, OLD_PREFIX))
                     and e.name.lower().endswith(".json")
                     and e.is_file()]
        stamped = [(e.stat().st_mtime, e.name, e.path) for e in found]
    except OSError:                       # 1.8.38: also a file that vanished between the scan and stat()
        return []
    return [path for _t, _n, path in sorted(stamped)]


@dataclass
class Taken:
    files: int = 0                  # files read and deleted
    matches: int = 0                # matches in them
    new: int = 0                    # … not stored before
    gaps: list = field(default_factory=list)
    script: int = 0                 # lowest userscript version seen
    unreadable: list = field(default_factory=list)   # not (yet) readable: still being written, locked, broken
    foreign: list = field(default_factory=list)      # the name fits, the content is not ours: left alone
    undeleted: list = field(default_factory=list)    # [(path, error)] read, but could not be deleted
    fresh: list = field(default_factory=list)        # the matches not stored before (for the summary)


def take_downloads(folder: str, store: str, now=None) -> Taken:
    """Read the userscript's files from ``folder`` into ``store`` and delete them."""
    res = Taken()
    for path in pending(folder):
        # 1.57.69 (deep review SEC-02, reproduced with a junction on Windows): read and deleted through one handle that
        # nobody else can open meanwhile – what goes is the very file that was read and found ours. Before, it was
        # deleted by name after the merge: a download folder swapped for a junction in between made the elevated
        # program delete a file of that name wherever the junction pointed.
        try:
            fh = fsops.ExclusiveHandle(path, plain=True)
        except fsops.NotInside:           # a link of that name: not ours
            res.foreign.append(path)
            continue
        except OSError:                   # still being written (the browser holds it), locked, gone
            res.unreadable.append(path)
            continue
        with fh:
            try:
                raw = fh.read(MAX_FILE)
                if len(raw) > MAX_FILE:
                    res.foreign.append(path)
                    continue
                data = json.loads(raw.decode("utf-8"))
            except (OSError, ValueError):
                res.unreadable.append(path)
                continue
            except RecursionError:        # 1.8.38: nested deeper than json can read – not ours
                res.foreign.append(path)
                continue
            try:
                matches, script = parse(data, now)
            except Exception:             # 1.8.38: any other shape (before: a TypeError ended every later import)
                res.foreign.append(path)
                continue
            if matches:
                try:
                    known = {round(m.t) for m in load(store, strict=True)} | {round(m.t) for m in res.fresh}
                    new, gap = merge(store, matches)
                except OSError as e:          # 1.57.173: our own file is locked – the export stays for the next look
                    log.info("Match-Daten: %s nicht eingelesen (%s)", os.path.basename(path), type(e).__name__)
                    res.unreadable.append(path)
                    continue
                res.fresh.extend({round(m.t): m for m in matches if round(m.t) not in known}.values())
                res.new += new
                if gap:
                    res.gaps.append(gap)
            res.files += 1
            res.matches += len(matches)
            res.script = script if not res.script else min(res.script, script)
            try:
                fh.delete()
            except OSError as e:
                res.undeleted.append((path, str(e)))
    return res


# ------------------------------------------------------------------ evaluation
@lru_cache(maxsize=1024)          # pure; the statistics ask ~90 000 times for a handful of names (5000 rounds)
def classify(status: str, img: str = "") -> str | None:
    """"escaped" | "dead" | "abandoned" | "gone" (left the match) | None (unknown) for a status
    name and the name of its picture."""
    texts = [t.lower() for t in (status, img) if t]
    for kind, words in STATUS_KINDS[:2]:
        if any(w in t for t in texts for w in words):
            return kind
    for t in texts:
        kinds = {kind for kind, words in STATUS_KINDS[2:] if any(w in t for w in words)}
        if kinds:
            return kinds.pop() if len(kinds) == 1 else None
    return None


def survivors(m: Match) -> list:
    return [p for p in m.opp if p.role == "survivor"]


# 1.57.144: 180 -> 240. Measured on the user's rounds (12/2026): 21 unmarked farming rounds in runs of 2.2–3.5 min
# against the same characters were just over three minutes; 300 s found one more
FARM_RUN_MAX_S = 240      # 1.8.88: a round this short …
FARM_RUN_MIN = 3          # … this many times in a row …
FARM_RUN_GAP_S = 900      # … with at most this pause between them, against the same character: looks like farming


def farming_runs(pairs, max_seconds: float = FARM_RUN_MAX_S, min_run: int = FARM_RUN_MIN,
                 gap_s: float = FARM_RUN_GAP_S) -> list:
    """1.8.88 (user: farming rounds the lobby look missed had to be marked by hand): the rounds of ``pairs``
    [(round, match)] that form runs of at least ``min_run`` short rounds in a row against the same character –
    as survivor the same killer, as killer at least two of the same survivors (or all, with fewer) – with no
    more than ``gap_s`` between the end of one and the start of the next. A suggestion for the user, never a
    verdict: the caller asks before marking anything – except for rounds from match data alone (FSC-0026)."""
    out = []
    run = []                                                    # [(round, names)] of the run being built
    for r, m in sorted(pairs, key=lambda p: p[0].t):
        names = opponent_names(m)
        short = 0 < r.seconds <= max_seconds and names
        if short and run:
            prev_r, prev_names, _prev_role = run[-1]
            common = names & prev_names
            need = 1 if m.role == "survivor" else min(2, len(names), len(prev_names))
            if r.t - (prev_r.t + prev_r.seconds) <= gap_s and len(common) >= need and m.role == run[-1][2]:
                run.append((r, names, m.role))
                continue
        if len(run) >= min_run:
            out.extend(x[0] for x in run)
        run = [(r, names, m.role)] if short else []
    if len(run) >= min_run:
        out.extend(x[0] for x in run)
    return out


FULL_SCORE = 10000         # a score category is full at this many points (= builds.SCORE_MAX)
FULL_CATEGORIES = 4        # … and a role has this many of them


def full_score(m: Match) -> bool:
    """1.57.144: every one of the four score categories of the own match is full. Measured on the user's rounds
    (12/2026): 23 % of the survivor and 36 % of the killer farming matches end like this, and of 232 matches not
    marked as farming 17 did – every one of them farming the lobby look had missed (all four full takes a killer
    who lets it happen: Brutality alone is full in 6 % of the real killer matches). A suggestion, never a
    verdict – except for rounds from match data alone (FSC-0026)."""
    return (m.role in ("killer", "survivor") and len(m.score) >= FULL_CATEGORIES
            and all(isinstance(v, (int, float)) and v >= FULL_SCORE for v in m.score.values()))


def opponent_names(m: Match) -> set:
    """1.8.73: the characters of the other players of ``m`` as the page names them ("" left out) – the setting
    farming_opponents names farming partners by them."""
    return {p.character for p in m.opp if p.character}


def kills(m: Match):
    """Survivors that died or abandoned in a killer match (an abandon counts as a kill, like the killer's
    result in the game); None: no killer match or the status or (FSC-0047) the role of an opponent is unknown."""
    try:
        return m.__dict__["_kills"]      # 1.3.5: kept on the match (never changed once read): the statistics
    except KeyError:                     # asked ~17 000 times per filter click with 5000 rounds
        pass
    if m.role != "killer" or not survivors(m):
        n = None
    else:
        kinds = [classify(p.status, p.img) for p in survivors(m)]
        n = None if None in kinds or not all(p.role for p in m.opp) else kinds.count("dead") + kinds.count("abandoned")
    m.__dict__["_kills"] = n
    return n


def abandons(m: Match) -> int:
    """Survivors that abandoned in a killer match."""
    return sum(1 for p in survivors(m) if classify(p.status, p.img) == "abandoned") if m.role == "killer" else 0


def escaped(m: Match):
    """Survivor match: True = escaped, False = died / abandoned / left, None = no survivor match or unknown."""
    if m.role != "survivor":
        return None
    kind = classify(m.status, m.img)
    return None if kind is None else kind == "escaped"


# 1.8.46: how a survivor's match ended, finer than classify(): "dead" split into sacrificed (hook) and killed
# (the page's DEAD / VE_Killed – a mori or another kill by the killer)
FATES = ("escaped", "sacrificed", "killed", "abandoned", "gone")


def fate(status: str, img: str = "") -> str | None:
    """One of FATES for a status name and its picture, None = unknown."""
    kind = classify(status, img)
    if kind != "dead":
        return kind
    return "sacrificed" if any("sacrific" in t.lower() for t in (status, img) if t) else "killed"


def fates(pairs) -> dict:
    """{fate: count} of the survivors in the killer matches of ``pairs`` ([(round, match)]); None = unknown."""
    out = {}
    for _r, m in pairs:
        if m.role == "killer":
            for p in survivors(m):
                f = fate(p.status, p.img)
                out[f] = out.get(f, 0) + 1
    return out


def clean_kills(pairs) -> list:
    """Kills of the killer matches in which no survivor abandoned or left (a 4v4 to the end)."""
    out = []
    for _r, m in pairs:
        if m.role != "killer" or not survivors(m) or kills(m) is None:
            continue
        fs = [fate(p.status, p.img) for p in survivors(m)]
        if None not in fs and "abandoned" not in fs and "gone" not in fs:
            out.append(fs.count("sacrificed") + fs.count("killed"))
    return out


@dataclass
class Opponent:
    name: str                   # character as the page names it
    role: str                   # the opponent's role: survivor (you played killer) | killer (you played survivor)
    n: int = 0                  # matches against it
    fates: dict = field(default_factory=dict)       # {fate | None: count} – of that survivor / of you


def opponents(pairs) -> list:
    """1.8.46: the characters you met (only characters – the page's player names never reach the file): as killer
    every survivor with how its match ended, as survivor the killer with how your match ended. Most met first."""
    found = {}

    def add(name, role, f):
        if not name:
            return
        o = found.setdefault((name, role), Opponent(name, role))
        o.n += 1
        o.fates[f] = o.fates.get(f, 0) + 1

    for _r, m in pairs:
        if m.role == "killer":
            for p in survivors(m):
                add(p.character, "survivor", fate(p.status, p.img))
        elif m.role == "survivor":
            killer = next((p for p in m.opp if p.role == "killer"), None)
            if killer is not None:
                add(killer.character, "killer", fate(m.status, m.img))
    return sorted(found.values(), key=lambda o: (-o.n, o.role, o.name.lower()))


def share(counts: dict, *keys):
    """Share of ``keys`` among the known fates in ``counts`` (None without any)."""
    known = sum(v for k, v in counts.items() if k is not None)
    return sum(counts.get(k, 0) for k in keys) / known if known else None


def mode_key(m) -> str:
    """1.8.49: the match's game mode as the page names it (gameType id, else its name); "" = not known (a file
    from before userscript 3)."""
    return (m.mode[0] or m.mode[1]) if m is not None and m.mode else ""


def modes_seen(matches) -> list:
    """[(key, label)] of the game modes among ``matches``, the most played first."""
    count, label = {}, {}
    for m in matches:
        key = mode_key(m)
        if key:
            count[key] = count.get(key, 0) + 1
            label[key] = m.mode[1] or key
    return [(k, label[k]) for k in sorted(count, key=lambda k: (-count[k], label[k].lower()))]


def unknown_statuses(matches) -> dict:
    """{status as named on the page: count} of the statuses classify() does not know."""
    out = {}
    for m in matches:
        players = survivors(m) if m.role == "killer" else [Player(status=m.status, img=m.img)] \
            if m.role == "survivor" else []
        for p in players:
            if classify(p.status, p.img) is None:
                key = " / ".join(x for x in (p.status, p.img) if x) or "–"
                out[key] = out.get(key, 0) + 1
    return out


def map_index(maps) -> dict:
    """{fold(name): map id} over all names, languages and aliases of the catalog's maps, and the
    labels with layout ("Coal Tower II") as rounds.jsonl stores them."""
    out = {}
    for m in maps.values():
        labels = [m.label(v) for v in getattr(m, "variants", None) or {}]
        for name in list(m.names.values()) + list(m.aliases or []) + labels:
            if fold(name):
                out.setdefault(fold(name), m.id)
    return out


def link(rounds, matches, map_id_of) -> tuple:
    """Tie rounds (rounds.jsonl) to official matches by start time; same map first, then the offset
    closest to the usual one.

    -> ({index in rounds: Match}, [(round, Match)] tied although the maps differ). A match is used
    once; an official map the catalog does not know never counts as "different"."""
    order = sorted(range(len(matches)), key=lambda i: matches[i].t)
    times = [matches[i].t for i in order]
    mids = {}
    pairs = []
    for ri, r in enumerate(rounds):
        for mi in order[bisect.bisect_left(times, r.t - LINK_AFTER):bisect.bisect_right(times, r.t + LINK_BEFORE)]:
            m = matches[mi]
            off = r.t - m.t                          # banner minus start
            if m.map not in mids:
                mids[m.map] = map_id_of(m.map)
            same = mids[m.map] is None or mids[m.map] == r.map_id
            if same or OTHER_MAP[0] <= off <= OTHER_MAP[1]:
                pairs.append((not same, abs(off - LINK_TYPICAL), ri, mi))
    tied, used, other = {}, set(), []
    for differs, _dt, ri, mi in sorted(pairs):
        if ri in tied or mi in used:
            continue
        tied[ri] = matches[mi]
        used.add(mi)
        if differs:
            other.append((rounds[ri], matches[mi]))
    return tied, other


def whole_first(rounds, whole: int, tied: dict, map_id_of) -> None:
    """FSC-0047: a round whose end was missed (index from ``whole`` on) hands its match in ``tied`` to a complete one
    without a match that fits it as well: the same map, the banner where a banner can be. link() only knows the starts,
    so the round counted twice – once alone, once with the length of the match."""
    free = sorted((rounds[k].t, k) for k in range(whole) if k not in tied)
    for i in sorted(i for i in tied if i >= whole):
        m, r = tied[i], rounds[i]
        a, b = bisect.bisect_left(free, (m.t - LINK_BEFORE,)), bisect.bisect_right(free, (m.t + OTHER_MAP[1], whole))
        fits = [(abs(t - m.t - LINK_TYPICAL), t, k) for t, k in free[a:b] if rounds[k].map_id == r.map_id
                and map_id_of(m.map) in (None, r.map_id) and (not m.seconds or t < m.t + m.seconds)]
        if fits:
            _off, t, k = min(fits)
            tied[k] = tied.pop(i)
            free.remove((t, k))


DELETED_MAX = 500                       # rounds deleted by hand that are remembered (setting rounds_deleted)


EXACT = "match"                         # third value of such an entry: its start is the start of the match itself


@dataclass
class Deleted:
    """A round the user deleted, as far as link() needs it. ``exact`` (FSC-0047): ``t`` is the start of its match, not
    the time of its banner."""
    t: float
    map_id: str
    exact: bool = False


def deleted_kept(raw) -> list:
    """The setting rounds_deleted, [[start, map id], [start, map id, EXACT], …], the newest DELETED_MAX without what is
    no such entry (the file can be edited)."""
    return [x for x in (raw if isinstance(raw, list) else ())
            if isinstance(x, (list, tuple)) and (len(x) == 2 or len(x) == 3 and x[2] == EXACT)
            and type(x[0]) in (int, float) and abs(x[0]) < 1e12 and isinstance(x[1], str)][-DELETED_MAX:]


def deleted_rounds(raw) -> list:
    """``deleted_kept`` as Deleted."""
    return [Deleted(float(x[0]), x[1], len(x) == 3) for x in deleted_kept(raw)]


def deleted_starts(deleted) -> set:
    """The starts of the matches deleted by hand that are known exactly (as merge() tells matches apart)."""
    return {round(d.t) for d in deleted if d.exact}


def since_of(raw):
    """The setting matches_since: a time, 0 for no limit, None when it is not decided (or no such number)."""
    return float(raw) if type(raw) in (int, float) and 0 <= raw < 1e12 else None


def alone(matches, taken, counted, map_id_of, since, deleted=(), off=None) -> tuple:
    """FSC-0026: the matches that count as a round of their own because Fog Scout was not running (or missed them) ->
    (those, the ones left out because they overlap a round of ``counted``).

    A match counts exactly once: not when its id() is in ``taken`` (a counted round has it), not when an own counted
    round lies over it although link() did not tie the two, not when it is shorter than a round or of unknown length,
    not before ``since`` (None: none counts) and not when it belongs to a round of ``deleted``: by its start when that
    was known, else by the rules of link(), so it also stays away when it is only read after the round was deleted.
    ``off`` (id(round) -> its match): such a round ends no later than its match – the end is noticed late."""
    if since is None:
        return [], []
    exact = deleted_starts(deleted)
    left = [m for m in matches if id(m) not in taken and m.seconds >= MIN_ROUND and m.t >= since
            and round(m.t) not in exact]
    ends_at = {i: m.t + m.seconds for i, m in (off or {}).items() if m.seconds > 0}
    spans = sorted((r.t, min(r.t + r.seconds, ends_at.get(id(r), math.inf))) for r in counted)
    starts, ends, top = [a for a, _b in spans], [], float("-inf")
    for _a, b in spans:                              # the latest end of all rounds up to this one
        top = max(top, b)
        ends.append(top)
    out, over = [], []
    for m in left:
        k = bisect.bisect_left(starts, m.t + m.seconds)
        (over if k and ends[k - 1] > m.t else out).append(m)
    gone, _other = link([d for d in deleted if not d.exact], out, map_id_of)
    ids = {id(m) for m in gone.values()}
    return [m for m in out if id(m) not in ids], over


def phantoms(rounds, tied) -> set:
    """Indices of untied rounds whose banner falls into the middle of a match that already belongs to another
    round: DBD shows the banner only at the start, so it was something in the game world that looked like one
    (the overlay switched maps mid-match). They do not count – display only, rounds.jsonl stays as it is."""
    spans = sorted((m.t + OTHER_MAP[1], m.t + m.seconds) for m in tied.values() if m.seconds)
    starts = [a for a, _b in spans]
    out = set()
    for i, r in enumerate(rounds):
        if i in tied:
            continue
        k = bisect.bisect_left(starts, r.t) - 1          # the latest match whose banner time lies before r
        if k >= 0 and spans[k][0] < r.t < spans[k][1]:
            out.add(i)
    return out


def correct_maps(pairs, map_id_of, label_of) -> dict:
    """Rounds tied to a match on another map (the detection was wrong) take the page's map – as layout I:
    since patch 8.6.0 the other layouts exist only in custom games. pairs: [(round, match)];
    -> {id(round): the label as detected}."""
    fixed = {}
    for r, m in pairs:
        mid = map_id_of(m.map)
        if mid and mid != r.map_id:
            fixed[id(r)] = r.map
            r.map_id, r.map = mid, label_of(mid) or m.map
    return fixed


MAX_BUCKETS = 30


def bucket_start(t: float, unit: str) -> float:
    """Start of the hour / day / week (Monday) that ``t`` falls in, local time."""
    import datetime
    d = datetime.datetime.fromtimestamp(t).replace(minute=0, second=0, microsecond=0)
    if unit != "hour":
        d = d.replace(hour=0)
    if unit == "week":
        d -= datetime.timedelta(days=d.weekday())
    return d.timestamp()


def bucket_of(t: float, unit: str):
    """bucket_start, or None for a time the local clock cannot place: Windows has no local time for a stamp at the
    start of 1970 (fromtimestamp/timestamp raise OSError) – such a round is left out of a trend instead of
    taking the whole page down."""
    try:
        return bucket_start(t, unit)
    except (OSError, OverflowError, ValueError):
        return None


def _next_bucket(start: float, unit: str) -> float:
    import datetime
    if unit == "hour":      # 1.46.4: an hour is 3600 s – the local clock skipped the repeated hour of a DST end
        return bucket_start(start + 3601, unit)
    d = datetime.datetime.fromtimestamp(start)
    d += {"hour": datetime.timedelta(hours=1), "day": datetime.timedelta(days=1),
          "week": datetime.timedelta(days=7)}[unit]
    return bucket_start(d.timestamp() + 1, unit)       # a DST change shifts the clock, not the bucket


def bucket_span(first: float, last: float, unit: str) -> list:
    """CR-009 (code review): the starts of the newest MAX_BUCKETS buckets from ``first`` to ``last`` (both bucket
    starts), oldest first – counted back from ``last``: walking forward from ``first`` made a round of 1970 next to
    one of today over a million steps (the window froze) before all but the last 30 were thrown away."""
    out = [last]
    while len(out) < MAX_BUCKETS:
        b = bucket_of(out[-1] - 1, unit)
        if b is None or b < first or b >= out[-1]:
            break
        out.append(b)
    return out[::-1]


def trend(pairs, unit: str) -> list:
    """Kills and escapes over time: [(bucket start, [kills …], [escaped …])] per hour / day / week from the
    first to the last round with a known result, buckets without one included (empty lists) so the time axis
    stays honest; the newest MAX_BUCKETS. pairs: [(round, match)]."""
    groups = {}
    for r, m in pairs:
        k, e = kills(m), escaped(m)
        if k is None and e is None:
            continue
        b = bucket_of(r.t, unit)
        if b is None:
            continue
        g = groups.setdefault(b, ([], []))
        if k is not None:
            g[0].append(k)
        if e is not None:
            g[1].append(e)
    if not groups:
        return []
    return [(b, *groups.get(b, ([], []))) for b in bucket_span(min(groups), max(groups), unit)]


def results(pairs, key) -> dict:
    """Known results of rounds tied to a match, grouped by ``key(round)``: {group: {"kills": [...],
    "escaped": [True/False ...], "bp": [...]}} (pairs: [(round, match)])."""
    out = {}
    for r, m in pairs:
        g = out.setdefault(key(r), {"kills": [], "escaped": [], "bp": []})
        k, e = kills(m), escaped(m)
        if k is not None:
            g["kills"].append(k)
        if e is not None:
            g["escaped"].append(e)
        if m.bp > 0:
            g["bp"].append(m.bp)
    return out


def mean(values):
    return sum(values) / len(values) if values else None


# 1.57.130: rounds played since the newest stored match – the page keeps only its newest PAGE_LIMIT, so these are
# lost for good once more than PAGE_LIMIT matches stand between them and the next visit
OPEN_TILE_AT = 10                       # the overview's tile "Stats-Seite" counts them from here …
REMIND_AT = 20                          # … turns yellow and the notification after the session comes from here


def open_rounds(rounds, matches) -> int:
    """1.57.130: how many own rounds started after the newest stored match could still link to it (``LINK_AFTER``)
    – the rounds the stats page has to deliver next. 0 without matches (never set up: nothing to remind of)."""
    if not matches or not rounds:
        return 0
    newest = max(m.t for m in matches)
    return sum(1 for r in rounds if r.t > newest + LINK_AFTER)


def summary(matches) -> dict:
    """Totals for the line above the table."""
    ks = [k for k in (kills(m) for m in matches) if k is not None]
    es = [e for e in (escaped(m) for m in matches) if e is not None]
    bp = [m.bp for m in matches if m.bp > 0]
    return {"killer": len(ks), "kills": mean(ks), "four": ks.count(4),
            "abandons": sum(abandons(m) for m in matches if kills(m) is not None),
            "survivor": len(es), "escaped": mean(es), "bp": sum(bp), "bp_matches": len(bp)}


def end_offset(r, m: Match) -> float:
    """End of the round as the program saw it (banner + length) minus the end of the match on the page
    (start + own time): how late the end of the round was detected."""
    return (r.t + r.seconds) - (m.t + m.seconds)


def rescued_seconds(r, m: Match):
    """Length of a round whose end was never detected, from its banner to the end of the match on the
    page – None if that is shorter than a counted round."""
    seconds = m.t + m.seconds - r.t
    return seconds if seconds >= MIN_ROUND else None


def accuracy(rounds, tied, map_id_of, killer_of=lambda name: name) -> dict:
    """1.57.133: how often the own detection agreed with the stats page over the rounds tied to a match (custom
    games left out on both sides: other layouts, no role read). ``rounds`` as stored (before the join corrects
    them), ``tied`` = {index: Match} (link). -> {"maps"|"roles"|"killers": (right, counted), "no_role": n} –
    a map the catalog does not know, a match without role and a round without own killer are not counted."""
    out = {"maps": [0, 0], "roles": [0, 0], "killers": [0, 0], "no_role": 0}

    def count(key, right):
        out[key][0] += bool(right)
        out[key][1] += 1
    for i, m in tied.items():
        r = rounds[i]
        if m.custom or r.custom:
            continue
        mid = map_id_of(m.map)
        if mid:
            count("maps", mid == r.map_id)
        if m.role and r.role:
            count("roles", r.role == m.role)
        elif m.role:
            out["no_role"] += 1
        if m.role == "killer" and r.role == "killer" and r.killer and m.character:
            count("killers", killer_of(m.character) == killer_of(r.killer))
    return {k: tuple(v) if isinstance(v, list) else v for k, v in out.items()}


HUD_MIN_LOOKS = 20        # looks at the survivor list a round needs before its end counts as a result
HUD_ALIVE = ("healthy", "injured", "escaped")     # the own row's last state of a survivor who got out


def hud_result(role, hud):
    """1.57.146: the round's result from the survivor list's last states (``Round.hud``) – measured against the stats
    page on the user's 13 rounds (survivor 10/10, killer 3/3; the first rule, dead rows = kills, was right 1/3: a
    sacrificed survivor's row ends as "hooked"). Killer: kills = 4 − rows that escaped (1.57.147: rows that did not
    end alive, when every row's end is stored); survivor: escaped when the
    own row ended healthy, injured or escaped (the gates' last looks often miss the "escaped" symbol), not when it
    ended on the hook, on the ground, carried or dead. -> ("killer", kills) / ("survivor", escaped) / None (no
    reading, too few looks, no role). A survivor who left the match alive reads as escaped – the page wins then."""
    if not isinstance(hud, dict) or (hud.get("looks") or 0) < HUD_MIN_LOOKS:
        return None
    if role == "killer":
        rows = hud.get("rows")
        # 1.57.147 (user's round of 03.12.2026 23:55: three dead, the last one's escape not read any more – 4K by
        # the list, 3K on the page): with every row's end known a row that ended alive got out, like the own row
        # of a survivor; with a row unknown the count of escaped rows stays the rule
        if isinstance(rows, list) and len(rows) == 4 and None not in rows:
            return ("killer", sum(1 for s in rows if s not in HUD_ALIVE))
        out = hud.get("escaped")
        return ("killer", 4 - out) if isinstance(out, int) and 0 <= out <= 4 else None
    if role == "survivor" and hud.get("own") is not None:
        return ("survivor", hud["own"] in HUD_ALIVE)
    return None


def hud_check(rounds, tied) -> dict:
    """1.57.134: the round's result read from the survivor list at its end (``hud_result``) against the stats page –
    as killer the kills (abandons count there), as survivor escaped or not.
    -> {"killer": (same, counted), "survivor": (same, counted)}; custom games and rounds without a reading or
    without a result on the page are not counted."""
    out = {"killer": [0, 0], "survivor": [0, 0]}
    for i, m in tied.items():
        r = rounds[i]
        res = hud_result(m.role, getattr(r, "hud", None))
        if res is None or m.custom or r.custom:
            continue
        real = kills(m) if m.role == "killer" else escaped(m)
        if real is not None:
            out[m.role][0] += res[1] == real
            out[m.role][1] += 1
    return {k: tuple(v) for k, v in out.items()}


def detection(matches, linked_ids, since=None) -> tuple:
    """How many official matches the program detected: ([detected], [missed]) of the matches since
    ``since`` (the first round the program stored) that were long enough to be a round."""
    seen, missed = [], []
    for m in matches:
        if (since is not None and m.t < since) or m.seconds < MIN_ROUND:
            continue
        (seen if id(m) in linked_ids else missed).append(m)
    return seen, missed


class FolderWatch:
    """1.38.7: whether the download folder may hold something new – pending() lists the whole folder (12.5 ms for
    20 000 files on Linux, measured; a full Windows Downloads folder unknown) in the window's thread every 20 s.
    Creating, renaming or deleting a file changes the folder's own time; only then, or every FULL_SCAN_S as a
    fallback for file systems whose folder time does not follow, is the folder listed. Pure: ``stat`` injectable."""
    FULL_SCAN_S = 300.0

    def __init__(self, stat=os.stat):
        self._stat = stat
        self._seen = None                  # (folder, st_mtime_ns) of the last full look
        self._full = float("-inf")         # time of the last full look

    def due(self, folder: str, now: float) -> bool:
        try:
            mark = (folder, self._stat(folder).st_mtime_ns)
        except OSError:
            return True                    # gone or locked: pending() says [] itself, as before
        if mark != self._seen or now - self._full >= self.FULL_SCAN_S:
            self._seen, self._full = mark, now
            return True
        return False


class OpenAfterGame:
    """Open the stats page once DBD was closed after rounds were played (pure logic, testable).

    ``update()`` -> True exactly once per DBD session with at least one recorded round, after the
    game window has been gone for ``GONE`` seconds (not while playing: the browser would take the focus)."""
    GONE = 15.0

    def __init__(self):
        self.rounds = 0
        self._seen = False
        self._gone_since = None

    def round_recorded(self):
        self.rounds += 1

    def update(self, t: float, game_running: bool) -> bool:
        if game_running:
            self._seen, self._gone_since = True, None
            return False
        if not self._seen:
            return False
        if self._gone_since is None:
            self._gone_since = t
        if t - self._gone_since < self.GONE:
            return False
        self._seen = False
        if not self.rounds:
            return False
        self.rounds = 0
        return True
