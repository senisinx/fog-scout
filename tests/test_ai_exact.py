"""FSC-0028: what the program says about the AI services is exact – costs, notices, the search, the card – the parts without
a window. The number in a test's name is the finding's (CODEX-REVIEW-002). No network, made-up keys only."""
import copy
import dataclasses
import importlib
import io
import itertools
import json
import time
import types

import pytest

from fogscout import app_settings, askai, clipedit, config, editcommands, i18n_en, overview, sequence, spotify
from fogscout.i18n import _
import test_ai_review
import test_askopenai
from test_ai_review import APIS, KEYS, NEWER, _answer, each_service

api, card = test_ai_review.api, test_askopenai.card                # the fixtures

MILLION = {"claude": {"input_tokens": 1_000_000}, "openai": {"input_tokens": 1_000_000},
           "gemini": {"promptTokenCount": 1_000_000}}


@pytest.fixture(autouse=True)
def services():
    """The picks as at the start again (conftest: the lists and the counters)."""
    yield
    for name in askai.SERVICES:
        askai.set_model("", name)


# ------------------------------------------------------------------ 26: the diagnosis
@each_service
def test_26_the_diagnosis_says_unknown_instead_of_no_cost(card, name):
    c = card(ai_service=name, **({f"{name}_told": True} if name != "claude" else {}))
    m, (known, new) = askai.service(name).meter, NEWER[name]
    assert "Kosten≈0.000 $" in c._claude_diag()                     # nothing asked: nothing spent
    m.add(new, MILLION[name])
    assert "Anfragen=1" in c._claude_diag() and "Kosten≈unbekannt" in c._claude_diag() and "$" not in c._claude_diag()
    m.add(known, MILLION[name])
    price = APIS[name].price(known)[0]
    assert f"Kosten≈{price:.3f} $ (ohne 1 Anfragen mit unbekanntem Preis)" in c._claude_diag()


@each_service
def test_26_a_picked_model_without_a_known_price_is_unknown_from_the_start(card, name):
    c = card(ai_service=name, **{f"{name}_model": NEWER[name][1]})
    assert "Kosten≈unbekannt" in c._claude_diag() and "$" not in c._claude_diag()


# ------------------------------------------------------------------ 11: another model answered than the one that was asked
def _answers_as(monkeypatch, name, model):
    """The service answers every request with this model's name (None: with none) and a million tokens."""
    reply = _answer(name, model)
    reply["usageMetadata" if name == "gemini" else "usage"] = MILLION[name]
    if model is None:
        del reply["modelVersion" if name == "gemini" else "model"]
    monkeypatch.setattr(askai, "OPENER", types.SimpleNamespace(
        open=lambda req, timeout=None: io.BytesIO(json.dumps(reply).encode())))


def _send(name, asked):
    askai.send(KEYS[name], {"model": asked})
    m = askai.service(name).meter
    return m.usd, m.unpriced, m.model


@each_service
def test_11_another_model_without_a_known_price_is_unknown(monkeypatch, name):
    """Before: the price of the one that was asked."""
    known, new = NEWER[name]
    _answers_as(monkeypatch, name, new)
    assert _send(name, known) == (0, 1, new)


@each_service
def test_11_the_name_of_a_line_is_no_model_with_a_price(monkeypatch, name):
    line = APIS[name].DEFAULT
    _answers_as(monkeypatch, name, line)
    assert APIS[name].price(line) is not None and _send(name, NEWER[name][0]) == (0, 1, line)


@each_service
def test_11_another_model_with_a_known_price_costs_its_own(monkeypatch, name):
    """Not red before: also when the one that was asked has no known price."""
    known, new = NEWER[name]
    _answers_as(monkeypatch, name, known)
    price = APIS[name].price(known)[0]
    assert _send(name, new) == (pytest.approx(price), 0, known)
    cheap = min(APIS[name].PRICES, key=APIS[name].PRICES.get)
    _answers_as(monkeypatch, name, cheap)
    assert _send(name, known) == (pytest.approx(price + APIS[name].price(cheap)[0]), 0, cheap)


@pytest.mark.parametrize("name, asked, dated", [("claude", "claude-opus-5-6", "claude-opus-5-6-20261101"),
                                                ("openai", "gpt-6.2-sol", "gpt-6.2-sol-2026-11-01"),
                                                ("gemini", "gemini-helium", "gemini-helium-001")])
def test_11_the_dated_name_of_the_same_model_is_the_model_that_was_asked(monkeypatch, name, asked, dated):
    """Not red before; the same for an answer that names no model."""
    price = APIS[name].price(asked)[0]
    _answers_as(monkeypatch, name, dated)
    assert _send(name, asked) == (pytest.approx(price), 0, asked)
    _answers_as(monkeypatch, name, None)
    assert _send(name, asked) == (pytest.approx(2 * price), 0, asked)


@pytest.mark.parametrize("name, asked, other", [("claude", "claude-opus-5", "claude-opus-5-9"),
                                                ("openai", "gpt-6-sol", "gpt-6.9-sol"),
                                                ("gemini", "gemini-helium", "gemini-helium-preview-11-2026")])
