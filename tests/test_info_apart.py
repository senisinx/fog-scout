"""1.8.24 (user: "die Map mit der Scrollbar grösser – ändert sich nicht in der Vorschau", "Zeit etc. nicht mehr mit
der Map verbunden, eigene Elemente – ich will ab und zu nur die eigentliche Map-Grösse ändern")."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest  # noqa: E402
from PIL import Image  # noqa: E402

from fogscout import layout, preview  # noqa: E402
from fogscout import overlay_win32 as ow  # noqa: E402
from fogscout.config import DEFAULTS  # noqa: E402
from fogscout.mapimage import title_split  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the whole program, like tests/test_uimodel.py: Linux only – on Windows it would touch the system (hosts file …)
WHOLE_APP = pytest.mark.skipif(sys.platform == "win32", reason="whole app on Linux only (CI); native parts: tests/test_windows.py")
COAL = os.path.join(ROOT, "maps", "McMillan", "Coal Tower.webp")
W, H = 3440, 1440
INFO = {"timer": "3:27", "server": "Frankfurt", "ping": 31.0, "record": "Bilanz: Ø 2,8 Kills · 12 Runden",
        "name": "Coal Tower", "realm": "MacMillan Estate"}


def _o(**kw):
    o = dict(DEFAULTS["overlay"])
    o.update(kw)
    return o


class _Root:
    def after(self, *a):
        return None

    def after_cancel(self, *a):
        pass


class _Overlay(ow.PictureOverlay):
    def _push(self, *a):
        pass


def test_the_map_is_cut_to_what_is_drawn_so_it_can_grow_in_the_bar():
    """Coal Tower's map took 270 of the 406-px picture: the transparent strips beside it filled the bar."""
    pic = Image.open(COAL).convert("RGBA")
    split = title_split(pic)[2]
    cols = ow.body_cols(pic, split)
    assert cols and cols[1] - cols[0] < pic.width * 0.8
    whole = ow.compose(pic, 500, "", True, False, 300, split)
    cut = ow.compose(pic, 500, "", True, False, 300, split, cols)
    assert cut.height == whole.height and cut.width < whole.width
    ov = _Overlay(_Root())
    ov.set_map(COAL, "")
    iw, ih = ov.map_extent()
    assert iw == cols[1] - cols[0] and ih == pic.height
    for o in (_o(info_pos="below"), _o(info_pos="inside")):
        sizes = {}
        for v in (0.30, 0.40):
            fits = {}
            layers, rect = preview.layers(W, H, o, "", [], None, pic, "", INFO, v, fits=fits)
            sizes[v] = rect[3]
            assert rect[2] <= layout.bar_width(W, H)                   # still inside the bar
        assert sizes[0.40] > sizes[0.30]                               # 1.8.23: stopped at ~31 %


def test_the_lines_are_their_own_element_and_keep_their_size_when_the_map_changes():
    pic = Image.open(COAL).convert("RGBA")
    texts, maps = set(), set()
    for v in (0.2, 0.25, 0.3):
        layers, rect = preview.layers(W, H, _o(info_pos="below"), "", [], None, pic, "", INFO, v)
        by = {n: (img, x, y) for n, img, x, y in layers}
        img, x, y = by["text"]
        texts.add(img.size)
        maps.add(rect[3])
        assert y >= rect[1] + rect[3]                                 # right below the map
        assert x >= 0 and x + img.width <= layout.bar_width(W, H)     # in its bar
    assert len(texts) == 1 and len(maps) == 3                         # only the map changed
    layers, rect = preview.layers(W, H, _o(info_pos="above"), "", [], None, pic, "", INFO, 0.3)
    by = {n: (img, x, y) for n, img, x, y in layers}
    assert by["text"][2] + by["text"][0].height <= rect[1]           # above
    layers, rect = preview.layers(W, H, _o(info_pos="custom", info_xy=[0.5, 0.1]), "", [], None, pic, "", INFO, 0.3)
    by = {n: (img, x, y) for n, img, x, y in layers}
    img, x, y = by["text"]
    assert abs(x + img.width / 2 - W / 2) <= 1                        # its centre where it was dropped
    layers, rect = preview.layers(W, H, _o(info_pos="inside"), "", [], None, pic, "", INFO, 0.3)
    assert [n for n, *_r in layers] == ["map"]                        # as before: drawn with the map


def test_the_overlay_draws_the_map_alone_and_the_lines_as_a_card():
    ov = _Overlay(_Root())
    ov.set_map(COAL, "")
    ov.set_timer("3:27")
    ov.set_record("Ø 2.8 Kills · 12 Runden")
    ov.text_height = 300
    with_lines = ov.render(500, push=False)
    ov.set_info_apart(True)
    alone = ov.render(500, push=False)
    assert alone[1] < with_lines[1]                                   # the lines left the map window
    card = ov.info_picture(300)
    assert card is not None and card.height > 0
    assert ov.info_picture(300) is card                               # drawn once per content
    ov.set_timer("")
    ov.set_record("")
    assert ov.info_picture(300) is None and ov.info_picture(300, "0:00") is not None
    assert layout.info_reserve(_o(info_pos="below", anchor="auto"), (100, 50), 8) == (0, 58)
    assert layout.info_reserve(_o(info_pos="above", anchor="auto"), (100, 50), 8) == (58, 0)
    assert layout.info_reserve(_o(info_pos="inside"), (100, 50), 8) == (0, 0)
    assert not layout.info_apart(_o(info_pos="below", show_map=False))    # "nur Infos": the lines are all


def test_the_lines_below_a_map_at_the_bottom_go_above_it_and_stay_on_screen():
    game = (0, 0, W, H)
    x, y = layout.info_xy("below", (20, H - 300, 400, 290), (380, 90), game, 8, 17)
    assert y + 90 <= H and y < H - 300
    x, y = layout.info_xy("above", (20, 5, 400, 290), (380, 90), game, 8, 17)
    assert y >= 5 + 290
    assert layout.union((0, 0, 10, 10), (5, 20, 10, 10)) == (0, 0, 15, 30)
    assert layout.union(None, (1, 2, 3, 4)) == (1, 2, 3, 4)


