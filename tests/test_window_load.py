"""1.57.111 (optimisation, package 1): confirmed errors and work done twice or for a page nobody sees. The methods are
called on small stand-ins, so these tests run on Windows too (the whole app is not started there)."""
import ast
import os
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import obsrec  # noqa: E402
from fogscout.detector import EndObservation  # noqa: E402

PACKAGE = os.path.join(os.path.dirname(__file__), "..", "fogscout")


# ---------------------------------------------------------------- YouTube link (YT-1)
@pytest.mark.parametrize("item", ["clip", "recording"])
def test_the_youtube_link_is_saved_and_its_event_arrives(tmp_path, item):
    """The event's field ``kind`` collided with the first parameter of App's callback: the link was saved, then a
    TypeError – no event, and a false error after every upload."""
    folder = str(tmp_path)
    if item == "clip":
        cdir = obsrec.clips_dir(folder)
        os.makedirs(cdir, exist_ok=True)
        obsrec.save_clips(cdir, [obsrec.Clip(file="a.mp4", t=1.0)])
        rel = f"{obsrec.CLIPS_DIR}/a.mp4"
    else:
        obsrec.save_index(folder, [obsrec.Recording(t=1.0, file="a.mkv")])
        rel = "a.mkv"
    posted = []
    r = obsrec.Recorder(lambda kind, **d: posted.append((kind, d)))        # the signature App.__init__ uses
    r.cfg = obsrec.Config(on=True, folder=folder)
    r._set_link(item, rel, "abc123")
    saved = obsrec.load_clips(obsrec.clips_dir(folder)) if item == "clip" else obsrec.load_index(folder)
    assert [x.yt for x in saved] == ["abc123"]
    assert posted == [("changed", {"what": "link", "file": rel, "item": item, "id": "abc123"})]


# ---------------------------------------------------------------- pages nobody sees (REC-2, REC-3)
def test_statistics_never_render_the_recordings_page_themselves():
    """„Farming ausblenden“ & co. rendered the hidden recordings page (a look at every file on its drive)."""
    with open(os.path.join(PACKAGE, "app_stats.py"), encoding="utf-8") as fh:
        tree = ast.parse(fh.read())
    calls = [n.lineno for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "_rec_render"]
    assert calls == []


@pytest.mark.parametrize("page, visible, minimized, at_once", [
    ("rec", True, False, True),             # on display: its own box follows at once (CI found it a tick late)
    ("stats", True, False, False), ("rec", False, False, False), ("rec", True, True, False)])
def test_switching_farming_renders_the_recordings_only_on_display(page, visible, minimized, at_once):
    from fogscout.app_recordings import RecordingsTab
    from fogscout.app_stats import StatsTab
    done = []
    s = SimpleNamespace(_rec_dirty=False, tab_recordings="rec", nb=SimpleNamespace(select=lambda: page),
                        qt=SimpleNamespace(isVisible=lambda: visible, isMinimized=lambda: minimized),
                        _farming_set=lambda on: done.append(on), _stats_render=lambda: done.append("stats"),
                        _rec_render=lambda force=False: done.append("rec"))
    s._rec_on_display = lambda: RecordingsTab._rec_on_display(s)
    s._rec_stale = lambda: RecordingsTab._rec_stale(s)
    StatsTab._farming_switch(s, SimpleNamespace(get=lambda: True))
    assert done == [True, "stats"] + (["rec"] if at_once else []) and s._rec_dirty


@pytest.mark.parametrize("there", [False, True])
def test_showing_a_rounds_recording_renders_the_page_once(there):
    from fogscout.app_recordings import RecordingsTab
    renders, marked = [], []
    s = SimpleNamespace(tab_recordings="rec")

    class Pages:
        now = "rec" if there else "stats"

        def select(self, tab=None):
            if tab is None:
                return self.now
            if str(tab) != self.now:
                self.now = str(tab)
                s._rec_render()                                            # App._tab_changed

    s.nb = Pages()
    s._rec_render = lambda force=False: renders.append(1)
    # the window's "page" event, handled later: renders only when the model shows another page
    s.qt = SimpleNamespace(show_page=lambda key: s.nb.select("rec"))
    s.rec_nb = SimpleNamespace(tabs=lambda: ["rounds"], select=lambda tab: None)
    s.rec_table = SimpleNamespace(exists=lambda i: True, selection_set=marked.append, see=lambda i: None)
    s._rec_buttons = lambda: None
    assert RecordingsTab._show_round_recording(s, 5.0)
    assert renders == [1] and marked == ["5.0"]


