"""Fog Scout's own recording files, without OBS (1.38.34+, project review ARCH-3: split from obsrec.py, whose
Recorder thread talks to OBS): file names, the recordings index (``Recording``, ``load_index``/``save_index``,
``INDEX``), the clips list (``Clip``, ``load_clips``/``save_clips``, ``list_clips``, ``adopt_clip``), pruning
(``prune``/``prune_rank``/``prune_farming`` – deleting only through ``fsops.delete_inside``), filters
(``select_recordings``/``select_clips``), ``settle_parts`` and ``space``. Writes stay with the Recorder thread
(the one writer of both indices). obsrec re-exports every name.
"""
from __future__ import annotations

import json
import logging
import math
import os
import re
import shutil
import statistics
import struct
import time
from dataclasses import MISSING, asdict, dataclass, field

from . import fsops, history
from .fsops import rel_path
from .inputs import INPUTS_SUFFIX

EVENTS_SUFFIX = ".events.json"     # = moments.EVENTS_SUFFIX (1.57.135; moments imports sequence, which needs this module)
from .i18n import _

log = logging.getLogger("fogscout")


def _failed(what: str, failed: list):
    """1.57.58: deletes that did not happen go to the log – once per pass, with how many and the first reason (on the
    user's exFAT drive every one failed for weeks and nothing said so)."""
    if failed:
        name, err = failed[0]
        log.warning("%s: %d Datei(en) nicht gelöscht, z. B. %s – %s", what, len(failed), name, err)

INDEX = "fogscout-recordings.jsonl"
OLD_INDEX = "dbdmapscout-recordings.jsonl"     # 1.9: the name until 1.8.91 – taken over when first read
RESERVE = 10 * 1024 ** 3        # free space kept on the drive: older recordings go before it is used up
SHORT_ROUND_S = 300             # 1.4.2: rounds shorter than this go first when room is needed
NAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
CLIPS_DIR = "Clips"              # 1.5.3: clips (editor, F8 instant clips) beside the recordings


def file_name(t: float, label: str, who: str, ext: str, suffix: str = "") -> str:
    """'2026-10-17 21-40 Coal Tower – Nurse.mkv' – no characters Windows forbids."""
    stamp = time.strftime("%Y-%m-%d %H-%M", time.localtime(t))
    parts = [stamp, NAME_CHARS.sub("", label or "Map").strip() or "Map"]
    name = " ".join(parts) + (f" – {NAME_CHARS.sub('', who).strip()}" if who else "") + suffix
    return name[:150] + ext


# ------------------------------------------------------------------ index
@dataclass
class Recording:
    t: float                     # banner time = the round's key (rounds.jsonl)
    file: str                    # file name in the folder
    pre: str = ""                # pre-roll from the replay buffer ("" = none)
    map_id: str = ""
    label: str = ""
    role: str = ""
    killer: str = ""
    end: float = 0.0
    size: int = 0
    keep: bool = False           # never deleted by the limit
    extra: dict = field(default_factory=dict)
    marks: list = field(default_factory=list)   # 1.4.2: F8 moments, seconds from the start of the file
    farming: bool = False        # 1.4.2: a farming round (cross-play off) – goes first when room is needed
    pre_s: float = 0.0           # 1.4.2: seconds of pre-roll at the start of the file (0 = none or separate)
    yt: str = ""                 # 1.10: the YouTube video id once uploaded (ytupload)
    inputs: str = ""             # 1.39.1: companion file with the round's input changes ("<file>.inputs.json")
    events: str = ""             # 1.57.135: companion file with what the game showed ("<file>.events.json")


def adopt_old_file(folder: str, old: str, new: str) -> bool:
    """1.9: a file the program wrote under its old name is renamed once (True); nothing when the new one exists."""
    o, n = os.path.join(folder, old), os.path.join(folder, new)
    try:
        if os.path.isfile(o) and not os.path.exists(n):
            os.replace(o, n)
            return True
    except OSError:
        pass
    return False


def _finite_num(x) -> bool:
    """CR-009: an int/float a float holds and that is finite (10**400 raised OverflowError in float())."""
    try:
        f = float(x)
    except OverflowError:
        return False
    return math.isfinite(f) and abs(f) <= 1e15


def _kind_value(kind, v):
    """1.38.57 (security review): one field of an index line as the kind its default has – None when it cannot be."""
    if isinstance(kind, bool):
        return v if isinstance(v, bool) else None
    if isinstance(kind, (int, float)):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return None
        try:                                          # CR-009: 10**400 is an int no float holds
            f = float(v)
        except OverflowError:
            return None
        if not math.isfinite(f) or abs(f) > 1e15:
            return None
        return type(kind)(v)
    if isinstance(kind, str):
        return v if isinstance(v, str) else None
    if isinstance(kind, dict):
        return v if isinstance(v, dict) else None
    if isinstance(kind, list):
        if not isinstance(v, list):
            return None
        return [float(x) for x in v if isinstance(x, (int, float)) and not isinstance(x, bool)
                and _finite_num(x)]
    return v


def _entry(cls, d):
    """1.38.57 (security review): one line of an index → ``cls`` (Recording / Clip) with every field of its kind
    (a field of another kind falls back to its default); None when ``file`` is not a non-empty text – the index is
    user-writable, and one malformed line broke filing, pruning and space() for every entry."""
    if not isinstance(d, dict) or not isinstance(d.get("file"), str) or not d["file"].strip():
        return None
    kw = {}
    for k, f in cls.__dataclass_fields__.items():
        if k not in d:
            continue
        if f.default_factory is not MISSING:
            kind = f.default_factory()
        else:
            kind = {"t": 0.0, "file": ""}.get(k) if f.default is MISSING else f.default   # Recording.t/file
        v = _kind_value(kind, d[k]) if k != "tracks" or type(d[k]) is int else None    # a mask: 3.8 is not 3
        if v is not None:
            kw[k] = v
        elif f.default is MISSING and f.default_factory is MISSING:
            kw[k] = kind                     # a required field of another kind: its zero (t = 0.0)
    for k in ("t", "end", "source"):         # red-team RS-001: times the pages show as dates (1e300 raised there)
        if k in kw and not history.plausible(kw[k]):
            kw[k] = 0.0
    return cls(**kw)


