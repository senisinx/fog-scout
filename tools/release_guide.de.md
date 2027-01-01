## Anleitung

**Neu installieren**

1. Unten unter „Assets“ `FogScout-Setup-<Version>.exe` herunterladen.
2. Doppelklicken. Windows fragt einmal nach Administratorrechten (für die Installation; Fog Scout selbst läuft ohne).
3. Das Setup ist nicht signiert: Zeigt Windows SmartScreen „Der Computer wurde durch Windows geschützt“, auf „Weitere Informationen“ → „Trotzdem ausführen“ klicken.
4. Installiert wird nach `C:\Program Files\Fog Scout`; Startmenü, Desktop-Verknüpfung und Autostart richtet das Setup ein. Python ist nicht nötig.
5. Dead by Daylight im Modus **Fenster-Vollbild** starten – Fog Scout erkennt die Map beim Match-Start selbst.

**Aktualisieren**

- Eine installierte Version findet das Update selbst (Einstellungen → Allgemein → „Jetzt nach Updates suchen“) und installiert es nach Rückfrage. Einstellungen und Statistik bleiben.
- Versionen bis 1.46.4 (altes GitHub-Konto) dieses Setup einmal von Hand ausführen; danach geht es wieder von selbst.
- Startet Fog Scout nach einem Update nicht mehr: dieses Setup von Hand ausführen – es repariert die Installation.

**Prüfsumme (optional):** In PowerShell `Get-FileHash .\FogScout-Setup-<Version>.exe` – der Wert muss zur `.sha256`-Datei passen.

**Deinstallieren:** Windows-Einstellungen → Apps → „Fog Scout“ → Deinstallieren.
