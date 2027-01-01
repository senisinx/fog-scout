"""Map catalog: which image belongs to which in-game map name.

maps.json lists every map with its realm, localized names and the image file
per layout variant. Images that are in the maps folder but not listed in
maps.json are added automatically (file name = map name, folder = realm), so
new maps can be added by just dropping a picture into the folder.

Own pictures live in ``user_maps/`` (gitignored, written by "Kartenbild hinzufügen …"):
a picture with the same relative path as a listed one (any extension) replaces it,
every other picture becomes a map of its own, just like unlisted files in ``maps/``.
"""
from __future__ import annotations

import json
import os
from dataclasses import dataclass, field

from . import i18n
from .i18n import _
from .mapimage import USER_DIR
from .textnorm import (MAIN, alphabet_for, fold, fold_any, model_of, model_of_text, name_chars, name_forms,
                       roman, roman_sign)

IMAGE_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp")
# 1.50 (user: "alles in der entsprechenden Sprache", map names stayed English): map and realm names are *shown* in
# the language of the user interface (maps.json has them in every game language); what is stored – rounds.jsonl,
# recordings, the match with the official data – keeps the English label. UI code -> code in maps.json.
SHOWN_LANG = {"zh": "zh-Hans"}
_SHOWN_LABELS: dict = {}           # English label ("Coal Tower II") -> label in the UI language, of the last catalog


def shown_lang() -> str:
    code = i18n.current()
    return SHOWN_LANG.get(code, code)


