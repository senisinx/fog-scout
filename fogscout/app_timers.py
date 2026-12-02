"""The overlay element "Timer" (user's wish): countdowns started by a hotkey (timers.py) as one card in a black bar –
stacked like "Heute", the music and the charts (layout.place_cards, the same for the preview). Shown while a round
is open (never in the lobby), or while a timer still runs.

Only local: a hotkey starts a slot, the card counts down, a sound may say it ran out (like the lobby notice,
app_lobby._notify) – nothing goes to the game. 1.57.121 (user's wish, three check marks, all off by default): the
worker reads the survivors' states from DBD's survivor list (hookstate.py – screen pixels of the list only) and posts
"hooks": the hook stages as a row of the card (as the killer), an unhook starts the unhook timers, a down stops the
running 1v1 chase.

Mixin of App (app.py) – the methods use App's attributes. Imports no other mixin (tests/test_mixins.py)."""
from __future__ import annotations

import logging
import time

from . import charts, layout, timers
from .appconst import TIMER_SPOTS
from .capture import IS_WIN
from .i18n import _

log = logging.getLogger("fogscout")


def look_of(o: dict, accent) -> charts.Look:
    """The look the settings ask for (overlay.timers_look / timers_backdrop) – always one row per timer."""
    style = o.get("timers_look", "classic")
    return charts.Look(accent, bool(o.get("timers_backdrop", True)), style if style in charts.LOOKS else "classic",
                       True)


def picture(o: dict, items, gh: int, avail: float, accent, editing: bool = False):
    """The card of ``items`` (timers.rows) for a game ``gh`` px tall in ``avail`` px of room (App and preview)."""
    from .overlay_render import add_border
    from .skin import accent_rgba
    pic = charts.draw(items, timers.card_width(o, gh, avail), look_of(o, accent_rgba(accent)))
    return add_border(pic, _("TIMER")) if editing else pic


class TimersCard:
    def _timers_init(self):
        self.timers_win = None
        self._timer_board = timers.TimerBoard()
        self._chase = timers.Chase()                       # 1.57.117: the 1v1 chase clock
        self._hook_seen = None                             # 1.57.121: (gen, stages, states) the worker last read
        self._hook_endgame = None                          # 1.57.123: the Endgame Collapse bar the worker saw
        self._timers_box = None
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

    def timer_clear(self) -> None:
        """Hotkey "Timer zurücksetzen": every countdown back to idle."""
        self._timer_board.clear()
        self._tick_overlay(reschedule=False)

    # ---- 1.57.117: the 1v1 chase clock (hotkeys chase_toggle / chase_swap / chase_reset)
    def _chase_on(self) -> bool:
        o = self.settings["overlay"]
        return bool(o.get("show_timers", False)) and bool(o.get("chase_on", False))

    def chase_toggle(self) -> None:
        """Hotkey: start the chase of the side whose turn it is, or stop it – a stopped chase counts for the round."""
        if not self._chase_on():
            return
        self._chase.toggle(time.time())
        self._chase_keep()
        self._tick_overlay(reschedule=False)

    def chase_swap(self) -> None:
        """Hotkey: the other side's turn (a running chase is stopped first)."""
        if not self._chase_on():
            return
        self._chase.swap(time.time())
        self._chase_keep()
        self._tick_overlay(reschedule=False)

    def chase_reset(self) -> None:
        self._chase.reset()
        self._tick_overlay(reschedule=False)

    def _chase_keep(self) -> None:
        """The chases stopped since the last call go to the open round (history.Round.chases), else nowhere."""
        done = self._chase.take_done()
        if done and self._hist is not None:
            self._hist.setdefault("chases", []).extend([side, s] for side, s in done)

    # ---- 1.57.121: the survivors' states read from DBD's list (worker._hook_look → "hooks")
    def _hook_role(self):
        """The user's role in the open round: "killer", "survivor" or None (not known)."""
        return (self._hist or {}).get("role") or None

    def _hooks_want(self) -> None:
        """Tell the worker whether to look at the survivor list: only while one of the three check marks needs it."""
        o = self.settings["overlay"]
        want = self._timers_on() and bool(o.get("hook_row", False) or o.get("timers_auto_unhook", False)
                                          or (o.get("chase_stop_on_down", False) and o.get("chase_on", False)))
        role = self._hook_role()
        self.worker.hook_wanted = bool(want)
        self.worker.hook_killer = None if role is None else role == "killer"

    def _hooks_event(self, d: dict) -> None:
        """The worker confirmed a change in the survivor list of the round on display: remember the stages; an
        unhook starts every slot set to the unhook protection, a down stops the running chase (as its hotkey would)
        – each only with its check mark."""
        o = self.settings["overlay"]
        self._hook_seen = (d.get("gen"), tuple(d.get("stages") or ()), tuple(d.get("states") or ()))
        # 1.57.123: the Endgame Collapse bar ("orange" / "grey"); kept for the unhook time once its value is known –
        # the timer stays at the wiki's 10 s until then
        self._hook_endgame = d.get("endgame")
        if self._timers_on():
            now = time.time()
            for event, _row in d.get("events") or ():
                if event == "unhook" and o.get("timers_auto_unhook", False) and "unhook" in timers.presets():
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
        if seen is None or self._hist is None or seen[0] != self._watch_gen:
            return timers.hook_row()
        return timers.hook_row(seen[1], seen[2])

    def _timers_rows(self, now: float, sample: bool) -> list:
        """The card's rows: the countdowns, then (overlay.chase_on) the two rows of the 1v1, then (overlay.hook_row,
        as the killer) the hook stages – there with the check mark whatever was read, so the card keeps its size."""
        o = self.settings["overlay"]
        out = timers.sample(o) if sample else timers.rows(o, self._timer_board, now)
        if o.get("chase_on", False):
            out = out + (timers.chase_sample() if sample else timers.chase_rows(self._chase, now))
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
        if win is None:
            return None
        now = time.time()
        self._timers_ring(now)
        on = self._timers_on()
        editing = on and self.overlay.editing
        win.set_editing(editing and not self._el_locked("timers"))
        spot = o.get("timers_pos", "under_today")
        gx, gy, gw, gh, show = self._media_ctx or (0, 0, 0, 0, False)
        bar = layout.bar_width(gw, gh) if gh else 0
        forced = getattr(self, "_forced", False)
        fade = bool(o.get("fade", True)) and not editing
        live = self._hist is not None or self._timer_board.running(now) or self._chase.running()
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
        self._timer_board.clear()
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

    def _chase_on_changed(self) -> None:
        self.settings["overlay"]["chase_on"] = bool(self.chase_on_var.get())
        if not self.settings["overlay"]["chase_on"]:
            self._chase.reset()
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
