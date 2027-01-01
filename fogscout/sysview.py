"""Other looks of the overlay's system values (1.57.75, user picked three of five drafts: "die drei gefallen mir" –
Kurven, Messleisten, Zwei Zeilen): the same readings as the rows (sysinfo.Snapshot – nothing new is read), drawn as
a picture instead of text rows. Setting overlay.hud_view: "rows" (as before, sysinfo.hud_rows) or one of VIEWS.

Pure (PIL only). Never breathes: a view has one size for a width and the fields it has (sysinfo.Places), whatever the
values. A field nobody measures (no HWiNFO: FPS, CPU temperature, hot spot) is not there at all (FSC-0074, user:
"damit nicht geister felder drin sind"); one missing for a moment keeps its place.
"""
from __future__ import annotations

from functools import lru_cache

from PIL import Image, ImageDraw

from . import charts, sysinfo
from .i18n import N_, _, decimal
from .overlay_render import draw_text, text_length

VIEWS = ("curves", "meters", "compact", "bar")
WIDTH = 0.165                # the card's width as a share of the system values' height setting (≈ 238 px at 1440)

FG = (232, 233, 235, 255)
DIM = (150, 156, 166, 255)
GRID = (62, 66, 74, 255)
BACK = (16, 17, 19, 214)
OK = (111, 207, 138, 255)
WARN = (230, 180, 80, 255)
BAD = (239, 111, 102, 255)
# where a value turns yellow / red: the temperatures as in the rows (sysinfo), the rest chosen with the user's draft
FPS_LOW, FPS_BAD = 110, 70
FULL_WARN, FULL_BAD = 0.85, 0.93             # share of VRAM / RAM in use
ALL = frozenset(sysinfo.FIELDS) - set(sysinfo.HUD_EXTRAS.values())
FPS_TOP = 165                                # the meters' and curves' full scale (higher readings raise the curves')


def level(kind: str, v) -> int:
    """0 fine, 1 yellow, 2 red (None: fine – nothing is known)."""
    if v is None:
        return 0
    if kind == "fps":
        return 2 if v < FPS_BAD else 1 if v < FPS_LOW else 0
    lo, hi = {"gpu": (sysinfo.GPU_WARM, sysinfo.GPU_HOT), "cpu": (sysinfo.CPU_WARM, sysinfo.CPU_HOT),
              "spot": (sysinfo.SPOT_WARM, sysinfo.SPOT_HOT), "full": (FULL_WARN, FULL_BAD)}[kind]
    return 2 if v >= hi else 1 if v >= lo else 0


def colour(kind: str, v, base=FG) -> tuple:
    return (base, WARN, BAD)[level(kind, v)]


def _num(v, unit: str = "", digits: int = 0) -> str:
    if v is None:
        return ""
    text = decimal(f"{v:.{digits}f}")
    return f"{text}{unit}"


def _share(used, total):
    return None if not used or not total else used / total


def shown(fields, boxes=None) -> frozenset:
    """``fields`` (sysinfo.Places) without the two extras whose boxes (overlay.hud_rows) are off – the other boxes
    count for the text rows only."""
    return frozenset(fields) - {f for box, f in sysinfo.HUD_EXTRAS.items() if not (boxes or {}).get(box, False)}


def _plots(f) -> list:
    return [k for k, field in (("fps", "fps"), ("gpu", "gpu_temp"), ("cpu", "cpu_load")) if field in f]


def _lines(f) -> list:
    """The lines of text under the curves."""
    return [line for line in ([k for k in ("vram", "ram") if k in f], [k for k in ("core_max", "cpu_power") if k in f]) if line]


def _bars(f) -> list:
    """The rows of the meters; the CPU's load stands in for a temperature nobody measures."""
    cpu = "cpu_temp" if "cpu_temp" in f else "cpu_load"
    return [k for k in ("fps", "gpu_temp", "gpu_hot", cpu, "core_max", "cpu_power", "vram", "ram") if k in f]


def _pairs(f) -> list:
    """The lines of the compact view: (name, temperature, load, memory) of the GPU and the CPU."""
    return [line for line in (("GPU", "gpu_temp", "gpu_load", "vram"), ("CPU", "cpu_temp", "cpu_load", "ram"))
            if set(line[1:]) & f]