def test_the_music_cover_can_be_round_or_square_in_every_style():
    """1.8.24 (user: "im Spotify-Overlay die Option zwischen runden und eckigen Bildern")."""
    from fogscout import media, skin
    from fogscout.sysinfo import DIM, WHITE
    cover = Image.new("RGB", (300, 300), (200, 40, 40))
    rows = [[("Blinding Lights", WHITE)], [("The Weeknd", DIM)]]
    assert media.look(_o(media_cover_shape="round"))[-1] == "cover_round"
    assert not any(k.startswith("cover_") for k in media.look(_o()))
    assert ow.cover_radius(("cover_round",), 100, 7) == 50 and ow.cover_radius(("cover_square",), 100, 7) == 0
    assert ow.cover_radius((), 100, 7) == 7

    def corner_alpha(pic):
        """Alpha in the top-left corner of the cover: find the first red pixel row, look at its far left."""
        px = pic.convert("RGBA").load()
        for y in range(pic.height):
            xs = [x for x in range(pic.width) if px[x, y][0] > 150 and px[x, y][1] < 90 and px[x, y][3] > 200]
            if xs:
                return len(xs)                                   # red pixels in the cover's first row
        return 0
    for style in ("classic",) + tuple(s for s in skin.STYLES if s != "classic"):
        for layout_ in ("big", "compact"):
            widths = {}
            for shape in ("round", "square"):
                look = ("cover_" + shape,)
                pic = ow.music_picture(rows, 800, cover, layout_, None, look, style, None)
                widths[shape] = corner_alpha(pic)
            assert widths["square"] > widths["round"], (style, layout_, widths)   # a circle starts narrow


