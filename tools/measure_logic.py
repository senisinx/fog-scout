"""Pure parts of tools/measure_recordings.py: the tables it reads, the sample it picks, how a replayed recording is
judged against the truth table, the result list and its summary, the table of the game pictures. No pictures, no
processes, nothing of the detection.

Every number in here is a rule of the *measurement* (how early is "too early", how big is the sample …), never a
threshold of the detection – those are used where they are, in fogscout/ (the replay runs the program's own loop).
"""
from __future__ import annotations

import json
import os
import random
import re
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
# A pre-roll joined in front of a round is not that round's picture: where it was looked at, it ended with the banner
# of the round BEFORE and the round itself followed a few seconds after its own banner. Only what is decided in the
# round's part counts as the round's banner. Replayed at the nominal frame rate the pre-roll is a little shorter than
# the index says: in five recordings its last banner was decided 0.2–0.7 s before the index's place, and in four of
# them the round's own 0.6–1.0 s after that one (0.1–0.4 s after the place – a quicker one would fall before it). So
# the round's part begins at the index's place or, in the second before it, with the first decision for another map
# than the one decided before.
PRE_ROLL_CUT_S = 1.0
# The game picture of a recording is read from a few frames of its middle (the trial: neither banner nor result
# screen). Of their black bars the smallest count – the rule the worker has for its own bars above and below: a
# dark scene at the edge or a loading screen looks like bar in one look, never in all.
PICTURE_LOOKS = 5
PICTURE_SPAN = (0.35, 0.65)
# … and it is named in steps of this many pixels: compression puts the edge of a bar a few pixels off from file to
# file, and a size per pixel would be no size.
PICTURE_STEP = 16
PICTURE_VERSION = 1         # of the lines of the picture table
# A look that raised is dropped by the program (the round goes on). One this long before the true end or after it
# may have been the look that would have shown the end: the verdict on that round's end says so.
FAILED_NEAR_END_S = 30.0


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
            except (ValueError, RecursionError):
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


# ---------------------------------------------------------------- looks that raised
PLACE_RE = re.compile(r'File "([^"]+)", line (\d+), in (\S+)')


def failure(text: str) -> dict:
    """Kind and place of an exception from its traceback: the last line (type and message, cut) and the innermost
    frame as file name, line and function – no folder, nothing of a picture."""
    lines = [line.strip() for line in str(text or "").splitlines() if line.strip()]
    places = PLACE_RE.findall(str(text or ""))
    at = None
    if places:
        path, line, name = places[-1]
        at = f"{path.replace(chr(92), '/').rsplit('/', 1)[-1]}:{line} {name}"
    return {"error": lines[-1][:300] if lines else "", "at": at}


def failed_looks(result: dict) -> tuple:
    """(looks that raised [{vt, look, error, at}], how many, all of them known?). A result line written before
    they were counted has no ``tick_errors``: there only the one the worker told the UI is known – the first of
    each kind, as a "warn" event "<look>: <last line>" – and the number is a lower bound."""
    if "tick_errors" in result:
        errors = list(result.get("tick_errors") or ())
        return errors, max(int(result.get("tick_error_count") or 0), len(errors)), True
    errors = []
    for e in result.get("events") or ():
        look, colon, last = str(e.get("text") or "").partition(": ")
        if e.get("kind") == "warn" and colon and last and not set(look) & set("(,"):   # the other warnings: sentences
            errors.append({"vt": e["vt"], "look": look, "error": last[:300], "at": None})
    return errors, len(errors), False


def failure_kind(e: dict) -> str:
    """A failed look in a few words: which look, the exception's type, the place."""
    return " · ".join(x for x in (e.get("look"), str(e.get("error") or "").split(":", 1)[0], e.get("at")) if x)


# ---------------------------------------------------------------- judging one replayed recording
def detections(result: dict) -> list:
    return [e for e in result.get("events") or () if e.get("kind") == "detected"]


def split_decisions(result: dict, it: Item) -> tuple:
    """(decisions inside the pre-roll, decisions of the round's part). Without a pre-roll everything is the
    round's. With one, the round's part begins at the place the index gives (``pre_s``) or, up to
    ``PRE_ROLL_CUT_S`` before it, with the first decision for another map than the one decided before it (the cut
    lies a little before the index's place); a decision from the place on is always the round's – a wrong map
    there stays a wrong map."""
    dets = detections(result)
    if it.pre_s <= 0:
        return [], dets
    for i, e in enumerate(dets):
        changed = i > 0 and e["map_id"] != dets[i - 1]["map_id"]
        if e["vt"] >= it.pre_s or (changed and e["vt"] >= it.pre_s - PRE_ROLL_CUT_S):
            return dets[:i], dets[i:]
    return dets, []


