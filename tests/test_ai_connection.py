"""FSC-0029: the connection to the AI services, the list of models and how long a key lives. The number in a test's name is
the finding's (FSC-0022, TRIAGE-002). No request leaves this PC: a fake transport, or a server on this PC; made-up keys."""
import gc
import http.client
import io
import json
import re
import socket
import threading
import types
import urllib.error
import weakref

import pytest

from fogscout import askai, askclaude, askgemini, askopenai, editcommands, net
import test_ai_review
import test_ai_round2
import test_askopenai
from test_ai_review import APIS, CLAUDE, GEMINI, KEYS, OPENAI, TWO, _ask, _kind, _rows, each_service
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


@pytest.mark.parametrize("code", [400, 404, 422])
@pytest.mark.parametrize("violation", [
    {"field": "request['STORE']"}, {"field": 'request["store"]'}, {"field": "request[store]"}, {"field": "/store"},
    {"field": "", "description": "Unknown field store"}, {"description": "Cannot find field: Store."}],
    ids=["['']", '[""]', "[]", "/", "description", "only description"])
def test_14_every_form_of_a_path_and_the_description_count(api, violation, code):
    """Codex 2. Only these name it: the message of the whole does not."""
    err = {"message": "Invalid request payload", "details": [{"fieldViolations": [violation]}]}
    a = api("gemini", models=TWO["gemini"], fails={m: (code, err) for m in TWO["gemini"]})
    assert _kind("gemini") == "store" and len(a.asked) == 1


def test_14_similar_words_in_a_path_or_a_description_do_not():
    for violation in ({"field": "request['restore']"}, {"field": "storage"}, {"field": "request['data_store']"},
                      {"field": "x", "description": "the picture could not be restored from storage"}):
        err = {"message": "Invalid request payload", "details": [{"fieldViolations": [violation]}]}
        assert askgemini.error_kind(400, err) == "request" and askgemini.error_kind(404, err) == "gone", violation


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


@pytest.fixture
def waiting(monkeypatch):
    """Set as soon as a question waits for the list that another one fetches."""
    waits = threading.Event()

    class Done(threading.Event):
        def wait(self, timeout=None):
            waits.set()
            return super().wait(timeout)

    class Fetching(askai._Fetching):
        def __init__(self):
            super().__init__()
            self.done = Done()
    monkeypatch.setattr(askai, "_Fetching", Fetching)
    return waits


def _two_at_once(lists, waiting, key, second=None, meanwhile=None):
    """Two questions; the second (with the key ``second``) waits for the list of the first, which is on its way – then
    ``meanwhile`` happens and the list arrives. (What was sent before that, how each ended.)"""
    ends = {}

    def question(n, k):
        try:
            lists.choice.deliver(k, lambda model: model, 5)
            ends[n] = "answered"
        except askai.AskError as e:
            ends[n] = e.kind
        except Exception as e:
            ends[n] = type(e).__name__
    threads = [threading.Thread(target=question, args=(n, k), daemon=True) for n, k in ((1, key), (2, second or key))]
    try:
        threads[0].start()
        assert lists.began.wait(20) and not waiting.is_set()
        threads[1].start()
        assert waiting.wait(20)
        early = list(lists.sent)
        if meanwhile is not None:
            meanwhile(threads[1], ends)
    finally:
        lists.go.set()
    for t in threads:
        t.join(20)
    assert not any(t.is_alive() for t in threads)
    return early, ends


def _listed(name, model):
    return [{"id": model, "line": APIS[name].line_of(model), "active": True}]


@each_service
def test_15a_a_second_question_waits_for_the_same_list(api, waiting, monkeypatch, name):
    api(name)
    older = OLDER[name]
    lists = _List(monkeypatch, name, _listed(name, older))
    early, ends = _two_at_once(lists, waiting, KEYS[name])
    assert early == [] and ends == {1: "answered", 2: "answered"}
    assert lists.sent == [older, older] and lists.fetched == 1