def test_a_page_never_changes_width_when_its_scroll_bar_comes_and_goes():
    """1.8.24 (user: "das GUI springt ab und zu kurz nach links und dann wieder zurück")."""
    from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
    from fogscout import qt_window
    from fogscout.qt_common import _scroll_page
    qt_window.application()
    page, lay = _scroll_page("Test")
    page.resize(600, 300)
    page.show()
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QScrollArea
    sa = page.findChild(QScrollArea)

    def settle(cond, ms=1000):                       # the layout runs on timers: wait for it, not a fixed time
        for _i in range(ms // 20):
            QTest.qWait(20)
            if cond():
                return True
        return cond()
    assert settle(lambda: sa.viewport().width() > 0)
    width = sa.viewport().width()
    bar = sa.verticalScrollBar()
    assert bar.property("idle") is True
    extra = QWidget()
    QVBoxLayout(extra).addWidget(QLabel("x\n" * 60))
    lay.addWidget(extra)
    assert settle(lambda: bar.maximum() > 0 and bar.property("idle") is False)
    assert sa.viewport().width() == width                              # the content did not move
    extra.hide()
    assert settle(lambda: bar.property("idle") is True)
    assert sa.viewport().width() == width
    page.close()


def test_the_queue_beside_the_card_fills_its_height():
    """1.8.24 (user: "wenn rechts angezeigt wird, was abgespielt wird, soll die Liste verlängert werden, bis sie
    da voll ist")."""
    from fogscout import skin
    from fogscout.app_spotify import SAMPLE_UPNEXT
    from fogscout.sysinfo import DIM, WHITE
    cover = Image.new("RGB", (300, 300), (200, 40, 40))
    rows = [[("Blinding Lights", WHITE)], [("The Weeknd", DIM)]]
    up = ("ALS NÄCHSTES", SAMPLE_UPNEXT)
    for style in ("classic",) + tuple(s for s in skin.STYLES if s != "classic"):
        tall = ow.music_picture(rows, 1440, cover, "big", (30, 200), (), style, None, up, "right")
        alone = ow.music_picture(rows, 1440, cover, "big", (30, 200), (), style, None)
        assert tall.height <= alone.height + 2, style                   # the list never makes the card taller
        short = ow.music_picture(rows, 1440, cover, "compact", (30, 200), (), style, None, up, "right")
        assert short.width > 0
    n_big = ow.upnext_rows("X", SAMPLE_UPNEXT, 1440, 600)
    n_small = ow.upnext_rows("X", SAMPLE_UPNEXT, 1440, 150)
    assert n_big > n_small >= 1 and n_big <= len(SAMPLE_UPNEXT)
    assert skin.upnext_fit("X", 10, 1000, 1.0) == 10 and skin.upnext_fit("X", 10, 120, 1.0) == 4     # 24 + 16 + 4 · 20 − 4 = 116 px
    assert skin.upnext_fit("X", 10, 10, 1.0) == 1


def test_no_element_lies_on_another_or_on_the_map():
    """1.8.25 (user: "alle UI-Elemente beachten, damit es immer sauber aussieht"): every element that would lie on
    another or on the map moves up or down. (Until 1.57.9 also off Discord's overlay areas – removed, user: "Drin
    soll nur Fog Scout sein": the bars' lines are the limiter's alone.)"""
    from fogscout import media, sysinfo
    game = (0, 0, W, H)
    o = _o()
    assert layout.bar_bands(o, game, 17) is None                            # the limiter off: no lines at all
    assert not hasattr(layout, "keep_out_boxes") and not hasattr(layout, "DISCORD_ZONES")
    side = layout.resolve([("d", (3000, 900, 400, 1000))], [(2800, 800, 220, 400)], game, None, 8)   # no room above/below
    assert side == {"d": (3028 - 3000, 0)}                                                         # → sideways in its bar
    # the resolver: a box on the map moves below it, one with no free place stays
    m = (17, 100, 400, 800)
    shift = layout.resolve([("a", (20, 300, 380, 100)), ("b", (20, 300, 380, 100))], [m], game, None, 8)
    assert shift["a"] == (0, 908 - 300) and shift["b"] == (0, 1016 - 300)
    assert layout.resolve([("c", (20, 0, 380, 1440))], [m], game, None, 8) == {}
    # the preview: every combination of places – nothing overlaps anything
    rows = [[("CPU ", sysinfo.DIM), ("64°C", sysinfo.WHITE)], [("GPU ", sysinfo.DIM), ("71°C", sysinfo.WHITE)]]
    today = [[("HEUTE ", sysinfo.DIM), ("3 RUNDEN · 1:12", sysinfo.WHITE)]]
    music = preview.music_rows(media.NowPlaying(), 0.0)
    pic = Image.open(COAL).convert("RGBA")
    bad = []
    for tpos in ("below", "bottom_left", "bottom_right", "under_music"):
        for mpos in ("below", "bottom_left", "bottom_right", "under_today"):
            for spot in ("below", "custom"):
                o2 = _o(today_pos=tpos, media_pos=mpos, info_pos=spot, info_xy=[0.06, 0.4])
                layers, _r = preview.layers(W, H, o2, "right", rows, None, pic, "", INFO, 0.36, music, today)
                boxes = [(n, (x, y, img.width, img.height)) for n, img, x, y in layers]
                for i, (n, b) in enumerate(boxes):
                    for n2, b2 in boxes[:i]:
                        if layout.boxes_overlap(b, b2):
                            bad.append((tpos, mpos, spot, n, n2))
    assert not bad, bad[:6]


def test_the_cards_of_one_bar_stack_as_configured():
    """1.14.3 (user's screenshot of the right bar: system values, a gap of 380 px, the music card shoved to the
    screen's edge – "ich will einfach nicht, dass das so schlimm verschoben kommt"; then caused by Discord's chat
    area, which is gone since 1.57.9): cards of one bar that don't overlap are never moved."""
    from fogscout import media, sysinfo
    game = (0, 0, W, H)
    bands = {"right": (495, 1415)}                                   # the user's upper limiter line, the margin
    stack = [("hud", (3025, 495, 390, 276)), ("today", (3025, 779, 390, 178)), ("music", (3025, 965, 390, 93))]
    assert layout.resolve(stack, [None], game, bands, 8) == {}
    # the whole chain of the user's set-up (style line, margin 1.8 %, system values 105 %, a long video title):
    # the preview – the App's placement – stacks the three cards as configured, one column, a gap apart
    o = _o(style="line", margin=0.018, hud_scale=1.05, today_pos="below", media_pos="below",
           bar_limits_on=True, bar_limits=[0.08, 0.08, 0.344, 0.0])
    rows = [[("CPU ", sysinfo.DIM), ("69°C", sysinfo.WHITE)], [("GPU ", sysinfo.DIM), ("75°C", sysinfo.WHITE)],
            [("VRAM ", sysinfo.DIM), ("5.5 / 12 GB", sysinfo.WHITE)]]
    today = [[("HEUTE ", sysinfo.DIM), ("28 RUNDEN · 4:01:13", sysinfo.WHITE)],
             [("UHR ", sysinfo.DIM), ("17:16", sysinfo.WHITE)]]
    now = media.NowPlaying("1?torrent_name=Breaking.Bad.2008.S01E01.MULTi.2160p.SDR.NF.WEB-DL", "", True, 50.0,
                           position=100.0, duration=100.0, at=50.0)
    music = (media.rows(now, 50.0, "", sysinfo.DIM, sysinfo.WHITE), None, (100, 100))
    layers, _r = preview.layers(W, H, o, "right", rows, None, None, "", {}, 0.36, music, today)
    boxes = {n: (x, y, img.width, img.height) for n, img, x, y in layers}
    gap = layout.stack_gap(o, H)
    assert boxes["today"][1] == boxes["hud"][1] + boxes["hud"][3] + gap, boxes
    assert boxes["music"][1] == boxes["today"][1] + boxes["today"][3] + gap, boxes
    # one column: the cards' centres agree (their widths differ by a few px between Windows' and Linux' fonts,
    # and the preview lets a column run past the bar's margin) – a card shoved beside the area sat 24 px off
    centres = {n: boxes[n][0] + boxes[n][2] / 2 for n in ("hud", "today", "music")}
    assert max(centres.values()) - min(centres.values()) <= 2, boxes
    assert all(boxes[n][0] + boxes[n][2] <= W - 10 for n in centres), boxes


def test_characters_a_font_lacks_come_from_a_fallback_font():
    """1.8.25 (user: "andere Sprachen werden bei ‚Als nächstes' nicht korrekt angezeigt (russisch)"): the Inter
    subset of the modern styles has no Cyrillic – those characters are drawn with a font that has them."""
    from fogscout import skin
    inter = skin.inter("Medium", 40)
    assert ow._has_glyph(inter, "a") and not ow._has_glyph(inter, "Ж")
    fb = ow.font_for(inter, "Ж")
    assert fb is not inter and ow._has_glyph(fb, "Ж")
    assert ow.font_for(inter, "a") is inter
    pic = Image.new("RGBA", (400, 80), (0, 0, 0, 0))
    ow._draw_run(pic, 0, 0, "Кино", inter, (255, 255, 255, 255))
    notdef = Image.new("RGBA", (400, 80), (0, 0, 0, 0))
    ow._draw_run(notdef, 0, 0, "￿" * 4, inter, (255, 255, 255, 255))
    assert pic.tobytes() != notdef.tobytes() and pic.getbbox() is not None
    assert ow._run_len(inter, "Кино") == sum(fb.getlength(c) for c in "Кино")


class _SizedWin:
    """A HudWindow whose natural size the test sets; ``min_w`` widens it like the real one."""

    def __init__(self, w, h):
        self.size, self.shown, self.opacity, self.editing, self.fade, self.calls = (w, h), True, 0.85, False, 1.0, []

    def set_editing(self, on):
        self.editing = bool(on)

    def render(self, *a, **kw):
        self.calls.append(kw)
        self.size = (max(self.size[0], int(kw.get("min_w") or 0)), self.size[1])
        return self.size

    def render_blend(self, old, new, t):
        self.calls.append(new)
        return self.size

    def show_at(self, x, y):
        pass

    def set_fade(self, f):
        self.fade = f

    def hide(self):
        self.shown = False

    def destroy(self):
        self.shown = False


@WHOLE_APP
def test_a_card_keeps_its_widest_width_while_its_values_change(tmp_path):
    """1.8.28: "today" and the music card are drawn again at the widest width they had for the same layout
    (layout.steady_width) – a shorter title or value never moves the card; another layout starts anew."""
    import json
    import time
    from fogscout import media
    from fogscout.app import App
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    (tmp_path / "sim").mkdir()
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app._media_ctx = (0, 0, 3440, 1440, True)
        app._forced = True
        app.settings["overlay"]["media_fade"] = False
        win = app.media_win = _SizedWin(300, 400)
        app.media.now = media.NowPlaying("Blinding Lights", "The Weeknd", True, time.time(), position=10.0,
                                         duration=176.0, at=time.time())
        big = app._media_card()                              # 1.50.3: at the layout's fixed width from the start
        assert big[0] >= 300 and big[1] == 400 and win.calls[-1]["min_w"] == big[0]
        win.size = (260, 400)                                # a shorter title
        app.media.now = media.NowPlaying("Hi", "X", True, time.time(), position=1.0, duration=90.0, at=time.time())
        assert app._media_card() == big and win.calls[-1]["min_w"] == big[0]
        app.settings["overlay"]["media_style"] = "compact"   # another layout: its own fixed width
        win.size = (250, 120)
        small = app._media_card()
        assert small[0] != big[0] and small[1] == 120 and win.calls[-1]["min_w"] == small[0]
        today = app.today_win = _SizedWin(280, 200)
        assert app._today_card() == (280, 200)
        today.size = (250, 200)
        assert app._today_card() == (280, 200) and today.calls[-1]["min_w"] == 280
    finally:
        app.quit()


class _DrawWin:
    """A HudWindow that really draws (like the Windows one) and only remembers where it was shown – the Linux
    tests had no such windows for "today", the music and the lines, so a placing error never surfaced (1.8.28)."""

    def __init__(self, label=""):
        self.shown, self.opacity, self.editing, self.fade = False, 0.85, False, 1.0
        self.size, self.edit_label, self.at, self._bodies = (0, 0), label, None, {}
        self._pic = None

    def set_editing(self, on):
        self.editing = bool(on)

    def render(self, rows, height, cover=None, style=None, progress=None, look=(), skin="classic", accent=None,
               title=None, upnext=None, upnext_pos="below", min_w=0, min_h=0):
        if not rows:
            self.size, self._pic = (0, 0), None
            return self.size
        if style is not None:
            pic = ow.music_picture(rows, height, cover, style, progress, look, skin, accent, upnext, upnext_pos,
                                   None, self._bodies, min_w, min_h)
        elif skin != "classic":
            from fogscout import skin as skins
            pic = skins.card(rows, height, skin, accent, title, min_w=min_w)
        else:
            pic = ow.pad_to(ow.render_hud(rows, height), min_w)
        if self.editing:
            pic = ow.add_border(pic, self.edit_label)
        self.size, self._pic = pic.size, pic
        return self.size

    def picture(self):
        """What is on display (the window of its own draws it, 1.57.160)."""
        return self._pic

    def render_blend(self, old, new, t):
        a = ow.music_picture(bodies=self._bodies, **old)
        b = ow.music_picture(bodies=self._bodies, **new)
        self._pic = ow.blend_cards(a, b, t, True)
        self.size = self._pic.size
        return self.size

    def set_picture(self, pic, key):
        self.size, self._pic = pic.size, pic
        return self.size

    def show_at(self, x, y):
        self.shown, self.at = True, (int(x), int(y))

    def set_fade(self, f):
        self.fade = f

    def hide(self):
        self.shown = False

    def destroy(self):
        self.shown = False


USER_OVERLAY = {"anchor": "custom", "style": "chips", "pos_x": 0.011, "pos_y": 0.613, "height": 0.37,
                "show_caption": False, "info_pos": "custom", "info_xy": [0.064, 0.3093], "media_pos": "custom",
                "media_xy": [0.9376, 0.8674], "media_cover_shape": "square", "media_style": "big",
                "media_scale": 0.97, "media_next_pos": "below", "map_backdrop": True, "bar_limits_on": True,
                "bar_limits": [0.1521, 0.2381, 0.3014, 0.0], "bar_limits_same": False, "media_backdrop": True,
                "hud_scale": 1.05, "today_pos": "custom", "today_xy": [0.936, 0.5938]}


@WHOLE_APP
def test_every_element_is_placed_with_real_windows(tmp_path):
    """1.8.28 (user's diagnosis of 1.8.27: only the system values showed, "Fehler seit Start: ['overlay']"):
    _cards_place handed _el_show the cards' boxes as four values – a TypeError on every tick that had a card to
    place, so map, lines, "today" and music never appeared. The App with the user's settings and windows that
    draw for real: one _place_overlay without an exception, every element on screen, in its bar, none on another."""
    import json
    import time
    from fogscout import media, sysinfo
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "custom",
                                                        "sysinfo_pos": [0.984, 0.383],
                                                        "overlay": USER_OVERLAY}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win = _DrawWin("HEUTE"), _DrawWin("MUSIK")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app._forced = True
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=63, cpu_temp=75, gpu_temp=77, gpu_load=89,
                                               vram_used=5.8, vram_total=12, ram_used=21.2, ram_total=32,
                                               gpu_hot=97.9, gpu_mem=78, hwinfo=True)
        app.media.now = media.NowPlaying("Blinding Lights", "The Weeknd", True, time.time(), position=70.0,
                                         duration=176.0, at=time.time())
        app.show_map("shattered-square", 1, "auto")
        app.overlay.set_server("?", None)
        for _ in range(3):
            app._place_overlay()                                     # raised the TypeError before
        boxes = {"map": app._last_place}
        for name, win in (("text", app.info_win), ("hud", app.hud), ("today", app.today_win), ("music", app.media_win)):
            assert win.shown and win.at is not None and win.size[0] > 0, name
            boxes[name] = (*win.at, *win.size)
        assert app.overlay.shown
        bar = layout.bar_width(3440, 1440)
        for name, (x, y, w, h) in boxes.items():
            assert x >= 0 and y >= 0 and x + w <= 3440 and y + h <= 1440, (name, boxes[name])
            assert x + w <= bar or x >= 3440 - bar, (name, boxes[name])             # in a black bar
        names = list(boxes)
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                assert not layout.boxes_overlap(boxes[a], boxes[b]), (a, b, boxes[a], boxes[b])
    finally:
        app.quit()


