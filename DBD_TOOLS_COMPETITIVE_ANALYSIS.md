# Fog Scout – DBD-Tool-Analyse und Competitive Feature Gap Analysis

Stand: 02.12.2026 · Fog Scout 1.57.128 · reine Analyse, es wurde nichts implementiert.

**Markierungen in diesem Bericht**

- **[V]** an der Primärquelle gelesen (Seite, README, API-Antwort)
- **[S]** nur aus Suchtreffer-Auszügen der Quelle (Seite selbst war nicht lesbar)
- **[A]** Eigenangabe des Anbieters, nicht unabhängig geprüft
- **[NV]** nicht verifizierbar

**Grenzen der Analyse**

- Kein Konkurrenzprogramm wurde installiert oder ausgeführt; bewertet wurde aus Seiten, READMEs und
  Store-Einträgen.
- nightlight.gg, die BHVR-Foren und das Overwolf-Forum waren von hier nicht lesbar (403/503).
  NightLight ist deshalb der am schwächsten belegte grosse Konkurrent.
- Fog Scout lief hier nicht mit DBD. Die Bewertung stützt sich auf den Code, auf 62 offscreen
  gerenderte Seiten (`tools/screenshots.py`, mit 60 erzeugten Testrunden) und auf die Tests.
  Aussagen zur Erkennungsqualität im Spiel sind damit nicht belegt.
- Veröffentlichungsdaten der GitHub-Projekte sind „letzter Push“, nicht Release-Daten.

---

## Die 10 wichtigsten Erkenntnisse

1. **Fog Scout hat kein Funktionsdefizit, sondern ein Auffindbarkeits- und Einrichtungsdefizit.**
   Fast alles, was Konkurrenten einzeln anbieten (Map-Callouts, 1v1-Timer, Hook-Zähler, Perks der
   Mitspieler, Winstreak, OBS-Szenenwechsel, Regionswahl), ist vorhanden. Vieles davon ist aber
   standardmäßig aus, hat keine Taste, steht nur im Rechtsklick-Menü und wird im Assistenten nicht
   erwähnt.
2. **Die größte strukturelle Schwäche ist die Abhängigkeit vom Userscript.** Kills, Escapes, Builds,
   Gegner, Embleme, Prestige, Serien und drei Overlay-Diagramme bleiben ohne den manuellen Besuch
   von stats.deadbydaylight.com leer. Die Seite liefert nur die letzten 30 Matches – wer zu spät
   abgleicht, verliert Daten endgültig. Fog Scout warnt davor nicht.
3. **Der Ausweg liegt bereits im Code:** `hookstate` liest Zustand und Hook-Stufe jedes Survivors
   aus dem HUD. Daraus lässt sich das Rundenergebnis (Kills, eigener Escape) ohne Userscript und
   ohne Ergebnisbildschirm ableiten. Kein anderes Tool nutzt diesen Weg für Statistik.
4. **Der einzige Konkurrent mit vergleichbarer Breite ist Fog Companion (Overwolf)** – aktiv,
   kostenlos mit Werbung, mit Community-Hub für Callout-Pakete. Dort ist Fog Scout schwächer: ein
   einziger Kartensatz, kein Import fremder Pakete.
5. **Bei Statistik-Tiefe ist Fog Scout lokal führend** (Ping, Aussetzer, FPS, Wartezeit, Score je
   Kategorie, Builds, Perk-Paare je Runde). Was fehlt und nicht nachbaubar ist: Community-Werte
   (Kill-/Pick-Raten) – NightLight bietet dafür keine Lese-API.
6. **Automatische Ereignis-Clips bietet für DBD niemand verlässlich.** Outplayed hatte 2024 keine
   DBD-Ereignisse; Eklipse wirbt damit, arbeitet aber in der Cloud. Fog Scout erkennt Hooks, Downs
   und Score-Events bereits live, schreibt sie aber nicht als Marken in die Aufnahme.
7. **Mehrere beliebte Konkurrenzfunktionen sind mit den harten Regeln unvereinbar** und sollten es
   bleiben: Bloodweb-Automatik, ReShade-Wechsel je Map, Icon-Packs, TAB selbst drücken,
   Log-Datei-Auswertung.
8. **Live-Daten aus dem Netz (Shrine, Codes, Queue-Zeiten) lohnen nicht:** geringer Nutzen, instabile
   oder undokumentierte Quellen, und sie würden die Regel „kein Internet außer Updates“ aufweichen.
9. **Ein Perk-Nachschlagewerk fehlt, ist aber heikler als es aussieht:** die einzige gepflegte,
   lizenzierte Quelle ist das Wiki (CC BY-NC-SA), mit Pflegeaufwand nach jedem Patch in 7 Sprachen.
10. **Das eigentliche Risiko ist Breite.** Clip-Editor, Bild-Editor, YouTube, Spotify, Claude,
    Rechner, 1v1 und Timer als eigene Seiten – jede weitere Fläche verteuert Wartung und
    verschlechtert die Auffindbarkeit. Die nächsten Schritte sollten verbinden und vereinfachen,
    nicht neue Flächen eröffnen.

---

## 1. Executive Summary

Fog Scout ist nach Funktionsumfang das breiteste regelkonforme DBD-Desktop-Tool, das in dieser
Recherche gefunden wurde. Die Konkurrenz teilt sich in vier Gruppen:

| Gruppe | Vertreter | Verhältnis zu Fog Scout |
|---|---|---|
| Overlay-Suiten | Fog Companion, CrowSight, mehrere neue GitHub-Projekte 2026 | Überschneidung fast vollständig; Fog Scout tiefer bei Statistik und Aufnahme, schwächer bei Kartenpaketen und Einstieg |
| Statistik-Plattformen | NightLight, offizielle Stats-Seite, dbd.tricky.lol | Fog Scout hat keine Community-Daten; dafür lokale Messwerte, die keine Plattform hat |
| Wissens- und Build-Seiten | Otzdarva, Hens, dbd-rando, DbdBuilds, Wiki | Fog Scout hat Rechner und Würfeln, aber kein Nachschlagewerk und keine Build-Bibliothek |
| Regelwidrige Tools | Bloodweb-Automatik, Skill-Check-Bots, Unlocker | bewusst kein Wettbewerb |

Die Empfehlung in einem Satz: **zuerst das Vorhandene zugänglich und unabhängig vom Userscript
machen, dann die bereits erkannten Ereignisse zu einem Rundenbericht und zu Aufnahme-Marken
verbinden** – das ist der Bereich, in dem kein anderes Tool mithalten kann.

Nicht empfohlen werden Community-/Cloud-Funktionen, Live-Daten aus dem Netz, Streamer-Turnier-
Overlays und alles, was Eingaben sendet oder Spieldateien berührt.

---

## 2. Überblick über Fog Scout (Ist-Stand 1.57.128)

### 2.1 Funktionsinventar

| Bereich | Vorhanden |
|---|---|
| Erkennung | Map-Banner per lokalem OCR in 14 Spielsprachen (Lexikon-Scoring), Lobby-Zustand, Killername, Wartezeit, Crossplay-aus, Rundenende, Bloodpoint-Stand und -Limit, Score-Events mit Zählung je Kategorie, Zustand und Hook-Stufe jedes Survivors, Loadouts der Mitspieler aus Pausenmenü und HUD |
| Overlay (10 Elemente) | Karte, Infos, Systemwerte, Heute, Musik, Eingaben, Loadouts, Diagramme (11 Arten), Timer (4 Plätze), 1v1-Anzeigetafel; Anordnen per Ziehen, Layout je Fenstergröße, Vorlagen, Undo, 4 Stile |
| Maps | 46 Maps, 57 Layouts, 7 Kartenstile, eigene Bilder, Notizen je Map und je Killer, Favoriten, Etagen |
| Statistik | 4 Gruppen, 17 Teile: Runden, Rekorde, Serien, Sitzungen, Form, Bloodpoints, Farming, Prestige, Killer, Gegner, Builds, Perk-Paare, Überleben, Maps, Regionen, Wartezeit, System; Filter und CSV-Export |
| Offizielle Daten | Userscript auf stats.deadbydaylight.com, lokale Ablage ohne 30er-Grenze, Verknüpfung mit eigenen Runden |
| Aufnahme | OBS-Aufnahme je Runde, Vorlauf, Clip-Marke/Sofort-Clip, Szenenwechsel, Aufräumen nach Größe |
| Bearbeiten | Clip-Editor mit Zeitleiste, Zensur, Shorts, Montagen, Musikspur, Eingaben-Einblendung; Bild-Editor; YouTube-Upload |
| Rechner | 9 Bereiche mit Diminishing Returns, „bester nächster Perk“, Build-Vergleich; Killer- und Perk-Würfeln |
| Server | Regionswahl über hosts-Datei, Ping je Region, „Verbunden mit“ samt Ping und Aussetzern |
| Verbindungen | OBS, Discord Rich Presence, Spotify (Warteschlange lesen), YouTube, Claude (5 Funktionen, alle auf Klick) |
| Komfort | 7 UI-Sprachen, Befehlspalette, Einrichtungs-Assistent, Sicherungen, Farbthemen, Tray, Autostart, Updater |

