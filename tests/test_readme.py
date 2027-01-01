"""FSC-0044: the README is short (nobody read 280 KB); the long texts are the manual in docs/. It stays short, its links
lead somewhere, all seven languages say the same, and what protects users and author stays in the README itself."""
import os
import re
import urllib.parse

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READMES = ("README.md", "README.de.md", "README.it.md", "README.ru.md", "README.zh.md", "README.ja.md", "README.ko.md")
TRANSLATED = READMES[2:]               # by the program's author, not by a native speaker: the English one counts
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
    "README.it.md": (
        "Strumento non ufficiale creato da un fan – usalo a tuo rischio.", "non è approvato da loro",
        "Non c'è alcuna garanzia contro avvertimenti o ban.", "senza garanzie e senza responsabilità",
        "Non esiste un'approvazione ufficiale per gli overlay di mappe", "non accede al processo del gioco",
        "con i nomi scritti accanto", "entrambi sono disattivati per impostazione predefinita",
        "È più probabile che siano considerati un vantaggio rispetto alla mappa", "come motivo di ban permanente",
        "Fog Scout non è approvato. La decisione spetta a Behaviour.", "solo se scegli delle regioni",
        "tutti i partecipanti alla chiamata devono essere d'accordo", "Il permesso vale solo per Fog Scout",
        "tutti i diritti appartengono a loro", "In caso di differenze vale la [versione inglese](README.md)"),
    "README.ru.md": (
        "Неофициальный фанатский инструмент – используйте на свой риск.", "не одобрен ими",
        "Нет никаких гарантий от предупреждений или блокировок.", "без гарантий и без ответственности",
        "Официального одобрения для оверлеев с картами нет", "не обращается к процессу игры",
        "вместе с именами рядом", "и то и другое по умолчанию выключено", "Их скорее, чем карту, могут счесть преимуществом",
        "причиной постоянной блокировки", "Fog Scout не одобрен. Решение принимает Behaviour.",
        "только если вы выбираете регионы", "все участники разговора должны быть согласны",
        "Разрешение действует только для Fog Scout", "все права принадлежат им",
        "При расхождениях действует [английская версия](README.md)"),
    "README.zh.md": (
        "非官方粉丝工具，使用风险自负。", "未经其认可", "不保证不会受到警告或封禁。", "不提供任何担保，也不承担责任",
        "官方没有认可过任何地图悬浮窗", "不访问游戏进程", "旁边的名字", "两者默认关闭", "它们更可能被视为优势", "永久封禁的原因",
        "Fog Scout 也未经认可。决定权在 Behaviour。", "只有当你选择区域时", "通话中的所有人都必须同意", "该许可仅适用于 Fog Scout",
        "所有权利归其所有", "如有出入，以 [英文版](README.md) 为准"),
    "README.ja.md": (
        "非公式のファンツールです。自己責任でご利用ください。", "承認も受けていません", "警告や BAN を受けないという保証はありません。",
        "無保証で提供され、作者は責任を負いません", "マップオーバーレイに対する公式の承認はなく", "ゲームのプロセスやそのメモリにアクセスせず",
        "その横の名前", "どちらも初期設定ではオフです", "マップよりも有利とみなされる可能性が高くなります", "永久 BAN の理由",
        "Fog Scout は承認されていません。判断するのは Behaviour です。", "地域を選んだ場合にのみ", "通話の参加者全員の同意が必要です",
        "この許可は Fog Scout のみに適用されます", "すべての権利は同社に帰属します", "相違がある場合は [英語版](README.md) が適用されます"),
    "README.ko.md": (
        "비공식 팬 도구입니다 – 사용에 따른 책임은 본인에게 있습니다.", "승인을 받지 않았습니다", "경고나 이용 정지를 받지 않는다는 보장은 없습니다.",
        "어떠한 보증이나 책임 없이 제공됩니다", "맵 오버레이에 대한 공식 승인은 없으며", "게임 프로세스나 그 메모리에 접근하지 않으며", "그 옆의 이름",
        "둘 다 기본값은 꺼짐입니다", "맵보다 이점으로 간주될 가능성이 더 높습니다", "영구 정지 사유",
        "Fog Scout는 승인되지 않았습니다. 결정은 Behaviour가 합니다.", "지역을 선택한 경우에만", "통화에 참여한 모든 사람이 동의해야 합니다",
        "이 허락은 Fog Scout에만 적용됩니다", "모든 권리는 해당 회사에 있습니다", "차이가 있는 경우 [영어판](README.md)이 적용됩니다"),
}
# what nobody can promise
PROMISE = re.compile(r"\bsafe(ly)?\b|ban[- ]?(free|proof)|no (ban )?risk|undetect|\b(is|are) (allowed|permitted)\b|"
                     r"bannsicher|kein (bann)?risiko|risikofrei|\b(ist|sind) (sicher|erlaubt)\b|"
                     r"senza rischi|nessun rischio|без риска|не заблокируют|无风险|不会被封|リスクはありません|BAN されません|위험이 없|정지되지 않", re.I)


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


