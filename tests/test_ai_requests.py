"""FSC-0036, FSC-0040: a question to an AI service up to the moment it goes out – what is asked before it, the line it goes
over, the answer's end and what it cost. No request leaves this PC: answers out of memory, made-up keys."""
import io
import json
import time
import types
import urllib.request
from unittest import mock

import pytest

from fogscout import app_settings, askai, config, highlights, imageedit, net
import test_ai_connection
import test_ai_review
import test_ai_round2
import test_askopenai
from test_ai_connection import OLDER, _Answers, _List, _at, _end, _http, _listed, _models, _two_at_once
from test_ai_review import APIS, KEYS, _answer, each_service
from test_ai_round2 import _import

api, card, no_restart = test_ai_review.api, test_askopenai.card, test_ai_round2.no_restart       # the fixtures
wire, waiting = test_ai_connection.wire, test_ai_connection.waiting


# ------------------------------------------------------------------ the login of a proxy
LOGIN = "bmFtZTp3b3Jk"                                                        # name:word


def _over(wire, monkeypatch, proxy, bypass=False):
    """A question over this proxy, which refuses it: the kind it ends in."""
    monkeypatch.setattr(urllib.request, "getproxies", lambda: {"https": proxy})
    monkeypatch.setattr(urllib.request, "proxy_bypass", lambda host: bypass)
    monkeypatch.setattr(askai, "OPENER", net.strict_opener())
    monkeypatch.setattr(net.ssl.SSLContext, "wrap_socket", mock.Mock(side_effect=OSError("no TLS here")))
    wire.addresses, wire.proxy = [_at("192.0.2.8", port=8080)], [(0.1, b"HTTP/1.1 407 x\r\n\r\n")]
    with pytest.raises(askai.AskError) as e:
        askai.send(KEYS["claude"], APIS["claude"].request_body("s", "q", askai.SCHEMA))
    return e.value.kind, str(e.value)


@pytest.mark.parametrize("scheme", ["https", "HTTPS"])
def test_a_login_for_a_proxy_with_tls_does_not_go_out_without(wire, monkeypatch, scheme):
    assert _over(wire, monkeypatch, scheme + "://name:word@proxy.invalid:8080") == ("net", "PlainProxyLogin")
    assert wire.asked == [] and wire.tried == [] and wire.sent == []


@pytest.mark.parametrize("proxy, login", [("http://name:word@proxy.invalid:8080", True), ("name:word@proxy.invalid:8080", True),
                                          ("https://proxy.invalid:8080", False), ("http://proxy.invalid:8080", False)])
def test_every_other_proxy_is_asked_as_before(wire, monkeypatch, proxy, login):
    assert _over(wire, monkeypatch, proxy)[0] == "net"
    assert wire.asked == ["proxy.invalid"] and len(wire.sent) == 1 and wire.sent[0].startswith(b"CONNECT api.anthropic.com:443 ")
    assert (LOGIN.encode() in wire.sent[0]) is login and str(KEYS["claude"]).encode() not in wire.sent[0]


def test_a_proxy_that_is_not_used_for_the_address_stops_nothing(wire, monkeypatch):
    _over(wire, monkeypatch, "https://name:word@proxy.invalid:8080", bypass=True)
    assert wire.asked == ["api.anthropic.com"] and len(wire.tried) == 1 and wire.sent == []


# ------------------------------------------------------------------ the question that fetches the list
@each_service
@pytest.mark.parametrize("answer", ["list", "refused", "no connection"])
@pytest.mark.parametrize("change, kind", [("key", "nokey"), ("pictures", "changed"), ("covered", "covered")])
def test_the_question_that_fetched_the_list_looks_at_itself_first(api, monkeypatch, name, answer, change, kind):
    """Over while the list was on its way: neither the list nor its error is used, and nothing is made ready."""
    api(name)
    said = {"list": _listed(name, OLDER[name]), "refused": askai.AskError("denied", "x", 403),
            "no connection": askai.AskError("net", "gaierror")}[answer]
    lists, allowed, made = _List(monkeypatch, name, said, _listed(name, OLDER[name])), [True], []
    lists.go.set()
    permit = askai.Permit(lambda: KEYS[name], lambda: allowed[0])
    fetch = lists.available

    def available(key):
        if change == "key":
            askai.forget(KEYS[name])
        elif change == "pictures":
            allowed[0] = False
        else:
            permit.covered = True
        return fetch(key)
    monkeypatch.setattr(APIS[name], "available", available)
    with pytest.raises(askai.AskError) as e:
        lists.choice.deliver(permit.key(), lambda model: made.append(model) or model, 5)
    assert e.value.kind == kind and made == [] and lists.sent == [] and lists.fetched == 1