def deletable(name: str, companion: bool = False) -> bool:
    """1.38.57 (security review): may pruning delete the index's ``name``? Only a recording file (VIDEO_EXTS), never
    one of the index files – the index is user-writable, an entry {"file": "fogscout-recordings.jsonl"} would
    otherwise delete the index itself. ``companion`` (1.39.1): the input file next to a recording – only names with
    INPUTS_SUFFIX; 1.57.135: or the game's events (EVENTS_SUFFIX)."""
    if not isinstance(name, str) or not name:
        return False
    base = re.split(r"[\\/]", name)[-1]
    if base.lower() in {n.lower() for n in (INDEX, OLD_INDEX, CLIPS_INDEX, OLD_CLIPS_INDEX)}:
        return False
    if companion:
        return base.lower().endswith((INPUTS_SUFFIX, EVENTS_SUFFIX))
    return base.lower().endswith(VIDEO_EXTS)


def own_files(r: Recording) -> list:
    """1.39.1: (name, deletable) of every file a recording entry owns – the video, its pre-roll, its inputs and
    (1.57.135) its game events."""
    return [(n, deletable(n, companion=i >= 2)) for i, n in enumerate((r.file, r.pre, r.inputs, r.events)) if n]


def _open_index(path: str, strict: bool):
    """The index for reading; ``strict``: a file locked for a moment (sync client, virus scanner) is tried again."""
    for left in range(LOCKED_TRIES - 1, -1, -1):
        try:
            # 1.12.3: no error for a line cut inside a character – it made the whole index unreadable (pruning, marks and
            # the recordings page failed on every call). FSC-0108: nor is anything of a line changed (_raw_lines)
            return open(path, encoding="utf-8", errors="surrogateescape", newline="")
        except PermissionError:
            if not strict or not left:
                raise
            time.sleep(LOCKED_WAIT_S)


LOCKED_TRIES, LOCKED_WAIT_S = 5, 0.2


def _absent(path: str) -> bool:
    """FSC-0087: ``path`` is for certain not there: its folder can be listed and does not name it, or is itself not there in
    this way. A drive that dropped out for a moment also says "not found". OSError: it cannot be told."""
    folder, name = os.path.split(os.path.abspath(path))
    try:
        return bool(name) and os.path.normcase(name) not in map(os.path.normcase, os.listdir(folder))
    except FileNotFoundError:
        return folder != os.path.abspath(path) and _absent(folder)


def _sure_empty(path: str):
    if not _absent(path):
        raise OSError("the index could not be read")


def _raw_lines(f):
    """The lines of an index (_open_index) as they are in the file, with what ends them."""
    return (line.encode("utf-8", "surrogateescape") for line in f)


def _parsed(cls, raw: bytes):
    """The entry (Recording/Clip) one line of an index is, None = none this version can read. One with a damaged word is one
    still, also in a file's name: the other files it names stay protected by it."""
    try:
        d = json.loads(raw.decode("utf-8", "replace"))
        r = _entry(cls, d)
        if cls is Clip and r is not None and not isinstance(d.get("kind"), str):
            r.kind = ""                              # FSC-0073: not said – no clip of the editor for that
        return r
    except (ValueError, TypeError, ArithmeticError, RecursionError):
        return None


def _write_index(path: str, cls, text: str):
    """``text`` (the entries) as the index ``path``. FSC-0108: a line in it that is no entry (_parsed: damaged, or of another
    version) stays, byte for byte, behind them. OSError, and nothing is written, when they cannot be looked at."""
    stay = []
    try:
        with _open_index(path, True) as f:
            stay.extend(raw for raw in _raw_lines(f) if raw.strip() and _parsed(cls, raw) is None)
    except FileNotFoundError:
        _sure_empty(path)
    fsops.write_atomic(path, text.encode("utf-8") + b"".join(stay))     # 1.38.5 (see history._rewrite)


def load_index(folder: str, strict: bool = False) -> list[Recording]:
    """The recordings of the index. ``strict`` (1.57.174, audit: for whoever writes the index again from what was
    read): only a missing file (_absent) is empty – one locked for a moment raises OSError instead of being written empty."""
    out = []
    adopt_old_file(folder, OLD_INDEX, INDEX)
    try:
        with _open_index(os.path.join(folder, INDEX), strict) as f:
            out.extend(r for r in (_parsed(Recording, raw) for raw in _raw_lines(f)) if r is not None)
    except FileNotFoundError:
        if strict:
            _sure_empty(os.path.join(folder, INDEX))
    except OSError:
        if strict:
            raise
    return out


def save_index(folder: str, recs: list[Recording]):
    text = "".join(json.dumps(asdict(r), ensure_ascii=False) + "\n" for r in sorted(recs, key=lambda r: r.t))
    _write_index(os.path.join(folder, INDEX), Recording, text)


FARMING_DAYS = (0, 3, 7, 14, 30)      # 1.8.23 (user's pick): farming recordings go after this many days (0 = never)
DEFAULT_FARMING_DAYS = 7
FARMING_CHECK_S = 3600.0              # how often the recorder thread looks for expired ones


def adopted(r: Recording) -> bool:
    """A recording taken in with "Aufnahmen nachtragen …": a video Fog Scout did not make itself (it may be one the
    user recorded by hand), or one that cannot be told to be the recorded one (Recorder._unproven), so no automatic
    cleanup ever deletes it – only the user, from the page (docs/regeln/obs.md)."""
    return bool((r.extra or {}).get("adopted"))


