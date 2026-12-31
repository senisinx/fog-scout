"""FSC-0126 (user, 31.12.2026: "Ist «Hide names» an, lädt Fog Scout nur Clips mit verdeckten Namen hoch"): what a video hides
before it goes to YouTube while the switch „Namen zensieren“ (``clip_censor_on``) is on. Only decides – which places, how they look, what ffmpeg is told; ytupload makes
the copy and sends it. The file on the disk stays as it is.

- **Which places**: where DBD's own HUD writes names – the survivor list on the left and the name top centre while watching
  (hudnames.ZONES) – and the boxes the user keeps for the next clip (keptboxes), each where the same of the game lies in this
  video. Never „all names“: the result screen and the lobby have no fixed places.
- **Where the game is**: a file can hold a smaller picture with black borders around it (a 16:9 canvas with the 21:9 game in
  it). ``areas`` looks at pictures of the whole video the way „Ohne schwarze Ränder“ does (clipedit.lit_sides) and gives every
  area the game may fill; the places are hidden in each of them. Borders that fit no such area: Unsure, nothing is sent.
- **When in doubt** nothing goes up: a damaged box, an unknown size, too few pictures with anything on them – ``CoverError``
  says why, the upload waits.

No Qt, no network, no settings object: values come in, places and arguments go out."""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, replace

from . import clipedit, encoders, hudnames, keptboxes
from .i18n import _

VERSION = 1                      # raise when the same choice hides something else: copies made before are made again
KEYS = ("clip_censor_on", "clip_censor_style", "clip_censor_boxes", "clip_censor_formats",
        "clip_codec", "clip_quality", "clip_hw")      # the settings ``wish`` reads
LOOKS = 24                       # pictures of the video looked at, spread over its length
LOOK_H = 270                     # … this tall
NEAR = 0.05                      # a side that stays black no further than this from where the game ends is a dark corner of it
TINY = 0.005                     # an edge this close is the same one
_WHOLE = (0.0, 0.0, 1.0, 1.0)
PAD = 0.015                      # a place in an area that was measured is this much larger on every side
# hudnames.ZONES are measured at DBD's usual HUD size. Set smaller it shrinks towards the bottom left corner (loadouts.HUD_SIZES,
# list_grid): down to 70 % the last name lies below the list of the usual size, and at 80, 75 and 70 % the others begin further
# left – there a portrait of the usual size is hidden in part. The user wants names hidden; a portrait may be seen, it need not
SMALL_HUD = ((0.055, 0.70, 0.209, 0.107), (0.0773, 0.53, 0.1867, 0.19), (0.0724, 0.558, 0.1916, 0.162), (0.0675, 0.587, 0.1965, 0.133))
WIDE = 0.7442                    # keptboxes: what 16:9 takes of a 21:9 picture (3440x1440)
# measured with 30 s of 3440x1440 at 60 pictures a second (FSC-0126): how long it takes and how large it gets, as shares of the
# video's length and size – Quick Sync, x264 on the CPU
COST_CARD, COST_CPU = (0.37, 2.0), (1.41, 3.3)


class CoverError(Exception):
    """Why this video cannot be covered now, in the user's words: it is not sent."""


class Unsure(CoverError):
    """It is not certain where the game picture is: looked at again it would be the same."""


def wanted(values) -> bool:
    """The switch. Anything but a clear no hides."""
    return values.get("clip_censor_on", False) is not False


@dataclass(frozen=True)
class Wish:
    """The choice as it is at this moment. ``key`` names it: a copy made for another one is made again."""
    kept: tuple = ()             # keptboxes.remembered: [x, y, w, h] or [x, y, w, h, part]
    style: str = "pixel"
    encoding: encoders.Encoding = encoders.Encoding()
    key: str = ""


def _box(box, more: int) -> bool:
    """A box as the settings keep it (four numbers and at most ``more``): on the picture, and it hides something."""
    if not isinstance(box, (list, tuple)) or not 4 <= len(box) <= 4 + more:
        return False
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and -1e6 < v < 1e6 for v in box):    # no NaN either
        return False
    x, y, w, h = box[:4]
    return w > 0 and h > 0 and x < 1 and y < 1 and x + w > 0 and y + h > 0


