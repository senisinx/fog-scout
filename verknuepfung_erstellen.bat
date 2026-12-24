@echo off
rem Einrichtung (einmalig): Programmsymbol und Verknuepfungen "Fog Scout" auf dem Desktop und im Startmenue.
rem Das Programm legt sie beim ersten Start auch selbst an - ohne Administratorrechte.
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Bitte zuerst einmal start.bat ausfuehren - die Ersteinrichtung legt .venv an.
  pause
  exit /b 1
)
".venv\Scripts\python.exe" -E -m fogscout.autostart install
if errorlevel 1 (
  echo.
  echo Einrichtung fehlgeschlagen - Meldung oben.
  pause
  exit /b 1
)
echo.
echo Fertig. Die Verknuepfung "Fog Scout" auf dem Desktop startet das Programm.
echo Mit Windows starten: im Programm unter Einstellungen einschalten.
pause