def expired_farming(recs: list[Recording], days: int, now: float) -> list[Recording]:
    """1.8.23 (pure): farming recordings older than ``days`` – never kept ones, never ones with a mark (F8), never
    taken-in ones (``adopted``)."""
    if not days or days <= 0:
        return []
    limit = now - days * 86400
    return [r for r in recs if r.farming and not r.keep and not r.marks and not adopted(r) and r.t < limit]


def protected_paths(folder: str, protect) -> set:
    """1.55.1 (audit E-1): ``protect`` (index names relative to ``folder`` or absolute paths – files queued for
    upload or open in an editor) as normalised absolute paths."""
    out = set()
    for n in protect or ():
        p = n if os.path.isabs(n) else rel_path(folder, n)
        if p:
            out.add(os.path.normcase(os.path.abspath(p)))
    return out


def in_use(folder: str, r: Recording, paths: set) -> bool:
    """1.55.1: one of ``r``'s files (the recording, its pre-roll) is among ``paths`` (protected_paths)."""
    if not paths:
        return False
    for n in (r.file, r.pre):
        p = rel_path(folder, n) if n else None
        if p and os.path.normcase(os.path.abspath(p)) in paths:
            return True
    return False


def _used_now(folder: str, protect):
    """FSC-0071: ``used(r)``, asked right before ``r`` is deleted. ``protect``: the names, or what tells them as they are now
    (None = not known: nothing goes) – the app adds one while the files before it are being deleted. Their paths are worked
    out again only when the names are others."""
    known, paths = None, set()

    def used(r: Recording) -> bool:
        nonlocal known, paths
        names = protect() if callable(protect) else protect
        if names is not None and names != known:
            known, paths = names, protected_paths(folder, names)
        return names is None or in_use(folder, r, paths)
    return used


def used_bytes(recs) -> int:
    """What the recordings take on the disk: a video that two entries name counts once."""
    sizes = {}
    for r in recs:
        k = os.path.normcase(r.file)
        sizes[k] = max(sizes.get(k, 0), r.size)
    return sum(sizes.values())


def shared_files(folder: str, recs, gone) -> set:
    """1.57.174 (audit): the files of ``recs`` that stay while the entries ``gone`` go, as normalised paths – a video
    two entries name (a taken-in one and its round) must not be deleted with the one of them that is not kept."""
    ids = {id(r) for r in gone}
    return {os.path.normcase(os.path.abspath(p)) for r in recs if id(r) not in ids
            for p in (rel_path(folder, n) for n, _ok in own_files(r)) if p}


def _gone(folder: str, path: str) -> bool:
    """FSC-0073: ``path`` is certainly not there: its folder can be listed and does not have it, or is itself missing in
    ``folder``, which can. With the drive away for a moment, or no access, nothing is known – and the index would lose
    the entry for good."""
    folder, path = os.path.abspath(folder), os.path.abspath(path)
    try:
        os.stat(path)
        return False
    except FileNotFoundError:
        pass
    except OSError:
        return False
    where, name = os.path.split(path)
    try:
        return os.path.normcase(name) not in {os.path.normcase(n) for n in os.listdir(where)}
    except FileNotFoundError:
        return os.path.normcase(where) != os.path.normcase(folder) and _gone(folder, where)
    except OSError:
        return False


def _delete_entry(folder: str, r: Recording, keep: set, deleted: list, failed: list, here=None) -> bool:
    """The files of one entry (``own_files``: the video first), none of ``keep``. 1.57.174 (audit): a video that is
    open somewhere stays – and its pre-roll, inputs and events with it (they went, the video without them stayed).
    True when the video is gone or belongs to another entry too: the entry can go. FSC-0073: a deletion that succeeded
    counts itself – the name may be seen a moment longer (another program has the file open), or its folder not be listed.
    ``here()``, asked before each file: ``folder`` is still the one that is meant."""
    went = False
    for i, (n, ok) in enumerate(own_files(r)):
        p = rel_path(folder, n) if ok else None                       # only inside the folder, only recording files
        if not p or os.path.normcase(os.path.abspath(p)) in keep:
            continue
        if here is not None and not here():
            return went
        try:
            fsops.delete_inside(folder, p)                            # 1.33.5 (S2): and no link out of it
            deleted.append(n)
            went = went or n == r.file
        except FileNotFoundError:
            pass
        except OSError as e:
            failed.append((n, e))
            if i == 0 and n == r.file:
                return False
    main = rel_path(folder, r.file)
    return went or not main or _gone(folder, main) or os.path.normcase(os.path.abspath(main)) in keep


def _free(r: Recording, used) -> bool:
    """``claim`` of prune/prune_farming, asked last before ``r`` is deleted: may it go? The recorder answers together with
    whoever wants to use the file (Recorder._claim)."""
    return not used(r)


def prune_farming(folder: str, recs: list[Recording], days: int, now: float | None = None, protect=(), claim=_free,
                  here=None):
    """Delete the expired farming recordings (``expired_farming``) – only files named in the index, only inside
    ``folder``; 1.55.1: never one in ``protect`` (queued for upload, open in an editor – ``protected_paths``; it
    goes on a later look). ``here`` as in _delete_entry. Returns (entries left, files deleted)."""
    used = _used_now(folder, protect)
    gone = [r for r in expired_farming(recs, days, time.time() if now is None else now) if not used(r)]
    deleted, failed = [], []
    keep = shared_files(folder, recs, gone)
    gone_ids = {id(r) for r in gone if claim(r, used) and _delete_entry(folder, r, keep, deleted, failed, here)}
    _failed("Farming-Aufnahmen aufräumen", failed)
    left = [r for r in recs if id(r) not in gone_ids]
    return left, deleted


def prune_rank(r: Recording) -> int:
    """1.4.2: what goes first when room is needed – 0 farming rounds and rounds shorter than SHORT_ROUND_S,
    1 ordinary rounds, 2 rounds with a mark (F8); within a rank the oldest first. Kept ones never."""
    if r.marks:
        return 2
    if r.farming or (r.end and 0 < r.end - r.t < SHORT_ROUND_S):
        return 0
    return 1