@each_service
@pytest.mark.parametrize("answer, fetched", [("list", 1), ("refused", 2)])
def test_another_question_that_waits_goes_on_by_itself(api, waiting, monkeypatch, name, answer, fetched):
    """It takes the list, but not the error of a question that was over by then."""
    api(name)
    said = _listed(name, OLDER[name]) if answer == "list" else askai.AskError("denied", "x", 403)
    lists, allowed = _List(monkeypatch, name, said, _listed(name, OLDER[name])), [True]
    first = askai.Permit(lambda: KEYS[name], lambda: allowed[0]).key()
    ends = _two_at_once(lists, waiting, first, KEYS[name], lambda *_a: allowed.append(allowed.clear()))[1]
    assert ends == {1: "changed", 2: "answered"} and lists.fetched == fetched and lists.sent == [OLDER[name]]


# ------------------------------------------------------------------ the key while the pictures are made
def test_the_key_is_taken_from_the_permit_only_while_it_holds():
    now = {"key": KEYS["claude"], "pictures": True}
    permit = askai.Permit(lambda: now["key"], lambda: now["pictures"])
    permit.check()
    key = permit.need()
    assert key == KEYS["claude"] and key.permit is permit
    try:
        askai.forget(KEYS["claude"])
        for ask in (permit.check, permit.need):
            with pytest.raises(askai.AskError) as e:
                ask()
            assert e.value.kind == "nokey"
    finally:
        askai._deleted.clear()
    other = askai.Permit(lambda: now["key"], lambda: now["pictures"])
    now["pictures"] = False
    for ask in (other.check, other.need):
        with pytest.raises(askai.AskError) as e:
            ask()
        assert e.value.kind == "changed"


@each_service
def test_a_question_whose_pictures_are_outdated_sends_nothing(api, monkeypatch, name):
    """Its answer counts when it is here already."""
    api(name)
    model = APIS[name].MODELS[APIS[name].DEFAULT]
    web = _Answers(monkeypatch, (_models(name), None), (_http(200, json.dumps(_answer(name, model)).encode()), None))
    permit = askai.Permit(lambda: KEYS[name])
    assert askai.ask(permit.need(), "q", [("a", "A")]) == ("ok", ["a"])
    permit.covered = True
    assert permit.holds()                                                     # what the answer is asked with
    web.asked.clear()
    with pytest.raises(askai.AskError) as e:
        askai.ask(permit.key(), "q", [("a", "A")])
    assert e.value.kind == "covered" and web.asked == []


def test_what_counts_as_covered():
    a, b = [0.1, 0.1, 0.2, 0.2], [0.5, 0.5, 0.2, 0.2]
    more = imageedit.hides_more
    assert more([], "pixel", [a], "pixel") and more([a], "pixel", [a, b], "pixel") and more([a], "pixel", [b], "pixel")
    assert more([a], "pixel", [a], "black") and more([a], "pixel", [a + [1.0, 2.0]], "pixel")
    assert not more([a, b], "pixel", [a], "pixel") and not more([a], "pixel", [], "black") and not more([a], "blur", [a], "blur")


# ------------------------------------------------------------------ the end of an answer
CHUNKED = b"Transfer-Encoding: chunked\r\n"
ERROR = json.dumps({"error": {"message": "no such model"}}).encode()


def _chunks(status, body, end=b"0\r\n\r\n"):
    return _http(status, b"%x\r\n%s\r\n" % (len(body), body) + end, head=CHUNKED)


def _body(raw):
    return raw.split(b"\r\n\r\n", 1)[1]


@each_service
@pytest.mark.parametrize("end, whole", [(b"0\r\n\r\n", True), (b"0\r\nX-Sum: 1\r\n\r\n", True), (b"0\r\n", False), (b"0", False),
                                        (b"0\r\nX-Sum: 1\r\n", False)])