def wish(values) -> Wish:
    """What ``values`` (the settings of KEYS) want hidden. CoverError when a kept box cannot be read: it may be the one that
    mattered."""
    boxes, formats = values.get("clip_censor_boxes") or [], values.get("clip_censor_formats") or []
    if not isinstance(boxes, (list, tuple)) or not isinstance(formats, (list, tuple)) or \
            not all(_box(b, 1) for b in boxes) or not all(_box(f, 1) and len(f) == 5 and 0.05 <= f[4] <= 1 for f in formats) or \
            any(len(b) == 5 and not 0.05 <= b[4] <= 1 for b in boxes):
        raise CoverError(_("ein gemerkter Kasten ist nicht lesbar"))
    kept = keptboxes.remembered(boxes, formats)
    style = values.get("clip_censor_style", "pixel")
    style = style if style in clipedit.CENSOR_STYLES else "black"
    known = json.dumps([VERSION, style, sorted(kept)], sort_keys=True).encode("ascii")
    return Wish(tuple(tuple(e) for e in kept), style, replace(encoders.from_settings(values), height=0),
                hashlib.sha256(known).hexdigest()[:16])


# ------------------------------------------------------------------ where the game picture is
def _edges(a: float, b: float, own: float) -> tuple:
    """What of the two black borders of one axis counts, when the 16:9 game picture in the middle leaves ``own`` on each side:
    nothing – it is the game's own border, whatever another program shows on it, or a corner that stayed dark –, or both,
    alike: a smaller picture lies in the middle."""
    if max(a, b) <= own + TINY:
        return 0.0, 0.0
    if abs(a - b) <= clipedit.CONTENT_SKEW and min(a, b) > TINY:
        return a, b
    if max(a, b) <= own + NEAR:
        return 0.0, 0.0
    raise Unsure(_("die Spielfläche liegt nicht in der Mitte des Bilds"))


def areas(width: int, height: int, sides) -> list:
    """Every area (x, y, w, h; fractions) the game may fill in a video of ``width`` x ``height`` whose pictures stay black at
    ``sides`` (clipedit.lit_sides): the whole of it always, and the smaller picture in its middle when there is one. Unsure
    when the borders are neither."""
    if width <= 0 or height <= 0:
        raise Unsure(_("die Bildgrösse ist nicht bekannt"))
    if sides is None or sides[0] < clipedit.CONTENT_FRAMES:
        raise Unsure(_("auf den Bildern ist zu wenig zu sehen, um die Spielfläche zu finden"))
    top, bottom = _edges(*sides[1], hudnames.game_rect(width, height)[1] / height)
    high = 1.0 - top - bottom                         # the borders beside the game are those of a picture this tall
    left, right = _edges(*sides[2], hudnames.game_rect(width, max(1.0, high * height))[0] / width)
    wide = 1.0 - left - right
    if min(wide, high) < clipedit.CONTENT_MIN:
        raise Unsure(_("die Spielfläche ist sehr klein"))
    whole, inner = (0.0, 0.0, 1.0, 1.0), (float(left), float(top), float(wide), float(high))
    return [whole] if inner == whole else [whole, inner]


def look(path: str, seconds: float, ffmpeg: str, run) -> tuple:
    """((width, height), areas) of the video ``path``, from LOOKS pictures of it. ``run(args)`` runs ffmpeg (clipedit.frame_at) and
    gives what it wrote, None = it failed."""
    info = clipedit.probe(path, ffmpeg)
    if not info.ok or seconds <= 0:
        raise CoverError(_("die Bildgrösse ist nicht bekannt"))
    pictures = [clipedit.frame_at(path, t, LOOK_H, info, ffmpeg, run=run) for t in clipedit.thumb_times(seconds, LOOKS)]
    if sum(p is None for p in pictures) > LOOKS // 2:            # not dark: not read – maybe the next time
        raise CoverError(_("ffmpeg konnte das Bild nicht lesen"))
    return (info.width, info.height), areas(info.width, info.height, clipedit.lit_sides(pictures))


# ------------------------------------------------------------------ which places
def _inside(area, box, pad: float = 0.0) -> tuple:
    """``box`` (fractions of ``area``) as fractions of the video, ``pad`` larger on every side, cut at its edges."""
    ax, ay, aw, ah = area
    x0, y0 = max(0.0, ax + box[0] * aw - pad), max(0.0, ay + box[1] * ah - pad)
    x1, y1 = min(1.0, ax + (box[0] + box[2]) * aw + pad), min(1.0, ay + (box[1] + box[3]) * ah + pad)
    return x0, y0, x1 - x0, y1 - y0


