"""Every perk of the game has a class and a sentence (perkinfo): perkdata.json → ``catalogue`` and the language files
in fogscout/perktexts. The guards here hold the two together with the kept wiki state (tools/perkdata_wiki.json), so
a perk that is new after a patch cannot be forgotten."""
import json
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_perkdata  # noqa: E402
from fogscout import gencalc, i18n, perkinfo  # noqa: E402

CAT = perkinfo.catalogue()
LANGS = sorted(i18n.CODES)
SCRIPT = {"ru": "[а-я]", "zh": "[\u4e00-\u9fff]", "ja": "[\u3040-\u30ff]", "ko": "[\uac00-\ud7af]"}
# the status effects (and the two kinds of totem) keep their English names in every language, like in the game's talk
KEPT_ENGLISH = ("Haste", "Hindered", "Exhausted", "Broken", "Exposed", "Oblivious", "Undetectable", "Endurance",
                "Blindness", "Mangled", "Haemorrhage", "Elusive", "Bloodlust", "Boon", "Hex")


@pytest.fixture(scope="module")
def kept():
    with open(os.path.join(ROOT, "tools", "perkdata_wiki.json"), encoding="utf-8") as fh:
        return json.load(fh)


# what every perk of a family has, in a text the wiki shares between them (not in the perk's own entry)
FAMILY = {"Boon: ": 24.0, "Invocation: ": 60.0, "Scourge Hook: ": 4.0}


def described():
    """The perks with a sentence of their own (one of two that are the same has none)."""
    return {n for n, e in CAT.items() if "same" not in e}


def numbers(lang: str, text: str) -> list:
    """The numbers of a sentence. Japanese writes small counts with a digit where others use a word ("1つ", "2回"):
    a digit right before its counter is none of the perk's values, those have a space ("10 秒")."""
    if lang == "ja":
        text = re.sub(r"(?<![\d.,])\d+(?=[つ人回台段試])", "", text)
    return sorted(float(n) for n in re.findall(r"\d+(?:\.\d+)?", re.sub(r"(\d),(\d)", r"\1.\2", text)))


def test_every_perk_of_the_wiki_is_in_exactly_one_class(kept):
    assert set(CAT) == set(kept["perks"]) and len(CAT) > 340
    for name, e in CAT.items():
        assert e["class"] in perkinfo.CLASSES, name
        assert ("reason" in e) == (e["class"] != "calculated"), name
        if "reason" in e:
            assert e["reason"] in perkinfo.REASONS[e["class"]], name
        assert set(e) <= {"side", "patch", "class", "reason", "same", "unused"}, name
        assert e["patch"] == "" or re.fullmatch(r"\d+\.\d+\.\d+( / \d+\.\d+\.\d+)?", e["patch"]), name
        assert e.get("unused", False) == (e.get("reason") == "unused"), name
        if "same" in e:                              # one perk under two names: one class, and no chain of them
            twin = CAT[e["same"]]
            assert "same" not in twin and all(twin.get(k) == e.get(k) for k in ("class", "reason")), name
            assert twin["side"] == e["side"] or e.get("unused"), name       # nothing is known of three that never came
    codes = [c for group in perkinfo.REASONS.values() for c in group]
    assert len(codes) == len(set(codes)) and {e.get("reason") for e in CAT.values()} - {None} == set(codes)
    # the side and what never came into the game: as the wiki says
    assert {n: e["side"] for n, e in CAT.items()} == kept["sides"]
    assert [n for n in kept["perks"] if CAT[n].get("unused")] == kept["unused"]


def test_calculated_are_the_perks_the_calculator_has_values_for():
    with open(gencalc.FILE, encoding="utf-8") as fh:
        raw = json.load(fh)
    have, side = set(), {}
    for part, of in (("survivor", "S"), ("killer", "K"), ("perks", None)):
        for e in raw[part]:
            for key in check_perkdata.ALIASES.get("perk:" + e["name"], ("perk:" + e["name"],)):
                have.add(key[5:])
                side[key[5:]] = of or e["side"]
    for name, e in CAT.items():
        assert (e["class"] == "calculated") == (name in have or e.get("same") in have), name
    assert have <= set(CAT) and all(CAT[n]["side"] == s for n, s in side.items())
    # what today's page names as not calculated is not said to have no influence
    listed = set(raw["not_modelled"]) | set(raw["not_modelled_areas"])
    assert not [n for n in listed if CAT.get(n, {}).get("class") == "none"]


