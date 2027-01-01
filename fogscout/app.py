"""Control window (Qt) + overlay + hotkeys, glued together."""
from __future__ import annotations

import collections
import logging
import os
import queue
import sys
import threading
import time
import traceback

from . import corpus, fsops, i18n, inputs, launch, layout, mapimage, mapnotes, mapstyle, obsrec, regions, restart, scope, tooltip
from . import duel, scoreview, sysview, timers
from .skin import accent_rgba
from . import uimodel as ui
from .capture import IS_WIN, find_game_window
from .catalog import Catalog
from .config import DEFAULTS as CONFIG_DEFAULTS, Settings
from .diagnose import Told, home_masked, last_line, tail, unnamed
from .toast import Toast
from .bloodpoints import BloodpointWatch
from .mainloop import SLOW_MS
from .official import FolderWatch, OpenAfterGame
from .i18n import N_, _
from .hotkeys import pretty
from .overlay import load_frames
from .overlay_win32 import make_overlay
from .roundtimer import RoundTimer
from .textnorm import fmt_duration, fold_any, name_chars, roman
from .worker import DetectionWorker
from .app_server import ServerTab
from .app_stats import StatsTab
from .app_lobby import LobbyInfo
from .app_hotkeys import Hotkeys
from .app_settings import SettingsTab
from .app_layout import LOCKED_TOO, LayoutMemory
from .app_sysinfo import TEXT_BASE, text_scale
from .app_sysinfo import HUD_SHOWN, OPACITY_KEYS, SysInfo
from .app_qt import QtShell
from .app_overlay import OverlayTab, anchor_label
from .app_place import MAX_HEIGHT, OverlayPlacement
from .app_recordings import RecordingsTab, editors_asked
from .app_scenes import ScenesTab
from .app_export import ExportDialog
from .app_spotify import SpotifyUpNext
from .app_youtube import YouTubeUpload
from .app_palette import PaletteMixin
from .app_inputs import InputsCard
from .app_loadouts import SAMPLE as LOADOUT_SAMPLE, LoadoutsCard, placed as loadouts_placed
from .app_charts import ChartsCard, picture as charts_picture, samples as charts_samples
from .app_timers import TimersCard, picture as timers_picture
from .app_calc import CalcTab
from .app_minimal import MinimalMixin
from .app_scope import ScopeMixin
from .app_tour import TourMixin
from .pictures import open_picture

LANGS = [("en", "EN"), ("de", "DE"), ("fr", "FR"), ("es", "ES"), ("es-MX", "ES-MX"), ("it", "IT"),
         ("pl", "PL"), ("pt-BR", "PT"), ("tr", "TR"),
         # 1.49: other scripts – each read by a model of its own (textnorm.MODEL_FILES), zh-Hans by the main one
         ("ru", "RU"), ("zh-Hans", "ZH"), ("zh-Hant", "ZH-TW"), ("ja", "JA"), ("ko", "KO")]
# 1.48: the game languages in words – for the log line when one is ticked by itself (gamelang.py)
LANG_NAMES = {"en": N_("Englisch"), "de": N_("Deutsch"), "fr": N_("Französisch"), "es": N_("Spanisch"),
              "es-MX": N_("Spanisch (Mexiko)"), "it": N_("Italienisch"), "pl": N_("Polnisch"),
              "pt-BR": N_("Portugiesisch (Brasilien)"), "tr": N_("Türkisch"), "ru": N_("Russisch"),
              "zh-Hans": N_("Chinesisch (vereinfacht)"), "zh-Hant": N_("Chinesisch (traditionell)"),
              "ja": N_("Japanisch"), "ko": N_("Koreanisch")}
REJECT_HOLD = 60.0        # s: a rejected map is not shown again by the same banner
UNSURE_DELAY = 2.5        # s: a doubtful read is shown only if the banner did not read cleanly meanwhile
QUIT_WATCHDOG_S = 15     # s: quitting takes longer than this -> the process ends anyway (1.65.1)
QUIT_RECORDER_S = 8      # s: quitting waits this long for OBS to stop a round still running (1.8.38)
SOON_GAP_S = 0.05        # s: a click refreshes at once, unless a click refreshed this recently (1.23.1)
STYLE_CACHE = os.path.join("cache", "maps_dark")      # below the program folder, made from maps/ (gitignored)
CATS = [N_("Erkennung"), N_("Overlay"), N_("System"), N_("Fehler")]   # log categories (keys; shown translated)


NAMED_EVENTS = ("ui", "obs", "claude", "spotify", "youtube", "hotkey", "tray")      # (kind, the action's name, …)


def _event_name(ev) -> str:
    """Short name of an event for the lag list of the diagnosis ("ui page stats", "detected" …). FSC-0040: only what is
    known to be a name of the program's own – an event's text can be a question to Claude, a search, a note, a key, a path."""
    if isinstance(ev, tuple):
        what, name, arg = (*ev, None, None, None)[:3]
        parts = [what]
        if what in NAMED_EVENTS:
            parts.append(name)
        elif what == "call":
            parts.append(getattr(name, "__name__", None))
        if what == "ui" and name == "page":
            parts.append(arg)
        elif what == "ui" and name == "act" and isinstance(arg, tuple) and arg:
            parts.append(arg[0])              # 1.57.27: "ui act st.update_check" – the control, never its value
        return " ".join(x for x in parts if isinstance(x, str))[:60]
    return str(getattr(ev, "kind", type(ev).__name__))


log = logging.getLogger("fogscout")


