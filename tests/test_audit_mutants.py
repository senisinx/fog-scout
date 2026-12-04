"""1.57.71 (deep review 1.57.67, TEST-03): 15 of 56 one-line faults in critical logic went unnoticed by the suite.
One test each for the ones that matter most – every test here fails with the fault the report names."""
import hashlib
import json
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fogscout import config, hostsedit, official, relupdate  # noqa: E402
from test_relupdate import SETUP, FakeGitHub, _release  # noqa: E402


def test_a_release_asset_of_another_tag_is_refused():
    """Mutant: parse_release checked only the prefix of the download URL. An asset of this repository but of another
    release (an older, maybe vulnerable build) must not pass for this one."""
    data = _release(build=42)
    for a in data["assets"]:
        a["browser_download_url"] = a["browser_download_url"].replace("build-42/", "build-41/")
    with pytest.raises(ValueError):
        relupdate.parse_release(data)
    assert relupdate.parse_release(_release(build=42)).tag == "build-42"


def test_a_download_bigger_than_the_release_says_is_refused(tmp_path):
    """Mutant: the size check of the download removed. The checksum alone does not catch it when the checksum
    itself names the bigger file – the size from the release must hold too."""
    big = SETUP + b"appended"
    digest = hashlib.sha256(big).hexdigest()
    data = _release()
    data["assets"][0]["digest"] = "sha256:" + digest                    # size still says len(SETUP)
    rel = relupdate.parse_release(data)
    gh = FakeGitHub(release=data, setup=big, sha_text=f"{digest}  FogScout-Setup-1.33.exe\n")
    with pytest.raises((OSError, ValueError)):
        relupdate.download(rel, str(tmp_path), opener=gh)
    folder = os.path.join(str(tmp_path), relupdate.UPDATE_DIR)
    assert not os.path.exists(os.path.join(folder, "FogScout-Setup-1.33.exe"))


def test_a_hosts_line_with_a_managed_and_a_foreign_name_is_not_ours():
    """Mutant: _ours with any() instead of all(). After a begin marker without its end marker, a line that names a
    managed server and the user's own name belongs to the user – deleting it with our section loses their entry."""
    managed = hostsedit.MANAGED[0]
    text = hostsedit.BEGIN + "\r\n0.0.0.0 " + managed + " printer.local\r\n127.0.0.1 localhost\r\n"
    out = hostsedit.build(text, [], remove_foreign=False)
    assert "printer.local" in out and "localhost" in out
    assert not hostsedit._ours("0.0.0.0 " + managed + " printer.local") and hostsedit._ours("0.0.0.0 " + managed)


def test_a_settings_version_of_true_runs_no_migration_again(tmp_path):
    """Mutant: the bool guard of config._version removed – True counted as version 1 and every migration ran again
    (the pre-roll and the join of recordings switched off, the record row hidden …)."""
    p = tmp_path / "settings.json"
    p.write_text(json.dumps({"settings_version": True, "rec_pre": True, "rec_merge": True}), encoding="utf-8")
    s = config.Settings(str(p))
    assert s["rec_pre"] is True and s["rec_merge"] is True and s["settings_version"] == config.SETTINGS_VERSION


def test_of_two_official_matches_the_one_at_the_usual_offset_is_tied():
    """Mutant: official.link ranked by abs(offset) instead of abs(offset - LINK_TYPICAL). The banner shows about
    LINK_TYPICAL seconds after the match started – of two candidates on the same map that one is the round's."""
    banner = 1_780_000_000.0
    rnd = SimpleNamespace(t=banner, map_id="coal-tower")
    near = SimpleNamespace(t=banner - 5, map="Coal Tower")
    usual = SimpleNamespace(t=banner - official.LINK_TYPICAL, map="Coal Tower")
    tied, other = official.link([rnd], [near, usual], lambda name: "coal-tower")
    assert tied[0] is usual and other == []


# ------------------------------------------------------------------ audit 1.57.153 (mutation run on matchend, roundtimer,
# layoutmem with their own test files: 20/30, 6/8 and 14/30 one-line faults noticed). One test per fault that matters.
from fogscout import layoutmem  # noqa: E402
from fogscout.matchend import MatchEndTracker, Signals  # noqa: E402
from fogscout.roundtimer import RoundTimer  # noqa: E402


def _tracker(source="auto"):
    tr = MatchEndTracker()
    tr.cursor_proven = True
    tr.reset(1, source, 0.0)
    return tr


def _feed(tr, t0, t1, step=0.2, **kw):
    """Signals every ``step`` seconds from t0 (exclusive) to t1 (inclusive); returns (events, [(t, event)])."""
    out, t = [], t0
    while t < t1 - 1e-9:
        t = round(t + step, 3)
        for e in tr.update(Signals(t=t, **kw)):
            out.append((t, e))
    return [e for _t, e in out], out


