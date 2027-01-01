"""What is new: the version history and the note of a release (whatsnew.py). Its window: test_news.py."""
import os

from fogscout import __version__, whatsnew

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

SAMPLE = """# History

| Datei | Aufgabe |
|---|---|
| `app.py` | Controller 1.8.2 (the version here is not a row version) |
| Overlay-Elemente | Fünf Elemente, keine Version |
| Maps-Seite und Start 1.8.72 (Auftrag: UI/UX prüfen) – Die Maps-Seite lädt die Kacheln im Hintergrund. | Details … |
| Farming-Gegner 1.8.73 (Nutzer: „Slasher 38× (safe vom Farmen)“) | Details … |
| Rechtsklick Gegner 1.8.74 | Details … |
| Navigation 1.8.78 (UI-Durchsicht Punkt 3) – {long} | Details … |
""".replace("{long}", "x" * 400)


def test_only_version_rows_are_entries_and_their_parts_are_split():
    """1.14.1 (user: "warum wird hier der Prompt reingeschrieben?"): the detail is the sentence after the
    background's parentheses, never the background itself (the user's request)."""
    rows = whatsnew.entries(SAMPLE)
    assert [r[0] for r in rows] == ["1.8.72", "1.8.73", "1.8.74", "1.8.78"]       # file and theme rows skipped
    assert rows[0] == ("1.8.72", "Maps-Seite und Start", "Die Maps-Seite lädt die Kacheln im Hintergrund.")
    assert rows[1] == ("1.8.73", "Farming-Gegner", "")          # nested parentheses, no sentence: nothing shown
    assert rows[2] == ("1.8.74", "Rechtsklick Gegner", "")      # no parentheses at all
    assert rows[3][2] == "x" * 400                               # whole
    broken = whatsnew.entries("| Kaputt 1.8.80 (Klammer ohne Ende – Satz | Details … |")
    assert broken == [("1.8.80", "Kaputt", "")]                  # unclosed parentheses: nothing rather than garbage


def test_the_english_list_is_read_oldest_first():
    """1.57.115: HISTORY.md is an English list, the newest first."""
    text = "# History\n\n- **Third (new) 1.10** – A – sentence with **stars**.\n- **Second 1.9.2** – " + "y" * 400
    text += "\n- **First 1.9**\n- a plain item\n"
    rows = whatsnew.entries(text)
    assert rows[0] == ("1.9", "First", "") and rows[2] == ("1.10", "Third (new)", "A – sentence with **stars**.")
    assert whatsnew.parse_version("1.8.79") == (1, 8, 79) and whatsnew.parse_version("a.b") == ()
    assert whatsnew.file_name("de") == "HISTORY.de.md"
    assert {whatsnew.file_name(c) for c in ("en", "fr", "")} == {"HISTORY.md"}
    assert [whatsnew.file_name(c) for c in ("it", "ja")] == ["HISTORY.it.md", "HISTORY.ja.md"]       # 1.57.124


def test_both_histories_tell_the_same_versions():
    """1.57.115: the English list names every version of the German table in the same order, with a sentence
    wherever the German one has one – a new version needs both."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    both = []
    for lang in ("de", "en"):
        with open(os.path.join(root, whatsnew.file_name(lang)), encoding="utf-8") as fh:
            both.append([(v, bool(detail)) for v, _title, detail in whatsnew.entries(fh.read())])
    assert both[0] == both[1] and both[1][-1] == (__version__, True)


def test_every_language_has_its_notes_from_the_first_translated_version_on():
    """1.57.124 (user: "mach die Notizen in allen sieben Sprachen"): each translated list names exactly the English
    list's versions from LANG_FROM on, in the same order, each with a title and a sentence – a new version needs its
    line in all seven files. The list shows the program's language; older versions come in English."""
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "HISTORY.md"), encoding="utf-8") as fh:
        english = fh.read()
    want = [v for v, _t, _d in whatsnew.entries(english) if whatsnew.parse_version(v) >= whatsnew.parse_version(
        whatsnew.LANG_FROM)]
    assert want and want[-1] == __version__
    from fogscout import i18n
    assert set(whatsnew.LANGS) == set(i18n.CODES) - {"de", "en"}
    for code in whatsnew.LANGS:
        path = os.path.join(root, whatsnew.file_name(code))
        with open(path, encoding="utf-8") as fh:
            own = whatsnew.entries(fh.read())
        assert [v for v, _t, _d in own] == want, code
        assert all(t and d for _v, t, d in own), code
        english_rows = {v: (t, d) for v, t, d in whatsnew.entries(english)}
        assert all((t, d) != english_rows[v] for v, t, d in own), code          # translated, not copied
        rows = whatsnew.rows(root, code)
        assert rows[-1][0] == __version__ and len(rows) == len(whatsnew.entries(english))
        assert dict((v, t) for v, t, _d in rows)["1.57.89"] == english_rows["1.57.89"][0]     # older: English
        assert dict((v, t) for v, t, _d in rows)["1.57.90"] == dict((v, t) for v, t, _d in own)["1.57.90"]