def _zones(width: float, height: float) -> list:
    """The HUD's name places in a game picture of this size. Narrower than 16:9 it is not certain whether the game leaves bars
    above and below or fills the height (clipedit.names_box says so): both."""
    out = [b for kind in hudnames.ZONES for b in hudnames.boxes(kind, (width, height))]
    out += [_in_game(b, width, height) for b in SMALL_HUD]
    if width * 9 < height * 16:
        out += [z for kind in hudnames.ZONES for z in hudnames.ZONES[kind]] + list(SMALL_HUD)
    return out


def _in_game(box, width: float, height: float) -> tuple:
    """``box`` (fractions of the 16:9 game picture) as fractions of a picture of this size (hudnames.game_rect)."""
    x, y, w, h = hudnames.game_rect(width, height)
    return _inside((x / width, y / height, w / width, h / height), box)


def _kept(entry, part: float) -> list:
    """Where a kept box lies in a picture of the format ``part``. One of an older version does not say what it was made on: where
    it is, and where it would be were that a 16:9 or a 21:9 picture."""
    ways = [entry] if len(entry) == 5 else [entry, (*entry, 1.0), (*entry, WIDE)]
    return [keptboxes.here(e, part) for e in ways]


def places(kept, width: int, height: int, found) -> list:
    """Every box (x, y, w, h; fractions of the video) that is hidden in a video whose game picture fills one of ``found``
    (areas): none that lies in another one."""
    boxes = []
    for i, area in enumerate(found):
        w, h, pad = area[2] * width, area[3] * height, PAD if i else 0.0
        part = clipedit.game_part(round(w), round(h))
        if part is None:
            raise Unsure(_("die Bildgrösse ist nicht bekannt"))
        boxes += [_inside(area, z, pad) for z in _zones(w, h)]
        mine = [b for e in kept for b in _kept(e, part)]
        if w * 9 < h * 16:                       # as in _zones: were there bars above and below, they lie in the 16:9 picture
            mine += [_in_game(b, w, h) for b in mine]
        boxes += [_inside(area, b, pad) for b in mine]
    out = []
    for box in sorted(boxes, key=lambda b: -b[2] * b[3]):
        if box[2] > 0 and box[3] > 0 and not any(_in(box, o) for o in out):
            out.append(box)
    return out


def _in(box, other) -> bool:
    e = 1e-6
    return (box[0] >= other[0] - e and box[1] >= other[1] - e and box[0] + box[2] <= other[0] + other[2] + e
            and box[1] + box[3] <= other[1] + other[3] + e)


# ------------------------------------------------------------------ an export of the editor
AS_SEEN, COVER, OPEN = "as_seen", "cover", "open"
NAMES_LEFT = 0.05                # more of the survivor list's place than this in view and under no box: names can be read there
RIDE_LOOKS = 21                  # moments of a zoom that are looked at


