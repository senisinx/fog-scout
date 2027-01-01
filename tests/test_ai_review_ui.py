"""FSC-0022: the second review of the AI services – the windows, the card, the statistics and the edit operations
(findings F04–F09, F11–F14, F16–F18). No network: the services are fakes, the windows are offscreen."""
import copy
import io
import itertools
import json
import subprocess
import threading
import time

import pytest
from PIL import Image

from fogscout import (app_settings, askai, askclaude, askopenai, config, editcommands, highlights, history,
                      i18n, moments, obsrec, official, sequence, statsclaude, textfind)
import test_ai_review
import test_askopenai
from test_ai_review import APIS, KEYS, _answer, each_service

api, card = test_ai_review.api, test_askopenai.card                # the fixtures

CLAUDE, OPENAI = KEYS["claude"], KEYS["openai"]
STATE = sequence.EditState(parts=[sequence.Part(0.0, 20.0)])


# ------------------------------------------------------------------ F06, F14: the statistics
def _round(t, map_="Coal Tower", role="killer", killer="The Nurse", region="eu-central-1", seconds=600):
    return history.Round(t=t, seconds=seconds, map_id=map_.lower(), map=map_, region=region, role=role,
                         killer=killer if role == "killer" else "", wait=60.0, ping=40.0)


NOON = time.mktime((2026, 11, 3, 12, 0, 0, 0, 0, -1))


def test_only_names_of_the_own_lists_are_sent():
    rounds = [_round(NOON + i, "Example Street 5", killer="Example Player", region="example-host") for i in range(3)]
    rounds += [_round(NOON + 10 + i, "Example Street 5", role="survivor", region="example-host") for i in range(3)]
    off = {}
    for r in rounds:
        off[id(r)] = official.Match(t=r.t, map=r.map, role=r.role, character="Example Player", perks=[[1, "Example Perk"]],
                                    opp=[official.Player("killer" if r.role == "survivor" else "survivor", "Example Foe")])
    data = statsclaude.summary(rounds, off)
    assert "example" not in json.dumps(data).lower()
    for kind in ("killer_by_own_killer", "killer_by_map", "survivor_by_map", "survivor_by_opposing_killer"):
        assert data[kind][statsclaude.OTHER]["n"] == 3
    assert data["by_region"][statsclaude.OTHER]["n"] == 6
    assert {k: g["n"] for k, g in data["killer_by_own_perk"].items()} == {statsclaude.OTHER: 3}


def test_the_role_of_a_damaged_line_is_no_text_either():
    r = [_round(NOON + i) for i in range(3)] + [_round(NOON + 9 + i, role="Example Player") for i in range(2)]
    data = statsclaude.summary(r, {})
    assert "Example" not in json.dumps(data) and data["by_role"]["unknown"]["n"] == 2


@pytest.mark.parametrize("what, name, sent", [
    ("killer", "The Nurse", "The Nurse"), ("killer", "nurse", "The Nurse"), ("killer", "Hunk", "The Legion"),
    ("killer", "The Onryō", "The Onryō"), ("map", "Coal Tower II", "Coal Tower II"), ("map", "Coal Tower", "Coal Tower"),
    ("map", "The Game", "The Game"), ("region", "eu-central-1", "eu-central-1"),
    ("killer_perk", "Scourge Hook: Pain Resonance", "Scourge Hook: Pain Resonance"),
    ("survivor_perk", "Adrenaline", "Adrenaline"), ("killer_perk", "Adrenaline", "other"), ("map", "Coal Tower IX", "other"),
    ("killer", "ハグ", "other"), ("killer", "", ""), ("map", None, "")])
def test_names_as_the_lists_have_them(what, name, sent):
    assert statsclaude.known(what, name) == sent


def test_every_name_of_the_own_lists_is_known():
    from fogscout import catalog, lobby, regions, shuffle
    assert all(statsclaude.known("killer", k) == k for k in lobby.KILLERS)
    assert all(statsclaude.known("region", c) == c for c in regions.NAMES)
    assert all(statsclaude.known("map", m) == m for m in catalog.known_labels()) and len(catalog.known_labels()) > 40
    for side, what in (("K", "killer_perk"), ("S", "survivor_perk")):
        names = shuffle.perk_names()[side]
        assert len(names) > 100 and all(statsclaude.known(what, p) == p for p in names)