def prune(folder: str, recs: list[Recording], limit: int, reserve: int = RESERVE,
          free=None, protect=(), claim=_free, here=None) -> tuple[list[Recording], list[str]]:
    """Keep the folder's recordings under ``limit`` bytes (0 = the whole drive) and ``reserve`` bytes free on
    the drive: delete not-kept ones of the index in ``prune_rank`` order (farming/short first, marked last,
    oldest first) – only files named in it, only inside ``folder``; 1.55.1: never one in ``protect`` (like kept);
    never a taken-in one (``adopted``).
    Entries whose files are gone drop out (_gone), never one in ``protect``. ``free`` = bytes free now (measured when None).
    ``here`` as in _delete_entry. Returns (entries left, files deleted)."""
    left, deleted, sizes = [], [], {}          # sizes: normalised path -> bytes (a video two entries name counts once)
    seen, used = [], _used_now(folder, protect)
    for r in recs:
        main = rel_path(folder, r.file)
        if main and os.path.exists(main):
            paths = [p for p in (rel_path(folder, n) for n in (r.file, r.pre) if n) if p and os.path.exists(p)]
            of = {os.path.normcase(os.path.abspath(p)): os.path.getsize(p) for p in paths}
            sizes.update(of)
            r.size = sum(of.values())
            left.append(r)
            seen.append(r)
        elif main and (used(r) or not _gone(folder, main)):
            left.append(r)
    if free is None:
        try:
            free = shutil.disk_usage(folder).free
        except OSError:
            free = reserve
    total = sum(sizes.values())
    failed = []
    for r in sorted([r for r in seen if not r.keep and not adopted(r)],
                    key=lambda r: (prune_rank(r), r.t)):
        if (limit <= 0 or total <= limit) and free >= reserve:
            break
        if used(r):
            continue
        keep = shared_files(folder, left, [r])
        if os.path.normcase(os.path.abspath(rel_path(folder, r.file) or "")) in keep:
            continue                        # 1.57.174: another entry has the same video – no room to gain here
        if not claim(r, used) or not _delete_entry(folder, r, keep, deleted, failed, here):
            continue                        # 1.8.38: not deleted (open in a player): the entry stays and counts –
            #                                 dropped, the file was an orphan no later pass would ever remove
        # FSC-0073: what was deleted counts as free, even if it is seen a moment longer
        gone = [p for n, p in ((n, rel_path(folder, n)) for n in (r.file, r.pre) if n) if p and (n in deleted or not os.path.exists(p))]
        freed = sum(sizes.pop(p, 0) for p in {os.path.normcase(os.path.abspath(p)) for p in gone} - keep)
        total -= freed
        free += freed
        left.remove(r)
    _failed("Platz schaffen", failed)
    return left, deleted


SORTS = ("new", "old", "map", "long", "big")       # 1.57.91: orders of the recordings' and the clips' list


def sort_items(items: list, how: str, name=lambda x: x.label or "", length=lambda x: 0.0) -> list:
    """``items`` (recordings or clips, anything with .t and .size) in the order ``how``: "new" / "old" by time,
    "map" by ``name(item)`` (A–Z, items without a name last), "long" by ``length(item)`` and "big" by size, both
    largest first; equal ones newest first. An unknown ``how`` is "new"."""
    out = sorted(items, key=lambda x: x.t, reverse=True)
    if how == "old":
        out.reverse()
    elif how == "map":
        out.sort(key=lambda x: (not name(x), name(x).casefold()))
    elif how == "long":
        out.sort(key=length, reverse=True)
    elif how == "big":
        out.sort(key=lambda x: x.size, reverse=True)
    return out


def select_recordings(recs: list[Recording], since: float | None = None, map_label: str | None = None,
                      role: str | None = None, only: str | None = None, hide_farming: bool = False) -> list[Recording]:
    """1.5, tab "Aufnahmen": the index filtered – ``since`` (banner time ≥), map label, role ("killer" /
    "survivor" / "farming" = farming rounds only), ``only`` "marked" / "kept" / "bad", ``hide_farming`` (1.11.5:
    the switch "Farming ausblenden"; 1.8.71–1.11.4 a role left farming rounds out by itself). Newest first."""
    out = []
    for r in recs:
        if since is not None and r.t < since:
            continue
        if map_label and r.label != map_label:
            continue
        if hide_farming and r.farming:
            continue
        if role == "farming":
            if not r.farming:
                continue
        elif role and r.role != role:
            continue
        if only == "marked" and not r.marks:
            continue
        if only == "kept" and not r.keep:
            continue
        if only == "bad" and not (r.extra or {}).get("bad"):
            continue
        out.append(r)
    return sorted(out, key=lambda r: r.t, reverse=True)



# ------------------------------------------------------------------ clips (1.8.13): the list in the tab "Aufnahmen"
CLIPS_INDEX = "fogscout-clips.jsonl"     # in Clips/: what the program made there (only these are deleted)
OLD_CLIPS_INDEX = "dbdmapscout-clips.jsonl"   # 1.9: the name until 1.8.91 – taken over when first read
CLIP_EXTS = (".mp4", ".mkv", ".mov", ".webm", ".flv", ".gif", ".png", ".jpg")   # .gif: the editor's GIFs (1.12)
STILL_EXTS = (".png", ".jpg")
CLIP_KINDS = ("clip", "instant", "still")
_STAMP_RE = re.compile(r"^(\d{4}-\d\d-\d\d \d\d-\d\d) (.+)$")
_COPY_RE = re.compile(r" \(\d+\)$")                     # unique_path / _unique: "name (2)"
PART_EXT = ".tmp"               # 1.12 review: the clip editor's ffmpeg writes "<clip>.mp4.tmp", renamed once whole –
                                # a file still being written is never listed, uploaded or opened
