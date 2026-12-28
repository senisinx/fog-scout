"""1.26: the optional question to Claude (askclaude.py) – no network: a fake opener records the request."""
import io
import json
import queue
import urllib.error

import pytest

from fogscout import askai, askclaude

KEY = "sk-ant-api03-" + "x" * 40
AVAILABLE = askclaude.available              # the real one – conftest replaces it in every test


class _Reply(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeOpener:
    def __init__(self, reply=None, error=None):
        self.reply, self.error, self.requests = reply, error, []

    def open(self, req, timeout=None):
        self.requests.append((req, timeout))
        if self.error is not None:
            raise self.error
        return _Reply(json.dumps(self.reply).encode("utf-8"))


def _answer(answer, ids, stop="end_turn"):
    return {"type": "message", "stop_reason": stop,
            "content": [{"type": "text", "text": json.dumps({"answer": answer, "ids": ids})}]}


@pytest.fixture
def opener(monkeypatch):
    def make(**kw):
        o = FakeOpener(**kw)
        monkeypatch.setattr(askai, "OPENER", o)
        return o
    return make


def parse(reply, known):
    """The search's answer out of a whole reply, as askai.ask does it."""
    return askai.parse(askclaude.reply_json(reply), known)


CATALOGUE = [("s:size", "Eigene Grösse zurücksetzen (Overlay)"), ("p:overlay", "Overlay"), ("a:scan", "Scannen")]


def test_the_request_goes_only_to_the_api_with_the_question_and_the_catalogue(opener):
    o = opener(reply=_answer("Unter Overlay die Grösse ändern.", ["s:size", "p:overlay"]))
    answer, ids = askai.ask(KEY, "wie mache ich die Karte grösser?", CATALOGUE)
    assert answer == "Unter Overlay die Grösse ändern." and ids == ["s:size", "p:overlay"]
    (req, timeout), = o.requests
    assert req.full_url == "https://api.anthropic.com/v1/messages" and req.get_method() == "POST"
    assert timeout == askai.HTTP_TIMEOUT
    headers = {k.lower(): v for k, v in req.header_items()}
    assert headers["x-api-key"] == KEY and headers["anthropic-version"] == askclaude.API_VERSION
    body = json.loads(req.data.decode("utf-8"))
    assert set(body) == {"model", "max_tokens", "system", "output_config", "messages"}
    assert body["model"] == askclaude.MODEL and body["output_config"]["format"]["type"] == "json_schema"
    fixed, asked = body["messages"][0]["content"]                 # 1.36: the catalogue cached, the question after
    assert fixed["cache_control"] == {"type": "ephemeral"} and "cache_control" not in asked
    assert "s:size\tEigene Grösse zurücksetzen (Overlay)" in fixed["text"] and "grösser" not in fixed["text"]
    assert asked["text"] == "Question: wie mache ich die Karte grösser?"


def test_the_question_and_the_catalogue_are_cut_to_their_limits(opener):
    o = opener(reply=_answer("", []))
    big = [(f"s:{i}", f"Setting {i}") for i in range(askai.MAX_CATALOGUE + 50)]
    askai.ask(KEY, "x" * 1000, big)
    blocks = json.loads(o.requests[0][0].data.decode("utf-8"))["messages"][0]["content"]
    text = "\n\n".join(b["text"] for b in blocks)
    assert text.count("\n") <= askai.MAX_CATALOGUE + 4
    assert "x" * askai.MAX_QUESTION in text and "x" * (askai.MAX_QUESTION + 1) not in text


def test_only_known_ids_are_taken_at_most_five_without_repeats():
    reply = _answer("ok", ["s:size", "rm -rf", "s:size", "p:overlay", "a:scan", "x", "y"])
    assert parse(reply, [i for i, _t in CATALOGUE])[1] == ["s:size", "p:overlay", "a:scan"]
    many = [f"s:{i}" for i in range(9)]
    assert parse(_answer("", many), many)[1] == many[:askai.MAX_IDS]


def test_a_broken_answer_or_a_refusal_is_an_error_not_a_crash():
    with pytest.raises(askai.AskError) as e:
        parse({"stop_reason": "end_turn", "content": [{"type": "text", "text": "kein JSON"}]}, [])
    assert e.value.kind == "bad"
    with pytest.raises(askai.AskError) as e:
        parse({"stop_reason": "refusal", "content": []}, [])
    assert e.value.kind == "refused"


@pytest.mark.parametrize("code,body,kind", [(401, {}, "auth"), (403, {}, "denied"), (429, {}, "rate"),
                                            (400, {"error": {"message": "Your credit balance is too low"}}, "quota"),
                                            (500, {}, "busy"), (529, {}, "busy"), (400, {}, "request"),
                                            (413, {}, "request"), (404, {}, "dearer"), (418, {}, "net")])
def test_http_errors_have_a_kind(monkeypatch, code, body, kind):
    class Refuses(FakeOpener):
        def open(self, req, timeout=None):               # a new answer to every request: one is read only once
            raise urllib.error.HTTPError(askclaude.ENDPOINT, code, "x", {}, io.BytesIO(json.dumps(body).encode()))
    monkeypatch.setattr(askai, "OPENER", Refuses())
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == kind


def test_no_network_is_net(opener):
    opener(error=urllib.error.URLError("offline"))
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == "net"


def test_a_key_looks_like_one():
    assert askai.valid_key(KEY) and askai.valid_key("  " + KEY + " ")
    assert not askai.valid_key("") and not askai.valid_key("sk-ant-") and not askai.valid_key("abc" * 10)


def test_the_asker_thread_posts_answers_and_errors_and_keeps_no_question(opener):
    o = opener(reply=_answer("Hier.", ["a:scan"]))
    got = queue.Queue()
    a = askai.Asker(lambda kind, **kw: got.put((kind, kw)))
    a.start()
    a.ask(KEY, "scannen?", CATALOGUE)
    kind, kw = got.get(timeout=10)
    assert kind == "answer" and kw == {"answer": "Hier.", "ids": ["a:scan"], "question": "scannen?", "permit": None}
    o.error = urllib.error.URLError("offline")
    a.ask(KEY, "nochmal?", CATALOGUE)
    kind, kw = got.get(timeout=10)
    assert kind == "error" and kw["error"] == "net"
    a.stop()
    a.join(timeout=10)
    line = a.diag_line()
    assert "gefragt 2" in line and "nochmal" not in line and KEY not in line


# ------------------------------------------------------------------ 1.36: model choice, costs
@pytest.fixture
def model():
    yield askai.set_model
    askai.set_model("opus")


def test_the_picked_model_is_sent_and_none_goes_with_the_fallback(opener, model):
    """FSC-0022: without Anthropic's own stand-in, which may be a dearer model."""
    o = opener(reply=_answer("ok", []))
    for key, want in (("sonnet", "claude-sonnet-5-6"), ("haiku", "claude-haiku-5-5"), ("nonsense", askclaude.MODEL)):
        model(key)
        askai.ask(KEY, "frage", CATALOGUE)
        req, _t = o.requests[-1]
        body = json.loads(req.data.decode("utf-8"))
        headers = {k.lower(): v for k, v in req.header_items()}
        assert body["model"] == want
        assert "fallbacks" not in body and "anthropic-beta" not in headers


def test_the_cost_comes_from_the_usage_at_list_price():
    usage = {"input_tokens": 1_000_000, "output_tokens": 100_000, "cache_creation_input_tokens": 200_000,
             "cache_read_input_tokens": 500_000}
    # opus: 4 + 20 × 0.1 + 4 × 1.25 × 0.2 + 0.20 × 0.5
    assert askclaude.cost_usd("claude-opus-5-5", usage) == pytest.approx(4 + 2 + 1 + 0.1)
    assert askclaude.cost_usd("claude-haiku-5-5", {"input_tokens": 2_000_000}) == pytest.approx(0.2)
    assert askclaude.cost_usd("claude-opus-5-5", {"input_tokens": "viel", "output_tokens": -5}) == 0.0
    assert askclaude.cost_usd("claude-opus-5-5", None) == 0.0


def test_every_reply_is_counted_and_taken_once(opener):
    m = askai.service().meter
    m.take()
    before = (m.requests, m.usd)
    reply = _answer("ok", [])
    reply["usage"] = {"input_tokens": 1000, "output_tokens": 100, "cache_read_input_tokens": 3000}
    opener(reply=reply)
    askai.ask(KEY, "frage", CATALOGUE)
    want = askclaude.cost_usd(askclaude.MODEL, reply["usage"])
    assert m.requests == before[0] + 1 and m.usd == pytest.approx(before[1] + want)
    assert m.take() == pytest.approx(want) and m.take() == 0.0


def test_the_month_total_adds_up_and_keeps_twelve_months(tmp_path, monkeypatch):
    """1.36: App._claude_cost_tick – new cost into this month (settings, this PC), older months stay, at most 12."""
    from fogscout import app_palette, uimodel
    from fogscout.config import Settings

    class Stub(app_palette.PaletteMixin):
        saved = 0

        def _save_soon(self):
            self.saved += 1
    s = Stub()
    s.settings = Settings(str(tmp_path / "settings.json"))
    s.settings.set("claude_spent", {f"2025-{m:02d}": 1.0 for m in range(1, 13)} | {"kaputt": "x"})
    s.cl_cost_var = uimodel.StringVar(value="")
    monkeypatch.setattr(app_palette.time, "strftime", lambda fmt, *a: "2026-11")
    askai.service().meter.take()
    s._claude_cost_tick()                                   # nothing asked: nothing written
    assert s.saved == 0
    askai.service().meter.add(askclaude.MODEL, {"output_tokens": 50_000})        # 1.00 $ at 20 $/MTok
    askai.service().meter.add(askclaude.MODEL, {"output_tokens": 25_000})
    s._claude_cost_tick()
    spent = s.settings.get("claude_spent")
    assert spent["2026-11"] == pytest.approx(1.5) and len(spent) == 12 and "2025-01" not in spent
    assert "kaputt" not in spent and s.saved == 1
    assert "1,50 $" in s.cl_cost_var.get() and app_palette.usd(0.004) == "< 0,01 $"


def test_an_oversized_answer_is_a_network_error_never_read_whole(monkeypatch):
    """1.38.57 (security review): the reply is read only up to MAX_BODY; more is a network error. An error body is
    read only up to MAX_ERROR_BODY (an unreadable one still gives the kind from the status)."""
    class Big:
        def open(self, req, timeout=None):
            return _Reply(b"{" + b" " * askai.MAX_BODY + b"}")
    monkeypatch.setattr(askai, "OPENER", Big())
    with pytest.raises(askai.AskError) as e:
        askai.send(KEY, {"model": "m"})
    assert e.value.kind == "net"
    big_error = urllib.error.HTTPError(askclaude.ENDPOINT, 500, "x", {},
                                       io.BytesIO(b'{"error": "' + b"c" * (askai.MAX_ERROR_BODY + 10) + b'"}'))
    monkeypatch.setattr(askai, "OPENER", FakeOpener(error=big_error))
    with pytest.raises(askai.AskError) as e:
        askai.send(KEY, {"model": "m"})
    assert e.value.kind == "busy" and str(e.value) == "HTTP 500"


def test_an_answer_cut_off_at_the_token_limit_says_so(opener):
    """1.50.5 (review): the thinking counts towards max_tokens – a cut-off answer is incomplete JSON and read as
    "unreadable" before. It has its own kind and text now."""
    with pytest.raises(askai.AskError) as e:
        askclaude.reply_json({"stop_reason": "max_tokens", "content": [{"type": "text", "text": '{"answer": "ab'}]})
    assert e.value.kind == "long"
    opener(reply={"stop_reason": "max_tokens", "content": [{"type": "text", "text": '{"ans'}]})
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == "long"
    for kind in ("long", "busy", "request"):
        assert askai.error_text(kind) != askai.error_text("net")


def test_a_reply_is_priced_as_the_model_that_answered(opener):
    """1.50.5 (review): another model than the one that was asked answered – the estimate takes that model's price;
    FSC-0028 (11, owner): the cost of a model without a known price is unknown (it counted as the one that was asked)."""
    usage = {"input_tokens": 1_000_000}
    before = askai.service().meter.usd
    opener(reply={"model": "claude-haiku-5-5", "usage": usage, "content": []})
    askai.send(KEY, {"model": "claude-opus-5-5"})
    assert askai.service().meter.usd - before == pytest.approx(0.10)
    before, unpriced = askai.service().meter.usd, askai.service().meter.unpriced
    opener(reply={"model": "something-else", "usage": usage, "content": []})
    askai.send(KEY, {"model": "claude-opus-5-5"})
    assert askai.service().meter.usd == before and askai.service().meter.unpriced == unpriced + 1
    # Sonnet reads the cache at 0.10 $ per million tokens (was listed as 0.20)
    assert askclaude.cost_usd("claude-sonnet-5-5", {"cache_read_input_tokens": 1_000_000}) == pytest.approx(0.10)


def test_an_answer_that_is_no_object_is_bad_and_an_infinite_usage_costs_nothing():
    """CR-017 (code review): a reply that is a list, or content blocks that are no objects, raised AttributeError
    instead of AskError("bad"); "Infinity" tokens made the month's total infinite."""
    for reply in ([1, 2], "x", {"content": "text"}, {"content": [1, "a", None]},
                  {"content": [{"type": "text", "text": "[1]"}]}):
        with pytest.raises(askai.AskError) as e:
            askclaude.reply_json(reply)
        assert e.value.kind == "bad"
    assert askclaude.cost_usd(askclaude.MODEL, {"input_tokens": float("inf"), "output_tokens": float("nan")}) == 0.0


# ------------------------------------------------------------------ 1.57.183: the newest model of the picked line
def _model_row(mid, created, **kw):
    yes = {"supported": True}
    return {"id": mid, "created_at": created, "capabilities": {"image_input": yes, "structured_outputs": yes,
                                                               "effort": {"supported": True, "low": yes}}} | kw


ROWS = [_model_row("claude-opus-5-5", "2026-08-01"), _model_row("claude-opus-5-9", "2027-03-01"),
        _model_row("claude-sonnet-5-9", "2027-02-01"), _model_row("claude-haiku-5-5", "2026-09-01"),
        _model_row("claude-fable-9", "2027-04-01"), _model_row("claude-opus-7", "2027-05-01", lifecycle="retired"),
        _model_row("claude-opus-8", "2027-06-01", capabilities={"image_input": {"supported": False}}), "x", {"id": 5}]


class Service:
    """The API with a list of models; ``fails``: model → HTTP status or an exception."""

    def __init__(self, rows=ROWS, **fails):
        self.rows, self.fails = rows, {k.replace("_", "-"): v for k, v in fails.items()}
        self.lists, self.asked = 0, []

    def open(self, req, timeout=None):
        if req.full_url == askclaude.MODELS_URL:
            assert req.get_method() == "GET" and req.data is None            # the key only
            self.lists += 1
            return _Reply(json.dumps({"data": self.rows}).encode())
        body = json.loads(req.data.decode("utf-8"))
        self.asked.append(body["model"])
        fault = self.fails.get(body["model"])
        if isinstance(fault, Exception):
            raise fault
        if fault:
            raise urllib.error.HTTPError(req.full_url, fault, "x", {}, io.BytesIO(b"{}"))
        return _Reply(json.dumps(_answer("ok", []) | {"model": body["model"]}).encode())


@pytest.fixture
def service(monkeypatch, model):
    def make(clock=None, **kw):
        for mid, line in (("claude-opus-5-9", "opus"), ("claude-sonnet-5-9", "sonnet")):     # new ones, prices entered
            monkeypatch.setitem(askclaude.PRICES, mid, askclaude.price(line))
        s = Service(**kw)
        monkeypatch.setattr(askai, "OPENER", s)
        monkeypatch.setattr(askclaude, "available", AVAILABLE)
        if clock is not None:
            monkeypatch.setattr(askai.service(), "choice", askai.Models(askai.service(), clock))
        return s
    return make


def test_the_newest_model_of_the_line_answers_and_the_list_is_asked_for_once(service, model):
    s = service()
    askai.ask(KEY, "frage", CATALOGUE)
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked == ["claude-opus-5-9"] * 2 and s.lists == 1
    assert askai.current_model() == "claude-opus-5-9" and askclaude.model_name(askai.service().meter.model) == "Opus 5.9"
    model("haiku")
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked[-1] == "claude-haiku-5-5"
    askai.ask(KEY + "y", "frage", CATALOGUE)                              # another key: its own list
    assert s.lists == 2


def test_a_refused_model_makes_way_and_never_for_a_dearer_one(service, model):
    s = service(claude_opus_5_9=404, claude_opus_5_5=404)
    askai.ask(KEY, "frage", CATALOGUE)
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked == ["claude-opus-5-9", "claude-opus-5-5", "claude-sonnet-5-9", "claude-sonnet-5-9"]
    s = service(clock=lambda: 0.0, claude_haiku_5_5=404)
    model("haiku")
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == "dearer" and s.asked == ["claude-haiku-5-5"]


def test_an_older_model_of_the_line_that_costs_more_does_not_step_in(service, model):
    """FSC-0016: Opus 5 cost 5/25, Opus 5.9 costs 4/20 – a cheaper line answers instead; the older one never by itself."""
    s = service(rows=[_model_row("claude-opus-5-9", "2027-01-01"), _model_row("claude-opus-5", "2026-01-01"),
                      _model_row("claude-sonnet-5-9", "2027-01-01")], claude_opus_5_9=404, claude_opus_5_6=404)
    askai.ask(KEY, "frage", CATALOGUE)
    assert "claude-opus-5" not in s.asked and s.asked[-1] == "claude-sonnet-5-9"


def test_a_new_model_that_does_not_take_the_request_makes_way_within_its_line_only(service):
    s = service(claude_opus_5_9=400)
    askai.ask(KEY, "frage", CATALOGUE)
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked == ["claude-opus-5-9", "claude-opus-5-5", "claude-opus-5-5"]
    s.fails["claude-opus-5-5"] = 400                                          # it has answered before: the request's fault
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == "request" and len(s.asked) == 4


def test_an_overloaded_model_rests_and_comes_back(service):
    now = [0.0]
    s = service(clock=lambda: now[0], claude_opus_5_9=529)
    askai.ask(KEY, "frage", CATALOGUE)
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked == ["claude-opus-5-9", "claude-opus-5-5", "claude-opus-5-5"]
    s.fails.clear()
    now[0] = askai.REST_S + 1
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked[-1] == "claude-opus-5-9"
    s.fails = {"claude-opus-5-9": 529, "claude-opus-5-5": 529}                # all of the line: said, no other line
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == "busy" and s.asked[-2:] == ["claude-opus-5-9", "claude-opus-5-5"]


def test_a_silent_model_ends_this_question_and_the_next_goes_elsewhere(service):
    s = service(claude_opus_5_9=TimeoutError())
    with pytest.raises(askai.AskError):
        askai.ask(KEY, "frage", CATALOGUE)
    askai.ask(KEY, "frage", CATALOGUE)
    assert s.asked == ["claude-opus-5-9", "claude-opus-5-5"]


@pytest.mark.parametrize("code,kind", [(401, "auth"), (403, "denied"), (429, "rate")])
def test_a_wrong_key_or_a_limit_is_no_reason_for_another_model(service, code, kind):
    s = service(claude_opus_5_9=code)
    with pytest.raises(askai.AskError) as e:
        askai.ask(KEY, "frage", CATALOGUE)
    assert e.value.kind == kind and s.asked == ["claude-opus-5-9"]


def test_an_answer_that_missed_its_schema_is_unreadable():
    with pytest.raises(askai.AskError) as e:
        askclaude.reply_json({"stop_reason": "schema_enforcement_failed", "content": [{"type": "text", "text": "{}"}]})
    assert e.value.kind == "bad"


def test_only_a_model_of_the_list_has_a_price():
    """FSC-0022 (owner, 26.12.2026): a new model no longer gets the price of its line."""
    for mid, price in (("opus", 4.0), ("claude-opus-5", 5.0), ("claude-sonnet-5-6", 2.0)):
        assert askclaude.cost_usd(mid, {"input_tokens": 1_000_000}) == pytest.approx(price)
    assert askclaude.cost_usd("claude-opus-5-9", {"input_tokens": 1_000_000}) is None and askclaude.price("?") is None
    assert askclaude.model_name("claude-haiku-4-5-20251001") == "Haiku 4.5" and askclaude.model_name("gpt") == ""
