"""FSC-0069: questions to an AI service at the end of the program, what they cost, and values out of a file or an answer.
No request leaves this PC, made-up keys only."""
import json
import queue
import types
from unittest import mock

import pytest

import test_ai_requests
from fogscout import app_hotkeys, askai, config, editcommands, hotkeys, sequence
from fogscout.appconst import HOTKEY_LABELS
from fogscout.clipedit import Part
from test_ai_requests import MONTH, _answered, _on_disk
from test_ai_review import KEYS, each_service

no_costs = test_ai_requests.no_costs                                          # the fixture


# ------------------------------------------------------------------ the end of the program
@pytest.mark.parametrize("way", ["window", "tray"])
@pytest.mark.parametrize("action, why", [("quit", "closed"), ("open", "")])
def test_from_the_click_that_ends_the_program_on_no_question_goes_out(way, action, why):
    from fogscout.app import App
    permit, app = askai.Permit(lambda: KEYS["claude"]), types.SimpleNamespace(events=queue.Queue())
    if way == "window":
        App._qt_post(app, action)
    else:
        App._tray_post(app, action)
    assert app.events.get_nowait()[:2] == (("ui" if way == "window" else "tray"), action)      # not handled yet
    assert permit.withdrawn == why


@pytest.mark.parametrize("begun", [False, True])
@pytest.mark.parametrize("way", ["window", "tray"])
def test_a_question_asked_before_the_click_was_handled_is_over_too(way, begun):
    """An older click is handled after the one that ends the program; ``begun``: its permit was being made just then."""
    from fogscout.app import App
    app, posted = types.SimpleNamespace(events=queue.Queue()), []
    click = lambda: App._qt_post(app, "quit") if way == "window" else App._tray_post(app, "quit")          # noqa: E731

    def key():
        if begun and app.events.empty():
            click()
        return KEYS["claude"]
    if not begun:
        click()
    permit = askai.Permit(key)
    assert permit.withdrawn == "closed"
    with pytest.raises(askai.AskError) as e:
        permit.need()
    assert e.value.kind == "closed"
    asker = askai.Asker(lambda kind, **kw: posted.append((kind, kw["error"])))
    asker.ask(permit, "q", [("a", "A")])
    asker._do(*asker._jobs.get_nowait())
    assert posted == [("error", "closed")]


def test_questions_go_on_when_the_end_is_broken_off():
    from fogscout.app import App
    app = mock.MagicMock(_quitting=False)
    app._quit_phase1.return_value = False
    old = askai.Permit(lambda: KEYS["claude"])
    App._qt_post(app, "quit")
    App.quit(app)
    new = askai.Permit(lambda: KEYS["claude"])
    assert (old.withdrawn, new.withdrawn) == ("closed", "") and new.need() == KEYS["claude"]


def test_the_word_to_stop_stays_when_the_questions_end():
    asker = askai.Asker(lambda *_a, **_k: None)
    asker.stop()
    asker.end()
    assert list(asker._jobs.queue) == [None]


def test_a_question_that_waits_is_said_to_be_over():
    """The program may stay open after all."""
    posted, permit = [], askai.Permit(lambda: KEYS["claude"])
    asker = askai.Asker(lambda kind, **kw: posted.append((kind, kw)))
    asker.ask(permit.key(), "q", [("a", "A")])
    askai.end_questions()
    assert posted == [("error", {"error": "closed", "question": "q", "permit": permit})]
    askai.end_questions()
    asker.stop()
    askai.end_questions()
    assert len(posted) == 1


@each_service
def test_an_answer_that_comes_while_the_program_ends_is_counted(tmp_path, no_costs, name):
    from fogscout.app import App
    settings, cost = config.Settings(str(tmp_path / "settings.json")), [_answered(name)]
    app = mock.MagicMock(settings=settings, _quitting=False, exit_watchdog=False, hud=None, _guides=(), _limit_guides=(),
                         _snap_guides=())
    app.recorder.join = lambda timeout=None: cost.append(_answered(name))
    App.quit(app)
    kept = _on_disk(settings)
    assert len(cost) == 2 and kept[name + "_spent"] == {MONTH: pytest.approx(sum(cost))} and kept[name + "_unpriced"] == {MONTH: 2}


def test_an_answer_that_comes_after_the_settings_were_replaced_is_not_booked_into_the_old_ones(tmp_path, no_costs):
    from fogscout.app import App
    settings, cost = config.Settings(str(tmp_path / "settings.json")), []
    settings.save()
    settings.frozen, before = True, _on_disk(settings)
    app = mock.MagicMock(settings=settings, _quitting=False, exit_watchdog=False, hud=None, _guides=(), _limit_guides=(),
                         _snap_guides=())
    app.recorder.join = lambda timeout=None: cost.append(_answered("claude"))
    App.quit(app)
    assert cost and not settings.data["claude_spent"] and _on_disk(settings) == before
    assert askai.service("claude").meter.take() == pytest.approx(cost[0])


def test_a_failed_save_says_what_kind_of_error_it_was_and_no_path(tmp_path, monkeypatch, caplog):
    settings = config.Settings(str(tmp_path / "Ordner" / "settings.json"))

    def full(path, _data):
        raise OSError(28, "No space left on device", path)
    monkeypatch.setattr(config.fsops, "write_atomic", full)
    assert not settings.save()
    said = [r.getMessage() for r in caplog.records]
    assert said == ["Einstellungen nicht gespeichert: OSError 28"]
    settings._save_failed = False
    monkeypatch.setattr(config.fsops, "write_atomic", mock.Mock(side_effect=ValueError(str(tmp_path))))
    assert not settings.save() and caplog.records[-1].getMessage() == "Einstellungen nicht gespeichert: ValueError"


