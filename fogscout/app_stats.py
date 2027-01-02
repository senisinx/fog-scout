"""Tab „Statistik“ and the round history (detected map -> detected end of the match).

Mixin of App (app.py) – the methods use App's attributes; split out of app.py unchanged."""
from __future__ import annotations

import collections
import datetime
import logging
import os
import threading
import time
import traceback
from types import SimpleNamespace

from . import builds, dashboard, history, launch, mapnotes, matchguide, official, overview, pace, recindex, records, regions, roundreport, roundresult, sysinfo
from . import scoreview
from . import uimodel as ui
from .capture import find_game_window, foreground_root, is_game_window
from .catalog import round_map as shown
from .diagnose import Told, last_line
from .i18n import N_, _
from .lobby import KILLERS, killer_label, resolve_killer
from .textnorm import fold, fold_any
from .textnorm import fmt_duration
from .dashboard import Tile, _bp
from .theme import DOT
from .trendchart import TrendChart
from .appconst import STATS_PERIODS   # noqa: F401 – 1.38.36: shared choices live in appconst

log = logging.getLogger("fogscout")

STATS_ROLES = [("all", N_("Alle Rollen")), ("killer", N_("Killer")), ("survivor", N_("Survivor")),
               ("custom", N_("Custom Games"))]      # 1.11.5: "Farming" left the list – a box hides farming rounds
BUILD_KINDS = {"perk": N_("Perk"), "addon": N_("Add-on"), "offering": N_("Opfergabe"), "power": N_("Kraft/Item")}
# 1.8.51: the stats page's mode ids as the user's matches showed them (others keep the page's name)
MODE_LABELS = {"Online": N_("Öffentlich"), "SeasonalEvent": N_("Event-Modus")}
BUILDS_KEPT = 6                  # 1.11.14: selections whose Builds rows are kept (_builds_rows)
def signed_duration(seconds: float) -> str:
    """"+01:12" / "−00:30" / "00:00": a difference of times with its sign (fmt_duration has none)."""
    s = round(seconds)
    return ("+" if s > 0 else "−" if s < 0 else "") + fmt_duration(abs(s))


LOAD_TO_BANNER_S = 300.0         # a loading time counts for the round whose banner comes at most this long after the match start
QUALITY_LABELS = (N_("keins"), N_("Bronze"), N_("Silber"), N_("Gold"), N_("Iri"))   # builds.QUALITIES, worst first
STATS_WAIT_GROUPS = [("weekday", N_("nach Wochentag")), ("hour", N_("nach Uhrzeit")), ("region", N_("nach Region"))]
# 1.8.76 (user review: thirteen sub-tabs in one row were not to be found): the parts of the statistics in four groups
# 1.12.7 (user: "Bloodpoints und Farming bei Sonstiges macht keinen Sinn"): Bloodpoints and Farming a group of their
# own, System (the PC during the rounds) beside maps, regions and waiting – no "Sonstiges" any more
STATS_ABOUT_FULL = N_("Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert. Kills, "
                      "Escapes und Bloodpoints laut stats.deadbydaylight.com, sobald eine Runde dort "
                      "zugeordnet ist.")
STATS_ABOUT_SHORT = N_("Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert.")
STATS_GROUPS = [("rounds", N_("Runden")), ("bp", N_("Bloodpoints & Farming")), ("foes", N_("Gegner & Builds")),
                ("maps", N_("Maps, Server & PC"))]
WEEKDAYS = [N_("Montag"), N_("Dienstag"), N_("Mittwoch"), N_("Donnerstag"), N_("Freitag"), N_("Samstag"),
            N_("Sonntag")]
STATS_CHIPS = ("region", "killer", "map", "mode", "farming")   # 1.57.99: filters shown as chips with × when set
STATS_RECENT = 8                            # rows of "Runden dieser Auswahl" on the first page
STATS_SYS_GROUPS = [("map", N_("nach Map")), ("hour", N_("nach Uhrzeit")), ("weekday", N_("nach Wochentag")),
                    ("killer", N_("nach Killer"))]
SYS_PEAK_ROWS = {"gpu_temp_max": (N_("GPU-Temperatur"), " °C"), "gpu_hot_max": (N_("Hotspot"), " °C"),
                 "gpu_mem_max": (N_("GPU-Speicher"), " °C"), "cpu_temp_max": (N_("CPU-Temperatur"), " °C"),
                 "gpu_power_max": (N_("GPU-Leistung"), " W"), "vram_used_max": (N_("VRAM"), " GB"),
                 "ram_used_max": (N_("RAM"), " GB"), "throttle_s": (N_("GPU gedrosselt"), ""),
                 "cpu_power_max": (N_("CPU-Leistung"), " W"), "cpu_throttle_s": (N_("CPU gedrosselt"), ""),
                 "fps_low": (N_("Niedrigstes FPS-Tief"), " FPS")}


def _bucket_label(b: float, unit: str) -> str:
    """1.38.49: the label of a chart bucket – "KW 45" per week, "06.11." per day, "21:00" per hour."""
    if unit == "week":
        return _("KW {n}", n=datetime.date.fromtimestamp(b).isocalendar()[1])
    return time.strftime("%H:00" if unit == "hour" else "%d.%m.", time.localtime(b))


def sys_tiles(avg) -> list:
    """Tiles of the System sub-tab from history.sys_average(): averages over the rounds, throttling."""
    n = avg["n"]
    rounds = _("über {n} Runden", n=n)
    out = []
    for key, title, unit in (("gpu_temp", N_("Ø GPU-Temperatur"), " °C"), ("cpu_temp", N_("Ø CPU-Temperatur"), " °C"),
                             ("gpu_load", N_("Ø GPU-Last"), " %"), ("gpu_power", N_("Ø GPU-Leistung"), " W"),
                             ("core_max", N_("Ø stärkster CPU-Kern"), " %"), ("cpu_power", N_("Ø CPU-Leistung"), " W"),
                             ("fps", N_("Ø FPS"), ""), ("fps_low", N_("Ø FPS-Tief"), "")):
        if key in avg:
            out.append(Tile(_(title), f"{avg[key]:.0f}{unit}", rounds,
                            frac=avg[key] / 100 if key in ("gpu_load", "core_max") else None))
    thr = avg["throttle_rounds"]
    out.append(Tile(_("GPU gedrosselt"), _("{n} von {total}", n=thr, total=n),
                    _("Runden, zusammen {time}", time=fmt_duration(avg["throttle_s"])) if thr else _("Runden"),
                    colour=DOT["warn"] if thr else None))
    if avg.get("cpu_known"):                         # only rounds with HWiNFO know whether the CPU throttled
        thr = avg["cpu_throttle_rounds"]
        out.append(Tile(_("CPU gedrosselt"), _("{n} von {total}", n=thr, total=avg["cpu_known"]),
                        _("Runden, zusammen {time}", time=fmt_duration(avg["cpu_throttle_s"])) if thr else _("Runden"),
                        colour=DOT["warn"] if thr else None))
    return out


RESULTS = {"escaped": N_("entkommen"), "dead": N_("tot"), "abandoned": N_("aufgegeben"), "gone": N_("verlassen")}


RECORD_MIN = 3        # rounds with official results on a map before the overlay shows the own record there
TREND_UNIT = {"day": "hour", "7d": "day", "30d": "day", "week": "day", "month": "day"}   # else: week
LAST_ROUNDS_STEP = 100                      # "Letzte Runden": rows shown, +100 per "Weitere" (1.2.16)


