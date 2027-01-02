"""The control window (Qt): navigation on the left, one page per area.

The window only shows and reports: every button calls ``post`` (→ App.events, handled in App._poll, in order
with the detection's events), and the App pushes its state from its own ticks (``show_model``, ``show_states``).
The pages draw the App's UI model (uimodel.py; app_qt.ui_state). No modal dialogs: ``exec()`` would run a second
event loop inside a click.
"""
from __future__ import annotations

import base64
import collections
import contextlib
import logging
import time

from PySide6.QtCore import QByteArray, QEvent, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QPalette, QPixmap
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QBoxLayout,
                               QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QMainWindow, QPushButton,
                               QScrollArea, QStackedWidget, QStyledItemDelegate, QStyleOptionViewItem, QTabWidget,
                               QVBoxLayout, QWidget)

from . import i18n, qt_icons, qt_theme, scope, settingspec
from .qt_settings import LIST_FROM
from .status import DOT_STYLE
from .i18n import N_, _
from .qt_app import FIRA, application          # 1.14.2: made before the heavy imports (splash)
from .qt_common import NAV_HIDDEN                            # 1.57.81: pages off the navigation
from .qt_common import (SLIDER_MAX, Menu, PageHistory, WheelGuard, guard_wheel, pixmap_from_pil, rezoom, set_glyph, _label, _tip,
                        _card, _set, _scroll_page)
from .qt_views import (FactBox, CHECKS, _check, Table, LogView, HotkeyButton, Chart, HEAT_RAMP,
                       heat_colour, ink_on, MapBars, Heatmap, SwatchView, TilesView, DashboardView)
from .qt_preview import (PREVIEW_NAMES, PreviewView)
from .qt_maps import (TILE_W, TILE_H, TILE_PIC, ALL_MAPS, RECENT, MapTile, RealmDelegate, MapsPage)
from .qt_pages import (THUMB_H, SETUP_W, GAME_LANGS, SETUP_HOTKEYS, SETUP, OverviewPage, make_control, show_control,
                       Grip, CardColumn, _card_head, _Arranged, FitTabs, FormPage, FLOW_KINDS, _grows, _fills,
                       AutoPage, DialogWindow, MessageBox, SetupPage)


# The classes and helpers moved to qt_common / qt_views / qt_preview / qt_maps / qt_pages (1.2.14, analysis point 2)
# stay reachable here (the App, the tests)
__all__ = (
    'SLIDER_MAX',
    'WheelGuard',
    'guard_wheel',
    'pixmap_from_pil',
    '_label',
    '_tip',
    '_card',
    '_set',
    '_scroll_page',
    'FIRA',
    'application',
    'FactBox',
    'CHECKS',
    '_check',
    'Table',
    'LogView',
    'HotkeyButton',
    'Chart',
    'HEAT_RAMP',
    'heat_colour',
    'ink_on',
    'MapBars',
    'Heatmap',
    'SwatchView',
    'TilesView',
    'DashboardView',
    'PREVIEW_NAMES',
    'PreviewView',
    'TILE_W',
    'TILE_H',
    'TILE_PIC',
    'ALL_MAPS',
    'RECENT',
    'MapTile',
    'RealmDelegate',
    'MapsPage',
    'THUMB_H',
    'SETUP_W',
    'GAME_LANGS',
    'SETUP_HOTKEYS',
    'SETUP',
    'OverviewPage',
    'make_control',
    'show_control',
    'Grip',
    'CardColumn',
    '_card_head',
    '_Arranged',
    'FitTabs',
    'FormPage',
    'FLOW_KINDS',
    '_grows',
    '_fills',
    'AutoPage',
    'DialogWindow',
    'SetupPage',
)

# key, label (the navigation's icons are drawn by nav_icon: same size and place for all)
NAV_KEYS = 10                     # 1.17: Ctrl+1 … Ctrl+9 and Ctrl+0 (the tenth) jump to the pages of the navigation
# FSC-0120 (Saru: "server hochnehmen", draft B): the server has its row again, and the rows stand in groups – in the match,
# after it, the program; a thin line before the first of each (NAV_GROUPS)
PAGES = (("overview", N_("Übersicht")),
         ("maps", N_("Maps")), ("overlay", N_("Overlay")), ("duel", N_("1v1")), ("timers", N_("Timer")),
         ("stats", N_("Statistik")), ("recordings", N_("Aufnahmen")), ("calc", N_("Rechner")),
         ("server", N_("Server")), ("settings", N_("Einstellungen")),
         ("log", N_("Log")))          # 1.8.78: "Erkennung" went into the settings (cards) and the log ("Erweitert")
NAV_GROUPS = ("maps", "stats", "server")
NAV_GAP, NAV_GAP_LEAST = 15, 5    # px (logical) such a row is higher: room for the line above it; less in a low window
NAV_TIGHT = (0, 10, 14)           # px a row is lower when they do not all fit (qt_theme: 8 -> 3 -> 1 px above and below its words)


NAV_ICON = 18                     # px (logical): every icon of the navigation in the same box


NAV_SIGN_X = 24 + NAV_ICON // 2    # 1.24.7: centre of the icons' column – measured: list + item padding (qt_theme)
#                                   6 + 12 and the style's own margin 6
NAV_W, NAV_COMPACT_W = 190, 62    # px (logical) at text zoom 1.0: navigation with names / only icons


def nav_icon_px() -> int:
    """1.55.7 (audit V-4): the navigation's icon box at the text zoom (NAV_ICON at 100 %)."""
    return round(NAV_ICON * qt_theme.current_zoom())


def nav_sign_x() -> int:
    """NAV_SIGN_X at the text zoom: the item padding stays, the icon grows."""
    return 24 + nav_icon_px() // 2


def nav_w() -> int:
    """1.38.11: the navigation's width at the window's text zoom – fixed at NAV_W, a zoom of 1.5 cut „Einstellungen“
    to „Einstellun…“ and the status line to „wartet auf da…“."""
    return round(NAV_W * qt_theme.current_zoom())


def nav_compact_w() -> int:
    return round(NAV_COMPACT_W * qt_theme.current_zoom())


NAV_COMPACT_BELOW = 960           # px (logical) window width from which the navigation shows only icons
MIN_W, MIN_H = 560, 480           # px (logical) the smallest window at text zoom 1.0 (MainWindow._min_size)
FRAME_H = 39                      # px (logical) Windows' title bar and borders around the window: 31 + 8 at a scale of
#                                   100 %, less above (AdjustWindowRectExForDpi) – Qt knows them only once it is shown


AUTO_PAGES = ("stats", "recordings", "calc", "duel", "timers", "server", "log")   # built from the tab's structure (app_qt.ui_layout)


FOUND_MS = 1800                   # ms a search hit's card stays lit
STYLE_IDLE_MS = 120               # ms between restyling two hidden pages after a theme/zoom change (1.3.4)


# Hand-made pages: every key names a widget of the UI model registered with App._reg; texts, values,
# enabled/shown come from it (App._qt_refresh → show_states), a click is done on it (post("act", (key, value))).
# ("card", frame key, rows) – a row is one control or ("row", [controls]); controls: ("check"|"button"|"combo"|
# "slider"|"label"|"hint", key), ("stretch",). ("panel", rows) = a card without title; ("tabs", [(frame key, tab
# label, rows)]) = one tab per frame (hidden with the frame); ("side", (panels)) = panels next to each other on a
# wide page, below each other on a narrow one (qt_pages.SideBySide).
SPECS = {
    "overlay": (
        # 1.46 (user: "Overlay-Steuerung grundlegend modernisieren … das Overlay-Fenster ist sehr klein"): the page is
        # an editor (qt_overlay.OverlayEditor) – tool bar; the list of elements | the canvas with all the room the
        # window has + a status line | the inspector of the element picked (quick places, size, opacity and its
        # settings tab – the tab row is hidden, the list picks the tab). Before: preview + tools | six tabs (1.11.14).
        ("editor",
         (("button", "ov.edit"), ("button", "ov.undo"), ("label", "ov.preset.label"), ("combo", "ov.preset"),
          ("button", "ov.preset_apply"), ("button", "ov.preset_save"),
          ("label", "ov.map_screen.label"), ("combo", "ov.map_screen"),     # FSC-0128 (user: "recht versteckt"): was in "Karte"
          ("button", "ov.test"), ("stretch",),
          ("button", "ov.focus_mode"), ("hint", "ov.preset_state")),     # FSC-0082: the hint stands below the row
         (("elements", "ov.elements"),),
         (("preview", "ov.preview"),),
         (("sub", N_("Schnellposition")), ("anchors", "ov.anchors"),
          ("sub", N_("Grösse und Deckkraft")), ("slider", "ov.sel_size"), ("slider", "ov.opacity"),
          ("hint", "ov.size_scope"), ("hint", "ov.size_cap"),
          ("tabs", (
              ("ov.look", N_("Karte"), (
                  ("row", (("label", "ov.anchor.label"), ("stretch",), ("combo", "ov.anchor"), ("button", "ov.reset"))),
                  ("slider", "ov.posx"), ("slider", "ov.posy"), ("hint", "ov.pos_hint"),
                  ("check", "ov.keep_bar"), ("check", "ov.grow"), ("check", "ov.fill_bar"),
                  ("row", (("hint", "ov.map_size"), ("stretch",), ("button", "ov.map_size_reset"))),
                  ("check", "ov.same_size"),
                  ("sub", N_("Darstellung")),
                  ("row", (("label", "ov.map_style.label"), ("combo", "ov.map_style"), ("stretch",))),
                  ("check", "ov.caption"), ("check", "ov.name"), ("check", "ov.floors"),
                  ("check", "ov.transparent"), ("check", "ov.map_backdrop"),
                  ("sub", N_("Wann zeigen")), ("check", "ov.focus"), ("check", "ov.waiting"))),
              # 1.57.49 (user: "Map und Info teilen sich die Einstellungen, sind aber getrennte Objekte"): own tab;
              # the "… anzeigen" ticks of every element are the switches in the list now
              ("ov.info_f", N_("Infos"), (
                  ("row", (("label", "ov.info_pos.label"), ("combo", "ov.info_pos"), ("stretch",))),     # 1.8.24
                  ("sub", N_("Zeilen")), ("check", "ov.timer"),
                  ("check", "ov.record"), ("check", "ov.streak"), ("check", "ov.last_round"), ("check", "ov.score"),
                  ("row", (("label", "ov.score_style.label"), ("combo", "ov.score_style"), ("stretch",))),   # 1.57.64
                  ("row", (("label", "ov.score_dir.label"), ("combo", "ov.score_dir"), ("stretch",))),      # FSC-0082
                  ("check", "ov.notes"))),
              ("ov.sys", N_("Systemwerte"), (
                  ("row", (("label", "ov.sysinfo.label"), ("combo", "ov.sysinfo"), ("stretch",))),
                  ("row", (("label", "ov.hud_view.label"), ("combo", "ov.hud_view"), ("stretch",))),      # 1.57.75
                  ("hint", "ov.sys_text"), ("hint", "ov.sys_hint"), ("check", "ov.hud_backdrop"),
                  ("sub", N_("Zeilen")),
                  ("check", "ov.hud_row_cpu"), ("check", "ov.hud_row_gpu"), ("check", "ov.hud_row_spot"),
                  ("check", "ov.hud_row_vram"), ("check", "ov.hud_row_ram"), ("check", "ov.hud_row_fps"),
                  ("sub", N_("In jeder Darstellung")), ("check", "ov.hud_row_core"), ("check", "ov.hud_row_power"))),
              ("ov.today_f", N_("Heute"), (
                  ("row", (("label", "ov.today_pos.label"), ("combo", "ov.today_pos"), ("stretch",))),
                  ("check", "ov.today_backdrop"), ("check", "ov.today_streak"))),
              ("ov.music_f", N_("Musik"), (
                  ("row", (("label", "ov.media_pos.label"), ("combo", "ov.media_pos"), ("stretch",))),
                  ("row", (("label", "ov.media_style.label"), ("combo", "ov.media_style"), ("stretch",))),
                  ("check", "ov.media_cover"),
                  ("row", (("label", "ov.media_shape.label"), ("combo", "ov.media_shape"), ("stretch",))),   # 1.8.24
                  ("check", "ov.media_progress"), ("check", "ov.media_accent"),
                  ("check", "ov.media_remaining"), ("check", "ov.media_backdrop"),
                  ("sub", N_("Verhalten")), ("check", "ov.media_fade"), ("check", "ov.media_videos"),
                  ("row", (("label", "ov.media_next.label"), ("combo", "ov.media_next"), ("stretch",))),   # 1.8
                  ("slider", "ov.media_next_n"), ("hint", "ov.media_next_hint"))),
              ("ov.inputs_f", N_("Eingaben"), (                                                    # 1.39
                  ("row", (("label", "ov.inputs_layout.label"), ("combo", "ov.inputs_layout"), ("stretch",))),
                  ("row", (("label", "ov.inputs_pos.label"), ("combo", "ov.inputs_pos"), ("stretch",))),
                  ("check", "ov.inputs_record"), ("check", "ov.inputs_backdrop"), ("hint", "ov.inputs_hint"))),
              ("ov.loadouts_f", N_("Loadouts"), (                                                  # 1.57
                  ("row", (("label", "ov.loadouts_pos.label"), ("combo", "ov.loadouts_pos"), ("stretch",))),
                  ("row", (("label", "ov.loadouts_style.label"), ("combo", "ov.loadouts_style"), ("stretch",))),   # 1.57.3
                  ("row", (("label", "ov.loadouts_look.label"), ("combo", "ov.loadouts_look"), ("stretch",))),     # 1.57.25
                  ("check", "ov.loadouts_offering"), ("check", "ov.loadouts_items"),           # 1.57.141
                  ("hint", "ov.loadouts_hint"))),
              ("ov.charts_f", N_("Diagramme"), (                                                   # 1.57.73
                  ("row", (("label", "ov.charts_pos.label"), ("combo", "ov.charts_pos"), ("stretch",))),
                  ("row", (("label", "ov.charts_look.label"), ("combo", "ov.charts_look"), ("stretch",))),   # 1.57.74
                  ("row", (("label", "ov.charts_dense.label"), ("combo", "ov.charts_dense"), ("stretch",))),
                  ("check", "ov.charts_backdrop"),
                  ("sub", N_("Welche Diagramme")),
                  ("check", "ov.chart_score"), ("check", "ov.chart_time"),
                  ("check", "ov.chart_kills"), ("check", "ov.chart_form"), ("check", "ov.chart_map"),
                  ("check", "ov.chart_wait"), ("check", "ov.chart_bp"), ("check", "ov.chart_fps"),
                  ("check", "ov.chart_gpu"), ("check", "ov.chart_cpu"), ("hint", "ov.charts_hint"))),
              ("ov.timers_f", N_("Timer"), (                                                       # 1.57.116
                  # 1.57.128: what each slot counts, sound and automation moved to the page "Timer"
                  ("row", (("label", "ov.timers_pos.label"), ("combo", "ov.timers_pos"), ("stretch",))),
                  ("row", (("label", "ov.timers_look.label"), ("combo", "ov.timers_look"), ("stretch",))),
                  ("check", "ov.timers_backdrop"), ("hint", "ov.timers_hint"))),
              ("ov.duel_f", N_("1v1"), (                                                           # 1.57.125
                  ("row", (("label", "ov.duel_pos.label"), ("combo", "ov.duel_pos"), ("stretch",))),
                  ("hint", "ov.duel_hint"))),
              ("ov.pos", N_("Allgemein"), (
                  ("check", "ov.master"),                                                          # 1.8.18
                  ("check", "ov.small_off"),                                                       # 1.8.62
                  ("row", (("label", "ov.style.label"), ("combo", "ov.style"), ("stretch",))),     # 1.3
                  ("slider", "ov.gap"),
                  ("row", (("label", "ov.bar_align.label"), ("combo", "ov.bar_align"), ("stretch",))),
                  ("sub", N_("Grenzen und Platz")),
                  ("check", "ov.limits"),                                                          # 1.8.14
                  ("check", "ov.limits_same"), ("row", (("stretch",), ("button", "ov.limits_reset"))),
                  ("hint", "ov.limits_hint"),
                  ("check", "ov.same_width"), ("row", (("stretch",), ("button", "ov.merge_column"))),   # 1.8.29
                  ("sub", N_("Verhalten")),
                  ("check", "ov.fade"), ("check", "ov.per_size"), ("hint", "ov.per_size_hint"), ("check", "ov.auto_preset"),
                  ("sub", N_("Eigene Vorlagen")),                                                  # 1.57.42
                  ("row", (("label", "ov.own_preset.label"), ("entry", "ov.own_preset"),
                           ("button", "ov.own_preset_save"), ("button", "ov.own_preset_delete"), ("stretch",))),
                  ("hint", "ov.own_preset_hint"))))))),
    ),
    "settings": settingspec.PAGE,
}


