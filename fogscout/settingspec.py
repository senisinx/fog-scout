"""What stands where on the page "Einstellungen" (pure, no Qt): eight areas, each with groups of rows.

A row (``item``) has a name, a short explanation and its controls; everything longer lies behind its arrow (``sub``). The
controls are the widgets of the UI model (app_settings.py …) by their keys – nothing here says what a setting does, only how
it is shown. ``qt_settings`` builds the page from it, ``settingstate`` names what differs from the first start.
"""
from __future__ import annotations

from . import scope
from .i18n import N_

HOTKEY_GROUPS = (                  # 1.25: the hotkeys in groups (keys and bindings unchanged)
    (N_("Karte im Spiel"), ("toggle_overlay", "next_variant", "prev_map", "next_map", "edit_position",
                            "bigger", "smaller", "rotate_map", "next_floor")),
    (N_("Erkennung"), ("scan_now", "reject_map", "streak_win", "streak_loss")),                 # 1.57.118
    (N_("Aufnahmen"), ("mark_clip", "record_toggle", "record_pause")),
    (N_("Timer"), ("timer_1", "timer_2", "timer_3", "timer_4", "timer_clear")),                # 1.57.116
    (N_("1v1"), ("chase_toggle", "chase_swap", "chase_reset")))                 # 1.57.117; 1.57.127 its own group

HOTKEY_NOTES = {
    "toggle_overlay": N_("Zeigt oder verbirgt die Karte."), "next_variant": N_("Nächste Fassung derselben Map."),
    "edit_position": N_("Karte im Spiel mit der Maus ziehen."), "rotate_map": N_("Dreht um 90 Grad."),
    "next_floor": N_("Bei Maps mit mehreren Etagen."), "scan_now": N_("Sucht den Map-Namen sofort."),
    "reject_map": N_("Nimmt die Karte weg und sucht neu."), "streak_win": N_("Zählt für deine Serie."),
    "streak_loss": N_("Beendet deine Serie."), "mark_clip": N_("Speichert zugleich den Sofort-Clip."),
    "record_toggle": N_("Auch ausserhalb einer Runde."), "timer_clear": N_("Stoppt alle vier."),
    "chase_swap": N_("Du wechselst zwischen Killer und Survivor."),
}

# area (its frame in the model) -> the sign in the list on the left (qt_icons)
AREA_ICONS = {"st.tab.map": "desktop", "st.tab.general": "sliders", "st.tab.detect": "scan", "st.tab.notify": "bell", "st.tab.rec": "video",
              "st.tab.data": "download", "st.tab.links": "link", "st.tab.hotkeys": "keyboard", "st.tab.about": "info"}
PANEL_AREAS = ("st.tab.rec", "st.tab.hotkeys")        # these two have the board on the right (where there is room)

OBS, OWN = "st.rec.with_obs", "st.rec.with_own"       # frames of the model: what counts for the picked source only
APART, WITH_LOADOUTS = "mp.apart", "mp.with_loadouts"         # … while the map has a screen of its own, while the loadouts are on

# the languages of the game by their own names, as DBD lists them (no translation needed)
LANG_NAMES = {"en": "English", "de": "Deutsch", "fr": "Français", "es": "Español", "es-MX": "Español (México)", "it": "Italiano",
              "pl": "Polski", "pt-BR": "Português (Brasil)", "tr": "Türkçe", "ru": "Русский", "zh-Hans": "简体中文",
              "zh-Hant": "繁體中文", "ja": "日本語", "ko": "한국어"}


def _i(name, note, *controls, **opts):
    """One row. ``controls``: (kind, key[, how]) – how: a button's short text, "seg"/"looks" for a choice. ``opts``:
    label    key of the model's own name for it (screen readers, search)
    live     hint keys that take the explanation's place while they say something
    more     hint keys shown under the explanation while they say something
    tips     hint keys whose (long) text is the row's tooltip
    words    True: a value in words from the App (settingstate.words) before the controls
    sub      what opens below the row; ``open``: it always stands there, without an arrow
    only     frame key: only for the picked recording source
    icon     a sign before the name; ``connection``: a line of the table of services
    below    a second sentence, always there
    titles   card titles of the model that lead here (reveal)"""
    return ("item", name, note, dict(opts, c=controls))


def _g(key, title, note, *rows, **opts):
    return ("group", key, title, note, rows, opts)


def _part(label, *content, key=None):
    """A line below a row: a small label on the left, its content where the explanations stand."""
    return ("part", label, key, content)


def _hotkeys(i):
    return tuple(_i(None, HOTKEY_NOTES.get(k, ""), ("hotkey", f"st.hk.{k}"), label=f"st.hk.{k}.label") for k in HOTKEY_GROUPS[i][1])