def test_11_a_longer_name_is_not_always_the_same_model(monkeypatch, name, asked, other):
    _answers_as(monkeypatch, name, other)
    assert _send(name, asked) == (0, 1, other)


@each_service
def test_11_the_card_says_unknown_when_no_answer_had_a_known_price(card, monkeypatch, name):
    known, new = NEWER[name]
    c = card(ai_service=name, **({f"{name}_told": True} if name != "claude" else {}))
    assert "unbekannt" not in c.cl_cost_var.get()
    _answers_as(monkeypatch, name, new)
    askai.send(KEYS[name], {"model": known})
    c._claude_cost_tick()
    text = c.cl_cost_var.get()
    assert "diese Sitzung unbekannt bei 1 Anfragen, diesen Monat unbekannt" in text and "$" not in text
    assert "Ohne 1 Anfragen" not in text
    _answers_as(monkeypatch, name, known)
    askai.send(KEYS[name], {"model": known})
    c._claude_cost_tick()
    text = c.cl_cost_var.get()
    assert "$ bei 2 Anfragen" in text and "Ohne 1 Anfragen" in text and "Sitzung unbekannt" not in text


# ------------------------------------------------------------------ 12: "Neueres Modell" fits what the user picked
def _listed(name, line, *models):
    """The service with this pick (a line or one model) and the list of models it knows."""
    askai.set_model(line, name)
    s = askai.service(name)
    s.choice = askai.Models(s)
    s.choice._key, s.choice._listed = ("x",), [{"id": m, "line": s.api.line_of(m), "active": True} for m in models]
    return s


# per service: the known model, three of the same line without a known price – older to newer
NEW = {"claude": ("claude-opus-5-6", "claude-opus-6", "claude-opus-7", "claude-opus-9"),
       "openai": ("gpt-6.2-sol", "gpt-6.4-sol", "gpt-7-sol", "gpt-9-sol"),
       "gemini": ("gemini-helium", "gemini-5-helium", "gemini-6-helium", "gemini-9-helium")}


@each_service
def test_12_a_model_older_than_the_picked_one_is_not_newer(name):
    known, _a, middle, top = NEW[name]
    assert _listed(name, top, known, middle).choice.newer() == ""
    assert _listed(name, top, known, middle, top).choice.newer() == ""      # nor is the picked one itself
    assert _listed(name, middle, known, middle, top).choice.newer() == top
    assert _listed(name, APIS[name].DEFAULT, known, middle).choice.newer() == middle


@each_service
def test_12_a_refused_model_is_not_offered(name):
    known, first, middle, top = NEW[name]
    s = _listed(name, APIS[name].DEFAULT, known, first, middle, top)
    s.choice._refused.update({top})
    assert s.choice.newer() == middle
    s.choice._refused.update({first, middle})
    assert s.choice.newer() == ""


@each_service
def test_12_the_card_says_so_and_offers_nothing_older_or_refused(card, name):
    known, _a, middle, top = NEW[name]
    c = card(ai_service=name, **{f"{name}_model": top})
    s = _listed(name, top, known, middle)
    c._claude_cost_tick()
    names = [APIS[name].model_name(m) for m in (middle, top)]
    shown = "\n".join(c.cl_model_box.cget("values"))
    assert c.cl_newer_var.get() == "" and names[0] not in shown and names[1] in shown
    askai.set_model(APIS[name].DEFAULT, name)
    c.settings.set(f"{name}_model", APIS[name].DEFAULT)
    c._claude_cost_tick()
    assert names[0] in c.cl_newer_var.get()
    s.choice._refused.add(middle)                                    # it was asked meanwhile: 404
    c._claude_cost_tick()
    assert c.cl_newer_var.get() == "" and names[0] not in "\n".join(c.cl_model_box.cget("values"))


# ------------------------------------------------------------------ 24: a key that could not be erased from the file
def _on_disk(c, name):
    with open(c.settings.path, encoding="utf-8") as f:
        return json.load(f).get(name + "_key", "")


def _told(name):
    return {} if name == "claude" else {f"{name}_told": True}


# half a character (as an old file may hold it) and what is no JSON: neither can be written
@pytest.mark.parametrize("value", ["Halb \ud800", object()], ids=["half a character", "no JSON"])
def test_24_settings_that_cannot_be_written_are_a_failed_save(tmp_path, value, caplog):
    s = config.Settings(str(tmp_path / "settings.json"))
    assert s.save()
    s.set("map_notes", {"m": value})
    assert s.save() is False and "nicht gespeichert" in caplog.text
    s.set("map_notes", {})
    assert s.save()