@each_service
def test_15a_a_refused_list_ends_both_questions(api, waiting, monkeypatch, name):
    api(name)
    lists = _List(monkeypatch, name, askai.AskError("denied", "HTTP 403", 403))
    assert _two_at_once(lists, waiting, KEYS[name]) == ([], {1: "denied", 2: "denied"})
    assert lists.sent == [] and lists.fetched == 1


@each_service
def test_15a_without_a_connection_both_go_on_without_a_list(api, waiting, monkeypatch, name):
    api(name)
    lists = _List(monkeypatch, name, askai.AskError("net", "gaierror"))
    early, ends = _two_at_once(lists, waiting, KEYS[name])
    assert early == [] and ends == {1: "answered", 2: "answered"} and lists.fetched == 1
    assert lists.sent == [APIS[name].MODELS[APIS[name].DEFAULT]] * 2


@each_service
@pytest.mark.parametrize("why", ["changed", "nokey"])
def test_15a_what_ended_only_the_first_question_does_not_end_the_second(api, waiting, monkeypatch, name, why):
    api(name)
    lists = _List(monkeypatch, name, askai.AskError(why), _listed(name, OLDER[name]))
    early, ends = _two_at_once(lists, waiting, KEYS[name])
    assert early == [] and ends == {1: why, 2: "answered"} and lists.fetched == 2 and lists.sent == [OLDER[name]]


@each_service
def test_15a_a_waiting_question_ends_at_once_with_its_key(api, waiting, monkeypatch, name):
    """Codex 15: while the list of the first is still on its way – not when it arrives or after LIST_WAIT."""
    api(name)
    lists = _List(monkeypatch, name, _listed(name, OLDER[name]))

    def delete(second, ends):
        askai.forget(KEYS[name])
        second.join(15)
        assert not second.is_alive() and ends == {2: "nokey"} and not lists.go.is_set()
    try:
        assert _two_at_once(lists, waiting, KEYS[name], meanwhile=delete)[1] == {1: "nokey", 2: "nokey"}
        assert lists.sent == []
    finally:
        askai.keep(KEYS[name])


@each_service
@pytest.mark.parametrize("answer", ["list", "refused"])
def test_15a_a_waiting_question_looks_at_its_own_permission_first(api, waiting, monkeypatch, name, answer):
    """Codex 15: the result of the first question is no business of one that is not allowed any more."""
    api(name)
    lists = _List(monkeypatch, name, _listed(name, OLDER[name]) if answer == "list" else askai.AskError("denied", "x", 403))
    allowed = [True]
    second = askai.Key(name, str(KEYS[name]))
    second.permit = types.SimpleNamespace(holds=lambda: allowed[0])
    ends = _two_at_once(lists, waiting, KEYS[name], second, lambda *_a: allowed.clear() or allowed.append(False))[1]
    assert ends == {1: "answered" if answer == "list" else "denied", 2: "changed"} and lists.fetched == 1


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
    """What was refused is not known then – perhaps "do not store": no second model. An answer came, so it is not "net":
    those words ask for the internet connection (test_13 of the second round)."""
    api(name)
    web = _Refuses(400, _Body(fault=fault), method)
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad"
    assert web.asked == (["GET"] if method == "GET" else ["GET", "POST"])


# ---- the same with the standard library's own answers: one that is too short is no exception there (Codex 1, 3)
def _http(status, body=b"", length=None, head=b""):
    """The bytes of an answer; ``length``: what it announces (None: its real length)."""
    return b"HTTP/1.1 %d x\r\n%s%s\r\n%s" % (
        status, head, b"" if head else b"Content-Length: %d\r\n" % (len(body) if length is None else length), body)


