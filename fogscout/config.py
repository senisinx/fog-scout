"""User settings (settings.json next to the program)."""
from __future__ import annotations

import copy
import json
import logging
import math
import os
import re
import time

from . import fsops, scope

log = logging.getLogger(__name__)

HUD_SHOWN = ("above", "left", "right", "custom")    # settings.sysinfo values that show the system values
SETTINGS_VERSION = 17

DEFAULTS = {
    "settings_version": SETTINGS_VERSION,
    "scope": "",                       # FSC-0081: "all" | "minimal" | "" never chosen (scope.py; the switches here are those of "all")
    "minimal_loadouts": False,         # … the loadouts added to "Minimal"; "all" goes by overlay.show_loadouts
    # languages the game may show map names in (en, de, fr, es, es-MX, it, pl, pt-BR, tr)
    "languages": ["en", "de"],
    "game_lang_auto": True,             # 1.48: a banner in a game language not ticked ticks it (gamelang.py)
    "auto_detect": True,
    "scans_per_second": 5,
    "hide_after_match": True,
    "pause_in_menus": True,             # hide the overlay while a DBD menu is open (mouse pointer visible)
    "window_capture": True,             # DBD in the background: picture via Windows Graphics Capture (like OBS)
    "overlay": {
        "anchor": "auto",              # auto | top-left | top-right | bottom-left | bottom-right | custom
                                        # auto = in the black bar left of a 16:9 picture, else top-left
        "native_window": True,          # Windows: native layered window (False = Qt window)
        "style": "classic",             # 1.3: look of the cards – classic | glass | chips | line (skin.py)
        "pos_x": 0.0,                   # anchor=custom: 0 = left edge, 1 = right edge of the free space
        "pos_y": 0.0,                   # anchor=custom: 0 = top, 1 = bottom
        "margin": 0.012,                # distance to the window edge (fraction of the game height)
        "height": 0.36,                 # overlay height as a fraction of the game height
        "opacity": 0.85,                # of the map (+ its lines); the other cards have their own (1.2.7)
        "hud_opacity": 0.85,
        "today_opacity": 0.85,
        "media_opacity": 0.85,
        "only_when_game_focused": True,
        "show_caption": False,          # the map pictures already carry their name
        "show_timer": True,             # round timer below the map (map shown -> map gone)
        "show_waiting": True,           # no map on screen: small card "Warte auf Map" + lobby state
        "transparent": True,            # transparent area around the map (off = dark rectangle)
        "keep_in_bar": True,
        "map_screen": "game",           # 1.57.159: "game", or the number of another screen from the left ("1" …)
        "cards_same_width": True,       # 1.8.29: system values / today / music in the same bar share one width
        "info_pos": "below",            # 1.8.24: timer/record/server below / above the map, custom or "inside" it (1.8.34: "inside_top" = inside, above the map)
        "info_xy": None,                # … their own place (centre as shares of the window)
        "fill_bar": False,              # 1.11.12: the map as wide as its black bar, its height follows from that
        "grow_past_bar": False,         # a map bigger than the bar may reach into the game picture (1.65.4)            # ultrawide: shrink/move the map so it stays inside the black bar
        "same_size": False,             # 1.57.161: every map in the same square, one size for all maps
        "show_name": True,              # 1.57.161: realm and map name in the header of the modern cards
        "map_heights": {},              # map id -> own size (hotkeys / mouse wheel with that map on display)
        "map_rotations": {},            # map id -> map turned clockwise by 90/180/270° (button / hotkey)
        "floor_auto": True,             # maps with floors (Midwich): all one below the other (False: bottom only)
        "show_record": False,           # own record on the map below the timer (official match data); 1.11.11 off
        "show_streak": False,           # 1.57.118: the streak of the killer / as survivor on the record's line
        "show_notes": True,             # 1.8.54: own note on the map below the timer (mapnotes)
        "show_last_round": False,       # "Zuletzt hier": date (+ official result) of the own last round on the map
        "show_score": True,             # 1.57.56: the points counted from the score events (scorecount.line)
        "score_style": "rings",         # 1.57.64: how they look – rings / bars / line (scoreview.STYLES)
        "score_dir": "auto",            # FSC-0082: across / down (scoreview.DIRS); auto = as each look always was
        "show_map": True,               # off: overlay shows only the timer and its lines
        "show_info": True,              # 1.9.x: the element "Infos" (timer, server, record, last round, note) on/off
        "show_media": True,             # "Läuft gerade": music of the Windows media controls (1.64)
        "media_pos": "bottom_right",    # its own window: below / bottom_right / bottom_left / custom (1.64.7)
        "media_xy": [1.0, 1.0],         # custom: share of the free room in the DBD window (dragged in edit mode)
        "media_progress": True,         # music card: how far the song is (bar + times, 1.64.7)
        "map_style": "classic",         # callout maps: classic = as supplied / dark = see-through floor (1.66)
        "media_cover_shape": "style",   # 1.8.24: the cover round / square / like the style
        "media_style": "big",           # music card: big = cover on top (1.64.7) / compact = cover left (1.64)
        "media_scale": 1.0,             # size of the music card (slider 60–200 %)
        "media_cover": True,            # album cover left of title and artist
        "media_videos": True,           # 1.8.4: a video (YouTube, Twitch …) shows too ("▶ Titel"); off = music only
        "media_next_pos": "below",      # 1.8: the Spotify queue below the song / right of it
        "media_next_n": 3,              # … how many coming tracks (1–5)
        "map_backdrop": False,          # dark area with rounded corners behind the map and its lines (1.2.4)
        "hud_backdrop": False,          # … behind the system values / "today"
        "hud_rows": {"cpu": True, "gpu": True, "spot": True, "vram": True, "ram": True,   # rows shown (1.2.8)
                     "fps": False,      # FPS from HWiNFO's shared memory (hard rule): an extra, off by default
                     "core": False, "power": False},     # busiest core, CPU power: in every view, off by default
        "stack_gap": 8,                 # px at 1440p between stacked cards / above the map (1.2.8)
        "bar_align": "centre",
        "bar_limits_on": False,         # 1.8.14: limiter lines at the top/bottom of the black bars
        "bar_limits": [0.08, 0.08, 0.08, 0.08],   # left top, left bottom, right top, right bottom (share of the height)
        "bar_limits_same": False,       # 1.8.17: each bar has lines of its own (on: dragging one moves the other too)          # left / centre / right: cards and the map "auto" in the black bar (1.2.8)
        "media_accent": True,           # music card: progress bar in the cover's main colour (1.2.4)
        "media_remaining": True,        # … time left ("−1:46") right of the bar instead of the length
        "media_backdrop": True,         # … on a dark half-transparent area
        "media_fade": True,             # … fades in/out (also on a new song)
        "fade": True,                   # map, system values and "today" fade in/out too (1.2.9)
        "text_scale": 1.0,              # name/timer/info lines of the map, independent of its size (1.65)
        "hud_view": "rows",             # 1.57.75: rows (text) / curves / meters / compact / bar (sysview.VIEWS)
        "hud_scale": 1.0,               # size of the system values / "today" (60–200 %, 1.64.9)
        "show_today": True,             # block "today" (rounds, play time, kills/escaped, clock; 1.62)
        "today_pos": "below",           # 1.2.6: its own element – below the system values / bottom_right /
        "today_xy": [1.0, 0.0],         #   bottom_left / custom (centre of the card as a share of the window)
        "today_scale": 1.0,             # size of "today" (slider 60–200 %)
        "today_backdrop": False,        # dark area behind "today"
        "today_streak": False,          # row "Serie" in "today": wins (3K+) / escapes in a row of the running session
        "show_inputs": False,           # 1.39: the input card "Eingaben" (keys / mouse / gamepad held right now)
        "inputs_layout": "auto",        #   auto (device used last) / keyboard / gamepad
        "inputs_pos": "bottom_right",   #   bottom_left / bottom_right (in the black bar) / custom
        "inputs_xy": [0.9, 0.9],        #   custom: centre of the card as a share of the window
        "inputs_scale": 1.0,            #   size (slider 60–200 %)
        "inputs_opacity": 0.85,
        "inputs_backdrop": True,        #   dark area behind the keys
        "show_loadouts": False,         # 1.57: the other survivors' loadouts read from the pause menu
        "loadouts_items": True,         #   item and add-ons beside the perks
        "loadouts_offering": True,      #   1.57.141: the offering beside the perks (as the killer the whole card)
        "loadouts_pos": "hud",          #   hud (beside DBD's survivor list) / name (below each name, 1.57.3) / custom
        "loadouts_style": "diamond",    #   1.57.3: diamond (2×2) / row (the four side by side)
        "loadouts_look": "picture",     #   1.57.25: picture (the slots cut from the menu) / icons (the names read)
        "loadouts_xy": [0.05, 0.6],     #   custom: centre as a share of the window
        "loadouts_scale": 1.0,          #   size (slider 50–200 %): DBD's HUD scale can be set
        "loadouts_opacity": 0.9,
        "show_charts": False,           # 1.57.73: the element "Diagramme" (charts.CATALOGUE)
        "charts": ["score", "kills", "form"],   # the charts switched on (ids, at most charts.MAX_PICKED)
        "charts_pos": "under_music",    #   stacked like "today" (layout.place_cards) / bottom corners / custom
        "charts_xy": [0.94, 0.75],      #   custom: centre of the card as a share of the window
        "charts_scale": 1.0,            #   size (slider 60–200 %)
        "charts_opacity": 0.9,
        "charts_backdrop": True,        #   dark area behind the charts (look "classic")
        "charts_look": "classic",       #   1.57.74: classic / map / glass / line (charts.LOOKS)
        "charts_dense": False,          #   1.57.74: one row per chart
        "show_timers": False,           # 1.57.116: the element "Timer" (timers.py) – countdowns started by a hotkey
        "timer_slots": ["unhook", "bt", "ds", "otr"],   # the hotkeys timer_1 … timer_4 ("" off, "own" the own timer)
        "timer_own_name": "",           #   the own timer: its label (at most 8 characters) …
        "timer_own_s": 90,              #   … and its seconds (1–3600)
        "timers_pos": "under_today",    #   stacked like the charts (layout.place_cards) / bottom corners / custom
        "timers_xy": [0.94, 0.6],       #   custom: centre of the card as a share of the window
        "timers_scale": 1.0,            #   size (slider 60–200 %)
        "timers_opacity": 0.9,
        "timers_backdrop": True,        #   dark area behind the timers (look "classic")
        "timers_look": "classic",       #   classic / map / glass / line (charts.LOOKS)
        "timers_sound": True,           #   a sound when a timer ran out (local, like the lobby notice)
        "show_duel": False,             # 1.57.125: the element "1v1" (duel.py) – the chase clock's scoreboard
        "duel_pos": "top",              #   top centre of the game picture / custom
        "duel_xy": [0.5, 0.09],         #   custom: centre of the board as a share of the window
        "duel_scale": 1.0,              #   size (slider 50–200 %)
        "duel_opacity": 0.95,
        "duel_me": "",                  #   the two sides' names ("" = ICH / GEGNER), at most 12 characters
        "duel_them": "",
        "hook_row": False,              #   1.57.121: the survivors' hook stages as a row (as the killer) …
        "timers_auto_unhook": False,    #   … an unhook seen in DBD's survivor list starts the unhook timers …
        "chase_stop_on_down": False,    #   … a down seen there stops the running chase (hookstate.py)
        "locked": [],                   # 1.46: elements locked in place ("map", "hud", "today", …) – not dragged
    },
    "hotkeys": {
        "toggle_overlay": "ctrl+alt+m",
        "next_variant": "ctrl+alt+v",
        "scan_now": "ctrl+alt+s",
        "next_map": "ctrl+alt+right",
        "prev_map": "ctrl+alt+left",
        "bigger": "ctrl+alt+up",
        "smaller": "ctrl+alt+down",
        "edit_position": "ctrl+alt+p",
        "rotate_map": "ctrl+alt+r",
        "next_floor": "ctrl+alt+f",     # not E: Ctrl+Alt+E is AltGr+E = € on German keyboards
        "reject_map": "ctrl+alt+x",
        "mark_clip": "f8",              # 1.4.2: a mark in the running OBS recording (single key: only while DBD is in front)
        "record_toggle": "f9",          # 1.15: start / stop an OBS recording by hand (only while DBD is in front)
        "record_pause": "f10",          # 1.15: pause / resume the recording on air
        "timer_1": "",                  # 1.57.116: start the element "Timer"'s slots (off until the user sets a key)
        "timer_2": "",
        "timer_3": "",
        "timer_4": "",
        "timer_clear": "",
        "chase_toggle": "",             # 1.57.117: the 1v1 chase clock – start/stop, the other side's turn, reset
        "chase_swap": "",
        "chase_reset": "",
        "streak_win": "",               # 1.57.118: the last round as a win / a loss for the streaks (own verdict)
        "streak_loss": "",
    },
    "overlay_on": True,               # 1.8.18: master switch – off hides every overlay window, detection goes on
    "overlay_small_off": True,        # 1.8.62: a small DBD window (app_place.small_window) hides it the same way
    "ui_language": "auto",            # auto (Windows language) | de | en
    "dark_mode": True,
    "color_theme": "gold",              # control window: qt_theme.THEMES (accent colour)
    "accent_custom": "#2f8fe0",         # control window: own accent (color_theme "custom", qt_theme.derive_accent)
    "oled_black": False,                # control window: almost black instead of the dark greys (qt_theme.OLED)
    "ui_zoom": 1.0,                     # control window: font size factor (qt_theme.ZOOMS)
    "qt_geometry": "",                  # control window: QWidget.saveGeometry() as base64
    "stage_geometry": "",               # 1.57.160: the window with all overlay elements (StageWindow), the same way
    "card_order": {},
    "tab_order": {},                    # 1.7.6: {page: {tabs id: [tab ids]}} – the user's order of the tab rows
    "nav_order": [],                    # 1.7.6: page keys in the user's order of the navigation
    "rec_sort": "new",                  # 1.57.91: order of recordings › Runden (recindex.SORTS)
    "clips_sort": "new",                # … and of › Clips
    "rounds_view": "tiles",             # 1.57.84: recordings › Runden as tiles too
    "player_part": True,                # FSC-0111: the player of the recordings page: only the game, without black borders
    "player_volume": 100,               # … and how loud it plays (percent)
    "clips_view": "tiles",              # 1.57.83: recordings › Clips as tiles with a picture, or "list" (the table)
    "nav_collapsed": False,             # 1.57.80: the navigation folded to its icons by the user (the arrow at its foot)
    "hidden_columns": {},             # 1.3.6: {"col|col|…" of a table: [column ids]} hidden by a right-click
    "layout_per_size": True,            # overlay: place and size of every element per DBD window size (1.65)
    "layout_auto_preset": True,         # 1.57.166: another kind of window (16:9 ↔ ultrawide, 1080p ↔ 2K ↔ 4K) seen for the first time starts with its preset
    "layouts": {},                      # {"3440x1440": layoutmem.snapshot(...)}
    "own_presets": {},                  # 1.57.42: the user's named layouts {name: layoutmem.snapshot(...)}
    "preset_last": {},                  # FSC-0082: {window size or "": "own:<name>" / "std:<key>"} – the preset applied or saved last, this PC
    "layout_key": "",                   # the window size the current layout belongs to                   # control window: own order of the cards {page: {run: [card ids]}}
    "log_categories": ["Erkennung", "Overlay", "System", "Fehler"],
    "ocr_threads": 2,
    "save_debug_images": False,
    "corpus_save": True,                # 1.38.29: keep the banner of every detection (corpus/) for "Erkennung prüfen"
    "show_advanced": False,             # log page (1.8.78; before: detection tab): technical options unfolded
    "tray": True,                       # minimise into the notification area
    "autostart": True,                  # start with Windows (shortcut in the Startup folder) unless switched off
    "lobby_notify": True,               # sound + notification when a lobby was found
    "lobby_remind": True,               # … and when its countdown runs out while READY is not pressed
    "notify_background_only": True,     # only while DBD is not the active window
    "score_track": True,                # 1.57.56: count the score events top right in a match (scoreevents/scorecount)
    "hud_result": True,                 # 1.57.134: keep the survivor list's end with the round (measured, shown nowhere)
    "bp_cap_notify": True,              # 1.13: sound + notification when a round left the bloodpoint balance unchanged (cap)
    "banner_missed_notify": True,       # sound + notification when no banner came within a minute of the match start
    "session_notify": True,             # 1.38.27: notification with the session's numbers once DBD was closed
    "official_remind": True,            # 1.57.130: … and when official.REMIND_AT rounds are not on the stats page yet
    "auto_update": True,                # start.bat: pull the newest state from GitHub before starting;
                                        # the installed program: look for a new release after the start
    "update_auto": False,               # 1.57.180: installed program – install it without a click (else a pop-up asks)
    "update_tried": 0,                  # 1.57.180: build last installed without a click – never tried twice (restart loop)
    "user_aliases": {},                 # own assignments of unknown banner texts: {map_id: [text, ...]}
    "map_notes": {},                    # 1.8.54: own notes per map, shown with the map: {map_id: text}
    "map_favorites": [],                # 1.57.103: map ids with the star on the maps page (chip "Favoriten")
    "killer_notes": {},                 # 1.38.30: own notes per killer, shown below the map's once the killer is known
    "welcome_seen": False,              # the setup assistant of the first start was finished or skipped
    "setup_open": False,                # FSC-0094: it was shown by itself and is neither yet: it comes again at the next start
    # FSC-0094: the introduction (tour.py). tour_state: new | offer | running | skipped | done; tour_at: the station it is at
    # (its id); tour_seen: ids of the chapters asked about and answered; tour_ask: ask about a chapter at all
    # tour_new: the first setup was made with the introduction there: this user is new, also once rounds are stored
    "tour_state": "new", "tour_at": "", "tour_seen": [], "tour_ask": True, "tour_new": False,
    "official_hint": True,              # FSC-0094: the overview's hint about the match data; off once clicked away or a file came
    "own_file_window": False,           # test round 2.0: Fog Scout's own file window instead of the one of Windows
    "ui_motion": "auto",                # FSC-0094: movement in the window: auto (as Windows says) | on | off
    "seen_version": "",                 # 1.8.79: the version last run – the overview lists what is new since
    "killer_aliases": {},               # killer names as read (skins, new killers): {fold(name): "The Nurse"}
    "stats_mode": "",                   # 1.8.51: game-mode filter of the statistics, "" = all modes
    "hide_farming": False,              # 1.11.5: "Farming ausblenden" – statistics, recordings and clips without farming rounds
    "export_columns": [],               # 1.8.91: columns of the export dialog ([] = roundexport.DEFAULT_COLUMNS)
    "export_format": "csv",             # 1.8.91: csv | text
    "official_open_after_dbd": False,   # open stats.deadbydaylight.com once DBD was closed (userscript saves the matches)
    "official_dir": "",                 # where the userscript's files land ("" = the Windows download folder)
    "official_guide": {},               # FSC-0095: browser and step of the guide (matchguide.Guide.state)
    "official_notify": True,
    "farming_crossplay": True,          # 1.2.20: a round whose lobby showed cross-play off is a farming round
    "farming_region": "ap-southeast-1",  # … and every round on this server region ("" = none)
    "rounds_deleted": [],               # FSC-0026: [start, map id] of the rounds deleted by hand (newest last, at most
                                        # official.DELETED_MAX) – their match must not come back as a round of its own;
                                        # FSC-0047: [start of the match, map id, "match"] when the match was known
    "matches_since": None,              # FSC-0047: official matches from this time on count without a round of their own;
                                        # 0 = all, None = not decided yet: from the oldest own round on
    "delete_open": None,                # FSC-0047: a deletion of rounds that is not finished (StatsTab._delete_begin)
    "farming_ignored": [],              # 1.6.1: rounds (repr of the start) not to offer as farming again
    "farming_opponents": [],            # 1.8.73: characters (as the stats page names them) you only meet while farming
    "rec_on": False,                    # 1.4: round recordings with OBS (obs-websocket on this PC)
    "rec_source": "obs",                # FSC-0099: who records – "obs", or "own" = Fog Scout itself, which counts only with …
    "rec_own_told": False,              # … this: what it records was read and confirmed (SettingsTab._rec_source_changed)
    "rec_own_pc": True,                 # … all that the PC plays but the Discord app; the voices of others only when chosen:
    "rec_own_dbd": False,               # FSC-0141: the game's sound alone, instead of the PC's (rules: docs/regeln/aufnahme.md)
    "rec_own_other": False,             # FSC-0142: … and beside it all the rest but the Discord app, on a track of its own
    "rec_own_discord": False,           # never taken over from the switches for OBS
    "rec_own_mic": False,
    "rec_own_mic_id": "",               # which microphone, "" = the one Windows has as its default …
    "rec_own_mic_name": "",             # … and what it is called, for as long as it is not plugged in
    "rec_own_clip_pc": None,            # … the PC's sound in clips and uploads too; None = never decided: it is not
    "rec_port": 4455,
    "rec_password": "",                 # 1.16.2: DPAPI-protected (spotify.protect), clear text before – read both
    "rec_volume": "",                   # the recording folder's drive (volume GUID) + path on it + last path
    "rec_rel": "",
    "rec_folder": "",
    "shots_folder": "",          # 1.12: the user's own screenshot folder instead of Steam's (empty = Steam's DBD folder)
    "rec_limit_gb": 0,                  # 0 = the whole drive (older recordings go when it fills up)
    "rec_pre": False,                   # save OBS's replay buffer at the banner (1.5.5: off – it holds the lobby)
    "rec_tail_s": 5,                    # 1.4.1: seconds recorded after the detected end (result screen)
    "rec_buffer_auto": True,            # 1.4.1: start/stop OBS's replay buffer with DBD
    "rec_obs_start": False,             # 1.8.47: start OBS when DBD starts (OBS stays open afterwards)
    "shuffle_used": [],                 # 1.57.120: the Killers the shuffle drew in the running round of its roulette
    "calc_steps": False,                # FSC-0115: the calculator's "So kommt die Zeit zustande" is open
    "calc_builds": [],                  # FSC-0115: builds saved in the calculator (gencalc.clean_builds)
    "rec_scenes": False,                # 1.57.119: OBS's scene follows the game between the two scenes named here
    "rec_scene_lobby": "",
    "rec_scene_match": "",
    "rec_window": False,                # 1.8.41: our window capture of DBD in OBS instead of the monitor
    "rec_overlay": False,               # 1.8.89: our overlay as an image source over that window capture
    "rec_overlay_off": ["loadouts"],    # 1.57.178: elements left out of that picture (SettingsTab.OVERLAY_FEED's names)
    "rec_merge": False,                 # 1.4.2: pre-roll + round → one file (1.5.5: off – played too fast at the user's PC)
    "rec_farming_days": 7,              # 1.8.23: farming recordings go after this many days (0 = never)
    "rec_farming_dir": True,            # 1.5.3: recordings of farming rounds go into the subfolder "Farming"
    "rec_farming_volume": "",           # FSC-0132: … or into this folder, on another drive too (kept as the recording folder is)
    "rec_farming_rel": "",
    "rec_farming_folder": "",
    "rec_farming_was": [],              # … and those chosen before (recroots.former): their recordings stay in the list
    "rec_clips_volume": "",             # FSC-0133: clips into this folder, in the same way
    "rec_clips_rel": "",
    "rec_clips_folder": "",
    "rec_clips_was": [],
    "rec_own_was": [],                  # the recording folders of before (as rec_farming_was): parts of a recording may be left there
    "rec_early": True,                  # 1.6: start at the end of the loading screen (spawn), the banner names it
    "rec_instant": True,                # 1.6: F8 also saves the last seconds of the replay buffer as a clip
    "rec_clip_s": 30,
    "rec_obs_before": {},               # 1.29: OBS's values before "In OBS einstellen" (recquality) – "Zurücksetzen"
    "rec_clip_notify": True,            # 1.8.13: a short notification for the F8 clip (also while DBD is in front)
    "rec_audio": True,                  # 1.6: set OBS's audio sources when DBD starts
    "rec_audio_dbd": True,
    "rec_audio_discord": False,         # 1.57.216: the voices of others only when chosen (before: on; _load keeps it)
    "rec_audio_desktop": False,
    "rec_audio_mic": False,
    "rec_voices_told": False,           # 1.57.216: "everyone you hear must agree to the recording" was shown once
    "rec_tracks": True,                 # 1.8.6: every sound source on its own OBS track (1 all, 2 game, 3 Discord, 4 mic)
    "rec_clip_sources": ["dbd", "discord", "mic", "other"],   # 1.8.6: what the F8 instant clip keeps when the buffer
                                        # file has the tracks; 1.11.4: every source (was game + microphone)
    "clip_mode": "copy",                # 1.5.1: clip editor – "copy" (key frames, fast) / "exact" (re-encoded)
    "clip_sound": True,                 # 1.5.1: clip editor plays the sound while previewing (Windows)
    "clip_target_mb": 10,               # 1.6.1: clip editor "Für Discord" – stays under this many MB
    "clip_purpose": "",                 # FSC-0080: what the editor's last export was for (clipedit.PURPOSES, "set" = as set)
    "clips_hide_shared": False,         # FSC-0080: the clips page without those exported for Discord
    "clip_codec": "h264",               # 1.15: clip editor, re-encoded clips – h264 | hevc
    "clip_quality": "balanced",         # … fast | balanced (= x264 CRF 18 as before) | high
    "clip_height": 0,                   # … picture height of the clip (0 = as recorded, else 1440/1080/720)
    "clip_hw": "auto",                  # … encoder: "" CPU | auto (first working graphics-card encoder) | nvenc/amf/qsv
    "clip_censor_on": False,            # 1.7.2: clip editor hides the censor boxes when saving
    "clip_censor_style": "pixel",       # pixel | blur | black
    "clip_draw_colour": "",             # FSC-0110: the free colour of the drawings chosen last (#rrggbb), "" = none yet
    "clip_censor_boxes": [],            # [[x, y, w, h] …] as fractions of the picture (the names stay put)
    "clip_censor_formats": [],          # FSC-0086: … [x, y, w, h, part]: for which picture format each is (keptboxes)
    "clip_mix_on": {"dbd": True, "discord": True, "mic": True},     # 1.8.6: clip editor sound mix – source on/off
    "clip_mix_vol": {"dbd": 100, "discord": 100, "mic": 100},       # and its level in percent (MIX_MAX 150)
    "editor_layout": {},                # 1.16: the editor window's panels (splitter sizes, library/inspector shown)
    "editor_autosave": True,            # 1.18.1: the big editor saves its project by itself (off: only Strg+S)
    "spotify_on": False,                # 1.8: "Als nächstes" from the Spotify Web API on the music card (user's pick)
    "spotify_client_id": "",            # the Client-ID of the app the user registered in Spotify's dashboard
    "spotify_token": "",                # the refresh token, DPAPI-protected (spotify.protect), PC-specific
    "youtube_on": False,                # 1.10: clips go to YouTube by themselves (user's pick; the queue runs either way)
    "youtube_client_id": "",            # the OAuth client ("Desktop app") the user made in the Google Cloud console …
    "youtube_client_secret": "",        # … and its secret, DPAPI-protected (spotify.protect), PC-specific
    "youtube_token": "",                # the refresh token, DPAPI-protected, PC-specific
    "youtube_privacy": "private",       # private | unlisted | public (ytupload.PRIVACY)
    "youtube_one_sound": True,          # FSC-0021: a copy with one audio track goes up, not the file with every source's track
    "youtube_queue": [],                # until FSC-0032 the pending uploads, now ytupload.QUEUE_FILE: only taken over …
    "youtube_quota": {},                # … with the day's count, then emptied (YouTubeUpload._yt_old_values)
    "youtube_playlists": False,         # 1.11: videos go into playlists after the upload (login asks for the wider scope)
    "youtube_playlist_clip": "",        # playlist id for clips …
    "youtube_playlist_round": "",       # … and for rounds ("" = none)
    "youtube_playlist_names": {},       # {id: title} as Google listed them (the two choices)
    "claude_on": False,                 # 1.26: the search (command palette) may ask Claude – only on the user's pick
    "claude_editor": False,             # 1.27: the clip editor may ask Claude („Mit Claude bearbeiten“) – user's pick
    "claude_image": False,              # 1.35: the screenshot editor may send the picture to Claude – user's pick
    "claude_frame": False,              # 1.35: the clip editor may send a still of the recording to Claude
    "claude_stats": False,              # 1.35: the search may ask Claude about summed-up round values
    "edit_templates": [],               # 1.44: [{name, ops}] – applied edits kept as recipes (editcommands.to_template)
    "crash_seen": 0.0,                  # 1.36: time of the last crash the start already asked about (diagnose)
    "loadouts_told": False,             # 1.57: the note on what the loadouts read was shown once
    "inputs_told": False,               # 1.39: the note on what the input card reads was shown once
    "inputs_record": True,              # 1.39.1: with the input card on, a round's inputs go next to its recording
    "claude_model": "opus",             # 1.36: opus | sonnet | haiku – 1.57.183: the newest of that line (askclaude.Models)
    "claude_spent": {},                 # 1.36: {"YYYY-MM": estimated $} – what the requests cost per month, this PC
    # FSC-0016: the AI service for all five functions above – claude | openai | gemini (askai.SERVICES; unknown = claude).
    # Each has its own model, month's cost and key; <name>_told: the user confirmed where questions and pictures go (this PC)
    "ai_service": "claude",
    "openai_model": "sol",              # astra | sol | terra | luna (askopenai.LINES)
    "openai_spent": {},
    "claude_unpriced": {},              # FSC-0022: {"YYYY-MM": requests to a model without a known price} – not in <name>_spent
    "openai_unpriced": {},
    "gemini_unpriced": {},
    "openai_told": False,
    "openai_key": "",
    "gemini_model": "helium",           # carbon | helium | flash-lite (askgemini.LINES)
    "gemini_spent": {},
    "gemini_told": False,               # also: billing is active, 18 or older
    "gemini_key": "",
    "claude_key": "",                   # the user's own Anthropic API key, DPAPI-protected (spotify.protect), PC-specific
    "discover_dismissed": [],           # 1.57.132: overview card "Schon ausprobiert?" – keys clicked away (overview.DISCOVER)
    "palette_recent": [],               # 1.26: ids of the palette's last picks (palette.RECENT_KEPT), PC-specific
    "sysinfo": "right",                 # system values at the top of a black bar: off | left | right | custom
    "sysinfo_pos": [1.0, 0.0],          # sysinfo = custom: 0..1 of the free space in the DBD window (x, y)
}