### 2.2 Vorhanden, aber schwer zu finden

Dieser Befund ist unabhängig von der Konkurrenz und der wichtigste des Kapitels.

| Befund | Beleg im Code |
|---|---|
| Runde selbst als Sieg/Niederlage werten: nur per Hotkey, ohne Standardtaste, kein Knopf | `streak_win`/`streak_loss` in `config.DEFAULTS` leer |
| Timer- und 1v1-Tasten ohne Standardbelegung | `timer_1..4`, `chase_*` leer |
| F8-Marken als einzelne Clips speichern: nur Rechtsklick | `app_recordings._rec_menu_items` |
| Farming-Gegner markieren: nur Rechtsklick; der Einstellungstext muss das eigens erklären | `_stats_opp_menu_items` |
| Kartenstil für eine einzelne Map: nur Rechtsklick | `qt_maps.style_entries` |
| Claude-Fragen zur Statistik, Sprung zu einer Runde: nur über die Palette | `app_palette` |
| Server und Log ohne eigene Navigationszeile | `qt_common.NAV_HIDDEN` |
| Assistent zeigt 5 von 22 Hotkeys und erwähnt Loadouts, Eingaben, Diagramme, Timer, 1v1, Hook-Zeile, Rechner, Editor, Notizen, Kartenstile und Palette nicht | `qt_pages.SETUP`, `SETUP_HOTKEYS` |
| Standardmäßig aus: Loadouts, Eingaben, Diagramme, Timer, 1v1, Hook-Zeile, „Verbunden mit“, Aufnahme, alle Verbindungen | `config.DEFAULTS` |
| Discord, Spotify, YouTube, Claude brauchen je eine eigene Entwickler-ID oder einen Key | `docs/regeln/*.md` |
| Endgame-Collapse-Balken wird erkannt, aber nur in der Diagnose gezeigt | HISTORY 1.57.123 |
| Score einer fertigen Aufnahme nachzählen gibt es nur als Entwicklerwerkzeug | `tools/score_round.py` |

Dass vieles standardmäßig aus ist, ist für Stabilität und Datenschutz richtig. Das Problem ist,
dass nichts den Nutzer später darauf hinweist.

### 2.3 Beobachtungen an der gerenderten Oberfläche

- **Statistik ohne Userscript:** Die Seite „Builds“ zeigt drei leere Tabellen und einen Satz mit
  Verweis auf „Userscript Version 3“. Ein neuer Nutzer sieht hier ein kaputt wirkendes Programm.
- **Übersicht:** Die Kachel „Stats-Seite – nicht eingerichtet – Einrichten …“ ist gut platziert,
  sagt aber nicht, was man dadurch bekommt.
- **Rechner:** inhaltlich stark, aber über 2 600 Pixel hoch mit 12 Kästen auf einer Seite.
- **Navigation:** 9 Zeilen; „1v1“ und „Timer“ sind eigene Seiten für je ein Overlay-Element,
  während Server und Log versteckt sind.
- Die Kacheln der Maps-Seite waren im Offscreen-Bild leer. Das liegt vermutlich am Rendern ohne
  Wartezeit für den Bildlader und ist kein belegter Fehler.

### 2.4 Echte Alleinstellungsmerkmale

In keinem untersuchten Tool gefunden:

- Score-Events live lesen und je Kategorie zählen (`scoreevents`, `scorecount`)
- Verbundener Spielserver mit Region, Ping und Aussetzern je Runde, gespeichert im Verlauf
- Systemwerte und FPS je Runde im Verlauf
- Rechner mit Diminishing Returns über 9 Bereiche und „bester nächster Perk“
- Aufnahme je Runde mit sprechendem Dateinamen plus eigenem Editor (Zensur, Shorts, Montagen)
- Perk-Paar- und Build-Auswertung aus den eigenen offiziellen Matches
- Loadouts der Mitspieler ohne eigenen Tastendruck (Konkurrenten drücken TAB selbst oder verlangen es)
- Farming-Erkennung und getrennte Farming-Statistik
- Dokumentierte Regelkonformität mit Wächter-Tests, keine Telemetrie, keine Konten

---

## 3. Übersicht aller relevanten DBD-Tools

Status: **aktiv** = Änderung in den letzten ~6 Monaten · **ruhend** = funktioniert laut Quelle,
keine aktuelle Pflege · **eingestellt** · **unklar**.

### 3.1 Desktop-Programme

| Tool | Art | Status | Datenweg | Preis |
|---|---|---|---|---|
| Fog Companion (Overwolf) | Overlay-Suite | aktiv, v2.2.12 vom 12.11.2026, ~20 000 Downloads [V] | eigene Screenshots, lokal [A] | frei mit Werbung |
| CrowSight | Overlay-Suite | aktiv [V] | „liest keinen Spielspeicher“ [A], Methode [NV] | frei / 19,99 € einmalig |
| NightLight Desktop | Statistik-Upload, Icon-Packs | vermutlich aktiv [S] | Screenshot des Ergebnisbildschirms, Upload | Spenden, Details [NV] |
| LucaFontanot/dbd-map-overlay | Map-Overlay | aktiv, Push 24.10.2026, 48 Sterne [V] | PaddleOCR auf Ladebildschirm | frei, Apache-2.0 |
| H4RDC0RN/dbd-overlay | Map-Overlay + ReShade | ruhend, Push 04/2026 [V] | Screenshot + OCR | frei |
| erktiky/DBDMap, AutoReShade | Map-Overlay + ReShade | aktiv 2026 [V] | Tesseract | frei |
| locked72/DBDOverlayRust | Overlay-Suite | aktiv, Push 01.12.2026 [V] | DXGI + Windows-OCR [A] | unklar |
| ameljavaid/dbd-clock-overlay | Overlay + Ton-Untertitel | aktiv, Push 01.12.2026 [V] | Windows-OCR, Lautsprecher-Ton | frei, MIT |
| YashaFX/DBDPerkOverlay | Perks der Mitspieler | aktiv [V] | OpenCV-Gesichtsabgleich; drückt TAB selbst | frei |
| olm1ghty/dbd-hook-counter | Hook-Zähler automatisch | ruhend, v1.3, Push 03/2026 [V] | HUD-Pixel (Emgu.CV) | frei |
| kylestarrtech/DBD-Hook-Counter u. a. | Hook-Zähler per Taste | unklar | Handeingabe | frei |
| BrokenAnarchist/DBD-Winstreak-Tracker | Serien für OBS | unklar | Handeingabe | frei |
| crweul/make-your-choice | Regionswahl | ruhend, Push 07/2026, 40 Sterne [V] | hosts-Datei | frei, GPL-3.0 |
| y0f, Kinuseka, wraithy Region Changer | Regionswahl | gemischt [V] | hosts-Datei | frei |
| FogForge | Icon-Packs | aktiv [V] | ersetzt Icon-Dateien im Spielordner [A] | frei, MIT |
| BloodEmporium, AutoBloodWeb | Bloodweb-Automatik | aktiv, 188 Sterne [V] | Bilderkennung + simulierte Klicks | frei |
| Dead by Skill Check (Steam) | Skill-Check-Trainer | eingestellt, aus dem Store genommen [V] | – | frei |
| DBD Killer Helper (itch.io) | Timer, Zähler | eingestellt 12/2021 [V] | Handeingabe | frei |
| Outplayed, Medal, Eklipse | Aufnahme, Auto-Clips | aktiv | generisch; DBD-Ereignisse [NV] | frei bis 39,99 $/Monat (Eklipse) |

### 3.2 Websites

| Seite | Art | Status | Datenquelle |
|---|---|---|---|
| stats.deadbydaylight.com | offizielle Statistik und Match-Historie | aktiv [V] | BHVR-Backend, Anmeldung nötig |
| NightLight (nightlight.gg) | Community-Statistik, Profile, Shrine, Icon-Packs, Build Challenge | aktiv [S] | hochgeladene Ergebnisbildschirme, Steam-Statistik |
| dbd.tricky.lol | Spielerstatistik, Shrine, Rift, Perk-Daten, offene JSON-API | aktiv, aber von hier einmal lesbar, einmal 403 | Steam-Statistik, Spieldaten (Herkunft [NV]) |
| otzdarva.com (+ Builds, Add-on-Tierliste) | Builds, Tierlisten, Charakterinfos | aktiv, Stand 10.3.0 [V] | redaktionell |
| hens333.com | Callout-Karten, Builds, Build-Maker, Tierliste | aktiv [V] | redaktionell |
| dbd-rando.com | Loadout-Zufallsgenerator mit OBS-Overlay | aktiv, 10.3.0 [V] | von Hand gepflegt |
| dbdbuilds.com | Community-Builds, Tierlisten | erreichbar, Stand [NV] | Community |
| deadbyqueue.com | Wartezeiten je Region, Map-Wahrscheinlichkeiten | Seite lädt, Daten luden nicht [V] | nicht genannt |
| deadbydaylight.wiki.gg | Nachschlagewerk, Datentabellen | aktiv | Community, CC BY-NC-SA |
| dbd.lucaservers.com u. a. | Skill-Check-Simulatoren | erreichbar [V] | – |
| perkroulette.com, dennisreep.nl, dbd.build, dbdbuilder.net | Zufallsgeneratoren, Builder | [NV] – von hier nicht erreichbar | – |