@WHOLE_APP
def test_cards_in_the_same_bar_share_one_width_and_merge_into_a_column(tmp_path):
    """1.8.29 (user's screenshot: system values, today and music in the right bar at three widths – "nicht
    untereinander … zusammenführen"): the cards in one bar are drawn at the widest one's width; the button
    "Zu einer Spalte zusammenführen" hangs today below the system values and the music below today – one
    column with flush edges; switched off, every card keeps its natural width; undo restores the own places."""
    import json
    import time
    from fogscout import media, sysinfo
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "custom",
                                                        "sysinfo_pos": [0.984, 0.383],
                                                        "overlay": dict(USER_OVERLAY, fade=False)}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win = _DrawWin("HEUTE"), _DrawWin("MUSIK")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app._forced = True
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=63, cpu_temp=75, gpu_temp=77, gpu_load=89,
                                               vram_used=5.8, vram_total=12, ram_used=21.2, ram_total=32,
                                               gpu_hot=97.9, gpu_mem=78, hwinfo=True)
        app.media.now = media.NowPlaying("Blinding Lights", "The Weeknd", True, time.time(), position=70.0,
                                         duration=176.0, at=time.time())
        app.show_map("shattered-square", 1, "auto")
        wins = {"hud": app.hud, "today": app.today_win, "music": app.media_win}

        def widths(ticks=3):
            for _ in range(ticks):
                app._place_overlay()
            return {n: w.size[0] for n, w in wins.items()}

        same = widths()
        natural = dict(app._col_nat)
        assert len(set(same.values())) == 1 and same["hud"] == max(natural.values())    # all as wide as the widest
        assert len(set(natural.values())) > 1                                            # (they differ by nature)
        app.same_width_var.set(False)
        app._same_width_changed()
        assert widths() == natural                                                       # off: natural widths
        time.sleep(0.9)                                     # > GESTURE_GAP: the button is an undo step of its own
        app._merge_column()                                                              # the button
        o = app.settings["overlay"]
        assert o["today_pos"] == "below" and o["media_pos"] == "under_today" and o["cards_same_width"]
        assert app.same_width_var.get()
        merged = widths()
        assert len(set(merged.values())) == 1
        xs = {n: w.at[0] for n, w in wins.items()}
        assert len(set(xs.values())) == 1, xs                                            # flush left edges
        ys = [wins["hud"].at[1], wins["today"].at[1], wins["music"].at[1]]
        assert ys == sorted(ys)                                                          # one column, top down
        app.undo_layout()                                                                # back to the own places
        assert o["today_pos"] == "custom" and o["media_pos"] == "custom" and not o["cards_same_width"]
    finally:
        app.quit()


