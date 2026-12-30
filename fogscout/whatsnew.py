"""What changed since the version last run (1.8.79): the entries of the version history after that version.

Pure. Since 1.57.115 there are two files (``file_name``): HISTORY.md, a list for users in English, the newest
first ("- **Title 1.8.78** – one sentence"), and HISTORY.de.md, the German original with the development notes.
HISTORY.de.md is a Markdown table whose version rows read "Title 1.8.78 (background …) – one sentence for the
user | …" and are appended in order of release, so everything after the row of the version the user last ran is
news. The card shows the title and that sentence; the background in parentheses (the user's request, a review
item) is never shown – until 1.14 it was, and the user read their own request there. Rows whose first cell names a
file (`app.py`) or a theme carry no version and are skipped. The overview shows the result once, until
"Verstanden" (App._news_seen).

1.57.124 (user: "mach die Notizen in allen sieben Sprachen"): the other five languages have a list of their own,
HISTORY.<code>.md in the form of HISTORY.md, translated from ``LANG_FROM`` on; a version older than that comes from
the English list (``load`` fills it in). Every new version needs its line in all of them
(tests/test_whatsnew.py).

From 1.65 on a release has one short note of its own, news/<version>.md, with a section per language (news/README.md).
The card shows its points under the version's title in place of the sentence, and the page of the GitHub release is made
of it (``release_page``, tools/release_notes.py)."""
from __future__ import annotations

import os
import re

MAX_ROWS = 8          # the overview shows at most this many versions, the newest first
CARD_POINTS = 20      # … and stops before the release whose points would make more than this many
DETAIL_CHARS = 240    # a longer background is cut with an ellipsis
_VERSION = re.compile(r"\b(\d+\.\d+(?:\.\d+)*)\b")
_ITEM = re.compile(r"- \*\*(.+) (\d+\.\d+(?:\.\d+)*)\*\*(?: – (.*))?")     # a line of HISTORY.md
LANGS = ("it", "ru", "zh", "ja", "ko")    # 1.57.124: a list of their own (HISTORY.<code>.md)
LANG_FROM = "1.57.90"                     # … translated from this version on; older ones in English
ENGLISH = "HISTORY.md"
NEWS = "news"                             # the folder of the releases' notes
NEWS_FROM = "1.65"                        # from this version on every release has one
NAMES = {"en": "English", "de": "Deutsch", "it": "Italiano", "ru": "Русский", "zh": "简体中文", "ja": "日本語",
         "ko": "한국어"}                    # the order of the sections and of the release's page
POINTS = 10                               # eight, two more for what has to be said (news/README.md)
POINT_CHARS = 200
_INTERNAL = re.compile(r"#\d|\bPR\b|\b(?:FSC|FTR|FOG)-\d|\w\.(?:py|md|json|jsonl|js|yml|txt)\b")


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


def entries(text: str, cut: int = DETAIL_CHARS) -> list:
    """[(version, title, detail)] of every version in ``text``, the oldest first (the German table as it is, the
    English list turned round); ``detail`` cut at ``cut`` characters (0 = whole)."""
    items = [m for m in map(_ITEM.fullmatch, text.splitlines()) if m]
    if items:
        return [(m[2], m[1], _cut(m[3] or "", cut)) for m in reversed(items)]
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
        out.append((version, title or version, _cut(detail, cut)))
    return out


def _cut(detail: str, cut: int) -> str:
    return detail[:cut - 1].rstrip() + "…" if cut and len(detail) > cut else detail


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


def news(text: str, seen: str, limit: int = MAX_ROWS) -> list:
    """The version rows after ``seen`` (the version last run), the newest first, at most ``limit``. A version the
    table does not name (its row was skipped) falls back to the numbers: every row newer than it."""
    return _news(entries(text), seen, limit)


def merged(own: str, english: str) -> list:
    """1.57.124: the rows of a translated list (``own``) with every version it lacks taken from the English list,
    the oldest first – the versions and their order are the English list's."""
    mine = {v: (v, t, d) for v, t, d in entries(own)}
    return [mine.get(v, (v, t, d)) for v, t, d in entries(english)]


def _news(rows: list, seen: str, limit: int) -> list:
    at = [i for i, r in enumerate(rows) if r[0] == seen]
    if at:
        fresh = rows[at[-1] + 1:]
    else:
        s = parse_version(seen)
        fresh = [r for r in rows if parse_version(r[0]) > s] if s else []
    return list(reversed(fresh))[:limit]


def load(path: str, seen: str, limit: int = MAX_ROWS) -> list:
    """``news`` of the file at ``path``; [] when it cannot be read. A translated list (HISTORY.<code>.md of
    ``LANGS``) is filled in from HISTORY.md next to it; without that, it is shown as it is. A release with a note of
    its own (news/ next to it) shows that one's points."""
    name, folder = os.path.basename(path), os.path.dirname(path)
    return _with_points(_load(path, seen, limit), folder, next((c for c in NAMES if file_name(c) == name), "en"))


def _load(path: str, seen: str, limit: int) -> list:
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return []
    if os.path.basename(path) in {file_name(c) for c in LANGS}:
        try:
            with open(os.path.join(os.path.dirname(path), ENGLISH), encoding="utf-8") as fh:
                return _news(merged(text, fh.read()), seen, limit)
        except OSError:
            pass
    return news(text, seen, limit)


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


def problems(text: str) -> list:
    """What is wrong with a release's note, in words; [] = it can go out."""
    found, out = points(text), []
    if list(found) != list(NAMES):
        out.append(f"languages: {', '.join(found) or 'none'} – wanted, in this order: {', '.join(NAMES)}")
    counts = {code: len(p) for code, p in found.items()}
    if len(set(counts.values())) > 1:
        out.append("not the same number of points: " + ", ".join(f"{c} {n}" for c, n in counts.items()))
    for code, own in found.items():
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


def _with_points(rows: list, folder: str, lang: str) -> list:
    """The card's rows, newest first: a version with a note of its own shows its points, one a line. The newest release
    is always whole; what no longer fits (``CARD_POINTS``) is left out release by release."""
    out, lines = [], 0
    for version, title, detail in rows:
        found = points(note(folder, version))
        own = found.get(lang) or found.get("en") or []
        lines += len(own)
        if out and lines > CARD_POINTS:
            break
        out.append((version, title, "\n".join(f"• {p}" for p in own) or detail))
    return out


def release_page(text: str) -> str:
    """The note on the page of the GitHub release: English open, every other language to unfold."""
    found = points(text)
    parts = ["\n".join(f"- {p}" for p in found.get("en", ()))]
    for code, name in NAMES.items():
        if code != "en" and found.get(code):
            parts.append(f"<details><summary>{name}</summary>\n\n" + "\n".join(f"- {p}" for p in found[code])
                         + "\n\n</details>")
    return "\n\n".join(parts)