def exported(edit, sizes, boxes, content=None, short: str = "") -> str:
    """FSC-0131: what an export of the editor (clipedit.Edit) with hidden names is for YouTube. COVER: somewhere it shows the game as
    it was recorded, borders cut off or not – the names lie where the upload hides them, all of them. OPEN: cut or zoomed they lie
    elsewhere, and some of the survivor list is in view under no box – the upload would hide the wrong places. AS_SEEN: cut or
    zoomed, with none of it in view.
    ``sizes``: (width, height) of the recordings (Part.src), ``boxes(src)`` what is hidden on each, ``content``: the game part of
    the first one when it has black borders, ``short``: the layout of a Short, which the upload cannot cover."""
    size = sizes[0]
    crop = tuple(edit.crop or _WHOLE)
    game = tuple(content or _WHOLE)
    gx, gy, gw, gh = hudnames.game_rect(max(1.0, game[2] * size[0]), max(1.0, game[3] * size[1]))
    hud = _inside(game, (gx / (game[2] * size[0]), gy / (game[3] * size[1]), gw / (game[2] * size[0]), gh / (game[3] * size[1])))
    recorded = not short and any(all(abs(a - b) <= TINY for a, b in zip(crop, known)) for known in (_WHOLE, game, hud))
    if short == "crop":                                   # the middle of the picture fills the canvas
        wide = min(1.0, 9 / 16 * crop[3] * size[1] / (crop[2] * size[0]))
        crop = (crop[0] + crop[2] * (1 - wide) / 2, crop[1], crop[2] * wide, crop[3])
    out = AS_SEEN
    for part in edit.parts:
        src = getattr(part, "src", 0)
        own = sizes[src] if src < len(sizes) else size
        area = game if src == 0 else _WHOLE
        x, y, w, h = _inside(area, clipedit.names_box(area[2] * own[0], area[3] * own[1]))
        hides = [b for b in boxes(src) if clipedit.box_window(b) is None]
        names = [((i + 0.5) / 24 * w + x, (j + 0.5) / 24 * h + y) for i in range(24) for j in range(24)]
        names = [(px, py) for px, py in names if not any(b[0] <= px <= b[0] + b[2] and b[1] <= py <= b[1] + b[3] for b in hides)]
        fit = min(size[0] / own[0], size[1] / own[1])     # the picture of another recording inside that of the first
        fw, fh = own[0] * fit / size[0], own[1] * fit / size[1]
        fx, fy = (1 - fw) / 2, (1 - fh) / 2
        for k in range(RIDE_LOOKS if part.zoom and part.zoom[0] != part.zoom[1] else 1):
            zoom = clipedit.zoom_at(part.zoom, k / (RIDE_LOOKS - 1)) if part.zoom else _WHOLE
            if recorded and all(abs(a - b) <= TINY for a, b in zip(zoom, _WHOLE)):
                out = COVER
                continue
            seen = 0
            for px, py in names:                          # where it lies in the picture of the first recording
                ox, oy = fx + (px - zoom[0]) / zoom[2] * fw, fy + (py - zoom[1]) / zoom[3] * fh
                seen += (fx <= ox <= fx + fw and fy <= oy <= fy + fh and crop[0] <= ox <= crop[0] + crop[2]
                         and crop[1] <= oy <= crop[1] + crop[3])
            if seen > NAMES_LEFT * 24 * 24:
                return OPEN
    return out


# ------------------------------------------------------------------ what ffmpeg is told
@dataclass(frozen=True)
class Cover:
    """The picture side of one ffmpeg run: the filters from [0:v:0] to [vout], and the encoder."""
    graph: str
    size: tuple                  # (width, height) the copy has to have
    encoding: encoders.Encoding

    def video_args(self, ext: str) -> list:
        args = self.encoding.video_args()
        if ext == ".mkv" and "-tag:v" in args:       # hvc1 is a word of MP4 – Matroska refuses it
            i = args.index("-tag:v")
            args = args[:i] + args[i + 2:]
        return args

    def on_cpu(self) -> "Cover":
        return replace(self, encoding=replace(self.encoding, hw=""))


def cover(want: Wish, width: int, height: int, found, avail) -> Cover:
    """How a video of this size with the game in ``found`` (areas) is covered; ``avail``: what this PC encodes with
    (encoders.detect)."""
    boxes = places(want.kept, width, height, found)
    graph = clipedit.censor_graph(boxes, want.style, width, height, src="[0:v:0]", out="[vout]", tag="_u")
    return Cover(graph, (width, height), want.encoding.resolve(avail).fit(width, height))


def size_of(path: str) -> tuple:
    """(width, height) of a video, (0, 0) = not to be read."""
    info = clipedit.probe(path)
    return info.width, info.height


limit = clipedit.export_timeout              # seconds one run may take for a video this long
long_graph = clipedit.long_filters
graph_file = clipedit.filters_file
drop_graph = clipedit._drop_dir


def estimate(values, seconds: float, size: int, avail) -> tuple:
    """((minutes from, to), (gigabytes from, to)) for covering a video of this length and size: one number twice when it is
    known what encodes it (``avail``: encoders.known, None = not yet)."""
    if avail is None and values.get("clip_hw", "auto") != "":
        ways = (COST_CARD, COST_CPU)
    else:
        ways = (COST_CARD if encoders.from_settings(values).resolve(avail).hw else COST_CPU,) * 2
    minutes, gigabytes = ([v * w[i] / d for w in ways] for i, v, d in ((0, max(0.0, seconds), 60.0), (1, max(0, size), 1e9)))
    return tuple(max(1, math.ceil(m)) for m in minutes), tuple(gigabytes)