GENERAL = (
    _g("st.look", N_("Aussehen"), N_("So sieht Fog Scout aus."),
       _i(N_("Umfang"), N_("„Minimal“ zeigt im Spiel nur Karte, Map-Name und Rundenzeit, auf Wunsch auch Loadouts. Runden werden "
                           "weiter gezählt, eingerichtete Match-Daten weiter eingelesen. Punkte und Ergebnis liest Fog Scout "
                           "dabei nicht aus dem Bild."), ("combo", "st.scope", "seg"), label="st.scope.label",
          live=("st.scope_note",), below=N_("Ausgeblendet: Statistik, Aufnahmen, Rechner, 1v1, Timer und die übrigen Teile "
                                            "des Overlays. Server bleibt nur, wenn du Regionen gewählt hast. "
                                            "Deine Daten bleiben.")),
       _i(N_("Sprache / Language"), N_("Für Fog Scout. Die Sprache im Spiel steht unter Erkennung."), ("combo", "st.lang"),
          label="st.lang.label", more=("st.lang_note",)),
       _i(N_("Darstellung"), N_("Hell, dunkel oder fast schwarz für OLED-Bildschirme."), ("combo", "st.dark", "looks"),
          label="st.dark.label"),
       _i(N_("Farbe"), N_("Für Schalter, Knöpfe und Markierungen."), ("swatches", "st.swatches")),
       _i(N_("Farbthema „Kartentisch“"), N_("Dunkelgrüne Flächen, helle Schrift wie Papier, Bernstein als Farbe."),
          ("check", "st.table")),
       _i(N_("Schriftgrösse"), N_("Für alle Seiten von Fog Scout, nicht für das Overlay im Spiel."), ("combo", "st.zoom"),
          label="st.zoom.label"),
       _i(N_("Bewegung im Fenster"), N_("Für die kleinen Bilder der Einführung und das Einblenden der Suche. Bei „Aus“ steht alles still."),
          ("combo", "st.motion", "seg"), label="st.motion.label"),
       _i(N_("Eigenes Dateifenster"), N_("Nur nötig, wenn das Fenster von Windows beim Speichern oder Wählen Probleme macht."),
          ("check", "st.own_files")),
       _i(N_("Anordnung"), N_("Seiten, Reiter und Kästen wieder in der ursprünglichen Reihenfolge."),
          ("button", "st.card_reset", N_("Zurücksetzen")), tips=("st.card_hint",))),
    _g("st.start", N_("Programmstart"), N_("Was beim Anmelden und Minimieren geschieht."),
       _i(N_("Mit Windows starten"), N_("Startet nach der Anmeldung und wartet unten rechts bei der Uhr."),
          ("check", "st.autostart"), more=("st.autostart_info",)),
       _i(N_("Beim Minimieren zur Uhr"), N_("Das Fenster verschwindet aus der Taskleiste. Doppelklick auf das Symbol holt es "
                                            "zurück."), ("check", "st.tray")),
       _i(N_("Einrichtung"), N_("Führt noch einmal Schritt für Schritt durch das Wichtigste."),
          ("button", "st.setup_again", N_("Starten")))),
    _g("st.updates", N_("Updates"), "",
       _i(N_("Version"), N_("Fragt GitHub, nur bei diesem Klick."), ("button", "st.upd_apply"),
          ("button", "st.upd_btn", N_("Jetzt suchen")), live=("st.upd_status",), words=True),
       _i(N_("Neue Version"), N_("Installiert wird nie, solange DBD läuft."), ("combo", "st.update_mode", "seg"),
          label="st.update_mode.label", sub=(_part(None, ("hint", "st.update_note")),)),
       _i(N_("Updates beim Start holen"), N_("Nur über die Verknüpfung. Eigene Änderungen werden nie überschrieben."),
          ("check", "st.update"))),
    _g("st.more.backup", N_("Sicherung"), N_("Damit nichts verloren geht."),
       _i(N_("Tägliche Kopie"), N_("Runden und Match-Daten, jeweils die letzten 14 Stände."), words=True,
          tips=("st.more.backup_hint",)),
       _i(N_("Alles sichern"), N_("Runden, Match-Daten, Einstellungen und eigene Karten in einer Datei. Ohne Aufnahmen."),
          ("button", "st.more.archive", N_("Sichern …")), ("button", "st.more.restore", N_("Wiederherstellen …"))),
       _i(N_("Einstellungen"), N_("In eine Datei speichern oder aus einer Datei laden."),
          ("button", "st.more.export", N_("Exportieren …")), ("button", "st.more.import", N_("Importieren …"))),
       _i(N_("Ordner"), N_("Deine Daten und die mitgelieferten Karten im Explorer."),
          ("button", "st.more.dir", N_("Daten öffnen")), ("button", "st.more.maps_dir", N_("Karten öffnen")))),
    _g(None, N_("Löschen"), N_("Fog Scout fragt vorher nach."),
       _i(N_("Alle Runden löschen"), N_("Fragt vorher nach und legt eine Kopie an."),
          ("button", "st.more.clear_hist", N_("Löschen …"))),
       _i(N_("Alle Einstellungen zurücksetzen"), N_("Runden, Match-Daten, eigene Bilder und Notizen bleiben. Danach startet Fog "
                                                    "Scout neu."), ("button", "st.more.reset_all", N_("Zurücksetzen …")))),
)