def _spec_keys(items):
    for it in items:
        kind = it[0]
        if kind == "card":
            yield it[1]
            yield from _spec_keys(it[2])
        elif kind in ("row", "panel", "side", "indent"):
            yield from _spec_keys(it[1])
        elif kind == "chips":                       # 1.57.187: (chips, keys)
            yield from it[1]
        elif kind in ("split", "editor"):           # 1.11.14: columns of items; 1.46: the overlay editor's parts
            for items in it[1:]:
                yield from _spec_keys(items)
        elif kind == "tabs":
            for frame, _label_, rows in it[1]:
                yield frame
                yield from _spec_keys(rows)
        elif kind == "grid":
            yield from _spec_keys(it[2])
        elif kind == "scope":                       # FSC-0081: there with one scope only
            yield from _spec_keys(it[2])
        elif kind == "choices":
            yield from (key for key, _what in it[1])
        elif kind in ("group", "item", "part"):     # the settings' areas (settingspec)
            yield from settingspec.keys((it,))
        elif kind in ("check", "button", "combo", "slider", "label", "hint", "value", "plain", "hotkey", "preview", "entry",
                      "swatches", "elements", "anchors"):
            yield it[1]


def page_keys(page: str | None = None) -> set:
    """Widget keys a hand-made page shows (all pages without ``page``) – also the whitelist for its clicks."""
    if page == "setup":
        return {k for _t, items in SETUP for k in _spec_keys(items)}
    pages = [page] if page else list(SPECS) + ["setup"]
    return {k for p in pages for k in (page_keys("setup") if p == "setup" else _spec_keys(SPECS.get(p, ())))}


def nav_icon(key: str, colour: str, ratio: float = 1.0, alert: bool = False) -> QPixmap:
    """One icon of the navigation, drawn as lines (not a font character: symbols from different fonts came out
    in different sizes and places). All in a NAV_ICON box, 1.6 px lines; ``alert`` = amber dot (log)."""
    from PySide6.QtCore import QPointF, QRectF
    from PySide6.QtGui import QPainter, QPen
    size, side = NAV_ICON, nav_icon_px()      # drawn in a NAV_ICON box, scaled to the zoom's size (1.55.7)
    pm = QPixmap(round(side * ratio), round(side * ratio))
    pm.setDevicePixelRatio(ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(side / size, side / size)
    col = QColor(colour)
    pen = QPen(col, 1.6)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    m, c = 2.5, size / 2                       # margin, centre
    full = QRectF(m, m, size - 2 * m, size - 2 * m)
    if key == "overview":                      # target: ring + dot
        p.drawEllipse(QPointF(c, c), 6.5, 6.5)
        p.setBrush(col)
        p.drawEllipse(QPointF(c, c), 2.4, 2.4)
    elif key == "maps":                        # four tiles
        g = (size - 2 * m - 2) / 2
        for x in (m, m + g + 2):
            for y in (m, m + g + 2):
                p.drawRoundedRect(QRectF(x, y, g, g), 1.5, 1.5)
    elif key == "overlay":                     # a screen with a picture in its left part
        p.drawRoundedRect(full, 2, 2)
        p.setBrush(col)
        p.drawRoundedRect(QRectF(m + 2.5, m + 2.5, (size - 2 * m) * 0.4, size - 2 * m - 5), 1, 1)
    elif key == "stats":                       # three columns on a base line
        base = size - m
        for i, h in enumerate((5, 11, 8)):
            x = m + 1.5 + i * 4.6
            p.drawLine(QPointF(x, base - 1.5), QPointF(x, base - 1.5 - h))
        p.drawLine(QPointF(m, base), QPointF(size - m, base))
    elif key == "calc":                        # 1.51: a calculator – frame, display, two rows of keys
        p.drawRoundedRect(QRectF(m + 1.5, m, size - 2 * m - 3, size - 2 * m), 2, 2)
        p.drawLine(QPointF(m + 4, m + 3.5), QPointF(size - m - 4, m + 3.5))
        p.setBrush(col)
        for x in (c - 2.6, c + 2.6):
            for y in (c + 1.2, c + 5.0):
                p.drawEllipse(QPointF(x, y), 0.9, 0.9)
    elif key == "timers":                      # 1.57.127: a stopwatch – dial, crown and a hand
        p.drawEllipse(QPointF(c, c + 1), 5.6, 5.6)
        p.drawLine(QPointF(c - 1.8, m), QPointF(c + 1.8, m))
        p.drawLine(QPointF(c, c + 1), QPointF(c + 2.6, c - 1.6))
    elif key == "duel":                        # 1.57.126: a scoreboard – two halves and a mark between them
        p.drawRoundedRect(QRectF(m, m + 3, size - 2 * m, size - 2 * m - 6), 2, 2)
        p.drawLine(QPointF(c, m + 3), QPointF(c, size - m - 3))
        p.setBrush(col)
        p.drawEllipse(QPointF(c - 3.6, c), 1.1, 1.1)
        p.drawEllipse(QPointF(c + 3.6, c), 1.1, 1.1)
    elif key == "server":                      # globe
        p.drawEllipse(QPointF(c, c), 6.5, 6.5)
        p.drawEllipse(QPointF(c, c), 2.8, 6.5)
        p.drawLine(QPointF(c - 6.5, c), QPointF(c + 6.5, c))
    elif key == "settings":                    # gear: ring + eight teeth
        import math
        p.drawEllipse(QPointF(c, c), 4.6, 4.6)
        p.drawEllipse(QPointF(c, c), 1.7, 1.7)
        tooth = QPen(col, 2.6)
        tooth.setCapStyle(Qt.FlatCap)
        p.setPen(tooth)
        for i in range(8):
            a = i * math.pi / 4 + math.pi / 8
            p.drawLine(QPointF(c + 5.2 * math.cos(a), c + 5.2 * math.sin(a)),
                       QPointF(c + 7.4 * math.cos(a), c + 7.4 * math.sin(a)))
    elif key == "recordings":                  # 1.5: a clapper/film frame with a REC dot
        p.drawRoundedRect(QRectF(m, m + 1.5, size - 2 * m, size - 2 * m - 3), 2.5, 2.5)
        p.drawLine(QPointF(m, m + 5.5), QPointF(size - m, m + 5.5))
        p.setBrush(col)
        p.drawEllipse(QPointF(c, c + 2.2), 2.4, 2.4)
    elif key == "search":                      # magnifier
        p.drawEllipse(QPointF(c - 1.5, c - 1.5), 5.0, 5.0)
        p.drawLine(QPointF(c + 2.2, c + 2.2), QPointF(size - m, size - m))
    elif key == "log":                         # lines of text
        for i, w in enumerate((1.0, 0.75, 0.9)):
            y = m + 2 + i * 5
            p.drawLine(QPointF(m, y), QPointF(m + (size - 2 * m) * w, y))
    if alert:
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(qt_theme.dot_colour("warn")))
        p.drawEllipse(QPointF(size - 3.5, size - 3.5), 3.5, 3.5)
    p.end()
    return pm


HOTKEY_GROUPS = settingspec.HOTKEY_GROUPS
SEARCH_KINDS = ("check", "radio", "button", "title", "label", "slider", "tab")   # what the search finds on a page
# 1.28 (audit F1): the kinds whose text may go to Claude – never "label" (status lines, paths, pings, statistics)
STATIC_KINDS = ("check", "radio", "button", "title", "slider", "tab")
from .palette import SEARCH_ALSO      # noqa: E402 – 1.26: moved to palette.py (shared with the palette)
log = logging.getLogger("fogscout")


def _haystack(*texts) -> str:
    """Folded label, its other-language name, its tooltip and SEARCH_ALSO words – with ß/ss both ways, so
    "Größe" finds "Grösse"."""
    base = " ".join(" ".join(t.split()) for t in texts if t).casefold()
    base = " ".join([base] + [v for k, v in SEARCH_ALSO.items() if k in base])
    return " | ".join(dict.fromkeys((base, base.replace("ß", "ss"), base.replace("ss", "ß"))))


def _tab_of(w):
    """[(QTabWidget, its tab page holding w)] for every tab widget above w, innermost first."""
    out, child, p = [], w, w.parentWidget()
    while p is not None:
        if isinstance(p, QStackedWidget) and isinstance(p.parentWidget(), QTabWidget):
            out.append((p.parentWidget(), child))
        child, p = p, p.parentWidget()
    return out


def _folds_of(w):
    """1.29.1: the shut "fold" bodies (qt_pages "fold") above w – the search opens them like tabs."""
    out, p = [], w
    while p is not None:
        if p.property("fold_body"):
            out.append(p)
        p = p.parentWidget()
    return out


