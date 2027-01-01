"""Measure the detection on own recordings: round end and map banner, as the program would have seen them.

A recording is replayed through the program's own detection loop (``worker.DetectionWorker._run``, the path of
``--simulate``): its frames come instead of the screen, the video's time instead of the clock. Nothing of the
detection is copied – banner reading, round-end looks, the trackers and every threshold are the program's. What the
tool adds from outside, for the time of a replay and only in its own process (nothing in fogscout/ is changed):

* ``worker.time``        → ``Clock``: the video's time (a wait is the video moving on);
* ``worker.ImageSource`` → ``VideoSource``: the frame on screen at that time, read with the ffmpeg of
  imageio-ffmpeg 0.6.0 (``obsrec.ffmpeg_exe``), only from the user's own recording files, read-only;
* ``worker.BannerReader`` / ``OutOfMatchWatcher`` / ``MatchEndTracker`` → subclasses that hand every call to the
  program's method unchanged and only write down what it returned;
* the App's part (a decided map goes on display, a round end takes it off) is a small stand-in, ``Replay.event``;
* ``_report`` and ``_tick_failed`` of the one worker instance → the same methods, called unchanged, after the look
  that raised is written down (a look that raises is dropped by the program and the round goes on – the result
  says so: ``tick_errors``).

It reads the recordings folder only (never ``recindex.load_index``, which renames an old index there), writes only
below ``--out`` and opens no connection. Pictures of the game show player names: whatever the replay keeps
(``work/``: the program's own ``debug/midmatch`` sightings) stays in ``--out`` – never in the repository.

What a video cannot tell (reported apart, never papered over): the mouse pointer (no menu pause, no pointer cue);
our own windows, where they were recorded with the picture, cannot be blacked out as they are live; scaled-down
recordings; compression; frames of a variable frame rate are taken at fixed times. A pre-roll joined in front of
a round shows the end of another round: what is decided in it is listed apart, never judged.

    .venv\\Scripts\\python tools\\measure_recordings.py run --recordings "D:\\Videos\\Fog Scout" --truth truth.jsonl
        --inventory inventory.jsonl --out D:\\messung --sample 40 --threads 8
    .venv\\Scripts\\python tools\\measure_recordings.py run … --threads 16          # all; started again: goes on
    .venv\\Scripts\\python tools\\measure_recordings.py summary --recordings … --truth … --inventory … --out D:\\messung
    .venv\\Scripts\\python tools\\measure_recordings.py compare D:\\messung\\results.jsonl D:\\messung2\\results.jsonl
    .venv\\Scripts\\python tools\\measure_recordings.py fingerprint "D:\\Videos\\Fog Scout"   # before and after
    .venv\\Scripts\\python tools\\measure_recordings.py picture --recordings … --inventory … --out D:\\bild
    .venv\\Scripts\\python tools\\measure_recordings.py summary … --out D:\\messung --picture D:\\bild\\picture.jsonl

``picture`` is a pass of its own, apart from the replay: a few frames from the middle of every recording, and what
the program's own functions say about the game picture in them (``detector.viewport``, ``has_bars``,
``letterbox_rows``, the worker's bars above and below) – one line per recording, by its start time.

A run stops cleanly when a file named STOP appears in ``--out`` (the recordings under way are finished) or at once
with Ctrl+C; either way the next start goes on with what is missing.
"""
from __future__ import annotations

import argparse
import collections
import contextlib
import hashlib
import json
import os
import queue
import re
import statistics
import subprocess
import sys
import time as _time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import measure_logic as logic  # noqa: E402
from fogscout.diagnose import tail  # noqa: E402

RESULTS = "results.jsonl"
STOP = "STOP"
CUES_KEPT = 600             # round-end looks with a cue kept per recording (more are only counted)
NAMED_KEPT = 400            # banner looks that read a name kept per recording
ALIVE_EVERY = 256           # ticks between two looks whether the starting process is still there
ERRORS_KEPT = 200           # looks that raised kept per recording (more are only counted)
WHOLE_TICK = "Erkennung"    # what the worker calls a tick that raised as a whole (its ``_tick_failed``)
TASKS_PER_CHILD = 8         # recordings one replay process takes before a fresh one follows it
JUDGED = "judged.jsonl"     # the summary's line per recording (start time, verdicts – no file name)
PICTURES = "picture.jsonl"  # the picture table: one line per recording (start time, sizes – no file name)


# ---------------------------------------------------------------- the video's time instead of the clock
class Clock:
    """What ``fogscout.worker`` sees as its ``time`` module during a replay. Time only passes when the loop waits
    (``sleep`` – a look takes no time), in whole microseconds: the looks of a replay fall on the same video frames
    in every run. A tick formatted with ``strftime`` reads as the time in the video (the base is a UTC midnight)."""
    BASE = 864_000_000

    def __init__(self):
        self.micros = 0

    @property
    def video(self) -> float:
        return self.micros / 1e6

    def time(self) -> float:
        return self.BASE + self.micros / 1e6

    monotonic = time

    def sleep(self, seconds) -> None:
        self.micros += max(0, round(float(seconds or 0.0) * 1e6))

    def gmtime(self, t=None):
        return _time.gmtime(self.time() if t is None else t)

    localtime = gmtime

    def strftime(self, fmt, when=None) -> str:
        return _time.strftime(fmt, self.gmtime() if when is None else when)

    def __getattr__(self, name):            # perf_counter, thread_time …: how long a look really took
        return getattr(_time, name)


class Commands:
    """The worker's command queue during a replay: nobody sends commands, and waiting for one is the video moving
    on – after the App's stand-in has answered what the tick posted (live: within 50 ms, before the next look)."""

    def __init__(self, clock: Clock, between):
        self.clock, self.between = clock, between
        self.items = collections.deque()

    def put(self, item) -> None:
        self.items.append(item)

    def get_nowait(self):
        if self.items:
            return self.items.popleft()
        raise queue.Empty

    def get(self, timeout=None):
        if self.items:
            return self.items.popleft()
        self.between()
        self.clock.sleep(timeout)
        raise queue.Empty


