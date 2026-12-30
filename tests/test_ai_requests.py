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
            permit.withdraw("covered")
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
    permit.withdraw("covered")
    assert permit.holds()                                                     # what the answer is asked with
    web.asked.clear()
    with pytest.raises(askai.AskError) as e:
        askai.ask(permit.key(), "q", [("a", "A")])
    assert e.value.kind == "covered" and web.asked == []


A, B = [0.1, 0.1, 0.2, 0.2], [0.5, 0.5, 0.2, 0.2]


@pytest.mark.parametrize("before, now, changed", [
    (([], "pixel"), ([A], "pixel"), True), (([A], "pixel"), ([A, B], "pixel"), True), (([A], "pixel"), ([B], "pixel"), True),
    (([A, B], "pixel"), ([A], "pixel"), True), (([A], "pixel"), ([], "pixel"), True), (([A], "pixel"), ([A], "black"), True),
    (([A], "pixel"), ([A + [1.0, 2.0]], "pixel"), True), (([A], "pixel", 0, False), ([A], "pixel", 0, True), True),
    (([], "pixel", 0, False), ([A], "pixel", 0, True), True), (([A], "blur"), ([tuple(A)], "blur"), False),
    (([], "pixel"), ([], "black"), False), (([], "pixel", 0, False), ([], "pixel", 1, True), False)])
def test_what_counts_as_another_place_hidden(before, now, changed):
    assert imageedit.censor_changed(imageedit.censored(*before), imageedit.censored(*now)) is changed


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


def test_a_box_of_the_smallest_size_is_one_wherever_it_lies():
    for x in (n / 1000 for n in range(0, 996, 5)):
        assert highlights._box([x, 0.2, 0.005, 0.1]) == [x, 0.2, 0.005, 0.1], x
        assert highlights._box([0.2, x, 0.1, 0.005]) == [0.2, x, 0.1, 0.005], x


def test_a_smaller_one_or_none_at_all_is_not():
    assert highlights._box([0.01, 0.2, 0.0049, 0.1]) is None and highlights._box([0.01, 0.2, 0.1, 0.00499]) is None
    assert highlights.unfit([0.1, 0.2, 0.1, 0.1], (0.2, 0.0, 0.6, 1.0)) is None               # it only touches the picture
    assert highlights._box([0.3, 0.2, 0.0, 0.1], 0.0, 9) is None and highlights._box([1.2, 0.2, 0.1, 0.1], 0.0, 9) is None


# ------------------------------------------------------------------ what the diagnosis and the log say of an event
TYPED = "Warum verliere ich gegen Xyz"


def _found(*_a):
    pass


@pytest.mark.parametrize("ev, name", [
    (("ui", "palette_ask", (TYPED, None)), "ui palette_ask"), (("ui", "palette_ask_stats", (TYPED, None)), "ui palette_ask_stats"),
    (("ui", "palette_ask", TYPED), "ui palette_ask"), (("ui", "palette_pick", (TYPED, False)), "ui palette_pick"),
    (("ui", "map_note", (TYPED, TYPED)), "ui map_note"), (("ui", "search", TYPED), "ui search"), (("ui", "file", TYPED), "ui file"),
    (("ui", "answer", (True, (TYPED, TYPED))), "ui answer"), (("ui", "act_latest", (TYPED, "place")), "ui act_latest"),
    (("ui", "act", ("st.more.cl_key", TYPED)), "ui act st.more.cl_key"), (("ui", "page", "stats"), "ui page stats"),
    (("spotify", "token", TYPED), "spotify token"), (("youtube", "token", TYPED), "youtube token"),
    (("spotify", "status", (TYPED, True)), "spotify status"), (("youtube", "status", (TYPED, False)), "youtube status"),
    (("claude", "answer", {"question": TYPED}), "claude answer"), (("obs", "warn", {"text": TYPED}), "obs warn"),
    (("call", _found, (TYPED, 1)), "call _found"), (("status_log", TYPED), "status_log"), (("upd_ready", TYPED, TYPED), "upd_ready"),
    (("srv_job", TYPED, TYPED), "srv_job"), (("hotkey", "toggle"), "hotkey toggle"), (("ui",), "ui"), ((), "")])
def test_an_event_is_named_by_the_programs_own_words_only(ev, name):
    from fogscout.app import _event_name
    assert _event_name(ev) == name


def test_a_slow_question_is_not_in_the_diagnosis():
    import queue
    from fogscout import diagnose
    from fogscout.app import App
    from fogscout.mainloop import MainLoop
    root = types.SimpleNamespace(slow=[], worst=[])
    root.note = types.MethodType(MainLoop.note, root)
    app = types.SimpleNamespace(events=queue.Queue(), root=root, _quitting=False, _qt_refresh=lambda: None,
                                _dispatch=lambda ev: time.sleep(0.05))
    app.events.put(("ui", "palette_ask", (TYPED, None)))
    App._drain_events_now(app)
    said = "\n".join(diagnose.lag_lines(root.slow, root.worst))
    assert said.count("Ereignis ui palette_ask") == 2 and "Warum" not in said


