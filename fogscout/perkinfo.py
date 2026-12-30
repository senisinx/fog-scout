"""What is known about every perk of the game, whether the calculator can work with it or not (pure).

``perkdata.json`` → ``catalogue`` puts each perk in exactly one class: "calculated" (it has values in the lists the
calculator reads), "open" (it acts on a time or a speed, but no honest number can be given) or "none" (it has nothing
to do with one); the last two with a reason. The words are apart from it, one file per language in
``fogscout/perktexts``: a sentence on what each perk does (our own words, none of the wiki's), the reasons, and the
perk's name where it is documented in that language. They are read when somebody asks for them the first time, not at
the start of the program. A language, a file or an entry that is missing falls back to English.

Two perks that are the same under two names (a licence that ended: "Decisive Strike" and "Will to Live") share class
and sentence (``same``)."""
from __future__ import annotations

import json
import os
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.join(HERE, "perktexts")
FALLBACK = "en"
CLASSES = ("calculated", "open", "none")
REASONS = {        # every reason belongs to one class; the words are in the language files ("reasons")
    "open": ("block", "combine", "instant", "item", "norow", "situation", "skillcheck"),
    "none": ("attack", "aura", "escape", "loot", "object", "stealth", "status", "terror", "unused"),
}


@lru_cache(maxsize=1)
def catalogue() -> dict:
    """{perk: {"side", "patch", "class", "reason"?, "same"?, "unused"?}} – {} when the file cannot be read."""
    try:
        with open(os.path.join(HERE, "perkdata.json"), encoding="utf-8") as fh:
            found = json.load(fh).get("catalogue", {})
    except (OSError, ValueError, AttributeError):
        return {}
    return found if isinstance(found, dict) else {}


@lru_cache(maxsize=None)
def texts(lang: str) -> dict:
    """{"names", "effects", "reasons"} of one language, empty ones when there is no such file."""
    empty = {"names": {}, "effects": {}, "reasons": {}}
    if not lang.isalpha():                                 # a language code, never a path
        return empty
    try:
        with open(os.path.join(FOLDER, lang + ".json"), encoding="utf-8") as fh:
            raw = json.load(fh)
        return {k: dict(raw.get(k) or {}) for k in empty}
    except (OSError, ValueError, TypeError, AttributeError):
        return empty


def names(side: str) -> list:
    """The perks of a side ("S" / "K") that are in the game, sorted."""
    return sorted((n for n, e in catalogue().items() if e.get("side") == side and not e.get("unused")), key=str.lower)


def origin(name: str) -> str:
    """The perk whose class and words count for ``name``: itself, or the one it is the same as."""
    return catalogue().get(name, {}).get("same") or name


def twins(name: str) -> list:
    """The other names the game has for the same perk (Gaining Steam: Batteries Included), [] for most."""
    return [n for n, e in catalogue().items() if n != name and origin(n) == origin(name)]


def _word(part: str, key: str, lang: str) -> str:
    return str(texts(lang)[part].get(key) or texts(FALLBACK)[part].get(key) or "")


def title(name: str, lang: str) -> str:
    """The perk's documented name in ``lang``, its English one where none is documented."""
    return str(texts(lang)["names"].get(name) or name)


def effect(name: str, lang: str) -> str:
    """One sentence on what the perk does (highest tier), "" for an unknown perk."""
    return _word("effects", origin(name), lang)


def reason(name: str, lang: str) -> str:
    """Why the calculator has no number for the perk, "" when it has one (or for an unknown perk)."""
    code = catalogue().get(name, {}).get("reason", "")
    return _word("reasons", code, lang) if code else ""
