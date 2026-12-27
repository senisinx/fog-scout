"""FSC-0029: the connection to the AI services, the list of models and how long a key lives. The number in a test's name is
the finding's (FSC-0022, TRIAGE-002). No request leaves this PC: a fake transport, or a server on this PC; made-up keys."""
import gc
import http.client
import io
import json
import re
import socket
import threading
import time
import urllib.error
import weakref

import pytest

from fogscout import askai, askclaude, askgemini, askopenai, editcommands, net
import test_ai_review
import test_ai_round2
import test_askopenai
from test_ai_review import APIS, CLAUDE, GEMINI, KEYS, OPENAI, TWO, _ask, _kind, each_service
from test_ai_round2 import _import, _Line

api, card, no_restart = test_ai_review.api, test_askopenai.card, test_ai_round2.no_restart       # the fixtures


# ------------------------------------------------------------------ 14: Google does not take "do not store"
UNKNOWN = "Invalid JSON payload received. Unknown name \"%s\": Cannot find field."


def _field(name):
    return {"message": "x", "details": [{"fieldViolations": [{"field": name}]}]}


@pytest.mark.parametrize("code", [400, 404, 422])
@pytest.mark.parametrize("err", [
    {"message": UNKNOWN % "store"}, {"message": UNKNOWN % "Store"}, {"message": "STORE is not supported"}, _field("store"),
    _field("Store"), _field("generationConfig.store"), _field("generation_config.STORE")],
    ids=["text", "Text", "TEXT", "field", "Field", "path", "PATH"])
def test_14_google_refuses_not_to_store_so_it_stops_whatever_the_form(api, err, code):
    a = api("gemini", models=TWO["gemini"], fails={m: (code, err) for m in TWO["gemini"]})
    assert _kind("gemini") == "store" and len(a.asked) == 1


def test_14_another_word_or_field_is_no_such_refusal():
    for err in ({"message": "the image could not be restored"}, {"message": "datastore"}, _field("contents.restore"),
                _field("store.name"), _field(None), _field(5)):
        assert askgemini.error_kind(400, err) == "request" and askgemini.error_kind(404, err) == "gone", err


# ------------------------------------------------------------------ 15: one list for all, and an abort costs nothing
OLDER = {"claude": "claude-opus-5-5", "openai": "gpt-6.1-sol", "gemini": "gemini-3-helium"}   # not the guess


class _List:
    """The service's list of models: every fetch waits for ``go`` and then gives (or raises) the next of ``answers``."""

    def __init__(self, monkeypatch, name, *answers):
        self.answers, self.fetched, self.sent = list(answers), 0, []
        self.began, self.go = threading.Event(), threading.Event()
        s = askai.service(name)
        monkeypatch.setitem(s.api.PRICES, OLDER[name], s.api.price(s.api.DEFAULT))
        monkeypatch.setattr(s.api, "available", self.available)
        monkeypatch.setattr(askai, "send", self.send)
        self.choice = s.choice

    def available(self, key):
        self.fetched += 1
        answer = self.answers.pop(0)
        self.began.set()
        assert self.go.wait(20)
        if isinstance(answer, Exception):
            raise answer
        return answer

    def send(self, key, payload, timeout=0):
        askai._only_kept(key)                                               # as the real one
        self.sent.append(payload)
        return {}


def _two_at_once(lists, key):
    """Two questions, the second while the list of the first is still on its way; how each ended."""
    ends = {}

    def question(n):
        try:
            lists.choice.deliver(key, lambda model: model, 5)
            ends[n] = "answered"
        except askai.AskError as e:
            ends[n] = e.kind
        except Exception as e:
            ends[n] = type(e).__name__
    threads = [threading.Thread(target=question, args=(n,), daemon=True) for n in (1, 2)]
    threads[0].start()
    assert lists.began.wait(10)
    threads[1].start()
    time.sleep(0.4)
    early = list(lists.sent)
    lists.go.set()
    for t in threads:
        t.join(20)
    assert not any(t.is_alive() for t in threads)
    return early, ends


def _listed(name, model):
    return [{"id": model, "line": APIS[name].line_of(model), "active": True}]


