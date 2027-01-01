"""FSC-0097: the overview asks about a round whose result is not sure (overview.round_question, QuestionLine) and the
answer counts at once. Every round, match and name in here is made up."""
import datetime
import json
import os
import sys
import time
import types

import pytest

import test_match_only
import test_pages_fit
from layoutfit import cut_on
from test_match_only import Desk, match, rnd
from test_qt import fake_app

from fogscout import app_stats, history, i18n, overview, records, roundresult
from fogscout.app_qt import QtShell
from fogscout.lobby import killer_label

catalog = test_match_only.catalog                      # fixtures
german = test_match_only.german
stage = test_pages_fit.stage
NOW = datetime.datetime(2026, 11, 18, 22, 30).timestamp()
DAY = 86400


def hud(own):
    return {"dead": 0, "escaped": 0, "own": own, "looks": 90}


def survivor(before, own="injured", **more):
    """A round that ended ``before`` seconds ago."""
    more.setdefault("asks", True)
    return rnd(NOW - before - 600, role="survivor", hud=hud(own) if own else None, **more)


@pytest.fixture
def desk(tmp_path, catalog, monkeypatch):
    monkeypatch.setattr(app_stats.time, "time", lambda: NOW)

    def make(*rounds, matches=()):
        d = Desk(tmp_path, catalog, rounds, matches)
        d._asked, d._role_name, d.said = None, str.capitalize, []
        d._log = lambda text, *_a: d.said.append(text)
        return d
    return make


def ask(d, now=NOW):
    return overview.round_question(d, now)


def press(d, label, now=NOW):
    """What the window sends for this button (QuestionLine)."""
    q = ask(d, now)
    QtShell._qt_event(d, "ask_answer", (q.t, {a: v for a, v, _tip in q.answers}[label]))


def stored_in(path):
    return [r.verdict for r in history.load(path)]


def stored(d):
    return stored_in(d._hist_path())


# ------------------------------------------------------------------ what it says
def test_the_newest_open_round_with_the_screen_s_guess(desk):
    d = desk(survivor(4000, "healthy"), survivor(2000, "hooked"), survivor(60))
    q = ask(d)
    when = datetime.datetime.fromtimestamp(NOW - 660).strftime("%H:%M")
    assert q.text == f"Kohlelager · Survivor · {when} · wahrscheinlich entkommen"
    assert [a[:2] for a in q.answers] == [("Stimmt", "W"), ("Nein, verloren", "L"), ("Nicht zählen", "X")]
    assert q.more == "noch 1 offen" and not q.undo                          # the hooked one counts by itself
    assert q.every == records.rounds_target([NOW - 660, NOW - 4600]).replace("rounds:", "asked:")
    assert all(tip for _label, _verdict, tip in q.answers)


@pytest.mark.parametrize("own, guess, answers", [
    ("downed", "wahrscheinlich tot", [("Stimmt", "L"), ("Nein, gewonnen", "W")]),
    ("healthy", "Ergebnis unbekannt", [("Gewonnen", "W"), ("Verloren", "L")]),
    (None, "Ergebnis unbekannt", [("Gewonnen", "W"), ("Verloren", "L")])])
def test_other_guesses_and_none(desk, own, guess, answers):
    q = ask(desk(survivor(60, own)))
    assert q.text.endswith(guess) and [a[:2] for a in q.answers] == answers + [("Nicht zählen", "X")]
    assert q.more == q.every == ""                                          # it is the only one


def test_a_killer_s_round_and_a_round_of_another_day(desk):
    r = rnd(NOW - DAY, killer="The Nurse", asks=True, hud={"dead": 2, "escaped": 1, "own": "dead", "looks": 90})
    q = ask(desk(r))
    assert q.text == f"Kohlelager · {killer_label('The Nurse')} · " + datetime.datetime.fromtimestamp(r.t).strftime(
        "%d.%m. %H:%M") + " · wahrscheinlich gewonnen"


