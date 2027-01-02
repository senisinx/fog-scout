# Fog Scout

[English](README.md) · **Deutsch** · [Italiano](README.it.md) · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Fog Scout erkennt beim Match-Start die Map von Dead by Daylight und blendet die passende Callout-Karte (Uhrzeiten 1–12) über dem Spiel ein. Für Windows, kostenlos, ohne Konto.

**[Neuestes Release herunterladen](https://github.com/senisinx/fog-scout/releases/latest)** · [Webseite](https://fogforge.app/scout/) · [Handbuch](docs/HANDBUCH.de.md) · [Was ist neu](HISTORY.de.md)

> **Inoffizielles Fan-Tool – Nutzung auf eigene Gefahr.** Fog Scout ist nicht mit Behaviour Interactive oder Epic Games (Easy Anti-Cheat) verbunden und von ihnen **nicht genehmigt**. Es gibt **keine Garantie gegen Verwarnungen oder Sperren**. Die Nutzung erfolgt ohne Gewähr und ohne Haftung; die Nutzungsbedingungen stehen in [`LICENSE`](LICENSE) (alle Rechte vorbehalten). Was es liest und was es nicht tut: [Fair Play](#fair-play).

## Was es kann

- **Karte:** erscheint beim Match-Start und verschwindet nach der Runde. Deine Klicks gehen durch sie hindurch ins Spiel. Es kennt die Map-Namen in 14 Sprachfassungen des Spiels.
- **Overlay:** Rundentimer, Systemwerte, die Runden von heute, Musik und mehr – jeder Teil lässt sich ausschalten, verschieben und in der Grösse ändern. CPU-Temperatur, CPU-Leistung und FPS gibt es nur, wenn das freiwillige Programm HWiNFO läuft.
- **Statistik:** deine Runden nach Map, Rolle und Killer, gespeichert auf deinem PC.
- **Rechner:** wie Perks, Items und Add-ons Reparatur- und Heilzeiten verändern, mit Vorschlägen für freie Plätze.
- **Aufnehmen, jetzt auch ohne OBS (neu, freiwillig):** Fog Scout nimmt deine Runden selbst auf, du brauchst kein anderes Programm dafür. Es startet und stoppt mit jeder Runde, schreibt die Map in den Dateinamen und speichert mit `F8` die letzten Sekunden als Clip. Im Bild ist nur das DBD-Fenster; PC-Ton (oder nur der von DBD), Discord und Mikrofon bekommen je eine eigene Spur. Schneiden, Namen verdecken und teilen kannst du gleich im Clip-Editor. Geht im „Fenster-Vollbild“. Wer OBS Studio lieber mag, nimmt weiter damit auf.
- **Freiwillig:** Wahl der Serverregion, Verbindungen zu Spotify, YouTube und einem KI-Dienst.
- **Minimal oder Alles:** Auf Wunsch zeigt Fog Scout nur Karte, Map-Name und Rundenzeit, Loadouts kannst du dazuschalten. Umschalten geht jederzeit oben auf der Übersicht.

Das Programm spricht Deutsch, Englisch, Italienisch, Russisch, Chinesisch, Japanisch und Koreanisch.

Beim Entwickeln von Fog Scout hilft KI. Ein Mensch hat die volle Kontrolle, arbeitet auch selbst am Code und gibt jede Version frei.

## Installation

1. Lade `FogScout-Setup-<Version>.exe` aus dem [neuesten Release](https://github.com/senisinx/fog-scout/releases/latest). Nicht über „Code“ → „Download ZIP“: Diese Kopie aktualisiert sich nicht.
2. Starte die Datei. Das Setup ist nicht signiert, darum kann Windows SmartScreen warnen: „Weitere Informationen“ → „Trotzdem ausführen“. Mach das nur mit einer Datei von dieser Seite; vorher kannst du [den Download prüfen](SECURITY.md#check-a-download--download-prüfen). Danach fragt Windows nach Administratorrechten.
3. Bestätige die Nutzungsbedingungen. Fog Scout startet dann mit einer kurzen Einrichtung.

Nach dem Start fragt Fog Scout bei GitHub nach einer neuen Version und installiert sie nur, wenn du zustimmst (Einstellungen → Allgemein).

## Erste Schritte

1. Hake in der Einrichtung die Sprache deines Spiels an, wähle „Minimal“ oder „Alles“ und den Platz der Karte.
2. Wähle in Dead by Daylight den Anzeigemodus „Fenster-Vollbild“.
3. „Overlay testen“ auf der Seite Overlay (bei „Minimal“: Einstellungen → Karte im Spiel) zeigt die Karte sofort. Danach einfach spielen.

| Hotkey | |
|---|---|
| `Strg+Alt+M` | Karte ein/aus |
| `Strg+Alt+V` | nächstes Layout der Map |
| `Strg+Alt+S` | Bildschirm jetzt scannen |
| `Strg+Alt+X` | falsch erkannt: Map verwerfen |
| `Strg+Alt+P` | Overlay mit der Maus verschieben |
| `Strg+Alt+R` | Karte drehen |
| `F8` / `F9` | mit eingeschalteter Aufnahme: Clip speichern / Aufnahme starten und stoppen |

Alle Hotkeys stehen unter Einstellungen → Hotkeys und lassen sich dort ändern.

## Voraussetzungen

- Windows 10 oder 11 (64 Bit); Dead by Daylight von Steam, Epic Games oder aus dem Microsoft Store.
- Anzeigemodus „Fenster-Vollbild“ (empfohlen) oder „Fenster“.
- Jede Bildschirmgrösse, am besten ab 1920×1080; in einem kleinen Fenster auf einem grösseren Bildschirm ist das Overlay standardmässig ausgeblendet. Auf Ultrawide-Bildschirmen kommt die Karte in den schwarzen Balken neben dem Spiel.

## Häufige Fragen

**Kann ich dafür gesperrt werden?** Niemand kann dir zusagen, dass das nicht passiert. Eine offizielle Freigabe für Map-Overlays gibt es nicht, und die Entscheidung liegt bei BHVR. Willst du dieses Risiko nicht, benutze Fog Scout nicht.

**Die Karte ist nicht zu sehen.** Stelle DBD auf „Fenster-Vollbild“ und drücke „Overlay testen“. Immer noch nichts? [Melde es](#fehler-melden).

**Die Map wird nicht erkannt.** Prüfe die Spielsprache unter Einstellungen → Erkennung, oder wähle die Map auf der Seite Maps.

**Wo liegen meine Daten?** In `%LOCALAPPDATA%\FogScout` (mit `start.bat`: im Programmordner). Einstellungen → Allgemein → „Alles sichern (ZIP) …“ legt eine Kopie an.

**Wie deinstalliere ich es?** Windows-Einstellungen → Apps. Das entfernt auch die Server-Sperren von Fog Scout. Deine Daten bleiben, bis du den Ordner oben löschst.

## Fair Play

**Was es nicht tut:** Es sendet keine Eingaben ans Spiel, greift nicht auf den Spielprozess oder dessen Speicher zu und liest oder verändert keine Spieldateien.

**Was es vom Spiel liest:** nur, was auf deinem Bildschirm zu sehen ist, Fensterinfos und ob der Mauszeiger sichtbar ist. Daraus liest es den Map-Namen, die Lobby, das Rundenende, die Bloodpoints und die Punkte. Wenn du es einschaltest, auch die Loadouts aus dem Pausenmenü samt den Namen, die daneben stehen (nur zum Zuordnen), und die Haken-Stufen der Survivor; beides ist Standard aus.

**Was es sonst liest, je nach Einstellung:** bestimmte Tasten und Gamepad-Knöpfe (Standard aus), Systemwerte, den laufenden Musiktitel, deine Steam-Screenshots von DBD und eine Match-Datei, die dein Browser speichert.

**Was als Vorteil gelten kann:** Fog Scout zeigt eine statische Karte und was auf deinem eigenen Bildschirm zu sehen war, nichts Verstecktes. Loadouts, Haken-Stufen und von selbst startende Timer (alle Standard aus) bleiben aber länger sichtbar als im Spiel. Sie können eher als Vorteil gelten als die Karte.

**Was die Regeln sagen:** Behaviour nennt Dritt-Software, die einen unfairen Vorteil verschafft, als Grund für eine dauerhafte Sperre ([Game Bans](https://support.deadbydaylight.com/hc/en-us/articles/45521322753428-Game-Bans)). Eine offizielle Freigabe für Map-Overlays kennen wir nicht, und Fog Scout ist nicht freigegeben. Den Entscheid trifft Behaviour. Die Regeln des Spiels einzuhalten, liegt bei dir. Turniere und Ligen haben eigene Regeln.

**Serverregionen:** Nur wenn du Regionen wählst, ändert Fog Scout die Windows-hosts-Datei, eine Einstellung für den ganzen PC. Windows fragt dafür nach Administratorrechten; „Alles freigeben“ macht es rückgängig. Uns ist keine Aussage von BHVR zu solchen Region-Tools bekannt; die [EULA](https://deadbydaylight.com/eula/) verbietet Eingriffe in die Verbindung zu den Servern. Auch hier gilt: auf eigene Gefahr.

## Datenschutz

Kein eigener Server, kein Konto, keine Telemetrie, keine Werbung. Deine Daten bleiben auf deinem PC. Ins Internet geht Fog Scout nur für Updates (GitHub), für den Ping auf der Seite Server (Amazon) und für Verbindungen, die du selbst einschaltest oder startest. Einzelheiten: [`PRIVACY.md`](PRIVACY.md).

Nimmst du die Stimmen anderer auf, zum Beispiel aus Discord, müssen alle im Gespräch einverstanden sein. Dafür bist du verantwortlich.

## Fehler melden

- **Fehler:** [Formular ausfüllen](https://github.com/senisinx/fog-scout/issues/new?template=bug.yml) und den Text aus „Diagnose kopieren“ (Seite Log) einfügen.
- **Ideen und Feedback:** [dieses Formular](https://github.com/senisinx/fog-scout/issues/new?template=idea.yml) nehmen oder einfach in den [Discussions](https://github.com/senisinx/fog-scout/discussions) schreiben. Beides braucht ein GitHub-Konto.
- **Ohne GitHub:** an `senisin` auf Discord schreiben.
- **Debug-Bilder** können Spielernamen zeigen. Sieh sie dir an, bevor du sie weitergibst.
- **Sicherheitsprobleme:** bitte vertraulich melden, siehe [`SECURITY.md`](SECURITY.md).

## Aus dem Quellcode starten

Für Entwickler; für alle anderen ist das Setup der Weg. Mit Python 3.12 bis 3.14 und Git das Repository klonen und `start.bat` starten. Es richtet eine eigene Umgebung ein und folgt dem Zweig `main`, dem veröffentlichten Stand. Tests: `python -m pytest tests`.

## Lizenz

Copyright (c) 2026 senisinx. Alle Rechte vorbehalten. Du darfst Fog Scout kostenlos herunterladen und privat benutzen. Das Programm oder seinen Quelltext zu kopieren, zu verändern, weiterzugeben oder zu veröffentlichen, braucht eine schriftliche Erlaubnis. Fremde Bestandteile haben ihre eigenen Lizenzen. Es gelten die Bedingungen in [`LICENSE`](LICENSE).

Dead by Daylight ist eine Marke von Behaviour Interactive. Das Spiel und seine Grafiken gehören Behaviour Interactive.

## Dank und Quellen

- **Callout-Karten:** von **Lethia** und **diesermerlin** ([hens333.com/callouts](https://hens333.com/callouts/)), Nutzung mit Erlaubnis von Hens. Die Erlaubnis gilt nur für Fog Scout; für alles andere frag die Ersteller.
- **Map- und Realm-Namen** mit Übersetzungen: **Luca Fontanot**, [DBD Map Overlay](https://github.com/LucaFontanot/dbd-map-overlay), Apache License 2.0, angepasst.
- **Zahlen des Rechners und Bilder von Perks, Items, Add-ons und Opfergaben:** [Dead by Daylight Wiki](https://deadbydaylight.wiki.gg). Übernommen sind nur Zahlen, kein Text (Texte des Wikis: CC BY-NC-SA 4.0). Die Bilder sind Spielgrafiken von Behaviour Interactive Inc.; alle Rechte liegen dort. Eine freie Lizenz dafür gibt es nicht, und `LICENSE` erfasst sie nicht. Sie werden nichtkommerziell als Fan-Inhalt genutzt und auf Verlangen des Rechteinhabers entfernt.

Alle Bestandteile und Lizenzen: [`THIRD_PARTY.md`](THIRD_PARTY.md).
