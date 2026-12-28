"""Streaks and records (fogscout/records.py, 1.7) – pure logic."""
import datetime
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import records  # noqa: E402
from fogscout.history import Round  # noqa: E402
from fogscout.official import Match, Player  # noqa: E402


def _t(day, hour=20, minute=0):
    return datetime.datetime(2026, 3, day, hour, minute).timestamp()


def _killer_match(t, kills):
    stats = ["SACRIFICED"] * kills + ["ESCAPED"] * (4 - kills)
    return Match(t=t - 38, map="Coal Tower", role="killer", seconds=600,
                 opp=[Player(role="survivor", status=s) for s in stats])


def _survivor_match(t, escaped):
    return Match(t=t - 38, map="Coal Tower", role="survivor", seconds=600,
                 status="ESCAPED" if escaped else "SACRIFICED")


def test_streaks_run_in_time_order_and_unknown_results_are_skipped():
    s = records.streak([(3, True), (1, True), (2, True), (4, False), (5, True), (6, None), (7, True)])
    assert (s.best, s.best_end, s.current, s.rounds) == (3, 3, 2, 6)
    assert records.streak([]) == records.Streak()
    assert records.streak([(1, False)]).current == 0


def test_the_best_week_needs_enough_rounds_and_ties_go_to_the_newer_week():
    week1 = [(_t(2) + i, 4) for i in range(5)]                 # Mon 2.3.: five 4Ks
    week2 = [(_t(9) + i, 4) for i in range(5)]                 # Mon 9.3.: five 4Ks too -> newer wins
    week3 = [(_t(16) + i, 4) for i in range(3)]                # too few rounds, even if perfect
    week4 = [(_t(23) + i, 1) for i in range(6)]
    start, mean, n = records.best_week(week1 + week2 + week3 + week4)
    assert (start, mean, n) == (records.week_start(_t(9)), 4.0, 5)
    assert records.best_week(week3) is None and records.best_week([]) is None
    assert records.week_start(_t(4)) == _t(2, 0)               # Wednesday -> Monday midnight


def test_busiest_day_sessions_and_longest_round():
    rs = [Round(t=_t(1, 20), seconds=600, map_id="a", map="A"),
          Round(t=_t(1, 20, 15), seconds=900, map_id="a", map="A"),          # 5 min after the first ended
          Round(t=_t(1, 21, 30), seconds=300, map_id="b", map="B"),          # 60 min gap: a second session
          Round(t=_t(2, 20), seconds=1200, map_id="c", map="C II")]
    assert records.busiest_day(rs) == (_t(1, 0), 3, 1800)
    ses = records.sessions(rs)
    assert [(s[2], round((s[1] - s[0]) / 60)) for s in ses] == [(2, 30), (1, 5), (1, 20)]
    assert records.longest_session(rs) == ses[0]
    assert records.longest_round(rs).map == "C II"
    assert records.busiest_day([]) is None and records.longest_session([]) is None


def test_the_tiles_of_the_records_tab(monkeypatch):
    monkeypatch.setattr(time, "localtime", lambda t=None: time.gmtime(t))
    rs = [Round(t=_t(2, 10) + i * 1800, seconds=600, map_id="a", map="Coal Tower", role="killer") for i in range(6)]
    rs += [Round(t=_t(3, 10) + i * 3600, seconds=700, map_id="a", map="Coal Tower", role="survivor") for i in range(3)]
    ms = [_killer_match(r.t, k) for r, k in zip(rs[:6], (4, 4, 4, 2, 4, 4))]
    ms += [_survivor_match(r.t, e) for r, e in zip(rs[6:], (True, False, True))]
    tiles = {t.title: t for t in records.tiles(rs, list(zip(rs, ms)))}
    assert tiles["Sieg-Serie (Killer)"].value == "3" and tiles["Sieg-Serie (Killer)"].sub.startswith("aktuell 2 ·")
    assert tiles["Entkommen-Serie"].value == "1" and "3 Runden" in tiles["Entkommen-Serie"].sub
    assert tiles["Beste Woche als Killer"].value == "Ø 3.67 Kills" and "6 Runden" in tiles["Beste Woche als Killer"].sub
    assert tiles["Beste Woche als Killer"].wrap and not tiles["Sieg-Serie (Killer)"].wrap       # FSC-0061: words wrap
    assert tiles["Beste Woche als Survivor"].value == "–"           # three survivor rounds: fewer than WEEK_MIN
    assert tiles["Meiste Runden an einem Tag"].value == "6"
    assert tiles["Längste Sitzung"].sub.endswith("6 Runden")
    assert tiles["Längste Runde"].value == "11:40" and tiles["Längste Runde"].sub.startswith("Kohlelager")      # 1.50: in the UI language
    empty = {t.title: t for t in records.tiles([], [])}
    assert set(empty) == {"Sieg-Serie (Killer)", "Entkommen-Serie", "Beste Woche als Killer", "Beste Woche als Survivor"}
    assert empty["Sieg-Serie (Killer)"].value == "–"


