"""FSC-0022: the second review of the AI services (findings F01–F20, O3, O5, O6) – the parts without a window. No
network: a fake transport records what would have been sent; the slow server is this PC itself."""
import email
import http.client
import io
import json
import logging
import socket
import threading
import time
import urllib.error
import urllib.request

import pytest

from fogscout import askai, askclaude, askgemini, askopenai, net

CLAUDE = askai.Key("claude", "sk-" + "ant-api03-" + "x" * 40)
OPENAI = askai.Key("openai", "sk-" + "proj-" + "o" * 40)
GEMINI = askai.Key("gemini", "AIza" + "G" * 35)
KEYS = {"claude": CLAUDE, "openai": OPENAI, "gemini": GEMINI}
APIS = {"claude": askclaude, "openai": askopenai, "gemini": askgemini}
REAL = {name: api.available for name, api in APIS.items()}      # conftest replaces them in every test
CATALOGUE = [("a", "A")]
each_service = pytest.mark.parametrize("name", askai.SERVICES)


def _answer(name, model):
    text = json.dumps({"answer": "ok", "ids": ["a"]})
    if name == "claude":
        return {"model": model, "content": [{"type": "text", "text": text}],
                "usage": {"input_tokens": 1_000_000, "output_tokens": 0}}
    if name == "openai":
        return {"model": model, "output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}],
                "usage": {"input_tokens": 1_000_000, "output_tokens": 0}}
    return {"modelVersion": model, "candidates": [{"finishReason": "STOP", "content": {"parts": [{"text": text}]}}],
            "usageMetadata": {"promptTokenCount": 1_000_000}}


def _rows(name, models):
    yes = {"supported": True}
    if name == "claude":
        return {"data": [{"id": m, "created_at": f"2026-01-{len(models) - i:02d}", "capabilities": {
            "image_input": yes, "structured_outputs": yes, "effort": {"supported": True, "low": yes}}}
            for i, m in enumerate(models)]}
    if name == "openai":
        return {"data": [{"id": m} for m in models]}
    return {"models": [{"name": "models/" + m, "supportedGenerationMethods": ["generateContent"]} for m in models]}


class Api:
    """One service: ``models`` = its list (or an HTTP error (code, error) / exception), ``fails``: model → the same."""

    def __init__(self, name, models=(), fails=None):
        self.name, self.models, self.fails = name, models, fails or {}
        self.lists, self.asked = 0, []

    def _fail(self, req, fault):
        if isinstance(fault, BaseException):
            raise fault
        code, err = fault
        raise urllib.error.HTTPError(req.full_url, code, "x", {}, io.BytesIO(json.dumps({"error": err}).encode()))

    def open(self, req, timeout=None):
        if req.get_method() == "GET":
            self.lists += 1
            if isinstance(self.models, (tuple, BaseException)) and self.models:
                self._fail(req, self.models)
            return io.BytesIO(json.dumps(_rows(self.name, list(self.models))).encode())
        model = req.full_url.rsplit("/", 1)[1].split(":")[0] if self.name == "gemini" else json.loads(req.data)["model"]
        self.asked.append(model)
        if model in self.fails:
            self._fail(req, self.fails[model])
        return io.BytesIO(json.dumps(_answer(self.name, model)).encode())


@pytest.fixture
def api(monkeypatch):
    def make(name, line=None, **kw):
        a = Api(name, **kw)
        monkeypatch.setattr(askai, "OPENER", a)
        monkeypatch.setattr(APIS[name], "available", REAL[name])
        s = askai.service(name)
        monkeypatch.setattr(s, "told", True)
        monkeypatch.setattr(s, "choice", askai.Models(s))
        askai.set_model(line or s.api.DEFAULT, name)
        return a
    yield make
    for name in askai.SERVICES:
        askai.set_model("", name)
    askai._deleted.clear()


def _ask(name):
    return askai.ask(KEYS[name], "question", CATALOGUE)


def _kind(name):
    with pytest.raises(askai.AskError) as e:
        _ask(name)
    return e.value.kind


