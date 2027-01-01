"""Colours and style sheet of the Qt control window (pure, no Qt import: testable without a display).

The palette is the original one of the program (theme.DARK, user's wish 1.51: "Farben wie am Anfang"): greys
#1e1f22 / #2b2d31, gold accent #c9a227, DBD red for selections; the status colours are theme.DOT.
"""
from __future__ import annotations

import colorsys
import os
import tempfile
from functools import lru_cache

from . import i18n
from .i18n import N_
from .theme import DARK, DOT

ZOOMS = (0.9, 1.0, 1.1, 1.25, 1.5)        # setting ui_zoom: text size of the window

PALETTE = {
    True: dict(DARK, card=DARK["panel"], nav=DARK["panel"], nav_sel=DARK["bg"], btn=DARK["hover"],
               btn_hover=DARK["press"], press="#2f3136", sel_bg=DARK["press"], btn_dis="#2b2d31", fg_dis="#6a6e75", on_accent="#1a1406",
               bar=DARK["field"], head="#ffffff", accent_hover="#d8b43a", danger="#ff9a94", line="#686c75"),
    False: {"bg": "#f3f3f4", "panel": "#ffffff", "field": "#ffffff", "border": "#d6d7da", "fg": "#1b1c1e",
            "dim": "#5f636a", "accent": "#8a6a12", "select": "#7a1f1f", "hover": "#e9eaec", "press": "#dcdde0", "sel_bg": "#dcdde0",
            "card": "#ffffff", "nav": "#e9eaec", "nav_sel": "#f3f3f4", "btn": "#ffffff", "btn_hover": "#e9eaec",
            "btn_dis": "#f3f3f4", "fg_dis": "#a2a5aa", "on_accent": "#ffffff", "bar": "#e4e5e8", "head": "#000000",
            "accent_hover": "#76590f", "danger": "#b42a22", "line": "#a0a3a9"},
}  # line: the fine line under a title (FSC-0081, qt_common.TitleRow); OLED and "table" have their own
# 1.22.3 (audit prompt.md, contrast measured with contrast()): colours of state and of the editor's media, per
# mode – until then the dark values (theme.DOT, white playhead, orange marks) were used on light pages too (white
# on white 1.0:1, warnings 2.5:1). Text colours >= 4.5:1 on card/bg/field/panel and on their own 12 % pill tint.
STATE = {
    True: {"ok": "#56d364", "warn": "#e3b341", "err": "#ff7b72", "info": "#79c0ff", "idle": DOT["idle"],
           "playhead": "#ffffff", "mark": "#e8a33d", "media_bg": DARK["field"], "on_select": "#ffffff"},
    False: {"ok": "#116329", "warn": "#7d4e00", "err": "#a40e26", "info": "#0550ae", "idle": "#5f636a",
            "playhead": "#1b1c1e", "mark": "#a15c00", "media_bg": DARK["field"], "on_select": "#ffffff"},
}
STATE_KINDS = ("ok", "warn", "err", "info")
PILL_TINT = 0.12


# Colour themes (since 1.62, user's wish): the accent (and for OLED the dark greys) over the palette above. Every
# accent is checked for contrast (tests/test_qt.py): text on cards >= 4.5:1, text on accent buttons >= 4.5:1.
THEMES = {
    "gold": (N_("Gold (Standard)"), {True: {}, False: {}}),
    "red": (N_("Blutrot"), {
        True: {"accent": "#f07a74", "accent_hover": "#f4938e", "on_accent": "#14070a", "select": "#7a1f1f"},
        False: {"accent": "#a8261f", "accent_hover": "#bf3a33", "on_accent": "#ffffff", "select": "#7a1f1f"}}),
    "blue": (N_("Eisblau"), {
        True: {"accent": "#5aaee8", "accent_hover": "#7cc0ee", "on_accent": "#06121c", "select": "#1d4f80"},
        False: {"accent": "#1d5fa6", "accent_hover": "#2a70bd", "on_accent": "#ffffff", "select": "#1d4f80"}}),
    "green": (N_("Giftgrün"), {
        True: {"accent": "#52c48a", "accent_hover": "#72d4a2", "on_accent": "#04140b", "select": "#1b5e3c"},
        False: {"accent": "#1c7a48", "accent_hover": "#176a3e", "on_accent": "#ffffff", "select": "#1b5e3c"}}),
    "violet": (N_("Lila"), {
        True: {"accent": "#b48cf0", "accent_hover": "#c3a2f4", "on_accent": "#12081f", "select": "#4e2f86"},
        False: {"accent": "#6b3fb3", "accent_hover": "#7c50c4", "on_accent": "#ffffff", "select": "#4e2f86"}}),
    # 1.57.86 (user: "Gold bleibt, Kartentisch dazu"): a look of its own – dark green-grey surfaces, paper-coloured
    # text, amber accent (the draft's palette); with OLED black the surfaces stay OLED's, only text and accent change
    "table": (N_("Kartentisch"), {
        True: {"bg": "#141b1b", "panel": "#19211f", "card": "#19211f", "nav": "#19211f", "nav_sel": "#141b1b",
               "field": "#111716", "bar": "#111716", "border": "#2d3a38", "fg": "#ddd6c3", "dim": "#9aa095",
               "head": "#f4efe0", "hover": "#24302e", "btn": "#24302e", "btn_hover": "#2e3c39", "press": "#33423f",
               "sel_bg": "#2e3c39", "btn_dis": "#19211f", "accent": "#d99a3c", "accent_hover": "#e6ad55",
               "on_accent": "#141b1b", "select": "#7a4a12", "line": "#61706c"},
        False: {"bg": "#ece6d6", "panel": "#f6f1e4", "card": "#f6f1e4", "nav": "#e3dcc9", "nav_sel": "#ece6d6",
                "field": "#fbf8ef", "bar": "#dfd7c2", "border": "#cdc4ad", "fg": "#24231d", "dim": "#5c5a4e",
                "head": "#15140f", "hover": "#e3dcc9", "btn": "#f6f1e4", "btn_hover": "#e3dcc9", "press": "#d7cfb9",
                "sel_bg": "#d7cfb9", "btn_dis": "#ece6d6", "fg_dis": "#a09a88", "accent": "#7a4f0f",
                "accent_hover": "#68430c", "on_accent": "#ffffff", "select": "#7a4a12", "danger": "#9c1f18",
                "line": "#a39b86"}}),
    "custom": (N_("Eigene Farbe"), None),         # 1.63: settings accent_custom, made readable by derive_accent
}
# The palette below the theme list (1.63, user's wish): one click = this colour as own accent (theme "custom").
# Base colours; derive_accent makes each one readable in dark, light and OLED.
# 1.23 (audit, prompt.md, Phase 3 design system): the window's sizes in one place, px at 100 % – TYPE scales with
# the text zoom (ui_zoom), RADIUS and PAD_CARD do not; 1.55.7: ICON does too (icon_px – at 150 % the signs stood
# small beside the text). stylesheet(), qt_editor.editor_qss() and the cards take them
# from here; a radius of half an element's own height (round handles, swatches) stays where the element is styled.
TYPE = {"label": 11, "small": 12, "body": 13, "nav": 14, "title": 14, "big": 16, "h1": 21, "display": 22}
RADIUS = {"xs": 2, "bar": 3, "s": 4, "m": 6, "l": 8, "xl": 10}
PAD_CARD = (14, 12, 14, 12)               # a card's content: left, top, right, bottom
ICON = {"s": 14, "m": 16, "l": 20}         # 1.24: glyph sizes (qt_icons) – in text, on buttons, the brand
SWATCHES = ("#c9a227", "#e08a1e", "#e8692a", "#d93a32", "#b0203a", "#e0508f", "#c040c0", "#8a5cf0",
            "#4f5fe0", "#2f8fe0", "#1fb5c9", "#17a38a", "#3cae4f", "#8cbf26")
