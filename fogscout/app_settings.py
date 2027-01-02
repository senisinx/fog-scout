"""Tab „Einstellungen“: language, tray/autostart, updates, backup of the settings.

Mixin of App (app.py) – the methods use App's attributes; split out of app.py unchanged."""
from __future__ import annotations

import contextlib
import copy
import logging
import os
import sys
import threading
import time
from . import __version__, backups, fsops, i18n, matchguide, obsoverlay, obsown, obsrec, obssetup, obstrial, overview, qt_theme, recroots, regions, scope, settingspec, settingstate, spotify, status, tooltip, ytupload
from . import uimodel as ui
from .capture import IS_WIN, find_game_window, foreground_root, is_game_window
from . import autostart, launch
from .launch import elevated as is_admin
from .diagnose import Told, home_masked
from .paths import frozen, installed
from .i18n import N_, _
from .appconst import HOTKEY_LABELS
from .textnorm import fmt_duration

log = logging.getLogger("fogscout")

STORED_FORMS = ("dpapi:", "plain:")      # spotify.protect's encrypted form and the Base64 of before 1.28
# FSC-0096: whom to write to (Settings › Über › Kontakt); a page opens on a click only
DISCORD_NAME = "senisin"
DISCORD_PROFILE = "https://discord.com/users/1179512486270095392"
ISSUES = "https://github.com/senisinx/fog-scout/issues"
BUG_FORM, IDEA_FORM = (f"{ISSUES}/new?template={f}.yml" for f in ("bug", "idea"))        # .github/ISSUE_TEMPLATE
MANUAL = "https://github.com/senisinx/fog-scout/blob/main/docs/{file}"       # FSC-0094: German or English, as the README has it
MOTIONS = (("auto", N_("Wie Windows")), ("on", N_("An")), ("off", N_("Aus")))       # FSC-0094: ui_motion
MAX_LOAD_S = 900.0               # lobby found → end of the loading screen: longer is no loading time (a lobby is kept 15 min)


def is_protected(stored) -> bool:
    """1.28 (audit F2): only the encrypted form counts as protected – "plain:" is Base64, not protection."""
    return spotify.is_encrypted(stored)


def read_password(stored) -> tuple[str, bool]:
    """1.16.2 (A14): ``rec_password`` as stored → (clear text, readable). Protected values are decrypted
    (spotify.unprotect); a value from before 1.16.2 is the clear text itself. Not readable (DPAPI of another
    PC or user account, broken value): ("", False) – the user types it again."""
    s = str(stored or "")
    if not s:
        return "", True
    if s.startswith(STORED_FORMS):
        pw = spotify.unprotect(s)
        return pw, bool(pw)
    return s, True



def rec_status_level(text: str, ok: bool, err: bool = False) -> str:
    """1.24.3 (phase 2, pure): the colour of the OBS line under "Verbindung testen" – it was grey like a hint, the
    error too. ok = green; a failure = red (1.24.5: the recorder marks them – ``err`` – a wrong password or "no
    obs-websocket on this port" were amber before; the text check stays for the older wording); anything else not
    ok (sound/picture source, buffer, drive) = amber. The words stay – colour is never the only sign."""
    if ok:
        return "ok"
    if err or text.startswith(_("OBS nicht erreichbar")) or text.startswith(_("Fehler")):
        return "err"
    return "warn"

CLIP_QUIET = N_("Der Sofort-Clip ist stumm, weil sich der gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.")
CLIP_QUIET_OWN = N_("Der Sofort-Clip ist stumm: Keine der dafür gewählten Tonquellen gibt es in dieser Aufnahme einzeln.")
APPEARANCES = (("light", N_("Hell")), ("dark", N_("Dunkel")), ("oled", N_("OLED-Schwarz")))   # 1.57.85: one choice

# 1.57.172 (Saru: "es ist nicht klar wie man sich mit diesen Diensten verbindet … ein neues Fenster … wo dich
# begleitet beim verbinden"): "Einrichten" opens a window that walks through one connection – per step what to do
# (step id, text) and which controls of that connection's box it needs (their keys: the window shows twins of them,
# same variable and command, so nothing is set up in two places). What a step cannot see from here (a click in the
# browser) has no "erledigt"/"offen".
GUIDE_STEPS = {
    "obs": (                                                                                       # FSC-0100: from the folder to the trial
        ("folder", N_("Schalte die Aufnahme ein und wähle, wohin die Videos kommen."), ("st.more.rec_on", "st.more.rec_dir")),
        ("sound", N_("Discord und dein Mikrofon kommen nur mit drauf, wenn du sie hier einschaltest. Alle im Gespräch müssen mit der "
                     "Aufnahme einverstanden sein."), ("st.more.rec_audio_discord", "st.more.rec_audio_mic")),
        ("choice", N_("Benutzt du OBS auch für anderes? Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt."),
         ("st.more.obs_own",)),
        ("auto", N_("Fog Scout schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. OBS muss dafür einmal "
                    "geschlossen sein."), ("st.more.obs_setup", "st.more.obs_page")),
        ("values", N_("Nur wenn das nicht geht, von Hand: In OBS „Werkzeuge → WebSocket-Servereinstellungen“ den Server aktivieren, Port "
                      "und Passwort hier eintragen und testen."),
         ("st.more.rec_port.label", "st.more.rec_port", "st.more.rec_pw.label", "st.more.rec_pw", "st.more.rec_test")),
        ("trial", N_("OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder."), ())),
    "spotify": (
        ("app", N_("Im Developer-Dashboard „Create app“ anlegen: Name frei, als API „Web API“ wählen und bei "
                   "„Redirect URIs“ genau die Adresse unten eintragen."), ("st.more.sp_dash",)),
        ("id", N_("Die „Client ID“ der App kopieren und hier einfügen."), ("st.more.sp_id",)),
        ("login", N_("Mit Spotify verbinden – der Browser fragt einmal nach der Freigabe."), ("st.more.sp_login",)),
        ("on", N_("Einschalten: die Musikkarte zeigt dann, was als Nächstes kommt."), ("st.more.sp_on",))),
    "youtube": (
        ("project", N_("In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren."),
         ("st.more.yt_console",)),
        ("client", N_("Unter „Anmeldedaten“ einen OAuth-Client vom Typ „Desktop-App“ erstellen, die JSON-Datei "
                      "herunterladen und hier laden."), ("st.more.yt_file",)),
        ("publish", N_("Unter „Zielgruppe“ die App veröffentlichen – sonst läuft die Anmeldung alle 7 Tage ab."), ()),
        ("login", N_("Mit YouTube verbinden – der Browser fragt einmal nach der Freigabe."), ("st.more.yt_login",)),
        ("on", N_("Einschalten: neue Clips werden dann von selbst hochgeladen."), ("st.more.yt_on",))),
    "claude": (
        ("key", N_("In der {ki_site} einen API-Key anlegen und kopieren."), ("st.more.cl_keys",)),
        ("paste", N_("Den Key hier einfügen und prüfen."), ("st.more.cl_key", "st.more.cl_test")),
        ("uses", N_("Unten „Alle Einstellungen zeigen“ klicken und im Kasten „{ki}“ anhaken, wobei {ki} helfen "
                    "darf – jedes Häkchen ist eine eigene Stelle."), ())),
}
GUIDE_WRAP = 560
GUIDE_CHOICES = {("obs", "sound"), ("obs", "choice")}      # nothing is open there: what stands there counts


# 1.57.216: the sound sources that hold other people's voices (the desktop sound plays Discord too)
VOICE_SOURCES = ("discord", "desktop", "mic")


def OWN_NOTE(only_game: bool) -> str:          # noqa: N802
    """FSC-0099: what Fog Scout records by itself, read and confirmed before it does (_rec_source_own). ``only_game``: of the PC only the
    game was chosen for clips so far."""
    return "\n\n".join(filter(None, (
        _("Aufgenommen werden das Fenster von Dead by Daylight und alles, was dein PC abspielt, auch Musik. Nur den Ton des Spiels "
          "nimmt es auf, wenn du danach unter „Ton“ „DBD“ einschaltest."),
        _("Stimmen: Die Discord-App bleibt draussen, solange du sie nicht einschaltest. Startet sie erst während der Aufnahme, kann kurz "
          "jemand zu hören sein. Discord im Browser, TeamSpeak und Ähnliches sind immer mit drauf. Nimm nur auf, wenn alle im Gespräch "
          "einverstanden sind, sonst kann es strafbar sein."),
        _("Bild: Stelle DBD auf „Fenster-Vollbild“. Im echten Vollbild geht es nicht."),
        _("Für F8 und den Vorlauf schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft – vorübergehend bis rund 3,3 GB. "
          "Es löscht das selbst wieder."),
        _("Die Videos bleiben in deinem Ordner. Hochgeladen wird nur, wenn du YouTube nutzt."),
        _("Für Clips hattest du nur den Spielton gewählt. Dafür gibt es hier „DBD“ unter „Ton“. Mit PC-Ton: Häkchen unter „Clips“.")
        if only_game else "")))


def GAME_SOUND_NOTE(recording: bool) -> str:          # noqa: N802
    """FSC-0141: read and confirmed each time the game's sound alone is switched on. ``recording``: one runs now."""
    return "\n\n".join(filter(None, (
        _("Windows nimmt dann nur den Ton von Dead by Daylight auf. Musik, Browser und andere Programme fehlen, „PC-Ton“ geht dafür aus."),
        _("Dafür nennt Fog Scout Windows die Prozessnummer hinter dem DBD-Fenster. Es benutzt sie nur für den Ton, nur während es aufnimmt "
          "oder die letzten Sekunden mitlaufen, und speichert sie nirgends. Das Spiel wird dabei weder geöffnet noch ausgelesen oder verändert."),
        _("Der Hersteller von Dead by Daylight hat das weder geprüft noch ausdrücklich erlaubt."),
        _("Gerade läuft eine Aufnahme: In ihr fehlt ab jetzt der Ton des Spiels. Besser nach der Runde umstellen.") if recording else "")))


def VOICES_NOTE(own: bool = False) -> str:          # noqa: N802 – a text, translated when asked for
    """``own``: Fog Scout records by itself (FSC-0099)."""
    return "\n\n".join((
        _("In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den PC-Ton. "
          "Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist "
          "das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.") if own else
        _("In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den Desktop-Ton. "
          "Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist "
          "das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube."),
        _("Discord wieder entfernen: Discord liegt auf einer eigenen Tonspur. Schalte es im Clip-Editor aus und speichere neu – "
          "die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube "
          "geht, steht unter Einstellungen → Verbindungen → YouTube.") if own else
        _("Discord wieder entfernen: Schreibt OBS jede Tonquelle auf eine eigene Spur, schaltest du Discord "
          "im Clip-Editor aus und speicherst neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der "
          "Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → "
          "Verbindungen → YouTube."),
        _("Ändern: Einstellungen → Aufnahmen.")))


def _locked(settings) -> bool:
    """Another program held settings.json at the start: what is in ``settings`` are the defaults."""
    return bool(getattr(settings, "locked", False))