def test_the_one_survivor_round_cannot_be_worked_out():
    """The review's example: 3 × 13 min − 2 × 9 min = 21 min. Second round (20): the round counts all the same – so the
    two killer rounds are not shown on their own."""
    rounds = [_round(NOON, seconds=360), _round(NOON + 1, seconds=720), _round(NOON + 2, role="survivor", seconds=1260)]
    data = statsclaude.summary(rounds, {})
    assert data["rounds"] == data["all"]["n"] == 3 and data["all"]["minutes"] == 13.0
    assert "by_role" not in data and "killer_by_own_killer" not in data


def test_no_difference_of_what_is_sent_is_a_single_round():
    """Every total minus every sum of groups inside it – for each value on its own."""
    import random
    rng = random.Random(22)
    for case in range(150):
        rounds = [_round(NOON + rng.randrange(6 * 86400), rng.choice(("Coal Tower", "The Game", "x")),
                         rng.choice(("killer", "killer", "survivor", "")), rng.choice(("The Nurse", "The Hag", "x")),
                         rng.choice(("eu-central-1", "us-east-1", ""))) for _ in range(rng.randrange(2, 12))]
        data = statsclaude.summary(rounds, {})
        if "all" not in data:
            continue
        roles = data.get("by_role", {})
        sums = {kind: sum(g["n"] for g in table.values()) for kind, table in data.items()
                if isinstance(table, dict) and kind != "all" and not kind.endswith("_perk")}
        killer = [v for k, v in sums.items() if k.startswith("killer_")] + [0] + [roles[r]["n"] for r in roles if r == "killer"]
        survivor = [v for k, v in sums.items() if k.startswith("survivor_")] + [0] + [roles[r]["n"] for r in roles if r == "survivor"]
        for a, b in itertools.product(killer, survivor):
            assert data["all"]["n"] - a - b != 1, (case, data)
        assert all(data["all"]["n"] - sums[k] != 1 for k in sums if k.startswith("by_")), (case, data)


# ------------------------------------------------------------------ F07, F17: numbers only, words as they are
def test_the_search_for_names_asks_for_numbers_and_takes_nothing_else():
    assert set(textfind.SCHEMA["properties"]) == {"names"} and "summary" not in textfind.SYSTEM
    assert textfind.parse({"names": [2], "summary": "<b>x</b>"}, 3) == [1]
    assert "summary" not in json.dumps(textfind.blocks(3, {"type": "image"}))


def test_the_moments_do_not_say_what_happened():
    kinds = ("hook", "hit", "chase", "keys", "sound", "mark")
    said = moments.facts([(17.0 + i, 31.0 + i, 1.0, k) for i, k in enumerate(kinds)], 60.0, [])
    assert "17–31 s (score 1.00)" in said
    assert not any(f"({k}" in said for k in kinds)


def test_words_of_an_answer_are_no_markup():
    from fogscout.qt_common import plain_tip
    assert plain_tip("Name\nSpringt hin.") == "Name\nSpringt hin."
    assert plain_tip('<img src="//x/y">\nA & B') == "<qt>&lt;img src=&quot;//x/y&quot;&gt;<br>A &amp; B</qt>"
    summary, found = highlights.parse({"summary": "a\u202e\ud800b", "highlights": [{"from": 0, "to": 9, "why": "x\ud800y"}]}, 20)
    assert summary == "ab" and found[0][2] == "xy"


# ------------------------------------------------------------------ F13, F16: only what an operation needs
HIDDEN = "HIDDEN sk-ant-api03-text"


@pytest.mark.parametrize("op", [{"op": "fade", "in": 1}, {"op": "cut", "from": 1, "to": 3}, {"op": "speed", "from": 4, "to": 8, "factor": 2},
                                {"op": "hold", "at": 5, "seconds": 1}, {"op": "split", "at": 5}, {"op": "mode", "value": "shorts"}])