PART_STALE_S = 300.0            # … such a file nobody wrote to for this long was left by a quit or crash mid-save
PARTS_CHECK_S = 60.0            # s between two looks for them (Recorder._settle_parts)
PARTS_WRITING = set()           # part_key of every ".tmp" a save of this process writes now (clipedit) – never touched


@dataclass
class Clip:
    file: str                    # name inside Clips/
    t: float = 0.0               # made at
    kind: str = "clip"           # clip (editor) / instant (F8) / still (picture from the editor)
    source: float = 0.0          # banner time of the round it came from (0 = unknown)
    map_id: str = ""
    label: str = ""
    role: str = ""
    killer: str = ""
    farming: bool = False
    seconds: float = 0.0         # length (0 = unknown / a still)
    size: int = 0                # bytes, filled when listed
    adopted: bool = False        # not in the index: an older version made it (told by its name), never saved
    unread: bool = False         # FSC-0073: listed while the index could not be read: what it says is not known, never saved
    yt: str = ""                 # 1.10: the YouTube video id once uploaded (ytupload)
    mix: bool = False            # FSC-0021: its first audio track is for certain the sound chosen for it (obsrec.one_sound)
    shared: bool = False         # FSC-0080: exported for Discord („geteilt“)
    tracks: int = 0              # FSC-0076: the OBS tracks its audio tracks are, the first one its own mix (obsrec.clip_tracks), 0 = not known
    quiet: bool = False          # … it plays silent: the first track is, those of ``tracks`` are behind it (obsrec.Behind)
    own: list | None = None      # FSC-0099: made of a recording without OBS: its audio tracks by name (obsrec.Named)
    edited: bool = False         # FSC-0126: exported in an editor: its picture is as the user wanted it (ytupload.Job.edited) …
    edited_size: int = 0         # … the file of this many bytes was: another one that lies there by now is not (as_wanted)
    moved: bool | None = None    # FSC-0131: names may be readable in it where no upload hides them: cut or zoomed. None = not known
    hid: bool | None = None      # … that export hid every place of a name itself: what is made of it needs no place hidden again
    move: dict | None = None     # FSC-0133: made by F8, on its way into the folder for clips (clipmove, recroots.clip_move)
    within: list | None = None   # … made in the editor: the sources of such recordings that are in its sound (obsrec.own_within)


def as_wanted(c, size: int) -> bool:
    """FSC-0126: the file of ``size`` bytes at the place of clip ``c`` is what the user exported in an editor."""
    return c.edited is True and size > 0 and c.edited_size == size


def names_hid(c, size: int) -> bool:
    """The file of ``size`` bytes at the place of clip ``c`` is an export that hid every place of a name itself. Its picture is no game
    picture any more: the places of one lie elsewhere in it (test round 1.65: a short made of a short got them over its whole height)."""
    return c.hid is True and as_wanted(c, size)


def names_moved(c) -> bool:
    """FSC-0131: what is made of clip ``c`` may show names where no upload hides them. One of before does not say; F8 cuts nothing."""
    return c.moved is not False and c.kind != "instant"


def clips_dir(folder: str) -> str:
    return os.path.join(folder, CLIPS_DIR)


def load_clips(cdir: str, strict: bool = False) -> list[Clip]:
    """The clips of the index; ``strict`` as in load_index."""
    clips, trouble = _read_clips(cdir, strict)
    if strict and trouble is not None:
        raise trouble
    return clips


def _read_clips(cdir: str, patient: bool = False) -> tuple:
    """(the clips of the index, None when that is all of it – else the OSError). ``patient``: a locked one is tried again."""
    out = []
    adopt_old_file(cdir, OLD_CLIPS_INDEX, CLIPS_INDEX)
    try:
        with _open_index(os.path.join(cdir, CLIPS_INDEX), patient) as f:
            out.extend(c for c in (_parsed(Clip, raw) for raw in _raw_lines(f)) if c is not None)
    except FileNotFoundError:
        try:
            _sure_empty(os.path.join(cdir, CLIPS_INDEX))
        except OSError as e:
            return out, e
    except OSError as e:
        return out, e
    return out, None


def save_clips(cdir: str, clips: list[Clip]):
    lines = []
    for c in sorted(clips, key=lambda c: c.t):
        d = asdict(c)
        d.pop("adopted", None)
        d.pop("unread", None)
        for key in ("own", "within", "moved", "hid", "move"):
            if d[key] is None:
                del d[key]
        lines.append(json.dumps(d, ensure_ascii=False) + "\n")
    _write_index(os.path.join(cdir, CLIPS_INDEX), Clip, "".join(lines))


WAITING, WAITING_FORMAT, WAITING_MAX = "index_waiting.json", 1, 4 * 1024 ** 2


def waiting_bytes(notes: list, had: bytes = b"") -> bytes:
    """FSC-0087: the file ``WAITING`` in the data folder: the entries (Recorder._note) that wait for their index – nothing of what
    was pressed. Not more than WAITING_MAX: those the file has already (``had``) stay in it."""
    rows, room = [], WAITING_MAX - 100
    every = sorted(json.dumps(n, sort_keys=True) for n in notes)
    if sum(len(row) + 2 for row in every) > room:
        every.sort(key=lambda row: row.encode("utf-8") not in had)
    for row in every:
        room -= len(row) + 2
        if room >= 0:
            rows.append(row)
    if len(rows) < len(notes):
        log.warning("Wartende Index-Einträge: %d passen nicht in die Datei", len(notes) - len(rows))
    return (f'{{"format": {WAITING_FORMAT}, "entries": [' + ",\n".join(rows) + "]}\n").encode("utf-8")


_WAITING_TROUBLE = (ValueError, KeyError, TypeError, ArithmeticError, AttributeError, RecursionError)