class SettingsTab:
    # --------------------------------------------------------- tab: settings
    def _tab_settings(self):
        outer, f = self._scroll_tab()
        self._detect_cards(f)                        # 1.8.78: Erkennung + Spielsprache (app.py)
        hk = self._reg("st.hotkeys", ui.LabelFrame(f, text=_("Hotkeys"), padding=8))
        hk.pack(fill="x")
        self.hk_buttons = {}
        self._hk_rec, self._hk_mods = None, set()
        grid = ui.Frame(hk)
        grid.pack(fill="x")
        for i, (key, label) in enumerate(HOTKEY_LABELS):
            self._reg(f"st.hk.{key}.label", ui.Label(grid, text=_(label))).grid(row=i, column=0, sticky="w", pady=1)
            b = self._reg(f"st.hk.{key}", ui.Button(grid, width=22, command=lambda k=key: self._hk_begin(k)))
            b._dbdms_recording = lambda k=key: self._hk_rec == k        # for the Qt window
            b.grid(row=i, column=1, sticky="w", padx=(10, 0), pady=1)
            self.hk_buttons[key] = b
        self._hk_show_all()
        r = ui.Frame(hk)
        r.pack(fill="x", pady=(6, 0))
        self._reg("st.hk_defaults", ui.Button(r, text=_("Standard"), command=self._hk_defaults)).pack(side="left")
        self._hk_status_var()
        self._reg("st.hk_status", ui.Label(r, textvariable=self.hk_status, style="Dim.TLabel",
                                            wraplength=300)).pack(side="left", padx=8)

        nt = self._reg("st.notify", ui.LabelFrame(f, text=_("Benachrichtigungen"), padding=8))
        nt.pack(fill="x", pady=(8, 0))
        self.notify_vars = {}
        for key, label in (("lobby_notify", N_("Ton und Meldung, wenn eine Lobby gefunden wurde")),
                           ("lobby_remind", N_("Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht "
                                               "gedrückt ist")),
                           ("notify_background_only", N_("Nur wenn DBD nicht das aktive Fenster ist")),
                           ("bp_cap_notify", N_("Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap "
                                                "erreicht)")),
                           ("banner_missed_notify", N_("Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde")),
                           ("session_notify", N_("Bilanz der Sitzung zeigen, wenn DBD beendet wurde")),
                           ("official_remind", N_("Erinnern, wenn viele Runden noch nicht von der Stats-Seite "
                                                  "abgeglichen sind"))):
            v = self.notify_vars[key] = ui.BooleanVar(value=bool(self.settings.get(key, True)))
            self._reg(f"st.{key}", ui.Checkbutton(nt, text=_(label), variable=v,
                                                   command=self._notify_flags_changed)).pack(anchor="w")
        self._reg("st.notify_text", ui.Label(nt, text=_("Ohne Dead by Daylight kommen die Meldungen von Windows. Läuft das Spiel, zeigt Fog "
                                                        "Scout ein eigenes Fenster unten rechts – Windows blendet seine "
                                                        "beim Spielen aus."),
                  style="Dim.TLabel", wraplength=400)).pack(anchor="w", padx=(22, 0))
        self._reg("st.notify_test", ui.Button(
            nt, text=_("Meldung testen"), command=lambda: self._notify(
                _("Lobby gefunden"), _("nach {time}", time="04:12") + " – " + _("READY drücken."), force=True))).pack(
            anchor="w", pady=(6, 0))

        st = self._reg("st.start", ui.LabelFrame(f, text=_("Start und Infobereich"), padding=8))
        st.pack(fill="x", pady=(8, 0))
        self.tray_var = ui.BooleanVar(value=self.settings.get("tray", True))
        self._reg("st.tray", ui.Checkbutton(st, text=_("Beim Minimieren in den Infobereich"),
                                             variable=self.tray_var, command=self._tray_flag_changed)).pack(anchor="w")
        self.autostart_var = ui.BooleanVar(value=False)
        self.autostart_cb = self._reg("st.autostart", ui.Checkbutton(
            st, text=_("Mit Windows starten"), variable=self.autostart_var,
            command=self._autostart_changed))
        self.autostart_cb.pack(anchor="w", pady=(2, 0))
        self.autostart_cb.state(["disabled"])
        self.autostart_info = ui.StringVar(value="")
        self._reg("st.autostart_info", ui.Label(st, textvariable=self.autostart_info, style="Dim.TLabel",
                                                 wraplength=400)).pack(anchor="w", padx=(22, 0))
        self._reg("st.setup_again", ui.Button(st, text=_("Einrichtung starten"),
                                               command=lambda: self.qt is not None and self.qt.show_setup(True))
                  ).pack(anchor="w", pady=(6, 0))

        look = self._reg("st.look", ui.LabelFrame(f, text=_("Sprache und Darstellung"), padding=8))
        look.pack(fill="x", pady=(8, 0))
        lr = ui.Frame(look)
        lr.pack(fill="x")
        self._reg("st.lang.label", ui.Label(lr, text="Sprache / Language")).pack(side="left")
        cur = self.settings.get("ui_language", "auto")
        self._ui_langs = [(code, _(label) if code == "auto" else label) for code, label in i18n.LANGUAGES]
        self.ui_lang_var = ui.StringVar(value=dict(self._ui_langs).get(cur, self._ui_langs[0][1]))
        lcb = self._reg("st.lang", ui.Combobox(lr, textvariable=self.ui_lang_var,
                                                values=[lbl for _c, lbl in self._ui_langs], state="readonly", width=30))
        lcb.pack(side="left", padx=8)
        lcb.bind("<<ComboboxSelected>>", lambda e: self._ui_lang_changed())
        self.ui_lang_note = ui.StringVar(value="")
        self._reg("st.lang_note", ui.Label(look, textvariable=self.ui_lang_note, style="Dim.TLabel",
                                            wraplength=400)).pack(anchor="w")
        # 1.57.85 (user picked draft B for the settings): light / dark / OLED black as one choice (two tick boxes
        # before – "OLED-Schwarz" meant nothing in the light look), and the colour only as the squares below (the
        # list of five named themes said the same as five of the squares; a named theme set before stays until a
        # square is picked)
        self.dark_var = ui.BooleanVar(value=self.settings.get("dark_mode", True))
        self.oled_var = ui.BooleanVar(value=bool(self.settings.get("oled_black", False)))
        dr = ui.Frame(look)
        dr.pack(fill="x", pady=(6, 0))
        self._reg("st.dark.label", ui.Label(dr, text=_("Darstellung"))).pack(side="left")
        self._appearances = [(k, _(label)) for k, label in APPEARANCES]
        self.appearance_var = ui.StringVar(value=dict(self._appearances)[self._appearance()])
        acb = self._reg("st.dark", ui.Combobox(dr, textvariable=self.appearance_var, state="readonly", width=18,
                                                values=[lbl for _k, lbl in self._appearances]))
        acb.pack(side="left", padx=8)
        acb.bind("<<ComboboxSelected>>", lambda e: self._appearance_changed())
        self._themes = [(k, _(label)) for k, (label, _c) in qt_theme.THEMES.items()]
        self.theme_var = ui.StringVar(value=dict(self._themes).get(self.settings.get("color_theme", "gold"),
                                                                   self._themes[0][1]))
        self.swatches = self._reg("st.swatches", ui.Swatches(look, command=self._swatch_picked,
                                                             values=[(c, c) for c in qt_theme.SWATCHES]))
        self.swatches.pack(anchor="w", pady=(4, 0))
        self.swatches.dark = bool(self.settings.get("dark_mode", True))
        self._swatch_mark()
        # 1.57.86 (user: "Gold bleibt, Kartentisch dazu"): a look of its own (surfaces and text too) – a tick box;
        # picking a square leaves it
        self.table_var = ui.BooleanVar(value=self.settings.get("color_theme", "gold") == "table")
        self._reg("st.table", ui.Checkbutton(look, text=_("Farbthema „Kartentisch“"), variable=self.table_var,
                                              command=self._table_changed)).pack(anchor="w", pady=(4, 0))
        zr = ui.Frame(look)
        zr.pack(fill="x", pady=(6, 0))
        self._reg("st.zoom.label", ui.Label(zr, text=_("Schriftgrösse"))).pack(side="left")
        self._zooms = [(z, f"{z:.0%}") for z in qt_theme.ZOOMS]
        zoom = float(self.settings.get("ui_zoom", 1.0))
        self.zoom_var = ui.StringVar(value=dict(self._zooms).get(zoom, "100%"))
        zcb = self._reg("st.zoom", ui.Combobox(zr, textvariable=self.zoom_var, values=[lbl for _z, lbl in self._zooms],
                                                state="readonly", width=8))
        zcb.pack(side="left", padx=8)
        zcb.bind("<<ComboboxSelected>>", lambda e: self._zoom_changed())
        mr = ui.Frame(look)
        mr.pack(fill="x", pady=(6, 0))
        self._reg("st.motion.label", ui.Label(mr, text=_("Bewegung im Fenster"))).pack(side="left")
        self._motions = [(k, _(label)) for k, label in MOTIONS]
        self.motion_var = ui.StringVar(value=dict(self._motions).get(self.settings.get("ui_motion"), self._motions[0][1]))
        mcb = self._reg("st.motion", ui.Combobox(mr, textvariable=self.motion_var, values=[lbl for _k, lbl in self._motions],
                                                  state="readonly", width=12))
        mcb.pack(side="left", padx=8)
        mcb.bind("<<ComboboxSelected>>", lambda e: self._motion_changed())
        self.own_files_var = ui.BooleanVar(value=self.settings.get("own_file_window", False))
        self._reg("st.own_files", ui.Checkbutton(look, text=_("Eigenes Dateifenster"), variable=self.own_files_var,
                                                 command=self._own_files_changed)).pack(anchor="w")
        self._own_files_changed(save=False)
        ar = ui.Frame(look)
        ar.pack(fill="x", pady=(6, 0))
        self._reg("st.card_reset", ui.Button(ar, text=_("Anordnung zurücksetzen"),
                                              command=self._card_order_reset)).pack(side="left")
        self._reg("st.card_hint", ui.Label(ar, text=_("Die Kästen der Seiten lassen sich am Griff rechts im Titel "
                                                       "verschieben."), style="Dim.TLabel")).pack(side="left", padx=8)

        upd = self._reg("st.updates", ui.LabelFrame(f, text=_("Updates"), padding=8))
        upd.pack(fill="x", pady=(8, 0))
        self.update_var = ui.BooleanVar(value=self.settings.get("auto_update", True))
        # 1.57.180 (Saru): start.bat keeps its tick box; the installed program has a choice – pop-up, by itself, no look
        flag = self._reg("st.update", ui.Checkbutton(upd, text=_("Beim Start Updates installieren"),
                                                      variable=self.update_var, command=self._update_flag_changed))
        mr = ui.Frame(upd)
        self._reg("st.update_mode.label", ui.Label(mr, text=_("Bei neuem Update"))).pack(side="left")
        self._update_modes = [("ask", _("Pop-up zeigen")), ("auto", _("Automatisch installieren")),
                              ("off", _("Nicht suchen"))]
        self.update_mode_var = ui.StringVar(value=dict(self._update_modes)[self._update_mode()])
        mcb = self._reg("st.update_mode", ui.Combobox(mr, textvariable=self.update_mode_var, state="readonly", width=24,
                                                       values=[lbl for _k, lbl in self._update_modes]))
        mcb.pack(side="left", padx=8)
        mcb.bind("<<ComboboxSelected>>", lambda e: self._update_mode_changed())
        if frozen():
            mr.pack(fill="x")
        else:
            flag.pack(anchor="w")
        self._reg("st.update_note", ui.Label(upd, text=_("Installiert wird nie, solange DBD läuft. „Automatisch“ "
                                                          "startet das nicht signierte Setup von selbst – nur "
                                                          "Windows fragt noch nach Administratorrechten. Die Prüfsumme (SHA-256) stammt aus "
                                                          "demselben Release: Sie erkennt beschädigte Downloads, "
                                                          "kein übernommenes Projekt.") if frozen() else
                                              _("nur über start.bat bzw. die Desktop-Verknüpfung; eigene "
                                                "Änderungen werden nie überschrieben"), style="Dim.TLabel",
                                              wraplength=400)).pack(anchor="w", padx=(22, 0))
        ur = ui.Frame(upd)
        ur.pack(fill="x", pady=(6, 0))
        self.upd_btn = self._reg("st.upd_btn", ui.Button(ur, text=_("Jetzt nach Updates suchen"),
                                                          command=self.check_update))
        self.upd_btn.pack(side="left")
        self.upd_apply_btn = self._reg("st.upd_apply", ui.Button(ur, text=_("Aktualisieren und neu starten"),
                                                                  command=self.apply_update))
        self.upd_status = ui.StringVar(value="")
        self._reg("st.upd_status", ui.Label(upd, textvariable=self.upd_status, wraplength=420,
                                             justify="left")).pack(anchor="w", pady=(4, 0))

        # until 1.8.89 folded away under a button "Mehr"; since 1.8.90 the window shows these cards on the tabs
        # Match-Daten / Aufnahmen / Verbindungen / Allgemein (qt_window.SPECS) – the keys keep their prefix
        more = self.more_frame = ui.Frame(f)
        more.pack(fill="x", pady=(4, 0))
        # 1.8.90: the tabs' frames (qt_window.SPECS["settings"]) – a tab hides with its frame; one literal each, the
        # test of the hand-made pages reads the keys from the source
        self._reg("st.tab.general", ui.Frame(f)).pack()
        self._reg("st.tab.detect", ui.Frame(f)).pack()
        self._reg("st.tab.notify", ui.Frame(f)).pack()
        self._reg("st.tab.hotkeys", ui.Frame(f)).pack()
        self._reg("st.tab.data", ui.Frame(f)).pack()
        self._reg("st.tab.rec", ui.Frame(f)).pack()
        self._reg("st.tab.links", ui.Frame(f)).pack()
        self._minimal_rows(f)
        # 1.57.89 (draft B): one line per connection on top of "Verbindungen" – its name and how it is now
        ls = self._reg("st.links", ui.LabelFrame(f, text=_("Stand der Verbindungen"), padding=8))
        ls.pack()
        self.link_vars, self.link_labels = {}, {}
        for key, _name in overview.LINKS:
            self.link_vars[key] = ui.StringVar(value="")
        # one line each, registered by its literal key (tests read the keys from the source)
        self.link_labels["obs"] = self._reg("st.link.obs", ui.Label(ls, textvariable=self.link_vars["obs"]))
        self.link_labels["spotify"] = self._reg("st.link.spotify", ui.Label(ls, textvariable=self.link_vars["spotify"]))
        self.link_labels["youtube"] = self._reg("st.link.youtube", ui.Label(ls, textvariable=self.link_vars["youtube"]))
        self.link_labels["claude"] = self._reg("st.link.claude", ui.Label(ls, textvariable=self.link_vars["claude"]))
        for lbl in self.link_labels.values():
            ui.level(lbl).pack(anchor="w")
        # 1.57.90: each line ends in "Einrichten"; 1.57.172: it opens the window that walks through that connection
        # (its box further down is one click from there: "Alle Einstellungen zeigen")
        go = lambda key: lambda: self._guide_open(key)                    # noqa: E731
        self._reg("st.link.obs.go", ui.Button(ls, text=_("Einrichten"), command=go("obs"))).pack()
        self._reg("st.link.spotify.go", ui.Button(ls, text=_("Einrichten"), command=go("spotify"))).pack()
        self._reg("st.link.youtube.go", ui.Button(ls, text=_("Einrichten"), command=go("youtube"))).pack()
        self._reg("st.link.claude.go", ui.Button(ls, text=_("Einrichten"), command=go("claude"))).pack()
        self._reg("st.tab.about", ui.Frame(f)).pack()               # 1.57.85: version, credits, "Installation prüfen"
        self._reg("st.about", ui.LabelFrame(f, text=_("Über Fog Scout"), padding=8)).pack()
        ct = self._reg("st.contact", ui.LabelFrame(f, text=_("Kontakt"), padding=8))      # FSC-0096
        ct.pack()
        self.contact_var = ui.StringVar(value=_("Fragen, Fehler und Ideen: auf Discord an {name} oder auf GitHub.",
                                                name=DISCORD_NAME))
        self._reg("st.contact.text", ui.Label(ct, textvariable=self.contact_var, wraplength=420)).pack(anchor="w")
        self._reg("st.contact.copy", ui.Button(ct, text=_("Namen kopieren"), command=self._contact_copy)).pack()
        self._reg("st.contact.discord", ui.Button(ct, text=_("Discord-Profil öffnen"),
                                                  command=lambda: launch.open_url(DISCORD_PROFILE))).pack()
        self._reg("st.contact.github", ui.Button(ct, text=_("Fehler melden"),
                                                 command=lambda: launch.open_url(BUG_FORM))).pack()
        self._reg("st.contact.idea", ui.Button(ct, text=_("Idee oder Feedback"),
                                               command=lambda: launch.open_url(IDEA_FORM))).pack()
        self.contact_said = ui.StringVar(value="")
        self._reg("st.contact.said", ui.Label(ct, textvariable=self.contact_said, style="Dim.TLabel")).pack(anchor="w")
        own = self._reg("st.more.own", ui.LabelFrame(more, text=_("Eigene Map-Zuordnungen"), padding=8))
        own.pack(fill="x")
        self.alias_var = ui.StringVar(value="")
        self._reg("st.more.aliases", ui.Label(own, textvariable=self.alias_var, style="Dim.TLabel",
                                               wraplength=300)).pack(side="left", fill="x")
        self.alias_clear_btn = self._reg("st.more.aliases_clear", ui.danger(ui.Button(own, text=_("Alle löschen"),
                                                                                      command=self._clear_aliases)))
        self.alias_clear_btn.pack(side="right")
        self._show_aliases()

        om = self._reg("st.more.official", ui.LabelFrame(more, text=_("Offizielle Match-Daten"), padding=8))
        om.pack(fill="x", pady=(8, 0))
        self.off_open_var = ui.BooleanVar(value=self.settings.get("official_open_after_dbd", False))
        self._reg("st.more.off_open", ui.Checkbutton(om, text=_("Stats-Seite öffnen, wenn DBD beendet wird"),
                                                      variable=self.off_open_var,
                                                      command=self._official_setting)).pack(anchor="w")
        self.off_notify_var = ui.BooleanVar(value=self.settings.get("official_notify", True))
        self._reg("st.more.off_notify", ui.Checkbutton(
            om, text=_("Meldung, wenn Match-Daten eingelesen und gelöscht wurden"), variable=self.off_notify_var,
            command=self._official_setting)).pack(anchor="w")
        self._reg("st.more.off_guide", ui.Button(om, text=_("Anleitung öffnen"),                       # FSC-0095
                                                 command=self._match_guide_open)).pack(anchor="w", pady=(6, 0))
        self._reg("st.more.install", ui.Button(om, text=_("Skript installieren"),                      # FSC-0094
                                                command=self._official_install_script)).pack(anchor="w", pady=(6, 0))
        self._reg("st.more.script", ui.Button(om, text=_("Skript kopieren"),
                                               command=self._official_copy_script)).pack(anchor="w", pady=(6, 0))
        self._reg("st.more.structure", ui.Button(om, text=_("Aufbau der Match-Daten speichern"),       # 1.8.46
                                                  command=self._official_structure)).pack(anchor="w", pady=(6, 0))
        self._reg("st.more.resave", ui.Button(om, text=_("Alle Matches neu speichern"),                # 1.8.52
                                               command=self._official_resave)).pack(anchor="w", pady=(6, 0))
        self._reg("st.more.off_text", ui.Label(om, text=_("1. Tampermonkey im Browser installieren (Chrome/Edge: "
                                                          "in den Details der Erweiterung „Allow User Scripts“ "
                                                          "einschalten).\n"
                                                          "2. „Skript installieren“ klicken und in Tampermonkey "
                                                          "bestätigen. Oder „Skript kopieren“ und dort als neues "
                                                          "Skript einfügen und speichern.\n"
                                                          "3. Auf stats.deadbydaylight.com anmelden.\n"
                                                          "Beim Öffnen der Seite kommen neue Matches von selbst "
                                                          "dazu (die letzten 30)."),
                  style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(4, 0))
        # 1.8.78: how well the program's own rounds fit the page (was a card of the page Erkennung)
        self._reg("st.more.off_check.label", ui.Label(om, text=_("Abgleich mit der Stats-Seite"))).pack(
            anchor="w", pady=(10, 0))
        self.off_sum_var = ui.StringVar(value="")           # 1.57.187: the result and what to do; the numbers folded
        self._reg("st.more.off_sum", ui.Label(om, textvariable=self.off_sum_var, style="Dim.TLabel",
                                              wraplength=400)).pack(anchor="w")
        self.off_check_var = ui.StringVar(value="")         # filled when the page is opened (_official_check_render)
        self._reg("st.more.off_check", ui.Label(om, textvariable=self.off_check_var, style="Dim.TLabel",
                                                 wraplength=420, justify="left")).pack(anchor="w")

        fm = self._reg("st.more.farming", ui.LabelFrame(more, text=_("Farming-Runden"), padding=8))   # 1.2.20
        fm.pack(fill="x", pady=(8, 0))
        self.farm_cross_var = ui.BooleanVar(value=self.settings.get("farming_crossplay", True))
        self._reg("st.more.farm_cross", ui.Checkbutton(fm, text=_("Runden ohne Crossplay als Farming zählen"),
                                                        variable=self.farm_cross_var,
                                                        command=self._farming_setting)).pack(anchor="w")
        fr = ui.Frame(fm)
        fr.pack(fill="x", pady=(4, 0))
        self._reg("st.more.farm_region.label", ui.Label(fr, text=_("Alle Runden auf"), width=14)).pack(side="left")
        self._farm_regions = [("", _("(keine)"))] + [(c, _(n)) for c, n, _cont in regions.REGIONS]
        names = dict(self._farm_regions)
        self.farm_region_var = ui.StringVar(value=names.get(self.settings.get("farming_region", ""), names[""]))
        cb = self._reg("st.more.farm_region", ui.Combobox(fr, textvariable=self.farm_region_var, state="readonly",
                                                           width=22, values=[lbl for _c, lbl in self._farm_regions]))
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self._farming_setting())
        self._reg("st.more.farm_text", ui.Label(fm, text=_(
            "Farming-Runden zählen in der Statistik mit, „Farming ausblenden“ hält sie heraus. Fog Scout erkennt "
            "sie an ausgeschaltetem Crossplay oder an der gewählten Region. Einzelne Runden änderst du unter "
            "„Letzte Runden“."),
            style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(4, 0))
        self.farm_opp_var = ui.StringVar(value=self._farming_opponents_text())      # 1.8.73: partners by character
        self._reg("st.more.farm_opp", ui.Label(fm, textvariable=self.farm_opp_var, style="Dim.TLabel",
                                                wraplength=420)).pack(anchor="w", pady=(4, 0))

        # 1.4: round recordings with OBS (obs-websocket on this PC) on the user's external drive
        rc = self._reg("st.more.rec", ui.LabelFrame(more, text=_("Aufnahmen"), padding=8))
        rc.pack(fill="x", pady=(8, 0))
        # FSC-0099: who records. The page shows what lies in "with_obs" or in "with_own" (qt_window.SPECS, "only")
        rq = ui.Frame(rc)
        rq.pack(fill="x")
        self._reg("st.more.rec_source.label", ui.Label(rq, text=_("Aufnehmen mit:"))).pack(side="left")
        self._rec_sources = {"obs": "OBS", "own": _("Fog Scout (ohne OBS)") + " · " + _("neu")}
        self.rec_source_var = ui.StringVar(value=self._rec_sources["own" if obsrec.own_wanted(self.settings) else "obs"])
        cb = self._reg("st.more.rec_source", ui.Combobox(rq, textvariable=self.rec_source_var, state="readonly", width=26,
                                                          values=list(self._rec_sources.values())))
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self._rec_source_picked())
        self.rec_source_hint_var = ui.StringVar(value="")
        self._reg("st.more.rec_source_hint", ui.Label(rc, textvariable=self.rec_source_hint_var, style="Dim.TLabel",
                                                       wraplength=420)).pack(anchor="w")
        self._reg("st.rec.with_obs", ui.Frame(rc))
        self._reg("st.rec.with_own", ui.Frame(rc))
        self.rec_on_var = ui.BooleanVar(value=bool(self.settings.get("rec_on", False)))
        self._reg("st.more.rec_on", ui.Checkbutton(rc, text=_("Jede Runde aufnehmen"),
                                                    variable=self.rec_on_var, command=self._rec_setting)).pack(anchor="w")
        self._qt_reg["st.more.rec_on"]._dbdms_tip = lambda: (
            _("Fog Scout startet die Aufnahme am Ladebildschirm oder beim Map-Banner und stoppt sie beim erkannten Rundenende. OBS braucht es "
              "dafür nicht.") if obsrec.own_wanted(self.settings) else tooltip.tip_for_label("Jede Runde aufnehmen"))
        self._reg("st.more.rec_link_hint", ui.Label(rc, text=_(
            "Port und Passwort von OBS stehen unter Verbindungen → OBS."),
            style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(4, 0))
        # 1.28 (user: "warum ist OBS auf einer separaten Seite und nicht in Verbindungen"): the connection to OBS
        # (port, password, test) is a card of its own on the tab "Verbindungen"; recording stays on "Aufnahmen"
        # 1.29.1 (user: "unübersichtlich, was gehört zu was"): the OBS settings in six cards – titles only here, the
        # Qt page places the controls by SPECS keys
        for frame in (self._reg("st.rec.when", ui.LabelFrame(more, text=_("Wann aufgenommen wird"), padding=8)),
                      self._reg("st.rec.picture", ui.LabelFrame(more, text=_("Bild"), padding=8)),
                      self._reg("st.rec.sound", ui.LabelFrame(more, text=_("Ton"), padding=8)),
                      self._reg("st.rec.clips", ui.LabelFrame(more, text=_("Clips und Editor"), padding=8)),
                      self._reg("st.rec.cleanup", ui.LabelFrame(more, text=_("Aufräumen"), padding=8))):
            frame.pack(fill="x", pady=(8, 0))
        oc = self._reg("st.more.obs", ui.LabelFrame(more, text=_("OBS-Verbindung"), padding=8))
        oc.pack(fill="x", pady=(8, 0))
        rr = ui.Frame(oc)
        rr.pack(fill="x", pady=(4, 0))
        self._reg("st.more.rec_port.label", ui.Label(rr, text=_("Port"))).pack(side="left")
        self.rec_port_var = ui.StringVar(value=str(self.settings.get("rec_port", obsrec.DEFAULT_PORT)))
        self.rec_port_var.trace_add("write", lambda *a: self._rec_setting())
        self._reg("st.more.rec_port", ui.Entry(rr, textvariable=self.rec_port_var, width=7)).pack(side="left", padx=6)
        self._reg("st.more.rec_pw.label", ui.Label(rr, text=_("Passwort"))).pack(side="left")
        self.rec_pw_var = ui.StringVar(value=self._rec_password_load())
        self.rec_pw_var.trace_add("write", lambda *a: self._rec_setting())
        pw = self._reg("st.more.rec_pw", ui.Entry(rr, textvariable=self.rec_pw_var, width=18))
        pw._dbdms_secret = True
        pw.pack(side="left", padx=6)
        self._reg("st.more.rec_test", ui.Button(rr, text=_("Verbindung testen"), command=self._rec_test)).pack(side="left")
        # FSC-0100: one button – while it waits for OBS it says "Abbrechen"; its twin in the connection's window too
        self.obs_setup_btn_var = ui.StringVar(value=_("OBS einrichten"))
        self.obs_setup_var = ui.StringVar(value="")                    # what obs_setup_start says
        b = self._reg("st.more.obs_setup", ui.Button(rr, textvariable=self.obs_setup_btn_var, command=self.obs_setup_click))
        b._dbdms_tip = lambda: tooltip.tip_for_label(_("OBS einrichten")) if self._obs_setup is None else _(
            "Hört auf zu warten. Deine bisherigen Werte bleiben.")
        b.pack(side="left")
        self._reg("st.more.obs_page", ui.Button(rr, text=_("obsproject.com öffnen"), command=self.obs_setup_page)).pack(side="left")
        self.obs_setup_label = ui.level(self._reg("st.more.obs_setup_state", ui.Label(
            oc, textvariable=self.obs_setup_var, wraplength=420, style="Dim.TLabel")))
        self.obs_setup_label.pack(anchor="w")
        ro = ui.Frame(oc)                                              # … and for whom OBS is set up: only the click above counts
        ro.pack(fill="x", pady=(4, 0))
        self._reg("st.more.obs_own.label", ui.Label(ro, text=_("Einrichtung in OBS:"))).pack(side="left")
        self._obs_owns = {"keep": _("Meine Einrichtung behalten"), "own": _("Eigenes Profil anlegen")}
        self.obs_own_var = ui.StringVar(value=self._obs_owns["keep"])
        cb = self._reg("st.more.obs_own", ui.Combobox(ro, textvariable=self.obs_own_var, state="readonly", width=28,
                                                       values=list(self._obs_owns.values())))
        cb._dbdms_tip = lambda: tooltip.tip_for_label(_("Einrichtung in OBS:"))
        cb.pack(side="left", padx=6)
        self.obs_back_btn = self._reg("st.more.obs_back", ui.Button(   # there only while ours is used
            ro, text=_("Zurück zu meiner OBS-Einrichtung"), command=self.obs_own_back))
        self.obs_own_state_var = ui.StringVar(value="")
        self.obs_own_label = ui.level(self._reg("st.more.obs_own_state", ui.Label(
            oc, textvariable=self.obs_own_state_var, wraplength=420, style="Dim.TLabel")))
        self.obs_own_label.pack(anchor="w")
        self.obs_trial_var, self.obs_trial_note_var = ui.StringVar(value=""), ui.StringVar(value="")      # in the window "Einrichten" only
        rd = ui.Frame(rc)
        rd.pack(fill="x", pady=(4, 0))
        self._reg("st.more.rec_dir", ui.Button(rd, text=_("Aufnahmeordner wählen …"), command=self._rec_pick_folder)).pack(side="left")
        self.rec_folder_var = ui.StringVar(value="")
        self._reg("st.more.rec_folder", ui.Label(rd, textvariable=self.rec_folder_var, style="Dim.TLabel")).pack(side="left", padx=8)
        rl = ui.Frame(rc)
        rl.pack(fill="x", pady=(4, 0))
        self._reg("st.more.rec_limit.label", ui.Label(rl, text=_("Platz für Aufnahmen"))).pack(side="left")
        self._rec_limits = [(0, _("Ganze Platte (Älteste weg, wenn sie voll wird)"))] + \
            [(gb, f"{gb} GB") for gb in obsrec.LIMITS_GB if gb]
        names = dict(self._rec_limits)
        self.rec_limit_var = ui.StringVar(value=names.get(int(self.settings.get("rec_limit_gb", 0) or 0), names[0]))
        cb = self._reg("st.more.rec_limit", ui.Combobox(rl, textvariable=self.rec_limit_var, state="readonly",
                                                         width=36, values=[lbl for _g, lbl in self._rec_limits]))
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self._rec_setting())
        self.rec_pre_var = ui.BooleanVar(value=bool(self.settings.get("rec_pre", True)))
        self._reg("st.more.rec_pre", ui.Checkbutton(rc, text=_("Vorlauf aus dem OBS-Wiederholungspuffer sichern"),
                                                     variable=self.rec_pre_var, command=self._rec_setting)).pack(anchor="w", pady=(4, 0))
        self._qt_reg["st.more.rec_pre"]._dbdms_tip = lambda: (
            _("Der Anfang einer Runde kommt mit in die Aufnahme, auch wenn sie erst beim Map-Banner beginnt. Dafür schreibt Fog Scout laufend in "
              "den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird.")
            if obsrec.own_wanted(self.settings) else tooltip.tip_for_label("Vorlauf aus dem OBS-Wiederholungspuffer sichern"))
        self.rec_buffer_var = ui.BooleanVar(value=bool(self.settings.get("rec_buffer_auto", True)))   # 1.4.1
        self._reg("st.more.rec_buffer", ui.Checkbutton(rc, text=_("Wiederholungspuffer mit DBD starten und stoppen"),
                                                        variable=self.rec_buffer_var, command=self._rec_setting)).pack(anchor="w")
        self.rec_obs_start_var = ui.BooleanVar(value=bool(self.settings.get("rec_obs_start", False)))   # 1.8.47
        self._reg("st.more.rec_obs_start", ui.Checkbutton(rc, text=_("OBS mit DBD starten, falls es noch nicht läuft"),
                                                           variable=self.rec_obs_start_var,
                                                           command=self._rec_setting)).pack(anchor="w")
        # 1.57.119: OBS's scene follows the game – between two scenes the user names (docs/regeln/obs.md)
        self.rec_scenes_var = ui.BooleanVar(value=bool(self.settings.get("rec_scenes", False)))
        self._reg("st.more.rec_scenes", ui.Checkbutton(rc, text=_("OBS-Szene mit dem Spiel wechseln"),
                                                        variable=self.rec_scenes_var,
                                                        command=self._rec_setting)).pack(anchor="w")
        sr = ui.Frame(rc)
        sr.pack(fill="x")
        self._reg("st.more.rec_scene_lobby.label", ui.Label(sr, text=_("Szene Lobby/Menü"))).pack(side="left")
        self.rec_scene_lobby_var = ui.StringVar(value=str(self.settings.get("rec_scene_lobby", "")))
        self.rec_scene_lobby_var.trace_add("write", lambda *a: self._rec_setting())
        self._reg("st.more.rec_scene_lobby", ui.Entry(sr, textvariable=self.rec_scene_lobby_var, width=18)).pack(
            side="left", padx=6)
        self._reg("st.more.rec_scene_match.label", ui.Label(sr, text=_("Szene im Match"))).pack(side="left")
        self.rec_scene_match_var = ui.StringVar(value=str(self.settings.get("rec_scene_match", "")))
        self.rec_scene_match_var.trace_add("write", lambda *a: self._rec_setting())
        self._reg("st.more.rec_scene_match", ui.Entry(sr, textvariable=self.rec_scene_match_var, width=18)).pack(
            side="left", padx=6)
        self._reg("st.more.rec_scenes_hint", ui.Label(rc, text=_(
            "Die Namen genau wie in OBS. Gewechselt wird nur zwischen diesen beiden Szenen – zeigt OBS gerade eine "
            "andere (z. B. eine Pause-Szene), bleibt sie stehen. Geht auch ohne eingeschaltete Aufnahmen."),
            style="Dim.TLabel", wraplength=420)).pack(anchor="w")
        self.rec_window_var = ui.BooleanVar(value=bool(self.settings.get("rec_window", False)))   # 1.8.41
        self._reg("st.more.rec_window", ui.Checkbutton(rc, text=_("Nur das DBD-Fenster aufnehmen"),
                                                        variable=self.rec_window_var, command=self._rec_setting)).pack(anchor="w")
        self.rec_overlay_var = ui.BooleanVar(value=bool(self.settings.get("rec_overlay", False)))   # 1.8.89
        self._reg("st.more.rec_overlay", ui.Checkbutton(rc, text=_("Overlay mit in die Aufnahme"),
                                                         variable=self.rec_overlay_var, command=self._rec_setting)).pack(anchor="w")
        # 1.57.178 (user: "Overlay-Auswahl fürs Video"): which of the elements shown in the game the video gets too
        self._reg("st.more.rec_ov_hint", ui.Label(rc, text=_("Im Video zeigen:"), style="Dim.TLabel")).pack(anchor="w")
        ro = ui.Frame(rc)
        ro.pack(fill="x")
        left_out = set(self.settings.get("rec_overlay_off") or ())
        self.rec_ov_vars = {name: ui.BooleanVar(value=name not in left_out) for name, _a, _r in self.OVERLAY_FEED}

        def part_box(name, text):
            b = ui.Checkbutton(ro, text=text, variable=self.rec_ov_vars[name], command=self._rec_overlay_parts_changed)
            b._dbdms_tip = lambda: _("Aus: Das Element ist nur im Spiel zu sehen, nicht in der Aufnahme. Gilt sofort, "
                                     "auch während einer Aufnahme. Infos, die in der Karte stehen, gehören zur Karte.")
            return b
        self._reg("st.more.rec_ov_map", part_box("map", _("Karte"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_text", part_box("text", _("Infos"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_hud", part_box("hud", _("Systemwerte"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_today", part_box("today", _("Heute"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_music", part_box("music", _("Musik"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_loadouts", part_box("loadouts", _("Loadouts"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_charts", part_box("charts", _("Diagramme"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_timers", part_box("timers", _("Timer"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_ov_duel", part_box("duel", _("1v1"))).pack(side="left", padx=(0, 10))
        self.rec_merge_var = ui.BooleanVar(value=bool(self.settings.get("rec_merge", True)))       # 1.4.2
        self._reg("st.more.rec_merge", ui.Checkbutton(rc, text=_("Vorlauf und Runde zu einer Datei zusammenfügen"),
                                                       variable=self.rec_merge_var, command=self._rec_setting)).pack(anchor="w")
        self.rec_early_var = ui.BooleanVar(value=bool(self.settings.get("rec_early", True)))      # 1.6
        self._reg("st.more.rec_early", ui.Checkbutton(rc, text=_("Aufnahme schon am Ladebildschirm starten"),
                                                       variable=self.rec_early_var, command=self._rec_setting)).pack(anchor="w")
        self.rec_instant_var = ui.BooleanVar(value=bool(self.settings.get("rec_instant", True)))  # 1.6
        ri = ui.Frame(rc)
        ri.pack(fill="x")
        self._reg("st.more.rec_instant", ui.Checkbutton(ri, text=_("F8 speichert die letzten Sekunden als Sofort-Clip"),
                                                         variable=self.rec_instant_var, command=self._rec_setting)).pack(side="left")
        self._rec_clips = [(s, _("{n} s", n=s)) for s in obsrec.CLIP_SECONDS]
        clips = dict(self._rec_clips)
        self.rec_clip_var = ui.StringVar(value=clips.get(int(self.settings.get("rec_clip_s", obsrec.DEFAULT_CLIP_S) or 0),
                                                         clips[obsrec.DEFAULT_CLIP_S]))
        cc = self._reg("st.more.rec_clip", ui.Combobox(ri, textvariable=self.rec_clip_var, state="readonly", width=8,
                                                        values=[lbl for _s, lbl in self._rec_clips]))
        cc.pack(side="left", padx=6)
        cc.bind("<<ComboboxSelected>>", lambda e: self._rec_setting())
        self.rec_clip_notify_var = ui.BooleanVar(value=bool(self.settings.get("rec_clip_notify", True)))   # 1.8.13
        self._reg("st.more.rec_clip_notify", ui.Checkbutton(ri, text=_("mit kurzer Meldung"),
                                                             variable=self.rec_clip_notify_var,
                                                             command=self._rec_setting)).pack(side="left", padx=(6, 0))
        self.rec_audio_var = ui.BooleanVar(value=bool(self.settings.get("rec_audio", True)))      # 1.6
        self._reg("st.more.rec_audio", ui.Checkbutton(rc, text=_("Ton in OBS einstellen, sobald DBD startet:"),
                                                       variable=self.rec_audio_var, command=self._rec_setting)).pack(anchor="w", pady=(4, 0))
        ra = ui.Frame(rc)
        ra.pack(fill="x")
        self.rec_audio_vars = {key: ui.BooleanVar(value=bool(self.settings.get("rec_audio_" + key,
                                                                               key == "dbd")))
                               for key in ("dbd", "discord", "desktop", "mic")}

        def sound_box(key, text):
            return ui.Checkbutton(ra, text=text, variable=self.rec_audio_vars[key],
                                  command=lambda: self._rec_audio_changed(key))
        self._reg("st.more.rec_audio_dbd", sound_box("dbd", _("DBD"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_audio_discord", sound_box("discord", _("Discord"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_audio_desktop", sound_box("desktop", _("Übriger Desktop-Ton"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_audio_mic", sound_box("mic", _("Mikrofon"))).pack(side="left")
        self.rec_tracks_var = ui.BooleanVar(value=bool(self.settings.get("rec_tracks", True)))      # 1.8.5
        self._reg("st.more.rec_tracks", ui.Checkbutton(rc, text=_("Jede Tonquelle auf eine eigene OBS-Tonspur"),
                                                        variable=self.rec_tracks_var, command=self._rec_audio_changed)).pack(anchor="w", pady=(4, 0))
        self._reg("st.more.rec_tracks_hint", ui.Label(rc, text=_(
            "Dafür in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken. "
            "Das Programm prüft das beim DBD-Start und meldet es auf der Seite „Aufnahmen“; es ändert nichts am OBS-Profil."),
            wraplength=420, style="Dim.TLabel")).pack(anchor="w")
        # FSC-0099: Fog Scout's own recording has switches of its own – those for OBS say nothing of it, and it takes nothing from them
        self.rec_own_vars = {key: ui.BooleanVar(value=self.settings.get("rec_own_" + key, key == "pc") is True) for key in obsrec.NAMED_SOURCES}

        def own_box(key, text, tip):
            b = ui.Checkbutton(rc, text=text, variable=self.rec_own_vars[key], command=lambda: self._rec_own_changed(key))
            b._dbdms_tip = tip
            return b
        self._reg("st.more.rec_own_dbd", own_box("dbd", _("DBD"), lambda: _(
            "Nur der Ton von Dead by Daylight, ohne Musik, Browser und andere Programme. Ersetzt „PC-Ton“."))).pack(anchor="w")
        self._reg("st.more.rec_own_other", own_box("other", _("Hintergrund"), lambda: _(      # FSC-0142: there only beside "DBD"
            "Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere "
            "Sprachprogramme."))).pack(anchor="w")
        self._reg("st.more.rec_own_pc", own_box("pc", _("PC-Ton"), lambda: _(
            "Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme."))).pack(anchor="w")
        self._reg("st.more.rec_own_discord", own_box("discord", _("Discord"), lambda: _(
            "Der Ton der Discord-App, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein."))).pack(anchor="w")
        self._reg("st.more.rec_own_mic", own_box("mic", _("Mikrofon"), lambda: _(
            "Dein Mikrofon, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein."))).pack(anchor="w")
        self._mics, self._rec_mics = [], self._mic_choices([])               # test round 1.65: which microphone
        self.rec_mic_var = ui.StringVar(value=self._mic_words())
        mic = self._reg("st.more.rec_own_device", ui.Combobox(rc, textvariable=self.rec_mic_var, state="readonly", width=30,
                                                               values=[lbl for _i, lbl in self._rec_mics]))
        mic.pack(anchor="w")
        mic.bind("<<ComboboxSelected>>", lambda e: self._rec_mic_picked())
        self._reg("st.more.rec_own_hint", ui.Label(rc, text=_("Ausschalten wirkt sofort, einschalten ab der nächsten Aufnahme. "
                                                               "Der PC-Ton kommt von allen Ausgabegeräten."),
                                                    style="Dim.TLabel", wraplength=420)).pack(anchor="w")
        self._reg("st.more.rec_own_picture", ui.Label(rc, text=_("Nur das DBD-Fenster, ohne Overlay."), style="Dim.TLabel",
                                                       wraplength=420)).pack(anchor="w")
        rs = ui.Frame(rc)                                                                           # 1.8.6
        rs.pack(fill="x")
        self._reg("st.more.rec_clip_src.label", ui.Label(rs, text=_("Sofort-Clip (F8) mit Ton von:"))).pack(side="left", padx=(0, 10))
        chosen = set(self.settings.get("rec_clip_sources") or ())
        self.rec_clip_src_vars = {key: ui.BooleanVar(value=key in chosen) for key in obsrec.SOURCES}
        def clip_box(key, text):
            return ui.Checkbutton(rs, text=text, variable=self.rec_clip_src_vars[key],
                                  command=lambda: self._rec_clip_source_changed(key))
        self.rec_own_clip_var = ui.BooleanVar(value=self.settings.get("rec_own_clip_pc") is True)
        b = self._reg("st.more.rec_own_clip_pc", ui.Checkbutton(rs, text=_("PC-Ton"), variable=self.rec_own_clip_var,
                                                                 command=self._rec_own_clip_changed))
        b._dbdms_tip = lambda: _("Der PC-Ton im Sofort-Clip und beim Hochladen einer Runde. Darin können auch Musik und Stimmen aus anderen "
                                 "Programmen sein.")
        self._reg("st.more.rec_clip_dbd", clip_box("dbd", _("Spiel"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_clip_discord", clip_box("discord", _("Discord"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_clip_mic", clip_box("mic", _("Mikrofon"))).pack(side="left", padx=(0, 10))
        self._reg("st.more.rec_clip_other", clip_box("other", _("Hintergrund"))).pack(side="left")      # 1.8.19
        self.editor_autosave_var = ui.BooleanVar(value=bool(self.settings.get("editor_autosave", True)))   # 1.18.1
        self._reg("st.more.rec_autosave", ui.Checkbutton(rc, text=_("Editor-Projekte automatisch speichern"),
                                                          variable=self.editor_autosave_var,
                                                          command=self._editor_autosave_changed)).pack(anchor="w")
        rw = ui.Frame(rc)                                # FSC-0133
        rw.pack(fill="x", pady=(2, 0))
        self._reg("st.more.rec_clips_pick", ui.Button(rw, text=_("Ordner für Clips wählen …"), command=self._rec_pick_clips)).pack(side="left")
        self._qt_reg["st.more.rec_clips_pick"]._dbdms_tip = lambda: _(
            "Neue Clips, Montagen und Standbilder kommen in diesen Ordner, in den Unterordner „Clips“, auch auf einer anderen Festplatte. "
            "Sofort-Clips (F8) folgen nach der Runde. Clips von vorher bleiben, wo sie sind, und in der Liste. Fehlt das Laufwerk, kommen "
            "neue Clips in den Aufnahmeordner.")
        self.rec_clips_back_btn = self._reg("st.more.rec_clips_back", ui.Button(      # there only while one is chosen
            rw, text=_("Zurück zum Aufnahmeordner"), command=lambda: self._rec_clips_set(None)))
        self.rec_clips_back_btn._dbdms_tip = lambda: _("Clips kommen wieder in den Unterordner „Clips“ des Aufnahmeordners. Was im eigenen "
                                                       "Ordner liegt, bleibt dort und in der Liste.")
        self.rec_clips_folder_var = ui.StringVar(value="")
        self._reg("st.more.rec_clips_folder", ui.Label(rw, textvariable=self.rec_clips_folder_var, style="Dim.TLabel")).pack(side="left", padx=8)
        self.rec_farming_var = ui.BooleanVar(value=bool(self.settings.get("rec_farming_dir", True)))   # 1.5.3
        self._reg("st.more.rec_farming", ui.Checkbutton(rc, text=_("Farming-Runden im Unterordner „Farming“ ablegen"),
                                                         variable=self.rec_farming_var, command=self._rec_setting)).pack(anchor="w")

        def farming_tip():                               # FSC-0132: with a folder of their own the subfolder is not said
            return _("Farming-Runden kommen in diesen Ordner, auch auf einer anderen Festplatte. Nach der Runde kopiert Fog Scout sie dorthin, "
                     "prüft die Kopie und löscht erst dann das Original. Farming-Runden von vorher bleiben, wo sie sind. Gemerkt wird das "
                     "Laufwerk, nicht der Buchstabe.")
        self._qt_reg["st.more.rec_farming"]._dbdms_tip = lambda: (
            farming_tip() if self.settings.get(recroots.FOLDER) else tooltip.tip_for_label("Farming-Runden im Unterordner „Farming“ ablegen"))
        rw = ui.Frame(rc)
        rw.pack(fill="x", pady=(2, 0))
        self._reg("st.more.rec_farming_pick", ui.Button(rw, text=_("Ordner für Farming-Runden wählen …"),
                                                         command=self._rec_pick_farming)).pack(side="left")
        self._qt_reg["st.more.rec_farming_pick"]._dbdms_tip = farming_tip
        self.rec_farming_back_btn = self._reg("st.more.rec_farming_back", ui.Button(      # there only while one is chosen
            rw, text=_("Zurück zum Unterordner"), command=lambda: self._rec_farming_set(None)))
        self.rec_farming_back_btn._dbdms_tip = lambda: _("Farming-Runden kommen wieder in den Unterordner „Farming“ des Aufnahmeordners. Was im "
                                                         "eigenen Ordner liegt, bleibt dort und in der Liste.")
        self.rec_farming_folder_var = ui.StringVar(value="")
        self._reg("st.more.rec_farming_folder", ui.Label(rw, textvariable=self.rec_farming_folder_var, style="Dim.TLabel")).pack(side="left", padx=8)
        rf = ui.Frame(rc)                                                                           # 1.8.23
        rf.pack(fill="x", pady=(2, 0))
        self._reg("st.more.rec_farming_days.label", ui.Label(rf, text=_("Farming-Aufnahmen löschen nach"))).pack(side="left")
        self._rec_farming_days = [(0, _("nie")), *[(d, _("{n} Tagen", n=d)) for d in obsrec.FARMING_DAYS if d]]
        days = int(self.settings.get("rec_farming_days", obsrec.DEFAULT_FARMING_DAYS) or 0)
        self.rec_farming_days_var = ui.StringVar(value=dict(self._rec_farming_days).get(days, _("nie")))
        cb = self._reg("st.more.rec_farming_days", ui.Combobox(rf, textvariable=self.rec_farming_days_var, state="readonly",
                                                                width=12, values=[lbl for _d, lbl in self._rec_farming_days]))
        cb.pack(side="left", padx=6)
        cb.bind("<<ComboboxSelected>>", lambda e: self._rec_setting())
        self.rec_ffmpeg_var = ui.StringVar(value="")
        self._reg("st.more.rec_ffmpeg", ui.Label(rc, textvariable=self.rec_ffmpeg_var, wraplength=420,
                                                  style="Dim.TLabel")).pack(anchor="w")
        rt = ui.Frame(rc)
        rt.pack(fill="x", pady=(4, 0))
        self._reg("st.more.rec_tail.label", ui.Label(rt, text=_("Nachlauf nach dem Rundenende"))).pack(side="left")
        self._rec_tails = [(s, _("{n} s", n=s) if s else _("keiner")) for s in obsrec.TAILS_S]
        tails = dict(self._rec_tails)
        self.rec_tail_var = ui.StringVar(value=tails.get(int(self.settings.get("rec_tail_s", obsrec.DEFAULT_TAIL_S) or 0),
                                                         tails[obsrec.DEFAULT_TAIL_S]))
        ct = self._reg("st.more.rec_tail", ui.Combobox(rt, textvariable=self.rec_tail_var, state="readonly", width=10,
                                                        values=[lbl for _s, lbl in self._rec_tails]))
        ct.pack(side="left", padx=6)
        ct.bind("<<ComboboxSelected>>", lambda e: self._rec_setting())
        self.rec_status_var = ui.StringVar(value="")
        self.rec_status_label = ui.level(self._reg("st.more.rec_status", ui.Label(   # 1.24.3: ok/warn/err colour
            rc, textvariable=self.rec_status_var, wraplength=420, style="Dim.TLabel")))
        self.rec_status_label.pack(anchor="w", pady=(4, 0))
        self._obs_said_var = ui.StringVar(value="")
        self.obs_status_label = ui.level(self._reg("st.more.obs_status", ui.Label(   # 1.28: the same in "OBS-Verbindung"
            oc, textvariable=self.obs_status_var, wraplength=420, style="Dim.TLabel")))
        self.obs_status_label.pack(anchor="w", pady=(4, 0))
        for key, label, own_tip in (                          # as above: what OBS does there, Fog Scout does here
                ("rec_instant", "F8 speichert die letzten Sekunden als Sofort-Clip", lambda: _(
                    "F8 legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten "
                    "gewählte Tonmischung (spielt überall), dahinter liegen die gewählten Quellen einzeln für den Clip-Editor. Dafür schreibt "
                    "Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird. Die Marke in der "
                    "Rundenaufnahme setzt F8 weiterhin.")),
                ("rec_clip_mic", "Mikrofon", lambda: _("Der Ton deines Mikrofons im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme "
                                                       "einverstanden sein."))):
            self._qt_reg["st.more." + key]._dbdms_tip = lambda label=label, own_tip=own_tip: (
                own_tip() if obsrec.own_wanted(self.settings) else tooltip.tip_for_label(label))
        self._reg("st.more.rec_text", ui.Label(rc, text="", style="Dim.TLabel", wraplength=420)).pack(anchor="w", pady=(4, 0))
        self._rec_setting(save=False)
        self._spotify_card(more)                      # 1.8: "Als nächstes" from Spotify
        self._spotify_init()
        self._youtube_card(more)                      # 1.10: upload
        self._youtube_init()
        self._claude_card(more)                       # 1.26: the search may ask Claude

        bk = self._reg("st.more.backup", ui.LabelFrame(more, text=_("Sicherung und Ordner"), padding=8))
        bk.pack(fill="x", pady=(8, 0))
        self._reg("st.more.export", ui.Button(bk, text=_("Einstellungen exportieren …"),
                                               command=self._export_settings)).pack(side="left")
        self._reg("st.more.import", ui.Button(bk, text=_("Einstellungen importieren …"),
                                               command=self._import_settings)).pack(side="left", padx=6)
        self._reg("st.more.archive", ui.Button(bk, text=_("Alles sichern (ZIP) …"),       # 1.38.32 (F8)
                                                command=self._archive_all)).pack(side="left")
        self._reg("st.more.restore", ui.Button(bk, text=_("Aus Sicherung wiederherstellen (ZIP) …"),   # 1.38.42
                                                command=self._restore_archive)).pack(side="left", padx=6)
        self.install_check_btn = self._reg("st.more.selftest", ui.Button(bk, text=_("Installation prüfen"),   # 1.38.33
                                                                       command=self._install_check))
        self.install_check_btn.pack(side="left", padx=6)
        self.install_check_var = ui.StringVar(value=_("Prüft, ob alle Teile des Programms da sind und laufen."))
        self.install_check_lbl = self._reg("st.more.selftest_state", ui.Label(     # 1.57.187: what it does, beside it
            bk, textvariable=self.install_check_var, style="Dim.TLabel", wraplength=300))
        self.install_check_lbl.pack(side="left")
        self._reg("st.more.clear_hist", ui.danger(ui.Button(bk, text=_("Alle Runden löschen …"),    # 1.2.16: moved; 1.23 named
                                                             command=self._stats_clear))).pack(side="right")
        self._reg("st.more.reset_all", ui.danger(ui.Button(bk, text=_("Alle Einstellungen zurücksetzen"),  # 1.2.19
                                                            command=self._reset_all_settings))).pack(side="right",
                                                                                                     padx=(0, 6))
        self.backup_var = ui.StringVar(value=self._backup_text())              # 1.8.80: the daily copies
        self._reg("st.more.backup_hint", ui.Label(bk, textvariable=self.backup_var, style="Dim.TLabel",
                                                   wraplength=420)).pack(anchor="w", pady=(6, 0))

        folders = bk                                   # 1.29.1: one card "Sicherung und Ordner"
        # 1.30.1: the folder with the settings, rounds and log – the program folder from start.bat, the per-user
        # data folder for the installed program
        self._reg("st.more.dir", ui.Button(folders, text=_("Datenordner öffnen"),
                                            command=lambda: self._open(self.data_dir))).pack(side="left")
        self._reg("st.more.maps_dir", ui.Button(folders, text=_("Karten-Ordner öffnen"),
                                                 command=lambda: self._open(os.path.join(self.root_dir, "maps")))).pack(
            side="left", padx=6)
        self.version_label = self._reg("st.version", ui.Label(f, text=f"Fog Scout {__version__} · " + _("liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel.")
                  + " " + _("Inoffizielles Fan-Tool, nicht von Behaviour Interactive genehmigt – Nutzung auf eigene "
                            "Gefahr (siehe LICENSE).")
                  + " " + _("Kartenbilder: Lethia und diesermerlin (hens333.com/callouts, mit Erlaubnis von Hens) · Map-Namen: Luca "
                            "Fontanot (DBD Map Overlay)."),
                  style="Dim.TLabel", wraplength=430))
        self.version_label.pack(anchor="w", pady=(10, 0))
        return outer

    def _export_settings(self, path=None):
        if path is None:                            # the window asks for the file and calls again
            self._qt_file("save", _("Einstellungen exportieren"), "fogscout-einstellungen.json",
                          self._export_settings)
            return
        from .config import export_settings
        try:
            export_settings(self.settings.data, path)
        except OSError as e:
            self._log(Told(_("Export fehlgeschlagen: {error}", error=e), e), "Fehler")
            return
        self._log(Told(_("Einstellungen gesichert: {path}", path=path), path), "System")

    def _install_check(self):
        """1.57.187 (Saru: "kurz ruhig, auf einmal poppt ein Window"): the line beside the button says at once that it
        runs and then how it went; a window only for a failure. 1.38.33 (F10): the self-check CI runs on every build (files, map pictures, libraries, every module,
        telemetry off, OCR, ffmpeg, Qt) – here as a child process on this PC, the details in the log."""
        if getattr(self, "_install_checking", False):
            return
        self._install_checking = True
        self.install_check_btn.configure(state="disabled")
        ui.level(self.install_check_lbl)
        self.install_check_var.set(_("Installation wird geprüft …"))
        self._log(_("Installation wird geprüft …"), "System")
        out = os.path.join(self.data_dir, "cache", "selftest.json")
        os.makedirs(os.path.dirname(out), exist_ok=True)

        def run():
            from . import selftest
            res = selftest.run_child(self.root_dir, out)
            self.events.put(("call", self._install_checked, (res,)))
        threading.Thread(target=run, daemon=True, name="selftest").start()

    def _install_checked(self, res):
        self._install_checking = False
        self.install_check_btn.configure(state="normal")
        passed, failed = list(res.get("passed") or []), list(res.get("failed") or [])
        for line in failed:
            self._log(_("Installation prüfen – Fehler: {line}", line=line), "Fehler")
        if failed:
            text = _("{n} von {total} Prüfungen fehlgeschlagen – Einzelheiten im Log. Eine Neuinstallation (Setup "
                     "erneut ausführen) behebt fehlende Dateien meist.", n=len(failed), total=len(passed) + len(failed))
        else:
            text = _("Alle {n} Prüfungen bestanden: {names}.", n=len(passed),
                     names=", ".join(p.split(":", 1)[0] for p in passed))
        self._log(_("Installation prüfen: {text}", text=text), "System")
        ui.level(self.install_check_lbl, "err" if failed else "ok")
        self.install_check_var.set(_("Fehler gefunden – Einzelheiten im Log.") if failed else
                                   _("Alles in Ordnung – {n} Prüfungen bestanden.", n=len(passed)))
        if failed:
            self._inform(_("Installation prüfen"), text)

    def _archive_all(self, path=None):
        """1.38.32 (F8): rounds, match data, settings (as exported), own map pictures and the corpus in one ZIP –
        written in a thread, the result in the log."""
        if path is None:
            stamp = time.strftime("%Y-%m-%d")
            self._qt_file("save", _("Alles sichern"), f"fogscout-sicherung-{stamp}.zip", self._archive_all,
                          pattern="ZIP (*.zip)")
            return
        path = fsops.with_ext(path, ".zip")
        data = copy.deepcopy(scope.full(self.settings.data))    # as it is now: written by another thread

        def run():
            from . import backups
            try:
                n = backups.archive(self.data_dir, path, data)
                self.events.put(("call", self._log, (_("Gesichert: {n} Dateien in {path}", n=n, path=path), "System")))
            except OSError as e:
                self.events.put(("call", self._log, (_("Sichern fehlgeschlagen: {error}", error=e), "Fehler")))
        threading.Thread(target=run, daemon=True, name="archive").start()

    def _restore_archive(self, path=None):
        """1.38.42 (user: "zusammenführen"): a ZIP of "Alles sichern" merged back – rounds, lost rounds, matches,
        own map pictures and banners the data folder does not have yet are added, nothing that is there changes – a
        match only gets what it lacks (backups.restore). Looked at in a thread first, then one question with what would
        come; the settings of
        the backup only on a second, separate question ("Einstellungen importieren"). Never while a round runs."""
        if path is None:
            self._qt_file("open", _("Aus Sicherung wiederherstellen"), "", self._restore_archive, pattern="ZIP (*.zip)")
            return
        if self._hist is not None:
            self._inform(_("Aus Sicherung wiederherstellen"),
                         _("Während einer Runde nicht möglich – nach dem Rundenende noch einmal."))
            return

        def run():
            try:
                plan = backups.inspect(self.data_dir, path)
            except (backups.NotOurs, OSError) as e:
                self.events.put(("call", self._inform, (_("Aus Sicherung wiederherstellen"),
                                                       _("Das ist keine Sicherung von Fog Scout ({error}).",
                                                         error=e))))
                return
            self.events.put(("call", self._restore_ask, (path, plan)))
        threading.Thread(target=run, daemon=True, name="restore-look").start()

    @staticmethod
    def _restore_counts(c) -> str:
        text = _("{rounds} Runden, {lost} nicht gezählte Runden, {matches} Matches, {files} Bilder/Banner",
                 rounds=c["rounds"], lost=c["lost"], matches=c["matches"], files=c["files"])
        return text + (", " + _("fehlende Angaben zu {n} Matches", n=c["filled"]) if c.get("filled") else "")

    def _restore_ask(self, path, plan):
        title = _("Aus Sicherung wiederherstellen")
        if not (plan["rounds"] or plan["lost"] or plan["matches"] or plan.get("filled") or plan["files"]):
            if plan["settings"]:
                self._restore_settings_offer(path)
            else:
                self._inform(title, _("Alles aus der Sicherung ist schon da – nichts hinzuzufügen."))
            return
        if not self._ask(
                title, _("Aus der Sicherung hinzufügen: {what}. Schon vorhanden (bleibt, wie es ist): {known}. Vorher "
                         "kommt eine Kopie der Runden und Match-Daten nach backup/.",
                         what=self._restore_counts(plan), known=plan["known"]),
                lambda: self._restore_ask(path, plan), ok_text=_("Zusammenführen")):
            return
        if self._hist is not None:
            self._inform(title, _("Während einer Runde nicht möglich – nach dem Rundenende noch einmal."))
            return

        self._restoring = True                           # FSC-0047: nothing is deleted meanwhile (StatsTab._stats_held)

        def run():
            try:
                got = backups.restore(self.data_dir, path)
            except (backups.NotOurs, OSError) as e:
                self.events.put(("call", self._log, (_("Wiederherstellen fehlgeschlagen: {error}", error=e), "Fehler")))
                return
            finally:
                self._restoring = False
            self.events.put(("call", self._restore_done, (path, got)))
        threading.Thread(target=run, daemon=True, name="restore").start()

    def _restore_done(self, path, got):
        text = _("Aus der Sicherung hinzugefügt: {what}.", what=self._restore_counts(got))
        self._log(text, "System")
        try:
            self._stats_render()
        except Exception:
            log.exception("Statistik nach dem Wiederherstellen")
        if got.get("settings"):
            self._restore_settings_offer(path, text)
        else:
            self._inform(_("Aus Sicherung wiederherstellen"), text)

    def _restore_settings_offer(self, path, text=""):
        """The backup's settings are a file of their own in cache/ – "Einstellungen importieren" asks for them as
        for any settings file (replaces all, restarts)."""
        import zipfile
        try:
            with zipfile.ZipFile(path) as z:
                data = backups._read(z, z.getinfo(backups.SETTINGS_NAME))
            folder = os.path.join(self.data_dir, "cache")
            if not fsops.plain_dir(folder, 1):
                raise OSError(folder)
            target = os.path.join(folder, "restore-settings.json")
            fsops.write_atomic(target, data)
        except (OSError, KeyError, zipfile.BadZipFile, backups.NotOurs) as e:
            self._log(Told(_("Einstellungen der Sicherung nicht lesbar: {error}", error=e), e), "Fehler")
            return
        if text:
            self._log(_("Die Sicherung enthält auch Einstellungen – übernehmen ersetzt die aktuellen."), "System")
        self._import_settings(target)

    def _reset_all_settings(self):
        """1.2.19: back to the defaults (PC-specific values stay), then a restart like after an import."""
        if not self._ask(_("Alle Einstellungen zurücksetzen"),
                         _("Alle Einstellungen auf die Auslieferung zurücksetzen? Runden, Match-Daten, eigene Bilder "
                           "und Notizen bleiben; die bisherigen Einstellungen werden vorher unter backup gesichert "
                           "(ohne Zugangsdaten). Das Programm startet danach neu."), self._reset_all_settings,
                         ok_text=_("Zurücksetzen"), danger=True):
            return
        self._reset_all_settings_go()

    def _restart_blocked(self, title) -> bool:
        """CR-013 (code review): settings.json was replaced and the restart helper started while a round ran, OBS
        recorded, a clip was being written or an editor's project was not secured yet – the restart then ended
        those. True = not now (said to the user); the same checks as before an update."""
        if self._update_blocked():
            self._inform(title, _("Neustart gerade nicht möglich: eine Runde oder eine Aufnahme läuft oder ein Clip wird "
                                  "gespeichert. Danach noch einmal versuchen.")
                         if obsrec.by_itself(getattr(self, "recorder", None)) else
                         _("Neustart gerade nicht möglich: eine Runde läuft, OBS nimmt auf oder ein Clip "
                           "wird gespeichert. Danach noch einmal versuchen."))
            return True
        return False

    def _reset_all_settings_go(self):
        if self._restart_blocked(_("Alle Einstellungen zurücksetzen")):
            return
        if not self._quit_phase1(self._reset_all_settings_go):   # editor projects secured first, then again here
            return
        from .config import reset_data, save_before_reset
        try:                                            # 1.57.70 (deep review DATA-03): first a copy, else no reset
            kept = save_before_reset(self.settings.data, os.path.join(self.data_dir, "backup"))
        except OSError as e:
            self._inform(_("Alle Einstellungen zurücksetzen"),
                         _("Die Einstellungen konnten nicht gesichert werden – nichts zurückgesetzt ({error}).",
                           error=e))
            return
        self._log(_("Einstellungen vor dem Zurücksetzen gesichert: {name}", name=os.path.basename(kept)), "System")
        from . import askai
        old = self.settings.data
        self.settings.data = reset_data(old)
        own = (SettingsTab.REC_WAS,) if old.get("rec_own_told") is True or old.get("rec_own_was") else ()     # parts of a recording may be left there
        for keys in (recroots.FARMS, recroots.CLIP_KEYS, *own):       # where recordings lie is no setting: without it they left the list
            self.settings.data.update(recroots.chosen(old, None, keys))
        askai.book(old, self.settings.data)             # FSC-0036: the old ones stay when the new cannot be saved
        self._no_bar_defaults(self.settings.data)       # 1.46.8: the defaults of this screen, like a first start
        if not self._settings_replaced(old, _("Alle Einstellungen zurücksetzen")):
            return
        self._log(_("Alle Einstellungen zurückgesetzt."), "System")
        yt = getattr(self, "youtube", None)
        if yt is not None and not yt.clear():            # FSC-0032: it stood in the settings before; the next start asks
            self._log(_("YouTube: Die Warteschlange liess sich nicht leeren. Beim nächsten Start fragt Fog Scout, ob "
                        "ihre Uploads hochgehen."), "Fehler")        # … as there is no client id (_youtube_init)
        from . import restart
        try:
            ok = restart.spawn_helper(self.root_dir)
        except OSError:
            ok = False
        if ok:
            self.quit()
        else:
            self._inform(_("Alle Einstellungen zurücksetzen"), _("Bitte das Programm jetzt neu starten."))

    def _import_settings(self, path=None):
        if path is None:
            self._qt_file("open", _("Einstellungen importieren"), "", self._import_settings)
            return
        from . import askai
        from .config import read_backup
        try:
            data = read_backup(path, self.settings.data)
            askai.lines_only(data)
            hint = ytupload.keep_sound(data, self.settings.data, getattr(self, "youtube", None))
        except ValueError as e:
            self._inform(_("Einstellungen importieren"),
                         _("Das ist keine Einstellungsdatei von Fog Scout ({error}).", error=e))
            return
        if not self._ask(_("Einstellungen importieren"),
                         _("Alle Einstellungen durch die aus der Datei ersetzen – auch deine Notizen je Map und "
                           "Killer, Favoriten und Schnitt-Vorlagen? Eine Kopie der jetzigen Einstellungen kommt "
                           "vorher nach {folder}. Das Programm startet danach neu.",
                           folder=os.path.join(self.data_dir, "backup")) + ("\n\n" + hint if hint else ""),
                         lambda: self._import_settings(path), ok_text=_("Importieren"), danger=True):
            return
        self._import_settings_go(path, data)

    def _settings_replaced(self, old, title) -> bool:
        """The new settings are on the disk – from now on the running program must not write its old values back.
        1.57.174 (audit): when they are not (locked, disk full), the old ones stay and nothing restarts; it said
        "imported" and came back with the old settings."""
        if self.settings.save():
            self.settings.frozen = True
            if scope.wanted(self.settings.data) == scope.MINIMAL:       # FSC-0081: should the restart not come
                scope.minimise(self.settings.data)          # … what runs follows with the next tick (_scope_tick)
            if getattr(self, "youtube", None) is not None:
                self.youtube.latch()         # names may be hidden from now on
            from . import askai
            askai.block()                    # FSC-0022 (F05): from here to the restart nothing is sent
            if hasattr(self, "_ai_replaced"):
                try:
                    self._ai_replaced()      # FSC-0028 (28): … and the card says so, should the restart not come
                except Exception:            # only its look: never in the way of the restart
                    log.exception(_("KI-Karte nach dem Ersetzen der Einstellungen"))
            return True
        self.settings.data = old
        self._inform(title, _("Die Einstellungen konnten nicht gespeichert werden – nichts geändert."))
        return False

    def _import_settings_go(self, path, data):
        if self._restart_blocked(_("Einstellungen importieren")):                     # CR-013
            return
        if not self._quit_phase1(lambda: self._import_settings_go(path, data)):
            return
        from .config import keep_local, keep_tour, save_before_reset
        try:                    # 1.57.193: the import replaces the notes and templates too (KEPT_CONTENT) – a copy first
            kept = save_before_reset(self.settings.data, os.path.join(self.data_dir, "backup"))
        except OSError as e:
            self._inform(_("Einstellungen importieren"),
                         _("Die Einstellungen konnten nicht gesichert werden – nichts importiert ({error}).", error=e))
            return
        self._log(_("Einstellungen vor dem Import gesichert: {name}", name=os.path.basename(kept)), "System")
        from . import askai
        askai.book(self.settings.data)                      # FSC-0036: before this PC's values are taken over
        keep_local(data, self.settings.data)                # FSC-0022 (5): not as they were when the file was read
        keep_tour(data, self.settings.data)
        hint = ytupload.keep_sound(data, self.settings.data, getattr(self, "youtube", None))
        if hint:                                            # FSC-0032: queued since the question
            self._log(hint, "System")
        from . import editcommands
        unclean = ""
        try:                    # FSC-0029 (16): what an answer had hidden in them goes now, not only at the next start
            if data.get("edit_templates"):
                data["edit_templates"] = editcommands.templates(data["edit_templates"])
                if not data["edit_templates"]:              # round 3 (6): nothing in it was one
                    raise ValueError("no template")
        except Exception as e:  # … or stays out: the templates that are here are kept, the rest is imported
            unclean = _("Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben.")
            log.warning("%s (%s)", unclean, type(e).__name__)
            data.pop("edit_templates")
            if "edit_templates" in self.settings.data:
                data["edit_templates"] = self.settings.data["edit_templates"]
        old, self.settings.data = self.settings.data, data
        if not self._settings_replaced(old, _("Einstellungen importieren")):
            return
        self._log(Told(_("Einstellungen importiert aus {path}.", path=path), path), "System")
        if unclean:                      # round 3 (7): a line in the log would be gone with the restart
            self._log(unclean, "System")
            self._inform(_("Einstellungen importieren"), unclean + " " + _("Bitte das Programm jetzt neu starten."))
            return
        from . import restart
        try:
            ok = restart.spawn_helper(self.root_dir)
        except OSError:
            ok = False
        if ok:
            self.quit()
        else:
            self._inform(_("Einstellungen importieren"), _("Bitte das Programm jetzt neu starten."))

    def _links_summary(self):
        """The lines of "Stand der Verbindungen" (settings › Verbindungen), set while that page is on display."""
        for key, name, words, level in overview.connections(self, IS_WIN):
            self.link_vars[key].set(f"{name} – {words}")
            ui.level(self.link_labels[key], level if level in ("ok", "warn", "err") else "off")

    def _settings_facts(self, states) -> dict:
        """What the page "Einstellungen" says about itself (settingstate.facts) – from values held anyway: the daily copies
        are looked at once a minute, the index of the recordings only when its file changed."""
        now = time.monotonic()
        copies = self.__dict__.get("_backup_seen")
        if copies is None or now - copies[0] > 60:
            copies = self._backup_seen = (now, backups.status(self.data_dir))
        if self._minimal():                      # FSC-0081: nothing is read for rows that are not there
            return settingstate.facts(self, states, __version__, (), overview.regions_words(self), copies[1], None, (),
                                      gone=settingspec.gone(True, self._region_set()), map_words=self._map_words())
        folder = self.recorder.folder() if self.settings.get("rec_on", False) or self.settings.get("rec_folder") else None
        joined = self._joined()
        return settingstate.facts(self, states, __version__, overview.connections(self, IS_WIN), overview.regions_words(self),
                                  copies[1], self._official_behind() if getattr(joined, "matches", None) else None,
                                  self._rec_index(folder)[0])

    # ---------------------------------------------------------- the window that walks through one connection
    def _guide_twin(self, parent, key):
        """A second widget for the control registered as ``key`` – same text, variable and command, so the window
        and the connection's box always show and change the same thing."""
        orig = self.__dict__.get("_qt_reg", {})[key]
        opts = {k: orig._opts[k] for k in ("text", "textvariable", "variable", "command", "width", "values") if k in orig._opts}
        if isinstance(orig, ui.Entry) and int(opts.get("width", 0) or 0) >= 24:
            opts["width"] = int(opts["width"]) + 8             # an ID is read whole here, not cut at the field's end
        from . import askai
        if askai.blocked() and any(orig is w for w in getattr(self, "_ai_controls", ())):
            opts["state"] = "disabled"                         # FSC-0028 (Codex 21): as in the box, until the restart
        twin = type(orig)(parent, **opts)
        if getattr(orig, "_dbdms_secret", False):
            twin._dbdms_secret = True
        if "textvariable" in opts and isinstance(orig, (ui.Button, ui.Combobox)):         # its words change, and its tooltip with them
            twin._dbdms_tip = orig._dbdms_tip
        return twin

    def _guide_done(self, key, step):
        """True/False: this step is done / still open – from what the program holds anyway; None: it cannot tell
        (something to click in the browser or in OBS)."""
        st = self.settings
        if step == "on":
            return bool(st.get(f"{key}_on", False))
        if key == "obs":
            tested = getattr(self, "_obs_tested", None) == self._obs_login()
            own = self.recorder.own.state
            # 1.57.173: only a test that went well with this port and password – any good news in the status
            # line counted, also one from before the password was changed. FSC-0100: that somebody typed a port says nothing
            return {"folder": bool(st.get("rec_on") and st.get("rec_folder")), "values": tested,
                    "auto": tested and not self._obs_own_busy and (not self._obs_own_picked() or own.wanted and own.made),
                    "trial": self._obs_trial_good == self._obs_trial_of()}.get(step)
        if key in ("spotify", "youtube"):
            link = getattr(self, key)
            if step == "login":
                return bool(link.linked)
            if step == "id":
                return spotify.valid_client_id(self.sp_id_var.get())
            if step == "client":
                return bool(st.get("youtube_client_id")) and bool(self.yt_secret_var.get().strip())
            return None
        if key == "claude":
            from . import askai                 # any text counted, also one the status line calls no key
            return {"paste": askai.valid_key(askai.Key(self._ai_name(), self.cl_key_var.get())),
                    "uses": any(st.get(k, False) for k in ("claude_on", "claude_editor", "claude_image",
                                                           "claude_frame", "claude_stats"))}.get(step)
        return None

    def _guide_shown(self) -> bool:
        """The window of ``_guide_open`` is open."""
        guide = getattr(self, "_guide", None)
        return guide is not None and bool(guide[1].winfo_exists())

    def _guide_open(self, key):
        """"Einrichten" of one connection: a window with its steps in order – each with the controls it needs and,
        where the program can tell, whether it is done. It stays open beside the browser; the connection's own
        status line is at its foot."""
        if self._guide_shown():
            self._guide[1].destroy()
        if self.qt is not None:
            self.qt.tour.end(stay=True)               # FSC-0094: this goes first
            self.qt.news.leave()
        d = ui.Toplevel(self.ui_root)
        d.title(_("{name} verbinden", name=overview.link_name(self, key)))
        body = ui.Frame(d, padding=12)
        body.pack(fill="both", expand=True)
        progress = ui.StringVar(value="")
        head = ui.level(ui.Label(body, textvariable=progress))
        head.pack(anchor="w")
        ui.Label(body, text=_("Schritt für Schritt: was erledigt ist, steht rechts. Das Fenster kann offen bleiben, "
                              "während du im Browser bist."), style="Dim.TLabel", wraplength=GUIDE_WRAP).pack(
            anchor="w", pady=(2, 0))
        rows, pairs, steps = [], [], GUIDE_STEPS[key]
        for n, (step, text, controls) in enumerate(steps, 1):
            box = ui.LabelFrame(body, text=_("Schritt {n} von {total}", n=n, total=len(steps)), padding=8)
            box.pack(fill="x", pady=(8, 0))
            ui.Label(box, text=_(text), wraplength=GUIDE_WRAP).pack(anchor="w")
            row = ui.Frame(box)
            row.pack(fill="x", pady=(6, 0))
            twins = [self._guide_twin(row, ck) for ck in controls]
            if (key, step) == ("obs", "trial"):
                twins.append(ui.Button(row, text=_("Probe aufnehmen"), command=self.obs_trial_click))
            for twin in twins:
                twin.pack(side="left", padx=(0, 6))
            pairs += zip(twins, controls)
            action = next((w for w in twins if isinstance(w, ui.Button)), None)   # what this step has you click
            if (key, step) == ("spotify", "app"):          # the address Spotify must be given, ready to paste
                ui.Label(row, text=spotify.REDIRECT_URI).pack(side="left", padx=(0, 6))
                ui.Button(row, text=_("Redirect-URI kopieren"), command=self._guide_copy_uri).pack(side="left")
            for said in {"folder": (self.rec_folder_var,), "auto": (self.obs_setup_var, self.obs_own_state_var),  # what it waits for, or
                         "trial": (self.obs_trial_note_var, self.obs_trial_var)}.get(step, ()) if key == "obs" else ():      # why it did not go
                ui.Label(box, textvariable=said, wraplength=GUIDE_WRAP).pack(anchor="w", pady=(6, 0))
            var = label = None
            if self._guide_done(key, step) is not None:    # a click in the browser or in OBS: nothing to judge
                var = ui.StringVar(value="")
                label = ui.level(ui.Label(row, textvariable=var))
                label.pack(side="right")
            rows.append((step, var, label, action))
        status = {"obs": "obs_status_var", "spotify": "sp_status_var",
                  "youtube": "yt_status_var", "claude": "cl_status_var"}[key]
        ui.Label(body, textvariable=getattr(self, status), style="Dim.TLabel", wraplength=GUIDE_WRAP).pack(
            anchor="w", pady=(10, 0))
        br = ui.Frame(body)
        br.pack(fill="x", pady=(10, 0))
        ui.Button(br, text=_("Alle Einstellungen zeigen"), command=lambda: self._guide_show_all(key)).pack(side="left")
        ui.Button(br, text=_("Schliessen"), command=d.destroy).pack(side="right")
        d.bind("<Escape>", lambda e: d.destroy())
        self._guide = (key, d, rows, progress, head)
        self._guide_pairs = pairs
        self._guide_tick()
        tooltip.attach_all(d, self._tip_lookup)
        self._dialog(d)

    def _guide_tick(self):
        """While the window is open: "erledigt" / "offen" beside each step the program can judge."""
        guide = getattr(self, "_guide", None)
        if guide is None:
            return
        key, d, rows, progress, head = guide
        if not d.winfo_exists():
            self._guide = None
            return
        states = [self._guide_done(key, step) for step, _v, _l, _a in rows]
        # a step the program cannot see counts as done once a later one is: it had to happen first
        done = [s is True or (key, rows[i][0]) in GUIDE_CHOICES or (s is None and any(later is True for later in states[i + 1:]))
                for i, s in enumerate(states)]
        nxt = done.index(False) if False in done else -1
        for i, (_step, var, label, action) in enumerate(rows):
            if var is not None:
                var.set(_("erledigt") if states[i] else _("offen"))
                ui.level(label, "ok" if states[i] else "off")
            if action is not None:                 # the accent leads to the next thing to do
                action._dbdms_primary = i == nxt and not (key == "obs" and _step == "auto" and self._obs_setup)      # not "Abbrechen"
        progress.set(_("Alle Schritte erledigt.") if nxt < 0 else
                     _("{done} von {total} Schritten erledigt", done=sum(done), total=len(done)))
        ui.level(head, "ok" if nxt < 0 else "")
        if key == "obs":
            self._obs_guide_tick(rows)

    def _obs_guide_tick(self, rows):
        """FSC-0100: what is locked in the settings is locked here, and what the trial will record stands above its button."""
        reg = self.__dict__.get("_qt_reg", {})
        for twin, ck in self._guide_pairs:
            state = str(reg[ck].cget("state") or "")
            if state and str(twin.cget("state")) != state:
                twin.configure(state=state)
        note = "" if self.settings.get("rec_audio", True) or self.recorder.own.state.wanted else _(
            "„Ton in OBS einstellen“ ist aus: Die Probe nimmt auf, was du in OBS selbst eingestellt hast, vielleicht auch dein Mikrofon.")
        if self.obs_trial_note_var.get() != note:
            self.obs_trial_note_var.set(note)
        button, state = rows[-1][3], "disabled" if self._obs_trial_busy else "normal"
        if str(button.cget("state")) != state:
            button.configure(state=state)

    def _manual_open(self):
        """FSC-0094: the manual on GitHub in the browser – shut while DBD runs, like every page."""
        if self._match_guide_shut():
            return self._inform(_("Handbuch"), _(matchguide.AFTER_GAME))
        url = MANUAL.format(file="HANDBUCH.de.md" if i18n.current() == "de" else "MANUAL.md")
        try:
            opened = launch.open_url(url) is not False
        except Exception as e:
            self._log(_("Seite konnte nicht geöffnet werden: {error}", error=e), "Fehler")
            opened = False
        if not opened:
            self._inform(_("Handbuch"), _("Die Seite liess sich nicht öffnen. Hier findest du sie: {url}", url=url))

    def _contact_copy(self):
        self.root.clipboard_set(DISCORD_NAME)
        self.contact_said.set(_("Kopiert: {name}", name=DISCORD_NAME))

    def _guide_copy_uri(self):
        self.root.clipboard_set(spotify.REDIRECT_URI)
        self.sp_status_var.set(_("Redirect-URI kopiert."))

    def _guide_show_all(self, key):
        """The connection's own box with everything it can do (what "Einrichten" opened until 1.57.171)."""
        guide = getattr(self, "_guide", None)
        if guide is not None and guide[1].winfo_exists():
            guide[1].destroy()
        self._reveal_rec(f"st.more.{key}")

    def _appearance(self) -> str:
        """"light" / "dark" / "oled" from the two settings (OLED black is a dark look)."""
        if not self.settings.get("dark_mode", True):
            return "light"
        return "oled" if self.settings.get("oled_black", False) else "dark"

    def _appearance_changed(self):
        key = next((k for k, lbl in self._appearances if lbl == self.appearance_var.get()), "dark")
        self.dark_var.set(key != "light")
        self.oled_var.set(key == "oled")
        self.settings.set("oled_black", key == "oled")
        self._dark_changed()

    def _table_changed(self):
        """„Kartentisch“ on: that theme; off: the standard look again."""
        self.theme_var.set(dict(self._themes)["table" if self.table_var.get() else "gold"])
        self._theme_changed()

    def _theme_changed(self):
        key = next((k for k, lbl in self._themes if lbl == self.theme_var.get()), "gold")
        if hasattr(self, "table_var"):
            self.table_var.set(key == "table")
        self.settings.set("color_theme", key)
        self.settings.set("oled_black", bool(self.oled_var.get()))
        self._save_soon()
        self._swatch_mark()
        self._apply_theme()

    def _swatch_picked(self, colour):
        """A square of the palette or "Eigene Farbe …": this colour as own accent (theme "custom", 1.63)."""
        colour = qt_theme.norm_hex(colour)
        if colour is None:
            return
        if colour == qt_theme.norm_hex(qt_theme.SWATCHES[0]):       # 1.57.85: the first square is the standard look
            self.theme_var.set(dict(self._themes)["gold"])           # itself (its own hover and select colours)
        else:
            self.settings.set("accent_custom", colour)
            self.theme_var.set(dict(self._themes)["custom"])
        self._theme_changed()

    def _swatch_mark(self):
        """The ring on the palette: the own colour while the theme is "custom", the first square for the standard
        look, none for a named theme set before 1.57.85."""
        theme = self.settings.get("color_theme", "gold")
        self.swatches.current = (qt_theme.norm_hex(self.settings.get("accent_custom")) if theme == "custom" else
                                 qt_theme.norm_hex(qt_theme.SWATCHES[0]) if theme == "gold" else None)

    def _card_order_reset(self):
        """The cards of all pages, the tab rows and the navigation back in their built-in order."""
        self.settings.set("card_order", {})
        self.settings.set("tab_order", {})                 # 1.7.6
        self.settings.set("nav_order", [])
        self._save_soon()
        if self.qt is not None:
            self.qt.set_card_order({})
            self.qt.set_tab_order({})
            self.qt.set_nav_order([])

    def _zoom_changed(self):
        zoom = next((z for z, lbl in self._zooms if lbl == self.zoom_var.get()), 1.0)
        self.settings.set("ui_zoom", zoom)
        self._save_soon()
        self._qt_theme()

    def _motion_changed(self):
        """FSC-0094: the introduction asks for it anew at every step (app_tour)."""
        self.settings.set("ui_motion", next((k for k, lbl in self._motions if lbl == self.motion_var.get()), "auto"))
        self._save_soon()

    def _own_files_changed(self, save=True):
        """Test round 2.0: the file window of Windows, or Fog Scout's own where that one makes trouble (qt_common.ask_file)."""
        from . import qt_common
        on = bool(self.own_files_var.get())
        qt_common.OWN_FILES[0] = on
        if save:
            self.settings.set("own_file_window", on)
            self._save_soon()

    def _ui_lang_changed(self):
        code = next((c for c, lbl in self._ui_langs if lbl == self.ui_lang_var.get()), "auto")
        self.settings.set("ui_language", code)
        self._save_soon()
        changed = i18n.resolve(code) != i18n.current()
        self.ui_lang_note.set(_("Wirkt nach dem nächsten Start des Programms.") if changed else "")
        if changed:
            self._log(_("Sprache geändert – wirkt nach dem nächsten Start des Programms."), "System")

    # ---------------------------------------------------------- recordings (1.4)
    def _rec_cfg(self) -> obsrec.Config:
        try:
            port = int(self.rec_port_var.get().strip() or obsrec.DEFAULT_PORT)
        except ValueError:
            port = obsrec.DEFAULT_PORT
        limit = next((gb for gb, lbl in self._rec_limits if lbl == self.rec_limit_var.get()), 0)
        tail = next((s for s, lbl in self._rec_tails if lbl == self.rec_tail_var.get()), obsrec.DEFAULT_TAIL_S)
        return obsrec.Config(on=bool(self.rec_on_var.get()), port=port, password=self.rec_pw_var.get(),
                             volume=str(self.settings.get("rec_volume", "")), rel=str(self.settings.get("rec_rel", "")),
                             folder=str(self.settings.get("rec_folder", "")), limit_gb=limit,
                             pre=bool(self.rec_pre_var.get()), tail_s=tail, buffer_auto=bool(self.rec_buffer_var.get()),
                             window=bool(self.rec_window_var.get()), obs_start=bool(self.rec_obs_start_var.get()),
                             overlay=bool(self.rec_overlay_var.get()), overlay_file=obsoverlay.path(self.data_dir),
                             scenes=bool(self.rec_scenes_var.get()),                                 # 1.57.119
                             scene_lobby=" ".join(self.rec_scene_lobby_var.get().split())[:100],
                             scene_match=" ".join(self.rec_scene_match_var.get().split())[:100],
                             merge=bool(self.rec_merge_var.get()), farming_sub=bool(self.rec_farming_var.get()),
                             farming=recroots.farming(self.settings), former=recroots.former(self.settings),         # FSC-0132
                             clips=recroots.farming(self.settings, recroots.CLIP_KEYS),                              # FSC-0133
                             clips_former=recroots.former(self.settings, recroots.CLIP_KEYS),
                             early=bool(self.rec_early_var.get()), instant=bool(self.rec_instant_var.get()),
                             clip_s=next((s for s, lbl in self._rec_clips if lbl == self.rec_clip_var.get()),
                                         obsrec.DEFAULT_CLIP_S),
                             audio=bool(self.rec_audio_var.get()),
                             audio_dbd=bool(self.rec_audio_vars["dbd"].get()),
                             audio_discord=bool(self.rec_audio_vars["discord"].get()),
                             audio_desktop=bool(self.rec_audio_vars["desktop"].get()),
                             audio_mic=bool(self.rec_audio_vars["mic"].get()),
                             tracks=bool(self.rec_tracks_var.get()),                       # 1.8.6
                             clip_sources=obsrec.clip_choice({"rec_own_clip_pc": self.settings.get("rec_own_clip_pc"),
                                                              "rec_clip_sources": [k for k, v in self.rec_clip_src_vars.items() if v.get()]}),
                             own_told=self.settings.get("rec_own_told") is True,                       # FSC-0099
                             own_was=recroots.former(self.settings, self.REC_WAS),
                             **{"own_" + t: self.settings.get("rec_own_" + t, t == "pc") is True for t in obsrec.NAMED_SOURCES},
                             own_mic_id=str(self.settings.get("rec_own_mic_id") or ""),
                             farming_days=next((d for d, lbl in self._rec_farming_days
                                                if lbl == self.rec_farming_days_var.get()), 0))

    # ---- FSC-0099: Fog Scout records by itself instead of OBS
    _own_source = None                                    # made when it is chosen for the first time
    _rec_by_own = False                                   # what the recorder was told

    def _rec_source_picked(self):
        """The choice "Aufnehmen mit:"."""
        if self.rec_source_var.get() == self._rec_sources["own"]:
            self._rec_source_own()
        else:
            self._rec_source_set("obs")

    def _rec_source_own(self):
        """Fog Scout is to record: what that means is read and confirmed first, once – until then, and with "Abbrechen" or a closed window,
        it stays OBS."""
        self.rec_source_var.set(self._rec_sources["obs"])
        clips = self.settings.get("rec_clip_sources") or ()
        if self.settings.get("rec_own_told") is not True or self.settings.get("rec_own_clip_pc") is None:
            if not self._ask(_("Fog Scout nimmt selbst auf"), OWN_NOTE("dbd" in clips and "other" not in clips), self._rec_source_own,
                             ok_text=_("Verstanden, einschalten"), unasked=True):         # Enter alone agrees to nothing
                if self.qt is not None and self.qt.message.isVisible():
                    self.qt.message.activateWindow()          # … but a click led here: the keyboard goes with it
                return
            self.settings.set("rec_own_told", True)
            self.settings.set("rec_own_clip_pc", "dbd" in clips and "other" in clips)     # it has more than the game's sound in it
            self.rec_own_clip_var.set(self.settings.get("rec_own_clip_pc"))
        self._rec_source_set("own")

    def _rec_source_set(self, source):
        self.rec_source_var.set(self._rec_sources[source])
        if source != ("own" if obsrec.own_wanted(self.settings) else "obs"):
            self.settings.set("rec_source", source)
            self._yt_sound_now()                          # the PC's sound may be in the uploads from now on
            self._yt_voices_text()
            self._rec_setting()
            self._rec_source_seen()
            self._qt_refresh(force=True)

    def _rec_own_changed(self, key):
        """A track of the own recording: switched off it is silent at once, on it comes with the next one (OwnSource.wish). FSC-0141: the
        game's sound and the PC's take turns; the game's is asked about first, and stays off without a yes."""
        on = bool(self.rec_own_vars[key].get())
        if key == "dbd" and on:
            self.rec_own_vars[key].set(False)
            if not self._ask(_("Nur der Ton von DBD"), GAME_SOUND_NOTE(self.recorder.held), lambda: self._rec_own_game(),
                             ok_text=_("Verstanden, einschalten"), unasked=True):
                if self.qt is not None and self.qt.message.isVisible():
                    self.qt.message.activateWindow()          # (as in _rec_source_own)
                return
            self.rec_own_vars[key].set(True)
        for other in {("dbd", True): ("pc",), ("pc", True): ("dbd", "other"), ("dbd", False): ("other",)}.get((key, on), ()):
            self.rec_own_vars[other].set(False)
            self.settings.set("rec_own_" + other, False)
        self.settings.set("rec_own_" + key, on)
        self._rec_setting()
        if key in VOICE_SOURCES and self.rec_own_vars[key].get():
            self._voices_tell()

    def _rec_own_game(self):
        """The yes to GAME_SOUND_NOTE."""
        self.rec_own_vars["dbd"].set(True)
        self._rec_own_changed("dbd")

    # ---- test round 1.65 (user): which microphone Fog Scout records
    MICS_EVERY_S = 5.0
    _mics_at = float("-inf")
    _mics_found = None                                    # the thread's answer, taken by the next beat

    def _mic_choices(self, found) -> list:
        """[(id, words)]: Windows' default first, then ``found`` (ownproc.microphones); the chosen one also while it is not there."""
        out, chosen = [("", _("Standard von Windows"))], str(self.settings.get("rec_own_mic_id") or "")
        for ident, name in found:
            words, n = name or _("Mikrofon"), 1
            while (label := words if n == 1 else f"{words} ({n})") in [lbl for _i, lbl in out]:
                n += 1
            out.append((ident, label))
        if chosen and chosen not in dict(out):
            out.append((chosen, _("{name} (nicht angeschlossen)", name=str(self.settings.get("rec_own_mic_name") or "") or _("Mikrofon"))))
        return out

    def _mic_words(self) -> str:
        choices = dict(self._rec_mics)
        return choices.get(str(self.settings.get("rec_own_mic_id") or ""), choices[""])

    def _mics_look(self):
        """While the settings are open: which microphones are there now?"""
        found, self._mics_found = self._mics_found, None
        if found is not None and found != self._mics:
            self._mics, self._rec_mics = found, self._mic_choices(found)
            self._qt_reg["st.more.rec_own_device"].configure(values=[lbl for _i, lbl in self._rec_mics])
            self.rec_mic_var.set(self._mic_words())
        q, now = self.qt, time.monotonic()
        if (IS_WIN and not self.simulate and now - self._mics_at >= self.MICS_EVERY_S and obsrec.own_wanted(self.settings)
                and q is not None and q.isVisible() and q.current_key() == "settings"):
            self._mics_at = now

            def ask():
                from .ownproc import ask_microphones
                self._mics_found = ask_microphones()
            threading.Thread(target=ask, name="microphones", daemon=True).start()

    def _rec_mic_picked(self):
        """It counts at once, in a recording that runs too (OwnSource.wish)."""
        ident = next((i for i, lbl in self._rec_mics if lbl == self.rec_mic_var.get()), "")
        if ident != self.settings.get("rec_own_mic_id"):
            name = next((n for i, n in self._mics if i == ident), "" if not ident else self.settings.get("rec_own_mic_name"))
            self.settings.set("rec_own_mic_id", ident)
            self.settings.set("rec_own_mic_name", name)
            self._rec_mics = self._mic_choices(self._mics)
            self._qt_reg["st.more.rec_own_device"].configure(values=[lbl for _i, lbl in self._rec_mics])
            self._rec_setting()

    def _rec_own_clip_changed(self):
        self.settings.set("rec_own_clip_pc", bool(self.rec_own_clip_var.get()))
        self._yt_sound_now()                              # as _rec_clip_source_changed
        self._rec_setting()

    def _rec_by_source(self):
        """The page shows what counts for whoever records; what is hidden keeps its value."""
        own, reg = obsrec.own_wanted(self.settings), self._qt_reg
        game = self.rec_own_vars["dbd"].get()             # FSC-0141: then clips have that, not the PC's
        for key, shown in (("st.rec.with_obs", not own), ("st.rec.with_own", own), ("st.more.rec_own_clip_pc", own and not game),
                           ("st.more.rec_clip_dbd", not own or game),
                           ("st.more.rec_clip_other", not own or game and self.rec_own_vars["other"].get()), ("st.more.rec_own_other", game)):
            if bool(reg[key].winfo_manager()) != bool(shown):
                reg[key].pack(side="left") if shown else reg[key].pack_forget()
        reg["st.more.rec_pre"].configure(text=_("Sekunden vor der Runde mitspeichern") if own else _("Vorlauf aus dem OBS-Wiederholungspuffer sichern"))
        reg["st.more.rec_text"].configure(text=_(
            "Fog Scout nimmt das DBD-Fenster selbst auf und startet und stoppt je Runde. OBS braucht es dafür nicht.\n"
            "Nur mit OBS gehen: Szenen wechseln, das Overlay im Video, die Qualität einstellen, Tonquellen einzelner anderer Programme und OBS mitstarten.")
            if own else _(

            "OBS nimmt auf, Fog Scout startet und stoppt je Runde.\n"
            "Unter „Verbindungen → OBS → Einrichten“ führt dich ein Fenster durch alles und macht am Ende eine Probeaufnahme.\n"
            "Empfohlen: Format MKV oder Hybrid-MP4, Fenster- statt Spielaufnahme."))

    _rec_own_now = False                                  # whom the lines and the card speak of

    def _rec_source_seen(self):
        """The recorder has changed over – between two recordings, on its own thread: what was said until then was about the other one."""
        own, chosen = obsrec.by_itself(self.recorder), obsrec.own_wanted(self.settings)
        if own != self._rec_own_now:
            self._rec_own_now = own
            self.obs_status_label.configure(textvariable=self.obs_status_var)
            for var, label in ((self.rec_status_var, self.rec_status_label), (self._obs_said_var, self.obs_status_label)):
                var.set("")
                ui.level(label, "")
            self._obs_state = None
            if own or self.settings.get("rec_on"):         # OBS is asked only while recording is on
                self.recorder.poll()
            self._rec_card_render()
            self._rec_render(force=True)
        held = self.recorder.held
        for key in ("st.more.rec_source", "st.more.obs_own"):      # who records, and with whose set-up: not under a recording
            box, state = self._qt_reg[key], "disabled" if held else "readonly"
            if str(box.cget("state")) != state:
                box.configure(state=state)
        hint = [_("Nimmt nur das DBD-Fenster auf. DBD muss auf „Fenster-Vollbild“ stehen.")] if chosen else []
        if own != chosen and self.recorder.active is not None:
            hint.append(_("Gilt ab der nächsten Aufnahme."))
        elif held:
            hint.append(_("Während einer Aufnahme lässt sich das nicht umstellen."))
        if self.rec_source_hint_var.get() != " ".join(hint):
            self.rec_source_hint_var.set(" ".join(hint))

    def _rec_use(self):
        """The recorder records with what the settings say. Nothing is told while that stays OBS."""
        own = obsrec.own_wanted(self.settings)
        if own == self._rec_by_own:
            return
        if self._own_source is None:
            from .ownrec import OwnSource
            self._own_source = OwnSource(self._own_window, folder=self.recorder.folder, seconds=lambda: self.recorder.cfg.clip_s)
        self._rec_by_own = own
        self.recorder.use(self._own_source if own else self.recorder.obs)

    def _own_window(self):
        """Asked by the recorder's thread: the window of DBD, the only one that is ever recorded; None without it."""
        return None if self.simulate else find_game_window(self.game)

    # --------------------------------------------------------- 1.14: the overview's card "Schnell ein/aus"
    def quick_switch(self, key, on):
        """A tick box of the overview (overview.switches): the same setting as its box on the settings, overlay or
        server page – that box's variable is set and its handler runs, so both stay in step and every side effect
        (recorder/Spotify/YouTube configured, the overlay re-placed) is the one the user knows. Nothing happens when the setting already has that value."""
        on = bool(on)
        sw = next((s for s in self._overview_switches() if s.key == key), None)
        if sw is None or sw.on == on or not sw.enabled or key not in ("detect", "map", "timer") and self._minimal():     # FSC-0081
            return
        if key == "detect":
            self.auto_var.set(on)
            self._detect_flags_changed()
        elif key == "map":
            self._el_show_switch("map", on)
        elif key == "timer":
            self.timer_show_var.set(on)
            self._overlay_flags_changed()
            if on:                                             # off as a whole, the switch would do nothing
                self._el_show_switch("text", True)
        elif key == "rec":
            self.rec_on_var.set(on)
            self._rec_setting()
        elif key == "notify":
            self.notify_vars["lobby_notify"].set(on)
            self._notify_flags_changed()
        elif key == "sysinfo":
            from .appconst import HUD_SIDES
            side = self._sysinfo_side_on() if on else "off"                # back to where it was
            self.sysinfo_var.set(_(dict(HUD_SIDES)[side]))
            self._sysinfo_changed()
        elif key == "today":
            self.today_var.set(on)
            self._look_flags_changed()
        elif key == "media":
            self.media_var.set(on)
            self._look_flags_changed()
        elif key == "inputs":                                  # 1.39
            self.inputs_on_var.set(on)
            self._inputs_on_changed()
        elif key == "timers":                                  # 1.57.127
            self.timers_on_var.set(on)
            self._timers_on_changed()
        elif key == "duel":
            self.duel_on_var.set(on)
            self._duel_on_changed()
        elif key == "spotify":
            self.sp_on_var.set(on)
            self._spotify_setting()
        elif key == "youtube":
            self.yt_on_var.set(on)
            self._youtube_setting()
        else:
            return
        self._log(_("{name} eingeschaltet.", name=sw.label) if on else _("{name} ausgeschaltet.", name=sw.label),
                  "Overlay" if key in ("sysinfo", "today", "media", "inputs", "timers", "duel", "map", "timer") else "System")

    def _overview_switches(self):
        from .overview import switches
        return switches(self)

    def _secrets_upgrade(self) -> list:
        """1.28 (audit F2): secrets stored before 1.28 only as Base64 ("plain:") are encrypted on the start, once.
        Without the Windows encryption they stay as they are (the log names them, the Claude card says so);
        returns the setting names left so – names only, never a value."""
        from .config import SECRET_KEYS
        left, upgraded = [], False
        for name in SECRET_KEYS:
            stored = self.settings.get(name)
            if not spotify.is_legacy(stored):
                continue
            secret = spotify.unprotect(stored)
            if not secret:
                continue                         # not readable: left as it is, never overwritten
            try:
                self.settings.set(name, spotify.protect(secret))
                upgraded = True
            except spotify.CannotProtect:
                left.append(name)
        if upgraded:
            self.settings.save()
        return left

    def _rec_password_load(self) -> str:
        """1.16.2 (A14): the OBS password for the settings field. Stored DPAPI-protected like the Spotify and
        YouTube secrets; a clear-text one from before is protected right away (once, on this start)."""
        stored = self.settings.get("rec_password")
        pw, ok = read_password(stored)
        self._rec_pw_unreadable = not ok
        self._rec_pw_loaded = pw              # 1.28: what the field showed – only a new input is stored
        if not ok:
            self._log(_("OBS-Passwort ist auf diesem PC/Benutzerkonto nicht lesbar – bitte neu eingeben."), "Fehler")
        elif pw and not is_protected(stored):  # clear text (before 1.16.2) or Base64 (before 1.28): encrypt it
            try:
                self.settings.set("rec_password", spotify.protect(pw))
                self._save_soon()
            except spotify.CannotProtect:
                self._log(_("OBS-Passwort ist nicht verschlüsselt gespeichert – die Windows-Verschlüsselung ist "
                            "nicht verfügbar."), "Fehler")
        return pw

    def _rec_depends(self):
        """1.29.1: an option that only counts with the one above it (indented on the page) is greyed out while that
        one is off – its value stays."""
        pairs = ((self.rec_pre_var, ("st.more.rec_merge",)),
                 (self.rec_farming_var, ("st.more.rec_farming_pick", "st.more.rec_farming_back")),
                 (self.rec_window_var, ("st.more.rec_overlay",)),
                 (self.rec_scenes_var, ("st.more.rec_scene_lobby", "st.more.rec_scene_match")),   # 1.57.119
                 (self.rec_audio_var, ("st.more.rec_audio_dbd", "st.more.rec_audio_discord",
                                       "st.more.rec_audio_desktop", "st.more.rec_audio_mic")),
                 (self.rec_instant_var, ("st.more.rec_clip", "st.more.rec_clip_notify", "st.more.rec_clip_dbd",
                                         "st.more.rec_clip_other")))
        reg = self.__dict__.get("_qt_reg", {})
        states = [(var.get(), keys) for var, keys in pairs]
        states.append((self.rec_window_var.get() and self.rec_overlay_var.get(),                 # 1.57.178
                       tuple("st.more.rec_ov_" + name for name, _a, _r in self.OVERLAY_FEED)))
        # FSC-0099: also where Fog Scout does not record that sound any more – an older recording still has it, and may be uploaded
        states.append((self.rec_own_vars["mic"].get(), ("st.more.rec_own_device",)))
        states.append((self.rec_instant_var.get(), ("st.more.rec_own_clip_pc", "st.more.rec_clip_discord", "st.more.rec_clip_mic")))
        for on, keys in states:
            for key in keys:
                w = reg.get(key)
                if w is None:
                    continue
                state = ("readonly" if isinstance(w, ui.Combobox) else "normal") if on else "disabled"
                if str(w.cget("state")) != state:
                    w.configure(state=state)

    def _rec_overlay_parts_changed(self):
        """1.57.178: only our picture changes (_overlay_feed, at the next tick) – OBS is not set up again."""
        self.settings.set("rec_overlay_off", [name for name, var in self.rec_ov_vars.items() if not var.get()])
        self._save_soon()

    _rec_port_unsaved = None                # FSC-0100: a port whose password could not be stored – neither is it
    _rec_hold = False                       # … the two fields are being filled together

    def _rec_setting(self, save=True):
        if self._rec_hold:
            return
        cfg = self._rec_cfg()
        if save:
            self.settings.set("rec_on", cfg.on)
            # 1.28 (audit F2b): only a password the user typed is stored – a value not readable here stays until
            # then; without DPAPI the new one works for this session only (the field holds it) and is not stored
            if cfg.password != getattr(self, "_rec_pw_loaded", cfg.password):
                self._rec_pw_loaded = cfg.password
                try:
                    self.settings.set("rec_password", spotify.protect(cfg.password))
                    self._rec_pw_unreadable = False
                    self._rec_port_unsaved = None
                except spotify.CannotProtect:
                    self._log(_("OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht "
                                "verfügbar, darum wird es nicht gespeichert."), "System")
            if cfg.port != self._rec_port_unsaved:
                self.settings.set("rec_port", cfg.port)
            self.settings.set("rec_limit_gb", cfg.limit_gb)
            self.settings.set("rec_pre", cfg.pre)
            self.settings.set("rec_tail_s", int(cfg.tail_s))
            self.settings.set("rec_buffer_auto", cfg.buffer_auto)
            self.settings.set("rec_window", cfg.window)
            self.settings.set("rec_overlay", cfg.overlay)
            self.settings.set("rec_obs_start", cfg.obs_start)
            self.settings.set("rec_scenes", cfg.scenes)                  # 1.57.119
            self.settings.set("rec_scene_lobby", cfg.scene_lobby)
            self.settings.set("rec_scene_match", cfg.scene_match)
            self.settings.set("rec_merge", cfg.merge)
            self.settings.set("rec_farming_dir", cfg.farming_sub)
            self.settings.set("rec_farming_days", int(cfg.farming_days))
            self.settings.set("rec_early", cfg.early)
            self.settings.set("rec_instant", cfg.instant)
            self.settings.set("rec_clip_s", int(cfg.clip_s))
            self.settings.set("rec_clip_notify", bool(self.rec_clip_notify_var.get()))
            self.settings.set("rec_audio", cfg.audio)
            for key in ("dbd", "discord", "desktop", "mic"):
                self.settings.set("rec_audio_" + key, bool(getattr(cfg, "audio_" + key)))
            self.settings.set("rec_tracks", cfg.tracks)
            self.settings.set("rec_clip_sources", list(obsrec.chosen_for(cfg.clip_sources)))
            self._save_soon()
        self._rec_use()
        self.recorder.configure(cfg)
        self._rec_by_source()
        self._rec_depends()
        if save and not self._voices_waiting:
            self._voices_check()
        from .qt_common import soft_wrap
        folder = cfg.folder                    # FSC-0061: a long name in the path made the page wider than the window
        self.rec_folder_var.set(soft_wrap(folder) if folder else _("(kein Ordner gewählt)"))
        self.rec_farming_folder_var.set(soft_wrap(cfg.farming.folder))
        if cfg.farming.place:
            self.rec_farming_back_btn.pack(side="left")
        else:
            self.rec_farming_back_btn.pack_forget()
        self.rec_clips_folder_var.set(soft_wrap(obsrec.clips_dir(cfg.clips.folder)) if cfg.clips.place else "")        # FSC-0133
        if cfg.clips.place:
            self.rec_clips_back_btn.pack(side="left")
        else:
            self.rec_clips_back_btn.pack_forget()
        self.rec_ffmpeg_var.set(_("ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; "
                                  "bis dahin bleibt der Vorlauf eine eigene Datei.")
                                if cfg.merge and cfg.pre and obsrec.ffmpeg_exe() is None else "")

    def _rec_audio_changed(self, key=None):
        """1.6: a sound switch – saved, and OBS is set at once while DBD runs (anytime, also mid-round). ``key`` = the
        source just clicked: switched on, one with voices in it brings the note on consent (once)."""
        self._rec_setting()
        self.recorder.apply_audio()
        if key in VOICE_SOURCES and self.rec_audio_vars[key].get():
            self._voices_tell()

    def _rec_clip_source_changed(self, key):
        """1.57.216: a source of the F8 clip – Discord or the microphone switched on: the note on consent (once)."""
        if key in ("dbd", "other") and self.settings.get("rec_own_clip_pc") is not None and not obsrec.own_wanted(self.settings) and not (
                self.settings.get("rec_own_clip_pc") is True and self.rec_clip_src_vars["dbd"].get() and self.rec_clip_src_vars["other"].get()):
            self.settings.set("rec_own_clip_pc", None)    # FSC-0099: it was said of the choice before: asked again (_rec_source_own)
            self.rec_own_clip_var.set(False)
        self._yt_sound_now()                              # an upload under way must not go on with the old choice
        self._rec_setting()
        if key in VOICE_SOURCES and self.rec_clip_src_vars[key].get():
            self._voices_tell()

    # ---- 1.57.216 (legal review R-03): recordings hold the voices of others – said once, never asked again
    VOICES_WAIT_MS = 5000
    _voices_waiting = False                               # a look is on the clock already
    _voices_obs = False                                   # OBS answered since the start (often only while DBD runs)

    def _voices_due(self) -> bool:
        """Rounds are recorded with voices and the note was not shown yet. Without ``rec_audio`` OBS records what it is
        set to itself (usually the desktop sound and the microphone) – that counts as voices."""
        s = self.settings
        return bool(not s.get("rec_voices_told") and s.get("rec_on") and not obsrec.own_wanted(s)       # (its own note says it)
                    and (not s.get("rec_audio") or any(s.get("rec_audio_" + key) for key in VOICE_SOURCES)))

    def _voices_check(self):
        """After the start: who recorded Discord or the microphone before 1.57.216 keeps the setting and is told once –
        when OBS is connected (1.61.12, user: it stood there although OBS was not running), the window is there to be
        read (not in the notification area) and no other question stands in it."""
        self._voices_waiting = False
        if not self._voices_due():
            return
        self._voices_obs = self._voices_obs or overview.obs_connected(self)
        q = getattr(self, "qt", None)
        if (not self._voices_obs or q is None or not q.isVisible() or q.isMinimized()
                or self._qt_question is not None):
            self._voices_waiting = True
            self.root.after(self.VOICES_WAIT_MS, self._voices_check)
            return
        self._voices_tell()

    def _voices_tell(self):
        if self.settings.get("rec_voices_told"):
            return
        self.settings.set("rec_voices_told", True)
        self._save_soon()
        self._inform(_("Stimmen in der Aufnahme"), VOICES_NOTE(obsrec.own_wanted(self.settings)))

    def _record_early(self, d, **more):
        """1.6: OBS records before the banner names the round."""
        if not (self.settings.get("rec_on") and self.settings.get("rec_early", True)):
            return
        q = self._queue
        f = q.get("found")
        farming = bool(f is not None and f.crossplay_off and not f.custom
                       and self.settings.get("farming_crossplay", True))
        self.recorder.start_early(t=d.get("t") or time.time(), role=(f.role if f else "") or q.get("role") or "",
                                  killer=(f.killer if f else "") or "", farming=farming, **more)

    def _match_loading(self, d):
        """FSC-0102: worker – the loading screen after a found lobby is there: recording from here on, the spawn is in it."""
        self._scene_hold = time.time() + self.SCENE_HOLD_S           # OBS's match scene from the first picture on
        self._record_early(d)

    def _match_back(self):
        """FSC-0102: worker – that loading screen led back to a lobby (somebody left)."""
        self._scene_hold = 0.0
        self.recorder.stop_early()

    def _match_started(self, d):
        """1.6: worker – the loading screen after a found lobby is over."""
        f = self._queue.get("found")
        self._log(_("Ladebildschirm vorbei – das Match beginnt."), "Erkennung")
        self._scene_hold = time.time() + self.SCENE_HOLD_S           # 1.57.119: OBS's match scene from the spawn on
        # the loading time (lobby found → end of the loading screen) for the round the banner opens next; a custom
        # lobby waits as long as its host wants – no loading time there
        t = d.get("t") or time.time()
        load = t - f.t if f is not None and not f.custom else None
        self._match_load = (t, round(load, 1)) if load is not None and 0 < load <= MAX_LOAD_S else None
        self._record_early(d, spawn=True)

    def _rec_pick_folder(self):
        self._qt_file("dir", _("Ordner für die Aufnahmen (z. B. auf der externen Platte)"),
                      str(self.settings.get("rec_folder", "")), self._rec_folder_chosen)

    def _rec_folder_chosen(self, path):
        if not path or not os.path.isdir(path):
            return
        new = recroots.spot(path)
        says = recroots.main_verdict(new, recroots.farming(self.settings))          # FSC-0132
        if says in (recroots.INSIDE, recroots.AROUND):
            self._inform(_("Ordner für Aufnahmen"), _(self.REC_NESTED))
            return
        clips = recroots.farming(self.settings, recroots.CLIP_KEYS)                 # FSC-0133
        beside = recroots.clip_verdict(clips, new, recroots.Spot() if says else recroots.farming(self.settings))
        if beside == recroots.INSIDE:
            self._inform(_("Ordner für Aufnahmen"), _(self.CLIPS_NESTED))
            return
        if beside:                                                                  # their folder is the one in here now
            self._rec_clips_keep(None)
        if self.settings.get("rec_own_told") is True:                               # parts of a recording may be left in the one of before
            self.settings.set(self.REC_WAS[3], recroots.chosen(self.settings, new, self.REC_WAS)[self.REC_WAS[3]][:self.REC_WAS_KEPT])
        self.settings.set("rec_volume", new.volume)
        self.settings.set("rec_rel", new.rel)
        self.settings.set("rec_folder", new.folder)
        if says:                                                                    # the one for farming rounds: they need none of their own now
            self._rec_farming_set(None)
            self._inform(_("Ordner für Aufnahmen"), _("Das war der Ordner für Farming-Runden. Jetzt kommen alle Runden hierher, Farming-Runden "
                                                      "wieder in den Unterordner „Farming“."))
        else:
            self._rec_setting()
        self._log(Told(_("Aufnahmeordner: {path}", path=os.path.abspath(path)), os.path.abspath(path)), "System")

    REC_WAS = ("rec_volume", "rec_rel", "rec_folder", "rec_own_was")                # as recroots.FARMS
    REC_WAS_KEPT = 5

    REC_NESTED = N_("Der Aufnahmeordner und der Ordner für Farming-Runden dürfen nicht ineinander liegen. Wähle einen anderen Ordner.")

    def _rec_pick_farming(self):
        self._qt_file("dir", _("Ordner für Farming-Runden"), str(self.settings.get(recroots.FOLDER) or self.settings.get("rec_folder", "")),
                      self._rec_farming_chosen)

    def _rec_farming_chosen(self, path):
        """FSC-0132: farming rounds from now on into ``path``; the recording folder itself or its subfolder = as without a choice."""
        if not path or not os.path.isdir(path):
            return
        new = recroots.spot(path)
        says = recroots.verdict(new, recroots.normal(self.settings))
        if says in (recroots.INSIDE, recroots.AROUND):
            self._inform(_("Ordner für Farming-Runden"), _(self.REC_NESTED))
            return
        if not says and recroots.clip_verdict(recroots.farming(self.settings, recroots.CLIP_KEYS), recroots.normal(self.settings), new):
            self._inform(_("Ordner für Farming-Runden"), _(self.CLIPS_NESTED))
            return
        self._rec_farming_set(None if says else new)
        if says:
            self._rec_normal_told(_("Ordner für Farming-Runden"), obsrec.FARMING_DIR)
        if not says and fsops.biggest_file(path):
            self._inform(_("Ordner für Farming-Runden"), _("Dieses Laufwerk ist mit FAT32 formatiert. Runden ab 4 GB passen nicht darauf und "
                                                           "bleiben im normalen Aufnahmeordner."))

    def _rec_farming_set(self, new):
        """``new``: a recroots.Spot, None = the subfolder again. What was recorded into the one of before stays there and in the list."""
        for k, v in recroots.chosen(self.settings, new).items():
            self.settings.set(k, v)
        self._rec_setting()
        self._log(_("Ordner für Farming-Runden gewählt.") if new else _("Farming-Runden kommen wieder in den Unterordner."), "System")

    CLIPS_NESTED = N_("Das überschneidet sich mit dem Ordner für Clips: Seine Videos würden doppelt oder falsch gelistet. Wähle einen anderen Ordner.")

    def _rec_pick_clips(self):
        self._qt_file("dir", _("Ordner für Clips"), str(self.settings.get(recroots.CLIP_KEYS[2]) or self.settings.get("rec_folder", "")),
                      self._rec_clips_chosen)

    def _rec_clips_chosen(self, path):
        """FSC-0133: clips from now on into ``path``; the recording folder itself or its Clips/ = as without a choice."""
        if not path or not os.path.isdir(path):
            return
        new = recroots.clip_spot(path)
        says = recroots.clip_verdict(new, recroots.normal(self.settings), recroots.farming(self.settings))
        if says == recroots.INSIDE:
            self._inform(_("Ordner für Clips"), _("Der Ordner überschneidet sich mit dem Aufnahmeordner oder dem Ordner für Farming-Runden. "
                                                  "Wähle einen anderen Ordner."))
            return
        self._rec_clips_set(None if says else new)
        if says:
            self._rec_normal_told(_("Ordner für Clips"), obsrec.CLIPS_DIR)

    def _rec_normal_told(self, title, name):
        """Test round 2.0: the folder picked is the normal one. Without a word it looked as if the choice was not taken."""
        self._inform(title, _("Das ist schon der normale Ort: {path}\n\nFür einen anderen Ort wähle einen Ordner ausserhalb des Aufnahmeordners.",
                              path=os.path.join(str(self.settings.get("rec_folder", "")), name)))

    def _rec_clips_keep(self, new):
        for k, v in recroots.chosen(self.settings, new, recroots.CLIP_KEYS).items():
            self.settings.set(k, v)

    def _rec_clips_set(self, new):
        """``new``: a recroots.Spot, None = the recording folder's again. The clips in the one of before stay there and in the list."""
        self._rec_clips_keep(new)
        self._rec_setting()
        self._log(_("Ordner für Clips gewählt.") if new else _("Clips kommen wieder in den Aufnahmeordner."), "System")

    def _obs_login(self) -> tuple:
        cfg = self._rec_cfg()
        return cfg.port, cfg.password

    @property
    def obs_status_var(self):
        """What is said of the connection to OBS. FSC-0099: a line of its own while Fog Scout records by itself, else the recording's."""
        return self._obs_said_var if obsrec.by_itself(self.recorder) else self.rec_status_var

    def _status_labels(self, obs: bool) -> tuple:
        """The labels a status is shown on. ``obs``: it is about the connection to OBS and nothing else."""
        if not obsrec.by_itself(self.recorder):
            return self.rec_status_label, self.obs_status_label
        return (self.obs_status_label if obs else self.rec_status_label,)

    def _rec_test(self):
        self.obs_status_var.set(_("Verbinde mit OBS …"))
        for label in self._status_labels(True):
            ui.level(label, "")
        self._obs_tested = None
        self._obs_testing = (getattr(self, "_obs_testing", (0,))[0] + 1, self._obs_login())
        self.recorder.configure(self._rec_cfg())
        self.recorder.test(self._obs_testing[0])
        self.recorder.poll()                    # 1.61.12 (user): "nicht erreichbar" stood above the good test for a minute

    # ---- FSC-0100: "OBS einrichten" – the server of OBS switched on, its port and password taken over (obssetup)
    _obs_setup = None                       # the run under way: (obssetup.Setup, port and password when it began, ours was chosen then)

    _obs_setup_at = 0.0

    def obs_setup_click(self):
        """The button: it starts, or cancels what is under way. The second click of a double click is none."""
        if self._obs_own_busy:                              # it is over in a moment
            return
        if self._obs_setup is None:
            self._obs_setup_at = time.monotonic()
            self.obs_setup_start()
        elif time.monotonic() - self._obs_setup_at > 0.8:
            self.obs_setup_cancel()

    @staticmethod
    def _obs_open() -> bool:
        """A window of OBS is there. No list of windows, or not all of it: then it counts as open, and nothing is written."""
        from .capture import top_windows
        try:
            windows = top_windows(strict=True)
        except OSError:
            return True
        return not windows or obsrec.obs_window_open(windows)

    def obs_setup_start(self):
        """The click. What is going on stands in ``obs_setup_var``; nothing here changes before OBS has answered."""
        if self._obs_setup is not None:
            return
        run = obssetup.Setup(self._obs_open, self._obs_answers, obsrec.obs_exe, is_admin, start=self.recorder.open_obs)
        run.said = lambda what: self.events.put(("call", self._obs_setup_said, (run, what)))
        own, typed = self._obs_own_picked(), self._obs_typed()
        self._obs_setup = run, typed, own
        if own:                                                  # from here on: DBD may start before OBS answers
            self.recorder.own_want(True)

        def work():
            end = self._obs_linked(*typed) if own else None      # connected already: nothing of OBS's file is needed
            self.events.put(("call", self._obs_setup_ended, (run, end or run.run())))
        self.obs_setup_var.set("")
        self.obs_setup_btn_var.set(_("Abbrechen"))
        ui.level(self.obs_setup_label, "")
        threading.Thread(target=work, daemon=True, name="obs-setup").start()

    def obs_setup_cancel(self):
        """"Abbrechen". The run ends by itself in a moment (_obs_setup_ended) and says whether the server is on already; until
        then no other one begins."""
        if self._obs_setup is not None and not self._obs_setup[0].cancelled:
            self._obs_setup[0].cancel()
            self.obs_setup_var.set(obssetup.text(obssetup.WAIT))

    def _obs_typed(self) -> tuple:
        """Port and password as they stand in the fields – an emptied port is a change, not the usual one."""
        return self.rec_port_var.get(), self.rec_pw_var.get()

    def obs_setup_page(self):
        """OBS was not found: where to get it."""
        launch.open_url(obssetup.DOWNLOAD)

    @staticmethod
    def _obs_answers(port, password) -> bool:
        """The connection as the recorder makes it, before anything is taken over."""
        client = obsrec.ObsClient(port, password)
        try:
            client.connect().request("GetVersion")
            return True
        except obsrec.ObsError:
            return False
        finally:
            client.close()

    def _obs_setup_said(self, run, what):
        if self._obs_setup is not None and self._obs_setup[0] is run and not run.cancelled:
            self.obs_setup_var.set(obssetup.text(what))

    def _obs_setup_ended(self, run, end):
        (typed, own), self._obs_setup = self._obs_setup[1:], None       # the choice of the click, not one made since
        why = obssetup.CANCELLED if run.cancelled else end.why      # cancelled when it was just done: the click counts
        if why == obssetup.DONE and self._obs_typed() != typed:
            why = obssetup.TYPED
        said, stored = obssetup.text(why, end.written), True
        if why == obssetup.DONE:
            stored = self._obs_login_take(end.port, end.password)
            if not stored:
                said += " " + _("OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht "
                                "verfügbar, darum wird es nicht gespeichert.")
        self.obs_setup_var.set(said)
        self.obs_setup_btn_var.set(_("OBS einrichten"))
        level = {obssetup.DONE: "ok" if stored else "warn", obssetup.CANCELLED: ""}.get(why, "warn")
        ui.level(self.obs_setup_label, level)
        self._log(said, "Fehler" if level == "warn" else "System")
        if why == obssetup.DONE:
            self._rec_test()                                    # the line of the connection says it too
            if own:
                self._obs_own_said(obsown.WORKING)
                self.recorder.own_make()
            elif self._obs_own_used:
                self.obs_own_back()
        elif own:
            self.recorder.own_want(False)

    # ---- FSC-0100: Fog Scout's own profile and scene collection in OBS (obsown, Recorder.own_make)
    obs_own_var = None
    _obs_own_busy = False                   # they are being made
    _obs_own_used = False                   # the user chose them and has not taken that back (obsown.State.wanted)

    def _obs_own_picked(self) -> bool:
        return self.obs_own_var is not None and self.obs_own_var.get() == self._obs_owns["own"]

    def _obs_linked(self, port, password):
        """The end of a set-up that is not needed: what stands in the fields works. None: it does not."""
        if port.isdigit() and self._obs_answers(int(port), password):
            return obssetup.End(obssetup.DONE, False, int(port), password)
        return None

    def obs_own_back(self):
        """"Zurück zu meiner OBS-Einrichtung": at once, or as soon as OBS is free. It counts more than a set-up still under way."""
        self.obs_setup_cancel()
        self.recorder.own_back()

    def _obs_own_said(self, what, wanted=None):
        """How it stands (obsown.TEXTS), "" = as without ours. The choice shows what counts – when OBS was not reached it stays for
        the next click –, the way back is there as long as ours is chosen."""
        said, self._obs_own_busy = obsown.text(what), what == obsown.WORKING
        if wanted is not None:
            self._obs_own_used = wanted
        if not self._obs_own_busy:
            own = self._obs_own_used or what in ("", obsown.AWAY) and self._obs_own_picked()
            self.obs_own_var.set(self._obs_owns["own" if own else "keep"])
        if self._obs_own_used:
            self.obs_back_btn.pack(side="left")
        else:
            self.obs_back_btn.pack_forget()
        level = "" if self._obs_own_busy or not what else "ok" if what in obsown.GOOD else "warn"
        if said and said != self.obs_own_state_var.get():
            self._log(said, "Fehler" if level == "warn" else "System")
        self.obs_own_state_var.set(said)
        ui.level(self.obs_own_label, level)

    # ---- FSC-0100: the trial recording at the end of the guided set-up (obstrial, Recorder.trial)
    _obs_trial_busy = False
    _obs_trial_good = None                  # what it went well with (_obs_trial_of)

    def _obs_trial_of(self) -> tuple:
        """What a trial is about: when it changes, the one before says nothing any more."""
        s, own = self.settings, self.recorder.own.state
        return (*self._obs_login(), *(s.get("rec_" + k) for k in ("volume", "rel", "folder", "audio", "audio_discord", "audio_mic")),
                own.wanted, own.profile)

    def obs_trial_click(self):
        if self._obs_trial_busy:
            return
        first = obstrial.ROUND if self._hist is not None else obstrial.WAIT if self._obs_own_busy or self._obs_setup is not None else (
            obstrial.FIRST if self._obs_own_picked() and not self.recorder.own.state.wanted else "")
        if first:
            self.obs_trial_var.set(obstrial.text(first))
            return
        self._obs_trial_said(obstrial.RUNS)
        self._obs_trial_asked = self._obs_trial_of()
        self.recorder.configure(self._rec_cfg())
        self.recorder.trial(self._obs_trial_voices)

    def _obs_trial_said(self, what, **more):
        self._obs_trial_busy = what in obstrial.UNDER_WAY
        if what == obstrial.VOICES:                         # the next click says that they may be heard
            self._obs_trial_voices = more.get("names") or ()
        said = obstrial.text(what, **more)
        if not self._obs_trial_busy:
            self._log(said, "System" if what in obstrial.GOOD else "Fehler")
            self._obs_trial_good = self._obs_trial_asked if what in obstrial.GOOD else None
            if what in obstrial.GOOD:                       # who recorded was connected
                self._obs_tested = self._obs_trial_asked[:2]
        self.obs_trial_var.set(said)

    _obs_trial_asked = None
    _obs_trial_voices = ()                  # the user's own sources they were told of

    def _obs_login_take(self, port: int, password: str) -> bool:
        """Port and password of OBS into the fields and the settings – both or none: encrypted first. False: Windows cannot
        encrypt; they count until the program ends, and what is stored stays."""
        try:
            stored = spotify.protect(password)
        except spotify.CannotProtect:
            stored = None
        self._rec_pw_loaded, self._rec_port_unsaved = password, port if stored is None else None
        if stored is not None:
            self._rec_pw_unreadable = False
            self.settings.set("rec_password", stored)
        self._rec_hold = True
        try:
            self.rec_pw_var.set(password)
            self.rec_port_var.set(str(port))
        finally:
            self._rec_hold = False
        self._rec_setting()
        return stored is not None

    def _rec_event(self, kind, d):
        """Recorder thread -> UI: status (text, ok) | started | saved | deleted."""
        if kind == "status":
            self._rec_source_seen()                 # first: what this says is of the one that records now
            obs = bool(d.get("obs"))
            (self.obs_status_var if obs else self.rec_status_var).set(d.get("text", ""))
            level = rec_status_level(d.get("text", ""), d.get("ok", True), d.get("err", False))
            for label in self._status_labels(obs):
                ui.level(label, level)
            if not d.get("ok", True):
                self._log(Told(_("Aufnahme: {text}", text=d.get("text", "")), *d.get("names", ())), "Fehler")
                self._rec_said = (d.get("text", ""), time.monotonic())
        elif kind == "tested":                  # 1.57.173: "Verbindung testen" itself, for the window "Einrichten"
            number, login = getattr(self, "_obs_testing", (0, None))
            if d.get("number") == number:
                self._obs_tested = login
        elif kind == "warn":                    # 1.4.1: OBS/drive missing when DBD starts, a broken file
            # 1.57.149 (the user's log: every warning twice in the same millisecond): the recorder sends a warning
            # as its status too, and the status above has just logged it – the warning adds the toast only
            said = getattr(self, "_rec_said", None)
            if not (said and said[0] == d.get("text", "") and time.monotonic() - said[1] < 2.0):
                self._log(Told(_("Aufnahme: {text}", text=d.get("text", "")), *d.get("names", ())), "Fehler")
            if d.get("front"):                  # 1.57.175: no round runs and the next one would not be recorded
                self._notify(_("Aufnahme"), d.get("text", ""), force=True)
            elif not (self.game is not None and not self.simulate and is_game_window(foreground_root())):
                self._note(_("Aufnahme"), d.get("text", ""))
        elif kind == "lost":                    # 1.57.175: the round is over and was not recorded (the status logged it)
            if not d.get("quiet"):
                self._notify(_("Runde nicht aufgenommen"), d.get("text", ""), force=True)
        elif kind == "saved":
            self._log(Told(_("Aufnahme gespeichert: {file}", file=d.get("file", "")), d.get("file")), "System")
            self._rec_dirty = True
        elif kind == "asked":                   # FSC-0132: Recorder.ask_there
            d["then"]()
        elif kind == "others":                  # FSC-0132: the other folders were looked at
            if d.get("empty") or d.get("bare"):  # one of before without a recording, or a clip: its drive need not be woken any more
                for places, keys in ((d.get("empty"), recroots.FARMS), (d.get("bare"), recroots.CLIP_KEYS)):
                    for k, v in recroots.without(self.settings, places, keys).items() if places else ():
                        self.settings.set(k, v)
                self._save_soon()
                self.recorder.configure(self._rec_cfg())
            self._rec_dirty = True
        elif kind == "deleted":
            if d.get("manual"):                 # 1.5: from the tab
                self._log(Told(_("Aufnahme gelöscht: {file}", file=(d.get("files") or [""])[0]), *(d.get("files") or ())), "System")
            elif d.get("farming"):              # 1.8.23: farming recordings past their days
                self._log(_("Alte Farming-Aufnahmen gelöscht (älter als {days} Tage): {n}", days=d.get("days", 0),
                            n=len(d.get("files") or [])), "System")
            else:
                self._log(_("Aufnahmen gelöscht (Platz): {n}", n=len(d.get("files") or [])), "System")
            self._rec_dirty = True
        elif kind == "clip":                    # 1.6: F8 instant clip
            if d.get("quiet"):
                self._log(_(CLIP_QUIET_OWN if d.get("own") else CLIP_QUIET), "System")
            kept = Told(_("Der ganze Puffer ist behalten: {file}", file=d["kept"]), d["kept"]) if d.get("kept") else ""      # FSC-0099
            if kept:
                self._log(kept, "Fehler")
            if d.get("ok") and d.get("whole"):  # not cut: the whole buffer is kept – never uploaded by itself
                self._log(Told(_("Sofort-Clip nicht geschnitten – der ganze Puffer ist behalten: {file}", file=d.get("file", "")), d.get("file")),
                          "Fehler")
                if self.settings.get("youtube_on", False) and self._yt_ready():
                    self._log(_("YouTube: ein ganzer Puffer geht nicht von selbst hoch, nur von Hand."), "System")
                self._rec_dirty = True
                self._clip_toast(_("Clip nicht geschnitten"), _("Der ganze Puffer ist behalten: {file}", file=d.get("file", "")),
                                 5)
                self._rec_card_clip_saved(d.get("file", ""))
            elif d.get("ok"):
                self._log(Told(_("Sofort-Clip gespeichert ({n} s): {file}", n=d.get("seconds", 0), file=d.get("file", "")), d.get("file")),
                          "System")
                self._rec_dirty = True
                quiet = d.get("quiet") is True
                self._clip_toast(_("Clip gespeichert"), " ".join(filter(None, (_(CLIP_QUIET_OWN if d.get("own") else CLIP_QUIET), kept))) if quiet
                                 else _("{n} s · im Tab Aufnahmen → Clips", n=d.get("seconds", 0)), *([8] if quiet else []))
                self._rec_card_clip_saved(d.get("file", ""))                                    # 1.15
                if quiet and self._yt_takes_clips():           # FSC-0076: what it plays is not what was wanted
                    self._log(_("YouTube: ein stummer Sofort-Clip geht nicht von selbst hoch, nur von Hand."), "System")
                elif not quiet:
                    self._yt_auto_clip(d.get("path") or d.get("file", ""), d.get("label", ""), d.get("role", ""), d.get("killer", ""),
                                       float(d.get("source") or 0.0) or time.time(), float(d.get("seconds") or 0),   # 1.10
                                       source=float(d.get("source") or 0.0), mix=d.get("mix") is True, key=d.get("key"))
            else:
                self._log(_("Kein Sofort-Clip: {why}", why=d.get("why", "")), "Fehler")
                self._clip_toast(_("Kein Clip"), d.get("why", ""), 5)
        elif kind == "changed":                 # 1.5: keep / delete done by the recorder thread
            self._rec_changed(d)
        elif kind == "marked":                  # 1.4.2: F8
            if d.get("pos") is None:
                self._log(_("Keine Aufnahme läuft – keine Clip-Marke gesetzt."), "System")
            else:
                self._log(_("Clip-Marke {n} bei {pos} gesetzt.", n=d.get("n", 1), pos=fmt_duration(d["pos"])), "System")
                self.root.bell()
                self._rec_card_mark(d.get("n", 1), d["pos"])
        elif kind == "started":                 # 1.15: the card follows at once (manual: by button/hotkey)
            if d.get("manual") and not self.recorder.active_round_named():
                self._log(_("Aufnahme von Hand gestartet."), "System")
            self._rec_card_poll_now()
            self._rec_card_render()
        elif kind == "paused":                  # 1.15
            self._rec_paused = bool(d.get("on"))
            self._log(_("Aufnahme pausiert.") if self._rec_paused else _("Aufnahme läuft weiter."), "System")
            self._rec_card_poll_now()
            self._rec_card_render()
        elif kind == "obs_status":              # 1.15: the recording card's live state
            self._rec_card_state(d)
        elif kind == "obs_quality":             # 1.29: "In OBS einstellen" / "Zurücksetzen"
            self._rec_quality_event(d)
        elif kind == "opened":                  # 1.65 (the user's test round): OBS opened by itself – say so, and in what profile
            words = (obsown.text(obsown.STAYS) if d.get("ours") else "", _("Deine Runden werden aufgenommen."), d.get("problem", ""))
            self._note(_("Fog Scout hat OBS geöffnet"), " ".join(w for w in words if w), over_game=True)
        elif kind == "obs_own":                 # FSC-0100
            self._obs_own_said(d.get("what", ""), d.get("wanted", False))
        elif kind == "obs_trial":               # … its trial recording
            self._obs_trial_said(**d)
        elif kind == "unindexed":               # "Aufnahmen nachtragen …": what the folder holds beside the index
            self._rec_unindexed(d)

    def record_toggle(self):
        """1.15: hotkey / card button – start an OBS recording by hand, or stop the one on air (a round's too)."""
        if self.recorder.recording:
            self.recorder.record_stop()
            self._clip_toast(_("Aufnahme wird beendet …"), _("Die Datei erscheint im Tab Aufnahmen"), 4)
            return
        if self._minimal():                     # it starts none
            return
        if not (self.settings.get("rec_folder") or self.settings.get("rec_on")):
            self._log(_("Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen."), "Fehler")
            self._clip_toast(_("Keine Aufnahme"), _("Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen."), 5)
            return
        hist = self._hist or {}
        self.recorder.record_start(t=hist.get("t"), label=hist.get("map", ""), map_id=hist.get("map_id", ""),
                                   role=hist.get("role", ""), killer=hist.get("killer", ""),
                                   farming=bool(hist.get("farming")), source=float(hist.get("t") or 0.0))
        self._clip_toast(_("Aufnahme gestartet"), _("Stoppen mit demselben Hotkey oder im Tab Aufnahmen"), 4)

    def record_pause_toggle(self):
        """1.15: hotkey / card button – pause the recording on air, or let it go on."""
        if not self.recorder.recording:
            self._log(_("Keine Aufnahme läuft."), "System")
            return
        if not obsrec.able(self.recorder, obsrec.PAUSE):         # FSC-0099: the key says it, there is no button then
            self._log(_("Diese Aufnahme lässt sich nicht pausieren."), "System")
            self._clip_toast(_("Diese Aufnahme lässt sich nicht pausieren."), "", 3)
            return
        on = not bool(getattr(self, "_rec_paused", False))
        self.recorder.record_pause(on)
        self._clip_toast(_("Aufnahme pausiert") if on else _("Aufnahme läuft weiter"), "", 3)

    def mark_clip(self):
        """1.4.2: hotkey (F8) – note this moment in the running OBS recording; the clip editor jumps to it.
        1.6: and (setting rec_instant) save the last seconds of OBS's replay buffer as a clip right away."""
        if self._minimal():
            return
        instant = bool(self.settings.get("rec_on") and self.settings.get("rec_instant", True))
        if self.recorder.recording:
            self.recorder.mark()
        elif not instant:
            self._log(_("Keine Aufnahme läuft – keine Clip-Marke gesetzt."), "System")
            return
        if instant:
            self._clip_toast(_("Clip wird gespeichert …"),
                             (_("Die letzten {n} s", n=int(self.settings.get("rec_clip_s", 30)))
                              if obsrec.by_itself(self.recorder) else
                              _("Die letzten {n} s aus dem Puffer von OBS", n=int(self.settings.get("rec_clip_s", 30)))),
                             6)
            hist = self._hist or {}
            self.recorder.instant_clip(label=hist.get("map", ""), role=hist.get("role", ""),
                                       killer=hist.get("killer", ""), map_id=hist.get("map_id", ""),   # 1.8.13
                                       farming=bool(hist.get("farming")), source=float(hist.get("t") or 0.0))

    def _clip_toast(self, title, text, seconds=3):
        """1.8.13 (user: "eine kleine Benachrichtigung, wenn ich mit F8 einen Clip mache"): the own notification
        window bottom right – also while DBD is in front (that is when F8 is pressed); no sound."""
        if self.settings.get("rec_clip_notify", True):
            self.toast.show(title, text, seconds)

    def _reveal_rec(self, card="st.more.rec"):
        """Overview tile "Aufnahmen" → Settings, tab "Aufnahmen", the card "Aufnahmen" lit up; or
        ``card``: the one "OBS-Verbindung" on the tab "Verbindungen"."""
        self.qt.show_page("settings")
        self._qt_refresh(force=True)
        self.qt.reveal("settings", card)

    # ---------------------------------------------------------- tray and autostart
    def _tray_start(self):
        if not self.tray.active and not self.tray.start():
            self._log(_("Symbol im Infobereich nicht verfügbar ({error}) – Minimieren wie gewohnt.",
                        error=self.tray.error), "Fehler")

    def _user_state(self):
        """What the player reads about Fog Scout now (status.user_state): the tray's dot and – since 1.24 – the
        foot of the window's navigation."""
        m = self.catalog.maps.get(self.current[0]) if self.current else None
        return status.user_state(self._worker_status, problem=self._worker_problem,
                                 auto_detect=bool(self.settings.get("auto_detect", True)),
                                 game_found=self.game is not None, simulate=bool(self.simulate),
                                 has_map=self.overlay.has_map(), map_label=m.shown_label(self.current[1]) if m else "",
                                 visible_wanted=self.user_visible,
                                 hidden_after_match=self.hidden_after_match or self.round_over, menu_paused=self.menu_paused)

    def _tray_tick(self):
        """1.3.6: the tray icon shows the state by a coloured dot (like the overview's status dot)."""
        if not self.tray.active:
            return
        st = self._user_state()
        u = self._unsure
        self.tray.set_status(status.tray_dot(st, bool(u and u.get("shown")),
                                             self.game is not None or bool(self.simulate)),
                             rec=self.recorder.recording)

    SCENE_HOLD_S = 90.0              # after the spawn the match scene stays until the banner opened the round

    def _scene_state(self, now: float) -> str:
        """1.57.119: "match" while a round is open (or just after the loading screen ended), else "lobby"."""
        if self._hist is not None or now < getattr(self, "_scene_hold", 0.0):
            return "match"
        return "lobby"

    def _scene_tick(self):
        """1.57.119: tell the recorder when the game went from lobby/menus to a match or back (only a change, only
        with the tick set and DBD running) – it switches OBS's scene (obsrec.Recorder._scene)."""
        if not self.settings.get("rec_scenes", False) or self.game is None or self.simulate or obsrec.by_itself(self.recorder):
            self._scene_sent = None
            return
        state = self._scene_state(time.time())
        if state != getattr(self, "_scene_sent", None):
            self._scene_sent = state
            self.recorder.scene(state)

    def _rec_tick(self):
        """1.4.1: the recorder learns whether DBD runs (replay buffer, checks); the overlay shows a REC dot."""
        self.recorder.set_game(self.game is not None and not self.simulate)
        self._rec_source_seen()
        self._mics_look()
        self._rec_tab_tick()
        # 1.8.31 (user: "das Rekord-Zeichen finde ich nicht mehr"): it shows only while OBS records a round – with
        # recordings switched on, "Overlay testen" shows it too, so one sees where it sits
        sample = bool(getattr(self, "_forced", False)) and bool(self.settings.get("rec_on", False))
        self.overlay.set_rec(self.recorder.recording or sample)
        try:
            self._overlay_feed()
        except Exception:
            log.debug("Overlay-Bild für OBS", exc_info=True)

    # 1.8.89: the elements that go into the picture OBS shows, with the worker's rect of each (None = hidden).
    # Not the input card: it changes 30 times a second (a PNG each time) and the editor adds it from its own track.
    OVERLAY_FEED = (("map", "overlay", "overlay_rect"), ("text", "info_win", "info_rect"), ("hud", "hud", "hud_rect"),
                    ("today", "today_win", "today_rect"), ("music", "media_win", "media_rect"),
                    ("loadouts", "loadouts_win", "loadouts_rect"),                              # 1.57.178
                    ("charts", "charts_win", "charts_rect"),                                    # 1.57.73
                    ("timers", "timers_win", "timers_rect"),                                    # 1.57.116
                    ("duel", "duel_win", "duel_rect"))                                          # 1.57.125

    def _overlay_feed(self):
        """1.8.89 (user: "nur das DBD-Fenster aufnehmen und das Overlay im Spiel"): the visible elements – their
        pictures and places – go to the obsoverlay.Writer, which composes them into cache/obs-overlay.png for OBS's
        image source; the recorder then moves that source over their place. Only with recordings, the window
        capture and the tick on and DBD there; otherwise a transparent picture once."""
        want = (bool(self.settings.get("rec_on", False)) and bool(self.settings.get("rec_window", False))
                and bool(self.settings.get("rec_overlay", False)) and self.game is not None
                and not obsrec.by_itself(self.recorder)
                and not self._stage_live())        # 1.57.160: in its own window the overlay is not over the game
        writer = getattr(self, "_overlay_writer", None)
        if not want:
            if writer is not None:
                writer.submit([], (0, 0), None)
            return
        if writer is None:
            writer = self._overlay_writer = obsoverlay.Writer(obsoverlay.path(self.data_dir), self.recorder.set_overlay)
            writer.start()
        gx, gy = self._game_rect()[:2]
        elements, key = [], []
        left_out = set(self.settings.get("rec_overlay_off") or ())                               # 1.57.178
        lines_only = not self.settings["overlay"].get("show_map", True)     # the map's window then holds the lines
        for name, attr, rect_attr in self.OVERLAY_FEED:
            if ("text" if name == "map" and lines_only else name) in left_out:
                continue
            win, rect = getattr(self, attr, None), getattr(self.worker, rect_attr, None)
            if win is None or rect is None or not getattr(win, "shown", False) or not hasattr(win, "picture"):
                continue
            pic = win.picture()
            if pic is None:
                continue
            op = float(getattr(win, "opacity", 1.0)) * float(getattr(win, "fade", 1.0))
            elements.append((pic, (rect[0], rect[1]), op))
            key.append((name, int(rect[0]), int(rect[1]), id(pic), round(op, 3)))
        writer.submit(elements, (gx, gy), tuple(key) or None)

    def _tray_flag_changed(self):
        on = bool(self.tray_var.get())
        self.settings.set("tray", on)
        self._save_soon()
        if on and IS_WIN:
            self._tray_start()
        elif not on:
            self.tray.stop()

    def _setup_then_read_autostart(self):
        """Thread: create/renew icon and shortcuts if needed and the start with Windows unless it was switched off,
        then read the autostart state for the settings tab. 1.57.196: no administrator rights needed – with them
        (a task of before started this copy) the old tasks are replaced (autostart.ensure)."""
        # 1.57.174 (audit): tools/bench*.py and screenshots.py start the program in a throw-away folder – the real
        # shortcuts pointed there after. 1.57.196: nor with a data folder of its own (tests) or an unpacked .exe
        # nor while the settings cannot be read: "autostart" is then the default and not what the user chose
        if self.simulate or os.environ.get("DBDMS_DATA_DIR") or (frozen() and not installed()) or _locked(self.settings):
            self._read_autostart()
            return
        if IS_WIN:
            try:
                res = autostart.ensure(self.root_dir, self.settings.get("setup_version"),
                                       self.settings.get("setup_root"), is_admin())
            except Exception as e:
                res = (False, f"{type(e).__name__}: {e}")
            if res is not None:
                self.events.put(("setup_done", res[0], res[1]))
            try:
                autostart.repair_pins(self.root_dir)            # after ensure: it may just have removed an old task
            except Exception:
                pass                                            # the other shortcuts start it all the same
            try:
                auto = autostart.ensure_autostart(self.root_dir, self.settings.get("autostart", True),
                                                  renew=bool(res and res[0]))
            except Exception as e:
                auto = (False, f"{type(e).__name__}: {e}")
            if auto is not None:
                self.events.put(("status_log", _(
                    "Startet ab jetzt mit Windows im Infobereich (abschaltbar unter "
                    "Einstellungen → Allgemein).") if auto[0] else _("Autostart mit Windows fehlgeschlagen: {error}", error=auto[1])))
        self._read_autostart()

    def _setup_done(self, ok, msg):
        if ok:
            self.settings.set("setup_version", autostart.SETUP_VERSION)
            self.settings.set("setup_root", os.path.abspath(autostart.app_root(self.root_dir)))
            self._save_soon()
            self._log(_("Verknüpfungen eingerichtet – Fog Scout startet ohne Administratorrechte."), "System")
        else:
            self._log(_("Einrichtung der Verknüpfung fehlgeschlagen: {error}", error=msg), "Fehler")

    def _read_autostart(self):
        """Runs in a thread: does Fog Scout start with Windows?"""
        if not IS_WIN:
            self.events.put(("autostart", None, False, _("Nur unter Windows.")))
            return
        self.events.put(("autostart", autostart.autostart_on(), True, ""))

    def _autostart_state(self, exists, can_change, info):
        info = home_masked(info)
        self.autostart_var.set(bool(exists))
        self.autostart_cb.state(["!disabled"] if can_change else ["disabled"])
        self.autostart_info.set(info)

    def _autostart_changed(self):
        on = bool(self.autostart_var.get())
        self.settings.set("autostart", on)         # switched off stays off (else it is set up again at start)
        self._save_soon()
        self.autostart_cb.state(["disabled"])
        self.autostart_info.set(_("Wird eingerichtet …"))
        root_dir = self.root_dir

        def work():
            ok, out = autostart.set_autostart(root_dir, on)
            if ok:
                msg = (_("Startet ab jetzt mit Windows im Infobereich.") if on
                       else _("Startet nicht mehr mit Windows."))
            else:
                msg = _("Fehlgeschlagen: {error}", error=out)
            self.events.put(("autostart", on if ok else not on, True, msg))
            self.events.put(("status_log", msg))
        threading.Thread(target=work, daemon=True, name="autostart").start()

    # ---------------------------------------------------------- updates (done by start.bat)
    def check_update(self, quiet: bool = False):
        """Button: ask GitHub (git fetch) whether there is something new – only on this click. 1.33: the installed
        program asks for the latest release instead (relupdate.check); ``quiet`` = the look after the start (only
        an available update is logged)."""
        from . import update
        if getattr(self, "_release_busy", False):  # 1.33.1 (audit M-1): a download is running – no second look now
            return
        if getattr(self, "_upd_checking", False):  # 1.57.174: one look at a time (the palette, the look after the start)
            return
        if quiet and not self.settings.get("auto_update", True):     # switched off since the start
            return
        self._upd_checking = True
        self.upd_btn.state(["disabled"])
        self.upd_apply_btn.pack_forget()
        self.upd_status.set(_("Suche nach Updates …"))

        def work():
            try:
                if frozen():
                    from . import relupdate
                    # FSC-0049: the look after the start is one request, a click keeps relupdate's own tries
                    res = relupdate.check(self.root_dir, retry=False) if quiet else relupdate.check(self.root_dir)
                else:
                    res = tuple(update.check(self.root_dir)) + (None,)
            except Exception as e:
                res = ("error", f"{type(e).__name__}: {e}", False, None)
            self.events.put(("upd_check",) + tuple(res) + (quiet,))
        threading.Thread(target=work, daemon=True, name="update-check").start()

    def _update_checked(self, state, msg, can_apply, release=None, quiet=False):
        msg = home_masked(msg)
        self._upd_checking = False
        self.upd_btn.state(["!disabled"])
        self.upd_status.set(msg)
        self._release = release
        if not quiet or state == "available":
            self._log(msg.splitlines()[0] if msg else "", "System")
        if state == "available" and can_apply:
            self.upd_apply_btn.pack(side="left", padx=6)
            if quiet and release is not None:     # 1.57.180: found by the look after the start – pop-up or by itself
                self._upd_new = release
                self._update_due()
        elif quiet and state == "error":          # 1.57.181: right after the logon the network may not be there yet
            if self._upd_retry < len(self.RELEASE_RETRY_MS):
                self.root.after(self.RELEASE_RETRY_MS[self._upd_retry], lambda: self.check_update(quiet=True))
                self._upd_retry += 1
            else:
                self._log(msg.splitlines()[0] if msg else "", "System")

    # 1.57.180 (Saru: "falls es ein neues Update gibt … beim Öffnen automatisch installiert oder ein Pop-up"): what
    # the look after the start found waits here for a quiet moment. ``_upd_new`` = the release to offer or fetch,
    # ``_upd_agreed`` = (release, by itself?) while its setup downloads, ``_upd_setup`` = (path, sha256) once it is here
    _upd_new = _upd_agreed = _upd_setup = _upd_job = None
    _upd_held = _upd_told = False
    _upd_win = None                               # splash.UpdateWindow after the click, the big window hidden behind it
    _upd_retry = 0                                # looks after the start that failed so far
    # 1.57.188 (Saru: "dies sollte direkt beim Aufstarten passieren"): set to install by itself, the look runs while
    # the program loads – (event set once it is done, [its result], when it began); ``_upd_first`` = the big window
    # was not shown because of it, ``_upd_own`` = the update window came up without a click
    _upd_look = None
    _upd_first = _upd_own = False
    # 1.57.201: (restart.SetupStart, what holds its file) while Windows asks for administrator rights; ``_upd_asked`` =
    # it came from the pop-up or by itself, so the answer is said there too
    _upd_start = None
    _upd_asked = False
    SETUP_POLL_MS = 250
    UPDATE_START_WAIT_S = 2.5                     # from the look's begin: longer than this the start does not wait
    UPDATE_WAIT_MS = 15000
    UPDATE_NOTE_S = 120                           # the note with the progress, from its last change on

    def _update_mode(self) -> str:
        """"ask" (pop-up) | "auto" (installs by itself) | "off" (no look after the start)."""
        if not self.settings.get("auto_update", True):
            return "off"
        return "auto" if self.settings.get("update_auto") is True else "ask"

    def _update_mode_changed(self):
        mode = next((k for k, lbl in self._update_modes if lbl == self.update_mode_var.get()), "ask")
        self.settings.set("auto_update", mode != "off")
        self.settings.set("update_auto", mode == "auto")
        self.update_var.set(mode != "off")
        self.settings.save()

    def _update_quiet(self) -> bool:
        """Nothing the pop-up or the restart would interrupt: no DBD, round, recording or clip being saved, no editor
        or dialog open, no other question waiting, nothing over the page."""
        self._game_rect()                         # looks for the DBD window (at most once a second)
        self._clip_windows_prune()
        return not (self.game is not None or self._update_blocked() or self._clip_windows or self._qt_dialogs
                    or self._qt_question is not None or getattr(self, "_release_busy", False) or self._over_page())

    def _over_page(self) -> bool:
        """The setup, the introduction, "Was ist neu" or the match data's guide is on display: a question that comes by itself waits."""
        q = getattr(self, "qt", None)
        return q is not None and q.isVisible() and (bool(q._setup_on) or q._covered())

    def _update_wait(self):
        if self._upd_job is None:
            self._upd_job = self.root.after(self.UPDATE_WAIT_MS, self._update_due)

    def _update_due(self):
        """The next step of a found update, in a quiet moment – else looked at again every UPDATE_WAIT_MS."""
        if self._upd_job is not None:
            self.root.after_cancel(self._upd_job)
            self._upd_job = None
        mode = self._update_mode()
        if self._upd_setup is not None and self._upd_agreed[1] and mode != "auto":   # switched off while it loaded
            self._upd_new, self._upd_agreed, self._upd_setup = self._upd_agreed[0], None, None
        if self._upd_setup is None and (self._upd_new is None or mode == "off"):
            self._upd_new = None
            return
        if not self._update_quiet():
            self._upd_held = True
            if self._upd_setup is not None:       # DBD was started meanwhile
                self._update_say(_("Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind."), seconds=8)
            self._update_wait()
            return
        if self._upd_held:                        # quiet again: only when it stays so (DBD restarts, the next question)
            self._upd_held = False
            self._update_wait()
            return
        if self._upd_setup is not None:
            self._update_install()
        elif mode == "auto" and self.settings.get("update_tried") != self._upd_new.build:
            self._update_fetch(True)
        else:
            self._update_popup()

    def _update_fetch(self, by_itself: bool):
        rel, self._upd_new = self._upd_new, None
        self._release, self._upd_agreed = rel, (rel, by_itself)
        # 1.57.181 (Saru: "wenn man install klickt sieht es so aus als würde nichts passieren"): the progress stood on
        # the settings page only – now a small window shows the steps instead of the big one (by itself: only a note,
        # but at the start, before the big window was there, the small one too)
        if by_itself and not self._upd_first:
            self.toast.show(_("Updates"), _("Lade Update …"), self.UPDATE_NOTE_S)
        else:
            self._upd_own = by_itself
            self._update_window(rel.version)
        self._release_download()

    def _update_window(self, version: str):
        from .splash import UpdateWindow
        if self._upd_win is not None:
            self._upd_win.close()
        w = self._upd_win = UpdateWindow(version, bool(self.settings.get("dark_mode", True)),
                                         float(self.settings.get("ui_zoom", 1.0)), self._update_window_closed,
                                         self._update_again)
        w.say(_("Lade Update …"), 0, 0)
        w.move(self.qt.frameGeometry().center() - w.rect().center())
        w.show()
        w.raise_()
        w.activateWindow()
        self.qt.hide()

    def _update_window_closed(self):
        """X or "Schliessen": the big window again; what still runs is said in a note from here on."""
        w, self._upd_win = self._upd_win, None
        if self._quitting or self.qt is None:
            return
        self.qt.show()                            # as it was, also maximised
        self.qt.raise_()
        self.qt.activateWindow()
        if w is not None and not w.failed:
            self.toast.show(_("Updates"), w.text, self.UPDATE_NOTE_S)

    def _update_again(self):
        """FSC-0119: "Erneut versuchen" in the update's window. A setup that is here and still ours is only started
        again (Windows was answered with "Nein"), else it is fetched again; both check it as the first time."""
        from . import relupdate, restart
        rel = self._release
        if rel is None or getattr(self, "_release_busy", False) or self._upd_start is not None:
            return
        self._upd_agreed = (rel, False)
        folder = os.path.join(self.data_dir, relupdate.UPDATE_DIR)
        path = os.path.join(folder, rel.setup_name)
        if rel.sha256 and restart.setup_still_ours(path, rel.sha256, folder):
            self._upd_setup = (path, rel.sha256)
            self._update_say("", 1)
            self._update_due()
        else:
            self._release_download()

    def _update_say(self, text: str, step=None, percent=None, seconds=None, amount=None, head=""):
        """How the update stands: in its window, else in the note that is on the screen."""
        if self._upd_win is not None:
            self._upd_win.say(text, step, percent, amount, head)
        else:
            self.toast.say(_("Updates"), text, seconds or self.UPDATE_NOTE_S)

    def _update_stopped(self, text: str):
        if self._upd_win is not None and not self._upd_own:
            self._upd_win.fail(text)
        else:
            if self._upd_win is not None:         # 1.57.188: nobody asked for it – the program comes up, the note says why
                self._upd_win.failed = True
                self._upd_win.close()
            self.toast.show(_("Updates"), text, 15, kind="err")

    def _update_install(self):
        (path, sha256), (rel, by_itself) = self._upd_setup, self._upd_agreed
        self._upd_setup = self._upd_agreed = None
        if by_itself:
            # the setup starts Fog Scout again even when it did not finish: without this note, kept on disk, a setup
            # that fails would be started again and again
            self.settings.set("update_tried", rel.build)
            if not self.settings.save():
                self._upd_new = rel
                self._update_popup()
                return
        if self._upd_win is not None:
            self._upd_win.say(_("Fog Scout schliesst sich gleich. Danach zeigt das Setup den Fortschritt und startet "
                                "Fog Scout neu."), 2)
        else:
            self.toast.show(_("Updates"), _("Programm schliesst sich und installiert das Update …"), self.UPDATE_NOTE_S)
        shown = self._upd_win or self.toast.win
        if shown is not None:
            shown.repaint()                       # now: copying and checking the setup holds the window for seconds
        self._release_install(path, sha256)
        if self._upd_start is not None:           # 1.57.201: Windows asks – _release_wait says it when declined
            self._upd_asked = True
            if self._upd_win is not None:
                self._update_say(_("Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter."), 2,
                                 head=_("Warten auf deine Zustimmung"))
            else:
                self._update_say(self.upd_status.get(), 2)
        elif not self._quitting:                  # not started: why
            self._update_stopped(self.upd_status.get())

    def _update_popup(self):
        """"Version X is here" with Installieren / Später – one click fetches, checks and installs. In the
        notification area only a note; the pop-up follows once the window is opened."""
        from . import relupdate
        rel = self._upd_new
        q = getattr(self, "qt", None)
        if q is None or not q.isVisible() or q.isMinimized():
            if not self._upd_told:
                self._upd_told = True
                self._note(_("Update verfügbar"), _("Fog Scout {version} ist da – zum Installieren das Fenster "
                                                    "öffnen.", version=rel.version), over_game=True)
            self._update_wait()
            return
        text = _("Fog Scout {version} (Build {build}) ist da. Jetzt laden und installieren? Das Programm schliesst "
                 "sich danach und startet neu.", version=rel.version, build=relupdate.shown_build(rel))
        if self.settings.get("update_tried") == rel.build:
            text = _("Die automatische Installation dieses Updates ist nicht durchgelaufen.") + "\n\n" + text
        self._upd_new = None                      # asked once per start; "Später" = the next start or the button

        def go():
            if self._ask(_("Update verfügbar"), text, go, ok_text=_("Installieren"), cancel_text=_("Später"),
                         unasked=True):
                self._upd_new = rel
                self._update_fetch(False)
        go()

    def _update_look_begin(self):
        """1.57.188: updates that install by themselves are looked for as soon as the program loads, in a thread."""
        if not frozen() or self._update_mode() != "auto":
            return
        done, found = threading.Event(), []
        self._upd_look, self._upd_checking = (done, found, time.monotonic()), True

        def work():
            from . import relupdate
            try:
                res = tuple(relupdate.check(self.root_dir, retry=False))     # FSC-0049: one request, as above
            except Exception as e:
                res = ("error", f"{type(e).__name__}: {e}", False, None)
            found.append(res)
            done.set()
            self.events.put(("call", self._update_looked, res))
        threading.Thread(target=work, daemon=True, name="update-check").start()

    def _update_first(self, start_in_tray: bool) -> bool:
        """An update to install before the big window shows? Waits for the look, at most UPDATE_START_WAIT_S from its
        begin – no network or a slow one never holds the start longer."""
        if self._upd_look is None or start_in_tray:
            return False
        done, found, t0 = self._upd_look
        if not done.is_set():
            self._progress(0.8, _("Suche nach Updates …"))
            done.wait(max(0.0, t0 + self.UPDATE_START_WAIT_S - time.monotonic()))
        if not done.is_set():
            return False
        state, _msg, can_apply, rel = found[0]
        self._upd_first = bool(state == "available" and can_apply and rel is not None
                               and self.settings.get("update_tried") != rel.build and self._update_quiet())
        return self._upd_first

    def _update_looked(self, state, msg, can_apply, release):
        """The look of the start is done (event loop): the update begins – or the big window comes after all."""
        self._update_checked(state, msg, can_apply, release, True)
        first, self._upd_first = self._upd_first, False
        if first and self._upd_win is None and not self._quitting:
            self.qt.show()                        # DBD was started in this very moment: it waits as usual

    def _release_check_at_start(self):
        """1.33: the installed program looks for a new release once after the start – if "Beim Start nach Updates
        suchen" is on (start.bat does its own check before the program starts)."""
        if frozen():                              # 1.33.1 (audit M-3): the setup of the last update is not needed
            from . import paths, relupdate
            relupdate.clean_update_folder(os.path.join(self.data_dir, relupdate.UPDATE_DIR))
            if paths.app_update_dir():            # 1.34: and its copy in the program folder
                relupdate.clean_update_folder(paths.app_update_dir())
        if self._upd_look is not None:            # 1.57.188: it runs already
            self.upd_btn.state(["disabled"])
            self.upd_status.set(_("Suche nach Updates …"))
        elif frozen() and self.settings.get("auto_update", True) and not _locked(self.settings):
            self.root.after(self.RELEASE_CHECK_DELAY_MS, lambda: self.check_update(quiet=True))

    RELEASE_CHECK_DELAY_MS = 20000
    # 1.57.181: a failed look after the start is tried again, then logged; 1.57.188: soon at first – right after the
    # logon the network is there within seconds. FSC-0049: three more looks and no more, as the rules and PRIVACY.md
    # say (there were five)
    RELEASE_RETRY_MS = (15000, 60000, 300000)

    def _release_download(self):
        """1.33: "Aktualisieren und neu starten" in the installed program – fetch the setup in a thread and check
        its SHA-256 (relupdate.download); installing is asked separately (_release_ready)."""
        rel = getattr(self, "_release", None)
        if rel is None or getattr(self, "_release_busy", False):    # 1.33.1 (audit M-1): one download at a time
            return
        self._release_busy = True
        self.upd_btn.state(["disabled"])
        self.upd_apply_btn.state(["disabled"])
        self.upd_status.set(_("Lade Update …"))
        last = [0]

        def progress(got, total):
            pct = int(got * 100 / max(1, total))
            if pct > last[0]:
                last[0] = pct
                self.events.put(("status_upd", _("Lade Update … {pct} %", pct=pct), pct, (got, total)))

        def retried(n, total):
            last[0] = 0                             # the next try starts from the beginning
            self.events.put(("status_upd", _("GitHub antwortet nicht – neuer Versuch {n} von {total} …",
                                             n=n, total=total)))

        def work():
            from . import relupdate
            try:
                path = relupdate.download(rel, self.data_dir, progress=progress, retried=retried)
            except Exception as e:
                self.events.put(("upd_failed", _("Update nicht geladen: {error}",
                                                 error=relupdate.describe_error(e))))
                return
            self.events.put(("upd_ready", path, rel.version, relupdate.shown_build(rel), rel.sha256))
        threading.Thread(target=work, daemon=True, name="update-download").start()

    def _release_failed(self, msg):
        msg = home_masked(msg)
        self._release_busy = False
        if self._upd_agreed is not None:
            self._update_stopped(msg)
        self._upd_agreed = None
        self.upd_btn.state(["!disabled"])
        self.upd_apply_btn.state(["!disabled"])
        self.upd_status.set(msg)
        self._log(msg, "Fehler")

    def _release_ready(self, path, version, build, sha256=""):
        """The setup is here and its SHA-256 matches – install only after this question (1.57.180: not once more when
        the pop-up was answered with "Installieren" or updates install by themselves)."""
        self._release_busy = False
        self.upd_btn.state(["!disabled"])
        self.upd_apply_btn.state(["!disabled"])
        self.upd_status.set(_("Update {version} (Build {build}) geladen und geprüft.", version=version, build=build))
        if self._upd_agreed is not None:
            self._upd_setup = (path, sha256)
            self._update_say(self.upd_status.get(), 1, seconds=8)
            self._update_due()
            return
        if not self._ask(_("Update installieren"),
                         _("Fog Scout {version} (Build {build}) ist geladen und per SHA-256 geprüft. Jetzt "
                           "installieren? Das Programm schliesst sich und startet danach neu.", version=version,
                           build=build), lambda: self._release_ready(path, version, build, sha256), ok_text=_("Installieren")):
            return
        self._release_install(path, sha256)

    def _release_install(self, path, sha256=""):
        if self._upd_start is not None:           # Windows is still asking
            return
        msg = self._update_blocked()
        if msg:
            self.upd_status.set(msg)
            self._log(msg, "System")
            return
        if not self._quit_phase1(lambda: self._release_install(path, sha256)):
            self.upd_status.set(_("Update wartet: Editor-Projekte werden gesichert …"))
            return
        # 1.33.2 (Saru's update 1.33 → 1.33.1 broke the installation): no helper from the program folder any more –
        # it held FogScout.exe/python312.dll while the setup replaced them. The program checks the setup again,
        # starts it itself and quits; the setup waits for the program's mutex (installer/fogscout.iss).
        from . import relupdate, restart
        folder = os.path.join(self.data_dir, relupdate.UPDATE_DIR)
        if not restart.setup_still_ours(path, sha256, folder):
            msg = _("Das Update wurde nicht gestartet: Die Setup-Datei hat sich seit dem Download verändert oder "
                    "fehlt. Bitte das Update noch einmal laden.")
            self.upd_status.set(msg)
            self._log(msg, "Fehler")
            return
        # 1.34 (review S1): the download folder is the user's – started is a copy in the program folder's "update"
        # (Program Files: administrators only), hashed there and held against changes until Windows has it
        from . import paths
        dest = paths.app_update_dir()
        if dest:
            try:
                started = self._release_held(restart.staged_setup(path, sha256, dest),
                                             os.path.join(dest, relupdate.LOG_FILE))
            except PermissionError:
                dest = None                           # not elevated: Windows asks itself (UAC shows the file)
            except (OSError, ValueError) as e:
                msg = _("Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen "
                        "({error}). Bitte das Update noch einmal laden.", error=e.__class__.__name__)
                self.upd_status.set(msg)
                self._log(msg, "Fehler")
                return
        if not dest:
            # 1.38.57 (security review): held against changes until the elevated setup runs (1.57.201: really until
            # then – the setup asks after its start); no setup log here – the elevated setup would write it into
            # the user's folder
            try:
                started = self._release_held(restart.held_setup(path, sha256), None)
            except (OSError, ValueError) as e:
                msg = _("Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen "
                        "({error}). Bitte das Update noch einmal laden.", error=e.__class__.__name__)
                self.upd_status.set(msg)
                self._log(msg, "Fehler")
                return
        if not started:
            self._release_not_started(path)
            return
        if self._upd_start is not None:           # 1.57.201: stays open until the prompt is answered
            self._release_busy = True             # no second look, download or pop-up meanwhile
            self.upd_status.set(_("Windows fragt nach Administratorrechten …"))
            self._release_wait(path)
            return
        self._log(_("Programm schliesst sich und installiert das Update …"), "System")
        self.quit()

    def _release_held(self, held, log):
        """Start the setup while ``held`` (restart.staged_setup/held_setup) keeps its file from being changed. When
        Windows still has to ask, the file stays held until that is answered (_release_wait)."""
        with contextlib.ExitStack() as stack:
            started = self._release_start(stack.enter_context(held), log)
            if hasattr(started, "poll"):
                self._upd_start = (started, stack.pop_all())
        return bool(started)

    def _release_not_started(self, path):
        msg = _("Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). "
                "Erneut versuchen oder das Setup selbst starten:\n{path}", path=path)
        self.upd_status.set(msg)
        self._log(msg, "Fehler")

    def _release_wait(self, path):
        """1.57.201 (update test in the VM: "No" at the prompt and Fog Scout was gone): quits only once the setup has
        its administrator rights; declined, it stays open and says so."""
        start, held = self._upd_start
        state = start.poll()
        if state == "wait":
            self.root.after(self.SETUP_POLL_MS, lambda: self._release_wait(path))
            return
        asked, self._upd_asked = self._upd_asked, False
        self._upd_start, self._release_busy = None, False
        try:
            start.close()
            if state == "ready":
                self._log(_("Programm schliesst sich und installiert das Update …"), "System")
                self.quit()
                return
        finally:
            held.close()
        self._release_not_started(path)
        if asked:
            self._update_stopped(self.upd_status.get())

    def _release_start(self, setup: str, log: str):
        from . import relupdate, restart
        q = getattr(self, "qt", None)             # 1.57.181: in the notification area now = there again afterwards
        tray = q is not None and not q.isVisible() and self._upd_win is None       # hidden behind the update's window
        return IS_WIN and restart._shell_open(setup, relupdate.install_args(log, tray))

    def _round_running(self) -> bool:
        """1.8.63: a round is open (map detected, no end yet) or OBS records – no restart for an update now."""
        return self._hist is not None or self.recorder.recording

    def _update_blocked(self) -> str:
        """Why an update may not restart the program now, in the user's words ("" = it may). 1.52.1 (Saru's
        picture: "Update locked: a round is running" in the lobby – OBS was recording by hand): each reason has
        its own line, so the user knows what to end."""
        if self._hist is not None:
            return _("Update gesperrt: eine Runde läuft. Nach dem Rundenende noch einmal auf „Aktualisieren und neu "
                     "starten“ klicken.")
        if self.recorder.recording and obsrec.by_itself(self.recorder):
            return _("Update gesperrt: eine Aufnahme läuft – der Neustart würde sie beenden. Aufnahme stoppen, dann noch "
                     "einmal auf „Aktualisieren und neu starten“ klicken.")
        if self.recorder.recording:
            return _("Update gesperrt: OBS nimmt gerade auf – der Neustart würde die Aufnahme beenden. Aufnahme "
                     "stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.")
        if self._clips_saving():                  # the same for a clip the editor is still writing
            return _("Update gesperrt: ein Clip wird noch gespeichert. Danach noch einmal auf „Aktualisieren und neu "
                     "starten“ klicken.")
        return ""

    @staticmethod
    def _clip_editor():
        """The clip editor's module once an editor was opened (else None: no save can run, nothing to import)."""
        return sys.modules.get(__package__ + ".qt_clip")

    def _clips_saving(self) -> list:
        """The clips the editors are still writing (qt_clip.running_saves) – the restart would stop them."""
        mod = self._clip_editor()
        return mod.running_saves() if mod is not None else []

    def _clip_saves_stop(self):
        """On quit: running clip saves are stopped – ffmpeg wrote on without the program (the clip never reached the
        clips list, the temp folder of its drawings stayed); a save that was done anyway still reaches the list
        (before the recorder stops)."""
        mod = self._clip_editor()
        if mod is not None:
            mod.stop_saves()

    def _editor_autosave_changed(self):
        """1.18.1: Autosave of the big editor – takes effect in the open editors at once (off: Strg+S writes the
        project, the editor keeps a local recovery state in between)."""
        on = bool(self.editor_autosave_var.get())
        self.settings.set("editor_autosave", on)
        for w in self._editors():
            try:
                w.set_autosave(on)
            except RuntimeError:
                pass
        self._log(_("Editor: automatisches Speichern an.") if on else _("Editor: automatisches Speichern aus – "
                                                                       "Strg+S speichert das Projekt."), "System")

    def apply_update(self):
        # 1.8.63 (user: "mach eine Sperre rein, dass wenn es in einer Runde ist, kein Update stattfinden kann"): the
        # update restarts the program (start.bat installs it) – that would end the round's record and recording
        msg = self._update_blocked()
        if msg:
            self.upd_status.set(msg)
            self._log(msg, "System")
            return
        if frozen():                              # 1.33: the release setup – downloaded, checked, then asked
            self._upd_new = None                  # 1.57.180: the button instead of the pop-up
            self._release_download()
            return
        if not self._quit_phase1(self.apply_update):          # 1.18.1: editor states first – the update follows
            self.upd_status.set(_("Update wartet: Editor-Projekte werden gesichert …"))
            return
        from . import restart
        try:
            ok = restart.spawn_helper(self.root_dir)
        except OSError as e:
            self.upd_status.set(_("Neustart nicht möglich: {error}", error=home_masked(e)))
            return
        if not ok:
            self.upd_status.set(_("Nur unter Windows: bitte das Programm über start.bat neu starten."))
            return
        self._log(_("Programm startet neu und installiert das Update …"), "System")
        self.quit()

    def _update_flag_changed(self):
        self.settings.set("auto_update", bool(self.update_var.get()))
        self.settings.save()                      # start.bat reads it at the next start

    # ------------------------------------------------------------ daily backup (1.8.80)
    BACKUP_EVERY_MS = 24 * 3600 * 1000

    def _backup_start(self):
        """Copy rounds.jsonl/official.jsonl to backup/ once a day (backups.snapshot) – in a thread, the files can
        be megabytes; the result comes back as the event "backup". Runs at the start and every 24 h after."""
        threading.Thread(target=lambda: self.events.put(("backup", backups.snapshot(self.data_dir))),
                         daemon=True, name="backup").start()
        self.root.after(self.BACKUP_EVERY_MS, self._backup_start)

    def _backup_done(self, result: dict):
        if result.get("copied"):
            self._log(_("Sicherung: {files} nach {folder}/ kopiert (die letzten {n} Stände bleiben).",
                        files=", ".join(result["copied"]), folder=backups.DIR, n=backups.KEEP), "System")
        if hasattr(self, "backup_var"):
            self.backup_var.set(self._backup_text())

    def _backup_text(self) -> str:
        count, day = backups.status(self.data_dir)
        state = (_("{n} Dateien, zuletzt {day}", n=count, day=day) if count > 1 else       # 1.25: not "1 Dateien"
                 _("1 Datei, zuletzt {day}", day=day) if count else _("noch keine"))
        return _("Tägliche Kopie von rounds.jsonl und official.jsonl nach {folder}/ (nur bei Änderungen, die "
                 "letzten {n} Stände je Datei; vor „Alle Runden löschen“ eine zusätzliche): {state}",
                 folder=backups.DIR, n=backups.KEEP, state=state)

    CRASH_ASK_DELAY_MS = 2500          # 1.36: the crash hint comes once the window is up

    def _crash_check(self):
        """1.36 (user: a crash should not stay unnoticed): the run before this one crashed hard (diagnose.last_crash,
        only real crashes) and was not reported yet – ask once to copy the diagnosis. Remembered by the crash's time
        (``crash_seen``), so a later start does not ask again."""
        from . import diagnose
        found = diagnose.last_crash(self.data_dir)
        if found is None or found[0] <= float(self.settings.get("crash_seen", 0) or 0):
            return
        self.settings.set("crash_seen", found[0])
        self._save_soon()
        when = time.strftime("%d.%m.%Y %H:%M", time.localtime(found[0]))
        self.root.after(self.CRASH_ASK_DELAY_MS, lambda: self._crash_wait(when))

    def _crash_wait(self, when):
        if self._over_page():
            self.root.after(self.CRASH_ASK_DELAY_MS, lambda: self._crash_wait(when))
        else:
            self._crash_ask(when)

    def _crash_ask(self, when):
        if not self._ask(_("Fog Scout ist abgestürzt"),
                         _("Fog Scout wurde am {when} unerwartet beendet. „Diagnose kopieren“ legt einen Bericht "
                           "mit den Stellen des Absturzes in die Zwischenablage – zum Melden auf GitHub oder im "
                           "Chat. Der Bericht enthält keine Schlüssel, Titel oder Server-Adressen.", when=when),
                         lambda: self._crash_ask(when), ok_text=_("Diagnose kopieren"), unasked=True):
            return
        self.show_diagnose()

    def _discover(self, action, key):
        """1.57.132: the overview's card "Schon ausprobiert?" – open the place of the feature, click it away, or
        every tip away at once (overview.DISCOVER; clicked away = settings discover_dismissed)."""
        from .overview import DISCOVER
        gone = list(self.settings.get("discover_dismissed") or [])
        if action == "discover_off":
            gone = [k for k, *_rest in DISCOVER]
        elif action == "discover_hide" and key and key not in gone:
            gone.append(key)
        elif action == "discover_open":
            qt = getattr(self, "qt", None)
            if qt is None or not key:
                return
            if key in ("loadouts", "charts", "inputs"):
                qt.show_page("overlay")
                self._select(key)
            elif key in ("timers", "duel"):
                qt.show_page(key)
            elif key == "rec":
                self._reveal_rec()
            elif key == "notes":
                qt.show_page("maps")
            elif key == "palette":
                qt.focus_search()
            return
        self.settings.set("discover_dismissed", gone)
        self._save_soon()

    def _show_update_status(self):
        """What start.bat / update.py did before this start (update installed, skipped, packages)."""
        path = os.path.join(self.root_dir, ".venv", "update_status.txt")
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read().strip()
            os.remove(path)
        except OSError:
            return
        for line in text.splitlines():
            if line.strip():
                self._log(line.rstrip(), "System")