CUSTOM_DEFAULT = "#2f8fe0"
MIN_CONTRAST = 4.5
CARD_EDGE_BELOW = 1.15           # a card's fill this close to the page's colour: it keeps its outline (1.57.86)
# OLED black (1.62.1, user: "mit OLED mehr Farbkombis"): a switch of its own, almost black instead of the dark greys
# – with every accent; the light mode stays as it is. FSC-0138: not true black, the user chose it from pictures (the step from
# pixels that are off to bright writing was hard on the eyes)
OLED = {"bg": "#0e0f11", "panel": "#17181b", "field": "#131416", "card": "#17181b", "nav": "#17181b",
        "nav_sel": "#0e0f11", "btn": "#23252a", "btn_hover": "#2d3035", "hover": "#23252a", "press": "#3a3d43", "sel_bg": "#2d3035",
        "border": "#2f3236", "bar": "#1d1f22", "btn_dis": "#17181b", "line": "#5c6068"}
OLED_TEXT = .86
_theme, _oled, _custom, _dark, _zoom = "gold", False, CUSTOM_DEFAULT, True, 1.0


def set_theme(key: str, oled: bool = False, custom: str | None = None):
    """The colour theme the window uses from now on (settings color_theme, oled_black, accent_custom; unknown =
    gold, a broken own colour = CUSTOM_DEFAULT)."""
    global _theme, _oled, _custom
    _theme = key if key in THEMES else "gold"
    _oled = bool(oled)
    _custom = norm_hex(custom) or CUSTOM_DEFAULT


def set_dark(dark: bool, zoom: float | None = None):
    """1.22.3: the mode (and text zoom) the window shows now (MainWindow.apply_theme) – for what is coloured or
    sized without a page at hand (status pill, value colours of the facts, the overlay preview's note, the clip
    editor's own style sheet)."""
    global _dark, _zoom
    _dark = bool(dark)
    if zoom is not None:
        _zoom = float(zoom)


def current_dark() -> bool:
    return _dark


def current_zoom() -> float:
    return _zoom


def icon_px(px: int) -> int:
    """1.55.7 (audit V-4): an icon size of ICON (px at 100 %) at the window's text zoom, rounded."""
    return max(1, round(px * _zoom))


def type_px(name: str) -> int:
    """A text size of TYPE at the window's text zoom, as the style sheet rounds it – for text drawn by hand."""
    return max(8, round(TYPE[name] * _zoom))


def look_key() -> tuple:
    """1.24.5 (phase 2, measured): what colours(current_dark()) depends on – a cheap key for callers that only need
    to know whether the colours changed (qt_common.set_glyph runs on every refresh; building the palette there cost
    ~30 µs a call)."""
    return _dark, _theme, _oled, _custom


def colours(dark: bool) -> dict:
    """The palette of the current theme: PALETTE with the theme's accent over it, OLED black when dark; the state
    and media colours of STATE."""
    c = dict(PALETTE[bool(dark)])
    c.update(STATE[bool(dark)])
    if dark and _oled:
        c.update(OLED)
    if _theme == "custom":
        c.update(derive_accent(_custom, bool(dark), c["card"], c["bg"], c["nav"]))
    else:
        over = THEMES[_theme][1][bool(dark)]
        if dark and _oled:                                 # OLED black keeps its surfaces whatever the theme
            over = {k: v for k, v in over.items() if k not in OLED}
        c.update(over)
    if dark and _oled:
        # test round 2.0 (the user: "tut den augen weh mit der zeit"): the writing of the dark design on true black had 16.6:1
        c.update({k: blend(c[k], c["bg"], OLED_TEXT) for k in ("fg", "head")})
    c["handle"] = _handle(c)
    return c


HANDLE_CONTRAST = 3.0     # 1.25: grips and scroll handles are controls – >= 3:1 on page and card (WCAG 1.4.11)


def fine(c: dict) -> dict:
    """The finer steps the pages made of rows need (qt_rows), worked out from any theme's own colours: ``hair`` and ``edge``
    (lines), ``row_hover``/``row_sel`` (a row under the mouse / the open area), ``switch``/``knob`` (what is on or chosen, as
    on the page Overlay – FSC-0123: grey on and grey off could not be told apart) and the caps of keys."""
    over = lambda a: blend(c["fg"], c["bg"], a)                                       # noqa: E731
    return {"hair": over(.075), "edge": over(.15), "row_hover": over(.03), "row_sel": over(.075), "cap": over(.065), "cap_edge": over(.2),
            "switch": c["accent"], "knob": c["on_accent"]}


def _handle(c: dict) -> str:
    """1.25 (audit: scroll handles at 1.1–1.5:1, card grips 1.3:1 – invisible in light mode and OLED): the resting
    colour of a grip, a scroll handle and a slider knob's edge – the dim text colour over the page, only as strong as
    it must be to reach HANDLE_CONTRAST on both the page and a card (hover: the dim colour itself)."""
    for step in range(30, 101, 5):
        colour = blend(c["dim"], c["bg"], step / 100)
        if all(contrast(colour, bg) >= HANDLE_CONTRAST for bg in (c["bg"], c["card"])):
            return colour
    return c["dim"]


def norm_hex(text) -> str | None:
    """'#rrggbb' (lower case) or None for anything else ('#abc' is widened)."""
    t = str(text or "").strip().lower().lstrip("#")
    if len(t) == 3:
        t = "".join(ch * 2 for ch in t)
    if len(t) != 6 or any(ch not in "0123456789abcdef" for ch in t):
        return None
    return "#" + t


def luminance(colour: str) -> float:
    """Relative luminance (WCAG 2)."""
    c = hex_colour(colour).lstrip("#")
    out = []
    for i in (0, 2, 4):
        v = int(c[i:i + 2], 16) / 255
        out.append(v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4)
    return 0.2126 * out[0] + 0.7152 * out[1] + 0.0722 * out[2]


