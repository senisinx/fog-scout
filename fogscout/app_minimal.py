"""Mixin of App: what the window shows of "Minimal / Alles" (FSC-0081) – the row "Umfang", the area "Karte im Spiel" of the
settings (there with "Minimal" only), and how the window, its warm-up and the tray's menu follow a change. What belongs to a
scope stands in scope.py, app_scope.py puts it into effect."""
from __future__ import annotations

import time

from . import regions, scope, settingspec
from . import uimodel as ui
from .app_overlay import anchor_label
from .app_qt import WARM_STEP_MS
from .i18n import N_, _

GONE_S = 8.0                    # how long the foot of the navigation says why a page did not open
FAILED = N_("Der Umfang konnte nicht umgestellt werden. Es bleibt alles, wie es war.")


class MinimalMixin:
    _scope_look = None          # what the window was told last: (minimal, region)
    _gone_note = (0.0, "")      # until when, the words

    # ---------------------------------------------------------------- the settings' rows
    def _minimal_rows(self, f):
        """The row "Umfang" and the widgets "Karte im Spiel" has for itself: the rest of that area are those of the overlay
        page. The sliders there are for the element picked, these always for the map and the loadouts."""
        self._scopes = [(scope.MINIMAL, _("Minimal")), (scope.ALL, _("Alles"))]
        self.scope_var = ui.StringVar(value=dict(self._scopes)[scope.wanted(self.settings)])
        r = ui.Frame(f)
        r.pack(fill="x")
        self._reg("st.scope.label", ui.Label(r, text=_("Umfang"))).pack(side="left")
        cb = self._reg("st.scope", ui.Combobox(r, textvariable=self.scope_var, state="readonly", values=[t for _k, t in self._scopes]))
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda e: self._scope_picked())
        self.scope_choice_var = ui.StringVar(value=self._scope_chosen())      # the same choice as two cards, in the setup
        for b in (self._reg("st.scope_minimal", ui.Radiobutton(f, text=_("Minimal"), variable=self.scope_choice_var, value=scope.MINIMAL,
                                                               command=lambda: self._scope_ask(scope.MINIMAL))),
                  self._reg("st.scope_all", ui.Radiobutton(f, text=_("Alles"), variable=self.scope_choice_var, value=scope.ALL,
                                                           command=lambda: self._scope_ask(scope.ALL)))):
            b.pack(anchor="w")
        self.scope_note = ui.StringVar(value="")                 # it waits, or could not be saved
        self._reg("st.scope_note", ui.Label(f, textvariable=self.scope_note)).pack(anchor="w")
        self.scope_open = ui.StringVar(value="")                 # … in the setup, before the first choice
        self._reg("st.scope_open", ui.Label(f, textvariable=self.scope_open)).pack(anchor="w")

        self._reg("st.tab.map", ui.Frame(f)).pack()
        for box in (self._reg("st.map", ui.LabelFrame(f, text=_("Anzeige im Spiel"))),
                    self._reg("st.map_loadouts", ui.LabelFrame(f, text=_("Loadouts")))):
            box.pack()
        o = self.settings["overlay"]
        self.map_opacity_var = ui.DoubleVar(value=round(float(o["opacity"]) * 100))
        self._slider(f, _("Deckkraft"), self.map_opacity_var, 25, 100,
                     lambda: self._set_opacity("map", float(self.map_opacity_var.get())), key="mp.opacity")
        self.minimal_loadouts_var = ui.BooleanVar(value=bool(self.settings.get("minimal_loadouts", False)))
        self._reg("mp.loadouts", ui.Checkbutton(f, text=_("Loadouts der Mitspieler"), variable=self.minimal_loadouts_var,
                                                command=self._minimal_loadouts_changed)).pack(anchor="w")
        lo, hi, now = self._sel_range("loadouts")
        self.minimal_loadouts_size = ui.DoubleVar(value=round(now))
        self._slider(f, _("Grösse"), self.minimal_loadouts_size, lo, hi,
                     lambda: self._set_size("loadouts", float(self.minimal_loadouts_size.get())), key="mp.loadouts_size")
        # rows that are there only while …: the map is on a screen of its own, the loadouts are on (settingspec, "only")
        self._map_frames = (self._reg("mp.apart", ui.Frame(f)), self._reg("mp.with_loadouts", ui.Frame(f)))

    def _minimal_follow(self):
        """These widgets as the settings are now – a hotkey, the mouse in the game, a stored layout or a change that came
        into effect may have moved them (asked while the settings are on display)."""
        st, o = self.settings, self.settings["overlay"]
        loadouts = bool(st.get("minimal_loadouts", False))
        for var, now in ((self.scope_choice_var, self._scope_chosen()), (self.scope_var, dict(self._scopes)[scope.wanted(st)]), (self.minimal_loadouts_var, loadouts),
                         (self.map_opacity_var, round(float(o["opacity"]) * 100)),
                         (self.minimal_loadouts_size, round(self._sel_range("loadouts")[2]))):
            if var.get() != now:
                var.set(now)
        if self.scope_note.get() != (words := self._scope_words()):
            self.scope_note.set(words)
        self.scope_open.set("" if self._scope_chosen() else _("Ohne Auswahl bleibt es bei „Alles“."))
        setup = self.qt.setup if self.qt is not None and self.qt.current_key() == "setup" else None
        if setup is not None and setup.wants_map():
            setup.show_map(self._preview_sample())               # (None until its thread has read it)
        for frame, on in zip(self._map_frames, (o.get("map_screen", "game") != "game", loadouts)):
            if bool(frame.winfo_manager()) != on:
                frame.pack() if on else frame.pack_forget()

    def _scope_chosen(self) -> str:
        """The choice the setup shows: none before the first one ("" works as "Alles")."""
        return scope.named(self.settings) or (scope.ALL if self.settings.get("welcome_seen") else "")

    def _scope_words(self) -> str:
        """Below the choice, in the settings and on the overview: what it waits for, or that it could not be saved."""
        if self._minimal() != (scope.wanted(self.settings) == scope.MINIMAL):
            return _("Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.")
        return _(FAILED) if self.scope_note.get() == _(FAILED) else ""

    def _scope_picked(self):
        self._scope_ask(dict((t, k) for k, t in self._scopes).get(self.scope_var.get(), scope.ALL))

    def _scope_ask(self, mode: str):
        self.scope_note.set(_(FAILED) if self.set_scope(mode) == self.FAILED else "")
        self._minimal_follow()

    def _minimal_loadouts_changed(self):
        self.set_scope_extra("loadouts", bool(self.minimal_loadouts_var.get()))
        self._minimal_follow()

    def _map_words(self) -> str:
        """The sentence of "Karte im Spiel": where the map stands, how large and how clear."""
        o = self.settings["overlay"]
        return _("{place}, Grösse {size} %, Deckkraft {opacity} %", place=anchor_label(o["anchor"]), size=round(o["height"] * 100),
                 opacity=round(o["opacity"] * 100))

    # ---------------------------------------------------------------- the window
    def _region_set(self) -> bool:
        """A server region is set: the way to lift it stays open, also while its page is on display."""
        return scope.region_set(self.settings, [c for c, _n, _g in regions.REGIONS]) \
            or self._minimal() and self.qt is not None and self.qt.current_key() == "server"

    def _scope_window(self):
        """The window shows what the scope has (asked on every refresh, told only when it changed)."""
        q, look = self.qt, (self._minimal(), self._region_set())
        if q is None or look == self._scope_look:
            return
        self._scope_look = look
        minimal, region = look
        pages = [k for k in scope.HIDDEN_PAGES if not scope.visible(self.settings, (k,), scope.HIDDEN_PAGES, region)]
        q.set_scope(minimal, pages, settingspec.gone(minimal, region))

    def _scope_shown(self, mode: str):
        """A change came into effect (ScopeMixin.scope_changed): the window, the tray's menu, the warm-up."""
        self._thumb_src = self._thumb_ahead = None                     # the overview's picture: another size
        self._thumb_rev = getattr(self, "_thumb_rev", 0) + 1
        self.tray.minimal = mode == scope.MINIMAL
        self.tray.update_menu()
        if self.qt is None:
            return
        self._qt_maps_shown = None
        if mode == scope.ALL:                                          # the pages not built yet, as after a start
            self._warm_queue, self._extras_done = None, False
            if self.__dict__.pop("_warm_rests", False):
                self.root.after(WARM_STEP_MS, self._qt_warm)
        self._qt_refresh(force=True)

    def _page_gone(self, key: str):
        """Something led to a page the scope does not show: said at the foot of the navigation and in the log."""
        name = dict(self._qt_mod.PAGES).get(key, key)
        text = _("„{page}“ gibt es nur bei „Alles“.", page=_(name))
        if (time.monotonic() < self._gone_note[0]) and self._gone_note[1] == text:
            return
        self._gone_note = (time.monotonic() + GONE_S, text)
        self._log(text + " " + _("Umstellen unter Einstellungen → Allgemein → Umfang."), "System")
