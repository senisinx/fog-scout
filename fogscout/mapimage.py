"""Prepare a map picture chosen by the user ("Kartenbild hinzufügen …") – pure image logic.

Same steps as the usual preparation of callout maps (own implementation, Pillow + numpy):
trim the uniform border, make the two background colours of the community maps transparent
(dark blue #282a42, grey violet #535781, 10 % tolerance), scale to 1280 px height, save as WebP.
Animated GIFs are copied unchanged. Works only on the file the user picked – no game files,
no network. ``add_title`` puts the map name on top in the style of the supplied pictures (Fira Sans
ExtraBold, white with a dark drop shadow – fogscout/fonts, SIL Open Font License).
"""
from __future__ import annotations

import os
import re

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from .pictures import open_picture

BACKGROUNDS = ((0x28, 0x2A, 0x42), (0x53, 0x57, 0x81))
FUZZ = 0.10                 # colour distance (Euclidean RGB, 0..1) still counted as background
HEIGHT = 1280
USER_DIR = "user_maps"      # own pictures (gitignored: the update on start keeps working)


def trim(img: Image.Image) -> Image.Image:
    """Cut away the border that has exactly the colour of the top-left pixel."""
    img = img.convert("RGBA")
    a = np.asarray(img)
    diff = (a != a[0, 0]).any(axis=2)                # all four channels (getbbox only looks at alpha)
    rows, cols = np.flatnonzero(diff.any(axis=1)), np.flatnonzero(diff.any(axis=0))
    if not len(rows):
        return img
    return img.crop((int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1))


def remove_background(img: Image.Image, colours=BACKGROUNDS, fuzz: float = FUZZ) -> Image.Image:
    """Pixels within ``fuzz`` of one of ``colours`` become fully transparent."""
    a = np.array(img.convert("RGBA"))
    rgb = a[..., :3].astype(np.float32)
    hit = np.zeros(a.shape[:2], bool)
    for c in colours:
        d = np.sqrt(((rgb - np.array(c, np.float32)) ** 2).sum(axis=2)) / 255.0
        hit |= d <= fuzz
    a[hit, 3] = 0
    return Image.fromarray(a, "RGBA")


def prepare(img: Image.Image, remove_bg: bool = True) -> Image.Image:
    """Trim and (optionally) remove the background – the slow part, done once per picture in the dialog."""
    out = trim(img)
    return remove_background(out) if remove_bg else out


def convert(img: Image.Image, remove_bg: bool = True, height: int = HEIGHT, title: str = "",
            prepared: bool = False) -> Image.Image:
    """Trim, (optionally) remove the background, add the name on top (unless there is one), scale to ``height``.
    ``prepared``: ``img`` already went through prepare()."""
    out = img if prepared else prepare(img, remove_bg)
    if title and title_split(out) is None:
        out = add_title(out, title)
    if out.height != height and out.height > 0:
        out = out.resize((max(1, round(out.width * height / out.height)), height), Image.LANCZOS)
    return out


def is_animated(path: str) -> bool:
    try:
        with open_picture(path) as im:
            return bool(getattr(im, "is_animated", False))
    except (OSError, Image.DecompressionBombError):     # 1.38.57 (security review): a huge picture is none either
        return False


def safe_name(text: str) -> str:
    """File/folder name from a map or realm name (Windows-safe)."""
    s = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "", text).strip().rstrip(".")
    return re.sub(r"\s+", " ", s)


def target_path(root: str, rel_stem: str, animated: bool) -> str:
    """user_maps/<rel_stem>.webp (or .gif for animations)."""
    return os.path.join(root, USER_DIR, rel_stem + (".gif" if animated else ".webp"))


def save(src: str, dest: str, remove_bg: bool = True, title: str = "") -> str:
    """Convert ``src`` and write it to ``dest`` (older own pictures of the same map are replaced)."""
    import io
    from . import fsops
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    stem = os.path.splitext(dest)[0]
    # CR-017 (code review): the new picture first – read and converted completely, then written in one step; only
    # then the older variants go (a broken picture deleted the working one and wrote nothing)
    if dest.lower().endswith(".gif"):
        with open(src, "rb") as fh:
            data = fh.read()
        try:
            with open_picture(io.BytesIO(data)) as im:                   # a GIF PIL cannot read is not taken
                im.verify()
        except Image.DecompressionBombError as e:
            raise ValueError(str(e)) from e
    else:
        try:
            im = open_picture(src)
        except Image.DecompressionBombError as e:       # 1.38.57 (security review): the callers' normal error
            raise ValueError(str(e)) from e
        buf = io.BytesIO()
        with im:
            convert(im, remove_bg, title=title).save(buf, "WEBP", quality=90, method=4)
        data = buf.getvalue()
    fsops.write_atomic(dest, data)
    for ext in (".webp", ".gif", ".png"):
        if os.path.exists(stem + ext) and stem + ext != dest:
            os.remove(stem + ext)
    return dest