RECENT_KEPT = 8                         # palette.RECENT_KEPT (palette imports nothing from here)
TOUR_KEPT = 60                          # tour.SEEN_KEPT: ids of chapters, those of other versions among them
# 1.28 (audit F11): settings whose type the code relies on – a hand-edited "claude_on": "false" counted as on
TYPED = {"claude_on": bool, "claude_editor": bool, "claude_image": bool, "claude_frame": bool, "claude_stats": bool,
         "claude_model": str, "claude_spent": dict, "ai_service": str, "openai_model": str, "openai_spent": dict,
         "claude_unpriced": dict, "openai_unpriced": dict, "gemini_unpriced": dict,
         "openai_told": bool, "gemini_model": str, "gemini_spent": dict, "gemini_told": bool,
         "palette_recent": list, "rec_obs_before": dict,
         "tour_state": str, "tour_at": str, "tour_seen": list, "tour_ask": bool, "tour_new": bool, "ui_motion": str, "own_file_window": bool,
         "official_hint": bool, "setup_open": bool,
         "discover_dismissed": list}


def _typed(key, value, default):
    """A stored value of a TYPED setting with the expected type, else the default (palette_recent: strings only)."""
    want = TYPED[key]
    if want is bool:
        return value if isinstance(value, bool) else copy.deepcopy(default)
    if want is str or want is dict:
        # 1.38.17 (audit): only bool and list had a branch – a str such as claude_model always fell through to the
        # default, so a picked "haiku"/"sonnet" came back as "opus" at every start (dicts never got here: _merge
        # merges them before, but a stored non-dict for a dict key does, and keeps the default as before)
        return value if isinstance(value, want) else copy.deepcopy(default)
    if not isinstance(value, list):
        return copy.deepcopy(default)
    return [v for v in value if isinstance(v, str)][:TOUR_KEPT if key == "tour_seen" else RECENT_KEPT]


