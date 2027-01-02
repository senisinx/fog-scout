"""Tab "Aufnahmen" (1.5, user's wish: see the recorded rounds in the program, like Medal): the recording index
of the OBS folder as a table with filters, play / show in Explorer / keep / delete, the F8 marks of the marked
row. Only the index in the recording folder is read and – through the recorder thread – written; files are
deleted only when they are named in it.

Mixin of App (app.py) – uses App's attributes; never imports app.py."""
from __future__ import annotations

import dataclasses
import json
import logging
import os
import sys
import threading
import time
import weakref
from types import SimpleNamespace

from . import encoders, history, launch, mapnotes, obsrec, official, project, recindex, recquality, recroots, roundreport, steamshots, tooltip
from . import uimodel as ui
from .catalog import shown as map_shown
from .medialib import montage_items
from .appconst import STATS_PERIODS
from .capture import IS_WIN
from .diagnose import Told, unnamed
from .i18n import N_, _
from .lobby import killer_label
from .textnorm import fmt_duration

# 1.11.5 (user: "die Filterung von Farming find ich kacke" → "überall mitzählen, Schalter zum Ausblenden"): the
# roles only; farming rounds count with them until the box "Farming ausblenden" (shared with the statistics,
# setting hide_farming) takes them out. 1.8.71–1.11.4 had "Farming" and "Alle inkl. Farming" in this list.
REC_ROLES = [("all", N_("Alle Rollen")), ("killer", N_("Killer")), ("survivor", N_("Survivor"))]
REC_ONLY = [("all", N_("Alle Aufnahmen")), ("marked", N_("Mit Marke")), ("kept", N_("Behalten")),
            ("bad", N_("Beschädigt"))]
CLIP_KINDS = [("all", N_("Alle Arten")), ("clip", N_("Clips")), ("instant", N_("Sofort-Clips (F8)")),
              ("still", N_("Standbilder"))]
CLIP_KIND_NAMES = {"clip": N_("Clip"), "instant": N_("Sofort-Clip"), "still": N_("Standbild")}
REC_REFRESH_S = 20            # the table re-reads the index this often while the tab is on display
DELETE_NAMES = 8                # so many names stand in the question about several files
PREVIEW_DELAY_MS = 180               # 1.8.11: the clip preview is built once the marking stays
SHOT_KINDS = [("all", N_("Alle Bilder")), ("taken", N_("Aufgenommen (F12)")), ("edited", N_("Bearbeitet"))]   # 1.12
CLIP_THUMBS = os.path.join("cache", "clips")   # 1.57.83: the clip tiles' pictures (qt_library.ThumbLoader)
TILES_PREWARM = 150                  # 1.57.100: newest clips and recordings whose tile pictures are made ahead
REC_SORTS = (("new", N_("Neueste zuerst")), ("old", N_("Älteste zuerst")), ("map", N_("Map A–Z")),
             ("long", N_("Längste zuerst")), ("big", N_("Grösste zuerst")))      # 1.57.91, recindex.SORTS
CLIP_VIEWS = (("tiles", N_("Kacheln")), ("list", N_("Liste")))
SHOT_THUMBS = os.path.join("cache", "shots")   # 1.12.2: the gallery's thumbnails (thumbs.py), gitignored
SECURE_POLL_MS = 100                 # 1.18.1: quit phase 1 looks this often whether the editors' states are safe
DEFERRED = weakref.WeakSet()   # 1.57.110: Apps whose quit/update waits for the editors (tests end them)
SECURE_NOTE_S = 1.0                  # … says so after this long
SECURE_ASK_S = 10.0                  # … and asks after this long (never ends the process with a state unsaved)
log = logging.getLogger("fogscout")
ROUND_TILE_W = 190                   # FSC-0111: … of the picture in a round's tile at the least: one column leaves the player its room


def fmt_bytes(n: float) -> str:
    gb = n / 1024 ** 3
    if gb >= 1000:
        return f"{gb / 1024:.2f} TB"
    if gb >= 10:
        return f"{gb:.0f} GB"
    if gb >= 1:
        return f"{gb:.1f} GB"
    if n >= 1024 ** 2:
        return f"{n / 1024 ** 2:.0f} MB"
    return f"{n / 1024:.0f} KB"


CAUSES = {                     # 1.25: the card names the cause in words, not as a Python exception
    "ConnectionRefusedError": N_("OBS läuft nicht, oder sein WebSocket-Server ist aus"),
    "TimeoutError": N_("OBS antwortet nicht"),
    "timeout": N_("OBS antwortet nicht"),
    "ConnectionResetError": N_("OBS hat die Verbindung getrennt"),
}


OWN_CAUSES = obsrec.OWN_CAUSES                   # FSC-0099: the same for Fog Scout's own recording


def cause_words(cause: str) -> str:
    """1.25 (audit: "Ursache: ConnectionRefusedError" on the recording card): the known causes in words; anything
    else as it came (an OBS message is already words)."""
    key = str(cause or "").strip()
    return _(CAUSES[key]) if key in CAUSES else key


def rec_card_text(d: dict | None, extra_s: float = 0.0, clip_s: int = 0, now: float | None = None,
                  last_clip=None, own: bool = False) -> tuple[str, str, str]:
    """1.15 (pure): the recording card's three lines from the last ``obs_status`` event ``d`` (obsrec.Recorder._poll;
    None = none yet) – (state, values, warning). ``extra_s`` = seconds since that event while recording (the clock
    runs on between two polls), ``clip_s`` = the F8 clip length (warned about when OBS's buffer is shorter),
    ``last_clip`` = (file name, time) of the last F8 clip. FSC-0099: ``own`` = Fog Scout records by itself; "connected" is
    then that it can, "error" the kind of what keeps it from it ("" = DBD does not run)."""
    now = time.time() if now is None else now
    if not d:
        return _("Wartet auf DBD") if own else _("Warte auf OBS …"), "", ""
    if own and not d.get("connected"):
        why = str(d.get("error") or "")
        if not why:
            return _("Wartet auf DBD"), "", ""
        return _("Aufnahme nicht möglich"), _(OWN_CAUSES[why]) if why in OWN_CAUSES else _("Ursache: {cause}", cause=why), ""
    if not d.get("connected"):
        why = d.get("error") or ""
        head = _("OBS nicht erreichbar")
        if why.startswith(head):                   # 1.23: the recorder's message repeats title and advice –
            cause = why.rsplit("(", 1)[-1].rstrip(")") if why.endswith(")") else ""   # keep only the cause
            why = _("Ursache: {cause}", cause=cause_words(cause)) if cause else ""
        return _("OBS nicht erreichbar"), (_("OBS starten, WebSocket-Server einschalten, Port/Passwort prüfen (Einstellungen → "
                                              "Verbindungen → OBS → Verbindung testen). {why}",
                                              why=why).strip()), ""     # 1.38.10: was „Aufnahmen“ (moved in 1.28)
    rec, paused = bool(d.get("recording")), bool(d.get("paused"))
    secs = float(d.get("seconds") or 0.0) + (extra_s if rec and not paused else 0.0)
    if rec:
        bits = [_("Pausiert") if paused else _("Nimmt auf")]       # 1.24.3: the colour is the line's (ui.level)
        if d.get("ours"):
            if d.get("label"):
                bits.append(map_shown(d["label"]))
            if d.get("manual"):
                bits.append(_("von Hand gestartet"))
        else:
            bits.append(_("von OBS selbst gestartet"))
        bits.append(fmt_duration(secs))
        if d.get("bytes"):
            bits.append(fmt_bytes(d["bytes"]))
        if d.get("marks"):
            bits.append(_("{n} Marken", n=d["marks"]) if d["marks"] != 1 else _("1 Marke"))
        state = " · ".join(bits)
    elif own:
        state = _("Bereit") + (" · " + _("die letzten {n} s für F8 laufen mit", n=d["buffer_s"])
                               if d.get("buffer") and d.get("buffer_s") else "")
    else:
        buf = d.get("buffer")
        if buf is None:
            b = _("Wiederholungspuffer in OBS nicht aktiviert")
        elif buf:
            b = _("Wiederholungspuffer läuft") + (f" ({d['buffer_s']} s)" if d.get("buffer_s") else "")
        else:
            b = _("Wiederholungspuffer aus")
        state = _("Bereit") + " · " + b
    vals = []
    if d.get("width") and d.get("height"):
        vals.append(f"{d['width']}×{d['height']}")
    if d.get("fps"):
        fps = f"{d['fps']:g} fps"
        if rec and d.get("active_fps") and abs(float(d["active_fps"]) - float(d["fps"])) >= 1.0:
            fps += " " + _("(gerade {n})", n=f"{float(d['active_fps']):.0f}")
        vals.append(fps)
    if d.get("encoder"):
        vals.append(d["encoder"])
    if d.get("disk_free"):
        vals.append(_("{size} frei", size=fmt_bytes(d["disk_free"])))
    if last_clip and last_clip[0]:
        age = max(0.0, now - float(last_clip[1] or now))
        vals.append(_("letzter Clip {file} (vor {age})", file=last_clip[0], age=fmt_duration(age)))
    if own:                                        # what follows is about OBS and what to set in it
        return state, " · ".join(vals), ""
    warn = []
    skipped, total = int(d.get("output_skipped") or 0), int(d.get("output_total") or 0)
    if rec and skipped and total and skipped / total >= 0.01:
        warn.append(_("OBS lässt Bilder aus ({n} von {total}, Kodierer überlastet) – in OBS Voreinstellung oder "
                      "Auflösung senken.", n=skipped, total=total))
    rs, rt = int(d.get("render_skipped") or 0), int(d.get("render_total") or 0)
    if rec and rs and rt and rs / rt >= 0.01:
        warn.append(_("OBS verpasst Bilder beim Rendern ({n} von {total}, Grafikkarte ausgelastet).", n=rs, total=rt))
    if clip_s and d.get("buffer_s") and int(clip_s) > int(d["buffer_s"]):
        warn.append(_("Der Sofort-Clip (F8) ist auf {clip} s eingestellt, OBS' Wiederholungspuffer hält nur {buf} s "
                      "– in OBS: Einstellungen → Ausgabe → Wiederholungspuffer → Maximale Wiederholungszeit.",
                      clip=int(clip_s), buf=int(d["buffer_s"])))
    return state, " · ".join(vals), " ".join(warn)


def rec_card_level(d: dict | None, on: bool, rec_on: bool = True, own: bool = False) -> str:
    """1.24.3 (phase 2, pure): the colour of the card's first line (ui.level) – the words say the same: off = "aus",
    err = OBS not reachable, ok = recording, warn = ready, but F8 has no buffer; "" = plain (waiting, ready).
    1.24.5 (review): recordings switched off on purpose (``rec_on`` False, a folder still set – the card still asks
    OBS): OBS away is no error then; 1.24.6 (second review): but recording by hand (F9) still needs it – amber."""
    if d is None:
        return "" if on else "off"
    if own and not d.get("connected") and not d.get("error"):
        return ""                                  # FSC-0099: DBD does not run – nothing is wrong
    if not d.get("connected"):
        return "err" if rec_on else "warn"
    if d.get("recording"):
        return "warn" if d.get("paused") else "ok"
    if own:
        return ""
    return "warn" if d.get("buffer", False) is None else ""


def OFFER() -> str:            # noqa: N802 – a text, translated when asked for
    return _("Mit OBS nimmt Fog Scout jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, "
             "der Editor schneidet ihn.")


def OFFER_OWN() -> str:        # noqa: N802
    return _("Fog Scout nimmt jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der "
             "Editor schneidet ihn.")


def editors_asked(app, done: bool):
    """``done``: the editors' states are secured and the program ends, closing one asks and saves nothing more. Until it really ends
    each asks and saves as ever: an update or a restart may still not come."""
    for w in app._editors():
        w._closing_asked = done


def show_in_explorer(path: str):
    """Windows Explorer with the file marked (nothing else runs the file; 1.33.3: launch.show_in_folder)."""
    launch.show_in_folder(path)