@pytest.mark.parametrize("name", READMES[1:])
def test_every_language_has_the_same_parts_and_sources(name):
    english, other = (_read(n).split("\n", 3)[3] for n in ("README.md", name))              # below the row of languages
    for part in ("\n## ", "\n| `", "\n- ", "\n1. ", "\n2. ", "\n3. ", "\n**"):
        assert english.count(part) == other.count(part), part
    outside = [sorted(x for x in _links(t) if x.startswith("https:")) for t in (english, other)]
    assert outside[0] == outside[1]


MADE_WITH = {"README.md": ("AI helps", "human"), "README.de.md": ("hilft KI", "Mensch"), "README.it.md": ("aiuta l'IA", "persona"), "README.ru.md": ("помогает ИИ", "человек"),
             "README.zh.md": ("AI", "由人掌控"), "README.ja.md": ("AI を活用", "人間"), "README.ko.md": ("AI가 도움", "사람")}


@pytest.mark.parametrize("name", READMES)
def test_every_readme_says_that_ai_helps_and_who_decides(name):
    """FSC-0138: … and names no AI by its name."""
    text = _read(name)
    line = [x for x in text.splitlines() if all(word in x for word in MADE_WITH[name]) and "Fog Scout" in x]
    assert len(line) == 1 and not re.search(r"claude|gpt|codex|gemini|copilot|anthropic|openai", line[0], re.I)


@pytest.mark.parametrize("name", READMES)
def test_every_readme_leads_to_the_other_languages_and_its_own_history(name):
    text = _read(name)
    row = text.splitlines()[2]
    assert [x for x in _links(row)] == [x for x in READMES if x != name] and row.count("**") == 2
    assert _links(text).count(name.replace("README", "HISTORY")) == 1
    if name in TRANSLATED:                                         # the terms the setup shows in this language
        assert "installer/terms/terms_%s.txt" % name.split(".")[1] in _links(text)


@pytest.mark.parametrize("name", TRANSLATED)
def test_the_buttons_and_pages_are_called_as_in_the_program(name):
    from fogscout import i18n
    table, text = i18n.table(name.split(".")[1]), _read(name)
    for key in ("Overlay testen", "Diagnose kopieren", "Alles sichern (ZIP) …", "Alles freigeben", "Einstellungen", "Allgemein",
                "Erkennung", "Hotkeys", "Log"):
        assert table[key] in text, key


def test_the_hotkeys_named_are_the_programs_defaults():
    from fogscout.config import DEFAULTS
    keys = {v for v in DEFAULTS["hotkeys"].values() if v}
    for name in READMES:
        named = {k.lower().replace("strg", "ctrl") for row in _read(name).splitlines() if row.startswith("| `")
                 for k in re.findall(r"`([^`]+)`", row)}
        assert len(named) == 8 and named <= keys, named - keys


@pytest.mark.parametrize("name", READMES)
def test_every_readme_names_the_pythons_start_bat_takes(name):
    bat = _read("start.bat")
    supported = re.findall(r"3\.1\d", re.search(r"Python (3\.1\d(?:, 3\.1\d)* oder 3\.1\d)", bat).group(1))
    assert re.findall(r"3\.1\d", _read(name)) == [supported[0], supported[-1]]