def load_waiting(path: str) -> tuple:
    """([(what, place, rel, ident, first, entry)] of ``WAITING``, whether that is all it says); ``entry``: a Recording for a
    "round", else a Clip's fields. Broken entries are left out; of a file that is cut off or too big, whole lines count."""
    with open(path, "rb") as fh:
        raw = fh.read(WAITING_MAX + 1)
    whole_file, head = len(raw) <= WAITING_MAX, f'{{"format": {WAITING_FORMAT}, "entries": ['
    try:
        d = json.loads(raw.decode("utf-8")) if whole_file else None
        rows = d["entries"] if d["format"] == WAITING_FORMAT and isinstance(d["entries"], list) else None
    except _WAITING_TROUBLE:
        text = raw.decode("utf-8", "replace")
        rows, whole_file = text[len(head):].rstrip().removesuffix("]}").split("\n") if text.startswith(head) else None, False
    out = []
    for n in rows or ():
        try:
            out.append(_waiting_entry(json.loads(n.rstrip(",")) if isinstance(n, str) else n))
        except _WAITING_TROUBLE:
            whole_file = False
    return out, whole_file and rows is not None


def _waiting_entry(n: dict) -> tuple:
    key = [n[k] for k in ("what", "place", "rel", "ident", "first")]
    if not all(isinstance(x, str) for x in key) or not key[2] or key[0] not in ("round", "clip", "rest"):
        raise ValueError("no entry")
    entry = _entry(Recording if key[0] == "round" else Clip, n["entry"] if key[0] == "round" else {**n["entry"], "file": key[2]})
    if entry is None:
        raise ValueError("no entry")
    return (*key, entry if key[0] == "round" else {k: getattr(entry, k) for k in n["entry"] if k in Clip.__dataclass_fields__})


def _who(who: str) -> tuple[str, str]:
    """The name part after " – " → (role, killer): "Survivor" / "Killer" / a killer's name."""
    who = (who or "").strip()
    if not who:
        return "", ""
    if who.lower() == "survivor":
        return "survivor", ""
    if who.lower() == "killer":
        return "killer", ""
    return "killer", who


def adopt_clip(name: str, recs: list[Recording]) -> Clip | None:
    """A file in Clips/ that is not in the index: made by this program before 1.8.13 when its name says so –
    an editor clip/still starts with the name of a recording and goes on with " – Clip …" / " – Bild …",
    an instant clip ends with "(Sofort-Clip)" – then its round comes from that recording or from the name.
    Anything else is someone else's file: None (listed nowhere, never deleted)."""
    stem, ext = os.path.splitext(name)
    ext = ext.lower()
    if ext not in CLIP_EXTS:
        return None
    stem = _COPY_RE.sub("", stem)
    still = ext in STILL_EXTS
    for r in recs:
        base = os.path.splitext(re.split(r"[\\/]", r.file)[-1])[0]
        if base and stem.startswith(base + " – "):
            return Clip(file=name, kind="still" if still else "clip", source=r.t, map_id=r.map_id, label=r.label,
                        role=r.role, killer=r.killer, farming=r.farming, adopted=True)
    tails = [(" " + t, "instant") for t in {"(Sofort-Clip)", _("(Sofort-Clip)")}]
    kind = next((k for tail, k in tails if stem.endswith(tail) and not still), None)
    if kind is not None:
        stem = stem[:-len(next(tail for tail, _k in tails if stem.endswith(tail)))]
    else:
        m = re.search(r" – (?:Clip \d+m\d\ds-\d+m\d\ds|(?:Bild|{}) \d+-\d\d(?:\.\d)?)$".format(re.escape(_("Bild"))),
                      stem)
        if m is None:
            return None
        kind, stem = ("still" if still else "clip"), stem[:m.start()]
    m = _STAMP_RE.match(stem)
    if m is None:
        return None
    rest = m.group(2)
    label, _sep, who = rest.rpartition(" – ") if " – " in rest else (rest, "", "")
    role, killer = _who(who)
    return Clip(file=name, kind=kind, label=label.strip(), role=role, killer=killer, adopted=True)


def list_clips(cdir: str, recs: list[Recording]) -> list[Clip]:
    """The clips on the drive: index entries whose file is there, plus the program's older clips (adopt_clip);
    ``size`` and – for adopted ones – ``t`` (file time) filled. Newest first."""
    try:
        names = os.listdir(cdir)
    except OSError:
        return []
    clips, trouble = _read_clips(cdir)
    index = {c.file: c for c in clips}
    try:                                                    # FSC-0087: also when only a part of it was read
        unread = trouble is not None or not index and os.path.getsize(os.path.join(cdir, CLIPS_INDEX)) > 0
    except OSError as e:
        unread = not isinstance(e, FileNotFoundError)
    out = []
    for name in names:
        p = os.path.join(cdir, name)
        if name in (CLIPS_INDEX, CLIPS_INDEX + ".tmp", OLD_CLIPS_INDEX) or not os.path.isfile(p):
            continue
        c = index.get(name) or adopt_clip(name, recs)
        if c is None:
            continue
        try:
            st = os.stat(p)
        except OSError:
            continue
        c.size, c.unread = st.st_size, unread
        if not c.t:
            c.t = st.st_mtime
        out.append(c)
    return sorted(out, key=lambda c: c.t, reverse=True)


def part_key(path: str) -> str:
    """One spelling of a path for PARTS_WRITING."""
    return os.path.normcase(os.path.abspath(path))


def whole(path: str) -> bool | None:
    """1.12 review: did ffmpeg finish ``path``? mp4/mov: the top-level boxes fill the file exactly and the index box
    "moov" is there (while ffmpeg writes, the data box has no size yet: 0); gif: it ends with the trailer. A ".tmp"
    counts as the kind it is named for. None = cannot tell (another kind, the file not readable)."""
    ext = os.path.splitext(path[:-len(PART_EXT)] if path.endswith(PART_EXT) else path)[1].lower()
    if ext not in (".mp4", ".mov", ".gif"):
        return None
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            if ext == ".gif":
                if size < 14 or f.read(6) not in (b"GIF87a", b"GIF89a"):
                    return False
                f.seek(-1, os.SEEK_END)
                return f.read(1) == b";"
            pos, moov = 0, False
            while pos < size:
                f.seek(pos)
                head = f.read(16)
                if len(head) < 8:
                    return False
                n, kind = struct.unpack(">I4s", head[:8])
                if n == 1 and len(head) == 16:               # 64-bit size
                    n = struct.unpack(">Q", head[8:])[0]
                if n < 8:                                    # 0 = "to the end": the size ffmpeg writes last
                    return False
                moov = moov or kind == b"moov"
                pos += n
            return pos == size and moov
    except OSError:
        return None


