"""What changed since the version last run (1.8.79): the entries of the version history after that version.

Pure. Since 1.57.115 there are two files (``file_name``): HISTORY.md, a list for users in English, the newest
first ("- **Title 1.8.78** – one sentence"), and HISTORY.de.md, the German original with the development notes.
HISTORY.de.md is a Markdown table whose version rows read "Title 1.8.78 (background …) – one sentence for the
user | …" and are appended in order of release, so everything after the row of the version the user last ran is
news. The card shows the title and that sentence; the background in parentheses (the user's request, a review
item) is never shown – until 1.14 it was, and the user read their own request there. Rows whose first cell names a
file (`app.py`) or a theme carry no version and are skipped. The overview shows the result once, until
"Verstanden" (App._news_seen)."""
from __future__ import annotations

import re

MAX_ROWS = 8          # the overview shows at most this many versions, the newest first
RELEASE_ROWS = 20     # 1.33.4: at most this many versions in a GitHub release's notes
DETAIL_CHARS = 240    # a longer background is cut with an ellipsis
_VERSION = re.compile(r"\b(\d+\.\d+(?:\.\d+)*)\b")
_ITEM = re.compile(r"- \*\*(.+) (\d+\.\d+(?:\.\d+)*)\*\*(?: – (.*))?")     # a line of HISTORY.md


def file_name(lang: str) -> str:
    """1.57.115: the history the program shows in the language ``lang``: German for "de", English for the rest."""
    return "HISTORY.de.md" if lang == "de" else "HISTORY.md"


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
    rows = entries(text)
    at = [i for i, r in enumerate(rows) if r[0] == seen]
    if at:
        fresh = rows[at[-1] + 1:]
    else:
        s = parse_version(seen)
        fresh = [r for r in rows if parse_version(r[0]) > s] if s else []
    return list(reversed(fresh))[:limit]


def load(path: str, seen: str, limit: int = MAX_ROWS) -> list:
    """``news`` of the file at ``path``; [] when it cannot be read."""
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return []
    return news(text, seen, limit)


def release_notes(text: str, version: str, previous: str = "", limit: int = RELEASE_ROWS) -> str:
    """1.33.4: the notes of the GitHub release of ``version`` (.github/workflows/build.yml, job ``release``) – the
    version rows after ``previous`` (the release it replaces) up to ``version``, the newest first, as a Markdown list
    of title and the sentence for the user (never the background in parentheses). Without ``previous`` or when the
    table does not name it: only the row of ``version``. "" when the table has no row for ``version``."""
    rows = entries(text, cut=0)
    at = [i for i, r in enumerate(rows) if r[0] == version]
    if not at:
        return ""
    end = at[-1]
    before = [i for i, r in enumerate(rows[:end]) if r[0] == previous] if previous else []
    start = before[-1] + 1 if before else end
    picked = list(reversed(rows[start:end + 1]))[:limit]
    return "\n".join(f"- **{title} {ver}**" + (f" – {detail}" if detail else "") for ver, title, detail in picked)