### 3.3 Erweiterungen, Bots, Mobil

| Tool | Art | Status |
|---|---|---|
| Bloodpoint-Farming/dbd-detailed-match-history | Userscript für die offizielle Stats-Seite: Score je Kategorie, BP/Stunde, Zeit zwischen Matches | Push 07/2026, MIT [V] |
| bephi8101/DBDMatchExporter | Browser-Erweiterung: archiviert die offizielle Match-Historie lokal | Push 11/2026 [S], README bei Gegenprüfung nicht lesbar |
| DBD Tooltips (dbdtwitch.com) | Twitch-Erweiterung: Zuschauer sehen Perk-Beschreibungen | aktiv [V] |
| Silk Perks | Twitch-Erweiterung, Build von Hand | neu 2026 [V] |
| EntityBot, Sable Bot, DBDStats, nightlight-notifier | Discord-Bots: Shrine, Perk-Suche, Zufalls-Build | gemischt, teils [NV] |
| fila-dbd | Twitch-Chat: Warteschlange für Charakterwünsche | aktiv [V] |
| DBD Hub, The Entity's Wiki, DBDCodes, EntityDex | Mobil-Apps: Perks, Codes, Shrine | klein, Funktionen teils [NV] |

### 3.4 Eingestellt oder regelwidrig (nur dokumentiert)

- **Log-Datei-Auswertung:** MakeLobbiesEvenBetter (archiviert 2022), DbD-Log-Parser (2020),
  JackTruskowski/DBD_Stats (2018). Seit dedizierten Servern weitgehend nutzlos.
- **Private BHVR-API:** OutOfBears/DBD-API (archiviert 2022), DBD-Queue-Pool-Tracker (README warnt
  selbst vor Sperre).
- **Cheats:** Skill-Check-Bots, Unlocker, Speicher-ESP. Kein Vergleichsmaßstab.
- **Alte Seiten:** „DBD Stats“ (abgeschaltet [S]), dbd.fit/dbd.gg (2018), Nerd's Toolbox (aufgegeben).

---

## 4. Detaillierte Analyse der Konkurrenz

### 4.1 Fog Companion (Overwolf) – der direkteste Konkurrent

- **Funktionen [V]:** automatische Map-Callouts mit mehreren Paketen und Prioritätsreihenfolge,
  Map-Browser im Spiel, 1v1-Timer („startet beim Opener, stoppt beim Down“, eigene Opener für
  Blight und Nurse), OBS-Szenenwechsel für Lobby/Laden/Trial, Web-Hub mit Paket-Studio und
  HTML/CSS-Themen für den Timer.
- **Warum es an einer Stelle besser ist:** Der Hub löst das Inhaltsproblem. Callout-Karten veralten
  mit jedem Map-Umbau; dort pflegen viele Autoren, bei Fog Scout einer.
- **Schwächen:** läuft nur in Overwolf mit Werbung und Discord-Anmeldung; keine Statistik, keine
  Aufnahme, keine Loadouts; nur 4 Bewertungen.
- **Bedeutung:** Fog Scout muss beim Einstieg (Installation → erste Karte im Spiel) mindestens so
  reibungslos sein und sollte fremde Pakete wenigstens importieren können.

### 4.2 CrowSight

- **Funktionen [V]:** frei 1v1-Timer, Fadenkreuz, Endurance-/Elusive-Timer; gegen 19,99 € Serien-
  Zähler, Statistik, Perk-/Killer-Würfeln, Perk-Overlay, Scrim-Builds, Turnier- und Liga-Overlays,
  Map-Callouts.
- **Einordnung:** Fog Scout bietet fast den ganzen Premium-Umfang kostenlos. Das Preisschild zeigt,
  dass Spieler für Serien-Zähler und Map-Callouts zahlen – also für Dinge, die bei Fog Scout
  teilweise versteckt sind.
- **Nicht übernehmen:** Fadenkreuz (Zielhilfe für Fernkampf-Killer, Grauzone), Turnier-Overlays
  (andere Zielgruppe).

### 4.3 NightLight

- **Funktionen [S]:** Statistik aus Ergebnisbildschirm-Screenshots mit Bilderkennung; Perk-, Killer-,
  Map- und Build-Raten der Community; Profile; Mitspieler markieren; Shrine mit Archiv; Build
  Challenge mit Bestenliste; Serien; über 1 300 Icon-Packs; Desktop-Programm, das den
  Ergebnisbildschirm selbst aufnimmt und hochlädt.
- **API [V]:** dokumentiert ist nur `POST /upload` mit eigenem Schlüssel. Keine Lese-Endpunkte für
  Raten.
- **Warum es besser ist:** Der Ergebnisbildschirm zeigt alle fünf Spieler mit Perks, Add-ons und
  Punkten. Das ist mehr, als Fog Scouts Userscript-Whitelist über andere Spieler zulässt, und es
  braucht keinen Browser.
- **Schwächen:** funktioniert laut Nutzerbericht nicht mit Icon-Packs [S]; alles liegt auf einem
  fremden Server; Screenshots enthalten Spielernamen.
- **Bedeutung:** Community-Raten sind für Fog Scout nicht erreichbar. Ein Upload dorthin wäre eine
  neue Ausnahme von „kein Upload“ und würde Spielernamen versenden – nicht empfohlen.

### 4.4 Offizielle Stats-Seite und ihre Helfer

- **Seite [V]:** Statistik seit 01.09.2020, tägliche Aktualisierung gegen 10:30 UTC, „Recent Match
  History“ sofort nach dem Match, 9 Sprachen, keine API und kein Export. Start am 17.06.2025 [S].
- **Grenze:** nur die letzten 30 Matches (so steht es auch in Fog Scouts eigenem Einstellungstext),
  Zeitfenster rund 90 Tage [S].
- **dbd-detailed-match-history [V]:** zeigt auf der Seite selbst Score je Kategorie, BP/Stunde und
  die Zeit zwischen Matches (Queue, Lobby, Abrechnung).
- **Einordnung:** Fog Scouts Ansatz ist derselbe und geht weiter (dauerhafte lokale Ablage,
  Verknüpfung mit Ping, Map, Aufnahme). Der Nachteil ist rein organisatorisch: Der Nutzer muss
  daran denken.

### 4.5 Die neue Welle kleiner Overlay-Projekte (2026)

DBDOverlayRust, dbd-clock-overlay, AutoBloodWeb, Genesiith/DBDMap und HiHarmee/dbd-1v1-timer
bündeln fast dasselbe: Map-Uhr, Perks der Mitspieler, 1v1-Timer, DS-Timer. Bemerkenswert daran:

- **Erster-Treffer-Zwischenzeit und Chase-Verlauf** (DBDOverlayRust) – Fog Scout speichert Chases,
  aber ohne Zwischenzeit.
- **Aufgedeckte Hex-Namen per OCR** (DBDOverlayRust).
- **Ton als zweiter Sensor** (dbd-clock-overlay „Sound Captions“): Untertitel für Spielgeräusche mit
  Richtung, gedacht für Hörgeschädigte. Technisch originell; für Fog Scout wäre das Mitschneiden
  des Lautsprecher-Tons eine neue Datenquelle, die eine eigene Entscheidung bräuchte.
- **Diagnose-Befehl `--doctor`** (DBDMap) – Fog Scout hat mit Selbsttest und „Diagnose kopieren“
  mehr.

Die meisten dieser Projekte sind wenige Wochen alt, ohne Lizenz und ohne Tests. Sie zeigen, was
Spieler wollen, sind aber keine dauerhafte Konkurrenz.

### 4.6 Automatischer Hook-Zähler (olm1ghty)

- **Funktionen [V]:** Hook-Stufen je Survivor aus dem HUD, optional DS-, OTR- und Endurance-Timer
  nach dem Abhängen, blendet in Menüs aus, Handmodus als Rückfall; braucht Fenster-Vollbild und von
  Hand eingestellte UI-Skalierung.
- **Einordnung:** Fog Scout hat dasselbe (`hookstate`, `timers_auto_unhook`) – aber als Schalter
  im Reiter eines Elements, das selbst standardmäßig aus ist.