class RecordingsTab:
    # ============================================================ tab
    def _tab_recordings(self):
        outer, f = self._scroll_tab()
        page = f
        self._rec_dirty = True
        self._rec_rows = {}                       # iid -> Recording on display
        self._rec_rendered = 0.0
        self.rec_summary_var = ui.StringVar(value="")
        row = ui.Frame(f)
        row.pack(fill="x")
        self.clip_summary_var = ui.StringVar(value="")
        self.rec_top_var = ui.StringVar(value="")          # FSC-0111: the one of the open tab
        for var in (self.rec_summary_var, self.clip_summary_var):
            var.trace_add("write", lambda *_a: self._rec_top_line())
        self.rec_top_label = ui.Label(row, textvariable=self.rec_top_var, style="Dim.TLabel", wraplength=560)
        self.rec_top_label.pack(side="left")
        self.rec_page_menu = ui.bare(ui.Button(row, text=_("Mehr"), command=self._rec_page_menu), "more")
        self.rec_page_menu.pack(side="right")
        self.rec_folder_btn = ui.bare(ui.Button(row, text=_("Aufnahmeordner öffnen"), command=self._tab_open_folder), "folder")
        self.rec_folder_btn.pack(side="right")
        self.rec_page_menu._dbdms_tip = lambda: _("Mehr: Aufnahmen nachtragen …")
        self._rec_folder_told = ""               # … where the recordings are, the tooltip of the folder
        self.rec_folder_btn._dbdms_tip = self._rec_folder_tip
        self.rec_hint_var = ui.StringVar(value="")
        self.rec_hint_label = ui.Label(f, textvariable=self.rec_hint_var, style="Dim.TLabel", wraplength=560)
        self.rec_hint_label.pack(anchor="w")
        self._obs_state, self._obs_state_t, self._rec_poll_t = None, 0.0, 0.0
        self._rec_paused, self._rec_last_clip = False, None
        card = self.rec_card = ui.Frame(f)                       # FSC-0111: one line
        card._dbdms_bar = True
        card.pack(fill="x", pady=(8, 0))
        crow = ui.Frame(card)
        crow._dbdms_steady = True
        crow.pack(fill="x")
        self.rec_state_var = ui.StringVar(value=rec_card_text(None, own=obsrec.by_itself(self.recorder))[0])
        self.rec_state_label = ui.level(ui.Label(crow, textvariable=self.rec_state_var))
        self.rec_state_label._dbdms_short = True
        self.rec_state_label.pack(side="left")
        self.rec_live_var = ui.StringVar(value="")
        self._rec_values_text = ""
        live = ui.Label(crow, textvariable=self.rec_live_var, style="Dim.TLabel")
        live._dbdms_short = True
        live.pack(side="left")
        self.rec_warn_var = ui.StringVar(value="")
        self.rec_warn_label = ui.Label(card, textvariable=self.rec_warn_var, style="Note.TLabel", wraplength=560)
        self.rec_warn_label.pack(anchor="w")
        self._rec_quality_last = None
        self.rec_quality_var = ui.StringVar(value="")
        self.rec_quality_label = ui.level(ui.Label(card, textvariable=self.rec_quality_var, wraplength=560))
        self.rec_values_btn = ui.bare(ui.Button(crow, text=_("Qualität und OBS-Werte"), command=self._rec_values_menu), "sliders")
        self.rec_values_btn._dbdms_tip = lambda: _("Qualität und OBS-Werte")
        self.rec_values_btn.pack(side="right")
        self.rec_obs_btn = ui.glyph(ui.Button(crow, text=_("Verbindung prüfen …"), command=lambda: self._guide_open("obs")), "link")
        acts = crow
        self.rec_f8_btn = ui.glyph(ui.Button(acts, text=_("Clip speichern (F8)"), command=self.mark_clip), "scissors")
        self.rec_f8_btn._dbdms_like = (_("Clip speichern (F8)"),)
        self.rec_f8_btn.pack(side="right", padx=(6, 0))
        self.rec_mark_btn = ui.glyph(ui.Button(acts, text=_("Marke setzen"), command=self._rec_card_mark_only, state="disabled"), "flag")
        self.rec_mark_btn._dbdms_like = (_("Marke setzen"),)
        self.rec_mark_btn.pack(side="right", padx=(6, 0))
        self.rec_pause_btn = ui.glyph(ui.Button(acts, text=_("Pause"), command=self.record_pause_toggle, state="disabled"), "pause")
        self.rec_pause_btn._dbdms_like = _("Pause"), _("Fortsetzen")
        self.rec_pause_btn.pack(side="right", padx=(6, 0))
        self.rec_start_btn = ui.glyph(ui.Button(acts, text=_("Aufnahme starten"), command=self.record_toggle), "record")
        self.rec_start_btn._dbdms_like = _("Aufnahme starten"), _("Aufnahme stoppen")
        self.rec_start_btn.pack(side="right")
        # 1.11.14 (user picked "leere Zustände mit Handlung"): nothing recorded yet – the next step instead of an empty
        # table (the button while recording is off, the note while it is on)
        # design review 26.11.2026: the page with recording off was two grey buttons on an empty page – what recording
        # gives, then its one main action in the accent
        self.rec_offer_label = ui.Label(f, text=OFFER(), wraplength=560)
        self.rec_setup_btn = ui.primary(ui.Button(f, text=_("Aufnahmen einrichten …"), command=self._reveal_rec))
        self.rec_guide_btn = ui.Button(f, text=_("Mit OBS verbinden …"), command=lambda: self._guide_open("obs"))      # FSC-0100
        self.rec_guide_btn._dbdms_tip = lambda: _("Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.")
        self.rec_empty_var = ui.StringVar(value="")
        self.rec_empty_label = ui.Label(f, textvariable=self.rec_empty_var, wraplength=560)

        # 1.8.13 (user: clips list, "filtern nach Killer/Survivor"): the rounds and the clips on sub-tabs
        self.rec_nb = ui.Notebook(f)
        self.rec_nb.pack(fill="both", expand=True, pady=(8, 0))
        rp = ui.Frame(self.rec_nb, padding=6)
        self.rec_nb.add(rp, text=_("Runden"))
        self.rec_rounds_tab = rp
        cp = ui.Frame(self.rec_nb, padding=6)
        self.rec_nb.add(cp, text=_("Clips"))
        self.rec_clips_tab = cp
        f = rp
        fr = ui.Frame(f)
        fr.pack(fill="x", pady=(0, 6))
        self._rec_periods = [(k, _(label)) for k, label in STATS_PERIODS]
        self.rec_period_var = ui.StringVar(value=self._rec_periods[0][1])
        cb = ui.Combobox(fr, textvariable=self.rec_period_var, values=[lbl for _k, lbl in self._rec_periods],
                         state="readonly", width=16)
        cb._dbdms_name = _("Zeitraum")  # 1.55.7: its accessible name (no label)
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda e: self._rec_render(force=True))
        self._rec_maps = [(None, _("Alle Maps"))]
        self.rec_map_var = ui.StringVar(value=self._rec_maps[0][1])
        self.rec_map_cb = ui.Combobox(fr, textvariable=self.rec_map_var, state="readonly", width=20,
                                      values=[lbl for _m, lbl in self._rec_maps])
        self.rec_map_cb._dbdms_name = _("Map")
        self.rec_map_cb.pack(side="left", padx=(8, 0))
        self.rec_map_cb.bind("<<ComboboxSelected>>", lambda e: self._rec_render(force=True))
        self._rec_roles = [(k, _(label)) for k, label in REC_ROLES]
        self.rec_role_var = ui.StringVar(value=self._rec_roles[0][1])
        cb = ui.Combobox(fr, textvariable=self.rec_role_var, values=[lbl for _k, lbl in self._rec_roles],
                         state="readonly", width=13)
        cb._dbdms_name = _("Rolle")
        cb.pack(side="left", padx=(8, 0))
        cb.bind("<<ComboboxSelected>>", lambda e: self._rec_render(force=True))
        # 1.57.91 (user: "Sortierfilter etc … damit man nicht limitiert ist"): one killer, as on the clips
        self._rec_killers = [(None, _("Alle Killer"))]
        self.rec_killer_var = ui.StringVar(value=self._rec_killers[0][1])
        self.rec_killer_cb = ui.Combobox(fr, textvariable=self.rec_killer_var, state="readonly", width=16,
                                         values=[lbl for _k, lbl in self._rec_killers])
        self.rec_killer_cb._dbdms_name = _("Killer")
        self.rec_killer_cb.pack(side="left", padx=(8, 0))
        self.rec_killer_cb.bind("<<ComboboxSelected>>", lambda e: self._rec_render(force=True))
        self.rec_more_btn = ui.glyph(ui.Button(fr, text=_("Mehr"), command=self._rec_more_menu), "filter")
        self.rec_more_btn.pack(side="left", padx=(8, 0))
        self._rec_onlys = [(k, _(label)) for k, label in REC_ONLY]
        self.rec_more_btn._dbdms_tip = lambda: "\n".join([_("Farming ausblenden")] + [lbl for _k, lbl in self._rec_onlys[1:]])
        self.rec_only_var = ui.StringVar(value=self._rec_onlys[0][1])
        # 1.57.96: all filters of this row back to "all" at once (the statistics have had it since 1.11.14)
        self.rec_reset_btn = ui.Button(fr, text=_("Alle zeigen"), command=lambda: self._rec_filters_reset("rec"))
        # 1.57.84 (draft B "Kacheln"): the rounds as tiles with a picture too, or the table as before
        fr = ui.Frame(f)
        fr._dbdms_corner = True
        fr.pack(side="top")
        self._clip_views = [(k, _(label)) for k, label in CLIP_VIEWS]
        self._no_player = {"rec": False, "clip": False}        # the marked one cannot be played here: its buttons above the tiles
        self.rec_view_var = ui.StringVar(value=dict(self._clip_views).get(self.settings.get("rounds_view", "tiles"),
                                                                           self._clip_views[0][1]))
        for sign, label in (("list", _("Liste")), ("tiles", _("Kacheln"))):
            b = ui.bare(ui.Button(fr, text=label, command=lambda lbl=label: (self.rec_view_var.set(lbl), self._rec_view_changed())), sign)
            b._dbdms_tip = lambda lbl=label: lbl
            ui.pressed(b, lambda lbl=label: self.rec_view_var.get() == lbl).pack(side="right")
        self._rec_sorts = [(k, _(label)) for k, label in REC_SORTS]          # 1.57.91: the order, tiles and table
        self.rec_sort_var = ui.StringVar(value=dict(self._rec_sorts).get(self.settings.get("rec_sort", "new"),
                                                                           self._rec_sorts[0][1]))
        cb = ui.Combobox(fr, textvariable=self.rec_sort_var, values=[lbl for _k, lbl in self._rec_sorts],
                         state="readonly", width=15)
        cb._dbdms_name = _("Sortierung")
        cb.pack(side="right", padx=(0, 8))
        cb.bind("<<ComboboxSelected>>", lambda e: self._sort_changed("rec_sort", self.rec_sort_var))

        row = ui.Frame(f)
        row._dbdms_wrap = True                   # 1.57.200: the group in it kept it from wrapping in a small window
        row.pack(fill="x", pady=(0, 6))          # above the table, like the server tab: seen without scrolling
        # 1.11.14 (user picked "nur bei Auswahl"): the buttons for a marked recording only show once one is marked. FSC-0111: beside
        # the table only – the player of the tiles has them itself; several marked: the montage, in both views
        self.rec_sel_hint = ui.Label(row, text=_("Aufnahme markieren: abspielen, Clip schneiden, behalten, löschen "
                                                 "– oder Rechtsklick."), style="Dim.TLabel")
        self.rec_many_var = ui.StringVar(value="")
        self.rec_many_label = ui.Label(row, textvariable=self.rec_many_var)
        self.rec_many_label.pack(side="left")
        sel = self.rec_sel_row = ui.Frame(row)
        self.rec_play_btn = ui.Button(sel, text=_("Abspielen"), command=self._rec_play, state="disabled")
        self.rec_show_btn = ui.Button(sel, text=_("Im Explorer zeigen"), command=self._rec_explorer, state="disabled")
        self.rec_keep_btn = ui.Button(sel, text=_("Behalten"), command=self._rec_keep, state="disabled")
        self.rec_delete_btn = ui.danger(ui.Button(sel, text=_("Aufnahme löschen"), command=self._rec_delete,
                                                  state="disabled"))
        self.rec_delete_btn._dbdms_tip = lambda: self._delete_tip("Aufnahme löschen", self._recs_selected())
        self.rec_clip_btn = ui.Button(sel, text=_("Clip bearbeiten …"), command=self._rec_clip, state="disabled")   # 1.5.1
        self.rec_yt_btn = ui.Button(sel, text=_("Auf YouTube hochladen"), command=self._rec_youtube, state="disabled")  # 1.10
        for b in (self.rec_play_btn, self.rec_show_btn, self.rec_keep_btn, self.rec_delete_btn, self.rec_clip_btn, self.rec_yt_btn):
            b.pack(side="left", padx=(6, 0))
        # 1.57.131 (analysis: was a right click only) – shown while the marked recording has F8 marks
        self.rec_marks_btn = ui.Button(sel, text=_("Marken als einzelne Clips speichern"),
                                       command=self._rec_marks_clips)
        # 1.23 (audit, prompt.md): several rows marked – the montage was only in the right-click menu
        self.rec_montage_btn = ui.Button(row, text=_("Als Montage öffnen …"), command=self._recs_montage)
        self._clip_windows = []
        # videos in the folder without an index entry (OBS's own names, a crash mid-join) were never listed, never
        # pruned: on a click they are offered, and taken in only after a confirmation

        row = ui.Frame(f)
        row._dbdms_player = True
        self.rec_tiles_host = ui.Host(row)       # 1.57.84: the tiles (qt_gallery.ClipGallery), put in by _rec_tiles_sync
        self.rec_top_host = ui.Host(row)         # 1.57.94: a clicked round plays here, above the tiles (as the clips)
        self._rec_tiles, self._rec_tile_iid = [], {}
        tf = self.rec_table_frame = ui.Frame(f)
        tf.pack(fill="both", expand=True)
        # 1.12.2 (user: "ich find das nicht schön"): marks, keep and YouTube in one narrow column (symbols, explained
        # below the table); the file name – date, map and role once more – hidden until the heading's menu shows it
        cols = (("when", _("Wann"), 100, "w"), ("map", _("Map"), 130, "w"), ("role", _("Rolle/Killer"), 110, "w"),
                ("res", _("Ergebnis"), 65, "w"), ("dur", _("Dauer"), 55, "e"), ("size", _("Grösse"), 65, "e"),
                ("status", _("Status"), 70, "w"), ("file", _("Datei"), 110, "w"))
        self.rec_table = ui.Treeview(tf, columns=[c[0] for c in cols], show="headings", height=12,
                                     selectmode="extended")              # 1.22: several rows → „Als Montage öffnen“
        for key, title, width, anchor in cols:
            self.rec_table.heading(key, text=title, anchor=anchor)
            self.rec_table.column(key, width=width, anchor=anchor, stretch=key == "map")
        self.rec_table._dbdms_hide = ("file",)
        self.rec_table._dbdms_signs = ("status",)                   # 1.25: drawn signs
        self.rec_table.pack(side="left", fill="both", expand=True)
        self.rec_table.bind("<<TreeviewSelect>>", lambda e: self._rec_buttons())
        self.rec_table._dbdms_open = lambda iid: self._rec_play()          # 1.23: double-click / Enter
        # 1.8.8 (user: "click on it and a preview comes where I can play it and quickly edit, sound tracks on/off"):
        # the compact clip editor beside the table, shown once a recording is marked
        self.rec_host = ui.Host(tf)
        self._rec_preview_t = None
        self._rec_jump = None               # 1.57.176: (round start, second of the file) the preview opens at
        self._probe_seq = {}                # 1.12.3: newest preview probe per kind ("rec", "clip")
        self._table_menu(self.rec_table, self._rec_menu_items, self._rec_menu_act)       # 1.8.10: right click
        # "Marken als einzelne Clips speichern" runs in a thread: its progress and a way to stop it
        self._mark_job = None
        jrow = ui.Frame(f)
        jrow.pack(fill="x", pady=(4, 0))
        self.rec_job_var = ui.StringVar(value="")
        ui.Label(jrow, textvariable=self.rec_job_var, style="Dim.TLabel", wraplength=560).pack(side="left")
        self.rec_job_cancel_btn = ui.Button(jrow, text=_("Marken-Clips abbrechen"), command=self._rec_marks_cancel)
        foot = self.rec_table_foot = ui.Frame(f)               # under the table only (_rec_tiles_sync)
        self.rec_marks_var = ui.StringVar(value="")
        ui.Label(foot, textvariable=self.rec_marks_var, style="Dim.TLabel", wraplength=560).pack(anchor="w", pady=(6, 0))
        ui.Label(foot, text=_("★ behalten (nie aufgeräumt) · ⚑ Marken (F8 in der Runde) · ▶ auf YouTube · "
                            "Rechtsklick auf die Spaltenköpfe: Spalten ein-/ausblenden"),
                 style="Dim.TLabel", wraplength=560).pack(anchor="w")
        self._tab_clips(cp)
        sp = ui.Frame(self.rec_nb, padding=6)                  # 1.12: Steam's F12 screenshots and edited copies
        self.rec_nb.add(sp, text=_("Screenshots"))
        self.rec_shots_tab = sp
        self._tab_shots(sp)
        self.rec_scenes_tab = ui.Frame(self.rec_nb, padding=6)     # 1.57.177: last – tab_order counts by position
        self.rec_nb.add(self.rec_scenes_tab, text=_("Szenen"))
        self._tab_scenes(self.rec_scenes_tab)
        # review of 1.12.2: nothing recorded and no screenshot found hides the tabs – the screenshot folder can still
        # be chosen (Epic/Store, Steam saving elsewhere): the tab's source line and its "Anderen Ordner …"
        self.rec_empty_shots = ui.Frame(page)
        ui.Label(self.rec_empty_shots, textvariable=self.shot_src_var, style="Dim.TLabel",
                 wraplength=560).pack(anchor="w")
        row = ui.Frame(self.rec_empty_shots)
        row.pack(anchor="w", pady=(4, 0))
        ui.Button(row, text=_("Anderen Ordner …"), command=self._shot_pick_folder).pack(side="left")
        # an own folder that is gone (drive unplugged, renamed) leaves the page empty: back to Steam's from here too
        self.rec_empty_steam_btn = ui.Button(row, text=_("Steam-Ordner verwenden"), command=self._shot_steam_folder)
        # 1.55.7 (audit V-5): the card as it is now from the start – built showing "Warte auf OBS …" it flashed while
        # recordings were off, until the first tick of the shown page hid it
        self._rec_card_render()
        return outer

    def _tab_clips(self, f):
        """1.8.13: everything in Clips/ the program made – editor clips, F8 instant clips, stills – with the round
        each came from (role, killer, map), filters and play / Explorer / delete."""
        self._clip_rows = {}
        self._clip_files = {}                # 1.57.111: path of a tile -> its file name (no look at the drive)
        fr = ui.Frame(f)
        fr.pack(fill="x", pady=(0, 6))
        self.clip_period_var = ui.StringVar(value=self._rec_periods[0][1])
        self._clip_maps = [(None, _("Alle Maps"))]                           # 1.57.91: one map, as on the rounds
        self.clip_map_var = ui.StringVar(value=self._clip_maps[0][1])
        self.clip_role_var = ui.StringVar(value=self._rec_roles[0][1])
        self._clip_killers = [(None, _("Alle Killer"))]
        self.clip_killer_var = ui.StringVar(value=self._clip_killers[0][1])

        def choice(var, values, name, width):
            cb = ui.Combobox(fr, textvariable=var, values=[lbl for _k, lbl in values], state="readonly", width=width)
            cb._dbdms_name = name                # 1.55.7: its accessible name (no label)
            cb.pack(side="left", padx=(0 if var is self.clip_period_var else 8, 0))
            cb.bind("<<ComboboxSelected>>", lambda e: self._clips_render())
            return cb
        choice(self.clip_period_var, self._rec_periods, _("Zeitraum"), 16)
        self.clip_map_cb = choice(self.clip_map_var, self._clip_maps, _("Map"), 20)
        choice(self.clip_role_var, self._rec_roles, _("Rolle"), 13)
        self.clip_killer_cb = choice(self.clip_killer_var, self._clip_killers, _("Killer"), 16)
        self._clip_kinds = [(k, _(label)) for k, label in CLIP_KINDS]
        self.clip_kind_var = ui.StringVar(value=self._clip_kinds[0][1])
        self.clip_hide_shared_var = ui.BooleanVar(value=bool(self.settings.get("clips_hide_shared", False)))     # FSC-0080
        self.clip_more_btn = ui.glyph(ui.Button(fr, text=_("Mehr"), command=self._clip_more_menu), "filter")
        self.clip_more_btn.pack(side="left", padx=(8, 0))
        self.clip_more_btn._dbdms_tip = lambda: "\n".join([_("Farming ausblenden"), _("Geteilte ausblenden")]
                                                          + [lbl for _k, lbl in self._clip_kinds[1:]])
        self.clip_reset_btn = ui.Button(fr, text=_("Alle zeigen"), command=lambda: self._rec_filters_reset("clip"))
        # 1.57.83 (user picked draft B "Kacheln"): the clips as tiles with a picture, or the table as before
        fr = ui.Frame(f)
        fr._dbdms_corner = True
        fr.pack(side="top")
        view = self.settings.get("clips_view", "tiles")
        self.clip_view_var = ui.StringVar(value=dict(self._clip_views).get(view, self._clip_views[0][1]))
        for sign, label in (("list", _("Liste")), ("tiles", _("Kacheln"))):
            b = ui.bare(ui.Button(fr, text=label, command=lambda lbl=label: (self.clip_view_var.set(lbl), self._clip_view_changed())), sign)
            b._dbdms_tip = lambda lbl=label: lbl
            ui.pressed(b, lambda lbl=label: self.clip_view_var.get() == lbl).pack(side="right")
        self.clip_sort_var = ui.StringVar(value=dict(self._rec_sorts).get(self.settings.get("clips_sort", "new"),
                                                                            self._rec_sorts[0][1]))
        cb = ui.Combobox(fr, textvariable=self.clip_sort_var, values=[lbl for _k, lbl in self._rec_sorts],
                         state="readonly", width=15)
        cb._dbdms_name = _("Sortierung")
        cb.pack(side="right", padx=(0, 8))
        cb.bind("<<ComboboxSelected>>", lambda e: self._sort_changed("clips_sort", self.clip_sort_var))

        row = ui.Frame(f)
        row._dbdms_wrap = True
        row.pack(fill="x", pady=(0, 6))
        self.clip_sel_hint = ui.Label(row, text=_("Clip markieren: abspielen, im Editor öffnen, löschen – oder "
                                                  "Rechtsklick."), style="Dim.TLabel")          # 1.11.14
        self.clip_many_var = ui.StringVar(value="")
        ui.Label(row, textvariable=self.clip_many_var).pack(side="left")
        sel = self.clip_sel_row = ui.Frame(row)
        self.clip_play_btn = ui.Button(sel, text=_("Clip abspielen"), command=self._clip_play, state="disabled")
        self.clip_play_btn.pack(side="left")
        self.clip_edit_btn = ui.Button(sel, text=_("Clip im Editor öffnen …"), command=self._clip_edit,
                                       state="disabled")                   # 1.8.60
        self.clip_edit_btn.pack(side="left", padx=(6, 0))
        self.clip_show_btn = ui.Button(sel, text=_("Clip im Explorer zeigen"), command=self._clip_explorer,
                                       state="disabled")
        self.clip_show_btn.pack(side="left", padx=(6, 0))
        self.clip_delete_btn = ui.danger(ui.Button(sel, text=_("Clip löschen"), command=self._clip_delete,
                                                   state="disabled"))
        self.clip_delete_btn._dbdms_tip = lambda: self._delete_tip("Clip löschen", self._clips_selected())
        self.clip_delete_btn.pack(side="left", padx=(6, 0))
        self.clip_yt_btn = ui.Button(sel, text=_("Auf YouTube hochladen"), command=self._clip_youtube, state="disabled")
        self.clip_yt_btn.pack(side="left", padx=(6, 0))                                                      # 1.10
        self.clip_round_btn = ui.Button(sel, text=_("Zur Runde springen"), command=self._clip_round_show,
                                        state="disabled")                  # 1.57.131: was a right click only
        self.clip_round_btn.pack(side="left", padx=(6, 0))
        self.clip_montage_btn = ui.Button(row, text=_("Als Montage öffnen …"), command=self._clips_montage)  # 1.23

        # 1.57.93 (user: "bei den Clips wenn ich auf eins klicke soll es direkt abspielen im fenster", then picked
        # draft B "Gross oben"): a clicked tile plays in ``clip_top_host`` – above the tiles, as wide as the page;
        # the table keeps its preview beside it (``clip_host``)
        # FSC-0111: beside them where the window has room for both, as on the rounds
        row = ui.Frame(f)
        row._dbdms_player = True
        self.clip_tiles_host = ui.Host(row)      # 1.57.83: the tiles (qt_gallery.ClipGallery), put in by _clip_tiles_sync
        self.clip_top_host = ui.Host(row)
        self._clip_tiles = []
        tf = self.clip_table_frame = ui.Frame(f)   # 1.57.96: the tiles stand alone again – in one row with the table
        tf.pack(fill="both", expand=True)          # and its preview they got only part of the width
        cols = (("when", _("Wann"), 100, "w"), ("map", _("Map"), 130, "w"), ("role", _("Rolle/Killer"), 110, "w"),
                ("kind", _("Art"), 85, "w"), ("dur", _("Länge"), 55, "e"), ("size", _("Grösse"), 65, "e"),
                ("status", _("Status"), 60, "w"), ("file", _("Datei"), 140, "w"))
        self.clip_table = ui.Treeview(tf, columns=[c[0] for c in cols], show="headings", height=12,
                                      selectmode="extended")             # 1.22: several rows → „Als Montage öffnen“
        for key, title, width, anchor in cols:
            self.clip_table.heading(key, text=title, anchor=anchor)
            self.clip_table.column(key, width=width, anchor=anchor, stretch=key == "map")
        self.clip_table._dbdms_signs = ("status",)                  # 1.25: drawn signs
        self.clip_table._dbdms_hide = ("file",)                                                   # 1.12.2
        self.clip_table.pack(side="left", fill="both", expand=True)
        self.clip_table.bind("<<TreeviewSelect>>", lambda e: self._clip_buttons())
        self.clip_table._dbdms_open = lambda iid: self._clip_play()        # 1.23: double-click / Enter
        self.clip_host = ui.Host(tf)             # 1.11.4 (user: "Clips soll ebenfalls eine Vorschau erhalten")
        self._clip_preview_key = None
        self._table_menu(self.clip_table, self._clip_menu_items, self._clip_menu_act)
        foot = self.clip_table_foot = ui.Frame(f)              # under the table only (_clip_tiles_sync)
        ui.Label(foot, text=_("Clips aus dem Editor, Sofort-Clips (F8) und Standbilder, mit ihrer Runde · ▶ auf "
                            "YouTube · gelöscht werden nur Dateien, die das Programm selbst angelegt hat"),
                 style="Dim.TLabel", wraplength=560).pack(anchor="w", pady=(6, 0))

    def _tab_shots(self, f):
        """1.12 (user: "Screenshots die ich mit F12 mache" → "lass es ruhig auf F12"): Steam's DBD screenshots (read
        only, steamshots) and the copies edited here, newest first; "Bild bearbeiten …" opens qt_image. 1.12.2
        (user on the list of file names: "ich find das nicht schön"): a gallery of tiles (qt_gallery) instead of the
        table, one line on top instead of Steam's long path (with the account number in it)."""
        self._shot_items = []                    # [steamshots.Shot] on display
        self._shot_sel = None                    # path of the picked picture
        self._shot_count = 0
        fr = ui.Frame(f)
        fr._dbdms_wrap = True                    # FSC-0111: a button more was cut off in a small window
        fr.pack(fill="x", pady=(0, 6))
        self._shot_kinds = [(k, _(label)) for k, label in SHOT_KINDS]
        self.shot_kind_var = ui.StringVar(value=self._shot_kinds[0][1])
        cb = ui.Combobox(fr, textvariable=self.shot_kind_var, values=[lbl for _k, lbl in self._shot_kinds],
                         state="readonly", width=18)
        cb._dbdms_name = _("Art")  # 1.55.7: its accessible name (no label)
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda e: self._shots_render())
        self.shot_src_var = ui.StringVar(value="")
        ui.Label(fr, textvariable=self.shot_src_var, style="Dim.TLabel", wraplength=620).pack(side="left",
                                                                                             padx=(10, 0))
        ends = ui.Frame(fr)                      # both stay at the right end while there is room
        ends.pack(side="right")
        self.shot_dir_btn = ui.Button(ends, text=_("Anderen Ordner …"), command=self._shot_pick_folder)
        self.shot_dir_btn.pack(side="right")
        self.shot_steam_btn = ui.Button(ends, text=_("Steam-Ordner verwenden"), command=self._shot_steam_folder)
        row = ui.Frame(f)
        row._dbdms_wrap = True
        row.pack(fill="x", pady=(0, 6))
        self.shot_sel_hint = ui.Label(row, text=_("Bild anklicken: bearbeiten (zuschneiden, zeichnen, zensieren), im "
                                                  "Explorer zeigen – Doppelklick öffnet den Editor."),
                                      style="Dim.TLabel")
        self.shot_sel_hint.pack(side="left")
        sel = self.shot_sel_row = ui.Frame(row)
        self.shot_edit_btn = ui.Button(sel, text=_("Bild bearbeiten …"), command=self._shot_edit)
        self.shot_edit_btn.pack(side="left")
        self.shot_show_btn = ui.Button(sel, text=_("Bild im Explorer zeigen"), command=self._shot_explorer)
        self.shot_show_btn.pack(side="left", padx=(6, 0))
        self.shot_folder_btn = ui.Button(row, text=_("Bearbeitete Bilder öffnen"), command=self._shot_open_folder)
        self.shot_folder_btn.pack(side="right")
        self.shot_host = ui.Host(f)              # the gallery (qt_gallery.ShotGallery), put in by _shot_gallery_sync
        self.shot_host.pack(fill="both", expand=True)
        ui.Label(f, text=_("F12 im Spiel ist Steams Screenshot-Taste; das Programm liest Steams Ordner nur. "
                            "Bearbeitete Bilder sind Kopien im Ordner „Screenshots“ neben den Aufnahmen."),
                 style="Dim.TLabel", wraplength=620).pack(anchor="w", pady=(6, 0))

    # ============================================================ 1.12: screenshots
    def _shot_edit_dir(self) -> str:
        folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") \
            else None
        return steamshots.edit_folder(folder)

    def _shots_list(self) -> list:
        own = str(self.settings.get("shots_folder") or "")
        steam = steamshots.steam_path()
        shots = []
        for folder, source in steamshots.folders(own or None, steam):
            shots += steamshots.list_shots([folder], source)
        # review of 1.12.2: "Bilder/Fog Scout" too – it takes the copies edited while the recordings folder was not
        # there (drive unplugged); they stayed out of the list once it was back
        edit_dirs = list(dict.fromkeys([self._shot_edit_dir(), steamshots.edit_folder(None)]))
        shots += steamshots.list_shots(edit_dirs, "edited")
        # one tile per file: an own folder that is the edit folder listed every picture twice (edited wins)
        shots = list({os.path.normcase(os.path.abspath(s.path)): s for s in shots}.values())
        shots.sort(key=lambda s: s.t, reverse=True)
        return shots[:steamshots.LIST_LIMIT]

    def _shots_look(self, needed=False):
        """FSC-0138: the pictures' folders are read only with their tab open – one the user chose may be on a drive that sleeps, and the
        window waited for it with every look at the page. ``needed``: without a recording they say whether the page is empty."""
        if needed or self.rec_nb.select() == str(self.rec_shots_tab):
            self._shots_render()

    def _shots_render(self):
        own = str(self.settings.get("shots_folder") or "")
        steam = steamshots.steam_path()
        dirs = steamshots.folders(own or None, steam)
        kind = next((k for k, lbl in self._shot_kinds if lbl == self.shot_kind_var.get()), "all")
        shots = self._shots_list()
        self._shot_count = len(shots)
        n = _("1 Bild") if len(shots) == 1 else _("{n} Bilder", n=len(shots))
        if own:
            self.shot_src_var.set(" · ".join([n, _("Eigener Ordner")]) if dirs else
                                  _("Eigener Ordner nicht gefunden: {path}", path=own))
        elif dirs:
            self.shot_src_var.set(" · ".join([n, _("Steam (F12)")]))
        else:
            self.shot_src_var.set(_("Kein Screenshot-Ordner von Steam für DBD gefunden – noch kein F12-Screenshot, "
                                    "oder Steam speichert woanders („Anderen Ordner …“)."))
        if own and not self.shot_steam_btn.winfo_manager():
            self.shot_steam_btn.pack(side="right", padx=(0, 6))
            self.rec_empty_steam_btn.pack(side="left", padx=(6, 0))
        elif not own and self.shot_steam_btn.winfo_manager():
            self.shot_steam_btn.pack_forget()
            self.rec_empty_steam_btn.pack_forget()
        if kind == "edited":
            shots = [s for s in shots if s.source == "edited"]
        elif kind == "taken":
            shots = [s for s in shots if s.source != "edited"]
        self._shot_items = shots
        if self._shot_sel not in {s.path for s in shots}:
            self._shot_sel = None
        self._shot_gallery_sync()
        self._shot_buttons()

    def _shot_tiles(self) -> list:
        """(path, day · time, size [· own folder], badge) per picture – what a gallery tile shows."""
        out = []
        for s in self._shot_items:
            sub = fmt_bytes(s.size) + (" · " + _("Eigener Ordner") if s.source == "own" else "")
            out.append((s.path, time.strftime("%d.%m.%y · %H:%M", time.localtime(s.t)), sub,
                        _("Bearbeitet") if s.source == "edited" else ""))
        return out

    def _shot_gallery_sync(self):
        """The gallery in the tab's host shows ``_shot_items`` (made once; nothing without the Qt window)."""
        if self.qt is None:
            return
        host = self.qt.host(str(self.shot_host))
        if host is None:
            return
        from .qt_gallery import ShotGallery
        gallery = host.content if isinstance(host.content, ShotGallery) else None
        if gallery is None:
            gallery = ShotGallery(os.path.join(self.data_dir, SHOT_THUMBS),
                                  dark=bool(self.settings.get("dark_mode", True)), on_pick=self._shot_pick,
                                  on_open=self._shot_edit,
                                  on_menu=lambda pos: self._context_menu(self._shot_menu_items(), pos,
                                                                         self._shot_menu_act))
            host.set_content(gallery)
        gallery.dark = bool(self.settings.get("dark_mode", True))
        gallery.set_items(self._shot_tiles(), self._shot_sel)

    def _shot_pick(self, path):
        self._shot_sel = path
        self._shot_buttons()
        self._qt_refresh()

    def _shot_selected(self):
        return next((s for s in self._shot_items if s.path == self._shot_sel), None)

    def _shot_buttons(self):
        self._sel_buttons(self.shot_sel_row, self.shot_sel_hint, self._shot_selected() is not None)

    def _shot_menu_items(self):
        return [("edit", _("Bild bearbeiten …"), True), ("show", _("Bild im Explorer zeigen"), True)] \
            if self._shot_selected() is not None else []

    def _shot_menu_act(self, ident):
        {"edit": self._shot_edit, "show": self._shot_explorer}.get(ident, lambda: None)()

    def _shot_edit(self, path=None):
        s = self._shot_selected()
        path = path or (s.path if s is not None else None)
        if not path or not os.path.exists(path):
            return
        from .qt_image import ImageWindow
        win = ImageWindow(path, self._shot_edit_dir(), on_saved=self._shot_saved, log=self._log,
                          dark=bool(self.settings.get("dark_mode", True)),
                          qss=getattr(self.qt, "_qss", "") if self.qt is not None else "")
        win.on_setting = self.settings.set
        win.colour_row.set_free(self.settings.get("clip_draw_colour"))
        win.claude_key = self._claude_image_key                                # 1.35: „Mit Claude bearbeiten“
        win._claude_refresh()
        self._clip_windows_prune()
        self._clip_windows.append(win)
        win.show()
        win.raise_()
        win.activateWindow()

    def _clip_windows_prune(self):
        """The editor windows still open; a closed one is let go (review of 1.12.2: it stayed in the list until the
        next editor opened). A window whose Qt object is gone already counts as closed."""
        alive = []
        for w in self._clip_windows:
            try:
                if w.isVisible():
                    alive.append(w)
            except RuntimeError:                               # deleted on close
                pass
        self._clip_windows = alive

    def _shot_saved(self, out):
        self._shots_render()

    def _shot_explorer(self):
        s = self._shot_selected()
        if s is not None:
            show_in_explorer(s.path)

    def _shot_open_folder(self):
        folder = self._shot_edit_dir()
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError as e:
            self._log(Told(_("Ordner nicht anlegbar: {error}", error=e), e), "Fehler")
            return
        self._open(folder)

    def _shot_pick_folder(self):
        self._qt_file("dir", _("Ordner mit deinen Screenshots"), str(self.settings.get("shots_folder") or ""),
                      self._shot_folder_chosen)

    def _shot_folder_chosen(self, path):
        if path and os.path.isdir(path):
            self.settings.set("shots_folder", os.path.normpath(path))
            self._save_soon()
            self.rec_nb.select(self.rec_shots_tab)              # also when chosen on the empty page
            self._rec_render()                                  # the tabs come once there are pictures

    def _shot_steam_folder(self):
        self.settings.set("shots_folder", "")
        self._save_soon()
        self._rec_render()

    # ============================================================ data
    def _rec_filters(self):
        period = next((k for k, lbl in self._rec_periods if lbl == self.rec_period_var.get()), "all")
        map_label = next((m for m, lbl in self._rec_maps if lbl == self.rec_map_var.get()), None)
        role = next((k for k, lbl in self._rec_roles if lbl == self.rec_role_var.get()), "all")
        only = next((k for k, lbl in self._rec_onlys if lbl == self.rec_only_var.get()), "all")
        return period, map_label, None if role == "all" else role, None if only == "all" else only

    def _rec_on_display(self) -> bool:
        """The recordings page is open in a window that can be seen."""
        q = getattr(self, "qt", None)
        return self.nb.select() == str(self.tab_recordings) and not getattr(self, "_qt_overview", False) and             (q is None or (q.isVisible() and not q.isMinimized()))

    def _rec_stale(self):
        """1.57.111: "Farming ausblenden" was switched (its box is on this page, too): on display it follows at once,
        else when it is opened – rendering it looked at every file for a page nobody saw."""
        self._rec_dirty = True
        if self._rec_on_display():
            self._rec_render(force=True)

    def _rec_tab_tick(self):
        """From App._rec_tick (4×/s): a change from the recorder or the refresh interval re-reads the index –
        only while the tab is on display. 1.22.4 (audit, prompt.md): and only while the window can be seen – the
        tab stays selected when the window goes to the tray, and the index, a stat per file, the clips and the
        screenshots were read every REC_REFRESH_S and OBS asked every STATUS_POLL_S for nobody."""
        self._clip_windows_prune()
        self._rec_protect()
        if not self._rec_on_display():
            return
        if self._rec_dirty or time.time() - self._rec_rendered > REC_REFRESH_S:
            self._rec_render()
        self._rec_card_tick()

    def _rec_protect(self, *opening) -> bool:
        """1.55.1 (audit E-1): pruning (room, farming days) deleted recordings queued for YouTube or open in an editor.
        The recorder learns those files whenever they change: the upload queue's names and the editors' paths
        (a montage: each of its sources). FSC-0032: None until the queue could be read – nothing is cleaned up then.
        FSC-0086: and what is open on the page, paused or not; ``opening`` = the files a window is about to open,
        ``_rec_opening`` = {kind: the file a preview is being read of} (_probe_then). FSC-0087: each upload with its folder; True =
        too late, one of ``opening`` is being deleted already."""
        yt = getattr(self, "youtube", None)
        if yt is not None and not yt.ready:
            return False                                 # said before the recorder started (App)
        names = {(j.folder, j.rel) for j in getattr(yt, "jobs", ())}
        # not its event yet, and what is being queued just now (_yt_coming): not known for certain where, so it counts in any folder
        told = {rel for _p, rel in names}
        # FSC-0132: of another folder than the normal one that is known (_yt_key)
        names |= {x if isinstance(x, tuple) else ("", x) for x in getattr(self, "_yt_queued", ()) or ()
                  if isinstance(x, tuple) or x.replace(os.sep, "/") not in told}
        names |= {x if isinstance(x, tuple) else ("", x) for x in getattr(self, "_yt_coming", ())}
        opened = {(id(w), p) for w in self._clip_windows                              # wanted: what a montage is still reading
                  for p in [getattr(w, "path", None), *(getattr(w, "sources", None) or ()), *(getattr(w, "wanted", None) or ())]
                  if isinstance(p, str) and p}
        names |= {p for _w, p in opened}
        editor = sys.modules.get(__package__ + ".qt_clip")                # loaded with the first editor only
        if editor is not None:
            names |= editor.saving_sources()
        if getattr(self, "_mark_job", None) is not None:
            names.add(self._mark_path)
        shown = frozenset([w.path for w in RecordingsTab._previews(self)] + list(opening)
                          + list(getattr(self, "_rec_opening", {}).values()))
        # told anew also when a window opens a path that another one has: it may lead to another drive by now
        if opening or (names, shown, opened) != getattr(self, "_rec_protected", None):
            self._rec_protected = frozenset(names), shown, opened
            self.recorder.protect(frozenset(names), shown)
        return any(self.recorder.deleting(p) for p in opening)

    def _previews(self) -> list:
        """FSC-0086: the small editors and players open on the page, from being put there until another takes the place."""
        there = []
        for host, w in getattr(self, "_rec_previews", ()):
            try:
                w.isVisible()
            except RuntimeError:                               # gone with its page
                continue
            if host.content is w:
                there.append((host, w))
        self._rec_previews = there
        return [w for _host, w in there]

    # ---- 1.15: the recording card
    def _rec_card_tick(self):
        """Every tick while the page is shown: ask OBS every STATUS_POLL_S, draw the lines (the clock runs on)."""
        now = time.time()
        if now - self._rec_poll_t >= obsrec.STATUS_POLL_S:
            self._rec_poll_t = now
            if self.settings.get("rec_on", False) or self.settings.get("rec_folder"):
                self.recorder.poll()
            elif self._obs_state is not None or self.rec_state_var.get() != _("Aufnahmen sind aus."):
                self._obs_state = None
                self._rec_card_render()
        if self._obs_state is not None:
            self._rec_card_render()

    def _rec_card_poll_now(self):
        """Something changed (start, stop, pause): the next tick asks OBS at once."""
        self._rec_poll_t = 0.0

    def _rec_card_state(self, d):
        self._obs_state, self._obs_state_t = dict(d), time.time()
        v = recquality.verdict(d)
        if v.mbps is not None:
            self._rec_quality_last = v
        if d.get("ours"):
            self._rec_paused = bool(d.get("paused"))
        self._rec_card_render()

    def _rec_card_mark(self, n, pos):
        if self._obs_state is not None:
            self._obs_state["marks"] = int(n)
            self._rec_card_render()

    def _rec_card_clip_saved(self, name):
        self._rec_last_clip = (name, time.time())
        self._rec_card_render()

    def _rec_card_mark_only(self):
        """The card's "Marke setzen": only the mark, never the F8 clip."""
        if self.recorder.recording:
            self.recorder.mark()

    def _rec_card_render(self):
        d = self._obs_state
        own = obsrec.by_itself(self.recorder)
        on = bool(self.settings.get("rec_on", False) or self.settings.get("rec_folder"))
        if d is None and not on:
            state, live, warn = _("Aufnahmen sind aus."), _("Einschalten unter Einstellungen → Aufnahmen."), ""
        else:
            extra = max(0.0, time.time() - self._obs_state_t) if d is not None else 0.0
            state, live, warn = rec_card_text(d, extra, int(self.settings.get("rec_clip_s", 0) or 0),
                                              last_clip=self._rec_last_clip, own=own)
            self._rec_values_text = live
            if d and d.get("connected"):
                live = " · ".join(live.split(" · ")[:2])
        for var, text in ((self.rec_state_var, state), (self.rec_live_var, live), (self.rec_warn_var, warn)):
            if var.get() != text:
                var.set(text)
        rec_on = bool(self.settings.get("rec_on", False))
        ui.level(self.rec_state_label, rec_card_level(d, on, rec_on, own))
        self._rec_quality_render()
        # 1.24.3: recordings off and OBS never asked – the summary above says so; the card would say it again
        card = d is not None or on
        if card and not self.rec_card.winfo_manager():
            self.rec_card.pack(fill="x", pady=(8, 0), after=self.rec_hint_label)
        elif not card and self.rec_card.winfo_manager():
            self.rec_card.pack_forget()
        away = d is not None and not d.get("connected")     # 1.24.6: also with rec_on off – F9 still needs OBS
        if away and not own and not self.rec_obs_btn.winfo_manager():
            self.rec_obs_btn.pack(side="right", padx=(6, 0))
        elif (own or not away) and self.rec_obs_btn.winfo_manager():
            self.rec_obs_btn.pack_forget()
        ours = bool(self.recorder.recording)
        idle = away and not ours                        # 1.57.94: OBS away and nothing running – no dead buttons
        pause = ours and obsrec.able(self.recorder, obsrec.PAUSE)
        for b, want in ((self.rec_f8_btn, not idle), (self.rec_mark_btn, ours), (self.rec_pause_btn, pause), (self.rec_start_btn, not idle)):
            if want != bool(b.winfo_manager()):
                b.pack(side="right") if want else b.pack_forget()
        obs_rec = bool(d and d.get("connected") and d.get("recording"))
        start_text = _("Aufnahme stoppen") if ours else _("Aufnahme starten")
        if self.rec_start_btn.cget("text") != start_text:
            self.rec_start_btn.configure(text=start_text)
        start_state = "normal" if (ours or not obs_rec) and (d is None or d.get("connected") or ours) else "disabled"
        pause_text = _("Fortsetzen") if self._rec_paused else _("Pause")
        if self.rec_pause_btn.cget("text") != pause_text:
            self.rec_pause_btn.configure(text=pause_text)
        for b, st in ((self.rec_start_btn, start_state), (self.rec_pause_btn, "normal" if ours else "disabled"),
                      (self.rec_mark_btn, "normal" if ours else "disabled"),
                      (self.rec_f8_btn, "normal" if self.settings.get("rec_instant", True) and not away
                       and obsrec.able(self.recorder, obsrec.BUFFER) else "disabled")):                  # 1.24.7 (visual QA): a clip needs OBS, like F9
            if str(b.cget("state")) != st:
                b.configure(state=st)

    # ---- 1.29: recording quality (recquality)
    def _rec_quality_verdict(self):
        """The verdict for the card: the recording on air, else the last measured one (its words marked)."""
        if obsrec.by_itself(self.recorder):              # FSC-0099: its quality is fixed, there is nothing to set
            return recquality.Verdict()
        d = self._obs_state
        v = recquality.verdict(d or {})
        last = self._rec_quality_last
        if v.mbps is None and last is not None and d and d.get("connected") and not d.get("recording"):
            level = last.level if last.level == "err" or v.level != "warn" else "warn"
            v = recquality.Verdict(level=level, words=_("{words} (letzte Aufnahme)", words=last.words),
                                   hints=list(dict.fromkeys(v.hints + last.hints)), fixable=v.fixable,
                                   mbps=last.mbps)
        return v

    def _rec_quality_render(self):
        v = self._rec_quality_verdict()
        if self.rec_quality_var.get() != v.words:
            self.rec_quality_var.set(v.words)
        ui.level(self.rec_quality_label, v.level or None)
        bad = v.level == "err" and bool(v.words)            # FSC-0111: the rest is behind the sliders (_rec_values_menu)
        if bad != bool(self.rec_quality_label.winfo_manager()):
            self.rec_quality_label.pack(anchor="w") if bad else self.rec_quality_label.pack_forget()

    def _rec_quality_text(self, v, d) -> str:
        parts = [v.words]
        if v.words:                            # review F-07: an estimate from parameters, not a picture measurement
            parts[0] += "\n" + _("Einschätzung aus Bitrate, Auflösung, Bildrate und Codec – Bildinhalt, Bewegung, "
                                  "Encoder-Voreinstellung und Quelle beeinflussen das Ergebnis.")
        if v.hints:
            parts.append("\n".join("• " + h for h in v.hints))
        steps = recquality.steps(d.get("mode", ""), d.get("encoder_raw") or d.get("encoder") or "")
        parts.append(_("Empfohlen (in OBS einzustellen):") + "\n" + steps[0] + "\n"
                     + "\n".join("• " + x for x in steps[1:]))
        return "\n\n".join(p for p in parts if p)

    def rec_quality_open(self):
        """The card's "Qualität verbessern …": verdict, hints and OBS's steps; with something a request can set,
        the question "In OBS einstellen" – OK writes only that (Recorder.apply_quality), never during a recording."""
        d = dict(self._obs_state or {})
        v = self._rec_quality_verdict()
        p = recquality.plan(d)
        text = self._rec_quality_text(v, d)
        if not p:
            self._inform(_("Aufnahmequalität"), text + "\n\n" + _("Diese Werte lassen sich nur in OBS selbst "
                                                                  "einstellen – Fog Scout zeigt, wo."))
            return
        if d.get("recording"):
            self._inform(_("Aufnahmequalität"), text + "\n\n" + _("Einstellen geht erst nach der Aufnahme."))
            return
        lines = "\n".join("• " + x for x in recquality.plan_lines(p))
        if not self._ask(_("Aufnahmequalität"),
                         text + "\n\n" + _("Fog Scout stellt in OBS ein (die alten Werte werden gemerkt):") + "\n"
                         + lines, self.rec_quality_open, ok_text=_("In OBS einstellen")):
            return
        self.recorder.apply_quality(p)
        self._rec_card_poll_now()

    def rec_quality_restore(self):
        """"OBS-Werte zurücksetzen": the values from before the last "In OBS einstellen"."""
        before = self.settings.get("rec_obs_before") or {}
        if not before:
            return
        if not self._ask(_("OBS-Werte zurücksetzen"), _("Die OBS-Werte von vor „In OBS einstellen“ wiederherstellen?"),
                         self.rec_quality_restore, ok_text=_("Zurücksetzen")):
            return
        self.recorder.restore_quality(before)
        self._rec_card_poll_now()

    def _rec_quality_event(self, d):
        """Event obs_quality: ``before`` = the values before writing (kept for "Zurücksetzen"); ``done`` = written."""
        if "before" in d:                      # a second click keeps the first originals: "Zurücksetzen" = before Fog Scout
            old, new = self.settings.get("rec_obs_before") or {}, d["before"] or {}
            merged = {}
            video = dict(new.get("video") or {}, **(old.get("video") or {}))
            if video:
                merged["video"] = video
            prof = {tuple(p[:2]): list(p) for p in (new.get("profile") or [])}
            prof.update({tuple(p[:2]): list(p) for p in (old.get("profile") or [])})
            if prof:
                merged["profile"] = list(prof.values())
            if merged != old:                  # review F-04: on disk soon – a crash must not lose the way back
                self.settings.set("rec_obs_before", merged)
                self._save_soon()
        elif d.get("done"):
            # only a successful restore posts "done" with restore – a failed one (ObsError) keeps the snapshot
            if d.get("restore") and self.settings.get("rec_obs_before"):
                self.settings.set("rec_obs_before", {})
                self._save_soon()
            self._rec_quality_last = None
            self._rec_card_poll_now()
        self._rec_card_render()

    def _show_round_recording(self, t: float) -> bool:
        """1.17.1: the page Aufnahmen → Runden with the recording of the round at ``t`` marked (the compact editor
        follows the marking as for a click). False when there is none or the filters hide it."""
        self.rec_nb.select(self.rec_nb.tabs()[0])
        if self.nb.select() == str(self.tab_recordings):
            self._rec_render(force=True)
        else:                                      # 1.57.111: rendered once, by _tab_changed – the window's "page"
            self.nb.select(self.tab_recordings)    # event finds the page open already
        self.qt.show_page("recordings")
        iid = repr(t)
        if not self.rec_table.exists(iid):
            return False
        self.rec_table.selection_set(iid)
        self.rec_table.see(iid)
        self._rec_buttons()
        return True

    def _show_round_recording_at(self, t: float, second: float) -> bool:
        """1.57.176: the same, with the player at ``second`` of the file (Statistik › Rundenbericht) – playing, unless
        a round runs."""
        self._rec_jump = (t, float(second))
        ok = False
        try:
            ok = self._show_round_recording(t)
        finally:
            if not ok:
                self._rec_jump = None
        return ok

    def _rec_jump_take(self, r):
        """The second a jump asked for in recording ``r`` – once; None without one."""
        jump = self._rec_jump
        if jump is None or jump[0] != r.t:
            return None
        self._rec_jump = None
        return jump[1]

    def _rec_index(self, folder) -> tuple:
        """(recordings, {start time: recording}) of the index in ``folder`` – parsed again only when the file
        changed (its time and size; 1.51.1, measured with 500 recordings: the page spent 40 % of its 16 ms per
        render parsing the same index). Read only: the Recorder thread is the one writer and reads its own copy.
        FSC-0132: and those of the folders for farming rounds, also with the normal one away (None): recroots.path_of says where one is."""
        lists = []
        if folder:
            try:
                st = os.stat(os.path.join(folder, obsrec.INDEX))
                stamp = (folder, st.st_mtime_ns, st.st_size)
            except OSError:
                stamp = (folder, None, None)                 # no index (yet), or its old name: read every time
            read = self.__dict__.get("_rec_read")
            if read is None or read[0] != stamp or stamp[1] is None:
                try:
                    read = self._rec_read = stamp, obsrec.load_index(folder)
                except (OSError, ValueError):
                    read = self._rec_read = stamp, []
            lists.append(read[1])
        lists += [one.recs for one in self._rec_others()]
        cached = self.__dict__.get("_rec_by_t")
        if cached is None or len(cached[0]) != len(lists) or any(a is not b for a, b in zip(cached[0], lists)):
            recs = recroots.merged(lists)
            cached = self._rec_by_t = (lists, recs, {r.t: r for r in recs})
        return cached[1], cached[2]

    def _rec_others(self) -> list:
        """FSC-0132: the other folders with recordings (recroots.Seen), as they were seen last: this thread asks none of them."""
        if recroots.farming(self.settings).place or self.settings.get(recroots.WAS):
            return self.recorder.others.seen()
        return []

    def _clip_others(self) -> list:
        """FSC-0133: … the folders with clips."""
        if recroots.farming(self.settings, recroots.CLIP_KEYS).place or self.settings.get(recroots.CLIP_KEYS[3]):
            return self.recorder.others.clips()
        return []

    def _clips_there(self) -> list:
        """What is listed of their clips. Copies: what the page finds out about one is no news from its drive."""
        out = []
        for one in self._clip_others():
            for c in one.clips:
                out.append(dataclasses.replace(c))
                out[-1].root = c.root
        return out

    @staticmethod
    def _clips_known(recorder, path):
        """What the index says of ``path``, a file in the Clips/ of another folder, as it was seen last: [] = nothing, also while nobody looked
        there yet. None: it lies elsewhere. Asks no drive."""
        def here(folder):
            return bool(folder) and os.path.normcase(os.path.abspath(os.path.dirname(path))) == os.path.normcase(os.path.abspath(obsrec.clips_dir(folder)))
        others = getattr(recorder, "others", None)
        hits = [one for one in others.clips() if here(one.root.folder)] if others is not None else []
        if not hits and (others is None or not any(here(s.folder) for s, _role in recorder._clip_spots())):
            return None
        name = os.path.normcase(os.path.basename(path))
        return [c for one in hits for c in one.clips if os.path.normcase(c.file) == name and not (c.adopted or c.unread)]

    def _recording_for(self, t: float):
        """1.17.1: the path of the recording of the round that started at ``t`` – the index entry with the same start
        time (as the recordings page pairs them) whose file is there; None without one. The index is read again only
        when its file changed (_rec_index)."""
        folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") else None
        rec = self._rec_index(folder)[1].get(t)
        return recroots.path_of(rec, folder) if rec is not None and recroots.is_there(rec, folder) else None

    def _rec_render(self, force=False):
        self._rec_dirty, self._rec_rendered = False, time.time()
        # 1.57.107 (user diagnosis: "Ereignis ui page recordings 5212 ms", nothing said which part): the parts of
        # this render go to the window's slow list like "Verbindung: …" – the folder and the files are on a drive
        # that may sleep, the join with the official matches may be computed here
        clock = [time.perf_counter()]

        def part(name):
            now = time.perf_counter()
            self.root.note("Aufnahmen: " + name, (now - clock[0]) * 1000)
            clock[0] = now
        folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") else None
        part("Ordner")
        recs = self._rec_index(folder)[0]
        part("Index")
        sp = self.recorder.space
        if not self.settings.get("rec_on", False) and not recs:
            self.rec_summary_var.set(_("Aufnahmen sind aus."))         # 1.24.3: one wording (the card is hidden)
            self.rec_hint_var.set(_("Einschalten unter Einstellungen → Aufnahmen."))
        elif folder is None:
            self.rec_summary_var.set(_("Aufnahme-Laufwerk nicht angeschlossen.") if self.settings.get("rec_folder")
                                     else _("Noch kein Aufnahmeordner gewählt."))
            self.rec_hint_var.set(str(self.settings.get("rec_folder", "")))
        else:
            bits = [_("{n} Aufnahmen", n=len(recs)) if len(recs) != 1 else _("1 Aufnahme"),
                    fmt_bytes(recindex.used_bytes(recs))]
            if sp.total and sp.folder == folder:
                bits.append(_("{size} frei", size=fmt_bytes(sp.free)))
                # the free bytes alone did not say how many rounds still fit before old ones are pruned
                here = [r for r in recs if not recroots.place_of(r)]           # FSC-0132: only what is on this drive
                n = obsrec.rounds_left(sp.free, here, limit=int(self.settings.get("rec_limit_gb", 0) or 0) * 1024 ** 3,
                                       used=recindex.used_bytes(here))
                if n is not None:
                    bits.append(_("Platz für ca. {n} Runden", n=n) if n != 1 else _("Platz für ca. 1 Runde"))
                if sp.farming_free is not None:
                    bits.append(_("Farming: {size} frei", size=fmt_bytes(sp.farming_free)))
            self.rec_summary_var.set(" · ".join(bits))
            away = any(x.looked and x.root.role == recroots.FARMING and not x.root.folder for x in self._rec_others())
            self.rec_hint_var.set(_("Farming-Laufwerk nicht angeschlossen.") if away else "")   # FSC-0111: the path is the folder's tooltip
        self._rec_folder_told = folder or ""
        # the map list follows the index
        labels = sorted({r.label for r in recs if r.label})
        maps = [(None, _("Alle Maps"))] + [(lbl, map_shown(lbl)) for lbl in labels]
        if maps != self._rec_maps:
            self._rec_maps = maps
            self.rec_map_cb.configure(values=[lbl for _m, lbl in maps])
            if self.rec_map_var.get() not in [lbl for _m, lbl in maps]:
                self.rec_map_var.set(maps[0][1])
        part("Filter")
        j = self._joined()
        by_t = {r.t: r for r in j.rounds}
        part("Match-Daten")
        played = {id(r): self._who_played(r, by_t.get(r.t)) for r in recs}        # 1.57.206: looked up once per list
        killers = sorted({k for _role, k in played.values() if k})               # 1.57.91
        opts = [(None, _("Alle Killer"))] + [(k, killer_label(k)) for k in killers]
        if opts != self._rec_killers:
            self._rec_killers = opts
            self.rec_killer_cb.configure(values=[lbl for _k, lbl in opts])
            if self.rec_killer_var.get() not in [lbl for _k, lbl in opts]:
                self.rec_killer_var.set(opts[0][1])
        period, map_label, role, only = self._rec_filters()
        since = history.period_start(period, time.time()) if period != "all" else None
        shown = obsrec.select_recordings(recs, since=since, map_label=map_label, only=only,
                                         hide_farming=self._farming_hidden())
        if role:                                         # 1.57.208: the role shown (the round's before the index's)
            shown = [r for r in shown if played[id(r)][0] == role]
        killer = next((k for k, lbl in self._rec_killers if lbl == self.rec_killer_var.get()), None)
        if killer:
            shown = [r for r in shown if played[id(r)][1] == killer]
        shown = obsrec.sort_items(shown, self._sort_key(self.rec_sort_var), name=lambda r: map_shown(r.label) or "",
                                  length=lambda r: max(0.0, r.end - r.t))
        part("Filter")
        t = self.rec_table
        t._dbdms_empty = _("Keine Aufnahme passt zu den Filtern oben.") if recs and not shown else ""  # 1.24.3
        keep = t.selection()
        t.delete(*t.get_children())
        self._rec_rows = {}
        self._rec_tiles, self._rec_tile_iid = [], {}
        for r in shown:
            rnd = by_t.get(r.t)
            res = self._official_result(j.off.get(id(rnd))) if rnd is not None else "–"
            role_txt = self._rec_role(r, rnd)
            p = recroots.path_of(r, folder)
            exists = recroots.is_there(r, folder)
            size = fmt_bytes(r.size) if exists else _("fehlt")
            if (r.extra or {}).get("bad"):
                size += " ⚠"
            iid = t.free_iid(repr(r.t))                       # CR-012: two recordings may share a start
            self._rec_rows[iid] = r
            t.insert("", "end", iid=iid, values=(time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), map_shown(r.label) or "–",
                                                 role_txt, res, fmt_duration(r.end - r.t) if r.end > r.t else "–",
                                                 size, self._rec_status(r.keep, len(r.marks),
                                                                        self._yt_mark(r.file, r.yt, recroots.place_of(r))), r.file))
            if p and p not in self._rec_tile_iid:               # 1.57.84: the same round as a tile
                self._rec_tile_iid[p] = iid
                sub = " · ".join(x for x in (time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), role_txt,
                                             res if res != "–" else "") if x and x != "–")
                self._rec_tiles.append((p, map_shown(r.label) or "–", sub,
                                        "★" if r.keep else f"⚑ {len(r.marks)}" if r.marks else "", self._tile_note(r.file, at=recroots.place_of(r))))
        keep = [i for i in keep if t.exists(i)]                 # 1.57.90: every marked row, not only the first
        if keep:
            t.selection_set(keep)
        part("Tabelle")                                         # with one os.path.exists per recording
        self._rec_tiles_sync()
        self._rec_buttons()
        part("Kacheln")
        self._clips_render(folder, recs)
        part("Clips")
        self._shots_look(needed=not recs and not getattr(self, "_clip_count", 0))      # 1.12
        part("Screenshots")
        self._scenes_look()                                     # 1.57.177: only with its tab open
        part("Szenen")
        self._rec_empty_shown(folder, recs)

    @staticmethod
    def _rec_status(keep: bool, marks: int, yt: str) -> str:
        """1.12.2: the status column – ★ kept, ⚑ marks (F8), ▶ on YouTube (▶… waiting in the upload queue)."""
        bits = (["★"] if keep else []) + ([f"⚑{marks}"] if marks else []) + \
            (["▶"] if yt == "✓" else ["▶…"] if yt == "…" else [])
        return "  ".join(bits)

    def _rec_empty_shown(self, folder, recs):
        """1.11.14: no recording and no clip – "Aufnahmen einrichten …" (recording off) or a note on when the first
        one comes, instead of the tabs with their empty tables."""
        on = bool(self.settings.get("rec_on", False))
        empty = not recs and not getattr(self, "_clip_count", 0) and not getattr(self, "_shot_count", 0)
        own = obsrec.by_itself(self.recorder)
        self.rec_empty_var.set("" if not (on and empty) else
                               _("Noch keine Aufnahmen – aufgenommen wird ab dem nächsten Map-Banner. Runden erscheinen "
                                 "hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.") if own else
                               _("Noch keine Aufnahmen – OBS nimmt ab dem nächsten Map-Banner auf. Runden erscheinen "
                                 "hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“."))
        self.rec_offer_label.configure(text=OFFER_OWN() if own else OFFER())
        below = None              # placed in the page's order, from the bottom up: before the next one that is shown
        for w, show in reversed(((self.rec_offer_label, not on and empty), (self.rec_setup_btn, not on and empty),
                                 (self.rec_guide_btn, not on and empty and not own),
                                 (self.rec_empty_label, on and empty),
                                 (self.rec_empty_shots, empty), (self.rec_nb, not empty))):
            if show and not w.winfo_manager():
                opts = dict(fill="both", expand=True) if w is self.rec_nb else dict(anchor="w")
                if below is not None:
                    opts["before"] = below
                w.pack(pady=(8, 0), **opts)
            elif not show and w.winfo_manager():
                w.pack_forget()
            if show:
                below = w

    # ============================================================ clips (1.8.13)
    def _clips_render(self, folder=None, recs=None):
        if folder is None:
            folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") \
                else None
            recs = self._rec_index(folder)[0]
        clips = obsrec.list_clips(obsrec.clips_dir(folder), recs) if folder else []
        there = self._clips_there()                                # FSC-0133
        if there:
            clips = sorted(recroots.all_clips(clips, there), key=lambda c: c.t, reverse=True)
        self._clip_count = len(clips)
        j = self._joined()
        by_t = {r.t: r for r in j.rounds}
        # role and killer as shown – the round's (1.57.208: its role also over one in the index); in this list only
        for c in clips:
            rnd = by_t.get(c.source) if c.source else None
            c.role, c.killer = self._who_played(c, rnd)
            if rnd is not None:
                c.farming = c.farming or bool(rnd.farming)
        killers = sorted({c.killer for c in clips if c.killer})
        opts = [(None, _("Alle Killer"))] + [(k, killer_label(k)) for k in killers]
        if opts != self._clip_killers:
            self._clip_killers = opts
            self.clip_killer_cb.configure(values=[lbl for _k, lbl in opts])
            if self.clip_killer_var.get() not in [lbl for _k, lbl in opts]:
                self.clip_killer_var.set(opts[0][1])
        period = next((k for k, lbl in self._rec_periods if lbl == self.clip_period_var.get()), "all")
        role = next((k for k, lbl in self._rec_roles if lbl == self.clip_role_var.get()), "all")
        killer = next((k for k, lbl in self._clip_killers if lbl == self.clip_killer_var.get()), None)
        kind = next((k for k, lbl in self._clip_kinds if lbl == self.clip_kind_var.get()), "all")
        since = history.period_start(period, time.time()) if period != "all" else None
        shown = obsrec.select_clips(clips, since=since, role=None if role == "all" else role, killer=killer,
                                    kind=None if kind == "all" else kind, hide_farming=self._farming_hidden(),
                                    hide_shared=bool(self.clip_hide_shared_var.get()))
        named = sorted({c.label for c in clips if c.label and c.label not in ("Clip", _("Clip"))})   # 1.57.91
        maps = [(None, _("Alle Maps"))] + [(lbl, map_shown(lbl)) for lbl in named]
        if maps != self._clip_maps:
            self._clip_maps = maps
            self.clip_map_cb.configure(values=[lbl for _m, lbl in maps])
            if self.clip_map_var.get() not in [lbl for _m, lbl in maps]:
                self.clip_map_var.set(maps[0][1])
        one_map = next((m for m, lbl in self._clip_maps if lbl == self.clip_map_var.get()), None)
        if one_map:
            shown = [c for c in shown if c.label == one_map]
        shown = obsrec.sort_items(shown, self._sort_key(self.clip_sort_var),
                                  name=lambda c: map_shown(c.label) if c.label and c.label not in ("Clip", _("Clip")) else "",
                                  length=lambda c: c.seconds or 0.0)
        if not folder and not clips:
            self.clip_summary_var.set(_("Kein Aufnahmeordner – die Clips liegen in seinem Ordner „Clips“."))
        elif not clips:
            self.clip_summary_var.set(_("Noch keine Clips – „Clip bearbeiten …“ bei einer Runde oder F8 im Spiel."))
        else:
            self.clip_summary_var.set(" · ".join([_("{n} von {total} Clips", n=len(shown), total=len(clips)),
                                                  fmt_bytes(sum(c.size for c in shown))]))
        if any(x.looked and x.root.clips == recroots.CLIPS and not x.root.folder for x in self._clip_others()):
            self.clip_summary_var.set(self.clip_summary_var.get() + " · " + _("Clip-Laufwerk nicht angeschlossen."))
        t = self.clip_table
        t._dbdms_empty = _("Kein Clip passt zu den Filtern oben.") if clips and not shown else ""   # 1.24.3
        keep = t.selection()
        t.delete(*t.get_children())
        self._clip_rows = {}
        for c in shown:
            self._clip_rows[self._clip_key(c)] = c
            if c.role == "killer" and c.killer:
                who = killer_label(c.killer)
            else:
                who = self._role_name(c.role) or "–"
            if c.farming:
                who += " · " + _("Farming")
            label = map_shown(c.label) if c.label and c.label not in ("Clip", _("Clip")) else "–"    # an old clip without map
            t.insert("", "end", iid=self._clip_key(c), values=(
                time.strftime("%d.%m.%y %H:%M", time.localtime(c.t)), label, who,
                _(CLIP_KIND_NAMES.get(c.kind, "Clip")) + (" · " + _("geteilt") if c.shared else ""), fmt_duration(c.seconds) if c.seconds else "–",
                fmt_bytes(c.size), self._rec_status(False, 0, self._yt_mark(self._clip_rel(c), c.yt, recroots.place_of(c))), c.file))
        keep = [i for i in keep if t.exists(i)]                 # 1.57.90: every marked row, not only the first
        if keep:
            t.selection_set(keep)
        paths = {id(c): self._clip_path(c, folder) for c in shown}  # the folder once – _clip_path asks the recorder per clip
        self._clip_files = {paths[id(c)]: self._clip_key(c) for c in shown if paths[id(c)]}
        self._clip_tiles = [(paths[id(c)], map_shown(c.label) if c.label and c.label not in ("Clip", _("Clip"))
                             else _(CLIP_KIND_NAMES.get(c.kind, "Clip")),
                             " · ".join(x for x in (time.strftime("%d.%m.%y %H:%M", time.localtime(c.t)),
                                                    fmt_duration(c.seconds) if c.seconds else "") if x),
                             _(CLIP_KIND_NAMES.get(c.kind, "Clip")), self._tile_note(self._clip_rel(c), c.shared, recroots.place_of(c))) for c in shown]
        self._clip_tiles_sync()
        self._clip_buttons()

    # ------------------------------------------------------------ 1.57.83/84: clips and rounds as tiles
    def _tile_note(self, rel: str, shared: bool = False, at: str = "") -> str:
        """The quiet badge of a tile: that its upload is still to come goes first."""
        return _("wartet auf YouTube") if self._yt_waits(rel, at) else _("geteilt") if shared else ""

    def _tiles_show(self, host_w, frame, tiles: bool, items, selected, on_pick, on_open, menu):
        """Tiles (``host_w``) or the table (``frame``) of a tab; the gallery is made once (nothing without the Qt
        window) and shows ``items`` with ``selected`` chosen."""
        row = host_w.master                        # FSC-0080: the tiles and their player
        if tiles and not host_w.winfo_manager():
            frame.pack_forget()
            row.pack(fill="both", expand=True)
            host_w.pack(fill="both", expand=True)
        elif not tiles and not frame.winfo_manager():
            host_w.pack_forget()
            row.pack_forget()
            frame.pack(fill="both", expand=True)
        if not tiles or self.qt is None:
            return
        host = self.qt.host(str(host_w))
        if host is None:
            return
        from .qt_gallery import ClipGallery
        gallery = host.content if isinstance(host.content, ClipGallery) else None
        if gallery is None:
            gallery = ClipGallery(os.path.join(self.data_dir, CLIP_THUMBS), obsrec.ffmpeg_exe(),
                                  dark=bool(self.settings.get("dark_mode", True)), on_pick=on_pick, on_open=on_open,
                                  on_menu=lambda pos: self._context_menu(menu[0](), pos, menu[1]),
                                  busy=lambda: bool(self._hist))
            gallery.least_w = ROUND_TILE_W
            host.set_content(gallery)
            self.__dict__.setdefault("_tile_galleries", []).append(gallery)
        gallery.dark = bool(self.settings.get("dark_mode", True))
        gallery.set_items(items, selected)

    def _tile_loaders_stop(self):
        """Quit: the tiles' picture loaders stop – what they still owed is dropped (no ffmpeg after the end)."""
        for g in self.__dict__.get("_tile_galleries", ()):
            g.stop()
        for loader in (self.__dict__.get("_tile_warmer"), self.__dict__.get("_yt_pictures")):
            if loader is not None:
                loader.stop()

    def _tiles_prewarm(self):
        """1.57.100 (user: "Clips-Vorschaubilder im Hintergrund bereits laden"): the pictures of the newest
        TILES_PREWARM clips and recordings into the tiles' cache, in a thread of their own – the page then reads them
        instead of waiting for ffmpeg. Only what is missing is made, nothing while a round runs (the loader waits)."""
        if self.qt is None or self._quitting:
            return
        folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") \
            else None
        ff = obsrec.ffmpeg_exe()
        if not folder or not ff:
            return
        from types import SimpleNamespace
        from .qt_gallery import VIDEO_THUMB
        from .qt_library import ThumbLoader
        warm = ThumbLoader(os.path.join(self.data_dir, CLIP_THUMBS), ff, self.qt.devicePixelRatioF(),
                           size=VIDEO_THUMB, warm=True, busy=lambda: bool(self._hist))
        self._tile_warmer = warm

        def work():
            try:
                recs = obsrec.load_index(folder)            # FSC-0132: not those elsewhere, their drive may sleep
                clips = obsrec.list_clips(obsrec.clips_dir(folder), recs)
            except (OSError, ValueError):
                return
            cdir = obsrec.clips_dir(folder)
            videos = [c for c in clips if c.kind != "still"]          # a still is a picture: no ffmpeg
            paths = [os.path.join(cdir, c.file) for c in sorted(videos, key=lambda c: c.t, reverse=True)[:TILES_PREWARM]]
            for r in sorted(recs, key=lambda r: r.t, reverse=True)[:TILES_PREWARM]:
                p = obsrec.rel_path(folder, r.file)
                if p and os.path.isfile(p):
                    paths.append(p)
            if paths and not self._quitting:
                warm.request([SimpleNamespace(path=p, seconds=1.0) for p in paths])
        threading.Thread(target=work, daemon=True, name="tile-prewarm").start()

    def _rec_filters_reset(self, tab: str):
        """"Alle zeigen": every filter of the rounds ("rec") or the clips ("clip") back to its first entry – the
        order and the view stay, they hide nothing. "Farming ausblenden" is one setting with the statistics: kept."""
        if tab == "rec":
            for var, values in ((self.rec_period_var, self._rec_periods), (self.rec_map_var, self._rec_maps),
                                (self.rec_role_var, self._rec_roles), (self.rec_killer_var, self._rec_killers),
                                (self.rec_only_var, self._rec_onlys)):
                var.set(values[0][1])
        else:
            for var, values in ((self.clip_period_var, self._rec_periods), (self.clip_role_var, self._rec_roles),
                                (self.clip_killer_var, self._clip_killers), (self.clip_map_var, self._clip_maps),
                                (self.clip_kind_var, self._clip_kinds)):
                var.set(values[0][1])
            self.clip_hide_shared_var.set(False)
            self.settings.set("clips_hide_shared", False)
        self._rec_render(force=True)

    def _clip_hide_shared(self):
        self.settings.set("clips_hide_shared", bool(self.clip_hide_shared_var.get()))
        self._clips_render()

    def _tile_step(self, tab: str, step: int):
        """The player's ‹ / ›: the tile before or after the one playing (in the order shown); at an end, nothing."""
        tiles = self._clip_tiles if tab == "clip" else self._rec_tiles
        paths = [t[0] for t in tiles]
        now = self._clip_path(self._clip_selected()) if tab == "clip" else next(
            (p for p, iid in self._rec_tile_iid.items() if iid in self.rec_table.selection()), None)
        if now not in paths:
            return
        i = paths.index(now) + step
        if 0 <= i < len(paths):
            (self._clip_tile_picked if tab == "clip" else self._rec_tile_picked)([paths[i]])
            (self._clip_tiles_sync if tab == "clip" else self._rec_tiles_sync)()

    def _rec_let_go(self, tab: str, gone: list):
        """Test round 2.0: what is to be deleted is marked no more, and its player goes as with its × – one that only stopped read on (the
        strip, the key pictures of the whole file), and Windows deletes no file that is open. The player of another one stays; a click
        opens one that was not deleted after all."""
        clip = tab == "clip"
        table, rows, key = (self.clip_table, self._clip_rows, self._clip_key) if clip else (self.rec_table, self._rec_rows, self._rec_key)
        gone = {key(x) for x in gone}
        table.selection_set([i for i in table.selection() if i in rows and key(rows[i]) not in gone])
        (self._clip_buttons if clip else self._rec_buttons)()
        (self._clip_tiles_sync if clip else self._rec_tiles_sync)()
        self._qt_refresh()

    def _tile_close(self, tab: str):
        """The player's ×: no tile marked any more – the player goes."""
        (self._clip_tile_picked if tab == "clip" else self._rec_tile_picked)([])
        (self._clip_tiles_sync if tab == "clip" else self._rec_tiles_sync)()

    def _sort_key(self, var) -> str:
        return next((k for k, lbl in self._rec_sorts if lbl == var.get()), "new")

    def _sort_changed(self, setting: str, var):
        """1.57.91: the order of the rounds or the clips was chosen – kept (rec_sort / clips_sort), both views."""
        key = self._sort_key(var)
        if key != self.settings.get(setting, "new"):
            self.settings.set(setting, key)
            self._save_soon()
        self._rec_render(force=True)

    def _recs_as_tiles(self) -> bool:
        return self.settings.get("rounds_view", "tiles") == "tiles"

    def _rec_view_changed(self):
        key = next((k for k, lbl in self._clip_views if lbl == self.rec_view_var.get()), "tiles")
        if key != self.settings.get("rounds_view", "tiles"):
            self.settings.set("rounds_view", key)
            self._save_soon()
        self._rec_preview_clear()                   # the other view shows the round elsewhere: build it anew
        self._rec_tiles_sync()
        self._rec_buttons()
        self._qt_refresh()

    def _rec_preview_clear(self):
        """Both places of the rounds' preview empty and hidden."""
        self._rec_preview_t = None
        for model in (self.rec_host, self.rec_top_host):
            host = self.qt.host(str(model)) if self.qt is not None else None
            if host is not None and host.content is not None:
                host.content.stop()
                self._preview_put(host, None)
            model.pack_forget()

    def _rec_preview_place(self):
        """(model, how it is packed) of the rounds' preview now: above the tiles, or beside the table."""
        if self._recs_as_tiles():
            return self.rec_top_host, {"fill": "both", "expand": True}
        return self.rec_host, {"side": "left", "fill": "both"}

    def _rec_tiles_sync(self):
        """1.57.84: the rounds as tiles or as the table (setting rounds_view) – as for the clips, the table stays
        the truth for what is marked."""
        sel = list(self.rec_table.selection())
        chosen = [p for p, iid in self._rec_tile_iid.items() if iid in sel]
        self._tiles_show(self.rec_tiles_host, self.rec_table_frame, self._recs_as_tiles(), self._rec_tiles, chosen,
                         self._rec_tile_picked, lambda _p: self._rec_play(), (self._rec_menu_items, self._rec_menu_act))
        self._table_foot(self.rec_table_foot, self._recs_as_tiles())

    @staticmethod
    def _table_foot(foot, tiles: bool):
        if tiles == bool(foot.winfo_manager()):
            foot.pack_forget() if tiles else foot.pack(fill="x")

    def _rec_tile_picked(self, paths):
        """Tiles were chosen (1.57.90: several with Ctrl/Shift): the table marks the same rounds."""
        iids = [self._rec_tile_iid.get(p) for p in ([paths] if isinstance(paths, str) else paths or ())]
        self.rec_table.selection_set([i for i in iids if i is not None and self.rec_table.exists(i)])
        self._rec_buttons()
        self._qt_refresh()

    def _clips_as_tiles(self) -> bool:
        return self.settings.get("clips_view", "tiles") == "tiles"

    def _clip_view_changed(self):
        key = next((k for k, lbl in self._clip_views if lbl == self.clip_view_var.get()), "tiles")
        if key != self.settings.get("clips_view", "tiles"):
            self.settings.set("clips_view", key)
            self._save_soon()
        self._clip_preview_clear()                  # the other view shows the clip elsewhere: build it anew
        self._clip_tiles_sync()
        self._clip_buttons()
        self._qt_refresh()

    def _clip_preview_clear(self):
        """Both places of the clips' preview empty and hidden."""
        self._clip_preview_key = None
        for model in (self.clip_host, self.clip_top_host):
            host = self.qt.host(str(model)) if self.qt is not None else None
            if host is not None and host.content is not None:
                host.content.stop()
                self._preview_put(host, None)
            model.pack_forget()

    def _clip_preview_place(self):
        """(model, how it is packed) of the clips' preview now: above the tiles, or beside the table."""
        if self._clips_as_tiles():
            return self.clip_top_host, {"fill": "both", "expand": True}
        return self.clip_host, {"side": "left", "fill": "both"}

    def _clip_tiles_sync(self):
        """Tiles or the table (setting clips_view) – the table stays the truth for what is marked, so every button
        and the right-click menu work the same in both."""
        chosen = [self._clip_path(self._clip_rows[f]) for f in self.clip_table.selection() if f in self._clip_rows]
        self._tiles_show(self.clip_tiles_host, self.clip_table_frame, self._clips_as_tiles(), self._clip_tiles,
                         chosen, self._clip_tile_picked,
                         lambda _p: self._clip_play(), (self._clip_menu_items, self._clip_menu_act))
        self._table_foot(self.clip_table_foot, self._clips_as_tiles())

    def _clip_tile_picked(self, paths):
        """Tiles were chosen (1.57.90: several with Ctrl/Shift, for a montage): the table marks the same clips
        (it is what the buttons read)."""
        files = [self._clip_files.get(p) for p in ([paths] if isinstance(paths, str) else paths or ())]
        self.clip_table.selection_set([f for f in files if f is not None and self.clip_table.exists(f)])
        self._clip_buttons()
        self._qt_refresh()

    def _clip_selected(self):
        sel = self.clip_table.selection()
        return self._clip_rows.get(sel[0]) if sel else None

    @staticmethod
    def _clip_key(c) -> str:
        """Its row: the name, and in another folder that as well (FSC-0133) – as no file can be called."""
        place = recroots.place_of(c)
        return f"{c.file}|{place}" if place else c.file

    def _clip_path(self, c, folder=None):
        """``folder``: the normal one, if it was asked for already."""
        if c is None:
            return None
        folder = c.root.folder if recroots.place_of(c) else folder or self.recorder.folder()
        return os.path.join(obsrec.clips_dir(folder), c.file) if folder else None

    def _clip_source(self, c):
        """clip_round() of clip ``c``; None (logged) when the recordings' drive went away meanwhile (1.57.111: that
        was a TypeError, and the index was parsed again for every preview)."""
        folder = self.recorder.folder()
        if folder is None and not recroots.place_of(c):
            self._log(_("Aufnahme-Laufwerk nicht angeschlossen."), "Fehler")
            return None
        return clip_round(c, self._rec_index(folder)[0])

    def _clip_has_round(self, c) -> bool:
        """1.57.136 (test on Windows: one of 23 clips named a round whose recording was deleted, and "Zur Runde
        springen" then reset every filter for nothing): the recording of the clip's round is still in the index.
        From the cached index (_rec_index) – no file is read again for a button."""
        if c is None or not c.source:
            return False
        folder = self.recorder.folder()
        return bool(folder) and c.source in self._rec_index(folder)[1]

    def _clip_buttons(self):
        state = "normal" if self._clip_selected() is not None else "disabled"
        for b in (self.clip_play_btn, self.clip_show_btn, self.clip_delete_btn):
            b.configure(state=state)
        c = self._clip_selected()
        self.clip_edit_btn.configure(state="normal" if c is not None else "disabled")      # 1.12: stills too
        self.clip_yt_btn.configure(state="normal" if c is not None and self._clip_uploadable(c) else "disabled")
        self.clip_round_btn.configure(state="normal" if self._clip_has_round(c) else "disabled")    # 1.57.131/136
        n, tiles = len(self._clips_selected()), self._clips_as_tiles()
        self.clip_many_var.set(_("{n} Clips markiert", n=n) if n > 1 else "")
        self.clip_delete_btn.configure(text=self._delete_words("clip", n) if n > 1 else _("Clip löschen"))
        self._clip_filter_marks()
        self._montage_button(self.clip_montage_btn, n)
        # 1.57.93: the preview beside the tiles too – a click on a tile plays the clip there at once; several
        # tiles marked (a montage) show none
        one = c if n == 1 else None
        self._clip_preview_follow(one if tiles else c)
        self._sel_row("clip", c is not None, n, tiles)
        for w in self._previews() if one is not None and tiles else ():
            if getattr(w, "clip_file", None) == self._clip_key(c):
                w.set_facts(self._clip_facts(c))

    def _clip_facts(self, c) -> dict:
        """What the player says about its clip and can do with it: like _rec_facts, without „Behalten“."""
        who = self.clip_table.item(self._clip_key(c), "values")[2] if self.clip_table.exists(self._clip_key(c)) else ""
        named = bool(c.label) and c.label not in ("Clip", _("Clip"))
        kind = _(CLIP_KIND_NAMES.get(c.kind, "Clip"))
        bits = (time.strftime("%d.%m.%y %H:%M", time.localtime(c.t)), who, kind if named else "", _("geteilt") if c.shared else "")
        can = self._clip_uploadable(c)
        return {"title": map_shown(c.label) if named else kind, "sub": " · ".join(b for b in bits if b and b != "–"),
                "keep": None, "can_youtube": can, "youtube_why": "" if can else self._yt_why(self._clip_rel(c), c.yt, recroots.place_of(c)),
                "part": bool(self.settings.get("player_part", True)), "volume": int(self.settings.get("player_volume", 100)),
                "on_menu": lambda: self._context_menu(self._clip_menu_items(), None, self._clip_menu_act), "on_youtube": self._clip_youtube,
                "info": self._round_info(c, c.source)}

    def _sel_row(self, tab: str, marked: bool, n: int, tiles: bool):
        """The buttons of the marked one: beside the table, and above the tiles where no player can have them (a still, no
        ffmpeg, a file that is gone). The hint belongs to the table."""
        row, hint = (self.clip_sel_row, self.clip_sel_hint) if tab == "clip" else (self.rec_sel_row, self.rec_sel_hint)
        for w, want in ((row, marked and (not tiles or (n == 1 and self._no_player[tab]))), (hint, not marked and not tiles)):
            if want != bool(w.winfo_manager()):
                w.pack(side="left") if want else w.pack_forget()

    @staticmethod
    def _clip_rel(c) -> str:
        return f"{obsrec.CLIPS_DIR}/{c.file}"

    def _clip_uploadable(self, c, again=False) -> bool:
        """``again`` (FSC-0057): one more upload of a clip that has a video, instead of a first one."""
        return c.kind != "still" and not c.unread and self._yt_video(c.file) and self._yt_ready() and bool(c.yt) is again and \
            self._yt_key(self._clip_rel(c), recroots.place_of(c)) not in self._yt_queued and \
            not self._yt_linking(self._clip_rel(c), recroots.place_of(c))

    def _clip_menu_items(self):
        if self._clip_selected() is None:
            return []
        if (n := len(self._clips_selected())) > 1:                              # 1.22
            return [("montage", _("Als Montage öffnen …"), True), None, ("delete", self._delete_words("clip", n), True)]
        c = self._clip_selected()
        items = [("play", _("Abspielen"), True), ("edit", _("Im Editor öffnen …"), True),   # a still: picture editor
                 ("explorer", _("Im Explorer zeigen"), True), ("copy", _("Datei kopieren (zum Einfügen)"), True),
                 ("round", _("Zur Runde springen"), self._clip_has_round(c)), None]
        if c.kind != "still":
            items += self._yt_menu(self._clip_rel(c), c.yt, self._clip_uploadable(c), self._clip_uploadable(c, again=True),
                                   recroots.place_of(c))
        return items + [("delete", _("Clip löschen"), True)]

    def _clip_menu_act(self, ident):
        c = self._clip_selected()
        act = {"play": self._clip_play, "edit": self._clip_edit, "explorer": self._clip_explorer,
               "montage": self._clips_montage,
               "copy": self._clip_copy, "round": self._clip_round_show, "delete": self._clip_delete,
               "youtube": self._clip_youtube, "yt_again": self._clip_youtube_again,
               "yt_cancel": lambda: self._yt_dequeue(self._clip_rel(c), recroots.place_of(c)) if c is not None else None,
               "yt_link": lambda: self._yt_copy_link(c.yt) if c is not None and c.yt else None,
               "yt_open": lambda: self._yt_open_link(c.yt) if c is not None and c.yt else None}.get(ident)
        if act is not None:
            act()

    def _clip_youtube(self):
        """1.10: the marked clip into the upload queue."""
        c = self._clip_selected()
        if c is not None and self._clip_uploadable(c):
            self._clip_enqueue(c)

    def _clip_youtube_again(self, c=None, ident=""):
        """FSC-0057: a clip that has a video goes up once more, after a question. Its video id stays in the index until
        the new one is there (Recorder.set_link). ``c`` = the clip asked about – another may be marked by the answer;
        ``ident`` = which file it was then: the answer was yes."""
        c = c or self._clip_selected()
        if c is None or not self._clip_uploadable(c, again=True):
            return
        if ident:
            self._clip_enqueue(c, ident)
        else:
            self._yt_ask_again(self._clip_rel(c), lambda ident: self._clip_youtube_again(c, ident), at=recroots.place_of(c))

    def _clip_enqueue(self, c, ident=""):
        self._yt_asked = self._yt_asked | {self._clip_rel(c)}
        self._yt_enqueue("clip", self._clip_rel(c), c.label, c.role, c.killer, c.t, c.seconds, source=c.source,
                         mix=c.mix, ident=ident, edited=c.edited_size if c.edited is True else 0, at=recroots.place_of(c))
        self._clip_buttons()

    def _clip_play(self, c=None):
        """``c``: that one, its drive is awake."""
        awake, c = c is not None, c or self._clip_selected()
        path = self._clip_path(c)
        if path is None or not awake and self._rec_asleep(c, lambda: self._clip_play(c)):
            return
        if not os.path.exists(path):
            self._log(Told(_("Clip fehlt: {file}", file=os.path.basename(path)), os.path.basename(path)), "Fehler")
            return
        if not path.lower().endswith(obsrec.CLIP_EXTS):      # 1.38.21 (audit SEC-5): only the clip kinds we make
            self._log(Told(_("Keine Videodatei: {file}", file=os.path.basename(path)), os.path.basename(path)), "Fehler")
            return
        self._open(path)

    def _clip_edit(self, at=None, seen=None, c=None, awake=False):
        """1.8.60 (user: "Clip soll auch bearbeitbar sein"): a clip – editor clip or F8 instant clip – opens in the
        same editor as a recording. What it saves is a new clip of the round the clip came from; the clip itself
        stays as it is. ``at`` (1.11.4) = (start, end, position) taken over from the compact preview, FSC-0080:
        that preview is ``seen`` and shows clip ``c`` – another one may be marked by now. ``awake``: its drive is."""
        c = c or self._clip_selected()
        if not awake and recroots.place_of(c) and self._rec_asleep(c, lambda: self._clip_edit(at, seen, c, True)):
            return
        if c is not None and c.kind == "still":                 # 1.12: a still opens in the picture editor
            path = self._clip_path(c)
            if path and os.path.exists(path):
                self._shot_edit(path)
            return
        path = self._clip_editable(c) if not awake or seen is None or not seen._closed else None    # else another one is marked by now
        if path is None:
            return
        win = self._editor_for(path)
        if win is None:
            src = self._clip_source(c)
            if src is None:
                return
            win = self._clip_window(src, path, seen=seen)
            if win is None:
                return
        if at is not None and win.info.ok:
            win.take_over(*at, **self._seen_over(seen))
        self._editor_show(win)

    def _clip_editable(self, c, quiet=False):
        """1.11.4: the path of clip ``c`` if the editor can open it (a video that is there, ffmpeg installed), else
        None (logged unless ``quiet``: it was only marked, no other drive is asked) – like _rec_editable for a recording."""
        path = self._clip_path(c) if c is not None else None
        if path is None or c.kind == "still":
            return None
        if not (quiet and recroots.place_of(c) or os.path.exists(path)):
            if not quiet:
                self._log(Told(_("Clip fehlt: {file}", file=c.file), c.file), "Fehler")
            return None
        if obsrec.ffmpeg_exe() is None:
            if not quiet:
                self._log(_("ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start."),
                          "Fehler")
            return None
        return path

    def _clip_preview_follow(self, c):
        """1.11.4 (user: "Clips soll ebenfalls eine Vorschau wie normale Videos erhalten"): the compact editor
        beside the clips table follows the marked clip, like _rec_preview_follow beside the recordings – hidden
        for a still, a missing file or without ffmpeg."""
        if self.qt is None:
            return
        model, _how = self._clip_preview_place()
        host = self.qt.host(str(model))
        if host is None:
            return
        key = self._clip_key(c) if c is not None else None
        if key == self._clip_preview_key and (key is None or host.content is not None):
            return
        self._clip_preview_key = key
        job = getattr(self, "_clip_preview_job", None)
        if job is not None:
            self.root.after_cancel(job)
            self._clip_preview_job = None
        path = self._clip_editable(c, quiet=True)
        self._no_player["clip"] = c is not None and path is None
        if path is None:
            self._preview_put(host, None)
            model.pack_forget()
            return
        self._clip_preview_job = self.root.after(PREVIEW_DELAY_MS, lambda: self._clip_preview_build(host, c, path))

    def _clip_preview_build(self, host, c, path, info=None, seq=None):
        self._clip_preview_job = None
        if self._clip_preview_key != self._clip_key(c):
            return
        if info is None:
            self._probe_then("clip", path, lambda i, n: self._clip_preview_build(host, c, path, i, n))
            return
        if seq != self._probe_seq.get("clip"):
            return
        src = self._clip_source(c)
        if src is None:
            return
        win = self._clip_window(src, path, compact=True,
                                parent=host, on_expand=lambda s, e, p: self._clip_edit((s, e, p), win, c), info=info,
                                autoplay=self._clips_as_tiles() and not self._hist and self._rec_on_display(),   # never beside a running round
                                player_only=self._clips_as_tiles(), on_step=lambda d: self._tile_step("clip", d),
                                on_close=lambda: self._tile_close("clip"),
                                facts=self._clip_facts(c) if self._clips_as_tiles() else None)
        model, how = self._clip_preview_place()
        if win is None:
            self._preview_put(host, None)
            model.pack_forget()
            return
        if self.qt.host(str(model)) is not host:               # the view changed while the file was read
            return
        win.clip_file = self._clip_key(c)
        self._preview_put(host, win)
        model.pack(**how)

    def _preview_put(self, host, win):
        """``win`` (None: nothing) is the place's preview now; the recorder knows at once what is open and what no longer is."""
        old = host.content
        if old is not None and old is not win and getattr(old, "path", None):          # FSC-0080: what was drawn there …
            big = self._editor_for(old.path)
            if big is not None:                                                         # … is not lost for the open editor
                big.boxes_from(old)
        host.set_content(win)
        if win is not None:
            self._rec_previews = [*getattr(self, "_rec_previews", ()), (host, win)]
        self._rec_protect()

    def _copy_file(self, path, name):
        """1.8.60: the file onto the clipboard – Ctrl+V in Discord or Explorer pastes it."""
        if path is None:
            return
        if not os.path.exists(path):
            self._log(Told(_("Datei fehlt: {file}", file=name), name), "Fehler")
            return
        self.root.clipboard_files([path])
        self._log(Told(_("{file} kopiert – mit Strg+V z. B. in Discord einfügen.", file=os.path.basename(path)), os.path.basename(path)), "System")

    def _clip_copy(self, c=None):
        """``c``: that one, its drive is awake."""
        awake, c = c is not None, c or self._clip_selected()
        if c is not None and (awake or not self._rec_asleep(c, lambda: self._clip_copy(c))):
            self._copy_file(self._clip_path(c), c.file)

    def _clip_round_show(self):
        """1.8.60: from a clip to the recording of its round – sub-tab Runden, filters opened up if they hide it."""
        c = self._clip_selected()
        if c is None or not c.source:
            return
        if not self._clip_has_round(c):              # 1.57.136: say so before any filter changes, on the page
            self._inform(_("Zur Runde springen"), _("Die Aufnahme dieser Runde gibt es nicht mehr."))
            return
        iid = repr(c.source)
        if not self.rec_table.exists(iid):
            for var, opts in ((self.rec_period_var, self._rec_periods), (self.rec_map_var, self._rec_maps),
                              (self.rec_role_var, self._rec_roles), (self.rec_killer_var, self._rec_killers),
                              (self.rec_only_var, self._rec_onlys)):
                var.set(opts[0][1])
            self._farming_set(False)                                  # 1.11.5: "Farming ausblenden" off too
            self._rec_render()
        if not self.rec_table.exists(iid):
            self._log(_("Die Aufnahme dieser Runde gibt es nicht mehr."), "System")
            return
        self.rec_nb.select(self.rec_rounds_tab)
        self.rec_table.selection_set(iid)
        self.rec_table.see(iid)
        self._rec_buttons()

    def _clip_explorer(self):
        path = self._clip_path(self._clip_selected())
        if path is None:
            return
        if not IS_WIN:
            self._log(Told(_("Öffnen nur unter Windows: {path}", path=path), path), "System")
            return
        try:
            show_in_explorer(path)
        except OSError as e:
            self._log(Told(_("Kann {path} nicht öffnen: {error}", path=path, error=e), path, e), "Fehler")

    def _clip_delete(self, asked=None):
        """``asked`` = (clip, Recorder.meant of its file): what the question named – the yes counts for exactly that, whatever is
        marked by then."""
        if asked is None:
            if len(many := self._clips_selected()) > 1:
                self._delete_many("clip", many)
                return
            c = self._clip_selected()
            if c is None:
                return
            place = recroots.place_of(c)
            if place:                                    # FSC-0133: its drive may sleep
                self.recorder.ask_there(place, lambda: self.recorder.meant(self._clip_rel(c), place), lambda now: self._clip_delete((c, now)))
                return
            asked = c, self.recorder.meant(self._clip_rel(c))
        c, meant = asked
        if not self._ask(_("Clip löschen"), _("{file} von der Platte löschen?", file=c.file), lambda: self._clip_delete(asked),
                         ok_text=_("Löschen"), danger=True):
            return
        self._rec_protect()                              # FSC-0073: what is in use now, not at the last tick
        self._rec_let_go("clip", [c])
        self.recorder.delete_clip(c.file, meant, **recroots.which(c))

    def _delete_many(self, tab: str, rows):
        """All that are marked, in one question: until now only the first went. Each yes counts for the very file that was looked at
        before the question, as for one; a drive that does not come is said, and then nothing is asked or deleted."""
        rel, there, asked = self._clip_rel if tab == "clip" else lambda r: r.file, {}, []
        for x in rows:
            there.setdefault(recroots.place_of(x), []).append(x)

        def on(now):
            asked.extend(now)
            if there:
                place, those = there.popitem()
                self.recorder.ask_there(place, lambda: [(x, self.recorder.meant(rel(x), place)) for x in those], on)
            else:
                self._delete_asked(tab, sorted(asked, key=lambda a: -a[0].t))
        on([(x, self.recorder.meant(rel(x))) for x in there.pop("", ())])

    @staticmethod
    def _delete_words(tab: str, n: int) -> str:
        return _("Clips löschen ({n})", n=n) if tab == "clip" else _("Aufnahmen löschen ({n})", n=n)

    @staticmethod
    def _delete_tip(one: str, marked) -> str:
        return _("Löscht alles Markierte von der Platte – nach Rückfrage.") if len(marked) > 1 else tooltip.tip_for_label(_(one))

    def _delete_asked(self, tab: str, asked: list):
        names = [x.file for x, _meant in asked[:DELETE_NAMES]]
        if len(asked) > DELETE_NAMES:
            names.append(_("… und {n} weitere", n=len(asked) - DELETE_NAMES))
        if not self._ask(self._delete_words(tab, len(asked)), _("Diese {n} Dateien von der Platte löschen?", n=len(asked)) + "\n\n" +
                         "\n".join(names), lambda: self._delete_asked(tab, asked), ok_text=_("Löschen"), danger=True):
            return
        self._rec_protect()                              # (as in _clip_delete)
        self._rec_let_go(tab, [x for x, _meant in asked])
        for x, meant in asked:
            if tab == "clip":
                self.recorder.delete_clip(x.file, meant, **recroots.which(x))
            else:
                self.recorder.delete(x.t, x.file, meant, **recroots.which(x))

    def _clip_open_folder(self):
        # FSC-0133: the one for new clips, once its drive is awake
        if self.recorder.clip_folder(lambda cdir: self._open(cdir) if cdir else self._log(_("Clip-Laufwerk nicht angeschlossen."), "Fehler")):
            return
        folder = self.recorder.folder()
        if not folder:
            self._log(_("Aufnahme-Laufwerk nicht angeschlossen."), "Fehler")
            return
        cdir = obsrec.clips_dir(folder)
        try:
            os.makedirs(cdir, exist_ok=True)
        except OSError as e:
            self._log(Told(_("Kann {path} nicht öffnen: {error}", path=cdir, error=e), cdir, e), "Fehler")
            return
        self._open(cdir)

    def _sound_known(self, path):
        """FSC-0021: what the indexes say of the audio tracks of ``path``, a file open in the clip editor (now, not when it
        was opened): ("clip", Clip.mix, obsrec.clip_mask, obsrec.clip_within), ("round", rec_track_mask) or None – no index knows it. A round with one track
        has everything in it: known only while no source is left out of the clips. FSC-0099: obsrec.Named for a mask of a
        recording made without OBS, an empty one when several entries name the file."""
        folder = self.recorder.folder()

        def same(file):
            return file is not None and os.path.normcase(os.path.abspath(file)) == os.path.normcase(os.path.abspath(path))
        cdir = obsrec.clips_dir(folder) if folder else None
        there = self._clips_known(self.recorder, path)              # FSC-0133
        clips = there if there is not None else [c for c in obsrec.load_clips(cdir) if c.file and same(obsrec.rel_path(cdir, c.file))] if cdir else []
        if clips:
            masks = [obsrec.clip_mask(c) for c in clips]
            within = {s for c in clips for s in obsrec.clip_within(c)}
            return ("clip", all(c.mix is True for c in clips), masks[0] if len(masks) == 1 else self._own_any(masks) or 0,
                    *([tuple(within)] if within else []))
        rounds = [] if there is not None else [obsrec.round_tracks(r.extra) for r in self._rec_index(folder)[0] if same(recroots.path_of(r, folder))]
        tracks = rounds[0] if len(rounds) == 1 else self._own_any(rounds)
        if isinstance(tracks, obsrec.Named):
            return "round", tracks
        if type(tracks) is not int or (tracks == 1 and
                                       not set(obsrec.SOURCES) <= set(self.settings.get("rec_clip_sources") or ())):
            return None
        return "round", tracks

    @staticmethod
    def _own_any(masks):
        return obsrec.Named() if any(isinstance(m, obsrec.Named) for m in masks) else None

    def _mix_on_first(self) -> dict:
        """What the editor's sound begins with. FSC-0099: without the PC's sound where the clips are to have none, until it is switched
        on there."""
        mix = dict(self.settings.get("clip_mix_on") or {})
        if self.settings.get("rec_own_clip_pc") is False:
            mix.setdefault(obsrec.PC, False)
        return mix

    def _clip_saved(self, r, out, win):
        """The editor saved a clip or a still of recording ``r``: into the clips index with its round – FSC-0087: the index of the
        folder it was saved in, whichever is chosen by now."""
        self._rec_dirty = True
        still = os.path.splitext(out)[1].lower() in obsrec.STILL_EXTS
        mix = win.saved_mix.get(out) is True                        # FSC-0021: certain for all it was made of
        shared = win.saved_shared.get(out) is True                  # FSC-0080: made for Discord
        edited = not still and getattr(win, "saved_edited", {}).get(out) is True       # FSC-0126
        moved = None if still else getattr(win, "saved_moved", {}).get(out)            # FSC-0131
        of = win.saved_key[out].size if edited else 0               # not the disk: it may sleep. 0 = not seen: covered like any other
        self.recorder.add_clip(key=win.saved_key[out], kind="still" if still else "clip", source=r.t,
                               map_id=r.map_id, label=r.label, role=r.role, killer=r.killer, farming=r.farming,
                               seconds=0.0 if still else float(win.saved_seconds.get(out, 0.0)), mix=mix,
                               shared=shared, edited=edited, edited_size=of, moved=moved,
                               hid=True if edited and getattr(win, "saved_hid", {}).get(out) is True else None, within=list(getattr(win, "saved_within", {}).get(out) or ()) or None)
        if not still and not shared and getattr(win, "saved_open", {}).get(out):      # FSC-0131: names lie where no upload hides them
            if self._yt_takes_clips():
                self._note(_("YouTube"), _("Nicht hochgeladen: In {file} können Namen lesbar sein. Prüfe den Clip "
                                           "und lade ihn selbst hoch.", file=os.path.basename(out)))
        elif not still and not shared:                             # 1.10: by itself, when wanted – none made for a chat
            self._yt_auto_clip(out, r.label, r.role, r.killer, time.time(), float(win.saved_seconds.get(out, 0.0)),
                               source=r.t, mix=mix, key=win.saved_key[out], edited=edited)

    @staticmethod
    def _clips_at(recorder, path) -> list | None:
        """The entries of the clips index for ``path``, None = it lies elsewhere. OSError, ValueError: not to be read. Of another folder
        with clips (FSC-0133) what was seen last, [] also while nobody looked there."""
        there = RecordingsTab._clips_known(recorder, path)
        if there is not None:
            return there
        folder = recorder.folder()
        cdir = obsrec.clips_dir(folder) if folder else ""
        if not cdir or os.path.normcase(os.path.abspath(os.path.dirname(path))) != os.path.normcase(os.path.abspath(cdir)):
            return None
        name = os.path.normcase(os.path.basename(path))
        return [c for c in obsrec.load_clips(cdir, strict=True) if os.path.normcase(c.file) == name]

    def _names_moved(self, path) -> bool:
        """FSC-0131: ``path`` is a clip in which names may lie where no upload hides them (recindex.names_moved), or 2.0: a video that is
        none of our recordings – it may have been cut before."""
        try:
            mine = RecordingsTab._clips_at(self.recorder, path)
            if mine is None:
                folder, at = self.recorder.folder(), os.path.normcase(os.path.abspath(path))
                return not any(os.path.normcase(os.path.abspath(p)) == at for r in self._rec_index(folder)[0]
                               for p in (recroots.path_of(r, folder), recroots.path_of(r, folder, r.pre) if r.pre else None) if p)
        except (OSError, ValueError):
            return True
        return not mine or any(map(obsrec.names_moved, mine))

    def _names_hid(self, path) -> bool:
        """``path`` is an export that hid every place of a name itself (recindex.names_hid). In doubt not."""
        try:
            mine = RecordingsTab._clips_at(self.recorder, path)
            size = os.path.getsize(path) if mine else 0
        except (OSError, ValueError):
            return False
        return bool(mine) and all(obsrec.names_hid(c, size) for c in mine)

    def _export_away(self, what, text):
        """An editor that is closed has something to say of its export (ClipBase.on_away)."""
        if not self._quitting:
            self._note({"goes on": _("Export läuft weiter"), "saved": _("Clip gespeichert"), "failed": _("Kein Clip")}[what], text)

    def _who_played(self, r, rnd) -> tuple:
        """1.57.206 (the lobby's "Mephistussts" was the Nurse in the match data): (role, killer) of a recording or a
        clip ``r`` – the killer of its round ``rnd`` in _joined() (from the official match, or corrected in the
        statistics), else the name as read. 1.57.208: the role of that round too, before the one in the index (a clip
        filed as "killer" from a round the statistics know as a survivor's stood there as "Killer" without a name);
        without a round, or one without a role, the role as read. No killer for a survivor round.
        The one place for the choice, the filters, the table, the tiles, the scenes and new YouTube titles; the index
        and the files keep what was read."""
        role = (rnd.role if rnd is not None else "") or r.role or ""
        if role != "killer":
            return role, ""
        name = (rnd.killer if rnd is not None else "") or r.killer
        return role, self._killer_of(name) if name else ""

    def _rec_role(self, r, rnd):
        role, killer = self._who_played(r, rnd)
        txt = killer_label(killer) if killer else self._role_name(role) or "–"
        if r.farming:
            txt += " · " + _("Farming")
        return txt

    def _rec_selected(self):
        sel = self.rec_table.selection()
        return self._rec_rows.get(sel[0]) if sel else None

    def _recs_selected(self) -> list:
        """1.22: every marked recording."""
        return [r for r in (self._rec_rows.get(k) for k in self.rec_table.selection()) if r is not None]

    def _clips_selected(self) -> list:
        return [c for c in (self._clip_rows.get(k) for k in self.clip_table.selection()) if c is not None]

    def _recs_montage(self):
        """1.22 (user: „Mehrere Aufnahmen“): the marked recordings as one new montage, oldest first – one clip
        around each F8 mark, a recording without marks whole."""
        recs = sorted(self._recs_selected(), key=lambda x: x.t)

        def new():
            files = []
            for r in recs:
                path = self._rec_editable(r)
                if path is not None:
                    files.append((path, list(r.marks or ()), r))
            self._montage_new(files)
        places = {recroots.place_of(r) for r in recs} - {""}
        if places:                                            # FSC-0132: once their drives are awake
            self.recorder.wake_there(places, new)
        else:
            new()

    def _clips_montage(self):
        recs, clips = self._rec_index(self.recorder.folder())[0], sorted(self._clips_selected(), key=lambda x: x.t)

        def new():
            files = []
            for c in clips:
                if c.kind == "still":
                    continue
                path = self._clip_editable(c)
                if path is not None:
                    files.append((path, [], clip_round(c, recs)))
            self._montage_new(files)
        places = {recroots.place_of(c) for c in clips} - {""}
        if places:                                            # FSC-0133: once their drives are awake
            self.recorder.wake_there(places, new)
        else:
            new()

    def _montage_new(self, files):
        if len(files) < 2:
            self._log(_("Für eine Montage mindestens zwei Videos markieren."), "System")
            return
        path, _marks, r = files[0]
        win = self._clip_window(r, path, montage_new=[(p, m) for p, m, _r in files[1:]], others=[p for p, _m, _r in files[1:]])
        if win is not None:
            self._editor_show(win)

    # ---- FSC-0111: what the signs of the page open
    def _on_clips(self) -> bool:
        return self.rec_nb.select() == self.rec_nb.tabs()[1]

    def _rec_top_line(self):
        """The line on top: how many clips on their tab, else the recordings and the room for more."""
        nb = getattr(self, "rec_nb", None)
        clips = nb is not None and len(nb.tabs()) > 1 and self._on_clips()
        self.rec_top_var.set((self.clip_summary_var if clips else self.rec_summary_var).get())

    def _rec_folder_tip(self) -> str:
        clips = self._on_clips()
        folder = next((x.root.folder for x in self._clip_others() if x.root.clips == recroots.CLIPS), None) if clips else None    # FSC-0133
        folder = folder or self._rec_folder_told
        told = folder and (obsrec.clips_dir(folder) if clips else folder)
        return "\n".join(x for x in (_("Clips-Ordner öffnen") if clips else _("Aufnahmeordner öffnen"), told) if x)

    def _tab_open_folder(self):
        self._clip_open_folder() if self._on_clips() else self._rec_open_folder()

    def _rec_page_menu(self):
        self._context_menu([("adopt", _("Aufnahmen nachtragen …"), True), ("folder", _("Aufnahmeordner öffnen"), True)], None,
                           lambda i: self._rec_adopt_find() if i == "adopt" else self._rec_open_folder())

    def _rec_values_menu(self):
        items = [(None, line, False) for line in (self.rec_quality_var.get(), self._rec_values_text) if line]
        if not obsrec.by_itself(self.recorder):             # FSC-0099: OBS has no part in it
            items += [None] * bool(items) + [("better", _("Qualität verbessern …"), bool(self.rec_quality_var.get()))]
            if self.settings.get("rec_obs_before"):
                items.append(("undo", _("OBS-Werte zurücksetzen"), True))
            items.append(("obs", _("Verbindung prüfen …"), True))
        self._context_menu(items, None, lambda i: {"better": self.rec_quality_open, "undo": self.rec_quality_restore,
                                                   "obs": lambda: self._guide_open("obs")}[i]())

    def _rec_more_menu(self):
        items = [("farming", _("Farming ausblenden"), True, self._farming_hidden()), None]
        items += [(f"only:{k}", lbl, True, self.rec_only_var.get() == lbl) for k, lbl in self._rec_onlys]

        def act(i):
            if i == "farming":
                self._farming_switch(ui.BooleanVar(value=not self._farming_hidden()))
            else:
                self.rec_only_var.set(dict(self._rec_onlys)[i[5:]])
            self._rec_render(force=True)
        self._context_menu(items, None, act)

    def _clip_more_menu(self):
        items = [("farming", _("Farming ausblenden"), True, self._farming_hidden()),
                 ("shared", _("Geteilte ausblenden"), True, bool(self.clip_hide_shared_var.get())), None]
        items += [(f"kind:{k}", lbl, True, self.clip_kind_var.get() == lbl) for k, lbl in self._clip_kinds]

        def act(i):
            if i == "farming":
                self._farming_switch(ui.BooleanVar(value=not self._farming_hidden()))
                self._rec_render(force=True)
            elif i == "shared":
                self.clip_hide_shared_var.set(not self.clip_hide_shared_var.get())
                self._clip_hide_shared()
            else:
                self.clip_kind_var.set(dict(self._clip_kinds)[i[5:]])
                self._clips_render()
        self._context_menu(items, None, act)

    def _rec_filter_marks(self):
        only = self.rec_only_var.get() != self._rec_onlys[0][1]
        self._filter_marks(self.rec_more_btn, self.rec_reset_btn, int(self._farming_hidden()) + int(only), only or any(
            v.get() != first for v, first in (
                (self.rec_period_var, self._rec_periods[0][1]), (self.rec_map_var, self._rec_maps[0][1]),
                (self.rec_role_var, self._rec_roles[0][1]), (self.rec_killer_var, self._rec_killers[0][1]))))

    def _clip_filter_marks(self):
        kind, shared = self.clip_kind_var.get() != self._clip_kinds[0][1], bool(self.clip_hide_shared_var.get())
        self._filter_marks(self.clip_more_btn, self.clip_reset_btn, int(self._farming_hidden()) + kind + shared, kind or shared or any(
            v.get() != first for v, first in (
                (self.clip_period_var, self._rec_periods[0][1]), (self.clip_map_var, self._clip_maps[0][1]),
                (self.clip_role_var, self._rec_roles[0][1]), (self.clip_killer_var, self._clip_killers[0][1]))))

    @staticmethod
    def _filter_marks(more, reset, n: int, some: bool):
        """„Mehr“ says how many of the filters behind it are on; „Alle zeigen“ is there while it would change something."""
        text = _("Mehr") + (f" · {n}" if n else "")
        if more.cget("text") != text:
            more.configure(text=text)
        ui.level(more, "on" if n else "")
        if some and not reset.winfo_manager():
            reset.pack(side="left", padx=(8, 0))
        elif not some and reset.winfo_manager():
            reset.pack_forget()

    def _round_info(self, x, t: float) -> dict:
        """FSC-0124: what stands under the player: ``x`` = the recording or the clip, ``t`` = the start of its round. Read from what
        is loaded already; the events come from the player, which has them for its strip."""
        j = self._joined()
        rnd = next((r for r in j.rounds if r.t == t), None) if t else None
        m = j.off.get(id(rnd)) if rnd is not None else None
        role, killer = self._who_played(x, rnd)
        clip = isinstance(x, recindex.Clip)
        rows = [(_("Ergebnis"), self._official_result(m, rnd) if rnd is not None else "")]
        extra = [_("Custom Game") if rnd is not None and rnd.custom else "", _("Farming") if x.farming else ""]
        if role == "killer":
            rows.append((_("Killer") if killer else _("Rolle"), " · ".join(b for b in (
                killer_label(killer) if killer else self._role_name(role), *extra) if b)))
        else:
            who = m.character if m is not None and role == "survivor" else ""
            rows.append((_("Rolle"), " · ".join(b for b in (self._role_name(role), who, *extra) if b)))
            met = next((o.name for o in official.opponents([(rnd, m)]) if o.role == "killer"), "") if who or m is not None else ""
            rows.append((_("Killer"), killer_label(self._killer_of(met)) if met else ""))
        place = self.catalog.maps.get(x.map_id)
        realm = getattr(place, "realm_title", "") or ""
        rows.append((_("Map"), " · ".join(b for b in (map_shown(x.label) if place is not None or not clip else "", realm) if b)))
        seconds = x.seconds if clip else rnd.seconds if rnd is not None and rnd.seconds > 0 else max(0.0, x.end - x.t)
        rows.append((_("Dauer"), fmt_duration(seconds) if seconds > 0 else ""))
        rows += roundreport.facts(rnd, m)
        rows.append((_("Notiz"), mapnotes.get(self.settings.get("map_notes"), x.map_id).replace("\n", " · ")))
        rows += [(_("Grösse"), fmt_bytes(x.size) if x.size > 0 else ""),
                 (_("Datum"), time.strftime("%d.%m.%Y %H:%M", time.localtime(x.t)))]
        return {"head": _("Clip") if clip else _("Runde"), "rows": [(a, b) for a, b in rows if b and b not in ("–", "?")], "role": role}

    def _rec_facts(self, r) -> dict:
        """What the player says about its round and can do with it."""
        iid = next((i for i, x in self._rec_rows.items() if x is r), None)
        role = self.rec_table.item(iid, "values")[2] if iid is not None else ""
        sub = " · ".join(b for b in (time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), role) if b and b != "–")
        can = self._rec_uploadable(r)
        return {"title": map_shown(r.label) or "–", "sub": sub, "keep": bool(r.keep), "can_youtube": can,
                "youtube_why": "" if can else self._yt_why(r.file, r.yt, recroots.place_of(r)),
                "part": bool(self.settings.get("player_part", True)), "volume": int(self.settings.get("player_volume", 100)),
                "on_keep": self._rec_keep, "on_menu": lambda: self._context_menu(self._rec_menu_items(), None, self._rec_menu_act),
                "on_youtube": self._rec_youtube, "info": self._round_info(r, r.t)}

    def _rec_buttons(self):
        r, n, tiles = self._rec_selected(), len(self._recs_selected()), self._recs_as_tiles()
        state = "normal" if r is not None else "disabled"
        for b in (self.rec_play_btn, self.rec_show_btn, self.rec_keep_btn, self.rec_delete_btn, self.rec_clip_btn):
            b.configure(state=state)
        self.rec_keep_btn.configure(text=_("Nicht mehr behalten") if r is not None and r.keep else _("Behalten"))
        self.rec_yt_btn.configure(state="normal" if r is not None and self._rec_uploadable(r) else "disabled")
        self.rec_many_var.set(_("{n} Aufnahmen markiert", n=n) if n > 1 else "")
        self.rec_delete_btn.configure(text=self._delete_words("rec", n) if n > 1 else _("Aufnahme löschen"))
        self._rec_filter_marks()
        marks = r is not None and bool(r.marks) and n == 1         # 1.57.131
        if marks and not self.rec_marks_btn.winfo_manager():
            self.rec_marks_btn.pack(side="left", padx=(6, 0))
        elif not marks and self.rec_marks_btn.winfo_manager():
            self.rec_marks_btn.pack_forget()
        self.rec_marks_btn.configure(state="disabled" if getattr(self, "_mark_job", None) is not None else "normal")
        self._montage_button(self.rec_montage_btn, n)
        # 1.57.94: a clicked tile plays above the tiles, as the clips do (1.57.93); several marked: no player
        one = r if n == 1 else None
        self._rec_preview_follow(one if tiles else r)
        self._sel_row("rec", r is not None, n, tiles)
        for w in self._previews() if one is not None and tiles else ():
            if getattr(w, "round_key", None) == self._rec_key(r):
                w.set_facts(self._rec_facts(r))
        if r is None:
            self.rec_marks_var.set("")
        elif r.marks:
            self.rec_marks_var.set(_("Marken: {list}", list=" · ".join(fmt_duration(m) for m in r.marks)))
        else:
            self.rec_marks_var.set(_("Keine Marken – F8 während der Runde setzt eine."))

    @staticmethod
    def _montage_button(btn, n: int):
        """1.23: „Als Montage öffnen …“ beside the buttons while two or more rows are marked."""
        if n > 1 and not btn.winfo_manager():
            btn.pack(side="left", padx=(6, 0))
        elif n <= 1 and btn.winfo_manager():
            btn.pack_forget()

    @staticmethod
    def _sel_buttons(row, hint, marked: bool):
        """1.11.14: the buttons of a marked row, or the hint line while none is marked."""
        if marked and not row.winfo_manager():
            hint.pack_forget()
            row.pack(side="left")
        elif not marked and row.winfo_manager():
            row.pack_forget()
            hint.pack(side="left")

    def _rec_menu_items(self):
        """1.8.10: right click on a recording – the buttons above the table, without looking for them."""
        r = self._rec_selected()
        if r is None:
            return []
        if (n := len(self._recs_selected())) > 1:                               # 1.22
            return [("montage", _("Als Montage öffnen …"), True), None, ("delete", self._delete_words("rec", n), True)]
        items = [("play", _("Abspielen"), True), ("clip", _("Clip bearbeiten …"), True),
                 ("explorer", _("Im Explorer zeigen"), True), ("copy", _("Datei kopieren (zum Einfügen)"), True), None,
                 ("keep", _("Behalten"), True, bool(r.keep)), ("farming", _("Farming-Runde"), True, bool(r.farming)),
                 None]
        if getattr(self, "_mark_job", None) is not None:    # one at a time; the running one can be stopped here
            items += [("marks_cancel", _("Marken-Clips abbrechen"), True), None]
        elif r.marks:
            items += [("marks_clips", _("Marken als einzelne Clips speichern"), True), None]
        items += self._yt_menu(r.file, r.yt, self._rec_uploadable(r), self._rec_uploadable(r, again=True), recroots.place_of(r))
        return items + [("delete", _("Aufnahme löschen"), True)]

    def _rec_menu_act(self, ident):
        r = self._rec_selected()
        act = {"play": self._rec_play, "clip": self._rec_clip, "explorer": self._rec_explorer,
               "montage": self._recs_montage,
               "copy": self._rec_copy, "keep": self._rec_keep, "farming": self._rec_farming,
               "delete": self._rec_delete, "youtube": self._rec_youtube,
               "yt_again": self._rec_youtube_again,
               "yt_cancel": lambda: self._yt_dequeue(r.file, recroots.place_of(r)) if r is not None else None,
               "marks_clips": self._rec_marks_clips, "marks_cancel": self._rec_marks_cancel,
               "yt_link": lambda: self._yt_copy_link(r.yt) if r is not None and r.yt else None,
               "yt_open": lambda: self._yt_open_link(r.yt) if r is not None and r.yt else None}.get(ident)
        if act is not None:
            act()

    def _rec_uploadable(self, r, again=False) -> bool:
        at = recroots.place_of(r)
        return self._yt_ready() and bool(r.yt) is again and self._yt_key(r.file, at) not in self._yt_queued and not self._yt_linking(r.file, at)

    def _rec_youtube(self):
        """1.10: the marked recording into the upload queue (rounds only on request, never by themselves)."""
        r = self._rec_selected()
        if r is None or not self._rec_uploadable(r):
            return
        text = self._yt_round_text(r.end - r.t, r.size)
        if text:
            self._yt_ask_round(r.file, text, lambda: self._rec_uploadable(r) and self._rec_enqueue(r, hide=True),
                               recroots.place_of(r))
        else:
            self._rec_enqueue(r)

    def _rec_youtube_again(self, r=None, ident="", hide=False):
        """FSC-0057: as _clip_youtube_again, for a recording. ``hide`` (FSC-0126): he said yes to hidden names."""
        r = r or self._rec_selected()
        if r is None or not self._rec_uploadable(r, again=True):
            return
        if ident:
            self._rec_enqueue(r, ident, hide)
        else:
            covered = self._yt_round_text(r.end - r.t, r.size)
            self._yt_ask_again(r.file, lambda ident: self._rec_youtube_again(r, ident, bool(covered)), covered, recroots.place_of(r))

    def _rec_enqueue(self, r, ident="", hide=False):
        self._yt_enqueue("round", r.file, r.label, r.role, r.killer, r.t, r.end - r.t if r.end > r.t else 0.0,
                         tracks=obsrec.round_tracks(r.extra), ident=ident, hide=hide, at=recroots.place_of(r))
        self._rec_buttons()

    @staticmethod
    def _rec_key(r) -> tuple:
        """Which recording it is: two may share a start (1.57.174), and in two folders the name too (FSC-0132)."""
        place = recroots.place_of(r)
        return (r.t, r.file, place) if place else (r.t, r.file)

    def _rec_path(self, r):
        return recroots.path_of(r, self.recorder.folder())

    # ============================================================ actions
    def _rec_asleep(self, r, again) -> bool:
        """FSC-0132: True = ``r`` is in another folder: ``again()`` once its drive is awake. This thread never waits for that."""
        place = recroots.place_of(r)
        if place:
            self.recorder.ask_there(place, lambda: None, lambda _none: again())
        return bool(place)

    def _rec_play(self, r=None):
        """``r``: that one, its drive is awake."""
        awake, r = r is not None, r or self._rec_selected()
        path = self._rec_path(r) if r is not None else None
        if path is None or not awake and self._rec_asleep(r, lambda: self._rec_play(r)):
            return
        if not os.path.exists(path):
            self._log(Told(_("Aufnahme fehlt: {file}", file=r.file), r.file), "Fehler")
            return
        if not path.lower().endswith(obsrec.VIDEO_EXTS):     # 1.38.21 (audit SEC-5): the index is user-writable –
            self._log(Told(_("Keine Videodatei: {file}", file=r.file), r.file), "Fehler")   # "Abspielen" runs videos only
            return
        self._open(path)

    def _rec_explorer(self):
        r = self._rec_selected()
        path = self._rec_path(r) if r is not None else None
        if path is None:
            return
        if not IS_WIN:
            self._log(Told(_("Öffnen nur unter Windows: {path}", path=path), path), "System")
            return
        try:
            show_in_explorer(path)
        except OSError as e:
            self._log(Told(_("Kann {path} nicht öffnen: {error}", path=path, error=e), path, e), "Fehler")

    def _rec_open_folder(self):
        folder = self.recorder.folder()
        if folder:
            self._open(folder)
        else:
            self._log(_("Aufnahme-Laufwerk nicht angeschlossen."), "Fehler")

    def _rec_keep(self):
        r = self._rec_selected()
        if r is not None:
            self.recorder.set_keep(r.t, not r.keep, r.file, **recroots.which(r))

    def _rec_copy(self, r=None):
        """``r``: that one, its drive is awake."""
        awake, r = r is not None, r or self._rec_selected()
        if r is not None and (awake or not self._rec_asleep(r, lambda: self._rec_copy(r))):
            self._copy_file(self._rec_path(r), r.file)

    def _rec_farming(self):
        """1.8.60: the round of the recording as a farming round (or not) – the same as in Statistik → Letzte
        Runden: the statistics and the recording's folder follow."""
        r = self._rec_selected()
        if r is not None:
            self._stats_toggle_farming([r.t], file=r.file, **recroots.which(r))
            self._rec_dirty = True

    def _rec_delete(self, asked=None):
        """``asked`` as in _clip_delete."""
        if asked is None:
            if len(many := self._recs_selected()) > 1:
                self._delete_many("rec", many)
                return
            r = self._rec_selected()
            if r is None:
                return
            place = recroots.place_of(r)
            if place:                                    # FSC-0132: its drive may sleep
                self.recorder.ask_there(place, lambda: self.recorder.meant(r.file, place), lambda now: self._rec_delete((r, now)))
                return
            asked = r, self.recorder.meant(r.file)
        r, meant = asked
        if not self._ask(_("Aufnahme löschen"), _("{file} von der Platte löschen?", file=r.file), lambda: self._rec_delete(asked),
                         ok_text=_("Löschen"), danger=True):
            return
        self._rec_protect()                              # (as in _clip_delete)
        self._rec_let_go("rec", [r])
        self.recorder.delete(r.t, r.file, meant, **recroots.which(r))

    def _rec_clip(self, at=None, seen=None, r=None, awake=False):
        """1.5.1: the clip editor for the marked recording (its own top-level window; several may be open).
        ``at`` (1.8.8) = (start, end, position) taken over from the compact preview ``seen`` of recording ``r`` (_clip_edit).
        ``awake``: its drive is."""
        r = r or self._rec_selected()
        if not awake and r is not None and self._rec_asleep(r, lambda: self._rec_clip(at, seen, r, True)):
            return
        path = self._rec_editable(r) if not awake or seen is None or not seen._closed else None      # else another one is marked by now
        if path is None:
            return
        win = self._editor_for(path) or self._clip_window(r, path, seen=seen)
        if win is None:
            return
        if at is not None and win.info.ok:
            win.take_over(*at, **self._seen_over(seen))
        self._editor_show(win)

    # ---- "Aufnahmen nachtragen …": videos in the folder that no index entry names
    def _rec_adopt_find(self):
        """The click: the recorder thread lists them (event ``unindexed`` → _rec_unindexed) – nothing is read on
        this thread, nothing is written before the confirmation."""
        if not (self.settings.get("rec_on", False) or self.settings.get("rec_folder")):
            self._inform(_("Aufnahmen nachtragen"), _("Noch kein Aufnahmeordner gewählt."))
            return
        self.recorder.find_unindexed()

    def _rec_unindexed(self, d):
        files = [tuple(f) for f in d.get("files") or ()]
        title = _("Aufnahmen nachtragen")
        if d.get("folder") is None:
            self._inform(title, _("Aufnahme-Laufwerk nicht angeschlossen."))
            return
        if d.get("busy") or (self._obs_state or {}).get("recording"):
            self._inform(title, _("Während einer Aufnahme wird nichts nachgetragen – sie wird gerade in den Aufnahmeordner "
                                  "geschrieben.") if obsrec.by_itself(self.recorder) else
                         _("Während einer Aufnahme wird nichts nachgetragen – OBS schreibt gerade in den Aufnahmeordner."))
            return
        if not files:
            self._inform(title, _("Keine Videos ohne Eintrag gefunden (gesucht: Aufnahmeordner und „Farming“, "
                                  "geschrieben in den letzten {days} Tagen).",
                                  days=int(obsrec.UNINDEXED_MAX_AGE_S // 86400)))
            return
        self._rec_adopt_offer = files
        self._rec_adopt_confirm()

    def _rec_adopt_confirm(self):
        files = getattr(self, "_rec_adopt_offer", None) or []
        if not files:
            return
        names = [f[0] for f in files]
        listed = "\n".join("• " + n for n in names[:8]) + ("\n…" if len(names) > 8 else "")
        text = _("{n} Videos ({size}) im Aufnahmeordner stehen in keiner Aufnahme:\n{list}\n\nAls Aufnahmen ohne Map "
                 "in die Liste übernehmen? Die Dateien werden nicht umbenannt, und Fog Scout räumt sie nie von selbst auf "
                 "(weder bei Platzmangel noch nach den Farming-Tagen) – löschen kannst nur du sie, auf der Seite "
                 "Aufnahmen.", n=len(names), size=fmt_bytes(sum(f[1] for f in files)), list=listed)
        if not self._ask(_("Aufnahmen nachtragen"), text, self._rec_adopt_confirm, ok_text=_("Nachtragen")):
            return
        self._rec_adopt_offer = None
        self.recorder.adopt([(f[0], f[3]) if len(f) > 3 else f[0] for f in files])        # FSC-0132: with its folder

    # ---- "Marken als einzelne Clips speichern": one copy-mode cut per F8 mark, in a thread
    def _rec_marks_clips(self, r=None):
        """``r``: that one, its drive is awake."""
        awake, r = r is not None, r or self._rec_selected()
        if r is None or not r.marks or getattr(self, "_mark_job", None) is not None \
                or not awake and recroots.place_of(r) and self._rec_asleep(r, lambda: self._rec_marks_clips(r)):
            return
        path = self._rec_editable(r)
        folder = self.recorder.folder()
        if path is None or not folder:
            return
        from . import clipedit
        clip_s = int(self.settings.get("rec_clip_s", 0) or obsrec.DEFAULT_CLIP_S)
        cdir = obsrec.clips_dir(folder)
        choice, mask = obsrec.clip_choice(self.settings), obsrec.round_tracks(r.extra)       # FSC-0143: the sound of every clip
        cancel = self._mark_job = threading.Event()
        self._mark_path = path
        if self._rec_protect(path):                        # FSC-0087: now, not at the next tick – and too late
            self._mark_job = None
            self._too_late(path)
            return
        from .qt_clip import running_saves
        self.rec_marks_btn.configure(state="disabled")                     # 1.57.131: one job at a time
        # 1.57.136: no total yet – the clips are the marks' stretches (clipedit.mark_spans), which can be fewer
        self.rec_job_var.set(_("Marken-Clips werden vorbereitet …"))
        if not self.rec_job_cancel_btn.winfo_manager():
            self.rec_job_cancel_btn.pack(side="left", padx=(8, 0))

        def progress(done, total):
            self.events.put(("call", self._rec_marks_progress, (done, total)))

        def run(out=None, away=False):
            keys, said = {}, {}
            try:
                info = clipedit.probe(path)
                sound, said = obsrec.chosen_sound(info.audio_tracks if info.ok else -1, choice, mask)
                spans = clipedit.mark_spans(r.marks, clip_s, info.duration if info.ok else 0.0)
                res = clipedit.cut_marks(path, spans, out or cdir, cancel=cancel, progress=progress,
                                         taken=running_saves, keys=keys, sound=sound)
            except Exception as e:                    # an answer, never a dead thread with the job still "running"
                log.exception("Marken-Clips")
                res = e
            self.events.put(("call", self._rec_marks_done, (r, res, cancel.is_set(), keys, away, said)))

        def begin(*there):
            threading.Thread(target=run, args=there, daemon=True, name="mark-clips").start()
        if not self.recorder.clip_folder(lambda out: begin(out, not out)):                 # FSC-0133
            begin()

    def _rec_marks_progress(self, done, total):
        if getattr(self, "_mark_job", None) is not None:
            self.rec_job_var.set(_("Marken-Clips: {done} von {total} …", done=done, total=total))

    def _rec_marks_cancel(self):
        job = getattr(self, "_mark_job", None)
        if job is not None:
            job.set()
            self.rec_job_var.set(_("Marken-Clips werden abgebrochen …"))

    def _rec_marks_done(self, r, res, cancelled, keys, away=False, sound=None):
        """``sound``: what the entries of the clips say of it (obsrec.chosen_sound)."""
        self._mark_job = None
        self.rec_marks_btn.configure(state="normal")
        if self.rec_job_cancel_btn.winfo_manager():
            self.rec_job_cancel_btn.pack_forget()
        if isinstance(res, Exception):
            text = _("Marken-Clips fehlgeschlagen: {error}", error=res)
            self.rec_job_var.set(text)
            self._log(Told(text, res), "Fehler")
            return
        made = [x for x in res if x[3] == "made"]
        for out, start, end, _state, _err in made:             # into the clips index through the recorder thread
            self.recorder.add_clip(key=keys[out], kind="clip", source=r.t, map_id=r.map_id,
                                   label=r.label, role=r.role, killer=r.killer, farming=r.farming,
                                   seconds=round(end - start, 1), **(sound or {}))
        failed = [x for x in res if x[3] == "failed"]
        for out, _start, _end, _state, err in failed:
            log.info("Marken-Clip nicht geschnitten: %s", unnamed(err, (out, os.path.basename(out), os.path.basename(r.file))))
        text = _("Marken-Clips: {made} gespeichert, {there} schon vorhanden, {failed} fehlgeschlagen.",
                 made=len(made), there=sum(1 for x in res if x[3] == "there"), failed=len(failed))
        if cancelled:
            text += " " + _("Abgebrochen.")
        if away and made:
            text += " " + _("Das Clip-Laufwerk ist nicht angeschlossen. Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.")
        if made and (sound or {}).get("quiet"):
            text += " " + (_("Sie sind stumm: Keine der für Clips gewählten Tonquellen gibt es in dieser Aufnahme einzeln.") if "own" in sound else
                           _("Sie sind stumm, weil sich der für Clips gewählte Ton nicht sicher trennen lässt – im Editor lässt er "
                             "sich zurückholen."))
        self.rec_job_var.set(text)
        self._log(text, "Fehler" if failed else "System")
        self._rec_dirty = True

    def _editors(self) -> list:
        """1.18.1: the big editor windows open now."""
        self._clip_windows_prune()
        out = []
        for w in self._clip_windows:
            try:
                if not getattr(w, "compact", True) and not w._closed:
                    out.append(w)
            except RuntimeError:
                continue
        return out

    def _editors_secure(self, flush: bool = True) -> bool:
        """1.18.1 (plan 4.7, quit phase 1): every editor hands over its state (with the view, ``flush``), every
        unconfirmed state gets a local copy too; True once nothing is unsaved anywhere – the program may end then."""
        ps = sys.modules.get(__package__ + ".projectsave")
        if ps is None or not ps._REGISTRY:                       # no editor was ever opened
            return True
        reg = ps._REGISTRY[0]
        if flush:
            for w in self._editors():
                try:
                    w.project_flush()
                    w._closing_asked = True                      # closing at quit asks nothing (it is secured)
                except Exception:
                    log.exception("Editor sichern")
            reg.secure_all()
        if reg.unsecured() or reg.rescuing():
            return False
        return not any(w.project_unsecured() for w in self._editors())      # 1.57.173: Autosave off, no local copy

    def _quit_phase1(self, then) -> bool:
        """True when quitting/updating may go on now; else the states are secured first and ``then`` runs again
        once they are (or the user chose to go on without them)."""
        if getattr(self, "_secure_force", False) or self._editors_secure(flush=getattr(self, "_secure_job", None) is None):
            editors_asked(self, False)
            return True
        self._secure_then = then
        if getattr(self, "_secure_job", None) is None:
            self._secure_since = time.monotonic()
            self._secure_noted = False
            self._secure_job = self.root.after(SECURE_POLL_MS, self._secure_poll)
        DEFERRED.add(self)
        return False

    def _secure_drop(self):
        """1.57.110: a waiting quit/update is dropped (a test ended with it – its timer must not quit later, in the
        middle of another test: it stopped that test's clip save, CI)."""
        job, self._secure_job, self._secure_then = getattr(self, "_secure_job", None), None, None
        if job is not None:
            self.root.after_cancel(job)
        DEFERRED.discard(self)

    def _secure_poll(self):
        self._secure_job = None
        if self._editors_secure(flush=False):
            DEFERRED.discard(self)
            then, self._secure_then = self._secure_then, None
            editors_asked(self, False)               # a round may have begun meanwhile: ``then`` goes no further
            if then is not None:
                then()
            return
        waited = time.monotonic() - self._secure_since
        if waited >= SECURE_ASK_S:
            self._secure_give_up()
            return
        if waited >= SECURE_NOTE_S and not self._secure_noted:
            self._secure_noted = True
            self._log(_("Editor-Projekte werden noch gesichert …"), "System")
        self._secure_job = self.root.after(SECURE_POLL_MS, self._secure_poll)

    def _secure_give_up(self):
        """Nothing secured after SECURE_ASK_S (the disk hangs, the data folder is gone): the user decides. OK = end
        without those states, Cancel = keep running (quitting again tries again)."""
        if not self._ask(_("Editor-Projekte nicht gesichert"),
                         _("Mindestens ein Editor-Stand ist weder im Projekt noch lokal gesichert (Speichern hängt "
                           "oder der Ordner ist nicht erreichbar). Trotzdem beenden? Die ungesicherten Änderungen "
                           "gehen dann verloren."), self._secure_give_up,
                         ok_text=_("Trotzdem beenden"), danger=True):
            editors_asked(self, False)                   # 1.57.173: running on – closing an editor asks again
            return
        DEFERRED.discard(self)
        then, self._secure_then = self._secure_then, None
        editors_asked(self, False)
        if then is None:
            return
        self._secure_force = True
        try:
            then()
        finally:                                          # 1.57.174 (audit): this once – the update that did not start
            self._secure_force = bool(self._quitting)     # left it on, and the next quit saved nothing and asked nothing

    def _hasher_tick(self):
        """1.18.1: the full hash of a recording waits while a round is played (no disk load next to OBS)."""
        fh = sys.modules.get(__package__ + ".filehash")
        if fh is not None and fh._HASHER:
            fh._HASHER[0].set_paused(self._round_running())

    def _editor_for(self, path):
        """1.18.1: the big editor already open on ``path`` – a second one would hold the same project (one window
        per project; a hand-over then asks there, F1)."""
        key = os.path.normcase(os.path.abspath(path))
        self._clip_windows_prune()
        for w in self._clip_windows:
            try:
                if not getattr(w, "compact", True) and not w._closed and not getattr(w, "_montage", False) \
                        and os.path.normcase(os.path.abspath(w.path)) == key:
                    return w
            except RuntimeError:
                continue
        return None

    def _montage_window(self, project_file):
        """1.22: the montage window already open on ``project_file``."""
        key = os.path.normcase(os.path.abspath(project_file))
        self._clip_windows_prune()
        for w in self._clip_windows:
            try:
                slot = getattr(w, "_slot", None)
                mine = getattr(w, "_montage_file", None) or (slot.path if slot is not None else "")
                if getattr(w, "_montage", False) and not w._closed and mine \
                        and os.path.normcase(os.path.abspath(mine)) == key:
                    return w
            except RuntimeError:
                continue
        return None

    def _editor_show(self, win, replacing=None):
        """An editor window goes up (1.16: ``replacing`` = the editor it takes the place of – same geometry, that
        one closes)."""
        if replacing is win:
            replacing = None
        self._rec_preview_stop()        # 1.57.167: the player above the tiles stops – not two players on one file
        for w in self._editors():       # FSC-0094: a clip was opened – that goes before an introduction
            w.tour_stop()
        if replacing is not None:
            try:
                win.setGeometry(replacing.geometry())
                maxed = replacing.isMaximized()
            except RuntimeError:
                maxed = False
            replacing.close()
            if maxed:
                win.showMaximized()
        self._clip_windows_prune()
        if win not in self._clip_windows:
            self._clip_windows.append(win)
        if win.isMinimized():
            win.showNormal()
        win.show()
        win.raise_()
        win.activateWindow()

    def _media_items(self) -> list:
        """1.16: the editor's library – every recording and every video clip of the recordings folder. FSC-0132: and the farming rounds."""
        from .medialib import MediaItem
        folder = self.recorder.folder()
        out = []
        recs = self._rec_index(folder)[0]
        by_t = {r.t: r for r in self._joined().rounds}
        for r in recs:
            path = self._rec_path(r)
            if not path:
                continue
            seconds = max(0.0, (r.end - r.t) if r.end else 0.0) + max(0.0, r.pre_s or 0.0)
            rnd = by_t.get(r.t)
            who = self._rec_role(r, rnd)
            name = (map_shown(r.label) or os.path.splitext(r.file)[0]) + (f" · {who}" if who and who != "–" else "")
            out.append(MediaItem(path, name, "round", r.t, seconds, r.size, list(r.marks or ()),
                                 (r.extra or {}).get("sources"), r.label, *self._who_played(r, rnd), r.t))
        for c in recroots.all_clips(obsrec.list_clips(obsrec.clips_dir(folder), recs) if folder else [], self._clips_there()):
            path = self._clip_path(c, folder)
            if not path or c.kind == "still" or os.path.splitext(c.file)[1].lower() == ".gif":
                continue
            out.append(MediaItem(path, os.path.splitext(c.file)[0], "clip", c.t, c.seconds,
                                 c.size, [], None, c.label, *self._who_played(c, by_t.get(c.source)), c.source))
        if folder:
            out += montage_items(os.path.join(obsrec.clips_dir(folder), project.MONTAGE_DIR))       # 1.22
        return out

    def _editor_open(self, item, replacing=None, awake=False):
        """1.16: a row of the editor's library (double click, drop on the timeline): that recording, clip or
        imported file in an editor – in place of ``replacing`` when given. ``awake``: its drive is."""
        folder = self.recorder.folder()
        recs = self._rec_index(folder)[0]
        r = c = None
        if item.kind == "round":                                 # FSC-0132: with one start in two folders the one of this file
            r = max((x for x in recs if x.t == item.round_t), key=lambda x: recroots.path_of(x, folder) == item.path, default=None)
        elif item.kind == "clip":                                # CR-012: no recordings folder (OBS off): no lookup
            c = next((x for x in (obsrec.list_clips(obsrec.clips_dir(folder), recs) if folder else []) + self._clips_there() if
                      os.path.normcase(self._clip_path(x, folder) or "") == os.path.normcase(item.path)), None)
            r = clip_round(c, recs) if c is not None else None
        if item.kind == "montage":                                 # 1.22: a montage project
            self._montage_open(item.path, replacing)
            return
        one = c if item.kind == "clip" else r
        if not awake and recroots.place_of(one) and self._rec_asleep(one, lambda: self._editor_open(item, self._still_new(replacing), True)):
            return
        if r is None:                                              # an imported file: no round behind it
            r = SimpleNamespace(t=0.0, marks=list(item.marks or ()), extra={}, map_id="", label=item.name, role="",
                                killer="", farming=False)
        if not os.path.exists(item.path) or obsrec.ffmpeg_exe() is None:
            self._log(Told(_("Aufnahme fehlt: {file}", file=os.path.basename(item.path)), os.path.basename(item.path)), "Fehler")
            return
        found = self._editor_for(item.path)
        if found is not None:                                      # open already: that window comes up …
            if replacing is not None and replacing is not found:
                replacing.close()                                  # … and the pristine one goes as it would have
            self._editor_show(found)
            return
        win = self._clip_window(r, item.path)
        if win is not None:
            self._editor_show(win, replacing)

    @staticmethod
    def _still_new(win):
        """FSC-0132: ``win``, which another one was to replace, unless it was closed or worked in while a drive woke up."""
        return win if win is not None and not win._closed and win.pristine() else None

    def _montage_open(self, project_file, replacing=None, awake=False):
        found = self._montage_window(project_file)
        if found is not None:
            if replacing is not None and replacing is not found:
                replacing.close()
            self._editor_show(found)
            return
        try:
            with open(project_file, encoding="utf-8") as fh:
                data = json.load(fh)
            srcs = project.montage_sources(data)
        except (OSError, ValueError):
            srcs = []
        moved, names = {}, {os.path.basename(p) for p in srcs}
        places = set() if awake else {recroots.place_of(r) for r in self._rec_index(self.recorder.folder())[0] + self._clips_there()
                                      if recroots.place_of(r) and os.path.basename(r.file) in names}
        if places:                                               # FSC-0132: one may be there, once its drive is awake
            self.recorder.wake_there(places, lambda: self._montage_open(project_file, self._still_new(replacing), True))
            return
        if any(not os.path.exists(p) for p in srcs):             # FSC-0132
            folder = self.recorder.folder()
            moved = recroots.moved(srcs, data.get("source"), self._rec_index(folder)[0], folder, [self._clip_path(c, folder) for c in self._clips_there()])
            srcs = [moved.get(p, p) for p in srcs]
        if not srcs or not os.path.exists(srcs[0]) or obsrec.ffmpeg_exe() is None:
            name = os.path.basename(srcs[0] if srcs else project_file)
            self._log(Told(_("Montage nicht zu öffnen – ihre erste Aufnahme fehlt: {file}", file=name), name), "Fehler")
            return
        r = SimpleNamespace(t=0.0, marks=[], extra={}, map_id="", label=os.path.basename(project_file), role="",
                            killer="", farming=False)
        win = self._clip_window(r, srcs[0], montage_file=project_file, montage_moved=moved, others=srcs[1:])
        if win is not None:
            self._editor_show(win, replacing)

    def _rec_editable(self, r, quiet=False):
        """The path of recording ``r`` if a clip can be made of it, else None (logged unless ``quiet``: it was only marked, and FSC-0132
        then no other drive is asked)."""
        path = self._rec_path(r) if r is not None else None
        if path is None:
            return None
        if not (recroots.is_there(r, self.recorder.folder()) if quiet else os.path.exists(path)):
            if not quiet:
                self._log(Told(_("Aufnahme fehlt: {file}", file=r.file), r.file), "Fehler")
            return None
        if obsrec.ffmpeg_exe() is None:
            if not quiet:
                self._log(_("ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; "
                            "bis dahin bleibt der Vorlauf eine eigene Datei."), "Fehler")
            return None
        return path

    def _boxes_kept(self) -> list:
        from .keptboxes import remembered
        return remembered(self.settings.get("clip_censor_boxes"), self.settings.get("clip_censor_formats"))

    @staticmethod
    def _seen_over(seen) -> dict:
        """FSC-0080: what an editor goes on with from the preview ``seen``, also one that is open already."""
        return {} if seen is None else {"sound": seen.sound_over(), "boxes": seen.boxes_over()}

    def _too_late(self, path):
        """FSC-0087: ``path`` is being deleted, and was not opened: it is in use no more, and he is told."""
        self._rec_protect()
        self._log(Told(_("Datei fehlt: {file}", file=os.path.basename(path)), os.path.basename(path)), "Fehler")

    def _clip_setting(self, key, value):
        """What an editor remembers. The switch for names counts at once for the uploads that wait, also while their thread rests."""
        yt = getattr(self, "youtube", None) if key == "clip_censor_on" else None
        if yt is not None:
            yt.latch()                                    # it may have been on until now
        self.settings.set(key, value)
        if yt is not None:
            yt.latch()

    def _clip_window(self, r, path, others=(), **extra):
        """The compact editor (``compact=True``, beside a table) or, 1.16, the full editor window
        (qt_editor.EditorWindow) for recording ``r`` at ``path``. ``others``: the other recordings of a montage. FSC-0087: None = one
        of them is being deleted (told)."""
        files = [path, *(p for p in others if isinstance(p, str) and p)]
        if self._rec_protect(*files):                            # FSC-0086: before it is open, not at the next tick
            self._too_late(path)
            return None
        from .clipedit import ANALYSIS_DIR, CLIPS_DIR
        kept, on = self._boxes_kept(), bool(self.settings.get("clip_censor_on", False))   # 1.7.2
        hide = {"censor_boxes": kept, "censor_on": on, "censor_style": str(self.settings.get("clip_censor_style", "pixel"))}
        if kept and all(map(self._names_hid, files)):            # the remembered boxes are for the picture of a game
            hide.update(censor_boxes=[], kept_known=kept)
        seen = extra.pop("seen", None)                          # FSC-0080: the compact editor it goes on from
        if seen is not None:
            hide = seen.hand_over(kept, on)
        if extra.pop("compact", False):
            from .qt_clip import ClipWindow as Window
        else:
            from .qt_editor import EditorWindow as Window
            extra.update(media=self._media_items, on_open=self._editor_open,
                         cache_dir=os.path.join(self.data_dir, "cache", "clipthumbs"),
                         models_dir=os.path.join(self.root_dir, "models"),               # 1.41.1: „Text finden“
                         layout=self.settings.get("editor_layout") or {},
                         autosave=bool(self.settings.get("editor_autosave", True)),     # 1.18.1
                         round_t=(getattr(r, "t", 0.0) or None))
        # one "Clips" for all – CR-012: without a recordings folder (OBS off, folder gone) the one beside the video
        folder = self.recorder.folder() or os.path.dirname(os.path.abspath(path))
        win = Window(path, r.marks, os.path.join(folder, CLIPS_DIR),
                     mode=str(self.settings.get("clip_mode", "copy")), sound=bool(self.settings.get("clip_sound", True)),
                         on_setting=self._clip_setting, log=self._log,
                         dark=bool(self.settings.get("dark_mode", True)),
                         qss=getattr(self.qt, "_qss", "") if self.qt is not None else "",
                         target_mb=int(self.settings.get("clip_target_mb", 10) or 10),
                         mix_on=self._mix_on_first(),                                             # 1.8.6
                         mix_vol=self.settings.get("clip_mix_vol") or {},
                         sources=(r.extra or {}).get("sources"),                            # 1.8.23
                         analysis_dir=os.path.join(self.data_dir, ANALYSIS_DIR),            # 1.55.8
                         encoding=encoders.from_settings(self.settings),                      # 1.15
                         sound_known=self._sound_known, **hide, **extra)                    # FSC-0021
        if getattr(win, "_looking", False):                                  # a montage file: until its sources name them
            win.wanted = files[1:]
        win.on_saved = lambda out: self._clip_saved(r, out, win)              # 1.8.13: into the clips list
        win.kept_now = self._boxes_kept                                       # FSC-0080: as it is at that moment
        win.purpose_now = lambda: self.settings.get("clip_purpose")
        win.mix_now = self.settings.get
        win.round_now = lambda: bool(self._hist)
        win.uploads_now = lambda: self._yt_takes_clips()
        win.moved_now, win.hid_now = self._names_moved, self._names_hid
        win.on_away = self._export_away
        win.out_now = lambda then: bool(recroots.farming(self.settings, recroots.CLIP_KEYS).place) and self.recorder.clip_folder(then)     # FSC-0133
        if obsrec.by_itself(self.recorder) and hasattr(win, "library"):         # FSC-0099
            win.library.empty.setText(_("Keine Aufnahmen – Runden und Clips erscheinen hier, „Importieren“ holt eine andere "
                                        "Videodatei."))
        if not getattr(win, "compact", True):                                 # FSC-0080: the previews of its recording
            win.colour_row.set_free(self.settings.get("clip_draw_colour"))
            self._tour_editor(win)                                            # FSC-0094
            win.previews_now = lambda: [w for w in self._previews() if os.path.normcase(os.path.abspath(w.path))
                                        == os.path.normcase(os.path.abspath(path))]
        if hasattr(win, "claude_key"):                                         # 1.27: „Mit Claude bearbeiten“
            win.claude_key = self._claude_editor_key
            win.claude_frame = lambda: bool(self.settings.get("claude_frame", False))   # 1.35: a still may go along
            win._claude_refresh()
            win.templates_from = lambda: self.settings.get("edit_templates") or []     # 1.44: cut templates
            win._templates_refresh()
        return win

    def _rec_preview_follow(self, r):
        """1.8.8: the compact editor beside the table follows the marked recording – a new one for another
        recording, hidden without one (or when the file is missing / ffmpeg is not there)."""
        if self.qt is None:
            return
        model, _how = self._rec_preview_place()
        host = self.qt.host(str(model))
        if host is None:
            return
        t = self._rec_key(r) if r is not None else None
        if t == self._rec_preview_t and (t is None or host.content is not None):
            at = self._rec_jump_take(r) if r is not None else None
            if at is not None:
                host.content.show_at(at, play=not self._hist and self._rec_on_display())
            return
        self._rec_preview_t = t
        job = getattr(self, "_rec_preview_job", None)
        if job is not None:
            self.root.after_cancel(job)
            self._rec_preview_job = None
        path = self._rec_editable(r, quiet=True) if r is not None else None
        self._no_player["rec"] = r is not None and path is None
        if path is None:
            self._rec_jump = None
            self._preview_put(host, None)
            model.pack_forget()
            return
        # 1.8.11: built a moment later – marking row after row (arrow keys, quick clicks) started ffmpeg for each
        # one in the window's thread and the marking lagged; now only the row that stays marked is loaded
        self._rec_preview_job = self.root.after(PREVIEW_DELAY_MS, lambda: self._rec_preview_build(host, r, path))

    def _rec_preview_build(self, host, r, path, info=None, seq=None):
        self._rec_preview_job = None
        if self._rec_preview_t != self._rec_key(r):
            return
        if info is None:
            self._probe_then("rec", path, lambda i, n: self._rec_preview_build(host, r, path, i, n))
            return
        if seq != self._probe_seq.get("rec"):
            return
        model, how = self._rec_preview_place()
        if self.qt.host(str(model)) is not host:               # the view changed while the file was read
            return
        tiles, at = self._recs_as_tiles(), self._rec_jump_take(r)
        self._rec_jump = None                                  # one for another recording is out of date by now
        win = self._clip_window(r, path, compact=True, parent=host,
                                on_expand=lambda s, e, p: self._rec_clip((s, e, p), win, r), info=info,
                                autoplay=(tiles or at is not None) and not self._hist and self._rec_on_display(),
                                player_only=tiles, start_at=at,
                                on_step=lambda d: self._tile_step("rec", d), on_close=lambda: self._tile_close("rec"),
                                facts=self._rec_facts(r) if tiles else None)
        if win is None:
            self._preview_put(host, None)
            model.pack_forget()
            return
        win.round_key = self._rec_key(r)
        self._preview_put(host, win)
        model.pack(**how)

    def _probe_then(self, kind, path, done):
        """1.12.3 (audit): ``ffmpeg -i`` for a preview in a thread – it ran in the window's thread on every marked
        row (a process start, seconds on a sleeping drive). ``done(info, seq)`` then runs in the window's thread;
        only the newest probe of a ``kind`` counts (``seq``)."""
        from .clipedit import probe
        seq = self._probe_seq[kind] = self._probe_seq.get(kind, 0) + 1
        self._rec_opening = {**getattr(self, "_rec_opening", {}), kind: path}      # FSC-0086: in use from here on
        self._rec_protect()

        def read(info, seq):
            try:
                done(info, seq)
            finally:
                if seq == self._probe_seq.get(kind):
                    self._rec_opening = {k: p for k, p in self._rec_opening.items() if k != kind}
                    self._rec_protect()

        def run():
            self.events.put(("call", read, (probe(path), seq)))
        threading.Thread(target=run, daemon=True, name="clip-probe").start()

    def _rec_preview_stop(self):
        """1.8.8: the recordings tab was left – the preview stops playing (1.11.4: the clips' preview too)."""
        for model in (getattr(self, "rec_host", None), getattr(self, "clip_host", None),
                      getattr(self, "clip_top_host", None), getattr(self, "rec_top_host", None)):
            host = self.qt.host(str(model)) if self.qt is not None and model is not None else None
            if host is not None and host.content is not None:
                host.content.stop()

    def _rec_changed(self, d):
        """Recorder → "changed" (keep / delete from this tab): re-read on the next tick, log the deletion."""
        self._rec_dirty = True
        if d.get("what") == "link":
            rel, video_id = str(d.get("file", "")), str(d.get("id", ""))
            # FSC-0071: first the entries on display – until they are read again they offered a first upload, unasked
            for x in ([] if not (d.get("here", True) or d.get("place")) else
                      [c for c in self._clip_rows.values() if self._clip_rel(c) == rel and recroots.place_of(c) == d.get("place", "")]
                      if d.get("item") == "clip"
                      else [r for r in self._rec_rows.values() if r.file == rel and recroots.place_of(r) == d.get("place", "")]):
                x.yt = video_id
            self.youtube.link_kept(rel, video_id)
        if d.get("what") == "farming" and d.get("old") and getattr(self, "youtube", None) is not None:
            self.youtube.moved(d["old"], str(d.get("file", "")), str(d.get("place", "")))       # its link may still be due
        if d.get("what") == "clip_delete":
            self._log(Told(_("Clip gelöscht: {file}", file=d.get("file", "")), d.get("file")), "System")
        if d.get("what") == "adopt":
            n = int(d.get("n") or 0)
            self._log(_("Aufnahmen nachgetragen: {n}", n=n) if n else
                      _("Nichts nachgetragen – die Dateien sind nicht mehr da oder schon in der Liste."), "System")
        if d.get("what") == "keep":
            self._log(Told(_("Aufnahme wird behalten: {file}", file=d.get("file", "")) if d.get("on")
                           else _("Aufnahme wird nicht mehr behalten: {file}", file=d.get("file", "")), d.get("file")), "System")


def clip_round(c, recs) -> SimpleNamespace:
    """1.8.60: what the clip editor needs of a round, for clip ``c``: the round it came from (``c.source``), its
    map/role/killer, the sources OBS had on their own tracks then (from the recording, if still in ``recs``).
    No marks – they count from the start of the recording, not of the clip."""
    rec = next((r for r in recs if c.source and r.t == c.source), None)
    return SimpleNamespace(t=c.source, marks=[], extra={"sources": (rec.extra or {}).get("sources")} if rec else {},
                           map_id=c.map_id, label=c.label, role=c.role, killer=c.killer, farming=c.farming)
