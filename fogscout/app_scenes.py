"""Seite Aufnahmen, tab "Szenen" (1.57.177): the scene search – "two downs within 20 seconds" over all recordings
(scenes.search in a thread, the drive may sleep); a double-click opens the recording there. It makes no clips.

Mixin of App (app.py) – uses App's attributes; never imports app.py."""
from __future__ import annotations

import logging
import threading
import time
from types import SimpleNamespace

from . import history, recindex, scenes, uimodel as ui
from .appconst import STATS_PERIODS
from .catalog import shown as map_shown
from .diagnose import Told
from .i18n import N_, _
from .roundreport import KIND_NAMES, LEAD_S
from .textnorm import fmt_duration

log = logging.getLogger(__name__)

SCENE_ROLES = [("all", N_("Alle Rollen")), ("killer", N_("Killer")), ("survivor", N_("Survivor"))]


class ScenesTab:
    def _tab_scenes(self, f):
        self._scene_rows = {}                      # iid -> scenes.Scene on display
        self._scene_library = scenes.Library()
        self._scene_seq, self._scene_key = 0, None  # newest search · what the shown (or running) one was for
        ask = ui.Frame(f)
        ask.pack(fill="x", pady=(0, 6))
        self._scene_kinds = [(k, _(KIND_NAMES[k])) for k in scenes.KINDS]
        self._scene_counts = [(n, _("mindestens {n}×", n=n)) for n in scenes.COUNTS]
        self._scene_windows = [(s, _("innerhalb {n} s", n=s)) for s in scenes.WINDOWS]
        self.scene_kind_var = ui.StringVar(value=self._scene_kinds[0][1])
        self.scene_count_var = ui.StringVar(value=self._scene_counts[1][1])
        self.scene_window_var = ui.StringVar(value=self._scene_windows[1][1])
        self._scene_combo(ask, self.scene_count_var, self._scene_counts, _("Anzahl"), 15, first=True)
        self._scene_combo(ask, self.scene_kind_var, self._scene_kinds, _("Ereignis"), 16)
        self.scene_window_cb = self._scene_combo(ask, self.scene_window_var, self._scene_windows, _("Zeitfenster"), 15)
        fr = ui.Frame(f)
        fr.pack(fill="x", pady=(0, 6))
        self._scene_periods = [(k, _(label)) for k, label in STATS_PERIODS]
        self._scene_roles = [(k, _(label)) for k, label in SCENE_ROLES]
        self._scene_maps, self._scene_killers = [(None, _("Alle Maps"))], [(None, _("Alle Killer"))]
        self.scene_period_var = ui.StringVar(value=self._scene_periods[0][1])
        self.scene_map_var = ui.StringVar(value=self._scene_maps[0][1])
        self.scene_role_var = ui.StringVar(value=self._scene_roles[0][1])
        self.scene_killer_var = ui.StringVar(value=self._scene_killers[0][1])
        self._scene_combo(fr, self.scene_period_var, self._scene_periods, _("Zeitraum"), 16, first=True)
        self.scene_map_cb = self._scene_combo(fr, self.scene_map_var, self._scene_maps, _("Map"), 20)
        self._scene_combo(fr, self.scene_role_var, self._scene_roles, _("Rolle"), 13)
        self.scene_killer_cb = self._scene_combo(fr, self.scene_killer_var, self._scene_killers, _("Killer"), 16)
        self._farming_box(fr).pack(side="left", padx=(8, 0))
        row = ui.Frame(f)
        row.pack(fill="x", pady=(0, 6))
        self.scene_state_var = ui.StringVar(value="")
        ui.Label(row, textvariable=self.scene_state_var, style="Dim.TLabel", wraplength=560).pack(side="left")
        self.scene_open_btn = ui.Button(row, text=_("Szene ansehen"), state="disabled",
                                        command=lambda: self._scene_open(next(iter(self.scene_table.selection()), "")))
        self.scene_open_btn.pack(side="right")
        cols = (("when", _("Wann"), 110, "w"), ("map", _("Map"), 150, "w"), ("role", _("Rolle/Killer"), 120, "w"),
                ("at", _("Stelle"), 60, "w"), ("what", _("Szene"), 170, "w"))
        self.scene_table = t = ui.Treeview(f, columns=[c[0] for c in cols], show="headings", height=14,
                                           selectmode="browse")
        for key, title, width, anchor in cols:
            t.heading(key, text=title, anchor=anchor)
            t.column(key, width=width, anchor=anchor, stretch=key == "map")
        t.pack(fill="both", expand=True)
        t.bind("<<TreeviewSelect>>", lambda e: self._scene_buttons())
        t._dbdms_open = self._scene_open
        ui.folded(ui.Label(f, text=_("Gesucht wird in den Ereignissen, die Fog Scout während der Aufnahme aus der "
                                      "Survivor-Liste gelesen hat. Was dabei nicht erkannt wurde, findet die Suche "
                                      "nicht. Gezählt werden alle Survivor zusammen. Aufnahmen vor Version 1.57.135 "
                                      "haben keine Ereignisse. Die Suche erstellt keine Clips."),
                           style="Dim.TLabel", wraplength=560)).pack(anchor="w", pady=(6, 0))
        self.rec_nb.bind("<<NotebookTabChanged>>", lambda e: (self._rec_top_line(), self._scenes_look(), self._shots_look()))

    def _scene_combo(self, parent, var, values, name, width, first=False):
        cb = ui.Combobox(parent, textvariable=var, values=[lbl for _k, lbl in values], state="readonly", width=width)
        cb._dbdms_name = name
        cb.pack(side="left", padx=(0 if first else 8, 0))
        cb.bind("<<ComboboxSelected>>", lambda e: self._scenes_look())
        return cb

    @staticmethod
    def _scene_pick(var, values):
        return next((k for k, lbl in values if lbl == var.get()), values[0][0])

    def _scene_options(self, recs):
        """The maps and killers there are recordings of; a choice that is gone goes back to "all"."""
        maps = [(None, _("Alle Maps"))] + [(m, map_shown(m)) for m in sorted({r.label for r in recs if r.label})]
        killers = [(None, _("Alle Killer"))] + [(k, killer) for k, killer in sorted(
            {(r.killer, self._scene_killer_name(r.killer)) for r in recs if r.role == "killer" and r.killer},
            key=lambda x: x[1])]
        for attr, var, cb, new in (("_scene_maps", self.scene_map_var, self.scene_map_cb, maps),
                                   ("_scene_killers", self.scene_killer_var, self.scene_killer_cb, killers)):
            if new != getattr(self, attr):
                setattr(self, attr, new)
                cb.configure(values=[lbl for _k, lbl in new])
                if var.get() not in [lbl for _k, lbl in new]:
                    var.set(new[0][1])

    @staticmethod
    def _scene_killer_name(killer):
        from .lobby import killer_label
        return killer_label(killer)

    def _scene_recs(self, recs) -> list:
        """The recordings with role and killer as the round knows them now (corrected in the statistics, or read
        after the recording had begun)."""
        by_t = {r.t: r for r in self._joined().rounds}
        out = []
        for r in recs:
            rnd = by_t.get(r.t)
            role, killer = self._who_played(r, rnd)
            out.append(SimpleNamespace(t=r.t, file=r.file, events=r.events, label=r.label, role=role, killer=killer,
                                       farming=r.farming, root=getattr(r, "root", None)))
        return out

    def _scenes_look(self):
        """Search again when the tab is open and the question, the filters or the index changed since the last time."""
        if self.rec_nb.select() != str(self.rec_scenes_tab):
            return
        folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") else None
        recs = self._scene_recs(self._rec_index(folder)[0])
        self._scene_options(recs)
        kind = self._scene_pick(self.scene_kind_var, self._scene_kinds)
        n = self._scene_pick(self.scene_count_var, self._scene_counts)
        window = self._scene_pick(self.scene_window_var, self._scene_windows)
        self.scene_window_cb.configure(state="readonly" if n > 1 else "disabled")
        period = self._scene_pick(self.scene_period_var, self._scene_periods)
        role = self._scene_pick(self.scene_role_var, self._scene_roles)
        killer = self._scene_pick(self.scene_killer_var, self._scene_killers)
        chosen = recindex.select_recordings(
            recs, since=history.period_start(period, time.time()) if period != "all" else None,
            map_label=self._scene_pick(self.scene_map_var, self._scene_maps), role=None if role == "all" else role,
            hide_farming=self._farming_hidden())
        if killer:
            chosen = [r for r in chosen if r.killer == killer]
        key = (folder, kind, n, window if n > 1 else 0, tuple((r.t, r.file, r.events, r.role, r.killer, r.root) for r in chosen))
        if key == self._scene_key:
            return
        self._scene_key = key
        self._scene_seq += 1
        seq = self._scene_seq
        if not chosen:
            self._scenes_show(seq, ([], 0, 0))
            self.scene_state_var.set(
                _("Keine Aufnahme passt zu den Filtern oben.") if folder is not None or recs
                else _("Aufnahme-Laufwerk nicht angeschlossen.") if self.settings.get("rec_folder")
                else _("Noch kein Aufnahmeordner gewählt."))
            return
        self.scene_state_var.set(_("Suche läuft …"))

        def run():
            try:
                found = scenes.search(folder, chosen, kind, n, window, self._scene_library,
                                      stop=lambda: self._scene_seq != seq or self._quitting)
            except Exception:                                        # noqa: BLE001 – the tab says so, the log why
                log.exception("Szenensuche")
                found = False
            if found is not None:
                self.events.put(("call", self._scenes_show, (seq, found)))
        threading.Thread(target=run, daemon=True, name="scene-search").start()

    def _scenes_show(self, seq, found):
        if seq != self._scene_seq:                                   # a newer question was asked meanwhile
            return
        t = self.scene_table
        t.delete(*t.get_children())
        self._scene_rows = {}
        if found is False:
            self._scene_key = None                                   # the next look tries again
            self.scene_state_var.set(_("Suche fehlgeschlagen – Details in fogscout.log"))
            self._scene_buttons()
            return
        hits, known, unknown = found
        kind = _(KIND_NAMES[self._scene_pick(self.scene_kind_var, self._scene_kinds)])
        for k, s in enumerate(hits[:scenes.MAX_SCENES]):
            iid = str(k)
            self._scene_rows[iid] = s
            what = kind if s.n == 1 else _("{n}× {what} in {s} s", n=s.n, what=kind, s=round(s.end - s.start))
            t.insert("", "end", iid=iid, values=(
                time.strftime("%d.%m.%y %H:%M", time.localtime(s.rec.t)), map_shown(s.rec.label) or "–",
                self._rec_role(s.rec, None), fmt_duration(s.start), what))
        bits = [_("Szenen: {n} · Aufnahmen: {k}", n=len(hits), k=len({(s.rec.t, s.rec.file) for s in hits}))]
        if len(hits) > scenes.MAX_SCENES:
            bits.append(_("die neuesten {n} gezeigt", n=scenes.MAX_SCENES))
        bits.append(_("{n} durchsucht", n=known))
        if unknown:
            bits.append(_("{n} ohne Ereignisse", n=unknown))
        self.scene_state_var.set(" · ".join(bits))
        self._scene_buttons()

    def _scene_buttons(self):
        self.scene_open_btn.configure(state="normal" if self.scene_table.selection() else "disabled")

    def _scene_open(self, iid):
        """The recording at the scene, a few seconds before it. The rounds' filters are another tab's: when they hide
        the recording asked for, they go back to "all"."""
        s = self._scene_rows.get(str(iid))
        if s is None:
            return
        at = max(0.0, s.start - LEAD_S)
        if not self._show_round_recording_at(s.rec.t, at):
            self._rec_filters_reset("rec")
            if not self._show_round_recording_at(s.rec.t, at):
                self._log(Told(_("Aufnahme fehlt: {file}", file=s.rec.file), s.rec.file), "Fehler")