def expected_banner(it: Item) -> float:
    """Video second the round's banner is expected at: where the truth table or the index puts it (0 without a
    pre-roll)."""
    return float(it.true.get("banner_file_s") if it.true.get("banner_file_s") is not None else it.pre_s)


def anchor(result: dict, it: Item) -> tuple:
    """(video second of the banner's decision or None, where it is expected). The banner of the round the replay
    itself decided near the place the index gives (0 without a pre-roll) is the anchor of the round's clock –
    never a decision inside a pre-roll (the banner of another round)."""
    expected = expected_banner(it)
    for e in split_decisions(result, it)[1]:
        if abs(e["vt"] - expected) <= BANNER_WINDOW_S:
            return float(e["vt"]), expected
    return None, expected


def true_end(result: dict, it: Item) -> tuple:
    """(video second the player's own game ended, basis): ``banner`` = the round's banner seen in the video + the
    own time of the truth table; ``pre_roll`` = no banner decided in the round's part, counted from the one decided
    at the end of its pre-roll (another round's, but the cut follows it within a second – as it was counted before
    pre-rolls were told apart); ``file_end`` = estimated from the end of the file (the recording stopped when the
    live program saw the end: own time and the index's length give how long before that); None without the own
    time."""
    own = it.true.get("own_seconds")
    if not it.sure or own is None:
        return None, "none"
    seen, expected = anchor(result, it)
    if seen is not None:
        return seen + float(own), "banner"
    before = [e for e in split_decisions(result, it)[0] if abs(e["vt"] - expected) <= BANNER_WINDOW_S]
    if before:
        return float(before[0]["vt"]) + float(own), "pre_roll"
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
           "paused_at_end": bool(menus and menus[-1].get("on")),
           # video seconds of looks that raised near the end (``FAILED_NEAR_END_S`` before the true end or later)
           "failed_near_end": []}
    if end is None:
        return out
    out["failed_near_end"] = [e["vt"] for e in failed_looks(result)[0] if e["vt"] >= end - FAILED_NEAR_END_S]
    ends = [e for e in result.get("events") or () if e.get("kind") == "match_end"]
    limit = early_s if basis in ("banner", "pre_roll") else guessed_s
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

    ``right`` / ``wrong``   the first decision of the round's part near the banner's place names the true map /
                            another one;
    ``unread``              a banner-like line with text was looked at there, nothing was decided;
    ``absent``              no such line in the video (the file began after the banner);
    ``no_truth``            the truth names no map.
    ``unsure`` says the decision was a doubtful one; ``switches`` lists later decisions for another map;
    ``then_true``: the video second the true map was decided after a wrong one.
    ``pre_roll``: what was decided inside a pre-roll joined in front of the round – the banner of another round,
    no verdict about this one (``split_decisions``)."""
    want = it.true.get("map_id") if it.sure else None
    seen, expected = anchor(result, it)
    before, own = split_decisions(result, it)
    first = next((e for e in own if seen is not None and e["vt"] == seen), None)
    banner = result.get("banner") or {}
    near = [vt for vt in banner.get("named") or () if abs(vt - expected) <= BANNER_WINDOW_S and vt >= it.pre_s]
    out = {"verdict": "no_truth", "true_map": want, "read_map": first["map_id"] if first else None,
           "vt": seen, "unsure": bool(first and first.get("unsure")), "fit": first.get("fit") if first else None,
           "frames": first.get("frames") if first else None, "switches": [], "then_true": None,
           "named_looks": len(near),
           "pre_roll": [{"vt": e["vt"], "map_id": e["map_id"], "unsure": bool(e.get("unsure")), "fit": e.get("fit"),
                         "frames": e.get("frames")} for e in before]}
    if first is not None:
        out["switches"] = [{"vt": e["vt"], "map_id": e["map_id"], "unsure": bool(e.get("unsure"))}
                           for e in own if e["vt"] > seen and e["map_id"] != first["map_id"]]
        if want and first["map_id"] != want:
            out["then_true"] = next((e["vt"] for e in own if e["vt"] > seen and e["map_id"] == want), None)
    if not want:
        return out
    if first is not None:
        out["verdict"] = "right" if first["map_id"] == want else "wrong"
        return out
    out["verdict"] = "unread" if near else "absent"
    return out


def bars_drawn(result: dict) -> bool | None:
    """Is something drawn in the side bars during the trial (our own overlay recorded with the picture, or another
    program's)? None when the picture has no bars or no look of the trial was taken."""
    bars = result.get("bars") or {}
    if not bars.get("looks"):
        return None
    return max(float(bars.get("left") or 0.0), float(bars.get("right") or 0.0)) >= BAR_INK


# ---------------------------------------------------------------- the game picture inside the file's picture
def picture_times(seconds: float, looks: int = PICTURE_LOOKS, span: tuple = PICTURE_SPAN, start: float = 0.0) -> list:
    """The video seconds a recording's game picture is read at: ``looks`` spread evenly over the middle of the
    round's part (from ``start`` on: a pre-roll in front is not the round)."""
    start = min(max(0.0, float(start)), max(0.0, seconds))
    length = seconds - start
    if length <= 0 or looks <= 0:
        return []
    lo, hi = span
    if looks == 1:
        return [round(start + length * (lo + hi) / 2, 2)]
    return [round(start + length * (lo + (hi - lo) * i / (looks - 1)), 2) for i in range(looks)]


def picture_seen(looks: list, viewport_w: float, height: int) -> dict | None:
    """The game picture the looks show. Each look carries the black bars the program's own measure found inside
    the 16:9 picture it reckons with: ``rows`` (above, below) and ``columns`` (left, right). Per side the smallest
    of the looks counts (what is bar in every look); ``w``/``h`` is what is left of the 16:9 picture. None without
    a look."""
    looks = [k for k in looks if k.get("rows") is not None and k.get("columns") is not None]
    if not looks:
        return None
    top, bottom = (int(min(k["rows"][i] for k in looks)) for i in (0, 1))
    left, right = (int(min(k["columns"][i] for k in looks)) for i in (0, 1))
    return {"rows": [top, bottom], "columns": [left, right], "w": int(viewport_w) - left - right,
            "h": int(height) - top - bottom}


def picture_name(w: float, h: float) -> str:
    """A picture size as a name, in steps of ``PICTURE_STEP`` pixels."""
    step = PICTURE_STEP
    return f"{int(round(w / step)) * step}×{int(round(h / step)) * step}"


def picture_names(row: dict) -> tuple:
    """(the game picture seen, the one the program reckons with) of a line of the picture table, as names. The
    first from the line's looks (``picture_seen``), the second from the program's own numbers: its 16:9 picture,
    less the bars above and below where it takes the window for letterboxed. (None, None) for a line without
    looks."""
    prog = row.get("program") or {}
    if not prog.get("viewport") or not row.get("file"):
        return None, None
    seen = picture_seen(row.get("looks") or (), prog["viewport"][1], row["file"][1])
    if seen is None:
        return None, None
    bars = sum(prog.get("vbars") or (0, 0)) if prog.get("letterboxed") else 0
    return picture_name(seen["w"], seen["h"]), picture_name(prog["viewport"][1], row["file"][1] - bars)


def picture_group(size: str, row: dict | None) -> str:
    """The group a recording is counted in with a picture table: the size of its file and whether the game picture
    inside it is the one the program reckons with – or a smaller one (a game window that did not fill the recorded
    canvas: live the program saw the window, the replay sees the canvas)."""
    seen, prog = picture_names(row or {})
    if seen is None:
        return size + " · Spielbild ungelesen"
    return f"{size} · Spielbild {prog}" if seen == prog else f"{size} · Spielbild kleiner als {prog}"


def picture_sizes(rows) -> dict:
    """{file size and game picture: recordings} of lines of a picture table – every size by itself (lines that
    could not be read: one entry of their own)."""
    out = {}
    for row in rows:
        size = "×".join(str(n) for n in row.get("file") or ())
        seen, prog = picture_names(row)
        if seen is None:
            name = (size + " · " if size else "") + "Spielbild ungelesen"
        else:
            name = f"{size} · Spielbild {seen}" + (f" (das Programm rechnet mit {prog})" if seen != prog else "")
        out[name] = out.get(name, 0) + 1
    return out


def load_pictures(path: str) -> dict:
    """{key: line} of a picture table – the last complete line of each recording."""
    if not os.path.isfile(path):
        return {}
    return {d["key"]: d for d in read_jsonl(path)
            if isinstance(d.get("key"), str) and d.get("v") == PICTURE_VERSION}


# ---------------------------------------------------------------- the result list
def comparable(result: dict) -> dict:
    """A result without what differs from run to run (times it took, when it ran) – two runs of the same recording
    with the same settings must agree in everything else. A line written before the looks that raised were counted
    has no ``tick_errors``: that is the same as none counted, not a difference."""
    out = {k: v for k, v in result.items() if k not in ("perf", "ran")}
    for k in ("tick_errors", "tick_error_count"):
        if not out.get(k):
            out.pop(k, None)
    return out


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
    pre_roll: list = field(default_factory=list)          # decided inside a pre-roll: another round's banner
    unread: list = field(default_factory=list)
    waiting: list = field(default_factory=list)           # "pending": the file ended on a cue
    pictures: dict = field(default_factory=dict)          # picture size -> recordings measured (picture table)
    raised: dict = field(default_factory=dict)            # group -> {"Aufnahmen": n, "Blicke": n}: looks that raised
    failures: list = field(default_factory=list)          # one dict per recording with such a look
    first_only: int = 0                                   # … of them from lines that hold only the first of a kind
    near_end: list = field(default_factory=list)          # verdicts on a round end with such a look near the end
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
              late_s: float = LATE_S, pictures: dict | None = None) -> Summary:
    """The numbers of a result list: round ends and banners by picture size, and apart for the recordings whose
    side bars are drawn on (our overlay recorded with the picture cannot be blacked out as it is live).
    ``pictures``: the picture table – the groups are then the game pictures, not only the sizes of the files."""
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
        size = it.size if pictures is None else picture_group(it.size, pictures.get(it.key))
        if pictures is not None:
            line = pictures.get(it.key) or {}
            for name in picture_sizes([line if line.get("file") else {"file": it.size.split("×")}]):
                s.pictures[name] = s.pictures.get(name, 0) + 1
        _count(s.bars, size, "ohne Balken" if drawn is None else "bemalt" if drawn else "schwarz")
        seen, _expected = anchor(r, it)
        _count(s.banner_seen, size, "ja" if seen is not None else "nein")
        end = judge_end(r, it, early_s, guessed_s, late_s)
        errors, error_count, all_known = failed_looks(r)
        if error_count:
            s.raised.setdefault(size, {"Aufnahmen": 0, "Blicke": 0})
            s.raised[size]["Aufnahmen"] += 1
            s.raised[size]["Blicke"] += error_count
            s.first_only += not all_known
            kinds = {}
            for e in errors:
                kinds[failure_kind(e)] = kinds.get(failure_kind(e), 0) + 1
            s.failures.append({"when": when(it.t), "size": size, "looks": error_count, "all_known": all_known,
                               "at": [e["vt"] for e in errors], "kinds": kinds})
        if end["failed_near_end"] and end["verdict"] != "no_truth":
            s.near_end.append({"when": when(it.t), "size": size, "verdict": end["verdict"],
                               "true_end": round(end["true_end"], 1), "at": end["failed_near_end"]})
        group = size + (" · Balken bemalt" if drawn else "")
        if end["verdict"] != "no_truth":
            _count(s.ends, group + f" · Basis {end['basis']}", end["verdict"])
        if end["verdict"] == "seen" and end["basis"] == "banner":
            s.delays.setdefault(size, []).append(end["delay"])
        if end["verdict"] == "early":
            s.early.append({"when": when(it.t), "size": size, "role": it.true.get("role"),
                            "map": it.true.get("map_id"), "signal": end["signal"], "true_end": round(end["true_end"], 1),
                            "delay": end["delay"], "basis": end["basis"], "reason": end["reason"],
                            "bars_drawn": drawn, "cues": end["cues"], "failed": bool(end["failed_near_end"])})
        if end["verdict"] == "missed":
            s.missed.append({"when": when(it.t), "size": size, "true_end": round(end["true_end"], 1),
                             "seconds": round(end["seconds"], 1), "basis": end["basis"], "bars_drawn": drawn,
                             "paused_at_end": end["paused_at_end"], "failed": bool(end["failed_near_end"])})
        if end["verdict"] == "pending":
            s.waiting.append({"when": when(it.t), "size": size, "true_end": round(end["true_end"], 1),
                              "seconds": round(end["seconds"], 1), "basis": end["basis"], "reason": end["reason"],
                              "bars_drawn": drawn, "paused_at_end": end["paused_at_end"],
                              "failed": bool(end["failed_near_end"])})
        ban = judge_banner(r, it)
        if ban["verdict"] != "no_truth":
            _count(s.banners, size + (" · mit Vorlauf" if it.pre_s > 0 else ""), ban["verdict"])
            s.unsure += bool(ban["unsure"])
        if ban["verdict"] == "wrong":
            s.wrong.append({"when": when(it.t), "size": size, "true": ban["true_map"], "read": ban["read_map"],
                            "vt": ban["vt"], "fit": ban["fit"], "frames": ban["frames"], "unsure": ban["unsure"],
                            "then_true": ban["then_true"]})
        if ban["verdict"] == "unread":
            s.unread.append({"when": when(it.t), "size": size, "true": ban["true_map"],
                             "named_looks": ban["named_looks"], "pre_roll": bool(ban["pre_roll"])})
        for e in ban["pre_roll"]:
            s.pre_roll.append(dict(e, when=when(it.t), size=size, true=ban["true_map"]))
        for sw in ban["switches"]:
            s.switches.append(dict(sw, when=when(it.t), size=size, first=ban["read_map"], true=ban["true_map"]))
        s.rows.append({"key": it.key, "when": when(it.t), "size": it.size, "group": size,
                       "codec": (it.inventory or {}).get("codec") or video.get("codec"), "pre_s": it.pre_s,
                       "role": it.true.get("role") or it.role, "link": (it.truth or {}).get("link"),
                       "banner_at_start": seen is not None, "bars_drawn": drawn,
                       "picture": None if pictures is None else picture_names(pictures.get(it.key) or {})[0],
                       "tick_error_count": error_count, "tick_errors_all_known": all_known,
                       "banner": {k: ban[k] for k in ("verdict", "true_map", "read_map", "vt", "unsure", "fit",
                                                      "frames", "then_true", "named_looks", "pre_roll")},
                       "end": {k: end.get(k) for k in ("verdict", "basis", "true_end", "signal", "delay", "reason",
                                                       "end_vt", "seconds", "paused_at_end", "failed_near_end")}})
    return s