def test_hidden_fields_of_an_operation_are_kept_nowhere(op):
    raw = dict(op, note=HIDDEN, why="weil", **{k: HIDDEN for k in ("text", "value") if k not in op})
    _new, _mode, done, _skipped = editcommands.apply(STATE, [raw], "copy")
    assert len(done) == 1 and HIDDEN not in repr(done) and done[0][0]["why"] == "weil"
    tpl = editcommands.to_template(STATE, [raw], "copy", "Vorlage")
    assert tpl["ops"] and HIDDEN not in json.dumps(tpl) and "why" not in tpl["ops"][0]
    assert editcommands.from_template(STATE, tpl, "copy") == [op]


def test_a_template_stored_before_is_cleaned_when_it_is_read():
    old = {"name": "Alt", "extra": HIDDEN, "ops": [{"op": "fade", "in": 1.0, "text": HIDDEN, "x": HIDDEN},
                                                   {"op": "cut", "from": ["s", 1.0], "to": ["s", 2.0], "value": HIDDEN},
                                                   {"op": "cut", "from": ["s", HIDDEN], "to": ["s", 2.0]}, {"op": ["fade"]}]}
    (got,) = editcommands.templates([old])
    assert HIDDEN not in json.dumps(got) and got["ops"][:2] == [{"op": "fade", "in": 1.0},
                                                                {"op": "cut", "from": ["s", 1.0], "to": ["s", 2.0]}]
    assert editcommands.from_template(STATE, got, "copy") == [{"op": "fade", "in": 1.0}, {"op": "cut", "from": 1.0, "to": 2.0}]
    assert editcommands.templates([got]) == [got]                                  # clean: stays as it is


@pytest.mark.parametrize("kind", ["short_title", "subtitle"])
def test_half_a_character_does_not_stop_the_project_from_being_saved(kind):
    from fogscout import project, shorts
    new, _m, done, _s = editcommands.apply(STATE, [{"op": kind, "from": 2, "to": 3, "text": "x\ud800y\u202e z"}], "shorts")
    assert len(done) == 1
    assert "xy z" in json.dumps(shorts.to_dict(new.short))
    project.canonical({"short": shorts.to_dict(new.short)})                        # raised UnicodeEncodeError


def test_half_a_character_in_a_project_file_does_not_stop_it_from_being_saved():
    from fogscout import project, shorts
    spec = shorts.from_dict({"layout": "blur", "title": "a\ud800b", "title_size": 1, "subs": [[0.0, 1.0, "c\udfffd 😀"]]})
    assert spec.title == "ab" and [s.text for s in spec.subs] == ["cd 😀"]
    project.canonical({"short": shorts.to_dict(spec)})


# ------------------------------------------------------------------ F05: after an import without a restart
def test_replaced_settings_stop_every_request_until_the_restart(tmp_path):
    class App:
        settings = config.Settings(str(tmp_path / "s.json"))
        told = []

        def _inform(self, *a):
            self.told.append(a)
    a = App()
    a.settings.save = lambda: False
    assert not app_settings.SettingsTab._settings_replaced(a, {}, "x") and not askai._blocked
    del a.settings.save
    assert app_settings.SettingsTab._settings_replaced(a, {}, "x") and askai._blocked
    with pytest.raises(askai.AskError) as e:
        askai.request(CLAUDE, "s", "c", askai.SCHEMA)
    assert e.value.kind == "restart"


# ------------------------------------------------------------------ F08, F09: the card shows what is used
def test_a_stored_stand_in_is_shown_as_what_is_used(card):
    c = card(ai_service="gemini", gemini_told=True, gemini_model="neon")
    s = askai.service("gemini")
    assert c.cl_model_var.get().startswith("Helium") and (s.line, s.exact) == ("helium", "")


NEWER = {"claude": ("opus", "claude-opus-9-1", "Opus 9.1"), "openai": ("sol", "gpt-9.1-sol", "GPT-9.1 Sol"),
         "gemini": ("flash-lite", "gemini-9.1-flash-lite", "Gemini 9.1 Flash-Lite")}