@pytest.mark.parametrize("r", [
    survivor(60, custom=True), survivor(60, farming=True), survivor(60, "hooked"), survivor(60, verdict="W"),
    survivor(60, verdict="X"), survivor(60, end="escaped"), rnd(NOW - 700, role="", asks=True)],
    ids=["custom", "farming", "sure", "by hand", "taken out", "word", "no role"])
def test_no_question_about(desk, r):
    assert ask(desk(r)) is None


@pytest.mark.parametrize("before, asked", [(9.0, False), (10.0, True), (7 * DAY, True), (7 * DAY + 1, False)])
def test_only_from_ten_seconds_to_seven_days_after_the_end(desk, before, asked):
    assert (ask(desk(survivor(before))) is not None) is asked


def test_never_about_a_round_from_before_this_version(desk, tmp_path):
    d = desk(survivor(60, asks=None))
    assert ask(d) is None
    with open(d._hist_path(), "w", encoding="utf-8") as fh:                 # a line as an older version writes it
        fh.write(json.dumps({"t": NOW - 700, "seconds": 600, "map_id": "coal-tower", "role": "survivor"}) + "\n")
        for bad in (1, "yes", None, [True]):
            fh.write(json.dumps({"t": NOW - 700, "seconds": 600, "map_id": "x", "role": "survivor", "asks": bad}) + "\n")
    assert [r.asks for r in history.load(d._hist_path())] == [None] * 5 and ask(d) is None


@pytest.mark.parametrize("read", [True, False])
def test_a_round_saved_now_is_asked_about(tmp_path, read):
    """``read``: the tick box for the result. Off: not a question after every single round."""
    path = str(tmp_path / history.FILE)
    nothing = types.SimpleNamespace(round_ended=lambda *a, **k: None, round_recorded=lambda: None, stop_round=lambda **k: None)
    app = types.SimpleNamespace(
        _hist={"t": NOW - 700, "map_id": "coal", "map": "Coal Tower", "role": "survivor"}, _sysrec=None, settings={"hud_result": read},
        recorder=nothing, bloodpoints=nothing, _off_open=nothing, _session_end=nothing, _off_remind=nothing,
        _inputs_round_end=lambda: None, _game_round_end=lambda _r: None, _hist_path=lambda: path,
        _hist_write=lambda t, lost, write: write() or True, nb=types.SimpleNamespace(select=lambda: ""), tab_stats="stats")
    app_stats.StatsTab._hist_close(app, NOW - 100)
    assert [(r.t, c.source) for r, c in roundresult.questions(history.load(path), {}, NOW)] == [(NOW - 700, "open")] * read
    history.set_role(path, NOW - 700, "killer")                             # a rewrite keeps it
    assert bool(history.load(path)[0].asks) is read


# ------------------------------------------------------------------ the answers
@pytest.mark.parametrize("own, label, verdict, best", [
    ("injured", "Stimmt", "W", 1), ("injured", "Nein, verloren", "L", 0), ("injured", "Nicht zählen", "X", None),
    ("downed", "Stimmt", "L", 0), ("downed", "Nein, gewonnen", "W", 1), ("healthy", "Gewonnen", "W", 1),
    ("healthy", "Verloren", "L", 0), ("healthy", "Nicht zählen", "X", None)])
def test_every_button_counts_at_once_and_can_be_taken_back(desk, own, label, verdict, best):
    d = desk(survivor(60, own))
    before = ask(d)
    press(d, label)
    assert stored(d) == [verdict]
    j = d._joined()
    run = records.role_streak(j.rounds, j.off, "survivor")
    assert (run.best if run.rounds else None) == best
    q = ask(d)
    assert not q.t and not q.answers and q.undo and q.text.endswith(
        {"W": "als gewonnen gezählt", "L": "als verloren gezählt", "X": "wird nicht gezählt"}[verdict])
    assert d.said == [q.text]
    QtShell._qt_event(d, "ask_undo")
    assert stored(d) == [None] and ask(d) == before


