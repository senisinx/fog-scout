"""FSC-0016: ChatGPT as an AI service (askopenai.py), the choice of the service in the settings and what must never
happen with it – no network: a fake opener records the requests."""
import io
import json
import os
import subprocess
import time
import urllib.error
from types import SimpleNamespace

import pytest
from PIL import Image

from fogscout import (app_palette, askai, askclaude, askopenai, config, editcommands, highlights, i18n, imageclaude,
                      obsrec, statsclaude, textfind, uimodel)

CLAUDE = "sk-ant-api03-" + "x" * 40
OPENAI = askai.Key("openai", "sk-" + "proj-" + "o" * 40)
AVAILABLE = askopenai.available             # the real one – conftest replaces it in every test
SCHEMAS = {"search": askai.SCHEMA, "stats": statsclaude.SCHEMA, "edit": editcommands.SCHEMA, "moments": highlights.SCHEMA,
           "check": highlights.CHECK_SCHEMA, "thumb": highlights.THUMB_SCHEMA, "names": textfind.SCHEMA,
           "image": imageclaude.SCHEMA}


def _reply(answer, model="gpt-6.2-sol", **more):
    text = answer if isinstance(answer, str) else json.dumps(answer)
    return {"model": model, "status": "completed", "output": [
        {"type": "reasoning", "summary": []},
        {"type": "message", "role": "assistant", "content": [{"type": "output_text", "text": text}]}],
        "usage": {"input_tokens": 1000, "output_tokens": 100}} | more


class Opener:
    """OpenAI's API; ``fails``: model → (HTTP status, error body)."""

    def __init__(self, answer=None, models=(), fails=None):
        self.answer, self.models, self.fails = answer or {"answer": "ok", "ids": ["a"]}, models, fails or {}
        self.requests, self.bodies = [], []

    def open(self, req, timeout=None):
        self.requests.append(req)
        if req.get_method() == "GET":
            return io.BytesIO(json.dumps({"data": list(self.models)}).encode())
        body = json.loads(req.data)
        self.bodies.append(body)
        if body["model"] in self.fails:
            code, err = self.fails[body["model"]]
            raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(json.dumps({"error": err}).encode()))
        return io.BytesIO(json.dumps(_reply(self.answer, body["model"])).encode())


@pytest.fixture
def openai(monkeypatch):
    def make(**kw):
        o = Opener(**kw)
        monkeypatch.setattr(askai, "OPENER", o)
        monkeypatch.setattr(askai.service("openai"), "told", True)
        monkeypatch.setattr(askai.service("openai"), "line", "sol")
        if "models" in kw:
            monkeypatch.setattr(askopenai, "available", AVAILABLE)
        return o
    return make


# ------------------------------------------------------------------ keys
def test_no_service_takes_a_key_of_the_other():
    """A bare text counts as Claude's key, so the form alone must keep them apart as well."""
    assert askopenai.valid_key(OPENAI) and not askopenai.valid_key(CLAUDE)
    assert askclaude.valid_key(CLAUDE) and not askclaude.valid_key(OPENAI) and not askclaude.valid_key(str(OPENAI))
    assert not askai.valid_key(askai.Key("openai", CLAUDE)) and not askai.valid_key(askai.Key("claude", OPENAI))
    assert not any(askopenai.valid_key(k) for k in ("", None, "sk-", "sk-kurz", "sk-mit leer " + "x" * 30, "x" * 40))


@pytest.mark.parametrize("key", [askai.Key("openai", CLAUDE), askai.Key("claude", OPENAI), str(OPENAI)])
def test_a_key_in_the_wrong_place_is_never_sent(openai, key):
    o = openai()
    with pytest.raises(askai.AskError) as e:
        askai.ask(key, "question", [("a", "A")])
    assert e.value.kind == "auth" and o.requests == []


def test_each_key_goes_only_to_its_own_host_in_the_header(openai):
    o = openai(models=[{"id": "gpt-6.2-sol"}])
    askai.ask(OPENAI, "question", [("a", "A")])
    assert [r.full_url for r in o.requests] == [askopenai.MODELS_URL, askopenai.ENDPOINT]
    for r in o.requests:
        assert r.host == "api.openai.com" and dict(r.header_items())["Authorization"] == "Bearer " + OPENAI
        assert OPENAI not in r.full_url and OPENAI not in (r.data or b"").decode()
        assert "X-api-key" not in dict(r.header_items())
    assert o.requests[0].data is None


