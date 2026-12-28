"""FSC-0016: Gemini as an AI service (askgemini.py) – no network: a fake opener records the requests."""
import io
import json
import urllib.error

import pytest
from test_askopenai import CLAUDE, OPENAI, SCHEMAS, Card

from fogscout import app_palette, askai, askclaude, askgemini, askopenai, config, i18n

GEMINI = askai.Key("gemini", "AIza" + "G" * 35)
AVAILABLE = askgemini.available           # the real one – conftest replaces it in every test


def _reply(answer, model="gemini-helium", why="STOP", **more):
    text = answer if isinstance(answer, str) else json.dumps(answer)
    return {"modelVersion": model, "candidates": [{"finishReason": why, "content": {"role": "model", "parts": [
        {"text": "hidden", "thought": True}, {"text": text[:3]}, {"text": text[3:]}]}}],
        "usageMetadata": {"promptTokenCount": 1000, "candidatesTokenCount": 50, "thoughtsTokenCount": 50}} | more


class Opener:
    def __init__(self, models=(), fails=None):
        self.models, self.fails, self.requests, self.asked, self.bodies = models, fails or {}, [], [], []

    def open(self, req, timeout=None):
        self.requests.append(req)
        if req.get_method() == "GET":
            return io.BytesIO(json.dumps({"models": list(self.models)}).encode())
        model = req.full_url.rsplit("/", 1)[1].removesuffix(":generateContent")
        self.asked.append(model)
        self.bodies.append(json.loads(req.data))
        if model in self.fails:
            code, err = self.fails[model]
            raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(json.dumps({"error": err}).encode()))
        return io.BytesIO(json.dumps(_reply({"answer": "ok", "ids": ["a"]}, model)).encode())


def _row(name, can=("generateContent",)):
    return {"name": "models/" + name, "supportedGenerationMethods": list(can)}


@pytest.fixture
def gemini(monkeypatch):
    def make(told=True, line="helium", **kw):
        o = Opener(**kw)
        monkeypatch.setattr(askai, "OPENER", o)
        monkeypatch.setattr(askai.service("gemini"), "told", told)
        monkeypatch.setattr(askai.service("gemini"), "line", line)
        if "models" in kw:
            monkeypatch.setattr(askgemini, "available", AVAILABLE)
        return o
    return make


@pytest.fixture
def card(tmp_path):
    yield lambda **values: Card(tmp_path, **values)
    i18n.set_ai(askclaude.LABEL, askclaude.HOST, askclaude.SITE, askclaude.SITE_HOST, askclaude.KEY_PREFIX)
    for name in askai.SERVICES:
        askai.set_model("", name)


# ------------------------------------------------------------------ keys and the confirmation
def test_no_service_takes_a_key_of_another():
    assert askgemini.valid_key(GEMINI) and askgemini.valid_key("AQ." + "a_b-c" * 12)
    for other in (CLAUDE, str(OPENAI), "", None, "short", "with blank " + "x" * 30, "ü" * 30, "x" * 600):
        assert not askgemini.valid_key(other), other
    assert not askclaude.valid_key(str(GEMINI)) and not askopenai.valid_key(str(GEMINI))


def test_the_card_always_says_what_gemini_asks_for(card):
    """1.61.12 (user): paid key and age stood only in the question that comes once."""
    c = card()
    assert c.cl_needs_var.get() == ""
    c.pick("Gemini (Google)")
    assert c.cl_needs_var.get() == askgemini.NEEDS and "bezahlten API-Key" in askgemini.NEEDS and "18" in askgemini.NEEDS
    c.pick("Claude (Anthropic)")
    assert c.cl_needs_var.get() == ""


def test_google_is_asked_nothing_at_all_before_billing_and_age_are_confirmed(gemini):
    o = gemini(told=False, models=[_row("gemini-helium")])
    for picture in ((), [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "QUJD"}}]):
        with pytest.raises(askai.AskError) as e:
            askai.request(GEMINI, "sys", "x", askai.SCHEMA, images=picture)
        assert e.value.kind == "told"
    assert o.requests == []


