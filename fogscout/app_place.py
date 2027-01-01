"""Placing the overlay in the game (1.8.26, analysis point 3 – moved out of app.py unchanged): the map window with
its lines, the room the system values and cards take in the black bars, the window-mode cases (free desktop beside
the window, bars above/below the picture), the reasons to hide, the waiting card and the visibility log. Mixin of
App; never imports app.py. The cards themselves are placed in app_sysinfo (SysInfo._cards_place), the lines in
app_overlay (OverlayTab._info_place), the geometry is layout.py (pure)."""
from __future__ import annotations

import time

from . import layout, mapnotes
from .capture import IS_WIN, foreground_root, is_game_window, monitors, overlaps, shown_rect, window_kind
from .i18n import _
from .lobby import killer_label
from .textnorm import fmt_duration

SMALL_PICTURE = 1080      # 16:9 picture lines below which detection gets less reliable (log hint)
MAX_HEIGHT = 0.9          # overlay at most this share of the game height (room for the timer below)
FULL_WIDTH_HOLD_S = 2.5   # 1.57.61: the waiting card stays away this long after a look saw DBD use the whole width
SCREENS_EVERY_S = 2.0     # 1.57.159: the list of screens is asked from Windows this often (one plugged in or out)
# 1.57.160: with "everything in a window of its own" the elements' own windows lie here, far off every screen, in a
# rectangle as big as that window – the window draws their pictures (qt_overlay.StageWindow)
STAGE_ORIGIN = (-30000, -30000)
STAGE_FEED = (("map", "overlay", "overlay_rect"), ("text", "info_win", "info_rect"), ("hud", "hud", "hud_rect"),
              ("today", "today_win", "today_rect"), ("music", "media_win", "media_rect"),
              ("charts", "charts_win", "charts_rect"), ("timers", "timers_win", "timers_rect"),
              ("duel", "duel_win", "duel_rect"), ("inputs", "inputs_win", "inputs_rect"),
              ("loadouts", "loadouts_win", "loadouts_rect"))
STAGE_GEOMETRY_S = 1.0    # the window's place is saved this long after it last moved
STAGE_DEADBAND = 0.04     # the elements are rendered in a new size only when they miss the window by more than this
STAGE_HEIGHTS = (360, 4320)   # bounds of the height of the rectangle the elements are placed in


def narrower_than_16_9(w, h) -> bool:
    return w * 9 < h * 16 - 32


def small_window(w, h) -> bool:
    """A DBD window too small for the overlay (1.8.62): its 16:9 picture below 1080 lines, or narrower than 16:9
    (the trial letterboxed – user screenshot 1714×1360: an 860 px picture)."""
    return min(h, w * 9 / 16) < SMALL_PICTURE or narrower_than_16_9(w, h)


def fills_monitor(g) -> bool:
    """DBD covers its monitor (without the taskbar) from edge to edge: on a small screen, such as a laptop's 1366×768,
    that is as big as it gets – no small window beside other things (2.0: such a screen never showed the map)."""
    frame = g.outer or g.window or g.client
    return bool(frame and g.monitor and frame[2] >= g.monitor[2] and frame[3] >= g.monitor[3])