# 1.57.70 (deep review STAB-01, 156 of 1 980 fuzzed files): a readable settings.json with a wrong type or an absurd
# number ("ui_zoom": 1e9, "languages": 5) passed the load and stopped every start in App.__init__ – now a value whose
# type does not fit its default is replaced by the default (``fixed``, logged), numbers must be finite and within
# NUM_LIMIT, and these keys within their range (the ends of what the controls offer, generously)
NUM_LIMIT = 1e6
RANGES = {"ui_zoom": (0.5, 3.0), "height": (0.01, 1.0), "margin": (0.0, 0.5)}     # these exact keys (overlay.height)
TIMES = ("crash_seen",)                    # seconds since 1970, far above NUM_LIMIT
RANGE_ENDS = {"opacity": (0.0, 1.0), "scale": (0.05, 20.0)}                         # and every key ending "_<end>"


def _range(key: str):
    if key in RANGES:
        return RANGES[key]
    for end, lo_hi in RANGE_ENDS.items():
        if key == end or key.endswith("_" + end):
            return lo_hi
    return None


def amount(v):
    """A stored counter (costs, requests) – 0 for anything that is none: another type, NaN, infinite, negative or absurdly
    large (FSC-0022, 25)."""
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) and 0 < v < 1e9 else 0


def _number(v) -> bool:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    try:
        return math.isfinite(v) and abs(v) <= NUM_LIMIT
    except OverflowError:                                 # an int too big for a float
        return False