def test_the_next_round_moves_up_with_undo_for_the_last_answer_only(desk):
    d = desk(survivor(4000), survivor(2000), survivor(60))
    for left in ("noch 1 offen", ""):
        press(d, "Stimmt")
        q = ask(d)
        assert q.answers and q.more == left and q.undo
    QtShell._qt_event(d, "ask_undo")
    assert stored(d) == [None, None, "W"] and ask(d).t == NOW - 2600 and not ask(d).undo
    QtShell._qt_event(d, "ask_undo")                                       # nothing more to take back
    assert stored(d) == [None, None, "W"]


def test_undo_goes_after_a_minute_and_the_line_with_it(desk):
    d = desk(survivor(60))
    press(d, "Stimmt")
    assert ask(d, NOW + 60).undo and ask(d, NOW + 61) is None


def test_undo_goes_when_the_round_was_changed_elsewhere(desk):
    d = desk(survivor(60))
    press(d, "Stimmt")
    history.set_verdict(d._hist_path(), NOW - 660, "L")
    assert ask(d) is None


@pytest.mark.parametrize("word", ["L", "X", None])
def test_undo_never_takes_a_word_given_elsewhere(desk, word):
    """The line still shows "Rückgängig" for a moment after the hotkey or the statistics changed the round."""
    d = desk(survivor(60))
    press(d, "Stimmt")
    history.set_verdict(d._hist_path(), NOW - 660, word)
    said = len(d.said)
    QtShell._qt_event(d, "ask_undo")
    assert stored(d) == [word] and len(d.said) == said


def test_a_late_click_never_writes_over_a_word_given_elsewhere(desk):
    d = desk(survivor(60))
    q = ask(d)
    history.set_verdict(d._hist_path(), NOW - 660, "L")
    QtShell._qt_event(d, "ask_answer", (q.t, "W"))
    assert stored(d) == ["L"] and d._asked is None and not d.said


def test_two_rounds_of_one_start_the_answered_one_keeps_its_word(desk):
    d = desk(survivor(60, verdict="W"), survivor(60))
    press(d, "Nein, verloren")
    assert "L" not in stored(d) and stored(d)[0] == "W"


def test_the_overlay_s_streak_follows_a_correction_made_while_a_map_is_up(desk):
    """The line was made when the map appeared; a round marked as farming or a match read later changed the statistics
    and "Heute" only."""
    d = desk(survivor(4000, "hooked", verdict="W"), survivor(2000, "hooked", verdict="W"))
    d.settings["overlay"].update(show_streak=True)
    d.current, d._hist, shown = ("coal-tower", "Kohlelager"), {"role": "survivor"}, []
    d.overlay = types.SimpleNamespace(set_record=shown.append, set_last=lambda *_a: None)

    def look():
        d._join_looked = -1e9
        d._joined_ahead_tick()
        d._join_thread.join()
        d._join_looked = -1e9
        d._joined_ahead_tick()
    d._update_record()
    assert "Serie 2" in shown[-1]
    history.set_farming(d._hist_path(), NOW - 2600, True)
    look()
    assert "Serie 1" in shown[-1]
    drawn = len(shown)
    look()
    assert len(shown) == drawn                                                # nothing new: not made again


def test_a_match_without_a_role_leaves_the_session_s_streak_with_the_round_s():
    a, b = (rnd(NOW - k, role="killer", verdict="W") for k in (4000, 1000))
    m = match(NOW - 1038)
    m.role = ""
    assert records.session_streak([a, b], {id(b): m}, NOW) == ("killer", 2)


def test_a_locked_file_keeps_the_question_and_the_log_says_so(desk, monkeypatch):
    d = desk(survivor(60))
    real, before = history.set_verdict, ask(d)

    def locked(*_a, **_k):
        raise PermissionError("locked")
    monkeypatch.setattr(history, "set_verdict", locked)
    press(d, "Stimmt")
    assert stored(d) == [None] and ask(d) == before and "gesperrt" in d.said[-1]
    monkeypatch.setattr(history, "set_verdict", real)
    press(d, "Stimmt")
    monkeypatch.setattr(history, "set_verdict", locked)
    QtShell._qt_event(d, "ask_undo")                                       # the same for "Rückgängig"
    assert stored(d) == ["W"] and ask(d).undo and "gesperrt" in d.said[-1]