def _open_folds(w):
    for body in _folds_of(w):
        if not body.isVisibleTo(body.parentWidget()):
            btn = body.__dict__.get("_dbdms_opener") or next(       # (FSC-0125: a card of the calculator and its button)
                (b for b in body.parentWidget().findChildren(QPushButton, "fold") if b.__dict__.get("_dbdms_fold") is body), None)
            if btn is not None:
                btn.click()
            else:
                body.show()


def _setting_row(w):
    """The row of the settings ``w`` stands in (qt_rows.SettingRow), or None."""
    while w is not None and w.property("class") != "setrow":
        w = w.parentWidget()
    return w


def _reachable(w, page) -> bool:
    """Shown on the page, or on a tab that is not open now (the search goes there); 1.29.1: also behind a shut
    fold (opened on the way)."""
    folds = _folds_of(w)
    if folds:
        return _visible_within(w, folds[0]) and _reachable(folds[-1].parentWidget(), page)
    return _visible_within(w, page)


def _visible_within(w, top) -> bool:
    """Shown inside ``top``, or on a tab inside it that is not open now. 1.57.106: also for a fold that holds tabs
    (the overlay page's "Mehr Einstellungen": the settings of every element, one tab each)."""
    if w is top:
        return True
    tabs = [(tw, body) for tw, body in _tab_of(w) if tw is not top and top.isAncestorOf(tw)]
    if not tabs:
        return w.isVisibleTo(top)
    return (w.isVisibleTo(tabs[0][1]) and all(tw.isTabVisible(tw.indexOf(body)) for tw, body in tabs)
            and tabs[-1][0].isVisibleTo(top))


def _sections(controls: dict) -> list:
    """FSC-0012: the tabs of a page as [(control key, way)], outer ones first; ``way`` = the (QTabWidget, its page)
    pairs that have to be open for it, itself last."""
    out = [(key, list(reversed(_tab_of(c[2])))) for key, c in controls.items() if c[0] == "tab"]
    return sorted(((key, way) for key, way in out if way), key=lambda s: len(s[1]))


def _there(tw, body) -> bool:
    """The tab ``body`` can be opened now: neither it nor its row of tabs was hidden."""
    i = tw.indexOf(body)
    return i >= 0 and tw.isTabVisible(i) and not (tw.testAttribute(Qt.WA_WState_ExplicitShowHide)
                                                  and tw.testAttribute(Qt.WA_WState_Hidden))


def _open_tabs(w):
    for tw, body in reversed(_tab_of(w)):
        tw.setCurrentWidget(body)
    _open_folds(w)


def _node_has(node: dict, key: str) -> bool:
    """Whether a layout node (app_qt.ui_layout) or one below it carries ``key``."""
    if node.get("key") == key:
        return True
    return any(_node_has(c, key) for c in node.get("children", ()))


class _Forms(dict):
    """page key -> FormPage/AutoPage (1.8.72): ``forms[key]`` builds the page on first access, ``get``, ``in`` and
    ``items`` only know the pages built so far."""

    def __init__(self, build):
        super().__init__()
        self._build = build

    def __missing__(self, key):
        page = self._build(key)
        if page is None:
            raise KeyError(key)
        return page


