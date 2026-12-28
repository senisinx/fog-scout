"""FSC-0022, second round (TRIAGE-002): keys, sending, the import, the statistics, templates and broken numbers – the parts
without a window. The number in a test's name is the finding's. No network, made-up keys and rounds only."""
import http.client
import io
import json
import random
import time
import types
from fractions import Fraction

import pytest

from fogscout import app_settings, askai, askclaude, config, editcommands, history, net, official, statsclaude
import test_ai_review
import test_askopenai
from test_ai_review import APIS, CATALOGUE, _answer, each_service

api, card = test_ai_review.api, test_askopenai.card                # the fixtures

LETTERS = "aB3dE5gH7jK9mN1pQ2rS4tU6vW8xY0zC"
CLAUDE = "sk-" + "ant-api03-" + (LETTERS * 3)[:93] + "AA"
PROJECT = "sk-" + "proj-" + (LETTERS * 5)[:150]
OLD = "sk-" + (LETTERS * 2)[:48]                                     # OpenAI's older form: letters and digits only
AIZA = "AIza" + (LETTERS * 2)[:35]
AQ = "AQ." + (LETTERS * 2)[:50]
FORMS = {"claude": [CLAUDE], "openai": [PROJECT, OLD], "gemini": [AIZA, AQ]}
ALL = [k for keys in FORMS.values() for k in keys]


def _valid(name, text):
    return askai.valid_key(askai.Key(name, text))


# ------------------------------------------------------------------ 1, 29: the whole field is one key of this service
@each_service
def test_01_no_two_keys_in_a_row_are_one(name):
    taken = [(a[:9], b[:9]) for a in ALL for b in ALL if _valid(name, a + b)]
    assert taken == []


@each_service
def test_01_a_text_that_is_no_known_form_is_no_key(name):
    for text in ("x" * 60, (LETTERS * 2)[:60], "G" * 39, "AIza" + "y" * 34, "AIza" + "y" * 36, "AIza" + "y" * 35 + "."):
        assert not _valid(name, text), text


@each_service
def test_01_every_form_belongs_to_its_service(name):
    for owner, keys in FORMS.items():
        assert [_valid(name, k) for k in keys] == [owner == name] * len(keys)


@each_service
@pytest.mark.parametrize("wrong", ["assignment", "two keys"])
def test_01_what_is_no_key_is_not_stored_and_the_old_one_stays(card, name, wrong):
    c = card(ai_service=name, claude_on=True, **({f"{name}_told": True} if name != "claude" else {}))
    own = FORMS[name][0]
    c.cl_key_var.set(own)
    stored = c.settings.get(name + "_key")
    c.cl_key_var.set("API_KEY=" + own if wrong == "assignment" else own + own)
    assert c.settings.get(name + "_key") == stored and c._claude_key() == own
    askai._only_kept(askai.Key(name, own))                          # … and it was not taken for deleted
    assert "sieht nicht wie ein API-Key aus" in c.cl_status_var.get()


@pytest.mark.parametrize("name, key", [
    ("claude", CLAUDE[:40] + "_sk-" + CLAUDE[44:]), ("claude", CLAUDE[:-12] + "-sk-" + CLAUDE[-8:]),
    ("openai", PROJECT[:30] + "_sk-" + PROJECT[34:80] + "-" + PROJECT[81:]), ("openai", PROJECT[:-9] + "-sk-" + PROJECT[-5:]),
    ("gemini", AIZA[:20] + "_sk-" + AIZA[24:]), ("gemini", AQ[:20] + "-sk-" + AQ[24:])])
def test_29_a_beginning_by_chance_inside_a_key_is_no_second_one(name, key):
    if name == "claude" and "_sk-" in key:
        key = key[:70] + "_" + key[71:]                             # what follows is no older OpenAI key either
    assert _valid(name, key)