### 4.7 Wissens- und Build-Seiten

- **Otzdarva:** durchsuchbare Build-Bibliothek, Charakterblätter, Add-on-Tierliste mit Kommentar je
  Add-on und empfohlenen Paarungen.
- **Hens:** Callout-Karten (die Quelle der dunklen Karten in Fog Scout), 88 Killer-Builds, Build-
  Maker mit Kurzlink.
- **dbd-rando:** Zufalls-Loadout mit Ein-/Ausschlusslisten, Teilen-Codes, Verlauf, OBS-Overlay.
- **Einordnung:** Redaktionelle Inhalte kann ein Einzelprojekt nicht pflegen. Sinnvoll ist höchstens
  ein Link aus dem Programm heraus, kein Nachbau.

### 4.8 Aufnahme und Auto-Clips

- **Outplayed:** DBD wird unterstützt; Nutzer baten im Mai 2024 um Ereignisse für Hooks, Chases und
  Kills, ohne Antwort [V]. Aktueller Stand [NV].
- **Eklipse:** wertet Streams in der Cloud aus, wirbt mit „escapes, hooks & jumpscares“; welche
  Ereignisse tatsächlich erkannt werden, ist [NV].
- **Einordnung:** Hier ist eine echte Lücke im Markt. Fog Scout hat die Erkennung (Hooks, Downs,
  Score-Events, Eingaben, Lautstärke) und die Aufnahme im selben Programm.

---

## 5. Vollständiger Feature-Vergleich

Ähnliche Funktionen mehrerer Tools sind zusammengefasst.

### 5.1 Im Match

| Tool | Funktion | Beschreibung | In Fog Scout vorhanden? | Qualität in Fog Scout | Verbesserungspotenzial |
|---|---|---|---|---|---|
| Fog Companion, dbd-map-overlay, CrowSight u. a. | Automatische Map-Callouts | Kartenname per OCR, Karte als Overlay | Vollständig vorhanden | Hoch: 14 Sprachen, mehrere Frames, Schutz vor Fehlalarm | gering |
| Fog Companion, dbd-map-overlay | Mehrere Callout-Pakete, Community-Karten | Pakete verschiedener Autoren wählbar | Teilweise vorhanden | Ein Kartensatz in 7 Farbstilen, eigene Bilder nur je Map einzeln | hoch: Paket-Import |
| Fog Companion | Map-Browser im Spiel | Karte von Hand wählen | Vollständig vorhanden | Hotkeys vor/zurück, Maps-Seite, Palette | gering |
| Fog Companion, CrowSight, DBDOverlayRust | 1v1-/Chase-Timer | Zeit je Spieler, Stopp beim Down | Vollständig vorhanden | Gut, aber Tasten unbelegt und Element aus | mittel: Einstieg |
| DBDOverlayRust | Chase-Verlauf mit Erster-Treffer-Zeit | Zwischenzeit beim ersten Treffer | Teilweise vorhanden | Chases gespeichert, keine Zwischenzeit | gering, Nische |
| olm1ghty, DBDOverlayRust | Automatischer Hook-Zähler | Hook-Stufen aus dem HUD | Vollständig vorhanden | Vorhanden, aber doppelt versteckt | mittel: Einstieg |
| olm1ghty, CrowSight, AutoBloodWeb | DS-/OTR-/Endurance-Timer | Countdown nach dem Abhängen | Vollständig vorhanden | 5 Vorlagen + eigene, automatisch beim Abhängen | gering |
| DBDPerkOverlay, DBDOverlayRust, dbd-clock-overlay | Perks der Mitspieler am HUD | aus dem TAB-Bildschirm gelesen | Vollständig vorhanden | Stärker: auch Items, Add-ons, Opfergaben; ohne eigenen Tastendruck | gering |
| DBD Tooltips, lauralex/dbdoverlay | Perk-Beschreibung einblenden | Text zum erkannten Icon | Nicht vorhanden | – | mittel, siehe 6 |
| DBDOverlayRust | Aufgedeckte Hex-Namen | OCR der Einblendung | Nicht vorhanden | – | gering |
| CrowSight, AutoBloodWeb | Fadenkreuz | festes Fadenkreuz in der Bildmitte | Nicht vorhanden | – | nicht empfohlen |
| DBDMap, AutoReShade, dbd-overlay | ReShade-Preset je Map | schreibt `ReShade.ini`, drückt Taste | Nicht vorhanden | – | regelwidrig |
| dbd-clock-overlay | Ton-Untertitel mit Richtung | klassifiziert Spielgeräusche | Nicht vorhanden | – | eigene Entscheidung nötig |
| – | Score-Events live zählen | Punkte je Kategorie bis zum Limit | Vollständig vorhanden | Alleinstellungsmerkmal | – |
| – | Server, Ping, Aussetzer im Spiel | aus Paketköpfen | Vollständig vorhanden | Alleinstellungsmerkmal; braucht Admin-Rückfrage | – |
| – | Systemwerte, FPS, Musik, Eingaben | HUD-Karten | Vollständig vorhanden | Gut, vier Ansichten | – |

### 5.2 Nach dem Match und langfristig

| Tool | Funktion | Beschreibung | In Fog Scout vorhanden? | Qualität in Fog Scout | Verbesserungspotenzial |
|---|---|---|---|---|---|
| NightLight | Ergebnis je Match automatisch | aus dem Ergebnisbildschirm | Vorhanden, aber deutlich verbesserungswürdig | Nur über Userscript und Browser-Besuch; sonst Handwertung per unbelegtem Hotkey | sehr hoch |
| NightLight | Daten über alle 5 Spieler (Perks, Add-ons) | aus dem Ergebnisbildschirm | Teilweise vorhanden | Mitspieler-Loadouts nur live, nicht gespeichert; Gegner nur Charakter/Status | bewusst begrenzt (Regeln) |
| Offizielle Seite | Lebenszeit-Statistik über alle Plattformen | BHVR-Backend | Nicht vorhanden | Fog Scout zählt erst ab Installation | nicht nachbaubar |
| NightLight | Community-Raten (Kill, Pick, Map) | Summe aller Uploads | Nicht vorhanden | – | nicht erreichbar (keine Lese-API) |
| NightLight, CrowSight, Winstreak-Tracker | Serien-Zähler | Siege in Folge, je Killer | Vollständig vorhanden | Gut (ab 3K, je Killer), hängt an offiziellen Daten oder Handwertung | hoch über automatische Wertung |
| MatchExporter, dbd-detailed-match-history | Offizielle Historie archivieren, BP/Stunde | Userscript/Erweiterung | Vollständig vorhanden | Stärker (Verknüpfung mit eigenen Runden) | hoch: Erinnerung vor der 30er-Grenze |
| NightLight | Build-Statistik | Ergebnis je Build | Vollständig vorhanden | Tiefer (Perk-Paare, mit/ohne-Vergleich), aber nur eigene Daten | gering |
| NightLight, tricky | Öffentliche Profile, Bestenlisten | Server | Nicht vorhanden | – | nicht empfohlen |
| – | Wartezeit, Regionen, Ping, FPS je Runde | lokal gemessen | Vollständig vorhanden | Alleinstellungsmerkmal | – |
| – | Persönliche Auswertung in Worten | „wo verliere ich“ | Teilweise vorhanden | Nur als Claude-Frage mit eigenem Key | hoch: regelbasiert, lokal |
| – | Rundenbericht mit Zeitachse | Ereignisse einer Runde | Nicht vorhanden | Daten liegen verteilt vor | hoch |

### 5.3 Builds, Perks, Wissen

| Tool | Funktion | Beschreibung | In Fog Scout vorhanden? | Qualität in Fog Scout | Verbesserungspotenzial |
|---|---|---|---|---|---|
| Wiki, tricky, Otz, Mobil-Apps | Perk-/Add-on-Nachschlagewerk | Beschreibungstexte, Suche | Nicht vorhanden | Nur Zahlen für 87 Perks im Rechner | mittel, Pflege teuer |
| dbd-rando, NightLight, CrowSight | Zufalls-Build | mit Ein-/Ausschluss, Teilen, Verlauf | Vorhanden, aber deutlich verbesserungswürdig | Killer-Runde und 4 Perks, nur Anzeige | mittel, kleiner Aufwand |
| Otz, Hens, DbdBuilds | Build-Bibliothek, Tierlisten | redaktionell | Nicht vorhanden | – | nicht empfohlen |
| Hens, DbdBuilds | Build-Maker mit Teilen-Link | Kurzlink | Nicht vorhanden | Rechner merkt „Build A“ nur zum Vergleich | gering |
| Generator Calculator, Nerd's Toolbox | Rechner | Reparaturzeit | Vollständig vorhanden | Weit überlegen | Seite straffen |
| NightLight, tricky, Bots | Shrine of Secrets, Codes | Live-Daten | Nicht vorhanden | – | nicht empfohlen |
| tricky | Rift-/Tome-Inhalte | Live-Daten (dort veraltet) | Nicht vorhanden | – | nicht empfohlen |
| Dead by Queue | Wartezeiten je Region, Map-Wahrscheinlichkeit | Fremddienst | Teilweise vorhanden | Eigene Wartezeit nach Wochentag × Uhrzeit, lokal | bewusst nicht |