# FSC-0089 (user: "die Art, wie AMD es anzeigt, finde ich auch cool"): the bar – every reading in one flat line. A
# value has the room of its widest reading, so the line never breathes: (name, ((field, that reading), …))
BAR_H, BAR_PAD, BAR_GAP = 32, 15, 17         # px at width 240: height, edge, on both sides of a dividing line
BAR = (("FPS", (("fps", "888"),)), ("GPU", (("gpu_load", "100 %"), ("gpu_temp", "888 °C"))),
       ("HOTSPOT", (("gpu_hot", "888 °C"),)), ("VRAM", (("vram", "88,8 GB"),)),
       ("CPU", (("cpu_load", "100 %"), ("cpu_temp", "888 °C"), ("cpu_power", "888 W"))),
       (N_("KERN MAX"), (("core_max", "100 %"),)), ("RAM", (("ram", "888,8 GB"),)))


def _bar_fonts(u: float) -> tuple:
    return charts._font(max(6, int(12 * u)), True), charts._font(max(7, int(16 * u)), True)


@lru_cache(maxsize=64)
def _bar_cells(width: int, f: frozenset, lang: str) -> tuple:
    """((name, x, ((field, right edge), …), dividing line's x or None), …) and the whole width; ``lang`` = the word
    for the busiest core, the one name that is translated."""
    u = width / 240
    name_f, value_f = _bar_fonts(u)
    d = ImageDraw.Draw(Image.new("L", (1, 1)))
    out, x = [], BAR_PAD * u
    for name, values in BAR:
        values = [(k, widest) for k, widest in values if k in f]
        if not values:
            continue
        line = None
        if out:
            line = x + BAR_GAP * u
            x += 2 * BAR_GAP * u
        start = x
        x += text_length(d, _(name), name_f)
        edges = []
        for k, widest in values:
            x += 9 * u + text_length(d, widest, value_f)
            edges.append((k, x))
        out.append((_(name), start, tuple(edges), line))
    return tuple(out), int(x + BAR_PAD * u) if out else 0


def look_key(view: str, snap, fields, *rest) -> tuple:
    """What a picture of ``view`` depends on – hashable: the preview keeps its pictures under it."""
    return (view, repr(snap), tuple(sorted(fields)), *rest)


def size(view: str, width: int, fields=ALL) -> tuple:
    """(w, h) of ``view`` at ``width`` px with ``fields`` – for any readings; the height is 0 when none of them is one
    the view draws."""
    w, f = max(120, int(width)), frozenset(fields)
    if view == "bar":                                       # as wide as its readings: ``width`` is the size of its text
        long = _bar_cells(w, f, _("KERN MAX"))[1]
        return long or w, int(BAR_H * w / 240) if long else 0
    if view == "curves":
        plots, lines = len(_plots(f)), len(_lines(f))
        h = 12 + 76 * plots + (4 + 18 * lines if lines else 0) if plots or lines else 0
    elif view == "meters":
        h = sum(39 if k != "cpu_power" else 22 for k in _bars(f))
        h += 16 if h else 0
    else:
        lines = len(_pairs(f)) + len({"core_max", "cpu_power"} & f)
        h = max(24 + 20 * lines if lines else 0, 64 if "fps" in f else 0)
    return w, int(h * (w / 240))


def draw(view: str, snap, history=None, width: int = 240, backdrop: bool = True,
         accent=(201, 162, 39, 255), fields=None) -> Image.Image:
    """The system values as ``view`` – ``snap`` a sysinfo.Snapshot, ``history`` a charts.SystemHistory (curves; None
    or too few readings: empty plots), ``fields`` the ones with a place (None: those ``snap`` has values for). A field
    without a value for the moment keeps its name and place."""
    f = shown(sysinfo.fields_of(snap)) if fields is None else frozenset(fields)
    w, h = size(view, width, f)
    pic = Image.new("RGBA", (w, max(1, h)), (0, 0, 0, 0))
    if not h:
        return pic
    d = ImageDraw.Draw(pic)
    u = max(120, int(width)) / 240 if view == "bar" else w / 240
    if backdrop:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=max(3, int(8 * u)), fill=BACK)
    back = BACK if backdrop else (0, 0, 0, 0)
    {"curves": _curves, "meters": _meters, "bar": _bar}.get(view, _compact)(d, snap, history, f, w, h, u, accent, back)
    return pic