def test_fastest_4k_takes_the_pages_time_and_names_the_killer(monkeypatch):
    """1.8.46: the record "Schnellste 4K" – the page's time in the match when it has one."""
    monkeypatch.setattr(time, "localtime", lambda t=None: time.gmtime(t))
    rs = [Round(t=_t(4, 20) + i * 1800, seconds=900, map_id="a", map=m, role="killer", killer=k)
          for i, (m, k) in enumerate((("Coal Tower", "nurse"), ("Badham", "huntress"), ("Ormond", "nurse")))]
    ms = [_killer_match(r.t, k) for r, k in zip(rs, (4, 4, 3))]
    ms[0].seconds, ms[1].seconds, ms[2].seconds = 0, 420, 300        # page time missing on the first: detected 15:00
    r, _m, seconds = records.fastest_four(list(zip(rs, ms)))
    assert (r.map, seconds) == ("Badham", 420)                      # the 3K is quicker but no 4K
    tiles = {t.title: t for t in records.tiles(rs, list(zip(rs, ms)), lambda k: k.title())}
    assert tiles["Schnellste 4K"].value == "07:00" and tiles["Schnellste 4K"].sub.startswith("Huntress · Badham ·")
    assert records.fastest_four([]) is None


def test_the_overlay_record_line_prefers_this_map_with_this_killer_and_names_a_streak():
    """1.38.28 (project review F2): the line under the timer counted the map over all killers; now map × killer
    first (own killer, or the lobby's as survivor) when it has enough results, the map alone otherwise; a current
    streak of two or more is named. Below the minimum: nothing."""
    t0 = _t(2, 10)
    rs = [Round(t=t0 + i * 1800, seconds=600, map_id="a", map="Coal Tower", role="killer",
                killer="nurse" if i % 2 == 0 else "wraith") for i in range(8)]
    ms = [_killer_match(r.t, k) for r, k in zip(rs, (4, 1, 4, 2, 4, 2, 4, 3))]       # nurse: 4,4,4,4 · wraith: 1,2,2,3
    pairs = list(zip(rs, ms))
    by_map = records.record_groups(pairs, lambda r: r.map_id)
    by_pair = records.record_groups(pairs, lambda r: (r.map_id, r.killer))
    name = lambda k: k.title()                                                   # noqa: E731
    assert records.record_line(by_map, by_pair, "a", "killer", "nurse", name) == "Ø 4.0 Kills · 4 Runden als Nurse · Sieg-Serie 4"
    assert records.record_line(by_map, by_pair, "a", "killer", "wraith", name) == "Ø 2.0 Kills · 4 Runden als Wraith"
    assert records.record_line(by_map, by_pair, "a", "killer", "", name) == "Ø 3.0 Kills · 8 Runden · Sieg-Serie 2"   # no killer known (4, 3 last: 3K+)
    assert records.record_line(by_map, by_pair, "a", "killer", "hag", name) == "Ø 3.0 Kills · 8 Runden · Sieg-Serie 2"   # none with her: the map
    assert records.record_line(by_map, by_pair, "a", "", "nurse", name).startswith("Ø 4.0 Kills")          # role from the map
    assert records.record_line(by_map, by_pair, "b", "killer", "nurse", name) == ""                        # never played there
    # survivor: escapes against this killer, the escape streak; fewer than min_rounds → the map
    sv = [Round(t=t0 + 90000 + i * 1800, seconds=600, map_id="a", map="Coal Tower", role="survivor", killer="nurse")
          for i in range(3)]
    sm = [_survivor_match(r.t, e) for r, e in zip(sv, (False, True, True))]
    by_map = records.record_groups(list(zip(sv, sm)), lambda r: r.map_id)
    by_pair = records.record_groups(list(zip(sv, sm)), lambda r: (r.map_id, r.killer))
    assert records.record_line(by_map, by_pair, "a", "survivor", "nurse", name) == "67% entkommen · 3 Runden gegen Nurse · Entkommen-Serie 2"
    assert records.record_line(by_map, by_pair, "a", "survivor", "nurse", name, min_rounds=4) == ""



