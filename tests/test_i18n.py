"""German/English: every text in the code has an English version with the same placeholders."""
import ast
import glob
import os
import string
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import i18n, update  # noqa: E402
from fogscout.i18n_en import EN  # noqa: E402

PKG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "fogscout")
SOURCES = [p for p in sorted(glob.glob(os.path.join(PKG, "*.py")))
           if os.path.basename(p) != "update.py" and not os.path.basename(p).startswith("i18n_")]
OTHERS = [c for c in i18n.CODES if c not in ("de", "en")]          # 1.47: the languages that lie on English
UNTRANSLATED_OK = {"Sprache / Language", "Log", "Log ⚠", "Maps", "Layout ▸", "●", "Fog Scout", "Ping", "Realm"}

def _trees():
    for p in SOURCES:
        with open(p, encoding="utf-8") as fh:
            yield os.path.basename(p), ast.parse(fh.read())

def marked_texts():
    """Literals passed to _() or N_() anywhere in the package."""
    out = set()
    for _name, tree in _trees():
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in ("_", "N_") and n.args:
                a = n.args[0]
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    out.add(a.value)
    return out

def fields(text):
    return {f for _lit, f, _spec, _conv in string.Formatter().parse(text) if f is not None}

def tooltip_texts():
    from fogscout import tooltip
    return set(tooltip.TIPS) | set(tooltip.TIPS.values()) | {t for _p, t in tooltip._PREFIX}

def test_every_text_has_an_english_version():
    wanted = marked_texts() | {i18n.LANGUAGES[0][1]}
    missing = sorted(t for t in wanted if t not in EN)
    assert not missing, "missing in i18n_en.py:\n" + "\n".join(missing)

def test_tooltips_have_an_english_version():
    missing = sorted(t for t in tooltip_texts() if t not in EN)
    assert not missing, "missing in i18n_en.py:\n" + "\n".join(missing)

def test_placeholders_match():
    wrong = [(k, v) for k, v in list(EN.items()) + list(update.EN.items()) if fields(k) != fields(v)]
    assert not wrong

def test_no_stale_translations():
    used = marked_texts() | {i18n.LANGUAGES[0][1]} | tooltip_texts()
    assert not sorted(set(EN) - used)

def test_labels_in_the_code_are_translated():
    """text=/title= literals in widgets must go through _() (else they stay German in English)."""
    bad = []
    for name, tree in _trees():
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call):
                continue
            for kw in n.keywords:
                v = kw.value
                if kw.arg in ("text", "title") and isinstance(v, ast.Constant) and isinstance(v.value, str) \
                        and sum(c.isalpha() for c in v.value) >= 2 and v.value not in UNTRANSLATED_OK:
                    bad.append(f"{name}:{n.lineno} {v.value!r}")
    assert not bad, "\n".join(bad)

QT_TEXT_CALLS = {"QLabel", "QPushButton", "QCheckBox", "QRadioButton", "QGroupBox", "QListWidgetItem", "QAction",
                 "setText", "setToolTip", "setWindowTitle", "setPlaceholderText", "addItem", "_label"}

def test_qt_texts_in_the_code_are_translated():
    """Qt takes its texts positionally (QLabel("…"), b.setText("…")): those literals must go through _() too."""
    bad = []
    for name, tree in _trees():
        for n in ast.walk(tree):
            if not isinstance(n, ast.Call) or not n.args:
                continue
            f = n.func
            fname = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            a = n.args[0]
            if fname in QT_TEXT_CALLS and isinstance(a, ast.Constant) and isinstance(a.value, str) \
                    and sum(c.isalpha() for c in a.value) >= 2 and a.value not in UNTRANSLATED_OK:
                bad.append(f"{name}:{n.lineno} {a.value!r}")
    assert not bad, "\n".join(bad)

def test_underscore_is_never_shadowed():
    """A local variable named _ would break every _() call in that function."""
    bad = []
    for name, tree in _trees():
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.Lambda)):
                continue
            comp = set()
            for n in ast.walk(fn):
                if isinstance(n, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                    for g in n.generators:
                        comp.update(id(t) for t in ast.walk(g.target))
            binds = any(isinstance(n, ast.Name) and n.id == "_" and isinstance(n.ctx, ast.Store) and id(n) not in comp
                        for n in ast.walk(fn))
            calls = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "_"
                        for n in ast.walk(fn))
            if binds and calls:
                bad.append(f"{name}:{fn.lineno}")
    assert not bad