@WHOLE_APP
def test_the_music_card_is_as_wide_for_every_song(tmp_path):
    """1.50.3 (user: "nicht alle Lieder sind gleich breit. Dann verbreitert sich das Fenster oder wird schmaler.
    Ich will, dass es immer eine fixe Grösse hat"): the card was as wide as its title and only held the widest
    width for SHRINK_AFTER seconds. Now every song is drawn at one width (overlay_render.music_full_width: the
    modern styles' skin.MUSIC_W like the tile cards, classic its longest title's) – in every style and layout,
    from the first song on, never wider than the black bar, and still the same after a long time."""
    import json
    import time
    from fogscout import layout, media
    from fogscout.app import App
    from fogscout.preview import sample_cover
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True}), encoding="utf-8")
    (tmp_path / "sim").mkdir()
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    songs = (("Hi", "X"), ("Blinding Lights", "The Weeknd"), ("Beneath Your Beautiful (feat. Emeli Sandé)", "Labrinth"),
             ("Symphony No. 9 in D Minor, Op. 125 \"Choral\": IV. Finale. Presto – Allegro assai",
              "Ludwig van Beethoven, Berliner Philharmoniker, Herbert von Karajan"), ("WWWWWWWWWWWW MMMMMMMMMM", "W"))
    try:
        app._media_ctx = (0, 0, 3440, 1440, True)
        app._forced = True
        o = app.settings["overlay"]
        o["media_fade"] = False
        app.media_win = _DrawWin("MUSIK")
        queue = ("ALS NÄCHSTES", (("Te Amo", "Rihanna"), ("3 Gold Rings", "Shane Moyer")))
        cases = [(sk, st, sc, None, "below", "bottom_right") for sk in ("classic", "glass", "chips", "line")
                 for st in ("big", "compact") for sc in (0.6, 1.0)]
        cases += [(sk, st, 0.6, queue, pos, spot) for sk in ("classic", "glass", "line") for st in ("big", "compact")
                  for pos in ("below", "right") for spot in ("bottom_right", "custom")]
        for skin_name, style, scale, up, pos, spot in cases:
            app._upnext = lambda now, sample=False, up=up: up
            avail = layout.max_width(layout.bar_width(3440, 1440), int(1440 * o["margin"])) \
                if spot != "custom" else 3440 / 3
            o.update(style=skin_name, media_style=style, media_scale=scale, media_next_pos=pos, media_pos=spot)
            widths = []
            for title, artist in songs:
                app.media.now = media.NowPlaying(title, artist, True, time.time(), position=10.0,
                                                 duration=200.0, at=time.time(), cover=sample_cover())
                widths.append(app._media_card()[0])
            st = app._music_steady                   # … and long after the longest title
            app._music_steady = (st[0], st[1], st[2], time.monotonic() - 600)
            app.media.now = media.NowPlaying("Hi", "X", True, time.time(), position=10.0, duration=200.0,
                                             at=time.time(), cover=None)
            widths += [app._media_card()[0], app._media_card()[0]]
            case = (skin_name, style, scale, bool(up), pos, spot, widths)
            if max(widths) > avail:                  # a title too long for the bar even at the smallest
                assert skin_name == "classic" and up and pos == "right", case   # text (classic, list beside)
                assert widths[:-2] == sorted(widths[:-2]) and len(set(widths[-3:])) == 1, case  # stays wide
            else:
                assert len(set(widths)) == 1, case
    finally:
        app.quit()