def test_sessions_split_after_the_gap_and_sum_their_rounds():
    """1.38.47 (user's pick "Sitzungen als eigener Reiter"): records.session_rows – the same split as sessions()
    (more than SESSION_GAP from one round's end to the next start), newest first, with play time, roles, farming,
    Ø wait and – only from rounds tied to an official match – Ø kills, share escaped and bloodpoints."""
    h = 3600
    r1 = Round(_t(3), 600, "coal", "Coal Tower", role="killer", wait=60)
    r2 = Round(r1.t + 600 + records.SESSION_GAP, 600, "coal", "Coal Tower", role="survivor", wait=120)
    r3 = Round(r2.t + 3 * h, 900, "game", "The Game", role="killer", farming=True)
    r4 = Round(r3.t + 1200, 300, "game", "The Game", custom=True)
    m1, m2 = _killer_match(r1.t, 3), _survivor_match(r2.t, True)
    m1.bp, m2.bp = 20000, 15000
    rows = records.session_rows([r3, r1, r4, r2], {id(r1): m1, id(r2): m2})
    assert [len(s.rounds) for s in rows] == [2, 2]                        # newest first; the gap itself still joins
    new, old = rows
    assert new.start == r3.t and new.end == r4.t + 300 and new.play_s == 1200
    assert (new.killer, new.survivor, new.farming) == (1, 0, 1)           # the custom game counts no role
    assert new.kills is None and new.escaped is None and new.wait is None and new.bp_matches == 0
    assert old.start == r1.t and (old.killer, old.survivor) == (1, 1) and old.wait == 90
    assert old.kills == 3 and old.killer_matches == 1 and old.escaped == 1.0 and old.survivor_matches == 1
    assert old.bp == 35000 and old.bp_matches == 2
    split = records.session_rows([r1, Round(r1.t + 600 + records.SESSION_GAP + 1, 60, "coal", "Coal Tower")], {})
    assert len(split) == 2                                                # one second more: two sessions
    assert records.session_rows([], {}) == [] and records.session_tiles([]) == []
    tiles = records.session_tiles(rows)
    assert [t.title for t in tiles][:3] == ["Sitzungen", "Ø Runden je Sitzung", "Ø Dauer einer Sitzung"]
    assert tiles[0].value == "2" and tiles[1].value == "2.0"


def test_record_tiles_open_the_rounds_they_come_from():
    """1.38.54 (user: "mach das auch für die anderen Kacheln, wo es Sinn macht"): every record that comes from rounds
    carries their start times as its click target; streak_rounds = the first longest run, unknown results skipped."""
    assert records.streak_rounds([(5, True), (1, True), (2, None), (3, True), (4, False), (6, True)]) == [1, 3]
    assert records.streak_rounds([(1, False), (2, None)]) == []
    rs = [Round(_t(3, 20), 600, "coal", "Coal Tower", role="killer"),
          Round(_t(3, 20, 15), 900, "coal", "Coal Tower", role="killer"),
          Round(_t(4, 20), 1500, "game", "The Game", role="killer")]
    pairs = [(r, _killer_match(r.t, 4)) for r in rs]
    got = {t.title: t.open for t in records.tiles(rs, pairs)}
    ts = lambda *rounds: "rounds:" + ",".join(repr(float(r.t)) for r in rounds)   # noqa: E731
    assert got["Sieg-Serie (Killer)"] == ts(*rs)
    assert got["Meiste Runden an einem Tag"] == ts(rs[0], rs[1])
    assert got["Längste Sitzung"] == ts(rs[0], rs[1])
    assert got["Längste Runde"] == ts(rs[2]) and got["Schnellste 4K"] == ts(rs[0])
    assert got["Entkommen-Serie"] == "" and got["Beste Woche als Survivor"] == ""   # no survivor rounds: no target
    from fogscout import dashboard
    dash = {t.title: t.open for t in dashboard.tiles(rs, pairs)}
    assert dash["Runden"] == "tab:last" and dash["Ø Kills"] == "tab:last:killer"