def median(values) -> float | None:
    values = [v for v in values if v is not None]
    return round(statistics.median(values), 2) if values else None


def report(s: Summary, total_video_s: float = 0.0, jobs: int = 1) -> str:
    """The summary as text (German, like the program's diagnosis). ``total_video_s``: all recordings – for the
    estimate of the whole run with ``jobs`` replays side by side."""
    out = ["Grenze 1: Im Video fehlt der Mauszeiger – die Menü-Pause über den Zeiger und sein Hinweis auf das "
           "Rundenende wirken hier nicht.",
           "Grenze 2: Eigene Fenster, die mit aufgenommen sind, lassen sich nicht schwärzen wie live "
           "(Gruppen „Balken bemalt“).",
           "",
           f"Gemessen: {s.measured} Aufnahmen, {s.video_s / 3600:.2f} h Video"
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
    lost = " · Blick mit Ausnahme kurz vor oder nach dem wahren Ende"
    out.append(f"  Fehlalarme: {len(s.early)}")
    for e in s.early:
        out.append(f"    {e['when']} · {e['size']} · {e['role']} · {e['map']} · Signal bei {e['signal']:.1f} s, wahres "
                   f"Ende {e['true_end']} s ({e['delay']:+.1f} s, Basis {e['basis']}) · {e['reason']}"
                   + (" · Balken bemalt" if e["bars_drawn"] else "") + (lost if e["failed"] else ""))
    pause = " · am Dateiende pausiert (Ergebnis-Überschrift oder volle Breite gesehen)"
    out.append(f"  Verpasst (Datei läuft weiter, kein Signal): {len(s.missed)}")
    for m in s.missed:
        out.append(f"    {m['when']} · {m['size']} · wahres Ende {m['true_end']} s von {m['seconds']} s "
                   f"(Basis {m['basis']})" + (" · Balken bemalt" if m["bars_drawn"] else "")
                   + (pause if m["paused_at_end"] else "") + (lost if m["failed"] else ""))
    out.append(f"  Offen (die Datei endet, während ein Hinweis bestätigt wird): {len(s.waiting)}")
    for m in s.waiting:
        out.append(f"    {m['when']} · {m['size']} · wahres Ende {m['true_end']} s von {m['seconds']} s "
                   f"(Basis {m['basis']}) · Hinweis {m['reason']}" + (" · Balken bemalt" if m["bars_drawn"] else "")
                   + (pause if m["paused_at_end"] else "") + (lost if m["failed"] else ""))
    out.append(f"  Urteile, bei denen in den {FAILED_NEAR_END_S:.0f} s vor dem wahren Ende oder danach ein Blick "
               f"ausfiel (Ausnahme): {len(s.near_end)}"
               + (f" – unvollständig: bei {s.first_only} Aufnahmen ist nur der erste ausgefallene Blick bekannt"
                  if s.first_only else ""))
    for m in s.near_end:
        out.append(f"    {m['when']} · {m['size']} · Urteil {m['verdict']} · wahres Ende {m['true_end']} s · Blick "
                   f"ausgefallen bei " + ", ".join(f"{vt:.1f} s" for vt in m["at"][:8])
                   + (" …" if len(m["at"]) > 8 else ""))
    out.append("")
    out.append("Blicke mit Ausnahme (der Blick fällt aus, die Aufnahme läuft weiter), je Bildgrösse:")
    for size in sorted(s.raised):
        out.append(f"  {size}: {s.raised[size]['Aufnahmen']} Aufnahmen, {s.raised[size]['Blicke']} Blicke")
    out.append(f"  Aufnahmen mit einem solchen Blick: {len(s.failures)}"
               + (f" – bei {s.first_only} davon (Ergebniszeilen von vor dieser Zählung) ist nur der erste Blick je "
                  f"Art bekannt, die Zahl der Blicke also eine untere Grenze" if s.first_only else ""))
    for m in s.failures:
        out.append(f"    {m['when']} · {m['size']} · {m['looks']} Blicke" + ("" if m["all_known"] else " (mindestens)")
                   + " · bei " + ", ".join(f"{vt:.1f} s" for vt in m["at"][:8]) + (" …" if len(m["at"]) > 8 else "")
                   + " · " + "; ".join(f"{k} ×{n}" for k, n in sorted(m["kinds"].items())))
    out.append("")
    out.append("Banner (Aufnahmen mit wahrer Map), je Bildgrösse; Aufnahmen mit Vorlauf getrennt – bei ihnen zählt "
               "nur, was im Teil der Runde entschieden wird:")
    for size in sorted(s.banners):
        out.append(f"  {size}: " + ", ".join(f"{k} {v}" for k, v in sorted(s.banners[size].items())))
    out.append(f"  davon als unsicher entschieden: {s.unsure}")
    out.append(f"  Falsche Map: {len(s.wrong)}")
    for w in s.wrong:
        out.append(f"    {w['when']} · {w['size']} · wahr {w['true']} · gelesen {w['read']} bei {w['vt']:.1f} s "
                   f"(Passung {w['fit']}, {w['frames']} Bilder{', unsicher' if w['unsure'] else ''})"
                   + (f" · wahre Map danach bei {w['then_true']:.1f} s" if w["then_true"] is not None else ""))
    out.append(f"  Nicht gelesen (Linie mit Text am Platz des Banners, nichts entschieden): {len(s.unread)}")
    for w in s.unread:
        out.append(f"    {w['when']} · {w['size']} · wahr {w['true']} · {w['named_looks']} Blicke mit Text"
                   + (" · nach einem Vorlauf" if w["pre_roll"] else ""))
    out.append(f"  Im Vorlauf entschieden (Banner einer anderen Runde, kein Urteil über diese): {len(s.pre_roll)}")
    for w in s.pre_roll:
        out.append(f"    {w['when']} · {w['size']} · gelesen {w['map_id']} bei {w['vt']:.1f} s "
                   f"(Passung {w['fit']}, {w['frames']} Bilder{', unsicher' if w['unsure'] else ''}) · wahre Map "
                   f"dieser Aufnahme {w['true']}" + (" – dieselbe" if w["map_id"] == w["true"] else ""))
    out.append(f"  Später auf eine andere Map umgeschaltet: {len(s.switches)}")
    for w in s.switches:
        out.append(f"    {w['when']} · {w['size']} · {w['first']} → {w['map_id']} bei {w['vt']:.1f} s (wahr {w['true']})")
    out.append("")
    if s.pictures:
        out.append("Spielbild in der Datei (aus der Tabelle des Spielbilds), gemessene Aufnahmen je Grösse – die "
                   "Gruppen oben trennen nur „wie das Programm rechnet“ von „kleiner“:")
        for size in sorted(s.pictures):
            out.append(f"  {size}: {s.pictures[size]}")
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
