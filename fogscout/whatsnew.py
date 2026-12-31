"""What changed since the version last run (1.8.79): the entries of the version history after that version.

Pure. Since 1.57.115 there are two files (``file_name``): HISTORY.md, a list for users in English, the newest
first ("- **Title 1.8.78** – one sentence"), and HISTORY.de.md, the German original with the development notes.
HISTORY.de.md is a Markdown table whose version rows read "Title 1.8.78 (background …) – one sentence for the
user | …" and are appended in order of release, so everything after the row of the version the user last ran is
news. The list shows the title and that sentence; the background in parentheses (the user's request, a review
item) is never shown – until 1.14 it was, and the user read their own request there. Rows whose first cell names a
file (`app.py`) or a theme carry no version and are skipped. "Frühere Versionen" shows them (``earlier``).

1.57.124 (user: "mach die Notizen in allen sieben Sprachen"): the other five languages have a list of their own,
HISTORY.<code>.md in the form of HISTORY.md, translated from ``LANG_FROM`` on; a version older than that comes from
the English list (``rows`` fills it in). Every new version needs its line in all of them
(tests/test_whatsnew.py).

From 1.65 on a release has one short note of its own, news/<version>.md, with a section per language (news/README.md).
The window "Was ist neu" (qt_news) shows it once after the update – its first points as tiles, each with a button to where
that is (``PLACES``) –, and the page of the GitHub release is made of it (``release_page``, tools/release_notes.py)."""
from __future__ import annotations

import os
import re
from dataclasses import dataclass, field


def N_(text: str) -> str:
    """i18n.N_ – the release job has this file without the rest of the program."""
    return text


EARLIER = 30          # "Frühere Versionen" shows at most this many
_VERSION = re.compile(r"\b(\d+\.\d+(?:\.\d+)*)\b")
_ITEM = re.compile(r"- \*\*(.+) (\d+\.\d+(?:\.\d+)*)\*\*(?: – (.*))?")     # a line of HISTORY.md
LANGS = ("it", "ru", "zh", "ja", "ko")    # 1.57.124: a list of their own (HISTORY.<code>.md)
LANG_FROM = "1.57.90"                     # … translated from this version on; older ones in English
ENGLISH = "HISTORY.md"
NEWS = "news"                             # the folder of the releases' notes
NEWS_FROM = "1.65"                        # from this version on every release has one
LAST_WITHOUT = "1.64"                     # the last release before
NAMES = {"en": "English", "de": "Deutsch", "it": "Italiano", "ru": "Русский", "zh": "简体中文", "ja": "日本語",
         "ko": "한국어"}                    # the order of the sections and of the release's page
POINTS = 10                               # eight, two more for what has to be said (news/README.md)
POINT_CHARS = 200
HEAD_CHARS = 90
TILES = 4                                 # so many points at most are a tile
# what a tile may lead to (App._news_go): its sign (qt_icons) and the words on its button
PLACES = {"rec": ("video", N_("Einrichten")), "obs": ("link", N_("Verbinden")), "match": ("download", N_("Einrichten")),
          "calc": ("grid", N_("Öffnen")), "stats": ("star", N_("Ansehen")), "maps": ("grid", N_("Öffnen")),
          "overlay": ("spark", N_("Öffnen")), "duel": ("star", N_("Öffnen")), "timers": ("bell", N_("Öffnen")),
          "recordings": ("video", N_("Öffnen")), "server": ("globe", N_("Öffnen")), "settings": ("sliders", N_("Öffnen"))}
_TILE = re.compile(r"\*\*(.+?)\*\* – (.+)")
_INTERNAL = re.compile(r"#\d|\bPR\b|\b(?:FSC|FTR|FOG)-\d|\w\.(?:py|md|json|jsonl|js|yml|txt)\b")


@dataclass
class Tile:
    place: str
    title: str
    text: str


@dataclass
class Release:
    version: str
    headline: str
    tiles: list = field(default_factory=list)
    rest: list = field(default_factory=list)            # the points that are no tile