# ------------------------------------------------------------------ rotation (overlay, per map)
TITLE_ZONE = (0.04, 0.25)   # the gap below the map name starts within this share of the height
MIN_GAP = 8                 # px of fully transparent rows between name and map


def title_split(img: Image.Image):
    """Rows (title_top, gap_top, body_top, body_bottom) if the picture has its name on top, separated from
    the map by fully transparent rows (the supplied callout maps); None otherwise (then all of it rotates)."""
    a = np.asarray(img.convert("RGBA"))[..., 3] > 24
    rows = a.any(axis=1)
    filled = np.flatnonzero(rows)
    if not len(filled):
        return None
    h = img.height
    best = None
    i = int(filled[0])
    while i <= int(filled[-1]):
        if rows[i]:
            i += 1
            continue
        j = i
        while j < h and not rows[j]:
            j += 1
        if TITLE_ZONE[0] * h <= i <= TITLE_ZONE[1] * h and j - i >= MIN_GAP and (best is None or j - i > best[1] - best[0]):
            best = (i, j)
        i = j
    if best is None:
        return None
    return int(filled[0]), best[0], best[1], int(filled[-1]) + 1


def _crop_cols(img: Image.Image) -> Image.Image:
    box = img.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
    return img.crop((box[0], 0, box[2], img.height)) if box else img