def test_the_card_demands_the_confirmation_even_for_the_check_of_the_key(card, gemini):
    o = gemini(told=False, models=[_row("gemini-helium")])
    c = card()
    c.pick("Gemini (Google)")
    c.cl_key_var.set(CLAUDE)
    assert c.cl_status_var.get() == "Gemini: Das sieht nicht wie ein API-Key aus."
    c.cl_key_var.set(GEMINI)
    c._claude_test()
    (_title, text, _retry), = c.questions
    for words in ("bezahlten", "aktiver Abrechnung", "18 Jahre", "nicht prüfen", "Google (generativelanguage.googleapis.com)",
                  "Spielernamen"):
        assert words in text
    assert o.requests == [] and c.settings.get("gemini_told") is False
    assert "Claude" not in c.texts().replace("Claude (Anthropic)", "") and "Google AI Studio" in c.cl_cost_var.get()
    assert c.cl_model_box.cget("values") == [i18n._(t) for _k, t in app_palette.MODEL_LABELS["gemini"]]
    c.questions.clear()
    c.cl_image_var.set(True)
    c._claude_box()
    c.ok()
    assert c.settings.get("gemini_told") is True and askai.service("gemini").told and not askai.service("openai").told
    assert c._claude_image_key().service == "gemini"


def test_no_text_promises_that_gemini_costs_nothing():
    from fogscout.i18n_en import EN
    for k in (askgemini.NOTICE, askgemini.ACCEPT, *(t for _k, t in app_palette.MODEL_LABELS["gemini"])):
        assert not any(w in (k + EN[k]).lower() for w in ("gratis", "kostenlos", "free")), k


def test_the_settings_stay_on_this_pc(tmp_path):
    out = tmp_path / "export.json"
    config.export_settings({"gemini_key": "dpapi:x", "gemini_told": True, "gemini_spent": {"2026-12": 1},
                            "gemini_model": "carbon"}, str(out))
    assert json.loads(out.read_text(encoding="utf-8")) == {"gemini_model": "carbon"}
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"gemini_told": 1, "gemini_model": [], "settings_version": config.SETTINGS_VERSION}), encoding="utf-8")
    s = config.Settings(str(p))
    assert s.get("gemini_told") is False and s.get("gemini_model") == "helium"


# ------------------------------------------------------------------ the request
def test_the_request_goes_to_google_with_the_key_in_the_header_and_is_never_stored(gemini):
    o = gemini()
    picture = {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "QUJD"}}
    talk = [{"role": "user", "content": "before"}, {"role": "assistant", "content": '{"question": "which?"}'}]
    assert askai.request(GEMINI, "Sys", [askai.cached("fixed"), {"type": "text", "text": "Wish"}], askai.SCHEMA, 2048,
                         [picture], talk) == {"answer": "ok", "ids": ["a"]}
    (req,), head = o.requests, dict(o.requests[0].header_items())
    assert req.full_url == "https://generativelanguage.googleapis.com/v1beta/models/gemini-helium:generateContent"
    assert head["X-goog-api-key"] == GEMINI and GEMINI not in req.full_url and GEMINI not in req.data.decode()
    assert o.bodies == [{
        "systemInstruction": {"parts": [{"text": "Sys"}]},
        "contents": [{"role": "user", "parts": [{"text": "before"}]},
                     {"role": "model", "parts": [{"text": '{"question": "which?"}'}]},
                     {"role": "user", "parts": [{"inlineData": {"mimeType": "image/jpeg", "data": "QUJD"}}, {"text": "fixed"},
                                                {"text": "Wish"}]}],
        "generationConfig": {"responseFormat": {"text": {"mimeType": "APPLICATION_JSON", "schema": askai.SCHEMA}},
                             "thinkingConfig": {"thinkingLevel": "low"}, "maxOutputTokens": 16384},
        "store": False}]


def test_a_strange_model_name_never_becomes_part_of_the_address():
    for name in ("../x", "gemini-helium/../../y", "gemini-helium?key=1", ""):
        with pytest.raises(askai.AskError):
            askgemini.post(GEMINI, {"model": name})


@pytest.mark.parametrize("name", SCHEMAS)
def test_every_schema_uses_only_what_google_documents(name):
    def walk(s):
        assert set(s) <= {"type", "properties", "required", "additionalProperties", "items", "enum", "description", "title",
                          "minimum", "maximum", "minItems", "maxItems", "format"}, s
        for v in (s.get("properties") or {}).values():
            walk(v)
        if "items" in s:
            walk(s["items"])
    walk(SCHEMAS[name])


# ------------------------------------------------------------------ answers and errors
@pytest.mark.parametrize("reply,kind", [
    ([], "bad"), ({}, "bad"), (_reply("kein JSON"), "bad"), (_reply("[1, 2]"), "bad"), ({"candidates": [None]}, "bad"),
    ({"candidates": [{"content": {"parts": None}}]}, "bad"), (_reply('{"a": 1', why="MAX_TOKENS"), "long"),
    ({"promptFeedback": {"blockReason": "SAFETY"}}, "refused"), (_reply("", why="PROHIBITED_CONTENT"), "refused")])
