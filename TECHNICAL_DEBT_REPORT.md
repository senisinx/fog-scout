# Fog Scout – Technical Debt Report (Stand 1.57.153, 04.12.2026)

Teil des Audits „Comprehensive Testing, Code Quality & Technical Debt“. Zugehörig: `TESTING_REPORT.md`,
`FINAL_AUDIT_REPORT.md`. Alle Zahlen stammen aus Skripten, die in dieser Runde gelaufen sind (AST-Auswertung von
`fogscout/*.py` ohne die Übersetzungstabellen `i18n_*.py`); nichts ist geschätzt.

Priorität: **P0** Datenverlust/schwere Abstürze · **P1** fragile Kernfunktion, ernstes Wartungsrisiko ·
**P2** technische Schuld mit Folgerisiko · **P3** Aufräumen.

## Kurzfassung

- **Kein P0, kein P1 mit bestätigtem Fehlverhalten.** Die Stellen, an denen Daten verloren gehen könnten (Verlauf,
  Einstellungen, Projekte, Indizes, Sicherungen), schreiben atomar über `fsops` und sind mehrfach geprüft worden;
  drei Fuzz-Läufe dieser Runde fanden dort nichts.
- Die Schuld liegt in der **Struktur**, nicht in der Korrektheit: wenige sehr große Funktionen und Klassen tragen den
  Kern (Erkennungsschleife, Controller, Editor). Sie sind gut getestet, aber teuer zu ändern.
- Behoben in dieser Runde: fünf kleine Robustheitslücken (P2/P3, siehe unten). Bewusst **nicht** umgebaut:
  `worker._run` und der `App`-Controller – das Risiko eines Umbaus ohne Spielbilder und ohne laufendes DBD ist
  größer als der Nutzen (Projektregel: „Fehlalarme sind schlimmer als verpasste Erkennungen“).

## Kennzahlen

| Größe | Wert |
|---|---|
| Module in `fogscout/` (ohne `i18n_*`) | 167, 77 650 Codezeilen |
| Funktionen/Methoden | 5 399 |
| … ab 100 Zeilen / ab 200 Zeilen | 32 / 11 |
| … mit ≥ 30 / ≥ 50 Verzweigungen | 58 / 23 |
| Klassen mit ≥ 60 Methoden | 11 |
| Methoden der `App` über alle Mixins (`app*.py`) | 917 |
| verschiedene `self.<attribut>`-Zuweisungen in `app*.py` | 832 |
| `except`-Zweige gesamt / davon breit (`Exception`) / davon nur `pass` | 895 / 245 / 42 |
| `global`-Anweisungen | 18 (alle Caches bzw. einmalige Initialisierung) |
| Funktionen, die nirgends sonst genannt werden | 1 (`app_loadouts._loadouts_killer`) |
| Funktionen, die nur Tests/Tools nennen | 25 |
| Funktionskörper, die wörtlich doppelt vorkommen (≥ 8 Zeilen) | 3 Paare |
| TODO/FIXME/HACK/XXX im Code | 0 |
| bare `except:` | 0 |
| pyflakes | sauber |

## Befunde

### TD-01 · P1 (Wartungsrisiko) · `worker.DetectionWorker._run` – 700 Zeilen, ~309 Verzweigungen
- **Wo:** `fogscout/worker.py:415`.
- **Was:** Eine Methode enthält die ganze Erkennungsschleife: Aufnahme, Schwärzen, Banner, Lobby, Rundenende,
  Score-Events, Loadouts, Haken, Debug-Bilder, Raten und Pausen. Sie ist die mit Abstand größte und verzweigteste
  Funktion des Programms (die nächste hat 107 Verzweigungen).
- **Warum problematisch:** Lokale Variablen tragen den Zustand über Hunderte Zeilen; jede neue Erkennung
  (1.57.130–1.57.147 kamen vier dazu) verlängert sie. Eine Änderung an einer Stelle kann eine Bedingung weiter unten
  treffen, ohne dass es im Diff auffällt.
