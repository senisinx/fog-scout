"""Measures the big clip editor on one recording (maintainer tool, offscreen – not a test, no limits).

    python tools/bench_editor.py VIDEO [--runs 3] [--play 5] [--sound] [--ffmpeg]

Per run a fresh EditorWindow (throw-away data folder, like tools/bench.py – the real data is never touched):
  open    – window made → first picture in the preview
  strip   – window made → every picture of the timeline's strip there (run 1 reads the file, later runs the cache
            cache/analysis of the throw-away folder – like a recording opened again)
  scrub   – a jump to a far, not yet read moment → its picture (median of SCRUBS jumps)
  step    – one frame on (, / .) right after a jump → its picture (the 1.40 burst cache)
  start   – play pressed → first played picture
  play    – pictures shown and CPU (this process + its children: ffmpeg) for --play seconds of playback
Medians over the runs. CPU is user + system time of this process and its children (resource.getrusage, taken after
the playback stopped and ffmpeg was reaped – ~0.5 s idle counted in; under Windows the process's own time only)."""
from __future__ import annotations

import argparse
import os
import statistics
import sys
import tempfile
import time

TOOLS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(TOOLS)
sys.path.insert(0, ROOT)
SCRUBS = 5


def _cpu() -> float:
    try:
        import resource
        a, b = resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN)
        return a.ru_utime + a.ru_stime + b.ru_utime + b.ru_stime
    except ImportError:                                     # Windows: this process only
        return time.process_time()


def one_run(app, video: str, play_s: float, sound: bool) -> dict:
    from fogscout import qt_editor
    shown = []
    data = os.environ["DBDMS_DATA_DIR"]
    win = qt_editor.EditorWindow(video, [], os.path.join(data, "Clips"), sound=sound,
                                 analysis_dir=os.path.join(data, "cache", "analysis"))   # as the App: run 1 fills it
    real = win.preview.set_frame
    win.preview.set_frame = lambda img, *a, **k: (shown.append(time.perf_counter()), real(img, *a, **k))[1]
    t0 = time.perf_counter()
    win.resize(1480, 900)
    win.show()

    def pump(until, seconds=30.0):
        end = time.perf_counter() + seconds
        while time.perf_counter() < end and not until():
            app.processEvents()
            time.sleep(0.001)
        return until()

    out = {}
    pump(lambda: shown)
    out["open"] = (shown[0] - t0) * 1000 if shown else None
    n = win.timeline.n_thumbs
    pump(lambda: len(win.timeline.thumbs) >= n)
    out["strip"] = (time.perf_counter() - t0) * 1000 if len(win.timeline.thumbs) >= n else None
    pump(lambda: win.loading is None or win.loading.finished, 10)
    pump(lambda: False, 0.5)
    total = win.timeline.total()
    scrubs, steps = [], []
    for k in range(SCRUBS):
        at = total * (0.15 + 0.7 * ((k * 0.37) % 1.0))
        before = len(shown)
        t = time.perf_counter()
        win.goto(at)
        if pump(lambda: len(shown) > before, 10):
            scrubs.append((shown[before] - t) * 1000)
        pump(lambda: False, 0.4)                            # the exact picture after the quick one
        before = len(shown)
        t = time.perf_counter()
        win.step_frame(1)
        if pump(lambda: len(shown) > before, 10):
            steps.append((shown[before] - t) * 1000)
        pump(lambda: False, 0.2)
    out["scrub"] = statistics.median(scrubs) if scrubs else None
    out["step"] = statistics.median(steps) if steps else None
    win.goto(min(total * 0.1 + 0.37, max(0.0, total - play_s - 1)))   # not on a key frame (OBS: every ~2 s)
    pump(lambda: False, 0.5)
    before = len(shown)
    c0, t = _cpu(), time.perf_counter()
    win.toggle_play()
    pump(lambda: len(shown) > before, 10)
    out["start"] = (shown[before] - t) * 1000 if len(shown) > before else None
    pump(lambda: not win.playing, play_s)
    elapsed, frames = time.perf_counter() - t, len(shown) - before
    if win.playing:
        win.toggle_play()
    pump(lambda: False, 0.5)                                # the stopped ffmpeg is reaped: its time counts now
    cpu = _cpu() - c0
    out["fps"] = frames / elapsed
    out["cpu"] = 100 * cpu / elapsed
    win.close()
    pump(lambda: False, 0.5)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("video")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--play", type=float, default=5.0)
    ap.add_argument("--sound", action="store_true", help="playback with sound (Windows only plays it)")
    ap.add_argument("--ffmpeg", action="store_true", help="playback the old way only (no QtMultimedia) – to compare")
    args = ap.parse_args(argv)
    if args.ffmpeg:
        from fogscout import qt_media
        qt_media.available = lambda: False
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    os.environ["DBDMS_DATA_DIR"] = tempfile.mkdtemp(prefix="fogscout-bench-editor-")
    from fogscout import qt_window
    app = qt_window.application()
    runs = [one_run(app, os.path.abspath(args.video), args.play, args.sound) for _ in range(max(1, args.runs))]
    units = {"open": "ms", "strip": "ms", "scrub": "ms", "step": "ms", "start": "ms", "fps": "Bilder/s",
             "cpu": "% eines Kerns"}
    for key, unit in units.items():
        vals = [r[key] for r in runs if r.get(key) is not None]
        shown = " ".join(f"{v:.0f}" for v in vals)
        print(f"{key:6s} median {statistics.median(vals):7.1f} {unit:14s} ({shown})" if vals else f"{key:6s} –")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