def _curves(d, s, history, f, w, h, u, accent, back) -> None:
    pad = int(12 * u)
    name_f, value_f, small = charts._font(int(10 * u), True), charts._font(int(14 * u), True), charts._font(int(8.5 * u))
    hist = (lambda k: charts.buckets(history.values(k))) if history is not None else (lambda k: ())
    fps = hist("fps")
    top = charts.nice_top(max(fps), 15, FPS_TOP) if fps else FPS_TOP
    plots = {"fps": ("FPS", _num(s.fps), colour("fps", s.fps), 0, top, (0, 60, top)),
             "gpu": ("GPU", _num(s.gpu_temp, " °C"), colour("gpu", s.gpu_temp), 40, 95, (40, 95)),
             "cpu": ("CPU", _num(s.cpu_load, " %"), colour("cpu", s.cpu_temp), 0, 100, (0, 50, 100))}
    picked = _plots(f)
    y = int((12 if picked else 8) * u)
    for key in picked:
        name, value, col, lo, hi, ticks = plots[key]
        data = fps if key == "fps" else hist(key)
        draw_text(d, (pad, y + 6 * u), name, name_f, DIM, anchor="lm")
        draw_text(d, (w - pad, y + 6 * u), value, value_f, col, anchor="rm")
        y += int(18 * u)
        ph, left = int(46 * u), pad + int(22 * u)

        def yv(v, y=y, ph=ph, lo=lo, hi=hi):
            return y + ph - (min(max(v, lo), hi) - lo) / ((hi - lo) or 1) * (ph - 2) - 1
        for t in ticks:
            d.line((left, yv(t), w - pad, yv(t)), fill=GRID, width=1)
            draw_text(d, (left - 3, yv(t)), f"{t:.0f}", small, DIM, anchor="rm")
        if len(data) >= 2:
            line_col = accent if col == FG else col
            pts = [(left + i * (w - pad - left) / (len(data) - 1), yv(v)) for i, v in enumerate(data)]
            under = tuple(int(a * 0.2 + b * 0.8) for a, b in zip(line_col[:3], back[:3])) + (max(back[3], 90),)
            d.polygon([(left, yv(lo))] + pts + [(pts[-1][0], yv(lo))], fill=under)
            d.line(pts, fill=line_col, width=max(1, int(1.6 * u)), joint="curve")
        y += ph + int(12 * u)
    lines = _lines(f)
    if picked and lines:
        d.line((pad, y - int(5 * u), w - pad, y - int(5 * u)), fill=GRID, width=1)
    row_f = charts._font(int(11 * u), True)
    texts = {"vram": ("VRAM", _num(s.vram_used, " GB", 1), colour("full", _share(s.vram_used, s.vram_total))),
             "ram": ("RAM", _num(s.ram_used, " GB", 1), colour("full", _share(s.ram_used, s.ram_total))),
             "core_max": (_("KERN MAX"), _num(s.core_max, " %"), FG), "cpu_power": ("CPU", _num(s.cpu_power, " W"), FG)}
    for i, line in enumerate(lines):
        x, cy = pad, y + int((9 + 18 * i) * u)
        for name, value, col in (texts[k] for k in line):
            draw_text(d, (x, cy), name, name_f, DIM, anchor="lm")
            x += int(text_length(d, name, name_f) + 5 * u)
            draw_text(d, (x, cy), value, row_f, col, anchor="lm")
            x += int(52 * u)