def test_a_win_is_three_kills_or_an_escape_and_the_own_verdict_fills_in():
    """1.57.118 (user: "3K oder mehr"): a killer round counts as a win from WIN_KILLS kills; the own verdict
    (hotkey, Round.verdict) counts while the official data is missing – the official result wins over it."""
    assert records.won("killer", 3) is True and records.won("killer", 2) is False and records.won("killer") is None
    assert records.won("survivor", escaped=True) is True and records.won("", 4) is None
    r = Round(_t(5), 600, "a", "A", role="killer", killer="nurse", verdict="L")
    assert records.result(r) is False
    assert records.result(r, _killer_match(r.t, 3)) is True                     # official beats the verdict
    assert records.result(Round(_t(5), 600, "a", "A", verdict="x")) is None


def test_the_survivor_list_s_end_fills_in_after_the_page_and_the_own_verdict():
    """1.57.146: without a match from the stats page and without the user's own verdict the list's end is the
    round's result – never for a custom game, never against a match that has no result."""
    from fogscout import official
    from fogscout.history import Round
    def r(role, hud, **kw):
        return Round(1000.0, 600, "coal", "Coal Tower", role=role, hud=hud, **kw)
    three = {"dead": 0, "escaped": 1, "own": "hooked", "looks": 600}
    two = {"dead": 0, "escaped": 2, "own": "hooked", "looks": 600}
    assert records.result(r("killer", three)) is True and records.result(r("killer", two)) is False
    assert records.result(r("survivor", dict(three, own="injured"))) is True
    assert records.result(r("survivor", three)) is False
    assert records.result(r("killer", three, verdict="L")) is False                  # the own verdict wins
    assert records.result(r("killer", three, custom=True)) is None
    assert records.result(r("killer", None)) is None
    lost = official.Match(1000.0, "Coal Tower", role="survivor", status="SACRIFICED")
    assert records.result(r("survivor", dict(three, own="healthy")), lost) is False  # the page wins
    assert records.result(r("killer", three), official.Match(1000.0, "Coal Tower", role="killer")) is None


def test_the_streak_of_a_killer_and_as_survivor_counts_official_and_own_results():
    rs = [Round(_t(6, 10) + i * 1800, 600, "a", "A", role="killer", killer="nurse") for i in range(5)]
    rs.append(Round(_t(6, 20), 600, "a", "A", role="killer", killer="hag"))
    rs.append(Round(_t(6, 21), 600, "a", "A", role="survivor", verdict="W"))
    off = {id(rs[0]): _killer_match(rs[0].t, 4), id(rs[1]): _killer_match(rs[1].t, 3),
           id(rs[2]): _killer_match(rs[2].t, 1), id(rs[3]): _killer_match(rs[3].t, 3),
           id(rs[5]): _killer_match(rs[5].t, 4)}
    rs[4].verdict = "W"                                                           # no official data yet
    s = records.role_streak(rs, off, "killer", "nurse")
    assert (s.best, s.current, s.rounds) == (2, 2, 5)
    name = lambda k: k.title()                                                   # noqa: E731
    assert records.streak_text(rs, off, "killer", "nurse", name) == "Nurse: Serie 2 · Rekord 2"
    assert records.streak_text(rs, off, "survivor") == "Survivor: Serie 1 · Rekord 1"
    assert records.streak_text(rs, off, "killer", "") == "" == records.streak_text(rs, off, "killer", "trapper")
    assert records.killer_bests(rs, off) == [("nurse", 2, 2), ("hag", 1, 1)]
    tiles = {t.title: t for t in records.tiles(rs, [(r, off[id(r)]) for r in rs if id(r) in off], name)}
    assert tiles["Beste Serie mit einem Killer"].value == "2" and tiles["Beste Serie mit einem Killer"].sub.startswith("Nurse")