class OverlayPlacement:
    """Where the map (and what hangs on it) goes on screen, every tick (App._tick_overlay → _place_overlay)."""

    def _overlay_off(self) -> bool:
        """The master switch is off, or (1.8.62) DBD runs in a small window – "Overlay testen" and moving show it
        all the same. Detection, statistics and recordings go on either way."""
        off = not self.settings.get("overlay_on", True) or (self._small_off() and not self._stage_live())
        return off and not self.overlay.editing and time.time() >= getattr(self, "_force_until", 0)

    def _small_off(self) -> bool:
        """1.8.62 (user: "wenn das Fenster so klein ist, soll das Overlay automatisch aus sein, aber die Runden soll
        es zählen und aufnehmen"): the box is on and the DBD window is small (small_window)."""
        g = self.game
        small = bool(self.settings.get("overlay_small_off", True) and g is not None and not g.minimized
                     and g.client and small_window(g.width, g.height) and not fills_monitor(g))
        if small != getattr(self, "_small_told", False):
            self._small_told = small
            self._log(_("Kleines DBD-Fenster ({w}×{h}) – Overlay ausgeblendet, Runden werden weiter gezählt und "
                        "aufgenommen.", w=g.width, h=g.height) if small
                      else _("DBD-Fenster wieder gross genug – Overlay wieder an."), "Overlay")
        return small

    def _test_ended(self):
        """"Overlay testen" is over: its map goes, as if none had been shown."""
        if not getattr(self, "_pos_forced", False):
            return
        self._pos_forced = False
        if getattr(self, "_test_map", False):
            self._unload_test_map()
        self._log(_("Test beendet."), "Overlay")

    def _overlay_all_off(self):
        o = self.settings["overlay"]
        # 1.57.174 (audit): what the cards do each tick beside drawing – with the overlay off the test map stayed
        # "on display", the round's result was not read, and music and Spotify were asked for after DBD had closed
        self._forced = False
        self._test_ended()
        if hasattr(self, "test_btn") and self.test_btn.cget("text") != _("Overlay testen"):
            self.test_btn.configure(text=_("Overlay testen"))
        self._hooks_want()
        self.media.active = self.spotify.active = False
        self._tell_worker_map()
        gx, gy, gw, gh = self._game_rect()
        self._hud_place(gx, gy, gw, gh, show=False)        # hides the values, still feeds the round's record
        self._fade_hide("map", bool(o.get("fade", True)))
        self._fade_hide("today", bool(o.get("fade", True)))
        self._fade_hide("music", bool(o.get("media_fade", True)))
        self._fade_hide("charts", bool(o.get("fade", True)))      # 1.57.73
        self._fade_hide("timers", bool(o.get("fade", True)))      # 1.57.116
        self._duel_hide()                                          # 1.57.125
        self._info_hide(bool(o.get("fade", True)))
        self._inputs_hide(stop_reading=True)        # 1.39: no card, and the keys are not looked at
        self._loadouts_hide()                       # 1.57
        self._loadouts_want()
        self.worker.overlay_rect = self.worker.today_rect = self.worker.media_rect = self.worker.charts_rect = None
        self.worker.timers_rect = None
        self._vis_state = "aus"                     # set_overlay_on logged it already
        self._guides_place()

    TIMED_STEPS = {"hud": "_hud_place", "today": "_today_card", "music": "_media_card", "charts": "_charts_card",
                   "timers": "_timers_card", "duel": "_duel_place", "info": "_info_card",
                   "inputs": "_inputs_place", "loadouts": "_loadouts_place", "resolve": "_el_resolve", "guides": "_guides_place",
                   "window": "_game_rect"}

    def _tick_times(self):
        """1.8.31: the tick's steps timed for the diagnosis (ticktime.TickTimes) – the methods wrapped once on
        the instance (drawing: ticktime.during); the map's placing is the rest of the tick."""
        tt = getattr(self, "_ticktimes", None)
        if tt is None:
            from .ticktime import TickTimes
            tt = self._ticktimes = TickTimes()
            for step, name in self.TIMED_STEPS.items():
                setattr(self, name, tt.timed(step, getattr(self, name)))
        return tt

    def _place_overlay(self):
        tt = self._tick_times()
        tt.start()
        t0 = time.perf_counter()
        try:
            self._place_overlay_steps()
        finally:
            tt.end((time.perf_counter() - t0) * 1000)

    def _place_overlay_steps(self):
        if self._overlay_off():
            self._overlay_all_off()
            return
        self._arrange_here = self._arranging_here()
        if self._arrange_here:
            self._arrange_hide()
            return
        self._el_orig = {}
        if not hasattr(self, "_el_shift"):
            self._el_shift = {}
        try:
            self._place_overlay_map()
        finally:
            if not getattr(self, "_cards_done", False):
                self._cards_place()                 # "today" and the music card, stacked (1.2.6 / 1.2.7)
            self._cards_done = False
            self._inputs_place()                    # 1.39: the input card (its own place, never moves the map)
            self._duel_place()                      # 1.57.125: the 1v1 scoreboard at the top of the game picture
            self._loadouts_place()                  # 1.57: the other survivors' loadouts beside DBD's list
            self._el_resolve()                      # 1.8.25: nothing on top of anything else
            self._guides_place()                    # centre cross while moving (1.64.5)

    def _arranging_here(self) -> bool:
        """Moving is on and the user is at Fog Scout's own window, which lies where the elements show: they are on top of every
        window and take the mouse while moving, so they would cover the preview (user: "verhindert das man das Overlay verschieben
        kann weil das overlay darüber ist"). They come as soon as another window, DBD above all, is the active one. On another screen
        than the elements, or with them in a window of their own, nothing is in the way."""
        if not self.overlay.editing or self._stage_live() or time.time() < getattr(self, "_force_until", 0):
            return False
        hwnd = self._qt_hwnd()
        if not hwnd or foreground_root() != hwnd:
            return False
        mine, area = shown_rect(hwnd), self._map_screen(self._game_rect())
        return mine is not None and overlaps(mine, [r for r in (self._game_rect(), area) if r])

    def _arrange_hide(self):
        """Every element away at once, none is placed or drawn; the round's record still gets the system values."""
        self._tell_worker_map()
        self._hud_place(*self._game_rect(), show=False)
        for name in ("map", "hud", "today", "music", "charts", "timers", "duel"):
            self._fade_hide(name, False)
        self._info_hide(False)
        self._inputs_hide()
        self._loadouts_hide()
        w = self.worker
        w.overlay_rect = w.hud_rect = w.today_rect = w.media_rect = w.charts_rect = w.timers_rect = w.duel_rect = None
        self._guides_place()

    def _place_overlay_map(self):
        o = self.settings["overlay"]
        self.overlay.set_skin(self._skin(), self._skin_accent())       # 1.3.1: only re-renders on a change
        self._tell_worker_map()
        gx, gy, gw, gh = self._game_rect()               # keeps the game window info fresh
        # test: shown at its normal place, ignoring every reason to hide it
        forced = time.time() < getattr(self, "_force_until", 0) and self.overlay.has_map()
        self._forced = forced                               # the cards show too, with sample values (1.2.8)
        if forced:
            self._pos_forced = True
        else:
            self._test_ended()
        if (time.time() >= getattr(self, "_force_until", 0) and hasattr(self, "test_btn")
                and self.test_btn.cget("text") != _("Overlay testen")):
            self.test_btn.configure(text=_("Overlay testen"))
        wait = [] if forced else self._waiting_lines()
        self.overlay.set_waiting(wait, self._waiting_memo() if wait else ())
        reason = None
        by_menu = False                                     # 1.57.40: the loadouts stay while only a menu hides the map
        if forced:
            pass
        elif wait:
            reason = self._focus_reason(o)                  # only the "DBD in front" rule applies
        elif not self.overlay.has_map():
            reason = _("keine Map")
        elif not ((self.user_visible and not self.hidden_after_match) or self.overlay.editing):
            reason = _("ausgeblendet")
        elif self.menu_paused and not self.overlay.editing:
            reason, by_menu = _("Menü offen"), True
        elif not o.get("show_map", True) and not self.overlay.has_info() and not self.overlay.editing:
            reason = _("nichts anzuzeigen")          # info only, but no timer/server yet
        else:
            reason = self._focus_reason(o)
        self._map_reason = reason                           # 1.57.23: the loadouts follow the map (app_loadouts)
        self._map_by_menu = by_menu
        if wait:
            self._vis_state = "wartet"                      # the waiting card is not logged
        elif not forced:
            self._log_visibility(reason, (gx, gy, gw, gh))
        self._hud_place(gx, gy, gw, gh, show=not reason and not wait)
        self._cards_done = False
        if not self._hud_pending:                   # 1.2.11: the cards first (they do not depend on the map) – the
            self._cards_place()                     # map moves below / above what stands at the top / bottom of its
            self._cards_done = True                 # bar; with the values right above the map they follow it later
        else:
            self._cards_place(free_only=True)       # … only the cards in a bar corner / at an own place now
        self._sysinfo_status()
        fade = bool(o.get("fade", True)) and not self.overlay.editing      # 1.2.9
        if reason:
            self._fade_hide("map", fade)
            self._info_hide(fade)
            self.worker.overlay_rect = None
            return
        if self.overlay.editing and self.overlay.dragging:
            return                                           # user is dragging
        self.overlay.opacity = o["opacity"]
        margin = int(gh * o["margin"])
        # floors one below the other (Midwich): each as big as one map, as far as the screen allows
        height = int(gh * min(MAX_HEIGHT, self._map_height() * self.overlay.stacked()))
        a = o["anchor"]
        bar = layout.bar_width(gw, gh)          # black bar left/right of a 16:9 picture (ultrawide)
        # window narrower than 16:9: the trial has bars above/below – the map goes there whatever the position
        # setting says (user: own position at 1440p, the bar in the small window); not while dragging it
        vb = None if self.overlay.editing or self._stage_live() else layout.vbars(self.worker.vbars, gw, gh,
                                                                                  time.time())
        # 1.8.24: timer/record/server as their own element – measured first, the map makes room for them
        scr = self._map_screen((gx, gy, gw, gh))            # 1.57.159: the map alone on another screen
        apart = layout.info_apart(o) and self.info_win is not None and not vb and not scr
        self.overlay.set_info_apart(apart)
        self.overlay.set_lines_top(o.get("info_pos") == "inside_top")      # 1.8.34: one block, lines on top
        info = self._info_card(gh, margin, bar) if apart else None
        if not apart:
            self._info_hide(fade)
        idrop, ilift = layout.info_reserve(o, info, layout.stack_gap(o, gh))
        extra, shift = layout.own_block(o, info, layout.stack_gap(o, gh))     # own place: map + lines one block
        drop = lift = 0                         # what stands at the top / bottom of the map's bar (1.2.11)
        span = layout.map_bar_range(a, o.get("pos_x", 0.0), gx, gw, bar)
        bands = layout.bar_bands(o, (gx, gy, gw, gh), margin)       # 1.8.14: the limiter lines of the bars
        band = bands["left" if span[0] <= gx else "right"] if bands and span else None
        if span and a != "custom":
            fixed = []
            if not self.overlay.editing:
                fixed = [self.worker.hud_rect if self.hud is not None and self.hud.shown else None]
                if o.get("today_pos", "below") != "custom":
                    fixed.append(self.worker.today_rect)
                if o.get("media_pos", "below") != "custom":
                    fixed.append(self.worker.media_rect)
                if o.get("charts_pos", "under_music") != "custom":        # 1.57.73
                    fixed.append(self.worker.charts_rect)
                if o.get("timers_pos", "under_today") != "custom":        # 1.57.116
                    fixed.append(self.worker.timers_rect)
            drop, lift = layout.bar_room(fixed, span[0], span[1], gy, gh, margin, layout.stack_gap(o, gh), band)
            if band and self._hud_pending == "above" and self.hud is not None:     # values + cards above the map
                drop += layout.follow_reserve(self.hud.size[1], getattr(self, "_card_sizes", None) or {},
                                              {"today": o.get("today_pos", "below"),
                                               "music": o.get("media_pos", "below"),
                                               "charts": o.get("charts_pos", "under_music"),
                                               "timers": o.get("timers_pos", "under_today")}, layout.stack_gap(o, gh))
        drop, lift = drop + idrop, lift + ilift
        height = max(40, min(height, gh - drop - lift - 2 * margin))
        self.overlay.info_beside = bool(vb) and not scr
        if scr:
            self._place_on_screen(scr)
            return
        if vb:
            self._place_in_bottom_bar(gx, gy, gw, gh, vb[1], margin, height, sliders=a != "custom")
            return
        slot = None
        if a == "auto" and bar < layout.MIN_BAR:
            slot = self._outside_slot()          # window mode: free desktop beside the DBD window
            if slot is None:
                a = "top-left"

        def place(w, h):
            if slot is not None:
                return layout.slot_x(slot, w, margin), gy + margin
            if a == "auto":                      # 1.2.8: left / centre / right in the bar
                align = o.get("bar_align", "centre")
                ax = (bar - w) / 2 if align == "centre" else (bar - margin - w if align == "right" else margin)
                return gx + max(margin, ax), gy + margin + drop
            if a == "custom":
                # 1.57.174: rounded – cut off, the pixel of an arrow key was lost (the stored share has 4 places)
                return (gx + round(o.get("pos_x", 0.0) * max(0, gw - w)),
                        gy + round(o.get("pos_y", 0.0) * max(0, gh - h - extra)) + shift)
            return (gx + margin if a.endswith("left") else gx + gw - w - margin,
                    gy + margin + drop if a.startswith("top") else gy + gh - h - margin - lift)

        # Fit before rendering: only the final size may reach the screen (render() shows it at once).
        iw, ih = self.overlay.map_extent()              # 1.8.24: what is drawn, not the transparent strips
        w_est = round(iw * height / ih) if ih else 0
        side = (layout.bar_side(a, place(w_est, 0)[0], w_est, gx, gw, bar)
                if slot is None and (a == "auto" or o.get("keep_in_bar", True)) else None)
        avail = layout.max_width(bar, margin)
        if slot is not None:                     # the free space works like a bar: fit, never cover DBD
            side, avail = "slot", layout.max_width(slot[2], margin)
        # 1.65.4 (user: "die Grösse beliebig ändern"): a map bigger than the bar may reach into the game picture;
        # it stays at the bar's outer edge
        grow = bool(o.get("grow_past_bar", False)) and side in ("left", "right")
        if side and not grow and o.get("fill_bar", False):
            # 1.11.12 (user: "die linke Map links und rechts ausfüllt"): as big as the room allows – the bar's width
            # below then sets the size (a tall map stops at the room's height)
            height = max(40, min(int(gh * MAX_HEIGHT), gh - drop - lift - 2 * margin))
        text_h = self._text_height(gh)
        edge = min(self.overlay.backdrop_pad(text_h), max(0, margin - 2))   # the dark area may use the margin
        if side and not grow:
            height = layout.fit_height(height, avail, iw, ih)
            height = self.overlay.fit_width(height, text_h, avail + 2 * edge)   # sets the text height too
        else:
            self.overlay.text_height = text_h
            if o.get("same_size", False):                # 1.57.161: no bar holds it – every map in the same square
                height = layout.same_height(height, int(gh * min(MAX_HEIGHT, self._map_height())), iw, ih)
        room = gh - drop - lift - 2 * margin
        if a == "custom":                                # 1.8.22: an own place – between the lines of its bar (1.45:
            w, h = self.overlay.render(height, push=False)   # only lines the user switched on)
            room = layout.own_room((place(w, h)[0], 0, w, h), (gx, gy, gw, gh), layout.own_bands(o, bands))
            room -= extra                                # the lines right below/above it
        if not self.overlay.dragging:                    # the lines below made it too tall: smaller (1.2.11) –
            height = self.overlay.fit_room(height, room)     # measured off screen (1.8.23), shown once
        w, h = self.overlay.render(height)
        x, y = place(w, h)
        if a != "custom":
            y = max(gy, min(y, gy + gh - h))             # never off the screen
        elif not self.overlay.dragging:                  # 1.45: inside the window, and between lines switched on
            y = max(gy + shift, min(y, gy + gh - h - extra + shift))
            if layout.own_bands(o, bands):
                y = layout.clamp_box((x, y - shift, w, h + extra), (gx, gy, gw, gh), bands)[1] + shift
        if side and side != "slot":
            x = layout.clamp_x(side, x, w, gx, gw, bar, margin - edge)
        self._fade_show("map", fade)
        self.overlay.show_at(int(x), int(y))
        self._last_place = (int(x), int(y), w, h)
        self.worker.overlay_rect = self._last_place if self.overlay.shown else None
        block = self._info_place(self._last_place, gx, gy, gw, gh, margin, fade) if apart else None
        # what hangs above/below the map (system values, cards) goes around map and lines together
        self._map_block = layout.union(self._last_place, block) \
            if block and o.get("info_pos", "below") != "custom" else self._last_place
        self._hud_follow_map(self._map_block, gx, gy, gw, gh, margin)       # system values "above the map"
        if a != "custom":                      # sliders follow the preset position
            self._set_pos_sliders((x - gx) / max(1, gw - w), (y - gy) / max(1, gh - h))

    def _place_in_bottom_bar(self, gx, gy, gw, gh, bottom, margin, height, sliders=True):
        """Map (+ timer, server) in the black bar below the picture, left, as big as the bar allows."""
        avail_w, avail_h = gw - 2 * margin, bottom - 2 * margin
        height = min(height, avail_h)
        self.overlay.text_height = min(self._text_height(gh), height)
        w, h = self.overlay.render(height, push=False)      # measured first: only the final size is shown
        for _try in range(3):                    # the info block below the map needs room too (not quite linear)
            f = layout.fit_scale(w, h, avail_w, avail_h)
            if f >= 1 or height <= 40:
                break
            height = max(40, int(height * f))
            self.overlay.text_height = max(40, int(self.overlay.text_height * f))
            w, h = self.overlay.render(height, push=False)
        w, h = self.overlay.render(height)
        x, y = gx + margin, gy + gh - bottom + margin
        self._fade_show("map", bool(self.settings["overlay"].get("fade", True)) and not self.overlay.editing)
        self.overlay.show_at(int(x), int(y))
        self._last_place = self._map_block = (int(x), int(y), w, h)
        self.worker.overlay_rect = self._last_place if self.overlay.shown else None
        self._hud_follow_map(self._last_place, gx, gy, gw, gh, margin)       # "above the map": right of it here
        if sliders:                              # an own position stays as it is (it applies again at 1440p)
            self._set_pos_sliders((x - gx) / max(1, gw - w), (y - gy) / max(1, gh - h))

    def _map_screen(self, game):
        """1.57.159: the other screen the map is shown on (overlay.map_screen), or None – with the game."""
        choice = self.settings["overlay"].get("map_screen", "game")
        if choice == "game":
            return None
        now = time.time()
        if now - getattr(self, "_screens_at", 0.0) >= SCREENS_EVERY_S:
            self._screens, self._screens_at = monitors(), now
        return layout.screen_pick(self._screens, choice, game)

    def _place_on_screen(self, scr):
        """1.57.159 (user: "die Map auf einem anderen Bildschirm anzeigen"): map with its lines as one block, as
        big as that screen allows, in its middle. Measured first, shown once. The system values "right above the
        map" come along (room kept above it); every other element stays with the game."""
        o = self.settings["overlay"]
        sx, sy, sw, sh = scr
        margin = int(sh * o["margin"])
        top = 0
        if self._hud_pending == "above" and self.hud is not None:
            top = self.hud.size[1] + layout.stack_gap(o, sh)
        avail_w, avail_h = max(40, sw - 2 * margin), max(40, sh - 2 * margin - top)
        height = avail_h
        self.overlay.text_height = min(self._text_height(sh), height)
        w, h = self.overlay.render(height, push=False)
        for _try in range(3):                    # the lines below the map need room too (not quite linear)
            f = layout.fit_scale(w, h, avail_w, avail_h)
            if f >= 1 or height <= 40:
                break
            height = max(40, int(height * f))
            self.overlay.text_height = max(40, int(self.overlay.text_height * f))
            w, h = self.overlay.render(height, push=False)
        w, h = self.overlay.render(height)
        x, y = layout.screen_place((sx, sy + margin, sw, sh - 2 * margin), w, h, top)
        self._fade_show("map", bool(o.get("fade", True)) and not self.overlay.editing)
        self.overlay.show_at(int(x), int(y))
        self._last_place = self._map_block = (int(x), int(y), w, h)
        self.worker.overlay_rect = self._last_place if self.overlay.shown else None
        self._hud_follow_map(self._last_place, sx, sy, sw, sh, margin)

    # ------------------------------------------------------- 1.57.160: every element in a window of its own
    def _stage_live(self) -> bool:
        return getattr(self, "_stage", None) is not None

    def _stage_rect(self):
        """The rectangle the elements are placed in while they show in their own window, else None."""
        if getattr(self, "_stage", None) is None:
            return None
        g = self.game                                   # shaped like the game (its bars, the user's layout) …
        bw, bh = g.rect[2:] if g and not g.minimized and g.width > 100 else self.root.screen_size()
        vh = int(getattr(self, "_stage_vh", 0) or bh)   # … in the height that makes the elements fill the window
        return STAGE_ORIGIN + (max(1, round(vh * bw / max(1, bh))), vh)

    def _stage_sync(self):
        """Opens or closes the window as the setting says (overlay.map_screen "window"); saves its place a moment
        after it moved. Before the elements are placed – they need its size."""
        want = self.settings["overlay"].get("map_screen", "game") == "window" and not self._quitting
        stage = getattr(self, "_stage", None)
        if want and stage is None:
            stage = self._stage_make(self._stage_closed, self._stage_changed)      # app_qt: the Qt side
            stage.restore_b64(self.settings.get("stage_geometry") or "")
            self._stage = stage
            self._stage_geo_due = 0.0
            self._screens_at = 0.0
            stage.show()
            self._log(_("Overlay im eigenen Fenster: Karte und alle Elemente stehen jetzt dort statt im Spiel."),
                      "Overlay")
        elif not want and stage is not None:
            self._stage_close()
        due = getattr(self, "_stage_geo_due", 0.0)
        if getattr(self, "_stage", None) is not None and due and time.time() >= due:
            self._stage_geo_due = 0.0
            text = self._stage.geometry_b64()
            if text != self.settings.get("stage_geometry"):
                self.settings.set("stage_geometry", text)
                self._save_soon()

    def _stage_changed(self):
        """The window was moved or resized (from its events: only a note – the tick saves and places)."""
        self._stage_geo_due = time.time() + STAGE_GEOMETRY_S

    def _stage_closed(self):
        """The user closed the window: everything is shown with the game again."""
        self.settings["overlay"]["map_screen"] = "game"
        var = getattr(self, "map_screen_var", None)
        if var is not None:
            from .appconst import MAP_SCREENS
            var.set(_(dict(MAP_SCREENS)["game"]))
        self.settings.set("stage_geometry", self._stage.geometry_b64())
        self._stage = None
        self._save_soon()
        self._log(_("Eigenes Overlay-Fenster geschlossen – das Overlay steht wieder beim Spiel."), "Overlay")
        self.root.after(0, lambda: self._tick_overlay(reschedule=False))

    def _stage_close(self):
        stage, self._stage = getattr(self, "_stage", None), None
        if stage is None:
            return
        self.settings.set("stage_geometry", stage.geometry_b64())
        stage.closing_from_app = True
        stage.close()
        stage.deleteLater()

    def _stage_feed(self):
        """After placing: the pictures of the elements on display, where they lie in the window's rectangle."""
        stage = getattr(self, "_stage", None)
        if stage is None:
            return
        elements, key, boxes = [], [stage.device_size()], []
        for name, attr, rect_attr in STAGE_FEED:
            win, rect = getattr(self, attr, None), getattr(self.worker, rect_attr, None)
            if win is None or rect is None or not getattr(win, "shown", False) or not hasattr(win, "picture"):
                continue
            pic = win.picture()
            if pic is None:
                continue
            op = float(getattr(win, "opacity", 1.0)) * float(getattr(win, "fade", 1.0))
            elements.append((pic, op))
            boxes.append((int(rect[0]), int(rect[1]), pic.width, pic.height))
            key.append((name, int(rect[0]), int(rect[1]), id(pic), round(op, 3)))
        # the empty room between them (the game picture, the rest of the bars) taken out; then as big as the window
        # allows: drawn with the factor that is missing, and rendered in that size from the next tick on
        gh = self._stage_rect()[3]
        places, size = layout.pack(boxes, max(8, gh // 100))
        stage.set_elements([(pic, xy, op) for (pic, op), xy in zip(elements, places)], (0, 0), tuple(key), size)
        fit = stage.fit()
        if elements and abs(fit - 1.0) > STAGE_DEADBAND:
            self._stage_vh = int(min(STAGE_HEIGHTS[1], max(STAGE_HEIGHTS[0], gh * fit)))

    def _outside_slot(self):
        """Free desktop space beside a DBD window that does not fill its monitor, or None."""
        g = self.game
        if g is None or g.minimized or not g.monitor or self._stage_live():
            return None
        frame = g.outer or g.window or g.client
        if not frame:
            return None
        return layout.outside_slot(frame[0], frame[2], g.monitor[0], g.monitor[2])

    def _note_window(self):
        """Log once when DBD runs in a way that makes detection weaker (small window, narrower than 16:9)."""
        g = self.game
        if g is None or g.minimized or not g.client:
            return
        flags = (min(g.height, g.width * 9 / 16) < SMALL_PICTURE, narrower_than_16_9(g.width, g.height))
        told = getattr(self, "_window_told", (False, False))
        if flags[0] and not told[0]:
            self._log(_("DBD läuft mit {w}×{h}, kleiner als 1920×1080: Lobby-Knopf und Killername werden unsicherer "
                        "gelesen, die Map kaum. Wenn möglich das Fenster grösser ziehen.",
                        w=g.width, h=g.height), "Erkennung")
        if flags[1] and not told[1]:
            self._log(_("DBD-Fenster ist schmaler als 16:9 ({w}×{h}): diese Form ist ungetestet, Map- und "
                        "Rundenende-Erkennung können danebenliegen. Am sichersten: 16:9 oder breiter.",
                        w=g.width, h=g.height), "Erkennung")
        self._window_told = flags

    def _focus_reason(self, o):
        """Reason to hide while another window is in front ("Nur zeigen, wenn DBD das aktive Fenster ist")."""
        if (o["only_when_game_focused"] and IS_WIN and not self.overlay.editing and not self.simulate
                and self.game is not None and not self._stage_live()):     # 1.57.160: its own window always shows
            fg = foreground_root()
            own = {self.overlay.hwnd(), self._qt_hwnd()}
            if fg not in own and not is_game_window(fg):
                return _("aktives Fenster ist {window}", window=window_kind(fg, own))   # 1.28: no title
        return None

    def _waiting_lines(self):
        """The waiting card while DBD runs and no map is on screen: what the program is waiting for, and
        the lobby state below it. Never over a map the user hid on purpose, never while editing."""
        o = self.settings["overlay"]
        if (not o.get("show_waiting", True) or not self.settings.get("auto_detect", True)
                or (self.game is None and not self.simulate) or self.overlay.editing):
            return []
        if self.overlay.has_map() and not self.hidden_after_match:
            return []                                        # map shown, paused in a menu or hidden by hand
        # 1.57.61 (user's recordings: on the lobby's menu column and the scoreboard; user: "Ausblenden"): DBD draws
        # into the black bars in the lobby, menus and on the result screen – the card has no free place there
        worker = getattr(self, "worker", None)
        if worker is not None and time.time() - getattr(worker, "full_width_at", -1e9) < FULL_WIDTH_HOLD_S:
            return []
        lines = [_("Warte auf Map")]
        q = self._queue
        if q.get("state") == "search" or q.get("found") is not None:      # searching / lobby found (not yet used)
            lines += [t for t in [self._queue_text(time.time())] if t]
        elif self.hidden_after_match and self.round.start_t is not None and not self.round.running:
            lines.append(_("Letzte Runde: {time}", time=fmt_duration(self.round.elapsed(0))))
        return lines

    def _waiting_memo(self) -> tuple:
        """The own note on the killer the lobby read (``_queue["killer"]``) for the waiting card – before the map is
        known, so it can still be read in the loading screen. Only the own note (Statistik › Killer), the same
        lines as below the map (mapnotes.memo_lines: "Nurse: …", at most MAX_LINES × LINE_CHARS); off with the
        note setting (overlay.show_notes). () without a killer or a note."""
        name = (getattr(self, "_queue", None) or {}).get("killer") or ""
        if not name or not self.settings["overlay"].get("show_notes", True):
            return ()
        killer = self._killer_of(name)
        note = mapnotes.get(self.settings.get(mapnotes.KILLER_KEY), killer) if killer else ""
        return mapnotes.memo_lines("", note, killer_label(killer)) if note else ()

    def _log_visibility(self, reason, game_rect):
        """One log line whenever the overlay goes from visible to hidden or back."""
        if reason == _("keine Map"):
            self._vis_state = reason
            return
        if reason in (_("Menü offen"), _("nichts anzuzeigen")):                     # already logged by the menu event
            self._vis_state = reason
            return
        state = reason or "sichtbar"
        if state == getattr(self, "_vis_state", None):
            return
        self._vis_state = state
        if reason is None:
            src = (_("DBD-Fenster {w}×{h}", w=game_rect[2], h=game_rect[3]) if self.game
                   else _("Bildschirm"))
            self.root.after(300, lambda: self._log(
                _("Overlay sichtbar bei {pos} über {src}.", pos=(self._last_place or ("?", "?"))[:2], src=src),
                "Overlay"))
        elif reason != _("ausgeblendet"):
            self._log(_("Overlay pausiert: {reason}.", reason=reason), "Overlay")
