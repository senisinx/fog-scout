"""Daily snapshots of the round history (1.8.80): rounds.jsonl and official.jsonl copied into backup/.

Pure. ``snapshot`` copies each file once per day – and only when its content differs from the newest copy – to
``backup/<stem>-YYYY-MM-DD.jsonl`` and keeps the newest ``KEEP`` copies per file; "Verlauf löschen" takes one
more copy first (``tag``). Nothing is read back by the program: the copies are for the user (a broken file, a
wrong click)."""
from __future__ import annotations

import hashlib
import os
import re
import time

from . import fsops, scope
from .i18n import _
from .pictures import open_picture

DIR = "backup"
KEEP = 14                                   # copies kept per file (the newest)
FILES = ("rounds.jsonl", "official.jsonl")  # history.FILE, official.FILE
# 1.50.6: what was taken out of those files beyond their 5000 newest entries (history.ARCHIVE, official.ARCHIVE) –
# packed by ``archive``; ``restore`` leaves them in the ZIP (they are not part of the statistics)
OLDER_FILES = ("rounds-archive.jsonl", "official-archive.jsonl")
_NAME = re.compile(r"^(?P<stem>[a-z]+(?:-archive)?)-(?P<day>\d{4}-\d{2}-\d{2})(?:-(?P<tag>[a-z]+)(?P<n>\d*))?\.jsonl$")


def _digest(path: str):
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest()
    except OSError:
        return None


def copies(folder: str, stem: str) -> list:
    """The copies of one file in ``folder``, oldest first (the names sort by day)."""
    try:
        names = os.listdir(folder)
    except OSError:
        return []
    found = [(m, n) for n in names if (m := _NAME.match(n)) and m.group("stem") == stem]
    # 1.46.4: "-vorher2" … after "-vorher" of the same day (by number – "-vorher10" after "-vorher9")
    return [n for m, n in sorted(found, key=lambda p: (p[0].group("day"), p[0].group("tag") or "",
                                                         int(p[0].group("n") or 1), p[1]))]


def saved(root: str, name: str) -> bool:
    """1.46.4: the file ``name`` of ``root`` as it is now has a copy in backup/ (or does not exist) – checked
    before the history is cleared, so a copy that could not be written never lets the rounds go."""
    src = os.path.join(root, name)
    if not os.path.isfile(src):
        return True
    now = _digest(src)
    folder = os.path.join(root, DIR)
    return now is not None and any(_digest(os.path.join(folder, c)) == now for c in copies(folder, name.split(".")[0]))


def snapshot(root: str, now: float | None = None, tag: str = "", files=FILES) -> dict:
    """Copy the files of ``root`` that exist and changed; prune. {"copied": [names], "pruned": [names], "day"}.
    With ``tag`` (letters) the copy is taken even when today's exists – before the history is cleared. ``files``:
    which (1.57.174, audit: clearing deletes the archive too – it was in no copy)."""
    folder = os.path.join(root, DIR)
    day = time.strftime("%Y-%m-%d", time.localtime(time.time() if now is None else now))
    out = {"copied": [], "pruned": [], "day": day}
    if fsops.linked_root(folder):                                  # 1.57.174: a link – nothing goes through it
        return out
    for name in files:
        src = os.path.join(root, name)
        if not os.path.isfile(src):
            continue
        stem = name.split(".")[0]
        target = f"{stem}-{day}{'-' + tag if tag else ''}.jsonl"
        had = copies(folder, stem)
        if target in had and tag:
            # 1.46.4: cleared twice a day – the rounds played since the first copy got none; the same content
            # needs no second copy, other content gets the next free number ("-vorher2")
            if _digest(src) in {_digest(os.path.join(folder, n)) for n in had if n.startswith(target[:-6])}:
                continue
            n = 2
            while f"{stem}-{day}-{tag}{n}.jsonl" in had:
                n += 1
            target = f"{stem}-{day}-{tag}{n}.jsonl"
        if target in had:
            continue
        if had and not tag and _digest(os.path.join(folder, had[-1])) == _digest(src):
            continue                                                    # nothing new since the last copy
        try:
            os.makedirs(folder, exist_ok=True)
            with open(src, "rb") as fh:           # 1.38.5: was copy2 + replace without fsync – a power cut right
                data = fh.read()                    # after could leave an empty backup of the very file it guards
            fsops.write_atomic(os.path.join(folder, target), data)
        except OSError:
            continue
        out["copied"].append(target)
        for old in copies(folder, stem)[:-KEEP] if not fsops.linked_root(folder) else []:   # red-team RS-002
            try:
                fsops.delete_inside(folder, os.path.join(folder, old))     # 1.38.57: never through a junction
                out["pruned"].append(old)
            except OSError:
                pass
    return out