class App(ServerTab, StatsTab, ExportDialog, RecordingsTab, ScenesTab, SpotifyUpNext, YouTubeUpload, LobbyInfo,
          Hotkeys, SettingsTab, PaletteMixin, CalcTab, TourMixin, ScopeMixin, MinimalMixin,
          SysInfo, InputsCard, LoadoutsCard, ChartsCard, TimersCard, OverlayPlacement, LayoutMemory, OverlayTab, QtShell):
    def __init__(self, root_dir: str, simulate: str | None = None, start_in_tray: bool = False, progress=None,
                 data_dir: str | None = None, start_clock=None):
        self.root_dir = root_dir
        self.start_clock = start_clock      # 1.35: starttime.StartClock of __main__ (None in tests and tools)
        # 1.30.1 (.exe, stage 2): the program's own files (maps, models, HISTORY.md) stay in root_dir; everything it
        # writes (settings, rounds, log, cache, backups, own pictures, debug) goes to data_dir – the same folder from
        # start.bat, the per-user folder for the installed program (paths.data_root)
        self.data_dir = data_dir or root_dir
        self.simulate = simulate
        self._progress = progress or (lambda fraction, text: None)     # 1.14.2: the splash screen's steps
        self.settings = Settings(os.path.join(self.data_dir, "settings.json"))
        i18n.set_language(self.settings.get("ui_language", "auto"))
        from . import askai, editcommands
        try:
            kept = self.settings.get("edit_templates") or []
            if editcommands.templates(kept) != kept:      # FSC-0022 (F13): what an answer had hidden in them goes
                self.settings.set("edit_templates", editcommands.templates(kept))
        except Exception as e:                            # FSC-0022 (18): never the end of the start; the editor reads
            log.warning("Schnitt-Vorlagen nicht aufgeräumt: %s", type(e).__name__)      # them the same way each time
        for name in askai.SERVICES:                       # 1.36: the user's model for every request; FSC-0016: per service
            askai.set_model(self.settings.get(name + "_model"), name)
            askai.service(name).told = name == askai.DEFAULT_SERVICE or self.settings.get(name + "_told") is True
        self._ai_names()
        self._secrets_plain = self._secrets_upgrade()     # 1.28: "plain:" → encrypted, before anything reads them
        if not self._minimal():
            self._joined_preload()       # 1.16.2: the statistics files are parsed while the window is built
        self._matches_since_decide()
        self._start_step("Einstellungen (App)")
        self._progress(0.3, _("Lade Maps …"))
        self.catalog = Catalog(root_dir, self.settings["languages"], self.settings.get("user_aliases"),
                               data_dir=self.data_dir)
        self._start_step("Katalog")
        self._unknown = None             # (name text, realm text) of the last banner that matched no map
        self.events: queue.Queue = queue.Queue()
        self._quitting = False
        self._update_look_begin()     # 1.57.188: "by itself" looks while the loading screen is up
        self._errors_seen = set()
        self._log_entries = collections.deque(maxlen=1500)
        self._qt_init()                  # Qt application; self.root = its main loop (timers, clipboard …)
        self._start_step("Qt-Schleife")
        # 1.46.8: a first start on a screen without black bars – what stands in them starts switched off (not with
        # --simulate: the pictures played there are not the screen's)
        self._no_bars_told = self.settings.fresh and not simulate and self._no_bar_defaults(self.settings.data)
        if IS_WIN:
            try:
                from .icon import ensure_ico
                ensure_ico(self.data_dir)             # the taskbar button shows this icon (1.9.1: renewed per version)
            except OSError:
                pass

        self.current = None            # (map_id, variant)
        self._floor = None             # maps with floors (Midwich): position of the floor shown, None = all of them
        self.source = None             # "auto" | "manual" | "scan"
        self._detail = ""              # how the map on display was found ("automatisch erkannt (97 %)" …)
        self.user_visible = True       # overlay toggle
        self.hidden_after_match = False  # match over -> hidden until the next map
        self.round_over = False          # match over, the map stays on display (hide_after_match off, 1.57.173)
        self.menu_paused = False         # a DBD menu is open (pointer visible) -> hidden for now
        self._watch_gen = 0
        self.round = RoundTimer()        # runs while a map is on display
        self._hist = None                # round for the statistics: detected map -> detected end of the match
        self._off_open = OpenAfterGame()  # official match data: open the stats page once DBD was closed
        self._session_end = OpenAfterGame()   # 1.38.27: the session's numbers once DBD was closed (same timing)
        self._off_remind = OpenAfterGame()    # 1.57.130: "n Runden fehlen auf der Stats-Seite" (same timing)
        self._off_watch = FolderWatch()          # 1.38.7: the download folder listed only when it changed
        self._off_next = self._off_fast_until = 0.0     # next look into the download folder / look often until
        self._off_script = 0             # version of the userscript that saved the last file
        self._mguide = None              # FSC-0095: matchguide.Guide while it is open
        self._off_told = set()           # files / statuses already reported in the log
        self.toast = Toast(self.root)
        self.toast.clear_of = self._note_clear_of
        self._queue = {"state": "idle"}  # lobby (worker "queue" events): search since / role / found lobby
        self.bloodpoints = BloodpointWatch()   # 1.13: balance from the lobby, before/after a round (cap reached?)
        self.game = None
        self._game_checked = 0.0
        self._save_job = None
        self._list_items = {}
        self._syncing = False
        self._last_place = None
        self._log_alert = False          # an error in the log the user has not looked at yet
        self._worker_status = ""
        self._worker_problem = False     # 1.55.3: the worker's flag – the status text is translated
        self._layout_unsure = False
        self._unsure = None              # doubtful detection: {"label", "t", "shown", "fit", "name"}
        self._rejected = None            # (map_id, time) thrown away with "Falsch erkannt"
        self.srv_ping = {}               # region code -> latency result
        # 1.57.100 (user: "Server auch, damit man nicht warten muss"): the last measured pings (ms only, no address)
        # show at once – a new measurement replaces them when it is done
        seen = self.settings.get("srv_ping_seen") or {}
        if isinstance(seen, dict) and isinstance(seen.get("ms"), dict):
            self.srv_ping = {c: {"ms": float(ms)} for c, ms in seen["ms"].items()
                             if isinstance(c, str) and isinstance(ms, (int, float))}
        self.srv_state = {}              # result of regions.current_state()
        self._srv_busy = False
        self._srv_last_ping = 0.0
        self.recorder = obsrec.Recorder(lambda kind, **d: self.events.put(("obs", kind, d)),   # 1.4: OBS on this PC
                                        os.path.join(self.data_dir, obsrec.WAITING),
                                        os.path.join(self.data_dir, obsrec.obsown.FILE))
        self.recorder.protect(None)      # FSC-0032: nothing is cleaned up before the waiting uploads are known (_rec_protect)
        self.recorder.in_round = lambda: self._hist is not None       # FSC-0132
        self.recorder.saving = self._clips_saving                     # FSC-0133
        self.recorder.link_due = lambda rel, place: self.youtube.linking(rel, place)      # (asked once protect knows the uploads)
        self.recorder.start()
        self._start_step("OBS")

        self._progress(0.42, _("Bereite Overlay vor …"))
        self.overlay = make_overlay(self.root, prefer_native=self.settings["overlay"].get("native_window", True))
        self.overlay.edit_label = _("KARTE · Strg+Mausrad = Grösse")       # names on the edit frames (1.64.7)
        self.overlay.game_hwnd = lambda: self.game.hwnd if self.game else None
        # window procedures: hand over to _poll (one place, in order with the other events)
        self.overlay.on_moved = lambda x, y: self.events.put(("call", self._overlay_dragged, (x, y)))
        self.overlay.on_wheel = lambda d: self.events.put(("call", self._resize, (0.02 * d,)))
        self.overlay.on_reset = lambda: self.events.put(("call", self._el_reset, ("map",)))     # 1.44.1
        self.overlay.on_menu = lambda: self.events.put(("call", self._game_menu, ("map",)))     # 1.46.2
        self._edit_comfort("map", self.overlay)                 # 1.45.1: snap, arrows, Ctrl+Z
        self._layout_init()              # undo + one layout per DBD window size (1.65)
        self._hud_init()                 # system values at the top of a black bar (CPU/GPU temperature …)
        self._inputs_init()              # 1.39: the input card (keys / mouse / gamepad held right now)
        self._loadouts_init()            # 1.57: the other survivors' loadouts from the pause menu
        self._charts_init()              # 1.57.73: the charts the user picked
        self._timers_init()              # 1.57.116: the countdowns started by a hotkey
        self._start_step("Overlay")

        self._progress(0.5, _("Baue Oberfläche …"))
        self._build_ui()
        self._apply_overlay_settings()
        self._style_warm()
        self._start_step("Seitenmodell")

        self._progress(0.58, _("Starte Erkennung …"))
        self.worker = DetectionWorker(root_dir, self.settings, self.catalog, self.events, simulate=simulate,
                                      data_dir=self.data_dir)
        self.toast.on_rect = lambda r: setattr(self.worker, "toast_rect", r)    # 1.8.13: never read as the game
        self.worker.prefetch = self._map_prefetch                              # 1.57.20
        self.worker.ui_ready.clear()            # 1.57.34: no look until the window is up (set after _qt_build)
        self.worker.start()
        self.hotkeys = self._start_hotkeys()
        self._start_step("Erkennung, Hotkeys")
        self.root.after(50, self._poll)
        self.root.after(250, self._tick_overlay)
        self._log(_("Bereit. {n} Maps geladen, Spielsprachen: {langs}.", n=len(self.catalog.maps),
                    langs=", ".join(self.settings["languages"])), "System")
        if self._no_bars_told:
            w, h = self.root.screen_size()
            self._log(_("Bildschirm {w}×{h} ohne schwarze Balken neben dem Spielbild: Systemwerte, „Heute“ und Musik "
                        "im Spiel sind ausgeschaltet (sie lägen sonst auf dem Spielbild) – einschalten auf der Seite "
                        "Overlay.", w=w, h=h), "Overlay")
        if getattr(self.settings, "locked", False):     # 1.57.193: locked, not broken – said where it is seen
            self._log(_("settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit "
                        "Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre "
                        "Fog Scout neu starten."), "Fehler")
            self.root.after(self.CRASH_ASK_DELAY_MS, lambda: self._inform(
                _("Einstellungen gesperrt"),
                _("settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit "
                  "Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre "
                  "Fog Scout neu starten.")))
        elif self.settings.load_error:          # 1.8.38: say it – before, the defaults replaced the file unnoticed
            self._log(_("settings.json war nicht lesbar ({error}) – Standardwerte geladen. Bis zum Neustart wird "
                        "nichts gespeichert.", error=self.settings.load_error) if self.settings.frozen else
                      _("settings.json war nicht lesbar ({error}) – Standardwerte geladen, die alte Datei liegt als "
                        "settings.json.broken daneben.", error=self.settings.load_error), "Fehler")
        if self.settings.fixed:                 # 1.57.70 (STAB-01): key names only – never a value
            self._log(_("settings.json: unpassende Werte durch Standardwerte ersetzt: {names}.",
                        names=", ".join(self.settings.fixed[:20])), "Fehler")
        if self._secrets_plain:                 # 1.28: names only – never a value
            self._log(_("Unverschlüsselt gespeichert (von früher, die Windows-Verschlüsselung ist nicht verfügbar): "
                        "{names}.", names=", ".join(self._secrets_plain)), "Fehler")
        self._srv_refresh(log_summary=True)
        self._show_update_status()
        self._release_check_at_start()          # 1.33: the installed program – a new release? (only looks)
        self._news_check()                      # 1.8.79: "Was ist neu" after an update
        self._crash_check()                     # 1.36: the last run crashed – ask once to copy the diagnosis
        self.root.after(self.CRASH_ASK_DELAY_MS, self._voices_check)   # 1.57.216: records voices already – told once
        self._backup_start()                    # 1.8.80: daily copy of rounds.jsonl/official.jsonl → backup/
        if not self._minimal():
            self._score_icons_load()            # 1.57.67: the game's category icons seen so far (cache/score_icons)
        if not IS_WIN and not simulate:
            self._log(_("Kein Windows: Fenstersuche, Hotkeys und Click-Through sind nur unter Windows aktiv."), "System")

        self._start_step("Server, Updates, Sicherung")
        self._progress(0.72, _("Öffne Fenster …"))
        # notification area icon; "minimise" hides the window there
        from .tray import Tray
        self.tray = Tray(self._tray_post, self._minimal())
        if IS_WIN and self.settings.get("tray", True):
            self._tray_start()
        self._start_step("Infobereich")
        self._qt_build(start_in_tray, updating=self._update_first(start_in_tray))
        self._start_step("Steuerfenster")
        self.root.after(0, self.worker.ui_ready.set)     # 1.57.34: the first turn of the event loop – window up
        # 1.65.1: a second start (shortcut while this one sits in the tray) asks for the window instead of
        # only saying "läuft bereits"
        self._show_event = restart.show_event_create() if IS_WIN else None
        threading.Thread(target=self._setup_then_read_autostart, daemon=True, name="autostart").start()
        self._progress(1.0, _("Fog Scout ist bereit."))
        if self.start_clock is not None:
            self.root.after(0, self._start_measured)      # 1.35: the first turn of the event loop – window up

    def _start_step(self, label: str):
        """1.38.15: a step of the start for the diagnosis (starttime.StartClock.step) – nothing without a clock."""
        if self.start_clock is not None:
            self.start_clock.step(label)

    def _start_measured(self):
        """1.35: how long the start took – one log line (the diagnosis has the phases)."""
        c = self.start_clock
        c.mark("ready")
        total = c.total_ms()
        if total is None:
            return
        log.info("%s", c.diag())
        before = c.before
        self._log(_("Start: Fenster bereit nach {total} s seit Programmstart (davon {before} s bis Python).",
                    total=f"{total / 1000:.1f}", before=f"{before:.1f}" if before is not None else "?"), "System")

    # ================================================================== UI
    def _build_ui(self):
        """The tabs as a UI model (uimodel.py); the Qt window draws them (app_qt.py, qt_window.py)."""
        self.ui_root = ui.Root()
        self.nb = ui.Notebook(self.ui_root)
        self.tab_maps = self._tab_maps()
        self.tab_overlay = self._tab_overlay()
        self.tab_server = self._tab_server()
        self.tab_log = self._tab_log()
        self.tab_stats = self._tab_stats()
        self.tab_recordings = self._tab_recordings()          # 1.5
        self.tab_calc = self._tab_calc()                      # 1.51: the generator calculator
        self.tab_duel = self._tab_duel()                      # 1.57.126: the 1v1 chase clock's own page
        self.tab_timers = self._tab_timers()                  # 1.57.127: the countdowns' own page
        self.tab_settings = self._tab_settings()
        self.nb.add(self.tab_maps, text="Maps")
        self.nb.add(self.tab_overlay, text=_("Overlay"))
        self.nb.add(self.tab_stats, text=_("Statistik"))
        self.nb.add(self.tab_recordings, text=_("Aufnahmen"))
        self.nb.add(self.tab_calc, text=_("Rechner"))
        self.nb.add(self.tab_duel, text=_("1v1"))
        self.nb.add(self.tab_timers, text=_("Timer"))
        self.nb.add(self.tab_server, text=_("Server"))
        self.nb.add(self.tab_settings, text=_("Einstellungen"))
        self.nb.add(self.tab_log, text=_("Log"))
        self.nb.bind("<<NotebookTabChanged>>", lambda e: self._tab_changed())
        self._apply_theme()
        tooltip.attach_all(self.ui_root, self._tip_lookup)

    def _scroll_tab(self):
        """(outer, inner) of a tab page (the Qt page scrolls by itself: both are the same frame)."""
        f = ui.Frame(self.nb)
        return f, f

    _fixed_tab = _scroll_tab

    # ------------------------------------------------------------ tab: maps
    def _tab_maps(self):
        """The maps page is Qt's own (qt_window.MapsPage: search + list); here only the list for the hotkeys."""
        outer, _f = self._scroll_tab()
        self._fill_list()
        return outer

    # --------------------------------------------------------- tab: overlay
    def _slider(self, parent, label, var, lo, hi, cmd, fmt="{:.0f} %", key=None):
        row = ui.Frame(parent)
        row.pack(fill="x", pady=3)
        name = ui.Label(row, text=label, width=12)
        name.pack(side="left")
        val = ui.Label(row, text=fmt.format(var.get()), width=6, anchor="e")
        val.pack(side="right")
        name._dbdms_slider_part = val._dbdms_slider_part = True    # 1.2.15: the Qt slider draws both itself

        def changed(_=None):
            val.configure(text=fmt.format(var.get()))
            cmd()
        scale = ui.Scale(row, from_=lo, to=hi, variable=var, command=changed)
        scale.pack(side="left", fill="x", expand=True, padx=6)
        scale._dbdms_label, scale._dbdms_fmt = label, fmt          # for the window (app_qt.ui_state)
        if key:
            self._reg(key, scale)
        return val


    # ------------------------------------------- detection (1.8.78: cards of the settings and the log page)
    def _detect_cards(self, f):
        """The detection's cards on the settings page (until 1.8.77 a page "Erkennung" of its own): the automatic
        mode and the game languages. The technical part is "Erweitert" on the log page (_advanced_card)."""
        auto = self._reg("st.detect", ui.LabelFrame(f, text=_("Erkennung"), padding=8))
        auto.pack(fill="x", pady=(8, 0))
        self.auto_var = ui.BooleanVar(value=self.settings["auto_detect"])
        self.hide_var = ui.BooleanVar(value=self.settings["hide_after_match"])
        self._reg("st.det_auto", ui.Checkbutton(auto, text=_("Map beim Match-Start automatisch erkennen"),
                                                 variable=self.auto_var,
                                                 command=self._detect_flags_changed)).pack(anchor="w", pady=1)
        self._reg("st.det_hide", ui.Checkbutton(auto, text=_("Overlay ausblenden, sobald ich nicht mehr in der Runde bin"),
                                                 variable=self.hide_var,
                                                 command=self._detect_flags_changed)).pack(anchor="w", pady=1)
        self._reg("st.det_hide_hint", ui.Label(
            auto, text=_("erkennt Ergebnisbildschirm, Lobby/Menüs, Ladebildschirm und geschlossenes DBD"),
            style="Dim.TLabel", wraplength=400)).pack(anchor="w", padx=(22, 0))
        self.menu_var = ui.BooleanVar(value=self.settings.get("pause_in_menus", True))
        self._reg("st.det_menu", ui.Checkbutton(auto, text=_("Overlay pausieren, solange ein DBD-Menü offen ist"),
                                                 variable=self.menu_var,
                                                 command=self._detect_flags_changed)).pack(anchor="w", pady=(4, 1))
        self._reg("st.det_menu_hint", ui.Label(
            auto, text=_("erkannt am sichtbaren Mauszeiger (ESC-Menü, Ergebnisbildschirm, Lobby)"),
            style="Dim.TLabel", wraplength=400)).pack(anchor="w", padx=(22, 0))
        self.score_var = ui.BooleanVar(value=self.settings.get("score_track", True))      # 1.57.56
        self._reg("st.det_score", ui.Checkbutton(auto, text=_("Punkte der Score Events oben rechts zählen"),
                                                  variable=self.score_var,
                                                  command=self._detect_flags_changed)).pack(anchor="w", pady=(4, 1))
        self._reg("st.det_score_hint", ui.Label(
            auto, text=_("im Match bis zu 4 Blicke pro Sekunde auf die Ecke; die Punkte je Kategorie kommen zur Runde"),
            style="Dim.TLabel", wraplength=400)).pack(anchor="w", padx=(22, 0))
        self.hud_result_var = ui.BooleanVar(value=self.settings.get("hud_result", True))      # 1.57.134
        self._reg("st.det_hud", ui.Checkbutton(auto, text=_("Rundenergebnis aus der Survivor-Liste mitschreiben"),
                                                variable=self.hud_result_var,
                                                command=self._detect_flags_changed)).pack(anchor="w", pady=(4, 1))
        self._reg("st.det_hud_hint", ui.Label(
            auto, text=_("alle 2 s ein Blick auf die Liste links; zeigt das Ergebnis unter „Letzte Runden“, bis die "
                         "Stats-Seite es liefert"),
            style="Dim.TLabel", wraplength=400)).pack(anchor="w", padx=(22, 0))
        # 1.38.12: the two settings of the old "Erweitert" (log page) live with the other detection settings
        tech = self._reg("st.det_tech", ui.LabelFrame(f, text=_("Technik"), padding=8))
        tech.pack(fill="x", pady=(8, 0))
        self.wgc_var = ui.BooleanVar(value=self.settings.get("window_capture", True))
        self._reg("st.det_wgc", ui.Checkbutton(tech, text=_("Auch erkennen, wenn andere Fenster über DBD liegen"),
                                                variable=self.wgc_var,
                                                command=self._detect_flags_changed)).pack(anchor="w", pady=1)
        self._reg("st.det_wgc_hint", ui.Label(
            tech, text=_("Fensteraufnahme wie bei OBS, nur solange DBD im Hintergrund ist"),
            style="Dim.TLabel", wraplength=400)).pack(anchor="w", padx=(22, 0))
        self.rate_var = ui.DoubleVar(value=float(self.settings.get("scans_per_second", 5)))
        self._slider(tech, _("Scans/Sek."), self.rate_var, 2, 10, self._rate_changed, fmt="{:.0f}", key="st.det_rate")
        lang = self._reg("st.langs", ui.LabelFrame(f, text=_("Spielsprache (Map-Namen)"), padding=8))
        lang.pack(fill="x", pady=(8, 0))
        grid = ui.Frame(lang)
        grid.pack(anchor="w")
        self.lang_vars = {}
        for i, (code, label) in enumerate(LANGS):
            v = ui.BooleanVar(value=code in self.settings["languages"])
            self.lang_vars[code] = v
            self._reg(f"det.lang.{code}", ui.Checkbutton(grid, text=label, variable=v, command=self._langs_changed)).grid(
                row=i // 5, column=i % 5, sticky="w", padx=(0, 12), pady=1)
        self.lang_auto_var = ui.BooleanVar(value=bool(self.settings.get("game_lang_auto", True)))     # 1.48
        self._reg("det.lang_auto", ui.Checkbutton(lang, text=_("Spielsprache selbst erkennen und anhaken"),
                                                  variable=self.lang_auto_var, command=self._lang_auto_changed)
                  ).pack(anchor="w", pady=(6, 0))

    def _advanced_card(self, f):
        """"Erweitert" at the foot of the log page: troubleshooting tools, folded away – only needed when something
        does not work (the live state of the end-of-round watcher, debug pictures, a scan now). The settings
        window capture and scan rate are on Einstellungen → Erkennung → Technik since 1.38.12."""
        self.adv_open = ui.BooleanVar(value=bool(self.settings.get("show_advanced", False)))
        self.adv_btn = ui.Button(f, command=self._toggle_advanced)
        self.adv_btn.pack(anchor="w", pady=(10, 0))
        adv = self.adv_frame = ui.LabelFrame(f, text=_("Erweitert"), padding=8)
        self.watch_var = ui.StringVar(value=_("Rundenende-Erkennung: {state}", state=_("keine Map angezeigt")))
        ui.Label(adv, textvariable=self.watch_var, style="Dim.TLabel", wraplength=420).pack(anchor="w", pady=(4, 6))
        self.debug_var = ui.BooleanVar(value=self.settings["save_debug_images"])
        ui.Checkbutton(adv, text=_("Debug-Bilder speichern"), variable=self.debug_var,
                        command=self._detect_flags_changed).pack(anchor="w")
        r = ui.Frame(adv)
        r.pack(fill="x", pady=(6, 0))
        ui.Button(r, text=_("Bildschirm jetzt scannen"), command=self.scan_now).pack(side="left")
        # 1.38.29 (F4): the corpus of decided banners – collect, check the detection against it, export
        self.corpus_var = ui.BooleanVar(value=bool(self.settings.get("corpus_save", True)))
        ui.Checkbutton(adv, text=_("Banner jeder Erkennung für „Erkennung prüfen“ sammeln"), variable=self.corpus_var,
                        command=self._detect_flags_changed).pack(anchor="w", pady=(8, 0))
        self.corpus_text = ui.StringVar(value="")
        ui.Label(adv, textvariable=self.corpus_text, style="Dim.TLabel", wraplength=420).pack(anchor="w", padx=(22, 0))
        rc = ui.Frame(adv)
        rc.pack(fill="x", pady=(4, 0))
        self.corpus_check_btn = ui.Button(rc, text=_("Erkennung prüfen"), command=self.corpus_check)
        self.corpus_check_btn.pack(side="left")
        ui.Button(rc, text=_("Korpus exportieren …"), command=self.corpus_export).pack(side="left", padx=(6, 0))
        ui.Button(rc, text=_("Korpus-Ordner öffnen"), command=lambda: self._open(corpus.folder(self.data_dir))).pack(
            side="left", padx=(6, 0))
        self._corpus_last = None
        self._show_advanced()

    def _toggle_advanced(self):
        self.adv_open.set(not self.adv_open.get())
        self.settings.set("show_advanced", bool(self.adv_open.get()))
        self._save_soon()
        self._show_advanced()

    def _corpus_status(self):
        """The line under the corpus switch: how many banners, the last check."""
        n = corpus.count(self.data_dir)
        text = _("{n} Banner gesammelt", n=n) if n != 1 else _("1 Banner gesammelt")
        rep = self._corpus_last
        if rep is not None:
            text += " · " + _("letzte Prüfung: {hits} von {total} erkannt", hits=rep.hits, total=rep.total)
        self.corpus_text.set(text)

    def corpus_check(self):
        """1.38.29: read every stored banner again with a fresh reader (own OCR session, off the window's thread)
        and report hits and misses – the detection checked against real pictures, on a click."""
        if getattr(self, "_corpus_busy", False):
            return
        if not corpus.count(self.data_dir):
            self._inform(_("Erkennung prüfen"), _("Noch keine Banner gesammelt – sie kommen mit jeder erkannten Map."))
            return
        self._corpus_busy = True
        self.corpus_check_btn.configure(state="disabled")
        self._log(_("Erkennung prüfen: {n} Banner werden neu gelesen …", n=corpus.count(self.data_dir)), "System")

        def run():
            try:
                from .detector import BannerReader
                from .ocr import Recognizer
                from .ocr import ModelPool
                from .textnorm import MAIN, MODEL_FILES
                models = os.path.join(self.root_dir, "models")
                reader = BannerReader(Recognizer(os.path.join(models, MODEL_FILES[MAIN])), self.catalog,
                                      ModelPool(models))
                rep = corpus.check(self.data_dir, reader)
            except Exception as e:
                rep = e
            self.events.put(("call", self._corpus_checked, (rep,)))
        threading.Thread(target=run, daemon=True, name="corpus-check").start()

    def _corpus_checked(self, rep):
        self._corpus_busy = False
        self.corpus_check_btn.configure(state="normal")
        if isinstance(rep, Exception):
            self._log(_("Erkennung prüfen fehlgeschlagen: {error}", error=rep), "Fehler")
            return
        self._corpus_last = rep
        text = _("{hits} von {total} Bannern wieder erkannt ({seconds} s).", hits=rep.hits, total=rep.total,
                 seconds=f"{rep.seconds:.1f}")
        if rep.broken:
            text += " " + _("{n} nicht lesbar.", n=rep.broken)
        self._log(_("Erkennung prüfen: {text}", text=text), "System")
        for stamp, want, got, read, fit in rep.misses[:50]:
            self._log(_("Erkennung prüfen – {stamp}: erwartet {want}, gelesen „{read}“ → {got}",
                        stamp=stamp, want=want, read=read, got=got or "–"), "Erkennung")
        self._corpus_status()
        self._inform(_("Erkennung prüfen"), text + ("" if not rep.misses else "\n" + _("Die Treffer, die fehlen, stehen im Log.")))

    def corpus_export(self):
        """1.38.29: all stored banners into a ZIP the user picks (to share them for the repository's test corpus)."""
        from .official import downloads_dir
        start = downloads_dir()
        initial = os.path.join(start if os.path.isdir(start) else self.data_dir, "fogscout-korpus.zip")
        self._qt_file("save", _("Korpus exportieren"), initial, self._corpus_export_to, pattern="ZIP (*.zip)")

    def _corpus_export_to(self, path):
        if not path:
            return
        path = fsops.with_ext(path, ".zip")

        def run():
            try:
                n = corpus.export_zip(self.data_dir, path)
                self.events.put(("call", self._log, (_("Korpus exportiert: {n} Dateien nach {path}", n=n, path=path),
                                                      "System")))
            except OSError as e:
                self.events.put(("call", self._log, (_("Korpus exportieren fehlgeschlagen: {error}", error=e), "Fehler")))
        threading.Thread(target=run, daemon=True, name="corpus-export").start()

    def _show_advanced(self):
        if self.adv_open.get():
            self._corpus_status()
            self.adv_btn.configure(text=_("Erweitert (Fehlersuche)"))
            ui.glyph(self.adv_btn, "chevron_down")                 # 1.24: a drawn chevron, not "▾"
            self.adv_frame.pack(fill="x", pady=(4, 0))
        else:
            self.adv_btn.configure(text=_("Erweitert (Fehlersuche)"))
            ui.glyph(self.adv_btn, "chevron_right")
            self.adv_frame.pack_forget()

    # -------------------------------------------------------------- tab: log
    def _tab_log(self):
        outer, f = self._fixed_tab()
        self.log_top = top = ui.Frame(f)
        top.pack(fill="x", pady=(0, 6))
        # 1.57.104 (user picked draft "Log A"): the categories as chips with their number of lines, "Alle" and
        # "Nur Fehler" one click each, "Diagnose kopieren" up here (was at the foot)
        enabled = set(self.settings.get("log_categories", CATS))
        self.cat_vars = {c: ui.BooleanVar(value=c in enabled) for c in CATS}
        self.log_chip_all = ui.pressed(ui.Button(top, text=_("Alle"), command=self._log_show_all),
                                       lambda: all(v.get() for v in self.cat_vars.values()))
        self.log_chip_all.pack(side="left")
        self.log_chips = {}
        for c in CATS:
            b = ui.pressed(ui.Button(top, text=_(c), command=lambda c=c: self._log_chip(c)),
                           lambda c=c: self.cat_vars[c].get() and not all(v.get() for v in self.cat_vars.values()))
            b.pack(side="left", padx=(6, 0))
            self.log_chips[c] = b
        self.log_only_err = ui.Button(top, text=_("Nur Fehler"), command=self._log_only_errors)
        self.log_only_err.pack(side="left", padx=(12, 0))
        self.log_diagnose_btn = ui.Button(top, text=_("Diagnose kopieren"), command=self.show_diagnose)
        self.log_diagnose_btn.pack(side="right")
        self.log_search_var = ui.StringVar(value="")       # 1.2.19: a text filter over the lines
        self._log_search_last = ""
        search = ui.Entry(top, textvariable=self.log_search_var, width=22)
        search.pack(side="right", padx=(0, 8))
        search._dbdms_placeholder = _("Suchen …")
        # the Qt window shows the entries itself (coloured by category): (entries, dark mode)
        self.log_text = ui.Log(f, lines=self._log_lines)
        self.log_text.pack(fill="both", expand=True)
        bottom = ui.Frame(f)
        bottom.pack(fill="x", pady=(6, 0))
        ui.Button(bottom, text=_("Leeren"), command=self._clear_log).pack(side="left")
        ui.Button(bottom, text=_("Log-Datei öffnen"), command=self._open_logfile).pack(side="left", padx=6)
        self._advanced_card(f)                       # 1.8.78: the technical options, folded (was: page Erkennung)
        return outer

    # ----------------------------------------------------------- map list
    def _fill_list(self):
        """The maps as listed on the maps page (search applied): order for the hotkeys next/previous map."""
        self._list_items = {i: (mid, v) for i, (_r, _l, mid, v) in enumerate(self._qt_map_items())}

    def _search_maps(self, text):
        """Show the maps page with this search (a scan found only the realm)."""
        self._qt_search = text
        self._qt_maps_rev = getattr(self, "_qt_maps_rev", 0) + 1
        self._fill_list()
        if self.qt is not None:
            self._news_aside()
            self.qt.show_page("maps", search=text)

    # ============================================================ actions
    def show_map(self, map_id: str, variant: int, source: str, detail: str = "", keep_timer: bool = False,
                 watch: bool = True):
        """``watch=False``: the round goes on as it is (only its picture changed) – no new start for the worker."""
        m = self.catalog.maps.get(map_id)
        if m is None:
            return
        path, shown = self._map_file(map_id, variant)
        rotation = self._map_rotation(map_id)
        if path is None:
            # 1.57.51 (Saru: a new map without a callout picture – the round and the timer run anyway):
            # the overlay shows the info lines only (PictureOverlay.set_map without a path)
            self._log(_("Für „{map}“ gibt es kein Bild.", map=m.shown_label(variant)), "Overlay")
            frames = None
        else:
            try:
                frames = load_frames(path, rotation, self._map_title(m, shown))
            except Exception as e:
                # 1.57.70 (deep review STAB-03, reproduced): this returned – the round (and its recording) had been
                # opened, but the end of the round was never armed (_watch) and the overlay stayed off. A broken
                # picture now counts as no picture: info lines only, the round runs as for a map without one.
                self._log(Told(_("Bild konnte nicht geladen werden: {path} ({error})", path=path, error=e), path, e), "Fehler")
                path, frames = None, None
        was_on = self._map_on() and not self.round_over      # a map left from the last round: this one is new
        same_map = was_on and self.current is not None and self.current[0] == map_id
        self._test_map = False                   # a real/manual choice replaces the test picture
        self._clear_unsure()                     # another map on display: the doubt was about the old one
        self._layout_unsure = False
        prev, self.current = self.current, (map_id, shown)
        self.source = source
        if self._hist_stale(map_id, source):     # 1.57.192: the open round's end was missed – it is not this one
            self._hist_drop()
            was_on = same_map = False            # … a new round: its timer starts from zero
        elif prev is not None:                   # 1.8.39: another map/layout in the same round – the round follows
            self._hist_follow(map_id, m.label(shown))
        self.overlay.set_map(path, m.shown_label(shown), rotation, realm=self._realm_name(m), frames=frames)
        if not same_map:                         # a new map/round starts as set, the same one keeps its floor
            self._floor = None if self.settings["overlay"].get("floor_auto", True) else 0
        self._apply_floor()
        self._update_record()
        self._update_memo()
        if not was_on and not keep_timer:
            self._round_started(time.time())     # map appears -> timer from zero (a switch while on keeps it)
        self.user_visible = True
        self.hidden_after_match = False
        if watch:
            self.menu_paused = False
            self._watch(source)
        self.tray.set_title(f"Fog Scout – {m.shown_label(shown)}")
        self._detail = detail or {"manual": _("manuell gewählt"), "scan": _("per Scan gefunden")}.get(source, "")
        self._set_thumb(frames[0][0] if frames else None)     # 1.57.51: no picture, no thumbnail (nor the last map's)
        self._show_map_size()
        if source == "manual":
            self._log(_("Map gewählt: {map}", map=m.shown_label(shown)), "Overlay")
        self._tick_overlay(reschedule=False)

    def _unload_test_map(self):
        """The test map (Overlay testen / moving without a map) is gone completely afterwards – as if none had
        been shown (1.65.2, user: after the test "Warte auf Map" no longer came in the game: the hidden test map
        counted as a map the user hid on purpose, and the detector still watched it as a map on screen)."""
        self._test_map = False
        self.overlay.set_map(None)
        self.overlay.hide()
        self.current = self.source = None
        self.user_visible = True
        self.hidden_after_match = self.menu_paused = self.round_over = False
        self.round.clear()                       # no timer, no "Letzte Runde" from the test
        self._watch_gen += 1                     # late menu/match_end events of the test are ignored
        self.worker.watch_gen = None
        self.worker.map_on_screen = False
        self._detail = ""
        self._thumb_src = self._thumb_full = None
        self._thumb_rev = getattr(self, "_thumb_rev", 0) + 1
        self.tray.set_title("Fog Scout")
        self._show_map_size()

    def _set_thumb(self, img):
        """1.16.1 (audit, measured 25 ms per map change on the GUI thread): the small copy for the overview page is
        made when that page asks for it (``_overview_thumb``), not for every map that comes and goes."""
        self._thumb_full = img
        self._thumb_src = None
        self._thumb_rev = getattr(self, "_thumb_rev", 0) + 1

    def _overview_thumb(self):
        """The current map's picture for the overview page, made once per map."""
        full = getattr(self, "_thumb_full", None)
        if getattr(self, "_thumb_src", None) is None and full is not None:
            ahead = getattr(self, "_thumb_ahead", None)       # 1.57.34: made by the worker with the picture
            if ahead is not None and ahead[0] is full:
                self._thumb_src = ahead[1]
            else:
                self._thumb_src = self._thumb_of(full)
        return getattr(self, "_thumb_src", None)

    def _thumb_of(self, full):
        side = 960 if self._minimal() else 480         # FSC-0081: larger there
        src = full.copy()
        src.thumbnail((side, side))
        return src

    @staticmethod
    def _map_title(m, variant) -> str:
        """1.50: the name the map's picture gets in the language of the user interface – "" when it is the English one
        drawn on it already (English UI, own maps)."""
        own = m.shown_label(variant)
        return own if own != m.label(variant) else ""

    def _current_label(self) -> str:
        m = self.catalog.maps.get(self.current[0]) if self.current else None
        return m.shown_label(self.current[1]) if m else ""

    def toggle_overlay(self):
        if not self.overlay.has_map():
            self._log(_("Noch keine Map gewählt."), "Overlay")
            return
        was_on = self._map_on()
        if self.hidden_after_match or self.menu_paused:
            # hidden automatically -> the user wants to see it now; watch again as if picked by hand
            self.user_visible = True
            self.hidden_after_match = self.menu_paused = False
            self._watch("manual")
        else:
            self.user_visible = not self.user_visible
            if self.user_visible and self.round_over:
                self._watch("manual")
        if self._map_on() and not was_on:
            self._round_started(time.time())
        elif was_on and not self._map_on():
            self._round_ended(time.time())
        self._log(_("Overlay eingeblendet.") if self.user_visible else _("Overlay ausgeblendet."), "Overlay")
        self._tick_overlay(reschedule=False)

    def set_overlay_on(self, on: bool):
        """1.8.18 (user: "eine Einstellung, dass man das Overlay deaktiviert, evtl. im Overview"): the master switch.
        Off hides every overlay window (map, system values, "today", music); detection, statistics and recordings
        go on, so switching it on again shows the running round at once."""
        on = bool(on)
        if bool(self.settings.get("overlay_on", True)) == on:
            return
        self.settings.set("overlay_on", on)
        if hasattr(self, "master_var"):
            self.master_var.set(on)
        self._log(_("Overlay eingeschaltet.") if on else _("Overlay ausgeschaltet – die Erkennung läuft weiter."),
                  "Overlay")
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def toggle_overlay_master(self):
        self.set_overlay_on(not self.settings.get("overlay_on", True))

    def _watch(self, source):
        """Tell the detector which map is on display (it watches for the end of the match)."""
        self._watch_gen += 1
        self.round_over = self.worker.map_kept = False
        self.worker.watch_gen = (self._watch_gen, source)
        self.worker.map_on_screen = True

    def _tell_worker_map(self):
        """What the worker may count on: a map whose round runs – or one kept on display after its round."""
        shown = self.overlay.has_map() and not self.hidden_after_match
        self.worker.map_on_screen = shown and not self.round_over
        self.worker.map_kept = shown and self.round_over

    def _map_on(self):
        """A map is on display for this round (a menu pause or another active window only hides it briefly)."""
        return self.overlay.has_map() and self.user_visible and not self.hidden_after_match

    def _layouts(self):
        """Layouts with a picture of the map on display ([] without a map)."""
        m = self.catalog.maps.get(self.current[0]) if self.current else None
        return [v for v in sorted(m.variants) if m.variants[v]] if m else []

    def next_floor(self):
        """Button/hotkey: maps with floors (Midwich) – all one below the other -> bottom -> ... -> top -> all."""
        floors = self.overlay.floors() if self.current else []
        if not floors:
            self._log(_("Diese Map hat nur eine Etage."), "Overlay")
            return
        self._floor = mapimage.next_floor(floors, self._floor)
        self._apply_floor()
        self._tick_overlay(reschedule=False)          # the size changes: place it again right away

    def _apply_floor(self):
        """Hand the chosen floor to the overlay (after loading a map); the button only shows for maps with floors."""
        floors = self.overlay.floors() if self.current else []
        if not floors:
            self._floor = None
        elif self._floor is not None:
            self._floor %= len(floors)
        self.overlay.set_floor(floors[self._floor] if self._floor is not None else None)

    def _hk_hint(self, name):
        combo = (self.settings.get("hotkeys") or {}).get(name)
        return " " + _("Hotkey: {keys}", keys=pretty(combo)) if combo else ""

    def _button_tip(self, key):
        """Tooltips of the overview's buttons whose label changes (None: tooltip.TIPS by label)."""
        if key == "toggle":
            on = self.user_visible and not self.hidden_after_match and not self.menu_paused
            return (_("Karte ausblenden (die automatische Erkennung läuft weiter).") if on else
                    _("Karte wieder einblenden.")) + self._hk_hint("toggle_overlay")
        if key == "power":
            return (_("Blendet alles aus, was das Programm im Spiel zeigt – Karte, Systemwerte, Heute, Musik. Die "
                      "Erkennung, Statistik und Aufnahmen laufen weiter.") if self.settings.get("overlay_on", True)
                    else _("Zeigt das Overlay im Spiel wieder an."))
        if key == "layout":
            return (_("Die Erkennung war beim Layout nicht sicher – stimmt es nicht, hier weiterschalten.")
                    + " " if self._layout_unsure else "") + \
                _("Wechselt zum nächsten Layout dieser Map (z. B. Coal Tower ↔ Coal Tower II). Die Layouts ab II "
                  "gibt es seit Patch 8.6.0 nur noch in Custom Games.") + self._hk_hint("next_variant")
        if key == "rotate":
            return tooltip.tip_for_label("Drehen") + self._hk_hint("rotate_map")
        if key == "floor":
            return _("Wechselt die Anzeige bei Karten mit Etagen (Midwich): beide untereinander → "
                     "unten → oben → beide. Gilt bis zur nächsten Map.") + self._hk_hint("next_floor")
        if key == "scan":                              # 1.2.17: the hotkeys show up where the buttons are
            return tooltip.tip_for_label("Scannen") + self._hk_hint("scan_now")
        if key == "reject":
            return tooltip.tip_for_label("Falsch erkannt") + self._hk_hint("reject_map")
        return None

    def _tip_lookup(self, w):
        """Tooltips for buttons whose label changes or repeats (the rest: tooltip.TIPS by label)."""
        hk = {b: k for k, b in self.hk_buttons.items()}
        hk.update({b: k for k, more in self.__dict__.get("hk_more", {}).items() for b in more})   # 1.57.128
        if w is self.test_btn:
            return lambda: (_("Test sofort beenden.") if self.test_btn.cget("text") == _("Test beenden") else
                            _("Zeigt 10 s lang alles, was das Overlay im Match zeigt – Karte, Systemwerte, „Heute“ "
                              "und Musik (Beispielwerte, wenn nichts anliegt) – an den eingestellten Stellen, auch "
                              "ohne DBD. Nochmal drücken beendet den Test."))
        if w is getattr(self, "preset_save_btn", None):                  # FSC-0082: "Speichern" names other buttons too
            return _("Schreibt die jetzige Anordnung – Position und Grösse aller Elemente – in die gewählte eigene "
                     "Vorlage, nach einer Rückfrage. Nur für eigene Vorlagen: die mitgelieferten bleiben, wie sie "
                     "sind. Ohne diesen Klick ändert sich eine Vorlage nie.")
        if w is self.adv_btn:
            return _("Werkzeuge für die Fehlersuche ein- oder ausklappen: Live-Zustand der "
                     "Rundenende-Erkennung, Debug-Bilder, Bildschirm scannen.")
        if w in (getattr(self, "rec_start_btn", None), getattr(self, "rec_pause_btn", None)):   # 1.15: labels change
            return lambda: tooltip.tip_for_label(str(w.cget("text")))
        if w is getattr(self, "stats_filter_btn", None):                  # 1.11.14: "Filter (2) ▾"
            return _("Region, Killer, Map, Modus und „Farming ausblenden“ ein- oder ausklappen. Die Zahl sagt, wie "
                     "viele davon gerade filtern.")
        if w in getattr(self, "stats_chip_btns", {}).values():          # 1.57.99: "Map: Midwich ×"
            return _("Diesen Filter entfernen – die Statistik zeigt dann wieder alle.")
        if w is getattr(self, "log_chip_all", None):                    # 1.57.104: "Alle 128"
            return _("Alle Zeilen zeigen. Die Zahl sagt, wie viele das Log hält.")
        if w in getattr(self, "log_chips", {}).values():                # "Erkennung 61"
            return _("Nur diese Art zeigen – noch ein Klick nimmt sie dazu oder weg. Die Zahl sagt, wie viele Zeilen "
                     "dieser Art das Log hält.")
        if w is getattr(self, "stats_back_btn", None):
            return _("Zurück zur Übersicht der Statistik.")
        if w in getattr(self, "stats_part_btns", ()):
            return lambda: _("Öffnet „{name}“ mit allen Zahlen dazu.", name=w.cget("text"))
        if w in getattr(self, "_export_col_checks", ()):            # 1.8.91: the export dialog's columns
            return lambda: _("Spalte „{name}“ mit ausgeben.", name=w.cget("text"))
        if w is self.edit_btn:
            return lambda: (_("Verschieben beenden.") if self.edit_btn.cget("text") == _("Fertig") else
                            _("Anordnen: alle Elemente mit der Maus ziehen – in der Vorschau und direkt im Spiel. "
                              "Strg+Mausrad ändert die Grösse, Esc beendet.")
                            + self._hk_hint("edit_position"))
        if w in hk:
            return _("Klicken und die neue Tastenkombination drücken: Strg/Alt + Taste, oder eine Taste allein "
                     "(F1–F12, Numpad, Pause, Rollen, Einfg, Pos1, Ende, Bild↑/↓ – die gilt nur, solange DBD vorne "
                     "ist). Esc bricht ab, Entf schaltet den Hotkey aus.")
        text = str(w.cget("text"))
        if text in dict(LANGS).values():
            return _("Map-Namen in dieser Spielsprache erkennen. Nur die Sprachen anhaken, in denen du spielst – "
                     "weniger Sprachen, weniger Verwechslungen.")
        if i18n.source(text, CATS) in CATS:
            return _("Meldungen der Art „{category}“ im Log anzeigen.", category=text)
        return None

    def next_variant(self):
        if not self.current:
            return
        m = self.catalog.maps[self.current[0]]
        vs = [v for v in sorted(m.variants) if m.variants[v]]
        if len(vs) < 2:
            self._log(_("„{map}“ hat nur ein Layout.", map=m.title), "Overlay")
            return
        i = vs.index(self.current[1]) if self.current[1] in vs else 0
        self.show_map(m.id, vs[(i + 1) % len(vs)], "manual", _("Layout manuell gewechselt"))

    def step_map(self, step: int):
        items = list(self._list_items.values())
        if not items:
            return
        i = items.index(self.current) if self.current in items else -1
        mid, v = items[(i + step) % len(items)]
        self.show_map(mid, v, "manual")

    def _banner_missed(self):
        """The worker saw the match begin but no banner decided since: say once how to scan by hand (log line and the
        notification window, also with DBD in front – that is where the player is). Nothing when a map is up."""
        if self._hist is not None or (self.overlay.has_map() and not self.hidden_after_match and not self.round_over):
            return
        if not self.settings.get("banner_missed_notify", True):    # the user switched the hint off
            return
        keys = self.settings["hotkeys"].get("scan_now")
        text = (_("Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen "
                  "auf dem Bildschirm.", keys=pretty(keys)) if keys else
                _("Seit dem Matchbeginn kein Map-Banner erkannt – „Scannen“ im Steuerfenster sucht den Map-Namen auf "
                  "dem Bildschirm."))
        self._log(text, "Erkennung")
        self._notify(_("Map nicht erkannt"), text, force=True)

    def scan_now(self):
        self._log(_("Scanne den Bildschirm nach Map- oder Realm-Namen …"), "Erkennung")
        self.worker.request_scan()

    def test_overlay(self):
        """Show the overlay at its normal place for 10 s, ignoring all reasons to hide it.
        Pressing the button again during the test ends it at once."""
        if time.time() < getattr(self, "_force_until", 0):
            self._force_until = 0
            self._tick_overlay(reschedule=False)
            return
        if not self.overlay.has_map():
            first = next(iter(self._list_items.values()), None)
            if first:
                self.show_map(first[0], first[1], "manual", _("Testanzeige"))
                self._test_map = True            # loaded only for the test: hidden again when it ends
        self._force_until = time.time() + 10
        if not self._minimal():                  # the words name what "Minimal" has not
            self._log(_("Test: Overlay 10 s lang an seiner normalen Position, mit Systemwerten, „Heute“ und Musik "
                        "(Beispielwerte, wenn nichts anliegt) – nochmal drücken beendet den Test."), "Overlay")
        self.test_btn.configure(text=_("Test beenden"))
        self._tick_overlay(reschedule=False)

    def show_diagnose(self):
        from .diagnose import collect
        try:
            text = collect(self)
        except Exception as e:  # pragma: no cover
            text = home_masked(f"Diagnose fehlgeschlagen: {e}")
        text = text.encode("utf-8", "replace").decode("utf-8")     # half a character (from OBS' JSON): no file, no clipboard took it
        try:
            with fsops.open_own_for_write(os.path.join(self.data_dir, "diagnose.txt")) as fh:   # never through a link
                fh.write(text)
        except OSError:
            pass
        self.root.clipboard_set(text)
        self._log(_("Diagnose in die Zwischenablage kopiert (auch als diagnose.txt gespeichert)."), "System")
        log.info(text)

    def toggle_edit(self):
        """Edit mode: the map (and system values with an own position) can be dragged."""
        on = not self.overlay.editing
        if on and not self.overlay.has_map():     # 1.64.3 (user): a test map to grab, also in the game
            first = next(iter(self._list_items.values()), None)
            if first:
                self.show_map(first[0], first[1], "manual", _("Testanzeige"))
                self._test_map = True            # loaded only for moving: hidden again by "Fertig"
        self.overlay.set_editing(on)
        if not on and getattr(self, "_test_map", False) and time.time() >= getattr(self, "_force_until", 0):
            self._unload_test_map()              # still the test map (no map chosen meanwhile): away again
        self.edit_btn.configure(text=_("Fertig") if on else _("Anordnen"))
        self.overlay.set_locked(on and "map" in self._locked_names())       # 1.46: a locked map stays put
        if on and not self._minimal():     # 1.64.1: also without a map – the preview (tab Overlay) shows everything
            self._log(_("Alle Elemente mit der Maus ziehen (im Spiel oder in der Vorschau): Karte, Infos, "
                        "Systemwerte, Heute, Eingaben, Musik. Rechtsklick auf ein Element = Menü "
                        "(Ausblenden, Position zurücksetzen, Sperren), Strg+Mausrad = Grösse. Danach „Fertig“ oder Hotkey."), "Overlay")
        self._tick_overlay(reschedule=False)

    def _overlay_dragged(self, x, y):
        if self._map_screen(self._game_rect()):          # 1.57.159: on another screen the map has its one place –
            self._tick_overlay(reschedule=False)         # back there, the place with the game stays as it was
            return
        self._layout_mark()
        gx, gy, gw, gh = self._game_rect()
        w, h = (self._last_place or (0, 0, 1, 1))[2:]
        o = self.settings["overlay"]
        o["anchor"] = "custom"
        extra, shift = layout.own_block(o, self._info_size, layout.stack_gap(o, gh))     # 1.8.24: with its lines
        o["pos_x"] = min(1.0, max(0.0, (x - gx) / max(1, gw - w)))
        o["pos_y"] = min(1.0, max(0.0, (y - gy - shift) / max(1, gh - h - extra)))
        self.anchor_var.set(anchor_label("custom"))
        self._set_pos_sliders(o["pos_x"], o["pos_y"])
        self._pos_hint()
        self._save_soon()
        self._tick_overlay(reschedule=False)             # 1.44.1: at once – a tick in between showed the old place

    def _text_height(self, gh):
        """Size of the map's name and the lines below it (1.65, user: "nur die Map grösser, die Schrift gleich"):
        as at the standard map size, times its own factor – no longer tied to the map's size."""
        return max(40, int(gh * TEXT_BASE * text_scale(self.settings["overlay"])))

    def _map_height(self):
        """Overlay size: the map's own size if one was set (hotkeys / mouse wheel), else the slider's."""
        o = self.settings["overlay"]
        own = (o.get("map_heights") or {}).get(self.current[0]) if self.current else None
        return own if own and not o.get("same_size", False) else o["height"]      # 1.57.161: one size for all

    def _resize(self, delta):
        """Hotkeys and mouse wheel: size of the map on display (remembered for that map)."""
        self._layout_mark()
        o = self.settings["overlay"]
        new = round(min(MAX_HEIGHT, max(0.15, self._map_height() + delta)), 3)
        mid = self._own_size_map()               # the test map changes the size of all maps (1.65.5)
        if mid:
            o.setdefault("map_heights", {})[mid] = new
        else:
            o["height"] = new
            self.size_var.set(new * 100)
            self.size_label.configure(text=f"{new * 100:.0f} %")
        self._show_map_size()
        self._sel_sync()
        self._save_soon()
        self._tick_overlay(reschedule=False)

    def _map_rotation(self, map_id=None):
        """Degrees (0/90/180/270) the map is turned clockwise – remembered per map."""
        map_id = map_id or (self.current[0] if self.current else None)
        deg = (self.settings["overlay"].get("map_rotations") or {}).get(map_id, 0) if map_id else 0
        return deg if deg in (0, 90, 180, 270) else 0

    def rotate_map(self, map_id=None):
        """Button/hotkey: turn the map on display by 90° clockwise (the name above it stays upright); 1.2.18:
        ``map_id`` from the maps page's right click – any map, shown or not."""
        map_id = map_id or (self.current[0] if self.current else None)
        if not map_id:
            self._log(_("Noch keine Map gewählt."), "Overlay")
            return
        rots = self.settings["overlay"].setdefault("map_rotations", {})
        deg = (int(rots.get(map_id, 0)) + 90) % 360
        if deg:
            rots[map_id] = deg
        else:
            rots.pop(map_id, None)
        if self.current and self.current[0] == map_id:
            self._reload_picture()
        m = self.catalog.maps.get(map_id)
        self._log(_("{map} um {deg}° gedreht.", map=m.title if m else map_id, deg=deg), "Overlay")
        self._show_map_size()
        self._save_soon()

    # ------------------------------------------------------------ map style (1.66)
    def _map_file(self, map_id, variant=1, request=True):
        """(picture path, variant shown) – in a map style the converted picture from the cache; own pictures
        (user_maps/) always as they are. 1.8.21 (user: the maps page was very slow when clicking between the
        buttons – a floor style took ~2 s per picture in the window thread): never made here; until it is there
        the original, and with ``request`` a background job makes it (``_style_ready`` loads it then). 1.22.1
        (user: „wenn ich eine Map hinzufüge, direkt die verschiedenen Varianten“): own pictures take the style too –
        one that is not of the community maps' kind stays as it is (``mapstyle.restyle``)."""
        path, shown = self.catalog.image_path(map_id, variant)
        style = self.settings["overlay"].get("map_style", "classic")
        if path and style == mapstyle.OFFICIAL:           # 1.57.79: Hens' dark picture as shipped, else "dark"
            dark = mapstyle.official_path(path, self.root_dir)
            if dark:
                return dark, shown
            style = "dark"
        if path and style in mapstyle.STYLES:                                                  # 1.8.16: + floors
            styled = mapstyle.styled_path(path, os.path.join(self.data_dir, STYLE_CACHE), False, style)
            if styled == path and request:
                self._style_request(path, style)
            path = styled
        return path, shown

    def _map_prefetch(self, map_id, variant=1):
        """1.57.20 (user: "Ich will das alles schnell läuft"; the diagnosis showed "Ereignis detected" 212–235 ms in
        the window thread): called by the worker – in its thread – just before it reports a found map: the picture
        is decoded into load_frames' cache (thread safe), show_map then takes it at once. Only reads (no style job:
        ``request=False``); anything wrong is left to show_map."""
        m = self.catalog.maps.get(map_id)
        if m is None:
            return
        path, shown = self._map_file(map_id, variant, request=False)
        if path:
            frames = load_frames(path, self._map_rotation(map_id), self._map_title(m, shown))
            if frames:                   # 1.57.34: the overview's picture too (~12 ms less in the window's thread)
                full = frames[0][0]
                ahead = getattr(self, "_thumb_ahead", None)
                if ahead is None or ahead[0] is not full:
                    self._thumb_ahead = (full, self._thumb_of(full))

    def _style_request(self, path, style):
        """1.8.21: one styled picture made in a thread (once per picture and style – one of another kind stays the
        original), then ``_style_ready`` in the window thread."""
        asked = self.__dict__.setdefault("_style_asked", set())
        if (path, style) in asked:
            return
        asked.add((path, style))
        cache = os.path.join(self.data_dir, STYLE_CACHE)

        def run():
            if mapstyle.styled_path(path, cache, True, style) != path:
                try:                                 # 1.57.22: the map on display decoded here, not in _style_ready
                    cur = self.current
                    if cur and self.catalog.image_path(*cur)[0] == path:
                        self._map_prefetch(*cur)
                except Exception:                    # only a head start: _reload_picture decodes it itself then
                    log.debug("Kartenstil: Vorladen fehlgeschlagen", exc_info=True)
                self.events.put(("call", self._style_ready, (path,)))
        threading.Thread(target=run, daemon=True, name="mapstyle-one").start()

    def _style_all(self, path):
        """1.22.1: a picture just added – every map style made at once in a thread (~1–2 s each), so switching the
        style later shows it straight away; ``_style_ready`` once per style made. The style chosen now comes first;
        a style asked for meanwhile (``_style_request``) is not made a second time."""
        cache = os.path.join(self.data_dir, STYLE_CACHE)
        now = self.settings["overlay"].get("map_style", "classic")
        styles = sorted(mapstyle.STYLES, key=lambda s: s != now)
        self.__dict__.setdefault("_style_asked", set()).update((path, s) for s in styles)

        def run():
            for style in styles:
                if mapstyle.styled_path(path, cache, True, style) != path:
                    self.events.put(("call", self._style_ready, (path,)))
        threading.Thread(target=run, daemon=True, name="mapstyle-all").start()

    def _style_ready(self, path):
        """A styled picture is there now: the previews take it, the map on display is loaded again."""
        self._preview_drop()
        self._qt_preview_cache = None
        self._qt_maps_rev = getattr(self, "_qt_maps_rev", 0) + 1
        if self.current and self.catalog.image_path(*self.current)[0] == path:
            self._reload_picture()

    def _style_warm(self):
        """Dark style on: make all pictures ahead in a thread (~30 s once, then cached)."""
        style = self.settings["overlay"].get("map_style", "classic")
        if style not in mapstyle.STYLES:
            return
        paths = sorted({p for m in self.catalog.maps.values() for v in m.variants   # 1.22.1: own pictures too
                        for p in [self.catalog.image_path(m.id, v)[0]] if p})
        cache = os.path.join(self.data_dir, STYLE_CACHE)
        stop = lambda: self.settings["overlay"].get("map_style", "classic") != style   # noqa: E731

        def run():
            gone = mapstyle.prune(cache)                 # 1.25: old versions and source states of our cache
            if gone:
                log.info("Kartenstil-Cache: %d alte Bilder entfernt", gone)
            mapstyle.warm(paths, cache, stop, style, on_made=self._style_tiles_soon)
            self.events.put(("call", self._style_tiles_changed, ()))      # the tiles of the maps page: all now
        threading.Thread(target=run, daemon=True, name="mapstyle").start()

    STYLE_TILES_GAP_S = 1.0          # 1.38.8: the maps page draws the tiles again at most this often while styling

    def _style_tiles_soon(self):
        """1.38.8 (user: switching the style the maps page often stayed in the old one): a picture of a style was
        made (thread). The tiles were drawn again only after the last of ~56 pictures (~1 s each), so the page
        showed the old pictures for a minute, and a style switched again meanwhile never finished. Now at most once
        per STYLE_TILES_GAP_S through the window's event queue."""
        now = time.monotonic()
        if now - self.__dict__.get("_style_tiles_at", 0.0) >= self.STYLE_TILES_GAP_S:
            self._style_tiles_at = now
            self.events.put(("call", self._style_tiles_changed, ()))

    def _style_tiles_changed(self):
        self._qt_maps_rev = getattr(self, "_qt_maps_rev", 0) + 1

    def _style_paths(self, mid) -> list:
        """The pictures of map ``mid`` (every variant, each once)."""
        m = self.catalog.maps.get(mid)
        if m is None:
            return []
        return list(dict.fromkeys(p for v in sorted(m.variants) for p in [self.catalog.image_path(mid, v)[0]] if p))

    def _style_map_all(self, mid):
        """Right click → Map-Stile ▸ Alle auf einmal (1.38.8, submenu 1.38.10): every style of this map's pictures,
        made in a thread."""
        for path in self._style_paths(mid):
            self._style_all(path)
        if mid in self.catalog.maps:
            self._log(_("Kartenstile für {map} werden im Hintergrund erstellt.", map=self.catalog.maps[mid].title),
                      "Overlay")

    def _style_map_one(self, mid, style):
        """1.38.10 (user): Right click → Map-Stile ▸ one style – this map's pictures in that style, in a thread
        (``_style_request``: once per picture and style)."""
        if style not in mapstyle.STYLES or mid not in self.catalog.maps:
            return
        for path in self._style_paths(mid):
            self._style_request(path, style)
        from .app_overlay import MAP_STYLES
        self._log(_("Kartenstil {style} für {map} wird im Hintergrund erstellt.", style=_(dict(MAP_STYLES)[style]),
                    map=self.catalog.maps[mid].title), "Overlay")


    def _reload_picture(self):
        """Load the map on display again (rotation/caption changed) without touching visibility or timer."""
        if not self.current:
            return
        m = self.catalog.maps[self.current[0]]
        path, _v = self._map_file(*self.current)
        if path is None:
            return
        rotation = self._map_rotation()
        try:
            frames = load_frames(path, rotation, self._map_title(m, self.current[1]))
        except Exception as e:
            self._log(Told(_("Bild konnte nicht geladen werden: {path} ({error})", path=path, error=e), path, e), "Fehler")
            return
        self.overlay.set_map(path, m.shown_label(self.current[1]), rotation, realm=self._realm_name(m), frames=frames)
        self._apply_floor()
        self._set_thumb(frames[0][0])
        self._tick_overlay(reschedule=False)


    # ============================================================= events
    def _poll(self):
        """Every 50 ms: the events of the detection, the hotkeys, the tray and the window, in order. One failing
        event is reported and the rest still runs (the loop must never stop). 1.3.4 (user: "wenn ich einen Button
        wähle, wechselt die Farbe erst nach 1 s"): after a click in the window the window is refreshed at once –
        before, the new state waited for the next _tick_overlay (up to 250 ms)."""
        self._drain_events()
        if not self._quitting:
            self.root.after(50, self._poll)

    def _poll_soon(self):
        """1.22.4 (audit, prompt.md): a click in the window is handled in the next pass of the event loop, not at
        the next _poll – it waited 0–50 ms there (measured with tools/bench.py). Only from the GUI thread (the
        timer is a Qt object); the other threads keep the 50 ms beat. 1.23.1 (review): only when the window was
        not refreshed for a click in the last SOON_GAP_S – a slider or a drag in the preview posts on every mouse
        move, and each pass refreshes the window; a stream stays at the beat's rate, a lone click comes at once."""
        if getattr(self, "_poll_soon_due", False) or self._quitting \
                or threading.current_thread() is not threading.main_thread() \
                or time.monotonic() - getattr(self, "_ui_refresh_t", -1e9) < SOON_GAP_S:
            return
        self._poll_soon_due = True
        self.root.after(0, self._poll_soon_run)

    def _poll_soon_run(self):
        self._poll_soon_due = False
        self._drain_events()

    def _drain_events(self):
        """Every event waiting, in order (from _poll and _poll_soon_run; never nested – a handler that pumps the
        event loop leaves the queue to the pass already running)."""
        if getattr(self, "_draining", False):
            return
        self._draining = True
        try:
            self._drain_events_now()
        finally:
            self._draining = False

    def _drain_events_now(self):
        clicked = False
        while not self._quitting:
            try:
                ev = self.events.get_nowait()
            except queue.Empty:
                break
            t0 = time.perf_counter()
            clicked = clicked or (isinstance(ev, tuple) and ev[0] == "ui")
            try:
                self._dispatch(ev)
            except Exception:
                self._report_once("Ereignis", traceback.format_exc())
            took = (time.perf_counter() - t0) * 1000
            if took >= 30:
                self.root.note("Ereignis " + _event_name(ev), took)
        if clicked and not self._quitting:
            self._ui_refresh_t = time.monotonic()           # 1.23.1: _poll_soon waits SOON_GAP_S after this
            try:
                self._qt_refresh()
            except Exception:
                self._report_once("Fenster", traceback.format_exc())

    def _dispatch(self, ev):
        if isinstance(ev, tuple) and ev[0] == "hotkey":
            self._hotkey(ev[1])
        elif isinstance(ev, tuple) and ev[0] == "hotkey_failed":
            self._hotkey_failed(*ev[1:])
        elif isinstance(ev, tuple) and ev[0] == "calc":
            self._calc_advised(*ev[1:])
        elif isinstance(ev, tuple) and ev[0] == "srv_ping":
            self._srv_ping_done(ev[1])
        elif isinstance(ev, tuple) and ev[0] == "srv_fw":
            if ev[1]:
                self._log(_("Firewall-Regeln von Make Your Choice („Enforced“) gefunden – sie sperren "
                            "Regionen unabhängig von der hosts-Datei. In Make Your Choice „Revert to Default“ "
                            "drücken."), "Fehler")
                self.srv_status.set(_("Achtung: Firewall-Regeln von Make Your Choice aktiv (siehe Log).")
                                    + "  " + self.srv_status.get())
        elif isinstance(ev, tuple) and ev[0] == "tray":
            if str(ev[1]).startswith("page:"):                      # 1.17: tray → window on that page
                self._show_main()
                if self.qt is not None:
                    self.qt.show_page(ev[1][5:])
            else:
                {"open": self._show_main, "toggle": self.toggle_overlay,
                 "quit": self._quit_asked}.get(ev[1], lambda: None)()
        elif isinstance(ev, tuple) and ev[0] == "autostart":
            self._autostart_state(*ev[1:])
        elif isinstance(ev, tuple) and ev[0] == "setup_done":
            self._setup_done(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "status_log":
            self._log(ev[1], "System")
        elif isinstance(ev, tuple) and ev[0] == "upd_check":
            self._update_checked(*ev[1:])
        elif isinstance(ev, tuple) and ev[0] == "status_upd":
            self.upd_status.set(ev[1])
            self._update_say(ev[1], percent=ev[2] if len(ev) > 2 else None, amount=ev[3] if len(ev) > 3 else None)
        elif isinstance(ev, tuple) and ev[0] == "upd_ready":
            self._release_ready(*ev[1:])
        elif isinstance(ev, tuple) and ev[0] == "upd_failed":
            self._release_failed(ev[1])
        elif isinstance(ev, tuple) and ev[0] == "srv_wait":
            self._srv_waiting()
        elif isinstance(ev, tuple) and ev[0] == "srv_job":
            self._srv_job_done(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "ui":
            self._qt_event(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "obs":
            self._rec_event(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "spotify":          # 1.8: status / token of "Als nächstes"
            self._spotify_event(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "youtube":          # 1.10: upload status / queue / done
            self._youtube_event(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "claude":           # 1.26: Claude's answer for the palette
            self._claude_event(ev[1], ev[2])
        elif isinstance(ev, tuple) and ev[0] == "call":       # from a window procedure (overlay, HUD)
            ev[1](*ev[2])
        elif isinstance(ev, tuple) and ev[0] == "backup":     # 1.8.80: the daily copy is done
            self._backup_done(ev[1])
        else:
            self._event(ev)

    def _hotkey(self, name):
        if not scope.visible(self.settings, (name,), scope.HIDDEN_HOTKEYS):        # pressed just before "Minimal" gave the key back
            return
        {"toggle_overlay": self.toggle_overlay, "next_variant": self.next_variant, "scan_now": self.scan_now,
         "next_map": lambda: self.step_map(1), "prev_map": lambda: self.step_map(-1),
         "bigger": lambda: self._resize(0.03), "smaller": lambda: self._resize(-0.03),
         "edit_position": self.toggle_edit, "rotate_map": self.rotate_map, "next_floor": self.next_floor,
         "reject_map": self.reject_detection, "mark_clip": self.mark_clip, "record_toggle": self.record_toggle,
         "record_pause": self.record_pause_toggle,                                               # 1.15
         "timer_1": lambda: self.timer_start(0), "timer_2": lambda: self.timer_start(1),           # 1.57.116
         "timer_3": lambda: self.timer_start(2), "timer_4": lambda: self.timer_start(3),
         "timer_clear": self.timer_clear, "chase_toggle": self.chase_toggle,                      # 1.57.117
         "chase_swap": self.chase_swap, "chase_reset": self.chase_reset,
         "streak_win": lambda: self.streak_verdict(True),                                           # 1.57.118
         "streak_loss": lambda: self.streak_verdict(False)}.get(name, lambda: None)()

    def _event(self, ev):
        k, d = ev.kind, ev.data
        if (k in ("menu", "match_end", "score", "hooks", "hook_final")      # CR-2: score too; 1.57.121: hooks
                and d.get("gen") not in (None, self._watch_gen)):
            return                               # about a map that is no longer on display
        if k == "status":
            self._set_status(d["text"], d.get("problem", False))
        elif k == "banner":
            self._log(_("Map-Banner gefunden, lese …"), "Erkennung")
        elif k == "detected":
            m = self.catalog.maps.get(d["map_id"])
            if not m:
                return
            rej = self._rejected
            if rej and rej[0] == d["map_id"] and time.time() - rej[1] < REJECT_HOLD:
                return                              # the same banner again: the user said it is wrong
            restarted = self.round.detected(time.time())
            # 1.57.174 (audit): a new round on the same map (its end missed, DBD minimised) is a new one for the
            # worker as well – it went on with the points, hooks and loadouts of the last round
            same = (not restarted and self.current == (d["map_id"], d["variant"]) and self.source == "auto"
                    and not self.hidden_after_match and not self.round_over and not self.menu_paused
                    and self.user_visible)
            vp = d["variant_probability"]
            detail = _("automatisch erkannt ({p})", p=f"{d['probability']:.0%}")
            if len(m.variants) > 1:
                detail += " · " + _("Layout {n} ({p})", n=roman(d["variant"]), p=f"{vp:.0%}")
            if restarted:
                self._log(_("Rundentimer gestartet."), "Erkennung")
            if restarted or self._hist is None:
                self._hist_open(d["map_id"], d["variant"], "auto", lobby=d.get("lobby"))
                self._hist_decision(d)
            if self._unsure and not d.get("unsure") and same:
                self._clear_unsure(confirmed=True)  # later frames of the banner read it cleanly
            if not same:
                self.show_map(d["map_id"], d["variant"], "auto", detail, keep_timer=True)
                if d.get("unsure"):
                    self._unsure = {"label": m.shown_label(d["variant"]), "t": time.time(), "shown": False,
                                    "fit": d.get("name_fit", 0.0), "name": d["name_text"]}
                self._log(_("Erkannt: {map} – gelesen „{name}“ / „{realm}“", map=m.shown_label(d["variant"]),
                            name=d["name_text"], realm=d["realm_text"]), "Erkennung")
                if len(m.variants) > 1 and vp < 0.8:
                    self._layout_unsure = True
                    self._log(_("Layout unsicher – falls falsch: Layout-Knopf oder {keys}.",
                                keys=pretty(self.settings["hotkeys"].get("next_variant") or "–")), "Erkennung")
        elif k == "ignored":                       # banner-like text well into a round (worker: strict reading)
            m = self.catalog.maps.get(d.get("map_id") or "")
            if m is None or (self.current and self.current[0] == m.id):
                return                              # nothing that looked like another map
            self._log(_("Mitten in der Runde „{name}“ / „{realm}“ gelesen (am ehesten {map}) – ignoriert: Map-Banner "
                        "gibt es nur am Rundenstart, und die Lesung war nicht eindeutig.", name=d.get("name_text") or "",
                        realm=d.get("realm_text") or "", map=m.shown_label(1)), "Erkennung")
        elif k == "game_language":                # 1.48: the banner is in a game language not ticked
            self._game_language(d.get("code"), d.get("name_text") or "")
        elif k == "unknown":
            txt = d.get("name_text") or "?"
            # 1.57.149: text that fits no map is whatever stood on the screen (a tooltip, a search field, a
            # player's name – as the diagnosis since 1.57.107): the log, which is passed on, shows its length
            # only; "Zuordnen …" still shows the text itself
            self._log(_("Banner gesehen, aber keine bekannte Map: „{text}“. Map manuell wählen "
                        "oder mit „Zuordnen …“ dauerhaft zuordnen.", text="•" * min(len(txt), 24)), "Erkennung")
            if name_chars(fold_any(txt)) >= self.catalog.MIN_ALIAS:     # CR-006: a banner in any script
                self._unknown = (txt, d.get("realm_text") or "")
        elif k == "queue":
            self._queue_event(d)
        elif k == "loadouts":                     # 1.57: the pause menu's loadouts of the round on display
            self._loadouts_event(d)
        elif k == "bloodpoints":                  # 1.13: a reading of the bloodpoint counter in the lobby
            self._bp_reading(d)
        elif k == "hooks":                        # 1.57.121: the survivors' states read from DBD's list
            self._hooks_event(d)
        elif k == "hook_final":                   # 1.57.134: … their last states at the round's end
            self._hud_event(d)
        elif k == "score":                        # 1.57.56: points per category counted from the score events
            self._score_event(d)
        elif k == "score_icon":                   # 1.57.67: the game's own icon of a category, taken from the screen
            self._score_icons_load()
        elif k == "match_loading":                # FSC-0102: the loading screen after the lobby (recording from here on)
            self._match_loading(d)
        elif k == "match_back":                   # … led back to a lobby: no match
            self._match_back()
        elif k == "match_start":                  # 1.6: end of the loading screen
            self._match_started(d)
        elif k == "match_end":
            self._clear_unsure()                  # a whole round on that map: it was real
            self._round_ended(d.get("t") or time.time())
            if d.get("role"):
                self._log(_("Ergebnisbildschirm: gespielt als {role}.", role=self._role_name(d["role"])), "Erkennung")
                self._queue = dict(self._queue, role=d["role"])
            if self.overlay.has_map() and not self.settings.get("hide_after_match", True):
                if not self.round_over:           # 1.57.173: the round ends all the same, only the map stays
                    self.round_over = True
                    self._log(_("Runde vorbei ({reason}).", reason=_(d.get("reason") or "Ergebnisbildschirm")),
                              "Erkennung")
                    self._tick_overlay(reschedule=False)
            elif self.overlay.has_map() and not self.hidden_after_match:
                was_visible = self.user_visible
                self.hidden_after_match = True
                self.menu_paused = False
                reason = _(d.get("reason") or "Ergebnisbildschirm")
                self._log(_("Runde vorbei ({reason}) – Overlay ausgeblendet.", reason=reason) if was_visible
                          else _("Runde vorbei ({reason}).", reason=reason), "Erkennung")
                self._tick_overlay(reschedule=False)
            # 1.8.38: the round is saved after the overlay is hidden – an error in the statistics (history file,
            # stats page) must not keep the map up: the worker sends no second match_end
            self._closed_round = (d.get("gen"), (self._hist or {}).get("t"))      # 1.11.8: for a later role
            try:
                self._hist_close(d.get("t") or time.time(), d.get("role"), d.get("end"))
            except Exception:
                self._report_once("Rundenverlauf", traceback.format_exc())
        elif k == "result_role":                  # 1.11.8: the result screen's role on a second look
            self._result_role(d)
        elif k == "menu":
            if d.get("on"):
                if self.overlay.has_map() and not self.hidden_after_match and not self.menu_paused:
                    self.menu_paused = True
                    self._log(_("Menü offen – Overlay pausiert."), "Overlay")
                    self._tick_overlay(reschedule=False)
            elif self.menu_paused:
                self.menu_paused = False
                self._log(_("Zurück im Spiel – Overlay wieder sichtbar."), "Overlay")
                self._tick_overlay(reschedule=False)
        elif k == "watch_info":
            self._log(d.get("text", ""), "Erkennung")
        elif k == "banner_missed":                # no banner decided a while after the match began (once a round)
            self._banner_missed()
        elif k == "warn":
            text = f"{d['key']}: {last_line(d['error']) or d['key']}" if d.get("error") else d.get("text", "")
            self._log(_("{text} – Details in fogscout.log", text=text), "Fehler")
        elif k == "scan_result":
            self._scan_result(d)
        elif k == "error":
            self._log(_("Die Erkennung ist abgestürzt – Details in fogscout.log"), "Fehler")
            log.error(d["text"])
            # 1.8.38: the status line and the tray dot say it too (the window is mostly hidden while playing)
            self._worker_status = _("Die Erkennung ist abgestürzt – bitte Fog Scout neu starten.")
            self._worker_problem = True
            self._inform("Fog Scout", _("Die Erkennung ist abgestürzt:") + "\n\n" + tail(d["text"], 1500))

    # ---------------------------------------------------------- round timer
    def _round_started(self, t):
        self.round.start(t)
        self._log(_("Rundentimer gestartet."), "Erkennung")

    def _round_ended(self, t):
        if self.round.stop(t):
            self._log(_("Rundentimer gestoppt: {time}.", time=fmt_duration(self.round.elapsed(t))), "Erkennung")

    def _tick_timer(self):
        r = self.round
        overlay_text = fmt_duration(r.elapsed(time.time())) if r.start_t is not None and r.running else ""
        self.overlay.set_timer(overlay_text if self.settings["overlay"].get("show_timer", True) else "")

    def _set_status(self, text, problem=False):
        """Technical status from the worker: goes to the log; the status line shows a plain summary.
        ``problem`` (1.55.3) = the worker's flag that it needs action (red status, tray dot)."""
        self._worker_status = text
        self._worker_problem = bool(problem)
        self._log(text, "System")

    def _scan_result(self, d):
        hits = d.get("hits") or []
        if d.get("error"):
            self._log(_("Scan fehlgeschlagen: {error}", error=d["error"]), "Fehler")
            return
        maps = [h for h in hits if h.kind == "map"]
        if maps:
            h = maps[0]
            m = self.catalog.maps[h.map_id]
            self.show_map(h.map_id, h.variant, "scan", _("per Scan gefunden: „{text}“", text=h.text))
            if self._hist is None:
                self._hist_open(h.map_id, h.variant, "scan")
            self._log(_("Scan ({s} s): {map}", s=f"{d['seconds']:.1f}", map=m.shown_label(h.variant)), "Erkennung")
            return
        realms = [h for h in hits if h.kind == "realm" and h.realm]
        if realms:
            realm = realms[0].realm
            in_realm = [m for m in self.catalog.maps.values() if m.realm == realm]
            if len(in_realm) == 1:
                self.show_map(in_realm[0].id, 1, "scan", _("Realm „{realm}“ hat nur diese Map", realm=realms[0].text))
                if self._hist is None:                       # 1.57.174: as above – no round, no recording before
                    self._hist_open(in_realm[0].id, 1, "scan")
            else:
                self._search_maps(self.catalog.realms.get(realm, {}).get("en", realm))
                self._log(_("Scan: Realm „{realm}“ gefunden – bitte Map in der Liste wählen.", realm=realms[0].text), "Erkennung")
            return
        self._log(_("Scan ({s} s): kein Map- oder Realm-Name auf dem Bildschirm.", s=f"{d['seconds']:.1f}"), "Erkennung")

    # ============================================================ overlay
    def _no_bar_defaults(self, data: dict) -> bool:
        """1.46.8: ``data`` (settings nobody has chosen yet) on this PC – on a primary screen without black bars
        beside a 16:9 picture the elements that stand in the bars start switched off (config.no_bar_defaults).
        True when that was done."""
        from .config import no_bar_defaults
        w, h = self.root.screen_size()
        if layout.side_bars(w, h):
            return False
        no_bar_defaults(data)
        return True

    def _game_rect(self):
        now = time.time()
        if now - self._game_checked > 1.0:
            self.game = find_game_window(self.game)   # 1.34.1 (P4): the known window checked first
            self._game_checked = now
            self._note_window()
        stage = self._stage_rect()                  # 1.57.160: everything in a window of its own – its rectangle
        if stage is not None:
            return stage
        if self.game and not self.game.minimized and self.game.width > 100:
            return self.game.rect
        return (0, 0) + self.root.screen_size()

    # the tick's steps: (name for errors and the lag list, methods) – each in its own try
    TICK_STEPS = (("Umfang", ("_scope_tick",)),                    # FSC-0081: first – the others see what is switched off
                  ("overlay", ("_tick_unsure", "_tick_timer", "_stage_sync", "_place_overlay", "_stage_feed")),
                  ("layout", ("_layout_size_tick",)),
                  ("offizielle Daten", ("_official_tick", "_joined_ahead_tick")),
                  ("show", ("_show_tick",)),
                  ("hotkeys", ("_hotkeys_tick",)), ("tray", ("_tray_tick", "_rec_tick", "_scene_tick", "_hasher_tick")),
                  ("youtube", ("_youtube_tick",)),
                  ("eigene Last", ("_selfload_tick",)), ("claude", ("_claude_cost_tick",)), ("Qt", ("_qt_refresh",)))

    def _tick_overlay(self, reschedule=True):
        # 1.8.67 (user: "Statistik dauert ewig zum Laden"; the diagnosis only said "App._tick_overlay 6005 ms"): each
        # step that holds the window up gets its own line in the lag list ("Takt: Qt", "Takt: offizielle Daten" …)
        idle = scope.IDLE_STEPS if scope.minimal(self.settings) else ()
        for key, names in self.TICK_STEPS:
            t0, slow = time.perf_counter(), False
            try:
                for name in names:
                    if name in idle:
                        continue
                    t1 = time.perf_counter()
                    try:
                        getattr(self, name)()
                    finally:
                        took = (time.perf_counter() - t1) * 1000
                        if len(names) > 1 and took >= SLOW_MS:      # 1.57.112: which of them ("Takt: overlay 6539 ms")
                            slow = True
                            self.root.note(f"Takt: {key} ({name})", took)
            except Exception:
                self._report_once(key, traceback.format_exc())
            if not slow:
                self.root.note(f"Takt: {key}", (time.perf_counter() - t0) * 1000)
        try:
            status = _("Rundenende-Erkennung: {state}", state=self.worker.watch_status)
            if status != self.watch_var.get():
                self.watch_var.set(status)
        except Exception:
            pass
        if reschedule:
            self.root.after(250, self._tick_overlay)

    def _show_tick(self):
        if restart.show_requested(getattr(self, "_show_event", None)):
            self._show_main()

    REPORT_LOG_S = 60.0              # 1.38.9: the same error's full text goes to the log at most this often …
    REPORT_UI_S = 600.0              # … and the window says again that it keeps coming at most this often

    def _report_once(self, key, text, now=None):
        """Log an unexpected error. 1.38.9: before, every call wrote the full traceback to the log – from a tick step
        up to four times a second, into a log file without a size limit – and the window said it only the first
        time, never that it kept coming. Now like the worker's ``_tick_failed``: the full text at most every
        REPORT_LOG_S per (kind, last line), the next entry with how often it came meanwhile; the window the first
        time and then at most every REPORT_UI_S with the count."""
        now = time.monotonic() if now is None else now
        last = last_line(text)
        counts = self.__dict__.setdefault("_error_counts", {})
        counts[key] = counts.get(key, 0) + 1
        st = self.__dict__.setdefault("_error_state", {}).setdefault(
            (key, last), {"log": None, "ui": None, "n_log": 0, "n_ui": 0, "since_log": "", "since_ui": ""})
        for side in ("log", "ui"):
            if not st["n_" + side]:
                st["since_" + side] = time.strftime("%H:%M")
            st["n_" + side] += 1
        if st["log"] is None or now - st["log"] >= self.REPORT_LOG_S:
            again = st["n_log"] - 1
            log.error("%s%s", text, f"\n({again}× ohne Eintrag seit {st['since_log']})" if again else "")
            st["log"], st["n_log"] = now, 0
        if key not in self._errors_seen:
            self._errors_seen.add(key)
            self._log(_("{text} – Details in fogscout.log", text=f"{key}: {last}"), "Fehler")
            st["ui"], st["n_ui"] = now, 0
        elif st["ui"] is None or now - st["ui"] >= self.REPORT_UI_S:
            self._log(_("{text} ({n}× seit {since}) – Details in fogscout.log", text=f"{key}: {last}", n=st["n_ui"],
                        since=st["since_ui"]), "Fehler")
            st["ui"], st["n_ui"] = now, 0

    # ============================================================ settings

    def _preview_data(self) -> dict:
        """What the overlay tab's preview draws (1.64: every element, rendered like in the game): the screen DBD
        runs on (full screen) with the map + timer/record, the system values with "today" and the music
        card where the game would show them (preview.layers). Rendered again only when something changed."""
        from . import preview
        o = self.settings["overlay"]
        _gx, _gy, gw, gh = self._game_rect()
        pic, stacked = None, 1
        if o.get("show_map", True):
            pic, stacked = self._preview_map() if self.current else (None, 1)
            pic = pic or self._preview_sample()
        m = self.catalog.maps.get(self.current[0]) if self.current else None
        if m is None and pic is not None:                  # the sample picture: the catalog's first map
            m = next((e for e in self.catalog.maps.values() if self._map_file(e.id, 1, request=False)[0]), None)
        name = m.shown_label(self.current[1] if self.current else 1) if m else _("Map-Name")
        caption = name if o.get("show_caption", True) and pic is not None else ""
        on = bool(o.get("show_info", True))               # 1.57.49: the element "Infos" switched off
        info = {"timer": "3:27" if on and o.get("show_timer", True) else "",
                "record": _("Bilanz: Ø 2,8 Kills · 12 Runden") if on and o.get("show_record", False) else "",
                "last": self._preview_last() if on and o.get("show_last_round", False) else (),
                "score": scoreview.for_overlay({"brutality": 4300, "deviousness": 1450, "hunter": 8260, "sacrifice": 10000},
                                               (), o.get("score_style", scoreview.DEFAULT_STYLE),
                                               o.get("score_dir", "auto"))
                if on and o.get("show_score", True) and self.settings.get("score_track", True) else (),   # 1.57.56
                "memo": mapnotes.lines(mapnotes.get(self.settings.get(mapnotes.KEY), self.current[0]))
                if on and self.current and o.get("show_notes", True) else (),   # 1.8.54: the own note
                "name": name if pic is not None and o.get("show_name", True) else "",   # the styled card's header
                "realm": self._realm_name(m) if m and pic is not None and o.get("show_name", True) else ""}
        side = self.settings.get("sysinfo", "off")
        sys_on, today = side in HUD_SHOWN, bool(o.get("show_today", True))
        now = time.time()
        rows = []
        if sys_on:
            psnap, pfields = self._sys_show()             # FSC-0074: the fields the overlay has now
            rows, pfields = self._hud_content(psnap, pfields)
        today_rows = self._today_rows(now) if today else None
        hud_side = self._hud_side() if sys_on else ""
        music = preview.music_rows(self.media.now, now) if o.get("show_media", True) else None
        upnext = self._upnext(self.media.now, sample=True) if music else None      # 1.8: the Spotify queue
        accent = self._skin_accent()                     # 1.3: the modern styles use the theme's colour
        layout_in = self._inputs_choice.layout(o.get("inputs_layout", "auto"), inputs.SAMPLE) \
            if o.get("show_inputs", False) else None       # 1.39: the input card with made-up keys
        layout_lo = ((lambda oo, game: loadouts_placed(oo, game, LOADOUT_SAMPLE, bool(self.overlay.editing), True))
                     if o.get("show_loadouts", False) else None)    # 1.57: the loadouts with a made-up board
        hud_pic = None                                    # 1.57.75: the system values as a picture (sysview)
        if rows and self._hud_view() != "rows":
            view = self._hud_view()
            phist = self._charts_sys if len(self._charts_sys.rows) >= 2 else sysview.sample_history()
            hud_pic = ((lambda h, mw: sysview.draw(view, psnap, phist if view == "curves" else None,
                                                   max(int(h * sysview.WIDTH), int(mw)), True, accent_rgba(accent), pfields)),
                       sysview.look_key(view, psnap, pfields, accent, len(phist.rows)))
        chart_items = charts_samples(o, self._sys_show()[1]) if o.get("show_charts", False) else []       # 1.57.73: made-up values
        layout_ch = ((lambda gh, avail: charts_picture(o, chart_items, gh, avail, accent, bool(self.overlay.editing)))
                     if chart_items else None)
        timer_items = (timers.sample(o) + ([timers.hook_sample()] if o.get("hook_row") else [])   # 1.57.116/121
                       if o.get("show_timers", False) else [])                                  # made-up values
        layout_du = ((lambda gh: duel.picture(*duel.sample(), duel.height(o, gh), accent_rgba(accent), duel.names(o),
                                              bool(self.overlay.editing)))
                     if o.get("show_duel", False) else None)                    # 1.57.125: the 1v1 scoreboard
        layout_ti = ((lambda gh, avail: timers_picture(o, timer_items, gh, avail, accent, bool(self.overlay.editing)))
                     if timer_items else None)
        key = (gw, gh, stacked, repr(sorted((k, v) for k, v in o.items() if not isinstance(v, dict))), hud_side,
               bool(self.overlay.editing), accent,
               repr(rows), repr(today_rows), repr(self.settings.get("sysinfo_pos")), id(pic), caption, repr(info),
               repr(hud_pic[1]) if hud_pic else None,
               self._map_height(), repr(music[0]) if music else None, id(music[1]) if music else None, repr(upnext))
        cached = getattr(self, "_preview_cache", None)
        if cached is None or cached[0] != key:
            # rendered at a smaller game height (everything scales with it) and drawn back at screen size
            f = min(1.0, preview.RENDER_H / max(1, gh))
            fits = {}                                    # 1.8.24: how much the bar holds each element back
            zones = {}                                   # FSC-0082: the lines' part of the map's layer
            layers, rect = preview.layers(round(gw * f), round(gh * f), o, hud_side, rows,
                                          self.settings.get("sysinfo_pos"), pic, caption, info, self._map_height(),
                                          music, today_rows, bool(self.overlay.editing), accent, upnext, fits,
                                          inputs=layout_in, loadouts=layout_lo, charts=layout_ch, hud_pic=hud_pic,
                                          timers=layout_ti, duel=layout_du, zones=zones, stacked=stacked)
            self._preview_cache = cached = (key, layers, tuple(round(v / f) for v in rect), f, fits, zones)
        _key, layers, (x, y, w, h), f, fits, zones = cached
        boxes = [(name, (round(lx / f), round(ly / f), round(img.width / f), round(img.height / f)))
                 for name, img, lx, ly in layers]
        return {"screen": (gw, gh), "bar": layout.bar_width(gw, gh), "rect": (x, y, w, h, h),
                "layers": [(name,) + box for name, box in boxes],
                # 1.45: elements put on another by hand – allowed, shown red while moving
                "overlaps": sorted(layout.own_overlaps(boxes, layout.own_places(o, hud_side))),
                "pics": {name: img for name, img, _lx, _ly in layers}, "opacity": o["opacity"], "fits": dict(fits),
                "zones": {n: (z[0],) + tuple(round(v / f) for v in z[1:]) for n, z in zones.items()},
                "opacities": {n: float(o.get(k, o["opacity"])) for n, k in OPACITY_KEYS.items()},
                "editing": bool(self.overlay.editing), "selected": getattr(self, "_sel", "map"),
                # 1.8.14; 1.8.15 (user: "ich sehe die Balken nicht beim Bearbeiten"): while moving the lines show
                # even when the limiter is off – faint, dragging one switches it on
                "limits": layout.bar_bands(o if o.get("bar_limits_on") or not self.overlay.editing
                                           else dict(o, bar_limits_on=True), (0, 0, gw, gh), int(gh * o["margin"])),
                "limits_on": bool(o.get("bar_limits_on")),
                "locked": sorted(self._locked_names()),                  # 1.46: the editor's locks
                "layout_key": self.settings.get("layout_key") if self.settings.get("layout_per_size", True) else "",
                "limits_same": bool(o.get("bar_limits_same", False))}

    def _preview_map(self) -> tuple:
        """(picture, floors in it) of the map on display for the preview. 2.0.1 (user: Midwich stands in the game with
        both floors one below the other, the preview showed one): a map with floors as the overlay shows it now –
        all of them or the one chosen; kept until that changes."""
        if not self.overlay.floors():
            self._preview_floors = None
            return self._overview_thumb(), 1
        full, stacked = self.overlay.floor_picture()
        kept = getattr(self, "_preview_floors", None)
        if kept is None or kept[0] is not full:
            small = full.copy()
            small.thumbnail((480, 480 * stacked))
            kept = self._preview_floors = (full, small)
        return kept[1], stacked

    def _preview_last(self) -> tuple:
        """The line "Zuletzt hier" for the preview: the one on display, else a sample of the same shape."""
        shown = getattr(self.overlay, "_last", ())
        if shown:
            return shown
        date = time.strftime("%d.%m.%y", time.localtime(time.time() - 2 * 86400))
        return (_("Zuletzt hier: {date} · {result}", date=date, result="3K"),
                _("Zuletzt hier: {date} · {result}", date=date, result=_("aufgegeben")))

    def _preview_sample(self):
        """A map picture for the preview while none is on display (the first one of the catalog), loaded once –
        1.8.21: the original until the map style's picture is made (``_style_ready`` drops it then). 1.11.1 (user
        diagnosis "Takt: layout 74 ms" at the start; measured 250 ms here: WebP decode + convert + thumbnail): loaded
        in a thread – the preview goes without a map picture for the few ticks until it is there."""
        pic = getattr(self, "_preview_pic", None)
        if pic is None and getattr(self, "_preview_token", None) is None:
            mid, path = next(((mid, p) for mid, p in ((mid, self._map_file(mid, 1)[0]) for mid in self.catalog.maps)
                              if p), (None, None))
            if path:
                token = self._preview_token = object()
                title = self._map_title(self.catalog.maps[mid], 1)            # 1.50: the name in the UI language
                threading.Thread(target=self._preview_load, args=(path, token, title), daemon=True,
                                 name="preview-sample").start()
        return pic

    def _preview_load(self, path, token, title=""):
        try:
            with open_picture(path) as im:
                im.seek(0)
                pic = im.convert("RGBA")
            if title:
                from .mapimage import retitle
                pic = retitle(pic, title)
            pic.thumbnail((480, 480))
        except (OSError, ValueError):
            pic = None
        if self._preview_token is token:            # not dropped meanwhile (map style changed)
            self._preview_pic = pic

    def _preview_drop(self):
        """The sample picture anew (map style changed / its styled picture is there)."""
        self._preview_pic, self._preview_token = None, None

    def _preview_pick(self, value):
        if value[0] == "menu":                    # 1.8.10: right click on an element
            self._preview_menu(value[1], (value[2], value[3]))
            return
        if value[0] == "select":                  # 1.64.9: a click on an element picks it for the size slider
            self._select(value[1])
            return
        if not self.overlay.editing:              # only after "Anordnen" (user, 1.64.1)
            return
        name = value[1] if value[0] in ("place", "resize") else getattr(self, "_sel", "map")
        if value[0] in LOCKED_TOO and self._el_locked(name):     # 1.46: a locked element stays where it is
            return
        if value[0] == "resize":                  # corner of the picked element / wheel over it
            self._resize_to(value[1], value[2])
            return
        if value[0] == "limit":                   # 1.8.14: a limiter line of a black bar
            self._limit_dragged(value[1], value[2], value[3])
            return
        if value[0] == "nudge":                   # arrow keys (1.65)
            self._nudge(value[1], value[2])
            return
        self._preview_pick_now(value)

    def _game_menu(self, name):
        """1.46.2 (Saru: „Rechtsklick im Overlay, um das Feld auszublenden“): a right click on an element in the game
        while arranging opens the preview's quick actions (hide, reset, size, lock) at the mouse pointer; until
        1.46.1 it only put the element back at its usual place (that is the menu's first line now)."""
        self._preview_menu(name, None)

    def _preview_menu(self, name, pos):
        """1.8.10: quick actions of one overlay element (right click in the preview): size back to the default,
        dark area behind it, hide ("Heute"/music) – the same switches as on the page."""
        self._select(name)
        reg = self.__dict__.get("_qt_reg", {})
        dark = reg.get({"map": "ov.map_backdrop", "text": "ov.map_backdrop", "hud": "ov.hud_backdrop",
                        "today": "ov.today_backdrop", "charts": "ov.charts_backdrop",
                        "timers": "ov.timers_backdrop",
                        "music": "ov.media_backdrop"}.get(name, ""))
        locked = self._el_locked(name)
        items = [("place", _("Position zurücksetzen"), not locked),     # 1.44.2: like a right click in the game
                 ("size", _("Grösse zurücksetzen"), True)]
        if dark is not None:
            items.append(("dark", _("Dunkle Fläche dahinter"), True, dark.instate(["selected"])))
        items += [None, ("lock", _("Sperren"), True, locked)]           # 1.46: the editor's lock
        items.append(("hide", _("Ausblenden"), self._el_shown(name)))   # 1.46 / 1.57.49: the list's switch

        def act(ident):
            if ident == "place":
                self._el_reset(name)
            elif ident == "size":
                if name == "map" and self._own_size_map() and self._own_size_map() in \
                        self.settings["overlay"].get("map_heights", {}):
                    self._reset_map_size()
                elif name == "map":
                    self._set_size("map", round(CONFIG_DEFAULTS["overlay"]["height"] * 100))
                else:
                    self._set_size(name, 100)
            elif ident == "dark" and dark is not None:
                dark.invoke()
            elif ident == "lock":
                self._lock_toggle(name, not self._el_locked(name))
            elif ident == "hide":
                self._el_show_switch(name, False)
        self._context_menu(items, pos, act)

    def _preview_pick_now(self, value, data=None):
        """A click or drag on the preview: an element dragged by the mouse goes where it was dropped ("place",
        1.64.1 – map, system values/"today" or music card, each to its own place); a click on an empty spot puts
        the map's centre there ("move"). Always an own position, like dragging in the game. ``data``: the look at
        the preview the place was worked out in (1.53.1, quick places: the sample picture comes from a thread, a
        second look may show the element in another size – the place would not fit it)."""
        self._layout_mark()
        data = data or self._preview_data()
        _gx, _gy, gw, gh = self._game_rect()
        if value[0] == "place":
            _what, name, x, y = value
            size = {n: (w, h) for n, _x, _y, w, h in data["layers"]}.get(name)
            if size is None:
                return
            fx = round(min(1.0, max(0.0, x / max(1, gw - size[0]))), 4)
            fy = round(min(1.0, max(0.0, y / max(1, gh - size[1]))), 4)
            if name == "map":                                        # 1.8.24: map + its lines one block
                lines = {n: (w, h) for n, _x, _y, w, h in data["layers"]}.get("text")
                extra, shift = layout.own_block(dict(self.settings["overlay"], anchor="custom"), lines,
                                                layout.stack_gap(self.settings["overlay"], gh))
                fy = round(min(1.0, max(0.0, (y - shift) / max(1, gh - size[1] - extra))), 4)
            if name in ("music", "today", "text", "inputs", "loadouts", "charts", "timers", "duel"):
                fx, fy = layout.media_own(gw, gh, size, x, y)       # by its centre (1.2.5)
            if name == "hud":
                self._hud_own_place(fx, fy)
            elif name == "music":
                self._music_own_place(fx, fy)
            elif name == "today":
                self._today_own_place(fx, fy)
            elif name == "text":                                     # 1.8.24: the map's lines apart
                self._info_own_place(fx, fy)
            elif name == "inputs":                                   # 1.39
                self._inputs_own_place(fx, fy)
            elif name == "loadouts":                                 # 1.57
                self._loadouts_own_place(fx, fy)
            elif name == "charts":                                   # 1.57.73
                self._charts_own_place(fx, fy)
            elif name == "timers":                                   # 1.57.116
                self._timers_own_place(fx, fy)
            elif name == "duel":                                     # 1.57.125
                self._duel_own_place(fx, fy)
            elif name == "map":
                self._map_own_place(fx, fy)
            return
        what, cx, cy = value
        if what != "move":
            return
        _x, _y, w, h, _mh = data["rect"]
        fx, fy = layout.pos_from_point(gw, gh, w, h, cx, cy)
        self._map_own_place(fx, fy)

    def _map_own_place(self, fx, fy):
        """The map's own position (0..1 of the free room), through the sliders like before."""
        self._syncing = True
        try:
            # 1.57.174: two places – with one, an arrow key's pixel was rounded away on a wide screen (3440 px)
            self.posx_var.set(round(fx * 100, 2))
            self.posy_var.set(round(fy * 100, 2))
            self.posx_label.configure(text=f"{fx * 100:.0f} %")
            self.posy_label.configure(text=f"{fy * 100:.0f} %")
        finally:
            self._syncing = False
        self._pos_changed()


    def _rate_changed(self):
        self.settings.set("scans_per_second", int(round(self.rate_var.get())))
        self._save_soon()


    def _detect_flags_changed(self):
        self.settings.set("auto_detect", bool(self.auto_var.get()))
        self.settings.set("hide_after_match", bool(self.hide_var.get()))
        self.settings.set("pause_in_menus", bool(self.menu_var.get()))
        self.settings.set("window_capture", bool(self.wgc_var.get()))
        self.settings.set("score_track", bool(self.score_var.get()))
        self.settings.set("hud_result", bool(self.hud_result_var.get()))           # 1.57.134
        self._update_score()                         # 1.57.174: switched off – the last points went on being shown
        if not self.menu_var.get() and self.menu_paused:
            self.menu_paused = False
            self._tick_overlay(reschedule=False)
        self.settings.set("save_debug_images", bool(self.debug_var.get()))
        self.settings.set("corpus_save", bool(self.corpus_var.get()))
        self._save_soon()

    # ---------------------------------------------------------- own map assignments
    # ---------------------------------------------------------- doubtful detection
    def _tick_unsure(self):
        """Show the doubt only if the banner did not read cleanly a moment later (fade-in frames fit worse)."""
        u = self._unsure
        if not u or u["shown"] or time.time() - u["t"] < UNSURE_DELAY:
            return
        u["shown"] = True
        keys = pretty(self.settings["hotkeys"].get("reject_map") or "–")
        self.overlay.set_note(_("? unsicher – {keys} = falsch", keys=keys))
        self._log(_("Unsicher erkannt: {map} – gelesen „{name}“, Passung {fit}. Falls falsch: {keys} oder "
                    "„Falsch erkannt“.", map=u["label"], name=u["name"], fit=f"{u['fit']:.1f}", keys=keys),
                  "Erkennung")

    def _clear_unsure(self, confirmed=False):
        u, self._unsure = self._unsure, None
        if u is None:
            return
        self.overlay.set_note("")
        if confirmed and u["shown"]:
            self._log(_("{map} bestätigt.", map=u["label"]), "Erkennung")

    def _confirm_unsure(self):
        self._clear_unsure(confirmed=True)

    def reject_detection(self):
        """The detected map is wrong: hide it, stop the timer and do not count the round."""
        if self.current is None or self.source != "auto" or self.hidden_after_match or self.round_over:
            self._log(_("Nichts zu verwerfen: keine automatisch erkannte Map eingeblendet."), "Erkennung")
            return
        label = self._current_label()
        self._rejected = (self.current[0], time.time())
        self._clear_unsure()
        if self._hist is not None:
            self._hist = None
            self.recorder.stop_round()               # 1.4: the recording ends with the round
            used = self._queue.get("used")           # the lobby goes to the next (real) round
            if used is not None and self._queue.get("found") is None:
                self._queue = dict(self._queue, found=used, used=None)
        self.round.clear()
        self.hidden_after_match = True              # waiting card again; the next banner shows its map
        self.menu_paused = False
        self._detail = _("als falsch verworfen")
        self._log(_("Verworfen: {map} – die Runde wird nicht gezählt.", map=label), "Erkennung")
        self._tick_overlay(reschedule=False)

    def _hide_unknown(self):
        self._unknown = None

    def assign_unknown(self):
        """Dialog: which map was the banner that matched nothing? Saves the read text as an alias."""
        if not self._unknown:
            return
        name, realm = self._unknown
        entries = [m for m in self.catalog.sorted_entries() if not m.custom]
        labels = [f"{m.title} ({self.catalog.realm_display(m)})" for m in entries]
        guess = self.catalog.suggest(name, realm)
        dlg = ui.Toplevel(self.ui_root)
        dlg.title(_("Map zuordnen"))
        dlg.transient(self.root)
        dlg.resizable(False, False)
        body = ui.Frame(dlg, padding=12)
        body.pack(fill="both", expand=True)
        ui.Label(body, text=_("Gelesen: „{text}“", text=name) + (f" / „{realm}“" if realm else ""),
                  wraplength=380).pack(anchor="w")
        ui.Label(body, text=_("Welche Map war das? Der Name wird künftig automatisch erkannt."),
                  style="Dim.TLabel", wraplength=380).pack(anchor="w", pady=(2, 8))
        var = ui.StringVar(value=labels[[m.id for m in entries].index(guess)] if guess in
                           [m.id for m in entries] else "")
        cb = ui.Combobox(body, textvariable=var, values=labels, state="readonly", width=44, height=18)
        cb._dbdms_name = _("Map")                          # 1.55.7: its accessible name (no label)
        cb.pack(fill="x")
        msg = ui.StringVar(value="")
        ui.Label(body, textvariable=msg, style="Dim.TLabel", wraplength=380).pack(anchor="w", pady=(6, 0))

        def ok():
            if var.get() not in labels:
                msg.set(_("Bitte eine Map auswählen."))
                return
            m = entries[labels.index(var.get())]
            problem = self.catalog.alias_problem(name, m.id)
            if problem:
                msg.set(problem)
                return
            aliases = self.settings.get("user_aliases") or {}
            aliases.setdefault(m.id, [])
            if name not in aliases[m.id]:
                aliases[m.id].append(name)
            self.settings.set("user_aliases", aliases)
            self._save_soon()
            self._reload_catalog()
            dlg.destroy()
            self._hide_unknown()
            self._log(_("„{text}“ wird jetzt als {map} erkannt (eigene Zuordnung).", text=name, map=m.title),
                      "Erkennung")
            self.show_map(m.id, 1, "manual", _("zugeordnet: „{text}“", text=name))

        row = ui.Frame(body)
        row.pack(fill="x", pady=(10, 0))
        ui.Button(row, text=_("Zuordnen"), command=ok).pack(side="right")
        ui.Button(row, text=_("Abbrechen"), command=dlg.destroy).pack(side="right", padx=6)
        dlg.bind("<Return>", lambda e: ok())
        dlg.bind("<Escape>", lambda e: dlg.destroy())
        tooltip.attach_all(dlg)
        cb.focus_set()
        self._dialog(dlg)                       # grab here, or the Qt window shows it

    def add_picture(self, from_unknown: bool = False):
        """Dialog: own picture for a known map, or a new map (prefilled from an unknown banner)."""
        from .picturedlg import PictureDialog
        name, realm = self._unknown if from_unknown and self._unknown else ("", "")
        self._picture_from_unknown = bool(name)
        PictureDialog(self, name, realm)

    def picture_saved(self, path: str, map_id, variant: int):
        self._reload_catalog()
        self._style_all(path)                    # 1.22.1: all map styles of the new picture at once
        # 1.57.174: also a picture replaced by one of another kind (.webp → .gif): the own map's id is its file's name
        if map_id is None or map_id not in self.catalog.maps:   # new map: the catalog made it from the file
            map_id = next((m.id for m in self.catalog.maps.values()
                           if m.custom and self.catalog.image_path(m.id)[0]
                           and os.path.normcase(os.path.abspath(self.catalog.image_path(m.id)[0]))
                           == os.path.normcase(os.path.abspath(path))), None)
            if getattr(self, "_picture_from_unknown", False):
                self._hide_unknown()
        rel = os.path.relpath(path, self.data_dir)
        if map_id is None:
            self._log(_("Kartenbild gespeichert: {path}", path=rel), "Overlay")
            return
        m = self.catalog.maps[map_id]
        self._log(_("Eigenes Kartenbild für {map} gespeichert: {path}", map=m.shown_label(variant), path=rel)
                  + (" – " + _("wird ab jetzt automatisch erkannt.") if m.custom else ""), "Overlay")
        self.show_map(map_id, variant, "manual", _("eigenes Bild"))

    def picture_deleted(self, label: str):
        self._reload_catalog()
        self._log(_("Eigenes Kartenbild für {map} gelöscht – das mitgelieferte gilt wieder.", map=label), "Overlay")
        if self.current and self.current[0] in self.catalog.maps:
            # 1.57.173: in a running round only the picture changes – its points, hooks and loadouts stay
            self.show_map(self.current[0], self.current[1], self.source or "manual", keep_timer=True,
                          watch=not self._map_on() or self.round_over)
        elif self.current and self._hist is not None and not self.hidden_after_match and not self.round_over:
            # 1.57.174: an own map is gone with its only picture – the round goes on without one (its end is still
            # watched for, else the round and its recording stayed open)
            self.current = self._thumb_src = self._thumb_full = None
            self._thumb_rev = getattr(self, "_thumb_rev", 0) + 1
            self.overlay.set_map(None, str(self._hist.get("map") or ""))
            self._tick_overlay(reschedule=False)
        elif self.current:
            self._unload_test_map()

    def _reload_catalog(self):
        self.catalog = Catalog(self.root_dir, self.settings["languages"], self.settings.get("user_aliases"),
                               data_dir=self.data_dir)
        self.worker.set_catalog(self.catalog)
        self._fill_list()
        self._show_aliases()

    def _show_aliases(self):
        aliases = self.settings.get("user_aliases") or {}
        items = [f"„{t}“ → {self.catalog.maps[mid].title}" for mid, ts in aliases.items() if mid in self.catalog.maps
                 for t in ts]
        self.alias_var.set("; ".join(items) if items else
                           _("Keine. Unbekannte Map-Namen lassen sich nach dem Match im Hauptfenster zuordnen."))
        self.alias_clear_btn.configure(state="normal" if items else "disabled")

    def _clear_aliases(self):
        if not self.settings.get("user_aliases"):
            return
        if not self._ask(_("Eigene Zuordnungen"), _("Alle eigenen Map-Zuordnungen löschen?"), self._clear_aliases,
                         ok_text=_("Löschen"), danger=True):
            return
        self.settings.set("user_aliases", {})
        self._save_soon()
        self._reload_catalog()
        self._log(_("Eigene Map-Zuordnungen gelöscht."), "System")

    def _game_language(self, code, text):
        """1.48: the worker read a banner that names a map only in the game language ``code`` – tick it, so the
        banner still on screen decides with the new catalog (gamelang.py). Nothing when it is off or ticked."""
        if code not in self.lang_vars or self.lang_vars[code].get() or not self.settings.get("game_lang_auto", True):
            return
        self.lang_vars[code].set(True)
        self._langs_changed()
        self._log(_("Spielsprache {lang} erkannt (Banner „{text}“) – automatisch angehakt.",
                    lang=_(LANG_NAMES.get(code, code)), text=text), "Erkennung")

    def _lang_auto_changed(self):
        self.settings.set("game_lang_auto", bool(self.lang_auto_var.get()))
        self._save_soon()

    def _langs_changed(self):
        langs = [c for c, _ in LANGS if self.lang_vars[c].get()] or ["en"]
        for c in langs:                          # 1.57.174: the last one unticked – English counts, its box shows it
            if not self.lang_vars[c].get():
                self.lang_vars[c].set(True)
        self.settings.set("languages", langs)
        self.catalog = Catalog(self.root_dir, langs, self.settings.get("user_aliases"), data_dir=self.data_dir)
        self.worker.set_catalog(self.catalog)
        self._fill_list()
        self._save_soon()
        self._log(_("Spielsprachen: {langs}", langs=", ".join(langs)), "System")

    def _apply_theme(self):
        """Dark/light: the Qt window's colours and the charts."""
        dark = bool(self.dark_var.get()) if hasattr(self, "dark_var") else bool(self.settings.get("dark_mode", True))
        if hasattr(self, "swatches"):
            self.swatches.dark = dark
        # CR-018 (code review): every chart and heatmap of the statistics, not only two of them
        for name in ("trend", "sys_trend", "bp_trend", "wait_trend", "prestige_trend", "stats_dash", "stats_heat_k",
                     "stats_heat_s"):
            chart = getattr(self, name, None)
            if chart is not None:
                chart.dark = dark
        q = getattr(self, "qt", None)
        host = q.host(str(self.shot_host)) if q is not None and hasattr(self, "shot_host") else None
        gallery = getattr(host, "content", None) if host is not None else None
        if gallery is not None and hasattr(gallery, "dark"):              # the screenshots' gallery (qt_gallery)
            gallery.dark = dark
            gallery.viewport().update()
        self._qt_theme()

    def _dark_changed(self):
        self.settings.set("dark_mode", bool(self.dark_var.get()))
        self._apply_theme()
        self._save_soon()

    def _save_soon(self):
        self._preset_state_due = True             # FSC-0082: a setting changed – the presets' status line anew
        if self._save_job:
            self.root.after_cancel(self._save_job)
        self._save_job = self.root.after(600, self.settings.save)

    # ================================================================= log
    def _log(self, text, cat="System"):
        names, text = getattr(text, "names", ()), home_masked(text)      # FSC-0049: the log page shows what the log file gets (HomeFilter) …
        entry = (time.strftime("%H:%M:%S"), cat if cat in CATS else "System", text)
        self._log_entries.append(entry)
        log.info(f"[{_(entry[1])}] {unnamed(text, names)}")       # … FSC-0138: and the names of files and players, which that does not
        q = getattr(self, "qt", None)
        if entry[1] == "Fehler" and (q is None or not q.isVisible() or q.current_key() != "log"):
            self._log_alert = True                # "Log ⚠" in the window until the log is opened

    def _log_lines(self):
        """The log lines the window shows: the categories ticked, and (1.2.19) only lines with the search text."""
        needle = fold_any(self.log_search_var.get().strip())      # CR-006: a search in any script
        if needle != self._log_search_last:                # a new search: the window draws everything anew
            self._log_search_last = needle
            self.log_text._dbdms_rev = getattr(self.log_text, "_dbdms_rev", 0) + 1
        lines = [e for e in self._log_entries if self.cat_vars[e[1]].get()
                 and (not needle or needle in fold_any(e[2]))]
        self._log_chip_counts()
        return lines[-400:], bool(self.settings.get("dark_mode", True))

    def _log_chip_counts(self):
        """1.57.104: each chip says how many lines of its kind the log holds ("Fehler 2"; no number at 0)."""
        counts = collections.Counter(e[1] for e in self._log_entries)
        for c, b in getattr(self, "log_chips", {}).items():
            text = f"{_(c)} {counts[c]}" if counts[c] else _(c)
            if b.cget("text") != text:
                b.configure(text=text)
        total = sum(counts.values())
        text = f"{_('Alle')} {total}" if total else _("Alle")
        if self.log_chip_all.cget("text") != text:
            self.log_chip_all.configure(text=text)

    def _log_chip(self, cat):
        """A chip: with every kind shown, a click shows only this one; else it switches this one on or off."""
        if all(v.get() for v in self.cat_vars.values()):
            for c, v in self.cat_vars.items():
                v.set(c == cat)
        else:
            self.cat_vars[cat].set(not self.cat_vars[cat].get())
            if not any(v.get() for v in self.cat_vars.values()):
                self._log_show_all()
                return
        self._log_filter_changed()

    def _log_show_all(self):
        for v in self.cat_vars.values():
            v.set(True)
        self._log_filter_changed()

    def _log_only_errors(self):
        for c, v in self.cat_vars.items():
            v.set(c == "Fehler")
        self._log_filter_changed()

    def _log_filter_changed(self):
        self.settings.set("log_categories", [c for c in CATS if self.cat_vars[c].get()])
        self._save_soon()
        self.log_text._dbdms_rev = getattr(self.log_text, "_dbdms_rev", 0) + 1     # the window shows it anew

    def _clear_log(self):
        self._log_entries.clear()
        self.log_text._dbdms_rev = getattr(self.log_text, "_dbdms_rev", 0) + 1

    def _tab_changed(self):
        self._qt_overview = False
        if self.nb.select() != str(self.tab_recordings):
            self._rec_preview_stop()                   # 1.8.8: the clip preview does not play on in the background
        if self.nb.select() == str(self.tab_stats):
            self._stats_render()
        if self.nb.select() == str(self.tab_settings):
            self._official_check_render()             # 1.8.78: "Abgleich mit der Stats-Seite" under Mehr
        if self.nb.select() == str(self.tab_recordings):
            self._rec_render()
        if self.nb.select() == str(self.tab_log):
            self._log_alert = False
        if self.nb.select() == str(self.tab_server):
            self._srv_refresh()
            if not getattr(self, "_fw_checked", False):
                self._fw_checked = True
                threading.Thread(target=lambda: self.events.put(("srv_fw", regions.myc_firewall_active())),
                                 daemon=True).start()
            if time.time() - self._srv_last_ping > 60 and not self._srv_busy:
                self.srv_measure()

    def _open_logfile(self):
        self._open(os.path.join(self.data_dir, "fogscout.log"))

    def _open(self, path):
        try:
            if IS_WIN:
                launch.open_path(path)                 # 1.33.3: Explorer / editor without the bundle
            else:
                self._log(Told(_("Öffnen nur unter Windows: {path}", path=path), path), "System")
        except OSError as e:
            self._log(Told(_("Kann {path} nicht öffnen: {error}", path=path, error=e), path, e), "Fehler")

    # ================================================================ quit
    def _tray_post(self, action):
        """A line of the tray's menu, on the tray's thread."""
        if action == "quit":                     # FSC-0069: no question goes out from the click on
            from . import askai
            askai.end_questions()
        self.events.put(("tray", action))

    def _quit_asked(self):
        """The user closed the window or chose „Beenden“ in the tray (user, 31.12.2026: a warning while a round runs). Not for a restart,
        an update or the end of the Windows session: those go to quit() themselves."""
        if self._hist is not None and self.game is not None and not self._quitting:
            self._show_main()                    # from the tray: the question is asked in the window
            if self.qt is not None:
                from . import askai
                askai.questions_again()          # it may stay open
                if not self._ask(_("Runde läuft noch"),
                                 _("Beendest du Fog Scout jetzt, wird diese Runde nicht fertig erfasst. Eine laufende Aufnahme endet hier und "
                                   "bleibt erhalten."), self._quit_asked, ok_text=_("Trotzdem beenden"), danger=True,
                                 cancel_text=_("Weiterlaufen lassen")):
                    return
        self.quit()

    def quit(self):
        if self._quitting:                       # e.g. tray "Beenden" and the window's X in the same poll
            return
        from . import askai
        askai.end_questions()                    # FSC-0040: also while the editors are still being secured
        askai.questions_again()                  # … which may be broken off
        if not self._quit_phase1(self.quit):     # 1.18.1: the editors' states are safe first (the watchdog after)
            return
        self._quitting = True
        if getattr(self, "exit_watchdog", False):  # 1.65.1: a step below that hangs must not keep the process
            t = threading.Timer(QUIT_WATCHDOG_S, lambda: os._exit(0))
            t.daemon = True
            t.start()
        try:
            # 1.8.38: every step on its own – one that raises must not skip saving or the other stops
            wins = [w for w in (self.media_win, getattr(self, "today_win", None), getattr(self, "info_win", None),
                                getattr(self, "inputs_win", None), getattr(self, "loadouts_win", None),
                                getattr(self, "charts_win", None), getattr(self, "timers_win", None),
                                getattr(self, "duel_win", None))
                    if w is not None]
            # first the clip saves still running: stopped, or done ones into the clips list while the recorder runs
            steps = [lambda: editors_asked(self, True),
                     self.obs_setup_cancel,                    # FSC-0100: nothing is written to OBS's settings any more
                     self._clip_saves_stop, self._tile_loaders_stop,   # 1.57.84: no ffmpeg for tiles after the end
                     self._hist_quit,                            # 1.38.24: an open round is noted as lost
                     self._yt_quit,                              # FSC-0021: before the save – its queue goes with it
                     self._stage_close, self._qt_close,
                     lambda: askai.book(self.settings.data),          # FSC-0036: no tick comes any more
                     self.settings.save, self.tray.stop, self.sysmon.stop,
                     self._inputs_quit,
                     self.media.stop, self.recorder.quit, self.spotify.quit,
                     lambda: getattr(self, "asker", None) is not None and self.asker.stop(),
                     self.worker.stop,
                     self.hotkeys.stop,
                     lambda: self.worker.join(timeout=4),        # let a running OCR call finish cleanly
                     # 1.8.38: OBS stops a round still running – else it records on and blocks the next start
                     lambda: self.recorder.join(timeout=QUIT_RECORDER_S),
                     lambda: getattr(self, "_overlay_writer", None) is not None and self._overlay_writer.clear(),
                     # FSC-0069: the answer to a question that was out already may have come meanwhile – it was paid for
                     # (not into settings that were replaced: they are not saved any more)
                     lambda: not self.settings.frozen and askai.book(self.settings.data) and self.settings.save()]
            if hasattr(self.overlay, "destroy"):
                steps.append(self.overlay.destroy)
            if self.hud is not None:
                steps.append(self.hud.destroy)
            # CR-018 (code review): the limit and snap lines too – they stayed as windows until the process ended
            steps += [w.destroy for w in wins] + [g.destroy for g in (*getattr(self, "_guides", ()),
                                                                      *(getattr(self, "_limit_guides", None) or ()),
                                                                      *(getattr(self, "_snap_guides", None) or ()))]
            steps.append(self.toast.close)
            for step in steps:
                try:
                    step()
                except Exception:
                    log.exception("Beenden")
        finally:
            self.root.quit()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":  # pragma: no cover
    sys.exit("Start mit: python -m fogscout")