DETECT = (
    _g("st.detect", N_("Im Match"), N_("Was Fog Scout vom Bildschirm liest."),
       _i(N_("Map automatisch erkennen"), N_("Die passende Karte erscheint, sobald der Map-Name im Spiel steht."),
          ("check", "st.det_auto")),
       _i(N_("Nach der Runde ausblenden"), N_("Auch in der Lobby, beim Laden und wenn DBD zu ist."), ("check", "st.det_hide"),
          tips=("st.det_hide_hint",)),
       _i(N_("In Menüs ausblenden"), N_("Solange im Spiel der Mauszeiger zu sehen ist, zum Beispiel mit Esc."),
          ("check", "st.det_menu"), tips=("st.det_menu_hint",)),
       _i(N_("Punkte mitzählen"), N_("Zählt die Punkte oben rechts und speichert sie je Kategorie bei der Runde."),
          ("check", "st.det_score"), tips=("st.det_score_hint",)),
       _i(N_("Ergebnis mitschreiben"), N_("Merkt sich am Ende, wer entkommen ist, bis die offiziellen Daten da sind."),
          ("check", "st.det_hud"), tips=("st.det_hud_hint",))),
    _g("st.langs", N_("Sprache im Spiel"), "",
       _i(N_("Sprachen im Spiel"), N_("In welchen Sprachen Fog Scout Map-Namen sucht."), words=True, id="languages",
          sub=(_part(None, ("chips", tuple((f"det.lang.{code}", name) for code, name in LANG_NAMES.items()))),)),
       _i(N_("Sprache selbst erkennen"), N_("Steht das Spiel auf einer anderen Sprache, kommt sie von selbst dazu."),
          ("check", "det.lang_auto"))),
    _g("st.more.own", N_("Map-Namen"), "",
       _i(N_("Eigene Map-Zuordnungen"), "", ("button", "st.more.aliases_clear", N_("Alle löschen")), live=("st.more.aliases",))),
    _g("st.det_tech", N_("Mehr"), N_("Selten nötig."),
       _i(N_("Auch erkennen, wenn etwas über DBD liegt"),
          N_("Zum Beispiel ein Browserfenster. Nur solange DBD im Hintergrund ist."), ("check", "st.det_wgc"),
          tips=("st.det_wgc_hint",)),
       _i(N_("Wie oft nachsehen"), N_("Mehr Blicke erkennen die Map etwas früher und brauchen mehr Leistung."),
          ("slider", "st.det_rate", N_("{n} pro Sekunde"))), more=N_("Verdecktes Fenster, wie oft nachgesehen wird")),
)

NOTIFY = (
    _g("st.notify", N_("In der Lobby"), "",
       _i(N_("Lobby gefunden"), N_("Mit Ton, damit du in der Wartezeit etwas anderes tun kannst."), ("check", "st.lobby_notify")),
       _i(N_("READY nicht vergessen"), N_("Wenn der Countdown abläuft und du noch nicht bereit bist."),
          ("check", "st.lobby_remind"))),
    _g(None, N_("Nach der Runde"), "",
       _i(N_("Runde ohne Blutpunkte"), N_("Dein Bestand ist nach der Runde gleich, das Limit ist wohl erreicht."),
          ("check", "st.bp_cap_notify")),
       _i(N_("Map nicht erkannt"), N_("Eine Minute nach Beginn stand noch kein Map-Name im Bild."),
          ("check", "st.banner_missed_notify")),
       _i(N_("Bilanz der Sitzung"), N_("Runden, Spielzeit und Kills, sobald du DBD beendest."), ("check", "st.session_notify"))),
    _g(None, N_("Match-Daten"), "",
       _i(N_("Match-Daten holen"), N_("Wenn viele Runden noch nicht mit der Stats-Seite abgeglichen sind."),
          ("check", "st.official_remind")),
       _i(N_("Match-Daten eingelesen"), N_("Wie viele Matches dazukamen und dass die Datei gelöscht ist."),
          ("check", "st.more.off_notify"))),
    _g(None, N_("Wann"), "",
       _i(N_("Nur wenn DBD im Hintergrund ist"), N_("Solange du im Spiel bist, bleibt es still."),
          ("check", "st.notify_background_only")),
       _i(N_("Meldung ausprobieren"), N_("Im Spiel erscheint ein eigenes Fenster unten rechts, sonst eine Meldung von Windows."),
          ("button", "st.notify_test", N_("Testen")), tips=("st.notify_text",))),
)

