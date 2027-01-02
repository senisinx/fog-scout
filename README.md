# Fog Scout

**English** · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Русский](README.ru.md) · [简体中文](README.zh.md) · [日本語](README.ja.md) · [한국어](README.ko.md)

Fog Scout recognises the Dead by Daylight map when your match starts and shows the matching callout map (clock positions 1–12) on top of the game. For Windows, free of charge, no account.

**[Download the latest release](https://github.com/senisinx/fog-scout/releases/latest)** · [Website](https://fogforge.app/scout/) · [Manual](docs/MANUAL.md) · [What is new](HISTORY.md)

> **Unofficial fan tool – use at your own risk.** Fog Scout is not affiliated with Behaviour Interactive or Epic Games (Easy Anti-Cheat) and is **not approved** by them. There is **no guarantee against warnings or bans**. It comes without warranty and without liability; the terms of use are in [`LICENSE`](LICENSE) (all rights reserved). What it reads and what it does not do: [Fair play](#fair-play).

## What it does

- **Map:** appears at the start of the match, disappears after the round. Your clicks go through it to the game. It knows the map names in 14 language versions of the game.
- **Overlay:** round timer, system values, today's rounds, music and more – each part can be switched off, moved and resized. CPU temperature, CPU power and FPS are only there when the optional program HWiNFO is running.
- **Statistics:** your rounds by map, role and killer, stored on your PC.
- **Calculator:** what perks, items and add-ons do to repair and healing times, with suggestions for free slots.
- **Recording, now without OBS (new, optional):** Fog Scout records your rounds itself, you need no other program for it. It starts and stops with each round, puts the map into the file name and saves the last seconds as a clip with `F8`. Only the DBD window is in the picture; PC sound (or only that of DBD), Discord and microphone each get a track of their own. Cut, hide names and share right in the clip editor. Works in "Windowed Fullscreen". If you prefer OBS Studio, keep using it.
- **Optional:** choosing the server region, connections to Spotify, YouTube and an AI service.
- **Minimal or Everything:** if you like, Fog Scout shows only the map, its name and the round time; you can add loadouts. Switch at any time at the top of the overview.

The program speaks English, German, Italian, Russian, Chinese, Japanese and Korean.

AI helps with the development of Fog Scout. A human has full control, works on the code as well and approves every version.

## Installation

1. Download `FogScout-Setup-<version>.exe` from the [latest release](https://github.com/senisinx/fog-scout/releases/latest). Not "Code" → "Download ZIP": that copy does not update itself.
2. Run it. The setup is not signed, so Windows SmartScreen may warn you: "More info" → "Run anyway". Only do this with a file from this page; you can [check the download](SECURITY.md#check-a-download--download-prüfen) first. Windows then asks for administrator rights.
3. Accept the terms of use. Fog Scout then starts with a short guided setup.

After starting, Fog Scout asks GitHub for a new version and installs it only if you agree (Settings → General).

## First steps

1. In the guided setup, tick the language of your game, then choose "Minimal" or "Everything" and where the map goes.
2. In Dead by Daylight, choose the display mode "Windowed Fullscreen".
3. "Test overlay" on the Overlay page (with "Minimal": Settings → Map in the game) shows the map right away. Then just play.

| Hotkey | |
|---|---|
| `Ctrl+Alt+M` | map on/off |
| `Ctrl+Alt+V` | next layout of the map |
| `Ctrl+Alt+S` | scan the screen now |
| `Ctrl+Alt+X` | wrong map: discard it |
| `Ctrl+Alt+P` | move the overlay with the mouse |
| `Ctrl+Alt+R` | rotate the map |
| `F8` / `F9` | with recording set up: save a clip / start and stop recording |

All hotkeys can be seen and changed under Settings → Hotkeys.

## Requirements

- Windows 10 or 11 (64-bit); Dead by Daylight from Steam, Epic Games or the Microsoft Store.
- Display mode "Windowed Fullscreen" (recommended) or "Windowed".
- Any screen size, best from 1920×1080; in a small window on a larger screen the overlay is hidden by default. On ultrawide screens the map goes into the black bar beside the game.

## Questions

**Can I get banned for this?** Nobody can promise that you will not. There is no official approval for map overlays, and the decision is BHVR's. If you do not want that risk, do not use Fog Scout.

**The map is not visible.** Set DBD to "Windowed Fullscreen" and press "Test overlay". Still nothing? [Report it](#report-a-problem).

**The map is not recognised.** Check the game language under Settings → Detection, or pick the map on the Maps page.

**Where is my data?** In `%LOCALAPPDATA%\FogScout` (with `start.bat`: in the program folder). Settings → General → "Back up everything (ZIP) …" makes a copy.

**How do I uninstall it?** Windows Settings → Apps. This also removes Fog Scout's server blocks. Your data stays until you delete the folder above.

## Fair play

**What it does not do:** it sends no input to the game, does not access the game process or its memory, and does not read or change game files.

**What it reads from the game:** only what is visible on your screen, window information and whether the mouse pointer is visible. From that it reads the map name, the lobby, the end of the round, the Bloodpoints and the score. If you switch it on, also the loadouts from the pause menu with the names beside them (only to match them) and the survivors' hook stages; both are off by default.

**What else it reads, depending on your settings:** certain keys and gamepad buttons (off by default), system values, the song being played, your Steam screenshots of DBD and a match file saved by your browser.

**What can count as an advantage:** Fog Scout shows a static map and what was visible on your own screen, nothing hidden. But loadouts, hook stages and timers that start by themselves (all off by default) stay visible longer than in the game. They are more likely to count as an advantage than the map.

**What the rules say:** Behaviour names third-party software that gives an unfair advantage as a reason for a permanent ban ([Game Bans](https://support.deadbydaylight.com/hc/en-us/articles/45521322753428-Game-Bans)). We know of no official approval for map overlays, and Fog Scout is not approved. The decision is Behaviour's. Following the game's rules is your responsibility. Tournaments and leagues have their own rules.

**Server regions:** only if you choose regions does Fog Scout change the Windows hosts file, a setting for the whole PC. Windows asks for administrator rights; "Allow all" undoes it. We know of no statement by BHVR about such region tools; the [EULA](https://deadbydaylight.com/eula/) forbids interfering with the connection to the servers. Here too: at your own risk.

## Privacy

No server of its own, no account, no telemetry, no advertising. Your data stays on your PC. Fog Scout goes online only for updates (GitHub), for the ping on the Server page (Amazon) and for connections you switch on or start yourself. Details: [`PRIVACY.md`](PRIVACY.md).

If you record other people's voices, for example from Discord, everyone in the call must agree. That is up to you.

## Report a problem

- **Bugs:** [fill in the form](https://github.com/senisinx/fog-scout/issues/new?template=bug.yml) and paste the text from "Copy diagnostics" (Log page).
- **Ideas and feedback:** [use this form](https://github.com/senisinx/fog-scout/issues/new?template=idea.yml), or just talk about it in the [Discussions](https://github.com/senisinx/fog-scout/discussions). Both need a GitHub account.
- **Without GitHub:** write to `senisin` on Discord.
- **Debug pictures** can show player names. Look at them before you share them.
- **Security problems:** please report them privately, see [`SECURITY.md`](SECURITY.md).

## Running it from source

For developers; everyone else should use the setup. With Python 3.12 to 3.14 and Git, clone the repository and run `start.bat`. It sets up its own environment and follows the branch `main`, the released state. Tests: `python -m pytest tests`.

## License

Copyright (c) 2026 senisinx. All rights reserved. You may download Fog Scout free of charge and use it privately. Copying, modifying, redistributing or publishing the program or its source code needs written permission. Third-party parts have their own licenses. The terms in [`LICENSE`](LICENSE) apply.

Dead by Daylight is a trademark of Behaviour Interactive. The game and its graphics belong to Behaviour Interactive.

## Thanks and sources

- **Callout maps:** by **Lethia** and **diesermerlin** ([hens333.com/callouts](https://hens333.com/callouts/)), used with permission from Hens. The permission covers Fog Scout only; for anything else, ask the creators.
- **Map and realm names** with translations: **Luca Fontanot**, [DBD Map Overlay](https://github.com/LucaFontanot/dbd-map-overlay), Apache License 2.0, adapted.
- **The calculator's numbers and the pictures of perks, items, add-ons and offerings:** [Dead by Daylight Wiki](https://deadbydaylight.wiki.gg). Only numbers were taken, no text (the wiki's texts: CC BY-NC-SA 4.0). The pictures are game graphics by Behaviour Interactive Inc.; all rights are theirs. There is no free license for them and `LICENSE` does not cover them. They are used non-commercially as fan content and will be removed if the rights holder asks.

All parts and licenses: [`THIRD_PARTY.md`](THIRD_PARTY.md).