# ------------------------------------------------------------------ the request
def test_the_request_has_the_text_the_picture_the_talk_and_is_never_stored(openai):
    o = openai(answer={"a": "b"})
    picture = {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "QUJD"}}
    schema = {"type": "object", "additionalProperties": False, "required": ["a"], "properties": {"a": {"type": "string"}}}
    talk = [{"role": "user", "content": [picture, {"type": "text", "text": "before"}]},
            {"role": "assistant", "content": '{"question": "which?"}'}]
    assert askai.request(OPENAI, "Sys", [askai.cached("fixed"), {"type": "text", "text": "Wish"}], schema, 2048,
                         [picture], talk) == {"a": "b"}
    shown = {"type": "input_image", "image_url": "data:image/jpeg;base64,QUJD", "detail": "original"}
    assert o.bodies == [{
        "model": "gpt-6.2-sol", "instructions": "Sys",
        "input": [{"role": "user", "content": [shown, {"type": "input_text", "text": "before"}]},
                  {"role": "assistant", "content": '{"question": "which?"}'},
                  {"role": "user", "content": [shown, {"type": "input_text", "text": "fixed"},
                                               {"type": "input_text", "text": "Wish"}]}],
        "text": {"format": {"type": "json_schema", "name": "answer", "strict": True, "schema": schema}},
        "reasoning": {"effort": "low"}, "max_output_tokens": 16384, "store": False}]


@pytest.mark.parametrize("name", SCHEMAS)
def test_every_schema_becomes_a_strict_one_and_the_original_stays(name):
    """OpenAI's strict mode: every field required, no other fields; what was optional may be null."""
    before = json.dumps(SCHEMAS[name])
    seen = []

    def walk(old, new):
        if "properties" in old:
            seen.append(1)
            assert new["required"] == list(old["properties"]) and new["additionalProperties"] is False
            for k, v in old["properties"].items():
                optional = k not in old["required"]
                assert ("null" in new["properties"][k]["type"]) is optional, k
                assert "enum" not in v or (None in new["properties"][k]["enum"]) is optional
                walk(v, new["properties"][k])
        if "items" in old:
            walk(old["items"], new["items"])
    walk(SCHEMAS[name], askopenai.strict_schema(SCHEMAS[name]))
    assert seen and json.dumps(SCHEMAS[name]) == before


def test_a_null_for_an_optional_field_reads_as_left_out():
    data = askopenai.reply_json(_reply({"summary": "s", "question": None, "ops": [
        {"op": "censor", "x": 0.0, "y": 0.1, "at": None, "text": None}]}))
    assert data == {"summary": "s", "ops": [{"op": "censor", "x": 0.0, "y": 0.1}]}


# ------------------------------------------------------------------ answers and errors
@pytest.mark.parametrize("reply,kind", [
    ([], "bad"), ({}, "bad"), (_reply("kein JSON"), "bad"), (_reply("[1]"), "bad"), ({"output": [None, {"type": "message"}]}, "bad"),
    (_reply('{"a": 1', status="incomplete", incomplete_details={"reason": "max_output_tokens"}), "long"),
    (_reply("", status="incomplete", incomplete_details={"reason": "content_filter"}), "refused"),
    ({"output": [{"type": "message", "content": [{"type": "refusal", "refusal": "no"}]}]}, "refused"),
    ({"status": "failed", "error": {"code": "server_error"}}, "busy")])
def test_an_unusable_answer_has_a_kind(reply, kind):
    with pytest.raises(askai.AskError) as e:
        askopenai.reply_json(reply)
    assert e.value.kind == kind