class _Web:
    """Real http.client answers out of memory: ``lists`` to each GET (the last one again and again), ``answer`` to a POST."""

    def __init__(self, lists, answer=None):
        self.lists, self.answer, self.asked = list(lists), answer, []

    def open(self, req, timeout=None):
        self.asked.append(req.get_method())
        raw = self.answer if req.get_method() == "POST" else self.lists.pop(0) if len(self.lists) > 1 else self.lists[0]
        r = http.client.HTTPResponse(types.SimpleNamespace(makefile=lambda *_a: io.BytesIO(raw)), method=req.get_method())
        r.begin()
        if r.status >= 400:
            raise urllib.error.HTTPError(req.full_url, r.status, "x", r.headers, r)
        return r


def _models(name):
    return _http(200, json.dumps(_rows(name, TWO[name])).encode())


ERROR = json.dumps({"error": {"message": "no such model"}}).encode()
UNUSABLE = {"short": _http(404, ERROR, len(ERROR) + 57), "short, whole JSON": _http(404, ERROR, len(ERROR) + 1),
            "nothing of it": _http(404, b"", 90), "too large": _http(404, ERROR + b" " * askai.MAX_ERROR_BODY),
            "chunk": _http(404, b"5a\r\n{", head=b"Transfer-Encoding: chunked\r\n"),
            "no JSON": _http(404, b"<html>not found</html>"), "nothing": _http(404),
            "a list": _http(404, b"[" + ERROR + b"]"),
            "a text": _http(404, b'"gone"'), "no UTF-8": _http(404, b'{"error": "\xff"}')}


@each_service
@pytest.mark.parametrize("code", [400, 404])
@pytest.mark.parametrize("how", list(UNUSABLE))
def test_1_a_refusal_that_cannot_be_read_asks_no_second_model(api, monkeypatch, name, how, code):
    api(name)
    web = _Web([_models(name)], UNUSABLE[how].replace(b" 404 ", b" %d " % code, 1))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET", "POST"]


@each_service
def test_1_a_refusal_that_can_be_read_still_does(api, monkeypatch, name):
    api(name)
    web = _Web([_models(name)], _http(404, ERROR))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "dearer" and web.asked[:3] == ["GET", "POST", "POST"]


@each_service
@pytest.mark.parametrize("code,kind", [(401, "auth"), (402, "quota"), (403, "denied"), (429, "rate"), (500, "busy"),
                                       (529, "busy")])
@pytest.mark.parametrize("length", [90, None], ids=["short", "no JSON"])
def test_1_a_code_that_says_enough_counts_as_before(api, monkeypatch, name, code, kind, length):
    """One question; a model that is overloaded makes way for the other one of its line (Gemini has none here)."""
    api(name)
    web = _Web([_models(name)], _http(code, b"<html>", length))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == kind
    assert web.asked == ["GET"] + ["POST"] * (2 if kind == "busy" and name != "gemini" else 1)


@each_service
@pytest.mark.parametrize("raw", [_http(200, b'{"data": [], "models": []}', 90), _http(200, b"", 90),
                                 _http(200, b'5a\r\n{"data"', head=b"Transfer-Encoding: chunked\r\n")],
                         ids=["short", "nothing of it", "chunk"])
def test_3_a_list_that_breaks_off_is_no_missing_connection(api, monkeypatch, name, raw):
    """No question goes out, and the next one asks for the list again."""
    api(name)
    web = _Web([raw, _models(name)], _http(401, b"{}"))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET"]
    assert _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
@pytest.mark.parametrize("fault,kind", [(TimeoutError("slow"), "net"), (ConnectionResetError(104, "x"), "bad")],
                         ids=["timeout", "reset"])
def test_3_nor_is_one_that_ends_in_an_error_while_it_is_read(api, monkeypatch, name, fault, kind):
    api(name)

    class Web(_Web):
        def open(self, req, timeout=None):
            if not self.asked:
                self.asked.append("GET")
                return _Body(fault=fault)
            return super().open(req, timeout)
    web = Web([_models(name)], _http(401, b"{}"))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == kind and web.asked == ["GET"]
    assert _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
