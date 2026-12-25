"""Pure parts of tools/measure_recordings.py: the tables it reads, the sample it picks, how a replayed recording is
judged against the truth table, the result list and its summary. No pictures, no processes, nothing of the detection.

Every number in here is a rule of the *measurement* (how early is "too early", how big is the sample …), never a
threshold of the detection – those are used where they are, in fogscout/ (the replay runs the program's own loop).
"""
from __future__ import annotations

import json
import os
import random
import statistics
import time
from dataclasses import dataclass, field

# ---------------------------------------------------------------- rules of the measurement (not of the detection)
# A round-end signal this long before "banner + own time" is a false alarm. The truth table's own time is whole
# seconds and counts from the banner's decision; the replay decides the banner up to ~2 s after the live program
# did (a recording started by the banner begins after it), and live the end was seen 6–14 s (5 %–95 %) AFTER
# banner + own time. A signal 10 s before it lies 16 s under the live 5 % mark: not explained by any of these.
EARLY_S = 10.0
EARLY_GUESSED_S = 30.0      # … where the true end is only estimated (no banner in the video; table: about ±20 s)
# Live the end was seen at most 19 s (99 %) after banner + own time. A file that goes on longer than this after the
# true end without a signal (and without a cue at its last look) is a missed end; one that stops sooner does not
# show the result screen long enough to tell (the recording stops when the live program saw the end).
LATE_S = 20.0
# The banner follows the start of the file within this time when the file began with the round (at the end of the
# loading screen or at the banner itself); the same span around the place the index gives for a pre-roll.
BANNER_WINDOW_S = 45.0
# No map decided this long after the file's start (after the pre-roll): the replay puts the round's map on display
# the way the live program had it when the recording began – only for recordings the index calls a round.
ASSUME_AFTER_S = 30.0
BAR_INK = 0.01              # share of lit pixels in a side bar during the trial: something is drawn there
# … a pixel counts as lit above this grey and the tenth of a bar next to the picture is left out – chosen as
# ``detector.fills_bars`` looks at a bar, so "drawn on" describes what the detection sees there. It only describes
# the picture (is our overlay in the recording?); nothing is detected with it, and neither follows the other.
BAR_LIT = 8
BAR_MARGIN = 0.1
LENGTHS = (300.0, 720.0)    # short / medium / long recordings (a sample takes some of each)
VERSION = 1                 # of the result lines; another version is never mixed into a result list


def key_of(t) -> str:
    """The key of a recording in every table: its ``t`` exactly as the index wrote it."""
    return repr(float(t))


def when(t) -> str:
    """A recording named by its start time (reports name no files)."""
    return time.strftime("%d.%m.%Y %H:%M:%S", time.localtime(float(t)))


def read_jsonl(path: str) -> list:
    """Every object line of a JSON-lines file – opened for reading only; a broken line is left out."""
    out = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if isinstance(d, dict):
                out.append(d)
    return out


# ---------------------------------------------------------------- the recordings to measure
@dataclass
class Item:
    key: str
    t: float
    file: str                       # name in the recordings folder (never written to a result)
    pre_s: float = 0.0
    farming: bool = False
    by_hand: bool = False           # recorded by hand or taken over later: the file did not begin with a round
    map_id: str = ""                # what the program stored (no independent truth)
    role: str = ""
    rec_seconds: float = 0.0        # end − t of the index
    truth: dict | None = None       # the truth table's line ({"link", "truth": {...}, "others": [...]})
    inventory: dict | None = None   # w, h, fps, codec, seconds

    @property
    def sure(self) -> bool:
        tr = self.true
        return bool(self.truth and self.truth.get("link") == "sure" and tr)

    @property
    def true(self) -> dict:
        return (self.truth or {}).get("truth") or {}

    @property
    def seconds(self) -> float:
        return float((self.inventory or {}).get("seconds") or 0.0)

    @property
    def size(self) -> str:
        inv = self.inventory or {}
        return f"{inv.get('w') or 0}×{inv.get('h') or 0}"


