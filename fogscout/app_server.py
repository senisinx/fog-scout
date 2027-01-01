"""Tab „Server“: region choice via the hosts file, pings to the regions.

Mixin of App (app.py) – the methods use App's attributes; split out of app.py unchanged."""
from __future__ import annotations

import threading
import time
from . import regions
from . import uimodel as ui
from .diagnose import home_masked
from .i18n import _


class ServerTab:
    # ----------------------------------------------------------- tab: server
    def _tab_server(self):
        outer, f = self._scroll_tab()
        reg = ui.LabelFrame(f, text=_("Serverregionen"), padding=8)
        reg.pack(fill="x")
        f_outer, f = f, reg
        row = ui.Frame(f)
        row.pack(fill="x")                      # 1.57.197: what holds on the left, the buttons beside it
        self.srv_summary = ui.StringVar(value="")        # 1.2.19: "3 von 15 Regionen freigegeben"
        ui.Label(row, textvariable=self.srv_summary, style="Big.TLabel").pack(side="left")
        apply_btn = ui.primary(ui.Button(row, text=_("Auswahl anwenden"), command=self.srv_apply))  # 1.24.3
        apply_btn.pack(side="right")                     # the outermost: the first one packed from the right
        release_btn = ui.Button(row, text=_("Alles freigeben"), command=self.srv_release)
        release_btn.pack(side="right", padx=6)
        measure_btn = ui.Button(row, text=_("Ping messen"), command=self.srv_measure)
        measure_btn.pack(side="right")
        self.srv_btns = [measure_btn, apply_btn, release_btn]
        self.srv_apply_btn, self.srv_release_btn = apply_btn, release_btn
        self.srv_status = ui.StringVar(value="")
        self.srv_status_label = ui.level(ui.Label(f, textvariable=self.srv_status, wraplength=430))   # 1.24.3
        self.srv_status_label.pack(anchor="w", pady=(2, 0))
        self.srv_pending = ui.StringVar(value="")       # 1.23: ticked regions differ from the hosts file
        ui.Label(f, textvariable=self.srv_pending, style="Note.TLabel", wraplength=430).pack(anchor="w", pady=(2, 0))
        self.srv_best = ui.StringVar(value="")          # 1.38.31 (F7): the fastest region at this time – a hint only
        ui.Label(f, textvariable=self.srv_best, style="Dim.TLabel", wraplength=430).pack(anchor="w", pady=(2, 0))
        # 1.57.197 (user picked draft "C", grouped, without tick boxes): a tile per region under its continent
        self.srv_cards = ui.Regions(f, command=self._srv_toggle)
        self.srv_cards.pack(fill="x", pady=(6, 0))
        saved = self.settings.get("regions_selected")
        self.srv_sel = set(saved) if saved else {c for c, _, _ in regions.REGIONS}
        ui.Label(f, text=_("Haken: Hier sucht DBD gerade. Schloss: gesperrt. Umrandet: deine Auswahl. Sie gilt, sobald du sie "
                           "anwendest und DBD neu startest."),
                 style="Dim.TLabel", wraplength=430).pack(anchor="w", pady=(6, 0))
        ui.Label(f_outer, text=_("Mit einem VPN kannst du trotzdem woanders landen. BHVR hat solche Programme weder "
                                  "erlaubt noch verboten – du entscheidest selbst."), style="Dim.TLabel", wraplength=440).pack(
            anchor="w", pady=(6, 0))
        self._srv_render()
        return outer

    def _srv_toggle(self, iid):
        if not iid or self._srv_busy:
            return
        if iid.startswith("g:"):
            codes = [c for c, _, g in regions.REGIONS if g == iid[2:]]
            if all(c in self.srv_sel for c in codes):
                self.srv_sel.difference_update(codes)
            else:
                self.srv_sel.update(codes)
        elif iid.startswith("r:"):
            self.srv_sel ^= {iid[2:]}
        self.settings.set("regions_selected", sorted(self.srv_sel))
        self._save_soon()
        self._srv_render()

    def _srv_pending_text(self) -> str:
        """1.23 (audit, prompt.md): a tick changes nothing until „Auswahl anwenden“ – while the ticks differ from
        what the hosts file allows, a line says so (before, the list looked applied)."""
        st = self.srv_state or {}
        rs = st.get("regions") or {}
        if not rs or st.get("error") or self._srv_busy:
            return ""
        codes = [c for c, _, _ in regions.REGIONS]
        if not set(self.srv_sel) & set(codes):          # 1.23.1: srv_apply refuses an empty choice
            return _("Keine Region ausgewählt – für „Auswahl anwenden“ mindestens eine auswählen.")
        free = {c for c in codes if rs.get(c) == "frei"}
        n = len(free ^ (set(self.srv_sel) & set(codes)))
        if not n:
            return ""
        return (_("1 Änderung wartet noch: anwenden und DBD neu starten.") if n == 1
                else _("{n} Änderungen warten noch: anwenden und DBD neu starten.", n=n))

    def _srv_word(self, state, picked) -> str:
        """A region's tooltip: what the hosts file holds, or what "Auswahl anwenden" will change."""
        if not state:
            return "–"
        if picked != (state == "frei"):
            return _("wird erlaubt") if picked else _("wird gesperrt")
        return _("erlaubt") if state == "frei" else _(state)

    def _srv_render(self):
        """The tiles of the regions: per continent how many are picked, per region picked, ping, hosts state;
        after a measurement the fastest of each continent first (unanswered ones last), "schnellste" at the
        fastest of all."""
        if hasattr(self, "srv_pending"):
            self.srv_pending.set(self._srv_pending_text())
        states = self.srv_state.get("regions", {})
        ms_all = {c: (self.srv_ping.get(c) or {}).get("ms") for c, _n, _g in regions.REGIONS}
        known = {c: ms for c, ms in ms_all.items() if ms is not None}
        best = min(known, key=known.get) if known else None
        data = []
        for g in regions.GROUPS:
            codes = [c for c, _, grp in regions.REGIONS if grp == g]
            n = sum(c in self.srv_sel for c in codes)
            check = "on" if n == len(codes) else "off" if n == 0 else "part"
            order = sorted(codes, key=lambda c: (ms_all[c] is None, ms_all[c] or 0)) if self.srv_ping else codes
            rows = []
            for c in order:
                rows.append({"id": f"r:{c}", "name": _(regions.NAMES[c]), "check": c in self.srv_sel,
                             "ms": ms_all[c], "busy": bool(self._srv_busy), "best": c == best,
                             "state": self._srv_word(states.get(c), c in self.srv_sel),
                             "active": states.get(c) == "frei",
                             "sign": {None: "", "frei": "check"}.get(states.get(c), "lock")})
            data.append({"id": f"g:{g}", "title": _(g), "check": check, "rows": rows})
        self.srv_cards.data = data

    def _srv_refresh(self, log_summary=False):
        """Read the hosts file (no administrator rights needed)."""
        self.srv_best.set(self._regions_now_text(time.time()))   # 1.38.31: never applied by itself
        self.srv_state = regions.current_state()
        st = self.srv_state
        # 1.24.3 (phase 2): an unreadable hosts file is an error in red, and nothing can be applied or released
        # until it reads again (Ping messen still works – it does not touch the file)
        err = bool(st.get("error"))
        ui.level(self.srv_status_label, "err" if err else "")
        if not self._srv_busy:
            self._srv_lock()
        if err:
            self.srv_status.set(_("hosts-Datei nicht lesbar: {error}", error=home_masked(st["error"])))
            self._srv_render()
            return
        rs = st["regions"]
        visible = [c for c, _, _ in regions.REGIONS]
        free = [c for c in visible if rs.get(c) == "frei"]
        self.srv_summary.set(_("{free} von {total} Regionen freigegeben", free=len(free), total=len(visible)))
        if st["own"] and not self.settings.get("regions_selected"):
            self.srv_sel = set(free)                          # show what is actually active
        if st["own"] and 2 * len(free) > len(visible):               # 1.57.198: the shorter list of the two
            text = _("DBD sucht zurzeit überall ausser hier: {regions}.",
                     regions=", ".join(_(regions.NAMES[c]) for c in visible if c not in free) or _("(keine)"))
        elif st["own"]:
            text = _("DBD sucht zurzeit nur hier: {regions}.", regions=", ".join(_(regions.NAMES[c]) for c in free) or _("(keine)"))
        elif any(v != "frei" for v in rs.values()):
            text = _("Keine eigene Auswahl aktiv, aber andere Einträge sperren Regionen.")
        else:
            text = _("Keine Region gesperrt – DBD wählt selbst.")
        if st["foreign"]:
            who = "Make Your Choice" if st["myc"] else _("anderen Programmen")
            text += _(" Es gibt {n} Einträge von {who} für DBD-Server (werden beim Anwenden ersetzt).",
                      n=st["foreign"], who=who)
        if self._srv_job == "late":
            text = _("Das Hilfsprogramm arbeitet noch. Das Ergebnis erscheint hier, sobald es fertig ist.")
        self.srv_status.set(text)
        self._srv_render()
        if log_summary and (st["own"] or st["foreign"]):
            self._log(_("Serverregionen: {text}", text=text), "System")

    def srv_measure(self):
        if self._srv_busy:
            return
        self._srv_busy = True
        self._srv_render()                     # 1.57.100: the last pings stay on display until the new ones are in
        self.srv_status.set(_("Messe Ping zu den Serverregionen …"))
        ui.level(self.srv_status_label, "")
        for b in self.srv_btns:
            b.state(["disabled"])

        def work():
            try:
                res = regions.measure_all()
            except Exception as e:  # pragma: no cover
                res = {"_error": str(e)}
            self.events.put(("srv_ping", res))
        threading.Thread(target=work, daemon=True, name="ping").start()

    # FSC-0025: the helper's run – "" none, "run" while everything waits for it, "late" when it takes longer: then the
    # ping is free again (_srv_busy is the ping's from there on), "apply" and "release" stay locked until it ends
    _srv_job = ""

    def _srv_lock(self):
        """1.24.5 (review): "Auswahl anwenden"/"Alles freigeben" only with a readable hosts file – also after a ping
        or a job, which enable every button again ("Ping messen" never touches the file) – and never beside a helper
        that still works."""
        off = bool((self.srv_state or {}).get("error")) or bool(self._srv_job)
        for b in self.srv_btns[1:]:
            b.state(["disabled"] if off else ["!disabled"])

    def _srv_ping_done(self, res):
        self._srv_busy = False
        self._srv_last_ping = time.time()
        self.srv_btns[0].state(["!disabled"])
        self._srv_lock()
        if "_error" in res:
            self._srv_render()
            self.srv_status.set(_("Ping fehlgeschlagen: {error}", error=home_masked(res["_error"])))
            ui.level(self.srv_status_label, "err")
            return
        self.srv_ping = res
        ok = {c: r["ms"] for c, r in res.items() if r.get("ms") is not None}
        self.settings.set("srv_ping_seen", {"t": time.time(), "ms": {c: round(float(ms), 1) for c, ms in ok.items()}})
        self._save_soon()
        self._srv_refresh()
        if not ok:
            self.srv_status.set(_("Keine Region hat geantwortet (Internet/Firewall/VPN?)."))
            ui.level(self.srv_status_label, "warn")                     # 1.24.5: a failure, said in amber too

    def srv_apply(self):
        if self._srv_busy or self._srv_job:
            return
        sel = [c for c, _, _ in regions.REGIONS if c in self.srv_sel]
        if not sel:
            self._inform(_("Serverregionen"), _("Bitte mindestens eine Region auswählen."))
            return
        if len(sel) == len(regions.REGIONS):
            self.srv_release()
            return
        names = ", ".join(_(regions.NAMES[c]) for c in sel)
        foreign = self.srv_state.get("foreign", 0)
        msg = _("Erlaubt bleiben: {names}.\n\nAlle anderen DBD-Serverregionen werden in der Windows-hosts-Datei "
                "gesperrt.", names=names) + self._srv_asks()
        if foreign:
            msg += "\n\n" + _("{n} vorhandene Einträge anderer Programme (z. B. Make Your Choice) für DBD-Server "
                                 "werden dabei entfernt.", n=foreign)
        msg += "\n\n" + _("Danach DBD neu starten, damit es wirkt.")
        if not self._ask(_("Serverregionen anwenden"), msg, self.srv_apply, ok_text=_("Anwenden")):
            return
        self._srv_run(sel, _("Nur noch {names} erlaubt", names=names))

    def srv_release(self):
        if self._srv_busy or self._srv_job:
            return
        st = self.srv_state
        if not st.get("own") and not st.get("foreign"):
            self.srv_status.set(_("Es ist nichts gesperrt."))
            return
        msg = (_("Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen (auch die von Make Your Choice)?")
               if st.get("myc") else _("Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen?"))
        msg += self._srv_asks() + "\n\n" + _("Danach DBD neu starten, damit es wirkt.")
        if not self._ask(_("Serverregionen freigeben"), msg, self.srv_release, ok_text=_("Freigeben")):
            return
        self._srv_run(None, _("Alle Regionen freigegeben"))

    @staticmethod
    def _srv_asks() -> str:
        """Not when the program has the rights already: then Windows asks nothing."""
        return "" if regions._already_elevated() else " " + _("Windows fragt gleich nach Administratorrechten.")

    def _srv_run(self, allowed, label):
        """``allowed``: the regions that stay, None = all of them."""
        self._srv_busy, self._srv_job = True, "run"
        for b in self.srv_btns:
            b.state(["disabled"])
        self.srv_status.set(_("Warte auf Windows (Administratorrechte) …"))
        ui.level(self.srv_status_label, "")
        hwnd = self._main_hwnd()

        def work():
            try:
                res = regions.run_job(allowed, hwnd=hwnd, waiting=lambda: self.events.put(("srv_wait",)))
            except Exception as e:
                res = {"ok": False, "error": f"{type(e).__name__}: {e}"}
            self.events.put(("srv_job", res, label))
        threading.Thread(target=work, daemon=True, name="hosts").start()

    def _srv_waiting(self):
        """The helper takes longer than usual: said, and the ping is free – the result still comes (_srv_job_done)."""
        self._srv_busy, self._srv_job = False, "late"
        self.srv_btns[0].state(["!disabled"])
        self._srv_refresh()

    def _srv_job_done(self, res, label):
        if self._srv_job != "late":                    # else the mark is a ping's that still runs
            self._srv_busy = False
        self._srv_job = ""
        if not self._srv_busy:
            self.srv_btns[0].state(["!disabled"])
        self._srv_refresh()
        if res.get("ok"):
            if res.get("changed", True):
                self._log(_("Serverregionen: {text}. DBD neu starten, damit es wirkt.", text=label), "System")
                self.srv_status.set(_("Übernommen. DBD jetzt neu starten.") + "  " + self.srv_status.get()
                                    + ("  " + _("DBD läuft gerade – die Änderung gilt erst nach einem Neustart von DBD.")
                                       if self.game is not None else ""))
            else:
                self.srv_status.set(_("Keine Änderung nötig.") + "  " + self.srv_status.get())
        else:
            err = home_masked(res.get("error")) or _("unbekannter Fehler")
            self._log(_("Serverregionen: {text}", text=err), "System" if res.get("cancelled") else "Fehler")
            self.srv_status.set(err)
            ui.level(self.srv_status_label, "" if res.get("cancelled") else "err")       # 1.24.3