def test_a_translated_list_without_the_english_one_is_shown_as_it_is(tmp_path):
    (tmp_path / "HISTORY.it.md").write_text("- **Due 1.2** – b\n- **Uno 1.1** – a", encoding="utf-8")
    assert [r[0] for r in whatsnew.rows(str(tmp_path), "it")] == ["1.1", "1.2"]
    (tmp_path / "HISTORY.md").write_text("- **Three 1.3** – c\n- **Two 1.2** – b\n- **One 1.1** – a", encoding="utf-8")
    assert [r[:2] for r in whatsnew.rows(str(tmp_path), "it")] == [("1.1", "Uno"), ("1.2", "Due"), ("1.3", "Three")]
    assert whatsnew.rows(str(tmp_path), "de") == []                              # no file: nothing to show


def test_the_real_history_ends_with_the_current_version():
    """Every version gets a row in HISTORY.de.md (CLAUDE.md → Arbeitsweise) – the list would otherwise miss it."""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "HISTORY.de.md")
    with open(path, encoding="utf-8") as fh:
        rows = whatsnew.entries(fh.read())
    assert rows and rows[-1][0] == __version__ and rows[-1][1] and rows[-1][2]
    assert all(not r[1].startswith("`") for r in rows)
    # 1.14.1: every version from 1.12 on tells the user in one sentence what is new (after the parentheses)
    late = [r for r in rows if whatsnew.parse_version(r[0]) >= (1, 12)]
    assert late and all(r[2] and "Nutzer" not in r[2][:8] for r in late), [r[0] for r in late if not r[2]]


GOOD = "tiles: rec\n\n" + "".join(f"## {code}\n### {code} Kopf\n- **{code} eins** – → „zwei“.\n- {code} drei.\n\n" for code in whatsnew.NAMES)


def _news(root, version, text=GOOD):
    (root / "news").mkdir(exist_ok=True)
    (root / "news" / f"{version}.md").write_text(text, encoding="utf-8")


def _script(root, *args, **env):
    """tools/release_notes.py as the release job starts it, in a checkout that has only what it needs."""
    import shutil
    import subprocess
    import sys
    for name in ("tools/release_notes.py", "fogscout/__init__.py", "fogscout/whatsnew.py"):
        (root / name).parent.mkdir(exist_ok=True)
        shutil.copy(os.path.join(ROOT, *name.split("/")), root / name)
    r = subprocess.run([sys.executable, str(root / "tools" / "release_notes.py"), *args], capture_output=True,
                       env={**os.environ, **env})
    return r.returncode, r.stdout.decode("utf-8").replace("\r\n", "\n"), r.stderr.decode("utf-8", "replace")


def test_a_release_has_a_note_in_every_language_of_the_program():
    """FSC-0114: from 1.65 on a version cannot be without its note, and no note is half done."""
    from fogscout import i18n
    assert set(whatsnew.NAMES) == set(i18n.CODES)
    if whatsnew.parse_version(__version__) >= whatsnew.parse_version(whatsnew.NEWS_FROM):
        assert whatsnew.note(ROOT, __version__), f"news/{__version__}.md"
    files = [f for f in os.listdir(os.path.join(ROOT, whatsnew.NEWS)) if f != "README.md"]
    for name in files:
        assert whatsnew.parse_version(name.removesuffix(".md")), name
        assert whatsnew.problems(whatsnew.note(ROOT, name.removesuffix(".md"))) == [], name


def test_what_is_wrong_with_a_note_is_said():
    assert whatsnew.problems(GOOD) == []
    lines = GOOD.splitlines(keepends=True)
    bad = {"languages": GOOD[:GOOD.index("## ko")], "not the same number": GOOD.replace("- ja drei.\n", ""),
           "points – wanted": "".join(ln * 1 if not ln.startswith("- ") else "".join(
               f"- {n} {ln[2:]}" for n in range(6)) for ln in lines),
           "longer than": GOOD.replace("it drei", "x" * 300), "empty or doubled": GOOD.replace("de drei.", ""),
           "de: no headline": GOOD.replace("### de Kopf\n", ""), "ja: no headline": GOOD.replace("ja Kopf", "x" * 91),
           "unknown place: moon": GOOD.replace("rec", "moon"), "ko: the first 1 points": GOOD.replace("**ko eins** – ", ""),
           "it: the first 1 points": GOOD.replace("- it drei.", "- **it drei** – vier."), "wanted: at most 4": GOOD.replace("rec", "rec, obs, calc, stats, maps")}
    for inner in ("siehe #123", "PR 7", "FSC-0114", "app.py", "HISTORY.md"):
        bad[f"names a file, a task or a pull request: {inner}"] = GOOD.replace("de drei.", inner)
    for words, text in bad.items():
        assert any(words in p for p in whatsnew.problems(text)), words
    assert whatsnew.problems(GOOD.replace("de drei.", "Aufnahmen ab 1.65 mit 60 FPS und .mp4")) == []