def test_a_list_in_chunks_is_one_only_with_its_last_line(api, monkeypatch, name, end, whole):
    api(name)
    web = _Answers(monkeypatch, (_chunks(200, _body(_models(name)), end), None), (_http(401, b"{}"), None))
    assert _end(name)[0] == ("auth" if whole else "bad") and web.asked == (["GET", "POST"] if whole else ["GET"])


@each_service
def test_after_a_list_without_its_last_line_the_next_question_asks_again(api, monkeypatch, name):
    api(name)
    web = _Answers(monkeypatch, (_chunks(200, _body(_models(name)), b"0\r\n"), None), (_models(name), None), (_http(401, b"{}"), None))
    assert _end(name)[0] == "bad" and _end(name)[0] == "auth" and web.asked == ["GET", "GET", "POST"]


@each_service
@pytest.mark.parametrize("end, kind", [(b"0\r\n\r\n", "dearer"), (b"0\r\n", "bad")])
def test_a_refusal_in_chunks_is_read_to_its_last_line(api, monkeypatch, name, end, kind):
    api(name)
    web = _Answers(monkeypatch, (_models(name), None), (_chunks(404, ERROR, end), None))
    assert _end(name)[0] == kind and (len(web.asked) == 2) is (kind == "bad")


@each_service
def test_an_answer_that_is_all_there_but_for_its_last_line_is_used_and_counted(api, monkeypatch, name):
    """It was paid for; one that is not all there cannot be read (JSON)."""
    api(name)
    model = APIS[name].MODELS[APIS[name].DEFAULT]
    before = askai.service(name).meter.requests
    _Answers(monkeypatch, (_models(name), None), (_chunks(200, json.dumps(_answer(name, model)).encode(), b"0\r\n"), None))
    assert _end(name) == ("answered", "") and askai.service(name).meter.requests == before + 1


REFUSED = [("gemini", 404, {"message": "x", "details": [{"fieldViolations": [{"field": "store"}]}]}, "store"),
           ("openai", 403, {"message": "Missing scopes: api.model.read"}, "models"),
           ("claude", 400, {"type": "billing_error", "message": "x"}, "quota")]


@pytest.mark.parametrize("name, code, err, kind", REFUSED, ids=[r[0] for r in REFUSED])
@pytest.mark.parametrize("pack", [_http, _chunks], ids=["length", "chunks"])
@pytest.mark.parametrize("broken", [False, True], ids=["closes", "does not close"])
def test_what_a_refusal_said_counts_however_the_line_closes(api, monkeypatch, name, code, err, kind, pack, broken):
    """http.client closes it by itself at the end of the answer."""
    closed = []

    class Line(io.BufferedReader):
        def close(self):
            super().close()
            closed.append(1)
            if broken:
                raise OSError("closing")
    api(name)
    _Answers(monkeypatch, (_models(name), None), (pack(code, json.dumps({"error": err}).encode()), None))
    connect = net.http.client.HTTPSConnection.connect

    def connected(conn):
        connect(conn)
        make = conn.sock.makefile
        conn.sock.makefile = lambda *a, **k: Line(make(*a, **k).detach())
    monkeypatch.setattr(net.http.client.HTTPSConnection, "connect", connected)
    assert _end(name)[0] == kind and closed


# ------------------------------------------------------------------ a small finding on its way back to the recording
def test_the_smallest_finding_on_a_narrow_crop_is_still_a_box():
    _said, ((_at_s, _kind, _why, box),) = highlights.check_parse(
        {"summary": "", "findings": [{"at": 1, "kind": "name", "why": "", "box": [0.5, 0.4, 0.005, 0.1]}]}, 8)
    crop = (1000 / 3440, 0.0, 34 / 3440, 1.0)                                 # one percent, as the export rounds it
    whole = highlights.uncrop(box, crop)
    fitted = highlights.unfit(whole, (0.0, 0.0, 1.0, 1.0))
    for found in (whole, fitted):
        assert found == pytest.approx([(1000 + 17) / 3440, 0.4, 0.005 * 34 / 3440, 0.1], rel=1e-4)
        assert imageedit.box_px(found, (3440, 1440)) == (1017, 576, 1018, 720)