class NavStatus(QFrame):
    """1.24 (phase 2): the foot of the navigation – a dot in the state's colour and the state in words (two lines
    at most; colour never alone). A click, Enter or Space opens the overview. Narrow: only the dot."""

    def __init__(self, on_click):
        super().__init__()
        self.setObjectName("navstatus")
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.TabFocus)
        self._on_click = on_click
        h = QHBoxLayout(self)
        h.setSpacing(8)
        self.dot = QLabel()
        self.text = QLabel()
        self.text.setTextFormat(Qt.PlainText)            # 1.57.62: status words can hold an error text from outside
        self.text.setObjectName("navstatustext")         # 1.24.5: lines made by _two_lines, no wrapping
        # 1.57.92 (user picked draft C "Liste mit Beschriftung"): a small heading over the words, as for OBS and
        # the server below – three entries, every sign on the icons' column
        self.label = _label(_("Status"), "navlab")
        col = QVBoxLayout()
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(1)
        col.addWidget(self.label)
        col.addWidget(self.text)
        h.addWidget(self.dot, 0, Qt.AlignTop)
        h.addLayout(col, 1)
        self._shown = None
        self.rezoom()

    def rezoom(self):
        """The sign on the icons' column of the navigation (1.24.7), at the text zoom (1.55.7)."""
        side = qt_theme.icon_px(qt_theme.ICON["s"])
        self.layout().setContentsMargins(nav_sign_x() - side // 2, 10, 10, 4)
        self.dot.setFixedWidth(side)                     # 1.24.7: the layout squeezed it to half – off the column
        self.dot.setFixedHeight(self.label.sizeHint().height() + side)   # the sign beside the heading's lower half
        self.dot.setAlignment(Qt.AlignHCenter | Qt.AlignBottom)
        self._shown = None

    def show_state(self, colour: str, text: str, compact: bool, ratio: float = 1.0, sign: str = "record"):
        """``sign``: "warning" for a problem – the shape says it too, not only the colour (narrow: no words)."""
        if (colour, text, compact, ratio, sign) == self._shown:  # ratio: another screen draws the dot anew
            return
        self._shown = (colour, text, compact, ratio, sign)
        self.dot.setPixmap(qt_icons.pixmap(sign, colour, qt_theme.icon_px(qt_theme.ICON["s"]), ratio))
        _set(self.text, "" if compact else self._two_lines(text))
        self.text.setVisible(not compact)
        self.label.setVisible(not compact)
        side = qt_theme.icon_px(qt_theme.ICON["s"])        # folded: no heading – the sign alone, no gap above it
        self.dot.setFixedHeight(side if compact else self.label.sizeHint().height() + side)
        self.setAccessibleName(text)

    def _two_lines(self, text: str) -> str:
        """1.24.5 (review): two lines at most – a long error must not push the navigation away; the whole text is
        the tooltip. Words to the first line as long as they fit, the rest on the second, cut with "…"."""
        self.text.ensurePolished()
        fm = self.text.fontMetrics()
        m = self.layout().contentsMargins()      # margins, the sign, the gap
        width = nav_w() - m.left() - m.right() - qt_theme.icon_px(qt_theme.ICON["s"]) - self.layout().spacing()
        words, first = text.split(), ""
        for i, word in enumerate(words):
            t = f"{first} {word}" if first else word
            if first and fm.horizontalAdvance(t) > width:
                return (fm.elidedText(first, Qt.ElideRight, width) + "\n"      # 1.24.6: a long first word too
                        + fm.elidedText(" ".join(words[i:]), Qt.ElideRight, width))
            first = t
        return fm.elidedText(first, Qt.ElideRight, width)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self._on_click()
        super().mouseReleaseEvent(e)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self._on_click()
            return
        super().keyPressEvent(e)


class NavFoot(QFrame):
    """Under the state (1.57.80, draft D "Einklappbar"; 1.57.92, the user picked draft C "Liste mit Beschriftung"
    for the foot): an entry each for OBS and the server like the state above them – the dot in the level's colour
    on the icons' column, a small heading, the state in words below it – then "Log" and the arrow that folds the
    navigation to its icons or opens it again. Folded: only the dots (the words as hover text), "Hilfe" as its sign
    (FSC-0094) and the arrow below it."""
    KEYS = ("rec", "server", "youtube")           # what the entries are about, whatever their headings say

    def __init__(self, on_log, on_fold, on_row=None, on_help=None):
        super().__init__()
        self.setObjectName("navfoot")
        self._on_row = on_row                     # 1.57.96: a click on an entry leads to where it is set up
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.rows_box = QFrame()
        self.rows_box.setObjectName("navrows")
        v = QVBoxLayout(self.rows_box)
        v.setSpacing(7)
        self._lay = v
        self.rows = []
        for _i in self.KEYS:
            row = QWidget()
            h = QHBoxLayout(row)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(8)
            dot, name, words = QLabel(), _label("", "navlab"), QLabel()
            words.setTextFormat(Qt.PlainText)
            words.setObjectName("navstatustext")
            col = QVBoxLayout()
            col.setContentsMargins(0, 0, 0, 0)
            col.setSpacing(1)
            col.addWidget(name)
            col.addWidget(words)
            h.addWidget(dot, 0, Qt.AlignTop)
            h.addLayout(col, 1)
            v.addWidget(row)
            if on_row is not None:
                row.setCursor(Qt.PointingHandCursor)
                row.installEventFilter(self)
            self.rows.append((row, dot, name, words))
        outer.addWidget(self.rows_box)
        foot = QWidget()
        self._foot = QBoxLayout(QBoxLayout.LeftToRight, foot)
        self._foot.setSpacing(4)
        self.help_btn = QPushButton(_("Hilfe"))
        self.help_btn.setObjectName("navfootbtn")
        self.help_btn.setToolTip(_("Einführung, Handbuch, Einrichtung und Kontakt."))
        self.help_btn.setAccessibleName(_("Hilfe"))
        self.help_btn.setFocusPolicy(Qt.TabFocus)
        if on_help is not None:
            self.help_btn.clicked.connect(on_help)
        self.log_btn = QPushButton(_("Log"))
        self.log_btn.setObjectName("navfootbtn")
        self.log_btn.setToolTip(_("Öffnet das Log."))
        self.log_btn.setFocusPolicy(Qt.TabFocus)
        self.log_btn.clicked.connect(on_log)
        self.fold_btn = QPushButton()
        self.fold_btn.setObjectName("navfoldbtn")
        self.fold_btn.setFocusPolicy(Qt.TabFocus)
        self.fold_btn.clicked.connect(on_fold)
        self._foot.addWidget(self.help_btn)
        self._foot.addWidget(self.log_btn)
        self._foot.addStretch(1)
        self._foot.addWidget(self.fold_btn)
        outer.addWidget(foot)
        self._data, self._shown = [], None
        self.rezoom()

    def eventFilter(self, obj, e):
        if e.type() == QEvent.MouseButtonRelease and e.button() == Qt.LeftButton and self._on_row is not None:
            for i, (row, _dot, _name, _words) in enumerate(self.rows):
                if obj is row and i < len(self._data):
                    self._on_row(self.KEYS[i])
                    return True
        return super().eventFilter(obj, e)

    def rezoom(self):
        side = qt_theme.icon_px(qt_theme.ICON["s"])
        left = nav_sign_x() - side // 2            # the dots on the icons' column, like the state's
        self._lay.setContentsMargins(left, 3, 10, 6)
        self._foot.setContentsMargins(left - 6, 4, 8, 8)
        for _row, dot, name, _words in self.rows:
            dot.setFixedWidth(side)
            dot.setFixedHeight(name.sizeHint().height() + side)
            dot.setAlignment(Qt.AlignHCenter | Qt.AlignBottom)
        self._shown = None

    def show_rows(self, rows, compact: bool, folded: bool, dark: bool, ratio: float = 1.0):
        """``rows``: [(title, words, level[, more for the tooltip])]; ``compact``: only icons now; ``folded``: the user folded it."""
        key = (tuple(rows), compact, folded, dark, ratio)
        if key == self._shown:
            return
        self._shown, self._data = key, list(rows)
        side = qt_theme.icon_px(qt_theme.ICON["s"])
        self.rows_box.setVisible(bool(rows))
        for (row, dot, name, words), data in zip(self.rows, list(rows) + [None] * len(self.rows)):
            row.setVisible(data is not None)
            if data is None:
                continue
            title, text, level, *more = data
            style = level if level in ("ok", "warn", "err") else "idle"
            dot.setPixmap(qt_icons.pixmap("record", qt_theme.dot_colour(style, dark), side, ratio))
            _set(name, title)
            words.ensurePolished()
            # the heading above, the state on a line of its own: "Frankfurt · 28 ms" fits; longer, it ends in "…"
            # (the tooltip has all of it)
            m = self._lay.contentsMargins()
            room = nav_w() - m.left() - m.right() - side - row.layout().spacing()
            _set(words, words.fontMetrics().elidedText(text, Qt.ElideRight, max(20, room)))
            name.setVisible(not compact)
            words.setVisible(not compact)
            dot.setFixedHeight(side if compact else name.sizeHint().height() + side)
            row.setToolTip("\n".join([f"{title}: {text}", *filter(None, more)]))
            row.setAccessibleName(f"{title}: {text}")
        self.log_btn.setVisible(not compact)
        _set(self.help_btn, "" if compact else _("Hilfe"))
        set_glyph(self.help_btn, "help" if compact else "", tone="dim")
        self._foot.setDirection(QBoxLayout.TopToBottom if compact else QBoxLayout.LeftToRight)
        self._foot.setSpacing(4 if compact else 0)            # side by side their own padding is enough: Russian is long
        set_glyph(self.fold_btn, "nav_out" if compact else "nav_in", tone="dim")
        self.fold_btn.setToolTip(_("Navigation ausklappen") if folded else _("Navigation einklappen (nur Symbole)"))
        self.fold_btn.setAccessibleName(self.fold_btn.toolTip())


class _NavList(QListWidget):
    """The navigation. Qt's list view makes the first row current as soon as it gets the keyboard focus while no
    row is current – on the first start that threw the user out of the setup assistant about a second after it
    came up (1.8.2: the window's first focus went to the list). With no row chosen, the focus changes nothing."""

    def focusInEvent(self, e):
        if self.currentRow() < 0:
            QWidget.focusInEvent(self, e)
            self.viewport().update()
            return
        super().focusInEvent(e)

    def keyPressEvent(self, e):
        """Home and End: the first and the last row that is shown. Qt takes the last one there is, and opened the log."""
        shown = [r for r in range(self.count()) if not self.isRowHidden(r)]
        if e.key() in (Qt.Key_Home, Qt.Key_End) and not e.modifiers() & ~Qt.KeypadModifier and shown:
            self.setCurrentRow(shown[0 if e.key() == Qt.Key_Home else -1])
            return
        super().keyPressEvent(e)

    groups = ()                       # page keys with a line above their row (MainWindow._nav_hide)

    _gap = NAV_GAP

    def gap(self, key) -> int:
        """How much higher the row of ``key`` is, for the line above it (px)."""
        return self._gap if key in self.groups else 0

    def fit(self):
        """In a low window the lines move together, then the rows, then the lines go: the settings, last, stay in sight."""
        rows = [r for r in range(self.count()) if not self.isRowHidden(r)]
        if not rows:
            return
        tight = int(self.property("tight") or 0)
        high = self.sizeHintForRow(rows[0]) - self.gap(self.item(rows[0]).data(Qt.UserRole)) + NAV_TIGHT[tight]
        free, lines = self.viewport().height() - high * len(rows), max(1, len(self.groups))
        least = qt_theme.icon_px(NAV_GAP_LEAST)
        want = 0 if free >= (least * lines if self.groups else 0) else 1 if free + NAV_TIGHT[1] * len(rows) >= 0 else 2
        gap = min(qt_theme.icon_px(NAV_GAP), (free + NAV_TIGHT[want] * len(rows)) // lines)
        gap = gap if gap >= least else 0
        if (want, gap) == (tight, self._gap):
            return
        self._gap = gap
        if want != tight:
            self.setProperty("tight", str(want))
            self.style().unpolish(self)
            self.style().polish(self)
        self.scheduleDelayedItemsLayout()

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self.fit()

    def doItemsLayout(self):                      # … other rows, another text size, another order
        self.fit()
        super().doItemsLayout()

    def row_rect(self, item):
        """Where the row itself is, without the line above it."""
        return self.visualItemRect(item).adjusted(0, self.gap(item.data(Qt.UserRole)), 0, 0)


class _NavRows(QStyledItemDelegate):
    """FSC-0120: the rows of the navigation, with a thin line above the first of a group."""

    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        return QSize(size.width(), size.height() + self.parent().gap(index.data(Qt.UserRole)))

    def paint(self, painter, option, index):
        gap = self.parent().gap(index.data(Qt.UserRole))
        if gap:
            option = QStyleOptionViewItem(option)
            r = option.rect
            side = qt_theme.icon_px(12)
            painter.fillRect(r.left() + side, r.top() + gap // 2, r.width() - 2 * side, 1,
                             QColor(qt_theme.colours(qt_theme.current_dark())["border"]))
            option.rect = r.adjusted(0, gap, 0, 0)
        super().paint(painter, option, index)


# FSC-0140 (measured: the settings page open and untouched, 3.0 % of a core, 55 % of it showing the same states
# again 4×/s): states equal to the ones on display are not shown again while nobody touches the window …
STATES_SETTLE_S = 2.0                   # … this long after a click, key, wheel, mouse move, resize, post or other states
STATES_KEEP_S = 1.0                     # every tick shows them as before (a page settles over some ticks: measured on the
#                                         overlay, settings and 1v1 pages); and untouched, still once in this time
TOUCHES = frozenset((QEvent.MouseButtonPress, QEvent.MouseButtonRelease, QEvent.MouseButtonDblClick, QEvent.MouseMove,
                     QEvent.Wheel, QEvent.KeyPress, QEvent.KeyRelease, QEvent.TouchBegin, QEvent.TouchUpdate,
                     QEvent.TouchEnd, QEvent.TabletPress, QEvent.TabletMove, QEvent.TabletRelease, QEvent.DragEnter,
                     QEvent.DragMove, QEvent.Drop, QEvent.Resize, QEvent.FocusIn, QEvent.FocusOut,
                     QEvent.WindowStateChange, QEvent.InputMethod))


class MainWindow(QMainWindow):
    def __init__(self, post, icon_path: str | None = None, layouts: dict | None = None, thumb_cache: str | None = None):
        super().__init__()
        self.touched = time.monotonic()   # FSC-0140: the last time somebody did something in this window (the App:
                                          # a refresh it forces) – see STATES_SETTLE_S
        self._states_seen = {}            # page -> (its form, the states it shows, when they were shown)
        self._states_page = None

        def touching_post(*args, **kw):   # whatever a page reports was done by hand just now
            self.touched = time.monotonic()
            return post(*args, **kw)
        self._post = touching_post
        self.on_slow = lambda what, ms: None      # 1.57.112: the App's lag list (MainLoop.note)
        self.allow_close = False          # closing = quitting the program, through the App
        self.geometry_changed = False     # read and reset by the App (it saves the geometry, debounced)
        self.minimised = False
        self.setWindowTitle("Fog Scout")
        if icon_path:
            self.setWindowIcon(QIcon(icon_path))
        central = QWidget()
        lay = QHBoxLayout(central)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self.nav = _NavList()
        self.nav.setObjectName("nav")
        self.nav.setItemDelegate(_NavRows(self.nav))
        self.nav.setFixedWidth(nav_w())
        self._nav_compact = False
        self._nav_kept = False
        self._focus_nav = False           # 1.46: the overlay editor's focus view keeps the navigation narrow
        self.nav.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.stack = QStackedWidget()
        self.overview = OverviewPage(post)
        self.maps = MapsPage(post, thumb_cache)
        # 1.8.72: the hand-made and the model-built pages are made when first needed (a visit, the search, the
        # idle warm-up – app_qt._qt_warm) instead of all before the window shows (measured: 11 pages ≈ 250 ms of
        # the 400 ms App() took); ``forms[key]`` builds on access, ``forms.get``/``items`` see the built ones
        self._layouts = dict(layouts or {})
        self._card_orders, self._tab_orders, self._hidden_cols = {}, {}, {}
        self._qss = ""                    # the style sheet, set per part (_style_lazily)
        self._stale = []                  # pages still waiting for it
        self.forms = _Forms(self._build_form)
        self.nav.setIconSize(QSize(nav_icon_px(), nav_icon_px()))
        self._pages = {}                   # page key -> its widget in the stack (the nav rows can be reordered)
        for key, label in PAGES:
            item = QListWidgetItem(_(label))
            item.setData(Qt.UserRole, key)
            self.nav.addItem(item)
            page = {"overview": self.overview, "maps": self.maps}.get(key) or QWidget()   # a stand-in until built
            self._pages[key] = page
            self.stack.addWidget(page)
        self.setup = SetupPage(post)
        self.stack.addWidget(self.setup)
        self._setup_on = False
        # FSC-0012: back and forward – where the user was (page, section). Only _note_place writes it.
        self.history = PageHistory((PAGES[0][0], ()))
        self._parts = {}                  # page key -> _sections of its page, once built
        self._hist_hold = 0               # inside one move (_one_move): its steps are no places of their own
        self._came = 0                    # page changes so far …
        self._came_new = False            # … the last one was in this very pass of the event loop
        self._unread = False              # the page on display has not shown the App's state since it was opened
        self._led = False                 # a tab was opened here in the window (not by the App's state) …
        self._goal = None                 # … and the App's state has not followed to this place yet
        self.minimal = False              # FSC-0081: set_scope
        self.gone, self._gone_rows = frozenset(), settingspec.gone(False)
        self._nav_hide()
        self.nav.setCurrentRow(0)
        self.nav.currentRowChanged.connect(self._page_changed)
        # 1.7.6 (user: "move the windows on the left as I like"): the rows can be dragged into another order
        self.nav.setDragDropMode(QAbstractItemView.InternalMove)
        self.nav.setDefaultDropAction(Qt.MoveAction)
        self.nav.model().rowsMoved.connect(lambda *_a: (self._nav_hide(), self._nav_texts(),
                                                        self._post("nav_order", self.nav_keys())))
        # search over the settings of all pages (1.60): a field above the navigation, Ctrl+F
        side = QWidget()
        side.setObjectName("navside")
        self._side = side
        sl = QVBoxLayout(side)
        sl.setContentsMargins(0, 0, 0, 0)
        sl.setSpacing(0)
        # 1.38.55 (user: "die Maus bleibt gleich, und beim Klick macht es die grosse Suche auf – sauberer?"): a button
        # that looks like a search field – magnifier, "Suchen …", the shortcut on the right, a hand and a hover state;
        # it opens the palette (1.26) like any button. Before: a read-only QLineEdit opened by an event filter
        self.search = QPushButton(_("Suchen …"))
        self.search.setObjectName("navsearch")
        self.search.setCursor(Qt.PointingHandCursor)
        self.search.setToolTip(_("Suchen (Strg+F)"))
        self.search.setFocusPolicy(Qt.TabFocus)    # not the window's first focus; Tab, a click or Ctrl+F
        self.search.clicked.connect(self.focus_search)
        self.setup_btn = QPushButton(_("Einrichtung fortsetzen"))      # 1.57.96: back to the assistant put aside
        self.setup_btn.setObjectName("navsetup")
        self.setup_btn.setCursor(Qt.PointingHandCursor)
        self.setup_btn.setToolTip(_("Zurück zum Einrichtungs-Assistenten, an die Stelle, an der du ihn verlassen hast."))
        self.setup_btn.setFocusPolicy(Qt.TabFocus)
        self.setup_btn.clicked.connect(lambda: self.show_setup(True, resume=True))
        self.setup_btn.hide()
        self._setup_open = False
        set_glyph(self.search, "search", tone="dim")
        keys = QHBoxLayout(self.search)
        keys.setContentsMargins(0, 12, 20, 2)               # inside the box: the sheet margin 12/10/2 + padding
        keys.addStretch(1)
        self.search_keys = _label(_("Strg+F"), "dim")
        self.search_keys.setAttribute(Qt.WA_TransparentForMouseEvents)
        keys.addWidget(self.search_keys)
        self.search_btn = QPushButton()
        self.search_btn.setObjectName("navsearchbtn")
        self.search_btn.setToolTip(_("Suchen (Strg+F)"))
        self.search_btn.clicked.connect(self.focus_search)
        self.search_btn.hide()
        self._side_lay = sl
        self.hist = QWidget()                     # FSC-0012: ‹ and › beside the name, narrow: below the compass
        hl = QHBoxLayout(self.hist)
        hl.setContentsMargins(0, 0, 0, 0)
        hl.setSpacing(0)
        self.back_btn, self.forward_btn = QPushButton(), QPushButton()
        for b, step, sign, name, tip in ((self.back_btn, -1, "chevron_left", _("Zurück"), "Seite zurück"),
                                         (self.forward_btn, 1, "chevron_right", _("Vorwärts"), "Seite vor")):
            b.setObjectName("navhist")
            b.setToolTip(_tip(tip))
            b.setAccessibleName(name)
            b.setFocusPolicy(Qt.TabFocus)
            b.setEnabled(False)
            set_glyph(b, sign)
            b.clicked.connect(lambda _c=False, step=step: self.go(step))
            hl.addWidget(b)
        sl.addWidget(self._brand_row())           # 1.24 (phase 2): the program's name on top …
        sl.addWidget(self.search)
        sl.addWidget(self.search_btn)
        sl.addWidget(self.setup_btn)
        sl.addWidget(self.nav, 1)
        self.status_btn = NavStatus(lambda: self.show_page("overview"))   # … what it does now at the foot
        self.status_btn.setFixedWidth(nav_w())
        self._status = None                       # (kind, text) shown – status.user_state
        sl.addWidget(self.status_btn)
        self._nav_user = False                    # 1.57.80: folded by the user (setting nav_collapsed)
        self._status_rows = []
        self.nav_foot = NavFoot(lambda: self.show_page("log"), self._fold_clicked, self._foot_row_clicked, self._help_clicked)
        self.nav_foot.setFixedWidth(nav_w())
        sl.addWidget(self.nav_foot)
        self._found = {}                  # search entry text -> (page key, widget, folded)
        self._found_hay = {}              # 1.26: … -> what it is matched against (both languages, SEARCH_ALSO)
        self._found_static = {}           # 1.28: … -> a fixed program text of an allowed kind (may go to Claude)
        from PySide6.QtGui import QKeySequence, QShortcut
        QShortcut(QKeySequence.Find, self, activated=self.focus_search)
        # 1.65: undo of place/size on the overlay page (a text field keeps its own Ctrl+Z)
        QShortcut(QKeySequence.Undo, self, activated=lambda: self.current_key() == "overlay" and not self._covered()
                  and self._post("undo"))
        for n in range(1, NAV_KEYS + 1):        # 1.17: Ctrl+1 … Ctrl+9, Ctrl+0 = the n-th page of the navigation (its order)
            QShortcut(QKeySequence(f"Ctrl+{n % 10}"), self, activated=lambda n=n: self.nav_jump(n - 1))
        # FSC-0012: keys of this window only (no global hotkey). A field that knows the combination itself keeps it:
        # Qt asks the focused widget first (ShortcutOverride). Not QKeySequence.Back: that is Backspace, too
        for keys, step in (("Alt+Left", -1), ("Alt+Right", 1)):
            QShortcut(QKeySequence(keys), self, activated=lambda step=step: self._go_by_hand(step)).setAutoRepeat(False)
        self._mouse_of = None                     # the QWindow whose side mouse buttons are read (showEvent)
        lay.addWidget(side)
        right = QVBoxLayout()
        right.setContentsMargins(0, 0, 0, 0)
        right.setSpacing(0)
        # OK/Cancel or a note (App._ask/_inform): 1.8.44 a small window to answer, not a bar at the top
        self.message = MessageBox(self, post)
        self._question = None
        right.addWidget(self.stack, 1)
        lay.addLayout(right, 1)
        self.setCentralWidget(central)
        # 1.26: the command palette over the whole content (Ctrl+F, the navigation's field)
        from .qt_palette import CommandPalette
        self.palette = CommandPalette(central, post)
        from .qt_tour import ChapterCard, TourLayer
        self.chapter_card = ChapterCard(self, central, post)     # below the introduction, over the page
        self.tour = TourLayer(self, central, post)        # FSC-0094: the introduction, over the same content
        from .qt_news import NewsLayer
        self.news = NewsLayer(self, central, post)        # FSC-0122: "Was ist neu"
        self.match_guide = None                           # FSC-0124: qt_matchguide.MatchGuideLayer while it is open
        self.uploads = None                               # qt_uploads.UploadsLayer while it is open
        self._palette_entries, self._palette_recent, self._palette_claude = [], [], False
        self.resize(1100, 760)
        self._min_size()
        self._log_alert = False
        self._dark = True
        self._brand_paint()                       # 1.24: drawn again by apply_theme
        self._nav_icons()
        self.dialogs = {}                 # dialog path (UI model) -> DialogWindow
        self._qss = ""                    # the style sheet, set per part (_style_lazily)
        self._stale = []                  # pages still waiting for it
        self._style_timer = QTimer(self)  # owned by the window: it dies with it (a test deletes windows)
        self._style_timer.setSingleShot(True)
        self._style_timer.setInterval(STYLE_IDLE_MS)
        self._style_timer.timeout.connect(self._style_next)

    # ------------------------------------------------------------- pages built when first needed (1.8.72)
    def _form_kind(self, key):
        if key in SPECS:
            return "form"
        if key in AUTO_PAGES and self._layouts.get(key):
            return "auto"
        return None

    def _build_form(self, key):
        """The FormPage/AutoPage ``key`` – built now, put into the stack in place of its stand-in, with the
        user's card/tab order, hidden columns and the style sheet; None for a key that is no such page."""
        if dict.__contains__(self.forms, key):
            return dict.__getitem__(self.forms, key)
        kind = self._form_kind(key)
        if kind is None:
            return None
        label = _(dict(PAGES)[key])
        page = FormPage(self._post, label, SPECS[key], key) if kind == "form" \
            else AutoPage(self._post, label, self._layouts[key], key)
        dict.__setitem__(self.forms, key, page)
        for apply, orders in ((page.apply_order, self._card_orders), (page.apply_tab_order, self._tab_orders)):
            try:                                      # 1.57.174: a damaged order in the settings – the page as built
                apply(orders.get(key, {}))            # (it stayed blank for good)
            except Exception:
                log.warning("Reihenfolge der Seite %s nicht lesbar", key, exc_info=True)
        if self._hidden_cols:
            from .qt_views import Table
            for t in page.findChildren(Table):
                t.set_hidden_map(self._hidden_cols)
        old = self._pages.get(key)
        if old is not None and old is not page:
            i = self.stack.indexOf(old)
            self.stack.removeWidget(old)
            self.stack.insertWidget(i, page)
            if old in self._stale:
                self._stale.remove(old)
            old.deleteLater()
        if self._qss:
            page.setStyleSheet(self._qss)
        if getattr(page, "areas", None) is not None:
            page.areas.set_gone(self._gone_rows, first=True)
        self._pages[key] = page
        self._parts[key] = _sections(page.controls)             # FSC-0012: from here on a tab opened is a place
        for tw in {id(way[-1][0]): way[-1][0] for _k, way in self._parts[key]}.values():
            tw.currentChanged.connect(lambda _i, key=key: self._tab_opened(key))
        return page

    def _form(self, key):
        """The page ``key`` built (None: not a form page)."""
        return self._build_form(key)

    def _page(self, key):
        """The stack widget of page ``key`` – a form page is built here if it is not yet."""
        return self._form(key) or self._pages.get(key)

    def pending_pages(self) -> list:
        """The form pages not built yet, in navigation order – none that the scope hides (FSC-0081)."""
        return [k for k in self.nav_keys() if self.page_there(k) and self._form_kind(k) and not dict.__contains__(self.forms, k)]

    # ------------------------------------------------------------- "Minimal / Alles" (FSC-0081)
    def page_there(self, key) -> bool:
        """Does the scope in effect have the page ``key``? Every way to a page asks here (show_page)."""
        return key not in self.gone

    def place_there(self, place) -> bool:
        """… and what a tile of "Was ist neu" leads to (whatsnew.PLACES)?"""
        return not self.minimal or place not in scope.HIDDEN_PLACES or place == scope.SERVER and self.page_there(place)

    def set_scope(self, minimal: bool, pages, rows):
        """What is to be seen now: ``pages`` and ``rows`` (settingspec.row_id) are not. A page on display that is gone gives
        way to the overview; pages already built stay as they are and are not filled any more."""
        minimal, pages, rows = bool(minimal), frozenset(pages), frozenset(rows)
        if (minimal, pages, rows) == (self.minimal, self.gone, self._gone_rows):
            return
        self.minimal, self.gone, self._gone_rows = minimal, pages, rows
        if not self._setup_on and not self.page_there(self.current_key()):
            self.show_page("overview")
        self._nav_hide()
        self._nav_texts()
        self.overview.set_minimal(minimal)
        self.maps.set_minimal(minimal)
        self.setup.set_minimal(minimal)
        settings = dict.get(self.forms, "settings")
        if settings is not None:
            settings.areas.set_gone(rows)
        self._history_buttons()

    def build_next(self) -> bool:
        """Build one more page (the idle warm-up); False when all are there."""
        todo = self.pending_pages()
        if not todo:
            return False
        self._build_form(todo[0])
        return True

    def build_all(self):
        """Every page now (the search reads them all)."""
        while self.build_next():
            pass

    def _page_changed(self, row):
        self._setup_on = False                                     # the navigation leaves the assistant
        if row < 0:
            return
        self.tour.page_left()                                      # FSC-0094: not opened by it – it gives way
        self.leave_layers()
        self.chapter_card.close_card()
        key = self.nav.item(row).data(Qt.UserRole)
        # 1.57.112: before the "page" event, so in none of its times
        t0 = time.perf_counter()
        page = self._page(key)
        t1 = time.perf_counter()
        self.on_slow(f"Seite {key}: aufbauen", (t1 - t0) * 1000)
        if page is not None:
            self._style_page(page)
            t2 = time.perf_counter()
            self.on_slow(f"Seite {key}: Stil", (t2 - t1) * 1000)
            self.stack.setCurrentWidget(page)
            self.on_slow(f"Seite {key}: wechseln", (time.perf_counter() - t2) * 1000)
        self._nav_mark(key)
        self._setup_button()
        self._page_opened()
        self._post("page", key)                                    # the App fills it now

    # ------------------------------------------------------------- back and forward (FSC-0012)
    def _place(self) -> tuple:
        """(page, section) on display – the section: the control keys of the tabs open there, outer first."""
        key = self.current_key()
        return key, tuple(k for k, way in self._parts.get(key, ())
                          if all(tw.currentWidget() is body and _there(tw, body) for tw, body in way))

    def _way(self, place) -> list:
        """The (QTabWidget, page) pairs to open for ``place`` – as far as its section still exists."""
        ways, out = dict(self._parts.get(place[0], ())), []
        for k in place[1]:
            if k not in ways or not all(_there(tw, body) for tw, body in ways[k]):
                break
            out.append(ways[k][-1])
        return out

    def _leads(self, place) -> bool:
        """Going to ``place`` would change what is on display."""
        return self._nav_row(place[0]) >= 0 and self.page_there(place[0]) and (place[0] != self.current_key() or any(
            tw.currentWidget() is not body for tw, body in self._way(place)))

    @contextlib.contextmanager
    def _one_move(self, correct: bool = False):
        """Several steps (leave the assistant, a page, a tab in a tab) that are one move: one place at its end;
        ``correct``: it belongs to the page change just noted."""
        self._hist_hold += 1
        try:
            yield
        finally:
            self._hist_hold -= 1
            self._note_place(correct)

    def _note_place(self, correct: bool = False):
        """Every way to another page or section ends here: what is on display goes into the history – once, however
        many steps led to it. The assistant is no place."""
        if self._hist_hold:
            return
        if not self._setup_on:
            place, top = self._place(), self.history.top
            if self._led:
                self._goal = place if place[0] in AUTO_PAGES else None      # the App's model follows (posted "act")
                self._led = False
            if place != top:
                # the same page: its section was not known yet, or does not exist any more – nothing to go back to
                gone = len(self._way(top)) < len(top[1]) or not top[1]
                if place[0] == top[0] and (correct or gone):
                    self.history.correct(place)
                else:
                    self.history.visit(place)
        self._history_buttons()

    def hold_places(self):
        """FSC-0094: the introduction walks through the pages – none of that is a place until ``release_places``."""
        self._hist_hold += 1

    def release_places(self, places, page: str = ""):
        """The introduction is over: the sections of the pages it visited as they were (``places``), ``page`` on display again
        ("": the one that is there now stays, a place like any other)."""
        try:
            for place in places:
                for tw, body in self._way(place):
                    tw.setCurrentWidget(body)
            if page and page != self.current_key():
                self.nav.setCurrentRow(self._nav_row(page))
        finally:
            self._hist_hold -= 1
            self._note_place(correct=True)

    def _page_opened(self):
        self._came += 1
        self._came_new = self._unread = True
        self._led, self._goal = False, None

        def later(n=self._came):
            if n == self._came:
                self._came_new = False
        QTimer.singleShot(0, self, later)
        self._note_place()

    def _tab_opened(self, key):
        """A tab of page ``key`` was opened in the window: a click, the search, ``open_tab`` – in the same pass as its
        page (an element's settings from the overview): one place."""
        page = dict.get(self.forms, key)
        if key != self.current_key() or page is None or page._applying:     # built or put in order: not the user
            return
        self._led = True
        self._note_place(correct=self._came_new)

    def _states_shown(self):
        """The page on display shows the App's state: the App may have opened a part of it (a tile of the statistics,
        a round's recording). Right after the page was opened that is still the same move; and as long as the App
        has not followed a tab opened here, its state says nothing new."""
        if self._goal is not None:
            if self._place() == self._goal:
                self._goal = None
            self._history_buttons()
        else:
            self._note_place(correct=self._unread)
        if self._unread:
            def later(n=self._came):
                if n == self._came:
                    self._unread = False
            QTimer.singleShot(0, self, later)

    def can_go(self, step: int) -> bool:
        return not self._setup_on and self.history.find(step, self._leads) is not None

    def go(self, step: int):
        """Back (-1) or forward (1): page and section as they were; a section that is gone: its page."""
        i = None if self._setup_on else self.history.find(step, self._leads)
        if i is None:
            return
        place = self.history.go(i)
        with self._one_move(correct=True):
            self.nav.setCurrentRow(self._nav_row(place[0]))
            for tw, body in self._way(place):
                tw.setCurrentWidget(body)

    def _go_by_hand(self, step: int):
        """The keys and the mouse's side buttons: not behind the open search, the introduction, "Was ist neu" or the guide."""
        if not self.palette.isVisible() and not self._covered():
            self.go(step)

    def _covered(self) -> bool:
        return self.tour.running() or self.news.release is not None or bool(self._guide_layer())

    def leave_layers(self, guide: bool = True):
        """Another page, the search or the setup is opened: "Was ist neu", the uploads and the match data's guide give way."""
        self.news.leave()
        if self.uploads is not None:
            self.uploads.leave()
        if guide and self.match_guide is not None:
            self.match_guide.leave()

    def open_match_guide(self, post):
        """FSC-0124: the guide of the match data over the page on display; the layer, to be filled and then opened."""
        from .qt_matchguide import MatchGuideLayer
        self.tour.end(stay=True)
        self.leave_layers(guide=False)
        self.chapter_card.close_card()
        self.close_match_guide()
        self.match_guide = MatchGuideLayer(self, self.centralWidget(), post)
        self.match_guide.setStyleSheet(self._qss)
        return self.match_guide

    def open_uploads(self, uploads, pictures=None):
        """What waits for YouTube, over the page on display. ``pictures``: the loader of the videos' pictures."""
        from .qt_uploads import UploadsLayer
        self.tour.end(stay=True)
        self.leave_layers()
        self.chapter_card.close_card()
        self.uploads = UploadsLayer(self, self.centralWidget(), self._post)
        self.uploads.setStyleSheet(self._qss)
        self.uploads.open(uploads, pictures)

    def close_match_guide(self):
        layer, self.match_guide = self.match_guide, None
        if layer is not None:
            layer.shut()
            layer.deleteLater()

    def _history_buttons(self):
        for b, step in ((self.back_btn, -1), (self.forward_btn, 1)):
            on = self.can_go(step)
            if b.isEnabled() != on:
                b.setEnabled(on)

    def eventFilter(self, obj, e):
        """The mouse's side buttons as ordinary mouse events of this window (its QWindow: a list or a table would
        keep them from the window's own mousePressEvent) – nothing global, no hook; dialogs, editors and the overlay
        are windows of their own."""
        if obj is self._mouse_of and e.type() in TOUCHES:
            self.touched = time.monotonic()               # FSC-0140: show_states shows every tick again
        if e.type() in (QEvent.MouseButtonPress, QEvent.MouseButtonDblClick) and obj is self._mouse_of:
            step = {Qt.BackButton: -1, Qt.ForwardButton: 1}.get(e.button())
            if step is not None and e.buttons() == e.button() and QApplication.activePopupWidget() is None:
                if e.type() == QEvent.MouseButtonPress:         # a quick second click comes as press and double click
                    self._go_by_hand(step)
                return True
        return super().eventFilter(obj, e)

    def _setup_button(self):
        """"Einrichtung fortsetzen": there while the assistant was begun, is not finished and is not on display."""
        b = self.__dict__.get("setup_btn")
        if b is None:                                   # the window is still being built
            return
        want = bool(self._setup_open) and not self._setup_on
        if b.isHidden() == want:
            b.setVisible(want)

    def _nav_mark(self, key):
        """1.57.96: the page without a row of its own, the log, marks where it is opened: "Log" at the foot gets its accent."""
        b = self.nav_foot.log_btn
        if bool(b.property("on")) != (key == "log"):
            b.setProperty("on", key == "log")
            b.style().unpolish(b)
            b.style().polish(b)

    def _help_clicked(self):
        """FSC-0094: "Hilfe" at the foot – the introduction, the guide, the setup, the manual, whom to write to."""
        from .qt_tour import HelpPanel
        b = self.nav_foot.help_btn
        self._help = HelpPanel(self, self._post)               # it goes when it is closed
        self._help.open_at(b, self._nav_compact, b.hasFocus())

    def _foot_row_clicked(self, key: str):
        """A click on "OBS" or "Server" at the foot: the OBS connection in the settings (FSC-0099: the recordings, when Fog Scout
        records by itself), the server page."""
        if key == "rec":
            self._post("rec_setup_obs")
        elif key == "youtube":                    # what waits, and why (app_youtube)
            self._post("uploads", None)
        else:
            self.show_page("server")

    def nav_keys(self) -> list:
        """The page keys in the order the navigation shows them (1.7.6: the user's order)."""
        return [self.nav.item(i).data(Qt.UserRole) for i in range(self.nav.count())]

    def _nav_hide(self):
        """1.57.81: the pages off the navigation (NAV_HIDDEN) keep their row – hidden; a hidden row is a row of the
        view, so this runs again after the rows were put into another order. In an order of the user's own the groups say nothing:
        no lines. FSC-0081: nor the pages the scope hides."""
        self.nav.groups = NAV_GROUPS if self.nav_shown() == [k for k, _l in PAGES if k not in NAV_HIDDEN] else ()
        self.nav.scheduleDelayedItemsLayout()                  # rows get higher or lower with it
        for row in range(self.nav.count()):
            key = self.nav.item(row).data(Qt.UserRole)
            self.nav.setRowHidden(row, key in NAV_HIDDEN or not self.page_there(key))

    def nav_shown(self) -> list:
        """The page keys the navigation shows, in its order."""
        return [k for k in self.nav_keys() if k not in NAV_HIDDEN and self.page_there(k)]

    def nav_jump(self, row: int):
        """1.17: Ctrl+<n> – the page in the n-th shown row of the navigation (leaves the setup assistant like a
        click)."""
        shown = self.nav_shown()
        if 0 <= row < len(shown):
            self.tour.end("skipped")
            self.leave_layers()
            with self._one_move():
                if self._setup_on:
                    self.show_setup(False)
                self.nav.setCurrentRow(self._nav_row(shown[row]))

    def _nav_row(self, key) -> int:
        keys = self.nav_keys()
        return keys.index(key) if key in keys else -1

    def set_nav_order(self, keys):
        """Put the navigation into ``keys`` order (unknown keys ignored, missing pages follow in the built-in
        order); [] = as built. The page on display stays."""
        built = [k for k, _l in PAGES]
        want = [k for k in (keys or []) if k in built] + [k for k in built if k not in (keys or [])]
        if want == self.nav_keys():
            return
        current = self.current_key()
        self.nav.blockSignals(True)
        try:
            items = {}
            while self.nav.count():
                item = self.nav.takeItem(0)
                items[item.data(Qt.UserRole)] = item
            for k in want:
                self.nav.addItem(items[k])
            self._nav_hide()
            row = self._nav_row(current)
            self.nav.setCurrentRow(row if row >= 0 else -1)
        finally:
            self.nav.blockSignals(False)
        self._nav_icons()
        self._nav_texts()

    def set_tab_order(self, orders: dict):
        """1.7.6: the user's order of the tab rows ({page: {tabs id: [ids]}}, setting tab_order) – the pages
        built later get it when they are built."""
        self._tab_orders = dict(orders or {})
        for key, page in self.forms.items():
            page.apply_tab_order(self._tab_orders.get(key, {}))

    def current_key(self) -> str:
        if self._setup_on:
            return "setup"
        item = self.nav.currentItem()
        return item.data(Qt.UserRole) if item is not None else PAGES[0][0]

    def show_setup(self, on: bool = True, done: bool = False, resume: bool = False):
        """The setup assistant instead of a page (first start); the navigation still leads away from it. 1.57.96
        (user: "wenn man beim Einrichtungsassistent den Tab wechselt, kommt man nicht mehr zurück"): left that way,
        it is only put aside – "Einrichtung fortsetzen" above the navigation brings it back at the step it was on
        (``resume``), until it is finished or skipped (``done``)."""
        if on:
            self.tour.page_left()
            self.leave_layers()
            self.chapter_card.close_card()
        self._setup_on = bool(on)
        if on:
            self._setup_open = True
        elif done:
            self._setup_open = False
        self._setup_button()
        if on:
            if not resume:
                self.setup.restart()
            self._style_page(self.setup)
            self.stack.setCurrentWidget(self.setup)
            self.nav.blockSignals(True)                # 1.2.19: no page is highlighted behind the assistant
            self.nav.setCurrentRow(-1)
            self.nav.blockSignals(False)
        else:
            if self.nav.currentRow() < 0:
                # by its key: the first row may be another page (nav_order), and "server" pings when it opens
                self.nav.setCurrentRow(self._nav_row("overview"))      # posts "page" → the App fills the overview
            page = self._page(self.current_key()) or self.stack.widget(0)
            self._style_page(page)
            self.stack.setCurrentWidget(page)
        self._history_buttons()

    # ------------------------------------------------------------- search over the settings
    def search_index(self) -> dict:
        """{shown text: (page key, widget, folded)} – every tick box, button, slider, card title, label and tab the
        pages show now (a tab that is not open counts as shown: the search opens it). 1.8.38: a label shown more
        than once on a page carries its tab ("Position (Musik)") – before, only the first of them could be found."""
        return {entry: hit[:3] for entry, hit in self._search_hits().items()}

    def _search_hits(self) -> dict:
        """{entry: (page key, widget, folded, haystack)}."""
        found = []
        labels = dict(PAGES)
        for key, page in self.forms.items():
            if not self.page_there(key):
                continue
            for ckey, (kind, w, extra) in page.controls.items():
                if kind not in SEARCH_KINDS:
                    continue
                if kind == "tab":                         # a tab: its name, going there opens it
                    tw, w = w, extra
                    text = tw.tabText(tw.indexOf(w)).replace("&&", "&")
                    folded = not (tw.isTabVisible(tw.indexOf(w)) and _reachable(tw, page))
                else:
                    target = extra[0] if kind == "slider" else w
                    text = target.__dict__.get("_dbdms_title") or target.text()      # the settings: a short name on show …
                    folded = not _reachable(w, page)
                text = " ".join(text.split())
                if text[:1] in ("▸", "▾"):            # 1.23: a fold's button – found without its arrow,
                    text = text[1:].strip()            # going there opens it (go_to_found)
                if len(text) < 3:
                    continue
                if folded:
                    continue
                static = kind in STATIC_KINDS and i18n.is_program_text(text)
                full = ""                                  # … and the full one is found too
                if kind != "tab" and target.__dict__.get("_dbdms_title") or w.__dict__.get("_dbdms_alias"):
                    full = " ".join((w.__dict__.get("_dbdms_alias") or target.text()).split())
                found.append((text, key, w, folded, _haystack(text, i18n.other(text), full, i18n.other(full) if full else ""), static, kind))
        # 1.57.99: a button that only opens a tab of the same name (statistics "Weitere Auswertungen") is no hit of
        # its own – the tab is, and going there opens it; nor is a card named like the tab it stands on
        tabs = {(text, key) for text, key, *_r, kind in found if kind == "tab"}
        found = [f for f in found if f[6] not in ("button", "title") or (f[0], f[1]) not in tabs]
        found, kinds = [f[:6] for f in found], [f[6] for f in found]
        rows = {}                                          # a row and the control in it with the same name: one place,
        for f, kind in zip(found, kinds):                  # the control, found by the words of both
            at = (f[0], f[1], id(_setting_row(f[2]) or f[2]))
            was, was_kind = rows.get(at, (None, ""))
            if was is None:
                rows[at] = (f, kind)
            else:
                first, kind = (f, kind) if was_kind in ("label", "title") else (was, was_kind)
                rows[at] = (first[:4] + (was[4] + " | " + f[4],) + first[5:], kind)
        found = [f for f, _kind in rows.values()]
        count = collections.Counter((text, key) for text, key, *_rest in found)
        out = {}
        for text, key, w, folded, hay, static in found:
            where = ""
            if count[(text, key)] > 1:
                tabs = _tab_of(w)
                if tabs:
                    tw, body = tabs[0]
                    tab = tw.tabText(tw.indexOf(body)).replace("&&", "&")
                    where = " (" + tab + ")"
                    static = static and i18n.is_program_text(tab)
            out.setdefault(f"{text}{where}  ·  {_(labels[key])}", (key, w, folded, hay, static))
        return out

    def update_search_index(self):
        """After the App filled the pages: what the search offers (open parts, the language now …)."""
        hits = self._search_hits()
        self._found = {entry: hit[:3] for entry, hit in hits.items()}
        self._found_hay = {entry: hit[3] for entry, hit in hits.items()}
        self._found_static = {entry: hit[4] for entry, hit in hits.items()}

    def setting_entries(self) -> list:
        """1.26: the search's hits as palette entries (title, page below; matched against both languages)."""
        from .palette import Entry
        out = []
        for entry, hay in self._found_hay.items():
            title, _sep, sub = entry.partition("  ·  ")
            out.append(Entry("setting", "s:" + entry, title, sub, action="found", arg=entry, words=hay,
                             static=bool(self._found_static.get(entry, False))))
        return out

    def focus_search(self):
        """1.26: Ctrl+F, the navigation's field or its button – the palette over the window, at once with what it
        knew last; the App fills the pages and sends the entries (``palette_open`` → ``palette.update_entries``)."""
        self.tour.end("skipped")                          # FSC-0094: before the focus is asked for
        self.leave_layers()
        back = QApplication.focusWidget()                 # 1.28: Esc gives the focus back here
        self.search.clearFocus()
        if not self.palette.isVisible():
            self.palette.open(self._palette_entries, self._palette_recent, self._palette_claude,
                              return_to=None if back is self.search else back)
        self._post("palette_open")

    def palette_entries(self, entries, recent=None, claude=None, stats=None):
        """The App's entries for the palette (kept for the next opening, shown now when it is open)."""
        self._palette_entries = list(entries)
        if recent is not None:
            self._palette_recent = list(recent)
        if claude is not None:
            self._palette_claude = bool(claude)
            self.palette._claude = bool(claude)
        if stats is not None:                         # 1.35: a statistics question may go to Claude too
            self.palette._stats = bool(stats)
        self.palette.update_entries(self._palette_entries)

    def go_to_found(self, entry: str):
        """Open the page of a search hit, scroll to it and light up its card for a moment."""
        hit = self._found.get(entry)
        if hit is None:
            return
        key, w, folded = hit
        areas = getattr(dict.get(self.forms, key), "areas", None)
        if areas is not None and not areas.has(w):     # FSC-0081: the scope changed since
            self.reveal(key, "st.scope")
            return
        if not self.show_page(key):
            return
        self.search.clearFocus()
        if isinstance(w, QPushButton) and w.property("glyph") == "chevron_right":   # 1.24: the fold's sign
            w.click()                                  # 1.23: a closed fold opens (Log → Erweitert)
        if self._nav_kept:
            self._nav_kept = False
            self._compact_nav(self._want_compact())
        self._reveal_widget(w, delay=150 if folded else 0)      # noted there: its tab belongs to this move

    def reveal(self, page: str, key: str):
        """1.2.15: open ``page``, scroll to the control ``key`` of a hand-made page and light up its card (the
        overview's "Match-Daten einrichten" leads to the card on the tab "Match-Daten"; its tab is opened). FSC-0081: a row
        the scope hides leads to the row "Umfang"."""
        if not self.page_there(page):
            self.show_page(page)                       # says so
            return
        form = self._form(page)
        if form is not None and page == "settings" and not form.areas.leads_to(key):
            key = "st.scope"
        ctl = form.controls.get(key) if form is not None else None
        if ctl is None:
            return
        self.show_page(page)
        self._reveal_widget(ctl[1], delay=50)          # after the App's refresh has shown the card

    def _reveal_widget(self, w, delay: int = 0):
        came = self._came_new                          # FSC-0012: the page was opened for it – one place, not two

        def scroll():
            with self._one_move(correct=came):
                areas = getattr(self.forms.get("settings"), "areas", None)
                if areas is not None and areas.isAncestorOf(w):
                    areas.reach(w)                         # its own filter hides nothing the search leads to
                _open_tabs(w)
            sa = w.parentWidget()
            while sa is not None and not isinstance(sa, QScrollArea):
                sa = sa.parentWidget()
            if sa is not None:
                sa.ensureWidgetVisible(w, 0, 120)
            card = w
            while card is not None and card.property("class") not in ("card", "setrow") and card.objectName() != "formtabs":
                card = card.parentWidget()
            target = card or w
            target.setProperty("found", True)
            target.style().unpolish(target)
            target.style().polish(target)

            def done():
                target.setProperty("found", False)
                target.style().unpolish(target)
                target.style().polish(target)
            # 1.23.1: bound to the widget – Qt drops the timer with it (a closed window raised "already deleted")
            QTimer.singleShot(FOUND_MS, target, done)
        QTimer.singleShot(delay, self, scroll)

    def show_states(self, page, states):
        if page == "setup":
            self.setup.show_states(states)
        else:
            form = self._form(page)
            if form is not None:
                now = time.monotonic()
                if page != self._states_page:              # another page than the last time: as after a click
                    self._states_page, self.touched = page, now
                seen = self._states_seen.get(page)
                if seen is None or seen[0] is not form or seen[1] != states:
                    self.touched = now                     # other states: a page may need some ticks to settle (a tab
                if now - self.touched < STATES_SETTLE_S or not 0 <= now - seen[2] < STATES_KEEP_S:   # opened, a fold)
                    form.show_states(states)
                    self._states_seen[page] = (form, states, now)
                if page == self.current_key():
                    self._states_shown()

    def show_facts(self, page, facts):
        """What a page of rows says about itself besides its controls (settingstate)."""
        form = self._form(page)
        if form is not None and form.areas is not None:
            form.areas.show_facts(facts)

    def visible_keys(self, page) -> set:
        f = self._form(page)
        return f.visible_keys() if isinstance(f, AutoPage) else set()

    def open_dialog(self, key, title, node):
        self.close_dialog(key)
        self.show_dialog(key, DialogWindow(self, self._post, key, title, node))

    def show_dialog(self, key, dlg):
        """A window of its own beside this one, in its theme and text size (they follow while it is open)."""
        dlg.setStyleSheet(self._qss)
        self.dialogs[key] = dlg
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    def close_dialog(self, key):
        dlg = self.dialogs.pop(key, None)
        if dlg is not None:
            dlg.closing_from_app = True
            dlg.close()
            dlg.deleteLater()           # 1.38.4: a closed dialog stayed a child of the window until Fog Scout quit

    def show_dialog_states(self, key, states):
        dlg = self.dialogs.get(key)
        if dlg is not None:
            dlg.page.show_states(states)

    def choose_file(self, mode, title, initial, pattern="JSON (*.json)", about=None):
        """Asks for a file or a folder (qt_common.ask_file); the result goes out as post("file", (about, path or None)). While one is
        open, another click (a double one) opens no second."""
        import re

        from . import qt_common                       # 1.57.174: of the kind asked for – a ZIP came out as ".json.zip"
        if qt_common.asking(getattr(self, "_file_dialog", None)):
            return
        ext = re.search(r"\*\.(\w+)", pattern)
        self._file_dialog = qt_common.ask_file(
            self, mode, title, initial, "" if mode == "dir" else f"{pattern};;* (*.*)", lambda path: self._post("file", (about, path)),
            suffix=(ext.group(1) if ext else "json") if mode == "save" else "")

    def show_question(self, q, activate: bool = True):
        """q = (title, text, ask[, ok_text, danger, cancel_text, unasked]) or None; ask False = only a note with OK.
        1.8.44: shown in MessageBox; it waits while this window is hidden or minimised (tray) and opens without the focus when
        ``activate`` is False. 1.23: the verb on the OK button, and Cancel first when data goes. 1.57.181:
        ``unasked`` (the program came up with it by itself): without the focus, Cancel first."""
        if q is None:
            if self._question is not None:
                self._question = None
                self.message.withdraw()
            return
        if q == self._question or not self.isVisible() or self.isMinimized():
            return
        self._question = q
        unasked = bool(q[6]) if len(q) > 6 else False
        self.message.ask(q[0], q[1], bool(q[2]), activate and not unasked, ok_text=q[3] if len(q) > 3 else None,
                         danger=bool(q[4]) if len(q) > 4 else False,
                         cancel_text=q[5] if len(q) > 5 else None, unasked=unasked)

    def set_hidden_columns(self, hidden: dict):
        """1.3.6: the columns the user hid, per table ({column ids joined by "|": [hidden ids]}, setting
        hidden_columns)."""
        from .qt_views import Table
        self._hidden_cols = dict(hidden or {})
        for t in self.findChildren(Table):
            t.set_hidden_map(hidden)

    def set_card_order(self, orders: dict):
        """The user's order of the cards ({page: {run: [ids]}}, setting card_order); {} = as built. The pages
        built later get it when they are built."""
        self._card_orders = dict(orders or {})
        for key, page in self.forms.items():
            page.apply_order(self._card_orders.get(key, {}))

    def show_maps(self, items, current, preview=None, thumbs=None, recent=None, marks=None, style=None, found=None,
                  favs=None):
        self.maps.show_maps(items, current, thumbs, recent, marks, style, found, favs)
        self.maps.show_preview(preview)

    def warm_page(self, key: str):
        """1.16.1: one page of the warm-up (the App spreads them over its steps)."""
        form = dict.get(self.forms, key)
        if form is None:
            return
        for i in range(self.stack.count()):
            page = self.stack.widget(i)
            if page is form or page.isAncestorOf(form):
                self._warm_widget(page)
                return

    def _warm_widget(self, page):
        from PySide6.QtWidgets import QWidget
        if page is None or page is self.stack.currentWidget():
            return
        page.resize(self.stack.size())
        for w in [page] + page.findChildren(QWidget):
            w.ensurePolished()
        if page.layout() is not None:
            page.layout().activate()

    def show_page(self, key, search=None):
        """Go to a page (e.g. the maps with a search: a scan found only the realm). FSC-0081: the net under every way
        there – a page the scope hides is not opened (False), the App says why."""
        if not self.page_there(key):
            self._post("page_gone", key)
            return False
        with self._one_move():
            if self._setup_on:
                self.show_setup(False)
            if search is not None:
                self.maps.search.blockSignals(True)
                self.maps.search.setText(search)
                self.maps.search.blockSignals(False)
            row = self._nav_row(key)
            if row >= 0:
                self.nav.setCurrentRow(row)
        return True

    def popup_menu(self, items, pos):
        """1.8.10: a context menu at screen ``pos``; a picked line posts ("menu_act", id). Not modal (popup).
        1.46.2: ``pos`` None = at the mouse pointer (a right click on an overlay window in the game: Windows gives
        device pixels there, Qt places in its own units – the pointer is where the click was)."""
        from PySide6.QtCore import QPoint
        from PySide6.QtGui import QCursor
        menu = Menu(self)
        menu.setAttribute(Qt.WA_DeleteOnClose)
        if self._qss:
            menu.setStyleSheet(self._qss)
        for it in items:
            if it is None:
                menu.addSeparator()
                continue
            ident, label, enabled = it[:3]
            a = menu.addAction(label)
            a.setEnabled(bool(enabled))
            if len(it) > 3 and it[3] is not None:
                a.setCheckable(True)
                a.setChecked(bool(it[3]))
            a.triggered.connect(lambda _c=False, i=ident: self._post("menu_act", i))
        self._menu = menu                                  # kept alive while open
        menu.popup(QCursor.pos() if pos is None else QPoint(int(pos[0]), int(pos[1])))
        if pos is None:
            menu.activateWindow()                          # over the game: the menu takes the clicks and Esc
        return menu

    def host(self, key: str):
        """1.8.8: the HostView of a model Host (recordings tab: the clip preview), None if no page holds it.
        1.8.72: the page that holds it is built for it when it is not yet (only that one; FSC-0081: none the scope hides)."""
        for page in self.findChildren(AutoPage):
            ctl = page.controls.get(key)
            if ctl is not None and ctl[0] == "host":
                return ctl[1]
        for page_key, node in self._layouts.items():
            if _node_has(node, key) and self.page_there(page_key):
                form = self._form(page_key)
                ctl = form.controls.get(key) if form is not None else None
                if ctl is not None and ctl[0] == "host":
                    return ctl[1]
        return None

    def open_tab(self, page: str, frame: str):
        """1.2.12 (analysis point 10): open the tab of a hand-made page that holds ``frame`` (an element picked in
        the overlay preview opens its settings)."""
        form = self._form(page) if self.page_there(page) else None
        ctl = form.controls.get(frame) if form is not None else None
        if ctl is not None and ctl[0] == "tab" and ctl[1].currentWidget() is not ctl[2]:
            ctl[1]._by_app = True          # 1.46: the overlay editor does not report it back (it was a loop)
            try:
                ctl[1].setCurrentWidget(ctl[2])             # 1.7.6: by widget – the tabs can be reordered
            finally:
                ctl[1]._by_app = False

    def apply_theme(self, dark: bool, zoom: float):
        pal = QPalette()
        for role, colour in qt_theme.palette_roles(dark).items():
            pal.setColor(getattr(QPalette.ColorRole, role), QColor(colour))
        pal.setColor(QPalette.Disabled, QPalette.Text, QColor(qt_theme.colours(dark)["fg_dis"]))
        pal.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(qt_theme.colours(dark)["fg_dis"]))
        QApplication.setPalette(pal)
        old_zoom = qt_theme.current_zoom()
        qt_theme.set_dark(dark, zoom)                              # 1.22.3: state colours, editor zoom
        self._nav_widths()                                         # 1.38.11: the navigation grows with the zoom
        self._min_size()
        self._style_lazily(qt_theme.stylesheet(dark, zoom))
        if zoom is not None and float(zoom) != old_zoom:           # 1.55.7: sizes set at build follow (on_zoom)
            for w in [self.stack.widget(i) for i in range(self.stack.count())] + [*self.dialogs.values(), *self._guide_layer()]:
                rezoom(w, float(zoom))
        self._dark = bool(dark)
        self._signs_paint()                               # 1.24: navigation icons, compass, state dot, drawn signs
        self.tour.look_changed()
        self.chapter_card.look_changed()
        self.news.look_changed()
        for w in self._guide_layer():
            w.look_changed()
        try:
            hints = QApplication.styleHints()
            hints.setColorScheme(Qt.ColorScheme.Dark if dark else Qt.ColorScheme.Light)   # title bar (Qt 6.8+)
        except AttributeError:
            pass

    def _guide_layer(self) -> tuple:
        return tuple(w for w in (self.match_guide, self.uploads) if w is not None)

    def _style_lazily(self, qss: str):
        """1.3.4: the style sheet per part, not on the window – Qt repolishes every widget of a window whose sheet
        changes, hidden pages too (1236 widgets ≈ 250 ms for a theme/zoom click). Navigation, message window and the
        page on display get it at once, the other pages one after another while idle or when they are opened."""
        if qss == self._qss:
            return
        self._qss = qss
        for w in (self._side, self.message, self.palette, self.tour, self.chapter_card, self.news, *self._guide_layer(),
                  *self.dialogs.values()):   # 1.55.7: open dialogs too
            w.setStyleSheet(qss)
        current = self.stack.currentWidget()
        self._stale = [self.stack.widget(i) for i in range(self.stack.count())]
        self._style_page(current)
        if self._stale and self.isVisible():        # a hidden window gets its pages styled when shown
            self._style_timer.start()

    def _style_page(self, page):
        if page in self._stale:
            self._stale.remove(page)
            page.setStyleSheet(self._qss)

    def _style_next(self):
        if self._stale:
            self._style_page(self._stale[0])
        if self._stale and self.isVisible():
            self._style_timer.start()

    def show_model(self, o, thumb=None, tips=None):
        self.overview.update_page(o, thumb, tips)
        self.show_log_alert(o.log_alert)

    def show_log_alert(self, on: bool):
        """An amber dot on the log's icon while there is an error the user has not looked at."""
        if on != self._log_alert:
            self._log_alert = on
            self._nav_icons()

    def _nav_icons(self):
        """The navigation's icons in the colours of the theme: grey, the page on display in the accent colour."""
        c = qt_theme.colours(self._dark)
        ratio = self.devicePixelRatioF() or 1.0
        for row in range(self.nav.count()):
            key = self.nav.item(row).data(Qt.UserRole)
            alert = key == "log" and self._log_alert
            icon = QIcon()
            icon.addPixmap(nav_icon(key, c["dim"], ratio, alert), QIcon.Normal)
            icon.addPixmap(nav_icon(key, c["accent"], ratio, alert), QIcon.Selected)
            icon.addPixmap(nav_icon(key, c["fg"], ratio, alert), QIcon.Active)
            self.nav.item(row).setIcon(icon)

    def geometry_b64(self) -> str:
        return base64.b64encode(bytes(self.saveGeometry())).decode("ascii")

    def restore_b64(self, text: str) -> bool:
        try:
            return bool(text) and self.restoreGeometry(QByteArray(base64.b64decode(text)))
        except (ValueError, TypeError):
            return False

    def bring_to_front(self):
        t0 = time.perf_counter()
        self.showNormal()
        self.raise_()
        self.activateWindow()
        self.on_slow("Fenster zeigen", (time.perf_counter() - t0) * 1000)      # without the first paint after it

    def hwnd(self) -> int:
        try:
            return int(self.winId())
        except (TypeError, ValueError, RuntimeError):
            return 0

    # events: only flags and post() – see the module docstring
    def showEvent(self, e):
        super().showEvent(e)
        if self.windowHandle() is not self._mouse_of:              # FSC-0012: also when Qt made it anew
            self._mouse_of = self.windowHandle()
            self._mouse_of.installEventFilter(self)
        if self._stale and not self._style_timer.isActive():
            self._style_timer.start()

    def closeEvent(self, e):
        if self.allow_close:
            e.accept()
        else:
            e.ignore()
            self._post("quit", QApplication.instance().isSavingSession() or None)      # True: Windows ends the session

    def event(self, e):
        # 1.24.5 (review): another screen scale – the drawn signs again in its pixel ratio (they are pixmaps)
        if e.type() == QEvent.DevicePixelRatioChange:
            QTimer.singleShot(0, self, self._signs_paint)
        return super().event(e)

    def _signs_paint(self):
        """1.24.5: everything drawn as a picture in the theme's colours at the screen's pixel ratio – the compass,
        the state's sign and the signs set once on the hand-made pages (qt_common.refresh_glyphs)."""
        from .qt_common import refresh_glyphs
        self._nav_icons()                                # 1.24.6 (second review): the navigation and the narrow
        self._search_icon()                              # search button are pictures at a pixel ratio too
        self._brand_paint()
        self.status_btn._shown = None                    # drawn again even if state and colour stayed
        self._status_paint()
        refresh_glyphs(self)

    def _search_icon(self):
        """The narrow navigation's search button (drawn while it shows; _signs_paint keeps theme and ratio)."""
        if self._nav_compact:
            self.search_btn.setIcon(QIcon(nav_icon("search", qt_theme.colours(self._dark)["dim"],
                                                   self.devicePixelRatioF() or 1.0)))

    def changeEvent(self, e):
        if e.type() == QEvent.WindowStateChange:
            minimised = bool(self.windowState() & Qt.WindowMinimized)
            if minimised and not self.minimised:
                self._post("minimised")
            self.minimised = minimised
        super().changeEvent(e)

    def moveEvent(self, e):
        self.geometry_changed = True
        super().moveEvent(e)

    def resizeEvent(self, e):
        self.geometry_changed = True
        super().resizeEvent(e)
        self._compact_nav(self._want_compact())

    def _want_compact(self) -> bool:
        return self._focus_nav or self._nav_user or self.width() < NAV_COMPACT_BELOW

    def settings_roomy(self) -> bool:
        """Whether the settings have room for their search field (qt_settings: with the list beside the area)."""
        return self.stack.width() >= round(LIST_FROM * qt_theme.current_zoom())

    def set_nav_collapsed(self, on: bool):
        """1.57.80: the user's choice (the arrow at the navigation's foot) – only icons until opened again."""
        self._nav_user = bool(on)
        self._compact_nav(self._want_compact())
        self._status_paint()

    def _fold_clicked(self):
        """The arrow: fold, or open again. In a window too narrow for the names (or the editor's focus view) the
        navigation stays narrow whatever the choice – the click then only clears a fold."""
        self.set_nav_collapsed(not self._nav_user if not self._nav_compact or self._nav_user else False)
        self._post("nav_collapse", self._nav_user)

    def show_status_rows(self, rows):
        """1.57.80: OBS and the server under the state (overview.status_rows) – set on every refresh."""
        rows = list(rows)
        if rows != self._status_rows:
            self._status_rows = rows
            self._status_paint()

    def set_focus_nav(self, on: bool):
        """1.46: the overlay editor's "Fokus" – the navigation shows only its icons while it is on (not the search's
        latch ``keep``: a search must not end the focus view)."""
        self._focus_nav = bool(on)
        self._compact_nav(self._want_compact())

    def _brand_row(self) -> QWidget:
        """1.24 (phase 2, prompt_phase2.md): the compass of the program's icon and its name above the search – the
        window says whose it is; narrow, only the compass stays."""
        row = QWidget()
        row.setObjectName("navbrand")
        h = QHBoxLayout(row)
        h.setContentsMargins(nav_sign_x() - qt_theme.icon_px(qt_theme.ICON["l"]) // 2, 14, 10, 0)   # 1.24.7: on
        h.setSpacing(8)                                                                       # the icons' column
        self._brand_lay = h
        self.brand_icon = QLabel()
        self.brand_name = QLabel("Fog Scout")
        self.brand_name.setObjectName("brandname")
        h.addWidget(self.brand_icon)
        h.addWidget(self.brand_name)
        h.addStretch(1)
        h.addWidget(self.hist)
        return row

    def _brand_paint(self):
        c = qt_theme.colours(self._dark)
        # 1.24.7 (visual QA): in the text's colour – the accent marks only a state and the main action
        self.brand_icon.setPixmap(qt_icons.pixmap("compass", c["fg"], qt_theme.icon_px(qt_theme.ICON["l"]),
                                                  self.devicePixelRatioF() or 1.0))

    def show_status(self, kind: str, text: str):
        """1.24 (phase 2): the state of Fog Scout (status.user_state – the same words as the tray's dot) at the foot
        of the navigation on every page; before, only the overview showed it. A click opens the overview. Set only
        when it changed (called on every refresh of the window)."""
        if (kind, text) != self._status:
            self._status = (kind, text)
            self._status_paint()

    def _status_paint(self):
        if self._status is None:
            self._foot_paint()
            return
        kind, text = self._status
        colour = qt_theme.dot_colour(DOT_STYLE.get(kind, "idle"), self._dark)
        self.status_btn.show_state(colour, text, self._nav_compact, self.devicePixelRatioF() or 1.0,
                                   "warning" if kind == "err" else "record")
        self.status_btn.setToolTip(text + " · " + _("Übersicht öffnen"))
        self._foot_paint()

    def _foot_paint(self):
        self.nav_foot.show_rows(self._status_rows, self._nav_compact, self._nav_user, self._dark,
                                self.devicePixelRatioF() or 1.0)

    def _compact_nav(self, on: bool, keep: bool = False):
        """A narrow window: the navigation shows only its icons (names as hover text) – the page gets the room.
        ``keep``: opened for a search (Ctrl+F) – stays open until a hit is chosen."""
        if keep:
            self._nav_kept = True
        elif self._nav_kept:
            return
        if on == self._nav_compact:
            return
        self._nav_compact = on
        self.search.setVisible(not on)
        _set(self.setup_btn, "…" if on else _("Einrichtung fortsetzen"))     # narrow: the words are its hover text
        self.search_btn.setVisible(on)
        if on:
            self._search_icon()
        self._nav_widths()
        self.brand_name.setVisible(not on)
        if on:                                    # no room beside the compass: a row of their own below it
            self._side_lay.insertWidget(1, self.hist, 0, Qt.AlignHCenter)
        else:
            self._brand_lay.addWidget(self.hist)
        self._status_paint()
        self.overview.show_status_line(on)        # 1.24.5: narrow – the overview says the state in words again
        self._nav_texts()

    def _min_size(self):
        """Narrower the pages do not fit (the navigation shows only icons, the pages wrap); 1.57.200: larger text
        needs a wider window, FSC-0007: and a higher one (at 150 % the maps page with a map chosen and the setup
        needed up to 545 px of the 480) – at most the screen, in height less the frame: the window with its title
        bar stays on it."""
        screen = self.screen().availableGeometry() if self.screen() else None
        grow = max(1.0, qt_theme.current_zoom())
        wide, high = (screen.width(), screen.height() - FRAME_H) if screen else (MIN_W, MIN_H)
        self.setMinimumSize(min(round(MIN_W * grow), max(MIN_W, wide)), min(round(MIN_H * grow), max(MIN_H, high)))

    def _nav_widths(self):
        """1.38.11: the navigation's parts at the width of the text zoom (``nav_w``) – on a zoom change too."""
        on = self._nav_compact
        self.nav.setFixedWidth(nav_compact_w() if on else nav_w())
        self.search.setFixedWidth(nav_w())
        self.search_btn.setFixedWidth(nav_compact_w())
        self.status_btn.setFixedWidth(nav_compact_w() if on else nav_w())
        self.nav_foot.setFixedWidth(nav_compact_w() if on else nav_w())
        side = nav_icon_px()                       # 1.55.7: the icons and the signs on their column grow too
        if self.nav.iconSize().width() != side:
            self.nav.setIconSize(QSize(side, side))
            self.status_btn.rezoom()
            self.nav_foot.rezoom()
            m = self._brand_lay.contentsMargins()
            self._brand_lay.setContentsMargins(nav_sign_x() - qt_theme.icon_px(qt_theme.ICON["l"]) // 2, m.top(),
                                               m.right(), m.bottom())

    def _nav_texts(self):
        """Names in the rows (or as hover text while the navigation is narrow), whatever their order."""
        labels = dict(PAGES)
        on = self._nav_compact
        shown = self.nav_shown()
        for row in range(self.nav.count()):
            item = self.nav.item(row)
            label = labels.get(item.data(Qt.UserRole), "")
            item.setText("" if on else _(label))
            n = shown.index(item.data(Qt.UserRole)) if item.data(Qt.UserRole) in shown else NAV_KEYS
            key = _("Strg+{n}", n=(n + 1) % 10) if n < NAV_KEYS else ""   # 1.17: Ctrl+1 … Ctrl+9, Ctrl+0
            item.setToolTip((_(label) + " · " + key if key else _(label)) if on else key)