REC = (
    _g("st.more.rec", N_("Aufnahme"), "",
       _i(N_("Aufnehmen mit"), N_("OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm."),
          ("combo", "st.more.rec_source", "seg"), label="st.more.rec_source.label", more=("st.more.rec_source_hint",),
          badge=N_("neu"), sub=(_part(None, ("steps", "st.more.rec_text", {})),)),
       _i(N_("Jede Runde aufnehmen"), N_("Startet und stoppt von selbst."), ("check", "st.more.rec_on"),
          more=("st.more.rec_status", "st.more.rec_ffmpeg"))),
    # test round 2.0 (the user): every folder can be another one, and all of them are chosen in one card
    _g(None, N_("Speicherorte"), N_("Jeder Ordner kann auf einer anderen Festplatte liegen."),
       _i(N_("Ordner für Aufnahmen"), "", ("button", "st.more.rec_dir", N_("Ändern …")), live=("st.more.rec_folder",)),
       _i(N_("Ordner für Clips"), N_("Im Aufnahmeordner unter „Clips“."), ("button", "st.more.rec_clips_back"),
          ("button", "st.more.rec_clips_pick", N_("Ordner wählen …")), live=("st.more.rec_clips_folder",)),
       _i(N_("Ordner für Farming-Runden"), N_("Im Unterordner „Farming“, wenn du sie unten getrennt ablegst."),
          ("button", "st.more.rec_farming_back"), ("button", "st.more.rec_farming_pick", N_("Ordner wählen …")),
          live=("st.more.rec_farming_folder",)),
       _i(N_("Platz für Aufnahmen"), N_("Ist er voll, gehen die ältesten Aufnahmen zuerst."), ("combo", "st.more.rec_limit"),
          label="st.more.rec_limit.label", disk=True)),
    _g("st.rec.when", N_("Beginn und Ende"), "",
       _i(N_("Schon beim Laden beginnen"), N_("Der Anfang der Runde ist sicher drauf, dazu der Ladebildschirm."),
          ("check", "st.more.rec_early")),
       _i(N_("Nach dem Ende weiter aufnehmen"), N_("So ist das Ergebnis noch zu sehen."), ("combo", "st.more.rec_tail"),
          label="st.more.rec_tail.label"),
       _i(N_("Sekunden davor mitspeichern"), N_("Nimmt mit, was kurz vor der Aufnahme war."), ("check", "st.more.rec_pre"),
          sub=(
              _i(N_("Mit der Runde zu einer Datei verbinden"), N_("Sonst liegt der Anfang als eigene Datei daneben."),
                 ("check", "st.more.rec_merge")),))),
    _g("st.rec.picture", N_("Bild und Ton"), N_("Was im Video zu sehen und zu hören ist."),
       _i(N_("Nur das DBD-Fenster"), N_("Ohne Discord, Benachrichtigungen und andere Fenster."), ("check", "st.more.rec_window"),
          only=OBS),
       _i(N_("Overlay ins Video"), N_("Wähle, was davon im Video zu sehen ist."), ("check", "st.more.rec_overlay"), only=OBS, words=True,
          sub=(_part(N_("Im Video zeigen"), ("chips", tuple((f"st.more.rec_ov_{k}", None) for k in (
              "map", "text", "hud", "today", "music", "loadouts", "charts", "timers", "duel"))), key="st.more.rec_ov_hint"),)),
       _i(N_("Ton"), N_("Stellt OBS ein, sobald DBD startet."), ("check", "st.more.rec_audio"), only=OBS, words=True,
          titles=("st.rec.sound",), sub=(
              _part(N_("Aufnehmen"), ("chips", (("st.more.rec_audio_dbd", None), ("st.more.rec_audio_discord", None),
                                               ("st.more.rec_audio_desktop", None), ("st.more.rec_audio_mic", None))),
                    ("note", N_("Alle im Gespräch müssen mit der Aufnahme einverstanden sein."))),
              _i(N_("Jede Quelle auf eigener Tonspur"),
                 N_("So kannst du später im Clip-Editor zum Beispiel Discord ausschalten."), ("check", "st.more.rec_tracks"),
                 sub=(_part(None, ("hint", "st.more.rec_tracks_hint")),)))),
       _i(N_("Bild"), "", live=("st.more.rec_own_picture",), only=OWN),
       _i(N_("Ton"), "", live=("st.more.rec_own_hint",), only=OWN, open=True, sub=(
           _part(N_("Aufnehmen"), ("chips", (("st.more.rec_own_dbd", None), ("st.more.rec_own_other", None), ("st.more.rec_own_pc", None),
                                            ("st.more.rec_own_discord", None), ("st.more.rec_own_mic", None))),
                 ("note", N_("Alle im Gespräch müssen mit der Aufnahme einverstanden sein."))),
           _i(N_("Welches Mikrofon"), N_("Ein Wechsel gilt sofort, auch mitten in der Aufnahme."), ("combo", "st.more.rec_own_device"))))),
    _g("st.rec.clips", N_("Clips"), "",
       _i(N_("Sofort-Clip mit F8"), N_("Speichert die letzten Sekunden als eigenes Video."), ("combo", "st.more.rec_clip"),
          ("check", "st.more.rec_instant"), sub=(
              _part(N_("Ton im Clip"), ("chips", (("st.more.rec_own_clip_pc", None), ("st.more.rec_clip_dbd", None),
                                                 ("st.more.rec_clip_discord", None), ("st.more.rec_clip_mic", None),
                                                 ("st.more.rec_clip_other", None))), key="st.more.rec_clip_src.label"),
              _i(N_("Kurze Meldung zeigen"), N_("Unten rechts, auch im Spiel, ohne Ton."), ("check", "st.more.rec_clip_notify")))),
       _i(N_("Editor-Projekte von selbst speichern"), N_("Ausgeschaltet speichert nur Strg+S."),
          ("check", "st.more.rec_autosave"))),
    _g("st.rec.cleanup", N_("Farming"), "",
       _i(N_("Farming-Runden getrennt ablegen"), N_("Nicht zwischen den normalen Runden."), ("check", "st.more.rec_farming")),
       _i(N_("Farming-Aufnahmen löschen nach"), N_("Behaltene Aufnahmen und solche mit einer Marke bleiben."),
          ("combo", "st.more.rec_farming_days"), label="st.more.rec_farming_days.label")),
    _g(None, N_("Mehr mit OBS"), N_("Selten nötig."),
       _i(N_("OBS mit DBD starten"), N_("Falls es noch nicht läuft. OBS öffnet sich minimiert."), ("check", "st.more.rec_obs_start"),
          only=OBS),
       _i(N_("Zwischenspeicher nur beim Spielen"),
          N_("Startet den Wiederholungspuffer von OBS mit DBD und stoppt ihn danach. F8 braucht ihn."),
          ("check", "st.more.rec_buffer"), only=OBS),
       _i(N_("Szene mit dem Spiel wechseln"), N_("Zum Beispiel mit Kamera in der Lobby und ohne im Match."),
          ("check", "st.more.rec_scenes"), only=OBS, open=True, sub=(
              _part(None, ("fields", (("entry", "st.more.rec_scene_lobby", N_("In Lobby und Menü")),
                                      ("entry", "st.more.rec_scene_match", N_("Im Match")))),
                    ("hint", "st.more.rec_scenes_hint")),)),
       _i(N_("Zugang zu OBS"), "", ("go", "st.more.obs", N_("Verbindungen")), live=("st.more.rec_link_hint",), only=OBS),
       more=N_("OBS mitstarten, Zwischenspeicher, Szenen wechseln")),
)