@WHOLE_APP
def test_a_song_change_never_shrinks_the_music_card_or_its_column(tmp_path):
    """1.8.30 (user: "wenn Spotify den Song wechselt, werden die Felder kurz kleiner und wieder normal – sie sollen
    ihre fixe Grösse behalten"): Windows shows the new title before Spotify's queue matches it and sometimes
    without a cover – for a moment the card had neither and shrank, the column with it. Now the card keeps its
    size (layout.steady_box) and the other cards keep the column's width; a smaller content that lasts
    (SHRINK_AFTER) is followed."""
    import json
    import time
    from fogscout import media, sysinfo
    from fogscout.app import App
    from fogscout.preview import sample_cover
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    o = dict(USER_OVERLAY, fade=False, media_fade=False, today_pos="below", media_pos="under_today")
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "custom",
                                                        "sysinfo_pos": [0.984, 0.383], "overlay": o}),
                                            encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.hud = _DrawWin("INFOS"), _DrawWin("SYSTEM")
        app.today_win, app.media_win = _DrawWin("HEUTE"), _DrawWin("MUSIK")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app.sysmon.snapshot = sysinfo.Snapshot(t=time.time(), cpu_load=63, cpu_temp=75, gpu_temp=77, gpu_load=89,
                                               vram_used=5.8, vram_total=12, ram_used=21.2, ram_total=32,
                                               hwinfo=True)
        queue = ("ALS NÄCHSTES", (("Te Amo", "Rihanna"), ("3 Gold Rings", "Shane Moyer"), ("Casino", "Ardian Bujupi")))
        shown = {"up": queue}
        app._upnext = lambda now, sample=False: shown["up"]
        app.show_map("shattered-square", 1, "auto")

        def song(title, cover):
            app.media.now = media.NowPlaying(title, "Labrinth", True, time.time(), position=10.0, duration=200.0,
                                             at=time.time(), cover=cover)
            for _ in range(3):
                app._place_overlay()
            return {n: w.size for n, w in (("hud", app.hud), ("today", app.today_win), ("music", app.media_win))}

        before = song("Beneath Your Beautiful (feat. Emeli Sandé)", sample_cover())
        shown["up"] = None                                    # the next song: queue not matched yet, no cover yet
        during = song("Te Amo", None)
        assert during == before                               # nothing smaller, nothing moved
        shown["up"] = queue[:1] + (queue[1][1:],)
        assert song("Te Amo", sample_cover()) == before       # back: the same
        shown["up"] = None                                    # the list stays away (another player) …
        song("Other", None)
        st = app._music_steady
        app._music_steady = (st[0], st[1], st[2], st[3] - 60)  # … for longer than SHRINK_AFTER
        after = song("Other", None)
        assert after["music"][1] < before["music"][1]         # then the card follows
    finally:
        app.quit()


@WHOLE_APP
def test_the_rec_dot_blinks_in_the_lines_and_shows_in_the_overlay_test(tmp_path, monkeypatch):
    """1.8.31 (user: "das Rekord-Zeichen finde ich nicht mehr"): with the lines as their own element the red dot
    sits right of the timer there, on in even seconds, off in odd ones; it shows only while OBS records – with
    recordings switched on, "Overlay testen" shows it too; the diagnosis has a line for it."""
    import json
    import time
    import numpy as np
    from fogscout import diagnose
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "sysinfo": "off", "rec_on": True,
                                                        "overlay": dict(USER_OVERLAY, fade=False)}), encoding="utf-8")

    class InfoWin(_DrawWin):
        def set_picture(self, pic, key):
            self.pic, self.size = pic, pic.size
            return self.size

    def red(pic):
        a = np.asarray(pic.convert("RGBA")).astype(int)
        return int(((a[..., 0] > 200) & (a[..., 1] < 110) & (a[..., 2] < 110) & (a[..., 3] > 200)).sum())

    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win = InfoWin("INFOS")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app.show_map("shattered-square", 1, "auto")
        app._rec_tick()
        app._place_overlay()                                         # "Overlay testen": the sample dot
        assert app.overlay._rec and "REC-Punkt=True" in diagnose.collect(app)
        app._force_until = 0
        app._forced = False
        app._rec_tick()
        assert not app.overlay._rec                                  # not recording: no dot
        monkeypatch.setattr(type(app.recorder), "recording", property(lambda self: True))
        for phase, seen in ((True, True), (False, False)):
            monkeypatch.setattr(ow, "rec_phase", lambda now=None, p=phase: p)
            app._force_until = time.time() + 30
            app._rec_tick()
            app._place_overlay()
            assert app.info_win.shown and (red(app.info_win.pic) > 50) == seen, phase
    finally:
        app.quit()