@each_service
def test_the_card_shows_a_newer_model_and_uses_it_only_when_picked(card, api, name):
    line, new, shown = NEWER[name]
    a = api(name, line, models=[new, APIS[name].MODELS[line]])
    c = card(ai_service=name, **({f"{name}_told": True} if name != "claude" else {}), **{f"{name}_model": line})
    askai.service(name).choice = askai.Models(askai.service(name))
    assert c.cl_newer_var.get() == "" and c.w["st.more.cl_newer"] is not None
    askai.ask(KEYS[name], "question", [("a", "A")])
    c._claude_cost_tick()
    assert a.asked == [APIS[name].MODELS[line]]                                    # by itself: the known one
    assert shown in c.cl_newer_var.get() and "Preis unbekannt – nicht von selbst benutzt" in c.cl_newer_var.get()
    assert "unbekannt" not in c.cl_cost_var.get()
    (text,) = [t for t in c.cl_model_box.cget("values") if shown in t]
    c.cl_model_var.set(text)                                                       # the user's own pick
    c._claude_setting()
    assert c.settings.get(name + "_model") == new and c.cl_newer_var.get() == "" and c.cl_model_var.get() == text
    assert "Kosten: unbekannt" in c.cl_cost_var.get() and "$" not in c.cl_cost_var.get()
    askai.ask(KEYS[name], "question", [("a", "A")])
    c._claude_cost_tick()
    assert a.asked[-1] == new and "Kosten: unbekannt" in c.cl_cost_var.get()
    month = time.strftime("%Y-%m")
    assert c.settings.get(name + "_unpriced") == {month: 1}
    c.cl_model_var.set(c.cl_model_box.cget("values")[0])                           # back: the amount says what it lacks
    c._claude_setting()
    assert "$" in c.cl_cost_var.get() and "Ohne 1 Anfragen" in c.cl_cost_var.get()


@each_service
def test_a_model_picked_by_name_is_still_picked_after_a_start(card, name):
    _line, new, shown = NEWER[name]
    c = card(ai_service=name, **{f"{name}_model": new})
    assert shown in c.cl_model_var.get() and askai.service(name).pick == new and "unbekannt" in c.cl_cost_var.get()
    c._claude_box()                                                                # saving another box keeps it
    assert c.settings.get(name + "_model") == new


# ------------------------------------------------------------------ F03, F11: erased means erased
def _on_disk(c):
    try:
        return json.loads(open(c.settings.path, encoding="utf-8").read()).get("claude_key", "")
    except FileNotFoundError:
        return ""


def test_an_erased_key_is_off_the_disk_at_once(card):
    c = card()
    c.cl_key_var.set(CLAUDE)
    assert c.settings.save() and _on_disk(c)
    c._claude_clear()
    c.ok()
    assert _on_disk(c) == ""                                                       # Card._save_soon does nothing


def test_a_key_that_could_not_be_erased_is_said_and_tried_again(card, monkeypatch):
    c = card(claude_on=True)
    c.cl_key_var.set(CLAUDE)
    assert c.settings.save()
    monkeypatch.setattr(c.settings, "save", lambda: False)
    c._claude_clear()
    c.ok()
    assert "kann noch in der Datei" in c.cl_status_var.get() and _on_disk(c)
    monkeypatch.undo()
    c._claude_clear()                                                              # no second question
    assert not c.questions and _on_disk(c) == "" and "kein API-Key" in c.cl_status_var.get()


def test_a_replaced_key_is_not_used_any_more(card):
    c = card()
    c.cl_key_var.set(CLAUDE)
    other = askai.Key("claude", str(CLAUDE)[:-1] + "z")
    c.cl_key_var.set(other)
    with pytest.raises(askai.AskError) as e:
        askai._only_kept(CLAUDE)
    assert e.value.kind == "nokey"
    askai._only_kept(other)
    c.cl_key_var.set(CLAUDE)
    askai._only_kept(CLAUDE)