def test_the_match_arrives_while_the_question_is_up(desk):
    d = desk(survivor(60))
    q = ask(d)
    d.export(match(NOW - 660 - 38, seconds=640, role="survivor", escaped=False))
    j = d._joined()
    assert len(j.rounds) == 1 and id(j.rounds[0]) in j.off and ask(d) is None
    QtShell._qt_event(d, "ask_answer", (q.t, "W"))                         # clicked in the same moment
    j = d._joined()
    assert stored(d) == ["W"] and records.result(j.rounds[0], j.off[id(j.rounds[0])]) is False and ask(d) is None


def test_a_round_deleted_while_the_question_is_up(desk):
    d = desk(survivor(60))
    q = ask(d)
    os.remove(d._hist_path())
    QtShell._qt_event(d, "ask_answer", (q.t, "W"))
    assert ask(d) is None and d._asked is None


def test_a_round_and_a_match_over_it_that_were_not_tied_count_once(desk):
    """They lie too far apart to be tied: the match makes no second round, and its result does not count twice."""
    d = desk(rnd(NOW - 1200, seconds=900, role="survivor", end="escaped", asks=True),
             matches=[match(NOW - 900, seconds=640, role="survivor", escaped=True)])
    d.settings["matches_since"] = 0
    j = d._joined()
    assert not j.off and len(j.overlapped) == 1 and len(j.rounds) == 1
    assert records.role_streak(j.rounds, j.off, "survivor").best == 1
    assert {t.title: t.value for t in records.tiles(j.rounds, [])}["Entkommen-Serie"] == "1"


# ------------------------------------------------------------------ after playing
def test_the_session_s_message_says_how_many_wait(desk):
    old, a, b, c = survivor(9 * 3600), survivor(2000), survivor(1000, "hooked"), survivor(3)
    d = desk(old, a, b, c)
    title, text = overview.session_text(d._joined(), NOW)
    assert title == "Sitzung beendet" and text.endswith(" · 2 Runden brauchen dein Ergebnis")
    history.set_verdict(d._hist_path(), a.t, "X")
    assert overview.session_text(d._joined(), NOW)[1].endswith(" · 1 Runde braucht dein Ergebnis")
    history.set_verdict(d._hist_path(), c.t, "W")
    assert "Ergebnis" not in overview.session_text(d._joined(), NOW)[1]


# ------------------------------------------------------------------ the line in the window
def _page(stage, posted, zoom=1.0):
    from fogscout import qt_pages
    return stage(qt_pages.OverviewPage(lambda *a: posted.append(a)), zoom)


def _show(page, question):
    model = overview.overview_model(fake_app(), NOW, is_win=True)
    model.ask = question
    page.update_page(model, None, lambda k, label: "")


def _question(k=1, **more):
    base = dict(text="Midwich Elementary School · Survivor · 30.12. 22:14 · wahrscheinlich entkommen", t=float(k),
                answers=[("Stimmt", "W", "a"), ("Nein, verloren", "L", "b"), ("Nicht zählen", "X", "c")],
                more="noch 2 offen", every="rounds:1.0,2.0", undo="zurück")
    return overview.Question(**dict(base, **more))


def test_the_line_takes_no_room_while_there_is_nothing_to_ask(stage):
    page = _page(stage, [])
    page.resize(900, 700)
    _show(page, None)
    stage.settle()
    top = page.map_name.mapTo(page, page.map_name.rect().topLeft()).y()
    assert page.ask.isHidden()
    _show(page, _question())
    stage.settle()
    assert not page.ask.isHidden() and page.map_name.mapTo(page, page.map_name.rect().topLeft()).y() > top
    _show(page, None)
    stage.settle()
    assert page.ask.isHidden() and page.map_name.mapTo(page, page.map_name.rect().topLeft()).y() == top