def _listed(cdir: str) -> set:
    """The names in the clips' index, as the drive compares them. A clip that gets its name later gets none of these, also when that
    file is gone: it would be taken for that clip, with its sound and its link. OSError = locked just now."""
    return {os.path.normcase(c.file) for c in load_clips(cdir, strict=True)}


def settle_parts(folder: str, now: float | None = None, of: str | None = None) -> list[str]:
    """1.12 review: a clip the editor was writing when the program ended (quit, update restart, crash) – ffmpeg may
    finish it on its own, but the rename after it never comes, so "<clip>.mp4.tmp" stayed unlisted for good. A ".tmp"
    in Clips/ with one of the program's clip names (adopt_clip), untouched for PART_STALE_S and not written by a save
    of this process: whole → it gets its name and the clips list takes it; cut short → it goes. Someone else's file,
    or one whole() cannot judge, stays. An instant clip that never got out of the folder it was cut in (_settle_cuts)
    follows the same way. ``of`` (FSC-0133): the folder with the recordings, where that is another one. Returns the names given."""
    now = time.time() if now is None else now
    cdir = clips_dir(folder)
    try:
        names = [n for n in os.listdir(cdir) if n.endswith(PART_EXT)
                 and os.path.splitext(n[:-len(PART_EXT)])[1].lower() in (".mp4", ".mov", ".gif")]
    except OSError:
        return []
    recs, listed, given = None, None, []
    for name in names:
        final, p = name[:-len(PART_EXT)], os.path.join(cdir, name)
        try:
            if part_key(p) in PARTS_WRITING or not os.path.isfile(p) or now - os.path.getmtime(p) < PART_STALE_S:
                continue
        except OSError:
            continue
        recs = load_index(of or folder) if recs is None else recs
        if adopt_clip(final, recs) is None:
            continue                                         # not a name of ours: someone else's file
        done = whole(p)
        if done is False:
            try:
                fsops.delete_inside(folder, p)                   # 1.33.5 (S2)
            except OSError:
                pass
        if not done:
            continue
        try:
            listed = _listed(cdir) if listed is None else listed
        except OSError:
            break                                            # the next look
        stem, ext = os.path.splitext(final)
        target, n = os.path.join(cdir, final), 2
        while os.path.exists(target) or os.path.normcase(os.path.basename(target)) in listed or (n > 2 and os.path.exists(target + PART_EXT)):
            target = os.path.join(cdir, f"{stem} ({n}){ext}")          # as unique_path: never a name being written
            n += 1
        try:
            os.replace(p, target)
        except OSError:
            continue                                         # still open (Windows): next look
        given.append(os.path.basename(target))
    return given + _settle_cuts(folder, cdir, now)


_CUT_DIR = re.compile(r"\.cut\.\d+\.[0-9a-f]{8}\.tmp")        # fsops.tmp_name of "cut" (Recorder._cut_clip)


def _settle_cuts(folder: str, cdir: str, now: float) -> list[str]:
    """Whole instant clips left in the folders they were cut in, into Clips/ under a free name. Nothing is deleted but the
    folder, when it is empty then."""
    given = []
    try:
        cuts = [os.path.join(cdir, n) for n in os.listdir(cdir) if _CUT_DIR.fullmatch(n)]
    except OSError:
        return []
    for own in cuts:
        try:
            for name in [] if fsops.is_link(own) else os.listdir(own):
                p = os.path.join(own, name)
                if (part_key(p) in PARTS_WRITING or fsops.is_link(p) or now - os.path.getmtime(p) < PART_STALE_S
                        or adopt_clip(name, []) is None or not whole(p)):
                    continue
                (stem, ext), target, n, listed = os.path.splitext(name), name, 2, _listed(cdir)
                while os.path.lexists(os.path.join(cdir, target)) or os.path.normcase(target) in listed:
                    target, n = f"{stem} ({n}){ext}", n + 1
                fsops.create_exclusive(p, os.path.join(cdir, target))
                given.append(target)
                os.rmdir(own)
        except OSError:
            continue                                         # held still, or no folder: the next look
    return given


def select_clips(clips: list[Clip], since: float | None = None, role: str | None = None, killer: str | None = None,
                 kind: str | None = None, hide_farming: bool = False, hide_shared: bool = False) -> list[Clip]:
    """1.8.13 (user: "filtern nach Killer/Survivor"): ``role`` like the recordings ("killer" / "survivor" /
    "farming"), ``killer`` = one killer (rounds as killer), ``kind`` clip / instant / still, ``hide_farming``
    (1.11.5) as for the recordings, ``hide_shared`` (FSC-0080) without those exported for Discord."""
    out = []
    for c in clips:
        if hide_shared and c.shared:
            continue
        if since is not None and c.t < since:
            continue
        if hide_farming and c.farming:
            continue
        if role == "farming":
            if not c.farming:
                continue
        elif role and c.role != role:
            continue
        if killer and (c.role != "killer" or c.killer != killer):
            continue
        if kind and (c.kind or "clip") != kind:              # not said (load_clips): listed as what it is shown as
            continue
        out.append(c)
    return sorted(out, key=lambda c: c.t, reverse=True)

