"""Drawings on a picture (1.12, user: "ein gutes Bearbeitungstool für Videos und Screenshots"): arrows, lines, boxes,
ellipses, freehand and text, shared by the screenshot editor (imageedit / qt_image) and the clip editor (clipedit
draws them into a transparent picture that ffmpeg lays over the video). Pure PIL – no Qt.

Positions are fractions of the picture (0..1), sizes fractions of its height, so a shape drawn on the preview lands
on the same spot of the full picture. Every shape is drawn three times larger on a tile of its own and scaled down
(smooth edges without drawing the whole picture three times larger), with a dark outline that keeps it readable on
light and dark game pictures. A big shape (a box around the whole picture) is drawn in squares, and only in those
its stroke touches – its empty inside costs nothing.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field, replace

from PIL import Image, ImageDraw

KINDS = ("arrow", "line", "rect", "ellipse", "free", "text")
COLOURS = ("#ffd23f", "#ff9a3c", "#ff4d4d", "#ff6fb5", "#b06cff", "#4dabff", "#35d0d6", "#5ee27a",      # yellow first: DBD's own accent
           "#b7e34a", "#a9743f", "#ffffff", "#b4b8be", "#5d6168", "#000000", "#7a4dff")
DEFAULT_SIZE = 0.006            # stroke as a fraction of the picture height (≈ 9 px on 1440p)
TEXT_SIZE = 0.05                # text height as a fraction of the picture height
SIZES = (0.003, 0.006, 0.010, 0.016)
TEXT_SIZES = (0.03, 0.05, 0.08, 0.12)
SS = 3                          # supersampling of a shape's tile
CHUNK = 160                     # big shapes: drawn in squares this wide (px), only those the stroke touches
CHUNK_FROM = 400 * 400          # ... from a covered area this large (a box over the whole picture: 800 → 60 ms)
SEAM = 4                        # px drawn around each square and cut off after scaling (Lanczos reaches 3 px)
OUTLINE = (0, 0, 0, 170)        # the dark rim around every stroke
ELLIPSE_SIDES = 64              # picking an ellipse: its outline as a polygon (≤ 0.12 % of its width off)
_RING = [(math.cos(2 * math.pi * i / ELLIPSE_SIDES), math.sin(2 * math.pi * i / ELLIPSE_SIDES))
         for i in range(ELLIPSE_SIDES + 1)]
# every line break str.splitlines knows (a pasted "\r\n" stays in a QLineEdit): Pillow's raqm layout fails on
# "\r", "\x85" and "\u2029" (RuntimeError) – they end a line like "\n"
_BREAKS = re.compile(r"\r\n|[\n\r\x0b\x0c\x1c-\x1e\x85\u2028\u2029]")


@dataclass
class Shape:
    kind: str                                   # one of KINDS
    pts: list = field(default_factory=list)     # [(x, y)] fractions: arrow/line/rect/ellipse two, free many, text one
    colour: str = COLOURS[0]
    size: float = DEFAULT_SIZE                  # stroke (text: height) as a fraction of the picture height
    text: str = ""
    t0: float | None = None                     # video only: shown from/to (seconds of the recording), None = always
    t1: float | None = None
    src: int = 0                                # 1.22: the montage source whose picture/times it belongs to

    def moved(self, dx: float, dy: float) -> "Shape":
        return replace(self, pts=[(x + dx, y + dy) for x, y in self.pts])

    def shown_at(self, t: float) -> bool:
        return (self.t0 is None or t >= self.t0) and (self.t1 is None or t <= self.t1)


def _rgba(colour: str, alpha: int = 255) -> tuple:
    c = colour.lstrip("#")
    if len(c) != 6:
        return 255, 210, 63, alpha
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), alpha


def _px(shape: Shape, w: int, h: int) -> list:
    return [(x * w, y * h) for x, y in shape.pts]


def _font(px: int):
    from .skin import inter
    return inter("Bold", max(6, int(px)))


def text_lines(text: str) -> list:
    """The lines of a text drawing."""
    return _BREAKS.split(text or "")


def text_box(shape: Shape, w: int, h: int) -> tuple:
    """(x0, y0, x1, y1) of a text shape in pixels: the anchor is its top-left corner."""
    if not shape.pts:
        return 0, 0, 0, 0
    from .overlay_render import _char_len
    size = max(6, int(shape.size * h))
    font = _font(size)
    lines = text_lines(shape.text or " ")
    width = max(sum(_char_len(font, ch) for ch in line) for line in lines)
    x, y = shape.pts[0][0] * w, shape.pts[0][1] * h
    pad = size * 0.12
    return x - pad, y - pad, x + width + pad, y + size * 1.25 * len(lines) + pad


def bounds(shape: Shape, w: int, h: int) -> tuple:
    """Pixel box (x0, y0, x1, y1) the shape covers, its stroke and outline included."""
    if shape.kind == "text":
        return text_box(shape, w, h)
    pts = _px(shape, w, h)
    if not pts:
        return 0, 0, 0, 0
    s = max(1.0, shape.size * h)
    m = s * (6.0 if shape.kind == "arrow" else 1.5) + 2
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs) - m, min(ys) - m, max(xs) + m, max(ys) + m


def hit(shape: Shape, x: float, y: float, w: int, h: int, slack: float = 6) -> bool:
    """Is the pixel (x, y) on the shape (for picking it in the editor)? A box or ellipse only on its outline –
    its empty inside stays free for a new drawing – unless it is too small to draw in."""
    x0, y0, x1, y1 = bounds(shape, w, h)
    if not (x0 - slack <= x <= x1 + slack and y0 - slack <= y <= y1 + slack):
        return False
    if shape.kind == "text":
        return True
    pts = _px(shape, w, h)
    tol = max(slack, shape.size * h * 1.5)
    if shape.kind in ("rect", "ellipse"):
        if len(pts) < 2 or min(abs(pts[1][0] - pts[0][0]), abs(pts[1][1] - pts[0][1])) <= 4 * tol:
            return True
        return _outline_dist(shape.kind, x, y, pts[0], pts[1], max(1.0, shape.size * h) / 2) <= tol
    return any(_seg_dist(x, y, a, b) <= tol for a, b in zip(pts, pts[1:])) or (
        len(pts) == 1 and math.dist((x, y), pts[0]) <= tol)


MIN_SIDE = 0.01                 # FSC-0110: a drawing is not dragged smaller than this (fraction of the picture)
TEXT_LIMITS = (0.01, 2 * max(TEXT_SIZES))       # … nor a text; from_dict takes none that is larger


def ends(shape: Shape) -> list:
    """FSC-0110: the points of an arrow or a line that can be dragged on their own, else none."""
    return list(shape.pts) if shape.kind in ("arrow", "line") and len(shape.pts) == 2 else []


def with_end(shape: Shape, i: int, x: float, y: float) -> Shape:
    """One end at (x, y); the shape as it is when that would leave next to nothing of it."""
    pts = list(shape.pts)
    pts[i] = (x, y)
    return replace(shape, pts=pts) if math.dist(*pts) > MIN_SIDE else shape


def sides(shape: Shape) -> tuple:
    """Whether it can be made wider and higher: a level line has no height to change."""
    if shape.kind == "text":
        return True, True
    xs, ys = [x for x, _y in shape.pts], [y for _x, y in shape.pts]
    return max(xs) - min(xs) > 1e-6, max(ys) - min(ys) > 1e-6


def _stretch(lo: float, hi: float, side: int, d: float):
    """Where a coordinate goes when the side at ``lo`` (-1) or ``hi`` (1) is dragged by ``d``: the other side stays, neither
    comes nearer to it than MIN_SIDE nor leaves the picture (further than it did already)."""
    if not side or hi - lo <= 1e-6:
        return lambda v: v
    least = min(MIN_SIDE, hi - lo)
    if side < 0:
        k = (hi - min(max(lo + d, min(0.0, lo)), hi - least)) / (hi - lo)
        return lambda v: hi - (hi - v) * k
    k = (max(min(hi + d, max(1.0, hi)), lo + least) - lo) / (hi - lo)
    return lambda v: lo + (v - lo) * k


def resized(shape: Shape, gx: int, gy: int, dx: float, dy: float, w: int, h: int) -> Shape:
    """FSC-0110: the shape with its left/right (``gx`` -1/1, 0 = neither) and upper/lower side (``gy``) dragged by (dx, dy)
    fractions of a ``w`` × ``h`` picture. A text keeps its proportions: its height is what changes."""
    if not shape.pts:
        return shape
    if shape.kind == "text":
        x0, y0, x1, y1 = text_box(shape, w, h)
        by = ([1 + gx * dx * w / max(1.0, x1 - x0)] if gx else []) + ([1 + gy * dy * h / max(1.0, y1 - y0)] if gy else [])
        size = min(max(shape.size * sum(by) / len(by), min(TEXT_LIMITS[0], shape.size)), max(TEXT_LIMITS[1], shape.size)) if by else shape.size
        new = replace(shape, size=size)
        nx0, ny0, nx1, ny1 = text_box(new, w, h)
        return new.moved((x1 - nx1 if gx < 0 else x0 - nx0) / w, (y1 - ny1 if gy < 0 else y0 - ny0) / h)
    xs, ys = [x for x, _y in shape.pts], [y for _x, y in shape.pts]
    to_x, to_y = _stretch(min(xs), max(xs), gx, dx), _stretch(min(ys), max(ys), gy, dy)
    return replace(shape, pts=[(to_x(x), to_y(y)) for x, y in shape.pts])


def _outline_dist(kind: str, px: float, py: float, a, b, inset: float = 0.0) -> float:
    """Distance of (px, py) from the outline of the box or ellipse spanned by the corners ``a`` and ``b``, moved
    ``inset`` px inwards (Pillow draws the stroke inside the box: its middle is half a stroke in)."""
    x0, x1, y0, y1 = min(a[0], b[0]), max(a[0], b[0]), min(a[1], b[1]), max(a[1], b[1])
    x0, x1, y0, y1 = x0 + inset, x1 - inset, y0 + inset, y1 - inset
    if kind == "rect":                          # square corners, as Pillow draws them
        return abs(max(x0 - px, px - x1, y0 - py, py - y1))
    # an ellipse has no closed-form distance – a polygon on it (the distance along the ray from the middle is far
    # too large on a flat oval: half its visible stroke picked nothing)
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    ring = [(cx + rx * c, cy + ry * s) for c, s in _RING]
    return min(_seg_dist(px, py, ring[i], ring[i + 1]) for i in range(ELLIPSE_SIDES))


def _seg_dist(px, py, a, b) -> float:
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    if dx == dy == 0:
        return math.dist((px, py), a)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist((px, py), (ax + t * dx, ay + t * dy))


def _arrow_head(a, b, s):
    """Points of the arrow's head at ``b`` for a stroke ``s`` wide."""
    ang = math.atan2(b[1] - a[1], b[0] - a[0])
    length, spread = s * 5.0, math.radians(30)
    return [b, (b[0] - length * math.cos(ang - spread), b[1] - length * math.sin(ang - spread)),
            (b[0] - length * math.cos(ang + spread), b[1] - length * math.sin(ang + spread))]


