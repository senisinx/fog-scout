"""tools/measure_recordings.py (FSC-0004): the detection measured on own recordings.

The replay runs the program's own detection loop on a video's frames. Shown here on artificial pictures: it gives
what direct calls of the detection give, the tool holds no threshold of its own, reads the recordings folder only
and goes on where a run was cut. Nothing in here comes from a real recording."""
import ast
import dataclasses
import json
import os
import subprocess
import sys

import numpy as np
import pytest
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import measure_logic as logic  # noqa: E402
import measure_recordings as tool  # noqa: E402

W, H, RATE = 1720, 720, 5               # an ultrawide picture, small: 16:9 game picture between two black bars
MAP, NAME, REALM = "coal-tower", "COAL TOWER", "THE MACMILLAN ESTATE"


# ------------------------------------------------------------------ artificial pictures
def trial_frame(step=0):
    """A lit game picture in 16:9 with black side bars; ``step`` moves a block so two looks never show the same."""
    vw = H * 16 // 9
    vx = (W - vw) // 2
    f = np.zeros((H, W, 3), np.uint8)
    f[:, vx:vx + vw] = 38
    f[100:300, vx + 200 + 40 * (step % 5):vx + 500 + 40 * (step % 5)] = 70
    f[350:420, vx + 700:vx + 1100] = 55
    return f


def banner_frame():
    """The trial's first seconds: map name, line and realm bottom left of the 16:9 picture."""
    vw = H * 16 // 9
    vx = (W - vw) // 2
    im = Image.fromarray(trial_frame()[..., ::-1].copy())
    d = ImageDraw.Draw(im)
    length, x0, y = int(0.30 * vw), vx + int(0.05 * vw), int(0.903 * H)
    fonts = os.path.join(ROOT, "fogscout", "fonts")
    d.text((x0, y - int(0.012 * length)), NAME, font=ImageFont.truetype(os.path.join(fonts, "Inter-Bold.otf"),
           int(0.075 * length)), fill=(235, 235, 235), anchor="ls")
    d.rectangle((x0, y, x0 + length, y + 1), fill=(210, 210, 210))
    d.text((x0, y + int(0.012 * length)), REALM, font=ImageFont.truetype(os.path.join(fonts, "Inter-Medium.otf"),
           int(0.040 * length)), fill=(200, 200, 200), anchor="lt")
    return np.asarray(im)[..., ::-1].copy()