@pytest.mark.parametrize("code,err,kind", [
    (401, {}, "auth"), (403, {}, "denied"), (429, {}, "rate"), (429, {"type": "insufficient_quota"}, "quota"),
    (429, {"type": "rate_limit_error", "code": "slow_down"}, "rate"), (429, {"code": "project_spend_limit_exceeded"}, "quota"),
    (429, {"code": "credit_balance_exhausted"}, "quota"), (400, {}, "request"), (503, {}, "busy"), (404, {}, "dearer"),
    (403, {"code": "model_not_found"}, "denied"), (400, {"code": "model_not_found"}, "request")])
def test_an_http_error_has_a_kind_with_words(openai, code, err, kind):
    openai(fails={m: (code, err) for m in askopenai.MODELS.values()})
    with pytest.raises(askai.AskError) as e:
        askai.ask(OPENAI, "question", [("a", "A")])
    assert e.value.kind == kind and askai.error_text(kind) != askai.error_text("net")


# ------------------------------------------------------------------ models and cost
def test_the_newest_of_the_line_answers_and_never_a_dearer_line(openai, monkeypatch):
    for mid in ("gpt-6.4-sol", "gpt-6.4-sol-2026-12-01", "gpt-6.5-sol"):
        monkeypatch.setitem(askopenai.PRICES, mid, askopenai.price("sol"))
    rows = [{"id": m} for m in ("gpt-6.3-astra", "gpt-6.2-sol", "gpt-6.4-sol", "gpt-6.4-sol-2026-12-01", "gpt-6.1-terra",
                               "gpt-6-luna", "gpt-6.9-sol-audio", "o9", "dall-e-9")]
    rows += [{"id": "gpt-7-sol", "shutdown_date": "2020-01-01"}, {"id": "gpt-6.5-sol", "shutdown_date": "2099-01-01"}, 5, {}]
    o = openai(models=rows)
    askai.ask(OPENAI, "question", [("a", "A")])
    assert [b["model"] for b in o.bodies] == ["gpt-6.4-sol"]
    askai.service("openai").choice._forget()
    o = openai(models=rows, fails={m: (404, {}) for m in ("gpt-6.4-sol", "gpt-6.4-sol-2026-12-01", "gpt-6.5-sol", "gpt-6.2-sol")})
    with pytest.raises(askai.AskError):
        askai.ask(OPENAI, "question", [("a", "A")])                  # MAX_TRIES models, all of the line
    askai.ask(OPENAI, "question", [("a", "A")])                      # the next question: a cheaper line
    asked = [b["model"] for b in o.bodies]
    assert asked[-1] == "gpt-6.1-terra" and not any("astra" in m for m in asked)


def test_without_an_equally_cheap_model_it_stops_and_says_so(openai):
    o = openai(models=[{"id": "gpt-6.2-sol"}, {"id": "gpt-6-luna"}], fails={"gpt-6-luna": (404, {})})
    askai.set_model("luna", "openai")
    with pytest.raises(askai.AskError) as e:
        askai.ask(OPENAI, "question", [("a", "A")])
    assert e.value.kind == "dearer" and [b["model"] for b in o.bodies] == ["gpt-6-luna"]
    assert "teureres" in askai.error_text("dearer")


def test_the_lines_are_sorted_by_price_and_the_cost_counts_the_cache():
    for api in (askclaude, askopenai):
        prices = [api.price(x) for x in api.LINES]
        assert prices == sorted(prices, reverse=True)
    usage = {"input_tokens": 1_000_000, "output_tokens": 100_000,
             "input_tokens_details": {"cached_tokens": 500_000, "cache_write_tokens": 100_000}}
    assert askopenai.cost_usd("gpt-6.2-sol", usage) == pytest.approx(0.8 + 0.05 + 0.25 + 1.0)
    assert askopenai.cached_tokens(usage) == 500_000 and askopenai.cached_tokens(None) == 0
    for odd in (None, [], {"input_tokens": "x", "output_tokens": True, "input_tokens_details": 3},
                {"input_tokens": float("inf"), "output_tokens": -4}):
        assert askopenai.cost_usd("gpt-6.2-sol", odd) == 0.0
    assert askopenai.model_name("gpt-6.2-sol") == "GPT-6.2 Sol" and askopenai.model_name("claude-opus-5-6") == ""