# ------------------------------------------------------------------ F01: only one key, and only of this service
OTHER = {"claude": str(OPENAI), "openai": str(CLAUDE), "gemini": str(OPENAI)}


@each_service
def test_a_line_or_a_second_key_is_no_key(api, name):
    own, other = str(KEYS[name]), OTHER[name]
    a = api(name, models=[])
    for text in ("OPENAI_API_KEY=" + other, "API_KEY:" + other, "API_KEY=" + own, own + other, own + "_" + other,
                 other + own, own + own, own[:30] + "\n" + own[30:], own[:30] + "\t" + own[30:], own[:30] + "\x00" + own[30:],
                 own[:30] + " " + own[30:], '"' + own + '"', own + ";", own + "é", own + "AIza" + "y" * 35):
        if name == "gemini" and text == own + own:
            continue                                         # Google's keys have no beginning to tell them by
        key = askai.Key(name, text)
        assert not askai.valid_key(key), text
        with pytest.raises(askai.AskError) as e:
            askai.ask(key, "question", CATALOGUE)
        assert e.value.kind == "auth"
    assert a.lists == 0 and a.asked == []
    assert askai.valid_key(askai.Key(name, " " + own + "\n"))


def test_a_secret_of_another_company_is_no_key_for_google():
    for start in ("GOCSPX-", "ya29.", "ghp_", "gsk_", "xai-", "hf_", "eyJ"):
        assert not askgemini.valid_key(start + "a" * 40), start
    assert askgemini.valid_key("AIza" + "y" * 35) and askgemini.valid_key("AQ." + "a_b-c" * 12)


# ------------------------------------------------------------------ F02, F15: no redirect, no endless answer
class _Web(urllib.request.HTTPSHandler):
    """Instead of the internet: the first request gets a redirect, whatever comes then is recorded."""

    def __init__(self, code, target, body):
        super().__init__()
        self.code, self.target, self.body, self.seen = code, target, body, []

    def https_open(self, req):
        self.seen.append(req.full_url)
        first = len(self.seen) == 1
        head = email.message_from_string(f"Location: {self.target}\r\nContent-Length: 2\r\n")
        r = urllib.request.addinfourl(self.body if first else io.BytesIO(b"{}"), head, req.full_url, self.code if first else 200)
        r.msg = "x"
        return r


class _Body(io.BytesIO):
    asked = ()

    def read(self, n=-1):
        self.asked += (n,)
        return super().read(n)


@each_service
@pytest.mark.parametrize("code", [301, 302, 303, 307, 308])
def test_no_redirect_is_followed(api, monkeypatch, name, code):
    api(name)
    for target in (f"https://{APIS[name].HOST}:8443/x", "https://example.org/x", "/other"):
        for call in ("ask", "list"):
            body = _Body(b"x" * 10)
            web = _Web(code, target, body)
            monkeypatch.setattr(askai, "OPENER", None)
            real = askai._opener()
            real.add_handler(web)
            real.handle_open["https"] = [web]                 # nothing else opens a connection
            with pytest.raises(askai.AskError) as e:
                if call == "ask":
                    askai.send(KEYS[name], {"model": APIS[name].MODELS[APIS[name].DEFAULT]})
                else:
                    REAL[name](KEYS[name])
            assert e.value.kind == "net" and len(web.seen) == 1, web.seen
            assert -1 not in body.asked and None not in body.asked          # F15: its body is not read whole


def test_the_other_functions_keep_their_opener():
    assert any(isinstance(h, net.SafeRedirect) for h in net.opener().handlers)


class _Slow(threading.Thread):
    """A server on this PC that sends a byte now and then and never ends."""

    def __init__(self, head):
        super().__init__(daemon=True)
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.head, self.port, self.over = head, self.sock.getsockname()[1], threading.Event()

    def run(self):
        c, _a = self.sock.accept()
        with c:
            c.recv(65536)
            try:
                c.sendall(self.head)
                while not self.over.wait(0.05):
                    c.sendall(b"x")
            except OSError:
                pass