def test_switching_language():
    from fogscout.status import user_state
    try:
        assert i18n.set_language("en") == "en"
        assert i18n._("Im Match: {map}", map="Coal Tower") == "In match: Coal Tower"
        assert i18n._("gibt es nicht {x}", x=1) == "gibt es nicht 1"                  # fallback: German
        assert i18n.source("Test overlay") == "Overlay testen"
        assert user_state("", game_found=True).text == "Waiting for the next match"
        assert user_state(i18n._("Bildschirmaufnahme fehlgeschlagen: {error}", error="x")).kind == "err"
    finally:
        i18n.set_language("de")
    assert i18n._("Im Match: {map}", map="X") == "Im Match: X"

def test_language_setting():
    assert i18n.resolve("de") == "de" and i18n.resolve("en") == "en"
    assert i18n.resolve("auto") in i18n.CODES and i18n.resolve("xx") in i18n.CODES
    assert all(i18n.resolve(c) == c for c in i18n.CODES)


def test_the_program_speaks_the_languages_of_fog_translate():
    """1.47 (user: "in allen Sprachen wie die anderen Programme"): German, English and Fog Translate's Italian,
    Russian, Simplified Chinese, Japanese and Korean; Windows picks one by its language id, any other is English."""
    assert i18n.CODES == ("de", "en", "it", "ru", "zh", "ja", "ko")
    assert set(i18n.WINDOWS_IDS.values()) == set(i18n.CODES) and set(i18n.NAMES) == set(i18n.CODES)
    assert len({label for _c, label in i18n.LANGUAGES}) == len(i18n.LANGUAGES)


def test_every_language_has_every_text_with_the_same_placeholders():
    """Each i18n_<code>.T has exactly the keys of English (none missing, none stale), no empty text, the same
    {placeholders} and as many line breaks – a wrong name would raise in _() and show German instead."""
    import importlib
    for code in OTHERS:
        table = importlib.import_module(f"fogscout.i18n_{code}").T
        assert sorted(set(EN) - set(table))[:5] == [], code
        assert sorted(set(table) - set(EN))[:5] == [], code
        assert [k for k, v in table.items() if not isinstance(v, str) or not v.strip()][:5] == [], code
        assert [k for k, v in table.items() if fields(k) != fields(v)][:5] == [], code
        assert [k for k, v in table.items() if EN[k].count("\n") != v.count("\n")][:5] == [], code


def test_the_other_languages_show_their_text_and_english_where_one_is_missing(monkeypatch):
    import importlib
    try:
        for code in OTHERS:
            assert i18n.set_language(code) == code
            own = importlib.import_module(f"fogscout.i18n_{code}").T
            assert i18n._("Overlay testen") == own["Overlay testen"] != EN["Overlay testen"]
            assert i18n._("Im Match: {map}", map="Coal Tower").count("Coal Tower") == 1
            assert i18n.source(own["Overlay testen"]) == "Overlay testen"
            assert "Test overlay" in i18n.other(own["Overlay testen"]).split(" ") or \
                "Overlay testen" in i18n.other(own["Overlay testen"])
            assert i18n.is_program_text(own["Overlay testen"]) and i18n.language_name() == i18n.NAMES[code]
        mod = importlib.import_module("fogscout.i18n_ja")
        monkeypatch.delitem(mod.T, "Overlay testen")
        i18n.set_language("ja")
        assert i18n._("Overlay testen") == "Test overlay"                     # missing: English, not German
    finally:
        i18n.set_language("de")
    assert i18n._("Overlay testen") == "Overlay testen"


def test_a_shared_translation_finds_the_tooltip_and_log_category_meant():
    """1.55.3 (audit U-1): the reverse table kept the last of two German keys with the same translation – it
    „Rückgängig“ showed the tip of „Abbrechen“, zh/ja/ko „系统“ was no log category („SYSTEM“ won), and buttons
    like ru „Alle löschen“ had no tip at all."""
    from fogscout import tooltip
    from fogscout.app import CATS
    try:
        for code in i18n.CODES:
            i18n.set_language(code)
            assert [k for k in tooltip.TIPS if i18n.source(i18n._(k), tooltip.TIPS) != k] == [], code
            assert [k for k in tooltip.TIPS if tooltip.tip_for_label(i18n._(k)) != i18n._(tooltip.TIPS[k])] == [], code
            assert [k for k in CATS if i18n.source(i18n._(k), CATS) != k] == [], code
    finally:
        i18n.set_language("de")


def test_the_start_script_speaks_english_for_the_other_languages(tmp_path, monkeypatch):
    monkeypatch.delenv("DBDMS_LANG", raising=False)
    for code in OTHERS:
        (tmp_path / "settings.json").write_text('{"ui_language": "%s"}' % code, encoding="utf-8")
        assert update._language(str(tmp_path)) == "en"

