"""FSC-0028: what the program says about the AI services is exact – costs, notices, the search, the card – the parts without
a window. The number in a test's name is the finding's (CODEX-REVIEW-002). No network, made-up keys only."""
import copy
import io
import itertools
import json
import types

import pytest

from fogscout import app_settings, askai, config, editcommands, sequence, spotify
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
    monkeypatch.setattr("fogscout.restart.spawn_helper", lambda *_a: False)
    monkeypatch.setattr(askai, "_blocked", False)

    def make(way, before, after=()):
        c = card(**before)
        c.cl_key_var.set(str(KEYS[c._ai_name()]))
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
        assert c.told == ["Bitte das Programm jetzt neu starten."] and askai._blocked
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
    monkeypatch.setattr("fogscout.app_palette.PaletteMixin._ai_replaced", lambda self: 1 / 0, raising=False)
    replaced("import", {"claude_on": True})