# ---------------------------------------------------------------- clips (REC-4, REC-5)
def test_choosing_a_clip_tile_never_asks_for_the_folder():
    from fogscout.app_recordings import RecordingsTab
    marked = []
    s = SimpleNamespace(_clip_files={"C:/r/Clips/a.mp4": "a.mp4"}, _clip_rows={"a.mp4": object()},
                        clip_table=SimpleNamespace(exists=lambda f: True, selection_set=marked.append),
                        _clip_buttons=lambda: None, _qt_refresh=lambda: None,
                        _clip_path=lambda c: pytest.fail("the folder was looked up for every clip"))
    RecordingsTab._clip_tile_picked(s, ["C:/r/Clips/a.mp4", "C:/r/Clips/gone.mp4"])
    RecordingsTab._clip_tile_picked(s, None)
    assert marked == [["a.mp4"], []]


def test_a_clip_whose_drive_is_gone_gets_a_message_instead_of_an_error():
    from fogscout.app_recordings import RecordingsTab
    logs = []
    s = SimpleNamespace(recorder=SimpleNamespace(folder=lambda: None), _log=lambda text, cat="": logs.append(cat),
                        _rec_index=lambda folder: pytest.fail("no folder, no index"))
    assert RecordingsTab._clip_source(s, obsrec.Clip(file="a.mp4", t=1.0)) is None
    assert logs == ["Fehler"]
    seen = []
    s.recorder.folder = lambda: "R:/rec"
    s._rec_index = lambda folder: seen.append(folder) or ([], {})
    assert RecordingsTab._clip_source(s, obsrec.Clip(file="a.mp4", t=1.0, label="Coal Tower")).label == "Coal Tower"
    assert seen == ["R:/rec"]


# ---------------------------------------------------------------- maps search (M-2)
def test_a_search_refreshes_the_window_once():
    from fogscout.app_qt import QtShell
    calls = []
    known = []
    s = SimpleNamespace(_fill_list=lambda: None, _qt_refresh=lambda force=False: calls.append(force),
                        qt=SimpleNamespace(maps=SimpleNamespace(search_known=known.append)))
    QtShell._qt_event(s, "search", "coal")
    assert known == ["coal"] and calls == [True] and s._qt_search == "coal" and s._qt_maps_rev == 1


# ---------------------------------------------------------------- charts (O-6)
def test_the_charts_follow_a_replaced_join_even_with_the_same_id(monkeypatch):
    """The key held id(j) without j itself: a new join may get the old one's id."""
    from fogscout import app_charts
    monkeypatch.setattr(app_charts, "id", lambda x: 1, raising=False)
    joined = [SimpleNamespace(rounds=[], off={})]
    s = SimpleNamespace(_joined=lambda: joined[0], _hist=None, _charts_role=lambda: "", _charts_cache=None)
    first = app_charts.ChartsCard._charts_from_history(s, 1_800_000_000.0)
    assert app_charts.ChartsCard._charts_from_history(s, 1_800_000_001.0) is first
    joined[0] = SimpleNamespace(rounds=[], off={})
    assert app_charts.ChartsCard._charts_from_history(s, 1_800_000_002.0) is not first


# ---------------------------------------------------------------- round-end looks in the log (L1)
def test_the_round_end_log_keeps_events_and_changes_not_every_look():
    from fogscout.detector import OutOfMatchWatcher
    from fogscout.matchend import LookLog
    assert LookLog.CONTINUE_NEAR == OutOfMatchWatcher.CONTINUE_OK
    log = LookLog()
    moving = lambda fit=None: EndObservation(loading=True, continue_fit=fit)          # noqa: E731
    assert log.wants(0.0, moving(), [], True, False)                                   # the first look
    assert not any(log.wants(float(t), moving(-9.0 - t / 10), [], True, False) for t in range(1, 30))
    assert log.wants(30.0, moving(), [], True, False)                                  # a summary
    assert log.wants(31.0, EndObservation(loading=True, static=True, dark=True), [], True, False)
    assert log.wants(32.0, EndObservation(loading=True, static=True, dark=True), [], True, True)      # the pointer
    assert log.wants(33.0, EndObservation(loading=True, static=True, dark=True), [], False, True)     # foreground
    assert log.wants(34.0, EndObservation(continue_fit=-0.5), [], False, True)         # CONTINUE is near
    found = EndObservation(continue_fit=-0.5, reason="Ergebnisbildschirm")
    assert all(log.wants(35.0 + i, found, [], False, True) for i in range(3))          # every cue
    assert log.wants(38.0, None, [("match_end", "x")], False, True)                    # an event without a picture
    assert not log.wants(99.0, None, [], False, True)