def _fits(key: str, value, default) -> bool:
    """Does a stored ``value`` have the shape of ``default`` (bool, number, text, list of texts/numbers)? A default
    of None or an empty list says nothing – anything fits."""
    if default is None:
        return True
    if isinstance(default, bool):
        return isinstance(value, bool)
    if isinstance(default, (int, float)):
        if key in TIMES:
            return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 <= value < 1e11
        if not _number(value):
            return False
        lo_hi = _range(key)
        return lo_hi is None or lo_hi[0] <= value <= lo_hi[1]
    if isinstance(default, str):
        return isinstance(value, str)
    if isinstance(default, list):
        if not isinstance(value, list):
            return False
        if default and all(isinstance(d, str) for d in default):
            return all(isinstance(v, str) for v in value)
        if default and all(_number(d) for d in default):
            return len(value) == len(default) and all(_number(v) for v in value)
    return True


def _merge(base: dict, override: dict, fixed: list | None = None, where: str = "") -> dict:
    out = copy.deepcopy(base)
    for k, v in (override if isinstance(override, dict) else {}).items():
        if isinstance(out.get(k), dict):
            if isinstance(v, dict):
                out[k] = _merge(out[k], v, fixed, f"{where}{k}.")
            # 1.8.38: anything else where the defaults hold a dict ("overlay": null) keeps the defaults
        elif base is DEFAULTS and k in TYPED:
            out[k] = _typed(k, v, base.get(k))
        elif fixed is not None and k in base and k != "settings_version" and not _fits(k, v, base[k]):
            out[k] = copy.deepcopy(base[k])               # 1.57.70 (STAB-01)
            fixed.append(where + str(k))
        else:
            out[k] = v
    return out


