"""English texts: German original (the key in the code) -> English.

Placeholders ({map}, {error}, …) must stay the same – tests/test_i18n.py checks that every
text in the code is here and that the placeholders match.
"""

EN = {
    'Alle Regionen dieses Kontinents auswählen oder abwählen': 'Select or deselect all regions of this continent',
    'wird erlaubt': 'will be allowed',
    'wird gesperrt': 'will be blocked',
    'erlaubt': 'allowed',
    # ------------------------------------------------------------------ start
    "Fog Scout läuft bereits, reagiert aber nicht (oder ist gerade beim Beenden).\n\nKurz warten und nochmal starten. Hilft das nicht: im Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden.":
        "Fog Scout is already running but does not answer (or is just closing).\n\nWait a moment and start it again. If that does not help: end “{exe}” (Fog Scout) in Task Manager under “Details”.",
    "Fog Scout konnte nicht neu gestartet werden: Die alte Kopie läuft noch im Hintergrund.\n\nIm Task-Manager unter „Details“ „{exe}“ (Fog Scout) beenden und das Programm neu starten.":
        "Fog Scout could not restart: the old copy is still running in the background.\n\nEnd “{exe}” (Fog Scout) in Task Manager under “Details” and start the program again.",
    "Start fehlgeschlagen:": "Start failed:",
    "Fog Scout wurde bisher über start.bat genutzt:\n{folder}\n\nEinstellungen, Runden, Match-Daten, Sicherungen und eigene Kartenbilder in die installierte Version übernehmen? Der alte Ordner bleibt unverändert.":
        "Fog Scout was used through start.bat until now:\n{folder}\n\nTake over settings, rounds, match data, backups and own map pictures into the installed version? The old folder stays unchanged.",
    "Übernahme fehlgeschlagen: {error}": "Takeover failed: {error}",
    "Kein Windows: Fenstersuche, Hotkeys und Click-Through sind nur unter Windows aktiv.":
        "Not Windows: window search, hotkeys and click-through only work on Windows.",
    "Bereit. {n} Maps geladen, Spielsprachen: {langs}.": "Ready. {n} maps loaded, game languages: {langs}.",
    "Bildschirm {w}×{h} ohne schwarze Balken neben dem Spielbild: Systemwerte, „Heute“ und Musik im Spiel sind "
    "ausgeschaltet (sie lägen sonst auf dem Spielbild) – einschalten auf der Seite Overlay.":
        "Screen {w}×{h} without black bars beside the game picture: system values, “today” and music in the game "
        "are switched off (they would lie on the game picture) – switch them on on the Overlay page.",
    "Automatisch (Windows-Sprache)": "Automatic (Windows language)",

    # ------------------------------------------------------------------ lists / keys
    "Erkennung": "Detection",
    "Overlay": "Overlay",
    "System": "System",
    "Fehler": "Error",
    "automatisch": "automatic",
    "oben links": "top left",
    "oben rechts": "top right",
    "unten links": "bottom left",
    "unten rechts": "bottom right",
    "eigene Position": "custom position",
    "Karte ein/aus": "Map on/off",
    "Layout-Variante": "Layout variant",
    "Bildschirm scannen": "Scan screen",
    "Vorherige Map": "Previous map",
    "Nächste Map": "Next map",
    "Grösser": "Bigger",
    "Kleiner": "Smaller",
    "Mit Maus verschieben": "Move with mouse",

    # ------------------------------------------------------------------ main window
    "Noch keine Map": "No map yet",
    "Karte ausblenden": "Hide map",
    "Karte einblenden": "Show map",
    "Scannen": "Scan",
    "Overlay testen": "Test overlay",
    "Test beenden": "End test",
    "Bild hinzufügen …": "Add picture …",
    "Zuordnen …": "Assign …",
    "Server": "Server",
    "Einstellungen": "Settings",
    "Layout {n} von {total}": "Layout {n} of {total}",
    "(unsicher)": "(unsure)",
    "manuell gewählt": "chosen by hand",
    "per Scan gefunden": "found by scan",
    "Letzte Runde: {time}": "Last round: {time}",
    "Unbekannte Map gelesen: „{text}“": "Unknown map read: “{text}”",

    # ------------------------------------------------------------------ status line
    "Im Menü – Karte pausiert ({map})": "In a menu – map paused ({map})",
    "Runde vorbei – wartet auf das nächste Match": "Round over – waiting for the next match",
    "Karte ausgeblendet ({map})": "Map hidden ({map})",
    "Wartet auf DBD": "Waiting for DBD",
    "DBD läuft – automatische Erkennung ist aus (Map von Hand wählen)":
        "DBD is running – automatic detection is off (choose the map by hand)",
    "Wartet auf das nächste Match": "Waiting for the next match",
    "Simulation – wartet auf das Map-Banner": "Simulation – waiting for the map banner",
    "Im Match: {map}": "In match: {map}",
    "Karte eingeblendet": "Map shown",

    # ------------------------------------------------------------------ tab maps
    "Kartenbild hinzufügen …": "Add map picture …",
    "eigenes Bild für eine Map (Hintergrund wird entfernt)": "your own picture for a map (background is removed)",
    "Eigene Bilder": "Own pictures",

    # ------------------------------------------------------------------ tab overlay
    "Position": "Position",
    "Zurücksetzen": "Reset",
    "Horizontal": "Horizontal",
    "Vertikal": "Vertical",
    "Fertig": "Done",
    "0 % = links/oben, 100 % = rechts/unten": "0 % = left/top, 100 % = right/bottom",
    "Karte im schwarzen Rand halten": "Keep the map in the black bar",
    "Darstellung": "Appearance",
    "Grösse": "Size",
    "Karte im Overlay eingeblendet.": "Map shown in the overlay.",
    "Karte im Overlay aus – es werden nur Timer, Ort und Ping angezeigt.":
        "Map in the overlay off – only timer, location and ping are shown.",
    "nichts anzuzeigen": "nothing to show",
    "Für diese Map zurücksetzen": "Reset for this map",
    "eigene Grösse {n} % (Hotkeys/Strg+Mausrad)": "own size {n} % (hotkeys/Ctrl+wheel)",
    "gedreht um {deg}°": "turned by {deg}°",
    # lobby: search, waiting time, role
    "Killer": "Killer",
    "Survivor": "Survivor",
    "Rolle": "Role",
    "Rolle: {role}": "Role: {role}",
    "Alle Rollen": "All roles",
    "Custom Game": "Custom game",
    "Custom Games": "Custom games",
    "Farming": "Farming",
    "Stil": "Style",
    "Original": "Original",
    "Dunkel": "Dark",
    "Die Karten mit lila Boden, wie sie mitgeliefert werden – gilt auch im Spiel.":
        "The maps with the purple floor, as they come – applies in the game too.",
    "Klassisch": "Classic",
    "Glas-Karten": "Glass cards",
    "Chips & Icons": "Chips & icons",
    "Minimal Line": "Minimal line",
    "SYSTEM": "SYSTEM",
    "Farming an/aus": "Farming on/off",
    "Farming-Runden": "Farming rounds",
    "Runden ohne Crossplay als Farming zählen": "Count rounds without cross-play as farming",
    "Alle Runden auf": "All rounds on",
    'Farming-Runden zählen in der Statistik mit, „Farming ausblenden“ hält sie heraus. Fog Scout erkennt sie an ausgeschaltetem Crossplay oder an der gewählten Region. Einzelne Runden änderst du unter „Letzte Runden“.':
        'Farming rounds count in the statistics, "Hide farming" keeps them out. Fog Scout tells them by cross-play being off or by the chosen region. Change single rounds under "Last rounds".',
    "{map} ({when}) zählt jetzt als Farming-Runde.": "{map} ({when}) now counts as a farming round.",
    "{map} ({when}) zählt wieder als normale Runde.": "{map} ({when}) counts as a normal round again.",
    "Hinweis: Runden auf {region} zählen laut Einstellung weiter als Farming.":
        "Note: rounds on {region} still count as farming by the setting.",
    "Crossplay war aus – die Runde zählt als Farming-Runde.": "Cross-play was off – the round counts as a farming round.",
    "Crossplay war aus, die Lobby sah aus wie ein Custom Game – die Runde zählt als Farming-Runde, sobald die Stats-Seite sie als öffentliches Match zeigt.": "Cross-play was off, the lobby looked like a custom game – the round counts as a farming round once the stats page shows it as a public match.",
    "{off} von {n} Blicken mit Kreuz": "{off} of {n} looks with the cross",
    "letzter Blick": "last look",
    "Crossplay ist aus ({looks}) – die nächste Runde zählt als Farming-Runde.":
        "Cross-play is off ({looks}) – the next round counts as a farming round.",
    "Crossplay ist an ({looks}) – keine Farming-Runde.": "Cross-play is on ({looks}) – no farming round.",
    "Als Custom Game erkannt – die Runde zählt nicht als Farming (unter „Letzte Runden“ mit „Farming an/aus“ "
    "korrigierbar).": "Recognised as a custom game – the round does not count as farming (correct it under "
                      "\"Last rounds\" with \"Farming on/off\").",
    "Keine Lobby zur Runde ({why}) – sie zählt nicht als Farming.":
        "No lobby for this round ({why}) – it does not count as farming.",
    "Lobby zu alt": "lobby too old",
    "Lobby nicht gesehen": "lobby not seen",
    "Diese Runde als Farming-Runde zählen bzw. wieder als normale Runde – Farming-Runden zählen überall mit, bis "
    "„Farming ausblenden“ sie heraushält; der Reiter „Farming“ listet sie immer. Runden auf der Farming-Region "
    "(Einstellungen → Match-Daten) bleiben Farming.":
        "Count this round as a farming round or as a normal round again – farming rounds count everywhere until "
        "\"Hide farming\" keeps them out; the tab \"Farming\" always lists them. Rounds on the farming region "
        "(Settings → Match data) stay farming.",
    "Farming ausblenden": "Hide farming",
    "An: Farming-Runden (Crossplay aus, Farming-Region, Farming-Gegner) bleiben aus Statistik, Aufnahmen und Clips "
    "draussen – ein Schalter für alle drei. Aus: sie zählen wie jede andere Runde. Der Reiter Statistik → Farming "
    "zeigt sie immer.":
        "On: farming rounds (cross-play off, farming region, farming partners) stay out of the statistics, "
        "recordings and clips – one switch for all three. Off: they count like any other round. The tab "
        "Statistics → Farming always shows them.",
    "Zeigt die Lobby die Weltkugel mit rotem Kreuz (Crossplay aus), zählt die nächste Runde als Farming-Runde.":
        "If the lobby shows the globe with the red cross (cross-play off), the next round counts as a farming round.",
    "Custom Game – keine Wartezeit.": "Custom game – no waiting time.",
    "Suche läuft: {time}": "Searching: {time}",
    "Suche nach einem Match gestartet.": "Started searching for a match.",
    "Lobby verlassen – sie zählt für keine Runde.": "Lobby left – it does not count for any round.",
    "Suche abgebrochen.": "Search cancelled.",
    "Lobby gefunden nach {time}{role}.": "Lobby found after {time}{role}.",
    "Lobby gefunden{role}.": "Lobby found{role}.",
    "Lobby nur kurz gesehen – Rolle und Crossplay von dort, ohne Wartezeit.": "Lobby seen only briefly – role and cross-play from there, no waiting time.",
    "Wartezeit {time}": "waited {time}",
    "{n}× Aussetzer": "{n}× dropouts",
    "Survivor-Liste im Match: gespielt als {role} (nicht wie in der Lobby gelesen).":
        "Survivor list in the match: played as {role} (not as read in the lobby).",
    "Ergebnisbildschirm (zweiter Blick): gespielt als {role}.": "Result screen (second look): played as {role}.",
    "Ergebnisbildschirm: gespielt als {role}.": "Results screen: played as {role}.",
    "Wartezeit": "Waiting time",
    "Regionen": "Regions",
    "Markierte Runde:": "Selected round:",
    "Benachrichtigungen": "Notifications",
    "Runde auf {map} nicht gezählt: ihr Ende wurde nicht erkannt.":
        "Round on {map} not counted: its end was not detected.",
    "Runde gespeichert, die vorher nicht geschrieben werden konnte.": "Saved a round that could not be written before.",
    "Zu lang für {mb} MB: höchstens {limit} s passen, dieser Clip hat {seconds} s – kürzer schneiden oder ein grösseres Ziel wählen.":
        "Too long for {mb} MB: at most {limit} s fit, this clip is {seconds} s – cut it shorter or choose a bigger target.",
    "Die Datei wurde trotz zweitem Versuch grösser als {mb} MB und wurde nicht gespeichert – kürzer schneiden oder ein grösseres Ziel wählen.":
        "Even on the second try the file came out bigger than {mb} MB and was not saved – cut it shorter or choose a bigger target.",
    "⚠ zu lang für {mb} MB (höchstens {limit} s)":
        "⚠ too long for {mb} MB (at most {limit} s)",
    "Alle Einstellungen durch die aus der Datei ersetzen – auch deine Notizen je Map und Killer, Favoriten und Schnitt-Vorlagen? Eine Kopie der jetzigen Einstellungen kommt vorher nach {folder}. Das Programm startet danach neu.":
        "Replace all settings with the ones from the file – your notes per map and killer, favourites and edit templates too? A copy of the current settings goes to {folder} first. The program restarts afterwards.",
    "Die Einstellungen konnten nicht gesichert werden – nichts importiert ({error}).":
        "The settings could not be backed up – nothing imported ({error}).",
    "Einstellungen vor dem Import gesichert: {name}":
        "Settings backed up before the import: {name}",
    "settings.json ist von einem anderen Programm gesperrt – diese Sitzung läuft mit Standardwerten und speichert nichts, die Datei bleibt unverändert. Nach dem Ende der Sperre Fog Scout neu starten.":
        "settings.json is locked by another program – this session runs on the defaults and saves nothing, the file stays unchanged. Restart Fog Scout once the lock is gone.",
    "Einstellungen gesperrt":
        "Settings locked",
    "Ein Projektstand von {when} wurde beim Speichern unterbrochen und nicht geöffnet. Der Stand davor liegt in den Sicherungen.":
        "Saving a project state from {when} was interrupted, and it was not opened. The state before it is in the backups.",
    "Inzwischen liegt dort eine Projektdatei – nichts wiederhergestellt.":
        "A project file is there by now – nothing restored.",
    "Einstellungen exportieren …": "Export settings …",
    "Einstellungen importieren …": "Import settings …",
    "Einstellungen exportieren": "Export settings",
    "Einstellungen importieren": "Import settings",
    "Export fehlgeschlagen: {error}": "Export failed: {error}",
    "Einstellungen gesichert: {path}": "Settings saved: {path}",
    "Das ist keine Einstellungsdatei von Fog Scout ({error}).":
        "This is not a Fog Scout settings file ({error}).",
    'Die Schnitt-Vorlagen aus der Datei liessen sich nicht prüfen – die bisherigen bleiben.':
        'The editing templates from the file could not be checked – the present ones stay.',
    "Einstellungen importiert aus {path}.": "Settings imported from {path}.",
    "Bitte das Programm jetzt neu starten.": "Please restart the program now.",
    "Speichert alle Einstellungen in eine Datei: Hotkeys, Grösse und Drehung pro Map, eigene Map-Zuordnungen, "
    "Overlay, Regionen … Die Statistik (rounds.jsonl) gehört nicht dazu.":
        "Saves all settings to a file: hotkeys, size and rotation per map, own map assignments, overlay, "
        "regions … The statistics (rounds.jsonl) are not part of it.",
    "Lädt eine exportierte Einstellungsdatei und startet das Programm neu. Fehlende Werte (ältere Sicherung) "
    "bekommen ihren Standard.":
        "Loads an exported settings file and restarts the program. Missing values (older backup) get their "
        "default.",
    "Ton und Meldung, wenn eine Lobby gefunden wurde": "Sound and notification when a lobby was found",
    "Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht gedrückt ist":
        "Remind me when the lobby countdown runs out and READY is not pressed yet",
    "Nur wenn DBD nicht das aktive Fenster ist": "Only when DBD is not the active window",
    'Ohne Dead by Daylight kommen die Meldungen von Windows. Läuft das Spiel, zeigt Fog Scout ein eigenes Fenster unten rechts – Windows blendet seine beim Spielen aus.':
        'Without Dead by Daylight the notifications come from Windows. While the game runs, Fog Scout shows its own window at the bottom right – Windows hides its own during games.',
    "Meldung testen": "Test notification",
    "Zeigt die Meldung und spielt den Ton – so siehst du, wo sie erscheint.":
        "Shows the notification and plays the sound – so you see where it appears.",
    "Lobby gefunden": "Lobby found",
    "nach {time}": "after {time}",
    "READY drücken.": "Press READY.",
    "Lobby startet gleich": "Lobby starts soon",
    "Noch {n} s – READY ist noch nicht gedrückt.": "{n} s left – READY is not pressed yet.",
    "Lobby-Countdown läuft ab, READY ist noch nicht gedrückt.": "Lobby countdown is running out, READY is not pressed.",
    "Ø Ping": "Avg. ping",
    "Spielt einen Hinweiston und zeigt eine Windows-Meldung, sobald DBD eine Lobby gefunden hat – praktisch, wenn "
    "du während der Suche etwas anderes machst.":
        "Plays a sound and shows a Windows notification as soon as DBD has found a lobby – handy if you do something "
        "else while searching.",
    "Noch einmal melden, wenn der Countdown der Lobby unter 15 s fällt und du READY nicht gedrückt hast.":
        "Notify again when the lobby countdown drops below 15 s and you have not pressed READY.",
    "Keine Meldung, solange DBD im Vordergrund ist – dann siehst du die Lobby ja selbst.":
        "No notification while DBD is in front – then you see the lobby yourself.",
    # 1.13: bloodpoint cap
    "Bilanz der Sitzung zeigen, wenn DBD beendet wurde": "Show the session's numbers when DBD is closed",
    "Etwa 15 s nachdem DBD geschlossen wurde: eine Meldung mit den Runden der Sitzung, der Spielzeit und – mit "
    "Match-Daten – Ø Kills, Entkommen und Bloodpoints. Steht auch im Log.":
        "About 15 s after DBD was closed: a notification with the session's rounds, the play time and – with match "
        "data – Ø kills, escapes and bloodpoints. Also in the log.",
    "Sitzung beendet": "Session over",
    "1 Runde": "1 round",
    "{bp} BP": "{bp} BP",
    "Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap erreicht)":
        "Notify when a round brought no bloodpoints (cap reached)",
    "Fog Scout liest in der Lobby den Blutpunkte-Stand oben rechts. Ist er nach einer gezählten Runde derselbe wie "
    "davor, ist das Cap erreicht (normal 5 Millionen, nach Tome-Belohnungen auch mehr) – die Punkte der Runde sind "
    "verfallen. Ton und Meldung kommen auch, wenn DBD im Vordergrund ist; Custom Games zählen nicht.":
        "Fog Scout reads the bloodpoint balance top right in the lobby. If it is the same after a counted round as "
        "before, the cap is reached (normally 5 million, more after tome rewards) – the round's points are lost. "
        "Sound and notification also come while DBD is in front; custom games do not count.",
    "Blutpunkte unverändert: {bp} vor und nach der Runde – das Cap ist erreicht, die Punkte dieser Runde sind "
    "verfallen.":
        "Bloodpoints unchanged: {bp} before and after the round – the cap is reached, this round's points are lost.",
    "Blutpunkte-Cap erreicht": "Bloodpoint cap reached",
    "{bp} BP vor und nach der Runde – im Blutnetz ausgeben, sonst bringt auch die nächste Runde nichts.":
        "{bp} BP before and after the round – spend them in the bloodweb, or the next round brings nothing either.",
    "Blutpunkte: +{gain} in dieser Runde, Stand {bp}.": "Bloodpoints: +{gain} this round, balance {bp}.",
    "Blutpunkte: Stand {bp} nach der Runde, vorher {before}.": "Bloodpoints: balance {bp} after the round, {before} before.",
    "BP-Stand": "BP balance",
    "Aussetzer": "Stalls",
    "Alles sichern (ZIP) …": "Back up everything (ZIP) …",
    "Aus Sicherung wiederherstellen (ZIP) …": "Restore from backup (ZIP) …",
    "Aus Sicherung wiederherstellen": "Restore from backup",
    "Führt eine Sicherung von „Alles sichern“ mit den jetzigen Daten zusammen: Runden, Match-Daten, Kartenbilder und Banner, die fehlen, kommen dazu – Vorhandenes bleibt, wie es ist. Zeigt vorher, was dazukommt. Die Einstellungen der Sicherung nur auf eigene Rückfrage.":
        "Merges a backup of “Back up everything” with the data you have now: rounds, match data, map pictures and banners that are missing are added – what is there stays as it is. Shows first what would come. The backup's settings only on a question of their own.",
    "Während einer Runde nicht möglich – nach dem Rundenende noch einmal.": "Not possible during a round – try again after it ends.",
    "Das ist keine Sicherung von Fog Scout ({error}).": "This is no Fog Scout backup ({error}).",
    "{rounds} Runden, {lost} nicht gezählte Runden, {matches} Matches, {files} Bilder/Banner":
        "{rounds} rounds, {lost} rounds not counted, {matches} matches, {files} pictures/banners",
    'fehlende Angaben zu {n} Matches':
        'missing details of {n} matches',
    "Alles aus der Sicherung ist schon da – nichts hinzuzufügen.": "Everything in the backup is here already – nothing to add.",
    "Aus der Sicherung hinzufügen: {what}. Schon vorhanden (bleibt, wie es ist): {known}. Vorher kommt eine Kopie der Runden und Match-Daten nach backup/.":
        "Add from the backup: {what}. Already here (stays as it is): {known}. A copy of the rounds and match data goes to backup/ first.",
    "Zusammenführen": "Merge",
    "Wiederherstellen fehlgeschlagen: {error}": "Restoring failed: {error}",
    "Aus der Sicherung hinzugefügt: {what}.": "Added from the backup: {what}.",
    "Einstellungen der Sicherung nicht lesbar: {error}": "The backup's settings cannot be read: {error}",
    "Die Sicherung enthält auch Einstellungen – übernehmen ersetzt die aktuellen.": "The backup holds settings too – taking them replaces the current ones.",
    "Installation prüfen": "Check installation",
    'Prüft, ob alle Teile des Programms da sind und laufen.':
        'Checks that every part of the program is there and works.',
    'Alles in Ordnung – {n} Prüfungen bestanden.':
        'All good – {n} checks passed.',
    'Fehler gefunden – Einzelheiten im Log.':
        'Problems found – details in the log.',
    'Keine weiteren Einzelheiten.':
        'No further details.',
    '{n}× nennt die Stats-Seite kein Ergebnis – das zählt nicht.':
        '{n}× the stats page names no result – not counted.',
    "Installation wird geprüft …": "Checking the installation …",
    "Installation prüfen – Fehler: {line}": "Check installation – failure: {line}",
    "{n} von {total} Prüfungen fehlgeschlagen – Einzelheiten im Log. Eine Neuinstallation (Setup erneut ausführen) "
    "behebt fehlende Dateien meist.":
        "{n} of {total} checks failed – details in the log. Reinstalling (running the setup again) usually fixes "
        "missing files.",
    "Alle {n} Prüfungen bestanden: {names}.": "All {n} checks passed: {names}.",
    "Installation prüfen: {text}": "Check installation: {text}",
    "Prüft, ob alles da ist und läuft: Programmdateien, Kartenbilder, Bibliotheken, alle Module, Telemetrie aus, "
    "Texterkennung, ffmpeg, Qt – derselbe Selbsttest wie bei jedem Build. Läuft als eigener Prozess, Ergebnis im Log.":
        "Checks that everything is there and works: program files, map pictures, libraries, every module, telemetry "
        "off, text recognition, ffmpeg, Qt – the same self-check as on every build. Runs as its own process, result in "
        "the log.",
    "Alles sichern": "Back up everything",
    "Gesichert: {n} Dateien in {path}": "Backed up: {n} files to {path}",
    "Sichern fehlgeschlagen: {error}": "Backup failed: {error}",
    "Packt Runden, Match-Daten, die Einstellungen (ohne Passwörter und PC-eigene Werte), eigene Kartenbilder und den "
    "Banner-Korpus in eine ZIP-Datei – zum Aufbewahren oder für einen anderen PC. Aufnahmen und Logs bleiben draussen.":
        "Puts rounds, match data, the settings (without passwords and this PC's own values), own map pictures and the "
        "banner corpus into one ZIP file – to keep or for another PC. Recordings and logs stay out.",
    "Spielmodus": "Game mode",
    "Eigener Charakter": "Own character",
    'Herkunft':
        'Source',
    'nur Match-Daten':
        'match data only',
    "Eigene Perks": "Own perks",
    "JSON (für eigene Auswertungen)": "JSON (for your own evaluations)",
    "Eine Liste mit einem Objekt je Runde, die Spaltentitel als Schlüssel – für eigene Auswertungen (Python, Tabellen, jq).":
        "A list with one object per round, the column titles as keys – for your own evaluations (Python, sheets, jq).",
    "Rolle für {map} ({when}) auf {role} geändert.": "Role for {map} ({when}) changed to {role}.",
    "Rolle konnte nicht gespeichert werden: {error}": "Could not save the role: {error}",
    "Diese Runde als Killer-Runde zählen (falls die Erkennung falsch lag).":
        "Count this round as a killer round (if the detection was wrong).",
    "Diese Runde als Survivor-Runde zählen (falls die Erkennung falsch lag).":
        "Count this round as a survivor round (if the detection was wrong).",
    "Diese Runde als Custom Game zählen – sie fliesst dann nicht in die Wartezeit ein.":
        "Count this round as a custom game – it is then left out of the waiting time.",
    "Noch keine Wartezeiten in dieser Auswahl.": "No waiting times in this selection yet.",
    "nach Wochentag": "by weekday",
    "nach Uhrzeit": "by time of day",
    "nach Region": "by region",
    "Wann/Wo": "When/where",
    "Ø Wartezeit": "Avg. wait",
    "Kürzeste": "Shortest",
    "Warten": "Wait",
    "Uhr": "h",
    "Montag": "Monday",
    "Dienstag": "Tuesday",
    "Mittwoch": "Wednesday",
    "Donnerstag": "Thursday",
    "Freitag": "Friday",
    "Samstag": "Saturday",
    "Sonntag": "Sunday",
    "Gemessen von „CANCEL“ (Suche läuft) bis zur gefundenen Lobby – nur wenn das Programm die Suche gesehen hat. "
    "Custom Games haben keine Wartezeit.":
        "Measured from \"CANCEL\" (searching) until the lobby is found – only if the program saw the search. "
        "Custom games have no waiting time.",
    "Map-Namen oben einfügen (wie bei den mitgelieferten Karten)":
        "Put the map name on top (like the supplied maps)",
    "Das Bild hat oben schon einen Namen – es wird keiner hinzugefügt.":
        "The picture already has a name on top – none is added.",
    "Schreibt den Map-Namen weiss mit Schatten über die Karte, im Stil der mitgelieferten Karten. Hat das Bild "
    "oben schon einen Namen, passiert nichts. Beim Drehen bleibt der Name aufrecht.":
        "Writes the map name in white with a shadow above the map, in the style of the supplied maps. If the "
        "picture already has a name on top, nothing happens. The name stays upright when the map is rotated.",
    "Drehen": "Rotate",
    "Karte drehen": "Rotate map",
    "Etage wechseln": "Change floor",
    "Beide Etagen": "Both floors",
    "Etage {n} von {total}": "Floor {n} of {total}",
    "Diese Map hat nur eine Etage.": "This map has only one floor.",
    "Wechselt die Anzeige bei Karten mit Etagen (Midwich): beide untereinander → unten → oben → beide. Gilt "
    "bis zur nächsten Map.":
        "Switches what maps with floors (Midwich) show: both one below the other → bottom → top → both. Lasts "
        "until the next map.",
    "Etagen untereinander zeigen": "Show floors one below the other",
    "An: Karten mit Etagen (Midwich) zeigen alle Etagen untereinander, oben über unten – jede so gross wie "
    "eine normale Karte, soweit der Platz reicht. Aus: Sie starten mit der unteren Etage. Der Knopf „Etage“ "
    "oder der Hotkey schaltet jederzeit um.":
        "On: maps with floors (Midwich) show all floors one below the other, top above bottom – each as big as "
        "a normal map, as far as the space allows. Off: they start with the bottom floor. The “Floor” button or "
        "the hotkey switches at any time.",
    "{map} um {deg}° gedreht.": "{map} turned by {deg}°.",
    "Drehung für {map} entfernt.": "Rotation for {map} removed.",
    "Dreht die angezeigte Karte um 90° im Uhrzeigersinn (für jede Map gemerkt). Der Map-Name darüber bleibt "
    "aufrecht, die Zahlen in der Karte drehen sich mit.":
        "Turns the map on display by 90° clockwise (remembered for each map). The map name above it stays "
        "upright, the numbers inside the map turn with it.",
    "Eigene Grösse für {map} entfernt – es gilt wieder der Schieberegler.":
        "Own size for {map} removed – the slider applies again.",
    "Entfernt eigene Grösse und Drehung der angezeigten Map – danach gilt wieder der Schieberegler für alle "
    "Maps.":
        "Removes the own size and rotation of the map on display – the slider for all maps applies again.",
    "Deckkraft": "Opacity",
    "Nur zeigen, wenn DBD das aktive Fenster ist": "Only show while DBD is the active window",
    "Map-Namen über der Karte anzeigen": "Show the map name above the map",
    "Rundentimer unter der Karte anzeigen": "Show the round timer below the map",
    "Transparenter Rand um die Karte": "Transparent edge around the map",

    # ------------------------------------------------------------------ tab detection
    "Map beim Match-Start automatisch erkennen": "Detect the map automatically when a match starts",
    "Overlay ausblenden, sobald ich nicht mehr in der Runde bin": "Hide the overlay as soon as I am out of the round",
    "erkennt Ergebnisbildschirm, Lobby/Menüs, Ladebildschirm und geschlossenes DBD":
        "detects the results screen, lobby/menus, loading screen and DBD being closed",
    "Overlay pausieren, solange ein DBD-Menü offen ist": "Pause the overlay while a DBD menu is open",
    "erkannt am sichtbaren Mauszeiger (ESC-Menü, Ergebnisbildschirm, Lobby)":
        "detected by the visible mouse pointer (ESC menu, results screen, lobby)",
    "Spielsprache (Map-Namen)": "Game language (map names)",
    "Erweitert": "Advanced",
    "Erweitert (Fehlersuche)": "Advanced (troubleshooting)",
    "Technik": "Technical",
    "Auch erkennen, wenn andere Fenster über DBD liegen": "Also detect when other windows cover DBD",
    "Punkte der Score Events oben rechts zählen": "Count the points of the score events top right",
    "im Match bis zu 4 Blicke pro Sekunde auf die Ecke; die Punkte je Kategorie kommen zur Runde":
        "in a match up to 4 looks a second at the corner; the points per category are kept with the round",
    "Liest im Match die Score Events oben rechts (Name, Punkte, Kategorie am Symbol, Füllstand des Rings) und "
    "zählt jede einmal – die Punkte je Kategorie stehen danach bei der Runde.":
        "Reads the score events top right in a match (name, points, category by its icon, how full its ring is) "
        "and counts each once – the points per category are kept with the round afterwards.",
    "Punkte dieser Runde (gezählt, oben rechts): {points}": "Points of this round (counted, top right): {points}",
    "Fensteraufnahme wie bei OBS, nur solange DBD im Hintergrund ist":
        "window capture like OBS, only while DBD is in the background",
    "Scans/Sek.": "Scans/sec.",
    "Rundenende-Erkennung: {state}": "End-of-round detection: {state}",
    "Debug-Bilder speichern": "Save debug pictures",
    "Banner jeder Erkennung für „Erkennung prüfen“ sammeln": "Keep the banner of every detection for \"Check detection\"",
    "{n} Banner gesammelt": "{n} banners kept",
    "1 Banner gesammelt": "1 banner kept",
    "letzte Prüfung: {hits} von {total} erkannt": "last check: {hits} of {total} recognised",
    "Erkennung prüfen": "Check detection",
    "Korpus exportieren …": "Export corpus …",
    "Korpus exportieren": "Export corpus",
    "Korpus-Ordner öffnen": "Open corpus folder",
    "Noch keine Banner gesammelt – sie kommen mit jeder erkannten Map.": "No banners kept yet – they come with every detected map.",
    "Erkennung prüfen: {n} Banner werden neu gelesen …": "Check detection: reading {n} banners again …",
    "Erkennung prüfen fehlgeschlagen: {error}": "Check detection failed: {error}",
    "{hits} von {total} Bannern wieder erkannt ({seconds} s).": "{hits} of {total} banners recognised again ({seconds} s).",
    "{n} nicht lesbar.": "{n} unreadable.",
    "Erkennung prüfen: {text}": "Check detection: {text}",
    "Erkennung prüfen – {stamp}: erwartet {want}, gelesen „{read}“ → {got}": "Check detection – {stamp}: expected {want}, read \"{read}\" → {got}",
    "Die Treffer, die fehlen, stehen im Log.": "The banners that were missed are in the log.",
    "Korpus exportiert: {n} Dateien nach {path}": "Corpus exported: {n} files to {path}",
    "Korpus exportieren fehlgeschlagen: {error}": "Exporting the corpus failed: {error}",
    "Speichert bei jeder erkannten Map den Ausschnitt um die Banner-Linie (Name und Realm) im Datenordner unter corpus/, "
    "höchstens 300 Stück – die Grundlage für „Erkennung prüfen“. Der Ausschnitt kann den linken HUD-Rand mit Spielernamen "
    "zeigen; er bleibt auf diesem PC.":
        "Keeps, for every detected map, the part around the banner line (name and realm) in the data folder under "
        "corpus/, at most 300 – the base of \"Check detection\". The part can show the left HUD edge with player names; "
        "it stays on this PC.",
    "Liest alle gesammelten Banner mit der Erkennung neu und zählt, wie viele wieder die gespeicherte Map ergeben – "
    "nach einem Update oder einer geänderten Spielsprache. Läuft im Hintergrund, Ergebnis im Log.":
        "Reads all kept banners again with the detection and counts how many give the stored map again – after an "
        "update or a changed game language. Runs in the background, result in the log.",
    "Packt alle gesammelten Banner mit ihren Angaben in eine ZIP-Datei – z. B. um sie für die Tests des Projekts "
    "weiterzugeben. Vorher die Bilder ansehen: sie können Spielernamen zeigen.":
        "Puts all kept banners with their details into a ZIP file – e.g. to hand them to the project's tests. Look at "
        "the pictures first: they can show player names.",
    "Öffnet den Ordner corpus/ im Datenordner.": "Opens the corpus/ folder in the data folder.",
    "Bildschirm jetzt scannen": "Scan the screen now",
    "Diagnose kopieren": "Copy diagnostics",

    # ------------------------------------------------------------------ tab server
    "Serverregionen": "Server regions",
    'Haken: Hier sucht DBD gerade. Schloss: gesperrt. Umrandet: deine Auswahl. Sie gilt, sobald du sie anwendest und DBD neu startest.':
        'Check mark: DBD is looking here right now. Lock: blocked. Outlined: your choice. It counts once you apply it and restart DBD.',
    "Region": "Region",
    "Ping messen": "Measure ping",
    "Auswahl anwenden": "Use these regions",
    "Alles freigeben": "Allow all",
    'Mit einem VPN kannst du trotzdem woanders landen. BHVR hat solche Programme weder erlaubt noch verboten – du entscheidest selbst.':
        'With a VPN you can still end up elsewhere. BHVR has neither allowed nor forbidden programs like this – it is up to you.',
    "Warte auf Windows (Administratorrechte) …": "Waiting for Windows (administrator rights) …",
    "Aus": "Off",
    'DBD läuft mit {w}×{h}, kleiner als 1920×1080: Lobby-Knopf und Killername werden unsicherer gelesen, die Map kaum. Wenn möglich das Fenster grösser ziehen.':
        'DBD runs at {w}×{h}, smaller than 1920×1080: the lobby button and the killer name are read less reliably, the map hardly so. Make the window bigger if you can.',
    "DBD-Fenster ist schmaler als 16:9 ({w}×{h}): diese Form ist ungetestet, Map- und "
    "Rundenende-Erkennung können danebenliegen. Am sichersten: 16:9 oder breiter.":
        "DBD window is narrower than 16:9 ({w}×{h}): this shape is untested, map and round-end "
        "detection may be off. Safest: 16:9 or wider.",
    "hosts-Datei nicht lesbar: {error}": "hosts file not readable: {error}",
    'DBD sucht zurzeit nur hier: {regions}.':
        'DBD is only looking here right now: {regions}.',
    'DBD sucht zurzeit überall ausser hier: {regions}.':
        'DBD is looking everywhere right now except here: {regions}.',
    "(keine)": "(none)",
    "Keine eigene Auswahl aktiv, aber andere Einträge sperren Regionen.":
        "No own selection active, but other entries block regions.",
    "Keine Region gesperrt – DBD wählt selbst.": "No region blocked – DBD chooses by itself.",
    "anderen Programmen": "other programs",
    " Es gibt {n} Einträge von {who} für DBD-Server (werden beim Anwenden ersetzt).":
        " There are {n} entries from {who} for DBD servers (replaced when applying).",
    "Serverregionen: {text}": "Server regions: {text}",
    "Messe Ping zu den Serverregionen …": "Measuring ping to the server regions …",
    "Ping fehlgeschlagen: {error}": "Ping failed: {error}",
    "Keine Region hat geantwortet (Internet/Firewall/VPN?).": "No region answered (internet/firewall/VPN?).",
    "Bitte mindestens eine Region auswählen.": "Please select at least one region.",
    "{n} vorhandene Einträge anderer Programme (z. B. Make Your Choice) für DBD-Server werden dabei entfernt.":
        "{n} existing entries of other programs (e.g. Make Your Choice) for DBD servers will be removed.",
    "Danach DBD neu starten, damit es wirkt.": "Then restart DBD for it to take effect.",
    "Serverregionen anwenden": "Apply server regions",
    "Nur noch {names} erlaubt": "Only {names} allowed",
    "Es ist nichts gesperrt.": "Nothing is blocked.",
    "Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen (auch die von Make Your Choice)?":
        "Remove all blocks of DBD server regions from the hosts file (including those of Make Your Choice)?",
    "Alle Sperren für DBD-Serverregionen aus der hosts-Datei entfernen?":
        "Remove all blocks of DBD server regions from the hosts file?",
    "Serverregionen freigeben": "Allow server regions",
    "Alle Regionen freigegeben": "All regions allowed",
    "Serverregionen: {text}. DBD neu starten, damit es wirkt.": "Server regions: {text}. Restart DBD for it to take effect.",
    'Übernommen. DBD jetzt neu starten.':
        'Applied. Restart DBD now.',
    "Keine Änderung nötig.": "No change needed.",
    "unbekannter Fehler": "unknown error",
    "Firewall-Regeln von Make Your Choice („Enforced“) gefunden – sie sperren Regionen unabhängig von der "
    "hosts-Datei. In Make Your Choice „Revert to Default“ drücken.":
        "Firewall rules of Make Your Choice (“Enforced”) found – they block regions regardless of the hosts file. "
        "Press “Revert to Default” in Make Your Choice.",
    "Achtung: Firewall-Regeln von Make Your Choice aktiv (siehe Log).":
        "Attention: firewall rules of Make Your Choice are active (see log).",
    # regions (names, groups, hosts state)
    "Europa": "Europe",
    "Amerika": "Americas",
    "Asien": "Asia",
    "Ozeanien": "Oceania",
    "frei": "allowed",
    "gesperrt": "blocked",
    "gesperrt (fremd)": "blocked (other program)",
    "umgeleitet (fremd)": "redirected (other program)",
    "Frankfurt": "Frankfurt",
    "Irland": "Ireland",
    "London": "London",
    "USA Ost (N. Virginia)": "US East (N. Virginia)",
    "USA Ost (Ohio)": "US East (Ohio)",
    "USA West (N. Kalifornien)": "US West (N. California)",
    "USA West (Oregon)": "US West (Oregon)",
    "Kanada (Zentral)": "Canada (Central)",
    "Südamerika (São Paulo)": "South America (São Paulo)",
    "Tokio": "Tokyo",
    "Seoul": "Seoul",
    "Mumbai": "Mumbai",
    "Singapur": "Singapore",
    "Hongkong": "Hong Kong",
    "Sydney": "Sydney",
    "Name nicht auflösbar": "name cannot be resolved",
    "Start mit Administratorrechten fehlgeschlagen (Fehler {code}).": "Start with administrator rights failed (error {code}).",
    "Abgebrochen (keine Administratorrechte erteilt).": "Cancelled (no administrator rights granted).",
    # connection watch
    "Fehler: {error}": "Error: {error}",

    # ------------------------------------------------------------------ tab statistics
    "Statistik": "Statistics",
    "Maps": "Maps",
    "Log": "Log",                  # 1.50: the page's name, translated in the other languages
    "Map": "Map",
    "Runden": "Rounds",
    "Ø Dauer": "Avg. length",
    "Letzte Runden": "Last rounds",
    "Gesamter Zeitraum": "All time",
    "Heute": "Today",
    "Diese Woche": "This week",
    "Dieser Monat": "This month",
    "Dieses Jahr": "This year",
    "Alle Regionen": "All regions",
    "Alle Killer": "All killers",
    "Häufigste Map": "Most frequent map",
    "Der markierte Name (Skin oder neuer Killer) zählt ab jetzt als der gewählte Killer – auch in allen bisherigen "
    "Runden.": "The selected name (skin or new killer) counts as the chosen killer from now on – in all past rounds "
               "too.",
    "Entfernt alle eigenen Killer-Zuordnungen; die Namen erscheinen wieder so, wie sie gelesen wurden.":
        "Removes all own killer assignments; the names show up again as they were read.",
    "Zuordnen": "Assign",
    "Warte auf Map": "Waiting for map",
    "Solange DBD läuft und keine Karte eingeblendet ist, zeigt das Overlay eine kleine Karte: „Warte auf Map“, "
    "darunter Suche/Lobby (z. B. „Suche läuft: 02:13 · Nurse“) oder die letzte Runde. Gilt nicht, wenn du die "
    "Karte selbst ausgeblendet hast.":
        "While DBD runs and no map is shown, the overlay shows a small card: \"Waiting for map\", below it the "
        "search/lobby (e.g. \"Searching: 02:13 · Nurse\") or the last round. Not when you hid the map yourself.",
    "Ohne Karte: „Warte auf Map“ und Lobby-Status anzeigen": "Without a map: show \"Waiting for map\" and the lobby state",
    "Killer der Runde:": "Killer of the round:",
    "Killer setzen": "Set killer",
    "Notiz zum Killer:": "Note on the killer:",
    "Um diese Tageszeit ({span} Uhr) am schnellsten: {region} – Wartezeit {wait} (Median), {n} Runden":
        "Fastest at this time of day ({span} h): {region} – waiting {wait} (median), {n} rounds",
    "Ø {ping} ms": "Ø {ping} ms",
    "danach {region} ({wait})": "then {region} ({wait})",
    "Notiz speichern": "Save note",
    "Notiz zu {killer} gespeichert.": "Note on {killer} saved.",
    "Notiz zu {killer} gelöscht.": "Note on {killer} removed.",
    "Eigene Notiz zum markierten Killer, z. B. „Lithe, nicht vaulten“. Erscheint im Spiel unter der Map-Notiz, sobald "
    "dieser Killer in der Runde ist (eigener Killer oder, als Survivor, der aus der Lobby). Leer speichern löscht sie.":
        "Your own note on the marked killer, e.g. \"lithe, don't vault\". Shown in the game below the map note as soon "
        "as this killer is in the round (your own killer or, as survivor, the one from the lobby). Saving it empty "
        "removes it.",
    "Killer konnte nicht gespeichert werden: {error}": "Could not save the killer: {error}",
    "Killer für {map} ({when}) auf {killer} gesetzt.": "Killer for {map} ({when}) set to {killer}.",
    "Map der Runde:": "Map of the round:",
    "Setzt die Map nur für die markierten Runden – wenn das Banner falsch gelesen wurde. Statistik, eigener Rekord und die "
    "Verknüpfung mit den Match-Daten folgen; die Aufnahme behält ihren Namen.":
        "Sets the map for the marked rounds only – when the banner was read wrongly. Statistics, own record and the link "
        "to the match data follow; the recording keeps its name.",
    "Map setzen": "Set map",
    "Map konnte nicht gespeichert werden: {error}": "Could not save the map: {error}",
    "Map der Runde vom {when} auf {map} gesetzt.": "Map of the round of {when} set to {map}.",
    "Setzt den Killer nur für die markierte Runde und zählt sie als Killer-Runde – z. B. wenn sie fälschlich als "
    "Survivor gezählt wurde oder der Name falsch gelesen wurde.":
        "Sets the killer for the selected round only and counts it as a killer round – e.g. if it was wrongly counted "
        "as survivor or the name was misread.",
    "Zuordnungen löschen": "Delete assignments",
    "„{name}“ zählt jetzt als {killer}.": "\"{name}\" now counts as {killer}.",
    "Alle eigenen Killer-Zuordnungen löschen?": "Delete all own killer assignments?",
    "Killer-Zuordnungen gelöscht.": "Killer assignments deleted.",
    "ohne Region": "no region",
    "Anteil": "Share",
    "Wann": "When",
    "Dauer": "Length",
    "Alle Runden löschen …": "Delete all rounds …",
    "Runde löschen": "Delete round",
    "Ø {kills} Kills · {n} Runden": "Avg. {kills} kills · {n} rounds",
    "Killer: Ø {kills} Kills, {four}× 4K ({n})": "Killer: avg. {kills} kills, {four}× 4K ({n})",
    "Survivor: {share} entkommen ({n})": "Survivor: {share} escaped ({n})",
    "{share} entkommen · {n} Runden": "{share} escaped · {n} rounds",
    "Eigene Bilanz unter dem Timer": "Own record below the timer",
    "Eigene Notiz unter dem Timer": "Own note below the timer",
    "Zeigt deine eigene Notiz zur Map unter dem Rundentimer – geschrieben auf der Seite Maps (Map anklicken "
    "oder Rechtsklick → „Notiz bearbeiten …“), höchstens vier Zeilen.":
        "Shows your own note on the map below the round timer – written on the Maps page (click a map or right "
        "click → \"Edit note …\"), at most four lines.",
    "Deine Notiz zu dieser Map – wird beim Tippen gespeichert und im Spiel unter dem Timer gezeigt (höchstens vier "
    "Zeilen). Leer = keine Notiz.":
        "Your note on this map – saved while you type and shown in the game below the timer (at most four lines). "
        "Empty = no note.",
    "Eigene Notiz (im Spiel unter dem Timer)": "Own note (in the game below the timer)",
    "z. B. Shack links vom Main, Gen im Keller …": "e.g. shack left of main, gen in the basement …",
    "Notiz bearbeiten …": "Edit note …",
    "Map-Stile": "Map styles",
    "Alle auf einmal": "All at once",
    "Kartenstile für {map} werden im Hintergrund erstellt.": "The map styles of {map} are being made in the background.",
    "Kartenstil {style} für {map} wird im Hintergrund erstellt.": "The map style {style} of {map} is being made in the background.",
    "Eigene Notiz": "Own note",
    "Eigene Notiz: {note}": "Own note: {note}",
    "Zeigt unter dem Rundentimer, wie es dir auf dieser Map bisher ging: als Killer Ø Kills, als Survivor den "
    "Anteil Escapes – aus den Runden mit Daten der Stats-Seite, ab 3 Runden.":
        "Shows below the round timer how you have done on this map so far: average kills as killer, share of "
        "escapes as survivor – from the rounds with stats-page data, from 3 rounds on.",
    "Entfernt die markierte Runde aus der Statistik – z. B. eine Map, die mitten im Match falsch erkannt wurde. "
    "Fragt vorher nach.":
        "Removes the marked round from the statistics – e.g. a map read wrongly in the middle of a match. Asks "
        "first.",
    "Runde {what} aus der Statistik löschen?": "Delete round {what} from the statistics?",
    "Runde konnte nicht gelöscht werden: {error}": "Could not delete the round: {error}",
    'Nichts gelöscht: Diese Runden haben sich seit der Frage geändert. Bitte noch einmal auswählen.':
        'Nothing deleted: these rounds have changed since the question. Please select them again.',
    "Runde gelöscht: {map} ({when}).": "Round deleted: {map} ({when}).",
    "Noch keine Runden gespeichert.": "No rounds saved yet.",
    "Alle Runden löschen": "Delete all rounds",
    "Alle gespeicherten Runden löschen? Vorher wird eine Kopie in {folder}/ angelegt.":
        "Delete all saved rounds? A copy goes to {folder}/ first.",
    "Es sind keine Runden gespeichert.": "No rounds are saved.",
    "Die Kopie in {folder}/ konnte nicht angelegt werden – die Runden bleiben gespeichert.":
        "The copy in {folder}/ could not be made – the rounds stay saved.",
    '1 Änderung wartet noch: anwenden und DBD neu starten.':
        '1 change is waiting: apply it and restart DBD.',
    '{n} Änderungen warten noch: anwenden und DBD neu starten.':
        '{n} changes are waiting: apply them and restart DBD.',
    "Öffnet die markierten Runden bzw. Clips nacheinander im grossen Editor – als eine Montage (mehrere markieren: Strg- oder Umschalt-Klick).":
        "Opens the marked rounds or clips one after another in the big editor – as one montage (mark several: Ctrl- or Shift-click).",
    "Ursache: {cause}": "Cause: {cause}",
    "Keine Region ausgewählt – für „Auswahl anwenden“ mindestens eine auswählen.":
        "No region selected – select at least one for \"Use these regions\".",
    "Anwenden": "Apply",
    "Freigeben": "Unblock",
    "Importieren": "Import",
    "Markieren": "Mark",
    "Runde läuft noch":
        "Round still running",
    "Beendest du Fog Scout jetzt, wird diese Runde nicht fertig erfasst. Eine laufende Aufnahme endet hier und bleibt erhalten.":
        "If you quit Fog Scout now, this round is not recorded to its end. A running recording ends here and is kept.",
    "Weiterlaufen lassen":
        "Keep running",
    "Trotzdem beenden": "Quit anyway",
    "Rundenverlauf gelöscht.": "Round history deleted.",
    "Löscht alle gespeicherten Runden (Datei rounds.jsonl) – nach einer Rückfrage, vorher kommt eine Kopie in den Ordner backup.":
        "Deletes all saved rounds (file rounds.jsonl) – after asking; a copy goes to the backup folder first.",

    # ------------------------------------------------------------------ tab log
    "Leeren": "Clear",
    "Log-Datei öffnen": "Open log file",

    # ------------------------------------------------------------------ tab settings
    "Sprache und Darstellung": "Language and appearance",
    "Wirkt nach dem nächsten Start des Programms.": "Takes effect the next time the program starts.",
    "Sprache geändert – wirkt nach dem nächsten Start des Programms.":
        "Language changed – takes effect the next time the program starts.",
    "Dark Mode": "Dark mode",
    "Hotkeys": "Hotkeys",
    "Standard": "Defaults",
    "Zum Ändern anklicken und die neue Tastenkombination drücken.": "Click to change, then press the new key combination.",
    "Start und Infobereich": "Start and notification area",
    "Beim Minimieren in den Infobereich": "Minimise to the notification area",
    "Mit Windows starten": "Start with Windows",
    "Updates": "Updates",
    "Beim Start Updates installieren": "Install updates at start",
    "nur über start.bat bzw. die Desktop-Verknüpfung; eigene Änderungen werden nie überschrieben":
        "only via start.bat or the desktop shortcut; your own changes are never overwritten",
    "Eigene Map-Zuordnungen": "Own map assignments",
    "Jetzt nach Updates suchen": "Check for updates now",
    "Aktualisieren und neu starten": "Update and restart",
    "Suche nach Updates …": "Checking for updates …",
    "Bei neuem Update":
        "When there is an update",
    "Pop-up zeigen":
        "Show a pop-up",
    "Automatisch installieren":
        "Install automatically",
    "Nicht suchen":
        "Do not check",
    "Update verfügbar":
        "Update available",
    "Fog Scout {version} ist da – zum Installieren das Fenster öffnen.":
        "Fog Scout {version} is here – open the window to install it.",
    "Fog Scout {version} (Build {build}) ist da. Jetzt laden und installieren? Das Programm schliesst sich danach und startet neu.":
        "Fog Scout {version} (build {build}) is here. Download and install it now? The program then closes and starts again.",
    "Die automatische Installation dieses Updates ist nicht durchgelaufen.":
        "The automatic installation of this update did not finish.",
    "Update auf Fog Scout {version}":
        "Update to Fog Scout {version}",
    "Download":
        "Download",
    "Prüfung":
        "Check",
    "Installation":
        "Installation",
    "Wird heruntergeladen":
        "Downloading",
    "Bereit zum Installieren":
        "Ready to install",
    "Wird installiert":
        "Installing",
    "Warten auf deine Zustimmung":
        "Waiting for your permission",
    "Update unterbrochen":
        "Update interrupted",
    "Erneut versuchen":
        "Try again",
    "Minimieren":
        "Minimise",
    "{got} von {total} MB":
        "{got} of {total} MB",
    "noch etwa {n} s":
        "about {n} s left",
    "noch etwa {n} min":
        "about {n} min left",
    "Windows fragt, ob das Setup Änderungen vornehmen darf. Mit „Ja“ geht es weiter.":
        "Windows asks whether the setup may make changes. It goes on with “Yes”.",
    "Windows fragt nach Administratorrechten …": "Windows is asking for administrator rights …",
    "Fog Scout schliesst sich gleich. Danach zeigt das Setup den Fortschritt und startet Fog Scout neu.":
        "Fog Scout closes in a moment. The setup then shows the progress and starts Fog Scout again.",
    "Installiert wird, sobald DBD, Aufnahmen und Editoren geschlossen sind.":
        "It is installed as soon as DBD, recordings and editors are closed.",
    "Später":
        "Later",
    "Update-Prüfung fehlgeschlagen: {error}": "Update check failed: {error}",
    "Kein Update – Version {version} (Build {build}) ist aktuell.": "No update – version {version} (build {build}) is current.",
    "Update verfügbar: {old} → {new} (Build {build}).": "Update available: {old} → {new} (build {build}).",
    "Lade Update …": "Downloading update …",
    "GitHub antwortet gerade nicht (HTTP {code}) – bitte in einigen Minuten erneut versuchen.":
        "GitHub is not answering right now (HTTP {code}) – please try again in a few minutes.",
    "Keine Antwort von GitHub (Zeitüberschreitung/Verbindung) – bitte später erneut versuchen.":
        "No answer from GitHub (timeout/connection) – please try again later.",
    "GitHub antwortet nicht – neuer Versuch {n} von {total} …": "GitHub is not answering – try {n} of {total} …",
    "Lade Update … {pct} %": "Downloading update … {pct} %",
    "Update nicht geladen: {error}": "Update not downloaded: {error}",
    "Update {version} (Build {build}) geladen und geprüft.": "Update {version} (build {build}) downloaded and checked.",
    "Update installieren": "Install update",
    "Fog Scout {version} (Build {build}) ist geladen und per SHA-256 geprüft. Jetzt installieren? Das Programm schliesst sich und startet danach neu.":
        "Fog Scout {version} (build {build}) is downloaded and checked with SHA-256. Install it now? The program closes and starts again afterwards.",
    "Installieren": "Install",
    "Programm schliesst sich und installiert das Update …": "The program closes and installs the update …",
    "Das Update wurde nicht gestartet: Die Setup-Datei hat sich seit dem Download verändert oder fehlt. Bitte das Update noch einmal laden.":
        "The update was not started: the setup file changed since the download or is missing. Please download the update once more.",
    "Das Update wurde nicht gestartet: Die Setup-Datei liess sich nicht sicher bereitstellen ({error}). Bitte das Update noch einmal laden.":
        "The update was not started: the setup file could not be put in place safely ({error}). Please download the update again.",
    "Das Setup konnte nicht gestartet werden (Abfrage nach Administratorrechten abgebrochen?). Erneut versuchen oder das Setup selbst starten:\n{path}":
        "The setup could not be started (administrator prompt cancelled?). Try again or start the setup yourself:\n{path}",
    "Neustart nicht möglich: {error}": "Restart not possible: {error}",
    "Nur unter Windows: bitte das Programm über start.bat neu starten.": "Windows only: please restart the program via start.bat.",
    "Programm startet neu und installiert das Update …": "The program restarts and installs the update …",
    "Fragt GitHub, ob es eine neue Version gibt (nur bei diesem Klick). Installiert wird erst mit „Aktualisieren "
    "und neu starten“.":
        "Asks GitHub whether there is a new version (only on this click). It is installed only with “Update and "
        "restart”.",
    "Beendet das Programm und startet es über start.bat neu – dabei wird das Update installiert. Die installierte Version lädt das Setup, prüft es per SHA-256 und fragt vor dem Installieren.":
        "Closes the program and starts it again through start.bat – which installs the update. The installed version downloads the setup, checks it with SHA-256 and asks before installing.",
    "Alle löschen": "Delete all",
    "Datenordner öffnen": "Open data folder",
    "Karten-Ordner öffnen": "Open maps folder",
    "liest vom Spiel nur Bildschirmpixel und Fensterinfos, sendet keine Eingaben ans Spiel.": "of the game it reads only screen pixels and window information; it sends no input to the game.",
    "Inoffizielles Fan-Tool, nicht von Behaviour Interactive genehmigt – Nutzung auf eigene Gefahr (siehe LICENSE).":
        "Unofficial fan tool, not approved by Behaviour Interactive – use at your own risk (see LICENSE).",
    "Kartenbilder: Lethia und diesermerlin (hens333.com/callouts, mit Erlaubnis von Hens) · Map-Namen: Luca Fontanot (DBD Map Overlay).":
        "Map pictures: Lethia and diesermerlin (hens333.com/callouts, with permission from Hens) · map names: Luca Fontanot (DBD Map Overlay).",
    "Keine. Unbekannte Map-Namen lassen sich nach dem Match im Hauptfenster zuordnen.":
        "None. Unknown map names can be assigned in the main window after the match.",
    "Eigene Zuordnungen": "Own assignments",
    "Alle eigenen Map-Zuordnungen löschen?": "Delete all own map assignments?",
    "Eigene Map-Zuordnungen gelöscht.": "Own map assignments deleted.",
    "Spielsprachen: {langs}": "Game languages: {langs}",
    "Wird eingerichtet …": "Setting up …",
    "Startet ab jetzt mit Windows im Infobereich.": "From now on starts with Windows in the notification area.",
    "Startet nicht mehr mit Windows.": "No longer starts with Windows.",
    "Startet ab jetzt mit Windows im Infobereich (abschaltbar unter Einstellungen → Allgemein).":
        "From now on starts with Windows in the notification area (can be switched off under "
        "Settings → General).",
    "Autostart mit Windows fehlgeschlagen: {error}": "Starting with Windows could not be set up: {error}",
    "Fehlgeschlagen: {error}": "Failed: {error}",
    "Nur unter Windows.": "Windows only.",
    "Einrichtung der Verknüpfung fehlgeschlagen: {error}": "Setting up the shortcut failed: {error}",
    "Verknüpfung erstellt: {path}": "Shortcut created: {path}",
    "Aufgabe konnte nicht angelegt werden: {error}": "The scheduled task could not be created: {error}",
    "Verknüpfung konnte nicht angelegt werden: {error}": "The shortcut could not be created: {error}",
    "Symbol im Infobereich nicht verfügbar ({error}) – Minimieren wie gewohnt.":
        "Notification area icon not available ({error}) – minimising works as usual.",
    "Öffnen nur unter Windows: {path}": "Opening only works on Windows: {path}",
    "Kann {path} nicht öffnen: {error}": "Cannot open {path}: {error}",
    "Fenster öffnen": "Open window",
    "Beenden": "Quit",

    # ------------------------------------------------------------------ hotkeys
    "Hotkey: {keys}": "Hotkey: {keys}",
    "Hotkey {keys} ({action}) nicht verfügbar: {why}.": "Hotkey {keys} ({action}) not available: {why}.",
    "{n} Hotkey(s) nicht verfügbar – siehe Log.": "{n} hotkey(s) not available – see log.",
    "– aus –": "– off –",
    "Tasten drücken …": "Press keys …",
    "Neue Kombination drücken – Esc bricht ab, Entf schaltet den Hotkey aus.":
        "Press the new combination – Esc cancels, Delete switches the hotkey off.",
    "{keys} ist schon „{action}“ – andere wählen.": "{keys} is already “{action}” – choose another one.",
    "aus": "off",
    "an": "on",
    "Hotkey {action}: {keys}.": "Hotkey {action}: {keys}.",
    "Standard-Hotkeys wiederhergestellt.": "Default hotkeys restored.",
    "Strg": "Ctrl",
    "Taste „{key}“ geht nicht als Hotkey": "Key “{key}” cannot be used as a hotkey",
    "Bitte mit Strg und/oder Alt kombinieren": "Please combine with Ctrl and/or Alt",
    "schon von einem anderen Programm belegt": "already used by another program",
    "keine gültige Tastenkombination": "not a valid key combination",

    # ------------------------------------------------------------------ overlay / map actions
    "Für „{map}“ gibt es kein Bild.": "There is no picture for “{map}”.",
    "Bild konnte nicht geladen werden: {path} ({error})": "Picture could not be loaded: {path} ({error})",
    "Map gewählt: {map}": "Map chosen: {map}",
    "Noch keine Map gewählt.": "No map chosen yet.",
    "Overlay eingeblendet.": "Overlay shown.",
    "Overlay ausgeblendet.": "Overlay hidden.",
    "„{map}“ hat nur ein Layout.": "“{map}” has only one layout.",
    "Layout manuell gewechselt": "layout changed by hand",
    "Scanne den Bildschirm nach Map- oder Realm-Namen …": "Scanning the screen for map or realm names …",
    "Testanzeige": "test display",
    "Test: Overlay 10 s lang an seiner normalen Position, mit Systemwerten, „Heute“ und Musik (Beispielwerte, wenn "
    "nichts anliegt) – nochmal drücken beendet den Test.":
        "Test: overlay for 10 s at its normal position, with system values, \"Today\" and music (sample values when "
        "nothing is there) – press again to end the test.",
    "Links": "Left",
    "Mittig": "Centred",
    "Rechts": "Right",
    "Im Balken": "In the bar",
    "Abstand": "Gap",
    "Zeile CPU (Temperatur, Last)": "Row CPU (temperature, load)",
    "Zeile GPU (Temperatur, Last)": "Row GPU (temperature, load)",
    "Zeile Hotspot / GPU-Speicher (HWiNFO)": "Row hot spot / GPU memory (HWiNFO)",
    "Zeile VRAM": "Row VRAM",
    "Zeile RAM": "Row RAM",
    "Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.":
        "Row of the system values on/off. The warnings \"CPU/GPU THROTTLED\" always show.",
    "Zeile in den Systemwerten an/aus – Hotspot und Memory Junction kommen nur mit HWiNFO.":
        "Row of the system values on/off – hot spot and memory junction only come with HWiNFO.",
    "Zeile in den Systemwerten an/aus.": "Row of the system values on/off.",
    "Test beendet.": "Test ended.",
    "Diagnose in die Zwischenablage kopiert (auch als diagnose.txt gespeichert).":
        "Diagnostics copied to the clipboard (also saved as diagnose.txt).",
    "Alle Elemente mit der Maus ziehen (im Spiel oder in der Vorschau): Karte, Infos, Systemwerte, Heute, Eingaben, Musik. Rechtsklick auf ein Element = Menü (Ausblenden, Position zurücksetzen, Sperren), Strg+Mausrad = Grösse. Danach „Fertig“ oder Hotkey.":
        "Drag every element with the mouse (in the game or in the preview): map, infos, system values, today, "
        "inputs, music. Right click on an element = menu (hide, reset position, lock), Ctrl+mouse wheel = size. "
        "Then “Done” or the hotkey.",
    "{name} wieder an seinem üblichen Platz.": "{name} back at its usual place.",
    "Karte": "Map",
    "Systemwerte": "System values",
    "Musik": "Music",
    "Eingaben": "Inputs",
    "Verschieben aktiv – ziehen (rastet ein, Alt = frei), Pfeiltasten = fein, Ecke/Strg+Mausrad = Grösse, Rechtsklick = Menü":
        "Moving is on – drag (snaps, Alt = free), arrow keys = fine, corner/Ctrl+wheel = size, right click = menu",
    "Position zurücksetzen": "Reset position",
    "Rückgängig": "Undo",
    "Karte darf grösser als der Balken werden": "The map may grow bigger than the bar",
    "Alle Maps gleich gross": "Every map the same size",
    "Jede Karte passt in dasselbe Quadrat: die längere Seite ist so gross wie der Grössen-Regler, auch bei breiten Karten. Grössenänderungen (Regler, Hotkeys, Strg+Mausrad) gelten dann für alle Maps statt nur für die angezeigte; eigene Grössen einzelner Maps ruhen. Wird je Fenstergrösse gemerkt.": "Every map fits into the same square: its longer side is as large as the size slider, wide maps too. Size changes (slider, hotkeys, Ctrl+wheel) then apply to all maps instead of only the one on display; the own sizes of single maps rest. Remembered per window size.",
    "Realm und Map-Name im Kopf der Karte": "Realm and map name in the card's header",
    "Aus: Die Karte zeigt weder Realm noch Map-Name – nur das Kartenbild und die Zeilen. Im klassischen Stil wird der ins Kartenbild gezeichnete Name abgeschnitten.": "Off: the card shows neither realm nor map name – only the map picture and the lines. In the classic style the name drawn into the map picture is cut off.",
    "alle Maps": "all maps",
    "Karte füllt den Balken aus": "The map fills the bar",
    "Erlaubt jede Kartengrösse: Ist die Karte breiter als der schwarze Balken, bleibt sie an dessen Aussenrand und ragt ins Spielbild. Aus: Die Karte wird nie breiter als der Balken (auf 3440×1440 etwa 31 % der Bildhöhe).":
        "Allows any map size: when the map is wider than the black bar it stays at the bar's outer edge and reaches into the game picture. Off: the map is never wider than the bar (about 31 % of the height on 3440×1440).",
    "Die Karte wird so gross, dass sie den schwarzen Balken von links bis rechts ausfüllt (bis auf den Abstand zum Rand); der Grössen-Regler gilt dann nicht. Eine hohe Karte stoppt an der Bildhöhe.":
        "The map grows until it fills the black bar from left to right (except for the distance to the edge); the size slider does not apply then. A tall map stops at the picture's height.",
    "Nimmt die letzte Änderung an Position oder Grösse zurück (Karte, Systemwerte, Musik) – auch mit Strg+Z auf dieser Seite. Ein ganzes Ziehen zählt als ein Schritt.":
        "Takes back the last change of place or size (map, system values, music) – also with Ctrl+Z on this page. A whole drag counts as one step.",
    "Merkt Position und Grösse aller Elemente getrennt für jede Grösse des DBD-Fensters (z. B. Vollbild 3440×1440 und ein kleineres Fenster) und lädt sie automatisch, sobald DBD in dieser Grösse läuft.":
        "Remembers place and size of every element separately for each size of the DBD window (e.g. full screen 3440×1440 and a smaller window) and loads them by itself as soon as DBD runs at that size.",
    "Nichts rückgängig zu machen.": "Nothing to undo.",
    "Position/Grösse rückgängig gemacht.": "Place/size undone.",
    "Position und Grösse je DBD-Fenstergrösse merken": "Remember place and size per DBD window size",
    "DBD-Fenster {size}: Layout für diese Grösse geladen.": "DBD window {size}: layout of this size loaded.",
    "DBD-Fenster {size}: neue Grösse – Layout wird ab jetzt dafür gemerkt.":
        "DBD window {size}: new size – the layout is remembered for it from now on.",
    "Position zurückgesetzt (automatisch).": "Position reset (automatic).",
    "keine Map": "no map",
    "ausgeblendet": "hidden",
    "Menü offen": "menu open",
    "aktives Fenster ist {window}": "active window is {window}",
    "DBD-Fenster {w}×{h}": "DBD window {w}×{h}",
    "Bildschirm": "screen",
    "Overlay sichtbar bei {pos} über {src}.": "Overlay visible at {pos} over {src}.",
    "Overlay pausiert: {reason}.": "Overlay paused: {reason}.",
    "{text} – Details in fogscout.log": "{text} – details in fogscout.log",
    "{text} ({n}× seit {since}) – Details in fogscout.log": "{text} ({n}× since {since}) – details in fogscout.log",
    "Erkennung neu gestartet ({n}/{total})": "Detection restarted ({n}/{total})",

    # ------------------------------------------------------------------ detection events
    "Map-Banner gefunden, lese …": "Map banner found, reading …",
    "automatisch erkannt ({p})": "detected automatically ({p})",
    "Layout {n} ({p})": "Layout {n} ({p})",
    "Rundentimer gestartet.": "Round timer started.",
    "Rundentimer gestoppt: {time}.": "Round timer stopped: {time}.",
    "Erkannt: {map} – gelesen „{name}“ / „{realm}“": "Detected: {map} – read “{name}” / “{realm}”",
    "Layout unsicher – falls falsch: Layout-Knopf oder {keys}.": "Layout unsure – if wrong: layout button or {keys}.",
    "Mitten in der Runde „{name}“ / „{realm}“ gelesen (am ehesten {map}) – ignoriert: Map-Banner gibt es nur am "
    "Rundenstart, und die Lesung war nicht eindeutig.":
        "Read “{name}” / “{realm}” in the middle of the round (closest: {map}) – ignored: map banners only appear "
        "at the start of a round, and the read was not clear.",
    "Banner gesehen, aber keine bekannte Map: „{text}“. Map manuell wählen oder mit „Zuordnen …“ dauerhaft "
    "zuordnen.":
        "Banner seen, but no known map: “{text}”. Choose the map by hand or assign it for good with “Assign …”.",
    "Runde vorbei ({reason}) – Overlay ausgeblendet.": "Round over ({reason}) – overlay hidden.",
    "Runde vorbei ({reason}).": "Round over ({reason}).",
    "Menü offen – Overlay pausiert.": "Menu open – overlay paused.",
    "Zurück im Spiel – Overlay wieder sichtbar.": "Back in the game – overlay visible again.",
    "Die Erkennung ist abgestürzt – Details in fogscout.log": "The detection crashed – details in fogscout.log",
    "Die Erkennung ist abgestürzt:": "The detection crashed:",
    "Die Erkennung ist abgestürzt – bitte Fog Scout neu starten.": "The detection crashed – please restart Fog Scout.",
    "Nichts gefunden": "Nothing found",
    "Runde gilt jetzt für {map} (vorher {old}).": "The round now counts for {map} (before: {old}).",
    "settings.json war nicht lesbar ({error}) – Standardwerte geladen. Bis zum Neustart wird nichts gespeichert.":
        "settings.json could not be read ({error}) – defaults loaded. Nothing is saved until the restart.",
    "settings.json war nicht lesbar ({error}) – Standardwerte geladen, die alte Datei liegt als settings.json.broken daneben.":
        "settings.json could not be read ({error}) – defaults loaded, the old file was kept as settings.json.broken.",
    "Scan fehlgeschlagen: {error}": "Scan failed: {error}",
    "per Scan gefunden: „{text}“": "found by scan: “{text}”",
    "Scan ({s} s): {map}": "Scan ({s} s): {map}",
    "Realm „{realm}“ hat nur diese Map": "Realm “{realm}” has only this map",
    "Scan: Realm „{realm}“ gefunden – bitte Map in der Liste wählen.": "Scan: realm “{realm}” found – please choose the map in the list.",
    "Scan ({s} s): kein Map- oder Realm-Name auf dem Bildschirm.": "Scan ({s} s): no map or realm name on the screen.",
    # end-of-round reasons and state (matchend / detector / worker)
    "Ergebnisbildschirm": "results screen",
    "Lobby/Menü": "lobby/menu",
    "Ladebildschirm": "loading screen",
    "Clip wird geladen …": "Loading clip …",
    "Vorschaubild und Zeitleiste kommen aus der Aufnahme.": "Preview picture and timeline are read from the recording.",
    "{n} von {total} Bildern": "{n} of {total} pictures",
    "Lädt länger als erwartet – das Fenster ist trotzdem bedienbar.": "Taking longer than expected – the window works anyway.",
    "DBD wurde geschlossen": "DBD was closed",
    "Menü/Lobby (Mauszeiger lange sichtbar)": "menu/lobby (mouse pointer visible for a long time)",
    "keine Map angezeigt": "no map shown",
    "Runde vorbei ({reason})": "round over ({reason})",
    "wartet, bis du im Match bist (Map manuell gewählt)": "waiting until you are in a match (map chosen by hand)",
    "Menü offen – Overlay pausiert": "menu open – overlay paused",
    "im Match": "in match",
    "Ausblenden nach der Runde aus": "hiding after the round off",
    "Mauszeiger-Hinweis aus": "mouse pointer cue off",
    "Mauszeiger-Hinweis ab dem nächsten Map-Banner": "mouse pointer cue from the next map banner",
    "Mauszeiger: –": "mouse pointer: –",
    "Mauszeiger sichtbar": "mouse pointer visible",
    "Mauszeiger verborgen": "mouse pointer hidden",
    "Runde vorbei – wartet auf die nächste Map": "round over – waiting for the next map",
    "Automatische Erkennung ist aus": "Automatic detection is off",
    "DBD ist minimiert": "DBD is minimised",
    "DBD gefunden ({w}×{h}) – warte auf Map-Banner": "DBD found ({w}×{h}) – waiting for the map banner",
    "DBD nicht gefunden – Erkennung startet, sobald DBD läuft": "DBD not found – detection starts once DBD runs",
    "Bildschirmaufnahme fehlgeschlagen: {error}": "Screen capture failed: {error}",
    "Aufnahme ist schwarz – DBD im Modus „Fenster-Vollbild“ betreiben":
        "Capture is black – run DBD in “Windowed Fullscreen” mode",
    "Fensteraufnahme nicht möglich, nutze Bildschirmaufnahme ({error})":
        "Window capture not possible, using screen capture ({error})",
    "DBD im Hintergrund – Fensteraufnahme aktiv: die Map wird auch erkannt, wenn andere Fenster darüber liegen.":
        "DBD in the background – window capture active: the map is detected even when other windows cover it.",
    "Rundenende-Erkennung für die gewählte Map ist jetzt aktiv.": "End-of-round detection for the chosen map is now active.",
    "Mauszeiger war beim Map-Banner sichtbar – Menü-Erkennung per Mauszeiger ist für diese Runde aus.":
        "The mouse pointer was visible at the map banner – menu detection by mouse pointer is off for this round.",

    # ------------------------------------------------------------------ assign dialog
    "Map zuordnen": "Assign map",
    "Gelesen: „{text}“": "Read: “{text}”",
    "Welche Map war das? Der Name wird künftig automatisch erkannt.":
        "Which map was it? The name will be recognised automatically from now on.",
    "Bitte eine Map auswählen.": "Please choose a map.",
    "Abbrechen": "Cancel",
    "„{text}“ wird jetzt als {map} erkannt (eigene Zuordnung).": "“{text}” is now recognised as {map} (own assignment).",
    "zugeordnet: „{text}“": "assigned: “{text}”",
    "Der gelesene Text ist zu kurz.": "The text read is too short.",
    "Unbekannte Map.": "Unknown map.",
    "„{text}“ ist schon der Name von {map}.": "“{text}” is already the name of {map}.",

    # ------------------------------------------------------------------ picture dialog
    "Kartenbild hinzufügen": "Add map picture",
    "eigenes Bild": "own picture",
    "Kartenbild gespeichert: {path}": "Map picture saved: {path}",
    "Eigenes Kartenbild für {map} gespeichert: {path}": "Own map picture for {map} saved: {path}",
    "wird ab jetzt automatisch erkannt.": "is detected automatically from now on.",
    "Eigenes Kartenbild für {map} gelöscht – das mitgelieferte gilt wieder.":
        "Own map picture for {map} deleted – the supplied one is used again.",
    "Bitte den Namen der Map eingeben.": "Please enter the name of the map.",
    "„{name}“ gibt es schon ({map}) – dann „Bild einer vorhandenen Map ersetzen“ wählen.":
        "“{name}” already exists ({map}) – choose “Replace the picture of an existing map” instead.",
    "Noch kein Bild gewählt (PNG, JPG, WebP, GIF)": "No picture chosen yet (PNG, JPG, WebP, GIF)",
    "Für welche Map?": "For which map?",
    "Ergebnis": "Result",
    "Eigenes Bild löschen": "Delete own picture",
    "Speichern": "Save",
    "Bilder": "Pictures",
    "Kartenbild wählen": "Choose map picture",
    "Für diese Map lässt sich kein Bild speichern.": "No picture can be saved for this map.",
    "Erst ein Bild wählen.": "Choose a picture first.",
    "Das ist kein lesbares Bild: {error}": "This is not a readable picture: {error}",
    "Bild konnte nicht verarbeitet werden: {error}": "The picture could not be processed: {error}",
    "Speichern fehlgeschlagen: {error}": "Saving failed: {error}",
    "Eigenes Bild für „{map}“ löschen?": "Delete your own picture for “{map}”?",
    "Löschen fehlgeschlagen: {error}": "Deleting failed: {error}",
    "Bild wählen …": "Choose picture …",
    "Bild einer vorhandenen Map ersetzen": "Replace the picture of an existing map",
    "Neue Map (fehlt im Programm)": "New map (missing in the program)",
    "Name": "Name",
    "Name so, wie er im Map-Banner steht – dann wird die Map automatisch erkannt.":
        "Name as shown in the map banner – then the map is detected automatically.",
    "Hintergrund entfernen (Dunkelblau und Graulila der Community-Karten) und Rand abschneiden":
        "Remove the background (dark blue and grey violet of the community maps) and cut off the border",
    "Ordner öffnen": "Open folder",
    "Animiertes GIF: wird unverändert übernommen.": "Animated GIF: used unchanged.",

    # ------------------------------------------------------------------ 1.14.2: splash screen
    "Wird gestartet …": "Starting …",
    "Version {version}": "Version {version}",
    "Lade Maps …": "Loading maps …",
    "Bereite Overlay vor …": "Preparing the overlay …",
    "Baue Oberfläche …": "Building the interface …",
    "Starte Erkennung …": "Starting the detection …",
    "Öffne Fenster …": "Opening the window …",
    "Fog Scout ist bereit.": "Fog Scout is ready.",
    # ------------------------------------------------------------------ 1.14: overview card "Schnell ein/aus" (1.24.1: "Funktionen")
    "Automatische Erkennung": "Automatic detection",
    "Aufnahmen mit OBS": "Recordings with OBS",
    "Lobby-Meldung": "Lobby notification",
    "Systemwerte im Spiel": "System values in game",
    "„Heute“ im Spiel": "“Today” in game",
    "Musik im Spiel": "Music in game",
    "Spotify „Als nächstes“": "Spotify “Up next”",
    "YouTube-Upload": "YouTube upload",
    "{name} eingeschaltet.": "{name} switched on.",
    "{name} ausgeschaltet.": "{name} switched off.",
    "Erkennt die Map beim Match-Start am Banner und blendet die Karte ein. Aus: nur noch von Hand (Scannen, "
    "Map wählen). Dasselbe Häkchen steht unter Einstellungen → Erkennung.":
        "Reads the map from the banner when the match starts and shows the map. Off: by hand only (scan, choose "
        "map). The same box is under Settings → Detection.",
    "OBS nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine "
    "F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.":
        "OBS records every round: start at the map banner, stop at the end of the round. Off: no new recording and "
        "no F8 clips – a running recording ends with the round as usual. Everything else under Settings → "
        "Recordings.",
    "Ton und Hinweisfenster, sobald DBD eine Lobby gefunden hat. Die Erinnerung beim Countdown und „nur wenn DBD "
    "nicht vorne ist“ bleiben unter Einstellungen → Meldungen.":
        "Sound and notification window as soon as DBD has found a lobby. The countdown reminder and “only while "
        "DBD is not in front” stay under Settings → Messages.",
    "Die Karte mit CPU-/GPU-Temperatur, Last und Speicher im schwarzen Balken. Einschalten bringt sie an die "
    "Position, an der sie zuletzt stand; Position und Zeilen unter Overlay → Systemwerte.":
        "The card with CPU/GPU temperature, load and memory in the black bar. Switching it on puts it back where "
        "it last stood; position and rows under Overlay → System values.",
    "Die Karte „Heute“ im Spiel: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit. Position unter Overlay → Heute.":
        "The “Today” card in game: rounds, play time, avg kills/escaped, clock. Position under Overlay → Today.",
    "Die Musikkarte „Läuft gerade“ im Spiel (Titel, Interpret, Cover aus der Windows-Mediensteuerung). Position "
    "und Aussehen unter Overlay → Musik.":
        "The “Now playing” music card in game (title, artist, cover from the Windows media controls). Position "
        "and look under Overlay → Music.",
    "Die Liste „Als nächstes“ aus Spotify in der Musikkarte. Client-ID und Anmeldung unter Einstellungen → "
    "Verbindungen → Spotify.":
        "The “Up next” list from Spotify on the music card. Client ID and login under Settings → Connections → "
        "Spotify.",
    "Neue Clips (F8, Editor) gehen von selbst auf YouTube. Aus: nichts Neues wird eingereiht – was schon in der "
    "Warteschlange steht, lädt fertig; Runden lädst du weiter per Rechtsklick hoch. Einstellungen → "
    "Verbindungen → YouTube.":
        "New clips (F8, editor) go to YouTube by themselves. Off: nothing new is queued – what is already in the "
        "queue finishes; rounds are still uploaded by right-click. Settings → Connections → YouTube.",

    # ------------------------------------------------------------------ tooltips
    "Werkzeuge für die Fehlersuche ein- oder ausklappen: Live-Zustand der Rundenende-Erkennung, Debug-Bilder, Bildschirm scannen.": "Show or hide the troubleshooting tools: live state of the end-of-round detection, debug pictures, scan the screen.",
    "Klicken und die neue Tastenkombination drücken: Strg/Alt + Taste, oder eine Taste allein (F1–F12, Numpad, "
    "Pause, Rollen, Einfg, Pos1, Ende, Bild↑/↓ – die gilt nur, solange DBD vorne ist). Esc bricht ab, Entf schaltet "
    "den Hotkey aus.":
        "Click and press the new key combination: Ctrl/Alt + key, or a single key (F1–F12, numpad, Pause, Scroll "
        "Lock, Insert, Home, End, Page Up/Down – it only works while DBD is in front). Esc cancels, Delete "
        "switches the hotkey off.",
    "Bild↑": "PgUp",
    "Bild↓": "PgDn",
    "Einfg": "Insert",
    "Pos1": "Home",
    "Ende": "End",
    "Rollen": "Scroll Lock",
    "Gilt nur, solange DBD im Vordergrund ist – DBD selbst bekommt {keys} dann nicht mehr (in DBD nicht belegt?).":
        "Only works while DBD is in front – DBD itself no longer gets {keys} (not bound in DBD?).",
    "Map-Namen in dieser Spielsprache erkennen. Nur die Sprachen anhaken, in denen du spielst – weniger "
    "Sprachen, weniger Verwechslungen.":
        "Recognise map names in this game language. Only tick the languages you play in – fewer languages, fewer "
        "mix-ups.",
    "Meldungen der Art „{category}“ im Log anzeigen.": "Show “{category}” messages in the log.",
    "Karte ausblenden (die automatische Erkennung läuft weiter).": "Hide the map (automatic detection keeps running).",
    "Karte wieder einblenden.": "Show the map again.",
    "Die Erkennung war beim Layout nicht sicher – stimmt es nicht, hier weiterschalten.":
        "The detection was not sure about the layout – if it is wrong, switch here.",
    "Wechselt zum nächsten Layout dieser Map (z. B. Coal Tower ↔ Coal Tower II). Die Layouts ab II gibt es seit "
    "Patch 8.6.0 nur noch in Custom Games.":
        "Switches to the next layout of this map (e.g. Coal Tower ↔ Coal Tower II). Since patch 8.6.0 the layouts "
        "from II on only exist in custom games.",
    "Test sofort beenden.": "End the test now.",
    "Zeigt 10 s lang alles, was das Overlay im Match zeigt – Karte, Systemwerte, „Heute“ und Musik (Beispielwerte, "
    "wenn nichts anliegt) – an den eingestellten Stellen, auch ohne DBD. Nochmal drücken beendet den Test.":
        "Shows for 10 s everything the overlay shows in a match – map, system values, \"Today\" and music (sample "
        "values when nothing is there) – at their places, also without DBD. Press again to end the test.",
    "Verschieben beenden.": "Stop moving.",
    "Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen – falls die automatische Erkennung "
    "das Banner verpasst hat.":
        "Searches the whole screen for a map or realm name right away – in case automatic detection missed the "
        "banner.",
    "Eigenes Kartenbild für diese unbekannte Map anlegen – Name und Realm sind schon eingetragen, der "
    "Hintergrund wird automatisch entfernt.":
        "Create your own map picture for this unknown map – name and realm are filled in already, the background "
        "is removed automatically.",
    "Der gelesene Name gehört zu einer vorhandenen Map (z. B. anders geschrieben)? Einmal zuordnen – danach wird "
    "er automatisch erkannt.":
        "The name read belongs to an existing map (e.g. spelled differently)? Assign it once – after that it is "
        "recognised automatically.",
    "Hinweis ausblenden.": "Hide this notice.",
    "Eigenes Bild für eine Map wählen: vorhandenes Bild ersetzen oder neue Map anlegen. Rand und Hintergrund "
    "werden automatisch entfernt.":
        "Choose your own picture for a map: replace an existing picture or create a new map. Border and "
        "background are removed automatically.",
    "Position wieder auf „automatisch“ stellen (auf Ultrawide im linken schwarzen Rand).":
        "Set the position back to “automatic” (on ultrawide in the left black bar).",
    "Auf breiten Monitoren bleibt die Karte im schwarzen Balken, in dem sie liegt, und wird bei Bedarf "
    "verkleinert. Mitten über dem Spiel platziert gilt keine Begrenzung. Ohne schwarze Balken neben dem "
    "Spielbild (16:9, z. B. 1920×1080) sind die Balken-Optionen ausgegraut.":
        "On wide monitors the map stays inside the black bar it is in and is made smaller if needed. Placed over "
        "the middle of the game there is no limit. Without black bars beside the game picture (16:9, e.g. "
        "1920×1080) the bar options are greyed out.",
    "Karte ausblenden, solange ein anderes Fenster (Browser, Discord …) im Vordergrund ist.":
        "Hide the map while another window (browser, Discord …) is in the foreground.",
    "Zusätzliche Namenszeile über der Karte – die meisten Kartenbilder tragen den Namen schon selbst.":
        "Extra name line above the map – most map pictures already show the name themselves.",
    "Zeit seit dem Einblenden der Karte, gross unter der Karte.": "Time since the map appeared, large below the map.",
    "Aus: Karte liegt auf einem dunklen Rechteck – besser lesbar über hellen Spielszenen.":
        "Off: the map sits on a dark rectangle – easier to read over bright game scenes.",
    "Liest das Map-Banner am Match-Anfang und blendet die passende Karte ein. Aus: Map nur von Hand wählen.":
        "Reads the map banner at the start of a match and shows the matching map. Off: choose the map by hand only.",
    "Blendet die Karte nach der Runde aus (Ergebnisbildschirm, Lobby, Ladebildschirm, DBD beendet).":
        "Hides the map after the round (results screen, lobby, loading screen, DBD closed).",
    "Karte verschwindet, solange der Mauszeiger im Spiel sichtbar ist (ESC-Menü), und kommt danach wieder.":
        "The map disappears while the mouse pointer is visible in the game (ESC menu) and comes back afterwards.",
    "Fensteraufnahme wie bei OBS: erkennt das Banner auch, wenn DBD verdeckt ist. Nur solange DBD im Hintergrund "
    "ist.":
        "Window capture like OBS: detects the banner even when DBD is covered. Only while DBD is in the background.",
    "Speichert gelesene Banner und verkleinerte Bilder der Runde im Ordner debug/ – nur zur Fehlersuche, kostet Speicherplatz.": "Saves the banners read and small pictures of the round in the folder debug/ – only for troubleshooting, takes disk space.",
    "Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen.":
        "Searches the whole screen for a map or realm name right away.",
    "Kopiert technische Infos (Fenster, Overlay, letzte Rundenende-Prüfungen) in die Zwischenablage – zum "
    "Weitergeben bei Problemen.":
        "Copies technical info (window, overlay, last end-of-round checks) to the clipboard – to pass on when "
        "something goes wrong.",
    "Misst den Ping zu allen AWS-Regionen (UDP-Beacon von Amazon GameLift).":
        "Measures the ping to all AWS regions (UDP beacon of Amazon GameLift).",
    "Nur die ausgewählten Regionen erlauben – trägt die übrigen in die Windows-hosts-Datei ein (fragt nach "
    "Administratorrechten).":
        "Allow only the selected regions – adds the others to the Windows hosts file (asks for administrator "
        "rights).",
    "Entfernt die Einträge des Programms aus der hosts-Datei – alle Regionen wieder erlaubt.":
        "Removes the program's entries from the hosts file – all regions allowed again.",
    "Log-Anzeige leeren (die Log-Datei bleibt).": "Clear the log view (the log file stays).",
    "Öffnet fogscout.log mit allen Details.": "Opens fogscout.log with all details.",
    "Dunkle oder helle Darstellung des Steuerfensters.": "Dark or light look of the control window.",
    "Alle Hotkeys auf die Voreinstellung zurücksetzen.": "Reset all hotkeys to the defaults.",
    "Minimieren versteckt das Fenster im Infobereich; Doppelklick auf das Symbol holt es zurück.":
        "Minimising hides the window in the notification area; double-click the icon to bring it back.",
    "Holt beim Start über die Verknüpfung den neuen Stand von GitHub. Eigene Änderungen werden nie überschrieben.":
        "Fetches the newest version from GitHub when started through the shortcut. Your own changes are never "
        "overwritten.",
    "Alle eigenen Map-Zuordnungen löschen (die Namen werden dann wieder als unbekannt gemeldet).":
        "Delete all own map assignments (the names are reported as unknown again).",
    "Öffnet den Ordner mit den mitgelieferten Kartenbildern.": "Opens the folder with the supplied map pictures.",
    "PNG, JPG, WebP oder GIF auswählen – zum Beispiel ein Original mit Hintergrund.":
        "Choose a PNG, JPG, WebP or GIF – for example an original with background.",
    "Dein Bild ersetzt das mitgelieferte Bild dieser Map (bzw. dieses Layouts). Löschen stellt das Original "
    "wieder her.":
        "Your picture replaces the supplied picture of this map (or this layout). Deleting restores the original.",
    "Legt eine neue Map an. Sie wird erkannt, wenn der Name so geschrieben ist wie im Map-Banner.":
        "Creates a new map. It is detected if the name is written as in the map banner.",
    "Öffnet den Ordner user_maps mit deinen eigenen Kartenbildern.": "Opens the user_maps folder with your own map pictures.",
    "Löscht dein Bild für die gewählte Map – danach gilt wieder das mitgelieferte.":
        "Deletes your picture for the chosen map – the supplied one is used again.",
    "Bild umwandeln und speichern; die Karte wird sofort angezeigt.": "Convert and save the picture; the map is shown right away.",
    "Schliessen, ohne etwas zu ändern.": "Close without changing anything.",
    "Macht Dunkelblau (#282a42) und Graulila (#535781) der Community-Karten transparent, schneidet den "
    "gleichfarbigen Rand ab und bringt das Bild auf 1280 px Höhe.":
        "Makes the dark blue (#282a42) and grey violet (#535781) of the community maps transparent, cuts off the "
        "border of the same colour and scales the picture to 1280 px height.",
    # doubtful detection, today line (1.33)
    "? unsicher – {keys} = falsch": "? unsure – {keys} = wrong",
    "Falsch erkannt": "Wrong map",
    "Stimmt": "Correct",
    "Unsicher erkannt: {map} (gelesen „{name}“)": "Unsure detection: {map} (read “{name}”)",
    "Unsicher erkannt: {map} – gelesen „{name}“, Passung {fit}. Falls falsch: {keys} oder „Falsch erkannt“.":
        "Unsure detection: {map} – read “{name}”, fit {fit}. If wrong: {keys} or “Wrong map”.",
    "{map} bestätigt.": "{map} confirmed.",
    "Nichts zu verwerfen: keine automatisch erkannte Map eingeblendet.":
        "Nothing to throw away: no automatically detected map on display.",
    "Verworfen: {map} – die Runde wird nicht gezählt.": "Thrown away: {map} – the round is not counted.",
    "Die erkannte Map stimmt nicht: Karte ausblenden, Timer zurücksetzen, die Runde wird nicht "
    "gezählt. Geht auch im Spiel mit dem Hotkey (Standard Strg+Alt+X).":
        "The detected map is wrong: hide the map, reset the timer, the round is not counted. Also works in "
        "game with the hotkey (default Ctrl+Alt+X).",
    "Die Map stimmt – Hinweis „unsicher“ ausblenden.": "The map is right – hide the “unsure” note.",
    "als falsch verworfen": "thrown away as wrong",
    "Ping {ms} ms": "ping {ms} ms",
    # official match data (stats.deadbydaylight.com)
    "Ø Kills": "Avg. kills",
    "4K": "4K",
    "Entkommen": "Escaped",
    "entkommen": "escaped",
    "tot": "died",
    "aufgegeben": "abandoned",
    "verlassen": "left",
    "Stats-Seite öffnen, wenn DBD beendet wird": "Open the stats page when DBD is closed",
    "Stats-Seite öffnen": "Open stats page",
    "⚠ Unbekannter Status auf der Stats-Seite: {list} – zählt nicht. Bitte melden („Diagnose kopieren“).":
        "⚠ Unknown status on the stats page: {list} – not counted. Please report (\"Copy diagnostics\").",
    "⚠ Lücke: zwischen {start} und {end} fehlen vielleicht Matches – die Seite zeigt nur die letzten 30. Seite öfter "
    "öffnen.":
        "⚠ Gap: matches between {start} and {end} may be missing – the page shows only the last 30. Open the page "
        "more often.",
    "⚠ {n}× andere Map als erkannt, zuletzt {when}: erkannt {ours}, laut Seite {theirs}.":
        "⚠ {n}× a different map than detected, last {when}: detected {ours}, the page says {theirs}.",
    "⚠ Das Userscript ist veraltet (Version {old}, aktuell {new}) – unter „Im Browser einrichten“ auf „Skript installieren“ klicken und in Tampermonkey bestätigen.":
        "⚠ The userscript is outdated (version {old}, current {new}) – under \"Set up in the browser\" click \"Install script\" and confirm it in Tampermonkey.",
    "Stats-Seite konnte nicht geöffnet werden: {error}": "Could not open the stats page: {error}",
    "DBD beendet – Stats-Seite geöffnet; das Userscript speichert die Matches.":
        "DBD closed – stats page opened; the userscript saves the matches.",
    "Userscript nicht gefunden: {error}": "Userscript not found: {error}",
    "Userscript in die Zwischenablage kopiert. In Tampermonkey: „Neues Skript erstellen“ → alles ersetzen (Strg+A, "
    "Strg+V) → Speichern. Danach stats.deadbydaylight.com öffnen und anmelden.":
        "Userscript copied to the clipboard. In Tampermonkey: \"Create a new script\" → replace everything (Ctrl+A, "
        "Ctrl+V) → Save. Then open stats.deadbydaylight.com and sign in.",
    "Offizielle Match-Daten: {n} Matches gelesen, {new} neu – Datei gelöscht.":
        "Official match data: {n} matches read, {new} new – file deleted.",
    "Offizielle Match-Daten: zwischen {start} und {end} fehlen vielleicht Matches (die Seite zeigt nur die letzten 30).":
        "Official match data: matches between {start} and {end} may be missing (the page shows only the last 30).",
    "{name} gelesen, aber nicht gelöscht: {error}": "{name} read, but not deleted: {error}",
    "{name} ist keine Match-Datei von Fog Scout – bleibt liegen.":
        "{name} is not a Fog Scout match file – left alone.",
    "Unbekannter Status auf der Stats-Seite: „{status}“ – zählt nicht für Kills/Escapes. Bitte melden.":
        "Unknown status on the stats page: \"{status}\" – not counted for kills/escapes. Please report.",
    "Schliesst du DBD nach mindestens einer Runde, öffnet das Programm stats.deadbydaylight.com im Browser. Das "
    "Userscript speichert dann die letzten 30 Matches, das Programm liest sie ein und löscht die Datei. Nie während "
    "DBD läuft.":
        "When you close DBD after at least one round, the program opens stats.deadbydaylight.com in the browser. The "
        "userscript then saves the last 30 matches; the program reads them and deletes the file. Never while DBD is "
        "running.",
    "Kopiert das Userscript in die Zwischenablage. In Tampermonkey „Neues Skript erstellen“, alles ersetzen und "
    "speichern. Es liest nur die Match-Liste, die die Seite selbst lädt – keine Konto- oder Login-Daten – und schickt "
    "nichts irgendwohin.":
        "Copies the userscript to the clipboard. In Tampermonkey \"Create a new script\", replace everything and save. "
        "It only reads the match list the page loads itself – no account or login data – and sends nothing anywhere.",
    "Öffnet stats.deadbydaylight.com jetzt. Mit installiertem Userscript kommen die Matches gleich danach an.":
        "Opens stats.deadbydaylight.com now. With the userscript installed, the matches arrive right after.",
    "Vom Programm erkannt: {seen} von {n} ({share})": "Detected by the program: {seen} of {n} ({share})",
    "Nicht erkannt (oder das Programm lief nicht): {list}": "Not detected (or the program was not running): {list}",
    "Rundenende erkannt: Median {off} gegenüber dem Ende laut Seite ({n} Runden; + = später)":
        "End of round detected: median {off} against the end on the page ({n} rounds; + = later)",
    "{n} Mio.": "{n}M",
    "Ø BP": "Avg. BP",
    '{n} × Match überschneidet sich mit einer Runde – nur die Runde zählt.':
        '{n} × a match overlaps a round – only the round counts.',
    "✓ {n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.":
        "✓ {n} × end of round not detected, but counted with the length from the stats page.",
    # statistics: official data in the tables, check in tab Erkennung (1.36)
    "Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert. Kills, Escapes und Bloodpoints laut "
    "stats.deadbydaylight.com, sobald eine Runde dort zugeordnet ist.":
        "Rounds from the map banner to the end of the round (from 1 min), stored only locally. Kills, escapes and "
        "bloodpoints from stats.deadbydaylight.com as soon as a round is tied to a match there.",
    "{n}× Abandon": "{n}× abandon",
    "Ein Skin oder neuer Killer steht unter seinem eigenen Namen? Zeile markieren, Killer wählen, „Zuordnen“ – gilt "
    "auch rückwirkend.":
        "An outfit or new killer shows under its own name? Select the row, pick the killer, \"Assign\" – also applies "
        "to past rounds.",
    "Abgleich mit der Stats-Seite": "Check against the stats page",
    "Noch keine offiziellen Daten.": "No official data yet.",
    "sofort": "instant",
    'HWiNFO läuft nicht: CPU-Temperatur, CPU-Leistung und FPS fehlen.':
        'HWiNFO is not running: CPU temperature, CPU power and FPS are missing.',
    'Systemwerte: HWiNFO läuft nicht – CPU-Temperatur, CPU-Leistung und FPS fehlen in dieser Runde.':
        'System values: HWiNFO is not running – CPU temperature, CPU power and FPS are missing in this round.',
    "Vorwoche {value}": "last week {value}",
    "{n} Pkt.": "{n} pts",
    "Montag bis jetzt gegenüber der Vorwoche (Mo–So); Custom und Farming zählen nicht.":
        "Monday until now against the week before (Mon–Sun); custom games and farming do not count.",
    "Sicherung: {files} nach {folder}/ kopiert (die letzten {n} Stände bleiben).":
        "Backup: {files} copied to {folder}/ (the last {n} copies are kept).",
    "{n} Dateien, zuletzt {day}": "{n} files, latest {day}",
    "1 Datei, zuletzt {day}": "1 file, latest {day}",
    "behalten (nie aufgeräumt)": "kept (never cleaned up)",
    "wartet auf den YouTube-Upload": "waiting for the YouTube upload",
    "auf YouTube": "on YouTube",
    "Karte im Spiel": "Map in the game",
    "OBS läuft nicht, oder sein WebSocket-Server ist aus": "OBS is not running, or its WebSocket server is off",
    "OBS antwortet nicht": "OBS does not answer",
    "OBS hat die Verbindung getrennt": "OBS closed the connection",
    "noch keine": "none yet",
    "Tägliche Kopie von rounds.jsonl und official.jsonl nach {folder}/ (nur bei Änderungen, die letzten {n} Stände je Datei; vor „Alle Runden löschen“ eine zusätzliche): {state}":
        "Daily copy of rounds.jsonl and official.jsonl to {folder}/ (only on changes, the last {n} copies per file; one more before \"Delete all rounds\"): {state}",
    "Verstanden": "Got it",
    "Offizielle Match-Daten": "Official match data",
    "1. Tampermonkey im Browser installieren (Chrome/Edge: in den Details der Erweiterung „Allow User Scripts“ einschalten).\n2. „Skript installieren“ klicken und in Tampermonkey bestätigen. Oder „Skript kopieren“ und dort als neues Skript einfügen und speichern.\n3. Auf stats.deadbydaylight.com anmelden.\nBeim Öffnen der Seite kommen neue Matches von selbst dazu (die letzten 30).":
        "1. Install Tampermonkey in the browser (Chrome/Edge: switch on \"Allow User Scripts\" in the extension's details).\n2. Click \"Install script\" and confirm it in Tampermonkey. Or \"Copy script\", paste it there as a new script and save it.\n3. Sign in on stats.deadbydaylight.com.\nWhen the page opens, new matches are added by themselves (the last 30).",
    "Alle Matches neu speichern": "Save all matches again",
    "Öffnet die Stats-Seite so, dass das Userscript ihre letzten 30 Matches noch einmal speichert, auch wenn keines "
    "neu ist – nach einer Neuinstallation oder wenn die Datei verloren ging.":
        "Opens the stats page so that the userscript saves its last 30 matches once more although none is new – "
        "after a new install or when the file got lost.",
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) speichert ihre letzten 30 Matches noch einmal, auch wenn keines neu ist; das Programm übernimmt sie gleich – bekannte zählen nur einmal. Kommt keine Datei: in der Console des Browsers (F12) steht, ob das Skript läuft. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "The stats page opens in the browser. The userscript (version {n} or newer) saves its last 30 matches once more although none is new; the program takes them right away – known ones count once. If no file comes: the browser's console (F12) says whether the script runs. Older userscripts: click \"Install script\" first.",
    # statistics: trend page, today line (1.37)
    "Verlauf": "Trend",
    "Nur Runden, die einem Match auf der Stats-Seite zugeordnet sind. Die Maus über einer Säule zeigt Wert und Anzahl "
    "der Runden.":
        "Only rounds tied to a match on the stats page. Hover over a column for its value and number of rounds.",
    "Killer – Ø Kills {per}": "Killer – avg. kills {per}",
    "Survivor – entkommen {per}": "Survivor – escaped {per}",
    "pro Stunde": "per hour",
    "pro Tag": "per day",
    "pro Woche": "per week",
    "KW {n}": "W{n}",
    "{when}: Ø {kills} Kills · {n} Runden": "{when}: avg. {kills} kills · {n} rounds",
    "{when}: {share} entkommen · {n} Runden": "{when}: {share} escaped · {n} rounds",
    "Keine Killer-Runden mit offiziellen Daten in dieser Auswahl.": "No killer rounds with official data in this selection.",
    "Keine Survivor-Runden mit offiziellen Daten in dieser Auswahl.":
        "No survivor rounds with official data in this selection.",
    "Ø {kills} Kills": "avg. {kills} kills",
    "{share} entkommen": "{share} escaped",
    # notification after an import (1.37.1)
    "Meldung, wenn Match-Daten eingelesen und gelöscht wurden": "Notify when match data was read and deleted",
    "Zeigt unten rechts kurz, wie viele Matches gelesen wurden und dass die Datei gelöscht ist – nicht, solange DBD "
    "im Vordergrund ist. Im Log steht es immer.":
        "Briefly shows bottom right how many matches were read and that the file was deleted – not while DBD is in "
        "front. The log always has it.",
    "{n} Matches gelesen, davon {new} neu. Die Datei wurde gelöscht.":
        "{n} matches read, {new} of them new. The file was deleted.",
    "{name} wurde gelesen, konnte aber nicht gelöscht werden – Details im Log.":
        "{name} was read but could not be deleted – details in the log.",
    # system values (app_sysinfo)
    "Links oben (über der Karte)": "Top left (above the map)",
    "Rechts oben": "Top right",
    "GPU: {name}": "GPU: {name}",
    "GPU: keine NVIDIA-Karte gefunden": "GPU: no NVIDIA card found",
    "CPU-Temperatur: aus HWiNFO": "CPU temperature: from HWiNFO",
    "Systemwerte (CPU/GPU-Temperatur, Auslastung, VRAM, RAM)": "System values (CPU/GPU temperature, load, VRAM, RAM)",
    # statistics: system values (app_stats)
    "nach Map": "by map",
    "nach Killer": "by killer",
    "GPU Ø °C": "GPU avg. °C",
    "GPU max": "GPU max",
    "CPU Ø °C": "CPU avg. °C",
    "CPU max": "CPU max",
    "GPU Ø Last": "GPU avg. load",
    "Ø Watt": "Avg. watts",
    "Noch keine Systemwerte in dieser Auswahl (Tab Overlay → Systemwerte einschalten).":
        "No system values in this selection yet (Overlay tab → switch on system values).",
    # system values: throttling, hot spot, temperature trend
    "GPU DROSSELT (TEMP.)": "GPU THROTTLED (TEMP.)",
    "GPU DROSSELT (HW)": "GPU THROTTLED (HW)",
    "Hotspot max {v} °C": "hot spot max {v} °C",
    "Hotspot max": "Hot spot max",
    "GPU-Temperatur – Ø {per}": "GPU temperature – average {per}",
    "Noch keine GPU-Temperaturen in dieser Auswahl.": "No GPU temperatures in this selection yet.",
    "{when}: Ø {avg} °C · max {max} °C · {n} Runden": "{when}: avg. {avg} °C · max {max} °C · {n} rounds",
    'Nur Runden, in denen die Systemwerte-Anzeige an war. „Gedrosselt“: Sekunden, in denen die GPU wegen Hitze oder Hardware langsamer lief (nur NVIDIA). „–“: nicht erfasst – CPU-Temperatur und FPS brauchen HWiNFO.':
        'Only rounds in which the system values display was on. "Throttled": seconds in which the GPU ran slower because of heat or hardware (NVIDIA only). "–": not recorded – CPU temperature and FPS need HWiNFO.',
    # system values: own position
    "Eigene Position (mit der Maus verschieben)": "Own position (drag with the mouse)",
    "SYSTEMWERTE": "SYSTEM VALUES",
    "Direkt über der Karte (wandert mit)": "Right above the map (moves with it)",
    "Schriftgrösse": "Font size",
    "Übersicht": "Overview",
    "Aktuelle Map": "Current map",
    "Rundenzeit": "Round time",
    "läuft": "running",
    "letzte Runde": "last round",
    "4K: {n} von {total}": "4K: {n} of {total}",
    "{n} Survivor-Runden": "{n} survivor rounds",
    "{n} normal": "{n} normal",
    "{n} Farming-Runden · Ø {bp} BP": "{n} farming rounds · avg. {bp} BP",
    "Spielzeit heute: {time}": "Played today: {time}",
    "Systemwerte sind aus (Tab Overlay → Systemwerte).": "System values are off (Overlay tab → System values).",
    "Systemwerte gibt es nur unter Windows.": "System values are only available on Windows.",
    "Erscheinen, sobald DBD läuft.": "Appear as soon as DBD is running.",
    "OK": "OK",
    '4 Kills · leer = weniger als {n} Runden': '4 kills · empty = fewer than {n} rounds',
    'Killer × Map – Ø Kills laut Stats-Seite': 'Killer × map – avg. kills from the stats page',
    'Maps – am häufigsten gespielt': 'Maps – most played',
    'Median {time}': 'median {time}',
    'Noch keine Killer-Runde mit Ergebnis von der Stats-Seite.': 'No killer round with a result from the stats page yet.',
    '{map} · {killer}: Ø {kills} Kills ({n} Runden)': '{map} · {killer}: avg. {kills} kills ({n} rounds)',
    '{n} Matches': '{n} matches',
    '{time} gespielt': '{time} played',
    'Ø Bloodpoints': 'Avg. bloodpoints',
    'Ø Rundendauer': 'Avg. round length',
    # 1.58.1: maps page with preview
    'Anzeigen': 'Show',
    'Kartenbild nicht lesbar: {error}': 'Map picture not readable: {error}',
    'Keine Map gewählt': 'No map selected',
    'Blendet die gewählte Map jetzt als Overlay ein – die Erkennung übernimmt beim nächsten Match wieder.':
        'Shows the selected map in the overlay now – detection takes over again at the next match.',
    # 1.59: own order of the cards
    'Ziehen, um den Kasten zu verschieben': 'Drag to move this box',
    'Anordnung zurücksetzen': 'Reset arrangement',
    'Die Kästen der Seiten lassen sich am Griff rechts im Titel verschieben.':
        'The boxes of the pages can be moved by the handle at the right of their title.',
    'Stellt die Kästen auf allen Seiten, die Reiter-Reihen (Statistik, Overlay) und die Navigation links wieder in die ursprüngliche Reihenfolge.':
        'Puts the boxes of all pages, the tab rows (Statistics, Overlay) and the navigation on the left back in their original order.',
    # 1.60: setup assistant, search over the settings
    'Das Programm liest beim Match-Start den Map-Namen aus dem Bild. Hake die Sprache an, in der du Dead by Daylight spielst (mehrere gehen).':
        'The program reads the map name from the picture when a match starts. Tick the language you play Dead by Daylight in (several are fine).',
    'Die Karte erscheint beim Match-Start von selbst und verschwindet nach der Runde. „automatisch“ legt sie in den schwarzen Rand neben dem Spielbild (Ultrawide) bzw. neben das DBD-Fenster.':
        'The map appears by itself when a match starts and goes away after the round. "automatic" puts it into the black border next to the game picture (ultrawide) or next to the DBD window.',
    'Die wichtigsten Tasten – zum Ändern draufklicken und die neue Kombination drücken. Alle Tasten findest du später unter Einstellungen.':
        'The most important keys – click one to change it, then press the new combination. All keys are under Settings later.',
    'Einrichtung starten': 'Start setup',
    'Öffnet noch einmal die Einrichtung vom ersten Start: Spielsprache, Overlay-Position und die wichtigsten Tasten.':
        'Opens the setup of the first start again: game language, overlay position and the most important keys.',
    'Suchen (Strg+F)': 'Search (Ctrl+F)',
    'Strg+F': 'Ctrl+F',
    # 1.26: the command palette and the optional question to Claude
    'Suchen: Einstellung, Seite, Map, Aktion, Runde …': 'Search: setting, page, map, action, round …',
    'Pfeiltasten wählen · Enter öffnen · Strg+Enter im Spiel bzw. die Aufnahme · Esc schliesst':
        'Arrow keys choose · Enter opens · Ctrl+Enter in the game or the recording · Esc closes',
    'Aktionen': 'Actions',
    'Seiten': 'Pages',
    'Vorschlag von {ki}': 'Suggested by {ki}',
    'Enter': 'Enter',
    'Strg+Enter': 'Ctrl+Enter',
    '{ki} fragen: „{q}“': 'Ask {ki}: “{q}”',
    'Schickt nur die Frage und die Namen der Einstellungen an {ki}':
        'Sends only the question and the names of the settings to {ki}',
    '{ki} denkt nach …': '{ki} is thinking …',
    '{ki} hat nichts Passendes gefunden.': '{ki} found nothing that fits.',
    '{ki} hat die Frage abgelehnt.': '{ki} declined the question.',
    '{ki}: Die Antwort wurde abgeschnitten – die Frage enger stellen und noch einmal versuchen.':
        '{ki}: The answer was cut off – ask a narrower question and try again.',
    '{ki} ist gerade überlastet – in ein paar Minuten noch einmal versuchen.':
        '{ki} is overloaded right now – try again in a few minutes.',
    '{ki} hat die Anfrage nicht angenommen – zu gross oder vom gewählten Modell nicht unterstützt.':
        '{ki} did not accept the request – too large or not supported by the chosen model.',
    'Annahmen':
        'Assumptions',
    'Anzahl':
        'Count',
    'Anzahl = {what}':
        'Count = {what}',
    'Der Killer nimmt dem Generator {lost} Ladungen (Regressions-Ereignisse: {events}).':
        'The killer takes {lost} charges from the generator (regression events: {events}).',
    'Diminishing Returns anwenden':
        'Apply diminishing returns',
    'Ein Generator, Survivor 1 allein':
        'One generator, survivor 1 alone',
    'Ein Generator, {n} Survivor':
        'One generator, {n} survivors',
    'Fünf Generatoren, alle zusammen':
        'Five generators, everyone together',
    'Fünf Generatoren, jeder allein':
        'Five generators, everyone alone',
    'Killer kommt bei':
        'Killer arrives at',
    'Mit Diminishing Returns: {on} · ohne: {off} (ein Generator, alle, ohne Killer).':
        'With diminishing returns: {on} · without: {off} (one generator, everyone, no killer).',
    'Rechner':
        'Calculator',
    'Situation':
        'Situation',
    'Survivor {n}':
        'Survivor {n}',
    'S{n}: {v} c/s':
        'S{n}: {v} c/s',
    'Ein verfehlter Skill Check kostet (Anteil am Generator): {odds}':
        'A missed skill check costs (share of the generator): {odds}',
    'Ein Great Skill Check bringt (Anteil am Generator, im Mittel): {odds}':
        'A great skill check adds (share of the generator, on average): {odds}',
    'Jeder erfolgreiche Skill Check bringt zusätzlich (Anteil am Generator, im Mittel): {odds}':
        'Every successful skill check adds on top (share of the generator, on average): {odds}',
    'Skill-Check-Chance je Sekunde (mit den gewählten Perks): {odds}':
        'Skill check chance per second (with the chosen perks): {odds}',
    'Tempo am Generator (Ladungen pro Sekunde, Grundwert 1): {speeds}':
        'Speed on the generator (charges per second, base 1): {speeds}',
    'Werte aus dem Dead by Daylight Wiki (deadbydaylight.wiki.gg, Stand {date}), nach jedem Patch zu prüfen. Nicht berechnet: {names}.':
        'Values from the Dead by Daylight Wiki (deadbydaylight.wiki.gg, as of {date}), to be checked after every patch. Not calculated: {names}.',
    'mit Killer':
        'with killer',
    'ohne Killer':
        'without killer',
    'verletzte, sterbende oder aufgehängte Survivor':
        'injured, dying or hooked survivors',
    'Tokens (Haken an anderen als der Obsession)':
        'tokens (hooks of survivors other than the obsession)',
    'neu entzündete Totems':
        'rekindled totems',
    '1 = die Survivor sind im Terrorradius':
        '1 = the survivors are inside the terror radius',
    'Kicks mit aktivem Perk (20 % statt 5 %)':
        'kicks with the perk active (20 % instead of 5 %)',
    'Haken, die diesen Generator treffen':
        'hooks that hit this generator',
    'Downs per Basisangriff in 32 m um diesen Generator':
        'downs with a basic attack within 32 m of this generator',
    'Downs, während dieser Generator markiert ist':
        'downs while this generator is marked',
    'Einsätze auf diesen Generator':
        'uses on this generator',
    'Tokens beim ersten Kick':
        'tokens at the first kick',
    'so oft wird dieser Generator blockiert':
        'how often this generator is blocked',
    'erste Haken (1–3)':
        'first hooks (1–3)',
    '1 = dieser Generator ist am Start blockiert':
        '1 = this generator is blocked at the start',
    'An (wie im Spiel seit Patch 9.6.0): von mehreren Tempo-Boni zählt der grösste voll, der zweite halb, der dritte zu einem Viertel, der vierte zu einem Achtel. Aus: alle Boni zählen voll – zum Vergleich.':
        'On (as in the game since patch 9.6.0): of several speed bonuses the largest counts fully, the second half, the third a quarter, the fourth an eighth. Off: every bonus counts fully – for comparison.',
    'Eingerechnet: {what}.':
        'Included: {what}.',
    'Kicks und die Anzahl je Killer-Perk gelten für jeden Generator einzeln.':
        'Kicks and the count per killer perk apply to each generator separately.',
    '+{p} % Tempo':
        '+{p} % speed',
    '+{p} % Tempo, wenn mindestens ein weiterer Survivor mitrepariert':
        '+{p} % speed while at least one other survivor repairs too',
    '+{p} % Tempo je weiterem Survivor am Generator (höchstens {max} %), für alle dort':
        '+{p} % speed per other survivor on the generator (at most {max} %), for everyone there',
    '+{p} % Tempo für alle am Generator; er regressiert halb so schnell':
        '+{p} % speed for everyone on the generator; it regresses half as fast',
    '+{p} % Tempo für alle, {s} s lang nach einem gemeinsam fertigen Generator':
        '+{p} % speed for everyone for {s} s after a generator finished together',
    'jeder Great Skill Check in Folge bringt {p} % mehr Bonus (bis {n} Tokens)':
        'every great skill check in a row gives {p} % more bonus (up to {n} tokens)',
    'Skill Checks kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        'skill checks come more often: +{p} percentage points of chance per second',
    'Skill Checks kommen für alle am Generator öfter: +{p} Prozentpunkte Chance je Sekunde':
        'skill checks come more often for everyone at the generator: +{p} percentage points of chance per second',
    'Skill Checks der Survivor kommen öfter: +{p} Prozentpunkte Chance je Sekunde':
        "the survivors' skill checks come more often: +{p} percentage points of chance per second",
    'ein verfehlter Skill Check kostet die Survivor {p} % Fortschritt mehr':
        'a missed skill check costs the survivors {p} % more progress',
    'ein verfehlter Skill Check kostet {p} % Fortschritt mehr':
        'a missed skill check costs {p} % more progress',
    'jeder erfolgreiche Skill Check der anderen bringt im Mittel +{p} % Fortschritt (W20)':
        'every successful skill check of the others gives +{p} % progress on average (d20)',
    'ein verfehlter Skill Check kostet {p} % weniger Fortschritt':
        'a missed skill check costs {p} % less progress',
    '+{p} Prozentpunkte Skill-Check-Chance je Token':
        '+{p} percentage points Skill Check chance per token',
    'jeder Generator braucht {v} Ladungen weniger':
        'every generator needs {v} charges less',
    'ein Generator braucht {v} Ladungen weniger':
        'one generator needs {v} charges less',
    '−{p} % Tempo je Anzahl (höchstens {max} %)':
        '−{p} % speed per count (at most {max} %)',
    '−{first} % Tempo beim ersten, −{p} % je weiterem (höchstens {max} %)':
        '−{first} % speed for the first, −{p} % for each further one (at most {max} %)',
    'ein Kick nimmt {total} % statt {base} %':
        'a kick takes {total} % instead of {base} %',
    'ein Kick nimmt {p} % mehr; die Regression steigt in {s} s von {a} % auf {b} %':
        'a kick takes {p} % more; the regression rises from {a} % to {b} % within {s} s',
    'Regression mit {p} % für {s} s nach dem Kick':
        'regression at {p} % for {s} s after the kick',
    'Regression mit {p} %, solange niemand repariert':
        'regression at {p} % while nobody repairs',
    'nimmt dem Generator sofort {p} %':
        'takes {p} % from the generator at once',
    'der erste Kick nimmt {p} % mehr je Token und blockiert {s} s je Token':
        'the first kick takes {p} % more per token and blocks for {s} s per token',
    'blockiert den Generator {s} s':
        'blocks the generator for {s} s',
    '{p} % bei {n}':
        '{p} % at {n}',
    '+{p} % Tempo, bis {n} Ladungen übertragen sind':
        '+{p} % speed until {n} charges are transferred',
    'Noch kein Perk gewählt.':
        'No perk chosen yet.',
    'Was die gewählten Perks tun':
        'What the chosen perks do',
    'Rechner zurücksetzen':
        'Reset calculator',
    'Leert alle Builds und setzt die Annahmen auf die Startwerte.':
        'Clears all builds and sets the assumptions back to their start values.',
    'Runden vom Map-Banner bis zum Rundenende (ab 1 min), nur lokal gespeichert.':
        'Rounds from the map banner to the end of the round (from 1 min), stored only locally.',
    ' für Survivor {n}':
        ' for survivor {n}',
    'Andere heilen':
        'Healing others',
    'Aufheben und Ablegen':
        'Picking up and dropping',
    'Aufhängen':
        'Hooking',
    'Aufschlüsselung':
        'Breakdown',
    'Ausgangstor öffnen':
        'Opening an exit gate',
    'Bedingung':
        'Condition',
    'Befreien':
        'Unhooking',
    'Bester nächster Perk':
        'Best next perk',
    'Bewegung (Haste, Hindered)':
        'Movement (Haste, Hindered)',
    'Build A':
        'Build A',
    'Build A ist gemerkt: die Spalten „Build A“ und „Unterschied“ zeigen ihn neben dem, was jetzt gewählt ist (− = jetzt schneller bzw. kürzer).':
        'Build A is kept: the columns “Build A” and “Difference” show it beside what is chosen now (− = faster or shorter now).',
    'Ducken':
        'Crouching',
    'Ein Generator braucht 90 Ladungen, ein Survivor schafft 1 pro Sekunde; jeder weitere am selben Generator kostet alle 15 % Tempo.':
        'A generator needs 90 charges, a survivor adds 1 per second; every further one on the same generator costs everyone 15 % speed.',
    'Erholen am Boden (bis 95 %)':
        'Recovering on the ground (to 95 %)',
    'Fenster, langsam':
        'Window, slow',
    'Fenster, mittel':
        'Window, medium',
    'Fenster, schnell':
        'Window, fast',
    'Fenster-Vault':
        'Window vault',
    'Gehen':
        'Walking',
    'Generator beschädigen':
        'Damaging a generator',
    'Geschwindigkeit in m/s. Für Haste zusammen mit Hindered nennt das Wiki keine eigene Formel – gerechnet wird wie bei Aktionen (Annahme).':
        'Speed in m/s. For Haste together with Hindered the wiki gives no formula of its own – it is calculated like actions (assumption).',
    'Grundwert':
        'Base value',
    'Haken (Befreien, Sabotieren)':
        'Hooks (unhooking, sabotage)',
    'Haken sabotieren':
        'Sabotaging a hook',
    'Heilen und Erholen':
        'Healing and recovering',
    'Hex-Totem segnen':
        'Blessing a Hex totem',
    'Item':
        'Item',
    'Killer mit 3,85 m/s':
        'Killer at 3.85 m/s',
    'Killer mit 4,4 m/s':
        'Killer at 4.4 m/s',
    'Killer mit 4,6 m/s':
        'Killer at 4.6 m/s',
    'Killer: Aktionen':
        'Killer: actions',
    'Killer: Bewegung':
        'Killer: movement',
    'Killer: Erholung nach Angriffen':
        'Killer: recovery after attacks',
    'Kriechen':
        'Crawling',
    'Tokens des Perks':
        'tokens of the perk',
    'Mit Diminishing Returns: {on} · ohne: {off} ({what}).':
        'With diminishing returns: {on} · without: {off} ({what}).',
    'Nach einem Fehlschlag':
        'After a missed attack',
    'Nach einem Treffer':
        'After a hit',
    'Nennwert':
        'Nominal value',
    'Noch kein Perk gewählt, der in diesem Bereich wirkt.':
        'No perk chosen yet that acts in this area.',
    'Palette oder Wand zerstören':
        'Breaking a pallet or wall',
    'Palette, langsam':
        'Pallet, slow',
    'Palette, schnell':
        'Pallet, fast',
    'Perk-Bilder: eigene Bilder (PNG oder WebP, benannt wie der Perk) im Ordner „{folder}“ des Datenordners erscheinen nach dem nächsten Start in den Auswahllisten.':
        'Perk pictures: your own pictures (PNG or WebP, named like the perk) in the folder “{folder}” of the data folder appear in the choices after the next start.',
    'Perks kombinieren und ausrechnen, was sie nach Diminishing Returns bringen':
        'Combine perks and work out what they give after diminishing returns',
    'Quelle':
        'Source',
    'Rennen':
        'Running',
    'Reparieren (Generatoren)':
        'Repairing (generators)',
    'Sich selbst heilen (Med-Kit)':
        'Healing yourself (med-kit)',
    'Spind durchsuchen':
        'Searching a locker',
    'Sterbende aufheben':
        'Healing a dying survivor',
    'Survivor im Team':
        'Survivors in the team',
    'Tempo {p} %':
        'speed {p} %',
    'Tore mit Strom':
        'gates powered',
    'Totem reinigen':
        'Cleansing a totem',
    'Totem segnen':
        'Blessing a totem',
    'Totems, Truhen, Tore':
        'Totems, chests, gates',
    'Tragen':
        'Carrying',
    'Truhe öffnen':
        'Opening a chest',
    'Unterschied':
        'Difference',
    'Vaults (Fenster, Paletten)':
        'Vaults (windows, pallets)',
    'Vergisst Build A; die Tabelle zeigt wieder nur die jetzige Auswahl.':
        'Forgets build A; the table shows only what is chosen now again.',
    'Vergleich beenden':
        'End comparison',
    'Von mehreren Boni (oder Mali) auf dasselbe zählt der grösste voll, der zweite zur Hälfte, der dritte zu 25 %, der vierte zu 12,5 %, jeder weitere zu 5 % (seit Patch 9.6.0). Boni werden addiert, Mali multipliziert.':
        'Of several bonuses (or penalties) on the same thing the largest counts fully, the second half, the third 25 %, the fourth 12.5 %, every further one 5 % (since patch 9.6.0). Bonuses add up, penalties multiply.',
    'Zeit je Aktion; ohne Grundwert im Wiki steht nur das Tempo da.':
        'Time per action; without a base value in the wiki only the speed is shown.',
    'alle':
        'all',
    'die Hälfte':
        'half',
    'ein Generator, alle zusammen: {a} → {b}':
        'one generator, everyone together: {a} → {b}',
    'eine':
        'one',
    'gesund':
        'healthy',
    'höchstens {p}':
        'at most {p}',
    'im Boon-Bereich':
        'inside the Boon area',
    'im Terrorradius':
        'inside the terror radius',
    'in Reichweite':
        'within range',
    'mit der Obsession':
        'with the Obsession',
    'nach Auslösung':
        'after it triggers',
    'nach einer Befreiung':
        'after an unhook',
    'solange das Hex-Totem steht':
        'while the Hex totem stands',
    'verletzt':
        'injured',
    'wirkt mit':
        'acts with',
    'zu {k}. am Generator: ×{c}':
        '{k} on the generator: ×{c}',
    'zählt zu':
        'counts for',
    '{n} Hakenstufen':
        '{n} hook stages',
    '{n} Survivor am Leben':
        '{n} survivors alive',
    '{n} verletzt, sterbend oder am Haken':
        '{n} injured, dying or hooked',
    '{n} Tokens':
        '{n} tokens',
    '{side}: kein freier Platz im Build.':
        '{side}: no free slot in the build.',
    '{side}: kein weiterer Perk ändert hier etwas.':
        '{side}: no further perk changes anything here.',
    '{s} s lang':
        'for {s} s',
    'Tempo (relativ)':
        'Relative speed',
    '+{n} Ladungen im Werkzeugkasten':
        '+{n} charges in the toolbox',
    '+{p} % Tempo mit dem Werkzeugkasten (Add-on: zählt voll)':
        '+{p} % speed with the toolbox (add-on: counts fully)',
    'Add-on: 100 %':
        'add-on: 100 %',
    'Add-ons':
        'Add-ons',
    'Bedingte Perks zählen als aktiv (z. B. Resilience = verletzt, Hope = Tore mit Strom); die Bedingung steht in der Aufschlüsselung. Ein Werkzeugkasten wirkt beim Reparieren und Sabotieren, ein Med-Kit beim Heilen; Add-ons zählen voll (keine Diminishing Returns).':
        'Conditional perks count as active (e.g. Resilience = injured, Hope = gates powered); the condition is shown in the breakdown. A toolbox acts while repairing and sabotaging, a med-kit while healing; add-ons count fully (no diminishing returns).',
    'Grundgeschwindigkeit':
        'Base speed',
    'keine regulären Skill Checks, solange der Werkzeugkasten läuft':
        'no regular skill checks while the toolbox lasts',
    '+ {n} weitere':
        '+ {n} more',
    'Update gesperrt: OBS nimmt gerade auf – der Neustart würde die Aufnahme beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Update locked: OBS is recording – the restart would end the recording. Stop the recording, then click “Update and restart” again.',
    'Ohne berechenbare Wirkung: {names}.':
        'Without an effect the calculator works out: {names}.',
    '1 = die Survivor leiden nach dem Heilen unter dem Effekt':
        '1 = the survivors suffer from the effect after being healed',
    'nur {name} zählt':
        'only {name} counts',
    'Tokens':
        'Tokens',
    '{ki} hat unverständlich geantwortet.': '{ki} gave an answer that could not be read.',
    '{ki} ist nicht erreichbar – keine Internetverbindung?': '{ki} cannot be reached – no internet connection?',
    '{ki}: Zu viele Anfragen – gleich noch einmal versuchen.': '{ki}: too many requests – try again in a moment.',
    'Kein API-Key – unter Einstellungen → Verbindungen → {ki} eintragen.':
        'No API key – enter one under Settings → Connections → {ki}.',
    # 1.27: Claude in the clip editor
    'Im grossen Clip-Editor unter „Mehr“ › „KI und Vorlagen“: Du schreibst, was mit dem Schnitt passieren soll, {ki} schlägt Schritte vor, du übernimmst oder verwirfst sie. Gesendet werden nur deine Bitte und der Schnitt als Zahlen – kein Bild, kein Dateiname. Braucht einen eigenen API-Key.':
        'In the big clip editor under “More” › “AI and templates”: you write what should happen to the cut, {ki} suggests steps, you apply or discard them. Only your wish and the cut as numbers are sent – no picture, no file name. Needs your own API key.',
    '{ki}':
        '{ki}',
    'Im Clip-Editor {ki} nutzen':
        'Use {ki} in the clip editor',
    'z. B. erste 10 s weg, ab 0:40 doppelt so schnell, als Short':
        'e.g. drop the first 10 s, double speed from 0:40, as a short',
    'Vorschlagen':
        'Suggest',
    'Schickt deine Bitte und den Schnitt als Zahlen (Zeiten, Tempo, Blenden – kein Bild, kein Dateiname) an {ki}; nichts wird geändert, bevor du übernimmst.':
        'Sends your wish and the cut as numbers (times, speed, fades – no picture, no file name) to {ki}; nothing changes until you apply it.',
    'Übernehmen':
        'Apply',
    'Führt die vorgeschlagenen Schritte aus – ein Schritt zum Rückgängigmachen (Strg+Z).':
        'Carries out the suggested steps – one step to undo (Ctrl+Z).',
    'Verwerfen':
        'Discard',
    'Vergisst den Vorschlag; der Schnitt bleibt, wie er ist.':
        'Forgets the suggestion; the cut stays as it is.',
    'Aus – in Einstellungen → Verbindungen → {ki} „Im Clip-Editor {ki} nutzen“ einschalten und einen API-Key eintragen.':
        'Off – switch on “Use {ki} in the clip editor” under Settings → Connections → {ki} and enter an API key.',
    'Der Schnitt hat sich inzwischen geändert – bitte neu vorschlagen.':
        'The cut has changed meanwhile – please suggest again.',
    '{ki} hat keinen passenden Schritt gefunden.':
        '{ki} found no step that fits.',
    'Übernommen – Strg+Z macht es rückgängig.':
        'Applied – Ctrl+Z undoes it.',
    'übersprungen: {why}':
        'skipped: {why}',
    'unbekannte Aktion':
        'unknown action',
    'Zeiten fehlen':
        'times missing',
    'Bereich zu kurz oder ausserhalb':
        'range too short or outside',
    'Tempo nicht erlaubt':
        'speed not offered',
    '{a}–{b} mit Tempo {f}×':
        '{a}–{b} at speed {f}×',
    'würde alles entfernen':
        'would remove everything',
    '{a}–{b} herausgeschnitten':
        '{a}–{b} cut out',
    'nur {a}–{b} behalten':
        'kept only {a}–{b}',
    'Stelle ausserhalb':
        'moment outside',
    'Schnitt bei {a}':
        'split at {a}',
    # 1.28: refused instead of bent
    'keine Änderung':
        'no change',
    'Blende ungültig':
        'fade not offered',
    'Standbild: Dauer ungültig':
        'freeze frame: length not allowed',
    'Untertitel zu kurz':
        'subtitle too short',
    '{n} weitere Schritte nicht ausgeführt (höchstens {max})':
        '{n} more steps not carried out (at most {max})',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden, dann übernehmen.':
        'Not possible right now – finish the current edit first, then apply.',
    'Standbild bei {a} für {s} s':
        'freeze frame at {a} for {s} s',
    'Blende ohne Dauer':
        'fade without length',
    'Blenden: ein {i} s, aus {o} s':
        'fades: in {i} s, out {o} s',
    'Export-Art unbekannt':
        'unknown export type',
    'Export-Art: {m}':
        'export type: {m}',
    'nur bei Export-Art Short':
        'only with export type Short',
    'Text fehlt':
        'text missing',
    'Short-Titel „{t}“':
        'short title “{t}”',
    'Untertitel: Zeiten fehlen':
        'subtitle: times missing',
    'zu viele Untertitel':
        'too many subtitles',
    'Untertitel {a}–{b}: „{t}“':
        'subtitle {a}–{b}: “{t}”',
    '{ki}: Diesem API-Key fehlt das Recht, die Liste der Modelle zu lesen („api.model.read“) – in der {ki_site} erlauben („API-Key holen“ öffnet sie).':
        '{ki}: this API key lacks the right to read the list of models (“api.model.read”) – allow it in the {ki_site} (“Get API key” opens it).',
    '{ki}: Dieser API-Key darf keine Anfragen senden – in der {ki_site} prüfen („API-Key holen“ öffnet sie).':
        '{ki}: this API key may not send requests – check it in the {ki_site} (“Get API key” opens it).',
    '{ki}: Der API-Key wird nicht angenommen – unter Einstellungen → Verbindungen prüfen („API-Key holen“ öffnet die {ki_site}).':
        '{ki}: the API key is not accepted – check it under Settings → Connections (“Get API key” opens the {ki_site}).',
    '{ki}: Kein Guthaben mehr auf dem API-Konto – Einstellungen → Verbindungen → „Guthaben aufladen“.':
        '{ki}: no credit left on the API account – Settings → Connections → “Add credit”.',
    'API-Key holen': 'Get API key',
    'Guthaben aufladen': 'Add credit',
    'Öffnet die Seite „API keys“ der {ki_site} im Browser ({ki_site_host}). Dort einen Key anlegen und hier einfügen.':
        'Opens the page “API keys” of the {ki_site} in the browser ({ki_site_host}). Create a key there and paste it here.',
    'Öffnet die Seite „Billing“ der {ki_site} im Browser. Die API wird getrennt von einem {ki}-Abo im Voraus bezahlt; dort lässt sich auch ein monatliches Ausgabenlimit setzen.':
        'Opens the page “Billing” of the {ki_site} in the browser. The API is paid in advance, separately from a {ki} subscription; a monthly spend limit can be set there too.',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} fragen“. Erst wenn du sie wählst, gehen deine Frage und die Namen der Einstellungen, Seiten und Aktionen an {ki} ({ki_host}) – nie Runden, Maps oder Spieldaten. Braucht einen eigenen API-Key.':
        'Shows the row “Ask {ki}” in the search (Ctrl+F). Only when you pick it are your question and the names of the settings, pages and actions sent to {ki} ({ki_host}) – never rounds, maps or game data. Needs your own API key.',
    'Schickt eine kleine Probefrage an {ki} und sagt, ob der API-Key angenommen wird (kostet einen kleinen Betrag deines API-Guthabens).':
        'Sends a small test question to {ki} and says whether the API key is accepted (costs a small amount of your API credit).',
    'Entfernt den API-Key von diesem PC; die Suche fragt {ki} dann nicht mehr.':
        'Removes the API key from this PC; the search then no longer asks {ki}.',
    'In der Suche {ki} fragen können': 'Let the search ask {ki}',
    'API-Key': 'API key',
    'Key prüfen': 'Check key',
    'Key löschen': 'Delete key',
    '{ki}: Key funktioniert.': '{ki}: the key works.',
    '{ki}: prüfe den Key …': '{ki}: checking the key …',
    '{ki}: kein API-Key eingetragen.': '{ki}: no API key entered.',
    '{ki}: Das sieht nicht wie ein API-Key aus (beginnt mit {ki_prefix}).':
        '{ki}: that does not look like an API key (it starts with {ki_prefix}).',
    '{ki}: Key eingetragen.': '{ki}: key entered.',
    'Einrichtung': 'Setup',
    'Optional': 'Optional',
    '{n} von {total} angesehen': '{n} of {total} seen',
    'Killer – am häufigsten': 'Killers – most frequent',
    'Runden dieser Auswahl': 'Rounds of this selection',
    'Alle Runden der Auswahl': 'All rounds of the selection',
    'Weitere Auswertungen': 'More analyses',
    'Region: {name}': 'Region: {name}',
    'Killer: {name}': 'Killer: {name}',
    'Map: {name}': 'Map: {name}',
    'Modus: {name}': 'Mode: {name}',
    'Ohne Farming': 'Without farming',
    'Diesen Filter entfernen – die Statistik zeigt dann wieder alle.': 'Remove this filter – the statistics then show everything again.',
    'Zurück zur Übersicht der Statistik.': 'Back to the statistics overview.',
    'Öffnet „{name}“ mit allen Zahlen dazu.': 'Opens “{name}” with all its numbers.',
    'Öffnet die ganze Rundenliste dieser Auswahl – dort lassen sich Runden korrigieren, löschen und exportieren.': 'Opens the full list of rounds of this selection – there rounds can be corrected, deleted and exported.',
    'Favoriten': 'Favourites',
    'Favorit': 'Favourite',
    'Favorit an/aus': 'Favourite on/off',
    'Realm …': 'Realm …',
    'Nur die Maps eines Realms zeigen.': 'Show only the maps of one realm.',
    'Merkt die Map als Favorit – „Favoriten“ oben zeigt nur diese.': 'Marks the map as a favourite – “Favourites” at the top shows only these.',
    'Noch keine Favoriten. Eine Map anklicken und rechts „Favorit“ drücken – oder Rechtsklick auf eine Kachel.': 'No favourites yet. Click a map and press “Favourite” on the right – or right-click a tile.',
    'Nur Fehler': 'Errors only',
    'Alle Zeilen zeigen. Die Zahl sagt, wie viele das Log hält.': 'Show all lines. The number says how many the log holds.',
    'Nur diese Art zeigen – noch ein Klick nimmt sie dazu oder weg. Die Zahl sagt, wie viele Zeilen dieser Art das Log hält.': 'Show only this kind – another click adds or removes it. The number says how many lines of this kind the log holds.',
    'Zeigt nur die Fehler – zum schnellen Nachsehen, was schiefging.': 'Shows only the errors – to see quickly what went wrong.',
    'schnellste': 'fastest',
    'Schritt {n} von {total}': 'Step {n} of {total}',
    'Sprache': 'Language',
    'Sprache dieses Programms:': 'Language of this program:',
    'Weiter': 'Next',
    'Zurück': 'Back',
    'Überspringen': 'Skip',
    # 1.60: setup title, System sub-tab
    'Einrichtung: {step}': 'Setup: {step}',
    'Aufgeteilt': 'Broken down',
    'CPU-Temperatur': 'CPU temperature',
    'GPU gedrosselt': 'GPU throttled',
    'GPU-Leistung': 'GPU power',
    'GPU-Speicher': 'GPU memory',
    'GPU-Temperatur': 'GPU temperature',
    'Hotspot': 'Hot spot',
    'Höchstwert': 'Highest',
    'Höchstwerte': 'Highest values',
    'RAM': 'RAM',
    'Runden, zusammen {time}': 'rounds, {time} in all',
    'VRAM': 'VRAM',
    'Wert': 'Value',
    '{n} von {total}': '{n} of {total}',
    'Ø CPU-Temperatur': 'Avg. CPU temperature',
    'Ø GPU-Last': 'Avg. GPU load',
    'Ø GPU-Leistung': 'Avg. GPU power',
    'Ø GPU-Temperatur': 'Avg. GPU temperature',
    'über {n} Runden': 'over {n} rounds',
    # 1.61: overlay preview
    'Bilanz: Ø 2,8 Kills · 12 Runden': 'Record: avg. 2.8 kills · 12 rounds',
    "Infos und Schrift (Name, Timer, Bilanz, Server)": "Info and text (name, timer, record, server)",
    # 1.8.24: the map's lines as an element of their own, the size slider marks where the bar stops it
    "Eigenes Element unter der Karte": "Own element below the map",
    "Eigenes Element über der Karte": "Own element above the map",
    "Eigenes Element, eigene Position": "Own element, own position",
    "Mit der Karte verbunden, unten": "Joined to the map, below",
    "Mit der Karte verbunden, oben": "Joined to the map, on top",
    "Infos": "Info",
    "INFOS": "INFO",
    "In OBS ist der Wiederholungspuffer nicht aktiviert – OBS: Einstellungen → Ausgabe → "
    "Wiederholungspuffer → „Wiederholungspuffer aktivieren“ und übernehmen. Ohne ihn gibt es keine "
    "Sofort-Clips (F8) und keinen Vorlauf.":
        "OBS's replay buffer is not enabled – OBS: Settings → Output → Replay Buffer → \"Enable Replay Buffer\" "
        "and apply. Without it there are no instant clips (F8) and no pre-roll.",
    "Wiederholungspuffer in OBS nicht aktiviert (Einstellungen → Ausgabe → Wiederholungspuffer)":
        "Replay buffer not enabled in OBS (Settings → Output → Replay Buffer)",
    "Karten im selben Balken gleich breit": "Cards in the same bar equally wide",
    "Zu einer Spalte zusammenführen": "Merge into one column",
    "Die Karten, die im selben schwarzen Balken stehen, werden so breit gezeichnet wie die breiteste von ihnen – "
    "untereinander ergeben sie eine Spalte mit bündigen Rändern.":
        "The cards standing in the same black bar are drawn as wide as the widest of them – one below the other "
        "they make a column with flush edges.",
    "Heute unter die Systemwerte, die Musik unter Heute, alle gleich breit – eine Spalte im Balken der "
    "Systemwerte. Rückgängig mit Strg+Z.":
        "Today below the system values, the music below today, all at one width – one column in the bar of the "
        "system values. Undo with Ctrl+Z.",
    "Cover": "Cover",
    "Wie der Stil": "Like the style",
    "Rund": "Round",
    "Eckig": "Square",
    "{what} ist hier schon so gross wie möglich – ab {cap} % ändert der Regler nichts mehr "
    "(der schwarze Balken ist voll).": "{what} is as big as it gets here – from {cap} % on the slider changes nothing "
                                       "(the black bar is full).",
    "Grösser mit „Karte darf grösser als der Balken werden“ (ragt dann ins Spielbild).":
        "Bigger with “The map may grow bigger than the bar” (it then reaches into the game picture).",
    'Spielbild': 'Game picture',
    'Map-Name': 'Map name',
    # 1.62: colour themes
    'Gold (Standard)': 'Gold (default)',
    'Blutrot': 'Blood red',
    'Eisblau': 'Ice blue',
    'Giftgrün': 'Toxic green',
    'Lila': 'Purple',
    # 1.62: block "today" in the black bar; 1.2.6: a card of its own
    '„Heute“: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit': '"Today": rounds, play time, avg. kills/escaped, clock',
    'Eine eigene Karte, solange eine Map im Match zu sehen ist: wie viele Runden du heute gespielt hast, wie '
    'lange, Ø Kills bzw. Entkommen laut Stats-Seite und die Uhrzeit. Position darunter, Grösse über den '
    'Grössenregler („Heute“ wählen).':
        'A card of its own while a map is on screen in a match: how many rounds you played today, for how long, '
        'avg. kills or escaped from the stats page and the time of day. Position below, size through the size '
        'slider (pick "Today").',
    'Dunkle Fläche hinter „Heute“': 'Dark area behind "Today"',
    'Vorlage': 'Preset',
    # 1.57.42: own presets
    'Eigene Vorlagen':
        'Own presets',
    'Eigene: {name}':
        'Own: {name}',
    'Gib zuerst einen Namen für die Vorlage ein.':
        'Enter a name for the preset first.',
    'Speichert Position und Grösse aller Elemente unter diesem Namen – danach oben unter „Vorlage“ wählbar.':
        'Saves the place and size of every element under this name – then it can be picked above under “Preset”.',
    'Wähle oben unter „Vorlage“ eine eigene Vorlage aus.':
        'Pick one of your own presets above under “Preset”.',
    'Löscht die oben unter „Vorlage“ gewählte eigene Vorlage (oder die mit dem eingegebenen Namen).':
        'Deletes the own preset picked above under “Preset” (or the one with the name entered).',
    'Eigene Vorlage löschen':
        'Delete own preset',
    'Vorlage anwenden': 'Apply preset',
    'Alles links': 'Everything left',
    'Alles rechts': 'Everything right',
    'Verteilt: Karte links, Werte rechts': 'Spread: map left, values right',
    'Vorlage „{name}“ angewendet.': 'Preset "{name}" applied.',
    'Setzt Karte, Systemwerte, „Heute“ und Musik auf einmal auf die gewählte Anordnung. „Rückgängig“ holt '
    'die vorherige zurück.':
        'Puts map, system values, "Today" and music into the chosen arrangement at once. "Undo" brings the '
        'previous one back.',
    "Weich ein- und ausblenden": "Fade in and out smoothly",
    "In kleinen DBD-Fenstern ausblenden": "Hide in small DBD windows",
    'Kleines DBD-Fenster ({w}×{h}) – Overlay ausgeblendet, Runden werden weiter gezählt und aufgenommen.': 'Small DBD window ({w}×{h}) – overlay hidden, rounds are still counted and recorded.',
    'Update gesperrt: eine Runde läuft. Nach dem Rundenende noch einmal auf „Aktualisieren und neu starten“ klicken.': 'Update locked: a round is running. Click “Update and restart” again after the round ends.',
    'Alle Farming-Runden der Auswahl, auch mit „Farming ausblenden“. Falsch erkannt? Unter „Letzte Runden“ ändern. Wartezeit „sofort“: Die Lobby war schon voll.': 'All farming rounds of the selection, even with "Hide farming" on. Wrongly detected? Change it under "Last rounds". Wait "instant": the lobby was full already.',
    'Keine Farming-Runden in dieser Auswahl.': 'No farming rounds in this selection.',
    '{n} als Killer · {m} als Survivor': '{n} as killer · {m} as survivor',
    'Spielzeit': 'Play time',
    'vom Map-Banner bis zum Rundenende': 'from the map banner to the end of the round',
    'BP': 'BP',
    '{n} gespeicherte Matches haben ein Loadout, aber keines davon ist in dieser Auswahl. Custom Games zählen nur mit dem Rollen-Filter „Custom Games“, Farming-Runden nicht mit „Farming ausblenden“, Matches unter einer Minute, vor der ersten Fog-Scout-Runde oder gelöschte gar nicht.': '{n} saved matches have a loadout, but none of them is in this selection. Custom games only count with the role filter “Custom games”, farming rounds not with “Hide farming”, matches shorter than a minute, from before the first Fog Scout round or deleted ones not at all.',
    'DBD-Fenster wieder gross genug – Overlay wieder an.': 'DBD window big enough again – overlay back on.',
    "Overlay anzeigen": "Show the overlay",
    'Hauptschalter: aus = das Programm zeigt im Spiel nichts (Karte, Systemwerte, Heute, Musik). Erkennung, '
    'Statistik und Aufnahmen laufen weiter. Auch als Knopf in der Übersicht.':
        'Master switch: off = the program shows nothing in the game (map, system values, Today, music). Detection, '
        'statistics and recordings go on. Also a button on the overview.',
    'Overlay eingeschaltet.': 'Overlay switched on.',
    'Overlay ausgeschaltet – die Erkennung läuft weiter.': 'Overlay switched off – detection goes on.',
    'Overlay ausschalten': 'Switch overlay off',
    'Overlay einschalten': 'Switch overlay on',
    'Blendet alles aus, was das Programm im Spiel zeigt – Karte, Systemwerte, Heute, Musik. Die '
    'Erkennung, Statistik und Aufnahmen laufen weiter.':
        'Hides everything the program shows in the game – map, system values, Today, music. Detection, '
        'statistics and recordings go on.',
    'Zeigt das Overlay im Spiel wieder an.': 'Shows the overlay in the game again.',
    'Karte, Systemwerte und „Heute“ blenden in einer Drittelsekunde ein und aus, statt hart zu erscheinen. '
    'Die Musik hat ihr eigenes Häkchen.':
        'Map, system values and "Today" fade in and out within a third of a second instead of popping up. '
        'The music has a tick box of its own.',
    'Unter „Heute“': 'Below "Today"',
    'Unter der Musik': 'Below the music',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter „Heute“.':
        'A half-transparent dark area with rounded corners behind "Today".',
    'HEUTE': 'TODAY',
    'ENTKOMMEN ': 'ESCAPED ',
    'HEUTE ': 'TODAY ',
    'UHR ': 'TIME ',
    '{n} RUNDEN · {time}': '{n} ROUNDS · {time}',
    'Ø KILLS ': 'AVG. KILLS ',
    'NORMAL ': 'NORMAL ',
    'FARMING ': 'FARMING ',
    'BP/H ': 'BP/H ',
    # 1.62.1: OLED black with every accent
    "OLED-Schwarz": "OLED black",
    'Hintergründe fast schwarz statt dunkelgrau – passt zu OLED-Bildschirmen und geht mit jeder Akzentfarbe. Im hellen Modus ohne Wirkung.':
        'Backgrounds almost black instead of dark grey – suits OLED screens and goes with every accent colour. No effect in light mode.',
    # 1.63: colour palette + own colour
    'Eigene Farbe': 'Own colour',
    'Eigene Farbe …': 'Own colour …',
    'Beliebige Farbe wählen – das Programm passt die Helligkeit an, bis alles lesbar ist.':
        'Pick any colour – the program adjusts its brightness until everything is readable.',
    # 1.64: music in the black bar
    "„Läuft gerade“: Titel, Interpret und Cover": '"Now playing": title, artist and cover',
    'Liest Titel und Interpret aus der Windows-Mediensteuerung (dieselbe Liste wie beim Lautstärkeregler von Windows) – nur Anzeige, das Programm steuert nichts und speichert nichts.':
        'Reads title and artist from the Windows media controls (the same list as the Windows volume flyout) – display only, the program controls nothing and stores nothing.',
    # 1.64: music card of its own
    'Unter den Systemwerten': 'Below the system values',
    'Rechts unten im Balken': 'Bottom right in the bar',
    'Links unten im Balken': 'Bottom left in the bar',
    'MUSIK': 'MUSIC',
    'läuft gerade': 'now playing',
    'Albumcover zeigen': 'Show the album cover',
    "Auch Videos zeigen (YouTube, Twitch …) – aus: nur Musik": "Show videos too (YouTube, Twitch …) – off: music only",
    "Die Mediensteuerung meldet auch Videos aus dem Browser. An: ein Video erscheint als „▶ Titel“ mit dem Kanal darunter. Aus: die Karte zeigt nur Musik. Unterschieden wird am Album: Musikdienste melden eins, ein Video nicht.":
        "The media controls report browser videos too. On: a video appears as \"▶ Title\" with the channel below. Off: the card shows music only. Told apart by the album: music services report one, a video does not.",
    'Balken in der Farbe des Covers': "Bar in the cover's colour",
    'Dunkle Fläche hinter Karte und Infos': 'Dark area behind the map and its lines',
    'Dunkle Fläche hinter den Systemwerten': 'Dark area behind the system values',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Karte, Timer und Infozeilen (auch hinter '
    '„Warte auf Map“) – gut lesbar über hellen Stellen im Spiel.':
        'A half-transparent dark area with rounded corners behind map, timer and info lines (also behind '
        '"Waiting for map") – easy to read over bright parts of the game.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Systemwerten und „Heute“.':
        'A half-transparent dark area with rounded corners behind the system values and "Today".',
    'Restzeit statt Länge (−1:46)': 'Time left instead of length (−1:46)',
    'Dunkle Fläche hinter der Musikkarte': 'Dark area behind the music card',
    'Weich ein- und ausblenden (auch beim nächsten Lied)': 'Fade in and out smoothly (also on the next song)',
    'Der Fortschrittsbalken nimmt die Hauptfarbe des Albumcovers an, wie bei Spotify. Graue Cover: weiss.':
        "The progress bar takes the album cover's main colour, like in Spotify. Grey covers: white.",
    'Rechts neben dem Balken steht, wie lange das Lied noch läuft, statt seiner Gesamtlänge.':
        'Right of the bar: how long the song still runs instead of its total length.',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Cover und Text – gut lesbar, wenn die '
    'Karte über hellen Stellen im Spiel liegt.':
        'A half-transparent dark area with rounded corners behind cover and text – easy to read when the card '
        'lies over bright parts of the game.',
    'Die Musikkarte blendet in einer Drittelsekunde ein und aus, statt hart zu erscheinen – auch wenn ein '
    'neues Lied beginnt.':
        'The music card fades in and out within a third of a second instead of popping up – also when a new '
        'song starts.',
    'Das Bild zum Lied links neben Titel und Interpret – Windows liefert es mit; es bleibt nur im Speicher.':
        'The picture of the song left of title and artist – Windows supplies it; it stays in memory only.',
    # 1.64.7: music card styles
    'Gross – Cover oben, Titel darunter': 'Large – cover on top, title below',
    'Kompakt – Cover links': 'Compact – cover left',
    "Fortschritt des Lieds zeigen": "Show the song's progress",
    'Unter Titel und Künstler: wie weit das Lied ist, mit Balken und Länge – wie in Spotify.':
        'Below title and artist: how far the song is, with a bar and its length – like in Spotify.',
    # 1.64.7: names while moving
    'KARTE · Strg+Mausrad = Grösse': 'MAP · Ctrl+wheel = size',
    'Ziehst: {name}': 'Dragging: {name}',
    'Unter der Maus: {name}': 'Under the mouse: {name}',
    'Kartenstil': 'Map style',
    'Kartenstil: {style}.': 'Map style: {style}.',
    'Map wählen …': 'Choose map …',
    "Zur Seite Maps: eine Map von Hand anzeigen (Doppelklick oder „Anzeigen“). Beim nächsten Match übernimmt die automatische Erkennung wieder.":
        'To the Maps page: show a map by hand (double-click or "Show"). At the next match the automatic detection takes over again.',
    "Erscheint automatisch, sobald im Match das Map-Banner kommt – oder von Hand über „Map wählen“.":
        'Appears by itself as soon as the map banner comes in the match – or by hand with "Choose map".',
    'Wann zeigen': 'When to show',
    'Alle Maps': 'All maps',
    'Zuletzt gespielt': 'Played last',
    'Suchen: Name, Realm, Abkürzung …': 'Search: name, realm, abbreviation …',
    'Klick oder Enter = gross ansehen · Doppelklick oder Strg+Enter = jetzt anzeigen. Die Erkennung übernimmt beim '
    'nächsten Match wieder.':
        'Click or Enter = view big · double click or Ctrl+Enter = show now. Detection takes over again at the next '
        'match.',
    'Zurück zu den Karten des Realms (Esc).': "Back to the realm's maps (Esc).",
    'Allgemein': 'General',
    'Alle Einstellungen zurücksetzen': 'Reset all settings',
    'Alle Einstellungen zurückgesetzt.': 'All settings reset.',
    'Standard wiederherstellen': 'Restore default',
    'Ausschalten': 'Switch off',
    '{free} von {total} Regionen freigegeben': '{free} of {total} regions allowed',
    'DBD läuft gerade – die Änderung gilt erst nach einem Neustart von DBD.':
        'DBD is running – the change takes effect only after DBD restarts.',
    'Suchen …': 'Search …',
    'Setzt jede Einstellung auf die Auslieferung zurück (Overlay, Hotkeys, Erkennung, Server-Auswahl im Programm …). '
    'Runden, Match-Daten und eigene Bilder bleiben; das Programm startet danach neu. Vorher sichern: „Einstellungen '
    'exportieren“.': 'Resets every setting to the delivered state (overlay, hotkeys, detection, the region choice in '
                     'the program …). Rounds, match data and own pictures stay; the program restarts afterwards. '
                     'Back up first: "Export settings".',
    'Grösse {pct} %': 'size {pct} %',
    'Eigene Einstellungen dieser Map: {what}': 'Own settings of this map: {what}',
    'Eigene Grösse und Drehung zurücksetzen': 'Reset own size and rotation',
    'Kartenbild ersetzen …': 'Replace map picture …',
    'Im schwarzen Rand, solange die Karte im Match zu sehen ist. Das meiste kommt von Windows und vom NVIDIA-Treiber. CPU-Temperatur, CPU-Leistung, Hotspot und FPS misst nur HWiNFO („Shared Memory Support“ an). Fehlt ein Wert, fehlt auch sein Feld. FPS zeigen auch Steam und die Xbox Game Bar, ohne HWiNFO.':
        'In the black bar while the map is on screen in the match. Most of it comes from Windows and the NVIDIA driver. CPU temperature, CPU power, hot spot and FPS are measured by HWiNFO only ("Shared Memory Support" on). A value that is missing has no field. Steam and the Xbox Game Bar show FPS too, without HWiNFO.',
    'Stärkster CPU-Kern (Last)':
        'Busiest CPU core (load)',
    'CPU-Leistung in Watt (HWiNFO)':
        'CPU power in watts (HWiNFO)',
    'In jeder Darstellung':
        'In every look',
    'KERN MAX':
        'CORE MAX',
    '{n} % Leistung':
        '{n} % power',
    'Der Prozessorkern mit der meisten Last. DBD nutzt nur wenige Kerne – einer kann voll sein, während die CPU-Last niedrig aussieht. Von HWiNFO, sonst von Windows. Gilt für jede Darstellung. Standard aus.':
        'The processor core with the most load. DBD uses only a few cores – one can be full while the CPU load looks low. From HWiNFO, else from Windows. Counts for every look. Off by default.',
    'Was der Prozessor gerade verbraucht, nur mit HWiNFO. Gilt für jede Darstellung. Standard aus.':
        'What the processor draws right now, only with HWiNFO. Counts for every look. Off by default.',
    'Standard (wie ausgeliefert)': 'Standard (as delivered)',
    'Fenster {size}': 'window {size}',
    'alle Fenstergrössen': 'all window sizes',
    'Gilt für: {window}': 'Applies to: {window}',
    'Gilt für: {maps} · {window}': 'Applies to: {maps} · {window}',
    'nur {map}': 'only {map}',
    'alle Maps (keine Map eingeblendet)': 'all maps (no map on screen)',
    'Letzte 7 Tage': 'Last 7 days',
    'Letzte 30 Tage': 'Last 30 days',
    'Rolle/Killer': 'Role/killer',
    'Weitere 100 Runden anzeigen': 'Show 100 more rounds',
    'Runden exportieren': 'Export rounds',
    '{n} Runden exportiert: {path}': '{n} rounds exported: {path}',
    'Median': 'Median',
    '{n} Runden': '{n} rounds',
    'Längste': 'Longest',
    'Die Liste zeigt die neuesten 100 Runden der Auswahl; jeder Klick hängt 100 ältere an.':
        'The list shows the newest 100 rounds of the selection; every click appends 100 older ones.',
    'Server-Tab öffnen': 'Open the server tab',
    'Match-Daten einrichten …': 'Set up match data …',
    'Einrichten …': 'Set up …',
    'Noch keine Runden heute': 'No rounds yet today',
    'Stats-Seite': 'Stats page',
    'nicht eingerichtet': 'not set up',
    'Match-Daten': 'Match data',
    'Zu Einstellungen → Match-Daten → Offizielle Match-Daten: einmal das Userscript in den Browser, danach zählen Kills, '
    'Entkommen und Bloodpoints in der Statistik.': 'To Settings → Match data → Official match data: the userscript into '
                                                   'the browser once, then kills, escapes and bloodpoints count in '
                                                   'the statistics.',
    'CPU DROSSELT (TEMP.)': 'CPU THROTTLED (TEMP.)',
    'CPU gedr.': 'CPU thr.',
    'GPU gedr.': 'GPU thr.',
    'CPU gedrosselt': 'CPU throttled',
    'CPU Ø W': 'CPU avg W',
    'CPU-Leistung': 'CPU power',
    'Kern Ø %': 'Core avg %',
    'Ø CPU-Leistung': 'Avg. CPU power',
    'Ø stärkster CPU-Kern': 'Avg. busiest CPU core',
    'Niedrigstes FPS-Tief': 'Lowest FPS low',
    'Ø FPS': 'Avg. FPS',
    'Ø FPS-Tief': 'Avg. FPS low',
    'FPS Ø': 'FPS avg',
    'FPS Tief': 'FPS low',
    'Klick: sortieren · Rechtsklick: Spalten ein-/ausblenden': 'Click: sort · right-click: show/hide columns',
    'Alle Spalten zeigen': 'Show all columns',
    # 1.4: recordings with OBS
    # 1.8.91: the export dialog
    "Exportieren …": "Export …",
    "Zeitraum": "Time range",
    "Von": "From",
    "Bis": "To",
    "TT.MM.JJJJ HH:MM – auch nur ein Datum (ganzer Tag) oder nur eine Uhrzeit (heute); leer = offen.":
        "DD.MM.YYYY HH:MM – a date alone (the whole day) or a time alone (today) works too; empty = open.",
    "Gestern": "Yesterday",
    "Alles": "Everything",
    "Eigener Zeitraum": "Custom range",
    "Filter": "Filters",
    "Custom Games einschliessen": "Include custom games",
    "Farming-Runden einschliessen": "Include farming rounds",
    "Spalten": "Columns",
    "Start": "Start",
    "Realm": "Realm",
    "Ping (ms)": "Ping (ms)",
    "Kills": "Kills",
    "Normal": "Normal",
    "ja": "yes",
    "nein": "no",
    "CSV-Datei (Excel)": "CSV file (Excel)",
    "Textliste (eine Zeile je Runde)": "Text list (one line per round)",
    "{n} Runden, {m} Spalten": "{n} rounds, {m} columns",
    "Zeitangabe nicht lesbar: „{text}“ – Format TT.MM.JJJJ HH:MM.": "Cannot read the time \"{text}\" – format DD.MM.YYYY HH:MM.",
    "Nichts zu kopieren – keine Runde passt, oder keine Spalte gewählt.": "Nothing to copy – no round matches, or no column chosen.",
    "Nichts zu speichern – keine Runde passt, oder keine Spalte gewählt.": "Nothing to save – no round matches, or no column chosen.",
    "In Zwischenablage kopieren": "Copy to clipboard",
    "Als Datei speichern …": "Save as file …",
    "Schliessen": "Close",
    "{n} Runden in die Zwischenablage kopiert.": "{n} rounds copied to the clipboard.",
    "Spalte „{name}“ mit ausgeben.": "Include the column \"{name}\".",
    "Öffnet das Export-Fenster: Zeitraum (auch von–bis), Rolle, Killer, Map, Region, Spalten nach Wahl – als CSV für Excel oder als Textliste in die Zwischenablage. Die Filter der Statistik sind vorbelegt.":
        "Opens the export window: time range (from–to as well), role, killer, map, region, columns of your choice – as CSV for Excel or as a text list to the clipboard. The statistics' filters are preset.",
    "Kopiert die Runden in der gewählten Form (CSV oder Textliste) in die Zwischenablage – zum Einfügen in Discord, Excel oder einen Editor.":
        "Copies the rounds in the chosen form (CSV or text list) to the clipboard – to paste into Discord, Excel or an editor.",
    "Speichert die Runden als Datei: CSV (Semikolon, UTF-8 mit BOM – Excel öffnet sie direkt) oder Textliste (.txt).":
        "Saves the rounds as a file: CSV (semicolon, UTF-8 with BOM – Excel opens it directly) or text list (.txt).",
    "Schliesst das Fenster.": "Closes the window.",
    "Aus: Custom Games (eigene Lobbys, Bots) bleiben draussen.": "Off: custom games (own lobbies, bots) stay out.",
    "Aus: Farming-Runden (Crossplay aus bzw. Farming-Region) bleiben draussen.": "Off: farming rounds (cross-play off or the farming region) stay out.",
    "Eine Zeile je Runde, Spalten durch Semikolon getrennt, mit Kopfzeile.": "One line per round, columns separated by semicolons, with a header line.",
    "Eine Zeile je Runde, die gewählten Spalten mit „ · “ getrennt, ohne Kopfzeile – zum Einfügen in einen Chat.":
        "One line per round, the chosen columns separated by \" · \", no header – to paste into a chat.",
    "Verbindungen": "Connections",
    "Ton": "Sound",
    "Aufräumen": "Clean-up",
    'Port': 'Port',
    'Passwort': 'Password',
    'Verbindung testen': 'Test connection',
    'Aufnahmeordner wählen …': 'Choose recording folder …',
    '(kein Ordner gewählt)': '(no folder chosen)',
    'Platz für Aufnahmen': 'Room for recordings',
    'Ganze Platte (Älteste weg, wenn sie voll wird)': 'Whole drive (oldest go when it fills up)',
    "Vorlauf aus dem OBS-Wiederholungspuffer sichern": "Keep a lead-in from OBS's replay buffer",
    'Ordner für die Aufnahmen (z. B. auf der externen Platte)': 'Folder for the recordings (e.g. on the external drive)',
    'Aufnahmeordner: {path}': 'Recording folder: {path}',
    'Verbinde mit OBS …': 'Connecting to OBS …',
    'Aufnahme: {text}': 'Recording: {text}',
    'Aufnahme gespeichert: {file}': 'Recording saved: {file}',
    'Aufnahmen gelöscht (Platz): {n}': 'Recordings deleted (room): {n}',
    'OBS hat die Verbindung geschlossen': 'OBS closed the connection',
    'OBS antwortet nicht auf die Anfrage {kind}': 'OBS does not answer the request {kind}',
    'OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? ({error})': 'OBS not reachable – is OBS running with its WebSocket server on? ({error})',
    'Keine Antwort von obs-websocket': 'No answer from obs-websocket',
    'Kein obs-websocket auf diesem Port': 'No obs-websocket on this port',
    'Falsche WebSocket-Antwort': 'Wrong WebSocket answer',
    'Unerwartete Begrüssung von OBS': 'Unexpected greeting from OBS',
    'Unerwartete Antwort von OBS': 'Unexpected answer from OBS',
    'OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)': 'OBS wants a password (OBS: Tools → WebSocket Server Settings)',
    'OBS hat die Anmeldung abgelehnt – Passwort falsch?': 'OBS refused the login – wrong password?',
    'OBS {version} verbunden': 'OBS {version} connected',
    'nimmt gerade auf': 'recording now',
    'bereit': 'ready',
    'Wiederholungspuffer läuft': 'replay buffer running',
    'Wiederholungspuffer aus (kein Vorlauf)': 'replay buffer off (no pre-roll)',
    'Ordner: {folder}': 'Folder: {folder}',
    'Ordner/Laufwerk nicht gefunden': 'folder/drive not found',
    'Aufnahme-Laufwerk fast voll – Runde wird nicht aufgenommen': 'Recording drive almost full – the round is not recorded',
    'OBS nimmt schon auf (von Hand?) – nichts gestartet': 'OBS is already recording (by hand?) – nothing started',
    'Nimmt die Runde auf': 'Recording the round',
    "Aufnahme liegt in OBS' eigenem Ordner: {path}": "Recording is in OBS's own folder: {path}",
    'Gespeichert: {file}': 'Saved: {file}',
    'Das Programm startet die OBS-Aufnahme beim Map-Banner und stoppt sie beim erkannten Rundenende (obs-websocket, nur auf diesem PC). OBS muss laufen.': 'The program starts the OBS recording at the map banner and stops it at the detected end of the round (obs-websocket, on this PC only). OBS must be running.',
    'Verbindet sich einmal mit OBS und zeigt Version, Aufnahmezustand, Wiederholungspuffer und ob der Aufnahmeordner erreichbar ist.': 'Connects to OBS once and shows its version, whether it records, the replay buffer and whether the recording folder is reachable.',
    'Läuft in OBS der Wiederholungspuffer, wird er beim Map-Banner gespeichert – der Anfang (Spawn) fehlt dann nicht, aber die Datei enthält auch Lobby und Ladebildschirm. Seit 1.5.5 standardmässig aus (Wunsch des Nutzers: nur die Runde). Die Datei liegt als „(Vorlauf)“ neben der Runde.': 'If OBS\'s replay buffer is running, it is saved at the map banner – the start (spawn) is not missing then, but the file also holds the lobby and the loading screen. Off by default since 1.5.5 (user\'s wish: the round only). The file lies next to the round as "(Vorlauf)".',
    # 1.4.1
    'Wiederholungspuffer mit DBD starten und stoppen': "Start and stop the replay buffer with DBD",
    "Nur das DBD-Fenster aufnehmen": "Record only the DBD window",
    "Bildquelle {name} über {over} gelegt": "Picture source {name} put over {over}",
    "Bildquelle angelegt: {name} (Szene „{scene}“)": "Picture source created: {name} (scene \"{scene}\")",
    "Bildquelle in der Szene „{scene}“ ausgeblendet: {name}": "Picture source hidden in the scene \"{scene}\": {name}",
    "Bildquelle zur Szene „{scene}“ hinzugefügt: {name}": "Picture source added to the scene \"{scene}\": {name}",
    "Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}":
        "Picture source shown again in the scene \"{scene}\": {name}",
    "Bildquelle {name} zeigt jetzt {exe}": "Picture source {name} now shows {exe}",
    "DBD-Fenster in OBS nicht eingerichtet: {error}": "DBD window not set up in OBS: {error}",
    "OBS konnte den Wiederholungspuffer nicht starten (OBS meldet einen Fehler der Ausgabe, meist des Kodierers – Details im OBS-Log). Das Programm versucht es erst beim nächsten DBD-Start wieder; bis dahin keine Sofort-Clips (F8) und kein Vorlauf.":
        "OBS could not start the replay buffer (OBS reports an output error, mostly the encoder – details in the OBS log). The program tries again only at the next DBD start; until then no instant clips (F8) and no pre-roll.",
    "Das Programm legt in OBS eine Fensteraufnahme „Fog Scout – DBD-Fenster“ an (oben in der laufenden Szene, auf die Leinwand eingepasst) und stellt sie auf Steam, Epic oder Store um. Aufgenommen wird dann nur das Spiel – ohne Discord, Benachrichtigungen und ohne das Overlay dieses Programms. OBS nimmt dabei über Windows auf. Aus: die Quelle wird nur ausgeblendet, deine eigene Bildschirmaufnahme bleibt unangetastet.":
        "The program creates a window capture \"Fog Scout – DBD-Fenster\" in OBS (on top of the scene on air, fitted to the canvas) and switches it to Steam, Epic or the Store. Only the game is recorded then – without Discord, notifications and without this program's overlay. OBS captures through Windows here. Off: the source is only hidden, your own display capture stays untouched.",
    'Das Programm startet den Wiederholungspuffer in OBS, sobald DBD läuft, und stoppt ihn, wenn DBD zu ist – so kostet er ausserhalb des Spiels nichts und du musst nicht daran denken.': "The program starts OBS's replay buffer as soon as DBD runs and stops it when DBD is closed – so it costs nothing outside the game and you need not think of it.",
    'Nachlauf nach dem Rundenende': 'Tail after the end of the round',
    "Overlay mit in die Aufnahme": "Overlay into the recording",
    "Die Fensteraufnahme enthält das Overlay dieses Programms nicht (eigene Fenster). Mit Häkchen schreibt das Programm das sichtbare Overlay – Karte, Infos, Systemwerte, Heute, Musik – als Bild in seinen Cache-Ordner und legt in OBS eine Bildquelle „Fog Scout – Overlay“ darauf an, genau dort, wo das Overlay über dem DBD-Fenster liegt. Nur zusammen mit „Nur das DBD-Fenster aufnehmen“; bei einer Bildschirmaufnahme ist das Overlay ohnehin im Bild. Aus: die Quelle wird nur ausgeblendet.":
        "The window capture does not contain this program's overlay (windows of its own). Ticked, the program writes the visible overlay – map, lines, system values, today, music – as a picture into its cache folder and creates an image source \"Fog Scout – Overlay\" on it in OBS, exactly where the overlay lies over the DBD window. Only together with \"Record only the DBD window\"; a display capture shows the overlay anyway. Off: the source is only hidden.",
    "Overlay in OBS nicht eingerichtet: {error}": "Overlay not set up in OBS: {error}",
    '{n} s': '{n} s',
    'keiner': 'none',
    'Aufnahme-Laufwerk nicht angeschlossen – die Runden werden nicht aufgenommen.': 'Recording drive not connected – the rounds are not recorded.',
    'OBS läuft nicht – die Runden werden nicht aufgenommen. ({error})': 'OBS is not running – the rounds are not recorded. ({error})',
    'OBS bereit – Runden werden aufgenommen': 'OBS ready – rounds are recorded',
    'Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte).': 'Recording looks broken ({why}): {file} – check the OBS settings (encoder, drive).',
    'Aufnahme': 'Recording',
    # 1.4.2
    'Vorlauf und Runde zu einer Datei zusammenfügen': 'Join pre-roll and round into one file',
    'Nach der Runde hängt ffmpeg den Vorlauf vorne an die Aufnahme – ohne Neukodierung, in Sekunden. Seit 1.5.5 standardmässig aus: Am PC des Nutzers lief der Rundenteil der zusammengefügten Datei zu schnell. Klappt es nicht, bleiben beide Dateien liegen.': 'After the round ffmpeg puts the pre-roll in front of the recording – no re-encoding, seconds of work. Off by default since 1.5.5: on the user\'s PC the round part of the joined file played too fast. If it fails, both files stay.',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start; bis dahin bleibt der Vorlauf eine eigene Datei.': 'ffmpeg is missing (package imageio-ffmpeg) – start.bat installs it on the next start; until then the pre-roll stays a file of its own.',
    'Gespeichert: {file} – Vorlauf nicht angefügt, liegt als eigene Datei daneben': 'Saved: {file} – pre-roll not joined, lies next to it as its own file',
    'Clip-Marke setzen': 'Set clip mark',
    'Clip-Marke {n} bei {pos} gesetzt.': 'Clip mark {n} set at {pos}.',
    'Keine Aufnahme läuft – keine Clip-Marke gesetzt.': 'No recording is running – no clip mark set.',
    'Aufnahmen': 'Recordings',
    'Aufnahmen einrichten …': 'Set up recordings …',
    'Öffnet die Einstellungen für die Aufnahmen (Ordner, Verbindung).': 'Opens the settings for the recordings (folder, connection).',
    'Platte nicht angeschlossen': 'drive not connected',
    'kein Ordner gewählt': 'no folder chosen',
    'Platz wird gemessen …': 'measuring room …',
    '{n} mit Marke': '{n} with a mark',
    'älteste {date}': 'oldest {date}',
    '{size} frei': '{size} free',
    # 1.5 – tab "Aufnahmen"
    '1 Aufnahme': '1 recording',
    '{n} Aufnahmen': '{n} recordings',
    'Abspielen': 'Play',
    'Alle Aufnahmen': 'All recordings',
    'Aufnahme fehlt: {file}': 'Recording missing: {file}',
    'Aufnahme gelöscht: {file}': 'Recording deleted: {file}',
    'Aufnahme löschen': 'Delete recording',
    'Aufnahme nicht gelöscht ({error}): {file}': 'Recording not deleted ({error}): {file}',
    'Aufnahme wird behalten: {file}': 'Recording is kept: {file}',
    'Aufnahme wird nicht mehr behalten: {file}': 'Recording is no longer kept: {file}',
    'Aufnahme-Laufwerk nicht angeschlossen.': 'Recording drive not connected.',
    'Aufnahmeordner öffnen': 'Open recording folder',
    'Behalten': 'Keep',
    'Beschädigt': 'Broken',
    'Datei': 'File',
    'Einschalten unter Einstellungen → Aufnahmen.': 'Turn it on under Settings → Recordings.',
    'Im Explorer zeigen': 'Show in Explorer',
    'Keine Marken – F8 während der Runde setzt eine.': 'No marks – F8 during the round sets one.',
    'Marken: {list}': 'Marks: {list}',
    'Mit Marke': 'With a mark',
    'Nicht mehr behalten': 'Stop keeping',
    'Noch kein Aufnahmeordner gewählt.': 'No recording folder chosen yet.',
    'fehlt': 'missing',
    '{file} von der Platte löschen?': 'Delete {file} from the drive?',
    'Spielt die markierte Aufnahme im Standard-Videoplayer ab.': 'Plays the marked recording in the default video player.',
    'Öffnet den Explorer mit der markierten Datei.': 'Opens Explorer with the marked file selected.',
    'Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. Nochmal drücken hebt es auf.': 'A kept recording is never deleted by the clean-up when the drive needs room. Press again to undo.',
    'Löscht die markierte Aufnahme (und ihren Vorlauf) von der Platte – nach Rückfrage.': 'Deletes the marked recording (and its pre-roll) from the drive – after a confirmation.',
    'Öffnet den Aufnahmeordner im Explorer.': 'Opens the recording folder in Explorer.',
    # 1.5.3 – farming subfolder
    'Farming-Runden im Unterordner „Farming“ ablegen': 'Put farming rounds into the subfolder "Farming"',
    'Runden, die das Programm als Farming erkennt (Crossplay aus oder die Farming-Region), landen im Unterordner „Farming“ des Aufnahmeordners statt zwischen den normalen Runden. Clips gehen immer in den Ordner „Clips“.': 'Rounds the program recognises as farming (cross-play off or the farming region) land in the subfolder "Farming" of the recording folder instead of among the normal rounds. Clips always go into the folder "Clips".',
    # 1.5.4 – several rows, cross-play diagnosis
    'Crossplay-Anzeige nicht lesbar – die Runde zählt nicht als Farming (Ausschnitt in debug/lobby).': 'Cross-play indicator not readable – the round does not count as farming (crop in debug/lobby).',
    'Rolle für {n} Runden auf {role} geändert.': 'Role of {n} rounds changed to {role}.',
    '{n} Runden aus der Statistik löschen?': 'Delete {n} rounds from the statistics?',
    '{n} Runden gelöscht.': '{n} rounds deleted.',
    '{n} Runden zählen jetzt als Farming-Runden.': '{n} rounds now count as farming rounds.',
    '{n} Runden zählen wieder als normale Runden.': '{n} rounds count as normal rounds again.',
    # 1.5.1 – clip editor
    'Clip bearbeiten …': 'Edit clip …',
    'Öffnet den Clip-Editor für die markierte Aufnahme: Vorschau, Zeitleiste mit Marken, Start/Ende setzen, Ausschnitt als MP4 in den Ordner „Clips“ speichern.': 'Opens the clip editor for the marked recording: preview, timeline with marks, set start/end, save the cut as MP4 into the folder "Clips".',
    'Clip bearbeiten – {name}': 'Edit clip – {name}',
    "Schnell (die ganze Aufnahme ohne Neukodieren, Gekürztes wird genau geschnitten)": "Fast (the whole recording without re-encoding, anything shortened is cut exactly)",
    'Genau (Bild neu kodiert, dauert etwas)': 'Exact (picture re-encoded, takes a moment)',
    '5 Sekunden vor (Shift+→)': '5 seconds forward (Shift+→)',
    '5 Sekunden zurück (Shift+←)': '5 seconds back (Shift+←)',
    '▶ Abspielen': '▶ Play',
    '⏸ Pause': '⏸ Pause',
    'Abspielen / Pause (Leertaste)': 'Play / pause (space bar)',
    'Start setzen': 'Set start',
    'Ende setzen': 'Set end',
    'Der Clip beginnt am Abspielkopf (Taste I).': 'The clip starts at the playhead (key I).',
    'Der Clip endet am Abspielkopf (Taste O).': 'The clip ends at the playhead (key O).',
    'Zur Marke ▸': 'To mark ▸',
    'Marken (F8)': 'Marks (F8)',
    'Clip um Marke': 'Clip around mark',
    'Der Clip beginnt {before} s vor der markierten Marke (ohne Auswahl: der nächsten am Abspielkopf) und endet {after} s danach.':
        'The clip starts {before} s before the picked mark (none picked: the one nearest the playhead) and ends {after} s after it.',
    'Springt zur nächsten F8-Marke (Taste M).': 'Jumps to the next F8 mark (key M).',
    'Clip: {start} – {end} ({length} s)': 'Clip: {start} – {end} ({length} s)',
    'Beim Abspielen den Ton der Aufnahme mitlaufen lassen (Windows).': 'Play the sound of the recording along with the preview (Windows).',
    'Ton im Clip': 'Sound in the clip',
    'Abspielkopf hierher': 'Playhead here',
    'Als Custom Game': 'As custom game',
    'Als Killer-Runde': 'As killer round',
    'Als Survivor-Runde': 'As survivor round',
    'Ausblenden': 'Hide',
    'Bild': 'Picture',
    'Clip beginnt hier': 'Clip starts here',
    'Clip endet hier': 'Clip ends here',
    'Dunkle Fläche dahinter': 'Dark area behind it',
    'Grösse zurücksetzen': 'Reset size',
    'Standbild gespeichert: {file}': 'Still picture saved: {file}',
    'Standbild hier speichern': 'Save a still picture here',
    'Standbild nicht gespeichert.': 'Still picture not saved.',
    '{n} Runden löschen': 'Delete {n} rounds',
    'Grosser Editor …': 'Large editor …',
    'Öffnet den Clip im eigenen Fenster – mit Zensieren, Lautstärke je Tonquelle und allen Tasten.': 'Opens the clip in its own window – with censoring, a level per sound source and all keys.',
    'Discord-Sprachchat – OBS-Spur 3. Aus = der Clip hat keinen Discord-Ton.': 'Discord voice chat – OBS track 3. Off = the clip has no Discord sound.',
    'Dein Mikrofon – OBS-Spur 4 (nur, wenn es in OBS aufgenommen wird).': 'Your microphone – OBS track 4 (only when OBS records it).',
    'Lautstärke dieser Quelle im Clip (100 % = wie aufgenommen).': 'Level of this source in the clip (100 % = as recorded).',
    'Eine Tonspur – zum Mischen nimmt OBS mit Spur 1–4 auf (Einstellungen → Aufnahmen).': 'One audio track – for mixing, OBS records with tracks 1–4 (Settings → Recordings).',
    'ohne Ton': 'without sound',
    'Ton neu gemischt': 'sound remixed',
    'Clip speichern': 'Save clip',
    'Schreibt den Ausschnitt als MP4 in den Ordner „Clips“ neben den Aufnahmen.': 'Writes the cut as MP4 into the folder "Clips" next to the recordings.',
    'Clips-Ordner öffnen': 'Open clips folder',
    'Öffnet den Ordner „Clips“ im Explorer.': 'Opens the folder "Clips" in Explorer.',
    'Datei nicht lesbar oder ffmpeg fehlt – keine Vorschau.': 'File not readable or ffmpeg missing – no preview.',
    'Clips-Ordner nicht anlegbar: {error}': 'Clips folder cannot be created: {error}',
    'Schreibe {file} …': 'Writing {file} …',
    'Clip gespeichert: {file}': 'Clip saved: {file}',
    'Clip nicht gespeichert: {why}': 'Clip not saved: {why}',
    '(Sofort-Clip)': '(instant clip)',
    "Aufnahme schon am Ladebildschirm starten": "Start recording at the loading screen",
    'Aufnahme-Laufwerk nicht angeschlossen': 'Recording drive not connected',
    'Clip': 'Clip',
    'DBD': 'DBD',
    'Discord': 'Discord',
    'F8 speichert die letzten Sekunden als Sofort-Clip': 'F8 saves the last seconds as an instant clip',
    'Kein Sofort-Clip: {why}': 'No instant clip: {why}',
    'Ladebildschirm vorbei – das Match beginnt.': 'Loading screen over – the match begins.',
    'Mikrofon': 'Microphone',
    'Spiel': 'Game',
    'Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner': 'Recording – since the loading screen, waiting for the map banner',
    'Nimmt die Runde auf (seit dem Ladebildschirm)': 'Recording the round (since the loading screen)',
    'OBS hat den Puffer nicht gespeichert': 'OBS did not save the buffer',
    'Sofort-Clip nicht geschnitten – der ganze Puffer ist behalten: {file}': 'Instant clip not cut – the whole buffer is kept: {file}',
    'YouTube: ein ganzer Puffer geht nicht von selbst hoch, nur von Hand.': 'YouTube: a whole buffer is not uploaded by itself, only by hand.',
    'Clip nicht geschnitten': 'Clip not cut',
    'Der ganze Puffer ist behalten: {file}': 'The whole buffer is kept: {file}',
    'Sofort-Clip gespeichert ({n} s): {file}': 'Instant clip saved ({n} s): {file}',
    'Ton in OBS einstellen, sobald DBD startet:': 'Set the sound in OBS as soon as DBD starts:',
    'Ton in OBS nicht eingestellt: {error}': 'Sound in OBS not set: {error}',
    'OBS bereit – Runden werden aufgenommen. {problem}': 'OBS ready – rounds are recorded. {problem}',
    'Für die Tonmischung im Clip-Editor in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken (1 alles, 2 Spiel, 3 Discord, 4 Mikrofon, 5 Hintergrund)': 'For the sound mix in the clip editor, in OBS: Settings → Output → Output mode "Advanced" → tab Recording → tick audio tracks 1 to 5 (1 everything, 2 game, 3 Discord, 4 microphone, 5 background)',
    "Jede Tonquelle auf eine eigene OBS-Tonspur": "Each sound source on an OBS track of its own",
    'Sofort-Clip (F8) mit Ton von:': 'Instant clip (F8) with sound from:',
    'Wie bei Medal: Das Programm weist in OBS jede Tonquelle der Spur 1 (alles – spielt in jedem Player) und ihrer eigenen Spur zu: nur DBD 2, Discord 3, Mikrofon 4, alle anderen Tonquellen in OBS (z. B. Spotify, Browser) 5 = Hintergrund. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt deshalb nur auf Spur 1. Im Clip-Editor schaltest du jede Quelle an oder aus und regelst ihre Lautstärke; beim Speichern mischt ffmpeg sie zusammen. OBS schreibt die Spuren nur im Ausgabemodus „Erweitert“ mit Audiospur 1 bis 5 angehakt (MKV oder MP4, nicht FLV); das Programm prüft das beim DBD-Start und meldet es, ändert aber nichts am OBS-Profil. Aus = Spuren bleiben, wie sie in OBS stehen.': 'Like Medal: the program assigns every sound source in OBS to track 1 (everything – plays in any player) and to its own track: DBD only 2, Discord 3, microphone 4, every other sound source in OBS (e.g. Spotify, browser) 5 = background. Windows\' desktop sound holds DBD and Discord too and therefore sits on track 1 only. In the clip editor you switch each source on or off and set its level; ffmpeg mixes them when saving. OBS writes the tracks only in the output mode "Advanced" with audio tracks 1 to 5 ticked (MKV or MP4, not FLV); the program checks this when DBD starts and reports it, but changes nothing in the OBS profile. Off = the tracks stay as set in OBS.',
    'Nur der Ton von DBD im Sofort-Clip.': 'Only the sound of DBD in the instant clip.',
    'Ton von Discord (Sprachchat) in der Aufnahme bzw. im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.': 'Sound from Discord (voice chat) in the recording or the instant clip. Everyone in the call must agree to the recording.',
    'Dein Mikrofon – die Quelle „Mikrofon/AUX“ in OBS bzw. seine Spur im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.': 'Your microphone – the source "Mic/Aux" in OBS, or its track in the instant clip. Everyone in the call must agree to the recording.',
    'Stimmen in der Aufnahme':
        'Voices in the recording',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den Desktop-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        'Other people may be heard in your recordings too – through Discord, the microphone or the desktop sound. Please tell them beforehand and only record when everyone in the call agrees; in many places this is required. The same goes for instant clips (F8) and uploads to YouTube.',
    'Discord wieder entfernen: Schreibt OBS jede Tonquelle auf eine eigene Spur, schaltest du Discord im Clip-Editor aus und speicherst neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Removing Discord again: if OBS writes each sound source to a track of its own, switch Discord off in the clip editor and save again – the new file is then without Discord. The recording and the instant clip themselves keep the sound. What of it goes to YouTube is set under Settings → Connections → YouTube.',
    'Ändern: Einstellungen → Aufnahmen.':
        'To change it: Settings → Recordings.',
    'Nur den hörbaren Ton hochladen':
        'Upload only the audible sound',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird höchstens eine Tonspur. Discord und Mikrofon sind darin, wenn sie für den Clip gewählt waren, bei Runden für Sofort-Clips.':
        'Everyone in the call must agree to the recording – at most one audio track is uploaded. Discord and microphone are in it if they were chosen for the clip, or for instant clips in the case of rounds.',
    'für den Ton ist keine Quelle gewählt (Einstellungen → Aufnahmen → „Sofort-Clip (F8) mit Ton von“)':
        'no source is chosen for the sound (Settings → Recordings → “Instant clip (F8) with sound from”)',
    'bei diesem Clip ist nicht sicher, dass seine erste Tonspur nur die gewählten Quellen enthält. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht er mit allen Tonspuren hoch':
        'it is not certain that this clip\'s first audio track holds only the chosen sources. Without the tick at “Upload only the audible sound” it is uploaded with all its audio tracks',
    'die gewählten Tonquellen lassen sich in dieser Aufnahme nicht trennen. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        'the chosen sound sources cannot be told apart in this recording. Without the tick at “Upload only the audible sound” it is uploaded with all its audio tracks',
    'ffmpeg fehlt':
        'ffmpeg is missing',
    'die Datei lässt sich nicht lesen':
        'the file cannot be read',
    'die Kopie mit nur einer Tonspur ist nicht gelungen':
        'the copy with only one audio track did not work',
    'der Ordner für die Kopie ist nicht benutzbar':
        'the folder for the copy cannot be used',
    'zu wenig Platz auf {drive} für die Kopie mit nur einer Tonspur':
        'not enough room on {drive} for the copy with only one audio track',
    'YouTube: bereitet den Upload vor (nur eine Tonspur)':
        'YouTube: preparing the upload (only one audio track)',
    'Alle im Gespräch müssen mit der Aufnahme einverstanden sein – hochgeladen wird die Datei mit all ihren Tonspuren, auch Discord und Mikrofon.':
        'Everyone in the call must agree to the recording – the file is uploaded with all its audio tracks, including Discord and microphone.',
    'Hintergrund': 'Background',
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) – OBS-Spur 5. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt nur auf Spur 1.': "Other programs with a sound source of their own in OBS (e.g. Spotify, browser) – OBS track 5. Windows' desktop sound holds DBD and Discord too and sits on track 1 only.",
    'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) im Sofort-Clip – OBS-Spur 5.': 'Other programs with a sound source of their own in OBS (e.g. Spotify, browser) in the instant clip – OBS track 5.',
    'Tonquelle angelegt: {name}': 'Sound source created: {name}',
    'Farming-Aufnahmen löschen nach': 'Delete farming recordings after',
    'nie': 'never',
    '{n} Tagen': '{n} days',
    'Alte Farming-Aufnahmen gelöscht (älter als {days} Tage): {n}': 'Old farming recordings deleted (older than {days} days): {n}',
    '{name} – keine Quelle': '{name} – no source',
    '{name} – in OBS aus': '{name} – off in OBS',
    'In OBS gab es bei dieser Aufnahme keine Hintergrund-Quelle. Für Spotify, Browser & Co. in OBS je Programm eine Anwendungs-Audioaufnahme anlegen – das Programm legt sie auf Spur 5.': 'OBS had no background source for this recording. For Spotify, the browser & co. add an application audio capture per program in OBS – the program puts it on track 5.',
    'Diese Tonquelle war bei der Aufnahme unter Einstellungen → Aufnahmen ausgeschaltet.': 'This sound source was switched off under Settings → Recordings when this was recorded.',
    'Tonquelle {name} hört jetzt auf {exe}': 'Sound source {name} now listens to {exe}',
    'Auf Spur 5 (Hintergrund) statt bei Spiel/Discord/Mikrofon: {names}': 'On track 5 (background) instead of with game/Discord/microphone: {names}',
    'Auf Spur {n} ist in der ganzen Aufnahme nichts zu hören.': 'Nothing can be heard on track {n} in the whole recording.',
    'Tonquelle zur Szene „{scene}“ hinzugefügt: {name}': 'Sound source added to the scene "{scene}": {name}',
    'Tonquelle in der Szene „{scene}“ wieder eingeblendet: {name}': 'Sound source shown again in the scene "{scene}": {name}',
    '{name} (Spur {n})': '{name} (track {n})',
    'Still in dieser Aufnahme: {names} – OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.': 'Silent in this recording: {names} – OBS recorded nothing there. Check in OBS: source in the scene being recorded, not muted, track ticked.',
    '{name} – still': '{name} – silent',
    'Nur der Ton von Dead by Daylight – OBS-Spur 2.': 'Only the sound of Dead by Daylight – OBS track 2.',
    'Match nicht gestartet':
        'Match not started',
    'Unbekannte Map': 'Unknown map',
    'Wiederholungspuffer in OBS läuft nicht': "OBS's replay buffer is not running",
    'Übriger Desktop-Ton': 'Other desktop sound',
    'F8 sichert den Wiederholungspuffer von OBS und legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die Einzelspuren des Puffers für den Clip-Editor. Der Wiederholungspuffer muss in OBS eingerichtet sein. Die Marke in der Rundenaufnahme setzt F8 weiterhin.': 'F8 saves OBS\'s replay buffer and puts its last seconds as an MP4 into the folder "Clips" – picture without re-encoding, seconds of work. Track 1 is the sound mix chosen below (plays everywhere), behind it lie the buffer\'s own tracks for the clip editor. The replay buffer has to be set up in OBS. F8 still sets the mark in the round recording.',
    'Das Programm legt in der aktuellen OBS-Szene je eine Anwendungs-Audioaufnahme für DBD und Discord an (einmalig) und schaltet die Tonquellen wie gewählt stumm oder laut – beim Start von DBD und bei jeder Änderung hier, auch mitten in der Runde. Aufnehmen tut OBS, das Programm fasst DBD nicht an. Braucht OBS 28 oder neuer.': 'The program creates one application audio capture each for DBD and Discord in the current OBS scene (once) and mutes or unmutes the sound sources as chosen – when DBD starts and on every change here, also mid-round. OBS does the capture, the program does not touch DBD. Needs OBS 28 or newer.',
    'Ton des Spiels in der Aufnahme.': "The game's sound in the recording.",
    'Alles, was am PC zu hören ist (Musik, Browser, Systemtöne, auch Discord) – die Quelle „Desktop-Audio“ in OBS. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.': 'Everything you hear on the PC (music, browser, system sounds, Discord too) – OBS\'s source "Desktop Audio". Everyone in the call must agree to the recording.',
    'Als Farming markieren': 'Mark as farming',
    'Grund': 'Reason',
    'Ist Farming': 'Is farming',
    'Kein Farming': 'Not farming',
    'Alle als Farming': 'All as farming',
    'Alle ignorieren': 'Ignore all',
    'Custom Game, laut Stats-Seite öffentlich': 'Custom game, public on the stats page',
    'kurze Serie, gleicher Gegner': 'short run, same opponent',
    '{n} Runden bleiben normale Runden (kein Farming).': '{n} rounds stay normal rounds (not farming).',
    'Markiert alle Runden der Liste als Farming-Runden (mit Rückfrage) – wie „Ist Farming“ für jede.': 'Marks every round of the list as a farming round (asks first) – like “Is farming” for each.',
    'Keine der Runden der Liste mehr vorschlagen – sie bleiben, wie sie sind.': 'Never suggest any round of the list again – they stay as they are.',
    'Die markierten Runden der Liste sind Farming-Runden (und kein Custom Game mehr); ihre Aufnahmen wandern in den Ordner „Farming“. Zurück: „Farming an/aus“ unter „Letzte Runden“.': 'The marked rounds of the list are farming rounds (and no longer custom games); their recordings move to the folder “Farming”. Back: “Farming on/off” under “Last rounds”.',
    'Die markierten Runden der Liste sind normale Runden – sie bleiben, wie sie sind, und werden nie wieder vorgeschlagen.': 'The marked rounds of the list are normal rounds – they stay as they are and are never suggested again.',
    'Discord: ohne Nitro 10 MB, Nitro Basic 50 MB, Nitro 500 MB.': 'Discord: 10 MB without Nitro, Nitro Basic 50 MB, Nitro 500 MB.',
    'Format': 'Format',
    'Für Discord (passt unter die Zielgrösse)': 'For Discord (fits under the target size)',
    'Gespeichert: {file} ({mb} MB)': 'Saved: {file} ({mb} MB)',
    'Ignorieren': 'Ignore',
    'Runden nicht geändert: {error}': 'Rounds not changed: {error}',
    'Spielt genau den Ausschnitt ab und springt danach an seinen Anfang zurück.': 'Plays exactly the clip and then jumps back to its start.',
    'Zeigt den zuletzt gespeicherten Clip im Explorer.': 'Shows the clip saved last in Explorer.',
    '{n} Runden als Farming markiert.': '{n} rounds marked as farming.',
    '{n} Runden als Farming-Runden markieren?': 'Mark {n} rounds as farming rounds?',
    "{n} Runden sehen nach Farming aus: {reasons}. Zuletzt: {map}, {when}.":
        "{n} rounds look like farming: {reasons}. Latest: {map}, {when}.",
    "{n} als Custom Game gespeichert, laut Stats-Seite aber öffentliche Matches (vor 1.5.5 so erkannt)":
        "{n} saved as custom games but public matches on the stats page (read that way before 1.5.5)",
    "{n} kurze Runden (bis {min} min) hintereinander gegen denselben Charakter":
        '{n} short rounds (up to {min} min) in a row against the same character',
    '{n} mit allen vier Punktekategorien voll':
        '{n} with all four score categories full',
    'alle vier Punktekategorien voll':
        'all four score categories full',
    "Farming?": "Farming?",
    "Runden sehen nach Farming aus": "rounds look like farming",
    "Farming prüfen …": "Check farming …",
    "Öffnet die Statistik-Übersicht mit der Zeile, die sagt, warum diese Runden nach Farming aussehen – dort markieren oder ignorieren.":
        "Opens the statistics overview with the line that says why these rounds look like farming – mark or ignore them there.",
    'etwa {mb} MB': 'about {mb} MB',
    'wird {h}p {fps} fps, ≈ {kbps} kbit/s, unter {mb} MB': 'becomes {h}p {fps} fps, ≈ {kbps} kbit/s, under {mb} MB',
    '≤ {n} MB': '≤ {n} MB',
    '▶ Clip ansehen': '▶ Watch clip',
    'Markiert alle genannten Runden als Farming-Runden (und nicht mehr als Custom Game); ihre Aufnahmen wandern in den Ordner „Farming“. Einzeln zurück: „Farming an/aus“ unter „Letzte Runden“.': 'Marks all these rounds as farming rounds (no longer custom games); their recordings move into the folder "Farming". One by one back: "Farming on/off" under "Last rounds".',
    'Diese Runden nicht mehr vorschlagen – sie bleiben, wie sie sind.': 'Do not suggest these rounds again – they stay as they are.',
    'Alle': 'All',
    'BP/h': 'BP/h',
    'BP/h mit Wartezeit': 'BP/h with waiting',
    'Bloodpoints': 'Bloodpoints',
    'Bloodpoints laut Stats-Seite. BP/h = je Stunde im Match; mit Wartezeit = je Stunde aus Match und Suche zusammen. Was das Farmen allein bringt, steht im Reiter „Farming“; „Farming ausblenden“ rechnet hier ohne Farming-Runden.': 'Bloodpoints from the stats page. BP/h = per hour in the match; with waiting = per hour of match and search together. What farming alone earns is on the "Farming" tab; "Hide farming" leaves farming rounds out here.',
    'Bloodpoints pro Stunde': 'Bloodpoints per hour',
    'Summe': 'Total',
    'mit Wartezeit {bp}': 'with waiting {bp}',
    # ------------------------------------------------------------------ 1.7: records, Discord
    'Rekorde': 'Records',
    'Serien zählen Runden mit Ergebnis laut Stats-Seite in zeitlicher Reihenfolge – „aktuell“ ist die Serie der neuesten Runden der Auswahl. Beste Woche ab {n} Runden mit Ergebnis. Eine Sitzung endet nach 45 Minuten ohne Runde.': 'Streaks count rounds with a result from the stats page in order of time – "current" is the streak of the newest rounds of the selection. Best week from {n} rounds with a result. A session ends after 45 minutes without a round.',
    'Noch keine Runden in dieser Auswahl.': 'No rounds in this selection yet.',
    'aktuell {n}': 'current {n}',
    'zuletzt {date}': 'last {date}',
    'Ø {kills} Kills · {n} Runden als {killer}': 'Ø {kills} kills · {n} rounds as {killer}',
    '{share} entkommen · {n} Runden gegen {killer}': '{share} escaped · {n} rounds against {killer}',
    'Entkommen-Serie {n}': 'Escape streak {n}',
    'Entkommen-Serie': 'Escape streak',
    'Beste Woche als Killer': 'Best week as killer',
    'ab {date} · {n} Runden': 'from {date} · {n} rounds',
    'ab {n} Killer-Runden in einer Woche': 'from {n} killer rounds in one week',
    'Beste Woche als Survivor': 'Best week as survivor',
    'ab {n} Survivor-Runden in einer Woche': 'from {n} survivor rounds in one week',
    'Meiste Runden an einem Tag': 'Most rounds in a day',
    'Längste Sitzung': 'Longest session',
    'Längste Runde': 'Longest round',
    'Auch Lobby, Suche und Menü anzeigen': 'Also show lobby, search and menu',
    'In der Lobby': 'In the lobby',
    'Aus = der Status erscheint nur während einer Runde; sonst auch „Sucht ein Match“, „In der Lobby“ und „Im Menü“, solange DBD läuft.': 'Off = the status appears only during a round; else also "Searching for a match", "In the lobby" and "In the menu" while DBD runs.',
    'Ø pro Runde': 'avg per round',
    'BP/h im Match': 'BP/h in the match',
    'Spielzeit laut Stats-Seite': 'play time from the stats page',
    'Match und Suche zusammen': 'match and search together',
    'Beste Runde': 'Best round',
    'Ø BP als Killer': 'avg BP as killer',
    'Ø BP als Survivor': 'avg BP as survivor',
    '{when}: Ø {bp} BP · {n} Runden · Summe {sum}': '{when}: avg {bp} BP · {n} rounds · total {sum}',
    'Ø Bloodpoints pro Runde {per}': 'Avg. bloodpoints per round {per}',
    'Keine Runden mit Bloodpoints in dieser Auswahl.': 'No rounds with bloodpoints in this selection.',
    'Verpixelt': 'Pixelated',
    'Verwischt': 'Blurred',
    'Schwarz': 'Black',
    'Zensieren': 'Censor',
    'Beim Speichern anwenden': 'Apply when saving',
    'Die Kästen werden im gespeicherten Clip unkenntlich gemacht (dafür wird das Bild neu kodiert, auch im Format „Schnell“).': 'The boxes are hidden in the saved clip (the picture is re-encoded for that, also in the "Fast" format).',
    'Kasten zeichnen': 'Draw box',
    'Im Bild einen Bereich aufziehen; Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen. Nochmal drücken beendet das Werkzeug.': 'Drag out an area on the picture; boxes can be moved and resized by dragging a border. Press again to end the tool.',
    'Namen links unten': 'Names bottom left',
    'Setzt einen Kasten dorthin, wo DBD die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.': 'Puts a box where DBD shows the survivor names (bottom left of the game picture) – move it if needed.',
    'Kasten entfernen': 'Remove box',
    'Entfernt den markierten Kasten (Taste Entf).': 'Removes the marked box (Del key).',
    'Alle entfernen': 'Remove all',
    'Noch kein Kasten. „Namen“ setzt einen auf die Survivor-Namen, „Kasten zeichnen“ lässt dich einen aufziehen.': 'No box yet. "Names" puts one on the survivor names, "Draw box" lets you drag one out.',
    '{n} Kasten/Kästen – ziehen = verschieben, Rand ziehen = Grösse, Klick = markieren.': '{n} box(es) – drag = move, drag a border = size, click = mark.',
    '{n} Kasten/Kästen gemerkt – sie gelten auch für den nächsten Clip.': '{n} box(es) remembered – they apply to the next clip too.',
    'mit Zensur neu kodiert (wie „Genau“)': 're-encoded for the censoring (like "Exact")',
    'Retusche (aus der Umgebung übermalt)': 'Retouch (painted over from the surroundings)',
    # ------------------------------------------------------------------ 1.8: "Als nächstes" from Spotify
    'Spotify': 'Spotify',
    '„Als nächstes“ aus Spotify in der Musikkarte zeigen': 'Show "Up next" from Spotify on the music card',
    'Client-ID': 'Client ID',
    'Developer-Dashboard öffnen': 'Open developer dashboard',
    'Mit Spotify verbinden': 'Connect to Spotify',
    'Spotify-Verbindung trennen': 'Disconnect Spotify',
    'Spotify: öffne die Anmeldung im Browser …': 'Spotify: opening the login in the browser …',

    # ------------------------------------------------------------------ 1.10: YouTube upload
    'YouTube': 'YouTube',
    'Privat': 'Private',
    'Nicht gelistet': 'Unlisted',
    'Öffentlich': 'Public',
    'Client-Secret': 'Client secret',
    'Sichtbarkeit': 'Visibility',
    'Clips automatisch auf YouTube hochladen': 'Upload clips to YouTube automatically',
    'Google Cloud Console öffnen': 'Open Google Cloud console',
    'Client-Datei laden …': 'Load client file …',                                                     # 1.10.1
    'Client-Datei laden': 'Load client file',
    'Client-Datei von Google laden': 'Load the client file from Google',
    'Das ist keine Client-Datei von Google ({error}).': 'That is not a client file from Google ({error}).',
    'YouTube: Client-ID und Client-Secret aus {file} übernommen – jetzt „Mit YouTube verbinden“ klicken.':
        'YouTube: client ID and client secret taken from {file} – now click "Connect to YouTube".',
    'YouTube: Client-Daten aus {file} übernommen.': 'YouTube: client data taken from {file}.',
    'Datei zu gross': 'file too large',
    'nicht lesbar: {error}': 'not readable: {error}',
    'kein JSON: {error}': 'not JSON: {error}',
    'kein JSON-Objekt': 'not a JSON object',
    'OAuth-Client vom Typ „Webanwendung“ – in der Cloud Console einen vom Typ „Desktop-App“ anlegen':
        'OAuth client of type "Web application" – create one of type "Desktop app" in the Cloud console',
    'kein Abschnitt „installed“': 'no "installed" section',
    'Client-ID fehlt oder endet nicht auf .apps.googleusercontent.com':
        'client ID missing or not ending in .apps.googleusercontent.com',
    'Client-Secret fehlt': 'client secret missing',
    'Mit YouTube verbinden': 'Connect to YouTube',
    '{n} warten, bis ihr Aufnahmeordner wieder gewählt ist':
        '{n} waiting until their recordings folder is chosen again',
    'Uploads anderer Ordner herausnehmen …':
        'Take out uploads of other folders …',
    'Diese Uploads gehören zu einem anderen Aufnahmeordner und warten, bis er wieder gewählt ist. Nimmt sie nach einer Rückfrage alle aus der Warteschlange; die Dateien selbst bleiben.':
        'These uploads belong to another recordings folder and wait until it is chosen again. Takes them all out of the queue after a question; the files themselves stay.',
    'Uploads anderer Ordner':
        'Uploads of other folders',
    '{n} Uploads warten, bis ihr Aufnahmeordner wieder gewählt ist.\n\nAlle aus der Warteschlange nehmen? Die Dateien selbst bleiben, wo sie sind.':
        '{n} uploads are waiting until their recordings folder is chosen again.\n\nTake all of them out of the queue? The files themselves stay where they are.',
    'Herausnehmen':
        'Take out',
    'YouTube: {n} Uploads anderer Ordner aus der Warteschlange genommen.':
        'YouTube: {n} uploads of other folders taken out of the queue.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, stehen sie beim nächsten Start wieder in der Warteschlange.':
        'YouTube: this is not saved yet. If Fog Scout ends before that, they will be in the queue again at the next start.',
    'dieselbe Datei wartet schon, aus einem anderen Aufnahmeordner':
        'the same file is already waiting, from another recordings folder',
    'YouTube-Verbindung trennen': 'Disconnect YouTube',
    'Auf YouTube hochladen': 'Upload to YouTube',
    'YouTube-Link kopieren': 'Copy YouTube link',
    'Auf YouTube öffnen': 'Open on YouTube',
    'YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen.':
        'YouTube: enter the client ID (…apps.googleusercontent.com) and the client secret.',
    'YouTube: öffne die Anmeldung im Browser …': 'YouTube: opening the login in the browser …',
    'Hochgeladen: {file}': 'Uploaded: {file}',
    'YouTube: nicht hochgeladen – {file}: {why}': 'YouTube: not uploaded – {file}: {why}',
    'YouTube: in die Warteschlange – {file}': 'YouTube: queued – {file}',
    'YouTube-Link kopiert.': 'YouTube link copied.',
    'Clip: {what}': 'Clip: {what}',
    'Dauer {d}': 'Length {d}',
    'Aufgenommen mit Fog Scout': 'Recorded with Fog Scout',
    'keine Upload-Sitzung erhalten': 'no upload session received',
    'Antwort ohne Video-ID': 'answer without a video id',
    'nicht angemeldet': 'not logged in',
    'Datei nicht gefunden': 'file not found',
    'Aufnahmeordner nicht da': 'recordings folder not there',
    'YouTube: aus': 'YouTube: off',
    'YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken.': 'YouTube: not connected – click "Connect to YouTube".',
    'Mit YouTube verbunden – du kannst dieses Fenster schliessen.': 'Connected to YouTube – you can close this window.',
    'Google hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Google refused the login – you can close this window.',
    'YouTube: Anmeldung nicht möglich – {error}': 'YouTube: login not possible – {error}',
    'YouTube: Browser nicht geöffnet – {error}': 'YouTube: browser not opened – {error}',
    'YouTube: Anmeldung abgelehnt ({error})': 'YouTube: login refused ({error})',
    'YouTube: Google gab kein dauerhaftes Token – in der Cloud Console den OAuth-Client als „Desktop“ anlegen und den Zustimmungsbildschirm veröffentlichen.':
        'YouTube: Google gave no lasting token – create the OAuth client as "Desktop app" in the Cloud console and publish the consent screen.',
    'YouTube: verbunden': 'YouTube: connected',
    'YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: login expired – click "Connect to YouTube" once more.',
    'YouTube: {n} in der Warteschlange – wartet, bis Lobby und Runde vorbei sind': 'YouTube: {n} queued – waiting until lobby and round are over',
    'YouTube: {n} in der Warteschlange – dein Kanal hat sein Tageslimit für Uploads erreicht, neuer Versuch ab {when}':
        'YouTube: {n} queued – your channel has reached its daily upload limit, next try at {when}',
    'YouTube: {n} in der Warteschlange – Tageskontingent aufgebraucht, weiter ab {when}':
        'YouTube: {n} queued – daily quota used up, continues at {when}',
    'YouTube: lädt hoch ({pct} %)':
        'YouTube: uploading ({pct} %)',
    'YouTube: hochgeladen':
        'YouTube: uploaded',
    'YouTube: hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: uploaded, but not into the playlist – {why}',
    'YouTube: nicht hochgeladen – {why}':
        'YouTube: not uploaded – {why}',
    'YouTube: hochgeladen – {file}': 'YouTube: uploaded – {file}',
    'YouTube: {error} – neuer Versuch in {s} s': 'YouTube: {error} – trying again in {s} s',
    'YouTube: {n} in der Warteschlange – {why}': 'YouTube: {n} queued – {why}',
    'Uploads in Playlists einsortieren': 'Sort uploads into playlists',                                # 1.11
    'Playlists laden': 'Load playlists',
    'Clips in': 'Clips into',
    'Runden in': 'Rounds into',
    'YouTube: lade Playlists …': 'YouTube: loading playlists …',
    'YouTube: zuerst „Uploads in Playlists einsortieren“ anhaken.': 'YouTube: tick "Sort uploads into playlists" first.',
    'YouTube: {n} Playlists geladen – im Kasten auswählen': 'YouTube: {n} playlists loaded – pick them in the box',
    'YouTube: keine Playlists auf dem Kanal – zuerst auf YouTube eine anlegen':
        'YouTube: no playlists on the channel – create one on YouTube first',
    'YouTube: Playlists nicht geladen – {why}': 'YouTube: playlists not loaded – {why}',
    'YouTube: {file} in die Playlist einsortiert':
        'YouTube: {file} sorted into the playlist',
    'YouTube: {file} hochgeladen, aber nicht in die Playlist – {why}':
        'YouTube: {file} uploaded, but not into the playlist – {why}',
    'Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken':
        'permission missing – click "Connect to YouTube" once more',
    'YouTube: verbunden – für Playlists einmal neu „Mit YouTube verbinden“ klicken.':
        'YouTube: connected – for playlists click "Connect to YouTube" once more.',
    'Nach dem Upload kommt jedes Video in die gewählte Playlist – für Clips und Runden getrennt wählbar, beide dürfen dieselbe sein. Braucht bei Google die Berechtigung „YouTube-Konto verwalten“ statt nur „Videos hochladen“: nach dem Anhaken einmal neu „Mit YouTube verbinden“. Das Programm nutzt davon nur Playlists auflisten und Video einsortieren.':
        'After the upload every video goes into the chosen playlist – separately for clips and rounds, both may be the same. Needs Google\'s permission "Manage your YouTube account" instead of only "Upload videos": after ticking, click "Connect to YouTube" once more. The program uses it only to list playlists and to sort a video in.',
    'Holt die Liste deiner Playlists von YouTube (1 Einheit) in die beiden Auswahlfelder. Neue Playlists legst du auf YouTube an und lädst die Liste danach neu.':
        'Fetches the list of your playlists from YouTube (1 unit) into the two choices. New playlists you create on YouTube, then load the list again.',
    'YouTube: Fehler – {error}': 'YouTube: error – {error}',
    # tooltips
    'Jeder neue Clip (F8 und aus dem Editor) kommt in die Warteschlange und geht auf deinen Kanal, sobald du weder in einer Lobby noch in einer Runde bist – mit der Sichtbarkeit rechts, Standard privat. Runden lädst du nur auf Wunsch hoch (Rechtsklick unter Aufnahmen). Google erlaubt 100 Uploads am Tag, dein Kanal kann ein eigenes Tageslimit haben; der Rest wartet bis zum nächsten Tag. Die Datei bleibt auf der Platte. Ist „Namen zensieren“ an, geht nur eine Kopie hoch, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind. Sie entsteht, solange DBD geschlossen ist.':
        'Every new clip (F8 and from the editor) joins the queue and goes to your channel as soon as you are in neither a lobby nor a round – with the visibility on the right, private by default. Rounds are uploaded only on request (right click under Recordings). Google allows 100 uploads a day, your channel can have a daily limit of its own; the rest waits until the next day. The file stays on the disk. With “Hide names” on, only a copy goes up in which the survivor list, the name at the top centre and your boxes are covered. It is made while DBD is closed.',
    'Öffnet die Anmeldedaten der Google Cloud Console im Browser: Projekt anlegen, „YouTube Data API v3“ aktivieren, OAuth-Client „Desktop-App“ erstellen, Client-ID und -Secret hier einfügen.':
        'Opens the credentials page of the Google Cloud console in the browser: create a project, enable "YouTube Data API v3", create an OAuth client "Desktop app", paste client ID and secret here.',
    'Vergisst die Google-Freigabe auf diesem PC; die Warteschlange wartet, bis du dich neu verbindest. In deinem Google-Konto unter Sicherheit → Drittanbieter-Apps lässt sich der Zugriff ebenfalls entfernen.':
        'Forgets the Google consent on this PC; the queue waits until you connect again. In your Google account under Security → Third-party apps the access can be removed as well.',
    'Die markierte Datei in die YouTube-Warteschlange (Sichtbarkeit wie in den Einstellungen, Standard privat). Hochgeladen wird, sobald du weder in einer Lobby noch in einer Runde bist und das Tageskontingent reicht; der Link erscheint danach im Rechtsklick-Menü.':
        'The marked file into the YouTube queue (visibility as in the settings, private by default). Uploaded as soon as you are in neither a lobby nor a round and the daily quota allows; the link then appears in the right-click menu.',
    'Spotify: Client-ID sieht falsch aus – erwartet werden 32 Zeichen aus 0–9 und a–f (Dashboard → deine App → Settings → Basic Information → Client ID).':
        'Spotify: the Client ID looks wrong – expected are 32 characters of 0–9 and a–f (dashboard → your app → Settings → Basic Information → Client ID).',
    'ALS NÄCHSTES': 'UP NEXT',
    'Unter dem Lied': 'Below the song',
    'Rechts neben dem Lied': 'Right of the song',
    'Als nächstes': 'Up next',
    'Anzahl Titel': 'Tracks shown',
    'Die Liste kommt aus Spotify – einrichten unter Einstellungen → Verbindungen → Spotify.':
        'The list comes from Spotify – set it up under Settings → Connections → Spotify.',
    'Spotify: aus': 'Spotify: off',
    'Spotify: Client-ID fehlt – im Developer-Dashboard anlegen und hier eintragen.':
        'Spotify: Client ID missing – create it in the developer dashboard and enter it here.',
    'Spotify: nicht verbunden – „Mit Spotify verbinden“ klicken.': 'Spotify: not connected – click "Connect to Spotify".',
    'Spotify: Anmeldung im Browser offen – dort bei Spotify anmelden und zustimmen …':
        'Spotify: login open in the browser – sign in to Spotify there and agree …',
    'Spotify: Port {port} ist belegt – Anmeldung nicht möglich.': 'Spotify: port {port} is in use – login not possible.',
    'Spotify: Browser konnte nicht geöffnet werden ({error})': 'Spotify: the browser could not be opened ({error})',
    'Spotify: Anmeldung fehlgeschlagen ({error})': 'Spotify: login failed ({error})',
    'Spotify: Anmeldung abgelehnt ({error})': 'Spotify: login refused ({error})',
    'Spotify: keine Antwort vom Browser – Anmeldung abgebrochen.': 'Spotify: no answer from the browser – login cancelled.',
    'Spotify: verbunden': 'Spotify: connected',
    'Spotify: Anmeldung abgelaufen – bitte neu verbinden.': 'Spotify: login expired – please connect again.',
    'Spotify: kein Zugriff ({error}) – ist dein Spotify-Konto in der Developer-App unter „User Management“ eingetragen?':
        'Spotify: no access ({error}) – is your Spotify account listed in the developer app under "User Management"?',
    'Spotify: Fehler – {error}': 'Spotify: error – {error}',
    'Spotify: Kontingent der Developer-App aufgebraucht – „Als nächstes“ pausiert bis {time}.': 'Spotify: the developer app\'s quota is used up – "Up next" paused until {time}.',
    'keine Antwort mit Token': 'no answer with a token',
    'Mit Spotify verbunden – du kannst dieses Fenster schliessen.': 'Connected to Spotify – you can close this window.',
    'Spotify hat die Anmeldung abgelehnt – du kannst dieses Fenster schliessen.':
        'Spotify refused the login – you can close this window.',
    'Die nächsten Titel deiner Spotify-Warteschlange unter oder neben dem laufenden Lied. Braucht eine eigene App im Spotify-Developer-Dashboard (Client-ID) und einmal die Anmeldung im Browser; nur solange Spotify spielt.':
        'The next tracks of your Spotify queue below or beside the current song. Needs an app of your own in the Spotify developer dashboard (Client ID) and one login in the browser; only while Spotify plays.',
    'Öffnet developer.spotify.com/dashboard im Browser: „Create app“, Redirect URI wie unten angegeben eintragen, die Client-ID kopieren und links einfügen.':
        'Opens developer.spotify.com/dashboard in the browser: "Create app", enter the redirect URI given below, copy the Client ID and paste it on the left.',
    'Vergisst die Spotify-Freigabe auf diesem PC; die Liste verschwindet. In Spotify selbst lässt sich die App unter Konto → Apps ebenfalls entfernen.':
        'Forgets the Spotify consent on this PC; the list goes away. In Spotify itself the app can be removed under Account → Apps as well.',
    'Alle Arten': 'All kinds',
    'Art': 'Kind',
    'Clip abspielen': 'Play clip',
    'Clip im Editor öffnen …': 'Open clip in editor …',
    'Im Editor öffnen …': 'Open in editor …',
    'Datei kopieren (zum Einfügen)': 'Copy file (to paste)',
    'Zur Runde springen': 'Go to the round',
    'Farming-Runde': 'Farming round',
    'Datei fehlt: {file}': 'File missing: {file}',
    '{file} kopiert – mit Strg+V z. B. in Discord einfügen.': '{file} copied – paste it with Ctrl+V, e.g. in Discord.',
    'Die Aufnahme dieser Runde gibt es nicht mehr.': 'The recording of this round is gone.',
    'ffmpeg fehlt (Paket imageio-ffmpeg) – start.bat installiert es beim nächsten Start.':
        'ffmpeg missing (package imageio-ffmpeg) – start.bat installs it on the next start.',
    'Öffnet den markierten Clip (auch Sofort-Clips von F8) im Clip-Editor: kürzen, zensieren, Ton mischen. '
    'Gespeichert wird ein neuer Clip, der alte bleibt.':
        'Opens the marked clip (F8 instant clips too) in the clip editor: trim, censor, mix the sound. '
        'It saves a new clip, the old one stays.',
    'Clip fehlt: {file}': 'Clip missing: {file}',
    'Keine Videodatei: {file}': 'Not a video file: {file}',
    'Clip gelöscht: {file}': 'Clip deleted: {file}',
    'Clip im Explorer zeigen': 'Show clip in Explorer',
    'Clip löschen': 'Delete clip',
    'Clip nicht gelöscht ({error}): {file}': 'Clip not deleted ({error}): {file}',
    'Kein Aufnahmeordner – die Clips liegen in seinem Ordner „Clips“.':
        'No recording folder – the clips are kept in its folder "Clips".',
    'Länge': 'Length',
    'Noch keine Clips – „Clip bearbeiten …“ bei einer Runde oder F8 im Spiel.':
        'No clips yet – "Edit clip …" on a round, or F8 in the game.',
    'Sofort-Clip': 'Instant clip',
    'Sofort-Clips (F8)': 'Instant clips (F8)',
    'Standbild': 'Still',
    'Standbilder': 'Stills',
    '{n} von {total} Clips': '{n} of {total} clips',
    'Spielt den markierten Clip im Standard-Player von Windows ab.':
        "Plays the marked clip in Windows' default player.",
    'Öffnet den Explorer mit dem markierten Clip.': 'Opens Explorer with the marked clip.',
    'Löscht den markierten Clip von der Platte – nach Rückfrage. Nur Dateien, die das Programm selbst angelegt hat.':
        'Deletes the marked clip from the drive – after asking. Only files the program made itself.',
    'Öffnet den Ordner „Clips“ neben den Aufnahmen im Explorer.': 'Opens the folder "Clips" beside the recordings in Explorer.',
    'Clips': 'Clips',
    'Graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein': 'Grey lines in the bars = limits (off) – drag one to switch them on',
    'mit kurzer Meldung': 'with a short notification',
    'Clip wird gespeichert …': 'Saving clip …',
    'Die letzten {n} s aus dem Puffer von OBS': "The last {n} s from OBS's buffer",
    'Clip gespeichert': 'Clip saved',
    '{n} s · im Tab Aufnahmen → Clips': '{n} s · in the tab Recordings → Clips',
    'Kein Clip': 'No clip',
    'Zeigt beim Sofort-Clip (F8) unten rechts ein kleines Hinweisfenster – „Clip wird gespeichert …“ und danach „Clip gespeichert“ bzw. warum nicht. Auch im Spiel, ohne Ton; nimmt nie den Fokus.':
        'Shows a small notification window bottom right for the instant clip (F8) – "Saving clip …" and then "Clip saved" or why not. Also in the game, without sound; never takes the focus.',
    'Grenzen oben und unten in den schwarzen Balken': 'Limits at the top and bottom of the black bars',
    'Grenzen zurücksetzen': 'Reset limits',
    'Links und rechts gleich': 'Left and right alike',
    'In jedem schwarzen Balken (links und rechts) eine Linie oben und eine unten: Karte, Systemwerte, Heute und Musik bleiben dazwischen – z. B. frei für eine FPS-Anzeige oder Benachrichtigungen. Die Karte wird bei Bedarf kleiner.':
        'A line at the top and one at the bottom of each black bar (left and right): map, system values, today and music stay between them – e.g. to keep room for an FPS counter or notifications. The map gets smaller when needed.',
    'Eine Linie ziehen bewegt die gleiche Linie im anderen Balken mit.':
        'Dragging a line moves the same line in the other bar along.',
    'Setzt alle vier Linien auf 8 % vom Rand zurück.': 'Puts all four lines back at 8 % from the edge.',
    'Dunkelgrauer Boden mit hellem Rand – gilt auch im Spiel.': 'Dark grey floor with a light edge – in the game too.',
    'Dunkelgrauer Boden – die Form der Map bleibt auf dem schwarzen Balken sichtbar. Gilt auch im Spiel.':
        "Dark grey floor – the map's shape stays visible on the black bar. In the game too.",
    'Dunkles Lila mit lila Rand, erinnert an die Originalfarbe – gilt auch im Spiel.':
        'Dark lilac with a lilac edge, close to the original colour – in the game too.',
    'Durchsichtiger Boden mit dunklem Rand – gilt auch im Spiel.': 'See-through floor with a dark edge – in the game too.',
    'Grau': 'Grey',
    'Grau mit Rand': 'Grey with edge',
    'Lila dunkel': 'Dark lilac',
    'Lila transparent': 'Lilac see-through',
    'Lila Boden, halb durchsichtig – gilt auch im Spiel.': 'Lilac floor, half see-through – in the game too.',
    # 1.8.45
    'Wichtig: In DBD unter Einstellungen → Grafik den Anzeigemodus „Fenster-Vollbild“ wählen. Im exklusiven Vollbild kann Windows kein Fenster über dem Spiel zeigen – die Karte bliebe unsichtbar.':
        'Important: in DBD under Settings → Graphics choose the display mode "Windowed Fullscreen". In exclusive fullscreen Windows cannot show a window above the game – the map would stay invisible.',
    # FSC-0025: the admin helper answers with its exit code; what each means
    'Programm und Hilfsprogramm passen nicht zusammen. Bitte Fog Scout beenden und neu starten. Die hosts-Datei ist unverändert (Code {code}).':
        'The program and its helper do not match. Please close Fog Scout and start it again. The hosts file is unchanged (code {code}).',
    'Windows verweigert den Zugriff auf die hosts-Datei (Virenschutz?). Sie ist unverändert (Code {code}).':
        'Windows denies access to the hosts file (antivirus?). It is unchanged (code {code}).',
    'Die hosts-Datei wurde nicht gefunden (Code {code}).':
        'The hosts file was not found (code {code}).',
    'Ein anderes Programm benutzt die hosts-Datei gerade. Sie ist unverändert (Code {code}).':
        'Another program is using the hosts file right now. It is unchanged (code {code}).',
    'Die Sicherungskopie der hosts-Datei ist nicht gelungen. Die hosts-Datei ist unverändert (Code {code}).':
        'The backup copy of the hosts file could not be made. The hosts file is unchanged (code {code}).',
    'Fehler vor dem Schreiben. Die hosts-Datei ist unverändert (Code {code}).':
        'Error before writing. The hosts file is unchanged (code {code}).',
    'Keine Sicherungskopie möglich: Neben der hosts-Datei liegt {name}, und das ist keine gewöhnliche Datei. Die hosts-Datei ist unverändert (Code {code}).':
        'No backup copy possible: {name} lies next to the hosts file and is not an ordinary file. The hosts file is unchanged (code {code}).',
    'Ein anderes Programm hat die hosts-Datei gerade geändert. Bitte noch einmal anwenden. Fog Scout hat nichts geschrieben (Code {code}).':
        'Another program has just changed the hosts file. Please apply again. Fog Scout has written nothing (code {code}).',
    'Das Schreiben ist abgebrochen. Die hosts-Datei kann teilweise geändert sein (Code {code}).':
        'Writing broke off. The hosts file may be partly changed (code {code}).',
    'Die hosts-Datei wurde direkt nach dem Schreiben wieder verändert, vielleicht vom Virenschutz oder einem anderen Programm (Code {code}).':
        'The hosts file was changed again right after writing, perhaps by antivirus or another program (code {code}).',
    'Die hosts-Datei wurde geschrieben, liess sich danach aber nicht prüfen (Code {code}).':
        'The hosts file was written but could not be checked afterwards (code {code}).',
    'Fehler nach Beginn des Schreibens. Der Zustand der hosts-Datei ist unklar (Code {code}).':
        'Error after writing had begun. The state of the hosts file is unclear (code {code}).',
    'Das Ende des Hilfsprogramms war nicht festzustellen. Ob die hosts-Datei geändert wurde, ist unklar.':
        'The end of the helper program could not be determined. Whether the hosts file was changed is unclear.',
    'Das Hilfsprogramm endete unerwartet (Code {code}). Ob die hosts-Datei geändert wurde, ist unklar.':
        'The helper program ended unexpectedly (code {code}). Whether the hosts file was changed is unclear.',
    'Das Hilfsprogramm arbeitet noch. Das Ergebnis erscheint hier, sobald es fertig ist.':
        'The helper program is still working. The result appears here as soon as it is done.',
    'Erlaubt bleiben: {names}.\n\nAlle anderen DBD-Serverregionen werden in der Windows-hosts-Datei gesperrt.':
        'Allowed: {names}.\n\nAll other DBD server regions are blocked in the Windows hosts file.',
    'Windows fragt gleich nach Administratorrechten.':
        'Windows will ask for administrator rights.',
    # 1.8.46
    'Aufbau der Match-Daten speichern': 'Save the structure of the match data',
    'Öffnet die Stats-Seite so, dass das Userscript einmal den Aufbau ihrer Match-Daten im Download-Ordner speichert: nur Feldnamen und Arten, keine Werte. Damit lässt sich entscheiden, welche Daten das Programm zusätzlich auswerten könnte.':
        'Opens the stats page so that the userscript saves the structure of its match data once in the download folder: field names and types only, no values. That shows which further data the program could use.',
    "Die Stats-Seite öffnet sich im Browser. Das Userscript (ab Version {n}) legt danach „{file}“ in den Download-Ordner: nur die Namen und Arten der Felder, die die Seite liefert – keine Werte, keine Namen, keine IDs. Das Programm liest diese Datei nicht; du kannst sie weitergeben, um zu entscheiden, welche Felder zusätzlich übernommen werden sollen. Ältere Userscripts: vorher auf „Skript installieren“ klicken.":
        "The stats page opens in the browser. The userscript (version {n} or newer) then puts \"{file}\" into the download folder: only the names and kinds of the fields the page sends – no values, no names, no IDs. The program does not read this file; you can pass it on to decide which further fields should be taken. Older userscripts: click \"Install script\" first.",
    'Gegner': 'Opponents',
    'Charakter': 'Character',
    'Begegnungen': 'Encounters',
    'Geopfert': 'Sacrificed',
    'Getötet': 'Killed',
    'Aufgegeben': 'Abandoned',
    'Laut Stats-Seite: als Killer die Survivor gegen dich und wie ihr Match endete, als Survivor der Killer und wie dein Match endete. „Getötet“ = vom Killer direkt getötet (z. B. Mori), „Aufgegeben“ schliesst verlassene Matches ein. „Ø Kills ohne Aufgaben“ zählt nur Matches, in denen kein Survivor aufgab oder ging. „Farming“ = Begegnungen in Farming-Runden, die „Begegnungen“ nicht zählen.':
        'From the stats page: as killer the survivors against you and how their match ended, as survivor the killer and how your match ended. "Killed" = killed by the killer directly (e.g. a mori), "Abandoned" includes matches left. "Clean Ø kills" counts only matches in which no survivor abandoned or left. "Farming" = encounters in farming rounds, which "Encounters" leave out.',
    'Noch keine Runden mit Daten der Stats-Seite in dieser Auswahl.': 'No rounds with stats-page data in this selection yet.',
    'Schnellste 4K': 'Fastest 4K',
    '{n} von {total} Runden': '{n} of {total} rounds',
    '{n} Survivor': '{n} survivors',
    'Ø Kills ohne Aufgaben': 'Clean Ø kills',
    # 1.8.47
    'OBS mit DBD starten, falls es noch nicht läuft': 'Start OBS with DBD if it is not running yet',
    'OBS wurde gestartet, ist aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS was started but cannot be reached – in OBS under Tools → WebSocket Server Settings enable the server and check port/password. ({error})',
    'OBS nicht gefunden – bitte OBS selbst starten (gesucht unter Programme\\obs-studio).':
        'OBS not found – please start OBS yourself (looked in Program Files\\obs-studio).',
    'OBS bitte selbst starten – Fog Scout läuft als Administrator und startet OBS nicht mit diesen Rechten.':
        'Please start OBS yourself – Fog Scout runs as administrator and does not start OBS with these rights.',
    'OBS konnte nicht gestartet werden: {error}': 'OBS could not be started: {error}',
    'OBS wird gestartet …': 'Starting OBS …',
    'OBS ist offen, aber nicht erreichbar – in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})':
        'OBS is open but cannot be reached – in OBS under Tools → WebSocket Server Settings enable the server and check port/password. ({error})',
    # 1.8.48
    'Builds': 'Builds',
    'Build (4 Perks)': 'Build (4 perks)',
    'Perk': 'Perk',
    'Add-on': 'Add-on',
    'Opfergabe': 'Offering',
    'Kraft/Item': 'Power/item',
    'ohne': 'without',
    'Ergebnis: als Killer Ø Kills, als Survivor Anteil entkommen – daneben dasselbe in deinen Runden ohne diesen Eintrag. Builds und Perk-Paare ab {n} Runden. Embleme: 0 (keins) bis 4 (Iri), voll = {max} Punkte.':
        'Result: as killer Ø kills, as survivor the share escaped – next to it the same in your rounds without this entry. Builds and perk pairs from {n} rounds. Emblems: 0 (none) to 4 (iri), full = {max} points.',
    'Event-Modus': 'Event mode',
    'keins': 'none',
    'Bronze': 'Bronze',
    'Silber': 'Silver',
    'Gold': 'Gold',
    'Iri': 'Iri',
    'Emblem': 'Emblem',
    'Ø Stufe': 'Ø tier',
    'Punktekategorie': 'Score category',
    'Ø Punkte': 'Ø points',
    'voll': 'full',
    'Killer-Wertung: {list}': 'Killer rating: {list}',
    "Noch keine Matches mit Loadout in dieser Auswahl – die Stats-Seite liefert es ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "No matches with a loadout in this selection yet – the stats page sends it from userscript version 3 (Settings → Match data → Official match data → \"Install script\").",
    # 1.8.49
    'Alle Modi': 'All modes',
    # 1.8.73: farming partners by character (right click in "Gegner")
    '„{name}“ nicht mehr als Farming-Gegner': '"{name}" no longer a farming partner',
    '„{name}“ als Farming-Gegner (Runden mit diesem Charakter zählen als Farming)':
        '"{name}" as farming partner (rounds with this character count as farming)',
    '„{name}“ gilt jetzt als Farming-Gegner – {n} Runden zählen als Farming (auch ältere; Aufnahmen bleiben, wo sie '
    'sind).':
        '"{name}" now counts as a farming partner – {n} rounds count as farming (older ones too; recordings stay '
        'where they are).',
    '„{name}“ gilt nicht mehr als Farming-Gegner.': '"{name}" no longer counts as a farming partner.',
    # 1.8.76: the statistics' groups
    'Gegner & Builds': 'Opponents & builds',
    'Maps, Server & PC': 'Maps, servers & PC',
    'Bloodpoints & Farming': 'Bloodpoints & farming',
    # 1.11.14: GUI pass
    'Aufnahme markieren: abspielen, Clip schneiden, behalten, löschen – oder Rechtsklick.':
        'Mark a recording: play, cut a clip, keep, delete – or right-click.',
    'Clip markieren: abspielen, im Editor öffnen, löschen – oder Rechtsklick.':
        'Mark a clip: play, open in the editor, delete – or right-click.',
    'Filter{count}': 'Filters{count}',
    'Filter zurücksetzen': 'Reset filters',
    'Alle Filter der Statistik zurück auf „alle“ – Zeitraum, Rolle, Region, Killer, Map, Modus und „Farming ausblenden“.':
        'Every filter of the statistics back to "all" – period, role, region, killer, map, mode and "Hide farming".',
    'Region, Killer, Map, Modus und „Farming ausblenden“ ein- oder ausklappen. Die Zahl sagt, wie viele davon gerade filtern.':
        'Show or hide region, killer, map, mode and "Hide farming". The number says how many of them filter right now.',
    'Noch keine Runden gespeichert': 'No rounds saved yet',
    'Eine Runde zählt vom Map-Banner bis zum Rundenende (ab 1 Minute) und erscheint hier von selbst. Kills, Escapes und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.':
        'A round counts from the map banner to the end of the round (from 1 minute) and shows up here by itself. '
        'Kills, escapes and bloodpoints come from the stats page – set up the match data once for that.',
    'Noch keine Aufnahmen – OBS nimmt ab dem nächsten Map-Banner auf. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        'No recordings yet – OBS records from the next map banner on. Rounds show up here, clips (F8 or from the '
        'editor) on the "Clips" tab.',
    'Runden pro Tag – letzte {n} Tage': 'Rounds per day – last {n} days',
    '{when}: {n} Runden ({k} Killer, {s} Survivor)': '{when}: {n} rounds ({k} killer, {s} survivor)',
    # 1.12: the editing tools (clip editor, picture editor, screenshots)
    '1 s ab Abspielkopf':
        '1 s from the playhead',
    '10 s ab Abspielkopf':
        '10 s from the playhead',
    '100 % = unverändert.':
        '100 % = unchanged.',
    '3 s ab Abspielkopf':
        '3 s from the playhead',
    '5 s ab Abspielkopf':
        '5 s from the playhead',
    '9:16 (Hochformat)':
        '9:16 (portrait)',
    'Alle Bilder':
        'All pictures',
    'Alle Zeichnungen entfernen':
        'Remove all drawings',
    'Alles zurücksetzen':
        'Reset everything',
    'Anderen Ordner …':
        'Other folder …',
    'Aufgenommen (F12)':
        'Taken (F12)',
    'Ausschnitt':
        'Crop',
    'Ausschnitt {w}×{h}':
        'crop {w}×{h}',
    'Bearbeitet':
        'Edited',
    'Bearbeitete Bilder öffnen':
        'Open edited pictures',
    'Bild bearbeiten – {name}':
        'Edit picture – {name}',
    'Bild bearbeiten …':
        'Edit picture …',
    'Bild gespeichert: {file}':
        'Picture saved: {file}',
    'Bild im Explorer zeigen':
        'Show picture in Explorer',
    'Bild nicht gespeichert: {error}':
        'Picture not saved: {error}',
    'Speichert …':
        'Saving …',
    'Bild nicht lesbar: {error}':
        'Picture not readable: {error}',
    'Bild speichern':
        'Save picture',
    'Der Clip beginnt aus Schwarz und mit leisem Ton.':
        'The clip starts from black with the sound rising.',
    'Der Clip endet in Schwarz, der Ton wird leiser.':
        'The clip ends in black, the sound fades out.',
    'Dick':
        'Thick',
    'Dünn':
        'Thin',
    'Eigener Ordner':
        'Own folder',
    'Eigener Ordner nicht gefunden: {path}':
        'Own folder not found: {path}',
    'Am Anfang einblenden':
        'Fade in',
    'Am Ende ausblenden':
        'Fade out',
    'Entfernt den markierten Kasten (Entf).':
        'Removes the marked box (Del).',
    'Entfernt die markierte Zeichnung (Entf).':
        'Removes the marked drawing (Del).',
    'Farbe':
        'Colour',
    'Farbe zurücksetzen':
        'Reset colour',
    'Frei':
        'Free',
    'Freihand':
        'Freehand',
    'GIF (ohne Ton, für Chats)':
        'GIF (no sound, for chats)',
    'GIF {h}p, {fps} Bilder/s, ohne Ton':
        'GIF {h}p, {fps} frames/s, no sound',
    'Helligkeit':
        'Brightness',
    'Helligkeit, Kontrast und Sättigung auf 100 %.':
        'Brightness, contrast and saturation back to 100 %.',
    'Höhe des GIFs – kleiner = kleinere Datei (Discord, Chats).':
        'Height of the GIF – smaller = smaller file (Discord, chats).',
    'Im Bild einen Bereich aufziehen, der unkenntlich wird – Namen, Chat, Freundesliste. Kästen lassen sich verschieben und am Rand grösser oder kleiner ziehen.':
        'Drag an area in the picture that is made unreadable – names, chat, friends list. Boxes can be moved and resized by dragging a border.',
    'Im Bild ziehen (Text: klicken). Eine Zeichnung anklicken markiert sie, ziehen verschiebt sie, am gestrichelten Rand ziehen ändert die Grösse, Entf löscht sie.':
        'Drag in the picture (text: click). Click a drawing to mark it, drag to move it, drag its dashed border to resize it, Del removes it.',
    'Immer':
        'Always',
    'In Zwischenablage':
        'To clipboard',
    'In die Zwischenablage kopiert – in Discord mit Strg+V einfügen.':
        'Copied to the clipboard – paste it in Discord with Ctrl+V.',
    'Ohne schwarze Ränder':
        'No black borders',
    'Die Aufnahme hat schwarze Ränder: „Ohne schwarze Ränder“ speichert nur das Spielbild, „Kein Ausschnitt“ das ganze Bild.':
        'The recording has black borders: "No black borders" saves only the game picture, "No crop" the whole picture.',
    'Kein Ausschnitt':
        'No crop',
    'Kein Screenshot-Ordner von Steam für DBD gefunden – noch kein F12-Screenshot, oder Steam speichert woanders („Anderen Ordner …“).':
        'No Steam screenshot folder for DBD found – no F12 screenshot yet, or Steam saves elsewhere ("Other folder …").',
    'Kontrast':
        'Contrast',
    'Kopiert das bearbeitete Bild – in Discord mit Strg+V einfügen (Strg+C).':
        'Copies the edited picture – paste it in Discord with Ctrl+V (Ctrl+C).',
    'Kreis':
        'Ellipse',
    'Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg 1 Bild · I/O Start/Ende · A Abschnitt · M Marke · Pos1/Ende Anfang/Schluss · Entf Kasten/Zeichnung weg · Esc schliessen':
        'Space play · ←/→ 1 s · Shift 5 s · Ctrl 1 frame · I/O start/end · A part · M mark · Home/End beginning/end · Del removes box/drawing · Esc close',
    'Letzten Schritt zurücknehmen (Strg+Z).':
        'Undo the last step (Ctrl+Z).',
    'Linie':
        'Line',
    'Links und rechts tauschen.':
        'Swap left and right.',
    'Mittel':
        'Medium',
    'Oben und unten tauschen.':
        'Swap top and bottom.',
    'Ordner mit deinen Screenshots':
        'Folder with your screenshots',
    'Ordner nicht anlegbar: {error}':
        'Cannot create the folder: {error}',
    'PNG: verlustfrei · JPG: kleinere Datei.':
        'PNG: lossless · JPG: smaller file.',
    'Pfeil':
        'Arrow',
    'Rahmen':
        'Box',
    'Rahmen bearbeiten':
        'Edit frame',
    'Rahmen im Bild ziehen, verschieben, an den Ecken ändern.':
        'Drag the frame in the picture, move it, change it at the corners.',
    'Rahmen in der Vorschau verschieben oder an den Ecken grösser/kleiner ziehen. Nochmal drücken beendet das Werkzeug.':
        'Move the frame in the preview or drag its corners larger/smaller. Press again to end the tool.',
    'Schneidet einen Bereich aus dem Bild – 9:16 für YouTube Shorts und TikTok, 1:1 für Instagram. Den Rahmen in der Vorschau verschieben und an den Ecken ziehen.':
        'Cuts an area out of the picture – 9:16 for YouTube Shorts and TikTok, 1:1 for Instagram. Move the frame in the preview and drag its corners.',
    'Screenshots':
        'Screenshots',
    'Sehr dick':
        'Very thick',
    'Seitenverhältnis des Ausschnitts; den Rahmen im Bild verschieben und an den Ecken ziehen.':
        'Aspect ratio of the crop; move the frame in the picture and drag its corners.',
    'Speichert eine bearbeitete Kopie in Fog Scouts Ordner – das Original (z. B. im Screenshot-Ordner von Steam) bleibt unverändert (Strg+S).':
        "Saves an edited copy in Fog Scout's folder – the original (e.g. in Steam's screenshot folder) stays as it is (Ctrl+S).",
    'Steam (F12)':
        'Steam (F12)',
    'Steam-Ordner verwenden':
        "Use Steam's folder",
    'Strg+Z rückgängig · Strg+Y wiederholen · Strg+C kopieren · Strg+S speichern · Entf Markiertes löschen · Esc schliessen':
        'Ctrl+Z undo · Ctrl+Y redo · Ctrl+C copy · Ctrl+S save · Del removes the marked one · Esc close',
    'Strichstärke bzw. Textgrösse.':
        'Line width or text size.',
    'Sättigung':
        'Saturation',
    'Tempo':
        'Tempo',
    'Text':
        'Text',
    'Text für das Text-Werkzeug':
        'Text for the text tool',
    'Um 90° gegen den Uhrzeigersinn drehen.':
        'Turn 90° anticlockwise.',
    'Um 90° im Uhrzeigersinn drehen.':
        'Turn 90° clockwise.',
    'Verwirft alle Änderungen – das Original bleibt ohnehin unverändert.':
        'Drops all changes – the original stays as it is anyway.',
    'Wie der Bereich unkenntlich wird.':
        'How the area is made unreadable.',
    'Wie lange die Zeichnung im Clip zu sehen ist – ab der Stelle des Abspielkopfs. Gilt für neue und für die markierte Zeichnung.':
        'How long the drawing shows in the clip – from the playhead on. For new drawings and the marked one.',
    'Zeichnen':
        'Draw',
    'Zeichnung entfernen':
        'Remove drawing',
    'Zeigt das zuletzt gespeicherte Bild im Explorer.':
        'Shows the picture saved last in Explorer.',
    'Zurückgenommenen Schritt wiederholen (Strg+Y).':
        'Redo the undone step (Ctrl+Y).',
    'Zuschneiden':
        'Crop',
    'neu kodiert (wie „Genau“)':
        're-encoded (like "Exact")',
    'normal':
        'normal',
    '{n} Abschnitt(e), {length} s':
        '{n} part(s), {length} s',
    '{w} × {h} Pixel · Original bleibt unverändert':
        '{w} × {h} pixels · the original stays as it is',
    '↶ Rückgängig':
        '↶ Undo',
    '↷ Wiederholen':
        '↷ Redo',
    '⇅ Kippen':
        '⇅ Flip',
    '⇆ Spiegeln':
        '⇆ Mirror',
    '⟲ Links drehen':
        '⟲ Turn left',
    '⟳ Rechts drehen':
        '⟳ Turn right',
    'Öffnet das markierte Bild im Bild-Editor: zuschneiden, drehen, Pfeile und Text, zensieren, Farbe – gespeichert wird eine Kopie, das Original bleibt.':
        'Opens the marked picture in the picture editor: crop, turn, arrows and text, censor, colour – a copy is saved, the original stays.',
    'Zeigt die Bilddatei im Explorer.':
        'Shows the picture file in Explorer.',
    'Öffnet den Ordner mit den bearbeiteten Bildern (Screenshots neben den Aufnahmen bzw. Bilder/Fog Scout).':
        'Opens the folder with the edited pictures (Screenshots next to the recordings, or Pictures/Fog Scout).',
    'Bilder aus einem eigenen Ordner zeigen – z. B. wenn Steam die Screenshots unkomprimiert in einen anderen Ordner speichert.':
        'Show pictures from a folder of your own – e.g. when Steam saves uncompressed screenshots to another folder.',
    'Wieder die Screenshots aus Steams Ordner für DBD zeigen (F12 im Spiel).':
        "Show the screenshots from Steam's DBD folder again (F12 in the game).",
    'Bild anklicken: bearbeiten (zuschneiden, zeichnen, zensieren), im Explorer zeigen – Doppelklick öffnet den Editor.':
        'Click a picture: edit it (crop, draw, censor), show it in Explorer – a double click opens the editor.',
    'F12 im Spiel ist Steams Screenshot-Taste; das Programm liest Steams Ordner nur. Bearbeitete Bilder sind Kopien im Ordner „Screenshots“ neben den Aufnahmen.':
        'F12 in the game is Steam\'s screenshot key; the program only reads Steam\'s folder. Edited pictures are copies in the folder "Screenshots" next to the recordings.',
    '1 Bild':
        '1 picture',
    '{n} Bilder':
        '{n} pictures',
    '★ behalten (nie aufgeräumt) · ⚑ Marken (F8 in der Runde) · ▶ auf YouTube · Rechtsklick auf die Spaltenköpfe: Spalten ein-/ausblenden':
        '★ kept (never cleaned up) · ⚑ marks (F8 in the round) · ▶ on YouTube · right-click the headings: show/hide columns',
    'Clips aus dem Editor, Sofort-Clips (F8) und Standbilder, mit ihrer Runde · ▶ auf YouTube · gelöscht werden nur Dateien, die das Programm selbst angelegt hat':
        'Clips from the editor, instant clips (F8) and stills, with their round · ▶ on YouTube · only files the program made itself are deleted',
    'Status':
        'Status',
    'Schnell (ohne Neukodieren)':
        'Fast (no re-encoding)',
    'Genau (neu kodiert)':
        'Exact (re-encoded)',
    'Für Discord (Zielgrösse)':
        'For Discord (target size)',
    'GIF (ohne Ton)':
        'GIF (no sound)',
    'Ein GIF ist höchstens {limit} s lang, dieser Clip {seconds} s – kürzer schneiden oder als Video speichern.':
        'A GIF is at most {limit} s long, this clip {seconds} s – cut it shorter or save it as a video.',
    'eine Aufnahme wurde inzwischen ersetzt': 'a recording has been replaced meanwhile',
    'beim Beenden abgebrochen':
        'stopped when the program quit',
    'Update gesperrt: ein Clip wird noch gespeichert. Danach noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Update locked: a clip is still being saved. Click “Update and restart” again afterwards.',

    # ------------------------------------------------------------------ 1.15: recording card, hotkeys, export encoders
    '(gerade {n})': '(now {n})',
    'Aufnahme gestartet': 'Recording started',
    'Aufnahme läuft weiter': 'Recording resumed',
    'Aufnahme läuft weiter.': 'Recording resumed.',
    'Aufnahme pausieren/weiter': 'Pause/resume recording',
    'Aufnahme pausiert': 'Recording paused',
    'Aufnahme pausiert.': 'Recording paused.',
    'Aufnahme starten': 'Start recording',
    'Aufnahme starten/stoppen': 'Start/stop recording',
    'Aufnahme stoppen': 'Stop recording',
    'Aufnahme von Hand gestartet.': 'Recording started by hand.',
    'Aufnahme wird beendet …': 'Stopping the recording …',
    'Aufnahme-Laufwerk fast voll – Aufnahme beendet': 'Recording drive almost full – recording stopped',
    'Aufnahme-Laufwerk fast voll – nichts gestartet': 'Recording drive almost full – nothing started',
    'Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet': 'Recording drive not connected – nothing started',
    'Aufnahmen sind aus.': 'Recordings are off.',
    'Ausgewogen': 'Balanced',
    'Automatisch': 'Automatic',
    'Bereit': 'Ready',
    'Bildhöhe des Clips – kleiner als die Aufnahme verkleinert, nie vergrössert.':
        'Picture height of the clip – smaller than the recording scales it down, never up.',
    'CPU (x264/x265)': 'CPU (x264/x265)',
    'Clip speichern (F8)': 'Save clip (F8)',
    "Der Sofort-Clip (F8) ist auf {clip} s eingestellt, OBS' Wiederholungspuffer hält nur {buf} s – in OBS: Einstellungen → Ausgabe → Wiederholungspuffer → Maximale Wiederholungszeit.":
        "The instant clip (F8) is set to {clip} s, but OBS's replay buffer only holds {buf} s – in OBS: Settings → Output → Replay Buffer → Maximum Replay Time.",
    'Die Datei erscheint im Tab Aufnahmen': 'The file appears on the Recordings tab',
    'Es läuft schon eine Aufnahme': 'A recording is already running',
    'H.264 spielt überall; HEVC (H.265) ist bei gleicher Qualität etwa ein Drittel kleiner, braucht aber einen neueren Player.':
        'H.264 plays everywhere; HEVC (H.265) is about a third smaller at the same quality but needs a newer player.',
    'Hoch': 'High',
    'Kein Aufnahmeordner gewählt – Einstellungen → Aufnahmen.': 'No recording folder chosen – Settings → Recordings.',
    'Keine Aufnahme': 'No recording',
    'Keine Aufnahme läuft': 'No recording is running',
    'Keine Aufnahme läuft.': 'No recording is running.',
    'Kodiere {file} … ({how}, dauert etwas)': 'Encoding {file} … ({how}, takes a moment)',
    'Kodierung': 'Encoding',
    'Marke setzen': 'Set mark',
    'Nimmt auf': 'Recording',
    'Nimmt auf (von Hand gestartet)': 'Recording (started by hand)',
    'Nimmt die Runde in der laufenden Aufnahme auf': 'Recording the round within the running recording',
    'OBS lässt Bilder aus ({n} von {total}, Kodierer überlastet) – in OBS Voreinstellung oder Auflösung senken.':
        'OBS is skipping frames ({n} of {total}, encoder overloaded) – lower the preset or resolution in OBS.',
    'OBS nicht erreichbar': 'OBS not reachable',
    'OBS starten, WebSocket-Server einschalten, Port/Passwort prüfen (Einstellungen → Verbindungen → OBS → Verbindung testen). {why}':
        'Start OBS, enable its WebSocket server, check port/password (Settings → Connections → OBS → Test connection). {why}',
    'OBS verpasst Bilder beim Rendern ({n} von {total}, Grafikkarte ausgelastet).':
        'OBS is missing frames while rendering ({n} of {total}, graphics card busy).',
    'Pause': 'Pause',
    'Pausiert': 'Paused',
    'Schnell': 'Fast',
    'Schnell: kleiner und schneller, sichtbar weicher. Ausgewogen: wie bisher. Hoch: grösser, nahe am Original.':
        'Fast: smaller and quicker, visibly softer. Balanced: as before. High: larger, close to the original.',
    'Stoppen mit demselben Hotkey oder im Tab Aufnahmen': 'Stop with the same hotkey or on the Recordings tab',
    'Warte auf OBS …': 'Waiting for OBS …',
    'Wie aufgenommen': 'As recorded',
    'Wiederholungspuffer aus': 'Replay buffer off',
    'Wiederholungspuffer in OBS nicht aktiviert': 'Replay buffer not enabled in OBS',
    'Womit der Clip kodiert wird: die Grafikkarte (NVENC, AMF, Quick Sync – nur, wenn ffmpeg sie hier wirklich ansprechen kann) belastet den Prozessor kaum; „Automatisch“ nimmt die erste, die geht.':
        'What encodes the clip: the graphics card (NVENC, AMF, Quick Sync – only when ffmpeg can really use it here) hardly loads the processor; “Automatic” takes the first one that works.',
    'letzter Clip {file} (vor {age})': 'last clip {file} ({age} ago)',
    'Fortsetzen': 'Resume',
    'von Hand gestartet': 'started by hand',
    'von OBS selbst gestartet': 'started in OBS itself',
    'Beendet die laufende Aufnahme jetzt (bei einer Runde ohne Nachlauf) und legt sie in den Aufnahmeordner.':
        'Stops the running recording now (a round without its tail) and files it in the recording folder.',
    'Hält die laufende Aufnahme an; „Fortsetzen“ setzt sie in derselben Datei fort. Marken bleiben an ihrer Stelle.':
        'Pauses the running recording; “Resume” continues it in the same file. Marks keep their place.',
    'Merkt diesen Moment in der laufenden Aufnahme (⚑) – der Clip-Editor springt später dorthin. Ohne Sofort-Clip.':
        'Notes this moment in the running recording (⚑) – the clip editor jumps there later. Without an instant clip.',
    'Setzt die pausierte Aufnahme fort.': 'Continues the paused recording.',
    'Startet jetzt eine Aufnahme von Hand – auch ausserhalb einer Runde. Sie läuft, bis du sie stoppst oder DBD beendet wird; ein Map-Banner benennt sie. Hotkey einstellbar.':
        'Starts a recording by hand now – outside a round too. It runs until you stop it or DBD closes; a map banner names it. Hotkey configurable.',
    'Wie F8: speichert die letzten Sekunden als Sofort-Clip (Länge unter Einstellungen → Aufnahmen) und setzt eine Marke, falls eine Aufnahme läuft.':
        'Like F8: saves the last seconds as an instant clip (length under Settings → Recordings) and sets a mark if a recording is running.',

    # 1.16: the editor window (qt_editor, qt_timeline, qt_library, medialib)
    "1 Eintrag": "1 entry",
    "{n} Einträge": "{n} entries",
    "5 Sekunden vor (Shift+→).": "5 seconds forward (Shift+→).",
    "5 Sekunden zurück (Shift+←).": "5 seconds back (Shift+←).",
    "Auf der Zeitleiste öffnen": "Open on the timeline",
    "Aufnahme {start} – {end} · auf der Zeitleiste ab {at} · {length} s": "Recording {start} – {end} · on the timeline from {at} · {length} s",
    "Bibliothek": "Library",
    "Bibliothek ein-/ausblenden.": "Show/hide the library.",
    "Clip entfernt – die Aufnahme bleibt, wie sie ist.": "Clip removed – the recording stays as it is.",
    "Clip geteilt – jetzt {n} Clips.": "Clip split – {n} clips now.",
    "Clip {n} von {total}": "Clip {n} of {total}",
    "Den ganzen Schnitt einpassen (Strg+0).": "Fit the whole cut (Ctrl+0).",
    "Der Clip unter dem Abspielkopf beginnt hier (Taste I).": "The clip under the playhead starts here (key I).",
    "Der Clip unter dem Abspielkopf endet hier (Taste O).": "The clip under the playhead ends here (key O).",
    "Diese Aufnahme ist schon auf der Zeitleiste.": "This recording is on the timeline already.",
    "Ein Bild vor (Strg+→); → eine Sekunde.": "One frame forward (Ctrl+→); → one second.",
    "Ein Bild zurück (Strg+←); ← eine Sekunde.": "One frame back (Ctrl+←); ← one second.",
    "Entfernt den markierten Clip von der Zeitleiste (Entf) – die Aufnahme bleibt.": "Removes the marked clip from the timeline (Del) – the recording stays.",
    "Exportieren": "Export",
    "Fog Scout · Editor": "Fog Scout · Editor",
    "Hier lässt sich nichts teilen – der Abspielkopf steht auf einer Clip-Grenze.": "Nothing to split here – the playhead sits on a clip edge.",
    "Hier teilen": "Split here",
    "Inspector ein-/ausblenden.": "Show/hide the inspector.",
    "Keine Aufnahmen – OBS-Aufnahmen und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.": "No recordings – OBS recordings and clips appear here, “Import” brings in another video file.",
    "Keine Clips auf der Zeitleiste.": "No clips on the timeline.",
    "Kürzeste zuerst": "Shortest first",
    "Lautstärke der Vorschau (nicht des Clips).": "Volume of the preview (not of the clip).",
    "? alle Tastenkürzel · Leertaste Abspielen · ←/→ 1 s · Shift 5 s · Strg oder ,/. 1 Bild · ↑/↓ Schnitt · I/O Clip beginnt/endet hier · S Teilen · Entf Löschen · Strg+Z/Y Rückgängig/Wiederholen · F Vollbild · Strg+S Projekt · Strg+E Export":
        "? all shortcuts · Space play · ←/→ 1 s · Shift 5 s · Ctrl or ,/. 1 frame · ↑/↓ cut · I/O clip starts/ends here · S split · Del delete · Ctrl+Z/Y undo/redo · F full screen · Ctrl+S project · Ctrl+E export",
    "Längste zuerst": "Longest first",
    "Löschen": "Delete",
    "Name A–Z": "Name A–Z",
    "Name des Projekts – auch der Name des exportierten Clips.": "Name of the project – also the name of the exported clip.",
    "Neueste zuerst": "Newest first",
    "Pause (Leertaste)": "Pause (Space)",
    "Projekt": "Project",
    "Projekt geladen: {name}": "Project loaded: {name}",
    "Projekt gespeichert: {file}": "Project saved: {file}",
    "Rückgängig (Strg+Z).": "Undo (Ctrl+Z).",
    "Rückgängig.": "Undone.",
    "Sichtbar": "Visible",
    "Sortierung der Bibliothek.": "Order of the library.",
    "Spielt den ganzen Schnitt von vorn ab und springt danach zurück.": "Plays the whole cut from the start and jumps back afterwards.",
    "Standbild am Abspielkopf als PNG neben den Clips speichern.": "Save a still at the playhead as PNG next to the clips.",
    "Stärke": "Weight",
    "Teilen": "Split",
    "Teilt den Clip unter dem Abspielkopf in zwei (Taste S).": "Splits the clip under the playhead in two (key S).",
    "Ton der Vorschau an/aus (Windows).": "Preview sound on/off (Windows).",
    "Videodatei importieren": "Import video file",
    "Videodatei importieren – sie erscheint in der Bibliothek und lässt sich wie eine Aufnahme öffnen.": "Import a video file – it appears in the library and opens like a recording.",
    "Videos": "Videos",
    "Vollbild – nur die Vorschau (F, Esc beendet).": "Full screen – the viewer only (F, Esc ends it).",
    "Wiederholen (Strg+Y).": "Redo (Ctrl+Y).",
    "Wiederholt.": "Redone.",
    "Zeitleiste": "Timeline",
    "Zeitleiste ein-/ausblenden.": "Show/hide the timeline.",
    "Zeitleiste einpassen": "Fit timeline",
    "Zeitleiste herauszoomen (−, Strg+Mausrad).": "Zoom the timeline out (−, Ctrl+wheel).",
    "Zeitleiste hineinzoomen (+, Strg+Mausrad).": "Zoom the timeline in (+, Ctrl+wheel).",
    "Zeitlupe oder Zeitraffer für den markierten Clip. Der Ton läuft mit.": "Slow motion or fast forward for the marked clip. The sound follows.",
    "Zum Anfang (Pos1).": "To the start (Home).",
    "Zum Ende (Ende).": "To the end (End).",
    "{at} liegt in keinem Clip der Zeitleiste.": "{at} lies in no clip of the timeline.",
    "{n} Clip(s) · {length} s": "{n} clip(s) · {length} s",
    "Älteste zuerst": "Oldest first",
    "Öffnen aus der Bibliothek ist hier nicht verfügbar.": "Opening from the library is not available here.",
    # 1.16.1: audit
    "Fehler in {step} – siehe Log.": "Error in {step} – see the log.",
    # 1.17
    "Strg+{n}": "Ctrl+{n}",
    # 1.17.1
    "Tastenkürzel": "Keyboard shortcuts",
    "Schliessen (? oder Esc)": "Close (? or Esc)",
    "Wiedergabe": "Playback",
    "Werkzeuge": "Tools",
    "Leertaste": "Space",
    "Abspielen / Anhalten": "Play / pause",
    "1 Sekunde zurück / vor": "1 second back / on",
    "Shift+← / →": "Shift+← / →",
    "5 Sekunden zurück / vor": "5 seconds back / on",
    "Strg+← / →  ·  , / .": "Ctrl+← / →  ·  , / .",
    "1 Bild zurück / vor": "1 frame back / on",
    "Pos1 / Ende": "Home / End",
    "Zum Anfang / zum Schluss": "To the start / to the end",
    "Zur nächsten Marke": "To the next mark",
    "Untertitel {a}–{b}.": "Subtitle {a}–{b}.",
    "{file} wartet – {n} Export(e) davor.": "{file} is waiting – {n} export(s) before it.",
    "Kodiere {file} …": "Encoding {file} …",
    "Titel & Vorschaubild": "Title & thumbnail",
    "{ki} fragt: {question}": "{ki} asks: {question}",
    "Deine Antwort …": "Your answer …",
    "Name der Vorlage": "Template name",
    "Als Vorlage speichern": "Save as template",
    "Merkt sich die eben übernommenen Schritte (ohne Zensurkästen) als Vorlage – Zeiten vom Anfang bzw. vom Ende aus, damit sie auch bei anderen Längen passen.":
        "Keeps the steps you just took (without censor boxes) as a template – times from the start or from the end, so "
        "they also fit other lengths.",
    "Schlägt die Schritte der Vorlage für diesen Schnitt vor – ohne {ki}, kostenlos; erst „Übernehmen“ ändert den Schnitt.":
        "Proposes the template's steps for this cut – without {ki}, free; only \"Apply\" changes the cut.",
    "Vorlage löschen": "Delete template",
    "Entfernt die gewählte Vorlage.": "Removes the chosen template.",
    "Bitte einen Namen für die Vorlage eingeben.": "Please enter a name for the template.",
    "Nichts, was als Vorlage taugt (Zensurkästen gehören nicht dazu).":
        "Nothing that works as a template (censor boxes are not part of one).",
    "Vorlage „{name}“ gespeichert.": "Template \"{name}\" saved.",
    "Vorlage „{name}“": "Template \"{name}\"",
    "Vorlage „{name}“ gelöscht.": "Template \"{name}\" deleted.",
    "Schickt dieselben acht Standbilder wie „Export prüfen“ an {ki}; {ki} wählt das beste Vorschaubild und schlägt einen Titel vor. Den Titel übernimmst du selbst, das Vorschaubild wird nur als Bild in „Clips“ gespeichert – nichts wird hochgeladen.": "Sends the same eight stills as \"Check the export\" to {ki}; {ki} picks the best thumbnail and proposes a title. You take the title yourself, the thumbnail is only saved as a picture in \"Clips\" – nothing is uploaded.",
    "{ki} sucht unter {n} Standbildern ein Vorschaubild …": "{ki} is picking a thumbnail among {n} stills …",
    "Als Short-Titel: „{title}“": "As the short's title: \"{title}\"",
    "Übernimmt den Titel als Titel des Shorts (ein Schritt zum Rückgängigmachen). Für YouTube kopierst du ihn selbst.": "Takes the title as the short's title (one undo step). For YouTube you copy it yourself.",
    "Vorschaubild bei {at} speichern": "Save the thumbnail at {at}",
    "Speichert dieses Standbild in voller Grösse als PNG in „Clips“ – zensiert wie im Export, mit dem Titel. Hochgeladen wird nichts.": "Saves this still in full size as a PNG in \"Clips\" – censored as in the export, with the title. Nothing is uploaded.",
    "Short-Titel übernommen.": "Short title taken.",
    "Vorschaubild": "Thumbnail",
    "Export prüfen": "Check the export",
    "Schickt acht Standbilder des fertigen Schnitts (Bildausschnitt wie im Export, bereits zensierte Bereiche zensiert) an {ki}; {ki} meldet noch lesbare Namen oder Chat und anderes, das so nicht geteilt werden sollte. Ein Klick auf einen Fund springt hin und schlägt einen Zensurkasten vor.": "Sends eight stills of the finished cut (cropped as in the export, censored areas censored) to {ki}; {ki} reports names or chat still readable and anything else that should not be shared like this. A click on a finding jumps there and suggests a censor box.",
    "{ki} prüft {n} Standbilder des fertigen Schnitts …": "{ki} is checking {n} stills of the finished cut …",
    '{n} von {m} Standbildern geprüft.':
        '{n} of {m} stills checked.',
    "{ki} hat nichts gefunden, das so nicht geteilt werden sollte.": "{ki} found nothing that should not be shared like this.",
    "Springt hin und schlägt einen Zensurkasten für diese Stelle vor.": "Jumps there and suggests a censor box for this spot.",
    "Springt hin.": "Jumps there.",
    "Vorschlag bei {at} – „Übernehmen“ verdeckt die Stelle.": "Suggestion at {at} – \"Apply\" hides the spot.",
    "Name lesbar": "Name readable",
    "Chat lesbar": "Chat readable",
    "Auffällig": "Stands out",
    "Text finden": "Find text",
    "Sucht auf dem Bild am Abspielkopf nach Text (Namen, Chat) – auf diesem PC, nichts wird gesendet. Die Fundstellen erscheinen nummeriert.": "Looks for text (names, chat) in the picture at the playhead – on this PC, nothing is sent. The finds appear numbered.",
    "Vorschläge übernehmen": "Take the suggestions",
    "Macht aus den nummerierten Fundstellen Zensurkästen (ein Schritt zum Rückgängigmachen).": "Turns the numbered finds into censor boxes (one undo step).",
    "Vorschläge verwerfen": "Drop the suggestions",
    "{ki}: nur Namen": "{ki}: names only",
    "Schickt das Standbild (zensierte Bereiche bleiben zensiert) mit den nummerierten Fundstellen an {ki}; {ki} nennt nur die Nummern, die Namen oder Chat zeigen – die übrigen Vorschläge fallen weg.": "Sends the still (censored areas stay censored) with the numbered finds to {ki}; {ki} names only the numbers that show names or chat – the other suggestions go.",
    "Die Texterkennung ist in dieser Installation nicht vorhanden.": "Text detection is not available in this installation.",
    "Suche Text im Bild …": "Looking for text in the picture …",
    "Das Bild liess sich nicht nach Text durchsuchen.": "The picture could not be searched for text.",
    "Kein Text gefunden, der nicht schon verdeckt ist.": "No text found that is not hidden already.",
    "{n} Textstellen gefunden – „Übernehmen“ verdeckt sie.": "{n} text spots found – \"Apply\" hides them.",
    "{n} Kästen gesetzt.": "{n} boxes set.",
    "{ki} sieht sich {n} Fundstellen an …": "{ki} is looking at {n} finds …",
    "{ki} hält keine Fundstelle für einen Namen oder Chat.": "{ki} thinks none of the finds is a name or chat.",
    "{n} Fundstellen zeigen laut {ki} Namen oder Chat.": "{n} finds show names or chat, says {ki}.",
    "Kasten ab hier": "Box from here",
    "Kasten bis hier": "Box until here",
    "Kasten immer": "Box always",
    "Gilt ab hier": "Applies from here",
    "Gilt bis hier": "Applies up to here",
    "Gilt immer": "Applies always",
    "Datei …": "File …",
    "Wie unter „Format und Qualität“ eingestellt: {format}": "As set under “Format and quality”: {format}",
    "zu lang (höchstens {limit} min)": "too long ({limit} min at most)",
    "Schnell teilen": "Quick share",
    "Namen zensieren, Ton wählen und den Ausschnitt gleich hier exportieren – ohne den grossen Editor.": "Hide names, choose the sound and export the range right here – without the big editor.",
    "Namen zensieren": "Hide names",
    "Verdeckt die Kästen im Clip. Ist noch keiner da, kommt einer auf die Survivor-Namen links unten. Im Bild: ziehen verschiebt, am Rand ziehen ändert die Grösse, Entf entfernt.": "Covers the boxes in the clip. If there is none yet, one is put on the survivor names at the bottom left. In the picture: drag to move, dragging a border resizes, Del removes.",
    "Aus = der Clip hat keinen Ton.": "Off = the clip has no sound.",
    "„Namen zensieren“ ist an, aber in diesem Clip ist kein Kasten. Es wurde nichts exportiert. „Ohne Zensur exportieren“ schaltet es aus, auch für YouTube-Uploads.": "“Hide names” is on, but there is no box in this clip. Nothing was exported. “Export without hiding” switches it off, for YouTube uploads too.",
    "Kasten auf die Namen setzen": "Put a box on the names",
    "Ohne Zensur exportieren": "Export without hiding",
    "Ton beim Abspielen": "Sound on playback",
    "Ton der Aufnahme": "Sound of the recording",
    "Der YouTube-Upload ist an: Exporte für YouTube, als Short oder als Datei („Schnell“, „Genau“) werden danach hochgeladen. Exporte für Discord und GIFs nicht.": "The YouTube upload is on: exports for YouTube, as a Short or as a file (“Fast”, “Exact”) are uploaded afterwards. Exports for Discord and GIFs are not.",
    "Wofür ist der Clip? Die Wahl bestimmt Format und Grösse.": "What is the clip for? The choice sets format and size.",
    "Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Das Programm verschickt nichts.": "What is the clip for? The choice sets format and size. The program sends nothing.",
    "Exportieren wie zuletzt": "Export as last time",
    "Wofür ist der Clip? Die Wahl bestimmt Format und Grösse. Strg+E nimmt die letzte Wahl. Der Clip kommt in den Ordner „Clips“ neben den Aufnahmen.": "What is the clip for? The choice sets format and size. Ctrl+E takes the last choice. The clip goes into the folder “Clips” beside the recordings.",
    "Schreibt den Schnitt als Clip in den Ordner „Clips“ neben den Aufnahmen – in dem Format, das hier eingestellt ist.": "Writes the cut as a clip into the folder “Clips” beside the recordings – in the format set here.",
    "Kodiere {file} … {n} %": "Encoding {file} … {n}%",
    "Kopiert: {file} ({mb} MB) – im Chat mit Strg+V einfügen. Die Zwischenablage ist überschrieben.": "Copied: {file} ({mb} MB) – paste it into the chat with Ctrl+V. The clipboard has been overwritten.",
    "Gespeichert: {file} ({mb} MB) – nicht kopiert, die Zwischenablage ist belegt.": "Saved: {file} ({mb} MB) – not copied, the clipboard is in use.",
    "geteilt": "shared",
    "Geteilte ausblenden": "Hide shared",
    "An: Clips, die der Editor für Discord exportiert hat, fehlen in der Liste. Sie tragen das Schild „geteilt“ und bleiben im Ordner „Clips“.": "On: clips the editor exported for Discord are left out of the list. They carry the label “shared” and stay in the folder “Clips”.",
    "vom letzten Mal": "from last time",
    "Nur in diesem Clip löschen": "Delete in this clip only",
    "Entfernen, auch für die nächsten Clips.": "Remove, for the next clips too.",
    "Ein gemerkter Kasten stammt aus einer älteren Version – bitte prüfen, ob er hier richtig liegt. Einmal verschoben gilt er für jedes Bildformat.":
        "A remembered box comes from an older version – please check that it is in the right place here. Once moved, it fits every picture format.",
    "Kasten nur in diesem Clip entfernt – beim nächsten ist er wieder da.": "Box removed in this clip only – it is back in the next one.",
    "Kasten entfernt, auch für die nächsten Clips.": "Box removed, for the next clips too.",
    "Art (alle Kästen)": "Style (all boxes)",
    "Der markierte Kasten gilt erst ab dem Bild am Abspielkopf – z. B. wenn ein Name erst später erscheint.": "The marked box applies only from the picture at the playhead on – e.g. when a name appears only later.",
    "Der markierte Kasten gilt nur bis zum Bild am Abspielkopf.": "The marked box applies only up to the picture at the playhead.",
    "Der markierte Kasten gilt wieder für die ganze Aufnahme.": "The marked box applies to the whole recording again.",
    "Kasten {n} gilt von {a} bis {b} der Aufnahme.": "Box {n} applies from {a} to {b} of the recording.",
    "Kasten {n} gilt für die ganze Aufnahme.": "Box {n} applies to the whole recording.",
    "Am Anfang der Aufnahme gibt es kein „bis hier“.": "At the start of the recording there is no \"until here\".",
    "{n} davon nur zeitweise.": "{n} of them only for a while.",
    "Zurückspringen / Anhalten / Abspielen – L mehrmals: ×2, ×4": "Jump back / stop / play – press L again: ×2, ×4",
    "Vollbild an / aus": "Full screen on / off",
    "Clip beginnt / endet am Abspielkopf": "Clip starts / ends at the playhead",
    "S oder Strg+B": "S or Ctrl+B",
    "Clip am Abspielkopf teilen": "Split the clip at the playhead",
    "Entf": "Del",
    "Markierten Clip oder Bereich löschen": "Delete the marked clip or range",
    "Hinein- / herauszoomen": "Zoom in / out",
    "Strg+0": "Ctrl+0",
    "Ganze Zeitleiste zeigen": "Show the whole timeline",
    "Auswählen": "Select",
    "Bildausschnitt": "Crop",
    "Abbrechen, Werkzeug oder Auswahl aufheben – schliesst nie": "Cancel, leave the tool or clear the selection – never closes",
    "Strg+W": "Ctrl+W",
    "Editor schliessen": "Close the editor",
    "Abgebrochen.": "Cancelled.",
    "Esc schliesst den Editor nicht – schliessen mit × oder Strg+W.": "Esc does not close the editor – close it with × or Ctrl+W.",
    "Strg+Z / Strg+Y": "Ctrl+Z / Ctrl+Y",
    "Rückgängig / Wiederholen": "Undo / redo",
    "Strg+S": "Ctrl+S",
    "Projekt speichern": "Save project",
    "Strg+E": "Ctrl+E",
    "Diese Übersicht ein / aus": "This overview on / off",
    "In der Statistik zeigen": "Show in the statistics",
    "Aufnahme dieser Runde öffnen": "Open the recording of this round",
    "Runde markieren: Rolle, Farming, Killer oder Map korrigieren, löschen – oder Rechtsklick. Doppelklick zeigt die Aufnahme.":
        "Mark a round: correct role, farming, killer or map, delete – or right-click. Double-click shows the recording.",
    "OBS-Passwort ist auf diesem PC/Benutzerkonto nicht lesbar – bitte neu eingeben.":
        "The OBS password cannot be read on this PC/user account – please enter it again.",
    # 1.18.1: project saving in the big editor
    "Als neues Projekt speichern":
        "Save as a new project",
    "Autosave aus":
        "Autosave off",
    "Bereich übernehmen":
        "Take over the range",
    "Bereich übernommen – Strg+Z stellt das Projekt wieder her.":
        "Range taken over – Ctrl+Z brings the project back.",
    "Das Projekt wurde ausserhalb geändert oder liegt doppelt vor. Deine Fassung liegt unter Sicherungen und lokal.":
        "The project was changed outside Fog Scout or exists twice. Your version is kept under Sicherungen and locally.",
    "Die Aufnahme konnte nicht geprüft werden.":
        "The recording could not be checked.",
    "Die Aufnahme liegt nur in der Cloud – die Prüfung würde sie ganz herunterladen.":
        "The recording is only in the cloud – checking it would download all of it.",
    "Die Aufnahme passt nicht zum gespeicherten Projekt (ihr Inhalt ist anders). Es wurde nicht geladen.":
        "The recording does not match the saved project (its content is different). It was not loaded.",
    "Die Clips des Projekts waren unlesbar – der Standardclip wird gezeigt.":
        "The project's clips were unreadable – the default clip is shown.",
    "Die Projektdatei ist unlesbar und wurde nicht geladen.":
        "The project file is unreadable and was not loaded.",
    "Die Projektdatei wurde ausserhalb von Fog Scout gelöscht oder verschoben. Dein Stand ist lokal gesichert.":
        "The project file was deleted or moved outside Fog Scout. Your state is kept locally.",
    "Die Projektdatei wurde umbenannt. Dein Stand ist lokal gesichert.":
        "The project file was renamed. Your state is kept locally.",
    "Dieses Projekt ist schon in einem anderen Fenster offen – hier wird nichts gespeichert.":
        "This project is already open in another window – nothing is saved here.",
    "Editor-Projekte automatisch speichern":
        "Save editor projects automatically",
    "Editor-Projekte nicht gesichert":
        "Editor projects not secured",
    "Editor-Projekte werden noch gesichert …":
        "Editor projects are still being secured …",
    "Editor: automatisches Speichern an.":
        "Editor: automatic saving on.",
    "Editor: automatisches Speichern aus – Strg+S speichert das Projekt.":
        "Editor: automatic saving off – Ctrl+S saves the project.",
    "Eine wählen …":
        "Pick one …",
    "Erneut prüfen":
        "Check again",
    "Es gibt ein Projekt zu einer gleichnamigen, aber veränderten Aufnahme.":
        "There is a project for a recording of the same name that has changed.",
    "In diesem Bild ist kein Kasten zu sehen.": "No box can be seen in this picture.",
    "Dieser Schnitt ist bearbeitet ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt ihn.": "This cut has been edited ({n} clips). Taking over the range from the preview ({a}–{b}) replaces it.",
    "Schnitt behalten": "Keep the cut",
    "Für diese Aufnahme gibt es ein gespeichertes Projekt ({n} Clips). Den Bereich aus der Vorschau ({a}–{b}) übernehmen ersetzt seine Clips.":
        "This recording has a saved project ({n} clips). Taking over the range from the preview ({a}–{b}) replaces its clips.",
    "Gespeichertes Projekt gefunden – die Aufnahme wird geprüft.":
        "Saved project found – the recording is being checked.",
    "Kein Projekt":
        "No project",
    "Kein Projekt – Strg+S legt ein neues an.":
        "No project – Ctrl+S makes a new one.",
    "Keine öffnen":
        "Open none",
    "Laden":
        "Load",
    "Lokal gesicherter Stand eines fehlenden Projekts gefunden.":
        "A locally kept state of a missing project was found.",
    "Mindestens ein Editor-Stand ist weder im Projekt noch lokal gesichert (Speichern hängt oder der Ordner ist nicht erreichbar). Trotzdem beenden? Die ungesicherten Änderungen gehen dann verloren.":
        "At least one editor state is neither in its project nor kept locally (saving hangs or the folder cannot be reached). Quit anyway? The unsecured changes are lost then.",
    "Neu beginnen":
        "Start new",
    "Neuerer Stand aus der lokalen Rettungskopie geladen.":
        "Newer state loaded from the local rescue copy.",
    "Neues Projekt":
        "New project",
    "Nicht laden":
        "Don't load",
    "Nicht schliessen":
        "Don't close",
    "Nicht wiederherstellen":
        "Don't restore",
    "Nichts tun":
        "Do nothing",
    "Ohne Prüfung laden":
        "Load without checking",
    "Projekt aus Fog Scout 1.17 oder älter gefunden (gleicher Name, gleiche Grösse).":
        "Project from Fog Scout 1.17 or older found (same name, same size).",
    "Projekt aus neuerer Version – wird nicht überschrieben":
        "Project from a newer version – not overwritten",
    "Projekt behalten":
        "Keep the project",
    "Projekt geöffnet – der Bereich aus der Vorschau wurde nicht übernommen.":
        "Project opened – the range from the preview was not taken over.",
    "Projekt nicht gespeichert und keine Rettungskopie möglich: {why}":
        "Project not saved and no rescue copy possible: {why}",
    "Projekt wiederherstellen":
        "Restore the project",
    "Projekt wird gespeichert …":
        "Saving the project …",
    "Projekt wird gesucht …":
        "Looking for the project …",
    "Prüfen":
        "Check",
    "Prüft Aufnahme …":
        "Checking the recording …",
    "Prüft Aufnahme … {p} %":
        "Checking the recording … {p} %",
    "Speichern und schliessen":
        "Save and close",
    "Trotzdem laden":
        "Load anyway",
    "Trotzdem schliessen":
        "Close anyway",
    "Ungespeicherte Änderungen von {when} gefunden.":
        "Unsaved changes from {when} found.",
    "Ungespeicherte Änderungen.":
        "Unsaved changes.",
    "Update wartet: Editor-Projekte werden gesichert …":
        "Update waits: editor projects are being secured …",
    "Verwerfen und schliessen":
        "Discard and close",
    "Wiederherstellen":
        "Restore",
    "Zu dieser Aufnahme gibt es ein Projekt, das nie vollständig geprüft wurde. Anfang, Ende und Grösse stimmen; ob es die ganze Aufnahme ist, kann Fog Scout nicht bestätigen.":
        "This recording has a project that was never fully checked. Start, end and size match; whether it is the whole recording, Fog Scout cannot confirm.",
    "Zuordnung nicht geprüft":
        "Assignment not checked",
    "{n} Projektdateien passen zu dieser Aufnahme – keine wurde geöffnet.":
        "{n} project files match this recording – none was opened.",
    "● Änderungen":
        "● Changes",
    "⚠ Mehrere Projektdateien – Auswahl nötig":
        "⚠ Several project files – choose one",
    "⚠ Nicht gespeichert – {why}":
        "⚠ Not saved – {why}",
    "⚠ Nicht im Projekt gespeichert – lokal gesichert":
        "⚠ Not saved in the project – kept locally",
    "⚠ Projekt ausserhalb geändert":
        "⚠ Project changed outside",
    "⚠ Projektdatei fehlt – Änderungen nur lokal gesichert":
        "⚠ Project file missing – changes kept locally only",
    "⚠ Speichern hängt":
        "⚠ Saving hangs",
    "✓ Gespeichert {at}":
        "✓ Saved {at}",
    "Der grosse Editor speichert sein Projekt von selbst (1,5 s nach einer Änderung, nie während du ziehst) – mit Sicherungen und einer lokalen Kopie, falls die Projektdatei nicht schreibbar ist. Aus: nur Strg+S schreibt das Projekt; dazwischen hält der Editor einen lokalen Wiederherstellungsstand.":
        "The big editor saves its project by itself (1.5 s after a change, never while you drag) – with backups and a local copy in case the project file cannot be written. Off: only Ctrl+S writes the project; in between the editor keeps a local recovery state.",
    # 1.19: effects in the big editor
    "Auf alle Clips":
        "To all clips",
    "Bild bei {at} der Aufnahme · {length} s ohne Ton":
        "Picture at {at} of the recording · {length} s without sound",
    "Den Ausschnitt am Anfang des Clips in der Vorschau ziehen – dazwischen fährt die Kamera gleichmässig.":
        "Drag the frame at the clip's start in the preview – in between the camera moves evenly.",
    "Den Ausschnitt am Ende des Clips in der Vorschau ziehen.":
        "Drag the frame at the clip's end in the preview.",
    "Der Clip zeigt wieder das ganze Bild.":
        "The clip shows the whole picture again.",
    "Effekte entfernen":
        "Remove effects",
    "Ein fester Ausschnitt: Start und Ende gleich – der End-Ausschnitt folgt dem Start.":
        "A fixed frame: start and end the same – the end frame follows the start.",
    "End-Ausschnitt":
        "End frame",
    "Farbe auf alle {n} Clips übernommen.":
        "Colour applied to all {n} clips.",
    "Heller oder dunkler – nur dieser Clip.":
        "Brighter or darker – this clip only.",
    "Helligkeit, Kontrast und Sättigung dieses Clips wieder wie aufgenommen.":
        "Brightness, contrast and saturation of this clip back to as recorded.",
    "Hält das Bild am Abspielkopf so lange an wie eingestellt (Taste P) – ohne Ton.":
        "Holds the picture at the playhead as long as set (key P) – without sound.",
    "Kräftigere oder blassere Farben, ganz links schwarz-weiss – nur dieser Clip.":
        "Stronger or paler colours, far left black and white – this clip only.",
    "Mehr oder weniger Kontrast – nur dieser Clip.":
        "More or less contrast – this clip only.",
    "Ohne Bewegung":
        "No movement",
    "Rückwärts":
        "Backwards",
    "Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.":
        "Backwards works up to {n} s per clip – split this clip first.",
    "Spielt den Clip rückwärts ab, auch den Ton. Bei dieser Aufnahme höchstens {n} s je Clip (sonst braucht ffmpeg zu viel Arbeitsspeicher).":
        "Plays the clip backwards, the sound too. For this recording at most {n} s per clip (else ffmpeg needs too much memory).",
    "Standbild am Abspielkopf einfügen":
        "Insert a still at the playhead",
    "Standbild einfügen":
        "Insert still",
    "Standbild eingefügt: {n} s ohne Ton.":
        "Still inserted: {n} s without sound.",
    "Standbild hier einfügen":
        "Insert still here",
    "Standbild – Clip {n} von {total}":
        "Still – clip {n} of {total}",
    "Start-Ausschnitt":
        "Start frame",
    "Wie lange ein Standbild steht – für ein neues, oder für das markierte Standbild.":
        "How long a still holds – for a new one, or for the marked still.",
    "Zoom":
        "Zoom",
    "Zoom entfernen":
        "Remove zoom",
    "Zoom: Ausschnitt in der Vorschau ziehen oder an den Ecken grösser/kleiner ziehen – Esc beendet.":
        "Zoom: drag the frame in the preview or pull its corners bigger/smaller – Esc ends.",
    "{n}  Standbild {length} s":
        "{n}  Still {length} s",
    "Übernimmt Helligkeit, Kontrast und Sättigung dieses Clips für alle Clips auf der Zeitleiste (ein Schritt, Strg+Z macht ihn rückgängig).":
        "Applies this clip's brightness, contrast and saturation to every clip on the timeline (one step, Ctrl+Z undoes it).",
    # 1.20: shorts
    "Als Short anzeigen":
        "Show as short",
    "Beginnt hier":
        "Starts here",
    "Der Text erscheint ab dem Abspielkopf {n} s lang unten im Short.":
        "The text shows from the playhead for {n} s at the bottom of the short.",
    "Der markierte Untertitel beginnt am Abspielkopf.":
        "The marked subtitle starts at the playhead.",
    "Der markierte Untertitel endet am Abspielkopf.":
        "The marked subtitle ends at the playhead.",
    "Die Vorschau zeigt das fertige Hochformat mit Titel und Untertiteln – Zeichnungen und Zensur sind im Export drin, hier nicht zu sehen.":
        "The preview shows the finished vertical video with title and subtitles – drawings and censoring are in the export, not shown here.",
    "Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte verteilen.":
        "This cut has too many parts, drawings or subtitles for one export – split it into two exports.",
    "Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer schneiden.":
        "A short is at most {limit} min long, this cut {seconds} s – cut it shorter.",
    "Endet hier":
        "Ends here",
    "Entfernen":
        "Remove",
    "Entfernt den markierten Untertitel.":
        "Removes the marked subtitle.",
    "Erst den Text des Untertitels eingeben.":
        "Enter the subtitle's text first.",
    "Hochformat 1080×1920 für YouTube Shorts und TikTok, höchstens 3 min":
        "Vertical 1080×1920 for YouTube Shorts and TikTok, at most 3 min",
    "Schriftgrösse des Titels.":
        "Font size of the title.",
    "Short / TikTok (9:16)":
        "Short / TikTok (9:16)",
    "Short 1080×1920, {fps} fps":
        "Short 1080×1920, {fps} fps",
    "Text eingeben, dann „Untertitel am Abspielkopf“":
        "Enter the text, then \"Subtitle at playhead\"",
    "Titel":
        "Title",
    "Titel oben (leer = keiner)":
        "Title at the top (empty = none)",
    "Unscharfer Hintergrund":
        "Blurred background",
    "Unscharfer Hintergrund: das ganze Spielbild in der Mitte, oben und unten dasselbe Bild unscharf. Zuschnitt: die Mitte (oder der 9:16-Ausschnitt unter Bild) füllt das Hochformat.":
        "Blurred background: the whole game picture in the middle, the same picture blurred above and below. Crop: the middle (or the 9:16 crop under Picture) fills the vertical frame.",
    "Untertitel":
        "Subtitles",
    "Untertitel am Abspielkopf":
        "Subtitle at playhead",
    "Zuschnitt 9:16":
        "Crop 9:16",
    "gross":
        "large",
    "klein":
        "small",
    "mittel":
        "medium",
    "⚠ länger als {n} min – so nicht exportierbar":
        "⚠ longer than {n} min – cannot be exported like this",
    "(Datei fehlt – wird nicht exportiert)":
        "(file missing – not exported)",
    "Beginnt am Abspielkopf":
        "Starts at the playhead",
    "Der Spielton wird von selbst leiser, solange Musik läuft – „stark“ drückt ihn am meisten. Aus: beide gleich laut wie eingestellt.":
        "The game sound gets quieter by itself while music plays – “strong” lowers it the most. Off: both as loud as set.",
    "Der markierte Ton-Clip beginnt am Abspielkopf.":
        "The selected audio clip starts at the playhead.",
    "Die Musik wird am Anfang des Clips lauter.":
        "The music fades in at the start of the clip.",
    "Die Musik wird zum Ende des Clips leiser.":
        "The music fades out towards the end of the clip.",
    "Die Vorschau spielt die Musik mit – Standbilder sind in der Vorschau still, im Export läuft die Musik weiter.":
        "The preview plays the music too – stills are silent in the preview, in the export the music keeps playing.",
    "Eine eigene Ton- oder Videodatei (Musik, Kommentar) am Abspielkopf auf die Spur A2 legen – oder die Datei direkt auf A2 ziehen.":
        "Put an audio or video file of your own (music, commentary) on track A2 at the playhead – or drag the file onto A2.",
    "Höchstens {n} Ton-Clips.":
        "At most {n} audio clips.",
    "Kein Ton in {file}.":
        "No sound in {file}.",
    "Keine Ton- oder Videodatei: {file}":
        "Not an audio or video file: {file}",
    "Lautstärke":
        "Volume",
    "Lautstärke der ganzen Spur A2.":
        "Volume of the whole track A2.",
    "Lautstärke des Spieltons im fertigen Clip.":
        "Volume of the game sound in the finished clip.",
    "Lautstärke nur dieses Ton-Clips.":
        "Volume of this audio clip only.",
    "Lese {file} …":
        "Reading {file} …",
    "Musik aus":
        "Music out",
    "Musik ein":
        "Music in",
    "Musik hinzufügen":
        "Add music",
    "Musik hinzufügen …":
        "Add music …",
    "Musik oder Kommentar hierher ziehen – oder Rechtsklick „Musik hinzufügen …“":
        "Drag music or commentary here – or right-click “Add music …”",
    "Nimmt den markierten Ton-Clip von der Spur A2 – die Datei bleibt.":
        "Takes the selected audio clip off track A2 – the file stays.",
    "Noch keine Musik – Spielton wie aufgenommen.":
        "No music yet – game sound as recorded.",
    "Spielton":
        "Game sound",
    "Spielton unter Musik":
        "Game under music",
    "Ton und Video":
        "Audio and video",
    "Ton-Clip entfernen":
        "Remove audio clip",
    "Ton-Clip {file} entfernt – die Datei bleibt.":
        "Audio clip {file} removed – the file stays.",
    "leicht":
        "light",
    "stark":
        "strong",
    "{file} liegt auf A2 ab {at} – der Spielton wird darunter leiser.":
        "{file} is on A2 from {at} – the game sound gets quieter under it.",
    "{file}: {start} – {end} der Datei, im Clip ab {at}":
        "{file}: {start} – {end} of the file, in the clip from {at}",
    "{n} Ton-Clip(s) auf A2.":
        "{n} audio clip(s) on A2.",
    "Als Montage öffnen …":
        "Open as montage …",
    "Anderes Bildformat: Die Zensur-Kästen verdecken hier je zwei Stellen, die der ersten Aufnahme und die umgerechnete – bitte prüfen.":
        "Another picture format: every censor box covers two places here, the one of the first recording and the converted one – please check.",
    "Andere Grösse ({w}×{h}) – im Export mit schwarzen Rändern eingepasst.":
        "Different size ({w}×{h}) – fitted with black borders in the export.",
    "Aufnahme fehlt oder ist nicht lesbar: {file}":
        "Recording missing or unreadable: {file}",
    "Eine Montage übernimmt keinen Bereich aus der Vorschau.":
        "A montage takes no range over from the preview.",
    "Erst wenn das Projekt geladen ist.":
        "Only once the project is loaded.",
    "Für eine Montage mindestens zwei Videos markieren.":
        "Select at least two videos for a montage.",
    "Höchstens {n} Aufnahmen in einer Montage.":
        "At most {n} recordings in a montage.",
    "Jetzt eine Montage – sie wird unter Clips → Montagen gespeichert. Das Projekt der Runde bleibt, wie es zuletzt gespeichert war.":
        "Now a montage – it is saved under Clips → Montagen. The round's project stays as it was last saved.",
    "Montage aus {n} Aufnahmen":
        "Montage of {n} recordings",
    "Montage nicht zu öffnen – ihre erste Aufnahme fehlt: {file}":
        "Cannot open the montage – its first recording is missing: {file}",
    "Montage {date}":
        "Montage {date}",
    "Nicht gefunden: {files} – ihre Clips sind rot, Exportieren geht erst, wenn sie entfernt sind.":
        "Not found: {files} – their clips are red; exporting works once they are removed.",
    "Nur lesen":
        "Read only",
    "Trotzdem verwenden":
        "Use anyway",
    "Video nicht lesbar: {file}":
        "Video unreadable: {file}",
    "{file} ist nicht mehr dieselbe Aufnahme wie beim Speichern.":
        "{file} is no longer the same recording as when it was saved.",
    "{file}: {n} Clip(s) angehängt.":
        "{file}: {n} clip(s) appended.",
    "Audiomediathek":
        "Audio Library",
    "Audiomediathek im Browser geöffnet – heruntergeladene Titel erscheinen im Abschnitt Ton, sobald du zurück im Editor bist.":
        "Audio Library opened in the browser – downloaded tracks show up in the Sound section once you are back in the editor.",
    "Neu im Download-Ordner – Klick legt sie am Abspielkopf auf A2:":
        "New in the download folder – a click puts it on A2 at the playhead:",
    "Öffnet YouTubes Audiomediathek im Browser: kostenlose Musik und Effekte, für Videos freigegeben (keine Content-ID-Ansprüche). Heruntergeladene MP3s erscheinen hier darunter.":
        "Opens YouTube's Audio Library in the browser: free music and effects, cleared for videos (no Content ID claims). Downloaded MP3s show up below.",
    # 1.24 (phase 2): page purposes, the state at the foot of the navigation
    "Status, aktuelle Map und deine Runden auf einen Blick": "Status, current map and your rounds at a glance",
    "Alle Callout-Karten – ansehen, von Hand einblenden, eigene Bilder und Notizen":
        "All callout maps – look at them, show one by hand, own pictures and notes",
    "Was im Spiel erscheint, wo und wie gross": "What shows in the game, where and how big",
    "Deine Runden, Kills und Wartezeiten – nur auf diesem PC gespeichert":
        "Your rounds, kills and waiting times – stored on this PC only",
    "Runden, Clips und Screenshots – abspielen, schneiden, aufräumen":
        "Rounds, clips and screenshots – play, cut, tidy up",
    "Alles, was Fog Scout tut – suchen mit Strg+F": "Everything Fog Scout does – search with Ctrl+F",
    "Was das Programm gemacht hat – zum Nachlesen und für die Fehlersuche":
        "What the program did – to read up on and for troubleshooting",
    "Übersicht öffnen": "Open the overview",
    # 1.24.1 (phase 2): the overview's card "Funktionen" – what each feature does now
    "Funktionen": "Features",
    "aktiv": "active",
    "wartet auf DBD": "waiting for DBD",
    "nimmt auf": "recording",
    "verbunden": "connected",
    "verbindet …": "connecting …",
    "Fehler – Details im Log": "Error – details in the log",
    "nur unter Windows": "Windows only",
    "HWiNFO fehlt": "HWiNFO missing",
    "Mediensteuerung nicht verfügbar": "Media control not available",
    "Anmeldung nötig": "Sign-in needed",
    "keine Client-ID": "no client ID",
    # 1.24.1: the maps page – a search without a hit
    "Suche leeren": "Clear search",
    "Runden · BP/h erst mit Match-Daten": "rounds · BP/h needs the match data",
    # 1.24.3 (phase 2): recordings, server, settings, log – states in words and colour, the next step
    "Verbindung prüfen …": "Check connection …",
    "{n} Marken": "{n} marks",
    "1 Marke": "1 mark",
    "Keine Aufnahme passt zu den Filtern oben.": "No recording matches the filters above.",
    "Kein Clip passt zu den Filtern oben.": "No clip matches the filters above.",
    "Keine Zeilen – das Log ist leer, oder Suche und Kategorien blenden alles aus.":
        "No lines – the log is empty, or the search and the categories hide everything.",
    "OBS nicht verbunden": "OBS not connected",
    "Kills, Entkommen und Bloodpoints zählen hier ohne Custom Games – die Rolle „Custom Games“ zeigt sie.":
        "Kills, escapes and bloodpoints count without custom games here – the role “Custom Games” shows them.",
    # 1.24.2 (phase 2): statistics – no tiles of "–", notes without ⚠/✓ in front
    "Keine Runden in dieser Auswahl – „Filter zurücksetzen“ zeigt wieder alle.":
        "No rounds in this selection – “Reset filters” shows them all again.",
    "In dieser Auswahl ist keine Runde einem Match der Stats-Seite zugeordnet – darum fehlen Kills, Entkommen und Bloodpoints.":
        "No round of this selection is linked to a match of the stats page – that is why kills, escapes and bloodpoints are missing.",
    "Kills, Entkommen und Bloodpoints kommen von der Stats-Seite – dafür einmal die Match-Daten einrichten.":
        "Kills, escapes and bloodpoints come from the stats page – set up the match data once for them.",
    "Nicht gezählt: {n} × Rundenende nicht erkannt (die nächste Map kam, bevor das Ende erkannt wurde). Zuletzt: {map}, {when}.":
        "Not counted: {n} × end of round not detected (the next map came before the end was detected). Last: {map}, {when}.",
    '{n} × ohne Fog Scout gespielt, aus den Match-Daten gezählt. „Heute“ zählt sie nicht mit. Farming wird hier an kurzen Serien gegen dieselben Gegner, vollen Punkten und eingetragenen Farming-Gegnern erkannt.':
        '{n} × played without Fog Scout, counted from the match data. “Today” does not count them. Farming is recognised here by short runs against the same opponents, full scores and the farming partners you entered.',
    "{n} × Rundenende nicht erkannt, aber mit der Dauer laut Stats-Seite gezählt.":
        "{n} × end of round not detected, but counted with the length from the stats page.",
    "{n} × Map mitten im Match falsch erkannt (laut Stats-Seite lief da schon ein Match) – nicht gezählt. Zuletzt: {map}, {when}.":
        "{n} × map read wrongly in the middle of a match (the stats page already had a match running) – not counted. Last: {map}, {when}.",
    "Keine Map passt zu „{text}“. Gesucht wird in Map- und Realm-Namen aller Spielsprachen und in Abkürzungen.":
        "No map matches “{text}”. The search looks at map and realm names in every game language and at abbreviations.",
    "Leert das Suchfeld und zeigt wieder alle Maps.": "Clears the search field and shows all maps again.",

    # 1.28 (audit F2): keys are stored only encrypted – otherwise for this session only
    '{ki} hilft nur auf deinen Klick und schlägt nur vor – ausgeführt wird erst, was du bestätigst.\n1. „API-Key holen“ und den Key hier einfügen.\n2. „Guthaben aufladen“ – ein {ki}-Abo gilt hier nicht.\n3. Anhaken, wo {ki} helfen darf.':
        '{ki} helps only on your click and only suggests – nothing runs until you confirm it.\n1. “Get API key” and paste the key here.\n2. “Add credit” – a {ki} subscription does not count here.\n3. Tick where {ki} may help.',
    'Zeigt in der Musikkarte, was in Spotify als Nächstes kommt. Gelesen wird nur die Warteschlange.\n1. Im Developer-Dashboard „Create app“ anlegen (API „Web API“), als Redirect URI genau {uri}\n2. Die Client-ID hier einfügen.\n3. „Mit Spotify verbinden“.':
        'Shows on the music card what comes next in Spotify. Only the queue is read.\n1. "Create app" in the developer dashboard (API "Web API"), with exactly this redirect URI: {uri}\n2. Paste the Client ID here.\n3. "Connect to Spotify".',
    'Clips lädt Fog Scout von selbst hoch, Runden nur auf Wunsch – nie während Lobby oder Runde, höchstens 100 am Tag.\n1. In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.\n2. OAuth-Client „Desktop-App“ erstellen und den Zustimmungsbildschirm veröffentlichen.\n3. Die JSON-Datei hier laden, dann „Mit YouTube verbinden“.\nFür Playlists einmal neu verbinden.':
        'Fog Scout uploads clips by itself, rounds only on request – never during a lobby or round, at most 100 a day.\n1. Create a project in the Google Cloud console and enable "YouTube Data API v3".\n2. Create an OAuth client "Desktop app" and publish the consent screen.\n3. Load the JSON file here, then "Connect to YouTube".\nFor playlists connect once more.',
    "Liest Client-ID und Client-Secret aus der Datei „client_secret_….json“, die Google nach dem Anlegen des OAuth-Clients zum Herunterladen anbietet („JSON herunterladen“). Die Datei wird nur gelesen und bleibt, wo sie ist; das Secret landet mit der Windows-Verschlüsselung in den Einstellungen (sonst gilt es nur bis zum Beenden).":
        "Reads client ID and client secret from the file \"client_secret_….json\" Google offers for download after the OAuth client was created (\"Download JSON\"). The file is only read and stays where it is; the secret goes into the settings with the Windows encryption (otherwise it only lasts until you quit).",
    "Öffnet die Google-Anmeldung im Browser (nur Recht „Videos hochladen“). Danach kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe mit der Windows-Verschlüsselung auf diesem PC (sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf einem freien Port.":
        "Opens the Google login in the browser (only the right \"upload videos\"). The browser then comes back to 127.0.0.1 and the program keeps the consent with the Windows encryption on this PC (otherwise only until you quit). For that it listens once on a free port, only during the login.",
    "Öffnet die Spotify-Anmeldung im Browser. Nach dem Zustimmen kommt der Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe (mit der Windows-Verschlüsselung, nur auf diesem PC – sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf diesem Port.":
        "Opens the Spotify login in the browser. After you agree, the browser returns to 127.0.0.1 and the program keeps the consent (with the Windows encryption, on this PC only – otherwise only until you quit). For that it listens on this port once, only during the login.",
    "({how})":
        "({how})",
    "{ki}: API-Key gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird er nicht gespeichert.":
        "{ki}: the API key only lasts until you quit – the Windows encryption is not available, so it is not stored.",
    "{ki}: Der gespeicherte Key ist auf diesem PC nicht lesbar – bitte neu eintragen oder „Key löschen“.":
        "{ki}: the stored key cannot be read on this PC – enter it again or use “Delete key”.",
    "OBS-Passwort gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.":
        "OBS password only lasts until you quit – the Windows encryption is not available, so it is not stored.",
    "OBS-Passwort ist nicht verschlüsselt gespeichert – die Windows-Verschlüsselung ist nicht verfügbar.":
        "The OBS password is stored unencrypted – the Windows encryption is not available.",
    "Spotify: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.":
        "Spotify: connected – only until you quit, the Windows encryption is not available.",
    "Unverschlüsselt gespeichert (von früher, die Windows-Verschlüsselung ist nicht verfügbar): {names}.":
        "Stored unencrypted (from before, the Windows encryption is not available): {names}.",
    "YouTube: Client-Secret gilt nur bis zum Beenden – die Windows-Verschlüsselung ist nicht verfügbar, darum wird es nicht gespeichert.":
        "YouTube: the client secret only lasts until you quit – the Windows encryption is not available, so it is not stored.",
    "YouTube: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.":
        "YouTube: connected – only until you quit, the Windows encryption is not available.",
    "nur für diese Sitzung – die Windows-Verschlüsselung ist nicht verfügbar":
        "for this session only – the Windows encryption is not available",
    "unverschlüsselt gespeichert (alt)":
        "stored unencrypted (old)",
    "verschlüsselt gespeichert":
        "stored encrypted",
    # 1.28 (audit F14): names a screen reader reads in the palette
    "Befehlspalette": "Command palette",
    "Suchen": "Search",
    "Vorschläge": "Suggestions",
    # 1.28 (user): the connection to OBS on the tab "Verbindungen"
    "OBS-Verbindung": "OBS connection",
    "Port und Passwort von OBS stehen unter Verbindungen → OBS.":
        "OBS port and password are under Connections → OBS.",
    # 1.29 (user: "OBS-Aufnahmen mit guter Qualität"): recquality, the recording card
    "Qualität: {word} – {mbps} Mbit/s bei {size}": "Quality: {word} – {mbps} Mbit/s at {size}",
    "Qualität: Einstellungen prüfen": "Quality: check the settings",
    "Qualität: gemessen wird während einer Aufnahme": "Quality: measured while recording",
    "{words} (letzte Aufnahme)": "{words} (last recording)",
    "gut": "good",
    "knapp": "borderline",
    "matschig": "mushy",
    "Einstellungen prüfen": "check the settings",
    "Qualität verbessern …": "Improve quality …",
    "OBS-Werte zurücksetzen": "Restore OBS values",
    "Aufnahmequalität": "Recording quality",
    "In OBS einstellen": "Set in OBS",
    "Empfohlen (in OBS einzustellen):": "Recommended (set in OBS):",
    "Diese Werte lassen sich nur in OBS selbst einstellen – Fog Scout zeigt, wo.":
        "These values can only be set in OBS itself – Fog Scout shows where.",
    "Einstellen geht erst nach der Aufnahme.": "Settings can only be changed after the recording.",
    "Fog Scout stellt in OBS ein (die alten Werte werden gemerkt):":
        "Fog Scout sets in OBS (the old values are kept):",
    "Die OBS-Werte von vor „In OBS einstellen“ wiederherstellen?":
        "Restore the OBS values from before “Set in OBS”?",
    "Nichts einzustellen.": "Nothing to set.",
    "OBS nimmt gerade auf – Qualität erst nach der Aufnahme einstellen.":
        "OBS is recording – change the quality after the recording.",
    "In OBS eingestellt – OBS einmal neu starten, damit alle Werte sicher gelten.":
        "Set in OBS – restart OBS once so every value surely applies.",
    "OBS-Einstellungen zurückgesetzt.": "OBS settings restored.",
    "OBS nimmt mit der Qualität „wie Stream“ bzw. „klein“ auf – „Kaum unterscheidbare Qualität“ ist viel schärfer.":
        "OBS records with the quality “same as stream” or “small” – “Indistinguishable quality” is much sharper.",
    "OBS skaliert das Bild herunter ({base} → {out}) – das macht es weich.":
        "OBS scales the picture down ({base} → {out}) – that makes it soft.",
    "OBS nimmt mit {fps} Bildern pro Sekunde auf – 60 wirken in Bewegung viel klarer.":
        "OBS records at {fps} frames per second – 60 look much clearer in motion.",
    "Der CPU-Encoder kommt nicht mit (übersprungene Bilder) – den Encoder der Grafikkarte nehmen.":
        "The CPU encoder cannot keep up (skipped frames) – use the graphics card's encoder.",
    "Die Bitrate ist für dieses Bild zu niedrig – die Ratensteuerung des Encoders auf CQP 18 stellen (siehe Anleitung).":
        "The bitrate is too low for this picture – set the encoder's rate control to CQP 18 (see the steps).",
    "Die Bitrate reicht knapp – mit CQP 18 bleibt das Bild auch in schnellen Szenen scharf.":
        "The bitrate is just enough – with CQP 18 the picture stays sharp in fast scenes too.",
    "Ausgabeauflösung = Basisauflösung ({size})": "Output resolution = base resolution ({size})",
    "Bildrate 60": "Frame rate 60",
    "Aufnahmequalität „Kaum unterscheidbare Qualität“": "Recording quality “Indistinguishable quality”",
    "Aufnahme nicht mehr herunterskalieren": "Stop rescaling the recording",
    "OBS → Einstellungen → Ausgabe (Modus „Einfach“) → Aufnahme:":
        "OBS → Settings → Output (mode “Simple”) → Recording:",
    "Aufnahmequalität: „Kaum unterscheidbare Qualität, große Dateigröße“":
        "Recording quality: “Indistinguishable quality, large file size”",
    "Encoder: Hardware (NVENC/AMD/QSV), wenn vorhanden": "Encoder: hardware (NVENC/AMD/QSV) if available",
    "Aufnahmeformat: MKV oder Hybrid-MP4": "Recording format: MKV or hybrid MP4",
    "Video: Ausgabeauflösung = Basisauflösung, Bildrate 60": "Video: output resolution = base resolution, frame rate 60",
    "OBS → Einstellungen → Ausgabe (Modus „Erweitert“) → Reiter „Aufnahme“:":
        "OBS → Settings → Output (mode “Advanced”) → tab “Recording”:",
    "Video-Encoder: NVIDIA NVENC H.264 oder HEVC (nicht „Stream-Encoder verwenden“)":
        "Video encoder: NVIDIA NVENC H.264 or HEVC (not “Use stream encoder”)",
    "Ausgabe neu skalieren: aus": "Rescale output: off",
    "x264: Frequenzsteuerung CRF, Wert 18, Voreinstellung veryfast": "x264: rate control CRF, value 18, preset veryfast",
    "Frequenzsteuerung: CQP, CQ-Level 18 (HEVC 20)": "Rate control: CQP, CQ level 18 (HEVC 20)",
    "Voreinstellung: P5: Langsam (gute Qualität), Tuning: Hohe Qualität, Mehrfachdurchlauf: zwei Durchläufe (Viertelauflösung)":
        "Preset: P5: Slow (good quality), tuning: high quality, multipass: two passes (quarter resolution)",
    "Profil: high (HEVC: main), Keyframe-Intervall: 2 s": "Profile: high (HEVC: main), keyframe interval: 2 s",
    "Danach eine kurze Runde aufnehmen – die Karte zeigt die neue Bitrate.":
        "Then record a short round – the card shows the new bitrate.",
    "Was die Aufnahme unscharf macht und wie OBS am besten eingestellt wird – was eine Anfrage setzen kann (Ausgabeauflösung, Bildrate, einfache Aufnahmequalität), stellt „In OBS einstellen“ ein, die alten Werte werden gemerkt.":
        "What makes the recording blurry and how to set OBS up best – what a request can set (output resolution, "
        "frame rate, simple recording quality) “Set in OBS” sets, the old values are kept.",
    "Stellt die OBS-Werte von vor „In OBS einstellen“ wieder her.":
        "Restores the OBS values from before “Set in OBS”.",
    # 1.29.1 (user: "unübersichtlich, Gemeinsamkeiten zusammentun"): the settings tabs regrouped
    "Clips und Editor": "Clips and editor",
    "Sicherung und Ordner": "Backup and folders",
    "Wann aufgenommen wird": "When to record",
    # review F-03: the advanced mode's steps per encoder family (recquality.encoder_family)
    "Video-Encoder: AMD HW H.264 oder HEVC (nicht „Stream-Encoder verwenden“)":
        "Video encoder: AMD HW H.264 or HEVC (not “Use stream encoder”)",
    "Frequenzsteuerung: CQP, QP-Werte 18 (HEVC 20)": "Rate control: CQP, QP values 18 (HEVC 20)",
    "Voreinstellung: Qualität": "Preset: Quality",
    "Video-Encoder: QuickSync H.264 oder HEVC (nicht „Stream-Encoder verwenden“)":
        "Video encoder: QuickSync H.264 or HEVC (not “Use stream encoder”)",
    "Frequenzsteuerung: ICQ (oder CQP), Wert 18": "Rate control: ICQ (or CQP), value 18",
    "Target Usage: TU1 bis TU4 – kleiner = bessere Qualität": "Target usage: TU1 to TU4 – lower = better quality",
    "Video-Encoder: der Grafikkarten-Encoder (NVENC, AMF oder QuickSync), wenn OBS einen anbietet – sonst x264":
        "Video encoder: the graphics card's encoder (NVENC, AMF or QuickSync) if OBS offers one – otherwise x264",
    "Video-Encoder: einen eigenen wählen (nicht „Stream-Encoder verwenden“), am besten den der Grafikkarte, wenn OBS einen anbietet":
        "Video encoder: pick one of its own (not “Use stream encoder”), best the graphics card's if OBS offers one",
    "Frequenzsteuerung: gleichbleibende Qualität (CQP, CQ, ICQ oder CRF) um 18 statt einer festen niedrigen Bitrate":
        "Rate control: constant quality (CQP, CQ, ICQ or CRF) around 18 instead of a low fixed bitrate",
    # review F-07: the quality verdict is an estimate
    "Einschätzung aus Bitrate, Auflösung, Bildrate und Codec – Bildinhalt, Bewegung, Encoder-Voreinstellung und Quelle beeinflussen das Ergebnis.":
        "An estimate from bitrate, resolution, frame rate and codec – picture content, motion, the encoder preset and "
        "the source change the result.",
    # 1.30: the setup assistant's new steps (start, OBS, connections, server)
    "Start und Meldungen": "Start and notifications",
    "Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft. Die Lobby-Meldung sagt dir mit einem Ton, wenn ein Match gefunden wurde.":
        "Fog Scout can start with Windows and wait quietly in the notification area (next to the clock) until DBD "
        "runs. The lobby notification tells you with a sound when a match was found.",
    "Öffnet den Ordner mit Einstellungen, Runden, Log und Sicherungen im Explorer.":
        "Opens the folder with the settings, rounds, log and backups in Explorer.",
    'Aus – in Einstellungen → Verbindungen → {ki} „Bilder im Bild-Editor an {ki} schicken“ einschalten und einen API-Key eintragen.':
        'Off – switch on “Send pictures in the image editor to {ki}” under Settings → Connections → {ki} and enter an API key.',
    'Ausschnitt ausserhalb des Bildes':
        'crop outside the picture',
    'Bereich unkenntlich machen ({x} %, {y} %)':
        'Hide an area ({x} %, {y} %)',
    'Bilder im Bild-Editor an {ki} schicken':
        'Send pictures in the image editor to {ki}',
    'Bilder können Spielernamen zeigen – sie gehen nur auf deinen Klick „Vorschlagen“ an {ki}, verkleinert und nur im Speicher; bereits zensierte Bereiche bleiben zensiert. Statistik-Fragen senden nur Zähler und Quoten je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        'Pictures can show player names – they go to {ki} only when you click “Suggest”, scaled down and only in memory; areas already censored stay censored. Statistics questions send only counts and rates per role, killer, map, region and time of day – no single round, no player names.',
    '{ki} hat keine Antwort gegeben.':
        '{ki} gave no answer.',
    '{ki} zur Statistik fragen: „{q}“':
        'Ask {ki} about the statistics: “{q}”',
    '{ki}: Key eingetragen, {ki} ist überall aus.':
        '{ki}: key entered, {ki} is off everywhere.',
    'Das Bild hat sich inzwischen geändert – bitte neu vorschlagen.':
        'The picture has changed meanwhile – please suggest again.',
    'Das Bild kann Spielernamen zeigen – es geht nur auf Klick an {ki} ({ki_host}), verkleinert und nur im Speicher.':
        'The picture can show player names – it goes to {ki} ({ki_host}) only on a click, scaled down and only in memory.',
    'Das Bild lässt sich nicht für {ki} verkleinern.':
        'The picture cannot be scaled down for {ki}.',
    'Das Standbild liess sich nicht lesen – nichts gesendet.':
        'The still could not be read – nothing was sent.',
    'Die Statistik liess sich nicht zusammenfassen – Details im Log.':
        'The statistics could not be summed up – details in the log.',
    'Drehung ohne Winkel':
        'turn without an angle',
    'Farbe ohne Werte':
        'colour without values',
    'Farbe: Helligkeit {b} %, Kontrast {c} %, Sättigung {s} %':
        'Colour: brightness {b} %, contrast {c} %, saturation {s} %',
    'In der Suche Statistik-Fragen an {ki} stellen':
        'Ask {ki} statistics questions in the search',
    'Kasten ausserhalb des Bildes':
        'box outside the picture',
    'Kippen':
        'Flip vertically',
    'Noch keine Runden – {ki} hätte nichts zum Auswerten.':
        'No rounds yet – {ki} would have nothing to look at.',
    'Zu wenige Runden – {ki} bekommt die Statistik erst ab {n} Runden.':
        'Too few rounds – {ki} gets the statistics only from {n} rounds on.',
    'Der Update-Ordner ist ein Link – Download abgelehnt.':
        'The update folder is a link – download refused.',
    'YouTube: Anmeldung fehlgeschlagen ({error}) – Client-ID und Client-Secret prüfen und noch einmal „Mit YouTube verbinden“ klicken.':
        'YouTube: login failed ({error}) – check the client ID and client secret and click "Connect to YouTube" once more.',
    'Schickt deine Bitte und das Bild, wie es hier zu sehen ist (bereits zensierte Bereiche bleiben zensiert), an {ki}; nichts wird geändert, bevor du übernimmst.':
        'Sends your wish and the picture as shown here (areas already censored stay censored) to {ki}; nothing changes before you apply it.',
    'Schickt die Frage und Zähler/Quoten deiner Runden an {ki} – keine einzelne Runde, keine Namen':
        'Sends the question and counts/rates of your rounds to {ki} – no single round, no names',
    'Schickt zusätzlich das Bild an der Abspielposition (verkleinert, bereits zensierte Bereiche bleiben zensiert) – damit kann {ki} z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        'Also sends the picture at the play head (scaled down, areas already censored stay censored) – so {ki} can, for example, censor names. The picture can show player names.',
    'Spiegeln':
        'Mirror',
    'Spiegeln ohne Richtung':
        'mirror without a direction',
    'Standbild mitsenden':
        'Send a still along',
    'Standbilder aus Aufnahmen im Clip-Editor an {ki} schicken':
        'Send stills from recordings in the clip editor to {ki}',
    'Um {deg}° drehen':
        'Turn by {deg}°',
    'Vergisst den Vorschlag; das Bild bleibt, wie es ist.':
        'Forgets the suggestion; the picture stays as it is.',
    'Zensur nur mit Standbild':
        'censoring only with a still',
    'Zensur: {style}':
        'Censoring: {style}',
    'Zuschneiden auf {w} × {h} %':
        'Crop to {w} × {h} %',
    'unbekannte Art der Zensur':
        'unknown kind of censoring',
    'unbekannter Schritt':
        'unknown step',
    'z. B. Spielernamen verpixeln, auf 16:9 zuschneiden, etwas heller':
        'e.g. pixelate player names, crop to 16:9, a bit brighter',
    'zu viele Kästen':
        'too many boxes',
    'Zeigt im Bild-Editor den Reiter „{ki}“: Du schreibst, was mit dem Bild passieren soll (Namen verpixeln, zuschneiden, heller), und auf „Vorschlagen“ gehen Bitte und Bild verkleinert an {ki}. Das Bild kann Spielernamen zeigen; bereits zensierte Bereiche bleiben zensiert.':
        'Shows the “{ki}” tab in the image editor: you write what should happen to the picture (pixelate names, crop, brighter), and on “Suggest” your wish and the scaled-down picture go to {ki}. The picture can show player names; areas already censored stay censored.',
    'Erlaubt im grossen Clip-Editor das Häkchen „Standbild mitsenden“: dann geht das Bild an der Abspielposition mit, und {ki} kann z. B. Namen zensieren. Das Bild kann Spielernamen zeigen.':
        'Allows the “Send a still along” tick in the big clip editor: the picture at the play head then goes along, and {ki} can, for example, censor names. The picture can show player names.',
    'Zeigt in der Suche (Strg+F) die Zeile „{ki} zur Statistik fragen“. Gesendet werden deine Frage und Zähler/Quoten deiner Runden je Rolle, Killer, Map, Region und Tageszeit – keine einzelne Runde, keine Namen von Spielern.':
        'Shows the row “Ask {ki} about the statistics” in the search (Ctrl+F). Sent are your question and counts/rates of your rounds per role, killer, map, region and time of day – no single round, no player names.',
    'Start: Fenster bereit nach {total} s seit Programmstart (davon {before} s bis Python).':
        'Start: window ready {total} s after the program started ({before} s of it until Python).',
    'Haiku – am günstigsten':
        'Haiku – cheapest',
    'Zuletzt benutzt: {model}.':
        'Last used: {model}.',
    'Opus – am genauesten':
        'Opus – most accurate',
    'Sonnet – halber Preis':
        'Sonnet – half the price',
    'Modell':
        'Model',
    'Kosten (Schätzung nach Listenpreis): diese Sitzung {session} bei {n} Anfragen, diesen Monat {month}. Abgerechnet wird in der {ki_site}.':
        'Cost (estimate at list price): this session {session} for {n} requests, this month {month}. Billing is in the {ki_site}.',
    '{ki}: Welcher Build läuft am besten?':
        '{ki}: Which build works best?',
    '{ki}: Woche zusammenfassen':
        '{ki}: Sum up the week',
    'Fasse meine Woche im Vergleich zur letzten zusammen: was lief besser, was schlechter?':
        'Sum up my week compared with the last one: what went better, what went worse?',
    'Welche meiner Perks laufen am besten – getrennt nach Killer und Survivor?':
        'Which of my perks work best – killer and survivor separately?',
    'Fog Scout ist abgestürzt':
        'Fog Scout crashed',
    'Fog Scout wurde am {when} unerwartet beendet. „Diagnose kopieren“ legt einen Bericht mit den Stellen des Absturzes in die Zwischenablage – zum Melden auf GitHub oder im Chat. Der Bericht enthält keine Schlüssel, Titel oder Server-Adressen.':
        'Fog Scout ended unexpectedly on {when}. “Copy diagnosis” puts a report with the places of the crash on the clipboard – to report it on GitHub or in a chat. The report holds no keys, titles or server addresses.',
    '{ki} hat keine Stelle gefunden, die heraussticht.':
        '{ki} found no moment that stands out.',
    '{ki} sieht sich {n} Standbilder an …':
        '{ki} is looking at {n} stills …',
    'Highlights finden':
        'Find highlights',
    'Schickt kleine Standbilder des Schnitts (gleichmässig verteilt und an den F8-Marken, bereits zensierte Bereiche zensiert) an {ki}; {ki} nennt bis zu drei Stellen für einen Short. Die Bilder können Spielernamen zeigen.':
        'Sends small stills of the cut (spread evenly and at the F8 marks, areas already censored stay censored) to {ki}; {ki} names up to three moments for a short. The pictures can show player names.',
    'Schlägt vor, nur diesen Teil zu behalten – erst „Übernehmen“ ändert den Schnitt.':
        'Suggests keeping only this part – only “Apply” changes the cut.',
    'Namen beim Zuschauen':
        'Names while spectating',
    'Setzt Kästen auf die Namen, wie DBD sie beim Zuschauen zeigt: die Liste links weiter oben und den Namen oben in der Mitte – bei Bedarf verschieben.':
        'Puts boxes on the names as DBD shows them while spectating: the list on the left, higher up, and the name at the top centre – move them if needed.',
    'Setzt einen Kasten dorthin, wo DBD im Match die Namen der Survivor zeigt (links unten im Spielbild) – bei Bedarf verschieben.':
        "Puts a box where DBD shows the survivors' names in a match (bottom left of the game picture) – move it if needed.",
    "Aufnahme zeigen": "Show recording",
    "Aufnahme abspielen": "Play recording",
    "Zu dieser Runde gibt es keine Aufnahme.": "There is no recording of this round.",
    "Die Aufnahme dieser Runde ist durch die Filter der Seite Aufnahmen ausgeblendet.":
        "The recording of this round is hidden by the filters of the Recordings page.",
    "Sitzungen": "Sessions",
    "Killer/Survivor": "Killer/Survivor",
    "{n} K": "{n} K",
    "{n} S": "{n} S",
    "Ø Dauer einer Sitzung": "Ø length of a session",
    "Ø Runden je Sitzung": "Ø rounds per session",
    "Ø Warten": "Ø wait",
    "Eine Sitzung endet nach {n} Minuten ohne Runde. Es gelten die Filter oben – mit einem Rollenfilter zählt eine Sitzung nur die Runden dieser Rolle. Ø Kills, Entkommen und BP laut Stats-Seite. Doppelklick zeigt die Runden der Sitzung unter „Letzte Runden“.":
        "A session ends after {n} minutes without a round. The filters above apply – with a role filter a session counts only the rounds of that role. Ø kills, escaped and BP from the stats page. A double-click shows the session's rounds under \"Last rounds\".",
    "Blutpunkte-Stand – letzter Wert {per}": "Bloodpoint balance – last value {per}",
    "Cap erreicht": "Cap reached",
    "Cap in ≈ {n} Runden": "Cap in ≈ {n} rounds",
    "Cap: {cap}": "Cap: {cap}",
    "Noch kein Blutpunkte-Stand gelesen – er kommt aus der Lobby nach der Runde.":
        "No bloodpoint balance read yet – it comes from the lobby after the round.",
    "{when}: Stand {bp} BP": "{when}: balance {bp} BP",
    "+{n} Level": "+{n} levels",
    "+{n} P": "+{n} P",
    "Eine Zeile oben anklicken, um den Verlauf zu sehen.": "Click a row above to see the trend.",
    "Keine Matches mit Prestige in dieser Auswahl.": "No matches with prestige in this selection.",
    "Level": "Level",
    "Matches": "Matches",
    "Noch kein Prestige in dieser Auswahl – es kommt aus den Match-Daten (Userscript ab Version 3).":
        "No prestige in this selection yet – it comes from the match data (userscript version 3 or newer).",
    "Prestige": "Prestige",
    'Eine Zeile anklicken zeigt den Verlauf dieses Charakters. Tempo: Level pro Woche in den letzten {days} Tagen – daraus folgt die Schätzung bis zur nächsten Prestige-Stufe. Gezählt werden nur Charaktere aus deinen Match-Daten.':
        "Click a row to see that character's trend. Tempo: levels per week over the last {days} days – the estimate to the next prestige grade follows from it. Only characters from your match data count.",
    "Prestige von {name} {per}": "Prestige of {name} {per}",
    "Zuletzt": "Last played",
    "Zuwachs": "Gain",
    "{when}: Prestige {p} · Level {level}": "{when}: prestige {p} · level {level}",
    "+{n} weitere": "+{n} more",
    "Charaktere": "Characters",
    "Höchster": "Highest",
    "Level diese Woche": "Levels this week",
    "Main": "Main",
    "Meilenstein: {name} ist jetzt Prestige {p}": "Milestone: {name} is now prestige {p}",
    "Nächstes P": "Next P",
    "P100 erreicht": "P100 reached",
    "Prestige gesamt": "Prestige total",
    "alle Charaktere": "all characters",
    "seit Montag": "since Monday",
    "{k} Killer · {s} Survivor": "{k} killer · {s} survivor",
    "{name} ist jetzt Prestige {p}": "{name} is now prestige {p}",
    "{name} · Level {level}": "{name} · level {level}",
    "{n} Level/Woche": "{n} levels/week",
    "≈ 1 Tag": "≈ 1 day",
    "≈ 1 Woche": "≈ 1 week",
    "≈ {n} Tage": "≈ {n} days",
    "≈ {n} Wochen": "≈ {n} weeks",
    "{n} Charaktere": "{n} characters",
    "P100": "P100",
    "{n}× Killer": "{n}× killer",
    "{n}× Survivor": "{n}× survivor",
    "{n}× Farming": "{n}× farming",
    "{n}× Custom Game": "{n}× custom game",
    "{n}× ohne Rolle": "{n}× without a role",
    "Zeigt, was diese Kachel zählt": "Shows what this tile counts",
    "Diese Runden sind durch die Filter der Statistik ausgeblendet.": "These rounds are hidden by the filters of the statistics.",
    # 1.39: the input card
    'Automatisch (zuletzt benutztes Gerät)': 'Automatic (device used last)',
    'Dunkle Fläche hinter den Eingaben': 'Dark area behind the inputs',
    'EINGABEN': 'INPUTS',
    'Eingaben im Spiel': 'Inputs in the game',
    'Gamepad': 'Gamepad',
    'Gerät': 'Device',
    'Tastatur und Maus': 'Keyboard and mouse',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Tasten.': 'A half-transparent dark area with round corners behind the keys.',
    'wartet auf eine Runde': 'waiting for a round',
    'Eingaben mit der Aufnahme speichern (für den Clip-Editor)': 'Save the inputs with the recording (for the clip editor)',
    'Gelesen werden nur W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad – nur während einer Runde und nur, solange DBD vorne ist. Gesendet wird nichts; gespeichert nur mit dem Häkchen oben, als Datei neben der eigenen Aufnahme.': 'Only W, A, S, D, Q, E, R, Space, Shift, Ctrl, the mouse buttons and a gamepad are read – only during a round and only while DBD is in front. Nothing is sent; stored only with the box above, as a file next to your own recording.',
    'Aus der Datei neben der Aufnahme (Overlay › Eingaben › „Eingaben mit der Aufnahme speichern“). Clips aus F8 haben keine.': 'From the file next to the recording (Overlay › Inputs › "Save the inputs with the recording"). F8 clips have none.',
    'Die Karte mit den gedrückten Tasten der Runde kommt ins fertige Video – an der gewählten Ecke, im Takt des Schnitts (Tempo und Rückwärts eingerechnet).': "The card with the round's held keys goes into the finished video – in the chosen corner, in time with the cut (tempo and backwards included).",
    'Dunkle Fläche hinter den Tasten': 'Dark area behind the keys',
    'Ecke': 'Corner',
    'Eine halb durchsichtige dunkle Fläche hinter der Karte.': 'A half-transparent dark area behind the card.',
    'Eingaben im Export zeigen': 'Show inputs in the export',
    'Höhe der Karte im Verhältnis zur Bildhöhe.': "Height of the card relative to the picture's height.",
    'Welche Ansicht die Karte zeigt – automatisch das Gerät, das gerade benutzt wurde.': 'Which view the card shows – automatically the device that was just used.',
    'Wo die Karte im Bild liegt.': 'Where the card sits in the picture.',
    # 1.39.2: moments, Short vorschlagen
    '{ki} baut einen Short aus {n} Standbildern …': '{ki} is building a short from {n} stills …',
    'Clip um Moment': 'Clip around moment',
    'Der Schnitt hat sich inzwischen geändert – bitte noch einmal.': 'The cut has changed meanwhile – please try again.',
    'Der Schnitt wird der markierte Moment ({before} s davor bis {after} s danach).': 'The cut becomes the selected moment ({before} s before to {after} s after).',
    'Die Bilder liessen sich nicht lesen.': 'The pictures could not be read.',
    'F8-Marke': 'F8 mark',
    'Gerade nicht möglich – erst die laufende Bearbeitung beenden.': 'Not possible right now – finish the current edit first.',
    'Kein Ladebildschirm am Anfang oder Ende gefunden.': 'No loading screen found at the start or end.',
    'Kein Leerlauf gefunden.': 'No idle stretch found.',
    'Ladebildschirm abschneiden': 'Cut the loading screen',
    'Leerlauf kürzen': 'Trim idle time',
    'Momente': 'Moments',
    'Schickt Standbilder an den gefundenen Momenten (aus Tasten, Spielton und F8-Marken, nur als Zahlen) und den Schnitt an {ki}; {ki} schlägt einen ganzen Short vor – Ausschnitt, Zeitlupe, Titel, Untertitel. Erst „Übernehmen“ ändert den Schnitt. Die Bilder können Spielernamen zeigen.': 'Sends stills at the moments found (from keys, game sound and F8 marks, as numbers only) and the cut to {ki}; {ki} proposes a whole short – range, slow motion, title, subtitles. Only "Apply" changes the cut. The pictures can show player names.',
    'Schneidet Stellen heraus, an denen mindestens {n} s nichts gedrückt war (aus den Eingaben der Aufnahme) – ein Schritt zum Rückgängigmachen.': "Cuts out stretches where nothing was held for at least {n} s (from the recording's inputs) – one undo step.",
    'Sehe mir Anfang und Ende an …': 'Looking at the start and the end …',
    'Short vorschlagen': 'Suggest a short',
    'Sieht sich die ersten und letzten {n} s an und schneidet einen schwarzen Anfang oder ein schwarzes Ende weg – ein Schritt zum Rückgängigmachen.': 'Looks at the first and last {n} s and cuts away a black start or end – one undo step.',
    'laut': 'loud',
    'viele Tasten': 'many keys',
    '{n} Leerlauf-Stelle(n) gekürzt ({seconds} s) – Strg+Z macht es rückgängig.': '{n} idle stretch(es) trimmed ({seconds} s) – Ctrl+Z undoes it.',
    '{n} schwarze Stelle(n) abgeschnitten ({seconds} s) – Strg+Z macht es rückgängig.': '{n} black stretch(es) cut ({seconds} s) – Ctrl+Z undoes it.',
    # 1.46: the overlay editor
    'Anordnen': 'Arrange',
    'Anordnen aktiv – auch im Spiel: Elemente ziehen · Pfeiltasten = fein (Shift = 10 px) · Tab = nächstes Element · Esc = fertig': 'Arranging – in the game too: drag elements · arrow keys = fine (Shift = 10 px) · Tab = next element · Esc = done',
    'Anordnen: alle Elemente mit der Maus ziehen – in der Vorschau und direkt im Spiel. Strg+Mausrad ändert die Grösse, Esc beendet.': 'Arrange: drag every element with the mouse – in the preview and right in the game. Ctrl+wheel changes the size, Esc ends it.',
    'Automatisch: im schwarzen Rand neben dem Spielbild bzw. neben dem DBD-Fenster. Frei platzieren: „Anordnen“ oder eine Schnellposition.': 'Automatic: in the black border beside the game picture or beside the DBD window. To place it freely: “Arrange” or a quick place.',
    'CPU, GPU, RAM': 'CPU, GPU, RAM',
    'Callout-Karte der Map': "The map's callout map",
    'Die Linien in der Vorschau mit „Anordnen“ ziehen – Karte, Systemwerte, Heute und Musik bleiben im Balken dazwischen.': 'Drag the lines in the preview with “Arrange” – map, system values, today and music stay between them in the bar.',
    'Elemente': 'Elements',
    'Entsperren: wieder verschiebbar': 'Unlock: can be moved again',
    'Fokus': 'Focus',
    'Frei platzieren: „Anordnen“, eine Schnellposition oder Vorgabe „eigene Position“.': 'To place it freely: “Arrange”, a quick place or the setting “own position”.',
    'Gesperrt – erst entsperren': 'Locked – unlock it first',
    'Gilt für alle Elemente': 'Applies to every element',
    'Grenzen und Platz': 'Limits and room',
    'Grenzlinie: ziehen, bis wohin die Elemente im Balken reichen': 'Limit line: drag it to where the elements in the bar may reach',
    'Grösse und Deckkraft': 'Size and opacity',
    'Grösse von {name}: Ecke ziehen': 'Size of {name}: drag the corner',
    'Klick auf ein Element wählt es. Mit „Anordnen“: Element ziehen = verschieben (der gestrichelte Rahmen zeigt, wo es landet), an der Ecke ziehen oder Strg+Mausrad = Grösse, Rechtsklick = Menü. Ende mit „Fertig“ oder Esc.': 'A click on an element picks it. With “Arrange”: drag an element = move it (the dashed frame shows where it lands), drag its corner or Ctrl+wheel = size, right click = menu. End with “Done” or Esc.',
    'Klick wählt ein Element · „Anordnen“ schaltet das Verschieben ein – hier und im Spiel': 'A click picks an element · “Arrange” switches moving on – here and in the game',
    'Klick wählt {name}': 'A click picks {name}',
    'Layout für {size}': 'Layout for {size}',
    'Läuft gerade': 'Now playing',
    'Mitte': 'centre',
    'Nach {where} legen (mit Rand)': 'Put it {where} (with a margin)',
    'Runden und Zeit heute': 'Rounds and time today',
    'Schnellposition': 'Quick place',
    'Sperren': 'Lock',
    'Sperren: im Modus „Anordnen“ nicht mehr verschiebbar': 'Lock: no longer moved in “Arrange”',
    'Stil, Abstand, Grenzen': 'Style, gap, limits',
    'Tasten und Gamepad': 'Keys and gamepad',
    'Timer, Bilanz, Server': 'Timer, record, server',
    'Verhalten': 'Behaviour',
    'Zeilen': 'Rows',
    'Zurück an den automatischen Platz (im schwarzen Balken, neben den anderen)': 'Back to the automatic place (in the black bar, beside the others)',
    'eigener Platz': 'own place',
    'eingerastet': 'snapped',
    'graue Linien in den Balken = Grenzen (aus) – eine ziehen schaltet sie ein': 'grey lines in the bars = limits (off) – dragging one switches them on',
    'links Mitte': 'left centre',
    'oben Mitte': 'top centre',
    'rastet an Mitte, Balken und anderen ein (Alt = frei)': 'snaps to the centre, the bars and the others (Alt = free)',
    'rechts Mitte': 'right centre',
    'unten Mitte': 'bottom centre',
    '{name} entsperrt.': '{name} unlocked.',
    '{name} gesperrt – bleibt beim Anordnen, wo es ist.': '{name} locked – stays where it is while arranging.',
    '{name} ist gesperrt – das Schloss in der Liste löst es': '{name} is locked – the lock in the list frees it',
    '{name}: ziehen = verschieben · Ecke oder Strg+Mausrad = Grösse · Rechtsklick = Menü': '{name}: drag = move · corner or Ctrl+wheel = size · right click = menu',
    'Üblicher Platz': 'Usual place',
    '„Overlay testen“ zeigt die Karte sofort, mit „Anordnen“ ziehst du sie hin.': '“Test overlay” shows the map at once, with “Arrange” you drag it there.',
    'Nur die Vorschau: Liste und Einstellungen weg, die Navigation schmal – die ganze Fläche zum Anordnen. Esc oder nochmal klicken beendet es.': 'Only the preview: list and settings away, the navigation narrow – the whole area for arranging. Esc or another click ends it.',
    # 1.48: the game language found by itself (gamelang.py)
    'Englisch':
        'English',
    'Deutsch':
        'German',
    'Französisch':
        'French',
    'Spanisch':
        'Spanish',
    'Spanisch (Mexiko)':
        'Spanish (Mexico)',
    'Italienisch':
        'Italian',
    'Polnisch':
        'Polish',
    'Portugiesisch (Brasilien)':
        'Portuguese (Brazil)',
    'Türkisch':
        'Turkish',
    'Spielsprache selbst erkennen und anhaken':
        'Detect and tick the game language by itself',
    'Spielsprache {lang} erkannt (Banner „{text}“) – automatisch angehakt.':
        'Game language {lang} detected (banner “{text}”) – ticked automatically.',
    'Läuft DBD in einer Sprache, die hier nicht angehakt ist, und passt ein Map-Banner eindeutig zu einer Map in dieser Sprache, hakt Fog Scout sie selbst an – die Karte erscheint dann schon in derselben Runde. Nur am Rundenstart, nie mitten im Match.':
        'If DBD runs in a language not ticked here and a map banner clearly matches a map in that language, Fog Scout ticks it itself – the map then appears in the same round. Only at the start of a round, never mid-match.',
    # 1.49: game languages in other scripts
    'Russisch':
        'Russian',
    'Chinesisch (vereinfacht)':
        'Chinese (Simplified)',
    'Chinesisch (traditionell)':
        'Chinese (Traditional)',
    'Japanisch':
        'Japanese',
    'Koreanisch':
        'Korean',
    'Zuordnen zu':
        'Assign to',
    'Gruppieren nach':
        'Group by',
    'Killer-Perk {n}':
        'Killer perk {n}',
    'Ein Standbild hat keinen Anfang und kein Ende zum Schneiden – seine Länge stellst du unter „Standbild“ ein oder ziehst seinen Rand.':
        'A still has no start or end to cut – set its length under “Still” or drag its edge.',
    '100 % entkommen · leer = weniger als {n} Runden':
        '100 % escaped · empty = fewer than {n} rounds',
    '{row} · {column}: {value} ({n} Runden)':
        '{row} · {column}: {value} ({n} rounds)',
    'Verbindung und Ergebnis':
        'Connection and result',
    'Verbindung':
        'Connection',
    'Killer-Runden':
        'Killer rounds',
    'Survivor-Runden':
        'Survivor rounds',
    'BP ohne':
        'BP without',
    'Perk-Paar':
        'Perk pair',
    'Form':
        'Form',
    'Runde der Sitzung':
        'Round of the session',
    'Ergebnis laut Stats-Seite nach Wochentag und Uhrzeit (Blöcke zu {h} Stunden) – ein Feld braucht mindestens {n} Runden. Darunter dasselbe nach der Stelle der Runde in ihrer Sitzung (eine Sitzung endet nach {m} Minuten ohne Runde): Lässt du nach ein paar Runden nach?':
        "Result from the stats page by weekday and time of day (blocks of {h} hours) – a cell needs at least {n} rounds. Below, the same by the round's place in its session (a session ends after {m} minutes without a round): do you drop off after a few rounds?",
    'Überleben':
        'Survival',
    'Ø überlebt':
        'Ø survived',
    'Gegnerischer Killer':
        'Opposing killer',
    'Wie viel des Matches du als Survivor erlebt hast: deine Zeit im Match geteilt durch die Gesamtdauer laut Stats-Seite (ab Userscript Version 3). Nur Survivor-Matches, die beide Werte kennen.':
        'How much of the match you lived through as survivor: your time in the match divided by the whole match length from the stats page (userscript version 3 or newer). Only survivor matches that know both values.',
    'Ping unter {n} ms':
        'Ping under {n} ms',
    'Ping {lo}–{hi} ms':
        'Ping {lo}–{hi} ms',
    'Ping über {n} ms':
        'Ping over {n} ms',
    'mit Aussetzern':
        'with stalls',
    'ohne Aussetzer':
        'without stalls',
    'Killer – Ø Kills nach Wochentag und Uhrzeit':
        'Killer – Ø kills by weekday and time of day',
    'Survivor – Anteil entkommen nach Wochentag und Uhrzeit':
        'Survivor – share escaped by weekday and time of day',
    'Noch keine Runden mit Ergebnis von der Stats-Seite in dieser Auswahl – Kills und Entkommen kommen von dort (Einstellungen → Match-Daten).':
        'No rounds with a result from the stats page in this selection yet – kills and escapes come from there (Settings → Match data).',
    '{n}. Runde':
        'Round {n}',
    'ab der {n}. Runde':
        'Round {n} and later',
    "Noch keine Survivor-Matches mit Gesamtdauer in dieser Auswahl – die Stats-Seite liefert sie ab Userscript Version 3 (Einstellungen → Match-Daten → Offizielle Match-Daten → „Skript installieren“).":
        "No survivor matches with a total length in this selection yet – the stats page gives it from userscript version 3 on (Settings → Match data → Official match data → \"Install script\").",
    '{share} des Matches':
        '{share} of the match',
    '{n} Survivor-Matches':
        '{n} survivor matches',
    'Killer – Median Wartezeit {per}':
        'Killer – median waiting time {per}',
    'Survivor – Median Wartezeit {per}':
        'Survivor – median waiting time {per}',
    '{when}: Median {time} · {n} Runden':
        '{when}: median {time} · {n} rounds',
    'Keine Wartezeiten dieser Rolle in dieser Auswahl.':
        'No waiting times of this role in this selection.',
    'Zeile FPS (HWiNFO)':
        'Row FPS (HWiNFO)',
    'Punkte-Ansicht': 'Points look',
    'Ringe mit Symbolen': 'Rings with icons',
    'Eine Zeile': 'One line',
    'Balken': 'Bars',
    'Gezählte Punkte je Kategorie (Score Events)': 'Counted points per category (score events)',
    'Zeigt unter dem Timer die Punkte dieser Runde je Kategorie, gezählt aus den Score Events oben rechts (BRU/DEV/HUN/SAC bzw. OBJ/SUR/ALT/BOL, in Tausend; MAX = Kategorie voll).':
        'Shows the points of this round per category below the timer, counted from the score events top right (BRU/DEV/HUN/SAC or OBJ/SUR/ALT/BOL, in thousands; MAX = category full).',
    'Zuletzt auf dieser Map (Datum, Ergebnis)':
        'Last time on this map (date, result)',
    'Serie der laufenden Sitzung (ab 3K / Entkommen)':
        'Streak of the current session (3K+ / escaped)',
    'Zuletzt hier: {date} · {result}':
        'Last here: {date} · {result}',
    'Zuletzt hier: {date}':
        'Last here: {date}',
    '{n} × ENTKOMMEN':
        '{n} × ESCAPED',
    'SERIE ':
        'STREAK ',
    'Zeile in den Systemwerten an/aus: die Bilder pro Sekunde, nur wenn HWiNFO sie misst (gelesen aus HWiNFOs Shared Memory, nie aus dem Spiel). Standard aus.':
        "Row in the system values on/off: frames per second, only when HWiNFO measures them (read from HWiNFO's shared memory, never from the game). Off by default.",
    'Zeigt unter der Bilanz, wann du zuletzt auf dieser Map warst – mit dem Ergebnis, wenn die Runde mit Daten der Stats-Seite verknüpft ist (Kills bzw. entkommen), sonst nur das Datum.':
        'Shows below the record when you last played this map – with the result if the round is linked to data from the stats page (kills or escaped), otherwise only the date.',
    'Eine Zeile „Serie“ in „Heute“: wie viele Siege (Killer, ab 3 Kills) bzw. Escapes (Survivor) in Folge in der laufenden Sitzung – Farming zählt nicht.':
        'A row “Streak” in “Today”: how many wins (killer, from 3 kills) or escapes (survivor) in a row in the current session; farming does not count.',
    # Aufnahmen nachtragen, Marken-Clips, Platz-Prognose, GitHub-Limit
    'GitHub-Limit erreicht – erneut ab {time}':
        'GitHub limit reached – try again from {time}',
    'Platz für ca. {n} Runden':
        'Room for about {n} rounds',
    'Platz für ca. 1 Runde':
        'Room for about 1 round',
    'Aufnahmen nachtragen …':
        'Add missing recordings …',
    'Aufnahmen nachtragen':
        'Add missing recordings',
    'Marken-Clips abbrechen':
        'Stop mark clips',
    'Marken als einzelne Clips speichern':
        'Save marks as separate clips',
    'Während einer Aufnahme wird nichts nachgetragen.':
        'Nothing is added while a recording runs.',
    'Während einer Aufnahme wird nichts nachgetragen – OBS schreibt gerade in den Aufnahmeordner.':
        'Nothing is added while a recording runs – OBS is writing into the recordings folder.',
    'Keine Videos ohne Eintrag gefunden (gesucht: Aufnahmeordner und „Farming“, geschrieben in den letzten {days} Tagen).':
        'No videos without an entry found (searched: recordings folder and “Farming”, written in the last {days} days).',
    '{n} Videos ({size}) im Aufnahmeordner stehen in keiner Aufnahme:\n{list}\n\nAls Aufnahmen ohne Map in die Liste übernehmen? Die Dateien werden nicht umbenannt, und Fog Scout räumt sie nie von selbst auf (weder bei Platzmangel noch nach den Farming-Tagen) – löschen kannst nur du sie, auf der Seite Aufnahmen.':
        '{n} videos ({size}) in the recordings folder belong to no recording:\n{list}\n\nAdd them to the list as recordings without a map? The files are not renamed, and Fog Scout never cleans them up by itself (neither when room is short nor after the farming days) – only you can delete them, on the Recordings page.',
    'Nachtragen':
        'Add',
    'Marken-Clips: {done} von {total} …':
        'Mark clips: {done} of {total} …',
    'Marken-Clips werden abgebrochen …':
        'Stopping mark clips …',
    'Marken-Clips werden vorbereitet …':
        'Preparing mark clips …',
    'Marken-Clips fehlgeschlagen: {error}':
        'Mark clips failed: {error}',
    'Marken-Clips: {made} gespeichert, {there} schon vorhanden, {failed} fehlgeschlagen.':
        'Mark clips: {made} saved, {there} already there, {failed} failed.',
    'Aufnahmen nachgetragen: {n}':
        'Recordings added: {n}',
    'Nichts nachgetragen – die Dateien sind nicht mehr da oder schon in der Liste.':
        'Nothing added – the files are gone or already in the list.',
    'Sucht im Aufnahmeordner (und in „Farming“) nach Videos der letzten 30 Tage, die in keiner Aufnahme stehen – z. B. OBS-eigene Namen oder Reste nach einem Absturz – und übernimmt sie nach einer Rückfrage als Aufnahmen ohne Map. Nichts wird umbenannt oder gelöscht.':
        "Looks in the recordings folder (and in “Farming”) for videos of the last 30 days that belong to no recording – e.g. OBS's own names or leftovers after a crash – and, after asking, adds them as recordings without a map. Nothing is renamed or deleted.",
    'Hält „Marken als einzelne Clips speichern“ nach dem Clip an, der gerade geschnitten wird; fertige Clips bleiben.':
        'Stops “Save marks as separate clips” after the clip being cut now; finished clips stay.',
    'Schneidet zu jeder F8-Marke der Runde einen Clip (Länge wie der Sofort-Clip, bis zur Marke, ohne neu zu kodieren) in den Ordner „Clips“. Marken, deren Clip schon da ist, werden übersprungen.':
        'Cuts one clip per F8 mark of the round (as long as the instant clip, up to the mark, without re-encoding) into the “Clips” folder. Marks whose clip is already there are skipped.',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Bildschirm scannen“ ({keys}) sucht den Map-Namen auf dem Bildschirm.':
        'No map banner detected since the match began – “Scan screen” ({keys}) looks for the map name on the screen.',
    'Seit dem Matchbeginn kein Map-Banner erkannt – „Scannen“ im Steuerfenster sucht den Map-Namen auf dem Bildschirm.':
        'No map banner detected since the match began – “Scan” in the control window looks for the map name on the screen.',
    'Map nicht erkannt':
        'Map not detected',
    'Wartezeit gegen EST.':
        'Wait vs. EST.',
    'Median Abweichung':
        'Median difference',
    'Innerhalb ±1 min':
        'Within ±1 min',
    'Echte Wartezeit minus die Schätzung „EST.“, die DBD beim Start der Suche zeigt: + = länger gewartet als geschätzt. Nur Runden, deren Suche das Programm gesehen hat.':
        'Real wait minus the estimate “EST.” DBD shows when the search starts: + = waited longer than estimated. Only rounds whose search the program saw.',
    'Ladezeit':
        'Loading time',
    'Ø Ladezeit':
        'Avg. loading',
    'Von der gefundenen Lobby bis zum Ende des Ladebildschirms (mit dem Warten in der Lobby) – nur wenn das Programm beides gesehen hat. Custom Games haben keine Ladezeit.':
        'From the lobby found to the end of the loading screen (including the wait in the lobby) – only when the program saw both. Custom games have no loading time.',
    'Noch keine Runde mit Wartezeit und EST. in dieser Auswahl.':
        'No round with a waiting time and EST. in this selection yet.',
    'Noch keine Ladezeiten in dieser Auswahl.':
        'No loading times in this selection yet.',
    'Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde':
        'Notify when no map banner was recognised after the match began',
    'Kommt eine Minute nach dem Ladebildschirm kein Map-Banner, sagt Fog Scout einmal je Runde, wie du mit „Bildschirm scannen“ nachhilfst – mit Ton und Meldung, auch wenn DBD im Vordergrund ist; nie in Custom Games.':
        'If no map banner comes a minute after the loading screen, Fog Scout says once per round how to help with “Scan screen” – with sound and notification, even with DBD in front; never in custom games.',
    # 1.57: the other survivors' loadouts
    'Als Survivor zeigt Dead by Daylight im Pausenmenü (Esc), was die anderen Survivor mitnehmen. Fog Scout liest das nur aus dem Bild, solange das Menü offen ist (ein paar Blicke je Runde), und zeigt die Perks danach als Raute neben jedem Mitspieler – Item und Add-ons auf Wunsch daneben. Als Killer zeigt das Menü nur die Opfergaben der Survivor – die stehen dann neben ihnen. Nichts wird gespeichert oder gesendet; Spielernamen liest es nur, um gleich aussehende Survivor auseinanderzuhalten, und nur im Arbeitsspeicher. Einmal kurz Esc drücken reicht.':
        "As a survivor, Dead by Daylight's pause menu (Esc) shows what the other survivors bring. Fog Scout reads this from the picture only, while the menu is open (a few looks per round), and then shows the perks as a diamond beside each teammate – item and add-ons beside them if you like. As the killer the menu shows only the survivors' offerings – those then appear beside them. Nothing is saved or sent; player names are read only to tell alike-looking survivors apart, and only in memory. Pressing Esc once briefly is enough.",
    'Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder gesendet.':
        "Press Esc once during the match – Fog Scout reads the other survivors' loadouts (as the killer their offerings) from the menu's picture and then shows them beside them. Nothing is saved or sent.",
    'Opfergabe neben den Perks':
        'Offering beside the perks',
    'Item und Add-ons neben den Perks':
        'Item and add-ons beside the perks',
    'LOADOUTS':
        'LOADOUTS',
    'Loadouts':
        'Loadouts',
    'Loadouts der Mitspieler':
        "Teammates' loadouts",
    'Loadouts der Mitspieler aus dem Menü gelesen ({n} Perks).':
        "Teammates' loadouts read from the menu ({n} perks).",
    'Opfergaben der Survivor aus dem Menü gelesen ({n}).':
        "Survivors' offerings read from the menu ({n}).",
    'Neben der Survivor-Liste':
        'Beside the survivor list',
    'Perks der Mitspieler':
        "Teammates' perks",
    # 1.57.3: the loadouts' look
    'In einer Reihe':
        'In one row',
    'Bild aus dem Menü (wie im Spiel)':
        'Picture from the menu (as in the game)',
    'Erkannte Perks (eigene Icons)':
        'Recognised perks (own icons)',
    'Raute (2×2)':
        'Diamond (2×2)',
    'Unter dem Namen':
        'Below the name',
    'Neben der Liste stehen die Perks als Raute, unter dem Namen in einer Reihe; die Darstellung ist an einer eigenen Position wählbar.':
        'Beside the list the perks are a diamond, below the name a row; the appearance can be chosen at a position of your own.',
    # 1.57.4: offerings
    'Die Opfergabe als kleines Sechseck neben den Perks, eine verdeckte als „?“. Als Killer zeigen die Loadouts nur die Opfergaben der Survivor – ohne dieses Häkchen dann nichts.':
        'The offering as a small hexagon beside the perks, a hidden one as "?". As the killer the loadouts show only the survivors\' offerings – without this tick nothing then.',
    'Das Item und seine zwei Add-ons als kleine Felder neben den Perks.':
        'The item and its two add-ons as small squares beside the perks.',
    # 1.57.49: on / off switches of the overlay elements
    'Ein oder aus':
        'On or off',
    'Ein – zum Ausschalten klicken':
        'On – click to switch off',
    'Aus – zum Einschalten klicken':
        'Off – click to switch on',
    'Infos im Overlay eingeblendet.':
        'Info shown in the overlay.',
    'Infos im Overlay ausgeblendet.':
        'Info hidden in the overlay.',
    'Neustart gerade nicht möglich: eine Runde läuft, OBS nimmt auf oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        'Cannot restart right now: a round is running, OBS is recording or a clip is being saved. Try again afterwards.',
    "Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS zeigt DBD nicht mehr: DBD oder OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ einstellen.":
        "Recording is black – only the overlay, no game picture ({n}. round in a row): {file}. OBS no longer shows DBD: restart DBD or OBS, and choose “Windowed Fullscreen” under Graphics in DBD.",
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das laufende Spiel auf – ein hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS neu starten.':
        'Recording shows only a still picture ({n}. round in a row): {file}. OBS is not recording the running game – a hung or a different window (e.g. the launcher): restart DBD or OBS.',
    'Alle Einstellungen auf die Auslieferung zurücksetzen? Runden, Match-Daten, eigene Bilder und Notizen bleiben; die bisherigen Einstellungen werden vorher unter backup gesichert (ohne Zugangsdaten). Das Programm startet danach neu.':
        'Reset every setting to the delivered state? Rounds, match data, own pictures and notes stay; the current settings are saved under backup first (without credentials). The program restarts afterwards.',
    'settings.json: unpassende Werte durch Standardwerte ersetzt: {names}.':
        'settings.json: values that did not fit were replaced by the defaults: {names}.',
    'Einstellungen auf Standard zurücksetzen? Die alte Datei bleibt als settings.json.broken erhalten. Danach Fog Scout neu starten.':
        'Reset the settings to the defaults? The old file is kept as settings.json.broken. Then start Fog Scout again.',
    'Die Einstellungen konnten nicht zurückgesetzt werden.':
        'The settings could not be reset.',
    'Die Einstellungen konnten nicht gesichert werden – nichts zurückgesetzt ({error}).':
        'The settings could not be saved – nothing was reset ({error}).',
    'Einstellungen vor dem Zurücksetzen gesichert: {name}':
        'Settings saved before the reset: {name}',
    'Mit OBS nimmt Fog Scout jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'With OBS, Fog Scout records every round by itself and names it after the map and your role. F8 saves a clip, the editor cuts it.',
    # 1.57.73: the overlay element "Diagramme" (charts.py, app_charts.py)
    'Altruismus':
        'Altruism',
    'BLOODPOINTS':
        'BLOODPOINTS',
    'Bilanz auf dieser Map':
        'Record on this map',
    'Bloodpoints bis zur Obergrenze':
        'Bloodpoints up to the cap',
    'Brutalität':
        'Brutality',
    'CPU':
        'CPU',
    'CPU-Last':
        'CPU load',
    'DIAGRAMME':
        'CHARTS',
    'DIESE MAP':
        'THIS MAP',
    'Deine Runden auf der Map dieser Runde in derselben Rolle: als Killer wie oft 0 bis 4 Kills, als Survivor tot oder entkommen.':
        "Your rounds on this round's map in the same role: as the killer how often 0 to 4 kills, as a survivor dead or escaped.",
    'Der zuletzt in der Lobby gelesene Bloodpoint-Stand als Balken bis zur Obergrenze von 5 Millionen.':
        'The bloodpoint balance read last in the lobby as a bar up to the cap of 5 million.',
    'Diagramme':
        'Charts',
    'Die Auslastung des Prozessors in den letzten zehn Minuten.':
        'The processor load over the last ten minutes.',
    'Die FPS der letzten zehn Minuten – nur, wenn HWiNFO läuft (wie bei den Systemwerten).':
        'The FPS of the last ten minutes – only while HWiNFO runs (as with the system values).',
    'Die Kills jeder Killer-Runde von heute, die neueste hell – aus den Match-Daten der Stats-Seite.':
        "The kills of every killer round today, the newest light – from the stats page's match data.",
    'Die Temperatur der Grafikkarte in den letzten zehn Minuten.':
        'The graphics card\'s temperature over the last ten minutes.',
    'Die oben rechts gezählten Punkte je Kategorie deiner Rolle, voll bei 10 000 – braucht das Zählen der Punkte (Einstellungen → Erkennung).':
        'The points counted top right per category of your role, full at 10,000 – needs point counting (Settings → Detection).',
    'Dunkle Fläche hinter den Diagrammen':
        'Dark area behind the charts',
    'Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Diagrammen.':
        'A half-transparent dark area with round corners behind the charts.',
    'LETZTE 10':
        'LAST 10',
    'FPS':
        'FPS',
    'FPS-Verlauf (HWiNFO)':
        'FPS over time (HWiNFO)',
    'Letzte 10 Runden (gut, mittel, schlecht)':
        'Last 10 rounds (good, middling, bad)',
    'GPU':
        'GPU',
    'Grün: als Killer 3 Kills oder mehr bzw. als Survivor entkommen, grau: 2 Kills, rot: weniger bzw. gestorben, leerer Ring: noch ohne Match-Daten.':
        'Green: 3 kills or more as the killer, escaped as a survivor; grey: 2 kills; red: fewer, or died; empty ring: no match data yet.',
    'Hinterlist':
        'Deviousness',
    'Höchstens {n} Diagramme auf einmal – mehr passt nicht in den Balken.':
        'At most {n} charts at once – more do not fit in the bar.',
    'Jäger':
        'Hunter',
    'KILLS HEUTE':
        'KILLS TODAY',
    'Kills heute je Runde (Killer)':
        'Kills today per round (killer)',
    'Kühnheit':
        'Boldness',
    'Opferung':
        'Sacrifice',
    'PUNKTE':
        'POINTS',
    'Ping, Punkte, Kills …':
        'Ping, points, kills …',
    'Punkte dieser Runde je Kategorie':
        'Points of this round per category',
    'RUNDENZEIT':
        'ROUND TIME',
    'Rundenzeit gegen den Schnitt der Map':
        "Round time against the map's average",
    'SUCHE HEUTE':
        'SEARCH TODAY',
    'Schnitt':
        'Average',
    'Suchzeit heute je Runde':
        'Search time today per round',
    'Welche Diagramme':
        'Which charts',
    'Wie lange die Runde schon läuft, neben der durchschnittlichen Dauer deiner Runden auf dieser Map.':
        'How long the round has run, next to the average length of your rounds on this map.',
    'Wie lange die Suche in der Lobby vor jeder Runde heute gedauert hat.':
        'How long the search in the lobby took before each round today.',
    'Ziel':
        'Objective',
    'entk.':
        'esc.',
    'jetzt':
        'now',
    '{w} von {n}':
        '{w} of {n}',
    'Ø {n}':
        'avg. {n}',
    'Ø {t}':
        'avg. {t}',
    # 1.57.74: looks and density of the charts
    'Dichte':
        'Density',
    'Kartentisch':
        'Map table',
    'Glas':
        'Glass',
    'Kompakt (eine Zeile je Diagramm)':
        'Compact (one row per chart)',
    'Normal (Diagramm unter dem Titel)':
        'Normal (chart below the title)',
    'Aussehen':
        'Look',
    # 1.57.75: views of the system values (sysview)
    'Zeilen (wie bisher)':
        'Rows (as before)',
    'Kurven (FPS, GPU, CPU)':
        'Curves (FPS, GPU, CPU)',
    'Messleisten':
        'Meter bars',
    'Zwei Zeilen (kompakt)':
        'Two lines (compact)',
    'gedrosselt':
        'throttled',
    # 1.57.76: the overview follows the game, columns "Betrieb"
    'Aufnahmen öffnen':
        'Open recordings',
    'Custom Game – Lobby':
        'Custom game – lobby',
    'Dead by Daylight läuft nicht':
        'Dead by Daylight is not running',
    'Fenster':
        'Window',
    'Map erkannt':
        'Map detected',
    'Platz':
        'Space',
    'Runde beendet':
        'Round over',
    'Spielsprachen':
        'Game languages',
    'Suche läuft':
        'Searching',
    'Wartet auf das Map-Banner':
        'Waiting for the map banner',
    'heiss':
        'hot',
    'im grünen Bereich':
        'all fine',
    'keine Werte ohne Spiel':
        'no readings without the game',
    'warm':
        'warm',
    'Öffnet die Seite Aufnahmen mit deinen Runden, Clips und Screenshots.':
        'Opens the page Recordings with your rounds, clips and screenshots.',
    'Details':
        'Details',
    'Verlauf – Runden pro Stunde':
        'Trend – rounds per hour',
    'Verlauf – Runden pro Tag':
        'Trend – rounds per day',
    'Verlauf – Runden pro Woche':
        'Trend – rounds per week',
    'Wann du spielst – Runden nach Wochentag und Uhrzeit':
        'When you play – rounds by weekday and time of day',
    '{row} · {column}: {n} Runden':
        '{row} · {column}: {n} rounds',
    '{when}: {n} Runden':
        '{when}: {n} rounds',
    'Öffnet die ausführliche Ansicht dazu.':
        'Opens the detailed view of this.',
    'Dunkel (Hens)':
        'Dark (Hens)',
    'Die dunklen Karten von hens333.com (Lethia und diesermerlin), wie sie dort stehen – gilt auch im Spiel. Eigene Bilder und Maps ohne dunkle Karte nehmen „Dunkel“.':
        'The dark maps of hens333.com (Lethia and diesermerlin) as they are there – also applies in the game. Own pictures and maps without a dark map take “Dark”.',
    'Öffnet das Log.':
        'Opens the log.',
    'Navigation ausklappen':
        'Open the navigation',
    'Navigation einklappen (nur Symbole)':
        'Fold the navigation (icons only)',
    'Zurück zu {page}':
        'Back to {page}',
    'Öffnet die Seite {page}.':
        'Opens the page {page}.',
    'Öffnet den Rechner: Reparatur-, Heil- und andere Zeiten aus Perks, Items und Add-ons.':
        'Opens the calculator: repair, healing and other times from perks, items and add-ons.',
    'Schliesst die gewählte Map (Esc).':
        'Closes the chosen map (Esc).',
    'Kacheln':
        'Tiles',
    'Liste':
        'List',
    'Hell':
        'Light',
    'Über':
        'About',
    'Über Fog Scout':
        'About Fog Scout',
    'Farbthema „Kartentisch“':
        'Colour theme “Map table”',
    'Ein eigener Look: dunkelgrüne Flächen, papierfarbene Schrift, bernsteinfarbener Akzent. Ein Farbfeld oben wählt wieder den normalen Look mit dieser Farbe.':
        'A look of its own: dark green surfaces, paper-coloured text, amber accent. A colour square above brings back the normal look with that colour.',
    'Stand der Verbindungen':
        'State of the connections',
    'Einrichten':
        'Set up',
    'Map A–Z':
        'Map A–Z',
    'Grösste zuerst':
        'Largest first',
    'Sortierung':
        'Order',
    'Häufigste Maps – letzte {n} Tage':
        'Most played maps – last {n} days',
    'Kills der letzten Killer-Runden':
        'Kills of the last killer rounds',
    'Rollen – letzte {n} Tage':
        'Roles – last {n} days',
    'Wann du spielst – letzte {n} Tage':
        'When you play – last {n} days',
    'ohne Rolle':
        'no role',
    '{when} · {who} · {map}: {n} Kills':
        '{when} · {who} · {map}: {n} kills',
    'Öffnet den Clip im grossen Editor – gleicher Bereich, gleiche Stelle.':
        'Opens the clip in the large editor – same range, same position.',
    'Add-on {n}':
        'Add-on {n}',
    'Beispiel laden':
        'Load an example',
    'Einsetzen':
        'Put in',
    'Für alle übernehmen':
        'Use for all',
    'Perk {n}':
        'Perk {n}',
    'Setzt diesen Perk in den ersten freien Platz des Builds, für den er vorgeschlagen ist.':
        'Puts this perk into the first free place of the build it is proposed for.',
    'Füllt den Rechner mit einem üblichen Fall (vier Survivor an den Generatoren gegen einen Killer) – zum Ausprobieren. Die jetzige Auswahl geht dabei verloren.':
        'Fills the calculator with a common case (four Survivors on the Generators against a Killer) – to try it out. The present choice is lost.',
    'Dreht diese Karte um 90° im Uhrzeigersinn (für die Map gemerkt).':
        'Turns this map by 90° clockwise (remembered for the map).',
    'Ein eigenes Bild für diese Map wählen – das mitgelieferte bleibt erhalten.':
        'Choose a picture of your own for this map – the one that came with the program stays.',
    'Öffnet die Statistik.':
        'Opens the statistics.',
    'Alle zeigen':
        'Show all',
    'Setzt alle Filter dieser Zeile zurück – alle Aufnahmen bzw. Clips sind wieder zu sehen. Sortierung und Ansicht bleiben.':
        'Resets every filter of this row – all recordings or clips are shown again. The order and the view stay.',
    'Die Kachel davor abspielen.':
        'Play the tile before.',
    'Die nächste Kachel abspielen.':
        'Play the next tile.',
    'Schliesst den Spieler.':
        'Closes the player.',
    'Kein Vorschaubild':
        'No preview picture',
    'Bild wird erstellt …':
        'Making the picture …',
    'Vorschaubild folgt nach der Runde':
        'The preview picture follows after the round',
    'Einrichtung fortsetzen':
        'Continue the setup',
    'Zurück zum Einrichtungs-Assistenten, an die Stelle, an der du ihn verlassen hast.':
        'Back to the setup assistant, at the step where you left it.',
    'Zum vorherigen / nächsten Schnitt':
        'To the previous / next cut',
    'Klicken klappt diesen Abschnitt ein oder aus.':
        'Click to fold or unfold this section.',
    'Klicken und eine Zeit eintippen, Enter springt hin – z. B. 1:23.5, 83, +5 oder -2 (relativ). Esc bricht ab.':
        'Click and type a time, Enter jumps there – e.g. 1:23.5, 83, +5 or -2 (relative). Esc cancels.',
    '„{text}“ ist keine Zeit – z. B. 1:23.5, 83 oder +5.':
        '“{text}” is not a time – e.g. 1:23.5, 83 or +5.',
    # 1.57.111
    "Timer":
        "Timers",
    "TIMER":
        "TIMER",
    "Timer {n}":
        "Timer {n}",
    "Countdowns per Hotkey":
        "Countdowns by hotkey",
    "Dunkle Fläche hinter den Timern":
        "Dark area behind the timers",
    "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Timern.":
        "A half-transparent dark area with round corners behind the timers.",
    "Eigener Timer":
        "Own timer",
    "Sekunden":
        "Seconds",
    "Timer 1 starten":
        "Start timer 1",
    "Timer 2 starten":
        "Start timer 2",
    "Timer 3 starten":
        "Start timer 3",
    "Timer 4 starten":
        "Start timer 4",
    "Timer zurücksetzen":
        "Reset timers",
    "Ton, wenn ein Timer abgelaufen ist":
        "Sound when a timer has run out",
    "Spielt den Windows-Hinweiston, sobald ein Timer bei 0:00 ankommt – nur auf diesem PC, nichts geht ans Spiel.":
        "Plays the Windows notification sound as soon as a timer reaches 0:00 – only on this PC, nothing goes to the game.",
    "UNHOOK":
        "UNHOOK",
    "Unhook-Schutz (alle Survivor)":
        "Unhook protection (every Survivor)",
    "Chase starten/stoppen":
        "Start/stop chase",
    "Chase zurücksetzen":
        "Reset chase",
    "Chase: andere Seite":
        "Chase: other side",
    "GEGNER":
        "OPPONENT",
    "ICH":
        "ME",
    "{n} Chases · längste {time}":
        "{n} chases · longest {time}",
    "Ø Chase":
        "Avg chase",
    "Beste Serie mit einem Killer":
        "Best streak with one killer",
    "Letzte Runde ({map}) als Niederlage gezählt.":
        "Last round ({map}) counted as a loss.",
    "Gemerkt für die letzte Runde ({map}). Farming-Runden und Custom Games zählen aber in keiner Serie.":
        "Noted for the last round ({map}). Farming rounds and custom games count in no streak, though.",
    "Letzte Runde ({map}) als Sieg gezählt.":
        "Last round ({map}) counted as a win.",
    "Noch keine Runde gespeichert – Sieg/Niederlage zählt erst nach dem Rundenende.":
        "No round saved yet – a win or loss counts only after the round has ended.",
    "Runde gewonnen":
        "Round won",
    "Runde verloren":
        "Round lost",
    "Serie mit diesem Killer bzw. als Survivor (Sieg ab 3K)":
        "Streak with this killer or as survivor (win from 3K)",
    "Sieg-Serie (Killer)":
        "Win streak (killer)",
    "Sieg-Serie {n}":
        "Win streak {n}",
    "Zeigt unter dem Timer die aktuelle Serie und den Rekord mit dem Killer dieser Runde bzw. als Survivor – aus den Daten der Stats-Seite oder, solange die fehlen, aus deinen Hotkeys „Runde gewonnen/verloren“.":
        "Shows below the timer the current streak and the record with this round's killer or as survivor – from the stats page's data or, while that is missing, from your hotkeys \"Round won/lost\".",
    "{n} × SIEG":
        "{n} × WIN",
    "{who}: Serie {n} · Rekord {best}":
        "{who}: streak {n} · record {best}",
    "Die Namen genau wie in OBS. Gewechselt wird nur zwischen diesen beiden Szenen – zeigt OBS gerade eine andere (z. B. eine Pause-Szene), bleibt sie stehen. Geht auch ohne eingeschaltete Aufnahmen.":
        "The names exactly as in OBS. Only these two scenes are switched between – if OBS shows another one right now (e.g. a pause scene), it stays. Works without recordings switched on, too.",
    "OBS-Szene mit dem Spiel wechseln":
        "Switch the OBS scene with the game",
    "OBS-Szene nicht gewechselt: {error}":
        "OBS scene not switched: {error}",
    "Schaltet OBS beim Matchbeginn auf deine Match-Szene und danach zurück auf die Lobby-Szene – nur zwischen den beiden Szenen, die du hier nennst.":
        "Switches OBS to your match scene when the match begins and back to the lobby scene afterwards – only between the two scenes you name here.",
    "Szene Lobby/Menü":
        "Scene lobby/menu",
    "Szene im Match":
        "Scene in the match",
    "Gewürfelt – {text}":
        "Shuffled – {text}",
    "Killer würfeln":
        "Shuffle killer",
    "Killer-Perks":
        "Killer perks",
    "Killer-Perks würfeln":
        "Shuffle killer perks",
    "Killer-Runde: noch {n} von {total} – jeder kommt einmal dran, dann beginnt sie neu.":
        "Killer round: {n} of {total} left – each has one turn, then it starts over.",
    "Noch nichts gewürfelt.":
        "Nothing shuffled yet.",
    "Survivor-Perks":
        "Survivor perks",
    "Survivor-Perks würfeln":
        "Shuffle survivor perks",
    "Wählt zufällig einen Killer – keiner kommt zweimal, bevor alle einmal dran waren. Nur eine Anzeige, im Spiel wird nichts gewählt.":
        "Picks a random killer – none comes twice before all had their turn. Only shown here, nothing is chosen in the game.",
    "Wählt zufällig vier Killer-Perks aus allen Perks des Spiels.":
        "Picks four random killer perks from all perks of the game.",
    "Wählt zufällig vier Survivor-Perks aus allen Perks des Spiels.":
        "Picks four random survivor perks from all perks of the game.",
    "Würfeln":
        "Shuffle",
    "HAKEN":
        "HOOKS",
    "Hook-Stufen der Survivor in der Karte (als Killer)":
        "Survivors' hook stages in the card (as killer)",
    "Unhook-Timer beim Abhängen automatisch starten":
        "Start the unhook timers automatically on an unhook",
    "Chase-Uhr bei einem Down automatisch stoppen":
        "Stop the chase clock automatically on a down",
    "Dafür liest Fog Scout während der Runde DBDs Survivor-Liste links im Bild: nur Bildschirmpixel dieser Liste (Symbole und Striche, keine Namen), nichts aus dem Spiel selbst. Ein Wechsel zählt nach zwei gleichen Blicken, also nach etwa einer Sekunde. Gilt für DBDs übliche HUD-Grösse.":
        "For this Fog Scout reads DBD's survivor list at the left of the picture during the round: only screen pixels of that list (symbols and strokes, no names), nothing from the game itself. A change counts after two equal looks, i.e. after about a second. Works at DBD's usual HUD size.",
    "Zeigt als Killer eine Zeile mit der Hook-Stufe jedes Survivors (0, 1, 2; x = tot), gelesen von den Strichen in DBDs Survivor-Liste.":
        "As killer, shows a row with each survivor's hook stage (0, 1, 2; x = dead), read from the strokes in DBD's survivor list.",
    "Startet jeden Timer-Platz mit „Unhook-Schutz“, sobald ein Survivor vom Haken kommt – erkannt an DBDs Survivor-Liste, etwa eine Sekunde später.":
        "Starts every timer slot set to “Unhook protection” as soon as a survivor comes off the hook – seen in DBD's survivor list, about a second later.",
    "Stoppt die laufende 1v1-Chase-Uhr, sobald ein Survivor in DBDs Survivor-Liste am Boden liegt – wie der Hotkey „Chase starten/stoppen“.":
        "Stops the running 1v1 chase clock as soon as a survivor is on the ground in DBD's survivor list – like the hotkey “Start/stop chase”.",
    "1v1":
        "1v1",
    "Chase-Uhr mit Spielstand":
        "Chase clock with score",
    "Oben in der Mitte":
        "Top centre",
    "SCORE":
        "SCORE",
    "Namen":
        "Names",
    "1v1-Anzeigetafel im Spiel zeigen":
        "Show the 1v1 scoreboard in the game",
    "Anzeigetafel":
        "Scoreboard",
    "Aus – der Schalter oben (oder „1v1“ in der Overlay-Liste) schaltet die Chase-Uhr ein.":
        "Off – the switch above (or \"1v1\" in the overlay list) turns the chase clock on.",
    "Chase-Uhr für 1v1 – Zeiten, Spielstand und Anzeigetafel im Spiel":
        "Chase clock for 1v1 – times, score and the scoreboard in the game",
    "Leer = „ICH“ und „GEGNER“. Höchstens 12 Zeichen je Name.":
        "Empty = \"ME\" and \"OPPONENT\". At most 12 characters per name.",
    "Namen, Spielstand, Hotkeys und das automatische Stoppen stehen auf der Seite „1v1“ links in der Navigation.":
        "Names, score, hotkeys and the automatic stop are on the page \"1v1\" in the navigation on the left.",
    "Platz und Grösse im Overlay …":
        "Place and size in the overlay …",
    "Zeigt die 1v1-Anzeigetafel oben im Spielbild und schaltet die Chase-Uhr mit ihren Hotkeys ein.":
        "Shows the 1v1 scoreboard at the top of the game picture and turns the chase clock and its hotkeys on.",
    "Öffnet die Seite Overlay mit dem Element „1v1“ – dort stehen Platz, Grösse und Deckkraft.":
        "Opens the Overlay page with the element \"1v1\" – place, size and opacity are there.",
    "Startet die Chase der markierten Seite oder stoppt sie – wie der Hotkey.":
        "Starts the marked side's chase or stops it – like the hotkey.",
    "Gibt die Uhr an die andere Seite weiter; eine laufende Chase wird vorher gestoppt.":
        "Hands the clock to the other side; a running chase is stopped first.",
    "Setzt beide Zeiten und den Spielstand auf null.":
        "Sets both times and the score to zero.",
    "Timer im Spiel":
        "Timers in the game",
    "1v1-Anzeigetafel":
        "1v1 scoreboard",
    "Countdowns für Unhook-Schutz und Perks – starten, zurücksetzen, Tasten":
        "Countdowns for unhook protection and perks – start, reset, keys",
    "Countdowns":
        "Countdowns",
    "Timer-Karte im Spiel zeigen":
        "Show the timers card in the game",
    "Aus – der Schalter oben (oder „Timer“ in der Overlay-Liste) schaltet die Timer ein.":
        "Off – the switch above (or \"Timers\" in the overlay list) turns the timers on.",
    "Zeigt die Timer-Karte im Spiel und schaltet die Timer-Hotkeys ein.":
        "Shows the timers card in the game and turns the timer hotkeys on.",
    "Startet diesen Timer (neu) – wie sein Hotkey.":
        "Starts this timer (again) – like its hotkey.",
    "Setzt alle Timer zurück – wie der Hotkey.":
        "Resets all timers – like the hotkey.",
    "Automatik":
        "Automation",
    "Erkennung und Aufnahme":
        "Detection and recording",
    "Im Spiel sichtbar":
        "Visible in the game",
    "Was jeder Timer zählt, die Tasten, der Ton und das automatische Starten stehen auf der Seite „Timer“ links in der Navigation.":
        "What each timer counts, the keys, the sound and the automatic start are on the page \"Timers\" in the navigation on the left.",
    "Platz und Aussehen im Overlay …":
        "Place and look in the overlay …",
    "Öffnet die Seite Overlay mit dem Element „Timer“ – dort stehen Platz, Grösse, Deckkraft und Aussehen der Karte.":
        "Opens the Overlay page with the element \"Timers\" – the card's place, size, opacity and look are there.",
    "WIN":
        "WIN",
    "LOSE":
        "LOSE",
    "W":
        "W",
    "L":
        "L",
    "Runden noch nicht abgeglichen – die Seite zeigt nur die letzten 30":
        "rounds not synced yet – the page shows only the last 30",
    "Abgleichen …":
        "Sync …",
    "Abgleichen":
        "Sync",
    "Erinnern, wenn viele Runden noch nicht von der Stats-Seite abgeglichen sind":
        "Remind me when many rounds are not synced from the stats page yet",
    "Die Stats-Seite zeigt nur die letzten 30 Matches – ältere fehlen später für immer. Etwa 15 s nachdem DBD geschlossen wurde, erinnert Fog Scout einmal, wenn seit dem letzten Abgleich 20 oder mehr Runden dazugekommen sind. Nur mit eingerichteten Match-Daten.":
        "The stats page shows only the last 30 matches – older ones are lost for good later. About 15 s after DBD was closed, Fog Scout reminds you once if 20 or more rounds were added since the last sync. Only with match data set up.",
    "Öffnet die Stats-Seite im Browser; das Userscript speichert die Matches. Solange DBD läuft, öffnet sie sich nie – dann erst nach dem Spiel.":
        "Opens the stats page in the browser; the userscript saves the matches. It never opens while DBD is running – only after the game.",
    "{n} Runden seit dem letzten Abgleich fehlen hier noch – nach dem Spiel die Stats-Seite öffnen (Übersicht → „Abgleichen …“).":
        "{n} rounds since the last sync are still missing here – open the stats page after the game (Overview → \"Sync …\").",
    "{n} Runden fehlen noch auf der Stats-Seite – sie zeigt nur die letzten 30. Auf der Übersicht „Abgleichen …“ klicken, damit das Userscript sie speichert.":
        "{n} rounds are still missing from the stats page – it shows only the last 30. Click \"Sync …\" on the overview so the userscript saves them.",
    "Die Stats-Seite öffnet sich nie, während Dead by Daylight läuft. Nach dem Spiel noch einmal auf „Abgleichen …“ klicken – oder in Einstellungen → Match-Daten „Stats-Seite öffnen, wenn DBD beendet wird“ einschalten.":
        "The stats page never opens while Dead by Daylight is running. Click \"Sync …\" again after the game – or switch on \"Open the stats page when DBD is closed\" in Settings → Match data.",
    "Ergebnis von Hand:":
        "Result by hand:",
    "Gewonnen":
        "Won",
    "Verloren":
        "Lost",
    "Als gewonnen zählen":
        "Count as won",
    "Als verloren zählen":
        "Count as lost",
    "{n} Runden als gewonnen gezählt.":
        "{n} rounds counted as won.",
    "{n} Runden als verloren gezählt.":
        "{n} rounds counted as lost.",
    "{n} Runden ohne eigenes Ergebnis.":
        "{n} rounds without an own result.",
    "Sieg (von Hand)":
        "Win (by hand)",
    "Niederlage (von Hand)":
        "Loss (by hand)",
    "{result} (laut Liste)":
        "{result} (per the list)",
    "Als Farming-Gegner":
        "As farming partner",
    "Nicht mehr Farming-Gegner":
        "No longer a farming partner",
    "Zählt die markierten Runden als gewonnen, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "Counts the marked rounds as won as long as the stats page knows no result – for streaks and \"Today\". Clicking again takes it back.",
    "Zählt die markierten Runden als verloren, solange die Stats-Seite kein Ergebnis kennt – für Serien und „Heute“. Noch einmal klicken nimmt es zurück.":
        "Counts the marked rounds as lost as long as the stats page knows no result – for streaks and \"Today\". Clicking again takes it back.",
    "Spielt die Aufnahme der markierten Runde im Standard-Videoplayer ab.":
        "Plays the marked round's recording in the default video player.",
    "Zeigt die Aufnahme der Runde, aus der dieser Clip stammt, im Reiter „Runden“.":
        "Shows the recording of the round this clip comes from in the tab \"Rounds\".",
    "Jede Runde mit den markierten Charakteren zählt als Farming-Runde – auch ältere. Die Aufnahmen bleiben, wo sie sind.":
        "Every round with the marked characters counts as a farming round – older ones too. The recordings stay where they are.",
    "Die markierten Charaktere zählen nicht mehr als Farming-Gegner; ihre Runden zählen wieder normal, ausser sie sind aus einem anderen Grund Farming.":
        "The marked characters no longer count as farming partners; their rounds count as normal again unless they are farming for another reason.",
    "Schon ausprobiert?":
        "Tried this yet?",
    "Ansehen":
        "Show me",
    "Keine Tipps mehr":
        "No more tips",
    "Öffnet die Stelle, an der du diese Funktion einschaltest und einstellst.":
        "Opens the place where you switch this feature on and set it up.",
    "Diese Funktion nicht mehr vorstellen – als Nächstes kommt die folgende.":
        "Don't introduce this feature any more – the next one follows.",
    "Die Karte „Schon ausprobiert?“ kommt nicht mehr. Alle Funktionen bleiben, wo sie sind.":
        "The card \"Tried this yet?\" won't come any more. Every feature stays where it is.",
    "Zeigt Perks, Items und Add-ons der anderen Survivor neben ihrer Zeile im HUD – gelesen aus dem Pausenmenü, ohne dass Fog Scout eine Taste drückt.":
        "Shows the other survivors' perks, items and add-ons beside their row in the HUD – read from the pause menu, without Fog Scout pressing a key.",
    "Timer und Haken-Stufen":
        "Timers and hook stages",
    "Vier Countdowns für Decisive Strike, Borrowed Time & Co.; auf Wunsch startet der Unhook-Timer von selbst und als Killer stehen die Haken-Stufen jedes Survivors darunter.":
        "Four countdowns for Decisive Strike, Borrowed Time and the like; if you want, the unhook timer starts by itself, and as killer each survivor's hook stage stands below.",
    "Jede Runde aufnehmen":
        "Record every round",
    "Diagramme im Spiel":
        "Charts in the game",
    "Eine Chase-Uhr wie beim Fussball: deine Zeit gegen die des Gegners, per Taste gestartet und gewechselt.":
        "A chase clock like in football: your time against your opponent's, started and switched with a key.",
    "Zeigt, welche Tasten, Maustasten oder Gamepad-Knöpfe gerade gedrückt sind – auch für Aufnahmen und Clips.":
        "Shows which keys, mouse buttons or gamepad buttons are pressed right now – for recordings and clips too.",
    "Notizen je Map und Killer":
        "Notes per map and killer",
    "Ein paar Zeilen zu einer Map oder einem Killer, die im Spiel unter der Karte stehen, sobald die Map erkannt ist.":
        "A few lines about a map or a killer that stand below the map in the game as soon as the map is detected.",
    "Strg+F findet Seiten, Einstellungen, Maps und deine letzten Runden – und führt Befehle direkt aus.":
        "Ctrl+F finds pages, settings, maps and your last rounds – and runs commands right away.",
    "Map {share} ({right} von {n})":
        "map {share} ({right} of {n})",
    "Rolle {share} ({right} von {n})":
        "role {share} ({right} of {n})",
    "Killer {share} ({right} von {n})":
        "killer {share} ({right} of {n})",
    "Richtig erkannt laut Seite: {list}":
        "Detected right according to the page: {list}",
    "Rundenergebnis aus der Survivor-Liste mitschreiben":
        "Record the round's result from the survivor list",
    "alle 2 s ein Blick auf die Liste links; zeigt das Ergebnis unter „Letzte Runden“, bis die Stats-Seite es liefert":
        "a look at the list on the left every 2 s; shows the result under \"Last rounds\" until the stats page has it",
    "Fog Scout merkt sich am Rundenende, welche Survivor laut der Liste links tot oder entkommen sind, und zeigt daraus das Ergebnis der Runde („laut Liste“) unter „Letzte Runden“ und in den Serien, bis die Stats-Seite es liefert – die geht immer vor. „Diagnose kopieren“ vergleicht beides. Nur Bildpixel der Liste, nie Namen.":
        "At the end of a round Fog Scout remembers which survivors are dead or escaped according to the list on the left, and shows the round's result from it (\"per the list\") under \"Last rounds\" and in the streaks until the stats page has it – the page always wins. \"Copy diagnosis\" compares the two. Only the list's pixels, never names.",
    "Haken":
        "hook",
    "abgehängt":
        "unhooked",
    "am Boden":
        "downed",
    "Treffer":
        "hit",
    "tot/entkommen":
        "dead/escaped",
    "Chase-Ende":
        "chase end",
    "Spielereignis":
        "game event",
    "N / Shift+N":
        "N / Shift+N",
    "Zum nächsten / vorigen Spielereignis (Haken, Down …)":
        "To the next / previous game event (hook, down …)",
    "Alle Spielereignisse":
        "All game events",
    "Welche Spielereignisse die Zeitleiste zeigt und N / Shift+N anspringen.":
        "Which game events the timeline shows and N / Shift+N jump to.",
    "Beste Serie":
        "Best streak",
    "Aktuelle Serie":
        "Current streak",
    "Anzeigen auf":
        "Show on",
    "Beim Spiel":
        "With the game",
    "Bildschirm 1":
        "Screen 1",
    "Bildschirm 2":
        "Screen 2",
    "Bildschirm 3":
        "Screen 3",
    "Bildschirm 4":
        "Screen 4",
    "Bildschirm: zeigt die Karte mit Timer und Zeilen gross auf einem anderen Bildschirm statt im Spiel (von links gezählt; läuft DBD selbst dort oder fehlt er, bleibt die Karte beim Spiel). Eigenes Fenster: alle Elemente stehen in einem normalen Fenster, das du verschieben und in der Grösse ändern kannst – im Spiel erscheint dann nichts; schliesst du es, steht das Overlay wieder beim Spiel.":
        "Screen: shows the map with timer and lines large on another screen instead of in the game (counted from the left; if DBD itself runs there or the screen is missing, the map stays with the game). Own window: every element is shown in an ordinary window you can move and resize – nothing appears in the game then; close it and the overlay is back with the game.",
    "Overlay im eigenen Fenster: Karte und alle Elemente stehen jetzt dort statt im Spiel.":
        "Overlay in its own window: the map and every element are shown there now instead of in the game.",
    "Eigenes Overlay-Fenster geschlossen – das Overlay steht wieder beim Spiel.":
        "Own overlay window closed – the overlay is back with the game.",
    "Eigenes Fenster (alle Elemente)":
        "Own window (all elements)",
    'Für 1920×1080 (Full HD)':
        'For 1920×1080 (Full HD)',
    'Für 2560×1440 (2K)':
        'For 2560×1440 (2K)',
    'Für 3440×1440 (Ultrawide)':
        'For 3440×1440 (ultrawide)',
    'Für 3840×2160 (4K)':
        'For 3840×2160 (4K)',
    'Neue Auflösung: passende Vorlage nehmen':
        'New resolution: take the matching preset',
    'Läuft DBD zum ersten Mal in einer anderen Art von Fenster (16:9 statt Ultrawide, 1080p, 2K oder 4K), beginnt diese Grösse mit der passenden Vorlage „Für …“ statt mit dem Layout der vorigen. Eine schon eingerichtete Grösse wird nie überschrieben.':
        'When DBD runs in another kind of window for the first time (16:9 instead of ultrawide, 1080p, 2K or 4K), that size starts with the matching preset “For …” instead of the layout of the one before. A size already set up is never overwritten.',
    'DBD-Fenster {size}: Vorlage „{name}“ für diese Auflösung angewendet.':
        'DBD window {size}: preset “{name}” for this resolution applied.',
    'Öffnet ein Fenster, das Schritt für Schritt durch diese Verbindung führt und zeigt, was schon erledigt ist.':
        'Opens a window that walks through this connection step by step and shows what is already done.',
    'Kopiert die Adresse, die im Spotify-Dashboard bei „Redirect URIs“ stehen muss.':
        'Copies the address that must be entered under “Redirect URIs” in the Spotify dashboard.',
    'Schliesst dieses Fenster und springt zum Kasten dieser Verbindung in den Einstellungen – dort steht alles, was sie kann.':
        "Closes this window and jumps to this connection's box in the settings – everything it can do is there.",
    '{name} verbinden':
        'Connect {name}',
    'Schritt für Schritt: was erledigt ist, steht rechts. Das Fenster kann offen bleiben, während du im Browser bist.':
        'Step by step: what is done is shown on the right. The window can stay open while you are in the browser.',
    'erledigt':
        'done',
    'offen':
        'open',
    'Redirect-URI kopieren':
        'Copy redirect URI',
    'Redirect-URI kopiert.':
        'Redirect URI copied.',
    'Alle Einstellungen zeigen':
        'Show all settings',
    'Im Developer-Dashboard „Create app“ anlegen: Name frei, als API „Web API“ wählen und bei „Redirect URIs“ genau die Adresse unten eintragen.':
        'In the developer dashboard choose “Create app”: any name, “Web API” as the API, and under “Redirect URIs” exactly the address below.',
    'Die „Client ID“ der App kopieren und hier einfügen.':
        "Copy the app's “Client ID” and paste it here.",
    'Mit Spotify verbinden – der Browser fragt einmal nach der Freigabe.':
        'Connect to Spotify – the browser asks once for your permission.',
    'Einschalten: die Musikkarte zeigt dann, was als Nächstes kommt.':
        'Switch it on: the music card then shows what comes next.',
    'In der Google Cloud Console ein Projekt anlegen und „YouTube Data API v3“ aktivieren.':
        'In the Google Cloud Console create a project and enable “YouTube Data API v3”.',
    'Unter „Anmeldedaten“ einen OAuth-Client vom Typ „Desktop-App“ erstellen, die JSON-Datei herunterladen und hier laden.':
        'Under “Credentials” create an OAuth client of the type “Desktop app”, download the JSON file and load it here.',
    'Unter „Zielgruppe“ die App veröffentlichen – sonst läuft die Anmeldung alle 7 Tage ab.':
        'Under “Audience” publish the app – otherwise the sign-in expires every 7 days.',
    'Mit YouTube verbinden – der Browser fragt einmal nach der Freigabe.':
        'Connect to YouTube – the browser asks once for your permission.',
    'Einschalten: neue Clips werden dann von selbst hochgeladen.':
        'Switch it on: new clips are then uploaded by themselves.',
    'In der {ki_site} einen API-Key anlegen und kopieren.':
        'In the {ki_site} create an API key and copy it.',
    'Den Key hier einfügen und prüfen.':
        'Paste the key here and check it.',
    'Unten „Alle Einstellungen zeigen“ klicken und im Kasten „{ki}“ anhaken, wobei {ki} helfen darf – jedes Häkchen ist eine eigene Stelle.':
        'Click “Show all settings” below and tick in the box “{ki}” where {ki} may help – every tick is a place of its own.',
    '{done} von {total} Schritten erledigt':
        '{done} of {total} steps done',
    'Alle Schritte erledigt.':
        'All steps done.',
    'Unter dem Namen der neuen Datei steht eine Verknüpfung.':
        'A link stands under the name of the new file.',
    'die Datei ist nicht mehr die, die eingereiht wurde':
        'the file is no longer the one that was queued',
    'der Clip ist vielleicht nicht geschnitten – bitte ansehen und von Hand neu einreihen':
        'the clip may not have been cut – please have a look at it and queue it again by hand',
    'die Datei ist inzwischen eine andere':
        'the file is a different one by now',
    'die Datei liegt nicht im Aufnahmeordner':
        'the file is not in the recordings folder',
    'OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war schon zu Ende':
        'OBS is recording something else by now – not touched, our own recording had already ended',
    'Der Verlauf ist gerade gesperrt – nicht (vollständig) gelöscht. Später noch einmal versuchen.':
        'The history is locked right now – not (completely) deleted. Try again later.',
    'Die Kopie in {folder}/ konnte nicht angelegt werden.':
        'The copy in {folder}/ could not be made.',
    'Die Einstellungen konnten nicht gespeichert werden – nichts geändert.':
        'The settings could not be saved – nothing changed.',
    'Der Aufnahme-Index ist gerade gesperrt – {file} wird eingetragen, sobald es geht.':
        'The recordings index is locked right now – {file} will be entered as soon as possible.',
    'Mehr als {n} Untertitel gehen nicht.':
        'No more than {n} subtitles are possible.',
    'Der gelesene Text ist zu lang.':
        'The text read is too long.',
    'Diese Map hat schon {n} eigene Zuordnungen.':
        'This map already has {n} assignments of your own.',
    'Das Aufnahme-Laufwerk lässt sich nicht lesen – Platte neu anstecken. Bis dahin werden die Runden nicht aufgenommen.':
        'The recording drive cannot be read – plug the drive in again. Until then the rounds are not recorded.',
    'Aufnahme-Laufwerk fast voll – die Runden werden nicht aufgenommen.':
        'Recording drive almost full – the rounds are not recorded.',
    '{n} Runden in Folge wurden nicht aufgenommen: {why}':
        '{n} rounds in a row were not recorded: {why}',
    'Die Runde wurde nicht aufgenommen: {why}':
        'The round was not recorded: {why}',
    'Aufnahme-Laufwerk nicht lesbar':
        'Recording drive cannot be read',
    'Aufnahme-Laufwerk fast voll':
        'Recording drive almost full',
    'OBS hat die Aufnahme nicht gestartet':
        'OBS did not start the recording',
    'OBS hat die Aufnahme vor dem Rundenende beendet':
        'OBS ended the recording before the round was over',
    'OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles.':
        'OBS is no longer recording – the rest of this round, or all of it, is missing.',
    'Aufnahme-Laufwerk nicht lesbar – nichts gestartet':
        'Recording drive cannot be read – nothing started',
    'Runde nicht aufgenommen':
        'Round not recorded',
    'Platte nicht lesbar':
        'Drive cannot be read',
    '{n} Runden fehlen':
        '{n} rounds missing',
    'letzte Runde fehlt':
        'last round missing',
    '{n} nicht aufgenommen':
        '{n} not recorded',
    'Du':
        'You',
    'Erster Treffer':
        'First hit',
    'Erster Down':
        'First down',
    'Erster Haken':
        'First hook',
    '{n} erkannt':
        '{n} recognised',
    'Chase-Uhr':
        'Chase clock',
    'Rundenbericht':
        'Round report',
    'Von dieser Runde sind nur die Punkte bekannt.':
        'Only the points of this round are known.',
    '‹ Ältere Runde':
        '‹ Older round',
    'Neuere Runde ›':
        'Newer round ›',
    'In dieser Auswahl ist keine Runde mit Verlauf.':
        'No round in this selection has a timeline.',
    'Klick auf die Zeitachse oder Doppelklick auf eine Zeile springt in die Aufnahme.':
        'Click the timeline or double-click a row to jump into the recording.',
    'Zeit':
        'Time',
    'Ereignis':
        'Event',
    'Wer':
        'Who',
    'Die Stelle ist in dieser Aufnahme nicht bekannt – sie öffnet ohne Sprung.':
        'This moment is not known in the recording – it opens without a jump.',
    'Die Ereignisse liest Fog Scout während der Runde aus der Survivor-Liste, die Punkte aus den Einblendungen oben rechts. Was dabei nicht erkannt wurde, fehlt hier; ohne laufende Aufnahme sind die Zeiten auf etwa 2 Sekunden genau. Farming-Runden und Runden vor Version 1.57.145 haben keinen Verlauf. Der rote Balken zeigt die Zeit am Haken, ein höherer Strich mehr Punkte.':
        'Fog Scout reads the events from the survivor list during the round, and the points from the messages at the top right. What was not recognised is missing here; without a running recording the times are accurate to about 2 seconds. Farming rounds and rounds from before version 1.57.145 have no timeline. The red bar shows the time on the hook, a taller line more points.',
    'Verlauf der Runde':
        'Course of the round',
    'Zeigt den Verlauf der Runde auf einer Zeitachse: Treffer, Downs, Haken, Rettungen und Punkte. Ein Klick springt in die Aufnahme.':
        'Shows the round on a timeline: hits, downs, hooks, rescues and points. A click jumps into the recording.',
    'Zeigt die nächstältere Runde der Auswahl, die einen Verlauf hat.':
        'Shows the next older round of the selection that has a timeline.',
    'Zeigt die nächstneuere Runde der Auswahl, die einen Verlauf hat.':
        'Shows the next newer round of the selection that has a timeline.',
    'Zeitfenster':
        'Time window',
    'Suche läuft …':
        'Searching …',
    'Szenen: {n} · Aufnahmen: {k}':
        'Scenes: {n} · recordings: {k}',
    '{n} durchsucht':
        '{n} searched',
    'mindestens {n}×':
        'at least {n}×',
    'innerhalb {n} s':
        'within {n} s',
    'Szene ansehen':
        'Watch scene',
    'Stelle':
        'Position',
    'Szene':
        'Scene',
    'Suche fehlgeschlagen – Details in fogscout.log':
        'Search failed – details in fogscout.log',
    '{n}× {what} in {s} s':
        '{n}× {what} in {s} s',
    'die neuesten {n} gezeigt':
        'the newest {n} shown',
    '{n} ohne Ereignisse':
        '{n} without events',
    'Gesucht wird in den Ereignissen, die Fog Scout während der Aufnahme aus der Survivor-Liste gelesen hat. Was dabei nicht erkannt wurde, findet die Suche nicht. Gezählt werden alle Survivor zusammen. Aufnahmen vor Version 1.57.135 haben keine Ereignisse. Die Suche erstellt keine Clips.':
        'The search looks through the events Fog Scout read from the survivor list while recording. What was not recognised then is not found. All survivors are counted together. Recordings from before version 1.57.135 have no events. The search does not create clips.',
    'Szenen':
        'Scenes',
    'Öffnet die Aufnahme ein paar Sekunden vor der markierten Szene.':
        'Opens the recording a few seconds before the marked scene.',
    'Im Video zeigen:':
        'Show in the video:',
    'Aus: Das Element ist nur im Spiel zu sehen, nicht in der Aufnahme. Gilt sofort, auch während einer Aufnahme. Infos, die in der Karte stehen, gehören zur Karte.':
        'Off: the element is only seen in the game, not in the recording. Takes effect at once, also while recording. Infos drawn inside the map belong to the map.',
    'In dieser Auswahl ist keine Killer-Runde mit Verlauf.':
        'No killer round in this selection has a timeline.',
    'Deine letzten {n} Runden (davor): {times}':
        'Your last {n} rounds (before): {times}',
    'Median, {n} Runden · meist {low}–{high}':
        'Median, {n} rounds · mostly {low}–{high}',
    'Killer und Maps mit weniger als {n} Runden stehen nicht in den Tabellen.':
        'Killers and maps with fewer than {n} rounds are not in the tables.',
    'Zeit ab dem Map-Banner, nur normale Killer-Runden mit Verlauf (seit Version 1.57.145). Median heisst: Die Hälfte der Runden war schneller, die andere langsamer – einzelne sehr lange Runden verzerren ihn nicht. Hat Fog Scout in einer Runde etwas übersehen (ein Haken ohne Down davor), zählt die fragliche Zeit nicht mit.':
        'Time from the map banner, only normal killer rounds with a timeline (since version 1.57.145). Median means: half of the rounds were faster, the other half slower – single very long rounds do not distort it. If Fog Scout missed something in a round (a hook without a down before it), the doubtful time is not counted.',
    'Aus der YouTube-Warteschlange nehmen':
        'Remove from the YouTube queue',
    'YouTube: aus der Warteschlange genommen – {file}':
        'YouTube: removed from the queue – {file}',
    'Der Datenordner {folder} ist eine Verknüpfung auf einen anderen Ordner. Fog Scout läuft mit Administratorrechten und schreibt deshalb nicht hinein.\n\nBitte die Verknüpfung entfernen und die Dateien in einen normalen Ordner an dieser Stelle legen.':
        'The data folder {folder} is a link to another folder. Fog Scout runs with administrator rights and therefore does not write into it.\n\nPlease remove the link and put the files into a normal folder in its place.',
    'Die alte Autostart-Aufgabe entfernt nur das Setup oder ein Administrator.':
        'Only the setup or an administrator can remove the old autostart task.',
    'Festlegen, in welchen Regionen DBD Matches sucht':
        'Choose in which regions DBD looks for matches',
    'Zur Seite Server: festlegen, in welchen Regionen DBD Matches sucht.':
        'To the Server page: choose in which regions DBD looks for matches.',
    'PC und Server':
        'PC and server',
    'Region und Ping stammen aus älteren Runden – seit Version 1.57.196 misst Fog Scout den Spielserver nicht mehr.':
        'Region and ping come from older rounds – since version 1.57.196 Fog Scout no longer measures the game server.',
    'Verknüpfungen eingerichtet – Fog Scout startet ohne Administratorrechte.':
        'Shortcuts set up – Fog Scout starts without administrator rights.',
    'alle erlaubt':
        'all allowed',
    '{free} von {total} erlaubt':
        '{free} of {total} allowed',
    'Keine Runden mit Ping oder Aussetzern und einem Ergebnis von der Stats-Seite in dieser Auswahl.':
        'No rounds with a ping or stalls and a result from the stats page in this selection.',
    'Installiert wird nie, solange DBD läuft. „Automatisch“ startet das nicht signierte Setup von selbst – nur Windows fragt noch nach Administratorrechten. Die Prüfsumme (SHA-256) stammt aus demselben Release: Sie erkennt beschädigte Downloads, kein übernommenes Projekt.':
        'Nothing is installed while DBD runs. “Automatically” starts the unsigned setup by itself – only Windows still asks for administrator rights. The checksum (SHA-256) comes from the same release: it detects damaged downloads, not a hijacked project.',
    'Startet das Programm bei der Anmeldung im Infobereich.':
        'Starts the program in the notification area when you sign in.',
    'Startet DBD und ist OBS nicht erreichbar, startet das Programm OBS einmal minimiert im Infobereich – nur, wenn kein OBS-Fenster offen ist. OBS bleibt offen, wenn DBD beendet wird.':
        'When DBD starts and OBS cannot be reached, the program starts OBS once, minimised to the notification area – only if no OBS window is open. OBS stays open when DBD is closed.',
    'Ping = Median zur Server-Region während der Runde, Aussetzer = Lücken im Empfang vom Spielserver – beides nur in Runden bis Version 1.57.195. Ergebnis laut Stats-Seite.':
        'Ping = median to the server region during the round, stalls = gaps in what arrived from the game server – both only in rounds up to version 1.57.195. Result from the stats page.',
    'Höchstens {n} auf einmal. Die Werte kommen aus dem, was Fog Scout ohnehin misst (Systemwerte, deine Runden und Match-Daten, Punkte, Bloodpoints) – nichts Neues aus dem Spiel, nichts wird gesendet. Zu sehen, solange die Karte zu sehen ist; FPS nur mit HWiNFO.':
        'At most {n} at once. The values come from what Fog Scout measures anyway (system values, your rounds and match data, points, bloodpoints) – nothing new from the game, nothing is sent. Shown while the map is; FPS only with HWiNFO.',
    'Bis zu sechs kleine Diagramme im Balken: Punkte, Kills heute, die letzten zehn Runden, FPS …':
        'Up to six small charts in the bar: points, kills today, the last ten rounds, FPS …',
    '{k} als Killer · {s} als Survivor': '{k} as killer · {s} as survivor',
    '{n} Runden · {four}× 4K': '{n} rounds · {four}× 4K',
    'noch kein Ergebnis': 'no result yet',
    'Killer auf dieser Map': 'Killers on this map',
    'Noch keine Runde auf dieser Map gespielt.': 'No round played on this map yet.',
    'zuletzt am {date}': 'last on {date}',
    'Carbon – am genauesten, fast dreimal so teuer wie Helium':
        'Carbon – most accurate, almost three times the price of Helium',
    'Helium – empfohlen':
        'Helium – recommended',
    'Flash-Lite – am günstigsten':
        'Flash-Lite – cheapest',
    '{ki}: Das sieht nicht wie ein API-Key aus.':
        '{ki}: that does not look like an API key.',
    'Abrechnung ist aktiv, ich bin 18 oder älter':
        'Billing is active and I am 18 or older',
    'Nur mit einem bezahlten API-Key: Er muss zu einem Google-Projekt mit aktiver Abrechnung gehören, und du musst mindestens 18 Jahre alt sein. Ob die Abrechnung aktiv ist, kann Fog Scout nicht prüfen. Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        'Only with a paid API key: it must belong to a Google project with active billing, and you must be at least 18 years old. Fog Scout cannot check whether billing is active. What you tick in this box then goes to {company} ({host}): your questions and wishes, the cut and values of your statistics as numbers and – where you allow pictures – pictures that can show player names. It is sent only on your click, with your own API key and at your own cost.',
    # FSC-0016: the choice of the AI service
    'Gemini nur mit einem bezahlten API-Key (Google-Projekt mit aktiver Abrechnung) und ab 18 Jahren.':
        'Gemini only with a paid API key (a Google project with active billing) and from the age of 18.',
    'KI-Dienst':
        'AI service',
    'Gilt für alle Funktionen in diesem Kasten. Jeder Dienst hat seinen eigenen API-Key, sein Modell und seine Kosten.':
        'Applies to every function in this box. Each service has its own API key, model and cost.',
    '{name} benutzen?':
        'Use {name}?',
    'Was du in diesem Kasten anhakst, geht damit an {company} ({host}): deine Fragen und Bitten, der Schnitt und Werte deiner Statistik als Zahlen und – wo du Bilder erlaubst – Bilder, die Spielernamen zeigen können. Gesendet wird nur auf deinen Klick, mit deinem eigenen API-Key und auf deine Kosten.':
        'What you tick in this box then goes to {company} ({host}): your questions and wishes, the cut and values of your statistics as numbers and – where you allow pictures – pictures that can show player names. It is sent only on your click, with your own API key and at your own cost.',
    'Einverstanden':
        'I agree',
    'Den gespeicherten API-Key für {ki} löschen? Beim Anbieter bleibt er gültig, bis du ihn dort widerrufst.':
        'Delete the stored API key for {ki}? It stays valid at the provider until you revoke it there.',
    '{ki}: Kein gleich teures oder günstigeres Modell verfügbar – angehalten, damit kein teureres benutzt wird. Unter Einstellungen → Verbindungen lässt sich ein anderes Modell wählen.':
        '{ki}: no equally dear or cheaper model is available – stopped, so that no dearer one is used. You can pick another model under Settings → Connections.',
    '{ki}: Bitte zuerst bestätigen, wohin Fragen und Bilder gehen – unter Einstellungen → Verbindungen „Key prüfen“ klicken.':
        '{ki}: please confirm first where questions and pictures go – click “Check key” under Settings → Connections.',
    'Astra – am genauesten, viermal so teuer wie Sol':
        'Astra – most accurate, four times the price of Sol',
    'Sol – empfohlen':
        'Sol – recommended',
    'Terra – halber Preis von Sol':
        'Terra – half the price of Sol',
    'Luna – am günstigsten':
        'Luna – cheapest',
    '{ki}: Mehrere Modelle sind nicht mehr verfügbar – noch einmal versuchen, dann wird das nächste gefragt.':
        '{ki}: several models are no longer available – try again, then the next one is asked.',
    'Google hat „nicht speichern“ nicht angenommen – angehalten, damit dort nichts gespeichert wird. Speichern lässt Fog Scout nie zu.':
        'Google did not accept "do not store" – stopped, so that nothing is stored there. Fog Scout never allows storing.',
    'Neustart nötig':
        'Restart needed',
    'nicht gespeichert – die Einstellungen liessen sich nicht schreiben, der Key gilt bis zum Beenden':
        'not saved – the settings could not be written, the key is used until you quit',
    'Der gelöschte Key davor kann noch in der Datei auf diesem PC stehen – „Key löschen“ versucht es noch einmal, der neue Key bleibt.':
        'The deleted key before it may still be in the file on this PC – “Delete key” tries again, the new key stays.',
    'Hier steht ein anderes Bild: Die Antwort von {ki} gilt nur für das, nach dem du gefragt hast.':
        "This is another picture: {ki}'s answer is only about the one you asked about.",
    'Achtung: „Beim Speichern anwenden“ ist aus – geprüft wurde mit den Zensur-Kästen, der Export verdeckt sie nicht.':
        'Careful: “Apply when saving” is off – the check was made with the censor boxes, the export does not hide them.',
    'Achtung: {n} Zensur-Kasten/Kästen gelten nicht den ganzen Schnitt lang – geprüft wurde durchgehend verdeckt, im Export ist die Stelle ausserhalb ihrer Zeit zu sehen.':
        'Careful: {n} censor box(es) do not apply for the whole cut – the check hid them all along, in the export the spot can be seen outside their time.',
    'KI-Karte nach dem Ersetzen der Einstellungen':
        'AI card after the settings were replaced',
    'Ohne die Anfragen an ein Modell mit unbekanntem Preis: {n} in dieser Sitzung, {m} in diesem Monat.':
        'Not counting the requests to a model without a known price: {n} in this session, {m} this month.',
    '{ki}: Die Einstellungen wurden ersetzt – bitte zuerst Fog Scout neu starten.':
        '{ki}: the settings were replaced – please restart Fog Scout first.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – das Ergebnis gilt nicht mehr. Bitte noch einmal fragen.':
        'The AI service, the key or the permission has changed meanwhile – this result is no longer valid. Please ask again.',
    'KI-Dienst, Key oder Freigabe haben sich inzwischen geändert – nichts davon benutzt. Bitte noch einmal fragen.':
        'The AI service, the key or the permission has changed meanwhile – nothing of it was used. Please ask again.',
    '{model} – Preis unbekannt':
        '{model} – price unknown',
    'Neueres Modell: {model} (Preis unbekannt – nicht von selbst benutzt). Du kannst es unter „Modell“ selbst wählen.':
        'Newer model: {model} (price unknown – not used by itself). You can pick it yourself under "Model".',
    'unbekannt':
        'unknown',
    'Kosten: unbekannt – für {model} kennt Fog Scout keinen Preis. Abgerechnet wird in der {ki_site}.':
        'Cost: unknown – Fog Scout knows no price for {model}. Billing is in the {ki_site}.',
    'Ohne {n} Anfragen an ein Modell mit unbekanntem Preis.':
        'Without {n} requests to a model whose price is unknown.',
    '{ki}: Der Key ist hier gelöscht, aber die Einstellungen liessen sich nicht speichern – er kann noch in der Datei auf diesem PC stehen. Bitte „Key löschen“ noch einmal klicken.':
        '{ki}: the key is deleted here, but the settings could not be saved – it may still be in the file on this PC. Please click "Delete key" once more.',
    "Nicht gespeichert – der bisherige Key gilt weiter.":
        "Not saved – the key you had stays valid.",
    # FSC-0012: back and forward between the pages
    'Vorwärts':
        'Forward',
    'Seite zurück':
        'Page back',
    'Zurück zur Seite und zum Bereich davor (Alt+Links oder die Zurück-Taste der Maus).':
        "Back to the page and section before (Alt+Left or the mouse's back button).",
    'Seite vor':
        'Page forward',
    'Wieder vorwärts, nach einem Zurück (Alt+Rechts oder die Vorwärts-Taste der Maus).':
        "Forward again, after going back (Alt+Right or the mouse's forward button).",
    # FSC-0045
    'Dieses Projekt hat Zoom und Zeichnungen. Frühere Versionen haben die Zeichnungen dabei falsch angezeigt. Bitte prüfe jede Zeichnung vor dem Export.':
        'This project has a zoom and drawings. Earlier versions showed the drawings in the wrong place there. Please check every drawing before you export.',
    'Die Vorschläge gehören zu {file} – übernehmen geht nur auf einem Bild dieser Aufnahme.':
        'The suggestions belong to {file} – they can only be taken on a picture of that recording.',
    'Dieses Projekt hat Zoom und Zensurkästen. Frühere Versionen haben die Kästen dabei falsch angezeigt. Bitte prüfe jeden Kasten vor dem Export.':
        'This project has a zoom and censor boxes. Earlier versions showed the boxes in the wrong place there. Please check every box before you export.',
    # FSC-0057: a second upload of a file that has a video
    'Erneut auf YouTube hochladen …':
        'Upload to YouTube again …',
    'Erneut auf YouTube hochladen':
        'Upload to YouTube again',
    'Hochladen':
        'Upload',
    '{file} noch einmal hochladen?\n\nDas alte Video bleibt auf YouTube, falls es noch da ist. Der Upload zählt zum Tageslimit. Ist er fertig, führt der Link hier zum neuen Video.':
        'Upload {file} once more?\n\nThe old video stays on YouTube if it is still there. The upload counts towards the daily limit. Once it is done, the link here leads to the new video.',
    'Solange YouTube-Uploads warten, bleiben die Tonauswahl für Sofort-Clips und „Nur den hörbaren Ton hochladen“ so, wie sie jetzt sind.':
        'As long as YouTube uploads are waiting, the sound chosen for instant clips and "Upload only the audible sound" stay as they are now.',
    'Warteschlange nicht gespeichert ({error}) – bis es klappt, geht nichts hoch':
        'queue not saved ({error}) – nothing goes up until it works',
    'Warteschlange nicht lesbar ({error}) – bis es klappt, geht nichts hoch':
        'queue not readable ({error}) – nothing goes up until it works',
    'YouTube: {why}':
        'YouTube: {why}',
    'YouTube nimmt keine Daten mehr an':
        'YouTube accepts no more data',
    'YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen':
        'YouTube: a video may already be up – please check on YouTube',
    'wartet auf deine Antwort':
        'waiting for your answer',
    'YouTube bestätigt den Upload nicht':
        'YouTube does not confirm the upload',
    'die Datei ist gerade nicht lesbar':
        'the file cannot be read right now',
    'der Aufnahme-Index ist gerade nicht lesbar':
        'the recordings index cannot be read right now',
    'wartet auf den YouTube-Upload oder ist in einem Editor offen':
        'it waits for its YouTube upload or is open in an editor',
    'die Warteschlange ist gerade nicht lesbar':
        'the queue cannot be read right now',
    'Tageskontingent aufgebraucht':
        'daily quota used up',
    'YouTube: nicht herausgenommen – {file}: {why}':
        'YouTube: not taken out – {file}: {why}',
    'YouTube: nicht eingereiht – {file}: {why}':
        'YouTube: not queued – {file}: {why}',
    'Wartende YouTube-Uploads':
        'Waiting YouTube uploads',
    'Es warten noch Uploads von früher ({n}):\n\n{files}\n\nSollen sie zu YouTube hochgeladen werden? Bis zu deiner Antwort geht keiner davon hoch. Für den Ton gilt, was jetzt in den Einstellungen gewählt ist. „Nicht hochladen“ nimmt sie aus der Warteschlange, die Dateien bleiben.':
        'Uploads from earlier are still waiting ({n}):\n\n{files}\n\nShould they be uploaded to YouTube? None of them goes up until you answer. The sound follows what is chosen in the settings now. "Do not upload" takes them out of the queue, the files stay.',
    '… und {n} weitere':
        '… and {n} more',
    'Nicht hochladen':
        'Do not upload',
    'YouTube: {n} Uploads von früher aus der Warteschlange genommen.':
        'YouTube: uploads from earlier removed from the queue: {n}.',
    'YouTube: {n} Uploads von früher freigegeben.':
        'YouTube: uploads from earlier approved: {n}.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, geht {file} nicht hoch.':
        'YouTube: this is not saved yet. If Fog Scout ends before it is, {file} is not uploaded.',
    'YouTube: Das ist noch nicht gespeichert. Endet Fog Scout vorher, steht {file} beim nächsten Start wieder in der Warteschlange.':
        'YouTube: this is not saved yet. If Fog Scout ends before it is, {file} is in the queue again at the next start.',
    'YouTube: Die Upload-Warteschlange war nicht lesbar und beginnt leer. Die alte Datei liegt als {file} daneben.':
        'YouTube: the upload queue could not be read and starts empty. The old file is kept beside it as {file}.',
    'YouTube: {file} ist vielleicht schon oben – bitte auf YouTube nachsehen. Von selbst lädt Fog Scout das Video nicht noch einmal hoch.':
        'YouTube: {file} may already be up – please check on YouTube. Fog Scout does not upload the video again by itself.',
    'YouTube: Die Warteschlange liess sich nicht leeren. Beim nächsten Start fragt Fog Scout, ob ihre Uploads hochgehen.':
        'YouTube: the queue could not be emptied. At the next start Fog Scout asks whether its uploads go up.',
    'In {files} lässt sich der Ton nicht trennen. Ausgeschaltet, dort aber vielleicht noch zu hören: {sources}.':
        'The sound of {files} cannot be separated. Switched off, but perhaps still heard there: {sources}.',
    'Trotzdem exportieren':
        'Export anyway',
    'Eine Tonspur: {source} ist hier mit drin, obwohl du es sonst ausschaltest.':
        'One audio track: {source} is in here too, although you usually switch it off.',
    'Keine eigene Spur in {files}, von dort darum nicht im Clip: {sources}.':
        'No track of its own in {files}, so not in the clip from there: {sources}.',
    '{files} ist stumm, weil sich der Ton nicht sicher trennen liess. Beim Export wäre er wieder zu hören, auch was für diesen Clip ausgeschaltet war.':
        '{files} is silent because its sound could not be told apart for certain. In the export it would be heard again, including what was switched off for this clip.',
    'Ohne diesen Ton exportieren':
        'Export without this sound',
    'Exportiert den Clip, die genannten Quellen fehlen darin.':
        'Exports the clip; the sources named are missing in it.',
    'Sie sind stumm, weil sich der für Clips gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        'They are silent because the sound chosen for clips cannot be separated for certain – the editor can bring it back.',
    'Sie sind stumm: Keine der für Clips gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        'They are silent: none of the sound sources chosen for clips is on its own in this recording.',
    'Der Sofort-Clip ist stumm, weil sich der gewählte Ton nicht sicher trennen lässt – im Editor lässt er sich zurückholen.':
        'The instant clip is silent because the chosen sound cannot be separated for certain – the editor can bring it back.',
    'YouTube: ein stummer Sofort-Clip geht nicht von selbst hoch, nur von Hand.':
        'YouTube: a silent instant clip does not go up by itself, only by hand.',
    'Als neue Vorlage speichern':
        'Save as new preset',
    'Speichert Position und Grösse aller Elemente als neue Vorlage unter dem eingegebenen Namen – danach oben unter „Vorlage“ wählbar. Gibt es den Namen schon, fragt Fog Scout, bevor die alte Vorlage ersetzt wird.':
        'Saves the place and size of every element as a new preset under the name entered – then it can be picked above under “Preset”. If the name is taken, Fog Scout asks before the old preset is replaced.',
    'Schreibt die jetzige Anordnung – Position und Grösse aller Elemente – in die gewählte eigene Vorlage, nach einer Rückfrage. Nur für eigene Vorlagen: die mitgelieferten bleiben, wie sie sind. Ohne diesen Klick ändert sich eine Vorlage nie.':
        'Writes the current arrangement – place and size of every element – into the own preset picked, after a question. Only for your own presets: the ones that come with the program stay as they are. Without this click a preset never changes.',
    'Vorlage speichern':
        'Save preset',
    'Die Vorlage „{name}“ mit der jetzigen Anordnung überschreiben? Was sie bisher enthielt, geht verloren.':
        'Overwrite the preset “{name}” with the current arrangement? What it held until now is lost.',
    'Überschreiben':
        'Overwrite',
    'Layout für {size}, automatisch geladen':
        'Layout for {size}, loaded automatically',
    'Vorlage: {name}':
        'Preset: {name}',
    'Keine Vorlage angewendet':
        'No preset applied',
    'gespeichert':
        'saved',
    'geändert, nicht gespeichert':
        'changed, not saved',
    'geändert':
        'changed',
    'angewendet':
        'applied',
    'automatisch angewendet':
        'applied automatically',
    'Eine Vorlage ändert sich nie von selbst – erst „Speichern“ schreibt die jetzige Anordnung hinein.':
        'A preset never changes by itself – only “Save” writes the current arrangement into it.',
    'Gemerkte Fenstergrössen: {n}':
        'Window sizes remembered: {n}',
    'Ausrichtung':
        'Orientation',
    'Quer (nebeneinander)':
        'Wide (side by side)',
    'Hoch (untereinander)':
        'Tall (one under the other)',
    # FSC-0088
    "Neben dem Spielbild ist hier kein schwarzer Rand: An diesem Platz sind die Systemwerte nicht zu sehen. Nimm „Direkt über der Karte“ oder „Eigene Position“.":
        "There is no black bar beside the game picture here: at this place the system values are not visible. Pick “Right above the map” or “Own position”.",
    "ohne schwarzen Rand nicht zu sehen – Platz wählen":
        "not visible without a black bar – pick a place",
    "Leiste (eine Zeile oben)": "Bar (one line at the top)",   # FSC-0089
    "Die Leiste steht oben in der Mitte. „Eigene Position“ stellt sie woanders hin.":
        "The bar stands at the top in the middle. “Own position” puts it somewhere else.",
    "Nichts gelöscht: {file} ist nicht mehr da oder inzwischen eine andere Datei.": "Nothing deleted: {file} is no longer there or is a different file by now.",
    # FSC-0080: the column on the right of the big editor
    "Text & Zoom": "Text & zoom",
    "Mehr": "More",
    "Namen und anderes im Bild verdecken": "Cover names and other things in the picture",
    "Text, Pfeile und Formen, dazu die Kamerafahrt": "Text, arrows and shapes, and the camera move",
    "Tonquellen und Musik": "Sound sources and music",
    "Alle übrigen Funktionen": "All other functions",
    "Tempo und rückwärts": "Speed and reverse",
    "Helligkeit und Farbe": "Brightness and colour",
    "Ausschnitt und Blenden": "Crop and fades",
    "Mehr Material": "More material",
    "Eingaben einblenden": "Show inputs",
    "Finden": "Find",
    "Marken und Momente": "Marks and moments",
    "KI und Vorlagen": "AI and templates",
    "Ausgabe": "Output",
    "Short mit Untertiteln": "Short with subtitles",
    "Format und Qualität": "Format and quality",
    "Einen Clip auf der Zeitleiste anklicken.": "Click a clip on the timeline.",
    "Zu dieser Aufnahme gibt es keine aufgezeichneten Eingaben.": "There are no recorded inputs for this recording.",
    "Diese Regler gelten für das Format „Short / TikTok (9:16)“.": "These controls are for the format “Short / TikTok (9:16)”.",
    "Format „Short / TikTok (9:16)“ einstellen": "Set format “Short / TikTok (9:16)”",
    "Funktion suchen": "Search for a function",
    "Funktion suchen …": "Find a function …",
    "Findet jede Funktion rechts, auch unter anderen Wörtern (Strg+F).": "Finds every function on the right, also by other words (Ctrl+F).",
    "Oben anheften: eigener Knopf unter den vier": "Pin at the top: its own button below the four",
    "Oben nicht mehr anheften": "Unpin from the top",
    "Höchstens zwei – zuerst eine andere Nadel lösen.": "Two at most – unpin another one first.",
    "Marken": "Marks",
    "KI": "AI",
    "Short": "Short",
    "Entfernt alle Kästen dieses Clips (Strg+Z holt sie zurück).": "Removes all boxes of this clip (Ctrl+Z brings them back).",
    "Das Format bleibt „Short / TikTok (9:16)“ – ändern unter „Format und Qualität“.":
        "The format stays “Short / TikTok (9:16)” – change it under “Format and quality”.",
    "Gilt für Clip {n}.": "Applies to clip {n}.",
    "Gilt für den Clip unter dem Abspielkopf.": "Applies to the clip under the playhead.",
    "Ergebnis der Anfrage an {ki}: unter „Mehr“ → „KI und Vorlagen“.":
        "Result of the request to {ki}: under “More” → “AI and templates”.",
    "Vorher prüfen lassen: KI und Vorlagen …": "Have it checked first: AI and templates …",
    "Zensur-Kästen aus der Vorschau übernommen: {n}.": "Censor boxes taken over from the preview: {n}.",
    "Bild als Foto speichern": "Save picture as photo",
    "Bereich herausgeschnitten.": "The range was cut out.",
    "Das wäre der ganze Schnitt – mindestens ein Stück muss bleiben.": "That would be the whole cut – at least one piece must stay.",
    "Der Bereich ist zu kurz.": "The range is too short.",
    "Dieses Tempo hat der Bereich schon, oder er ist zu kurz dafür.": "The range already has this speed, or it is too short for it.",
    "Einen Bereich markieren: über die Zeitleiste ziehen (geht auch mit Shift ohne diesen Knopf). Danach rausschneiden, nur ihn behalten oder sein Tempo ändern.": "Mark a range: drag across the timeline (also works with Shift, without this button). Then cut it out, keep only it or change its speed.",
    "Nur das behalten": "Keep only this",
    "Nur der Bereich ist geblieben.": "Only the range is left.",
    "Rausschneiden": "Cut out",
    "Tempo des Bereichs geändert.": "The speed of the range was changed.",
    "Tempo ändern": "Change speed",
    "Untertitel darin, die mit weg sind: {n}.": "Subtitles in it that are gone too: {n}.",
    "gekürzt, wird darum genau geschnitten: Speichern dauert länger": "shortened, so it is cut exactly: saving takes longer",
    "Über die Zeitleiste ziehen, um einen Bereich zu markieren.": "Drag across the timeline to mark a range.",
    "Bereich|Zeitleiste": "Range",
    "Nur hier zensieren": "Censor only here",
    "Neuen Kasten aufziehen oder „Namen“: Er gilt nur von {a} bis {b} im Clip.": "Draw a new box or use “Names”: it counts only from {a} to {b} in the clip.",
    "Zensiert nur von {a} bis {b} im Clip.": "Censored only from {a} to {b} in the clip.",
    "{n} Kästen, einer je Stelle – einzeln verschieben.": "{n} boxes, one for each place – move them one by one.",
    "Dieser Kasten ist schon da und gilt überall.": "This box is already there and counts everywhere.",
    "Hier einfügen": "Insert here",
    "Zensurkasten": "Censor box",
    "1 Bild zurück": "1 frame back",
    "1 Bild vor": "1 frame on",
    "Eine Aufnahme aus der Bibliothek links auf die Zeitleiste ziehen: Sie wird angehängt.":
        "Drag a recording from the library on the left onto the timeline: it is appended.",
    "Montage": "Montage",
    "Weitere Aufnahmen (Montage)": "More recordings (montage)",
    "Zeichen auf der Zeitleiste": "Signs on the timeline",
    "Zeichen auf der Zeitleiste erklären, ein/aus.": "Explain the signs on the timeline, on/off.",
    "{n} Textstellen gefunden – übernehmen oder verwerfen unter „Zensieren“.":
        "{n} text spots found – take or drop them under “Censor”.",
    # FSC-0096
    'Kontakt':
        'Contact',
    'Fragen, Fehler und Ideen: auf Discord an {name} oder auf GitHub.':
        'Questions, bugs and ideas: on Discord to {name} or on GitHub.',
    'Namen kopieren':
        'Copy name',
    'Discord-Profil öffnen':
        'Open Discord profile',
    'Fehler melden':
        'Report a bug',
    'Idee oder Feedback':
        'Idea or feedback',
    'Feedback auf GitHub':
        'Feedback on GitHub',
    'Öffnet ein Formular im Browser. Du brauchst dafür ein GitHub-Konto.':
        'Opens a form in the browser. You need a GitHub account for it.',
    'Kopiert: {name}':
        'Copied: {name}',
    'Kopiert den Discord-Namen. In Discord unter „Freunde hinzufügen“ einfügen.':
        'Copies the Discord name. In Discord, paste it under “Add Friend”.',
    'Öffnet das Discord-Profil im Browser. Du musst dort bei Discord angemeldet sein.':
        'Opens the Discord profile in the browser. You must be signed in to Discord there.',
    'Öffnet das Formular für Fehler auf GitHub im Browser. Fog Scout sendet selbst nichts. Der Text aus „Diagnose kopieren“ (Seite Log) hilft beim Suchen.':
        'Opens the form for bugs on GitHub in the browser. Fog Scout itself sends nothing. The text from “Copy diagnostics” (Log page) helps to find the cause.',
    'Öffnet das Formular für Ideen und Feedback auf GitHub im Browser. Fog Scout sendet selbst nichts.':
        'Opens the form for ideas and feedback on GitHub in the browser. Fog Scout itself sends nothing.',
    'Diese Aufnahme hat keinen Ton.':
        'This recording has no sound.',
    'Dafür in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter Aufnahme → Audiospur 1 bis 5 anhaken. Das Programm prüft das beim DBD-Start und meldet es auf der Seite „Aufnahmen“; es ändert nichts am OBS-Profil.':
        'For this, in OBS: Settings → Output → Output mode "Advanced" → tab Recording → tick audio tracks 1 to 5. The program checks this when DBD starts and reports it on the page “Recordings”; it changes nothing in the OBS profile.',
    'Aufnehmen mit:':
        'Record with:',
    'Fog Scout (ohne OBS)':
        'Fog Scout (without OBS)',
    'neu':
        'new',
    'Fog Scout nimmt selbst auf':
        'Fog Scout records by itself',
    'Verstanden, einschalten':
        'Got it, switch on',
    'Aufgenommen werden das Fenster von Dead by Daylight und alles, was dein PC abspielt, auch Musik. Nur den Ton des Spiels nimmt es auf, wenn du danach unter „Ton“ „DBD“ einschaltest.':
        'What is recorded is the window of Dead by Daylight and everything your PC plays, music included. It records only the sound of the game if you then switch on “DBD” under “Sound”.',
    'Stimmen: Die Discord-App bleibt draussen, solange du sie nicht einschaltest. Startet sie erst während der Aufnahme, kann kurz jemand zu hören sein. Discord im Browser, TeamSpeak und Ähnliches sind immer mit drauf. Nimm nur auf, wenn alle im Gespräch einverstanden sind, sonst kann es strafbar sein.':
        'Voices: The Discord app stays out unless you switch it on. If it starts only during the recording, somebody may be heard for a moment. Discord in the browser, TeamSpeak and the like are always in it. Record only when everyone in the call agrees, otherwise it can be a criminal offence.',
    'Bild: Stelle DBD auf „Fenster-Vollbild“. Im echten Vollbild geht es nicht.':
        'Picture: Set DBD to “Windowed Fullscreen”. It does not work in real fullscreen.',
    'Für F8 und den Vorlauf schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft – vorübergehend bis rund 3,3 GB. Es löscht das selbst wieder.':
        'For F8 and the pre-roll Fog Scout keeps writing to the recordings folder while DBD runs – up to about 3.3 GB for a while. It deletes that again by itself.',
    'Die Videos bleiben in deinem Ordner. Hochgeladen wird nur, wenn du YouTube nutzt.':
        'The videos stay in your folder. Something is uploaded only if you use YouTube.',
    'Für Clips hattest du nur den Spielton gewählt. Dafür gibt es hier „DBD“ unter „Ton“. Mit PC-Ton: Häkchen unter „Clips“.':
        'For clips you had chosen only the game sound. Here that is “DBD” under “Sound”. With PC sound: tick under “Clips”.',
    'Der Ton der Discord-App, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'The sound of the Discord app, on an audio track of its own. Everyone in the call must agree to the recording.',
    "Dein Mikrofon, auf einer eigenen Tonspur. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Your microphone, on an audio track of its own. Everyone in the call must agree to the recording.",
    "Ausschalten wirkt sofort, einschalten ab der nächsten Aufnahme. Der PC-Ton kommt von allen Ausgabegeräten.":
        "Switching off counts at once, switching on from the next recording. The PC sound is taken from all output devices.",
    'Nur das DBD-Fenster, ohne Overlay.':
        'Only the DBD window, without the overlay.',
    'Der PC-Ton im Sofort-Clip und beim Hochladen einer Runde. Darin können auch Musik und Stimmen aus anderen Programmen sein.':
        'The PC sound in the instant clip and when a round is uploaded. It can also hold music and voices from other programs.',
    'Sekunden vor der Runde mitspeichern':
        'Keep the seconds before the round',
    'Fog Scout nimmt das DBD-Fenster selbst auf und startet und stoppt je Runde. OBS braucht es dafür nicht.\nNur mit OBS gehen: Szenen wechseln, das Overlay im Video, die Qualität einstellen, Tonquellen einzelner anderer Programme und OBS mitstarten.':
        'Fog Scout records the DBD window by itself and starts and stops with each round. It does not need OBS for that.\nOnly with OBS: switching scenes, the overlay in the video, setting the quality, sound sources of single other programs and starting OBS along.',
    'Nimmt nur das DBD-Fenster auf. DBD muss auf „Fenster-Vollbild“ stehen.':
        'Records only the DBD window. DBD must be set to “Windowed Fullscreen”.',
    'Während einer Aufnahme lässt sich das nicht umstellen.':
        'This cannot be changed during a recording.',
    'Gilt ab der nächsten Aufnahme.':
        'Counts from the next recording.',
    'Fog Scout startet die Aufnahme am Ladebildschirm oder beim Map-Banner und stoppt sie beim erkannten Rundenende. OBS braucht es dafür nicht.':
        'Fog Scout starts the recording at the loading screen or the map banner and stops it when the end of the round is detected. It does not need OBS for that.',
    'Der Anfang einer Runde kommt mit in die Aufnahme, auch wenn sie erst beim Map-Banner beginnt. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird.':
        'The beginning of a round gets into the recording even if that starts only at the map banner. For this Fog Scout keeps writing to the recordings folder while DBD runs, and deletes what is not needed by itself.',
    'Mit jeder Aufnahme: die gedrückten Tasten der Runde kommen als kleine Datei neben die Aufnahme – der Clip-Editor zeigt sie als Spur und kann die Karte ins Video einbrennen. Die Datei wird mit der Aufnahme verschoben und gelöscht.':
        'With every recording: the keys held during the round go into a small file next to the recording – the clip editor shows them as a track and can burn the card into the video. The file is moved and deleted with the recording.',
    'Läuft DBD in einem kleinen Fenster (Bild kleiner als 1920×1080 oder schmaler als 16:9), zeigt das Programm im Spiel nichts – wie der Hauptschalter. Map-Erkennung, Statistik und Aufnahmen laufen weiter. Wird das Fenster wieder gross, erscheint das Overlay von selbst. Füllt DBD den ganzen Bildschirm, bleibt es da.':
        'If DBD runs in a small window (picture smaller than 1920×1080 or narrower than 16:9), the program shows nothing in the game – like the master switch. Map detection, statistics and recordings go on. When the window is big again, the overlay comes back by itself. If DBD fills the whole screen, it stays.',
    'Ordner, in den die Runden kommen – z. B. auf der externen Platte. Gemerkt wird das Laufwerk, nicht der Buchstabe: bekommt die Platte einen anderen, findet das Programm den Ordner trotzdem.':
        'Folder the rounds go into – e.g. on the external drive. The drive is remembered, not its letter: if the drive gets another one, the program still finds the folder.',
    'Das Map-Banner kommt erst einige Sekunden nach dem Spawn. Mit diesem Häkchen startet die Aufnahme schon, wenn nach der Lobby der Ladebildschirm kommt – ohne Lobby, mit Spawn. Das Banner benennt die Aufnahme danach. Kommt nach dem Laden 3 Minuten lang kein Banner, endet die Aufnahme und heisst „Unbekannte Map“. Führt das Laden zurück in die Lobby, endet sie als „Match nicht gestartet“.':
        'The map banner comes a few seconds after the spawn. With this box the recording starts as soon as the loading screen comes after the lobby – no lobby, with the spawn. The banner names the recording afterwards. Without a banner for 3 minutes after loading the recording ends and is called "Unknown map". If loading leads back to the lobby, it ends as "Match not started".',
    'Fog Scout zeigt nur, welche dieser Tasten gerade gedrückt sind: W, A, S, D, Q, E, R, Leertaste, Shift, Strg, die Maustasten und ein Gamepad (Knöpfe, Trigger, Sticks). Gelesen wird nur während einer Runde und nur, solange DBD das aktive Fenster ist – Tippen in anderen Programmen sieht Fog Scout nie. Nichts davon wird geloggt oder gesendet, und nichts geht an das Spiel; mit „Eingaben mit der Aufnahme speichern“ liegen die Tasten einer Runde als Datei neben ihrer Aufnahme (für den Clip-Editor). Eine offizielle Freigabe von Behaviour gibt es für solche Anzeigen nicht; sie geben keinen Spielvorteil.':
        'Fog Scout only shows which of these keys are held right now: W, A, S, D, Q, E, R, Space, Shift, Ctrl, the mouse buttons and a gamepad (buttons, triggers, sticks). They are read only during a round and only while DBD is the active window – Fog Scout never sees typing in other programs. Nothing of it is logged or sent, and nothing goes to the game; with "Save the inputs with the recording" a round\'s keys are kept as a file next to its recording (for the clip editor). Behaviour has no official approval for such displays; they give no advantage in the game.',
    'Hinter dem hörbaren Ton liegt in Aufnahmen und Sofort-Clips jede Quelle noch einmal auf einer eigenen Spur, auch eine abgewählte. An: Hochgeladen wird höchstens eine Tonspur. Bei Clips ist das der Ton, den du beim Abspielen hörst (keiner, wenn du jede Quelle abgeschaltet hast), bei Runden eine Mischung der Quellen, die für Sofort-Clips angehakt sind. Discord und Mikrofon bleiben also darin, wenn du sie dafür gewählt hast. Ist nicht sicher, welche Quelle wo liegt, etwa bei Runden und Clips aus Versionen vor 1.61 oder kurz nach einer Änderung am Ton in OBS, wird nicht hochgeladen und das gesagt. Fog Scout richtet sich nach den Spuren, die bei der Aufnahme gemeldet wurden, den Ton selbst prüft es nicht. Deine Datei bleibt unverändert, eine Kopie dafür wird nach dem Upload gelöscht. Aus: Die Datei geht mit allen Tonspuren hoch.':
        'Behind the audible sound, recordings and instant clips hold every source once more on a track of its own, even one you left out. On: at most one audio track is uploaded. For clips that is the sound you hear when playing them (none if you switched every source off), for rounds a mix of the sources ticked for instant clips. So Discord and microphone are in it if you chose them for that. If it is not certain which source is where, as in rounds and clips from versions before 1.61 or shortly after a change to the sound in OBS, nothing is uploaded and Fog Scout says so. Fog Scout goes by the tracks reported when it was recorded, it does not check the sound itself. Your file stays as it is, a copy made for this is deleted after the upload. Off: the file is uploaded with all its audio tracks.',
    'Mit OBS oder ohne nimmt Fog Scout jede Runde auf, benennt die Datei nach Map und Killer, setzt mit F8 Marken und räumt alte Aufnahmen nach Grösse auf.':
        'With OBS or without it, Fog Scout records every round, names the file after map and killer, sets marks with F8 and tidies old recordings by size.',
    'In deinen Aufnahmen können auch andere zu hören sein – über Discord, das Mikrofon oder den PC-Ton. Sag ihnen bitte vorher Bescheid und nimm nur auf, wenn alle im Gespräch einverstanden sind; vielerorts ist das Pflicht. Das gilt auch für Sofort-Clips (F8) und Uploads zu YouTube.':
        'Other people may be heard in your recordings too – through Discord, the microphone or the PC sound. Please tell them beforehand and only record when everyone in the call agrees; in many places this is required. The same goes for instant clips (F8) and uploads to YouTube.',
    'Discord wieder entfernen: Discord liegt auf einer eigenen Tonspur. Schalte es im Clip-Editor aus und speichere neu – die neue Datei ist dann ohne Discord. Die Aufnahme und der Sofort-Clip selbst behalten den Ton. Was davon zu YouTube geht, steht unter Einstellungen → Verbindungen → YouTube.':
        'Removing Discord again: it has an audio track of its own. Switch it off in the clip editor and save again – the new file is then without Discord. The recording and the instant clip themselves keep the sound. What of it goes to YouTube is set under Settings → Connections → YouTube.',
    'Im PC-Ton und im Hintergrund können Musik und Stimmen aus anderen Programmen sein. An Musik können andere Rechte haben.':
        'The PC sound and the background can hold music and voices from other programs. Others may own the rights to music.',
    'Der Ton deines Mikrofons im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.':
        'The sound of your microphone in the instant clip. Everyone in the call must agree to the recording.',
    'F8 legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die gewählten Quellen einzeln für den Clip-Editor. Dafür schreibt Fog Scout laufend in den Aufnahmeordner, solange DBD läuft, und löscht selbst, was nicht gebraucht wird. Die Marke in der Rundenaufnahme setzt F8 weiterhin.':
        "F8 puts the last seconds as an MP4 into the folder “Clips” – the picture is not re-encoded, it takes seconds. Track 1 is the sound mix chosen below (plays everywhere), behind it are the chosen sources one by one for the clip editor. For this Fog Scout keeps writing to the recordings folder while DBD runs, and deletes what is not needed by itself. F8 still sets the mark in the round's recording.",
    'PC-Ton':
        'PC sound',
    'Alles andere, was dein PC abspielt, auf einer eigenen Tonspur, ohne DBD und die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'Everything else your PC plays, on an audio track of its own, without DBD and the Discord app. Music, browser and other voice programs too.',
    'Der Hintergrund fehlt in der Aufnahme: Windows gibt ihn nicht her, oder zwei Discord-Programme sind offen.':
        'The background is missing from the recording: Windows does not hand it out, or two Discord programs are open.',
    'Der Ton von DBD fehlt in der Aufnahme: Windows gibt ihn nicht her. Etwas anderes nimmt Fog Scout dafür nicht auf.':
        'The sound of DBD is missing from the recording: Windows does not hand it out. Fog Scout records nothing else in its place.',
    'Nur der Ton von Dead by Daylight.':
        'Only the sound of Dead by Daylight.',
    'Nur der Ton von Dead by Daylight, ohne Musik, Browser und andere Programme. Ersetzt „PC-Ton“.':
        'Only the sound of Dead by Daylight, without music, browser and other programs. Replaces “PC sound”.',
    'Nur der Ton von DBD':
        'Only the sound of DBD',
    'Windows nimmt dann nur den Ton von Dead by Daylight auf. Musik, Browser und andere Programme fehlen, „PC-Ton“ geht dafür aus.':
        'Windows then records only the sound of Dead by Daylight. Music, browser and other programs are missing, “PC sound” is switched off for it.',
    'Dafür nennt Fog Scout Windows die Prozessnummer hinter dem DBD-Fenster. Es benutzt sie nur für den Ton, nur während es aufnimmt oder die letzten Sekunden mitlaufen, und speichert sie nirgends. Das Spiel wird dabei weder geöffnet noch ausgelesen oder verändert.':
        'For this, Fog Scout tells Windows the process number behind the DBD window. It uses it only for the sound, only while it is recording or keeping the last seconds, and stores it nowhere. The game is not opened, read or changed.',
    'Der Hersteller von Dead by Daylight hat das weder geprüft noch ausdrücklich erlaubt.':
        'The maker of Dead by Daylight has neither checked nor expressly allowed this.',
    'Gerade läuft eine Aufnahme: In ihr fehlt ab jetzt der Ton des Spiels. Besser nach der Runde umstellen.':
        'A recording is running right now: from now on the sound of the game is missing in it. Better switch after the round.',
    'Alles, was dein PC abspielt, ohne die Discord-App. Auch Musik, Browser und andere Sprachprogramme.':
        'Everything your PC plays, without the Discord app. Music, browser and other voice programs too.',
    'Discord-Sprachchat. Aus = der Clip hat keinen Discord-Ton.':
        'Discord voice chat. Off = the clip has no Discord sound.',
    'Dein Mikrofon. Aus = der Clip hat keinen Ton vom Mikrofon.':
        'Your microphone. Off = the clip has no sound from the microphone.',
    'Still in dieser Aufnahme: {names}.':
        'Silent in this recording: {names}.',
    'Welche Tonspur was enthält, ist hier nicht bekannt. Zu hören ist die erste.':
        'It is not known here which audio track holds what. You hear the first one.',
    'keine der gewählten Tonquellen gibt es in dieser Aufnahme einzeln, zum Beispiel weil sie den PC-Ton statt „DBD“ hat. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch':
        'none of the chosen sound sources is on its own in this recording, for example because it has the PC sound instead of “DBD”. Without the tick “Upload only the audible sound” it goes up with all its audio tracks',
    'Der Sofort-Clip ist stumm: Keine der dafür gewählten Tonquellen gibt es in dieser Aufnahme einzeln.':
        'The instant clip is silent: none of the sound sources chosen for it is on its own in this recording.',
    'Diese Aufnahme lässt sich nicht pausieren.':
        'This recording cannot be paused.',
    'mit dieser Aufnahme gibt es keine Sofort-Clips':
        'there are no instant clips with this recording',
    'Discord hat hier keine eigene Tonspur: Es geht nur an oder aus.':
        'Discord has no audio track of its own here: it can only be on or off.',
    'Das Spiel hat hier keine eigene Tonspur: Solange es an ist, gilt seine Lautstärke für den ganzen Ton.':
        'The game has no audio track of its own here: while it is on, its volume applies to all of the sound.',
    'Der Ton lässt sich hier nicht abspielen. Das Bild läuft weiter, der Export ist davon nicht betroffen.':
        'The sound cannot be played here. The picture goes on, the export is not affected by this.',
    'Die Grafikkarte hat abgebrochen – kodiere {file} mit dem Prozessor …':
        'The graphics card gave up – encoding {file} with the processor …',
    'Kodiere {file} mit dem Prozessor … {n} %':
        'Encoding {file} with the processor … {n}%',
    'Export mit der Grafikkarte abgebrochen: {why}':
        'Export with the graphics card aborted: {why}',
    'Der Prozessor hat übernommen.':
        'The processor took over.',
    'Aufnahme ist schwarz ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'Recording is black ({n}. round in a row): {file}. In DBD, choose “Windowed Fullscreen” under Graphics.',
    'Aufnahme liegt ausserhalb des Aufnahmeordners: {path}':
        'Recording is outside the recordings folder: {path}',
    'Aufnahme nicht möglich':
        'Cannot record',
    'Aufnahme nicht möglich: {why}':
        'Cannot record: {why}',
    'Das Aufnahme-Laufwerk ist fast voll.':
        'The recording drive is almost full.',
    'Das DBD-Fenster ist breiter als 4096 Punkte, so breit nimmt die Grafikkarte nicht auf. Stelle in DBD eine kleinere Auflösung ein.':
        'The DBD window is wider than 4096 pixels; the graphics card does not record that wide. Set a lower resolution in DBD.',
    'Das Mikrofon fehlt in der Aufnahme: Windows findet keines oder gibt es nicht frei.':
        'The microphone is missing in the recording: Windows finds none or does not allow access to it.',
    'Der Aufnahmeordner ist nicht erreichbar.':
        'The recording folder cannot be reached.',
    'Der Ton des PCs fehlt in der Aufnahme: Windows gibt ihn nicht her.':
        "The PC's sound is missing in the recording: Windows does not provide it.",
    'Die Aufnahme hat nicht reagiert.':
        'The recording did not respond.',
    'Die Aufnahme ist abgebrochen. Mehr dazu steht im Log.':
        'The recording broke off. The log says more.',
    'Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner.':
        'The recording could not be joined into one file. Its parts stay in the recording folder.',
    'Die letzten Sekunden liessen sich nicht speichern.':
        'The last seconds could not be saved.',
    'Discord fehlt in der Aufnahme: Es ist nicht offen. Sobald es läuft, wird es aufgenommen.':
        'Discord is missing in the recording: it is not open. It is recorded as soon as it runs.',
    'Fog Scout versucht es später noch einmal.':
        'Fog Scout will try again later.',
    'Windows fehlt ein Teil, den die Aufnahme braucht (Media Foundation).':
        'Windows lacks a part that recording needs (Media Foundation).',
    'Zwei Discord-Programme sind offen. Solange fehlt in der Aufnahme der Ton des PCs. Schliesse eines davon.':
        "Two Discord programs are open. Until you close one of them, the PC's sound is missing in the recording.",
    'Aufnahme sieht beschädigt aus ({why}): {file}':
        'Recording looks broken ({why}): {file}',
    'Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein oder starte DBD neu.':
        'Recording shows only a still picture ({n}. round in a row): {file}. In DBD, choose “Windowed Fullscreen” under Graphics or restart DBD.',
    'Aufnahmen mit Fog Scout':
        'Recordings with Fog Scout',
    'Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles.':
        'The recording has stopped – the rest of this round, or all of it, is missing.',
    'Die Aufnahme war schon zu Ende':
        'The recording had already ended',
    'Die Grafikkarte kann dieses Bild nicht aufnehmen.':
        'The graphics card cannot record this picture.',
    'Die letzten Sekunden laufen nicht mit: bis zum nächsten DBD-Start keine Sofort-Clips (F8) und kein Vorlauf.':
        'The last seconds are not being kept: no instant clips (F8) and no pre-roll until the next DBD start.',
    'Die letzten {n} s':
        'The last {n} s',
    'Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten.':
        'Fog Scout runs as administrator and does not record that way. Please start it normally.',
    'Fog Scout nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.':
        'Fog Scout records every round: start at the map banner, stop at the end of the round. Off: no new recording and no F8 clips – a running recording ends with the round as usual. Everything else under Settings → Recordings.',
    'Fog Scout nimmt jede Runde von selbst auf und benennt sie nach Map und Rolle. F8 speichert einen Clip, der Editor schneidet ihn.':
        'Fog Scout records every round by itself and names it after the map and your role. F8 saves a clip, the editor cuts it.',
    'Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein.':
        'No picture of DBD. In DBD, choose “Windowed Fullscreen” under Graphics.',
    'Neustart gerade nicht möglich: eine Runde oder eine Aufnahme läuft oder ein Clip wird gespeichert. Danach noch einmal versuchen.':
        'Cannot restart right now: a round or a recording is running or a clip is being saved. Try again afterwards.',
    'Noch keine Aufnahmen – aufgenommen wird ab dem nächsten Map-Banner. Runden erscheinen hier, Clips (F8 oder aus dem Editor) im Reiter „Clips“.':
        'No recordings yet – recording starts with the next map banner. Rounds show up here, clips (F8 or from the editor) on the "Clips" tab.',
    'Update gesperrt: eine Aufnahme läuft – der Neustart würde sie beenden. Aufnahme stoppen, dann noch einmal auf „Aktualisieren und neu starten“ klicken.':
        'Update locked: a recording is running – the restart would end it. Stop the recording, then click “Update and restart” again.',
    'Während einer Aufnahme wird nichts nachgetragen – sie wird gerade in den Aufnahmeordner geschrieben.':
        'Nothing is added while a recording runs – it is being written into the recordings folder.',
    'die Aufnahme endete vor dem Rundenende':
        'the recording ended before the round did',
    'die Aufnahme ist nicht angelaufen':
        'the recording did not start',
    'die Aufnahme liess sich nicht vorbereiten':
        'the recording could not be prepared',
    'die letzten Sekunden laufen gerade nicht mit':
        'the last seconds are not being kept right now',
    'die letzten Sekunden liessen sich nicht speichern':
        'the last seconds could not be saved',
    'die letzten {n} s für F8 laufen mit':
        'the last {n} s are kept for F8',
    'nicht benutzt':
        'not used',
    'nicht bereit':
        'not ready',
    'Keine Aufnahmen – Runden und Clips erscheinen hier, „Importieren“ holt eine andere Videodatei.':
        'No recordings – rounds and clips appear here, “Import” brings in another video file.',
    # ---- FSC-0112: the picture source in OBS
    'Bildquelle neu eingepasst: {name} ({old} → {new})': 'Picture source fitted again: {name} ({old} → {new})',
    'Das Bild füllt die Aufnahme nicht ganz. In OBS die Quelle „{name}“ anklicken, dann „Bearbeiten → Transformieren → An Bildschirm anpassen“ (Strg+F).':
        'The picture does not fill the recording. In OBS click the source “{name}”, then “Edit → Transform → Fit to screen” (Ctrl+F).',
    # ---- FSC-0110: the pages of the big editor
    'Ab hier':
        'From here',
    'Bis hier':
        'Until here',
    'Die Farbe als Zahl, z. B. #ff8800 – Eingabetaste übernimmt sie.':
        'The colour as a number, e.g. #ff8800 – Enter takes it.',
    'Diesen Kasten entfernen (Strg+Z holt ihn zurück).':
        'Remove this box (Ctrl+Z brings it back).',
    'Dieser Ton-Clip':
        'This sound clip',
    'Eigene Musik (Spur A2)':
        'Own music (track A2)',
    'Farbton':
        'Hue',
    'Freie Farbe':
        'Free colour',
    'Freie Farbe – ein Klick öffnet die Auswahl darunter, die letzte wird gemerkt.':
        'Free colour – a click opens the choice below, the last one is remembered.',
    'Ganze Aufnahme':
        'Whole recording',
    'Gefundener Text':
        'Text found',
    'Gespeichert':
        'Saved',
    'Hinzufügen':
        'Add',
    'Kasten {n}':
        'Box {n}',
    'Kästen in diesem Clip':
        'Boxes in this clip',
    'OBS hat dort nichts aufgenommen. In OBS prüfen: Quelle in der Szene der Aufnahme, nicht stumm, Spur angehakt.':
        'OBS recorded nothing there. Check in OBS: source in the scene of the recording, not muted, track ticked.',
    'Retusche':
        'Retouch',
    'Speichern = das Projekt zum Weiterbearbeiten (Strg+S): Schnitt, Ausschnitt, Zeichnungen, Zensur und Export-Einstellungen dieser Aufnahme.':
        'Save = the project to go on working on (Ctrl+S): cut, crop, drawings, censoring and export settings of this recording.',
    'Exportieren = das fertige Video.':
        'Export = the finished video.',
    'Sättigung und Helligkeit':
        'Saturation and brightness',
    'Zensur ist aus: Die Kästen sind im fertigen Clip nicht drin.':
        'Censoring is off: the boxes are not in the finished clip.',
    'Zuschauen':
        'Spectating',
    'in OBS aus':
        'off in OBS',
    'keine Quelle':
        'no source',
    'nichts aufgenommen':
        'nothing recorded',
    "Noch nichts geändert – das Projekt entsteht mit der ersten Änderung.":
        "Nothing changed yet – the project is made with the first change.",
    "Auf YouTube hochladen: zuerst in den Einstellungen unter Verbindungen mit YouTube verbinden.": "Upload to YouTube: first connect YouTube in the settings under Connections.",
    "Clip teilen": "Share clip",
    "Das Video ist auf YouTube, sein Link kommt gleich.": "The video is on YouTube, its link is on its way.",
    "Editor": "Editor",
    "Lautstärke: {n} %": "Volume {n} %",
    "Mehr: Aufnahmen nachtragen …": "More: add missing recordings …",
    "Nur Spielbild": "Game only",
    "Nur Spielbild: ohne die schwarzen Ränder der Aufnahme. Gilt nur für die Anzeige.": "Game only: without the black borders of the recording. Only changes what is shown here.",
    "Qualität und OBS-Werte": "Quality and OBS values",
    "Schon auf YouTube. Link und erneutes Hochladen stehen unter „…“.": "Already on YouTube. The link and uploading again are under “…”.",
    "Ton aus / an": "Sound off / on",
    "Wartet schon auf das Hochladen zu YouTube.": "Already waiting to be uploaded to YouTube.",
    "{n} Aufnahmen markiert": "{n} recordings marked",
    "{n} Clips markiert": "{n} clips marked",
    "Alle zurücksetzen": "Reset all",
    "Anzeige im Spiel": "In-game display",
    "Automatik und Farben": "Automation and colours",
    "Bei einem Down stoppen": "Stop on a down",
    "Chase starten": "Start chase",
    "Chase stoppen": "Stop chase",
    "Die längere Chase bekommt den Punkt.": "The longer chase gets the point.",
    "Dort lässt es sich auch mit der Maus verschieben.": "There it can also be moved with the mouse.",
    "Dunkle Fläche": "Dark area",
    "Ein zweiter Druck startet neu. Zeiten der höchsten Stufe laut Dead by Daylight Wiki.": "A second press starts again. Times of the highest tier according to the Dead by Daylight Wiki.",
    "Hook-Stufen zeigen": "Show hook stages",
    "Im Overlay …": "In the overlay …",
    "Im Spiel": "In game",
    "Noch keine Runde – sie steht hier, sobald beide Seiten dran waren.": "No round yet – it appears here once both sides had their turn.",
    "Punkt geholt": "Got the point",
    "Punkt: {name}": "Point: {name}",
    "Runde {n}": "Round {n}",
    "Seite wechseln": "Change side",
    "Taste für „{action}“": "Key for \"{action}\"",
    "Ton am Ende": "Sound at the end",
    "Unentschieden": "Draw",
    "Unhook automatisch starten": "Start unhook automatically",
    "höchstens 10 s darunter": "at most 10 s below",
    "ist als Nächstes dran": "is next",
    "länger als der Gegner": "longer than the opponent",
    "s": "s",
    "weiter darunter": "further below",
    # FSC-0095: the guide for the match data
    "Ab jetzt reicht es, nach dem Spielen die Stats-Seite zu öffnen. Unter Einstellungen → Match-Daten kann Fog Scout das übernehmen.":
        "From now on it is enough to open the stats page after playing. Under Settings → Match data, Fog Scout can do that for you.",
    "Adresse kopieren":
        "Copy address",
    "Adresse kopiert.":
        "Address copied.",
    "Anderer":
        "Other",
    "Anleitung öffnen":
        "Open the guide",
    "Auf Tampermonkey klicken und „Berechtigungen“ öffnen.":
        "Click Tampermonkey and open \"Permissions\".",
    "Auf der Seite deinen Browser wählen und die Erweiterung hinzufügen.":
        "Choose your browser on the page and add the extension.",
    "Auf der Stats-Seite anmelden":
        "Sign in on the stats page",
    "Bei Tampermonkey auf „Details“ klicken.":
        "Click \"Details\" at Tampermonkey.",
    "Bist du auf der Stats-Seite angemeldet, und zeigt sie Matches?":
        "Are you signed in on the stats page, and does it show matches?",
    "Das Einrichten dauert ein paar Minuten und ist nur einmal nötig.":
        "Setting it up takes a few minutes and is needed only once.",
    "Das Skript liess sich nicht kopieren. Mehr dazu steht im Log.":
        "The script could not be copied. The log says more.",
    "Das Skript liest nur mit, was die Stats-Seite selbst lädt. Es fragt nichts zusätzlich ab und speichert keine Namen anderer Spieler.":
        "The script only reads what the stats page loads itself. It asks for nothing more and saves no names of other players.",
    "Dein Login bleibt im Browser, Fog Scout sieht ihn nie.":
        "Your login stays in the browser, Fog Scout never sees it.",
    "Dein Skript ist veraltet. Klick auf „Skript installieren“ und bestätige es in Tampermonkey.":
        "Your script is out of date. Click \"Install script\" and confirm it in Tampermonkey.",
    "Den Schalter für Nutzerskripte einschalten („Allow User Scripts“) oder den Entwicklermodus („Developer mode“).":
        "Switch on \"Allow User Scripts\" or \"Developer mode\".",
    "Der Ordner, in den dein Browser Downloads speichert. Fog Scout liest dort nur seine eigenen Match-Dateien und löscht sie danach.":
        "The folder your browser saves downloads to. Fog Scout reads only its own match files there and deletes them afterwards.",
    "Die Adresse kopieren und oben im Browser einfügen: {address}":
        "Copy the address and paste it at the top of the browser: {address}",
    "Die Anleitung zeigt die Schritte für diesen Browser.":
        "The guide shows the steps for this browser.",
    "Die Datei liess sich nicht löschen. Du kannst sie selbst entfernen.":
        "The file could not be deleted. You can remove it yourself.",
    "Die Seite der Erweiterungen öffnen und Tampermonkey suchen.":
        "Open the extensions page and look for Tampermonkey.",
    "Die Seite liess sich nicht öffnen. Kopiere die Adresse in deinen Browser.":
        "The page could not be opened. Copy the address into your browser.",
    "Die Verbindung klappt. Auf der Stats-Seite stehen aber noch keine Matches.":
        "The connection works. But the stats page has no matches yet.",
    "Diesen Ordner gibt es gerade nicht: {folder}":
        "This folder is not there right now: {folder}",
    "Dieser Ordner lässt sich nicht lesen: {folder}":
        "This folder cannot be read: {folder}",
    "Lass Fog Scout neben dem Browser offen. Schliesst du die Anleitung, geht es später beim selben Schritt weiter.":
        "Leave Fog Scout open beside the browser. If you close the guide, you continue at the same step later.",
    "Schliesst die Anleitung. Sie merkt sich, wo du bist.":
        "Closes the guide. It remembers where you are.",
    "Ereignisse":
        "Events",
    "Notiz":
        "Note",
    "Datum":
        "Date",
    "Punkte":
        "Points",
    "Angaben zur Runde":
        "About the round",
    "Ein Klick springt kurz davor ins Video.":
        "A click jumps to just before it in the video.",
    "Einen Schritt zurück.":
        "One step back.",
    "Es kommt nichts an?":
        "Nothing arrives?",
    "Es sind schon {n} Matches gespeichert. Die Schritte kannst du trotzdem durchgehen.":
        "{n} matches are already saved. You can go through the steps all the same.",
    "Genaue Kills, Escapes und Bloodpoints":
        "Exact kills, escapes and bloodpoints",
    "Geschafft":
        "All done",
    "Gibt es diesen Schalter nicht: auf der Seite der Erweiterungen den „Entwicklermodus“ einschalten, auf Englisch „Developer mode“.":
        "If there is no such switch: turn on \"Developer mode\" on the extensions page.",
    "Hilfe von Tampermonkey":
        "Tampermonkey's help",
    "In welchen Ordner speichert dein Browser?":
        "Which folder does your browser save to?",
    "Ist das Skript in Tampermonkey vorhanden, eingeschaltet und ganz eingefügt?":
        "Is the script in Tampermonkey, switched on and pasted completely?",
    "Ist der Schalter aus Schritt 3 an? Danach die Stats-Seite neu laden.":
        "Is the switch from step 3 on? Then reload the stats page.",
    "Je nach Version des Browsers heissen die Schalter etwas anders.":
        "The names of the switches differ a little between browser versions.",
    "Kopiert das Skript in die Zwischenablage.":
        "Copies the script to the clipboard.",
    "Kopiert die Adresse in die Zwischenablage.":
        "Copies the address to the clipboard.",
    "Kopiert. In Tampermonkey „Neues Skript erstellen“ wählen, alles ersetzen (Strg+A, Strg+V) und mit Strg+S speichern.":
        "Copied. In Tampermonkey choose \"Create a new script\", replace everything (Ctrl+A, Ctrl+V) and save with Ctrl+S.",
    "Match-Daten einrichten":
        "Set up match data",
    "Nichts davon zu finden? Die Hilfe von Tampermonkey zeigt den Weg.":
        "Can't find either? Tampermonkey's help shows the way.",
    "Nimm das Konto, mit dem du spielst.":
        "Use the account you play with.",
    "Nimm den, mit dem du dich auf der Stats-Seite anmeldest. Die nächsten Schritte passen dann dazu.":
        "Take the one you sign in on the stats page with. The next steps then match it.",
    "Nutzerskripte erlauben. Fragt Firefox schon beim Hinzufügen danach: zustimmen.":
        "Allow user scripts. If Firefox asks for it when you add the extension: agree.",
    "Ohne diesen Schalter passiert nichts.":
        "Nothing happens without this switch.",
    "Ordner wählen …":
        "Choose folder …",
    "Schalter im Browser umlegen":
        "Turn on the switch in the browser",
    "Schalter zeigen":
        "Show the switch",
    "Schaut wieder in den Download-Ordner von Windows.":
        "Looks in Windows' download folder again.",
    "Schon früher einmal eingerichtet? Dann speichert das Skript nur neue Matches. „Alle Matches neu speichern“ holt alle noch einmal.":
        "Set up once before? Then the script saves new matches only. \"Save all matches again\" gets all of them once more.",
    "Seite konnte nicht geöffnet werden: {error}":
        "Could not open the page: {error}",
    "Serien zählt Fog Scout auch ohne diese Daten. Die genauen Zahlen stehen auf der Stats-Seite von Dead by Daylight. Dein Browser speichert sie in eine Datei, und Fog Scout liest sie.":
        "Fog Scout counts streaks without this data too. The exact numbers are on the stats page of Dead by Daylight. Your browser saves them to a file, and Fog Scout reads it.",
    "Skript installieren":
        "Install script",
    "Sobald die Datei da ist, geht es hier von selbst weiter. Fog Scout schaut alle paar Sekunden nach.":
        "As soon as the file is there, it goes on by itself here. Fog Scout looks every few seconds.",
    "Speichert dein Browser woanders? Fog Scout schaut in diesen Ordner: {folder}":
        "Does your browser save elsewhere? Fog Scout looks in this folder: {folder}",
    "Tampermonkey hinzufügen":
        "Add Tampermonkey",
    "Tampermonkey ist eine Erweiterung für den Browser. Sie führt das kleine Skript aus, das deine Matches speichert.":
        "Tampermonkey is an extension for the browser. It runs the small script that saves your matches.",
    "Tampermonkey öffnen":
        "Open Tampermonkey",
    "Warten auf deine Matches":
        "Waiting for your matches",
    "Warten, bis deine Matches zu sehen sind. Das Skript speichert sie dann von selbst.":
        "Wait until your matches are shown. The script then saves them by itself.",
    "Weiter nach dem Spiel: Solange Dead by Daylight läuft, öffnet Fog Scout keine Seite.":
        "Go on after the game: Fog Scout opens no page while Dead by Daylight is running.",
    "Welchen Browser benutzt du?":
        "Which browser do you use?",
    "Wieder der Download-Ordner":
        "Back to the download folder",
    "Zum nächsten Schritt.":
        "To the next step.",
    "Wähle zuerst einen Browser. Danach steht hier, wie es weitergeht.":
        "Choose a browser first. Then you see here how to go on.",
    "Öffnet die Anleitung: Schritt für Schritt zu Kills, Entkommen und Bloodpoints in der Statistik.":
        "Opens the guide: step by step to kills, escapes and Bloodpoints in the statistics.",
    "Zurück zu Schritt 3.":
        "Back to step 3.",
    "{name} ist da, lässt sich aber noch nicht lesen.":
        "{name} is there but cannot be read yet.",
    "{n} Matches gelesen, davon {new} neu.":
        "{n} matches read, {new} of them new.",
    "{n} Matches gelesen. Alle waren schon bekannt.":
        "{n} matches read. All of them were known already.",
    "Öffnet die Hilfe auf tampermonkey.net in deinem Browser.":
        "Opens the help on tampermonkey.net in your browser.",
    "Öffnet die Stats-Seite. Das Skript speichert ihre letzten 30 Matches noch einmal.":
        "Opens the stats page. The script saves its last 30 matches once more.",
    "Öffnet sich ein anderer Browser als deiner, kopiere die Adresse dorthin.":
        "If another browser than yours opens, copy the address into yours.",
    "Öffnet stats.deadbydaylight.com in deinem Browser.":
        "Opens stats.deadbydaylight.com in your browser.",
    "Öffnet tampermonkey.net in deinem Browser.":
        "Opens tampermonkey.net in your browser.",
    "„Nutzerscripts zulassen“ einschalten, auf Englisch „Allow User Scripts“.":
        "Switch on \"Allow User Scripts\".",
    "„Stats-Seite öffnen“ klicken und dich dort anmelden.":
        "Click \"Open stats page\" and sign in there.",
    "„Tampermonkey öffnen“ klicken.":
        "Click \"Open Tampermonkey\".",
    "„Skript installieren“ klicken.":
        "Click \"Install script\".",
    "Führt Schritt für Schritt durch das Einrichten der Match-Daten. Sie merkt sich, wo du bist.":
        "Goes through setting up the match data step by step. It remembers where you are.",
    'Add-ons: alle des gewählten Killers. Berechnet werden die mit Haste, Hindered, Mangled oder Aktionstempo; die Kraft selbst zählt nur dort mit, wo ein gewähltes Add-on sie verstärkt.':
        'Add-ons: all of the chosen killer. Worked out are those with Haste, Hindered, Mangled or an action speed; the power itself only counts where a chosen add-on strengthens it.',
    # FSC-0115: the calculator's page
    "Reparieren":
        "Repairing",
    "Heilen":
        "Healing",
    "Bewegung":
        "Movement",
    "Vaults":
        "Vaults",
    "Totems, Tore":
        "Totems, gates",
    "Am Haken":
        "At the hook",
    "Angriffe":
        "Attacks",
    "Ein Generator, alle zusammen":
        "One generator, everyone together",
    "wirkt hier nicht":
        "no effect here",
    "nicht berechnet":
        "not calculated",
    "kein Einfluss":
        "no influence",
    "Keine Perks":
        "No perks",
    "Items und Add-ons":
        "Items and add-ons",
    "Kicks des Killers":
        "The killer's kicks",
    "Add-ons des Killers":
        "The killer's add-ons",
    "Dein Ergebnis":
        "Your result",
    "Was die grosse Zahl zeigt":
        "What the large number shows",
    "Gespeicherter Build":
        "Saved build",
    "Name des Builds":
        "Name of the build",
    "Gespeichert: {name}":
        "Saved: {name}",
    "Build löschen":
        "Delete build",
    "„{name}“ aus den gespeicherten Builds löschen?":
        "Delete “{name}” from the saved builds?",
    "Die Balken zählen der Reihe nach. „Was bringt am meisten?“ zeigt dagegen, was ohne das Teil allein anders wäre – darum können sich die Zahlen unterscheiden.":
        "The bars add up one after the other. “What helps the most?” shows what would change without that one thing – so the numbers can differ.",
    "Was bringt am meisten?":
        "What helps the most?",
    "Noch nichts gewählt. Was in den Builds steckt, erscheint hier nach seiner Wirkung sortiert.":
        "Nothing chosen yet. What is in the builds appears here, sorted by its effect.",
    "Meine Builds":
        "My builds",
    "Letztes Loadout übernehmen":
        "Use last loadout",
    "So kommt die Zeit zustande":
        "How the time comes about",
    "So kommt das Tempo zustande":
        "How the speed comes about",
    "Für alle":
        "For all",
    "Great Checks":
        "Great checks",
    "Verfehlt":
        "Missed",
    "Kicks je Generator":
        "Kicks per generator",
    "Weg nach Kick":
        "Away after kick",
    "Laufweg":
        "Walk",
    "Alle Ergebnisse":
        "All results",
    "In die gewählte Karte laden":
        "Load into the chosen card",
    "In dieser Karte ist noch nichts gewählt.":
        "Nothing is chosen in this card yet.",
    "Mehr als {n} Builds lassen sich nicht speichern – zuerst einen löschen.":
        "No more than {n} builds can be saved – delete one first.",
    "Geladen: {name}":
        "Loaded: {name}",
    "Gelöscht: {name}":
        "Deleted: {name}",
    "fünf, alle zusammen":
        "five, everyone together",
    "ein Generator, alle":
        "one generator, everyone",
    "fünf, jeder allein":
        "five, each alone",
    "Ohne Grundwert gibt es hier nichts, was sich zusammensetzt.":
        "Without a base value there is nothing here to add up.",
    "Perk für {who}, Platz {n}":
        "Perk for {who}, slot {n}",
    "Add-on für {who}, Platz {n}":
        "Add-on for {who}, slot {n}",
    "Item für {who}":
        "Item for {who}",
    "Zuerst oben den Killer wählen – seine Add-ons stehen dann hier.":
        "Choose the killer above first – the add-ons are then listed here.",
    "Zuerst ein Item wählen – seine Add-ons stehen dann hier.":
        "Choose an item first – its add-ons are then listed here.",
    "Für dieses Item gibt es keine Add-ons.":
        "There are no add-ons for this item.",
    "Rechnet mit {n} % Great Skill Checks.":
        "Assumes {n} % great skill checks.",
    "der Killer kostet":
        "the killer costs",
    "Killer wählen":
        "Choose killer",
    "Spart {t} bei „{what}“.":
        "Saves {t} on “{what}”.",
    "Kostet {t} bei „{what}“.":
        "Costs {t} on “{what}”.",
    "Ändert „{what}“ um {t}.":
        "Changes “{what}” by {t}.",
    "Zählt hier mit, ändert mit diesen Builds aber nichts.":
        "Counts here, but changes nothing with these builds.",
    "Tokens: {names}":
        "Tokens: {names}",
    "Build speichern":
        "Save build",
    "Vergleich merken":
        "Keep for comparison",
    "Perks":
        "Perks",
    "Items":
        "Items",
    "Auf ein Feld klicken: hier steht, was es bringt.":
        "Click a tile: what it does is shown here.",
    "Wirkt nicht auf dieses Ergebnis, sondern in einem anderen Bereich.":
        "Does not affect this result, but another area.",
    "Ohne berechenbare Wirkung.":
        "Without a calculable effect.",
    "sortiert nach Wirkung auf dein Ergebnis":
        "sorted by effect on your result",
    "An: nur, was das Ergebnis ändert. Aus: alles, auch was hier nicht wirkt oder nicht berechnet wird.":
        "On: only what changes the result. Off: everything, also what has no effect here or is not calculated.",
    "Auswahl":
        "Selection",
    "leer":
        "empty",
    "Nichts gefunden.":
        "Nothing found.",
    "Zeigt oder verbirgt die gespeicherten Builds: laden, löschen und dem nächsten einen Namen geben. Sie liegen nur auf diesem PC.":
        "Shows or hides the saved builds: load, delete, and name the next one. They are kept on this PC only.",
    "Übernimmt Perks, Item bzw. Killer und Add-ons aus dem neuesten Match der importierten Match-Daten in den Rechner.":
        "Takes the perks, item or killer and add-ons of the newest match in the imported match data into the calculator.",
    "Speichert den Build der gewählten Karte unter dem Namen aus „Meine Builds“; ohne Namen nach seinem Inhalt. Derselbe Name ersetzt den alten Stand.":
        "Saves the build of the chosen card under the name typed in “My builds”; without a name, after its contents. The same name replaces the older one.",
    "Setzt den gespeicherten Build in die gewählte Karte. Einen Killer-Build immer in die Karte des Killers.":
        "Puts the saved build into the chosen card. A killer build always goes into the killer's card.",
    "Löscht den gespeicherten Build aus der Liste. Was in den Karten steht, bleibt.":
        "Deletes the saved build from the list. What is in the cards stays.",
    "Hält die jetzige Auswahl (Builds und Annahmen) als Build A fest. Oben und in der Tabelle steht er danach neben allem, was Sie ändern – so lassen sich zwei Builds vergleichen.":
        "Keeps the current choice (builds and assumptions) as build A. It then stands beside everything you change, at the top and in the table – so two builds can be compared.",
    "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu bleibt gemerkt.":
        "Shows step by step what the builds and the killer change about the result. Open or closed is remembered.",
    "Setzt das Gezeigte in den gewählten Platz. Geht auch mit einem Doppelklick auf das Feld.":
        "Puts what is shown into the chosen slot. A double click on the tile does the same.",
    "Setzt das Gezeigte bei jedem Survivor des Teams ein, der es noch nicht hat und einen freien Platz dafür hat. Ein Item ersetzt das bisherige.":
        "Puts what is shown into the build of every survivor of the team who does not have it yet and has a free slot. An item replaces the present one.",
    "Leert den gewählten Platz. Geht auch mit einem Rechtsklick auf den Platz oder mit Entf.":
        "Empties the chosen slot. A right click on the slot or Del does the same.",
    "Übernimmt den Build der gewählten Karte – Perks, Item, Add-ons – für alle Survivor des Teams.":
        "Uses the build of the chosen card – perks, item, add-ons – for every survivor of the team.",
    # FSC-0100: OBS einrichten
    "Von Hand geht es so: in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server einschalten, dann Port und Passwort hier eintragen.":
        "By hand: in OBS open Tools → WebSocket Server Settings and switch the server on, then enter port and password here.",
    "Bitte OBS schliessen. Danach geht es von selbst weiter.":
        "Please close OBS. It then continues by itself.",
    "Bitte jetzt OBS öffnen. Fog Scout verbindet sich dann von selbst.":
        "Now please open OBS. Fog Scout then connects by itself.",
    "OBS antwortet nicht. Bitte OBS einmal schliessen und wieder öffnen.":
        "OBS does not answer. Please close OBS and open it again.",
    "OBS ist verbunden. Port und Passwort sind übernommen.":
        "OBS is connected. Port and password have been taken over.",
    "Fog Scout läuft als Administrator und ändert dann nichts an OBS.":
        "Fog Scout is running as administrator and then changes nothing in OBS.",
    "OBS nicht gefunden. Du bekommst es kostenlos auf obsproject.com.":
        "OBS not found. You can get it for free at obsproject.com.",
    "Dein OBS ist eine portable Version, die Fog Scout nicht einrichten kann.":
        "Your OBS is a portable version, which Fog Scout cannot set up.",
    "Der WebSocket-Server von OBS ist ohne Passwort eingestellt. Andere Geräte in deinem Netz könnten OBS damit steuern, darum schaltet Fog Scout ihn nicht ein.":
        "The WebSocket server of OBS is set to work without a password. Other devices in your network could control OBS that way, so Fog Scout does not switch it on.",
    "Fog Scout kann die Einstellungen von OBS nicht sicher ändern.":
        "Fog Scout cannot safely change the settings of OBS.",
    "Zu lange auf OBS gewartet. Versuche es noch einmal.":
        "Waited too long for OBS. Please try again.",
    "Port oder Passwort wurde inzwischen von Hand geändert, darum wurde nichts übernommen.":
        "Port or password was changed by hand meanwhile, so nothing was taken over.",
    "Der WebSocket-Server in OBS ist schon eingeschaltet.":
        "The WebSocket server in OBS is already switched on.",
    # the page "Einstellungen" (FSC-0118)
    "Zeigt oder verbirgt die Karte.": "Shows or hides the map.",
    "Nächste Fassung derselben Map.": "Next version of the same map.",
    "Karte im Spiel mit der Maus ziehen.": "Drag the map with the mouse in the game.",
    "Dreht um 90 Grad.": "Turns it by 90 degrees.",
    "Bei Maps mit mehreren Etagen.": "For maps with several floors.",
    "Sucht den Map-Namen sofort.": "Looks for the map name at once.",
    "Nimmt die Karte weg und sucht neu.": "Takes the map away and looks again.",
    "Zählt für deine Serie.": "Counts for your streak.",
    "Beendet deine Serie.": "Ends your streak.",
    "Speichert zugleich den Sofort-Clip.": "Saves the instant clip as well.",
    "Auch ausserhalb einer Runde.": "Also outside a round.",
    "Stoppt alle vier.": "Stops all four.",
    "Du wechselst zwischen Killer und Survivor.": "You switch between killer and survivor.",
    "So sieht Fog Scout aus.": "What Fog Scout looks like.",
    "Was beim Anmelden und Minimieren geschieht.": "What happens when you sign in and minimise.",
    "Sicherung": "Backup",
    "Damit nichts verloren geht.": "So that nothing gets lost.",
    "Fog Scout fragt vorher nach.": "Fog Scout asks first.",
    "Im Match": "In the match",
    "Was Fog Scout vom Bildschirm liest.": "What Fog Scout reads from the screen.",
    "Sprache im Spiel": "Language in the game",
    "Map-Namen": "Map names",
    "Selten nötig.": "Rarely needed.",
    "Nach der Runde": "After the round",
    "Beginn und Ende": "Start and end",
    "Bild und Ton": "Picture and sound",
    "Was im Video zu sehen und zu hören ist.": "What the video shows and what you hear.",
    "Mehr mit OBS": "More with OBS",
    "Von stats.deadbydaylight.com.": "From stats.deadbydaylight.com.",
    "Runden, die nicht als normale zählen.": "Rounds that do not count as normal ones.",
    "Dienste": "Services",
    "Jeder ist freiwillig. Fog Scout läuft auch ohne.": "Each is optional. Fog Scout works without them too.",
    "Gelten auch im Spiel. Zum Ändern die Tasten anklicken und neue drücken.":
        "They work in the game too. To change one, click the keys and press new ones.",
    "Pop-up": "Pop-up",
    "Ganze Platte": "Whole drive",
    "Sprache / Language": "Language / Sprache",
    "Für Fog Scout. Die Sprache im Spiel steht unter Erkennung.":
        "For Fog Scout. The language of the game is under Detection.",
    "Hell, dunkel oder fast schwarz für OLED-Bildschirme.": "Light, dark or almost black for OLED screens.",
    "Für Schalter, Knöpfe und Markierungen.": "For switches, buttons and highlights.",
    "Dunkelgrüne Flächen, helle Schrift wie Papier, Bernstein als Farbe.":
        "Dark green surfaces, light paper-like writing, amber as the colour.",
    "Für alle Seiten von Fog Scout, nicht für das Overlay im Spiel.":
        "For all pages of Fog Scout, not for the overlay in the game.",
    "Anordnung": "Arrangement",
    "Seiten, Reiter und Kästen wieder in der ursprünglichen Reihenfolge.":
        "Pages, tabs and boxes back in their original order.",
    "Startet nach der Anmeldung und wartet unten rechts bei der Uhr.":
        "Starts after you sign in and waits at the bottom right by the clock.",
    "Beim Minimieren zur Uhr": "Minimise to the clock",
    "Das Fenster verschwindet aus der Taskleiste. Doppelklick auf das Symbol holt es zurück.":
        "The window leaves the taskbar. A double click on the icon brings it back.",
    "Führt noch einmal Schritt für Schritt durch das Wichtigste.":
        "Leads you through the most important things again, step by step.",
    "Version": "Version",
    "Fragt GitHub, nur bei diesem Klick.": "Asks GitHub, only on this click.",
    "Neue Version": "New version",
    "Installiert wird nie, solange DBD läuft.": "Never installs while DBD is running.",
    "Updates beim Start holen": "Get updates at the start",
    "Nur über die Verknüpfung. Eigene Änderungen werden nie überschrieben.":
        "Only via the shortcut. Your own changes are never overwritten.",
    "Tägliche Kopie": "Daily copy",
    "Runden und Match-Daten, jeweils die letzten 14 Stände.": "Rounds and match data, the last 14 copies of each.",
    "Runden, Match-Daten, Einstellungen und eigene Karten in einer Datei. Ohne Aufnahmen.":
        "Rounds, match data, settings and your own maps in one file. Without recordings.",
    "In eine Datei speichern oder aus einer Datei laden.": "Save to a file or load from a file.",
    "Ordner": "Folders",
    "Deine Daten und die mitgelieferten Karten im Explorer.": "Your data and the supplied maps in Explorer.",
    "Fragt vorher nach und legt eine Kopie an.": "Asks first and makes a copy.",
    "Runden, Match-Daten, eigene Bilder und Notizen bleiben. Danach startet Fog Scout neu.":
        "Rounds, match data, your own pictures and notes stay. Fog Scout restarts afterwards.",
    "Map automatisch erkennen": "Detect the map automatically",
    "Die passende Karte erscheint, sobald der Map-Name im Spiel steht.":
        "The right map appears as soon as its name shows in the game.",
    "Nach der Runde ausblenden": "Hide after the round",
    "Auch in der Lobby, beim Laden und wenn DBD zu ist.": "Also in the lobby, while loading and when DBD is closed.",
    "In Menüs ausblenden": "Hide in menus",
    "Solange im Spiel der Mauszeiger zu sehen ist, zum Beispiel mit Esc.":
        "While the mouse pointer is visible in the game, for example with Esc.",
    "Punkte mitzählen": "Count the points",
    "Zählt die Punkte oben rechts und speichert sie je Kategorie bei der Runde.":
        "Counts the points at the top right and saves them by category with the round.",
    "Ergebnis mitschreiben": "Note the result",
    "Merkt sich am Ende, wer entkommen ist, bis die offiziellen Daten da sind.":
        "Remembers at the end who escaped, until the official data is there.",
    "Sprachen im Spiel": "Languages in the game",
    "In welchen Sprachen Fog Scout Map-Namen sucht.": "The languages in which Fog Scout looks for map names.",
    "Sprache selbst erkennen": "Detect the language itself",
    "Steht das Spiel auf einer anderen Sprache, kommt sie von selbst dazu.":
        "If the game is set to another language, it is added by itself.",
    "Auch erkennen, wenn etwas über DBD liegt": "Detect even when something covers DBD",
    "Zum Beispiel ein Browserfenster. Nur solange DBD im Hintergrund ist.":
        "A browser window, for example. Only while DBD is in the background.",
    "Wie oft nachsehen": "How often to look",
    "Mehr Blicke erkennen die Map etwas früher und brauchen mehr Leistung.":
        "More looks find the map a little sooner and need more power.",
    "Verdecktes Fenster, wie oft nachgesehen wird": "Covered window, how often to look",
    "Mit Ton, damit du in der Wartezeit etwas anderes tun kannst.":
        "With a sound, so you can do something else while you wait.",
    "READY nicht vergessen": "Do not forget READY",
    "Wenn der Countdown abläuft und du noch nicht bereit bist.":
        "When the countdown runs out and you are not ready yet.",
    "Runde ohne Blutpunkte": "Round without bloodpoints",
    "Dein Bestand ist nach der Runde gleich, das Limit ist wohl erreicht.":
        "You have as many after the round as before, so the limit is probably reached.",
    "Eine Minute nach Beginn stand noch kein Map-Name im Bild.":
        "A minute after the start there was still no map name in the picture.",
    "Bilanz der Sitzung": "Numbers of the session",
    "Runden, Spielzeit und Kills, sobald du DBD beendest.": "Rounds, play time and kills as soon as you close DBD.",
    "Match-Daten holen": "Fetch match data",
    "Wenn viele Runden noch nicht mit der Stats-Seite abgeglichen sind.":
        "When many rounds are not synced with the stats page yet.",
    "Match-Daten eingelesen": "Match data read in",
    "Wie viele Matches dazukamen und dass die Datei gelöscht ist.":
        "How many matches were added and that the file is deleted.",
    "Nur wenn DBD im Hintergrund ist": "Only when DBD is in the background",
    "Solange du im Spiel bist, bleibt es still.": "It stays quiet while you are in the game.",
    "Meldung ausprobieren": "Try a message",
    "Im Spiel erscheint ein eigenes Fenster unten rechts, sonst eine Meldung von Windows.":
        "In the game a window of its own appears at the bottom right, otherwise a Windows message.",
    "Aufnehmen mit": "Record with",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm.":
        "OBS offers more choice, Fog Scout needs no second program.",
    "Startet und stoppt von selbst.": "Starts and stops by itself.",
    "Ordner für Aufnahmen": "Folder for recordings",
    "Ist er voll, gehen die ältesten Aufnahmen zuerst.": "When it is full, the oldest recordings go first.",
    "Schon beim Laden beginnen": "Begin while loading",
    "Der Anfang der Runde ist sicher drauf, dazu der Ladebildschirm.":
        "The start of the round is surely in it, and the loading screen too.",
    "Nach dem Ende weiter aufnehmen": "Keep recording after the end",
    "So ist das Ergebnis noch zu sehen.": "So the result can still be seen.",
    "Sekunden davor mitspeichern": "Save the seconds before too",
    "Nimmt mit, was kurz vor der Aufnahme war.": "Takes along what happened just before the recording.",
    "Nur das DBD-Fenster": "Only the DBD window",
    "Ohne Discord, Benachrichtigungen und andere Fenster.": "Without Discord, notifications and other windows.",
    "Overlay ins Video": "Overlay in the video",
    "Wähle, was davon im Video zu sehen ist.": "Choose which parts of it the video shows.",
    "Stellt OBS ein, sobald DBD startet.": "Sets up OBS as soon as DBD starts.",
    "Sofort-Clip mit F8": "Instant clip with F8",
    "Speichert die letzten Sekunden als eigenes Video.": "Saves the last seconds as a video of its own.",
    "Editor-Projekte von selbst speichern": "Save editor projects by themselves",
    "Ausgeschaltet speichert nur Strg+S.": "Switched off, only Ctrl+S saves.",
    "Farming-Runden getrennt ablegen": "Keep farming rounds apart",
    "Behaltene Aufnahmen und solche mit einer Marke bleiben.": "Kept recordings and those with a mark stay.",
    "OBS mit DBD starten": "Start OBS with DBD",
    "Falls es noch nicht läuft. OBS öffnet sich minimiert.": "If it is not running yet. OBS opens minimised.",
    "Zwischenspeicher nur beim Spielen": "Replay buffer only while playing",
    "Startet den Wiederholungspuffer von OBS mit DBD und stoppt ihn danach. F8 braucht ihn.":
        "Starts OBS's replay buffer with DBD and stops it afterwards. F8 needs it.",
    "Szene mit dem Spiel wechseln": "Switch scenes with the game",
    "Zum Beispiel mit Kamera in der Lobby und ohne im Match.":
        "For example with a camera in the lobby and without one in the match.",
    "Zugang zu OBS": "Access to OBS",
    "OBS mitstarten, Zwischenspeicher, Szenen wechseln": "Start OBS too, replay buffer, switch scenes",
    "Abgleich": "Sync",
    "Stats-Seite nach dem Spielen öffnen": "Open the stats page after playing",
    "Holt die letzten 30 Matches, sobald du DBD beendest. Nie während des Spiels.":
        "Fetches the last 30 matches as soon as you close DBD. Never during the game.",
    "Im Browser einrichten": "Set up in the browser",
    "Einmal nötig, damit die Seite deine Matches speichert.": "Needed once, so that the page saves your matches.",
    "Ohne Crossplay ist Farming": "Without crossplay it is farming",
    "Runden, bei denen Crossplay in der Lobby aus war.": "Rounds with crossplay switched off in the lobby.",
    "Alle Runden auf diesem Server": "All rounds on this server",
    "Zählen ebenfalls als Farming.": "Count as farming too.",
    "Farming-Gegner": "Farming opponents",
    "Rechtsklick auf einen Charakter unter Statistik › Gegner.":
        "Right-click a character under Statistics › Opponents.",
    "Alle Matches neu holen": "Fetch all matches again",
    "Die letzten 30, zum Beispiel nach einer Neuinstallation.": "The last 30, for example after a new installation.",
    "Für die Fehlersuche: nur Feldnamen, keine Werte.": "For troubleshooting: only field names, no values.",
    "Neu holen, Aufbau speichern": "Fetch again, save the structure",
    "Nimmt deine Runden auf.": "Records your rounds.",
    "Zeigt in der Musikkarte, was als Nächstes kommt.": "Shows in the music card what comes next.",
    "Lädt deine Clips hoch, Runden nur auf Wunsch.": "Uploads your clips, rounds only if you want.",
    "Hilft in der Suche und in den Editoren, nur auf deinen Klick.":
        "Helps in the search and the editors, only on your click.",
    "Spielserver": "Game servers",
    "Welche Regionen DBD für dich nehmen darf, mit Ping.": "Which regions DBD may use for you, with ping.",
    "Alle Tasten zurücksetzen": "Reset all keys",
    "Setzt alle auf die Belegung vom ersten Start.": "Sets them all back to the keys of the first start.",
    "Fragen und Ideen": "Questions and ideas",
    "Starten": "Start",
    "Jetzt suchen": "Search now",
    "Sichern …": "Back up …",
    "Wiederherstellen …": "Restore …",
    "Importieren …": "Import …",
    "Daten öffnen": "Open data",
    "Karten öffnen": "Open maps",
    "Löschen …": "Delete …",
    "Zurücksetzen …": "Reset …",
    "{n} pro Sekunde": "{n} per second",
    "Testen": "Test",
    "Ändern …": "Change …",
    "Skript kopieren": "Copy script",
    "Öffnen": "Open",
    "Meldungen": "Messages",
    "Mit der Runde zu einer Datei verbinden": "Join with the round into one file",
    "Sonst liegt der Anfang als eigene Datei daneben.": "Otherwise the start lies beside it as a file of its own.",
    "Im Video zeigen": "Show in the video",
    "Aufnehmen": "Record",
    "Jede Quelle auf eigener Tonspur": "Each source on a track of its own",
    "So kannst du später im Clip-Editor zum Beispiel Discord ausschalten.":
        "So you can switch Discord off later in the clip editor, for example.",
    "Kurze Meldung zeigen": "Show a short message",
    "Unten rechts, auch im Spiel, ohne Ton.": "At the bottom right, in the game too, without a sound.",
    "Zugang": "Access",
    "„Als nächstes“ zeigen": "Show “Up next”",
    "Unter oder neben dem laufenden Lied.": "Below or beside the current song.",
    "Einmal einrichten": "Set up once",
    "Clips von selbst hochladen": "Upload clips by themselves",
    "Wer sie sehen darf": "Who may see them",
    "In Playlists einsortieren": "Sort into playlists",
    "Danach einmal neu verbinden.": "Connect again once afterwards.",
    "Dienst": "Service",
    "Jeder hat seinen eigenen Schlüssel, sein Modell und seine Kosten.":
        "Each has its own key, its own model and its own costs.",
    "Fragen in der Suche": "Questions in the search",
    "Fragen zur Statistik": "Questions about the statistics",
    "Vorschläge im Clip-Editor": "Suggestions in the clip editor",
    "Dabei Standbilder mitschicken": "Send still pictures along",
    "Vorschläge im Bild-Editor": "Suggestions in the picture editor",
    "Was gesendet wird": "What is sent",
    "Kosten": "Costs",
    "Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Everyone in the talk must agree to the recording.",
    "In Lobby und Menü": "In lobby and menu",
    "Dashboard öffnen": "Open dashboard",
    "Trennen": "Disconnect",
    "Datei laden …": "Load file …",
    "Schlüssel (API-Key)": "Key (API key)",
    "Übriger PC-Ton": "Other PC sound",
    "Alles zusammen": "All together",
    "Ein": "On",
    "heute": "today",
    "nichts": "nothing",
    "gestern": "yesterday",
    "{n} von {total} Meldungen sind ein.": "{n} of {total} messages are on.",
    "Kostenlos und offen, ein Fan-Projekt.": "Free and open, a fan project.",
    "{used} belegt, {free} frei. Voll? Dann gehen die ältesten.":
        "{used} used, {free} free. Full? Then the oldest go.",
    "zuletzt {day}": "last {day}",
    "keine": "none",
    "ein": "on",
    "Maps werden von selbst erkannt.": "Maps are detected by themselves.",
    "Maps werden nicht von selbst erkannt.": "Maps are not detected by themselves.",
    "{n} fehlen": "{n} missing",
    "{n} offen": "{n} open",
    "Noch keine offiziellen Match-Daten.": "No official match data yet.",
    "{n} von {total} Diensten verbunden, Spielserver: {words}.":
        "{n} of {total} services connected, game servers: {words}.",
    "{n} von {total} Diensten verbunden.": "{n} of {total} services connected.",
    "{n} von {total} Hotkeys belegt, keiner doppelt.": "{n} of {total} hotkeys set, none twice.",
    "{n} von {total} Hotkeys belegt, {double} doppelt.": "{n} of {total} hotkeys set, {double} twice.",
    "Letzte Aufnahme": "Last recording",
    "alles abgeglichen": "all synced",
    "{n} Runden seit dem letzten Abgleich.": "{n} rounds since the last sync.",
    "Alle Runden sind abgeglichen.": "All rounds are synced.",
    "Ohne": "None",
    "Belegt": "Set",
    "Ohne Taste": "Without a key",
    "Doppelt": "Twice",
    "Nur solange DBD vorne ist": "Only while DBD is in front",
    "Mehr dazu": "More about it",
    "Zuklappen": "Close",
    "{n} geändert": "{n} changed",
    "In Einstellungen suchen": "Search the settings",
    "Zeigt nur, was du anders eingestellt hast als beim ersten Start":
        "Shows only what you set differently from the first start",
    "Weitere zeigen": "Show more",
    "Suche": "Search",
    "Geändert": "Changed",
    "{n} Einstellungen, ein Klick links öffnet wieder einen Bereich.":
        "{n} settings, a click on the left opens an area again.",
    "Wofür": "What for",
    "Zustand": "State",
    "Auf Standard: {value}": "To the default: {value}",
    "Deine Belegung": "Your keys",
    "Alles wie beim ersten Start.": "Everything as at the first start.",
    "Noch keine Aufnahme. Die nächste erscheint hier.": "No recording yet. The next one appears here.",
    "Stand": "State of things",
    "Anders als beim ersten Start": "Different from the first start",
    "Runde": "Round",
    # the page "Einstellungen" (FSC-0118)
    "Programmstart": "Start-up",
    "Runden werden nicht aufgenommen.": "Rounds are not recorded.",
    "Jede Runde wird mit {name} aufgenommen, {size} frei.": "Every round is recorded with {name}, {size} free.",
    "Jede Runde wird mit {name} aufgenommen.": "Every round is recorded with {name}.",
    "Fog Scout {version}, letzte Sicherung {day}.": "Fog Scout {version}, last backup {day}.",
    "Fog Scout {version}, noch keine Sicherung.": "Fog Scout {version}, no backup yet.",
    # FSC-0097: one rule for every streak
    "Serie {n}":
        "Streak {n}",
    "{n} vom Bildschirm oder von Hand":
        "{n} from the screen or by hand",
    "keine Killer-Runden mit Ergebnis":
        "no killer rounds with a result",
    "keine Survivor-Runden mit Ergebnis":
        "no survivor rounds with a result",
    "zählt nicht (von Hand)":
        "not counted (by hand)",
    "wahrscheinlich {result}":
        "probably {result}",
    "{result} (laut Ergebnis)":
        "{result} (per the result screen)",
    # FSC-0097: the overview asks for an unclear result
    "1 Runde braucht dein Ergebnis":
        "1 round needs your result",
    "{n} Runden brauchen dein Ergebnis":
        "{n} rounds need your result",
    "Alle ansehen":
        "Show all",
    "Die Runde zählt in keiner Serie. Ändern kannst du das unter Statistik → Letzte Runden.":
        "The round counts in no streak. You can change this under Statistics → Last rounds.",
    "Ergebnis nicht gespeichert, die Datei ist gerade gesperrt. Bitte noch einmal klicken.":
        "Result not saved, the file is locked right now. Please click again.",
    "Ergebnis unbekannt":
        "result unknown",
    "Letzte Antwort zurückgenommen.":
        "Last answer taken back.",
    "Nein, gewonnen":
        "No, won",
    "Nein, verloren":
        "No, lost",
    "Nicht zählen":
        "Don't count",
    "Nimmt deine letzte Antwort zurück: {round}":
        "Takes back your last answer: {round}",
    "Zeigt alle offenen Runden markiert unter Statistik → Letzte Runden.":
        "Shows all open rounds marked under Statistics → Last rounds.",
    "Zählt die Runde in den Serien als gewonnen, bis die Stats-Seite sie kennt.":
        "Counts the round as won in the streaks until the stats page has it.",
    "Zählt die Runde in den Serien als verloren, bis die Stats-Seite sie kennt.":
        "Counts the round as lost in the streaks until the stats page has it.",
    "als gewonnen gezählt":
        "counted as won",
    "als verloren gezählt":
        "counted as lost",
    "wird nicht gezählt":
        "not counted",
    "gewonnen":
        "won",
    "verloren":
        "lost",
    "noch {n} offen":
        "{n} more open",
    # FSC-0100: der Knopf
    "OBS einrichten":
        "Set up OBS",
    "obsproject.com öffnen":
        "Open obsproject.com",
    "Schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. Nur auf deinen Klick.":
        "Switches on the WebSocket server in OBS and takes over port and password. Only when you click.",
    "Fog Scout schaltet in OBS den WebSocket-Server ein und übernimmt Port und Passwort. OBS muss dafür einmal geschlossen sein.":
        "Fog Scout switches on the WebSocket server in OBS and takes over port and password. OBS has to be closed once for this.",
    "Hört auf zu warten. Deine bisherigen Werte bleiben.":
        "Stops waiting. Your previous values stay.",
    "Öffnet die Download-Seite von OBS im Browser. Fog Scout lädt und installiert nichts.":
        "Opens the download page of OBS in the browser. Fog Scout downloads and installs nothing.",
    # FSC-0100: kurze Pause
    "Einen Moment …":
        "One moment …",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken.":
        "A Tampermonkey tab opens in the browser. Click \"Install\" there.",
    "Zeigt der Browser nur Text? Dann fehlt Tampermonkey oder der Schalter ist aus. Geh zurück zu Schritt 2 oder 3.":
        "Does the browser only show text? Then Tampermonkey is missing or the switch is off. Go back to step 2 or 3.",
    "Klappt das nicht, oder öffnet sich ein anderer Browser als deiner? Dann nimm „Skript kopieren“.":
        "Does that not work, or does another browser than yours open? Then use \"Copy script\".",
    "Lösch danach in Tampermonkey das alte Skript „DbD Map Scout – match export“, sonst speichern beide.":
        "Then delete the old script \"DbD Map Scout – match export\" in Tampermonkey, otherwise both save.",
    "Die Seite liess sich nicht öffnen. Nimm „Skript kopieren“.":
        "The page could not be opened. Use \"Copy script\".",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub.":
        "Opens the script in your browser, from Fog Scout's page on GitHub.",
    "Im Browser öffnet sich ein Tab von Tampermonkey. Dort auf „Installieren“ klicken. Zeigt der Browser nur Text, fehlt Tampermonkey oder der Schalter für Nutzerskripte ist aus. Die Anleitung unter Einstellungen → Match-Daten hilft weiter.":
        "A Tampermonkey tab opens in the browser. Click \"Install\" there. If the browser only shows text, Tampermonkey is missing or the switch for user scripts is off. The guide under Settings → Match data helps.",
    "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub. Tampermonkey fragt dann, ob du es installieren willst. Fog Scout lädt es nie selbst. Solange DBD läuft, öffnet sich nichts.":
        "Opens the script in your browser, from Fog Scout's page on GitHub. Tampermonkey then asks whether you want to install it. Fog Scout never downloads it itself. Nothing opens while DBD is running.",
    "Eine Station zurück (Pfeil nach links).":
        "One stop back (left arrow).",
    "Weiter (Eingabe oder Pfeil nach rechts).":
        "Next (Enter or right arrow).",
    "Beendet die Einführung (Esc).":
        "Ends the introduction (Esc).",
    "Einführung geschlossen: Fehler an der Station {name}":
        "Introduction closed: error at the stop {name}",
    "Einführung: Ziel der Station {name} nicht gefunden – die Karte steht in der Mitte.":
        "Introduction: target of the stop {name} not found – the card is in the middle.",
    "Willkommen bei Fog Scout":
        "Welcome to Fog Scout",
    "In rund zwei Minuten siehst du, was das Programm für dich macht. An deinen Einstellungen ändert sich dabei nichts.":
        "In about two minutes you see what the program does for you. None of your settings change.",
    "Los geht’s":
        "Let's go",
    "Das meiste passiert von selbst":
        "Most of it happens by itself",
    "Starte einfach DBD. Fog Scout erkennt die Map, zeigt dir die Karte im Spiel und blendet sie nach der Runde wieder aus. Hier siehst du, was gerade läuft.":
        "Just start DBD. Fog Scout recognises the map, shows you its callout map in the game and hides it again after the round. Here you see what is going on.",
    "Du bestimmst, was im Spiel erscheint":
        "You decide what appears in the game",
    "In dieser Reihe schaltest du die Elemente ein und aus. Mit „Anordnen“ schiebst du sie dorthin, wo du sie haben willst.":
        "In this row you turn the elements on and off. With \"Arrange\" you move them to where you want them.",
    "Alle Karten zum Nachschauen":
        "All maps to look up",
    "Ein Klick auf eine Map öffnet die grosse Ansicht. Du kannst Favoriten setzen, Notizen schreiben und eigene Kartenbilder hinzufügen.":
        "A click on a map opens the large view. You can set favourites, write notes and add map pictures of your own.",
    "Starke Szene? Drück {key}":
        "Great moment? Press {key}",
    "{key} merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. {recording}":
        "{key} marks the spot in the recording and, if you like, saves the last seconds as a clip right away. {recording}",
    "Starke Szene? Merk sie dir":
        "Great moment? Mark it",
    "Eine Taste merkt sich die Stelle in der Aufnahme und speichert auf Wunsch gleich die letzten Sekunden als Clip. Gewählt ist noch keine, das geht unter Einstellungen → Hotkeys. {recording}":
        "One key marks the spot in the recording and, if you like, saves the last seconds as a clip right away. None is chosen yet, you do that under Settings → Hotkeys. {recording}",
    "Die Aufnahme ist noch aus, einschalten kannst du sie unter Einstellungen → Aufnahmen.":
        "Recording is still off, you can turn it on under Settings → Recordings.",
    "Fog Scout nimmt deine Runden selbst auf.":
        "Fog Scout records your rounds itself.",
    "Deine Runden nimmt OBS auf, Fog Scout sagt ihm wann.":
        "OBS records your rounds, Fog Scout tells it when.",
    "Clips schnell teilen":
        "Share clips quickly",
    "Mit „Schnell teilen“ kürzt du einen Clip, verdeckst die Namen und speicherst ihn. Den grossen Editor brauchst du dafür nicht.":
        "With \"Quick share\" you trim a clip, cover the names and save it. You do not need the large editor for that.",
    "Sieh, wie es läuft":
        "See how it is going",
    "Runden, Maps, Wartezeiten und Serien zählt Fog Scout selbst. Für genaue Kills und Escapes kannst du deine Match-Daten dazunehmen. Das richtest du später unter „Hilfe“ ein.":
        "Fog Scout counts rounds, maps, waiting times and streaks itself. For exact kills and escapes you can add your match data. You set that up later under \"Help\".",
    "Nicht gefunden? Such danach":
        "Can't find it? Search for it",
    "Strg+F findet jede Einstellung, jede Seite und jede Map.":
        "Ctrl+F finds every setting, every page and every map.",
    "Das war’s schon":
        "That's it",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch die Anleitung für die Match-Daten und das Handbuch. {pages}":
        "Under \"Help\" at the bottom left you can start this introduction again at any time. You also find the guide for the match data and the manual there. {pages}",
    "Kurze Einführung":
        "Short introduction",
    "Hilfe":
        "Help",
    "Einführung, Handbuch, Einrichtung und Kontakt.":
        "Introduction, manual, setup and contact.",
    "Einführung starten":
        "Start the introduction",
    "In rund zwei Minuten durch das Wichtigste.":
        "The most important things in about two minutes.",
    "Für genaue Kills, Escapes und Bloodpoints.":
        "For exact kills, escapes and bloodpoints.",
    "Einrichtung nochmals starten":
        "Start the setup again",
    "Sprache, Overlay, Hotkeys und mehr.":
        "Language, overlay, hotkeys and more.",
    "Handbuch":
        "Manual",
    "Alles im Einzelnen, auf GitHub im Browser.":
        "Everything in detail, on GitHub in the browser.",
    "Fragen, Fehler und Ideen.":
        "Questions, bugs and ideas.",
    "Die Seite liess sich nicht öffnen. Hier findest du sie: {url}":
        "The page could not be opened. You find it here: {url}",
    "Bewegung im Fenster":
        "Movement in the window",
    "Für die kleinen Bilder der Einführung und das Einblenden der Suche. Bei „Aus“ steht alles still.":
        "For the small pictures of the introduction and the search fading in. With \"Off\" everything stands still.",
    "Wie Windows":
        "Like Windows",
    "An":
        "On",
    # FSC-0094: the last page of the setup and the overview's one card
    "Weiteres einrichten":
        "Set up more",
    "Alles hier ist freiwillig und geht auch später.":
        "Everything here is optional and can wait.",
    "Für genaue Kills, Escapes und Bloodpoints. Eine Anleitung führt dich hin.":
        "For exact kills, escapes and bloodpoints. A guide takes you there.",
    "Anleitung öffnen …":
        "Open the guide …",
    "Öffnet die Anleitung für die Match-Daten.":
        "Opens the guide for the match data.",
    "Jede Runde von selbst aufnehmen, mit OBS oder mit Fog Scout allein.":
        "Record every round by itself, with OBS or with Fog Scout alone.",
    "Auswählen …":
        "Choose …",
    "Zu den Einstellungen für Aufnahmen: womit, wohin und wie viel.":
        "To the settings for recordings: with what, where to and how much.",
    "Mit OBS verbinden …":
        "Connect to OBS …",
    "Spotify, YouTube und ein KI-Dienst.":
        "Spotify, YouTube and an AI service.",
    "Ansehen …":
        "View …",
    "Zu den Diensten in den Einstellungen.":
        "To the services in the settings.",
    "In welchen Regionen DBD nach Matches sucht. Nur dafür fragt Windows nach Administratorrechten.":
        "In which regions DBD looks for matches. Only for this Windows asks for administrator rights.",
    "Regionen wählen …":
        "Choose regions …",
    "Öffnet die Seite Server.":
        "Opens the page Server.",
    "Genaue Kills und Escapes":
        "Exact kills and escapes",
    "Die Zahlen kommen von der Stats-Seite. Eine Anleitung führt dich Schritt für Schritt hin, das dauert ein paar Minuten.":
        "The numbers come from the stats page. A guide takes you there step by step, that takes a few minutes.",
    "Jetzt einrichten":
        "Set up now",
    "Nicht mehr zeigen":
        "Don't show again",
    "Der Hinweis kommt nicht wieder. Die Anleitung findest du unter „Hilfe“.":
        "The hint does not come back. You find the guide under \"Help\".",
    "Der Hinweis kommt nicht wieder. Die Einführung findest du unter „Hilfe“.":
        "The hint does not come back. You find the introduction under \"Help\".",
    "Einführung fortsetzen?":
        "Continue the introduction?",
    "Es geht dort weiter, wo du aufgehört hast.":
        "It goes on where you stopped.",
    "Weitermachen":
        "Go on",
    "Zeigt die nächste Station der Einführung.":
        "Shows the next stop of the introduction.",
    "Neu: kurze Einführung":
        "New: a short introduction",
    "In rund zwei Minuten durch das Wichtigste. An deinen Einstellungen ändert sich nichts.":
        "The most important things in about two minutes. Nothing changes in your settings.",
    "Zeigen":
        "Show",
    "Startet die Einführung.":
        "Starts the introduction.",
    "Zieh es, wohin du willst":
        "Drag it where you want it",
    "Klick auf „Anordnen“, dann ziehst du die Elemente hier in der Vorschau oder direkt im Spiel. Die Pfeiltasten rücken das gewählte Element genau zurecht.":
        "Click \"Arrange\", then drag the elements here in the preview or right in the game. The arrow keys move the chosen element bit by bit.",
    "Schneller Platz, passende Grösse":
        "Quick place, right size",
    "Unter „Schnellposition“ setzt ein Klick das gewählte Element an seinen Platz. Grösse und Deckkraft stellst du gleich dort ein.":
        "Under \"Quick place\" one click puts the chosen element in its spot. You set size and opacity right there too.",
    "Jedes Element, wie du es magst":
        "Every element the way you like it",
    "Wähl oben ein Element, dann stehen seine eigenen Einstellungen hier. Bei den Systemwerten zum Beispiel, welche Zeilen du siehst.":
        "Pick an element at the top and its own settings appear here. For the system values, for example, which lines you see.",
    "Alles auf einmal, ohne Risiko":
        "Everything at once, no risk",
    "Eine Vorlage ordnet alle Elemente neu an. Gefällt es dir nicht, holt „Rückgängig“ den alten Stand zurück.":
        "A preset arranges all elements anew. If you do not like it, \"Undo\" brings back what you had.",
    "Schnell zur richtigen Karte":
        "Quickly to the right map",
    "Ein paar Buchstaben genügen, Enter zeigt den ersten Treffer im Spiel. Daneben siehst du nur deine Favoriten, die zuletzt gespielten Maps oder einen Realm.":
        "A few letters are enough, Enter shows the first match in the game. Next to it you can show only your favourites, the maps played last or one realm.",
    "Deine Notiz spielt mit":
        "Your note plays along",
    "Öffne eine Map und schreib auf, was du dir merken willst. In der nächsten Runde dort steht es im Spiel unter der Karte.":
        "Open a map and write down what you want to remember. In your next round there it stands below the map in the game.",
    "Karten nach deinem Geschmack":
        "Maps to your taste",
    "Hier wählst du den Stil aller Karten. Mit „Kartenbild hinzufügen …“ unten auf der Seite nimmst du dein eigenes Bild.":
        "Here you choose the style of all maps. With \"Add map picture …\" at the bottom of the page you use a picture of your own.",
    "Nach der ersten Runde geht es los":
        "It starts after your first round",
    "Dann siehst du hier auf einen Blick, wie es läuft. „Details“ öffnet jeweils mehr dazu.":
        "Then you see here at a glance how it is going. \"Details\" opens more about each part.",
    "Vom Überblick ins Detail":
        "From the overview to the details",
    "„Details“ öffnet mehr zu einem Diagramm, „Übersicht“ bringt dich zurück. Ein Klick auf eine Map oder einen Killer zeigt nur diese Runden.":
        "\"Details\" opens more about a chart, \"Overview\" brings you back. A click on a map or a killer shows only those rounds.",
    "Nur die Runden, die du meinst":
        "Only the rounds you mean",
    "Zeitraum und Rolle wählst du direkt. „Filter“ hat noch mehr, zum Beispiel Killer, Map und Region.":
        "You choose time range and role directly. \"Filters\" has more, for example killer, map and region.",
    "Deine Rekorde":
        "Your records",
    "Unter „Rekorde“ stehen deine längsten Serien, deine beste Woche und deine längste Runde.":
        "Under \"Records\" you find your longest streaks, your best week and your longest round.",
    "Noch mehr mit Match-Daten":
        "Even more with match data",
    "Damit siehst du auch Perks und Bloodpoints. „Hilfe“ → „Match-Daten einrichten“ führt dich Schritt für Schritt durch.":
        "They also show you perks and bloodpoints. \"Help\" → \"Set up match data\" guides you step by step.",
    "„{page}“ kurz vorstellen?":
        "A quick look at \"{page}\"?",
    "Das Wichtigste dieser Seite in einer Minute. Später findest du das auch unter „Hilfe“.":
        "The most important things on this page in one minute. You also find it later under \"Help\".",
    "Nicht jetzt":
        "Not now",
    "Nie mehr fragen":
        "Never ask again",
    "Fragt auf dieser Seite nicht noch einmal. Unter „Hilfe“ findest du die Einführung.":
        "Does not ask again on this page. You find the introduction under \"Help\".",
    "Fragt auf keiner Seite mehr. Unter „Hilfe“ findest du alle Einführungen.":
        "Does not ask on any page any more. You find all introductions under \"Help\".",
    "Einführung: {page}":
        "Introduction: {page}",
    "Stellt die Seite „{page}“ kurz vor.":
        "Gives a quick look at the page \"{page}\".",
    "Schneiden auf der Zeitleiste":
        "Cut on the timeline",
    "Zieh am Anfang oder Ende eines Clips, um ihn zu kürzen. „Teilen“ trennt ihn am Abspielkopf, „Löschen“ entfernt den markierten Clip.":
        "Drag the start or the end of a clip to shorten it. \"Split\" cuts it at the playhead, \"Delete\" removes the marked clip.",
    "Klick ins Bild":
        "Click the picture",
    "Ein Klick auf eine freie Stelle öffnet ein Menü. Zensurkasten, Text, Pfeil oder Rahmen landen genau dort.":
        "A click on a free spot opens a menu. A censor box, text, an arrow or a box lands exactly there.",
    "Abspielen, Anfang und Ende":
        "Play, start and end",
    "Die Leertaste spielt ab und hält an. Rechts daneben legst du fest, wo der Clip beginnt und wo er endet, und siehst dir den ganzen Schnitt an.":
        "The space bar plays and pauses. Beside it you set where the clip starts and where it ends, and you watch the whole cut.",
    "Alles Weitere unter „Mehr“":
        "Everything else under \"More\"",
    "In der Spalte rechts hast du „Zensieren“, „Text & Zoom“ und „Ton“. Alles Übrige findest du unter „Mehr“, am schnellsten mit der Suche (Strg+F).":
        "The column on the right has \"Censor\", \"Text & zoom\" and \"Sound\". Everything else is under \"More\", quickest with the search (Ctrl+F).",
    "Fertig? Dann exportieren":
        "Finished? Then export",
    "Wähl, wofür der Clip ist, zum Beispiel Discord oder YouTube. Fog Scout macht daraus das passende Video. „Speichern“ sichert nur das Projekt zum Weiterarbeiten.":
        "Choose what the clip is for, for example Discord or YouTube. Fog Scout makes the right video from it. \"Save\" only keeps the project so you can go on later.",
    "Stellt den Editor in einer Minute vor.":
        "Introduces the editor in one minute.",
    "Das Wichtigste in einer Minute. Später findest du das auch unter „Tastenkürzel“ (Taste ?).":
        "The most important things in one minute. You also find it later under \"Keyboard shortcuts\" (key ?).",
    "Fragt im Editor nicht noch einmal. Unter „Tastenkürzel“ (Taste ?) findest du die Einführung.":
        "Does not ask again in the editor. You find the introduction under \"Keyboard shortcuts\" (key ?).",
    "Fragt nirgends mehr. Diese Einführung findest du unter „Tastenkürzel“ (Taste ?), alle anderen im Hauptfenster unter „Hilfe“.":
        "Does not ask anywhere any more. You find this introduction under \"Keyboard shortcuts\" (key ?), all others in the main window under \"Help\".",
    # FSC-0100: Fog Scout's own profile and scene collection in OBS
    "Einrichtung in OBS":
        "Setup in OBS",
    "Einrichtung in OBS:":
        "Setup in OBS:",
    "Meine Einrichtung behalten":
        "Keep my setup",
    "Eigenes Profil anlegen":
        "Create a separate profile",
    "Meine behalten":
        "Keep mine",
    "Eigenes Profil":
        "Separate profile",
    "Zurück zu meiner OBS-Einrichtung":
        "Back to my OBS setup",
    "Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt. Aufgenommen wird dann das Fenster von DBD: Stelle DBD auf „Fenster-Vollbild“, im echten Vollbild geht es nicht.":
        "With a separate profile your scenes and settings stay untouched. It records the DBD window: set DBD to “Windowed Fullscreen”; exclusive fullscreen does not work.",
    "Gilt mit dem nächsten Klick auf „OBS einrichten“. Das eigene Profil „Fog Scout“ hat eine eigene Szenensammlung. OBS wechselt mit DBD dorthin und danach zurück, nie während einer Aufnahme oder eines Streams.":
        "Applies with the next click on “Set up OBS”. The separate profile “Fog Scout” has its own scene collection. OBS switches to it with DBD and back afterwards, never during a recording or a stream.",
    "OBS nutzt wieder das Profil und die Szenensammlung von vorher. Das Profil „Fog Scout“ bleibt in OBS liegen, löschen kannst du es dort.":
        "OBS uses the previous profile and scene collection again. The profile “Fog Scout” stays in OBS; you can delete it there.",
    "Richte das eigene Profil in OBS ein …":
        "Setting up the separate profile in OBS …",
    "Das Profil „Fog Scout“ ist eingerichtet. OBS wechselt dorthin, wenn DBD startet, und danach zurück.":
        "The profile “Fog Scout” is set up. OBS switches to it when DBD starts, and back afterwards.",
    "OBS nutzt gerade das Profil „Fog Scout“ und wechselt nach DBD zurück.":
        "OBS is using the profile “Fog Scout” and switches back after DBD.",
    "Fog Scout hat OBS geöffnet": "Fog Scout has opened OBS",
    "Deine Runden werden aufgenommen.": "Your rounds are recorded.",
    "OBS nutzt das Profil „Fog Scout“.":
        "OBS uses the profile “Fog Scout”.",
    "OBS nimmt gerade auf, streamt oder hält die letzten Sekunden bereit. Fog Scout wechselt das Profil dann nicht. Klicke danach noch einmal auf „OBS einrichten“.":
        "OBS is recording, streaming or keeping the last seconds ready. Fog Scout does not switch the profile then. Click \"Set up OBS\" again afterwards.",
    "Du hast in OBS selbst gewechselt, dabei bleibt es. „OBS einrichten“ schaltet das eigene Profil wieder ein.":
        "You switched in OBS yourself, and it stays that way. “Set up OBS” turns the separate profile on again.",
    "Dein früheres Profil oder deine Szenensammlung gibt es in OBS nicht mehr. Bitte wähle in OBS selbst.":
        "Your previous profile or scene collection no longer exists in OBS. Please choose in OBS yourself.",
    "Das Profil „Fog Scout“ gibt es in OBS nicht mehr. „OBS einrichten“ legt es neu an.":
        "The profile “Fog Scout” no longer exists in OBS. “Set up OBS” creates it again.",
    "Das eigene Profil liess sich nicht einrichten. Deine Einrichtung in OBS ist unverändert.":
        "The separate profile could not be set up. Your setup in OBS is unchanged.",
    "Fog Scout kann sich deine Einrichtung nicht merken, darum bleibt OBS, wie es ist.":
        "Fog Scout cannot remember your setup, so OBS stays as it is.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal auf „OBS einrichten“.":
        "OBS cannot be reached. Open OBS and click \"Set up OBS\" again.",
    "OBS nutzt wieder deine Einrichtung. Das Profil „Fog Scout“ bleibt in OBS liegen.":
        "OBS uses your setup again. The profile “Fog Scout” stays in OBS.",
    "In OBS läuft noch der Wiederholungspuffer. Bitte beende ihn in OBS, dann wechselt OBS zurück zu deiner Einrichtung.":
        "The replay buffer is still running in OBS. Please stop it in OBS, then OBS switches back to your setup.",
    "Die Quelle „{name}“ ist keine Fensteraufnahme. Benenne sie in OBS um, dann legt Fog Scout eine neue an.":
        "The source “{name}” is not a window capture. Rename it in OBS, then Fog Scout creates a new one.",
    "OBS wechselt zurück zu deiner Einrichtung, sobald es nichts mehr aufnimmt und erreichbar ist.":
        "OBS switches back to your setup as soon as it no longer records and can be reached.",
    "Das eigene Profil gibt es nur, wenn OBS aufnimmt. Wähle zuerst „Aufnehmen mit: OBS“.":
        "The separate profile exists only when OBS records. First choose “Record with: OBS”.",
    # FSC-0100: OBS is somewhere else while ours is chosen
    "OBS ist nicht im Profil „Fog Scout“. „OBS einrichten“ schaltet es wieder ein.":
        "OBS is not in the profile “Fog Scout”. “Set up OBS” turns it on again.",
    "Aufgenommen wird, was du in OBS selbst eingerichtet hast.":
        "OBS records what you have set up in it yourself.",
    # FSC-0100: Fog Scout opens OBS itself
    "Ändert in den Einstellungen von OBS nur eines: Der WebSocket-Server geht an. OBS muss dafür einmal geschlossen sein. Danach öffnet Fog Scout OBS und verbindet sich.":
        "Changes only one thing in the settings of OBS: the WebSocket server goes on. OBS has to be closed once for this. Then Fog Scout opens OBS and connects.",
    # FSC-0100: the guided set-up and its trial recording
    "Auf diesem Port antwortet nicht OBS. Klicke auf „OBS einrichten“ oder trage den Port von Hand ein.":
        "It is not OBS that answers on this port. Click “Set up OBS” or enter the port by hand.",
    "Aus der Probe ist eine richtige Aufnahme geworden, sie läuft weiter.":
        "The test has become a real recording, and it goes on.",
    "Benutzt du OBS auch für anderes? Mit eigenem Profil bleiben deine Szenen und Einstellungen unberührt.":
        "Do you use OBS for other things too? With a separate profile your scenes and settings stay untouched.",
    "Das Aufnahme-Laufwerk ist fast voll. Schaffe Platz oder wähle einen anderen Ordner.":
        "The recording drive is almost full. Make room or choose another folder.",
    "Das Passwort passt nicht zu OBS. Klicke auf „OBS einrichten“ oder trage es von Hand ein.":
        "The password does not match OBS. Click “Set up OBS” or enter it by hand.",
    "Der Aufnahmeordner ist nicht erreichbar. Schliesse die Platte an oder wähle einen anderen Ordner.":
        "The recording folder cannot be reached. Connect the drive or choose another folder.",
    "Der Ton liess sich in OBS nicht einstellen. Darum hat Fog Scout nichts aufgenommen.":
        "The sound could not be set in OBS. That is why Fog Scout recorded nothing.",
    "Der Wiederholungspuffer von OBS läuft, und eine Probe könnte ihn stören. Fog Scout prüft stattdessen die Datei deiner nächsten Runde.":
        "The replay buffer of OBS is running, and a test could disturb it. Fog Scout checks the file of your next round instead.",
    "Die Einrichtung läuft noch. Klicke danach noch einmal.":
        "The setup is still running. Click again afterwards.",
    "Die Probe ging nicht. Mehr dazu steht im Log.":
        "The test did not work. The log says more.",
    "Die Probe ist leer oder nicht lesbar. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen Encoder.":
        "The test is empty or cannot be read. Choose another encoder in OBS under “Settings → Output”.",
    "Die Probe ist schwarz. Stelle DBD auf „Fenster-Vollbild“ und klicke noch einmal.":
        "The test is black. Set DBD to “Windowed Fullscreen” and click again.",
    "Die Probe war schon zu Ende, und OBS nimmt inzwischen etwas anderes auf. Ihre Datei bleibt liegen.":
        "The test had already ended, and OBS is recording something else by now. Its file stays where it is.",
    "Die Probe wurde unterbrochen. Klicke noch einmal.":
        "The test was interrupted. Click again.",
    "Die Probeaufnahme läuft …":
        "The test recording is running …",
    "Die Probedatei bleibt liegen: {file}":
        "The test file stays where it is: {file}",
    "Discord und dein Mikrofon kommen nur mit drauf, wenn du sie hier einschaltest. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.":
        "Discord and your microphone are recorded only when you switch them on here. Everyone in the call must agree to the recording.",
    "Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.":
        "One window leads through everything: folder, sound, connection and a test recording.",
    "Es läuft gerade eine Aufnahme. Klicke danach noch einmal.":
        "A recording is running. Click again afterwards.",
    "Fertig. OBS nimmt auf, Bild und Tonspuren sind da.":
        "Done. OBS records, picture and audio tracks are there.",
    "Fertig. OBS nimmt auf. Bild und Spielton werden beim nächsten Start von DBD geprüft.":
        "Done. OBS records. Picture and game sound are checked the next time DBD starts.",
    "Fog Scout nimmt gerade ohne OBS auf. Wähle zuerst „Aufnehmen mit: OBS“.":
        "Fog Scout is set to record without OBS. First choose “Record with: OBS”.",
    "Fog Scout prüft die Probe …":
        "Fog Scout is checking the test …",
    "In den Aufnahmeordner lässt sich nichts schreiben. Wähle einen anderen Ordner.":
        "Nothing can be written to the recording folder. Choose another folder.",
    "In der Probe fehlt Ton: {got} von {want} Tonspuren sind da. Prüfe in OBS die Audiospuren unter „Einstellungen → Ausgabe“.":
        "Sound is missing in the test: {got} of {want} audio tracks are there. Check the audio tracks in OBS under “Settings → Output”.",
    "Klicke zuerst auf „OBS einrichten“, damit das eigene Profil angelegt wird.":
        "First click “Set up OBS” so that the separate profile is created.",
    "Nur wenn das nicht geht, von Hand: In OBS „Werkzeuge → WebSocket-Servereinstellungen“ den Server aktivieren, Port und Passwort hier eintragen und testen.":
        "Only if that does not work, by hand: in OBS enable the server under “Tools → WebSocket Server Settings”, enter port and password here and test.",
    "OBS antwortet nicht mehr. Fog Scout stoppt die Probe, sobald es wieder geht. Läuft sie in OBS noch, kannst du sie auch dort stoppen.":
        "OBS no longer answers. Fog Scout stops the test as soon as it can again. If it is still running in OBS, you can stop it there too.",
    "In deinem OBS gibt es eigene Tonquellen, die deine Stimme oder Discord aufnehmen können: {names}. Fog Scout schaltet sie nicht stumm, auch in deinen Runden nicht. Ist das in Ordnung, klicke noch einmal.":
        "Your OBS has sources of your own that can record your voice or Discord: {names}. Fog Scout does not mute them, not in your rounds either. If that is all right, click again.",
    "Mit eigenem Profil sind sie nie dabei.":
        "With a separate profile they are never included.",
    "OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal.":
        "OBS cannot be reached. Open OBS and click again.",
    "OBS nimmt auf, Fog Scout startet und stoppt je Runde.\nUnter „Verbindungen → OBS → Einrichten“ führt dich ein Fenster durch alles und macht am Ende eine Probeaufnahme.\nEmpfohlen: Format MKV oder Hybrid-MP4, Fenster- statt Spielaufnahme.":
        "OBS records, Fog Scout starts and stops it for each round.\nUnder “Connections → OBS → Set up” a window leads you through everything and makes a test recording at the end.\nRecommended: format MKV or hybrid MP4, window rather than game capture.",
    "OBS nimmt auf. Prüfen lässt sich die Probe nicht, weil ffmpeg fehlt.":
        "OBS records. The test cannot be checked because ffmpeg is missing.",
    "OBS nimmt gerade selbst auf. Beende das in OBS und klicke noch einmal.":
        "OBS is recording something itself. End that in OBS and click again.",
    "OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder.":
        "OBS records for five seconds at most. Fog Scout checks the file and deletes it again.",
    "OBS nimmt in einen anderen Ordner auf. Stelle in OBS unter „Einstellungen → Ausgabe“ deinen Aufnahmeordner ein.":
        "OBS records to another folder. Set your recording folder in OBS under “Settings → Output”.",
    "OBS startet die Aufnahme nicht, meistens wegen des Encoders. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen.":
        "OBS does not start the recording, mostly because of the encoder. Choose another one in OBS under “Settings → Output”.",
    "OBS streamt gerade oder nutzt die virtuelle Kamera. Klicke danach noch einmal.":
        "OBS is streaming or using the virtual camera. Click again afterwards.",
    "Probe aufnehmen":
        "Record a test",
    "Schalte die Aufnahme ein und wähle, wohin die Videos kommen.":
        "Switch recording on and choose where the videos go.",
    "Während einer Runde gibt es keine Probeaufnahme.":
        "There is no test recording during a round.",
    "„Ton in OBS einstellen“ ist aus: Die Probe nimmt auf, was du in OBS selbst eingestellt hast, vielleicht auch dein Mikrofon.":
        "“Set the sound in OBS” is off: the test records what you have set in OBS yourself, perhaps your microphone too.",
    # FSC-0094: the chapter of the recordings
    "OBS oder Fog Scout nimmt auf":
        "OBS or Fog Scout records",
    "OBS bietet mehr Auswahl, Fog Scout braucht kein zweites Programm. Wählen kannst du unter Einstellungen → Aufnahmen. Nimmst du Stimmen auf, etwa über Discord oder dein Mikrofon, müssen alle im Gespräch einverstanden sein.":
        "OBS offers more choice, Fog Scout needs no second program. You choose under Settings → Recordings. If you record voices, for example from Discord or your microphone, everyone in the talk must agree.",
    "Jede Runde zum Nachschauen":
        "Every round to watch again",
    "Ein Klick auf eine Runde öffnet sie gleich hier im Player. Filter und Sortierung helfen dir beim Suchen, und du wechselst zwischen Kacheln und Liste.":
        "A click on a round opens it in the player right here. Filters and sorting help you search, and you can switch between tiles and list.",
    "Hier landen deine Clips":
        "This is where your clips go",
    "Was du mit {key} speicherst, kommt in den Reiter „Clips“, genau wie die Clips aus dem Editor. Wie viele Sekunden es sind, stellst du unter Einstellungen → Aufnahmen ein.":
        "What you save with {key} goes to the \"Clips\" tab, just like the clips from the editor. How many seconds it is, you set under Settings → Recordings.",
    "Alle deine Clips kommen in den Reiter „Clips“, auch die aus dem Editor. Eine Taste, die gleich die letzten Sekunden speichert, wählst du unter Einstellungen → Hotkeys.":
        "All your clips go to the \"Clips\" tab, those from the editor too. A key that saves the last seconds right away is chosen under Settings → Hotkeys.",
    "Behalten, was dir wichtig ist":
        "Keep what matters to you",
    "Wird der Platz knapp, löscht Fog Scout alte Runden. Mit dem Stern im Player („Behalten“) bleibt eine Runde trotzdem da. Wie viel Platz es sein darf, stellst du unter Einstellungen → Aufnahmen ein.":
        "When room gets short, Fog Scout deletes old rounds. With the star in the player (\"Keep\") a round stays all the same. How much room it may be, you set under Settings → Recordings.",
    # FSC-0135: an introduction for every page
    "Welche Map läuft gerade?":
        "Which map is on right now?",
    "Das steht immer ganz oben. Hat die Erkennung einmal nicht geklappt, hilft „Scannen“. Mit „Map wählen …“ nimmst du sie selbst.":
        "It is always at the very top. If the detection missed it, \"Scan\" helps. With \"Choose map …\" you pick it yourself.",
    "Ist alles bereit?":
        "Is everything ready?",
    "Erkennung, Aufnahme, PC und Server findest du hier zusammen. Klappt etwas nicht, siehst du es hier zuerst.":
        "Detection, recording, PC and server are together here. If something does not work, you see it here first.",
    "Schnell ein und aus":
        "Quickly on and off",
    "Hier schaltest du das Wichtigste direkt um, ohne in den Einstellungen zu suchen.":
        "Here you switch the most important things directly, without looking for them in the settings.",
    "Dein Tag auf einen Blick":
        "Your day at a glance",
    "Hier zählt Fog Scout deine Runden von heute. Darunter stehen die letzten Runden und die Werte deines PCs.":
        "Here Fog Scout counts your rounds of today. Below are the last rounds and the values of your PC.",
    "Wer hält länger durch?":
        "Who lasts longer?",
    "Erklärung":
        "Explanation",
    "Schalte zuerst ganz oben „Im Spiel“ ein. „Chase starten“ startet die Uhr, nach dem Down drückst du „Seite wechseln“. Die längere Chase bekommt den Punkt.":
        "First turn on \"In game\" at the very top. \"Start chase\" starts the clock, after the down you press \"Change side\". The longer chase gets the point.",
    "Im Spiel mit Tasten":
        "With keys in the game",
    "Klick auf das kleine Feld im Knopf und drück deine Taste. So bedienst du die Uhr, ohne DBD zu verlassen.":
        "Click on the small field in the button and press your key. That way you run the clock without leaving DBD.",
    "Die Tafel im Spiel":
        "The board in the game",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Grösse und Deckkraft wählst du hier.":
        "The switch \"In game\" at the very top turns it on. Place, size and opacity are chosen here.",
    "Vier Timer, deine Wahl":
        "Four timers, your choice",
    "Klick auf einen Namen und wähl, was er zählt: den Unhook-Schutz, einen Perk oder deine eigene Zeit.":
        "Click on a name and choose what it counts: the unhook protection, a perk or a time of your own.",
    "Ein Tastendruck genügt":
        "One key press is enough",
    "Klick auf das kleine Feld rechts und drück deine Taste. Ist ganz oben „Im Spiel“ an, startet sie den Timer.":
        "Click on the small field on the right and press your key. With \"In game\" on at the very top, it starts the timer.",
    "Manches geht von selbst":
        "Some of it happens by itself",
    "Auf Wunsch startet der Unhook-Timer, sobald jemand vom Haken kommt. Als Killer kannst du auch die Hook-Stufen zeigen lassen.":
        "If you like, the unhook timer starts as soon as somebody comes off the hook. As the Killer you can have the hook stages shown too.",
    "Die Timer im Spiel":
        "The timers in the game",
    "Der Schalter „Im Spiel“ ganz oben schaltet sie ein. Platz, Aussehen und Grösse wählst du hier.":
        "The switch \"In game\" at the very top turns them on. Place, look and size are chosen here.",
    "Stell ein Team zusammen":
        "Put a team together",
    "Klick auf einen Platz und wähl darunter einen Perk, ein Doppelklick setzt ihn ein. Mit einem Rechtsklick kopierst du ihn oder nimmst ihn heraus.":
        "Click on a place and choose a perk below, a double click puts it in. With a right click you copy it or take it out.",
    "Wer repariert mit wem?":
        "Who repairs with whom?",
    "Ein Klick auf den Buchstaben neben „Survivor“ teilt das Team auf. Gleicher Buchstabe heisst gleicher Generator.":
        "A click on the letter beside \"Survivor\" splits the team. The same letter means the same Generator.",
    "Die Perks sind danach sortiert, wie viel sie an deinem Ergebnis ändern. Darüber wählst du, worum es geht, zum Beispiel Heilen.":
        "The perks are sorted by how much they change your result. Above them you choose what it is about, healing for example.",
    "Das Ergebnis":
        "The result",
    "Die grosse Zahl rechnet bei jeder Änderung mit. „Vergleich merken“ hält den Stand fest, und du siehst den Unterschied.":
        "The large number follows every change. \"Keep for comparison\" holds on to the current state, and you see the difference.",
    "Gute Builds behalten":
        "Keep good builds",
    "„Build speichern“ hebt alles auf, „Meine Builds“ holt es zurück.":
        "\"Save build\" puts everything away, \"My builds\" brings it back.",
    "Wo soll DBD suchen?":
        "Where should DBD search?",
    "Auf jeder Kachel steht dein Ping. Klick die Regionen an, in denen du spielen willst. Je weniger es sind, desto länger kann die Suche dauern.":
        "Each tile shows your ping. Click on the regions you want to play in. The fewer there are, the longer the search can take.",
    "Erst anwenden, dann gilt es":
        "It counts once you apply it",
    "Windows fragt dabei nach deiner Zustimmung. Starte DBD danach neu, damit es die Auswahl übernimmt.":
        "Windows asks for your consent then. Restart DBD afterwards so that it takes over the selection.",
    "Alles wieder wie vorher":
        "Everything as it was before",
    "„Alles freigeben“ nimmt die Auswahl zurück. Dann sucht DBD wieder in allen Regionen.":
        "\"Allow all\" takes the selection back. Then DBD searches in all regions again.",
    "Nach Themen geordnet":
        "Sorted by topic",
    "Wähl hier einen Bereich. Ist genug Platz, steht gleich daneben, was eingestellt ist.":
        "Choose an area here. If there is enough room, you see right beside it how it is set.",
    "Ein Wort genügt":
        "One word is enough",
    "Tipp ein, was du suchst, und nur die passenden Zeilen bleiben stehen. Der Knopf daneben zeigt, was du geändert hast.":
        "Type what you are looking for, and only the lines that fit stay. The button beside it shows what you have changed.",
    "Was hast du geändert?":
        "What have you changed?",
    "Dieser Knopf zeigt nur die Zeilen, die du anders eingestellt hast als beim ersten Start.":
        "This button shows only the lines you have set differently from the first start.",
    "Damit nichts verloren geht":
        "So that nothing gets lost",
    "„Sichern …“ legt Runden, Match-Daten, Einstellungen und eigene Karten in eine Datei, etwa für einen neuen PC. Aufnahmen und Clips sind nicht dabei.":
        "\"Back up …\" puts rounds, match data, settings and your own maps into one file, for a new PC for example. Recordings and clips are not in it.",
    "Was Fog Scout gemacht hat":
        "What Fog Scout has done",
    "Jede Erkennung und jede Meldung steht hier mit ihrer Uhrzeit, das Neuste unten.":
        "Every detection and every message is here with its time, the newest at the bottom.",
    "Nur das, was du suchst":
        "Only what you are looking for",
    "Die Knöpfe zeigen nur eine Art von Zeilen, zum Beispiel Fehler. Daneben kannst du nach einem Wort suchen.":
        "The buttons show only one kind of line, errors for example. Beside them you can search for a word.",
    "Etwas klappt nicht?":
        "Something does not work?",
    "„Diagnose kopieren“ sammelt, was bei der Fehlersuche hilft. Füg es in deine Nachricht ein, den Weg zu uns findest du unter „Hilfe“ → „Kontakt“.":
        "\"Copy diagnostics\" gathers what helps to find the fault. Paste it into your message, the way to us is under \"Help\" → \"Contact\".",
    "Die anderen Seiten stellen sich kurz vor, wenn du sie das erste Mal öffnest, eine je Start.":
        "The other pages introduce themselves briefly when you first open them, one per start.",
    "Jede Seite hat dort auch eine eigene kurze Einführung.":
        "Every page also has a short introduction of its own there.",
    "Verbinden": "Connect",
    "Was ist neu": "What’s new",
    "Die Neuerungen dieser Version und der früheren.":
        "The news of this version and the earlier ones.",
    "Ausserdem": "Also new",
    "Frühere Versionen": "Earlier versions",
    "Fog Scout {version} ist installiert": "Fog Scout {version} is installed",
    "Später findest du das unter „Hilfe“.": "You find this later under “Help”.",
    # FSC-0127: the sound of our own profile in OBS
    "In OBS ist kein Mikrofon eingestellt, deine Stimme fehlt in den Aufnahmen. Wähle es in OBS unter „Einstellungen → Audio → Mikrofon-/AUX-Audio“ aus.":
        "No microphone is set in OBS, so your voice is missing from the recordings. Choose it in OBS under “Settings → Audio → Mic/Auxiliary Audio”.",
    "„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist.":
        "“Other desktop sound” also records Discord, although “Discord” is switched off.",
    # FSC-0125
    "nur mit weiteren Survivorn am selben Generator": "only with other Survivors on the same generator",
    "nach der Performance, solange sie wirkt": "after the performance, while it lasts",
    "nach einem Kick": "after a kick",
    "an den drei Generatoren, die am nächsten beieinander stehen": "on the three generators closest to each other",
    "nach einem gereinigten oder gesegneten Totem, bis zur nächsten Verletzung":
        "after cleansing or blessing a totem, until the next injury",
    "nach einem gereinigten oder gesegneten Hex-Totem, bis zur nächsten Verletzung":
        "after cleansing or blessing a Hex totem, until the next injury",
    "{s} s lang nach einem gemeinsam fertigen Generator": "for {s} s after a generator finished together",
    "nur mit Great Skill Checks in Folge": "only with great skill checks in a row",
    "nach der Invocation im Keller": "after the invocation in the basement",
    "mit allen Tokens aus Truhen": "with all tokens from chests",
    "mit allen Tokens aus Befreiungen": "with all tokens from unhooks",
    "nur bei verfehlten Skill Checks": "only on missed skill checks",
    "nach der Performance, nur bei den anderen": "after the performance, for the others only",
    "Bedingung: {what}": "Condition: {what}",
    "Wähle, wobei es helfen soll. Die Zahl sagt, wie viele der gewählten Perks dort wirken.":
        "Choose what it should help with. The number says how many of the chosen perks work there.",
    "Gilt immer.": "Always applies.",
    "Was die Perks tun": "What the perks do",
    "Quellen und Regeln": "Sources and rules",
    "Füllen": "Fill",
    "Tauschen": "Swap",
    "Eingesetzt ({n})": "Put in ({n})",
    "Getauscht": "Swapped",
    "{new} statt {old}": "{new} instead of {old}",
    "Alle Annahmen": "All assumptions",
    "{name} spart am meisten: {t}.": "{name} saves the most: {t}.",
    "{name} hilft am meisten: {t}.": "{name} helps the most: {t}.",
    "Keiner der gewählten Perks hilft hier.": "None of the chosen perks helps here.",
    "Der Killer kostet {t}, das meiste durch {what}.": "The killer costs {t}, most of it through {what}.",
    "Der Killer kostet {t}.": "The killer costs {t}.",
    "{name} bremst am meisten: {t}.": "{name} hinders the most: {t}.",
    "Freie Perk-Plätze beim Killer: {n}.": "Free perk slots on the Killer: {n}.",
    "Freie Perk-Plätze bei den Survivorn: {n}.": "Free perk slots on the Survivors: {n}.",
    "Annahmen, die dieses Ergebnis am meisten ändern": "Assumptions that change this result the most",
    "So viele Builds zählen mit.": "That many builds count.",
    "Setzt die Builds zurück auf den Stand davor.": "Puts the builds back to how they were before.",
    "Freie Plätze des Killers füllen ({n})": "Fill the Killer's free slots ({n})",
    "{name} bringt hier wenig": "{name} does little here",
    "gerechnet mit {n} ({what})": "counted with {n} ({what})",
    "den Kick an jedem Generator": "the kick on every generator",
    "die {n} Kicks an jedem Generator": "the {n} kicks on every generator",
    "Ohne Wirkung auf „{area}“": "No effect on “{area}”",
    "Sie wirken anderswo.": "They work somewhere else.",
    "Nicht berechnet": "Not calculated",
    "Kein Einfluss auf ein Tempo oder eine Zeit, oder ohne belegte Zahl.":
        "No influence on a speed or a time, or no documented number.",
    "ändert hier nichts": "changes nothing here",
    "Freie Survivor-Plätze füllen ({n})": "Fill the free Survivor slots ({n})",
    "Freie Plätze von Survivor {i} füllen ({n})": "Fill Survivor {i}'s free slots ({n})",
    "{name} zählt nur halb": "{name} counts only half",
    "{name} zählt nur zu {p} %": "{name} counts only {p} %",
    "{name} ist der grössere Bonus.": "{name} is the larger bonus.",
    "Setzt {new} an die Stelle von {old} bei {who}.": "Puts {new} in the place of {old} on {who}.",
    "{name} wirkt hier nicht": "{name} has no effect here",
    "Öffnet den Bereich „{area}“.": "Opens the area “{area}”.",
    "zählt hier nur zu {p} %": "counts only {p} % here",
    "So viele der gewählten Perks wirken hier: {n}": "Chosen perks that work here: {n}",
    "Mit {v}: {t} schneller": "With {v}: {t} faster",
    "Mit {v}: {t} langsamer": "With {v}: {t} slower",
    "Gute Perks für „{area}“: {a} wird {b}.": "Good perks for “{area}”: {a} becomes {b}.",
    "Es wirkt bei „{area}“: {row} {b} statt {a}.": "It works on “{area}”: {row} {b} instead of {a}.",
    "Rechnet …": "Calculating …",
    "Für diese Builds gibt es hier nichts vorzuschlagen.": "There is nothing to suggest for these builds here.",
    "Für die freien Plätze gibt es hier keinen Perk, der hilft.": "No perk helps with the free slots here.",
    "{who} hat keinen freien Platz mehr. Wähle einen freien Platz bei einem anderen Survivor.":
        "{who} has no free slot left. Pick a free slot of another Survivor.",
    "{name} stattdessen: {a} wird {b}.": "{name} instead: {a} becomes {b}.",
    "Setzt diese Perks ein:": "Puts in these perks:",
    "Nur was hier wirkt": "Only what works here",
    "Öffnet unten alle Annahmen: Skill Checks, Kicks, Wege, Diminishing Returns und das Beispiel. Noch ein Klick schliesst sie.":
        "Opens all assumptions below: skill checks, kicks, walking, diminishing returns and the example. Another click closes them.",
    "Öffnet unten die Tabelle mit allen Ergebnissen, mit einem gemerkten Vergleich daneben. Noch ein Klick schliesst sie.":
        "Opens the table with all results below, with a kept comparison beside them. Another click closes it.",
    "Öffnet unten, was in jede Zahl eingeht: Quelle, Wert, Gewicht und Bedingung. Noch ein Klick schliesst sie.":
        "Opens below what goes into each number: source, value, weight and condition. Another click closes it.",
    "Öffnet unten die Sätze zu den gewählten Perks, die an Generatoren wirken. Noch ein Klick schliesst sie.":
        "Opens below the sentences about the chosen perks that work on generators. Another click closes them.",
    "Öffnet unten, welcher einzelne Perk je Seite als Nächstes am meisten bringt. Noch ein Klick schliesst es.":
        "Opens below which single perk helps each side the most next. Another click closes it.",
    "Öffnet unten das Würfeln: ein zufälliger Killer oder zufällige Perks. Noch ein Klick schliesst es.":
        "Opens the shuffle below: a random Killer or random perks. Another click closes it.",
    "Öffnet unten, woher die Werte stammen und nach welchen Regeln gerechnet wird. Noch ein Klick schliesst es.":
        "Opens below where the values come from and the rules of the calculation. Another click closes it.",
    # FSC-0126: YouTube uploads with hidden names
    'ein gemerkter Kasten ist nicht lesbar':
        'a remembered box cannot be read',
    'die Bildgrösse ist nicht bekannt':
        'the picture size is not known',
    'auf den Bildern ist zu wenig zu sehen, um die Spielfläche zu finden':
        'too little can be seen in the pictures to find the game area',
    'die Spielfläche liegt nicht in der Mitte des Bilds':
        'the game area is not in the middle of the picture',
    'die Spielfläche ist sehr klein':
        'the game area is very small',
    'ffmpeg konnte das Bild nicht lesen':
        'ffmpeg could not read the picture',
    'ffmpeg konnte das Bild nicht verdecken':
        'ffmpeg could not cover the picture',
    'die Festplatte ist voll':
        'the disk is full',
    'Namen liessen sich nicht verdecken: {why}':
        'names could not be hidden: {why}',
    'Namen liessen sich nicht verdecken: {why}. Exportiere das Video dafür im Clip-Editor mit eigenen Kästen':
        'names could not be hidden: {why}. Export the video in the clip editor with boxes of your own instead',
    'wartet, bis DBD geschlossen ist (Namen verdecken)':
        'waiting until DBD is closed (hiding names)',
    'zu wenig Platz auf {drive} für die Kopie mit verdeckten Namen':
        'not enough room on {drive} for the copy with hidden names',
    'YouTube: bereitet den Upload vor (Namen verdecken)':
        'YouTube: preparing the upload (hiding names)',
    'Solange YouTube-Uploads warten, bleiben auch „Namen zensieren“ und die gemerkten Kästen so, wie sie jetzt sind.':
        'As long as YouTube uploads are waiting, "Hide names" and the remembered boxes stay as they are now, too.',
    '{a} bis {b}':
        '{a} to {b}',
    'Verdeckt hochladen':
        'Upload with hidden names',
    'Runde auf YouTube hochladen':
        'Upload round to YouTube',
    'Gilt auch für YouTube-Uploads: Survivor-Liste, Name oben in der Mitte und deine Kästen.':
        'Also applies to YouTube uploads: survivor list, name at the top centre and your boxes.',
    'Runden gehen mit verdeckten Namen hoch. Auf dem Ergebnisbildschirm und in der Lobby bleiben Namen lesbar.':
        'Rounds go up with hidden names. On the result screen and in the lobby names can still be read.',
    '„Namen zensieren“ ist an. Vor dem Hochladen rechnet Fog Scout eine Kopie, in der die Survivor-Liste, der Name oben in der Mitte und deine Kästen verdeckt sind.\n\nDas dauert ungefähr {minutes} Minuten, nur solange DBD geschlossen ist. Die Kopie wird ungefähr {size} GB gross und nach dem Upload gelöscht.\n\nNamen auf dem Ergebnisbildschirm und in der Lobby bleiben lesbar. Schneide sie vorher weg, wenn sie nicht zu sehen sein sollen.':
        '“Hide names” is on. Before the upload Fog Scout makes a copy in which the survivor list, the name at the top centre and your boxes are covered.\n\nThis takes about {minutes} minutes, only while DBD is closed. The copy gets about {size} GB large and is deleted after the upload.\n\nNames on the results screen and in the lobby stay readable. Cut those parts off first if they should not be seen.',
    # FSC-0130: a preview slower than real time
    "Nicht hochgeladen: In {file} können Namen lesbar sein. Prüfe den Clip und lade ihn selbst hoch.":
        "Not uploaded: names may be readable in {file}. Check the clip and upload it yourself.",
    "Die Survivor-Liste und der Name oben sind darin verdeckt.":
        "The survivor list and the name at the top are covered in it.",
    "Zu langsam für Echtzeit: Das Bild läuft langsamer und ohne Ton weiter, der Export ist davon nicht betroffen.":
        "Too slow for real time: the picture goes on more slowly and without sound, the export is not affected by this.",
    "Standard von Windows":
        "Windows default",
    "{name} (nicht angeschlossen)":
        "{name} (not connected)",
    "Welches Mikrofon":
        "Which microphone",
    "Ein Wechsel gilt sofort, auch mitten in der Aufnahme.":
        "A change counts at once, even in the middle of a recording.",
    "{what} (nach dem Spiel)":
        "{what} (after the game)",
    "wartet auf YouTube":
        "waiting for YouTube",
    "lädt hoch, {pct} %":
        "uploading, {pct}%",
    "{n} Videos warten":
        "{n} videos waiting",
    "1 Video wartet":
        "1 video waiting",
    "Nimmt das Video aus der Warteschlange. Die Datei bleibt.":
        "Takes the video out of the queue. The file stays.",
    "YouTube-Einstellungen":
        "YouTube settings",
    "ist auf YouTube, die Playlist fehlt noch":
        "is on YouTube, the playlist is still to come",
    "wartet, bis sein Aufnahmeordner wieder gewählt ist":
        "waits until its recordings folder is chosen again",
    "wartet":
        "waiting",
    "Namen werden verdeckt":
        "names will be hidden",
    "Export läuft weiter": "Export still running",
    "Der Clip wird auch ohne das Fenster fertig: {files}": "The clip will be finished without the window, too: {files}",
    "Hier stehen deine Clips und Runden, bis sie auf YouTube sind.": "Your clips and rounds are listed here until they are on YouTube.",
    "Kein Video wartet":
        "No video waiting",
    "Jetzt hochladen":
        "Upload now",
    "kommt gleich dran":
        "up next",
    "Lädt nur dieses Video sofort hoch, auch in der Lobby und während einer Runde. Das kann deinen Ping erhöhen und etwas Leistung kosten.":
        "Uploads only this video at once, also in the lobby and during a round. That can raise your ping and cost some performance.",
    "Hält diesen Upload an, bis Lobby und Runde vorbei sind.":
        "Holds this upload until lobby and round are over.",
    "Während einer Runde lädt Fog Scout nur hoch, was du selbst startest.":
        "During a round Fog Scout uploads only what you start yourself.",
    "Rechner zurückgesetzt":
        "Calculator reset",
    "Alle Builds sind leer, die Annahmen stehen auf den Startwerten.":
        "All builds are empty, the assumptions are back to their start values.",
    "{name} kopieren":
        "Copy {name}",
    "{name} einfügen":
        "Paste {name}",
    "{name} eingefügt.":
        "{name} pasted.",
    "Einfügen":
        "Paste",
    "Ganzen Build kopieren":
        "Copy the whole build",
    "Build von Survivor {n}":
        "build of Survivor {n}",
    "Kopiert den ganzen Build. Einzelne Perks: Rechtsklick oder Strg+C, einfügen mit Strg+V.":
        "Copies the whole build. Single perks: right-click or Ctrl+C, paste with Ctrl+V.",
    "{name} kopiert.": "{name} copied.",
    "Fünf Generatoren, wie aufgeteilt": "Five generators, as split up",
    "fünf, wie aufgeteilt": "five, as split up",
    "Ein Generator, allein": "One generator, alone",
    "ein Generator, allein": "one generator, alone",
    "ein Generator, zu {n}.": "one generator, {n} on it",
    "An getrennten Generatoren: {groups}.": "At separate generators: {groups}.",
    "Repariert mit {names}": "Repairs with {names}",
    "Generator {letter}": "Generator {letter}",
    "Klick: wer mit wem repariert.": "Click: who repairs with whom.",
    "Team aufteilen: {how}": "Split the team: {how}",
    "Alle zusammen": "Everyone together",
    "Jeder allein": "Each alone",
    "Ohne {name} zählt {other} mehr: {a} % statt {b} %.": "Without {name}, {other} counts for more: {a} % instead of {b} %.",
    "Reihenfolge – das Stärkste zählt ganz:": "Order – the strongest counts in full:",
    "allein": "alone",
    "Repariert allein": "Repairs alone",
    # FSC-0132: a folder of their own for farming rounds
    "Farming-Laufwerk nicht angeschlossen.":
        "Farming drive not connected.",
    "Farming: {size} frei":
        "Farming: {size} free",
    "Farming-Laufwerk nicht angeschlossen – Farming-Runden bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "Farming drive not connected – until it is back, farming rounds stay in the normal recording folder and are moved later.",
    "Kein Platz auf dem Farming-Laufwerk – {file} bleibt vorerst im normalen Aufnahmeordner.":
        "No room on the farming drive – {file} stays in the normal recording folder for now.",
    "Kein Platz im normalen Aufnahmeordner – {file} bleibt vorerst im Farming-Ordner.":
        "No room in the normal recording folder – {file} stays in the farming folder for now.",
    "{file} ist zu gross für das Farming-Laufwerk (FAT32: höchstens 4 GB je Datei) und bleibt, wo sie ist.":
        "{file} is too large for the farming drive (FAT32: 4 GB per file at most) and stays where it is.",
    "{file} liess sich nicht verschieben und bleibt, wo sie ist. Fog Scout versucht es nach dem nächsten Start wieder.":
        "{file} could not be moved and stays where it is. Fog Scout tries again after its next start.",
    "Farming-Runden kommen in diesen Ordner, auch auf einer anderen Festplatte. Nach der Runde kopiert Fog Scout sie dorthin, prüft die Kopie und löscht erst dann das Original. Farming-Runden von vorher bleiben, wo sie sind. Gemerkt wird das Laufwerk, nicht der Buchstabe.":
        "Farming rounds go into this folder, on another drive too. After the round Fog Scout copies them there, checks the copy and only then deletes the original. Farming rounds from before stay where they are. The drive is remembered, not its letter.",
    "Ordner für Farming-Runden wählen …":
        "Choose folder for farming rounds …",
    "Zurück zum Unterordner":
        "Back to the subfolder",
    "Das war der Ordner für Farming-Runden. Jetzt kommen alle Runden hierher, Farming-Runden wieder in den Unterordner „Farming“.":
        "That was the folder for farming rounds. Now all rounds go here, farming rounds into the subfolder “Farming” again.",
    "Der Aufnahmeordner und der Ordner für Farming-Runden dürfen nicht ineinander liegen. Wähle einen anderen Ordner.":
        "The recording folder and the folder for farming rounds must not lie inside one another. Choose another folder.",
    "Ordner für Farming-Runden":
        "Folder for farming rounds",
    "Dieses Laufwerk ist mit FAT32 formatiert. Runden ab 4 GB passen nicht darauf und bleiben im normalen Aufnahmeordner.":
        "This drive is formatted with FAT32. Rounds of 4 GB and more do not fit on it and stay in the normal recording folder.",
    "Ordner für Farming-Runden gewählt.":
        "Folder for farming rounds chosen.",
    "Farming-Runden kommen wieder in den Unterordner.":
        "Farming rounds go into the subfolder again.",
    "Nicht zwischen den normalen Runden.":
        "Not among the normal rounds.",
    "Farming-Runden kommen wieder in den Unterordner „Farming“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "Farming rounds go into the subfolder “Farming” of the recording folder again. What lies in their own folder stays there and in the list.",
    # FSC-0133: a folder of their own for clips
    "Clip-Laufwerk nicht angeschlossen.":
        "Clip drive not connected.",
    "Warte auf das Clip-Laufwerk …":
        "Waiting for the clip drive …",
    "Das Clip-Laufwerk ist nicht angeschlossen. {file} liegt jetzt im normalen Aufnahmeordner unter „Clips“.":
        "The clip drive is not connected. {file} is now in the normal recording folder under “Clips”.",
    "Das Clip-Laufwerk ist nicht angeschlossen. Sie liegen jetzt im normalen Aufnahmeordner unter „Clips“.":
        "The clip drive is not connected. They are now in the normal recording folder under “Clips”.",
    "das Fenster wurde vorher geschlossen":
        "the window was closed before",
    "Clip-Laufwerk nicht angeschlossen – Sofort-Clips bleiben so lange im normalen Aufnahmeordner und werden später verschoben.":
        "Clip drive not connected – until it is back, instant clips stay in the normal recording folder and are moved later.",
    "{file} liess sich nicht in den Ordner für Clips verschieben und bleibt im normalen Aufnahmeordner.":
        "{file} could not be moved into the folder for clips and stays in the normal recording folder.",
    "Ordner für Clips":
        "Folder for clips",
    "Im Aufnahmeordner unter „Clips“.":
        "In the recording folder under “Clips”.",
    "Ordner für Clips wählen …":
        "Choose folder for clips …",
    "Zurück zum Aufnahmeordner":
        "Back to the recording folder",
    "Neue Clips, Montagen und Standbilder kommen in diesen Ordner, in den Unterordner „Clips“, auch auf einer anderen Festplatte. Sofort-Clips (F8) folgen nach der Runde. Clips von vorher bleiben, wo sie sind, und in der Liste. Fehlt das Laufwerk, kommen neue Clips in den Aufnahmeordner.":
        "New clips, montages and still pictures go into this folder, into its subfolder “Clips”, on another drive too. Instant clips (F8) follow after the round. Clips from before stay where they are and in the list. If the drive is missing, new clips go into the recording folder.",
    "Clips kommen wieder in den Unterordner „Clips“ des Aufnahmeordners. Was im eigenen Ordner liegt, bleibt dort und in der Liste.":
        "Clips go into the subfolder “Clips” of the recording folder again. What lies in their own folder stays there and in the list.",
    "Das überschneidet sich mit dem Ordner für Clips: Seine Videos würden doppelt oder falsch gelistet. Wähle einen anderen Ordner.":
        "That overlaps with the folder for clips: its videos would be listed twice or wrongly. Choose another folder.",
    "Der Ordner überschneidet sich mit dem Aufnahmeordner oder dem Ordner für Farming-Runden. Wähle einen anderen Ordner.":
        "The folder overlaps with the recording folder or the folder for farming rounds. Choose another folder.",
    "Ordner für Clips gewählt.":
        "Folder for clips chosen.",
    "Clips kommen wieder in den Aufnahmeordner.":
        "Clips go into the recording folder again.",
    # a video cut off on its way is named as what it is
    "das Video ist unvollständig, es endet früher, als die Datei angibt":
        "the video is incomplete, it ends earlier than the file says",
    # FSC-0100: a trial recording in which nothing of the game was heard
    "Fertig. OBS nimmt auf, aber vom Spiel war in der Probe nichts zu hören. Vielleicht war DBD gerade still, zum Beispiel im Hintergrund. Fehlt der Ton auch in deinen Aufnahmen, prüfe ihn unter „Verbindungen → OBS“.":
        "Done. OBS records, but nothing of the game was heard in the test recording. Maybe DBD was silent just then, for example in the background. If the sound is missing in your recordings too, check it under “Connections → OBS”.",
    'Aufnahmen löschen ({n})': 'Delete recordings ({n})',
    'Clips löschen ({n})': 'Delete clips ({n})',
    'Diese {n} Dateien von der Platte löschen?': 'Delete these {n} files from the drive?',
    'Löscht alles Markierte von der Platte – nach Rückfrage.': 'Deletes everything marked from the drive – after asking.',
    # FSC-0081: "Minimal / Alles" in the window
    "Umfang":
        "Feature set",
    "Minimal":
        "Minimal",
    "„Minimal“ zeigt im Spiel nur Karte, Map-Name und Rundenzeit, auf Wunsch auch Loadouts. Runden werden weiter gezählt, eingerichtete Match-Daten weiter eingelesen. Punkte und Ergebnis liest Fog Scout dabei nicht aus dem Bild.":
        "\"Minimal\" shows only the map, its name and the round time in the game, and loadouts if you like. Rounds are still counted, and match data you have set up are still read in. Fog Scout does not read points and result from the picture then.",
    "die Datei ist noch in einem Programm geöffnet":
        "the file is still open in a program",
    "verdeckt nichts":
        "hides nothing",
    "Ausgeblendet: Statistik, Aufnahmen, Rechner, 1v1, Timer und die übrigen Teile des Overlays. Server bleibt nur, wenn du Regionen gewählt hast. Deine Daten bleiben.":
        "Hidden: statistics, recordings, calculator, 1v1, timers and the other parts of the overlay. Server stays only if you have chosen regions. Your data stay.",
    "Umstellen unter Einstellungen → Allgemein → Umfang.":
        "Change it under Settings → General → Feature set.",
    "Umschalten geht jederzeit: oben auf der Übersicht oder unter Einstellungen → Allgemein → Umfang.":
        "You can switch at any time: at the top of the overview or under Settings → General → Feature set.",
    "„{page}“ gibt es nur bei „Alles“.":
        "\"{page}\" is only there with \"Everything\".",
    "Wird umgestellt, sobald Runde und Aufnahme zu Ende sind.":
        "Changes as soon as the round and the recording are over.",
    "Der Umfang konnte nicht umgestellt werden. Es bleibt alles, wie es war.":
        "The feature set could not be changed. Everything stays as it was.",
    "Karte zeigen":
        "Show the map",
    "Rundenzeit zeigen":
        "Show the round time",
    "Status und aktuelle Map auf einen Blick":
        "Status and current map at a glance",
    "{place}, Grösse {size} %, Deckkraft {opacity} %":
        "{place}, size {size}%, opacity {opacity}%",
    "Deine Notiz zu dieser Map – wird beim Tippen gespeichert. Leer = keine Notiz.":
        "Your note on this map – saved while you type. Empty = no note.",
    "Gilt für alle Maps.":
        "Applies to all maps.",
    "Nur bei „Alles“":
        "Only with \"Everything\"",
    "Wie viel soll Fog Scout zeigen?":
        "How much should Fog Scout show?",
    "Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.":
        "Only the map, its name and the round time. You can add loadouts.",
    "Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.":
        "Also statistics, recordings, calculator, timers, 1v1, server and more in the game.",
    "Ohne Auswahl bleibt es bei „Alles“.":
        "Without a choice it stays at \"Everything\".",
    "Fog Scout kann mit Windows starten und still im Infobereich (neben der Uhr) warten, bis DBD läuft.":
        "Fog Scout can start with Windows and wait quietly in the notification area (next to the clock) until DBD runs.",
    "Unter „Hilfe“ unten links startest du diese Einführung jederzeit neu. Dort findest du auch das Handbuch. {pages}":
        "Under \"Help\" at the bottom left you can start this introduction again at any time. You also find the manual there. {pages}",
    "Namen verdecken":
        "Hide the names",
    "Nur eine Tonspur nehmen":
        "Take only one sound track",
    "In die Playlist":
        "Add to the playlist",
    "ist auf YouTube":
        "is on YouTube",
    "fertig":
        "done",
    "Speicherorte":
        "Storage locations",
    "Jeder Ordner kann auf einer anderen Festplatte liegen.":
        "Each folder can be on a different drive.",
    "Im Unterordner „Farming“, wenn du sie unten getrennt ablegst.":
        "In the subfolder “Farming” if you store them separately below.",
    "Das ist schon der normale Ort: {path}\n\nFür einen anderen Ort wähle einen Ordner ausserhalb des Aufnahmeordners.":
        "This is already the normal place: {path}\n\nFor another place, choose a folder outside the recording folder.",
    "Eigenes Dateifenster":
        "Own file window",
    "Nur nötig, wenn das Fenster von Windows beim Speichern oder Wählen Probleme macht.":
        "Only needed if the Windows window for saving or choosing causes trouble.",
    "Fog Scout nimmt sein eigenes Fenster statt dem von Windows, wenn du eine Datei speicherst oder einen Ordner wählst. Mit Administratorrechten nimmt es immer das eigene.":
        "Fog Scout uses its own window instead of the Windows one when you save a file or choose a folder. With administrator rights it always uses its own.",
}