@each_service
@pytest.mark.parametrize("way", ["button", "field"])
def test_24_a_key_that_stays_in_the_file_is_said(card, name, way):
    c = card(ai_service=name, claude_on=True, **_told(name))
    c.cl_key_var.set(str(KEYS[name]))
    assert c.settings.save() and _on_disk(c, name)
    c.settings.set("map_notes", {"m": "Halb \ud800"})
    if way == "button":
        c._claude_clear()
        c.ok()
    else:
        c.cl_key_var.set("")
    assert _on_disk(c, name) and "kann noch in der Datei" in c.cl_status_var.get()
    assert c.cl_key_var.get() == "" and c._claude_key() == ""
    c.cl_stats_var.set(True)
    c._claude_box()                                                  # another box brings neither the key nor silence
    assert c._claude_key() == "" and "kann noch in der Datei" in c.cl_status_var.get()
    c.settings.set("map_notes", {})
    c._claude_clear()                                                # again, without a second question
    assert not c.questions and _on_disk(c, name) == "" and "kann noch" not in c.cl_status_var.get()


# ------------------------------------------------------------------ 17: what is written into the cut is read before
LONG = ("Sehr langer Untertitel mit vielen Wörtern " * 5)[:editcommands.MAX_SUB].strip()


@pytest.mark.parametrize("mode, ops", [
    ("shorts", []), ("copy", [{"op": "mode", "value": "shorts"}]),
    ("copy", [{"op": "mode", "value": "shorts"}, {"op": "mode", "value": "copy"}])], ids=["short", "made one", "and back"])
@pytest.mark.parametrize("text", ["Knapp entkommen", LONG, " zwei\nZeilen\u202e mit <b>Zeichen</b> "], ids=["words", "long", "odd"])
def test_17_the_step_of_a_subtitle_shows_all_of_its_text(mode, ops, text):
    state = sequence.EditState(parts=[sequence.Part(0.0, 20.0)])
    new, _m, done, skipped = editcommands.apply(
        state, ops[:1] + [{"op": "subtitle", "from": 1, "to": 3, "text": text}] + ops[1:], mode)
    (sub,) = new.short.subs
    assert not skipped and sub.text == editcommands.plain(text, editcommands.MAX_SUB)
    ((words, values),) = [w for op, w in done if op["op"] == "subtitle"]
    assert f"„{sub.text}“" in _(words, **values) and "0:01" in _(words, **values)


# ------------------------------------------------------------------ 7: an answer belongs to the question it was asked with
class _Palette:
    """The search's window, open with the question „wo“ in its field."""

    def __init__(self):
        self.shown, self.errors, self.field, self.permit = [], [], self, None

    def permit_over(self):
        return False

    def text(self):
        return "wo"

    def isVisible(self):
        return True

    def isHidden(self):
        return False

    def show_answer(self, text, ids):
        self.shown.append((text, ids))

    def show_error(self, text):
        self.errors.append(text)


@pytest.fixture
def search(card, monkeypatch):
    """The card's App with an open search and the real Asker – its answers come when ``run`` asks for one."""
    ids = itertools.count(1)
    monkeypatch.setattr("fogscout.app_palette.claude_catalogue",
                        lambda *_a: ([("e1", "Karte")], {"e1": f"s:{next(ids)}"}))      # another catalogue each time
    monkeypatch.setattr(askai.service("openai"), "told", True)

    def make(**values):
        c = card(**dict({"claude_on": True, "claude_stats": True, "openai_told": True}, **values))
        c.settings.set("openai_key", spotify.protect(str(KEYS["openai"])))
        c.cl_key_var.set(str(KEYS["claude"]))
        c.qt = types.SimpleNamespace(palette=_Palette())
        c.events, c._palette_by_id = types.SimpleNamespace(put=lambda e: c._claude_event(*e[1:])), {}
        c._qt_refresh = lambda **_k: None
        c.asker = askai.Asker(lambda kind, **kw: c.events.put(("claude", kind, kw)))     # never started
        c.said = "alt"
        monkeypatch.setattr(askai, "ask", lambda key, *_a: (c.said, ["e1"]))
        monkeypatch.setattr(askai, "request", lambda key, *_a, **_k: {"answer": c.said})
        return c
    return make


@pytest.mark.parametrize("again", ["another service", "the box off and on", "the same once more"])
@pytest.mark.parametrize("kind", ["search", "statistics", "error"])
def test_07_an_earlier_answer_is_not_shown_for_the_later_question(search, monkeypatch, again, kind):
    c = search()

    def ask():
        c._stats_send("wo", {}) if kind == "statistics" else c._palette_ask("wo")
    if kind == "error":
        def fail(*_a):
            raise askai.AskError("busy")
        monkeypatch.setattr(askai, "ask", fail)
    ask()
    first = c.asker._jobs.get_nowait()                               # on its way to the first service
    if again == "another service":
        c.settings.set("ai_service", "openai")
        askai.recheck()
    elif again == "the box off and on":
        for on in (False, True):
            for var in (c.cl_on_var, c.cl_stats_var):
                var.set(on)
            c._claude_setting()
    ask()
    second = c.asker._jobs.get_nowait()
    assert first[2] == second[2] == "wo" and c._palette_permit.holds()
    c.asker._do(*first)                                              # the first answer comes last
    assert c.qt.palette.shown == [] and c.qt.palette.errors == []    # nothing: the second is still on its way
    c.said = "neu"
    c.asker._do(*second)
    if kind == "error":
        assert len(c.qt.palette.errors) == 1
    else:
        assert c.qt.palette.shown == [("neu", ["s:2"] if kind == "search" else [])] and c.qt.palette.errors == []


