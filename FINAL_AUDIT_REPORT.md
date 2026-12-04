# Fog Scout – Final Audit Report (Stand 1.57.153, 04.12.2026)

Audit „Comprehensive Testing, Code Quality & Technical Debt“. Einzelheiten: `TESTING_REPORT.md` (Tests,
Abdeckung, Befehle) und `TECHNICAL_DEBT_REPORT.md` (Befunde TD-01…TD-10). Alle Aussagen beruhen auf in dieser Runde
ausgeführten Befehlen; was nicht lief, steht unter „Restrisiken“.

## Gesamturteil

**Codequalität: gut, mit klar umrissener Strukturschuld.** Fog Scout ist für ein Ein-Personen-Projekt
ungewöhnlich defensiv gebaut: atomares Schreiben über eine zentrale Datei-Schicht (`fsops`), jede gespeicherte Zahl
auf Endlichkeit und Bereich geprüft, Threads, die nicht sterben dürfen, und die Projektregeln als Tests. Drei
Fuzz-Läufe gegen alle Leser von Dateien und Antworten fanden **keinen** Fehler, der Daten verliert oder das Programm
beendet – nur fünf Stellen, an denen eine beschädigte Einstellung eine einzelne Funktion lahmlegte.

Die Schuld liegt in wenigen sehr großen Einheiten: `worker._run` (700 Zeilen, ~309 Verzweigungen), der Controller
`App` (917 Methoden über 19 Mixins) und der große Editor (177 Methoden). Sie funktionieren und sind getestet, aber
jede Änderung dort ist teuer und riskant.

**Testinfrastruktur: sehr gut.** 2 687 Tests (vorher), Wächter für Sicherheitsregeln, Fakes für jeden externen
Dienst, echte Spielbilder als Testdaten, isolierte Datenordner und eine Umgebungs-Sperre in `conftest.py`. Neue
Infrastruktur war nicht nötig. Lücke: einige kritische Grenzwerte waren nur „ungefähr“ getestet – ein Mutationslauf
zeigte, dass z. B. ein vertauschtes `and`/`or` im „DBD geschlossen“-Timer unbemerkt geblieben wäre.

## Wichtigste Erkenntnisse

1. **Kein P0.** Verlauf, Einstellungen, Projekte, Indizes und Sicherungen überstehen beschädigte und feindliche
   Eingaben (Fuzzing, 60 präparierte ZIPs ohne Schreiben außerhalb des Datenordners).
2. **P2 (behoben): beschädigte `youtube_queue` legte den Upload dauerhaft lahm.** Ein Eintrag mit falschem Typ
   (`"rel": 5`, `"size": "x"`) wurde als Job übernommen; der Uploader scheiterte daran in jedem Takt und meldete nur
   „YouTube: Fehler – TypeError“. Dazu vier kleinere Fälle derselben Art (Layout, Notizen, Spotify-Antwort, altes
   Projektformat).
3. **P2 (Tests ergänzt): Grenzen der Rundenende-Erkennung waren nicht festgenagelt.** Das ist die Stelle, an der
   laut Projektregel „ein Overlay, das mitten im Match verschwindet“ entsteht. Sieben neue Tests fangen jetzt alle
   neun geprüften Ein-Zeilen-Fehler.
4. **P2 (offen): eine fertig getestete Funktion ist nicht angeschlossen.** `projectsave.adopt_leftovers` und
   `restore_copy` (Reste eines abgebrochenen Speicherns übernehmen) ruft das Programm nie auf; die grünen Tests
   täuschen eine Wiederherstellung vor, die es nicht gibt. Kein Datenverlust am Projekt (Speichern ersetzt nie).
5. **P1 (Wartung, offen): `worker._run`.** Größtes Einzelrisiko für künftige Änderungen; Umbau bewusst nicht in
   dieser Runde (ohne echte Spielbilder und DBD nicht verantwortbar prüfbar).

## Behobene Fehler