DATA = (
    _g("st.more.official", N_("Offizielle Match-Daten"), N_("Von stats.deadbydaylight.com."),
       _i(N_("Abgleich"), "", live=("st.more.off_sum",), label="st.more.off_check.label", words=True,
          sub=(_part(None, ("hint", "st.more.off_check")),)),
       _i(N_("Stats-Seite nach dem Spielen öffnen"),
          N_("Holt die letzten 30 Matches, sobald du DBD beendest. Nie während des Spiels."), ("check", "st.more.off_open")),
       _i(N_("Im Browser einrichten"), N_("Einmal nötig, damit die Seite deine Matches speichert."),
          ("button", "st.more.off_guide"), ("button", "st.more.install"), ("button", "st.more.script"),
          sub=(_part(None, ("steps", "st.more.off_text", {})),))),
    _g("st.more.farming", N_("Farming-Runden"), N_("Runden, die nicht als normale zählen."),
       _i(N_("Ohne Crossplay ist Farming"), N_("Runden, bei denen Crossplay in der Lobby aus war."), ("check", "st.more.farm_cross"),
          sub=(_part(None, ("hint", "st.more.farm_text")),)),
       _i(N_("Alle Runden auf diesem Server"), N_("Zählen ebenfalls als Farming."), ("combo", "st.more.farm_region"),
          label="st.more.farm_region.label"),
       _i(N_("Farming-Gegner"), N_("Rechtsklick auf einen Charakter unter Statistik › Gegner."),
          live=("st.more.farm_opp",))),
    _g(None, N_("Mehr"), N_("Selten nötig."),
       _i(N_("Alle Matches neu holen"), N_("Die letzten 30, zum Beispiel nach einer Neuinstallation."),
          ("button", "st.more.resave", N_("Stats-Seite öffnen"))),
       _i(N_("Aufbau der Match-Daten speichern"), N_("Für die Fehlersuche: nur Feldnamen, keine Werte."),
          ("button", "st.more.structure", N_("Speichern"))), more=N_("Neu holen, Aufbau speichern")),
)