def test_07_a_waiting_question_that_loses_its_key_says_nothing_for_the_later_one(search):
    c = search()
    c._palette_ask("wo")
    first, posted = c._palette_permit, []
    c._palette_permit = askai.Permit(c._claude_key)                  # asked again meanwhile
    c.events = types.SimpleNamespace(put=lambda e: (posted.append(e), c._claude_event(*e[1:])))
    c.asker.drop(KEYS["claude"])
    assert c.asker._jobs.qsize() == 0 and [e[2]["permit"] for e in posted] == [first]      # it did happen
    assert c.qt.palette.errors == [] and c.qt.palette.shown == []


# ------------------------------------------------------------------ 28: settings replaced, but no restart
RESTART = "bitte zuerst Fog Scout neu starten"
CONTROLS = ("service", "on", "editor", "image", "frame", "stats", "model", "key", "test", "clear")


@pytest.fixture
def replaced(card, tmp_path, monkeypatch):
    """The card after „Einstellungen importieren“ or „Alle Einstellungen zurücksetzen“ whose restart did not come."""
    starts = []
    monkeypatch.setattr("fogscout.restart.spawn_helper", lambda *_a: bool(starts.append(1)))
    monkeypatch.setattr(askai, "_blocked", False)

    def make(way, before, after=(), used=lambda c: None):
        c = card(**before)
        c.cl_key_var.set(str(KEYS[c._ai_name()]))
        used(c)
        starts.clear()
        c.told, c.data_dir, c.root_dir = [], str(tmp_path), str(tmp_path)
        c._inform = lambda title, text: c.told.append(text)
        c._restart_blocked = lambda title: False
        c._quit_phase1 = lambda again: True
        c._no_bar_defaults = lambda data: None
        tab = app_settings.SettingsTab
        c._settings_replaced = types.MethodType(tab._settings_replaced, c)
        if way == "import":
            tab._import_settings_go(c, "other.json", dict(copy.deepcopy(config.DEFAULTS), **dict(after)))
        else:
            c._reset_all_settings_go = types.MethodType(tab._reset_all_settings_go, c)
            c._reset_all_settings_go()
        assert c.told == ["Bitte das Programm jetzt neu starten."] and askai._blocked and len(starts) == 1
        return c
    return make


def _shown(c):
    boxes = {"claude_on": c.cl_on_var, "claude_editor": c.cl_editor_var, "claude_image": c.cl_image_var,
             "claude_frame": c.cl_frame_var, "claude_stats": c.cl_stats_var}
    return dict({k: bool(v.get()) for k, v in boxes.items()}, service=c.cl_service_var.get(), key=c.cl_key_var.get(),
                model=c.cl_model_var.get(), status=c.cl_status_var.get())


@pytest.mark.parametrize("way, before, after, service", [
    ("import", {"claude_on": True, "claude_stats": True}, {"ai_service": "openai", "claude_image": True, "openai_model": "luna"},
     "ChatGPT"),
    ("import", {"ai_service": "gemini", "gemini_told": True}, {"claude_editor": True, "claude_model": "haiku"}, "Claude"),
    ("reset", {"ai_service": "openai", "openai_told": True, "claude_on": True, "claude_frame": True}, {}, "Claude")])
def test_28_after_a_restart_that_failed_the_card_shows_the_new_settings_only(replaced, way, before, after, service):
    c = replaced(way, before, after)
    st, shown = c.settings, _shown(c)
    assert all(shown[k] == bool(st.get(k)) for k in shown if k.startswith("claude_"))
    assert shown["service"].startswith(service) and shown["key"] == str(c._claude_key())
    assert shown["model"] == dict(c._ai_models())[askai.service(c._ai_name()).pick]
    assert askai.service(c._ai_name()).line == (st.get(c._ai_name() + "_model") or askai.service(c._ai_name()).api.DEFAULT)
    assert RESTART in shown["status"] and service in shown["status"]
    others = {"Claude ", "ChatGPT ", "Gemini "} - {service + " "}
    assert not [t for t in others if t in c.w["st.more.cl_on"].cget("text") + c.w["st.more.cl_text"].cget("text")]
    assert all(c.w["st.more.cl_" + k].cget("state") == "disabled" for k in CONTROLS)


def test_28_until_the_restart_no_click_makes_the_card_say_something_else(replaced):
    """The steps of „Einrichten“ have controls of their own, with the same values."""
    c = replaced("import", {"claude_on": True}, {"claude_image": True})
    before, data = _shown(c), copy.deepcopy(c.settings.data)
    c.cl_stats_var.set(True)
    c._claude_box()
    c.cl_key_var.set("")
    c.cl_key_var.set(str(KEYS["claude"])[:-1] + "z")
    c.pick("Gemini (Google)")
    c.cl_model_var.set("Haiku")
    c._claude_setting()
    c._claude_clear()
    c._claude_test()
    c._claude_cost_tick()
    assert _shown(c) == before and c.settings.data == data and not c.questions