| Prio | Ort | Fehler | Test |
|---|---|---|---|
| P2 | `ytupload.Job.from_dict` | Typen aus `settings.json` ungeprüft → Upload-Thread scheitert in jedem Takt | `test_an_upload_job_keeps_no_value_of_the_wrong_type` |
| P2 | `layoutmem.apply` | gespeichertes Layout ≠ dict → `AttributeError` im Overlay-Takt bzw. beim Wechsel der Fenstergröße | `test_a_stored_layout_that_is_no_dict_changes_nothing` |
| P3 | `mapnotes.put` | Typprüfung nach `.items()` → Notiz speichern scheitert bei kaputter Liste | `test_a_note_list_instead_of_a_dict_is_an_empty_start` |
| P3 | `spotify.parse_queue` | `queue` als Zahl → „Spotify: Fehler“ | `test_a_queue_that_is_no_list_is_an_empty_queue` |
| P3 | `project.from_dict` (Format 1) | Clip als dict → `KeyError` statt „kein Projekt“ | `test_an_old_project_with_a_clip_stored_as_a_dict_is_no_project` |

Alle fünf Tests (plus zwei weitere aus dem Fuzzing) schlagen gegen den unveränderten Stand fehl und bestehen mit
den Fixes (geprüft per `git archive HEAD` in einer Scratch-Kopie). Kein Format, keine Schnittstelle und kein
Verhalten bei gültigen Daten ändert sich; ein gültiger Job/ein gültiges Layout wird unverändert übernommen (Test).

## Umgesetzte Verbesserungen

- `tests/test_fuzz_loaders.py` (46 Tests, deterministisch, ~20 s): jeder Leser gegen beliebige JSON-Werte und Bytes,
  beschädigte Einstellungen, präparierte Sicherungs-ZIPs.
- `tests/test_audit_mutants.py` +7 Tests für die Rundenende-Logik, den Rundentimer und Undo.
- Fünf Robustheits-Fixes (oben), Version 1.57.153, History in allen sieben Sprachen.
- Drei Berichte mit Kennzahlen und priorisierten Empfehlungen.

## Testergebnisse

| Prüfung | vorher | nachher |
|---|---|---|
| `pytest -q tests` (Windows, seriell) | 2 427 ✓ · 257 übersprungen · 3 ✗ (von mir während des Laufs verursacht, siehe Testing Report) | 2 483 bestanden, 257 übersprungen, **0 fehlgeschlagen** (2 740 Tests, +53) |
| pyflakes | sauber | sauber |
| Selbsttest `python -m fogscout --selftest` | – | `ok: true`, 11/11 |
| Zeilenabdeckung gesamt / Kernlogik / Controller+Qt | 74,2 % / 90,2 % / 58,7 % | 74,5 % / 90,4 % / 58,7 % |

## Restrisiken

- **Nicht in CI gelaufen** (nichts gepusht; Linux- und Windows-Job von GitHub Actions stehen aus).
- **App-Ganzes unter Windows ungetestet**: die App-Tests überspringen sich hier absichtlich (sie würden Aufgaben
  und Verknüpfungen anlegen); sie laufen nur in CI unter Linux. Abdeckung der Mixins hier daher 7–36 %.
- **Kein echtes DBD/OBS/Google/Spotify/Anthropic** – nur die Fakes. Schwellen der Erkennung wurden nicht geändert.
- **Mutationslauf als Stichprobe** (30 je Modul, eigene Testdatei); `bloodpoints` nicht ausgewertet.
- `worker._run`, `App`, `EditorWindow` bleiben groß; jede Änderung dort braucht weiter die Simulation mit
  echten Bildern.

## Empfohlene nächste Schritte

1. **TD-04 entscheiden:** `adopt_leftovers` beim Öffnen eines Projekts aufrufen oder samt Tests entfernen.
2. **`worker._run` in Scheiben zerlegen**, beginnend mit Debug-Bildern und Raten/Pausen, je PR mit
   Vorher/Nachher-Vergleich der Ereignisfolge aus `--simulate`.
3. **Wächter gegen `getattr(self, "…")`-Rückfälle** auf Attribute, die `App.__init__` setzt (TD-02).
4. **Aufräum-PR:** `_loadouts_killer`, `project.from_dict` (Format 1, nur noch Tests), Re-Exporte von
   `overlay_win32` (TD-06/07/10).
5. **Mutationslauf wiederholen** mit allen Testdateien je Modul (nicht nur der eigenen), damit `recindex`/`fsops`
   fair gemessen werden.
