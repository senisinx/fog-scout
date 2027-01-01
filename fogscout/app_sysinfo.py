"""System values (CPU/GPU temperature, load, VRAM, RAM) at the top of a black bar while a map is on screen.

Mixin of App (app.py) – the methods use App's attributes."""
from __future__ import annotations

import logging
import time

from . import dashboard, history, layout, layoutmem, media, official, qt_theme, selfload, skin, spotify, sysinfo
from . import records, scope, sysview
from .capture import IS_WIN
from .i18n import _
from .textnorm import fmt_duration
from .appconst import BAR_ALIGNS, HUD_ROW_LABELS, HUD_SIDES, MAP_SCALE, MEDIA_SPOTS, MEDIA_STYLES, OPACITY_KEYS, PRESET_LABELS, SELECTABLE, TODAY_SPOTS   # noqa: F401 – 1.38.36: shared choices live in appconst
_SHARED = (BAR_ALIGNS, HUD_ROW_LABELS, HUD_SIDES, MAP_SCALE, MEDIA_SPOTS, MEDIA_STYLES, OPACITY_KEYS, PRESET_LABELS, SELECTABLE, TODAY_SPOTS)   # re-exported for older imports (app_sysinfo.SELECTABLE …)

log = logging.getLogger("fogscout")

HUD_SHOWN = ("above", "left", "right", "custom")
HWINFO_WAIT_S = 20       # 1.8.86: s the monitor runs without HWiNFO before the log says so


def today_mode(hist, queue: dict, last, farm_on: bool) -> str:
    """1.8.57 (user: while farming only farming, and the other way round): "farming" or "normal" – what is played
    now. The open round decides; between rounds a lobby / search whose cross-play was read; else the last round.
    Cross-play off counts as farming in a lobby that looks like a custom game too (the instant lobby when farming,
    see _hist_open); unread cross-play counts as normal; without the setting "cross-play off = farming" always
    normal. ``last`` = the latest stored round or None."""
    if not farm_on:
        return "normal"
    if hist is not None:
        return "farming" if hist.get("farming") else "normal"
    f = queue.get("found")
    if f is not None and f.crossplay_off is not None:
        return "farming" if f.crossplay_off else "normal"
    if queue.get("state") == "search" and queue.get("crossplay_off") is not None:
        return "farming" if queue["crossplay_off"] else "normal"
    return "farming" if last is not None and last.farming and not last.custom else "normal"


def today_rows(j, now: float, mode: str | None = None, streak: bool = False) -> list:
    """HUD rows of today (pure apart from the clock): [[(text, colour), ...], ...]. 1.8.56 (user: tell normal and
    farming rounds apart): normal rounds with their escape rate (and Ø kills), farming rounds with their Ø
    bloodpoints. ``mode`` (1.8.57, today_mode): only that kind, its row even with no round yet; None = each kind
    played today. ``streak`` (setting overlay.today_streak): with the normal rounds a row "SERIE" – the wins (3K+) / escapes
    in a row of the running session (records.session_streak), "–" without one; the row stays while it is on, so
    the card never grows or shrinks between rounds."""
    rounds = history.own(j.rounds)                # FSC-0026: today = what Fog Scout saw itself
    d = history.today(rounds, now)
    day = history.period_start("day", now)
    mine = [r for r in rounds if r.t >= day and id(r) in j.off]
    rows = [[(_("HEUTE "), sysinfo.DIM),
             (_("{n} RUNDEN · {time}", n=d["count"], time=fmt_duration(d["total"])), sysinfo.WHITE)]]
    if mode == "normal" or (mode is None and d["normal"]):
        s = official.summary([j.off[id(r)] for r in mine if history.normal(r)])   # 1.8.36: farming out too
        res = [(_("NORMAL "), sysinfo.DIM), (str(d["normal"]), sysinfo.WHITE)]
        if s["survivor"]:
            res += [(" · ", sysinfo.DIM), (_("ENTKOMMEN "), sysinfo.DIM), (f"{s['escaped']:.0%}", sysinfo.WHITE)]
        if s["killer"]:
            res += [(" · ", sysinfo.DIM), (_("Ø KILLS "), sysinfo.DIM), (f"{s['kills']:.1f}", sysinfo.WHITE)]
        rows.append(res)
        if streak:
            run = records.session_streak([r for r in rounds if history.normal(r)], j.off, now)
            text = "–" if run is None else (_("{n} × SIEG", n=run[1]) if run[0] == "killer"
                                            else _("{n} × ENTKOMMEN", n=run[1]))
            rows.append([(_("SERIE "), sysinfo.DIM), (text, sysinfo.WHITE)])
    if mode == "farming" or (mode is None and d["farming"]):
        b = dashboard.bp_rate([(r, j.off[id(r)]) for r in mine if r.farming and not r.custom])   # 1.8.87: BP/h
        res = [(_("FARMING "), sysinfo.DIM), (str(d["farming"]), sysinfo.WHITE)]
        if b.per_hour:
            res += [(" · ", sysinfo.DIM), (_("BP/H "), sysinfo.DIM), (dashboard._bp(b.per_hour), sysinfo.WHITE)]
        rows.append(res)
    return rows


MEDIA_SCALE = (60, 200)                     # slider of the music card, percent
HUD_SCALE = (60, 200)                       # size of the system values / "today", percent (1.64.9)
TODAY_SCALE = (60, 200)                     # size of "today", percent (1.2.6)
TEXT_SCALE = (50, 200)                      # size of the map's name/timer/info lines, percent (1.65)
INPUT_SCALE = layout.INPUT_SCALE            # size of the input card, percent (1.39)
TEXT_BASE = 0.36                            # … of the text at the standard map size (share of the game height)
# 1.2.12: the tab of the overlay page (qt_window.SPECS frame keys) that holds each element's settings
ELEMENT_TABS = {"map": "ov.look", "text": "ov.info_f", "hud": "ov.sys", "today": "ov.today_f", "music": "ov.music_f",
                "inputs": "ov.inputs_f", "loadouts": "ov.loadouts_f", "charts": "ov.charts_f",
                "timers": "ov.timers_f", "duel": "ov.duel_f"}                            # 1.57.116/125


def text_scale(o: dict) -> float:
    """Size factor of the map's name, timer and info lines (setting overlay.text_scale, 1.65)."""
    return min(TEXT_SCALE[1], max(TEXT_SCALE[0], float(o.get("text_scale", 1.0)) * 100)) / 100


def today_scale(o: dict) -> float:
    """Size factor of "today" (setting overlay.today_scale, 1.2.6)."""
    return min(TODAY_SCALE[1], max(TODAY_SCALE[0], float(o.get("today_scale", 1.0)) * 100)) / 100


def hud_scale(o: dict) -> float:
    """Size factor of the system values / "today" (setting overlay.hud_scale, 1.64.9)."""
    return min(HUD_SCALE[1], max(HUD_SCALE[0], float(o.get("hud_scale", 1.0)) * 100)) / 100


def make_hud(title: str = "Fog Scout Systemwerte"):
    """Native HUD window, or None (not Windows / window could not be made)."""
    if not IS_WIN:
        return None
    try:
        from .overlay_win32 import HudWindow
        return HudWindow(title)
    except Exception as e:
        log.warning("Systemwerte-Fenster nicht verfügbar: %s", e)
        return None