def test_an_unusable_answer_has_a_kind(reply, kind):
    with pytest.raises(askai.AskError) as e:
        askgemini.reply_json(reply)
    assert e.value.kind == kind


NO_KEY = {"status": "INVALID_ARGUMENT", "details": [{"reason": "API_KEY_INVALID"}, {"reason": ["x"]}, 5]}


@pytest.mark.parametrize("code,err,kind,tries", [
    (400, NO_KEY, "auth", 1), (401, {}, "auth", 1), (403, {}, "denied", 1), (400, {"status": "FAILED_PRECONDITION"}, "denied", 1),
    (402, {}, "quota", 1), (429, {"details": "x"}, "rate", 1), (400, {}, "request", 1), (503, {}, "busy", 1),
    (404, {}, "dearer", 2)])
def test_an_http_error_has_a_kind_and_a_wrong_key_is_not_tried_on_other_models(gemini, code, err, kind, tries):
    o = gemini(fails={m: (code, err) for m in askgemini.MODELS.values()})
    with pytest.raises(askai.AskError) as e:
        askai.ask(GEMINI, "question", [("a", "A")])
    assert e.value.kind == kind and len(o.requests) == tries


# ------------------------------------------------------------------ models and cost
def test_the_newest_of_the_line_answers_and_never_a_dearer_one(gemini, monkeypatch):
    for mid in ("gemini-5-helium", "gemini-6-helium-preview"):
        monkeypatch.setitem(askgemini.PRICES, mid, askgemini.price("helium"))
    rows = [_row(m) for m in ("gemini-4-carbon", "gemini-4-neon", "gemini-3.8-flash", "gemini-helium", "gemini-5-helium",
                              "gemini-6-helium-preview", "gemini-3.5-flash-lite", "gemini-pro-latest")]
    rows += [_row("gemini-9-helium", ["embedContent"]), {"name": 5}, 7]
    o = gemini(models=rows)
    askai.ask(GEMINI, "question", [("a", "A")])
    assert o.asked == ["gemini-5-helium"]
    askai.service("gemini").choice._forget()
    o = gemini(models=rows, fails={m: (404, {}) for m in ("gemini-5-helium", "gemini-helium", "gemini-6-helium-preview")})
    askai.ask(GEMINI, "question", [("a", "A")])
    assert o.asked == ["gemini-5-helium", "gemini-helium", "gemini-6-helium-preview", "gemini-3.5-flash-lite"]


def test_without_an_equally_cheap_model_it_stops(gemini):
    o = gemini(line="flash-lite", models=[_row("gemini-helium"), _row("gemini-4-carbon")],
               fails={"gemini-3.5-flash-lite": (404, {})})
    with pytest.raises(askai.AskError) as e:
        askai.ask(GEMINI, "question", [("a", "A")])
    assert e.value.kind == "dearer" and o.asked == ["gemini-3.5-flash-lite"]


def test_the_cost_counts_the_thinking_and_the_cache(gemini):
    prices = [askgemini.price(x) for x in askgemini.LINES]
    assert all(a <= b for lower, upper in zip(prices[1:], prices) for a, b in zip(lower, upper))
    usage = {"promptTokenCount": 1_000_000, "cachedContentTokenCount": 400_000, "candidatesTokenCount": 60_000,
             "thoughtsTokenCount": 40_000}
    assert askgemini.cost_usd("gemini-helium", usage) == pytest.approx(0.9 + 0.03 + 0.75)
    assert askgemini.cached_tokens(usage) == 400_000 and askgemini.cost_usd("gemini-helium", None) == 0.0
    assert askgemini.model_name("gemini-3.5-flash-lite") == "Gemini 3.5 Flash-Lite"
    assert askgemini.model_name("gemini-helium") == "Gemini Helium" and askgemini.model_name("gpt-6.2-sol") == ""
    gemini()
    askai.ask(GEMINI, "question", [("a", "A")])
    assert askai.service("gemini").meter.usd == pytest.approx((1000 * 1.5 + 100 * 7.5) / 1e6)


def test_a_deleted_key_is_not_sent_again(gemini):
    o = gemini()
    askai.forget(GEMINI)
    try:
        with pytest.raises(askai.AskError) as e:
            askai.ask(GEMINI, "question", [("a", "A")])
        assert e.value.kind == "nokey" and o.requests == []
    finally:
        askai.keep(GEMINI)
