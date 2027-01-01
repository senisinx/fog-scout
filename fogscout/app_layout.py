"""Overlay layout, part of App (1.65): undo of place/size changes, one layout per DBD window size, arrow keys in
the preview. Pure logic in layoutmem.py."""
from __future__ import annotations

import copy
import time

from . import layout, layoutmem
from .appconst import SELECTABLE
from .config import HUD_SHOWN
from .i18n import N_, _

CAP_FIT = 0.97             # 1.8.24: shown below 97 % of the asked size = the bar holds the element back
SIZE_SETTLE = 2.0          # s a new window size must stay before its layout is loaded (no switch while resizing)
# 1.46.8: options that only do something in a black bar beside the picture – (key in _qt_reg, its usual state)
BAR_OPTIONS = (("ov.keep_bar", "normal"), ("ov.grow", "normal"), ("ov.fill_bar", "normal"),
               ("ov.bar_align.label", "normal"), ("ov.bar_align", "readonly"), ("ov.limits", "normal"),
               ("ov.limits_same", "normal"), ("ov.limits_reset", "normal"))


# 1.44.1: right click on an element in edit mode puts it back – the overlay keys of its usual place (config.DEFAULTS)
RESET_KEYS = {"map": ("anchor",), "today": ("today_pos", "today_xy"), "music": ("media_pos", "media_xy"),
              "text": ("info_pos", "info_xy"), "inputs": ("inputs_pos", "inputs_xy"),
              "loadouts": ("loadouts_pos", "loadouts_xy"), "charts": ("charts_pos", "charts_xy"),
              "timers": ("timers_pos", "timers_xy"), "duel": ("duel_pos", "duel_xy")}
RESET_NAMES = {"map": N_("Karte"), "hud": N_("Systemwerte"), "today": N_("Heute"), "music": N_("Musik"),
               "text": N_("Infos"), "inputs": N_("Eingaben"), "loadouts": N_("Loadouts"), "charts": N_("Diagramme"),
               "timers": N_("Timer"), "duel": N_("1v1")}
# 1.46: the overlay editor – the map's corners of the quick places are its preset anchors (they follow the bar)
MAP_CORNERS = {(0, 0): "top-left", (2, 0): "top-right", (0, 2): "bottom-left", (2, 2): "bottom-right"}
CELL_TOL = 0.006             # share of the game height: an element this close to a quick place is "there"
LOCKED_TOO = ("place", "resize", "nudge")       # preview acts a locked element ignores