@pytest.mark.parametrize("how", ["{}", "null", "[]", '{"%s": null}', '{"%s": "broken"}', '{"%s": {}}'])
def test_4_an_answer_without_a_list_is_no_empty_list(api, monkeypatch, name, how):
    api(name)
    body = how.replace("%s", "models" if name == "gemini" else "data").encode()
    web = _Web([_http(200, body), _models(name)], _http(401, b"{}"))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET"]
    assert _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
def test_4_a_real_empty_list_is_one(api, monkeypatch, name):
    api(name)
    web = _Web([_http(200, b'{"%s": []}' % (b"models" if name == "gemini" else b"data"))], _http(401, b"{}"))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "auth" and web.asked == ["GET", "POST"]


@each_service
def test_3_an_answer_to_a_question_that_breaks_off_is_no_missing_connection_either(api, monkeypatch, name):
    api(name)
    web = _Web([_models(name)], _http(200, b"{}", 90))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET", "POST"]


@each_service
@pytest.mark.parametrize("code,kind", [(401, "auth"), (302, "net"), (503, "busy")])
def test_17_an_error_while_closing_changes_nothing(api, monkeypatch, name, code, kind):
    class Body(_Body):
        def close(self):
            super().close()
            raise OSError("closing")
    api(name)
    monkeypatch.setattr(askai, "OPENER", _Refuses(code, Body()))
    assert _end(name)[0] == kind


@each_service
def test_15c_what_the_code_alone_says_still_counts(api, monkeypatch, name):
    api(name)
    for code, kind in ((401, "auth"), (403, "denied"), (429, "rate")):
        monkeypatch.setattr(askai, "OPENER", _Refuses(code, _Body(fault=http.client.IncompleteRead(b"{"))))
        assert _end(name)[0] == kind


class _Answers:
    """The real opener on lines out of memory: ``answers`` are (bytes, what the line ends in) per connection, the last one
    again and again."""

    def __init__(self, monkeypatch, *answers):
        self.answers, self.asked, self.opener = list(answers), [], net.strict_opener()
        web = self

        class Below(_Line):
            def __init__(self, raw, fault):
                super().__init__()
                self.raw, self.fault = raw, fault

            def recv_into(self, buffer, *a):
                if not self.raw and self.fault is not None:
                    raise self.fault
                n = min(len(buffer), len(self.raw), 4096)
                buffer[:n], self.raw = self.raw[:n], self.raw[n:]
                return n

        class Socket(net._Timed, Below):
            def makefile(self, *a, **k):
                line = self

                class Raw(io.RawIOBase):
                    def readable(self):
                        return True

                    def readinto(self, buffer):
                        return line.recv_into(buffer)
                return io.BufferedReader(Raw())

        def connect(conn):
            conn.sock = Socket(*(web.answers.pop(0) if len(web.answers) > 1 else web.answers[0]))
        monkeypatch.setattr(http.client.HTTPSConnection, "connect", connect)
        monkeypatch.setattr(askai, "OPENER", self)

    def open(self, req, timeout=None):
        self.asked.append(req.get_method())
        return self.opener.open(req, timeout=timeout)


RESET = ConnectionResetError(104, "x")
HEADS = {"reset after the status": (b"HTTP/1.1 200 OK\r\n", RESET),
         "reset in a header": (b"HTTP/1.1 200 OK\r\nContent-Le", RESET),
         "no status line": (b"garbage\r\n\r\n", None),
         "too many headers": (b"HTTP/1.1 200 OK\r\n" + b"X: 1\r\n" * 150 + b"\r\n", None),
         "too long a header": (b"HTTP/1.1 200 OK\r\nX: " + b"a" * 70000, None),
         "timeout": (b"HTTP/1.1 200 OK\r\n", TimeoutError("slow"))}


