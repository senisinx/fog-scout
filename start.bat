@echo off
setlocal
cd /d "%~dp0"
set "VENV=%~dp0.venv"
if exist "%VENV%\installed.ok" goto update

echo === Fog Scout: Ersteinrichtung (einmalig, ca. 2-4 Minuten) ===
rem Python 3.12 bis 3.14: fuer neuere gibt es noch nicht alle Pakete (onnxruntime, pywinrt). Der Launcher
rem "py" nimmt gezielt eine passende Version, auch wenn daneben eine neuere installiert ist (Eingabe aus
rem nul: nie auf eine Rueckfrage des Python-Installationsmanagers warten).
set "PY="
for %%V in (3.14 3.13 3.12) do if not defined PY (py -%%V -I -c "pass" <nul >nul 2>nul && set "PY=py -%%V")
if not defined PY (python -I -c "import sys; sys.exit(not (3, 12) <= sys.version_info[:2] <= (3, 14))" <nul >nul 2>nul && set "PY=python")
if not defined PY goto nopython

rem Nur fertige Pakete (Wheels), nie ein Quellpaket bauen: dessen setup.py fuehrte fremden Code aus.
rem Nur von PyPI, ohne pip.ini/PIP_*-Variablen des Nutzers, und nur Dateien mit der Pruefsumme aus der Datei.
rem Jedes Python hier mit -I bzw. -E: PYTHONPATH/PYTHONHOME des Nutzers liefen sonst mit.
rem Eine abgebrochene Ersteinrichtung (kein installed.ok) neu beginnen, z. B. mit einer anderen Python-Version
if exist "%VENV%" rd /s /q "%VENV%"
%PY% -I -m venv "%VENV%"
if errorlevel 1 goto nopython
"%VENV%\Scripts\python.exe" -I -m pip install --isolated --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r requirements-pip.txt
"%VENV%\Scripts\python.exe" -I -m pip install --isolated --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r requirements.txt
if errorlevel 1 goto piperror
echo ok> "%VENV%\installed.ok"

:update
rem Neuen Stand von GitHub holen (fogscout\update.py: nur auf main, nur ohne eigene Aenderungen,
rem nur Nachziehen). Exit-Code 3 = neu starten: Weil cmd diese Datei waehrend der Ausfuehrung weiterliest, das
rem Update sie aber geaendert haben kann, startet sie sich IN DERSELBEN ZEILE neu. Exit-Code 4 = Programmdateien
rem aus zwei Versionen: nichts installieren, nichts starten, Anleitung zeigen - auch in derselben Zeile und vor
rem der 3 (errorlevel heisst "mindestens"). Der Merker update_pending.json gilt auch, wenn update.py selbst nur
rem halb geschrieben ist und nichts mehr melden kann. Liegt er schon da, raeumt zuerst die Kopie des Updaters neben
rem ihm auf (update_repair.py: haengt von keiner Programmdatei ab, -I: auch von keiner Datei daneben); danach beginnt
rem alles neu, in derselben Zeile - auch bei ihr mit Exit-Code 3, wenn sie diese Datei hier geaendert hat. Dort
rem zaehlt genau die 3 und nur mit einem python.exe: Laesst es sich nicht starten, meldet cmd selbst eine Zahl
rem (ohne den Ordner eine 3, sonst eine groessere), und ein Neustart kaeme immer wieder an dieselbe Stelle.
set "DBDMS_STOP="
rem Nur die beiden bekannten Woerter gehen weiter, nie der Text des Aufrufers.
set "MODE="
if /i "%~1"=="tray" set "MODE=tray"
if /i "%~1"=="debug" set "MODE=debug"
(if exist "%VENV%\update_pending.json" if exist "%VENV%\update_repair.py" if exist "%VENV%\Scripts\python.exe" ("%VENV%\Scripts\python.exe" -I "%VENV%\update_repair.py" --repair & (if errorlevel 3 if not errorlevel 4 (cmd /d /c "".\%~nx0" %MODE%" & exit /b)) & if not exist "%VENV%\update_pending.json" (cmd /d /c "".\%~nx0" %MODE%" & exit /b))) & if not defined DBDMS_UPDATED ("%VENV%\Scripts\python.exe" -E "%~dp0fogscout\update.py" & (if errorlevel 4 set "DBDMS_STOP=1") & (if exist "%VENV%\update_pending.json" set "DBDMS_STOP=1") & if defined DBDMS_STOP (echo. & echo Fog Scout startet nicht: Ein Update ist nicht vollstaendig. & echo Bitte Programme schliessen, die Dateien dieses Ordners offen haben, und noch einmal starten. & echo Bleibt die Meldung: eigene Dateien anderswohin kopieren, dann im Programmordner "git checkout HEAD -- .gitignore" und danach "git stash -u" ausfuehren. Das legt alle Aenderungen beiseite, "git stash list" zeigt sie. & echo Meldet git "index.lock": PC neu starten, dann .git\index.lock loeschen. & echo. & echo Fog Scout does not start: an update is not complete. & echo Please close programs that have files of this folder open, and start again. & echo If this stays: copy your own files elsewhere, then run "git checkout HEAD -- .gitignore" and after it "git stash -u" in the program folder. That puts all changes aside, "git stash list" shows them. & echo If git says "index.lock": restart the PC, then delete .git\index.lock. & echo. & pause & exit /b 4) else if errorlevel 3 (set "DBDMS_UPDATED=1" & cmd /d /c "".\%~nx0" %MODE%" & exit /b))