# ------------------------------------------------------------------ the notice and a deleted key
def test_nothing_is_sent_before_the_notice_is_confirmed(openai, monkeypatch):
    o = openai(models=[{"id": "gpt-6.2-sol"}])
    monkeypatch.setattr(askai.service("openai"), "told", False)
    with pytest.raises(askai.AskError) as e:
        askai.ask(OPENAI, "question", [("a", "A")])
    assert e.value.kind == "told" and o.requests == []               # not even the list of models
    assert askai.service("claude").told


def test_a_key_deleted_while_a_request_is_under_way_is_not_sent_again(openai):
    """The first model is refused; the user deletes the key before the second try."""
    o = openai(models=[{"id": "gpt-6.2-sol"}, {"id": "gpt-6.1-sol"}], fails={"gpt-6.2-sol": (404, {})})
    real = o.open

    def delete_meanwhile(req, timeout=None):
        if req.data:
            askai.forget(OPENAI)
        return real(req, timeout)
    o.open = delete_meanwhile
    try:
        with pytest.raises(askai.AskError) as e:
            askai.ask(OPENAI, "question", [("a", "A")])
        assert e.value.kind == "nokey" and [b["model"] for b in o.bodies] == ["gpt-6.2-sol"]
        o.open, n = real, len(o.requests)
        with pytest.raises(askai.AskError):
            askai.ask(OPENAI, "question", [("a", "A")])
        assert len(o.requests) == n
    finally:
        askai.keep(OPENAI)
    askai.ask(OPENAI, "question", [("a", "A")])                      # entered again: works


# ------------------------------------------------------------------ the card in the settings
class Card(app_palette.PaletteMixin):
    """The card on the widget model – the App's question window answered by hand (``questions``)."""

    def _minimal(self):
        return False

    def __init__(self, folder, **values):
        self.settings = config.Settings(os.path.join(str(folder), "settings.json"))
        for k, v in values.items():
            self.settings.set(k, v)
        for name in askai.SERVICES:
            askai.set_model(self.settings.get(name + "_model"), name)
            askai.service(name).told = name == "claude" or self.settings.get(name + "_told")
        self._ai_names()
        self.ui_root = uimodel.Frame(None)
        self.w, self.questions, self._confirmed, self.log = {}, [], False, []
        self._claude_card(self.ui_root)

    def _reg(self, key, widget):
        self.w[key] = widget
        return widget

    def _ask(self, title, text, retry, **_kw):
        if self._confirmed:
            self._confirmed = False
            return True
        self.questions.append((title, text, retry))
        return False

    def ok(self):
        self._confirmed = True
        self.questions.pop()[2]()
        self._confirmed = False

    def _save_soon(self):
        pass

    def _log(self, text, cat):
        self.log.append(text)

    def pick(self, label):
        self.cl_service_var.set(label)
        self._ai_picked()

    def texts(self):
        out, stack = [], [self.ui_root]
        while stack:
            w = stack.pop()
            stack.extend(w.winfo_children())
            out.append(str(w.cget("text") or ""))
        return "\n".join(out)


@pytest.fixture
def card(tmp_path):
    yield lambda **values: Card(tmp_path, **values)
    i18n.set_ai(askclaude.LABEL, askclaude.HOST, askclaude.SITE, askclaude.SITE_HOST, askclaude.KEY_PREFIX)
    for name in askai.SERVICES:
        askai.set_model("", name)
        askai.service(name)
    askai._deleted.clear()


def test_who_uses_claude_notices_nothing(card):
    c = card(claude_on=True)
    c.cl_key_var.set(CLAUDE)
    assert c._ai_name() == "claude" and c.cl_service_var.get() == "Claude (Anthropic)" and not c.questions
    assert c._claude_ready() and c._claude_key().service == "claude" and "ChatGPT" not in c.texts().replace("ChatGPT (", "")
    assert c.cl_model_var.get().startswith("Opus") and "Anthropic Console" in c.cl_cost_var.get()