def _version(raw: dict) -> int:
    """settings_version of a stored file; a hand-edited odd value counts as current (no migration runs on it)."""
    v = raw.get("settings_version", 1)
    if isinstance(v, bool):
        return SETTINGS_VERSION
    try:
        return int(v)
    except (TypeError, ValueError, OverflowError):        # 1.57.70 (STAB-01): 1e999 = inf stopped Settings()
        return SETTINGS_VERSION


# 1.28 (audit F10): not secret, but this PC's own and not for a file the user passes on: the old YouTube queue held
# the upload session URIs (whoever has one can upload to it for a while) and file paths of the recordings folder
EXPORT_SKIP = ("youtube_queue",)
SECRET_KEYS = ("rec_password", "spotify_token", "youtube_client_secret", "youtube_token", "claude_key",
               "openai_key", "gemini_key")                            # 1.8.38: never in a backup


def export_settings(data: dict, path: str) -> None:
    """Backup of all settings (hotkeys, sizes/rotations per map, own map assignments …) – without the secrets
    (SECRET_KEYS), the YouTube queue (EXPORT_SKIP) and (review F-01) this PC's own values
    (LOCAL_KEYS: folders, setup path, window geometry …): read_backup never takes them from a file anyway, so in a
    shared backup they only told others about this PC. Old backups that still hold them import as before."""
    data = {k: v for k, v in scope.full(data).items() if k not in SECRET_KEYS and k not in EXPORT_SKIP and k not in LOCAL_KEYS}
    fsops.write_atomic(path, json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8"))


# FSC-0099: who records, and the sounds of a recording by Fog Scout itself
OWN_KEYS = ("rec_source", "rec_own_told", "rec_own_pc", "rec_own_dbd", "rec_own_other", "rec_own_discord", "rec_own_mic", "rec_own_clip_pc")
# per-PC values that must not come along from a backup (other folder / other machine)
# FSC-0026: "rounds_deleted" = when and where the user played, only good beside this PC's own rounds.jsonl
LOCAL_KEYS = ("rounds_deleted", "own_file_window", "rec_own_mic_id", "rec_own_mic_name", "matches_since", "delete_open", "setup_version", "setup_root", "qt_geometry", "stage_geometry", "official_dir", "official_guide", "layouts", "layout_key",
              "preset_last", "rec_volume", "rec_rel", "rec_folder", "rec_password", "spotify_token", "seen_version",
              "rec_farming_volume", "rec_farming_rel", "rec_farming_folder", "rec_farming_was", "rec_own_was",
              "rec_clips_volume", "rec_clips_rel", "rec_clips_folder", "rec_clips_was",
              "youtube_client_id", "youtube_client_secret", "youtube_token", "youtube_queue", "youtube_quota", "shots_folder",
              "editor_layout", "claude_key", "openai_key", "openai_spent", "openai_told",
              "gemini_key", "gemini_spent", "gemini_told", "palette_recent",
              "claude_unpriced", "openai_unpriced", "gemini_unpriced",
              "rec_obs_before", "claude_spent", "crash_seen", "srv_ping_seen", "update_auto", "update_tried",
              "rec_voices_told", "tour_at", "tour_new", "setup_open",
              # FSC-0099: a file never switches the recording by Fog Scout itself on, nor a sound of it
              *OWN_KEYS,
              # 1.57.194: the YouTube account's playlists (titles, ids) – the account's, not a setting to pass on
              "youtube_playlist_names", "youtube_playlist_clip", "youtube_playlist_round")


# FSC-0094: how far the user is with the introduction. A reset leaves it (like welcome_seen: nothing is shown twice), and a
# backup never takes it back (keep_tour)
TOUR_KEYS = ("tour_state", "tour_seen", "tour_ask", "official_hint")
TOUR_WAY = ("new", "offer", "running", "skipped", "done")           # tour.STATES, from the first to the last


def _tour_of_before(data: dict, ver: int) -> None:
    """Migration to 16: who used the program before the introduction is offered it once – nothing starts by itself."""
    if ver < 16 and data["tour_state"] == "new" and (data.get("welcome_seen") or data.get("qt_geometry")):
        data["tour_state"] = "offer"


def keep_tour(raw: dict, current: dict) -> None:
    """The introduction in a backup (``raw``) beside what is here: the state further on counts, a chapter seen on either side
    is seen, and what was switched off here stays off. A backup from before the introduction changes nothing of it."""
    def way(data):
        value = data.get("tour_state")
        return TOUR_WAY.index(value) if isinstance(value, str) and value in TOUR_WAY else 0
    there = way(raw)
    if TOUR_WAY[there] == "running":                    # its station is not in a backup (tour_at): begun there, offered here
        there = TOUR_WAY.index("offer")
    raw["tour_state"] = TOUR_WAY[max(there, way(current))]
    seen = [_typed("tour_seen", d.get("tour_seen", []), []) for d in (current, raw)]
    raw["tour_seen"] = seen[0] + [v for v in seen[1] if v not in seen[0]]
    for k in ("tour_ask", "official_hint"):
        if current.get(k) is False:
            raw[k] = False


def no_bar_defaults(data: dict) -> dict:
    """1.46.8 (user: "falls 1920×1080, soll das mit schwarzen Balken standardmässig aus sein"): the defaults of a
    screen without black bars beside the picture (layout.side_bars) – system values, "today" and the music card
    stand in those bars; without them they would lie on the game picture, so they start switched off (the map
    stays, top left). Only for settings nobody has chosen yet: a first start, "Alle Einstellungen zurücksetzen"."""
    data["sysinfo"] = "off"
    data.setdefault("overlay", {}).update(show_today=False, show_media=False)
    return data


KEPT_CONTENT = ("map_notes", "killer_notes", "edit_templates", "map_favorites", "calc_builds")   # 1.57.70 (DATA-03): the user's own texts, not settings
_MONTH = re.compile(r"\d{4}-(0[1-9]|1[0-2])", re.ASCII)
KEPT_COSTS = ("claude_spent", "openai_spent", "gemini_spent", "claude_unpriced", "openai_unpriced", "gemini_unpriced")


def reset_data(current: dict, keep_content: bool = True) -> dict:
    """1.2.19 ("Alle Einstellungen zurücksetzen"): the defaults, with the PC-specific values (LOCAL_KEYS) of
    ``current`` kept – the window geometry, the setup marker, the download folder, the rounds deleted by hand; the layouts per window size
    go with the layout (they are layout). ``welcome_seen`` stays: the assistant is not forced again. 1.57.70 (deep
    review DATA-03): the notes per map and killer and the editor's templates stay too (``keep_content``) – they are
    the user's writing, the reset deleted them without a word. FSC-0040: and what the AI services cost per month –
    FSC-0069: without ``keep_content`` (the program did not start with them) only what is a month and an amount."""
    data = copy.deepcopy(DEFAULTS)
    data[scope.KEY] = scope.named(current)           # FSC-0081: who chose "Minimal" does not get everything switched on
    data.update((k, current[k]) for k in scope.CHOICES if isinstance(current.get(k), bool))
    for k in ("setup_version", "setup_root", "qt_geometry", "official_dir", "rounds_deleted", "matches_since", "delete_open"):
        if k in current:
            data[k] = copy.deepcopy(current[k])
    if current.get("welcome_seen"):
        data["welcome_seen"] = True
    for k in TOUR_KEYS + ("tour_at", "tour_new", "setup_open"):
        if k in current:
            data[k] = _typed(k, current[k], DEFAULTS[k])
    _tour_of_before(data, _version(current))
    if keep_content:
        for k in KEPT_CONTENT + KEPT_COSTS:
            if k in current and _fits(k, current[k], DEFAULTS.get(k)) and isinstance(current[k], type(DEFAULTS[k])):
                data[k] = copy.deepcopy(current[k])
    else:
        now = time.strftime("%Y-%m")                      # later ones would push this month out (askai.book)
        for k in KEPT_COSTS:
            if isinstance(current.get(k), dict):
                data[k] = {m: v for m, v in current[k].items() if isinstance(m, str) and _MONTH.fullmatch(m) and m <= now
                           and amount(v)}
    return data


def save_before_reset(data: dict, folder: str, now: float | None = None) -> str:
    """1.57.70 (deep review DATA-03): the settings as they are, written to ``folder`` (the data folder's backup/)
    before "Alle Einstellungen zurücksetzen" – as "Einstellungen exportieren" writes them (no secrets, no PC-own
    values), so "Einstellungen importieren" brings them back. Its path; OSError when it could not be written."""
    if not fsops.plain_dir(folder, 1):
        raise OSError("the backup folder is a link")
    path = os.path.join(folder, time.strftime("settings-%Y-%m-%d-%H%M%S.json", time.localtime(now)))
    export_settings(data, path)
    return path


def keep_and_reset(path: str) -> bool:
    """1.57.70 (deep review STAB-01): the program did not start with these settings – the file is kept as
    ``settings.json.broken`` (an older one there is replaced) and settings.json starts over with the defaults (the
    PC-specific values and the costs of the AI services kept, as "Alle Einstellungen zurücksetzen"). False when it could not be done."""
    try:
        current = _read_json(path)
    except PermissionError:                     # 1.57.193: locked – not to be replaced by the defaults
        return False
    except (OSError, ValueError, RecursionError):
        current = {}
    try:
        fsops.keep_copy(path, path + ".broken")
        fsops.write_atomic(path, json.dumps(reset_data(current if isinstance(current, dict) else {}, keep_content=False),
                                            ensure_ascii=False, indent=2).encode("utf-8"))
    except (OSError, TypeError, ValueError):
        return False
    return True


def read_backup(path: str, current: dict) -> dict:
    """Settings from a backup file, merged over the defaults (keys missing in older backups get their
    default) and migrated like a stored settings.json (1.55.3: a backup of an older version brought back what the
    migrations remove – old tab orders, the record row …); ValueError if it is no settings file of this program."""
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except (OSError, ValueError, RecursionError) as e:
        raise ValueError(str(e)) from e
    if not isinstance(raw, dict) or not isinstance(raw.get("overlay"), dict) or "hotkeys" not in raw:
        raise ValueError("no Fog Scout settings")
    for k in LOCAL_KEYS:
        raw.pop(k, None)
    if not raw.get(scope.KEY):                   # FSC-0081: a backup from before it changes nothing of it
        raw[scope.KEY] = scope.named(current) or (scope.ALL if scope.KEY not in raw else "")
    for k in scope.CHOICES:
        raw.setdefault(k, current.get(k, False))
    keep_local(raw, current)
    keep_tour(raw, current)
    if not isinstance(raw.get("edit_templates", []), list):   # else the default: an empty list, which takes the user's own
        raw["edit_templates"] = [raw["edit_templates"]]       # (FSC-0029, round 3: 6; the import cleans it and finds nothing)
    try:
        data = _load(raw)
    except (TypeError, ValueError, AttributeError, KeyError, RecursionError, ArithmeticError) as e:   # as Settings()
        raise ValueError(f"{type(e).__name__}: {e}") from e
    keep_local(data, current)                    # FSC-0099: what _load does to an older file is not for this PC's own values
    data["tour_state"] = raw["tour_state"]       # nor for this one: keep_tour has settled it
    return data


def keep_local(data: dict, current: dict) -> None:
    """This PC's own values (LOCAL_KEYS, keys and logins among them) into ``data`` as they are now. FSC-0022 (5): the App
    does this once more right before an import counts – it may have waited, and a key deleted meanwhile came back."""
    current = scope.full(current)
    for k in LOCAL_KEYS:
        if k in current:
            data[k] = copy.deepcopy(current[k])
    if current.get("rec_source") == "own" and not current.get("rec_on"):       # FSC-0099: switched off here, whatever the file says
        data["rec_on"] = False
    if current.get("setup_open"):                # FSC-0094: the setup is not finished here, whatever another PC says
        data["welcome_seen"] = False
    elif current.get("welcome_seen"):
        data["welcome_seen"] = True


LOCK_WAITS = (0.25, 0.5, 0.75, 1.0, 1.0)    # 1.57.193: 3.5 s at most, spent only while the file is locked


def _read_json(path: str):
    """The stored file; tried again while it is locked (virus scanner, cloud sync, backup) – before, once after
    0.5 s, and a longer lock ran the whole session on the defaults. PermissionError when it stays locked."""
    for wait in LOCK_WAITS + (None,):
        try:
            with open(path, encoding="utf-8") as fh:
                return json.load(fh)
        except PermissionError:
            if wait is None:
                raise
            time.sleep(wait)


def _load(raw, fixed: list | None = None) -> dict:
    """Stored settings -> merged over the defaults and migrated (1.8.38: built aside, so a failure leaves nothing
    half-merged behind). ``fixed`` collects the keys whose stored value did not fit (1.57.70, STAB-01)."""
    if not isinstance(raw, dict):
        raise ValueError("settings.json holds no object")
    ver = _version(raw)
    data = _merge(DEFAULTS, raw, fixed if fixed is not None else [])
    # 1.57.174: {"map": null} or a number in the list ended the start (_show_aliases) – only lists of texts stay
    data["user_aliases"] = {str(k): [t for t in v if isinstance(t, str)] for k, v in data["user_aliases"].items()
                            if isinstance(v, list)}
    data["killer_aliases"] = {k: v for k, v in data["killer_aliases"].items()       # FSC-0047: one odd entry stopped
                              if isinstance(k, str) and isinstance(v, str)}         # every reading of the statistics
    from .official import deleted_kept
    from .gencalc import clean_builds
    data["calc_builds"] = clean_builds(data["calc_builds"])           # FSC-0115: only what is a build
    data["rounds_deleted"] = deleted_kept(data["rounds_deleted"])     # FSC-0047: never more than are looked at
    ov = data["overlay"]
    if ver < 2:  # defaults changed in 1.1
        if ov.get("anchor") == "top-left":
            ov["anchor"] = "auto"
        ov["show_caption"] = False
    if ver < 3:  # 1.2: position sliders
        ov["pos_x"] = min(1.0, max(0.0, float(ov.pop("custom_x", 0.0))))
        ov["pos_y"] = min(1.0, max(0.0, float(ov.pop("custom_y", 0.0))))
    if ver < 4 and ov.get("media_pos") == "below":
        ov["media_pos"] = "bottom_right"  # 1.64.7: the music card stands on its own (user's wish)
    if ver < 5:  # 1.2.6: "today" is an element of its own
        if data.pop("today_side", None) == "custom" and raw.get("sysinfo") not in HUD_SHOWN:
            ov["today_pos"] = "custom"                    # it stood alone at its own place
            fx, fy = (data.get("sysinfo_pos") or [1.0, 0.0])[:2]
            ov["today_xy"] = [float(fx), float(fy)]
    if ver < 6:  # 1.2.7: opacity per card, cards stack
        for key in ("hud_opacity", "today_opacity", "media_opacity"):
            ov[key] = ov.get("opacity", 0.85)             # as before: one opacity for everything
        if ov.get("media_pos") == "below" and ov.get("today_pos", "below") == "below" \
                and ov.get("show_today", True):
            ov["media_pos"] = "under_today"               # 1.2.6 hung the music below "today"
    if ver < 7:  # 1.5.5 (user: "no lobby in the recording",
        data["rec_pre"] = False                      # joined files played too fast in the round)
        data["rec_merge"] = False
    if ver < 8:  # 1.8.17 (user: left and right lines of their own)
        ov["bar_limits_same"] = False
    if ver < 9:  # 1.8.76: the statistics' tabs are four groups now – a saved order of the thirteen would reorder them
        (data.get("tab_order") or {}).pop("stats", None)
    if ver < 10:  # 1.8.78: the page "Erkennung" went into the settings and the log – nothing of it to order any more
        if "detect" in (data.get("nav_order") or []):
            data["nav_order"] = [k for k in data["nav_order"] if k != "detect"]
        (data.get("card_order") or {}).pop("detect", None)
        (data.get("tab_order") or {}).pop("detect", None)
    if ver < 11 and data.get("rec_clip_sources") == ["dbd", "mic"]:   # 1.11.4: the old default follows the new one
        data["rec_clip_sources"] = list(DEFAULTS["rec_clip_sources"])
    if ver < 12:  # 1.11.11 (user: "entferne das Avg-Kill, damit falls es stockt nicht noch eine Zeile entsteht")
        ov["show_record"] = False
    if ver < 13:  # 1.12.7: Bloodpoints/Farming/System moved to other groups – a saved order of the old rows would
        (data.get("tab_order") or {}).pop("stats", None)   # put the wrong tabs first (tabs count by position)
    if ver < 14 and not isinstance(raw.get("rec_audio_discord"), bool):   # 1.57.216: Discord starts switched off now –
        data["rec_audio_discord"] = True             # who had it on by default (a file without the key) keeps it on
    if ver < 15:                                     # FSC-0099: nobody can have chosen what was not there yet: such a key came
        data.update((k, copy.deepcopy(DEFAULTS[k])) for k in OWN_KEYS)        # with a file somebody imported
    if data.get("rec_own_dbd") is True:              # FSC-0141: one or the other (ownproc.chosen) – as the page shows it, so that
        data["rec_own_pc"] = False                   # switching the game's sound off never brings the PC's back unseen
    if data.get("rec_own_dbd") is not True or ver < 17:       # FSC-0142: … nor switching it on the background; a file from
        data["rec_own_other"] = False                # before it was there cannot have meant it
    _tour_of_before(data, ver)
    if data.get("color_theme") == "oled":            # 1.62.0: OLED was a theme of its own
        data["color_theme"], data["oled_black"] = "gold", True
    for key in ("keep_out_on", "keep_out"):         # 1.57.10 (user: "Drin soll nur Fog Scout sein"): Discord's areas gone
        (data.get("overlay") or {}).pop(key, None)
    for key in ("discord_on", "discord_client_id", "discord_killer", "discord_lobby"):   # 1.57.186: no Discord status
        data.pop(key, None)
    data.pop("rec_capture", None)                   # 1.65: OBS's game capture cannot be chosen any more
    data.pop("show_connection", None)               # 1.57.196 (Saru: "Verbunden mit zeigt nur noch Global"): gone
    (data.get("overlay") or {}).pop("show_server", None)
    ov = data.get("overlay")
    raw_ov = raw.get("overlay") if isinstance(raw.get("overlay"), dict) else {}
    if isinstance(ov, dict) and "loadouts_offering" not in raw_ov and raw_ov.get("loadouts_items") is False:
        ov["loadouts_offering"] = False     # 1.57.141: one switch held offering, item and add-ons – off stays off
    if isinstance(ov, dict) and "chase_on" in ov:  # 1.57.125: the chase rows of the timers became the element "1v1"
        if ov.pop("chase_on"):
            ov["show_duel"] = True
    data[scope.KEY] = scope.named(raw)
    data.pop(scope.KEPT, None)                      # never in a file of this program
    data["settings_version"] = SETTINGS_VERSION
    return data


class Settings:
    def __init__(self, path: str):
        self.path = path
        self.unsaved = set()            # FSC-0028 (Codex 13): what the file may not hold as it is here – until a save works
        self.frozen = False             # after importing a backup: nothing is written until the restart
        self._save_failed = False
        self.data = copy.deepcopy(DEFAULTS)
        self.load_error = ""            # 1.8.38: the file could not be read (the app says so in the log)
        self.fixed = []                 # 1.57.70 (STAB-01): keys whose stored value did not fit – the default instead
        self.fresh = not os.path.exists(path)   # 1.46.8: a first start – nothing here was chosen by the user yet
        self.locked = False             # 1.57.193: another program held the file – nothing broken, nothing written
        if os.path.exists(path):
            try:
                self.data = _load(_read_json(path), self.fixed)
            except PermissionError as e:
                # locked is not broken: no .broken copy, and never written over in this session (the lock could end
                # between the last try and the copy – the intact file was then replaced by the defaults)
                self.load_error = f"{type(e).__name__}: {e}"
                self.locked = self.frozen = True
            except (OSError, ValueError, TypeError, AttributeError, KeyError, RecursionError, ArithmeticError) as e:
                self.load_error = f"{type(e).__name__}: {e}"
                self._keep_broken(path)
            if self.load_error:                           # no first start: nobody is asked (scope.named)
                self.data[scope.KEY] = scope.ALL
        if scope.wanted(self.data) == scope.MINIMAL:      # FSC-0081: also what an update brought switched on
            scope.minimise(self.data)

    def _keep_broken(self, path: str):
        """1.8.38: a file that could not be read is never overwritten with the defaults (it held the hotkeys, the
        layouts, the OBS password …): it is copied to settings.json.broken first; if not even that works (locked),
        nothing is written in this session."""
        try:
            fsops.keep_copy(path, path + ".broken")
        except OSError:
            self.frozen = True

    def __getitem__(self, key):
        return self.data[key]

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        if not scope.holds(self.data, key):               # FSC-0081: "Minimal" keeps it off, "Alles" has its value
            self.data[key] = value

    def save(self) -> bool:
        """True when the file holds ``data`` now (1.57.174: import and reset restart only then)."""
        if self.frozen:
            return False
        try:                            # 1.38.5: fsops.write_atomic – fsync'ed temp file, one replace, no temp left
            fsops.write_atomic(self.path, json.dumps(scope.full(self.data), indent=2, ensure_ascii=False).encode("utf-8"))
        # FSC-0028 (24): a value that cannot be written (half a character from an old file) is a failed save too – it
        # raised in the middle of „Key löschen“, and nobody was told that the key is still in the file
        except (OSError, ValueError, TypeError, RecursionError) as e:
            if not self._save_failed:   # disk full, locked: said once in the log, the next save tries again
                code = getattr(e, "winerror", None) or getattr(e, "errno", None)        # FSC-0069: never the path
                log.warning("Einstellungen nicht gespeichert: %s", f"{type(e).__name__} {code}" if code else type(e).__name__)
            self._save_failed = True
            return False
        self._save_failed = False
        self.unsaved.clear()
        return True
