"""Mixin of App (1.26, user: "wenn man was sucht soll sich das GUI verdunkeln und Vorschläge anhand der Suche geben
(evtl. Claude API Key benutzen?)"): the command palette's entries and what a pick does, and the optional question to
Claude (askclaude) with its settings card under Einstellungen → Verbindungen.

Entries (palette.Entry, ids stable across openings): the settings the window's search finds (``s:``), the pages
(``p:``), the maps of the catalogue (``m:``), the actions that can do something now (``a:``) and the last rounds
(``r:``). Claude gets only the settings, pages and actions (id + title) – never maps, rounds or anything of the
game (CLAUDE.md, harte Regel „Claude-Suche“)."""
from __future__ import annotations

import threading
import time

from . import askai, i18n, launch, overview, palette, scope, settingspec, spotify, statsclaude, tour
from . import uimodel as ui
from .appconst import SELECTABLE
from .i18n import N_, _

ROUNDS_KEPT = 50          # the last rounds offered
CLAUDE_KINDS = ("setting", "page", "action")     # what Claude may see (titles of the program's own texts)
CLAUDE_BOXES = ("claude_on", "claude_editor", "claude_image", "claude_frame", "claude_stats")
# FSC-0016: the services to choose from (setting ai_service) – names of products and companies, never translated
SERVICE_LABELS = (("claude", "Claude (Anthropic)"), ("openai", "ChatGPT (OpenAI)"), ("gemini", "Gemini (Google)"))
# 1.36 (user: costs shown, model selectable): the models offered, cheapest last (each adapter's MODELS/PRICES)
MODEL_LABELS = {
    "claude": (("opus", N_("Opus – am genauesten")), ("sonnet", N_("Sonnet – halber Preis")),
               ("haiku", N_("Haiku – am günstigsten"))),
    "openai": (("astra", N_("Astra – am genauesten, viermal so teuer wie Sol")), ("sol", N_("Sol – empfohlen")),
               ("terra", N_("Terra – halber Preis von Sol")), ("luna", N_("Luna – am günstigsten"))),
    "gemini": (("carbon", N_("Carbon – am genauesten, fast dreimal so teuer wie Helium")), ("helium", N_("Helium – empfohlen")),
               ("flash-lite", N_("Flash-Lite – am günstigsten"))),
}


def usd(value: float) -> str:
    """An estimated amount in dollars as the language writes it ("0,04 $" / "$0.04"); under a cent "< 0,01 $"."""
    v = max(0.0, float(value or 0.0))
    num = "0.00" if v == 0 else ("< 0.01" if v < 0.01 else f"{v:.2f}")
    return (num.replace(".", ",") + " $") if i18n.current() == "de" else ("$" + num if v >= 0.01 or v == 0
                                                                         else "< $0.01")


def _fixed(text: str) -> bool:
    """A fixed program text – also "Position (Musik)": a fixed text with the fixed name of its tab."""
    t = str(text or "").strip()
    if i18n.is_program_text(t):
        return True
    if t.endswith(")") and " (" in t:
        head, _sep, tail = t[:-1].rpartition(" (")
        return i18n.is_program_text(head) and i18n.is_program_text(tail)
    return False


def claude_catalogue(entries) -> tuple[list, dict]:
    """1.28 (audit F1, Datenschutz): what the Claude search may send – a positive list. An entry goes only when
    (1) it is a setting, page or action, (2) its widget kind allows it (``Entry.static``, set by the window only for
    tick boxes, buttons, titles, sliders and tabs – never labels, which hold status lines, paths, pings, statistics)
    and (3) its title and sub are verbatim the program's own texts (i18n.is_program_text). The ids are opaque
    ("e1" …) so no entry text travels twice. Returns ([(id, text)], {id: entry id})."""
    out, ids = [], {}
    for e in entries:
        if e.kind not in CLAUDE_KINDS or not e.static or not _fixed(e.title) or (e.sub and not _fixed(e.sub)):
            continue
        cid = f"e{len(out) + 1}"
        ids[cid] = e.id
        out.append((cid, e.title + (f" ({e.sub})" if e.sub else "")))
    return out, ids