@WHOLE_APP
def test_the_diagnosis_tells_where_the_overlay_tick_spends_its_time(tmp_path):
    """1.8.31: every overlay tick is timed per step (map, system values, today, music, lines, moving aside) – the
    diagnosis shows average and maximum."""
    import json
    import time
    from fogscout import diagnose
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "overlay": dict(USER_OVERLAY)}),
                                            encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win, app.today_win, app.media_win = _DrawWin("INFOS"), _DrawWin("HEUTE"), _DrawWin("MUSIK")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app.show_map("shattered-square", 1, "auto")
        for _ in range(3):
            app._place_overlay()
        tick = app._ticktimes.ticks[-1]
        assert {"total", "map", "info", "today", "music", "resolve"} <= set(tick)
        assert abs(sum(v for k, v in tick.items() if k != "total") - tick["total"]) < 0.01
        assert "Overlay-Takt (" in diagnose.collect(app)
    finally:
        app.quit()


@WHOLE_APP
def test_the_lines_can_be_joined_to_the_map_above_it(tmp_path):
    """1.8.34 (user: "von mir aus kann man dies auch mit der Map kombinieren, oben oder unten, und gleich breit"):
    "Mit der Karte verbunden, oben" – one block, timer and chips between the header and the map (modern) or the
    lines above the map picture (classic); the same size as joined below, the map lower in the picture."""
    import json
    import time
    import numpy as np
    from fogscout import preview, skin
    from fogscout.app import App
    pic = Image.open(COAL).convert("RGBA")
    body = ow.map_body(pic, 400, title_split(pic)[2])
    for style in ("glass", "chips", "line"):
        below = skin.map_card(body, "Coal Tower", "MacMillan Estate", "02:41", "", "", "Global", None, (), 518, style)
        above = skin.map_card(body, "Coal Tower", "MacMillan Estate", "02:41", "", "", "Global", None, (), 518, style,
                              lines_top=True)
        assert above.size == below.size, style
        assert not np.array_equal(np.asarray(above), np.asarray(below)), style
        # the map's own pixels sit lower when the lines are on top: compare the row of the first map pixel
        def first_map_row(card):
            a = np.asarray(card).astype(int)
            lilac = (np.abs(a[..., :3] - np.array([140, 148, 232])).sum(axis=2) < 40) & (a[..., 3] > 200)
            return int(np.flatnonzero(lilac.any(axis=1))[0])
        assert first_map_row(above) > first_map_row(below) + 40, style
    for top in (False, True):                                    # classic: the lines above the map picture
        got = preview.overlay_picture(pic, 400, "", True, "02:41", "Global", None, "", 518, lines_top=top)
        a = np.asarray(got)[..., 3]
        filled = np.flatnonzero((a > 0).any(axis=1))
        assert got.height > 400 and len(filled)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({"welcome_seen": True, "overlay": dict(USER_OVERLAY,
                                                        info_pos="inside_top")}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win = _DrawWin("INFOS")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app.show_map("shattered-square", 1, "auto")
        app._place_overlay()
        assert app.overlay.lines_top and not app.overlay.info_apart and not app.info_win.shown
        assert "Mit der Karte verbunden, oben" in app.info_pos_var.get()
    finally:
        app.quit()


def test_measuring_one_size_and_settling_on_another_scales_the_map_once_per_size(monkeypatch):
    """1.46.4: the bottom bar / fit_room measure the map at one height and draw it at another – with one cached
    size both were scaled again on every tick (2 × compose ≈ 70 ms per 250-ms tick)."""
    calls = []
    real = ow.compose
    monkeypatch.setattr(ow, "compose", lambda *a, **k: calls.append(a[1]) or real(*a, **k))
    ov = _Overlay(_Root())
    ov.set_map(COAL, "Coal Tower")
    ov.set_server("Frankfurt", 31)
    sizes = set()
    for i in range(12):                          # three seconds of ticks, the timer changes every fourth
        ov.set_timer(f"3:{i // 4:02d}")
        sizes.add(ov.render(700, push=False))
        assert ov.render(560, push=False) == ov.render(560)
    assert sorted(calls) == [560, 700]
    assert len(sizes) == 1                        # the measured size is the real one
    fresh = _Overlay(_Root())
    fresh.set_map(COAL, "Coal Tower")
    fresh.set_server("Frankfurt", 31)
    fresh.set_timer("3:02")
    assert fresh.render(700, push=False) == sizes.pop()
    ov.set_map(COAL, "Other caption")            # another map: nothing of the old one is reused
    ov.render(560)
    assert calls[-1] == 560 and len(calls) == 4   # + the fresh overlay's one


def test_the_info_card_measured_wide_and_drawn_smaller_is_not_drawn_again_each_tick(monkeypatch):
    """1.46.4: the lines' card wider than the bar is measured at the full text size, then drawn smaller."""
    calls = []
    real = ow.info_card
    monkeypatch.setattr(ow, "info_card", lambda *a, **k: calls.append(a[5]) or real(*a, **k))
    ov = _Overlay(_Root())
    ov.set_map(COAL, "Coal Tower")
    ov.set_timer("3:27")
    for _tick in range(5):
        big = ov.info_picture(60)
        small = ov.info_picture(40)
    assert sorted(calls) == [40, 60] and small is not big
    ov.set_timer("3:28")
    ov.info_picture(60)
    assert len(calls) == 3


@WHOLE_APP
def test_the_map_alone_on_another_screen_and_everything_else_with_the_game(tmp_path, monkeypatch):
    """1.57.159 (user: "Kann ich mit Fog Scout die Map auf einem anderen Bildschirm anzeigen lassen?" – it was held
    inside the DBD window): with a screen chosen the map goes there with its lines as one block, as big as the
    screen allows and in its middle; today and music stay in the game's bars; dragging it changes no place; the
    game's own screen or a missing one leaves it in the bar."""
    import json
    import time
    from fogscout import app_place, media
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({
        "welcome_seen": True, "overlay": {"map_screen": "1", "fade": False}}), encoding="utf-8")
    screens = [(-3440, 0, 3440, 1440), (0, 0, 3440, 1440)]
    monkeypatch.setattr(app_place, "monitors", lambda: list(screens))
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win = _DrawWin("INFOS")
        app.today_win, app.media_win = _DrawWin("HEUTE"), _DrawWin("MUSIK")
        app._game_rect = lambda: (0, 0, 3440, 1440)
        app._force_until = time.time() + 30
        app._forced = True
        app.media.now = media.NowPlaying("Blinding Lights", "The Weeknd", True, time.time(), position=70.0,
                                         duration=176.0, at=time.time())
        app.show_map("shattered-square", 1, "auto")
        app.overlay.set_server("?", None)

        def tick():
            app._screens_at = 0.0
            for _ in range(3):
                app._place_overlay()
            return app._last_place

        x, y, w, h = tick()
        assert app.overlay.shown and -3440 <= x and x + w <= 0 and 0 <= y and y + h <= 1440, (x, y, w, h)
        assert abs((x + w / 2) - (-1720)) <= 1 and abs((y + h / 2) - 720) <= 1        # in the screen's middle
        assert h > 0.8 * 1440 or w > 0.8 * 3440                                         # as big as it allows
        assert not app.info_win.shown                                # the lines are part of the block over there
        assert app.worker.overlay_rect == (x, y, w, h)
        for win in (app.today_win, app.media_win):
            assert win.shown and 0 <= win.at[0] and win.at[0] + win.size[0] <= 3440   # with the game
        before = {k: app.settings["overlay"].get(k) for k in ("anchor", "pos_x", "pos_y")}
        app._overlay_dragged(-3000, 10)                              # no own place on the other screen
        assert {k: app.settings["overlay"].get(k) for k in before} == before and app._last_place == (x, y, w, h)
        bar = layout.bar_width(3440, 1440)
        for choice in ("2", "3", "game"):                            # DBD's own screen, unplugged, switched off
            app.settings["overlay"]["map_screen"] = choice
            gx, _gy, gw, _gh = tick()
            assert 0 <= gx and gx + gw <= bar, (choice, app._last_place)
        app.settings["overlay"]["map_screen"] = "2"
        screens[:] = [(0, 0, 3440, 1440), (3440, 0, 1920, 1080)]     # a smaller screen on the right
        x, y, w, h = tick()
        assert 3440 <= x and x + w <= 3440 + 1920 and 0 <= y and y + h <= 1080, (x, y, w, h)
    finally:
        app.quit()