# ------------------------------------------------------------------ FSC-0036: what the last answers cost
MONTH = time.strftime("%Y-%m")
SPENT = {"claude": {"input_tokens": 1_000_000}, "openai": {"input_tokens": 1_000_000}, "gemini": {"promptTokenCount": 1_000_000}}


@pytest.fixture
def no_costs():
    for name in askai.SERVICES:
        askai.service(name).meter.take(), askai.service(name).meter.take_unpriced()


def _answered(name):
    """An answer that no tick has seen yet: what it cost."""
    meter = askai.service(name).meter
    meter.add("some-model", {})
    return meter.add(APIS[name].MODELS[APIS[name].DEFAULT], SPENT[name])


def _on_disk(settings):
    with open(settings.path, encoding="utf-8") as f:
        return json.load(f)


@each_service
def test_the_costs_of_the_last_second_are_saved_when_the_program_ends(tmp_path, no_costs, name):
    from fogscout.app import App
    settings = config.Settings(str(tmp_path / "settings.json"))
    settings.set(name + "_spent", {MONTH: 1.0})
    cost = _answered(name)
    app = mock.MagicMock(settings=settings, _quitting=False, exit_watchdog=False, hud=None, _guides=(), _limit_guides=(),
                         _snap_guides=())
    App.quit(app)
    kept = _on_disk(settings)
    assert cost > 0 and kept[name + "_spent"] == {MONTH: pytest.approx(1.0 + cost)} and kept[name + "_unpriced"] == {MONTH: 1}
    assert app.root.quit.called


@each_service
def test_the_costs_of_the_last_second_survive_an_import(tmp_path, card, no_restart, no_costs, name):
    cost = []
    st = _import(tmp_path, card, lambda c: cost.append(_answered(name)), claude_on=True)
    kept = _on_disk(st)
    assert kept["claude_on"] is True and kept[name + "_spent"] == {MONTH: pytest.approx(cost[0])} and kept[name + "_unpriced"] == {MONTH: 1}


@each_service
def test_the_costs_of_the_last_second_survive_a_reset(tmp_path, card, no_restart, no_costs, name):
    c = card(claude_on=True)
    c.data_dir = c.root_dir = str(tmp_path)
    c._restart_blocked, c._quit_phase1, c._no_bar_defaults, c.quit = (lambda t: False), (lambda t: True), (lambda d: None), (lambda: None)
    tab = app_settings.SettingsTab
    c._settings_replaced = types.MethodType(tab._settings_replaced, c)
    c._reset_all_settings_go = types.MethodType(tab._reset_all_settings_go, c)
    cost = _answered(name)
    c._reset_all_settings_go()
    kept = _on_disk(c.settings)
    assert kept["claude_on"] is False and kept[name + "_spent"] == {MONTH: pytest.approx(cost)} and kept[name + "_unpriced"] == {MONTH: 1}


def test_costs_are_booked_once(tmp_path, no_costs):
    settings = config.Settings(str(tmp_path / "settings.json"))
    cost = _answered("claude")
    assert askai.book(settings.data) is True and askai.book(settings.data) is False
    assert settings.get("claude_spent") == {MONTH: pytest.approx(cost)}


@pytest.mark.parametrize("way", ["import", "reset"])
def test_the_costs_of_the_last_second_stay_when_the_new_settings_cannot_be_saved(tmp_path, card, no_costs, monkeypatch, way):
    c = card(claude_on=True)
    c.data_dir = c.root_dir = str(tmp_path)
    c._restart_blocked, c._quit_phase1, c._no_bar_defaults = (lambda t: False), (lambda t: True), (lambda d: None)
    c._inform, tab = (lambda *a: None), app_settings.SettingsTab
    c._settings_replaced = types.MethodType(tab._settings_replaced, c)
    monkeypatch.setattr(c.settings, "save", lambda: False)
    cost = _answered("claude")
    if way == "reset":
        c._reset_all_settings_go = None                                       # what the editors would come back to
        tab._reset_all_settings_go(c)
    else:
        tab._import_settings_go(c, "x.json", {"claude_on": False})
    assert c.settings.get("claude_on") is True and c.settings.get("claude_spent") == {MONTH: pytest.approx(cost)}
