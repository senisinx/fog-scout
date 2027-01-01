"""The overlay element "Timer" (user's wish): countdowns started by a hotkey (timers.py) as one card in a black bar –
stacked like "Heute", the music and the charts (layout.place_cards, the same for the preview). Shown while a round
is open (never in the lobby), or while a timer still runs. (The element "1v1" below stays whenever it is on.)

Only local: a hotkey starts a slot, the card counts down, a sound may say it ran out (like the lobby notice,
app_lobby._notify) – nothing goes to the game. 1.57.121 (user's wish, three check marks, all off by default): the
worker reads the survivors' states from DBD's survivor list (hookstate.py – screen pixels of the list only) and posts
"hooks": the hook stages as a row of the card (as the killer), an unhook starts the unhook timers, a down stops the
running 1v1 chase.

Mixin of App (app.py) – the methods use App's attributes. Imports no other mixin (tests/test_mixins.py)."""
from __future__ import annotations

import logging
import os
import time
from functools import lru_cache

from . import charts, duel, layout, scope, timers, tooltip
from . import uimodel as ui
from .appconst import HOTKEY_LABELS, OPACITY_KEYS, TIMER_SPOTS
from .capture import IS_WIN
from .i18n import _
from .overlay_render import draw_text, text_length
from .pictures import open_picture

log = logging.getLogger("fogscout")


def look_of(o: dict, accent) -> charts.Look:
    """The look the settings ask for (overlay.timers_look / timers_backdrop) – always one row per timer."""
    style = o.get("timers_look", "classic")
    return charts.Look(accent, bool(o.get("timers_backdrop", True)), style if style in charts.LOOKS else "classic",
                       True)


ROW = 0.24            # 1.57.125: a row's height, share of the card's width
ICON = 0.86           # … the symbol, share of the row's height
PAD = 0.04            # the card's padding, share of its width


@lru_cache(maxsize=16)
def _icon(name: str, size: int):
    """A timer's symbol (timers.ICONS, fogscout/perkicons) at ``size`` px, or None."""
    from PIL import Image
    try:
        with open_picture(os.path.join(os.path.dirname(os.path.abspath(__file__)), "perkicons", name)) as im:
            return im.convert("RGBA").resize((size, size), Image.LANCZOS)
    except (OSError, ValueError):
        return None


@lru_cache(maxsize=16)
def _page_icon(name: str):
    """The symbol beside a slot on the page "Timer" (one object per file: the page compares by identity)."""
    return _icon(name, 128) if name else None


def _text(w, text: str) -> None:
    if w.cget("text") != text:
        w.configure(text=text)


def _works(button, on: bool) -> None:
    """A button that would do nothing says so (set only when it changed)."""
    if (button.cget("state") != "disabled") is not on:
        button.configure(state="normal" if on else "disabled")


def card_size(rows, width: int) -> tuple:
    """(w, h) of the card – one fixed row height per row, never from the values (it never breathes)."""
    w = max(80, int(width))
    return w, 2 * max(3, int(w * PAD)) + int(w * ROW) * len(rows)