def file_name(lang: str) -> str:
    """The history the program shows in the language ``lang``: German for "de" (1.57.115), its own list for the
    languages of ``LANGS`` (1.57.124), English for the rest."""
    if lang == "de":
        return "HISTORY.de.md"
    return f"HISTORY.{lang}.md" if lang in LANGS else ENGLISH


def parse_version(text) -> tuple:
    """"1.8.79" → (1, 8, 79); anything else → ()."""
    try:
        return tuple(int(p) for p in str(text).strip().split("."))
    except ValueError:
        return ()


def entries(text: str) -> list:
    """[(version, title, detail)] of every version in ``text``, the oldest first (the German table as it is, the
    English list turned round)."""
    items = [m for m in map(_ITEM.fullmatch, text.splitlines()) if m]
    if items:
        return [(m[2], m[1], m[3] or "") for m in reversed(items)]
    out = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = line.split("|")
        head = cells[1].strip() if len(cells) > 2 else ""
        if not head or head.startswith("`") or set(head) <= set("-: "):
            continue
        title, _sep, rest = head.partition(" (")
        found = _VERSION.findall(title)
        if not found:
            continue
        version = found[-1]
        title = title[:title.rfind(version)].strip(" –-")
        detail = _after_parentheses(rest) if _sep else ""
        out.append((version, title or version, detail))
    return out


def _after_parentheses(rest: str) -> str:
    """``rest`` begins inside the background's parentheses: the text after their closing one (the user's sentence),
    without the dash that joins it. Nested parentheses in the background count; without a closing one: ""."""
    depth = 1
    for i, ch in enumerate(rest):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return rest[i + 1:].strip().lstrip("–-:").strip()
    return ""


def merged(own: str, english: str) -> list:
    """1.57.124: the rows of a translated list (``own``) with every version it lacks taken from the English list,
    the oldest first – the versions and their order are the English list's."""
    mine = {v: (v, t, d) for v, t, d in entries(own)}
    return [mine.get(v, (v, t, d)) for v, t, d in entries(english)]


def rows(root: str, lang: str) -> list:
    """The history of ``file_name(lang)`` in ``root``, the oldest first; [] when it cannot be read. A translated list
    (HISTORY.<code>.md of ``LANGS``) is filled in from HISTORY.md; without that, it is shown as it is."""
    def read(name):
        with open(os.path.join(root, name), encoding="utf-8") as fh:
            return fh.read()
    try:
        text = read(file_name(lang))
    except OSError:
        return []
    if lang in LANGS:
        try:
            return merged(text, read(ENGLISH))
        except OSError:
            pass
    return entries(text)


def points(text: str) -> dict:
    """{language: [point]} of a release's note: "## de", below it one "- …" per point."""
    out, lang = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            lang = line[3:].strip()
            out.setdefault(lang, [])
        elif line.startswith("- ") and lang is not None:
            out[lang].append(line[2:].strip())
    return out


def headlines(text: str) -> dict:
    """{language: headline} of a release's note: "### …" in its section."""
    out, lang = {}, None
    for line in text.splitlines():
        if line.startswith("## "):
            lang = line[3:].strip()
        elif line.startswith("### ") and lang is not None:
            out.setdefault(lang, line[4:].strip())
    return out


def places(text: str) -> list:
    """Where the first points of the note lead to: "tiles: rec, obs" above the first language."""
    for line in text.splitlines():
        if line.startswith("## "):
            break
        if line.startswith("tiles:"):
            return [p.strip() for p in line[6:].split(",") if p.strip()]
    return []


def plain(point: str) -> str:
    return point.replace("**", "")