def status(root: str) -> tuple:
    """(number of copies, day of the newest or "") – for the settings' hint."""
    folder = os.path.join(root, DIR)
    all_names = [n for name in FILES for n in copies(folder, name.split(".")[0])]
    days = sorted(_NAME.match(n).group("day") for n in all_names)
    return len(all_names), days[-1] if days else ""


# ---------------------------------------------------------------- 1.38.32 (project review F8): everything in one ZIP
ARCHIVE_DIRS = ("user_maps", "corpus")


def archive(data_dir: str, dest: str, settings: dict) -> int:
    """The program's own data into the ZIP ``dest`` (the user's file): rounds and match data, the settings as
    "Einstellungen exportieren" writes them (no secrets, no PC-specific values), own map pictures and the banner
    corpus. Logs, caches and recordings stay out. Returns the number of files."""
    import json
    import zipfile
    from .config import EXPORT_SKIP, LOCAL_KEYS, SECRET_KEYS
    clean = {k: v for k, v in scope.full(settings).items() if k not in SECRET_KEYS and k not in EXPORT_SKIP and k not in LOCAL_KEYS}
    budget = ZipBudget()

    def fill(fh):
        with zipfile.ZipFile(fh, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("fogscout-einstellungen.json", json.dumps(clean, indent=2, ensure_ascii=False))
            budget.n += 1
            for name in FILES + OLDER_FILES:
                budget.add(z, os.path.join(data_dir, name), name)
            for sub in ARCHIVE_DIRS:
                top = os.path.join(data_dir, sub)
                if fsops.linked_root(top):                  # CR-007: never a folder swapped for a junction
                    continue
                for folder, dirs, files in os.walk(top):
                    dirs[:] = sorted(d for d in dirs if not fsops.is_link(os.path.join(folder, d)))
                    for f in sorted(files):
                        p = os.path.join(folder, f)
                        budget.add(z, p, os.path.relpath(p, data_dir).replace(os.sep, "/"))
    fsops.write_atomic_stream(dest, fill)                   # CR-007: no half ZIP under the user's name
    return budget.n


class ZipBudget:
    """CR-007 (code review): what goes into one of our ZIPs – plain files only (``fsops.is_link`` also sees Windows
    junctions, ``os.path.islink`` does not), at most MAX_ENTRIES files and MAX_TOTAL_BYTES; a file beyond the
    limits is left out."""

    def __init__(self):
        self.n, self.bytes = 0, 0

    def add(self, z, path: str, name: str) -> bool:
        try:
            if fsops.is_link(path) or not os.path.isfile(path):
                return False
            size = os.path.getsize(path)
        except OSError:
            return False
        if self.n >= MAX_ENTRIES or size > MAX_ENTRY_BYTES or self.bytes + size > MAX_TOTAL_BYTES:
            return False
        z.write(path, name)
        self.n += 1
        self.bytes += size
        return True


# ---------------------------------------------------------------- 1.38.42 (user: "zusammenführen"): back from the ZIP
SETTINGS_NAME = "fogscout-einstellungen.json"   # what archive writes for the settings
MAX_ENTRIES = 5000                              # more than a backup of ours ever holds (corpus 300, maps < 200)
MAX_ENTRY_BYTES = 64 * 1024 * 1024              # one file (rounds.jsonl with 5000 rounds ≈ 3 MB, a map picture ≈ 1 MB)
MAX_TOTAL_BYTES = 1024 * 1024 * 1024            # all of it unpacked
_PART = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._()+-]{0,120}$")   # one path part as our own files name them
# 1.38.57 (security review): names Windows gives to devices (with any extension) – "CON.webp" is no file there
_DEVICES = {"CON", "PRN", "AUX", "NUL"} | {f"{p}{i}" for p in ("COM", "LPT") for i in range(1, 10)}
CORPUS_EXTS = (".jpg", ".json")                 # what corpus.save writes
MAX_PICTURE_PIXELS = 64 * 1024 * 1024           # a map picture of ours is 1280 px wide; far below this