- **Risiko:** Der schlimmste Fehler des Programms (Overlay verschwindet mitten in der Runde) entsteht genau hier.
  Die Tests fangen viel (`test_core`, `test_robustness`, `test_detection_facts`, Simulation mit echten Bildern),
  aber sie prüfen Ergebnisse, nicht jeden Pfad.
- **Empfehlung:** Nicht in einem Zug umbauen. Schrittweise je einen in sich geschlossenen Block herausziehen, der
  heute schon eigene Zustandsobjekte hat (`_score_look`, `_learn_icons` sind Vorbilder): zuerst Debug-Bilder und
  Raten/Pausen (kein Einfluss auf Entscheidungen), dann Loadouts/Haken. Vor jedem Schritt die Simulation
  (`--simulate` mit `tests/data`) als Vorher/Nachher-Vergleich der Ereignisfolge. **Nicht umgesetzt** – ohne
  echte Spielbilder dieser Runde und ohne DBD nicht verantwortbar zu prüfen.

### TD-02 · P2 · Der Controller `App`: 917 Methoden, 832 Attribute über 19 Mixins
- **Wo:** `fogscout/app.py` und `app_*.py`.
- **Was:** Die Mixins teilen einen Namensraum. Die Regeln dafür sind gut bewacht (kein Mixin importiert ein anderes,
  keine doppelten Namen – `tests/test_mixins.py`), aber jedes Mixin kann jedes Attribut jedes anderen lesen und
  schreiben; viele Zugriffe laufen über `getattr(self, "…", None)`, weil die Reihenfolge der Initialisierung nicht
  feststeht.
- **Warum problematisch:** Versteckte Abhängigkeiten – wer ein Attribut umbenennt, findet die Leser nur per
  Textsuche. `getattr`-Rückfälle verdecken Tippfehler (ein falsch geschriebener Name liefert still `None`).
- **Risiko:** Mittel. Die Wächter verhindern die groben Fälle; Fehler dieser Art fallen meist erst in der
  Oberfläche auf.
- **Empfehlung:** Keine neue Abstraktion. Bei jeder Änderung an einem Mixin dessen Zustand in **ein** kleines
  Objekt je Thema ziehen (wie `TimerBoard`, `Chase`, `UndoStack` schon zeigen) und `getattr`-Rückfälle durch
  Initialisierung in `__init__` ersetzen. Ein Wächter „kein `getattr(self, "<literal>", …)` für ein Attribut, das
  `App.__init__` setzt“ wäre billig und fände tote Rückfälle.

### TD-03 · P2 · Große Seitenaufbau-Funktionen
- **Wo:** `app_stats._tab_stats` (576 Zeilen), `app_settings._tab_settings` (515), `app_overlay._tab_overlay` (382),
  `app_calc._tab_calc` (255), `app_recordings._tab_recordings` (225).
- **Was:** Je Seite baut eine Funktion alle Bedienelemente auf. Wenig Verzweigung (17–36), aber lang.
- **Risiko:** Niedrig – deklarativer Code, durch `test_uimodel`/`test_screenshots` in beide Richtungen bewacht.
- **Empfehlung:** Nur bei Gelegenheit je Karte eine Funktion (`_tab_stats_filters`, …). Kein eigener Umbau.

### TD-04 · P2 · Wiederherstellung liegengebliebener Projekt-Temp-Dateien ist gebaut und getestet, aber nicht angeschlossen
- **Wo:** `projectsave.leftovers`, `adopt_leftovers`, `restore_copy` (`fogscout/projectsave.py:409–458`).
- **Was:** Die drei Funktionen (Implementierungsplan „Fassung 6“, 4.3/4.5) nennt außer `tests/test_projectsave.py`
  niemand: kein Editor-Code ruft sie auf.
