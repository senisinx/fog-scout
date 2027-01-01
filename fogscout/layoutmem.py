"""Where the overlay's elements are and how big (pure, 1.65): snapping while dragging in the preview, undo of the
last changes and one layout per DBD window size (user: "Feinjustieren, Rückgängig, Layout je Fenstergröße")."""
from __future__ import annotations

import copy

from . import scope

# what a layout is: place and size of the map, the system values / "today" and the music card
OVERLAY_KEYS = ("anchor", "pos_x", "pos_y", "height", "map_heights", "same_size", "text_scale", "hud_scale", "media_scale",
                "media_pos", "media_xy", "today_pos", "today_xy", "today_scale", "stack_gap", "bar_align",
                "bar_limits_on", "bar_limits", "bar_limits_same", "info_pos", "info_xy",
                "cards_same_width", "inputs_pos", "inputs_xy", "inputs_scale",     # 1.39
                "loadouts_pos", "loadouts_xy", "loadouts_scale",                                                    # 1.57
                "charts_pos", "charts_xy", "charts_scale",
                "timers_pos", "timers_xy", "timers_scale",                                                          # 1.57.73
                "duel_pos", "duel_xy", "duel_scale")                                                                # 1.57.125
TOP_KEYS = ("sysinfo", "sysinfo_pos")
# 1.2.9 (user's pick: "Layout-Vorlagen"): ready-made arrangements – partial layouts, applied like an undo step
PRESETS = {
    "left": {"overlay": {"anchor": "auto", "bar_align": "centre", "today_pos": "below", "media_pos": "under_today"},
             "sysinfo": "left"},
    "right": {"overlay": {"anchor": "top-right", "bar_align": "centre", "today_pos": "below",
                          "media_pos": "under_today"}, "sysinfo": "right"},
    "spread": {"overlay": {"anchor": "auto", "bar_align": "centre", "today_pos": "below", "media_pos": "bottom_left"},
               "sysinfo": "right"},
}
STANDARD = "standard"   # 1.2.17: the preset "Standard" = the layout as delivered (config.DEFAULTS)
# 1.57.166 (user: "Resolution-Voreinstellungen für 1080, 2k, meine Resolution, 4k"): one preset per kind of DBD
# window – the layout as delivered plus these. Without black bars beside the picture (16:9) the map stands top left
# with its lines inside it, small enough to end above DBD's survivor list (map and lines end at about 37 % of the
# height, the list begins at 39 %), every map the same size, the loadouts beside the names, the system values off (they
# stand in a bar). 1080p: the writing a size bigger. Ultrawide: as delivered (everything in the bars).
_NO_BARS = {"overlay": {"anchor": "top-left", "height": 0.25, "same_size": True, "info_pos": "inside",
                        "loadouts_pos": "name"}, "sysinfo": "off"}
RES_PRESETS = {
    "res_1080": {"overlay": dict(_NO_BARS["overlay"], text_scale=1.15, loadouts_scale=1.15), "sysinfo": "off"},
    "res_1440": _NO_BARS,
    "res_uw": {"overlay": {}},
    "res_2160": _NO_BARS,
}
RES_BAR = 200           # px: a black bar beside the 16:9 picture from this width on is one to stand in (layout.MIN_BAR)


def resolution_class(width: float, height: float) -> str | None:
    """The preset (key of ``RES_PRESETS``) for a DBD window of this size: black bars beside the picture = ultrawide,
    else by the height – up to 1260 px "1080p", up to 1800 px "2K", above "4K". None for no size."""
    if width <= 0 or height <= 0:
        return None
    if (width - height * 16 / 9) / 2 >= RES_BAR:
        return "res_uw"
    return "res_1080" if height <= 1260 else "res_1440" if height <= 1800 else "res_2160"


def class_of_key(key) -> str | None:
    """``resolution_class`` of a stored size key ("1920x1080"); None for anything else."""
    try:
        w, h = (int(v) for v in str(key).split("x"))
    except ValueError:
        return None
    return resolution_class(w, h)


def resolution_layout(key: str, defaults: dict) -> dict:
    """The whole layout of the preset ``key``: as delivered, with the preset's own values over it (so places an
    ultrawide layout gave its elements do not come along into a 16:9 window)."""
    snap = standard_layout(defaults)
    extra = RES_PRESETS[key]
    snap["overlay"].update(copy.deepcopy(extra.get("overlay", {})))
    snap.update({k: copy.deepcopy(v) for k, v in extra.items() if k in TOP_KEYS})
    return snap


def standard_layout(defaults: dict) -> dict:
    """The layout part of the program's defaults – the preset "Standard" (every layout key, so applying it
    puts back positions, sizes, stacking and alignment at once; map-specific sizes go too)."""
    snap = snapshot(defaults)
    snap["overlay"].setdefault("map_heights", {})
    return snap


UNDO_KEPT = 50
GESTURE_GAP = 0.8      # s: changes closer together than this are one step (a drag, a row of arrow keys)
SNAP_GAME_PX = 10       # 1.45.1: px on screen while dragging in the game (the mouse moves in screen pixels there)
SNAP_PX = 6            # px in the preview: this close to a line, an element snaps to it (1.65.2: was 8)