@dataclass
class Space:
    """1.4.2: what the overview's tile "Aufnahmen" shows – measured by the recorder thread, never on the UI thread."""
    free: int = 0                # bytes free on the drive
    total: int = 0               # bytes the drive holds
    used: int = 0                # bytes the recordings of the index take
    count: int = 0
    oldest: float = 0.0          # banner time of the oldest recording (0 = none)
    marked: int = 0              # recordings with an F8 mark
    folder: str = ""             # "" = drive not connected
    t: float = 0.0               # when measured
    broken: bool = False         # 1.57.175: the drive is there but cannot be read (Recorder.folder)
    elsewhere: int = 0           # FSC-0132: how much of ``used`` lies on other drives
    farming_free: int | None = None       # FSC-0132: bytes free on the drive of the folder for farming rounds, when it is another one

    def add(self, other):
        """FSC-0132: the recordings of another folder count too, its drive does not."""
        self.used, self.count, self.marked = self.used + other.used, self.count + other.count, self.marked + other.marked
        self.oldest = min((t for t in (self.oldest, other.oldest) if t), default=0.0)


_SPACE: dict = {}             # 1.34.1 (review P6): folder -> (index stamp, (used, count, oldest, marked))


def _index_stamp(folder: str):
    try:
        st = os.stat(os.path.join(folder, INDEX))
    except OSError:
        return None
    return st.st_mtime_ns, st.st_size, st.st_ino


def space(folder: str | None, recs: list[Recording] | None = None) -> Space:
    """The tile's numbers. 1.34.1 (review P6): the index is read again only when its file changed (time, size or –
    after save_index's replace – another file); the drive is asked each time."""
    if not folder:
        return Space(t=time.time())
    stamp = None                                         # recs handed in: counted, not kept
    if recs is None:
        stamp = _index_stamp(folder)
        hit = _SPACE.get(folder)
        if stamp is not None and hit is not None and hit[0] == stamp:
            sums = hit[1]
        else:
            recs = load_index(folder)
            stamp = _index_stamp(folder)                 # (load_index may have adopted the old index)
            sums = None
    if recs is not None:
        sums = (used_bytes(recs), len(recs), min((r.t for r in recs), default=0.0),
                sum(1 for r in recs if r.marks))
        if stamp is not None:
            if len(_SPACE) > 8:
                _SPACE.clear()
            _SPACE[folder] = (stamp, sums)
    try:
        du = shutil.disk_usage(folder)
        free, total = du.free, du.total
    except OSError:
        free = total = 0
    used, count, oldest, marked = sums
    return Space(free=free, total=total, used=used, count=count, oldest=oldest, marked=marked, folder=folder,
                 t=time.time())


UNINDEXED_MAX_AGE_S = 30 * 86400   # "Aufnahmen nachtragen": only videos written in the last 30 days are offered –
                                   # leftovers of a crash or OBS's own names, not an archive the user keeps there
UNINDEXED_QUIET_S = 300.0          # … and none written in the last 5 min (OBS records into this folder; a saved
                                   # replay waits there a moment before it is cut and removed)
FARMING_SUB = "Farming"            # obsrec.FARMING_DIR (the subfolder farming rounds go to)


def unindexed_videos(folder: str, recs: list[Recording], now: float | None = None,
                     max_age_s: float = UNINDEXED_MAX_AGE_S, quiet_s: float = UNINDEXED_QUIET_S) -> list:
    """Video files (VIDEO_EXTS) in ``folder`` and its Farming subfolder that no index entry names (file, pre-roll,
    inputs) – e.g. OBS's default names or a "… (zusammen).mkv" left by a crash mid-join – written between
    ``max_age_s`` and ``quiet_s`` ago. Regular files only (no links). Only reads. Returns [(index name, size,
    mtime)] oldest first; index names as in Recording.file ("Farming/x.mkv" with "/")."""
    now = time.time() if now is None else now
    named = {os.path.normcase(n.replace("\\", "/")) for r in recs for n in (r.file, r.pre, r.inputs, r.events) if n}
    out = []
    for sub in ("", FARMING_SUB):
        base = os.path.join(folder, sub) if sub else folder
        try:
            entries = list(os.scandir(base))
        except OSError:
            continue
        for e in entries:
            name = (sub + "/" if sub else "") + e.name
            if not e.name.lower().endswith(VIDEO_EXTS) or not deletable(e.name) \
                    or os.path.normcase(name) in named:
                continue
            try:
                if not e.is_file(follow_symlinks=False):
                    continue
                st = e.stat(follow_symlinks=False)
            except OSError:
                continue
            if getattr(st, "st_file_attributes", 0) & 0x400:          # FILE_ATTRIBUTE_REPARSE_POINT
                continue
            if not now - max_age_s <= st.st_mtime <= now - quiet_s:
                continue
            out.append((name, st.st_size, st.st_mtime))
    return sorted(out, key=lambda x: (x[2], x[0]))


FORECAST_MIN = 3             # rounds_left: fewer recordings with size and length say nothing about the next one


def rounds_left(free: int, recs: list[Recording], reserve: int = RESERVE, limit: int = 0,
                used: int = 0) -> int | None:
    """(pure) About how many more rounds fit before pruning has to delete older recordings (the forecast "Platz für
    ca. N Runden"): the room – ``free`` minus ``reserve`` on the drive, and with a folder ``limit`` (bytes, 0 = none)
    at most ``limit`` minus ``used`` – divided by what one round takes: the median recording rate
    (size / (end − t)) times the median round length. None with fewer than FORECAST_MIN recordings that have a size
    and a length (one odd round would decide it)."""
    known = [(r.size, r.end - r.t) for r in recs
             if isinstance(r.size, int) and r.size > 0 and r.end > r.t]
    if len(known) < FORECAST_MIN:
        return None
    per_round = statistics.median([s / d for s, d in known]) * statistics.median([d for _s, d in known])
    if per_round <= 0:
        return None
    room = max(0, int(free) - int(reserve))
    if limit and limit > 0:
        room = min(room, max(0, int(limit) - int(used)))
    return int(room // per_round)


VIDEO_EXTS = (".mkv",".mp4", ".mov", ".flv", ".ts", ".m3u8", ".fragmented.mp4", ".hybrid.mp4", ".hybrid.mov")