class Plain(net._TimedConnect, http.client.HTTPConnection):
    """The same connection without TLS."""

    class Socket(net._Timed, socket.socket):
        pass

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._create_connection = self._timed

    def _timed(self, *args, **kwargs):
        s = self.Socket(fileno=socket.create_connection(*args, **kwargs).detach())
        s.settimeout(self.timeout)
        return s


@pytest.mark.parametrize("head", [b"HTTP/1.1 200 OK\r\nContent-Length: 100000\r\n\r\n", b"HTTP/1.1 200 OK\r\nX-Slow: "])
def test_a_trickling_answer_ends_at_the_time_limit(head):
    """The socket's timeout counts from byte to byte and never comes here (a byte every 0.05 s, for ever); the whole
    request has a limit of its own – without it this would not end."""
    server = _Slow(head)
    server.start()
    conn = Plain("127.0.0.1", server.port, timeout=0.3, spare=0.4)
    try:
        with pytest.raises(TimeoutError):
            conn.request("GET", "/")
            conn.getresponse().read()
        assert time.monotonic() >= conn._ends - 0.1                    # the limit of the whole, not one from byte to byte
    finally:
        server.over.set()
        conn.close()
        server.sock.close()


def test_the_requests_of_the_ai_use_the_time_limit():
    handler, = [h for h in net.strict_opener().handlers if isinstance(h, urllib.request.HTTPSHandler)]
    assert isinstance(handler, net.TimedHttps) and handler._context.sslsocket_class is net.TimedTls
    assert handler._context.check_hostname and handler._context.verify_mode.name == "CERT_REQUIRED"


# ------------------------------------------------------------------ F03: a deleted key starts nothing more
@each_service
def test_a_key_deleted_while_the_request_is_made_ready_is_not_sent(api, monkeypatch, name):
    a, post = api(name), APIS[name].post

    def delete_meanwhile(key, payload):
        out = post(key, payload)
        askai.forget(key)
        return out
    monkeypatch.setattr(APIS[name], "post", delete_meanwhile)
    assert _kind(name) == "nokey" and a.asked == []


def test_the_key_is_asked_for_once_more_when_the_line_is_open():
    """Connecting takes a moment: the last look is right before the first byte."""
    order = []
    server = socket.create_server(("127.0.0.1", 0))

    def wanted():
        order.append("asked")
        raise askai.AskError("nokey")
    try:
        conn = Plain("127.0.0.1", server.getsockname()[1], timeout=5, wanted=wanted)
        with pytest.raises(askai.AskError):
            conn.request("GET", "/", headers={"x-api-key": "secret"})
        c, _a = server.accept()
        conn.close()
        with c:
            c.settimeout(5)
            assert order == ["asked"] and c.recv(100) == b""             # connected, but nothing was sent
    finally:
        server.close()
    seen = []

    class Web:
        def open(self, req, timeout=None):
            seen.append(req.wanted)
            return io.BytesIO(json.dumps(_answer("claude", "claude-opus-5-6")).encode())
    askai.OPENER, old = Web(), askai.OPENER
    try:
        askai.send(CLAUDE, {"model": "claude-opus-5-6"})
        askai.forget(CLAUDE)
        with pytest.raises(askai.AskError):
            seen[0]()
    finally:
        askai.OPENER = old
        askai.keep(CLAUDE)


@each_service
def test_nothing_holds_a_deleted_key(api, name):
    api(name, models=[])
    _ask(name)
    s = askai.service(name)
    held = [v for v in vars(s.choice).values() if isinstance(v, str)]
    assert str(KEYS[name]) not in held                                   # not even before
    askai.forget(KEYS[name])
    assert s.choice._listed == [] and s.choice._ask_again is None and s.choice.used == {}


