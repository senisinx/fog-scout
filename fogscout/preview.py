"""The overlay tab's preview (since 1.61; 1.64, user: "jedes UI-Element in der Vorschau, Regler sofort sichtbar"):
everything the game will show – the map with timer/record/server, the system values with "today", the music
card – rendered with the very functions the overlay windows use, as layers in screen pixels. Pure (PIL only)."""
from __future__ import annotations

import time
import weakref
from functools import lru_cache

from PIL import Image, ImageDraw

from . import layout, media, sysinfo
from . import skin
from .i18n import _
from .overlay_render import (INPUT_RATIO, _content_bottom, add_info, backdrop, backdrop_pad, body_cols, compose, info_card,
                            input_card, lines_above, map_backdrop, map_body, music_body, music_card, music_fit_height,
                            music_full_width, pad_to, render_hud, Same)

SAMPLE_SNAPSHOT = dict(cpu_load=38, cpu_temp=64, gpu_temp=71, gpu_load=92, gpu_name="GPU",
                       vram_used=7.1, vram_total=16, ram_used=17.2, ram_total=32, gpu_power=241,
                       fps=144.0, core_max=81, cpu_power=88)     # FPS, core and power: only when switched on (hud_rows)
HWINFO_ONLY = ("cpu_temp", "cpu_power", "fps")      # of these, what only HWiNFO can tell


RENDER_H = 1440              # pictures at this game height at most: smaller ones distort (fonts have a minimum size)


@lru_cache(maxsize=1)
def sample_cover() -> Image.Image:
    """A made-up cover for the preview while nothing plays."""
    c = Image.new("RGBA", (96, 96))
    d = ImageDraw.Draw(c)
    for y in range(96):
        t = y / 96
        d.line([(0, y), (96, y)], fill=(int(200 - 150 * t), int(30 + 20 * t), int(60 + 120 * t), 255))
    d.ellipse((24, 24, 72, 72), outline=(255, 230, 120, 255), width=5)
    return c


def sample_snapshot(hwinfo: bool = True):
    """Made-up readings; without ``hwinfo`` none of the values only HWiNFO has."""
    return sysinfo.Snapshot(t=time.time(), **{k: v for k, v in SAMPLE_SNAPSHOT.items() if hwinfo or k not in HWINFO_ONLY})


def overlay_picture(pic, map_h: int, caption: str, transparent: bool, timer: str, server: str, ping, record: str,
                    text_h: int = 0, dark_area: bool = False, style: str = "classic", accent=None, name: str = "",
                    realm: str = "", lines_top: bool = False, memo=(), last=(), score=(), title: bool = True):
    """The map window's picture (PictureOverlay.render for one frame); ``pic`` None = info only; ``text_h``: size
    of the name and the lines below (1.65: its own, not the map's). ``style`` (1.3.1): glass / chips / line draw
    the card in skin.map_card (``name``/``realm`` for its header; 1.8.27: chips too)."""
    text_h = max(40, text_h or map_h)
    if style != "classic":                           # 1.8.27: one card for every modern style
        body = map_body(pic, map_h, _split(pic)) if pic is not None else None
        card = skin.map_card(body, name, realm, timer, "", record, server, ping, (), text_h, style, accent,
                             lines_top=lines_top, memo=memo, last=last, score=score)
        if body is None and skin.LINES in card.info:   # the lines alone: all of it
            card.info[skin.LINES] = (0, card.height)
        return card
    base = compose(pic, map_h, caption, transparent, False, text_h, _split(pic), _cols(pic), title) \
        if pic is not None else Image.new("RGBA", (1, 1), (0, 0, 0, 0))
    rows = None                                      # FSC-0082: the rows the lines stand in (skin.LINES)
    if (timer or server or record or memo or last or score) and lines_top and pic is not None:      # 1.8.34
        block = add_info(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), timer, server, text_h,
                         backdrop=not transparent, ping=ping, record=record, memo=memo, last=last, score=score)
        base = lines_above(base, block, text_h)
        rows = (0, block.height)
    elif timer or server or record or memo or last or score:
        below = _content_bottom(base) if pic is not None else 0
        base = add_info(base, timer, server, text_h, backdrop=not transparent, ping=ping, record=record, memo=memo,
                        last=last, score=score)
        rows = (below, base.height)
    if dark_area:
        box = base.getchannel("A").getbbox() if rows else None
        base = map_backdrop([base], text_h)[0]
        if box:                                      # cut to what shows, then the area's edge around it
            shift = backdrop_pad(text_h) - box[1]
            rows = (max(0, rows[0] + shift), min(base.height, rows[1] + shift))
    if rows:
        base.info[skin.LINES] = rows
    return base