LINKS = (
    _g("st.links", N_("Dienste"), N_("Jeder ist freiwillig. Fog Scout läuft auch ohne."),
       _i("OBS", N_("Nimmt deine Runden auf."), ("link", "st.link.obs"), ("button", "st.link.obs.go"), icon="video",
          connection=True, titles=("st.more.obs",), sub=(
              _i(N_("Einrichtung in OBS"), N_("Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt. Aufgenommen wird dann "
                                              "das Fenster von DBD: Stelle DBD auf „Fenster-Vollbild“, im echten Vollbild geht es nicht."),
                 ("combo", "st.more.obs_own", "seg"), label="st.more.obs_own.label"),
              _part(N_("Einrichten"), ("note", N_("Schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. "
                                                  "Nur auf deinen Klick.")),               # FSC-0100
                    ("buttons", (("st.more.obs_setup", None), ("st.more.obs_page", None))), ("status", "st.more.obs_setup_state"),
                    ("status", "st.more.obs_own_state"), ("buttons", (("st.more.obs_back", None),))),
              _part(N_("Zugang"), ("fields", (("entry", "st.more.rec_port", N_("Port"), 88),
                                              ("entry", "st.more.rec_pw", N_("Passwort")))),
                    ("buttons", (("st.more.rec_test", None),)), ("status", "st.more.obs_status")),)),
       _i("Spotify", N_("Zeigt in der Musikkarte, was als Nächstes kommt."), ("link", "st.link.spotify"),
          ("button", "st.link.spotify.go"), icon="music", connection=True, titles=("st.more.spotify",), sub=(
              _i(N_("„Als nächstes“ zeigen"), N_("Unter oder neben dem laufenden Lied."), ("check", "st.more.sp_on")),
              _part(N_("Einmal einrichten"), ("steps", "st.more.sp_text", {
                  1: (("buttons", (("st.more.sp_dash", N_("Dashboard öffnen")),)),),
                  2: (("fields", (("entry", "st.more.sp_id", N_("Client-ID")),)),),
                  3: (("buttons", (("st.more.sp_login", None), ("st.more.sp_logout", N_("Trennen")))),)}),
                    ("status", "st.more.sp_status")))),
       _i("YouTube", N_("Lädt deine Clips hoch, Runden nur auf Wunsch."), ("link", "st.link.youtube"),
          ("button", "st.link.youtube.go"), icon="youtube", connection=True, titles=("st.more.youtube",), sub=(
              _part(N_("Einmal einrichten"), ("steps", "st.more.yt_text", {
                  1: (("buttons", (("st.more.yt_console", None),)),),
                  3: (("fields", (("entry", "st.more.yt_id", N_("Client-ID")), ("entry", "st.more.yt_secret", N_("Client-Secret")))),
                      ("buttons", (("st.more.yt_file", N_("Datei laden …")), ("st.more.yt_login", None),
                                   ("st.more.yt_logout", N_("Trennen")))))}),
                    ("status", "st.more.yt_status"), ("buttons", (("st.more.yt_elsewhere", None),))),
              _i(N_("Clips von selbst hochladen"), "", ("check", "st.more.yt_on")),
              _i(N_("Wer sie sehen darf"), "", ("combo", "st.more.yt_privacy", "seg"), label="st.more.yt_privacy.label"),
              _i(N_("Nur den hörbaren Ton hochladen"), "", ("check", "st.more.yt_sound"), live=("st.more.yt_voices",)),
              _i(N_("In Playlists einsortieren"), N_("Danach einmal neu verbinden."), ("check", "st.more.yt_pl_on"), open=True, sub=(
                  _part(None, ("fields", (("combo", "st.more.yt_pl_clip", N_("Clips in")),
                                          ("combo", "st.more.yt_pl_round", N_("Runden in")))),
                        ("buttons", (("st.more.yt_pl_load", None),))),)))),
       _i(N_("KI-Dienst"), N_("Hilft in der Suche und in den Editoren, nur auf deinen Klick."), ("link", "st.link.claude"),
          ("button", "st.link.claude.go"), icon="spark", connection=True, titles=("st.more.claude",), sub=(
              _i(N_("Dienst"), N_("Jeder hat seinen eigenen Schlüssel, sein Modell und seine Kosten."),
                 ("combo", "st.more.cl_service"), label="st.more.cl_service.label", more=("st.more.cl_needs",),
                 tips=("st.more.cl_service.hint",)),
              _i(N_("Modell"), "", ("combo", "st.more.cl_model"), label="st.more.cl_model.label", more=("st.more.cl_newer",)),
              _part(N_("Einmal einrichten"), ("steps", "st.more.cl_text", {
                  1: (("fields", (("entry", "st.more.cl_key", N_("Schlüssel (API-Key)")),)),
                      ("buttons", (("st.more.cl_keys", None), ("st.more.cl_test", N_("Prüfen")),
                                   ("st.more.cl_clear", N_("Löschen"))))),
                  2: (("buttons", (("st.more.cl_billing", None),)),)}), ("status", "st.more.cl_status")),
              _i(N_("Fragen in der Suche"), "", ("check", "st.more.cl_on")),
              _i(N_("Fragen zur Statistik"), "", ("check", "st.more.cl_stats")),
              _i(N_("Vorschläge im Clip-Editor"), "", ("check", "st.more.cl_editor"), open=True, sub=(
                  _i(N_("Dabei Standbilder mitschicken"), "", ("check", "st.more.cl_frame")),)),
              _i(N_("Vorschläge im Bild-Editor"), "", ("check", "st.more.cl_image")),
              _part(N_("Was gesendet wird"), ("hint", "st.more.cl_privacy")),
              _part(N_("Kosten"), ("hint", "st.more.cl_cost")))), table=True),
    _g(None, N_("Spiel"), "",
       _i(N_("Spielserver"), N_("Welche Regionen DBD für dich nehmen darf, mit Ping."), ("words", "server"),
          ("page", "server", N_("Öffnen")), icon="globe", connection=True)),
)