# ------------------------------------------------------------------ 2: asked before every write
class _Line:
    """Instead of the socket below TLS: ``sendall`` as ssl.SSLSocket has it (piece by piece through ``send``)."""

    def __init__(self, *a, **k):
        self.sent, self.limit = [], None

    def send(self, data, flags=0):
        self.sent.append(bytes(data))
        return len(data)

    def sendall(self, data, flags=0):
        with memoryview(data) as view:
            done = 0
            while done < len(view):
                done += self.send(view[done:])

    def settimeout(self, value):
        self.limit = value

    def gettimeout(self):
        return self.limit

    def makefile(self, *a, **k):
        return io.BytesIO(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\n{}")

    def close(self):
        pass


@pytest.fixture
def line(monkeypatch):
    lines = []

    class Socket(net._Timed, _Line):
        pass

    def connect(self):
        self.sock = Socket()
        lines.append(self.sock)
    monkeypatch.setattr(http.client.HTTPSConnection, "connect", connect)
    monkeypatch.setattr(askai, "OPENER", net.strict_opener())
    yield lines
    askai._deleted.clear()


def test_02_a_key_deleted_between_the_check_and_the_first_byte_is_not_sent(line, monkeypatch):
    key, real = askai.Key("claude", CLAUDE), net.TimedConnection.connect

    def connect(self):
        real(self)                                                  # the line is open and was asked for – and now …
        askai.forget(key)
    monkeypatch.setattr(net.TimedConnection, "connect", connect)
    with pytest.raises(askai.AskError) as e:
        askai.send(key, {"model": "claude-opus-5-6"})
    assert [s.sent for s in line] == [[]] and e.value.kind == "nokey"


@pytest.mark.parametrize("after", [1, 2])
def test_02_a_key_deleted_while_the_picture_goes_up_stops_it(line, monkeypatch, after):
    """``after`` = so many writes: 1 = the headers are out, 2 = a piece of the body as well."""
    key, real = askai.Key("claude", CLAUDE), _Line.send

    def send(self, data, flags=0):
        n = real(self, data, flags)
        if len(self.sent) == after:
            askai.forget(key)
        return n
    monkeypatch.setattr(_Line, "send", send)
    with pytest.raises(askai.AskError) as e:
        askai.send(key, {"model": "claude-opus-5-6", "picture": "x" * 1_000_000})
    assert len(line[0].sent) == after and e.value.kind == "nokey"
    assert sum(map(len, line[0].sent)) < 500_000


# ------------------------------------------------------------------ 3: once over, over for good
def test_03_a_permit_that_was_over_once_stays_over():
    now = {"key": askai.Key("claude", CLAUDE), "pictures": True}
    for change in ({"key": askai.Key("openai", PROJECT)}, {"key": ""}, {"pictures": False}):
        p = askai.Permit(lambda: now["key"], lambda: now["pictures"])
        key, before = p.key(), dict(now)
        assert p.holds()
        now.update(change)
        assert not p.holds()
        now.update(before)
        assert not p.holds() and p.key() == ""
        with pytest.raises(askai.AskError) as e:
            askai._only_kept(key)
        assert e.value.kind == "changed"


def test_03_a_permit_is_over_after_the_settings_were_replaced(monkeypatch):
    p = askai.Permit(lambda: askai.Key("claude", CLAUDE))
    monkeypatch.setattr(askai, "_blocked", True)
    assert not p.holds()


class _Asker:
    def __init__(self):
        self.keys = []

    def ask(self, key, *_a):
        self.keys.append(key)
    ask_stats = ask


@pytest.fixture
def palette(card):
    def make(**values):
        c = card(**dict({"claude_on": True, "claude_stats": True, "openai_told": True}, **values))
        c.cl_key_var.set(CLAUDE)
        c.asker, c.errors = _Asker(), []
        c._qt_refresh = lambda **_k: None
        c.qt = types.SimpleNamespace(palette=types.SimpleNamespace(show_error=c.errors.append))
        return c
    return make


@pytest.mark.parametrize("what", ["service", "key", "box"])
def test_03_there_and_back_ends_a_question_although_nobody_asked_meanwhile(palette, what):
    c = palette()
    c._stats_send("wo", {})
    (key,) = c.asker.keys
    if what == "service":
        c.pick("ChatGPT (OpenAI)")
        c.pick("Claude (Anthropic)")
    elif what == "key":
        c.cl_key_var.set(CLAUDE[:-1] + "B")
        c.cl_key_var.set(CLAUDE)
    else:
        for on in (False, True):
            c.cl_stats_var.set(on)
            c._claude_setting()
    assert c._claude_key() == CLAUDE and c._claude_stats_ready()     # everything is as it was
    with pytest.raises(askai.AskError) as e:
        askai._only_kept(key)
    assert e.value.kind == "changed"


def test_03_another_box_ends_no_question(palette):
    c = palette()
    c._stats_send("wo", {})
    c.cl_image_var.set(True)
    c._claude_setting()
    assert c.asker.keys[0].permit.holds()


@pytest.mark.parametrize("which", ["question", "statistics"])
def test_03_nothing_goes_out_with_the_bare_key(palette, monkeypatch, which):
    """The permit could not be had (the box went off in between): no question instead of one without a permit."""
    c = palette(claude_stats=which != "statistics")
    if which == "statistics":
        c._stats_send("wo", {})
    else:
        c._palette_by_id = {}
        monkeypatch.setattr("fogscout.app_palette.claude_catalogue",
                            lambda *_a: c.settings.data.update(claude_on=False) or ([("a", "A")], {}))
        c._palette_ask("wo")
    assert c.asker.keys == [] and len(c.errors) == 1


@pytest.mark.parametrize("meanwhile", ["key", "service"])
def test_03_the_check_of_a_key_has_a_permit_too(card, monkeypatch, meanwhile):
    """The key goes and comes back while the first model is being asked: no second one with the old check."""
    c, asked = card(openai_told=True), []
    c.cl_key_var.set(CLAUDE)
    c.events = types.SimpleNamespace(put=lambda e: None)
    monkeypatch.setattr("fogscout.app_palette.threading.Thread",
                        lambda target, **_k: types.SimpleNamespace(start=target))
    monkeypatch.setattr(askclaude, "available", lambda key: [{"id": m, "line": "opus", "active": True}
                                                             for m in ("claude-opus-5-6", "claude-opus-5-5")])

    def send(key, payload, timeout=0):
        askai._only_kept(key)
        asked.append(payload["model"])
        if meanwhile == "key":
            c._claude_store("")
            c.cl_key_var.set("")
            c.cl_key_var.set(CLAUDE)
        else:
            c.pick("ChatGPT (OpenAI)")
            c.pick("Claude (Anthropic)")
        raise askai.AskError("gone", "HTTP 404", 404)
    monkeypatch.setattr(askai, "send", send)
    c._claude_test()
    assert asked == ["claude-opus-5-6"]


# ------------------------------------------------------------------ 5, 9: the import
def _import(tmp_path, card, meanwhile, said=None, told=None, **values):
    """The real way: read, confirmed, put off by an editor that still saves, ``meanwhile``, then carried out.
    ``said``: takes the lines of the log; ``told``: the texts of the windows."""
    c = card()
    c.cl_key_var.set(CLAUDE)
    backup = tmp_path / "backup.json"
    other = config.Settings(str(tmp_path / "other.json"))
    other.data.update(values)
    config.export_settings(other.data, str(backup))
    waiting = []

    class App:
        settings, data_dir, root_dir = c.settings, str(tmp_path), str(tmp_path)
        _import_settings_go = app_settings.SettingsTab._import_settings_go
        _settings_replaced = app_settings.SettingsTab._settings_replaced
        _restart_blocked = _inform = _log = quit = lambda self, *a, **k: None
        _ask = lambda self, *a, **k: True                            # noqa: E731

        def _quit_phase1(self, then):
            if waiting:
                return True
            waiting.append(then)
            return False
    if said is not None:
        App._log = lambda self, text, *a: said.append(text)
    if told is not None:
        App._inform = lambda self, title, text: told.append(text)
    app_settings.SettingsTab._import_settings(App(), str(backup))
    meanwhile(c)
    waiting[0]()
    return c.settings


@pytest.fixture
def no_restart(monkeypatch):
    from fogscout import restart
    monkeypatch.setattr(restart, "spawn_helper", lambda *a: True)
    monkeypatch.setattr(askai, "_blocked", False)


def test_05_an_import_that_had_to_wait_does_not_bring_a_deleted_key_back(tmp_path, card, no_restart):
    def delete(c):
        assert c.settings.get("claude_key")
        c._claude_store("")
        c.settings.set("claude_spent", {"2026-12": 1.0})             # this PC's own as well
    st = _import(tmp_path, card, delete, claude_on=True)
    assert st.get("claude_key") == "" and st.get("claude_spent") == {"2026-12": 1.0} and st.get("claude_on") is True
    assert not json.loads(open(st.path, encoding="utf-8").read())["claude_key"]


@each_service
def test_09_an_import_picks_no_model_without_a_known_price(tmp_path, card, no_restart, name):
    line, new = {"claude": ("haiku", "claude-haiku-9"), "openai": ("luna", "gpt-9-luna"),
                 "gemini": ("flash-lite", "gemini-9-flash-lite")}[name]
    st = _import(tmp_path, card, lambda c: None, **{name + "_model": new})
    assert st.get(name + "_model") == line


@each_service
def test_09_the_users_own_pick_survives_a_start(tmp_path, name):
    """Not what the finding is about – what its correction must leave alone."""
    new = {"claude": "claude-haiku-9", "openai": "gpt-9-luna", "gemini": "gemini-9-flash-lite"}[name]
    st = config.Settings(str(tmp_path / "s.json"))
    st.set(name + "_model", new)
    assert st.save() and config.Settings(st.path).get(name + "_model") == new


# ------------------------------------------------------------------ 10: a pick that is not there any more
def _listed(name, *models):
    s = askai.service(name)
    s.choice = askai.Models(s)
    s.choice._key, s.choice._listed = ("x",), [{"id": m, "line": s.api.line_of(m), "active": True} for m in models]
    return s


def test_10_a_pick_that_cannot_be_found_leaves_the_model_as_it_is(card):
    c = card(claude_model="haiku")
    c.cl_model_var.set("Haiku 9.1 – Preis unbekannt")               # the list it came from is gone
    c._claude_setting()
    assert c.settings.get("claude_model") == "haiku" and askai.service("claude").line == "haiku"
    assert c.cl_model_var.get().startswith("Haiku") and "9.1" not in c.cl_model_var.get()


def test_10_the_choice_is_new_as_soon_as_the_key_is(card):
    c = card(claude_model="haiku")
    c.cl_key_var.set(CLAUDE)
    s = _listed("claude", "claude-haiku-9-1", "claude-haiku-5-5")
    s.choice._key = askai._print(askai.Key("claude", CLAUDE))
    c._ai_models_show()
    c._ai_newer_show()
    assert any("9.1" in t for t in c.cl_model_box.cget("values")) and "9.1" in c.cl_newer_var.get()
    c.cl_key_var.set(CLAUDE[:-1] + "B")
    assert not any("9.1" in t for t in c.cl_model_box.cget("values")) and c.cl_newer_var.get() == ""


def test_10_two_models_of_the_same_name_can_be_told_apart(card):
    c = card(ai_service="openai", openai_told=True, openai_model="gpt-7-sol")
    s = askai.service("openai")
    s.choice = types.SimpleNamespace(newer=lambda: "gpt-7-sol-2026-12-01", used={})
    c._ai_models_show()
    shown = [t for t in c.cl_model_box.cget("values") if "GPT-7 Sol" in t]
    assert len(shown) == len(set(shown)) == 2
    (dated,) = [t for t in shown if "2026-12-01" in t] or [shown[1]]
    c.cl_model_var.set(dated)
    c._claude_setting()
    assert c.settings.get("openai_model") == "gpt-7-sol-2026-12-01"


# ------------------------------------------------------------------ 13: no question after a refused list
@each_service
@pytest.mark.parametrize("fault", [(404, {}), (400, {}), (302, {}), (418, {}), "no JSON", "too large"])
def test_13_a_list_that_failed_for_another_reason_sends_no_question(api, monkeypatch, name, fault):
    a, kind = api(name, models=fault if isinstance(fault, tuple) else []), ""
    if isinstance(fault, str):
        real, text = a.open, b"<html>" if fault == "no JSON" else b" " * (askai.MAX_BODY + 9)
        monkeypatch.setattr(a, "open", lambda req, timeout=None: io.BytesIO(text) if req.get_method() == "GET"
                            else real(req, timeout))
    try:
        askai.ask(test_ai_review.KEYS[name], "question", CATALOGUE)
    except askai.AskError as e:
        kind = e.kind
    assert a.asked == [] and kind
    assert askai.error_text(kind) != askai.error_text("net")         # it says what happened


# ------------------------------------------------------------------ 18: no stored template stops the start
HUGE = 10 ** 400


@pytest.mark.parametrize("op", [{"op": "fade", "in": HUGE}, {"op": "fade", "out": -HUGE}, {"op": "hold", "at": ["s", HUGE], "seconds": HUGE},
                                {"op": "speed", "from": ["s", 1], "to": ["e", 1], "factor": HUGE}])
def test_18_a_number_too_large_is_no_number(op):
    good = {"name": "Gut", "ops": [{"op": "fade", "in": 1.0}]}
    out = editcommands.templates([{"name": "Alt", "ops": [op, {"op": "mode", "value": "shorts"}]}, good])
    assert out[-1] == good and str(HUGE) not in json.dumps(out)
    assert editcommands.templates(out) == out


def test_18_the_start_goes_on_when_the_templates_cannot_be_cleaned(tmp_path, monkeypatch):
    from fogscout.app import App

    class Further(Exception):
        pass

    def further(self):
        raise Further

    def broken(_value):
        raise RuntimeError("a template nobody thought of")
    (tmp_path / "settings.json").write_text(json.dumps({"edit_templates": [{"name": "x", "ops": [{"op": "fade", "in": 1}]}]}),
                                            encoding="utf-8")
    monkeypatch.setattr(editcommands, "templates", broken)
    monkeypatch.setattr(App, "_ai_names", further)                   # what comes right after it
    with pytest.raises(Further):
        App(str(tmp_path))


# ------------------------------------------------------------------ 25: broken names and numbers
@each_service
@pytest.mark.parametrize("model", [["x"], {"a": 1}, 5, None, "x" * 5000])
def test_25_a_model_that_is_no_name_costs_no_answer(api, monkeypatch, name, model):
    api(name)
    field = "modelVersion" if name == "gemini" else "model"
    monkeypatch.setattr(askai, "OPENER", types.SimpleNamespace(open=lambda req, timeout=None: io.BytesIO(
        b'{"data": [], "models": []}' if req.get_method() == "GET"
        else json.dumps(dict(_answer(name, "x"), **{field: model})).encode())))
    m = askai.service(name).meter
    assert askai.ask(test_ai_review.KEYS[name], "question", CATALOGUE) == ("ok", ["a"])
    assert m.requests == 1 and len(m.model) < 100
    # no name: counted as the one that was asked; a text is another model, without a known price (FSC-0028, 11)
    assert (m.usd > 0, m.unpriced) == ((False, 1) if isinstance(model, str) else (True, 0))


@each_service
def test_25_a_huge_count_of_tokens_costs_no_answer(name):
    usage = {"claude": {"input_tokens": HUGE, "cache_read_input_tokens": HUGE}, "gemini": {"promptTokenCount": HUGE},
             "openai": {"input_tokens": HUGE, "input_tokens_details": {"cached_tokens": HUGE}}}[name]
    a = APIS[name]
    assert a.cost_usd(a.MODELS[a.DEFAULT], usage) == 0 and a.cached_tokens(usage) == 0


BROKEN = [[1], {"a": 1}, float("nan"), float("inf"), HUGE, -5, "x", True]


@each_service
@pytest.mark.parametrize("value", BROKEN, ids=lambda v: str(v)[:8])
def test_25_a_broken_counter_stops_neither_the_card_nor_the_next_cost(card, name, value):
    month = time.strftime("%Y-%m")
    c = card(ai_service=name, **{name + "_spent": {month: value}, name + "_unpriced": {month: value}})
    text = c.cl_cost_var.get()
    assert "diesen Monat 0" in text.replace("$ ", "").replace("$", "") and "Ohne" not in text
    askai.service(name).meter.add(APIS[name].MODELS[APIS[name].DEFAULT],
                                  {"input_tokens": 1_000_000, "promptTokenCount": 1_000_000})
    askai.service(name).meter.add("unknown", {})
    c._claude_cost_tick()
    assert 0 < c.settings.get(name + "_spent")[month] < 100 and c.settings.get(name + "_unpriced")[month] == 1


# ------------------------------------------------------------------ 6, 20: the statistics
NOON = time.mktime((2026, 11, 3, 12, 0, 0, 0, 0, -1))
PERKS = ("Hex: Ruin", "Grim Embrace", "Lethal Pursuer", "Example Perk")            # the last one is unknown to the program
OWN = {"killer": PERKS, "survivor": ("Dead Hard", "Sprint Burst", "Self-Care", "Example Perk")}
MIN = statsclaude.MIN_GROUP


def _round(i, role="killer", seconds=600, region="eu-central-1", map_="Coal Tower", killer="The Nurse", day=0):
    return history.Round(t=NOON + i + day * 86400, seconds=seconds, map_id=map_.lower(), map=map_, region=region, role=role,
                         killer=killer if role == "killer" else "", wait=60.0, ping=40.0)


def _match(r, kills=0, bp=0, perks=(), escaped=False):
    if r.role == "killer":
        opp = [official.Player("survivor", "Meg Thomas", "Sacrificed" if i < kills else "Escaped") for i in range(4)]
    else:
        opp = [official.Player("killer", "The Trapper")]
    return official.Match(t=r.t, map=r.map, role=r.role, character="The Nurse" if r.role == "killer" else "Meg Thomas", bp=bp,
                          status="Escaped" if escaped else "Sacrificed", opp=opp, perks=[[i, p] for i, p in enumerate(perks)])


def _sum(group, value, count="n"):
    return group[count] * group[value]


def test_06_a_value_a_group_does_not_show_cannot_be_worked_out_from_the_total():
    """Case A: 3 × 2.00 − 2 × 1.50 = 3 kills of one round, and its bloodpoints."""
    rounds = [_round(0), _round(1), _round(2, region="us-east-1"), _round(3, region="us-east-1")]
    off = {id(r): _match(r, k, bp) for r, k, bp in zip(rounds, (1, 2, 3), (20000, 30000, 61000))}
    data = statsclaude.summary(rounds, off)
    regions = data.get("by_region", {})
    a, b = regions.get("eu-central-1", {}), regions.get("us-east-1", {})
    assert "n_official" not in b and "kills" not in b
    for value in ("kills", "bp"):
        assert not (value in data["all"] and value in a), (value, _sum(data["all"], value, "n_official") - _sum(a, value, "n_official"))
    assert data["rounds"] == data["all"]["n"] == 4


def test_06_two_groups_of_perks_together_leave_no_single_round():
    """Case B: 5 × 2.2 − 2 × 0 − 2 × 4 = 3 kills of the fifth round."""
    rounds = [_round(i) for i in range(5)]
    perks = (PERKS[:1],) * 2 + (PERKS[1:2],) * 2 + ((),)
    off = {id(r): _match(r, k, 30000, p) for r, k, p in zip(rounds, (0, 0, 4, 4, 3), perks)}
    data = statsclaude.summary(rounds, off)
    shown = data.get("killer_by_own_perk", {})
    assert not (PERKS[0] in shown and PERKS[1] in shown), 5 * data["all"]["kills"] - sum(_sum(g, "kills") for g in shown.values())
    assert statsclaude.week(rounds, off, NOON + 60)["this_week"] == data


def _sets(rounds, off, data):
    """{value: [(who, rounds behind it)]} of everything that is sent – worked out here from the rounds alone."""
    def perks(r):
        m = off.get(id(r))
        return {p if p in OWN[r.role][:3] else "other" for _i, p in m.perks} if m is not None else set()
    count = {role: sum(1 for r in rounds if r.role == role) for role in ("killer", "survivor", "")}
    names = {"killer": "killer", "survivor": "survivor", "": "unknown"}
    of = {"by_role": lambda r: {names[r.role] if count[r.role] >= MIN else "other"},
          "by_region": lambda r: {r.region}, "by_time_of_day": lambda r: {"afternoon"},
          "by_weekday": lambda r: {statsclaude.WEEKDAYS[time.localtime(r.t).tm_wday]},
          "killer_by_own_killer": lambda r: {r.killer if r.killer != "x" else "other"},
          "killer_by_map": lambda r: {r.map}, "survivor_by_map": lambda r: {r.map},
          "survivor_by_opposing_killer": lambda r: {"The Trapper"} if id(r) in off else set(),
          "killer_by_own_perk": perks, "survivor_by_own_perk": perks}

    def has(value, r):
        m = off.get(id(r))
        return {"n": True, "minutes": bool(r.seconds), "queue_s": True, "ping_ms": True, "n_official": m is not None,
                "kills": m is not None and r.role == "killer", "four_k": m is not None and r.role == "killer",
                "escape": m is not None and r.role == "survivor", "bp": m is not None and bool(m.bp)}[value]
    out = {}

    def take(who, group, members):
        assert group["n"] == len(members), (who, group, members)
        for value in group:
            out.setdefault(value, []).append((who, frozenset(i for i in members if has(value, rounds[i]))))
        if {"kills", "four_k"} <= set(group):                         # average × n − 4 × share × n: those below 4 kills
            below = frozenset(i for i in members if has("kills", rounds[i]) and official.kills(off[id(rounds[i])]) < 4)
            if below:
                out.setdefault("kills below 4", []).append((who, below))
    take("all", data["all"], range(len(rounds)))
    for kind, table in data.items():
        if kind in of:
            role = kind.split("_")[0]
            for name, group in table.items():
                take(kind + " " + name, group, [i for i, r in enumerate(rounds) if name in of[kind](r)
                                                and (role not in ("killer", "survivor") or r.role == role)])
    return out


def _alone(sets, n):
    """The rounds whose own value follows from any sum and difference of these sets (exact, with fractions)."""
    rows = [[Fraction(int(i in s)) for i in range(n)] for s in {s for _who, s in sets}]
    lead = 0
    for col in range(n):
        pick = next((k for k in range(lead, len(rows)) if rows[k][col]), None)
        if pick is None:
            continue
        rows[lead], rows[pick] = rows[pick], rows[lead]
        rows[lead] = [v / rows[lead][col] for v in rows[lead]]
        for k, row in enumerate(rows):
            if k != lead and row[col]:
                rows[k] = [a - row[col] * b for a, b in zip(row, rows[lead])]
        lead += 1
    return [row.index(1) for row in rows if sum(1 for v in row if v) == 1]


def _some_rounds(rng, single_roles=True):
    """``single_roles`` False: every role is played not at all or at least twice."""
    rounds = [_round(i, rng.choice(("killer", "killer", "survivor", "survivor", "")), rng.choice((0, 300, 600, 900)),
                     rng.choice(("eu-central-1", "us-east-1", "other")), rng.choice(("Coal Tower", "The Game")),
                     rng.choice(("The Nurse", "The Hag", "x")), rng.randrange(3)) for i in range(rng.randrange(2, 13))]
    off = {id(r): _match(r, rng.randrange(5), rng.choice((0, 20000, 31000)), rng.sample(OWN[r.role], rng.randrange(4)), rng.random() < 0.5)
           for r in rounds if r.role and rng.random() < 0.7}
    roles = [r.role for r in rounds]
    if not single_roles and any(roles.count(role) == 1 for role in roles):
        return _some_rounds(rng, False)
    return rounds, off


@pytest.mark.parametrize("single_roles", [False, True])
def test_06_nothing_that_is_sent_gives_the_value_of_a_single_round(single_roles):
    """Every sum and difference of everything sent, per value: total, roles, all groups, perks with their overlaps."""
    rng, shown = random.Random(6), 0
    for case in range(400):
        rounds, off = _some_rounds(rng, single_roles)
        data = statsclaude.summary(rounds, off)
        for value, sets in _sets(rounds, off, data).items():
            assert all(len(s) >= MIN for _who, s in sets), (case, value, sets)
            assert _alone(sets, len(rounds)) == [], (case, value, sets)
            shown += len(sets)
    assert shown > 4000                                              # it is not kept by sending nothing


def test_06_the_kills_of_the_one_match_that_was_no_4k_cannot_be_worked_out():
    """3 × 3.33 − 2 × 4 = 2: with the share of 4K matches the average gives the one that is left."""
    rounds = [_round(i) for i in range(3)]
    data = statsclaude.summary(rounds, {id(r): _match(r, k) for r, k in zip(rounds, (4, 4, 2))})
    assert not {"kills", "four_k"} <= set(data["all"]), data["all"]


def test_06_a_long_history_keeps_its_groups():
    """Not red before: what the correction must not cost."""
    rng = random.Random(7)
    rounds = [_round(i, rng.choice(("killer", "survivor")), rng.randrange(300, 900), rng.choice(("eu-central-1", "us-east-1")),
                     rng.choice(("Coal Tower", "The Game")), rng.choice(("The Nurse", "The Hag")), rng.randrange(7)) for i in range(400)]
    off = {id(r): _match(r, rng.randrange(5), rng.randrange(9000, 50000), rng.sample(OWN[r.role][:3], 2)) for r in rounds}
    data = statsclaude.summary(rounds, off)
    for value, sets in _sets(rounds, off, data).items():
        assert _alone(sets, len(rounds)) == [], value
    assert {k: len(v) for k, v in data.items() if isinstance(v, dict) and k != "all"} == {
        "by_role": 2, "killer_by_own_killer": 2, "killer_by_map": 2, "survivor_by_map": 2, "survivor_by_opposing_killer": 1,
        "by_region": 2, "by_time_of_day": 1, "by_weekday": 7, "killer_by_own_perk": 3, "survivor_by_own_perk": 3}
    assert all("kills" in g and "four_k" in g for g in data["killer_by_own_perk"].values())


def test_20_every_round_counts_in_the_total_and_small_roles_go_together():
    rounds = [_round(0), _round(1), _round(2, "survivor", 240), _round(3, "", 240)]
    data = statsclaude.summary(rounds, {})
    assert data["rounds"] == data["all"]["n"] == 4 and data["all"]["minutes"] == 7.0
    assert data["by_role"]["killer"]["n"] == 2 and data["by_role"][statsclaude.OTHER]["n"] == 2


def test_20_one_more_round_never_makes_it_fewer():
    rng = random.Random(20)
    for case in range(100):
        rounds, off = _some_rounds(rng)
        data = statsclaude.summary(rounds, off)
        assert data["rounds"] == data["all"]["n"] == len(rounds), case


def test_20_a_single_round_of_a_role_counts_and_is_still_not_to_be_worked_out():
    rounds = [_round(0, seconds=360), _round(1, seconds=720), _round(2, "survivor", 1260)]
    data = statsclaude.summary(rounds, {})
    assert data["rounds"] == data["all"]["n"] == 3 and data["all"]["minutes"] == 13.0
    assert not any(g.get("n") == 2 for k, t in data.items() if isinstance(t, dict) and k != "all" for g in t.values())


def test_20_own_perks_the_program_does_not_know_count_as_one_group():
    rounds = [_round(i) for i in range(4)]
    off = {id(r): _match(r, 2, 0, p) for r, p in zip(rounds, (("Example One", "Example Two"), ("Example One",), PERKS[:1], PERKS[:1]))}
    data = statsclaude.summary(rounds, off)
    assert data["killer_by_own_perk"][statsclaude.OTHER]["n"] == 2 and "Example" not in json.dumps(data)