def loading_frame():
    """The screen after the round: black with a filled progress bar in the bottom quarter."""
    f = np.zeros((H, W, 3), np.uint8)
    f[int(0.90 * H):int(0.90 * H) + 8, W // 2 - 180:W // 2 + 180] = 200
    return f


def round_frames(banner_s=2, trial_s=8, loading_s=8):
    """(frames in order at RATE a second, second the loading screen begins)."""
    frames = [banner_frame()] * (banner_s * RATE)
    frames += [trial_frame(i // RATE) for i in range(trial_s * RATE)]
    frames += [loading_frame()] * (loading_s * RATE)
    return frames, banner_s + trial_s


class Stream:
    """Raw frames as ffmpeg's pipe gives them – in pieces of at most ``chunk`` bytes."""

    def __init__(self, frames, chunk=None):
        self.left = [f.tobytes() for f in frames] if chunk else None
        self.frames, self.chunk, self.data = iter(frames), chunk, b""

    def readinto(self, view):
        if not self.data:
            frame = next(self.frames, None)
            if frame is None:
                return 0
            self.data = frame.tobytes()
        n = min(len(view), len(self.data), self.chunk or len(self.data))
        view[:n] = self.data[:n]
        self.data = self.data[n:]
        return n


def replay_of(frames, tmp_path, assume_at=None):
    """(replay, banner looks, round-end looks) of the frames run through the tool."""
    replay = tool.Replay(ROOT, str(tmp_path / "work"), assume_at=assume_at)
    banners, looks = [], []
    replay.on_banner = lambda vt, sep, res: banners.append((vt, sep, res))
    replay.on_look = lambda vt, frame, ob: looks.append((vt, frame.copy(), ob))
    replay.run(lambda clock, on_end: tool.VideoSource(Stream(frames), W, H, RATE, clock, on_end))
    return replay, banners, looks


def recognizer():
    from fogscout.ocr import Recognizer
    from fogscout.textnorm import MAIN, MODEL_FILES
    return Recognizer(os.path.join(ROOT, "models", MODEL_FILES[MAIN]))


def frame_shown(frames, vt):
    return frames[logic.frame_at(round(vt * 1e6), RATE)]


def close(a, b) -> bool:
    """Two readings of the detection are the same (numbers up to what two OCR sessions differ in)."""
    if isinstance(a, float) or isinstance(b, float):
        return a == pytest.approx(b, abs=1e-3)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    if isinstance(a, (list, tuple)):
        return len(a) == len(b) and all(close(x, y) for x, y in zip(a, b))
    return a == b


def seen(ob) -> dict:
    """What a round-end look found – everything but how long it took."""
    return {k: v for k, v in dataclasses.asdict(ob).items() if k != "ms"}


# ------------------------------------------------------------------ AC-02: the replay = direct calls of the detection
@pytest.fixture(scope="module")
def played(tmp_path_factory):
    frames, loading_from = round_frames()
    replay, banners, looks = replay_of(frames, tmp_path_factory.mktemp("replay"))
    return frames, loading_from, replay, banners, looks


def test_the_replay_shows_the_detection_the_frame_of_its_video_second(played):
    frames, _loading_from, replay, banners, looks = played
    assert looks and banners
    for vt, frame, _ob in looks:
        assert np.array_equal(frame, frame_shown(frames, vt)), vt
    assert replay.clock.video == pytest.approx(len(frames) / RATE, abs=1.0)       # played to the end, not further


def test_the_replay_decides_the_banner_as_a_direct_call_of_the_reader_does(played):
    """Every banner look of the replay against ``BannerReader.read`` on the same frame, and the decision against
    ``Accumulator.add`` of those readings – the map, its layout, the probabilities, the fit and the frame count."""
    from fogscout import detector
    from fogscout.catalog import Catalog
    frames, _loading_from, replay, banners, _looks = played
    reader = detector.BannerReader(recognizer(), Catalog(ROOT, ["en", "de"]))
    acc, decision, decided_at = detector.Accumulator(), None, None
    x0, y0 = int(detector.ROI[0] * W), int(detector.ROI[1] * H)
    x1, y1 = x0 + int((detector.ROI[2] - detector.ROI[0]) * W), y0 + int((detector.ROI[3] - detector.ROI[1]) * H)
    seen = 0
    for vt, sep, res in banners:
        d_sep, d_res = reader.read(frame_shown(frames, vt)[y0:y1, x0:x1], W, H)
        assert (sep is None) == (d_sep is None) and (res is None) == (d_res is None), vt
        if sep is not None:
            assert dataclasses.asdict(sep) == dataclasses.asdict(d_sep)
        if res is None:
            continue
        seen += 1
        assert (res.best, res.name_text, res.realm_text) == (d_res.best, d_res.name_text, d_res.realm_text)
        assert res.name_fit == pytest.approx(d_res.name_fit, abs=1e-3)
        if decision is None:
            decision = acc.add(d_res)
            decided_at = vt
    assert seen and decision is not None
    found = logic.detections(replay.result())
    assert len(found) == 1
    assert close({k: found[0][k] for k in ("map_id", "variant", "unsure", "frames", "vt")},
                 {"map_id": decision.map_id, "variant": decision.variant, "unsure": decision.unsure,
                  "frames": decision.frames, "vt": decided_at})
    assert found[0]["map_id"] == MAP
    assert found[0]["p"] == pytest.approx(decision.probability, abs=1e-3)
    assert found[0]["variant_p"] == pytest.approx(decision.variant_probability, abs=1e-3)
    assert found[0]["fit"] == pytest.approx(decision.name_fit, abs=0.01)


def test_the_replay_ends_the_round_as_direct_calls_of_watcher_and_tracker_do(played):
    """Every round-end look of the replay against ``OutOfMatchWatcher.observe`` on the same frames in the same order,
    and the end against a ``MatchEndTracker`` fed with those observations: the same look, reason and end time."""
    from fogscout import detector, matchend
    frames, loading_from, replay, _banners, looks = played
    result = replay.result()
    shown = logic.detections(result)[0]["vt"]
    watcher, tracker = detector.OutOfMatchWatcher(recognizer()), matchend.MatchEndTracker()
    base = replay.clock.BASE
    tracker.reset(1, "auto", base + shown)
    ended, cues = None, []
    for vt, _frame, ob in looks:
        d_ob = watcher.observe(frame_shown(frames, vt))
        assert seen(ob) and close(seen(ob), seen(d_ob)), vt
        if d_ob.reason:
            cues.append((vt, d_ob.reason))
        events = tracker.update(matchend.Signals(t=base + vt, obs=d_ob))
        if ended is None and any(e[0] == "match_end" for e in events):
            ended = (vt, tracker.end_reason, tracker.end_t - base)
    assert ended is not None
    ends = [e for e in result["events"] if e["kind"] == "match_end"]
    assert len(ends) == 1
    assert (ends[0]["vt"], ends[0]["reason"]) == (ended[0], ended[1])
    assert ends[0]["end_vt"] == pytest.approx(ended[2], abs=0.01)
    assert [(c["vt"], c["reason"]) for c in result["cues"]] == cues and result["cue_count"] == len(cues)
    # and it is the end the pictures show: the loading screen, counted from its first look
    assert ended[1] == "Ladebildschirm" and loading_from <= ended[2] < loading_from + 2.5
    assert result["watched"] and result["end_state"]["ended"]
    assert result["bars"]["looks"] > 0 and result["bars"]["left"] == result["bars"]["right"] == 0.0


def test_the_same_frames_give_the_same_result_twice(played, tmp_path):
    frames, _loading_from, replay, _banners, _looks = played
    again, _b, _l = replay_of(frames, tmp_path)
    assert json.dumps(again.result(), sort_keys=True) == json.dumps(replay.result(), sort_keys=True)


def test_a_look_that_raises_is_written_down_and_the_replay_goes_on(played, tmp_path, monkeypatch):
    """The program drops a look that raises and goes on: a step of a tick through that step's own handler, a tick
    as a whole through ``_tick_failed``. The replay changes nothing of it – it writes down the video second, which
    look, kind and place of the exception, and everything else of the result is as without."""
    from fogscout import detector, worker
    frames, _loading_from, replay, _banners, looks = played
    assert replay.result()["tick_errors"] == [] and replay.result()["tick_error_count"] == 0
    marked = [f.copy() for f in frames]
    for f in marked[4 * RATE:6 * RATE]:                 # two seconds of the trial carry a mark in a corner
        f[0, 0] = (1, 2, 250)
    heading = detector.heading_place

    def raising(frame, *a, **k):                        # the round-end look of a marked picture raises
        if tuple(frame[0, 0]) == (1, 2, 250):
            raise ValueError("made up for this test")
        return heading(frame, *a, **k)

    monkeypatch.setattr(detector, "heading_place", raising)
    broken, _b, broken_looks = replay_of(marked, tmp_path / "look")
    res, plain = broken.result(), replay.result()
    lost = [vt for vt, _f, _o in looks if 4.0 <= vt < 6.0]          # the looks the undisturbed replay took there
    assert lost and [e["vt"] for e in res["tick_errors"]] == lost and res["tick_error_count"] == len(lost)
    assert {(e["look"], e["error"], e["at"].split(":")[0], e["at"].split()[-1]) for e in res["tick_errors"]} == {
        ("Rundenende-Prüfung", "ValueError: made up for this test", "test_measure_recordings.py", "raising")}
    assert [vt for vt, _f, _o in broken_looks] == [vt for vt, _f, _o in looks if vt not in lost]   # only they fell out
    for key in ("events", "watched", "end_state", "banner", "looks", "cue_count"):
        if key == "looks":
            assert res[key] == plain[key] - len(lost)
        elif key == "events":                           # the worker tells the UI the first one: one line more
            warn = [e for e in res[key] if e["kind"] == "warn"]
            assert [(e["vt"], e["text"]) for e in warn] == [(lost[0], "Rundenende-Prüfung: ValueError: made up for this test")]
            assert [e for e in res[key] if e["kind"] != "warn"] == plain[key]
        else:
            assert res[key] == plain[key], key
    assert json.dumps(res).count("Traceback") == 0 and ROOT not in json.dumps(res)     # kind and place, no path

    # a tick that raises as a whole: the first banner look
    monkeypatch.setattr(detector, "heading_place", heading)
    read, calls = detector.BannerReader.read, []

    def once(self, *a, **k):
        calls.append(1)
        if len(calls) == 1:
            raise RuntimeError("made up too")
        return read(self, *a, **k)

    monkeypatch.setattr(detector.BannerReader, "read", once)
    monkeypatch.setattr(worker.log, "error", lambda *a, **k: None)      # the program logs the traceback: not here
    tick, _b, _l = replay_of(frames, tmp_path / "tick")
    res = tick.result()
    assert [(e["vt"], e["look"], e["error"], e["at"].split()[-1]) for e in res["tick_errors"]] == [
        (0.0, tool.WHOLE_TICK, "RuntimeError: made up too", "once")] and res["tick_error_count"] == 1
    assert [e["map_id"] for e in logic.detections(res)] == [MAP]         # the next look reads the banner
    assert [e["reason"] for e in res["events"] if e["kind"] == "match_end"] == ["Ladebildschirm"]


def test_a_failed_look_is_counted_and_marked_at_the_round_end_it_may_have_cost():
    text = ('Traceback (most recent call last):\n  File "C:\\somewhere\\fogscout\\worker.py", line 970, in _run\n'
            '    obs = out_of_match.observe(look, ignore)\n  File "C:\\somewhere\\fogscout\\detector.py", line 987, '
            'in result_heading\n    light = cv2.inRange(x)\ncv2.error: OpenCV(1.2.3) arithm.cpp:1: error: (-215) '
            "in function 'cv::inRange'\n")
    fail = logic.failure(text)
    assert fail == {"error": "cv2.error: OpenCV(1.2.3) arithm.cpp:1: error: (-215) in function 'cv::inRange'",
                    "at": "detector.py:987 result_heading"}
    assert logic.failure("KeyError: 'x'") == {"error": "KeyError: 'x'", "at": None} and logic.failure("")["error"] == ""
    assert logic.failure_kind(dict(fail, look="Rundenende-Prüfung")) == (
        "Rundenende-Prüfung · cv2.error · detector.py:987 result_heading")
    look = {"look": "Rundenende-Prüfung", **fail}
    counted = dict(replayed(found(), ended(612.0)), tick_errors=[dict(look, vt=300.0), dict(look, vt=590.0),
                                                                 dict(look, vt=605.2)], tick_error_count=3)
    assert logic.failed_looks(counted) == (counted["tick_errors"], 3, True)
    assert logic.failed_looks(dict(replayed(), tick_errors=[], tick_error_count=0)) == ([], 0, True)
    # a line from before the looks were counted: the one the worker told the UI, and the number is a lower bound
    old = replayed(found(), {"kind": "warn", "vt": 590.0, "text": "Rundenende-Prüfung: cv2.error: x"},
                   {"kind": "warn", "vt": 3.0, "text": "Erkennung neu gestartet (1/2)"},
                   {"kind": "warn", "vt": 4.0, "text": "Aufnahme nicht möglich, nutze etwas anderes (Error: x)"},
                   ended(612.0))
    assert logic.failed_looks(old) == ([{"vt": 590.0, "look": "Rundenende-Prüfung", "error": "cv2.error: x",
                                         "at": None}], 1, False)
    it = item(own=600)                                              # banner at 1 s: the true end at 601 s
    assert logic.judge_end(counted, it)["failed_near_end"] == [590.0, 605.2]       # from 30 s before it on
    assert logic.judge_end(old, it)["failed_near_end"] == [590.0]
    assert logic.judge_end(replayed(found(), ended(612.0)), it)["failed_near_end"] == []
    # two lists agree when one has no field and the other counted nothing
    assert logic.comparable(replayed()) == logic.comparable(dict(replayed(), tick_errors=[], tick_error_count=0))
    assert logic.comparable(replayed()) != logic.comparable(counted)

    a, b, c = item(), item(), item()
    a.key, b.key, c.key, b.t, c.t = "1.0", "2.0", "3.0", 2.0, 3.0
    s = logic.summarise([a, b, c], {"1.0": counted, "2.0": old, "3.0": replayed(found(), ended(612.0))})
    assert s.raised == {"3440×1440": {"Aufnahmen": 2, "Blicke": 4}} and s.first_only == 1
    assert [(f["when"], f["looks"], f["all_known"], f["at"]) for f in s.failures] == [
        (logic.when(1.0), 3, True, [300.0, 590.0, 605.2]), (logic.when(2.0), 1, False, [590.0])]
    assert [(n["when"], n["verdict"], n["at"]) for n in s.near_end] == [
        (logic.when(1.0), "seen", [590.0, 605.2]), (logic.when(2.0), "seen", [590.0])]
    assert [r["tick_error_count"] for r in s.rows] == [3, 1, 0] and s.rows[0]["end"]["failed_near_end"] == [590.0, 605.2]
    text = logic.report(s)
    assert "3440×1440: 2 Aufnahmen, 4 Blicke" in text and "untere Grenze" in text
    assert f"{logic.when(1.0)} · 3440×1440 · 3 Blicke · bei 300.0 s, 590.0 s, 605.2 s" in text
    assert "Rundenende-Prüfung · cv2.error · detector.py:987 result_heading ×3" in text
    assert f"{logic.when(2.0)} · 3440×1440 · 1 Blicke (mindestens)" in text
    assert "ein Blick ausfiel (Ausnahme): 2 – unvollständig: bei 1 Aufnahmen" in text
    assert "Urteil seen · wahres Ende 601.0 s · Blick ausgefallen bei 590.0 s, 605.2 s" in text
    assert "unvollständig" not in logic.report(logic.summarise([a], {"1.0": counted}))
    late = logic.summarise([a], {"1.0": dict(counted, events=[found()], video={"seconds": 601.0 + logic.LATE_S + 1})})
    assert late.missed[0]["failed"] and "Blick mit Ausnahme kurz vor oder nach dem wahren Ende" in logic.report(late)


def test_without_a_banner_nothing_is_watched_until_the_rounds_map_is_assumed(tmp_path):
    """A recording that began after the banner: live the map was on display – the replay puts one there at the
    second it is told (never by itself), and from then on the round's end is looked for."""
    frames = [trial_frame(i // RATE) for i in range(6 * RATE)] + [loading_frame()] * (8 * RATE)
    alone, _b, looks = replay_of(frames, tmp_path / "a")
    assert not looks and not alone.result()["watched"]
    assert [e["kind"] for e in alone.result()["events"] if e["kind"] in ("assumed", "match_end")] == []
    told, _b, looks = replay_of(frames, tmp_path / "b", assume_at=2.0)
    kinds = [(e["kind"], e["vt"]) for e in told.result()["events"] if e["kind"] in ("assumed", "match_end")]
    assert kinds[0][0] == "assumed" and 2.0 <= kinds[0][1] < 3.0
    assert kinds[1][0] == "match_end" and kinds[1][1] > 6.0
    assert looks and min(vt for vt, _f, _o in looks) >= 2.0


def test_a_replay_opens_no_connection(tmp_path, monkeypatch):
    """Replaying is reading pictures: no socket is made and no name is looked up while a recording runs through the
    loop (the program's detection never goes online – this holds it for the tool around it too)."""
    import socket
    reached = []

    def refuse(*a, **k):
        reached.append(a)
        raise OSError("no network in a replay")

    monkeypatch.setattr(socket, "socket", refuse)
    monkeypatch.setattr(socket, "create_connection", refuse)
    monkeypatch.setattr(socket, "getaddrinfo", refuse)
    frames, _loading_from = round_frames(banner_s=1, trial_s=3, loading_s=6)
    replay, _banners, _looks = replay_of(frames, tmp_path)
    kinds = [e["kind"] for e in replay.result()["events"]]
    assert not reached and "detected" in kinds and "match_end" in kinds
    assert "error" not in kinds and "warn" not in kinds


# ------------------------------------------------------------------ AC-02: no threshold a second time
DETECTION = ("detector", "matchend", "matchstart", "worker", "lobby", "roundtimer")
SOURCES = [os.path.join(ROOT, "tools", n) for n in ("measure_logic.py", "measure_recordings.py")]


def test_the_tool_takes_from_the_detection_only_what_is_listed_here():
    """What the tool names of the detection's modules: the loop, the three classes it wraps, and what it needs to
    describe a look or a picture – no building block it could decide with by itself (a line search, a darkness
    test …). ``letterbox_rows`` is the program's measure of black bars: only the picture pass asks it, to say what
    a recording shows."""
    used = set()
    for path in SOURCES:
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in DETECTION:
                used.add((node.value.id, node.attr))
            if isinstance(node, ast.ImportFrom) and (node.module or "").split(".")[-1] in DETECTION:
                used |= {((node.module or "").split(".")[-1], a.name) for a in node.names}
    assert used == {("worker", "DetectionWorker"), ("detector", "BannerReader"), ("detector", "OutOfMatchWatcher"),
                    ("matchend", "MatchEndTracker"), ("roundtimer", "RoundTimer"),
                    ("detector", "MIN_NAME_CHARS"), ("detector", "has_bars"), ("detector", "viewport"),
                    ("detector", "letterbox_rows")}


def test_the_tool_has_no_constant_named_like_one_of_the_detection():
    import importlib
    own = {n for m in (logic, tool) for n in vars(m) if n.isupper()}
    theirs = set()
    for name in DETECTION:
        mod = importlib.import_module("fogscout." + name)
        theirs |= {n for n in vars(mod) if n.isupper()}
        theirs |= {n for cls in vars(mod).values() if isinstance(cls, type) and cls.__module__ == mod.__name__
                   for n in vars(cls) if n.isupper()}
    assert own and theirs and not own & theirs


def test_the_wrapped_classes_only_pass_calls_on(tmp_path):
    """Reader, watcher and tracker of a replay are the program's classes; what they add is the one method that
    writes the answer down – every constant and every other method is inherited."""
    from fogscout import detector, matchend
    spies = tool.Replay(ROOT, str(tmp_path)).spies()
    own = {"BannerReader": (detector.BannerReader, {"read"}), "OutOfMatchWatcher": (detector.OutOfMatchWatcher, {"observe"}),
           "MatchEndTracker": (matchend.MatchEndTracker, {"__init__"})}
    assert spies.keys() == own.keys()
    for name, cls in spies.items():
        base, methods = own[name]
        assert cls.__bases__ == (base,)
        assert {k for k in vars(cls) if k not in ("__module__", "__qualname__", "__doc__", "__firstlineno__",
                                                  "__static_attributes__", "__classcell__")} == methods


def test_what_a_replay_replaces_in_the_worker_is_put_back(played):
    import time
    from fogscout import capture, detector, matchend, worker
    assert worker.time is time and worker.ImageSource is capture.ImageSource
    assert worker.BannerReader is detector.BannerReader and worker.OutOfMatchWatcher is detector.OutOfMatchWatcher
    assert worker.MatchEndTracker is matchend.MatchEndTracker
    # looks that raise are written down on the one worker of a replay – the class keeps the program's methods
    assert {"_report", "_tick_failed"} <= set(vars(played[2].worker))
    own = vars(worker.DetectionWorker)
    assert own["_report"].__module__ == own["_tick_failed"].__module__ == "fogscout.worker"


# ------------------------------------------------------------------ the video's clock and frames
def test_the_clock_only_moves_when_the_loop_waits_and_never_slips():
    clock = tool.Clock()
    for _ in range(5000):                       # 1000 s in steps of a fifth: float sums would drift
        clock.sleep(0.2)
    assert clock.micros == 1_000_000_000 and clock.video == 1000.0
    assert logic.frame_at(clock.micros, 5) == 5000
    assert clock.time() == clock.monotonic() == clock.BASE + 1000.0
    assert clock.strftime("%H:%M:%S") == "00:16:40"                 # a log line reads as the time in the video
    clock.sleep(None)
    clock.sleep(-1)
    assert clock.micros == 1_000_000_000
    assert clock.perf_counter() > 0                                 # how long a look took stays real


def test_a_look_gets_the_frame_on_screen_at_its_time():
    assert [logic.frame_at(m, 5) for m in (0, 199_999, 200_000, 399_999, 1_000_000)] == [0, 0, 1, 1, 5]
    frames = [np.full((4, 6, 3), i, np.uint8) for i in range(10)]
    clock, ended = tool.Clock(), []
    src = tool.VideoSource(Stream(frames, chunk=7), 6, 4, 5, clock, lambda: ended.append(True))
    first = src.current()
    assert first[0, 0, 0] == 0 and src.current() is first           # the same instant: the same frame, read once
    clock.sleep(0.2)
    second = src.current()
    assert second[0, 0, 0] == 1 and first[0, 0, 0] == 0             # the earlier frame keeps its own memory
    clock.sleep(1.0)                                                # frames 2–5 pass unseen
    assert src.current()[0, 0, 0] == 6 and src.frames == 7
    clock.sleep(10.0)
    assert src.current() is None and ended == [True] and src.current() is None


def test_waiting_for_a_command_is_the_video_moving_on():
    import queue
    clock, calls = tool.Clock(), []
    commands = tool.Commands(clock, lambda: calls.append(clock.video))
    commands.put(("stop",))
    assert commands.get(timeout=0.2) == ("stop",) and clock.micros == 0
    with pytest.raises(queue.Empty):
        commands.get(timeout=0.2)
    assert clock.micros == 200_000 and calls == [0.0]               # the App's part first, then the time
    with pytest.raises(queue.Empty):
        commands.get_nowait()


def test_ffmpeg_only_reads_the_video_and_writes_to_the_pipe():
    cmd = tool.decode_command("ffmpeg", "video.mp4", 5, 3)
    assert cmd[cmd.index("-i") + 1] == "video.mp4" and cmd[-1] == "-" and cmd.count("-i") == 1
    assert "fps=5,format=bgr24" in cmd and "-y" not in cmd and "-an" in cmd
    assert not [a for a in cmd[1:-1] if a.endswith((".mp4", ".mkv", ".png")) and a != "video.mp4"]
    assert "setpts=N/(60*TB),fps=5,format=bgr24" in tool.decode_command("ffmpeg", "video.mp4", 5, 3, retime=60.0)
    one = tool.frame_command("ffmpeg", "video.mp4", 12.3456)        # the picture pass: one frame near a second
    assert one[one.index("-i") + 1] == "video.mp4" and one[-1] == "-" and one.count("-i") == 1 and "-y" not in one
    assert one[one.index("-ss") + 1] == "12.346" and one.index("-ss") < one.index("-i")
    assert one[one.index("-frames:v") + 1] == "1" and one[one.index("-threads") + 1] == "1"
    assert not [a for a in one[1:-1] if a.endswith((".mp4", ".mkv", ".png")) and a != "video.mp4"]


HEAD = (b"Input #0, mov,mp4,m4a,3gp,3g2,mj2, from 'video.mp4':\n  Duration: 00:02:00.50, start: 0.000000, bitrate: 1 kb/s\n"
        b"  Stream #0:0[0x1](und): Video: %s, yuv420p(tv, bt709), 1720x720, 5000 kb/s, %s fps, 60 tbr, 15360 tbn\n")


def test_a_video_whose_frame_times_are_broken_is_played_at_its_nominal_rate():
    """Seen on recordings joined from pre-roll and round: all frames are there, but the second part carries the
    times of a fraction of a second (the header's average rate is far from the nominal one)."""
    def answers(text):
        return lambda *a, **k: subprocess.CompletedProcess(a, 1, b"", text)
    good = tool.header("video.mp4", "ffmpeg", run=answers(HEAD % (b"h264 (High) (avc1 / 0x31637661)", b"60")))
    assert good == {"w": 1720, "h": 720, "seconds": 120.5, "fps": 60.0, "tbr": 60.0, "codec": "h264", "retime": 0.0}
    odd = tool.header("video.mp4", "ffmpeg", run=answers(HEAD % (b"av1 (libdav1d) (Main)", b"150.25")))
    assert (odd["codec"], odd["fps"], odd["retime"]) == ("av1", 150.25, 60.0)
    assert tool.header("video.mp4", "ffmpeg", run=answers(b"video.mp4: Invalid data found")) == {}


def test_what_is_drawn_in_the_side_bars_is_measured_not_judged():
    assert tool.bar_ink(trial_frame()) == (0.0, 0.0)
    drawn = trial_frame()
    drawn[100:400, 20:180] = 160                                    # a card in the left bar (ours, recorded with it)
    left, right = tool.bar_ink(drawn)
    assert left > logic.BAR_INK and right == 0.0
    assert tool.bar_ink(np.full((720, 1280, 3), 90, np.uint8)) == (0.0, 0.0)       # 16:9: no bars
    assert logic.bars_drawn({"bars": {"looks": 9, "left": left, "right": 0.0}}) is True
    assert logic.bars_drawn({"bars": {"looks": 9, "left": 0.0, "right": 0.0}}) is False
    assert logic.bars_drawn({"bars": {"looks": 0, "left": None, "right": None}}) is None


# ------------------------------------------------------------------ the tables
def index_line(t, file, **more):
    return json.dumps({"t": t, "file": file, "map_id": "coal-tower", "label": "Coal Tower", "role": "killer",
                       "end": t + 600.0, "size": 1, **more})


def test_the_index_is_read_without_touching_the_folder(tmp_path):
    """``recindex.load_index`` renames an index of the old program name – the tool reads the lines itself."""
    from fogscout import recindex
    folder = tmp_path / "rec"
    folder.mkdir()
    old = folder / recindex.OLD_INDEX
    old.write_text("\n".join([index_line(1000.25, "a.mp4"),
                              index_line(2000.5, "Farming/b.mp4", farming=True, pre_s=57.5),
                              "{broken", index_line(3000.0, "c.mp4", extra={"manual": True}),
                              index_line(4000.0, "d.mp4", extra={"adopted": True, "sources": ["dbd"]})]) + "\n",
                   encoding="utf-8")
    before = tool.fingerprint(str(folder))
    items = logic.index_items(str(old))
    assert tool.fingerprint(str(folder)) == before and os.listdir(folder) == [recindex.OLD_INDEX]
    assert [(i.key, i.file, i.pre_s, i.farming, i.by_hand) for i in items] == [
        ("1000.25", "a.mp4", 0.0, False, False), ("2000.5", "Farming/b.mp4", 57.5, True, False),
        ("3000.0", "c.mp4", 0.0, False, True), ("4000.0", "d.mp4", 0.0, False, True)]
    assert items[0].rec_seconds == 600.0 and items[0].map_id == "coal-tower" and items[0].role == "killer"


def test_a_recording_keeps_its_key_through_every_table():
    t = 1700000123.4567891                  # a made-up start time with as many digits as the index writes
    assert float(logic.key_of(t)) == t and logic.key_of(json.loads(json.dumps(t))) == logic.key_of(t)
    items = logic.join_tables([logic.Item(logic.key_of(t), t, "a.mp4"), logic.Item("5.0", 5.0, "b.mp4")],
                              [{"t": t, "link": "sure", "truth": {"map_id": "coal-tower", "own_seconds": 500}},
                               {"t": 5.0, "link": "none", "truth": {"map_id": "x"}}, {"t": "bad"}],
                              [{"t": t, "w": 3440, "h": 1440, "seconds": 520.0, "codec": "h264"}])
    assert items[0].sure and items[0].true["own_seconds"] == 500 and items[0].size == "3440×1440"
    assert items[0].seconds == 520.0
    assert not items[1].sure and items[1].inventory is None and items[1].seconds == 0.0


def sample_items():
    out = []
    for i in range(60):
        big = i % 4 != 0
        out.append(logic.Item(logic.key_of(1000.0 + i), 1000.0 + i, f"{i}.mp4", pre_s=30.0 if i % 15 == 0 else 0.0,
                              farming=i % 20 == 0,
                              truth={"link": "sure", "truth": {"map_id": f"map-{i % 12}", "own_seconds": 100,
                                                               "role": "killer" if i % 3 == 0 else "survivor"}},
                              inventory={"w": 3440 if big else 1716, "h": 1440 if big else 720,
                                         "codec": "av1" if i % 8 == 0 else "h264", "seconds": 120.0 + 37 * i}))
    return out


def test_a_sample_covers_what_it_can_and_is_the_same_every_time():
    items = sample_items()
    everything = set().union(*(logic.features(i) for i in items))
    n = len(everything)                         # each pick adds at least one thing not covered yet: n are enough
    picked = logic.pick_sample(items, n, seed=1)
    assert len(picked) == n and len({p.key for p in picked}) == n
    assert set().union(*(logic.features(p) for p in picked)) == everything
    assert len(set().union(*(logic.features(p) for p in logic.pick_sample(items, 12)))) > 20     # the widest first
    assert [p.key for p in logic.pick_sample(list(reversed(items)), n, seed=1)] == [p.key for p in picked]
    assert [p.t for p in picked] == sorted(p.t for p in picked)
    more = logic.pick_sample(items, 40, seed=1)
    assert len(more) == 40 and {p.key for p in picked} <= {p.key for p in more}
    assert [p.key for p in logic.pick_sample(items, 40, seed=2)] != [p.key for p in more]
    assert len(logic.pick_sample(items, 500)) == 60


def test_the_threads_of_a_run_stay_within_what_was_allowed():
    for total in range(2, 33):
        for per in (1, 2, 3, 4, 6):
            jobs, decoder = logic.plan_threads(total, per)
            assert jobs >= 1 and 1 <= decoder <= per
            assert jobs * (decoder + 1) <= total, (total, per)
    assert logic.plan_threads(8) == (2, 3) and logic.plan_threads(16) == (4, 3)
    assert logic.plan_threads(1) == (1, 1) and logic.plan_threads(0) == (1, 1)


# ------------------------------------------------------------------ judging a replayed recording
def item(own=600, pre_s=0.0, rec_seconds=620.0, seconds=618.0, **truth):
    return logic.Item("1.0", 1.0, "a.mp4", pre_s=pre_s, rec_seconds=rec_seconds,
                      truth={"link": "sure", "truth": {"map_id": "coal-tower", "own_seconds": own, **truth}},
                      inventory={"w": 3440, "h": 1440, "seconds": seconds, "codec": "h264"})


def replayed(*events, seconds=618.0, watched=True, candidate=None, named=(), cues=()):
    return {"events": list(events), "video": {"seconds": seconds}, "watched": watched,
            "end_state": {"candidate": candidate}, "banner": {"named": list(named)}, "cues": list(cues)}


def found(vt=1.0, map_id="coal-tower", **more):
    return {"kind": "detected", "vt": vt, "map_id": map_id, "fit": 0.0, "frames": 3, **more}


def ended(vt, reason="Ergebnisbildschirm"):
    return {"kind": "match_end", "vt": vt, "reason": reason, "end_vt": vt - 2.0}


def test_the_true_end_counts_from_the_banner_seen_in_the_video():
    it = item(own=600)
    assert logic.true_end(replayed(found(1.4)), it) == (601.4, "banner")
    # no banner in the video: from the end of the file – the recording stopped when the live program saw the end
    assert logic.true_end(replayed(), it) == (618.0 - (620.0 - 600.0), "file_end")
    # a pre-roll: the banner is expected where the index says, not at the start
    late = item(own=600, pre_s=57.0, seconds=680.0, rec_seconds=625.0)
    assert logic.true_end(replayed(found(58.2), seconds=680.0), late) == (658.2, "banner")
    assert logic.anchor(replayed(found(150.0), seconds=680.0), late) == (None, 57.0)       # far from its place
    # … and only a decision in the round's part is the round's banner (the pre-roll ends with another round's)
    both = replayed(found(56.4, "grim-pantry"), found(57.2), seconds=680.0)
    assert logic.true_end(both, late) == (657.2, "banner")
    # none there: counted from the one the pre-roll ended with, as before – and the basis says so
    before = replayed(found(56.4, "grim-pantry"), seconds=680.0)
    assert logic.anchor(before, late) == (None, 57.0)
    assert logic.true_end(before, late) == (656.4, "pre_roll")
    early = logic.judge_end(replayed(found(56.4, "grim-pantry"), ended(656.3 - logic.EARLY_S), seconds=680.0), late)
    assert (early["verdict"], early["basis"]) == ("early", "pre_roll")
    unsure = logic.Item("1.0", 1.0, "a.mp4", truth={"link": "time_only", "truth": {"own_seconds": 600}})
    assert logic.true_end(replayed(found()), unsure) == (None, "none")


def test_a_round_end_is_judged_against_the_true_end():
    it = item(own=600)                                              # banner at 1 s: the true end at 601 s
    seen = logic.judge_end(replayed(found(), ended(612.0)), it)
    assert (seen["verdict"], seen["delay"], seen["basis"], seen["reason"]) == ("seen", 11.0, "banner",
                                                                               "Ergebnisbildschirm")
    cue = {"vt": 300.0, "reason": "Lobby/Menü", "sure": False}
    early = logic.judge_end(replayed(found(), ended(301.0, "Lobby/Menü"), ended(612.0), cues=[cue]), it)
    assert (early["verdict"], early["signal"], early["delay"], early["cues"]) == ("early", 301.0, -300.0, [cue])
    assert logic.judge_end(replayed(found(), ended(601.0 - logic.EARLY_S)), it)["verdict"] == "seen"
    assert logic.judge_end(replayed(found(), ended(600.9 - logic.EARLY_S)), it)["verdict"] == "early"
    # without the banner the true end is an estimate: a wider margin, and the basis says so
    guessed = logic.judge_end(replayed(ended(598.0 - 25.0)), it)
    assert (guessed["verdict"], guessed["basis"]) == ("seen", "file_end")
    assert logic.judge_end(replayed(ended(598.0 - logic.EARLY_GUESSED_S - 1)), it)["verdict"] == "early"
    # no signal: the file ended on a cue / too soon after the end to tell / long after it / nothing was watched
    assert logic.judge_end(replayed(found(), candidate="Ergebnisbildschirm"), it)["verdict"] == "pending"
    assert logic.judge_end(replayed(found()), it)["verdict"] == "short"
    missed = logic.judge_end(replayed(found(), {"kind": "menu", "vt": 610.0, "on": True},
                                      seconds=601.0 + logic.LATE_S + 1), it)
    assert (missed["verdict"], missed["paused_at_end"]) == ("missed", True)     # the result's heading, no more
    assert logic.judge_end(replayed(found(), {"kind": "menu", "vt": 300.0, "on": True},
                                    {"kind": "menu", "vt": 302.0, "on": False}), it)["paused_at_end"] is False
    assert logic.judge_end(replayed(watched=False), it)["verdict"] == "unwatched"
    assert logic.judge_end(replayed(found(), ended(612.0)), logic.Item("1.0", 1.0, "a.mp4"))["verdict"] == "no_truth"


def test_a_banner_is_judged_against_the_true_map():
    it = item()
    right = logic.judge_banner(replayed(found(1.2, unsure=True)), it)
    assert (right["verdict"], right["read_map"], right["unsure"], right["vt"]) == ("right", "coal-tower", True, 1.2)
    wrong = logic.judge_banner(replayed(found(1.2, "grim-pantry"), found(9.0, "coal-tower")), it)
    assert (wrong["verdict"], wrong["true_map"], wrong["read_map"]) == ("wrong", "coal-tower", "grim-pantry")
    assert wrong["switches"] == [{"vt": 9.0, "map_id": "coal-tower", "unsure": False}]
    assert (wrong["pre_roll"], wrong["then_true"]) == ([], 9.0)
    assert logic.judge_banner(replayed(named=[0.4, 0.6]), it)["verdict"] == "unread"
    assert logic.judge_banner(replayed(named=[400.0]), it)["verdict"] == "absent"      # a line mid-match: no banner
    assert logic.judge_banner(replayed(), it)["verdict"] == "absent"
    assert logic.judge_banner(replayed(found()), logic.Item("1.0", 1.0, "a.mp4"))["verdict"] == "no_truth"


def test_what_is_decided_inside_a_pre_roll_is_another_rounds_banner():
    """A pre-roll joined in front of a round ends with the banner of the round before. What is decided inside it
    is listed, never judged; the round's banner is the first decision of the round's part."""
    joined = item(pre_s=57.0, seconds=680.0, rec_seconds=625.0)

    def judged(*events, named=()):
        return logic.judge_banner(replayed(*events, seconds=680.0, named=named), joined)

    both = judged(found(56.4, "grim-pantry"), found(57.2))
    assert (both["verdict"], both["read_map"], both["vt"], both["switches"]) == ("right", MAP, 57.2, [])
    assert [(e["vt"], e["map_id"]) for e in both["pre_roll"]] == [(56.4, "grim-pantry")]
    assert logic.judge_banner(replayed(found(57.2), seconds=680.0), joined)["pre_roll"] == []
    # the cut lies a little before the index's place: another map decided in the second before it is the round's …
    quick = judged(found(56.2, "grim-pantry"), found(56.8))
    assert (quick["verdict"], quick["vt"], [e["map_id"] for e in quick["pre_roll"]]) == ("right", 56.8, ["grim-pantry"])
    assert logic.split_decisions(replayed(found(56.2, "grim-pantry"), found(57.0 - logic.PRE_ROLL_CUT_S - 0.1)),
                                 joined)[1] == []                    # … not earlier than that
    # … but one map alone before the place is the pre-roll's, even when it is this round's map
    alone = judged(found(56.8), named=[56.8, 57.4, 57.6])
    assert (alone["verdict"], alone["read_map"], alone["named_looks"]) == ("unread", None, 2)
    assert [e["map_id"] for e in alone["pre_roll"]] == [MAP]
    assert judged(found(56.8, "grim-pantry"))["verdict"] == "absent"
    # from the place on a decision is the round's: a wrong map there stays a wrong map
    late = judged(found(56.4, "grim-pantry"), found(57.2, "the-game"), found(58.0))
    assert (late["verdict"], late["read_map"], late["then_true"]) == ("wrong", "the-game", 58.0)
    assert [w["map_id"] for w in late["switches"]] == [MAP] and len(late["pre_roll"]) == 1
    # without a pre-roll nothing is set aside
    plain = logic.judge_banner(replayed(found(0.4, "grim-pantry"), found(1.0)), item())
    assert (plain["verdict"], plain["pre_roll"]) == ("wrong", [])

    a, b = item(pre_s=57.0, seconds=680.0, rec_seconds=625.0), item(pre_s=57.0, seconds=680.0, rec_seconds=625.0)
    a.key, b.key, b.t = "1.0", "2.0", 2.0
    results = {"1.0": dict(replayed(found(56.4, "grim-pantry"), found(57.2), ended(668.0), seconds=680.0)),
               "2.0": dict(replayed(found(56.4, "grim-pantry"), {"kind": "menu", "vt": 670.0, "on": True},
                                    seconds=680.0, candidate="Ergebnisbildschirm", named=[56.4, 57.6]))}
    s = logic.summarise([a, b], results)
    assert s.wrong == [] and s.banners == {"3440×1440 · mit Vorlauf": {"right": 1, "unread": 1}}
    assert [(w["when"], w["map_id"], w["true"]) for w in s.pre_roll] == [
        (logic.when(1.0), "grim-pantry", MAP), (logic.when(2.0), "grim-pantry", MAP)]
    assert [(w["when"], w["named_looks"], w["pre_roll"]) for w in s.unread] == [(logic.when(2.0), 1, True)]
    assert s.ends == {"3440×1440 · Basis banner": {"seen": 1}, "3440×1440 · Basis pre_roll": {"pending": 1}}
    assert [(w["when"], w["reason"], w["paused_at_end"]) for w in s.waiting] == [
        (logic.when(2.0), "Ergebnisbildschirm", True)]
    text = logic.report(s)
    assert "Falsche Map: 0" in text and "Im Vorlauf entschieden (Banner einer anderen Runde" in text
    assert f"{logic.when(1.0)} · 3440×1440 · gelesen grim-pantry bei 56.4 s" in text
    assert "Offen (die Datei endet, während ein Hinweis bestätigt wird): 1" in text and "am Dateiende pausiert" in text
    assert s.rows[0]["banner"]["pre_roll"][0]["map_id"] == "grim-pantry"


def test_the_summary_names_what_a_video_cannot_show_before_any_number():
    lines = logic.report(logic.summarise([], {})).splitlines()
    assert lines[0].startswith("Grenze 1:") and "Mauszeiger" in lines[0]
    assert lines[1].startswith("Grenze 2:") and "schwärzen" in lines[1]
    assert lines.index(next(n for n in lines if n.startswith("Gemessen:"))) > 1


def test_the_summary_lists_every_false_alarm_and_wrong_map_by_start_time():
    a, b, c = item(), item(), item()
    a.key, b.key, c.key = "1.0", "2.0", "3.0"
    b.t, c.t = 2.0, 3.0
    results = {
        "1.0": dict(replayed(found(), ended(612.0)), bars={"looks": 5, "left": 0.0, "right": 0.0},
                    perf={"wall_s": 100.0, "peak_mb": 150.0}),
        "2.0": dict(replayed(found(1.0, "grim-pantry"), ended(300.0, "Lobby/Menü")),
                    bars={"looks": 5, "left": 0.2, "right": 0.0}, perf={"wall_s": 106.0, "peak_mb": 180.0}),
        "3.0": {"key": "3.0", "error": "nicht lesbar"}}
    s = logic.summarise([a, b, c], results)
    assert s.measured == 2 and s.failed == [(logic.when(3.0), "nicht lesbar")] and s.peak_mb == 180.0
    assert [(e["when"], e["reason"], e["signal"], e["bars_drawn"]) for e in s.early] == [
        (logic.when(2.0), "Lobby/Menü", 300.0, True)]
    assert [(w["when"], w["true"], w["read"]) for w in s.wrong] == [(logic.when(2.0), "coal-tower", "grim-pantry")]
    assert s.delays == {"3440×1440": [11.0]}
    assert s.banners == {"3440×1440": {"right": 1, "wrong": 1}}
    assert [(r["key"], r["banner_at_start"], r["bars_drawn"], r["banner"]["verdict"], r["end"]["verdict"])
            for r in s.rows] == [("1.0", True, False, "right", "seen"), ("2.0", True, True, "wrong", "early")]
    assert "a.mp4" not in json.dumps(s.rows)
    text = logic.report(s, total_video_s=3600.0 * 60, jobs=4)
    assert "Fehlalarme: 1" in text and "Falsche Map: 1" in text and logic.when(2.0) in text and "a.mp4" not in text
    assert "Balken bemalt" in text and "Schätzung ganzer Lauf" in text


# ------------------------------------------------------------------ the result list: cut and started again
def test_a_result_list_goes_on_after_a_line_cut_in_the_middle(tmp_path):
    path = str(tmp_path / "results.jsonl")
    params = {"rate": 5, "assume_after": 30.0}
    one = {"v": logic.VERSION, "key": "1.0", "params": params, "events": [], "perf": {"wall_s": 3.0}, "ran": "x"}
    two = {"v": logic.VERSION, "key": "2.0", "params": params, "error": "nicht lesbar"}
    logic.append_result(path, one)
    with open(path, "a", encoding="utf-8") as fh:
        fh.write('{"v": 1, "key": "2.0", "par')                      # the process died inside this line
    assert logic.load_results(path) == {"1.0": one}
    logic.append_result(path, two)
    assert logic.load_results(path) == {"1.0": one, "2.0": two}
    items = [logic.Item(k, float(k), k + ".mp4") for k in ("1.0", "2.0", "3.0")]
    done = logic.load_results(path)
    assert [i.key for i in logic.pending(items, done, params)] == ["3.0"]
    assert [i.key for i in logic.pending(items, done, params, retry=True)] == ["2.0", "3.0"]
    assert [i.key for i in logic.pending(items, done, {"rate": 4, "assume_after": 30.0})] == ["1.0", "2.0", "3.0"]
    logic.append_result(path, dict(one, v=logic.VERSION + 1, key="3.0"))       # another format: never mixed in
    assert "3.0" not in logic.load_results(path)
    assert logic.comparable(one) == logic.comparable(dict(one, perf={"wall_s": 9.0}, ran="y"))
    assert logic.comparable(one) != logic.comparable(dict(one, events=[{"kind": "menu"}]))


def test_the_fingerprint_of_a_folder_changes_with_every_write_and_with_none_of_the_reads(tmp_path):
    folder = tmp_path / "rec"
    (folder / "Farming").mkdir(parents=True)
    (folder / "a.mp4").write_bytes(b"abc")
    (folder / "Farming" / "b.mp4").write_bytes(b"defg")
    files, size, digest, _rows = tool.fingerprint(str(folder))
    assert (files, size) == (2, 7)
    (folder / "a.mp4").read_bytes()
    assert tool.fingerprint(str(folder))[2] == digest
    (folder / "c.txt").write_bytes(b"")
    assert tool.fingerprint(str(folder))[2] != digest
    os.remove(folder / "c.txt")
    os.rename(folder / "a.mp4", folder / "x.mp4")
    assert tool.fingerprint(str(folder))[2] != digest


def test_nothing_is_ever_written_into_the_recordings_folder(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(tool, "lower_priority", lambda *a: None)
    folder = tmp_path / "rec"
    folder.mkdir()
    (folder / "fogscout-recordings.jsonl").write_text(index_line(1000.25, "a.mp4") + "\n", encoding="utf-8")
    before = tool.fingerprint(str(folder))
    for out in (folder, folder / "out", folder / "Farming" / "deep"):
        assert tool.main(["run", "--recordings", str(folder), "--out", str(out)]) == 2
        assert tool.main(["summary", "--recordings", str(folder), "--out", str(out)]) == 2
    assert tool.main(["fingerprint", str(folder), "--list", str(folder / "list.json")]) == 2
    assert tool.fingerprint(str(folder)) == before
    assert tool.inside_folder(str(folder / "x"), str(folder)) and not tool.inside_folder(str(tmp_path / "out"), str(folder))
    assert not tool.inside_folder(str(tmp_path / "rec2"), str(folder))          # a name that only begins alike
    # a file the index names but that is not there is a result, not a reason to look anywhere else
    out = tmp_path / "out"
    assert tool.main(["run", "--recordings", str(folder), "--out", str(out), "--threads", "2"]) == 0
    assert logic.load_results(str(out / "results.jsonl"))["1000.25"]["error"] == "Datei fehlt"
    assert tool.fingerprint(str(folder)) == before
    capsys.readouterr()


# ------------------------------------------------------------------ the game picture inside the file's picture
def small_frame(width=960, height=544):
    """A game picture smaller than the 16:9 the program reckons with, black all around (a small game window on a
    wide recording canvas)."""
    f = np.zeros((H, W, 3), np.uint8)
    x, y = (W - width) // 2, (H - height) // 2
    f[y:y + height, x:x + width] = 38
    f[y + 60:y + 200, x + 100:x + 400] = 70
    return f


def narrow_frame(width=800, bar=120):
    """A window narrower than 16:9: the trial letterboxed, black bars above and below."""
    f = np.zeros((H, width, 3), np.uint8)
    f[bar:H - bar] = 38
    f[bar + 60:bar + 200, 100:400] = 70
    return f


def test_the_game_picture_is_read_from_the_middle_of_the_round():
    assert logic.picture_times(100.0) == [35.0, 42.5, 50.0, 57.5, 65.0]
    assert logic.picture_times(100.0, looks=1) == [50.0] and logic.picture_times(0.0) == []
    assert logic.picture_times(160.0, start=60.0) == [95.0, 102.5, 110.0, 117.5, 125.0]     # after a pre-roll
    assert len(logic.picture_times(100.0)) == logic.PICTURE_LOOKS


def test_a_look_at_the_picture_is_what_the_programs_own_measures_say():
    """No number of the tool's own: the bars inside the 16:9 picture come from the program's ``letterbox_rows``
    (left and right from the same measure on the turned picture), the rest from ``viewport`` and ``has_bars``."""
    from fogscout import detector
    for frame in (trial_frame(), small_frame(), narrow_frame(), loading_frame()):
        h, w = frame.shape[:2]
        vx, vw = detector.viewport(w, h)
        inner = frame[:, int(vx):int(vx + vw)]
        assert tool.picture_look(frame) == {
            "bars": detector.has_bars(frame), "rows": list(detector.letterbox_rows(inner)),
            "columns": list(detector.letterbox_rows(np.ascontiguousarray(inner.transpose(1, 0, 2))))}
    assert tool.picture_look(trial_frame()) == {"bars": True, "rows": [0, 0], "columns": [0, 0]}
    assert tool.picture_look(small_frame()) == {"bars": True, "rows": [88, 88], "columns": [160, 160]}
    assert tool.picture_look(narrow_frame()) == {"bars": False, "rows": [120, 120], "columns": [0, 0]}


def test_the_bars_of_a_recording_are_what_is_bar_in_every_look():
    """The worker's rule for its own bars above and below, for all four sides: a dark scene at the edge or a
    loading screen is bar in one look, the bar itself in all – the smallest count."""
    looks = [{"at": 1.0, "rows": [88, 88], "columns": [160, 160]},
             {"at": 2.0, "rows": [140, 88], "columns": [160, 161]},         # a dark scene at the upper edge
             {"at": 3.0, "rows": [300, 300], "columns": [500, 420]},        # a loading screen: black around its middle
             {"at": 4.0, "rows": [88, 89], "columns": [160, 160]}, {"at": 5.0, "rows": [89, 88], "columns": [161, 160]},
             {"at": 6.0}]                                                    # no frame came
    picture = {"rows": [88, 88], "columns": [160, 160], "w": 960, "h": 544}
    assert logic.picture_seen(looks, 1280.0, 720) == picture
    assert logic.picture_seen([looks[2]] * 3 + [looks[0], looks[3]], 1280.0, 720) == picture   # most looks dark
    assert logic.picture_seen([{"at": 6.0}], 1280.0, 720) is None
    assert logic.picture_name(1819, 1023) == logic.picture_name(1826, 1028) != logic.picture_name(1819, 1050)

    def line(columns, rows=(0, 0), file=(1720, 720), viewport=(220.0, 1280.0), vbars=(0, 0), boxed=False):
        return {"file": list(file), "looks": [{"at": 1.0, "rows": list(rows), "columns": list(columns)}],
                "program": {"viewport": list(viewport), "vbars": list(vbars), "letterboxed": boxed}}

    whole = line((1, 1))                                # a pixel of dark edge: the same picture
    small = line((160, 160), (88, 88))
    boxed = line((0, 0), (120, 120), file=(800, 720), viewport=(0.0, 800.0), vbars=(120, 120), boxed=True)
    unread = {"key": "4", "error": "Datei fehlt"}
    assert logic.picture_names(whole) == ("1280×720", "1280×720")
    assert logic.picture_names(small) == ("960×544", "1280×720")
    assert logic.picture_names(boxed) == ("800×480", "800×480")     # the program takes it for letterboxed itself
    assert logic.picture_names(unread) == logic.picture_names({}) == (None, None)
    # the groups of a summary: as the program reckons, or smaller (every size by itself would be a group a recording)
    assert logic.picture_group("1720×720", whole) == "1720×720 · Spielbild 1280×720"
    assert logic.picture_group("1720×720", small) == "1720×720 · Spielbild kleiner als 1280×720"
    assert logic.picture_group("800×720", boxed) == "800×720 · Spielbild 800×480"
    assert logic.picture_group("1720×720", None) == logic.picture_group("1720×720", unread) == (
        "1720×720 · Spielbild ungelesen")
    # … and the sizes themselves, counted
    assert logic.picture_sizes([whole, small, dict(whole), unread, {"file": ["1720", "720"]}]) == {
        "1720×720 · Spielbild 1280×720": 2, "1720×720 · Spielbild 960×544 (das Programm rechnet mit 1280×720)": 1,
        "Spielbild ungelesen": 1, "1720×720 · Spielbild ungelesen": 1}


def test_frames_of_a_video_with_broken_times_are_taken_in_their_order():
    """A video that can be sought in gives each frame by one call; one whose times are broken is read from its
    start at a frame a second, only as far as the last second wanted, and its reader is ended."""
    frames = [np.full((4, 6, 3), n, np.uint8) for n in range(9)]
    video = {"w": 6, "h": 4, "retime": 0.0}
    calls = []

    def run(cmd, **_k):
        calls.append(cmd)
        second = float(cmd[cmd.index("-ss") + 1])
        return subprocess.CompletedProcess(cmd, 0, frames[int(second)].tobytes() if second < 9 else b"", b"")

    got = list(tool.frames_at("ffmpeg", "video.mp4", video, [2.0, 5.5, 30.0], run=run))
    assert [(s, None if f is None else int(f[0, 0, 0])) for s, f in got] == [(2.0, 2), (5.5, 5), (30.0, None)]
    assert len(calls) == 3 and all(c[c.index("-i") + 1] == "video.mp4" for c in calls)

    class Reader:
        def __init__(self, cmd, **_k):
            self.cmd, self.killed = cmd, False
            self.stdout = self
            self.data = b"".join(f.tobytes() for f in frames)

        def read(self, n):
            out, self.data = self.data[:n], self.data[n:]
            return out

        def close(self):
            pass

        def kill(self):
            self.killed = True

        def wait(self, timeout=None):
            return 0

    made = []
    got = list(tool.frames_at("ffmpeg", "video.mp4", dict(video, retime=60.0), [2.2, 5.5, 30.0],
                              popen=lambda cmd, **k: made.append(Reader(cmd, **k)) or made[-1]))
    assert [(s, None if f is None else int(f[0, 0, 0])) for s, f in got] == [(2.2, 2), (5.5, 5), (30.0, None)]
    assert made[0].killed and made[0].cmd == tool.decode_command("ffmpeg", "video.mp4", 1, 1, 60.0)


def test_the_bars_above_and_below_are_the_workers_own_bookkeeping(tmp_path, monkeypatch):
    """What the program reckons with for a file is asked of a worker, not rebuilt: the looks go through its
    ``_note_vbars`` (the smallest bars of the looks count, and only a window narrower than 16:9 is measured) and
    its ``_letterboxed`` says whether it takes the window for letterboxed."""
    import queue
    from fogscout import worker
    base = tool.Replay(ROOT, str(tmp_path / "work"))

    def make_worker():
        return worker.DetectionWorker(ROOT, base.settings, base.catalog, queue.Queue(), simulate="video",
                                      data_dir=base.data_dir)

    def row_of(frames, width):
        monkeypatch.setattr(tool, "header", lambda path, ffmpeg: {"w": width, "h": H, "seconds": 30.0,
                                                                  "codec": "h264", "retime": 0.0})
        monkeypatch.setattr(tool, "frames_at", lambda ffmpeg, path, video, seconds: zip(seconds, frames))
        direct = make_worker()
        for f in frames:
            if f is not None:
                direct._note_vbars(f, width, H)
        return tool.picture_row("video.mp4", "1.0", "ffmpeg", make_worker), direct

    # one look met a dark scene at the picture's edge: live the smaller bars count – here too
    row, direct = row_of([narrow_frame(), narrow_frame(bar=200), narrow_frame(), None, None], 800)
    assert row["program"]["vbars"] == list(direct.vbars[:2]) == [120, 120]
    assert row["program"]["letterboxed"] is direct._letterboxed(800, H) is True
    assert [k.get("rows") for k in row["looks"]] == [[120, 120], [200, 200], [120, 120], None, None]
    assert logic.picture_seen(row["looks"], 800.0, H) == {"rows": [120, 120], "columns": [0, 0], "w": 800, "h": 480}
    assert "seen" not in row                            # the table holds the looks; what they add up to is read from it
    assert (row["key"], row["file"], "video.mp4" in json.dumps(row)) == ("1.0", [800, H], False)
    # a file wider than 16:9: the program measures no bars above and below, whatever the picture shows
    row, direct = row_of([small_frame()] * 5, W)
    assert row["program"]["vbars"] == list(direct.vbars[:2]) == [0, 0] and row["program"]["letterboxed"] is False
    assert logic.picture_names(row) == ("960×544", "1280×720")
    monkeypatch.setattr(tool, "frames_at", lambda ffmpeg, path, video, seconds: zip(seconds, [None] * 5))
    assert tool.picture_row("video.mp4", "1.0", "ffmpeg", make_worker)["error"] == "kein Bild"
    monkeypatch.setattr(tool, "header", lambda path, ffmpeg: {})
    assert tool.picture_row("video.mp4", "1.0", "ffmpeg", make_worker)["error"] == "nicht lesbar"


def test_the_picture_pass_reads_a_few_frames_and_writes_its_own_table(tmp_path, monkeypatch, capsys):
    """The pass from its command line on three compressed videos: the 16:9 picture of a wide file, a smaller
    picture on the same canvas, and a window narrower than 16:9 that the program itself takes for letterboxed.
    One line per recording by its start time; the folder is untouched; a second start reads nothing again; the
    summary then counts by game picture."""
    from fogscout.obsrec import ffmpeg_exe
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        pytest.skip("imageio-ffmpeg 0.6.0 missing")
    monkeypatch.setattr(tool, "lower_priority", lambda *a: None)
    folder = tmp_path / "rec"
    folder.mkdir()
    write_video(folder / "a.mp4", [trial_frame(i) for i in range(10)], ffmpeg)
    write_video(folder / "b.mp4", [small_frame()] * 10, ffmpeg)
    write_video(folder / "c.mp4", [narrow_frame()] * 10, ffmpeg)
    (folder / "fogscout-recordings.jsonl").write_text(
        "\n".join(index_line(t, f) for t, f in ((1000.25, "a.mp4"), (2000.5, "b.mp4"), (3000.75, "c.mp4"),
                                                (4000.0, "gone.mp4"))) + "\n", encoding="utf-8")
    before = tool.fingerprint(str(folder))
    assert tool.main(["picture", "--recordings", str(folder), "--out", str(folder / "out")]) == 2
    assert tool.fingerprint(str(folder)) == before
    out = tmp_path / "picture"
    assert tool.main(["picture", "--recordings", str(folder), "--out", str(out), "--threads", "2"]) == 0
    assert tool.fingerprint(str(folder)) == before                   # read, never written
    text = (out / "picture.jsonl").read_text(encoding="utf-8")
    assert ".mp4" not in text                                        # the table names no file
    table = logic.load_pictures(str(out / "picture.jsonl"))
    a, b, c = table["1000.25"], table["2000.5"], table["3000.75"]
    assert table["4000.0"]["error"] == "Datei fehlt"
    assert (a["file"], a["codec"], len(a["looks"])) == ([W, H], "h264", logic.PICTURE_LOOKS)
    assert a["program"] == b["program"] == {"viewport": [220.0, 1280.0], "bars": True, "vbars": [0, 0],
                                            "letterboxed": False}
    assert logic.picture_names(a) == ("1280×720", "1280×720")
    assert logic.picture_names(b) == ("960×544", "1280×720")         # smaller than the program reckons with
    # the narrow window: the program itself takes it for letterboxed, so it reckons with the picture that is seen
    assert (c["file"], c["program"]["viewport"], c["program"]["bars"], c["program"]["letterboxed"]) == (
        [800, H], [0.0, 800.0], False, True)
    assert logic.picture_names(c) == ("800×480", "800×480")
    assert all(abs(n - 120) <= 3 for n in c["program"]["vbars"])
    capsys.readouterr()
    assert tool.main(["picture", "--recordings", str(folder), "--out", str(out), "--threads", "2"]) == 0
    shown = capsys.readouterr().out
    assert "4 schon gelesen, 0 offen" in shown and "1720×720 · Spielbild 960×544 (das Programm rechnet mit 1280×720): 1" in shown
    assert (out / "picture.jsonl").read_text(encoding="utf-8") == text

    # the summary of a run takes the table (from wherever it lies) and counts by game picture
    run = tmp_path / "run"
    run.mkdir()
    for key in ("1000.25", "2000.5"):
        logic.append_result(str(run / "results.jsonl"), dict(
            replayed(found(), ended(612.0)), v=logic.VERSION, key=key, bars={"looks": 5, "left": 0.0, "right": 0.0},
            video={"w": W, "h": H, "fps": 10.0, "seconds": 618.0}))
    truth = tmp_path / "truth.jsonl"
    truth.write_text("\n".join(json.dumps({"t": t, "link": "sure", "truth": {"map_id": MAP, "own_seconds": 600}})
                               for t in (1000.25, 2000.5)) + "\n", encoding="utf-8")
    args = ["summary", "--recordings", str(folder), "--truth", str(truth), "--out", str(run)]
    assert tool.main([*args, "--picture", str(tmp_path / "none.jsonl")]) == 2
    capsys.readouterr()
    assert tool.main([*args, "--picture", str(out / "picture.jsonl")]) == 0
    shown = capsys.readouterr().out
    assert "1720×720 · Spielbild 1280×720 · Basis banner: seen 1" in shown
    assert "1720×720 · Spielbild kleiner als 1280×720 · Basis banner: seen 1" in shown
    sizes = shown[shown.index("Spielbild in der Datei"):]
    assert "1720×720 · Spielbild 1280×720: 1" in sizes
    assert "1720×720 · Spielbild 960×544 (das Programm rechnet mit 1280×720): 1" in sizes
    assert tool.fingerprint(str(folder)) == before


# ------------------------------------------------------------------ the whole tool on a real (artificial) video
def write_video(path, frames, ffmpeg, fps=10):
    """The frames as an H.264 file, each shown twice (10 frames a second: the tool takes every second one)."""
    height, width = frames[0].shape[:2]
    proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{width}x{height}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast",
                             "-crf", "12", "-pix_fmt", "yuv420p", str(path)], stdin=subprocess.PIPE)
    for frame in frames:
        for _ in range(fps // RATE):
            proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    assert proc.wait(timeout=300) == 0


def test_a_run_over_videos_reads_them_only_and_goes_on_where_it_was_cut(tmp_path, monkeypatch, capsys):
    """The tool from its command line on two compressed videos made of the artificial pictures: a round from its
    banner on and one that began after it. The same map and end as from the raw frames; the folder is untouched;
    a run whose list was cut inside a line measures only what is missing and ends with the same list."""
    from fogscout.obsrec import ffmpeg_exe
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        pytest.skip("imageio-ffmpeg 0.6.0 missing")
    monkeypatch.setattr(tool, "lower_priority", lambda *a: None)     # this process keeps its priority
    folder = tmp_path / "rec"
    (folder / "Farming").mkdir(parents=True)
    frames, loading_from = round_frames()
    write_video(folder / "a.mp4", frames, ffmpeg)
    write_video(folder / "Farming" / "b.mp4", frames[2 * RATE:], ffmpeg)            # began after the banner
    (folder / "fogscout-recordings.jsonl").write_text(
        index_line(1000.25, "a.mp4") + "\n" + index_line(2000.5, "Farming/b.mp4", farming=True) + "\n",
        encoding="utf-8")
    truth = tmp_path / "truth.jsonl"
    truth.write_text("\n".join(json.dumps({"t": t, "link": "sure", "truth": {"map_id": MAP, "own_seconds": own,
                                                                             "role": "killer"}})
                               for t, own in ((1000.25, 8), (2000.5, 8))) + "\n", encoding="utf-8")
    before = tool.fingerprint(str(folder))
    out = tmp_path / "out"
    args = ["--recordings", str(folder), "--truth", str(truth), "--threads", "2"]
    run = ["run", *args, "--assume-after", "3", "--priority", "below"]      # "idle" gets no time at all on a busy computer
    assert tool.main([*run, "--out", str(out)]) == 0
    assert tool.fingerprint(str(folder)) == before                   # read, never written
    results = logic.load_results(str(out / "results.jsonl"))
    a, b = results["1000.25"], results["2000.5"]
    assert not a.get("error") and not b.get("error")
    assert (a["video"]["w"], a["video"]["h"], a["video"]["codec"], a["video"]["complete"]) == (W, H, "h264", True)
    assert [e["map_id"] for e in logic.detections(a)] == [MAP]
    end = [e for e in a["events"] if e["kind"] == "match_end"]
    assert [e["reason"] for e in end] == ["Ladebildschirm"] and loading_from <= end[0]["end_vt"] < loading_from + 2.5
    kinds = [e["kind"] for e in b["events"] if e["kind"] in ("detected", "assumed", "match_end")]
    assert kinds == ["assumed", "match_end"]
    for name in os.listdir(out):                                     # the result list and nothing of the pictures
        assert name == "results.jsonl" or not os.listdir(out / name)
    assert "a.mp4" not in (out / "results.jsonl").read_text(encoding="utf-8")       # results name no file

    # cut: the first line is whole, the second was being written when the process died
    lines = (out / "results.jsonl").read_text(encoding="utf-8").splitlines()
    cut = tmp_path / "cut"
    cut.mkdir()
    (cut / "results.jsonl").write_text(lines[0] + "\n" + lines[1][:len(lines[1]) // 2], encoding="utf-8")
    (cut / "STOP").write_text("", encoding="utf-8")
    assert tool.main([*run, "--out", str(cut)]) == 0                 # told to stop: nothing is started
    assert len(logic.load_results(str(cut / "results.jsonl"))) == 1
    os.remove(cut / "STOP")
    capsys.readouterr()
    assert tool.main([*run, "--out", str(cut)]) == 0
    assert "1 schon gemessen, 1 offen" in capsys.readouterr().out
    assert tool.main(["compare", str(out / "results.jsonl"), str(cut / "results.jsonl")]) == 0
    again = logic.load_results(str(cut / "results.jsonl"))
    assert {k: logic.comparable(v) for k, v in again.items()} == {k: logic.comparable(v) for k, v in results.items()}
    assert tool.main([*run, "--out", str(cut)]) == 0                 # finished: nothing left to do
    assert "2 schon gemessen, 0 offen" in capsys.readouterr().out

    assert tool.main(["summary", *args, "--out", str(out)]) == 0
    text = capsys.readouterr().out
    assert "Gemessen: 2 Aufnahmen" in text and "Fehlalarme: 0" in text and "Falsche Map: 0" in text
    assert "right 1" in text and "absent 1" in text
    assert tool.fingerprint(str(folder)) == before