@each_service
def test_15a_a_second_question_waits_for_the_same_list(api, monkeypatch, name):
    api(name)
    older = OLDER[name]
    lists = _List(monkeypatch, name, _listed(name, older))
    early, ends = _two_at_once(lists, KEYS[name])
    assert early == [] and ends == {1: "answered", 2: "answered"}
    assert lists.sent == [older, older] and lists.fetched == 1


@each_service
def test_15a_a_refused_list_ends_both_questions(api, monkeypatch, name):
    api(name)
    lists = _List(monkeypatch, name, askai.AskError("denied", "HTTP 403", 403))
    assert _two_at_once(lists, KEYS[name]) == ([], {1: "denied", 2: "denied"})
    assert lists.sent == [] and lists.fetched == 1


@each_service
def test_15a_without_a_connection_both_go_on_without_a_list(api, monkeypatch, name):
    api(name)
    lists = _List(monkeypatch, name, askai.AskError("net", "gaierror"))
    early, ends = _two_at_once(lists, KEYS[name])
    assert early == [] and ends == {1: "answered", 2: "answered"} and lists.fetched == 1
    assert lists.sent == [APIS[name].MODELS[APIS[name].DEFAULT]] * 2


@each_service
@pytest.mark.parametrize("why", ["changed", "nokey"])
def test_15a_what_ended_only_the_first_question_does_not_end_the_second(api, monkeypatch, name, why):
    api(name)
    lists = _List(monkeypatch, name, askai.AskError(why), _listed(name, OLDER[name]))
    early, ends = _two_at_once(lists, KEYS[name])
    assert early == [] and ends == {1: why, 2: "answered"} and lists.fetched == 2 and lists.sent == [OLDER[name]]


@each_service
def test_15a_a_waiting_question_ends_with_its_key(api, monkeypatch, name):
    api(name)
    lists = _List(monkeypatch, name, _listed(name, OLDER[name]))
    real = lists.go.wait
    monkeypatch.setattr(lists.go, "wait", lambda t: real(t) and (askai.forget(KEYS[name]) or True))
    try:
        assert _two_at_once(lists, KEYS[name])[1] == {1: "nokey", 2: "nokey"} and lists.sent == []
    finally:
        askai.keep(KEYS[name])


@each_service
@pytest.mark.parametrize("end", [askai.AskError("changed"), askai.AskError("nokey"), RuntimeError("x")],
                         ids=["changed", "nokey", "unexpected"])
def test_15a2_an_abort_leaves_the_next_question_its_list(api, monkeypatch, name, end):
    api(name)
    lists = _List(monkeypatch, name, end, _listed(name, OLDER[name]))
    lists.go.set()
    with pytest.raises(type(end)):
        lists.choice.deliver(KEYS[name], lambda model: model, 5)
    assert lists.sent == []
    lists.choice.deliver(KEYS[name], lambda model: model, 5)
    assert lists.fetched == 2 and lists.sent == [OLDER[name]]


# ------------------------------------------------------------------ 15c, N3, 19: the answer that says no
class _Body(io.BytesIO):
    """An error answer whose reading ends in ``fault`` (None: it is whole)."""

    def __init__(self, data=b"{}", fault=None):
        super().__init__(data)
        self.fault, self.reads = fault, 0

    def read(self, *a):
        self.reads += 1
        if self.fault is not None:
            raise self.fault
        return super().read(*a)


class _Refuses:
    """Every request of this kind (``GET`` the list, ``POST`` the question) ends in ``code`` with ``body``."""

    def __init__(self, code, body, method="POST"):
        self.code, self.body, self.method, self.asked = code, body, method, []

    def open(self, req, timeout=None):
        self.asked.append(req.get_method())
        if req.get_method() != self.method:
            return io.BytesIO(b'{"data": [], "models": []}')
        raise urllib.error.HTTPError(req.full_url, self.code, "x", {}, self.body)


def _end(name):
    """(kind, words) of a question that is not answered – anything but an AskError is a raw exception."""
    try:
        _ask(name)
    except askai.AskError as e:
        return e.kind, str(e)
    except Exception as e:
        return type(e).__name__, "raw"
    return "answered", ""


