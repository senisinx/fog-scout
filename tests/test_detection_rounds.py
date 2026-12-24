"""1.57.192: detection and rounds – each of these failed before."""
import json
import os
import time
import types

from fogscout import history
from fogscout.app_stats import StatsTab
from fogscout.roundtimer import RoundTimer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _Rec:
    def __init__(self):
        self.cmds = []

    def stop_round(self, **meta):
        self.cmds.append(("stop", meta))

    def relabel(self, **meta):
        self.cmds.append(("relabel", meta))


def _app(tmp_path, started, queue=None):
    app = types.SimpleNamespace(
        _hist={"t": started, "map_id": "coal-tower", "map": "Coal Tower I", "source": "auto", "pings": [40.0]},
        _queue=queue or {"state": "idle"}, _sysrec=None, recorder=_Rec(), logs=[],
        bloodpoints=types.SimpleNamespace(round_ended=lambda t, counts=True: None),
        _hist_path=lambda: str(tmp_path / "rounds.jsonl"))
    app._log = lambda text, cat: app.logs.append(text)
    app._report_once = lambda key, text: app.logs.append(text)
    app._inputs_round_end = lambda: None
    app._game_round_end = lambda rec=None: None
    for name in ("_hist_stale", "_hist_drop", "_hist_follow", "_hist_write", "_hist_retry", "_hist_quit"):
        setattr(app, name, getattr(StatsTab, name).__get__(app))
    return app


def test_a_lobby_after_the_round_began_means_its_end_was_missed(tmp_path):
    now = time.time()
    lobby = types.SimpleNamespace(t=now - 30)
    app = _app(tmp_path, now - 600, {"state": "lobby", "found": lobby})
    assert app._hist_stale("ormond", "manual", now) and app._hist_stale("coal-tower", "scan", now)
    assert not app._hist_stale("ormond", "auto", now)            # a detection opens its round itself (_hist_open)
    app = _app(tmp_path, now - 600, {"state": "search", "since": now - 120})
    assert app._hist_stale("coal-tower", "manual", now)
    app = _app(tmp_path, now - 20, {"state": "lobby", "found": types.SimpleNamespace(t=now - 300)})
    assert not app._hist_stale("ormond", "manual", now)          # the lobby before this round: it is this round


def test_a_correction_of_the_map_stays_the_same_round(tmp_path):
    now = time.time()
    app = _app(tmp_path, now - 600)
    assert not app._hist_stale("ormond", "manual", now)          # picked by hand, no lobby since: a correction
    app = _app(tmp_path, now - RoundTimer.RESTART + 5)
    assert not app._hist_stale("ormond", "scan", now)            # a scan early in the round: the same round
    app = _app(tmp_path, now - 600)
    assert not app._hist_stale("coal-tower", "scan", now)        # the same map found again
    assert app._hist_stale("ormond", "scan", now)                # an old round, another map: a new round
    app._hist_follow("ormond", "Ormond")
    assert app._hist["map"] == "Ormond" and app.recorder.cmds == [("relabel", {"map_id": "ormond", "label": "Ormond"})]


def test_a_missed_round_is_kept_as_lost_and_its_recording_stops(tmp_path):
    now = time.time()
    app = _app(tmp_path, now - 600, {"state": "lobby", "found": types.SimpleNamespace(t=now - 30)})
    app._hist_drop()
    assert app._hist is None and app.recorder.cmds[0][0] == "stop"
    (line,) = (tmp_path / "rounds.jsonl").read_text(encoding="utf-8").splitlines()
    rec = json.loads(line)
    assert rec["lost"] and rec["map"] == "Coal Tower I" and rec["reason"] == "next" and rec["ping"] == 40.0
    assert history.load(str(tmp_path / "rounds.jsonl")) == []          # not counted


def test_show_map_drops_a_stale_round_before_it_follows_and_the_scan_opens_a_new_one():
    src = open(os.path.join(ROOT, "fogscout", "app.py"), encoding="utf-8").read()
    show = src[src.index("    def show_map("):src.index("\n    def ", src.index("    def show_map(") + 10)]
    assert show.index("self._hist_stale(map_id, source)") < show.index("self._hist_drop()") < show.index("self._hist_follow(")
    assert "elif prev is not None:" in show
    scan = src[src.index("    def _scan_result("):src.index("\n    def ", src.index("    def _scan_result(") + 10)]
    assert scan.index('self.show_map(h.map_id, h.variant, "scan"') < scan.index("if self._hist is None:")


def _locked(monkeypatch, times):
    real, left = history._append_line, [times]

    def append(path, line):
        if left[0] > 0:
            left[0] -= 1
            raise PermissionError(13, "locked by another program")
        real(path, line)
    monkeypatch.setattr(history, "_append_line", append)


def test_a_round_that_cannot_be_written_is_kept_and_written_once_later(tmp_path, monkeypatch):
    path = str(tmp_path / "rounds.jsonl")
    app = _app(tmp_path, time.time() - 600)
    _locked(monkeypatch, 1)
    rnd = history.Round(t=time.time() - 900, seconds=600.0, map_id="ormond", map="Ormond")
    assert not app._hist_write(rnd.t, False, lambda: history.append(path, rnd))
    assert history.load(path) == [] and len(app._hist_unsaved) == 1
    app._hist_retry()
    app._hist_retry()                                             # nothing twice
    assert [r.map for r in history.load(path)] == ["Ormond"] and app._hist_unsaved == []


def test_a_write_that_reached_the_file_is_not_repeated(tmp_path):
    path = str(tmp_path / "rounds.jsonl")
    app = _app(tmp_path, time.time() - 600)
    rnd = history.Round(t=time.time() - 900, seconds=600.0, map_id="ormond", map="Ormond")
    history.append(path, rnd)
    app._hist_unsaved = [(rnd.t, False, lambda: history.append(path, rnd))]
    app._hist_retry()
    assert len(history.load(path)) == 1


def test_quitting_with_a_locked_file_does_not_raise_and_tries_the_kept_rounds(tmp_path, monkeypatch):
    path = str(tmp_path / "rounds.jsonl")
    app = _app(tmp_path, time.time() - 600)
    _locked(monkeypatch, 1)
    app._hist_quit()                                              # raised out of quitting before
    assert app._hist is None and len(app._hist_unsaved) == 1
    app._hist_retry()
    (line,) = open(path, encoding="utf-8").read().splitlines()
    assert json.loads(line)["reason"] == "quit"


def test_the_main_screen_is_windows_own_not_the_first_listed():
    from fogscout.capture import primary_rect
    monitors = [{"left": -1920, "top": 0, "width": 5360, "height": 1440},
                {"left": -1920, "top": 0, "width": 1920, "height": 1080},
                {"left": 0, "top": 0, "width": 3440, "height": 1440, "is_primary": True}]
    assert primary_rect((3440, 1440), monitors) == (0, 0, 3440, 1440)
    assert primary_rect(None, monitors) == (0, 0, 3440, 1440)          # mss' mark when Windows gave nothing
    assert primary_rect(None, monitors[:2]) == (-1920, 0, 1920, 1080)  # no mark (mss < 10.2): the first
    assert primary_rect((0, 0), monitors[:1]) == (-1920, 0, 5360, 1440)