def test_with_a_box_ticked_the_first_switch_says_where_everything_goes_now(card):
    c = card(claude_image=True)
    c.cl_key_var.set(CLAUDE)
    c.pick("ChatGPT (OpenAI)")
    (title, text, _retry), = c.questions
    assert "ChatGPT" in title and "OpenAI (api.openai.com)" in text and "Spielernamen" in text
    assert c._ai_name() == "claude" and c.cl_service_var.get() == "Claude (Anthropic)"       # until it is confirmed
    assert not askai.service("openai").told
    c.ok()
    assert c._ai_name() == "openai" and askai.service("openai").told and c.settings.get("openai_told") is True
    assert c.cl_key_var.get() == "" and c._claude_key() == "" and not c._claude_image_key()      # Claude's key stays Claude's
    c.cl_key_var.set(OPENAI)
    assert c._claude_image_key().service == "openai"
    c.pick("Claude (Anthropic)")
    assert c.cl_key_var.get() == CLAUDE and not c.questions
    c.pick("ChatGPT (OpenAI)")                                       # once per service
    assert c.cl_key_var.get() == OPENAI and not c.questions


def test_without_a_box_the_notice_comes_with_the_first_one_or_the_check_of_the_key(card, openai):
    o = openai()
    c = card()
    c.pick("ChatGPT (OpenAI)")
    assert c._ai_name() == "openai" and not c.questions
    c.cl_key_var.set(OPENAI)
    c._claude_test()
    assert len(c.questions) == 1 and o.requests == []
    c.questions.clear()
    c.cl_on_var.set(True)
    c._claude_box()
    assert len(c.questions) == 1 and "bestätigen" in c.cl_status_var.get()
    c.ok()
    assert askai.service("openai").told and "Key eingetragen" in c.cl_status_var.get()


def test_the_card_names_the_service_its_models_and_its_costs(card):
    c = card(openai_told=True, openai_spent={"2026-12": 1.5}, claude_model="haiku")
    c.pick("ChatGPT (OpenAI)")
    shown = c.texts().replace("Claude (Anthropic)", "")
    assert "Claude" not in shown and "Anthropic" not in shown and "In der Suche ChatGPT fragen können" in shown
    assert c.cl_model_box.cget("values") == [i18n._(t) for _k, t in app_palette.MODEL_LABELS["openai"]]
    assert c.cl_model_var.get().startswith("Sol") and "OpenAI Platform" in c.cl_cost_var.get()
    c.cl_model_var.set(i18n._("Luna – am günstigsten"))
    c._claude_setting()
    assert c.settings.get("openai_model") == "luna" and c.settings.get("claude_model") == "haiku"
    assert askai.service("openai").line == "luna" and askai.service("claude").line == "haiku"
    c.cl_key_var.set(CLAUDE)
    assert "beginnt mit sk-)" in c.cl_status_var.get()


def test_delete_asks_and_takes_only_this_services_key(card):
    c = card(openai_told=True)
    c.cl_key_var.set(CLAUDE)
    c.pick("ChatGPT (OpenAI)")
    c.cl_key_var.set(OPENAI)
    c._claude_clear()
    assert "ChatGPT" in c.questions[0][1] and c._claude_key() == OPENAI
    c.ok()
    assert c.settings.get("openai_key") == "" and c.cl_key_var.get() == "" and c.settings.get("claude_key")
    with pytest.raises(askai.AskError) as e:
        askai._only_kept(OPENAI)
    assert e.value.kind == "nokey"
    c._claude_clear()                                                # nothing there: no question
    assert not c.questions
    c.pick("Claude (Anthropic)")
    assert c._claude_key() == CLAUDE


def test_the_line_of_connections_names_a_service_only_once_it_is_set_up(card):
    """1.61.12 (user): "Claude – nicht eingerichtet" stood there although nobody had picked Claude."""
    from fogscout import overview

    def name(c):
        return next(n for key, n, _w, _l in overview.connections(c) if key == "claude")
    c = card()
    assert name(c) == overview.link_name(c, "claude") == "KI-Dienst"
    c.cl_on_var.set(True)
    c._claude_box()
    assert name(c) == "KI-Dienst"
    c.cl_key_var.set(CLAUDE)
    assert name(c) == overview.link_name(c, "claude") == "Claude"
    c.settings.set("ai_service", "openai")                           # picked, no key yet
    i18n.set_ai("ChatGPT", "", "", "", "")
    c._claude_loaded = ""
    assert name(c) == "ChatGPT" and overview.link_name(c, "obs") == "OBS"