def shown(label: str) -> str:
    """A stored English map label ("Coal Tower II", as in rounds.jsonl) in the language of the user interface –
    unknown text unchanged. Before any catalog is loaded, the names come from the program's own maps.json."""
    if not label:
        return label
    if not _SHOWN_LABELS:
        _remember_labels(_listed_maps(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    return _SHOWN_LABELS.get(shown_lang(), {}).get(label, label)


def round_map(label: str) -> str:
    """``shown`` for the map of a round in the statistics: FSC-0047, a round without one is „Unbekannte Map“."""
    return shown(label) if label else _("Unbekannte Map")


def _listed_maps(root: str) -> list:
    try:
        with open(os.path.join(root, "maps.json"), encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return []
    return [MapEntry(id=m["id"], realm=m.get("realm", ""), names=dict(m.get("names", {})),
                     variants={int(k): v for k, v in (m.get("variants") or {"1": None}).items()})
            for m in data.get("maps", []) if m.get("id")]


def known_labels(root: str | None = None) -> list:
    """FSC-0022 (F06): every English label of the maps this program lists – with its layout and, for older rounds,
    without. Only the program's own list: never the name of a picture the user added."""
    out = []
    for m in _listed_maps(root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))):
        out += [m.name] + [m.label(v) for v in sorted(m.variants)]
    return out


def _remember_labels(maps) -> None:
    """English label -> label in each language, for ``shown`` (every layout, and the name without its number)."""
    _SHOWN_LABELS.clear()
    for m in maps:
        for v in sorted(m.variants) or [1]:
            for code in set(m.names) | {"en"}:
                names = _SHOWN_LABELS.setdefault(code, {})
                n = m.names.get(code) or m.name
                names.setdefault(m.label(v), f"{n} {roman(v)}" if len(m.variants) > 1 else n)
                if v == 1 and len(m.variants) > 1:
                    names.setdefault(m.name, n)        # older rounds and the official data: no number


@dataclass
class MapEntry:
    id: str
    realm: str
    names: dict                      # lang -> display name
    variants: dict                   # int -> relative image path or None
    realm_names: dict = field(default_factory=dict)
    aliases: list = field(default_factory=list)
    custom: bool = False
    # 1.57.51: variant -> the picture maps.json names for it, also while it is not supplied yet (a new map such as
    # Hartshorne Mall): an own picture under that name (user_maps/) fills the variant – own_stem
    planned: dict = field(default_factory=dict)

    @property
    def name(self) -> str:
        return self.names.get("en") or next(iter(self.names.values()))

    def label(self, variant: int = 1) -> str:
        """The English label – what is stored (rounds, recordings) and matched with the official data."""
        n = self.name
        if len(self.variants) > 1:
            n = f"{n} {roman(variant)}"
        return n

    @property
    def title(self) -> str:
        """1.50: the name in the language of the user interface (English when maps.json has none)."""
        return self.names.get(shown_lang()) or self.name

    def shown_label(self, variant: int = 1) -> str:
        """``label`` in the language of the user interface – for everything the user reads."""
        n = self.title
        if len(self.variants) > 1:
            n = f"{n} {roman(variant)}"
        return n

    @property
    def realm_title(self) -> str:
        names = self.realm_names or {}
        return names.get(shown_lang()) or names.get("en") or next(iter(names.values()), "") or self.realm or ""

    def image_for(self, variant: int):
        """(relative path, variant actually shown). Falls back to variant 1."""
        p = self.variants.get(variant)
        if p:
            return p, variant
        for v in sorted(self.variants):
            if self.variants[v]:
                return self.variants[v], v
        return None, variant


@dataclass
class Hypothesis:
    map_id: str
    variant: int
    lang: str
    name_key: str          # folded map-name string
    realm_keys: tuple      # folded realm strings allowed together with this name
    model: str = MAIN      # 1.49: the recognition model that reads this language (ocr.MODEL_FILES)


SHARED = {"es-MX": "es"}           # maps.json lists a Mexican name only where it differs from the Spanish one


def _with_shared(names: dict) -> dict:
    """``names`` with the Spanish name for Mexican Spanish where it has none of its own (2.0: with Mexican Spanish
    alone ticked, 32 of the 46 maps had no name to compare the banner with)."""
    return {**{code: names[base] for code, base in SHARED.items() if base in names}, **names}


MAX_ALIAS, MAX_ALIASES = 60, 30      # characters of an own banner text, texts per map


class Catalog:
    def __init__(self, root: str, languages=("en", "de"), aliases=None, data_dir: str | None = None):
        """``aliases``: the user's own assignments {map_id: [banner text, ...]} (settings.json),
        added to the aliases from maps.json. ``data_dir`` (1.30.1): where the user's own pictures (user_maps/) are –
        the program folder when not given."""
        self.root = root
        self.maps_dir = os.path.join(root, "maps")
        self.user_dir = os.path.join(data_dir or root, USER_DIR)
        self.languages = [l for l in languages] or ["en"]
        self.maps: dict[str, MapEntry] = {}
        self.realms: dict[str, dict] = {}
        self._load()
        self.own_aliases = aliases if isinstance(aliases, dict) else {}
        for mid, texts in self.own_aliases.items():
            m = self.maps.get(mid)
            if m:
                own = [t for t in texts if isinstance(t, str) and len(t) <= MAX_ALIAS] if isinstance(texts, list) else []
                # CR-006: any script; 1.57.174: bounded – each one is reckoned with for every look at a banner
                m.aliases.extend(t for t in own[:MAX_ALIASES] if fold_any(t) and t not in m.aliases)
        self._build_hypotheses()
        _remember_labels(self.maps.values())

    # ------------------------------------------------------------------ load
    def _load(self):
        path = os.path.join(self.root, "maps.json")
        data = {"realms": {}, "maps": []}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        self.realms = data.get("realms", {})
        used = set()
        own = {_stem_key(rel): os.path.join(self.user_dir, rel) for rel in _pictures(self.user_dir)}
        for m in data.get("maps", []):
            variants, planned = {}, {}
            for k, v in (m.get("variants") or {"1": None}).items():
                if v:
                    planned[int(k)] = v
                    stem = _stem_key(v)
                    if stem in own:                   # own picture replaces the supplied one
                        used.add(stem)
                        v = own[stem]
                    elif not os.path.exists(os.path.join(self.maps_dir, v)):
                        v = None
                    else:
                        used.add(stem)
                variants[int(k)] = v
            realm = m.get("realm", "")
            entry = MapEntry(
                id=m["id"], realm=realm, names=_with_shared(m.get("names", {})), variants=variants,
                realm_names=_with_shared(self.realms.get(realm, {"en": realm})),
                aliases=list(m.get("aliases", [])), planned=planned,
            )
            self.maps[entry.id] = entry
        # images nobody listed -> custom maps (file name = map name); an own picture with the
        # same path (any extension) replaces a supplied one
        custom_ids = {}                               # stem -> id of a supplied unlisted picture
        for base in (self.maps_dir, self.user_dir):
            for rel in _pictures(base):
                stem = _stem_key(rel)
                if stem in used:
                    continue
                path = rel.replace("\\", "/") if base == self.maps_dir else os.path.join(base, rel)
                if base == self.user_dir and stem in custom_ids:
                    self.maps[custom_ids[stem]].variants[1] = path     # own picture replaces it, same id
                    continue
                folder = os.path.dirname(rel).replace("\\", "/").split("/")[-1]
                realm_key = self._known_realm(folder)
                mid = "custom:" + rel.replace("\\", "/")
                if base == self.maps_dir:
                    custom_ids[stem] = mid
                elif mid in self.maps:
                    mid = "custom:user/" + rel.replace("\\", "/")
                self.maps[mid] = MapEntry(
                    id=mid, realm=realm_key or folder, names={"en": os.path.splitext(os.path.basename(rel))[0]},
                    variants={1: path},
                    # only a folder named like a real realm constrains the realm line
                    realm_names=dict(self.realms[realm_key]) if realm_key else {}, custom=True,
                )

    def _known_realm(self, folder: str):
        f = fold(folder)
        if not f:
            return None
        for key, names in self.realms.items():
            if f == fold(key) or any(f == fold(n) for n in names.values()):
                return key
        return None

    def is_own(self, map_id: str, variant: int = 1) -> bool:
        """Is the picture shown for this map one of the user's own (user_maps/)?"""
        path, _ = self.image_path(map_id, variant)
        return bool(path) and os.path.normcase(os.path.abspath(path)).startswith(
            os.path.normcase(os.path.abspath(self.user_dir)) + os.sep)

    def own_stem(self, map_id: str, variant: int = 1):
        """Relative path (no extension) an own picture for this map must have to replace it."""
        m = self.maps.get(map_id)
        if not m:
            return None
        v = m.variants.get(variant) or m.planned.get(variant) or ""     # 1.57.51: also a picture not supplied yet
        if not v:
            return None
        if os.path.isabs(v):
            return os.path.splitext(os.path.relpath(v, self.user_dir))[0].replace("\\", "/")
        return os.path.splitext(v)[0].replace("\\", "/")

    # ----------------------------------------------------------- hypotheses
    def _build_hypotheses(self):
        hyps = []
        main_langs = [l for l in self.languages if model_of(l) == MAIN]      # custom maps and aliases: main model
        for m in self.maps.values():
            langs = [l for l in self.languages if l in m.names]
            if m.custom or not langs:
                langs = list(m.names)[:1]
            multi = len(m.variants) > 1
            for lang in langs:
                model = MAIN if m.custom else model_of(lang)
                if m.custom:
                    # file name is language-neutral: accept the realm in any enabled language
                    realm_keys = tuple(dict.fromkeys(
                        fold_any(r) for l in main_langs for r in name_forms(m.realm_names.get(l, ""), l)
                        if fold_any(r)))
                else:
                    realm = m.realm_names.get(lang) or m.realm_names.get("en") or m.realm
                    realm_keys = tuple(dict.fromkeys(fold_any(r) for r in name_forms(realm, lang) if fold_any(r)))
                for form in name_forms(m.names[lang], lang):
                    for v in sorted(m.variants):
                        texts = []
                        if not multi:
                            texts = [form]
                        elif v == 1:
                            texts = [form, f"{form} {roman(1)}"]
                        else:
                            texts = [f"{form} {roman(v)}"]
                        for t in texts:
                            k = fold_any(t)
                            if k:
                                hyps.append(Hypothesis(m.id, v, lang, k, realm_keys, model))
                        if multi and model != MAIN and roman_sign(v) and fold_any(form):
                            hyps.append(Hypothesis(m.id, v, lang, fold_any(form) + roman_sign(v), realm_keys, model))
            for alias in m.aliases:
                # CR-006: an alias in another script is read by that script's model, with its languages' realms
                k = fold_any(alias)
                model = model_of_text(k)
                langs = [l for l in self.languages if model_of(l) == model] or main_langs
                all_realms = tuple(dict.fromkeys(
                    fold_any(r) for l in langs for r in name_forms(m.realm_names.get(l, ""), l) if fold_any(r)))
                if k:
                    hyps.append(Hypothesis(m.id, 1, "alias", k, all_realms, model))
        self.hypotheses = hyps
        # 1.49: per recognition model its names, realms and the symbols they are made of (ocr.alphabet_for – with
        # Latin languages alone exactly A-Z0-9, as before)
        self.models = [MAIN] + sorted({h.model for h in hyps} - {MAIN})
        self.by_model = {}
        for model in self.models:
            own = [h for h in hyps if h.model == model]
            names = sorted({h.name_key for h in own})
            realms = sorted({r for h in own for r in h.realm_keys})
            self.by_model[model] = (names, realms, alphabet_for(names + realms))
        self.name_strings, self.realm_strings, self.alphabet = self.by_model[MAIN]

    # --------------------------------------------------------------- helpers
    def image_path(self, map_id: str, variant: int = 1):
        m = self.maps.get(map_id)
        if not m:
            return None, variant
        rel, shown = m.image_for(variant)
        return (os.path.join(self.maps_dir, rel) if rel else None), shown

    # ----------------------------------------------------- user assignments
    MIN_ALIAS = 4                    # letters/digits a banner text needs to be assigned to a map

    def alias_problem(self, text: str, map_id: str) -> str | None:
        """Why ``text`` cannot become an alias of ``map_id`` (None = fine)."""
        k = fold_any(text)                                    # CR-006: a name in any script
        if name_chars(k) < self.MIN_ALIAS:
            return _("Der gelesene Text ist zu kurz.")
        if map_id not in self.maps:
            return _("Unbekannte Map.")
        if len(text) > MAX_ALIAS:                             # 1.57.174: said "saved", and never recognised
            return _("Der gelesene Text ist zu lang.")
        if text not in (self.own_aliases.get(map_id) or ()) and len(self.own_aliases.get(map_id) or ()) >= MAX_ALIASES:
            return _("Diese Map hat schon {n} eigene Zuordnungen.", n=MAX_ALIASES)
        other = {h.map_id for h in self.hypotheses if h.name_key == k} - {map_id}
        if other:
            return _("„{text}“ ist schon der Name von {map}.", text=text, map=self.maps[sorted(other)[0]].name)
        return None

    def suggest(self, name_text: str, realm_text: str = "") -> str | None:
        """Best guess for a banner that matched no map: similar name, realm read as well.
        Only a preselection for the user – never used for detection."""
        import difflib
        n, r = fold_any(name_text), fold_any(realm_text)            # CR-006: names in every script
        best, best_score = None, 0.0
        for m in self.maps.values():
            if m.custom:
                continue
            ns = max((difflib.SequenceMatcher(None, n, fold_any(x)).ratio()
                      for x in list(m.names.values()) + m.aliases), default=0.0)
            rs = max((difflib.SequenceMatcher(None, r, fold_any(x)).ratio() for x in m.realm_names.values()),
                     default=0.0) if r else 0.0
            score = ns + 0.5 * rs
            if score > best_score:
                best, best_score = m.id, score
        return best

    def sorted_entries(self):
        return sorted(self.maps.values(), key=lambda m: (m.realm_title.lower(), m.title.lower()))

    def realm_display(self, m: MapEntry) -> str:
        return m.realm_title

    def search(self, query: str):
        """Maps whose (any language) name or realm contains the query."""
        q = fold_any(query)                   # 1.50: also Cyrillic, Chinese, Japanese, Korean
        res = []
        for m in self.sorted_entries():
            keys = ([fold_any(n) for n in m.names.values()] + [fold_any(r) for r in m.realm_names.values()]
                    + [fold_any(a) for a in m.aliases])
            if not q or any(q in k for k in keys):
                res.append(m)
        return res


def _stem_key(rel: str) -> str:
    return os.path.normcase(os.path.normpath(os.path.splitext(rel)[0]))


def _pictures(base: str):
    """Relative paths of all pictures below ``base`` (sorted, stable)."""
    out = []
    if os.path.isdir(base):
        for dirpath, dirs, files in os.walk(base):
            dirs.sort()
            for f in sorted(files):
                if f.lower().endswith(IMAGE_EXT):
                    out.append(os.path.relpath(os.path.join(dirpath, f), base))
    return out