class StatsTab:
    # -------------------------------------------------------------- tab: statistics
    def _tab_stats(self):
        outer, f = self._scroll_tab()
        page = f
        f = self._stats_head = ui.Frame(page)    # FSC-0116: everything above the parts – the two links stand beside the
        f._dbdms_head = True                     # filters, in a narrow window beside "‹ Übersicht" (qt_layouts.HeadRows)
        f.pack(fill="x", pady=(0, 6))
        fr = self.stats_bar = ui.Frame(f)
        fr.pack(fill="x")
        links = self._stats_links = ui.Frame(f)
        links.pack(fill="x")
        # 1.11.14 (user picked "Filterzeile entschlacken"): period and role always, region/killer/map/mode/farming
        # behind "Filter ▾" (a second row, opened by itself while one of them is set) – eight controls in one row
        # broke into two rows on a 1400-px window
        more = ui.Frame(f)                       # the second row, packed after fr while open
        self.stats_more_row = more
        self._stats_more_open = False
        self._stats_periods = [(k, _(label)) for k, label in STATS_PERIODS]
        self.stats_period_var = ui.StringVar(value=self._stats_periods[0][1])
        cb = ui.Combobox(fr, textvariable=self.stats_period_var, values=[lbl for _k, lbl in self._stats_periods],
                          state="readonly", width=16)
        cb._dbdms_name = _("Zeitraum")  # 1.55.7: its accessible name (no label)
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        self._stats_roles = [(k, _(label)) for k, label in STATS_ROLES]
        self.stats_role_var = ui.StringVar(value=self._stats_roles[0][1])
        cb = ui.Combobox(fr, textvariable=self.stats_role_var, values=[lbl for _k, lbl in self._stats_roles],
                          state="readonly", width=13)
        cb._dbdms_name = _("Rolle")
        cb.pack(side="left", padx=(8, 0))
        cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        self.stats_filter_btn = ui.glyph(ui.Button(fr, text=_("Filter{count}", count=""),    # 1.24: drawn chevron
                                                   command=self._stats_more_toggle), "chevron_down")
        self.stats_filter_btn.pack(side="left", padx=(8, 0))
        self.stats_reset_btn = ui.Button(fr, text=_("Filter zurücksetzen"), command=self._stats_filters_reset)
        # 1.57.81 (user picked "sechs Seiten"): the calculator is no row of the navigation any more – from here
        ui.Button(links, text=_("Rechner"), command=lambda: self.qt is not None and self.qt.show_page("calc")).pack(
            side="left", padx=(0, 6))
        ui.glyph(ui.Button(links, text=_("Stats-Seite öffnen"),            # 1.24: opens the browser – says so
                           command=lambda: self._official_open(False)), "external").pack(side="left")
        self._stats_regions = [(None, _("Alle Regionen"))]
        self.stats_region_var = ui.StringVar(value=self._stats_regions[0][1])
        self.stats_region_cb = ui.Combobox(more, textvariable=self.stats_region_var, state="readonly", width=20,
                                            values=[lbl for _c, lbl in self._stats_regions])
        self.stats_region_cb._dbdms_name = _("Region")
        self.stats_region_cb.pack(side="left")
        self.stats_region_cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        self._stats_killers = [(None, _("Alle Killer"))]
        self.stats_killer_var = ui.StringVar(value=self._stats_killers[0][1])
        self.stats_killer_cb = ui.Combobox(more, textvariable=self.stats_killer_var, state="readonly", width=14,
                                            values=[lbl for _k, lbl in self._stats_killers])
        self.stats_killer_cb._dbdms_name = _("Killer")
        self.stats_killer_cb.pack(side="left", padx=(8, 0))
        self.stats_killer_cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        # 1.2.16: map filter – set by hand or by a click on the dashboard (map bar, heatmap cell)
        self._stats_maps_f = [(None, _("Alle Maps"))]
        self.stats_map_var = ui.StringVar(value=self._stats_maps_f[0][1])
        self.stats_map_cb = ui.Combobox(more, textvariable=self.stats_map_var, state="readonly", width=18,
                                         values=[lbl for _k, lbl in self._stats_maps_f])
        self.stats_map_cb._dbdms_name = _("Map")
        self.stats_map_cb.pack(side="left", padx=(8, 0))
        self.stats_map_cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        # 1.8.49: game mode as the stats page names it (userscript 3) – only shown once a mode is known
        self._stats_modes = [(None, _("Alle Modi"))]
        self.stats_mode_var = ui.StringVar(value=self._stats_modes[0][1])
        self.stats_mode_cb = ui.Combobox(more, textvariable=self.stats_mode_var, state="readonly", width=16,
                                          values=[lbl for _k, lbl in self._stats_modes])
        self.stats_mode_cb._dbdms_name = _("Spielmodus")
        self.stats_mode_cb.bind("<<ComboboxSelected>>", lambda e: self._stats_mode_pick())
        self._stats_mode_want = self.settings.get("stats_mode") or None      # 1.8.51: the pick is remembered
        self.stats_farming_box = self._farming_box(more)                                         # 1.11.5
        self.stats_farming_box.pack(side="left", padx=(8, 0))
        # 1.57.99 (user picked draft H "Klicken filtert alles"): every filter set behind "Filter ▾" – by hand or by
        # a click on a bar – as a chip with × in a row of its own; a click on the chip drops that filter
        self.stats_chips = ui.Frame(f)
        self.stats_chip_btns = {}
        for kind in STATS_CHIPS:
            self.stats_chip_btns[kind] = ui.glyph(ui.Button(self.stats_chips, text=kind,
                                                            command=lambda k=kind: self._stats_chip_drop(k)), "close")
            self.stats_chip_btns[kind].pack(side="left", padx=(0, 6))     # left of the row; hidden while unset
        self._stats_last_limit = LAST_ROUNDS_STEP
        self._stats_filter_key = None
        # one thing at a time: the dashboard and each table on a sub-tab of its own, filling the window's height
        # (1.58.1 – before, dashboard and buttons stood above the tables and left them a few rows). 1.8.76 (user
        # review: thirteen tabs in one row): four groups, each a notebook of its own with three or four parts
        # 1.11.14 (user picked "leere Zustände mit Handlung"): without any round a short note with the next step
        # instead of filters and thirteen empty tabs
        self.stats_empty = ui.Frame(page)
        ui.Label(self.stats_empty, text=_("Noch keine Runden gespeichert"), style="Big.TLabel").pack(anchor="w")
        ui.Label(self.stats_empty, text=_("Eine Runde zählt vom Map-Banner bis zum Rundenende (ab 1 Minute) und "
                                          "erscheint hier von selbst. Kills, Escapes und Bloodpoints kommen von der "
                                          "Stats-Seite – dafür einmal die Match-Daten einrichten."),
                 style="Dim.TLabel", wraplength=560).pack(anchor="w", pady=(4, 0))
        self.stats_empty_btn = ui.Button(self.stats_empty, text=_("Match-Daten einrichten …"),
                                         command=self._match_guide_open)
        self.stats_empty_btn.pack(anchor="w", pady=(8, 0))
        # 1.57.99 (draft H): no tab rows – the first page holds everything, the other parts open by "Details" or
        # "Weitere Auswertungen" there and lead back by "‹ Übersicht" above them
        self.stats_crumb = ui.Frame(f)
        self.stats_back_btn = ui.glyph(ui.Button(self.stats_crumb, text=_("Übersicht"),
                                                 command=lambda: self._stats_select(_("Übersicht"))), "back")
        self.stats_back_btn.pack(side="left")
        self.stats_crumb_var = ui.StringVar(value="")
        ui.Label(self.stats_crumb, textvariable=self.stats_crumb_var, style="Big.TLabel").pack(side="left",
                                                                                            padx=(10, 0))
        self.stats_nb = ui.Notebook(page)
        self.stats_nb._dbdms_segments = True     # 1.11.14: the four groups as a segment switch, the parts as tabs
        self.stats_nb._dbdms_no_bar = True
        self.stats_nb.pack(fill="both", expand=True)
        self.stats_nb.bind("<<NotebookTabChanged>>", lambda e: self._stats_render_tab())
        self._stats_groups = {}                  # group key -> the notebook with its parts
        for gkey, label in STATS_GROUPS:
            frame = ui.Frame(self.stats_nb)
            self.stats_nb.add(frame, text=_(label))
            nb = ui.Notebook(frame)
            nb._dbdms_no_bar = True
            nb.pack(fill="both", expand=True)
            nb.bind("<<NotebookTabChanged>>", lambda e: self._stats_render_tab())
            self._stats_groups[gkey] = nb
        self._stats_parts = {}                   # page path -> (title, name of the method that draws it)
        self._stats_ctx = None                   # 1.3.5: the selection, worked out once per filter change
        self._stats_dirty = set()                # pages (path) not drawn for it yet
        box_d = self._stats_page(_("Übersicht"), "rounds", "_stats_part_dash")
        self.stats_dash = ui.Dashboard(box_d, command=self._dash_clicked)   # 1.58: key figures, maps, killer × map
        self.stats_dash.pack(fill="x")
        self.stats_lost_var = ui.StringVar(value="")
        # 1.24.2 (phase 2): what was not counted in yellow (Note), what was saved in plain words – no ⚠/✓ signs
        self.stats_lost_label = ui.Label(box_d, textvariable=self.stats_lost_var, style="Note.TLabel",
                                         wraplength=540)                                   # only when needed
        self.stats_saved_var = ui.StringVar(value="")
        self.stats_saved_label = ui.Label(box_d, textvariable=self.stats_saved_var, wraplength=540)
        # 1.24.2: no tile of "–" any more – once a line what is missing and, never set up, the way there
        self.stats_data_row = ui.Frame(box_d)
        self.stats_data_var = ui.StringVar(value="")
        ui.Label(self.stats_data_row, textvariable=self.stats_data_var, style="Dim.TLabel",       # 1.24.7: a hint,
                 wraplength=540).pack(anchor="w")                                                # like the others
        self.stats_data_btn = ui.Button(self.stats_data_row, text=_("Match-Daten einrichten …"),
                                        command=self._match_guide_open)
        self.stats_data_btn.pack(anchor="w", pady=(4, 0))
        self.stats_farm_row = ui.Frame(box_d)        # 1.6.1: old farming rounds saved as custom games
        self.stats_farm_var = ui.StringVar(value="")
        ui.Label(self.stats_farm_row, textvariable=self.stats_farm_var, wraplength=540).pack(anchor="w")
        # 1.38.41 (user: "Farming prüfen" should let me say yes or no per round): the rounds themselves, one answer each
        self.stats_farm_tree = self._stats_tree(self.stats_farm_row, (
            ("when", _("Wann"), 110, "w"), ("map", _("Map"), 130, "w"), ("dur", _("Dauer"), 55, "e"),
            ("role", _("Rolle/Killer"), 110, "w"), ("opp", _("Gegner"), 110, "w"), ("why", _("Grund"), 190, "w")),
            5, select=True, multi=True)
        fr = ui.Frame(self.stats_farm_row)
        fr.pack(anchor="w", pady=(4, 0))
        ui.Button(fr, text=_("Ist Farming"), command=lambda: self._stats_farm_pick(True)).pack(side="left")
        ui.Button(fr, text=_("Kein Farming"), command=lambda: self._stats_farm_pick(False)).pack(side="left",
                                                                                               padx=(6, 0))
        ui.Button(fr, text=_("Alle als Farming"), command=self._stats_farm_found).pack(side="left", padx=(18, 0))
        ui.Button(fr, text=_("Alle ignorieren"), command=self._stats_farm_ignore).pack(side="left", padx=(6, 0))
        # 1.57.99 (draft H): the newest rounds of the selection right under the charts – a click on a bar narrows
        # them down like everything else; "Alle Runden der Auswahl" opens the full list with its buttons
        rf = ui.Frame(box_d)
        rf.pack(fill="x", pady=(12, 0))
        ui.Label(rf, text=_("Runden dieser Auswahl"), style="Dim.TLabel").pack(anchor="w")
        self.stats_recent = self._stats_tree(rf, (("when", _("Wann"), 120, "w"), ("map", _("Map"), 140, "w"),
                                                  ("dur", _("Dauer"), 60, "e"), ("role", _("Rolle/Killer"), 120, "w"),
                                                  ("res", _("Ergebnis"), 80, "w")), STATS_RECENT)
        self.stats_recent._dbdms_open = self._stats_open_recording
        ui.Button(rf, text=_("Alle Runden der Auswahl"),
                  command=lambda: self._stats_select(_("Letzte Runden"))).pack(anchor="w", pady=(4, 0))
        mf = ui.Frame(box_d)
        mf.pack(fill="x", pady=(12, 0))
        ui.Label(mf, text=_("Weitere Auswertungen"), style="Dim.TLabel").pack(anchor="w")
        self._stats_more_box = mf
        self.stats_part_btns = []
        # 1.51.1: with the hint about the stats page right above (stats_data_row) only the first sentence – it said
        # the same about kills, escapes and bloodpoints twice
        self.stats_about_var = ui.StringVar(value=_(STATS_ABOUT_FULL))
        ui.Label(box_d, textvariable=self.stats_about_var, style="Dim.TLabel", wraplength=540).pack(
            anchor="w", pady=(6, 0))
        self._stats_alias_choices = sorted(KILLERS, key=killer_label)
        box2 = self._stats_page(_("Letzte Runden"), "rounds", "_stats_part_last")      # 1.8.2: second tab – the most used after the overview
        self.stats_last = self._stats_tree(box2, (("when", _("Wann"), 120, "w"), ("map", _("Map"), 130, "w"),
                                                  ("dur", _("Dauer"), 60, "e"), ("wait", _("Warten"), 65, "e"),
                                                  ("role", _("Rolle/Killer"), 115, "w"), ("res", _("Ergebnis"), 75, "w"),
                                                  ("srv", _("Server"), 100, "w")), 7,
                                           select=True, multi=True)      # 1.5.4: several rows (Ctrl/Shift)
        self._table_menu(self.stats_last, self._stats_last_menu_items, self._stats_last_menu_act)   # 1.8.10
        self.stats_last.bind("<<TreeviewSelect>>", lambda e: self._stats_role_buttons())
        self.stats_last._dbdms_open = self._stats_open_recording     # 1.38.46: double-click / Enter = its recording
        self.stats_more_btn = ui.Button(box2, text=_("Weitere 100 Runden anzeigen"), command=self._stats_more_rounds)
        rr = ui.Frame(box2)
        rr.pack(fill="x", pady=(6, 0))
        self._stats_last_rr = rr
        ui.Button(rr, text=_("Exportieren …"), command=self._export_open).pack(side="right", anchor="n")   # 1.8.91
        # 1.17.1: the buttons for marked rounds only once one is marked (as on the page Aufnahmen since 1.11.14) –
        # seven greyed-out controls were noise; until then a line says what marking offers; right click unchanged
        self.stats_sel_hint = ui.Label(rr, text=_("Runde markieren: Rolle, Farming, Killer oder Map korrigieren, "
                                                  "löschen – oder Rechtsklick. Doppelklick zeigt die Aufnahme."),
                                       style="Dim.TLabel")
        self.stats_sel_hint.pack(side="left")
        self.stats_sel = sel = ui.Frame(rr)
        r1 = ui.Frame(sel)
        r1.pack(fill="x")
        ui.Label(r1, text=_("Markierte Runde:")).pack(side="left")
        self.stats_role_btns = []
        for role, label in (("killer", N_("Killer")), ("survivor", N_("Survivor")), ("custom", N_("Custom Game"))):
            b = ui.Button(r1, text=_(label), command=lambda r=role: self._stats_set_role(r), state="disabled")
            b.pack(side="left", padx=(6, 0))
            self.stats_role_btns.append(b)
        b = ui.Button(r1, text=_("Farming an/aus"), command=self._stats_toggle_farming, state="disabled")   # 1.2.20
        b.pack(side="left", padx=(6, 0))
        self.stats_role_btns.append(b)
        self.stats_delete_btn = ui.danger(ui.Button(r1, text=_("Runde löschen"), command=self._stats_delete_round,
                                                     state="disabled"))
        self.stats_delete_btn.pack(side="left", padx=(6, 0))
        # 1.57.131 (analysis: the own result was a hotkey without a default key, the recording a right click only)
        vr = ui.Frame(sel)
        vr.pack(fill="x", pady=(6, 0))
        ui.Label(vr, text=_("Ergebnis von Hand:")).pack(side="left")
        for verdict, label in (("W", N_("Gewonnen")), ("L", N_("Verloren"))):
            b = ui.Button(vr, text=_(label), command=lambda v=verdict: self._stats_set_verdict(v), state="disabled")
            b.pack(side="left", padx=(6, 0))
            self.stats_role_btns.append(b)
        self.stats_play_btn = ui.Button(vr, text=_("Aufnahme abspielen"), state="disabled",
                                        command=lambda: self._stats_last_menu_act("rec_play"))
        self.stats_play_btn.pack(side="left", padx=(18, 0))
        self.stats_report_btn = ui.Button(vr, text=_("Rundenbericht"), state="disabled",       # 1.57.176
                                          command=lambda: self._stats_last_menu_act("report"))
        self.stats_report_btn.pack(side="left", padx=(6, 0))
        kr = ui.Frame(sel)                                  # 1.8.2: two tidy rows (the delete button stood alone)
        kr.pack(fill="x", pady=(6, 0))
        ui.Label(kr, text=_("Killer der Runde:")).pack(side="left")
        self.stats_round_killer_var = ui.StringVar(value="")
        self.stats_round_killer_cb = ui.Combobox(kr, textvariable=self.stats_round_killer_var, state="disabled",
                                                  width=16, values=[killer_label(k) for k in self._stats_alias_choices])
        self.stats_round_killer_cb.pack(side="left", padx=(6, 0))
        self.stats_round_killer_btn = ui.Button(kr, text=_("Killer setzen"), command=self._stats_set_killer,
                                                 state="disabled")
        self.stats_round_killer_btn.pack(side="left", padx=(6, 0))
        mr = ui.Frame(sel)                                  # 1.38.26 (F3): a wrongly read map, corrected here
        mr.pack(fill="x", pady=(6, 0))
        ui.Label(mr, text=_("Map der Runde:")).pack(side="left")
        self._stats_map_choices = sorted(self.catalog.maps.values(), key=lambda m: m.title.lower())
        self.stats_round_map_var = ui.StringVar(value="")
        self.stats_round_map_cb = ui.Combobox(mr, textvariable=self.stats_round_map_var, state="disabled",
                                               width=22, values=[m.title for m in self._stats_map_choices])
        self.stats_round_map_cb.pack(side="left", padx=(6, 0))
        self.stats_round_map_btn = ui.Button(mr, text=_("Map setzen"), command=self._stats_set_map,
                                              state="disabled")
        self.stats_round_map_btn.pack(side="left", padx=(6, 0))
        box = self._stats_page(_("Maps"), "maps", "_stats_part_maps")
        self.stats_maps = self._stats_tree(box, (("map", _("Map"), 130, "w"), ("n", _("Runden"), 62, "e"),
                                                 ("k", _("Killer"), 58, "e"), ("kills", _("Ø Kills"), 62, "e"),
                                                 ("s", _("Survivor"), 75, "e"), ("esc", _("Entkommen"), 90, "e"),
                                                 ("avg", _("Ø Dauer"), 70, "e"), ("bp", _("Ø BP"), 62, "e")), 9)
        box_k = self._stats_page(_("Killer"), "foes", "_stats_part_killers")
        self.stats_kill = self._stats_tree(box_k, (("killer", _("Killer"), 130, "w"), ("n", _("Runden"), 60, "e"),
                                                   ("kills", _("Ø Kills"), 60, "e"), ("four", _("4K"), 40, "e"),
                                                   ("best", _("Beste Serie"), 80, "e"), ("cur", _("Aktuelle Serie"), 90, "e"),
                                                   ("avg", _("Ø Dauer"), 65, "e"), ("map", _("Häufigste Map"), 150, "w")),
                                           5, select=True)
        self.stats_kill.bind("<<TreeviewSelect>>", lambda e: self._stats_alias_buttons())
        ar = ui.Frame(box_k)
        ar.pack(fill="x", pady=(6, 0))
        self.stats_alias_var = ui.StringVar(value="")
        self.stats_alias_cb = ui.Combobox(ar, textvariable=self.stats_alias_var, state="disabled", width=16,
                                           values=[killer_label(k) for k in self._stats_alias_choices])
        self.stats_alias_cb._dbdms_name = _("Zuordnen zu")  # 1.55.7: its accessible name (no label)
        self.stats_alias_cb.pack(side="left")
        self.stats_alias_btn = ui.Button(ar, text=_("Zuordnen"), command=self._stats_alias_set, state="disabled")
        self.stats_alias_btn.pack(side="left", padx=(6, 0))
        self.stats_alias_clear = ui.danger(ui.Button(ar, text=_("Zuordnungen löschen"),
                                                     command=self._stats_alias_reset))
        self.stats_alias_clear.pack(side="left", padx=(6, 0))
        ui.Label(box_k, text=_("Ein Skin oder neuer Killer steht unter seinem eigenen Namen? Zeile markieren, Killer "
                                "wählen, „Zuordnen“ – gilt auch rückwirkend."),
                  style="Dim.TLabel", wraplength=520).pack(anchor="w", pady=(4, 0))
        nr = ui.Frame(box_k)                                # 1.38.30 (F5): an own note per killer, shown in the game
        nr.pack(fill="x", pady=(8, 0))
        ui.Label(nr, text=_("Notiz zum Killer:")).pack(side="left")
        self.stats_knote_var = ui.StringVar(value="")
        self.stats_knote_entry = ui.Entry(nr, textvariable=self.stats_knote_var, width=40, state="disabled")
        self.stats_knote_entry.pack(side="left", padx=(6, 0), fill="x", expand=True)
        self.stats_knote_btn = ui.Button(nr, text=_("Notiz speichern"), command=self._stats_killer_note_save,
                                         state="disabled")
        self.stats_knote_btn.pack(side="left", padx=(6, 0))
        box_b = self._stats_page(_("Bloodpoints"), "bp", "_stats_part_bp")   # 1.6.3: with the role filter "Farming" = the farming evaluation
        self.stats_bp_tiles = ui.Tiles(box_b)          # 1.7.1: a small dashboard above the table
        self.stats_bp_tiles.pack(fill="x", pady=(0, 6))
        # 1.38.48 (user's pick "Blutpunkte-Stand als Verlauf"): the balance read in the lobby as a second panel
        self.bp_trend = TrendChart(box_b, bool(self.settings.get("dark_mode", True)), panels=("bp", "balance"))
        self.stats_bp = self._stats_tree(box_b, (("group", _("Rolle/Killer"), 140, "w"), ("n", _("Runden"), 60, "e"),
                                                 ("round", _("Ø BP"), 70, "e"), ("hour", _("BP/h"), 70, "e"),
                                                 ("hourw", _("BP/h mit Wartezeit"), 120, "e"),
                                                 ("sum", _("Summe"), 80, "e")), 8)
        ui.folded(ui.Label(box_b, text=_("Bloodpoints laut Stats-Seite. BP/h = je Stunde im Match; mit Wartezeit = je Stunde aus "
                                "Match und Suche zusammen. Was das Farmen allein bringt, steht im Reiter „Farming“; "
                                "„Farming ausblenden“ rechnet hier ohne Farming-Runden."), style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        box_rk = self._stats_page(_("Rekorde"), "rounds", "_stats_part_records")    # 1.7: streaks, best week, busiest day, longest session
        self.stats_records_var = ui.StringVar(value="")
        ui.Label(box_rk, textvariable=self.stats_records_var, wraplength=400).pack(anchor="w")
        self.stats_records = ui.Tiles(box_rk)
        self.stats_records.pack(fill="x")
        ui.folded(ui.Label(box_rk, text=_("Serien zählen Runden mit Ergebnis laut Stats-Seite in zeitlicher Reihenfolge – „aktuell“ "
                                 "ist die Serie der neuesten Runden der Auswahl. Beste Woche ab {n} Runden mit Ergebnis. "
                                 "Eine Sitzung endet nach 45 Minuten ohne Runde.", n=records.WEEK_MIN),
                  style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(6, 0))
        box_v = self._stats_page(_("Verlauf"), "rounds", "_stats_part_trend")
        self.trend = TrendChart(box_v, bool(self.settings.get("dark_mode", True)))
        ui.Label(box_v, text=_("Nur Runden, die einem Match auf der Stats-Seite zugeordnet sind. Die Maus über einer "
                                "Säule zeigt Wert und Anzahl der Runden."),
                  style="Dim.TLabel", wraplength=520).pack(anchor="w", pady=(4, 0))
        # 1.38.47 (user's pick: "Sitzungen als eigener Reiter"): last tab of the group – tab_order counts by position
        box_se = self._stats_page(_("Sitzungen"), "rounds", "_stats_part_sessions")
        self.stats_sess_tiles = ui.Tiles(box_se)
        self.stats_sess_tiles.pack(fill="x", pady=(0, 6))
        self.stats_sess = self._stats_tree(box_se, (("when", _("Wann"), 135, "w"), ("dur", _("Dauer"), 55, "e"),
                                                    ("n", _("Runden"), 50, "e"), ("play", _("Spielzeit"), 65, "e"),
                                                    ("roles", _("Killer/Survivor"), 85, "w"),
                                                    ("kills", _("Ø Kills"), 50, "e"), ("esc", _("Entkommen"), 70, "e"),
                                                    ("bp", _("BP"), 70, "e"), ("wait", _("Ø Warten"), 60, "e"),
                                                    ("farm", _("Farming"), 55, "e")), 10, select=True)
        self.stats_sess._dbdms_hide = ("wait", "farm")             # ten columns do not fit 1100 px: header menu
        self.stats_sess._dbdms_open = self._stats_session_open      # double-click / Enter: its rounds, marked
        self._stats_sess_ts = {}                                     # row -> banner times of the session's rounds
        ui.folded(ui.Label(box_se, text=_("Eine Sitzung endet nach {n} Minuten ohne Runde. Es gelten die Filter oben – mit "
                                           "einem Rollenfilter zählt eine Sitzung nur die Runden dieser Rolle. Ø Kills, "
                                           "Entkommen und BP laut Stats-Seite. Doppelklick zeigt die Runden der Sitzung "
                                           "unter „Letzte Runden“.", n=records.SESSION_GAP // 60),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(6, 0))
        box_r = self._stats_page(_("Regionen"), "maps", "_stats_part_regions")           # 1.8.2: short names – all ten tabs fit
        self.stats_regs = self._stats_tree(box_r, (("reg", _("Region"), 190, "w"), ("n", _("Runden"), 65, "e"),
                                                   ("avg", _("Ø Dauer"), 75, "e"), ("share", _("Anteil"), 65, "e"),
                                                   ("ping", _("Ø Ping"), 70, "e")), 5)
        ui.Label(box_r, text=_("Region und Ping stammen aus älteren Runden – seit Version 1.57.196 misst Fog Scout den "
                               "Spielserver nicht mehr."),
                  style="Dim.TLabel", wraplength=520).pack(anchor="w", pady=(4, 0))
        self.stats_regs_now = ui.StringVar(value="")       # 1.38.31 (F7): the fastest region at this time of day
        ui.Label(box_r, textvariable=self.stats_regs_now, wraplength=520).pack(anchor="w", pady=(6, 0))
        # connection against the result: ping bands and receive gaps of the rounds (dashboard.connection)
        conn = ui.LabelFrame(box_r, text=_("Verbindung und Ergebnis"), padding=8)
        conn.pack(fill="both", expand=True, pady=(8, 0))
        self.stats_conn_var = ui.StringVar(value="")       # only when there is nothing to show
        ui.Label(conn, textvariable=self.stats_conn_var, wraplength=520).pack(anchor="w")
        self.stats_conn = self._stats_tree(conn, (("grp", _("Verbindung"), 190, "w"),
                                                  ("kn", _("Killer-Runden"), 95, "e"), ("kills", _("Ø Kills"), 65, "e"),
                                                  ("sn", _("Survivor-Runden"), 110, "e"),
                                                  ("esc", _("Entkommen"), 85, "e")), 5)
        ui.folded(ui.Label(conn, text=_("Ping = Median zur Server-Region während der Runde, Aussetzer = Lücken im "
                                          "Empfang vom Spielserver – beides nur in Runden bis Version 1.57.195. "
                                          "Ergebnis laut Stats-Seite."),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        box_w = self._stats_page(_("Wartezeit"), "maps", "_stats_part_wait")
        self.stats_wait_tiles = ui.Tiles(box_w)          # 1.2.16: Ø / median / shortest / longest as tiles
        self.stats_wait_tiles.pack(fill="x", pady=(0, 6))
        wr = ui.Frame(box_w)
        wr.pack(fill="x", pady=(0, 4))
        self.stats_wait_var = ui.StringVar(value="")
        ui.Label(wr, textvariable=self.stats_wait_var, wraplength=360).pack(side="left")
        self._stats_wait_groups = [(k, _(label)) for k, label in STATS_WAIT_GROUPS]
        self.stats_wait_by_var = ui.StringVar(value=self._stats_wait_groups[0][1])
        cb = ui.Combobox(wr, textvariable=self.stats_wait_by_var, values=[lbl for _k, lbl in self._stats_wait_groups],
                          state="readonly", width=16)
        cb._dbdms_name = _("Gruppieren nach")  # 1.55.7: its accessible name (no label)
        cb.pack(side="right")
        cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        self.stats_wait = self._stats_tree(box_w, (("grp", _("Wann/Wo"), 230, "w"), ("n", _("Runden"), 70, "e"),
                                                   ("avg", _("Ø Wartezeit"), 90, "e"), ("min", _("Kürzeste"), 80, "e")),
                                           7)
        # the median waiting time per day / week, one panel per role (dashboard.wait_trend)
        self.wait_trend = TrendChart(box_w, bool(self.settings.get("dark_mode", True)))
        ui.Label(box_w, text=_("Gemessen von „CANCEL“ (Suche läuft) bis zur gefundenen Lobby – nur wenn das Programm "
                                "die Suche gesehen hat. Custom Games haben keine Wartezeit."),
                  style="Dim.TLabel", wraplength=520).pack(anchor="w", pady=(4, 0))
        est_box = ui.LabelFrame(box_w, text=_("Wartezeit gegen EST."), padding=8)      # DBD's own estimate
        est_box.pack(fill="x", pady=(8, 0))
        self.stats_est = self._stats_tree(est_box, (("role", _("Rolle"), 150, "w"), ("n", _("Runden"), 70, "e"),
                                                    ("diff", _("Median Abweichung"), 130, "e"),
                                                    ("near", _("Innerhalb ±1 min"), 120, "e")), 3)
        ui.Label(est_box, text=_("Echte Wartezeit minus die Schätzung „EST.“, die DBD beim Start der Suche zeigt: "
                                  "+ = länger gewartet als geschätzt. Nur Runden, deren Suche das Programm gesehen hat."),
                  style="Dim.TLabel", wraplength=520).pack(anchor="w", pady=(4, 0))
        load_box = ui.LabelFrame(box_w, text=_("Ladezeit"), padding=8)
        load_box.pack(fill="x", pady=(8, 0))
        self.stats_load_map = self._stats_tree(load_box, (("map", _("Map"), 230, "w"), ("n", _("Runden"), 70, "e"),
                                                          ("avg", _("Ø Ladezeit"), 90, "e"),
                                                          ("med", _("Median"), 80, "e")), 5)
        self.stats_load_reg = self._stats_tree(load_box, (("reg", _("Region"), 230, "w"), ("n", _("Runden"), 70, "e"),
                                                          ("avg", _("Ø Ladezeit"), 90, "e"),
                                                          ("med", _("Median"), 80, "e")), 4)
        ui.Label(load_box, text=_("Von der gefundenen Lobby bis zum Ende des Ladebildschirms (mit dem Warten in der "
                                   "Lobby) – nur wenn das Programm beides gesehen hat. Custom Games haben keine Ladezeit."),
                  style="Dim.TLabel", wraplength=520).pack(anchor="w", pady=(4, 0))
        box_s = self._stats_page(_("System"), "maps", "_stats_part_sys")        # 1.60: tiles, highest values, table, trend; 1.12.7: after Wartezeit
        self.stats_sys_var = ui.StringVar(value="")       # only when there are no values
        ui.Label(box_s, textvariable=self.stats_sys_var, wraplength=400).pack(anchor="w")
        self.stats_sys_tiles = ui.Tiles(box_s)
        self.stats_sys_tiles.pack(fill="x")
        self.stats_sys_peaks_box = ui.LabelFrame(box_s, text=_("Höchstwerte"), padding=8)
        self.stats_sys_peaks = ui.Treeview(self.stats_sys_peaks_box, columns=("what", "value", "when", "map"),
                                           show="headings", selectmode="none")
        for key, title, width, anchor in (("what", _("Wert"), 150, "w"), ("value", _("Höchstwert"), 90, "e"),
                                          ("when", _("Wann"), 110, "w"), ("map", _("Map"), 180, "w")):
            self.stats_sys_peaks.heading(key, text=title, anchor=anchor)
            self.stats_sys_peaks.column(key, width=width, anchor=anchor, stretch=key == "map")
        self.stats_sys_peaks.pack(fill="x")               # as tall as its rows
        grp = ui.LabelFrame(box_s, text=_("Aufgeteilt"), padding=8)
        grp.pack(fill="both", expand=True, pady=(8, 0))
        sr = ui.Frame(grp)
        sr.pack(fill="x", pady=(0, 4))
        self._stats_sys_groups = [(k, _(label)) for k, label in STATS_SYS_GROUPS]
        self.stats_sys_by_var = ui.StringVar(value=self._stats_sys_groups[0][1])
        cb = ui.Combobox(sr, textvariable=self.stats_sys_by_var, values=[lbl for _k, lbl in self._stats_sys_groups],
                          state="readonly", width=16)
        cb._dbdms_name = _("Gruppieren nach")
        cb.pack(side="left")
        cb.bind("<<ComboboxSelected>>", lambda e: self._stats_render())
        self.stats_sys = self._stats_tree(grp, (("grp", _("Wann/Wo"), 125, "w"), ("n", _("Runden"), 52, "e"),
                                                ("gpu", _("GPU Ø °C"), 64, "e"), ("gpumax", _("GPU max"), 60, "e"),
                                                ("hot", _("Hotspot max"), 82, "e"),
                                                ("cpu", _("CPU Ø °C"), 64, "e"), ("cpumax", _("CPU max"), 60, "e"),
                                                ("load", _("GPU Ø Last"), 72, "e"), ("pwr", _("Ø Watt"), 56, "e"),
                                                ("thr", _("GPU gedr."), 70, "e"),
                                                ("core", _("Kern Ø %"), 64, "e"), ("cpupwr", _("CPU Ø W"), 60, "e"),
                                                ("cputhr", _("CPU gedr."), 70, "e"),
                                                ("fps", _("FPS Ø"), 56, "e"), ("fpslow", _("FPS Tief"), 60, "e")), 6)
        self.sys_trend = TrendChart(box_s, bool(self.settings.get("dark_mode", True)), panels=("temp",))
        ui.folded(ui.Label(box_s, text=_("Nur Runden, in denen die Systemwerte-Anzeige an war. „Gedrosselt“: "
                                         "Sekunden, in denen die GPU wegen Hitze oder Hardware langsamer lief "
                                         "(nur NVIDIA). „–“: nicht erfasst – CPU-Temperatur und FPS brauchen "
                                         "HWiNFO."),
                  style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(6, 0))
        # 1.8.46: the characters met and how the survivors' matches ended (page data that was read but unused)
        box_o = self._stats_page(_("Gegner"), "foes", "_stats_part_opponents")
        self.stats_opp_var = ui.StringVar(value="")       # only when there is nothing to show
        ui.Label(box_o, textvariable=self.stats_opp_var, wraplength=400).pack(anchor="w")
        self.stats_opp_tiles = ui.Tiles(box_o)
        self.stats_opp_tiles.pack(fill="x", pady=(0, 6))
        self.stats_opp = self._stats_tree(box_o, (("who", _("Charakter"), 150, "w"), ("as", _("Rolle"), 75, "w"),
                                                  ("n", _("Begegnungen"), 90, "e"), ("esc", _("Entkommen"), 80, "e"),
                                                  ("sac", _("Geopfert"), 75, "e"), ("kill", _("Getötet"), 70, "e"),
                                                  ("dc", _("Aufgegeben"), 85, "e"),
                                                  ("farm", _("Farming"), 70, "e")), 8, select=True)   # 1.8.81
        # 1.8.73 right click; 1.8.74: the table must be selectable – the Qt view opens no row menu on a NoSelection
        # table (user: "das geht nicht")
        self._table_menu(self.stats_opp, self._stats_opp_menu_items, self._stats_opp_menu_act)
        # 1.57.131 (analysis: the farming partners were a right click only): the same as buttons
        orow = ui.Frame(box_o)
        orow.pack(fill="x", pady=(6, 0))
        self.stats_opp_on_btn = ui.Button(orow, text=_("Als Farming-Gegner"), state="disabled",
                                          command=lambda: self._stats_opp_buttons_act(True))
        self.stats_opp_on_btn.pack(side="left")
        self.stats_opp_off_btn = ui.Button(orow, text=_("Nicht mehr Farming-Gegner"), state="disabled",
                                           command=lambda: self._stats_opp_buttons_act(False))
        self.stats_opp_off_btn.pack(side="left", padx=(6, 0))
        self.stats_opp.bind("<<TreeviewSelect>>", lambda e: self._stats_opp_buttons())
        ui.folded(ui.Label(box_o, text=_("Laut Stats-Seite: als Killer die Survivor gegen dich und wie ihr Match endete, als "
                                "Survivor der Killer und wie dein Match endete. „Getötet“ = vom Killer direkt "
                                "getötet (z. B. Mori), „Aufgegeben“ schliesst verlassene Matches ein. „Ø Kills ohne "
                                "Aufgaben“ zählt nur Matches, in denen kein Survivor aufgab oder ging. „Farming“ = "
                                "Begegnungen in Farming-Runden, die „Begegnungen“ nicht zählen."),
                  style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        # 1.8.48: the own loadouts from the stats page (userscript 3) and how those matches ended
        box_bu = self._stats_page(_("Builds"), "foes", "_stats_part_builds")
        self.stats_build_var = ui.StringVar(value="")
        ui.Label(box_bu, textvariable=self.stats_build_var, wraplength=520).pack(anchor="w")
        self.stats_items = self._stats_tree(box_bu, (("name", _("Name"), 190, "w"), ("kind", _("Art"), 85, "w"),
                                                     ("role", _("Rolle"), 70, "w"), ("n", _("Runden"), 60, "e"),
                                                     ("share", _("Anteil"), 60, "e"), ("res", _("Ergebnis"), 75, "e"),
                                                     ("without", _("ohne"), 65, "e"), ("bp", _("Ø BP"), 65, "e"),
                                                     ("bpw", _("BP ohne"), 70, "e")), 9)
        self.stats_builds = self._stats_tree(box_bu, (("build", _("Build (4 Perks)"), 360, "w"),
                                                      ("who", _("Killer"), 110, "w"), ("n", _("Runden"), 60, "e"),
                                                      ("res", _("Ergebnis"), 75, "e")), 5)
        # the two-perk combinations of the own loadouts (builds.perk_pairs), compared like the single entries
        self.stats_pairs = self._stats_tree(box_bu, (("name", _("Perk-Paar"), 300, "w"), ("role", _("Rolle"), 70, "w"),
                                                     ("n", _("Runden"), 60, "e"), ("share", _("Anteil"), 60, "e"),
                                                     ("res", _("Ergebnis"), 75, "e"), ("without", _("ohne"), 65, "e"),
                                                     ("bp", _("Ø BP"), 65, "e"), ("bpw", _("BP ohne"), 70, "e")), 5)
        # 1.8.51: emblems, score categories and the killer's rating (user's pick: here, no tab of their own)
        self.stats_emblems = self._stats_tree(box_bu, (("name", _("Emblem"), 150, "w"), ("role", _("Rolle"), 70, "w"),
                                                       ("n", _("Runden"), 60, "e"), ("mean", _("Ø Stufe"), 90, "e"),
                                                       ("iri", _("Iri"), 55, "e"), ("gold", _("Gold"), 55, "e"),
                                                       ("silver", _("Silber"), 60, "e"),
                                                       ("bronze", _("Bronze"), 60, "e")), 4)
        self.stats_scores = self._stats_tree(box_bu, (("name", _("Punktekategorie"), 150, "w"),
                                                      ("role", _("Rolle"), 70, "w"), ("n", _("Runden"), 60, "e"),
                                                      ("mean", _("Ø Punkte"), 85, "e"), ("full", _("voll"), 60, "e")),
                                             4)
        self.stats_rating_var = ui.StringVar(value="")
        ui.Label(box_bu, textvariable=self.stats_rating_var, wraplength=520).pack(anchor="w", pady=(4, 0))
        ui.folded(ui.Label(box_bu, text=_("Ergebnis: als Killer Ø Kills, als Survivor Anteil entkommen – daneben "
                                          "dasselbe in deinen Runden ohne diesen Eintrag. Builds und Perk-Paare "
                                          "ab {n} Runden. Embleme: 0 (keins) bis 4 (Iri), voll = {max} Punkte.",
                                 n=builds.BUILD_MIN,
                                 max=f"{builds.SCORE_MAX:,}".replace(",", ".")),
                  style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        # 1.8.64 (user: "wir haben so viele Kategorien, warum keine für Farming"): the farming rounds on a tab of
        # their own – whatever the role filter says (it keeps them out of every other evaluation). Last tab: the
        # saved tab order (tab_order) counts the tabs by position
        box_f = self._stats_page(_("Farming"), "bp", "_stats_part_farming")
        self.stats_farm_note = ui.StringVar(value="")
        ui.Label(box_f, textvariable=self.stats_farm_note, wraplength=520).pack(anchor="w")
        self.stats_farm_tiles = ui.Tiles(box_f)
        self.stats_farm_tiles.pack(fill="x", pady=(0, 6))
        self.stats_farm = self._stats_tree(box_f, (("when", _("Wann"), 120, "w"), ("map", _("Map"), 130, "w"),
                                                   ("dur", _("Dauer"), 60, "e"), ("wait", _("Warten"), 65, "e"),
                                                   ("role", _("Rolle/Killer"), 115, "w"), ("bp", _("BP"), 70, "e"),
                                                   ("srv", _("Server"), 100, "w")), 8)
        ui.folded(ui.Label(box_f, text=_("Alle Farming-Runden der Auswahl, auch mit „Farming ausblenden“. Falsch "
                                         "erkannt? Unter „Letzte Runden“ ändern. Wartezeit „sofort“: Die Lobby "
                                         "war schon voll."), style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        # 1.38.49 (user's pick "Prestige- und Level-Verlauf": a table per character, a click shows its line);
        # 1.38.51 (user: "pack die Prestigesparte in Bloodpoints & Farming rein"): last tab of that group, after Farming – tab_order counts by position
        box_pr = self._stats_page(_("Prestige"), "bp", "_stats_part_prestige")
        self.stats_prestige_var = ui.StringVar(value="")
        ui.Label(box_pr, textvariable=self.stats_prestige_var, wraplength=520).pack(anchor="w")
        self.stats_prestige_tiles = ui.Tiles(box_pr)      # 1.38.50 (user's pick "Fortschritts-Übersicht")
        self.stats_prestige_tiles.pack(fill="x", pady=(0, 6))
        # 1.38.50 (user's pick "Prognose nächstes Prestige"): pace and forecast; "Zuletzt" hidden – nine columns
        self.stats_prestige = self._stats_tree(box_pr, (("char", _("Charakter"), 170, "w"), ("role", _("Rolle"), 70, "w"),
                                                        ("p", _("Prestige"), 65, "e"), ("lvl", _("Level"), 55, "e"),
                                                        ("gain", _("Zuwachs"), 80, "e"), ("n", _("Matches"), 65, "e"),
                                                        ("last", _("Zuletzt"), 95, "w"),
                                                        ("pace", _("Tempo"), 105, "e"),
                                                        ("eta", _("Nächstes P"), 90, "e")), 7, select=True)
        self.stats_prestige._dbdms_hide = ("last",)
        self.stats_prestige.bind("<<TreeviewSelect>>", lambda e: self._stats_prestige_chart())
        self._stats_prestige_names = {}                  # row -> character
        self.prestige_trend = TrendChart(box_pr, bool(self.settings.get("dark_mode", True)), panels=("prestige",))
        ui.folded(ui.Label(box_pr, text=_("Eine Zeile anklicken zeigt den Verlauf dieses Charakters. Tempo: "
                                          "Level pro Woche in den letzten {days} Tagen – daraus folgt die "
                                          "Schätzung bis zur nächsten Prestige-Stufe. Gezählt werden nur "
                                          "Charaktere aus deinen Match-Daten.", days=builds.PACE_DAYS),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        # the result by weekday × time of day and by the round's place in its session; last tab of "Runden" –
        # tab_order counts by position
        box_fo = self._stats_page(_("Form"), "rounds", "_stats_part_form")
        self.stats_form_var = ui.StringVar(value="")       # only when there is nothing to show
        ui.Label(box_fo, textvariable=self.stats_form_var, wraplength=520).pack(anchor="w")
        self.stats_heat_k_var = ui.StringVar(value="")
        ui.Label(box_fo, textvariable=self.stats_heat_k_var).pack(anchor="w", pady=(0, 4))
        self.stats_heat_k = ui.Heatmap(box_fo)
        self.stats_heat_k.pack(fill="x")
        self.stats_heat_s_var = ui.StringVar(value="")
        ui.Label(box_fo, textvariable=self.stats_heat_s_var).pack(anchor="w", pady=(8, 4))
        self.stats_heat_s = ui.Heatmap(box_fo)
        self.stats_heat_s.pack(fill="x")
        self.stats_form = self._stats_tree(box_fo, (("pos", _("Runde der Sitzung"), 150, "w"),
                                                    ("kn", _("Killer-Runden"), 95, "e"), ("kills", _("Ø Kills"), 65, "e"),
                                                    ("sn", _("Survivor-Runden"), 110, "e"),
                                                    ("esc", _("Entkommen"), 85, "e"), ("bp", _("Ø BP"), 70, "e")), 4)
        ui.folded(ui.Label(box_fo, text=_("Ergebnis laut Stats-Seite nach Wochentag und Uhrzeit (Blöcke zu {h} Stunden) – "
                                           "ein Feld braucht mindestens {n} Runden. Darunter dasselbe nach der Stelle der "
                                           "Runde in ihrer Sitzung (eine Sitzung endet nach {m} Minuten ohne Runde): "
                                           "Lässt du nach ein paar Runden nach?", h=history.HOUR_BLOCK,
                                           n=dashboard.MATRIX_MIN, m=records.SESSION_GAP // 60),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(6, 0))
        # 1.57.176 (plan of 23.12.2026): the course of one round; last tab of "Runden" – tab_order counts by position
        box_rr = self._stats_page(_("Rundenbericht"), "rounds", "_stats_part_report")
        rh = ui.Frame(box_rr)
        rh.pack(fill="x", pady=(0, 6))
        self.stats_report_older = ui.Button(rh, text=_("‹ Ältere Runde"), command=lambda: self._report_step(1),
                                            state="disabled")
        self.stats_report_older.pack(side="left")
        self.stats_report_newer = ui.Button(rh, text=_("Neuere Runde ›"), command=lambda: self._report_step(-1),
                                            state="disabled")
        self.stats_report_newer.pack(side="left", padx=(6, 0))
        self.stats_report_var = ui.StringVar(value="")
        ui.Label(box_rr, textvariable=self.stats_report_var, wraplength=520).pack(anchor="w")
        self.stats_report_note = ui.StringVar(value="")
        ui.Label(box_rr, textvariable=self.stats_report_note, style="Dim.TLabel", wraplength=520).pack(
            anchor="w", pady=(0, 6))
        self.stats_report_tiles = ui.Tiles(box_rr)
        self.stats_report_tiles.pack(fill="x", pady=(0, 6))
        self.stats_report_course = ui.Course(box_rr, command=self._report_jump)
        self.stats_report_course.pack(fill="x", pady=(0, 6))
        self.stats_report = self._stats_tree(box_rr, (("at", _("Zeit"), 70, "w"), ("what", _("Ereignis"), 170, "w"),
                                                      ("who", _("Wer"), 170, "w")), 8, select=True)
        self.stats_report.column("who", stretch=True)
        self.stats_report._dbdms_open = lambda iid: self._report_jump(self._report_times.get(str(iid)))
        self._report_t, self._report_ts, self._report_times = None, [], {}
        ui.folded(ui.Label(box_rr, text=_("Die Ereignisse liest Fog Scout während der Runde aus der Survivor-Liste, die "
                                           "Punkte aus den Einblendungen oben rechts. Was dabei nicht erkannt wurde, "
                                           "fehlt hier; ohne laufende Aufnahme sind die Zeiten auf etwa 2 Sekunden "
                                           "genau. Farming-Runden und Runden vor Version 1.57.145 haben keinen "
                                           "Verlauf. Der rote Balken zeigt die Zeit am Haken, ein höherer Strich mehr "
                                           "Punkte."),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(6, 0))
        # how much of the match a survivor lived through (dashboard.survival); last tab of "Gegner & Builds"
        box_su = self._stats_page(_("Überleben"), "foes", "_stats_part_survival")
        self.stats_surv_var = ui.StringVar(value="")       # only when there is nothing to show
        ui.Label(box_su, textvariable=self.stats_surv_var, wraplength=520).pack(anchor="w")
        self.stats_surv_tiles = ui.Tiles(box_su)
        self.stats_surv_tiles.pack(fill="x", pady=(0, 6))
        self.stats_surv_maps = self._stats_tree(box_su, (("map", _("Map"), 180, "w"), ("n", _("Matches"), 70, "e"),
                                                         ("share", _("Ø überlebt"), 90, "e")), 6)
        self.stats_surv_killers = self._stats_tree(box_su, (("killer", _("Gegnerischer Killer"), 180, "w"),
                                                            ("n", _("Matches"), 70, "e"),
                                                            ("share", _("Ø überlebt"), 90, "e")), 6)
        ui.folded(ui.Label(box_su, text=_("Wie viel des Matches du als Survivor erlebt hast: deine Zeit im Match geteilt "
                                           "durch die Gesamtdauer laut Stats-Seite (ab Userscript Version 3). Nur "
                                           "Survivor-Matches, die beide Werte kennen."),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(4, 0))
        # 1.57.179: how fast a killer's rounds begin (pace); last tab of "Gegner & Builds" – tab_order counts by position
        box_pa = self._stats_page(_("Tempo"), "foes", "_stats_part_pace")
        self.stats_pace_var = ui.StringVar(value="")
        ui.Label(box_pa, textvariable=self.stats_pace_var, wraplength=520).pack(anchor="w", pady=(0, 6))
        self.stats_pace_tiles = ui.Tiles(box_pa)
        self.stats_pace_tiles.pack(fill="x", pady=(0, 6))
        times = (("n", _("Runden"), 70, "e"), ("hit", _("Erster Treffer"), 110, "e"),
                 ("down", _("Erster Down"), 100, "e"), ("hook", _("Erster Haken"), 100, "e"))
        self.stats_pace_killers = self._stats_tree(box_pa, (("name", _("Killer"), 180, "w"),) + times, 6)
        self.stats_pace_maps = self._stats_tree(box_pa, (("name", _("Map"), 180, "w"),) + times, 6)
        self.stats_pace_few = ui.StringVar(value="")
        ui.Label(box_pa, textvariable=self.stats_pace_few, style="Dim.TLabel", wraplength=520).pack(anchor="w")
        ui.folded(ui.Label(box_pa, text=_("Zeit ab dem Map-Banner, nur normale Killer-Runden mit Verlauf (seit Version "
                                           "1.57.145). Median heisst: Die Hälfte der Runden war schneller, die andere "
                                           "langsamer – einzelne sehr lange Runden verzerren ihn nicht. Hat Fog Scout "
                                           "in einer Runde etwas übersehen (ein Haken ohne Down davor), zählt die "
                                           "fragliche Zeit nicht mit."),
                           style="Dim.TLabel", wraplength=520)).pack(anchor="w", pady=(6, 0))
        self._stats_sort = ("n", True)
        self._kill_sort = ("n", True)               # 1.57.154: the part "Killer" sorts by a click on a heading too
        for gkey, label in STATS_GROUPS:              # 1.57.99: one row per group, a button per part
            row = ui.Frame(self._stats_more_box)
            row.pack(fill="x", pady=(4, 0))
            for path in self._stats_groups[gkey].tabs():
                title = self._stats_parts[path][0]
                if title == _("Übersicht"):
                    continue
                b = ui.Button(row, text=title, command=lambda p=path: self._stats_select(p))
                b.pack(side="left", padx=(0, 6))
                self.stats_part_btns.append(b)
                if title == _("Rekorde"):
                    self.stats_records_btn = b
        return outer

    def _stats_filters_shown(self, hidden_set: int, shown_set: bool):
        """1.11.14: "Filter ▾" names how many of its filters are set (and opens itself while one is – a click on the
        dashboard sets the map), "Filter zurücksetzen" only while any filter is set."""
        if self._stats_more_open and not self.stats_more_row.winfo_manager() and self.stats_nb.winfo_manager():
            self.stats_more_row.pack(fill="x", pady=(0, 6), after=self.stats_filter_btn.master)
        elif not self._stats_more_open and self.stats_more_row.winfo_manager():
            self.stats_more_row.pack_forget()
        count = f" ({hidden_set})" if hidden_set else ""
        self.stats_filter_btn.configure(text=_("Filter{count}", count=count))
        ui.glyph(self.stats_filter_btn, "chevron_up" if self._stats_more_open else "chevron_down")
        if (hidden_set or shown_set) and not self.stats_reset_btn.winfo_manager():
            self.stats_reset_btn.pack(side="left", padx=(6, 0), after=self.stats_filter_btn)
        elif not (hidden_set or shown_set) and self.stats_reset_btn.winfo_manager():
            self.stats_reset_btn.pack_forget()

    def _stats_chips_show(self, chips):
        """1.57.99 (draft H): ``chips`` = [(kind, text)] of the filters set – one chip each, the row only with any."""
        texts = dict(chips)
        for kind in STATS_CHIPS:
            b = self.stats_chip_btns[kind]
            if kind in texts:
                b.configure(text=texts[kind])
                ui.glyph(b, "close")
                if not b.winfo_manager():
                    b.pack(side="left", padx=(0, 6))
            elif b.winfo_manager():
                b.pack_forget()
        on = bool(chips) and self.stats_nb.winfo_manager()
        if on and not self.stats_chips.winfo_manager():
            self.stats_chips.pack(fill="x")
        elif not on and self.stats_chips.winfo_manager():
            self.stats_chips.pack_forget()

    def _stats_chip_drop(self, kind):
        """1.57.99: a click on a chip – that filter back to "all"."""
        if kind == "farming":
            self._farming_set(False)
            self._rec_stale()
        else:
            var, choices = {"region": (self.stats_region_var, self._stats_regions),
                            "killer": (self.stats_killer_var, self._stats_killers),
                            "map": (self.stats_map_var, self._stats_maps_f),
                            "mode": (self.stats_mode_var, self._stats_modes)}[kind]
            var.set(choices[0][1])
            if kind == "mode":
                self._stats_mode_want = None
                self.settings.set("stats_mode", "")
        self._stats_render()

    def _stats_crumb_show(self):
        """1.57.99: above every part but the first: "‹ Übersicht" and the part's name."""
        title = self._stats_current_title()
        on = bool(title) and title != _("Übersicht") and self.stats_nb.winfo_manager()
        self.stats_crumb_var.set(title if on else "")
        if on and not self.stats_crumb.winfo_manager():
            self.stats_crumb.pack(fill="x")
        elif not on and self.stats_crumb.winfo_manager():
            self.stats_crumb.pack_forget()

    def _stats_empty_shown(self, empty: bool, set_up: bool):
        """1.11.14: no round yet – the note instead of the filter rows and the tabs (the button only while the
        match data were never set up)."""
        bar = self.stats_filter_btn.master
        if empty and self.stats_nb.winfo_manager():
            for w in (bar, self.stats_more_row, self.stats_chips, self.stats_crumb, self._stats_head, self.stats_nb):
                w.pack_forget()
            self.stats_empty.pack(fill="x", pady=(4, 0))
        elif not empty and not self.stats_nb.winfo_manager():
            self.stats_empty.pack_forget()
            bar.pack(fill="x")
            self._stats_head.pack(fill="x", pady=(0, 6))
            self.stats_nb.pack(fill="both", expand=True)
        if set_up and self.stats_empty_btn.winfo_manager():
            self.stats_empty_btn.pack_forget()
        elif not set_up and not self.stats_empty_btn.winfo_manager():
            self.stats_empty_btn.pack(anchor="w", pady=(8, 0))

    def _stats_more_toggle(self):
        self._stats_more_open = not self._stats_more_open
        self._stats_render()

    def _stats_filters_reset(self):
        """1.11.14: every filter of the statistics back to "all" (the box "Farming ausblenden" too – it is one
        setting for statistics, recordings and clips)."""
        for var, choices in ((self.stats_period_var, self._stats_periods), (self.stats_role_var, self._stats_roles),
                             (self.stats_region_var, self._stats_regions), (self.stats_killer_var, self._stats_killers),
                             (self.stats_map_var, self._stats_maps_f), (self.stats_mode_var, self._stats_modes)):
            var.set(choices[0][1])
        self._stats_mode_want = None
        self.settings.set("stats_mode", "")
        if self._farming_hidden():
            self._farming_set(False)
            self._rec_stale()
        self.settings.save()
        self._stats_more_open = False
        self._stats_render()

    # 1.38.53 (user: "auf Rounds 8 heute klicken soll es mir diese zeigen – genau gleich bei den anderen Kacheln"):
    # the tiles of the overview's "Heute" / "Diese Woche" → the statistics with the matching period, role and part
    TILE_PARTS = {"last": N_("Letzte Runden"), "farming": N_("Farming"), "wait": N_("Wartezeit"),
                  "bp": N_("Bloodpoints")}

    def _open_tile(self, key: str):
        """A tile's target "period:part:role" (overview.Fact.open) or "page:<key>": the other filters (region, killer,
        map, mode) are reset so that the rounds shown are the ones the tile counts. "Farming ausblenden" is only
        switched off (today's round count holds farming rounds), never on – it is one setting with the recordings."""
        kind, _sep, rest = str(key).partition(":")
        if kind == "page":
            self.qt.show_page(rest)
            return
        if kind == "asked":                      # FSC-0097: "Alle ansehen" – every open round, whatever was filtered
            self._stats_no_filter()
            kind = "rounds"
        if kind == "rounds":                     # 1.38.54: a record's rounds – the user's filters stay as they are
            try:
                ts = [float(t) for t in rest.split(",") if t]
            except ValueError:
                return
            if ts and not self._show_rounds(ts):
                self._log(_("Diese Runden sind durch die Filter der Statistik ausgeblendet."), "System")
            return
        if kind == "tab":                        # 1.38.54: a tile of the statistics – its part, filters kept
            part, _sep, role = rest.partition(":")
            title = self.TILE_PARTS.get(part)
            if title is None:
                return
            if role:
                self.stats_role_var.set(dict(self._stats_roles).get(role, self._stats_roles[0][1]))
            self.qt.show_page("stats")
            self._stats_select(_(title))
            self._stats_render()
            self._stats_render_tab()
            return
        part, _sep, role = rest.partition(":")
        title = self.TILE_PARTS.get(part)
        if title is None or kind not in dict(self._stats_periods):
            return
        pick = lambda var, choices, want: var.set(dict(choices).get(want, choices[0][1]))   # noqa: E731
        pick(self.stats_period_var, self._stats_periods, kind)
        pick(self.stats_role_var, self._stats_roles, role or "all")
        self._stats_no_more_filters()
        if kind == "day" and part in ("last", "farming") and role in ("", "all") and self._farming_hidden():
            self._farming_set(False)
            self._rec_stale()
        self.settings.save()
        self.qt.show_page("stats")
        self._stats_select(_(title))
        self._stats_render()
        self._stats_render_tab()

    def _stats_page(self, title, group, part):
        """A part of the statistics: a page in the notebook of ``group`` (STATS_GROUPS), drawn by method ``part``."""
        nb = self._stats_groups[group]
        page = ui.Frame(nb, padding=6)
        nb.add(page, text=title)
        self._stats_parts[str(page)] = (title, part)
        return page

    def _stats_current_page(self) -> str:
        """Path of the part on display: the open tab of the open group's notebook."""
        group = self.stats_nb.select()
        nb = next((nb for nb in self._stats_groups.values() if str(nb.master) == group), None)
        return nb.select() if nb is not None else ""

    def _stats_current_title(self) -> str:
        return self._stats_parts.get(self._stats_current_page(), ("", ""))[0]

    def _stats_select(self, what):
        """Open a part by its title ("Rekorde") or page path – the group's tab and the part's tab."""
        path = str(what)
        if path not in self._stats_parts:
            path = next((p for p, (title, _m) in self._stats_parts.items() if title == what), None)
        if path is None:
            return
        for nb in self._stats_groups.values():
            if path in nb.tabs():
                self.stats_nb.select(str(nb.master))
                nb.select(path)
                return

    def _stats_tree(self, parent, cols, height, select=False, multi=False):
        tf = ui.Frame(parent)
        tf.pack(fill="both", expand=True)
        t = ui.Treeview(tf, columns=[c[0] for c in cols], show="headings", height=height,
                         selectmode=("extended" if multi else "browse") if select else "none")
        for key, title, width, anchor in cols:
            t.heading(key, text=title, anchor=anchor, command=lambda k=key, tr=t: self._stats_sort_by(tr, k))
            t.column(key, width=width, anchor=anchor, stretch=key in ("map", "reg"))
        t.pack(side="left", fill="both", expand=True)
        return t

    def _stats_sort_by(self, tree, key):
        if tree is self.stats_kill:
            col, desc = self._kill_sort
            self._kill_sort = (key, not desc if col == key else key not in ("killer", "map"))
            self._stats_render()
            return
        if tree is not self.stats_maps:
            return
        col, desc = self._stats_sort
        self._stats_sort = (key, not desc if col == key else key != "map")
        self._stats_render()

    def _stats_region_name(self, code):
        if not code or code == history.NO_REGION:
            return _("ohne Region")
        return _(regions.NAMES.get(code, code))

    def _join_snapshot(self) -> SimpleNamespace:
        """CR-011 (code review): what a join reads, taken in the window's thread – the stats-join thread works on
        these copies, never on the live settings or the App's map index (the window changed them meanwhile)."""
        catalog = self.catalog
        return SimpleNamespace(hist=self._hist_path(), official=self._official_path(), catalog=catalog,
                               aliases=dict(self.settings.get("killer_aliases") or {}),
                               farm_region=self.settings.get("farming_region") or "",
                               farm_opp=set(self.settings.get("farming_opponents") or []),
                               deleted=official.deleted_rounds(self.settings.get("rounds_deleted")),
                               since=official.since_of(self.settings.get("matches_since")),
                               archived=os.path.exists(history.archive_path(self._hist_path(), history.ARCHIVE)))

    def _official_join(self, snap=None, strict=True):
        """The rounds (rounds.jsonl) with their official matches – the base of the statistics and the check.
        Rounds whose end was never detected count with the page's length once a match fits them. ``snap``
        (_join_snapshot): the copies to work on – taken now when not given."""
        snap = snap or self._join_snapshot()
        catalog = snap.catalog
        index = official.map_index(catalog.maps)          # CR-011: its own index, not the App's _off_index

        def map_id(name):
            return index.get(fold(name))

        def killer_of(name):
            return resolve_killer(name, snap.aliases)

        def played_killer(m):
            """The own killer of match ``m`` by its exact name, "" when it has none we would show – 1.8.36: also one
            not on our list yet ("Aeaiily" was read from the lobby instead)."""
            k = killer_of(m.character) if m.role == "killer" else ""
            return k if k in KILLERS or k.startswith("The ") else ""

        def with_partner(m):
            return bool(farm_opp and not m.custom and official.opponent_names(m) & farm_opp)
        # 1.57.174 (audit): strict – a file locked for a moment counted as empty, and that stayed until it changed
        all_rounds = history.load(snap.hist, strict=strict)
        lost_rounds = history.load_lost_rounds(snap.hist, strict=strict)
        farm_region = snap.farm_region
        farm_opp = snap.farm_opp                     # 1.8.73: farming partners by character
        for r in all_rounds + lost_rounds:           # skins / new killers: the user's assignment
            r.killer = killer_of(r.killer)
            if farm_region and r.region == farm_region:
                r.farming = True                     # 1.2.20: every round on that server region (display only)
        for r in lost_rounds:                        # lines from before 1.35 know only the label
            r.map_id = r.map_id or map_id(r.map) or ""
        matches = official.load(snap.official, strict=strict)
        candidates = all_rounds + lost_rounds
        tied, other = official.link(candidates, matches, map_id)
        official.whole_first(candidates, len(all_rounds), tied, map_id)
        fixed = official.correct_maps([(candidates[i], m) for i, m in tied.items()], map_id,
                                      lambda mid: catalog.maps[mid].label(1) if mid in catalog.maps else None)
        off = {}                                     # id(round) -> its official match
        rescued = []                                 # end never detected: counts with the page's length
        public_custom = []                           # 1.6.1: saved as custom game, a public match on the page
        deleted = official.deleted_starts(snap.deleted)
        for i, m in tied.items():
            r = candidates[i]
            if i >= len(all_rounds):
                seconds = official.rescued_seconds(r, m)
                if seconds is None or round(m.t) in deleted:     # FSC-0047: deleted by hand while it was too short
                    continue
                r.seconds = seconds
                rescued.append(r)
            off[id(r)] = m
            if with_partner(m):
                r.farming = True                     # 1.8.73: a match with a farming partner (display only, like
            if m.role:                               # the region) – the page knows it for sure (1.8.36: also over
                r.role = m.role                      # a lobby or result screen reading – user: "Rolle nicht sauber")
            if i < len(all_rounds) and r.custom and not m.custom and not r.farming:
                public_custom.append(r)              # before 1.5.5 instant (cross-play off) lobbies looked custom
            r.custom = m.custom
            if m.role == "survivor":
                r.killer = ""
            else:
                r.killer = played_killer(m) or r.killer        # exact name instead of the lobby reading (skins!)
        # a second "round" inside a match that already has one: a mid-match false detection – not counted
        ghost = official.phantoms(candidates[:len(all_rounds)], tied)
        phantoms = [all_rounds[i] for i in sorted(ghost)]
        kept = [r for i, r in enumerate(all_rounds) if i not in ghost]
        # 1.8.88: runs of short rounds against the same character – farming the lobby look missed (a suggestion)
        # 1.38.41: the run counts its rounds already marked as farming too (one "Ist Farming" must not make the
        # rest of the run vanish from the list); suggested are only the rounds not marked yet
        short_runs = [r for r in official.farming_runs([(r, off[id(r)]) for r in kept if id(r) in off
                                                        and not r.custom]) if history.normal(r)]
        # 1.57.144: every score category full – farming with cross-play on, which neither the lobby look nor a
        # run of short rounds finds (a suggestion like the runs)
        full_score = [r for r in kept if history.normal(r) and id(r) in off and official.full_score(off[id(r)])]
        # FSC-0026: a match without a round counts as one, made anew with every join and never written to rounds.jsonl.
        # What only Fog Scout knows (waiting time, region, system values …) stays None = unknown, never 0
        since = snap.since
        if since is None or snap.archived:           # FSC-0047: archived rounds must not come back as their matches
            since = min((max(r.t - official.LINK_AFTER, since or 0) for r in candidates), default=None)
        solo, overlapped = official.alone(matches, {id(m) for m in off.values()}, kept + rescued, map_id, since,
                                          snap.deleted, off)
        match_only = []
        for m in solo:
            mid = map_id(m.map) or ""
            label = catalog.maps[mid].label(1) if mid in catalog.maps else ""      # the page names no layout
            r = history.Round(m.t, m.seconds, mid, label or m.map, role=m.role, custom=m.custom)
            r.killer, r.match_only = played_killer(m), True
            r.farming = with_partner(m) or (not m.custom and official.full_score(m))
            off[id(r)] = m
            match_only.append(r)
        # the owner's decision (12/2026): what is only a suggestion for an own round counts as farming here at once –
        # nobody can mark these rounds by hand. The runs are found over all rounds, own ones in them stay as they are
        for r in official.farming_runs([(r, off[id(r)]) for r in kept + rescued + match_only
                                        if id(r) in off and not r.custom]) if match_only else ():
            if r.match_only:
                r.farming = True
        return SimpleNamespace(match_only=match_only, overlapped=overlapped,
                               rounds=sorted(kept + rescued + match_only, key=lambda r: r.t), off=off, tied=tied,
                               other=other, fixed=fixed, rescued=rescued, matches=matches, candidates=candidates,
                               phantoms=phantoms, public_custom=public_custom, short_runs=short_runs,
                               full_score=full_score)

    def _stats_render(self):
        t0 = time.perf_counter()
        try:
            self._stats_render_all()
        finally:
            self.root.note("Statistik: Auswahl berechnen", (time.perf_counter() - t0) * 1000)   # 1.8.67

    def _stats_render_all(self):
        j = self._joined()
        all_rounds, off, rescued = j.rounds, j.off, j.rescued
        self._stats_empty_shown(not all_rounds, bool(j.matches))
        self._off_only = {repr(r.t) for r in j.match_only}   # … nor these: only "Löschen" works on them
        self._off_rescued = {repr(r.t) for r in rescued}   # rows in "Letzte Runden" not in rounds.jsonl
        # region filter: the regions that occur (kept selected even if the list changes)
        wanted = next((c for c, lbl in self._stats_regions if lbl == self.stats_region_var.get()), None)
        self._stats_regions = [(None, _("Alle Regionen"))] + \
            [(c, self._stats_region_name(c)) for c in history.regions_used(all_rounds)] + \
            ([(history.NO_REGION, _("ohne Region"))] if any(not r.region for r in all_rounds) else [])
        if wanted not in [c for c, _lbl in self._stats_regions]:
            wanted = None
        self.stats_region_cb.configure(values=[lbl for _c, lbl in self._stats_regions])
        self.stats_region_var.set(dict(self._stats_regions)[wanted])
        period = next((k for k, lbl in self._stats_periods if lbl == self.stats_period_var.get()), "all")
        role = next((k for k, lbl in self._stats_roles if lbl == self.stats_role_var.get()), "all")
        killer = next((k for k, lbl in self._stats_killers if lbl == self.stats_killer_var.get()), None)
        self._stats_killers = [(None, _("Alle Killer"))] + [(k, killer_label(k))
                                                             for k in history.killers_used(all_rounds)]
        if killer not in [k for k, _lbl in self._stats_killers]:
            killer = None
        self.stats_killer_cb.configure(values=[lbl for _k, lbl in self._stats_killers])
        self.stats_killer_var.set(dict(self._stats_killers)[killer])
        wmap = next((k for k, lbl in self._stats_maps_f if lbl == self.stats_map_var.get()), None)
        self._stats_maps_f = [(None, _("Alle Maps"))] + [(m, shown(m)) for m in sorted({r.map for r in all_rounds},
                                                                                 key=lambda x: shown(x).lower())]
        if wmap not in [k for k, _lbl in self._stats_maps_f]:
            wmap = None
        self.stats_map_cb.configure(values=[lbl for _k, lbl in self._stats_maps_f])
        self.stats_map_var.set(dict(self._stats_maps_f)[wmap])
        since = history.period_start(period, time.time())
        hide = self._farming_hidden()                              # 1.11.5: the box "Farming ausblenden"
        rounds = history.select(all_rounds, since=since, region=wanted, role=role, killer=killer, map_label=wmap,
                                farming=False if hide else None)
        wmode = next((k for k, lbl in self._stats_modes if lbl == self.stats_mode_var.get()), None)
        self._stats_modes = [(None, _("Alle Modi"))] + [
            (k, _(MODE_LABELS[k]) if k in MODE_LABELS else lbl)
            for k, lbl in official.modes_seen(off[id(r)] for r in all_rounds if id(r) in off)]
        seen = [k for k, _lbl in self._stats_modes]
        if wmode is None and self._stats_mode_want in seen:     # the saved pick, once its mode is there
            wmode = self._stats_mode_want
        if wmode not in seen:
            wmode = None
        self.stats_mode_cb.configure(values=[lbl for _k, lbl in self._stats_modes])
        self.stats_mode_var.set(dict(self._stats_modes)[wmode])
        if len(self._stats_modes) > 1 and not self.stats_mode_cb.winfo_manager():
            self.stats_mode_cb.pack(side="left", padx=(8, 0), after=self.stats_map_cb)
        # 1.8.64: the farming tab's rounds – the same filters, but always the farming rounds (no role/killer)
        farm = history.select(all_rounds, since=since, region=wanted, role="farming", map_label=wmap)
        if wmode is not None:        # a round without the page's mode is not known to be in it
            rounds = [r for r in rounds if official.mode_key(off.get(id(r))) == wmode]
            farm = [r for r in farm if official.mode_key(off.get(id(r))) == wmode]
        fkey = (period, wanted, role, killer, wmap, wmode, hide)
        if fkey != self._stats_filter_key:                 # other filters: the round list starts short again
            self._stats_filter_key, self._stats_last_limit = fkey, LAST_ROUNDS_STEP
        self._stats_rounds_shown = rounds
        ids = {id(r) for r in rounds}
        # FSC-0026: a round whose end was never detected and whose match counts alone is counted that way
        alone = {id(off[id(r)]) for r in j.match_only}
        saved = {r.t for r in rescued} | {j.candidates[i].t for i, m in j.tied.items() if id(m) in alone}
        lost = [x for x in history.load_lost(self._hist_path()) if (since is None or x[0] >= since)
                and x[0] not in saved]
        # 1.24.2: (warnings, fixed) – the first in yellow, the second plain (before: one label with ⚠/✓ in front)
        notes = ([_("Nicht gezählt: {n} × Rundenende nicht erkannt (die nächste Map kam, bevor das Ende "
                    "erkannt wurde). Zuletzt: {map}, {when}.", n=len(lost), map=lost[-1][1],
                    when=time.strftime("%d.%m.%y %H:%M", time.localtime(lost[-1][0])))] if lost else [], [])
        n_saved = sum(1 for r in rescued if id(r) in ids)
        if n_saved:
            notes[1].append(_("{n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.",
                              n=n_saved))
        n_only = sum(1 for r in j.match_only if id(r) in ids)
        if n_only:
            notes[1].append(_("{n} × ohne Fog Scout gespielt, aus den Match-Daten gezählt. „Heute“ zählt sie nicht mit. "
                              "Farming wird hier an kurzen Serien gegen dieselben Gegner, vollen Punkten und "
                              "eingetragenen Farming-Gegnern erkannt.", n=n_only))
        ghosts = [r for r in j.phantoms if since is None or r.t >= since]
        if ghosts:
            notes[1].append(_("{n} × Map mitten im Match falsch erkannt (laut Stats-Seite lief da schon ein Match) – "
                              "nicht gezählt. Zuletzt: {map}, {when}.", n=len(ghosts), map=shown(ghosts[-1].map),
                              when=time.strftime("%d.%m.%y %H:%M", time.localtime(ghosts[-1].t))))
        pairs = [(r, off[id(r)]) for r in rounds if id(r) in off and (role == "custom" or not r.custom)]
        # 1.3.5: only the sub-tab on display is drawn now, the others when they are opened – with 5000 rounds all
        # of them together took 360 ms per filter click (system and trend alone 170 ms)
        self._stats_ctx = SimpleNamespace(rounds=rounds, pairs=pairs, off=off, period=period, notes=notes,
                                          all_rounds=all_rounds, farm=farm, role=role, hide=hide,
                                          set_up=bool(j.matches))
        self._stats_dirty = set(self._stats_parts)
        self._stats_filters_shown(sum((wanted is not None, killer is not None, wmap is not None, wmode is not None,
                                       hide)), period != "all" or role != "all")
        chips = []
        if wanted is not None:
            chips.append(("region", _("Region: {name}", name=dict(self._stats_regions)[wanted])))
        if killer is not None:
            chips.append(("killer", _("Killer: {name}", name=dict(self._stats_killers)[killer])))
        if wmap is not None:
            chips.append(("map", _("Map: {name}", name=dict(self._stats_maps_f)[wmap])))
        if wmode is not None:
            chips.append(("mode", _("Modus: {name}", name=dict(self._stats_modes)[wmode])))
        if hide:
            chips.append(("farming", _("Ohne Farming")))
        self._stats_chips_show(chips)
        self._stats_active = {"map": wmap, "killer": dict(self._stats_killers)[killer] if killer else None}
        self._stats_render_tab()

    def _stats_render_tab(self, page=None):
        """Draw a part of the statistics (``page`` = its path, default the one on display) for the current
        selection, if it has not been drawn for it yet."""
        c = self._stats_ctx
        if page is None:
            self._stats_crumb_show()
        path = self._stats_current_page() if page is None else str(page)
        if c is None or path not in self._stats_dirty:
            return
        self._stats_dirty.discard(path)
        title, part = self._stats_parts[path]
        t0 = time.perf_counter()
        getattr(self, part)(c)
        self.root.note("Statistik-Reiter: " + title, (time.perf_counter() - t0) * 1000)           # 1.8.67

    def _stats_part_dash(self, c):
        rounds, pairs, notes, all_rounds = c.rounds, c.pairs, c.notes, c.all_rounds
        warn, fixed = notes
        after = self.stats_dash
        for var, label, lines in ((self.stats_lost_var, self.stats_lost_label, warn),
                                  (self.stats_saved_var, self.stats_saved_label, fixed)):
            var.set("\n".join(lines))
            if lines:
                label.pack(anchor="w", after=after, pady=(6, 0))
                after = label
            else:
                label.pack_forget()
        set_up = c.set_up
        # 1.24.2: the tiles of the stats page left out – say why. They come from the pairs (custom games only with
        # the role filter "Custom Games"); 1.24.6 (second review): linked custom games alone get their own sentence
        # instead of none (1.24.5) or a wrong one (1.24.4)
        if rounds and not pairs:
            custom_linked = bool(c.off) and any(id(r) in c.off for r in rounds)   # 1.24.7: no links, no walk
            self.stats_data_var.set(
                _("Kills, Entkommen und Bloodpoints zählen hier ohne Custom Games – die Rolle „Custom Games“ zeigt "
                  "sie.") if custom_linked else
                _("In dieser Auswahl ist keine Runde einem Match der Stats-Seite zugeordnet – darum fehlen Kills, "
                  "Entkommen und Bloodpoints.") + self._official_behind_text() if set_up else
                _("Kills, Entkommen und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten "
                  "einrichten."))
            self.stats_data_row.pack(anchor="w", fill="x", after=after, pady=(12, 0))    # 1.24.7: the cards' gap
            self.stats_about_var.set(_(STATS_ABOUT_SHORT))
            if set_up and self.stats_data_btn.winfo_manager():
                self.stats_data_btn.pack_forget()
            elif not set_up and not self.stats_data_btn.winfo_manager():
                self.stats_data_btn.pack(anchor="w", pady=(4, 0))
        else:
            self.stats_data_row.pack_forget()
            self.stats_about_var.set(_(STATS_ABOUT_FULL))
        found = self._stats_farm_candidates()
        if found:
            self.stats_farm_var.set(_("{n} Runden sehen nach Farming aus: {reasons}. Zuletzt: {map}, {when}.",
                                      n=len(found), reasons=self._stats_farm_reasons(found), map=shown(found[-1].map),
                                      when=time.strftime("%d.%m.%y %H:%M", time.localtime(found[-1].t))))
            self.stats_farm_row.pack(anchor="w", fill="x", after=self.stats_dash, pady=(6, 0))
        else:
            self.stats_farm_row.pack_forget()
        self._stats_farm_rows(found)
        dash = dashboard.build(rounds, pairs, lambda k: killer_label(k), TREND_UNIT.get(c.period, "week"))
        dash.active = dict(getattr(self, "_stats_active", None) or {})
        if not all_rounds:
            dash.empty = _("Noch keine Runden gespeichert.")
        self._stats_recent_rows(c)
        self.stats_dash.data = dash
        self.stats_dash.dark = bool(self.settings.get("dark_mode", True))

    def _stats_part_maps(self, c):
        rounds, pairs = c.rounds, c.pairs
        roles = history.roles_per_map(rounds)               # rounds = killer + survivor + custom/unknown
        res = official.results(pairs, lambda r: r.map)
        rows = []
        for name, n, avg, _longest in history.per_map(rounds):
            g = res.get(name, {})
            rows.append((shown(name), n, *roles.get(name, (0, 0)), official.mean(g.get("kills")),
                         official.mean(g.get("escaped")), avg, official.mean(g.get("bp"))))
        col, desc = self._stats_sort
        idx = {"map": 0, "n": 1, "k": 2, "s": 3, "kills": 4, "esc": 5, "avg": 6, "bp": 7}[col]
        rows.sort(key=lambda r: r[0].lower() if idx == 0 else (-1 if r[idx] is None else r[idx]), reverse=desc)
        t = self.stats_maps
        t.delete(*t.get_children())
        for name, n, k, s_, kills, esc, avg, bp in rows:
            t.insert("", "end", values=(name, n, k, f"{kills:.2f}" if kills is not None else "–", s_,
                                        f"{esc:.0%}" if esc is not None else "–", fmt_duration(avg),
                                        _bp(bp) if bp is not None else "–"))

    def _stats_part_killers(self, c):
        rounds, pairs = c.rounds, c.pairs
        res = official.results([(r, m) for r, m in pairs if r.role == "killer"], lambda r: r.killer)
        t = self.stats_kill
        keep = t.selection()          # 1.55.3 (audit S-2): read before the rows go – the note being typed stayed
        t.delete(*t.get_children())
        runs = records.killer_streaks(rounds, c.off)            # 1.57.154: wins (3K+) in a row with each killer
        rows = []
        for name, n, avg, top in history.per_killer(rounds):
            ks = res.get(name, {}).get("kills") or []
            s = runs.get(name)
            rows.append((name, killer_label(name), n, sum(ks) / len(ks) if ks else None, ks.count(4) if ks else None,
                         s.best if s and s.rounds else None, s.current if s and s.rounds else None, avg, shown(top) if top else ""))
        rows = self._kill_rows_sorted(rows)
        for name, label, n, kills, four, best, cur, avg, top in rows:
            t.insert("", "end", iid=name, values=(label, n, f"{kills:.2f}" if kills is not None else "–",
                                                  four if four is not None else "–",
                                                  best if best is not None else "–", cur if cur is not None else "–",
                                                  fmt_duration(avg), top))
        if keep and t.exists(keep[0]):
            t.selection_set(keep[0])
        self._stats_alias_buttons()

    def _kill_rows_sorted(self, rows: list) -> list:
        """1.57.154: the rows of the part "Killer" ([(id, name, rounds, Ø kills, 4K, best, current, Ø s, map)]) in
        the order of the heading clicked last (``_kill_sort``) – a value not known ("–") always last."""
        col, desc = getattr(self, "_kill_sort", ("n", True))
        idx = {"killer": 1, "n": 2, "kills": 3, "four": 4, "best": 5, "cur": 6, "avg": 7, "map": 8}.get(col, 2)
        if idx in (1, 8):
            return sorted(rows, key=lambda r: str(r[idx]).lower(), reverse=desc)
        known = sorted((r for r in rows if r[idx] is not None), key=lambda r: r[idx], reverse=desc)
        return known + [r for r in rows if r[idx] is None]

    def _stats_part_bp(self, c):
        """1.6.3: bloodpoints per round and per hour – all, by role, by killer (filters apply)."""
        tiles = dashboard.bp_tiles(c.pairs, self._role_name)
        bal = dashboard.balance_tile(c.all_rounds, dashboard.bp_rate(c.pairs).per_round)     # 1.38.48
        self.stats_bp_tiles.data = tiles + ([bal] if bal is not None else [])
        self._bp_trend_render(c.pairs, TREND_UNIT.get(c.period, "week"), c.rounds)
        t = self.stats_bp
        t.delete(*t.get_children())
        for i, (group, b) in enumerate(dashboard.bp_rows(c.pairs, killer_label)):
            t.insert("", "end", iid=str(i), values=(
                group, b.rounds, dashboard._bp(b.per_round), dashboard._bp(b.per_hour) if b.per_hour else "–",
                dashboard._bp(b.per_hour_waiting) if b.per_hour_waiting else "–", dashboard._bp(b.bp)))

    def _bp_trend_render(self, pairs, unit, rounds=()):
        """1.7.1: Ø bloodpoints per round per hour / day / week above the bloodpoints table; 1.38.48 below it the
        balance read in the lobby after the rounds of the selection (a line: the last reading of each bucket)."""
        def label(b):
            if unit == "week":
                return _("KW {n}", n=datetime.date.fromtimestamp(b).isocalendar()[1])
            return time.strftime("%H:00" if unit == "hour" else "%d.%m.", time.localtime(b))

        per = {"hour": _("pro Stunde"), "day": _("pro Tag"), "week": _("pro Woche")}[unit]
        bars = []
        for b, bps in dashboard.bp_trend(pairs, unit):
            v = sum(bps) / len(bps) if bps else None
            bars.append((v, label(b), _("{when}: Ø {bp} BP · {n} Runden · Summe {sum}", when=label(b),
                                        bp=dashboard._bp(v), n=len(bps), sum=dashboard._bp(sum(bps))) if bps else ""))
        values = [v for v, _l, _t in bars if v is not None]
        top = max(values) if values else 0
        step = 10000 if top <= 40000 else 20000 if top <= 100000 else 50000
        while top // step > 40:                      # 1.57.174: one damaged value drew a tick per step up to it
            step *= 2
        hi = max(step, (int(top) // step + 1) * step) if values else 40000
        self.bp_trend.dark = bool(self.settings.get("dark_mode", True))
        self.bp_trend.draw({"bp": {
            "title": _("Ø Bloodpoints pro Runde {per}", per=per), "bars": bars, "max": hi,
            "ticks": [(v, dashboard._bp(v)) for v in range(0, hi + 1, step)],
            "last": dashboard._bp(values[-1]) if values else "",
            "empty": _("Keine Runden mit Bloodpoints in dieser Auswahl.")},
            "balance": self._balance_panel(rounds, unit, label, per)})

    @staticmethod
    def _balance_panel(rounds, unit, label, per) -> dict:
        """1.38.48: the panel "Blutpunkte-Stand" – a line from 0 to the next million above the highest reading (the
        cap of 5 million as a tick when it is in view)."""
        bars = [(v, label(b), _("{when}: Stand {bp} BP", when=label(b), bp=dashboard._bp(v)) if v is not None else "")
                for b, v in dashboard.balance_trend(rounds, unit)]
        values = [v for v, _l, _t in bars if v is not None]
        hi = max(1_000_000, (int(max(values)) // 1_000_000 + 1) * 1_000_000) if values else 1_000_000
        step = 1_000_000 if hi <= 6_000_000 else 2_000_000
        while hi // step > 40:
            step *= 2
        return {"title": _("Blutpunkte-Stand – letzter Wert {per}", per=per), "bars": bars, "kind": "line", "min": 0,
                "max": hi, "ticks": [(v, _("{n} Mio.", n=v // 1_000_000) if v else "0")   # short: the axis is 54 px
                                     for v in range(0, hi + 1, step)],
                "last": dashboard._bp(values[-1]) if values else "",
                "empty": _("Noch kein Blutpunkte-Stand gelesen – er kommt aus der Lobby nach der Runde.")}

    @staticmethod
    def _wait_text(r) -> str:
        """1.8.85 (user: "Wartezeit, wenn's instant ist, kann man das hinschreiben"): the measured search time; a
        farming round without one filled its lobby before a search time could be seen → "sofort"; else unknown."""
        if r.wait is not None:
            return fmt_duration(r.wait)
        return _("sofort") if r.farming and not r.custom and not r.match_only else "–"

    def _stats_part_farming(self, c):
        """1.8.64: the farming rounds of the selection – tiles (rounds, play time, bloodpoints) and the list."""
        farm, off = c.farm, c.off
        pairs = [(r, off[id(r)]) for r in farm if id(r) in off]
        self.stats_farm_note.set("" if farm else _("Keine Farming-Runden in dieser Auswahl."))
        tiles = []
        if farm:
            kills = [r for r in farm if r.role == "killer"]
            tiles = [Tile(_("Farming-Runden"), str(len(farm)),
                          _("{n} als Killer · {m} als Survivor", n=len(kills),
                            m=sum(1 for r in farm if r.role == "survivor"))),
                     Tile(_("Spielzeit"), dashboard.play_time(sum(r.seconds for r in farm)),
                          _("vom Map-Banner bis zum Rundenende"))]
            tiles += dashboard.bp_tiles(pairs, self._role_name)
        self.stats_farm_tiles.data = tiles
        t = self.stats_farm
        t.delete(*t.get_children())
        for r in sorted(farm, key=lambda r: r.t, reverse=True)[:self._stats_last_limit]:
            m = off.get(id(r))
            role = killer_label(r.killer) if r.role == "killer" and r.killer else self._role_name(r.role) or "–"
            if r.match_only:
                role += " · " + _("nur Match-Daten")
            t.insert("", "end", iid=t.free_iid(repr(r.t)), values=(
                time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), shown(r.map), fmt_duration(r.seconds),
                self._wait_text(r), role,
                _bp(m.bp) if m is not None and m.bp > 0 else "–",
                self._server_cell(r)))

    @staticmethod
    def _server_cell(r) -> str:
        """Server column: region · ping · 1.11.9 the receive gaps of the round ("3× Aussetzer"), "–" without."""
        if not r.region:
            return "–"
        text = _(regions.NAMES.get(r.region, r.region)) + (f" · {r.ping:.0f} ms" if r.ping is not None else "")
        if getattr(r, "stalls", None):
            text += " · " + _("{n}× Aussetzer", n=r.stalls)
        return text

    def _stats_part_records(self, c):
        self.stats_records_var.set("" if c.rounds else _("Noch keine Runden in dieser Auswahl."))
        self.stats_records.data = records.tiles(c.rounds, c.pairs, killer_label) if c.rounds else []

    def _stats_part_opponents(self, c):
        """1.8.46: how the survivors' matches ended (tiles) and the characters met (table)."""
        pct = lambda v: f"{v:.0%}" if v is not None else "–"
        counts = official.fates(c.pairs)
        tiles = []
        if counts:
            n_txt = _("{n} Survivor", n=sum(counts.values()))
            for title, keys in ((N_("Geopfert"), ("sacrificed",)), (N_("Getötet"), ("killed",)),
                                (N_("Aufgegeben"), ("abandoned", "gone")), (N_("Entkommen"), ("escaped",))):
                v = official.share(counts, *keys)
                tiles.append(Tile(_(title), pct(v), n_txt, frac=v))
            all_kills = [k for k in (official.kills(m) for _r, m in c.pairs) if k is not None]
            clean = official.clean_kills(c.pairs)
            tiles.append(Tile(_("Ø Kills ohne Aufgaben"), f"{sum(clean) / len(clean):.2f}" if clean else "–",
                              _("{n} von {total} Runden", n=len(clean), total=len(all_kills)),
                              frac=sum(clean) / len(clean) / 4 if clean else None))
        self.stats_opp_tiles.data = tiles
        found = {(o.name, o.role): o for o in official.opponents(c.pairs)}
        # 1.8.81 (user: "Slasher 38×, das kommt safe vom Farmen" → 1.8.73 took those rounds out of the normal
        # count, and a character met only while farming vanished from the table): the farming rounds of the same
        # filters in a column of their own – 1.11.5 only while "Farming ausblenden" keeps them out of the main
        # count (otherwise they are in it already)
        farm_pairs = [(r, c.off[id(r)]) for r in c.farm if id(r) in c.off] if c.hide else []
        farmed = {(o.name, o.role): o.n for o in official.opponents(farm_pairs)}
        keys = list(dict.fromkeys(list(found) + list(farmed)))
        keys.sort(key=lambda k: (-((found[k].n if k in found else 0) + farmed.get(k, 0)), k[1], k[0].lower()))
        self.stats_opp_var.set("" if keys else _("Noch keine Runden mit Daten der Stats-Seite in dieser Auswahl.")
                               + self._official_behind_text())
        t = self.stats_opp
        t.delete(*t.get_children())
        for key in keys:
            o = found.get(key) or official.Opponent(*key)
            name = killer_label(self._killer_of(o.name)) if o.role == "killer" else o.name
            t.insert("", "end", iid=f"{o.role}\t{o.name}",                    # 1.8.73: the right click knows the character
                     values=(name, self._role_name(o.role), o.n, pct(official.share(o.fates, "escaped")),
                                        pct(official.share(o.fates, "sacrificed")),
                                        pct(official.share(o.fates, "killed")),
                                        pct(official.share(o.fates, "abandoned", "gone")),
                                        farmed.get(key) or "–"))

    def _stats_part_builds(self, c):
        """1.8.48: perks, add-ons, offerings and powers/items of the own loadouts, and the four-perk builds."""
        rows = self._builds_rows(c)
        self.stats_build_var.set(rows["hint"])
        for t, values in ((self.stats_items, rows["items"]), (self.stats_builds, rows["builds"]),
                          (self.stats_pairs, rows["pairs"]),
                          (self.stats_emblems, rows["emblems"]), (self.stats_scores, rows["scores"])):
            t.delete(*t.get_children())
            for v in values:
                t.insert("", "end", values=v)
        self.stats_rating_var.set(rows["rating"])

    def _builds_rows(self, c) -> dict:
        """The Builds tab's rows for the selection ``c`` – 1.11.14: kept for the last BUILDS_KEPT selections (same
        matches, same join), so going back to a filter or tab costs nothing; worked out anew after a new round."""
        j = self._joined()
        key = (id(j), tuple(id(m) for _r, m in c.pairs))
        memo = self.__dict__.setdefault("_builds_memo", collections.OrderedDict())
        if key in memo and memo[key][0] is j:
            memo.move_to_end(key)
            return memo[key][1]

        def res(role, v):
            if v is None:
                return "–"
            return f"Ø {v:.2f}" if role == "killer" else f"{v:.0%}"

        def bp(v):
            return _bp(v) if v is not None else "–"

        n = builds.with_loadout(c.pairs)
        # 1.8.68 (user: "Statistik → Perk funktioniert nicht", screenshot: the hint with "All roles"): the hint said
        # "userscript 3" even when the saved matches have loadouts and only the selection leaves them out
        total = sum(1 for m in j.matches if builds.has_loadout(m))
        if n:
            hint = ""
        elif total:
            hint = _("{n} gespeicherte Matches haben ein Loadout, aber keines davon ist in dieser Auswahl. Custom Games "
                     "zählen nur mit dem Rollen-Filter „Custom Games“, Farming-Runden nicht mit „Farming ausblenden“, "
                     "Matches unter einer Minute, vor der ersten Fog-Scout-Runde oder gelöschte gar nicht.", n=total)
        else:
            hint = _("Noch keine Matches mit Loadout in dieser Auswahl – die Stats-Seite liefert es ab Userscript "
                     "Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).") \
                + self._official_behind_text()
        rated = builds.ratings(c.pairs)
        rows = {
            "hint": hint,
            "items": [(it.name, _(BUILD_KINDS[it.kind]), self._role_name(it.role), it.n, f"{it.share:.0%}",
                       res(it.role, it.mean), res(it.role, it.mean_without), bp(it.bp_mean), bp(it.bp_without))
                      for it in builds.items(c.pairs)],
            "pairs": [(it.name, self._role_name(it.role), it.n, f"{it.share:.0%}", res(it.role, it.mean),
                       res(it.role, it.mean_without), bp(it.bp_mean), bp(it.bp_without))
                      for it in builds.perk_pairs(c.pairs)],
            "builds": [(" · ".join(b.perks),
                        killer_label(self._killer_of(b.character)) if b.character else self._role_name(b.role),
                        b.n, res(b.role, b.mean)) for b in builds.builds(c.pairs)],
            "emblems": [(e.name, self._role_name(e.role), e.n, f"{_(QUALITY_LABELS[round(e.mean)])} ({e.mean:.1f})",
                         *(f"{e.share(q):.0%}" for q in ("Iridescent", "Gold", "Silver", "Bronze")))
                        for e in builds.emblems(c.pairs)],
            "scores": [(sc.name, self._role_name(sc.role), sc.n, f"{sc.mean:,.0f}".replace(",", "."), f"{sc.full:.0%}")
                       for sc in builds.scores(c.pairs)],
            "rating": (_("Killer-Wertung: {list}", list=" · ".join(f"{name} {n}×" for name, n in rated))
                       if rated else ""),
        }
        memo[key] = (j, rows)
        while len(memo) > BUILDS_KEPT:
            memo.popitem(last=False)
        return rows

    def _stats_mode_pick(self):
        """1.8.51 (user: "Merken"): the picked mode is saved and applies again after a restart."""
        key = next((k for k, lbl in self._stats_modes if lbl == self.stats_mode_var.get()), None)
        self._stats_mode_want = key
        self.settings.set("stats_mode", key or "")
        self.settings.save()
        self._stats_render()

    def _stats_part_sessions(self, c):
        """1.38.47: the sessions of the selection, newest first (records.session_rows)."""
        rows = records.session_rows(c.rounds, c.off)
        self.stats_sess_tiles.data = records.session_tiles(rows)
        t = self.stats_sess
        t.delete(*t.get_children())
        self._stats_sess_ts = {}
        for s in rows:
            a, b = time.localtime(s.start), time.localtime(s.end)
            when = time.strftime("%d.%m.%y %H:%M", a) + "–" + time.strftime(
                "%H:%M" if a[:3] == b[:3] else "%d.%m. %H:%M", b)
            roles = " · ".join(x for x in ((_("{n} K", n=s.killer) if s.killer else ""),
                                           (_("{n} S", n=s.survivor) if s.survivor else "")) if x) or "–"
            iid = repr(s.start)
            self._stats_sess_ts[iid] = [r.t for r in s.rounds]
            t.insert("", "end", iid=iid, values=(
                when, dashboard.play_time(s.end - s.start), len(s.rounds), dashboard.play_time(s.play_s), roles,
                f"{s.kills:.1f}" if s.kills is not None else "–",
                f"{s.escaped:.0%}" if s.escaped is not None else "–",
                _bp(s.bp) if s.bp_matches else "–", fmt_duration(s.wait) if s.wait is not None else "–",
                str(s.farming) if s.farming else "–"))

    def _stats_session_open(self, iid):
        """1.38.47: double-click on a session – Statistik › Letzte Runden with all its rounds marked."""
        ts = self._stats_sess_ts.get(str(iid))
        if ts:
            self._show_rounds(ts)

    def _stats_part_prestige(self, c):
        """1.38.49: the own characters of the selection with their prestige and level (builds.prestige_rows)."""
        j = self._joined()
        now = time.time()
        rows = builds.prestige_rows(j.matches, [m for _r, m in c.pairs])
        graded = builds.by_character(j.matches)                       # once – pace() per row on its own list
        self.stats_prestige_tiles.data = builds.prestige_tiles(j.matches, now, graded)   # 1.38.50: all, not filtered
        mains = set(builds.mains(j.matches).values())
        t = self.stats_prestige
        keep = [self._stats_prestige_names.get(i) for i in t.selection()]
        t.delete(*t.get_children())
        self._stats_prestige_names = {}
        for i, p in enumerate(rows):
            iid = str(i)
            self._stats_prestige_names[iid] = p.character
            per_week = builds.pace(graded.get(p.character, []), p.character, now)
            t.insert("", "end", iid=iid, values=(
                p.character + (" · " + _("Main") if p.character in mains else ""), self._role_name(p.role) or "–",
                p.prestige, p.level, builds.gain_text(p), p.matches,
                time.strftime("%d.%m.%y", time.localtime(p.last)), builds.pace_text(per_week),
                builds.eta_text(builds.next_prestige_eta(p.prestige, p.level, per_week), p.prestige)))
        self.stats_prestige_var.set("" if rows else _("Noch kein Prestige in dieser Auswahl – es kommt aus den "
                                                      "Match-Daten (Userscript ab Version 3).")
                                    + self._official_behind_text())
        pick = next((i for i, n in self._stats_prestige_names.items() if n in keep), None)
        if pick is None and rows:
            pick = "0"
        if pick is not None:
            t.selection_set(pick)
        self._stats_prestige_chart()

    def _stats_prestige_chart(self):
        """1.38.49: the line of the character marked in the prestige table – prestige + (level − 1) / 50 per bucket,
        the axis in whole prestige grades."""
        c = self._stats_ctx
        sel = self.stats_prestige.selection()
        name = self._stats_prestige_names.get(sel[0]) if sel else None
        unit = TREND_UNIT.get(c.period, "week") if c is not None else "week"
        per = {"hour": _("pro Stunde"), "day": _("pro Tag"), "week": _("pro Woche")}[unit]
        bars, last = [], None
        if name and c is not None:
            for b, grade in builds.prestige_series([m for _r, m in c.pairs], name, unit):
                when = _bucket_label(b, unit)
                if grade is None:
                    bars.append((None, when, ""))
                    continue
                p, lvl = last = grade
                bars.append((p + (lvl - 1) / builds.LEVELS, when,
                             _("{when}: Prestige {p} · Level {level}", when=when, p=p, level=lvl)))
        values = [v for v, _l, _t in bars if v is not None]
        lo = max(0, int(min(values) - 0.2)) if values else 0         # air below a value on a whole grade
        hi = int(max(values)) + 1 if values else 1
        step = max(1, -(-(hi - lo) // 5))
        self.prestige_trend.dark = bool(self.settings.get("dark_mode", True))
        self.prestige_trend.draw({"prestige": {
            "title": _("Prestige von {name} {per}", name=name, per=per) if name else _("Prestige"),
            "bars": bars, "kind": "line", "min": lo, "max": hi,
            "ticks": [(v, f"P{v}") for v in range(lo, hi + 1, step)],
            "last": f"P{last[0]} · {last[1]}" if last else "",
            "empty": _("Eine Zeile oben anklicken, um den Verlauf zu sehen.") if not name
            else _("Keine Matches mit Prestige in dieser Auswahl.")}})

    def _stats_part_trend(self, c):
        self._trend_render(c.pairs, TREND_UNIT.get(c.period, "week"))

    def _stats_part_sys(self, c):
        self._stats_sys_render(c.rounds, TREND_UNIT.get(c.period, "week"))

    def _stats_part_regions(self, c):
        rounds = c.rounds
        t = self.stats_regs
        t.delete(*t.get_children())
        pings = history.ping_by_region(rounds)
        for code, n, avg, share in history.per_region(rounds):
            p = pings.get(code)
            t.insert("", "end", values=(self._stats_region_name(code), n, fmt_duration(avg), f"{share:.0%}",
                                        f"{p:.0f} ms" if p is not None else "–"))
        self.stats_regs_now.set(self._regions_now_text(time.time()))
        conn = dashboard.connection(c.pairs)
        self.stats_conn_var.set("" if conn else _(
            "Keine Runden mit Ping oder Aussetzern und einem Ergebnis von der Stats-Seite in dieser Auswahl."))
        names = {"<40": _("Ping unter {n} ms", n=dashboard.PING_BANDS[0]),
                 "40-80": _("Ping {lo}–{hi} ms", lo=dashboard.PING_BANDS[0], hi=dashboard.PING_BANDS[1]),
                 ">80": _("Ping über {n} ms", n=dashboard.PING_BANDS[1]),
                 "stalls": _("mit Aussetzern"), "no_stalls": _("ohne Aussetzer")}
        t = self.stats_conn
        t.delete(*t.get_children())
        for key, res in conn:
            t.insert("", "end", iid=key, values=self._result_cells(names[key], res))

    @staticmethod
    def _result_cells(label, res, bp=False) -> tuple:
        """A row of a result table: label, killer rounds, Ø kills, survivor rounds, share escaped (, Ø BP)."""
        cells = (label, res.kills_n or "–", f"{res.kills:.2f}" if res.kills is not None else "–",
                 res.survivor_n or "–", f"{res.escape_share:.0%}" if res.escape_share is not None else "–")
        return cells + ((_bp(res.bp) if res.bp is not None else "–",) if bp else ())

    def _stats_part_form(self, c):
        """The result by weekday × time of day (dashboard.time_grids) and by the round's place in its session
        (records.session_form) – both from the rounds tied to a match of the stats page."""
        grids = dashboard.time_grids(c.pairs)
        dark = bool(self.settings.get("dark_mode", True))
        for heat, var, role, title in ((self.stats_heat_k, self.stats_heat_k_var, "killer",
                                        N_("Killer – Ø Kills nach Wochentag und Uhrzeit")),
                                       (self.stats_heat_s, self.stats_heat_s_var, "survivor",
                                        N_("Survivor – Anteil entkommen nach Wochentag und Uhrzeit"))):
            g = grids[role]
            heat.data, heat.dark = g, dark
            var.set(_(title) if g.rows else "")
        form = records.session_form(c.rounds, {id(r): m for r, m in c.pairs})
        known = any(f.kills_n or f.survivor_n for f in form)
        self.stats_form_var.set("" if known else _(
            "Noch keine Runden mit Ergebnis von der Stats-Seite in dieser Auswahl – Kills und Entkommen kommen von "
            "dort (Einstellungen → Match-Daten).") + self._official_behind_text())
        t = self.stats_form
        t.delete(*t.get_children())
        if known:
            for i, f in enumerate(form):
                label = _("{n}. Runde", n=i + 1) if i + 1 < records.FORM_SLOTS else \
                    _("ab der {n}. Runde", n=records.FORM_SLOTS)
                t.insert("", "end", iid=str(i), values=self._result_cells(label, f, bp=True))

    def _stats_part_survival(self, c):
        """How much of the match a survivor lived through (dashboard.survival), per map and per opposing killer."""
        s = dashboard.survival(c.pairs, lambda k: killer_label(self._killer_of(k)))
        n, mean = s["all"]
        self.stats_surv_var.set("" if n else _(
            "Noch keine Survivor-Matches mit Gesamtdauer in dieser Auswahl – die Stats-Seite liefert sie ab Userscript "
            "Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).")
            + self._official_behind_text())
        self.stats_surv_tiles.data = [Tile(_("Ø überlebt"), _("{share} des Matches", share=f"{mean:.0%}"),
                                           _("{n} Survivor-Matches", n=n), frac=mean)] if n else []
        for t, rows, label in ((self.stats_surv_maps, s["maps"], shown), (self.stats_surv_killers, s["killers"], str)):
            t.delete(*t.get_children())
            for name, k, share in rows:
                t.insert("", "end", values=(label(name), k, f"{share:.0%}"))

    def _stats_part_pace(self, c):
        """1.57.179: the time to the first hit, down and hook as killer – all of them, per killer and per map."""
        rounds = pace.killer_rounds(c.rounds)
        n = len(rounds)
        titles = (("hit", _("Erster Treffer")), ("down", _("Erster Down")), ("hook", _("Erster Haken")))
        text = "" if n else _("In dieser Auswahl ist keine Killer-Runde mit Verlauf.")
        # only with one killer: over several the comparison would mostly tell which of them were played lately
        both = pace.recent(rounds) if len({self._killer_of(r.killer) for r, _first in rounds}) == 1 else None
        if both:
            text = _("Deine letzten {n} Runden (davor): {times}", n=pace.RECENT, times=" · ".join(
                f"{title} {fmt_duration(both[0][k].median)} ({fmt_duration(both[1][k].median)})"
                for k, title in titles if both[0][k] and both[1][k]))
        self.stats_pace_var.set(text)
        every = pace.paces(rounds)
        self.stats_pace_tiles.data = [
            Tile(title, fmt_duration(p.median), _("Median, {n} Runden · meist {low}–{high}", n=p.n,
                                                  low=fmt_duration(p.low), high=fmt_duration(p.high)))
            for k, title in titles for p in (every[k],) if p]
        few = 0
        for t, key, label in ((self.stats_pace_killers, lambda r: r.killer and self._killer_of(r.killer), killer_label),
                              (self.stats_pace_maps, lambda r: r.map, shown)):
            t.delete(*t.get_children())
            rows, less = pace.groups(rounds, key)
            few += less
            for name, k, p in rows:
                t.insert("", "end", values=(label(name), k, *(fmt_duration(p[x].median) if p[x] else "–"
                                                              for x in pace.KINDS)))
        self.stats_pace_few.set(_("Killer und Maps mit weniger als {n} Runden stehen nicht in den Tabellen.",
                                  n=pace.MIN_ROUNDS) if few else "")

    def _regions_now_text(self, now) -> str:
        """1.38.31 (F7): "Um diese Tageszeit (18–21 Uhr) am schnellsten: Frankfurt – Wartezeit 1:12 (Median), 31 ms,
        8 Runden" from all own rounds (not the filter: a time of day needs every round); "" without enough."""
        try:
            block, rows = history.regions_at(self._joined().rounds, now)
        except Exception:
            return ""
        if not rows:
            return ""
        code, n, wait, ping = rows[0]
        span = f"{block:02d}–{(block + history.HOUR_BLOCK) % 24:02d}"
        text = _("Um diese Tageszeit ({span} Uhr) am schnellsten: {region} – Wartezeit {wait} (Median), {n} Runden",
                 span=span, region=self._stats_region_name(code), wait=fmt_duration(wait), n=n)
        if ping is not None:
            text += " · " + _("Ø {ping} ms", ping=f"{ping:.0f}")
        if len(rows) > 1:
            other = rows[1]
            text += " · " + _("danach {region} ({wait})", region=self._stats_region_name(other[0]),
                              wait=fmt_duration(other[2]))
        return text

    def _stats_part_wait(self, c):
        rounds = c.rounds
        ws = history.wait_summary(rounds)
        self.stats_wait_var.set("" if ws["count"] else _("Noch keine Wartezeiten in dieser Auswahl."))
        n_txt = _("{n} Runden", n=ws["count"])
        self.stats_wait_tiles.data = [Tile(_("Ø Wartezeit"), fmt_duration(ws["avg"]), n_txt),
                                      Tile(_("Median"), fmt_duration(ws["median"]), n_txt),
                                      Tile(_("Kürzeste"), fmt_duration(ws["min"]), ""),
                                      Tile(_("Längste"), fmt_duration(ws["max"]), "")] if ws["count"] else []
        by = next((k for k, lbl in self._stats_wait_groups if lbl == self.stats_wait_by_var.get()), "weekday")
        t = self.stats_wait
        t.delete(*t.get_children())
        for key, n, avg, shortest in history.wait_by(rounds, by):
            if by == "weekday":
                label = _(WEEKDAYS[key])
            elif by == "hour":
                label = f"{key:02d}–{key + history.HOUR_BLOCK:02d} " + _("Uhr")
            else:
                label = self._stats_region_name(key)
            t.insert("", "end", values=(label, n, fmt_duration(avg), fmt_duration(shortest)))
        self._wait_trend_render(rounds, TREND_UNIT.get(c.period, "week"))
        self._stats_wait_more(rounds)

    def _wait_trend_render(self, rounds, unit):
        """The median waiting time per hour / day / week below the table – one panel per role."""
        per = {"hour": _("pro Stunde"), "day": _("pro Tag"), "week": _("pro Woche")}[unit]
        series = dashboard.wait_trend(rounds, unit)
        data = {}
        for role, title in (("killer", N_("Killer – Median Wartezeit {per}")),
                            ("survivor", N_("Survivor – Median Wartezeit {per}"))):
            bars = []
            for b, g in series:
                v, n = g.get(role, (None, 0))
                when = _bucket_label(b, unit)
                bars.append((v, when, _("{when}: Median {time} · {n} Runden", when=when, time=fmt_duration(v), n=n)
                             if v is not None else ""))
            values = [v for v, _l, _t in bars if v is not None]
            top = max(values) if values else 0
            step = 60 if top <= 300 else 120 if top <= 600 else 300 if top <= 1500 else 600
            hi = max(step, (int(top) // step + 1) * step)
            data[role] = {"title": _(title, per=per), "bars": bars if values else [], "max": hi,
                          "ticks": [(v, fmt_duration(v)) for v in range(0, hi + 1, step)],
                          "last": fmt_duration(values[-1]) if values else "",
                          "empty": _("Keine Wartezeiten dieser Rolle in dieser Auswahl.")}
        self.wait_trend.dark = bool(self.settings.get("dark_mode", True))
        self.wait_trend.draw(data)

    def _stats_wait_more(self, rounds):
        """The tables under the waiting times: real wait against DBD's EST. per role, loading time per map and
        region (history.est_accuracy / load_by – the rounds of the page's filters)."""
        roles = {"killer": _("Killer"), "survivor": _("Survivor"), "": _("Alle Rollen")}
        t = self.stats_est
        t.delete(*t.get_children())
        rows = history.est_accuracy(rounds)
        for role, n, diff, near in rows:
            t.insert("", "end", values=(roles[role], n, signed_duration(diff), f"{near:.0%}"))
        t._dbdms_empty = "" if rows else _("Noch keine Runde mit Wartezeit und EST. in dieser Auswahl.")
        for t, by, name in ((self.stats_load_map, "map", shown), (self.stats_load_reg, "region", self._stats_region_name)):
            t.delete(*t.get_children())
            rows = history.load_by(rounds, by)
            for key, n, avg, med in rows:
                t.insert("", "end", values=(name(key), n, fmt_duration(avg), fmt_duration(med)))
            t._dbdms_empty = "" if rows else _("Noch keine Ladezeiten in dieser Auswahl.")

    def _stats_recent_rows(self, c):
        """1.57.99: the newest STATS_RECENT rounds of the selection on the first page (no buttons – the full list
        has them); double-click shows the recording like there."""
        t = self.stats_recent
        t.delete(*t.get_children())
        for r in sorted(c.rounds, key=lambda r: r.t, reverse=True)[:STATS_RECENT]:
            role = _("Custom Game") if r.custom else (killer_label(r.killer) if r.role == "killer" and r.killer
                                                      else self._role_name(r.role) or "–")
            if r.match_only:
                role += " · " + _("nur Match-Daten")
            t.insert("", "end", iid=t.free_iid(repr(r.t)),
                     values=(time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), shown(r.map),
                             fmt_duration(r.seconds), role, self._official_result(c.off.get(id(r)), r)))

    def _stats_part_last(self, c):
        rounds, off = c.rounds, c.off
        t = self.stats_last
        keep = t.selection()                     # the marked round stays marked (e.g. after changing its role)
        t.delete(*t.get_children())
        newest = sorted(rounds, key=lambda r: r.t, reverse=True)
        if len(newest) > self._stats_last_limit:          # 1.2.16: more on request instead of a silent cut at 100
            if not self.stats_more_btn.winfo_manager():
                self.stats_more_btn.pack(anchor="w", pady=(4, 0), before=self._stats_last_rr)
        elif self.stats_more_btn.winfo_manager():
            self.stats_more_btn.pack_forget()
        for r in newest[:self._stats_last_limit]:
            role = _("Custom Game") if r.custom else (killer_label(r.killer) if r.role == "killer" and r.killer
                                                      else self._role_name(r.role) or "–")
            if r.farming and not r.custom:
                role += " · " + _("Farming")
            if r.match_only:
                role += " · " + _("nur Match-Daten")
            t.insert("", "end", iid=t.free_iid(repr(r.t)),
                     values=(time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), shown(r.map),
                                                       fmt_duration(r.seconds),
                                                       self._wait_text(r), role,
                                                       self._official_result(off.get(id(r)), r),
                                                       self._server_cell(r)))
        kept = [k for k in keep if t.exists(k)]              # 1.5.4: every marked row stays marked
        if kept:
            t.selection_set(kept)
        self._stats_role_buttons()

    # ---- 1.57.176: the round report (roundreport)
    def _report_rounds(self) -> list:
        """The rounds of the selection with a course, newest first."""
        c = self._stats_ctx
        return sorted((r for r in (c.rounds if c else ()) if roundreport.has_course(r)), key=lambda r: -r.t)

    def _report_has(self, t) -> bool:
        return any(r.t == t for r in self._report_rounds())

    def _report_show(self, t):
        """The part "Rundenbericht" with the round that started at ``t``."""
        self._report_t = float(t)
        self.qt.show_page("stats")
        self._stats_select(_("Rundenbericht"))
        if self._stats_ctx is None:
            self._stats_render()
        self._report_again()

    def _report_step(self, step: int):
        """The next round with a course: +1 older, -1 newer."""
        if self._report_t in self._report_ts:
            i = self._report_ts.index(self._report_t) + step
            if 0 <= i < len(self._report_ts):
                self._report_t = self._report_ts[i]
                self._report_again()

    def _report_again(self):
        if self._stats_ctx is not None:
            self._stats_dirty.discard(self._stats_current_page())
            self._stats_part_report(self._stats_ctx)

    def _stats_part_report(self, c):
        """The chosen round, or the newest with a course when none is chosen or the filters hide it."""
        rounds = self._report_rounds()
        self._report_ts = [r.t for r in rounds]
        r = next((r for r in rounds if r.t == self._report_t), rounds[0] if rounds else None)
        t = self.stats_report
        t.delete(*t.get_children())
        self._report_times = {}
        self.stats_report_course.data = roundreport.course(r) if r is not None else None
        self.stats_report_course.dark = bool(self.settings.get("dark_mode", True))
        self.stats_report_tiles.data = roundreport.tiles(r) if r is not None else []
        i = self._report_ts.index(r.t) if r is not None else -1
        self.stats_report_older.configure(state="normal" if 0 <= i < len(rounds) - 1 else "disabled")
        self.stats_report_newer.configure(state="normal" if i > 0 else "disabled")
        if r is None:
            self._report_t = None
            self.stats_report_var.set("")
            self.stats_report_note.set(_("In dieser Auswahl ist keine Runde mit Verlauf."))
            t._dbdms_empty = ""
            return
        self._report_t = r.t
        role = _("Custom Game") if r.custom else (killer_label(r.killer) if r.role == "killer" and r.killer
                                                  else self._role_name(r.role) or "–")
        result = self._official_result(c.off.get(id(r)), r)
        self.stats_report_var.set(" · ".join(x for x in (
            time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), shown(r.map), role, fmt_duration(r.seconds),
            result if result != "–" else "") if x))
        self.stats_report_note.set(
            _("Klick auf die Zeitachse oder Doppelklick auf eine Zeile springt in die Aufnahme.")
            if self._stats_recording(r.t) is not None else _("Zu dieser Runde gibt es keine Aufnahme."))
        for k, (at, what, who) in enumerate(roundreport.lines(r)):
            self._report_times[str(k)] = at
            t.insert("", "end", iid=str(k), values=(fmt_duration(at), what, who))
        t._dbdms_empty = "" if r.events else _("Von dieser Runde sind nur die Punkte bekannt.")

    def _report_jump(self, second):
        """The recording of the round on display at ``second`` of the round: the events beside the video are read in a
        thread (the drive may sleep), then the page Aufnahmen opens there."""
        t = self._report_t
        r = next((r for r in self._report_rounds() if r.t == t), None)
        if second is None or r is None:
            return
        path = self._stats_recording(t)
        if path is None:
            self._log(_("Zu dieser Runde gibt es keine Aufnahme."), "System")
            return
        events = list(r.events or ())

        def run():
            from .moments import EVENTS_SUFFIX, load_game
            self.events.put(("call", self._report_open,
                             (t, roundreport.video_second(float(second), events, load_game(path + EVENTS_SUFFIX)))))
        threading.Thread(target=run, daemon=True, name="round-report").start()

    def _report_open(self, t, second):
        if self._report_t != t or self._quitting:                # another round was chosen meanwhile
            return
        if second is None:                                     # no (matching) events file: the recording from its start
            if self._stats_open_recording(t):
                self._log(_("Die Stelle ist in dieser Aufnahme nicht bekannt – sie öffnet ohne Sprung."), "System")
            return
        if not self._show_round_recording_at(t, second):
            self._log(_("Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet."), "System")

    def _stats_sys_render(self, rounds, unit):
        """Sub-tab System: averages, highest values (when and where) and the table by map/time/killer."""
        avg = history.sys_average(rounds)
        self.stats_sys_var.set("" if avg["n"] else _("Noch keine Systemwerte in dieser Auswahl (Tab Overlay → "
                                                     "Systemwerte einschalten)."))
        self.stats_sys_tiles.data = sys_tiles(avg) if avg["n"] else []
        peaks = history.sys_peaks(rounds)
        t = self.stats_sys_peaks
        t.delete(*t.get_children())
        for key, v, r in peaks:
            name, suffix = SYS_PEAK_ROWS[key]
            value = fmt_duration(v) if key in history.SYS_SUMS else (f"{v:.1f}" if "_used" in key else f"{v:.0f}") + suffix
            t.insert("", "end", values=(_(name), value, time.strftime("%d.%m. %H:%M", time.localtime(r.t)), shown(r.map)))
        if peaks:
            self.stats_sys_peaks_box.pack(fill="x", pady=(8, 0), after=self.stats_sys_tiles)
        else:
            self.stats_sys_peaks_box.pack_forget()
        by = next((k for k, lbl in self._stats_sys_groups if lbl == self.stats_sys_by_var.get()), "map")
        t = self.stats_sys
        t.delete(*t.get_children())

        def num(vals, key, unit=""):
            return f"{vals[key]:.0f}{unit}" if key in vals else "–"

        def secs(vals, key):
            return fmt_duration(vals[key]) if vals.get(key) else ("0" if key in vals else "–")
        for key, n, vals in history.sys_by(rounds, by):
            if by == "weekday":
                label = _(WEEKDAYS[key])
            elif by == "hour":
                label = f"{key:02d}–{key + history.HOUR_BLOCK:02d} " + _("Uhr")
            elif by == "killer":
                label = killer_label(key)
            else:
                label = key
            t.insert("", "end", values=(label, n, num(vals, "gpu_temp"), num(vals, "gpu_temp_max"),
                                        num(vals, "gpu_hot_max"), num(vals, "cpu_temp"), num(vals, "cpu_temp_max"),
                                        num(vals, "gpu_load", " %"), num(vals, "gpu_power"), secs(vals, "throttle_s"),
                                        num(vals, "core_max", " %"), num(vals, "cpu_power"),
                                        secs(vals, "cpu_throttle_s"), num(vals, "fps"), num(vals, "fps_low")))
        self._sys_trend_render(rounds, unit)

    def _sys_trend_render(self, rounds, unit):
        """Line under the System table: Ø GPU temperature per hour / day / week (dust, paste, fan over time)."""
        def label(b):
            if unit == "week":
                return _("KW {n}", n=datetime.date.fromtimestamp(b).isocalendar()[1])
            return time.strftime("%H:00" if unit == "hour" else "%d.%m.", time.localtime(b))

        per = {"hour": _("pro Stunde"), "day": _("pro Tag"), "week": _("pro Woche")}[unit]
        data = history.sys_trend(rounds, unit)
        bars = []
        for b, avgs, maxs, hots in data:
            if not avgs:
                bars.append((None, label(b), ""))
                continue
            v = sum(avgs) / len(avgs)
            tip = _("{when}: Ø {avg} °C · max {max} °C · {n} Runden", when=label(b), avg=f"{v:.0f}",
                    max=f"{max(maxs):.0f}", n=len(avgs))
            if hots:
                tip += " · " + _("Hotspot max {v} °C", v=f"{max(hots):.0f}")
            bars.append((v, label(b), tip))
        values = [v for v, _l, _t in bars if v is not None]
        lo = (int(min(values)) // 10 - 1) * 10 if values else 0      # degrees have no zero: axis around the data
        hi = (int(max(values)) // 10 + 1) * 10 if values else 100
        step = 10
        while (hi - lo) // step > 40:
            step *= 2
        last = values[-1] if values else None
        self.sys_trend.dark = bool(self.settings.get("dark_mode", True))
        self.sys_trend.draw({"temp": {
            "title": _("GPU-Temperatur – Ø {per}", per=per), "bars": bars, "kind": "line", "min": lo, "max": hi,
            "ticks": [(v, f"{v} °C") for v in range(lo, hi + 1, step)],
            "last": f"{last:.0f} °C" if last is not None else "",
            "empty": _("Noch keine GPU-Temperaturen in dieser Auswahl.")}})

    def _farming_box(self, parent):
        """1.11.5 (user: "die Filterung von Farming find ich kacke" → "überall mitzählen, Schalter zum
        Ausblenden"): the box "Farming ausblenden" – one per filter row (statistics, recordings, clips), all on the
        setting ``hide_farming``; a click on one sets the others. Off = farming rounds count like any other."""
        var = ui.BooleanVar(value=bool(self.settings.get("hide_farming", False)))
        boxes = self.__dict__.setdefault("_farming_vars", [])
        boxes.append(var)
        return ui.Checkbutton(parent, text=_("Farming ausblenden"), variable=var,
                              command=lambda v=var: self._farming_switch(v))

    def _farming_hidden(self) -> bool:
        return bool(self.settings.get("hide_farming", False))

    def _farming_set(self, on: bool):
        """The setting and every box, without drawing anything."""
        self.settings.set("hide_farming", bool(on))
        for v in getattr(self, "_farming_vars", ()):
            if bool(v.get()) != bool(on):
                v.set(bool(on))

    def _farming_switch(self, var):
        self._farming_set(bool(var.get()))
        self._stats_render()
        self._rec_stale()

    def _show_round(self, t: float) -> bool:
        """1.17.1: Statistik → Letzte Runden with the round that started at ``t`` marked and in view. False when the
        filters of the page hide it (the page opens all the same – the user's filters are not changed)."""
        return self._show_rounds([t])

    def _stats_no_more_filters(self):
        """Region, killer, map and mode back to all."""
        for var, choices in ((self.stats_region_var, self._stats_regions), (self.stats_killer_var, self._stats_killers),
                             (self.stats_map_var, self._stats_maps_f), (self.stats_mode_var, self._stats_modes)):
            var.set(choices[0][1])
        self._stats_mode_want = None
        self.settings.set("stats_mode", "")

    def _stats_no_filter(self):
        """Every round of all time ("Farming ausblenden" stays: it is one setting with the recordings)."""
        self.stats_period_var.set(dict(self._stats_periods)["all"])
        self.stats_role_var.set(dict(self._stats_roles)["all"])
        self._stats_no_more_filters()

    def _show_rounds(self, ts) -> bool:
        """1.38.47: Statistik → Letzte Runden with every round of ``ts`` (banner times) marked, the newest in view –
        more rows are loaded when one lies beyond the rows shown (a session from long ago). False when the filters
        hide all of them."""
        self.qt.show_page("stats")
        self._stats_select(_("Letzte Runden"))
        self._stats_render()
        c = self._stats_ctx
        if c is not None and ts:
            newest = sorted((r.t for r in c.rounds), reverse=True)
            oldest = min(ts)
            need = next((i + 1 for i, t in enumerate(newest) if t <= oldest), 0)
            if need > self._stats_last_limit:
                while self._stats_last_limit < need:
                    self._stats_last_limit += LAST_ROUNDS_STEP
                self._stats_render()
        self._stats_render_tab()
        iids = [repr(t) for t in ts if self.stats_last.exists(repr(t))]
        if not iids:
            self.stats_last.selection_set()        # FSC-0097: else the buttons below would change the rounds marked before
            self._stats_role_buttons()
            return False
        self.stats_last.selection_set(*iids)
        self.stats_last.see(max(iids, key=float))
        self._stats_role_buttons()
        return True

    def _stats_only_marked(self) -> bool:
        """FSC-0026: a marked row comes from match data alone – no line in rounds.jsonl that could be corrected."""
        only = getattr(self, "_off_only", ())
        return any(ui.iid_base(s) in only for s in self.stats_last.selection())

    def _stats_role_buttons(self):
        sel = self.stats_last.selection()
        rescued = getattr(self, "_off_rescued", ())
        may_delete = "normal" if sel and not any(ui.iid_base(s) in rescued for s in sel) else "disabled"
        state = "disabled" if self._stats_only_marked() else may_delete
        for b in self.stats_role_btns:
            b.configure(state=state)
        self.stats_round_killer_cb.configure(state="readonly" if state == "normal" else "disabled")
        self.stats_round_killer_btn.configure(state=state)
        self.stats_round_map_cb.configure(state="readonly" if state == "normal" else "disabled")
        self.stats_round_map_btn.configure(state=state)
        self.stats_delete_btn.configure(state=may_delete)
        ts = self._stats_selected_ts() if len(sel) == 1 else []          # 1.57.131: one round with a recording
        self.stats_play_btn.configure(state="normal" if ts and self._stats_recording(ts[0]) is not None
                                      else "disabled")
        self.stats_report_btn.configure(state="normal" if ts and self._report_has(ts[0]) else "disabled")
        marked, sel_row, hint = bool(sel), self.stats_sel, self.stats_sel_hint     # 1.17.1: bar only when marked
        if marked and not sel_row.winfo_manager():
            hint.pack_forget()
            sel_row.pack(side="left", fill="x")
        elif not marked and sel_row.winfo_manager():
            sel_row.pack_forget()
            hint.pack(side="left")

    def _stats_alias_buttons(self):
        sel = self.stats_kill.selection()
        free = bool(sel) and sel[0] not in KILLERS           # only names that are not a listed killer
        self.stats_alias_cb.configure(state="readonly" if free else "disabled")
        self.stats_alias_btn.configure(state="normal" if free else "disabled")
        killer = self._killer_of(sel[0]) if sel else ""      # 1.38.30: the note of the marked killer
        if killer != getattr(self, "_knote_for", None):
            self._knote_for = killer
            self.stats_knote_var.set(mapnotes.get(self.settings.get(mapnotes.KILLER_KEY), killer) if killer else "")
        self.stats_knote_entry.configure(state="normal" if killer else "disabled")
        self.stats_knote_btn.configure(state="normal" if killer else "disabled")
        self.stats_alias_clear.configure(state="normal" if self.settings.get("killer_aliases") else "disabled")

    def _stats_killer_note_save(self):
        """1.38.30 (F5): the note of the killer marked in "Killer" – shown in the game below the map's note as soon
        as this killer is the round's (own, or the lobby's as survivor); empty removes it."""
        killer = getattr(self, "_knote_for", "")
        if not killer:
            return
        notes = mapnotes.put(self.settings.get(mapnotes.KILLER_KEY), killer, self.stats_knote_var.get())
        self.settings.set(mapnotes.KILLER_KEY, notes)
        self._save_soon()
        self._log(_("Notiz zu {killer} gespeichert.", killer=killer_label(killer)) if killer in notes
                  else _("Notiz zu {killer} gelöscht.", killer=killer_label(killer)), "System")
        self._update_memo()

    def _stats_alias_set(self):
        """Marked name (skin, new killer) -> the killer picked in the list; applies to all rounds."""
        sel = self.stats_kill.selection()
        label = self.stats_alias_var.get()
        target = next((k for k in self._stats_alias_choices if killer_label(k) == label), None)
        if not sel or target is None:
            return
        key = fold_any(sel[0])                                   # CR-006: a name in any script, never ""
        if not key:
            return
        aliases = dict(self.settings.get("killer_aliases") or {})
        aliases[key] = target
        self.settings.set("killer_aliases", aliases)
        self._save_soon()
        self._log(_("„{name}“ zählt jetzt als {killer}.", name=sel[0], killer=killer_label(target)), "System")
        self.stats_alias_var.set("")
        self._stats_render()

    def _stats_alias_reset(self):
        if not self._ask(_("Zuordnungen löschen"), _("Alle eigenen Killer-Zuordnungen löschen?"),
                         self._stats_alias_reset, ok_text=_("Löschen"), danger=True):
            return
        self.settings.set("killer_aliases", {})
        self._save_soon()
        self._log(_("Killer-Zuordnungen gelöscht."), "System")
        self._stats_render()

    # ---- 1.8.73 (user: "Opponent … Slasher 38×, das kommt safe vom Farmen"): a farming partner by character
    def _stats_opp_selected(self) -> list:
        """The characters of the rows marked in "Gegner" (as the page names them)."""
        return [iid.split("\t", 1)[1] for iid in self.stats_opp.selection() if "\t" in iid]

    def _stats_opp_menu_items(self):
        """Right click in "Gegner": treat the marked characters as farming partners – every match with them
        counts as a farming round (also older ones) – or not any more."""
        marked = set(self.settings.get("farming_opponents") or [])
        items = []
        for name in self._stats_opp_selected():
            if name in marked:
                items.append(("opp_off:" + name, _("„{name}“ nicht mehr als Farming-Gegner", name=name), True))
            else:
                items.append(("opp_on:" + name, _("„{name}“ als Farming-Gegner (Runden mit diesem Charakter zählen als "
                                                  "Farming)", name=name), True))
        return items

    def _stats_opp_buttons(self):
        """1.57.131: "Als Farming-Gegner" for a marked character that is not one yet, "Nicht mehr …" for one that is."""
        marked = set(self.settings.get("farming_opponents") or [])
        names = self._stats_opp_selected()
        self.stats_opp_on_btn.configure(state="normal" if any(n not in marked for n in names) else "disabled")
        self.stats_opp_off_btn.configure(state="normal" if any(n in marked for n in names) else "disabled")

    def _stats_opp_buttons_act(self, on: bool):
        marked = set(self.settings.get("farming_opponents") or [])
        for name in self._stats_opp_selected():
            if (name in marked) != on:
                self._stats_set_farming_opponent(name, on)
        self._stats_opp_buttons()

    def _stats_opp_menu_act(self, ident):
        kind, _sep, name = str(ident).partition(":")
        if kind in ("opp_on", "opp_off") and name:
            self._stats_set_farming_opponent(name, kind == "opp_on")

    def _stats_set_farming_opponent(self, name: str, on: bool):
        """Add ``name`` to / remove it from the farming partners (setting farming_opponents); the join flags the
        rounds anew (display only – the recordings stay where they are, like the farming region)."""
        marked = [x for x in (self.settings.get("farming_opponents") or []) if x != name]
        if on:
            marked.append(name)
        self.settings.set("farming_opponents", marked)
        self._save_soon()
        if hasattr(self, "farm_opp_var"):
            self.farm_opp_var.set(self._farming_opponents_text())
        if on:
            j = self._joined()                       # the setting is part of its key: joined anew
            n = sum(1 for r in j.rounds if id(r) in j.off and r.farming and not r.custom
                    and name in official.opponent_names(j.off[id(r)]))
            self._log(Told(_("„{name}“ gilt jetzt als Farming-Gegner – {n} Runden zählen als Farming (auch ältere; "
                        "Aufnahmen bleiben, wo sie sind).", name=name, n=n), name), "System")
        else:
            self._log(Told(_("„{name}“ gilt nicht mehr als Farming-Gegner.", name=name), name), "System")
        self._stats_render()

    def _farming_opponents_text(self) -> str:
        """Who they are and how that is changed – their row in the settings has the name "Farming-Gegner" itself."""
        names = ", ".join(sorted(self.settings.get("farming_opponents") or []))
        return " · ".join(x for x in (names, _("Rechtsklick auf einen Charakter unter Statistik › Gegner.")) if x)

    def _stats_last_menu_items(self):
        """1.8.10: right click on "Letzte Runden" – role, farming, stats page, delete for the marked rounds."""
        sel = self.stats_last.selection()
        if not sel:
            return []
        may_delete = self.stats_delete_btn.instate(["!disabled"])         # not for rounds rescued from the stats page
        ok = may_delete and not self._stats_only_marked()
        n = len(sel)
        rec = []
        if n == 1:                         # 1.38.46: the round's recording right here (greyed out without one)
            ts = self._stats_selected_ts()
            has = bool(ts) and self._stats_recording(ts[0]) is not None
            rec = [("rec_show", _("Aufnahme zeigen"), has), ("rec_play", _("Aufnahme abspielen"), has),
                   ("rec_clip", _("Clip bearbeiten …"), has), None,
                   ("report", _("Rundenbericht"), bool(ts) and self._report_has(ts[0])), None]     # 1.57.176
        return rec + [("killer", _("Als Killer-Runde"), ok), ("survivor", _("Als Survivor-Runde"), ok),
                ("custom", _("Als Custom Game"), ok), None,
                ("farming", _("Farming an/aus"), ok), None,
                ("won", _("Als gewonnen zählen"), ok), ("lost", _("Als verloren zählen"), ok), None,   # 1.57.131
                ("site", _("Stats-Seite öffnen"), True), None,
                ("delete", _("Runde löschen") if n == 1 else _("{n} Runden löschen", n=n), may_delete)]

    def _stats_last_menu_act(self, ident):
        if ident in ("rec_show", "rec_play", "rec_clip"):
            ts = self._stats_selected_ts()
            if len(ts) == 1:
                {"rec_show": self._stats_open_recording, "rec_play": self._stats_play_recording,
                 "rec_clip": self._stats_clip_recording}[ident](ts[0])
        elif ident == "report":
            ts = self._stats_selected_ts()
            if len(ts) == 1:
                self._report_show(ts[0])
        elif ident in ("killer", "survivor", "custom"):
            self._stats_set_role(ident)
        elif ident == "farming":
            self._stats_toggle_farming()
        elif ident in ("won", "lost"):
            self._stats_set_verdict("W" if ident == "won" else "L")
        elif ident == "site":
            self._official_open(False)
        elif ident == "delete":
            self._stats_delete_round()

    def _stats_recording(self, t):
        """1.38.46: the path of the recording of the round at ``t`` (the page Aufnahmen pairs them by start time);
        None without one or without the recordings part."""
        find = getattr(self, "_recording_for", None)
        try:
            return find(float(t)) if find is not None else None
        except (TypeError, ValueError):
            return None

    def _stats_open_recording(self, t):
        """1.38.46: Statistik › Letzte Runden → the page Aufnahmen with the round's recording marked (double-click,
        Enter, right click „Aufnahme zeigen“). Without one: a line in the log, nothing else changes."""
        try:
            t = float(t)
        except (TypeError, ValueError):
            return False
        if self._stats_recording(t) is None:
            self._log(_("Zu dieser Runde gibt es keine Aufnahme."), "System")
            return False
        if not self._show_round_recording(t):
            self._log(_("Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet."), "System")
            return False
        return True

    def _stats_play_recording(self, t):
        """1.38.46: the round's recording in the default player – the page stays (like „Abspielen“ on Aufnahmen,
        only video files: the index is user-writable, audit SEC-5)."""
        path = self._stats_recording(t)
        if path is None:
            self._log(_("Zu dieser Runde gibt es keine Aufnahme."), "System")
            return
        if not path.lower().endswith(recindex.VIDEO_EXTS):
            self._log(Told(_("Keine Videodatei: {file}", file=os.path.basename(path)), os.path.basename(path)), "Fehler")
            return
        self._open(path)

    def _stats_clip_recording(self, t):
        """1.38.46: the clip editor on the round's recording – through the page Aufnahmen, where the editor takes
        the marked recording from."""
        if self._stats_open_recording(t):
            self._rec_clip()

    def _stats_selected_ts(self) -> list:
        """Banner times of the rows marked in "Letzte Runden" (1.5.4: several at once)."""
        out = []
        for iid in self.stats_last.selection():
            try:
                out.append(float(ui.iid_base(iid)))
            except ValueError:
                continue
        return out

    def _stats_set_role(self, role):
        """Correct the role of the rounds marked in "Letzte Runden" (detection wrong or unknown)."""
        ts = self._stats_selected_ts()
        if not ts:
            return
        try:
            done = history.set_role_many(self._hist_path(), ts, role)     # 1.55.5 (F2): one rewrite for all
        except OSError as e:
            self._log(_("Rolle konnte nicht gespeichert werden: {error}", error=e), "Fehler")
            return
        name = _("Custom Game") if role == "custom" else self._role_name(role)
        if len(done) == 1:
            r = done[0]
            self._log(_("Rolle für {map} ({when}) auf {role} geändert.", map=shown(r.map),
                        when=time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), role=name), "System")
        elif done:
            self._log(_("Rolle für {n} Runden auf {role} geändert.", n=len(done), role=name), "System")
        self._stats_render()

    def _stats_set_verdict(self, verdict):
        """1.57.131: the marked rounds of "Letzte Runden" as won ("W") / lost ("L") by hand – the same Round.verdict
        as the hotkeys "Runde gewonnen/verloren" (which take the newest round); clicked again when every marked
        round already says so, the own result goes. The official result always wins over it (records.result)."""
        ts = self._stats_selected_ts()
        if not ts:
            return
        rounds = {r.t: r for r in history.load(self._hist_path())}
        picked = [rounds[t] for t in ts if t in rounds]
        if not picked:
            return
        new = None if all(r.verdict == verdict for r in picked) else verdict
        try:
            done = history.set_verdict_many(self._hist_path(), [r.t for r in picked], new)
        except OSError as e:
            self._report_once("history", f"{e}")
            return
        if done:
            self._log(_("{n} Runden als gewonnen gezählt.", n=len(done)) if new == "W" else
                      _("{n} Runden als verloren gezählt.", n=len(done)) if new == "L" else
                      _("{n} Runden ohne eigenes Ergebnis.", n=len(done)), "Statistik")
        self._update_record()
        self._stats_render()

    def _stats_toggle_farming(self, ts=None, file="", place=""):
        """1.2.20: mark / unmark the rounds marked in "Letzte Runden" (or the rounds ``ts``, 1.8.60: a recording's
        right click) as farming rounds – all of them become farming unless every one already is (then all become
        normal). The recording follows (1.5.4)."""
        ts = ts or self._stats_selected_ts()
        if not ts:
            return
        rounds = {r.t: r for r in history.load(self._hist_path())}
        picked = [rounds[t] for t in ts if t in rounds]
        if not picked:
            return
        on = not all(r.farming for r in picked)
        try:
            done = history.set_farming_many(self._hist_path(), [r0.t for r0 in picked], on)   # 1.55.5 (F2): one rewrite
        except OSError as e:
            self._log(_("Rolle konnte nicht gespeichert werden: {error}", error=e), "Fehler")
            return
        self._rec_protect()                                      # which files wait for an upload: they keep their names
        for r in done:
            self.recorder.set_farming(r.t, on, file, **({"place": place} if place else {}))      # the recording moves into/out of "Farming"
        if len(done) == 1:
            r = done[0]
            when = time.strftime("%d.%m.%y %H:%M", time.localtime(r.t))
            self._log(_("{map} ({when}) zählt jetzt als Farming-Runde.", map=shown(r.map), when=when) if r.farming
                      else _("{map} ({when}) zählt wieder als normale Runde.", map=shown(r.map), when=when), "System")
        elif done:
            self._log(_("{n} Runden zählen jetzt als Farming-Runden.", n=len(done)) if on
                      else _("{n} Runden zählen wieder als normale Runden.", n=len(done)), "System")
        farm_region = self.settings.get("farming_region") or None
        if not on and any(r.region and r.region == farm_region for r in done):
            self._log(_("Hinweis: Runden auf {region} zählen laut Einstellung weiter als Farming.",
                        region=self._stats_region_name(farm_region)), "System")
        self._stats_render()

    def _stats_farm_candidates(self):
        """1.6.1: rounds saved as custom games that the stats page lists as public matches, 1.8.88: plus runs of
        short rounds against the same character (official.farming_runs), 1.57.144: plus the matches with every score
        category full (official.full_score) – none of them ignored, oldest first."""
        ignored = set(self.settings.get("farming_ignored") or [])
        j = self._joined()
        seen, out = set(), []
        for r in sorted(list(j.public_custom) + list(getattr(j, "short_runs", ()))
                        + list(getattr(j, "full_score", ())), key=lambda r: r.t):
            if repr(r.t) not in ignored and r.t not in seen:
                seen.add(r.t)
                out.append(r)
        return out

    def _stats_farm_reasons(self, found) -> str:
        """Why the candidates look like farming, for the hint and the question."""
        j = self._joined()
        ts = {r.t for r in found}
        custom = {r.t for r in j.public_custom if r.t in ts}
        n_custom = len(custom)
        runs = {r.t for r in getattr(j, "short_runs", ()) if r.t in ts and r.t not in custom}
        n_runs = len(runs)
        n_full = sum(1 for r in getattr(j, "full_score", ()) if r.t in ts and r.t not in custom and r.t not in runs)
        parts = []
        if n_custom:
            parts.append(_("{n} als Custom Game gespeichert, laut Stats-Seite aber öffentliche Matches (vor 1.5.5 "
                           "so erkannt)", n=n_custom))
        if n_runs:
            parts.append(_("{n} kurze Runden (bis {min} min) hintereinander gegen denselben Charakter", n=n_runs,
                           min=int(official.FARM_RUN_MAX_S // 60)))
        if n_full:
            parts.append(_("{n} mit allen vier Punktekategorien voll", n=n_full))
        return "; ".join(parts)

    def _stats_farm_why(self, r, custom: set | None = None, short: set | None = None) -> str:
        """1.38.41: the reason of one candidate, for its row (1.57.174: ``custom``/``short`` = their start times, handed
        in for a whole list – looked up anew for every row they cost a second with thousands)."""
        if custom is None or short is None:
            j = self._joined()
            custom, short = {x.t for x in j.public_custom}, {x.t for x in getattr(j, "short_runs", ())}
        if r.t in custom:
            return _("Custom Game, laut Stats-Seite öffentlich")
        if r.t in short:
            return _("kurze Serie, gleicher Gegner")
        return _("alle vier Punktekategorien voll")

    def _stats_farm_rows(self, found):
        """1.38.41: one row per candidate (newest first); the marked rows stay marked."""
        t = self.stats_farm_tree
        keep = t.selection()
        t.delete(*t.get_children())
        j = self._joined()
        off, custom, short = j.off, {x.t for x in j.public_custom}, {x.t for x in getattr(j, "short_runs", ())}
        for r in sorted(found, key=lambda r: -r.t):
            role = killer_label(r.killer) if r.role == "killer" and r.killer else self._role_name(r.role) or "–"
            if r.custom:
                role = _("Custom Game")
            m = off.get(id(r))
            opp = ", ".join(killer_label(o.name) if o.role == "killer" else o.name
                            for o in official.opponents([(r, m)])[:2]) if m is not None else "–"
            t.insert("", "end", iid=t.free_iid(repr(r.t)),
                     values=(time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), shown(r.map),
                                                       fmt_duration(r.seconds), role, opp or "–",
                                                       self._stats_farm_why(r, custom, short)))
        kept = [k for k in keep if t.exists(k)]
        if kept:
            t.selection_set(kept)

    def _stats_farm_pick(self, farming: bool):
        """1.38.41: the answer for the marked rows – "Ist Farming" marks them (custom dropped, the recordings
        follow), "Kein Farming" leaves them as they are and never suggests them again. No question: one click on
        rows the user picked, and "Farming an/aus" under "Letzte Runden" takes it back."""
        picked = {ui.iid_base(i) for i in self.stats_farm_tree.selection()}
        rounds = [r for r in self._stats_farm_candidates() if repr(r.t) in picked]
        if not rounds:
            return
        if farming:
            done = 0
            self._rec_protect()
            try:
                for r in history.set_farming_many(self._hist_path(), [r.t for r in rounds], True):   # 1.55.5 (F2)
                    self.recorder.set_farming(r.t, True)
                    done += 1
            except OSError as e:
                self._log(_("Runden nicht geändert: {error}", error=e), "Fehler")
            self._log(_("{n} Runden als Farming markiert.", n=done), "System")
        else:
            ignored = list(self.settings.get("farming_ignored") or []) + [repr(r.t) for r in rounds]
            self.settings.set("farming_ignored", ignored[-5000:])
            self._save_soon()
            self._log(_("{n} Runden bleiben normale Runden (kein Farming).", n=len(rounds)), "System")
        self._stats_render()

    def _stats_farm_found(self):
        """1.6.1: mark them all as farming rounds (that also drops "custom game"); the recordings follow."""
        found = self._stats_farm_candidates()
        if not found or not self._ask(_("Als Farming markieren"),
                                      _("{n} Runden als Farming-Runden markieren?", n=len(found)) + "\n\n"
                                      + self._stats_farm_reasons(found), self._stats_farm_found,
                                      ok_text=_("Markieren")):
            return
        done = 0
        self._rec_protect()
        try:
            for r in history.set_farming_many(self._hist_path(), [r.t for r in found], True):   # 1.55.5 (F2)
                self.recorder.set_farming(r.t, True)
                done += 1
        except OSError as e:
            self._log(_("Runden nicht geändert: {error}", error=e), "Fehler")
        self._log(_("{n} Runden als Farming markiert.", n=done), "System")
        self._stats_render()

    def _stats_farm_ignore(self):
        ignored = list(self.settings.get("farming_ignored") or [])
        ignored += [repr(r.t) for r in self._stats_farm_candidates()]
        self.settings.set("farming_ignored", ignored[-5000:])
        self._save_soon()
        self._stats_render()

    _restoring = False                       # FSC-0047: a backup is being merged in (SettingsTab._restore_ask)

    def _stats_held(self) -> bool:
        """FSC-0047: nothing can be deleted now – the files cannot be read (what is shown is then only what could be), or a
        backup is just being merged into them."""
        try:
            if self._restoring:
                return True
            history.load(self._hist_path(), strict=True)
            history.load_lost_rounds(self._hist_path(), strict=True)
            official.load(self._official_path(), strict=True)
        except OSError:
            return True
        return False

    def _delete_begin(self, ts, **new) -> bool:
        """FSC-0047: what is remembered of a deletion (``new``: settings) goes to the disk before the rounds that started at
        ``ts`` (None = all) do, together with what was there before: _delete_end or the next start takes it back when the
        rounds stay. False = not saved, nothing changed."""
        before = {k: self.settings.get(k) for k in ("rounds_deleted", "matches_since")}
        for k, v in {**new, "delete_open": {"t": ts, **before}}.items():
            self.settings.set(k, v)
        if self.settings.save():
            return True
        for k, v in {**before, "delete_open": None}.items():
            self.settings.set(k, v)
        return False

    def _delete_end(self, gone: bool):
        """The rounds of _delete_begin are gone, or they stay."""
        was = self.settings.get("delete_open")
        if not gone and isinstance(was, dict):
            self.settings.set("rounds_deleted", official.deleted_kept(was.get("rounds_deleted")))
            self.settings.set("matches_since", official.since_of(was.get("matches_since")))
        self.settings.set("delete_open", None)
        if not self.settings.save():
            self._save_soon()

    def _delete_resume(self):
        """At the start: a deletion the program did not get to the end of (closed in the middle of it)."""
        was = self.settings.get("delete_open")
        if not isinstance(was, dict):
            return
        try:
            there = {r.t for r in history.load(self._hist_path(), strict=True)}
        except OSError:
            return                                       # the next start asks again
        ts = was.get("t")
        self._delete_end(not (there & {t for t in ts if type(t) in (int, float)} if isinstance(ts, list) else there))

    def _stats_picked(self, ts, j=None) -> list:
        """The rounds that started at ``ts`` as a deletion means them: (start, map, from match data alone?, start of
        the official match or None)."""
        j, ts = j or self._joined(), set(ts)
        return [(r.t, r.map, r.match_only, j.off[id(r)].t if id(r) in j.off else None) for r in j.rounds if r.t in ts]

    def _stats_delete_round(self, picked=None):
        """Remove the rounds marked in "Letzte Runden" (e.g. a map read wrongly in the middle of a match). ``picked``
        (FSC-0047): what was marked when the question came (_stats_picked) – the answer deletes that or nothing."""
        if picked is None:
            if not self.stats_last.selection():
                return
            picked = self._stats_picked(self._stats_selected_ts())
            if not picked:                           # the list is older than the files
                self._stats_render()
                return
        if len(picked) == 1:
            t, name = picked[0][:2]
            when = time.strftime("%d.%m.%y %H:%M", time.localtime(t))
            question = _("Runde {what} aus der Statistik löschen?", what=f"{shown(name)} ({when})")
        else:
            question = _("{n} Runden aus der Statistik löschen?", n=len(picked))
        if not self._ask(_("Runde löschen"), question, lambda: self._stats_delete_round(picked),
                         ok_text=_("Löschen"), danger=True):
            return
        if self._stats_held():
            self._inform(_("Runde löschen"), _("Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. "
                                               "Später noch einmal versuchen."))
            return
        ts, j = {p[0] for p in picked}, self._joined()
        if self._stats_picked(ts, j) != picked:
            self._stats_render()
            self._inform(_("Runde löschen"), _("Nichts gelöscht: Diese Runden haben sich seit der Frage geändert. Bitte "
                                               "noch einmal auswählen."))
            return
        rounds = [r for r in j.rounds if r.t in ts]
        only = [r for r in rounds if r.match_only]               # FSC-0026: they have no line to remove
        stored = sorted(ts - {r.t for r in only})
        # FSC-0026: remembered, or their matches would come back as rounds of their own – by the start of the match when
        # it is known. FSC-0047: on the disk before the round goes, and taken back when it stays
        marks = [[j.off[id(r)].t, r.map_id, official.EXACT] if id(r) in j.off else [r.t, r.map_id] for r in rounds]
        error, gone = None, None
        if not self._delete_begin(stored, rounds_deleted=(official.deleted_kept(self.settings.get("rounds_deleted"))
                                                          + marks)[-official.DELETED_MAX:]):
            error = _("Die Einstellungen konnten nicht gespeichert werden – nichts geändert.")
        else:
            try:
                gone = (history.delete_many(self._hist_path(), stored) if stored else []) + only  # 1.55.5 (F2): one rewrite
            except OSError as e:
                error = e
            finally:
                self._delete_end(gone is not None)
        if error is not None:
            self._log(_("Runde konnte nicht gelöscht werden: {error}", error=error), "Fehler")
            return
        if len(gone) == 1:
            self._log(_("Runde gelöscht: {map} ({when}).", map=shown(gone[0].map),
                        when=time.strftime("%d.%m.%y %H:%M", time.localtime(gone[0].t))), "System")
        elif gone:
            self._log(_("{n} Runden gelöscht.", n=len(gone)), "System")
        self._stats_render()

    def _stats_set_killer(self):
        """Killer of the rounds marked in "Letzte Runden" (wrongly read, or the round was counted as survivor)."""
        ts = self._stats_selected_ts()
        target = next((k for k in self._stats_alias_choices if killer_label(k) == self.stats_round_killer_var.get()),
                      None)
        if not ts or target is None:
            return
        try:
            changed = history.set_killer_many(self._hist_path(), ts, target)       # 1.55.5 (F2): one rewrite
            r = changed[-1] if changed else None
        except OSError as e:
            self._log(_("Killer konnte nicht gespeichert werden: {error}", error=e), "Fehler")
            return
        if r is not None:
            self._log(_("Killer für {map} ({when}) auf {killer} gesetzt.", map=shown(r.map),
                        when=time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), killer=killer_label(target)),
                      "System")
        self.stats_round_killer_var.set("")
        self._stats_render()

    def _stats_set_map(self):
        """1.38.26 (F3): the map of the rounds marked in "Letzte Runden" – a banner read as the wrong map. The
        recording keeps its file name; statistics, overlay record and the official join follow the new map."""
        ts = self._stats_selected_ts()
        target = next((m for m in self._stats_map_choices if m.title == self.stats_round_map_var.get()), None)
        if not ts or target is None:
            return
        try:
            changed = history.set_map_many(self._hist_path(), ts, target.id, target.name)   # 1.55.5 (F2): one rewrite
        except OSError as e:
            self._log(_("Map konnte nicht gespeichert werden: {error}", error=e), "Fehler")
            return
        for r in changed:
            self._log(_("Map der Runde vom {when} auf {map} gesetzt.",
                        when=time.strftime("%d.%m.%y %H:%M", time.localtime(r.t)), map=target.name), "System")
        self.stats_round_map_var.set("")
        self._stats_render()

    def _dash_clicked(self, value):
        """1.2.16: a click on the dashboard filters – a map bar sets the map, a heatmap cell map and killer."""
        if value and value[0] == "open":               # 1.57.77: "Details" of a block – the part with the full view
            self._stats_select(_(value[1]))
            return
        if value and value[0] == "killer":             # 1.57.99 (draft H): a killer row filters by that killer
            if value[1] in [lbl for _k, lbl in self._stats_killers]:
                self.stats_killer_var.set(value[1])
                self._stats_render()
            return
        if not value or value[0] not in ("map", "cell"):
            return
        labels = dict(self._stats_maps_f)
        if value[1] in labels:
            self.stats_map_var.set(labels[value[1]])
        if value[0] == "cell" and value[2] in [lbl for _k, lbl in self._stats_killers]:
            self.stats_killer_var.set(value[2])
        self._stats_render()

    def _stats_more_rounds(self):
        self._stats_last_limit += LAST_ROUNDS_STEP
        self._stats_render()

    def _stats_clear(self):
        from . import backups
        both = (history.FILE, history.ARCHIVE)           # 1.57.174: a clearing that stopped at the archive goes on
        if not any(os.path.exists(os.path.join(self.data_dir, name)) for name in both) \
                and not self._joined().match_only:       # FSC-0047: rounds from match data alone are rounds too
            self._inform(_("Alle Runden löschen"), _("Es sind keine Runden gespeichert."))    # 1.23: said nothing
            return
        if not self._ask(_("Alle Runden löschen"), _("Alle gespeicherten Runden löschen? Vorher wird eine Kopie in "
                                                     "{folder}/ angelegt.", folder="backup"), self._stats_clear,
                         ok_text=_("Alle löschen"), danger=True):
            return
        if self._stats_held():
            self._inform(_("Alle Runden löschen"), _("Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. "
                                                     "Später noch einmal versuchen."))
            return
        self._backup_done(backups.snapshot(self.data_dir, tag="vorher", files=both))    # 1.8.80: one more copy first
        if not all(backups.saved(self.data_dir, name) for name in both):          # 1.46.4: no copy, no clearing
            self._inform(_("Alle Runden löschen"), _("Die Kopie in {folder}/ konnte nicht angelegt werden – die "
                                                     "Runden bleiben gespeichert.", folder="backup"))
            return
        # FSC-0047: the matches of the rounds must not come back as rounds of their own – on the disk before they go
        if not self._delete_begin(None, matches_since=time.time()):
            self._inform(_("Alle Runden löschen"), _("Die Einstellungen konnten nicht gespeichert werden – nichts geändert."))
            return
        cleared = False
        try:
            cleared = history.clear(self._hist_path())
        finally:                                         # nothing is gone: their matches count as before
            self._delete_end(cleared or not os.path.exists(self._hist_path()))
        if not cleared:
            self._stats_render()
            self._inform(_("Alle Runden löschen"), _("Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. "
                                                     "Später noch einmal versuchen."))
            return
        self._stats_render()
        self._log(_("Rundenverlauf gelöscht."), "System")

    # ---------------------------------------------------------- round history (tab Statistik)
    def _hist_open(self, map_id, variant, source, lobby=None):
        """A map was detected: a round starts. An open round whose end was never detected is dropped
        (its length would be wrong). ``lobby``: what the worker saw of the lobby (1.8.71) – used when no lobby was
        confirmed here (a "search" event after "found" drops it, a lobby that fills in seconds is never confirmed)."""
        m = self.catalog.maps.get(map_id)
        now = time.time()
        old = self._hist
        self._score_now, self._score_full = {}, ()          # 1.57.56: a new round – no points counted yet
        self._update_score()
        if old is not None and history.should_record(now - old["t"]):
            # its end was never detected: note it, do not count it (1.57.192: kept and tried again when locked)
            known = {k: v for k, v in old.items() if k in history.LOST_KEYS}
            known.update(sys=self._sysrec.summary() if self._sysrec else None)
            if self._hist_write(old["t"], True, lambda: history.append_lost(self._hist_path(), old["t"], old["map"],
                                                                            "banner", **known)):
                self._log(_("Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.", map=old["map"]),
                          "Erkennung")
        self._game_log = []                          # 1.57.135: the game's events of this round (TimersCard._game_note)
        self._hist = {"t": now, "map_id": map_id, "map": m.label(variant) if m else map_id,
                      "region": "", "source": source}
        self._hist_retry()                           # FSC-0087: the round is known first – that can take its time
        self._sysrec = sysinfo.SysRecorder()          # system values during this round
        self.bloodpoints.round_started(now)           # 1.13: the balance read in the lobby is the one before
        f = self._queue.get("found")                  # the lobby this match came from (once, max. 15 min old)
        brief = f is None and lobby is not None
        f = f or lobby
        farm_on = bool(self.settings.get("farming_crossplay", True))
        if f is not None and 0 <= now - f.t <= 900:
            if brief:
                self._log(_("Lobby nur kurz gesehen – Rolle und Crossplay von dort, ohne Wartezeit."), "Erkennung")
            # 1.8.36 (user: "Farming-Runden rutschen immer noch als normale Runden in die Statistik"): cross-play
            # off makes a farming round even when the lobby looked like a custom game (READY without countdown –
            # an instant lobby); the stats page decides later: a public match is farming, a custom game stays one
            self._hist.update(wait=f.wait, role=f.role or "", custom=f.custom, killer=f.killer,
                              farming=bool(f.crossplay_off) and farm_on, est=getattr(f, "est", None))
            self._queue = dict(self._queue, found=None, used=f)
            if self._hist["farming"] and f.custom:
                self._log(_("Crossplay war aus, die Lobby sah aus wie ein Custom Game – die Runde zählt als "
                            "Farming-Runde, sobald die Stats-Seite sie als öffentliches Match zeigt."), "Erkennung")
            elif self._hist["farming"]:
                self._log(_("Crossplay war aus – die Runde zählt als Farming-Runde."), "Erkennung")
            elif farm_on and f.custom:               # 1.5.5: say why a round is no farming round (user diagnosis)
                self._log(_("Als Custom Game erkannt – die Runde zählt nicht als Farming (unter „Letzte Runden“ "
                            "mit „Farming an/aus“ korrigierbar)."), "Erkennung")
        elif farm_on and (self._queue.get("crossplay_off") or f is not None):
            self._log(_("Keine Lobby zur Runde ({why}) – sie zählt nicht als Farming.",
                        why=_("Lobby zu alt") if f is not None else _("Lobby nicht gesehen")), "Erkennung")
        # 1.57.174: the lobby is over – "in the lobby" stayed for the YouTube pause long after the round
        self._queue = dict(self._queue, state="idle")
        ml, self._match_load = getattr(self, "_match_load", None), None      # (match start, loading time) once
        if ml is not None and 0 <= now - ml[0] <= LOAD_TO_BANNER_S:
            self._hist["load"] = ml[1]
        self._inputs_round_start()                  # 1.39.1: nothing from before the round
        self.recorder.start_round(t=now, map_id=map_id, label=self._hist["map"], role=self._hist.get("role", ""),
                                  killer=self._hist.get("killer", ""),         # 1.4: OBS records the round
                                  farming=bool(self._hist.get("farming"))      # 1.4.2: goes first when room is needed
                                  and not self._hist.get("custom"))

    def _hist_decision(self, d):
        """The banner decision that opened the round (worker "detected"): name fit, pictures read, unsure, seconds
        from the first sight of the banner – stored with the round for the diagnosis (diagnose.detection_health)."""
        rec = self._hist
        if rec is None:
            return
        fit, frames, latency = d.get("name_fit"), d.get("frames"), d.get("latency")
        if isinstance(fit, (int, float)) and not isinstance(fit, bool):
            rec["fit"] = round(float(fit), 2)
        if isinstance(frames, int) and not isinstance(frames, bool):
            rec["frames"] = frames
        rec["unsure"] = bool(d.get("unsure"))
        if isinstance(latency, (int, float)) and not isinstance(latency, bool) and latency >= 0:
            rec["latency"] = round(float(latency), 2)

    def _update_score(self):
        """1.57.56: the line "Punkte" of the element Infos – the counted points of the round on display (setting
        overlay.show_score; nothing before the first counted event or without a round)."""
        overlay = getattr(self, "overlay", None)
        if overlay is None:
            return
        on = self.settings["overlay"].get("show_score", True) and self.settings.get("score_track", True)
        totals = getattr(self, "_score_now", None) or {}
        overlay.set_score(scoreview.for_overlay(totals, getattr(self, "_score_full", ()),
                                                self.settings["overlay"].get("score_style", scoreview.DEFAULT_STYLE),
                                                self.settings["overlay"].get("score_dir", "auto"))
                          if on and totals else ())

    def _score_icons_load(self):
        """1.57.67: the category icons taken from the user's own screen (scoreicons, cache/score_icons) for the
        overlay's rings – at the start and whenever the worker saved a new one."""
        from . import scoreicons
        try:
            scoreview.set_learned(scoreicons.load(self.data_dir))
        except Exception:
            logging.getLogger("fogscout").exception("Score-Icons")
        self._update_score()

    def _score_event(self, d):
        """1.57.56: the worker's points per category of the round on display (``final`` at its end, just before
        "match_end") – kept for the round and said once in the log."""
        totals = {c: int(v) for c, v in (d.get("totals") or {}).items()
                  if isinstance(v, (int, float)) and not isinstance(v, bool)}
        self._score_now = totals
        self._score_full = tuple(d.get("full") or ())
        self._update_score()
        if not d.get("final") or not totals:
            return
        rec = self._hist
        if rec is not None:
            rec["score"] = totals
            rec["points"] = history.course(rec["t"], d.get("log"), history.MAX_POINTS)     # 1.57.145
        self._log(_("Punkte dieser Runde (gezählt, oben rechts): {points}",
                    points=" · ".join(f"{c.capitalize()} {v}" for c, v in totals.items())), "Erkennung")

    def _game_round_end(self, rec=None):
        """1.57.135: the round's game events (TimersCard._game_note) to its recording – the recorder keeps them only
        while it records this round; the log closes until the next round opens. 1.57.145: and to the round itself
        (``rec``, history.Round.events) – with or without a recording."""
        game, self._game_log = getattr(self, "_game_log", None) or [], None
        if rec is not None:
            rec["events"] = history.course(rec["t"], [e for e in game if e[1] in history.EVENT_KINDS],
                                           history.MAX_EVENTS)
        if game:
            self.recorder.events(game)

    def _hud_event(self, d):
        """1.57.134: the survivor list's last confirmed states when the round ended (just before "match_end") – kept
        with the round as counts and states only, measured against the stats page in the diagnosis; 1.57.146: the
        round's result while the page has none (roundresult.screen)."""
        rec = self._hist
        # 1.57.143 (user: Dead Dawg played as survivor, filed as killer – queued as killer meanwhile, left through
        # SPECTATE so no result screen): the role the strokes' place told (hookstate.Tracker.role) beats the lobby's;
        # a later result screen still beats both (_hist_close / _result_role)
        role = d.get("role")
        if rec is not None and role in history.ROLES and rec.get("role") != role:
            rec["role"] = role
            if role == "survivor":
                rec["killer"] = ""                 # the lobby's killer was the user's own queue, not this round's
            self._log(_("Survivor-Liste im Match: gespielt als {role} (nicht wie in der Lobby gelesen).",
                        role=self._role_name(role)), "Erkennung")
        states = [s if s in history.HUD_STATES else None for s in (d.get("states") or [])][:4]
        if rec is None or not states or not self.settings.get("hud_result", True):    # the list is read for the hooks too
            return
        rec["hud"] = {"dead": states.count("dead"), "escaped": states.count("escaped"), "own": states[0],
                      "looks": int(d.get("looks") or 0)}
        if len(states) == 4:                       # 1.57.147: every row's end, for the killer's result (roundresult)
            rec["hud"]["rows"] = states

    def _hist_follow(self, map_id, label):
        """1.8.39 (QA audit): the map on display changed while a round is open – a later banner frame read the other
        layout (Coal Tower I → II), or the user corrected it (layout button, a map picked). Before, the round and
        its recording kept the first reading; now both follow, without a new round or a new recording."""
        rec = self._hist
        if rec is None or (rec.get("map_id"), rec.get("map")) == (map_id, label):
            return
        old = rec.get("map")
        rec.update(map_id=map_id, map=label)
        self.recorder.relabel(map_id=map_id, label=label)
        self._log(_("Runde gilt jetzt für {map} (vorher {old}).", map=label, old=old), "Erkennung")

    def _hist_write(self, t, lost, write) -> bool:
        """1.57.192: write a round (or a lost-round line); when the file cannot be written now (locked by a backup
        or a sync program: OSError), keep it and try again at the next round's start or end and when quitting
        (_hist_retry) – before, the round was gone. True: written."""
        self._hist_retry()
        try:
            write()
            return True
        except OSError as e:
            self._report_once("history", f"{e}")
            self._hist_unsaved = (getattr(self, "_hist_unsaved", None) or []) + [(t, lost, write)]
            return False

    def _hist_retry(self) -> None:
        """Write what could not be written before, in order; nothing twice (history.has_start: a write that failed
        after its line reached the file is not repeated)."""
        pending, self._hist_unsaved = getattr(self, "_hist_unsaved", None) or [], []
        path = self._hist_path()
        for i, (t, lost, write) in enumerate(pending):
            try:
                if not history.has_start(path, t, lost):
                    write()
            except OSError:
                self._hist_unsaved = pending[i:]
                return
            self._log(_("Runde gespeichert, die vorher nicht geschrieben werden konnte."), "Statistik")

    def _hist_close(self, t, role=None, end=None):
        rec, self._hist = self._hist, None
        self._inputs_round_end()                    # 1.39.1: the round's inputs go to its recording (before the stop)
        self._game_round_end(rec)                    # 1.57.135: … and what the game showed
        farm_region = self.settings.get("farming_region") or None       # 1.5.3: the region counts as farming too
        farming = bool(rec and ((rec.get("farming") and not rec.get("custom"))
                                or (rec.get("region") and rec.get("region") == farm_region)))
        self.recorder.stop_round(role=role or (rec or {}).get("role", ""), killer=(rec or {}).get("killer", ""),
                                 farming=farming)
        if rec is not None and farming:              # 1.57.145: the course of a farming round is not kept
            rec.pop("events", None)
            rec.pop("points", None)
        sysrec, self._sysrec = self._sysrec, None
        if rec is None:
            self.bloodpoints.round_ended(t, counts=False)
            return
        if sysrec is not None and sysrec.summary():
            rec["sys"] = sysrec.summary()
        if role in history.ROLES:
            rec["role"] = role                        # the result screen is the surest source
        if end in history.ENDS and rec.get("role") != "killer":       # FSC-0097: a killer's word says nothing about the round
            rec["end"] = end
        seconds = max(0.0, t - rec["t"])
        if not history.should_record(seconds):
            self.bloodpoints.round_ended(t, counts=False)
            return
        rnd = history.Round(seconds=seconds, asks=bool(self.settings.get("hud_result", True)), **rec)    # FSC-0097: an unclear one is asked for
        if not self._hist_write(rnd.t, False, lambda: history.append(self._hist_path(), rnd)):
            self.bloodpoints.round_ended(t, counts=False)
            return
        # 1.13: the next balance read in the lobby tells what the round brought (a custom game brings nothing)
        self.bloodpoints.round_ended(t, counts=not rec.get("custom"))
        self._off_open.round_recorded()              # worth opening the stats page once DBD is closed
        self._session_end.round_recorded()
        if getattr(self, "_session_from", None) is None:
            self._session_from = float(rec["t"])
        self._off_remind.round_recorded()            # 1.57.130
        if self.nb.select() == str(self.tab_stats):
            self._stats_render()

    def _result_role(self, d):
        """1.11.8: the worker read the role on a second look at the result screen, after the round was saved –
        the round of that end gets it (only the role; a custom game stays one)."""
        gen, t = getattr(self, "_closed_round", (None, None))
        role = d.get("role")
        if role not in history.ROLES or t is None or d.get("gen") != gen:
            return
        self._queue = dict(self._queue, role=role)
        try:
            r = history.set_result_role(self._hist_path(), t, role)
        except OSError as e:
            self._report_once("history", f"{e}")
            return
        self._log(_("Ergebnisbildschirm (zweiter Blick): gespielt als {role}.", role=self._role_name(role)),
                  "Erkennung")
        if r is not None and self.nb.select() == str(self.tab_stats):
            self._stats_render()

    def _hist_path(self):
        return os.path.join(self.data_dir, history.FILE)

    def streak_verdict(self, win: bool) -> None:
        """1.57.118: hotkeys "Runde gewonnen" / "Runde verloren" – the user's own result of the last stored round
        (Round.verdict) counts for the streaks until the official match data says otherwise."""
        path = self._hist_path()
        rounds = history.load(path)
        if not rounds:
            self._log(_("Noch keine Runde gespeichert – Sieg/Niederlage zählt erst nach dem Rundenende."), "Statistik")
            return
        last = max(rounds, key=lambda r: r.t)
        try:
            history.set_verdict(path, last.t, "W" if win else "L")
        except OSError as e:
            self._report_once("history", f"{e}")
            return
        self._log(_("Gemerkt für die letzte Runde ({map}). Farming-Runden und Custom Games zählen aber in keiner Serie.", map=shown(last.map))
                  if not history.normal(last) else _("Letzte Runde ({map}) als Sieg gezählt.", map=shown(last.map)) if win else
                  _("Letzte Runde ({map}) als Niederlage gezählt.", map=shown(last.map)), "Statistik")
        self._update_record()

    def _ask_answer(self, t, verdict) -> None:
        """FSC-0097: a button of the overview's question (overview.round_question) – ``verdict`` "W" / "L" / "X" for the
        round that started at ``t``. A file locked just now: nothing is stored, the question stays."""
        try:
            r = history.set_verdict(self._hist_path(), t, verdict, was=None)
        except OSError:
            self._log(_("Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken."),
                      "Statistik")
            return
        if r is None:                                    # deleted meanwhile, or answered elsewhere: that word stays
            return
        now = time.time()
        self._asked = (t, verdict, now)
        self._log(overview.round_name(self, r, now) + " · " + _(overview.ANSWERED[verdict]), "Statistik")
        self._ask_changed()

    def _ask_undo(self) -> None:
        """"Rückgängig" in the same line: the last answer goes, the round is asked about again."""
        asked = getattr(self, "_asked", None)
        if asked is None:
            return
        try:
            r = history.set_verdict(self._hist_path(), asked[0], None, was=asked[1])
        except OSError:
            self._log(_("Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken."),
                      "Statistik")
            return
        self._asked = None
        if r is None:                                    # changed elsewhere since: nothing of ours to take back
            return
        self._log(_("Letzte Antwort zurückgenommen."), "Statistik")
        self._ask_changed()

    def _ask_changed(self) -> None:
        self._update_record()
        if self.nb.select() == str(self.tab_stats):
            self._stats_render()

    def _hist_stale(self, map_id, source, now=None) -> bool:
        """1.57.192: can the open round still be the one on screen when a map is picked by hand or found by scan? Not
        when a lobby was seen after it began (DBD's search or a found lobby lie between) – its end was missed – nor,
        for a scan, when it is older than RoundTimer.RESTART and the map is another. A map picked by hand in a running
        round is the user's correction of that round (_hist_follow) – only the lobby tells otherwise there."""
        rec = self._hist
        if rec is None or source not in ("manual", "scan"):
            return False
        now = time.time() if now is None else now
        q = self._queue or {}
        found = q.get("found")
        if found is not None and getattr(found, "t", 0) > rec["t"]:
            return True
        since = q.get("since")
        if q.get("state") == "search" and isinstance(since, (int, float)) and since > rec["t"]:
            return True
        from .roundtimer import RoundTimer
        return source == "scan" and now - rec["t"] > RoundTimer.RESTART and rec.get("map_id") != map_id

    def _hist_drop(self, reason: str = "next"):
        """1.57.192: the open round ends as a lost round (not counted, kept for a rescue by the match data) – its end
        was missed and another round is on screen. Its recording stops like at a round's end."""
        rec, self._hist = self._hist, None
        if rec is None:
            return
        now = time.time()
        self._inputs_round_end()
        self._game_round_end(None)
        self.recorder.stop_round(role=rec.get("role", ""), killer=rec.get("killer", ""), farming=False)
        sysrec, self._sysrec = self._sysrec, None
        self.bloodpoints.round_ended(now, counts=False)
        if history.should_record(now - rec["t"]):
            known = {k: v for k, v in rec.items() if k in history.LOST_KEYS}
            known.update(sys=sysrec.summary() if sysrec else None)
            self._hist_write(rec["t"], True, lambda: history.append_lost(self._hist_path(), rec["t"], rec["map"],
                                                                         reason, **known))
        self._log(_("Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.", map=rec["map"]), "Erkennung")

    def _hist_quit(self):
        """1.38.24 (review STAB-7): a round still open when the program quits is kept as a lost round ("quit") –
        before it vanished without a trace (only a later banner in the same session wrote one)."""
        rec, self._hist = self._hist, None
        if rec:                               # 1.57.192: through _hist_write – a locked file raised out of quitting
            self._hist_write(rec["t"], True, lambda: history.append_lost(
                self._hist_path(), rec["t"], rec.get("map") or rec.get("map_id", ""), "quit",
                **{k: v for k, v in rec.items() if k in history.LOST_KEYS}))
        else:
            self._hist_retry()
        for t, _lost, _write in getattr(self, "_hist_unsaved", None) or []:
            log.warning("Verlauf: Runde %s beim Beenden nicht geschrieben (Datei gesperrt)", int(t))

    # ---------------------------------------------------------- own record on the map on display (overlay)
    def _map_records(self):
        """{map_id: {"kills": [...], "escaped": [...]}} of the rounds with official results (no custom games);
        rebuilt only when the joined rounds changed (1.57.174: also by the farming region or partners)."""
        j = self._joined()
        if getattr(self, "_record_key", None) is not j:
            pairs = [(r, j.off[id(r)]) for r in j.rounds if id(r) in j.off and history.normal(r)]
            # 1.38.28 (F2): by map and by map × own killer (survivor rounds have none: ""), in time order
            self._record_cache = (records.record_groups(pairs, lambda r: r.map_id),
                                  records.record_groups(pairs, lambda r: (r.map_id, r.killer)))
            self._record_key = j
        return self._record_cache

    def _record_text(self, map_id, role, killer=""):
        """Line under the timer: Ø kills (killer) or share escaped (survivor) on this map – with this killer when
        enough rounds say so (1.38.28), else the map alone; the role of the round if known, else the one played
        more often there; "" with fewer than RECORD_MIN rounds (records.record_line)."""
        by_map, by_pair = self._map_records()
        return records.record_line(by_map, by_pair, map_id, role, killer or "", killer_label, RECORD_MIN)

    def _streak_text(self, role, killer) -> str:
        """1.57.118: "Nurse: Serie 3 · Rekord 7" – the streak of the killer / as survivor over the normal rounds
        (records.streak_text)."""
        j = self._joined()
        return records.streak_text([r for r in j.rounds if history.normal(r)], j.off, role or "", killer or "",
                                   killer_label)

    def _update_record(self):
        """Own record for the map on display into the overlay (setting overlay.show_record), and (1.57.118,
        overlay.show_streak) the streak of the killer / as survivor on the same line."""
        text = ""
        self._record_made_of = self._joined_key()              # what the lines are made from (_joined_ahead_tick)
        hist = self._hist or {}
        o = self.settings["overlay"]
        role = hist.get("role") or self._queue.get("role")
        killer = hist.get("killer") or self._queue.get("killer") or ""
        if self.current and o.get("show_record", False) and not hist.get("custom"):
            try:
                text = self._record_text(self.current[0], role, killer)
            except Exception:
                log.exception("record")
        if self.current and o.get("show_streak", False) and not hist.get("custom"):
            try:
                text = " · ".join(t for t in (text, self._streak_text(role, killer)) if t)
            except Exception:
                log.exception("streak")
        self.overlay.set_record(text)
        last = ()
        if self.current and self.settings["overlay"].get("show_last_round", False):
            try:
                last = self._last_round_texts(self.current[0], hist.get("t"))
            except Exception:
                log.exception("last round")
        self.overlay.set_last(last)

    def _last_round_texts(self, map_id, before=None) -> tuple:
        """The line "Zuletzt hier" for the map on display (setting overlay.show_last_round): the date of the own
        latest stored round on ``map_id`` (started before ``before``, the open round's start) and, when it is
        linked to an official match, its result (3K / entkommen …). Returned with every other text the line may
        become – the overlay sizes it for the widest, so the next round on this map moves nothing. () = none."""
        j = self._joined()
        rounds = [r for r in j.rounds if r.map_id == map_id and (before is None or r.t < before)]
        if not rounds:
            return ()
        r = max(rounds, key=lambda r: r.t)
        date = time.strftime("%d.%m.%y", time.localtime(r.t))
        result = self._official_result(j.off.get(id(r)))

        def line(res, only=bool(j.match_only)):              # FSC-0047: marked as everywhere, room for it once it can be
            text = (_("Zuletzt hier: {date} · {result}", date=date, result=res) if res not in ("–", "?")
                    else _("Zuletzt hier: {date}", date=date))
            return text + " · " + _("nur Match-Daten") if only else text
        others = ["–", "4K"] + [_(t) for t in RESULTS.values()]
        return (line(result, r.match_only),) + tuple(line(o) for o in others)

    def _round_killer(self) -> str:
        """1.38.30: the killer of the round on display – own as killer, the lobby's as survivor; "" when unknown."""
        name = (self._hist or {}).get("killer") or (getattr(self, "_queue", None) or {}).get("killer") or ""
        return self._killer_of(name) if name else ""

    def _update_memo(self):
        """1.8.54: the own note on the map on display into the overlay (setting overlay.show_notes); 1.38.30 (F5)
        with the note on the round's killer below it."""
        lines = ()
        if self.current and self.settings["overlay"].get("show_notes", True):
            killer = self._round_killer()
            lines = mapnotes.memo_lines(mapnotes.get(self.settings.get(mapnotes.KEY), self.current[0]),
                                        mapnotes.get(self.settings.get(mapnotes.KILLER_KEY), killer) if killer else "",
                                        killer_label(killer) if killer else "")
        self.overlay.set_memo(lines)

    # ---------------------------------------------------------- official match data (stats.deadbydaylight.com)
    def _official_path(self):
        return os.path.join(self.data_dir, official.FILE)

    def _official_folder(self):
        if not getattr(self, "_off_downloads", None):
            self._off_downloads = official.downloads_dir()
        return self.settings.get("official_dir") or self._off_downloads

    def _joined_preload(self):
        """1.16.2 (A8): parse rounds.jsonl / official.jsonl in a thread while the window is being built – the
        first _joined() in the window's thread then finds both in the line caches (history/official._LINES,
        thread-safe: a join that comes earlier waits for the parse under way instead of parsing a second time)
        and only links them (~30 ms instead of 130–260 ms with 3000 + 3000 lines)."""
        paths = (self._hist_path(), self._official_path())

        def run():
            try:
                history.load(paths[0])
                official.load(paths[1])
            except Exception:                        # never fatal: the window's thread parses them itself then
                log.exception("Statistik: Vorladen fehlgeschlagen")

        t = threading.Thread(target=run, daemon=True, name="stats-preload")
        t.start()
        return t

    def _matches_since_decide(self):
        """FSC-0047: once, at the start: from when on official matches count without a round of their own. Who has
        rounds keeps what the statistics show (from the oldest one on); a new user has no limit. When that is not
        certain – something could not be read or saved, or there were rounds once – it stays open: the old rule."""
        from . import backups
        self._delete_resume()
        path, copies = self._hist_path(), os.path.join(self.data_dir, backups.DIR)
        if self.settings.load_error or official.since_of(self.settings.get("matches_since")) is not None:
            return
        try:
            if os.path.isdir(copies):
                os.listdir(copies)                       # backups.copies says "none" when it cannot look
            rounds = history.load(path, strict=True) + history.load_lost_rounds(path, strict=True)
            if rounds:
                since = max(0.0, min(r.t for r in rounds) - official.LINK_AFTER)
            elif any(os.path.exists(p) for p in (path, path + history.REJECTED, self.settings.path + ".broken",
                                                 history.archive_path(path, history.ARCHIVE))) \
                    or backups.copies(copies, history.FILE.split(".")[0]):
                return
            else:
                since = 0
        except OSError:
            return
        self.settings.set("matches_since", since)
        if not self.settings.save():
            self.settings.set("matches_since", None)

    JOIN_AHEAD_S = 1.0               # 1.57.22: how often the overlay tick looks whether the files changed

    def _joined_key(self) -> list:
        key = [repr(sorted((self.settings.get("killer_aliases") or {}).items())), self.settings.get("farming_region"),
               sorted(self.settings.get("farming_opponents") or []), repr(self.settings.get("rounds_deleted")),
               repr(self.settings.get("matches_since"))]
        for p in (self._hist_path(), self._official_path()):
            try:
                st = os.stat(p)
                key.append((st.st_mtime_ns, st.st_size))
            except OSError:
                key.append(None)
        return key

    def _joined_ahead_tick(self):
        """1.57.22 (diagnosis: "Ereignis detected 434 ms", of it "Statistik: Runden und Matches laden 272 ms"): a
        round written at the end or a bloodpoint balance changes rounds.jsonl, and the next _joined() – the line
        "Bilanz"/"Zuletzt hier" of the next map – joined both files anew in the window's thread. Now a thread
        joins them as soon as a file changed (≤ 1×/s looked at); _joined() takes its result when the key still
        fits and otherwise joins itself as before (never an older state)."""
        now = time.monotonic()
        if now - getattr(self, "_join_looked", -1e9) < self.JOIN_AHEAD_S:
            return
        self._join_looked = now
        busy = getattr(self, "_join_thread", None)
        if busy is not None and busy.is_alive():
            return
        key, catalog = self._joined_key(), self.catalog
        for got in (getattr(self, "_joined_cache", None), getattr(self, "_joined_ahead", None)):
            if got is not None and got[0] == key and got[1] is catalog:
                # FSC-0097: a round corrected or its match read while a map is on display – the streak and the record
                # on the overlay follow, as "Heute" and the statistics do
                if getattr(self, "current", None) and getattr(self, "_record_made_of", key) != key:
                    self._update_record()
                return
        snap = self._join_snapshot()                 # CR-011: copies taken here, in the window's thread

        def run():
            try:
                self._joined_ahead = (key, catalog, self._official_join(snap))
            except Exception:                        # never fatal: _joined() joins in the window's thread then
                log.exception("Statistik: Vorab-Verknüpfung fehlgeschlagen")

        self._join_thread_key = (key, catalog)
        self._join_thread = threading.Thread(target=run, daemon=True, name="stats-join")
        self._join_thread.start()

    def _joined(self):
        """_official_join() cached until rounds.jsonl / official.jsonl, the killer assignments or the catalog
        change (the Qt overview asks 4×/s; a full join of 5000 + 5000 lines takes ~100 ms)."""
        key = self._joined_key()
        cached = getattr(self, "_joined_cache", None)
        if cached is None or cached[0] != key or cached[1] is not self.catalog:    # rebuilt catalog: may reuse the id
            busy = getattr(self, "_join_thread", None)
            busy_for = getattr(self, "_join_thread_key", None)
            # already halfway through: waiting is shorter than a second join – CR-011: only for a join of what is
            # asked now (a stale one would be waited for and then thrown away)
            if busy is not None and busy.is_alive() and busy_for is not None and busy_for[0] == key \
                    and busy_for[1] is self.catalog:
                t0 = time.perf_counter()
                busy.join()
                self.root.note("Statistik: auf Verknüpfung warten", (time.perf_counter() - t0) * 1000)   # 1.57.112
            ahead = getattr(self, "_joined_ahead", None)
            if ahead is not None and ahead[0] == key and ahead[1] is self.catalog:
                cached = self._joined_cache = ahead
            else:
                t0 = time.perf_counter()
                try:
                    cached = self._joined_cache = (key, self.catalog, self._official_join())
                except OSError:                      # locked: what was known before, read again with the next call
                    if cached is None:
                        # at the start there is nothing from before: what can be read, not kept – raised, the
                        # window was never built and the program ended
                        self._report_once("history", last_line(traceback.format_exc()))
                        return self._official_join(strict=False)
                    return cached[2]
                self.root.note("Statistik: Runden und Matches laden", (time.perf_counter() - t0) * 1000)   # 1.8.67
        return cached[2]

    def _official_map_id(self, name):
        idx = getattr(self, "_off_index", None)
        if idx is None or idx[0] is not self.catalog:         # the catalog is rebuilt after own assignments
            idx = self._off_index = (self.catalog, official.map_index(self.catalog.maps))
        return idx[1].get(fold(name))

    def _official_result(self, m, r=None):
        """Column "Ergebnis" in "Letzte Runden": 3K / escaped / died / – (no official match); 1.57.131: without one
        the own result of round ``r`` (hotkey or button) – marked as by hand; 1.57.146: else what the screen said
        (``roundresult.own``): marked as such when it counts, FSC-0097: "wahrscheinlich …" when it only may be – the
        stats page replaces it once it is read. A farming round shows it too, though no streak counts it."""
        if m is None:
            call = None if r is None else roundresult.own(r)
            if call is not None and call.source == roundresult.HAND:
                return _("Sieg (von Hand)") if call.win else _("Niederlage (von Hand)")
            if call is not None and call.source == roundresult.SKIPPED:
                return _("zählt nicht (von Hand)")
            if call is None or call.win is None or r.custom:
                return "–"
            what = f"{official.hud_kills(r.hud)}K" if r.role == "killer" else _(RESULTS["escaped" if call.win else "dead"])
            return (_("wahrscheinlich {result}", result=what) if call.source == roundresult.LIKELY else
                    _("{result} (laut Ergebnis)", result=what) if call.sign == "word" else
                    _("{result} (laut Liste)", result=what))
        if m.role == "killer":
            k = official.kills(m)
            return "?" if k is None else f"{k}K"
        if m.role == "survivor":
            kind = official.classify(m.status, m.img)
            return _(RESULTS[kind]) if kind else "?"
        return "–"

    def _trend_render(self, pairs, unit):
        """Page "Verlauf": Ø kills (killer) and share escaped (survivor) per hour / day / week."""
        def label(b):
            if unit == "week":
                return _("KW {n}", n=datetime.date.fromtimestamp(b).isocalendar()[1])
            return time.strftime("%H:00" if unit == "hour" else "%d.%m.", time.localtime(b))

        def when(b):
            if unit == "week":
                return f"{label(b)} ({time.strftime('%d.%m.', time.localtime(b))}–" \
                       f"{time.strftime('%d.%m.', time.localtime(b + 6 * 86400))})"
            if unit == "hour":
                return time.strftime("%d.%m. %H:00", time.localtime(b))
            return _(WEEKDAYS[time.localtime(b).tm_wday])[:2] + time.strftime(" %d.%m.", time.localtime(b))

        per = {"hour": _("pro Stunde"), "day": _("pro Tag"), "week": _("pro Woche")}[unit]
        data = official.trend(pairs, unit)
        kb, sb = [], []
        for b, ks, es in data:
            k, e = official.mean(ks), official.mean(es)
            kb.append((k, label(b), _("{when}: Ø {kills} Kills · {n} Runden", when=when(b), kills=f"{k:.2f}",
                                      n=len(ks)) if ks else ""))
            sb.append((None if e is None else 100 * e, label(b),
                       _("{when}: {share} entkommen · {n} Runden", when=when(b), share=f"{e:.0%}", n=len(es))
                       if es else ""))
        last_k = next((v for v, _l, _t in reversed(kb) if v is not None), None)
        last_s = next((v for v, _l, _t in reversed(sb) if v is not None), None)
        self.trend.dark = bool(self.settings.get("dark_mode", True))
        self.trend.draw({
            "killer": {"title": _("Killer – Ø Kills {per}", per=per), "bars": kb, "max": 4,
                       "ticks": [(v, str(v)) for v in range(5)], "last": f"{last_k:.1f}" if last_k is not None else "",
                       "empty": _("Keine Killer-Runden mit offiziellen Daten in dieser Auswahl.")},
            "survivor": {"title": _("Survivor – entkommen {per}", per=per), "bars": sb, "max": 100,
                         "ticks": [(v, f"{v} %") for v in (0, 50, 100)],
                         "last": f"{last_s:.0f} %" if last_s is not None else "",
                         "empty": _("Keine Survivor-Runden mit offiziellen Daten in dieser Auswahl.")}})

    def _official_check_render(self):
        """Settings → Match-Daten, "Abgleich mit der Stats-Seite": how well the program's rounds fit the page
        (all data; until 1.8.77 a card of the page Erkennung)."""
        j = self._joined()
        if not j.matches:
            self.off_sum_var.set(_("Noch keine offiziellen Daten."))
            self.off_check_var.set("")
            return
        lines, top = [], []                    # 1.57.187: ``top`` = the result and the warnings, always in sight
        first = min((r.t for r in j.candidates), default=None)
        seen, missed = official.detection(j.matches, {id(m) for m in j.tied.values()},
                                          None if first is None else first - official.LINK_AFTER)
        if seen or missed:
            top.append(_("Vom Programm erkannt: {seen} von {n} ({share})", seen=len(seen),
                         n=len(seen) + len(missed), share=f"{len(seen) / (len(seen) + len(missed)):.0%}"))
        if missed:
            lines.append(_("Nicht erkannt (oder das Programm lief nicht): {list}", list=", ".join(
                f"{shown(m.map)} {time.strftime('%d.%m. %H:%M', time.localtime(m.t))}" for m in missed[::-1][:5])
                + (" …" if len(missed) > 5 else "")))
        # 1.57.133: the own reading against the page – from the rounds as stored (the join corrects them)
        raw = history.load(self._hist_path())
        tied, _other = official.link(raw, j.matches, self._official_map_id)
        acc = official.accuracy(raw, tied, self._official_map_id, self._killer_of)
        parts = [_(label, share=f"{right / n:.0%}", right=right, n=n) for label, (right, n) in (
            (N_("Map {share} ({right} von {n})"), acc["maps"]), (N_("Rolle {share} ({right} von {n})"), acc["roles"]),
            (N_("Killer {share} ({right} von {n})"), acc["killers"])) if n]
        if parts:
            lines.append(_("Richtig erkannt laut Seite: {list}", list=" · ".join(parts)))
        saved = {id(r) for r in j.rescued}
        ends = [official.end_offset(r, j.off[id(r)]) for r in j.rounds if id(r) in j.off and id(r) not in saved
                and not r.match_only and j.off[id(r)].seconds > 0]                 # 1.57.174: no length on the page – no end to compare
        if ends:
            lines.append(_("Rundenende erkannt: Median {off} gegenüber dem Ende laut Seite ({n} Runden; + = "
                           "später)", off=f"{history.median(ends):+.0f} s", n=len(ends)))
        if j.rescued:
            lines.append(_("✓ {n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.",
                           n=len(j.rescued)))
        if j.overlapped:
            lines.append(_("{n} × Match überschneidet sich mit einer Runde – nur die Runde zählt.", n=len(j.overlapped)))
        unknown = official.unknown_statuses(j.matches)
        empty = unknown.pop("–", 0)                    # 1.57.187: the page names no result – nothing to report
        if empty:
            lines.append(_("{n}× nennt die Stats-Seite kein Ergebnis – das zählt nicht.", n=empty))
        if unknown:
            top.append(_("⚠ Unbekannter Status auf der Stats-Seite: {list} – zählt nicht. Bitte melden "
                           "(„Diagnose kopieren“).", list=", ".join(f"„{k}“ ({n}×)" for k, n in unknown.items())))
        gaps = official.load_gaps(self._official_path())
        if gaps:
            a, b = gaps[-1]
            top.append(_("⚠ Lücke: zwischen {start} und {end} fehlen vielleicht Matches – die Seite zeigt nur die "
                           "letzten 30. Seite öfter öffnen.", start=time.strftime("%d.%m. %H:%M", time.localtime(a)),
                           end=time.strftime("%d.%m. %H:%M", time.localtime(b))))
        if j.other:
            r, m = j.other[-1]
            top.append(_("⚠ {n}× andere Map als erkannt, zuletzt {when}: erkannt {ours}, laut Seite {theirs}.",
                           n=len(j.other), when=time.strftime("%d.%m. %H:%M", time.localtime(r.t)),
                           ours=shown(j.fixed.get(id(r), r.map)), theirs=shown(m.map)))
        bundled = official.script_version(os.path.join(os.path.dirname(official.__file__), official.SCRIPT))
        if 0 < getattr(self, "_off_script", 0) < bundled:
            top.append(_("⚠ Das Userscript ist veraltet (Version {old}, aktuell {new}) – unter „Im Browser einrichten“ auf "
                         "„Skript installieren“ klicken und in Tampermonkey bestätigen.", old=self._off_script, new=bundled))
            if self._off_script < official.NAME_SCRIPT:
                top.append(_(matchguide.OLD_NAME))
        self.off_sum_var.set("\n".join(top))
        self.off_check_var.set("\n".join(lines) or _("Keine weiteren Einzelheiten."))

    def _official_setting(self):
        self.settings.set("official_open_after_dbd", bool(self.off_open_var.get()))
        self.settings.set("official_notify", bool(self.off_notify_var.get()))
        self._save_soon()

    def _farming_setting(self):
        """1.2.20: farming rounds – cross-play off in the lobby and/or every round on one server region."""
        self.settings.set("farming_crossplay", bool(self.farm_cross_var.get()))
        label = self.farm_region_var.get()
        self.settings.set("farming_region", next((c for c, lbl in self._farm_regions if lbl == label), ""))
        self._save_soon()
        if self.nb.select() == str(self.tab_stats):
            self._stats_render()

    def _official_behind(self) -> int:
        """1.57.130: rounds since the newest stored match (official.open_rounds) – 0 when never set up."""
        j = self._joined()
        if not getattr(j, "matches", None):
            return 0
        # FSC-0140: counted once per join – the settings page asks 4×/s (3000 rounds and matches: 0.57 ms each time),
        # and a join is never changed, only replaced (_joined)
        seen = self.__dict__.get("_behind_seen")
        if seen is None or seen[0] is not j:
            seen = self._behind_seen = (j, official.open_rounds(j.rounds, j.matches))
        return seen[1]

    def _official_behind_text(self) -> str:
        """1.57.130: the sentence added to the statistics' empty states while rounds wait for the stats page."""
        n = self._official_behind()
        return (" " + _("{n} Runden seit dem letzten Abgleich fehlen hier noch – nach dem Spiel die Stats-Seite "
                        "öffnen (Übersicht → „Abgleichen …“).", n=n)) if n else ""

    def _official_remind(self):
        """1.57.130: once DBD was closed – many rounds not on the stats page yet, which keeps only its newest 30."""
        try:
            n = self._official_behind()
        except Exception:
            self._report_once("Abgleich-Erinnerung", traceback.format_exc())
            return
        if n < official.REMIND_AT:
            return
        text = _("{n} Runden fehlen noch auf der Stats-Seite – sie zeigt nur die letzten 30. Auf der Übersicht "
                 "„Abgleichen …“ klicken, damit das Userscript sie speichert.", n=n)
        self._log(text, "System")
        self._notify(_("Offizielle Match-Daten"), text, force=True)

    def _official_sync(self):
        """1.57.130: the tile "Abgleichen …" – the stats page."""
        if not StatsTab._official_game_runs(self):
            self._official_open(False)

    def _official_game_runs(self) -> bool:
        """The stats page never opens while DBD runs (hard rule) – 1.57.174: asked by every way to it."""
        if StatsTab._match_guide_shut(self):
            self._inform(_("Abgleichen"), _("Die Stats-Seite öffnet sich nie, während Dead by Daylight läuft. Nach "
                                            "dem Spiel noch einmal auf „Abgleichen …“ klicken – oder in "
                                            "Einstellungen → Match-Daten „Stats-Seite öffnen, wenn DBD beendet "
                                            "wird“ einschalten."))
            return True
        return False

    def _official_open(self, after_game):
        """Open the stats page in the browser; the userscript then saves the matches (download folder)."""
        if self._official_game_runs():
            return
        try:
            launch.open_url(official.URL)
        except Exception as e:
            self._log(_("Stats-Seite konnte nicht geöffnet werden: {error}", error=e), "Fehler")
            return
        self._off_fast_until = time.time() + 300      # look for the file more often for a while
        if after_game:
            self._log(_("DBD beendet – Stats-Seite geöffnet; das Userscript speichert die Matches."), "System")

    def _official_structure(self):
        """1.8.46: the stats page with the request for the structure of its answer (userscript from version 2):
        field names and types only – to decide which further fields are worth taking."""
        if self._official_game_runs():
            return
        try:
            launch.open_url(official.URL + official.STRUCTURE_HASH)
        except Exception as e:
            self._log(_("Stats-Seite konnte nicht geöffnet werden: {error}", error=e), "Fehler")
            return
        self._inform(_("Aufbau der Match-Daten speichern"),
                     _("Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) legt danach "
                       "„{file}“ in den Download-Ordner: nur die Namen und Arten der Felder, die die Seite liefert – "
                       "keine Werte, keine Namen, keine IDs. Das Programm liest diese Datei nicht; du kannst sie "
                       "weitergeben, um zu entscheiden, welche Felder zusätzlich übernommen werden sollen. Ältere "
                       "Userscripts: vorher auf „Skript installieren“ klicken.",
                       n=official.STRUCTURE_SCRIPT, file=official.STRUCTURE_FILE))

    def _official_resave(self):
        """1.8.52: the stats page with the request to save its matches once more although none is new (userscript
        from version 4) – after a new install or a lost file; before, only the browser console could do that."""
        if self._official_game_runs():
            return
        try:
            launch.open_url(official.URL + official.RESAVE_HASH)
        except Exception as e:
            self._log(_("Stats-Seite konnte nicht geöffnet werden: {error}", error=e), "Fehler")
            return
        self._off_fast_until = time.time() + 300      # look for the file more often for a while
        self._inform(_("Alle Matches neu speichern"),
                     _("Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) speichert ihre "
                       "letzten 30 Matches noch einmal, auch wenn keines neu ist; das Programm übernimmt sie gleich – "
                       "bekannte zählen nur einmal. Kommt keine Datei: in der Console des Browsers (F12) steht, ob "
                       "das Skript läuft. Ältere Userscripts: vorher auf „Skript installieren“ klicken.",
                       n=official.RESAVE_SCRIPT))

    # ---- FSC-0095: the guide that sets the match data up (matchguide, qt_matchguide)
    def _match_guide_open(self):
        if self.qt is None:
            return
        layer = self.qt.match_guide
        if self._mguide is None or layer is None or not layer.is_open():
            if self._mguide is not None:
                self._match_guide_keep()                      # just closed, its message is still on the way
            self._mguide = matchguide.Guide(
                self.settings.get("official_guide"), len(official.load(self._official_path())),
                official.script_version(os.path.join(os.path.dirname(official.__file__), official.SCRIPT)))
            layer = self.qt.open_match_guide(self._qt_post)
            self._match_guide_show()
            layer.open()

    def _match_guide_playing(self) -> bool:
        return self.game is not None and not self.simulate

    def _match_guide_shut(self) -> bool:
        """Asked right before a page is opened: ``game`` is up to a second old."""
        return not self.simulate and (self.game is not None or find_game_window() is not None)

    def _match_guide_show(self):
        g, folder = self._mguide, self._official_folder()
        if g.waits():                                        # looked into every 3 s at most, as for the file itself
            now = time.monotonic()
            if (getattr(self, "_mguide_folder", None) or ("", ""))[0] != folder or now >= self._mguide_look:
                self._mguide_folder, self._mguide_look = (folder, matchguide.folder_problem(folder)), now + 3.0
        problem = self._mguide_folder[1] if g.waits() else ""
        self.qt.match_guide.show_guide(g, self._match_guide_playing(), folder, problem, bool(self.settings.get("official_dir")))

    def _match_guide_tick(self) -> bool:
        """True = its last step is on display and waits: the folder is looked into often (never while DBD runs)."""
        g = getattr(self, "_mguide", None)
        layer = self.qt.match_guide if g is not None and self.qt is not None else None
        if layer is None:
            return False
        playing = self._match_guide_playing()
        g.tick(time.monotonic(), playing)
        self._match_guide_show()
        return g.waits() and not playing and layer.isVisible() and not self.qt.isMinimized()

    def _match_guide_keep(self):
        self.settings.set("official_guide", self._mguide.state())
        self._save_soon()

    def _match_guide_act(self, what, value=None):
        """A click in the guide."""
        g = self._mguide
        if g is None:
            return
        if what == "close":
            if self.qt.match_guide is not None and self.qt.match_guide.is_open():
                return                                        # opened again since
            self._match_guide_keep()
            self._mguide = None
            self.qt.close_match_guide()
            return
        if what == "on":
            g.go_on()
        elif what == "back":
            g.go_back()
        elif what == "step":
            g.go_to(value)
        elif what == "browser":
            g.choose(value)
        elif what == "open":
            self._match_guide_link(value)
        elif what == "copy":
            self.root.clipboard_set(matchguide.SWITCH[g.browser][0] if value == "switch" else matchguide.LINKS[value])
            g.address, g.copied = True, None                  # the script is not in the clipboard any more
        elif what == "script":
            g.copied = self._official_script_copied()
        elif what == "folder" and value is None:
            self._qt_file("dir", _("In welchen Ordner speichert dein Browser?"), self._official_folder(),
                          self._match_guide_folder)
        elif what == "folder":
            self._match_guide_folder("")
        self._match_guide_keep()
        self._match_guide_show()

    def _match_guide_link(self, key):
        """Every page the guide opens goes through here: never while DBD runs (hard rule for the stats page)."""
        if self._match_guide_shut():
            return
        ok = self._match_guide_page(key)
        if key == "script":
            self._mguide.no_script_page, self._mguide.copied = not ok, None
        if key in ("stats", "resave"):
            self._mguide.page_opened(ok)
            if ok:
                self._off_fast_until = time.time() + 300

    def _match_guide_page(self, key) -> bool:
        try:
            return launch.open_url(matchguide.LINKS[key]) is not False
        except Exception as e:
            self._log(_("Seite konnte nicht geöffnet werden: {error}", error=e), "Fehler")
            return False

    def _match_guide_folder(self, path):
        """Where the browser saves; "" or the download folder itself = Windows' own setting counts again."""
        if path:
            path = os.path.normpath(path)
            home = official.downloads_dir()
            if os.path.normcase(path) == os.path.normcase(os.path.normpath(home)):
                path = ""
        self.settings.set("official_dir", path)
        self._save_soon()
        self._off_next = 0.0                                 # a file may lie there already
        if self._mguide is not None:
            self._match_guide_show()

    def _official_script_copied(self) -> bool:
        path = os.path.join(os.path.dirname(official.__file__), official.SCRIPT)
        try:
            with open(path, encoding="utf-8") as fh:
                self.root.clipboard_set(fh.read())
        except OSError as e:
            self._log(_("Userscript nicht gefunden: {error}", error=e), "Fehler")
            return False
        return True

    def _official_install_script(self):
        """FSC-0094: the script's page in the browser, where Tampermonkey asks – shut while DBD runs, as in the guide."""
        if self._match_guide_shut():
            text = _(matchguide.AFTER_GAME)
        elif self._match_guide_page("script"):
            text = _("Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken. Zeigt der Browser nur "
                     "Text, fehlt Tampermonkey oder der Schalter für Nutzerskripte ist aus. Die Anleitung unter "
                     "Einstellungen → Match-Daten hilft weiter.")
        else:
            text = _(matchguide.NOT_OPENED)
        self._inform(_("Skript installieren"), text)

    def _official_copy_script(self):
        if not self._official_script_copied():
            return
        msg = _("Userscript in die Zwischenablage kopiert. In Tampermonkey: „Neues Skript erstellen“ → alles ersetzen "
                "(Strg+A, Strg+V) → Speichern. Danach stats.deadbydaylight.com öffnen und anmelden.")
        self._log(msg, "System")
        self._inform(_("Skript kopieren"), msg)

    def _session_summary(self, now: float):
        """1.38.27 (F1): once DBD is closed after at least one round – the session as one line: notification (sound
        as for a found lobby) and a log line. Nothing is stored; the numbers come from the rounds and their matches."""
        try:
            since, self._session_from = getattr(self, "_session_from", None) or 0.0, None
            got = overview.session_text(self._joined(), now, since=since)
        except Exception:
            self._report_once("Sitzungsbilanz", traceback.format_exc())
            return
        if got is None:
            return
        title, text = got
        self._log(f"{title}: {text}", "System")
        if self.settings.get("session_notify", True):
            self._notify(title, text, force=True)

    def _official_tick(self):
        """Every tick: open the stats page once DBD was closed (if wanted), look for the userscript's files."""
        now = time.time()
        opened = False
        if self._off_open.update(now, self.game is not None) and self.settings.get("official_open_after_dbd") \
                and not self.simulate:
            self._official_open(True)
            opened = True
        if self._session_end.update(now, self.game is not None):
            self._session_summary(now)
        # 1.57.130: the page opens by itself – no reminder needed then
        if self._off_remind.update(now, self.game is not None) and not opened \
                and self.settings.get("official_remind", True):
            self._official_remind()
        waits = StatsTab._match_guide_tick(self)
        if waits:                                            # FSC-0095: someone sits before it and waits
            self._off_next = min(self._off_next, now + 3.0)
        if now >= self._off_next:
            fast = waits or now < self._off_fast_until
            self._off_next = now + (3.0 if fast else 20.0)
            # 1.38.7: list the folder only when it changed (the user waits for the file in the fast phase: always)
            if fast or self._off_watch.due(self._official_folder(), now):
                self._official_take()

    def _official_take(self):
        res = official.take_downloads(self._official_folder(), self._official_path(), time.time())
        done = res.files - len(res.undeleted)
        guide = getattr(self, "_mguide", None)
        if guide is not None and guide.took(res):
            self._match_guide_keep()
        if res.files:
            self._off_script = res.script
            if self.settings.get("official_hint", True):     # FSC-0094: set up – the overview does not offer it any more
                self.settings.set("official_hint", False)
                self._save_soon()
        if done:
            self._log(_("Offizielle Match-Daten: {n} Matches gelesen, {new} neu – Datei gelöscht.", n=res.matches,
                        new=res.new), "System")
        for a, b in res.gaps:
            self._log(_("Offizielle Match-Daten: zwischen {start} und {end} fehlen vielleicht Matches (die Seite "
                        "zeigt nur die letzten 30).", start=time.strftime("%d.%m. %H:%M", time.localtime(a)),
                        end=time.strftime("%d.%m. %H:%M", time.localtime(b))), "System")
        told = self._off_told
        for path, err in res.undeleted:
            if path not in told:
                told.add(path)
                self._log(_("{name} gelesen, aber nicht gelöscht: {error}", name=os.path.basename(path), error=err),
                          "Fehler")
                self._official_toast(_("{name} wurde gelesen, konnte aber nicht gelöscht werden – Details im Log.",
                                       name=os.path.basename(path)))
        if done:
            fresh = self._fresh_text(res.fresh)
            ups = self._prestige_ups(res.fresh)                  # 1.38.50 (user's pick "Meilenstein-Meldung")
            for line in ups:
                self._log(line, "System")
            self._official_toast("\n".join([_("{n} Matches gelesen, davon {new} neu. Die Datei wurde gelöscht.",
                                              n=res.matches, new=res.new)] + ([fresh] if fresh else []) + ups))
        for path in res.foreign:
            if path not in told:
                told.add(path)
                self._log(_("{name} ist keine Match-Datei von Fog Scout – bleibt liegen.",
                            name=os.path.basename(path)), "System")
        if res.files:
            for key in official.unknown_statuses(official.load(self._official_path())):
                if key != "–" and key not in told:             # "–": the page names no result, as in _official_check_render
                    told.add(key)
                    self._log(_("Unbekannter Status auf der Stats-Seite: „{status}“ – zählt nicht für Kills/Escapes. "
                                "Bitte melden.", status=key), "System")
            if self.nb.select() == str(self.tab_stats):
                self._stats_render()
            if self.nb.select() == str(self.tab_settings):
                self._official_check_render()

    def _prestige_ups(self, fresh) -> list:
        """1.38.50: the lines "The Nurse ist jetzt Prestige 10" for the newly read matches – compared with every match
        stored before them (the store already holds the new ones: told apart by start time)."""
        if not fresh:
            return []
        new_ts = {m.t for m in fresh}
        known = [m for m in official.load(self._official_path()) if m.t not in new_ts]
        return builds.milestone_lines(builds.prestige_ups(fresh, known))

    def _fresh_text(self, matches):
        """Results of the newly read matches for the notification (custom games left out)."""
        s = official.summary([m for m in matches if not m.custom])
        parts = []
        if s["killer"] and s["kills"] is not None:
            parts.append(_("Killer: Ø {kills} Kills, {four}× 4K ({n})", kills=f"{s['kills']:.1f}", four=s["four"],
                           n=s["killer"]))
        if s["survivor"] and s["escaped"] is not None:
            parts.append(_("Survivor: {share} entkommen ({n})", share=f"{s['escaped']:.0%}", n=s["survivor"]))
        if s["bp_matches"]:
            parts.append(_("{bp} BP", bp=_bp(s["bp"])))
        return "\n".join(parts)

    def _official_toast(self, text):
        """Small notification (App._note) – not while DBD is in front."""
        if not self.settings.get("official_notify", True):
            return
        if self.game is not None and not self.simulate and is_game_window(foreground_root()):
            return
        self._note(_("Offizielle Match-Daten"), text)

    def _official_diag(self):
        """Lines for "Diagnose kopieren" (not translated): how well rounds and official matches fit."""
        matches = official.load(self._official_path())
        rounds = history.load(self._hist_path())
        tied, other = official.link(rounds, matches, self._official_map_id)
        offs = sorted(rounds[i].t - m.t for i, m in tied.items())
        ends = {}
        for i, m in tied.items():
            ends.setdefault(m.role or "?", []).append(official.end_offset(rounds[i], m))
        statuses = {}
        for m in matches:
            for p in [official.Player(role=m.role, status=m.status, img=m.img)] + m.opp:
                key = f"{p.role or '?'}: {p.status or '–'} / {p.img or '–'}"
                statuses[key] = statuses.get(key, 0) + 1
        from .diagnose import home_short
        bundled = official.script_version(os.path.join(os.path.dirname(official.__file__), official.SCRIPT))
        lines = [f"Offizielle Daten: {len(matches)} Matches, {len(tied)} von {len(rounds)} Runden zugeordnet, "
                 f"andere Map {len(other)}, Lücken {len(official.load_gaps(self._official_path()))}, "
                 f"Userscript {getattr(self, '_off_script', 0)}/{bundled}, "
                 f"Ordner {home_short(self._official_folder())}"]
        if matches:                                       # 1.8.68: what the userscript 3+ fields hold
            with_lo = [m for m in matches if builds.has_loadout(m)]
            lines.append(f"  Felder ab Userscript 3: Modus {sum(1 for m in matches if m.mode)}, Loadout {len(with_lo)}, "
                         f"Embleme {sum(1 for m in matches if m.emblems)}, Punkte {sum(1 for m in matches if m.score)} "
                         f"von {len(matches)}; neuestes Match {time.strftime('%d.%m.%y', time.localtime(matches[-1].t))}"
                         + (f", neuestes mit Loadout {time.strftime('%d.%m.%y', time.localtime(with_lo[-1].t))}"
                            if with_lo else ""))
        if offs:
            lines.append(f"  Banner minus Start: Median {history.median(offs):+.0f} s, {offs[0]:+.0f} … {offs[-1]:+.0f} s")
        for role, e in sorted(ends.items()):
            e.sort()
            late = sum(1 for x in e if abs(x) > 60)
            lines.append(f"  Rundenende minus Ende laut Seite ({role}, {len(e)}): Median {history.median(e):+.0f} s, "
                         f"{e[0]:+.0f} … {e[-1]:+.0f} s, über 60 s daneben: {late}")
        lost = history.load_lost_rounds(self._hist_path())
        for r in lost:
            r.map_id = r.map_id or self._official_map_id(r.map) or ""
        if lost:
            lt, _other = official.link(lost, matches, self._official_map_id)
            lines.append(f"  Runden ohne erkanntes Ende: {len(lost)}, davon mit offiziellem Match: {len(lt)}")
        acc = official.accuracy(rounds, tied, self._official_map_id, self._killer_of)     # 1.57.133
        lines.append("  Erkennung laut Seite: " + ", ".join(
            f"{name} {right}/{n}" for name, (right, n) in (("Map", acc["maps"]), ("Rolle", acc["roles"]),
                                                           ("Killer", acc["killers"])))
            + f", ohne Rolle {acc['no_role']}")
        hud = roundresult.check(rounds, tied)                                    # 1.57.134, FSC-0097: by how sure it is
        lines.append("  HUD-Ergebnis laut Seite (gleich/geprüft): " + "; ".join(
            f"{name} sicher {h['sure'][0]}/{h['sure'][1]}, wahrscheinlich {h['likely'][0]}/{h['likely'][1]}, "
            f"offen {h['open']}" for name, h in (("Killer", hud["killer"]), ("Survivor", hud["survivor"])))
            + f"; Runden mit Lesung {sum(1 for r in rounds if r.hud)}")
        lines.extend(f"  Status {k}: {n}×" for k, n in sorted(statuses.items(), key=lambda x: -x[1])[:20])
        return lines