@each_service
@pytest.mark.parametrize("how", list(HEADS))
def test_r3_1_an_answer_that_breaks_off_in_its_head_is_one(api, monkeypatch, name, how):
    """The service was reached: no question goes out without its list, and the next one asks for the list again."""
    api(name)
    web = _Answers(monkeypatch, HEADS[how], (_models(name), None), (_http(401, b"{}"), None))
    assert _end(name)[0] == ("net" if how == "timeout" else "bad") and web.asked == ["GET"]
    assert _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
@pytest.mark.parametrize("fault", [RESET, TimeoutError("slow"), None], ids=["reset", "timeout", "end"])
def test_r3_1_not_a_single_byte_is_no_answer(api, monkeypatch, name, fault):
    """As without a connection: the question goes on without the list."""
    api(name)
    web = _Answers(monkeypatch, (b"", fault), (_http(401, b"{}"), None))
    assert _end(name)[0] == "auth" and web.asked == ["GET", "POST"]


@each_service
def test_r3_12_only_a_200_is_the_list(api, monkeypatch, name):
    api(name)
    web = _Web([_models(name).replace(b" 200 ", b" 206 ", 1), _models(name)], _http(401, b"{}"))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET"]
    assert _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
@pytest.mark.parametrize("word", ["NaN", "Infinity", "-Infinity"])
def test_r3_15_what_json_does_not_know_is_no_list(api, monkeypatch, name, word):
    api(name)
    body = (json.dumps(_rows(name, TWO[name]))[:-1] + ', "x": %s}' % word).encode()
    web = _Web([_http(200, body), _models(name)], _http(401, b"{}"))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET"]
    assert _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
def test_r3_15_nor_a_refusal_that_can_be_read(api, monkeypatch, name):
    api(name)
    web = _Web([_models(name)], _http(404, ERROR[:-1] + b', "x": NaN}'))
    monkeypatch.setattr(askai, "OPENER", web)
    assert _end(name)[0] == "bad" and web.asked == ["GET", "POST"]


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
    asked, requests = [], []

    class Dead:
        def open(self, req, timeout=None):
            asked.append(req.get_method())
            requests.append(weakref.ref(req))
            raise urllib.error.URLError(OSError("x"))
    api(name)
    monkeypatch.setattr(askai, "OPENER", Dead())
    key = askai.Key(name, str(KEYS[name]))
    alive = weakref.ref(key)
    gc.collect()
    gc.disable()
    try:
        kind = ""
        try:
            askai.ask(key, "q", [("a", "A")])
        except askai.AskError as e:
            kind = e.kind
        del key
        assert kind == "net" and asked == ["GET", "POST"]                     # both went this way
        assert alive() is None and [r() for r in requests] == [None, None]
    finally:
        gc.enable()


@each_service
@pytest.mark.parametrize("fault", [ConnectionRefusedError, TimeoutError])
def test_19_nor_does_a_connection_that_was_never_made(api, wire, monkeypatch, name, fault):
    """With the real opener: what connecting ends in holds neither the connection nor the request."""
    api(name)
    monkeypatch.setattr(askai, "OPENER", net.strict_opener())
    wire.addresses = [_at("192.0.2.1", fault=fault)]
    key = askai.Key(name, str(KEYS[name]))
    alive = weakref.ref(key)
    gc.collect()
    gc.disable()
    try:
        end = ()
        try:
            askai.send(key, askai.service(name).api.request_body("s", "q", askai.SCHEMA))
        except askai.AskError as e:
            end = e.kind, str(e)
        del key
        assert end == ("net", "TimeoutError" if fault is TimeoutError else "URLError")
        assert [t[0] for t in wire.tried] == [("192.0.2.1", 443)] and alive() is None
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