class SysInfo:
    def _selfload_tick(self):
        """1.11.3: once a second the own CPU share and working set (overview card, diagnosis) – a tick step."""
        own = getattr(self, "selfload", None)
        if own is not None and time.time() - own.current.t >= selfload.EVERY_S:
            own.tick()

    def _hud_init(self):
        self._sources_start()
        self._sys_places = sysinfo.Places()           # FSC-0074: which values have a field, for card and charts
        self.selfload = selfload.SelfLoad()           # 1.11.3: what the program itself costs (own process only)
        self.hud = self.media_win = self.today_win = None
        if not scope.minimal(self.settings):
            self._hud_windows()
        self.info_win = make_hud("Fog Scout Infos")      # 1.8.24: timer/record/server, an element of their own
        if self.info_win is not None:
            self.info_win.on_moved = lambda x, y: self.events.put(("call", self._info_dragged, (x, y)))
            self.info_win.on_reset = lambda: self.events.put(("call", self._el_reset, ("text",)))   # 1.44.1
            self.info_win.on_menu = lambda: self.events.put(("call", self._game_menu, ("text",)))   # 1.46.2
            self._edit_comfort("text", self.info_win)               # 1.45.1
            self.info_win.edit_label = _("INFOS")
        self._info_size = None             # (w, h) of the lines' card this tick, None = not shown
        self._map_block = None             # map + lines on screen: what hangs above/below the map goes around both
        self._today_box = None             # (x, y, w, h) of "today" on screen (the music card hangs below it)
        self._media_ctx = None             # (gx, gy, gw, gh, show) of the last placement
        self._fades = {}                   # name: [media.Fader, timer job] – 1.2.4 music, 1.2.9 every element
        self._media_song = None            # (title, artist) on the card – a new song fades in
        self._media_prev = None            # render arguments of the card as drawn last (1.8.1: the old song of a change)
        self._media_trans = None           # media.Transition while a song change cross-fades
        self._media_anim_job = None        # timer of its frames
        self._media_box = None             # (x, y, w, h) of the music card on screen
        self._hud_pending = ""             # "above"/"beside": rendered, placed once the map's place is known
        self._sysrec = None                # readings of the open round (tab Statistik → System)

    def _sources_start(self):
        """The system values and the music are read – FSC-0081: with "Minimal" neither has a thread."""
        self.sysmon, self.media = sysinfo.SysMonitor(), media.MediaWatcher()
        if not scope.minimal(self.settings):
            self.sysmon.start()
            self.media.start()

    def _hud_windows(self):
        self.hud = make_hud()
        if self.hud is not None:
            self.hud.on_moved = lambda x, y: self.events.put(("call", self._hud_dragged, (x, y)))   # see app.py
            self.hud.on_reset = lambda: self.events.put(("call", self._el_reset, ("hud",)))   # 1.44.1
            self.hud.on_menu = lambda: self.events.put(("call", self._game_menu, ("hud",)))   # 1.46.2
            self._edit_comfort("hud", self.hud)               # 1.45.1
            self.hud.edit_label = _("SYSTEMWERTE")        # 1.44.1: "· HEUTE" – "today" has its own window
        self.media_win = make_hud("Fog Scout Musik")     # 1.64: the music card, a window of its own
        if self.media_win is not None:
            self.media_win.on_moved = lambda x, y: self.events.put(("call", self._media_dragged, (x, y)))
            self.media_win.on_reset = lambda: self.events.put(("call", self._el_reset, ("music",)))   # 1.44.1
            self.media_win.on_menu = lambda: self.events.put(("call", self._game_menu, ("music",)))   # 1.46.2
            self._edit_comfort("music", self.media_win)               # 1.45.1
            self.media_win.edit_label = _("MUSIK")
        self.today_win = make_hud("Fog Scout Heute")     # 1.2.6: "today", a card of its own
        if self.today_win is not None:
            self.today_win.on_moved = lambda x, y: self.events.put(("call", self._today_dragged, (x, y)))
            self.today_win.on_reset = lambda: self.events.put(("call", self._el_reset, ("today",)))   # 1.44.1
            self.today_win.on_menu = lambda: self.events.put(("call", self._game_menu, ("today",)))   # 1.46.2
            self._edit_comfort("today", self.today_win)               # 1.45.1
            self.today_win.edit_label = _("HEUTE")

    # ---------------------------------------------------------- overlay style (1.3)
    def _skin(self) -> str:
        """The overlay style of the cards (settings overlay.style): classic | glass | chips | line."""
        style = self.settings["overlay"].get("style", "classic")
        return style if style in skin.STYLES else "classic"

    def _skin_accent(self) -> str:
        """The window theme's accent (dark palette – the overlay sits on dark bars) for the modern styles. 1.55.6
        (audit P1): kept until the theme changes (qt_theme.look_key) – the overlay tick asked several times a tick and
        every call built the whole palette."""
        key = qt_theme.look_key()
        memo = self.__dict__.get("_accent_memo")
        if memo is not None and memo[0] == key:
            return memo[1]
        try:
            accent = str(qt_theme.colours(True)["accent"])
        except Exception:
            return "#c9a227"
        self._accent_memo = (key, accent)
        return accent

    def _hwinfo_check(self, now: float, snap=None):
        """1.8.86 (user: "why are so many fields empty?" – rounds without CPU values in the statistics): once per
        DBD start, after the monitor ran HWINFO_WAIT_S without ever seeing HWiNFO, one log line names the values
        that will be missing. Reset when DBD is gone, so the next start may say it again."""
        snap = self.sysmon.snapshot if snap is None else snap
        if not self.sysmon.active or self.game is None:
            self._hwinfo_since, self._hwinfo_told = None, False
            return
        if snap.hwinfo or self.sysmon.hwinfo_seen or now - snap.t > 3:
            return                                           # HWiNFO is there, or the monitor delivers nothing yet
        since = getattr(self, "_hwinfo_since", None)
        if since is None:
            self._hwinfo_since, self._hwinfo_told = now, False
        elif not getattr(self, "_hwinfo_told", False) and now - since >= HWINFO_WAIT_S:
            self._hwinfo_told = True
            self._log(_("Systemwerte: HWiNFO läuft nicht – CPU-Temperatur, CPU-Leistung und FPS fehlen in "
                        "dieser Runde."), "System")

    def _sys_now(self) -> tuple:
        """(the readings of now, the fields with a place – sysinfo.Places), the same for the card, the charts and the
        preview."""
        return self._sys_places.view(self.sysmon.snapshot, (self._hist or {}).get("t"))

    def _sys_show(self) -> tuple:
        """_sys_now, or made-up values while nothing is read (preview, "Overlay testen") – those of HWiNFO only
        when it runs."""
        if time.time() - self.sysmon.snapshot.t < 3:
            return self._sys_now()
        from .preview import sample_snapshot
        snap = sample_snapshot(self.sysmon.hwinfo_seen or sysinfo.hwinfo_shares())
        return snap, sysinfo.fields_of(snap)

    def _hud_content(self, snap, fields) -> tuple:
        """(text rows, fields of the view) of the system values; no rows: there is nothing to show."""
        boxes = self.settings["overlay"].get("hud_rows")
        view, fields = self._hud_view(), sysview.shown(fields, boxes)
        if view == "rows":
            return sysinfo.hud_rows(snap, boxes, fields), fields
        return ([[(_("SYSTEMWERTE"), sysinfo.DIM)]] if sysview.size(view, 240, fields)[1] else []), fields

    def _hud_place(self, gx, gy, gw, gh, show: bool):
        """Show/hide the system values; returns (side, height) when they take the top of a bar."""
        side = self._hud_side()
        sys_on = side != "off"
        self._media_ctx = (gx, gy, gw, gh, show)            # "today" and the music card are placed after the map
        on = sys_on and self.hud is not None
        from .charts import needs_system                   # 1.57.73: a chart of the system values needs them too
        self.sysmon.active = self.game is not None and (sys_on and self.hud is not None or (
            needs_system(self.settings["overlay"]) and getattr(self, "charts_win", None) is not None))
        bar = layout.bar_width(gw, gh)
        snap = self.sysmon.snapshot
        self._hwinfo_check(time.time(), snap)
        if self._hist is not None and self._sysrec is not None and sys_on and time.time() - snap.t < 3:
            self._sysrec.add(snap)
        forced = getattr(self, "_forced", False)            # "Overlay testen" (1.2.8): every element, sample values
        rows = []
        if on:
            snap, fields = self._sys_show() if forced else self._sys_now()
            rows, fields = self._hud_content(snap, fields)
            self._hud_shown = snap, fields                  # 1.57.75: what a picture view (sysview) draws
        if on and self._hud_view() == "curves":
            self._charts_sys.add(self.sysmon.snapshot)      # the last ten minutes of readings (charts.SystemHistory)
        # 1.64.1: always draggable while moving, like the music – not while the preview is used (_arranging_here)
        editing = on and self.overlay.editing and not getattr(self, "_arrange_here", False)
        if self.hud is not None:
            self.hud.set_editing(editing and not self._el_locked("hud"))      # 1.46: locked = click-through
        if editing and not rows:
            rows = [[(_("SYSTEMWERTE"), sysinfo.DIM)]]          # something to drag before the first reading
        vb = None if self._stage_live() else layout.vbars(self.worker.vbars, gw, gh, time.time())   # narrow window
        top = side == "top"                                 # FSC-0089: the flat bar at the picture's top edge
        own = side == "custom" and not vb                   # own place: needs no black bar (over the game)
        follow = side == "above" and not vb                 # right above the map, wherever it is
        beside = side == "above" and bool(vb)               # narrow window: right of the map in the bottom bar
        self._hud_pending = ""
        fade = bool(self.settings["overlay"].get("fade", True)) and not editing
        if not (on and (show or editing) and rows and (bar >= layout.MIN_BAR or vb or own or follow or top)
                and (self.game is not None or editing or forced)):
            if self.hud is not None:
                self._fade_hide("hud", fade)
            self.worker.hud_rect = None
            return None
        o = self.settings["overlay"]
        margin = int(gh * o["margin"])
        avail_w, avail_h = (gw / 2 - 2 * margin, vb[1 if beside else 0] - 2 * margin) if vb else \
            (layout.max_width(bar, margin) if bar >= layout.MIN_BAR else gw / 3, gh)
        flat = self._hud_view() == "bar"
        if flat:
            avail_w = gw - 2 * margin
        self.hud.opacity = o.get("hud_opacity", o["opacity"])
        hh = int(gh * hud_scale(o))
        look = ("backdrop",) if o.get("hud_backdrop", False) else ()
        style = dict(skin=self._skin(), accent=self._skin_accent(), title=_("SYSTEM"))     # 1.3
        w, h = self._hud_render(rows, hh, look, style)
        f = layout.fit_scale(w, h, avail_w, avail_h)
        hh2 = hh
        if f < 1:                                           # narrow bar / low bar: smaller text
            hh2 = max(200, int(hh * f))
            w, h = self._hud_render(rows, hh2, look, style)
        labels = tuple(r[0][0] for r in rows if r)
        self._hud_steady, sw = layout.steady_width(getattr(self, "_hud_steady", None), (side, hh, labels), w)
        col = 0 if flat else self._column_min_w("hud", sw, avail_w)     # 1.8.29: as wide as the other cards in its bar
        if max(sw, col) > w:
            w, h = self._hud_render(rows, hh2, look, style, min_w=int(max(sw, col)))
            sw = max(sw, w)
        if follow or beside:                                # shown by _hud_follow_map() after the map
            self._hud_pending = "beside" if beside else "above"
            return ("above", h) if follow else None
        if own:
            fx, fy = self.settings.get("sysinfo_pos") or (1.0, 0.0)
            x, y = gx + fx * max(0, gw - sw), gy + fy * max(0, gh - h)
        elif top:
            x, y = gx + (gw - w) / 2, gy + margin
        else:                                               # own place in the narrow window: the bar above
            x, y = layout.hud_x("left" if side == "left" else "right", gx, gw, margin, sw, 0 if vb else bar,
                                o.get("bar_align", "centre")), gy + margin
        if not vb:                                          # 1.8.14: between the limiter lines of its bar (1.45:
            lines = self._bands(gx, gy, gw, gh)             # an own place only between lines switched on)
            y = layout.clamp_box((x, y, sw, h), (gx, gy, gw, gh), layout.own_bands(o, lines) if own else lines)[1]
        self._fade_show("hud", fade)
        self.worker.hud_rect = self._el_show("hud", self.hud, x, y, (w, h))
        self._hud_box = (int(x), self.worker.hud_rect[1], sw, h)    # steady box: the music card centres below it
        return None if vb or own or top else (side, h)   # only at the top of a side bar does the map move below it

    def _hud_view(self) -> str:
        """1.57.75: how the system values are drawn – "rows" (text rows, as before) or a sysview picture."""
        view = self.settings["overlay"].get("hud_view", "rows")
        return view if view in sysview.VIEWS else "rows"

    def _hud_side(self) -> str:
        """Where the system values stand: the setting – FSC-0089: the flat bar has its place at the top of the picture
        ("top") unless it was put somewhere by hand; the setting stays for the other views."""
        side = self.settings.get("sysinfo", "off")
        if side not in HUD_SHOWN:
            return "off"
        return "top" if side != "custom" and self._hud_view() == "bar" else side

    def _hud_render(self, rows, height, look, style, min_w: int = 0):
        """The system values into their window at ``height`` (the size setting in px): the text rows, or the view
        picked (sysview: Kurven / Messleisten / Zwei Zeilen – one size for a height and its fields, drawn again only when a value
        shown, the size or the look changed). Returns (w, h)."""
        view = self._hud_view()
        snap, fields = getattr(self, "_hud_shown", None) or self._sys_now()
        if view == "rows" or not sysview.size(view, 240, fields)[1]:       # moving with nothing read yet: the name
            return self.hud.render(rows, height, look=look, min_w=min_w, **style)
        forced = getattr(self, "_forced", False) or self.overlay.editing
        hist = None
        if view == "curves":
            hist = self._charts_sys if len(self._charts_sys.rows) >= 2 or not forced else sysview.sample_history()
        width = max(int(height * sysview.WIDTH), 0 if view == "bar" else int(min_w))
        backdrop = True                                    # these views need their dark area to be read
        key = ("sysview", width, *sysview.look_key(view, snap, fields), len(hist.rows) if hist is not None else 0,
               hist.rows[-1][0] if hist is not None and hist.rows else 0, self.hud.editing, style.get("accent"))
        if key != getattr(self.hud, "_key", None):
            from .overlay_render import add_border
            from .skin import accent_rgba
            pic = sysview.draw(view, snap, hist, width, backdrop, accent_rgba(style.get("accent")), fields)
            if self.hud.editing:
                pic = add_border(pic, self.hud.edit_label)
            self.hud.set_picture(pic, key)
        return self.hud.size

    def _today_rows(self, now: float) -> list:
        """Block "today" below the system values (1.62, user: the black bars are big): rounds and play time,
        average kills / escaped from the stats page, the clock. Recomputed once a minute and when the mode
        (normal / farming, 1.8.57) changes."""
        cache = getattr(self, "_today_cache", None)
        j = self._joined()
        last = getattr(self, "_today_last", None)
        if last is None or last[0] is not j:              # the latest round, once per joined history
            self._today_last = last = (j, max(history.own(j.rounds), key=lambda r: r.t, default=None))
        mode = today_mode(self._hist, self._queue, last[1], bool(self.settings.get("farming_crossplay", True)))
        streak = bool(self.settings["overlay"].get("today_streak", False))
        if cache is None or cache[0] is not j or cache[1] != int(now // 60) or cache[3] != (mode, streak):
            self._today_cache = cache = (j, int(now // 60), today_rows(j, now, mode, streak), (mode, streak))
        return cache[2] + [[(_("UHR "), sysinfo.DIM), (time.strftime("%H:%M", time.localtime(now)), sysinfo.WHITE)]]

    def _cards_measure(self) -> dict:
        """Render "today" and the music card for this tick (hidden when they have nothing to show) and remember
        their sizes – {name: (w, h) or None}; placed afterwards by _cards_place (1.2.11)."""
        self._card_sizes = {"today": self._today_card(), "music": self._media_card(),
                            "charts": self._charts_card(),                  # 1.57.73
                            "timers": self._timers_card()}                  # 1.57.116
        return self._card_sizes

    def _cards_place(self, free_only: bool = False):
        """"Today" and the music card, each below the system values / another card / in the bar / at its own place
        (1.2.7: stacking in order) – the geometry comes from layout.place_cards, shared with the preview.
        ``free_only``: only the cards that do not hang on the system values (those follow the map later)."""
        o = self.settings["overlay"]
        sizes = dict(self._cards_measure())
        spots = {"today": o.get("today_pos", "below"), "music": o.get("media_pos", "below"),
                 "charts": o.get("charts_pos", "under_music"), "timers": o.get("timers_pos", "under_today")}
        if free_only:
            for name in sizes:
                if layout.hangs_on_hud(name, spots):
                    sizes[name] = None
                    setattr(self.worker, f"{'media' if name == 'music' else name}_rect", None)
        gx, gy, gw, gh, _show = self._media_ctx or (0, 0, 0, 0, False)
        hud = self.worker.hud_rect if self.hud is not None and self.hud.shown else None
        box = getattr(self, "_hud_box", None)
        if hud and box and box[:2] == hud[:2]:
            hud = box                                       # by its widest width: no wobble when values change
        if self._hud_side() == "top":                       # FSC-0089: nothing hangs below the flat bar
            hud = None
        cards = {"today": (sizes["today"], o.get("today_pos", "below"), o.get("today_xy")),
                 "music": (sizes["music"], o.get("media_pos", "below"), o.get("media_xy")),
                 "charts": (sizes["charts"], o.get("charts_pos", "under_music"), o.get("charts_xy")),   # 1.57.73
                 "timers": (sizes["timers"], o.get("timers_pos", "under_today"), o.get("timers_xy"))}   # 1.57.116
        placed = layout.place_cards((gx, gy, gw, gh), cards, hud, int(gh * o["margin"]),
                                    o.get("bar_align", "centre"), layout.stack_gap(o, gh),
                                    up=self.settings.get("sysinfo") == "above" and hud is not None
                                    and bool(self._last_place) and hud[1] < self._last_place[1],
                                    below_box=getattr(self, "_map_block", None) or self._last_place,
                                    bands=self._bands(gx, gy, gw, gh),
                                    own_lines=layout.own_bands(o, self._bands(gx, gy, gw, gh)))   # 1.45
        self._today_box = placed.get("today")
        if "today" in placed:
            self._fade_show("today", bool(o.get("fade", True)) and not self.overlay.editing)
            x, y, w, h = placed["today"]
            self.worker.today_rect = self._today_box = self._el_show("today", self.today_win, x, y, (w, h))
        if "music" in placed:
            self._fade_show("music", bool(o.get("media_fade", True)) and not self.overlay.editing,
                            restart=getattr(self, "_media_restart", False))
            self._media_restart = False
            x, y, w, h = placed["music"]
            self.worker.media_rect = self._media_box = self._el_show("music", self.media_win, x, y, (w, h))
        else:
            self._media_box = None
        if "charts" in placed:                                                    # 1.57.73
            self._fade_show("charts", bool(o.get("fade", True)) and not self.overlay.editing)
            x, y, w, h = placed["charts"]
            self.worker.charts_rect = self._charts_box = self._el_show("charts", self.charts_win, x, y, (w, h))
        if "timers" in placed:                                                    # 1.57.116
            self._fade_show("timers", bool(o.get("fade", True)) and not self.overlay.editing)
            x, y, w, h = placed["timers"]
            self.worker.timers_rect = self._timers_box = self._el_show("timers", self.timers_win, x, y, (w, h))

    def _today_card(self):
        """"Today" (1.2.6, user: "unter dem GPU/CPU-Zähler macht keinen Sinn"): a card of its own like the music.
        Rendered for this tick; returns its size, or None (then hidden) – placed by _cards_place."""
        o = self.settings["overlay"]
        win = self.today_win
        on = bool(o.get("show_today", True)) and win is not None
        ctx = self._media_ctx
        if win is None:
            return None
        editing = on and self.overlay.editing
        win.set_editing(editing and not self._el_locked("today"))         # 1.46: locked = click-through
        spot = o.get("today_pos", "below")
        gx, gy, gw, gh, show = ctx or (0, 0, 0, 0, False)
        bar = layout.bar_width(gw, gh) if gh else 0
        forced = getattr(self, "_forced", False)
        fade = bool(o.get("fade", True)) and not editing
        possible = bool(ctx and (show or editing) and (self.game is not None or editing or forced)
                        and (bar >= layout.MIN_BAR or spot == "custom" or editing))
        rows = self._today_rows(time.time()) if on and possible else []   # 1.38.23 (PERF-11): not every tick with
        if not rows:                                                       # DBD closed – it was computed before the test
            self._fade_hide("today", fade)
            self.worker.today_rect = None
            self._today_box = None
            return None
        margin = int(gh * o["margin"])
        win.opacity = o.get("today_opacity", o["opacity"])
        look = ("backdrop",) if o.get("today_backdrop", False) else ()
        height = int(gh * today_scale(o))
        style = dict(skin=self._skin(), accent=self._skin_accent())                        # 1.3
        w, h = win.render(rows, height, look=look, **style)
        avail = layout.max_width(bar, margin) if bar >= layout.MIN_BAR and spot != "custom" else gw / 3
        if w > avail:                                       # never wider than the black bar
            height = max(200, int(height * avail / w))
            w, h = win.render(rows, height, look=look, **style)
        labels = tuple(r[0][0] for r in rows if r)
        sw = self._steady_width("today", (style["skin"], height, look, labels, int(avail), editing), w)
        sw = max(sw, self._column_min_w("today", sw, avail))   # 1.8.29: and as wide as the other cards in its bar
        if sw > w:                                          # 1.8.28: as wide as it ever was with these rows
            w, h = win.render(rows, height, look=look, min_w=sw, **style)
        return (w, h)

    def _steady_width(self, name, key, w: int) -> int:
        """The widest width this element had for the same ``key`` (layout.steady_width; 1.8.28, user: nothing
        may move when a value gets longer or shorter) – the card is drawn again at it when it came out narrower."""
        steady = getattr(self, "_steady", None)
        if steady is None:
            steady = self._steady = {}
        steady[name], sw = layout.steady_width(steady.get(name), key, int(w))
        return sw

    CARDS = ("hud", "today", "music")               # the cards that share a width in a bar (1.8.29)

    def _column_min_w(self, name, w: int, avail) -> int:
        """1.8.29 (user: "rechts sind die Felder nicht untereinander"): the width the other cards in the same
        black bar had last tick (layout.column_widths, computed in _el_resolve from the natural widths) – the
        card is drawn at it, so System values, "today" and music make one column. ``w`` = this card's steady
        width (1.8.30: not the momentary one – a song change must not shrink the column); never wider than
        ``avail``."""
        nat = getattr(self, "_col_nat", None)
        if nat is None:
            nat = self._col_nat = {}
        nat[name] = int(w)
        if not self.settings["overlay"].get("cards_same_width", True):
            return 0
        col = getattr(self, "_col_min", {}).get(name, 0)
        return int(min(col, avail)) if avail else int(col)

    def _today_dragged(self, x, y):
        """"Today" dropped somewhere (edit mode): from now on its own place there."""
        self._layout_mark()
        gx, gy, gw, gh = self._game_rect()
        self._today_own_place(*layout.media_own(gw, gh, self.today_win.size, x - gx, y - gy))

    def _today_own_place(self, fx, fy):
        """"Today" dragged in the preview or the game: its own place (its centre) from now on."""
        o = self.settings["overlay"]
        o["today_xy"], o["today_pos"] = [fx, fy], "custom"
        if hasattr(self, "today_pos_var"):
            self.today_pos_var.set(_(dict(TODAY_SPOTS)["custom"]))
        self._el_dropped("today")                    # 1.44.1: stays where it was put
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _own_presets(self) -> dict:
        """1.57.42: {name: layout} of the user's own presets (settings ``own_presets``)."""
        own = self.settings.get("own_presets") or {}
        return own if isinstance(own, dict) else {}

    @staticmethod
    def _own_label(name: str) -> str:
        return _("Eigene: {name}", name=name)

    def _preset_values(self) -> list:
        """The list of the box "Vorlage": the program's presets, then the user's own (1.57.42)."""
        return [_(t) for _k, t in PRESET_LABELS] + [self._own_label(n) for n in sorted(self._own_presets())]

    def _preset_list_sync(self, pick: str | None = None) -> None:
        box = getattr(self, "preset_cb", None)
        if box is not None:
            box.configure(values=self._preset_values())
        if pick is not None:
            self.preset_var.set(pick)
        self._preset_picked()

    def _own_picked(self) -> str | None:
        """The name of the own preset picked in the box "Vorlage" – None for one of the program's."""
        return {self._own_label(n): n for n in self._own_presets()}.get(self.preset_var.get())

    def _preset_picked(self):
        """FSC-0082: "Speichern" only for an own preset – the program's presets are never written."""
        btn = getattr(self, "preset_save_btn", None)
        if btn is not None:
            btn.state(["!disabled"] if self._own_picked() is not None else ["disabled"])

    def _preset_save(self):
        """FSC-0082 (user: "man versteht nicht ganz, wann ein Preset gespeichert wird – es soll einen Speicherknopf
        geben"): the layout in use into the own preset picked in the box "Vorlage" – after a question, it replaces
        what the preset held."""
        name = self._own_picked()
        if name is None:
            self._inform(_("Eigene Vorlagen"), _("Wähle oben unter „Vorlage“ eine eigene Vorlage aus."))
            return
        self._own_preset_replace(name)

    def _own_preset_replace(self, name):
        """Ask, then write the layout in use over the own preset ``name`` (the button "Speichern", or "Als neue
        Vorlage speichern" with a name that is taken)."""
        if name not in self._own_presets():                 # deleted while the question was open
            return
        if not self._ask(_("Vorlage speichern"),
                         _("Die Vorlage „{name}“ mit der jetzigen Anordnung überschreiben? Was sie bisher enthielt, "
                           "geht verloren.", name=name),
                         lambda: self._own_preset_replace(name), ok_text=_("Überschreiben"), danger=True):
            return
        self._own_preset_write(name)

    def _own_preset_write(self, name):
        from . import layoutmem
        own = dict(self._own_presets())
        own[name] = layoutmem.snapshot(self.settings.data)
        self.settings.set("own_presets", own)
        self._preset_remember("own:" + name)
        self._save_soon()
        self._preset_list_sync(self._own_label(name))
        self._log(_("Vorlage „{name}“ gespeichert.", name=name), "Overlay")

    def _own_preset_save(self):
        """1.57.42 (user: "Kannst du mir Preset möglichkeiten geben? … 1920x1080 oder meine normale Grösse" –
        "Gerne"): the layout in use (place and size of every element, as kept per window size) under a name of the
        user's choice. FSC-0082: a name that is taken replaces that preset only after the same question as
        "Speichern"."""
        name = " ".join((self.own_preset_var.get() or "").split())[:40]
        if not name:
            self._inform(_("Eigene Vorlagen"), _("Gib zuerst einen Namen für die Vorlage ein."))
            return
        if name in self._own_presets():
            self._own_preset_replace(name)
            return
        self._own_preset_write(name)

    def _own_preset_delete(self):
        """1.57.42: the own preset picked in the box "Vorlage" (or named in the field) is removed."""
        own = dict(self._own_presets())
        name = self._own_picked() or " ".join((self.own_preset_var.get() or "").split())
        if name not in own:
            self._inform(_("Eigene Vorlagen"), _("Wähle oben unter „Vorlage“ eine eigene Vorlage aus."))
            return
        del own[name]
        self.settings.set("own_presets", own)
        self._save_soon()
        self._preset_list_sync(_(PRESET_LABELS[0][1]))
        self._log(_("Vorlage „{name}“ gelöscht.", name=name), "Overlay")

    @staticmethod
    def _shipped_layout(key: str):
        """The layout of one of the program's presets (appconst.PRESET_LABELS), None for an unknown key."""
        from . import layoutmem
        from .config import DEFAULTS
        if key == layoutmem.STANDARD:
            return layoutmem.standard_layout(DEFAULTS)
        if key in layoutmem.RES_PRESETS:
            return layoutmem.resolution_layout(key, DEFAULTS)
        return layoutmem.PRESETS.get(key)

    def _preset_apply(self):
        """Button "Vorlage anwenden" (1.2.9): one of layoutmem.PRESETS as a layout change (undo works); 1.57.42: or
        one of the user's own presets."""
        own = self._own_picked()
        if own is not None:
            self._layout_mark()
            self._layout_apply(self._own_presets()[own])
            self._layout_auto = None
            self._preset_remember("own:" + own)
            self._log(_("Vorlage „{name}“ angewendet.", name=own), "Overlay")
            return
        key = dict((_(label), k) for k, label in PRESET_LABELS).get(self.preset_var.get(), "left")
        self._layout_mark()
        self._layout_apply(self._shipped_layout(key))
        self._layout_auto = None                            # picked by hand: no longer what was loaded by itself
        self._preset_remember("std:" + key)
        self._log(_("Vorlage „{name}“ angewendet.", name=self.preset_var.get()), "Overlay")

    # ---- FSC-0082: which preset the layout in use came from, and whether it still is that preset
    def _preset_slot(self) -> str:
        """The key of ``preset_last`` for the layout in use: the DBD window size it belongs to ("" without one or
        with one layout for every size)."""
        key = self.settings.get("layout_key") if self.settings.get("layout_per_size", True) else ""
        return key if isinstance(key, str) else ""

    def _preset_remember(self, ident: str | None, slot: str | None = None):
        """``ident`` ("own:<name>" / "std:<key>") is the preset applied or saved last for this window size."""
        kept = self.settings.get("preset_last")
        kept = dict(kept) if isinstance(kept, dict) else {}
        slot = self._preset_slot() if slot is None else slot
        if ident:
            kept[slot] = ident
        else:
            kept.pop(slot, None)
        self.settings.set("preset_last", kept)
        self._preset_state_due = True

    def _preset_last(self):
        """(name shown, its layout, own preset?) of the preset remembered for the layout in use – None without one
        or when it is gone (deleted, another PC's settings)."""
        kept = self.settings.get("preset_last")
        ident = kept.get(self._preset_slot()) if isinstance(kept, dict) else None
        kind, _sep, key = ident.partition(":") if isinstance(ident, str) else ("", "", "")
        if kind == "own" and isinstance(self._own_presets().get(key), dict):
            return key, self._own_presets()[key], True
        if kind == "std" and key in dict(PRESET_LABELS):
            return _(dict(PRESET_LABELS)[key]), self._shipped_layout(key), False
        return None

    def _preset_show_last(self):
        """At the start the box "Vorlage" shows the preset the layout in use came from – "Speichern" is ready."""
        last = self._preset_last()
        self._preset_list_sync((self._own_label(last[0]) if last[2] else last[0]) if last is not None else None)

    def _preset_state_text(self) -> str:
        """The line below the box "Vorlage": the DBD window size whose layout is in use (and that it was loaded by
        itself), the preset it came from and whether it still is that preset – then the rule."""
        from . import layoutmem
        parts = []
        size = self._preset_slot()
        how = getattr(self, "_layout_auto", None)
        how = how[1] if how and how[0] == size else None
        if size:
            shown = size.replace("x", "×")
            parts.append(_("Layout für {size}, automatisch geladen", size=shown) if how == "loaded"
                         else _("Layout für {size}", size=shown))
        last = self._preset_last()
        if last is None:
            parts.append(_("Keine Vorlage angewendet"))
        else:
            name, snap, own = last
            same = layoutmem.matches(self.settings.data, snap)
            state = (_("gespeichert") if same else _("geändert, nicht gespeichert")) if own else \
                (_("automatisch angewendet") if how == "preset" else _("angewendet")) if same else _("geändert")
            parts.append(_("Vorlage: {name}", name=name))
            parts.append(state)
        return " · ".join(parts) + ". " + _("Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt "
                                            "die jetzige Anordnung hinein.")

    def _preset_state_tick(self):
        """The line anew – only after something was changed (``_save_soon`` asks for it), never every tick."""
        if not getattr(self, "_preset_state_due", True) or not hasattr(self, "preset_state_var"):
            return
        self._preset_state_due = False
        text = self._preset_state_text()
        if text != self.preset_state_var.get():
            self.preset_state_var.set(text)

    def _hud_rows_changed(self):
        """Rows of the system values switched on/off (1.2.8)."""
        self.settings["overlay"]["hud_rows"] = {k: bool(v.get()) for k, v in self.hud_row_vars.items()}
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _bar_align_changed(self):
        self._layout_mark()
        key = dict((_(label), k) for k, label in BAR_ALIGNS).get(self.bar_align_var.get(), "centre")
        self.settings["overlay"]["bar_align"] = key
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _gap_changed(self):
        self._layout_mark()
        self.settings["overlay"]["stack_gap"] = int(round(self.gap_var.get()))
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _limits_changed(self):
        """1.8.14: limiter lines on/off, both bars alike (switched on: the right bar takes the left one's lines)."""
        self._layout_mark()
        o = self.settings["overlay"]
        o["bar_limits_on"] = bool(self.limits_var.get())
        same = bool(self.limits_same_var.get())
        lim = [layout.limit_pair(o.get("bar_limits"), s)[i] for s in layout.LIMIT_SIDES for i in (0, 1)]
        if same and not o.get("bar_limits_same", False):
            lim[2:] = lim[:2]
        o["bar_limits"], o["bar_limits_same"] = lim, same
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _limits_reset(self):
        self._layout_mark()
        o = self.settings["overlay"]
        o["bar_limits"] = [layout.LIMIT_DEFAULT] * 4
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _limit_dragged(self, side, which, y):
        """1.8.14: a limiter line dragged in the preview (edit mode) to ``y`` (screen px from the top of the game)."""
        o = self.settings["overlay"]
        if side not in layout.LIMIT_SIDES:
            return
        self._layout_mark()
        if not o.get("bar_limits_on"):                  # 1.8.15: dragging a faint line switches the limiter on
            o["bar_limits_on"] = True
            self.limits_var.set(True)
        _gx, _gy, _gw, gh = self._game_rect()
        f = y / max(1, gh)
        val = round(min(layout.LIMIT_MAX, max(0.0, f if which == "top" else 1 - f)), 4)
        lim = [layout.limit_pair(o.get("bar_limits"), s)[i] for s in layout.LIMIT_SIDES for i in (0, 1)]
        i = (0 if side == "left" else 2) + (0 if which == "top" else 1)
        lim[i] = val
        if o.get("bar_limits_same", False):
            lim[(i + 2) % 4] = val
        o["bar_limits"] = lim
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _today_spot_changed(self):
        self._layout_mark()
        key = dict((_(label), k) for k, label in TODAY_SPOTS).get(self.today_pos_var.get(), "below")
        self.settings["overlay"]["today_pos"] = key
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _hud_follow_map(self, rect, gx, gy, gw, gh, margin):
        """"Direkt über der Karte": centred right above the map on display (below it when there is no room);
        stays inside the black bar the map is in. In a narrow window (map in the bar below the picture, user:
        "rechts von der Map") right of the map instead, centred in its height."""
        mode, self._hud_pending = self._hud_pending, ""
        if not mode or self.hud is None:
            return
        fade = bool(self.settings["overlay"].get("fade", True)) and not self.overlay.editing
        if rect is None or not self.overlay.shown:
            self._fade_hide("hud", fade)
            self.worker.hud_rect = None
            return
        x, y, w, h = rect
        hw, hh = self.hud.size
        steady = getattr(self, "_hud_steady", None)
        hw = max(hw, steady[1]) if steady else hw            # centred by its widest width: no wobble
        gap = layout.stack_gap(self.settings["overlay"], gh)
        if mode == "beside":
            hx, hy = min(x + w + 3 * gap, gx + gw - gap - hw), y + max(0, (h - hh) // 2)
            self._fade_show("hud", fade)
            self.worker.hud_rect = self._el_show("hud", self.hud, hx, hy, (hw, hh))
            return
        hx = x + (w - hw) / 2
        bar = layout.bar_width(gw, gh)
        lo, hi = gx, gx + gw - hw
        if bar >= layout.MIN_BAR and x < gx + bar:          # map in the left bar: stay in it
            lo, hi = gx + gap, gx + bar - gap - hw
        elif bar >= layout.MIN_BAR and x + w > gx + gw - bar:
            lo, hi = gx + gw - bar + gap, gx + gw - gap - hw
        hx = min(max(hx, lo), max(lo, hi))
        bands = self._bands(gx, gy, gw, gh)                 # 1.8.14: no room above the top line: below the map
        side = layout.box_side((hx, y, hw, hh), (gx, gy, gw, gh)) if bands else None
        top = bands[side][0] if side else gy
        hy = y - gap - hh if y - gap - hh >= top else y + h + gap
        hy = layout.clamp_box((hx, hy, hw, hh), (gx, gy, gw, gh), bands)[1]
        self._fade_show("hud", fade)
        self.worker.hud_rect = self._el_show("hud", self.hud, hx, hy, (hw, hh))

    def _hud_dragged(self, x, y):
        """System values dropped somewhere: remember the place relative to the DBD window (like the map)."""
        self._layout_mark()
        gx, gy, gw, gh = self._game_rect()
        steady = getattr(self, "_hud_steady", None)
        w, h = max(self.hud.size[0], steady[1] if steady else 0), self.hud.size[1]
        self._hud_own_place(round(min(1.0, max(0.0, (x - gx) / max(1, gw - w))), 4),
                            round(min(1.0, max(0.0, (y - gy) / max(1, gh - h))), 4))

    def _media_card(self):
        """The music card (1.64, user: own place, cover, size slider): rendered for this tick; returns its size,
        or None (then hidden) – placed by _cards_place (below the system values or another card, in the bar, or
        at its own place). A new song sets ``_media_restart`` (fades in from nothing)."""
        o = self.settings["overlay"]
        win = self.media_win
        music = bool(o.get("show_media", True)) and win is not None
        self.media.active = music and self.game is not None
        self.media.want_cover = bool(o.get("media_cover", True))
        self.spotify.active = self.media.active and bool(self.settings.get("spotify_on", False))   # 1.8
        ctx = self._media_ctx
        if win is None:
            return None
        editing = music and self.overlay.editing
        win.set_editing(editing and not self._el_locked("music"))         # 1.46: locked = click-through
        now = self.media.now
        if now.kind == "video" and not o.get("media_videos", True):    # 1.8.4: "only music" – a video stays off
            now = media.NowPlaying()
        rows = media.rows(now, time.time(), "", sysinfo.DIM, sysinfo.WHITE) if music else []
        forced = getattr(self, "_forced", False)
        if music and forced and not rows:                   # "Overlay testen" (1.2.8): a sample song
            from .preview import sample_cover
            now = media.NowPlaying("Blinding Lights", "The Weeknd", True, time.time(), position=70.0,
                                   duration=176.0, at=time.time(), cover=sample_cover())
            rows = media.rows(now, time.time(), "", sysinfo.DIM, sysinfo.WHITE)
        if editing and not rows:
            rows = [[(_("MUSIK"), sysinfo.DIM)], [(_("läuft gerade"), sysinfo.DIM)]]   # something to drag
        spot = o.get("media_pos", "below")
        gx, gy, gw, gh, show = ctx or (0, 0, 0, 0, False)
        bar = layout.bar_width(gw, gh) if gh else 0
        fade = bool(o.get("media_fade", True)) and not editing
        if not (ctx and rows and (show or editing) and (self.game is not None or editing or forced)
                and (bar >= layout.MIN_BAR or spot == "custom" or editing)):
            self._fade_hide("music", fade)                  # hidden at the end of the fade
            self._media_song = self._media_prev = self._media_trans = None
            self.worker.media_rect = None
            return None
        margin = int(gh * o["margin"])
        win.opacity = o.get("media_opacity", o["opacity"])
        cover = now.cover if o.get("media_cover", True) and not (editing and not media.playing(now, time.time())) \
            else None
        height = int(gh * max(MEDIA_SCALE[0], min(MEDIA_SCALE[1], o.get("media_scale", 1.0) * 100)) / 100)
        prog = media.progress(now, time.time()) if o.get("media_progress", True) and media.playing(now, time.time()) \
            else None
        look = media.look(o)
        up = self._upnext(now, sample=forced)                                              # 1.8
        kw = dict(rows=rows, height=height, cover=cover, style=o.get("media_style", "big"), progress=prog,
                  look=look, skin=self._skin(), accent=self._skin_accent(), upnext=up,
                  upnext_pos=o.get("media_next_pos", "below"))
        song = (now.title, now.artist)
        changed = self._media_song is not None and song != self._media_song
        if changed:
            self.spotify.kick(now.title, now.artist)        # 1.8: the queue moved on with the song
            prev_items = (self._media_prev or {}).get("upnext") or ("", ())
            leaving = prev_items[1][0] if prev_items[1] and spotify.same_title(prev_items[1][0][0], now.title) \
                else None
            # 1.8.1 (user: "smoother … die Liste rutscht hoch"): the old card cross-fades into the new one and
            # the queue rows slide up, instead of the whole card fading in from nothing
            if fade and win.shown and self._media_prev is not None:
                self._media_trans = media.Transition(dict(self._media_prev), leaving, time.monotonic())
        self._media_restart = not win.shown or (changed and self._media_trans is None)
        self._media_song = song
        avail = layout.max_width(bar, margin) if bar >= layout.MIN_BAR and spot != "custom" else gw / 3
        w, h = self._media_render(win, kw, avail)
        self._media_prev = kw
        return (w, h)

    def _media_render(self, win, kw: dict, avail: float):
        """Draw the music card – during a song change (``_media_trans``) the cross-fade frame, else the card;
        never wider than ``avail`` and (1.8.28) never narrower than it was for the same layout: a shorter title
        or queue is drawn at the steady width, nothing moves."""
        from .overlay_render import music_fit_height, music_full_width
        kw.pop("min_w", None), kw.pop("min_h", None)       # the natural size first
        asked = kw.get("height")                            # (before the bar's fit: that depends on the title)
        up = kw.get("upnext")
        queue = (str(up[0]), len(up[1])) if up and up[1] else None
        shape = (bool(self.settings["overlay"].get("media_cover", True)), kw.get("style"), bool(kw.get("progress")),
                 tuple(sorted(kw.get("look") or ())), kw.get("skin"), kw.get("accent"), queue, kw.get("upnext_pos"))
        kw["height"] = music_fit_height(int(asked), avail, *shape)   # 1.50.3: one size for every song
        w, h = self._media_draw(win, kw, avail)
        # 1.8.30 (user: "wenn Spotify den Song wechselt, werden die Felder kurz kleiner und wieder normal"): the key
        # leaves out what comes and goes with a song change (cover, queue, title) – the card keeps its size and
        # gets smaller only when the smaller content lasts (layout.steady_box)
        key = (kw.get("skin"), kw.get("style"), asked, kw.get("look"), kw.get("upnext_pos"), int(avail),
               bool(win.editing))
        st = getattr(self, "_music_steady", None)
        self._music_steady, sw, sh = layout.steady_box(st, key, w, h, time.monotonic())
        # 1.50.3 (user: "nicht alle Lieder sind gleich breit … immer eine fixe Grösse"): every song at the card's
        # fixed width (music_full_width: modern = skin.MUSIC_W, classic = its longest title's) – never wider than
        # the bar; a line that still came out wider is kept for good (_steady_width), never narrower again
        full = music_full_width(int(kw["height"]), *shape)
        sw = self._steady_width("music", key + (queue,), max(sw, min(int(full), int(avail))))
        sw = max(sw, self._column_min_w("music", sw, avail))
        if sw > w or sh > h:
            kw["min_w"], kw["min_h"] = sw, sh
            if self._media_trans is not None:
                self._media_trans.old["min_w"], self._media_trans.old["min_h"] = sw, sh
            w, h = self._media_draw(win, kw, avail)
        return w, h

    def _media_draw(self, win, kw: dict, avail: float):
        trans = self._media_trans
        if trans is not None and not trans.done(time.monotonic()):
            w, h = self._media_frame(win, kw, trans)
            if w > avail:                                   # both songs smaller, by the same factor
                f = max(200, int(kw["height"] * avail / w)) / kw["height"]
                kw["height"] = max(200, int(kw["height"] * f))
                trans.old["height"] = max(200, int(trans.old["height"] * f))
                w, h = self._media_frame(win, kw, trans)
            if self._media_anim_job is None:
                self._media_anim_job = self.root.after(media.Transition.STEP_MS, self._media_anim_tick)
            return w, h
        self._media_trans = None
        w, h = win.render(**kw)
        for _step in range(3):                              # never wider than the black bar (1.50.3: again when one
            if w <= avail or kw["height"] <= 200:           # step was not enough – the queue beside the card does
                break                                       # not shrink in proportion)
            kw["height"] = max(200, int(kw["height"] * avail / w))
            w, h = win.render(**kw)
        return w, h

    def _media_frame(self, win, kw: dict, trans):
        """One frame of the song change: the new card with the queue rows sliding (``anim``) blended over the old."""
        t = trans.progress(time.monotonic())
        new = dict(kw)
        if trans.leaving and new.get("upnext"):
            new["anim"] = (trans.leaving, t)
        old = dict(trans.old, upnext=new.get("upnext"), upnext_pos=new.get("upnext_pos"), anim=new.get("anim"))
        return win.render_blend(old, new, t)      # same list on both: only cover and text cross-fade

    def _media_anim_tick(self):
        """Frames of the song change between the 4-per-second ticks (STEP_MS); the last one draws the final card."""
        self._media_anim_job = None
        win, trans, kw, box = self.media_win, self._media_trans, self._media_prev, self._media_box
        if win is None or trans is None or kw is None or not win.shown:
            self._media_trans = None
            return
        try:
            if trans.done(time.monotonic()):
                self._media_trans = None
                win.render(**kw)
            else:
                self._media_frame(win, kw, trans)
                self._media_anim_job = self.root.after(media.Transition.STEP_MS, self._media_anim_tick)
            if box:
                win.show_at(box[0], box[1])
        except Exception as e:                              # a drawing error must not kill the ticks
            log.warning("Musikkarte: Übergang abgebrochen (%s)", e)
            self._media_trans = None

    # ---- fading (1.2.4 the music card, 1.2.9 map, system values and "today" too): media.Fader per window
    def _fade_win(self, name):
        attr = {"map": "overlay", "hud": "hud", "today": "today_win", "music": "media_win", "info": "info_win",
                "inputs": "inputs_win", "loadouts": "loadouts_win", "charts": "charts_win", "timers": "timers_win",
                "duel": "duel_win"}[name]
        return getattr(self, attr, None)

    # 1.55.6 (audit B6): the worker's rectangle of each window – the App clears it the moment a window should go, but
    # a fading window stays on the screen for Fader.OUT_S; until _fade_tick hides it, it is blacked out from here
    FADE_RECTS = {"map": "overlay_rect", "hud": "hud_rect", "today": "today_rect", "music": "media_rect",
                  "info": "info_rect", "inputs": "inputs_rect", "loadouts": "loadouts_rect", "charts": "charts_rect",
                  "timers": "timers_rect", "duel": "duel_rect"}

    def _fade_mask(self, name, rect=None):
        """Keep ``rect`` blacked out while ``name`` fades out (None: no longer – hidden or shown again)."""
        masks = self.__dict__.setdefault("_fade_masks", {})
        if rect:
            masks[name] = tuple(rect)
        elif masks.pop(name, None) is None:
            return
        worker = getattr(self, "worker", None)
        if worker is not None:
            worker.fade_rects = tuple(masks.values())

    def _fade_state(self, name):
        st = self._fades.get(name)
        if st is None:
            st = self._fades[name] = [media.Fader(), None]
        return st

    def _fade_to(self, name, target, start=None):
        st = self._fade_state(name)
        st[0].go(target, time.monotonic(), start)
        self._fade_mask(name, getattr(getattr(self, "worker", None), self.FADE_RECTS[name], None)
                        if target == 0 else None)
        self._fade_win(name).set_fade(st[0].value)
        if st[1] is None:
            st[1] = self.root.after(st[0].STEP_MS, lambda: self._fade_tick(name))

    def _fade_tick(self, name):
        st = self._fade_state(name)
        st[1] = None
        win = self._fade_win(name)
        if win is None:
            return
        done = st[0].step(time.monotonic())
        win.set_fade(st[0].value)
        if not done:
            st[1] = self.root.after(st[0].STEP_MS, lambda: self._fade_tick(name))
        elif st[0].target == 0:
            win.hide()
            win.set_fade(1.0)
            self._fade_mask(name)

    def _fade_stop(self, name):
        """No fading: cancel a running one, full opacity."""
        st = self._fade_state(name)
        if st[1] is not None:
            self.root.after_cancel(st[1])
            st[1] = None
        st[0].go(1, time.monotonic(), 1.0)
        self._fade_mask(name)
        win = self._fade_win(name)
        if win is not None:
            win.set_fade(1.0)

    def _fade_show(self, name, on: bool, restart: bool = False):
        """Right before ``show_at``: a window that appears (or ``restart``: new content) fades in from nothing,
        one caught while fading out comes back from where it is; ``on`` False = no fading at all."""
        win = self._fade_win(name)
        if win is None:
            return
        if not on:
            self._fade_stop(name)
        elif not win.shown or restart:
            self._fade_to(name, 1, start=0.0)
        elif self._fade_state(name)[0].target != 1:
            self._fade_to(name, 1)

    def _fade_hide(self, name, on: bool):
        """Hide the window – fading out when ``on`` and it is shown (hidden at the end of the fade)."""
        win = self._fade_win(name)
        if win is None:
            return
        if on and win.shown:
            if self._fade_state(name)[0].target != 0:
                self._fade_to(name, 0)
        else:
            self._fade_stop(name)
            win.hide()

    def _bands(self, gx, gy, gw, gh):
        """1.8.14: the room between the limiter lines of each black bar, or None (off / no side bars)."""
        o = self.settings["overlay"]
        return layout.bar_bands(o, (gx, gy, gw, gh), int(gh * o.get("margin", 0.012))) if gh else None

    # ---- 1.8.25 (user: "alle UI-Elemente beachten, damit es immer sauber aussieht" + Discord's overlay): no element
    # lies on another, on the map or on a keep-out area – placed as usual, then moved up/down where they collide
    ELEMENT_WINDOWS = (("hud", "hud", "hud_rect"), ("text", "info_win", "info_rect"),
                       ("today", "today_win", "today_rect"), ("music", "media_win", "media_rect"),
                       ("inputs", "inputs_win", "inputs_rect"),                                  # 1.39
                       ("loadouts", "loadouts_win", "loadouts_rect"),                            # 1.57
                       ("charts", "charts_win", "charts_rect"),                                  # 1.57.73
                       ("timers", "timers_win", "timers_rect"),                                  # 1.57.116
                       ("duel", "duel_win", "duel_rect"))                                        # 1.57.125

    def _el_show(self, name, win, x, y, size):
        """Show an element where its placement put it, moved by what the last check gave it (no back and forth
        between two places every tick); returns its box on screen. (1.8.25–1.8.27 passed the cards' boxes as
        four values here – a TypeError that hid the map, "today" and the music as soon as a card was placed;
        only on Windows, where these windows exist. Test: test_every_element_is_placed_with_real_windows.)"""
        if not hasattr(self, "_el_orig"):
            self._el_orig, self._el_shift = {}, {}
        box = (int(x), int(y), int(size[0]), int(size[1]))
        self._el_orig[name] = box
        dx, dy = self._el_shift.get(name, (0, 0))
        win.show_at(box[0] + dx, box[1] + dy)             # a dragged window keeps its place (HudWindow.dragging)
        return (box[0] + dx, box[1] + dy, box[2], box[3])

    def _el_dropped(self, name):
        """1.44.1: an element was put somewhere by hand (game or preview) – it keeps that place: the last check's
        move is forgotten and it comes first when elements collide (the others move, the latest drop stays)."""
        if hasattr(self, "_el_shift"):
            self._el_shift.pop(name, None)
        order = getattr(self, "_drop_order", [])
        self._drop_order = [name] + [n for n in order if n != name]

    def _el_priority(self, boxes):
        """``boxes`` [(name, box)] in the order layout.resolve keeps them: dropped by hand first (latest first),
        then the rest as before."""
        order = [n for n in getattr(self, "_drop_order", []) if n in dict(boxes)]
        return sorted(boxes, key=lambda nb: order.index(nb[0]) if nb[0] in order else len(order))

    def _el_resolve(self):
        """After every element was placed: who collides moves to the nearest free place (layout.resolve, the
        same as the preview); a changed move is applied at once, otherwise it is kept for the next ticks."""
        orig = getattr(self, "_el_orig", None)
        if orig is None:
            return
        o = self.settings["overlay"]
        gx, gy, gw, gh = game = self._game_rect()
        boxes = []
        for name, attr, _rect in self.ELEMENT_WINDOWS:
            win = getattr(self, attr, None)
            if win is not None and win.shown and name in orig:
                boxes.append((name, orig[name]))
        room = getattr(self, "_el_room", {})               # FSC-0104: the infos with the points still to come
        cards = dict(boxes)
        boxes = self._el_priority([(n, room.get(n, b)) for n, b in boxes])
        own = layout.own_places(o, self.settings.get("sysinfo", "off"))     # 1.45: put there by hand – they stay
        held = layout.held_at_list(o, cards.get("loadouts") or self._loadouts_usual(game),
                                   [self.worker.overlay_rect], game) if gh else {}
        shift = layout.resolve(boxes, [self.worker.overlay_rect], game, self._bands(gx, gy, gw, gh),
                               layout.stack_gap(o, gh), keep=own, held=held) if gh else {}
        # 1.8.29: which cards stand in the same bar – next tick they are drawn at the widest natural width
        self._col_min = layout.column_widths({n: b for n, b in cards.items() if n in self.CARDS}, game,
                                             getattr(self, "_col_nat", {})) if gh else {}
        if shift != self._el_shift:
            self._el_shift = shift
            for name, attr, rect in self.ELEMENT_WINDOWS:
                if name in orig and cards.get(name):
                    if getattr(getattr(self, attr), "dragging", False):
                        continue                          # 1.44.1: held by the mouse – not moved now
                    x, y, w, h = orig[name]
                    dx, dy = shift.get(name, (0, 0))
                    box = (x + dx, y + dy, w, h)
                    getattr(self, attr).show_at(box[0], box[1])
                    setattr(self.worker, rect, box)
                    if name == "music":
                        self._media_box = box
                    elif name == "today":
                        self._today_box = box
                    elif name == "charts":
                        self._charts_box = box
                    elif name == "timers":
                        self._timers_box = box
        self._el_orig, self._el_room = {}, {}

    # 1.45.1: comfort while dragging in the game – the same snap lines as the preview, Ctrl+Z, arrow keys
    SNAP_RECTS = (("map", "overlay_rect"), ("hud", "hud_rect"), ("text", "info_rect"), ("today", "today_rect"),
                  ("music", "media_rect"), ("inputs", "inputs_rect"), ("loadouts", "loadouts_rect"),
                  ("charts", "charts_rect"), ("timers", "timers_rect"), ("duel", "duel_rect"))

    def _edit_comfort(self, name, win):
        """Hook an overlay window up: it snaps while dragged (asked at once, inside Windows' move loop), Ctrl+Z
        undoes the last layout change; arrow keys go through its ``on_moved`` like a drop (overlay_win32)."""
        win.on_snap = lambda x, y, w, h: self._el_snap(name, x, y, w, h)
        win.on_undo = lambda: self.events.put(("call", self.undo_layout, ()))

    def _el_snap(self, name, x, y, w, h):
        """Where the dragged element ``name`` snaps: (x, y) on screen or None; shows the line it snapped to."""
        gx, gy, gw, gh = game = self._game_rect()
        if gw <= 0 or gh <= 0:
            return None
        others = [b for n, rect in self.SNAP_RECTS if n != name
                  for b in (getattr(self.worker, rect, None),) if b]
        nx, ny, lx, ly = layoutmem.snap_on_screen(game, int(layout.bar_width(gw, gh)), others, (x, y, w, h))
        self._snap_guides_show(lx, ly)
        return (nx, ny) if (lx is not None or ly is not None) else None

    def _snap_guides_show(self, lx, ly):
        """The line(s) a dragged element snapped to: two thin windows over the game picture, None = hidden."""
        guides = getattr(self, "_snap_guides", None)
        if guides is None:
            guides = self._snap_guides = [g for g in (make_hud("Fog Scout Einrasten"), make_hud("Fog Scout Einrasten"))
                                          if g is not None]
        if len(guides) < 2:
            return
        from .overlay_render import guide_line
        gx, gy, gw, gh = self._game_rect()
        v, hz = guides
        rects = []
        if lx is None:
            v.hide()
        else:
            v.set_picture(guide_line(gh, True), ("v", gh))
            v.show_at(int(lx) - 1, gy)
            rects.append((int(lx) - 1, gy, 3, gh))
        if ly is None:
            hz.hide()
        else:
            hz.set_picture(guide_line(gw, False), ("h", gw))
            hz.show_at(gx, int(ly) - 1)
            rects.append((gx, int(ly) - 1, gw, 3))
        self._snap_rects = tuple(rects)
        self.worker.guide_rects = tuple(getattr(self, "_guide_base", ())) + self._snap_rects

    def _el_any_dragged(self):
        return any(getattr(getattr(self, attr, None), "dragging", False)
                   for attr in ("overlay", "hud", "info_win", "today_win", "media_win", "inputs_win", "loadouts_win",
                                "charts_win", "timers_win", "duel_win"))

    def _guides_place(self):
        """Centre cross over the DBD window while moving (1.64.5): two thin click-through windows, hidden
        otherwise. The worker blacks them out (a long light line would look like a banner's separator)."""
        on = self.overlay.editing and self.game is not None and not getattr(self, "_arrange_here", False)
        if not on:
            for g in (*getattr(self, "_guides", ()), *getattr(self, "_limit_guides", ()),
                      *(getattr(self, "_snap_guides", None) or ())):
                g.hide()
            self.worker.guide_rects = self._guide_base = self._snap_rects = ()
            return
        if getattr(self, "_snap_rects", ()) and not self._el_any_dragged():
            self._snap_guides_show(None, None)          # 1.45.1: dropped – the snap line goes
        if not getattr(self, "_guides", None):
            self._guides = [g for g in (make_hud("Fog Scout Mitte"), make_hud("Fog Scout Mitte"))
                            if g is not None]
            if len(self._guides) < 2:
                return
        from .overlay_render import guide_line
        gx, gy, gw, gh = self._game_rect()
        v, hz = self._guides
        v.set_picture(guide_line(gh, True), ("v", gh))
        hz.set_picture(guide_line(gw, False), ("h", gw))
        vx, hy = gx + gw // 2 - 1, gy + gh // 2 - 1
        v.show_at(vx, gy)
        hz.show_at(gx, hy)
        rects = [(vx, gy, 3, gh), (gx, hy, gw, 3)]
        # 1.8.14: the limiter lines of the black bars, in the game too while moving
        bands, bar = self._bands(gx, gy, gw, gh), int(layout.bar_width(gw, gh))
        lines = [(gx if side == "left" else gx + gw - bar, y - 1) for side, ys in (bands or {}).items() for y in ys]
        if lines and not getattr(self, "_limit_guides", None):
            self._limit_guides = [g for g in (make_hud("Fog Scout Grenze") for _i in range(4)) if g is not None]
        for i, g in enumerate(getattr(self, "_limit_guides", ())):
            if i < len(lines):
                g.set_picture(guide_line(bar, False), ("h", bar))
                g.show_at(int(lines[i][0]), int(lines[i][1]))
                rects.append((int(lines[i][0]), int(lines[i][1]), bar, 3))
            else:
                g.hide()
        self._guide_base = tuple(rects)
        self.worker.guide_rects = self._guide_base + tuple(getattr(self, "_snap_rects", ()))

    def _media_dragged(self, x, y):
        """Music card dropped somewhere (edit mode): from now on its own place there."""
        self._layout_mark()
        gx, gy, gw, gh = self._game_rect()
        self._music_own_place(*layout.media_own(gw, gh, self.media_win.size, x - gx, y - gy))   # 1.44.1: at once

    def _hud_own_place(self, fx, fy):
        """System values dragged in the preview: their own place from now on (1.64.1)."""
        self.settings.set("sysinfo_pos", [fx, fy])
        if self.settings.get("sysinfo", "off") in HUD_SHOWN:
            self.settings.set("sysinfo", "custom")
            if hasattr(self, "sysinfo_var"):
                self.sysinfo_var.set(_(dict(HUD_SIDES)["custom"]))
        self._el_dropped("hud")                      # 1.44.1: stays where it was put
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _music_own_place(self, fx, fy):
        """Music card dragged in the preview: its own place from now on (1.64.1)."""
        o = self.settings["overlay"]
        o["media_xy"], o["media_pos"] = [fx, fy], "custom"
        if hasattr(self, "media_pos_var"):
            self.media_pos_var.set(_(dict(MEDIA_SPOTS)["custom"]))
        self._el_dropped("music")                    # 1.44.1: stays where it was put
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _media_spot_changed(self):
        self._layout_mark()
        key = dict((_(label), k) for k, label in MEDIA_SPOTS).get(self.media_pos_var.get(), "below")
        self.settings["overlay"]["media_pos"] = key
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _media_style_changed(self):
        key = dict((_(label), k) for k, label in MEDIA_STYLES).get(self.media_style_var.get(), "big")
        self.settings["overlay"]["media_style"] = key
        self._save_soon()
        self._tick_overlay(reschedule=False)

    # ---- 1.64.9: pick an element (preview or list), then one slider / the corner / the wheel sizes it
    def _sel_range(self, name):
        """(low, high, value) in percent of the element's size setting."""
        o = self.settings["overlay"]
        if name == "hud":
            return HUD_SCALE + (hud_scale(o) * 100,)
        if name == "text":
            return TEXT_SCALE + (text_scale(o) * 100,)
        if name == "music":
            return MEDIA_SCALE + (min(MEDIA_SCALE[1], max(MEDIA_SCALE[0], o.get("media_scale", 1.0) * 100)),)
        if name == "today":
            return TODAY_SCALE + (today_scale(o) * 100,)
        if name == "inputs":                                       # 1.39
            return INPUT_SCALE + (min(INPUT_SCALE[1], max(INPUT_SCALE[0], o.get("inputs_scale", 1.0) * 100)),)
        if name == "loadouts":                                     # 1.57
            return layout.LOADOUT_SCALE + (layout.loadout_scale(o) * 100,)
        if name == "charts":                                       # 1.57.73
            from .charts import CHART_SCALE, chart_scale
            return CHART_SCALE + (chart_scale(o) * 100,)
        if name == "timers":                                       # 1.57.116
            from .timers import TIMER_SCALE, timer_scale
            return TIMER_SCALE + (timer_scale(o) * 100,)
        if name == "duel":                                         # 1.57.125
            from .duel import SCALE, scale
            return SCALE + (scale(o) * 100,)
        return MAP_SCALE + (self._map_height() * 100,)

    def _select(self, name):
        """The element the size slider works on (a click on it in the preview, or the list)."""
        if name not in dict(SELECTABLE):
            return
        if name != getattr(self, "_sel", "map"):
            self._sel = name
            self.sel_var.set(_(dict(SELECTABLE)[name]))
            self._sel_sync()
        qt = getattr(self, "qt", None)              # 1.2.12 (analysis point 10): its settings tab opens with it
        if qt is not None and hasattr(qt, "open_tab"):     # (also when it was picked already: a second click)
            qt.open_tab("overlay", ELEMENT_TABS.get(name, "ov.look"))

    def _own_size_map(self):
        """The map whose own size the size controls change (1.65.5, user: "sobald ich eine Map in der Runde
        bearbeite, zählt es nur für die Map"): the map on display – not the test map; None = all maps."""
        if self.settings["overlay"].get("same_size", False):       # 1.57.161: one size for every map
            return None
        if self.current and not getattr(self, "_test_map", False) and self.overlay.has_map():
            return self.current[0]
        return None

    def _size_scope_text(self) -> str:
        """Under the size slider: what the size applies to – for the map its own size per map (1.65.5), for every
        element the window size whose layout is being edited (1.2.17; before, nothing for the other elements)."""
        key = self.settings.get("layout_key") if self.settings.get("layout_per_size", True) else None
        window = (_("Fenster {size}", size=str(key).replace("x", "×")) if key else _("alle Fenstergrössen"))
        if getattr(self, "_sel", "map") != "map":
            return _("Gilt für: {window}", window=window)
        mid = self._own_size_map()
        m = self.catalog.maps.get(mid) if mid else None
        maps = _("nur {map}", map=m.title) if m else _("alle Maps (keine Map eingeblendet)")
        if self.settings["overlay"].get("same_size", False):
            maps = _("alle Maps")
        return _("Gilt für: {maps} · {window}", maps=maps, window=window)

    def _sel_sync(self):
        """Slider range, label and value for the element picked (also when its size changed elsewhere); since
        1.2.7 the opacity slider shows that element's opacity too."""
        scale = getattr(self, "sel_scale", None)
        if scale is None:
            return
        name = getattr(self, "_sel", "map")
        lo, hi, value = self._sel_range(name)
        scale.configure(from_=lo, to=hi)
        self.sel_size_var.set(round(value))
        self.sel_size_label.configure(text=f"{value:.0f} %")
        o = self.settings["overlay"]
        op = float(o.get(OPACITY_KEYS.get(name, "opacity"), o["opacity"])) * 100
        self.opacity_var.set(round(op))
        self.opacity_label.configure(text=f"{op:.0f} %")

    def _sel_size_changed(self):
        self._set_size(getattr(self, "_sel", "map"), float(self.sel_size_var.get()))

    def _set_size(self, name, percent):
        """Size of one element in percent (slider, corner in the preview, wheel). The map: its own size when the
        map on display has one (hotkeys), else the size of all maps – the one you see is the one that changes."""
        self._layout_mark()
        lo, hi, _v = self._sel_range(name)
        percent = min(hi, max(lo, percent))
        o = self.settings["overlay"]
        if name == "hud":
            o["hud_scale"] = round(percent / 100, 2)
        elif name == "text":
            o["text_scale"] = round(percent / 100, 2)
        elif name == "music":
            o["media_scale"] = round(percent / 100, 2)
            self.media_size_var.set(round(percent))
        elif name == "today":
            o["today_scale"] = round(percent / 100, 2)
        elif name == "inputs":                                     # 1.39
            o["inputs_scale"] = round(percent / 100, 2)
        elif name == "loadouts":                                   # 1.57
            o["loadouts_scale"] = round(percent / 100, 2)
        elif name == "charts":                                     # 1.57.73
            o["charts_scale"] = round(percent / 100, 2)
        elif name == "timers":                                     # 1.57.116
            o["timers_scale"] = round(percent / 100, 2)
        elif name == "duel":                                       # 1.57.125
            o["duel_scale"] = round(percent / 100, 2)
        else:
            value = round(percent / 100, 3)
            mid = self._own_size_map()
            if mid:                                  # 1.65.5 (user): a map on display = a size for this map only
                o.setdefault("map_heights", {})[mid] = value
                self._show_map_size()
            else:
                o["height"] = value
                self.size_var.set(value * 100)
                self.size_label.configure(text=f"{percent:.0f} %")
        if name == getattr(self, "_sel", "map"):
            self.sel_size_var.set(round(percent))
            self.sel_size_label.configure(text=f"{percent:.0f} %")
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _resize_to(self, name, height):
        """The preview's corner or wheel: element ``name`` this tall (screen px) – its setting scaled by how much
        taller than now. Picks the element too."""
        self._select(name)
        sizes = {n: h for n, _x, _y, _w, h in self._preview_data()["layers"]}
        if not sizes.get(name):
            return
        _lo, _hi, value = self._sel_range(name)
        self._set_size(name, value * height / sizes[name])

    def _sysinfo_changed(self):
        self._layout_mark()
        key = dict((_(label), k) for k, label in HUD_SIDES).get(self.sysinfo_var.get(), "off")
        old = self.settings.get("sysinfo", "off")
        if old != "off" and key == "off":
            self._sysinfo_last = old           # 1.14: the overview's switch brings the card back to this side
        self.settings.set("sysinfo", key)
        self._save_soon()
        self._sysinfo_status()
        self._tick_overlay(reschedule=False)

    def _sysinfo_status(self):
        """Which sources the HUD has (below the setting)."""
        if not hasattr(self, "sysinfo_hint_var"):
            return
        m = self.sysmon
        s = m.snapshot
        parts = [_("GPU: {name}", name=s.gpu_name) if s.gpu_name else
                 _("GPU: keine NVIDIA-Karte gefunden") if m.nvml_error else ""]
        if s.hwinfo:                         # without it the text above already says what to do
            parts.append(_("CPU-Temperatur: aus HWiNFO"))
        if self.settings.get("sysinfo", "off") == "off":
            parts = []
        elif self._hud_side() == "top":                      # FSC-0089
            parts.insert(0, _("Die Leiste steht oben in der Mitte. „Eigene Position“ stellt sie woanders hin."))
        elif self._el_nowhere("hud"):                        # FSC-0088: say so instead of showing nothing
            parts = [_("Neben dem Spielbild ist hier kein schwarzer Rand: An diesem Platz sind die Systemwerte nicht "
                       "zu sehen. Nimm „Direkt über der Karte“ oder „Eigene Position“.")]
        text = " · ".join(p for p in parts if p)
        if text != self.sysinfo_hint_var.get():
            self.sysinfo_hint_var.set(text)