def test_update_messages_follow_the_setting(tmp_path, monkeypatch):
    monkeypatch.delenv("DBDMS_LANG", raising=False)
    (tmp_path / "settings.json").write_text('{"ui_language": "en", "auto_update": false}', encoding="utf-8")
    monkeypatch.setattr(update, "_lang", None)
    try:
        assert update.update(str(tmp_path)) == (update.SKIPPED, "Update check is switched off.")
    finally:
        update._lang = None


def test_no_table_names_a_text_twice():
    """1.55.7 (audit T-2): i18n_en.py named 19 texts twice in its dict literal – the later one wins without a word,
    so an edit of the first did nothing. Read with ast (the dict itself has lost the twin)."""
    for path in sorted(glob.glob(os.path.join(PKG, "i18n_*.py"))):
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for d in (n for n in ast.walk(tree) if isinstance(n, ast.Dict)):
            keys = [k.value for k in d.keys if isinstance(k, ast.Constant)]
            twice = sorted({k for k in keys if keys.count(k) > 1})
            assert not twice, (os.path.basename(path), twice[:5])


# 1.55.7 (audit T-1): texts that may read the same as in English – names, units, technical words, signs. Key caps:
# Russian, Chinese, Japanese and Korean keyboards print them in English; Italian ones do not (Ins, Canc, Fine …).
SAME_AS_ENGLISH = {
    "{ki}", "DBD", "Discord", "Lobby", "Spotify", "YouTube", "YouTube: {why}", "Steam (F12)", "RAM", "VRAM", "P100", "4K", "OK", "Ping", "1v1",
    "BP", "{bp} BP", "+{n} P", "{n} K", "{n} S", "{n}M", "≤ {n} MB", "({how})", "S{n}: {v} c/s", "GPU: {name}",
    "CPU, GPU, RAM", "CPU (x264/x265)", "FPS low", "Short (9:16)", "Short / TikTok (9:16)",
    "Short 1080×1920, {fps} fps", "Short", "AI",
    "Ctrl", "Ctrl+0", "Ctrl+E", "Ctrl+F", "Ctrl+S", "Ctrl+W", "Ctrl+Z / Ctrl+Y", "Ctrl+{n}", "Ctrl+← / →  ·  , / .",
    "Shift+← / →", "Home", "N / Shift+N",                    # 1.57.138: key caps
    "FPS", "CPU", "GPU", "PING"}    # 1.57.73: the charts' titles – the same in every Latin-script UI
KEY_CAPS = {"Ctrl+Enter", "Enter", "Del", "End", "Home / End", "Insert", "PgDn", "PgUp", "Scroll Lock"}
SAME_IN = {
    "it": {"1 round", "Add-on", "Asia", "BP/H ", "BP/h", "Build A", "CPU max", "Clip", "Clip: {what}",
           "Clip: {start} – {end} ({length} s)", "Editor", "FARMING ", "Farming", "Farming?", "File", "Focus",
           "Fog Scout · Editor", "GPU max", "Gamepad", "Hong Kong", "Hot spot", "Hot spot max", "Hotkey: {keys}",
           "Hotkey {action}: {keys}.", "INFO", "Info", "Iri", "Killer", "Killer · {killer}", "Layout {n} ({p})",
           "Main", "Mumbai", "Oceania", "Overlay", "Password", "Perk", "Ping (ms)", "Ping {lo}–{hi} ms", "Realm", "Server", "Singapore",
           "Sydney", "Timeline", "Tokyo", "Volume", "Zoom", "h", "hot spot max {v} °C", "lobby/menu", "no",
           "ping {ms} ms", "{n} s", "{n}× farming", "Ø {ping} ms", "Killer: {name}",
           "Round {n}", "s",
           "TIMER", "Timer {n}"},                                     # 1.57.116: "timer" is Italian too
    "ru": KEY_CAPS, "zh": KEY_CAPS, "ja": KEY_CAPS, "ko": KEY_CAPS}


def test_no_language_shows_english_where_it_has_words_of_its_own():
    """1.55.7 (audit T-1): texts left in English in a translated table ("Preset: Quality", "Audio Library", "Client
    secret", "Space" as a key) – a text equal to the English one must be on the list of words that read the same."""
    import importlib
    for code in OTHERS:
        table = importlib.import_module(f"fogscout.i18n_{code}").T
        same = sorted(EN[k] for k, v in table.items() if v == EN[k] and EN[k] not in SAME_AS_ENGLISH | SAME_IN[code])
        assert not same, (code, same[:10])