@each_service
@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize("code", [400, 404, 503])
def test_15c_a_timeout_while_the_error_is_read_is_a_timeout(api, monkeypatch, name, method, code):
    api(name)
    web = _Refuses(code, _Body(fault=TimeoutError("slow")), method)
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name) == ("net", "TimeoutError")
    assert web.asked == (["GET"] if method == "GET" else ["GET", "POST"])                      # nothing after it


@each_service
@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize("fault", [http.client.IncompleteRead(b"{"), ConnectionResetError(104, "x")], ids=["short", "reset"])
def test_15c_an_error_that_breaks_off_is_no_raw_exception(api, monkeypatch, name, method, fault):
    """What was refused is not known then – perhaps "do not store": no second model. (An unusable list is "bad": the words of
    "net" ask for the internet connection, test_13 of the second round.)"""
    api(name)
    web = _Refuses(400, _Body(fault=fault), method)
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == ("bad" if method == "GET" else "net")
    assert web.asked == (["GET"] if method == "GET" else ["GET", "POST"])


@each_service
def test_15c_what_the_code_alone_says_still_counts(api, monkeypatch, name):
    api(name)
    for code, kind in ((401, "auth"), (403, "denied"), (429, "rate")):
        monkeypatch.setattr(askai, "OPENER", _Refuses(code, _Body(fault=http.client.IncompleteRead(b"{"))))
        assert _end(name)[0] == kind


LIES = {"claude": {"type": "billing_error", "message": "credit"}, "openai": {"code": "insufficient_quota"},
        "gemini": {"details": [{"reason": "API_KEY_INVALID"}]}}


@each_service
@pytest.mark.parametrize("method", ["GET", "POST"])
@pytest.mark.parametrize("code", [301, 302, 303, 307, 308])
def test_n3_the_body_of_a_redirect_is_not_read(api, monkeypatch, name, method, code):
    api(name)
    body = _Body(json.dumps({"error": LIES[name]}).encode())
    monkeypatch.setattr(askai, "OPENER", _Refuses(code, body, method))
    assert _end(name)[0] == ("bad" if method == "GET" else "net") and body.reads == 0 and body.closed


@pytest.fixture
def refusing(monkeypatch):
    """The real opener on a line in memory that answers 401; the bodies it handed out."""
    bodies = []

    class Answer(_Line):
        def makefile(self, *a, **k):
            bodies.append(_Body(b'HTTP/1.1 401 No\r\nContent-Length: 12\r\n\r\n{"error":{}}'))
            return bodies[-1]

    class Socket(net._Timed, Answer):
        pass

    def connect(self):
        self.sock = Socket()
    monkeypatch.setattr(http.client.HTTPSConnection, "connect", connect)
    monkeypatch.setattr(askai, "OPENER", net.strict_opener())
    return bodies


@each_service
@pytest.mark.parametrize("what", ["send", "list", "question"])
def test_19_after_an_error_nothing_holds_the_key_or_the_answer(api, refusing, monkeypatch, name, what):
    """No garbage collection: what is held only by a circle counts as held."""
    api(name)
    monkeypatch.setattr(askai, "OPENER", net.strict_opener())
    key = askai.Key(name, str(KEYS[name]))
    if what == "question":                                                   # the list says nothing, the question is refused
        monkeypatch.setattr(APIS[name], "available", lambda k: [])
    act = {"send": lambda k: askai.send(k, askai.service(name).api.request_body("s", "q", askai.SCHEMA)),
           "list": lambda k: APIS[name].available(k), "question": lambda k: askai.ask(k, "q", [("a", "A")])}[what]
    alive = weakref.ref(key)
    gc.collect()
    gc.disable()
    try:
        kind = ""
        try:
            act(key)
        except askai.AskError as e:
            kind = e.kind
        del key
        answers = [weakref.ref(b) for b in refusing]
        assert kind == "auth" and all(b.closed for b in refusing) and answers
        refusing.clear()
        assert alive() is None and [a() for a in answers] == [None] * len(answers)
    finally:
        gc.enable()