def _draw_strokes(d, shape: Shape, pts, s: float, colour, rim: bool):
    """One pass of the shape on the (supersampled) tile: the rim (wider, dark) or the colour."""
    grow = s * 0.5 + SS * 1.5 if rim else 0
    width = max(1, int(round(s + 2 * grow)))
    if shape.kind in ("line", "arrow", "free") and len(pts) >= 2:
        end = pts[-1]
        if shape.kind == "arrow":                          # the line stops inside the head: no blunt tip
            head = _arrow_head(pts[0], pts[1], s)
            mid = ((head[1][0] + head[2][0]) / 2, (head[1][1] + head[2][1]) / 2)
            end = mid
        line = pts[:-1] + [end] if shape.kind != "free" else pts
        d.line(line, fill=colour, width=width, joint="curve")
        r = width / 2
        for p in (line[0],) + ((line[-1],) if shape.kind != "arrow" else ()):
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=colour)       # round caps
        if shape.kind == "arrow":
            head = _arrow_head(pts[0], pts[1], s)
            d.polygon(head, fill=colour, outline=colour, width=max(1, int(round(2 * grow))) if rim else 1)
    elif shape.kind in ("rect", "ellipse") and len(pts) >= 2:
        (x0, y0), (x1, y1) = pts[0], pts[1]
        box = (min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        box = (box[0] - grow, box[1] - grow, box[2] + grow, box[3] + grow)
        if box[2] - box[0] < 1 or box[3] - box[1] < 1:
            return
        if shape.kind == "rect":
            d.rectangle(box, outline=colour, width=width)
        else:
            d.ellipse(box, outline=colour, width=width)


def _draw_text(tile: Image.Image, shape: Shape, ox: float, oy: float, w: int, h: int):
    from .overlay_render import _draw_run
    size = max(6, int(shape.size * h)) * SS
    font = _font(size)
    stroke = max(SS, int(size * 0.09))
    x, y = shape.pts[0][0] * w * SS - ox, shape.pts[0][1] * h * SS - oy
    for i, line in enumerate(text_lines(shape.text)):
        _draw_run(tile, x, y + i * size * 1.25, line, font, _rgba(shape.colour), stroke=stroke,
                  stroke_fill=(0, 0, 0, 230))


def _tile(shape: Shape, x0: int, y0: int, x1: int, y1: int, w: int, h: int) -> Image.Image:
    """The shape's part inside the pixel box (x0, y0, x1, y1) of a ``w`` × ``h`` picture: drawn ``SS`` times
    larger, scaled down."""
    tile = Image.new("RGBA", ((x1 - x0) * SS, (y1 - y0) * SS), (0, 0, 0, 0))
    if shape.kind == "text":
        _draw_text(tile, shape, x0 * SS, y0 * SS, w, h)
    else:
        pts = [((px - x0) * SS, (py - y0) * SS) for px, py in _px(shape, w, h)]
        s = max(1.0, shape.size * h) * SS
        d = ImageDraw.Draw(tile)
        _draw_strokes(d, shape, pts, s, OUTLINE, rim=True)
        _draw_strokes(d, shape, pts, s, _rgba(shape.colour), rim=False)
    return tile.resize((x1 - x0, y1 - y0), Image.LANCZOS)


def _squares(shape: Shape, x0: int, y0: int, x1: int, y1: int, w: int, h: int) -> list:
    """Pixel boxes covering (x0, y0, x1, y1) where the shape has anything: one box for small shapes, text and
    freehand (its many curved joints cost more per square than the squares save); for big ones the ``CHUNK``
    squares its stroke touches (found on a rough mask drawn once at full size)."""
    if shape.kind in ("text", "free") or (x1 - x0) * (y1 - y0) < CHUNK_FROM:
        return [(x0, y0, x1, y1)]
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    pts = [(px - x0, py - y0) for px, py in _px(shape, w, h)]
    _draw_strokes(ImageDraw.Draw(mask), shape, pts, max(1.0, shape.size * h) + 2, 255, rim=True)
    out = []
    for cy in range(y0, y1, CHUNK):
        for cx in range(x0, x1, CHUNK):
            box = (cx, cy, min(x1, cx + CHUNK), min(y1, cy + CHUNK))
            if mask.crop((max(x0, box[0] - SEAM) - x0, max(y0, box[1] - SEAM) - y0,
                          min(x1, box[2] + SEAM) - x0, min(y1, box[3] + SEAM) - y0)).getbbox():
                out.append(box)
    return out


def draw(img: Image.Image, shapes, t: float | None = None) -> Image.Image:
    """``img`` (any mode) with ``shapes`` on it, as RGBA; ``t`` (video): only shapes shown at that time."""
    out = img.convert("RGBA")
    w, h = out.size
    for shape in shapes:
        if t is not None and not shape.shown_at(t):
            continue
        if shape.kind == "text" and (not shape.pts or not shape.text.strip()):
            continue
        x0, y0, x1, y1 = (int(math.floor(v)) for v in bounds(shape, w, h))
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(w, x1 + 1), min(h, y1 + 1)
        if x1 <= x0 or y1 <= y0:
            continue
        boxes = _squares(shape, x0, y0, x1, y1, w, h)
        if len(boxes) == 1:
            out.alpha_composite(_tile(shape, *boxes[0], w, h), boxes[0][:2])
            continue
        for bx0, by0, bx1, by1 in boxes:                   # each square with a seam around it, cut off again
            sx0, sy0 = max(x0, bx0 - SEAM), max(y0, by0 - SEAM)
            sx1, sy1 = min(x1, bx1 + SEAM), min(y1, by1 + SEAM)
            part = _tile(shape, sx0, sy0, sx1, sy1, w, h).crop((bx0 - sx0, by0 - sy0, bx1 - sx0, by1 - sy0))
            out.alpha_composite(part, (bx0, by0))
    return out


def layer(width: int, height: int, shapes, t: float | None = None) -> Image.Image:
    """A transparent picture with only ``shapes`` on it (the clip editor lays it over the video)."""
    return draw(Image.new("RGBA", (max(1, width), max(1, height)), (0, 0, 0, 0)), shapes, t)


def to_dict(shape: Shape) -> dict:
    return {"kind": shape.kind, "pts": [list(p) for p in shape.pts], "colour": shape.colour, "size": shape.size,
            "text": shape.text, "t0": shape.t0, "t1": shape.t1, **({"src": shape.src} if shape.src else {})}


_COLOUR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
SIZE_MAX = 0.5                  # 1.16.1: a stroke or text taller than half the picture is no drawing of ours


def from_dict(d: dict) -> Shape | None:
    """A shape from its dict (project files, 1.16.1 audit: nothing that draw() cannot take – a colour that is no
    "#rrggbb", a point or size that is not finite or absurd made the paint path raise)."""
    try:
        kind = str(d.get("kind"))
        if kind not in KINDS:
            return None
        pts = [(float(p[0]), float(p[1])) for p in d.get("pts") or []][:2000]
        if not all(math.isfinite(x) and math.isfinite(y) and -1.0 <= x <= 2.0 and -1.0 <= y <= 2.0 for x, y in pts):
            return None
        colour = str(d.get("colour") or COLOURS[0])
        if not _COLOUR_RE.match(colour):
            colour = COLOURS[0]
        size = float(d.get("size") or DEFAULT_SIZE)
        if not math.isfinite(size) or size <= 0:
            size = TEXT_SIZE if kind == "text" else DEFAULT_SIZE
        # 1.57.70 (deep review STAB-05, reproduced): up to SIZE_MAX, 2 000 points of stroke 0.5 took 9–92 s in the
        # window thread – the editor and the overlay stood still. Now at most twice what the controls offer.
        size = min(size, SIZE_MAX, 2 * (max(TEXT_SIZES) if kind == "text" else max(SIZES)))
        t0 = d.get("t0")
        t1 = d.get("t1")
        t0 = None if t0 is None else float(t0)
        t1 = None if t1 is None else float(t1)
        if (t0 is not None and not math.isfinite(t0)) or (t1 is not None and not math.isfinite(t1)):
            t0 = t1 = None
        src = d.get("src", 0)
        src = src if isinstance(src, int) and not isinstance(src, bool) and 0 <= src < 1000 else 0
        return Shape(kind, pts, colour, size, str(d.get("text") or "")[:500], t0, t1, src)
    except (TypeError, ValueError, IndexError, AttributeError, OverflowError):   # 1.57.70 (STAB-06): 10**400
        return None