def test_a_waiting_question_goes_with_its_key(api):
    a, got, hold, began = api("claude"), [], threading.Event(), threading.Event()
    real = a.open

    def slow(req, timeout=None):
        if req.get_method() == "POST":
            began.set()
            hold.wait(10)
        return real(req, timeout)
    a.open = slow
    asker = askai.Asker(lambda kind, **kw: got.append((kind, kw.get("error"), kw["question"])))
    asker.start()
    asker.ask(CLAUDE, "one", CATALOGUE)
    assert began.wait(10)
    asker.ask(CLAUDE, "two", CATALOGUE)
    askai.forget(CLAUDE)
    assert asker._jobs.empty()                                           # the job with the key is gone at once
    hold.set()
    asker.stop()
    asker.join(10)
    assert ("error", "nokey", "two") in got and len(a.asked) == 1


# ------------------------------------------------------------------ F05: replaced settings, not restarted yet
@each_service
def test_after_a_failed_restart_nothing_is_sent(api, monkeypatch, name):
    a = api(name, models=[])
    monkeypatch.setattr(askai, "_blocked", False, raising=False)
    askai.block()
    assert _kind(name) == "restart" and a.lists == 0 and a.asked == []
    assert askai.error_text("restart") != askai.error_text("net")


# ------------------------------------------------------------------ F09 (owner, 26.12.2026), O3: only a known price by itself
NEWER = {"claude": ("claude-opus-5-6", "claude-opus-6"), "openai": ("gpt-6.2-sol", "gpt-6.4-sol"),
         "gemini": ("gemini-helium", "gemini-5-helium")}


@each_service
def test_a_newer_model_without_a_known_price_is_shown_and_not_used(api, name):
    known, new = NEWER[name]
    a = api(name, models=[new, known])
    _ask(name)
    s = askai.service(name)
    assert a.asked == [known] and s.choice.newer() == new
    assert APIS[name].price(new) is None and APIS[name].cost_usd(new, {}) is None


@each_service
def test_a_newer_model_with_a_known_price_is_used_when_it_is_not_dearer(api, monkeypatch, name):
    known, new = NEWER[name]
    same = APIS[name].price(known)
    for price, used in ((same, new), (tuple(p / 2 for p in same), new), ((same[0] * 2, *same[1:]), known),
                        ((same[0], same[1] * 2, same[2]), known), ((*same[:2], same[2] * 2), known)):
        monkeypatch.setitem(APIS[name].PRICES, new, price)
        a = api(name, models=[new, known])
        _ask(name)
        assert a.asked == [used] and askai.service(name).choice.newer() == "", price


@each_service
def test_an_unknown_model_the_user_picked_is_used_and_its_cost_is_unknown(api, name):
    known, new = NEWER[name]
    a = api(name, line=new, models=[new, known])
    s = askai.service(name)
    before, unpriced = s.meter.usd, s.meter.unpriced
    _ask(name)
    assert a.asked == [new] and s.meter.usd == before and s.meter.unpriced == unpriced + 1
    assert askai.current_model(name) == new and s.unknown_price()
    a.fails[new] = (404, {})                                             # gone: no other is known not to cost more
    assert _kind(name) == "dearer" and a.asked == [new, new]


@each_service
def test_no_unknown_model_steps_in_after_an_error(api, name):
    known, new = NEWER[name]
    for fault in ((404, {}), (503, {}), (400, {})):
        a = api(name, models=[new, known], fails={known: fault})
        kind = ""
        try:
            _ask(name)
        except askai.AskError as e:
            kind = e.kind
        assert a.lists == 1 and a.asked[0] == known and new not in a.asked      # the list was read, the known one asked
        assert kind or len(a.asked) > 1                                          # it stopped, or a known one stepped in


@pytest.mark.parametrize("mid", ["claude-haiku-4-5", "claude-haiku-4-5-20251001"])
def test_haiku_4_5_costs_ten_times_haiku_5_5_and_never_steps_in(api, mid):
    """O3: Anthropic's price page, 26.12.2026."""
    assert askclaude.price(mid) == (1.0, 5.0, 0.10) and askclaude.price("haiku") == (0.10, 0.50, 0.01)
    a = api("claude", line="haiku", models=["claude-haiku-5-5", mid], fails={"claude-haiku-5-5": (404, {})})
    assert _kind("claude") == "dearer" and a.asked == ["claude-haiku-5-5"]