def test_a_short_gap_of_the_dbd_window_does_not_end_the_round():
    """Mutant: ``if self.armed and gone > GAME_GONE`` → ``or`` – an armed round ended the moment DBD's window was
    not found for one tick (a frame between two window lists, alt-tab to a full-screen app)."""
    tr = _tracker()
    _feed(tr, 0.0, 30.0, cursor=False)
    ev, _ = _feed(tr, 30.0, 32.0, game=False, foreground=False)        # 2 s < GAME_GONE
    assert ev == [] and not tr.ended
    ev, _ = _feed(tr, 32.0, 40.0, cursor=False)                         # back: the round goes on
    assert ev == [] and not tr.ended
    ev, at = _feed(tr, 40.0, 45.0, game=False, foreground=False)        # really gone
    assert ev == [("match_end", "DBD wurde geschlossen")] and tr.end_t == 40.2     # the end counts from the first miss
    assert at[0][0] > 40.0 + MatchEndTracker.GAME_GONE


def test_a_hand_picked_map_that_is_not_armed_never_ends_on_a_missing_window():
    tr = _tracker(source="manual")
    _feed(tr, 0.0, 1.0, cursor=True)                                    # DBD seen, a menu (not armed)
    ev, _ = _feed(tr, 1.0, 20.0, game=False, foreground=False)
    assert ("match_end", "DBD wurde geschlossen") not in ev and not tr.ended


def test_a_pointer_seen_in_exactly_half_of_the_banner_looks_stays_trusted():
    """Mutant: ``banner_cursor > 0.5 * samples`` → ``>=`` – a pointer flickering in half of the looks switched the
    pointer cue off for the match (the menu pause then never worked)."""
    tr = _tracker()
    ev = []
    for i, cursor in enumerate((False, True, False, True, False, True)):
        ev += tr.update(Signals(t=1.0 + i * 0.2, banner=True, cursor=cursor))
    assert ("cursor_unreliable",) not in ev and tr.cursor_ok
    for i in range(3):                                                  # mostly visible: switched off
        ev += tr.update(Signals(t=3.0 + i * 0.2, banner=True, cursor=True))
    assert ("cursor_unreliable",) in ev and not tr.cursor_ok


def test_a_stalled_tick_counts_at_most_two_seconds_of_menu_time():
    """Mutant: the clamp ``min(2.0, …)`` raised – a detection that stalled (sleep, a hung capture) counted the whole
    gap as "menu open" and the 60-s menu latch ended a round the player was still in."""
    tr = _tracker()
    _feed(tr, 0.0, 10.0, cursor=False)
    ev, _ = _feed(tr, 10.0, 13.0, cursor=True)
    assert ev == [("menu", True)]
    t, ended_after = 13.0, None
    for n in range(1, 40):                                              # one tick every 30 s
        t += 30.0
        if tr.update(Signals(t=t, cursor=True)):
            ended_after = n
            break
    assert ended_after is not None and ended_after >= 28                # ≈ (60 − 3) / 2 ticks, not 57 / 30


def test_the_documented_delays_hold_to_the_tick():
    """ARM_QUIET (hand-picked map) and SOFT_DELAY (pointer → menu) are "at least this long", inclusive."""
    tr = _tracker(source="manual")
    _ev, at = _feed(tr, 0.0, 25.0, step=0.5, cursor=False)
    assert at[0] == (MatchEndTracker.ARM_QUIET, ("armed",))
    tr = _tracker()
    _feed(tr, 0.0, 10.0, step=0.5, cursor=False)
    _ev, at = _feed(tr, 10.0, 15.0, step=0.5, cursor=True)
    assert at[0] == (10.5 + MatchEndTracker.SOFT_DELAY, ("menu", True))


def test_the_round_timer_restarts_only_after_its_restart_time():
    """Mutants: ``t - start < RESTART`` → ``<=``, and RESTART doubled – the same banner read twice must not restart
    the round, a new one after 90 s must."""
    rt = RoundTimer()
    assert rt.detected(100.0) and rt.start_t == 100.0
    assert not rt.detected(100.0 + RoundTimer.RESTART - 0.1)
    assert rt.detected(100.0 + RoundTimer.RESTART) and rt.start_t == 100.0 + RoundTimer.RESTART
    assert rt.detected(rt.start_t + 120.0)                              # a real new round 2 min later restarts
    rt.stop(600.0)
    assert rt.detected(601.0) and rt.running                            # stopped: any banner starts anew


def test_one_drag_is_one_undo_step_two_drags_are_two():
    """Mutants: GESTURE_GAP changed, the "same state" check flipped – a drag must undo in one step, a pause of
    GESTURE_GAP makes the next change its own step, an unchanged layout adds none."""
    u = layoutmem.UndoStack()
    a, b, c = {"x": 1}, {"x": 2}, {"x": 3}
    for t in (0.0, 0.25, 0.5):                                          # one drag
        u.mark(a, t)
    assert len(u) == 1
    u.mark(b, 1.5)                                                      # 1.0 s pause (≥ GESTURE_GAP 0.8): a step
    u.mark(b, 3.0)                                                      # the same layout again: nothing new
    u.mark(c, 3.5)                                                      # 0.5 s later: part of that gesture
    assert len(u) == 2
    u.mark(c, 5.0)
    assert len(u) == 3
    assert u.undo(c) == b and u.undo(b) == a and u.undo(a) is None