def problems(text: str) -> list:
    """What is wrong with a release's note, in words; [] = it can go out."""
    found, out = points(text), []
    if list(found) != list(NAMES):
        out.append(f"languages: {', '.join(found) or 'none'} – wanted, in this order: {', '.join(NAMES)}")
    counts = {code: len(p) for code, p in found.items()}
    if len(set(counts.values())) > 1:
        out.append("not the same number of points: " + ", ".join(f"{c} {n}" for c, n in counts.items()))
    heads, spots = headlines(text), places(text)
    out += [f"{code}: no headline (### …), or one longer than {HEAD_CHARS} characters" for code in found
            if not 1 <= len(heads.get(code, "")) <= HEAD_CHARS]
    out += [f"tiles: unknown place: {p}" for p in spots if p not in PLACES]
    if len(spots) > TILES:
        out.append(f"tiles: {len(spots)} – wanted: at most {TILES}")
    for code, own in found.items():
        bold = [_TILE.fullmatch(p) is not None for p in own]
        if bold != [i < len(spots) for i in range(len(own))] or any("**" in p for p, b in zip(own, bold) if not b):
            out.append(f"{code}: the first {len(spots)} points, and only they, are tiles: **Title** – sentence")
        if not 1 <= len(own) <= POINTS:
            out.append(f"{code}: {len(own)} points – wanted: 1 to {POINTS}")
        out += [f"{code}: longer than {POINT_CHARS} characters: {p}" for p in own if len(p) > POINT_CHARS]
        out += [f"{code}: names a file, a task or a pull request: {p}" for p in own if _INTERNAL.search(p)]
        out += [f"{code}: an empty or doubled point" for _ in range(len(own) - len({p for p in own if p}))]
    return out


def note(folder: str, version: str) -> str:
    """The text of news/<version>.md in ``folder``; "" without one."""
    if not parse_version(version):
        return ""
    try:
        with open(os.path.join(folder, NEWS, f"{version}.md"), encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        return ""


def release(text: str, version: str, lang: str) -> Release | None:
    """The note ``text`` of ``version`` for the window, in English where ``lang`` has none; None: there is nothing in it."""
    found, heads = points(text), headlines(text)
    code = lang if found.get(lang) else "en"
    own, spots = found.get(code) or [], places(text)
    if not own:
        return None
    tiles, rest = [], []
    for i, point in enumerate(own):
        m = _TILE.fullmatch(point)
        if m and i < len(spots) and spots[i] in PLACES:
            tiles.append(Tile(spots[i], m[1], m[2]))
        else:
            rest.append(plain(point))
    return Release(version, heads.get(code) or version, tiles, rest)


def versions(root: str) -> list:
    """The versions that have a note, the newest first."""
    try:
        names = [f[:-3] for f in os.listdir(os.path.join(root, NEWS)) if f.endswith(".md")]
    except OSError:
        return []
    return sorted((v for v in names if parse_version(v)), key=parse_version, reverse=True)


def newest(root: str, lang: str, upto: str) -> Release | None:
    """The latest release up to the version ``upto`` that has a note."""
    for version in versions(root):
        if parse_version(version) <= parse_version(upto):
            return release(note(root, version), version, lang)
    return None


def earlier(root: str, lang: str, version: str, limit: int = EARLIER) -> list:
    """[(version, title, detail)] of the versions before ``version``, the newest first: a release with a note shows its points,
    one a line. Between two of them the list has the steps on the way – the note tells the same, so they are left out."""
    before, last, out = parse_version(version), parse_version(LAST_WITHOUT), []
    for v, title, detail in reversed(rows(root, lang)):
        if parse_version(v) >= before:
            continue
        r = release(note(root, v), v, lang)
        if r is not None:
            out.append((v, r.headline, "\n".join([f"• {t.title} – {t.text}" for t in r.tiles] + [f"• {p}" for p in r.rest])))
        elif parse_version(v) <= last:
            out.append((v, title, detail.replace("`", "")))
    return out[:limit]


def _section(headline, own) -> str:
    return (f"### {headline}\n\n" if headline else "") + "\n".join(f"- {p}" for p in own)


def release_page(text: str) -> str:
    """The note on the page of the GitHub release: English open, every other language to unfold."""
    found = points(text)
    heads = headlines(text)
    parts = [_section(heads.get("en"), found.get("en", ()))]
    for code, name in NAMES.items():
        if code != "en" and found.get(code):
            parts.append(f"<details><summary>{name}</summary>\n\n" + _section(heads.get(code), found[code]) + "\n\n</details>")
    return "\n\n".join(parts)
