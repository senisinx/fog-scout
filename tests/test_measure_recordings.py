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
    describe a look – no building block it could decide with by itself (a line search, a darkness test …)."""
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
                    ("detector", "MIN_NAME_CHARS"), ("detector", "has_bars"), ("detector", "viewport")}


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
    assert (wrong["in_pre_roll"], wrong["then_true"]) == (False, 9.0)
    # a pre-roll joined in front: what is decided inside it is said to be there (the round's banner follows it)
    joined = item(pre_s=57.0, seconds=680.0, rec_seconds=625.0)
    early = logic.judge_banner(replayed(found(56.4, "grim-pantry"), found(57.2, "coal-tower"), seconds=680.0), joined)
    assert (early["verdict"], early["in_pre_roll"], early["then_true"]) == ("wrong", True, 57.2)
    assert logic.judge_banner(replayed(found(57.2), seconds=680.0), joined)["in_pre_roll"] is False
    assert logic.judge_banner(replayed(named=[0.4, 0.6]), it)["verdict"] == "unread"
    assert logic.judge_banner(replayed(named=[400.0]), it)["verdict"] == "absent"      # a line mid-match: no banner
    assert logic.judge_banner(replayed(), it)["verdict"] == "absent"
    assert logic.judge_banner(replayed(found()), logic.Item("1.0", 1.0, "a.mp4"))["verdict"] == "no_truth"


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


# ------------------------------------------------------------------ the whole tool on a real (artificial) video
def write_video(path, frames, ffmpeg, fps=10):
    """The frames as an H.264 file, each shown twice (10 frames a second: the tool takes every second one)."""
    proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
                             "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "ultrafast",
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
    run = ["run", *args, "--assume-after", "3"]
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