@WHOLE_APP
def test_everything_in_a_window_of_its_own_and_back_with_the_game_when_it_is_closed(tmp_path):
    """1.57.160 (user: "evtl. noch die Option, separates Fenster anzeigen, wo dann alle Overlays reinkommen"): with
    the setting the elements are placed in a rectangle as big as the window, far off the desktop, and the window
    draws them where they lie in it; closing the window puts the setting back and the overlay with the game."""
    import json
    import time
    from fogscout import app_place, media
    from fogscout.app import App
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("maps", "models", "maps.json"):
        os.symlink(os.path.join(root, name), tmp_path / name)
    (tmp_path / "sim").mkdir()
    (tmp_path / "settings.json").write_text(json.dumps({
        "welcome_seen": True, "overlay": {"map_screen": "window", "fade": False}}), encoding="utf-8")
    app = App(str(tmp_path), simulate=str(tmp_path / "sim"))
    try:
        app.info_win = _DrawWin("INFOS")
        app.today_win, app.media_win = _DrawWin("HEUTE"), _DrawWin("MUSIK")
        real = app._game_rect()
        app._force_until = time.time() + 30
        app._forced = True
        app.media.now = media.NowPlaying("Blinding Lights", "The Weeknd", True, time.time(), position=70.0,
                                         duration=176.0, at=time.time())
        app.show_map("shattered-square", 1, "auto")
        app.overlay.set_server("?", None)
        def ticks():
            for _ in range(6):
                app._stage_sync()
                app._place_overlay()
                app._stage_feed()

        def fills(stage):
            """Everything drawn lies inside the window, and it reaches one of its edges (the rim aside)."""
            w, h = stage.device_size()
            cw, ch = stage._content
            f = stage.fit()
            assert cw * f <= w + 1 and ch * f <= h + 1, (stage._content, f, (w, h))
            assert max(cw * f / w, ch * f / h) >= stage.FILL - 0.01
            assert all(x >= 0 and y >= 0 and x + iw <= cw and y + ih <= ch
                       for x, y, iw, ih, _op in stage.shown_items()), stage.shown_items()

        ticks()
        stage = app._stage
        assert stage is not None and stage.isVisible()
        rect = app._game_rect()
        assert rect[:2] == app_place.STAGE_ORIGIN and rect != real      # placed far off every screen
        assert len(stage.shown_items()) >= 2, stage.shown_items()       # the map and its lines (cards are off)
        fills(stage)
        assert min(x for x, _y, _w, _h, _op in stage.shown_items()) == 0   # the empty room is gone
        assert min(y for _x, y, _w, _h, _op in stage.shown_items()) == 0
        stage.resize(640, 360)                                          # another window: fitted anew
        ticks()
        fills(stage)
        stage.close()                                                            # by hand
        assert app._stage is None and app.settings["overlay"]["map_screen"] == "game"
        assert app.settings.get("stage_geometry")
        app._stage_sync()
        assert app._stage is None and app._game_rect() == real
    finally:
        app.quit()
