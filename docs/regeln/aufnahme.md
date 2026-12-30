# Eigene Aufnahme

Harte Regel aus `CLAUDE.md` („Harte Regeln“); `CLAUDE.md` nennt nur die Kurzfassung. Vom Nutzer freigegeben am 30.12.2026, Standard aus. OBS bleibt als zweite Möglichkeit ([`obs.md`](obs.md)).

- **Bild:** nur das Fenster von Dead by Daylight, über die Fensteraufnahme von Windows (Windows Graphics Capture), **auch wenn das Spiel im Vordergrund ist** – für Runden, Clips (F8, Vorlauf) und auf Knopfdruck. Nie der ganze Bildschirm, nie ein anderes Programm. Echtes Vollbild wird nicht unterstützt, und das Programm sagt es.
- **Kein Eingriff ins Spiel:** kein Hook, keine Injection, kein Zugriff auf den Spielprozess, keine Prozesskennung des Spiels – auch nicht für den Ton, nicht als Option, nicht als Ausweichweg. Eine Tonspur „nur das Spiel“ gibt es darum nicht.
- **Ton:** nur solange eine Aufnahme oder der Clip-Vorlauf läuft, in bis zu drei Spuren: (1) alles ausser Discord, (2) Discord, (3) das gewählte Mikrofon.
- **Stimmen:** Discord und Mikrofon sind ab Werk aus. Auch wenn Discord aus ist, bleibt es aus Spur 1 heraus. Der Hinweis, dass alle im Gespräch einverstanden sein müssen, kommt schon **beim Einschalten der eigenen Aufnahme**: Andere Sprachprogramme und Discord im Browser stehen in Spur 1.
- **Discord erkennen:** nur dafür `GetWindowThreadProcessId`, nur für ein Fenster, das zuvor als Discord erkannt ist, an **einer** Stelle; der Prozess wird nie geöffnet. Startet Discord während der Aufnahme, wird sofort umgeschaltet; bis dahin können Stimmen in Spur 1 stehen, und das Programm sagt es beim Einrichten.
- **Aufnahmeprozess:** Fog Scout startet sich selbst in dieser Rolle; ohne Adminrechte, ohne Netz, kein Port, kein fremder Treiber, nur solange er gebraucht wird. Eigene Treiberfäden dürfen angehoben werden (`NtGetNextThread` nur mit dem **eigenen** Prozess, nie eine Liste aller Fäden).
- **Encoder:** nur die von Windows bzw. dem Grafiktreiber über Media Foundation; kein Code aus OBS (GPL), keine Dateien aus Hersteller-SDKs.
- **Sichtbar:** Der Aufnahmepunkt bleibt, dazu der Zustand in der Oberfläche.
- **Dateien:** nur im Aufnahmeordner; kein Upload ausser YouTube nach [`youtube.md`](youtube.md); gelöscht werden nur eigene Dateien. Neben einer laufenden Aufnahme liegt ein Zettel, damit sie nach einem Absturz gerettet werden kann (Zeit, Map, Marken, Rolle, Killer, Farming, „von Hand“, Dateiname und Spuren des Vorlaufs, Zahl der Bilder; keine Spielernamen); er verschwindet nach dem Eintragen.
- **Vorlauf (F8, Sekunden vor der Runde):** schreibt laufend auf die Platte, nur in den Aufnahmeordner und nur, solange DBD läuft und der Nutzer F8 oder den Vorlauf eingeschaltet hat (vom Nutzer entschieden am 30.12.2026). Vorübergehend sind das bis rund 3,3 GB; nicht gebrauchte Teile löscht das Programm selbst. Das Programm sagt es beim Einrichten. Ausschalten beendet den Vorlauf sofort.
- **Nie behaupten,** die Aufnahme sei von Behaviour oder Easy Anti-Cheat erlaubt oder geprüft.