def rotate(img: Image.Image, degrees: int, split=None) -> Image.Image:
    """Turn the map clockwise by ``degrees`` (multiple of 90); a name above the map stays upright on top.
    ``split``: result of title_split() (computed once for all frames of a GIF, so the frames do not jump)."""
    turns = (int(degrees) // 90) % 4
    if not turns:
        return img
    img = img.convert("RGBA")
    method = {1: Image.ROTATE_270, 2: Image.ROTATE_180, 3: Image.ROTATE_90}[turns]
    if split is None:
        split = title_split(img)
    if split is None:
        return img.transpose(method)
    top, gap, body_top, bottom = split
    title = _crop_cols(img.crop((0, top, img.width, gap)))
    body = img.crop((0, body_top, img.width, bottom)).transpose(method)
    space = body_top - gap
    out = Image.new("RGBA", (max(title.width, body.width), title.height + space + body.height), (0, 0, 0, 0))
    out.alpha_composite(title, ((out.width - title.width) // 2, 0))
    out.alpha_composite(body, ((out.width - body.width) // 2, title.height + space))
    return out


def rotate_frames(frames, degrees: int):
    """[(image, duration)] turned by ``degrees``; the name/map split of the first frame is used for all."""
    if not frames or not (int(degrees) // 90) % 4:
        return frames
    split = title_split(frames[0][0])
    return [(rotate(img, degrees, split), d) for img, d in frames]


# ------------------------------------------------------------------ floors (Midwich)
FLOOR_MIN_MS = 1000         # a frame shown this long is a floor; the short ones in between only cross-fade
FLOOR_GAP = 0.03            # transparent space between stacked floors (share of one floor's height)


def floor_frames(frames) -> list:
    """Indices of the floors of an animated map: the frames that stay on screen (Midwich: 0 = bottom,
    3 = top, the 100 ms frames between them only fade over). [] for maps with fewer than two."""
    idx = [i for i, (_img, d) in enumerate(frames) if d >= FLOOR_MIN_MS]
    return idx if len(idx) >= 2 else []


def stack_floors(frames, floors, max_h: int = 0) -> Image.Image:
    """All floors one below the other, the top one (last) first, centred, with a small transparent gap;
    scaled down to ``max_h`` px height if it is taller (0 = keep)."""
    pics = [frames[i][0].convert("RGBA") for i in reversed(floors)]
    gap = round(max(p.height for p in pics) * FLOOR_GAP)
    w = max(p.width for p in pics)
    out = Image.new("RGBA", (w, sum(p.height for p in pics) + gap * (len(pics) - 1)), (0, 0, 0, 0))
    y = 0
    for p in pics:
        out.alpha_composite(p, ((w - p.width) // 2, y))
        y += p.height + gap
    if max_h and out.height > max_h:
        out = out.resize((max(1, round(out.width * max_h / out.height)), max_h), Image.BOX)
    return out


def floor_view(frames, floor, max_h: int = 0):
    """What the overlay shows of a map, as ([(image, duration)], floors stacked): maps without floors
    unchanged (animated GIFs keep running); ``floor`` (a frame index from floor_frames) alone; None =
    all floors one below the other in one picture."""
    floors = floor_frames(frames)
    if not floors:
        return frames, 1
    if floor in floors:
        return [(frames[floor][0], 0)], 1
    return [(stack_floors(frames, floors, max_h), 0)], len(floors)


def next_floor(floors, pos):
    """Position in ``floors`` after one press of "Etage": all floors (None) -> first (bottom) -> ... ->
    last -> all floors again."""
    if pos is None:
        return 0
    return pos + 1 if pos + 1 < len(floors) else None


# ------------------------------------------------------------------ map name on top
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts", "FiraSans-ExtraBold.ttf")
# measured on the supplied pictures (1280 px high, map ~1172 px below the name): letters 67 px high,
# shadow 6/7 px to the lower right, 33 px free space between name and map
REF_MAP_H = 1172
FONT_SIZE, SHADOW, GAP, TRACK = 92, (6, 7), 33, 1.6
WHITE, SHADE = (255, 255, 255, 255), (12, 11, 16, 230)


def title_text(name: str) -> str:
    return name.upper().replace("'", "’")


def add_title(img: Image.Image, name: str, font_path: str = FONT) -> Image.Image:
    """``img`` with ``name`` above it, centred, as on the supplied callout pictures (scaled to the map)."""
    img = img.convert("RGBA")
    k = img.height / REF_MAP_H
    text = title_text(name)
    size = max(8, round(FONT_SIZE * k))
    while True:
        font = ImageFont.truetype(font_path, size)
        track = TRACK * size / FONT_SIZE
        fonts = _char_fonts(font, text)
        if all(f is font for f in fonts):
            xs = [font.getlength(text[:i]) + i * track for i in range(len(text))]    # keeps kerning, adds spacing
            box = font.getbbox(text)
        else:
            # 1.50: a name in Chinese, Japanese or Korean (the UI language) – each sign from a font that has it
            xs, x = [], 0.0
            for ch, f in zip(text, fonts):
                xs.append(x)
                x += f.getlength(ch) + track
            tops = [f.getbbox(ch) for ch, f in zip(text, fonts) if ch.strip()] or [font.getbbox("A")]
            box = (0, min(b[1] for b in tops), round(x - track), max(b[3] for b in tops))
        width = round(box[2] - box[0] + track * (len(text) - 1)) if all(f is font for f in fonts) else box[2]
        if width <= img.width * 0.96 or size <= 8:                  # long name on a narrow map: smaller
            break
        size -= 1
    sx, sy = max(1, round(SHADOW[0] * k)), max(1, round(SHADOW[1] * k))
    tw, th = width + sx, box[3] - box[1] + sy
    gap = max(MIN_GAP + 2, round(GAP * k))
    # a name made smaller still has to end inside title_split()'s zone, or it would turn with the map
    pad = max(0, int(TITLE_ZONE[0] * (th + gap + img.height)) + 2 - th)
    w = max(img.width, tw)
    out = Image.new("RGBA", (w, pad + th + gap + img.height), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    x0, y = (w - tw) // 2 - box[0], pad - box[1]
    for dx, dy, colour in ((sx, sy, SHADE), (0, 0, WHITE)):
        for ch, x, f in zip(text, xs, fonts):
            d.text((x0 + x + dx, y + dy), ch, font=f, fill=colour)
    out.alpha_composite(img, ((w - img.width) // 2, pad + th + gap))
    return out


def _char_fonts(font, text: str) -> list:
    """The font for each sign of ``text``: ``font`` where it has the sign, else a fallback (overlay_render.font_for)."""
    if all(ord(c) < 0x2000 for c in text):
        return [font] * len(text)                  # Latin, Cyrillic, Greek: the Fira font has them
    from .overlay_render import font_for
    return [font_for(font, ch) if ch.strip() else font for ch in text]


def retitle(img: Image.Image, name: str) -> Image.Image:
    """1.50 (user: the map's name on the picture stayed English with the UI in another language): the picture with
    the name drawn on top replaced by ``name`` – drawn as ``add_title`` draws it. A picture without a drawn name
    (title_split finds none) comes back unchanged."""
    if not name:
        return img
    parts = title_split(img)
    if parts is None:
        return img
    body = _crop_cols(img.crop((0, parts[2], img.width, img.height)))
    return add_title(body, name)