class PaletteMixin:
    # ---------------------------------------------------------- "Minimal / Alles" (FSC-0081)
    def _palette_there(self, action, arg=None) -> bool:
        """Does the scope in effect have what an entry does or leads to?"""
        page = {"page": arg, "round": "stats"}.get(action) or action.startswith("tour.") and action[5:]
        return self.qt.page_there(page) if page else not self._minimal() or action not in scope.HIDDEN_COMMANDS

    def _palette_only(self) -> list:
        """What only "Alles" has, by its name – found where nothing else fits (palette.rank). It leads to the row "Umfang" and
        never changes the scope itself."""
        if not self._minimal():
            return []
        from .qt_common import PAGE_SUBTITLES
        from .qt_window import PAGES
        words = {label: [PAGE_SUBTITLES.get(key, "")] for key, label in PAGES if not self.qt.page_there(key)}
        words.setdefault("Overlay", []).extend(name for key, name in SELECTABLE if key not in ("map", "text", "loadouts"))
        words.update({N_("Aufnahme starten"): [], N_("Clip speichern"): []})
        for title, below in settingspec.gone_names(settingspec.gone(True, self._region_set())):
            words.setdefault(title, []).extend(below)
        return [palette.Entry("only", "o:" + title, _(title), _("Umstellen unter Einstellungen → Allgemein → Umfang."), action="scope",
                              words=" ".join([i18n.other(_(title))] + [w for b in below if b for w in (_(b), i18n.other(_(b)))]))
                for title, below in words.items()]

    # ---------------------------------------------------------- entries
    def _palette_actions(self) -> list:
        acts = overview.actions(self)
        out = []
        for key in ("confirm", "scan", "choose", "toggle", "rotate", "reject", "layout", "floor", "power"):
            v = acts.get(key)
            if v:
                out.append((key, v[1]))
        out.append(("test", self.test_btn.cget("text") if hasattr(self, "test_btn") else _("Overlay testen")))
        out.append(("edit", self.edit_btn.cget("text") if hasattr(self, "edit_btn") else _("Anordnen")))
        if self.settings.get("rec_on") or self.settings.get("rec_folder"):
            rec = getattr(self, "recorder", None)
            out.append(("record", _("Aufnahme stoppen") if rec is not None and rec.recording else _("Aufnahme starten")))
            out.append(("clip", _("Clip speichern")))
        out += [("update", _("Jetzt nach Updates suchen")), ("diagnose", _("Diagnose kopieren")),
                ("setup", _("Einrichtung starten")), ("tour", _("Einführung starten"))]
        out += [("tour." + c.id, _("Einführung: {page}", page=_(c.title))) for c in tour.CHAPTERS if c.page]     # FSC-0094
        if self._claude_stats_ready():                 # 1.36: fixed statistics questions (claude_stats on)
            out += [("claude_week", _("{ki}: Woche zusammenfassen")),
                    ("claude_build", _("{ki}: Welcher Build läuft am besten?"))]
        out += [(key, title) for key, title, step in (("back", _("Zurück"), -1), ("forward", _("Vorwärts"), 1))
                if self.qt.can_go(step)]               # FSC-0012: between the pages, only where there is a way
        return [palette.Entry("action", "a:" + key, title, action=key, static=i18n.is_program_text(title))
                for key, title in out if self._palette_there(key)]

    def _palette_pages(self) -> list:
        from .qt_common import OVERVIEW_MINIMAL, PAGE_SUBTITLES
        from .qt_window import PAGES
        subs = {**PAGE_SUBTITLES, **({"overview": OVERVIEW_MINIMAL} if self._minimal() else {})}
        return [palette.Entry("page", "p:" + key, _(label), _(subs.get(key, "")), action="page", arg=key,
                              words=i18n.other(_(label)), static=True)
                for key, label in PAGES if self.qt.page_there(key)]

    def _palette_settings(self) -> list:
        return self.qt.setting_entries()

    def _palette_maps(self) -> list:
        out = []
        for mid, m in self.catalog.maps.items():
            try:
                v = m.image_for(1)[1]
            except Exception:
                v = 1
            realm = m.realm_title                      # 1.50: zh → zh-Hans as well (catalog.SHOWN_LANG)
            words = " ".join(list(m.names.values()) + list(m.realm_names.values()) + list(m.aliases or ()))
            out.append(palette.Entry("map", "m:" + mid, m.title, realm, action="map",
                                     arg=(mid, v), alt="show", words=words))
        return out

    def _palette_rounds(self) -> list:
        if not self._palette_there("round"):           # a hit leads to the statistics
            return []
        try:
            rows = overview.last_rounds(self, ROUNDS_KEPT)
        except Exception:
            return []
        out = []
        for r in rows:
            when = time.strftime("%d.%m.%Y %H:%M", time.localtime(r.t))
            out.append(palette.Entry("round", "r:" + repr(r.t), r.map, when + (" · " + r.text if r.text else ""),
                                     action="round", arg=r.t, alt="recording" if r.recording else "",
                                     words=r.label))         # 1.50: the stored English name finds it as well
        return out

    def _palette_build(self) -> list:
        entries = []
        for part in (self._palette_actions, self._palette_pages, self._palette_settings, self._palette_maps,
                     self._palette_rounds, self._palette_only):
            try:
                entries += part()
            except Exception:
                import logging
                logging.getLogger("fogscout").exception("Suche: Einträge")
        self._palette_by_id = {e.id: e for e in entries}
        return entries

    def _claude_ready(self) -> bool:
        return bool(self.settings.get("claude_on", False)) and askai.valid_key(self._claude_key())

    def _claude_stats_ready(self) -> bool:
        """1.35: the search may also ask Claude about the summed-up round values."""
        return bool(self.settings.get("claude_stats", False)) and askai.valid_key(self._claude_key())

    def _ai_name(self) -> str:
        """FSC-0016: the picked service ("claude" | "openai" | "gemini"); anything unknown in the settings is Claude."""
        return askai.service(self.settings.get("ai_service")).name

    def _ai_names(self) -> dict:
        """The texts name the picked service; returns the texts that changed (i18n.set_ai)."""
        api = askai.service(self._ai_name()).api
        return i18n.set_ai(api.LABEL, api.HOST, api.SITE, api.SITE_HOST, api.KEY_PREFIX)

    def ai_set_up(self) -> bool:
        """The picked service has a key of its form and the user confirmed the notice (overview.connections)."""
        name = self._ai_name()
        return askai.service(name).told and askai.valid_key(askai.Key(name, getattr(self, "_claude_loaded", "")))

    def _session_key(self) -> str:
        """A key of the picked service that could not be stored encrypted (1.28): for this run only."""
        return self.__dict__.setdefault("_ai_session_keys", {}).get(self._ai_name(), "")

    def _claude_key(self) -> askai.Key:
        """The picked service's key: one typed this session that could not be stored encrypted (1.28), else the stored
        one. It carries its service with it: a switch while a request is on its way sends it nowhere else."""
        name = self._ai_name()
        return askai.Key(name, self._session_key() or spotify.unprotect(self.settings.get(name + "_key", "") or ""))

    def _claude_stored_words(self) -> str:
        """1.28 (audit F2): says honestly how the key is kept – never „verschlüsselt“ when it is not."""
        stored = self.settings.get(self._ai_name() + "_key", "") or ""
        if self._session_key():
            return _("nur für diese Sitzung – die Windows-Verschlüsselung ist nicht verfügbar")
        if self._ai_name() + "_key" in self.settings.unsaved:
            return _("nicht gespeichert – die Einstellungen liessen sich nicht schreiben, der Key gilt bis zum Beenden")
        if spotify.is_legacy(stored):
            return _("unverschlüsselt gespeichert (alt)")
        if spotify.is_encrypted(stored) and spotify.unprotect(stored):
            return _("verschlüsselt gespeichert")
        return ""

    # ---------------------------------------------------------- events of the palette
    def _palette_event(self, action, arg):
        if action == "palette_open":
            self._qt_event("search_open")             # the pages filled, the window's search index new
            self.qt.palette_entries(self._palette_build(), recent=self.settings.get("palette_recent") or [],
                                    claude=self._claude_ready(), stats=self._claude_stats_ready())
        elif action == "palette_pick":
            entry_id, alt, *permit = arg
            e = getattr(self, "_palette_by_id", {}).get(entry_id)
            if e is None:
                return
            if e.kind != "only":
                self.settings.set("palette_recent", palette.remember(self.settings.get("palette_recent") or [], e.id))
                self._save_soon()
            self.qt.palette_entries(self.qt._palette_entries, recent=self.settings.get("palette_recent"))
            self._palette_run(e, bool(alt), *permit)
        else:
            question, permit = arg if isinstance(arg, tuple) else (arg, None)
            if permit is None or permit is self._palette_permit:     # else: clicked again, typed on or closed since
                (self._palette_ask if action == "palette_ask" else self._palette_ask_stats)(str(question or ""), permit)

    def _palette_run(self, e, alt: bool, permit=None):
        q = self.qt
        if e.action == "scope" or not self._palette_there(e.action, e.arg):      # … or the scope changed since the list was made
            self._reveal_rec("st.scope")
        elif e.action == "found":
            q.go_to_found(e.arg)
        elif e.action == "page":
            q.show_page(e.arg)
        elif e.action == "map":
            mid, v = e.arg
            if mid not in self.catalog.maps:
                return
            if alt:
                self.show_map(mid, int(v), "manual")
            else:
                q.show_page("maps")
                q.maps.open_big((mid, int(v)))
        elif e.action == "round":
            if alt:
                self._show_round_recording(e.arg)
            else:
                self._show_round(e.arg)
        elif e.action.startswith("tour."):
            self._help_open(e.action)
        else:
            if e.action == "record":                  # 1.57.174: what the line says – a round started meanwhile, and
                rec = getattr(self, "recorder", None)                        # "Aufnahme starten" stopped its recording
                if (rec is not None and bool(rec.recording)) != (e.title == _("Aufnahme stoppen")):
                    return
            {"scan": self.scan_now, "rotate": self.rotate_map, "toggle": self.toggle_overlay,
             "power": self.toggle_overlay_master, "reject": self.reject_detection, "confirm": self._confirm_unsure,
             "layout": self.next_variant, "floor": self.next_floor, "choose": lambda: q.show_page("maps"),
             "test": self.test_overlay, "edit": self.toggle_edit, "record": self.record_toggle,
             "clip": self.mark_clip, "diagnose": self.show_diagnose, "setup": lambda: q.show_setup(True),
             "tour": lambda: self._help_open("tour"),
             "update": self._palette_update, "claude_week": lambda: self._palette_ask_fixed("week", permit),
             "claude_build": lambda: self._palette_ask_fixed("build", permit),
             "back": lambda: q.go(-1), "forward": lambda: q.go(1)}.get(e.action, lambda: None)()

    def _palette_update(self):
        self.qt.show_page("settings")
        self._qt_refresh(force=True)
        self.qt.reveal("settings", "st.upd_btn")
        self.check_update()

    # ---------------------------------------------------------- Claude
    @property
    def _palette_permit(self):
        """What the question was allowed whose answer the search may show – kept by its window, which ends it (a click on
        „… fragen“, other words, closed)."""
        return self.qt.palette.permit

    @_palette_permit.setter
    def _palette_permit(self, permit):
        self.qt.palette.permit = permit

    def _ai_changed(self):
        """FSC-0028 (8): every window drops what it shows of an answer it may not show any more."""
        from .qt_common import ai_changed
        ai_changed()
        p = getattr(getattr(self, "qt", None), "palette", None)
        if p is not None and p.permit_over():             # Codex 11: also while the window around it is hidden
            p.show_error(self._claude_words("changed"))

    def _palette_permit_of(self, kind: str):
        """What a question of the search may be asked with, as it is now – at the click on it."""
        return askai.Permit((lambda: self._claude_key() if self.settings.get("claude_on", False) else "")
                            if kind == "ask" else lambda: self._claude_key() if self._claude_stats_ready() else "")

    def _palette_no(self, text: str):
        """FSC-0028 (Codex 04): the question ends here – nothing is sent, waited for or shown of another one."""
        self._palette_permit = None
        self.qt.palette.show_error(text)

    def _palette_may(self, kind: str, permit):
        """The key of the click, or "" and the search says why. ``permit`` None: it is asked now."""
        self._palette_permit = permit = permit or self._palette_permit_of(kind)
        key = permit.key()
        if not key:                           # FSC-0022 (3): not allowed any more – never with the bare key
            self._palette_no(askai.error_text("changed" if askai.valid_key(self._claude_key()) else "nokey"))
        return key

    def _palette_ask(self, question: str, permit=None):
        if not question.strip() or not self._palette_may("ask", permit):
            return
        catalogue, ids = claude_catalogue(getattr(self, "_palette_by_id", {}).values())
        if not catalogue:                     # nothing fixed to offer: nothing is sent
            self._palette_no(_("{ki} hat nichts Passendes gefunden."))
            return
        self._claude_ids = ids                # with its permit: an answer is only read with the ids of its own question
        key = self._palette_may("ask", self._palette_permit)
        if key:
            self._asker().ask(key, question, catalogue)

    def _palette_ask_stats(self, question: str, permit=None):
        """1.35: a statistics question – the question and statsclaude.summary (counts and rates per group, never a
        single round, never a name) go to Claude once; the answer comes back as plain text."""
        if not question.strip() or not self._palette_may("ask_stats", permit):
            return
        try:
            j = self._joined()
            data = statsclaude.summary(j.rounds, j.off)
        except Exception:
            import logging
            logging.getLogger("fogscout").exception("Claude: Statistik zusammenfassen")
            self._palette_no(_("Die Statistik liess sich nicht zusammenfassen – Details im Log."))
            return
        if self._stats_enough(data.get("rounds"), data):
            self._stats_send(question, data, self._palette_permit)

    def _stats_enough(self, rounds, data: dict) -> bool:
        if not rounds:
            self._palette_no(_("Noch keine Runden – {ki} hätte nichts zum Auswerten."))
        elif not statsclaude.enough(data):    # 1.55.4 (audit SEC-4): never the values of a single round
            self._palette_no(_("Zu wenige Runden – {ki} bekommt die Statistik erst ab {n} Runden.", n=statsclaude.MIN_GROUP))
        else:
            return True
        return False

    def _stats_send(self, question: str, data: dict, permit=None):
        key = self._palette_may("ask_stats", permit)
        if key:
            self._asker().ask_stats(key, question, data)

    def _palette_ask_fixed(self, kind: str, permit=None):
        """1.36: "Woche zusammenfassen" / "Welcher Build läuft am besten?" – the palette opens again with the
        question in its field and Claude's answer below it; sent like a statistics question (statsclaude)."""
        if not self._claude_stats_ready():
            return
        question = (_("Fasse meine Woche im Vergleich zur letzten zusammen: was lief besser, was schlechter?")
                    if kind == "week" else
                    _("Welche meiner Perks laufen am besten – getrennt nach Killer und Survivor?"))
        q = self.qt
        q.palette.open(q._palette_entries, q._palette_recent, q._palette_claude, text=question)
        if not self._palette_may("ask_stats", permit):
            return
        try:
            j = self._joined()
            data = (statsclaude.week(j.rounds, j.off, time.time()) if kind == "week"
                    else statsclaude.summary(j.rounds, j.off))
        except Exception:
            import logging
            logging.getLogger("fogscout").exception("Claude: Statistik zusammenfassen")
            self._palette_no(_("Die Statistik liess sich nicht zusammenfassen – Details im Log."))
            return
        rounds = (data["this_week"]["rounds"] + data["last_week"]["rounds"]) if kind == "week" else data["rounds"]
        if self._stats_enough(rounds, data):
            q.palette.show_waiting()
            self._stats_send(question, data, self._palette_permit)

    def _asker(self):
        a = getattr(self, "asker", None)
        if a is None:                         # started on the first question only
            a = self.asker = askai.Asker(lambda kind, **kw: self.events.put(("claude", kind, kw)))
            a.start()
        return a

    def _claude_event(self, kind, data):
        if kind in ("test_ok", "test_err"):
            # FSC-0022 (F18): only for the service and the key that are still on the card
            permit = data["permit"]           # FSC-0028 (Codex 12): and only the last check
            if (permit is not getattr(self, "_ai_test", None) or not permit.holds()
                    or permit.mark != askai.mark(askai.Key(self._ai_name(), self.cl_key_var.get()))):
                return
            self.cl_status_var.set(_("{ki}: Key funktioniert.") if kind == "test_ok"
                                   else self._claude_words(data.get("error", "net")))
            return
        p = getattr(getattr(self, "qt", None), "palette", None)
        if p is None or p.isHidden() or p.field.text().strip() != str(data.get("question", "")).strip():
            return                            # closed or typed on meanwhile: the answer is stale
        permit = p.permit
        if permit is None or data.get("permit") is not permit:
            return                            # FSC-0028 (7): asked again with the same words – that answer is still to come
        if not permit.holds() and data.get("error") not in ("nokey", "restart"):
            p.show_error(self._claude_words("changed"))     # FSC-0022 (F04): the other service's, or not allowed any more
            return
        if kind == "stats":                                 # 1.35: a statistics answer – plain text, no rows
            p.show_answer(data.get("answer", "") or _("{ki} hat keine Antwort gegeben."), [])
        elif kind == "answer":
            ids = getattr(self, "_claude_ids", {})          # 1.28: the opaque ids back to the entries
            p.show_answer(data.get("answer", ""), [ids[i] for i in data.get("ids") or [] if i in ids])
        else:
            p.show_error(self._claude_words(data.get("error", "net")))

    @staticmethod
    def _claude_words(kind: str) -> str:
        return askai.error_text(kind)

    # ---------------------------------------------------------- settings card (Einstellungen → Verbindungen)
    def _claude_card(self, more):
        cc = self._reg("st.more.claude", ui.LabelFrame(more, text=_("{ki}"), padding=8))
        cc.pack(fill="x", pady=(8, 0))
        sr = ui.Frame(cc)                         # FSC-0016: who answers – one service for all the functions below
        sr.pack(fill="x")
        self._reg("st.more.cl_service.label", ui.Label(sr, text=_("KI-Dienst"))).pack(side="left")
        self.cl_service_var = ui.StringVar(value=dict(SERVICE_LABELS)[self._ai_name()])
        scb = self._reg("st.more.cl_service", ui.Combobox(sr, textvariable=self.cl_service_var, state="readonly",
                                                           width=28, values=[t for _k, t in SERVICE_LABELS]))
        scb.pack(side="left", padx=6)
        scb.bind("<<ComboboxSelected>>", lambda e: self._ai_picked())
        self._reg("st.more.cl_service.hint", ui.Label(cc, text=_(
            "Gilt für alle Funktionen in diesem Kasten. Jeder Dienst hat seinen eigenen API-Key, sein Modell und seine "
            "Kosten."), style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(2, 4))
        self.cl_needs_var = ui.StringVar(value="")         # 1.61.12: what the service asks for – stays, unlike the question
        self._reg("st.more.cl_needs", ui.Label(cc, textvariable=self.cl_needs_var, wraplength=420,
                                                style="Dim.TLabel")).pack(anchor="w", pady=(2, 4))
        self.cl_on_var = ui.BooleanVar(value=bool(self.settings.get("claude_on", False)))
        self._reg("st.more.cl_on", ui.Checkbutton(cc, text=_("In der Suche {ki} fragen können"),
                                                   variable=self.cl_on_var, command=self._claude_box)).pack(anchor="w")
        self.cl_editor_var = ui.BooleanVar(value=bool(self.settings.get("claude_editor", False)))     # 1.27
        self._reg("st.more.cl_editor", ui.Checkbutton(cc, text=_("Im Clip-Editor {ki} nutzen"),
                                                       variable=self.cl_editor_var,
                                                       command=self._claude_box)).pack(anchor="w")
        # 1.35 (user's release of 3.11.2026): pictures and summed-up round values – one switch per function
        self.cl_image_var = ui.BooleanVar(value=bool(self.settings.get("claude_image", False)))
        self._reg("st.more.cl_image", ui.Checkbutton(cc, text=_("Bilder im Bild-Editor an {ki} schicken"),
                                                      variable=self.cl_image_var,
                                                      command=self._claude_box)).pack(anchor="w")
        self.cl_frame_var = ui.BooleanVar(value=bool(self.settings.get("claude_frame", False)))
        self._reg("st.more.cl_frame", ui.Checkbutton(cc, text=_("Standbilder aus Aufnahmen im Clip-Editor an {ki} "
                                                                "schicken"),
                                                      variable=self.cl_frame_var,
                                                      command=self._claude_box)).pack(anchor="w")
        self.cl_stats_var = ui.BooleanVar(value=bool(self.settings.get("claude_stats", False)))
        self._reg("st.more.cl_stats", ui.Checkbutton(cc, text=_("In der Suche Statistik-Fragen an {ki} stellen"),
                                                      variable=self.cl_stats_var,
                                                      command=self._claude_box)).pack(anchor="w")
        self._reg("st.more.cl_privacy", ui.Label(cc, text=_(
            "Bilder können Spielernamen zeigen – sie gehen nur auf deinen Klick „Vorschlagen“ an {ki}, verkleinert "
            "und nur im Speicher; bereits zensierte Bereiche bleiben zensiert. Statistik-Fragen senden nur Zähler "
            "und Quoten je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von "
            "Spielern."), style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(2, 0))
        mr = ui.Frame(cc)                         # 1.36: the model for every Claude request
        mr.pack(fill="x", pady=(6, 0))
        self._reg("st.more.cl_model.label", ui.Label(mr, text=_("Modell"))).pack(side="left")
        self.cl_model_var = ui.StringVar(value="")
        mcb = self._reg("st.more.cl_model", ui.Combobox(mr, textvariable=self.cl_model_var, state="readonly",
                                                         width=28, values=[]))
        self.cl_model_box = mcb
        mcb.pack(side="left", padx=6)
        mcb.bind("<<ComboboxSelected>>", lambda e: self._claude_setting())
        self.cl_newer_var = ui.StringVar(value="")         # FSC-0022 (F09): shown only, never used by itself
        self._reg("st.more.cl_newer", ui.Label(cc, textvariable=self.cl_newer_var, wraplength=420,
                                                style="Dim.TLabel")).pack(anchor="w", pady=(2, 0))
        self._ai_models_show()
        self.cl_cost_var = ui.StringVar(value="")
        self._reg("st.more.cl_cost", ui.Label(cc, textvariable=self.cl_cost_var, wraplength=420,
                                               style="Dim.TLabel")).pack(anchor="w", pady=(2, 0))
        self._claude_cost_show()
        boxes = [w for w in cc.winfo_children() if isinstance(w, ui.Checkbutton)]
        row = ui.Frame(cc)
        row.pack(fill="x", pady=(4, 0))
        self._reg("st.more.cl_key.label", ui.Label(row, text=_("API-Key"))).pack(side="left")
        self._claude_loaded = self._claude_key()      # 1.28: the key is written only when the field really changes
        self.cl_key_var = ui.StringVar(value=self._claude_loaded)
        self.cl_key_var.trace_add("write", lambda *a: self._claude_setting())
        key = self._reg("st.more.cl_key", ui.Entry(row, textvariable=self.cl_key_var, width=34))
        key._dbdms_secret = True
        key.pack(side="left", padx=6)
        test = self._reg("st.more.cl_test", ui.Button(row, text=_("Key prüfen"), command=self._claude_test))
        test.pack(side="left")
        clear = self._reg("st.more.cl_clear", ui.Button(row, text=_("Key löschen"), command=self._claude_clear))
        clear.pack(side="left", padx=(6, 0))
        self._ai_controls = [scb, *boxes, mcb, key, test, clear]
        row2 = ui.Frame(cc)                       # 1.26.1: straight to the Anthropic Console's pages
        row2.pack(fill="x", pady=(4, 0))
        self._reg("st.more.cl_keys", ui.Button(row2, text=_("API-Key holen"),
                                                command=lambda: launch.open_url(self._ai_api().CONSOLE_KEYS))).pack(side="left")
        self._reg("st.more.cl_billing", ui.Button(row2, text=_("Guthaben aufladen"),
                                                   command=lambda: launch.open_url(self._ai_api().CONSOLE_BILLING))
                  ).pack(side="left", padx=(6, 0))
        self.cl_status_var = ui.StringVar(value="")
        self._reg("st.more.cl_status", ui.Label(cc, textvariable=self.cl_status_var, wraplength=420,
                                                 style="Dim.TLabel")).pack(anchor="w", pady=(4, 0))
        self._reg("st.more.cl_text", ui.Label(cc, text=_(
            "{ki} hilft nur auf deinen Klick und schlägt nur vor – ausgeführt wird erst, was du bestätigst.\n"
            "1. „API-Key holen“ und den Key hier einfügen.\n"
            "2. „Guthaben aufladen“ – ein {ki}-Abo gilt hier nicht.\n"
            "3. Anhaken, wo {ki} helfen darf."),
            style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(4, 0))
        self._claude_setting(save=False)

    # ---- FSC-0028 (28): the settings were replaced (import, reset) and the restart has not come
    def _ai_replaced(self):
        """The whole card shows the new settings – half of it still showed the old service – and can be changed again only
        after the restart: nothing is stored or sent until then."""
        if getattr(self, "cl_status_var", None) is None:
            return
        self.__dict__.pop("_ai_session_keys", None)           # of this run only: gone with the restart
        self.settings.unsaved.clear()
        self._ai_relabel(self._ai_names())
        self._ai_show_stored()
        self._claude_cost_show()
        for w in self._ai_controls:
            w.configure(state="disabled")
        if getattr(self, "qt", None) is not None:
            self._ai_changed()
            self._qt_refresh(force=True)

    def _ai_show_stored(self):
        """Service, boxes, model and key as they are in the settings; the status says that a restart is due. Also after a
        click that still came through: „Einrichten“ has controls of its own for the same values."""
        self.cl_service_var.set(dict(SERVICE_LABELS)[self._ai_name()])
        for k, var in (("claude_on", self.cl_on_var), ("claude_editor", self.cl_editor_var),
                       ("claude_image", self.cl_image_var), ("claude_frame", self.cl_frame_var),
                       ("claude_stats", self.cl_stats_var)):
            var.set(bool(self.settings.get(k, False)))
        self._ai_models_show()
        self._claude_loaded = self._claude_key()
        if self.cl_key_var.get() != self._claude_loaded:      # the field calls _claude_setting
            self.cl_key_var.set(self._claude_loaded)
        self.cl_status_var.set(askai.error_text("restart"))

    # ---- FSC-0016: the choice of the service
    def _ai_api(self):
        return askai.service(self._ai_name()).api

    def _ai_models(self) -> list:
        """[(value of <name>_model, text)] of the model box: the picked service's lines, and by its name a model whose
        price is not known – the one picked and a newer one of the line (FSC-0022, F09)."""
        s = askai.service(self._ai_name())
        rows = [(line, _(text)) for line, text in MODEL_LABELS[s.name]]
        for model in dict.fromkeys((s.exact, self._ai_newer[1] if self._ai_newer[0] == s.name else "")):
            if model:
                shown = s.api.model_name(model)
                rows.append((model, _("{model} – Preis unbekannt", model=shown) if s.api.price(model) is None else shown))
        texts = [text for _value, text in rows]              # FSC-0022 (10): of two with the same name each says its id
        return [(value, f"{text} ({value})" if texts.count(text) > 1 else text) for value, text in rows]

    _ai_newer = ("", "")                      # (service, model) the card shows – read once for the box and the line below

    def _ai_newest(self) -> tuple:
        """FSC-0028 (Codex 20): after the settings were replaced nothing is offered that cannot be picked."""
        s = askai.service(self._ai_name())
        return s.name, "" if askai.blocked() else s.choice.newer()

    def _ai_models_show(self):
        """The model box shows what is really used (askai.set_model takes no other value, F08), the line below it a newer
        one."""
        name = self._ai_name()
        needs = getattr(askai.service(name).api, "NEEDS", "")
        self.cl_needs_var.set(_(needs) if needs else "")
        askai.set_model(self.settings.get(name + "_model"), name)
        self._ai_newer = self._ai_newest()                # FSC-0028 (Codex 29): after it – the newer one of this line
        rows = self._ai_models()
        self.cl_model_box.configure(values=[text for _value, text in rows])
        self.cl_model_var.set(dict(rows)[askai.service(name).pick])
        self._ai_newer_show()

    def _ai_newer_show(self):
        """One line for a newer model of the picked line that is not used by itself because its price is not known."""
        s, new = askai.service(self._ai_name()), self._ai_newer[1]
        self.cl_newer_var.set(_("Neueres Modell: {model} (Preis unbekannt – nicht von selbst benutzt). Du kannst es unter "
                                "„Modell“ selbst wählen.", model=s.api.model_name(new)) if new and new != s.exact else "")

    def _ai_boxes_on(self) -> bool:
        return any(bool(self.settings.get(k, False)) for k in CLAUDE_BOXES)

    def _ai_tell(self, name: str, retry) -> bool:
        """Once per new service: where questions and pictures go from now on – the boxes were ticked for Anthropic. True:
        confirmed (then or before); else the question is on the screen and OK runs ``retry`` again. The check that
        counts is in askai.request: without this nothing is sent. Gemini asks for more (askgemini.NOTICE)."""
        s = askai.service(name)
        if s.told:
            return True
        text = getattr(s.api, "NOTICE", "") or N_(
                "Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt "
                "und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen "
                "können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.")
        if not self._ask(_("{name} benutzen?", name=s.api.LABEL), _(text, company=s.api.COMPANY, host=s.api.HOST), retry,
                         ok_text=_(getattr(s.api, "ACCEPT", "") or N_("Einverstanden"))):
            return False
        s.told = True
        self.settings.set(name + "_told", True)
        self._save_soon()
        return True

    def _ai_picked(self, name: str | None = None):
        """The user picked a service in the card (``name``: again, after the notice)."""
        if askai.blocked():
            self._ai_show_stored()
            return
        if name is None:
            name = next((k for k, t in SERVICE_LABELS if t == self.cl_service_var.get()), self._ai_name())
        if name == self._ai_name():
            return
        if self._ai_boxes_on() and not self._ai_tell(name, lambda: self._ai_picked(name)):
            self.cl_service_var.set(dict(SERVICE_LABELS)[self._ai_name()])      # stays with the old one until then
            return
        self.settings.set("ai_service", name)
        askai.recheck()
        self._save_soon()
        self.cl_service_var.set(dict(SERVICE_LABELS)[name])
        self._ai_relabel(self._ai_names())
        self._ai_models_show()
        self._claude_loaded = self._claude_key()          # before the field: showing a key is not entering one
        self.cl_key_var.set(self._claude_loaded)
        self._claude_setting(save=False)
        self._claude_cost_show()

    def _ai_relabel(self, texts: dict):
        """Every open window names the new service – nobody presses „… an Claude“ and sends it to another."""
        guide = getattr(self, "_guide", None)
        if guide is not None and guide[1].winfo_exists():
            guide[1].destroy()                            # its steps were the other service's
        stack = [self.ui_root] if getattr(self, "ui_root", None) is not None else []
        while stack:
            w = stack.pop()
            stack.extend(w.winfo_children())
            text = w._opts.get("text")
            if isinstance(text, str) and text in texts:
                w.configure(text=texts[text])
            tip = getattr(w, "_dbdms_tip", None)
            if tip is not None and tip() in texts:
                w._dbdms_tip = lambda t=texts[tip()]: t
        if getattr(self, "qt", None) is not None:
            from .qt_common import relabel
            relabel(texts)
            self._qt_refresh(force=True)

    def _claude_box(self):
        """A box of the card was clicked."""
        self._claude_setting()
        if not askai.blocked() and self._ai_boxes_on():
            self._ai_tell(self._ai_name(), self._claude_box)
            self._claude_setting(save=False)

    def _claude_setting(self, save=True):
        if askai.blocked():
            self._ai_show_stored()
            return
        name = self._ai_name()
        key = self.cl_key_var.get().strip()
        if save:
            self.settings.set("claude_on", bool(self.cl_on_var.get()))
            self.settings.set("claude_editor", bool(self.cl_editor_var.get()))
            for k, var in (("claude_image", self.cl_image_var), ("claude_frame", self.cl_frame_var),
                           ("claude_stats", self.cl_stats_var)):
                self.settings.set(k, bool(var.get()))
            askai.recheck()
            # FSC-0022 (10): a text that is no choice any more (the list it came from is gone) changes nothing
            picked, s = next((k for k, t in self._ai_models() if t == self.cl_model_var.get()), None), askai.service(name)
            # FSC-0028 (Codex 28): the box may still show a model that was refused or is not listed any more
            if picked not in (*s.api.PICKS, s.pick, s.choice.newer()):
                self._ai_models_show()
            elif picked != s.pick or picked != self.settings.get(name + "_model"):
                self.settings.set(name + "_model", picked)
                self._ai_models_show()
                self._claude_cost_show()
            # 1.28 (audit F2b): a switch never overwrites the stored key; FSC-0022 (1): nor does a text that is no key
            if key != self._claude_loaded and (not key or askai.valid_key(askai.Key(name, key))):
                self._claude_store(key)
            self._save_soon()
        on = any(v.get() for v in (self.cl_on_var, self.cl_editor_var, self.cl_image_var, self.cl_frame_var,
                                   self.cl_stats_var))
        stored = self.settings.get(name + "_key", "") or ""
        kept = "" if name + " erased" not in self.settings.unsaved else _(
            "{ki}: Der Key ist hier gelöscht, aber die Einstellungen liessen sich nicht speichern – er kann noch in der "
            "Datei auf diesem PC stehen. Bitte „Key löschen“ noch einmal klicken.") if not self._claude_key() else _(
            "Der gelöschte Key davor kann noch in der Datei auf diesem PC stehen – „Key löschen“ versucht es noch einmal, der "
            "neue Key bleibt.")
        if not key and stored and not spotify.unprotect(stored):
            self.cl_status_var.set(_("{ki}: Der gespeicherte Key ist auf diesem PC nicht lesbar – bitte neu "
                                     "eintragen oder „Key löschen“."))
        elif not key and kept:
            self.cl_status_var.set(kept)
        elif not key:
            self.cl_status_var.set(_("{ki}: kein API-Key eingetragen.") if on else "")
        elif not askai.valid_key(askai.Key(name, key)):
            text = (_("{ki}: Das sieht nicht wie ein API-Key aus (beginnt mit {ki_prefix}).")
                    if self._ai_api().KEY_PREFIX else _("{ki}: Das sieht nicht wie ein API-Key aus."))
            self.cl_status_var.set(text + (" " + _("Nicht gespeichert – der bisherige Key gilt weiter.")
                                           if askai.valid_key(self._claude_key()) else "") + (" " + kept if kept else ""))
        elif on and not askai.service(name).told:
            self.cl_status_var.set(askai.error_text("told") + (" " + kept if kept else ""))
        else:
            words = self._claude_stored_words()
            text = (_("{ki}: Key eingetragen.") if on
                    else _("{ki}: Key eingetragen, {ki} ist überall aus."))
            self.cl_status_var.set(text + (" " + _("({how})", how=words) if words else "") + (" " + kept if kept else ""))
        q = getattr(self, "qt", None)
        if q is not None and hasattr(q, "palette_entries"):
            self._ai_changed()
            q.palette_entries(q._palette_entries, claude=self._claude_ready(), stats=self._claude_stats_ready())

    def _claude_store(self, key: str):
        """Writes a newly typed key encrypted; without the Windows encryption it is kept for this session only and
        the stored value stays as it was (never clear text, never Base64). FSC-0022 (F11): an erased key is off the disk
        before this returns, or the card says that it may not be."""
        self._claude_loaded = key
        try:
            self._claude_store_now(key)
        finally:                                          # FSC-0022 (10): the models of the old key are not the new one's
            self._ai_models_show()

    def _claude_store_now(self, key: str):
        name, session = self._ai_name(), self.__dict__.setdefault("_ai_session_keys", {})
        for old in {session.get(name), spotify.unprotect(self.settings.get(name + "_key", "") or "")}:
            if old and old != key:                        # both: a request may be under way with either
                askai.forget(askai.Key(name, old))
        # FSC-0028 (Codex 13): both stay until the file is really written – also when another key is entered meanwhile
        self.settings.unsaved.update({name + "_key"} if key else {name + "_key", name + " erased"})
        if not key:
            session.pop(name, None)
            self.settings.set(name + "_key", "")
            self.settings.save()
            return
        askai.keep(askai.Key(name, key))
        try:
            self.settings.set(name + "_key", spotify.protect(key))
            session.pop(name, None)
        except spotify.CannotProtect:
            session[name] = key
            self._log(_("{ki}: API-Key gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, "
                       "darum wird er nicht gespeichert."), "System")
        self.settings.save()

    def _claude_clear(self):
        """„Key löschen“: only the picked service's key, after a question that names it – also one this PC cannot read. A
        request under way sends nothing more with it (askai.forget)."""
        if askai.blocked():
            self._ai_show_stored()
            return
        name = self._ai_name()
        if name + " erased" in self.settings.unsaved:
            self.settings.save()                          # already confirmed: only the file is still to be written – with the
            self.cl_key_var.set(self._claude_key())       # key that was entered since, never without it
            self._claude_setting(save=False)
            return
        if not (self.settings.get(name + "_key") or self._session_key() or self.cl_key_var.get().strip()):
            self._claude_setting(save=False)              # written meanwhile: the status may still say otherwise
            return
        if not self._ask(_("Key löschen"), _("Den gespeicherten API-Key für {ki} löschen? Beim Anbieter bleibt er gültig, "
                                             "bis du ihn dort widerrufst."),
                         lambda: self._claude_clear() if self._ai_name() == name else None, ok_text=_("Löschen"),
                         danger=True):
            return
        self._claude_store("")
        self.cl_key_var.set("")
        self._claude_setting()

    def _claude_test(self):
        """One small request with a one-line catalogue – says whether the key works (and costs next to nothing)."""
        key = askai.Key(self._ai_name(), self.cl_key_var.get())
        if askai.blocked() or not askai.valid_key(key):
            self._claude_setting(save=False)
            return
        if not self._ai_tell(key.service, self._claude_test):
            return
        permit = askai.Permit(self._claude_key)           # FSC-0022 (3): as every question
        key = permit.key()
        if not key:
            self._claude_setting(save=False)
            return
        self.cl_status_var.set(_("{ki}: prüfe den Key …"))
        self._ai_test, said = permit, {"permit": permit}

        def work():
            try:
                askai.ask(key, "Overview", [("p:overview", "Overview")])
                self.events.put(("claude", "test_ok", said))
            except askai.AskError as e:
                self.events.put(("claude", "test_err", dict(said, error=e.kind)))
            except Exception:
                self.events.put(("claude", "test_err", dict(said, error="bad")))
        threading.Thread(target=work, daemon=True, name="claude-test").start()

    def _claude_editor_key(self) -> str:
        """1.27: the key for the clip editor – "" while the user has not allowed Claude there (or no valid key)."""
        key = self._claude_key()
        return key if self.settings.get("claude_editor", False) and askai.valid_key(key) else ""

    # ---------------------------------------------------------- 1.36: what the requests cost (estimate)
    def _claude_cost_tick(self):
        """A tick step: the cost of replies since the last tick into this month's total (settings, this PC)."""
        if askai.book(self.settings.data):
            self._save_soon()
            self._claude_cost_show()
        if hasattr(self, "cl_newer_var") and self._ai_newer != self._ai_newest():     # FSC-0022: the list of models
            self._ai_models_show()                                                    # came with a question

    def _claude_cost_show(self):
        var = getattr(self, "cl_cost_var", None)
        if var is None:
            return
        if askai.blocked():                      # FSC-0028 (Codex 20): the old key's, the month is the new settings'
            var.set("")
            return
        name = self._ai_name()
        service = askai.service(name)
        m = service.meter

        def this_month(key) -> float:                    # 1.57.174: damaged – the program did not start
            kept = self.settings.get(key)
            return askai.amount(kept.get(time.strftime("%Y-%m"))) if isinstance(kept, dict) else 0
        month, unpriced = this_month(name + "_spent"), int(this_month(name + "_unpriced"))
        used = self._ai_api().model_name(m.model)                 # 1.57.183: the newest of its line, found out from the API
        used = _("Zuletzt benutzt: {model}.", model=used) + " " if used else ""
        known = bool(m.usd or month)
        # FSC-0028 (11): where no answer had a known price it says so instead of "0,00 $"
        session_text = _("unbekannt") if m.unpriced and not m.usd else usd(m.usd)
        month_text = _("unbekannt") if unpriced and not month else usd(month)
        if service.unknown_price():               # FSC-0022 (F09): the user's own pick – no number instead of a wrong one
            var.set(used + _("Kosten: unbekannt – für {model} kennt Fog Scout keinen Preis. Abgerechnet wird in der "
                             "{ki_site}.", model=self._ai_api().model_name(service.pick)))
            return
        more = "" if not known or not (unpriced or m.unpriced) else " " + (
            _("Ohne {n} Anfragen an ein Modell mit unbekanntem Preis.", n=unpriced) if unpriced == m.unpriced else
            _("Ohne die Anfragen an ein Modell mit unbekanntem Preis: {n} in dieser Sitzung, {m} in diesem Monat.",
              n=m.unpriced, m=unpriced))
        var.set(used + _("Kosten (Schätzung nach Listenpreis): diese Sitzung {session} bei {n} Anfragen, diesen Monat "
                         "{month}. Abgerechnet wird in der {ki_site}.", session=session_text, n=m.requests,
                         month=month_text) + more)

    def _claude_image_key(self) -> str:
        """1.35: the key for the screenshot editor – "" while the user has not allowed pictures there."""
        key = self._claude_key()
        return key if self.settings.get("claude_image", False) and askai.valid_key(key) else ""

    def _claude_diag(self) -> str:
        """For the diagnosis: on/off, a key set, counts – never the key, never a question."""
        a = getattr(self, "asker", None)
        name = self._ai_name()
        m = askai.service(name).meter
        cost = "<0.001 $" if 0 < m.usd < 0.0005 else f"{m.usd:.3f} $"
        cost += (f" (ohne {m.unpriced} Anfragen mit unbekanntem Preis)" if m.unpriced else "")
        if not m.usd and (m.unpriced or askai.service(name).unknown_price()):      # FSC-0028 (26): not "0.000 $"
            cost = "unbekannt"
        return (f"KI: Dienst={name}, bestätigt={askai.service(name).told}, Suche an={bool(self.settings.get('claude_on'))}, "
                f"Editor an={bool(self.settings.get('claude_editor'))}, "
                f"Bilder an={bool(self.settings.get('claude_image'))}, "
                f"Standbilder an={bool(self.settings.get('claude_frame'))}, "
                f"Statistik an={bool(self.settings.get('claude_stats'))}, Key gesetzt={bool(self._claude_key())}, "
                f"Modell={self._ai_api().model_name(askai.current_model(name)) or '–'}, "
                f"zuletzt={self._ai_api().model_name(m.model) or '–'}, Anfragen={m.requests}, "
                f"Kosten≈{cost}, aus Cache={m.cached_tokens} Token, "
                + (a.diag_line() if a is not None else "noch nicht gefragt"))