### 5.4 Aufnahme, Streaming, Komfort

| Tool | Funktion | Beschreibung | In Fog Scout vorhanden? | Qualität in Fog Scout | Verbesserungspotenzial |
|---|---|---|---|---|---|
| Outplayed, Medal | Aufnahme je Match | automatisch | Vollständig vorhanden | Gut, braucht OBS und Einrichtung | Einrichtung |
| Eklipse, Outplayed (gewünscht) | Automatische Ereignis-Clips | Hooks, Kills, Escapes | Teilweise vorhanden | Marken nur von Hand (F8); Editor findet Stellen über Tasten und Lautstärke | hoch: Ereignis-Marken |
| Medal, Eklipse | Schnitt, Hochformat, Upload | Editor | Vollständig vorhanden | Stark, lokal | gering |
| Fog Companion, DBDMap | OBS-Szenenwechsel | Lobby ↔ Match | Vollständig vorhanden | Gleichwertig | – |
| dbd-rando, Winstreak-Tracker | OBS-Quelle für Zuschauer | Text/Bild | Teilweise vorhanden | Overlay als OBS-Bildquelle | gering |
| DBD Tooltips, CrowSight | Twitch-Erweiterung, Turnier-Overlay | für Zuschauer | Nicht vorhanden | – | nicht empfohlen |
| Make Your Choice u. a. | Regionswahl | hosts-Datei | Vollständig vorhanden | Stärker (Backup, Ping, verbundener Server) | Seite sichtbarer machen |
| NightLight, FogForge | Icon-Packs | Spieldateien ersetzen | Nicht vorhanden | – | regelwidrig |
| BloodEmporium | Bloodweb-Automatik | simulierte Klicks | Nicht vorhanden | – | regelwidrig |
| Fog Companion | Installation in einem Schritt | Store | Teilweise vorhanden | Setup vorhanden, unsigniert; Verbindungen brauchen eigene IDs | hoch |
| Mobil-Apps | Begleiter auf dem Telefon | Perks, Codes | Nicht vorhanden | – | nicht empfohlen |

---

## 6. Feature-Gaps in Fog Scout

### 6.1 Fehlt vollständig

| Lücke | Bewertung |
|---|---|
| Rundenergebnis ohne Userscript | wichtigste Lücke; Lösung liegt im eigenen Code (HUD-Zustand) |
| Rundenbericht mit Zeitachse | neu, hoher Wert, Daten vorhanden |
| Ereignis-Marken in der Aufnahme | hoher Wert, geringer Zusatzaufwand |
| Auswertung in Worten ohne KI | hoher Wert, mittlerer Aufwand |
| Import fremder Callout-Pakete | mittlerer Wert, überschaubar |
| Perk-Nachschlagewerk | mittlerer Wert, hohe Pflege |
| Community-Raten, Lebenszeit-Statistik | nicht erreichbar |
| Shrine, Codes, Rift | bewusst nicht |

### 6.2 Vorhanden, aber unnötig kompliziert

- **Offizielle Match-Daten:** Userscript-Manager installieren, Skript einfügen, in Chrome „Allow User
  Scripts“ einschalten, anmelden, regelmäßig besuchen. Keine Erinnerung, keine Anzeige „seit dem
  letzten Abgleich n Runden“.
- **Sieg/Niederlage von Hand:** nur per Hotkey ohne Standardtaste.
- **Timer, 1v1, Hook-Zeile:** Element einschalten, Tasten belegen, Unterschalter finden.
- **Discord Rich Presence:** eigene Anwendung im Entwicklerportal anlegen.
- **Rechner:** alles auf einer sehr langen Seite.

### 6.3 Bei anderen besser gelöst

- **Karteninhalte:** Fog Companion und dbd-map-overlay bieten Auswahl zwischen Autoren.
- **Erststart:** Fog Companion zeigt nach der Installation ohne weitere Schritte die erste Karte.
  Fog Scouts Assistent hat acht Schritte, von denen vier optional sind.
- **Zufalls-Build:** dbd-rando mit Ausschlüssen, Verlauf und Teilen.

### 6.4 Wo Fog Scout mit besserer Umsetzung übertreffen kann

- **Ergebnis-Erfassung:** NightLight braucht Upload und Standard-Icons; Fog Scout könnte lokal aus
  dem HUD werten und mit den offiziellen Daten gegenprüfen.
- **Auto-Clips:** Cloud-Dienste raten aus Ton und Chat; Fog Scout kennt die Ereignisse sekundengenau.
- **Persönliche Statistik:** Plattformen kennen weder Ping noch FPS noch Wartezeit.

---

## 7. Funktionen mit besonders hohem Nutzwert

Bewertung 1–10. Bei Aufwand, Wartung und Risiko ist **niedriger besser**.

### 7.1 Abgleich der offiziellen Daten absichern

- **Was:** Zähler „n Runden seit dem letzten Abgleich“ auf Übersicht und Statistik; Meldung ab etwa
  20 Runden; Leerzustände der Statistik erklären, was fehlt und wie man es bekommt;
  `official_open_after_dbd` im Assistenten als empfohlene Wahl.
- **Nutzwert:** Verhindert endgültigen Datenverlust jenseits von 30 Matches. Betrifft jeden Nutzer
  der Statistik bei jeder längeren Sitzung.
- **Wettbewerb:** Kein Vorteil nach außen, aber Voraussetzung dafür, dass die Statistik überhaupt
  als Stärke wahrgenommen wird.
- **Machbarkeit:** Alle Zahlen liegen vor (`official.detection`, Rundenverlauf). Keine neue Quelle.
- **Risiko:** gering; die Seite darf weiterhin nie geöffnet werden, während DBD läuft.

### 7.2 Rundenergebnis aus dem HUD

- **Was:** Am Rundenende den letzten sicheren Zustand je Survivor aus `hookstate` auswerten: als
  Killer die Zahl der Toten, als Survivor der eigene Zustand. Ergebnis als „vorläufig“ speichern,
  bis offizielle Daten es bestätigen oder ersetzen.
- **Nutzwert:** Serien, „Heute“, Kills je Map/Killer und drei Diagramme funktionieren ohne Browser.
- **Wettbewerb:** Macht die Handwertung und für viele Nutzer das Userscript überflüssig; kein
  anderes Tool wertet so.
- **Machbarkeit:** Erkennung existiert; neu ist die Entscheidung am Rundenende und das Feld im
  Verlauf (`Round.verdict` gibt es schon).
- **Risiko:** Genauigkeit unbekannt. Vorteil: Die offiziellen Daten sind die Wahrheit, gegen die
  sich die Trefferquote auf den vorhandenen Runden messen lässt, bevor die Funktion sichtbar wird.
  Tod in den letzten Sekunden und Trennungen sind die wahrscheinlichen Fehlerfälle.
- **Abgrenzung zu Verworfenem:** „Kill-/Escape-Rate aus dem Ergebnisbildschirm“ wurde verworfen.
  Dieser Vorschlag liest keinen Ergebnisbildschirm, sondern nutzt eine seit 1.57.121 vorhandene
  Lesung. Die Entscheidung liegt trotzdem bei Saru.

### 7.3 Vorhandenes sichtbar machen

- **Was:** Knöpfe für alles, was nur im Rechtsklick-Menü steht; Sieg/Niederlage als Knopf in
  „Letzte Runden“ und in der Übersicht; Standardtasten oder ein Hinweis „noch keine Taste“ bei
  Timer und 1v1; eine Karte „Noch nicht ausprobiert“ auf der Übersicht, die ungenutzte Elemente
  einzeln vorstellt und nach dem Wegklicken nicht wiederkommt.
- **Nutzwert:** Jede bereits bezahlte Entwicklungsstunde zahlt sich erst aus, wenn die Funktion
  gefunden wird.
- **Machbarkeit:** nur GUI; `tooltip`, `SPECS` und i18n in 7 Sprachen sind der Aufwand.
- **Risiko:** die Übersicht darf nicht zur Werbefläche werden – eine Karte, eine Funktion.

### 7.4 Ereignis-Marken in der Aufnahme

- **Was:** Hook, Abhängen, Down, Chase-Ende und große Score-Events mit Aufnahmezeit in eine
  Begleitdatei neben dem Video schreiben (wie `<Video>.inputs.json`). Der Editor zeigt sie als
  Marken und in „Momente“.