# ------------------------------------------------------------------ F12, F18
def test_the_diagnosis_holds_the_plain_name_of_a_model(card):
    c = card()
    s = askai.service("claude")
    s.choice.used[s.pick] = "claude-opus-5-6\nsk-ant-api03-secret"
    assert "secret" not in c._claude_diag() and "\n" not in c._claude_diag() and "Modell=–" in c._claude_diag()
    s.choice.used[s.pick] = "claude-opus-5-6"
    assert "Modell=Opus 5.6" in c._claude_diag()
    s.choice.used.clear()


class _Events(list):
    put = list.append


@pytest.mark.parametrize("meanwhile", ["service", "key", "erased", "nothing"])
def test_a_late_check_speaks_only_for_its_service_and_key(card, monkeypatch, meanwhile):
    c = card(gemini_told=True)
    c.events = _Events()
    c.cl_key_var.set(CLAUDE)
    monkeypatch.setattr(askai, "ask", lambda *a: ("", []))
    c._claude_test()
    end = time.monotonic() + 90
    while not c.events and time.monotonic() < end:
        time.sleep(0.01)
    assert [kind for _name, kind, _data in c.events] == ["test_ok"]
    if meanwhile == "service":
        c.pick("Gemini (Google)")
    elif meanwhile == "key":
        c.cl_key_var.set(str(CLAUDE)[:-1] + "z")
    elif meanwhile == "erased":
        c._claude_store("")
        c.cl_key_var.set("")
    for _name, kind, data in c.events:
        c._claude_event(kind, data)
    assert ("funktioniert" in c.cl_status_var.get()) is (meanwhile == "nothing")


# ------------------------------------------------------------------ F04: a question belongs to its service, key and permission
def test_a_permit_ends_with_the_service_the_key_or_the_pictures():
    now = {"key": CLAUDE, "pictures": True}
    for change in ({"key": OPENAI}, {"key": ""}, {"pictures": False}, {"key": askai.Key("claude", str(CLAUDE)[:-1] + "z")}):
        p = askai.Permit(lambda: now["key"], lambda: now["pictures"])
        key = p.key()
        assert p.holds() and key == CLAUDE and key.service == "claude" and key.permit is p
        askai._only_kept(key)
        now.update(change)
        assert not p.holds()
        with pytest.raises(askai.AskError) as e:
            askai._only_kept(key)
        assert e.value.kind == "changed"
        now.update(key=CLAUDE, pictures=True)
        assert not p.holds()                                                       # over for good
    p = askai.Permit(lambda: now["key"], lambda: now["pictures"])
    assert p.holds()
    askai.forget(CLAUDE)                                                           # erased and typed in again: a new one
    askai.keep(CLAUDE)
    assert not p.holds() and askai.Permit(lambda: CLAUDE).holds()
    assert not askai.Permit(lambda: "").holds() and askai.Permit(lambda: "").key() == ""
    assert str(CLAUDE) not in repr(vars(p))


def test_nothing_is_sent_after_the_permission_ended(api):
    a = api("claude")
    now = [CLAUDE]
    p = askai.Permit(lambda: now[0])
    key = p.key()
    now[0] = OPENAI
    with pytest.raises(askai.AskError) as e:
        askai.request(key, "s", "c", askai.SCHEMA)
    assert e.value.kind == "changed" and a.lists == 0 and a.asked == []


def test_a_talk_without_its_pictures_says_so():
    text = editcommands.content("x", STATE, "copy", picture=True)
    talk = [{"role": "user", "content": [{"type": "image", "source": {"data": "JPEG"}}, {"type": "text", "text": text}]},
            {"role": "assistant", "content": "{}"}]
    kept = copy.deepcopy(talk)
    out = editcommands.without_pictures(talk)
    assert "JPEG" not in json.dumps(out) and "Attached" not in json.dumps(out) and "No picture is attached." in json.dumps(out)
    assert out[1] == talk[1] and talk == kept


@pytest.fixture
def qapp():
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout import qt_window
    return qt_window.application()