_SPLITS: dict = {}
_BODY: list = [None, None]                  # [key, body] of the music card: only its progress changes each second


def _music_body(rows, cover, height, style, look):
    """music_body once per song and size (1.3.3, user: the window felt laggy – the preview drew cover, text and
    shadow anew every second although only the progress strip moved; the HUD window splits it since 1.2.13)."""
    key = (repr(rows), Same(cover), height, style, "accent" in look, tuple(k for k in look if k.startswith("cover_")))
    if _BODY[0] != key:
        _BODY[0], _BODY[1] = key, (music_body(rows, cover, height, style, look), cover)   # cover kept: id stays
    return _BODY[1][0]


def _cached(key, pic, make):
    """The value cached for ``pic`` under ``key`` (built by ``make`` when missing). 1.28: the entry holds a weak
    reference to its picture – keyed by id() alone, a picture freed meanwhile handed its id (and its title row and
    columns) to a new one (seen on Python 3.14: the timer was set beside the map instead of below)."""
    entry = _SPLITS.get(key)
    if entry is not None and entry[0]() is pic:
        return entry[1]
    value = make()
    _SPLITS.clear() if len(_SPLITS) > 16 else None
    _SPLITS[key] = (weakref.ref(pic), value)
    return value


def _cols(pic):
    """overlay_win32.body_cols of the picture (1.8.24), once per picture."""
    return _cached(("cols", id(pic)), pic, lambda: body_cols(pic, _split(pic)))


def extent(pic):
    """(w, h) the map's size is fitted by: as wide as what is drawn below its name (1.8.24)."""
    cols = _cols(pic) if _split(pic) else None
    return (cols[1] - cols[0] if cols else pic.width), pic.height


def _split(pic):
    """Row where the map starts below its drawn-in name (mapimage.title_split), once per picture (1.65.4)."""
    def make():
        from .mapimage import title_split
        parts = title_split(pic)
        return parts[2] if parts else None
    return _cached(id(pic), pic, make)


_CACHE: dict = {}             # {layer: {inputs: picture}}: a slider that moves the map does not redraw the others
CACHE_PER_LAYER = 8           # 1.3.3: the map is tried at a few sizes per refresh (smaller text, smaller map) – with
                              # one slot per layer those evicted each other and the map was scaled anew 4×/s


def fitted(render, height: int, avail_w: float, key=None, fits=None):
    """render(height) once more smaller when it is wider than ``avail_w`` (like App._hud_place); ``key``: the
    layer's name and inputs – the same inputs give the same picture without drawing it again; ``fits`` (1.8.24):
    gets {name: drawn height / asked height} – below 1 the bar holds the element back, a bigger size shows nothing."""
    slot = hit = None
    if key is not None:
        slot = _CACHE.setdefault(key[0], {})
        hit = slot.get((key[1:], height, avail_w))
    if hit is None:
        used = height
        img = render(height)
        if avail_w > 0 and img.width > avail_w:
            used = max(200, int(height * avail_w / img.width))
            img = render(used)
        hit = (img, used)
        if slot is not None:
            if len(slot) >= CACHE_PER_LAYER:
                slot.pop(next(iter(slot)))              # the oldest entry
            slot[(key[1:], height, avail_w)] = hit
    if fits is not None and key is not None:
        fits[key[0]] = hit[1] / max(1, height)
    return hit[0]


