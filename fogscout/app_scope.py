"""Mixin of App: "Minimal / Alles" (FSC-0081) – ``set_scope`` puts a scope into effect, what belongs to it stands in scope.py.

"Minimal" has no thread, no timer and no window for what is off: the ways are those of the start (``*_init``) and of each
function's own switch, called with ``save=False`` – the values are scope's alone."""
from __future__ import annotations

import logging
import time

from . import inputs, scope
from .i18n import _

log = logging.getLogger("fogscout")
AGAIN_S = 30.0                  # a wish that could not be saved when its time had come: the next try
# the tick boxes of scope.OFF: App's variable -> path (the messages: App.notify_vars, by key; "sysinfo": a list)
BOXES = {"waiting_var": "overlay.show_waiting", "record_var": "overlay.show_record", "streak_var": "overlay.show_streak",
         "last_round_var": "overlay.show_last_round", "notes_var": "overlay.show_notes", "score_show_var": "overlay.show_score",
         "score_var": "score_track", "hud_result_var": "hud_result",
         "hook_row_var": "overlay.hook_row", "timers_auto_unhook_var": "overlay.timers_auto_unhook",
         "chase_stop_on_down_var": "overlay.chase_stop_on_down", "today_var": "overlay.show_today",
         "media_var": "overlay.show_media", "inputs_on_var": "overlay.show_inputs", "loadouts_on_var": "overlay.show_loadouts",
         "charts_on_var": "overlay.show_charts", "timers_on_var": "overlay.show_timers", "duel_on_var": "overlay.show_duel",
         "off_notify_var": "official_notify", "off_open_var": "official_open_after_dbd", "rec_on_var": "rec_on",
         "rec_scenes_var": "rec_scenes", "yt_on_var": "youtube_on", "sp_on_var": "spotify_on", "cl_on_var": "claude_on",
         "cl_editor_var": "claude_editor", "cl_image_var": "claude_image", "cl_frame_var": "claude_frame",
         "cl_stats_var": "claude_stats"}
# the elements' windows: their function, what makes them, each one's attribute of App, its name for the fading, its rectangle
WINDOWS = (("sysinfo", "_hud_windows", (("hud", "hud", "hud_rect"), ("today_win", "today", "today_rect"),
                                        ("media_win", "music", "media_rect"))),
           ("inputs", "_inputs_window", (("inputs_win", "inputs", "inputs_rect"),)),
           ("loadouts", "_loadouts_window", (("loadouts_win", "loadouts", "loadouts_rect"),)),
           ("charts", "_charts_window", (("charts_win", "charts", "charts_rect"),)),
           ("timers", "_timers_windows", (("timers_win", "timers", "timers_rect"), ("duel_win", "duel", "duel_rect"))))


