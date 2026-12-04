# Fog Scout – Testing Report (Stand 1.57.153, 04.12.2026)

Teil des Audits „Comprehensive Testing, Code Quality & Technical Debt“. Zugehörig: `TECHNICAL_DEBT_REPORT.md`,
`FINAL_AUDIT_REPORT.md`. Jede Zahl hier stammt aus einem in dieser Runde ausgeführten Befehl; Nicht-Ausgeführtes
steht ausdrücklich unter „Grenzen“.

## Umgebung

Windows 11 Home 10.0.26300, Python 3.14.5 (`.venv` des Checkouts), pytest 9.2.0, pytest-timeout 2.4.0,
pyflakes 4.1.0. Jeder Lauf mit eigenem `DBDMS_DATA_DIR` im Scratch-Ordner; hosts-Datei, `%LOCALAPPDATA%\FogScout`,
Aufgabenplanung und Netzwerk wurden nicht angefasst (dafür sorgen `tests/conftest.py` und die Tests selbst).

## Teststrategie – was es schon gab

Die bestehende Suite ist umfangreich und folgt klaren Regeln; neue Infrastruktur war **nicht** nötig:

| Ebene | Wie sie heute abgedeckt ist |
|---|---|
| Unit | Reine Logik ohne Qt in eigenen Modulen (`matchend`, `sequence`, `history`, `layout`, `scorecount` …), je eine Testdatei |
| Integration | echte Dateien in `tmp_path` (Verlauf, Indizes, Projekte, Sicherungen), `FakeObs`, `FakeGoogle`, `FakeGitHub`, Simulation des Workers mit echten Spielbildern (`tests/data/`) |
| Regression | `test_audit_mutants.py`, `test_red_team.py`, `test_broken_values.py`, `test_robustness.py`; jede Version nennt ihren Test in `HISTORY.de.md` |
| Edge/Failure | kaputte Werte (`test_broken_values`), Links/Junctions (`test_red_team`, `test_fsprimitives`), Abbruch beim Schreiben (`test_projectsave`, `test_fsops`) |
| GUI | Offscreen-Qt (`test_qt`, `test_uimodel`, `test_screenshots`, Editor-Tests); unter Windows native Teile in `test_windows.py` |
| Wächter | Regeln des Projekts als Tests (`test_guards`, `test_repo_hygiene`, `test_elevated`, `test_mixins`, `test_i18n` …) |
| Infrastruktur | `conftest.py`: eigener Datenordner je Test, Sperre der echten hosts-Datei, Rückstellung von `os.environ` mit Fehlschlag, Abbruch bei halbem PySide6 |

Was fehlte, waren zwei Arten von Prüfung, die diese Runde ergänzt: **breites Fuzzing aller Leser** (bisher je
Leser eine Handvoll ausgesuchter kaputter Werte) und **Messung, ob die Tests veränderte Logik bemerken**.

## Neu in dieser Runde

### `tests/test_fuzz_loaders.py` – 46 Tests, ~20 s, fester Seed
- **Jeder Leser nimmt jeden JSON-Wert** (34 Funktionen, je 150 Werte: Zufallsstrukturen und gültige Projekte mit
  zerstörten Feldern): Projekte (Format 1 und 2–8, Kopf, Montage-Quellen, Zuordnung), Eingaben, Spielereignisse,
  Musik-/Shorts-Spur, Highlights, Claude-Operationen und -Vorlagen, Match-Dateien, Verlauf, Indizes von Aufnahmen
  und Clips, Release-Antwort, Spotify-Warteschlange, Notizen, Timer, Layouts, YouTube-Warteschlange, Datumseingaben.
  Erlaubt ist nur die Ausnahme, die der Aufrufer behandelt (dokumentierter `ValueError`).