def snapshot(data: dict) -> dict:
    """The layout part of the settings (a copy)."""
    o = data.get("overlay", {})
    snap = {"overlay": {k: copy.deepcopy(o[k]) for k in OVERLAY_KEYS if k in o}}
    data = scope.full(data)                     # FSC-0081: the layout of "Alles", "Minimal" only keeps the system values off
    snap.update({k: copy.deepcopy(data[k]) for k in TOP_KEYS if k in data})
    return snap


def apply(data: dict, snap: dict) -> None:
    """Put a layout back into the settings (only its own keys). Audit (fuzzed): a stored layout that is no dict
    (``layouts``/``own_presets`` come from settings.json) changes nothing instead of raising in the overlay tick."""
    if not isinstance(snap, dict):
        return
    overlay = snap.get("overlay")
    for k, v in (overlay if isinstance(overlay, dict) else {}).items():
        if k in OVERLAY_KEYS:
            data.setdefault("overlay", {})[k] = copy.deepcopy(v)
    for k in TOP_KEYS:
        if k in snap:
            scope.put(data, k, copy.deepcopy(snap[k]))


def matches(data: dict, snap) -> bool:
    """Is the layout in ``data`` the one ``snap`` holds – would ``apply(data, snap)`` change nothing? A partial
    layout (PRESETS) is compared by its own keys only, and a key the layout got after ``snap`` was stored does not
    count as a change. False for anything that is no layout."""
    if not isinstance(snap, dict) or not isinstance(snap.get("overlay", {}), dict):
        return False
    now = snapshot(data)
    then = copy.deepcopy(now)
    apply(then, snap)
    return then == now


class UndoStack:
    """The layouts before the last changes. ``mark()`` before every change: the first one of a gesture keeps the
    state before it, the rest of the gesture (closer than GESTURE_GAP) adds nothing."""

    def __init__(self):
        self._states = []
        self._last = -1e9

    def __len__(self):
        return len(self._states)

    def mark(self, snap: dict, now: float) -> None:
        if now - self._last >= GESTURE_GAP and (not self._states or self._states[-1] != snap):
            self._states.append(snap)
            del self._states[:-UNDO_KEPT]
        self._last = now

    def undo(self, current: dict):
        """The newest layout that differs from ``current`` (it leaves the stack), or None."""
        while self._states:
            snap = self._states.pop()
            if snap != current:
                self._last = -1e9                # the next change is a step of its own again
                return snap
        return None

    def clear(self):
        self._states.clear()
        self._last = -1e9


def size_key(w: int, h: int) -> str:
    return f"{int(w)}x{int(h)}"


def snap_rect(x: float, y: float, w: float, h: float, xs, ys, tol: float):
    """Element at (x, y), w × h, moved so that its left/centre/right edge lies on one of the vertical lines ``xs``
    and its top/centre/bottom on one of ``ys`` when it is within ``tol`` (closest wins). Returns (x, y, line_x,
    line_y) – the lines it snapped to, None where it did not."""
    def best(pos, size, lines):
        hit = None
        for line in lines:
            for off in (0, size / 2, size):
                d = abs(pos + off - line)
                if d <= tol and (hit is None or d < hit[0]):
                    hit = (d, line - off, line)
        return (hit[1], hit[2]) if hit else (pos, None)
    nx, lx = best(x, w, xs)
    ny, ly = best(y, h, ys)
    return nx, ny, lx, ly


def snap_lines(screen, bar, layers, moving):
    """(xs, ys) to snap to: screen edges and centre, the edges of the game picture (black bars) and the edges of
    the other elements."""
    sw, sh = screen
    xs, ys = [0, sw / 2, sw], [0, sh / 2, sh]
    if bar:
        xs += [bar, sw - bar, bar / 2, sw - bar / 2]          # bar edges and bar middles (1.65.2)
    for name, lx, ly, lw, lh in layers:
        if name != moving:
            xs += [lx, lx + lw]
            ys += [ly, ly + lh]
    return xs, ys


def snap_game_tol(gh: int) -> int:
    """1.46: the snap distance in the game grows with the game picture (10 px at 1440p, 15 at 2160p, 8 at 1080p) –
    a fixed 10 px was hard to hit on 4K and grabby on a small window."""
    return max(4, round(SNAP_GAME_PX * max(1, gh) / 1440))


def snap_on_screen(game, bar, others, box, tol=None):
    """1.45.1: snapping while an element is dragged in the game – the same lines as the preview (snap_lines: window
    edges and centre, black bars, the other elements' edges), in screen pixels. ``game`` (x, y, w, h), ``others``
    boxes of the other shown elements, ``box`` the proposed (x, y, w, h). Returns (x, y, line_x, line_y), lines in
    screen pixels or None."""
    gx, gy, gw, gh = game
    tol = snap_game_tol(gh) if tol is None else tol
    layers = [(i, ox - gx, oy - gy, ow, oh) for i, (ox, oy, ow, oh) in enumerate(others)]
    xs, ys = snap_lines((gw, gh), bar, layers, None)
    x, y, lx, ly = snap_rect(box[0] - gx, box[1] - gy, box[2], box[3], xs, ys, tol)
    return (round(x + gx), round(y + gy), None if lx is None else round(lx + gx),
            None if ly is None else round(ly + gy))
