"""FSC-0044: the README is short (nobody read 280 KB); the long texts are the manual in docs/. It stays short, its links
lead somewhere, both languages say the same, and what protects users and author stays in the README itself."""
import os
import re
import urllib.parse

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READMES = ("README.md", "README.de.md")
DOCS = READMES + ("docs/MANUAL.md", "docs/HANDBUCH.de.md")
MAX_BYTES = 15 * 1024
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")

LEGAL = {
    "README.md": (
        "Unofficial fan tool – use at your own risk.",
        "not affiliated with Behaviour Interactive or Epic Games (Easy Anti-Cheat) and is not approved by them",
        "no guarantee against warnings or bans", "without warranty and without liability",
        "[`LICENSE`](LICENSE) (all rights reserved)", "There is no official approval for map overlays",
        "does not access the game process", "with the names beside them", "both are off by default",
        "more likely to count as an advantage than the map",
        "as a reason for a permanent ban ([Game Bans](https://support.deadbydaylight.com/hc/en-us/articles/45521322753428-Game-Bans))",
        "We know of no official approval for map overlays, and Fog Scout is not approved. The decision is Behaviour's.",
        "Tournaments and leagues have their own rules",
        "only if you choose regions does Fog Scout change the Windows hosts file", "https://deadbydaylight.com/eula/",
        "everyone in the call must agree", "Dead by Daylight is a trademark of Behaviour Interactive",
        "used with permission from Hens. The permission covers Fog Scout only", "Apache License 2.0",
        "https://deadbydaylight.wiki.gg", "all rights are theirs", "[`PRIVACY.md`](PRIVACY.md)", "[`SECURITY.md`](SECURITY.md)",
        "[`THIRD_PARTY.md`](THIRD_PARTY.md)"),
    "README.de.md": (
        "Inoffizielles Fan-Tool – Nutzung auf eigene Gefahr.",
        "nicht mit Behaviour Interactive oder Epic Games (Easy Anti-Cheat) verbunden und von ihnen nicht genehmigt",
        "keine Garantie gegen Verwarnungen oder Sperren", "ohne Gewähr und ohne Haftung",
        "[`LICENSE`](LICENSE) (alle Rechte vorbehalten)", "Eine offizielle Freigabe für Map-Overlays gibt es nicht",
        "greift nicht auf den Spielprozess", "samt den Namen, die daneben stehen", "beides ist Standard aus",
        "eher als Vorteil gelten als die Karte",
        "als Grund für eine dauerhafte Sperre ([Game Bans](https://support.deadbydaylight.com/hc/en-us/articles/45521322753428-Game-Bans))",
        "Eine offizielle Freigabe für Map-Overlays kennen wir nicht, und Fog Scout ist nicht freigegeben. Den Entscheid trifft Behaviour.",
        "Turniere und Ligen haben eigene Regeln",
        "Nur wenn du Regionen wählst, ändert Fog Scout die Windows-hosts-Datei", "https://deadbydaylight.com/eula/",
        "müssen alle im Gespräch einverstanden sein", "Dead by Daylight ist eine Marke von Behaviour Interactive",
        "Nutzung mit Erlaubnis von Hens. Die Erlaubnis gilt nur für Fog Scout", "Apache License 2.0",
        "https://deadbydaylight.wiki.gg", "alle Rechte liegen dort", "[`PRIVACY.md`](PRIVACY.md)",
        "[`SECURITY.md`](SECURITY.md)", "[`THIRD_PARTY.md`](THIRD_PARTY.md)"),
}
# what nobody can promise
PROMISE = re.compile(r"\bsafe(ly)?\b|ban[- ]?(free|proof)|no (ban )?risk|undetect|\b(is|are) (allowed|permitted)\b|"
                     r"bannsicher|kein (bann)?risiko|risikofrei|\b(ist|sind) (sicher|erlaubt)\b", re.I)


def _read(name):
    with open(os.path.join(ROOT, *name.split("/")), encoding="utf-8") as fh:
        return fh.read()


def _anchors(text):
    """The anchors GitHub makes of the headings: lower case, only letters, digits, _, - and spaces (as -), a repeated one
    numbered."""
    found, fenced = {}, False
    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        m = None if fenced else re.match(r"#{1,6} +(.+?)\s*$", line)
        if m:
            slug = re.sub(r"[^\w\- ]", "", LINK.sub(lambda x: x.group(0)[1:].split("]")[0], m.group(1)).lower()).replace(" ", "-")
            n = found[slug] = found.get(slug, -1) + 1
            if n:
                found["%s-%d" % (slug, n)] = 0
    return set(found)


def _links(text):
    return [urllib.parse.unquote(x) for x in LINK.findall(text)]


@pytest.mark.parametrize("name", READMES)
def test_the_readme_stays_short_and_without_version_history(name):
    text = _read(name)
    assert len(text.encode("utf-8")) <= MAX_BYTES                 # long texts belong in the manual
    assert not re.search(r"\b(since|seit|ab|from) 1\.\d", text)
    manual = "docs/HANDBUCH.de.md" if name.endswith(".de.md") else "docs/MANUAL.md"
    assert _links(text).count(manual) == 1


@pytest.mark.parametrize("name", DOCS)
def test_every_relative_link_and_anchor_leads_somewhere(name):
    links = [x for x in _links(_read(name)) if not re.match(r"[a-z]+:", x)]
    assert len(links) >= 8
    for link in links:
        path, _, anchor = link.partition("#")
        target = os.path.normpath(os.path.join(os.path.dirname(name), path)).replace(os.sep, "/") if path else name
        assert not target.startswith("..") and os.path.isfile(os.path.join(ROOT, *target.split("/"))), link
        assert not anchor or anchor in _anchors(_read(target)), link
    assert "forums.bhvr.com" not in _read(name)                    # gone since December 2026: no link, no quote from there


def test_the_anchor_check_tells_a_wrong_anchor():
    text = "# A\n```\n# no heading\n```\n## Own / new maps\n## Prüfen (wie „X“)\n## A\n"
    assert _anchors(text) == {"a", "own--new-maps", "prüfen-wie-x", "a-1"}


@pytest.mark.parametrize("name", READMES)
def test_the_legal_sentences_stand_in_the_readme_itself(name):
    text = " ".join(_read(name).replace("**", "").split())
    assert [x for x in LEGAL[name] if x not in text] == []
    assert text.index(LEGAL[name][0]) < 1500                      # high up, before anything to download by steps
    assert not PROMISE.search(text), PROMISE.search(text)


def test_both_languages_have_the_same_parts_and_sources():
    english, german = (_read(n) for n in READMES)
    assert english.count("\n## ") == german.count("\n## ") and english.count("\n| `") == german.count("\n| `")
    outside = [sorted(x for x in _links(t) if x.startswith("https:")) for t in (english, german)]
    assert outside[0] == outside[1]


def test_the_hotkeys_named_are_the_programs_defaults():
    from fogscout.config import DEFAULTS
    keys = {v for v in DEFAULTS["hotkeys"].values() if v}
    for name in READMES:
        named = {k.lower().replace("strg", "ctrl") for row in _read(name).splitlines() if row.startswith("| `")
                 for k in re.findall(r"`([^`]+)`", row)}
        assert len(named) == 8 and named <= keys, named - keys