- **Warum problematisch:** Die Tests laufen grün und erwecken den Eindruck, ein beim Absturz mitten im Speichern
  zurückgebliebener Stand werde angeboten bzw. als Sicherung übernommen. Im Programm passiert das nicht.
- **Risiko:** Kein Datenverlust am Projekt selbst (das Speichern ersetzt nie; `write_guarded` legt exklusiv an und
  hält Sicherungen in `backup/editor/`). Es bleibt höchstens eine Temp-Datei liegen, deren Inhalt der Nutzer nicht
  angeboten bekommt.
- **Empfehlung:** Entscheiden: entweder beim Öffnen eines Projekts `adopt_leftovers` aufrufen (macht aus lesbaren
  Resten geschützte „rest“-Sicherungen – das ist die im Plan beschriebene, risikoarme Hälfte) oder die Funktionen
  samt Tests entfernen. **Nicht umgesetzt**, weil die zweite Hälfte („Wiederherstellen“ nur nach Wahl des Nutzers)
  eine Oberfläche braucht – das ist eine Produktentscheidung.

### TD-05 · P2 (behoben) · Gespeicherte Werte wurden an fünf Stellen mit falschem Typ übernommen
Gefunden per Fuzzing, alle nur über eine beschädigte oder von Hand geänderte Datei bzw. eine unerwartete Antwort
erreichbar; behoben mit Regressionstests in `tests/test_fuzz_loaders.py`.

| Ort | Vorher | Jetzt |
|---|---|---|
| `ytupload.Job.from_dict` | `{"rel": 5}` oder `{"size": "x"}` in `youtube_queue` ergab einen Job, an dem der Uploader in **jedem** Takt mit `TypeError` scheiterte; die Warteschlange blieb stehen | ohne `str`-Dateiname kein Job; jedes andere Feld mit falschem Typ startet wie nicht gespeichert |
| `layoutmem.apply` | ein Layout, das kein dict ist (`layouts`, `own_presets`), warf `AttributeError` im Overlay-Takt | ändert nichts |
| `mapnotes.put` | Typprüfung stand im Filter der Comprehension, also **nach** `.items()` – eine Liste warf | leerer Start |
| `spotify.parse_queue` | `"queue": 5` warf `TypeError` (vom Thread abgefangen, aber als „Spotify: Fehler“ gemeldet) | leere Warteschlange |
| `project.from_dict` (Format 1) | ein Clip als dict warf `KeyError` | „kein Projekt“ wie bei jedem anderen kaputten Feld |

### TD-06 · P3 · `project.from_dict` (Format 1) hat keinen Aufrufer im Programm
- **Wo:** `fogscout/project.py:128`. Format 1 liest heute `project.validate` (Feld für Feld); `from_dict` nennen nur
  noch Tests.
- **Empfehlung:** Zusammen mit `to_dict` (wird noch gebraucht, um alte Dateien in Tests zu erzeugen) in die Tests
  verlagern oder entfernen, sobald Format 1 nicht mehr gelesen werden muss. Nicht entfernt – die Tests für das
  Lesen alter Dateien hängen daran.

### TD-07 · P3 · 25 Funktionen, die nur Tests oder Tools nennen
`history.set_role`/`set_killer` (Einzelfall-Hüllen um `set_*_many`), `overlay.clear_frames`,
`projectsave.wait_idle`, `qt_image.wait_saved`, `netwatch.keep_running`, `official._next_bucket`,
`statsclaude.private_words`, `spotify.can_protect`, `appid.window_relaunch`, `uimodel.placed_children`/
`selection_remove`, `qt_theme.pill_style`, `qt_maps.detail_open`, `qt_overlay.focus_on`/`more_open`,
`qt_window.search_index`, `scoreevents.save_templates` (Werkzeug), `whatsnew.release_notes` (CI-Werkzeug) u. a.
Die meisten sind **Testhilfen** („warte, bis gespeichert ist“) oder Werkzeug-Einstiege und damit berechtigt;
`_loadouts_killer` (`app_loadouts.py:197`) nennt gar niemand mehr – seit 1.57.36 liest der Worker das Killer-Menü
selbst. **Empfehlung:** `_loadouts_killer` entfernen; die übrigen bei Gelegenheit einzeln prüfen. Nicht entfernt:
Projektregel „scheinbar toten Code erst nach Prüfung dynamischer Bezüge entfernen“ – die Prüfung per Textsuche
allein reicht dafür nicht.