rem Pakete nachinstallieren, wenn sich requirements.txt / requirements-extra.txt geaendert haben
rem (Zusatzpaket ohne Abhaengigkeiten, siehe requirements-extra.txt). Fehlschlag: Start trotzdem. Ist inzwischen
rem ein Update offen (ein anderer Start ist dabei; Merker oder Exit-Code 4): nichts installieren, nichts starten.
"%VENV%\Scripts\python.exe" -E "%~dp0fogscout\update.py" --deps & (if errorlevel 4 set "DBDMS_STOP=1") & (if exist "%VENV%\update_pending.json" set "DBDMS_STOP=1") & if defined DBDMS_STOP (echo. & echo Fog Scout startet nicht: Ein Update ist nicht vollstaendig. Bitte noch einmal starten. & echo Fog Scout does not start: an update is not complete. Please start again. & echo. & pause & exit /b 4)

:run
if "%MODE%"=="debug" (
  "%VENV%\Scripts\python.exe" -E -m fogscout
  pause
  exit /b 0
)
rem "tray": Autostart mit Windows (Aufgabe "Fog Scout (Autostart)") - im Infobereich starten
set "ARGS="
if "%MODE%"=="tray" set "ARGS=--tray"
start "" "%VENV%\Scripts\pythonw.exe" -E -m fogscout %ARGS%
exit /b 0

:nopython
echo.
echo Kein passendes Python gefunden: Fog Scout braucht Python 3.12, 3.13 oder 3.14.
echo Fuer Python 3.15 und neuer gibt es noch nicht alle Pakete (z. B. onnxruntime fuer die Texterkennung).
where py >nul 2>nul && (echo Installiert: & py --list <nul)
echo.
echo Python 3.14 zusaetzlich installieren - eine neuere Version darf daneben bleiben:
echo   im Terminal "py install 3.14" (Python-Installationsmanager) oder
echo   https://www.python.org/downloads/ und im Installer "Add python.exe to PATH" anhaken.
echo Danach start.bat erneut starten.
pause
exit /b 1

:piperror
echo.
echo Die Installation der Pakete ist fehlgeschlagen (Internetverbindung?).
echo Ordner .venv loeschen und start.bat erneut starten.
pause
exit /b 1