- **Nutzwert:** Wer aufnimmt, sucht danach die Stellen. Heute geht das nur über F8 im Spiel.
- **Wettbewerb:** Das ist die Funktion, die Outplayed-Nutzer seit 2024 fordern.
- **Machbarkeit:** `Recorder.rec_position` liefert die Zeit; `moments.find` bekommt eine vierte Art.
- **Risiko:** gering, weil nichts automatisch geschnitten oder gelöscht wird.
- **Abgrenzung zu Verworfenem:** „Automatische Highlight-Erkennung“ wurde verworfen, als es die
  Hook- und Score-Lesung noch nicht gab. Hier entstehen nur Marken, keine Clips.

### 7.5 Regelbasierte Auswertung

- **Was:** Eine Karte mit wenigen Sätzen aus den eigenen Daten, jeweils mit Stichprobengröße:
  schwächste und stärkste Map je Killer, Trend der letzten 20 gegen die 20 davor, beste Spielzeit
  nach Wartezeit, Zusammenhang von Ping/Aussetzern und Ergebnis. Nur ab einer Mindestzahl Runden.
- **Nutzwert:** 17 Statistik-Teile beantworten viele Fragen, stellen aber keine.
- **Machbarkeit:** `dashboard`, `records` und `statsclaude.summary` liefern die Gruppen bereits.
- **Risiko:** Scheingenauigkeit bei kleinen Stichproben; deshalb harte Untergrenzen und keine
  Kausalbehauptungen.

---

## 8. Neue, innovative Funktionsideen

In keinem untersuchten Tool gefunden.

### 8.1 Rundenbericht

Eine Seite je Runde: Map, Dauer, Zeitachse mit Hooks, Chases, Score-Verlauf, Ping-Aussetzern und
FPS-Einbrüchen, darunter das offizielle Ergebnis und ein Knopf „in der Aufnahme an diese Stelle
springen“. Alle Bausteine werden heute schon gespeichert oder erkannt; es fehlt nur die Ansicht.
Das ist die Funktion mit dem größten Abstand zur Konkurrenz, weil sie Erkennung, Verlauf,
Messwerte und Aufnahme voraussetzt – genau die Kombination, die nur Fog Scout hat.

### 8.2 Selbstmessung der Erkennung

Die offiziellen Daten als Prüfmaß für die eigene Erkennung: Trefferquote der Map-Erkennung, der
Rollen-Erkennung und (nach 7.2) des Ergebnisses als eine Zeile in „Über“ oder im Log. `official.
detection` rechnet einen Teil davon schon. Nutzen: Vertrauen, und ein objektiver Wert nach jedem
DBD-Patch.

### 8.3 Verbindungsqualität als Erklärung

„In Runden mit Aussetzern über x ms war deine Kill-Rate y statt z“ – nur Fog Scout kennt beide
Seiten. Teil von 7.5, aber als eigene Idee erwähnenswert, weil sie eine Frage beantwortet, die
Spieler ständig stellen und kein Tool beantworten kann.

### 8.4 Notizen aus der Runde heraus

Map- und Killer-Notizen gibt es. Neu wäre eine Taste „Notiz zu dieser Runde“ nach dem Match
(ein Satz, landet im Rundenbericht und optional in der Map-Notiz). Kleiner Aufwand, passt zum
Rundenbericht, sollte aber erst mit ihm kommen.

### 8.5 Build-Vorschlag aus den eigenen Daten

Würfeln mit Gewicht: „ein Build, den du auf diesem Killer noch nie gespielt hast“ oder „dein bestes
Perk-Paar plus zwei zufällige“. Verbindet `shuffle` und `builds`. Spielerisch, geringer Aufwand,
aber nur mit offiziellen Daten sinnvoll – deshalb nachrangig.

---

## 9. Kritische Bewertung nicht empfehlenswerter Funktionen

| Funktion | Bei wem | Warum nicht |
|---|---|---|
| Bloodweb-Automatik | BloodEmporium, AutoBloodWeb | Eingaben ans Spiel; das README von AutoBloodWeb nennt den EULA-Verstoß selbst |
| ReShade-Preset je Map | DBDMap, AutoReShade | schreibt in den Spielordner und drückt eine Taste |
| Icon-Packs | NightLight, FogForge | ersetzt Spieldateien; ein Steam-Moderator nennt es „not condoned“ [S] |
| TAB selbst drücken | DBDPerkOverlay | Eingabe ans Spiel; Fog Scout kommt ohne aus |
| Fadenkreuz | CrowSight, AutoBloodWeb | Zielhilfe, die das Spiel nicht vorsieht; Regel-Grauzone ohne belegte BHVR-Aussage |
| Upload zu NightLight | NightLight-API | neue Upload-Ausnahme, Spielernamen im Bild, fremder Server |
| Community-Raten anzeigen | NightLight | keine Lese-API; Abgreifen der Seite ist nicht angeboten |
| Shrine, Codes, Rift | NightLight, tricky, Bots | steht im Spiel selbst; Quellen undokumentiert oder instabil (tricky: einmal lesbar, einmal 403; Rift-Daten Stand 08/2025); bricht „kein Internet“ |
| Queue-Zeiten aus Fremddienst | Dead by Queue | Datenquelle ungenannt, Daten luden nicht; bereits bewusst nicht umgesetzt; eigene Wartezeit-Statistik ist ehrlicher |
| Öffentliche Profile, Bestenlisten, Cloud-Sync | NightLight, tricky | braucht Server und Konten; widerspricht dem Datenschutz-Versprechen |
| Turnier-/Liga-Overlays, Twitch-Erweiterung | CrowSight, DBD Tooltips | andere Zielgruppe, eigene Infrastruktur |
| Build-Bibliothek, Tierlisten | Otz, Hens | redaktionelle Daueraufgabe; die Originale sind besser |
| Mobil-Begleiter | diverse | eigenes Produkt ohne Bezug zur Erkennung |
| Skill-Check-Trainer | diverse | kein Bezug zum Programm; das einzige Steam-Produkt wurde eingestellt |
| Log-Datei- oder API-Auswertung | alte Tracker | Spieldateien bzw. private API; technisch überholt |
| Ziel- und Erfolgssystem | (eigene Idee aus dem Auftrag) | DBD hat Archive, Dailies und Erfolge; ein zweites System wäre Ballast, solange die Auswertung (7.5) fehlt |
| Ton-Untertitel | dbd-clock-overlay | originell, aber neue Datenquelle (Lautsprecher-Ton live), hoher Pflegeaufwand je Geräusch, kleine Zielgruppe |

---

## 10. Priorisierte Feature-Liste

Skala 1–10. **N** Nutzwert, **W** Wettbewerbsvorteil (höher besser) · **A** Aufwand, **P** Pflege,
**R** Risiko (niedriger besser). Die Gesamtpriorität ist eine begründete Einstufung, keine Formel.

### Kategorie A – Sofort sinnvoll

| # | Funktion | N | W | A | P | R | Priorität | Begründung |
|---|---|---|---|---|---|---|---|---|
| A1 | Abgleich absichern (Zähler, Meldung, Leerzustände) | 9 | 3 | 2 | 1 | 1 | sehr hoch | verhindert Datenverlust, fast nur Text und eine Zahl |
| A2 | Vorhandenes sichtbar machen (Knöpfe, Tasten, Vorstellkarte) | 8 | 4 | 4 | 2 | 1 | sehr hoch | hebt den Wert von rund zehn fertigen Funktionen |
| A3 | Sieg/Niederlage als Knopf | 6 | 2 | 1 | 1 | 1 | hoch | Teil von A2, einzeln lieferbar; überbrückt bis B1 |
| A4 | Assistent kürzen und um „Was es noch gibt“ ergänzen | 6 | 3 | 3 | 2 | 2 | hoch | Erststart ist der Punkt, an dem Fog Companion gewinnt |
| A5 | Discord ohne eigene Anwendungs-ID | 4 | 2 | 1 | 1 | 2 | mittel | braucht Sarus Entscheidung (Regeltext verlangt heute die eigene ID); eine Client-ID ist kein Geheimnis |

### Kategorie B – Strategisch wichtig

| # | Funktion | N | W | A | P | R | Priorität | Begründung |
|---|---|---|---|---|---|---|---|---|
| B1 | Rundenergebnis aus dem HUD | 9 | 8 | 5 | 5 | 5 | sehr hoch | löst die Userscript-Abhängigkeit; Risiko ist die Genauigkeit, die sich vorab messen lässt |
| B2 | Ereignis-Marken in der Aufnahme | 7 | 8 | 4 | 3 | 2 | hoch | Marktlücke, baut auf Vorhandenem auf |
| B3 | Regelbasierte Auswertung | 7 | 7 | 5 | 3 | 3 | hoch | macht aus Tabellen Antworten, ohne KI und ohne Key |
| B4 | Callout-Pakete importieren | 6 | 5 | 4 | 2 | 3 | mittel | schließt die einzige Lücke gegenüber Fog Companion; nur Import, keine Verteilung fremder Bilder |
| B5 | Selbstmessung der Erkennung | 5 | 6 | 3 | 2 | 1 | mittel | Voraussetzung für B1, eigener Nutzen nach Patches |