def _pump(qapp, until, seconds=90.0):
    end = time.monotonic() + seconds
    while not until() and time.monotonic() < end:
        qapp.processEvents()
        time.sleep(0.01)
    return until()


class Held:
    """The services: every POST waits for ``go``; the bodies are kept. ``said``: what the next answers say."""

    def __init__(self):
        self.go, self.bodies, self.hosts, self.said = threading.Event(), [], [], {}
        self.go.set()

    def open(self, req, timeout=None):
        self.bodies.append(json.loads(req.data))
        self.hosts.append(req.host)
        assert self.go.wait(120)
        name = {"api.anthropic.com": "claude", "api.openai.com": "openai"}.get(req.host, "gemini")
        reply = _answer(name, APIS[name].MODELS[APIS[name].DEFAULT])
        text = json.dumps(self.said)
        if name == "claude":
            reply["content"][0]["text"] = text
        elif name == "openai":
            reply["output"][0]["content"][0]["text"] = text
        else:
            reply["candidates"][0]["content"]["parts"][0]["text"] = text
        return io.BytesIO(json.dumps(reply).encode())


@pytest.fixture
def held(monkeypatch):
    h = Held()
    monkeypatch.setattr(askai, "OPENER", h)
    for name in askai.SERVICES:
        monkeypatch.setattr(askai.service(name), "told", True)
    yield h
    h.go.set()
    askai._deleted.clear()
    i18n.set_ai(askclaude.LABEL, askclaude.HOST, askclaude.SITE, askclaude.SITE_HOST, askclaude.KEY_PREFIX)


@pytest.fixture
def editor(qapp, tmp_path):
    ffmpeg = obsrec.ffmpeg_exe()
    if ffmpeg is None:
        pytest.skip("imageio-ffmpeg not installed")
    from fogscout import qt_editor
    clip = str(tmp_path / "a.mkv")
    subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "testsrc=duration=20:size=320x180:rate=10",
                    "-c:v", "libx264", "-preset", "veryfast", "-g", "10", "-pix_fmt", "yuv420p", clip], check=True, timeout=120)
    win = qt_editor.EditorWindow(clip, [4.0], str(tmp_path / "Clips"), sound=False)
    win.resize(1400, 860)
    win.show()
    assert _pump(qapp, lambda: win.preview._img is not None and (win.loading is None or win.loading.finished)
                 and win._pstate != "loading")
    win.set_page("ai")                                               # FSC-0080: the column shows one page
    win.now = {"key": CLAUDE, "frame": True}
    now = win.now
    win.claude_key, win.claude_frame = (lambda: now["key"]), (lambda: now["frame"])
    win._claude_refresh()
    yield win
    win.close()


def _switch(api_module):
    from fogscout.qt_common import relabel
    relabel(i18n.set_ai(api_module.LABEL, api_module.HOST, api_module.SITE, api_module.SITE_HOST, api_module.KEY_PREFIX))


ASKS_BACK = {"summary": "", "ops": [], "question": "Welcher Name?"}


def test_a_late_question_of_the_old_service_starts_no_talk_with_the_new_one(qapp, editor, held):
    """The review's way: ask with a still, switch meanwhile, the first service asks back, answer it."""
    held.go.clear()
    held.said = ASKS_BACK
    editor.cl_frame_box.setChecked(True)
    editor.cl_field.setText("Namen zensieren")
    editor.claude_ask()
    assert _pump(qapp, lambda: held.bodies) and "image" in json.dumps(held.bodies[0])
    editor.now["key"] = OPENAI
    _switch(askopenai)
    assert not editor._claude_busy and "geändert" in editor.cl_status.text()          # free at once, not after minutes
    held.go.set()
    for _ in range(40):
        qapp.processEvents()
        time.sleep(0.01)
    assert editor._claude_talk is None and "Welcher Name" not in editor.cl_status.text()
    editor.cl_frame_box.setChecked(False)
    editor.cl_field.setText("links oben")
    editor.claude_ask()
    assert _pump(qapp, lambda: len(held.bodies) == 2)
    assert held.hosts[1] == "api.openai.com"
    sent = json.dumps(held.bodies[1])
    assert "input_image" not in sent and "base64" not in sent and "Namen zensieren" not in sent
    assert _pump(qapp, lambda: not editor._claude_busy)