def test_the_line_of_connections_says_when_a_key_or_the_confirmation_is_missing(card):
    from fogscout import overview

    def state(c):
        return next((words, level) for key, _n, words, level in overview.connections(c) if key == "claude")
    c = card()
    assert state(c) == ("aus", "off")
    c.cl_on_var.set(True)
    c._claude_box()
    assert state(c) == ("nicht eingerichtet", "warn")
    c.cl_key_var.set(CLAUDE)
    assert state(c) == ("an", "ok")
    c.settings.set("ai_service", "openai")                           # as after a start with a key but without the notice
    c._claude_loaded = OPENAI
    assert state(c) == ("nicht eingerichtet", "warn")
    askai.service("openai").told = True
    assert state(c) == ("an", "ok")


def test_each_service_counts_its_own_cost(card, monkeypatch):
    c = card(openai_told=True)
    for name in askai.SERVICES:
        askai.service(name).meter.take()
    askai.service("openai").meter.add("gpt-6.2-sol", {"output_tokens": 100_000})
    c._claude_cost_tick()                                            # Claude is picked: an answer that came late
    month = app_palette.time.strftime("%Y-%m")
    assert c.settings.get("openai_spent") == {month: pytest.approx(1.0)} and c.settings.get("claude_spent") == {}


def test_the_new_settings_have_their_type_and_stay_on_this_pc(tmp_path):
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"ai_service": 5, "openai_model": None, "openai_told": "true", "openai_spent": "x",
                             "settings_version": config.SETTINGS_VERSION}), encoding="utf-8")
    s = config.Settings(str(p))
    assert (s.get("ai_service"), s.get("openai_model"), s.get("openai_told"), s.get("openai_spent")) == ("claude", "sol", False, {})
    out = tmp_path / "export.json"
    config.export_settings({"openai_key": "dpapi:x", "openai_told": True, "openai_spent": {"2026-12": 1}, "openai_model": "luna",
                            "ai_service": "openai"}, str(out))
    assert json.loads(out.read_text(encoding="utf-8")) == {"openai_model": "luna", "ai_service": "openai"}
    assert askai.service("gibt es nicht").name == "claude"


def test_the_diagnosis_names_the_service_and_never_a_key(card):
    c = card(openai_told=True, ai_service="openai")
    c.cl_key_var.set(OPENAI)
    line = c._claude_diag()
    assert "Dienst=openai" in line and "Key gesetzt=True" in line and "oooo" not in line


# ------------------------------------------------------------------ the windows
@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def _pump(qapp, until, seconds=15.0):
    end = time.monotonic() + seconds
    while not until() and time.monotonic() < end:
        qapp.processEvents()
        time.sleep(0.01)
    return until()


@pytest.fixture
def switch():
    """Changes the texts as the card does and gives back Claude's afterwards."""
    from fogscout.qt_common import relabel

    def to(api):
        relabel(i18n.set_ai(api.LABEL, api.HOST, api.SITE, api.SITE_HOST, api.KEY_PREFIX))
    yield to
    to(askclaude)


def _shown(win):
    from PySide6.QtWidgets import QAbstractButton, QLabel, QLineEdit, QTabWidget, QWidget
    out = []
    for w in [win, *win.findChildren(QWidget)]:
        out.append(w.toolTip())
        if isinstance(w, (QLabel, QAbstractButton)):
            out.append(w.text())
        if hasattr(w, "full_text"):
            out.append(w.full_text())
        if isinstance(w, QLineEdit):
            out.append(w.placeholderText())
        if isinstance(w, QTabWidget):
            out += [w.tabText(i) for i in range(w.count())]
    return [t for t in out if "claude" in t.lower() or "anthropic" in t.lower()]