### Kategorie C – Premium

| # | Funktion | N | W | A | P | R | Priorität | Begründung |
|---|---|---|---|---|---|---|---|---|
| C1 | Rundenbericht mit Zeitachse | 8 | 9 | 7 | 4 | 3 | hoch, nach B1/B2 | das Aushängeschild; ohne B1 und B2 nur halb so viel wert |
| C2 | Perk-Nachschlagewerk in Palette und Loadouts | 6 | 4 | 6 | 7 | 5 | mittel | Lizenz CC BY-NC-SA klären, Pflege je Patch, 7 Sprachen |
| C3 | Würfeln mit Ausschlüssen und eigenen Daten | 4 | 3 | 3 | 2 | 1 | niedrig | nett, günstig, nicht dringend |
| C4 | Notiz zur Runde | 4 | 4 | 2 | 1 | 1 | niedrig, mit C1 | erst mit dem Rundenbericht sinnvoll |

### Kategorie D – Nicht empfehlenswert

Alle Einträge aus Kapitel 9. Zusammengefasst: regelwidrig (Automatik, ReShade, Icon-Packs, TAB,
Logs), nicht erreichbar (Community-Raten, Lebenszeit-Statistik), falsche Zielgruppe (Turnier,
Twitch, Mobil), zu teuer für den Nutzen (Bibliotheken, Live-Daten, Zielsystem, Ton-Untertitel).

---

## 11. Konkrete Entwicklungs-Roadmap

Aufwand in Arbeitstagen als grobe Schätzung für eine Person einschließlich Tests und 7 Sprachen.
Erfolg wird lokal gemessen, weil Fog Scout keine Telemetrie hat.

### Phase 1 – Kurzfristige Verbesserungen

| Funktion | Umsetzung | Problem / Nutzen | Abhängigkeiten | Aufwand | Module | Risiken | Erfolgsmaß |
|---|---|---|---|---|---|---|---|
| A1 Abgleich absichern | Zähler und Meldung, erklärende Leerzustände in Builds, Gegner, Prestige, Form | Datenverlust nach 30 Matches; leere Seiten wirken kaputt | keine | 2–3 | `app_stats`, `overview`, `official`, `app_lobby`, i18n | Meldung darf nie während einer Runde kommen | Anteil eigener Runden mit offiziellem Match im Verlauf steigt; keine Lücke > 30 |
| A2/A3 Sichtbarkeit | Knöpfe statt nur Rechtsklick; Sieg/Niederlage-Knopf; Hinweis bei unbelegten Tasten; Vorstellkarte | fertige Funktionen werden nicht gefunden | keine | 4–6 | `app_recordings`, `app_stats`, `qt_maps`, `overview`, `qt_window.SPECS`, `tooltip` | Überladung; je Seite höchstens ein neuer Knopf, Rest bleibt im Menü | Zahl eingeschalteter Elemente in den eigenen Einstellungen; subjektiv: Testperson findet 1v1 ohne Hilfe |
| A4 Assistent | Pflichtschritte auf Sprache, Overlay, Start kürzen; Schlussseite mit wählbaren Extras | Erststart länger als bei der Konkurrenz | A2 | 2–3 | `qt_pages.SetupPage`, `app.SETUP` | bestehende Nutzer nicht erneut durchschicken | Zeit bis zur ersten Karte im Testlauf |
| A5 Discord | mitgelieferte Anwendungs-ID als Vorgabe, eigene bleibt möglich | Einrichtungshürde | Entscheidung Saru, Regeltext anpassen | 1 | `discordrpc`, `app_discord`, CLAUDE.md | ID gehört dann zum Projekt | Rich Presence ohne Portal nutzbar |
| B5 Selbstmessung | Trefferquoten aus dem Abgleich als Zeile | Vertrauen, Patch-Kontrolle | offizielle Daten | 2 | `official.detection`, `diagnose` | keine | Wert vorhanden und nach Patch stabil |

### Phase 2 – Mittelfristige Feature-Entwicklung

| Funktion | Umsetzung | Problem / Nutzen | Abhängigkeiten | Aufwand | Module | Risiken | Erfolgsmaß |
|---|---|---|---|---|---|---|---|
| B1 Ergebnis aus dem HUD | erst still mitschreiben und gegen offizielle Daten messen; ab belegter Quote als „vorläufig“ zeigen | Statistik ohne Browser | B5; Hook-Zeile muss dafür unabhängig vom Overlay-Schalter lesen | 6–10 | `hookstate`, `worker`, `history`, `app_stats`, `records` | Fehlwertung bei Trennung und Tod in letzter Sekunde; CPU durch dauerndes Lesen – am Erkennungs-Takt messen | gemessene Übereinstimmung mit offiziellen Daten; Zielwert erst nach der stillen Phase festlegen |
| B2 Ereignis-Marken | Begleitdatei je Aufnahme, vierte Art in „Momente“, Marken auf der Zeitleiste | Stellen in der Aufnahme finden | Aufnahme an; Lesung aus B1 | 4–6 | `obsrec`, `recindex`, `moments`, `qt_timeline`, `fsops` | Datei muss mit dem Video wandern und gelöscht werden (`own_files`) | Anteil der Clips, die von einer Auto-Marke aus geschnitten werden |
| B3 Auswertung | Karte mit höchstens fünf Sätzen, Mindeststichprobe, Verweis auf den Statistik-Teil | Tabellen ohne Aussage | Ergebnisdaten (B1 oder Userscript) | 5–7 | neues reines Modul neben `dashboard`, `overview`, `app_stats` | Scheingenauigkeit; keine Kausalsätze | Karte zeigt nie einen Satz unter der Mindestzahl; eigene Nutzung |
| B4 Paket-Import | Ordner oder ZIP mit Bildern nach Map-Namen einlesen, als wählbarer Kartensatz | nur ein Kartensatz | keine | 4–5 | `mapimage`, `catalog`, `qt_maps`, `backups` (ZIP-Prüfung wiederverwenden) | ZIP-Sicherheit (Pfade, Größen – `backups._allowed` als Vorbild); keine fremden Bilder ausliefern | ein fremdes Paket lässt sich ohne Handarbeit je Map nutzen |
| Rechner straffen | Ergebnis oben, Eingaben einklappbar | Seite über 2 600 px | keine | 2–3 | `app_calc` | gewohnte Bedienung | Ergebnis ohne Scrollen sichtbar |

### Phase 3 – Langfristige Premium-Funktionen

| Funktion | Umsetzung | Problem / Nutzen | Abhängigkeiten | Aufwand | Module | Risiken | Erfolgsmaß |
|---|---|---|---|---|---|---|---|
| C1 Rundenbericht | Seite je Runde mit Zeitachse, Sprung in die Aufnahme, Notiz (C4) | Runde nachvollziehen | B1, B2; Ereignisse im Verlauf speichern | 10–15 | `history`, `app_stats`, neue Ansicht in `qt_views`, `app_recordings` | Größe von `rounds.jsonl`; Darstellung auf kleinen Fenstern | Öffnungen je Sitzung; Sprünge in die Aufnahme |
| C2 Perk-Nachschlagewerk | Texte je Perk in der Palette und als Hinweis im Loadouts-Element | „Was macht der Perk meines Mitspielers?“ | Lizenzprüfung CC BY-NC-SA, Prüfwerkzeug wie `tools/check_perkdata.py` | 8–12 + je Patch | `perkdata.json` oder eigene Datei, `app_palette`, `app_loadouts`, `THIRD_PARTY.md` | veraltete Texte sind schlimmer als keine; 7 Sprachen | Stand nach jedem Patch innerhalb einer Woche aktuell |
| C3 Würfeln erweitern | Ausschlüsse, „noch nie gespielt“ | Abwechslung | Ergebnisdaten | 2–3 | `shuffle`, `builds`, `app_calc` | gering | Nutzung |
| Navigation verschlanken | 1v1 und Timer zurück unter Overlay oder in eine Seite „Werkzeuge“ mit Rechner | neun Zeilen, zwei für je ein Element | A2 | 3–4 | `qt_window.PAGES`, `qt_common` | 1.57.126–128 haben sie gerade erst zu eigenen Seiten gemacht – nur ändern, wenn Saru die Seiten selbst nicht nutzt | weniger Navigationszeilen ohne längere Wege |

### Bewusst nicht in der Roadmap

Signatur der .exe steht bereits als offene Idee in CLAUDE.md und bleibt für den Erststart der
wirksamste einzelne Schritt außerhalb des Codes (SmartScreen-Warnung). FogForge zeigt, dass
kostenlose Signatur für Open Source über SignPath möglich ist [A].

---

## 12. Quellen und Recherchegrundlagen

Abruf jeweils 02.12.2026. Community-Quellen sind als solche benannt.