HOTKEYS = (
    _g("st.hotkeys", HOTKEY_GROUPS[0][0], N_("Gelten auch im Spiel. Zum Ändern die Tasten anklicken und neue drücken."),
       *_hotkeys(0)),
    *(_g(None, HOTKEY_GROUPS[i][0], "", *_hotkeys(i)) for i in range(1, len(HOTKEY_GROUPS))),
    _g(None, N_("Zurücksetzen"), "",
       _i(N_("Alle Tasten zurücksetzen"), N_("Setzt alle auf die Belegung vom ersten Start."),
          ("button", "st.hk_defaults", N_("Zurücksetzen")), more=("st.hk_status",))),
)

ABOUT = (
    _g("st.about", "Fog Scout", "",
       _i(N_("Version"), "", live=("st.version",)),
       _i(N_("Installation prüfen"), "", ("button", "st.more.selftest", N_("Prüfen")), live=("st.more.selftest_state",))),
    _g("st.contact", N_("Kontakt"), "",
       _i(N_("Fragen und Ideen"), "", ("button", "st.contact.copy", None), ("button", "st.contact.discord", N_("Discord")),
          live=("st.contact.text",), more=("st.contact.said",)),
       _i(N_("Feedback auf GitHub"), N_("Öffnet ein Formular im Browser. Du brauchst dafür ein GitHub-Konto."),
          ("button", "st.contact.github", None), ("button", "st.contact.idea", None))),
)

SPEC = (("tabs", (
    ("st.tab.general", N_("Allgemein"), GENERAL), ("st.tab.detect", N_("Erkennung"), DETECT),
    ("st.tab.notify", N_("Meldungen"), NOTIFY), ("st.tab.rec", N_("Aufnahmen"), REC), ("st.tab.data", N_("Match-Daten"), DATA),
    ("st.tab.links", N_("Verbindungen"), LINKS), ("st.tab.hotkeys", N_("Hotkeys"), HOTKEYS), ("st.tab.about", N_("Über"), ABOUT)),
    "areas"),)