def test_a_note_is_a_headline_tiles_and_lines(tmp_path):
    """In the program's language, in English where there is none; a point without a place is a line."""
    r = whatsnew.release(GOOD, "1.65", "ja")
    assert (r.version, r.headline, r.rest) == ("1.65", "ja Kopf", ["ja drei."])
    assert r.tiles == [whatsnew.Tile("rec", "ja eins", "→ „zwei“.")]
    assert whatsnew.release(GOOD, "1.65", "fr").headline == "en Kopf" and whatsnew.release("", "1.65", "de") is None
    r = whatsnew.release(GOOD.replace("rec", "moon"), "1.65", "de")                 # a place this program does not know
    assert r.tiles == [] and r.rest == ["de eins – → „zwei“.", "de drei."]
    for v in ("1.65", "1.66", "1.70", "kaputt"):
        _news(tmp_path, v)
    assert whatsnew.versions(str(tmp_path)) == ["1.70", "1.66", "1.65"]             # by number
    assert whatsnew.newest(str(tmp_path), "de", "1.69.2").version == "1.66" and whatsnew.newest(str(tmp_path), "de", "1.64") is None
    assert whatsnew.versions(str(tmp_path / "nope")) == []


def test_earlier_versions_leave_out_the_steps_a_note_tells(tmp_path):
    (tmp_path / "HISTORY.md").write_text("".join(f"- **T{v} {v}** – s `{v}`\n" for v in (
        "1.66", "1.65.2", "1.65", "1.64.16", "1.64.1", "1.64", "1.63.9", "1.63")), encoding="utf-8")
    for v in ("1.65", "1.66"):
        _news(tmp_path, v)
    rows = whatsnew.earlier(str(tmp_path), "en", "1.66")
    assert [r[0] for r in rows] == ["1.65", "1.64", "1.63.9", "1.63"]
    assert rows[0] == ("1.65", "en Kopf", "• en eins – → „zwei“.\n• en drei.") and rows[1] == ("1.64", "T1.64", "s 1.64")
    assert [r[0] for r in whatsnew.earlier(str(tmp_path), "en", "1.65")] == ["1.64", "1.63.9", "1.63"]
    assert len(whatsnew.earlier(str(tmp_path), "en", "1.66", limit=2)) == 2


def test_every_place_has_a_sign_and_words_for_its_button():
    from fogscout import i18n, qt_icons
    for key, (sign, button) in whatsnew.PLACES.items():
        assert sign in qt_icons.GLYPHS, key
        assert all(button in i18n.table(c) for c in i18n.CODES if c != "de"), key


def test_the_release_page_is_the_note_with_english_open(tmp_path):
    """Whatever the console can write (1.38.2: with cp1252 the script died on an arrow)."""
    _news(tmp_path, "1.65")
    code, out, err = _script(tmp_path, "1.65", PYTHONIOENCODING="cp1252")
    assert (code, err) == (0, "") and out.startswith("### en Kopf\n\n- **en eins** – → „zwei“.\n- en drei.\n\n<details><summary>Deutsch</summary>\n\n### de Kopf\n\n- **de")
    assert out.count("<details>") == out.count("</details>") == 6 and "<summary>한국어</summary>" in out
    assert out.index("de drei") < out.index("it eins") < out.index("ko drei") and "tiles" not in out


def test_a_release_without_a_whole_note_is_stopped(tmp_path):
    assert _script(tmp_path, "1.65")[:2] == (1, "") and "there is no such file" in _script(tmp_path, "1.65")[2]
    _news(tmp_path, "1.65", GOOD[:GOOD.index("## ko")])
    code, out, err = _script(tmp_path, "1.65")
    assert (code, out) == (1, "") and err.startswith("::error::news/1.65.md – languages")
    assert _script(tmp_path, "--check", "1.65")[0] == 1 and _script(tmp_path, "--check")[0] == 1    # the current version's
    _news(tmp_path, __version__)
    assert _script(tmp_path, "--check")[:2] == (0, f"news/{__version__}.md: 2 points\n")
    assert _script(tmp_path)[0] == 2 and _script(tmp_path, "a", "b")[0] == 2 and _script(tmp_path, "../1.65")[0] == 1