def draw(o: dict, rows, width: int, look: charts.Look):
    """1.57.125 (user: "viel zu klein, die Symbole sollen die Perksymbole sein"): one row per timer – its symbol
    (timers.ICONS) on the left, its name and the bar that empties beside it, the time large on the right; the hook
    stages' row (timers.hook_row) with four marks instead of a bar."""
    from PIL import Image, ImageDraw
    w, h = card_size(rows, width)
    pic = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(pic)
    p = charts.palette(look)
    pad = max(3, int(w * PAD))
    if p.back is not None:
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=max(4, int(pad * 1.6 * p.radius)), fill=p.back,
                            outline=p.edge)
    rh = int(w * ROW)
    isz = int(rh * ICON)
    name_f, value_f = charts._font(int(rh * 0.24), True), charts._font(int(rh * 0.42), True)
    slots = timers.slots(o)
    y = pad
    for i, c in enumerate(rows):
        if p.rules and i:
            d.line((pad, y, w - pad, y), fill=p.grid, width=1)
        sid = slots[int(c.id[5:])] if c.id.startswith("timer") and c.id[5:].isdigit() else ""
        icon = _icon(timers.ICONS[sid], isz) if sid in timers.ICONS else None
        ix, iy = pad, y + (rh - isz) // 2
        if icon is not None:
            pic.alpha_composite(icon if c.data else _faded(icon), (ix, iy))
        else:                                            # the own timer / the hook row: a plain mark
            d.ellipse((ix + isz * 0.18, iy + isz * 0.18, ix + isz * 0.82, iy + isz * 0.82), outline=p.dim,
                      width=max(2, isz // 14))
        tx = ix + isz + int(pad * 0.8)
        vx = w - pad
        vw = int(text_length(d, "0:00" if c.kind == "progress" else "x x x x", value_f))
        draw_text(d, (tx, y + rh * 0.36), c.title, name_f, p.fg if c.data else p.dim, anchor="ls")
        bar = (tx, y + rh * 0.52, vx - vw - int(pad * 0.8), y + rh * 0.66)
        if c.kind == "progress":
            charts._progress(d, c, bar, p)
        else:                                            # the hook stages: one mark per survivor, filled per stage
            n = max(1, len(c.labels) or 4)
            gap = max(2, int((bar[2] - bar[0]) * 0.04))
            bw = (bar[2] - bar[0] - gap * (n - 1)) / n
            for k in range(n):
                bx = bar[0] + k * (bw + gap)
                d.rectangle((bx, bar[1], bx + bw, bar[3]), fill=p.grid)
                v = c.data[k] if k < len(c.data) else 0
                if v:
                    d.rectangle((bx, bar[1], bx + bw * min(1.0, v / (c.hi or 1)), bar[3]), fill=p.accent)
        draw_text(d, (vx, y + rh / 2), c.value, value_f, charts._tone(c, p) or p.fg, anchor="rm")
        y += rh
    return pic


def _faded(icon):
    """An idle timer's symbol: half as bright."""
    out = icon.copy()
    out.putalpha(out.getchannel("A").point(lambda a: a * 45 // 100))
    return out


def picture(o: dict, items, gh: int, avail: float, accent, editing: bool = False):
    """The card of ``items`` (timers.rows) for a game ``gh`` px tall in ``avail`` px of room (App and preview)."""
    from .overlay_render import add_border
    from .skin import accent_rgba
    pic = draw(o, items, timers.card_width(o, gh, avail), look_of(o, accent_rgba(accent)))
    return add_border(pic, _("TIMER")) if editing else pic


class TimersCard:
    def _timers_init(self):
        self.timers_win = None
        self._timer_board = timers.TimerBoard()
        self._chase = timers.Chase()                       # 1.57.117: the 1v1 chase clock
        self._hook_seen = None                             # 1.57.121: (gen, stages, states) the worker last read
        self._hook_endgame = None                          # 1.57.123: the Endgame Collapse bar the worker saw
        self._timers_box = None
        self.duel_win = None
        if scope.has(self.settings, "timers"):
            self._timers_windows()

    def _timers_windows(self):
        if IS_WIN:
            try:
                from .overlay_win32 import HudWindow
                self.timers_win = HudWindow("Fog Scout Timer")
            except Exception as e:
                log.warning("Timer-Fenster nicht verfügbar: %s", e)
        if self.timers_win is not None:
            self.timers_win.on_moved = lambda x, y: self.events.put(("call", self._timers_dragged, (x, y)))
            self.timers_win.on_reset = lambda: self.events.put(("call", self._el_reset, ("timers",)))
            self.timers_win.on_menu = lambda: self.events.put(("call", self._game_menu, ("timers",)))
            self._edit_comfort("timers", self.timers_win)
            self.timers_win.edit_label = _("TIMER")
        # 1.57.125 (user: "1v1 soll eigenes Element werden"): the scoreboard of the chase clock, its own window
        if IS_WIN:
            try:
                from .overlay_win32 import HudWindow
                self.duel_win = HudWindow("Fog Scout 1v1")
            except Exception as e:
                log.warning("1v1-Fenster nicht verfügbar: %s", e)
        if self.duel_win is not None:
            self.duel_win.on_moved = lambda x, y: self.events.put(("call", self._duel_dragged, (x, y)))
            self.duel_win.on_reset = lambda: self.events.put(("call", self._el_reset, ("duel",)))
            self.duel_win.on_menu = lambda: self.events.put(("call", self._game_menu, ("duel",)))
            self._edit_comfort("duel", self.duel_win)
            self.duel_win.edit_label = _("1v1")

    def _timers_on(self) -> bool:
        return bool(self.settings["overlay"].get("show_timers", False))

    # ---- hotkeys
    def timer_start(self, slot: int) -> None:
        """Hotkey "Timer n": start the slot's countdown (again) – only with the element on and a slot set."""
        o = self.settings["overlay"]
        if not self._timers_on():
            return
        sid = timers.slots(o)[slot] if 0 <= slot < timers.SLOTS else ""
        if not sid:
            return
        seconds = timers.own_seconds(o) if sid == timers.OWN else timers.presets()[sid].seconds
        self._timer_board.start(slot, seconds, time.time())
        self._tick_overlay(reschedule=False)
        self._timers_page_tick()

    def timer_clear(self) -> None:
        """Hotkey "Timer zurücksetzen": every countdown back to idle."""
        self._timer_board.clear()
        self._tick_overlay(reschedule=False)
        self._timers_page_tick()

    # ---- 1.57.117: the 1v1 chase clock (hotkeys chase_toggle / chase_swap / chase_reset)
    def _chase_on(self) -> bool:
        """1.57.125: the chase clock belongs to the element "1v1" (overlay.show_duel)."""
        return bool(self.settings["overlay"].get("show_duel", False))

    def chase_toggle(self) -> None:
        """Hotkey: start the chase of the side whose turn it is, or stop it – a stopped chase counts for the round."""
        if not self._chase_on():
            return
        self._chase.toggle(time.time())
        self._chase_keep()
        self._tick_overlay(reschedule=False)
        self._duel_page_tick()

    def chase_swap(self) -> None:
        """Hotkey: the other side's turn (a running chase is stopped first)."""
        if not self._chase_on():
            return
        self._chase.swap(time.time())
        self._chase_keep()
        self._tick_overlay(reschedule=False)
        self._duel_page_tick()

    def chase_reset(self) -> None:
        self._chase.reset()
        self._tick_overlay(reschedule=False)
        self._duel_page_tick()

    def _chase_keep(self) -> None:
        """The chases stopped since the last call go to the open round (history.Round.chases), else nowhere."""
        done = self._chase.take_done()
        if done and self._hist is not None:
            self._hist.setdefault("chases", []).extend([side, s] for side, s in done)
            self._game_note([(time.time(), "chase", 0)] * len(done))          # 1.57.135: a mark per chase end

    def _game_note(self, items) -> None:
        """1.57.135: [(wall time, kind, row)] for the open round's recording ("<file>.events.json") – kinds only
        (moments.GAME_KINDS), rows 1–4 of DBD's list, never a name; nothing while no round is open."""
        log = getattr(self, "_game_log", None)
        if log is not None and self._hist is not None and items:
            log.extend(items)

    def _game_changes(self, prev, d) -> list:
        """1.57.135: what the confirmed reading ``d`` adds to the last one of the same round (``prev`` = _hook_seen):
        a higher hook stage = "hook", the worker's "unhook"/"down"/"hit" (1.57.139), dead or escaped = "gone".
        1.57.143: each at the look that first showed it (``state_at``/``stage_at``, wall time), else now."""
        now = time.time()

        def at(key, k):
            times = d.get(key) or ()
            t = times[k] if 0 <= k < len(times) else None
            return float(t) if isinstance(t, (int, float)) and not isinstance(t, bool) and t <= now else now

        old_stages, old_states = (prev[1], prev[2]) if prev else ((), ())
        out = []
        for k, n in enumerate(d.get("stages") or ()):
            before = old_stages[k] if k < len(old_stages) else None
            if n is not None and n > (before or 0):
                out.append((at("stage_at", k), "hook", k + 1))
        out += [(at("state_at", k), e, k + 1) for e, k in d.get("events") or () if e in ("unhook", "down", "hit")]
        for k, s in enumerate(d.get("states") or ()):
            before = old_states[k] if k < len(old_states) else None
            if s in ("dead", "escaped") and before not in ("dead", "escaped"):
                out.append((at("state_at", k), "gone", k + 1))
        return out

    # ---- 1.57.121: the survivors' states read from DBD's list (worker._hook_look → "hooks")
    def _hook_role(self):
        """The user's role in the open round: "killer", "survivor" or None (not known)."""
        return (self._hist or {}).get("role") or None

    def _hooks_want(self) -> None:
        """Tell the worker whether to look at the survivor list: only while one of the three check marks needs it."""
        o = self.settings["overlay"]
        want = ((self._timers_on() and bool(o.get("hook_row", False) or o.get("timers_auto_unhook", False)))
                or (self._chase_on() and bool(o.get("chase_stop_on_down", False))))
        # 1.57.134: the round's result from the list, measured against the stats page (setting hud_result) –
        # alone it looks every HOOK_RESULT_INTERVAL instead of twice a second
        result = bool(self.settings.get("hud_result", True)) and scope.has(self.settings, "hooks")          # FSC-0081
        role = self._hook_role()
        # 1.57.138: a round being recorded reads the list at full rate – its events (".events.json") land at most
        # HOOK_INTERVAL late instead of HOOK_RESULT_INTERVAL
        recording = bool(self.settings.get("rec_on")) and self._hist is not None
        self.worker.hook_wanted = bool(want) or result
        self.worker.hook_slow = not want and result and not recording
        self.worker.hook_killer = None if role is None else role == "killer"

    def _hooks_event(self, d: dict) -> None:
        """The worker confirmed a change in the survivor list of the round on display: remember the stages; an
        unhook starts every slot set to the unhook protection, a down stops the running chase (as its hotkey would)
        – each only with its check mark."""
        o = self.settings["overlay"]
        # 1.57.174: another map/layout picked in the round is a new generation of the same round – its hooks were
        # counted a second time
        t = (self._hist or {}).get("t")
        prev = self._hook_seen if self._hook_seen and (self._hook_seen[0] == d.get("gen") or (
            t is not None and t == getattr(self, "_hook_seen_t", None))) else None
        self._hook_seen_t = t
        self._game_note(self._game_changes(prev, d))                             # 1.57.135: marks for the recording
        self._hook_seen = (d.get("gen"), tuple(d.get("stages") or ()), tuple(d.get("states") or ()))
        # 1.57.123: the Endgame Collapse bar ("orange" / "grey"); kept for the unhook time once its value is known –
        # the timer stays at the wiki's 10 s until then
        self._hook_endgame = d.get("endgame")
        now = time.time()
        if self._timers_on() or self._chase_on():
            for event, _row in d.get("events") or ():
                if (event == "unhook" and self._timers_on() and o.get("timers_auto_unhook", False)
                        and "unhook" in timers.presets()):
                    for slot, sid in enumerate(timers.slots(o)):
                        if sid == "unhook":
                            self._timer_board.start(slot, timers.presets()["unhook"].seconds, now)
                elif (event == "down" and o.get("chase_stop_on_down", False) and self._chase_on()
                      and self._chase.running()):
                    self._chase.toggle(now)
                    self._chase_keep()
        self._tick_overlay(reschedule=False)

    def _hook_row(self):
        """The row of the hook stages for this tick: what was read for the round on display, else "–"."""
        seen = self._hook_seen
        if seen is None or self._hist is None or (           # 1.57.174: a map corrected in the round: the same hooks
                seen[0] != self._watch_gen and not (
                    self._hist.get("t") and self._hist["t"] == getattr(self, "_hook_seen_t", None))):
            return timers.hook_row()
        return timers.hook_row(seen[1], seen[2])

    def _timers_rows(self, now: float, sample: bool) -> list:
        """The card's rows: the countdowns, then (overlay.hook_row, as the killer) the hook stages – there with the
        check mark whatever was read, so the card keeps its size. (1.57.117–1.57.124 the 1v1 chase clock was two rows
        here; since 1.57.125 it is the element "1v1".)"""
        o = self.settings["overlay"]
        out = timers.sample(o) if sample else timers.rows(o, self._timer_board, now)
        if o.get("hook_row", False) and (sample or self._hook_role() == "killer"):
            out = out + [timers.hook_sample() if sample else self._hook_row()]
        return out

    def _timers_ring(self, now: float) -> None:
        """A sound when a timer ran out (overlay.timers_sound) – local only, like the lobby notice."""
        if not self._timer_board.rang(now) or not self.settings["overlay"].get("timers_sound", True):
            return
        try:
            if IS_WIN:
                import winsound
                winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC)
            else:
                self.root.bell()
        except Exception as e:                             # a sound must never stop the overlay
            log.debug("Timer-Ton: %s", e)

    # ---- drawing (asked by _cards_measure every overlay tick)
    def _timers_card(self):
        """The card for this tick: its size, or None (hidden) – placed by _cards_place like "Heute"."""
        o = self.settings["overlay"]
        win = self.timers_win
        self._hooks_want()
        now = time.time()
        self._timers_ring(now)                       # 1.57.174: first – the page clears a timer that ran out
        self._timers_page_tick()
        if win is None:
            return None
        on = self._timers_on()
        editing = on and self.overlay.editing
        win.set_editing(editing and not self._el_locked("timers"))
        spot = o.get("timers_pos", "under_today")
        gx, gy, gw, gh, show = self._media_ctx or (0, 0, 0, 0, False)
        bar = layout.bar_width(gw, gh) if gh else 0
        forced = getattr(self, "_forced", False)
        fade = bool(o.get("fade", True)) and not editing
        live = self._hist is not None or self._timer_board.running(now)
        possible = bool(self._media_ctx and (show or editing) and (self.game is not None or editing or forced)
                        and (live or editing or forced)
                        and (bar >= layout.MIN_BAR or spot == "custom" or editing))
        sample = editing or (forced and self._hist is None)
        items = self._timers_rows(now, sample) if on and possible else []
        if not items:
            self._fade_hide("timers", fade)
            self.worker.timers_rect = None
            self._timers_box = None
            return None
        margin = int(gh * o["margin"])
        avail = layout.max_width(bar, margin) if bar >= layout.MIN_BAR and spot != "custom" else gw / 3
        accent = self._skin_accent()
        key = (tuple(items), timers.card_width(o, gh, avail), look_of(o, accent), win.editing)
        if key != getattr(win, "_key", None):
            win.set_picture(picture(o, items, gh, avail, accent, win.editing), key)
        win.opacity = o.get("timers_opacity", o["opacity"])
        return win.size

    # ---- settings and dragging
    def _timers_dragged(self, x, y) -> None:
        self._layout_mark()
        gx, gy, gw, gh = self._game_rect()
        self._timers_own_place(*layout.media_own(gw, gh, self.timers_win.size, x - gx, y - gy))

    def _timers_own_place(self, fx, fy) -> None:
        """Dragged in the preview or the game: its own place (its centre, share of the window)."""
        o = self.settings["overlay"]
        o["timers_xy"], o["timers_pos"] = [fx, fy], "custom"
        if hasattr(self, "timers_pos_var"):
            self.timers_pos_var.set(_(dict(TIMER_SPOTS)["custom"]))
        self._el_dropped("timers")
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_on_changed(self) -> None:
        self.settings["overlay"]["show_timers"] = bool(self.timers_on_var.get())
        if not self.settings["overlay"]["show_timers"]:
            self._timer_board.clear()
        self._save_soon()
        self._tick_overlay(reschedule=False)
        self._timers_page_tick()

    def _timers_spot_changed(self) -> None:
        self._layout_mark()
        key = dict((_(label), k) for k, label in TIMER_SPOTS).get(self.timers_pos_var.get(), "under_today")
        self.settings["overlay"]["timers_pos"] = key
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_slot_changed(self, slot: int) -> None:
        """A slot's choice (off, a perk, the own timer); its countdown stops."""
        names = {_(label): k for k, label in timers.choices()}
        o = self.settings["overlay"]
        now = timers.slots(o)
        now[slot] = names.get(self.timer_slot_vars[slot].get(), "")
        o["timer_slots"] = now
        self._timer_board.clear(slot)                # 1.57.174: this one only – the others ran on for the user
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_own_changed(self) -> None:
        """The own timer's name and seconds (1–3600)."""
        o = self.settings["overlay"]
        o["timer_own_name"] = " ".join(str(self.timer_own_name_var.get()).split())[:8]
        try:
            o["timer_own_s"] = min(timers.OWN_RANGE[1], max(timers.OWN_RANGE[0], int(self.timer_own_s_var.get())))
        except (TypeError, ValueError):
            pass
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_look_changed(self) -> None:
        from .appconst import CHART_LOOKS
        o = self.settings["overlay"]
        o["timers_look"] = dict((_(label), k) for k, label in CHART_LOOKS).get(self.timers_look_var.get(), "classic")
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_backdrop_changed(self) -> None:
        self.settings["overlay"]["timers_backdrop"] = bool(self.timers_backdrop_var.get())
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _hook_row_changed(self) -> None:
        self.settings["overlay"]["hook_row"] = bool(self.hook_row_var.get())
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_auto_unhook_changed(self) -> None:
        self.settings["overlay"]["timers_auto_unhook"] = bool(self.timers_auto_unhook_var.get())
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _chase_stop_on_down_changed(self) -> None:
        self.settings["overlay"]["chase_stop_on_down"] = bool(self.chase_stop_on_down_var.get())
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _timers_sound_changed(self) -> None:
        self.settings["overlay"]["timers_sound"] = bool(self.timers_sound_var.get())
        self._save_soon()

    # ---- 1.57.125: the element "1v1" – the chase clock's scoreboard (duel.py), at the top of the game picture
    def _duel_place(self) -> None:
        """Called by the overlay tick before the elements are moved apart (_el_resolve): shown while the element is
        on and DBD's window is there (or the overlay is edited or tested). 1.57.152 (user: "soll immer angezeigt
        werden wenn es auf an ist und nicht wieder verschwinden"): also without an open round – lobby, menus, after
        the round's end; until then it left with the round unless the clock was running. Only the overlay's master
        switch (and the small-window rule, _overlay_off) still hides it."""
        self._duel_page_tick()
        win = getattr(self, "duel_win", None)
        if win is None:
            return
        o = self.settings["overlay"]
        on = self._chase_on()
        editing = on and self.overlay.editing
        win.set_editing(editing and not self._el_locked("duel"))
        gx, gy, gw, gh = game = self._game_rect()
        forced = getattr(self, "_forced", False)
        if not on or gh <= 0 or not (self.game is not None or editing or forced):
            self._duel_hide()
            return
        chase, now = duel.sample() if editing else (self._chase, time.time())   # the real clock, also in the test
        from .skin import accent_rgba
        accent = self._skin_accent()
        h = duel.height(o, gh)
        figures = tuple(None if v is None else round(v, 1) for v in (chase.now(0, now), chase.now(1, now)))
        key = (h, figures, chase.side, chase.running(), tuple(chase.score), chase.result, duel.names(o), accent,
               win.editing)
        if key != getattr(win, "_key", None):
            win.set_picture(duel.picture(chase, now, h, accent_rgba(accent), duel.names(o), win.editing), key)
        win.opacity = o.get("duel_opacity", o["opacity"])
        self._fade_show("duel", bool(o.get("fade", True)) and not self.overlay.editing)
        x, y = duel.xy(o.get("duel_pos", "top"), game, win.size, o.get("duel_xy"))
        self.worker.duel_rect = self._el_show("duel", win, x, y, win.size)

    def _duel_hide(self) -> None:
        if getattr(self, "duel_win", None) is not None:
            self._fade_hide("duel", bool(self.settings["overlay"].get("fade", True)))
        self.worker.duel_rect = None

    def _duel_dragged(self, x, y) -> None:
        self._layout_mark()
        gx, gy, gw, gh = self._game_rect()
        self._duel_own_place(*layout.media_own(gw, gh, self.duel_win.size, x - gx, y - gy))

    def _duel_own_place(self, fx, fy) -> None:
        """Dragged in the preview or the game: its own place (its centre, share of the window)."""
        o = self.settings["overlay"]
        o["duel_xy"], o["duel_pos"] = [fx, fy], "custom"
        if hasattr(self, "duel_pos_var"):
            self.duel_pos_var.set(_(dict(duel.SPOTS)["custom"]))
        self._el_dropped("duel")
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _duel_on_changed(self) -> None:
        self.settings["overlay"]["show_duel"] = bool(self.duel_on_var.get())
        if not self.settings["overlay"]["show_duel"]:
            self._chase.reset()
        self._save_soon()
        self._tick_overlay(reschedule=False)
        self._duel_page_tick()

    def _duel_spot_changed(self) -> None:
        self._layout_mark()
        key = dict((_(label), k) for k, label in duel.SPOTS).get(self.duel_pos_var.get(), "top")
        self.settings["overlay"]["duel_pos"] = key
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _duel_names_changed(self) -> None:
        o = self.settings["overlay"]
        o["duel_me"] = " ".join(str(self.duel_me_var.get()).split())[:duel.NAME_CHARS]
        o["duel_them"] = " ".join(str(self.duel_them_var.get()).split())[:duel.NAME_CHARS]
        self._save_soon()
        self._tick_overlay(reschedule=False)

    # ---- 1.57.126 (user: "links als eigener Registereintrag"): the page "1v1" of the navigation. FSC-0113: drawn by qt_boards
    def _page_note(self, off: str, hint: str) -> str:
        """The line at the foot of the main card: that the element is off, and what recording a hotkey says – else a hint."""
        said = self._hk_status_var().get()
        if said == _("Zum Ändern anklicken und die neue Tastenkombination drücken."):
            return off or hint
        return f"{off} {said}".strip()

    def _page_chip(self, parent, key: str):
        """The hotkey ``key`` as a key's cap, recorded in place."""
        b = self._hk_button(parent, key)
        b._dbdms_name = _("Taste für „{action}“", action=_(dict(HOTKEY_LABELS)[key]))
        b._dbdms_tip = lambda name=b._dbdms_name: name + "\n" + _("Zum Ändern anklicken und die neue Tastenkombination drücken.")
        b.pack(side="left")
        return b

    def _page_switch(self, card, key, text, tip, var, command, head=False):
        """A row "words … switch" of a card, or the switch beside its title."""
        b = self._reg(key, ui.switch(ui.Checkbutton(card, text=text, variable=var, command=command)))
        b._dbdms_tip = lambda: tip
        if head:
            ui.look(b, "head")
        b.pack(anchor="w")
        return b

    def _page_place(self, f, el: str, spots, pos_var, pos_changed, more=lambda card: None):
        """The card "Anzeige im Spiel": where the element stands, its size and opacity – the values of the overlay page, each
        shown and changed in both places. ``more(card)``: what stands between the position and the sliders. Returns the card."""
        card = ui.board(ui.LabelFrame(f, text=_("Anzeige im Spiel"), padding=8), "rows")
        card.pack(fill="x")
        go = ui.look(ui.Button(card, text=_("Im Overlay …"), command=lambda: self._page_overlay(el)), "head")
        go._dbdms_tip = lambda: _("Dort lässt es sich auch mit der Maus verschieben.")
        go.pack(side="right")
        self._page_choice(card, el + ".pos", _("Position"), pos_var, spots, pos_changed)
        more(card)
        lo, hi, now = self._sel_range(el)
        o = self.settings["overlay"]
        size = ui.DoubleVar(value=round(now))
        see = ui.DoubleVar(value=round(float(o.get(OPACITY_KEYS[el], o["opacity"])) * 100))
        self.__dict__.setdefault("_page_sliders", {})[el] = (size, see)
        for key, label, var, a, b, cmd in (
                (".size", _("Grösse"), size, lo, hi, lambda: self._set_size(el, float(size.get()))),
                (".opacity", _("Deckkraft"), see, 25, 100, lambda: self._set_opacity(el, float(see.get())))):
            self._slider(card, label, var, a, b, cmd, key=el + key)
            ui.board(card.winfo_children()[-1], "slider")
        return card

    def _page_choice(self, card, key, label, var, entries, changed):
        row = ui.board(ui.Frame(card), "field")
        row.pack(fill="x")
        ui.Label(row, text=label).pack(side="left")
        cb = self._reg(key, ui.Combobox(row, textvariable=var, state="readonly", values=[_(t) for _k, t in entries]))
        cb._dbdms_name = label
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda e: changed())

    def _page_sliders_follow(self, el: str) -> None:
        """Size and opacity as they are now – changed on the overlay page, by a stored layout or in the game."""
        both = self.__dict__.get("_page_sliders", {}).get(el)
        if both is None:
            return
        o = self.settings["overlay"]
        for var, now in zip(both, (self._sel_range(el)[2], float(o.get(OPACITY_KEYS[el], o["opacity"])) * 100)):
            if round(var.get()) != round(now):
                var.set(round(now))

    def _page_overlay(self, el: str) -> None:
        """To the overlay page with this element picked."""
        self._select(el)
        if getattr(self, "qt", None) is not None:
            self.qt.show_page("overlay")

    def _tab_duel(self):
        """The 1v1 page (FSC-0113, draft A): the board – each side a row that fills with its time, its name to write over –, the
        clock's three buttons with their hotkeys, the last rounds, the element's place, and what the colours mean. Built after the
        overlay page (its variables)."""
        outer, f = self._scroll_tab()
        ui.board(f, "plan", main=2)
        o = self.settings["overlay"]
        board = ui.board(ui.LabelFrame(f, text=_("Anzeigetafel"), padding=8), "rows")
        board.pack(fill="x")
        self.duel_board = board                            # what the introduction points at (tour), as the others of this page
        self._page_switch(board, "duel.on", _("Im Spiel"), _("1v1-Anzeigetafel im Spiel zeigen"), self.duel_on_var,
                          self._duel_on_changed, head=True)
        self.duel_me_var = ui.StringVar(value=str(o.get("duel_me", "")))
        self.duel_them_var = ui.StringVar(value=str(o.get("duel_them", "")))
        self.duel_rows = []
        for side, (key, var) in enumerate((("duel.me", self.duel_me_var), ("duel.them", self.duel_them_var))):
            var.trace_add("write", lambda *a: self._duel_names_changed())
            row = ui.board(ui.Frame(board), "row", least=88, tall=136)
            row.pack(fill="x")
            left = ui.board(ui.Frame(row), "part")
            left.pack(side="left")
            points = ui.look(ui.Label(left, text="0"), "score", side)
            points.pack(side="left")
            who = ui.board(ui.Frame(left), "stack")
            who.pack(side="left")
            name = self._reg(key, ui.look(ui.Entry(who, textvariable=var), "name"))
            name._dbdms_placeholder = _(duel.SIDES[side])
            name._dbdms_tip = lambda: _("Leer = „ICH“ und „GEGNER“. Höchstens 12 Zeichen je Name.")
            name.pack()
            says = ui.look(ui.Label(who, text=" "), "short", _("Punkt geholt") + " · " + _("ist als Nächstes dran"))
            says.pack()
            clock = ui.look(ui.Label(row, text=""), "figure", "00:00.0", 20, 0.28)
            clock.pack(side="right")
            ui.fill(row, lambda side=side: self._duel_share(side))
            self.duel_rows.append((points, says, clock))
        self.duel_keys = row = ui.board(ui.Frame(board), "shares", shares=(2, 1, 1))
        row.pack(fill="x")
        self.duel_btns = []
        for text, key, cmd in ((_("Chase starten"), "chase_toggle", self.chase_toggle), (_("Seite wechseln"), "chase_swap", self.chase_swap),
                               (_("Zurücksetzen"), "chase_reset", self.chase_reset)):
            one = ui.board(ui.Frame(row), "keyed")
            one.pack(side="left")
            b = ui.Button(one, text=text, command=cmd)
            b._dbdms_tip = lambda label=dict(HOTKEY_LABELS)[key]: tooltip.tip_for_label(_(label))      # as its hotkey says it
            b.pack(side="left")
            self._page_chip(one, key)
            self.duel_btns.append(b)
        ui.primary(self.duel_btns[0])
        self.duel_turn_var = ui.StringVar(value="")
        ui.Label(board, textvariable=self.duel_turn_var, style="Dim.TLabel").pack(anchor="w")

        last = ui.board(ui.LabelFrame(f, text=_("Letzte Runden"), padding=8), "rows")
        last.pack(fill="x")
        self.duel_rounds = ui.Rounds(last)
        self.duel_rounds.pack(fill="x")

        self.duel_place = self._page_place(f, "duel", duel.SPOTS, self.duel_pos_var, self._duel_spot_changed)

        auto = ui.board(ui.LabelFrame(f, text=_("Automatik und Farben"), padding=8), "rows")
        auto.pack(fill="x")
        self.chase_stop_on_down_var = ui.BooleanVar(value=bool(o.get("chase_stop_on_down", False)))
        self._page_switch(auto, "duel.stop_on_down", _("Bei einem Down stoppen"), _("Chase-Uhr bei einem Down automatisch stoppen"),
                          self.chase_stop_on_down_var, self._chase_stop_on_down_changed)
        for state, text in (("ok", _("länger als der Gegner")), ("warn", _("höchstens 10 s darunter")), ("err", _("weiter darunter"))):
            ui.look(ui.Label(auto, text=text), "dot", state).pack(anchor="w")
        self._duel_page_tick()
        return outer

    def _duel_share(self, side: int) -> tuple:
        """How far a side's row is filled: its time as a share of the longer one."""
        now = time.time()
        both = [self._chase.now(s, now) for s in (0, 1)]
        longest = max((v for v in both if v is not None), default=0)
        return (both[side] / longest if both[side] and longest else 0.0), f"side{side}"

    def _duel_page_tick(self) -> None:
        """The page's figures (set only when they changed; the overlay tick calls it four times a second)."""
        if not hasattr(self, "duel_rows"):
            return
        c, now = self._chase, time.time()
        on, running = self._chase_on(), c.running()
        both = (c.now(0, now), c.now(1, now))
        for side, (points, says, clock) in enumerate(self.duel_rows):
            mine, decided = both[side], c.result in (0, 1) and not running
            tone = ("ok" if c.result == side else "err") if decided else \
                {"good": "ok", "bad": "err"}.get(t := timers.chase_tone(mine, both[1 - side]), t) if running and side == c.side else \
                "" if side == c.side and mine is not None else "off"
            words = [_("Punkt geholt")] if decided and c.result == side else [_("Unentschieden")] if c.result == -1 and not running else []
            if on and side == c.side:
                words.append(_("läuft") if running else _("ist als Nächstes dran"))
            _text(points, str(min(99, c.score[side])))
            _text(says, " · ".join(words) or " ")
            _text(clock, timers.chase_clock(mine) if mine is not None else "–:––.–")
            ui.level(clock, tone)
        _text(self.duel_btns[0], _("Chase stoppen") if running else _("Chase starten"))
        for b in self.duel_btns:
            _works(b, on)
        self.duel_rounds.data = {"rows": list(c.rounds), "names": duel.names(self.settings["overlay"])}
        note = self._page_note("" if on else _("Aus – der Schalter oben (oder „1v1“ in der Overlay-Liste) schaltet die Chase-Uhr ein."),
                               _("Die längere Chase bekommt den Punkt."))
        if note != self.duel_turn_var.get():
            self.duel_turn_var.set(note)
        self._page_sliders_follow("duel")

    # ---- 1.57.127 (user picked "Timer-Einstellungen ebenfalls als eigene Seite links"): the page "Timer"
    def _tab_timers(self):
        """The timers' page (FSC-0113): one row per slot – its symbol, what it counts, the own timer's name and seconds where a slot
        counts it, the time left, start and hotkey –, the card's place and look in the game (the same values as on the overlay
        page) and the automation (sound, hook stages, start on an unhook)."""
        outer, f = self._scroll_tab()
        ui.board(f, "plan", main=1)
        o = self.settings["overlay"]
        from .appconst import CHART_LOOKS
        starts = dict(HOTKEY_LABELS)                       # "Timer 1 starten" … – the hotkeys' own names
        self.timers_card = card = ui.board(ui.LabelFrame(f, text=_("Countdowns"), padding=8), "rows")
        card.pack(fill="x")
        self._page_switch(card, "timers.on", _("Im Spiel"), _("Timer-Karte im Spiel zeigen"), self.timers_on_var, self._timers_on_changed,
                          head=True)
        names = dict(timers.choices())
        self.timer_own_name_var = ui.StringVar(value=str(o.get("timer_own_name", "")))
        self.timer_own_s_var = ui.StringVar(value=str(timers.own_seconds(o)))
        for var in (self.timer_own_name_var, self.timer_own_s_var):
            var.trace_add("write", lambda *a: self._timers_own_changed())
        self.timer_slot_vars, self.timer_live, self.timer_icons, self.timer_own_rows, self.timer_start_btns = [], [], [], [], []
        for i, sid in enumerate(timers.slots(o)):
            row = ui.board(ui.Frame(card), "row", least=64, tall=300)
            row.pack(fill="x")
            left = ui.board(ui.Frame(row), "part")
            left.pack(side="left")
            icon = ui.Label(left, text="")
            icon._dbdms_pil = None
            icon.pack(side="left")
            self.timer_icons.append(icon)
            var = ui.StringVar(value=_(names.get(sid, names[""])))
            self.timer_slot_vars.append(var)
            cb = ui.look(ui.Combobox(left, textvariable=var, state="readonly", values=[_(t) for _k, t in timers.choices()]), "name")
            cb._dbdms_name = _("Timer {n}", n=i + 1)
            cb.pack(side="left")
            cb.bind("<<ComboboxSelected>>", lambda e, n=i: self._timers_slot_changed(n))
            own = ui.board(ui.Frame(row), "part")          # the own timer: one name and one time, whichever slots count it
            more = "" if i == 0 else f".{i + 1}"
            name = self._reg("timers.own_name" + more, ui.look(ui.Entry(own, textvariable=self.timer_own_name_var), "wide", 110))
            name._dbdms_placeholder = _("Name")
            name.pack(side="left")
            secs = self._reg("timers.own_s" + more, ui.look(ui.Entry(own, textvariable=self.timer_own_s_var), "wide", 60))
            secs._dbdms_placeholder = _("Sekunden")
            secs.pack(side="left")
            ui.Label(own, text=_("s")).pack(side="left")
            self.timer_own_rows.append(own)
            right = ui.board(ui.Frame(row), "part")
            right.pack(side="right")
            if i == 0:
                self.timers_keys = right
            live = ui.look(ui.Label(right, text=""), "figure", "00:00")
            live.pack(side="left")
            self.timer_live.append(live)
            b = ui.look(ui.glyph(ui.Button(right, text=_(starts[f"timer_{i + 1}"]), command=lambda n=i: self.timer_start(n)), "play"),
                        "sign")
            b.pack(side="left")
            self.timer_start_btns.append(b)
            self._page_chip(right, f"timer_{i + 1}")
            ui.fill(row, lambda n=i: self._timer_share(n))
        foot = ui.board(ui.Frame(card), "row")
        foot.pack(fill="x")
        self.timers_state_var = ui.StringVar(value="")
        ui.Label(foot, textvariable=self.timers_state_var, style="Dim.TLabel").pack(side="left")
        both = ui.board(ui.Frame(foot), "part")
        both.pack(side="right")
        b = self.timers_clear_btn = ui.look(ui.Button(both, text=_("Alle zurücksetzen"), command=self.timer_clear), "quiet")
        b._dbdms_tip = lambda: tooltip.tip_for_label(_(dict(HOTKEY_LABELS)["timer_clear"]))
        b.pack(side="left")
        self._page_chip(both, "timer_clear")

        self.timers_place = place = self._page_place(f, "timers", TIMER_SPOTS, self.timers_pos_var, self._timers_spot_changed,
                                 lambda c: self._page_choice(c, "timers.look", _("Aussehen"), self.timers_look_var, CHART_LOOKS,
                                                             self._timers_look_changed))
        self._page_switch(place, "timers.backdrop", _("Dunkle Fläche"), _("Dunkle Fläche hinter den Timern"), self.timers_backdrop_var,
                          self._timers_backdrop_changed)

        self.timers_auto = auto = ui.board(ui.LabelFrame(f, text=_("Automatik"), padding=8), "rows")
        auto.pack(fill="x")
        self.timers_sound_var = ui.BooleanVar(value=bool(o.get("timers_sound", True)))
        self._page_switch(auto, "timers.sound", _("Ton am Ende"), _("Ton, wenn ein Timer abgelaufen ist"), self.timers_sound_var,
                          self._timers_sound_changed)
        # 1.57.121: two check marks that use the survivors' states read from DBD's list (hookstate.py)
        self.timers_auto_unhook_var = ui.BooleanVar(value=bool(o.get("timers_auto_unhook", False)))
        self._page_switch(auto, "timers.auto_unhook", _("Unhook automatisch starten"), _("Unhook-Timer beim Abhängen automatisch starten"),
                          self.timers_auto_unhook_var, self._timers_auto_unhook_changed)
        self.hook_row_var = ui.BooleanVar(value=bool(o.get("hook_row", False)))
        self._page_switch(auto, "timers.hook_row", _("Hook-Stufen zeigen"), _("Hook-Stufen der Survivor in der Karte (als Killer)"),
                          self.hook_row_var, self._hook_row_changed)
        ui.folded(ui.Label(auto, text=_(
            "Dafür liest Fog Scout während der Runde DBDs Survivor-Liste links im Bild: nur Bildschirmpixel dieser "
            "Liste (Symbole und Striche, keine Namen), nichts aus dem Spiel selbst. Ein Wechsel zählt nach zwei "
            "gleichen Blicken, also nach etwa einer Sekunde. Gilt für DBDs übliche HUD-Grösse."),
            style="Dim.TLabel")).pack(anchor="w")
        self._timers_page_tick()
        return outer

    def _timer_total(self, slot: int):
        """The seconds a slot counts, or None (off)."""
        o = self.settings["overlay"]
        sid = timers.slots(o)[slot]
        return None if not sid else timers.own_seconds(o) if sid == timers.OWN else timers.presets()[sid].seconds

    def _timer_share(self, slot: int) -> tuple:
        """How far a slot's row is filled: what is left of its time."""
        run = self._timer_board.running_for(slot)
        left = self._timer_board.left(slot, time.time()) if run else None
        return (left / run if left else 0.0), "accent"

    def _timers_page_tick(self) -> None:
        """The page's rows (set only when they changed; the overlay tick calls it four times a second): each slot's symbol and the
        time left – at rest its whole time, dimmed."""
        if not hasattr(self, "timers_state_var"):
            return
        now = time.time()
        _works(self.timers_clear_btn, self._timers_on())
        for i, sid in enumerate(timers.slots(self.settings["overlay"])):
            _works(self.timer_start_btns[i], self._timers_on() and bool(sid))
            left = self._timer_board.left(i, now) if sid else None
            total = self._timer_total(i)
            _text(self.timer_live[i], "–" if total is None else timers.clock(total if left is None else left))
            ui.level(self.timer_live[i], "off" if left is None else "")
            pic = _page_icon(timers.ICONS.get(sid, ""))
            if pic is not self.timer_icons[i]._dbdms_pil:
                self.timer_icons[i]._dbdms_pil = pic
            own = self.timer_own_rows[i]
            if bool(own.winfo_manager()) != (sid == timers.OWN):
                own.pack(side="left") if sid == timers.OWN else own.pack_forget()
        note = self._page_note("" if self._timers_on() else _(
            "Aus – der Schalter oben (oder „Timer“ in der Overlay-Liste) schaltet die Timer ein."),
            _("Ein zweiter Druck startet neu. Zeiten der höchsten Stufe laut Dead by Daylight Wiki."))
        if note != self.timers_state_var.get():
            self.timers_state_var.set(note)
        self._page_sliders_follow("timers")
