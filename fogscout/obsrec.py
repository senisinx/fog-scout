"""Round recordings with OBS (1.4, user's wish: "die Runden mit OBS aufnehmen … auf die externe Festplatte").

OBS records; this program only tells it when – through obs-websocket (built into OBS 28+), and only on this
PC: the address is fixed to 127.0.0.1, never configurable (rule: no connection off the computer). Nothing here
touches DBD. Per round: start at the map banner (plus, if OBS's replay buffer runs, the seconds before it as a
"pre-roll" file), stop at the detected end, name the file after date/map/killer and note it in an index in the
recording folder (``fogscout-recordings.jsonl``). The folder keeps at most ``limit`` bytes: the oldest
recordings *of this index* go first (never any other file on the drive), kept ones stay.

The external drive (Samsung T7) may get another letter after re-plugging: the folder is remembered by its volume
(``\\\\?\\Volume{…}\\``) plus the path on it; a missing drive means no recording and a note, never C: instead.

Only the standard library (a minimal WebSocket client: RFC 6455 handshake, masked text frames, ping/pong) –
plus, since 1.4.2, the ffmpeg binary that imageio-ffmpeg ships, run as a child process on the two files of a
round only (pre-roll + round → one file, stream copy, nothing re-encoded, no network).
"""
from __future__ import annotations

import base64
import functools
import hashlib
import json
import logging
import math
import os
import queue
import re
import secrets
import shutil
import stat
import socket
import struct
import subprocess
import sys
import threading
import time
import uuid
from dataclasses import asdict, dataclass, replace

from . import clipmove, farmmove, filekey, fsops, launch, obsoverlay, obsown, obstrial, recroots
from .diagnose import Told, home_masked, tail
from .filekey import NOT_SEEN, _kernel32, place_of
from .fsops import rel_path   # noqa: F401 – 1.38.20: lives in fsops now (ytupload shares it); callers keep obsrec.rel_path
from .i18n import N_, _
from .obssource import (  # FSC-0099: how OBS is asked lives there; every name stays importable from here
    ANCHOR_MAX_S, BUFFER, BUFFER_OFF_CODE, OUTPUT_SLACK_MS, PAUSE, AnswerLost, Later, NotThere, ObsError, ObsSource, Refused, _new_in,
    buffer_missing, start_shift)
from .recindex import (  # 1.38.35: index, clips and pruning live there; every name stays importable from here
    CLIPS_DIR, CLIPS_INDEX, CLIP_EXTS, CLIP_KINDS, Clip, DEFAULT_FARMING_DAYS, FARMING_CHECK_S, FARMING_DAYS, INDEX,
    NAME_CHARS, OLD_CLIPS_INDEX, OLD_INDEX, PARTS_CHECK_S, PARTS_WRITING, PART_EXT, PART_STALE_S, RESERVE, Recording,
    SHORT_ROUND_S, STILL_EXTS, Space, VIDEO_EXTS, _COPY_RE, _CUT_DIR, _SPACE, _STAMP_RE, _entry, _finite_num, _index_stamp, _kind_value,
    _delete_entry, _failed, _free, _gone, _listed, _open_index, _settle_cuts, _used_now, _who, adopt_clip, adopt_old_file, adopted, clips_dir, deletable, expired_farming,
    own_files, file_name, in_use, list_clips, load_clips, load_index, part_key, protected_paths, prune, prune_farming, prune_rank, save_clips, save_index,
    select_clips, select_recordings, settle_parts, shared_files, space, used_bytes, whole, as_wanted, names_hid, names_moved,
    FARMING_SUB, FORECAST_MIN, UNINDEXED_MAX_AGE_S, UNINDEXED_QUIET_S, rounds_left, unindexed_videos, SORTS, sort_items,
    EVENTS_SUFFIX, WAITING, _absent, _read_clips, _sure_empty, load_waiting, waiting_bytes, WAITING_MAX, _WAITING_TROUBLE, _waiting_entry,
    _parsed, _raw_lines, _write_index)
_INDEX_NAMES = (_parsed, _raw_lines, _write_index, WAITING, WAITING_MAX, _WAITING_TROUBLE, _waiting_entry, _absent, _read_clips, _sure_empty, load_waiting, waiting_bytes, EVENTS_SUFFIX, CLIPS_DIR, CLIPS_INDEX, CLIP_EXTS, CLIP_KINDS, Clip, DEFAULT_FARMING_DAYS, FARMING_CHECK_S, FARMING_DAYS, INDEX, NAME_CHARS, OLD_CLIPS_INDEX, OLD_INDEX, PARTS_CHECK_S, PARTS_WRITING, PART_EXT, PART_STALE_S, RESERVE, Recording, SHORT_ROUND_S, STILL_EXTS, Space, VIDEO_EXTS, _COPY_RE, _CUT_DIR, _SPACE, _STAMP_RE, _entry, _finite_num, _index_stamp, _kind_value, _delete_entry, _listed, _open_index, _settle_cuts, shared_files, _failed, _free, _gone, _used_now, _who, adopt_clip, adopt_old_file, adopted, clips_dir, deletable, expired_farming, own_files, file_name, in_use, list_clips, load_clips, load_index, part_key, protected_paths, prune, prune_farming, prune_rank, save_clips, save_index, select_clips, select_recordings, settle_parts, space, used_bytes, whole, as_wanted, names_hid, names_moved, FARMING_SUB, FORECAST_MIN, UNINDEXED_MAX_AGE_S, UNINDEXED_QUIET_S, rounds_left, unindexed_videos, SORTS, sort_items)   # re-exported
_SOURCE_NAMES = (ANCHOR_MAX_S, BUFFER_OFF_CODE, OUTPUT_SLACK_MS, Refused, _new_in, buffer_missing, start_shift)   # re-exported

log = logging.getLogger("fogscout")

HOST = "127.0.0.1"               # fixed: OBS on this PC only (never a setting)
DEFAULT_PORT = 4455
TIMEOUT = 3.0                    # s for connecting and for each answer
LIMITS_GB = (0, 100, 200, 500, 1000)         # 0 = the whole drive (user: "man kann die ganze Platte verwenden")
DEFAULT_LIMIT_GB = 0
MIN_FREE = 5 * 1024 ** 3        # below this much free space on the drive: no new recording
RENAME_TRIES = 40               # OBS may still hold the file a moment after StopRecord
RENAME_WAIT = 0.5
NAME_TRIES = 6                  # FSC-0049: a clip just cut gets its name (Recorder._move_new)
FREE_NAMES = 20                 # … the next free one, when it is taken at that moment: so often
QUIT_RENAME_TRIES = 4           # 1.55.1: while quitting the app waits only app.QUIT_RECORDER_S for this thread
LATE_RETRY_S = 5.0                # 1.57.174: a locked index is tried again after this long
CLEAN_RETRY_S = 60.0              # FSC-0132: the folder for farming rounds could not be cleaned up: tried again after this long
UNSURE_RETRY_S = 60.0             # FSC-0087: … an entry whose folder is known by its path only, and another file is there (_later)
STOP_RETRY_S = 5.0              # 1.55.1: StopRecord failed (OBS busy, restarting) – the round is kept and tried again
LOOK_S = 1.5                     # FSC-0021: a look at OBS's audio tracks takes this long at most, all requests together
BUFFER_SLACK_S = 2.0             # … a replay reaches back this much further than its length says (OBS's encoders lag)
KEY_GAP_S = 20.0                # … a cut begins at the key frame before: OBS lets them be this far apart at most (x264, QSV)
CLIP_LOOK_S = 5                 # s for a look at how long a clip or a buffer that was not cut is
QUIT_GRACE_S = 0.5              # the program was quit: the recorder's thread has this long to come to it by itself …
QUIT_STOP_S = 6.0               # … then our recording is stopped beside it (_stop_beside), tried until this long after the quit
CLIP_QUIT_S = 2.0               # 1.62.9: … and what an instant clip still gets once the program is quit: a cut is done by then,
STOP_POLL_S = 0.2               # one that hangs left app.QUIT_RECORDER_S no time to stop OBS (how often it is asked)
REPLAY_WAIT = 4.0               # 1.5.4: s to wait for OBS to finish writing the replay buffer (it saves asynchronously)
REPLAY_LONG = 30.0              # test round 2.0: … while the file still grows, and for a clip until it is there; a round that begins: REPLAY_START
REPLAY_START = 10.0
REPLAY_GROWS = 2.0              # … it grows: bigger than so many seconds ago
REPLAY_POLL = 0.2
MAX_INPUT_EVENTS = 100_000      # 1.39.1: input changes kept per recording (= inputs.MAX_EVENTS)
MAX_MESSAGE = 16 * 1024 * 1024  # 1.8.38: a WebSocket message larger than this ends the connection (OBS sends KBs)
MAX_HANDSHAKE = 64 * 1024       # 1.38.20: the HTTP upgrade answer – obs-websocket's is a few hundred bytes
MAX_ROUND_S = 45 * 60           # a recording longer than this is stopped (an end that was never detected)
MAX_MANUAL_S = 4 * 3600         # 1.15: a recording started by hand (record_start) ends after this at the latest
# 1.57.143 (user: the game's marks sat 1.5–3 s late in the clip): "since" is when StartRecord answered, not the file's
# first frame. Once, this long after the start, GetRecordStatus's outputDuration (frames written) says when the file
# began; a start further off than ANCHOR_MAX_S is no start delay (kept as it was), ANCHOR_TRIES looks at most
ANCHOR_AFTER_S = 1.0
ANCHOR_TRIES = 3
STATUS_POLL_S = 2.0             # 1.15: the recordings page asks OBS for its state this often, only while it is shown
PROFILE_EVERY_S = 30.0          # … the slow-changing values (encoder, buffer length, output size) only this often
FREE_CHECK_S = 10.0             # 1.15: while recording, the drive's free space is looked at this often (MIN_FREE)
FOLDER_TTL_S = 5.0              # 1.22.4: Recorder.folder() asks the drive letters at most this often (find_folder)
EARLY_WAIT_S = 180              # 1.6: no banner within this from the end of the loading screen on: filed as it is
CLIP_SECONDS = (15, 30, 45, 60, 90, 120, 180, 300)   # 1.6: F8 instant clip – the last n seconds of the replay buffer
                                                     # (1.15: up to 5 min; the card warns when OBS's buffer is shorter)
DEFAULT_CLIP_S = 30
# 1.6 (user: "only DBD and Discord audio, each switchable"): OBS's own "Application Audio Capture" sources,
# created once in the current scene. OBS picks the window by its executable (priority 2) – the title is only a
# hint. OBS does the capture (Windows process loopback); this program only sends the requests.
AUDIO_KIND = "wasapi_process_output_capture"
MIC_KIND = "wasapi_input_capture"
DESKTOP_KIND = "wasapi_output_capture"           # all that is heard on the PC, Discord too
AUDIO_APPS = {
    "dbd": ("Fog Scout – DBD", "DeadByDaylight:UnrealWindow:DeadByDaylight-Win64-Shipping.exe"),
    "discord": ("Fog Scout – Discord", "Discord:Chrome_WidgetWin_1:Discord.exe"),
}
AUDIO_PRIORITY_EXE = 2
# 1.8.20 (user plays on Epic: the game track stayed silent – the source looked for the Steam executable): which of
# the windows OBS itself lists for the source is ours. Steam: DeadByDaylight-Win64-Shipping.exe, Epic:
# DeadByDaylight-EGS-Shipping.exe, Microsoft Store/Xbox: DeadByDaylight-WinGDK-Shipping.exe (the user plays mostly
# on Steam, sometimes on the others); Discord also as PTB/Canary. Only OBS's own list is read, never the game.
WINDOW_EXES = {"dbd": re.compile(r"^DeadByDaylight[\w-]*\.exe$", re.I),
               "discord": re.compile(r"^Discord(PTB|Canary)?\.exe$", re.I)}
# 1.8.41 (user: "dass das Programm es selber macht mit der Fenstererkennung und im OBS hinterlegen"): OBS's own
# window capture of the DBD window instead of the whole monitor – created once in the scene on air, on top, fitted
# to the canvas. OBS captures (Windows Graphics Capture, like this program's own wincapture), never game capture,
# which hooks into the game. Priority "title, otherwise a window of the same type": class UnrealWindow is the same
# for Steam, Epic and the Store; _follow_window still points it at the running executable.
WINDOW_KIND = "window_capture"
WINDOW_SOURCE = "Fog Scout – DBD-Fenster"
WINDOW_PRIORITY_CLASS = 0              # OBS: 0 title, else same type · 1 title only · 2 title, else same program
WINDOW_METHOD_WGC = 2                  # OBS window capture: 0 automatic · 1 BitBlt · 2 Windows 10 (1903 and up)
# 1.65 (user: "Eingriff im Spiel bleibt weiterhin verboten"): until 1.64 OBS's game capture could be chosen instead, a second source of
# ours – OBS hooks into the game for it. Fog Scout makes none any more; one that is still there is only hidden, never shown again.
GAME_SOURCE = "Fog Scout – DBD-Spiel"
# 1.8.89 (user: "nur das DBD-Fenster aufnehmen und das Overlay im Spiel"): the window capture has no overlay (our own
# windows) – an image source of ours shows the picture obsoverlay writes, placed over the window item
OVERLAY_KIND = "image_source"
OVERLAY_SOURCE = "Fog Scout – Overlay"
# 1.9: the program was "DbD Map Scout" until 1.8.91 – a source OBS still holds under that name is ours and is renamed
# once (SetInputName: only these four names, the scene items follow the input; the user's sources are never touched)
OLD_SOURCE_NAME = "DbD Map Scout"
SCENE_WRITES = frozenset({"CreateInput", "CreateSceneItem", "SetCurrentProgramScene", "SetInputAudioTracks", "SetInputMute", "SetInputName",
                          "SetInputSettings", "SetSceneItemEnabled", "SetSceneItemIndex", "SetSceneItemTransform"})
# FSC-0127: a new scene collection of OBS has neither its microphone nor its desktop sound. In ours only (obsown) these are made when they
# are switched on; where OBS has its own, that one is used and ours stays muted: never both. {source: (OBS's own, ours, its kind)}
OWN_SOUND = {"mic": (("mic1", "mic2", "mic3", "mic4"), "Fog Scout – Mikrofon", MIC_KIND),
             "desktop": (("desktop1", "desktop2"), "Fog Scout – PC-Ton", DESKTOP_KIND)}
OWN_SOURCES = (AUDIO_APPS["dbd"][0], AUDIO_APPS["discord"][0], WINDOW_SOURCE, OVERLAY_SOURCE, GAME_SOURCE,
               *(name for _special, name, _kind in OWN_SOUND.values()))


WINDOW_SETTINGS = {"window": AUDIO_APPS["dbd"][1], "priority": WINDOW_PRIORITY_CLASS, "method": WINDOW_METHOD_WGC, "cursor": False}      # when made
RECHECK_S = 30.0                       # 1.8.41: while DBD runs, OBS is set up again this often if it was not ready
# 1.8.47 (user: "OBS autostart" – when DBD starts, OBS keeps running after it): OBS started by the program, once per
# DBD start, only when no OBS window is open; then looked for every OBS_START_POLL_S up to OBS_START_WAIT_S
OBS_EXE = "obs64.exe"
OBS_ARGS = ("--minimize-to-tray",)
OBS_START_POLL_S = 3.0
OBS_START_WAIT_S = 60.0
OBS_OPENING_S = 20.0                   # FSC-0100: so long one that was started may be without a window
OWN_SHORT_S = 4.0                      # FSC-0138: … and while Fog Scout records by itself a try takes this long at most: a round waits
OWN_AGAIN_S = 10.0                     # FSC-0100: OBS could not go back to the user's set-up yet: tried again this often
SIZE_S, SIZE_TRIES = 1.0, 5            # FSC-0127: a window of DBD that has just come may still grow: measured again until it stays the same
LEAST_PICTURE = 360                    # FSC-0127: px, a window of DBD lower or narrower than that does not show the game (yet)
OBS_TITLE = re.compile(r"^OBS \d+\.\d+")         # the main window ("OBS 31.0.2 - Profil: … - Szenen: …")
TAILS_S = (0, 3, 5, 8, 10)      # 1.4.1: seconds recorded after the detected end (the result screen)
DEFAULT_TAIL_S = 5
MIN_FILE_BYTES = 1024 * 1024    # 1.4.1: a recording smaller than this is reported as broken/empty
MAGIC = {b"\x1a\x45\xdf\xa3": "mkv", b"ftyp": "mp4"}   # file signatures (mp4: at offset 4)
FFMPEG_TIMEOUT = 600            # s for joining the two files (stream copy: seconds, not minutes)
SPACE_EVERY = 10.0              # s between two looks at the drive (Recorder.space)
DURATION_RE = re.compile(rb"Duration: (\d+):(\d\d):(\d\d(?:\.\d+)?)")
RATE_RE = re.compile(rb" Video: .*?, (\d+(?:\.\d+)?) fps\b")
AUDIO_STREAM_RE = re.compile(rb"Stream #\d+:\d+[^\n]*?: Audio:")   # 1.8.5: one per audio track in ffmpeg -i
# 1.8.6 (1.8.5 had only "with/without Discord"): every sound source on its own OBS audio track, like Medal –
# track 1 = everything (plays anywhere), 2 = the game, 3 = Discord, 4 = the microphone. 1.8.19 (user: "es soll
# wirklich nur DBD aufnehmen und Hintergrundprogramme separat"): 5 = background – every other audio source of the
# user's OBS (OBS puts a new source on all six tracks, so the game track carried Spotify, the browser …). Windows'
# desktop sound holds DBD and Discord too (OBS has no "everything but"), so it goes on track 1 only.
# The clip editor mixes them (audio_graph), F8 takes Config.clip_sources for the clip's first track and keeps the
# buffer's own tracks behind it (clip_sound_args, 1.14.4). OBS writes several tracks only in the
# advanced output mode with the recording tracks ticked ([Output] Mode=Advanced, [AdvOut] RecTracks bit mask) –
# we only read those values, never set them.
SOURCES = ("dbd", "discord", "mic", "other")              # the mixable sources, in the order of tracks 2, 3, 4, 5
SOURCE_TRACKS = {"dbd": (1, 2), "desktop": (1,), "discord": (1, 3), "mic": (1, 4), "other": (1, 5)}
REC_TRACKS_NEEDED = 0b11111
DEFAULT_CLIP_SOURCES = SOURCES                             # F8: 1.11.4 (user: "Discord sound etc. in clips too") every source;
                                                           # 1.8.6–1.11.3 only the game and the own voice
LEGACY = -1                                                # 1.8.5 recordings: track 2 = everything but Discord
WHOLE = -2                                                 # the game has no track of its own: it is in track 1, everything
# FSC-0099: the tracks of a recording made without OBS, by name (Named). PC = everything the PC plays but the Discord app, or
# FSC-0141 instead of it the game alone (never both), FSC-0142 and the rest beside that (other). The first track of a file with several of them is their MIX (test round 1.65: every other player
# plays the first track only, and there Discord and the microphone were missing).
PC, MIX = "pc", "mix"
NAMED_SOURCES = (PC, "dbd", "other", "discord", "mic")
EVERY_SOURCE = (PC, *SOURCES)                              # the switches there are, in their order
TRACK_TITLE = "Fog Scout: "                                # … and what a track is called in the file itself, before its name
FARMING_DIR = FARMING_SUB         # 1.5.3 (user's wish): recordings of farming rounds go into this subfolder
                                  # (the name lives in recindex, whose unindexed_videos looks into it too)


# 1.15 (recording card): what OBS's profile calls its recording encoder → a short name for the card. Only read
# (GetProfileParameter) – the profile is never written. Simple output mode: SimpleOutput/RecEncoder ("x264",
# "jim_nvenc", "obs_nvenc_h264_tex", "amd", "qsv", "nvenc_hevc" …; "Stream" quality = the stream encoder);
# advanced: AdvOut/RecEncoder ("obs_x264", "ffmpeg_nvenc", "h264_texture_amf", "obs_qsv11_v2", "jim_hevc_nvenc" …;
# "none" = the stream encoder). The replay buffer's length in seconds: SimpleOutput/RecRBTime or AdvOut/RecRBTime.
def profile_keys(mode: str) -> dict:
    """(category, name) of the profile values the recording card reads, for output mode ``mode``."""
    if (mode or "").lower() == "advanced":
        return {"encoder": ("AdvOut", "RecEncoder"), "stream": ("AdvOut", "Encoder"),
                "buffer_s": ("AdvOut", "RecRBTime"), "quality": None}
    return {"encoder": ("SimpleOutput", "RecEncoder"), "stream": ("SimpleOutput", "StreamEncoder"),
            "buffer_s": ("SimpleOutput", "RecRBTime"), "quality": ("SimpleOutput", "RecQuality")}


# 1.29 (user: "Prüfen + Anleitung + auf Klick einstellen"): the only profile values a click may write (recquality,
# Recorder.apply_quality) – the simple mode's recording quality, the advanced mode's rescale switch. Review F-03: a
# click no longer switches the encoder (an NVIDIA driver does not prove OBS offers NVENC); RecEncoder stays listed
# only so "Zurücksetzen" can put back a 1.29 snapshot that holds it.
QUALITY_KEYS = (("SimpleOutput", "RecQuality"), ("SimpleOutput", "RecEncoder"), ("AdvOut", "RecRescale"))


def encoder_label(raw: str) -> str:
    """"jim_hevc_nvenc" → "NVENC HEVC", "obs_x264" → "x264 (CPU)", "" → "" (unknown)."""
    r = (raw or "").lower()
    if not r or r == "none":
        return ""
    codec = "HEVC" if ("hevc" in r or "h265" in r or "265" in r) else "AV1" if "av1" in r else "H.264"
    if "nvenc" in r:
        return f"NVENC {codec}"
    if "amf" in r or r.startswith("amd") or "_amd" in r:
        return f"AMD AMF {codec}"
    if "qsv" in r:
        return f"Quick Sync {codec}"
    if "x264" in r:
        return "x264 (CPU)" + (" – low CPU" if "lowcpu" in r else "")
    if "x265" in r:
        return "x265 (CPU)"
    if "svt" in r or "aom" in r:
        return "AV1 (CPU)"
    if "apple" in r or "vt_" in r or "videotoolbox" in r:
        return f"VideoToolbox {codec}"
    return raw


def rec_elapsed(a: dict | None, now: float | None = None) -> float:
    """Seconds recorded of the active recording ``a`` (Recorder.active) – the pauses taken out (1.15)."""
    if not a:
        return 0.0
    now = time.time() if now is None else now
    paused = float(a.get("paused_s") or 0.0)
    if a.get("paused_at") is not None:
        paused += max(0.0, now - float(a["paused_at"]))
    return max(0.0, now - float(a.get("since") or now) - paused)


def rec_position(a: dict | None, wall: float):
    """1.39.1: the second of the active recording ``a`` at wall time ``wall`` (like rec_elapsed for a moment in the
    past) – None before the recording started or while it was paused (``a["pauses"]`` = [(from, to)], an open
    pause ``paused_at``)."""
    if not a or a.get("since") is None:
        return None
    since = float(a["since"])
    if wall < since:
        return None
    off = 0.0
    for p0, p1 in a.get("pauses") or ():
        if wall >= p1:
            off += p1 - p0
        elif wall >= p0:
            return None
    if a.get("paused_at") is not None and wall >= float(a["paused_at"]):
        return None
    return max(0.0, wall - since - off)


def _file_ident(path: str) -> tuple:
    st = os.stat(path)
    return st.st_size, st.st_mtime_ns, st.st_ino


def _idents(*paths) -> list:
    """Which files have these names now (_file_ident); None for one that cannot be looked at."""
    out = []
    for p in paths:
        try:
            out.append(_file_ident(p))
        except OSError:
            out.append(None)
    return out


def _soundless(e: ObsError) -> bool:
    """FSC-0021: OBS's answer to a question about the sound of an input that has none (InvalidResourceState) or is gone
    meanwhile (ResourceNotFound) – any other error says nothing about the input."""
    return getattr(e, "code", None) in (600, 604)


def BUFFER_FAILED() -> str:
    """1.8.42: OBS took the start request, but its replay buffer did not start (OBS shows its own dialog)."""
    return _("OBS konnte den Wiederholungspuffer nicht starten (OBS meldet einen Fehler der Ausgabe, meist des "
             "Kodierers – Details im OBS-Log). Das Programm versucht es erst beim nächsten DBD-Start wieder; bis dahin "
             "keine Sofort-Clips (F8) und kein Vorlauf.")


def SECONDS_OFF() -> str:
    return _("Die letzten Sekunden laufen nicht mit: bis zum nächsten DBD-Start keine Sofort-Clips (F8) und kein Vorlauf.")


def BUFFER_HINT() -> str:
    return _("In OBS ist der Wiederholungspuffer nicht aktiviert – OBS: Einstellungen → Ausgabe → "
             "Wiederholungspuffer → „Wiederholungspuffer aktivieren“ und übernehmen. Ohne ihn gibt es keine "
             "Sofort-Clips (F8) und keinen Vorlauf.")


# FSC-0099: what is said while Fog Scout records by itself, by what is said with OBS (``words``). Nothing anywhere advises OBS's game
# capture: that one hooks into the game, which Fog Scout never does nor suggests.
OWN_WORDS = {
    N_("OBS nicht erreichbar"): N_("die Aufnahme liess sich nicht vorbereiten"),
    N_("OBS nimmt schon auf (von Hand?) – nichts gestartet"): N_("Es läuft schon eine Aufnahme"),
    N_("OBS hat die Aufnahme nicht gestartet"): N_("die Aufnahme ist nicht angelaufen"),
    N_("OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war schon zu Ende"):
        N_("Die Aufnahme war schon zu Ende"),
    N_("OBS hat die Aufnahme vor dem Rundenende beendet"): N_("die Aufnahme endete vor dem Rundenende"),
    N_("Aufnahme liegt in OBS' eigenem Ordner: {path}"): N_("Aufnahme liegt ausserhalb des Aufnahmeordners: {path}"),
    N_("Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte)."):
        N_("Aufnahme sieht beschädigt aus ({why}): {file}"),
    N_("Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS zeigt DBD nicht mehr: DBD oder "
       "OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ einstellen."):
        N_("Aufnahme ist schwarz ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein."),
    N_("Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das laufende Spiel auf – ein "
       "hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS neu starten."):
        N_("Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. Stelle in DBD unter Grafik „Fenster-Vollbild“ "
           "ein oder starte DBD neu."),
    N_("OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles."):
        N_("Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles."),
    N_("Wiederholungspuffer in OBS läuft nicht"): N_("die letzten Sekunden laufen gerade nicht mit"),
    N_("OBS hat den Puffer nicht gespeichert"): N_("die letzten Sekunden liessen sich nicht speichern"),
}


OWN_CAUSES = {                 # FSC-0099: what keeps Fog Scout's own recording from recording, by the kind it says (ownproc.Trouble, ownrec) …
    "window": N_("Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein."),
    "admin": N_("Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten."),
    "encoder": N_("Die Grafikkarte kann dieses Bild nicht aufnehmen."),
    "wide": N_("Das DBD-Fenster ist breiter als 4096 Punkte, so breit nimmt die Grafikkarte nicht auf. Stelle in DBD eine kleinere Auflösung ein."),
    "windows": N_("Windows fehlt ein Teil, den die Aufnahme braucht (Media Foundation)."),
    "folder": N_("Der Aufnahmeordner ist nicht erreichbar."),
    "full": N_("Das Aufnahme-Laufwerk ist fast voll."),
    "join": N_("Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner."),
    "pause": N_("Die Aufnahme hat nicht reagiert."),
    "buffer": N_("Die letzten Sekunden liessen sich nicht speichern."),
    # … and what is missing in one that runs (OwnSource.hints)
    "no discord": N_("Discord fehlt in der Aufnahme: Es ist nicht offen. Sobald es läuft, wird es aufgenommen."),
    "two discords": N_("Zwei Discord-Programme sind offen. Solange fehlt in der Aufnahme der Ton des PCs. Schliesse eines davon."),
    "no mic": N_("Das Mikrofon fehlt in der Aufnahme: Windows findet keines oder gibt es nicht frei."),
    "no pc": N_("Der Ton des PCs fehlt in der Aufnahme: Windows gibt ihn nicht her."),
    "no dbd": N_("Der Ton von DBD fehlt in der Aufnahme: Windows gibt ihn nicht her. Etwas anderes nimmt Fog Scout dafür nicht auf."),
    "no other": N_("Der Hintergrund fehlt in der Aufnahme: Windows gibt ihn nicht her, oder zwei Discord-Programme sind offen."),
}
OWN_CAUSES.update(dict.fromkeys(("card", "recording", "internal", "crashed", "killed"), N_("Die Aufnahme ist abgebrochen. Mehr dazu steht im Log.")))
WINDOW_WAIT_S = 30.0           # DBD runs and its window cannot be recorded yet: so long nothing is said (Recorder._setup_own)
WINDOW_LOOK_S = 5.0            # … and it is looked for this often


def cause_of(e: Exception) -> str:
    """What is told of an error: OBS's own words, or the sentence for the kind that Fog Scout's own recording says."""
    return _(OWN_CAUSES[str(e)]) if str(e) in OWN_CAUSES else str(e)


def by_itself(recorder) -> bool:
    """Fog Scout records by itself, not OBS – asked by everything that shows a text or a state of the recording."""
    return getattr(getattr(recorder, "_source", None), "name", "obs") == "own"


def able(recorder, what: str) -> bool:
    """BUFFER, PAUSE: whether what records can do it – asked before a button or a key offers it."""
    source = getattr(recorder, "_source", None)
    return source is None or what in source.can


def words(recorder, text: str, **kw) -> str:
    """``text`` (the German one, with OBS) or what stands for it in OWN_WORDS, in the user's language."""
    return _(OWN_WORDS[text] if by_itself(recorder) else text, **kw)


# ------------------------------------------------------------------ obs-websocket (v5) client
def auth_string(password: str, salt: str, challenge: str) -> str:
    """obs-websocket 5 authentication: base64(sha256(base64(sha256(password + salt)) + challenge))."""
    secret = base64.b64encode(hashlib.sha256((password + salt).encode()).digest()).decode()
    return base64.b64encode(hashlib.sha256((secret + challenge).encode()).digest()).decode()


def _frame(payload: bytes, opcode: int = 1) -> bytes:
    """A client frame (always masked, RFC 6455 5.3)."""
    head = bytes([0x80 | opcode])
    n = len(payload)
    if n < 126:
        head += bytes([0x80 | n])
    elif n < 1 << 16:
        head += bytes([0x80 | 126]) + struct.pack("!H", n)
    else:
        head += bytes([0x80 | 127]) + struct.pack("!Q", n)
    mask = os.urandom(4)
    return head + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(payload))


class ObsClient:
    """One connection to obs-websocket on this PC."""

    # 1.38.57 (security review): whatever listens on the port is a local peer – an answer is waited for through at
    # most MAX_SKIPPED other messages and DEADLINE × timeout, the events kept meanwhile are capped, its texts are
    # clipped and on one line before they reach the status/log
    look = None                  # FSC-0100: look(client) before every request that changes a source or a scene (Recorder._look_first)
    MAX_EVENTS = 100
    MAX_SKIPPED = 200
    MAX_FRAMES = 1000                  # CR-003: frames (pings, pieces) read for one message at most
    DEADLINE = 3
    MAX_TEXT = 200
    _CONTROL = re.compile("[\x00-\x1f\x7f-\x9f\u2028\u2029\u202a-\u202e\u2066-\u2069]")

    @classmethod
    def clean(cls, text, limit: int = 0) -> str:
        """A text for the status and the log (an error, never a name OBS is asked for): on one line, clipped.
        FSC-0049: the home folder goes before the clip – of a path cut in two, home_masked knows neither half; once
        as the text came and once on one line, where a tab or a line break stood for a blank of the folder's name."""
        limit = limit or cls.MAX_TEXT
        text = home_masked(cls._CONTROL.sub(" ", home_masked(str(text if text is not None else ""))))
        return text if len(text) <= limit else text[:limit - 1] + "…"

    def __init__(self, port: int = DEFAULT_PORT, password: str = "", timeout: float = TIMEOUT):
        self.port, self.password, self.timeout = int(port), password or "", timeout
        self._sock = None
        self._buf = b""
        self.events = []                       # events that came while waiting for an answer (op 5)
        self.version = ""
        self._until = None                     # FSC-0021: no request goes on past this moment (limit)

    def limit(self, seconds: float | None):
        """FSC-0021: everything asked from now on ends within ``seconds`` together, however slowly OBS answers (an ObsError
        without a code then); None: every request has its own time again. A request that was cut short leaves the
        connection unusable – close it."""
        self._until = None if seconds is None else time.monotonic() + seconds
        if self._sock is not None:
            self._sock.settimeout(self.timeout)

    # ---- transport
    # CR-003 (code review): every failure of the connection – a timeout, a reset, a broken pipe, bytes that are no
    # UTF-8/JSON object – is an ObsError: the recorder's handlers catch only that, and a raw TimeoutError in StopRecord
    # skipped the stop's retry (audit R-1) and let OBS record on.
    def _sock_or_fail(self):
        if self._sock is None:
            raise ObsError(_("OBS hat die Verbindung geschlossen"))
        if self._until is not None:
            left = self._until - time.monotonic()
            if left <= 0:
                raise ObsError(_("OBS antwortet nicht"))
            self._sock.settimeout(min(left, self.timeout))
        return self._sock

    def _sendall(self, data: bytes):
        try:
            self._sock_or_fail().sendall(data)
        except OSError as e:
            raise ObsError(_("OBS hat die Verbindung geschlossen") + f" ({e.__class__.__name__})") from None

    def _recv(self, n: int) -> bytes:
        try:
            return self._sock_or_fail().recv(n)
        except OSError as e:                        # socket.timeout is TimeoutError, an OSError
            raise ObsError(_("OBS hat die Verbindung geschlossen") + f" ({e.__class__.__name__})") from None

    def _recv_exact(self, n: int) -> bytes:
        while len(self._buf) < n:
            chunk = self._recv(65536)
            if not chunk:
                raise ObsError(_("OBS hat die Verbindung geschlossen"))
            self._buf += chunk
        data, self._buf = self._buf[:n], self._buf[n:]
        return data

    def _recv_message(self) -> str:
        parts = []
        deadline = time.monotonic() + self.DEADLINE * self.timeout      # CR-003: no endless stream of pings
        for _n in range(self.MAX_FRAMES):
            if time.monotonic() > deadline:
                break
            b0, b1 = self._recv_exact(2)
            opcode, fin = b0 & 0x0F, b0 & 0x80
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack("!H", self._recv_exact(2))[0]
            elif n == 127:
                n = struct.unpack("!Q", self._recv_exact(8))[0]
            if n + sum(len(p) for p in parts) > MAX_MESSAGE:     # 1.8.38: no length from the wire allocates GBs
                raise ObsError(_("OBS hat die Verbindung geschlossen"))
            mask = self._recv_exact(4) if b1 & 0x80 else None
            data = self._recv_exact(n)
            if mask:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if opcode == 8:
                raise ObsError(_("OBS hat die Verbindung geschlossen"))
            if opcode == 9:                    # ping -> pong
                self._sendall(_frame(data, 10))
                continue
            if opcode == 10:
                continue
            parts.append(data)
            if fin:
                try:
                    return b"".join(parts).decode("utf-8")
                except UnicodeDecodeError:
                    raise ObsError(_("Unerwartete Antwort von OBS")) from None
        raise ObsError(_("OBS antwortet nicht"))

    def _send(self, obj):
        self._sendall(_frame(json.dumps(obj).encode("utf-8")))

    def _read(self) -> dict:
        try:
            msg = json.loads(self._recv_message())
        except ValueError:                      # also RecursionError-free: json raises ValueError on bad text
            raise ObsError(_("Unerwartete Antwort von OBS")) from None
        if not isinstance(msg, dict):
            raise ObsError(_("Unerwartete Antwort von OBS"))
        return msg

    # ---- protocol
    def connect(self):
        try:
            self._sock = socket.create_connection((HOST, self.port), timeout=self.timeout)
        except OSError as e:
            raise ObsError(_("OBS nicht erreichbar – läuft OBS, ist der WebSocket-Server an? ({error})", error=e.__class__.__name__)) from None
        self._sock.settimeout(self.timeout)
        try:
            return self._handshake()
        except ObsError:
            self.close()                          # a refused login must not leave the socket open
            raise
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:     # CR-003: a broken greeting
            self.close()
            raise ObsError(_("Kein obs-websocket auf diesem Port") + f" ({e.__class__.__name__})") from None
        except BaseException:
            self.close()
            raise

    def _handshake(self):
        key = base64.b64encode(os.urandom(16)).decode()
        self._sendall((f"GET / HTTP/1.1\r\nHost: {HOST}:{self.port}\r\nUpgrade: websocket\r\n"
                            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
                            f"Sec-WebSocket-Protocol: obswebsocket.json\r\n\r\n").encode())
        head = b""
        while b"\r\n\r\n" not in head:
            chunk = self._recv(4096)
            if not chunk:
                raise ObsError(_("Keine Antwort von obs-websocket"))
            head += chunk
            if len(head) > MAX_HANDSHAKE:       # 1.38.20 (audit): a foreign service on the port must not grow the buffer
                self.close()
                raise ObsError(_("Kein obs-websocket auf diesem Port"))
        head, self._buf = head.split(b"\r\n\r\n", 1)
        lines = head.decode("latin-1").split("\r\n")
        if " 101 " not in lines[0] + " ":
            raise ObsError(_("Kein obs-websocket auf diesem Port"))
        want = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest())
        accept = next((ln.split(":", 1)[1].strip() for ln in lines if ln.lower().startswith("sec-websocket-accept")), "")
        if accept.encode() != want:
            raise ObsError(_("Falsche WebSocket-Antwort"))
        hello = self._read()
        if hello.get("op") != 0:
            raise ObsError(_("Unerwartete Begrüssung von OBS"))
        d = hello.get("d", {})
        d = d if isinstance(d, dict) else {}
        self.version = str(d.get("obsWebSocketVersion", ""))
        ident = {"rpcVersion": 1, "eventSubscriptions": 64}        # 64 = Outputs (RecordStateChanged)
        auth = d.get("authentication")
        if auth:
            if not self.password:
                raise ObsError(_("OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)"))
            ident["authentication"] = auth_string(self.password, auth["salt"], auth["challenge"])
        self._send({"op": 1, "d": ident})
        try:
            msg = self._read()
        except ObsError:
            raise ObsError(_("OBS hat die Anmeldung abgelehnt – Passwort falsch?")) from None
        if msg.get("op") != 2:
            raise ObsError(_("OBS hat die Anmeldung abgelehnt – Passwort falsch?"))
        return self

    def request(self, kind: str, data: dict | None = None) -> dict:
        if self.look is not None and kind in SCENE_WRITES:
            self.look(self)
        rid = uuid.uuid4().hex
        self._send({"op": 6, "d": {"requestType": kind, "requestId": rid, "requestData": data or {}}})
        deadline = time.monotonic() + self.DEADLINE * self.timeout
        for _n in range(self.MAX_SKIPPED):
            msg = self._read()
            if msg.get("op") == 5:
                self.events.append(msg.get("d", {}))
                del self.events[:-self.MAX_EVENTS]
            else:
                d = msg.get("d", {})
                if msg.get("op") == 7 and isinstance(d, dict) and d.get("requestId") == rid:
                    st = d.get("requestStatus", {})
                    st = st if isinstance(st, dict) else {}
                    if not st.get("result"):
                        raise ObsError(self.clean(f"{kind}: {st.get('comment') or st.get('code')}"), st.get("code"))
                    return d.get("responseData") or {}
            if time.monotonic() > deadline:
                break
        raise ObsError(_("OBS antwortet nicht auf die Anfrage {kind}", kind=kind))

    @property
    def closed(self) -> bool:
        return self._sock is None

    def close(self):
        sock, self._sock = self._sock, None
        if sock is not None:
            try:
                sock.sendall(_frame(b"", 8))
            except OSError:
                pass
            try:
                sock.close()
            except OSError:                        # what OBS answered before counts all the same (ObsSource.stop_beside)
                pass


# ------------------------------------------------------------------ drive and folder
def find_folder(volume: str, rel: str, last: str) -> str | None:
    """The folder now: on the volume's current drive letter (the T7 after re-plugging), else the last path if
    no volume is known. None = the drive is not connected."""
    if not volume or sys.platform != "win32":
        return last if last and os.path.isdir(last) else None
    import ctypes
    import string
    k = _kernel32()
    name = ctypes.create_unicode_buffer(512)
    for letter in string.ascii_uppercase:
        root = f"{letter}:\\"
        if k.GetVolumeNameForVolumeMountPointW(root, name, 512) and name.value.lower() == volume.lower():
            path = os.path.normpath(os.path.join(root, rel)) if rel and rel != "." else root
            return path if os.path.isdir(path) else None
    return None


def folder_at(place: str) -> str | None:
    """The folder ``place`` (place_of) means, where it is now; None = the drive is not connected."""
    volume, known, rel = place.partition("|")
    return find_folder(volume, rel, "") if known else find_folder("", "", place)


def readable(folder: str) -> bool:
    """1.57.175 (user's log: eight rounds lost in a day): whether the folder's drive answers. A USB drive that dropped
    out keeps its letter and Windows still calls the folder a folder, but listing it fails. Reads only."""
    try:
        with os.scandir(folder) as it:
            next(it, None)
        return True
    except OSError:
        return False


OBS_FRESH_S = 120.0          # 1.38.57: a file OBS names outside our folder must have been written this recently


def _inside(path: str, folder: str | None) -> bool:
    if not folder:
        return False
    try:
        base = os.path.normcase(os.path.realpath(folder))
        return os.path.commonpath([base, os.path.normcase(os.path.realpath(path))]) == base
    except (OSError, ValueError):
        return False


def _plain_below(folder: str, path: str) -> bool:
    """CR-007: no folder between ``folder`` (which may itself be a link the user chose) and the file ``path`` is a
    link or junction; True when ``path`` is not below ``folder`` as written (checked by ``_inside`` instead)."""
    try:
        rel = os.path.relpath(os.path.abspath(path), os.path.abspath(folder))
    except ValueError:
        return True
    parts = rel.split(os.sep)
    if rel in (".", "") or ".." in parts:
        return True
    cur = os.path.abspath(folder)
    for part in parts[:-1]:
        cur = os.path.join(cur, part)
        if fsops.is_link(cur):
            return False
    return True


def obs_file(path, inside: str | None = None, since: float | None = None, strict: bool = False) -> str:
    """1.8.38 (QA audit): a path OBS named (StopRecord, the replay buffer) before it is moved or deleted – the
    program runs as admin, and anything listening on the port could answer in OBS's place. Only a regular video
    file, no link and no junction/reparse point; else "" (logged). 1.38.57 (security review): with ``inside``
    and/or ``since`` also only a file in our recordings folder (``inside``, where SetRecordDirectory points OBS) or
    one written since ``since`` (minus OBS_FRESH_S) – what OBS just recorded. An old video elsewhere on the drive
    (another user's, a protected folder) is never moved or deleted on the word of whatever answers on the port."""
    p = str(path or "")
    if not p:
        return ""
    try:
        st = os.lstat(p)
        ok = (p.lower().endswith(VIDEO_EXTS) and stat.S_ISREG(st.st_mode)
              and not getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))
    except OSError:
        # not written yet: looked at again before the move (CR-007: ``strict`` = that look – then it must be there)
        return p if p.lower().endswith(VIDEO_EXTS) and not strict else ""
    if ok and (inside is not None or since is not None):
        ok = _inside(p, inside) or (since is not None and st.st_mtime >= float(since) - OBS_FRESH_S)
    if ok and inside:
        ok = _plain_below(inside, p)
    if not ok:
        log.warning("OBS nannte eine Datei, die keine Aufnahme ist – nicht angefasst (%s)", os.path.splitext(p)[1])
    return p if ok else ""


# ------------------------------------------------------------------ ffmpeg (1.4.2): pre-roll + round → one file
def ffmpeg_exe() -> str | None:
    """The ffmpeg binary imageio-ffmpeg ships (BSD-2; no PATH lookup – only the one pip installed into .venv),
    None when the package or the file is missing. 1.8.38 (QA audit): not ``get_ffmpeg_exe()`` – that takes
    IMAGEIO_FFMPEG_EXE unchecked and, without a valid binary of its own, ffmpeg from sys.prefix or PATH; the
    program runs as admin. The bin folder and file name are those of imageio-ffmpeg 0.6.0 (pinned)."""
    try:
        from imageio_ffmpeg._definitions import FNAME_PER_PLATFORM, get_platform
        from imageio_ffmpeg._utils import _get_bin_dir
        exe = os.path.join(_get_bin_dir(), FNAME_PER_PLATFORM.get(get_platform(), ""))
    except Exception:
        return None
    return exe if os.path.isfile(exe) else None


# FSC-0049: every file ffmpeg opens goes through media_input, which names the kinds it may be read as – a video or a
# sound file as one of MEDIA_FORMATS (every ending of medialib, musictrack, ytupload and recindex; a playlist ".m3u8"
# is not read: its parts are other files), a picture among the clips (the editor's GIFs, stills) as a picture. None
# of these kinds reads further files.
MEDIA_FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm,flv,live_flv,mpegts,avi,mp3,wav,flac,ogg,aac,asf,aiff"
PICTURE_FORMATS = "gif,png_pipe,image2"
PICTURE_EXTS = (".gif", *STILL_EXTS)


def media_input(path: str, parts: str | None = None, kind: str = "") -> list[str]:
    """The ffmpeg arguments that open ``path`` (in place of ``-i path``): only as what its name stands for
    (MEDIA_FORMATS, for PICTURE_EXTS PICTURE_FORMATS). ``parts``: ``path`` is a concat list the program itself just
    wrote, whose entries are opened only as these formats – never a file from elsewhere. ``kind`` (1.62): what ffmpeg
    found the file to be when it was opened with the whole list (clipedit.Info.kind) – then only that one, a kind that is
    not on the list changes nothing: the list is most of a montage's command line, which Windows ends at 32767 characters."""
    if parts is not None:
        return ["-f", "concat", "-safe", "0", "-format_whitelist", "concat," + parts, "-i", path]
    formats = PICTURE_FORMATS if str(path).lower().endswith(PICTURE_EXTS) else MEDIA_FORMATS
    if kind in formats.split(","):
        formats = kind
    return ["-format_whitelist", formats, "-i", path]


def _run(args: list[str], timeout: float = FFMPEG_TIMEOUT, stop=None) -> tuple[int, bytes]:
    """ffmpeg as a child process without a console window; (exit code, stderr). ``stop()`` (1.62.9): asked before and while
    it runs, True ends it."""
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        if stop is not None:
            return _run_until(args, timeout, stop, flags)
        p = subprocess.run(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                           timeout=timeout, creationflags=flags)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e).encode()
    return p.returncode, p.stderr or b""


def _run_until(args, timeout, stop, flags) -> tuple[int, bytes]:
    if stop():
        return 1, b"stopped"
    p = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, creationflags=flags)
    end = time.monotonic() + timeout
    try:
        while True:
            try:
                err = p.communicate(timeout=STOP_POLL_S)[1]
                return p.returncode, err or b""
            except subprocess.TimeoutExpired:
                if stop() or time.monotonic() > end:
                    return 1, b"stopped"
    finally:
        if p.poll() is None:
            p.kill()
            p.communicate(timeout=CLIP_QUIT_S)               # its file is let go before anyone looks at that


def media_duration(path: str, ffmpeg: str | None = None, run=None, timeout: float = 30) -> float | None:
    """Length of a video in seconds from ffmpeg's own file summary (``ffmpeg -i``; imageio-ffmpeg has no ffprobe)."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg:
        return None
    _rc, err = (run or _run)([ffmpeg, "-hide_banner", *media_input(path)], timeout=timeout)
    m = DURATION_RE.search(err)
    if not m:
        return None
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


# 1.57.59 (the user's recordings: 31 rounds with only the overlay on black, in runs – 17 in a row on 24.11. – none
# noticed): three looks into the finished recording, at these shares of its length, the middle of the picture (where
# the game is, not the black bars with our overlay). Measured on the user's recordings, 64×32 grey: black ones had
# max ≤ 16 and spread ≤ 1.7, the darkest real rounds max ≥ 34 and spread ≥ 4.5.
PICTURE_AT = (0.3, 0.5, 0.7)
PICTURE_MIN_S = 20                # shorter recordings are not looked at (nothing to say about them)
BLACK_MAX = 24                    # brightest grey value of a black look …
BLACK_SPREAD = 3.0                # … and the spread of its values


def _gray_look(ffmpeg: str, path: str, t: float) -> bytes:
    """One 64×32 grey picture of the middle of the frame at ``t`` s (b"" when ffmpeg gives none)."""
    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        p = subprocess.run([ffmpeg, "-hide_banner", "-v", "error", "-ss", f"{t:.2f}", *media_input(path),
                            "-frames:v", "1", "-vf", "crop=iw/3:ih/2:iw/3:ih/4,scale=64:32,format=gray",
                            "-f", "rawvideo", "-"],
                           stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                           timeout=30, creationflags=flags)
    except (OSError, subprocess.TimeoutExpired):
        return b""
    return p.stdout or b""


def black(v: bytes) -> bool:
    """A look (_gray_look) that shows nothing."""
    mean = sum(v) / len(v)
    spread = (sum((x - mean) ** 2 for x in v) / len(v)) ** 0.5
    return max(v) <= BLACK_MAX and spread <= BLACK_SPREAD


def picture_check(path: str, ffmpeg: str | None = None, look=None, duration=None) -> str | None:
    """1.57.59: "schwarz" when the recording shows no game picture (black in all looks – OBS lost the window),
    "eingefroren" when all looks are the very same picture, else None (also when it cannot be looked at). Only the
    own recording file, with the bundled ffmpeg (hard rule); ``look``/``duration`` for tests."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg and look is None:
        return None
    dur = duration if duration is not None else media_duration(path, ffmpeg)
    if not dur or dur < PICTURE_MIN_S:
        return None
    looks = [(look or _gray_look)(ffmpeg, path, dur * f) for f in PICTURE_AT]
    if any(len(v) < 64 for v in looks):
        return None
    if all(black(v) for v in looks):
        return "schwarz"
    if looks[0] == looks[1] == looks[2]:
        return "eingefroren"
    return None


def track_flags(tracks) -> dict:
    """The ``inputAudioTracks`` value for SetInputAudioTracks: tracks 1–5 on or off (6 is left alone)."""
    return {str(n): n in tracks for n in range(1, 6)}


class Behind(int):
    """FSC-0076: the audio tracks of an instant clip that plays silent (told_apart): a silent track first, behind it the
    buffer's own – the value says which OBS tracks those are, 0 = not known. Goes wherever a ``mask`` goes."""
    __slots__ = ()

    def __bool__(self):
        return True


class Named(tuple):
    """FSC-0099: the audio tracks of a recording made without OBS, by name and in their order (NAMED_SOURCES; MIX only as the
    first one). Goes wherever a ``mask`` goes. An empty one, or one that does not fit the file: such a recording, but
    what is on its tracks is not known – it is never taken for one of OBS by the number of its tracks."""
    __slots__ = ()

    def __bool__(self):
        return True

    def fits(self, n_tracks: int) -> bool:
        return len(self) == n_tracks


def named(value) -> Named:
    """``value`` (from an index, or read from a file) as Named; an empty one for anything that is no list of names."""
    names = list(value) if isinstance(value, (list, tuple)) else []
    own = names[1:] if names[:1] == [MIX] else names
    good = all(isinstance(s, str) and s in NAMED_SOURCES for s in own) and len(set(own)) == len(own)
    return Named(names if good else ())


def sources_of(mask) -> tuple:
    """The sources a recording of this kind can have."""
    return NAMED_SOURCES if isinstance(mask, Named) else SOURCES


def own_sources(chosen) -> tuple:
    """FSC-0099 (pure): what ``chosen`` means for a recording made without OBS. The PC's sound is the game and the background in one:
    chosen by its own name (chosen_for), or when both are."""
    return tuple(s for s in NAMED_SOURCES if s in chosen or s == PC and {"dbd", "other"} <= set(chosen))


def own_wanted(settings) -> bool:
    """FSC-0099: Fog Scout records by itself: chosen, and what that means was confirmed."""
    return settings.get("rec_source") == "own" and settings.get("rec_own_told") is True


def clip_choice(settings) -> tuple:
    """FSC-0099: what is chosen for clips and uploads (Config.clip_sources): of SOURCES as ever, and PC when the PC's sound is to be in
    those of a recording made without OBS."""
    chosen = settings.get("rec_clip_sources") or ()
    return (*(s for s in SOURCES if s in chosen), *((PC,) if settings.get("rec_own_clip_pc") is True else ()))


def chosen_for(chosen, mask=0) -> tuple:
    """FSC-0099 (pure): ``chosen`` (clip_choice) for a recording made by OBS in words of SOURCES, or for one without it (``mask`` is Named)
    in those of NAMED_SOURCES: there the PC's sound – the game and the background in one – has a switch of its own, and the
    background's counts only where that has a track of its own (FSC-0142)."""
    own = isinstance(mask, Named)
    return tuple(s for s in (NAMED_SOURCES if own else SOURCES) if s in chosen and (s != "other" or not own or s in mask))


def with_pc(mix):
    """FSC-0099 (pure): ``mix`` for a recording made by OBS too: where there is a switch for the PC's sound but none for the game or
    the background, it stands for those."""
    return mix if mix is None or PC not in mix else {"dbd": mix[PC], "other": mix[PC], **mix}


def round_tracks(extra):
    """The ``mask`` of a round of the index (Recording.extra), as it stands there."""
    extra = extra or {}
    return named(extra["own"]) if "own" in extra else extra.get("tracks")


def tracks_known(n_tracks: int, mask) -> bool:
    """FSC-0076 (pure): ``mask`` (rec_track_mask, from the index) says which OBS tracks the ``n_tracks`` of a file are."""
    if isinstance(mask, Named):
        return mask.fits(n_tracks)
    return type(mask) is int and 0 < mask < 64 and bin(mask).count("1") == n_tracks


def track_sources(n_tracks: int, mask: int = 0) -> dict:
    """Which sources a recording with ``n_tracks`` audio tracks carries on their own track, as 0-based stream
    indexes. FSC-0076: by the tracks OBS wrote (``mask``) when they are known and as many – LEGACY and WHOLE mark what is
    only in track 1, with everything else. Otherwise by their number: 3 or more tracks = the 1.8.6 layout (dbd 1, discord
    2, mic 3, 1.8.19 background 4 when there), exactly 2 = the 1.8.5 layout (track 2 = everything but Discord, marked
    LEGACY), otherwise nothing to pick. That is what is usual, not what is known (heard_anyway). ``mask`` may be a Behind."""
    if isinstance(mask, Named):
        return {s: i for i, s in enumerate(mask) if s != MIX} if mask.fits(n_tracks) else {}
    if isinstance(mask, Behind):
        return {s: i + 1 if i >= 0 else i for s, i in track_sources(n_tracks - 1, int(mask)).items()}
    if tracks_known(n_tracks, mask):
        there = [t for t in range(1, 7) if mask >> (t - 1) & 1]
        own = {s: there.index(SOURCE_TRACKS[s][1]) for s in SOURCES if SOURCE_TRACKS[s][1] in there}
        if own and 1 in there and "dbd" not in own:
            own["dbd"] = WHOLE
        elif 1 in there and set(own) == {"dbd"}:
            own["discord"] = LEGACY
        return own
    if n_tracks >= 3:
        d = {"dbd": 1, "discord": 2}
        if n_tracks >= 4:
            d["mic"] = 3
        if n_tracks >= 5:
            d["other"] = 4
        return d
    if n_tracks == 2:
        return {"dbd": 1, "discord": LEGACY}
    return {}


def audio_graph(n_tracks: int, mix, inp: int = 0, tag: str = "", mask: int = 0) -> tuple[str, str | None]:
    """(filter_complex part, ``-map`` value) for the wanted ``mix`` {source: volume, 1.0 = as recorded} of a file
    with ``n_tracks`` audio tracks: ("", "0:a?") = ffmpeg's default, nothing to mix; ("", None) = no sound at
    all; ("", "0:a:N") = one track as it is (stream copy possible); else a volume/amix graph ending in [aout]
    with map "[aout]" – the sound is then re-encoded. ``inp`` = the ffmpeg input the tracks come from and ``tag``
    = a suffix for the graph's labels (the clip editor mixes each part of a clip from an input of its own, one
    graph each). ``mask``: as in track_sources. Pure."""
    mix = with_pc(mix)
    vol = {k: max(0.0, float((mix or {}).get(k, 0) or 0)) for k in sources_of(mask)}
    if mix is not None and not any(vol.values()):          # 1.62.9: also of a file that has only the mix
        return "", None
    srcs = track_sources(n_tracks, mask)
    first = 1 if isinstance(mask, Behind) and n_tracks > 1 else 0
    if mix is None or not srcs:
        one = first or (mix is not None or isinstance(mask, Named)) and n_tracks > 1
        return "", f"{inp}:a:{first}" if one else f"{inp}:a?"
    if srcs.get("dbd") == WHOLE:                           # the game only with all the others
        parts = [(first, vol["dbd"])] if vol["dbd"] > 0 else [(i, vol[name]) for name, i in srcs.items() if vol[name] > 0]
    elif srcs.get("discord") == LEGACY:                      # 1.8.5 file: all or all-but-Discord, one volume
        if vol["discord"] > 0:
            parts = [(first, max(vol["dbd"], vol["discord"]))]
        else:
            parts = [(first + 1, vol["dbd"])] if vol["dbd"] > 0 else []
    else:
        parts = [(idx, vol[name]) for name, idx in srcs.items() if vol[name] > 0]
    if not parts:
        return "", None
    if len(parts) == 1 and abs(parts[0][1] - 1.0) < 1e-3:
        return "", f"{inp}:a:{parts[0][0]}"
    out = f"[aout{tag}]"
    chain = ";".join(f"[{inp}:a:{i}]volume={v:.3f}[a{k}{tag}]" for k, (i, v) in enumerate(parts))
    if len(parts) == 1:
        return chain.replace(f"[a0{tag}]", out), out
    chain += ";" + "".join(f"[a{k}{tag}]" for k in range(len(parts))) + f"amix=inputs={len(parts)}:normalize=0{out}"
    return chain, out


def level_counts(n_tracks: int, source: str, mix, mask: int = 0) -> bool:
    """FSC-0092 (pure): the volume of ``source`` changes what audio_graph takes of a file with ``n_tracks`` audio tracks: it has a
    track of its own, and not the one with everything is taken – there the game's volume is that of all. FSC-0099: the PC's
    sound stands for the game and the background of a recording made by OBS (with_pc)."""
    if source == PC and not isinstance(mask, Named):
        return any(level_counts(n_tracks, s, with_pc(mix), mask) for s in ("dbd", "other") if s not in (mix or {}))
    mix, srcs = with_pc(mix), track_sources(n_tracks, mask)
    if srcs.get("dbd") == WHOLE:
        return source == "dbd" or srcs.get(source, LEGACY) >= 0 and not float((mix or {}).get("dbd", 0) or 0) > 0
    return srcs.get(source, LEGACY) >= 0


def heard_anyway(n_tracks: int, mix, mask: int = 0) -> list:
    """1.62.9 (pure): the sources switched off in ``mix`` that a file with ``n_tracks`` audio tracks lets be heard all the
    same, or may – they are in the track audio_graph takes: the one track of a file that has only the mix, track 1 of one
    where a wanted source is nowhere else. A montage has one mix for recordings of any kind. FSC-0076: without a ``mask``
    that says which tracks they are, any source may be on any of them, however many there are."""
    mix = with_pc(mix)
    if mix is None or n_tracks < 1 or audio_graph(n_tracks, mix, mask=mask)[1] is None:
        return []
    off = [s for s in sources_of(mask) if s in mix and not float(mix[s] or 0) > 0]
    srcs = track_sources(n_tracks, mask)
    if srcs and _sure_tracks(n_tracks, mask) and not _takes_all(srcs, mix):
        return []
    return off


def _sure_tracks(n_tracks: int, mask) -> bool:
    """tracks_known, also for a file with a silent track first (Behind)."""
    return tracks_known(n_tracks - 1, int(mask)) if isinstance(mask, Behind) else tracks_known(n_tracks, mask)


def _takes_all(srcs: dict, mix) -> bool:
    """audio_graph takes the track with everything for ``mix`` – without one (None) the file's first, which is that track."""
    return any(srcs.get(s) in (LEGACY, WHOLE) and (mix is None or float(mix.get(s, 0) or 0) > 0) for s in SOURCES)


def own_within(n_tracks: int, mix, mask, within=()) -> tuple:
    """FSC-0099 (pure): the sources of a recording made without OBS that are in what audio_graph takes of a file for ``mix`` – all
    there can be when nobody knows. ``within``: those in the sound of a clip already (Clip.within)."""
    if n_tracks < 1 or audio_graph(n_tracks, mix, mask=mask)[1] is None:
        return ()
    if not isinstance(mask, Named):
        return tuple(within)
    srcs = track_sources(n_tracks, mask)
    return tuple(s for s in NAMED_SOURCES if not srcs or s in srcs and float((mix or {}).get(s, 0) or 0) > 0)


def switched_off(within, mix) -> list:
    """FSC-0099 (pure): the sources of ``within`` (Clip.within) with a switch in ``mix`` that is off."""
    return [s for s in within if s in (mix or {}) and not float(mix[s] or 0) > 0]


def clip_within(clip) -> tuple:
    """The sources in Clip.within; all there can be when what stands there cannot be read."""
    got = getattr(clip, "within", None)
    if got is None:
        return ()
    return tuple(s for s in NAMED_SOURCES if isinstance(got, list) and s in got) or NAMED_SOURCES


def mixed_in(n_tracks: int, mix, mask: int = 0) -> list:
    """FSC-0076 (pure): the sources there is no switch for in a file with ``n_tracks`` audio tracks (track_sources) that are in
    what is taken of it for ``mix`` all the same: of its one track, of the one with everything, of "all but Discord"."""
    own = n_tracks - 1 if isinstance(mask, Behind) else n_tracks
    if own < 1 or audio_graph(n_tracks, mix, mask=mask)[1] is None:
        return []
    srcs = track_sources(n_tracks, mask)
    if srcs and not _takes_all(srcs, mix) and (own != 2 or _sure_tracks(n_tracks, mask)):
        return []
    return [s for s in sources_of(mask) if s not in srcs]


def not_there(n_tracks: int, mix, wished=(), mask: int = 0) -> list:
    """FSC-0076 (pure): the sources switched on in ``mix`` that a file with ``n_tracks`` audio tracks has on no track of their own
    and that are not in what is taken of it either. ``wished``: what is on without a switch – it counts when nothing at all
    is taken. A file without sound, or with one track, lacks nothing that could be said of it."""
    srcs = track_sources(n_tracks, mask)
    if mix is None or not srcs:
        return []
    on = [s for s in sources_of(mask) if float(mix.get(s, 0) or 0) > 0]
    if isinstance(mask, Named):                            # FSC-0142: recorded only by those who want it, no one lacks it
        on = [s for s in on if s != "other"]
    if isinstance(mask, Named):                            # FSC-0141: with the PC's sound the game's is there, and the other way round
        game = {PC, "dbd"} if not srcs.keys().isdisjoint((PC, "dbd")) else ()
        return [s for s in on if s not in srcs and s not in game]
    if audio_graph(n_tracks, mix, mask=mask)[1] is None:
        return [s for s in SOURCES if (s in on or s in wished and s not in mix) and s not in srcs]
    there = [*srcs, *mixed_in(n_tracks, mix, mask)]
    return [s for s in on if s not in there]


def told_apart(n_tracks: int, clip_sources, mask: int = 0) -> bool:
    """FSC-0076 (pure): the instant clip can have the sources ``clip_sources`` and for certain no other one. Always when all are
    wanted, or none, or there is no sound; else the tracks have to be known, and nothing wanted may be only in the track
    with everything. What has no track of its own beside others that have one is left out. ``n_tracks`` -1: not read."""
    wanted = set(SOURCES) & set(clip_sources)
    if not n_tracks or not wanted or wanted == set(SOURCES):
        return True
    srcs = track_sources(n_tracks, mask)
    took = [srcs[s] for s in wanted if s in srcs]
    return tracks_known(n_tracks, mask) and bool(took) and min(took) >= 0


def own_taken(n_tracks: int, clip_sources, mask) -> list:
    """FSC-0099 (pure): the names of ``mask`` (Named) that go into an instant clip of ``clip_sources``. None when they do not fit
    the file: what is off could be among them."""
    return [s for s in mask if s in own_sources(clip_sources)] if mask.fits(n_tracks) else []


def whole_fits(n_tracks: int, clip_sources, mask) -> bool:
    """FSC-0099 (pure): the buffer file as it is may lie among the clips: of a recording made without OBS only when nothing that
    is on its tracks is off."""
    return not isinstance(mask, Named) or mask.fits(n_tracks) and own_taken(n_tracks, clip_sources, mask) == [s for s in mask if s != MIX]


def clip_certain(n_tracks: int, clip_sources, mask) -> bool:
    """FSC-0021 (pure): the first track of the clip that clip_sound_args makes is for certain the sound chosen for it
    (Clip.mix). No source chosen: the clip has no sound, and that is certain too."""
    if not set(EVERY_SOURCE) & set(clip_sources):
        return True
    return bool(own_taken(n_tracks, clip_sources, mask)) if isinstance(mask, Named) else tracks_fit(n_tracks, clip_sources, mask)


def clip_tracks(n_tracks: int, clip_sources, mask: int = 0) -> int:
    """FSC-0076 (pure): the ``mask`` of the clip that clip_sound_args makes: its first track stands where the one with
    everything would be. 0 = not known, a Behind for one that plays silent."""
    if isinstance(mask, Named):
        took = own_taken(n_tracks, clip_sources, mask)
        return Named([MIX, *took] if len(took) > 1 else took)
    known = mask if tracks_known(n_tracks, mask) else 0
    wanted = set(SOURCES) & set(clip_sources)
    if not told_apart(n_tracks, clip_sources, mask):
        return Behind(known)
    if not known or not wanted or n_tracks < 2:
        return known if wanted else 0
    return 1 | (known if _keeps_first(clip_sources, known) else known & (known - 1))


def _keeps_first(clip_sources, mask) -> bool:
    """The buffer's first track is one source's, and not all are wanted: it goes along too, else it is only in the mix."""
    return mask & 1 == 0 and not set(SOURCES) <= set(clip_sources)


def clip_mask(clip) -> int:
    """FSC-0076: the ``mask`` of a clip of the index (Clip.tracks, Clip.quiet). One made before they were noted: a clip with
    its sources' tracks whose sound is certain (Clip.mix) had them all. FSC-0099: Named, of a recording made without OBS."""
    if getattr(clip, "own", None) is not None:
        return named(clip.own)
    own = clip.tracks if type(clip.tracks) is int and 0 < clip.tracks < 64 else 0
    return Behind(own) if clip.quiet is True else own or (REC_TRACKS_NEEDED if clip.mix is True else 0)


def clip_sound_args(n_tracks: int, clip_sources, mask: int = 0) -> tuple[list, list]:
    """(map arguments, codec arguments) of ffmpeg for the instant clip cut from a buffer file with ``n_tracks``
    audio tracks (1.8.6, pure): the wanted ``clip_sources`` mixed from the file's own tracks (audio_graph) as the
    clip's first audio track – what every player and Discord play –, a file with one track as it is, no source =
    no sound, whatever the file has. 1.14.4 (user: "die normalen Videos haben mehrere Tonspuren, nur die Clips
    nicht"): the file's own tracks 2… follow as stream copies in their order (track_sources: the layout of a round's recording), so the
    clip editor mixes a clip like a round; only the first track is the default one (``-disposition``). The
    picture is never re-encoded, the copies neither – only the mix, when it is one. FSC-0076: ``mask`` as in track_sources;
    nobody can be asked here, so where the wanted sources cannot be told apart from the others (told_apart) the clip plays
    silent: a silent track first, all of the buffer's behind it, for the clip editor. FSC-0099: of a recording made without
    OBS (Named) only the chosen tracks go along, each called by its name: what is off is not in the file at all."""
    if isinstance(mask, Named):
        return _own_sound_args(own_taken(n_tracks, clip_sources, mask), n_tracks, mask)
    if not told_apart(n_tracks, clip_sources, mask):
        return (["-filter_complex", "[0:a:0]volume=0[aout]", "-map", "0:v", "-map", "[aout]", "-map", "0:a"],
                ["-c", "copy", "-c:a:0", "aac", "-b:a:0", "64k", "-disposition:a", "0", "-disposition:a:0", "default"])
    flt, amap = audio_graph(n_tracks, {s: 1.0 for s in clip_sources}, mask=mask)
    if amap is None:                                       # first: also of a buffer with one track, or one nothing is known of
        return ["-map", "0:v", "-an"], ["-c", "copy"]
    if n_tracks < 2:
        return ["-map", "0"], ["-c", "copy"]
    maps = (["-filter_complex", flt] if flt else []) + ["-map", "0:v", "-map", amap]
    codec = ["-c", "copy"] + (["-c:a:0", "aac", "-b:a:0", "160k"] if flt else [])
    behind = range(0 if tracks_known(n_tracks, mask) and _keeps_first(clip_sources, mask) else 1, n_tracks)
    for k, i in enumerate(behind, 1):
        maps += ["-map", f"0:a:{i}"]
        codec += [f"-disposition:a:{k}", "0"]
    return maps, codec + ["-disposition:a:0", "default"]


def chosen_sound(n_tracks: int, choice, mask=0) -> tuple[tuple, dict]:
    """FSC-0143 (pure): the sound of a clip that is cut with nobody asked, by what is chosen for clips (clip_choice), from a
    recording with ``n_tracks`` audio tracks that are ``mask`` (round_tracks): (clip_sound_args, what its entry in the index says)."""
    mask = mask if isinstance(mask, Named) or tracks_known(n_tracks, mask) else 0
    wanted = chosen_for(choice, mask)
    layout, own = clip_tracks(n_tracks, wanted, mask), isinstance(mask, Named)
    mix = clip_certain(n_tracks, wanted, mask)
    return clip_sound_args(n_tracks, wanted, mask), {
        "mix": mix, "tracks": 0 if own else int(layout), **({"own": list(layout)} if own else {}),
        "quiet": n_tracks > 0 and (isinstance(layout, Behind) or own and layout.fits(0) and not mix)}


def _own_sound_args(took: list, n_tracks: int, mask) -> tuple[list, list]:
    if not took:
        return ["-map", "0:v", "-an"], ["-c", "copy"]
    flt, amap = audio_graph(n_tracks, dict.fromkeys(took, 1.0), mask=mask)
    maps = (["-filter_complex", flt] if flt else []) + ["-map", "0:v", "-map", amap]
    codec = ["-c", "copy"] + (["-c:a:0", "aac", "-b:a:0", "160k"] if flt else [])
    for k, s in enumerate(took if flt else (), 1):
        maps += ["-map", f"0:a:{mask.index(s)}"]
        codec += [f"-disposition:a:{k}", "0"]
    for k, s in enumerate([MIX, *took] if flt else took):
        codec += [f"-metadata:s:a:{k}", f"handler_name={TRACK_TITLE}{s}"]        # MP4 keeps no other name of a track
    return maps, codec + ["-disposition:a:0", "default"]


def rec_track_mask(mode: str, rec_tracks: str) -> int:
    """FSC-0021 (pure): the audio tracks OBS writes into a recording as a bit mask (track 1 = 1), 0 = not known.
    ``rec_tracks``: of this output mode (Recorder._profile_tracks) – "" where the simple mode does not go by them (FSC-0100)."""
    try:
        mask = int(str(rec_tracks).strip() or "0")
    except ValueError:
        return 0
    return mask if str(mode).strip().lower() in ("advanced", "simple") and 0 < mask < 64 else 0


class SoundUnknown(ValueError):
    """The wanted sources cannot be told apart in a file: nothing is guessed. ``args[0]``: why – "clip" (not known what
    its first track is), "none" (no source chosen), "round" (its tracks are not known or do not fit), "own" (FSC-0099: none of
    the chosen sources is on a track of it)."""


def tracks_fit(n_tracks: int, wanted, mask: int) -> bool:
    """FSC-0021 (pure): the ``n_tracks`` audio tracks of a file are as many as OBS wrote and in the places track_sources
    takes them for, and ``wanted`` can be mixed from them. ``mask``: the tracks OBS wrote (rec_track_mask), 0 = not
    known or not a mask (tracks_known). By number and place only: that each source was on its track is _written_tracks' word
    (the mask is 0 otherwise)."""
    if not tracks_known(n_tracks, mask):
        return False
    if isinstance(mask, Named):
        return bool(own_taken(n_tracks, wanted, mask))
    if n_tracks == 1:                                      # everything, the desktop sound too: no source may be left out
        return mask == 1 and set(SOURCES) <= set(wanted)
    return bool(set(SOURCES) & set(wanted)) and mask & REC_TRACKS_NEEDED == REC_TRACKS_NEEDED


def one_sound(kind: str, n_tracks: int, wanted, mask: int = 0, mix: bool = False) -> tuple[str, str | None] | None:
    """FSC-0021 (pure): the one audio track of the copy that goes to YouTube, as ``audio_graph`` says it; None = the file
    has exactly one track, that sound. A clip: its first track, when the index says that it is the mix chosen for it
    (``mix``, Clip.mix). A round, whose first track is everything (the desktop sound too, which no clip has): mixed like a
    clip (``wanted``, Config.clip_sources) from the sources' own tracks, only when the index says that OBS wrote them
    (``mask``: rec_track_mask, tracks 1–5 all there and as many as the file has). SoundUnknown otherwise."""
    if kind == "clip":
        if not mix:
            raise SoundUnknown("clip")
        return None if n_tracks == 1 else ("", "0:a:0" if n_tracks else None)
    if not set(EVERY_SOURCE) & set(wanted):
        raise SoundUnknown("none")
    if not tracks_fit(n_tracks, wanted, mask):
        raise SoundUnknown("own" if isinstance(mask, Named) and mask.fits(n_tracks) else "round")
    if isinstance(mask, Named):
        return None if n_tracks == 1 else audio_graph(n_tracks, dict.fromkeys(own_taken(n_tracks, wanted, mask), 1.0), mask=mask)
    return None if n_tracks == 1 else audio_graph(n_tracks, {s: 1.0 for s in wanted})


def edited_sound(n_tracks: int, mix, known, mask: int = 0) -> bool:
    """FSC-0021 (pure): what the clip editor takes for ``mix`` (as audio_graph) from a file with ``n_tracks`` audio tracks is
    the chosen sound, as far as the indexes say what is on them. ``known``: ("clip", Clip.mix, clip_mask, clip_within), ("round",
    rec_track_mask), or None – no index knows the file. ``mask``: the one the editor takes the tracks by; FSC-0076: with
    several tracks it has to fit too."""
    if audio_graph(n_tracks, mix, mask=mask)[1] is None:
        return True                                        # every source is off: nothing of the file is heard
    kind, proof = (known or ("", 0))[:2]
    if kind == "clip":
        if not proof or switched_off(known[3] if len(known) > 3 else (), mix):
            return False
    elif kind != "round" or not tracks_fit(n_tracks, SOURCES, proof):
        return False
    if Named in (type(mask), type(proof)):                 # taken by its names, also with one track
        return isinstance(mask, Named) and mask.fits(n_tracks) and (kind == "clip" or mask == proof)
    if n_tracks < 2:                                       # one track cannot be taken apart: no source may be off
        return mix is None or n_tracks == 0 or all(float(mix.get(s, 0) or 0) > 0 for s in SOURCES)
    if mix is None:                                        # its first track: a clip's mix, but a round's everything
        return kind == "clip"
    return tracks_fit(n_tracks, SOURCES, mask)


def audio_tracks(path: str, ffmpeg: str | None = None, run=None, unread: int = 0) -> int:
    """1.8.5: how many audio streams a video has (``ffmpeg -i``); 0 without ffmpeg. ``unread`` when ffmpeg said nothing of the
    file."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg:
        return 0
    _rc, err = (run or _run)([ffmpeg, "-hide_banner", *media_input(path)], timeout=30)
    return len(AUDIO_STREAM_RE.findall(err)) or (0 if b"Duration:" in err else unread)


JOIN_SLACK_S, JOIN_SLACK = 2.0, 0.005      # how much shorter than its parts a joined video may be: seconds + share


def _ends_on_a_picture(path: str, ffmpeg: str) -> str:
    """The line of the concat list that lets the file after ``path`` begin a whole number of pictures after it. Without one it begins
    where the sound ends, between two pictures: when that was the middle, every third picture of an export was one
    twice or none (measured 31.12.2026: 19 of 184 dropped, 21 doubled). "" when length or rate cannot be read."""
    said = _run([ffmpeg, "-hide_banner", *media_input(path)])[1]
    length, rate = DURATION_RE.search(said), RATE_RE.search(said)
    if not length or not rate or not 1 <= float(rate[1]) <= 1000:
        return ""
    h, m, s = length.groups()
    fps = float(rate[1])
    pictures = math.ceil((int(h) * 3600 + int(m) * 60 + float(s) + 0.01) * fps)        # ffmpeg names hundredths
    return f"duration {pictures / fps:.6f}\n"


def _joined_whole(parts: list[str], out: str, ffmpeg: str, run=None) -> bool:
    """1.57.190 (review E-F1, reproduced): ffmpeg's concat ends with 0 although a part could not be opened (held by a
    virus scanner for a moment) – the file then has only the first part, and the round was replaced by its pre-roll.
    The result must be as long as its parts; when a part's length cannot be read, about as large. FSC-0049: asked
    only after ffmpeg read every part without an error (merge_files) – a short part fits into JOIN_SLACK_S, a small
    one into the tenth of the sizes."""
    lengths = [media_duration(p, ffmpeg, run) for p in parts]
    if None not in lengths:
        got, want = media_duration(out, ffmpeg, run), sum(lengths)
        return got is not None and got >= want - JOIN_SLACK_S - JOIN_SLACK * want
    try:
        return os.path.getsize(out) >= 0.9 * sum(os.path.getsize(p) for p in parts)
    except OSError:
        return False


def _left_alone(err: bytes) -> bool:
    """FSC-0049: ffmpeg (-n) found a file under the output's name and wrote nothing – the file is someone else's.
    Told by ffmpeg's own sentence as one whole line of what it said, as it came (no word of it masked or cut):
    "File '<name>' already exists. Exiting.". The words alone are no sign: a folder or a part may be named like
    that, and every other line with a name in it begins or ends differently ("Error opening output file <name>.",
    "[concat @ …] Impossible to open '<name>'"). The exit code tells nothing: 0 here, as after a good join."""
    return any(line.startswith(b"File '") and line.endswith(b"' already exists. Exiting.")
               for line in (raw.rstrip(b"\r") for raw in err.split(b"\n")))


def merge_files(parts: list[str], out: str, ffmpeg: str | None = None, run=None) -> bool:
    """Join video files of the same format into ``out`` without re-encoding (concat demuxer, stream copy):
    seconds of work, the picture stays as OBS wrote it. False when ffmpeg is missing or fails – the parts stay."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg or len(parts) < 2:
        return False
    # 1.57.69 (deep review SEC-03, reproduced with a junction on Windows): the list was "<out>.txt", opened with
    # open(…, "w") and ffmpeg ran with -y – a link planted at a name known in advance made the elevated program
    # overwrite (and then delete) its target. Now: the list under a new random name, created exclusively
    # (fsops.write_tmp); ffmpeg never overwrites (-n) and nothing runs when ``out`` is already there; only what this
    # call made is removed.
    if os.path.lexists(out):
        log.info("ffmpeg: Zusammenfügen übersprungen – Zieldatei existiert schon")
        return False
    # FSC-0049: every part is read as a video like any other file (the list's "option" line), never as a list
    text = "".join("file '" + os.path.abspath(p).replace("'", "'\\''") + "'\noption format_whitelist " + MEDIA_FORMATS
                   + "\n" + (_ends_on_a_picture(p, ffmpeg) if run is None and p != parts[-1] else "") for p in parts)
    try:
        lst = fsops.write_tmp(out + ".txt", text.encode("utf-8"))
    except OSError as e:
        log.info("ffmpeg: Liste zum Zusammenfügen nicht angelegt (%s %s)", type(e).__name__, e.errno)
        return False
    try:
        rc, err = (run or _run)([ffmpeg, "-hide_banner", "-loglevel", "error", "-n", *media_input(lst, MEDIA_FORMATS),
                                "-map", "0", "-c", "copy", out])
    finally:
        fsops.discard_tmp(lst)
    # FSC-0049: joined is only what ffmpeg read to the end without a word – a part it cannot open or read is an error
    # line and still exit code 0 (not -xerror: that also ends a good join of .mp4/.mov parts, whose sound starts a
    # few samples before the part before it ends). Then the result is measured against its parts
    ok = (rc == 0 and not err.strip() and os.path.exists(out) and os.path.getsize(out) > 0
          and _joined_whole(parts, out, ffmpeg, run))
    if not ok:
        log.info("ffmpeg: Zusammenfügen fehlgeschlagen (%s): %s", rc, tail(err, 400))
        if _left_alone(err):                 # a file that took the name after the look above: not this call's
            return False
        try:
            fsops.delete_inside(os.path.dirname(os.path.abspath(out)), out)   # ffmpeg's unfinished output, never a link
        except OSError:
            pass
    return ok


# ------------------------------------------------------------------ the recorder thread
@dataclass
class Config:
    on: bool = False
    port: int = DEFAULT_PORT
    password: str = ""
    volume: str = ""
    rel: str = ""
    folder: str = ""             # last known absolute path
    limit_gb: int = DEFAULT_LIMIT_GB
    pre: bool = True
    tail_s: float = DEFAULT_TAIL_S   # 1.4.1: keep recording this long after the end (result screen)
    buffer_auto: bool = True         # 1.4.1: start OBS's replay buffer with DBD, stop it when DBD is gone
    merge: bool = True               # 1.4.2: pre-roll + round → one file (ffmpeg, stream copy)
    farming_sub: bool = True         # 1.5.3: farming rounds into the subfolder FARMING_DIR
    farming: recroots.Spot = recroots.Spot()     # FSC-0132: … or into this folder
    former: tuple = ()               # … and those it was before (recroots.Spot)
    clips: recroots.Spot = recroots.Spot()       # FSC-0133: clips into the Clips/ of this folder (recroots.clip_spot) …
    clips_former: tuple = ()         # … and those it was before
    early: bool = True               # 1.6: start at the loading screen, the banner names it
    instant: bool = True             # 1.6: F8 saves the last clip_s seconds of the replay buffer as a clip
    clip_s: int = DEFAULT_CLIP_S
    audio: bool = True               # 1.6: set OBS's audio sources (below) when DBD starts
    audio_dbd: bool = True
    audio_discord: bool = False      # 1.57.216: as config.DEFAULTS
    audio_desktop: bool = False      # the rest of the desktop sound (OBS "Desktop Audio")
    audio_mic: bool = False          # OBS "Mic/Aux"
    tracks: bool = True              # 1.8.6: every source on its own OBS track (SOURCE_TRACKS), 1 = everything
    clip_sources: tuple = DEFAULT_CLIP_SOURCES   # 1.8.6: what the F8 clip keeps when the buffer file has the tracks (clip_choice)
    farming_days: int = DEFAULT_FARMING_DAYS     # 1.8.23: farming recordings go after this many days (0 = never)
    window: bool = False             # 1.8.41: our window capture of DBD in OBS (WINDOW_SOURCE) instead of the monitor
    obs_start: bool = False          # 1.8.47: start OBS when DBD starts and OBS cannot be reached
    overlay: bool = False            # 1.8.89: our overlay as an image source over the window capture
    overlay_file: str = ""           # … the PNG obsoverlay writes (absolute)
    scenes: bool = False             # 1.57.119: OBS's scene follows the game (lobby/menus ↔ match) …
    scene_lobby: str = ""            # … between these two scenes of the user's, by name ("" = not switched)
    scene_match: str = ""
    own_pc: bool = True              # FSC-0099: what Fog Scout's own recording hears
    own_dbd: bool = False            # FSC-0141: the game alone, instead of the PC
    own_other: bool = False          # FSC-0142: … and the rest of the PC's sound beside it
    own_discord: bool = False
    own_mic: bool = False
    own_mic_id: str = ""             # which microphone (ownproc.microphones), "" = Windows' default
    own_told: bool = False           # … it was switched on once: there may be parts of its recordings (Recorder._finish_left)
    own_was: tuple = ()              # … in these recording folders of before, too (recroots.Spot)

    @property
    def wants_buffer(self) -> bool:
        return self.pre or self.instant


def OBS_ELEVATED() -> str:
    """Red-team audit RS-003: why Fog Scout, running as administrator, does not start OBS itself."""
    return _("OBS bitte selbst starten – Fog Scout läuft als Administrator und startet OBS nicht mit diesen Rechten.")


def obs_window_open(windows) -> bool:
    """1.8.47 (pure): an OBS main window among ``windows`` [(title, class)] – also hidden in the tray (EnumWindows
    lists hidden windows too). A second start would only open OBS's "already running" question."""
    return any(OBS_TITLE.match(t or "") and (c or "").startswith("Qt") for t, c in windows)


def obs_exe(registry=None, env=None) -> str | None:
    """1.8.47: obs64.exe – the folder the OBS installer stores in HKLM\\SOFTWARE\\OBS Studio, else the usual one in
    Program Files. Absolute paths only (the program runs as administrator), never PATH or the current folder.
    ``registry``/``env`` for tests."""
    folders = list(registry if registry is not None else _obs_registry())
    if env is None:                                  # 1.33.5 (review S5): Program Files from Windows, not %ProgramFiles%
        from .paths import known_folder
        env = {"ProgramFiles": known_folder("ProgramFiles")}
    for var in ("ProgramW6432", "ProgramFiles"):
        if env.get(var):
            folders.append(os.path.join(env[var], "obs-studio"))
    for folder in folders:
        if folder and os.path.isabs(folder):
            exe = os.path.join(folder, "bin", "64bit", OBS_EXE)
            if os.path.isfile(exe):
                return exe
    return None


def _obs_registry() -> list:
    if sys.platform != "win32":
        return []
    import winreg
    out = []
    for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\OBS Studio", 0, winreg.KEY_READ | view) as k:
                value, kind = winreg.QueryValueEx(k, "")
                if kind in (winreg.REG_SZ, winreg.REG_EXPAND_SZ) and value:
                    out.append(os.path.expandvars(value))
        except OSError:
            pass
    return out


def _picture_size(screen: bool) -> tuple:
    """FSC-0127: (width, height) of DBD's picture; without its window – or while it is minimized, then of the screen it is on – that of
    the main screen when ``screen``, else (0, 0). Only what Windows says of windows and screens."""
    from . import capture
    try:
        game = capture.find_game_window()
        if game is not None and not game.minimized and min(game.width, game.height) >= LEAST_PICTURE:
            return int(game.width), int(game.height)
        if game is not None and game.monitor:                   # the part without the taskbar: the screen around it
            x, y = game.monitor[0] + game.monitor[2] // 2, game.monitor[1] + game.monitor[3] // 2
            for left, top, w, h in capture.monitors():
                if left <= x < left + w and top <= y < top + h:
                    return int(w), int(h)
        size = capture._screen_metrics() if screen else None
        return (int(size[0]), int(size[1])) if size and min(size) > 0 else (0, 0)
    except Exception:                                           # never without a recording for that
        log.debug("Bildgrösse nicht bekannt", exc_info=True)
        return 0, 0


def _top_windows() -> list:
    from .capture import top_windows                # Win32 only; capture never opens a process
    return top_windows()


def profile_hint(mode: str, rec_tracks: str) -> str:
    """1.8.5 (pure): what the user has to tick in OBS for a second audio track, "" when the profile is fine.
    ``mode`` = [Output] Mode ("Simple"/"Advanced"), ``rec_tracks`` = its RecTracks (bit mask, track 1 = 1; as rec_track_mask)."""
    try:
        mask = int(str(rec_tracks).strip() or "1")
    except ValueError:
        mask = 1
    if str(mode).strip().lower() in ("advanced", "simple") and mask & REC_TRACKS_NEEDED == REC_TRACKS_NEEDED:
        return ""
    return _("Für die Tonmischung im Clip-Editor in OBS: Einstellungen → Ausgabe → Ausgabemodus „Erweitert“ → Reiter "
             "Aufnahme → Audiospur 1 bis 5 anhaken (1 alles, 2 Spiel, 3 Discord, 4 Mikrofon, 5 Hintergrund)")


def check_file(path: str) -> str | None:
    """1.4.1: None if the recording looks fine, else why not ("leer"/"zu klein"/"kein Video") – OBS may have
    failed silently (drive gone, encoder error)."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as f:
            head = f.read(12)
    except OSError:
        return "fehlt"
    if size == 0:
        return "leer"
    if size < MIN_FILE_BYTES:
        return "zu klein"
    if not (head[:4] in MAGIC or head[4:8] in MAGIC):
        return "kein Video"
    return None


ObsSource.rec = sys.modules[__name__]


SHARING_VIOLATION = 32                         # Windows: another handle has the file open
DELETE_WAIT_S, DELETE_FOR_S = 0.2, 5.0          # what the user deletes and is still open: tried again every …, for so long (_open_yet)


def _identity(path) -> str:
    """fsops.identity of the file, "" = there is none or it cannot be looked at."""
    try:
        return fsops.identity(os.stat(path)) if path else ""
    except OSError:
        return ""


def _why_not(e: OSError) -> str:
    """For the user: why a file was not deleted."""
    return _("die Datei ist noch in einem Programm geöffnet") if getattr(e, "winerror", None) == SHARING_VIOLATION else type(e).__name__


class Recorder(threading.Thread):
    """Talks to OBS off the UI thread. ``post(kind, **data)`` reports back: status (text, ok), started, saved,
    deleted, error."""

    def __init__(self, post, waiting="", own=""):
        """``waiting``: the file (recindex.WAITING) for the entries that wait for their index, "" = they end with the program.
        ``own``: the file (obsown.FILE) about our own profile in OBS, "" = there is none."""
        super().__init__(name="obs-recorder", daemon=True)
        self._post = post
        self.cmds = queue.Queue()
        self._still_open = []             # (when, arg of "delete_again"): files that were open when they were to be deleted (_open_yet)
        self._picture_streak = 0          # 1.57.59: rounds in a row whose recording was black or frozen
        self.cfg = Config()
        self.active = None           # the round being recorded: dict(t, map_id, label, role, killer, pre, since)
        self.status = ""
        self._pending = None         # (meta, deadline): the end came, the tail is still being recorded (1.4.1)
        self._game = None            # last known: DBD running? (set_game)
        self._rested = None          # FSC-0081: DBD runs on while this rests: what was done once since its start (_rest)
        self._asked = self._answered = 0     # recordings asked for by hand (record_start), and those the thread is done with
        self._buffer_ours = False    # we started OBS's replay buffer: we stop it with DBD
        self._buffer_over = False    # … OBS refused to, and is asked again (_end_buffer)
        self.space = Space()         # 1.4.2: the drive and the index, for the overview's tile
        self._space_t = 0.0
        self._farming_t = 0.0        # 1.8.23: last look for expired farming recordings
        self._parts_t = 0.0          # 1.12 review: last look for clips left as ".tmp" (settle_parts)
        self._routed = None          # 1.8.23: sources OBS had on their own track (None = unknown / not routed)
        self._split = False          # FSC-0021: every other source was moved off the tracks 2–4 (_tracks)
        self._own_sound = {}         # … and the sources with a track of their own: name -> track_flags
        self._steady = None          # … (since when, tracks): every look since then found the tracks as we set them
        self._ready = False          # 1.8.41: OBS was set up for this DBD session (else retried every RECHECK_S)
        self._reachable = None       # 1.24.6: the last connection to OBS worked (True), failed (False), none yet
        self._buffer_tried = False   # 1.8.42: we asked OBS to start its replay buffer (once per DBD/OBS session)
        self._buffer_check = False   # … and look on the next round whether it really runs
        self._next_check = 0.0
        self._obs_tell = False       # 1.65: we opened it, and the user has not been told yet
        self._obs_started = False    # 1.8.47: we started OBS for this DBD session (never a second time)
        self._obs_wait = 0.0         # … and look for it often until then
        self._obs_late = False       # … "started, but not reachable" said
        self._obs_open = False       # … an OBS window was open when we looked (its WebSocket server is off)
        self._overlay_item = None    # 1.8.89: (scene, scene item id) of our image source while it is wanted
        self._overlay_box = None     # … where the overlay picture lies, relative to the DBD window (set_overlay)
        self._picture_scene, self._picture_hint = None, ""      # FSC-0112: where our picture source is, and that it does not fill it
        self.picture = ""            # … canvas, window and bounds as last seen (diagnosis)
        self._overlay_placed = None  # … the transform sent last (nothing is sent twice)
        self._poll_waiting = False   # 1.15: a "poll" command sits in the queue
        self._slow = {}              # 1.15: slow-changing OBS values for the card (encoder, buffer length, output size)
        self._slow_t = 0.0
        self._testing = False        # FSC-0099: "Verbindung testen" is under way (_say)
        self.drive_broken = False    # 1.57.175: the folder is there but its drive cannot be read (folder())
        self.failed = None           # … (time, rounds in a row, why): rounds that were not recorded; None after a save
        self._missed = None          # … (why, OBS away?) of the open round, told at its end
        self._folder_hit = None      # 1.22.4: (key, time, path) of the last find_folder (Recorder.folder)
        self._awake = ""             # FSC-0133: the place whose drive was asked for the entries of its clips, while they are written
        # FSC-0132: the other folders with recordings. ``in_round`` (the App): a round runs, recorded or not – their drive is left alone
        self.others = recroots.Others(self._spots, self._find_spot, self.folder, lambda: self.cmds.put(("others", None)), self._clip_spots)
        self.in_round = lambda: False
        self.saving = tuple              # FSC-0133 (the App): the files the editors are writing, or will
        self.link_due = lambda _rel, _place: False             # … (the App): a video of this file is up and its entry does not say so yet
        self.moves, self.clip_moves = farmmove.Moves(self), clipmove.ClipMoves(self)
        self._others_t, self._others_drives = None, 0          # … last look for them, and the drives there were
        self._others_again = 0.0     # … not before then
        self._others_clean = True    # … room is still to be made there (_clean_others)
        self._free_t = 0.0           # 1.15: last look at the drive's free space while recording
        self.paused = False          # 1.15: the recording on air is paused (ours)
        self._late = []              # 1.57.174: (due, step) – index writes waiting for a locked file (_later)
        self._waiting = waiting      # FSC-0087: … those that bring an entry are in this file too (_note_waiting)
        self._waiting_open = bool(waiting)   # … which was not read yet (_restore): no link is done with, nothing is written there
        self._waiting_was = waiting_bytes([])   # … and what it says
        self._noted = False          # … which is all that waits (_note_waiting)
        self._doing = []             # … those whose turn it is (_late_steps), the one under way too
        self._again = set()          # … (index name, identity) of those an earlier start left (_restore)
        self._quitting = False       # 1.55.1: "quit" came – files are filed and indexed, never joined (QUIT_RECORDER_S)
        self._leaving = threading.Event()   # … it was sent: known at once, also while the thread is at another command
        # FSC-0100: our own profile and scene collection in OBS
        self.own = obsown.Own(own, self._leaving.is_set, WINDOW_SOURCE, self._own_first, self._own_size, self._own_fitted)
        self._plain = None           # … the settings as they are, while ``cfg`` is what counts in there (_own_enter)
        self._own_where = ""         # … whose set-up OBS is in (obsown.IN, OUT, "" = there is no ours)
        self._own_next = 0.0         # … next look whether OBS has to go back
        self._own_ended = False      # … DBD ended and nobody looked since
        self._trial_told = None      # FSC-0100: where (port, in ours) the user was last told of their own sources with a voice
        self._trial_ends = 0.0       # FSC-0100: until then OBS may still write the end of one, and a recording waits for it
        self._trial = None           # FSC-0100: the trial recording OBS makes now (obstrial.Trial) – never ``active`` …
        self._judged = None          # … and the one whose file is looked at
        self._own_was = None         # … whether it was chosen before the click that is under way (_own_want)
        self._own_hold = threading.Event()  # … that click, until this thread has heard of it: it may be in the middle of a command
        self._own_stay = False       # … OBS was busy when DBD started: it is not moved in any more during this game
        self._own_held = 0           # … looks in a row at which a replay buffer that is not ours kept OBS from going back
        self._left_at = 0.0                 # … and when (time.monotonic)
        # what the thread that stops OBS at the quit and this one both touch – only with _air_lock held:
        self._air_lock = threading.Lock()
        self._air = None             # our recording OBS makes now: a copy of what the stop has to know of it (_on_air)
        self._stopped = None         # (its mark, what ObsSource.stop said) once it was stopped beside this thread
        self._at_quit = threading.Event()   # this thread has come to "quit": it stops OBS itself
        self._quit_waits = 0         # … and how often a rename has waited since (_wait_on)
        self._filed = {}                    # 1.62.9: place (filekey) -> index name of the round filed last there: cleaning up …
        #                                     … never takes it
        self._protected = frozenset()  # 1.55.1: files the app uses (upload queue, open editors) – never pruned
        self._shown = frozenset()      # FSC-0086: … and those open on its page (protect)
        self._opened = {}              # FSC-0087: … path of one that is open -> where that was when it was opened (_placed)
        self._use_lock = threading.Lock()    # FSC-0073: _protected and _going change together – never held at the disk
        self._going = None           # … (folder, the recording that is being deleted in it now, _inside) (_claim)
        self._volumes = {}           # … path of a folder -> the place (place_of) it was found for last (_place)
        self._links = {}             # … (place, kind, rel) -> the video id told last: an older one that waits is not written any more
        self._no_room = {}           # FSC-0032: place (filekey) -> start of the round filed last while they were not known (_make_room)
        self._went = set()           # FSC-0087: (place, index name, t) of the entries whose video was deleted (_not_again)
        self.start_obs = self._start_obs_process       # tests replace it
        self._open_lock, self._obs_opened = threading.Lock(), None     # FSC-0100: when OBS was started from here, and with DBD? (open_obs)
        self.obs = ObsSource(lambda: self._client(), self._waited_enough)
        self._source = self.obs      # FSC-0099: who records
        self._next_source = None     # … and who does from the next recording on (use): the one on air keeps its own
        self._fresh = False          # … the source came while DBD runs and was not set up yet: what is wrong with it is said once
        self._obs_tried = False      # … _buffer_tried of OBS, while another source records
        self._no_window = 0.0        # … since when DBD runs without a window that can be recorded (0: it has one, or that was told)
        self._hinted = set()         # … what was told of this game's recordings (_tell_hints)
        self._changed = False        # … another source has recorded since DBD started
        self._while_game = ""        # … the status that is true only while DBD runs
        self._own_used = False       # … Fog Scout has recorded by itself: only then there are parts of its recordings
        self._told_own = (None, None)          # … what was told last from the UI thread (configure, use), and …
        self._own_source = None      # … the source that is told it at once (_tell_own)
        self._sound_due = False      # OBS takes over: its sound is not set up yet (_sound_first)
        self._left_t = 0.0           # … last look for them (_finish_left)
        self._left_alone = set()     # … those of which nothing can be made
        self._left_before = None     # … those in the folders of before (ownrec.Before)

    @property
    def recording(self) -> bool:
        return self.active is not None

    @property
    def held(self) -> bool:
        """A recording runs, and who records is not changed under it. False once its end has come: a stop OBS does not answer is tried
        for as long as it takes, and just then the user may want the other one. FSC-0100: a trial recording counts too."""
        a, t = self.active, self._trial
        return t is not None and not t.late or a is not None and self._pending is None and not a.get("gone")

    @property
    def starting(self) -> bool:
        """A recording was asked for by hand, and whether it runs is not known yet."""
        return self._asked != self._answered

    def active_round_named(self) -> bool:
        """1.15: the recording on air already carries a map (a round's recording, or a manual one a banner named)."""
        a = self.active
        return bool(a and a.get("map_id"))

    # ---- called from the UI thread
    def configure(self, cfg: Config):
        self._tell_own(cfg, self._told_own[1])
        self.cmds.put(("config", cfg))

    def use(self, source):
        """FSC-0099: ``source`` records from now on – ``self.obs`` or one that is asked like it. A recording on air keeps its source to
        its end, the seconds after the round too; the source told last counts then."""
        if getattr(source, "name", "") == "own":
            self._own_source = source
        self._tell_own(self._told_own[0], source)
        self.cmds.put(("use", source))

    def _tell_own(self, cfg, source):
        """FSC-0099: Fog Scout's own recording learns at once what is not to be heard or kept any more: this thread may be at another
        command for minutes (ownrec.join)."""
        self._told_own = cfg, source
        wish = getattr(self._own_source, "wish", None)
        if wish is not None and cfg is not None:
            wish([t for t in NAMED_SOURCES if getattr(cfg, "own_" + t)], cfg.on and cfg.wants_buffer and source is self._own_source,
                 cfg.own_mic_id)

    def own_want(self, on: bool):
        """FSC-0100: the click on "OBS einrichten" with ours chosen, before OBS is even reached – ``on`` False: that came to nothing."""
        if on and not self.own.state.wanted:            # (chosen already: _look_first knows)
            self._own_hold.set()
        self.cmds.put(("own_want", on))

    def own_make(self):
        """FSC-0100: the user's click: our own profile and scene collection in OBS → event ``obs_own`` (what = obsown's words)."""
        self.cmds.put(("own_make", None))

    def own_back(self):
        """… and the way back to the user's own."""
        self.cmds.put(("own_back", None))

    def trial(self, known=()):
        """FSC-0100: the user's click: OBS records for a few seconds, the file is looked at and goes again → events ``obs_trial``
        (what = obstrial's words). ``known``: the user's own sources with a voice they were told of (obstrial.VOICES)."""
        self.cmds.put(("trial", tuple(known)))

    def start_round(self, **meta):
        self.cmds.put(("start", meta))

    def relabel(self, **meta):
        """1.8.39: the round on record is another map/layout (later banner frames, the user's correction): the
        running recording takes its name and map from ``meta`` (map_id, label) – nothing restarts."""
        self.cmds.put(("relabel", meta))

    def start_early(self, **meta):
        """1.6: record before the banner (start_round) names the round. FSC-0102: from the loading screen on, and once
        more with ``spawn`` when it is over."""
        self.cmds.put(("early", meta))

    def stop_early(self):
        """FSC-0102: the loading screen led to no match."""
        self.cmds.put(("early_off", None))

    def instant_clip(self, **meta):
        """1.6: F8 – the last clip_s seconds of OBS's replay buffer as a clip in Clips/."""
        self.cmds.put(("clip", meta))

    def apply_audio(self):
        """1.6: set OBS's audio sources now (settings changed)."""
        self.cmds.put(("audio", None))

    def stop_round(self, **meta):
        self.cmds.put(("stop", meta))

    def test(self, number=None):
        self.cmds.put(("test", number))

    def mark(self):
        """1.4.2: F8 – note this moment in the running recording (the clip editor jumps to it later)."""
        self.cmds.put(("mark", time.time()))      # 1.57.174: when it was pressed – a clip being saved delays the thread

    def inputs(self, events):
        """1.39.1: the input card's changes of a round as [(wall time, code)] – kept with the recording on air
        (seconds of its file, like the marks) and written next to it as its companion file."""
        if events:
            self.cmds.put(("inputs", list(events)))

    def events(self, events):
        """1.57.135: what the game showed in a round as [(wall time, kind, row)] – kept with the recording on air
        (seconds of its file) and written next to it as "<file>.events.json"; the editor shows them as moments."""
        if events:
            self.cmds.put(("events", list(events)))

    def set_keep(self, t: float, on: bool, file: str = "", place: str = ""):
        """1.5: "behalten" – never deleted for room. ``file``: which entry, when two have one start (``_entry_of``). FSC-0132: ``place``:
        in which folder (recroots.place_of), "" = the normal one – here and below. Index writes stay on this thread."""
        self._go("keep", (float(t), bool(on), str(file), str(place)), [place])

    def meant(self, rel: str, place: str = "") -> tuple:
        """Which file ``rel`` (its name in the recordings folder) is now: (the folder's place, fsops.identity) – "" = there is
        none, NOT_SEEN = it could not be looked at. Taken when the user is asked, compared before anything is deleted."""
        folder, where = (self.folder_of(place, fresh=True), place) if place else self.where()
        path = rel_path(folder, rel) if folder else None
        if path is None:
            return where, NOT_SEEN
        try:
            return where, fsops.identity(os.stat(path))
        except FileNotFoundError:
            return where, ""
        except OSError:
            return where, NOT_SEEN

    def delete(self, t: float, file: str = "", meant=None, place: str = ""):
        """1.5: remove one recording (its files from the index only) and its index entry; ``file`` as in set_keep. ``meant`` =
        meant(file) when the user was asked: another file, or none any more, and nothing is deleted."""
        self._go("delete", (float(t), str(file), meant, str(place)), [place])

    def add_clip(self, key, **meta):
        """1.8.13: the editor saved a clip / still – into the clips index (written on this thread only). ``key`` (filekey):
        the file as it was finished – the entry is for this file in that folder, however long it waits and whatever is
        chosen. Asks the disk nothing: called from the window."""
        self.cmds.put(("clip_add", (dict({"t": time.time()}, **meta), key)))

    def find_unindexed(self):
        """"Aufnahmen nachtragen …": list the videos in the folder that no index entry names (unindexed_videos) →
        event ``unindexed`` (files = [(name, size, mtime)], FSC-0132: with the place of another folder at the end); only reads."""
        self._go("unindexed", None, [spot.place for spot, _role in self._spots()])

    def adopt(self, names):
        """The user confirmed: these files (index names from ``unindexed``, or (name, place)) into the index as recordings without a
        map – never renamed, never deleted here. Index writes stay on this thread."""
        names = tuple(n if isinstance(n, str) else (str(n[0]), str(n[1])) for n in names or () if n)
        self._go("adopt", names, [*(n[1] for n in names if not isinstance(n, str)), *(spot.place for spot, _role in self._spots())])

    def delete_clip(self, name: str, meant=None, place: str = ""):
        """1.8.13: remove one clip – only a file of the clips index (or one the program made before it). ``meant`` as in delete."""
        self._go("clip_delete", (str(name), meant, *([str(place)] if place else [])), [place])

    def set_farming(self, t: float, on: bool, file: str = "", place: str = ""):
        """1.5.4: the statistics marked the round as farming (or not): the recording follows – flag in the index,
        file into / out of the subfolder FARMING_DIR. Unknown rounds are ignored. ``file``: the recording meant (_entry_of);
        FSC-0132: without it the round's, in whichever folder it is."""
        self._go("farming", (float(t), bool(on), str(file or ""), str(place)), [place])

    def set_link(self, kind: str, rel: str, video_id: str, ident: str = "", place: str = ""):
        """1.10: a file was uploaded to YouTube – the video id into the index entry of the recording (``kind``
        "round", ``rel`` as in Recording.file) or the clip ("clip", "Clips/<name>"). Index writes stay here.
        ``ident`` (FSC-0073): only into the entry of this very file (fsops.identity). ``place``: the folder whose entry it is
        (place_of), however long it waits; "" = the one of now – with ``ident`` a copy of the uploaded file, and nothing is said
        when there is none."""
        self.cmds.put(("link", (str(kind), str(rel), str(video_id), str(ident), str(place))))

    def set_overlay(self, box):
        """1.8.89: the overlay picture (obsoverlay.Writer) covers ``box`` = (x, y, w, h) relative to the DBD window,
        None = nothing shown; our image item in OBS is moved there (own source only). Called from the writer."""
        self.cmds.put(("overlay", tuple(int(v) for v in box) if box else None))

    def scene(self, state: str):
        """1.57.119: the game is in the lobby/menus ("lobby") or in a match ("match") – OBS shows the scene the user
        picked for it (Config.scenes; docs/regeln/obs.md)."""
        self.cmds.put(("scene", str(state)))

    def set_game(self, on: bool, rest: bool = False):
        """DBD running or not (1.4.1): starts/stops OBS's replay buffer, checks OBS and the drive once. ``rest`` (FSC-0081,
        "Minimal"): nothing of that, as if DBD were closed – what is done once per DBD start is not done again, though,
        before DBD really was."""
        if rest:
            if self._game or bool(on) != (self._rested is not None):
                self.cmds.put(("rest", bool(on)))
        elif bool(on) != self._game or not on and self._rested is not None:
            self.cmds.put(("game", bool(on)))

    def record_start(self, **meta):
        """1.15: start a recording by hand (button/hotkey) – outside a round too; it runs until record_stop,
        DBD closes or MAX_MANUAL_S. ``meta`` as start_round (t, map_id, label, role, killer, farming, source)."""
        self._asked += 1
        self.cmds.put(("rec_start", meta))

    def record_stop(self):
        """1.15: stop the recording on air now – a manual one or the round's (its tail is skipped)."""
        self.cmds.put(("rec_stop", None))

    def record_pause(self, on: bool):
        """1.15: pause / resume the recording on air (OBS PauseRecord/ResumeRecord); marks keep their place."""
        self.cmds.put(("rec_pause", bool(on)))

    def poll(self):
        """1.15: ask OBS for its state once (recording, buffer, output size, fps, encoder, space) → event
        ``obs_status``; the recordings page calls it every STATUS_POLL_S while shown. A poll still waiting in the
        queue is not doubled."""
        if not self._poll_waiting:
            self._poll_waiting = True
            self.cmds.put(("poll", None))

    def apply_quality(self, plan: dict):
        """1.29 (user's click only): write recquality.plan into OBS – SetVideoSettings and SetProfileParameter for
        recquality.QUALITY_KEYS, never anything else. The values before are posted first (event ``obs_quality``,
        ``before``) so restore_quality can put them back. Refused while OBS records."""
        self.cmds.put(("quality", dict(plan or {})))

    def restore_quality(self, before: dict):
        """1.29: put back what apply_quality changed (``before`` from its event)."""
        self.cmds.put(("quality", dict(before or {}, restore=True)))

    def protect(self, names, shown=()):
        """1.55.1 (audit E-1): the files the app uses now – queued for YouTube or open in an editor (absolute paths). Pruning
        (room, farming days) skips their recordings. FSC-0032: None = not known yet – no recording is pruned until they are.
        FSC-0071: counts at once, also for a cleaning up under way (_used). FSC-0087: an upload is (place, index name), as Job.folder
        and Job.rel, and counts in that folder, whichever is chosen; one whose place is "" (not known) counts in any.
        ``shown`` (FSC-0086): files open on the recordings page, in the small editor or the player above the tiles. Pruning
        skips them too; by hand they can be deleted – what is marked there is always open."""
        names = None if names is None else frozenset(n if isinstance(n, tuple) else str(n) for n in names if n)
        shown = frozenset(str(n) for n in shown if n)
        with self._use_lock:
            self._protected, self._shown = names, shown
            # where a path leads is noted when it is opened: later another drive may have its letter – and one that is opened from
            # there meanwhile is meant too, whichever of the two is closed first
            self._opened = {n: self._opened.get(n, set()) | self._placed(n) for n in (names or frozenset()) | shown
                            if isinstance(n, str) and os.path.isabs(n)}

    def _placed(self, path) -> set:
        """{(place, index name)} of ``path``: in every folder known by its path here (_volumes). Asks the disk nothing."""
        path = os.path.normcase(os.path.abspath(path))
        return {(place, path[len(root):].replace(os.sep, "/")) for root, place in
                [(p.rstrip(os.sep) + os.sep, place) for p, place in list(self._volumes.items())] if path.startswith(root)}

    def _inside(self, folder, at):
        """``inside(names)``: which of ``names`` (protect) are in ``folder``, whose place (filekey) is ``at`` now, as its indexes
        name them. In doubt they are: a place that is not known, or that names no volume (a network folder may have two
        paths). A path counts as it is too: that is what whoever has it open reads."""
        mine = {at, self._place(folder)} - {""}
        if "|" in at:                                       # known for certain: a path that was chosen says less
            mine = {p for p in mine if "|" in p}

        def here(place):
            return "|" not in place or not mine or any(filekey.maybe_same(place, p) for p in mine)

        def inside(names) -> frozenset:
            out = set()
            for n in names:
                if isinstance(n, tuple):
                    out.update([n[1]] if here(n[0]) else [])
                    continue
                out.add(n)
                if os.path.isabs(n):
                    out.update(rel for place, rel in self._opened.get(n) or self._placed(n) if here(place))
            return frozenset(out)
        return inside

    def deleting(self, name) -> bool:
        """FSC-0073: cleaning up has begun to delete the recording ``name`` (one of ``protect``'s): whoever protected it just now
        came too late."""
        with self._use_lock:
            if self._going is None:
                return False
            folder, r, inside = self._going
            return in_use(folder, r, protected_paths(folder, inside([name])))

    def _claim(self, folder, inside, r, used) -> bool:
        """Right before ``r`` is deleted: nobody uses it, and whoever wants to from now on is told so (deleting)."""
        with self._use_lock:
            free = not used(r)
            self._going = (folder, r, inside) if free else None
            return free

    def _clean(self, how, folder, recs, amount, at, protect):
        """``prune``/``prune_farming`` with _claim – FSC-0087: and only while ``folder`` is the place ``at``; once it was not, or could
        not be told, nothing more goes: the next one is not deleted for the one that stayed."""
        self._not_again(folder, at, recs)
        still = [True]

        def here():
            still[0] = still[0] and filekey.place_at(folder) == at
            return still[0]
        try:
            left, deleted = how(folder, recs, amount, protect=protect, claim=functools.partial(self._claim, folder, self._inside(folder, at)),
                                here=here)
            self._went |= {(at, r.file, r.t) for r in recs if r.file in deleted}
            return left, deleted
        finally:
            with self._use_lock:
                self._going = None

    def _not_again(self, folder, at, recs):
        """An entry whose video was deleted already is still listed when its drive went before the index was written. A video that
        has the name by now is not the recorded one: that entry is no reason to delete it (_unproven)."""
        went = {(n, t) for place, n, t in self._went if filekey.maybe_same(place, at)}       # (its volume may have been unknown then)
        for r in recs:
            if (r.file, r.t) in went and not adopted(r) and os.path.exists(rel_path(folder, r.file) or folder):
                self._unproven(r)

    @property
    def place(self) -> str:
        """The recordings folder chosen now (place_of), there or not."""
        cfg = self.cfg
        return place_of(cfg.volume, cfg.rel, cfg.folder)

    def where(self) -> tuple:
        """(folder now or None, its place), both of the same choice."""
        place, folder = self.place, self.folder()
        return (folder, place) if place == self.place else (None, self.place)

    def _spots(self) -> list:
        """FSC-0132: ((recroots.Spot, role), …) beside the normal folder, each once."""
        return self._each(self.cfg.farming, self.cfg.former, recroots.FARMING)

    def _clip_spots(self) -> list:
        """FSC-0133: … those for clips (Root.clips)."""
        return self._each(self.cfg.clips, self.cfg.clips_former, recroots.CLIPS)

    def _each(self, now, former, role) -> list:
        out, seen = [], {"", self.place}
        for spot in (now, *former):
            if spot.place not in seen:
                seen.add(spot.place)
                out.append((spot, role if spot is now else recroots.FORMER))
        return out

    def for_clips(self, place) -> bool:
        """``place`` is another folder than the normal one that clips go or went into. Asks no drive."""
        return any(spot.place == place for spot, _role in self._clip_spots())

    def _is_spot(self, place) -> bool:
        """``place`` is one of these."""
        return any(spot.place == place for spot, _role in self._spots() + self._clip_spots())

    def _find_spot(self, spot) -> str | None:
        """``folder`` for one of the others, asked anew: only from their thread (recroots.Others)."""
        path = find_folder(spot.volume, spot.rel, spot.folder)
        if not path or not readable(path):
            return None
        self._volumes[place_of("", "", path)] = spot.place
        return path

    def roots(self) -> tuple:
        """FSC-0132: every folder with recordings (recroots.Root), the normal one first – each once, also when it was chosen twice. The
        others as they were seen last."""
        return (recroots.Root(self.folder(), self.place), *(one.root for one in self.others.seen()))

    def folder_of(self, place, fresh=False) -> str | None:
        """The folder of the recordings at ``place`` (recroots.place_of), "" = the normal one. None = away, or not one of ours any more.
        ``fresh``: before something is done there – another drive may have its letter by now."""
        if not place or place == self.place:
            return self.folder()
        folder = next((one.root.folder for one in self.others.every() if one.root.place == place), None)
        return folder if folder and (not fresh or "|" not in place or filekey.place_at(folder) == place) else None      # else by its path only

    def _go(self, cmd, arg, places=()):
        """A command from the window. One for another folder waits until its drive is awake, this thread does not."""
        places = [p for p in dict.fromkeys(places) if p and p != self.place]
        if places:
            self.others.wake(places, lambda: self.cmds.put((cmd, arg)))
        else:
            self.cmds.put((cmd, arg))

    def ask_there(self, place, ask, then):
        """The window wants to know something of another folder: ``ask()`` once its drive is awake, never on the window's thread, then
        ``then(answer)`` back there (event ``asked``). Its drive does not come: that is said, and nothing else happens."""
        def awake():
            if self.folder_of(place) is None:
                self._away(place)
            else:
                self._post("asked", then=functools.partial(then, ask()))
        self.others.wake([place], awake)

    def clip_folder(self, then) -> bool:
        """FSC-0133: where a clip that is made now goes. False: into the normal folder, as ever. Else ``then(the Clips/ for it)`` once that
        drive is awake, as in ``ask_there``; None = it is away, or nothing can be made there."""
        place = next((spot.place for spot, role in self._clip_spots() if role == recroots.CLIPS), "")

        def awake():
            folder = self.folder_of(place)
            try:
                if folder is not None:
                    os.makedirs(clips_dir(folder), exist_ok=True)
            except OSError as e:
                log.info("Clip-Ordner nicht anlegbar: %s", type(e).__name__)
                folder = None
            self._post("asked", then=functools.partial(then, folder and clips_dir(folder)))
        if place:
            self.others.wake([place], awake)
        return bool(place)

    def wake_there(self, places, then):
        """``then()`` on the window's thread once the drives of ``places`` are awake – or away: what is there goes on."""
        self.others.wake(places, lambda: self._post("asked", then=then))

    @property
    def _at_rest(self) -> bool:
        """FSC-0132: no round and no recording: the other folders may be looked at."""
        return self.active is None and self._pending is None and not self.in_round()

    def _look_others(self):
        """When a drive came or went, and once an hour, for what is too old there too; never while a round runs."""
        self.others.give_up()
        if not (self._spots() or self._clip_spots()) or not self._at_rest:
            return
        drives = _kernel32().GetLogicalDrives() if sys.platform == "win32" else 0
        if self._others_t is None or drives != self._others_drives or time.monotonic() - self._others_t >= FARMING_CHECK_S:
            self._others_t, self._others_drives, self._others_clean = time.monotonic(), drives, True
            self.others.look()
        if self._others_clean and time.monotonic() >= self._others_again and self._protected is not None and self.cfg.on and self.cfg.farming.place:
            self._others_clean = False
            self._go("clean_others", None, [self.cfg.farming.place])

    def _place(self, folder) -> str:
        """The place (place_of) of a path that ``folder`` or ``_at`` gave."""
        path = place_of("", "", folder)
        return self._volumes.get(path, path)

    def _named(self, place) -> str:
        """The one name a place has here, whoever tells it (a FileKey, a link): a folder chosen without its volume is known by its
        path only, and a path whose volume is known (_volumes) by that."""
        mine = self.place
        if place == mine or self._is_spot(place):
            return place
        if "|" not in place:
            self.folder()                                   # (tells _volumes)
            return self._volumes.get(place, place)
        folder = folder_at(place)
        path = place_of("", "", folder or "")
        return path if path and path in (mine, self._volumes.get(path)) else place

    def _at(self, place) -> str | None:
        """FSC-0073: the folder of ``place``, which an index write waits for, under the letter its drive has now. None = away:
        another drive that got its letter is not meant."""
        if place == self.place:
            self._folder_hit = None                         # asked anew: the answer kept may be of the drive before
            return self.folder()
        folder = self.folder_of(place, fresh=True) if self._is_spot(place) else folder_at(place)
        if folder is None or not readable(folder):
            return None
        self._volumes[place_of("", "", folder)] = place
        return folder

    def _used(self, folder, new=(), at="", shown=True):
        """For ``prune``/``prune_farming``: the files in use in ``folder`` at the moment it is asked (None = not known), and ``new``,
        index names of it. ``at``: its place (filekey) now, if it was asked for. ``shown``: also what is open on the page."""
        inside = self._inside(folder, at)

        def now():
            names = self._protected
            return None if names is None else inside(names | self._shown if shown else names).union(new)
        return now

    def _filed_last(self, folder, recs=()) -> set:
        """What making room in ``folder`` never takes: the index names of the round filed last there (_filed) – FSC-0087: with
        rounds of an earlier start the newest one of its index ``recs`` – and of those that wait."""
        place = filekey.place_at(folder)
        last = {n for p, n in self._filed.items() if filekey.maybe_same(p, place)} | \
            {r.file for r in sorted((r for r in recs if self._again and not adopted(r)), key=lambda r: r.t)[-1:]}
        return last | self._held(folder, place)

    def _rounds_late(self, folder, at) -> list:
        """The rounds that wait for the index of ``folder``, whose place (filekey) is ``at`` now."""
        here = {at, place_of("", "", folder)}
        return [x for x in self._entries_late() if x[1].note["what"] == "round" and here & {x[2][0], x[1].note["place"]}]

    def _held(self, folder, at) -> set:
        """The index names of the rounds that wait there: another version of one may be listed already. FSC-0132: and of those whose
        original is elsewhere still."""
        return {n for p, n in self.moves.held if filekey.maybe_same(p, at)} | {n for x in self._rounds_late(folder, at) for n in (x[2][1], x[1].note["first"]) if n}

    def _unsettled(self, folder, at, but=()) -> bool:
        """FSC-0087: a round an earlier start left still waits there, or nobody knows yet: until it was looked at nothing is
        cleaned up. One of an unsure place (_later) does not stop it for good: only its names are left alone (_held).
        ``but``: these do not count."""
        return self._waiting_open or any(self._is_again(x) and not x[1].unsure and not any(x is b for b in but)
                                         for x in self._rounds_late(folder, at))

    def quit(self):
        self._left_at = time.monotonic()
        self._leaving.set()
        if end_by := getattr(self._source, "end_by", None):
            end_by(self._left_at + QUIT_STOP_S)
        self.cmds.put(("quit", None))
        if self.is_alive():
            threading.Thread(target=self._stop_beside, name="obs-stop", daemon=True).start()

    def _on_air(self):
        """The recorder's thread says what OBS records for it now – after each command, and at once when it starts one."""
        a, t = self.active, self._trial                     # (both: a trial that OBS never answered for, beside a recording without it)
        t = t if a is None else None
        a = t.a if t is not None else a
        port, password = t.login if t is not None and not self._trial_here(t) else (self.cfg.port, self.cfg.password)
        with self._air_lock:
            if a is None or self._stopped is not None and self._stopped[0] is a.get("mark"):
                self._air = None
                return
            self._air = {k: a[k] for k in ("since", "paused_s", "paused_at", "seen_ms", "gone", "unseen") if k in a}
            self._air.update(mark=a.setdefault("mark", object()), port=port, password=password,
                             source=self._source if t is None else t.source, there=by_itself(self) or self._reachable is not False)
        if a is self.active:
            self._jot(a)

    def _jot(self, a):
        """FSC-0099: what is known of the recording on air goes beside its parts, for the start after a crash (_finish_left). No names of
        players, nothing of what was pressed or seen (docs/regeln/aufnahme.md)."""
        jot = getattr(self._source, "jot", None)
        if jot is None:
            return
        known = {k: a[k] for k in ("t", "since", "map_id", "label", "role", "killer", "farming", "manual") if a.get(k)}
        if isinstance(a.get("pre_tracks"), Named):
            known.update(pre=os.path.basename(a.get("pre") or ""), pre_tracks=list(a["pre_tracks"]))
        try:
            jot({**known, "marks": list(a.get("marks") or [])})
        except OSError as e:
            log.info("Aufnahme: Zettel nicht geschrieben (%s)", type(e).__name__)

    def _stop_beside(self):
        """The program was quit and the recorder's thread is at something that takes long (a rename, a cut, a look at the tracks):
        OBS stops our recording all the same, before the program ends (app.QUIT_RECORDER_S). Only that, as "quit" does it
        (ObsSource.stop); what OBS answers waits for the recorder's thread, which files the round (_finish). No connection
        when nothing of ours is recorded or OBS was not there."""
        end, wait = self._left_at + QUIT_STOP_S, QUIT_GRACE_S
        while not self._at_quit.wait(wait):
            left = end - time.monotonic()
            if left <= 0 or not self._air_lock.acquire(timeout=left):
                return
            try:
                a, wait = self._air, QUIT_GRACE_S
                if a is None or not a["there"]:
                    continue
                left = end - time.monotonic()
                if left <= 0:
                    return
                self._stopped = (a["mark"], a["source"].stop_beside(a, left))
                t = self._trial
                if t is not None and t.a["mark"] is a["mark"]:
                    t.stopped(self._stopped[1])
                self._air = None
                log.info("OBS: Aufnahme beim Beenden gestoppt")
            except Exception as e:                          # the kind only; tried again
                log.info("OBS: Aufnahme beim Beenden noch nicht gestoppt (%s)", type(e).__name__)
            finally:
                self._air_lock.release()

    # ---- thread
    IDLE_WAIT_S = 5.0                 # how long the thread waits for a command before its idle work

    def run(self):
        # 1.38.18 (audit, reproduced): the idle work ran only when the queue stayed empty for IDLE_WAIT_S – with the
        # recordings page shown, a "poll" came every STATUS_POLL_S (2 s), so during a recording neither the full-drive
        # check nor MAX_ROUND_S/MAX_MANUAL_S nor the recheck ever ran. Now it is due by time, whatever arrives.
        idle_due = time.monotonic() + self.IDLE_WAIT_S
        self._restore()
        self._own_say(self.own.words())
        while True:
            wait = max(0.0, idle_due - time.monotonic())
            if self._pending is not None:
                wait = max(0.05, min(wait, self._pending[1] - time.time()))
            if self._trial is not None:
                wait = max(0.0, min(wait, self._trial.due - time.monotonic()))
            if self._still_open:
                wait = max(0.0, min(wait, self._still_open[0][0] - time.monotonic()))
            try:
                cmd, arg = self.cmds.get(timeout=wait)
            except queue.Empty:
                if self._still_open and time.monotonic() >= self._still_open[0][0]:       # (whatever else was asked for came first)
                    cmd, arg = "delete_again", self._still_open.pop(0)[1]
                else:
                    idle_due = time.monotonic() + self.IDLE_WAIT_S
                    self._idle_work()
                    continue
            try:
                self._command(cmd, arg)
            finally:
                if cmd == "rec_start":                  # it runs, or the user was told why not
                    self._answered += 1
            if cmd == "quit":
                return
            self._on_air()
            if time.monotonic() >= idle_due:
                idle_due = time.monotonic() + self.IDLE_WAIT_S
                self._idle_work()

    def _idle_work(self):
        # 1.16.1 (audit, reproduced): only ObsError was caught here – an OSError while the index was written
        # (drive unplugged between folder() and the write, disk full, a virus scanner holding the .tmp) ended
        # the thread for good: no recording ever again, a running OBS recording never filed, nothing in the
        # log. Every idle step is tried on its own; the thread never dies of one of them.
        for step in (self._trial_due, self._due, self._anchor, self._watchdog, self._recheck, self._look_at_space,
                     self._expire_farming, self._look_others, self.moves.step, self.clip_moves.step, self._make_room, self._settle_parts, self._late_steps, self._tell_hints, self._finish_left,
                     self._end_buffer, self._own_due):
            if self._leaving.is_set():                      # "quit" waits: it ends the round and brings the late entries itself
                break
            try:
                step()
            except ObsError as e:
                self._say(cause_of(e), False, err=True)     # 1.24.6: e.g. StopRecord at the round end
            except Exception:
                log.exception("OBS-Aufnahme: %s", step.__name__)
                self._say(_("Fehler in {step} – siehe Log.", step=step.__name__.strip("_")), False)
        self._on_air()

    def _command(self, cmd, arg):
        """One command from the queue; "quit" stops OBS's recording and our buffer (the caller ends the thread)."""
        self._testing = cmd == "test"
        try:
            if self._trial_before(cmd, arg):
                return
            if cmd == "quit":
                # 1.8.38: quitting mid-round (or in the tail) stops the recording and our replay buffer –
                # else OBS records on, the file is never filed and every later round finds "OBS nimmt schon
                # auf" and starts nothing
                self._at_quit.set()
                self._quitting = True
                self._trial_quit()
                try:
                    self._game_changed(False)
                except Exception:
                    log.exception("OBS-Aufnahme beim Beenden")
                self._delete_last()
                # the last chance for an entry that waited for its index – FSC-0087: more than one only for what would be lost
                for wait, left in ((0.0, lambda x: not self._is_again(x)), (0.5, self._ends_with_us), (1.0, self._ends_with_us)):
                    if any(map(left, self._late)):
                        time.sleep(wait)
                        self._late_steps(force=True, which=left)
                return
            if cmd == "config":
                changed = arg != (self._plain or self.cfg)
                self._own_rules(self._own_where, arg)
                self._others_t = None              # FSC-0132
                self.moves.poke()
                self._look_others()
                self._look_at_space(force=True)    # the tile follows a new folder/switch at once
                if changed and self._game:         # 1.8.42 (user: "Fenster wurde nicht hinterlegt"): a setting
                    self._ready = False            # changed while DBD runs – OBS is set up again within seconds,
                    self._next_check = 0.0         # not only at the next DBD start
                if by_itself(self) and not (arg.on and self._wants_buffer()):
                    self._stop_buffer()            # FSC-0099: nothing is recorded for what is not wanted any more
                    self._buffer_tried = False     # … until it is again
            elif cmd == "use":
                self._use(arg)
            elif cmd == "test":
                self._test(arg)
            elif cmd == "start":
                self._begin(arg)
            elif cmd == "early":
                self._begin_early(arg)
            elif cmd == "early_off":
                self._end_early()
            elif cmd == "relabel":
                if self.active is not None:
                    self.active.update({k: v for k, v in arg.items() if k in ("map_id", "label") and v})
            elif cmd == "clip":
                self._instant_clip(arg)
            elif cmd == "audio":
                self._audio_now()
            elif cmd == "stop":
                self._stop_later(arg)
            elif cmd == "game":
                if arg != self._game:               # 1.12.3: the ticks of a busy thread queued it again and
                    self._game_changed(arg)         # again – each reset the once-per-DBD-start guards
                elif not arg:
                    self._rested = None
            elif cmd == "rest":
                self._rest(arg)
            elif cmd == "overlay":
                self._overlay_moved(arg)
            elif cmd == "scene":
                self._scene(arg)
            elif cmd == "mark":
                self._mark(arg)
            elif cmd == "inputs":
                self._inputs(arg)
            elif cmd == "events":
                self._events(arg)
            elif cmd == "rec_start":
                self._manual_start(arg)
            elif cmd == "rec_stop":
                self._manual_stop()
            elif cmd == "rec_pause":
                self._pause(arg)
            elif cmd == "quality":
                self._quality(arg)
            elif cmd == "own_want":
                self._own_want(arg)
            elif cmd == "own_make":
                self._own_make()
            elif cmd == "own_back":
                self._own_back()
            elif cmd == "trial":
                self._trial_start(arg or ())
            elif cmd == "trial_seen":
                self._trial_seen(arg)
            elif cmd == "poll":
                self._poll_waiting = False
                self._poll()
            elif cmd == "keep":
                self._set_keep(*arg)
            elif cmd == "delete":
                self._delete_one(*arg)
            elif cmd == "farming":
                self._set_farming(*arg)
            elif cmd == "link":
                kind, rel, video_id, ident, place = arg
                if place or not ident:
                    self._links[(place or self.place, kind, rel)] = video_id
                self._set_link(*arg)
            elif cmd == "link_awake":              # FSC-0132: the drive of its folder answers
                self._set_link(*arg, awake=True)
            elif cmd == "clip_add":
                self._add_clip(*arg)
            elif cmd == "clip_awake":              # FSC-0133: … and the entries of its clips, which wait for that
                self._awake = arg
                try:
                    self._late_steps(force=True, which=lambda x: bool(x[2]) and x[2][0] == arg)
                finally:
                    self._awake = ""
            elif cmd == "clip_delete":
                self._delete_clip(*arg)
            elif cmd == "delete_again":
                what, arg, *again = arg
                (self._delete_one if what == "delete" else self._delete_clip)(*arg, again=again)
            elif cmd == "unindexed":
                self._find_unindexed()
            elif cmd == "adopt":
                self._adopt(arg)
            elif cmd == "move":                    # FSC-0132: the drives of a round on its way are awake
                self.moves.run(arg)
            elif cmd == "moved":                   # … and its thread is done
                self.moves.done(*arg)
            elif cmd == "clip_move":               # FSC-0133
                self.clip_moves.run(arg)
            elif cmd == "clip_moved":
                self.clip_moves.done(*arg)
            elif cmd == "others":                  # … seen anew
                self.moves.poke()
                self.clip_moves.poke()
                self._look_at_space(force=True)
                self._settle_there()
                bare = [x.root.place for x in self.others.clips() if x.root.clips == recroots.FORMER and x.bare]
                if bare:                           # (not one a clip is on its way to)
                    self.clip_moves.scan()
                    to = {to for to, _name in self.clip_moves.held} | {x[2][0] for x in self._late if x[2]}
                    bare = [] if self.saving() else [p for p in bare if p not in to]        # (nor one an export or an entry waits for)
                self._post("others", empty=self._empty_former(), **({"bare": bare} if bare else {}))
            elif cmd == "clean_others":
                self._clean_others()
        except ObsError as e:
            self._say(cause_of(e), False, err=True)
        except OSError as e:                       # its text names the file: only the kind
            log.error("OBS-Aufnahme (%s): %s %s", cmd, type(e).__name__, e.errno)
            self._say(_("Fehler: {error}", error=type(e).__name__), False, err=True)
        except Exception as e:                     # never let the thread die
            log.exception("OBS-Aufnahme")
            self._say(_("Fehler: {error}", error=e), False, err=True)
        try:
            self._trial_after(cmd)
        except Exception:                          # … nor of what is left of a trial
            log.exception("OBS: Probeaufnahme")

    def _say(self, text, ok, err=False):
        """``err`` (1.24.5): a failure (OBS away, password, protocol) – red in the settings, not a hint in amber;
        the event carries it only when set (the hints' events stay as they were)."""
        # 1.38.57 (security review): an error may carry a local peer's text – one line; the peer's part is clipped
        # in ObsClient.request already, the limit here only stops a runaway (our own hints are a few hundred chars)
        names = {"names": text.names} if getattr(text, "names", ()) else {}      # FSC-0138: the log leaves them out (App._log)
        text = ObsClient.clean(text, 1000) if err else home_masked(text)
        if self._testing and by_itself(self):            # FSC-0099: the connection to OBS is tried out, the recording is not its own
            self._post("status", text=text, ok=ok, obs=True, err=err, **names)
            return
        self.status = text
        self._post("status", text=text, ok=ok, **({"err": True} if err else {}), **names)

    @property
    def obs_ready(self) -> bool | None:
        """1.24.5 (review): while DBD runs, whether the recorder's last connection to OBS worked (True) or failed
        (False); None while DBD does not run or before the first try. 1.24.6 (second review): from ``_reachable``,
        not ``_ready`` – that one only says "set up" (a settings change resets it while OBS stays connected) and is
        not checked again without replay buffer or OBS overlay. Read by the overview."""
        if not self._game:
            return None
        return self._reachable

    def _buffer_state(self, c):
        state = self._source.buffer(c)
        if state and by_itself(self):
            self._buffer_ours = True                    # nobody else has one; it outlives a window that was gone for a while
        elif not state and self._buffer_over:
            self._buffer_ours = self._buffer_over = False       # it has ended after all: one that runs later is the user's
        return state

    def state(self) -> str:
        """FSC-0099: the line of the diagnosis about Fog Scout's own recording: numbers and kinds, no names, titles or paths."""
        ask = getattr(self._source, "status", dict)()
        tracks = (self.active or {}).get("tracks")
        return " ".join([f"nimmt_auf={self.recording}", *(f"{word}={ask.get(key) or '–'}" for word, key in (
            ("Zustand", "state"), ("Ende", "why"), ("Fehler", "trouble"), ("Encoder", "encoder"), ("Bilder", "pictures"),
            ("fehlende_Bilder", "missing"))), f"Tonspuren={len(tracks) if isinstance(tracks, Named) else '–'}"])

    def _wants_buffer(self) -> bool:
        return self.cfg.wants_buffer and (self.cfg.buffer_auto or by_itself(self)) and BUFFER in self._source.can

    def _client(self) -> ObsClient:
        try:
            c = ObsClient(self.cfg.port, self.cfg.password).connect()
            c.look = self._look_first
        except ObsError:
            if not by_itself(self):
                self._reachable = False          # 1.24.6: every connection says whether OBS is there (obs_ready)
            raise
        if not by_itself(self):
            self._reachable = True
        return c

    # ---- FSC-0099: another source of the recordings
    def _use(self, source):
        self._next_source = source if source is not self._source else None
        if self.active is None and self._next_source is not None:
            self._change_source()
            if self.status:
                self._say("", True)                     # it was about the other one; _setup says how this one is

    def _change_source(self):
        """No recording is on air (any more): the source told by ``use`` takes over, and the one before is asked nothing from here on.
        Its buffer ends first, when it is ours. Set up is the new one by the next idle look (_recheck), so that a round that
        starts right now does not wait for it."""
        source, self._next_source = self._next_source, None
        if source is None or self._quitting:            # at the quit _game_changed ends the buffer, and nothing is recorded any more
            return
        self._stop_buffer()
        self._buffer_ours = self._buffer_over = False
        self._changed, self._no_window, self._sound_due = True, 0.0, True
        if not by_itself(self):
            self._obs_tried = self._buffer_tried        # docs/regeln/obs.md: OBS's buffer is started once per DBD start
        self._source = source
        self._own_plain()                               # FSC-0100: what counts in OBS counts there only
        self._own_used = self._own_used or by_itself(self)
        self._buffer_tried, self._buffer_check = self._obs_tried and not by_itself(self), False
        self._reachable, self._ready, self._fresh, self._next_check = None, False, bool(self._game), 0.0
        self._overlay_item = self._overlay_placed = self._picture_scene = None
        self._picture_hint = self.picture = ""
        self._picture_streak = 0
        self._routed, self._split, self._own_sound, self._steady = None, False, {}, None
        self._slow = {}
        log.info("Aufnahme: ab jetzt mit %s", "Fog Scout" if by_itself(self) else "OBS")

    def _stop_buffer(self) -> bool:
        """The buffer ends, when it is ours; True: OBS did it now. FSC-0100: in our own profile it would keep OBS from going back.
        Refused by OBS it stays ours there, and OBS is asked again (_end_buffer). When OBS is not reached it may be another one that answers next time, and a buffer in
        that one is not ours. Only a connection that was cut is opened again right away: nobody starts another OBS and a buffer in it
        meanwhile."""
        self._buffer_over = False
        again = (self.own.state.place == "in" or self.own.state.half) and not self._leaving.is_set()      # half: "Zurück" was clicked
        if not self._buffer_ours:
            return False
        ended = False
        if by_itself(self):                             # FSC-0099: also without the game's window – it would begin again by itself
            self._buffer_ours = False
            self._source.stop_buffer(None)
            return False
        for _n in range(1 + again):
            try:
                c = self._source.open()
                try:
                    self._source.stop_buffer(c)
                    ended = True
                    break
                except Refused as e:
                    if not again:
                        raise
                    log.info("OBS: Wiederholungspuffer nicht gestoppt (%s)", e)
                    self._buffer_ours = self._buffer_over = bool(self._source.buffer(c))      # not: it had ended already
                    return False
                finally:
                    c.close()
            except NotThere as e:
                log.info("OBS: Wiederholungspuffer nicht gestoppt (%s)", e)
                break
            except ObsError as e:
                log.info("OBS: Wiederholungspuffer nicht gestoppt (%s)", e)
        self._buffer_ours = False
        return ended

    def _end_buffer(self):
        if self._buffer_over and not self._game and self._stop_buffer() and self._rested:
            self._rested["_obs_tried"] = False          # FSC-0138: as in _rest – it ran, and only "Minimal" ended it, a moment later

    def _mark(self, wall=None):
        if self.active is None:
            self._post("marked", pos=None)
            return
        pos = rec_position(self.active, wall) if wall is not None else None
        pos = round(rec_elapsed(self.active) if pos is None else pos, 1)      # 1.15: pauses do not move the marks
        self.active.setdefault("marks", []).append(pos)
        self._post("marked", pos=pos, n=len(self.active["marks"]))

    def _inputs(self, events):
        """1.39.1: wall times → seconds of the recording on air (before it and in a pause: left out)."""
        a = self.active
        if a is None:
            return
        out = a.setdefault("inputs", [])
        for wall, code in events:
            pos = rec_position(a, float(wall))
            if pos is not None and len(out) < MAX_INPUT_EVENTS:
                out.append((round(pos, 2), int(code)))

    def _events(self, events):
        """1.57.135: wall times → seconds of the recording on air (before it and in a pause: left out)."""
        from .moments import MAX_GAME
        a = self.active
        if a is None:
            return
        out = a.setdefault("events", [])
        for wall, kind, row in events:
            pos = rec_position(a, float(wall))
            if pos is not None and len(out) < MAX_GAME:
                out.append((round(pos, 2), str(kind), int(row)))

    @staticmethod
    def _entry_of(recs, t, file=""):
        """1.57.174 (audit): the entry with start ``t`` – and file ``file`` when the page names it: two recordings with
        one start (an index merged from two PCs) had the first of them deleted, whichever was asked for."""
        same = [r for r in recs if abs(r.t - t) < 1e-6]
        return next((r for r in same if r.file == file), None if file else same[0] if same else None)

    def _away(self, place):
        """FSC-0132: the user asked for something in a folder whose drive is not there."""
        farms = any(spot.place == place for spot, _role in self._spots())
        self._warn(_("Farming-Laufwerk nicht angeschlossen.") if farms else _("Clip-Laufwerk nicht angeschlossen.") if place
                   else _("Aufnahme-Laufwerk nicht angeschlossen."))

    def _set_keep(self, t, on, file="", place=""):
        folder = self.folder_of(place, fresh=True)
        if folder is None:
            self._away(place)
            return
        recs = load_index(folder, strict=True)
        hit = self._entry_of(recs, t, file)
        if hit is None:
            return
        hit.keep = on
        save_index(folder, recs)
        self._post("changed", what="keep", t=t, on=on, file=hit.file)
        self._look_at_space(force=True)
        self._seen_anew(place)

    def _set_farming(self, t, on, file="", place=""):
        mine, folder = self.folder(), self.folder_of(place, fresh=True)
        recs = load_index(folder, strict=True) if folder else []
        hit = self._entry_of(recs, t, file)
        if hit is None:
            where = None if file or place else next(((r.file, one.root.place) for one in self.others.seen() for r in one.recs if r.t == t), None)
            if where is not None:                           # FSC-0132: in another folder
                self._go("farming", (t, on, *where), [where[1]])
            return
        new, hit.farming, old = hit.farming is not on, on, hit.file
        # FSC-0132: goes into another folder, or is on its way already: here it stays as it lies
        there = self.moves.mark(hit, place or self.place, on) if new else recroots.move_of(hit) is not None
        # another entry (a kept one, a taken-in one) names the same video: moved, that one would have lost it
        both = shared_files(folder, recs, [hit]) & {os.path.normcase(os.path.abspath(p)) for p in
                                                    (rel_path(folder, n) for n in (hit.file, hit.pre) if n) if p}
        # 1.57.174 (audit): not while it waits for its upload or is open in an editor – both know the old name; the
        # flag alone is enough for the page and the cleanup
        if folder == mine and self.cfg.farming_sub and not there and not both and not _used_now(folder, self._used(folder, at=filekey.place_at(folder), shown=False))(hit):   # both parts
            dest = os.path.join(folder, FARMING_DIR) if on else folder
            prefix = FARMING_DIR + "/" if on else ""
            try:
                os.makedirs(dest, exist_ok=True)
            except OSError:
                dest = None
            for attr in ("file", "pre", "inputs", "events"):        # 1.39.1: the input file goes along (1.57.135: events)
                name = getattr(hit, attr)
                src = rel_path(folder, name) if name else None
                if dest is None or not src or not os.path.exists(src):
                    continue
                base = os.path.basename(src)
                if os.path.dirname(src) == os.path.normpath(dest):
                    continue                                # already where it belongs
                if attr in ("inputs", "events"):            # 1.39.1: named after its video (the editor finds it so)
                    if os.path.dirname(rel_path(folder, hit.file) or "") != os.path.normpath(dest):
                        continue                            # which stayed (somebody holds it): they stay with it
                    from .inputs import INPUTS_SUFFIX
                    from .moments import EVENTS_SUFFIX
                    base = os.path.basename(hit.file) + (INPUTS_SUFFIX if attr == "inputs" else EVENTS_SUFFIX)
                    if os.path.exists(os.path.join(dest, base)):
                        continue
                    target = os.path.join(dest, base)
                    moved = self._move(src, target, wait_on=self._wait_on)
                    if moved == target:
                        setattr(hit, attr, prefix + base)
                    continue
                moved = self._move_new(src, dest, base, wait_on=self._wait_on)
                if moved != src:
                    at = filekey.place_at(folder)
                    for p, n in list(self._filed.items()):                  # still the one cleaning up never takes
                        if n == name and filekey.maybe_same(p, at):
                            self._filed[p] = prefix + os.path.basename(moved)
                    setattr(hit, attr, prefix + os.path.basename(moved))
        save_index(folder, recs)
        self._post("changed", what="farming", t=t, on=on, file=hit.file,
                   **({"old": old, "place": self._place(folder)} if hit.file != old else {}))
        self._look_at_space(force=True)
        self._seen_anew(place)

    def _set_link(self, kind, rel, video_id, ident="", place="", copy=None, awake=False):
        """``copy``: ``place`` is only where a copy of the file was looked for the first time – that folder, whatever is chosen since.
        ``awake``: the drive of another folder than the normal one was asked for already (Others.wake), never by this thread and not
        while a round runs."""
        copy, place = bool(ident) and not place if copy is None else copy, place or self.place
        if self._links.get((place, kind, rel), video_id) != video_id:      # FSC-0073: a newer upload of the file came up since
            return
        beside = self._is_spot(place)
        if beside and not (awake and self._at_rest):
            if self._at_rest and self.folder_of(place):
                self.others.wake([place], lambda: self.cmds.put(("link_awake", (kind, rel, video_id, ident, place, copy))))
            else:
                self._later(lambda: self._set_link(kind, rel, video_id, ident, place, copy), link=True)
            return
        named = self._named(place)
        folder = self._at(named)

        def later():
            self._later(lambda: self._set_link(kind, rel, video_id, ident, place, copy), link=True)

        def another(waits):                                 # for certain another file than the one that was uploaded
            return bool(ident) and waits != NOT_SEEN and not (fsops.same_file(ident, waits) or fsops.same_file(waits, ident))
        if folder is None:                                  # FSC-0071: the drive is away – not forgotten in this session
            later()
            return
        if self._waiting_open or any(f[1] == rel and filekey.maybe_same(f[0], named) and not (step.unsure and another(step.note["ident"]))
                                     for _due, step, f in self._entries_late()):
            later()                                         # FSC-0087: after the entry of its file, which would replace the one that
            return                                          # has the name now
        there, name = readable(folder), rel
        try:
            found = self._link(kind, rel, video_id, folder, ident)
            if ident and not (found or copy):
                name = self._renamed(kind, rel, folder, ident)
                if name is None:
                    return                                  # more than one may be it: the link stays noted
                found = bool(name) and self._link(kind, name, video_id, folder, ident)
        except OSError:                                     # 1.57.174: locked – the link of the upload was lost
            found = sure = False
        else:
            # no such entry and none on its way: done with it. FSC-0071: an index on a drive that is away reads as empty –
            # it was there before and after
            sure = there and readable(folder) and not any(
                f[1] == rel and filekey.maybe_same(f[0], named) for _due, _step, f in self._entries_late())
            if copy and sure and not found:                 # another folder than it was uploaded from: it stays noted
                return
        if not (found or sure):
            later()
            return
        self._post("changed", what="link", file=name or rel, item=kind, id=video_id,     # "kind" is the callback's own name
                   # FSC-0073: written in another folder than the one of now; FSC-0087: or nowhere, the name is another file's
                   **({} if named == self.place and (found or not ident) else {"here": False}), **({"place": place} if beside else {}))
        self._seen_anew(place)

    @staticmethod
    def _renamed(kind, rel, folder, ident) -> str | None:
        """FSC-0087: the name the recording has by now that was ``rel`` (moved into or out of FARMING_DIR, _set_farming): the same
        but for the numbers _move_new may have given it. "" = none, None = several may be it."""
        def base(name):
            stem, ext = os.path.splitext(os.path.basename(name))
            while _COPY_RE.search(stem):
                stem = _COPY_RE.sub("", stem)
            return os.path.normcase(stem + ext)

        def other(name):                                    # in the other folder; in this one only with a full identity
            return os.path.dirname(name) != os.path.dirname(rel) or ident.count("-") > 1
        hits = set()
        for name in {r.file for r in load_index(folder, strict=True) if r.file} - {rel} if kind != "clip" else ():
            path = rel_path(folder, name) if base(name) == base(rel) and other(name) else None
            try:
                if path and fsops.same_file(ident, fsops.identity(os.stat(path))):
                    hits.add(name)
            except FileNotFoundError:
                pass
        return None if len(hits) > 1 else next(iter(hits), "")

    @staticmethod
    def _link(kind, rel, video_id, folder, ident="") -> bool:
        if ident:
            try:
                if not fsops.same_file(ident, fsops.identity(os.stat(rel_path(folder, rel) or ""))):
                    return False
            except FileNotFoundError:
                return False
        if kind == "clip":
            cdir = clips_dir(folder)
            clips = load_clips(cdir, strict=True)
            hit = next((c for c in clips if c.file == os.path.basename(rel)), None)
            if hit is None:
                return False
            hit.yt = video_id
            save_clips(cdir, clips)
        else:
            recs = load_index(folder, strict=True)
            hit = max((r for r in recs if r.file == rel), key=lambda r: r.t, default=None)      # the file is the last one's
            if hit is None:
                return False
            hit.yt = video_id
            save_index(folder, recs)
        return True

    def _still_meant(self, rel, meant, place="", again=None) -> bool:
        """The yes counts for the file it was asked about (meant): it is still that one, in the folder of then. Else he is told.
        ``again`` (_open_yet): it may have gone since the first try, by that one or another yes – what is left of it goes too."""
        if meant is None or meant[1] != NOT_SEEN and self.meant(rel, place) in ((meant, (meant[0], "")) if again else (meant,)):
            return True
        self._warn(Told(_("Nichts gelöscht: {file} ist nicht mehr da oder inzwischen eine andere Datei.", file=os.path.basename(rel)), os.path.basename(rel)))
        return False

    def _by_hand(self, folder, at, r, refused) -> bool:
        """FSC-0073: may ``r`` go, which the user deletes by hand? Not while it waits for its upload or is open in an editor
        (protect, _claim) – then he is told so: ``refused`` with the reason. After True: _by_hand_done. ``at``: the place (filekey)
        ``folder`` was when the yes was looked at – what is asked here holds for that one only (_still_there)."""
        if self._claim(folder, self._inside(folder, at), r, _used_now(folder, self._used(folder, at=at, shown=False))):
            return True
        self._warn(Told(_(refused, file=os.path.basename(r.file), error=_("die Warteschlange ist gerade nicht lesbar")
                     if self._protected is None else _("wartet auf den YouTube-Upload oder ist in einem Editor offen")), os.path.basename(r.file)))
        return False

    def _by_hand_done(self):
        with self._use_lock:
            self._going = None

    def _open_yet(self, e, what, arg, again, gone=(), which=None) -> bool:
        """Test round 2.0: a file the user deletes is open. What the page's player read of it ends a moment after the player, so it is
        tried again for DELETE_FOR_S, every check anew – from the run loop: this thread waits for no file, a round or F8 comes first.
        False: it is not that, its time is up or the program ends. ``again`` = (until when, its files that are gone, ``which``), None = the
        first try; ``which``: {name: identity} of its files then – another one that got such a name since stays."""
        now = time.monotonic()
        until = again[0] if again else now + DELETE_FOR_S
        if getattr(e, "winerror", None) != SHARING_VIOLATION or self._leaving.is_set() or now >= until:
            return False
        self._still_open.append((now + DELETE_WAIT_S, (what, arg, until, tuple(gone), which)))
        return True

    def _delete_last(self):
        """FSC-0138: the program ends while what the user deleted is tried again (_open_yet): one last try, every check anew – by now its
        windows and players are closed. No more than that: the end waits for no file."""
        waiting, self._still_open = self._still_open, []
        if waiting:
            time.sleep(max(0.0, min(DELETE_WAIT_S, waiting[-1][0] - time.monotonic())))
        for _due, arg in waiting:
            self._command("delete_again", arg)

    def _delete_one(self, t, file="", meant=None, place="", copied=False, again=None):
        """``copied``: the original of a copy that was deleted, so only the files that copy was made of, no other of that name.
        ``again``: as in _open_yet."""
        folder = self.folder_of(place, fresh=True)
        if folder is None:
            self._away(place)
            return
        at = filekey.place_at(folder)
        if not self._still_meant(file, meant, place, again):
            return
        recs = load_index(folder, strict=True)
        hit = self._entry_of(recs, t, file)
        move = recroots.move_of(hit) if copied and hit is not None else None
        if copied and not (move and move.files):
            return
        of = {f[0]: f[4] for f in move.files} if move else {}
        if hit is None or not self._by_hand(folder, at, hit, N_("Aufnahme nicht gelöscht ({error}): {file}")):
            return
        gone, shared = list(again[1]) if again else [], shared_files(folder, recs, [hit])
        which = again[2] if again else {n: _identity(rel_path(folder, n)) for n, own in own_files(hit) if own}
        try:
            for n, own in own_files(hit):
                p = rel_path(folder, n) if own and n not in gone and (not again or which.get(n)) else None      # only inside the folder, only our kinds of files
                if p and os.path.normcase(os.path.abspath(p)) not in shared:                # 1.57.174: another entry has it too
                    try:
                        self._still_there(folder, at)
                        fsops.delete_inside(folder, p, of.get(n) or (which[n] if again else ""))      # 1.33.5 (S2): and no link out of it
                        gone.append(n)
                    except FileNotFoundError:
                        pass
                    except OSError as e:
                        if not self._open_yet(e, "delete", (t, file, meant, place, copied), again, gone, which):
                            self._warn(Told(_("Aufnahme nicht gelöscht ({error}): {file}", error=_why_not(e), file=n), n))
                        return
        finally:
            self._by_hand_done()
            if hit.file in gone:
                self._went.add((at, hit.file, hit.t))
        recs.remove(hit)
        if filekey.place_at(folder) == at:                  # (else the next look there finds the entry without its file)
            save_index(folder, recs)
        self._post("changed", what="delete", t=t, file=hit.file)
        if gone:
            self._post("deleted", files=gone, manual=True)
        self._look_at_space(force=True)
        self._seen_anew(place)
        self.moves.deleted(place, hit.file)

    def _add_clip(self, meta, key, rest=False):
        """The entry of the clip ``key`` (filekey) into the index of its own folder. A key that is not ``seen`` never replaces an
        entry, and ``rest`` (_rest_clip) none at all; it writes nothing through a Clips/ that is a link either."""
        place, name = self._named(key.place), os.path.basename(key.rel)
        beside = self._is_spot(place)
        folder = self._at(place) if not beside or self._awake == place else None
        fields = {k: v for k, v in meta.items() if k in Clip.__dataclass_fields__ and k not in ("file", "size", "adopted", "unread")}

        def later(unsure=False):                            # FSC-0073: for this very file in this folder
            self._later(lambda: self._add_clip(meta, key, rest), (place, f"{CLIPS_DIR}/{name}"),
                        self._note("rest" if rest else "clip", self._placed_best(key), fields), unsure=unsure)

        def not_ours():                                     # done with it – where the folder is known for certain
            if self._unsure(key):
                later(unsure=True)
        if beside and not (self._awake == place and self._at_rest):       # FSC-0133: noted first, and never beside a round
            later()
            if self._at_rest and self.folder_of(place):
                self.others.wake([place], lambda: self.cmds.put(("clip_awake", place)))
            return
        if folder is None or not readable(folder):          # the drive is away: the entry follows once it is back
            later()
            return
        cdir = clips_dir(folder)
        if rest and fsops.is_link(cdir):
            return
        try:
            known = load_clips(cdir, strict=True)
        except OSError as e:                                # locked: the clip is there, its entry follows
            log.info("Clip-Index gesperrt, wird nachgetragen: %s %s", type(e).__name__, e.errno)
            later()
            return
        clips = [c for c in known if c.file != name]
        if self._restored(key) and any(c.file == name and c.t == fields.get("t") for c in known):
            return                                          # it was written right before the program ended
        if rest and len(clips) < len(known):
            not_ours()
            return
        try:
            st = os.stat(os.path.join(cdir, name))
        except OSError:
            if _gone(folder, os.path.join(cdir, name)):
                not_ours()                                  # not in Clips/: not ours to list
            else:
                later()
            return
        if not key.is_file(st) if key.seen else len(clips) < len(known) or self._unsure(key):
            not_ours()                                      # another one has its name now, or it may be another one
            return
        clips.append(Clip(file=name, size=st.st_size, **{"t": st.st_mtime, **fields}))
        try:
            save_clips(cdir, clips)
        except OSError as e:
            log.info("Clip-Index nicht geschrieben, wird nachgetragen: %s %s", type(e).__name__, e.errno)
            later()
            return
        if fields.get("move"):
            self.clip_moves.soon()
        self._post("changed", what="clip", file=name)
        self._seen_anew(place)

    def _delete_clip(self, name, meant=None, place="", ident=None, again=None):
        """``ident``: only that file (fsops.identity), the original of a copy that was deleted. ``again``: as in _open_yet."""
        folder = self.folder_of(place, fresh=True)
        if folder is None:
            self._away(place)
            return
        cdir = clips_dir(folder)
        if os.path.basename(name) != name or name in (CLIPS_INDEX, OLD_CLIPS_INDEX, ""):
            return                                          # only a plain name inside Clips/
        at = filekey.place_at(folder)
        if not self._still_meant(f"{CLIPS_DIR}/{name}", meant, place, again):
            return
        hit = next((c for c in list_clips(cdir, load_index(self.folder() or folder)) if c.file == name), None)
        if hit is None or not name.lower().endswith(CLIP_EXTS):
            return                                          # someone else's file: never
        if not self._by_hand(folder, at, Recording(t=hit.t, file=f"{CLIPS_DIR}/{name}"), N_("Clip nicht gelöscht ({error}): {file}")):
            return
        try:
            self._still_there(folder, at)
            of = self.clip_moves.original(place, name)           # first: without it the clip would come back
            fsops.delete_inside(folder, os.path.join(cdir, name), ident)     # 1.33.5 (S2): Clips/ no link either
        except FileNotFoundError:
            pass
        except OSError as e:
            if not self._open_yet(e, "clip_delete", (name, meant, place, ident), again):
                self._warn(Told(_("Clip nicht gelöscht ({error}): {file}", error=_why_not(e), file=name), name))
            return
        finally:
            self._by_hand_done()
        clips = load_clips(cdir, strict=True)
        if any(c.file == name for c in clips) and filekey.place_at(folder) == at:
            save_clips(cdir, [c for c in clips if c.file != name])
        self.clip_moves.deleted(place, name, of)
        self._post("changed", what="clip_delete", file=name)
        self._look_at_space(force=True)
        self._seen_anew(place)

    def _find_unindexed(self):
        folder = self.folder()
        if folder is None:
            self._post("unindexed", files=[], folder=None)
            return
        # OBS's file of the recording on air is in the folder too: nothing is offered while one of ours runs
        busy = self.active is not None
        files = [] if busy else [f if not root.place or root.place == self.place else (*f, root.place)
                                 for root, _recs, found in self._unlisted() for f in found]
        self._post("unindexed", files=files, folder=folder, busy=busy)

    def _unlisted(self) -> list:
        """FSC-0132: [(Root, its recordings, its videos without an entry)] of every folder that is there."""
        there = [(root, load_index(root.folder, strict=True)) for root in self.roots() if root.folder]
        return [(root, recs, recroots.not_others(unindexed_videos(root.folder, recs), root, there)) for root, recs in there]

    def _adopt(self, names):
        """Only what unindexed_videos still offers now (the user may have waited; a file may have gone or been
        indexed meanwhile): each one an entry without a map – start = file time minus its length (media_duration),
        ``check_file``'s verdict as ``extra["bad"]``, farming when it lies in FARMING_DIR. Files stay as they are.
        ``names``: of the normal folder, or (name, place): each into the index of its own folder."""
        names = [(n, "") if isinstance(n, str) else n for n in names]
        if self.active is not None and self.folder() is not None:
            self._say(_("Während einer Aufnahme wird nichts nachgetragen."), False)
            return
        added, asked, there = [], list(dict.fromkeys(p for _n, p in names)) or [""], self._unlisted()
        for place in asked:
            folder = self.folder_of(place, fresh=True)
            if folder is None:
                self._away(place)
                asked = [p for p in asked if p != place]
                if not asked:                               # that says it all
                    return
                continue
            for root, recs, found in there:
                if root.folder == folder:
                    added += self._adopted(folder, recs, found, [n for n, p in names if p == place], bool(place))
        if added:
            self._look_at_space(force=True)
            self._seen_anew(*asked)
        self._post("changed", what="adopt", n=len(added), files=[r.file for r in added])

    def _seen_anew(self, *places):
        """FSC-0132: something was written there."""
        if any(p and p != self.place for p in places):
            self.others.look()

    def _adopted(self, folder, recs, found, names, farming) -> list:
        """``_adopt`` in one folder, of ``found`` there; ``farming``: it is one for farming rounds."""
        offered = {n: (size, mtime) for n, size, mtime in found}
        starts = {r.t for r in recs}
        added = []
        ffmpeg = ffmpeg_exe()
        for name in names:
            path = rel_path(folder, name) if name in offered else None
            if not path:
                continue
            size, mtime = offered[name]
            bad = check_file(path)
            secs = media_duration(path, ffmpeg) if ffmpeg and bad in (None, "zu klein") else None
            t = round(mtime - secs, 3) if secs and 0 < secs < mtime else mtime
            while t in starts:                 # the start time is the entry's key (table rows, delete, keep)
                t = round(t + 0.001, 3)
            starts.add(t)
            extra = {"adopted": True}
            if bad:
                extra["bad"] = bad
            added.append(Recording(t=t, file=name, end=mtime if mtime > t else t, size=int(size), extra=extra,
                                   farming=farming or name.startswith(FARMING_DIR + "/")))
        if added:
            save_index(folder, recs + added)
        return added

    def _look_at_space(self, force=False):
        """Drive and index for the overview – every SPACE_EVERY s while recording is on."""
        if not force and time.time() - self._space_t < SPACE_EVERY:
            return
        self._space_t = time.time()
        new = space(self.folder()) if self.cfg.on else Space(t=self._space_t)
        new.broken = self.cfg.on and self.drive_broken
        for one in self.others.seen() if new.folder else ():
            if one.space is not None:
                new.add(one.space)
                new.elsewhere += 0 if one.shared else one.space.used
                if one.root.role == recroots.FARMING and one.space.total and not one.shared:
                    new.farming_free = one.space.free
        self.space = new

    def _prune(self, folder, recs, limit, new, at=None):
        """Room for the next one (``prune``), never by the one just filed – ``new``, and the last one when the entry of an
        older one is made up for. Files in use not known: only measured, made up for later (_make_room).
        ``at``: the place (filekey) of ``folder`` that is meant, None = the one it is now."""
        at = filekey.place_at(folder) if at is None else at
        if self._protected is None or self._unsettled(folder, at, self._doing[:1]):       # not by the one that is written just now
            self._no_room[at] = next((r.t for r in recs if r.file == new), None)
            return prune(folder, recs, 0, reserve=0)
        for known in (at, place_of("", "", folder)):        # … or by its path, when its volume could not be told then
            if known == at or self._no_room.get(known) in {r.t for r in recs}:       # (a path may have been another drive's)
                self._no_room.pop(known, None)
        return self._room(folder, recs, limit, at, self._used(folder, {new} | self._filed_last(folder, recs), at))

    def _room(self, folder, recs, limit, at, protect):
        """``prune`` in the normal folder. FSC-0132: with the one for farming rounds on the same drive it shares limit and free space,
        and that one gives first."""
        how, farm = prune, next((one.root.folder for one in self.others.seen() if one.shared and one.root.role == recroots.FARMING), None)
        if farm is not None and recroots.one_drive(folder, farm):          # (awake then, as the other one is)
            free = shutil.disk_usage(folder).free
            taken, freed = self._room_farming(farm, used_bytes(prune(folder, recs, 0, reserve=0)[0]))
            how = functools.partial(prune, free=max(free + freed, shutil.disk_usage(folder).free))     # seen a moment later
            limit = max(1, limit - taken) if limit > 0 else limit                                      # 0 is no limit at all
        return self._clean(how, folder, recs, limit, at, protect)

    def _empty_former(self) -> list:
        """FSC-0132: the places of former folders for farming rounds without a recording, and none on its way there."""
        empty = {x.root.place for x in self.others.seen() if x.root.role == recroots.FORMER and x.empty}
        folder = self.folder() if empty else None
        try:
            return sorted(empty - {m.to for r in load_index(folder, strict=True) if (m := recroots.move_of(r)) is not None}) if folder else []
        except OSError:
            return []                                       # the next look

    def _clean_others(self):
        """FSC-0132: the folder chosen for farming rounds: what is too old, and room – none is recorded into it that would make some. The
        former ones are left alone. Only when its drive is awake (_look_others)."""
        one = next((x for x in self.others.seen() if x.root.role == recroots.FARMING), None)
        folder = self.folder_of(one.root.place, fresh=True) if one is not None else None
        if folder is None or not self.cfg.on:
            return
        done, tried = False, self._at_rest and self._protected is not None
        try:
            if tried:
                self.moves.scan()                           # (what must not go: _held)
                self.moves.sweep(folder)
            if tried and (not self.cfg.farming_days or self._expire_in(folder)):
                done = True
                if not one.shared:                          # else together with the normal one (_room)
                    self._room_farming(folder)
        except OSError as e:
            log.info("Farming-Ordner später aufräumen: %s", type(e).__name__)
        self._others_clean = self._others_clean or not done
        if tried and not done:                              # its index is locked: the drive is not kept awake for that
            self._others_again = time.monotonic() + CLEAN_RETRY_S
        self._seen_anew(one.root.place)

    def _room_farming(self, folder, taken=0) -> tuple:
        """FSC-0132: room in the folder for farming rounds, by its own index. ``taken``: what the normal one on the same drive has of the
        same limit. Returns (bytes its recordings take now, bytes freed); it never stops what the normal folder needs."""
        limit, deleted = int(self.cfg.limit_gb) * 1024 ** 3, []
        try:
            at, recs = filekey.place_at(folder), load_index(folder, strict=True)
            if self._unsettled(folder, at):
                return used_bytes(recs), 0
            left, deleted = self._clean(prune, folder, recs, max(1, limit - taken) if limit > 0 else 0, at,
                                        self._used(folder, self._filed_last(folder, recs), at))
            if len(left) != len(recs):
                self._still_there(folder, at)               # (else the next look finds the entries without files)
                save_index(folder, left)
            return used_bytes(left), used_bytes(recs) - used_bytes(left)
        except OSError as e:
            log.info("Platz im Farming-Ordner später: %s", type(e).__name__)
            return 0, 0
        finally:
            if deleted:
                self._post("deleted", files=deleted)

    def _make_room(self):
        """FSC-0032: once the files in use are known, the room that was not made meanwhile (_prune) – with a full drive no
        round is recorded any more, so none would come to make it. Drive away or index locked: the next idle look."""
        if not self._no_room or self._protected is None or not self.cfg.on:
            return
        folder = self._at(self.place)                       # asked anew: another drive may have its letter by now
        at = filekey.place_at(folder) if folder else ""
        # by its path, if its volume could not be told then
        known = next((p for p in (at, place_of("", "", folder or "")) if p and p in self._no_room), None)
        if known is None or self._unsettled(folder, at):
            return
        start, deleted = self._no_room.pop(known), []
        try:
            recs = load_index(folder, strict=True)
            new = {r.file for r in recs if r.t == start}
            if known != at and not new:                     # another drive has that path now
                return
            new |= self._filed_last(folder, recs)           # it may have another name by now
            left, deleted = self._room(folder, recs, int(self.cfg.limit_gb) * 1024 ** 3, at, self._used(folder, new, at))
            if len(left) != len(recs):
                self._still_there(folder, at)
                save_index(folder, left)
        except OSError as e:
            log.info("Platz schaffen später: %s", type(e).__name__)
            self._no_room[known] = start
        finally:
            if deleted:
                self._post("deleted", files=deleted)
                self._look_at_space(force=True)

    def _expire_farming(self, force=False):
        """1.8.23: once an hour (and after each saved round) the farming recordings older than ``farming_days``
        go – index entries and their files, nothing else."""
        if self._protected is None or not self.cfg.on or not self.cfg.farming_days or (not force and time.time() - self._farming_t < FARMING_CHECK_S):
            return
        checked, self._farming_t = self._farming_t, time.time()
        folder = self._at(self.place)                       # as in _make_room
        if folder is not None and not self._expire_in(folder):
            self._farming_t = checked                       # the next idle look

    def _expire_in(self, folder) -> bool:
        """… those of ``folder``. False: not now."""
        at = filekey.place_at(folder)
        if self._unsettled(folder, at):
            return False
        recs = load_index(folder, strict=True)
        before = [r for r in recs if adopted(r)]
        left, deleted = self._clean(prune_farming, folder, recs, int(self.cfg.farming_days), at, self._used(folder, self._held(folder, at), at))
        if (len(left) != len(recs) or before != [r for r in recs if adopted(r)]) and filekey.place_at(folder) == at:
            # (else the next look finds the entries without files)
            save_index(folder, left)
        if deleted:
            self._post("deleted", files=deleted, farming=True, days=int(self.cfg.farming_days))
            self._look_at_space(force=True)
        return True

    def _settle_parts(self):
        """Every PARTS_CHECK_S: a clip the editor was writing when the program ended gets its name (settle_parts)."""
        if time.time() - self._parts_t < PARTS_CHECK_S:
            return
        self._parts_t = time.time()
        self._settle_in(self.folder())

    def _settle_there(self):
        """FSC-0133: … in the other folders for clips, right after their drives were asked."""
        for one in self.others.fresh() if self._at_rest else ():          # the others may sleep
            self._settle_in(one.root.folder)

    def _settle_in(self, folder):
        try:
            at = filekey.place_at(folder) if folder else ""
            given = [(n, filekey.of(folder, f"{CLIPS_DIR}/{n}", at)) for n in settle_parts(folder, of=self.folder())] if folder else []
            for name, key in given:
                log.info("Clip nach dem Programmende fertig geworden")
                self._post("changed", what="clip", file=name)
                self._rest_clip(name, key)
        except Exception:                              # never let the thread die (the idle look catches ObsError only)
            log.exception("Clips nach dem Programmende")

    def _rest_clip(self, name, key):
        """FSC-0087: a clip finished after the program had ended gets an entry too – what its name says of it (adopt_clip), nothing
        of its sound or its length. Its round is in the index of the recordings: while that cannot be read, the entry waits."""
        place = self._named(key.place)
        folder = self.folder() if self._is_spot(place) else self._at(place)
        try:
            recs = load_index(folder, strict=True) if folder is not None else []
            if folder is None or not readable(folder):
                raise OSError("the drive is away")
        except OSError as e:
            log.info("Clip nach dem Programmende wird nachgetragen: %s", type(e).__name__)
            self._later(lambda: self._rest_clip(name, key), (place, key.rel), self._note("rest", self._placed_best(key), {}))
            return
        c, alone = adopt_clip(name, recs), adopt_clip(name, [])
        if c is None:
            return
        if alone is not None and alone.kind == "instant":           # also when it begins like the name of a round
            c.kind = "instant"
        self._add_clip({k: getattr(c, k) for k in ("kind", "source", "map_id", "label", "role", "killer", "farming")}, key,
                       rest=True)

    def folder(self) -> str | None:
        """The recordings folder now (find_folder). 1.22.4 (audit, prompt.md): on Windows find_folder asks all 26
        drive letters for their volume – the recordings page asked twice per render, the recorder thread on each
        of its steps. The answer is kept FOLDER_TTL_S for the same settings; a kept folder that is gone (drive
        unplugged, letter changed) is looked up again at once. 1.23.1 (review): a missing drive is not kept – a
        round right after plugging it in must record (it was None for up to FOLDER_TTL_S). Called from the GUI and
        the recorder thread: the cache is one tuple, replaced whole."""
        key = (self.cfg.volume, self.cfg.rel, self.cfg.folder)
        now = time.monotonic()
        hit = self._folder_hit
        if hit is not None and hit[0] == key and now - hit[1] < FOLDER_TTL_S and readable(hit[2]):
            return hit[2]
        path = find_folder(*key)
        self.drive_broken = path is not None and not readable(path)
        if self.drive_broken:
            path = None
        self._folder_hit = (key, now, path) if path else None
        if path:
            self._volumes[place_of("", "", path)] = place_of(*key)
        return path

    def _test(self, number=None):
        c = self._client()
        try:
            ver = c.request("GetVersion")
            rec = c.request("GetRecordStatus")
            keeps = not by_itself(self) and BUFFER in self._source.can      # else OBS's buffer is not used
            try:
                buf = self._buffer_state(c) if keeps else False
            except ObsError:
                buf = False
        finally:
            c.close()
        folder = self.folder()
        bits = [_("OBS {version} verbunden", version=ver.get("obsVersion", "?"))]
        bits.append(_("nimmt gerade auf") if rec.get("outputActive") else _("bereit"))
        if buf is None and (self.cfg.pre or self.cfg.instant):
            bits.append(_("Wiederholungspuffer in OBS nicht aktiviert (Einstellungen → Ausgabe → Wiederholungspuffer)"))
        elif self.cfg.pre and keeps:
            bits.append(_("Wiederholungspuffer läuft") if buf else _("Wiederholungspuffer aus (kein Vorlauf)"))
        bits.append(_("Ordner: {folder}", folder=folder) if folder else _("Ordner/Laufwerk nicht gefunden"))
        self._say(" · ".join(bits), bool(folder))
        if folder:                                # 1.57.173: this test went well – not just any good news in the status
            self._post("tested", number=number)

    # (named _begin/_finish: threading.Thread has its own _stop(), which join() calls on Python 3.12 – a method
    # of ours with that name broke join with "missing argument meta")
    def _stop_later(self, meta):
        """The round ended: keep recording for the tail (result screen), then stop. 1.15: a recording started by
        hand runs on (it is the user's to stop); the round's marks and name stay in it."""
        if self.active is None:
            self._tell_missed()                         # 1.57.175
            return
        if self.active.get("manual"):
            return
        if self.cfg.tail_s <= 0:
            self._finish(meta)
        else:
            self._pending = (meta, time.time() + float(self.cfg.tail_s))

    def _due(self):
        if self._pending is not None and time.time() >= self._pending[1]:
            meta, self._pending = self._pending[0], None
            self._finish(meta)

    def _flush(self):
        """A recording still running (or in its tail) ends now."""
        if self._pending is not None:
            meta, self._pending = self._pending[0], None
            self._finish(meta)
        elif self.active is not None:
            self._finish({})

    ONCE = ("_obs_started", "_obs_late", "_obs_tell", "_own_stay")

    def _rest(self, dbd: bool):
        """FSC-0081: to OBS it is as at the end of DBD. ``dbd``: it runs on – then the next _game_changed is no new start of it.
        But a buffer of ours that ran and was only ended by this may be started once more; one that did not start never is."""
        kept = self._rested or {}
        ran = self._buffer_ours and not by_itself(self) and (not self._buffer_check or self._buffer_runs())
        if self._game:
            kept = {name: getattr(self, name) for name in self.ONCE}
            kept.update(_obs_tried=self._obs_tried if by_itself(self) else self._buffer_tried, _hinted=set(self._hinted))
        try:
            if self._game:
                self._game_changed(False)
                if ran and not self._buffer_ours:
                    kept["_obs_tried"] = False
        finally:
            self._rested = kept if dbd else None

    def _buffer_runs(self) -> bool:
        """OBS says that the buffer runs. Test round 2.0: "Minimal" a few seconds after its start, before the look that would have
        seen it (_recheck) – it counted as one that did not start, and F8 was gone until the next DBD start."""
        try:
            c = self._source.open()
            try:
                return self._source.buffer(c) is True
            finally:
                c.close()
        except ObsError as e:
            log.info("OBS: Wiederholungspuffer nicht geprüft (%s)", e)
            return False

    def _game_changed(self, on: bool):
        self._game = on
        kept, self._rested = self._rested, None
        self._ready = False
        self._overlay_item = self._overlay_placed = self._picture_scene = None
        self._buffer_tried = self._buffer_check = self._obs_tried = self._fresh = False
        self._obs_started = self._obs_late = self._obs_tell = False
        self._own_stay, self._own_held, self._buffer_over = on and self.active is not None and not by_itself(self), 0, False
        self._no_window = 0.0
        self._hinted.clear()
        if on and kept:                                 # it rested, and DBD is the one of before
            for name, value in kept.items():
                setattr(self, name, value)
            self._buffer_tried, self._fresh = self._obs_tried and not by_itself(self), True
        if not on:
            try:
                self._flush()                           # DBD closed: the round is over
            except ObsError as e:                       # 1.55.1: kept and retried (_finish) – our buffer still stops
                self._say(cause_of(e), False, err=True)
            self._tell_missed()
            self._stop_buffer()
            if self._while_game and self.status == self._while_game and (by_itself(self) or self._changed):
                self._say("", True)                     # FSC-0099: "ready" and its like are not true any more
            self._while_game, self._changed = "", False
            self._own_plain()
            self._own_ended, self._own_next = True, 0.0
            return
        if (self.own.state.wanted or self.own.state.half) and not by_itself(self):
            self._own_rules(obsown.OUT, self._plain or self.cfg)      # until _own_enter saw where OBS is
        self._next_check = time.time() + RECHECK_S
        self._setup(quiet=False)

    def _recheck(self):
        """1.8.41: while DBD runs, every RECHECK_S – OBS opened after DBD (before: "OBS läuft nicht" once, then no
        replay buffer and no sources until DBD restarted), recordings switched on mid-game, OBS restarted (its
        replay buffer stopped). A silent retry: the warning came once already."""
        if not self._game or not self.cfg.on or time.time() < self._next_check or self._trial is not None and not self._trial.late:
            return
        if self._trial is not None:                     # OBS did not answer for it: before anything else is asked of OBS
            self._trial_end()
        now = time.time()
        self._next_check = now + (OBS_START_POLL_S if now < self._obs_wait and not self._ready else RECHECK_S)
        if not self._ready:
            self._setup(quiet=True)
            return
        if self.folder() is None:                       # 1.57.175: the drive dropped out while DBD runs
            self._ready = False                         # set up again, quietly, once it answers
            self._look_at_space(force=True)
            self._warn(self._no_drive(), front=self.active is None)
            return
        buffer = self._wants_buffer()
        overlay = self._overlay_wanted() and self._overlay_item is not None and self._overlay_box is not None
        picture = self.cfg.window and self._picture_scene is not None and self.active is None
        if not (buffer or overlay or picture):
            return
        try:
            c = self._source.open()
        except ObsError:
            self._ready = False                         # OBS closed: set up again once it is back (a new OBS
            self._buffer_tried = self._buffer_check = False   # gets one start of its own)
            self._buffer_ours = self._buffer_ours and by_itself(self)      # 1.57.174: … and a buffer in it is not the one we started
            return
        try:
            if picture:                                 # FSC-0112: before the overlay, which follows it
                try:
                    self._look_at_picture(c)
                except ObsError as e:
                    log.info("OBS: Bildquelle nicht geprüft (%s)", e)
            if overlay:                                 # 1.8.89: the user may have moved or resized the window
                try:                                    # item in OBS – our picture follows it
                    self._place_overlay(c)
                except ObsError as e:
                    log.info("OBS: Overlay nicht nachgeführt (%s)", e)
            if not buffer:
                return
            state = self._buffer_state(c)
            if state:
                self._buffer_check = False
            elif state is False and self._buffer_check:
                # 1.8.42 (user's screenshot: OBS "Starten des Replaypuffers fehlgeschlagen"): our start did not take –
                # OBS shows a dialog for every failed start, so no second one; the user hears it once, here
                self._buffer_check = self._buffer_ours = False
                self._tell_seconds_off() if by_itself(self) else self._warn(BUFFER_FAILED())
            elif state is False:
                if self._buffer_ours and by_itself(self):
                    self._tell_seconds_off()
                self._buffer_ours = False               # FSC-0099: ours ended – one that runs later is the user's
                self._start_buffer(c)
        except ObsError as e:
            log.info("OBS: Wiederholungspuffer nicht geprüft (%s)", e)
        finally:
            c.close()

    def _tell_seconds_off(self):
        """FSC-0099: Fog Scout could not keep the seconds before a recording: why, and what that means."""
        why = getattr(self._source, "gave_up", "")
        self._warn(" ".join(filter(None, (cause_of(Refused(why)), SECONDS_OFF()))))
        self._while_game = self.status

    def _launch_obs(self) -> bool:
        """1.8.47: OBS not reachable when DBD starts – start it (once per DBD start, never next to an open OBS) and
        look for it every OBS_START_POLL_S. True = started now (no warning yet)."""
        self._obs_open = False
        if not self.cfg.obs_start or self._obs_started:
            return False
        try:
            if obs_window_open(_top_windows()):
                self._obs_open = True                   # OBS runs, only its WebSocket server is off/elsewhere
                return False
        except Exception:
            log.debug("OBS-Fenster nicht geprüft", exc_info=True)
            return False
        self._obs_started = True
        if launch.elevated():
            # red-team audit RS-003: started from here OBS would run with Fog Scout's administrator rights and load
            # the scripts and plugins of the user's OBS profile (%APPDATA%, any program of the user may write it)
            self._obs_late = True                       # nothing was started: no "started but not reachable" later
            self._warn(OBS_ELEVATED())
            return False
        exe = obs_exe()
        if exe is None:
            self._warn(_("OBS nicht gefunden – bitte OBS selbst starten (gesucht unter Programme\\obs-studio)."))
            return False
        try:
            self.open_obs(exe, dbd=True)
        except OSError as e:
            self._warn(_("OBS konnte nicht gestartet werden: {error}", error=e))
            return False
        self._obs_tell = True
        self._obs_wait = time.time() + OBS_START_WAIT_S
        self._next_check = time.time() + OBS_START_POLL_S
        self._say(_("OBS wird gestartet …"), True)
        log.info("OBS gestartet: %s", exe)
        return True

    def open_obs(self, exe: str, first: bool = False, dbd: bool = False):
        """FSC-0100: both ways to an open OBS come here – the click on "OBS einrichten" and DBD's start (``dbd``), from two threads: where
        one of them just started it and it has no window yet, the other does not. ``first``: it never ran, and what it asks then has to
        be seen."""
        with self._open_lock:
            now = time.monotonic()
            if self._obs_opened:
                when, by_dbd, process = self._obs_opened
                runs = getattr(process, "poll", None)       # a slow start: no window yet, but it is there
                if now - when < OBS_OPENING_S and not (dbd and by_dbd) or runs is not None and runs() is None:
                    return
            self._obs_opened = now, dbd, self.start_obs(exe, ()) if first else self.start_obs(exe)

    @staticmethod
    def _start_obs_process(exe: str, args=OBS_ARGS):
        """OBS in its own folder (it finds its data there), minimised to the tray, detached from this program."""
        if launch.elevated():                           # red-team audit RS-003: never with our administrator token
            raise PermissionError(OBS_ELEVATED())
        flags = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        # 1.33.3: never with the packaged program's DLL search and PATH – OBS loaded _internal\msvcp140.dll and held it
        return launch.start_program([exe, *args], cwd=os.path.dirname(exe), creationflags=flags)

    def _start_buffer(self, c: ObsClient):
        """StartReplayBuffer at most once per DBD start and OBS session (1.8.42): when OBS cannot start the output
        (encoder, driver), every request opens an error dialog in OBS – 1.8.41 asked again every RECHECK_S."""
        if self._buffer_tried:
            return
        if self._loud(c):                               # OBS may have come into ours since it was set up (the user went there)
            self._next_check = time.time() + OBS_START_POLL_S
            return
        self._buffer_tried = self._buffer_check = True
        self._source.start_buffer(c)
        self._buffer_ours = True

    def _setup(self, quiet: bool):
        """DBD runs: check drive and OBS, set the audio sources, our window capture (1.8.41) and the replay buffer.
        ``quiet``: a retry – no second warning."""
        if not self.cfg.on:
            return
        folder = self.folder()
        if folder is None:
            if not quiet:
                self._warn(self._no_drive(), front=True)
            return
        if not quiet and self._full(folder):
            self._warn(_("Aufnahme-Laufwerk fast voll – die Runden werden nicht aufgenommen."), front=True)
        fresh, self._fresh = self._fresh, False
        quiet = quiet and not fresh
        if by_itself(self):
            self._setup_own(quiet)
            return
        try:
            c = self._client()
        except ObsError as e:
            if fresh:
                self._buffer_tried = False              # as in _recheck: the next OBS gets one start of its own
            if self._launch_obs():
                return
            if self._obs_open and not quiet:
                self._warn(_("OBS ist offen, aber nicht erreichbar – in OBS unter Werkzeuge → "
                             "WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})",
                             error=e), err=True)
            elif self._obs_started and not self._obs_late and time.time() >= self._obs_wait:
                self._obs_late = True
                self._warn(_("OBS wurde gestartet, ist aber nicht erreichbar – in OBS unter Werkzeuge → "
                             "WebSocket-Servereinstellungen den Server aktivieren und Port/Passwort prüfen. ({error})",
                             error=e), err=True)
            elif not quiet and not self._obs_started:
                self._warn(_("OBS läuft nicht – die Runden werden nicht aufgenommen. ({error})", error=e), err=True)
            return
        try:
            own = self._own_enter(c)
        except ObsError as e:                           # it is not that far yet, or gone again: once more soon
            log.info("OBS: eigenes Profil nicht geprüft (%s)", e)
            self._next_check = time.time() + OBS_START_POLL_S
            c.close()
            return
        loud = self._hush(c) if self._own_where == obsown.IN else ""
        if loud:                                        # neither the seconds before nor a round: they would have what is switched off
            c.close()
            self._stop_buffer()
            self._next_check = time.time() + OBS_START_POLL_S
            text = loud if self.active is not None else _("Aufnahme nicht möglich: {why}", why=loud)
            if not quiet:
                self._warn(text, err=True)
            elif self.status != ObsClient.clean(text, 1000):
                self._say(text, False, err=True)
            self._while_game = self.status
            return
        self._ready = True
        try:
            if not self.cfg.audio:
                self._routed, self._split, self._steady = None, False, None      # the user's own: nothing is known
            sound = self._audio(c) if self.cfg.audio else ""     # 1.8.7: a sound problem must stay in the status
            if self._own_where == obsown.OUT:                     # FSC-0100: not even hidden is anything there
                self._overlay_item = self._picture_scene = None
                picture = ""
            else:
                picture = self._video(c)                          # 1.8.41
                picture = " ".join(t for t in (picture, self._overlay_video(c)) if t)   # 1.8.89
            sound = " ".join(t for t in (own, sound, picture) if t)
            if self._wants_buffer():
                try:
                    state = self._buffer_state(c)
                    if state is None:                   # 1.8.32: not enabled in OBS – say how, once per start
                        sound = " ".join(t for t in (sound, BUFFER_HINT()) if t)
                    elif not state:
                        if (fresh or self._own_where == obsown.IN) and self._buffer_tried:     # OBS was asked once since DBD started
                            sound = " ".join(t for t in (sound, SECONDS_OFF()) if t)
                        self._start_buffer(c)
                except ObsError as e:
                    log.info("OBS: Wiederholungspuffer nicht gestartet (%s)", e)
            if sound:
                self._say(_("OBS bereit – Runden werden aufgenommen. {problem}", problem=sound), False)
            else:
                self._say(_("OBS bereit – Runden werden aufgenommen"), True)
            self._while_game = self.status
            if self._obs_tell:                                    # not before: only now it is known which profile it is in
                self._obs_tell = False
                self._post("opened", ours=self._own_where == obsown.IN, problem=own)
        finally:
            c.close()

    # ---- FSC-0100: our own profile and scene collection (obsown)
    def _own_say(self, what: str):
        if what:
            self._post("obs_own", what=what, wanted=self.own.state.wanted)

    def _own_rules(self, where: str, cfg):
        """What counts of the user's settings ``cfg``. IN ours the picture is always our window capture, the
        sources of sound are ours, and the user's scenes are not there; what is heard stays the user's choice. OUT of it, although
        the user chose ours: nothing is set up."""
        self._own_where, self._plain = where, cfg if where else None
        self.cfg = {obsown.IN: lambda: replace(cfg, window=True, audio=True, scenes=False),
                    obsown.OUT: lambda: replace(cfg, window=False, audio=False, overlay=False, scenes=False)}.get(where, lambda: cfg)()

    def _own_plain(self):
        """The user's settings count as they are."""
        self._own_rules("", self._plain or self.cfg)

    def _own_left(self):
        """OBS is in the user's set-up again: that counts from now on, and what was known of ours is no more."""
        self._own_plain()
        self._overlay_item = self._overlay_placed = self._picture_scene = None
        self._routed, self._split, self._own_sound, self._steady = None, False, {}, None

    def _own_first(self, c, more: dict):
        """Our window capture into our new collection: with ``more`` in its settings it is known again as ours (Own._marked)."""
        cur = c.request("GetCurrentProgramScene")
        scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
        made = c.request("CreateInput", {"sceneName": scene, "inputName": WINDOW_SOURCE, "inputKind": WINDOW_KIND, "sceneItemEnabled": True,
                                         "inputSettings": dict(WINDOW_SETTINGS, **more)})
        self._fit(c, scene, made.get("sceneItemId"))

    def _own_size(self, screen: bool) -> tuple:
        """FSC-0127: _picture_size once it stays the same: DBD's window may be smaller for a moment when it opens, and what our canvas gets
        now it keeps until the game is started again. No wait for one that fills a screen or has the size our canvas has."""
        from . import capture
        size = _picture_size(screen)
        for _n in range(SIZE_TRIES):
            if min(size) <= 0 or size == self.own.state.canvas or size in [(w, h) for _x, _y, w, h in capture.monitors()] \
                    or self._leaving.wait(SIZE_S):
                break
            before, size = size, _picture_size(screen)
            if size == before:
                break
        return size

    def _own_fitted(self, c, old: tuple):
        """FSC-0127: our canvas was ``old`` until now: our window capture fills it again, unless the user placed it otherwise."""
        try:
            cur = c.request("GetCurrentProgramScene")
            scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
            for i in c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", []):
                if i.get("sourceName") == WINDOW_SOURCE and obsoverlay.fitted_to(i, *old):
                    self._fit(c, scene, i.get("sceneItemId"))
        except ObsError as e:
            if e.code is None:
                raise
            log.info("OBS: Bildquelle nicht neu eingepasst (%s)", e)       # _refit says it when the picture does not fill

    @staticmethod
    def _sound_of_ours(c) -> dict:
        """FSC-0127: our microphone and PC sound, {key: [names]} – known by the mark in their settings: the user may have renamed them."""
        found = {}
        for i in c.request("GetInputList").get("inputs", []):
            key = next((k for k, (_theirs, _name, kind) in OWN_SOUND.items() if kind == str(i.get("inputKind") or "")), None)
            if key and (c.request("GetInputSettings", {"inputName": i.get("inputName")}).get("inputSettings") or {}).get(obsown.KEY) == key:
                found.setdefault(key, []).append(i.get("inputName"))
        return found

    def _own_sound_off(self, ours: dict, special) -> list:
        """FSC-0127: which of ``ours`` (_sound_of_ours) have to be muted: switched off, or OBS has its own."""
        return [name for key, names in ours.items() for name in names
                if not getattr(self.cfg, "audio_" + key) or any(special.get(k) for k in OWN_SOUND[key][0])]

    def _own_sound_on(self, c, key: str, ours: dict, scene: str) -> str:
        """FSC-0127, in our collection only: our microphone or PC sound (``key``) is there and heard; its name. A new one is made hidden,
        which OBS does not record, muted, and put on its tracks; only then it is let in. "" = the user has one there."""
        _theirs, name, kind = OWN_SOUND[key]
        fresh = key not in ours
        if not fresh:
            name = ours[key][0]
        else:
            if any(str(i.get("inputKind") or "") == kind for i in c.request("GetInputList").get("inputs", [])):
                return ""
            c.request("CreateInput", {"sceneName": scene, "inputName": name, "inputKind": kind, "sceneItemEnabled": False,
                                      "inputSettings": {"device_id": "default", obsown.KEY: key}})
            log.info("OBS: %s", _("Tonquelle angelegt: {name}", name=name))
        items = [i for i in c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", []) if i.get("sourceName") == name]
        if fresh or not any(i.get("sceneItemEnabled", True) for i in items):    # also one whose making broke off
            fresh = True
            c.request("SetInputMute", {"inputName": name, "inputMuted": True})
        if fresh or self.cfg.tracks:                        # before it is heard, whatever became of them meanwhile
            c.request("SetInputAudioTracks", {"inputName": name, "inputAudioTracks": track_flags(SOURCE_TRACKS[key])})
        if fresh:
            self._in_scene(c, scene, name)
        c.request("SetInputMute", {"inputName": name, "inputMuted": False})
        return name

    def _hush(self, c) -> str:
        """In our own profile: what the user switched off is muted, and OBS said so of every one – before it keeps or records anything.
        Returns what to tell when it did not, else ""."""
        try:
            names = {i.get("inputName") for i in c.request("GetInputList").get("inputs", [])}
            special = c.request("GetSpecialInputs")
            off = [AUDIO_APPS[k][0] for k in ("dbd", "discord") if not getattr(self.cfg, "audio_" + k) and AUDIO_APPS[k][0] in names]
            off += [name for key, name in special.items() if name
                    and not (self.cfg.audio_mic if key.startswith("mic") else self.cfg.audio_desktop)]
            off += self._own_sound_off(self._sound_of_ours(c), special)
            for name in off:
                c.request("SetInputMute", {"inputName": name, "inputMuted": True})
        except ObsError as e:
            log.info("OBS: Ton nicht stummgeschaltet (%s)", e)
            return _("Ton in OBS nicht eingestellt: {error}", error=e)
        return ""

    def _loud(self, c) -> str:
        """A recording is about to begin. Not "": why not now – OBS is in ours, and something that is switched off may still be heard."""
        why = self._hush(c) if not by_itself(self) and self.own.inside(c) else ""
        if why:
            self._say(_("Aufnahme nicht möglich: {why}", why=why), False, err=True)
        return why

    def _look_first(self, c):
        """Before every change of a source or a scene, whoever asks for it: not in the user's own ones while ours is chosen."""
        if self.own.hands_off(c) or self._own_hold.is_set():
            raise ObsError(obsown.text(obsown.OUTSIDE), obsown.ELSEWHERE)

    def _own_enter(self, c) -> str:
        """DBD runs: OBS into our set-up when there is one and nobody else needs OBS – under a recording it is only looked where it is.
        Returns a problem for the status line, else ""."""
        cfg = self._plain or self.cfg
        move = self.active is None and not self._own_stay
        try:
            where, told = self.own.enter(c, cfg.clip_s, move)
        except ObsError:
            if self._own_where and not (self.own.state.wanted or self.own.state.half):
                self._own_left()                        # OBS went back, and only then the connection broke
            raise
        if self._own_where == obsown.IN != where:
            self._own_left()
        self._own_stay = self._own_stay or move and told == obsown.BUSY
        self._own_rules(where, cfg)
        self._own_say(self.own.words() if where == obsown.IN else told)
        return obsown.text(told) + (" " + _(obsown.AS_IT_IS) if where == obsown.OUT else "")

    def _own_due(self):
        """OBS goes back after DBD, and what broke off half way is ended – as soon as OBS is there and free. It is asked only when
        its window is open; in between nothing is waited for."""
        s = self.own.state
        left = s.place == "in" and not self._game and (not s.only or self._own_ended)
        if not (s.half or left) or self.active is not None or time.time() < self._own_next:
            return
        self._own_ended = False
        try:
            if not obs_window_open(_top_windows()):
                return
        except Exception:
            log.debug("OBS-Fenster nicht geprüft", exc_info=True)
        self._own_next = time.time() + OWN_AGAIN_S
        try:
            c = self._client()
        except ObsError:
            return
        self.own.within = OWN_SHORT_S if by_itself(self) else None      # cut short, it stays half done, and the next try looks where OBS is
        try:
            told = self.own.settle(c) or (self.own.words() if s.half else self.own.leave(c))
            held = told == obsown.BUSY and (by_itself(self) or not self._buffer_ours) and self.obs.buffer(c)
        except ObsError as e:
            log.info("OBS: eigenes Profil: später noch einmal (%s)", e)
            return
        finally:
            self.own.within = None
            c.close()
        if self.own.state.half or told == obsown.BUSY:
            self._own_ended = s.only
            self._own_held = self._own_held + 1 if held else 0
            if self._own_held == 2:                     # not at the first look: one that was just stopped takes a moment
                self._own_say(obsown.HELD)
            return
        self._own_held = 0
        if told in ("", obsown.READY, obsown.OUTSIDE) and not by_itself(self):
            self._buffer_ours = self._buffer_over = False       # OBS moved, so none ran: one that runs later is the user's
        if told not in (obsown.STAYS, obsown.GONE) and not (self._game and self.own.state.wanted):
            self._own_left()
        self._own_say(told or obsown.BACK)
        self._ready, self._next_check = False, 0.0      # while DBD runs: set up again where OBS is now

    def _own_want(self, on: bool):
        """From the click on, not only once OBS has answered, nothing is set up in the user's own scenes. ``on`` False: it was cancelled,
        or OBS was not reached. Nothing was done in there, so what counted before the click counts again."""
        if on:
            if by_itself(self):                         # _own_make says why there is none
                self._own_hold.clear()
                return
            self._own_was = self.own.state.wanted
        elif self._own_was is None:
            return
        self.own.want(on or self._own_was)
        self._own_hold.clear()                          # from here on the choice itself says it
        s = self.own.state
        if self._game and self._own_where != obsown.IN and not by_itself(self):
            self._own_rules(obsown.OUT if s.wanted or s.half else "", self._plain or self.cfg)
            if not on:
                self._ready, self._next_check = False, 0.0
        if not on:
            self._own_was = None
            self._post("obs_own", what=self.own.words(), wanted=s.wanted)

    def _own_make(self):
        if by_itself(self):
            self._own_want(False)
            self._own_say(obsown.OTHER)
            return
        was, self._own_was = self.own.state.wanted if self._own_was is None else self._own_was, None
        self._own_stay = False
        self.own.want()
        self._own_hold.clear()
        asked = self.own.state
        if self.active is not None:
            self._own_moved(obsown.BUSY)
            return
        told = obsown.FAILED                            # whatever happens: the page hears that it is over
        try:
            c = self._client()
            try:
                from .sysinfo import card_names
                told = self.own.make(c, (self._plain or self.cfg).clip_s, card_names(), OWN_SOURCES)
            finally:
                c.close()
        except ObsError as e:
            log.info("OBS: eigenes Profil nicht eingerichtet (%s)", e)
            if self.own.state == asked:                 # every change in OBS is noted before it is asked for: there was none
                self.own.want(was)                      # as in _own_want
            told = obsown.LATER if self.own.state.half else obsown.AWAY
        finally:
            self._own_moved(told)

    def _own_back(self):
        if not self.own.want_back():
            self._own_say(obsown.DISK)
            return
        self._own_was = None                            # the click before this one does not count any more
        told = obsown.LATER
        if self.active is None:
            try:
                c = self._client()
                try:
                    told = self.own.back(c)
                finally:
                    c.close()
            except ObsError as e:
                log.info("OBS: eigenes Profil: später zurück (%s)", e)
        self._own_moved(told)

    def _own_moved(self, told):
        if not self._game or told == obsown.BACK:       # else _own_enter says what counts, in a moment
            self._own_left()
        self._own_next = self._slow_t = self._next_check = 0.0
        self._ready = False
        self._own_say(told)

    # ---- FSC-0100: the trial recording (obstrial)
    def _trial_said(self, what: str, **more):
        log.info("OBS: Probeaufnahme: %s", what)
        self._post("obs_trial", what=what, **more)

    def _trial_before(self, cmd, arg) -> bool:
        """A command that changes what OBS records, or with what, ends a running trial first. A recording takes it over: True, and there
        is nothing more to do."""
        if self._trial is None:
            return False
        if cmd == "rec_start" or cmd == "start" and self.cfg.on or cmd == "early" and self.cfg.on and self.cfg.early:
            return not self._leaving.is_set() and self._trial_over(cmd, arg)
        if self._trial.late:                            # it is asked by itself (_trial_due), with what it began with
            return False
        if (cmd in ("use", "audio", "own_want", "own_make", "own_back", "quality") or cmd == "game" and arg != self._game
                or cmd == "rest" and self._game or cmd == "config" and arg != (self._plain or self.cfg)):
            self._trial_end(obstrial.CUT)
        return False

    def _trial_after(self, cmd):
        """A round or a recording began and did not take it over (recording is off, no room …): it is over all the same. Its time may
        be up as well: commands come one after the other."""
        t = self._trial
        if t is not None and cmd in ("start", "early", "rec_start") and not (t.late and not self._trial_here(t)):
            self._trial_end(obstrial.ROUND)
        self._trial_due()

    def _trial_here(self, t) -> bool:
        """What records now is asked where ``t`` began. By the port: a password that was put right leads to the same OBS."""
        return t.source is self._source and t.login[0] == self.cfg.port

    def _trial_client(self, t):
        """A connection to the OBS ``t`` began in, whatever was chosen meanwhile."""
        if self._trial_here(t):
            return self._client()
        c = ObsClient(*t.login).connect()
        c.look = self._look_first
        return c

    def _trial_start(self, known=()):
        if self._trial is not None and self._trial.late:
            self._trial_end()                           # the click asks an OBS that did not answer at once
            if self._trial is not None:                 # … and it still does not: the page waits for a word
                self._trial_said(self._trial.slow or obstrial.LOST)
        if self._trial is not None or self._judged is not None:
            return
        said, more = obstrial.FAILED, {}
        try:
            said, more = self._trial_try(known)
        except ObsError as e:
            log.info("OBS: Probeaufnahme nicht begonnen (%s)", e)
            said = obstrial.why(e)
        finally:
            self._trial_said(said, **more)

    def _voices(self, c, inside: bool) -> list:
        """The names of the sources that may hold a voice which is switched off here and that nothing mutes: the user's own ones, wherever
        they put them – ``inside``: into ours –, and OBS's own ones where the sound is left to them, or is switched on (the desktop's holds
        Discord too). Whether they are muted is not asked."""
        off_mic, off_discord = not self.cfg.audio_mic, not self.cfg.audio_discord
        if not (off_mic or off_discord):
            return []
        special, found, ours = c.request("GetSpecialInputs"), [], set(OWN_SOURCES)
        ours -= {name for _special, name, _kind in OWN_SOUND.values()}
        if inside:                                      # these are muted with their switch; the PC sound that is switched on has Discord in it
            marked = self._sound_of_ours(c)
            ours |= set(marked.get("mic", ())) | set(() if self.cfg.audio_desktop else marked.get("desktop", ()))
        if inside or self.cfg.audio:                    # muted by us (_hush, _audio)
            ours |= {name for key, name in special.items() if key.startswith("mic") or not self.cfg.audio_desktop}
        inputs = c.request("GetInputList").get("inputs", [])
        if inside and self.cfg.audio_desktop and off_discord and not any(str(i.get("inputKind") or "") == DESKTOP_KIND for i in inputs):
            found.append(OWN_SOUND["desktop"][1])         # not there yet: it is made right before the recording (_audio)
        for i in inputs:
            name, kind = i.get("inputName"), str(i.get("inputKind") or "")
            if not name or name in ours:
                continue
            if kind.startswith(MIC_KIND):
                voice = off_mic
            elif kind == DESKTOP_KIND:
                voice = off_discord
            else:
                voice = off_discord and kind.startswith(AUDIO_KIND) and "discord" in str(
                    (c.request("GetInputSettings", {"inputName": name}).get("inputSettings") or {}).get("window") or "").lower()
            if voice:
                found.append(name)
        return sorted(found)

    def _trial_try(self, known=()) -> tuple:
        """Everything that has to be in order before, and the start: (the word, what its text needs)."""
        if by_itself(self):
            return obstrial.OTHER, {}
        if self.active is not None:
            return obstrial.OURS, {}
        folder = self.folder()
        if folder is None:
            return obstrial.NO_FOLDER, {}
        if self._full(folder):
            return obstrial.FULL, {}
        if not obstrial.writable(folder):
            return obstrial.READ_ONLY, {}
        c = self._client()
        try:
            busy = obstrial.runs(c)
            if busy:
                return busy, {}
            cfg = self._plain or self.cfg
            where, told = self.own.enter(c, cfg.clip_s, not self._own_stay)
            if self._own_where == obsown.IN != where:   # as in _own_enter
                self._own_left()
            self._own_rules(where, cfg)
            if where == obsown.OUT:
                self._own_say(told)
                return obstrial.PROFILE, {"own": told}
            inside = where == obsown.IN
            voices, place = self._voices(c, inside), (self.cfg.port, inside)
            if voices and not (self._trial_told == place and set(voices) <= set(known)):
                self._trial_told = place                # nothing was changed yet, and nothing is recorded before they know – of this OBS
                return obstrial.VOICES, {"names": tuple(voices), "inside": inside or self.cfg.audio_desktop}
            if self.cfg.audio:                          # what is switched off is not to be heard here either
                if (self._audio(c) or "").startswith(_("Ton in OBS nicht eingestellt: {error}", error="")):
                    return obstrial.SOUND, {}
            if self._loud(c):                           # as before every recording: in ours it is certain, or there is none
                return obstrial.SOUND, {}
            tracks, steady = self._written_tracks(c), self._steady
            self._source.stay_open(c)
            want = rec_track_mask(*self._profile_tracks(c)).bit_count()
            t = obstrial.Trial(folder, want, bool(self._game and (self._ready or not where)), tracks, steady,
                               source=self._source, login=(self.cfg.port, self.cfg.password))
            busy = obstrial.runs(c)                     # once more: all this took a moment
            if busy or not self._source.ready(c, folder):
                return busy or obstrial.RECORDS, {}
            if self._leaving.is_set():
                return obstrial.CUT, {}
            t.begun = time.monotonic()                  # from here on: OBS may take its time to answer
            try:
                self._source.start(c)
            except AnswerLost:                          # it may record all the same: it is asked to stop as soon as it answers
                t.late, t.smooth, t.due, t.a["since"] = True, False, time.monotonic(), time.time()
            except ObsError as e:
                log.info("OBS: Probeaufnahme nicht gestartet (%s)", e)
                return obstrial.START, {}
            else:
                t.a["since"] = time.time()
                t.due = min(max(t.begun + obstrial.TRIAL_S, time.monotonic() + obstrial.LEAST_S), t.begun + obstrial.MOST_S)
                t.short = t.due - time.monotonic() < obstrial.LEAST_S / 2
            self._trial = t
            self._on_air()
            if not t.late:
                threading.Thread(target=self._trial_beside, args=(t,), name="obs-trial-stop", daemon=True).start()
            return obstrial.LOST if t.late else obstrial.RUNS, {}
        finally:
            if self._trial is None:
                self._trial_leave(c, self._source)
            c.close()

    def _trial_leave(self, c, source):
        """OBS goes back to the user's own set-up – now, or as soon as it can (_own_due). ``source``: the trial's; when another one records
        by now, what counts for that one stays as it is."""
        if self._game:                                  # it stays there as long as DBD runs
            return
        told = obsown.BUSY
        try:
            source.stay_open(c)
            told, end = self.own.leave(c), time.monotonic() + obstrial.SETTLE_S
            while told == obsown.BUSY and self._quitting and time.monotonic() < end:      # there is no later: _own_due does not run again
                time.sleep(obstrial.POLL_S)
                told = self.own.leave(c)
            if told in (obsown.CHOSEN, obsown.GONE):
                self._own_say(told)
        except ObsError as e:
            log.info("OBS: eigenes Profil: später zurück (%s)", e)
        if source is not self._source:
            pass
        elif told in (obsown.STAYS, obsown.GONE, obsown.BUSY):
            self._own_plain()
        else:
            self._own_left()
        self._own_ended, self._own_next = True, 0.0

    def _trial_due(self):
        if self._trial is not None and time.monotonic() >= self._trial.due:
            self._trial_end()

    def _trial_end(self, what: str = ""):
        """OBS stops it. ``what``: why it is over before its time – then its file is not looked at. No answer: asked again, for as long
        as the program runs: OBS may still record."""
        t, c = self._trial, None
        t.due = time.monotonic() + STOP_RETRY_S         # whatever goes wrong below: not at once again
        if self.active is not None and self._trial_here(t):           # OBS began a recording since: it had ended by itself
            self._trial_off(t)
            if not t.slow:
                self._trial_said(obstrial.CUT)
            return
        try:
            try:
                with self._air_lock:                    # as at the end of a round: one of the two threads stops it
                    if self._stopped is not None and self._stopped[0] is t.a["mark"]:
                        path = self._stopped[1]
                        self._stopped = self._stopped if path else None       # (nothing to stop yet: it is asked again)
                    else:
                        c = self._trial_client(t)
                        path = t.source.stop(c, t.a)
                        t.stopped(path)
                    if self._air is not None and self._air["mark"] is t.a["mark"]:
                        self._air = None
            except ObsError as e:
                log.info("OBS: Probeaufnahme noch nicht gestoppt (%s)", e)
                t.smooth = False
                if not t.late:
                    t.late = True
                    t.over.set()
                    self._trial_said(obstrial.LOST)
                now = time.monotonic()
                t.due = now + (STOP_RETRY_S if now < t.begun + obstrial.OFTEN_S else obstrial.SELDOM_S)
                return
            if path == "" and self._trial_slow(t, what or (obstrial.CUT if t.late else obstrial.START)):
                return
            self._trial_off(t)
            t.path = path or ""
            t.alone = t.only_one()                      # before anything else can record
            what = what or (obstrial.CUT if t.late or t.short else "")
            self._trial_ends = time.monotonic() + obstrial.ENDS_S
            if c is None:                               # stopped beside this thread: OBS has to go back all the same
                try:
                    c = self._trial_client(t)
                except ObsError as e:
                    log.info("OBS: nach der Probeaufnahme nicht erreichbar (%s)", e)
            if c is not None:
                self._trial_settle(c)
                self._trial_leave(c, t.source)
        finally:
            if c is not None:
                c.close()
        if path is None:
            self._trial_said(obstrial.STOLEN)
        elif not obs_file(path):                        # it had ended by itself: OBS could not write it
            if not t.slow:
                self._trial_said(what or obstrial.START)
        elif what:
            self._trial_gone(t, what)
        else:
            self._trial_said(obstrial.CHECKS)
            self._judged = t                            # beside this thread: a round does not wait for it
            t.thread = threading.Thread(target=self._trial_judge, args=(t,), name="obs-trial", daemon=True)
            t.thread.start()

    def _trial_slow(self, t, what: str) -> bool:
        """OBS took the start and records nothing, and never did: it may be slow and begin yet. ``what`` is told now; it is asked on until
        BEGINS_S are over, and what begins between two looks is stopped as the trial's – its file stays."""
        if self._quitting or time.monotonic() >= t.begun + obstrial.BEGINS_S or t.ran():
            return False
        t.a.pop("gone", None)
        t.a["since"], t.late, t.smooth, t.due = time.time(), True, False, time.monotonic() + obstrial.AGAIN_S
        t.over.set()
        if not t.slow:
            t.slow = what
            self._trial_said(what)
        return True

    def _trial_settle(self, c):
        """OBS has written the end of the file: only then the next recording may begin. It takes longer: that one waits (_free_for)."""
        end = time.monotonic() + obstrial.SETTLE_S
        try:
            while c.request("GetRecordStatus").get("outputActive"):
                if time.monotonic() >= end:
                    return
                time.sleep(obstrial.POLL_S)
            self._trial_ends = 0.0
        except ObsError:
            pass

    def _free_for(self, c, folder, cmd, meta):
        """``ready`` for a recording that begins (``cmd``, as in _command): True or False – None: a trial OBS did not answer for a moment ago
        runs on, and is this recording now. While OBS still writes the end of one, it is waited for, also when an answer gets lost."""
        while True:
            try:
                self._source.stay_open(c)
                if self._source.ready(c, folder):
                    break
            except ObsError:
                if by_itself(self) or time.monotonic() >= self._trial_ends:
                    raise
                c.close()                               # what comes late belongs to no other question
                time.sleep(obstrial.POLL_S)
                continue
            t = self._trial
            if t is not None:
                if self._trial_over(cmd, meta):
                    return None
                if self._trial is None:                 # it has ended meanwhile: OBS may be free
                    continue
            if by_itself(self) or time.monotonic() >= self._trial_ends:
                return False
            time.sleep(obstrial.POLL_S)
        self._trial_ends = 0.0
        t = self._trial
        if t is not None and self._trial_here(t):       # it had ended, by itself or beside this thread: nobody stops the recording for it
            self._trial_end(obstrial.ROUND)
            with self._air_lock:
                self._air = None
        return True

    def _trial_off(self, t):
        self._trial = None
        t.over.set()

    def _trial_beside(self, t):
        """The recorder's thread is at something that takes long: the trial is stopped in time all the same (as _stop_beside at the quit).
        What OBS answered waits for that thread."""
        wait = max(0.0, t.due - time.monotonic()) + obstrial.GRACE_S
        while not t.over.wait(wait):
            wait = obstrial.AGAIN_S
            with self._air_lock:
                a = self._air
                if t.over.is_set() or self._trial is not t or a is None or a["mark"] is not t.a["mark"]:
                    return
                try:
                    self._stopped = (a["mark"], a["source"].stop_beside(a, TIMEOUT))
                    t.stopped(self._stopped[1])
                    self._air = None
                    return
                except Exception as e:                  # the kind only; tried again
                    t.smooth = False
                    log.info("OBS: Probeaufnahme noch nicht gestoppt (%s)", type(e).__name__)

    def _trial_judge(self, t):
        said = obstrial.FAILED, {}
        try:
            said = t.judge()
        except Exception:
            log.exception("OBS: Probeaufnahme nicht geprüft")
        self.cmds.put(("trial_seen", (t, *said)))

    def _trial_seen(self, arg):
        t, what, more = arg
        if t is self._judged:
            self._judged = None
            self._trial_gone(t, what, **more)

    def _trial_gone(self, t, what, **more):
        if not t.remove():
            more["left"] = os.path.basename(t.path)
        self._trial_said(what, **more)

    def _trial_quit(self):
        """The program ends: OBS does not record on, and the file goes."""
        try:
            for wait in (0.0, 0.5, 1.0):
                if self._trial is None:
                    break
                time.sleep(wait)
                self._trial_end(obstrial.CUT)
            t, self._judged = self._judged, None
            if t is not None:
                t.thread.join(2.0)
                self._trial_gone(t, obstrial.CUT)
        except Exception:
            log.exception("OBS: Probeaufnahme beim Beenden")

    def _trial_over(self, cmd, meta) -> bool:
        """A recording begins (``cmd``, as in _command): the trial OBS makes now becomes it, and nothing deletes it any more. False: OBS
        has ended it, or does not answer – then it begins as always."""
        t = self._trial
        if not self._trial_here(t):
            return False
        with self._air_lock:                            # nobody stops it beside this thread meanwhile
            stopped = self._stopped is not None and self._stopped[0] is t.a["mark"]
            if not stopped:
                try:
                    c = self._trial_client(t)
                    try:
                        t.source.foreign(c, t.a)
                        t.source.look(c, t.a)
                    finally:
                        c.close()
                except ObsError as e:
                    log.info("OBS: Probeaufnahme nicht übernommen (%s)", e)
                    return False
                if t.a.get("gone") and self._trial_slow(t, obstrial.ROUND):
                    return False
                self._trial_off(t)
        if stopped:
            self._trial_end(obstrial.ROUND)
            return False
        if t.a.get("gone"):
            self._trial_said(obstrial.START)
            return False
        self._trial_said(obstrial.TAKEN)
        self._missed, self.paused, self._free_t = None, False, time.time()
        meta = {k: v for k, v in (meta or {}).items() if v}
        a = dict(meta, pre="", pre_tracks=None, pre_sure_s=0.0, since=t.a["since"], mark=t.a["mark"], marks=[], tracks=t.tracks,
                 steady=t.steady, sources=sorted(self._routed) if self._routed is not None else None)
        if cmd == "rec_start":
            a = {"t": time.time(), "label": _("Aufnahme"), **a, "manual": True, "paused_s": 0.0, "paused_at": None}
        else:                                           # as one that runs since the loading screen: _begin gives it its name
            a.update(early=True, spawn=time.time() if cmd == "start" or meta.get("spawn") else None)
        self.active = a
        self._on_air()
        if cmd == "start":
            self._begin(meta)
        else:
            self._say(_("Nimmt auf (von Hand gestartet)") if cmd == "rec_start" else
                      _("Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner"), True)
            self._post("started", t=a.get("t"), **({"manual": True} if cmd == "rec_start" else {"early": True}))
        return True

    def _setup_own(self, quiet: bool):
        """FSC-0099: DBD runs and Fog Scout records by itself: whether it can, and the seconds before a recording run along. DBD that is
        not that far yet is no error: it is looked for again soon, and told only when it stays so (WINDOW_WAIT_S)."""
        try:
            c = self._source.open()
        except ObsError as e:
            now = time.time()
            if str(e) == "window" and (self._no_window or not quiet):
                self._no_window = self._no_window or now
                if now - self._no_window < WINDOW_WAIT_S:
                    self._reachable, self._next_check = None, now + WINDOW_LOOK_S
                    if self.active is None and self.status != _("Wartet auf DBD"):
                        self._say(_("Wartet auf DBD"), True)
                        self._while_game = self.status
                    return
                quiet = False
            self._reachable, self._no_window = False, 0.0
            if not quiet:
                self._warn(_("Aufnahme nicht möglich: {why}", why=cause_of(e)), err=True)
                self._while_game = self.status
            return
        self._ready = self._reachable = True
        self._no_window = 0.0
        try:
            if self._wants_buffer() and self._buffer_state(c) is False:
                self._start_buffer(c)
        except ObsError as e:
            log.info("Aufnahme: Vorlauf nicht gestartet (%s)", e)
        finally:
            c.close()
        if self.active is None:
            self._say(_("Bereit"), True)
            self._while_game = self.status

    def _tell_hints(self):
        """FSC-0099: what is missing in a recording that runs all the same, once for each game: Discord is not open, or open twice, …"""
        ask = getattr(self._source, "hints", None)
        for kind in ask() if ask is not None and (self._game or self.active is not None) else ():
            if kind not in self._hinted:
                self._hinted.add(kind)
                self._post("warn", text=_(OWN_CAUSES.get(kind, OWN_CAUSES["internal"])))       # not the status: it records

    def _finish_left(self):
        """FSC-0099: Fog Scout or its recording ended while one was made: what there is of it becomes a file and an entry, whoever records
        now. Never beside a game or a recording – it reads and writes gigabytes –, and broken off when one begins."""
        if not (self._own_used or self.cfg.own_told or self.cfg.own_was) or self.active is not None or self._game or time.time() - self._left_t < PARTS_CHECK_S:
            return
        self._left_t = time.time()
        from . import ownrec                            # here only: it needs this module

        def wanted():
            return self._leaving.is_set() or any(cmd in ("start", "early", "rec_start") or cmd == "game" and arg for cmd, arg in list(self.cmds.queue))
        if self.cfg.own_was:
            self._left_before = self._left_before or ownrec.Before()
            self._left_before.step(self.cfg.own_was, lambda s: find_folder(s.volume, s.rel, s.folder),
                                   lambda: wanted() or self.active is not None or self._trial is not None or bool(self._game))
        folder = self.folder()
        if folder is None or self._left_before is not None and self._left_before.works_in(place_of(self.cfg.volume, self.cfg.rel, self.cfg.folder)):
            return
        for base in ownrec.left(folder):
            if wanted():
                self._left_t = 0.0
                return
            if base in self._left_alone:
                continue
            try:
                found = ownrec.finish_left(base, stop=wanted)
            except Refused as e:
                if wanted():
                    return
                if str(e) != "full":                    # room may come
                    self._left_alone.add(base)
                if self.status != cause_of(e):
                    self._say(cause_of(e), False)
                continue
            if found is None:
                continue
            rec, path = found
            rec.setdefault("label", _("Aufnahme") if rec.get("manual") or not rec.get("since") else _("Unbekannte Map"))
            if rec.get("pre"):
                rec["pre"] = rel_path(folder, rec["pre"]) or ""
            rec.setdefault("tracks", Named())
            log.info("Aufnahme eines früheren Starts zusammengefügt")
            self._file_away(rec, path)
            ownrec.forget_left(base)

    def _warn(self, text, err=False, front=False):
        """``err`` (1.24.6): OBS away at DBD start is a failure (red in the settings), a missing drive a hint.
        ``front`` (1.57.175): the window comes also with DBD in front – no round runs, and the next would be lost."""
        self._say(text, False, err=err)
        self._post("warn", text=self.status, **({"front": True} if front else {}), **({"names": text.names} if getattr(text, "names", ()) else {}))

    # ---- 1.57.175: a round that is not recorded is said, not only logged
    def _no_drive(self) -> str:
        if self.drive_broken:
            return _("Das Aufnahme-Laufwerk lässt sich nicht lesen – Platte neu anstecken. Bis dahin werden die Runden "
                     "nicht aufgenommen.")
        return _("Aufnahme-Laufwerk nicht angeschlossen – die Runden werden nicht aufgenommen.")

    @staticmethod
    def _full(folder) -> bool:
        try:
            return shutil.disk_usage(folder).free < MIN_FREE
        except OSError:
            return False                                # readable() judges the drive

    def _lost(self, why, obs=False):
        """A round is over and there is no recording of it. ``obs``: OBS was not there – every round is counted, the
        window comes for the first in a row only (it was said at the DBD start too)."""
        n = self.failed[1] + 1 if self.failed else 1
        self.failed = (time.time(), n, why)
        text = (_("{n} Runden in Folge wurden nicht aufgenommen: {why}", n=n, why=why) if n > 1
                else _("Die Runde wurde nicht aufgenommen: {why}", why=why))
        self._say(text, False, err=True)
        self._post("lost", text=self.status, quiet=bool(obs and n > 1))

    def _tell_missed(self):
        """The round that could not be started is over: now the window disturbs nobody."""
        missed, self._missed = self._missed, None
        if missed is not None:
            self._lost(*missed)

    def _begin_early(self, meta):
        """1.6: recording before any banner: provisional until _begin. FSC-0102: on air since the loading screen, the
        ``spawn`` only starts the wait for the banner; when OBS was not ready then, the recording starts now."""
        a = self.active
        if a is not None and a.get("early") and self._pending is None and meta.get("spawn"):
            a["spawn"] = time.time()
        if a is not None or not self.cfg.on or not self.cfg.early:
            return
        self._begin(dict(meta, early=True, spawn=time.time() if meta.get("spawn") else None), pre_roll=False)

    def _end_early(self):
        """FSC-0102: back in a lobby from the loading screen: what was recorded is filed under its own name (nothing is
        deleted). Not a recording by hand, nor one whose match has begun."""
        self._missed = None
        a = self.active
        if a is not None and a.get("early") and not a.get("spawn") and self._pending is None:
            self._finish({"label": _("Match nicht gestartet")})

    @staticmethod
    def _early_age(a) -> float:
        """Seconds a recording has waited for its banner: from the spawn on, before it from its start."""
        return time.time() - (a.get("spawn") or a.get("since", 0))

    def _begin(self, meta, pre_roll=True):
        a = self.active
        if a is not None and a.get("manual") and self._pending is None:     # 1.55.1: not one whose stop failed
            # 1.15: a recording started by hand is on air – the round goes into it (nothing restarts); the first
            # banner names it, later rounds only add their marks
            if not meta.get("early") and not a.get("map_id"):
                a.update({k: v for k, v in meta.items() if k in ("t", "map_id", "label", "role", "killer", "source")
                          and v})
                a["farming"] = bool(a.get("farming") or meta.get("farming"))
                self._say(_("Nimmt die Runde in der laufenden Aufnahme auf"), True)
            self._post("started", t=meta.get("t"), manual=True)
            return
        if (a is not None and a.get("early") and not meta.get("early") and self._pending is None
                and self._early_age(a) <= EARLY_WAIT_S):
            # 1.6: the banner of the round recorded since the loading screen: it names it, nothing restarts
            marks = a.get("marks", [])
            merged = dict(a)
            merged.update({k: v for k, v in meta.items() if v is not None})
            merged.update(early=False, marks=marks, farming=bool(a.get("farming") or meta.get("farming")))
            self.active = merged
            self._say(_("Nimmt die Runde auf (seit dem Ladebildschirm)"), True)
            self._post("started", t=meta.get("t"))
            return
        self._flush()                                   # a new banner while recording: close the old one first
        if not self.cfg.on or self._leaving.is_set():   # the program was quit: nothing starts any more
            return
        folder = self.folder()
        if folder is None:
            self._missed = (_("Aufnahme-Laufwerk nicht lesbar") if self.drive_broken
                            else _("Aufnahme-Laufwerk nicht angeschlossen"), False)
            self._say(self._no_drive(), False)
            return
        if self._full(folder):
            self._missed = (_("Aufnahme-Laufwerk fast voll"), False)
            self._say(_("Aufnahme-Laufwerk fast voll – Runde wird nicht aufgenommen"), False)
            return
        try:
            c = self._source.open()
        except NotThere as e:
            self._missed = (cause_of(e) if str(e) in OWN_CAUSES else words(self, "OBS nicht erreichbar"), True)
            raise
        try:
            free = self._free_for(c, folder, "early" if meta.get("early") else "start", meta)
            if free is None:
                return
            if not free:
                self._say(words(self, "OBS nimmt schon auf (von Hand?) – nichts gestartet"), False)
                return
            loud = self._loud(c)
            if loud:
                self._missed = (loud, False)
                return
            self._sound_first(c)
            pre, pre_tracks, saved = "", None, time.monotonic()
            if self.cfg.pre and pre_roll and BUFFER in self._source.can:
                try:
                    if self._buffer_state(c):
                        saved = time.monotonic()
                        pre = self._save_replay(c, hurry=True)
                        pre_tracks = self._saved_tracks(c)
                except ObsError as e:
                    log.info("OBS: kein Vorlauf (%s)", e)
                    if isinstance(e, AnswerLost):
                        c.close()                       # FSC-0099: of no use any more; stay_open opens it again
            tracks = self._written_tracks(c)
            sure_s, steady = self._sure_for(saved), self._steady
            self._source.stay_open(c)
            self._start_record(c)
            if pre and isinstance(pre_tracks, Named):       # these seconds are cut out only now: what is in them, not what was to be
                pre_tracks = self._saved_tracks(c)
        except ObsError as e:
            self._missed = (cause_of(e) if str(e) in OWN_CAUSES else words(self, "OBS hat die Aufnahme nicht gestartet"), False)
            raise
        finally:
            c.close()
        self._missed = None
        self._free_t = time.time()                      # as by hand: OBS's output is looked at from FREE_CHECK_S on
        self.active = dict(meta, pre=pre, pre_tracks=pre_tracks, since=time.time(), marks=[], tracks=tracks, steady=steady, pre_sure_s=sure_s,
                           sources=sorted(self._routed) if self._routed is not None else None)    # 1.8.23
        self._on_air()
        if meta.get("early"):
            self._say(_("Nimmt auf – seit dem Ladebildschirm, wartet auf das Map-Banner"), True)
            self._post("started", t=meta.get("t"), early=True)
            return
        self._say(_("Nimmt die Runde auf"), True)
        self._post("started", t=meta.get("t"))

    def _sound_first(self, c):
        """FSC-0099: OBS took over from Fog Scout's own recording and records before the next look set it up: what is switched off for it
        is muted before it begins."""
        if self._sound_due and not by_itself(self) and self.cfg.audio:
            self._audio(c)

    def _sound_by_hand(self, c):
        """A recording by hand may begin without DBD, or with the rounds' recordings off: nothing set the sound of the user's own set-up
        since a switch was last changed. In ours _loud did."""
        if self._game and self._ready:
            self._sound_first(c)
        elif self.cfg.audio and not by_itself(self) and not self.own.inside(c) and not self.own.hands_off(c):
            self._audio(c)

    def _start_record(self, c: ObsClient):
        try:
            self._source.start(c)
        except Refused:                                 # FSC-0100: a trial OBS was slow with began this very moment: it is this recording now
            t = self._trial
            if t is None or not self._trial_here(t) or not c.request("GetRecordStatus").get("outputActive"):
                raise

    def _save_replay(self, c: ObsClient, hurry: bool = False) -> str:
        return self._source.save_buffer(c, self.folder(), hurry=hurry)

    def _saved_tracks(self, c):
        """ObsSource.saved_tracks. The file is saved: when only its tracks cannot be told, it is one of which they are not known."""
        try:
            return self._source.saved_tracks(c)
        except ObsError as e:
            log.info("Aufnahme: Tonspuren der letzten Sekunden nicht bekannt (%s)", type(e).__name__)
            return Named() if by_itself(self) else None

    def _finish(self, meta):
        """The recording on air ends and is filed; then the source told meanwhile takes over (use)."""
        try:
            self._end_recording(meta)
        finally:
            if self.active is None:                     # else its stop failed and is tried again: it is still on air
                self._change_source()

    def _end_recording(self, meta):
        rec = self.active
        if rec is None:
            self.paused = False
            return
        rec.update({k: v for k, v in meta.items() if v})
        if rec.get("role") == "survivor":
            # 1.57.39 (user: "Ich queue nebenbei für Killer und habe eine Survivor runde gespielt"): the killer came
            # from the killer lobby queued meanwhile, the result screen said survivor – the file and the index name
            # no killer then ("Torment Creek – The Hillbilly" was filed as a killer round)
            rec["killer"] = ""
        # 1.55.1 (audit R-1, reproduced): the round was forgotten before StopRecord – OBS busy or restarting at that
        # moment, and OBS recorded on, the file was never filed and every later round found "OBS nimmt schon auf".
        # Now it stays ours until OBS confirms the stop: a failure is retried (``_pending`` → _due, or _flush at the
        # next banner/quit); a refused stop of an output that no longer runs (stopped in OBS, OBS restarted) ends it
        self._jot(rec)                                 # FSC-0099: as it is filed, should that not come about
        c = None
        try:
            try:
                with self._air_lock:                   # one of the two threads stops it, the other one takes the answer
                    if self._stopped is not None and self._stopped[0] is rec.get("mark"):
                        path = self._stopped[1]
                    elif self._leaving.is_set() and getattr(self._source, "late", False):
                        path = self._source.stop_beside(rec, max(1.0, self._left_at + QUIT_STOP_S - time.monotonic()))
                    else:
                        c = self._source.open()
                        path = self._source.stop(c, rec)
                    self._air = None
                if path is None:                       # 1.57.174: the user's own recording was stopped and filed
                    self.active, self.paused = None, False
                    self._say(words(self, "OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war "
                                      "schon zu Ende"), False)
                    return
                if isinstance(path, Later):            # FSC-0099: over and safe, but no file yet (_finish_left)
                    self.active, self.paused = None, False
                    if path.why:
                        self._warn(cause_of(Refused(path.why)) + " " + _("Fog Scout versucht es später noch einmal."), err=True)
                    return
                if isinstance(rec.get("tracks"), Named):
                    said = self._source.tracks(c) if c is not None else None
                    if said is not None:               # FSC-0099: said by who records, for this very file
                        rec["tracks"] = said
                elif c is None:
                    rec["tracks"] = 0                  # stopped while the program quits: not asked any more
                elif rec.get("tracks"):                # FSC-0021: after the stop – nothing here may hold that up
                    # FSC-0071: the very entry of the start, not its time – the clock may stand still for 15 ms
                    same = self._written_tracks(c) == rec["tracks"] and self._steady is rec.get("steady")
                    if not same:
                        rec["tracks"] = 0              # changed or set up anew since the start: not known what is where
            finally:
                if c is not None:
                    c.close()
        except ObsError:
            self._pending = (meta, time.time() + STOP_RETRY_S)
            raise
        self.active = None
        self.paused = False
        if not obs_file(path, inside=self.folder(), since=rec.get("since")):
            log.info("OBS hat keinen Dateinamen genannt – Aufnahme nicht zugeordnet")
            self._forget_note()
            self._lost(words(self, "OBS hat die Aufnahme vor dem Rundenende beendet") if self.folder() is not None
                       else _("Aufnahme-Laufwerk nicht lesbar") if self.drive_broken
                       else _("Aufnahme-Laufwerk nicht angeschlossen"))
            return
        if self.folder() is None and self.drive_broken:
            # the drive dropped out while OBS wrote: nothing can be moved or indexed there now
            self._lost(_("Aufnahme-Laufwerk nicht lesbar"))
            return
        self._file_away(rec, path)
        self._forget_note()

    def _forget_note(self):
        """The recording is filed, or there is none: what _jot wrote of it goes."""
        forget = getattr(self._source, "forget", None)
        if forget is not None:
            forget()

    def _file_away(self, rec, path):
        folder = self.folder() or os.path.dirname(path)
        sub = FARMING_DIR if rec.get("farming") and self.cfg.farming_sub else ""     # 1.5.3: farming rounds apart
        dest = os.path.join(folder, sub) if sub else folder
        try:
            os.makedirs(dest, exist_ok=True)
        except OSError:
            sub, dest = "", folder
        ext = os.path.splitext(path)[1] or ".mkv"
        who = rec.get("killer") or {"killer": "Killer", "survivor": "Survivor"}.get(rec.get("role") or "", "")
        name = file_name(rec.get("t") or time.time(), rec.get("label", ""), who, ext)
        tries = QUIT_RENAME_TRIES if self._quitting else RENAME_TRIES      # 1.55.1 (audit R-2)
        # CR-007: looked at again right before the move – a plain video file of ours, nothing swapped meanwhile
        at = filekey.place_at(folder)
        moving = obs_file(path, inside=self.folder(), since=rec.get("since"), strict=True)
        final = self._move_new(moving, dest, name, tries, self._wait_on) if moving else path
        if moving and os.path.dirname(final) != dest:  # somebody holds it: filed where it lies, with all that belongs to it
            sub, dest, final = self._lies(folder, final) or (sub, dest, final)
        prefix = sub + "/" if sub else ""              # index names: "Farming/…" with "/" on every system
        key = filekey.of(folder, prefix + os.path.basename(final), at) if os.path.dirname(final) == dest else None
        pre = obs_file(rec.get("pre"), inside=self.folder(), since=rec.get("since"), strict=True)
        pre_name, pre_sub, pre_dest = "", sub, dest
        if pre and os.path.exists(pre):
            pname = file_name(rec.get("t") or time.time(), rec.get("label", ""), who, os.path.splitext(pre)[1] or ext,
                              " (Vorlauf)")
            moved = self._move_new(pre, dest, pname, tries, self._wait_on)
            if os.path.dirname(moved) != dest:
                pre_sub, pre_dest, moved = self._lies(folder, moved) or (sub, dest, moved)
            pre_name = os.path.basename(moved) if os.path.dirname(moved) == pre_dest else ""
        if key is None:                               # another drive than the folder: leave it, still noted
            self._say(Told(words(self, "Aufnahme liegt in OBS' eigenem Ordner: {path}", path=final), final), False)
            return
        bad = check_file(final)                        # 1.4.1: OBS may have failed silently
        marks = list(rec.get("marks") or [])
        extra = {}
        if bad:
            extra["bad"] = bad
        picture = None if bad or self._quitting else picture_check(final)      # 1.57.59: black or frozen
        if picture:
            extra["picture"] = picture
        if rec.get("manual"):                          # 1.15: started by hand (button/hotkey)
            extra["manual"] = True
        if isinstance(rec.get("tracks"), Named):       # FSC-0099: recorded without OBS: its tracks by name
            extra["own"] = list(rec["tracks"])
        elif rec.get("sources") is not None:           # 1.8.23: the sources OBS had (the clip editor tells "none")
            extra["sources"] = list(rec["sources"])
            if rec.get("tracks"):                      # FSC-0021: … and the tracks it wrote (ytupload: one_sound)
                extra["tracks"] = int(rec["tracks"])
        # … but a pre-roll older than what is known of them makes the joined file uncertain: the entry never says more
        # than the file it will name holds
        unsure, before = {}, rec.get("pre_tracks")
        # FSC-0099: a pre-roll that names its tracks is joined only to a round with the very same ones
        apart = isinstance(before, Named) and (named(extra.get("own")) != before or not len(before) and not self._silent(
            "own" in extra, os.path.join(pre_dest, pre_name), final))
        if ((extra.get("tracks") or "own" in extra) and pre_name and not bad and self.cfg.merge and not self._quitting
                and not isinstance(before, Named)):
            if not self._reaches(os.path.join(pre_dest, pre_name), rec.get("pre_sure_s", 0.0)):
                unsure = self._not_said(extra)
        pre_prefix = pre_sub + "/" if pre_sub else ""
        # 1.55.1 (audit R-2, reproduced): the entry was written only after the join (ffmpeg, minutes for a big file)
        # – quitting mid-round waits app.QUIT_RECORDER_S for this thread, and a thread ended before the write left
        # both files outside the index for good (never listed, never pruned). The entry comes first now, with the
        # round and its pre-roll as two files; the join updates it. While quitting, nothing is joined.
        filed = self._filed[at] = key.rel
        entry = Recording(t=float(rec.get("t") or time.time()), file=filed,
                          pre=pre_prefix + pre_name if pre_name else "", map_id=rec.get("map_id", ""),
                          label=rec.get("label", ""), role=rec.get("role", ""), killer=rec.get("killer", ""),
                          end=rec.get("end") or time.time(), extra=extra, marks=marks, farming=bool(rec.get("farming")))
        if not key.seen:
            self._unproven(entry)
            unsure = {}
        elif entry.farming and self.moves.home:        # FSC-0132: from here into the folder chosen for them, when nothing runs
            extra["move"] = dict(farmmove.WAIT)
            self.moves.poke()
        beside = {k: rec[k] for k in ("inputs", "events") if rec.get(k)}      # what is still to be written next to it (_beside)
        try:
            self._still_there(folder, at)
            recs = load_index(folder, strict=True)
            recs.append(entry)
            save_index(folder, recs)
        except OSError as e:
            # 1.57.174: the index stayed locked – the round's marks and inputs were gone with the exception
            log.info("Aufnahme-Index gesperrt, wird nachgetragen: %s %s", type(e).__name__, e.errno)
            extra.update(unsure)                             # not joined then
            try:
                self._beside(folder, at, entry, beside)
            except OSError:                                  # another folder has this path now: they wait with the entry
                pass
            self._entry_later(key, entry, beside=beside)
            self._warn(Told(_("Der Aufnahme-Index ist gerade gesperrt – {file} wird eingetragen, sobald es geht.",
                              file=os.path.basename(final)), os.path.basename(final)))
            return
        first = entry.file
        if pre_name and not bad and self.cfg.merge:    # 1.4.2: pre-roll + round → one file
            joined = False
            if not self._quitting and not apart:
                final, pre_name, pre_s, joined = self._join(dest, os.path.join(pre_dest, pre_name), final)
            if joined:
                # another one when the round's file was swapped
                self._filed[at] = entry.file = prefix + os.path.basename(final)
                key = filekey.of(folder, entry.file, at)     # the joined file is a new one
                entry.marks = [round(m + pre_s, 1) for m in marks]
                entry.pre_s = pre_s
                if not key.seen:
                    self._unproven(entry)
            else:
                extra["merge_failed"] = True
                extra.update(unsure)                         # the round's own file, without the pre-roll
            entry.pre = pre_prefix + pre_name if pre_name else ""      # 1.55.1: a pre-roll left after a join stays ours
        limit = int(self.cfg.limit_gb) * 1024 ** 3
        deleted = []
        try:
            self._beside(folder, at, entry, beside)
            self._still_there(folder, at)
            save_index(folder, recs)     # 1.38.24 (review STAB-3): the round is in the index before anything is deleted
            # never the one just filed: "saved" is said of it below (it may go when the next one needs the room)
            recs, deleted = self._prune(folder, recs, limit, entry.file, at)
            self._still_there(folder, at)
            save_index(folder, recs)     # … and again with the sizes prune measured and without what it deleted
        except OSError as e:             # 1.57.174: locked during the join – the entry kept its marks from before it
            log.info("Aufnahme-Index gesperrt, wird nachgetragen: %s %s", type(e).__name__, e.errno)
            self._entry_later(key, entry, first, beside)
        marks = entry.marks
        if not bad:
            self.failed = None                          # 1.57.175: recording works again
        self._picture_streak = self._picture_streak + 1 if picture else 0
        if bad:
            self._warn(Told(words(self, "Aufnahme sieht beschädigt aus ({why}): {file} – OBS-Einstellungen prüfen (Encoder, Platte).",
                            why=bad, file=os.path.basename(final)), os.path.basename(final)))
        elif picture == "schwarz":
            self._warn(Told(words(self, "Aufnahme ist schwarz – nur das Overlay, kein Spielbild ({n}. Runde in Folge): {file}. OBS "
                                  "zeigt DBD nicht mehr: DBD oder OBS neu starten und in DBD unter Grafik „Fenster-Vollbild“ "
                                  "einstellen.", n=self._picture_streak,
                            file=os.path.basename(final)), os.path.basename(final)))
        elif picture == "eingefroren":
            self._warn(Told(words(self, "Aufnahme zeigt nur ein stehendes Bild ({n}. Runde in Folge): {file}. OBS nimmt nicht das "
                                  "laufende Spiel auf – ein hängendes oder ein anderes Fenster (z. B. der Launcher): DBD oder OBS "
                                  "neu starten.", n=self._picture_streak, file=os.path.basename(final)), os.path.basename(final)))
        elif extra.get("merge_failed"):
            self._say(Told(_("Gespeichert: {file} – Vorlauf nicht angefügt, liegt als eigene Datei daneben",
                        file=os.path.basename(final)), os.path.basename(final)), True)
        else:
            self._say(Told(_("Gespeichert: {file}", file=os.path.basename(final)), os.path.basename(final)), True)
        self._post("saved", file=os.path.basename(final), t=rec.get("t"), marks=len(marks))
        if deleted:
            self._post("deleted", files=deleted)
        self._look_at_space(force=True)
        self._expire_farming(force=True)

    def _later(self, step, file=None, note=None, beside=None, unsure=False, link=False):
        """1.57.174: an index write that has to wait (the file is locked) – ``step`` again every LATE_RETRY_S.
        ``file``: (place, index name) of the entry it brings (a YouTube link for it waits too), ``note`` (_note): that entry for
        the next start, ``beside``: what the note does not have (_beside). ``link``: it needs none, the uploader's own file has it
        until it is told that it is in the index. ``unsure``: the file there is not for certain the one that is meant (_unsure), so
        it is neither written nor given up."""
        step.note, step.beside, step.unsure, step.link = note, beside, unsure, link
        self._late.append((time.monotonic() + (UNSURE_RETRY_S if unsure else LATE_RETRY_S), step, file))
        if not self._doing:                                 # else once, when all of them had their turn
            self._note_waiting()

    def _late_steps(self, force=False, which=lambda x: True):
        self._restore()
        now, waiting = time.monotonic(), self._late
        # the entries first: a link that is due with the entry of its file finds it there, or waiting again
        self._doing = sorted((x for x in waiting if (force or x[0] <= now) and which(x)), key=lambda x: x[2] is None)
        self._late = [x for x in waiting if not any(x is d for d in self._doing)]
        while self._doing:                                  # each one until it is done: the uploader asks for it too (awaited)
            try:
                self._doing[0][1]()                         # locked still: it puts itself back
            except Exception:                               # one that fails for good takes no other with it
                log.exception("Aufnahme-Index nachtragen")
            del self._doing[0]
        self._note_waiting()                                # only now: their entries are written

    def _entries_late(self) -> list:
        """Those that wait and bring an entry, the one under way too. Any thread."""
        return [x for x in list(self._doing) + list(self._late) if x[2]]

    def _is_again(self, x) -> bool:
        """``x`` (of _late) is an entry an earlier start left: it is in the file."""
        note = getattr(x[1], "note", None)
        return note is not None and (note["rel"], note["ident"]) in self._again

    def _unsure(self, key) -> bool:
        """An earlier start left the entry of ``key`` and its folder is known by its path only: another drive may have that by now."""
        return "|" not in key.place and (key.rel, key.ident) in self._again

    def _ends_with_us(self, x) -> bool:
        """``x`` (of _late) is lost when the program ends now: no file has it."""
        step = x[1]
        return not getattr(step, "link", False) and (getattr(step, "note", None) is None or bool(step.beside) or not self._noted)

    def awaited(self, rel, ident, place) -> bool:
        """FSC-0087, asked by the uploader's thread: the file ``rel`` (its identity ``ident``) of the folder ``place`` has no entry
        yet, but one that waits for its index – or nobody knows yet."""
        def same(note, unsure):
            return fsops.same_file(ident, note["ident"]) if ident and note["ident"] != NOT_SEEN else not unsure
        return self._waiting_open or any(x[2][1] == rel and filekey.may_be(place, x[1].note["place"]) and same(x[1].note, x[1].unsure)
                                         for x in self._entries_late() + self._entries_late())     # twice: one may have its turn just now

    def _placed_best(self, key):
        """``key`` with what is known best of its place: its volume. (_named may say less: for comparing only.) Not one of an
        earlier start: the volume that has the path now may be another."""
        return key if "|" in key.place or self._unsure(key) else replace(key, place=self._named(key.place))

    @staticmethod
    def _note(what, key, entry, first="") -> dict:
        """FSC-0087: an entry that waits, for the next start (recindex.load_waiting)."""
        return {"what": what, "place": key.place, "rel": key.rel, "ident": key.ident, "first": first, "entry": entry}

    @property
    def waiting(self) -> int:
        """How many entries wait for their index."""
        return len(self._entries_late())

    def _note_waiting(self):
        """The entries that wait into their file, when they are others than it says. ``_noted``: it has them all."""
        self._noted = False
        if not self._waiting or self._waiting_open:
            return
        notes = [x[1].note for x in self._entries_late() if getattr(x[1], "note", None)]
        data = waiting_bytes(notes, self._waiting_was or b"")
        self._noted = data == self._waiting_was
        if not self._noted:
            try:
                fsops.write_atomic(self._waiting, data)
                self._waiting_was, self._noted = data, True
            except OSError as e:                            # tried again with the next step
                log.info("Wartende Index-Einträge nicht gesichert (%s)", type(e).__name__)

    def _restore(self):
        """What waited when the program ended waits again. A file that is broken in part or not ours is put aside; as long as it
        cannot be read or put aside, nothing is written over it. Never raises: the thread begins with it."""
        if not self._waiting_open:
            return
        before = list(self._late)
        try:
            try:
                rows, all_of_it = load_waiting(self._waiting)
            except FileNotFoundError:
                if not _absent(self._waiting):
                    raise
                rows, all_of_it = [], True
            self._wait_again(rows)
            if not all_of_it:
                if os.path.getsize(self._waiting) > WAITING_MAX:          # not read whole, only to be put aside
                    os.replace(self._waiting, self._waiting + ".broken")
                else:
                    fsops.keep_copy(self._waiting, self._waiting + ".broken")
                log.warning("Wartende Index-Einträge nicht alle lesbar – die Datei liegt als .broken daneben")
                self._waiting_was = None
        except Exception as e:
            self._late = before
            log.info("Wartende Index-Einträge noch nicht gelesen (%s)", type(e).__name__)
            return
        self._waiting_open = False
        self._note_waiting()

    def _wait_again(self, rows):
        for what, place, rel, ident, first, entry in rows:
            key = filekey.FileKey(place, rel, ident)
            self._again.add((rel, ident))
            if what == "round":
                self._entry_later(key, entry, first, again=True)
            elif what == "rest":
                self._later(lambda key=key: self._rest_clip(os.path.basename(key.rel), key), (place, rel), self._note(what, key, {}))
            else:
                self._later(lambda key=key, entry=entry: self._add_clip(entry, key), (place, rel), self._note(what, key, entry))

    @staticmethod
    def _restored(key) -> bool:
        """``key`` is of an earlier start: its number is not known, so it proves nothing (filekey)."""
        return not key.number

    @staticmethod
    def _still_there(folder, at):
        """FSC-0087: before anything is written in ``folder``: is it still the place ``at`` (filekey)? Else what is meant for it waits."""
        if filekey.place_at(folder) != at:
            raise OSError("another folder has this path now")

    @staticmethod
    def _unproven(entry):
        """Nobody can tell whether the video under this name is the recorded one: it is listed, but cleaning up never deletes it
        (adopted), and nothing is said of its sound. In place: the caller holds ``extra`` too."""
        Recorder._not_said(entry.extra)
        entry.extra["adopted"] = True

    @staticmethod
    def _not_said(extra) -> dict:
        """What ``extra`` says of the audio tracks taken out of it, and returned. FSC-0099: that the recording was made without
        OBS stays."""
        said = {k: extra.pop(k) for k in ("tracks", "own") if k in extra}
        if "own" in said:
            extra["own"] = []
        return said

    def _entry_later(self, key, entry, first="", beside=None, again=False, unsure=False):
        if not again:                                       # its volume, if it is known: only now, later another drive may have the path
            key = self._placed_best(key)
        self._later(lambda: self._index_later(key, entry, first, beside), (self._named(key.place), entry.file),
                    self._note("round", key, asdict(entry), first), beside, unsure)

    def _index_later(self, key, entry, first="", beside=None):
        """``entry`` into the index (or over its first version there, which named the file ``first``), and ``beside`` it (_beside).
        ``key`` (filekey): the video it was made for – another file under that name since then is not ours, and cleaning up
        would delete it; when that cannot be told, _unproven. Another entry of that name is touched only then: the video is not
        for certain its own either, so it is no reason to delete it."""
        folder, deleted = self._at(self._named(key.place)), []
        try:
            if folder is None:
                raise OSError("the drive is away")          # later
            at = filekey.place_at(folder)
            if "|" in key.place:
                self._still_there(folder, key.place)
            path = rel_path(folder, entry.file)
            try:
                st = os.stat(path or "")
            except FileNotFoundError:
                if path and not _gone(folder, path):
                    raise                                   # its drive dropped out: later
                st = None
            recs = load_index(folder, strict=True)
            same = [r for r in recs if r.file in (entry.file, first or entry.file)]
            hit = next((r for r in same if r.t == entry.t), None)
            if self._unsure(key) and hit is None and not (st and key.is_file(st)):
                self._entry_later(key, entry, first, beside, again=True, unsure=True)
                return
            if st is None:
                return
            another = key.seen and not key.is_file(st)
            if another or same and hit is None and not key.proves(st):      # not ours, or it is listed already
                # another round's only where this one was made for certain: under that path may be another drive, with entries of its own
                theirs = [r for r in same if r.file == entry.file and not adopted(r) and (at == key.place or r.t == entry.t)]
                for r in theirs:
                    self._unproven(r)
                if theirs:
                    self._still_there(folder, at)
                    save_index(folder, recs)
                return
            brings = ("file", "marks", "pre", "pre_s", "inputs", "events", "extra")
            if self._restored(key) and hit is not None and not beside and all(getattr(hit, k) == getattr(entry, k) for k in brings):
                return                                      # it was written right before the program ended
            if not key.proves(st):
                self._unproven(entry)
            if key.proves(st) or at == key.place:
                self._beside(folder, at, entry, beside)
            elif beside:                                     # its folder was known by the path only, which may be another drive's now
                log.info("Eingaben und Ereignisse nicht geschrieben: Aufnahme-Ordner nicht sicher derselbe")
            if hit is None:
                recs.append(entry)
            else:
                if adopted(hit):
                    entry.extra["adopted"] = True
                for k in brings:
                    setattr(hit, k, getattr(entry, k))
            self._still_there(folder, at)
            save_index(folder, recs)
            recs, deleted = self._prune(folder, recs, int(self.cfg.limit_gb) * 1024 ** 3, entry.file, at)
            self._still_there(folder, at)
            save_index(folder, recs)
        except OSError:
            self._entry_later(key, entry, first, beside, again=True)
            return
        finally:
            if deleted:
                self._post("deleted", files=deleted)
        self._post("saved", file=os.path.basename(entry.file), t=entry.t, marks=len(entry.marks))
        self._look_at_space(force=True)

    def _beside(self, folder, at, entry, left):
        """The round's inputs and events (``left``: "inputs"/"events" -> what was recorded) next to its video, seconds of the
        file; the entry names what was made. Only while ``folder`` is the place ``at`` – else OSError, and what is not
        written yet is still in ``left``."""
        sub = os.path.dirname(entry.file)
        for k, write in (("inputs", self._write_inputs), ("events", self._write_events)):
            if left and k in left:
                self._still_there(folder, at)
                name = write(os.path.join(folder, sub) if sub else folder, entry.file, left[k], entry.pre_s)
                self._still_there(folder, at)
                del left[k]
                setattr(entry, k, (sub + "/" if sub else "") + name if name else "")

    @staticmethod
    def _new_beside(path, data):
        """fsops.write_new; what an earlier try wrote there, byte for byte, is ours already."""
        try:
            fsops.write_new(path, data)
        except FileExistsError:
            with open(path, "rb") as f:
                if f.read(len(data) + 1) != data:
                    raise

    @staticmethod
    def _write_inputs(dest, video, events, shift):
        """1.39.1: the round's input changes next to its file ("<file>.inputs.json", seconds of the file – the
        pre-roll in front moves them like the marks). Never overwrites; returns the name or ""."""
        if not events:
            return ""
        from .inputs import INPUTS_SUFFIX, dump
        name = os.path.basename(video) + INPUTS_SUFFIX
        try:
            Recorder._new_beside(os.path.join(dest, name), dump([(t + shift, c) for t, c in events]))
        except (OSError, fsops.UnsupportedFS) as e:
            log.warning("Eingaben der Runde nicht gespeichert (%s)", type(e).__name__)
            return ""
        return name

    @staticmethod
    def _write_events(dest, video, events, shift):
        """1.57.135: what the game showed next to the file ("<file>.events.json", seconds of the file – moved by the
        pre-roll like the marks). Never overwrites; returns the name or ""."""
        if not events:
            return ""
        from .moments import EVENTS_SUFFIX, dump_game
        name = os.path.basename(video) + EVENTS_SUFFIX
        try:
            Recorder._new_beside(os.path.join(dest, name), dump_game([(t + shift, k, r) for t, k, r in events]))
        except (OSError, fsops.UnsupportedFS) as e:
            log.warning("Spielereignisse der Runde nicht gespeichert (%s)", type(e).__name__)
            return ""
        return name

    @staticmethod
    def _silent(own, *paths) -> bool:
        """FSC-0099: recordings of ones own that name no track because they have none, all of ``paths`` – no name can also mean that
        nobody knows them."""
        ffmpeg = ffmpeg_exe()
        return bool(own and ffmpeg) and all(audio_tracks(p, ffmpeg, unread=-1) == 0 for p in paths)

    @staticmethod
    def _join(folder, pre_path, round_path):
        """Pre-roll and round into one file named like the round (ffmpeg, stream copy). Returns
        (file, pre name left, seconds of pre-roll, joined?) – on failure both files stay as they were. Only the two
        files ffmpeg has read are replaced and removed. Another one under their name stays, and the joined video – it may
        hold the only copy of the round – keeps the name it was made under: that is the round's file then, and neither
        of the two names is ours any more."""
        ffmpeg = ffmpeg_exe()
        if not ffmpeg or os.path.splitext(pre_path)[1].lower() != os.path.splitext(round_path)[1].lower():
            return round_path, os.path.basename(pre_path), 0.0, False
        read = _idents(pre_path, round_path)
        pre_s = media_duration(pre_path, ffmpeg)
        # 1.57.69 (deep review SEC-03): a name nobody can know in advance (was "<round> (zusammen).<ext>")
        tmp = f"{os.path.splitext(round_path)[0]} (zusammen {secrets.token_hex(4)}){os.path.splitext(round_path)[1]}"
        if not merge_files([pre_path, round_path], tmp, ffmpeg):
            return round_path, os.path.basename(pre_path), 0.0, False
        # 1.55.1 (audit R-3, reproduced): the pre-roll was removed before the joined file took the round's name – a
        # failed replace (the round held by a virus scanner or a player) lost it. Now the replace comes first (with
        # _move's retry); only then the pre-roll goes. If it cannot, it stays named in the entry (pruned with it).
        for i in range(RENAME_TRIES):
            if None in read or _idents(pre_path, round_path) != read:
                log.warning("ffmpeg: Runde oder Vorlauf haben sich beim Zusammenfügen geändert – nichts ersetzt, "
                            "zusammengefügt liegt sie hier: %s", os.path.basename(tmp))
                return tmp, "", float(pre_s or 0.0), True
            try:
                os.replace(tmp, round_path)
                break
            except OSError as e:
                if isinstance(e, PermissionError) and i < RENAME_TRIES - 1:
                    time.sleep(RENAME_WAIT)
                    continue
                log.info("ffmpeg: zusammengefügte Datei nicht abgelegt (%s %s)", type(e).__name__, e.errno)
                try:
                    os.remove(tmp)
                except OSError:
                    pass
                return round_path, os.path.basename(pre_path), 0.0, False
        if _idents(pre_path) != read[:1]:                    # not the pre-roll any more: no file of this entry
            log.warning("ffmpeg: der Vorlauf ist inzwischen eine andere Datei – nicht gelöscht")
            return round_path, "", float(pre_s or 0.0), True
        try:
            os.remove(pre_path)
        except OSError as e:
            log.info("ffmpeg: Vorlauf nach dem Zusammenfügen nicht gelöscht (%s %s)", type(e).__name__, e.errno)
            return round_path, os.path.basename(pre_path), float(pre_s or 0.0), True
        return round_path, "", float(pre_s or 0.0), True

    @staticmethod
    def _lies(folder, path):
        """(subfolder, its path, the file's path) of a file that lies in ``folder`` where the index can name it; None elsewhere."""
        if not _inside(path, folder):
            return None
        name = os.path.relpath(os.path.realpath(path), os.path.realpath(folder)).replace("\\", "/")
        at = rel_path(folder, name)
        return (os.path.dirname(name), os.path.dirname(at), at) if at else None

    @staticmethod
    def _unique(folder, name):
        base, ext = os.path.splitext(name)
        n, out = 2, name
        while os.path.lexists(os.path.join(folder, out)):
            out = f"{base} ({n}){ext}"
            n += 1
        return out

    def _wait_on(self) -> bool:
        """Whether a rename may wait once more for a file somebody holds. The program was quit while the recorder is at another
        command: only QUIT_RENAME_TRIES more, all files together – OBS may still record, and "quit" is what stops it."""
        if not self._leaving.is_set() or self._quitting:     # (while quitting: _file_away's own number of tries)
            return True
        self._quit_waits += 1
        return self._quit_waits < QUIT_RENAME_TRIES

    @staticmethod
    def _move(src, dst, tries: int = RENAME_TRIES, wait_on=None) -> str:
        """Rename (same drive: instant), never over a file that has the name (fsops.create_exclusive); OBS may still
        hold the file a moment (``wait_on``: asked before each wait). Another drive, or the name is taken: left where it is."""
        if os.path.splitdrive(os.path.abspath(src))[0].lower() != os.path.splitdrive(os.path.abspath(dst))[0].lower():
            return src
        for _i in range(tries):
            try:
                fsops.create_exclusive(src, dst)
                return dst
            except PermissionError:
                if wait_on is not None and not wait_on():
                    break
                time.sleep(RENAME_WAIT)
            except OSError:
                break
        return src

    @classmethod
    def _move_new(cls, src, folder, name, tries: int = RENAME_TRIES, wait_on=None) -> str:
        """``src`` into ``folder`` as ``name``, or as the next free one ("name (2)") when somebody took it meanwhile;
        ``src`` itself when it cannot be moved."""
        for _i in range(FREE_NAMES):
            dst = os.path.join(folder, cls._unique(folder, name))
            if cls._move(src, dst, tries, wait_on) == dst:
                return dst
            if not os.path.lexists(dst):                    # not the name's fault: locked, another drive
                break
        return src

    def _anchor(self):
        """1.57.143: once per recording, ANCHOR_AFTER_S after its start and before any pause: "since" = the file's
        first frame (start_shift); marks, input changes and game events already in seconds of the file move with
        it. OBS not answering is tried again (ANCHOR_TRIES), never an error for the user."""
        a = self.active
        if (a is None or self._pending is not None or a.get("anchored") or a.get("pauses")
                or a.get("paused_at") is not None or a.get("since") is None):
            return
        since = float(a["since"])
        if time.time() - since < ANCHOR_AFTER_S:
            return
        a["anchor_tries"] = int(a.get("anchor_tries") or 0) + 1
        a["anchored"] = a["anchor_tries"] >= ANCHOR_TRIES
        try:
            c = self._source.open()
            try:
                shift = self._source.began(c, a, since)
            finally:
                c.close()
        except ObsError:
            return
        if shift is None:
            return
        a["anchored"] = True
        if self.active is not a or a.get("pauses") or a.get("paused_at") is not None:
            return
        a["since"] = since - shift
        a["marks"] = [max(0.0, round(float(m) + shift, 1)) for m in a.get("marks") or ()]
        if a.get("inputs"):
            a["inputs"] = [(max(0.0, round(p + shift, 2)), code) for p, code in a["inputs"]]
        if a.get("events"):
            a["events"] = [(max(0.0, round(p + shift, 2)), k, r) for p, k, r in a["events"]]
        log.info("OBS: Aufnahme begann %.2f s %s der Startantwort – Zeiten angepasst", abs(shift),
                 "vor" if shift > 0 else "nach")

    def _watchdog(self):
        """An end that never came (DBD crashed, detection missed it): stop after MAX_ROUND_S. 1.6: a recording
        started at the loading screen whose banner never came within EARLY_WAIT_S is stopped and filed as it is
        (an unknown map is still a round – nothing is deleted)."""
        a = self.active
        if a is None or self._pending is not None:
            return
        now = time.time()
        age = now - a.get("since", now)
        if now - self._free_t >= FREE_CHECK_S:          # 1.15: the drive filling up ends the recording cleanly
            self._free_t = now
            folder = self.folder()
            try:
                low = folder is not None and shutil.disk_usage(folder).free < MIN_FREE
            except OSError:
                low = False
            if not low:
                self._look_at_output(a)
                if a.get("gone") and not a.get("gone_told"):        # 1.57.175: known within seconds, not at the end
                    a["gone_told"] = True
                    self._warn(words(self, "OBS nimmt nicht mehr auf – von dieser Runde fehlt der Rest oder alles."), err=True)
                    if by_itself(self):                             # FSC-0099: it is over for good; the next round gets its own
                        self._finish({})
                        return
            if low:
                self._finish({})
                self._warn(_("Aufnahme-Laufwerk fast voll – Aufnahme beendet"))
                return
        if a.get("manual"):
            if age > MAX_MANUAL_S:
                log.info("OBS: Aufnahme von Hand läuft seit %d s – beendet", MAX_MANUAL_S)
                self._finish({})
            return
        if a.get("early") and self._early_age(a) > EARLY_WAIT_S:
            log.info("OBS: kein Map-Banner %d s nach dem Ladebildschirm – Aufnahme beendet", EARLY_WAIT_S)
            self._finish({"label": a.get("label") or _("Unbekannte Map")})
        elif age > MAX_ROUND_S:
            self._finish({})

    def _look_at_output(self, a):
        """Every FREE_CHECK_S while a recording runs (see ObsSource.note)."""
        try:
            c = self._source.open()
            try:
                self._source.look(c, a)
            finally:
                c.close()
        except ObsError:
            pass                                        # OBS away for a moment: the next look

    # ---- 1.15: recording by hand, pause, the card's state
    def _manual_start(self, meta):
        """Start a recording now (button/hotkey): like _begin, but it runs until record_stop, DBD closes or
        MAX_MANUAL_S – the automatic round recording must not be on for it, only a folder."""
        if self.active is not None:
            self._say(_("Es läuft schon eine Aufnahme"), True)
            return
        if self._leaving.is_set():
            return
        folder = self.folder()
        if folder is None:
            self._say(_("Aufnahme-Laufwerk nicht lesbar – nichts gestartet") if self.drive_broken
                      else _("Aufnahme-Laufwerk nicht angeschlossen – nichts gestartet"), False)
            return
        if shutil.disk_usage(folder).free < MIN_FREE:
            self._say(_("Aufnahme-Laufwerk fast voll – nichts gestartet"), False)
            return
        c = self._source.open()
        try:
            free = self._free_for(c, folder, "rec_start", meta)
            if free is None:
                return
            if not free:
                self._say(words(self, "OBS nimmt schon auf (von Hand?) – nichts gestartet"), False)
                return
            if self._loud(c):
                return
            self._sound_by_hand(c)
            tracks = self._written_tracks(c)
            steady = self._steady
            self._source.stay_open(c)
            self._start_record(c)
        finally:
            c.close()
        meta = {k: v for k, v in (meta or {}).items() if v}
        meta.setdefault("t", time.time())
        meta.setdefault("label", _("Aufnahme"))
        self.active = dict(meta, manual=True, pre="", since=time.time(), marks=[], paused_s=0.0, paused_at=None,
                           tracks=tracks, steady=steady,
                           sources=sorted(self._routed) if self._routed is not None else None)
        self._on_air()
        self.paused = False
        self._free_t = time.time()
        self._say(_("Nimmt auf (von Hand gestartet)"), True)
        self._post("started", t=meta.get("t"), manual=True)

    def _manual_stop(self):
        if self.active is None:
            self._say(_("Keine Aufnahme läuft"), True)
            return
        self._flush()                                   # the tail, if one runs, ends now too

    def _pause(self, on: bool):
        """The recording on air is paused, or goes on; the paused time is taken out of the marks."""
        a = self.active
        if a is None:
            self._say(_("Keine Aufnahme läuft"), True)
            return
        if bool(on) == bool(a.get("paused_at") is not None):
            return
        if PAUSE not in self._source.can:
            self._say(_("Diese Aufnahme lässt sich nicht pausieren."), False)
            return
        c = self._source.open()
        try:
            if not self._source.pause(c, a, on):
                self.active, self.paused = None, False
                self._pending = None                    # FSC-0099: its stop would end the next one
                self._say(words(self, "OBS nimmt inzwischen etwas anderes auf – nicht angefasst, die eigene Aufnahme war "
                                  "schon zu Ende"), False)
                return
        finally:
            c.close()
            if self.active is None:
                self._change_source()
        now = time.time()
        if on:
            a["paused_at"] = now
        else:
            a["paused_s"] = float(a.get("paused_s") or 0.0) + max(0.0, now - float(a.get("paused_at") or now))
            a.setdefault("pauses", []).append((float(a.get("paused_at") or now), now))   # 1.39.1: rec_position
            a["paused_at"] = None
        self.paused = bool(on)
        self._say(_("Aufnahme pausiert") if on else _("Aufnahme läuft weiter"), True)
        self._post("paused", on=bool(on))

    def _poll(self):
        """The recording card's state in one connection: GetRecordStatus, GetReplayBufferStatus, GetStats every
        time; GetVideoSettings and the profile's encoder / buffer length every PROFILE_EVERY_S. Only reads."""
        d = {"connected": False, "error": "", "recording": False, "paused": False, "seconds": 0.0, "bytes": 0,
             "ours": self.active is not None, "manual": bool(self.active and self.active.get("manual")),
             "marks": len((self.active or {}).get("marks") or []), "label": (self.active or {}).get("label", ""),
             "buffer": False, "folder": self.folder() or ""}
        if by_itself(self):
            self._poll_own(d)
            return
        try:
            c = self._client()
        except ObsError as e:
            d["error"] = str(e)
            self._post("obs_status", **d)
            return
        try:
            rec = c.request("GetRecordStatus")
            self._source.note(self.active, rec)
            d["ours"] = d["ours"] and not (self.active or {}).get("gone")      # 1.57.174: OBS records something else
            d.update(connected=True, recording=bool(rec.get("outputActive")), paused=bool(rec.get("outputPaused")),
                     seconds=float(rec.get("outputDuration") or 0) / 1000.0, bytes=int(rec.get("outputBytes") or 0))
            if self._trial is not None:                 # FSC-0100: that is no recording for the page
                d.update(recording=False, paused=False, seconds=0.0, bytes=0)
            if d["ours"] and self.active.get("paused_at") is not None:
                d["paused"] = True
            try:
                d["buffer"] = self._buffer_state(c)
            except ObsError:
                d["buffer"] = False
            try:
                st = c.request("GetStats")
                d.update(active_fps=float(st.get("activeFps") or 0.0), cpu=float(st.get("cpuUsage") or 0.0),
                         disk_free=float(st.get("availableDiskSpace") or 0.0) * 1024 ** 2,
                         render_skipped=int(st.get("renderSkippedFrames") or 0),
                         render_total=int(st.get("renderTotalFrames") or 0),
                         output_skipped=int(st.get("outputSkippedFrames") or 0),
                         output_total=int(st.get("outputTotalFrames") or 0))
            except ObsError:
                pass
            now = time.time()
            if now - self._slow_t >= PROFILE_EVERY_S or not self._slow:
                self._slow_t = now
                self._slow = self._read_profile(c)
            d.update(self._slow)
        except ObsError as e:
            d["error"] = str(e)
        finally:
            c.close()
        self._post("obs_status", **d)

    def _poll_own(self, d):
        """FSC-0099: the same from Fog Scout's own recording. "error": the kind of what keeps it from recording, "" = DBD does not run."""
        a = self.active
        if a is not None or self._game:
            try:
                c = self._source.open()
                try:
                    if a is not None:
                        self._source.look(c, a)
                    if BUFFER in self._source.can and self.cfg.on and self._wants_buffer():       # to ask for it keeps it going
                        d["buffer"] = self._buffer_state(c)
                finally:
                    c.close()
                d["connected"] = True
            except ObsError as e:
                d["error"] = "" if self._no_window else str(e)      # DBD is not that far yet
        d["ours"] = a is not None and not a.get("gone")
        told = getattr(self._source, "status", dict)()
        d.update((k, told[k]) for k in ("width", "height", "fps", "encoder", "buffer_s") if told.get(k))
        if d["ours"]:
            d.update(connected=True, recording=True, paused=a.get("paused_at") is not None, seconds=rec_elapsed(a), bytes=int(told.get("bytes") or 0))
        self._post("obs_status", **d)

    def _read_profile(self, c: ObsClient) -> dict:
        """Output and base size, rate (GetVideoSettings), encoder, replay buffer length and – 1.29, recquality – the
        simple mode's recording quality or the advanced mode's rescale switch (profile, read only)."""
        out = {}
        try:
            v = c.request("GetVideoSettings")
            num, den = float(v.get("fpsNumerator") or 0), float(v.get("fpsDenominator") or 1)
            out.update(width=int(v.get("outputWidth") or 0), height=int(v.get("outputHeight") or 0),
                       base_width=int(v.get("baseWidth") or 0), base_height=int(v.get("baseHeight") or 0),
                       fps=round(num / den, 3) if num and den else 0.0)
        except ObsError:
            pass
        try:
            mode = self._profile(c, "Output", "Mode")
            keys = profile_keys(mode)
            raw = rec_raw = self._profile(c, *keys["encoder"])
            if keys["quality"] and self._profile(c, *keys["quality"]).lower() == "stream" or raw.lower() == "none":
                raw = self._profile(c, *keys["stream"])
            out["encoder"] = encoder_label(raw)
            out["encoder_raw"] = rec_raw                 # 1.29: recquality.plan (simple mode: x264 → NVENC)
            out["mode"] = mode
            if keys["quality"]:
                out["quality"] = self._profile(c, *keys["quality"])
            else:
                out["rescale"] = self._profile(c, "AdvOut", "RecRescale")
            rb = self._profile(c, *keys["buffer_s"])
            out["buffer_s"] = int(float(rb)) if rb.strip() else None
        except (ObsError, ValueError):
            pass
        return out

    # ---- 1.29: recording quality on the user's click (recquality)
    QUALITY_KEYS = QUALITY_KEYS
    VIDEO_PAIRS = (("outputWidth", "outputHeight"), ("fpsNumerator", "fpsDenominator"))
    BUFFER_STOP_S = 5.0

    def _quality(self, plan: dict):
        """Write ``plan`` ({"video": {...}, "profile": [(cat, name, value)], "restore": bool}): only the video
        pairs of VIDEO_PAIRS and profile values of QUALITY_KEYS. Not while OBS records (it refuses video settings
        while an output runs); a running replay buffer is stopped for it and started again."""
        restore = bool(plan.get("restore"))
        video = {k: plan["video"][k] for pair in self.VIDEO_PAIRS if all(p in (plan.get("video") or {}) for p in pair)
                 for k in pair}
        prof = [tuple(p) for p in plan.get("profile") or () if tuple(p[:2]) in self.QUALITY_KEYS]
        if not video and not prof:
            self._say(_("Nichts einzustellen."), True)
            return
        if by_itself(self):                              # FSC-0099: there is no button for it then
            return
        c = self._client()
        try:
            if c.request("GetRecordStatus").get("outputActive"):
                self._say(_("OBS nimmt gerade auf – Qualität erst nach der Aufnahme einstellen."), False)
                return
            if self.own.on_air(c):                       # FSC-0100: what was there before is of the user's profile, never of ours
                self._say(_("Nichts einzustellen."), True)
                return
            before = {}
            if video:
                v = c.request("GetVideoSettings")
                before["video"] = {k: v.get(k) for k in video}
            if prof:
                before["profile"] = [(cat, name, self._profile_raw(c, cat, name)) for cat, name, _v in prof]
            if not restore:
                self._post("obs_quality", before=before)     # the app keeps it for "Zurücksetzen" before anything
            buffer = False
            if video:
                try:
                    buffer = bool(self._buffer_state(c))
                except ObsError:
                    buffer = False
                if buffer:
                    c.request("StopReplayBuffer")
                    end = time.time() + self.BUFFER_STOP_S
                    while self._buffer_state(c) and time.time() < end:
                        time.sleep(0.1)
            try:
                if video:
                    c.request("SetVideoSettings", dict(video))
                for cat, name, value in prof:
                    c.request("SetProfileParameter", {"parameterCategory": cat, "parameterName": name,
                                                      "parameterValue": value if value not in ("", None) else None})
            finally:
                if buffer:
                    try:
                        c.request("StartReplayBuffer")
                    except ObsError as e:
                        log.info("OBS: Wiederholungspuffer nach dem Einstellen nicht gestartet (%s)", e)
        finally:
            c.close()
        self._slow_t = 0.0                               # the next poll reads the new values
        names = [k for k in video] + [name for _c, name, _v in prof]
        log.info("OBS: Qualität %s (%s)", "zurückgesetzt" if restore else "eingestellt", ", ".join(names))
        self._post("obs_quality", done=True, restore=restore)
        self._say(_("OBS-Einstellungen zurückgesetzt.") if restore else
                  _("In OBS eingestellt – OBS einmal neu starten, damit alle Werte sicher gelten."), True)

    @staticmethod
    def _profile_raw(c: ObsClient, category: str, name: str):
        """The value the profile holds itself (None = not set, OBS uses its default) – restored exactly."""
        return c.request("GetProfileParameter", {"parameterCategory": category,
                                                 "parameterName": name}).get("parameterValue")

    # ---- 1.6: audio sources in OBS
    def _audio_now(self):
        whole = self.cfg.on and self.cfg.audio and self._game
        if by_itself(self) or not (whole or self.recording):
            return
        try:
            c = self._client()
        except ObsError as e:
            log.info("OBS: Ton nicht eingestellt (%s)", e)
            return
        try:
            if whole:
                self._audio(c)
            elif self.cfg.audio or self.own.inside(c):      # FSC-0127: recorded by hand – what is switched off now is not heard any more
                why = self._hush(c)
                if why:
                    self._say(why, False, err=True)
        except ObsError as e:
            log.info("OBS: Ton nicht eingestellt (%s)", e)
        finally:
            c.close()

    @staticmethod
    def _input_names(c: ObsClient) -> set:
        """The names of OBS's inputs; 1.9: one of ours still named after the old program name is renamed first."""
        names = {i.get("inputName") for i in c.request("GetInputList").get("inputs", [])}
        for new in OWN_SOURCES[:-len(OWN_SOUND)]:                # those two are younger than the name
            old = new.replace("Fog Scout", OLD_SOURCE_NAME, 1)
            if old in names and new not in names:
                c.request("SetInputName", {"inputName": old, "newInputName": new})
                names.discard(old)
                names.add(new)
                log.info("OBS-Quelle umbenannt: %s -> %s", old, new)
        return names

    def _audio(self, c: ObsClient) -> str:
        """DBD and Discord as OBS application audio sources (created in the current scene the first time),
        each muted or not as set; OBS's desktop audio and microphone muted or not as set. Errors only in the log
        and the status: older OBS (< 28) has no application audio capture. FSC-0021: what is known of the tracks counts
        no more from here on, until _tracks went through once again."""
        self._routed, self._split, self._sound_due = None, False, False
        before, self._steady = self._steady, None
        notes = []
        try:
            if self._own_where == obsown.IN and not (self.own.state.wanted or self.own.state.half) and not self.own.inside(c):
                self._own_left()                          # FSC-0127: the user left ours by hand: their switch for the sound counts again
                if not self.cfg.audio:
                    return ""
            names = self._input_names(c)
            scene = None
            for key, on in (("dbd", self.cfg.audio_dbd), ("discord", self.cfg.audio_discord)):
                name, window = AUDIO_APPS[key]
                if name not in names:
                    if not on:
                        continue                          # never created, not wanted: nothing to do
                    if scene is None:
                        cur = c.request("GetCurrentProgramScene")
                        scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
                    c.request("CreateInput", {"sceneName": scene, "inputName": name, "inputKind": AUDIO_KIND,
                                              "inputSettings": {"window": window, "priority": AUDIO_PRIORITY_EXE},
                                              "sceneItemEnabled": True})
                    notes.append(_("Tonquelle angelegt: {name}", name=name))
                elif on:
                    if scene is None:
                        cur = c.request("GetCurrentProgramScene")
                        scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
                    notes += self._in_scene(c, scene, name)
                if on:
                    exe = self._follow_window(c, key, name)
                    if exe:
                        notes.append(_("Tonquelle {name} hört jetzt auf {exe}", name=name, exe=exe))
                c.request("SetInputMute", {"inputName": name, "inputMuted": not on})
            special = c.request("GetSpecialInputs")
            others = []
            for key, on in (("desktop1", self.cfg.audio_desktop), ("desktop2", self.cfg.audio_desktop),
                            ("mic1", self.cfg.audio_mic), ("mic2", self.cfg.audio_mic),
                            ("mic3", self.cfg.audio_mic), ("mic4", self.cfg.audio_mic)):
                name = special.get(key)
                if name:
                    c.request("SetInputMute", {"inputName": name, "inputMuted": not on})
                    others.append(("mic" if key.startswith("mic") else "desktop", name))
            told = []
            inside = self._own_where == obsown.IN and self.own.inside(c)      # asked anew: the user may have left it since
            if inside:                                        # FSC-0127
                ours = self._sound_of_ours(c)
                off = self._own_sound_off(ours, special)
                for name in off:
                    c.request("SetInputMute", {"inputName": name, "inputMuted": True})
                for key, (theirs, _name, _kind) in OWN_SOUND.items():
                    if getattr(self.cfg, "audio_" + key) and not any(special.get(k) for k in theirs):
                        if scene is None:
                            cur = c.request("GetCurrentProgramScene")
                            scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
                        before = before if key in ours else None        # not known to have been on its tracks all the time
                        name = self._own_sound_on(c, key, ours, scene)
                        if name:
                            names.add(name)
                            others.append((key, name))
                    else:
                        others += [(key, name) for name in ours.get(key, ()) if name in off]
            elif (self.cfg.audio_mic and not any(k == "mic" for k, _n in others)
                  and not any(str(i.get("inputKind") or "").startswith(MIC_KIND) for i in c.request("GetInputList").get("inputs", []))):
                told.append(_("In OBS ist kein Mikrofon eingestellt, deine Stimme fehlt in den Aufnahmen. Wähle es in OBS unter "
                              "„Einstellungen → Audio → Mikrofon-/AUX-Audio“ aus."))
            if self.cfg.audio_desktop and not self.cfg.audio_discord and (inside or any(k == "desktop" for k, _n in others)):
                told.append(_("„Übriger Desktop-Ton“ nimmt auch Discord auf, obwohl „Discord“ ausgeschaltet ist."))
            hint = self._tracks(c, names, others, before) if self.cfg.tracks else ""
            hint = " ".join(filter(None, (*told, hint)))
        except ObsError as e:
            log.info("OBS: Ton nicht eingestellt (%s)", e)
            text = _("Ton in OBS nicht eingestellt: {error}", error=e)
            self._say(text, False)
            return text
        for n in notes:
            log.info("OBS: %s", n)
        return hint

    @staticmethod
    def _follow_window(c: ObsClient, key: str, name: str, priority: int = AUDIO_PRIORITY_EXE) -> str:
        """1.8.20: point our source at the window OBS offers for the program (WINDOW_EXES) – Steam or Epic DBD,
        Discord stable/PTB/Canary; the executable it now follows, "" when nothing changed: the program is not
        running (OBS does not list it then) or the source already points at a listed match. A failure only goes
        to the log. ``priority`` (1.8.41): how OBS matches the window – the window capture uses another one."""
        try:
            items = c.request("GetInputPropertiesListPropertyItems",
                              {"inputName": name, "propertyName": "window"}).get("propertyItems") or []
            found = [i.get("itemValue") for i in items if i.get("itemEnabled", True)
                     and WINDOW_EXES[key].match(str(i.get("itemValue") or "").rsplit(":", 1)[-1])]
            if not found:
                return ""
            found.sort(key=lambda v: ("Shipping" not in v, ":UnrealWindow:" not in v))   # the game, not a launcher
            current = (c.request("GetInputSettings", {"inputName": name}).get("inputSettings") or {}).get("window")
            if current in found:
                return ""
            c.request("SetInputSettings", {"inputName": name, "inputSettings": {"window": found[0],
                                                                                "priority": priority}})
        except ObsError as e:
            log.info("OBS: Fenster der Quelle %s nicht geprüft (%s)", name, e)
            return ""
        return found[0].rsplit(":", 1)[-1]

    def _video(self, c: ObsClient) -> str:
        """1.8.41: our window capture of DBD (WINDOW_SOURCE) in the scene on air – created on top of it and fitted
        to the canvas the first time, added to another scene the same way, shown again when hidden, pointed at the
        running DBD (Steam/Epic/Store). Switched off: only hidden in this scene, never deleted – the user's own
        sources (the monitor capture) are never touched. 1.65: our game capture of before (GAME_SOURCE) is hidden. Returns a
        problem for the status line, else ""."""
        notes = []
        self._picture_scene, self._picture_hint = None, ""
        want = bool(self.cfg.window)
        try:
            names = self._input_names(c)
            if not want and not {WINDOW_SOURCE, GAME_SOURCE} & set(names):
                return ""                                 # never created, not wanted: nothing to do
            cur = c.request("GetCurrentProgramScene")
            scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
            self._video_source(c, scene, names, GAME_SOURCE, False, notes)
            self._video_source(c, scene, names, WINDOW_SOURCE, want, notes)
            if want and scene:
                self._picture_scene = scene
                if WINDOW_SOURCE in names:                # else it was made and fitted just now
                    self._refit(c, notes)
        except ObsError as e:
            log.info("OBS: Bildquelle nicht eingerichtet (%s)", e)
            return _("DBD-Fenster in OBS nicht eingerichtet: {error}", error=e)
        for n in notes:
            log.info("OBS: %s", n)
        return self._picture_hint

    def _video_source(self, c: ObsClient, scene: str, names: set, name: str, wanted: bool, notes: list):
        """Our picture source ``name``: created / added to the scene / shown again and pointed at DBD when
        ``wanted`` (the window capture only), else only hidden in this scene."""
        if wanted and name in names and c.request("GetInputSettings", {"inputName": name}).get("inputKind") != WINDOW_KIND:
            # FSC-0100: it has our name only – what would be shown may be a game capture
            raise ObsError(_("Die Quelle „{name}“ ist keine Fensteraufnahme. Benenne sie in OBS um, dann legt Fog Scout eine neue an.",
                             name=name), 0)
        if name not in names:
            if not wanted:
                return
            made = c.request("CreateInput", {"sceneName": scene, "inputName": name, "inputKind": WINDOW_KIND,
                                             "sceneItemEnabled": True, "inputSettings": WINDOW_SETTINGS})
            self._fit(c, scene, made.get("sceneItemId"))
            notes.append(_("Bildquelle angelegt: {name} (Szene „{scene}“)", name=name, scene=scene))
        elif scene:
            items = [i for i in c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", [])
                     if i.get("sourceName") == name]
            if not wanted:
                for i in items:
                    if i.get("sceneItemEnabled", True):
                        c.request("SetSceneItemEnabled", {"sceneName": scene, "sceneItemId": i.get("sceneItemId"),
                                                          "sceneItemEnabled": False})
                        notes.append(_("Bildquelle in der Szene „{scene}“ ausgeblendet: {name}", scene=scene,
                                       name=name))
                return
            if not items:
                made = c.request("CreateSceneItem", {"sceneName": scene, "sourceName": name,
                                                     "sceneItemEnabled": True})
                self._fit(c, scene, made.get("sceneItemId"))
                notes.append(_("Bildquelle zur Szene „{scene}“ hinzugefügt: {name}", scene=scene, name=name))
            elif not any(i.get("sceneItemEnabled", True) for i in items):
                c.request("SetSceneItemEnabled", {"sceneName": scene, "sceneItemId": items[0].get("sceneItemId"),
                                                  "sceneItemEnabled": True})
                notes.append(_("Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}", scene=scene,
                               name=name))
        elif not wanted:
            return
        exe = self._follow_window(c, "dbd", name, WINDOW_PRIORITY_CLASS)
        if exe:
            notes.append(_("Bildquelle {name} zeigt jetzt {exe}", name=name, exe=exe))

    def _refit(self, c: ObsClient, notes: list):
        """FSC-0112: our picture source is fitted into the canvas once; a canvas made larger later leaves it in the middle, smaller
        than the recording. Seen for certain (obsoverlay.old_fit) it is fitted again – never while OBS records; anything else is the
        user's and stays: then only a hint when the picture does not fill the recording."""
        self._picture_hint = ""
        name = WINDOW_SOURCE
        items = [i for i in c.request("GetSceneItemList", {"sceneName": self._picture_scene}).get("sceneItems", [])
                 if i.get("sourceName") == name]
        if len(items) != 1:
            return                                        # gone, or a second one the user made
        video = c.request("GetVideoSettings")
        w, h = int(video.get("baseWidth") or 0), int(video.get("baseHeight") or 0)
        tf = items[0].get("sceneItemTransform") or {}
        size = [f"{tf.get(a) or 0:g}×{tf.get(b) or 0:g}" for a, b in (("sourceWidth", "sourceHeight"), ("boundsWidth", "boundsHeight"))]
        self.picture = f"Leinwand={w}×{h} Fenster={size[0]} Grenzen={size[1]} Lage={tf.get('positionX') or 0:g}/{tf.get('positionY') or 0:g}"
        if w <= 0 or h <= 0:
            return
        if obsoverlay.old_fit(items[0], w, h):
            if self.active is None and not c.request("GetRecordStatus").get("outputActive"):
                self._fit(c, self._picture_scene, items[0].get("sceneItemId"), video)
                self.picture += " neu eingepasst"
                notes.append(_("Bildquelle neu eingepasst: {name} ({old} → {new})", name=name, old=size[1], new=f"{w}×{h}"))
        elif obsoverlay.fills(tf, w, h) is False:
            self._picture_hint = _("Das Bild füllt die Aufnahme nicht ganz. In OBS die Quelle „{name}“ anklicken, dann „Bearbeiten → "
                                   "Transformieren → An Bildschirm anpassen“ (Strg+F).", name=name)

    def _look_at_picture(self, c: ObsClient):
        """The same while DBD runs (_recheck): the canvas may be changed at any time."""
        notes, before = [], self._picture_hint
        self._refit(c, notes)
        for n in notes:
            log.info("OBS: %s", n)
        if self._picture_hint and not before:
            log.info("OBS: Bild füllt die Aufnahme nicht (%s)", self.picture)
            self._say(_("OBS bereit – Runden werden aufgenommen. {problem}", problem=self._picture_hint), False)
        elif before and not self._picture_hint and self.status == _("OBS bereit – Runden werden aufgenommen. {problem}", problem=before):
            self._say(_("OBS bereit – Runden werden aufgenommen"), True)          # the user did it

    @staticmethod
    def _fit(c: ObsClient, scene: str, item_id, video: dict | None = None):
        """Our new scene item at the top left, scaled into the canvas (the DBD window may differ from it, e.g. a
        2560×1440 canvas for 3440×1440 with its black bars). A later change by the user stays (_refit)."""
        if item_id is None or not scene:
            return
        if video is None:
            video = c.request("GetVideoSettings")
        w, h = int(video.get("baseWidth") or 0), int(video.get("baseHeight") or 0)
        if w <= 0 or h <= 0:
            return
        c.request("SetSceneItemTransform", {"sceneName": scene, "sceneItemId": item_id, "sceneItemTransform": {
            "positionX": 0, "positionY": 0, "alignment": 5, "boundsType": "OBS_BOUNDS_SCALE_INNER",
            "boundsAlignment": 0, "boundsWidth": w, "boundsHeight": h}})

    def _overlay_wanted(self) -> bool:
        """1.8.89: only together with our window capture – a display capture shows the real overlay already."""
        return bool(self.cfg.window and self.cfg.overlay and self.cfg.overlay_file)

    def _overlay_video(self, c: ObsClient) -> str:
        """1.8.89 (user: "nur das DBD-Fenster aufnehmen und das Overlay im Spiel"): our image source with the overlay
        picture (OVERLAY_SOURCE, the file obsoverlay writes) in the scene on air – created on top of the window
        capture, shown while wanted, else only hidden (never deleted; the user's sources are never touched),
        pointed at our file. Returns a problem for the status line, else ""."""
        want = self._overlay_wanted()
        self._overlay_item = None
        notes = []
        try:
            names = self._input_names(c)
            if OVERLAY_SOURCE not in names and not want:
                return ""
            cur = c.request("GetCurrentProgramScene")
            scene = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
            if not scene:
                return ""
            if OVERLAY_SOURCE not in names:
                made = c.request("CreateInput", {"sceneName": scene, "inputName": OVERLAY_SOURCE,
                                                 "inputKind": OVERLAY_KIND, "sceneItemEnabled": True,
                                                 "inputSettings": {"file": self.cfg.overlay_file, "unload": False}})
                self._overlay_item = (scene, made.get("sceneItemId"))
                notes.append(_("Bildquelle angelegt: {name} (Szene „{scene}“)", name=OVERLAY_SOURCE, scene=scene))
            else:
                items = [i for i in c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", [])
                         if i.get("sourceName") == OVERLAY_SOURCE]
                if not want:
                    for i in items:
                        if i.get("sceneItemEnabled", True):
                            c.request("SetSceneItemEnabled", {"sceneName": scene, "sceneItemId": i.get("sceneItemId"),
                                                              "sceneItemEnabled": False})
                            notes.append(_("Bildquelle in der Szene „{scene}“ ausgeblendet: {name}", scene=scene,
                                           name=OVERLAY_SOURCE))
                    for n in notes:
                        log.info("OBS: %s", n)
                    return ""
                if not items:
                    made = c.request("CreateSceneItem", {"sceneName": scene, "sourceName": OVERLAY_SOURCE,
                                                         "sceneItemEnabled": True})
                    self._overlay_item = (scene, made.get("sceneItemId"))
                    notes.append(_("Bildquelle zur Szene „{scene}“ hinzugefügt: {name}", scene=scene,
                                   name=OVERLAY_SOURCE))
                else:
                    self._overlay_item = (scene, items[0].get("sceneItemId"))
                    if not any(i.get("sceneItemEnabled", True) for i in items):
                        c.request("SetSceneItemEnabled", {"sceneName": scene, "sceneItemId": items[0].get("sceneItemId"),
                                                          "sceneItemEnabled": True})
                        notes.append(_("Bildquelle in der Szene „{scene}“ wieder eingeblendet: {name}", scene=scene,
                                       name=OVERLAY_SOURCE))
                have = c.request("GetInputSettings", {"inputName": OVERLAY_SOURCE}).get("inputSettings") or {}
                if have.get("file") != self.cfg.overlay_file:              # another program folder than before
                    c.request("SetInputSettings", {"inputName": OVERLAY_SOURCE,
                                                   "inputSettings": {"file": self.cfg.overlay_file, "unload": False}})
            self._overlay_placed = None
            self._overlay_on_top(c, notes)
            self._place_overlay(c)
        except ObsError as e:
            log.info("OBS: Overlay-Bildquelle nicht eingerichtet (%s)", e)
            return _("Overlay in OBS nicht eingerichtet: {error}", error=e)
        for n in notes:
            log.info("OBS: %s", n)
        return ""

    def _scene(self, state: str):
        """1.57.119 (the user's wish, docs/regeln/obs.md): show the scene picked for ``state`` – only with the tick
        set, only while DBD runs, only a scene the user named, and only when OBS shows the other named scene right
        now (a scene the user switched to by hand – a pause screen – is left alone). Reads GetCurrentProgramScene,
        sends SetCurrentProgramScene; nothing is created, renamed or deleted."""
        cfg = self.cfg
        want = {"lobby": cfg.scene_lobby, "match": cfg.scene_match}.get(state, "").strip()
        ours = {cfg.scene_lobby.strip(), cfg.scene_match.strip()} - {""}
        if not cfg.scenes or not want or not self._game or by_itself(self):
            return
        try:
            c = self._client()
        except ObsError as e:
            log.info("OBS: Szene nicht gewechselt (%s)", e)
            return
        try:
            cur = c.request("GetCurrentProgramScene")
            now = cur.get("currentProgramSceneName") or cur.get("sceneName") or ""
            if now == want or now not in ours:
                return
            c.request("SetCurrentProgramScene", {"sceneName": want})
            log.info("OBS: Szene gewechselt (%s)", state)
        except ObsError as e:
            self._say(_("OBS-Szene nicht gewechselt: {error}", error=e), False)
        finally:
            c.close()

    def _overlay_moved(self, box):
        """The writer wrote a picture for ``box`` (relative to the DBD window, None = nothing shown)."""
        self._overlay_box = box
        if box is None or not self._game or not self._ready or self._overlay_item is None or not self._overlay_wanted():
            return
        try:
            c = self._client()
        except ObsError as e:
            log.info("OBS: Overlay nicht platziert (%s)", e)
            return
        try:
            self._place_overlay(c)
        except ObsError as e:
            log.info("OBS: Overlay nicht platziert (%s)", e)
        finally:
            c.close()

    def _overlay_on_top(self, c: ObsClient, notes: list):
        """1.11.7: our overlay item above our picture source – one made later is created on top of the
        scene, over the overlay. Only our own overlay item is moved (SetSceneItemIndex), never another source."""
        if self._overlay_item is None:
            return
        scene, item_id = self._overlay_item
        items = c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", [])
        index = {i.get("sceneItemId"): i.get("sceneItemIndex", n) for n, i in enumerate(items)}
        pic = next((i for i in items if i.get("sourceName") == WINDOW_SOURCE), None)
        if pic is None or item_id not in index:
            return
        top = index[pic.get("sceneItemId")]
        if index[item_id] < top:
            c.request("SetSceneItemIndex", {"sceneName": scene, "sceneItemId": item_id, "sceneItemIndex": top})
            notes.append(_("Bildquelle {name} über {over} gelegt", name=OVERLAY_SOURCE, over=pic.get("sourceName")))

    def _place_overlay(self, c: ObsClient):
        """Move our image item over the overlay's place: the window item's transform (GetSceneItemList, read
        only) says where OBS draws the DBD window on the canvas, obsoverlay.overlay_transform does the maths;
        nothing is sent while the transform is the one sent last or OBS has no picture of the window yet."""
        if self._overlay_item is None or self._overlay_box is None:
            return
        scene, item_id = self._overlay_item
        items = c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", [])
        win = next((i for i in items if i.get("sourceName") == WINDOW_SOURCE), None)
        if win is None:
            return
        tf = obsoverlay.overlay_transform(win.get("sceneItemTransform") or {}, self._overlay_box)
        if tf is None or tf == self._overlay_placed:
            return
        c.request("SetSceneItemTransform", {"sceneName": scene, "sceneItemId": item_id, "sceneItemTransform": tf})
        self._overlay_placed = tf

    @staticmethod
    def _in_scene(c: ObsClient, scene: str, name: str) -> list:
        """1.8.18 (user: Discord never heard in the clips): an application audio source plays – and is recorded –
        only while it is in the scene on air. Ours was created in the scene of that moment; recording in another
        scene left its track silent. A wanted source missing from the program scene is added to it, a hidden one
        is shown again (``sceneItemEnabled`` off mutes it too). Groups and nested scenes are not looked into – a
        second scene item of the same source does not double its sound."""
        if not scene:
            return []
        items = c.request("GetSceneItemList", {"sceneName": scene}).get("sceneItems", [])
        mine = [i for i in items if i.get("sourceName") == name]
        if not mine:
            c.request("CreateSceneItem", {"sceneName": scene, "sourceName": name, "sceneItemEnabled": True})
            return [_("Tonquelle zur Szene „{scene}“ hinzugefügt: {name}", scene=scene, name=name)]
        if not any(i.get("sceneItemEnabled", True) for i in mine):
            c.request("SetSceneItemEnabled", {"sceneName": scene, "sceneItemId": mine[0].get("sceneItemId"),
                                              "sceneItemEnabled": True})
            return [_("Tonquelle in der Szene „{scene}“ wieder eingeblendet: {name}", scene=scene, name=name)]
        return []

    @staticmethod
    def _input_tracks(c: ObsClient, name: str) -> dict:
        """FSC-0021: which tracks source ``name`` is on; ObsError also for an answer that does not say it for all five."""
        tracks = c.request("GetInputAudioTracks", {"inputName": name}).get("inputAudioTracks")
        if not isinstance(tracks, dict) or not all(isinstance(tracks.get(str(n)), bool) for n in range(1, 6)):
            raise ObsError(_("Unerwartete Antwort von OBS"))
        return tracks

    def _tracks(self, c: ObsClient, names: set, others: list, before=None):
        """1.8.6: every source on track 1 (everything) and its own track (SOURCE_TRACKS: game 2, Discord 3,
        microphone 4) – the clip editor mixes them like Medal. Only sources that exist are touched (nothing is
        created here). 1.8.19: every other audio source of the user's OBS goes from tracks 2–4 to track 5
        (background; tracks 1 and 6 stay as they are, logged by name), the desktop sound to track 1 only – else
        "game" held all of it. Then a look at the
        profile: OBS writes several tracks only in the advanced output mode with the recording tracks ticked; we
        never change the profile, the status line says what to tick. FSC-0021: ``before`` = _steady until now – it
        goes on when everything was in its place already."""
        wanted = list(others)
        for key in ("dbd", "discord"):
            name = AUDIO_APPS[key][0]
            if name in names or getattr(self.cfg, "audio_" + key):
                wanted.append((key, name))
        own, changed = {name: track_flags(SOURCE_TRACKS[key]) for key, name in wanted}, False
        for name, flags in own.items():
            try:
                tracks = self._input_tracks(c, name)
                changed = changed or any(tracks[t] != on for t, on in flags.items())
            except ObsError:
                changed = True
            c.request("SetInputAudioTracks", {"inputName": name, "inputAudioTracks": flags})
        moved, background = [], False
        split = True
        for name in sorted(n for n in names - own.keys() if n):
            try:                                        # a source without sound (picture, scene) answers an error
                tracks = self._input_tracks(c, name)
            except ObsError as e:
                split = split and _soundless(e)
                continue
            background = True
            want = {"2": False, "3": False, "4": False, "5": True}
            if any(bool(tracks.get(t)) != on for t, on in want.items()):
                try:
                    c.request("SetInputAudioTracks", {"inputName": name, "inputAudioTracks": want})
                    moved.append(name)
                except ObsError as e:                   # FSC-0021: it stays on the game's, Discord's or the mic's track
                    split = False
                    log.info("OBS: Tonquelle nicht auf Spur 5 gelegt (%s)", e)
        if moved:
            log.info("OBS: %s", _("Auf Spur 5 (Hintergrund) statt bei Spiel/Discord/Mikrofon: {names}",
                                  names=", ".join(moved)))
        # 1.8.23: what a recording from now on has on its own track and switched on – the clip editor tells
        # "no source" apart from "recorded but silent"
        routed = {key for key in ("dbd", "discord") if getattr(self.cfg, "audio_" + key)}
        if self.cfg.audio_mic and any(k == "mic" for k, _n in others):
            routed.add("mic")
        if background:
            routed.add("other")
        mode, rec_tracks = self._profile_tracks(c)
        self._own_sound, self._routed, self._split = own, routed, split
        if split:
            self._steady = before if not (changed or moved) else None
            self._look_done(rec_track_mask(mode, rec_tracks))
        hint = profile_hint(mode, rec_tracks)
        if hint:
            log.info("OBS: %s", hint)
            self._say(hint, False)
        return hint

    @staticmethod
    def _profile(c: ObsClient, category: str, name: str) -> str:
        d = c.request("GetProfileParameter", {"parameterCategory": category, "parameterName": name})
        value = d.get("parameterValue")
        if value is None:
            value = d.get("defaultParameterValue")
        return "" if value is None else str(value)

    def _profile_tracks(self, c: ObsClient) -> tuple:
        """(output mode, the audio tracks its recordings get) as the profile says. FSC-0100: the simple mode goes by its own tick
        boxes only with a quality of its own – with the stream's, without loss, and in an FLV it writes one: ""."""
        mode, tracks = self._profile(c, "Output", "Mode"), self._profile(c, "AdvOut", "RecTracks")
        if mode.strip().lower() != "simple":
            return mode, tracks
        quality, form = (self._profile(c, "SimpleOutput", n).strip().lower() for n in ("RecQuality", "RecFormat2"))
        plain = quality in ("", "stream", "lossless") or form == "flv"
        return mode, "" if plain else self._profile(c, "SimpleOutput", "RecTracks")

    def _written_tracks(self, c: ObsClient) -> int:
        """FSC-0021: the audio tracks OBS writes as its profile stands now (rec_track_mask; asked when a recording starts and
        ended – the user may have changed them since the sources were set up), 0 = not known: a source of ours is not on
        its tracks, another one lies on the game's, Discord's or the microphone's, OBS did not answer in LOOK_S or
        not as expected. Only reads. Whatever goes wrong here is no error – a recording starts and ends all the same; a
        connection that was cut short is closed (who needs it opens it again). Not asked while quitting.
        FSC-0099: a source that names them itself is taken at its word (ObsSource.tracks)."""
        said = self._source.tracks(c)
        if said is not None:
            return said
        mask = 0
        if self._routed is not None and self._split and not self._quitting:
            try:
                c.limit(LOOK_S)
                mask = self._read_tracks(c)
                c.limit(None)
            except Exception as e:                      # an answer of another shape too
                log.info("OBS: Tonspuren nicht geprüft (%s)", e.__class__.__name__)
                c.limit(None)
                if isinstance(e, ObsError) and e.code is None:
                    c.close()
        self._look_done(mask)
        return mask

    def _read_tracks(self, c: ObsClient) -> int:
        mask = rec_track_mask(*self._profile_tracks(c))
        names = {i["inputName"] for i in c.request("GetInputList")["inputs"]} if mask else set()
        if not names or not self._own_sound.keys() <= names:
            return 0
        for name in sorted(names):
            own = self._own_sound.get(name)
            try:
                tracks = self._input_tracks(c, name)
            except ObsError as e:
                if own is None and _soundless(e):
                    continue
                raise
            if any(tracks[t] != on for t, on in own.items()) if own else any(tracks[t] for t in ("2", "3", "4")):
                return 0
        return mask

    def _look_done(self, mask: int):
        """FSC-0021: a look at the tracks found ``mask`` (0: not as we set them, or not known)."""
        if not mask:
            self._steady = None
        elif self._steady is None or self._steady[1] != mask:
            self._steady = (time.monotonic(), mask)

    def _sure_for(self, moment: float) -> float:
        """FSC-0021: how many seconds before ``moment`` (time.monotonic) the tracks are known for."""
        return max(0.0, moment - self._steady[0]) if self._steady is not None else 0.0

    @staticmethod
    def _reaches(path: str, seconds: float, run=None) -> bool:
        """FSC-0021: the replay ``path`` holds nothing older than ``seconds`` before it was saved – what is known of the
        tracks says nothing about the sound from before. False when its length cannot be read."""
        ffmpeg = ffmpeg_exe()
        length = media_duration(path, ffmpeg, run) if ffmpeg else None
        return length is not None and length + BUFFER_SLACK_S <= seconds

    def _must_end(self) -> bool:
        """1.62.9: the program was quit, and an instant clip under way has had its last moment."""
        return self._leaving.is_set() and time.monotonic() > self._left_at + CLIP_QUIT_S

    def _waited_enough(self, seconds: float) -> bool:
        """A clip still waits for OBS after ``seconds`` (save_buffer): the program is quit, or a recording is to begin or to end – that
        waits for this thread, so no longer than a round waits for the seconds before it."""
        return self._must_end() or seconds >= REPLAY_START and any(
            cmd in ("start", "early", "stop", "rec_start", "rec_stop") for cmd, _arg in list(self.cmds.queue))

    @classmethod
    def _cut_clip(cls, ffmpeg, clips, name, args, run, wait_on=None) -> tuple[str | None, float]:
        """What ffmpeg makes of ``args`` as the clip ``name`` (or the next free one) in ``clips``, and how long it is; None
        when it failed – also when it has no length: ffmpeg ends with 0 for a file nobody can play, too. A clip somebody
        holds just now stays in the folder it was cut in (_name_clip): it is the clip all the same.
        FSC-0049: ffmpeg never writes over a file (-n, docs/regeln/obs.md) – with -n alone it leaves a file that took
        the name meanwhile and ends with 0, as after a cut. So it writes into a new folder of this call's own: what is
        in there is this cut, and only that gets the clip's name or is removed."""
        own = fsops.tmp_name(os.path.join(clips, "cut"))
        try:
            os.mkdir(own)
        except OSError as e:
            log.info("ffmpeg: kein Platz für den Sofort-Clip angelegt (%s %s)", type(e).__name__, e.errno)
            return None, 0.0
        part, out, err, length = os.path.join(own, name), None, b"", None
        try:
            rc, err = run([ffmpeg, "-hide_banner", "-loglevel", "error", "-n", *args, "-avoid_negative_ts", "make_zero",
                           "-movflags", "+faststart", "-f", "mp4", part])
            if rc == 0 and not _left_alone(err) and os.path.exists(part) and os.path.getsize(part) > 0:
                length = media_duration(part, ffmpeg, run, timeout=CLIP_LOOK_S)
            if length:                                       # 0.0: nothing to play either
                out = cls._move_new(part, clips, name, NAME_TRIES, wait_on)
            if out is None:
                log.info("ffmpeg: Sofort-Clip nicht geschnitten (%s): %s", rc, tail(err, 300))
        finally:
            try:
                if out is None and not _left_alone(err) and os.path.lexists(part):
                    fsops.delete_inside(clips, part)
                if out != part:
                    os.rmdir(own)                            # only when empty
            except OSError as e:
                log.info("ffmpeg: Rest des Sofort-Clips nicht gelöscht (%s)", type(e).__name__)
        return out, length or 0.0

    @staticmethod
    def _which(path) -> str:
        try:
            return fsops.identity(os.stat(path))
        except OSError:
            return NOT_SEEN

    def _name_clip(self, part, clips, entry, said, folder, was):
        """The clip ``part``, cut a while ago and held by somebody then, gets its name now, or later. A program that ends before
        leaves it to the next one (recindex.settle_parts). ``was``: which file was cut (_which) – another one is not entered as it."""
        at, now = filekey.place_at(folder), self._which(part)
        out = self._move_new(part, clips, os.path.basename(part), 1, self._wait_on)
        if out == part and os.path.lexists(part):
            self._later(lambda: self._name_clip(part, clips, entry, said, folder, was))
            return
        PARTS_WRITING.discard(part_key(part))
        if out == part:                                      # gone, or its drive is
            return
        key = filekey.of_clip(out, at)
        if now != was:
            key = replace(key, ident=was)
        try:
            os.rmdir(os.path.dirname(part))
        except OSError as e:
            log.info("ffmpeg: Rest des Sofort-Clips nicht gelöscht (%s)", type(e).__name__)
        self._clip_there(out, key, entry, said)

    def _clip_there(self, out, key, entry, said):
        """``key``: of ``out`` (filekey), None when it did not get into Clips/."""
        if key is not None:                               # 1.8.13: into the clips list with its round
            # FSC-0133: from here into the folder chosen for clips, when nothing runs
            self._add_clip({**entry, "move": dict(farmmove.WAIT)} if self.clip_moves.home else entry, key)
        self._post("clip", ok=True, file=os.path.basename(out), path=out, key=key, **said)
        self._look_at_space(force=True)

    # ---- 1.6: F8 instant clip
    def _instant_clip(self, meta):
        """Save OBS's replay buffer, keep its last clip_s seconds as Clips/<name>.mp4 (ffmpeg, stream copy). The
        saved replay is our own file (made by our request, path from OBS): it is removed once the clip exists;
        without ffmpeg, or when the cut fails, it is moved into Clips as it is – "whole" in the message: longer than
        what was asked for, so the user is told and it is never uploaded by itself. So is a cut that is much longer (ffmpeg
        does not find the end of a buffer without a length and takes all of it), and one of a buffer that was another file
        by the end of the cut; that other file is neither moved nor removed."""
        if not (self.cfg.on and self.cfg.instant):
            return
        folder = self.folder()
        if folder is None:
            self._post("clip", ok=False, why=_("Aufnahme-Laufwerk nicht angeschlossen"))
            return
        if BUFFER not in self._source.can:
            self._post("clip", ok=False, why=_("mit dieser Aufnahme gibt es keine Sofort-Clips"))
            return
        try:
            c = self._source.open()
        except ObsError as e:                             # 1.8.32: F8 always gets an answer
            self._post("clip", ok=False, why=cause_of(e))
            raise
        try:
            state = self._buffer_state(c)
            if state is None and not by_itself(self):     # 1.8.32 (user's log: "Replay buffer is not available")
                self._post("clip", ok=False, why=BUFFER_HINT())
                self._say(BUFFER_HINT(), False)
                return
            if not state:
                self._post("clip", ok=False, why=words(self, "Wiederholungspuffer in OBS läuft nicht"))
                return
            asked, saved = time.time(), time.monotonic()
            src = self._save_replay(c)
            mask = self._saved_tracks(c)
            if mask is None:
                mask = self._written_tracks(c)
        except ObsError as e:
            self._post("clip", ok=False, why=cause_of(e))
            raise
        finally:
            c.close()
        if not src or not os.path.exists(src) or not obs_file(src, inside=folder, since=asked):
            self._post("clip", ok=False, why=words(self, "OBS hat den Puffer nicht gespeichert"))
            return
        clips = os.path.join(folder, CLIPS_DIR)
        os.makedirs(clips, exist_ok=True)
        who = meta.get("killer") or {"killer": "Killer", "survivor": "Survivor"}.get(meta.get("role") or "", "")
        name = file_name(time.time(), meta.get("label") or _("Clip"), who, "", " " + _("(Sofort-Clip)"))
        ffmpeg = ffmpeg_exe()
        out, mix, seconds, whole, layout, known = None, False, int(self.cfg.clip_s), False, 0, 0
        key, at = None, filekey.place_at(folder)
        whole_ok = not isinstance(mask, Named)           # FSC-0099: what is off never lies among the clips, uncut either
        told = True                                      # … and a clip without the sound that was wanted does not cost the buffer
        run = functools.partial(_run, stop=self._must_end)
        read = _idents(src)
        if ffmpeg:
            # the sources of Config.clip_sources mixed from the buffer file's own tracks as the first track, the tracks
            # themselves behind it; ``mix`` (FSC-0021): that is certain – the file has the tracks OBS writes, and they
            # are known for as long as the buffer reaches back (a single track only when no source is left out), or no
            # source is chosen and the clip has no sound. FSC-0076: what is not that certain cannot leave a source out (told_apart)
            wanted = chosen_for(self.cfg.clip_sources, mask)
            n = audio_tracks(src, ffmpeg, run, unread=-1)
            known = mask if isinstance(mask, Named) or tracks_known(n, mask) and self._reaches(src, self._sure_for(saved), run) else 0
            maps, codec = clip_sound_args(n, wanted, mask if set(SOURCES) <= set(wanted) else known)
            layout = clip_tracks(n, wanted, known)
            mix = clip_certain(n, wanted, known)
            whole_ok = whole_fits(n, wanted, known)
            told = not isinstance(known, Named) or known.fits(n) or not set(EVERY_SOURCE) & set(wanted)
            out, length = self._cut_clip(ffmpeg, clips, name + ".mp4",
                                         ["-sseof", f"-{seconds}", *media_input(src), *maps, *codec], run, self._wait_on)
            if out is not None and os.path.dirname(out) == clips:
                key = filekey.of_clip(out, at)
        most = seconds + BUFFER_SLACK_S
        look = None                                      # how long the buffer is (not worth a wait when the program ends)
        if ffmpeg and not self._leaving.is_set() and (out is None or length > most):
            look = media_duration(src, ffmpeg, run, timeout=CLIP_LOOK_S)
        if out is None:
            length = look or 0.0
        same = None not in read and _idents(src) == read         # after the look, right before anything is done with it
        if not same:
            log.warning("Sofort-Clip: Die Puffer-Datei hat sich beim Schneiden geändert – sie bleibt, wo sie ist")
        if out is not None:
            if look is not None:
                most += KEY_GAP_S                        # it began at the key frame before; else at none we know of
            if not same or length > most:
                log.info("Sofort-Clip: %.0f s statt %d s", length, seconds)
                whole, mix, seconds = True, mix and same, int(length)           # (by hand it goes up: that asks for the mix)
            # CR-007: the buffer file goes only from our recordings folder, through the checked primitive – never a
            # raw delete of a path the local peer named
            if (told and folder and _inside(src, folder) and obs_file(src, inside=folder, since=asked, strict=True)
                    and same and _idents(src) == read):                         # … and only the file that was cut
                try:
                    fsops.delete_inside(folder, src)
                except OSError as e:                     # 1.57.58: said, not swallowed (exFAT: every one failed)
                    log.warning("Sofort-Clip: Puffer-Datei nicht gelöscht: %s %s", type(e).__name__, e.errno)
        elif not same or not whole_ok:                   # not cut, and what lies there now is not the buffer, or no clip
            self._post("clip", ok=False, why=_("Clip nicht geschnitten") if told else
                       _("Der ganze Puffer ist behalten: {file}", file=os.path.basename(src)))
            return
        else:                                            # no ffmpeg / cut failed: the whole buffer is the clip
            whole, mix, seconds, layout = True, False, int(length), known
            out = (self._move_new(src, clips, name + (os.path.splitext(src)[1] or ".mkv"), wait_on=self._wait_on)
                   if obs_file(src, inside=folder, since=asked, strict=True) else src)
            key = filekey.of_clip(out, at) if os.path.dirname(out) == clips else None
        own = isinstance(layout, Named)
        quiet = isinstance(layout, Behind) or own and layout.fits(0) and not mix
        entry = {"t": time.time(), "kind": "instant", "seconds": float(seconds), "mix": mix, "tracks": 0 if own else int(layout),
                 "quiet": quiet, **({"own": list(layout)} if own else {}),
                 **{k: meta[k] for k in ("source", "map_id", "label", "role", "killer", "farming") if k in meta}}
        said = dict(seconds=seconds, whole=whole, label=meta.get("label") or "", role=meta.get("role") or "",
                    killer=meta.get("killer") or "", source=float(meta.get("source") or 0.0), mix=mix,   # 1.10: the YouTube title
                    **({"quiet": True, **({"own": True} if own else {})} if quiet else {}),
                    **({} if told else {"kept": os.path.basename(src)}))
        if os.path.dirname(os.path.dirname(out)) == clips:         # cut, and held by somebody just now
            log.info("Sofort-Clip: geschnitten, der Name folgt, sobald die Datei frei ist")
            PARTS_WRITING.add(part_key(out))
            was = self._which(out)
            self._later(lambda: self._name_clip(out, clips, entry, said, folder, was))
            return
        self._clip_there(out, key, entry, said)