class NotOurs(ValueError):
    """The ZIP is no backup of this program (or not readable, or bigger than one of ours can be)."""


class _Unpacked:
    """1.38.57 (security review): the bytes really unpacked from one ZIP, across all members – the sizes in the
    headers are the archive's own word and are not trusted."""

    def __init__(self, z):
        self.z, self.total = z, 0


def _allowed(name: str) -> bool:
    """A member we take: the settings, rounds/official data, or a file one level inside user_maps/ or corpus/ –
    no folders, no "..", no absolute or Windows paths, plain names only."""
    if name == SETTINGS_NAME or name in FILES:
        return True
    parts = name.split("/")
    if len(parts) != 2 or parts[0] not in ARCHIVE_DIRS or not _PART.match(parts[1]) or parts[1] in (".", ".."):
        return False
    base = parts[1]
    if base.endswith((".", " ")) or base.split(".")[0].rstrip(" ").upper() in _DEVICES:
        return False                             # 1.38.57: Windows drops the end / opens a device
    from .catalog import IMAGE_EXT
    return base.lower().endswith(IMAGE_EXT if parts[0] == "user_maps" else CORPUS_EXTS)


def _members(z) -> dict:
    """{name: ZipInfo} of the members we take; NotOurs when nothing of ours is in it or it is too big."""
    infos = z.infolist()
    if len(infos) > MAX_ENTRIES:
        raise NotOurs("too many files")
    out = {i.filename: i for i in infos if not i.is_dir() and _allowed(i.filename)}
    if not out or not (set(out) & ({SETTINGS_NAME} | set(FILES))):
        raise NotOurs("no Fog Scout backup")
    if any(i.file_size > MAX_ENTRY_BYTES for i in out.values()) or sum(i.file_size for i in out.values()) > MAX_TOTAL_BYTES:
        raise NotOurs("too big")
    return out


def _read(u, info) -> bytes:
    """One member, at most MAX_ENTRY_BYTES; ``u`` is an _Unpacked (counts the whole archive) or a plain ZipFile
    (one member on its own, e.g. the settings file the settings page offers)."""
    import zipfile
    import zlib
    if not isinstance(u, _Unpacked):
        u = _Unpacked(u)
    try:
        with u.z.open(info) as fh:                # the size in the header is not trusted: never read past the limit
            data = fh.read(MAX_ENTRY_BYTES + 1)
    except (RuntimeError, NotImplementedError, zipfile.LargeZipFile, zipfile.BadZipFile, zlib.error, EOFError) as e:
        raise NotOurs(str(e) or type(e).__name__) from e     # 1.38.57: encrypted, unknown compression, broken
    u.total += len(data)
    if len(data) > MAX_ENTRY_BYTES or u.total > MAX_TOTAL_BYTES:
        raise NotOurs("too big")
    return data


def _picture_ok(data: bytes) -> bool:
    """1.38.57 (security review): a map picture from the ZIP is written only when PIL can read it at a sane size."""
    import io
    import warnings
    from PIL import Image
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with open_picture(io.BytesIO(data)) as im:
                w, h = im.size
                if w <= 0 or h <= 0 or w * h > MAX_PICTURE_PIXELS:
                    return False
                im.verify()
    except Exception:                           # OSError, SyntaxError, DecompressionBomb*, … – PIL raises many kinds
        return False
    return True