def test_the_overview_shows_the_win_and_the_escape_streak_of_the_selection():
    """1.57.154 (user: "Streak feld einfügen im dashboard … nach Killer sortieren und sehen was die längste Streak
    war", "Streak soll es auch für Survivor Escapes geben"): the overview's tiles follow the filters – with a killer
    filter they are that killer's streak; the escapes count as survivor; the own verdict fills in."""
    from fogscout import dashboard
    nurse = [Round(_t(6, 10) + i * 1800, 600, "a", "A", role="killer", killer="nurse") for i in range(5)]
    hag = [Round(_t(7, 10) + i * 1800, 600, "a", "A", role="killer", killer="hag") for i in range(3)]
    surv = [Round(_t(8, 10) + i * 1800, 600, "a", "A", role="survivor") for i in range(6)]
    off = {}
    for r, k in zip(nurse, (4, 3, 1, 3, 4)):
        off[id(r)] = _killer_match(r.t, k)
    for r in hag:
        off[id(r)] = _killer_match(r.t, 4)                                     # three wins after Nurse's two
    for r, e in zip(surv, (True, True, True, False, True, None)):
        if e is not None:
            off[id(r)] = _survivor_match(r.t, e)
    surv[5].verdict = "W"                                                     # no page data: the own verdict
    rounds = nurse + hag + surv
    pairs = [(r, off[id(r)]) for r in rounds if id(r) in off]
    tiles = {t.title: t for t in dashboard.tiles(rounds, pairs)}
    win, esc = tiles["Sieg-Serie (Killer)"], tiles["Entkommen-Serie"]
    assert (win.value, esc.value) == ("5", "3")                     # 3K, 4K (Nurse) then three 4K (Hag) in a row
    assert win.sub.startswith("aktuell 5") and esc.sub.startswith("aktuell 2") and "6 Runden" in esc.sub
    assert win.open == records.rounds_target([r.t for r in nurse[3:] + hag])
    only = [(r, m) for r, m in pairs if r in nurse]                          # the filter "Killer: Nurse"
    tiles = {t.title: t for t in dashboard.tiles(nurse, only)}
    assert tiles["Sieg-Serie (Killer)"].value == "2" and "Entkommen-Serie" not in tiles
    titles = [t.title for t in dashboard.tiles(rounds, pairs)]
    assert titles.index("Sieg-Serie (Killer)") == titles.index("Entkommen") + 1
    assert records.selection_tiles([Round(_t(6), 600, "a", "A", role="killer", killer="nurse")], {}) == []
    bots = Round(_t(9), 600, "a", "A", role="killer", killer="nurse", custom=True, verdict="W")
    assert records.selection_tiles([bots], {}) == []                         # a custom game makes no streak


def test_every_killer_has_its_own_streak_for_the_killer_table():
    """1.57.154 (user: "bei jedem Killer wie weit man gekommen ist mit dem Streak"): best and current run of wins
    (3K or more) per killer; a killer with no result has a streak of no rounds."""
    rs = [Round(_t(6, 10) + i * 1800, 600, "a", "A", role="killer", killer="nurse") for i in range(4)]
    rs += [Round(_t(7, 10), 600, "a", "A", role="killer", killer="hag"),
           Round(_t(7, 11), 600, "a", "A", role="survivor", killer="hag")]
    off = {id(r): _killer_match(r.t, k) for r, k in zip(rs, (4, 4, 0, 3))}
    runs = records.killer_streaks(rs, off)
    assert list(runs) == ["hag", "nurse"]
    assert (runs["nurse"].best, runs["nurse"].current, runs["nurse"].rounds) == (2, 1, 4)
    assert runs["hag"].rounds == 0
    assert records.killer_bests(rs, off) == [("nurse", 2, 1)]


@pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
def test_the_app_counts_the_hotkeys_verdict_and_shows_the_killers_streak(tmp_path):
    """1.57.118: "Runde gewonnen" marks the last stored round; with overlay.show_streak the line under the timer
    names the killer's streak – from the verdict while no official data exists."""
    import json
    from fogscout import history
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "overlay": {"show_streak": True}}),
                                            encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app._hotkey("streak_win")                                  # nothing stored yet: only a log line
        path = app._hist_path()
        for i in range(2):
            history.append(path, Round(time.time() - 4000 + i * 1000, 600, "shattered-square", "Shattered Square",
                                       role="killer", killer="The Nurse"))
            app._hotkey("streak_win")
        assert [r.verdict for r in history.load(path)] == ["W", "W"]
        app.show_map("shattered-square", 1, "auto")
        app._hist = {"t": time.time(), "map_id": "shattered-square", "role": "killer", "killer": "The Nurse"}
        app._update_record()
        assert "2" in app.overlay._raw["record"] and "Rekord 2" in app.overlay._raw["record"]
        app._hotkey("streak_loss")
        assert history.load(path)[-1].verdict == "L"
    finally:
        app._hist = None
        app.quit()


@pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
def test_the_buttons_of_the_marked_rounds_set_and_clear_the_own_result_and_find_the_recording(tmp_path):
    """1.57.131 (analysis: the own result was a hotkey without a default key): "Gewonnen"/"Verloren" act on the
    marked rounds, a second click clears, the column "Ergebnis" says it is by hand; "Aufnahme abspielen" only with
    one marked round that has a recording; the farming partners as buttons."""
    import json
    from fogscout import history
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        path = app._hist_path()
        now = time.time()
        for i in range(3):
            history.append(path, Round(now - 9000 + i * 1000, 600, "shattered-square", "Shattered Square",
                                       role="killer", killer="The Nurse"))
        app._stats_select("Letzte Runden")
        app._stats_render()
        t = app.stats_last
        rows = t.get_children()
        t.selection_set(rows[:2])
        app._stats_role_buttons()
        won = next(b for b in app.stats_role_btns if b.cget("text") == "Gewonnen")
        assert won.instate(["!disabled"]) and app.stats_play_btn.instate(["disabled"])      # two rows: no player
        won.invoke()
        assert sorted(r.verdict or "-" for r in history.load(path)) == ["-", "W", "W"]
        assert "Sieg (von Hand)" in [t.item(i, "values")[5] for i in t.get_children()]
        t.selection_set([i for i in t.get_children() if t.item(i, "values")[5] == "Sieg (von Hand)"])
        won.invoke()                                                    # every marked one is a win: cleared
        assert [r.verdict for r in history.load(path)] == [None, None, None]
        app._stats_last_menu_act("lost")
        assert sorted(r.verdict or "-" for r in history.load(path)) == ["-", "L", "L"]
        app._recording_for = lambda when: "/x.mkv"                      # one marked round with a recording
        t.selection_set(t.get_children()[:1])
        app._stats_role_buttons()
        assert app.stats_play_btn.instate(["!disabled"])
        app.settings.set("farming_opponents", [])
        app._stats_opp_selected = lambda: ["Meg Thomas"]
        app._stats_opp_buttons()
        assert app.stats_opp_on_btn.instate(["!disabled"]) and app.stats_opp_off_btn.instate(["disabled"])
        app.stats_opp_on_btn.invoke()
        assert app.settings.get("farming_opponents") == ["Meg Thomas"]
        assert app.stats_opp_on_btn.instate(["disabled"]) and app.stats_opp_off_btn.instate(["!disabled"])
        app.stats_opp_off_btn.invoke()
        assert app.settings.get("farming_opponents") == []
    finally:
        app.quit()


@pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
def test_last_rounds_show_the_list_s_result_marked_until_the_page_has_one(tmp_path):
    """1.57.146: a round without a match from the stats page shows what the survivor list said at its end –
    marked "laut Liste"; the own verdict goes first, a round without a reading shows nothing."""
    import json
    from fogscout import history
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        path = app._hist_path()
        now = time.time()
        hud = {"dead": 0, "escaped": 1, "own": "hooked", "looks": 600}
        for i, kw in enumerate((dict(role="killer", killer="The Nurse", hud=hud),
                                dict(role="survivor", hud=dict(hud, own="injured")),
                                dict(role="survivor", hud=hud),
                                dict(role="killer", killer="The Nurse", hud=hud, verdict="L"),
                                dict(role="killer", killer="The Nurse"))):
            history.append(path, Round(now - 9000 + i * 1000, 600, "shattered-square", "Shattered Square", **kw))
        app._stats_select("Letzte Runden")
        app._stats_render()
        t = app.stats_last
        shown = [t.item(i, "values")[5] for i in t.get_children()]                 # newest first
        assert shown == ["–", "Niederlage (von Hand)", "tot (laut Liste)", "entkommen (laut Liste)",
                         "3K (laut Liste)"]
    finally:
        app.quit()


def test_farming_neither_extends_nor_breaks_a_streak_in_the_statistics():
    """1.57.204 (user: "Beim Streak in fog scout zählt da farming auch zum streak?" – "Ja, nie mitzählen"): the
    overview's tiles, the killers' table and the records count as the overlay does."""
    def rnd(t, role, verdict, farming=False):
        return Round(t, 900, "game", "The Game", role=role, killer="Nurse" if role == "killer" else "",
                     verdict=verdict, farming=farming)
    rounds = []
    for role in ("killer", "survivor"):
        t = len(rounds) * 2000.0
        rounds += [rnd(t + 1000, role, "W"), rnd(t + 2000, role, "L", farming=True), rnd(t + 3000, role, "W"),
                   rnd(t + 4000, role, "W", farming=True)]
    assert [(x.value, x.sub.split(" · ")[0]) for x in records.selection_tiles(rounds, {})] == [("2", "aktuell 2")] * 2
    run = records.killer_streaks(rounds, {})["Nurse"]
    assert (run.best, run.current, run.rounds) == (2, 2, 2)
    assert records.killer_streaks([rounds[1]], {})["Nurse"].rounds == 0
