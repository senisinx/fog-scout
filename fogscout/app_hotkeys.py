"""Global hotkeys and recording a new combination by pressing it.

Mixin of App (app.py) – the methods use App's attributes; split out of app.py unchanged."""
from __future__ import annotations

from types import SimpleNamespace

from . import scope, uimodel as ui
from .capture import IS_WIN, foreground_root, is_game_window
from .i18n import _
from .hotkeys import HotkeyThread, combo_from_keys, game_only, modifier_name, parse, pretty
from .appconst import HOTKEY_LABELS   # noqa: F401 – 1.38.36: shared choices live in appconst


class Hotkeys:
    # ============================================================ hotkeys
    def _start_hotkeys(self):
        # FSC-0069: a name from a file that is none is no hotkey. FSC-0081: the keys of what is off are free for other programs
        known = scope.visible(self.settings, dict(HOTKEY_LABELS), scope.HIDDEN_HOTKEYS)
        bound = {name: combo for name, combo in self.settings["hotkeys"].items() if name in known}

        def pressed(name):
            # 1.57.174: a single key belongs to DBD only – pressed right after Alt+Tab, before the next tick gave it
            # back, F9 in another program stopped the recording
            if game_only(bound.get(name, "")) and IS_WIN and not is_game_window(foreground_root()):
                return
            self.events.put(("hotkey", name))
        t = HotkeyThread(bound, pressed)
        t.on_failed = lambda name, combo, why: self.events.put(("hotkey_failed", name, combo, why))
        t.start()
        self.root.after(300, lambda: self._report_hotkeys(t))
        return t

    def _hotkeys_tick(self):
        """Single keys (F5, Numpad …) are hotkeys only while DBD is the active window – every other program
        keeps them."""
        fg = self.game is not None and not self.simulate and is_game_window(foreground_root())
        self.hotkeys.set_game_active(fg)

    def _hotkey_failed(self, name, combo, why):
        """FSC-0069: what is no combination (it can come from a file) is not repeated in the log."""
        try:
            parse(combo)
            keys = pretty("".join(combo.split()))
        except ValueError:
            keys, why = "?", _("keine gültige Tastenkombination")
        self._log(_("Hotkey {keys} ({action}) nicht verfügbar: {why}.", keys=keys,
                    action=_(dict(HOTKEY_LABELS).get(name, "?")), why=why), "Fehler")

    def _report_hotkeys(self, t):
        if not t.ready.is_set():
            self.root.after(300, lambda: self._report_hotkeys(t))
            return
        for failed in t.failed:
            self._hotkey_failed(*failed)
        if t.failed and hasattr(self, "hk_status"):
            self.hk_status.set(_("{n} Hotkey(s) nicht verfügbar – siehe Log.", n=len(t.failed)))

    # ---------------------------------------------------------- hotkeys: record by pressing
    def _hk_show_all(self):
        for key in self.hk_buttons:
            combo = self.settings["hotkeys"].get(key, "")
            self._hk_text(key, pretty(combo) if combo else _("– aus –"))

    def _hk_text(self, key, text):
        """The words on every button of this hotkey: the one in the settings and those beside what the key does
        (1.57.128: the pages "Timer" and "1v1")."""
        for b in [self.hk_buttons[key]] + self.__dict__.get("hk_more", {}).get(key, []):
            b.configure(text=text)

    def _hk_button(self, parent, key):
        """1.57.128 (user picked draft A): a button that records the hotkey ``key`` right where it is used – the
        same recording as in the settings, both buttons show the same keys."""
        self._hk_status_var()
        combo = self.settings["hotkeys"].get(key, "")
        b = ui.hotkey(ui.Button(parent, width=22, text=pretty(combo) if combo else _("– aus –"),
                                command=lambda: self._hk_begin(key)), key)
        b._dbdms_recording = lambda: getattr(self, "_hk_rec", None) == key
        self.__dict__.setdefault("hk_more", {}).setdefault(key, []).append(b)
        return b

    def _hk_status_var(self):
        """The line that says what the recording wants – one variable for the settings and the pages."""
        if not hasattr(self, "hk_status"):
            self.hk_status = ui.StringVar(value=_("Zum Ändern anklicken und die neue Tastenkombination drücken."))
        return self.hk_status

    def _hk_name(self, key) -> str:
        """The hotkey a button of the window stands for: "st.hk.<name>" (settings) or a model page's button."""
        if str(key).startswith("st.hk."):
            return key.split(".", 2)[2]
        return getattr(self.__dict__.get("_qt_auto", {}).get(key), "_dbdms_hotkey", "") or ""

    def _hk_begin(self, key):
        """Start recording ``key`` (the window's HotkeyButton sends the keys pressed, _hk_qt_key)."""
        if self._hk_rec:
            self._hk_stop(save=False)
        self._hk_rec, self._hk_mods = key, set()
        self._hk_text(key, _("Tasten drücken …"))
        # registered global hotkeys never reach this window: release them while recording
        self.hotkeys.stop()
        self.hotkeys.join(timeout=1.5)
        self.hk_status.set(_("Neue Kombination drücken – Esc bricht ab, Entf schaltet den Hotkey aus."))

    def _hk_qt_key(self, key, mods, keysym, keycode):
        """A key pressed in the window while ``key`` records."""
        if self._hk_rec != key:
            return
        self._hk_mods = set(mods)
        self._hk_key(SimpleNamespace(keysym=keysym or "", keycode=keycode))

    def _hk_key(self, e):
        key = self._hk_rec
        if key is None:
            return None
        if e.keysym == "Escape":
            self._hk_stop(save=False)
            return "break"
        if e.keysym in ("Delete", "BackSpace") and not self._hk_mods:
            self._hk_stop(save=True, combo="")
            return "break"
        m = modifier_name(e.keysym)
        if m:
            self._hk_mods.add(m)
            held = [m for m in ("ctrl", "alt", "shift") if m in self._hk_mods]
            self._hk_text(key, pretty("+".join(held)) + "+ …")
            return "break"
        combo, why = combo_from_keys(self._hk_mods, e.keysym, e.keycode if IS_WIN else None)
        if combo is None:
            if why:
                self.hk_status.set(why)
            return "break"
        labels = dict(HOTKEY_LABELS)
        taken = [k for k, c in self.settings["hotkeys"].items() if c == combo and k != key]
        if taken:
            self.hk_status.set(_("{keys} ist schon „{action}“ – andere wählen.", keys=pretty(combo),
                                  action=_(labels.get(taken[0], taken[0]))))
            return "break"
        self._hk_stop(save=True, combo=combo)
        return "break"

    def _hk_stop(self, save: bool, combo: str = ""):
        key, self._hk_rec = self._hk_rec, None
        if key is None:
            return
        if save:
            self.settings["hotkeys"][key] = combo
            self._save_soon()
            label = _(dict(HOTKEY_LABELS)[key])
            keys = pretty(combo) if combo else _("aus")
            self.hk_status.set(f"{label}: {keys}" + ("  " + _("Gilt nur, solange DBD im Vordergrund ist – DBD selbst "
                                                               "bekommt {keys} dann nicht mehr (in DBD nicht belegt?).",
                                                               keys=keys) if game_only(combo) else ""))
            self._log(_("Hotkey {action}: {keys}.", action=label, keys=keys), "System")
        else:
            self.hk_status.set(_("Zum Ändern anklicken und die neue Tastenkombination drücken."))
        self._hk_show_all()
        self._hk_restart()

    def _hk_restart(self):
        """1.55.3 (audit B2): the one place that replaces the hotkey thread – the running one is stopped and joined
        first (the right-click "Standard"/"Aus" started a second thread beside it; recording had stopped it)."""
        old = self.hotkeys
        if old.is_alive():
            old.stop()
            old.join(timeout=1.5)
        self.hotkeys = self._start_hotkeys()

    def _hk_set(self, key, what):
        """1.2.19: one hotkey to its default ("default") or off ("off") – from the button's right-click menu."""
        from .config import DEFAULTS
        if key not in DEFAULTS["hotkeys"]:
            return
        if self._hk_rec:
            self._hk_stop(save=False)
        combo = DEFAULTS["hotkeys"][key] if what == "default" else ""
        taken = [k for k, c in self.settings["hotkeys"].items() if combo and c == combo and k != key]
        if taken:
            self.hk_status.set(_("{keys} ist schon „{action}“ – andere wählen.", keys=pretty(combo),
                                  action=_(dict(HOTKEY_LABELS).get(taken[0], taken[0]))))
            return
        self._hk_rec = key
        self._hk_stop(save=True, combo=combo)        # saves, logs, shows all, restarts the hotkey thread

    def _hk_defaults(self):
        from .config import DEFAULTS
        if self._hk_rec:
            self._hk_stop(save=False)
        mine, now = scope.visible(self.settings, DEFAULTS["hotkeys"], scope.HIDDEN_HOTKEYS), self.settings["hotkeys"]
        taken = {c for k, c in now.items() if c and k not in mine}        # FSC-0081: by one that is not seen now
        now.update({k: DEFAULTS["hotkeys"][k] for k in mine if DEFAULTS["hotkeys"][k] not in taken})
        self._save_soon()
        self._hk_show_all()
        self._hk_restart()
        self.hk_status.set(_("Standard-Hotkeys wiederhergestellt."))