def test_28_a_key_only_for_this_session_is_not_shown_as_one_that_stays(replaced, monkeypatch):
    def cannot(_text):
        raise spotify.CannotProtect
    monkeypatch.setattr(spotify, "protect", cannot)
    c = replaced("import", {"claude_on": True}, {"claude_on": True})
    assert c.cl_key_var.get() == "" and RESTART in c.cl_status_var.get()


def test_28_a_card_that_fails_does_not_stop_the_restart(replaced, monkeypatch, caplog):
    """Not red before."""
    monkeypatch.setattr("fogscout.app_palette.PaletteMixin._ai_replaced", lambda self: 1 / 0)
    replaced("import", {"claude_on": True})
    assert "ZeroDivisionError" in caplog.text


# ------------------------------------------------------------------ first review: what was learnt with a key is that key's
def _other(name):
    """Another key of the same service."""
    key = askai.Key(name, str(KEYS[name])[:-1] + "z")
    askai.keep(key)
    return key


@pytest.fixture
def chooser(monkeypatch):
    """The service with a fresh chooser that finds the known and a newer model for every key."""
    def make(name, pick=""):
        s = askai.service(name)
        monkeypatch.setattr(s, "choice", askai.Models(s))
        monkeypatch.setattr(s, "told", True)
        askai.set_model(pick, name)
        rows = [{"id": m, "line": s.api.line_of(m), "active": True} for m in reversed(NEWER[name])]
        monkeypatch.setattr(s.api, "available", lambda key: list(rows))
        askai.keep(KEYS[name])
        return s
    yield make
    for name in askai.SERVICES:
        askai.keep(KEYS[name])


LATE = {"refused": (askai.AskError("gone", "x", 404), "_refused"), "overloaded": (askai.AskError("busy", "x", 529), "_resting"),
        "timeout": (askai.AskError("net", "TimeoutError"), "_resting"), "answered": (None, "_proven"), "used": (None, "used")}


@each_service
@pytest.mark.parametrize("again", [False, True], ids=["another key", "the same key again"])
@pytest.mark.parametrize("late", LATE)
def test_r1_06_what_an_old_key_learns_late_says_nothing_about_the_new_one(chooser, monkeypatch, name, late, again):
    s, new = chooser(name, NEWER[name][1]), KEYS[name] if again else _other(name)
    (error, where), sent = LATE[late], []

    def send(key, *_a):
        sent.append(s.exact)
        askai.forget(KEYS[name])
        askai.keep(new)
        s.choice._load(new)
        if error is not None:
            raise error
        return {}
    monkeypatch.setattr(askai, "send", send)
    told = "answered"
    try:
        s.choice.deliver(KEYS[name], lambda m: {}, 5)
    except askai.AskError as e:
        told = e.kind
    assert sent == [s.exact] and s.choice._key == askai._print(new)      # asked once, and the key changed meanwhile
    assert told == ("answered" if error is None else "changed" if again else "nokey")
    assert not getattr(s.choice, where) and len(s.choice._listed) == 2


@each_service
@pytest.mark.parametrize("fails", [False, True], ids=["a list", "an error"])
def test_r1_06_nor_does_a_list_that_comes_late(chooser, monkeypatch, name, fails):
    s, new = chooser(name), _other(name)
    rows = s.api.available(None)

    def available(key):
        if key != KEYS[name]:
            return rows
        askai.forget(KEYS[name])
        s.choice._load(new)
        if fails:
            raise askai.AskError("auth", "x", 401)
        return []
    monkeypatch.setattr(s.api, "available", available)
    try:
        s.choice._load(KEYS[name])
    except askai.AskError:
        pass
    assert s.choice._listed == rows and s.choice._ask_again is not None


@each_service
def test_r1_06_a_question_with_an_erased_key_does_not_begin_again_for_all(chooser, name):
    s, new = chooser(name), _other(name)
    s.choice._load(new)
    s.choice._refused.add(NEWER[name][1])
    askai.forget(KEYS[name])
    with pytest.raises(askai.AskError):
        s.choice._load(KEYS[name])
    assert s.choice._key == askai._print(new) and s.choice._refused == {NEWER[name][1]}


@each_service
def test_r1_18_the_notice_and_the_list_say_the_same(card, name):
    """A model is refused between the two."""
    known, _a, middle, top = NEW[name]
    c = card(ai_service=name, **_told(name))
    s = _listed(name, APIS[name].DEFAULT, known, middle, top)
    real, asked = s.choice.newer, []

    def newer():
        asked.append(1)
        said = real()
        s.choice._refused.add(top)
        return said
    s.choice.newer = newer
    c._ai_models_show()
    c._ai_newer_show()
    for _i in range(3):
        boxes = "\n".join(c.cl_model_box.cget("values"))
        for m in (middle, top):
            assert (APIS[name].model_name(m) in boxes) == (APIS[name].model_name(m) in c.cl_newer_var.get())
        c._claude_cost_tick()
    assert APIS[name].model_name(middle) in c.cl_newer_var.get()