@each_service
def test_19_a_request_without_a_connection_holds_no_key(api, monkeypatch, name):
    class Dead:
        def open(self, req, timeout=None):
            raise urllib.error.URLError(OSError("x"))
    api(name)
    monkeypatch.setattr(askai, "OPENER", Dead())
    key = askai.Key(name, str(KEYS[name]))
    alive = weakref.ref(key)
    gc.collect()
    gc.disable()
    try:
        try:
            askai.ask(key, "q", [("a", "A")])
        except askai.AskError as e:
            assert e.kind == "net"
        del key
        assert alive() is None
    finally:
        gc.enable()


@each_service
@pytest.mark.parametrize("fault", [ConnectionRefusedError(111, "x"), TimeoutError("timed out")], ids=["refused", "timeout"])
def test_19_nor_does_a_connection_that_was_never_made(api, monkeypatch, name, fault):
    """With the real opener: what connecting ends in holds neither the connection nor the request."""
    api(name)
    monkeypatch.setattr(askai, "OPENER", net.strict_opener())

    def create(*a, **k):
        raise fault.with_traceback(None)
    where = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("192.0.2.1", 443))]
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: list(where))
    monkeypatch.setattr(socket, "create_connection", create)
    key = askai.Key(name, str(KEYS[name]))
    alive = weakref.ref(key)
    gc.collect()
    gc.disable()
    try:
        try:
            askai.send(key, askai.service(name).api.request_body("s", "q", askai.SCHEMA))
        except askai.AskError as e:
            assert e.kind == "net" and str(e) == ("TimeoutError" if isinstance(fault, TimeoutError) else "URLError")
        del key
        fault.with_traceback(None)                                            # this test keeps the exception itself
        fault.__context__ = None
        assert alive() is None
    finally:
        gc.enable()


# ------------------------------------------------------------------ 16: templates from a file
def test_16_imported_templates_are_clean_before_they_are_the_settings(tmp_path, card, no_restart):
    raw = [{"name": "Intro", "ops": [{"op": "fade", "in": 1, "out": 2, "text": "SECRET"}], "note": "SECRET"},
           {"name": "leer", "ops": "SECRET"}]
    want = editcommands.templates(raw)
    assert want and want != raw and "SECRET" not in json.dumps(want)
    st = _import(tmp_path, card, lambda c: None, edit_templates=raw)
    assert st.get("edit_templates") == want
    assert "SECRET" not in open(st.path, encoding="utf-8").read()


def test_16_templates_that_cannot_be_read_do_not_stop_the_import(tmp_path, card, no_restart, monkeypatch):
    def broken(value):
        raise OverflowError("x")
    monkeypatch.setattr(editcommands, "templates", broken)
    assert _import(tmp_path, card, lambda c: None, claude_on=True, edit_templates=[{"name": "a"}]).get("claude_on") is True


# ------------------------------------------------------------------ 21: the limit holds from the beginning
class _Server(threading.Thread):
    """A server on this PC: takes one connection, then sends ``piece`` every 0.05 s (nothing: only keeps it open)."""

    def __init__(self, piece=b"", first=b""):
        super().__init__(daemon=True)
        self.sock = socket.create_server(("127.0.0.1", 0))
        self.port, self.piece, self.first, self.over = self.sock.getsockname()[1], piece, first, threading.Event()

    def run(self):
        try:
            c, _a = self.sock.accept()
            with c:
                if self.first:
                    c.recv(65536)
                    c.sendall(self.first)
                while not self.over.wait(0.05):
                    if self.piece:
                        c.sendall(self.piece)
        except OSError:
            pass

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *a):
        self.over.set()
        self.sock.close()


def _connecting(conn, most):
    """Connecting ends with a TimeoutError in time (the limit of the whole is 0.5 s, the socket's alone 3 s)."""
    began = time.monotonic()
    try:
        with pytest.raises(TimeoutError):
            conn.connect()
    finally:
        conn.close()
    assert time.monotonic() - began < most


def _timed(host, port):
    context = net.TimedHttps()._context
    return net.TimedConnection(host, port, timeout=3.0, spare=-2.5, context=context)


def test_21_a_silent_tls_server_ends_at_the_limit():
    with _Server() as s:
        _connecting(_timed("127.0.0.1", s.port), 2.0)