def _meters(d, s, history, f, w, h, u, accent, back) -> None:
    pad = int(12 * u)
    name_f, value_f = charts._font(int(10 * u), True), charts._font(int(13 * u), True)
    y = int(14 * u)
    full = ((FULL_WARN, OK), (FULL_BAD - FULL_WARN, WARN), (1 - FULL_BAD, BAD))
    plain = ((1, OK),)                                   # a busy CPU is no fault: no yellow, no red
    vram, ram = _share(s.vram_used, s.vram_total), _share(s.ram_used, s.ram_total)

    def temp_zones(warm, hot, lo=30, hi=100):
        a, b = (warm - lo) / (hi - lo), (hot - lo) / (hi - lo)
        return ((a, OK), (b - a, WARN), (1 - b, BAD))

    def part(v, lo, span):
        return None if v is None else (v - lo) / span
    rows = {"fps": ("FPS", _num(s.fps), part(s.fps, 0, FPS_TOP),
                    ((FPS_BAD / FPS_TOP, BAD), ((FPS_LOW - FPS_BAD) / FPS_TOP, WARN), (1 - FPS_LOW / FPS_TOP, OK)),
                    colour("fps", s.fps)),
            "gpu_temp": ("GPU °C", _num(s.gpu_temp), part(s.gpu_temp, 30, 70),
                         temp_zones(sysinfo.GPU_WARM, sysinfo.GPU_HOT), colour("gpu", s.gpu_temp)),
            "gpu_hot": ("GPU HOTSPOT", _num(s.gpu_hot), part(s.gpu_hot, 30, 85),
                        temp_zones(sysinfo.SPOT_WARM, sysinfo.SPOT_HOT, 30, 115), colour("spot", s.gpu_hot)),
            "cpu_temp": ("CPU °C", _num(s.cpu_temp), part(s.cpu_temp, 30, 70),
                         temp_zones(sysinfo.CPU_WARM, sysinfo.CPU_HOT), colour("cpu", s.cpu_temp)),
            "cpu_load": ("CPU", _num(s.cpu_load, " %"), part(s.cpu_load, 0, 100), plain, FG),
            "core_max": (_("KERN MAX"), _num(s.core_max, " %"), part(s.core_max, 0, 100), plain, FG),
            "cpu_power": ("CPU", _num(s.cpu_power, " W"), None, (), FG),      # no scale: every CPU has its own limit
            "vram": ("VRAM", _num(s.vram_used, " GB", 1), vram, full, colour("full", vram)),
            "ram": ("RAM", _num(s.ram_used, " GB", 1), ram, full, colour("full", ram))}
    for name, value, share, zones, col in (rows[k] for k in _bars(f)):
        draw_text(d, (pad, y + 6 * u), name, name_f, DIM, anchor="lm")
        draw_text(d, (w - pad, y + 6 * u), value, value_f, col, anchor="rm")
        if not zones:
            y += int(22 * u)
            continue
        y += int(17 * u)
        x, bar_w, bh = float(pad), w - 2 * pad, max(3, int(6 * u))
        for width, zc in zones:
            dim = tuple(int(c * 0.5 + b * 0.5) for c, b in zip(zc[:3], back[:3])) + (255,)
            d.rectangle((x, y, x + bar_w * width - max(1, 1.5 * u), y + bh), fill=dim)
            x += bar_w * width
        if share is not None:
            px = pad + bar_w * min(1.0, max(0.0, share))
            d.rectangle((px - 1.5 * u, y - 3 * u, px + 1.5 * u, y + bh + 3 * u), fill=FG)
        y += int(22 * u)