@pytest.mark.parametrize("before", [[{"name": "Eigene", "ops": [{"op": "fade", "in": 1.0, "out": 2.0}]}], None])
def test_16_templates_that_cannot_be_cleaned_are_not_taken(tmp_path, card, no_restart, monkeypatch, before):
    """Codex 12: the ones that were there stay – in the program and in the file; the rest is imported, and a line says it."""
    def broken(value):
        raise OverflowError("x")
    said = []

    def meanwhile(c):
        if before is not None:
            c.settings.set("edit_templates", before)
        monkeypatch.setattr(editcommands, "templates", broken)
    st = _import(tmp_path, card, meanwhile, said, claude_on=True, edit_templates=[{"name": "a", "ops": "SECRET"}])
    text = open(st.path, encoding="utf-8").read()
    assert st.get("claude_on") is True and json.loads(text)["claude_on"] is True
    assert (st.get("edit_templates") or None) == before == (json.loads(text).get("edit_templates") or None)
    assert "SECRET" not in text and "SECRET" not in json.dumps(st.data)
    assert [t for t in said if "Vorlagen" in t] == [
        "Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben."]


OWN = [{"name": "Eigene", "ops": [{"op": "fade", "in": 1.0, "out": 2.0}]}]
UNCLEAN = "Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben."


@pytest.mark.parametrize("raw", [[{"name": "a", "ops": "invalid"}], [5], "text", {"a": 1}],
                         ids=["no steps", "a number in it", "a text", "an object"])
def test_r3_6_templates_of_which_nothing_is_left_are_not_taken(tmp_path, card, no_restart, raw):
    said = []
    st = _import(tmp_path, card, lambda c: c.settings.set("edit_templates", OWN), said, claude_on=True, edit_templates=raw)
    assert st.get("edit_templates") == OWN and st.get("claude_on") is True and said.count(UNCLEAN) == 1
    assert json.loads(open(st.path, encoding="utf-8").read())["edit_templates"] == OWN


def test_r3_6_an_empty_list_is_one(tmp_path, card, no_restart):
    said = []
    st = _import(tmp_path, card, lambda c: c.settings.set("edit_templates", OWN), said, edit_templates=[])
    assert not st.get("edit_templates") and UNCLEAN not in said


@pytest.mark.parametrize("raw", [[{"name": "a", "ops": "invalid"}], OWN], ids=["not taken", "taken"])
def test_r3_7_what_was_not_taken_is_said_before_the_restart(tmp_path, card, no_restart, monkeypatch, raw):
    """The line in the log is gone with the restart: a window says it, and the user restarts."""
    from fogscout import restart
    started, told = [], []
    monkeypatch.setattr(restart, "spawn_helper", lambda *a: started.append(1) or True)
    _import(tmp_path, card, lambda c: None, told=told, edit_templates=raw)
    if raw is OWN:
        assert started == [1] and told == []
    else:
        assert started == [] and told == [UNCLEAN + " Bitte das Programm jetzt neu starten."]


# ------------------------------------------------------------------ 21: the limit holds from the beginning
def _at(ip, seconds=0.0, fault=None, family=socket.AF_INET, more=(), port=443):
    """An address of the host: connecting to it takes ``seconds`` (None: all the time it is given) and ends in ``fault``."""
    return types.SimpleNamespace(family=family, where=(ip, port) + more, seconds=seconds, fault=fault)