class LayoutMemory:
    def _layout_init(self):
        self._undo = layoutmem.UndoStack()
        self._layout_seen = (None, 0.0)          # (window size, since) – a new size must settle first
        self._layout_auto = None                 # FSC-0082: (window size, "loaded" / "preset") – how its layout came
                                                 # into use at the last change of size (the presets' status line)

    # ---------------------------------------------------------------- undo
    def _layout_mark(self):
        """Before a change of place or size: remember the layout (one step per gesture)."""
        if getattr(self, "_layout_applying", False):
            return
        self._undo.mark(layoutmem.snapshot(self.settings.data), time.monotonic())
        self._undo_btn_state()

    def _el_reset(self, name):
        """1.44.1: one element back to its usual place (right click on it in edit mode, game or preview) – one undo
        step; the others stay where they are ("Zurücksetzen" only ever put the map back)."""
        from .config import DEFAULTS
        if name not in RESET_NAMES:
            return
        self._layout_mark()
        data = self.settings.data
        o = data.setdefault("overlay", {})
        if name == "hud":
            if data.get("sysinfo") == "custom":
                data["sysinfo"] = DEFAULTS["sysinfo"]
            data["sysinfo_pos"] = copy.deepcopy(DEFAULTS["sysinfo_pos"])
        else:
            for k in RESET_KEYS[name]:
                o[k] = copy.deepcopy(DEFAULTS["overlay"][k])
        self._drop_order = [n for n in getattr(self, "_drop_order", []) if n != name]
        getattr(self, "_el_shift", {}).pop(name, None)
        self._layout_apply(layoutmem.snapshot(data))      # every control that shows it, saved, one tick
        self._log(_("{name} wieder an seinem üblichen Platz.", name=_(RESET_NAMES[name])), "Overlay")

    def undo_layout(self):
        """Button "Rückgängig" / Ctrl+Z on the overlay page: the layout before the last change."""
        snap = self._undo.undo(layoutmem.snapshot(self.settings.data))
        if snap is None:
            self._log(_("Nichts rückgängig zu machen."), "Overlay")
        else:
            self._layout_apply(snap)
            self._log(_("Position/Grösse rückgängig gemacht."), "Overlay")
        self._undo_btn_state()

    def _undo_btn_state(self):
        btn = getattr(self, "undo_btn", None)
        if btn is not None:
            btn.state(["!disabled"] if len(self._undo) else ["disabled"])

    def _layout_apply(self, snap):
        """A stored layout into the settings and every control that shows it."""
        from .appconst import (BAR_ALIGNS, CHART_SPOTS, HUD_SIDES, INPUT_SPOTS, LOADOUT_SPOTS, MEDIA_SPOTS,
                               TIMER_SPOTS, TODAY_SPOTS)
        from .config import DEFAULTS
        from .duel import SPOTS as DUEL_SPOTS
        self._layout_applying = True
        try:
            layoutmem.apply(self.settings.data, snap)
            o = self.settings["overlay"]
            self.anchor_var.set(self._anchor_text(o.get("anchor", "auto")))
            self._set_pos_sliders(o.get("pos_x", 0.0), o.get("pos_y", 0.0))
            self.size_var.set(o["height"] * 100)
            self.size_label.configure(text=f"{o['height'] * 100:.0f} %")
            self.media_size_var.set(round(o.get("media_scale", 1.0) * 100))
            self.media_pos_var.set(_(dict(MEDIA_SPOTS).get(o.get("media_pos", "bottom_right"), "")))
            self.today_pos_var.set(_(dict(TODAY_SPOTS).get(o.get("today_pos", "below"), "")))
            if hasattr(self, "same_size_var"):                               # 1.57.161
                self.same_size_var.set(bool(o.get("same_size", False)))
            if hasattr(self, "same_width_var"):                              # 1.8.29
                self.same_width_var.set(bool(o.get("cards_same_width", True)))
            if hasattr(self, "info_pos_var"):                                # 1.8.24
                from .appconst import INFO_SPOTS
                self.info_pos_var.set(_(dict(INFO_SPOTS).get(o.get("info_pos", "below"), "")))
            # 1.57.173: only "an den üblichen Platz" set these – after a preset, an undo or another window size the
            # boxes showed the place before
            for var, key, spots in (("inputs_pos_var", "inputs_pos", INPUT_SPOTS),
                                    ("loadouts_pos_var", "loadouts_pos", LOADOUT_SPOTS),
                                    ("charts_pos_var", "charts_pos", CHART_SPOTS),
                                    ("timers_pos_var", "timers_pos", TIMER_SPOTS),
                                    ("duel_pos_var", "duel_pos", DUEL_SPOTS)):
                if hasattr(self, var):
                    getattr(self, var).set(_(dict(spots).get(o.get(key, DEFAULTS["overlay"][key]), "")))
            self._loadouts_style_sync()
            self.bar_align_var.set(_(dict(BAR_ALIGNS).get(o.get("bar_align", "centre"), "")))
            self.gap_var.set(float(o.get("stack_gap", 8)))
            self.limits_var.set(bool(o.get("bar_limits_on", False)))         # 1.8.14
            self.limits_same_var.set(bool(o.get("bar_limits_same", False)))
            self.sysinfo_var.set(_(dict(HUD_SIDES).get(self.settings.get("sysinfo", "off"), "")))
            self._pos_hint()
            self._show_map_size()
            self._sel_sync()
        finally:
            self._layout_applying = False
        self._save_soon()
        self._tick_overlay(reschedule=False)

    # ---------------------------------------------------------------- per window size
    def _layout_size_key(self):
        g = self.game
        if g is None or g.minimized or g.width <= 100:
            return None
        return layoutmem.size_key(g.width, g.height)

    def _layout_size_tick(self):
        """4×/s: the layout of the DBD window size in use is kept in settings.layouts; a new size (settled for
        SIZE_SETTLE) loads its own layout, a size seen for the first time starts with the one in use."""
        if not hasattr(self, "anchor_var"):
            return
        q = getattr(self, "qt", None)                 # 1.16.1 (audit, 10–13 ms 4×/s): the slider's mark is for the
        if q is None or (q.current_key() == "overlay" and q.isVisible()):   # overlay page – computed only there
            self._size_cap_tick()
            self._preset_state_tick()             # FSC-0082: only when something was changed since
        self._bar_options_tick()                  # 1.46.8: cheap (one comparison) – right before the page is opened
        scope = self._size_scope_text()
        if scope != self.size_scope_var.get():
            self.size_scope_var.set(scope)
            self._sel_sync()                      # another map on display: its own size on the slider
        text = self._layout_size_text()
        if text != self.per_size_text.get():
            self.per_size_text.set(text)
        if not self.settings.get("layout_per_size", True):
            return
        store = self.settings.data.setdefault("layouts", {})
        cur = self.settings.get("layout_key")
        key = self._layout_size_key()
        now = time.monotonic()
        if key != self._layout_seen[0]:
            self._layout_seen = (key, now)
        if key and key != cur and now - self._layout_seen[1] >= SIZE_SETTLE:
            if cur:
                store[cur] = layoutmem.snapshot(self.settings.data)
            self.settings.set("layout_key", key)
            self._layout_auto = None
            if key in store and cur:
                if isinstance(store[key], dict) and isinstance(store[key].get("overlay"), dict):
                    store[key]["overlay"].setdefault("same_size", False)     # stored before 1.57.161: off there
                self._layout_apply(store[key])
                self._undo.clear()
                self._undo_btn_state()
                self._log(_("DBD-Fenster {size}: Layout für diese Grösse geladen.", size=key.replace("x", "×")),
                          "Overlay")
                self._layout_auto = (key, "loaded")
            elif self._layout_auto_preset(cur, key):
                self._layout_auto = (key, "preset")
                self._preset_remember("std:" + layoutmem.class_of_key(key), key)
            elif cur:
                self._log(_("DBD-Fenster {size}: neue Grösse – Layout wird ab jetzt dafür gemerkt.",
                            size=key.replace("x", "×")), "Overlay")
            if self._layout_auto is None:        # FSC-0082: the layout in use goes on – with the preset it came from
                kept = self.settings.get("preset_last")
                self._preset_remember(kept.get(cur or "") if isinstance(kept, dict) else None, key)
            store[key] = layoutmem.snapshot(self.settings.data)
            self._save_soon()
            return
        if cur:                                  # changes (also with DBD closed) belong to the size last used
            snap = layoutmem.snapshot(self.settings.data)
            if store.get(cur) != snap:
                store[cur] = snap

    def _layout_auto_preset(self, cur, key) -> bool:
        """1.57.166 (user: "Resolution-Voreinstellungen … automatisch + Knopf"): a window size seen for the first
        time took the layout in use – from 3440×1440 into a 1920×1080 window that is a layout made for black bars.
        When the new size is another kind of window than the one before (``layoutmem.resolution_class``; or there
        was none before and the layout is still the delivered one), it starts with that kind's preset instead. A size already set up is
        never touched, nor one of the same kind (a window dragged a little bigger keeps what is in use)."""
        from .appconst import PRESET_LABELS
        from .config import DEFAULTS
        if not self.settings.get("layout_auto_preset", True):
            return False
        kind = layoutmem.class_of_key(key)
        if kind is None or (cur and layoutmem.class_of_key(cur) == kind):
            return False
        preset = layoutmem.resolution_layout(kind, DEFAULTS)
        if not cur:
            now, std = layoutmem.snapshot(self.settings.data), layoutmem.standard_layout(DEFAULTS)
            off = now.get("sysinfo") == "off"         # switched off (also by config.no_bar_defaults): no arranging
            if off:
                now["sysinfo"], preset["sysinfo"] = std["sysinfo"], "off"
            if now != std:                            # 1.57.173: the system values' place counts too
                return False                          # no size yet, but the layout was already arranged by hand
        self._layout_apply(preset)
        self._undo.clear()
        self._undo_btn_state()
        self._log(_("DBD-Fenster {size}: Vorlage „{name}“ für diese Auflösung angewendet.",
                    size=key.replace("x", "×"), name=_(dict(PRESET_LABELS)[kind])), "Overlay")
        return True

    def _auto_preset_changed(self):
        self.settings.set("layout_auto_preset", bool(self.auto_preset_var.get()))
        self._save_soon()

    def _per_size_changed(self):
        self.settings.set("layout_per_size", bool(self.per_size_var.get()))
        self._save_soon()

    def _layout_size_text(self):
        """Below the tick box: how many window sizes have a layout. FSC-0082: the size in use stands in the
        presets' status line (``_preset_state_text``) – once, not here as well."""
        key = self.settings.get("layout_key")
        if not self.settings.get("layout_per_size", True) or not key:
            return ""
        return _("Gemerkte Fenstergrössen: {n}", n=len(self.settings.get("layouts") or {}))

    # ---------------------------------------------------------------- the bar limits the map
    def _size_cap_tick(self):
        """1.65.2 (user: "die Map wird nicht grösser"): in a black bar the map can only be as wide as the bar – on
        3440×1440 about 31 % of the height. Say so under the size slider when that is what holds it back.
        1.8.24 (user: "die Map mit der Scrollbar grösser – ändert sich nicht in der Vorschau, evtl. die anderen
        Elemente auch"): for every element, from the preview's own fitting (``fits``) – the slider marks the size
        from which on nothing grows (``_dbdms_cap``, the value reads "36 % → 31 %") and the hint says why."""
        if not hasattr(self, "size_cap_var"):
            return
        name = getattr(self, "_sel", "map")
        data = self._preview_data()
        fit = float(data.get("fits", {}).get(name, 1.0))
        lo, _hi, value = self._sel_range(name)
        cap = max(lo, value * fit) if fit < CAP_FIT else None
        if cap is not None and value - cap < 1:
            cap = None                            # rounding: not worth a mark
        text = ""
        if cap is not None:
            o = self.settings["overlay"]
            what = _(dict(SELECTABLE).get(name, "Karte"))
            text = _("{what} ist hier schon so gross wie möglich – ab {cap} % ändert der Regler nichts mehr "
                     "(der schwarze Balken ist voll).", what=what, cap=f"{cap:.0f}")
            if name in ("map", "text") and not o.get("grow_past_bar", False):
                text += " " + _("Grösser mit „Karte darf grösser als der Balken werden“ (ragt dann ins Spielbild).")
        scale = getattr(self, "sel_scale", None)
        if scale is not None and getattr(scale, "_dbdms_cap", None) != cap:
            scale._dbdms_cap = cap
        if text != self.size_cap_var.get():
            self.size_cap_var.set(text)

    # ---------------------------------------------------------------- options of the black bars
    def _bar_options_tick(self):
        """1.46.8 (user: "eine Erkennung, ob jemand Widescreen benutzt oder 1920×1080"): the options that only do
        something in a black bar beside the picture (BAR_OPTIONS) are greyed while there is none – the DBD window
        is 16:9 (or narrower), or DBD is closed and the screen is. Their values stay as they are."""
        _gx, _gy, gw, gh = self._game_rect()
        on = layout.side_bars(gw, gh)
        if on == getattr(self, "_bar_options_on", None):
            return
        self._bar_options_on = on
        self._sysinfo_status()                              # FSC-0088: "not to be seen at this place"
        reg = getattr(self, "_qt_reg", {})
        for key, usual in BAR_OPTIONS:
            if key in reg:
                reg[key].configure(state=usual if on else "disabled")

    # ---------------------------------------------------------------- arrow keys in the preview
    def _nudge(self, dx, dy):
        """Arrow keys on the preview (moving mode): the picked element by (dx, dy) screen pixels."""
        data = self._preview_data()
        name = getattr(self, "_sel", "map")
        places = {n: (x, y) for n, x, y, _w, _h in data["layers"]}
        if name not in places and name in data.get("zones", {}):     # FSC-0082: the lines joined to the map move
            name = data["zones"][name][0]                            # with it
            if self._el_locked(name):
                return
        lay = places.get(name)
        if lay is None:
            return
        self._preview_pick_now(("place", name, lay[0] + dx, lay[1] + dy))

    # ---------------------------------------------------------------- 1.46: the overlay editor
    def _locked_names(self) -> set:
        locked = self.settings["overlay"].get("locked") or []
        return {n for n in locked if n in RESET_NAMES} if isinstance(locked, list) else set()

    def _el_locked(self, name) -> bool:
        return name in self._locked_names()

    def _lock_toggle(self, name, on):
        """Lock / unlock one element (the editor's list, the right-click menu): a locked element is not dragged in
        the preview nor in the game (its window stays click-through while moving). Not part of a layout."""
        if name not in RESET_NAMES:
            return
        locked = self._locked_names()
        locked = (locked | {name}) if on else (locked - {name})
        self.settings["overlay"]["locked"] = sorted(locked)
        self.overlay.set_locked(bool(self.overlay.editing) and "map" in locked)
        self._log(_("{name} gesperrt – bleibt beim Anordnen, wo es ist.", name=_(RESET_NAMES[name])) if on else
                  _("{name} entsperrt.", name=_(RESET_NAMES[name])), "Overlay")
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _el_editable(self, name) -> bool:
        """The element's window can be grabbed now: moving mode on and the element not locked."""
        return bool(self.overlay.editing) and not self._el_locked(name)

    def _el_shown(self, name) -> bool:
        o = self.settings["overlay"]
        if name == "map":
            return bool(o.get("show_map", True))
        if name == "text":
            return bool(o.get("show_info", True))            # 1.57.49: its own switch (was: drawn apart)
        if name == "hud":
            return self.settings.get("sysinfo", "off") in HUD_SHOWN
        return bool(o.get({"today": "show_today", "music": "show_media", "inputs": "show_inputs",
                           "loadouts": "show_loadouts", "charts": "show_charts", "timers": "show_timers",
                           "duel": "show_duel"}[name],
                          name not in ("inputs", "loadouts", "charts", "timers", "duel")))

    def _el_nowhere(self, name) -> bool:
        """FSC-0088 (a friend's 2560×1440: system values on, "Rechts oben", nothing in the match and no word why):
        ``name`` is switched on at a place in a black bar, and this window has none – it is not shown."""
        o, side = self.settings["overlay"], self._hud_side()
        if name not in ("hud", "today", "music", "charts", "timers") or not self._el_shown(name):
            return False
        _gx, _gy, gw, gh = self._game_rect()
        if name == "hud":
            return side in ("left", "right") and layout.no_bars(gw, gh)
        return gh > 0 and not layout.side_bars(gw, gh) and name not in layout.own_places(o, side)

    def _sysinfo_side_on(self) -> str:
        """Where the system values go when they are switched on: back to where they were – FSC-0088: without a black
        bar to stand in right above the map, "Links oben" / "Rechts oben" show nothing there."""
        side = getattr(self, "_sysinfo_last", "") or "right"
        _gx, _gy, gw, gh = self._game_rect()
        return "above" if side in ("left", "right") and layout.no_bars(gw, gh) else side

    def _el_place_text(self, name) -> str:
        o = self.settings["overlay"]
        if name == "map" and o.get("anchor", "auto") not in ("auto", "custom"):
            return self._anchor_text(o["anchor"])
        own = layout.own_places(o, self.settings.get("sysinfo", "off"))
        return _("eigener Platz") if name in own or (name == "map" and o.get("anchor") == "custom") \
            else _("automatisch")

    def _elements_data(self) -> dict:
        """The editor's list: per element shown / its place / size / locked, the element picked, moving mode and
        the window size whose layout is edited."""
        o = self.settings["overlay"]
        own = layout.own_places(o, self.settings.get("sysinfo", "off"))
        locked = self._locked_names()
        rows = {}
        for name, _label in SELECTABLE:
            rows[name] = {"shown": self._el_shown(name), "own": name in own or (name == "map" and
                                                                                   o.get("anchor") == "custom"),
                          "place": self._el_place_text(name), "size": round(self._sel_range(name)[2]),
                          "locked": name in locked, "nowhere": self._el_nowhere(name)}
        key = self.settings.get("layout_key") if self.settings.get("layout_per_size", True) else ""
        return {"order": [n for n, _l in SELECTABLE], "rows": rows, "selected": getattr(self, "_sel", "map"),
                "editing": bool(self.overlay.editing), "layout": key or ""}

    def _elements_act(self, value):
        """A click in the editor's list: ("select", name) / ("general",) / ("show", name, on) / ("lock", name, on) /
        ("menu", name, x, y)."""
        what = value[0] if value else None
        if what == "select":
            self._select(value[1])
        elif what == "general":
            qt = getattr(self, "qt", None)
            if qt is not None and hasattr(qt, "open_tab"):
                qt.open_tab("overlay", "ov.pos")
        elif what == "show":
            self._el_show_switch(value[1], bool(value[2]))
        elif what == "lock":
            self._lock_toggle(value[1], bool(value[2]))
        elif what == "menu":
            self._preview_menu(value[1], (value[2], value[3]))

    def _el_show_switch(self, name, on):
        """The switch in the editor's list: the element on / off (1.57.49: the only one – the tabs hold its settings;
        the system values keep their side, "Infos" hide every line at once)."""
        if on == self._el_shown(name) or name not in ("map", "text") and self._minimal():
            return
        if name == "text":
            o = self.settings["overlay"]
            o["show_info"] = bool(on)
            self.overlay.set_show_info(o["show_info"])
            self._log(_("Infos im Overlay eingeblendet.") if on else _("Infos im Overlay ausgeblendet."), "Overlay")
            self._save_soon()
            self._tick_overlay(reschedule=False)
        elif name == "map":
            self.show_map_var.set(on)
            self._overlay_flags_changed()
        elif name == "hud":
            from .appconst import HUD_SIDES
            side = self._sysinfo_side_on() if on else "off"
            self.sysinfo_var.set(_(dict(HUD_SIDES)[side]))
            self._sysinfo_changed()
        elif name == "today":
            self.today_var.set(on)
            self._look_flags_changed()
        elif name == "music":
            self.media_var.set(on)
            self._look_flags_changed()
        elif name == "inputs":
            self.inputs_on_var.set(on)
            self._inputs_on_changed()
        elif name == "loadouts":                                     # 1.57
            self.loadouts_on_var.set(on)
            self._loadouts_on_changed()
        elif name == "charts":                                       # 1.57.73
            self.charts_on_var.set(on)
            self._charts_on_changed()
        elif name == "timers":                                       # 1.57.116
            self.timers_on_var.set(on)
            self._timers_on_changed()
        elif name == "duel":                                         # 1.57.125
            self.duel_on_var.set(on)
            self._duel_on_changed()

    def _cell_box(self, name, col, row, data=None):
        """(x, y) in game pixels of ``name`` at the quick place (col, row) – corners and edges keep the margin.
        ``data``: the look at the preview to measure in (1.53: the same one the caller took the place from – the
        sample picture arrives from a thread, and a second look may show the element in another size)."""
        data = data or self._preview_data()
        size = {n: (w, h) for n, _x, _y, w, h in data["layers"]}.get(name)
        if size is None:
            return None
        gw, gh = data["screen"]
        m = int(gh * self.settings["overlay"]["margin"])
        w, h = size
        return (m, (gw - w) / 2, gw - m - w)[col], (m, (gh - h) / 2, gh - m - h)[row]

    def _anchors_data(self) -> dict:
        """The quick places of the element picked: which one it is at ("auto" = its usual place), enabled."""
        name = getattr(self, "_sel", "map")
        o = self.settings["overlay"]
        cell = None
        if name == "map" and o.get("anchor", "auto") != "custom":
            cell = "auto" if o.get("anchor", "auto") == "auto" else \
                next((c for c, a in MAP_CORNERS.items() if a == o["anchor"]), None)
        elif name != "map" and name not in layout.own_places(o, self.settings.get("sysinfo", "off")):
            cell = "auto"
        else:
            data = self._preview_data()
            at = {n: (x, y) for n, x, y, _w, _h in data["layers"]}.get(name)
            tol = max(2.0, data["screen"][1] * CELL_TOL)
            for c in range(3):
                for r in range(3):
                    box = self._cell_box(name, c, r, data) if at else None
                    if box and abs(box[0] - at[0]) <= tol and abs(box[1] - at[1]) <= tol:
                        cell = (c, r)
        return {"name": name, "cell": cell, "enabled": not self._el_locked(name)}

    def _anchor_cell(self, value):
        """A quick place clicked: ("cell", col, row) puts the element picked there as its own place (the map's
        corners: the preset anchors, they keep to the black bar); ("auto",) = back to its usual place. One undo
        step; a locked element does not move."""
        name = getattr(self, "_sel", "map")
        if self._el_locked(name) or not value:
            return
        if value[0] == "auto":
            self._el_reset(name)
            return
        _what, col, row = value
        if name == "map" and (col, row) in MAP_CORNERS:
            self._layout_mark()
            self.anchor_var.set(self._anchor_text(MAP_CORNERS[(col, row)]))
            self._anchor_changed()
            return
        data = self._preview_data()                         # 1.53.1: one look for the place and for setting it
        box = self._cell_box(name, col, row, data)
        if box is not None:
            self._preview_pick_now(("place", name, box[0], box[1]), data)

    def _focus_mode_toggle(self):
        """"Fokus": the overlay editor's canvas takes the whole window – list and inspector away, the navigation
        narrow. Esc or the button again ends it (leaving the page too)."""
        self._editor_focus = not getattr(self, "_editor_focus", False)
        qt = getattr(self, "qt", None)
        if qt is not None and hasattr(qt, "set_focus_nav"):
            qt.set_focus_nav(self._editor_focus)
        if hasattr(self, "_qt_refresh"):
            self._qt_refresh(force=True)