class ScopeMixin:
    DONE, WAITS, FAILED = "done", "waits", "failed"            # what set_scope answers
    _scope_next = 0.0
    _scope_runs = None              # is what runs that of "Minimal"? None = not looked yet (as it was started)
    scope_changed = ()              # called with "minimal"/"all" after every change, in the window's thread (step M2)

    def _minimal(self) -> bool:
        """"Minimal" is in effect (not only wanted)."""
        return scope.minimal(self.settings)

    def set_scope(self, mode: str) -> str:
        """"minimal" or "all". DONE: in effect. WAITS: for the end of what ``scope_waits`` names – the wish is saved, the
        next start would fulfil it too; asking for the scope in effect takes it back. FAILED: the settings cannot be saved,
        nothing changed (said in the log)."""
        if mode not in (scope.ALL, scope.MINIMAL):
            raise ValueError(mode)
        data, was = self.settings.data, scope.named(self.settings)
        there = self._minimal() == (mode == scope.MINIMAL)
        if not there and not self._scope_busy():
            return self.DONE if self._scope_go(mode) else self.FAILED
        if mode != was:
            data[scope.KEY] = mode
            if not self.settings.save():
                data[scope.KEY] = was
                self._scope_unsaved()
                return self.FAILED
        return self.DONE if there else self.WAITS

    def set_scope_extra(self, name: str, on: bool) -> str:
        """Add the function ``name`` (one with a ``choice`` in scope.FEATURES: "loadouts") to "Minimal", or take it out.
        "Alles" keeps its own switch. DONE or FAILED; at once, like the switch of an element."""
        data, key = self.settings.data, scope.extra(name).choice
        was, data[key] = data.get(key, False), bool(on)
        if not self.settings.save():
            data[key] = was
            self._scope_unsaved()
            return self.FAILED
        if self._minimal():
            scope.hold(data)
            self._scope_run(self._scope_boxes, self._scope_windows)
            if on:
                getattr(self, f"_{name}_tell", lambda: None)()          # what it reads, said once
            self._tick_overlay(reschedule=False)
        return self.DONE

    def _scope_busy(self) -> tuple:
        """What a change would wait for now: "round", "recording" (one that was asked for, too; its file is made and filed before
        the recorder takes the next order)."""
        rec = self.recorder
        records = rec.recording or rec.held or rec.starting
        return (("round",) if self._hist is not None else ()) + (("recording",) if records else ())

    def scope_waits(self) -> tuple:
        """What the change asked for waits for; () = none is asked for, or it comes with the next tick."""
        return self._scope_busy() if self._minimal() != (scope.wanted(self.settings) == scope.MINIMAL) else ()

    def _scope_tick(self):
        """Every tick: what "Minimal" keeps off stays off, whoever switched it on; a wish is fulfilled when its time has come."""
        data = self.settings.data
        on = scope.minimal(data)
        if on:
            scope.hold(data)
        want = scope.wanted(data)
        if on != (want == scope.MINIMAL) and time.monotonic() >= self._scope_next and not self._scope_busy():
            self._scope_next = time.monotonic() + AGAIN_S
            if self._scope_go(want):
                self._scope_next = 0.0
        elif self._scope_runs not in (None, on) and not self._scope_busy():      # the settings were replaced, and no restart came
            self._scope_apply()
        if self._scope_runs is None:
            self._scope_runs = on
        if scope.minimal(data):
            self._scope_game()

    def _scope_unsaved(self):
        self._log(_("Die Einstellungen konnten nicht gespeichert werden – nichts geändert."), "Fehler")

    def _scope_go(self, mode: str) -> bool:
        data, was = self.settings.data, scope.named(self.settings)
        there, back = (scope.minimise, scope.restore) if mode == scope.MINIMAL else (scope.restore, scope.minimise)
        there(data)
        if not self.settings.save():
            back(data)
            data[scope.KEY] = was
            self._scope_unsaved()
            return False
        self._scope_apply()
        return True

    def _scope_apply(self):
        """What runs becomes that of the scope in effect. Saves nothing."""
        self._scope_runs = self._minimal()
        mode = scope.MINIMAL if self._scope_runs else scope.ALL
        log.info("Umfang: %s", mode)
        self._scope_run(self._scope_boxes, self._scope_lines, self._scope_recorder, self._scope_sources, self._scope_windows,
                        self._scope_links, self._hk_restart, lambda: self._tick_overlay(reschedule=False),
                        *(lambda fn=fn: fn(mode) for fn in self.scope_changed))

    @staticmethod
    def _scope_run(*steps):
        for step in steps:
            try:                                       # each on its own: one that raises leaves nothing of the others running
                step()
            except Exception:
                log.exception("Umfang")

    # ---- the steps, the same for both ways
    def _scope_boxes(self):
        data = self.settings.data
        for name, path in BOXES.items():
            getattr(self, name).set(bool(scope.now(data, path)))
        for key, var in self.notify_vars.items():
            if key in scope.OFF:
                var.set(bool(data.get(key)))
        from .appconst import HUD_SIDES
        self.sysinfo_var.set(_(dict(HUD_SIDES).get(data.get("sysinfo", "off"), "")))

    def _scope_lines(self):
        """What the map's card holds besides its name and the time of the round."""
        if self._minimal():
            self._timer_board.clear()
            self._chase.reset()
        else:
            self._score_icons_load()
        self._update_record()
        self._update_score()
        self._update_memo()

    def _scope_game(self):
        """The recorder rests. Whether DBD runs it hears all the same: what it does once per DBD start stays done until DBD closes."""
        self.recorder.set_game(self.game is not None and not self.simulate, rest=True)

    def _scope_recorder(self):
        """"Minimal" is to OBS as if DBD were closed: our replay buffer and the recording process end, and OBS goes
        from our profile back to the user's (docs/regeln/obs.md, as after every game). Copies already begun go on."""
        self._rec_setting(save=False)
        self._scene_sent = None
        if self._minimal():
            self._scope_game()
            self.overlay.set_rec(False)
            writer = getattr(self, "_overlay_writer", None)
            if writer is not None:
                writer.submit([], (0, 0), None)
        else:
            self._rec_tick()

    def _scope_sources(self):
        """The threads that read the system values, the music and the keys."""
        self._inputs_hide(stop_reading=True)
        for source in (self.sysmon, self.media, self.inputs):
            source.stop()
        self._sources_start()
        self.inputs = inputs.Reader()                  # its thread begins with the first look

    def _scope_windows(self):
        for name, make, wins in WINDOWS:
            there = any(getattr(self, attr) is not None for attr, _fade, _rect in wins)
            if scope.has(self.settings, name):
                if not there:
                    getattr(self, make)()
                continue
            for attr, fade, rect in wins:
                win = getattr(self, attr)
                if win is not None:
                    self._fade_stop(fade)
                    setattr(self, attr, None)
                    win.destroy()
                setattr(self.worker, rect, None)

    def _scope_links(self):
        """Spotify, YouTube and the AI services."""
        from . import askai
        askai.recheck()
        self._claude_setting(save=False)
        self._youtube_setting(save=False)
        self._youtube_start()
        if self._minimal():
            self.spotify.quit()
        else:
            self._spotify_init()