class _Wire:
    """Name look-up, TCP, proxy and TLS out of memory with a clock that only they move: every step takes the time the test
    says and notes the time it was given. Below everything else, so nothing gets past it."""

    def __init__(self, monkeypatch):
        self.now, self.lookup, self.addresses, self.proxy = 0.0, 0.0, [], []       # proxy: [(seconds, bytes)]
        self.asked, self.tried, self.bound, self.closed, self.sent, self.tls = [], [], [], [], [], []
        wire, lines = self, {}

        def getaddrinfo(host, port, *a, **k):
            wire.asked.append(host)
            wire.now += wire.lookup
            if any(a.where[0] == host for a in wire.addresses):               # an address: as the real one, without a scope
                return [(a.family, socket.SOCK_STREAM, 6, "", (host, port, 0, 0)[:len(a.where)])
                        for a in wire.addresses if a.where[0] == host]
            return [(a.family, socket.SOCK_STREAM, 6, "", a.where) for a in wire.addresses]

        def connect(sock, where):
            wire.tried.append((where, sock.gettimeout()))
            lines[sock.fileno()] = where
            at = next(a for a in wire.addresses if a.where[0] == where[0])
            assert sock.family == at.family
            wire.now += sock.gettimeout() if at.seconds is None else at.seconds
            if at.fault is not None:
                raise at.fault("x")

        def close(sock, _real=socket.socket.close):
            if sock.fileno() in lines:
                wire.closed.append(lines.pop(sock.fileno()))
            _real(sock)

        def recv_into(sock, buffer, *a):
            seconds, data = wire.proxy.pop(0)
            if seconds >= sock.gettimeout():
                wire.now += sock.gettimeout()
                raise TimeoutError("timed out")
            wire.now += seconds
            buffer[:len(data)] = data
            return len(data)

        def send(sock, data, *a):
            wire.sent.append(bytes(data))
            return len(data)
        for name, call in (("connect", connect), ("close", close), ("recv_into", recv_into), ("send", send),
                           ("setsockopt", lambda *a: None), ("bind", lambda sock, where: wire.bound.append(where))):
            monkeypatch.setattr(socket.socket, name, call)
        monkeypatch.setattr(socket, "getaddrinfo", getaddrinfo)
        monkeypatch.setattr(net, "time", types.SimpleNamespace(monotonic=lambda: wire.now))

    def wrap_socket(self, sock, server_hostname=None):
        """This is the TLS context too."""
        self.tls.append((server_hostname, sock.gettimeout()))
        return sock

    def connection(self, host="example.invalid", port=443, **kwargs):
        """One that has 15 s for everything, 10 s of it for a single step."""
        return net.TimedConnection(host, port, timeout=10.0, spare=5.0, context=self, **kwargs)


@pytest.fixture
def wire(monkeypatch):
    return _Wire(monkeypatch)


def test_21_every_step_has_what_the_ones_before_it_left(wire):
    wire.lookup = 2.0
    wire.addresses = [_at("192.0.2.1", 4.0, ConnectionRefusedError), _at("192.0.2.2", 3.0)]
    conn = wire.connection()
    conn.connect()
    assert wire.asked == ["example.invalid"]                                  # an address is not looked up once more
    assert wire.tried == [(("192.0.2.1", 443), 10.0), (("192.0.2.2", 443), 9.0)]
    assert wire.tls == [("example.invalid", 6.0)] and wire.closed == [("192.0.2.1", 443)]
    assert conn.sock.ends == 15.0
    conn.close()


def test_21_all_addresses_of_a_host_share_the_limit(wire):
    """As ``socket.create_connection`` has it: every address may take the whole timeout."""
    wire.addresses = [_at(f"192.0.2.{n}", None, TimeoutError) for n in (1, 2, 3)]
    with pytest.raises(TimeoutError):
        wire.connection().connect()
    assert wire.tried == [(("192.0.2.1", 443), 10.0), (("192.0.2.2", 443), 5.0)] and wire.now == 15.0
    assert wire.closed == [("192.0.2.1", 443), ("192.0.2.2", 443)] and wire.tls == []


def test_21_nothing_begins_after_a_look_up_that_took_all_the_time(wire):
    wire.lookup, wire.addresses = 15.0, [_at("192.0.2.1")]
    with pytest.raises(TimeoutError):
        wire.connection().connect()
    assert wire.asked == ["example.invalid"] and wire.tried == [] and wire.tls == []