def contrast(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def _hls_hex(h, lum, s) -> str:
    r, g, b = colorsys.hls_to_rgb(h, min(1.0, max(0.0, lum)), s)
    return "#{:02x}{:02x}{:02x}".format(round(r * 255), round(g * 255), round(b * 255))


@lru_cache(maxsize=64)
def derive_accent(base: str, dark: bool, *backgrounds: str) -> dict:
    """accent / accent_hover / on_accent / select from any colour (1.63, own colour + palette): same hue, the
    lightness moved just as far as needed – accent on every background >= 4.5:1, text on the accent button (and
    its hover) >= 4.5:1, white on the selection >= 4.5:1. A colour that is readable already stays as it is."""
    c = norm_hex(base) or CUSTOM_DEFAULT
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, lum, s = colorsys.rgb_to_hls(r, g, b)
    ink = "#000000" if dark else "#ffffff"           # text on the accent button

    def ok(colour):
        return (all(contrast(colour, bg) >= MIN_CONTRAST for bg in backgrounds)
                and contrast(ink, colour) >= MIN_CONTRAST)

    step = 0.01 if dark else -0.01                   # dark: lighter; light: darker – both end at white / black
    accent = _hls_hex(h, lum, s)
    for _n in range(101):
        if ok(accent):
            break
        lum = min(1.0, max(0.0, lum + step))
        accent = _hls_hex(h, lum, s)
    hover_l = lum + 0.07 if dark else lum - 0.06     # hover away from the background: stays readable
    hover = _hls_hex(h, hover_l, s)
    if contrast(ink, hover) < MIN_CONTRAST:
        hover = accent
    sel_l = 0.30
    select = _hls_hex(h, sel_l, min(s, 0.6))
    while contrast("#ffffff", select) < MIN_CONTRAST and sel_l > 0:
        sel_l -= 0.02
        select = _hls_hex(h, sel_l, min(s, 0.6))
    return {"accent": accent, "accent_hover": hover, "on_accent": ink, "select": select}


def hex_colour(c) -> str:
    """'#rrggbb' from an (r, g, b[, a]) tuple (sysinfo / overlay colours) or a '#rrggbb' string."""
    if isinstance(c, str):
        return c
    return "#{:02x}{:02x}{:02x}".format(*c[:3])


def blend(colour: str, over: str, alpha: float) -> str:
    """'#rrggbb' of ``colour`` at ``alpha`` over ``over`` (what a tint looks like on a card)."""
    a, b = hex_colour(colour).lstrip("#"), hex_colour(over).lstrip("#")
    return "#" + "".join(f"{round(int(b[i:i + 2], 16) + (int(a[i:i + 2], 16) - int(b[i:i + 2], 16)) * alpha):02x}"
                         for i in (0, 2, 4))


def rgba(colour: str, alpha: float) -> str:
    c = hex_colour(colour).lstrip("#")
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return f"rgba({r}, {g}, {b}, {round(alpha * 255)})"


def dot_colour(style: str, dark: bool | None = None) -> str:
    """Colour of a status kind as used by status.DOT_STYLE ('ok', 'warn', 'err', 'info', 'idle') – 1.22.3: the
    one of the mode shown (STATE), readable on light pages too."""
    c = colours(_dark if dark is None else dark)
    return c[style] if style in STATE_KINDS else c["idle"]


def readable(colour, dark: bool | None = None, bg: str | None = None) -> str:
    """1.22.3: ``colour`` as text on a card of the mode shown: a status colour of theme.DOT becomes the mode's own
    (STATE); any other one keeps its hue and gets just as much lighter (dark) or darker (light) as it takes for
    >= MIN_CONTRAST – the overlay's pastel ping/temperature colours were 1.4–2.8:1 on white."""
    dark = _dark if dark is None else bool(dark)
    c = colours(dark)
    hx = hex_colour(colour).lower()
    for kind in STATE_KINDS:
        if hx == DOT[kind]:
            return c[kind]
    bg = bg or c["card"]
    if contrast(hx, bg) >= MIN_CONTRAST:
        return hx
    r, g, b = (int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, lum, s = colorsys.rgb_to_hls(r, g, b)
    step = 0.01 if dark else -0.01
    out = hx
    for _n in range(101):
        lum = min(1.0, max(0.0, lum + step))
        out = _hls_hex(h, lum, s)
        if contrast(out, bg) >= MIN_CONTRAST:
            break
    return out


_ICON_DIR = []                 # CR-007: this process's own folder for the pictures (made once, see _icon_dir)
_ICON_FILES = []


def _icon_dir() -> str:
    """CR-007 (code review): the style sheet's pictures were written to the fixed, predictable %TEMP%\\fogscout-ui –
    a folder another program could make first (or swap for a junction) for the elevated program to write into. Now
    a folder of this process alone (mkdtemp: new, random name, only the user may enter), removed at exit."""
    if not _ICON_DIR:
        import atexit
        _ICON_DIR.append(tempfile.mkdtemp(prefix="fogscout-ui-"))
        atexit.register(_icon_cleanup)
    return _ICON_DIR[0]


def _icon_cleanup():
    from . import fsops
    for d in _ICON_DIR:
        for p in _ICON_FILES:
            try:
                fsops.delete_inside(d, p)
            except OSError:
                pass
        try:
            os.rmdir(d)
        except OSError:
            pass


def _qss_url(path: str) -> str:
    """A path for ``url("…")`` in a style sheet: forward slashes, quote and backslash escaped (CR-007)."""
    return path.replace("\\", "/").replace('"', '\\"')


@lru_cache(maxsize=32)
def ui_icon(name: str, colour: str) -> str:
    """1.8.8: a small picture for the style sheet (``check`` = tick of a ticked box, ``arrow`` = the chevron of a
    choice box) in ``colour``, drawn with Pillow at 16 px and 32 px (Qt takes ``@2x`` on a high-DPI screen); the
    path with forward slashes, "" when it cannot be written (Qt then draws nothing there)."""
    try:
        from PIL import Image, ImageDraw
        base = os.path.join(_icon_dir(), f"{name}-{hex_colour(colour).lstrip('#')}")
        rgb = tuple(int(hex_colour(colour).lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
        for scale, suffix in ((1, ""), (2, "@2x")):
            size, ss = 16 * scale, 8                           # drawn 8× larger, then scaled down: smooth edges
            big = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
            d = ImageDraw.Draw(big)
            u = size * ss / 16
            if name == "check":
                d.line([(3.5 * u, 8.5 * u), (6.5 * u, 11.5 * u), (12.5 * u, 4.5 * u)], fill=rgb + (255,),
                       width=round(2.2 * u), joint="curve")
            elif name == "sort":                               # up and down: one of several (qt_rows.quiet_combo)
                for pts in ((5, 6.5, 8, 3.5, 11, 6.5), (5, 9.5, 8, 12.5, 11, 9.5)):
                    d.line([(x * u, y * u) for x, y in zip(pts[::2], pts[1::2])], fill=rgb + (255,), width=round(1.4 * u), joint="curve")
            elif name == "next":                               # a chevron pointing right: a submenu (Menu)
                d.line([(6 * u, 4 * u), (10 * u, 8 * u), (6 * u, 12 * u)], fill=rgb + (255,), width=round(1.6 * u), joint="curve")
            elif name == "dash":                               # 1.8.75: a group with some regions ticked
                d.line([(4 * u, 8 * u), (12 * u, 8 * u)], fill=rgb + (255,), width=round(2.2 * u))
            else:                                              # arrow: a chevron pointing down
                d.line([(4 * u, 6 * u), (8 * u, 10 * u), (12 * u, 6 * u)], fill=rgb + (255,), width=round(1.8 * u),
                       joint="curve")
            out = base + suffix + ".png"
            big.resize((size, size), Image.LANCZOS).save(out)
            _ICON_FILES.append(out)
        return _qss_url(base + ".png")
    except Exception:
        return ""


# FSC-0027: the window's font for a language Segoe UI has no signs for – left to itself, Windows picked one sign by sign
# (Chinese: MS UI Gothic and SimSun within a word). All of them are part of Windows; without one it picks as before.
SCRIPT_FONTS = {"zh": "Microsoft YaHei UI", "ja": "Yu Gothic UI", "ko": "Malgun Gothic"}


def script_font() -> str:
    """", 'font'" for the UI language, to follow 'Segoe UI' in a font-family; "" for Latin and Cyrillic."""
    name = SCRIPT_FONTS.get(i18n.current())
    return f", '{name}'" if name else ""


def stylesheet(dark: bool, zoom: float = 1.0) -> str:
    """The whole window's QSS. Font sizes in px scale with the setting ui_zoom (Qt adds the screen scaling)."""
    c = colours(dark)
    x = fine(c)

    def px(size):
        return f"{max(8, round(size * zoom))}px"

    # 1.57.86 (user: "weniger Kästen"): a card is a filled area – its outline is drawn only where the fill hardly
    # differs from the page (OLED black: 1.1:1), so a page is no longer a grid of lines
    card_edge = c["border"] if contrast(c["card"], c["bg"]) < CARD_EDGE_BELOW else "transparent"
    return f"""
* {{ font-family: 'Segoe UI Variable Text', 'Segoe UI'{script_font()}, 'Inter', sans-serif; font-size: {px(TYPE['body'])}; color: {c['fg']};
    placeholder-text-color: {c['dim']}; }}  /* 1.25: with `color` set, Qt drew placeholders as fg at 50 % (3.3:1) */
QMainWindow, QWidget#page, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {c['bg']}; }}
QListWidget#nav {{ background: {c['nav']}; border: none; padding: 10px 6px; outline: 0; font-size: {px(TYPE['nav'])}; }}
QListWidget#nav::item {{ padding: 8px 12px; border-radius: {RADIUS['m']}px; margin: 1px 0; color: {c['dim']};
    border-left: 3px solid transparent; }}  /* same place selected or not */
QListWidget#nav[tight="1"]::item {{ padding: 3px 12px; }}  /* FSC-0120: a low window (qt_window.NAV_TIGHT) */
QListWidget#nav[tight="2"]::item {{ padding: 1px 12px; }}
QListWidget#nav::item:selected {{ background: {c['nav_sel']}; color: {c['accent']}; border-left: 3px solid {c['accent']};
    border-top-left-radius: 0; border-bottom-left-radius: 0; }}  /* 1.25: a straight mark, not a "(" */
QListWidget#nav::item:hover:!selected {{ background: {c['hover']}; color: {c['fg']}; }}
QListWidget#tablist {{ background: transparent; border: none; outline: 0; }}  /* 1.57.78 */
QListWidget#tablist::item {{ padding: 7px 12px; border-radius: {RADIUS['m']}px; margin: 1px 0; color: {c['dim']}; }}
QListWidget#tablist::item:selected {{ background: {c['nav_sel']}; color: {c['head']}; font-weight: 600; }}
QPushButton#tablistlink {{ background: transparent; border: 1px solid transparent; color: {c['dim']};
    text-align: left; padding: 7px 12px; border-radius: {RADIUS['m']}px; }}  /* 1.57.81: a page reached from the list */
QPushButton#tablistlink:hover {{ background: {c['hover']}; color: {c['fg']}; }}
QPushButton#tablistlink:focus {{ border-color: {c['accent']}; }}
QListWidget#tablist::item:hover:!selected {{ background: {c['hover']}; color: {c['fg']}; }}
QFrame[class="card"] {{ background: {c['card']}; border: 1px solid {card_edge}; border-radius: {RADIUS['xl']}px; }}
QPushButton#regiontile {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {RADIUS['l']}px;
    padding: 0; text-align: left; }}  /* 1.57.197: a server region */
QPushButton#regiontile:hover {{ background: {c['hover']}; }}
QPushButton#regiontile[on="active"] {{ background: {rgba(c['ok'], 0.2)}; }}
QPushButton#regiontile:checked {{ border: 2px solid {c['head']}; }}
QPushButton#regiontile:focus {{ border-color: {c['accent']}; }}
QPushButton#regiontile QLabel {{ background: transparent; }}
QPushButton#regionhead {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['s']}px;
    padding: 2px 4px; color: {c['head']}; font-weight: 600; text-align: left; }}
QPushButton#regionhead:hover {{ background: {c['hover']}; text-decoration: underline; }}
QPushButton#regionhead:focus {{ border-color: {c['accent']}; }}
QFrame[class="card"] QLabel {{ background: transparent; }}
QWidget#playercard {{ background: {c['card']}; border: 1px solid {card_edge}; border-radius: {RADIUS['xl']}px; }}  /* FSC-0111 */
QWidget#playercard QLabel {{ background: transparent; }}
QScrollArea#maprecord, QScrollArea#maprecord > QWidget, QScrollArea#maprecord > QWidget > QWidget {{ background: transparent; }}
QFrame[class="card"][dragging="true"], QFrame[class="card"][found="true"] {{ border: 1px solid {c['accent']}; }}
QFrame[class="card"][link="true"]:hover {{ border: 1px solid {c['accent']}; }}
QWidget#navside {{ background: {c['nav']}; }}
QPushButton#navsetup {{ margin: 6px 10px 2px 10px; padding: 6px 8px; background: {c['accent']}; color: {c['on_accent']};
    border: none; border-radius: {RADIUS['m']}px; font-weight: 600; font-size: {px(TYPE['small'])}; }}  /* 1.57.96 */
QPushButton#navsetup:focus {{ border: 1px solid {c['fg']}; }}
QFrame#setupside {{ background: {c['card']}; border: none; border-right: 1px solid {c['border']}; border-radius: 0; }}  /* 1.57.98 */
QPushButton#setupstep {{ background: transparent; border: 1px solid transparent; border-radius: 0; }}
QPushButton#setupstep[optional="true"] {{ font-size: {px(TYPE['small'])}; }}
QPushButton#setupstep:focus {{ border: 1px solid {c['accent']}; }}
QProgressBar#setupbar {{ background: {c['field']}; border: none; border-radius: 2px; }}
QProgressBar#setupbar::chunk {{ background: {c['accent']}; border-radius: 2px; }}
QPushButton#navsearch {{ margin: 12px 10px 2px 10px; background: {c['field']}; border: 1px solid {c['border']};
    border-radius: {RADIUS['m']}px; padding: 5px 8px; text-align: left; color: {c['dim']}; }}  /* 1.38.55: a search button */
QPushButton#navsearch:hover {{ background: {c['hover']}; color: {c['fg']}; }}
QPushButton#navsearch:pressed {{ background: {c['press']}; }}
QPushButton#navsearch:focus {{ border: 1px solid {c['accent']}; }}
QPushButton#navsearchbtn {{ background: transparent; border: none; margin-top: 10px; padding: 8px; }}
QPushButton#navsearchbtn:hover {{ background: {c['hover']}; }}
QPushButton#navsearchbtn:focus {{ border: 1px solid {c['accent']}; }}
QWidget#tour {{ background: transparent; }}  /* FSC-0094: the introduction – its dark layer is painted (qt_tour) */
QFrame#tourcard {{ background: {c['card']}; border: 1px solid {x['cap_edge']}; border-radius: {RADIUS['xl']}px; }}
QScrollArea#tourscroll, QScrollArea#tourscroll > QWidget > QWidget {{ background: transparent; border: none; }}
QScrollArea#tourscroll:focus {{ border: 1px solid {c['accent']}; }}
QLabel#tourtext {{ color: {c['fg']}; font-size: {px(TYPE['title'])}; background: transparent; }}
QPushButton#tourskip {{ background: transparent; border: 1px solid transparent; color: {c['dim']}; padding: 3px 10px; }}
QPushButton#tourskip:hover {{ color: {c['fg']}; }}
QPushButton#tourskip:focus {{ border-color: {c['accent']}; }}
QFrame#tourask {{ background: {c['card']}; border: 1px solid {x['cap_edge']}; border-radius: {RADIUS['xl']}px; }}
QFrame#tourask QLabel {{ background: transparent; }}
QPushButton#navhist {{ background: transparent; border: 1px solid transparent; padding: 3px; }}  /* FSC-0012: ‹ › */
QPushButton#navhist:hover {{ background: {c['hover']}; }}
QPushButton#navhist:focus {{ border-color: {c['accent']}; }}
QWidget#navbrand {{ background: {c['nav']}; }}  /* 1.24: the program's name above the navigation */
QLabel#brandname {{ font-size: {px(TYPE['big'])}; font-weight: 700; color: {c['head']}; }}
/* 1.57.92 (draft C): the state, OBS and the server are three entries – a small heading, the words below */
QFrame#navstatus {{ background: {c['nav']}; border: none; border-top: 1px solid {c['border']}; border-radius: 0; }}
QFrame#navstatus:hover {{ background: {c['hover']}; }}  /* 1.24: what Fog Scout does now, every page */
QFrame#navstatus:focus {{ border: 1px solid {c['accent']}; }}
QFrame#navfoot {{ background: {c['nav']}; border: none; border-radius: 0; }}  /* 1.57.80 */
QFrame#navrows {{ background: {c['nav']}; border: none; border-radius: 0; }}
QLabel[class="navlab"] {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; background: transparent; }}
QPushButton#navfootbtn {{ background: transparent; border: 1px solid transparent; color: {c['dim']};
    padding: 2px 6px; font-size: {px(TYPE['small'])}; }}
QWidget#news {{ background: transparent; }}  /* FSC-0122: "Was ist neu" – its dark layer is painted (qt_news) */
QFrame#newscard {{ background: {c['panel']}; border: 1px solid {x['cap_edge']}; border-radius: {RADIUS['xl']}px; }}
QFrame#newshead {{ border: none; border-top-left-radius: {RADIUS['xl'] - 1}px; border-top-right-radius: {RADIUS['xl'] - 1}px;
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {rgba(c['accent'], 0.27)}, stop:0.6 {rgba(c['accent'], 0.055)}, stop:1 {rgba(c['accent'], 0.0)}); }}
QLabel#newskicker {{ color: {c['fg']}; font-size: {px(TYPE['body'])}; font-weight: 600; background: transparent; }}
QLabel#newstitle {{ font-weight: 600; }}
QFrame#newsfoot {{ background: transparent; border: none; border-top: 1px solid {x['hair']}; border-radius: 0; }}
QFrame#newstile {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {RADIUS['xl']}px; }}
QLabel#newssign {{ background: {rgba(c['accent'], 0.15)}; }}
QLabel#newsname {{ color: {c['head']}; font-size: {px(TYPE['title'])}; font-weight: 600; background: transparent; }}
QPushButton#newsgo {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['s']}px; padding: 4px 6px;
    color: {c['accent']}; font-size: {px(TYPE['body'])}; font-weight: 600; text-align: left; }}
QPushButton#newsgo:hover {{ background: {c['hover']}; }}
QPushButton#newsgo:focus {{ border-color: {c['accent']}; }}
QFrame#helppanel {{ background: {c['card']}; border: 1px solid {x['cap_edge']}; border-radius: {RADIUS['l']}px; }}  /* FSC-0094: "Hilfe" */
QPushButton#choicecard {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {RADIUS['l']}px; padding: 0; text-align: left; }}
QPushButton#choicecard:hover {{ background: {c['hover']}; }}
QPushButton#choicecard:focus {{ border-color: {c['head']}; }}
QPushButton#choicecard:checked {{ border-color: {c['accent']}; }}
QPushButton#helprow {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['m']}px; padding: 0; }}
QPushButton#helprow:hover {{ background: {c['hover']}; }}
QPushButton#helprow:focus {{ border-color: {c['accent']}; }}
QLabel#helpname {{ color: {c['head']}; font-size: {px(TYPE['body'])}; background: transparent; }}
QPushButton#navfoldbtn {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['m']}px; padding: 6px 3px; }}
QPushButton#navfoldbtn:hover {{ background: {c['hover']}; }}
QPushButton#navfoldbtn:focus {{ border-color: {c['accent']}; }}
QPushButton#navfootbtn:hover {{ background: {c['hover']}; color: {c['fg']}; }}
QPushButton#navfootbtn:focus {{ border-color: {c['accent']}; }}
QPushButton#navfootbtn[on="true"] {{ color: {c['accent']}; font-weight: 700; }}  /* 1.57.96: the log is open */
QLabel#navstatustext {{ color: {c['fg']}; font-size: {px(TYPE['small'])}; background: transparent; }}
QLabel[class="subtitle"] {{ color: {c['dim']}; font-size: {px(TYPE['body'])}; }}  /* 1.24: a page's purpose */
QLabel[class="dim"] {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; }}
QLabel[class="hint"] {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; }}  /* 1.17.1: qt_pages.HintLabel – line length */
/* FSC-0081 (user: "was mich stört sind diese fetten Titel"): titles in plain weight and spelling, a fine line under them
   (TitleRow); small headings grey, without a line. Numbers and states (opstate, big, kpi, tile) stay bold */
QLabel[class="h1"] {{ font-size: {px(TYPE['h1'])}; color: {c['head']}; }}
QLabel[class="map"] {{ font-family: 'Fira Sans ExtraBold', 'Segoe UI'{script_font()}; font-size: {px(TYPE['display'])}; color: {c['head']}; }}
QLabel[class="opstate"] {{ font-size: {px(TYPE['big'])}; font-weight: 600; color: {c['fg']}; }}  /* 1.57.76: a column of "Betrieb" */
QFrame[class="titlerow"] {{ background: transparent; border: none; border-bottom: 1px solid {c['line']}; border-radius: 0; }}
QLabel[class="strong"] {{ color: {c['head']}; font-weight: 600; }}
QLabel[class="h2"] {{ font-size: {px(TYPE['title'])}; color: {c['head']}; }}  /* 1.17: the accent marks state, not every title */
QLabel[class="big"] {{ font-size: {px(TYPE['big'])}; font-weight: 700; color: {c['head']}; }}
QDialog#message {{ background: {c['bg']}; }}  /* 1.8.44: App._ask/_inform */
QTabWidget::pane {{ border: none; border-top: 1px solid {c['border']}; top: -1px; }}  /* 1.25: a line under the tabs –
   the rounded frame was drawn with open corners at 100/125 % and boxed cards a second time */
QTabWidget#formtabs::pane {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {RADIUS['xl']}px; top: -1px;
    border-top-left-radius: 0; }}
QTabWidget#formtabs[list="true"]::pane {{ background: transparent; border: 1px solid transparent; }}  /* 1.57.86: the
   settings' areas beside their list – the cards stand on the page, not in a second box */
QTabWidget#formtabs[list="true"] QWidget#page {{ background: {c['bg']}; }}
QTabWidget#formtabs[found="true"]::pane {{ border: 1px solid {c['accent']}; }}
QTabWidget#formtabs QWidget#page {{ background: {c['card']}; }}
QTabWidget#formtabs > QTabBar::tab {{ font-weight: 600; padding: 8px 16px; }}
QTabWidget#formtabs > QTabBar[dense="true"]::tab {{ padding: 8px 9px; }}  /* 1.39: a row wider than its page */
QTabBar::tab {{ background: transparent; color: {c['dim']}; padding: 7px 14px; border: none; }}
QTabBar[dense="true"]::tab {{ padding: 7px 9px; }}  /* 1.8.46/1.8.48: rows with many tabs (statistics) */
QTabBar::tab:selected {{ color: {c['accent']}; border-bottom: 2px solid {c['accent']}; }}
QTabBar::tab:hover:!selected {{ color: {c['fg']}; }}
QTabWidget#segments::pane {{ border: none; top: 0; }}  /* 1.11.14: the statistics' groups as a segment switch */
QTabBar#segbar::tab {{ background: transparent; color: {c['dim']}; border: 1px solid transparent; border-radius: {RADIUS['m']}px;
    padding: 5px 14px; margin: 0 4px 6px 0; }}
QTabBar#segbar::tab:selected {{ background: {c['btn_hover']}; color: {c['head']}; border: 1px solid {c['border']};
    font-weight: 600; }}  /* 1.17: a raised segment instead of a gold slab */
QTabBar#segbar::tab:hover:!selected {{ background: {c['hover']}; color: {c['fg']}; }}
QLabel[class="kpi"] {{ font-size: {px(TYPE['display'])}; font-weight: 700; color: {c['head']}; }}
QLabel[class="sub"] {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; padding-top: 6px; }}
QLabel[class="note"] {{ color: {c['warn']}; }}
QLabel#thumb {{ background: {c['media_bg']}; border-radius: {RADIUS['l']}px; }}  /* map pictures need a dark backdrop */
QFrame[class="tile"] {{ background: {c['card']}; border: 1px solid {c['border']}; border-radius: {RADIUS['l']}px; }}
QFrame[class="tile"]:hover {{ background: {c['hover']}; }}
QFrame[class="tile"]:focus {{ background: {c['hover']}; border: 1px solid {c['accent']}; }}  /* 1.8.72: arrows walk the tiles */
QFrame[class="tile"][current="true"] {{ border: 2px solid {c['accent']}; }}
QFrame[class="tile"] QLabel {{ background: transparent; border: none; }}
QFrame[class="tile"] QLabel#tilepic {{ background: {c['media_bg']}; border-radius: {RADIUS['m']}px; }}
QLabel[class="tile"] {{ font-size: {px(TYPE['small'])}; font-weight: 600; color: {c['head']}; }}
QLabel[class="tileinfo"] {{ font-size: {px(TYPE['label'])}; color: {c['dim']}; }}
QLabel[class="tilems"] {{ font-size: {px(TYPE['big'])}; font-weight: 600; color: {c['dim']}; }}  /* 1.57.197 */
QPushButton#regiontile QLabel[on="active"], QPushButton#regiontile QLabel[on="picked"] {{ color: {c['head']}; }}
QLabel[state="ok"] {{ color: {c['ok']}; }}  /* 1.24: state words – always beside a sign, never colour alone; after every QLabel class
   rule, so a dim/hint/big label keeps its size and takes the state's colour */
QLabel[state="warn"] {{ color: {c['warn']}; }}
QLabel[state="err"] {{ color: {c['err']}; }}
QLabel[state="off"] {{ color: {c['dim']}; }}
/* the pages made of rows (qt_rows, qt_settings): lines instead of boxes, controls 26 px high */
QFrame#setside {{ background: {c['bg']}; border: none; border-right: 1px solid {x['hair']}; }}
QFrame#setside[across="true"] {{ border-right: none; border-bottom: 1px solid {x['hair']}; }}
QScrollArea#setboard {{ background: {c['bg']}; border: none; border-left: 1px solid {x['hair']}; }}
QWidget#setboardbody {{ background: {c['bg']}; }}
QListWidget#setareas {{ background: transparent; border: none; outline: 0; padding: 0; }}
QListWidget#setareas::item {{ border: none; padding: 0; margin: 0; background: transparent; }}
QLabel[class="setheading"] {{ color: {c['head']}; font-size: {px(TYPE['big'])}; font-weight: 600; }}
QLabel[class="settitle"] {{ color: {c['head']}; font-size: {px(TYPE['h1'])}; font-weight: 600; }}
QLabel[class="setsentence"] {{ color: {c['dim']}; }}
QLabel[class="setgroup"] {{ color: {c['head']}; font-size: {px(TYPE['title'])}; font-weight: 600; }}
QLabel[class="setname"], QLabel[class="setstep"], QLabel[class="setwords"], QLabel[class="setvalue"], QLabel#setstate {{ color: {c['fg']}; }}
QLabel#setdim, QLabel[class="setline"] {{ color: {c['dim']}; }}
QLabel[class="setnote"] {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; }}
QLabel[class="setnote"][state="ok"] {{ color: {c['ok']}; }}
QLabel[class="setnote"][state="warn"] {{ color: {c['warn']}; }}
QLabel[class="setnote"][state="err"] {{ color: {c['err']}; }}
QLabel[class="setcol"] {{ color: {c['dim']}; font-size: {px(TYPE['label'])}; }}
QLabel[class="setbadge"] {{ color: {c['accent']}; border: 1px solid {c['accent']}; border-radius: {RADIUS['xs']}px;
    font-size: {px(TYPE['label'])}; padding: 0 4px 1px 4px; }}
QLabel[class="setname"]:disabled, QLabel[class="setnote"]:disabled, QLabel[class="setwords"]:disabled {{ color: {c['fg_dis']}; }}
QPushButton[class="quiet"] {{ background: {x['row_sel']}; border: 1px solid {x['edge']}; border-radius: {RADIUS['s']}px;
    padding: 3px 12px; }}
QPushButton[class="quiet"]:hover {{ background: {x['edge']}; }}
QPushButton[class="quiet"]:focus {{ border-color: {c['accent']}; }}
QPushButton[class="quiet"]:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {x['hair']}; }}
QPushButton#danger[class="quiet"] {{ color: {c['danger']}; }}
QPushButton#danger[class="quiet"]:hover {{ border-color: {c['danger']}; }}
QPushButton#danger[class="quiet"]:disabled {{ color: {c['fg_dis']}; border-color: {x['hair']}; }}
QPushButton#primary[class="quiet"] {{ background: {c['accent']}; color: {c['on_accent']}; border-color: {c['accent']}; }}
QPushButton#primary[class="quiet"]:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {x['hair']}; }}
QPushButton#setchanged, QPushButton#setchanged[class="toggle"] {{ background: {x['row_sel']}; border: 1px solid {x['edge']};
    border-radius: {RADIUS['s']}px; padding: 3px 12px 3px 10px; color: {c['fg']}; }}
QPushButton#setchanged:hover {{ background: {x['edge']}; }}
QPushButton#setchanged[class="toggle"]:checked {{ background: {x['edge']}; color: {c['head']}; border-color: {c['accent']}; }}
QPushButton#setchanged:focus {{ border-color: {c['accent']}; }}
QPushButton#setchanged:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {x['hair']}; }}
QPushButton#setsign, QPushButton#fold[arrow="true"] {{ background: transparent; border: 1px solid transparent; padding: 0; min-width: 0;
    border-radius: {RADIUS['s']}px; }}
QPushButton#setsign:hover, QPushButton#fold[arrow="true"]:hover {{ background: {x['edge']}; }}
QPushButton#setsign:focus, QPushButton#fold[arrow="true"]:focus {{ border-color: {c['accent']}; }}
QPushButton#setkeys {{ background: transparent; border: none; padding: 0; min-width: 0; font-size: {px(TYPE['small'])}; }}
QWidget#setseg {{ background: {c['bg']}; border: 1px solid {x['edge']}; border-radius: {RADIUS['s']}px; }}
QPushButton[class="segpart"] {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['xs']}px; color: {c['dim']};
    padding: 1px 10px; min-width: 0; }}
QPushButton[class="segpart"]:hover {{ color: {c['fg']}; }}
QPushButton[class="segpart"]:checked, QPushButton[class="segpart"]:checked:hover {{ background: {x['switch']}; color: {x['knob']}; }}
QPushButton[class="segpart"]:focus {{ border-color: {c['accent']}; }}
QPushButton[class="segpart"]:checked:focus {{ border-color: {c['head']}; }}
QPushButton[class="segpart"]:disabled {{ color: {c['fg_dis']}; }}
QPushButton[class="segpart"]:checked:disabled {{ background: {x['cap_edge']}; color: {c['fg_dis']}; }}
QAbstractButton[class="setlook"] {{ font-size: {px(TYPE['small'])}; }}
QComboBox[class="quiet"] {{ background: {x['row_sel']}; border: 1px solid {x['edge']}; border-radius: {RADIUS['s']}px;
    padding: 3px 0 3px 10px; }}
QComboBox[class="quiet"]:hover {{ background: {x['edge']}; }}
QComboBox[class="quiet"]:focus, QComboBox[class="quiet"]:on {{ border-color: {c['accent']}; }}
QComboBox[class="quiet"]:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {x['hair']}; }}
QComboBox[class="quiet"]::drop-down {{ width: 26px; }}
QComboBox[class="quiet"]::down-arrow {{ image: url("{ui_icon('sort', c['dim'])}"); width: 14px; height: 14px; }}
QLineEdit[class="quiet"] {{ background: {c['bg']}; border: 1px solid {x['edge']}; border-radius: {RADIUS['s']}px; padding: 3px 8px; }}
QLineEdit[class="quiet"]:hover {{ border-color: {c['line']}; }}
QLineEdit[class="quiet"]:focus {{ border-color: {c['accent']}; }}
QLineEdit[class="quiet"]:disabled {{ color: {c['fg_dis']}; border-color: {x['hair']}; }}
QSlider[class="quiet"]::groove:horizontal {{ height: 2px; background: {x['cap_edge']}; }}
QSlider[class="quiet"]::sub-page:horizontal {{ background: {c['dim']}; }}
QSlider[class="quiet"]::handle:horizontal {{ background: {c['fg']}; width: 8px; margin: -6px 0; border-radius: {RADIUS['xs']}px; }}
QSlider[class="quiet"]::handle:horizontal:hover, QSlider[class="quiet"]::handle:horizontal:focus {{ background: {c['accent']}; }}
QListWidget#paletterows {{ background: transparent; border: none; outline: 0; }}  /* 1.26: the palette's rows */
QListWidget#realms {{ border: none; background: transparent; padding: 0; outline: 0; }}  /* 1.57.82: chips */
QListWidget#realms::item {{ padding: 5px 0; border-radius: {RADIUS['m']}px; border: 1px solid {c['border']}; }}
QListWidget#realms::item:selected {{ background: {c['nav_sel']}; }}
QListWidget#realms::item:hover:!selected {{ background: {c['hover']}; }}
QFrame#roundrow {{ border-radius: {RADIUS['m']}px; }}  /* 1.17.1: overview "Letzte Runden" – a row opens the round */
QFrame#roundrow:hover {{ background: {c['hover']}; }}
QPushButton#fold {{ background: transparent; border: 1px solid transparent; padding: 2px 6px 2px 0; color: {c['dim']}; }}
QPushButton#fold:hover {{ color: {c['fg']}; }}
QPushButton#fold:focus {{ border-color: {c['accent']}; }}
QPushButton#rowplay {{ background: transparent; border: 1px solid transparent; padding: 0 6px; color: {c['dim']}; }}
QPushButton#rowplay:hover {{ color: {c['accent']}; border-color: {c['border']}; }}
QPushButton#rowplay:focus {{ border-color: {c['accent']}; }}  /* 1.22.3: the ID rule hid the keyboard focus */
QLabel#pill {{ border-radius: {RADIUS['xl']}px; padding: 3px 12px; font-size: {px(TYPE['small'])}; font-weight: 600; }}
QPushButton {{ background: {c['btn']}; border: 1px solid {c['border']}; border-radius: {RADIUS['m']}px; padding: 6px 14px; }}
QPushButton:hover {{ background: {c['btn_hover']}; }}
QPushButton:pressed {{ background: {c['press']}; }}
QPushButton:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {c['border']}; }}  /* keeps its shape */
QPushButton:focus {{ border-color: {c['accent']}; }}  /* 1.8.72: the keyboard focus is visible (was: like unfocused) */
QPushButton#primary {{ background: {c['accent']}; color: {c['on_accent']}; border: 1px solid {c['accent']}; font-weight: 700; }}
QPushButton#primary:hover {{ background: {c['accent_hover']}; }}
QPushButton#primary:pressed {{ background: {c['accent']}; border-color: {c['head']}; }}
QPushButton#primary:focus {{ border-color: {c['head']}; }}
QPushButton#primary:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {c['border']};
    font-weight: 600; }}  /* 1.22.3: the ID rule outranked :disabled – a disabled primary looked active */
QPushButton#danger {{ color: {c['danger']}; }}  /* 1.12.3: deletes or resets data (uimodel.danger) */
QPushButton#danger:hover {{ border-color: {c['danger']}; }}
QPushButton#danger:disabled {{ color: {c['fg_dis']}; border-color: {c['border']}; }}
QPushButton#keychip {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {RADIUS['m']}px; padding: 2px 6px;
    color: {c['fg']}; font-size: {px(TYPE['small'])}; font-weight: 600; }}  /* FSC-0113: a hotkey as a key's cap */
QPushButton#keychip:hover {{ background: {c['btn_hover']}; }}
QPushButton#keychip:focus, QPushButton#keychip[recording="true"] {{ border-color: {c['accent']}; color: {c['accent']}; }}
QPushButton[class="keybutton"] QLabel {{ background: transparent; font-size: {px(TYPE['title'])}; }}
QPushButton#primary[class="keybutton"] QLabel {{ color: {c['on_accent']}; font-size: {px(TYPE['big'])}; font-weight: 700; }}
QPushButton#primary QPushButton#keychip {{ background: {c['on_accent']}; color: {c['accent']}; border-color: {c['on_accent']}; }}
QPushButton#primary QPushButton#keychip:focus, QPushButton#primary QPushButton#keychip[recording="true"] {{ border-color: {c['head']}; }}
QPushButton#boardsign, QPushButton#boardquiet {{ background: transparent; border: 1px solid transparent; }}
QPushButton#boardsign {{ padding: 0; }}
QListView#calclist {{ background: transparent; border: none; }}
QPushButton#boardquiet {{ padding: 5px 10px; color: {c['dim']}; }}
QPushButton#boardsign:hover, QPushButton#boardquiet:hover {{ background: {c['hover']}; color: {c['fg']}; }}
QPushButton#boardsign:focus, QPushButton#boardquiet:focus {{ border-color: {c['accent']}; }}
QComboBox#boardname {{ font-size: {px(TYPE['big'])}; }}
QLineEdit#boardedit {{ background: transparent; border: 1px solid transparent; font-size: {px(TYPE['big'])}; font-weight: 600; color: {c['head']};
    placeholder-text-color: {c['head']}; padding: 2px 0; }}
QLineEdit#boardedit:hover {{ border-color: {c['border']}; }}
QLineEdit#boardedit:focus {{ border-color: {c['accent']}; background: {c['field']}; placeholder-text-color: {c['dim']}; }}
QPushButton[class="seg"] {{ background: transparent; color: {c['dim']}; border-color: transparent; }}  /* 1.17 */
QPushButton[class="seg"]:hover {{ background: {c['hover']}; color: {c['fg']}; }}
QPushButton[class="seg"]:checked {{ background: {c['btn_hover']}; color: {c['head']}; border-color: {c['border']}; }}
QPushButton[class="seg"]:focus {{ border-color: {c['accent']}; }}  /* 1.22.3: the transparent border hid the focus */
QPushButton[class="seg"]:disabled {{ color: {c['fg_dis']}; }}
QPushButton[class="chip"] {{ background: transparent; color: {c['dim']}; border-color: {c['border']};
    padding: 3px 10px; }}  /* 1.57.187: qt_pages.ChipButton */
QPushButton[class="chip"]:hover {{ background: {c['hover']}; color: {c['fg']}; }}
QPushButton[class="chip"]:checked {{ background: {c['btn_hover']}; color: {c['head']}; border-color: {c['btn_hover']}; }}
QPushButton[class="chip"]:focus {{ border-color: {c['accent']}; }}
QPushButton[class="chip"]:disabled {{ background: transparent; color: {c['fg_dis']}; border-color: {c['border']}; }}
QPushButton[bare="true"] {{ min-width: 0; padding: 6px 8px; }}
QPushButton[bare="true"][quiet="true"] {{ background: transparent; border-color: transparent; }}
QPushButton[bare="true"][quiet="true"]:hover {{ background: {c['btn_hover']}; }}
QPushButton[class="toggle"]:checked {{ background: {c['accent']}; color: {c['on_accent']}; border-color: {c['accent']}; }}
    /* 1.46: ui.pressed – "Anordnen" while moving is on; 1.57.200: no bolder text when checked (seg too) – Qt keeps
    the width of the plain one, "Üblicher Platz" lost its first and last letter */
QPushButton[class="toggle"]:checked:hover {{ background: {c['accent_hover']}; }}
QPushButton[bare="true"]:checked, QPushButton[bare="true"][class="toggle"]:checked {{ background: {c['btn_hover']}; color: {c['head']};
    border-color: {c['accent']}; }}
QFrame#ovbar, QFrame#ovrail {{ background: transparent; border: none; }}
QFrame#ovbar QPushButton[main="true"]:!checked {{ color: {c['accent']}; border-color: {c['accent']}; }}
QFrame#ovinspector {{ background: {c['panel']}; border: 1px solid {c['border']};
    border-radius: {RADIUS['l']}px; }}  /* 1.46: the overlay editor's side panels */
QFrame#ovinspector QTabWidget#formtabs::pane {{ border: 1px solid transparent; background: transparent;
    border-radius: {RADIUS['m']}px; }}  /* 1.46: the inspector's tabs – no tab row, no card in the card */
QFrame#ovinspector QTabWidget#formtabs[found="true"]::pane {{ border-color: {c['accent']}; }}
QFrame#ovinspector QWidget#page, QFrame#ovinspector QScrollArea {{ background: {c['panel']}; }}
QFrame#ovinspector QScrollArea {{ border-radius: {RADIUS['l']}px; }}
QFrame#ovcanvas {{ background: {c['field']}; border: 1px solid {c['border']}; border-radius: {RADIUS['l']}px; }}
QFrame#ovcanvas[editing="true"] {{ border: 2px solid {c['accent']}; }}
QLabel#ovstatus {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; }}
QLabel#ovstatus[editing="true"] {{ color: {c['head']}; }}
QFrame#ovrow {{ border-radius: {RADIUS['m']}px; border: 1px solid transparent; }}
QFrame#ovrow[chip="true"] {{ background: {c['panel']}; border-color: {c['border']}; border-radius: {RADIUS['l']}px; }}
QFrame#ovrow:hover {{ background: {c['hover']}; }}
QFrame#ovrow[selected="true"] {{ background: {c['nav_sel']}; border-color: {c['accent']}; }}
QLabel#ovrowname {{ font-weight: 600; }}
QLabel#ovrowname[off="true"] {{ color: {c['fg_dis']}; font-weight: 400; }}
QLabel#ovrowinfo {{ color: {c['dim']}; font-size: {px(TYPE['small'])}; }}
QToolButton#ovicon {{ background: transparent; border: 1px solid transparent; border-radius: {RADIUS['s']}px; padding: 2px; }}
QToolButton#ovicon:hover {{ background: {c['btn_hover']}; border-color: {c['border']}; }}
QToolButton#ovicon:focus {{ border-color: {c['accent']}; }}
QPushButton#ovcell {{ padding: 0; border-radius: {RADIUS['s']}px; }}
QPushButton#ovcell:checked {{ background: {c['accent']}; border-color: {c['accent']}; }}
QProgressBar {{ background: {c['bar']}; border: none; border-radius: {RADIUS['bar']}px; max-height: 6px; min-height: 6px; }}
QProgressBar::chunk {{ background: {c['accent']}; border-radius: {RADIUS['bar']}px; }}
QProgressBar#factbar {{ max-height: 4px; min-height: 4px; border-radius: {RADIUS['xs']}px; }}
QProgressBar#factbar::chunk {{ background: {c['dim']}; border-radius: {RADIUS['xs']}px; }}  /* 1.17: ratio, not state */
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {c['handle']}; border-radius: {RADIUS['s']}px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar[idle="true"]::handle:vertical {{ background: transparent; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}  /* 1.17: like the vertical one */
QScrollBar::handle:horizontal {{ background: {c['handle']}; border-radius: {RADIUS['s']}px; min-width: 30px; }}
QScrollBar::handle:hover, QScrollBar::handle:pressed {{ background: {c['dim']}; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; }}
QTreeWidget {{ border: 1px solid {c['border']}; border-radius: {RADIUS['l']}px; padding: 4px; }}
QTreeWidget::item {{ padding: 3px 6px; }}
QHeaderView::section {{ padding: 3px 6px; }}
QTreeWidget::item:selected {{ background: {c['select']}; color: {c['on_select']}; }}
QTreeWidget::item:hover:!selected {{ background: {c['hover']}; }}  /* 1.24: the row under the mouse */
QTreeView::indicator {{ width: 16px; height: 16px; border: 1px solid {c['dim']}; border-radius: {RADIUS['s']}px;
    background: {c['field']}; }}  /* 1.8.75: the server regions' tick boxes like the page's (were Fusion's glyphs) */
QTreeView::indicator:hover {{ border-color: {c['accent']}; }}
QTreeView::indicator:checked {{ background: {c['accent']}; border-color: {c['accent']};
    image: url("{ui_icon('check', c['on_accent'])}"); }}
QTreeView::indicator:indeterminate {{ border-color: {c['accent']}; image: url("{ui_icon('dash', c['accent'])}"); }}
QLineEdit {{ border: 1px solid {c['border']}; border-radius: {RADIUS['m']}px; padding: 5px 8px; }}
QLineEdit:focus {{ border-color: {c['accent']}; }}
QComboBox {{ background: {c['btn']}; border: 1px solid {c['border']}; border-radius: {RADIUS['m']}px; padding: 5px 28px 5px 10px; }}
QComboBox:hover {{ background: {c['btn_hover']}; }}
QComboBox:focus, QComboBox:on {{ border-color: {c['accent']}; }}
QComboBox:disabled {{ background: transparent; color: {c['fg_dis']}; }}
QComboBox:editable {{ background: {c['field']}; }}
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right; width: 24px; border: none; }}
QComboBox::down-arrow {{ image: url("{ui_icon('arrow', c['dim'])}"); width: 12px; height: 12px; }}
QComboBox QAbstractItemView {{ background: {c['panel']}; border: 1px solid {c['border']}; padding: 4px; outline: 0;
    selection-background-color: {c['select']}; selection-color: {c['on_select']}; }}
QMenu {{ background: {c['panel']}; border: 1px solid {c['border']}; border-radius: {RADIUS['l']}px; padding: 5px; }}
QMenu::item {{ color: {c['fg']}; background: transparent; padding: 7px 26px 7px 13px; border-radius: {RADIUS['m']}px; min-width: 110px; }}
QMenu[signs="true"]::item {{ padding-left: 16px; }}
QMenu::item:selected {{ background: {c['btn_hover']}; color: {c['head']}; }}
QMenu::item:disabled {{ color: {c['fg_dis']}; background: transparent; }}
QMenu::separator {{ height: 1px; background: {c['border']}; margin: 5px 9px; }}
QMenu::indicator {{ width: 14px; height: 14px; left: 9px; }}
QMenu::indicator:checked {{ image: url("{ui_icon('check', c['accent'])}"); }}
QMenu::right-arrow {{ image: url("{ui_icon('next', c['dim'])}"); width: 12px; height: 12px; right: 8px; }}
QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {c['dim']}; border-radius: {RADIUS['s']}px;
    background: {c['field']}; }}
QCheckBox::indicator:hover, QCheckBox::indicator:focus {{ border-color: {c['accent']}; }}
QCheckBox::indicator:checked {{ background: {c['accent']}; border-color: {c['accent']};
    image: url("{ui_icon('check', c['on_accent'])}"); }}
QCheckBox::indicator:disabled {{ border-color: {c['fg_dis']}; background: transparent; }}
QCheckBox::indicator:checked:disabled {{ background: {c['border']}; border-color: {c['border']}; }}
WrapCheck QLabel:disabled {{ color: {c['fg_dis']}; }}  /* 1.46.8: the text of a greyed tick box looked active */
QToolTip {{ background: {c['panel']}; color: {c['fg']}; border: 1px solid {c['border']}; padding: 4px; }}
"""


def palette_roles(dark: bool) -> dict:
    """QPalette roles (name -> colour) for what Qt's Fusion style draws itself: check boxes, sliders, choice
    boxes, text fields and lists – the style sheet only covers cards, buttons and labels."""
    c = colours(dark)
    return {"Window": c["bg"], "WindowText": c["fg"], "Base": c["field"], "AlternateBase": c["panel"],
            "Text": c["fg"], "Button": c["btn"], "ButtonText": c["fg"], "Highlight": c["accent"],
            "HighlightedText": c["on_accent"], "ToolTipBase": c["panel"], "ToolTipText": c["fg"],
            "PlaceholderText": c["dim"], "Light": c["hover"], "Midlight": c["border"], "Mid": c["border"],
            "Dark": c["bg"], "Shadow": "#000000", "BrightText": "#ffffff", "Link": c["accent"]}


def bar_style(colour) -> str:
    """Style of one value bar in the colour of its value (temperature, ping)."""
    return f"QProgressBar::chunk {{ background: {hex_colour(colour)}; border-radius: {RADIUS['bar']}px; }}"


def pill_style(style: str, dark: bool | None = None) -> str:
    col = dot_colour(style, dark)
    return f"background: {rgba(col, PILL_TINT)}; color: {col};"
