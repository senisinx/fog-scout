"""1.8.31: the overlay tick's steps timed for the diagnosis (ticktime.TickTimes)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout.ticktime import TickTimes  # noqa: E402


def test_steps_add_up_and_the_map_is_the_rest():
    tt = TickTimes(kept=3)
    for total, hud, music in ((20.0, 5.0, 8.0), (40.0, 6.0, 20.0), (10.0, 1.0, 2.0), (12.0, 2.0, 3.0)):
        tt.start()
        tt.add("hud", hud)
        tt.add("music", music / 2)
        tt.add("music", music / 2)                     # one step called twice in a tick: summed
        tt.end(total)
    assert len(tt.ticks) == 3                          # the oldest went
    assert tt.ticks[0] == {"hud": 6.0, "music": 20.0, "total": 40.0, "map": 14.0}
    line = tt.line()
    assert "gesamt 20.7/40" in line and "≥ 30 ms: 1×" in line and "Systemwerte 3.0/6" in line
    assert "Karte 9.3/14" in line and "Musik 8.3/20" in line and "Infos" not in line   # steps that never ran: left out
    tt.add("hud", 99)                                  # outside a tick: not counted
    assert len(tt.ticks) == 3 and TickTimes().line() == "Overlay-Takt: noch keine Messung"


def test_a_wrapped_step_counts_its_time_and_keeps_its_result():
    tt = TickTimes()
    tt.start()
    f = tt.timed("info", lambda x: x * 2)
    assert f(21) == 42 and f.__wrapped__(1) == 2
    tt.end(5.0)
    assert set(tt.ticks[0]) == {"info", "total", "map"} and tt.ticks[0]["info"] >= 0


def test_the_workers_looks_are_timed_per_step_with_counts_and_without_the_sleep():
    """1.38.22 (project review PERF-2): nothing measured what a look of the detection cost. LookTimes: a tick's
    total is the steps' sum (the sleep between looks says nothing), sparse steps (lobby once a second, banner strip
    five times) are averaged over the ticks they ran in, with their count."""
    from fogscout.ticktime import CpuShare, LookTimes
    lt = LookTimes(kept=10)
    for i in range(4):
        lt.start()
        lt.add("grab", 10.0)
        if i % 2 == 0:
            with lt.measure("lobby"):
                pass
            lt.add("lobby", 100.0)
        lt.end()                                           # no total: the steps' sum
    assert lt.ticks[-1]["total"] == 10.0 and lt.ticks[-2]["total"] >= 110.0 and lt.ticks[-1]["map"] == 0.0
    line = lt.line()
    assert line.startswith("Erkennungs-Takt (4 Takte") and "Aufnahme 10.0/10 (4×)" in line
    assert "Lobby-OCR 100.0/100 (2×)" in line and "Banner-OCR" not in line
    assert LookTimes().line() == "Erkennungs-Takt: noch keine Messung"
    cpu = CpuShare(kept=5)
    assert cpu.percent() is None and "noch keine" in cpu.line()
    for wall, used in ((0.0, 0.0), (1.0, 0.25), (2.0, 0.50), (3.0, 1.0)):
        cpu.note(wall, used)
    assert cpu.percent(60) == 100.0 * 1.0 / 3.0 and cpu.percent(1.5) == 50.0       # the last window only
    assert "letzte Minute 33.3 %" in cpu.line("Erkennung")


def test_every_step_the_worker_measures_is_in_the_line():
    """1.57.107 (user diagnosis: "Arbeit je Takt 249.7" but the steps listed summed to 206): the worker measured
    "score" and the line left it out. Every name the worker times has a label in LOOK_STEPS."""
    import re
    from fogscout import ticktime
    with open(os.path.join(os.path.dirname(ticktime.__file__), "worker.py"), encoding="utf-8") as f:
        used = set(re.findall(r'times\.(?:measure|timed|add)\("([a-z_]+)"', f.read()))
    assert "score" in used and used <= {key for key, _label in ticktime.LOOK_STEPS}


def test_the_banner_history_names_no_text_that_fits_no_map(tmp_path):
    """1.57.107 (user diagnosis: a player's name under "Letzte Banner"): what no frame could read as a
    map is named by its length only – the diagnosis is passed on. A read banner keeps its text."""
    import queue
    from types import SimpleNamespace
    from fogscout import config, worker
    from fogscout.catalog import Catalog
    root = os.path.join(os.path.dirname(__file__), "..")
    wk = worker.DetectionWorker(root, config.Settings(str(tmp_path / "settings.json")), Catalog(root, ["en"]),
                                queue.Queue(), data_dir=str(tmp_path))
    none = SimpleNamespace(best=lambda: None, decided=None, decided_unsure=False, good_frames=0)
    wk._banner_seen(0.0, False, [("SOMEONE", "", -39.5)], none)
    assert "SOMEONE" not in wk.banner_history[-1] and "Text mit 7 / 0 Zeichen" in wk.banner_history[-1]
    assert "→ unbekannt" in wk.banner_history[-1]
    read = SimpleNamespace(best=lambda: ("pale-rose", 1.0), decided=("pale-rose", 0), decided_unsure=False,
                           good_frames=3)
    wk._banner_seen(0.0, False, [("THE PALE ROSE", "BACKWATERSWAMP", 0.0)], read)
    assert "„THE PALE ROSE“ / „BACKWATERSWAMP“" in wk.banner_history[-1]


def test_a_step_inside_another_is_not_counted_twice(monkeypatch):
    """1.57.112: drawing, converting and pushing lie inside the cards' steps – each step counts its own time only."""
    from fogscout import ticktime
    clock = [0.0]
    monkeypatch.setattr(ticktime.time, "perf_counter", lambda: clock[0])

    def spend(ms):
        clock[0] += ms / 1000
    push = ticktime.during("push")(lambda: spend(30))
    push()                                                 # outside a tick: runs, measured nowhere
    tt = TickTimes()
    tt.start()
    with tt.measure("hud"):
        spend(5)
        with tt.measure("draw"):
            spend(10)
            push()
        spend(1)
    tt.end(50.0)
    tick = {k: round(v, 3) for k, v in tt.ticks[0].items()}
    assert tick == {"hud": 6.0, "draw": 10.0, "push": 30.0, "total": 50.0, "map": 4.0}
    push()
    assert len(tt.ticks) == 1 and tt.ticks[0]["push"] < 31     # after the tick: not counted


def test_only_the_ticks_own_thread_is_measured():
    import threading
    from fogscout.ticktime import during
    tt = TickTimes()
    tt.start()
    t = threading.Thread(target=during("bgra")(lambda: None))      # e.g. the preview drawn beside it
    t.start()
    t.join()
    tt.end(1.0)
    assert "bgra" not in tt.ticks[0]


def test_the_slowest_ticks_stay_with_their_parts():
    """1.57.112 (user diagnosis: "Takt: overlay 6539 ms", an hour old – its parts were long gone)."""
    from fogscout import ticktime
    tt = TickTimes(kept=2)
    assert "noch keine" in tt.worst_line()
    for total in (5.0, 6539.0, 7.0, 40.0, 30.0, 6.0):
        tt.start()
        tt.add("push", total - 2)
        tt.end(total)
    assert [w[0] for w in tt.worst] == [6539.0, 40.0, 30.0] and len(tt.worst) == ticktime.WORST_KEPT
    assert "6539 ms, CPU" in tt.worst_line() and "Anzeigen 6537, Rest 2" in tt.worst_line()


def test_every_step_of_the_overlay_tick_is_in_the_line():
    """1.57.112: "inputs" and "loadouts" were measured (and taken off "Karte") but never printed."""
    import re
    from fogscout import ticktime
    from fogscout.app_place import OverlayPlacement
    folder = os.path.dirname(ticktime.__file__)
    used = set(OverlayPlacement.TIMED_STEPS)
    for name in ("overlay_win32.py", "overlay_render.py"):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            used |= set(re.findall(r'@during\("([a-z_]+)"\)', f.read()))
    assert {"inputs", "loadouts", "window", "draw", "bgra", "push"} <= used <= {k for k, _l in ticktime.STEPS}
    with open(os.path.join(folder, "capture.py"), encoding="utf-8") as f:
        convert = set(re.findall(r'@during\("([a-z_]+)"\)', f.read()))
    assert convert == {"convert"} and {"convert", "above", "shown"} <= {k for k, _l in ticktime.LOOK_STEPS}


def test_grabs_are_told_apart_by_size_and_source_and_stay_bounded():
    """1.57.112: "Aufnahme 187.8 ms" added up the wait for the window capture, whole pictures and score corners."""
    from types import SimpleNamespace
    from fogscout import ticktime, worker
    g = ticktime.GrabTimes()
    assert "noch keine" in g.line()
    for ms in range(1, g.KEPT + 101):
        g.add("Score", "mss", float(ms), 1.0)
    assert len(g.kinds[("Score", "mss")]) == g.KEPT
    assert "Score mss 600× 400.5/671/700, CPU 1.0" in g.line()
    wk = SimpleNamespace(grabs=ticktime.GrabTimes())
    for box, source in (((0, 0, 3440, 1440), "WGC-Timeout"), (worker.score_box(3440, 1440), "mss"),
                        ((10, 10, 50, 50), "WGC")):
        worker.DetectionWorker._note_grab(wk, box, 3440, 1440, source, 0.0, 0.0)
    assert set(wk.grabs.kinds) == {("Vollbild", "WGC-Timeout"), ("Score", "mss"), ("Teilbild", "WGC")}


def test_a_window_capture_says_when_it_waited_in_vain():
    from fogscout.wincapture import WindowCapture
    cap = WindowCapture(1)
    cap._ctrl, cap.closed = object(), False
    assert cap.grab(0, 0, 10, 10, timeout=0.01) is None and cap.timed_out
    assert cap.grab(0, 0, 10, 10, timeout=0.01) is None and not cap.timed_out      # skipped: no second wait


def test_waiting_for_the_statistics_join_is_named():
    from types import SimpleNamespace
    from fogscout.app_stats import StatsTab
    notes, catalog = [], object()
    s = SimpleNamespace(catalog=catalog, _joined_key=lambda: "k", _join_thread_key=("k", catalog),
                        root=SimpleNamespace(note=lambda what, ms: notes.append(what)))
    s._join_thread = SimpleNamespace(is_alive=lambda: True,
                                     join=lambda: setattr(s, "_joined_ahead", ("k", catalog, "joined")))
    assert StatsTab._joined(s) == "joined" and notes == ["Statistik: auf Verknüpfung warten"]


def test_the_window_reports_building_styling_and_switching_a_page():
    from types import SimpleNamespace
    import pytest
    pytest.importorskip("PySide6.QtWidgets", exc_type=ImportError)
    from fogscout.qt_window import MainWindow
    notes, posted = [], []
    w = SimpleNamespace(nav=SimpleNamespace(item=lambda row: SimpleNamespace(data=lambda role: "log")),
                        _page=lambda key: "page", _style_page=lambda p: None, _nav_mark=lambda k: None,
                        stack=SimpleNamespace(setCurrentWidget=lambda p: None), _setup_button=lambda: None, _page_opened=lambda: None,
                        _post=lambda *a: posted.append(a), on_slow=lambda what, ms: notes.append(what),
                        tour=SimpleNamespace(page_left=lambda: None), news=SimpleNamespace(leave=lambda: None), chapter_card=SimpleNamespace(close_card=lambda: None))
    MainWindow._page_changed(w, 0)
    assert notes == ["Seite log: aufbauen", "Seite log: Stil", "Seite log: wechseln"] and posted == [("page", "log")]


def test_a_slow_method_of_the_tick_is_named_once(monkeypatch):
    from types import SimpleNamespace
    from fogscout import app as app_mod
    clock, notes = [0.0], []
    monkeypatch.setattr(app_mod.time, "perf_counter", lambda: clock[0])

    def spend(ms):
        clock[0] += ms / 1000
    s = SimpleNamespace(TICK_STEPS=(("a", ("_one", "_two")), ("b", ("_one", "_one")), ("c", ("_two",))),
                        _one=lambda: spend(20), _two=lambda: spend(50),
                        root=SimpleNamespace(note=lambda what, ms: notes.append((what, round(ms)))))
    app_mod.App._tick_overlay(s, reschedule=False)
    assert notes == [("Takt: a (_two)", 50), ("Takt: b", 40), ("Takt: c", 50)]     # two short ones: their sum


def test_the_diagnosis_reads_the_times_while_the_worker_adds_to_them():
    """1.57.112: the window's thread reads them, the worker's adds – a Python loop over the deque itself raised
    "deque mutated during iteration". Here the worker adds exactly while a value is being read."""
    from fogscout import ticktime
    g, lt = ticktime.GrabTimes(), ticktime.LookTimes()

    class Pair(tuple):
        def __getitem__(self, i):
            g.add("Score", "mss", 1.0, 1.0)
            return tuple.__getitem__(self, i)

    class Tick(dict):
        def __getitem__(self, key):
            lt.ticks.append({"total": 1.0})
            return dict.__getitem__(self, key)
    g.add("Score", "mss", 1.0, 1.0)
    g.kinds[("Score", "mss")].extend([Pair((2.0, 1.0)), Pair((3.0, 1.0))])
    assert "Score mss 3×" in g.line()
    lt.ticks.extend([Tick(total=1.0, grab=1.0), Tick(total=2.0, grab=1.0)])
    assert "(2 Takte" in lt.line()