def _lines(data: bytes):
    """The lines of a stored jsonl file – split at "\\n" only, as the program's own readers do. 1.57.70 (deep review
    DATA-02, reproduced): splitlines() also split at U+2028/U+2029/U+0085 inside a text (json writes them raw) –
    such a round fell apart into two broken pieces and was silently not restored."""
    for line in data.decode("utf-8", errors="replace").split("\n"):
        if line.strip():
            yield line.rstrip("\r")


def _key(t) -> float:
    return round(float(t), 3)


def _plan(data_dir: str, u: _Unpacked, members: dict) -> dict:
    """What a merge would add – nothing is written. Rounds and lost rounds by their start (a round that is in
    both stays as it is now: later corrections win), matches by their start, files of user_maps/corpus by name.
    ``filled`` (FSC-0047): matches that are here, but the backup knows more of them (official.filled)."""
    import json
    from . import history, official
    plan = {"rounds": [], "lost": [], "matches": [], "filled": [], "gaps": [], "files": [], "known": 0,
            "settings": None}
    hist_path = os.path.join(data_dir, history.FILE)
    have = {_key(r.t) for r in history.load(hist_path, strict=True)} \
        | {_key(d["t"]) for d in history._lost_lines(hist_path, strict=True)}
    if "rounds.jsonl" in members:
        for line in _lines(_read(u, members["rounds.jsonl"])):
            try:
                d = json.loads(line)
                if isinstance(d, dict) and d.get("lost"):
                    d["t"] = float(d["t"])
                    if not history.plausible(d["t"]):          # red-team RS-001
                        continue
                    r, kind = d, "lost"
                else:
                    r, kind = history._round_line(line), "rounds"
            except (ValueError, KeyError, TypeError, RecursionError, ArithmeticError):   # 1.46.4: + Infinity
                continue
            if r is None:
                continue
            t = _key(r["t"] if kind == "lost" else r.t)
            if t in have:
                plan["known"] += 1
                continue
            have.add(t)
            plan[kind].append(r)
    off_path = os.path.join(data_dir, official.FILE)
    here = {round(m.t): m for m in official.load(off_path, strict=True)}
    theirs = {}
    if "official.jsonl" in members:
        for line in _lines(_read(u, members["official.jsonl"])):
            try:
                d = json.loads(line)
                if isinstance(d, dict) and d.get("gap"):
                    plan["gaps"].append((float(d["from"]), float(d["to"])))
                    continue
                m = official._match_line(line)
            except (ValueError, KeyError, TypeError, RecursionError, ArithmeticError):   # 1.46.4: + Infinity
                continue
            if m is None:
                continue
            k = round(m.t)
            theirs[k] = official.filled(theirs[k], m) if k in theirs else m
    for k, m in theirs.items():
        if k not in here:
            plan["matches"].append(m)
        elif official.filled(m, here[k]) != here[k]:
            plan["filled"].append(m)
        else:
            plan["known"] += 1
    for name, info in sorted(members.items()):
        if "/" not in name:
            continue
        if os.path.lexists(os.path.join(data_dir, *name.split("/"))):
            plan["known"] += 1
        else:
            plan["files"].append(name)
    if SETTINGS_NAME in members:
        plan["settings"] = _read(u, members[SETTINGS_NAME])
    return plan


def inspect(data_dir: str, path: str) -> dict:
    """What restoring ``path`` would add: {"rounds", "lost", "matches", "filled", "files", "known", "settings"} as
    counts (settings: True when the backup holds them). NotOurs for a ZIP that is no backup of ours."""
    import zipfile
    try:
        with zipfile.ZipFile(path) as z:
            p = _plan(data_dir, _Unpacked(z), _members(z))
    except (OSError, zipfile.BadZipFile, zipfile.LargeZipFile, RuntimeError, NotImplementedError) as e:
        raise NotOurs(str(e)) from e
    return {"rounds": len(p["rounds"]), "lost": len(p["lost"]), "matches": len(p["matches"]),
            "filled": len(p["filled"]), "files": len(p["files"]), "known": p["known"],
            "settings": p["settings"] is not None}