# ------------------------------------------------------------------ a question that waits
def test_a_question_waits_without_the_key(monkeypatch):
    posted, asked, now = [], [], {"key": KEYS["claude"]}
    monkeypatch.setattr(askai, "ask", lambda key, *_a: asked.append((str(key), key.permit)) or ("ok", []))
    asker, permit = askai.Asker(lambda kind, **kw: posted.append((kind, kw.get("error")))), askai.Permit(lambda: now["key"])
    for ask, extra in ((asker.ask, [("a", "A")]), (asker.ask_stats, {"rounds": 9})):
        ask(permit.key(), "q", extra)
        assert not [x for x in asker._jobs.queue[0] if isinstance(x, askai.Key) or x == KEYS["claude"]]
    asker.ask(permit.key(), "q", [("a", "A")])
    asker._do(*asker._jobs.get_nowait())
    assert asked == [(KEYS["claude"], permit)] and posted == [("answer", None)]
    asker.ask(permit.key(), "q", [("a", "A")])
    now["key"] = ""                                                           # taken away while it waits
    asker._do(*asker._jobs.get_nowait())
    assert len(asked) == 1 and posted[1:] == [("error", "changed")]


# ------------------------------------------------------------------ the costs, when the program did not start
def test_the_costs_stay_when_the_settings_start_over(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"claude_spent": {"2026-11": 1.5, MONTH: 2, "x": 3, "2026-13-1": 1, "2026-10": "4", "2026-09": -1,
                                                 "2026-08": True, "2026-07": 1e300},
                                "openai_unpriced": {MONTH: 4}, "gemini_spent": [1], "map_notes": {"a": "b"}}), encoding="utf-8")
    assert config.keep_and_reset(str(path))
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["claude_spent"] == {"2026-11": 1.5, MONTH: 2} and data["openai_unpriced"] == {MONTH: 4}
    assert data["gemini_spent"] == {} and data["map_notes"] == config.DEFAULTS["map_notes"]


def test_only_real_months_up_to_this_one_stay(monkeypatch):
    """Later ones would push this month out of the twelve that are kept."""
    monkeypatch.setattr(config.time, "strftime", lambda f, *_a: {"%Y-%m": "2026-12"}[f])
    was = {f"2026-{m:02d}": 1.0 for m in range(0, 25)} | {"2027-01": 1.0, "2025-12": 5_000_000, "2025-11": 1e9}
    kept = config.reset_data({"claude_spent": was}, keep_content=False)["claude_spent"]
    assert kept == {"2025-12": 5_000_000} | {f"2026-{m:02d}": 1.0 for m in range(1, 13)}


# ------------------------------------------------------------------ the smallest box of an answer
@pytest.mark.parametrize("x", [k / 100 for k in range(1, 100, 7)])
def test_the_smallest_box_an_answer_may_give_is_taken_everywhere(x):
    state = sequence.EditState([Part(0, 10)])
    for box, there in ((dict(x=x, y=0.3, w=0.005, h=0.1), True), (dict(x=0.3, y=x, w=0.1, h=0.005), True),
                       (dict(x=x, y=0.3, w=0.0049, h=0.1), False)):
        new = editcommands.apply(state, [dict(op="censor", **box)], "exact", picture=True)[0]
        assert bool(new.boxes) == there, box


# ------------------------------------------------------------------ hotkeys out of a file
FOREIGN = "Somebody\n12:00:00 [System] made up"


class _Thread:
    """Registers nothing: what is no combination fails, as in the real one."""

    def __init__(self, bindings, callback):
        self.bindings, self.failed, self.ready = dict(bindings), [], mock.Mock()
        for name, combo in self.bindings.items():
            try:
                if combo:
                    hotkeys.parse(combo)
            except ValueError as e:
                self.failed.append((name, combo, str(e)))

    def start(self):
        pass


def test_only_the_programs_own_hotkeys_are_registered_and_named(monkeypatch):
    monkeypatch.setattr(app_hotkeys, "HotkeyThread", _Thread)
    said = []
    app = types.SimpleNamespace(settings={"hotkeys": dict(config.DEFAULTS["hotkeys"], **{
        FOREIGN: "ctrl+nokey", "next_map": "ctrl+" + FOREIGN, "prev_map": "ctrl+\nm"})}, events=queue.Queue(),
        root=types.SimpleNamespace(after=lambda ms, f: None), _log=lambda text, cat: said.append(text))
    app._hotkey_failed = types.MethodType(app_hotkeys.Hotkeys._hotkey_failed, app)
    t = app_hotkeys.Hotkeys._start_hotkeys(app)
    assert set(t.bindings) == set(config.DEFAULTS["hotkeys"]) == {k for k, _w in HOTKEY_LABELS}
    app_hotkeys.Hotkeys._report_hotkeys(app, t)
    assert said == ["Hotkey ? (Nächste Map) nicht verfügbar: keine gültige Tastenkombination."]
    app._hotkey_failed("prev_map", "ctrl+\nm", "x")
    app._hotkey_failed(FOREIGN, "f9", "x")
    assert said[1:] == ["Hotkey Strg+M (Vorherige Map) nicht verfügbar: x.", "Hotkey F9 (?) nicht verfügbar: x."]