- **Binärleser nehmen beliebige Bytes**: HWiNFO-Speicher, IPv4/UDP-Köpfe, UDP-Tabelle (IPv4/IPv6), Eingabedatei.
- **Beschädigte `settings.json`** lädt, hält Bereiche ein (`ui_zoom`), speichert und liest sich gleich zurück.
- **60 seltsame/beschädigte Sicherungs-ZIPs** (Pfade mit `..`, Laufwerk, Großschreibung, Duplikate, kaputte
  Bytes): abgelehnt oder zusammengeführt, nichts landet außerhalb des Datenordners.
- **Fünf Regressionstests** für die gefundenen Fehler (siehe unten), je mit dem konkreten Wert.
- Gegenprobe: dieselbe Datei gegen den unveränderten Stand (`git archive HEAD`) → **7 rot, 39 grün**; mit den
  Fixes 46 grün.

### `tests/test_audit_mutants.py` – 7 neue Tests
Ein kleiner Mutationslauf (je Modul 30 zufällige Ein-Zeilen-Fehler: Vergleich umgedreht, `and`/`or` getauscht,
Konstante verändert; je Fehler die eigene Testdatei des Moduls):

| Modul | bemerkt | Bemerkung |
|---|---|---|
| `matchend` | 20/30 | darunter: `armed and` → `armed or` beim „DBD geschlossen“-Timer beendet die Runde beim ersten Tick ohne Fenster – **unbemerkt** |
| `roundtimer` | 6/8 | Neustart-Grenze 90 s nicht festgenagelt |
| `layoutmem` | 14/30 | Undo je Geste; Einrasten wird in `test_overlay_drag`/`test_overlay_editor` geprüft (Artefakt) |
| `history` | 21/30 | übrige: Sortierschlüssel der Systemwerte, Zählhilfen – geringe Folgen |
| `jsonlcache` | 8/12 | übrige: gleichwertige Varianten (Hashlänge, Grenzfall ohne Zeilenumbruch) |
| `sequence` | 11/30 | 15 der 19 Überlebenden betreffen nur die Lineal-Teilung der Zeitleiste (Anzeige) |
| `recindex` | 5/30 | **Artefakt**: geprüft über `test_obsrec` (z. B. `test_select_recordings_filters_the_index`), nicht über `test_recindex` |
| `fsops` | 7/30 | **Artefakt**: geprüft über `test_fsprimitives`, `test_red_team`, `test_elevated`; viele Überlebende sind Win32-Konstanten nur für Linux-fremde Pfade |
| `bloodpoints` | – | Grundlauf scheiterte in der Scratch-Kopie (Testbilder nicht mitkopiert) – **nicht ausgewertet** |

Die sieben neuen Tests fangen alle neun gezielt eingebauten Varianten (DBD-Fenster-Lücke unter `GAME_GONE`, Zeiger
in genau der Hälfte der Banner-Blicke, höchstens 2 s Menüzeit je Takt nach einem Hänger, `ARM_QUIET`/`SOFT_DELAY`
inklusiv, Rundentimer-Neustart nach 90 s und nicht davor, Undo je Geste) – jede einzeln eingebaut und geprüft.

## Ergebnisse

### Vollständige Suite

| Lauf | Ergebnis | Dauer |
|---|---|---|
| vorher (HEAD 1.57.152, während der Arbeit) | 2 427 bestanden, 257 übersprungen, **3 fehlgeschlagen** | 17:27 min |
| nachher (1.57.153) | 2 483 bestanden, 257 übersprungen, **0 fehlgeschlagen** (2 740 Tests, +53) | 10:00 min |

Die 3 Fehlschläge des ersten Laufs (`test_whatsnew` ×3) sind **von mir verursacht**, nicht vom Code: ich habe
während des laufenden Tests die Version auf 1.57.153 gesetzt und die History-Zeile ergänzt; der Prozess hatte noch
1.57.152 geladen. Der zweite Lauf auf dem fertigen Stand ist maßgeblich. (Die Dauer ist nicht vergleichbar: neben dem ersten Lauf liefen Fuzz- und Mutationsskripte.)