def index_items(path: str) -> list:
    """The recordings of an index file – read line by line through the program's own line parser
    (``recindex._entry``), never through ``recindex.load_index``: that renames an index of the old program name
    inside the folder, and this tool never writes there."""
    from fogscout import recindex
    out = []
    for d in read_jsonl(path):
        try:
            r = recindex._entry(recindex.Recording, d)
        except (ValueError, TypeError, ArithmeticError, RecursionError):
            continue
        if r is None or not r.t:
            continue
        extra = r.extra if isinstance(r.extra, dict) else {}
        out.append(Item(key_of(r.t), float(r.t), r.file, pre_s=float(r.pre_s or 0.0), farming=bool(r.farming),
                        by_hand=bool(extra.get("manual") or extra.get("adopted")), map_id=r.map_id, role=r.role,
                        rec_seconds=max(0.0, float(r.end or 0.0) - float(r.t)) if r.end else 0.0))
    return out


def join_tables(items: list, truth: list, inventory: list) -> list:
    """The index entries with their line of the truth table and of the inventory (same ``t``)."""
    by_truth = {key_of(d["t"]): d for d in truth if isinstance(d.get("t"), (int, float))}
    by_inv = {key_of(d["t"]): d for d in inventory if isinstance(d.get("t"), (int, float))}
    for it in items:
        it.truth, it.inventory = by_truth.get(it.key), by_inv.get(it.key)
    return items


def length_class(seconds: float) -> str:
    return "short" if seconds < LENGTHS[0] else "medium" if seconds < LENGTHS[1] else "long"


def features(it: Item) -> set:
    """What a recording stands for in a sample: its map, its role in a round of its length, its kind of picture
    (size and codec together), a pre-roll, a farming round."""
    inv, tr = it.inventory or {}, it.true
    return {("map", tr.get("map_id") or it.map_id), ("role", tr.get("role") or it.role, length_class(it.seconds)),
            ("picture", inv.get("w"), inv.get("h"), inv.get("codec")), ("pre", it.pre_s > 0),
            ("farming", it.farming)}


def pick_sample(items: list, size: int, seed: int = 0) -> list:
    """``size`` recordings that cover as many maps, roles, picture sizes, codecs and lengths as that many can:
    each pick is the one that adds the most features not covered yet (ties: the shorter one, then the key); once
    nothing new is left, the rest is drawn with ``seed``. The same tables and numbers give the same sample."""
    pool = sorted(items, key=lambda it: it.key)
    feats = {it.key: features(it) for it in pool}
    covered, picked = set(), []
    while pool and len(picked) < size:
        best = max(pool, key=lambda it: (len(feats[it.key] - covered), -it.seconds, it.key))
        if not feats[best.key] - covered:
            break
        picked.append(best)
        covered |= feats[best.key]
        pool.remove(best)
    if len(picked) < size and pool:
        rest = list(pool)
        random.Random(seed).shuffle(rest)
        picked.extend(rest[:size - len(picked)])
    return sorted(picked, key=lambda it: it.t)


# ---------------------------------------------------------------- the video's clock
def frame_at(micros: int, rate: int) -> int:
    """Index of the frame on screen ``micros`` microseconds into a video read at ``rate`` frames a second (frame k
    is shown from k / rate on) – whole numbers, so a look every 0.2 s never slips to the neighbouring frame."""
    return int(micros) * int(rate) // 1_000_000


