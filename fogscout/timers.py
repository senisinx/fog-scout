"""The overlay element "Timer" (user's wish): countdowns started by a hotkey – the unhook protection, Borrowed Time,
Decisive Strike, Off the Record, Dragon's Grip or a timer of the user's own (name and seconds).

Pure: the durations come from ``perkdata.json`` (section ``timers``, the Dead by Daylight Wiki, highest tier; checked
after a patch with ``tools/check_perkdata.py``), the board counts down and says what to draw. Nothing is read from
the game – a timer runs because the user pressed its key. The App mixin is app_timers.TimersCard; the card is drawn
by charts.draw (one row per timer, dense), so it looks like the element "Diagramme".

Never breathe: the card has one row per slot that is set, idle or running – a timer starting or ending never changes
its size, and the figures always have the form m:ss."""
from __future__ import annotations

import json
import os
from dataclasses import dataclass
from functools import lru_cache

from . import charts
from .i18n import N_, _

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "perkdata.json")
SLOTS = 4                       # hotkeys timer_1 … timer_4
SLOT_KEYS = ("slot0", "slot1", "slot2", "slot3")   # the settings' controls ov.timer_<key> (tests/test_qt.py)
OWN = "own"                     # the slot runs the user's own timer (overlay.timer_own_name / timer_own_s)
OWN_RANGE = (1, 3600)           # seconds
DONE_HOLD_S = 3.0               # a timer that ran out stays at 0:00 this long, then goes back to idle
TIMER_SCALE = (60, 200)         # size slider, percent
TIMER_WIDTH = 0.15              # the card's width at 100 %, share of the game height
DEFAULT_SLOTS = ["unhook", "bt", "ds", "otr"]
# the label in the card (upper case like the other cards) and the name in the settings
LABELS = {"unhook": (N_("UNHOOK"), N_("Unhook-Schutz (alle Survivor)")), "bt": ("BT", "Borrowed Time"),
          "ds": ("DS", "Decisive Strike"), "otr": ("OTR", "Off the Record"), "grip": ("GRIP", "Dragon's Grip")}


@dataclass(frozen=True)
class Preset:
    id: str
    seconds: int


@lru_cache(maxsize=1)
def presets() -> dict:
    """{id: Preset} from perkdata.json (only the ids the program has a label for, with sane seconds)."""
    try:
        with open(FILE, encoding="utf-8") as fh:
            raw = json.load(fh).get("timers", [])
    except (OSError, ValueError):
        return {}
    out = {}
    for e in raw:
        if not isinstance(e, dict) or e.get("id") not in LABELS:
            continue
        s = e.get("seconds")
        if isinstance(s, (int, float)) and OWN_RANGE[0] <= s <= OWN_RANGE[1]:
            out[e["id"]] = Preset(e["id"], int(s))
    return out


def choices() -> list:
    """[(id, name in the settings)] for a slot: off, every preset, the own timer."""
    return [("", N_("Aus"))] + [(k, LABELS[k][1]) for k in LABELS if k in presets()] + \
        [(OWN, N_("Eigener Timer"))]


def own_seconds(o: dict) -> int:
    try:
        s = int(o.get("timer_own_s", 90))
    except (TypeError, ValueError):
        s = 90
    return min(OWN_RANGE[1], max(OWN_RANGE[0], s))


def own_name(o: dict) -> str:
    """The own timer's label: at most 8 characters, upper case; "TIMER" when empty."""
    name = " ".join(str(o.get("timer_own_name", "") or "").split()).upper()[:8]
    return name or _("TIMER")


def slots(o: dict) -> list:
    """The slots' ids (setting overlay.timer_slots), ``SLOTS`` long, unknown ids off ("")."""
    want = o.get("timer_slots")
    if not isinstance(want, (list, tuple)):
        want = DEFAULT_SLOTS
    known = set(presets()) | {OWN}
    out = [w if isinstance(w, str) and w in known else "" for w in list(want)[:SLOTS]]
    return out + [""] * (SLOTS - len(out))


def timer_scale(o: dict) -> float:
    return min(TIMER_SCALE[1], max(TIMER_SCALE[0], float(o.get("timers_scale", 1.0)) * 100)) / 100


def clock(seconds: float) -> str:
    """m:ss, rounded up (a timer shows 0:01 until it is really over)."""
    s = max(0, int(-(-seconds // 1)))
    return f"{s // 60}:{s % 60:02d}"


@dataclass
class _Run:
    started: float
    seconds: int
    rang: bool = False


class TimerBoard:
    """The running countdowns of the four slots – started (again) by a slot's hotkey, cleared together."""

    def __init__(self):
        self._runs: dict = {}

    def start(self, slot: int, seconds: int, now: float) -> None:
        """Start the slot's timer – a second press starts it from the beginning."""
        if 0 <= slot < SLOTS and seconds > 0:
            self._runs[slot] = _Run(now, int(seconds))

    def clear(self) -> None:
        self._runs.clear()

    def running(self, now: float) -> bool:
        return any(now - r.started < r.seconds + DONE_HOLD_S for r in self._runs.values())

    def left(self, slot: int, now: float):
        """Seconds left (0 while it holds at 0:00), or None when the slot is idle."""
        r = self._runs.get(slot)
        if r is None:
            return None
        gone = now - r.started
        if gone >= r.seconds + DONE_HOLD_S:
            del self._runs[slot]
            return None
        return max(0.0, r.seconds - gone)

    def rang(self, now: float) -> list:
        """The slots that ran out since the last call (each once) – for the sound."""
        out = []
        for slot, r in sorted(self._runs.items()):
            if not r.rang and now - r.started >= r.seconds:
                r.rang = True
                out.append(slot)
        return out


def rows(o: dict, board: TimerBoard | None, now: float) -> list:
    """The card's rows as charts.Chart (kind "progress", dense): one per slot that is set – the bar empties as the
    time runs out; an idle slot shows "–" and an empty bar. Empty list: no slot set."""
    out = []
    names = []
    for i, sid in enumerate(slots(o)):
        if not sid:
            continue
        total = own_seconds(o) if sid == OWN else presets()[sid].seconds
        names.append(own_name(o) if sid == OWN else _(LABELS[sid][0]))
        left = board.left(i, now) if board is not None else None
        if left is None:
            out.append(charts.Chart(f"timer{i}", "progress", (), 0, total))
        else:
            out.append(charts.Chart(f"timer{i}", "progress", (left,), 0, total, value=clock(left)))
    for n in set(names):                         # the same timer twice (DS for each Survivor): numbered
        if names.count(n) > 1:
            k = 0
            for j, name in enumerate(names):
                if name == n:
                    k += 1
                    names[j] = f"{n} {k}"
    return [_named(c, n) for c, n in zip(out, names)]


def _named(c, name: str):
    from dataclasses import replace
    return replace(c, name=name)


def sample(o: dict) -> list:
    """Made-up values (preview, "Overlay testen", moving): the first slot running, the others idle."""
    board = TimerBoard()
    first = next((i for i, sid in enumerate(slots(o)) if sid), None)
    if first is not None:
        sid = slots(o)[first]
        board.start(first, own_seconds(o) if sid == OWN else presets()[sid].seconds, 0.0)
    return rows(o, board, 7.4)


def card_width(o: dict, gh: int, avail: float) -> int:
    """The card's width: its size setting, never wider than the room – never from the values."""
    return max(60, int(min(gh * TIMER_WIDTH * timer_scale(o), avail)))
