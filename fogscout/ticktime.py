"""Where the overlay's tick spends its time (1.8.31, user's pick: "Messung unter Windows in die Diagnose") – pure:
per tick the milliseconds of each step, kept for the last ``KEPT`` ticks (≈ 30 s at 4 ticks a second), shown as
one line of the diagnosis: average and maximum of the whole tick and of each step."""
from __future__ import annotations

import contextlib
import functools
import threading
import time
from collections import deque

KEPT = 120
STEPS = (("hud", "Systemwerte"), ("today", "Heute"), ("music", "Musik"), ("charts", "Diagramme"),
         ("timers", "Timer"), ("duel", "1v1"), ("info", "Infos"),
         ("inputs", "Eingaben"), ("loadouts", "Loadouts"), ("resolve", "Ausweichen"), ("guides", "Hilfslinien"),
         ("window", "Fenstersuche"),                # 1.57.112: these were part of "Karte" (all windows together)
         ("draw", "Karte zeichnen"), ("bgra", "Umwandeln"), ("push", "Anzeigen"))
WORST_KEPT = 3                           # 1.57.112: the slowest ticks since the start, each with its parts
_here = threading.local()                # .times = the TickTimes whose tick runs in this thread


def during(step: str):
    """Decorator: the call counts for ``step`` of the tick that runs in this thread (1.57.112) – for drawing code
    that knows no TickTimes; outside a tick (preview, other threads) nothing is measured."""
    def wrap(fn):
        @functools.wraps(fn)
        def run(*a, **kw):
            times = getattr(_here, "times", None)
            if times is None:
                return fn(*a, **kw)
            with times.measure(step):
                return fn(*a, **kw)
        return run
    return wrap


class TickTimes:
    def __init__(self, kept: int = KEPT):
        self.ticks = deque(maxlen=kept)          # {step: ms, "total": ms}
        self.worst = []                          # (total ms, CPU ms, wall clock, tick), slowest first
        self._now = None
        self._inner = []                         # per open step: the milliseconds of the steps inside it
        self._cpu = 0.0

    def start(self):
        self._now, self._inner = {}, []
        self._cpu = time.thread_time()
        _here.times = self

    def add(self, step: str, ms: float):
        if self._now is not None:
            self._now[step] = self._now.get(step, 0.0) + ms

    def end(self, total_ms: float | None = None):
        """Close the running tick. ``total_ms`` None (1.38.22, the worker): the steps' sum – its ticks end in a
        sleep whose length says nothing about the work."""
        if self._now is None:
            return
        _here.times = None
        cpu_ms = (time.thread_time() - self._cpu) * 1000
        tick = dict(self._now)
        if total_ms is None:
            total_ms = sum(self._now.values())
        tick["total"] = total_ms
        tick["map"] = max(0.0, total_ms - sum(v for k, v in self._now.items()))   # the rest: map and placing
        self.ticks.append(tick)
        self._now = None
        self.worst.append((total_ms, cpu_ms, time.time(), tick))
        self.worst.sort(key=lambda w: -w[0])
        del self.worst[WORST_KEPT:]

    @contextlib.contextmanager
    def measure(self, step: str):
        """``with times.measure("end"): …`` – the block's own time counts for ``step`` of the running tick;
        1.57.112: without the steps inside it, which count for themselves (nothing is counted twice)."""
        t0 = time.perf_counter()
        inner = self._inner                      # the list of this tick (start() makes a new one)
        inner.append(0.0)
        try:
            yield
        finally:
            ms = (time.perf_counter() - t0) * 1000
            own = ms - inner.pop()
            if inner:
                inner[-1] += ms
            self.add(step, max(0.0, own))

    def timed(self, step: str, fn):
        """``fn`` wrapped so that its time counts for ``step`` of the running tick."""
        def run(*a, **kw):
            with self.measure(step):
                return fn(*a, **kw)
        run.__wrapped__ = fn
        return run

    def line(self) -> str:
        if not self.ticks:
            return "Overlay-Takt: noch keine Messung"
        n = len(self.ticks)

        def stat(key):
            vals = [t.get(key, 0.0) for t in self.ticks]
            return sum(vals) / n, max(vals)
        avg, top = stat("total")
        slow = sum(1 for t in self.ticks if t["total"] >= 30)
        parts = [f"{label} {a:.1f}/{m:.0f}" for key, label in (("map", "Karte"),) + STEPS
                 for a, m in (stat(key),) if m >= 0.05]
        return (f"Overlay-Takt ({n} Takte, Ø/max ms): gesamt {avg:.1f}/{top:.0f}, ≥ 30 ms: {slow}× · "
                + " · ".join(parts))

    def worst_line(self) -> str:
        """1.57.112: the slowest ticks since the start with their parts (a hang was out of ``ticks`` after 30 s).
        Little CPU time = the tick waited; for what, it does not say."""
        if not self.worst:
            return "Langsamste Overlay-Takte: noch keine Messung"
        labels = dict((("map", "Rest"),) + STEPS)
        out = []
        for total, cpu, at, tick in self.worst:
            parts = sorted(((ms, labels.get(k, k)) for k, ms in tick.items() if k != "total" and ms >= 1.0),
                           reverse=True)
            out.append(f"{time.strftime('%H:%M:%S', time.localtime(at))} {total:.0f} ms, CPU {cpu:.0f} ("
                       + ", ".join(f"{label} {ms:.0f}" for ms, label in parts) + ")")
        return "Langsamste Overlay-Takte seit dem Start (CPU unter Windows nur grob): " + " · ".join(out)