@each_service
@pytest.mark.parametrize("digits", [5, 4301])
def test_r1_19_a_damaged_model_name_does_not_stop_the_program(card, name, digits):
    """More than 4300 digits are no number for Python. Not red before for Claude."""
    odd = {"claude": "claude-opus-{}", "openai": "gpt-{}-sol", "gemini": "gemini-{}-helium"}[name].format("9" * digits)
    c = card(**dict({"ai_service": name, f"{name}_model": odd}, **_told(name)))
    s = askai.service(name)
    assert s.pick == s.api.DEFAULT and s.api.line_of(odd) == "" and s.api.version_of(odd) == (0,) and s.api.model_name(odd) == ""
    assert odd not in "\n".join(c.cl_model_box.cget("values"))
    data = {f"{name}_model": odd}
    askai.lines_only(data)
    assert askai._answered_by(s.api, s.api.MODELS[s.api.DEFAULT], odd) == odd


# ------------------------------------------------------------------ first review: the card
def test_r1_12_the_later_check_of_the_key_counts(card, monkeypatch):
    jobs = []
    monkeypatch.setattr("fogscout.app_palette.threading.Thread",
                        lambda target=None, **_k: types.SimpleNamespace(start=lambda: jobs.append(target)))
    c = card(claude_on=True)
    c.cl_key_var.set(str(KEYS["claude"]))
    c.events = types.SimpleNamespace(put=lambda e: c._claude_event(*e[1:]))
    c._claude_test()
    c._claude_test()

    def refused(*_a, **_k):
        raise askai.AskError("auth", "x", 401)
    monkeypatch.setattr(askai, "ask", lambda *_a, **_k: ("ok", []))
    jobs[0]()
    assert "prüfe den Key" in c.cl_status_var.get()                  # the later one is still on its way
    monkeypatch.setattr(askai, "ask", refused)
    jobs[1]()
    said = c.cl_status_var.get()
    assert "nicht angenommen" in said
    monkeypatch.setattr(askai, "ask", lambda *_a, **_k: ("ok", []))
    jobs[0]()
    assert c.cl_status_var.get() == said


@each_service
def test_r1_13_a_deletion_that_fails_again_is_said_again(card, name):
    c = card(ai_service=name, claude_on=True, **_told(name))
    c.cl_key_var.set(str(KEYS[name]))
    real, c.settings.save = c.settings.save, lambda: False
    c._claude_clear()
    c.ok()
    assert "kann noch in der Datei" in c.cl_status_var.get()
    c.cl_key_var.set("sk")                                           # typed since: no key
    assert "kann noch in der Datei" in c.cl_status_var.get() and "sieht nicht wie" in c.cl_status_var.get()
    c._claude_clear()
    assert "kann noch in der Datei" in c.cl_status_var.get() and c.cl_key_var.get() == "" and not c.questions
    c.settings.save = real
    c._claude_clear()
    assert "kann noch" not in c.cl_status_var.get() and _on_disk(c, name) == ""


@each_service
def test_r1_14_the_card_and_the_diagnosis_name_who_answered(card, name):
    known, new = NEWER[name]
    c, api = card(ai_service=name, **{f"{name}_model": new}, **_told(name)), APIS[name]
    askai.service(name).meter.add(known, MILLION[name])              # another one answered, with a known price
    c._claude_cost_tick()
    text = c.cl_cost_var.get()
    assert f"Zuletzt benutzt: {api.model_name(known)}" in text and "Kosten: unbekannt" in text and api.model_name(new) in text
    assert f"zuletzt={api.model_name(known)}," in c._claude_diag()


def test_r1_15_the_requests_without_a_price_are_counted_for_each_time(card):
    known, new = NEWER["claude"]
    m, month = askai.service("claude").meter, time.strftime("%Y-%m")
    c = card(claude_spent={month: 2.0}, claude_unpriced={month: 3})
    m.add(known, MILLION["claude"])
    c._claude_cost_tick()
    assert "0 in dieser Sitzung, 3 in diesem Monat" in c.cl_cost_var.get()
    m.add(new, MILLION["claude"])
    c._claude_cost_tick()
    assert "1 in dieser Sitzung, 4 in diesem Monat" in c.cl_cost_var.get()
    c.settings.set("claude_unpriced", {month: 0})                    # a new month: none asked in it
    c._claude_cost_show()
    assert "1 in dieser Sitzung, 0 in diesem Monat" in c.cl_cost_var.get()
    c.settings.set("claude_unpriced", {month: 1})
    c._claude_cost_show()
    assert "Ohne 1 Anfragen an ein Modell" in c.cl_cost_var.get()


def test_r1_16_a_small_known_amount_is_not_unknown(card):
    c, m = card(), askai.service("claude").meter
    m.add(NEWER["claude"][1], MILLION["claude"])
    m.add(NEWER["claude"][0], {"input_tokens": 1})
    assert 0 < m.usd < 0.0005 and "Kosten≈<0.001 $ (ohne 1 Anfragen mit unbekanntem Preis)" in c._claude_diag()