def restore(data_dir: str, path: str, now: float | None = None) -> dict:
    """Merge the backup ``path`` into ``data_dir``: rounds, lost rounds and matches it has and we do not are added
    (what is in both stays as it is now; a match here only gets what it lacks: official.filled), files of user_maps/ and
    corpus/ that do not exist yet are written (never over an existing one). The settings are not touched – returned as
    bytes (``"settings"``, None without) for the caller to offer. A copy of rounds/official data goes to backup/ first
    (tag "restore"). Counts as inspect."""
    import zipfile
    from . import history, official
    try:
        z = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile, zipfile.LargeZipFile, RuntimeError, NotImplementedError) as e:
        raise NotOurs(str(e)) from e
    with z:
        members = _members(z)
        u = _Unpacked(z)
        plan = _plan(data_dir, u, members)
        if plan["rounds"] or plan["lost"] or plan["matches"] or plan["filled"]:
            snapshot(data_dir, now=now, tag="restore")
            # 1.57.174 (audit): the copy promised before anything changes – without it nothing is merged
            if not all(saved(data_dir, n) for n in FILES):
                raise OSError(_("Die Kopie in {folder}/ konnte nicht angelegt werden.", folder=DIR))
        if plan["rounds"] or plan["lost"]:
            hist_path = os.path.join(data_dir, history.FILE)
            with history.LOCK:          # 1.55.5 (review F14): a correction in the window's thread waits, is not lost
                # 1.57.173: strict – a file locked for a moment is not an empty one (nothing is written then)
                # 1.57.174: what came in since the plan was made (a second restore, a round just played) stays single
                rounds, lost = history.load(hist_path, strict=True), history._lost_lines(hist_path, strict=True)
                have = {_key(r.t) for r in rounds} | {_key(d["t"]) for d in lost}
                plan["rounds"] = [r for r in plan["rounds"] if _key(r.t) not in have]
                plan["lost"] = [d for d in plan["lost"] if _key(d["t"]) not in have]
                history._rewrite(hist_path, rounds + plan["rounds"], lost + plan["lost"])
        added = more = 0
        if plan["matches"] or plan["filled"]:
            off_path = os.path.join(data_dir, official.FILE)
            with official.LOCK:
                gaps = sorted(set(official.load_gaps(off_path, strict=True)) | set(plan["gaps"]))
                # 1.55.5 (review F6): beyond KEEP the oldest go to the archive (were cut away); counted is what stays
                there = {round(m.t): m for m in official.load(off_path, strict=True)}
                new, better = [], []
                for m in plan["matches"] + plan["filled"]:
                    k = round(m.t)
                    if k not in there:
                        there[k] = m
                        new.append(m)
                    elif (full := official.filled(m, there[k])) != there[k]:
                        there[k] = full
                        better.append(full)
                ordered = sorted(there.values(), key=lambda m: m.t)
                kept = {id(m) for m in official.write_kept(off_path, ordered, gaps)}
            added = sum(1 for m in new if id(m) in kept)
            more = sum(1 for m in better if id(m) in kept)
        written = 0
        root = os.path.realpath(data_dir)
        for name in plan["files"]:
            target = os.path.join(data_dir, *name.split("/"))
            folder = os.path.dirname(target)
            os.makedirs(folder, exist_ok=True)
            # CR-017: compared case-folded (Windows: realpath may spell the folder in another case than data_dir)
            if os.path.normcase(os.path.realpath(folder)) != os.path.normcase(os.path.join(root, name.split("/")[0])) \
                    or fsops.linked_root(folder):
                continue                          # user_maps/ or corpus/ is a link somewhere else: not followed
            data = _read(u, members[name])
            if name.startswith("user_maps/") and not _picture_ok(data):
                continue                          # 1.38.57: not a picture PIL reads at a sane size: left out
            try:
                fsops.write_new(target, data)
                written += 1
            except FileExistsError:
                plan["known"] += 1
    return {"rounds": len(plan["rounds"]), "lost": len(plan["lost"]), "matches": added, "filled": more,
            "files": written, "known": plan["known"], "settings": plan["settings"]}