### TD-08 · P3 · 245 breite `except Exception`, 42 davon nur `pass`
- **Wo:** vor allem `worker` (26), `editorclaude` (13), `app_stats` (12), `app` (11), `diagnose` (10).
- **Einordnung:** Stichproben (Spotify-/YouTube-Thread „never die“, `_say`, Diagnose) sind begründet – ein Thread
  bzw. der Overlay-Takt darf nie sterben, und die meisten melden den Fehler ins Log. Das ist hier Absicht, kein
  Versehen. Der Preis: Programmierfehler in diesen Blöcken zeigen sich nur als Logzeile (TD-05 „YouTube: Fehler –
  TypeError“ ist genau so ein Fall und blieb deshalb unbemerkt).
- **Empfehlung:** Kein Massenumbau. Bei den 42 stillen `pass` je Stelle prüfen, ob wenigstens `log.debug` passt.

### TD-09 · P3 · Wörtlich doppelte Funktionen
- `hostsedit._open_result` = `netwatch._open_result` (33 Zeilen): **Absicht** – beide sind eigenständige
  Admin-Helfer ohne Importe aus dem Paket. Beide Kopien laufen durch dieselben Verhaltenstests
  (`tests/test_elevated.py` `WRITERS`, `tests/test_windows.py`), ein Sicherheitsfix in nur einer Kopie fiele dort
  auf. Kein Handlungsbedarf.
- `charts._font` = `duel._font` (9 Zeilen), `qt_library.take` ≈ `thumbs.take` (8 Zeilen): klein; nach
  `overlay_render` bzw. `thumbs` ziehen, wenn die Dateien ohnehin angefasst werden.

### TD-10 · P3 · Kopplung: `overlay_render` wird 167-mal importiert
`overlay_win32` re-exportiert alle Namen von `overlay_render` (Altlast des Aufteilens, in `CLAUDE.md` vermerkt:
„neuer Code importiert von dort“). Solange beide Wege leben, findet eine Suche nach Aufrufern nicht alle.
**Empfehlung:** die Re-Exporte in einem Schritt entfernen, wenn kein Feature in Arbeit ist (rein mechanisch,
pyflakes findet jeden Rest).

## Was bewusst **nicht** als Schuld zählt

- **Sieben Übersetzungstabellen à ~6 900 Zeilen:** Daten, kein Code; `test_i18n` hält sie vollständig.
- **Lange, erzählende Kommentare mit Versionsnummern:** ungewöhnlich, aber hier das Gedächtnis des Projekts
  (jeder Schwellenwert nennt Messung und Anlass). Sie haben in dieser Runde mehrfach eine falsche Vermutung
  erspart.
- **`uimodel` (Tk-ähnliche API unter Qt):** eine Altlast der Umstellung, aber sie macht die Seitenlogik ohne
  Fenster testbar – der Nutzen überwiegt.

## Priorisierte Empfehlungen

1. **TD-04 entscheiden** (anschließen oder entfernen) – klein, beseitigt einen falschen Eindruck der Tests.
2. **TD-01 in Scheiben** – je Scheibe ein PR mit Simulationsvergleich; zuerst die Teile ohne Einfluss auf
   Entscheidungen.
3. **TD-02:** Wächter gegen `getattr`-Rückfälle auf in `__init__` gesetzte Attribute.
4. **TD-07/TD-06/TD-10:** toter Code und Re-Exporte in einem eigenen Aufräum-PR.