# FSC-0081: what stands on the page "Overlay" otherwise – this area is there with "Minimal" only, as the first one. Apart from
# SPEC: it holds no setting of its own, and none of its rows counts as changed
MAP = (
    _g("st.map", N_("Anzeige im Spiel"), "",
       _i(N_("Position"), "", ("combo", "ov.anchor"), label="ov.anchor.label"),
       _i(N_("Grösse"), N_("Gilt für alle Maps."), ("slider", "ov.size", "{n}"), more=("ov.map_size",)),
       _i(N_("Deckkraft"), "", ("slider", "mp.opacity", "{n}")),
       _i(N_("Anordnen"), N_("Karte im Spiel mit der Maus ziehen."), ("button", "ov.test"), ("button", "ov.edit")),
       _i(N_("Anzeigen auf"), "", ("combo", "ov.map_screen"),
          label="ov.map_screen.label", only=APART)),
    _g("st.map_loadouts", N_("Loadouts"), "",
       _i(N_("Loadouts der Mitspieler"), N_("Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre "
                             "Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder "
                             "gesendet."), ("check", "mp.loadouts")),
       _i(N_("Position"), "", ("combo", "ov.loadouts_pos"), label="ov.loadouts_pos.label", only=WITH_LOADOUTS),
       _i(N_("Grösse"), "", ("slider", "mp.loadouts_size", "{n}"), only=WITH_LOADOUTS)),
)
MAP_TAB, FIRST_TAB = "st.tab.map", SPEC[0][1][0][0]
PAGE = (("tabs", ((MAP_TAB, N_("Karte im Spiel"), MAP),) + SPEC[0][1], "areas"),)

# the short words of a choice shown as segments or pictures, by the place of the entry
SHORT = {"st.dark": (N_("Hell"), N_("Dunkel"), "OLED"), "st.more.rec_source": ("OBS", "Fog Scout"),
         "st.more.obs_own": (N_("Meine behalten"), N_("Eigenes Profil")),
         "st.update_mode": (N_("Pop-up"), N_("Automatisch"), N_("Aus")),
         "st.more.rec_limit": (N_("Ganze Platte"),)}             # shut; the open list says it in full


def _content_keys(content):
    for c in content:
        kind = c[0]
        if kind in ("hint", "status"):
            yield c[1]
        elif kind == "chips":
            yield from (k for k, _name in c[1])
        elif kind == "fields":
            for f in c[1]:
                yield f[1] + ".label"
                yield f[1]
        elif kind == "buttons":
            yield from (k for k, _short in c[1])
        elif kind == "steps":
            yield c[1]
            for inner in c[2].values():
                yield from _content_keys(inner)


def keys(items):
    """Every key of the UI model the groups / rows ``items`` show, in their order."""
    for it in items:
        if it[0] == "group":
            if it[1]:
                yield it[1]
            yield from keys(it[4])
        elif it[0] == "part":
            if it[2]:
                yield it[2]
            yield from _content_keys(it[3])
        elif it[0] == "item":
            o = it[3]
            yield from o.get("titles", ())
            if o.get("only"):
                yield o["only"]
            if o.get("label"):
                yield o["label"]
            for c in o["c"]:
                if c[0] not in ("go", "page", "words"):
                    yield c[1]
            for name in ("live", "more", "tips"):
                yield from o.get(name, ())
            yield from keys(o.get("sub", ()))


def row_id(item) -> str:
    """What a row is called for settingstate and the page: its first own control, else its name in the model."""
    o = item[3]
    if o.get("id"):
        return o["id"]
    first = next((c[1] for c in reversed(o["c"]) if c[0] in ("check", "combo", "slider", "swatches", "hotkey", "link", "words")), None)
    return first or next(iter(o.get("live", ()) or o.get("tips", ())), None) or (o["c"][0][1] if o["c"] else item[1])


def rows(items, area=None):
    """(area, item) of every row, the ones under another row too."""
    for it in items:
        if it[0] == "tabs":
            for frame, _title, groups in it[1]:
                yield from rows(groups, frame)
        elif it[0] == "group":
            yield from rows(it[4], area)
        elif it[0] == "item":
            yield area, it
            yield from rows(it[3].get("sub", ()), area)


MAP_ROWS = frozenset(row_id(item) for _area, item in rows(MAP))


def gone_names(rows_gone):
    """(title, names of its rows) of what a scope without ``rows_gone`` does not show: an area with nothing left, else each
    row by itself (FSC-0081: the search says where they went)."""
    for _frame, title, groups in SPEC[0][1]:
        items = [(row_id(it), it[1]) for g in groups for it in g[4]]
        names = [name for rid, name in items if rid in rows_gone and name]
        if all(rid in rows_gone for rid, _name in items):
            yield title, names
        else:
            yield from ((name, []) for name in names)


def gone(minimal: bool, region: bool = False) -> frozenset:
    """The rows that are not there with this scope. ``region``: a server region is set (scope.visible)."""
    return scope.HIDDEN_SETTINGS - ({scope.SERVER} if region else set()) if minimal else MAP_ROWS