@each_service
@pytest.mark.parametrize("way", ["import", "reset"])
def test_r1_20_after_the_replacement_nothing_of_the_old_key_is_shown(replaced, monkeypatch, name, way):
    known, new = NEWER[name]
    s, seen = askai.service(name), []
    monkeypatch.setattr(s, "choice", askai.Models(s))

    def used(c):
        """The old key's list, its last model and what it cost, as after a question."""
        s.choice._load(c._claude_key())
        s.choice.used[s.pick] = known
        s.meter.add(known, MILLION[name])
        c._claude_cost_tick()
        seen.append((c.cl_newer_var.get(), c.cl_cost_var.get()))
    monkeypatch.setattr(s.api, "available",
                        lambda _k: [{"id": m, "line": s.api.line_of(m), "active": True} for m in (new, known)])
    before = dict({"ai_service": name, "claude_on": True}, **_told(name))
    c = replaced(way, before, dict(before, claude_on=False) if way == "import" else {}, used)
    assert s.api.model_name(new) in seen[0][0] and "$" in seen[0][1]                 # it was there
    assert s.choice._listed == [] and s.choice.used == {}
    assert c.cl_newer_var.get() == "" and c.cl_cost_var.get() == "" and s.api.model_name(new) not in "\n".join(
        c.cl_model_box.cget("values"))
    s.choice._listed = [{"id": new, "line": s.api.line_of(new), "active": True}]     # not even later
    c._claude_cost_tick()
    c._ai_newer_show()
    assert c.cl_newer_var.get() == "" and c.cl_cost_var.get() == ""


def test_r1_21_the_list_of_connections_says_that_a_restart_is_due(replaced):
    def claude(c):
        return next(row[2:] for row in overview.connections(c) if row[0] == "claude")
    c = replaced("import", {"claude_on": True}, {"claude_on": True})
    assert claude(c) == ("Neustart nötig", "warn")
    c.settings.data["claude_on"] = False
    assert claude(c)[0] == "aus"


@pytest.mark.parametrize("key, disabled", [("st.more.cl_key", True), ("st.more.cl_test", True), ("st.more.cl_keys", False)])
def test_r1_21_the_window_of_steps_has_the_same_locked_controls(replaced, monkeypatch, key, disabled):
    c = replaced("import", {"claude_on": True}, {"claude_on": True})
    c._qt_reg = c.w
    twin = app_settings.SettingsTab._guide_twin(c, c.ui_root, key)
    assert (str(twin._opts.get("state")) == "disabled") == disabled
    monkeypatch.setattr(askai, "_blocked", False)
    assert str(app_settings.SettingsTab._guide_twin(c, c.ui_root, key)._opts.get("state")) != "disabled"


def test_r1_26_the_words_of_the_log_are_translated():
    text = "KI-Karte nach dem Ersetzen der Einstellungen"
    assert i18n_en.EN[text]
    for code in ("it", "ru", "zh", "ja", "ko"):                      # each table itself: i18n.table fills a gap with English
        words = importlib.import_module(f"fogscout.i18n_{code}").T.get(text)
        assert words and words != i18n_en.EN[text], code


# ------------------------------------------------------------------ second review: the key on the disk, the pick of a model
@each_service
def test_r2_13_a_new_key_does_not_hide_that_the_old_one_is_still_in_the_file(card, name):
    c = card(ai_service=name, claude_on=True, **_told(name))
    c.cl_key_var.set(str(KEYS[name]))
    assert "verschlüsselt gespeichert" in c.cl_status_var.get() and spotify.unprotect(_on_disk(c, name)) == str(KEYS[name])
    real, c.settings.save = c.settings.save, lambda: False
    c._claude_clear()
    c.ok()
    c.cl_key_var.set(str(_other(name)))
    for _i in range(2):
        assert "in der Datei" in c.cl_status_var.get() and "verschlüsselt gespeichert" not in c.cl_status_var.get()
        c._claude_clear()                                            # tried again: still not written
    assert c._claude_key() == c.cl_key_var.get() == str(_other(name)) and not c.questions
    c.settings.save = real
    c._claude_clear()                                                # and again: the old one is gone, the new one is not
    assert "in der Datei" not in c.cl_status_var.get() and "verschlüsselt gespeichert" in c.cl_status_var.get()
    assert c._claude_key() == c.cl_key_var.get() == spotify.unprotect(_on_disk(c, name)) == str(_other(name))
    c._claude_clear()                                                # now it is about the new one: asked, then deleted
    assert len(c.questions) == 1
    c.ok()
    assert c._claude_key() == _on_disk(c, name) == ""


@each_service
def test_r2_13_a_key_is_called_stored_only_once_it_is(card, name):
    c = card(ai_service=name, claude_on=True, **_told(name))
    real, c.settings.save = c.settings.save, lambda: False
    c.cl_key_var.set(str(KEYS[name]))
    said = c.cl_status_var.get()
    assert "verschlüsselt gespeichert" not in said and "nicht gespeichert" in said and "in der Datei" not in said
    c.settings.save = real
    assert c.settings.save()                                         # any save that works, whoever asked for it
    c._claude_setting(save=False)
    assert "verschlüsselt gespeichert" in c.cl_status_var.get() and _on_disk(c, name)