def plan_threads(total: int, per_decoder: int = 3) -> tuple:
    """(jobs, decoder threads per job) for at most ``total`` threads. A job is one ffmpeg with ``per_decoder``
    decoding threads and one replay; the two take turns (the replay waits for a frame, ffmpeg for the frame to be
    taken), so a job counts as its decoder threads and one more."""
    total, per_decoder = max(1, int(total)), max(1, int(per_decoder))
    jobs = max(1, total // (per_decoder + 1))
    return jobs, max(1, min(per_decoder, total // jobs - 1))


# ---------------------------------------------------------------- judging one replayed recording
def detections(result: dict) -> list:
    return [e for e in result.get("events") or () if e.get("kind") == "detected"]


def anchor(result: dict, it: Item) -> tuple:
    """(video second of the banner's decision or None, where it is expected). The banner the replay itself decided
    near the place the index gives (0 without a pre-roll) is the anchor of the round's clock."""
    expected = float(it.true.get("banner_file_s") if it.true.get("banner_file_s") is not None else it.pre_s)
    for e in detections(result):
        if abs(e["vt"] - expected) <= BANNER_WINDOW_S:
            return float(e["vt"]), expected
    return None, expected


def true_end(result: dict, it: Item) -> tuple:
    """(video second the player's own game ended, basis): ``banner`` = the banner seen in the video + the own time
    of the truth table; ``file_end`` = estimated from the end of the file (the recording stopped when the live
    program saw the end: own time and the index's length give how long before that); None without the own time."""
    own = it.true.get("own_seconds")
    if not it.sure or own is None:
        return None, "none"
    seen, _expected = anchor(result, it)
    if seen is not None:
        return seen + float(own), "banner"
    seconds = float((result.get("video") or {}).get("seconds") or it.seconds)
    if seconds > 0 and it.rec_seconds > 0:
        return seconds - (it.rec_seconds - float(own)), "file_end"
    tabled = it.true.get("own_end_file_s")
    return (float(tabled), "table") if tabled is not None else (None, "none")


def judge_end(result: dict, it: Item, early_s: float = EARLY_S, guessed_s: float = EARLY_GUESSED_S,
              late_s: float = LATE_S) -> dict:
    """The round end of one replayed recording against the truth:

    ``early``    the first end signal came more than ``early_s`` before the true end (a false alarm);
    ``seen``     it came later than that (``delay`` = signal − true end);
    ``pending``  no signal, but the last look of the file showed a cue (the file ended while it was confirmed);
    ``short``    no signal and the file stops less than ``late_s`` after the true end (or before it);
    ``missed``   no signal although the file goes on for more than ``late_s`` after the true end;
    ``unwatched`` the replay never had a map on display (nothing was looked for);
    ``no_truth`` nothing to compare with."""
    end, basis = true_end(result, it)
    seconds = float((result.get("video") or {}).get("seconds") or it.seconds)
    menus = [e for e in result.get("events") or () if e.get("kind") == "menu"]
    out = {"verdict": "no_truth", "basis": basis, "true_end": end, "signal": None, "delay": None, "reason": None,
           "cues": [], "seconds": seconds,
           # the file stopped while the map was paused (a full-width screen or the result's heading was seen)
           "paused_at_end": bool(menus and menus[-1].get("on"))}
    if end is None:
        return out
    ends = [e for e in result.get("events") or () if e.get("kind") == "match_end"]
    limit = early_s if basis == "banner" else guessed_s
    if ends:
        first = ends[0]
        out.update(signal=first["vt"], delay=round(first["vt"] - end, 2), reason=first.get("reason"),
                   end_vt=first.get("end_vt"))
        out["verdict"] = "early" if first["vt"] < end - limit else "seen"
        # the looks that led to it: the cues of the seconds before the signal
        out["cues"] = [c for c in result.get("cues") or () if first["vt"] - 30.0 <= c["vt"] <= first["vt"]][-6:]
        return out
    state = result.get("end_state") or {}
    if not result.get("watched"):
        out["verdict"] = "unwatched"
    elif state.get("candidate"):
        out["verdict"], out["reason"] = "pending", state.get("candidate")
    elif seconds - end > late_s:
        out["verdict"] = "missed"
    else:
        out["verdict"] = "short"
    return out


def judge_banner(result: dict, it: Item) -> dict:
    """The map banner of one replayed recording against the truth (the map, not its layout – the truth knows none):

    ``right`` / ``wrong``   the first decision near the banner's place names the true map / another one;
    ``unread``              a banner-like line with text was looked at there, nothing was decided;
    ``absent``              no such line in the video (the file began after the banner);
    ``no_truth``            the truth names no map.
    ``unsure`` says the decision was a doubtful one; ``switches`` lists later decisions for another map.
    ``in_pre_roll``: the decision fell into the pre-roll joined in front of the round (what stands there is not
    this round's banner by the index); ``then_true``: the video second the true map was decided after a wrong one."""
    want = it.true.get("map_id") if it.sure else None
    seen, expected = anchor(result, it)
    dets = detections(result)
    first = next((e for e in dets if seen is not None and e["vt"] == seen), None)
    out = {"verdict": "no_truth", "true_map": want, "read_map": first["map_id"] if first else None,
           "vt": seen, "unsure": bool(first and first.get("unsure")), "fit": first.get("fit") if first else None,
           "frames": first.get("frames") if first else None, "switches": [],
           "in_pre_roll": bool(first and it.pre_s > 0 and seen < it.pre_s), "then_true": None}
    if first is not None:
        out["switches"] = [{"vt": e["vt"], "map_id": e["map_id"], "unsure": bool(e.get("unsure"))}
                           for e in dets if e["vt"] > seen and e["map_id"] != first["map_id"]]
        if want and first["map_id"] != want:
            out["then_true"] = next((e["vt"] for e in dets if e["vt"] > seen and e["map_id"] == want), None)
    if not want:
        return out
    if first is not None:
        out["verdict"] = "right" if first["map_id"] == want else "wrong"
        return out
    banner = result.get("banner") or {}
    near = [vt for vt in banner.get("named") or () if abs(vt - expected) <= BANNER_WINDOW_S]
    out["verdict"] = "unread" if near else "absent"
    return out


def bars_drawn(result: dict) -> bool | None:
    """Is something drawn in the side bars during the trial (our own overlay recorded with the picture, or another
    program's)? None when the picture has no bars or no look of the trial was taken."""
    bars = result.get("bars") or {}
    if not bars.get("looks"):
        return None
    return max(float(bars.get("left") or 0.0), float(bars.get("right") or 0.0)) >= BAR_INK


# ---------------------------------------------------------------- the result list
def comparable(result: dict) -> dict:
    """A result without what differs from run to run (times it took, when it ran) – two runs of the same recording
    with the same settings must agree in everything else."""
    return {k: v for k, v in result.items() if k not in ("perf", "ran")}


def load_results(path: str) -> dict:
    """{key: result} of a result list – the last complete line of each recording; a torn last line is left out."""
    if not os.path.isfile(path):
        return {}
    return {d["key"]: d for d in read_jsonl(path) if isinstance(d.get("key"), str) and d.get("v") == VERSION}


def append_result(path: str, result: dict) -> None:
    """One finished recording as one line – written whole and flushed to the disk, after a newline when the last
    run was cut inside a line."""
    line = json.dumps(result, ensure_ascii=False, sort_keys=True)
    torn = False
    if os.path.isfile(path) and os.path.getsize(path):
        with open(path, "rb") as fh:
            fh.seek(-1, os.SEEK_END)
            torn = fh.read(1) != b"\n"
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(("\n" if torn else "") + line + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def pending(items: list, done: dict, params: dict, retry: bool = False) -> list:
    """The recordings still to do: not in the result list, measured with other settings, or (``retry``) failed."""
    return [it for it in items if (done.get(it.key) or {}).get("params") != params
            or (retry and done[it.key].get("error"))]


# ---------------------------------------------------------------- summary
@dataclass
class Summary:
    measured: int = 0
    failed: list = field(default_factory=list)            # (when, why)
    ends: dict = field(default_factory=dict)              # group -> {verdict: n}
    delays: dict = field(default_factory=dict)            # group -> [seconds]
    early: list = field(default_factory=list)             # one dict per false alarm
    missed: list = field(default_factory=list)
    banners: dict = field(default_factory=dict)           # size -> {verdict: n}
    wrong: list = field(default_factory=list)
    unsure: int = 0
    switches: list = field(default_factory=list)
    bars: dict = field(default_factory=dict)              # drawn / clean / no bars
    banner_seen: dict = field(default_factory=dict)       # yes / no
    video_s: float = 0.0
    wall_s: float = 0.0
    peak_mb: float = 0.0
    rows: list = field(default_factory=list)              # one dict per measured recording (no file name)
    cpu_s: float = 0.0                                    # CPU seconds of the replays that told them …
    cpu_wall_s: float = 0.0                               # … and how long those took
    cut_short: list = field(default_factory=list)         # when: fewer frames came than the length promises
    retimed: int = 0                                      # replayed at the nominal rate (broken frame times)


def _count(table: dict, group: str, what: str) -> None:
    table.setdefault(group, {})
    table[group][what] = table[group].get(what, 0) + 1


def summarise(items: list, results: dict, early_s: float = EARLY_S, guessed_s: float = EARLY_GUESSED_S,
              late_s: float = LATE_S) -> Summary:
    """The numbers of a result list: round ends and banners by picture size, and apart for the recordings whose
    side bars are drawn on (our overlay recorded with the picture cannot be blacked out as it is live)."""
    s = Summary()
    for it in items:
        r = results.get(it.key)
        if r is None:
            continue
        if r.get("error"):
            s.failed.append((when(it.t), r["error"]))
            continue
        s.measured += 1
        perf = r.get("perf") or {}
        s.video_s += float((r.get("video") or {}).get("seconds") or 0.0)
        s.wall_s += float(perf.get("wall_s") or 0.0)
        s.peak_mb = max(s.peak_mb, float(perf.get("peak_mb") or 0.0))
        if perf.get("cpu_s") is not None and perf.get("decoder_cpu_s") is not None:
            s.cpu_s += float(perf["cpu_s"]) + float(perf["decoder_cpu_s"])
            s.cpu_wall_s += float(perf.get("wall_s") or 0.0)
        video = r.get("video") or {}
        s.retimed += bool(video.get("retime"))
        if video.get("complete") is False or video.get("decoder_exit") not in (0, None):
            s.cut_short.append(when(it.t))
        drawn = bars_drawn(r)
        _count(s.bars, it.size, "ohne Balken" if drawn is None else "bemalt" if drawn else "schwarz")
        seen, _expected = anchor(r, it)
        _count(s.banner_seen, it.size, "ja" if seen is not None else "nein")
        end = judge_end(r, it, early_s, guessed_s, late_s)
        group = it.size + (" · Balken bemalt" if drawn else "")
        if end["verdict"] != "no_truth":
            _count(s.ends, group + f" · Basis {end['basis']}", end["verdict"])
        if end["verdict"] in ("early", "seen") and end["basis"] == "banner" and end["verdict"] == "seen":
            s.delays.setdefault(it.size, []).append(end["delay"])
        if end["verdict"] == "early":
            s.early.append({"when": when(it.t), "size": it.size, "role": it.true.get("role"),
                            "map": it.true.get("map_id"), "signal": end["signal"], "true_end": round(end["true_end"], 1),
                            "delay": end["delay"], "basis": end["basis"], "reason": end["reason"],
                            "bars_drawn": drawn, "cues": end["cues"]})
        if end["verdict"] == "missed":
            s.missed.append({"when": when(it.t), "size": it.size, "true_end": round(end["true_end"], 1),
                             "seconds": round(end["seconds"], 1), "basis": end["basis"], "bars_drawn": drawn,
                             "paused_at_end": end["paused_at_end"]})
        ban = judge_banner(r, it)
        if ban["verdict"] != "no_truth":
            _count(s.banners, it.size + (" · mit Vorlauf" if it.pre_s > 0 else ""), ban["verdict"])
            s.unsure += bool(ban["unsure"])
        if ban["verdict"] == "wrong":
            s.wrong.append({"when": when(it.t), "size": it.size, "true": ban["true_map"], "read": ban["read_map"],
                            "vt": ban["vt"], "fit": ban["fit"], "frames": ban["frames"], "unsure": ban["unsure"],
                            "in_pre_roll": ban["in_pre_roll"], "then_true": ban["then_true"]})
        for sw in ban["switches"]:
            s.switches.append(dict(sw, when=when(it.t), size=it.size, first=ban["read_map"], true=ban["true_map"]))
        s.rows.append({"key": it.key, "when": when(it.t), "size": it.size,
                       "codec": (it.inventory or {}).get("codec") or video.get("codec"), "pre_s": it.pre_s,
                       "role": it.true.get("role") or it.role, "link": (it.truth or {}).get("link"),
                       "banner_at_start": seen is not None, "bars_drawn": drawn,
                       "banner": {k: ban[k] for k in ("verdict", "true_map", "read_map", "vt", "unsure", "fit",
                                                      "frames", "in_pre_roll", "then_true")},
                       "end": {k: end.get(k) for k in ("verdict", "basis", "true_end", "signal", "delay", "reason",
                                                       "end_vt", "seconds", "paused_at_end")}})
    return s


def median(values) -> float | None:
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 2) if values else None


def report(s: Summary, total_video_s: float = 0.0, jobs: int = 1) -> str:
    """The summary as text (German, like the program's diagnosis). ``total_video_s``: all recordings – for the
    estimate of the whole run with ``jobs`` replays side by side."""
    out = [f"Gemessen: {s.measured} Aufnahmen, {s.video_s / 3600:.2f} h Video"
           + (f", {len(s.failed)} nicht messbar" if s.failed else "")]
    if s.wall_s > 0:
        speed = s.video_s / s.wall_s
        out.append(f"Durchsatz je Lauf: {speed:.1f} s Video je Sekunde (mit Erkennung), Speicher-Spitze "
                   f"{s.peak_mb:.0f} MB je Prozess")
        if s.cpu_wall_s > 0:
            out.append(f"Rechenzeit je Lauf: im Mittel {s.cpu_s / s.cpu_wall_s:.1f} Kerne beschäftigt "
                       f"(Decoder und Erkennung zusammen)")
        if total_video_s > 0:
            out.append(f"Schätzung ganzer Lauf: {total_video_s / 3600:.1f} h Video / ({speed:.1f} × {jobs} Läufe) "
                       f"= {total_video_s / speed / jobs / 3600:.1f} h")
    out.append("")
    out.append("Rundenende (Aufnahmen mit sicherer Wahrheit), je Bildgrösse und Basis des wahren Endes:")
    for group in sorted(s.ends):
        out.append(f"  {group}: " + ", ".join(f"{k} {v}" for k, v in sorted(s.ends[group].items())))
    for size in sorted(s.delays):
        d = s.delays[size]
        out.append(f"  Verzögerung {size} (gesehen, Basis banner): Median {median(d)} s, min {min(d)} s, "
                   f"max {max(d)} s, n={len(d)}")
    out.append(f"  Fehlalarme: {len(s.early)}")
    for e in s.early:
        out.append(f"    {e['when']} · {e['size']} · {e['role']} · {e['map']} · Signal bei {e['signal']:.1f} s, wahres "
                   f"Ende {e['true_end']} s ({e['delay']:+.1f} s, Basis {e['basis']}) · {e['reason']}"
                   + (" · Balken bemalt" if e["bars_drawn"] else ""))
    out.append(f"  Verpasst (Datei läuft weiter, kein Signal): {len(s.missed)}")
    for m in s.missed:
        out.append(f"    {m['when']} · {m['size']} · wahres Ende {m['true_end']} s von {m['seconds']} s "
                   f"(Basis {m['basis']})" + (" · Balken bemalt" if m["bars_drawn"] else "")
                   + (" · am Dateiende pausiert (Ergebnis-Überschrift oder volle Breite gesehen)"
                      if m["paused_at_end"] else ""))
    out.append("")
    out.append("Banner (Aufnahmen mit wahrer Map), je Bildgrösse; Aufnahmen mit Vorlauf getrennt:")
    for size in sorted(s.banners):
        out.append(f"  {size}: " + ", ".join(f"{k} {v}" for k, v in sorted(s.banners[size].items())))
    out.append(f"  davon als unsicher entschieden: {s.unsure}")
    out.append(f"  Falsche Map: {len(s.wrong)} (davon im Vorlauf entschieden: "
               f"{sum(1 for w in s.wrong if w['in_pre_roll'])})")
    for w in s.wrong:
        out.append(f"    {w['when']} · {w['size']} · wahr {w['true']} · gelesen {w['read']} bei {w['vt']:.1f} s "
                   f"(Passung {w['fit']}, {w['frames']} Bilder{', unsicher' if w['unsure'] else ''})"
                   + (" · im Vorlauf" if w["in_pre_roll"] else "")
                   + (f" · wahre Map danach bei {w['then_true']:.1f} s" if w["then_true"] is not None else ""))
    out.append(f"  Später auf eine andere Map umgeschaltet: {len(s.switches)}")
    for w in s.switches:
        out.append(f"    {w['when']} · {w['size']} · {w['first']} → {w['map_id']} bei {w['vt']:.1f} s (wahr {w['true']})")
    out.append("")
    out.append("Bestandsaufnahme aus dem Bild:")
    for size in sorted(s.banner_seen):
        out.append(f"  {size}: Banner am Anfang entschieden: "
                   + ", ".join(f"{k} {v}" for k, v in sorted(s.banner_seen[size].items()))
                   + " · Seitenbalken im Match: "
                   + ", ".join(f"{k} {v}" for k, v in sorted(s.bars.get(size, {}).items())))
    out.append(f"  mit der Nenn-Bildrate abgespielt (Bildzeiten der Datei unbrauchbar): {s.retimed}")
    out.append(f"  Video kürzer als sein Dateikopf sagt oder Decoder-Fehler: {len(s.cut_short)}"
               + (": " + ", ".join(s.cut_short) if s.cut_short else ""))
    for name, why in s.failed:
        out.append(f"  nicht messbar: {name} – {why}")
    return "\n".join(out)