def test_the_buttons_send_the_round_on_display_and_a_double_click_answers_once(stage, monkeypatch):
    from fogscout import qt_pages
    clock = types.SimpleNamespace(now=100.0)
    monkeypatch.setattr(qt_pages.time, "monotonic", lambda: clock.now)
    posted = []
    page = _page(stage, posted)
    _show(page, _question(5))
    line = page.ask
    for b, verdict in zip(line.answers, "WLX"):
        b.click()
        assert posted.pop() == ("ask_answer", (5.0, verdict)) and b.toolTip()
    line.every.click()
    assert posted.pop() == ("tile_open", "rounds:1.0,2.0") and line.every.toolTip()
    line.undo.click()
    assert posted.pop()[0] == "ask_undo" and line.undo.toolTip() == "zurück"
    _show(page, _question(6))                                               # the next one moved up under the mouse
    for b in (*line.answers, line.undo, line.every):
        b.click()
    assert not posted
    clock.now += line.SETTLE_S
    _show(page, _question(6, more="noch 1 offen"))                          # the same round: no new wait
    line.answers[0].click()
    assert posted == [("ask_answer", (6.0, "W"))]


def test_only_undo_is_left_after_the_last_one(stage):
    page = _page(stage, [])
    _show(page, overview.Question("Coal Tower · Survivor · 22:14 · als gewonnen gezählt", undo="zurück"))
    line = page.ask
    assert not line.undo.isHidden() and line.more.isHidden() and line.every.isHidden()
    assert all(b.isHidden() for b in line.answers)


@pytest.mark.parametrize("language", ["de", "ru", "it"])
@pytest.mark.parametrize("zoom", [1.0, 1.5])
def test_the_line_fits_every_window(stage, desk, zoom, language):
    from PySide6.QtCore import QRect
    i18n.set_language(language)
    d = desk(survivor(4000), survivor(2000), survivor(60))
    press(d, i18n._("Stimmt"))
    q = ask(d)
    assert q.more and q.undo
    page = _page(stage, [], zoom)
    _show(page, q)
    for width in (560 - 70, 673, 900, 1280, 1920, 3440):
        page.resize(round(width * (zoom if width < 700 else 1)), 900)
        stage.settle()
        assert cut_on(page) == [], width
        line = page.ask
        inner = line.contentsRect().adjusted(8, 4, -8, -4)                  # nothing sticks to the card's edge
        places = [QRect(w.mapTo(line, w.rect().topLeft()), w.size()) for w in (
            line.text, *line.answers, line.more, line.every, line.undo)]
        assert all(inner.contains(p) for p in places), width
        beside = places[0].bottom() > places[1].top()                       # all beside the text, or all below it
        assert beside is (width >= 1920) or 900 <= width < 1920
        assert beside or all(p.top() > places[0].bottom() for p in places[1:]), width
        assert not beside or line.height() < 2.5 * line.undo.height()       # one line, no empty room below it


@pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
def test_the_program_asks_counts_the_click_and_shows_all_open_rounds(tmp_path):
    from fogscout.app import App
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(test_pages_fit.ROOT, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        path, now = app._hist_path(), time.time()
        for k, own in enumerate(("healthy", "injured", "injured")):
            history.append(path, history.Round(now - 5000 + k * 1000, 600, "coal-tower", "Coal Tower", role="survivor",
                                               hud=hud(own), asks=True))
        app.qt.show_page("overview")
        app._qt_refresh(force=True)
        line = app.qt.overview.ask
        assert not line.isHidden() and line.more.text() == "noch 2 offen"
        line.answers[0].click()
        app._drain_events()
        app._qt_refresh(force=True)
        assert stored_in(path) == [None, None, "W"] and line.more.text() == "noch 1 offen"
        line._since = 0.0
        app.stats_role_var.set(dict(app._stats_roles)["killer"])              # a filter that hides them is taken off
        line.every.click()
        app._drain_events()
        assert len(app.stats_last.selection()) == 2
        app.stats_role_var.set(dict(app._stats_roles)["killer"])
        app._open_tile("rounds:" + repr(now - 5000))                          # a tile keeps the filters: nothing is
        assert app.stats_last.selection() == ()                               # left marked for the buttons below
        app.qt.show_page("overview")
        line.undo.click()
        app._drain_events()
        app._qt_refresh(force=True)
        assert stored_in(path) == [None] * 3 and line.more.text() == "noch 2 offen" and line.undo.isHidden()
    finally:
        app.quit()