@pytest.mark.parametrize("lang", LANGS)
def test_every_perk_has_one_sentence_in_every_language(lang):
    texts, english = perkinfo.texts(lang), perkinfo.texts("en")
    assert set(texts["effects"]) == described()
    assert set(texts["reasons"]) == {c for group in perkinfo.REASONS.values() for c in group}
    end = "。" if lang in ("zh", "ja") else "."
    assert len(set(texts["effects"].values())) == len(texts["effects"])
    for name, text in texts["effects"].items():
        assert text == text.strip() and text.endswith(end) and 8 < len(text) <= 170 and "\n" not in text, name
        assert numbers(lang, text) == numbers("en", english["effects"][name]), (name, text)
        assert not re.search(r"\d%", text), name                                    # "50 %", not "50%"
        assert re.search(SCRIPT.get(lang, "[a-z]"), text), name
        for word in KEPT_ENGLISH:
            there = [re.search(rf"(?<![A-Za-z]){word}s?(?![A-Za-z])", t) is not None
                     for t in (text, english["effects"][name])]
            assert there[0] == there[1], (name, word, text)
    for text in texts["reasons"].values():
        assert text.endswith(end) and re.search(SCRIPT.get(lang, "[a-z]"), text)


def test_the_numbers_of_a_sentence_are_the_wikis(kept):
    """A number in a sentence that the perk's entry in the wiki does not have was typed wrongly – or the wiki changed
    since: then the sentence is to be read again."""
    for name in described():
        entry = set(kept["entries"]["perk:" + name]["n"]) | {n for p, n in FAMILY.items() if name.startswith(p)}
        assert set(numbers("en", perkinfo.effect(name, "en"))) <= entry, name


def test_names_are_only_documented_ones_and_none_twice():
    for lang in LANGS:
        names = perkinfo.texts(lang)["names"]
        assert set(names) <= set(CAT) and len(set(names.values())) == len(names), lang
        assert all(n and n == n.strip() for n in names.values())
        # no name was translated by us: no source for these languages, and English is the key itself
        assert bool(names) == (lang in ("de", "it", "ru", "zh")), lang
        if names and lang in SCRIPT:
            assert all(re.search(SCRIPT[lang], n.lower()) and not re.search("[a-z]", n.lower()) for n in names.values())
    assert perkinfo.title("Prove Thyself", "de") == "Beweise dich" and perkinfo.title("Prove Thyself", "ko") == "Prove Thyself"


def test_every_name_in_another_language_has_its_source():
    """tools/perkname_sources.json: each name exactly once, from a source that is written down with address and date."""
    with open(os.path.join(ROOT, "tools", "perkname_sources.json"), encoding="utf-8") as fh:
        kept_sources = json.load(fh)
    for lang in LANGS:
        by_source = kept_sources["names"].get(lang, {})
        listed = [n for names in by_source.values() for n in names]
        assert sorted(listed) == sorted(perkinfo.texts(lang)["names"]), lang
        assert set(by_source) <= set(kept_sources["sources"]), lang
    assert all(set(s) == {"what", "url", "fetched"} for s in kept_sources["sources"].values())


def test_what_is_missing_comes_in_english(tmp_path, monkeypatch):
    perkinfo.texts.cache_clear()
    try:
        with open(os.path.join(perkinfo.FOLDER, "en.json"), encoding="utf-8") as fh:
            english = fh.read()
        want = perkinfo.effect("Lithe", "en")
        monkeypatch.setattr(perkinfo, "FOLDER", str(tmp_path))
        perkinfo.texts.cache_clear()
        (tmp_path / "en.json").write_text(english, encoding="utf-8")
        (tmp_path / "de.json").write_text("{broken", encoding="utf-8")
        (tmp_path / "it.json").write_text('{"effects": {"Lithe": "Uno."}, "names": null}', encoding="utf-8")
        assert want and perkinfo.effect("Lithe", "de") == perkinfo.effect("Lithe", "ru") == want
        assert perkinfo.effect("Lithe", "it") == "Uno." and perkinfo.title("Lithe", "it") == "Lithe"
        assert perkinfo.reason("Kindred", "de") == perkinfo.reason("Kindred", "en") != ""
        assert perkinfo.texts("../de") == {"names": {}, "effects": {}, "reasons": {}}      # a code, never a path
        (tmp_path / "en.json").unlink()
        perkinfo.texts.cache_clear()
        assert perkinfo.effect("Lithe", "de") == "" and perkinfo.reason("Kindred", "de") == ""
    finally:
        perkinfo.texts.cache_clear()


def test_two_names_of_one_perk_say_the_same():
    assert perkinfo.origin("Decisive Strike") == "Will to Live" and perkinfo.origin("Lithe") == "Lithe"
    assert perkinfo.effect("Decisive Strike", "de") == perkinfo.effect("Will to Live", "de") != ""
    assert perkinfo.effect("No such perk", "de") == "" and perkinfo.reason("No such perk", "de") == ""
    assert perkinfo.reason("Lithe", "de") == ""
    survivor, killer = perkinfo.names("S"), perkinfo.names("K")
    assert not set(survivor) & set(killer) and "In the Dark" not in killer and "Overconfidence" not in survivor
    assert len(survivor) + len(killer) == len([e for e in CAT.values() if not e.get("unused")])


def test_nothing_is_read_before_somebody_asks():
    """The language files are for the calculator's page: the program's start does not wait for them."""
    code = ("from fogscout import app_calc, perkinfo; "
            "print(perkinfo.texts.cache_info().currsize, perkinfo.catalogue.cache_info().currsize)")
    out = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert out.stdout.split() == ["0", "0"], out.stderr