def test_r2_13_a_key_that_cannot_be_encrypted_does_not_hide_it_either(card, monkeypatch):
    c = card(claude_on=True)
    c.cl_key_var.set(str(KEYS["claude"]))
    real, c.settings.save = c.settings.save, lambda: False
    c._claude_clear()
    c.ok()

    def cannot(_text):
        raise spotify.CannotProtect
    monkeypatch.setattr(spotify, "protect", cannot)
    c.cl_key_var.set(str(_other("claude")))
    assert "nur für diese Sitzung" in c.cl_status_var.get() and "in der Datei" in c.cl_status_var.get()
    c.settings.save = real
    c._claude_clear()
    assert "in der Datei" not in c.cl_status_var.get() and _on_disk(c, "claude") == ""
    assert c._claude_key() == str(_other("claude"))


@each_service
@pytest.mark.parametrize("why", ["refused", "gone from the list", "inactive"])
def test_r2_28_a_model_that_is_not_offered_any_more_is_not_picked(card, name, why):
    c, new = card(ai_service=name, claude_on=True, **_told(name)), NEWER[name][1]
    s = askai.service(name)
    s.choice._listed = [{"id": new, "line": s.api.line_of(new), "active": True}]
    askai.set_model(s.api.line_of(new), name)
    c.settings.set(f"{name}_model", s.api.line_of(new))
    c._ai_models_show()
    was, shown = s.pick, c.cl_model_var.get()
    text = next(t for v, t in c._ai_models() if v == new)            # the box still offers it
    if why == "refused":
        s.choice._refused.add(new)
    elif why == "inactive":
        s.choice._listed[0]["active"] = False
    else:
        s.choice._listed = []
    c.cl_model_var.set(text)
    c._claude_setting()
    assert s.pick == c.settings.get(f"{name}_model") == was and c.cl_model_var.get() == shown
    assert s.choice.candidates(s.pick) and text not in c.cl_model_box.cget("values")


@each_service
def test_r2_28_a_model_that_is_still_offered_can_be_picked(card, name):
    """Not red before."""
    c, new = card(ai_service=name, claude_on=True, **_told(name)), NEWER[name][1]
    s = askai.service(name)
    s.choice._listed = [{"id": new, "line": s.api.line_of(new), "active": True}]
    askai.set_model(s.api.line_of(new), name)
    c.settings.set(f"{name}_model", s.api.line_of(new))
    c._ai_models_show()
    c.cl_model_var.set(next(t for v, t in c._ai_models() if v == new))
    c._claude_setting()
    assert s.pick == new == c.settings.get(f"{name}_model")
    c.cl_image_var.set(True)                                         # another click leaves the pick, also a refused one
    s.choice._refused.add(new)
    c._claude_box()
    assert s.pick == new


def test_r2_29_the_newer_model_shown_is_one_of_the_line_just_picked(card):
    c, s = card(claude_on=True), askai.service("claude")
    s.choice._listed = [{"id": "claude-opus-9", "line": "opus", "active": True},
                        {"id": "claude-haiku-7", "line": "haiku", "active": True}]
    c._ai_models_show()
    assert "claude-opus-9" in dict(c._ai_models())
    c.cl_model_var.set(dict(c._ai_models())["haiku"])
    c._claude_setting()
    assert s.pick == "haiku" and "claude-haiku-7" in dict(c._ai_models()) and "claude-opus-9" not in dict(c._ai_models())
    name = s.api.model_name
    assert name("claude-haiku-7") in c.cl_newer_var.get() and name("claude-opus-9") not in c.cl_newer_var.get()


# ------------------------------------------------------------------ „Export prüfen“: boxes the export does not apply all along
BOX = [0.1, 0.1, 0.2, 0.2]


@pytest.mark.parametrize("window, parts, partly", [
    (None, [(2, 9)], False),
    ((0, 20), [(2, 9)], False),
    ((2, 9), [(2, 9)], False),                                       # exactly as long as the clip
    ((3, 20), [(2, 9)], True),                                       # begins later
    ((0, 8), [(2, 9)], True),                                        # ends earlier
    ((12, 20), [(2, 9)], True),                                      # never in the cut: hidden in the stills only
    ((0, 9), [(2, 5), (7, 9)], False),                               # the gap between the clips is not shown
    ((0, 9), [(2, 5), (7, 12)], True),                               # the second clip runs on
    ((0, 9), [(4, 4.04, 3.0)], False),                               # a still at second 4, held for three seconds
    ((5, 9), [(4, 4.04, 3.0)], True)])
def test_r2_b_a_box_that_does_not_hold_for_all_the_cut_shows(window, parts, partly):
    box = BOX + list(window or ())
    parts = [clipedit.Part(p[0], p[1], hold=p[2] if len(p) > 2 else 0.0) for p in parts]
    assert clipedit.boxes_partly([BOX, box], parts) == ([box] if partly else [])
    assert clipedit.boxes_partly([box], [dataclasses.replace(p, src=1) for p in parts]) == ([box] if partly else [])
    assert clipedit.boxes_partly([box], []) == clipedit.boxes_partly([], parts) == []
