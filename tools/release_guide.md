## Guide

**Fresh install**

1. Download `FogScout-Setup-<version>.exe` below under "Assets".
2. Double-click it. Windows asks for administrator rights once (for the installation; Fog Scout itself runs without them).
3. The setup is not signed: if Windows SmartScreen shows "Windows protected your PC", click "More info" → "Run anyway".
4. It installs to `C:\Program Files\Fog Scout` and sets up the Start menu, a desktop shortcut and autostart. No Python needed.
5. Start Dead by Daylight in **windowed fullscreen** – Fog Scout detects the map at the start of a match by itself.

**Updating**

- An installed version finds the update by itself (Settings → General → "Check for updates now") and installs it after asking. Settings and statistics stay.
- Versions up to 1.46.4 (old GitHub account): run this setup once by hand; after that updates work by themselves again.
- If Fog Scout no longer starts after an update: run this setup by hand – it repairs the installation.

**Checksum (optional):** in PowerShell `Get-FileHash .\FogScout-Setup-<version>.exe` – the value must match the `.sha256` file.

**Uninstall:** Windows Settings → Apps → "Fog Scout" → Uninstall.