# 1.38.22 (project review, PERF-2): the detection worker timed the same way – before, nothing said what a tick of
# the detection cost (the full-screen grab, the OCR of the banner and the lobby corner, the round-end look).
# 1.57.107 (user diagnosis: 44 ms of "Arbeit je Takt" in no step): "score" was measured by the worker but not listed
LOOK_STEPS = (("grab", "Aufnahme"), ("mask", "Schwärzen"), ("banner", "Banner-OCR"), ("lobby", "Lobby-OCR"),
              ("end", "Rundenende"), ("loadouts", "Loadouts"), ("score", "Score-OCR"), ("vbars", "Balken"),
              ("window", "Fenstersuche"), ("convert", "Umwandeln"),          # 1.57.112: both were part of "Aufnahme"
              ("above", "Fenster darüber"), ("shown", "Score suchen"),
              ("hooks", "Survivor-Liste"))                                   # 1.57.121


class GrabTimes:
    """1.57.112: what one grab costs, by size and source – "Aufnahme" adds up grabs of different kinds (the wait for
    the window capture's next picture, the whole screen, the score corner). Only numbers, the last KEPT per kind."""
    KEPT = 600

    def __init__(self):
        self.kinds = {}                          # (size, source) -> deque of (ms, CPU ms)

    def add(self, size: str, source: str, ms: float, cpu_ms: float):
        self.kinds.setdefault((size, source), deque(maxlen=self.KEPT)).append((ms, cpu_ms))

    def line(self) -> str:
        if not self.kinds:
            return "Aufnahme je Art: noch keine Messung"
        out = []
        for (size, source), kept in sorted(self.kinds.items()):
            vals = list(kept)                    # a copy: the worker's thread adds while the window's reads
            ms = sorted(v[0] for v in vals)
            p95 = ms[min(len(ms) - 1, int(0.95 * len(ms)))]
            cpu = sum(v[1] for v in vals) / len(vals)
            out.append(f"{size} {source} {len(ms)}× {sum(ms) / len(ms):.1f}/{p95:.0f}/{ms[-1]:.0f}, CPU {cpu:.1f}")
        return "Aufnahme je Art (Ø/p95/max ms, Ø CPU ms): " + " · ".join(out)


class LookTimes(TickTimes):
    """The worker's ticks ("looks"): steps are sparse – the lobby is read once a second, the banner strip up to
    five times – so each step is averaged over the ticks it ran in, with that count."""

    def line(self) -> str:
        if not self.ticks:
            return "Erkennungs-Takt: noch keine Messung"
        ticks = list(self.ticks)                 # 1.57.112: a copy, see GrabTimes.line
        n = len(ticks)
        totals = [t["total"] for t in ticks]
        parts = []
        for key, label in LOOK_STEPS:
            vals = [t[key] for t in ticks if t.get(key, 0.0) >= 0.05]
            if vals:
                parts.append(f"{label} {sum(vals) / len(vals):.1f}/{max(vals):.0f} ({len(vals)}×)")
        return (f"Erkennungs-Takt ({n} Takte, Ø/max ms je Lauf): Arbeit je Takt {sum(totals) / n:.1f}/{max(totals):.0f}"
                + (" · " + " · ".join(parts) if parts else ""))


class CpuShare:
    """1.38.22: CPU share of one thread from its own ``time.thread_time()`` (GetThreadTimes on itself, no handle to
    any other thread or process) – ``note(wall, cpu)`` once per tick, ``percent`` = CPU seconds per wall second
    over the kept window, as a share of one core. Pure."""

    def __init__(self, kept: int = 1000):
        self.samples = deque(maxlen=kept)      # (wall, cpu seconds), the newest and one a second before it

    def note(self, wall: float, cpu: float):
        # 1.57.174: at most one a second – at five looks a second "the last 10 minutes" were two
        if len(self.samples) > 1 and 0 <= wall - self.samples[-2][0] < 1.0:
            self.samples[-1] = (wall, cpu)
        else:
            self.samples.append((wall, cpu))

    def percent(self, window_s: float = 60.0) -> float | None:
        if len(self.samples) < 2:
            return None
        last_wall, last_cpu = self.samples[-1]
        first = next((s for s in self.samples if s[0] >= last_wall - window_s), self.samples[0])
        if first is self.samples[-1]:
            first = self.samples[-2]
        dt = last_wall - first[0]
        return max(0.0, 100.0 * (last_cpu - first[1]) / dt) if dt > 0 else None

    def line(self, name: str = "Erkennung") -> str:
        p60, p600 = self.percent(60), self.percent(600)
        if p60 is None:
            return f"CPU {name}: noch keine Messung"
        return f"CPU {name} (ein Kern = 100 %): letzte Minute {p60:.1f} %, letzte 10 min {p600:.1f} %"