def _compact(d, s, history, f, w, h, u, accent, back) -> None:
    pad = int(12 * u)
    big, cap = charts._font(int(34 * u), True), charts._font(int(9 * u), True)
    name_f, value_f, plain = charts._font(int(9.5 * u), True), charts._font(int(13 * u), True), charts._font(int(10.5 * u))
    x = pad
    if "fps" in f:
        draw_text(d, (pad, 28 * u), _num(s.fps), big, colour("fps", s.fps), anchor="lm")
        draw_text(d, (pad + 2 * u, 54 * u), "FPS", cap, DIM, anchor="lm")
        x = int(92 * u)
    values = {"GPU": (s.gpu_temp, "gpu", s.gpu_load, s.vram_used, _share(s.vram_used, s.vram_total)),
              "CPU": (s.cpu_temp, "cpu", s.cpu_load, s.ram_used, _share(s.ram_used, s.ram_total))}
    pairs = _pairs(f)
    temps = any(line[1] in f for line in pairs)             # no temperature at all: the loads move up to the names
    cy = 20 * u
    # the user, 29.12.2026 ("sehr unsauber"): without the FPS the lines have the whole card – the loads in a column of their
    # own in the middle, so that a CPU without a temperature leaves no hole, and every value in one size
    alone = "fps" not in f
    if alone:
        cy, plain = 22 * u, value_f
    middle = (w + text_length(d, "100 %", plain)) / 2                 # their right edge: nothing moves with the digits
    for name, *_fields in pairs:
        temp, kind, load, mem, share = values[name]
        draw_text(d, (x, cy), name, name_f, DIM, anchor="lm")
        draw_text(d, (x + 28 * u, cy), _num(temp, "°"), value_f, colour(kind, temp), anchor="lm")
        if alone:
            draw_text(d, (middle, cy), _num(load, " %"), plain, FG, anchor="rm")
        else:
            draw_text(d, (x + (57 if temps else 28) * u, cy), _num(load, " %"), plain, FG, anchor="lm")
        draw_text(d, (w - pad, cy), _num(mem, " GB", 1), plain, colour("full", share), anchor="rm")
        cy += 20 * u
    for field, name, value in (("core_max", _("KERN MAX"), _num(s.core_max, " %")),
                               ("cpu_power", "CPU", _num(s.cpu_power, " W"))):
        if field in f:
            draw_text(d, (x, cy), name, name_f, DIM, anchor="lm")
            draw_text(d, (w - pad, cy), value, plain, FG, anchor="rm")
            cy += 20 * u
    if s.throttle or s.cpu_throttle:
        draw_text(d, (w - pad, h - 8 * u), _("gedrosselt"), charts._font(int(9 * u), True), BAD, anchor="rm")


def _bar(d, s, history, f, w, h, u, accent, back) -> None:
    name_f, value_f = _bar_fonts(u)
    texts = {"fps": (_num(s.fps), colour("fps", s.fps)), "gpu_load": (_num(s.gpu_load, " %"), FG),
             "gpu_temp": (_num(s.gpu_temp, " °C"), colour("gpu", s.gpu_temp)),
             "gpu_hot": (_num(s.gpu_hot, " °C"), colour("spot", s.gpu_hot)),
             "vram": (_num(s.vram_used, " GB", 1), colour("full", _share(s.vram_used, s.vram_total))),
             "cpu_load": (_num(s.cpu_load, " %"), FG), "cpu_temp": (_num(s.cpu_temp, " °C"), colour("cpu", s.cpu_temp)),
             "cpu_power": (_num(s.cpu_power, " W"), FG), "core_max": (_num(s.core_max, " %"), FG),
             "ram": (_num(s.ram_used, " GB", 1), colour("full", _share(s.ram_used, s.ram_total)))}
    cy = h / 2
    for name, x, edges, line in _bar_cells(int(round(u * 240)), f, _("KERN MAX"))[0]:
        if line is not None:
            d.line((line, h * 0.28, line, h * 0.72), fill=GRID, width=max(1, int(u)))
        draw_text(d, (x, cy), name, name_f, DIM, anchor="lm")
        for k, edge in edges:
            draw_text(d, (edge, cy), texts[k][0], value_f, texts[k][1], anchor="rm")


def sample_history():
    """Ten made-up minutes for the preview and "Overlay testen"."""
    from types import SimpleNamespace
    h = charts.SystemHistory()
    fps = (141, 143, 140, 138, 142, 139, 141, 144, 142, 140, 141, 143, 141, 140, 142, 141)
    gpu = (70, 71, 72, 73, 74, 75, 75, 76, 76, 77, 77, 77, 76, 77, 77, 77)
    cpu = (55, 58, 60, 66, 61, 59, 63, 70, 64, 62, 60, 61, 63, 65, 62, 63)
    for i in range(len(fps)):
        h.add(SimpleNamespace(t=float(i + 1), fps=float(fps[i]), gpu_temp=float(gpu[i]), cpu_load=float(cpu[i])))
    return h