def test_21_the_last_address_says_why(wire):
    wire.addresses = [_at("192.0.2.1", 1.0, TimeoutError), _at("192.0.2.2", 1.0, ConnectionRefusedError)]
    with pytest.raises(ConnectionRefusedError):
        wire.connection().connect()
    assert len(wire.tried) == 2 and wire.closed == [("192.0.2.1", 443), ("192.0.2.2", 443)]


def test_21_after_a_proxy_tls_has_the_rest_and_the_name_of_the_target(wire):
    wire.lookup, wire.addresses = 1.0, [_at("192.0.2.8", 2.0, port=8080)]
    wire.proxy = [(4.0, b"HTTP/1.1 200 OK\r\n\r\n")]
    conn = wire.connection("proxy.invalid", 8080)
    conn.set_tunnel("example.invalid", 443)
    conn.connect()
    assert wire.asked == ["proxy.invalid"] and wire.tried == [(("192.0.2.8", 8080), 10.0)]
    assert len(wire.sent) == 1 and wire.sent[0].startswith(b"CONNECT example.invalid:443 ")
    assert wire.tls == [("example.invalid", 8.0)]
    conn.close()


@pytest.mark.parametrize("piece", [(99.0, b""), (1.0, b"X: 1\r\n")], ids=["silent", "trickling"])
def test_21_a_slow_proxy_ends_at_the_limit(wire, piece):
    """``piece``: a header every second – the socket's own timeout begins anew with each."""
    wire.addresses, wire.proxy = [_at("192.0.2.8", 6.0)], [(1.0, b"HTTP/1.1 200 OK\r\n")] + [piece] * 50
    conn = wire.connection("proxy.invalid", 443)
    conn.set_tunnel("example.invalid", 443)
    with pytest.raises(TimeoutError):
        conn.connect()
    assert wire.now == 15.0 and wire.tls == [] and len(wire.sent) == 1
    conn.close()


def test_13_the_whole_address_is_used_and_the_source_too(wire):
    """An IPv6 address of a proxy on this network counts only with its scope (the interface)."""
    wire.addresses = [_at("fe80::1", 1.0, family=socket.AF_INET6, more=(0, 7), port=8080)]
    conn = wire.connection("proxy.invalid", 8080, source_address=("fe80::9", 0))
    conn.connect()
    assert [t[0] for t in wire.tried] == [("fe80::1", 8080, 0, 7)] and wire.bound == [("fe80::9", 0)]
    conn.close()


def test_14_a_proxy_is_asked_for_nothing_once_the_key_is_gone(wire):
    """Codex 14: deleted while the line to the proxy is being made – before the first byte, not only before the question."""
    def wanted():
        raise askai.AskError("nokey")
    wire.addresses = [_at("192.0.2.8", 1.0)]
    conn = wire.connection("proxy.invalid", 443, wanted=wanted)
    conn.set_tunnel("example.invalid", 443)
    with pytest.raises(askai.AskError):
        conn.connect()
    assert len(wire.tried) == 1 and wire.sent == [] and wire.tls == []
    conn.close()


@pytest.mark.parametrize("proxy", [False, True], ids=["direct", "proxy"])
def test_r3_8_the_time_for_asking_whether_it_is_still_wanted_counts(wire, proxy):
    def wanted():
        wire.now = 16.0                                                       # it waited for a lock, say
    wire.addresses = [_at("192.0.2.8", 1.0)]
    conn = wire.connection("proxy.invalid", 443, wanted=wanted)
    if proxy:
        conn.set_tunnel("example.invalid", 443)
    with pytest.raises(TimeoutError):
        conn.connect()
        conn.sock.sendall(b"x")
    assert len(wire.tried) == 1 and wire.sent == []
    conn.close()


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
    assert askai.error_text(kind) == editorclaude._(editorclaude.ERROR_WORDS[kind])


assert CLAUDE and OPENAI and GEMINI                                         # the made-up keys of test_ai_review