@pytest.mark.parametrize("piece", [b"", b"X-Slow: 1\r\n"], ids=["silent", "trickling"])
def test_21_a_slow_proxy_ends_at_the_limit(piece):
    """``piece``: a header every 0.05 s – the socket's own timeout begins anew with each."""
    with _Server(piece, b"HTTP/1.1 200 OK\r\n") as s:
        conn = _timed("127.0.0.1", s.port)
        conn.set_tunnel("example.invalid", 443)
        _connecting(conn, 2.0)


def test_21_all_addresses_of_a_host_share_the_limit(monkeypatch):
    """As ``socket.create_connection`` has it: every address may take the whole timeout. (No name is asked for here.)"""
    where = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (f"192.0.2.{n}", 443)) for n in (1, 2, 3)]
    tried = []

    def create(address, timeout=None, *a, **k):
        for _x in (where if address[0] == "example.invalid" else [address]):
            tried.append(address[0])
            time.sleep(timeout)
            if timeout <= 0:
                break
        raise TimeoutError("timed out")
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: list(where))
    monkeypatch.setattr(socket, "create_connection", create)
    _connecting(_timed("example.invalid", 443), 1.5)
    assert tried == ["192.0.2.1"]                                           # the first took all the time there was


def test_21_an_address_that_refuses_makes_way_for_the_next(monkeypatch):
    with _Server(b"", b"") as s:
        real, tried = socket.create_connection, []

        def create(address, *a, **k):
            tried.append(address[0])
            if address[0] == "192.0.2.1":
                raise ConnectionRefusedError(111, "x")
            return real(address, *a, **k)
        monkeypatch.setattr(socket, "getaddrinfo", lambda *a, _r=socket.getaddrinfo, **k: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, s.port)) for ip in ("192.0.2.1", "127.0.0.1")]
            if a[0] == "example.invalid" else _r(*a, **k))
        monkeypatch.setattr(socket, "create_connection", create)
        _connecting(_timed("example.invalid", s.port), 2.0)                   # connected; then the silent TLS server
    assert tried == ["192.0.2.1", "127.0.0.1"]


# ------------------------------------------------------------------ N4: which right is missing
SCOPE = {"message": "You have insufficient permissions for this operation. Missing scopes: %s. Check that you have the "
                    "correct role in your organization, and if you're using a restricted API key, that it has the "
                    "necessary scopes."}


@pytest.mark.parametrize("code", [401, 403])
def test_n4_a_key_without_the_right_to_the_list_is_refused_and_told_so(api, code):
    a = api("openai", models=(code, {"message": SCOPE["message"] % "api.model.read"}))
    kind = _kind("openai")
    assert a.asked == [] and a.lists == 1                                     # still refused: no question is sent
    text = askai.error_text(kind)
    assert "api.model.read" in text and "Modell" in text and kind in askai.FINAL
    assert text not in (askai.error_text("auth"), askai.error_text("denied"), askai.error_text("net"))


@pytest.mark.parametrize("code", [401, 403])
def test_n4_another_missing_right_is_no_wrong_key(api, code):
    a = api("openai", models=TWO["openai"], fails={m: (code, {"message": SCOPE["message"] % "model.request"})
                                                   for m in TWO["openai"]})
    assert _kind("openai") == "denied" and len(a.asked) == 1


def test_n4_a_wrong_key_stays_a_wrong_key():
    for err in ({}, {"code": "invalid_api_key", "message": "Incorrect API key provided: sk-…"}):
        assert askopenai.error_kind(401, err) == "auth"
    assert askclaude.error_kind(401, {"message": SCOPE["message"]}) == "auth"       # OpenAI's words, only there


def test_n4_every_window_knows_the_words():
    """The same table everywhere (askai.ERRORS); one that has its own must not fall back to "no internet"."""
    from fogscout import editorclaude
    kind = askopenai.error_kind(403, {"message": SCOPE["message"] % "api.model.read"})
    assert re.search("api.model.read", editorclaude.ERROR_WORDS.get(kind, ""))


assert CLAUDE and OPENAI and GEMINI                                         # the made-up keys of test_ai_review
