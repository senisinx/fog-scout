"""Info texts shown when the mouse rests on a button or checkbox (the Qt window shows them).

``attach_all(root, lookup)`` walks the UI model once after a tab or dialog is built and gives every
button/checkbox a tooltip whose text ``lookup(widget)`` returns (a string, a callable returning
one – for buttons whose label changes – or None); ``widget._dbdms_tip()`` is the text now. The texts themselves are in ``TIPS`` below,
keyed by the button label, so they stay in one place.
"""
from __future__ import annotations

from . import uimodel as ui
from .i18n import _, source

# German label -> German info text (buttons/checkboxes with a fixed label); both translated via i18n
TIPS = {
    "Rundenergebnis aus der Survivor-Liste mitschreiben":                                         # 1.57.134
        "Fog Scout merkt sich am Rundenende, welche Survivor laut der Liste links tot oder entkommen sind, und "
        "zeigt daraus das Ergebnis der Runde („laut Liste“) unter „Letzte Runden“ und in den Serien, bis die "
        "Stats-Seite es liefert – die geht immer vor. „Diagnose kopieren“ vergleicht beides. Nur Bildpixel der "
        "Liste, nie Namen.",
    # 1.57.132: the overview's card "Schon ausprobiert?"
    "Ansehen": "Öffnet die Stelle, an der du diese Funktion einschaltest und einstellst.",
    "Ausblenden": "Diese Funktion nicht mehr vorstellen – als Nächstes kommt die folgende.",
    "Keine Tipps mehr": "Die Karte „Schon ausprobiert?“ kommt nicht mehr. Alle Funktionen bleiben, wo sie sind.",
    # 1.57.131: buttons for what was a right click only
    "Gewonnen": "Zählt die markierten Runden als gewonnen, solange die Stats-Seite kein Ergebnis kennt – für Serien und "
                "„Heute“. Noch einmal klicken nimmt es zurück.",
    "Verloren": "Zählt die markierten Runden als verloren, solange die Stats-Seite kein Ergebnis kennt – für Serien und "
                "„Heute“. Noch einmal klicken nimmt es zurück.",
    "Rundenbericht": "Zeigt den Verlauf der Runde auf einer Zeitachse: Treffer, Downs, Haken, Rettungen und Punkte. Ein "
                     "Klick springt in die Aufnahme.",
    "Szene ansehen": "Öffnet die Aufnahme ein paar Sekunden vor der markierten Szene.",
    "‹ Ältere Runde": "Zeigt die nächstältere Runde der Auswahl, die einen Verlauf hat.",
    "Neuere Runde ›": "Zeigt die nächstneuere Runde der Auswahl, die einen Verlauf hat.",
    "Aufnahme abspielen": "Spielt die Aufnahme der markierten Runde im Standard-Videoplayer ab.",
    "Zur Runde springen": "Zeigt die Aufnahme der Runde, aus der dieser Clip stammt, im Reiter „Runden“.",
    "Als Farming-Gegner": "Jede Runde mit den markierten Charakteren zählt als Farming-Runde – auch ältere. Die "
                          "Aufnahmen bleiben, wo sie sind.",
    "Nicht mehr Farming-Gegner": "Die markierten Charaktere zählen nicht mehr als Farming-Gegner; ihre Runden zählen "
                                 "wieder normal, ausser sie sind aus einem anderen Grund Farming.",
    'Nur Fehler':
        'Zeigt nur die Fehler – zum schnellen Nachsehen, was schiefging.',   # 1.57.104
    'Alle Runden der Auswahl':
        'Öffnet die ganze Rundenliste dieser Auswahl – dort lassen sich Runden korrigieren, löschen und exportieren.',   # 1.57.99
    'Alle zeigen':
        'Setzt alle Filter dieser Zeile zurück – alle Aufnahmen bzw. Clips sind wieder zu sehen. Sortierung und Ansicht bleiben.',                                # 1.57.96
    'Einsetzen':
        'Setzt diesen Perk in den ersten freien Platz des Builds, für den er vorgeschlagen ist.',                                # 1.57.95
    'Beispiel laden':
        'Füllt den Rechner mit einem üblichen Fall (vier Survivor an den Generatoren gegen einen Killer) – zum Ausprobieren. Die jetzige Auswahl geht dabei verloren.',                                # 1.57.95
    'Für alle übernehmen':
        'Übernimmt den Build der gewählten Karte – Perks, Item, Add-ons – für alle Survivor des Teams.',                                # 1.57.95
    "Einrichten": "Öffnet ein Fenster, das Schritt für Schritt durch diese Verbindung führt und zeigt, was schon "
                  "erledigt ist.",                                                            # 1.57.90, 1.57.172
    "Redirect-URI kopieren": "Kopiert die Adresse, die im Spotify-Dashboard bei „Redirect URIs“ stehen muss.",
    "Alle Einstellungen zeigen": "Schliesst dieses Fenster und springt zum Kasten dieser Verbindung in den "
                                 "Einstellungen – dort steht alles, was sie kann.",
    # 1.12: screenshots
    'Bild bearbeiten …':
        'Öffnet das markierte Bild im Bild-Editor: zuschneiden, drehen, Pfeile und Text, zensieren, Farbe – gespeichert wird eine Kopie, das Original bleibt.',
    'Bild im Explorer zeigen':
        'Zeigt die Bilddatei im Explorer.',
    'Bearbeitete Bilder öffnen':
        'Öffnet den Ordner mit den bearbeiteten Bildern (Screenshots neben den Aufnahmen bzw. Bilder/Fog Scout).',
    'Anderen Ordner …':
        'Bilder aus einem eigenen Ordner zeigen – z. B. wenn Steam die Screenshots unkomprimiert in einen anderen Ordner speichert.',
    'Steam-Ordner verwenden':
        'Wieder die Screenshots aus Steams Ordner für DBD zeigen (F12 im Spiel).',
    "Filter zurücksetzen": "Alle Filter der Statistik zurück auf „alle“ – Zeitraum, Rolle, Region, Killer, Map, Modus und "
                           "„Farming ausblenden“.",                                                   # 1.11.14
    # main window
    "Map-Namen oben einfügen (wie bei den mitgelieferten Karten)":
        "Schreibt den Map-Namen weiss mit Schatten über die Karte, im Stil der mitgelieferten Karten. Hat das Bild "
        "oben schon einen Namen, passiert nichts. Beim Drehen bleibt der Name aufrecht.",
    "Ton und Meldung, wenn eine Lobby gefunden wurde":
        "Spielt einen Hinweiston und zeigt eine Windows-Meldung, sobald DBD eine Lobby gefunden hat – praktisch, "
        "wenn du während der Suche etwas anderes machst.",
    "Erinnern, wenn der Lobby-Countdown abläuft und READY noch nicht gedrückt ist":
        "Noch einmal melden, wenn der Countdown der Lobby unter 15 s fällt und du READY nicht gedrückt hast.",
    "Nur wenn DBD nicht das aktive Fenster ist":
        "Keine Meldung, solange DBD im Vordergrund ist – dann siehst du die Lobby ja selbst.",
    "Bilanz der Sitzung zeigen, wenn DBD beendet wurde":
        "Etwa 15 s nachdem DBD geschlossen wurde: eine Meldung mit den Runden der Sitzung, der Spielzeit und – mit "
        "Match-Daten – Ø Kills, Entkommen und Bloodpoints. Steht auch im Log.",
    "Hinweis, wenn nach dem Matchbeginn kein Map-Banner erkannt wurde":
        "Kommt eine Minute nach dem Ladebildschirm kein Map-Banner, sagt Fog Scout einmal je Runde, wie du mit „Bildschirm scannen“ nachhilfst – mit Ton und Meldung, auch wenn DBD im Vordergrund ist; nie in Custom Games.",
    "Erinnern, wenn viele Runden noch nicht von der Stats-Seite abgeglichen sind":
        "Die Stats-Seite zeigt nur die letzten 30 Matches – ältere fehlen später für immer. Etwa 15 s nachdem DBD "
        "geschlossen wurde, erinnert Fog Scout einmal, wenn seit dem letzten Abgleich 20 oder mehr Runden "
        "dazugekommen sind. Nur mit eingerichteten Match-Daten.",
    "Abgleichen …":
        "Öffnet die Stats-Seite im Browser; das Userscript speichert die Matches. Solange DBD läuft, öffnet sie sich "
        "nie – dann erst nach dem Spiel.",
    "Melden, wenn eine Runde keine Blutpunkte gebracht hat (Cap erreicht)":
        "Fog Scout liest in der Lobby den Blutpunkte-Stand oben rechts. Ist er nach einer gezählten Runde derselbe "
        "wie davor, ist das Cap erreicht (normal 5 Millionen, nach Tome-Belohnungen auch mehr) – die Punkte der "
        "Runde sind verfallen. Ton und Meldung kommen auch, wenn DBD im Vordergrund ist; Custom Games zählen nicht.",
    "Einstellungen exportieren …": "Speichert alle Einstellungen in eine Datei: Hotkeys, Grösse und Drehung pro Map, "
                                   "eigene Map-Zuordnungen, Overlay, Regionen … Die Statistik (rounds.jsonl) gehört "
                                   "nicht dazu.",
    "Einstellungen importieren …": "Lädt eine exportierte Einstellungsdatei und startet das Programm neu. Fehlende "
                                   "Werte (ältere Sicherung) bekommen ihren Standard.",
    # 1.46: the overlay editor's tool bar
    "Fokus": "Nur die Vorschau: Liste und Einstellungen weg, die Navigation schmal – die ganze Fläche zum Anordnen. "
             "Esc oder nochmal klicken beendet es.",
    "Rückgängig": "Nimmt die letzte Änderung an Position oder Grösse zurück (Karte, Systemwerte, Musik) – auch "
                  "mit Strg+Z auf dieser Seite. Ein ganzes Ziehen zählt als ein Schritt.",
    "Position und Grösse je DBD-Fenstergrösse merken":
        "Merkt Position und Grösse aller Elemente getrennt für jede Grösse des DBD-Fensters (z. B. Vollbild "
        "3440×1440 und ein kleineres Fenster) und lädt sie automatisch, sobald DBD in dieser Grösse läuft.",
    "Neue Auflösung: passende Vorlage nehmen":
        "Läuft DBD zum ersten Mal in einer anderen Art von Fenster (16:9 statt Ultrawide, 1080p, 2K oder 4K), beginnt "
        "diese Grösse mit der passenden Vorlage „Für …“ statt mit dem Layout der vorigen. Eine schon eingerichtete "
        "Grösse wird nie überschrieben.",
    "Spielsprache selbst erkennen und anhaken":
        "Läuft DBD in einer Sprache, die hier nicht angehakt ist, und passt ein Map-Banner eindeutig zu einer Map "
        "in dieser Sprache, hakt Fog Scout sie selbst an – die Karte erscheint dann schon in derselben Runde. "
        "Nur am Rundenstart, nie mitten im Match.",
    "Karte darf grösser als der Balken werden":
        "Erlaubt jede Kartengrösse: Ist die Karte breiter als der schwarze Balken, bleibt sie an dessen Aussenrand "
        "und ragt ins Spielbild. Aus: Die Karte wird nie breiter als der Balken (auf 3440×1440 etwa 31 % der "
        "Bildhöhe).",
    "Alle Maps gleich gross":
        "Jede Karte passt in dasselbe Quadrat: die längere Seite ist so gross wie der Grössen-Regler, auch bei breiten Karten. Grössenänderungen (Regler, Hotkeys, Strg+Mausrad) gelten dann für alle Maps statt nur für die angezeigte; eigene Grössen einzelner Maps ruhen. Wird je Fenstergrösse gemerkt.",
    "Realm und Map-Name im Kopf der Karte":
        "Aus: Die Karte zeigt weder Realm noch Map-Name – nur das Kartenbild und die Zeilen. Im klassischen Stil wird der ins Kartenbild gezeichnete Name abgeschnitten.",
    "Karte füllt den Balken aus":
        "Die Karte wird so gross, dass sie den schwarzen Balken von links bis rechts ausfüllt (bis auf den Abstand "
        "zum Rand); der Grössen-Regler gilt dann nicht. Eine hohe Karte stoppt an der Bildhöhe.",
    "Meldung testen": "Zeigt die Meldung und spielt den Ton – so siehst du, wo sie erscheint.",
    "Killer": "Diese Runde als Killer-Runde zählen (falls die Erkennung falsch lag).",
    "Zuordnen": "Der markierte Name (Skin oder neuer Killer) zählt ab jetzt als der gewählte Killer – auch in allen "
                "bisherigen Runden.",
    "Ohne Karte: „Warte auf Map“ und Lobby-Status anzeigen":
        "Solange DBD läuft und keine Karte eingeblendet ist, zeigt das Overlay eine kleine Karte: „Warte auf "
        "Map“, darunter Suche/Lobby (z. B. „Suche läuft: 02:13 · Nurse“) oder die letzte Runde. Gilt nicht, "
        "wenn du die Karte selbst ausgeblendet hast.",
    "Etagen untereinander zeigen":
        "An: Karten mit Etagen (Midwich) zeigen alle Etagen untereinander, oben über unten – jede so gross wie "
        "eine normale Karte, soweit der Platz reicht. Aus: Sie starten mit der unteren Etage. Der Knopf „Etage“ "
        "oder der Hotkey schaltet jederzeit um.",
    "Eigene Bilanz unter dem Timer":
        "Zeigt unter dem Rundentimer, wie es dir auf dieser Map bisher ging: als Killer Ø Kills, als Survivor den "
        "Anteil Escapes – aus den Runden mit Daten der Stats-Seite, ab 3 Runden.",
    "Serie mit diesem Killer bzw. als Survivor (Sieg ab 3K)":
        "Zeigt unter dem Timer die aktuelle Serie und den Rekord mit dem Killer dieser Runde bzw. als Survivor – "
        "aus den Daten der Stats-Seite oder, solange die fehlen, aus deinen Hotkeys „Runde gewonnen/verloren“.",
    "Gezählte Punkte je Kategorie (Score Events)":
        "Zeigt unter dem Timer die Punkte dieser Runde je Kategorie, gezählt aus den Score Events oben rechts "
        "(BRU/DEV/HUN/SAC bzw. OBJ/SUR/ALT/BOL, in Tausend; MAX = Kategorie voll).",
    "Zuletzt auf dieser Map (Datum, Ergebnis)":
        "Zeigt unter der Bilanz, wann du zuletzt auf dieser Map warst – mit dem Ergebnis, wenn die Runde mit "
        "Daten der Stats-Seite verknüpft ist (Kills bzw. entkommen), sonst nur das Datum.",
    "Eigene Notiz unter dem Timer":
        "Zeigt deine eigene Notiz zur Map unter dem Rundentimer – geschrieben auf der Seite Maps (Map anklicken "
        "oder Rechtsklick → „Notiz bearbeiten …“), höchstens vier Zeilen.",
    "Eigene Notiz": "Deine Notiz zu dieser Map – wird beim Tippen gespeichert und im Spiel unter dem Timer "
                    "gezeigt (höchstens vier Zeilen). Leer = keine Notiz.",
    "Einrichtung starten": "Öffnet noch einmal die Einrichtung vom ersten Start: Spielsprache, Overlay-Position "
                           "und die wichtigsten Tasten.",
    "„Heute“: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit":
        "Eine eigene Karte, solange eine Map im Match zu sehen ist: wie viele Runden du heute gespielt hast, wie "
        "lange, Ø Kills bzw. Entkommen laut Stats-Seite und die Uhrzeit. Position darunter, Grösse über den "
        "Grössenregler („Heute“ wählen).",
    "Serie der laufenden Sitzung (ab 3K / Entkommen)":
        "Eine Zeile „Serie“ in „Heute“: wie viele Siege (Killer, ab 3 Kills) bzw. Escapes (Survivor) in Folge in der "
        "laufenden Sitzung – Farming zählt nicht.",
    "Dunkle Fläche hinter „Heute“":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter „Heute“.",
    "Eingaben mit der Aufnahme speichern (für den Clip-Editor)":
        "Mit jeder Aufnahme: die gedrückten Tasten der Runde kommen als kleine Datei neben die Aufnahme – der "
        "Clip-Editor zeigt sie als Spur und kann die Karte ins Video einbrennen. Die Datei wird mit der Aufnahme "
        "verschoben und gelöscht.",
    "Opfergabe neben den Perks":
        "Die Opfergabe als kleines Sechseck neben den Perks, eine verdeckte als „?“. Als Killer zeigen die "
        "Loadouts nur die Opfergaben der Survivor – ohne dieses Häkchen dann nichts.",
    "Item und Add-ons neben den Perks":
        "Das Item und seine zwei Add-ons als kleine Felder neben den Perks.",
    "Dunkle Fläche hinter den Eingaben":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Tasten.",
    "Aufnahmen öffnen":
        "Öffnet die Seite Aufnahmen mit deinen Runden, Clips und Screenshots.",
    # 1.57.73: the element "Diagramme" – the dark area and every chart of the catalogue (charts.CATALOGUE)
    "Dunkle Fläche hinter den Diagrammen":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Diagrammen.",
    # 1.57.116: the element "Timer"
    "Dunkle Fläche hinter den Timern":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter den Timern.",
    "Ton, wenn ein Timer abgelaufen ist":
        "Spielt den Windows-Hinweiston, sobald ein Timer bei 0:00 ankommt – nur auf diesem PC, nichts geht ans Spiel.",
    "Hook-Stufen der Survivor in der Karte (als Killer)":
        "Zeigt als Killer eine Zeile mit der Hook-Stufe jedes Survivors (0, 1, 2; x = tot), gelesen von den Strichen "
        "in DBDs Survivor-Liste.",
    "Unhook-Timer beim Abhängen automatisch starten":
        "Startet jeden Timer-Platz mit „Unhook-Schutz“, sobald ein Survivor vom Haken kommt – erkannt an DBDs "
        "Survivor-Liste, etwa eine Sekunde später.",
    "1v1-Anzeigetafel im Spiel zeigen":
        "Zeigt die 1v1-Anzeigetafel oben im Spielbild und schaltet die Chase-Uhr mit ihren Hotkeys ein.",
    "Platz und Grösse im Overlay …":
        "Öffnet die Seite Overlay mit dem Element „1v1“ – dort stehen Platz, Grösse und Deckkraft.",
    "Chase starten/stoppen":
        "Startet die Chase der markierten Seite oder stoppt sie – wie der Hotkey.",
    "Chase: andere Seite":
        "Gibt die Uhr an die andere Seite weiter; eine laufende Chase wird vorher gestoppt.",
    "Chase zurücksetzen":
        "Setzt beide Zeiten und den Spielstand auf null.",
    "Timer-Karte im Spiel zeigen":
        "Zeigt die Timer-Karte im Spiel und schaltet die Timer-Hotkeys ein.",
    "Platz und Aussehen im Overlay …":
        "Öffnet die Seite Overlay mit dem Element „Timer“ – dort stehen Platz, Grösse, Deckkraft und Aussehen der Karte.",
    "Timer zurücksetzen":
        "Setzt alle Timer zurück – wie der Hotkey.",
    "Timer 1 starten":
        "Startet diesen Timer (neu) – wie sein Hotkey.",
    "Timer 2 starten":
        "Startet diesen Timer (neu) – wie sein Hotkey.",
    "Timer 3 starten":
        "Startet diesen Timer (neu) – wie sein Hotkey.",
    "Timer 4 starten":
        "Startet diesen Timer (neu) – wie sein Hotkey.",
    "Chase-Uhr bei einem Down automatisch stoppen":
        "Stoppt die laufende 1v1-Chase-Uhr, sobald ein Survivor in DBDs Survivor-Liste am Boden liegt – wie der "
        "Hotkey „Chase starten/stoppen“.",
    "Punkte dieser Runde je Kategorie":
        "Die oben rechts gezählten Punkte je Kategorie deiner Rolle, voll bei 10 000 – braucht das Zählen der Punkte "
        "(Einstellungen → Erkennung).",
    "Rundenzeit gegen den Schnitt der Map":
        "Wie lange die Runde schon läuft, neben der durchschnittlichen Dauer deiner Runden auf dieser Map.",
    "Kills heute je Runde (Killer)":
        "Die Kills jeder Killer-Runde von heute, die neueste hell – aus den Match-Daten der Stats-Seite.",
    "Letzte 10 Runden (gut, mittel, schlecht)":
        "Grün: als Killer 3 Kills oder mehr bzw. als Survivor entkommen, grau: 2 Kills, rot: weniger bzw. gestorben, "
        "leerer Ring: noch ohne Match-Daten.",
    "Bilanz auf dieser Map":
        "Deine Runden auf der Map dieser Runde in derselben Rolle: als Killer wie oft 0 bis 4 Kills, als Survivor "
        "tot oder entkommen.",
    "Suchzeit heute je Runde":
        "Wie lange die Suche in der Lobby vor jeder Runde heute gedauert hat.",
    "Bloodpoints bis zur Obergrenze":
        "Der zuletzt in der Lobby gelesene Bloodpoint-Stand als Balken bis zur Obergrenze von 5 Millionen.",
    "FPS-Verlauf (HWiNFO)":
        "Die FPS der letzten zehn Minuten – nur, wenn HWiNFO läuft (wie bei den Systemwerten).",
    "GPU-Temperatur":
        "Die Temperatur der Grafikkarte in den letzten zehn Minuten.",
    "CPU-Last":
        "Die Auslastung des Prozessors in den letzten zehn Minuten.",
    "„Läuft gerade“: Titel, Interpret und Cover":
        "Liest Titel und Interpret aus der Windows-Mediensteuerung (dieselbe Liste wie beim Lautstärkeregler von "
        "Windows) – nur Anzeige, das Programm steuert nichts und speichert nichts.",
    "Fortschritt des Lieds zeigen":
        "Unter Titel und Künstler: wie weit das Lied ist, mit Balken und Länge – wie in Spotify.",
    "Zeile CPU (Temperatur, Last)":
        "Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.",
    "Zeile GPU (Temperatur, Last)":
        "Zeile in den Systemwerten an/aus. Die Warnungen „CPU/GPU DROSSELT“ erscheinen immer.",
    "Zeile Hotspot / GPU-Speicher (HWiNFO)":
        "Zeile in den Systemwerten an/aus – Hotspot und Memory Junction kommen nur mit HWiNFO.",
    "Zeile VRAM":
        "Zeile in den Systemwerten an/aus.",
    "Zeile RAM":
        "Zeile in den Systemwerten an/aus.",
    "Zeile FPS (HWiNFO)":
        "Zeile in den Systemwerten an/aus: die Bilder pro Sekunde, nur wenn HWiNFO sie misst (gelesen aus "
        "HWiNFOs Shared Memory, nie aus dem Spiel). Standard aus.",
    "Stärkster CPU-Kern (Last)":
        "Der Prozessorkern mit der meisten Last. DBD nutzt nur wenige Kerne – einer kann voll sein, während die "
        "CPU-Last niedrig aussieht. Von HWiNFO, sonst von Windows. Gilt für jede Darstellung. Standard aus.",
    "CPU-Leistung in Watt (HWiNFO)":
        "Was der Prozessor gerade verbraucht, nur mit HWiNFO. Gilt für jede Darstellung. Standard aus.",
    "Als neue Vorlage speichern":                                                                # FSC-0082
        "Speichert Position und Grösse aller Elemente als neue Vorlage unter dem eingegebenen Namen – danach oben "
        "unter „Vorlage“ wählbar. Gibt es den Namen schon, fragt Fog Scout, bevor die alte Vorlage ersetzt wird.",
    "Eigene Vorlage löschen":
        "Löscht die oben unter „Vorlage“ gewählte eigene Vorlage (oder die mit dem eingegebenen Namen).",
    "Vorlage anwenden":
        "Setzt Karte, Systemwerte, „Heute“ und Musik auf einmal auf die gewählte Anordnung. „Rückgängig“ holt "
        "die vorherige zurück.",
    "Overlay anzeigen":
        "Hauptschalter: aus = das Programm zeigt im Spiel nichts (Karte, Systemwerte, Heute, Musik). Erkennung, "
        "Statistik und Aufnahmen laufen weiter. Auch als Knopf in der Übersicht.",
    "In kleinen DBD-Fenstern ausblenden":
        "Läuft DBD in einem kleinen Fenster (Bild kleiner als 1920×1080 oder schmaler als 16:9), zeigt das Programm "
        "im Spiel nichts – wie der Hauptschalter. Map-Erkennung, Statistik und Aufnahmen laufen weiter. Wird "
        "das Fenster wieder gross, erscheint das Overlay von selbst. Füllt DBD den ganzen Bildschirm, bleibt es da.",
    "Weich ein- und ausblenden":
        "Karte, Systemwerte und „Heute“ blenden in einer Drittelsekunde ein und aus, statt hart zu erscheinen. "
        "Die Musik hat ihr eigenes Häkchen.",
    "Dunkle Fläche hinter Karte und Infos":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Karte, Timer und Infozeilen (auch hinter "
        "„Warte auf Map“) – gut lesbar über hellen Stellen im Spiel.",
    "Dunkle Fläche hinter den Systemwerten":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Systemwerten und „Heute“.",
    "Balken in der Farbe des Covers":
        "Der Fortschrittsbalken nimmt die Hauptfarbe des Albumcovers an, wie bei Spotify. Graue Cover: weiss.",
    "Restzeit statt Länge (−1:46)":
        "Rechts neben dem Balken steht, wie lange das Lied noch läuft, statt seiner Gesamtlänge.",
    "Dunkle Fläche hinter der Musikkarte":
        "Eine halb durchsichtige dunkle Fläche mit runden Ecken hinter Cover und Text – gut lesbar, wenn die "
        "Karte über hellen Stellen im Spiel liegt.",
    "Weich ein- und ausblenden (auch beim nächsten Lied)":
        "Die Musikkarte blendet in einer Drittelsekunde ein und aus, statt hart zu erscheinen – auch wenn ein "
        "neues Lied beginnt.",
    "Auch Videos zeigen (YouTube, Twitch …) – aus: nur Musik":
        "Die Mediensteuerung meldet auch Videos aus dem Browser. An: ein Video erscheint als „▶ Titel“ mit dem "
        "Kanal darunter. Aus: die Karte zeigt nur Musik. Unterschieden wird am Album: Musikdienste melden eins, "
        "ein Video nicht.",
    "Albumcover zeigen":
        "Das Bild zum Lied links neben Titel und Interpret – Windows liefert es mit; es bleibt nur im Speicher.",
    "OLED-Schwarz":
        "Hintergründe in echtem Schwarz statt Dunkelgrau – passt zu OLED-Bildschirmen und geht mit jeder "
        "Akzentfarbe. Im hellen Modus ohne Wirkung.",
    "Anordnung zurücksetzen": "Stellt die Kästen auf allen Seiten, die Reiter-Reihen (Statistik, Overlay) und die "
                              "Navigation links wieder in die ursprüngliche Reihenfolge.",
    "Zurück": "Zurück zu den Karten des Realms (Esc).",
    "Suche leeren": "Leert das Suchfeld und zeigt wieder alle Maps.",       # 1.24.1: maps page, search without a hit
    "Anzeigen": "Blendet die gewählte Map jetzt als Overlay ein – die Erkennung übernimmt beim nächsten Match "
                "wieder.",
    "Notiz speichern": "Eigene Notiz zum markierten Killer, z. B. „Lithe, nicht vaulten“. Erscheint im Spiel unter der "
                       "Map-Notiz, sobald dieser Killer in der Runde ist (eigener Killer oder, als Survivor, der aus der "
                       "Lobby). Leer speichern löscht sie.",
    "Killer setzen": "Setzt den Killer nur für die markierte Runde und zählt sie als Killer-Runde – z. B. wenn sie "
                     "fälschlich als Survivor gezählt wurde oder der Name falsch gelesen wurde.",
    "Map setzen": "Setzt die Map nur für die markierten Runden – wenn das Banner falsch gelesen wurde. Statistik, "
                  "eigener Rekord und die Verknüpfung mit den Match-Daten folgen; die Aufnahme behält ihren Namen.",
    "Zuordnungen löschen": "Entfernt alle eigenen Killer-Zuordnungen; die Namen erscheinen wieder so, wie sie gelesen "
                           "wurden.",
    "Survivor": "Diese Runde als Survivor-Runde zählen (falls die Erkennung falsch lag).",
    "Custom Game": "Diese Runde als Custom Game zählen – sie fliesst dann nicht in die Wartezeit ein.",
    "Farming an/aus": "Diese Runde als Farming-Runde zählen bzw. wieder als normale Runde – Farming-Runden "
                      "zählen überall mit, bis „Farming ausblenden“ sie heraushält; der Reiter „Farming“ listet sie "
                      "immer. Runden auf der Farming-Region (Einstellungen → Match-Daten) bleiben Farming.",
    "Diminishing Returns anwenden": "An (wie im Spiel seit Patch 9.6.0): von mehreren Tempo-Boni zählt der grösste "
                                    "voll, der zweite halb, der dritte zu einem Viertel, der vierte zu einem Achtel. "
                                    "Aus: alle Boni zählen voll – zum Vergleich.",                    # 1.51
    "Rechner zurücksetzen": "Leert alle Builds und setzt die Annahmen auf die Startwerte.",          # 1.51.1
    # FSC-0115
    "Vergleich merken": "Hält die jetzige Auswahl (Builds und Annahmen) als Build A fest. Oben und in der Tabelle steht er danach "
                        "neben allem, was Sie ändern – so lassen sich zwei Builds vergleichen.",
    # FSC-0125
    "Alle Annahmen": "Öffnet unten alle Annahmen: Skill Checks, Kicks, Wege, Diminishing Returns und das Beispiel. Noch ein Klick schliesst sie.",
    "Alle Ergebnisse": "Öffnet unten die Tabelle mit allen Ergebnissen, mit einem gemerkten Vergleich daneben. Noch ein Klick schliesst sie.",
    "Aufschlüsselung": "Öffnet unten, was in jede Zahl eingeht: Quelle, Wert, Gewicht und Bedingung. Noch ein Klick schliesst sie.",
    "Was die Perks tun": "Öffnet unten die Sätze zu den gewählten Perks, die an Generatoren wirken. Noch ein Klick schliesst sie.",
    "Bester nächster Perk": "Öffnet unten, welcher einzelne Perk je Seite als Nächstes am meisten bringt. Noch ein Klick schliesst es.",
    "Würfeln": "Öffnet unten das Würfeln: ein zufälliger Killer oder zufällige Perks. Noch ein Klick schliesst es.",
    "Quellen und Regeln": "Öffnet unten, woher die Werte stammen und nach welchen Regeln gerechnet wird. Noch ein Klick schliesst es.",
    "Meine Builds": "Zeigt oder verbirgt die gespeicherten Builds: laden, löschen und dem nächsten einen Namen geben. Sie liegen "
                    "nur auf diesem PC.",
    "Letztes Loadout übernehmen": "Übernimmt Perks, Item bzw. Killer und Add-ons aus dem neuesten Match der importierten "
                                  "Match-Daten in den Rechner.",
    "Build speichern": "Speichert den Build der gewählten Karte unter dem Namen aus „Meine Builds“; ohne Namen nach seinem "
                       "Inhalt. Derselbe Name ersetzt den alten Stand.",
    "In die gewählte Karte laden": "Setzt den gespeicherten Build in die gewählte Karte. Einen Killer-Build immer in die Karte "
                                   "des Killers.",
    "Build löschen": "Löscht den gespeicherten Build aus der Liste. Was in den Karten steht, bleibt.",
    "So kommt die Zeit zustande": "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu "
                                  "bleibt gemerkt.",
    "So kommt das Tempo zustande": "Zeigt Schritt für Schritt, was die Builds und der Killer am Ergebnis ändern. Auf oder zu "
                                   "bleibt gemerkt.",
    "Für alle": "Setzt das Gezeigte bei jedem Survivor des Teams ein, der es noch nicht hat und einen freien Platz dafür hat. "
                "Ein Item ersetzt das bisherige.",
    "Herausnehmen": "Leert den gewählten Platz. Geht auch mit einem Rechtsklick auf den Platz oder mit Entf.",
    "Vergleich beenden": "Vergisst Build A; die Tabelle zeigt wieder nur die jetzige Auswahl.",          # 1.52
    "Farming ausblenden": "An: Farming-Runden (Crossplay aus, Farming-Region, Farming-Gegner) bleiben aus Statistik, "
                          "Aufnahmen und Clips draussen – ein Schalter für alle drei. Aus: sie zählen wie jede andere "
                          "Runde. Der Reiter Statistik → Farming zeigt sie immer.",
    "Geteilte ausblenden": "An: Clips, die der Editor für Discord exportiert hat, fehlen in der Liste. Sie tragen das "
                           "Schild „geteilt“ und bleiben im Ordner „Clips“.",                                # FSC-0080
    "Runden ohne Crossplay als Farming zählen": "Zeigt die Lobby die Weltkugel mit rotem Kreuz (Crossplay aus), "
                                                 "zählt die nächste Runde als Farming-Runde.",
    # 1.8: "Als nächstes" from Spotify
    "„Als nächstes“ aus Spotify in der Musikkarte zeigen": "Die nächsten Titel deiner Spotify-Warteschlange unter oder "
                                                           "neben dem laufenden Lied. Braucht eine eigene App im Spotify-"
                                                           "Developer-Dashboard (Client-ID) und einmal die Anmeldung im "
                                                           "Browser; nur solange Spotify spielt.",
    "Developer-Dashboard öffnen": "Öffnet developer.spotify.com/dashboard im Browser: „Create app“, Redirect URI wie "
                                  "unten angegeben eintragen, die Client-ID kopieren und links einfügen.",
    "Mit Spotify verbinden": "Öffnet die Spotify-Anmeldung im Browser. Nach dem Zustimmen kommt der Browser auf "
                             "127.0.0.1 zurück und das Programm merkt sich die Freigabe (mit der Windows-Verschlüsselung, nur auf "
                             "diesem PC – sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf diesem Port.",
    "Spotify-Verbindung trennen": "Vergisst die Spotify-Freigabe auf diesem PC; die Liste verschwindet. In Spotify selbst "
                                  "lässt sich die App unter Konto → Apps ebenfalls entfernen.",
    # 1.10: YouTube upload
    "Clips automatisch auf YouTube hochladen": "Jeder neue Clip (F8 und aus dem Editor) kommt in die Warteschlange und "
                                                "geht auf deinen Kanal, sobald du weder in einer Lobby noch in einer Runde bist – mit der Sichtbarkeit "
                                                "rechts, Standard privat. Runden lädst du nur auf Wunsch hoch (Rechtsklick "
                                                "unter Aufnahmen). Google erlaubt 100 Uploads am Tag, dein Kanal kann ein eigenes "
                                                "Tageslimit haben; der Rest wartet bis zum nächsten Tag. Die Datei bleibt auf der Platte. "
                                                "Ist „Namen zensieren“ an, geht nur eine Kopie hoch, in der die Survivor-Liste, der Name oben "
                                                "in der Mitte und deine Kästen verdeckt sind. Sie entsteht, solange DBD geschlossen ist.",
    "Nur den hörbaren Ton hochladen":                              # FSC-0021
        "Hinter dem hörbaren Ton liegt in Aufnahmen und Sofort-Clips jede Quelle noch einmal auf einer eigenen "
        "Spur, auch eine abgewählte. An: Hochgeladen wird höchstens eine Tonspur. Bei Clips ist das der Ton, den "
        "du beim Abspielen hörst (keiner, wenn du jede Quelle abgeschaltet hast), bei Runden eine Mischung der "
        "Quellen, die für Sofort-Clips angehakt sind. Discord und Mikrofon bleiben also darin, wenn du sie dafür "
        "gewählt hast. Ist nicht sicher, welche Quelle wo liegt, etwa bei Runden und Clips aus Versionen vor 1.61 "
        "oder kurz nach einer Änderung am Ton in OBS, wird nicht hochgeladen und das gesagt. Fog Scout richtet "
        "sich nach den Spuren, die bei der Aufnahme gemeldet wurden, den Ton selbst prüft es nicht. Deine Datei bleibt unverändert, eine "
        "Kopie dafür wird nach dem Upload gelöscht. Aus: Die Datei geht mit allen Tonspuren hoch.",
    "Client-Datei laden …": "Liest Client-ID und Client-Secret aus der Datei „client_secret_….json“, die Google nach dem "
                            "Anlegen des OAuth-Clients zum Herunterladen anbietet („JSON herunterladen“). Die Datei wird "
                            "nur gelesen und bleibt, wo sie ist; das Secret landet mit der Windows-Verschlüsselung in den Einstellungen (sonst gilt es nur bis zum Beenden).",
    "Google Cloud Console öffnen": "Öffnet die Anmeldedaten der Google Cloud Console im Browser: Projekt anlegen, "
                                   "„YouTube Data API v3“ aktivieren, OAuth-Client „Desktop-App“ erstellen, Client-ID "
                                   "und -Secret hier einfügen.",
    "Mit YouTube verbinden": "Öffnet die Google-Anmeldung im Browser (nur Recht „Videos hochladen“). Danach kommt der "
                             "Browser auf 127.0.0.1 zurück und das Programm merkt sich die Freigabe mit der Windows-"
                             "Verschlüsselung auf diesem PC (sonst nur bis zum Beenden). Dafür hört es nur während der Anmeldung einmal auf einem freien Port.",
    "YouTube-Verbindung trennen": "Vergisst die Google-Freigabe auf diesem PC; die Warteschlange wartet, bis du dich "
                                  "neu verbindest. In deinem Google-Konto unter Sicherheit → Drittanbieter-Apps lässt "
                                  "sich der Zugriff ebenfalls entfernen.",
    "Uploads anderer Ordner herausnehmen …": "Diese Uploads gehören zu einem anderen Aufnahmeordner und warten, bis er wieder "
                                             "gewählt ist. Nimmt sie nach einer Rückfrage alle aus der Warteschlange; die "
                                             "Dateien selbst bleiben.",
    "Uploads in Playlists einsortieren": "Nach dem Upload kommt jedes Video in die gewählte Playlist – für Clips und "
                                         "Runden getrennt wählbar, beide dürfen dieselbe sein. Braucht bei Google die "
                                         "Berechtigung „YouTube-Konto verwalten“ statt nur „Videos hochladen“: nach dem "
                                         "Anhaken einmal neu „Mit YouTube verbinden“. Das Programm nutzt davon nur "
                                         "Playlists auflisten und Video einsortieren.",
    "In der Suche {ki} fragen können": "Zeigt in der Suche (Strg+F) die Zeile „{ki} fragen“. Erst wenn du sie "
                                         "wählst, gehen deine Frage und die Namen der Einstellungen, Seiten und "
                                         "Aktionen an {ki} ({ki_host}) – nie Runden, Maps oder Spieldaten. "
                                         "Braucht einen eigenen API-Key.",
    "Key prüfen": "Schickt eine kleine Probefrage an {ki} und sagt, ob der API-Key angenommen wird (kostet "
                  "einen kleinen Betrag deines API-Guthabens).",
    "Im Clip-Editor {ki} nutzen": "Im grossen Clip-Editor unter „Mehr“ › „KI und Vorlagen“: Du schreibst, was "
                                    "mit dem Schnitt passieren soll, {ki} schlägt Schritte vor, du übernimmst oder "
                                    "verwirfst sie. Gesendet werden nur deine Bitte und der Schnitt als Zahlen – kein "
                                    "Bild, kein Dateiname. Braucht einen eigenen API-Key.",
    "Bilder im Bild-Editor an {ki} schicken": "Zeigt im Bild-Editor den Reiter „{ki}“: Du schreibst, was mit dem "
                                                "Bild passieren soll (Namen verpixeln, zuschneiden, heller), und auf "
                                                "„Vorschlagen“ gehen Bitte und Bild verkleinert an {ki}. Das Bild kann "
                                                "Spielernamen zeigen; bereits zensierte Bereiche bleiben zensiert.",
    "Standbilder aus Aufnahmen im Clip-Editor an {ki} schicken": "Erlaubt im grossen Clip-Editor das Häkchen "
                                                                   "„Standbild mitsenden“: dann geht das Bild an der "
                                                                   "Abspielposition mit, und {ki} kann z. B. Namen "
                                                                   "zensieren. Das Bild kann Spielernamen zeigen.",
    "In der Suche Statistik-Fragen an {ki} stellen": "Zeigt in der Suche (Strg+F) die Zeile „{ki} zur Statistik "
                                                       "fragen“. Gesendet werden deine Frage und Zähler/Quoten deiner "
                                                       "Runden je Rolle, Killer, Map, Region und Tageszeit – keine "
                                                       "einzelne Runde, keine Namen von Spielern.",
    "API-Key holen": "Öffnet die Seite „API keys“ der {ki_site} im Browser ({ki_site_host}). Dort einen "
                     "Key anlegen und hier einfügen.",
    "Guthaben aufladen": "Öffnet die Seite „Billing“ der {ki_site} im Browser. Die API wird getrennt von einem "
                         "{ki}-Abo im Voraus bezahlt; dort lässt sich auch ein monatliches Ausgabenlimit setzen.",
    "Key löschen": "Entfernt den API-Key von diesem PC; die Suche fragt {ki} dann nicht mehr.",
    "Playlists laden": "Holt die Liste deiner Playlists von YouTube (1 Einheit) in die beiden Auswahlfelder. Neue "
                       "Playlists legst du auf YouTube an und lädst die Liste danach neu.",
    "Auf YouTube hochladen": "Die markierte Datei in die YouTube-Warteschlange (Sichtbarkeit wie in den Einstellungen, "
                             "Standard privat). Hochgeladen wird, sobald du weder in einer Lobby noch in einer Runde bist und das Tageskontingent "
                             "reicht; der Link erscheint danach im Rechtsklick-Menü.",
    "Auch Lobby, Suche und Menü anzeigen": "Aus = der Status erscheint nur während einer Runde; sonst auch „Sucht ein "
                                           "Match“, „In der Lobby“ und „Im Menü“, solange DBD läuft.",
    "Jede Runde aufnehmen": "Das Programm startet die OBS-Aufnahme beim Map-Banner und stoppt sie beim "
                            "erkannten Rundenende (obs-websocket, nur auf diesem PC). OBS muss laufen.",
    "OBS einrichten": "Ändert in den Einstellungen von OBS nur eines: Der WebSocket-Server geht an. OBS muss dafür einmal "
                      "geschlossen sein. Danach öffnet Fog Scout OBS und verbindet sich.",
    "Einrichtung in OBS:": "Gilt mit dem nächsten Klick auf „OBS einrichten“. Das eigene Profil „Fog Scout“ hat eine eigene "
                           "Szenensammlung. OBS wechselt mit DBD dorthin und danach zurück, nie während einer Aufnahme oder eines Streams.",
    "Zurück zu meiner OBS-Einrichtung": "OBS nutzt wieder das Profil und die Szenensammlung von vorher. Das Profil „Fog Scout“ "
                                        "bleibt in OBS liegen, löschen kannst du es dort.",
    "obsproject.com öffnen": "Öffnet die Download-Seite von OBS im Browser. Fog Scout lädt und installiert nichts.",
    "Verbindung testen": "Verbindet sich einmal mit OBS und zeigt Version, Aufnahmezustand, Wiederholungspuffer "
                         "und ob der Aufnahmeordner erreichbar ist.",
    "Aufnahmeordner wählen …": "Ordner, in den die Runden kommen – z. B. auf der externen Platte. Gemerkt wird das "
                               "Laufwerk, nicht der Buchstabe: bekommt die Platte einen anderen, findet das "
                               "Programm den Ordner trotzdem.",
    "Killer würfeln":
        "Wählt zufällig einen Killer – keiner kommt zweimal, bevor alle einmal dran waren. Nur eine Anzeige, im "
        "Spiel wird nichts gewählt.",
    "Killer-Perks würfeln":
        "Wählt zufällig vier Killer-Perks aus allen Perks des Spiels.",
    "Survivor-Perks würfeln":
        "Wählt zufällig vier Survivor-Perks aus allen Perks des Spiels.",
    "OBS-Szene mit dem Spiel wechseln":
        "Schaltet OBS beim Matchbeginn auf deine Match-Szene und danach zurück auf die Lobby-Szene – nur zwischen "
        "den beiden Szenen, die du hier nennst.",
    "OBS mit DBD starten, falls es noch nicht läuft":
        "Startet DBD und ist OBS nicht erreichbar, startet das Programm OBS einmal minimiert im Infobereich – nur, "
        "wenn kein OBS-Fenster offen ist. OBS bleibt offen, wenn DBD beendet wird.",
    "Overlay mit in die Aufnahme":
        "Die Fensteraufnahme enthält das Overlay dieses Programms nicht (eigene Fenster). Mit Häkchen schreibt das "
        "Programm das sichtbare Overlay – Karte, Infos, Systemwerte, Heute, Musik – als Bild in seinen Cache-Ordner "
        "und legt in OBS eine Bildquelle „Fog Scout – Overlay“ darauf an, genau dort, wo das Overlay über dem "
        "DBD-Fenster liegt. Nur zusammen mit „Nur das DBD-Fenster aufnehmen“; bei einer Bildschirmaufnahme ist das "
        "Overlay ohnehin im Bild. Aus: die Quelle wird nur ausgeblendet.",
    "Nur das DBD-Fenster aufnehmen":
        "Das Programm legt in OBS eine Fensteraufnahme „Fog Scout – DBD-Fenster“ an (oben in der laufenden Szene, "
        "auf die Leinwand eingepasst) und stellt sie auf Steam, Epic oder Store um. Aufgenommen wird dann nur das "
        "Spiel – ohne Discord, Benachrichtigungen und ohne das Overlay dieses Programms. OBS nimmt dabei über Windows "
        "auf. Aus: die Quelle wird nur ausgeblendet, deine eigene "
        "Bildschirmaufnahme bleibt unangetastet.",
    "Wiederholungspuffer mit DBD starten und stoppen": "Das Programm startet den Wiederholungspuffer in OBS, sobald "
                                                       "DBD läuft, und stoppt ihn, wenn DBD zu ist – so kostet er "
                                                       "ausserhalb des Spiels nichts und du musst nicht daran denken.",
    "Vorlauf aus dem OBS-Wiederholungspuffer sichern":
        "Läuft in OBS der Wiederholungspuffer, wird er beim Map-Banner gespeichert – der Anfang (Spawn) fehlt dann "
        "nicht, aber die Datei enthält auch Lobby und Ladebildschirm. Seit 1.5.5 standardmässig aus (Wunsch des "
        "Nutzers: nur die Runde). Die Datei liegt als „(Vorlauf)“ neben der Runde.",
    "Vorlauf und Runde zu einer Datei zusammenfügen": "Nach der Runde hängt ffmpeg den Vorlauf vorne an die Aufnahme "
                                                      "– ohne Neukodierung, in Sekunden. Seit 1.5.5 standardmässig "
                                                      "aus: Am PC des Nutzers lief der Rundenteil der zusammengefügten "
                                                      "Datei zu schnell. Klappt es nicht, bleiben beide Dateien liegen.",
    "Aufnahmen einrichten …": "Öffnet die Einstellungen für die Aufnahmen (Ordner, Verbindung).",
    "Qualität verbessern …": "Was die Aufnahme unscharf macht und wie OBS am besten eingestellt wird – was eine "
                             "Anfrage setzen kann (Ausgabeauflösung, Bildrate, einfache Aufnahmequalität), stellt "
                             "„In OBS einstellen“ ein, die alten Werte werden gemerkt.",
    "OBS-Werte zurücksetzen": "Stellt die OBS-Werte von vor „In OBS einstellen“ wieder her.",
    "Verbindung prüfen …": "Ein Fenster führt durch alles: Ordner, Ton, Verbindung und eine Probeaufnahme.",
    "Probe aufnehmen": "OBS nimmt höchstens fünf Sekunden auf. Fog Scout prüft die Datei und löscht sie wieder.",
    "Farming-Runden im Unterordner „Farming“ ablegen": "Runden, die das Programm als Farming erkennt (Crossplay aus "
                                                        "oder die Farming-Region), landen im Unterordner „Farming“ "
                                                        "des Aufnahmeordners statt zwischen den normalen Runden. "
                                                        "Clips gehen immer in den Ordner „Clips“.",
    "Editor-Projekte automatisch speichern": "Der grosse Editor speichert sein Projekt von selbst (1,5 s nach einer "
                                              "Änderung, nie während du ziehst) – mit Sicherungen und einer lokalen "
                                              "Kopie, falls die Projektdatei nicht schreibbar ist. Aus: nur Strg+S "
                                              "schreibt das Projekt; dazwischen hält der Editor einen lokalen "
                                              "Wiederherstellungsstand.",   # 1.18.1
    "Abspielen": "Spielt die markierte Aufnahme im Standard-Videoplayer ab.",
    "Im Explorer zeigen": "Öffnet den Explorer mit der markierten Datei.",
    "Behalten": "Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. Nochmal "
                "drücken hebt es auf.",
    "Nicht mehr behalten": "Eine behaltene Aufnahme wird nie fürs Aufräumen gelöscht, wenn die Platte Platz braucht. "
                           "Nochmal drücken hebt es auf.",
    "Aufnahme löschen": "Löscht die markierte Aufnahme (und ihren Vorlauf) von der Platte – nach Rückfrage.",
    "Aufnahmeordner öffnen": "Öffnet den Aufnahmeordner im Explorer.",
    # 1.15: the recording card
    "Aufnahme starten": "Startet jetzt eine Aufnahme von Hand – auch ausserhalb einer Runde. Sie läuft, bis du "
                        "sie stoppst oder DBD beendet wird; ein Map-Banner benennt sie. Hotkey einstellbar.",
    "Aufnahme stoppen": "Beendet die laufende Aufnahme jetzt (bei einer Runde ohne Nachlauf) und legt sie in den "
                        "Aufnahmeordner.",
    "Pause": "Hält die laufende Aufnahme an; „Fortsetzen“ setzt sie in derselben Datei fort. Marken "
             "bleiben an ihrer Stelle.",
    "Fortsetzen": "Setzt die pausierte Aufnahme fort.",
    "Clip speichern (F8)": "Wie F8: speichert die letzten Sekunden als Sofort-Clip "
                           "(Länge unter Einstellungen → Aufnahmen) und setzt eine Marke, falls eine Aufnahme läuft.",
    "Marke setzen": "Merkt diesen Moment in der laufenden Aufnahme (⚑) – der Clip-Editor springt später dorthin. "
                    "Ohne Sofort-Clip.",
    "mit kurzer Meldung": "Zeigt beim Sofort-Clip (F8) unten rechts ein kleines Hinweisfenster – „Clip wird "
                          "gespeichert …“ und danach „Clip gespeichert“ bzw. warum nicht. Auch im Spiel, ohne Ton; "
                          "nimmt nie den Fokus.",
    "Grenzen oben und unten in den schwarzen Balken": "In jedem schwarzen Balken (links und rechts) eine Linie oben "
                                                       "und eine unten: Karte, Systemwerte, Heute und Musik bleiben "
                                                       "dazwischen – z. B. frei für eine FPS-Anzeige oder "
                                                       "Benachrichtigungen. Die Karte wird bei Bedarf kleiner.",
    "Links und rechts gleich": "Eine Linie ziehen bewegt die gleiche Linie im anderen Balken mit.",
    "Karten im selben Balken gleich breit":
        "Die Karten, die im selben schwarzen Balken stehen, werden so breit gezeichnet wie die breiteste von ihnen – "
        "untereinander ergeben sie eine Spalte mit bündigen Rändern.",
    "Zu einer Spalte zusammenführen":
        "Heute unter die Systemwerte, die Musik unter Heute, alle gleich breit – eine Spalte im Balken der "
        "Systemwerte. Rückgängig mit Strg+Z.",
    "Grenzen zurücksetzen": "Setzt alle vier Linien auf 8 % vom Rand zurück.",
    "Clip abspielen": "Spielt den markierten Clip im Standard-Player von Windows ab.",
    "Clip im Editor öffnen …": "Öffnet den markierten Clip (auch Sofort-Clips von F8) im Clip-Editor: kürzen, "
                               "zensieren, Ton mischen. Gespeichert wird ein neuer Clip, der alte bleibt.",
    "Clip im Explorer zeigen": "Öffnet den Explorer mit dem markierten Clip.",
    "Clip löschen": "Löscht den markierten Clip von der Platte – nach Rückfrage. Nur Dateien, die das Programm "
                    "selbst angelegt hat.",
    "Clips-Ordner öffnen": "Öffnet den Ordner „Clips“ neben den Aufnahmen im Explorer.",
    "Clip bearbeiten …": "Öffnet den Clip-Editor für die markierte Aufnahme: Vorschau, Zeitleiste mit Marken, Start/Ende "
                        "setzen, Ausschnitt als MP4 in den Ordner „Clips“ speichern.",
    "Drehen": "Dreht die angezeigte Karte um 90° im Uhrzeigersinn (für jede Map gemerkt). Der Map-Name "
                "darüber bleibt aufrecht, die Zahlen in der Karte drehen sich mit.",
    "Scannen": "Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen – falls die "
               "automatische Erkennung das Banner verpasst hat.",
    "Map wählen …": "Zur Seite Maps: eine Map von Hand anzeigen (Doppelklick oder „Anzeigen“). Beim nächsten "
                    "Match übernimmt die automatische Erkennung wieder.",
    "Bild hinzufügen …": "Eigenes Kartenbild für diese unbekannte Map anlegen – Name und Realm sind schon "
                         "eingetragen, der Hintergrund wird automatisch entfernt.",
    "Zuordnen …": "Der gelesene Name gehört zu einer vorhandenen Map (z. B. anders geschrieben)? Einmal "
                  "zuordnen – danach wird er automatisch erkannt.",
    "Falsch erkannt": "Die erkannte Map stimmt nicht: Karte ausblenden, Timer zurücksetzen, die Runde wird nicht "
                      "gezählt. Geht auch im Spiel mit dem Hotkey (Standard Strg+Alt+X).",
    "Stimmt": "Die Map stimmt – Hinweis „unsicher“ ausblenden.",
    # maps tab
    "Server-Tab öffnen": "Zur Seite Server: festlegen, in welchen Regionen DBD Matches sucht.",
    "Farming prüfen …": "Öffnet die Statistik-Übersicht mit der Zeile, die sagt, warum diese Runden nach Farming "
                        "aussehen – dort markieren oder ignorieren.",
    "Match-Daten einrichten …": "Öffnet die Anleitung: Schritt für Schritt zu Kills, Entkommen und Bloodpoints in der Statistik.",
    "Einrichten …": "Zu Einstellungen → Match-Daten → Offizielle Match-Daten: einmal das Userscript in den Browser, "
                    "danach zählen Kills, Entkommen und Bloodpoints in der Statistik.",
    "Weitere 100 Runden anzeigen": "Die Liste zeigt die neuesten 100 Runden der Auswahl; jeder Klick hängt 100 "
                                   "ältere an.",
    "Exportieren …": "Öffnet das Export-Fenster: Zeitraum (auch von–bis), Rolle, Killer, Map, Region, Spalten nach Wahl "
                     "– als CSV für Excel oder als Textliste in die Zwischenablage. Die Filter der Statistik sind "
                     "vorbelegt.",
    "In Zwischenablage kopieren": "Kopiert die Runden in der gewählten Form (CSV oder Textliste) in die Zwischenablage – "
                                  "zum Einfügen in Discord, Excel oder einen Editor.",
    "Als Datei speichern …": "Speichert die Runden als Datei: CSV (Semikolon, UTF-8 mit BOM – Excel öffnet sie direkt) "
                             "oder Textliste (.txt).",
    "Schliessen": "Schliesst das Fenster.",
    "Custom Games einschliessen": "Aus: Custom Games (eigene Lobbys, Bots) bleiben draussen.",
    "Farming-Runden einschliessen": "Aus: Farming-Runden (Crossplay aus bzw. Farming-Region) bleiben draussen.",
    "CSV-Datei (Excel)": "Eine Zeile je Runde, Spalten durch Semikolon getrennt, mit Kopfzeile.",
    "Installation prüfen": "Prüft, ob alles da ist und läuft: Programmdateien, Kartenbilder, Bibliotheken, alle Module, "
                           "Telemetrie aus, Texterkennung, ffmpeg, Qt – derselbe Selbsttest wie bei jedem Build. Läuft "
                           "als eigener Prozess, Ergebnis im Log.",
    "Alles sichern (ZIP) …": "Packt Runden, Match-Daten, die Einstellungen (ohne Passwörter und PC-eigene Werte), "
                             "eigene Kartenbilder und den Banner-Korpus in eine ZIP-Datei – zum Aufbewahren oder für "
                             "einen anderen PC. Aufnahmen und Logs bleiben draussen.",
    "Aus Sicherung wiederherstellen (ZIP) …": "Führt eine Sicherung von „Alles sichern“ mit den jetzigen Daten "
                                              "zusammen: Runden, Match-Daten, Kartenbilder und Banner, die fehlen, "
                                              "kommen dazu – Vorhandenes bleibt, wie es ist. Zeigt vorher, was dazukommt. "
                                              "Die Einstellungen der Sicherung nur auf eigene Rückfrage.",
    "JSON (für eigene Auswertungen)": "Eine Liste mit einem Objekt je Runde, die Spaltentitel als Schlüssel – für "
                                      "eigene Auswertungen (Python, Tabellen, jq).",
    "Textliste (eine Zeile je Runde)": "Eine Zeile je Runde, die gewählten Spalten mit „ · “ getrennt, ohne Kopfzeile – "
                                       "zum Einfügen in einen Chat.",
    "Alle Einstellungen zurücksetzen": "Setzt jede Einstellung auf die Auslieferung zurück (Overlay, Hotkeys, Erkennung, "
                                       "Server-Auswahl im Programm …). Runden, Match-Daten und eigene Bilder bleiben; "
                                       "das Programm startet danach neu. Vorher sichern: „Einstellungen exportieren“.",
    "Kartenbild hinzufügen …": "Eigenes Bild für eine Map wählen: vorhandenes Bild ersetzen oder neue Map "
                               "anlegen. Rand und Hintergrund werden automatisch entfernt.",
    # overlay tab
    "Für diese Map zurücksetzen": "Entfernt eigene Grösse und Drehung der angezeigten Map – danach gilt wieder "
                                  "der Schieberegler für alle Maps.",
    "Zurücksetzen": "Position wieder auf „automatisch“ stellen (auf Ultrawide im linken schwarzen Rand).",
    "Karte im schwarzen Rand halten":
        "Auf breiten Monitoren bleibt die Karte im schwarzen Balken, in dem sie liegt, und wird bei Bedarf "
        "verkleinert. Mitten über dem Spiel platziert gilt keine Begrenzung. Ohne schwarze Balken neben dem "
        "Spielbild (16:9, z. B. 1920×1080) sind die Balken-Optionen ausgegraut.",
    "Nur zeigen, wenn DBD das aktive Fenster ist": "Karte ausblenden, solange ein anderes Fenster "
                                                   "(Browser, Discord …) im Vordergrund ist.",
    "Map-Namen über der Karte anzeigen": "Zusätzliche Namenszeile über der Karte – die meisten Kartenbilder "
                                        "tragen den Namen schon selbst.",
    "Rundentimer unter der Karte anzeigen": "Zeit seit dem Einblenden der Karte, gross unter der Karte.",
    "Transparenter Rand um die Karte": "Aus: Karte liegt auf einem dunklen Rechteck – besser lesbar über hellen "
                                       "Spielszenen.",
    # detection tab
    "Map beim Match-Start automatisch erkennen": "Liest das Map-Banner am Match-Anfang und blendet die "
                                                 "passende Karte ein. Aus: Map nur von Hand wählen.",
    "Overlay ausblenden, sobald ich nicht mehr in der Runde bin":
        "Blendet die Karte nach der Runde aus (Ergebnisbildschirm, Lobby, Ladebildschirm, DBD beendet).",
    "Overlay pausieren, solange ein DBD-Menü offen ist":
        "Karte verschwindet, solange der Mauszeiger im Spiel sichtbar ist (ESC-Menü), und kommt danach "
        "wieder.",
    "Punkte der Score Events oben rechts zählen":
        "Liest im Match die Score Events oben rechts (Name, Punkte, Kategorie am Symbol, Füllstand des Rings) und "
        "zählt jede einmal – die Punkte je Kategorie stehen danach bei der Runde.",
    "Auch erkennen, wenn andere Fenster über DBD liegen":
        "Fensteraufnahme wie bei OBS: erkennt das Banner auch, wenn DBD verdeckt ist. Nur solange DBD im "
        "Hintergrund ist.",
    "Banner jeder Erkennung für „Erkennung prüfen“ sammeln":
        "Speichert bei jeder erkannten Map den Ausschnitt um die Banner-Linie (Name und Realm) im Datenordner unter corpus/, "
        "höchstens 300 Stück – die Grundlage für „Erkennung prüfen“. Der Ausschnitt kann den linken HUD-Rand mit Spielernamen "
        "zeigen; er bleibt auf diesem PC.",
    "Erkennung prüfen":
        "Liest alle gesammelten Banner mit der Erkennung neu und zählt, wie viele wieder die gespeicherte Map ergeben – "
        "nach einem Update oder einer geänderten Spielsprache. Läuft im Hintergrund, Ergebnis im Log.",
    "Korpus exportieren …":
        "Packt alle gesammelten Banner mit ihren Angaben in eine ZIP-Datei – z. B. um sie für die Tests des Projekts "
        "weiterzugeben. Vorher die Bilder ansehen: sie können Spielernamen zeigen.",
    "Korpus-Ordner öffnen": "Öffnet den Ordner corpus/ im Datenordner.",
    "Debug-Bilder speichern": "Speichert gelesene Banner und verkleinerte Bilder der Runde im Ordner debug/ – "
                                              "nur zur Fehlersuche, kostet Speicherplatz.",
    "Bildschirm jetzt scannen": "Sucht sofort auf dem ganzen Bildschirm nach einem Map- oder Realm-Namen.",
    "Diagnose kopieren": "Kopiert technische Infos (Fenster, Overlay, letzte Rundenende-Prüfungen) in die "
                         "Zwischenablage – zum Weitergeben bei Problemen.",
    # server tab
    "Ping messen": "Misst den Ping zu allen AWS-Regionen (UDP-Beacon von Amazon GameLift).",
    "Auswahl anwenden": "Nur die ausgewählten Regionen erlauben – trägt die übrigen in die Windows-hosts-Datei "
                        "ein (fragt nach Administratorrechten).",
    "Alles freigeben": "Entfernt die Einträge des Programms aus der hosts-Datei – alle Regionen wieder "
                       "erlaubt.",
    # log tab
    "Leeren": "Log-Anzeige leeren (die Log-Datei bleibt).",
    "Log-Datei öffnen": "Öffnet fogscout.log mit allen Details.",
    # settings tab
    "Farbthema „Kartentisch“": "Ein eigener Look: dunkelgrüne Flächen, papierfarbene Schrift, bernsteinfarbener "
                               "Akzent. Ein Farbfeld oben wählt wieder den normalen Look mit dieser Farbe.",
    "Dark Mode": "Dunkle oder helle Darstellung des Steuerfensters.",
    "Standard": "Alle Hotkeys auf die Voreinstellung zurücksetzen.",
    "Beim Minimieren in den Infobereich":
        "Minimieren versteckt das Fenster im Infobereich; Doppelklick auf das Symbol holt es zurück.",
    "Eigenes Dateifenster":
        "Fog Scout nimmt sein eigenes Fenster statt dem von Windows, wenn du eine Datei speicherst oder einen Ordner "
        "wählst. Mit Administratorrechten nimmt es immer das eigene.",
    "Mit Windows starten":
        "Startet das Programm bei der Anmeldung im Infobereich.",
    "Beim Start Updates installieren":
        "Holt beim Start über die Verknüpfung den neuen Stand von GitHub. Eigene Änderungen werden nie "
        "überschrieben.",
    "Jetzt nach Updates suchen": "Fragt GitHub, ob es eine neue Version gibt (nur bei diesem Klick). Installiert "
                                 "wird erst mit „Aktualisieren und neu starten“.",
    "Aktualisieren und neu starten": "Beendet das Programm und startet es über start.bat neu – dabei wird das "
                                     "Update installiert. Die installierte Version lädt das Setup, prüft es per "
                                     "SHA-256 und fragt vor dem Installieren.",
    "Als Montage öffnen …": "Öffnet die markierten Runden bzw. Clips nacheinander im grossen Editor – als eine "
                             "Montage (mehrere markieren: Strg- oder Umschalt-Klick).",
    "Alle Runden löschen …": "Löscht alle gespeicherten Runden (Datei rounds.jsonl) – nach einer Rückfrage, "
                              "vorher kommt eine Kopie in den Ordner backup.",
    "Runde löschen": "Entfernt die markierte Runde aus der Statistik – z. B. eine Map, die mitten im Match falsch "
                     "erkannt wurde. Fragt vorher nach.",
    "Stats-Seite öffnen, wenn DBD beendet wird":
        "Schliesst du DBD nach mindestens einer Runde, öffnet das Programm stats.deadbydaylight.com im Browser. Das "
        "Userscript speichert dann die letzten 30 Matches, das Programm liest sie ein und löscht die Datei. Nie "
        "während DBD läuft.",
    "Anleitung öffnen": "Führt Schritt für Schritt durch das Einrichten der Match-Daten. Sie merkt sich, wo du bist.",
    "Skript installieren": "Öffnet das Skript in deinem Browser, von der Seite von Fog Scout auf GitHub. Tampermonkey fragt "
                           "dann, ob du es installieren willst. Fog Scout lädt es nie selbst. Solange DBD läuft, öffnet "
                           "sich nichts.",
    "Skript kopieren": "Kopiert das Userscript in die Zwischenablage. In Tampermonkey „Neues Skript erstellen“, "
                       "alles ersetzen und speichern. Es liest nur die Match-Liste, die die Seite selbst lädt – "
                       "keine Konto- oder Login-Daten – und schickt nichts irgendwohin.",
    "Alle Matches neu speichern":                                                                   # 1.8.52
        "Öffnet die Stats-Seite so, dass das Userscript ihre letzten 30 Matches noch einmal speichert, auch wenn "
        "keines neu ist – nach einer Neuinstallation oder wenn die Datei verloren ging.",
    "Aufbau der Match-Daten speichern":
        "Öffnet die Stats-Seite so, dass das Userscript einmal den Aufbau ihrer Match-Daten im Download-Ordner "
        "speichert: nur Feldnamen und Arten, keine Werte. Damit lässt sich entscheiden, welche Daten das "
        "Programm zusätzlich auswerten könnte.",
    "Meldung, wenn Match-Daten eingelesen und gelöscht wurden":
        "Zeigt unten rechts kurz, wie viele Matches gelesen wurden und dass die Datei gelöscht ist – nicht, solange "
        "DBD im Vordergrund ist. Im Log steht es immer.",
    "Rechner": "Öffnet den Rechner: Reparatur-, Heil- und andere Zeiten aus Perks, Items und Add-ons.",
    "Stats-Seite öffnen": "Öffnet stats.deadbydaylight.com jetzt. Mit installiertem Userscript kommen die Matches "
                          "gleich danach an.",
    "Namen kopieren": "Kopiert den Discord-Namen. In Discord unter „Freunde hinzufügen“ einfügen.",
    "Discord-Profil öffnen": "Öffnet das Discord-Profil im Browser. Du musst dort bei Discord angemeldet sein.",
    "Fehler melden": "Öffnet das Formular für Fehler auf GitHub im Browser. Fog Scout sendet selbst nichts. Der Text aus "
                     "„Diagnose kopieren“ (Seite Log) hilft beim Suchen.",
    "Idee oder Feedback": "Öffnet das Formular für Ideen und Feedback auf GitHub im Browser. Fog Scout sendet selbst nichts.",
    "Alle löschen": "Alle eigenen Map-Zuordnungen löschen (die Namen werden dann wieder als unbekannt "
                    "gemeldet).",
    "Datenordner öffnen": "Öffnet den Ordner mit Einstellungen, Runden, Log und Sicherungen im Explorer.",
    "Karten-Ordner öffnen": "Öffnet den Ordner mit den mitgelieferten Kartenbildern.",
    # dialogs
    "Bild wählen …": "PNG, JPG, WebP oder GIF auswählen – zum Beispiel ein Original mit Hintergrund.",
    "Bild einer vorhandenen Map ersetzen": "Dein Bild ersetzt das mitgelieferte Bild dieser Map (bzw. dieses "
                                           "Layouts). Löschen stellt das Original wieder her.",
    "Neue Map (fehlt im Programm)": "Legt eine neue Map an. Sie wird erkannt, wenn der Name so geschrieben ist "
                                    "wie im Map-Banner.",
    "Ordner öffnen": "Öffnet den Ordner user_maps mit deinen eigenen Kartenbildern.",
    "Eigenes Bild löschen": "Löscht dein Bild für die gewählte Map – danach gilt wieder das mitgelieferte.",
    "Speichern": "Bild umwandeln und speichern; die Karte wird sofort angezeigt.",
    "Abbrechen": "Schliessen, ohne etwas zu ändern.",
    "Aufnahme schon am Ladebildschirm starten": 'Das Map-Banner kommt erst einige Sekunden nach dem Spawn. Mit diesem Häkchen startet die Aufnahme schon, wenn nach der Lobby der Ladebildschirm kommt – ohne Lobby, mit Spawn. Das Banner benennt die Aufnahme danach. Kommt nach dem Laden 3 Minuten lang kein Banner, endet die Aufnahme und heisst „Unbekannte Map“. Führt das Laden zurück in die Lobby, endet sie als „Match nicht gestartet“.',
    'F8 speichert die letzten Sekunden als Sofort-Clip': 'F8 sichert den Wiederholungspuffer von OBS und legt die letzten Sekunden als MP4 in den Ordner „Clips“ – Bild ohne Neukodierung, in Sekunden. Spur 1 ist die unten gewählte Tonmischung (spielt überall), dahinter liegen die Einzelspuren des Puffers für den Clip-Editor. Der Wiederholungspuffer muss in OBS eingerichtet sein. Die Marke in der Rundenaufnahme setzt F8 weiterhin.',
    'Ton in OBS einstellen, sobald DBD startet:': 'Das Programm legt in der aktuellen OBS-Szene je eine Anwendungs-Audioaufnahme für DBD und Discord an (einmalig) und schaltet die Tonquellen wie gewählt stumm oder laut – beim Start von DBD und bei jeder Änderung hier, auch mitten in der Runde. Aufnehmen tut OBS, das Programm fasst DBD nicht an. Braucht OBS 28 oder neuer.',
    'DBD': 'Ton des Spiels in der Aufnahme.',
    'Discord': 'Ton von Discord (Sprachchat) in der Aufnahme bzw. im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.',
    'Übriger Desktop-Ton': 'Alles, was am PC zu hören ist (Musik, Browser, Systemtöne, auch Discord) – die Quelle „Desktop-Audio“ in OBS. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.',
    'Mikrofon': 'Dein Mikrofon – die Quelle „Mikrofon/AUX“ in OBS bzw. seine Spur im Sofort-Clip. Alle im Gespräch müssen mit der Aufnahme einverstanden sein.',
    'Hintergrund': 'Andere Programme mit eigener Tonquelle in OBS (z. B. Spotify, Browser) im Sofort-Clip – OBS-Spur 5.',
    "Jede Tonquelle auf eine eigene OBS-Tonspur": 'Wie bei Medal: Das Programm weist in OBS jede Tonquelle der Spur 1 (alles – spielt in jedem Player) und ihrer eigenen Spur zu: nur DBD 2, Discord 3, Mikrofon 4, alle anderen Tonquellen in OBS (z. B. Spotify, Browser) 5 = Hintergrund. Der Desktop-Ton von Windows enthält auch DBD und Discord und liegt deshalb nur auf Spur 1. Im Clip-Editor schaltest du jede Quelle an oder aus und regelst ihre Lautstärke; beim Speichern mischt ffmpeg sie zusammen. OBS schreibt die Spuren nur im Ausgabemodus „Erweitert“ mit Audiospur 1 bis 5 angehakt (MKV oder MP4, nicht FLV); das Programm prüft das beim DBD-Start und meldet es, ändert aber nichts am OBS-Profil. Aus = Spuren bleiben, wie sie in OBS stehen.',
    'Spiel': 'Nur der Ton von DBD im Sofort-Clip.',
    'Als Farming markieren': 'Markiert alle genannten Runden als Farming-Runden (und nicht mehr als Custom Game); ihre Aufnahmen wandern in den Ordner „Farming“. Einzeln zurück: „Farming an/aus“ unter „Letzte Runden“.',
    'Ignorieren': 'Diese Runden nicht mehr vorschlagen – sie bleiben, wie sie sind.',
    'Alle als Farming': 'Markiert alle Runden der Liste als Farming-Runden (mit Rückfrage) – wie „Ist Farming“ für jede.',
    'Alle ignorieren': 'Keine der Runden der Liste mehr vorschlagen – sie bleiben, wie sie sind.',
    'Ist Farming': 'Die markierten Runden der Liste sind Farming-Runden (und kein Custom Game mehr); ihre Aufnahmen wandern in den Ordner „Farming“. Zurück: „Farming an/aus“ unter „Letzte Runden“.',
    'Kein Farming': 'Die markierten Runden der Liste sind normale Runden – sie bleiben, wie sie sind, und werden nie wieder vorgeschlagen.',
    # 1.14: the overview's card "Schnell ein/aus" (overview.switches)
    "Loadouts der Mitspieler": "Im Match einmal Esc drücken – Fog Scout liest die Loadouts der anderen Survivor (als Killer ihre "
        "Opfergaben) aus dem Bild des Menüs und zeigt sie danach neben ihnen. Nichts wird gespeichert oder gesendet.",
    "Karte zeigen": "Zeigt oder verbirgt die Karte.",
    "Minimal": "Nur Karte, Map-Name und Rundenzeit. Loadouts kannst du dazuschalten.",
    "Alles": "Dazu Statistik, Aufnahmen, Rechner, Timer, 1v1, Server und mehr im Spiel.",
    "Rundenzeit zeigen": "Rundentimer unter der Karte anzeigen",
    "Automatische Erkennung":
        "Erkennt die Map beim Match-Start am Banner und blendet die Karte ein. Aus: nur noch von Hand (Scannen, "
        "Map wählen). Dasselbe Häkchen steht unter Einstellungen → Erkennung.",
    "Aufnahmen mit OBS":
        "OBS nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine "
        "F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.",
    "Aufnahmen mit Fog Scout":
        "Fog Scout nimmt jede Runde auf: Start beim Map-Banner, Stopp beim Rundenende. Aus: keine neue Aufnahme und keine "
        "F8-Clips – eine laufende Aufnahme endet normal mit der Runde. Alles Weitere unter Einstellungen → Aufnahmen.",
    "Lobby-Meldung":
        "Ton und Hinweisfenster, sobald DBD eine Lobby gefunden hat. Die Erinnerung beim Countdown und „nur wenn DBD "
        "nicht vorne ist“ bleiben unter Einstellungen → Meldungen.",
    "Systemwerte im Spiel":
        "Die Karte mit CPU-/GPU-Temperatur, Last und Speicher im schwarzen Balken. Einschalten bringt sie an die "
        "Position, an der sie zuletzt stand; Position und Zeilen unter Overlay → Systemwerte.",
    "„Heute“ im Spiel":
        "Die Karte „Heute“ im Spiel: Runden, Spielzeit, Ø Kills/Entkommen, Uhrzeit. Position unter Overlay → Heute.",
    "Musik im Spiel":
        "Die Musikkarte „Läuft gerade“ im Spiel (Titel, Interpret, Cover aus der Windows-Mediensteuerung). Position "
        "und Aussehen unter Overlay → Musik.",
    "Spotify „Als nächstes“":
        "Die Liste „Als nächstes“ aus Spotify in der Musikkarte. Client-ID und Anmeldung unter Einstellungen → "
        "Verbindungen → Spotify.",
    "YouTube-Upload":
        "Neue Clips (F8, Editor) gehen von selbst auf YouTube. Aus: nichts Neues wird eingereiht – was schon in der "
        "Warteschlange steht, lädt fertig; Runden lädst du weiter per Rechtsklick hoch. Einstellungen → "
        "Verbindungen → YouTube.",
    # Aufnahmen nachtragen, Marken-Clips, Platz-Prognose, GitHub-Limit
    'Aufnahmen nachtragen …':
        'Sucht im Aufnahmeordner (und in „Farming“) nach Videos der letzten 30 Tage, die in keiner Aufnahme stehen – z. B. OBS-eigene Namen oder Reste nach einem Absturz – und übernimmt sie nach einer Rückfrage als Aufnahmen ohne Map. Nichts wird umbenannt oder gelöscht.',
    'Marken-Clips abbrechen':
        'Hält „Marken als einzelne Clips speichern“ nach dem Clip an, der gerade geschnitten wird; fertige Clips bleiben.',
    'Marken als einzelne Clips speichern':
        'Schneidet zu jeder F8-Marke der Runde einen Clip (Länge wie der Sofort-Clip, bis zur Marke, ohne neu zu kodieren) in den Ordner „Clips“. Marken, deren Clip schon da ist, werden übersprungen.',
    # FSC-0012: the two signs above the navigation
    "Seite zurück": "Zurück zur Seite und zum Bereich davor (Alt+Links oder die Zurück-Taste der Maus).",
    "Seite vor": "Wieder vorwärts, nach einem Zurück (Alt+Rechts oder die Vorwärts-Taste der Maus).",
}
_PREFIX = [("Hintergrund entfernen", "Macht Dunkelblau (#282a42) und Graulila (#535781) der "
            "Community-Karten transparent, schneidet den gleichfarbigen Rand ab und bringt das Bild auf "
            "1280 px Höhe.")]


def tip_for_label(text: str):
    """Info text for a (translated) label – the table is keyed by the German label."""
    key = source(text, TIPS)
    if key in TIPS:
        return _(TIPS[key])
    for prefix, tip in _PREFIX:
        if key.startswith(prefix):
            return _(tip)
    return None


def _resolver(text):
    """The text now: tooltips of buttons whose label changes are callables."""
    return lambda: (text() if callable(text) else text) or ""


TIPPABLE = (ui.Button, ui.Checkbutton, ui.Radiobutton)


def attach_all(root, lookup=None):
    """Tooltip for every button/checkbox below ``root`` that has none yet.
    ``lookup(widget)`` may return a text/callable for widgets not covered by the label table."""
    count = 0
    stack = [root]
    while stack:
        w = stack.pop()
        stack.extend(w.winfo_children())
        if not isinstance(w, TIPPABLE) or getattr(w, "_dbdms_tip", None):
            continue
        text = lookup(w) if lookup else None
        if text is None:
            text = tip_for_label(str(w.cget("text")))
        if text:
            w._dbdms_tip = _resolver(text)
            count += 1
    return count


def missing(root):
    """Buttons/checkboxes without a tooltip (labels) – used by the test to keep the table complete."""
    out, stack = [], [root]
    while stack:
        w = stack.pop()
        stack.extend(w.winfo_children())
        if isinstance(w, TIPPABLE) and not getattr(w, "_dbdms_tip", None):
            out.append(str(w.cget("text")))
    return out