# ------------------------------------------------------------------ the end of the program
@pytest.mark.parametrize("way", ["stop", "end"])
def test_a_question_that_waits_does_not_outlive_the_program(monkeypatch, way):
    sent, posted = [], []
    monkeypatch.setattr(askai, "request", lambda key, *_a, **_k: sent.append(1))
    permit = askai.Permit(lambda: KEYS["claude"])
    asker = askai.Asker(lambda kind, **kw: posted.append(kind))
    asker.ask(permit.key(), "q", [("a", "A")])
    if way == "end":
        askai.end_questions()
        assert permit.withdrawn == "closed" and asker._jobs.empty()
    asker.stop()
    asker.start()
    asker.join(20)
    assert not asker.is_alive() and sent == [] and posted == (["error"] if way == "end" else [])      # said so (FSC-0069)


def test_the_end_of_the_program_ends_its_questions_first(tmp_path):
    """Also while the editors are still being secured; when that is broken off the next question goes out as ever."""
    from fogscout.app import App
    permit, seen = askai.Permit(lambda: KEYS["claude"]), []
    app = mock.MagicMock(settings=config.Settings(str(tmp_path / "settings.json")), _quitting=False)
    app._quit_phase1 = lambda _then: bool(seen.append(permit.withdrawn))
    App.quit(app)
    with pytest.raises(askai.AskError) as e:
        permit.need()
    assert e.value.kind == "closed" and seen == ["closed"] and app._quitting is False
    assert askai.Permit(lambda: KEYS["claude"]).need() == KEYS["claude"]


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


@each_service
def test_a_reset_keeps_what_was_booked_before(tmp_path, card, no_restart, no_costs, name):
    """With what no tick has seen yet, and nothing twice."""
    before = {f"{x}_{what}": {"2026-11": n + 1.5, MONTH: n + 2.5} if what == "spent" else {MONTH: n + 3}
              for n, x in enumerate(askai.SERVICES) for what in ("spent", "unpriced")}
    c = card(claude_on=True, **json.loads(json.dumps(before)))
    c.data_dir = c.root_dir = str(tmp_path)
    c._restart_blocked, c._quit_phase1, c._no_bar_defaults, c.quit = (lambda t: False), (lambda t: True), (lambda d: None), (lambda: None)
    tab = app_settings.SettingsTab
    c._settings_replaced = types.MethodType(tab._settings_replaced, c)
    c._reset_all_settings_go = types.MethodType(tab._reset_all_settings_go, c)
    before[name + "_spent"][MONTH] += _answered(name)
    before[name + "_unpriced"][MONTH] += 1
    c._reset_all_settings_go()
    kept = _on_disk(c.settings)
    assert kept["claude_on"] is False and askai.book(c.settings.data) is False
    assert {k: kept[k] for k in before} == {k: pytest.approx(v) for k, v in before.items()}


@pytest.mark.parametrize("odd", ["3.5", [1], None, 7])
def test_a_reset_takes_no_total_that_is_none(odd):
    names = [f"{x}_{what}" for x in askai.SERVICES for what in ("spent", "unpriced")]
    data = config.reset_data(dict.fromkeys(names, odd))
    assert all(data[k] == {} for k in names)


def test_the_totals_are_no_part_of_a_file(tmp_path):
    names = [f"{x}_{what}" for x in askai.SERVICES for what in ("spent", "unpriced")]
    path = str(tmp_path / "s.json")
    config.export_settings(dict(config.DEFAULTS, **{k: {MONTH: 9.0} for k in names}), path)
    with open(path, encoding="utf-8") as f:
        said = json.load(f)
    assert not set(names) & set(said)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(dict(said, **{k: {MONTH: 9.0} for k in names}), f)
    data = config.read_backup(path, dict(config.DEFAULTS, **{k: {MONTH: 1.0} for k in names}))
    assert all(data[k] == {MONTH: 1.0} for k in names)


# ------------------------------------------------------------------ which answer lets another model be asked
@each_service
@pytest.mark.parametrize("err", [{}, {"code": "model_not_found"}])
@pytest.mark.parametrize("code, answered, kind, others", [
    (403, False, "denied", False), (403, True, "denied", False), (400, False, "", True), (400, True, "request", False),
    (404, False, "", True), (404, True, "", True)])
def test_only_a_refused_model_lets_another_be_asked(api, monkeypatch, name, err, code, answered, kind, others):
    """docs/regeln/claude.md: "abgelehnt (404, oder 400 bei einem Modell, das noch nie geantwortet hat)" – a right that is
    missing is none of the model."""
    pair = APIS[name].MODELS[APIS[name].DEFAULT], OLDER[name]                                # two of one line
    monkeypatch.setitem(APIS[name].PRICES, pair[1], APIS[name].price(pair[0]))
    first, second = pair[::-1] if name == "gemini" else pair                                 # a name with a number goes first
    a = api(name, models=[first, second])
    if answered:
        test_ai_review._ask(name)
        assert a.asked == [first]
        a.asked.clear()
    a.fails[first] = (code, err)
    if kind:
        assert test_ai_review._kind(name) == kind
    else:
        test_ai_review._ask(name)
    assert a.asked == ([first, second] if others else [first])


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