Übersprungen werden unter Windows vor allem die Tests, die die ganze App starten („whole app on Linux only (CI) –
here it would touch the system“): ein `App()` richtet unter Windows Aufgabenplanung und Verknüpfungen ein. Sie laufen
in CI unter Linux.

### Weitere Prüfungen

| Befehl | Ergebnis |
|---|---|
| `python -m pyflakes fogscout tests tools installer` | sauber (vorher und nachher) |
| `python -m fogscout --selftest …` (Start-Prüfung aus dem Quellcode: 171 Module importiert, OCR, ffmpeg, Qt, Abspielen) | `ok: true`, 11/11 bestanden, Module 454 ms |
| Fuzz-Lauf 1 (41 Leser, Seeds 1 und 9, 400/600 Werte je Ziel) | vorher 13 Funde, nach den Fixes 10 – alle 10 sind dokumentierte `ValueError`, die jeder Aufrufer abfängt (geprüft: `editorclaude`, `relupdate.check`, `app_export`, `official.take_downloads`), bzw. ein Fehler im Skript (`askclaude.parse` mit falscher Signatur aufgerufen) |
| Fuzz-Lauf 2 (Editor-Modell, Claude-Operationen, YouTube-Jobs, Layouts, ZIPs; Seeds 2 und 5) | Funde `ytupload.Job`, `layoutmem.apply` → behoben; `sequence` siehe Grenzen |
| Fuzz-Lauf 3 (alle öffentlichen Funktionen von `history`, `official`, `dashboard`, `records`, `builds`, `statsclaude`, `overview` auf 150 zufälligen, über die echten Leser geladenen Datensätzen) | 5 Ausnahmen, alle vom Skript verursacht (falsche Argumentart an `records.streak`/`streak_rounds`/`best_week`/`record_groups`, `official.results`) – keine aus dem Programm |
| Invarianten `sequence` (Teile bleiben endlich, positiv, Eingabe unverändert) mit gültigen Werten | keine Verletzung; Ausnahmen nur bei absichtlich falschen Typen (Zeit als Liste) – siehe Grenzen |

### Abdeckung (Zeilen)

Gemessen mit einem kleinen pytest-Plugin über `sys.monitoring` (Python 3.12+; kein `coverage.py` installiert, um
die `.venv` nicht zu verändern). Metrik: ausführbare Zeilen laut Bytecode, getroffen ja/nein – vergleichbar, aber
nicht identisch mit `coverage.py`. Ohne die Übersetzungstabellen `i18n_*.py`.

| Bereich | vorher | nachher |
|---|---|---|
| gesamt (167 Module) | 74,2 % | 74,5 % |
| Kernlogik (32 Module: Erkennung, Rundenende, Verlauf, Einstellungen, Dateien, Projekte, Updates, hosts, OBS, Editor-Schnitt) | 90,2 % | 90,4 % |
| Controller/Qt (`app*`, `qt_*`, `editor*`; 49 Module) | 58,7 % | 58,7 % |
| übrige Module | 88,8 % | 89,5 % |
| Module ≥ 80 % / < 20 % | 125 / 12 | 128 / 12 |

Nachher für die geänderten Dateien: `ytupload` 89,9 %, `spotify` 91,9 %, `mapnotes` 95,1 %, `layoutmem` 96,7 %, `project` 96,5 %. Ihre Vorher-Werte sind **nicht verwertbar**: ich habe sie während des ersten Laufs geändert, das Plugin hat dann alte Ausführung gegen neue Zeilennummern gezählt.

**Warum die Zahl kaum steigt:** Die neuen Tests prüfen überwiegend Zeilen, die schon liefen, aber nicht streng genug – `matchend` bleibt bei 95,2 % und bemerkt jetzt neun Fehler, die vorher durchgingen. Das ist der Grund, warum diese Runde Abdeckung nicht als Ziel genommen hat.