def decode_command(ffmpeg: str, path: str, rate: int, threads: int, retime: float = 0.0) -> list:
    """ffmpeg: the video as raw BGR frames at ``rate`` a second on stdout – nothing else read, nothing written.
    The colours are converted after the frames are picked (as tools/score_frames.py does it). ``retime``: the
    frames' own times are broken – they are taken in their order at this many a second instead."""
    from fogscout.obsrec import media_input
    pick = (f"setpts=N/({retime:g}*TB)," if retime > 0 else "") + f"fps={int(rate)},format=bgr24"
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-threads", str(max(1, int(threads))),
            *media_input(path), "-an", "-sn", "-dn", "-filter_threads", "1", "-vf", pick,
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]


CODEC_RE = re.compile(rb"Video: (\w+)")
TBR_RE = re.compile(rb"(\d+(?:\.\d+)?) tbr")
RETIME_FROM = 0.02          # average and nominal frame rate further apart than this share: the times are broken


def header(path: str, ffmpeg: str, run=subprocess.run) -> dict:
    """Size, length, codec and frame rates from ``ffmpeg -i`` (the program's own patterns, ``clipedit``; codec and
    the nominal rate "tbr" besides). ``retime`` > 0: the average rate is not the nominal one – seen on recordings
    joined from pre-roll and round, whose second part carries the times of a fraction of a second; their frames
    are complete and in order, so they are replayed at the nominal rate."""
    from fogscout import clipedit
    from fogscout.obsrec import media_input
    try:
        p = run([ffmpeg, "-hide_banner", *media_input(path)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except (OSError, subprocess.TimeoutExpired):
        return {}
    err = p.stderr or b""
    size, dur, fps = clipedit.SIZE_RE.search(err), clipedit.DURATION_RE.search(err), clipedit.FPS_RE.search(err)
    codec, tbr = CODEC_RE.search(err), TBR_RE.search(err)
    if not (size and dur):
        return {}
    out = {"w": int(size.group(1)), "h": int(size.group(2)),
           "seconds": round(int(dur.group(1)) * 3600 + int(dur.group(2)) * 60 + float(dur.group(3)), 2),
           "fps": float(fps.group(1)) if fps else 0.0, "tbr": float(tbr.group(1)) if tbr else 0.0,
           "codec": codec.group(1).decode("ascii", "replace") if codec else ""}
    out["retime"] = out["tbr"] if out["tbr"] > 0 and abs(out["fps"] - out["tbr"]) > RETIME_FROM * out["tbr"] else 0.0
    return out if out["w"] > 0 and out["h"] > 0 and out["seconds"] > 0 else {}


class VideoSource:
    """The frames of one recording in the place of ``capture.ImageSource``: ``current()`` is the frame on screen at
    the clock's time. ``stream`` gives raw BGR frames of ``width``×``height`` at ``rate`` a second (ffmpeg's
    stdout, or any object with ``readinto``); at its end ``on_end`` is called and the worker stops."""

    def __init__(self, stream, width: int, height: int, rate: int, clock: Clock, on_end=lambda: None):
        import numpy as np
        self._np = np
        self.stream, self.width, self.height, self.rate = stream, int(width), int(height), int(rate)
        self.clock, self.on_end = clock, on_end
        self.need = self.width * self.height * 3
        self.index = -1                     # the frame held
        self.frame = None
        self.ended = False
        self.read_s = 0.0                   # time spent waiting for frames (decoding)
        self.frames = 0                     # frames taken from the stream
        self._skip = bytearray(self.need)

    def _fill(self, buf) -> bool:
        view, got = memoryview(buf), 0
        while got < self.need:
            n = self.stream.readinto(view[got:])
            if not n:
                return False
            got += n
        self.frames += 1
        return True

    def current(self):
        if self.ended:
            return None
        want = logic.frame_at(self.clock.micros, self.rate)
        if want == self.index and self.frame is not None:
            return self.frame
        t0 = _time.perf_counter()
        try:
            while self.index < want - 1:                    # frames no look falls on
                if not self._fill(self._skip):
                    return self._end()
                self.index += 1
            buf = bytearray(self.need)                      # its own memory: a look may keep (part of) a frame
            if not self._fill(buf):
                return self._end()
        finally:
            self.read_s += _time.perf_counter() - t0
        self.index = want
        self.frame = self._np.frombuffer(buf, self._np.uint8).reshape(self.height, self.width, 3)
        return self.frame

    def _end(self):
        self.ended, self.frame = True, None
        self.on_end()
        return None


# ---------------------------------------------------------------- one replay
class Replay:
    """One recording through the program's detection loop. The App's part is played here, as little of it as the
    worker needs (``App._event``: "detected" → ``show_map``/``_watch``, "match_end" → the map goes, "menu")."""

    def __init__(self, root: str, data_dir: str, clock: Clock | None = None, assume_at: float | None = None,
                 languages=None, alive=lambda: True):
        from fogscout import config, roundtimer
        from fogscout.catalog import Catalog
        self.root, self.data_dir = root, data_dir
        self.clock = clock or Clock()
        self.assume_at = assume_at          # video second to put the round's map on display, None: never
        self.alive = alive
        os.makedirs(data_dir, exist_ok=True)
        self.settings = config.Settings(os.path.join(data_dir, "settings.json"))     # a new file: the defaults
        # none of the two changes what is detected: the corpus would keep every banner picture, the score looks
        # are another stage (and cost a look every 0.25 s)
        self.settings.set("corpus_save", False)
        self.settings.set("score_track", False)
        if languages:
            self.settings.set("languages", list(languages))
        self.catalog = Catalog(root, self.settings.get("languages") or ["en"], data_dir=data_dir)
        self.round = roundtimer.RoundTimer()
        self.posted = queue.Queue()
        self.worker = None
        self.tracker = None                 # the loop's MatchEndTracker (set by the spy)
        self.events = []                    # what the worker posted, with the video second
        self.cues, self.cue_count = [], 0
        self.looks = 0                      # round-end looks
        self.banner = {"lines": 0, "first": None, "last": None, "named": [], "named_count": 0, "best_fit": None}
        self.bar_left, self.bar_right = [], []
        self.gen = 0
        self.current = None                 # (map id, layout) on display
        self.hidden = True                  # … taken off after its round
        self.menu_paused = False
        self.ticks = 0
        self.peak = 0
        self.stopped = None                 # why the replay was cut short (the starting process is gone)
        self.errors, self.error_count = [], 0       # looks that raised (the worker drops them and goes on)
        self.on_look = None                 # (video second, frame, observation) of every round-end look (tests)
        self.on_banner = None               # (video second, line, reading) of every banner look (tests)

    # ---- what the spies write down
    def looked(self, frame, ob) -> None:
        from fogscout import detector
        self.looks += 1
        vt = self.clock.video
        if self.on_look is not None:
            self.on_look(vt, frame, ob)
        if ob.reason:
            self.cue_count += 1
            if len(self.cues) < CUES_KEPT:
                self.cues.append({"vt": vt, "reason": ob.reason, "sure": bool(ob.sure), "alone": bool(ob.alone),
                                  "continue_fit": None if ob.continue_fit is None else round(ob.continue_fit, 2),
                                  "currency": [ob.currency_groups, ob.currency_digits],
                                  "loading": bool(ob.loading), "static": bool(ob.static), "dark": bool(ob.dark),
                                  "full_width": bool(ob.full_width), "heading": bool(ob.heading),
                                  "look": ob.describe()})
        elif not (ob.full_width or ob.wide or ob.heading) and detector.has_bars(frame):
            left, right = bar_ink(frame)                # a look of the trial: are its side bars black?
            self.bar_left.append(left)
            self.bar_right.append(right)

    def banner_look(self, sep, res) -> None:
        from fogscout import detector
        from fogscout.textnorm import name_chars
        if self.on_banner is not None:
            self.on_banner(self.clock.video, sep, res)
        if sep is None:
            return
        b, vt = self.banner, self.clock.video
        b["lines"] += 1
        b["first"] = vt if b["first"] is None else b["first"]
        b["last"] = vt
        if res is not None and name_chars(res.name_text) >= detector.MIN_NAME_CHARS:
            b["named_count"] += 1
            if len(b["named"]) < NAMED_KEPT:
                b["named"].append(vt)
            b["best_fit"] = round(max(res.name_fit, b["best_fit"] if b["best_fit"] is not None else -1e9), 2)

    def failed(self, look: str, text: str) -> None:
        """A look raised: which one, at which video second, kind and place of the exception (no picture content)."""
        self.error_count += 1
        if len(self.errors) < ERRORS_KEPT:
            self.errors.append({"vt": self.clock.video, "look": look, **logic.failure(text)})

    # ---- the App's part
    def between(self) -> None:
        now = self.clock.video
        while True:
            try:
                ev = self.posted.get_nowait()
            except queue.Empty:
                break
            self.event(ev.kind, ev.data, now)
        if self.assume_at is not None and self.gen == 0 and now >= self.assume_at:
            self._watch()
            self.current = ("", 0)
            self.round.start(self.clock.time())
            self.events.append({"vt": now, "kind": "assumed"})
        self.ticks += 1
        if self.ticks % ALIVE_EVERY == 0:
            from fogscout import selfload
            self.peak = max(self.peak, selfload.rss_bytes())
            if not self.alive():
                self.stopped = "abgebrochen"
                self.worker.running = False

    def _watch(self) -> None:                # App._watch("auto")
        self.gen += 1
        w = self.worker
        w.map_kept = False
        w.watch_gen = (self.gen, "auto")
        w.map_on_screen = True
        self.hidden = self.menu_paused = False

    def event(self, kind: str, d: dict, now: float) -> None:
        base = self.clock.BASE
        if kind in ("menu", "match_end") and d.get("gen") not in (None, self.gen):
            self.events.append({"vt": now, "kind": kind + "_old"})       # about a map no longer on display
            return
        if kind == "detected":
            if d["map_id"] not in self.catalog.maps:
                return
            restarted = self.round.detected(self.clock.time())
            same = (not restarted and self.current == (d["map_id"], d["variant"]) and not self.hidden
                    and not self.menu_paused)
            if not same:
                self._watch()
                self.current = (d["map_id"], d["variant"])
            self.events.append({"vt": now, "kind": kind, "map_id": d["map_id"], "variant": d["variant"],
                                "p": round(float(d["probability"]), 4),
                                "variant_p": round(float(d["variant_probability"]), 4),
                                "fit": round(float(d["name_fit"]), 2), "unsure": bool(d["unsure"]),
                                "frames": d["frames"], "latency": round(float(d["latency"]), 2), "shown": not same})
        elif kind == "match_end":
            self.round.stop(d.get("t") or self.clock.time())
            if self.current is not None and not self.hidden:
                self.hidden, self.menu_paused = True, False
                self.worker.map_on_screen = self.worker.map_kept = False        # App._tell_worker_map
            self.events.append({"vt": now, "kind": kind, "reason": d.get("reason"), "role": d.get("role"),
                                "end_vt": None if d.get("t") is None else round(d["t"] - base, 2)})
        elif kind == "menu":
            if d.get("on"):
                if self.current is not None and not self.hidden:
                    self.menu_paused = True
            else:
                self.menu_paused = False
            self.events.append({"vt": now, "kind": kind, "on": bool(d.get("on"))})
        elif kind in ("unknown", "ignored"):
            # text that fits no map is whatever stood on the screen: only its length is kept
            self.events.append({"vt": now, "kind": kind, "chars": len(d.get("name_text") or ""),
                                "map_id": d.get("map_id"), "fit": d.get("name_fit"), "frames": d.get("frames")})
        elif kind == "queue":
            self.events.append({"vt": now, "kind": kind, "what": d.get("what"), "role": d.get("role")})
        elif kind in ("banner", "match_start", "banner_missed", "result_role", "game_language"):
            self.events.append({"vt": now, "kind": kind, **{k: d[k] for k in ("role", "code", "map_id") if k in d}})
        elif kind in ("warn", "error"):
            self.events.append({"vt": now, "kind": kind, "text": tail(d.get("text"), 400)})

    # ---- run
    def spies(self):
        """Subclasses of the program's reader, watcher and tracker that only write down what the program's own
        methods returned."""
        from fogscout import detector, matchend
        replay = self

        class Reader(detector.BannerReader):
            def read(self, img, frame_w, frame_h, letterboxed=False, bars=None, dim=False, now=None):
                sep, res = super().read(img, frame_w, frame_h, letterboxed=letterboxed, bars=bars, dim=dim, now=now)
                replay.banner_look(sep, res)
                return sep, res

        class Watcher(detector.OutOfMatchWatcher):
            def observe(self, frame, ignore=None):
                ob = super().observe(frame, ignore)
                replay.looked(frame, ob)
                return ob

        class Tracker(matchend.MatchEndTracker):
            def __init__(self):
                super().__init__()
                replay.tracker = self

        return {"BannerReader": Reader, "OutOfMatchWatcher": Watcher, "MatchEndTracker": Tracker}

    def build(self):
        """The program's worker of this replay: the path of ``--simulate``."""
        from fogscout import worker
        return worker.DetectionWorker(self.root, self.settings, self.catalog, self.posted, simulate="video",
                                      data_dir=self.data_dir)

    def stand_ins(self, source) -> dict:
        """What ``fogscout.worker`` sees under its own names for the time of the replay."""
        return dict(time=self.clock, ImageSource=lambda *_a, **_k: source, **self.spies())

    def run(self, source_for) -> None:
        """Replay to the end of the video. ``source_for(clock, on_end)`` gives the ``VideoSource``."""
        from fogscout import worker
        w = self.build()
        self.worker = w
        w.commands = Commands(self.clock, self.between)
        report, tick_failed = w._report, w._tick_failed       # the worker's own handling of a look that raised …

        def reported(key, text):                # … one step of a tick (its own handler caught it; the tick goes on)
            if key != WHOLE_TICK:
                self.failed(key, text)
            return report(key, text)

        def failed(text, fails):                # … or the tick as a whole
            self.failed(WHOLE_TICK, text)
            return tick_failed(text, fails)

        w._report, w._tick_failed = reported, failed            # called on unchanged, only written down
        source = source_for(self.clock, lambda: setattr(w, "running", False))
        with patched(worker, **self.stand_ins(source)):
            w._run()
        self.between()                       # what the last tick posted
        if w._broken:
            self.events.append({"vt": self.clock.video, "kind": "error", "text": tail(w._broken, 400)})

    def result(self) -> dict:
        t = self.tracker
        return {
            "events": self.events,
            "watched": self.gen > 0,
            "cues": self.cues, "cue_count": self.cue_count, "looks": self.looks,
            "banner": self.banner,
            "bars": {"looks": len(self.bar_left),
                     "left": round(statistics.median(self.bar_left), 4) if self.bar_left else None,
                     "right": round(statistics.median(self.bar_right), 4) if self.bar_right else None},
            "end_state": None if t is None else {"active": bool(t.active), "armed": bool(t.armed),
                                                 "ended": bool(t.ended), "candidate": t.candidate,
                                                 "streak": int(t.streak), "reason": t.end_reason},
            "tick_errors": self.errors, "tick_error_count": self.error_count,
            "sightings": list(self.worker.banner_history) if self.worker is not None else [],
            "last_looks": list(self.worker.end_history)[-40:] if self.worker is not None else [],
        }


@contextlib.contextmanager
def patched(module, **names):
    """``module``'s names replaced for the time of one replay, then put back."""
    before = {k: getattr(module, k) for k in names}
    for k, v in names.items():
        setattr(module, k, v)
    try:
        yield
    finally:
        for k, v in before.items():
            setattr(module, k, v)


def bar_ink(frame) -> tuple:
    """Share of lit pixels in the left and the right side bar (whole height) – only to describe the picture
    (is anything drawn beside the 16:9 game picture?), nothing is detected with it."""
    import cv2
    import numpy as np
    from fogscout import detector
    h, w = frame.shape[:2]
    bar = int(detector.viewport(w, h)[0] * (1.0 - logic.BAR_MARGIN))
    if bar <= 0:
        return 0.0, 0.0

    def share(c0, c1):
        grey = cv2.cvtColor(np.ascontiguousarray(frame[:, c0:c1]), cv2.COLOR_BGR2GRAY)
        return float((grey > logic.BAR_LIT).mean())

    return share(0, bar), share(w - bar, w)


# ---------------------------------------------------------------- one recording (in a child process)
PRIORITIES = {"idle": 0x00000040, "below": 0x00004000}      # Windows priority classes: lowest / below normal


def lower_priority(level: str = "idle") -> None:
    """This process at a low priority class (children and ffmpeg inherit it) – own process only."""
    if sys.platform == "win32":
        import ctypes
        from ctypes import wintypes
        k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        k32.SetPriorityClass.argtypes = (wintypes.HANDLE, wintypes.DWORD)
        k32.SetPriorityClass(k32.GetCurrentProcess(), PRIORITIES.get(level, PRIORITIES["idle"]))
    else:
        with contextlib.suppress(OSError, AttributeError):
            os.nice(19 if level == "idle" else 10)


def _child_start(level: str = "idle") -> None:
    lower_priority(level)
    with contextlib.suppress(Exception):
        import cv2
        cv2.setNumThreads(1)                # the thread budget is the decoder's and the OCR's


def _parent_alive() -> bool:
    import multiprocessing
    parent = multiprocessing.parent_process()
    return parent is None or parent.is_alive()


def cpu_seconds(proc) -> float | None:
    """CPU time a child process of ours (the decoder) has used so far – asked through the handle Popen holds;
    None where that cannot be asked (not Windows)."""
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.GetProcessTimes.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
    made, left, kernel, user = (wintypes.FILETIME() for _ in range(4))
    if not k32.GetProcessTimes(int(proc._handle), made, left, kernel, user):
        return None
    return sum((t.dwHighDateTime << 32 | t.dwLowDateTime) for t in (kernel, user)) / 1e7


def measure(path: str, key: str, params: dict, work_dir: str, assume_at: float | None, threads: int = 3,
            make=None) -> dict:
    """Replay one recording; the result line (without the truth – judging is ``measure_logic``'s). ``make``:
    another pass's replay in the place of ``Replay`` (same arguments)."""
    import fogscout
    from fogscout import selfload
    from fogscout.obsrec import ffmpeg_exe
    t0, cpu0 = _time.perf_counter(), _time.process_time()
    out = {"v": logic.VERSION, "key": key, "params": params, "ran": _time.strftime("%Y-%m-%d %H:%M:%S")}
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        return dict(out, error="ffmpeg fehlt (imageio-ffmpeg 0.6.0)")
    video = header(path, ffmpeg)
    if not video:
        return dict(out, error="nicht lesbar")
    out["video"] = video
    replay = (make or Replay)(ROOT, work_dir, assume_at=assume_at, alive=_parent_alive)
    proc = subprocess.Popen(decode_command(ffmpeg, path, params["rate"], threads, video["retime"]),
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0,
                            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    sources = []

    def source_for(clock, on_end):
        sources.append(VideoSource(proc.stdout, video["w"], video["h"], params["rate"], clock, on_end))
        return sources[0]

    code = decoder_cpu = None
    try:
        replay.run(source_for)
        with contextlib.suppress(subprocess.TimeoutExpired):
            code = proc.wait(timeout=10)     # the stream ended by itself: how ffmpeg left
        with contextlib.suppress(Exception):
            decoder_cpu = cpu_seconds(proc)
    finally:
        proc.kill()
        proc.stdout.close()
        proc.wait(timeout=30)
    with contextlib.suppress(OSError):
        os.rmdir(work_dir)                   # empty: the replay kept no picture
    if replay.stopped:
        return dict(out, error=replay.stopped, partial=True)
    src = sources[0]
    out.update(replay.result())
    video.update(frames=src.frames, replayed=round(replay.clock.video, 2), decoder_exit=code,
                 # frames the length promises: far fewer came = the video stops early or could not be decoded
                 complete=src.frames >= 0.97 * video["seconds"] * params["rate"] - 2)
    out["program"] = fogscout.__version__
    wall = _time.perf_counter() - t0
    out["perf"] = {"wall_s": round(wall, 2), "decode_s": round(src.read_s, 2), "ticks": replay.ticks,
                   # CPU seconds: this process (the loop and the OCR's threads) and the decoder
                   "cpu_s": round(_time.process_time() - cpu0, 2),
                   "decoder_cpu_s": None if decoder_cpu is None else round(decoder_cpu, 2),
                   "peak_mb": round(max(replay.peak, selfload.rss_bytes()) / 2 ** 20, 1),
                   "speed": round(replay.clock.video / wall, 2) if wall > 0 else None}
    return out


# ---------------------------------------------------------------- the game picture (a pass of its own)
def frame_command(ffmpeg: str, path: str, second: float) -> list:
    """ffmpeg: one frame near ``second`` (the key frame before it: nothing in between is decoded) as raw BGR on
    stdout – nothing else read, nothing written."""
    from fogscout.obsrec import media_input
    return [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-threads", "1", "-noaccurate_seek",
            "-ss", f"{max(0.0, float(second)):.3f}", *media_input(path), "-an", "-sn", "-dn", "-frames:v", "1",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]


def frames_at(ffmpeg: str, path: str, video: dict, seconds: list, run=subprocess.run, popen=subprocess.Popen):
    """(second, frame or None) for each of ``seconds``. A video whose frame times are broken cannot be sought in:
    it is read from its start at one frame a second (``decode_command`` with its nominal rate, as the replay
    takes it) up to the last second wanted."""
    import numpy as np
    need = video["w"] * video["h"] * 3
    quiet = getattr(subprocess, "CREATE_NO_WINDOW", 0)

    def picture(data):
        return np.frombuffer(data, np.uint8).reshape(video["h"], video["w"], 3) if len(data) == need else None

    if not video.get("retime"):
        for second in seconds:
            try:
                p = run(frame_command(ffmpeg, path, second), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                        stderr=subprocess.DEVNULL, timeout=120, creationflags=quiet)
            except (OSError, subprocess.TimeoutExpired):
                yield second, None
                continue
            yield second, picture((p.stdout or b"")[:need])
        return
    wanted = {int(second): second for second in seconds}
    proc = popen(decode_command(ffmpeg, path, 1, 1, video["retime"]), stdin=subprocess.DEVNULL,
                 stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, creationflags=quiet)
    try:
        for index in range(max(wanted, default=-1) + 1):
            data = proc.stdout.read(need)
            if len(data) < need:
                break
            if index in wanted:
                yield wanted.pop(index), picture(data)
    finally:
        proc.kill()
        proc.stdout.close()
        proc.wait(timeout=30)
    for second in wanted.values():           # the video ended before them
        yield second, None


def picture_look(frame) -> dict:
    """What the program's own measures say about one frame: is the window wider than 16:9 (``has_bars``), and the
    black bars inside the 16:9 picture it reckons with (``viewport``) – above and below (``letterbox_rows``) and,
    with the same measure on the picture turned by a quarter, left and right. The program itself never asks for
    the last (it takes the 16:9 picture for filled); here it only describes what the recording shows."""
    import numpy as np
    from fogscout import detector
    h, w = frame.shape[:2]
    vx, vw = detector.viewport(w, h)
    inner = frame[:, int(vx):int(vx + vw)]
    turned = np.ascontiguousarray(inner.transpose(1, 0, 2))
    return {"bars": bool(detector.has_bars(frame)), "rows": [int(n) for n in detector.letterbox_rows(inner)],
            "columns": [int(n) for n in detector.letterbox_rows(turned)]}


def picture_row(path: str, key: str, ffmpeg: str, make_worker, start: float = 0.0,
                looks: int = logic.PICTURE_LOOKS) -> dict:
    """The line of the picture table for one recording: the size of the file, what the program reckons with for
    it (its 16:9 picture; its bars above and below, kept and judged by a worker of its own as live: the smallest
    of the looks, ``_note_vbars`` / ``_letterboxed``) and what each look shows (``picture_look``) – the picture
    they add up to is ``measure_logic.picture_seen``'s, worked out when the table is read."""
    from fogscout import detector
    out = {"v": logic.PICTURE_VERSION, "key": key}
    video = header(path, ffmpeg)
    if not video:
        return dict(out, error="nicht lesbar")
    w, h = video["w"], video["h"]
    out.update(file=[w, h], codec=video["codec"], seconds=video["seconds"])
    wk, seen, wide = make_worker(), [], None
    for second, frame in frames_at(ffmpeg, path, video, logic.picture_times(video["seconds"], looks, start=start)):
        if frame is None:
            seen.append({"at": second})
            continue
        wk._note_vbars(frame, w, h)
        look = picture_look(frame)
        wide = look.pop("bars")
        seen.append({"at": second, **look})
    if wide is None:
        return dict(out, looks=seen, error="kein Bild")
    vx, vw = detector.viewport(w, h)
    out.update(looks=seen,
               program={"viewport": [round(float(vx), 1), round(float(vw), 1)], "bars": wide,
                        "vbars": [int(n) for n in (wk.vbars or (0, 0))[:2]],
                        "letterboxed": bool(wk._letterboxed(w, h))})
    return out


def cmd_picture(args) -> int:
    import queue as _queue
    from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
    from fogscout import fsops, worker
    from fogscout.obsrec import ffmpeg_exe
    if inside_folder(args.out, args.recordings):
        print("--out liegt im Aufnahmeordner: dorthin wird nie geschrieben.")
        return 2
    lower_priority(args.priority)            # ffmpeg inherits it
    with contextlib.suppress(Exception):
        import cv2
        cv2.setNumThreads(1)
    os.makedirs(args.out, exist_ok=True)
    ffmpeg = ffmpeg_exe()
    if not ffmpeg:
        print("ffmpeg fehlt (imageio-ffmpeg 0.6.0)")
        return 2
    base = Replay(ROOT, os.path.join(args.out, "work"))         # the program's default settings and its catalogue

    def make_worker():
        return worker.DetectionWorker(ROOT, base.settings, base.catalog, _queue.Queue(), simulate="video",
                                      data_dir=base.data_dir)

    jobs = max(1, int(args.threads))         # a job: one ffmpeg with one decoding thread, then the look
    items = chosen(load_items(args), args)
    table = os.path.join(args.out, PICTURES)
    done = logic.load_pictures(table)
    todo = [it for it in items if it.key not in done or (args.retry and done[it.key].get("error"))]
    print(f"{len(items)} Aufnahmen gewählt, {len(items) - len(todo)} schon gelesen, {len(todo)} offen · "
          f"{jobs} nebeneinander, Priorität {args.priority}", flush=True)
    stop_file = os.path.join(args.out, STOP)
    started, n = _time.perf_counter(), 0
    waiting, running = collections.deque(todo), {}
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        while waiting or running:
            while waiting and len(running) < jobs and not os.path.exists(stop_file):
                it = waiting.popleft()
                path = fsops.rel_path(args.recordings, it.file)
                if path is None or not os.path.isfile(path):
                    logic.append_result(table, {"v": logic.PICTURE_VERSION, "key": it.key, "error": "Datei fehlt"})
                    continue
                running[pool.submit(picture_row, path, it.key, ffmpeg, make_worker, it.pre_s)] = it
            if not running:
                break
            finished, _rest = wait(running, timeout=5.0, return_when=FIRST_COMPLETED)
            for fut in finished:
                it = running.pop(fut)
                try:
                    row = fut.result()
                except Exception as e:
                    row = {"v": logic.PICTURE_VERSION, "key": it.key, "error": f"{type(e).__name__}: {e}"}
                logic.append_result(table, row)
                n += 1
                if n % 25 == 0 or not (waiting or running):
                    print(f"[{n}/{len(todo)}] nach {_time.perf_counter() - started:.0f} s", flush=True)
    if os.path.exists(stop_file):
        print(f"Angehalten (Datei {STOP}); {len(waiting)} Aufnahmen offen. Datei löschen und neu starten.")
    counts = logic.picture_sizes(logic.load_pictures(table).values())
    for name in sorted(counts):
        print(f"  {name}: {counts[name]}")
    return 0


# ---------------------------------------------------------------- the run
def load_items(args) -> list:
    index = args.index or os.path.join(args.recordings, "fogscout-recordings.jsonl")
    items = logic.index_items(index)
    truth = logic.read_jsonl(args.truth) if args.truth else []
    inventory = logic.read_jsonl(args.inventory) if args.inventory else []
    return logic.join_tables(items, truth, inventory)


def chosen(items: list, args) -> list:
    if getattr(args, "keys", None):
        want = {logic.key_of(float(k)) for k in args.keys.split(",") if k.strip()}
        return [it for it in items if it.key in want]
    if getattr(args, "sample", 0):
        pool = [it for it in items if it.sure and it.true.get("own_seconds") is not None and it.true.get("map_id")]
        return logic.pick_sample(pool or items, args.sample, args.seed)
    return items


def run_params(args) -> dict:
    """What decides a result (kept with it): threads and jobs change the speed, not the frames."""
    return {"rate": int(args.rate), "assume_after": float(args.assume_after)}


def inside_folder(path: str, folder: str) -> bool:
    """``path`` is ``folder`` or lies below it (links followed, upper and lower case as the system takes them)."""
    a, b = (os.path.normcase(os.path.realpath(p)) for p in (path, folder))
    try:
        return os.path.commonpath([a, b]) == b
    except ValueError:                      # another drive
        return False


def cmd_run(args, job=None, table: str = RESULTS, params: dict | None = None) -> int:
    """``job``, ``table``, ``params``: another pass over the recordings (its replay of one recording, its result
    list, what decides its results) run, stopped and gone on with exactly as this one."""
    import multiprocessing
    from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
    from fogscout import fsops
    if inside_folder(args.out, args.recordings):        # asked before anything is made: not even the folder
        print("--out liegt im Aufnahmeordner: dorthin wird nie geschrieben.")
        return 2
    lower_priority(args.priority)
    os.makedirs(args.out, exist_ok=True)
    jobs, per = logic.plan_threads(args.threads, args.decoder_threads)
    job = job or measure
    params = params or run_params(args)
    items = chosen(load_items(args), args)
    results_path = os.path.join(args.out, table)
    done = logic.load_results(results_path)
    todo = logic.pending(items, done, params, args.retry)
    total_s = sum(it.seconds for it in todo)
    print(f"{len(items)} Aufnahmen gewählt, {len(items) - len(todo)} schon gemessen, {len(todo)} offen "
          f"({total_s / 3600:.2f} h Video) · {jobs} Läufe × ({per} Decoder-Threads + Erkennung), Priorität {args.priority}",
          flush=True)
    stop_file = os.path.join(args.out, STOP)
    started, n, video_s = _time.perf_counter(), 0, 0.0
    waiting = collections.deque(todo)
    running = {}
    # a replay process is replaced after a few recordings: each replay builds the program's reader anew, and what
    # the last ones held is not all given back (measured: about 8 MB more per recording)
    pool = ProcessPoolExecutor(max_workers=jobs, initializer=_child_start, initargs=(args.priority,),
                               mp_context=multiprocessing.get_context("spawn"), max_tasks_per_child=TASKS_PER_CHILD)
    try:
        while waiting or running:
            while waiting and len(running) < jobs and not os.path.exists(stop_file):
                it = waiting.popleft()
                path = fsops.rel_path(args.recordings, it.file)
                if path is None or not os.path.isfile(path):
                    logic.append_result(results_path, {"v": logic.VERSION, "key": it.key, "params": params,
                                                       "error": "Datei fehlt"})
                    continue
                assume = None if it.by_hand else it.pre_s + params["assume_after"]
                work = os.path.join(args.out, "work", it.key.replace(".", "_"))
                running[pool.submit(job, path, it.key, params, work, assume, per)] = it
            if not running:
                break
            finished, _rest = wait(running, timeout=5.0, return_when=FIRST_COMPLETED)
            for fut in finished:
                it = running.pop(fut)
                try:
                    res = fut.result()
                except Exception as e:           # a replay that broke is a result too (and a finding)
                    res = {"v": logic.VERSION, "key": it.key, "params": params, "error": f"{type(e).__name__}: {e}"}
                if res.get("partial"):
                    continue
                logic.append_result(results_path, res)
                n += 1
                video_s += float((res.get("video") or {}).get("seconds") or 0.0)
                took = _time.perf_counter() - started
                perf = res.get("perf") or {}
                print(f"[{n}/{len(todo)}] {logic.when(it.t)} · {it.size} · "
                      + (res["error"] if res.get("error") else
                         f"{(res.get('video') or {}).get('seconds', 0):.0f} s Video in {perf.get('wall_s', 0):.0f} s "
                         f"({perf.get('speed')}×) · {len(res.get('events') or ())} Ereignisse")
                      + f" · gesamt {video_s / took:.1f}× Echtzeit", flush=True)
        if os.path.exists(stop_file):
            print(f"Angehalten (Datei {STOP}); {len(waiting)} Aufnahmen offen. Datei löschen und neu starten.")
    except KeyboardInterrupt:
        print("Abgebrochen – der nächste Start macht weiter.")
        for p in list(getattr(pool, "_processes", {}).values()):
            p.terminate()
        pool.shutdown(wait=False, cancel_futures=True)
        return 130
    pool.shutdown()
    took = _time.perf_counter() - started
    if n:
        print(f"Fertig: {n} Aufnahmen, {video_s / 3600:.2f} h Video in {took / 60:.1f} min "
              f"= {video_s / took:.1f}× Echtzeit mit {jobs} Läufen.")
    return 0


def cmd_summary(args) -> int:
    if inside_folder(args.out, args.recordings):
        print("--out liegt im Aufnahmeordner: dorthin wird nie geschrieben.")
        return 2
    items = load_items(args)
    results = logic.load_results(os.path.join(args.out, RESULTS))
    for it in items:                         # without an inventory: the size the replay read
        r = results.get(it.key)
        if it.inventory is None and r and r.get("video"):
            it.inventory = {"w": r["video"]["w"], "h": r["video"]["h"], "fps": r["video"]["fps"],
                            "seconds": r["video"]["seconds"]}
    table = args.picture or os.path.join(args.out, PICTURES)       # read only – it may lie in another folder
    pictures = logic.load_pictures(table) if os.path.isfile(table) else None
    if args.picture and pictures is None:
        print("--picture: die Tabelle fehlt.")
        return 2
    s = logic.summarise(items, results, args.early, args.early_guessed, args.late, pictures)
    jobs, _per = logic.plan_threads(args.threads, args.decoder_threads)
    text = logic.report(s, sum(it.seconds for it in items), jobs)
    print(text)
    with open(os.path.join(args.out, "summary.txt"), "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    with open(os.path.join(args.out, JUDGED), "w", encoding="utf-8", newline="\n") as fh:
        for row in s.rows:
            fh.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    return 0


def cmd_compare(args) -> int:
    a, b = logic.load_results(args.a), logic.load_results(args.b)
    both = sorted(a.keys() & b.keys())
    differ = [k for k in both if logic.comparable(a[k]) != logic.comparable(b[k])]
    print(f"{len(both)} Aufnahmen in beiden Listen, {len(a.keys() - b.keys())} nur in der ersten, "
          f"{len(b.keys() - a.keys())} nur in der zweiten; verschieden: {len(differ)}")
    for k in differ[:20]:
        one, other = logic.comparable(a[k]), logic.comparable(b[k])
        fields = sorted(f for f in set(one) | set(other) if one.get(f) != other.get(f))
        print(f"  {logic.when(float(k))}: {', '.join(fields)}")
    return 1 if differ or not both else 0


def fingerprint(folder: str) -> tuple:
    """(files, bytes, digest, rows) of everything below ``folder``: names, sizes and change times in one SHA-256 –
    the same before and after a run means nothing was added, removed, renamed or written. Reads no file's content."""
    h, files, size = hashlib.sha256(), 0, 0
    rows = []
    for base, dirs, names in os.walk(folder):
        dirs.sort()
        for name in sorted(names):
            st = os.stat(os.path.join(base, name))
            rows.append((os.path.relpath(os.path.join(base, name), folder), st.st_size, st.st_mtime_ns))
        rows.append((os.path.relpath(base, folder) + os.sep, 0, os.stat(base).st_mtime_ns))
    rows.sort()
    for name, n, mtime in rows:
        h.update(f"{name}\0{n}\0{mtime}\n".encode("utf-8", "surrogatepass"))
        files += not name.endswith(os.sep)
        size += n
    return files, size, h.hexdigest(), rows


def cmd_fingerprint(args) -> int:
    if args.list and inside_folder(args.list, args.folder):
        print("--list liegt im geprüften Ordner: dorthin wird nie geschrieben.")
        return 2
    files, size, digest, rows = fingerprint(args.folder)
    print(f"{files} Dateien, {size} Bytes, {digest}")
    if args.list:                            # the names stay in a file of the caller's choice (never printed)
        with open(args.list, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False)
    return 0


def cmd_inventory(args) -> int:
    """A few lines of the inventory against what this tool reads from the files' headers."""
    import random
    from fogscout import fsops
    from fogscout.obsrec import ffmpeg_exe
    items = [it for it in load_items(args) if it.inventory]
    random.Random(args.seed).shuffle(items)
    ffmpeg, same, checked = ffmpeg_exe(), 0, 0
    for it in items[:args.count]:
        path = fsops.rel_path(args.recordings, it.file)
        info = header(path, ffmpeg) if path else {}
        checked += 1
        if not info:
            print(f"  {logic.when(it.t)}: nicht lesbar")
            continue
        inv = it.inventory
        ok = (info["w"] == inv.get("w") and info["h"] == inv.get("h") and info["codec"] == inv.get("codec")
              and abs(info["fps"] - float(inv.get("fps") or 0)) < 0.5
              and abs(info["seconds"] - float(inv.get("seconds") or 0)) < 0.5)
        same += ok
        if not ok:
            print(f"  {logic.when(it.t)}: Tabelle {inv.get('w')}×{inv.get('h')} {inv.get('codec')} {inv.get('fps')} "
                  f"{inv.get('seconds')} s, gelesen {info['w']}×{info['h']} {info['codec']} {info['fps']} "
                  f"{info['seconds']} s")
    print(f"{same} von {checked} Zeilen der Bestandsaufnahme stimmen mit der eigenen Lesung überein.")
    return 0 if same == checked else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Erkennung (Rundenende, Map-Banner) gegen eigene Aufnahmen messen")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def tables(p, threads=8):
        p.add_argument("--recordings", required=True, help="Aufnahmeordner (wird nur gelesen)")
        p.add_argument("--index", help="Index-Datei (Standard: fogscout-recordings.jsonl im Aufnahmeordner)")
        p.add_argument("--truth", help="Wahrheitstabelle (JSON-Zeilen, Schlüssel t)")
        p.add_argument("--inventory", help="Bestandsaufnahme (JSON-Zeilen, Schlüssel t)")
        p.add_argument("--threads", type=int, default=threads, help=f"Threads zusammen (Standard {threads})")
        p.add_argument("--decoder-threads", type=int, default=3, help="ffmpeg-Threads je Lauf (Standard 3)")
        p.add_argument("--seed", type=int, default=0)

    p = sub.add_parser("run", help="messen (fortsetzbar)")
    tables(p)
    p.add_argument("--out", required=True, help="Ausgabeordner (ausserhalb des Aufnahmeordners)")
    p.add_argument("--sample", type=int, default=0, help="nur eine Stichprobe dieser Grösse")
    p.add_argument("--keys", help="nur diese Aufnahmen (t, durch Komma getrennt)")
    p.add_argument("--rate", type=int, default=5,
                   help="Bilder je Sekunde aus dem Video = scans_per_second des Programms (Standard 5)")
    p.add_argument("--assume-after", type=float, default=logic.ASSUME_AFTER_S,
                   help="Sekunden ohne Banner, nach denen die Map als angezeigt gilt")
    p.add_argument("--retry", action="store_true", help="nicht messbare Aufnahmen erneut versuchen")
    p.add_argument("--priority", choices=sorted(PRIORITIES), default="idle",
                   help="Prozesspriorität: idle (niedrigste, Standard) oder below (niedriger als normal)")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("summary", help="Ergebnisliste gegen die Wahrheit auswerten")
    tables(p)
    p.add_argument("--out", required=True)
    p.add_argument("--early", type=float, default=logic.EARLY_S)
    p.add_argument("--early-guessed", type=float, default=logic.EARLY_GUESSED_S)
    p.add_argument("--late", type=float, default=logic.LATE_S)
    p.add_argument("--picture", help="Tabelle des Spielbilds (Standard: picture.jsonl im Ausgabeordner, wenn da)")
    p.set_defaults(func=cmd_summary)

    p = sub.add_parser("picture", help="das Spielbild je Aufnahme aus ein paar Bildern ihrer Mitte (fortsetzbar)")
    tables(p, threads=4)
    p.add_argument("--out", required=True, help="Ausgabeordner (ausserhalb des Aufnahmeordners)")
    p.add_argument("--keys", help="nur diese Aufnahmen (t, durch Komma getrennt)")
    p.add_argument("--retry", action="store_true", help="nicht lesbare Aufnahmen erneut versuchen")
    p.add_argument("--priority", choices=sorted(PRIORITIES), default="idle")
    p.set_defaults(func=cmd_picture)

    p = sub.add_parser("compare", help="zwei Ergebnislisten vergleichen (ohne Laufzeiten)")
    p.add_argument("a")
    p.add_argument("b")
    p.set_defaults(func=cmd_compare)

    p = sub.add_parser("fingerprint", help="Namen, Grössen und Änderungszeiten eines Ordners als eine Prüfsumme")
    p.add_argument("folder")
    p.add_argument("--list", help="die Zeilen (Name, Grösse, Zeit) zum späteren Vergleich in diese Datei schreiben")
    p.set_defaults(func=cmd_fingerprint)

    p = sub.add_parser("inventory", help="Zeilen der Bestandsaufnahme gegen die eigene Lesung prüfen")
    tables(p)
    p.add_argument("--count", type=int, default=20)
    p.set_defaults(func=cmd_inventory)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