def music_rows(now: media.NowPlaying, wall: float):
    """Rows and cover of the music card: what plays, else a sample (so the preview always shows the card)."""
    if media.playing(now, wall):
        p = media.progress(now, wall)
        return media.rows(now, wall, "", sysinfo.DIM, sysinfo.WHITE), now.cover, \
            (int(p[0]), int(p[1])) if p else None
    sample = media.NowPlaying("Blinding Lights", "The Weeknd", True, wall)
    return media.rows(sample, wall, "", sysinfo.DIM, sysinfo.WHITE), sample_cover(), (70, 176)


def layers(gw: int, gh: int, o: dict, hud_side: str, hud_rows: list, hud_own, map_pic, caption: str,
           info: dict, height_frac: float, music=None, today=None, editing: bool = False, accent=None,
           upnext=None, fits=None, inputs=None, loadouts=None, charts=None, hud_pic=None, timers=None, duel=None,
           zones=None, stacked=1):
    """[(name, picture, x, y)] in screen pixels, bottom to top, + the map's (x, y, w, h) for clicks.
    ``o`` = settings["overlay"], ``hud_side`` = settings["sysinfo"] ("" for none), ``info`` = timer/server/ping/
    record lines, ``music`` = (rows, cover) or None, ``today`` = rows of "today" (its own card, 1.2.6) or None,
    ``inputs`` = the layout of the input card (1.39: "keyboard" / "gamepad", drawn with made-up keys) or None,
    ``loadouts`` = ``placed(o, game)`` of the loadouts – (picture, x, y) or None (1.57: app_loadouts, sample) or None,
    ``hud_pic`` = (``f(height, min width)`` -> the system values as a picture, cache key) for a sysview view
    (1.57.75) or None = the text rows,
    ``charts`` = ``f(game height, room)`` -> the charts' card (1.57.73, app_charts.picture with made-up values) or None,
    ``timers`` = the same for the countdowns' card (1.57.116, app_timers.picture) or None,
    ``upnext`` = (label, items) of the Spotify queue on the music card (1.8) or None, ``fits`` (1.8.24): a dict
    that gets {element: shown size / asked size} – "map", "text", "hud", "today", "music". ``zones`` (FSC-0082): a
    dict that gets {"text": ("map", dx, dy, w, h)} while the lines are drawn with the map – the part of the layer
    "map" they stand in (a click there means the element "Infos", the layer is still the map's). ``stacked`` (2.0.1):
    how many floors ``map_pic`` shows one below the other (Midwich: 2)."""
    fits = {} if fits is None else fits
    margin = int(gh * o["margin"])
    bar = layout.bar_width(gw, gh)
    avail = layout.max_width(bar, margin) if bar >= layout.MIN_BAR else gw / 3
    align, gap = o.get("bar_align", "centre"), layout.stack_gap(o, gh)        # 1.2.8
    out = []
    hud = None
    if bar < layout.MIN_BAR and not editing:                # like the App: without black bars only own places
        hud_side = hud_side if hud_side in ("custom", "above", "top") else ""   # (in the move mode everything shows, to drag it)
        today = today if o.get("today_pos", "below") == "custom" else None
        music = music if o.get("media_pos", "below") == "custom" else None
        charts = charts if o.get("charts_pos", "under_music") == "custom" else None
        timers = timers if o.get("timers_pos", "under_today") == "custom" else None
    style = o.get("style", "classic") if o.get("style", "classic") in skin.STYLES else "classic"   # 1.3
    modern = style != "classic"
    game = (0, 0, gw, gh)
    bands = layout.bar_bands(o, game, margin)               # 1.8.14: the limiter lines of the bars, like the App

    def render_cards(mins: dict):
        """The system values and the cards; ``mins`` = {name: min width} (1.8.29: one width per bar)."""
        hud = None
        if hud_side and hud_rows:
            hh = int(gh * min(2.0, max(0.6, float(o.get("hud_scale", 1.0)))))      # its own size (1.64.9)
            boxed = bool(o.get("hud_backdrop", False))
            mw = mins.get("hud", 0)
            hud_bar = o.get("hud_view", "rows") == "bar"    # FSC-0089: in no column, as wide as its readings
            hud = fitted((lambda h: hud_pic[0](h, mw)), hh,
                         gw - 2 * margin if hud_bar else avail, ("hud", "pic", hud_pic[1], mw), fits) \
                if hud_pic is not None else fitted((lambda h: skin.card(hud_rows, h, style, accent, _("SYSTEM"), min_w=mw)) if modern else
                         (lambda h: backdrop(pad_to(render_hud(hud_rows, h), mw), h) if boxed
                          else pad_to(render_hud(hud_rows, h), mw)), hh, avail,
                         ("hud", repr(hud_rows), boxed, style, accent, mw), fits)
        cards = {}                                          # name: (picture, position setting, own place)
        if today:
            th = int(gh * min(2.0, max(0.6, float(o.get("today_scale", 1.0)))))
            tboxed = bool(o.get("today_backdrop", False))
            tspot = o.get("today_pos", "below")
            mw = mins.get("today", 0)
            cards["today"] = (fitted((lambda h: skin.card(today, h, style, accent, min_w=mw)) if modern else
                                     (lambda h: backdrop(pad_to(render_hud(today, h), mw), h) if tboxed
                                      else pad_to(render_hud(today, h), mw)),
                                     th, avail if tspot != "custom" else gw / 3,
                                     ("today", repr(today), tboxed, style, accent, mw), fits),
                              tspot, o.get("today_xy"))
        if music:
            rows_m, cover, prog = music
            prog = prog if o.get("media_progress", True) else None
            scale = max(60, min(200, o.get("media_scale", 1.0) * 100)) / 100
            spot = o.get("media_pos", "below")
            show_cover = cover if o.get("media_cover", True) else None
            look = media.look(o)
            mstyle = o.get("media_style", "big")
            npos = o.get("media_next_pos", "below")
            room = avail if spot != "custom" else gw / 3
            queue = (str(upnext[0]), len(upnext[1])) if upnext and upnext[1] else None
            shape = (bool(o.get("media_cover", True)), mstyle, bool(prog), tuple(sorted(look)), style, accent,
                     queue, npos)

            def mw(h, col=mins.get("music", 0)):
                """1.50.3: the card's fixed width like the App's (the longest title's, never wider than the bar)."""
                return max(col, min(int(music_full_width(int(h), *shape)), int(room)))
            asked_h = int(gh * scale)
            fit_h = music_fit_height(asked_h, room, *shape)   # one size for every song, like the App
            cards["music"] = (fitted((lambda h: skin.music(rows_m, show_cover, h, style, prog, look, accent, mstyle,
                                                           upnext, npos, min_w=mw(h))) if modern
                                     else (lambda h: music_card(_music_body(rows_m, show_cover, h, mstyle, look), h,
                                                                mstyle, prog, look, upnext, npos, min_w=mw(h))),
                                     fit_h, room,
                                     ("music", repr(rows_m), Same(show_cover), mstyle, prog, look, style, accent,
                                      repr(upnext), npos, mins.get("music", 0), o.get("media_cover", True)), fits),
                              spot, o.get("media_xy"))
            fits["music"] = fits.get("music", 1.0) * fit_h / max(1, asked_h)   # the slider's mark: of the asked size
        if charts is not None:                              # 1.57.73: like App._charts_card
            cspot = o.get("charts_pos", "under_music")
            cards["charts"] = (charts(gh, avail if cspot != "custom" else gw / 3), cspot, o.get("charts_xy"))
        if timers is not None:                              # 1.57.116: like App._timers_card
            tspot = o.get("timers_pos", "under_today")
            cards["timers"] = (timers(gh, avail if tspot != "custom" else gw / 3), tspot, o.get("timers_xy"))
        return hud, cards

    def place_all(hud, cards):
        # system values and cards first (1.2.11: like the App), the map moves below / above what stands at the
        # top / bottom of its bar – except with the system values right above the map: those follow it afterwards
        hud_rect = None
        if hud is not None and hud_side != "above":
            hx, hy = layout.hud_preview_xy(hud_side, gw, gh, margin, hud.size, hud_own, None, align, gap)
            hud_rect = layout.clamp_box((hx, hy, hud.width, hud.height), game,
                                        layout.own_bands(o, bands) if hud_side == "custom" else bands)   # 1.45
        spots = {n: c[1] for n, c in cards.items()}
        free = {n: (c[0].size, c[1], c[2]) for n, c in cards.items()
                if hud_side != "above" or not layout.hangs_on_hud(n, spots)}  # the rest waits for the values
        return hud_rect, spots, layout.place_cards(game, free, hud_rect if hud_side != "top" else None, margin, align, gap, bands=bands,
                                                   own_lines=layout.own_bands(o, bands))

    hud, cards = render_cards({})
    hud_rect, spots, placed = place_all(hud, cards)
    if o.get("cards_same_width", True):                     # 1.8.29: the cards in one bar at the widest width
        boxes = dict(placed)
        if hud_rect:
            boxes["hud"] = hud_rect
        mins = layout.column_widths(boxes, game)
        if mins:
            hud, cards = render_cards(mins)
            hud_rect, spots, placed = place_all(hud, cards)
    drop = lift = 0
    span = layout.map_bar_range(o["anchor"], o.get("pos_x", 0.0), 0, gw, bar)
    band = bands["left" if span[0] <= 0 else "right"] if bands and span else None
    if span and o["anchor"] != "custom":
        fixed = [hud_rect] + [placed[n] for n in placed if cards[n][1] != "custom"]
        drop, lift = layout.bar_room(fixed, span[0], span[1], 0, gh, margin, gap, band)
        if band and hud is not None and hud_side == "above":     # values + cards above the map (1.8.14)
            drop += layout.follow_reserve(hud.height, {n: c[0].size for n, c in cards.items()}, spots, gap)
    text_h = int(gh * 0.36 * min(2.0, max(0.5, float(o.get("text_scale", 1.0)))))     # App._text_height
    dark = bool(o.get("map_backdrop", False))
    # 1.8.24: the lines as an element of their own ("text") – drawn first, the map makes room for them
    apart = layout.info_apart(o) and map_pic is not None
    ispot = o.get("info_pos", "below")
    lines = {k: v for k, v in info.items() if k in ("name", "realm")} if apart else info
    info_pic = None
    if apart and (info.get("timer") or info.get("server") or info.get("record") or info.get("memo")
                  or info.get("last") or info.get("score") or editing):
        timer = info.get("timer", "") or ("0:00" if editing else "")
        info_pic = fitted(lambda hh: info_card(timer, info.get("server", ""), info.get("ping"), "",
                                               info.get("record", ""), hh, style, accent,
                                               o.get("transparent", True), dark, memo=info.get("memo", ()),
                                               last=info.get("last", ()), score=info.get("score", ())),
                          text_h, avail if bar >= layout.MIN_BAR else 0,
                          ("text", repr(info), timer, style, accent, o.get("transparent", True), dark), fits)
        idrop, ilift = layout.info_reserve(o, info_pic.size, gap)
        drop, lift = drop + idrop, lift + ilift
    own = layout.own_block(o, info_pic.size if info_pic is not None else None, gap)   # own place: one block
    aspect = extent(map_pic)[0] / map_pic.height if map_pic is not None else 0.8
    rows = sum(1 for k in ("timer", "server", "record", "last", "score") if lines.get(k))
    rows += 1 if lines.get("timer") else 0
    rows += len(lines.get("memo") or ())                            # 1.8.54: the own note's lines
    _x, _y, _w, _h, mh = layout.preview_rect(gw, gh, o["anchor"], o.get("pos_x", 0.0), o.get("pos_y", 0.0),
                                             height_frac, o["margin"], o.get("keep_in_bar", True), aspect, rows,
                                             drop, bool(o.get("grow_past_bar", False)), lift,
                                             bool(o.get("fill_bar", False)) and bar >= layout.MIN_BAR,
                                             bool(o.get("same_size", False)), stacked)
    def map_pic_at(h, th):
        return fitted(lambda hh: overlay_picture(map_pic, hh, caption, o.get("transparent", True),
                                                 lines.get("timer", ""), lines.get("server", ""), lines.get("ping"),
                                                 lines.get("record", ""), th, dark, style, accent,
                                                 lines.get("name", ""), lines.get("realm", ""), top,
                                                 lines.get("memo", ()), lines.get("last", ()),
                                                 lines.get("score", ()), bool(o.get("show_name", True))),
                      h, 0, ("map", Same(map_pic), caption, o.get("transparent", True), dark, repr(lines), th, style,
                             accent, top, bool(o.get("show_name", True))))

    top = o.get("info_pos") == "inside_top" and not apart          # 1.8.34: the lines above the map

    over = map_pic_at(mh, text_h)
    x0, _y0 = layout.preview_place(gw, gh, o["anchor"], o.get("pos_x", 0.0), o.get("pos_y", 0.0), margin, False,
                                   over.width, over.height, drop)
    in_bar = (o["anchor"] == "auto" or o.get("keep_in_bar", True)) and \
        layout.bar_side(o["anchor"], x0, over.width, 0, gw, bar)
    edge = min(skin.frame_pad(style, text_h) if modern else backdrop_pad(text_h) if dark else 0, max(0, margin - 2))
    th = text_h
    if in_bar and over.width > avail + 2 * edge and not o.get("grow_past_bar", False):
        map_w = round(mh * aspect) + 2 * edge
        for _try in range(3):                           # lines wider: smaller text (the area's edge does not scale)
            if over.width <= avail + 2 * edge or over.width <= map_w or th <= 40:
                break
            th = max(40, int(th * (avail + 2 * edge) / over.width))
            over = map_pic_at(mh, th)
        if over.width > avail + 2 * edge:               # still too wide: the map too
            g = (avail + 2 * edge) / over.width
            mh, th = max(80, int(mh * g)), max(40, int(th * g))
            over = map_pic_at(mh, th)
    over_h_room = gh - drop - lift - 2 * margin if o["anchor"] != "custom" else \
        layout.own_room((x0, 0, over.width, over.height), game, layout.own_bands(o, bands))   # 1.8.22 / 1.45
    over_h_room -= own[0]
    for _try in range(3):                                   # the lines below the map made it too tall: smaller
        if over.height <= over_h_room or mh <= 80:
            break
        mh = max(80, mh - (over.height - over_h_room))
        over = map_pic_at(mh, th)
    asked = gh * min(0.9, max(0.05, height_frac)) * stacked      # the slider is the size of one floor
    fits["map"] = mh / max(1.0, asked)
    if not apart:
        fits["text"] = th / max(1, text_h)
    mx, my = layout.preview_place(gw, gh, o["anchor"], o.get("pos_x", 0.0), o.get("pos_y", 0.0), margin,
                                  o.get("keep_in_bar", True), over.width, over.height, drop, align, lift, own)
    if in_bar and edge:                                 # the area's edge may stand in the margin (like the App)
        mx = int(layout.clamp_x(in_bar, mx, over.width, 0, gw, bar, margin - edge))
    if o["anchor"] == "custom":                         # 1.45: inside the window, between lines switched on
        my = max(own[1], min(my, gh - over.height - own[0] + own[1]))
        if layout.own_bands(o, bands):
            my = layout.clamp_box((mx, my - own[1], over.width, over.height + own[0]), game, bands)[1] + own[1]
    map_rect = (mx, my, over.width, over.height)
    out.append(("map", over, mx, my))
    rows = over.info.get(skin.LINES) if not apart else None
    if zones is not None and rows and rows[1] > rows[0]:
        zones["text"] = ("map", 0, rows[0], over.width, rows[1] - rows[0])
    block = map_rect                                    # what hangs above/below the map goes around both
    if info_pic is not None:
        ix, iy = layout.info_xy(ispot, map_rect, info_pic.size, game, gap, margin, o.get("info_xy"), align, bands,
                                own_lines=layout.own_bands(o, bands))
        out.append(("text", info_pic, ix, iy))
        if ispot != "custom":
            block = layout.union(map_rect, (ix, iy, info_pic.width, info_pic.height))
    if hud is not None and hud_side == "above":             # right above the map, the cards below them
        side = layout.box_side(block, game) if bands else None
        hx, hy = layout.hud_preview_xy(hud_side, gw, gh, margin, hud.size, hud_own, block, align, gap,
                                       top=bands[side][0] if side else 0)
        hud_rect = layout.clamp_box((hx, hy, hud.width, hud.height), game, bands)
        hy = hud_rect[1]
        placed = layout.place_cards(game, {n: (c[0].size, c[1], c[2]) for n, c in cards.items()},
                                    hud_rect, margin, align, gap, up=hy < block[1], below_box=block, bands=bands,
                                    own_lines=layout.own_bands(o, bands))
    if hud_rect is not None:
        out.append(("hud", hud, hud_rect[0], hud_rect[1]))
    for name, (cx, cy, _w, _h) in placed.items():       # stacked in order (1.2.7), like the App
        out.append((name, cards[name][0], cx, cy))
    if inputs:                                          # 1.39: like App._inputs_place
        from .inputs import SAMPLE
        ih = layout.inputs_height(o, game, margin, INPUT_RATIO)
        ipic = input_card(SAMPLE, inputs, ih, accent, bool(o.get("inputs_backdrop", True)))
        ix, iy = layout.inputs_xy(o.get("inputs_pos", "bottom_right"), game, ipic.size, margin, o.get("inputs_xy"),
                                  bands)
        out.append(("inputs", ipic, ix, iy))
    if duel is not None:                                # 1.57.125: like App._duel_place
        from .duel import xy as duel_xy
        dpic = duel(gh)
        dx, dy = duel_xy(o.get("duel_pos", "top"), game, dpic.size, o.get("duel_xy"))
        out.append(("duel", dpic, dx, dy))
    if loadouts is not None:                            # 1.57: like App._loadouts_place
        at = loadouts(o, game)
        if at is not None:
            out.append(("loadouts",) + tuple(at))
    # 1.8.25: like App._el_resolve – nothing on the map, on another element or on a keep-out area (Discord)
    names = {n: i for i, (n, *_r) in enumerate(out)}
    order = [n for n in ("hud", "text", "today", "music", "charts", "timers", "inputs", "duel", "loadouts")
             if n in names]
    boxes = [(n, (out[names[n]][2], out[names[n]][3], out[names[n]][1].width, out[names[n]][1].height))
             for n in order]
    own = layout.own_places(o, hud_side)                    # 1.45: put there by hand – they stay
    held = layout.held_at_list(o, dict(boxes).get("loadouts"), [map_rect], game)        # FSC-0104
    shift = layout.resolve(boxes, [map_rect], game, bands, gap, keep=own, held=held)
    for n, (dx, dy) in shift.items():
        name, img, lx, ly = out[names[n]]
        out[names[n]] = (name, img, lx + dx, ly + dy)
    return out, map_rect