@pytest.mark.parametrize("off", ["tick", "permission"])
def test_a_talk_goes_on_without_the_picture_when_pictures_are_off(qapp, editor, held, off):
    held.said = ASKS_BACK
    editor.cl_frame_box.setChecked(True)
    editor.cl_field.setText("Namen zensieren")
    editor.claude_ask()
    assert _pump(qapp, lambda: editor._claude_talk is not None)
    if off == "tick":
        editor.cl_frame_box.setChecked(False)
    else:
        editor.now["frame"] = False
        editor._claude_refresh()
        assert "image" not in json.dumps(editor._claude_talk[3])                      # not even kept
    held.said = {"summary": "x", "ops": [{"op": "censor", "x": 0, "y": 0, "w": 0.2, "h": 0.2}], "question": ""}
    editor.cl_field.setText("links oben")
    editor.claude_ask()
    assert _pump(qapp, lambda: len(held.bodies) == 2 and not editor._claude_busy)
    sent = json.dumps(held.bodies[1])
    assert '"image"' not in sent and "base64" not in sent and "Attached: a still" not in sent and "links oben" in sent
    assert "nur mit Standbild" in editor.cl_list.text()                               # and it cannot place a box blindly


def test_a_talk_ends_with_its_key(qapp, editor, held):
    held.said = ASKS_BACK
    editor.cl_field.setText("schneller")
    editor.claude_ask()
    assert _pump(qapp, lambda: editor._claude_talk is not None)
    editor.now["key"] = askai.Key("claude", str(CLAUDE)[:-1] + "z")
    editor.cl_field.setText("vorne")
    editor.claude_ask()
    assert len(held.bodies) == 1 and editor._claude_talk is None and "geändert" in editor.cl_status.text()
    assert editor.cl_field.text() == "vorne"                                          # what was typed stays


BUTTONS = {"claude_highlights": {"summary": "S", "highlights": [{"from": 1, "to": 9, "why": "W"}]},
           "claude_short": {"summary": "S", "ops": [{"op": "cut", "from": 0, "to": 2}], "question": ""},
           "claude_check": {"summary": "S", "findings": [{"at": 2, "kind": "other", "why": "W"}]},
           "claude_thumb": {"summary": "S", "title": "T", "still": 1},
           "claude_text_names": {"names": [1]}}


@pytest.mark.parametrize("button", BUTTONS)
@pytest.mark.parametrize("change", [{"key": OPENAI}, {"key": ""}, {"frame": False}])
def test_every_answer_with_pictures_is_dropped_when_it_is_not_allowed_any_more(qapp, editor, held, button, change):
    held.said = BUTTONS[button]
    if button == "claude_text_names":
        editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05], [0.5, 0.5, 0.2, 0.05]])
    held.go.clear()
    getattr(editor, button)()
    assert _pump(qapp, lambda: held.bodies)
    editor.now.update(change)
    held.go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    assert editor.cl_hl_rows.count() == 0 and editor._claude_result is None and editor._thumb is None
    assert not editor.cl_take_btn.isVisible() and len(editor.preview.suggest) == (2 if button == "claude_text_names" else 0)
    shown = editor.status if button == "claude_text_names" else editor.cl_status
    assert "geändert" in shown.text() or (change == {"key": ""} and "Aus –" in editor.cl_status.text())


@pytest.mark.parametrize("button", BUTTONS)
def test_nothing_is_sent_when_pictures_are_switched_off_while_they_are_read(qapp, editor, held, monkeypatch, button):
    from fogscout import clipedit
    real, reading, go = clipedit.frame_at, threading.Event(), threading.Event()

    def slow(*a, **k):
        if threading.current_thread().name.startswith("claude-"):
            reading.set()
            assert go.wait(120)
        return real(*a, **k)
    monkeypatch.setattr(clipedit, "frame_at", slow)
    if button == "claude_text_names":
        editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])
    getattr(editor, button)()
    assert _pump(qapp, reading.is_set)
    editor.now["frame"] = False
    go.set()
    assert _pump(qapp, lambda: not editor._claude_busy)
    for t in threading.enumerate():
        if t.name.startswith("claude-"):
            t.join(20)
    assert held.bodies == []