def test_the_explanations_behind_the_fold_stay_short():
    """1.57.184 (Saru: "poppt auf einmal ein rieser Text, ich wäre zu faul um das zu lesen"): what a click on
    "Erklärung" opens is a few lines – the YouTube text had 1255 characters. Details belong in the manual (docs/)."""
    import ast
    import glob
    import os
    from fogscout import i18n_en
    folder = os.path.dirname(i18n_en.__file__)
    long, seen = [], 0
    for path in glob.glob(os.path.join(folder, "*.py")):
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
            name = getattr(call.func, "attr", "")
            first = call.args[0].value if call.args and isinstance(call.args[0], ast.Constant) else ""
            if name != "folded" and not (name == "_reg" and str(first).endswith("_text")):
                continue
            for n in ast.walk(call):
                if (isinstance(n, ast.Call) and getattr(n.func, "id", "") == "_" and n.args
                        and isinstance(n.args[0], ast.Constant)):
                    seen += 1
                    if max(len(n.args[0].value), len(i18n_en.EN.get(n.args[0].value, ""))) > 400:
                        long.append(f"{os.path.basename(path)}:{n.lineno}")
    assert seen > 20 and not long, long


# FSC-0016: the texts name the AI service the user picked

CLAUDE = ("Claude", "api.anthropic.com", "Anthropic Console", "platform.claude.com", "sk-ant-")


def _ai_texts():
    return [k for k in EN if "{ki" in k and any(f in k for f in i18n._ai)]


def test_the_texts_name_the_picked_ai_service_in_every_language():
    """{ki}/{ki_host} are filled in by _() itself; every way back (tooltip, search, the check of what may be sent)
    knows the shown text – with each of the names, in each language."""
    from fogscout import tooltip
    assert len(_ai_texts()) >= 60
    try:
        for name, host, *rest in (CLAUDE, ("ChatGPT", "api.openai.com", "OpenAI Platform", "platform.openai.com", "sk-"),
                                  ("Gemini", "generativelanguage.googleapis.com", "Google AI Studio", "aistudio.google.com", "")):
            i18n.set_ai(name, host, *rest)
            for code in i18n.CODES:
                i18n.set_language(code)
                assert i18n.is_program_text(name)
                for key in _ai_texts():
                    shown = i18n._(key)
                    assert not any(f in shown for f in i18n._ai) and any(v in shown for v in (name, host, *rest) if v), (code, key)
                    assert name == "Claude" or not ("Claude" in shown or "Anthropic" in shown or "sk-ant" in shown), (code, key)
                    assert i18n.is_program_text(shown), (code, key)
                    assert "{ki}" not in i18n.other(shown), (code, key)
                for label in (k for k in tooltip.TIPS if "{ki}" in k):
                    assert tooltip.tip_for_label(i18n._(label)) == i18n._(tooltip.TIPS[label]), (code, label)
    finally:
        i18n.set_ai(*CLAUDE)
        i18n.set_language("de")


def test_a_text_from_outside_is_never_filled_in_nor_taken_for_a_program_text():
    """What the user or a file brings may hold "{ki}" or the service's name: it stays as it is and is not fixed."""
    assert i18n._("Im Match: {map}", map="{ki}") == "Im Match: {ki}"
    assert not i18n.is_program_text("Claude fragen: „mein Name“") and not i18n.is_program_text("Claude Max C:\\x")
    assert i18n.source("Claude Max") == "Claude Max"


def test_a_text_with_the_ai_field_is_always_shown_through_the_translation():
    """A literal with {ki} outside _()/N_() and the tooltip table would show the braces."""
    bad = []
    for name, tree in _trees():
        if name in ("i18n.py", "tooltip.py"):
            continue
        ok = {id(x) for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
              and n.func.id in ("_", "N_") for a in n.args[:1] for x in ast.walk(a)}
        bad += [f"{name}:{n.lineno}" for n in ast.walk(tree) if isinstance(n, ast.Constant)
                and isinstance(n.value, str) and any(f in n.value for f in i18n._ai) and id(n) not in ok]
    assert not bad
    from types import SimpleNamespace
    from fogscout import overview
    rows = overview.connections(SimpleNamespace(settings={}), is_win=False)
    assert [name for _k, name, _w, _l in rows] == ["OBS", "Spotify", "YouTube", "KI-Dienst"]      # 1.61.12: no service is set up


def test_a_clip_that_fades_out_is_not_hidden():
    """FSC-0080: the fade at the end had the word of a switch that hides something."""
    for code in i18n.CODES[1:]:
        words = i18n.table(code)
        assert words["Am Ende ausblenden"] not in (words["Ausblenden"], words["Am Anfang einblenden"]), code
