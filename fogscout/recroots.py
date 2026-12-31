"""FSC-0132 (user, 31.12.2026: "ich würde gerne meine farming runde auf einer anderen festplatte speichern als meine normale
Runden"): which folders hold recordings. The normal one, the one chosen for farming rounds and those chosen for them before. Each has
an index of its own with the names in there, so no folder's cleaning up can name a file of another one, and with its drive away
nobody can write it. No Qt; writes nothing, says only what the settings become.

``Spot``: a folder as the settings keep it (volume, path on it, last path). ``Root``: where it is now. A ``Recording`` of another
folder than the normal one knows it as ``root`` – no field, it never gets into an index."""
from __future__ import annotations

import os
from dataclasses import dataclass

from . import filehash, filekey
from .fsops import local_media_path, rel_path
from .recindex import FARMING_SUB, load_index

NORMAL, FARMING, FORMER = "normal", "farming", "former"
VOLUME, REL, FOLDER, WAS = "rec_farming_volume", "rec_farming_rel", "rec_farming_folder", "rec_farming_was"
SUB, INSIDE, AROUND = "sub", "inside", "around"        # verdict


@dataclass(frozen=True)
class Spot:
    volume: str = ""
    rel: str = ""
    folder: str = ""             # last known absolute path

    @property
    def place(self) -> str:
        """filekey.place_of; "" = none."""
        return filekey.place_of(self.volume, self.rel, self.folder)


@dataclass(frozen=True)
class Root:
    folder: str | None           # None = its drive is away
    place: str
    role: str = NORMAL


def spot(path: str) -> Spot:
    """The folder ``path``, which is there now."""
    return Spot(*filekey.volume_of(path), os.path.abspath(path))


# ------------------------------------------------------------------ the settings
def _text(value) -> str:
    return value if isinstance(value, str) and "\0" not in value else ""


def normal(values) -> Spot:
    return Spot(*(_text(values.get(k)) for k in ("rec_volume", "rec_rel", "rec_folder")))


def farming(values) -> Spot:
    """The folder chosen for farming rounds; without a ``place`` they go into the subfolder, as ever."""
    return Spot(*(_text(values.get(k)) for k in (VOLUME, REL, FOLDER)))


def former(values) -> tuple:
    """Those chosen for them before, each once, without the two of now: their recordings stay in the list."""
    out, seen = [], {"", normal(values).place, farming(values).place}
    for row in values.get(WAS) if isinstance(values.get(WAS), (list, tuple)) else ():
        if isinstance(row, (list, tuple)) and len(row) == 3 and all(isinstance(v, str) for v in row):
            one = Spot(*map(_text, row))
            if one.place not in seen:
                seen.add(one.place)
                out.append(one)
    return tuple(out)


def chosen(values, new: Spot | None) -> dict:
    """The settings with ``new`` as the folder for farming rounds, None = the subfolder again. The one it was is kept among the
    former ones."""
    old, new = farming(values), new or Spot()
    was = [s for s in (old, *former(values)) if s.place and s.place != new.place]
    return {VOLUME: new.volume, REL: new.rel, FOLDER: new.folder, WAS: [[s.volume, s.rel, s.folder] for s in was]}


# ------------------------------------------------------------------ which folders go together
def _below(a: Spot, b: Spot):
    """The names that lead from ``b`` to ``a``, () = the same folder, None = ``a`` is not in there. By the volume, and where both are
    there also by the path and by where it really leads: a link or a second letter is no way around. A last path that is another
    drive's by now says nothing."""
    def there(s):
        return bool(s.folder) and os.path.isdir(s.folder) and (not s.volume or filekey.place_at(s.folder) == s.place)
    ways = []
    if a.volume and a.volume.lower() == b.volume.lower():
        ways.append((a.rel, b.rel))
    if there(a) and there(b):
        ways += [(os.path.abspath(a.folder), os.path.abspath(b.folder)), (os.path.realpath(a.folder), os.path.realpath(b.folder))]
    for one, other in ways:
        mine, its = ([p for p in os.path.normcase(os.path.normpath(x or ".")).replace("\\", "/").split("/") if p not in ("", ".")]
                     for x in (one, other))
        if mine[:len(its)] == its:
            return tuple(mine[len(its):])
    return None


def verdict(new: Spot, main: Spot) -> str:
    """May farming rounds go into ``new`` beside the normal folder ``main``? "" = yes. SUB: it is that one or its subfolder, so no
    folder of its own. INSIDE: elsewhere in it – in Clips/ the rounds would be listed as clips. AROUND: the normal one lies in it, and
    called "Farming" its rounds would be offered there once more."""
    way = _below(new, main)
    if way is not None:
        return SUB if way in ((), (os.path.normcase(FARMING_SUB),)) else INSIDE
    return AROUND if _below(main, new) is not None else ""


def main_verdict(new: Spot, farm: Spot) -> str:
    """The other way round, for another normal folder ``new``: SUB = it is the one for farming rounds, which then needs none of its
    own any more."""
    if not farm.place:
        return ""
    way = _below(farm, new)
    if way is not None:
        return INSIDE if way else SUB
    return AROUND if _below(new, farm) is not None else ""


# ------------------------------------------------------------------ the recordings of all of them
def load(root: Root, strict: bool = False) -> list:
    """The index of one folder; its recordings know where they are."""
    recs = load_index(root.folder, strict) if root.folder else []
    if root.role != NORMAL:
        for r in recs:
            r.root = root
    return recs


def merged(lists) -> list:
    """The recordings of several folders in one list, by their start as in an index."""
    lists = [recs for recs in lists if recs]
    return lists[0] if len(lists) == 1 else sorted((r for recs in lists for r in recs), key=lambda r: r.t)


def load_all(roots) -> list:
    return merged([load(root) for root in roots])


def path_of(r, folder: str | None, name: str | None = None) -> str | None:
    """The absolute path of ``name`` (None = the video) of the recording ``r``: in its own folder, or in ``folder``, the normal one."""
    root = getattr(r, "root", None)
    folder = root.folder if root is not None else folder
    name = r.file if name is None else name
    return rel_path(folder, name) if folder and name else None


def place_of(r) -> str:
    """Where ``r`` is, "" = the normal folder: with its start and name that says which entry is meant."""
    root = getattr(r, "root", None)
    return root.place if root is not None else ""


def which(r) -> dict:
    """The same as an argument of the recorder's commands; nothing for the normal folder."""
    place = place_of(r)
    return {"place": place} if place else {}


def moved(srcs, source, recs, folder: str | None) -> dict:
    """{path: where that video is now} of those of a montage's recordings ``srcs`` that are gone from their path: one of ``recs`` with
    the same file name and with the size and the quick fingerprint the montage noted (``source``, project.py). Another file of that
    name is not taken; nor is one the montage could not name either (local_media_path)."""
    from .project import MEDIA_EXTS
    items = source.get("items") if isinstance(source, dict) else None
    base, out = (lambda p: os.path.normcase(os.path.basename(p))), {}
    for src, item in zip(srcs, items if isinstance(items, list) else ()):
        if not isinstance(item, dict) or os.path.exists(src):
            continue
        for path in {p for r in recs if base(r.file) == base(src) for p in [path_of(r, folder)] if p}:
            try:
                if local_media_path(path, MEDIA_EXTS) and os.path.getsize(path) == item.get("size") and filehash.qfp(path) == item.get("qfp"):
                    out[src] = path
                    break
            except OSError:
                continue
    return out