def test_the_reasons_of_an_answer_are_plain_text_everywhere(qapp, editor, held):
    from PySide6.QtCore import Qt
    from test_layout_items import widgets_of
    bad = '<img src="//host/x.png">'
    held.said = {"summary": bad, "highlights": [{"from": 1, "to": 9, "why": bad}]}
    editor.claude_highlights()
    assert _pump(qapp, lambda: editor.cl_hl_rows.count() == 1)
    tip = widgets_of(editor.cl_hl_rows)[0].toolTip()
    assert "<img" not in tip and "&lt;img" in tip
    held.said = {"summary": bad, "findings": [{"at": 2, "kind": "other", "why": bad}]}
    editor.claude_check()
    assert _pump(qapp, lambda: editor._check_found)
    assert "<img" not in widgets_of(editor.cl_hl_rows)[0].toolTip()
    editor.preview.set_suggest([[0.1, 0.1, 0.2, 0.05]])
    held.said = {"names": [1], "summary": bad}
    editor.claude_text_names()
    assert _pump(qapp, lambda: not editor._claude_busy)
    assert "img" not in editor.status.text() and editor.status.textFormat() == Qt.PlainText


def test_the_image_editor_drops_a_late_answer_too(qapp, tmp_path, held):
    from fogscout.qt_image import ImageWindow
    Image.new("RGB", (320, 180), (40, 90, 160)).save(tmp_path / "a.png")
    held.said = {"summary": "S", "ops": [{"op": "censor", "x": 0.1, "y": 0.1, "w": 0.2, "h": 0.2}]}
    win = ImageWindow(str(tmp_path / "a.png"), str(tmp_path / "out"))
    win.show()
    try:
        now = [CLAUDE]
        win.claude_key = lambda: now[0]
        win._claude_refresh()
        win.cl_field.setText("Namen")
        held.go.clear()
        win.claude_ask()
        assert _pump(qapp, lambda: held.bodies)
        now[0] = OPENAI
        _switch(askopenai)
        assert not win._claude_busy and "geändert" in win.cl_status.text() and win.cl_ask_btn.isEnabled()
        held.go.set()
        for _ in range(40):
            qapp.processEvents()
            time.sleep(0.01)
        assert win._claude_result is None and "S" != win.cl_status.text()
    finally:
        win.close()


class _Palette:
    def __init__(self):
        self.shown, self.errors = [], []
        self.field = self

    def text(self):
        return "wo"

    def isHidden(self):
        return False

    def show_answer(self, *a):
        self.shown.append(a)

    def show_error(self, text):
        self.errors.append(text)


@pytest.mark.parametrize("kind, data", [("stats", {"answer": "alt"}), ("answer", {"answer": "alt", "ids": []}), ("error", {"error": "quota"})])
def test_the_search_shows_no_answer_of_the_service_before(card, kind, data):
    c = card(claude_on=True, claude_stats=True, openai_told=True)
    c.cl_key_var.set(CLAUDE)
    c.qt = type("Qt", (), {"palette": _Palette()})()
    sent = []
    c.asker = type("Asker", (), {"ask": lambda self, key, *_a: sent.append(key), "ask_stats": lambda self, key, *_a: sent.append(key)})()
    c._stats_send("wo", {})
    data = dict(data, question="wo", permit=sent[0].permit)
    c._claude_event(kind, data)
    assert len(c.qt.palette.shown) + len(c.qt.palette.errors) == 1 and sent[0].permit.holds()
    c.settings.set("ai_service", "openai")
    c._claude_event(kind, data)
    assert "geändert" in c.qt.palette.errors[-1] and not sent[0].permit.holds()