Niedrigste Abdeckung (vorher): `app_overlay` 6,9 %, `app_export` 12,4 %, `app_stats` 12,7 %, `app_youtube` 13,4 %,
`app_layout` 13,7 %, `picturedlg` 14,7 %, `app_place` 15,2 %, `app` 16,0 %, `app_recordings` 16,8 %. **Das ist
fast ausschließlich die Windows-Lage:** diese Mixins laufen nur mit einem `App()`, das hier übersprungen wird; in
CI unter Linux laufen sie. Eine Linux-Messung war in dieser Runde nicht möglich (kein Linux-Rechner/WSL genutzt).

Kernlogik je Modul (vorher): `history` 98,6, `config` 97,6, `official` 97,4, `lobby` 97,7, `sequence` 98,3,
`scorecount` 98,3, `jsonlcache` 98,3, `bloodpoints`/`roundtimer` 100, `catalog` 96,0, `project` 95,8,
`matchend` 95,2, `detector` 95,1, `layout` 95,0, `relupdate` 94,5, `recindex` 94,0, `backups` 93,9, `matchstart`
93,9, `clipedit` 92,7, `ocr` 92,5, `netwatch` 88,2, `launch` 86,4, `obsrec` 85,7, `paths` 85,2, `worker` 85,1,
`projectsave` 84,0, `restart` 81,4, `hostsedit` 81,2, `fsops` 79,1, `update` 78,0, `capture` 76,9, `layoutmem`
73,9 %.

## Kritische, kaum geprüfte Bereiche

1. **Die App als Ganzes unter Windows** – nur in CI unter Linux; die Windows-Teile einzeln in `test_windows.py`.
   Start, Beenden in zwei Phasen, Tray, Hotkeys im Zusammenspiel prüft unter Windows kein Test.
2. **`worker._run` mit echtem DBD** – die Simulation spielt Bilder ab, aber Fensterwechsel, WGC-Aufnahme und
   Zeitverhalten eines echten Spiels gibt es nur beim Nutzer.
3. **`fsops` auf Windows-Sonderfällen** (exFAT `_by_handle`, Netzlaufwerke) – Code da, auf diesem PC nicht erreichbar.
4. **`update.py`/`restart.py`** (78/81 %): die Pfade für echten Neustart und Setup-Start lassen sich nur mit
   Installation prüfen; CI prüft den Installer separat.
5. **`projectsave.adopt_leftovers`** – getestet, aber vom Programm nie aufgerufen (TD-04).

## Ausführen

```powershell
.venv\Scripts\python -m pytest -q tests
```
```powershell
.venv\Scripts\python -m pytest -q tests/test_fuzz_loaders.py tests/test_audit_mutants.py
```
```powershell
.venv\Scripts\python -m pyflakes fogscout tests tools installer
```
```powershell
.venv\Scripts\python -m fogscout --selftest ergebnis.json
```

Breiteres Fuzzing lokal: `ROUNDS` in `tests/test_fuzz_loaders.py` erhöhen (Standard 150 hält die Datei bei ~20 s).

## Grenzen und Restrisiken

- **Kein CI-Lauf in dieser Runde** (nichts gepusht). Linux-Suite und Windows-Job von GitHub Actions stehen aus.
- **Keine Linux-Abdeckung** gemessen; die App-Mixins sind deshalb hier unterschätzt.
- **Kein echtes DBD, kein echtes OBS, keine echten Google-/Spotify-/Anthropic-Antworten** – nur die Fakes der Suite.
- Der Mutationslauf ist eine Stichprobe (30 je Modul, Seed 7), kein vollständiger Mutationstest.
- `sequence.*` wirft bei Zeit-/Index-Argumenten des falschen Typs (Liste, dict) eine Ausnahme. Das ist kein Fund:
  diese Werte kommen nur aus dem eigenen Editor-Code, nie aus einer Datei; `project.validate` säubert alles
  Gespeicherte vorher.
- Die Abdeckungsmessung ist ein eigenes Werkzeug (Scratch-Ordner, nicht im Repo); Zahlen sind untereinander
  vergleichbar, aber nicht direkt mit `coverage.py`.