def test_the_older_prices_of_anthropic():
    for mid, want in (("claude-opus-4-5-20251101", (5.0, 25.0, 0.50)), ("claude-opus-5", (5.0, 25.0, 0.50)),
                      ("claude-sonnet-4-5-20250929", (3.0, 15.0, 0.30)), ("claude-sonnet-4-6", (3.0, 15.0, 0.30)),
                      ("claude-sonnet-5", (2.0, 10.0, 0.20)), ("claude-sonnet-5-5", (2.0, 10.0, 0.10))):
        assert askclaude.price(mid) == want, mid
    assert askclaude.price("claude-sonnet-4-6-20260101") is None         # F09: an id not in the list has no price


def test_anthropic_picks_no_model_by_itself():
    """O3: "fallbacks": "default" – which model answers then is Anthropic's choice, and Sonnet 5 costs more. FSC-0029 (31):
    the lines' models by their names too – ``PRICES`` alone had other names before the correction, and it was green."""
    models = {*askclaude.PRICES, *askclaude.MODELS.values(), "claude-sonnet-5-6", "claude-sonnet-5-5"}
    for model in models:
        url, head, data = askclaude.post(CLAUDE, askclaude.request_body("s", "x", askai.SCHEMA, model=model))
        assert "fallbacks" not in json.loads(data) and "anthropic-beta" not in {k.lower() for k in head}


# ------------------------------------------------------------------ F08: a stand-in is not for picking
def test_a_stored_stand_in_is_the_default(api):
    a = api("gemini", line="neon", models=["gemini-4-carbon", "gemini-4-neon", "gemini-helium"])
    _ask("gemini")
    assert a.asked == ["gemini-helium"] and askai.service("gemini").line == "helium"
    a = api("gemini", line="carbon", models=["gemini-4-carbon", "gemini-4-neon"], fails={"gemini-4-carbon": (404, {})})
    _ask("gemini")
    assert a.asked == ["gemini-4-carbon", "gemini-4-neon"]                # it still steps in for Carbon


# ------------------------------------------------------------------ F10: no second try where none helps
TWO = {"claude": ["claude-opus-5-6", "claude-opus-5-5"], "openai": ["gpt-6.2-sol", "gpt-6.1-sol"],
       "gemini": ["gemini-helium", "gemini-3.5-flash-lite"]}
NO_KEY = {"status": "INVALID_ARGUMENT", "details": [{"reason": "API_KEY_INVALID"}]}


@pytest.mark.parametrize("name,fault,kind", [
    ("claude", (400, {"message": "Your credit balance is too low"}), "quota"), ("claude", (402, {}), "quota"),
    ("claude", (400, {"type": "billing_error"}), "quota"),
    ("claude", (429, {"code": "model_not_found"}), "rate"), ("claude", (403, {"code": "model_not_found"}), "denied"),
    ("openai", (429, {"code": "model_not_found"}), "rate"), ("openai", (401, {"code": "model_not_found"}), "auth"),
    ("openai", (400, {"code": "billing_not_active"}), "quota"), ("openai", (403, {}), "denied"),
    ("gemini", (400, NO_KEY), "auth"), ("gemini", (429, {"code": "model_not_found"}), "rate")])
def test_a_wrong_key_no_credit_or_a_limit_ends_the_question(api, name, fault, kind):
    a = api(name, models=TWO[name], fails={m: fault for m in TWO[name]})
    assert _kind(name) == kind and a.asked == TWO[name][:1]


@each_service
@pytest.mark.parametrize("code,kind", [(401, "auth"), (402, "quota"), (403, "denied"), (429, "rate")])
def test_a_refused_list_of_models_sends_no_question(api, name, code, kind):
    a = api(name, models=(code, {}))
    assert _kind(name) == kind and a.lists == 1 and a.asked == []
    assert _kind(name) == kind and a.lists == 2                           # the next question asks anew


def test_a_wrong_gemini_key_is_seen_at_the_list(api):
    a = api("gemini", models=(400, NO_KEY))
    assert _kind("gemini") == "auth" and a.asked == []