def test_an_open_image_editor_names_the_new_service_and_shows_the_box_before_anything_is_saved(qapp, tmp_path, openai, switch):
    """REVIEW-001 item 6: a censor box from ChatGPT is listed, then drawn on the picture; no file is written by it."""
    from fogscout.qt_image import ImageWindow
    path, out = tmp_path / "shot.png", tmp_path / "out"
    Image.new("RGB", (640, 360), (40, 90, 160)).save(path)
    before = path.read_bytes()
    o = openai(answer={"summary": "Name verpixelt.", "ops": [{"op": "censor", "x": 0.05, "y": 0.05, "w": 0.3, "h": 0.1,
                                                               "value": None}]})
    win = ImageWindow(str(path), str(out))
    win.show()
    try:
        assert _shown(win)
        switch(askopenai)
        assert _shown(win) == []
        win.claude_key = lambda: OPENAI
        win.tools.setCurrentIndex(4)
        win._claude_refresh()
        win.cl_field.setText("Name verpixeln")
        win.claude_ask()
        assert _pump(qapp, win.cl_take_btn.isVisible) and win.cl_list.text() and win.edit.censor == []        # said, not done
        assert o.bodies[0]["input"][0]["content"][0]["type"] == "input_image"
        plain = imageclaude.picture(win.original, win.edit)
        win.claude_take()
        assert len(win.edit.censor) == 1 and win.edit.censor[0][:4] == pytest.approx([0.05, 0.05, 0.3, 0.1], abs=0.01)
        assert imageclaude.picture(win.original, win.edit).size == plain.size
        assert path.read_bytes() == before and not (out.exists() and any(out.iterdir()))           # nothing saved yet
        win.undo()
        assert win.edit.censor == []
    finally:
        win.close()


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
def test_an_open_clip_editor_too_and_a_box_there_is_in_the_preview_before_an_export(qapp, tmp_path, openai, switch):
    from fogscout import qt_editor
    clip, out = str(tmp_path / "a.mkv"), tmp_path / "Clips"
    subprocess.run([obsrec.ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc=duration=4:size=320x180:rate=30", "-c:v", "libx264", "-preset", "veryfast", "-g", "30",
                    "-pix_fmt", "yuv420p", clip], check=True, timeout=120)
    o = openai(answer={"summary": "Name zensiert.", "question": None, "ops": [
        {"op": "censor", "x": 0.0, "y": 0.0, "w": 0.25, "h": 0.2, "from": None, "to": None, "why": None}]})
    win = qt_editor.EditorWindow(clip, [], str(out), sound=False)
    win.resize(1400, 860)
    win.show()
    try:
        assert _pump(qapp, lambda: win.preview._img is not None and (win.loading is None or win.loading.finished)
                     and win._pstate != "loading")
        switch(askopenai)
        assert _shown(win) == []
        win.claude_key, win.claude_frame = (lambda: OPENAI), (lambda: True)
        win._claude_refresh()
        win.set_page("ai")
        win.cl_frame_box.setChecked(True)
        win.cl_field.setText("Name oben links zensieren")
        win.claude_ask()
        assert _pump(qapp, win.cl_take_btn.isVisible)
        assert o.bodies[0]["input"][-1]["content"][0]["detail"] == "original"
        assert win._state().boxes == [] and win.cl_list.text()                                     # said, not done
        win.claude_take()
        assert win._state().boxes == [[0.0, 0.0, 0.25, 0.2]] and win._state().censor_on
        assert not (out.exists() and any(out.iterdir()))                                          # exported only on a click
    finally:
        win.close()


def test_a_talk_begun_with_one_service_does_not_go_on_with_the_other(qapp, switch):
    from PySide6.QtWidgets import QWidget
    win = QWidget()
    win.claude_key, win._claude_talk, win._claude_refresh = (lambda: ""), ("base",), (lambda: None)
    switch(askopenai)
    assert win._claude_talk is None


def test_the_search_asks_the_picked_service(tmp_path, card):
    asked = []
    c = card(ai_service="openai", openai_told=True, claude_on=True)
    c.cl_key_var.set(OPENAI)
    c.asker = SimpleNamespace(ask=lambda key, q, cat: asked.append(key.service))
    c.qt = SimpleNamespace(palette=SimpleNamespace(show_error=asked.append))
    from fogscout import palette
    c._palette_by_id = {"p:x": palette.Entry("page", "p:x", "Overlay testen", static=True)}
    c._palette_ask("wo?")
    assert asked == ["openai"]