### Fog Scout

- Quellcode `fogscout/`, `CLAUDE.md`, `HISTORY.de.md`, `docs/regeln/*.md`, `README.md`
- 62 Offscreen-Bilder aus `tools/screenshots.py --rounds 60` (nicht im Repository)

### Desktop-Programme

| Tool | Quelle | Art |
|---|---|---|
| Fog Companion | https://www.overwolf.com/app/merlin-fog_companion | Store-Seite [V] |
| CrowSight | https://crowsightoverlay.com | Anbieterseite [V] |
| NightLight | https://nightlight.gg/desktop · https://docs.nightlight.gg · https://api.nightlight.gg | Seite [S], API-Doku [V] |
| dbd-map-overlay | https://github.com/LucaFontanot/dbd-map-overlay | Repository [V] |
| dbd-overlay | https://github.com/H4RDC0RN/dbd-overlay | Repository [V] |
| DBDMap | https://github.com/erktiky/DBDMap · https://github.com/Genesiith/DBDMap | Repository [V] |
| AutoReShade | https://github.com/slawomirsiewkowski-jpg/AutoReShade | Repository [V] |
| DBDOverlayRust | https://github.com/locked72/DBDOverlayRust | Repository [V] |
| dbd-clock-overlay | https://github.com/ameljavaid/dbd-clock-overlay | Repository [V] |
| DBDPerkOverlay | https://github.com/YashaFX/DBDPerkOverlay | Repository [V] |
| dbd-hook-counter | https://github.com/olm1ghty/dbd-hook-counter | Repository [V] |
| dbd-1v1-timer | https://github.com/HiHarmee/dbd-1v1-timer | Repository [V] |
| Winstreak-Tracker | https://github.com/BrokenAnarchist/DBD-Winstreak-Tracker | Repository |
| Make Your Choice | https://github.com/crweul/make-your-choice | Repository [V] |
| Region Changer | https://github.com/y0f/dbd-region-changer · https://github.com/Kinuseka/DBD-Region-Changer | Repository [V] |
| BloodEmporium | https://github.com/IIInitiationnn/BloodEmporium | Repository [V] |
| AutoBloodWeb | https://github.com/Azazel-no/AutoBloodWeb | Repository [V] |
| dbdie_ml | https://github.com/trOOnies/dbdie_ml | Repository [V] |
| Eklipse | Anbieterseite | Marketing [A] |
| Outplayed-Wunsch | Ideen-Board von Outplayed, Mai 2024 | Community [V] |

### Websites

| Seite | Quelle |
|---|---|
| Offizielle Stats-Seite | https://stats.deadbydaylight.com/ · https://support.deadbydaylight.com/hc/en-us/articles/37303534581908-Dead-by-Daylight-Official-Stats-Tracker |
| dbd.tricky.lol | https://dbd.tricky.lol/apidocs (API einmal gelesen, bei der Gegenprüfung 403) |
| Otzdarva | https://otzdarva.com/ · https://otzdarva-builds.com/ · https://otz-addon-tierlist.pages.dev/ |
| Hens | https://hens333.com/ |
| DBD Randomizer | https://dbd-rando.com/about/faq |
| DbdBuilds | https://www.dbdbuilds.com/ |
| Dead by Queue | https://www.deadbyqueue.com/ |
| Wiki-Lizenz | https://deadbydaylight.wiki.gg/wiki/Dead_by_Daylight_Wiki:Copyrights |
| Skill-Check-Simulator | https://dbd.lucaservers.com/ |

### Erweiterungen, Bots, Datensätze

| Projekt | Quelle |
|---|---|
| dbd-detailed-match-history | https://github.com/Bloodpoint-Farming/dbd-detailed-match-history [V] |
| DBDMatchExporter | https://github.com/bephi8101/DBDMatchExporter-Releases (README bei Gegenprüfung nicht lesbar) |
| DBD Tooltips | https://dbdtwitch.com · https://github.com/KiKoS0/dbd-tooltips |
| EntityBot | https://github.com/Crltoz/EntityBot |
| nightlight-notifier | https://github.com/toomcis/nightlight-notifier |
| fila-dbd | https://github.com/macecchi/fila-dbd |
| Perk-Datensätze | https://github.com/jaid/dead-by-daylight (Stand 2023) · https://www.npmjs.org/package/dbd-json (Stand 2022) · https://github.com/Techial/DBD-Database · https://github.com/phil-not-funny/dbd-api |

### Gesucht, aber nicht belegt

- Interaktive Karten mit Spawn-Punkten (Totems, Luke, Generatoren), Loop-Trainer, Zieltrainer
- Bloodweb-Optimierer und Prestige-Rechner als Website
- Tome- und Erfolgs-Tracker außer den veralteten Daten bei tricky
- Matchup-Datenbanken, 2v8-Werkzeuge, Server-Status-Seiten
- KI-Coaching oder VOD-Analyse speziell für DBD
- Funktionierende Killer-Detektoren oder MMR-Leser
- Eine Aussage von BHVR zum automatischen Hook-Zähler (Forum nicht erreichbar; laut Suchtreffern
  wurden die BHVR-Foren zum 01.11.2026 geschlossen [S])
- NightLights Preise, Nutzungsbedingungen und vollständiger Funktionsumfang

---

## Antwort auf die Abschlussfrage

**Welche 10 Funktionen würde ich als Nächstes umsetzen – und warum genau diese?**

| Rang | Funktion | Warum an dieser Stelle |
|---|---|---|
| 1 | Abgleich der offiziellen Daten absichern (A1) | Der einzige Punkt, an dem heute Daten unwiederbringlich verloren gehen. Zwei bis drei Tage Arbeit. |
| 2 | Sieg/Niederlage als Knopf und Knöpfe für Rechtsklick-Funktionen (A2/A3) | Kostet wenig und macht mehrere fertige Funktionen erst benutzbar. |
| 3 | Vorstellkarte und gekürzter Assistent (A2/A4) | Der Erststart ist die Stelle, an der Fog Companion einfacher ist. |
| 4 | Selbstmessung der Erkennung (B5) | Klein, und die Voraussetzung, um Rang 5 verantwortbar einzuführen. |
| 5 | Rundenergebnis aus dem HUD (B1) | Beseitigt die größte strukturelle Schwäche. Erst still messen, dann zeigen. |
| 6 | Ereignis-Marken in der Aufnahme (B2) | Echte Marktlücke; nutzt dieselbe Lesung wie Rang 5. |
| 7 | Regelbasierte Auswertung (B3) | Macht die Statistik-Tiefe für jeden nutzbar, nicht nur für Nutzer mit Claude-Key. |
| 8 | Rundenbericht mit Zeitachse (C1) | Das Merkmal, das kein Konkurrent nachbauen kann, ohne Erkennung, Verlauf und Aufnahme zu besitzen. |
| 9 | Callout-Pakete importieren (B4) | Schließt die eine Lücke im Kerngeschäft, ohne fremde Inhalte zu pflegen. |
| 10 | Rechner straffen und Navigation prüfen | Keine neue Funktion, sondern weniger Fläche – nötig, bevor Rang 8 eine weitere Ansicht hinzufügt. |

**Kritische Begründung der Auswahl**

- Sieben der zehn Punkte fügen **keine neue Datenquelle und keine neue Abhängigkeit** hinzu. Sie
  verbinden, was bereits erkannt und gespeichert wird.
- Die Reihenfolge ist eine Kette: 4 → 5 → 6 → 8. Jeder Schritt ist allein nützlich, aber der
  Rundenbericht am Ende ist nur so gut wie die Ergebnis- und Ereignisdaten davor.
- Bewusst **nicht** unter den zehn: das Perk-Nachschlagewerk. Es ist die meistverbreitete
  Konkurrenzfunktion, aber sie erzeugt nach jedem Patch Pflicht-Arbeit in sieben Sprachen und
  unterscheidet Fog Scout von niemandem.
- Ebenfalls nicht dabei: alles mit Server, Konto oder Live-Daten. Der Verzicht darauf ist selbst
  ein Verkaufsargument, das Fog Scout offensiver nennen sollte.
- **Offene Entscheidungen für Saru**, bevor etwas gebaut wird: (a) ob das HUD-Ergebnis trotz des
  verworfenen „Ergebnisbildschirm“-Vorschlags gewünscht ist, (b) ob Ereignis-Marken unter das
  verworfene „automatische Highlights“ fallen, (c) ob eine mitgelieferte Discord-ID in Ordnung ist,
  (d) ob 1v1 und Timer als eigene Seiten bleiben sollen.
- **Unsicherheit:** Der Nutzen von Rang 5 hängt an einer Genauigkeit, die noch niemand gemessen
  hat. Sollte die stille Messung schlecht ausfallen, rücken Rang 6 und 8 nach hinten, und der
  Abgleich aus Rang 1 bleibt der einzige Weg zu Ergebnisdaten.