@each_service
@pytest.mark.parametrize("fault", [(500, {}), (503, {}), urllib.error.URLError("offline"), TimeoutError()])
def test_a_list_that_only_fails_does_not_stop_the_question(api, name, fault):
    """No connection, or the service overloaded – and nothing else (tests/test_ai_round2.py, 13)."""
    a = api(name, models=fault)
    _ask(name)
    assert a.asked == [APIS[name].MODELS[APIS[name].DEFAULT]]


# ------------------------------------------------------------------ F12: no free text as a model's name
def test_a_made_up_model_name_reaches_neither_log_nor_diagnosis(api, caplog):
    bad = ["claude-opus-5-6\nsecret text", "claude-opus-secret", "claude-x-opus-5-6", "claude-opus-5-6 ", "claude-opus-٥-6",
           "claude-3-opus-20240229"]
    assert [askclaude.line_of(m) for m in bad] == [""] * len(bad) and askclaude.line_of("claude-opus-5-6") == "opus"
    a = api("claude", models=bad, fails={"claude-opus-5-6": (503, {})})
    with caplog.at_level(logging.DEBUG, "fogscout"):
        assert _kind("claude") == "busy"
    assert a.asked == ["claude-opus-5-6"] and "secret" not in caplog.text and "Opus 5.6" in caplog.text
    for other in ("gpt-٦-sol", "gemini-٦-helium"):
        assert askopenai.line_of(other) == "" and askgemini.line_of(other) == ""


# ------------------------------------------------------------------ F19: only what was sent counts
def test_an_entry_that_was_not_sent_is_no_answer(monkeypatch):
    big = [(f"e{i}", "x") for i in range(askai.MAX_CATALOGUE + 1)]
    sent = []

    def answer(key, system, content, *a, **k):
        sent.append(content[0]["text"])
        return {"answer": "", "ids": [big[-1][0], big[-2][0]]}
    monkeypatch.setattr(askai, "request", answer)
    assert askai.ask(CLAUDE, "q", iter(big))[1] == [big[-2][0]] and big[-1][0] + "\t" not in sent[0]


# ------------------------------------------------------------------ F20: a wrapped timeout; four tries are not all models
def test_a_timeout_while_connecting_is_one_too(api):
    a = api("claude", models=TWO["claude"], fails={"claude-opus-5-6": urllib.error.URLError(TimeoutError("slow"))})
    assert _kind("claude") == "net"
    _ask("claude")
    assert a.asked == TWO["claude"]                                       # the silent one rests


def test_four_missing_models_are_not_all(api, monkeypatch):
    models = [f"claude-opus-5-{n}" for n in (15, 14, 13, 12, 11)]
    for m in models:
        monkeypatch.setitem(askclaude.PRICES, m, (4.0, 20.0, 0.20))
    a = api("claude", models=models, fails={m: (404, {}) for m in models[:4]})
    assert _kind("claude") == "tries" and a.asked == models[:4]
    assert askai.error_text("tries") not in (askai.error_text("net"), askai.error_text("dearer"))
    _ask("claude")
    assert a.asked[-1] == models[4]


def test_an_overloaded_model_is_not_a_missing_one(api):
    a = api("claude", models=TWO["claude"], fails={"claude-opus-5-6": (529, {}), "claude-opus-5-5": (404, {})})
    assert _kind("claude") == "busy" and a.asked == TWO["claude"]


# ------------------------------------------------------------------ O5: Google does not take "do not store"
@pytest.mark.parametrize("err", [
    {"message": "Invalid JSON payload received. Unknown name \"store\": Cannot find field."},
    {"message": "x", "details": [{"fieldViolations": [{"field": "store"}]}]}])
def test_google_refuses_not_to_store_so_it_stops(api, err):
    a = api("gemini", models=TWO["gemini"], fails={m: (400, err) for m in TWO["gemini"]})
    assert _kind("gemini") == "store" and len(a.asked) == 1
    assert "speichern" in askai.error_text("store")
    assert askgemini.error_kind(400, {"message": "the image could not be restored"}) == "request"
