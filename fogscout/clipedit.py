"""Clip editor, the ffmpeg side (1.5.1, user's wish: "direkt im Programm bearbeiten wie in Medal"). Pure
functions and small threads around the ffmpeg binary of imageio-ffmpeg (``obsrec.ffmpeg_exe``) – no Qt here,
so it is testable without a window. Nothing touches the game; only the recording files the user chose.

Qt Multimedia was tried and works, but lives in PySide6-Addons (175 MB, with Qt WebEngine/Chromium inside) –
not worth it for a preview: ffmpeg decodes single frames in ~40 ms (scrubbing) and streams scaled frames for
playback; the sound of the clip is played by Windows (winsound) from a temporary WAV of the same stretch.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import re
import subprocess
import tempfile
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field, replace

from . import filekey, fsops
from .diagnose import tail
from .encoders import Encoding
from .i18n import _
from .imageedit import pixel_cells, too_flat
from .obsrec import (AUDIO_STREAM_RE, CLIPS_DIR as _CLIPS_DIR, NAME_CHARS, Named, PART_EXT, PARTS_WRITING, TRACK_TITLE, audio_graph,
                     ffmpeg_exe, media_input, part_key)
from .pictures import open_picture

PREVIEW_H = 540                  # px: frames for the preview picture
THUMB_H = 54                     # px: pictures of the timeline strip
THUMBS = 24                      # pictures along the strip
THUMB_WORKERS = max(4, min(12, (os.cpu_count() or 4) // 2))   # 1.8.3: key-frame seeks for the strip running at
#                                  once – 1.57.167: by the cores (measured 3440×1440, 24 threads: 4 → 2.7 s, 12 → 1.5 s)
STRIP_FIRST_S = 20.0             # 1.57.167: the whole-file readers (levels, waveform) wait this long at most for the strip
THUMB_SRC_H = 108                # 1.12.6: pictures of the strip fetched this tall – they show the game part only
CONTENT_DARK = 24                # 1.12.6, black borders of a recording: brightest colour at most this (H.264 black ≈ 0–16)
CONTENT_SHARE = 0.01             # a row/column holds picture from 1 % of its pixels on
CONTENT_MARGIN = 0.03            # a border from 3 % of the width/height on (less: compression noise, nothing to gain)
CONTENT_SKEW = 0.02              # both borders of an axis alike within 2 % – a centred picture
CONTENT_FRAMES = 6               # pictures with anything in them before borders are trusted
CONTENT_MIN = 0.3                # a game part smaller than this share of the recording is no border case
CONTENT_SLACK = 0.02             # refine_box: how far a side may move on the sharper picture
FPS_CAP = 30.0                   # playback: at most this many frames a second (preview, not the file)
SIZE_RE = re.compile(rb"Video: .*?, (\d{2,5})x(\d{2,5})")
FPS_RE = re.compile(rb"(\d+(?:\.\d+)?) fps")
KIND_RE = re.compile(rb"^Input #0, ([\w-]+)", re.M)                # the first name of the kind ffmpeg read the file as
DURATION_RE = re.compile(rb"Duration: (\d+):(\d\d):(\d\d(?:\.\d+)?)")
CLIPS_DIR = _CLIPS_DIR         # one place for the folder name (obsrec)
CENSOR_STYLES = ("pixel", "blur", "black", "retouch")   # 1.7.2: how a censored area looks; 1.7.3 retouch = delogo
EDGE_PX = 2                                # delogo refuses a box that touches the frame edge: keep this far away
NAMES_BOX = (0.084, 0.375, 0.18, 0.345)    # the names in DBD's survivor list on the left (the own one too), as
                                           # fractions of the 16:9 game picture – 1.62.11 (user: the top name stayed
                                           # readable; "Charakter Bilder dürfen drin bleiben"): the four rows as
                                           # loadouts.HUD_LIST measures them (≈ 40–69 % of the height) and a little
                                           # room, from the portraits' right edge on (loadouts.HUD_NAME); before
                                           # 50–82 % of the height from the left edge, which missed the first row
OLD_NAMES_BOX = (0.004, 0.50, 0.26, 0.32)  # the box until 1.62.10 – renewed_boxes replaces a remembered one
MODES = ("copy", "exact", "discord", "gif", "shorts")   # 1.20: shorts = 1080×1920 for YouTube Shorts / TikTok   # key frames, no re-encoding / frame exact / 1.6.1: fits a size
                                              # (Discord) / 1.12: an animated GIF (no sound)
TARGETS_MB = (10, 25, 50, 500)  # 1.6.1: Discord's upload limits (free 10 MB, Nitro Basic 50, Nitro 500)
DEFAULT_TARGET_MB = 10
MAX_VIDEO_KBPS = 20000          # FSC-0080: room for more makes a short clip only larger (10 s for 500 MB: 95 MB from 25)
# FSC-0080 „Wofür?“: what a clip is exported for → (mode, target in MB or None)
PURPOSES = {"discord": ("discord", 10), "nitro": ("discord", 500), "youtube": ("exact", None), "short": ("shorts", None),
            "fast": ("copy", None), "exact": ("exact", None), "discord25": ("discord", 25), "discord50": ("discord", 50),
            "gif": ("gif", None)}
AUDIO_KBPS = 96                 # sound of a size-fitted clip
SIZE_MARGIN = 0.90              # aim this far below the limit (container overhead, rate control)
MIN_VIDEO_KBPS = 150            # discord_plan never goes below this picture rate
MUXERS = {".mp4": "mp4", ".mkv": "matroska", ".mov": "mov", ".webm": "webm", ".flv": "flv", ".gif": "gif"}
PUBLISH_TRIES = 5               # renaming the finished clip: a virus scanner may hold a new file for a moment (Windows)
NO_COPY_EXTS = (".gif",)        # pictures that cannot be stream-copied into an mp4 clip (the editor's own GIFs)


@dataclass
class Info:
    duration: float = 0.0
    width: int = 0
    height: int = 0
    fps: float = 30.0
    audio_tracks: int = 0           # 1.8.5: OBS writes track 2 (without Discord) when set up for it
    kind: str = ""                  # 1.62: what ffmpeg read it as ("matroska", "mov") – obsrec.media_input
    mask: int = 0                   # FSC-0076: the OBS tracks its audio tracks are (obsrec.track_sources); export sets it
    titles: tuple = ()              # FSC-0099: what the file itself calls its audio tracks, when Fog Scout named them all
    stamp: tuple = field(default=(), compare=False, repr=False)     # FSC-0107: (size, mtime_ns) of the file it is of

    @property
    def ok(self) -> bool:
        return self.duration > 0 and self.width > 0 and self.height > 0


def _flags() -> int:
    return getattr(subprocess, "CREATE_NO_WINDOW", 0)


STREAM_RE = re.compile(rb"Stream #")
TITLE_RE = re.compile(rb"\n\s+(?:title|handler_name)\s*: " + re.escape(TRACK_TITLE.encode("ascii")) + rb"([a-z]+)\r?\n")
PROBE_KEPT = 16                     # 1.12.3: probe results kept (preview, then the big editor of the same file)
_PROBED = OrderedDict()             # (path, size, mtime_ns) -> Info
_PROBED_LOCK = threading.Lock()


def probe(path: str, ffmpeg: str | None = None) -> Info:
    """Length, picture size and frame rate from ``ffmpeg -i`` (imageio-ffmpeg ships no ffprobe). 1.12.3: the result of
    an unchanged file (same size and time) is kept – a copy each call, so a caller may change it."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg:
        return Info()
    try:
        st = os.stat(path)
        key = (os.path.abspath(path), st.st_size, st.st_mtime_ns)
    except OSError:
        key = None
    with _PROBED_LOCK:
        if key in _PROBED:
            _PROBED.move_to_end(key)
            return replace(_PROBED[key])
    info = _probe(path, ffmpeg)
    if key is not None and info.ok:
        info.stamp = key[1:]
        with _PROBED_LOCK:
            _PROBED[key] = replace(info)
            while len(_PROBED) > PROBE_KEPT:
                _PROBED.popitem(last=False)
    return info


def _other_format(path: str, info: Info, ffmpeg: str) -> bool:
    """FSC-0107: another file lies there since ``info`` was read, with pictures of another size – pressed into the old one they
    would show the names beside their boxes."""
    try:
        st = os.stat(path)
    except OSError:
        return False
    if not info.stamp or info.stamp == (st.st_size, st.st_mtime_ns):
        return False
    now = probe(path, ffmpeg)
    return now.ok and (now.width, now.height) != (info.width, info.height)


def _probe(path: str, ffmpeg: str) -> Info:
    try:
        p = subprocess.run([ffmpeg, "-hide_banner", *media_input(path)], stdin=subprocess.DEVNULL,
                           stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30, creationflags=_flags())
    except (OSError, subprocess.TimeoutExpired):
        return Info()
    err = p.stderr or b""
    info = Info()
    m = KIND_RE.search(err)
    if m:
        info.kind = m.group(1).decode("ascii")
    m = DURATION_RE.search(err)
    if m:
        info.duration = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    m = SIZE_RE.search(err)
    if m:
        info.width, info.height = int(m.group(1)), int(m.group(2))
    info.audio_tracks = len(AUDIO_STREAM_RE.findall(err))
    info.titles = _track_titles(err)
    m = FPS_RE.search(err)
    if m:
        info.fps = float(m.group(1)) or 30.0
    return info


def _track_titles(err: bytes) -> tuple:
    """The names after TRACK_TITLE of the audio tracks in ffmpeg's summary ``err`` (a title in MKV, the handler in MP4); () when
    none has one, a Named that says nothing when only some have: a recording without OBS, but not known which track is whose."""
    found = [TITLE_RE.search(s) for s in STREAM_RE.split(err)[1:] if AUDIO_STREAM_RE.match(b"Stream #" + s)]
    return tuple(m.group(1).decode("ascii") for m in found) if all(found) else Named() if any(found) else ()


def scaled(info: Info, height: int) -> tuple[int, int]:
    """Preview size: ``height`` tall, width even (ffmpeg's scale=-2)."""
    if not info.ok:
        return 16 * height // 9 // 2 * 2, height
    h = min(height, info.height)
    return max(2, round(info.width * h / info.height / 2) * 2), h


SILENT_DB = -60.0                # 1.8.18: a track whose loudest moment stays below this held nothing (silence ≈ -91)
LEVEL_RE = re.compile(rb"\[volumedetect@t(\d+) @ [^\]]*\] max_volume: (-?[\d.]+|-inf) dB")


CANCEL_POLL_S = 0.2               # 1.16.2: how often a cancellable ffmpeg run looks whether it should stop


# 1.50.6 (review): an export was ended after a fixed hour (a cut after 30 min) whatever its length – a long recording
# encoded on the CPU (a recording by hand runs up to four hours) failed with nothing saved. The limit only guards
# against an ffmpeg that hangs: it grows with the length of the result.
EXPORT_MIN_S = 3600.0
EXPORT_PER_SECOND = 8.0           # seconds allowed per second of the result (a slow CPU, 1440p ultrawide, filters)


def export_timeout(seconds: float) -> float:
    """How long one ffmpeg run of an export may take for a result ``seconds`` long."""
    try:
        seconds = float(seconds or 0.0)
    except (TypeError, ValueError):
        seconds = 0.0
    return max(EXPORT_MIN_S, seconds * EXPORT_PER_SECOND)


def _run_cancellable(cmd, timeout: float, cancel=None, stdout: bool = False, stderr: bool = False):
    """1.16.2 (A16): like subprocess.run, but also ends when ``cancel`` (threading.Event) is set – the editor was
    closed: the ffmpeg is killed and reaped at once instead of running on for up to ``timeout``. (stdout, stderr)
    as bytes (None where not wanted), or None: cancelled, too slow or not startable."""
    try:
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE if stdout else subprocess.DEVNULL,
                             stderr=subprocess.PIPE if stderr else subprocess.DEVNULL, creationflags=_flags())
    except OSError:
        return None
    end = time.monotonic() + timeout
    try:
        while True:
            try:
                return p.communicate(timeout=CANCEL_POLL_S)    # retried after a timeout without losing output
            except subprocess.TimeoutExpired:
                if (cancel is not None and cancel.is_set()) or time.monotonic() >= end:
                    return None
    finally:
        if p.poll() is None:
            p.kill()
            try:
                p.communicate(timeout=5)
            except (OSError, ValueError, subprocess.TimeoutExpired):
                pass


ANALYSIS_DIR = os.path.join("cache", "analysis")   # 1.55.8: waveform/track_levels kept below the data folder
ANALYSIS_VERSION = 1             # raise when either computes something else (old entries are then never read again)
_ANALYSIS_PRUNED = set()         # cache folders pruned in this session (thumbs.prune, once)
_ANALYSIS_LOCK = threading.Lock()


def _analysis_file(cache_dir, path: str, kind: str, params) -> str | None:
    """1.55.8: the cache file of analysis ``kind`` of ``path`` – named by the file's quick fingerprint (size, first and
    last MiB: filehash.qfp), its mtime and ``params``: a changed recording never finds an old entry. None without a
    folder or when the file cannot be read."""
    if not cache_dir:
        return None
    from . import filehash
    try:
        st = os.stat(path)
        quick = filehash.qfp(path)
    except OSError:
        return None
    key = f"{kind}|{ANALYSIS_VERSION}|{quick}|{st.st_size}|{st.st_mtime_ns}|{params}"
    return os.path.join(cache_dir, f"{kind}-{hashlib.sha256(key.encode('utf-8')).hexdigest()[:32]}.json")


def _analysis_read(cache_dir, file: str | None, valid):
    """The cached value (its mtime refreshed – prune keeps what is used), None when there is none; a broken one
    (unreadable JSON, ``valid(data)`` false) is removed, so the analysis made anew takes its place."""
    if not file:
        return None
    try:
        with open(file, encoding="utf-8") as fh:
            data = json.load(fh)
        ok = valid(data)
    except FileNotFoundError:
        return None
    except (OSError, ValueError, TypeError):
        data, ok = None, False
    if not ok:
        try:
            fsops.delete_inside(cache_dir, file)
        except OSError:
            pass
        return None
    try:
        os.utime(file)
    except OSError:
        pass
    return data


def _analysis_write(cache_dir: str, file: str | None, data):
    """Keep ``data`` in ``file`` (a new file, never over another – the name already says what is in it); the folder
    is pruned once per session like the thumbnails (unused for thumbs.PRUNE_AFTER_S)."""
    if not file:
        return
    with _ANALYSIS_LOCK:
        first = cache_dir not in _ANALYSIS_PRUNED
        _ANALYSIS_PRUNED.add(cache_dir)
    try:
        if not fsops.plain_dir(cache_dir, 2):               # CR-4: cache/analysis through a link – not kept
            return
        if first:
            from .thumbs import prune
            prune(cache_dir, exts=(".json",))
        fsops.write_new(file, json.dumps(data, separators=(",", ":")).encode("utf-8"))
    except (OSError, ValueError):                       # exists already (another window), disk full: no cache
        pass


def track_levels(path: str, n_tracks: int, ffmpeg: str | None = None, timeout: float = 180, cancel=None,
                 cache_dir: str | None = None) -> dict:
    """1.8.18 (user: Discord never heard in the clips): the loudest moment of each audio track in dB {index:
    dB}, from one ffmpeg run over the sound only (seconds even for a long round) – which source OBS really
    recorded. {} without ffmpeg, with fewer than two tracks or on failure. 1.55.8: ``cache_dir`` = kept there
    (_analysis_file) – a recording opened again does not decode its sound once more."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg or n_tracks < 2:
        return {}
    file = _analysis_file(cache_dir, path, "levels", n_tracks)
    got = _analysis_read(cache_dir, file, lambda d: isinstance(d, dict) and len(d) == n_tracks
                         and all(isinstance(v, (int, float)) and int(k) >= 0 for k, v in d.items()))
    if got is not None:
        return {int(i): float(db) for i, db in got.items()}
    graph = ";".join(f"[0:a:{i}]volumedetect@t{i}" for i in range(n_tracks))
    got = _run_cancellable([ffmpeg, "-hide_banner", "-nostats", *media_input(path), "-vn", "-filter_complex", graph,
                            "-f", "null", "-"], timeout, cancel, stderr=True)
    if got is None:
        return {}
    levels = {int(i): float(db) for i, db in LEVEL_RE.findall(got[1] or b"")}
    if len(levels) == n_tracks:                         # every track measured (-inf = digital silence: JSON keeps it)
        _analysis_write(cache_dir, file, {str(i): db for i, db in levels.items()})
    return levels


def frame_at(path: str, t: float, height: int = PREVIEW_H, info: Info | None = None, ffmpeg: str | None = None,
             keyframe: bool = False, vf=None, size=None, run=None, held: bool = False):
    """One picture at second ``t`` as PIL image (RGB), or None. Seeks to the key frame before ``t`` and decodes
    up to it – about 40 ms for 1080p, more for 1440p and up to a key-frame interval of decoding (OBS: 2–4 s of
    frames, measured 70–190 ms at 1080p60). ``keyframe`` (1.8.3): only the key frame at or before ``t``, no decoding
    up to ``t`` – ~40 ms whatever the interval, the picture up to one interval early (strip, first look). Needs
    ``-fps_mode passthrough``: that frame carries a negative output timestamp, and the constant-rate default
    drops it unless a later frame follows – near the end of a file none does (measured: nothing came back).
    ``vf`` (1.19) = more filters on the scaled picture (a clip's effects: preview_filters); ``size`` (1.20) = the
    picture size those filters make (a short's canvas), else the scaled size. ``run(args) -> stdout bytes or None``
    (CR-018): who runs ffmpeg – a save job's, so quitting can stop it (default: here, at most 30 s). ``held``: the picture a
    still of the cut holds from ``t`` on – asked for in whole milliseconds, as the export does it."""
    from PIL import Image
    ffmpeg = ffmpeg or ffmpeg_exe()
    info = info or probe(path, ffmpeg)
    if not ffmpeg or not info.ok or _other_format(path, info, ffmpeg):
        return None
    w, h = scaled(info, height)
    ow, oh = size or (w, h)
    # one thread: a single key frame is all there is to decode, and ffmpeg took room for every core's – with 12 at once for the
    # strip (measured 2560x1440, 24 threads: 110 -> 63 MB each, and the strip 334 -> 299 ms; the same pictures)
    quick = ["-noaccurate_seek", "-skip_frame", "nokey", "-threads", "1"] if keyframe else []
    out = ["-an", "-fps_mode", "passthrough"] if keyframe else []
    at = f"{max(0.0, t):.3f}" if keyframe or held else f"{picture_seek(t, info.fps):.6f}"
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", *quick, "-ss", at, *media_input(path),
            *out, "-frames:v", "1", "-vf", ",".join([f"scale={w}:{h}", *(vf or ())]),
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    if run is None:
        def run(a):
            try:
                return subprocess.run(a, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                      timeout=30, creationflags=_flags()).stdout
            except (OSError, subprocess.TimeoutExpired):
                return None
    data = run(args)
    need = ow * oh * 3
    if not data or len(data) < need:
        return None
    return Image.frombytes("RGB", (ow, oh), data[:need])


BURST = 13                       # 1.40: pictures one scrub read decodes (the wanted one and the next/previous 12)


def frame_key(t: float, fps: float) -> int:
    """1.40: the picture frame_at gives for second ``t`` – the first at or after it (frames counted from 0)."""
    return max(0, math.ceil(round(float(t) * (fps or 30.0), 6)))


def picture_seek(t: float, fps: float) -> float:
    """What to tell ffmpeg for the picture ``frame_key(t)`` names: a second between it and the one before. ``t`` in whole
    milliseconds fell on either side of the picture's own second, depending on the file. Never further before ``t`` than a
    box reaches (BOX_EDGE_S)."""
    t = max(0.0, float(t))
    return max(t - 0.0015, (frame_key(t, fps) - 0.5) / fps, 0.0) if fps else t


def frames_from(path: str, t: float, n: int, height: int = PREVIEW_H, info: Info | None = None,
                ffmpeg: str | None = None, vf=None, size=None, stop=lambda: False):
    """1.40: up to ``n`` pictures in a row from second ``t`` on in one ffmpeg run, yielded as (frame key, image) as
    they are decoded – the first is frame_at(t)'s picture, the others what frame_at would give for the next seconds
    1/fps apart. The seek to the key frame is paid once: 13 pictures cost about 90 ms more than one (measured
    1440p60, key frame every 2 s), and the first comes as fast as frame_at's. ``-fps_mode passthrough``: the decoded
    pictures as they are – the constant-rate default repeats or drops one where the file's timestamps are rounded
    (ms in .mkv). ``stop()`` True ends it early."""
    from PIL import Image
    ffmpeg = ffmpeg or ffmpeg_exe()
    info = info or probe(path, ffmpeg)
    if not ffmpeg or not info.ok or n <= 0:
        return
    w, h = scaled(info, height)
    ow, oh = size or (w, h)
    need = ow * oh * 3
    first = frame_key(t, info.fps)
    try:
        proc = subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", f"{picture_seek(t, info.fps):.6f}",
                                 *media_input(path), "-an", "-fps_mode", "passthrough", "-frames:v", str(int(n)),
                                 "-vf", ",".join([f"scale={w}:{h}", *(vf or ())]), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                creationflags=_flags())
    except OSError:
        return
    try:
        for k in range(int(n)):
            if stop():
                return
            data = proc.stdout.read(need)
            if len(data) < need:
                return
            yield first + k, Image.frombytes("RGB", (ow, oh), data)
    finally:
        try:
            proc.kill()
        except OSError:
            pass
        try:
            proc.stdout.close()
            proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass


# 1.57.174 (audit): all strips together – a montage of 50 recordings started 49 strips with 4–12 ffmpeg each at once,
# and as many decoding the sound; one after the other they are as fast, and OBS keeps the drive
_STRIP_SLOTS = threading.BoundedSemaphore(THUMB_WORKERS)
_WAVE_SLOTS = threading.BoundedSemaphore(2)


def _strip_frame(stop, *args):
    with _STRIP_SLOTS:                   # closed while it waited: no ffmpeg any more (it held the recording open)
        return None if stop() else frame_at(*args)


def thumb_strip(path: str, times: list, height: int = THUMB_H, info: Info | None = None, ffmpeg: str | None = None,
                stop=lambda: False, workers: int = THUMB_WORKERS):
    """The pictures of the strip for ``times``, yielded as (index, image) in the order they finish. 1.8.3 (user:
    "das Laden optimieren"): ``workers`` key-frame seeks at once (frame_at(keyframe=True)) – the strip takes
    ~0.4 s whatever the length of the recording (measured 1080p60, 4 cores). 1.7.1 streamed it from one
    key-frame-only run over the whole file, which grew with its length (6 min: 1.7 s, 15 min: ~4.5 s). A picture
    may show the key frame up to one key-frame interval earlier (OBS: ~2–4 s), fine for a strip. ``stop()`` True
    ends it; a picture ffmpeg could not give is left out (the caller fetches it the exact way)."""
    from concurrent.futures import ThreadPoolExecutor, as_completed
    ffmpeg = ffmpeg or ffmpeg_exe()
    info = info or probe(path, ffmpeg)
    if not ffmpeg or not info.ok or len(times) < 2 or stop():
        return
    with ThreadPoolExecutor(max(1, int(workers)), thread_name_prefix="clip-thumb") as ex:
        jobs = {ex.submit(_strip_frame, stop, path, t, height, info, ffmpeg, True): i for i, t in enumerate(times)}
        for fut in as_completed(jobs):
            if stop():
                for other in jobs:
                    other.cancel()
                return
            img = fut.result()
            if img is not None:
                yield jobs[fut], img


# ---- 1.57.168: small pictures of every key frame – a jump shows the nearest one at once (qt_clip ClipBase._key_show)
SCRUB_H = 360                    # px: height of a key picture, shown until the exact one is read (1.57.169, measured
#                                  3440×1440, 310 key frames: 180/360/540 px all read in 2.2 s – 4.3/12.7/24.4 MB)
SCRUB_JPEG_Q = 75                # … kept as JPEG: ~40 KB each, in memory and in cache/analysis
SCRUB_WORKERS = 4                # ffmpeg runs at once, each over one stretch of the file (one decoding thread each)
SCRUB_NEAR_S = 8.0               # a key picture this much before the wanted moment still stands for it
KEYS_KEPT = 2                    # 1.57.173: entries before could hold a gap for good (a stretch that broke off)
SCRUB_MAX = 4000                 # key pictures kept of one file at most (a recording of hours: the first ones)
_PTS = re.compile(r"pts_time:\s*(-?\d+(?:\.\d+)?)")


def _key_run(path: str, start: float, seconds: float | None, w: int, h: int, ffmpeg: str, stop, whole=lambda: None):
    """One ffmpeg run over [start, start + seconds): every key frame as (its second, JPEG bytes), in file order.
    Only key frames are decoded (``-skip_frame nokey``, one thread: measured 3440×1440, 16 min, 310 key frames –
    10 s for the whole file whatever the thread count); the second of each comes from showinfo's line on stderr
    (``-copyts``: the file's own time also after a seek). ``whole()`` is called when ffmpeg came to the end of the
    stretch by itself – not when it broke off, was stopped or a picture had no second."""
    import io
    import queue
    from PIL import Image
    seek = (["-ss", f"{start:.3f}"] if start > 0 else []) + (["-t", f"{seconds:.3f}"] if seconds is not None else [])
    try:
        proc = subprocess.Popen([ffmpeg, "-hide_banner", "-nostats", "-loglevel", "info", "-skip_frame", "nokey",
                                 "-threads", "1", *seek, "-copyts", *media_input(path), "-an", "-fps_mode", "passthrough",
                                 "-vf", f"showinfo,scale={w}:{h}:flags=fast_bilinear", "-f", "rawvideo",
                                 "-pix_fmt", "rgb24", "-"],
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                creationflags=_flags())
    except OSError:
        return
    times = queue.Queue()

    def read_times():
        try:
            for line in proc.stderr:
                m = _PTS.search(line.decode("utf-8", "replace"))
                if m:
                    times.put(float(m.group(1)))
        except (OSError, ValueError):
            pass
        finally:                                 # closed here only: closed by the other thread while this one read it,
            try:                                 # Python itself crashed (access violation, CI and reproduced)
                proc.stderr.close()
            except OSError:
                pass
            times.put(None)
    threading.Thread(target=read_times, name="clip-keys-time", daemon=True).start()
    need = w * h * 3
    try:
        while not stop():
            data = proc.stdout.read(need)
            if len(data) < need:
                if not data and proc.wait(timeout=5) == 0:
                    whole()
                return
            try:
                t = times.get(timeout=10)
            except queue.Empty:
                return
            if t is None:
                return
            buf = io.BytesIO()
            Image.frombytes("RGB", (w, h), data).save(buf, "JPEG", quality=SCRUB_JPEG_Q)
            yield max(0.0, t), buf.getvalue()
    except subprocess.TimeoutExpired:
        pass
    finally:
        try:
            proc.kill()
        except OSError:
            pass
        try:
            proc.stdout.close()                  # stderr: its own thread, at the end the kill brings
        except OSError:
            pass
        try:
            proc.wait(timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass


def key_pictures(path: str, info: Info | None = None, ffmpeg: str | None = None, stop=lambda: False,
                 height: int = SCRUB_H, workers: int = SCRUB_WORKERS, whole=lambda: None):
    """1.57.168 (user: „Wenn ich irgendwo hinklicke braucht es eine weile bis es wechselt“ – measured: one ffmpeg run
    per jump never gets under ~0.3 s for 3440×1440, process start and opening the file alone 0.11 s): (second, JPEG
    bytes) of every key frame of the file, as they are read – ``workers`` runs, each over one stretch, so the whole
    file is through in a few seconds. Not in order; ``stop()`` True ends it. 1.57.173: ``whole()`` is called at the
    end when every stretch was read to its end – only then are these all key frames of the file."""
    import queue
    ffmpeg = ffmpeg or ffmpeg_exe()
    info = info or probe(path, ffmpeg)
    if not ffmpeg or not info.ok or info.duration <= 0 or stop():
        return
    w, h = scaled(info, height)
    n = max(1, min(int(workers), int(info.duration // 60) or 1))       # a short clip: one run
    step = info.duration / n
    out = queue.Queue()
    ended = []

    def run(i):
        try:
            for item in _key_run(path, i * step, step if i < n - 1 else None, w, h, ffmpeg, stop,
                                 lambda: ended.append(i)):
                out.put(item)
        finally:
            out.put(None)
    for i in range(n):
        threading.Thread(target=run, args=(i,), name="clip-keys", daemon=True).start()
    left = n
    while left:
        item = out.get()
        if item is None:
            left -= 1
        elif not stop():
            yield item
    if len(ended) == n and not stop():
        whole()


def keys_cached(cache_dir, path: str, height: int = SCRUB_H):
    """The key pictures of an earlier opening – ([seconds ascending], [JPEG bytes]) or None (no entry for this file
    as it is now, or not what keys_keep writes)."""
    import base64

    def valid(d):
        return (isinstance(d, dict) and isinstance(d.get("times"), list) and isinstance(d.get("pics"), list)
                and 0 < len(d["times"]) == len(d["pics"]) <= SCRUB_MAX
                and all(isinstance(t, (int, float)) and not isinstance(t, bool) and t >= 0 for t in d["times"])
                and all(a < b for a, b in zip(d["times"], d["times"][1:]))
                and all(isinstance(b, str) and len(b) < 400_000 for b in d["pics"]))
    data = _analysis_read(cache_dir, _analysis_file(cache_dir, path, "keys", f"{height}|{KEYS_KEPT}"), valid)
    if data is None:
        return None
    try:
        pics = [base64.b64decode(b, validate=True) for b in data["pics"]]
    except ValueError:
        return None
    if not all(b[:3] == b"\xff\xd8\xff" for b in pics):               # only JPEGs
        return None
    return [float(t) for t in data["times"]], pics


def keys_keep(cache_dir, path: str, times: list, pics: list, height: int = SCRUB_H):
    """Keep the key pictures of a file read to its end for the next opening."""
    import base64
    if not cache_dir or not times or len(times) != len(pics):
        return
    _analysis_write(cache_dir, _analysis_file(cache_dir, path, "keys", f"{height}|{KEYS_KEPT}"),
                    {"times": [round(float(t), 3) for t in times],
                     "pics": [base64.b64encode(b).decode("ascii") for b in pics]})


def key_before(times: list, t: float, near: float = SCRUB_NEAR_S) -> int | None:
    """Index of the last key picture at or before second ``t`` (``times`` ascending), None when there is none within
    ``near`` seconds – the picture at ``t`` follows from that key frame."""
    import bisect
    i = bisect.bisect_right(times, float(t) + 1e-6) - 1
    return i if i >= 0 and float(t) - times[i] <= near else None


STRIP_JPEG_Q = 82                # 1.57.110: quality of the strip pictures kept in cache/analysis


def strip_cached(cache_dir, path: str, n: int, height: int = THUMB_SRC_H):
    """1.57.110 (measured: the strip took ~0.9 s at every opening, the waveform and levels were kept already): the
    strip pictures and the game part (content_box fractions) of an earlier opening – ({index: PIL image}, box or
    None), or None when there is no complete entry for this file as it is now (_analysis_file: a changed recording
    never finds an old one)."""
    import base64
    import io

    def valid(d):
        return (isinstance(d, dict) and isinstance(d.get("thumbs"), list) and len(d["thumbs"]) == n
                and all(isinstance(t, str) for t in d["thumbs"]) and (d.get("box") is None or (
                    isinstance(d["box"], list) and len(d["box"]) == 4
                    and all(isinstance(v, (int, float)) and 0.0 <= v <= 1.0 for v in d["box"]))))
    file = _analysis_file(cache_dir, path, "strip", f"{n}|{height}")
    data = _analysis_read(cache_dir, file, valid)
    if data is None:
        return None
    try:
        pics = {}
        for i, b64 in enumerate(data["thumbs"]):
            img = open_picture(io.BytesIO(base64.b64decode(b64, validate=True)))
            if img.format != "JPEG" or img.width > 4 * height * 4 or img.height > height * 2:
                return None                                 # only what strip_keep writes: small JPEGs
            pics[i] = img.convert("RGB")
    except (ValueError, OSError):
        return None
    return pics, (tuple(data["box"]) if data.get("box") else None)


def strip_keep(cache_dir, path: str, n: int, pics: dict, box, height: int = THUMB_SRC_H):
    """Keep a complete strip (every index 0…n−1) and its game part for the next opening; an incomplete one is not
    kept (the missing pictures are fetched anew then)."""
    import base64
    import io
    if not cache_dir or sorted(pics) != list(range(n)):
        return
    out = []
    for i in range(n):
        buf = io.BytesIO()
        pics[i].convert("RGB").save(buf, "JPEG", quality=STRIP_JPEG_Q)
        out.append(base64.b64encode(buf.getvalue()).decode("ascii"))
    _analysis_write(cache_dir, _analysis_file(cache_dir, path, "strip", f"{n}|{height}"),
                    {"thumbs": out, "box": [round(float(v), 6) for v in box] if box else None})


def thumb_times(duration: float, n: int = THUMBS) -> list[float]:
    """Moments for the strip: the middle of n equal stretches."""
    n = max(1, n)
    return [duration * (i + 0.5) / n for i in range(n)]


def _lit(img, dark: int, share: float):
    """Rows and columns of ``img`` that hold picture: at least ``share`` of their pixels brighter than ``dark`` in
    any colour (a saturated red is dim as grey). numpy bool arrays, or None for a picture that is black all over."""
    import numpy as np
    a = np.asarray(img.convert("RGB")).max(axis=2) > dark
    if not a.any():
        return None
    return a.mean(axis=1) >= share, a.mean(axis=0) >= share


def _sides(lit) -> tuple:
    """(before, after) of the first and last True as fractions of the length: the empty share at each end."""
    import numpy as np
    on = np.flatnonzero(lit)
    return on[0] / len(lit), 1.0 - (on[-1] + 1) / len(lit)


def lit_sides(images, dark: int = CONTENT_DARK, share: float = CONTENT_SHARE) -> tuple | None:
    """What stays black on all of ``images`` together: (how many hold a picture at all, (top, bottom), (left, right)) as fractions
    of their size; None when nothing is lit. Pictures of another size than the first are left out. Pure."""
    rows = cols = None
    seen = 0
    shape = None
    for img in images:
        if img is None:
            continue
        if shape is None:
            shape = img.size
        elif img.size != shape:
            continue
        lit = _lit(img, dark, share)
        if lit is None:
            continue
        seen += 1
        rows = lit[0] if rows is None else rows | lit[0]
        cols = lit[1] if cols is None else cols | lit[1]
    if rows is None or not rows.any() or not cols.any():
        return None
    return seen, _sides(rows), _sides(cols)


def content_box(images, dark: int = CONTENT_DARK, share: float = CONTENT_SHARE, margin: float = CONTENT_MARGIN,
                skew: float = CONTENT_SKEW, frames: int = CONTENT_FRAMES):
    """1.12.6 (user's screenshot: the round small in a big black box, the strip in slivers): the part of the
    recording that holds the game when it has black borders, as fractions (x, y, w, h) – None without borders.
    From the strip's pictures together: a row or column belongs to the game when it holds picture in any of
    them (a dark corner of one moment is lit in another). Borders count only in pairs: both sides of an axis at
    least ``margin`` and alike within ``skew`` – a source centred in a bigger canvas (or DBD's 16:9 in a 21:9
    window) has even bars, a dark ceiling over a whole round would be one side only. Needs ``frames`` pictures
    with anything in them; pictures of another size are left out. Pure."""
    sides = lit_sides(images, dark, share)
    if sides is None or sides[0] < frames:
        return None

    def pair(a, b):
        return (a, b) if min(a, b) >= margin and abs(a - b) <= skew else (0.0, 0.0)

    top, bottom = pair(*sides[1])
    left, right = pair(*sides[2])
    w, h = 1.0 - left - right, 1.0 - top - bottom
    if not (left or top) or w < CONTENT_MIN or h < CONTENT_MIN:
        return None
    return left, top, w, h


def refine_box(box, img, dark: int = CONTENT_DARK, share: float = CONTENT_SHARE, slack: float = CONTENT_SLACK):
    """``box`` from content_box (small pictures: one of their pixels is ~13 px of a 1440p round) moved to the
    edges of one sharper picture ``img``: each side with a border goes to the first row/column of picture within
    ``slack`` of it, one more inwards – the outermost is blended with the black and would stay a thin dark line
    in the clip. A side without picture near it in this frame (dark there right now) stays where it was. Pure."""
    if not box or img is None:
        return box
    lit = _lit(img, dark, share)
    if lit is None:
        return box
    x, y, w, h = box
    edges = []
    for start, size, line in ((x, w, lit[1]), (y, h, lit[0])):
        n = len(line)
        if start <= 0:
            edges.append((start, size))
            continue
        near = int(slack * n) + 1
        lo, hi = int(start * n), int((start + size) * n)
        first = [i for i in range(max(0, lo - near), min(n, lo + near + 1)) if line[i]]
        last = [i for i in range(max(0, hi - near - 1), min(n, hi + near)) if line[i]]
        a = (first[0] + 1) / n if first else start
        b = last[-1] / n if last else start + size
        edges.append((a, b - a) if b - a >= CONTENT_MIN else (start, size))
    return edges[0][0], edges[1][0], edges[0][1], edges[1][1]


WAVE_PER_S = 20                  # 1.16: bins per second of the timeline's waveform
WAVE_RATE = 4000                 # samples per second ffmpeg decodes for it (200 per bin)


def waveform(path: str, duration: float, ffmpeg: str | None = None, per_s: int = WAVE_PER_S,
             timeout: float = 300, cancel=None, cache_dir: str | None = None) -> list:
    """1.16: the loudness along the recording for the timeline's audio track – the peak of each 1/``per_s`` s
    as 0…1 (the first audio track = OBS's full mix), [] when there is no sound or ffmpeg fails. One ffmpeg run that
    decodes the sound to mono at WAVE_RATE Hz (a 20-min round: 9.6 MB through the pipe, ~2 s). 1.55.8: ``cache_dir``
    = kept there (_analysis_file)."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg or duration <= 0:
        return []
    file = _analysis_file(cache_dir, path, "wave", f"{per_s}|{WAVE_RATE}")
    got = _analysis_read(cache_dir, file, lambda d: isinstance(d, list) and d
                         and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in d))
    if got is not None:
        return [float(v) for v in got]
    with _WAVE_SLOTS:
        bins = [] if cancel is not None and cancel.is_set() else _waveform(path, ffmpeg, per_s, timeout, cancel)
    if bins and not (cancel is not None and cancel.is_set()):
        _analysis_write(cache_dir, file, bins)
    return bins


def _waveform(path: str, ffmpeg: str, per_s: int, timeout: float, cancel) -> list:
    import numpy as np
    got = _run_cancellable([ffmpeg, "-hide_banner", "-loglevel", "error", *media_input(path), "-map", "0:a:0", "-vn",
                            "-ac", "1", "-ar", str(WAVE_RATE), "-f", "s16le", "-"], timeout, cancel, stdout=True)
    data = got[0] if got is not None else b""
    if len(data) < 2:
        return []
    samples = np.frombuffer(data[:len(data) // 2 * 2], dtype=np.int16).astype(np.float32)
    per_bin = max(1, WAVE_RATE // per_s)
    n = len(samples) // per_bin
    if n == 0:
        return []
    peaks = np.abs(samples[:n * per_bin].reshape(n, per_bin)).max(axis=1) / 32768.0
    top = float(peaks.max())
    if top > 0:
        peaks = np.minimum(1.0, peaks / max(top, 0.25))            # a quiet round still shows a shape
    return [round(float(v), 3) for v in peaks]


def fmt_pos(seconds: float) -> str:
    """m:ss.t for the editor (tenths matter when cutting)."""
    s = max(0.0, float(seconds))
    m, s = int(s // 60), s % 60
    return f"{m}:{s:04.1f}"


def clip_name(round_name: str, start: float, end: float) -> str:
    """'2026-10-17 21-40 Coal Tower – Nurse – Clip 3m12s-3m40s' (file name without extension)."""
    base = os.path.splitext(re.split(r"[\\/]", round_name)[-1])[0]        # a Windows path on any system

    def tag(t):
        return f"{int(t // 60)}m{int(t % 60):02d}s"
    return NAME_CHARS.sub("", f"{base} – Clip {tag(start)}-{tag(end)}")[:150]


def unique_path(folder: str, name: str, ext: str, taken=()) -> str:
    """A free name in ``folder``: no file, no file being written – and none of ``taken`` (CR-005: the targets of
    exports still waiting in the queue, whose files do not exist yet)."""
    taken = {os.path.normcase(os.path.abspath(p)) for p in taken}
    out = os.path.join(folder, name + ext)
    n = 2
    while os.path.exists(out) or os.path.exists(out + PART_EXT) \
            or os.path.normcase(os.path.abspath(out)) in taken:            # … nor one another save is writing
        out = os.path.join(folder, f"{name} ({n}){ext}")
        n += 1
    return out


MARK_MIN_S = 1.0                     # mark_spans: a stretch shorter than this (a mark at second 0) is no clip


def mark_spans(marks, clip_s: float, duration: float = 0.0) -> list:
    """(pure) "Marken als einzelne Clips speichern": the stretch of each F8 mark (seconds of the file) as
    (start, end) – the ``clip_s`` seconds up to the mark, as the F8 instant clip keeps the seconds before the key
    press; inside the file (``duration`` > 0), each mark once, in order, none shorter than MARK_MIN_S."""
    out, seen = [], set()
    for m in sorted(float(x) for x in marks or () if isinstance(x, (int, float)) and not isinstance(x, bool)):
        end = min(m, duration) if duration and duration > 0 else m
        start = max(0.0, end - max(0.0, float(clip_s)))
        key = (round(start, 1), round(end, 1))
        if end - start < MARK_MIN_S or key in seen:
            continue
        seen.add(key)
        out.append((start, end))
    return out


def cut_marks(path: str, spans, cdir: str, ffmpeg: str | None = None, run=None, cancel=None,
              progress=None, taken=None, keys: dict | None = None, sound=None) -> list:
    """One copy-mode ``cut`` per span of ``path`` into ``cdir``, named ``clip_name`` + ".mp4" – a span whose clip
    is there already (or being written) is skipped, so a second run makes only what is missing. ``cancel`` (a
    threading.Event) stops before the next cut; ``progress(done, total)`` after each span. Returns
    [(out, start, end, state, error)] with state "made" / "there" / "failed" (spans not reached are left out).
    ``taken()``: files other exports will write (1.57.174: waiting in the queue, they do not exist yet). ``keys``: gets the
    filekey of each clip made, as ``keys[out]``. ``sound``: as in cut."""
    done = []
    spans = list(spans)
    for i, (start, end) in enumerate(spans):
        if cancel is not None and cancel.is_set():
            break
        out = os.path.join(cdir, clip_name(path, start, end) + ".mp4")
        busy = {os.path.normcase(os.path.abspath(p)) for p in (taken() if taken is not None else ())}
        if os.path.exists(out) or os.path.exists(out + PART_EXT) or os.path.normcase(os.path.abspath(out)) in busy:
            done.append((out, start, end, "there", ""))
        else:
            at = filekey.clip_place(out)
            ok, err = cut(path, start, end, out, "copy", ffmpeg=ffmpeg, run=run, sound=sound)
            if ok and keys is not None:
                keys[out] = filekey.of_clip(out, at)
            done.append((out, start, end, "made" if ok else "failed", err))
        if progress is not None:
            progress(i + 1, len(spans))
    return done


def copyable(path: str) -> bool:
    """False for a source whose picture cannot be stream-copied into a clip (an animated GIF): "copy" re-encodes it
    like "exact" – the mp4 muxer has no tag for the gif codec, every save failed."""
    return os.path.splitext(path)[1].lower() not in NO_COPY_EXTS


def _writing(out: str) -> tuple[str, list]:
    """(file ffmpeg writes, its ``-f`` arguments): ``out`` + PART_EXT in ``out``'s format, renamed by _publish once
    ffmpeg succeeded; ``out`` itself for an extension without a known muxer."""
    fmt = MUXERS.get(os.path.splitext(out)[1].lower())
    return (out + PART_EXT, ["-f", fmt]) if fmt else (out, [])


def _remove(path: str):
    try:
        os.remove(path)
    except OSError:
        pass


def _publish(tmp: str, out: str) -> tuple[bool, str]:
    """The finished file gets its real name (only now does the clips list see it) – tried again for a moment
    before the encode is given up."""
    for attempt in range(PUBLISH_TRIES if tmp != out else 0):
        try:
            os.replace(tmp, out)
            break
        except OSError as e:
            if attempt == PUBLISH_TRIES - 1:
                _remove(tmp)
                return False, e.strerror or type(e).__name__
            time.sleep(0.2 * (attempt + 1))
    return True, ""


def cut(path: str, start: float, end: float, out: str, mode: str = "copy", ffmpeg: str | None = None,
        run=None, target_mb: float = DEFAULT_TARGET_MB, info: Info | None = None,
        retry: bool = True, censor=None, censor_style: str = "pixel", mix=None,
        encoding: Encoding | None = None, limit_mb: float | None = None, sound=None) -> tuple[bool, str]:
    """Write the stretch ``start``..``end`` of ``path`` to ``out``. "copy" = stream copy (seconds of work; the
    cut lands on the key frame before ``start``, so the clip may begin up to a few seconds early), "exact" =
    frame exact, picture re-encoded (x264 veryfast, CRF 18; a 30-s clip takes some seconds), sound as AAC;
    "discord" (1.6.1) = re-encoded to stay under ``target_mb`` (discord_plan picks rate, size, frame rate).
    ``censor`` (1.7.2): boxes to hide (fractions of the picture, see censor_graph) – needs the picture re-encoded,
    so "copy" becomes "exact" (as for a source that cannot be copied, see copyable). ``mix`` (1.8.6): {source:
    volume} over the recording's own audio tracks (obsrec.audio_graph) – one track as it is stays a stream copy,
    anything else re-encodes the sound (AAC), the picture stays as the mode says. ``encoding`` (1.15): the encoder,
    quality and picture height of a re-encoded clip (encoders.Encoding; None = x264 veryfast CRF 18 as before).
    ffmpeg writes ``out`` + PART_EXT, renamed to ``out`` once it succeeded. ``sound`` (FSC-0143): (map, codec arguments) of a
    plain copy instead of ``mix`` (obsrec.chosen_sound). Returns (ok, ffmpeg's last words on failure)."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg:
        return False, "ffmpeg fehlt"
    enc = encoding or Encoding()
    if mode == "discord" and enc.codec == "hevc":
        enc = replace(enc, codec="h264")                  # Discord's players do not show HEVC – H.264 for it
    start, end = max(0.0, float(start)), float(end)
    if end <= start:
        return False, "Ende vor Anfang"
    limit_mb = target_mb if limit_mb is None else limit_mb         # 1.57.193: the user's limit, also on the retry
    if mode == "discord" and discord_too_long(end - start, limit_mb):
        return False, discord_too_long(end - start, limit_mb)
    # CR-012 (code review): only the boxes that hide something in this stretch – one that ended before it made a
    # copy cut re-encode and flashed for a frame at its start (enable between 0 and 0)
    boxes = list(censor or ())
    if (info is None or not info.ok) and any(box_window(b) for b in boxes):    # their seconds need the recording's own rate
        info = probe(path, ffmpeg)
    fps = info.fps if info is not None and info.fps else 30.0
    censor = boxes_in(boxes, start, end, fps=fps)
    # 1.57.174 (audit): a copy begins at the key frame before ``start`` (and may run a few frames past ``end``) – it
    # showed what a box that ended there had hidden. With such a box the cut is frame exact, the box itself not needed.
    near = boxes_in(boxes, max(0.0, start - max(COPY_LEAD_S, KEY_FRAMES / fps + 5.0)), end + 1.0 - 1.0 / fps - BOX_EDGE_S,
                    fps=fps)                                       # (the picture after the end is within that second)
    if mode == "copy" and (censor or near or not copyable(path)):
        mode = "exact"
    if (censor or mix or (enc.height and mode == "exact")) and (info is None or not info.ok):
        info = probe(path, ffmpeg)
    if info is not None and info.ok:
        enc = enc.fit(info.width, info.height)                  # FSC-0080: a small picture – the CPU encodes, as in edit_graph
    flt, amap = audio_graph(info.audio_tracks if info else 0, mix, mask=info.mask if info else 0)
    try:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    except OSError as e:                                        # the drive is gone: an answer, not a dead thread
        return False, str(e)
    args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}",
            *media_input(path)]
    vf = ""
    if sound is not None and (mode != "copy" or mix):
        raise ValueError("sound: a plain copy only")
    if mode == "discord":
        kbps, h, fps = discord_plan(end - start, target_mb, info)
        vf = f"scale=-2:{h},fps={fps:g}"
        args += enc.video_args(kbps) + ["-c:a", "aac", "-b:a", f"{AUDIO_KBPS}k"]
    elif mode == "exact":
        th = enc.target_height(info.height if info is not None else 0)
        if th:
            vf = f"scale=-2:{th}"
        args += enc.video_args() + ["-c:a", "aac", "-b:a", "160k"]
    elif flt:                                                   # mixed sound: picture copied, sound re-encoded
        args += ["-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-avoid_negative_ts", "make_zero"]
    elif sound is not None:
        args += [*sound[0], *sound[1], "-avoid_negative_ts", "make_zero"]
    else:
        args += ["-c", "copy", "-avoid_negative_ts", "make_zero"]
    if mode != "copy":                                          # FSC-0080: ``-to`` alone lets a picture past the end in
        vf = trim_end(start, end) + ("," + vf if vf else "")
    graphs, vmap = [], "0:v:0"
    if censor:
        src, base, filled = "[0:v]", start, any(box_window(b) for b in censor)
        if filled:
            fill, base = without_gaps(round(start, 3), end, info.fps, round(start, 3))
            graphs.append(f"[0:v]{trim_end(start, end)},{fill}[vl]")
            src, vf = "[vl]", vf[len(trim_end(start, end)) + 1:]
        graphs.append(censor_graph(censor, censor_style, info.width, info.height, vf, src=src, base=base, fps=info.fps,
                                   filled=filled))
        vmap = "[vout]"
    elif vf:
        args += ["-vf", vf]
    if flt:
        graphs.append(flt)
    before = len(args)
    if sound is None and (censor or flt or amap != "0:a?"):
        # as without a filter one track goes into the clip, never all of the recording's
        args += ["-map", vmap] + (["-an"] if amap is None else ["-map", "0:a:0?" if amap == "0:a?" else amap])
    tmp, fmt = _writing(out)
    if fsops.foreign_name(tmp):          # 1.57.174 (audit): ffmpeg runs with -y and administrator rights – not onto a link
        return False, _("Unter dem Namen der neuen Datei steht eine Verknüpfung.")
    args += (["-movflags", "+faststart"] if out.lower().endswith(".mp4") else []) + fmt + [tmp]
    if run is None:
        def run(a):
            p = subprocess.run(a, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               timeout=export_timeout(end - start), creationflags=_flags())
            return p.returncode, p.stderr or b""
    key, tmpdir = part_key(tmp), ""
    PARTS_WRITING.add(key)                                      # obsrec.settle_parts leaves it alone meanwhile
    try:
        if graphs:
            filters = ["-filter_complex", ";".join(graphs)]
            if long_filters(filters[1], args):                  # FSC-0045: some 200 boxes
                tmpdir = tempfile.mkdtemp(prefix="dbdms-edit-")
                filters = filters_file(tmpdir, filters[1])
            args[before:before] = filters
        rc, err = run(args)
    except (OSError, subprocess.TimeoutExpired) as e:
        rc, err = 1, cannot_start(e).encode()
    finally:
        PARTS_WRITING.discard(key)
        _drop_dir(tmpdir)
    ok = rc == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 0
    if not ok:
        _remove(tmp)
        return False, tail(err, 300)
    if mode == "discord" and os.path.getsize(tmp) > limit_mb * 1024 * 1024:
        if not retry:                                  # 1.57.193: the second try was published unchecked
            return False, _over_size(tmp, limit_mb)
        # the rate control overshot (very busy pictures): once more with less, never a file over the limit
        _remove(tmp)
        return cut(path, start, end, out, mode, ffmpeg, run, target_mb * 0.8, info, retry=False, censor=censor,
                   censor_style=censor_style, mix=mix, encoding=encoding, limit_mb=limit_mb)
    return _publish(tmp, out)


def names_box(width: int, height: int) -> tuple:
    """1.7.2: where DBD draws the survivor names (bottom left of the game picture) as a box (x, y, w, h) in
    fractions of a frame ``width`` × ``height`` – the game picture is 16:9 centred in a wider frame (ultrawide
    recordings of the whole screen carry the black bars)."""
    if width <= 0 or height <= 0:
        return NAMES_BOX
    gw = min(width, height * 16 / 9)
    off = (width - gw) / 2 / width
    x, y, w, h = NAMES_BOX
    return (off + x * gw / width, y, w * gw / width, h)


def names_share(boxes, width: int, height: int) -> float:
    """How much of ``names_box`` lies under ``boxes`` that are there for the whole recording, 0 to 1."""
    x, y, w, h = names_box(width, height)
    whole = [b for b in boxes if box_window(b) is None]
    grid = [((i + 0.5) / 24 * w + x, (j + 0.5) / 24 * h + y) for i in range(24) for j in range(24)]
    return sum(any(b[0] <= px <= b[0] + b[2] and b[1] <= py <= b[1] + b[3] for b in whole) for px, py in grid) / len(grid)


def game_part(width: int, height: int) -> float | None:
    """FSC-0086: the share of a picture's width the 16:9 game picture in it takes (detector.viewport): 1 up to 16:9, 0.7442 at
    3440x1440. None = the size is not known."""
    return round(min(1.0, height * 16 / 9 / width), 4) if width > 0 and height > 0 else None


def _numbers(box) -> bool:
    return len(box) in (4, 6) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in box)


def has_box(boxes, box) -> bool:
    """1.62.11: whether ``box`` is already among ``boxes`` – the same place and size (to the rounding it is saved
    with) and the same time window, so that a button pressed twice puts one box, not two on each other. FSC-0080: rounded
    first – two boxes that were not the same place were it once they were saved."""
    box = list(box)
    return any(box == b or (_numbers(box) and _numbers(b) and len(b) == len(box)
                            and all(abs(round(v, 4) - round(o, 4)) <= 0.00065 for v, o in zip(box, b))) for b in map(list, boxes or ()))


def renewed_boxes(boxes) -> list:
    """1.62.11: censor boxes that were kept (``clip_censor_boxes``, a project) with the names box of older versions
    replaced by today's – the editor puts remembered boxes on every next clip and a project keeps its own, and
    the old box left the first name of the list readable. Only a box exactly where the button put it
    (OLD_NAMES_BOX in a frame of any width, rounded as it is saved) is replaced, its time window kept; a box the
    user moved, sized or drew stays as it is. The new box is not added beside one that is already there; every
    other box stays, also one that is there twice (nothing of the user's is dropped)."""
    ox, oy, ow, oh = OLD_NAMES_BOX
    out, renewed = [], []
    for box in boxes or ():
        box, new = list(box), False
        if _numbers(box):
            x, y, w, h = box[:4]
            part = w / ow                              # the share of the frame the 16:9 game picture takes
            if (abs(y - oy) <= 0.0002 and abs(h - oh) <= 0.0002 and 0.3 <= part <= 1.001
                    and abs(x - ((1 - part) / 2 + ox * part)) <= 0.0006):
                nx, ny, nw, nh = NAMES_BOX
                box, new = [round((1 - part) / 2 + nx * part, 4), ny, round(nw * part, 4), nh] + box[4:], True
        out.append(box)
        renewed.append(new)
    return [box for i, box in enumerate(out)
            if not (renewed[i] and has_box([b for j, b in enumerate(out) if j < i or not renewed[j]], box))]


def box_window(box):
    """1.41: (t0, t1) – the seconds of the recording a censor box is limited to ([x, y, w, h, t0, t1]); None = the
    whole recording ([x, y, w, h], as before)."""
    return (float(box[4]), float(box[5])) if len(box) >= 6 else None


def box_active(box, t: float) -> bool:
    """1.41: the box hides something at second ``t`` of the recording."""
    win = box_window(box)
    return win is None or win[0] - 1e-6 <= float(t) <= win[1] + 1e-6


WHOLE_EPS = 0.001                    # s: a clip that leaves off no more than this at its end is the whole recording
COPY_LEAD_S = 25.0                   # a stream copy may begin this much early: OBS takes a key frame distance of up to 20 s
KEY_FRAMES = 250                     # … and without one the encoders put a key frame every 250 frames


BOX_EDGE_S = 0.002                   # .mkv keeps whole milliseconds, ffmpeg is told seconds in them: up to 1.5 ms off


def box_hides(box, fps: float = 30.0) -> tuple | None:
    """FSC-0039: (from, to) – the seconds of a recording of ``fps`` pictures a second whose pictures the export hides for a
    box with a window, None = all. The picture shown at a second is the first at or after it (frame_at), so „Bis hier“
    between two frames hides one more – rather a picture too many than the name on it."""
    win = box_window(box)
    return None if win is None else (win[0] - BOX_EDGE_S, win[1] + 1.0 / (fps or 30.0) + BOX_EDGE_S)


def still_hides(box, t: float, fps: float = 30.0) -> bool:
    """FSC-0045: the box hides something in the picture held from second ``t`` on – as box_hides has it for that picture (the
    first at or after ``t``). A project keeps a still's second in milliseconds and a box's finer: compared as they are,
    „Ab hier“ on a still no longer reached it once the project was opened again. The export and the preview both ask here.
    FSC-0068: which picture is held is asked for in whole milliseconds (frame_at), which may be the next one: hidden when either is."""
    hides = box_hides(box, fps)
    return hides is None or any(hides[0] <= frame_key(at, fps) / (fps or 30.0) and at <= hides[1]
                                for at in (float(t), round(float(t), 3)))


def shape_span(t0, t1) -> list | None:
    """FSC-0045: the times of a drawing as a box has them – its edges are those of a box (box_hides); None = always."""
    return None if t0 is t1 is None else [0.0, 0.0, 1.0, 1.0, 0.0 if t0 is None else float(t0), 1e9 if t1 is None else float(t1)]


def shape_shows(shape, t: float, fps: float, still: bool = False) -> bool:
    """FSC-0045: whether the export has the drawing on the picture the preview shows for second ``t``."""
    span = shape_span(shape.t0, shape.t1)
    return span is None or picture_hides(span, t, fps, still)


def picture_hides(box, t: float, fps: float, still: bool = False) -> bool:
    """FSC-0045: whether the export hides something for ``box`` in the picture the preview shows for second ``t`` (``still``: in
    the one a still holds from there on). Never yes for a picture that the export leaves open."""
    hides = box_hides(box, fps)
    if still or hides is None:
        return still_hides(box, t, fps)
    return hides[0] <= frame_key(t, fps) / (fps or 30.0) <= hides[1]


def boxes_in(boxes, start: float, end: float, still: bool = False, fps: float = 30.0) -> list:
    """1.41: the boxes that hide something between ``start`` and ``end`` of the recording (a still: at ``start``, still_hides).
    FSC-0039: as box_hides has it – a scene that ends between two pictures still shows the next one: a box that begins
    there hides it."""
    if still:
        return [b for b in boxes if still_hides(b, start, fps)]
    last = end + 1.0 / (fps or 30.0)
    return [b for b in boxes if box_window(b) is None or (box_hides(b, fps)[1] > start and box_hides(b, fps)[0] < last)]


def boxes_partly(boxes, parts) -> list:
    """FSC-0028: the boxes with a time window that leaves out some of what ``parts`` show (a clip from its start to its end –
    to the millisecond, as the export takes them –, a still at its start): there the export shows what is under them. A
    window means the same seconds in each recording of a montage, as in ``edit_graph``."""
    def partly(box, win):
        return any(not box_active(box, p.start) if p.hold > 0 else win[0] > p.start + 1e-3 or win[1] < p.end - 1e-3
                   for p in parts)
    return [b for b in boxes if box_window(b) is not None and partly(b, box_window(b))]


def box_px(box, width: int, height: int) -> tuple:
    """A fraction box -> whole, even pixel values (x, y, w, h) inside the frame (ffmpeg wants even sizes)."""
    x, y, w, h = box[:4]
    x0 = min(max(0, int(x * width)), width - 2) // 2 * 2
    y0 = min(max(0, int(y * height)), height - 2) // 2 * 2
    x1 = min(width, int((x + w) * width + 1)) // 2 * 2
    y1 = min(height, int((y + h) * height + 1)) // 2 * 2
    return x0, y0, max(2, x1 - x0), max(2, y1 - y0)


def box_inside(box, own: tuple, size: tuple) -> list | None:
    """FSC-0045: ``box`` for a picture of ``size`` made smaller from ``own``: only what box_px hides in that one, rounded to the
    inside – a zoom made two pixels too many of the small picture some 50 of the clip. None = nothing is left of it."""
    x, y, w, h = box_px(box, *own)
    kx, ky = size[0] / own[0] / 2, size[1] / own[1] / 2
    x0, y0 = math.ceil(x * kx - 1e-9) * 2, math.ceil(y * ky - 1e-9) * 2
    x1, y1 = math.floor((x + w) * kx + 1e-9) * 2, math.floor((y + h) * ky + 1e-9) * 2
    if x1 <= x0 or y1 <= y0:
        return None
    return [(x0 + 0.5) / size[0], (y0 + 0.5) / size[1], (x1 - x0 - 1) / size[0], (y1 - y0 - 1) / size[1], *box[4:]]


def _enable(win, base: float, fps: float, filled: bool) -> str:
    """ffmpeg's option that lets a filter work only for the seconds ``win`` (box_hides), see censor_graph."""
    off = 0.5 / (fps or 30.0) if filled else 0.0
    win = win[0] - off, win[1] + off
    return f":enable='between(t,{max(0.0, win[0] - base):.3f},{max(0.0, win[1] - base):.3f})'"


def censor_graph(boxes, style: str, width: int, height: int, tail: str = "", src: str = "[0:v]",
                 out: str = "[vout]", tag: str = "", base: float = 0.0, still_at: float | None = None,
                 fps: float = 30.0, filled: bool = False) -> str:
    """1.7.2 (user: censor the names on the left): the ffmpeg filter graph that hides ``boxes`` (fraction
    boxes) in a ``width`` × ``height`` picture – "pixel" = coarse blocks, "blur" = blurred (a flat box: blocks, too_flat), "black" = a black
    box, "retouch" = ffmpeg's delogo (the area is interpolated from its surroundings, no visible box); ``tail`` =
    filters to run after it (scale/fps of the Discord mode). From ``src`` (default [0:v]) to ``out`` (default
    [vout]); ``tag`` = a suffix for the labels inside (one graph per part of an edit). 1.41: a box with a time window
    (box_window, seconds of the recording) works only then – ``base`` = the recording's second at t = 0 of this
    input; ``still_at`` = a held still showing that second (the box is in or out, no timeline); ``fps`` = the
    recording's (box_hides); ``filled``: the pictures come from without_gaps, up to half a one off."""
    parts, cur = [], src
    for i, box in enumerate(boxes):
        win, when = box_hides(box, fps), ""
        if win is not None:
            if still_at is not None:
                if not still_hides(box, still_at, fps):
                    continue
            elif win[1] <= base:                # CR-012: over before this input starts – never shown
                continue
            else:
                when = _enable(win, base, fps, filled)
        x, y, w, h = box_px(box, width, height)
        nxt = f"[c{i}{tag}]"
        if style == "black" or min(w, h) < 4 and style in ("blur", "retouch"):      # too thin for them, ffmpeg would refuse
            parts.append(f"{cur}drawbox=x={x}:y={y}:w={w}:h={h}:color=black:t=fill{when}{nxt}")
        elif style == "retouch":            # 1.7.3 (user: "retouchieren"): painted over from the surroundings
            x, y = max(EDGE_PX, min(x, width - EDGE_PX - 2)), max(EDGE_PX, min(y, height - EDGE_PX - 2))
            w, h = max(2, min(w, width - EDGE_PX - x)), max(2, min(h, height - EDGE_PX - y))
            parts.append(f"{cur}delogo=x={x}:y={y}:w={w}:h={h}{when}{nxt}")
        else:
            if style == "blur" and not too_flat(w, h, height):
                r = max(2, min(w, h) // 6)
                inner = f"boxblur=luma_radius={r}:luma_power=3:chroma_radius={max(1, r // 2)}:chroma_power=3"
            else:
                across, down = pixel_cells(w, h, height)
                inner = f"scale={across}:{down}:flags=area,scale={w}:{h}:flags=neighbor"
            a, b, pix = f"[a{i}{tag}]", f"[b{i}{tag}]", f"[p{i}{tag}]"
            parts.append(f"{cur}split{a}{b};{b}crop={w}:{h}:{x}:{y},{inner}{pix};{a}{pix}overlay={x}:{y}{when}{nxt}")
        cur = nxt
    parts.append(f"{cur}{tail or 'null'}{out}")
    return ";".join(parts)


def discord_max_seconds(target_mb: float) -> float:
    """1.57.193: the longest clip that can stay under ``target_mb`` at all – at the lowest picture rate plus the sound
    (10 MB: ~300 s, 25 MB: ~750 s). Longer, discord_plan's floor makes a file over the limit."""
    return target_mb * 8 * 1024 * SIZE_MARGIN / (MIN_VIDEO_KBPS + AUDIO_KBPS)


def discord_too_long(seconds: float, target_mb: float) -> str:
    """"" when a clip of ``seconds`` can fit ``target_mb``, else the reason (shown before ffmpeg starts)."""
    limit = discord_max_seconds(target_mb)
    if seconds <= limit:
        return ""
    return _("Zu lang für {mb} MB: höchstens {limit} s passen, dieser Clip hat {seconds} s – kürzer schneiden oder "
             "ein grösseres Ziel wählen.", mb=f"{target_mb:g}", limit=f"{int(limit)}", seconds=f"{seconds:.0f}")


def purpose_max_s(purpose: str) -> float:
    """FSC-0080: the longest clip ``purpose`` (PURPOSES) takes, in seconds; inf without a limit."""
    mode, target = PURPOSES[purpose]
    if mode == "discord":
        return discord_max_seconds(target)
    if mode == "shorts":
        from . import shorts
        return shorts.MAX_S
    return GIF_MAX_S if mode == "gif" else math.inf


def _over_size(tmp: str, limit_mb: float) -> str:
    """After the second try: the file is still over the limit – removed, and the reason."""
    _remove(tmp)
    return _("Die Datei wurde trotz zweitem Versuch grösser als {mb} MB und wurde nicht gespeichert – kürzer "
             "schneiden oder ein grösseres Ziel wählen.", mb=f"{limit_mb:g}")


def discord_plan(seconds: float, target_mb: float, info: Info | None = None) -> tuple[int, int, float]:
    """1.6.1: (video kbit/s, picture height, frame rate) so a clip of ``seconds`` stays under ``target_mb`` MB.
    Less room → smaller picture and 30 fps instead of a blurred 1440p (rules of thumb for x264: 1080p60 needs
    ~6000 kbit/s, 1080p30 ~4000, 720p30 ~2000, 480p30 ~900)."""
    seconds = max(1.0, float(seconds))
    total = target_mb * 8 * 1024 * SIZE_MARGIN / seconds          # kbit/s for picture + sound
    video = min(MAX_VIDEO_KBPS, max(MIN_VIDEO_KBPS, int(total - AUDIO_KBPS)))
    src_h = info.height if info and info.height else 1080
    src_fps = info.fps if info and info.fps else 30.0
    if video >= 6000:
        h, fps = 1080, 60.0
    elif video >= 4000:
        h, fps = 1080, 30.0
    elif video >= 2000:
        h, fps = 720, 30.0
    elif video >= 900:
        h, fps = 480, 30.0
    else:
        h, fps = 360, 30.0
    return video, max(2, min(h, src_h) // 2 * 2), min(fps, src_fps)    # even: x264 refuses an odd 4:2:0 height


def sound_wav(path: str, start: float, end: float, ffmpeg: str | None = None, mix=None,
              n_tracks: int = 0, speed: float = 1.0, volume: float = 1.0, reverse: bool = False,
              music=None, mask: int = 0, failed=None) -> str | None:
    """The sound of ``start``..``end`` as a temporary WAV (for winsound while the preview plays); None on failure
    or when the ``mix`` (1.8.6, as in cut(); ``n_tracks`` = the file's audio tracks, ``mask`` = which) leaves no sound. 1.16:
    ``speed`` = the part's tempo (atempo, as the saved clip has it), ``volume`` = the preview's own level (0–1). FSC-0092:
    ``failed()`` is called when there is sound to be made and it could not be."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg or end <= start:
        return None
    if music is not None:                                    # 1.21: the stretch with the user's own track under it
        return _sound_with_music(path, start, end, ffmpeg, mix, n_tracks, speed, volume, reverse, music, mask, failed)
    flt, amap = audio_graph(n_tracks, mix, mask=mask)
    if amap is None or volume <= 0:
        return None
    post = [f for f in ("areverse" if reverse else "",              # 1.19: a clip played backwards
                        atempo(speed) if abs(speed - 1.0) > 1e-6 else "",
                        f"volume={volume:.3f}" if abs(volume - 1.0) > 1e-3 else "") if f]
    if flt:
        if post:
            flt += f";{amap}{','.join(post)}[apre]"
            amap = "[apre]"
        pick = ["-filter_complex", flt, "-map", amap]
    else:
        pick = [] if amap == "0:a?" else ["-map", amap]
        if post:
            pick += ["-af", ",".join(post)]
    fd, tmp = tempfile.mkstemp(prefix="dbdms-clip-", suffix=".wav")
    os.close(fd)
    try:
        p = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-to",
                            f"{end:.3f}", *media_input(path), *pick, "-vn", "-ac", "2", "-ar", "44100",
                            "-acodec", "pcm_s16le", tmp],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120,
                           creationflags=_flags())
        if p.returncode == 0 and os.path.getsize(tmp) > 44:
            return tmp
    except (OSError, subprocess.TimeoutExpired):
        pass
    try:
        os.remove(tmp)
    except OSError:
        pass
    if failed is not None and n_tracks > 0:
        failed()
    return None


SOUND_FIRST_S = 15.0             # 1.55.8: output seconds of the first sound piece of a playback (the picture waits for it)
SOUND_CHUNK_S = 60.0             # … of each further piece, made while the one before plays
SOUND_TAIL_S = 5.0               # a last piece shorter than this goes with the one before


def sound_chunks(start: float, end: float, speed: float = 1.0, reverse: bool = False, first: float | None = None,
                 rest: float | None = None, tail: float | None = None) -> list:
    """1.55.8 (P-1): the pieces the preview's sound of source ``start``..``end`` is made in – [(source from, source to,
    output seconds after the stretch's start)], one after the other without gap or overlap (edges on the
    millisecond sound_wav seeks to). Until 1.55 one WAV of the whole stretch came before the picture: an uncut
    round of 20 min waited 2–9 s and wrote up to 423 MB to %TEMP%. Backwards: one piece (ffmpeg's areverse needs
    the whole stretch; such clips are short). Pure."""
    if end <= start:
        return []
    if reverse:
        return [(start, end, 0.0)]
    first = SOUND_FIRST_S if first is None else first
    rest = SOUND_CHUNK_S if rest is None else rest
    tail = SOUND_TAIL_S if tail is None else tail
    speed = max(0.01, float(speed or 1.0))
    out, a, size = [], start, first
    while a < end - 1e-6:
        b = round(min(end, a + size * speed), 3)
        if end - b < tail * speed:
            b = end
        out.append((a, b, (a - start) / speed))
        a, size = b, rest
    return out


def _sound_with_music(path, start, end, ffmpeg, mix, n_tracks, speed, volume, reverse, music, mask=0,
                      failed=None):
    """sound_wav for a stretch whose output window ``music`` = (MusicSpec, window start, window length, total)
    has the user's track: the game sound of start..end (mix, backwards, tempo) and musictrack.chain over it."""
    from . import musictrack
    spec, w0, wl, total = music
    if volume <= 0:
        return None
    flt, amap = audio_graph(n_tracks, mix, mask=mask)
    parts = [flt] if flt else []
    game = None
    if amap is not None and n_tracks > 0:
        label = amap if amap.startswith("[") else "[0:a:0]" if amap == "0:a?" else f"[{amap}]"
        post = [f for f in ("areverse" if reverse else "", atempo(speed) if abs(speed - 1.0) > 1e-6 else "") if f]
        parts.append(f"{label}{','.join(post) or 'anull'}[gpre]")
        game = "[gpre]"
    mflt, mlabel = musictrack.chain(spec, w0, wl, total, 1, game, tag="p")
    if not mflt:
        return sound_wav(path, start, end, ffmpeg, mix, n_tracks, speed, volume, reverse, mask=mask, failed=failed)
    parts.append(mflt)
    parts.append(f"{mlabel}volume={volume:.3f}[aout]")
    fd, tmp = tempfile.mkstemp(prefix="dbdms-clip-", suffix=".wav")
    os.close(fd)
    try:
        p = subprocess.run([ffmpeg, "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{start:.3f}", "-to",
                            f"{end:.3f}", *media_input(path), *musictrack.input_args(spec, w0, wl),
                            "-filter_complex", ";".join(parts), "-map", "[aout]", "-vn", "-ac", "2", "-ar", "44100",
                            "-acodec", "pcm_s16le", tmp],
                           stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120,
                           creationflags=_flags())
        if p.returncode == 0 and os.path.getsize(tmp) > 44:
            return tmp
    except (OSError, subprocess.TimeoutExpired):
        pass
    try:
        os.remove(tmp)
    except OSError:
        pass
    if failed is not None:
        failed()
    return None


class FramePlayer(threading.Thread):
    """Streams scaled frames from ``start`` on through ffmpeg (rawvideo on stdout) and hands each one to
    ``on_frame(t, image)`` at the file's pace (frames that come late are dropped, at most FPS_CAP shown);
    ``on_end()`` when the file or the stretch is over. ``stop()`` ends it at once. FSC-0130: ``slow`` = ffmpeg does not
    keep up with that pace: from then on every frame is shown, as slowly as they come."""
    PATIENCE_S = 0.5              # late for so long without having caught up half of it: that is not a short stall

    def __init__(self, path: str, start: float, info: Info, on_frame, on_end, end: float | None = None,
                 height: int = PREVIEW_H, ffmpeg: str | None = None, speed: float = 1.0, vf=None,
                 reverse: bool = False, size=None, hold: float = 0.0, hide: str = ""):
        super().__init__(name="clip-player", daemon=True)
        self.path, self.start_t, self.info = path, max(0.0, start), info
        self.end_t = end
        self.speed = max(0.05, float(speed or 1.0))   # 1.16: a part's tempo – the clock runs that much faster
        self.vf = list(vf or ())                      # 1.19: the clip's effects on the scaled picture
        self.reverse = bool(reverse)                  # 1.19: the stretch backwards (ffmpeg's reverse, small frames)
        self.size = size                              # 1.20: the picture size ``vf`` makes (a short's canvas)
        self.hold = hold                              # FSC-0045: a still: its picture (frame_at, ``held``) for so many seconds
        self.hide = hide                              # … what hides on the recording's own pictures (a short's boxes)
        self.on_frame, self.on_end = on_frame, on_end
        self.height = height
        self.ffmpeg = ffmpeg or ffmpeg_exe()
        self._stop = threading.Event()
        self._proc = None
        self.position = self.start_t
        self.slow = False

    def stop(self):
        """Ends the player (any thread): ffmpeg is killed and reaped; its pipe is closed by the player's own thread
        (CR-012: closed from the window's thread while the player read it, the read raised ValueError there)."""
        self._stop.set()
        p = self._proc
        if p is not None:
            try:
                p.kill()
            except OSError:
                pass
            try:
                p.wait(1.0)                           # 1.16.1: reaped now, not at the next Popen's clean-up
            except (OSError, subprocess.TimeoutExpired):
                pass

    def _close(self):
        p = self._proc
        try:
            if p is not None and p.stdout is not None:
                p.stdout.close()
        except OSError:
            pass

    def _read(self, n: int) -> bytes:
        out = bytearray()
        stream = self._proc.stdout
        while len(out) < n and not self._stop.is_set():
            try:
                chunk = stream.read(n - len(out))
            except (OSError, ValueError):             # CR-012: the pipe ended under us – that is the end
                break
            if not chunk:
                break
            out += chunk
        return bytes(out)

    def run(self):
        from PIL import Image
        if not self.ffmpeg or not self.info.ok:
            self.on_end()
            return
        w, h = scaled(self.info, self.height)
        fps = min(FPS_CAP, self.info.fps or 30.0)
        args = [self.ffmpeg, "-hide_banner", "-loglevel", "error", "-ss", f"{self.start_t:.3f}"]
        if self.end_t is not None:
            args += ["-to", f"{self.end_t:.3f}"]
        # what is hidden goes by the recording's own pictures: of 60 a second not all are shown
        pictures = [f"scale={w}:{h}", self.hide, f"fps={fps:g}"] if self.hide else [f"fps={fps:g}", f"scale={w}:{h}"]
        if self.hold > 0:                                 # as edit_graph holds it (after setpts no rate is known: 25 a second)
            pictures = ["trim=end_frame=1", f"scale={w}:{h}", *([self.hide] if self.hide else ()),
                        f"loop=loop={max(1, round(self.hold * fps)) - 1}:size=1:start=0", f"setpts=N/({fps:g})/TB", f"fps={fps:g}"]
        chain = [*pictures, *self.vf] + (["reverse"] if self.reverse else [])
        args += [*media_input(self.path), "-an", "-vf", ",".join(chain), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
        try:
            self._proc = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                          stderr=subprocess.DEVNULL, creationflags=_flags(), bufsize=0)
        except OSError:
            self.on_end()
            return
        w, h = self.size or (w, h)
        need = w * h * 3
        t0 = None                                         # the clock starts with the first frame (ffmpeg's start-up
        i = 0                                             # and seek take 0.1–0.5 s and must not count as "late")
        since = behind = None                             # late since then, and by how much at that moment
        try:
            while not self._stop.is_set():
                buf = self._read(need)                    # a pipe gives short reads: collect a whole frame
                if len(buf) < need:
                    break
                t = self.start_t + i / fps
                i += 1
                if t0 is None:
                    t0 = time.monotonic()
                now = time.monotonic()
                late = now - (t0 + (t - self.start_t) / self.speed)
                if late <= 2.0 / fps:
                    since = None
                elif self.slow:
                    t0 += late                            # the clock waits for the pictures
                else:                                     # behind: drop this frame, catch up …
                    if since is None or now - since >= self.PATIENCE_S and late <= behind / 2:
                        since, behind = now, late
                    if now - since < self.PATIENCE_S:
                        continue
                    self.slow = True                      # … FSC-0130: which would drop every frame to come
                    t0 += late
                if late < 0:
                    self._stop.wait(-late)
                    if self._stop.is_set():
                        break
                self.position = t
                self.on_frame(t, Image.frombytes("RGB", (w, h), buf))
        finally:
            self.stop()
            self._close()
            self.on_end()                                 # the window ignores it when it stopped the player itself


# ---------------------------------------------------------------------------------------------- 1.12: the edit plan
SPEEDS = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 4.0)   # tempo of a part (slow motion … fast forward)
FADES = (0.0, 0.5, 1.0, 2.0)                       # seconds of fade-in / fade-out offered
GIF_FPS = 15
GIF_HEIGHTS = (360, 480, 720)
DEFAULT_GIF_H = 480
GIF_MAX_S = 60.0                # a longer GIF is refused (a GIF is for chats): a whole round as GIF was one click in
                                # the compact editor, minutes of encoding for a file of tens of MB
JOIN_GAP_S = 5.0                # a part shares the input of the part before it when the gap between them is at most
                                # this long: decoding the gap costs about what a new input's seek does (the key frame
                                # before it), and no decoder more (part_inputs)
MAX_INPUTS = 4                  # more far-apart scenes than this share inputs across the shortest gaps: every input
                                # is a decoder for the whole run (measured 3440x1440: ~220 MB each, 20 parts 5 GB)
ASPECTS = (("free", None), ("16:9", 16 / 9), ("9:16", 9 / 16), ("1:1", 1.0), ("4:5", 4 / 5))


# 1.19 (user: "Bild & Effekte" – je Clip): colour, a zoom that moves, a still that holds, a clip played backwards
COLOR_NONE = (0.0, 1.0, 1.0)     # (brightness, contrast, saturation) of ffmpeg's eq that change nothing
BRIGHTNESS = (-0.5, 0.5)
CONTRAST = (0.5, 2.0)
SATURATION = (0.0, 2.0)
HOLDS = (1.0, 2.0, 3.0, 5.0)     # seconds a still is offered for
HOLD_MAX_S = 30.0
HOLD_READ_S = 0.1                # a still reads this much of the recording (its first frame is the picture)
ZOOM_MIN = 0.1                   # a zoom box is at least this share of the picture (10× zoom)
REVERSE_BUDGET = 1.5e9           # bytes ffmpeg's reverse may hold: it keeps every frame of the part (measured
                                 # 3440x1440@60: 1 s 760 MB, 2 s 1.2 GB, 4 s 2.05 GB peak; inputs per second no help)
REVERSE_FLOOR_S = 1.0


@dataclass
class Part:
    start: float                 # seconds of the recording
    end: float
    speed: float = 1.0
    color: tuple | None = None   # 1.19: (brightness, contrast, saturation) – None = as recorded
    zoom: tuple | None = None    # 1.19: (box at the clip's first moment, box at its last) – fractions (x, y, w, h)
    reverse: bool = False        # 1.19: played backwards
    hold: float = 0.0            # 1.19: > 0 = a still of the picture at ``start`` for this many seconds (end = start)
    src: int = 0                 # 1.22: which recording of a montage (Edit.sources) – 0 = the first / only one


def part_seconds(p) -> float:
    """Output seconds of one part (a still: its hold)."""
    if getattr(p, "hold", 0.0) > 0:
        return float(p.hold)
    return max(0.0, p.end - p.start) / max(0.01, p.speed)


def has_effects(p) -> bool:
    return bool(getattr(p, "color", None) or getattr(p, "zoom", None) or getattr(p, "reverse", False)
                or getattr(p, "hold", 0.0) > 0)


def clean_color(c) -> tuple | None:
    """(brightness, contrast, saturation) inside their ranges, None when it changes nothing or is not one."""
    try:
        b, k, s = (float(v) for v in c)
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (b, k, s)):
        return None
    out = (round(min(max(b, BRIGHTNESS[0]), BRIGHTNESS[1]), 3), round(min(max(k, CONTRAST[0]), CONTRAST[1]), 3),
           round(min(max(s, SATURATION[0]), SATURATION[1]), 3))
    return None if out == COLOR_NONE else out


def clean_box(b) -> tuple | None:
    """A zoom box (x, y, w, h) – fractions, at least ZOOM_MIN, inside the picture – or None."""
    try:
        x, y, w, h = (float(v) for v in b)
    except (TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (x, y, w, h)):
        return None
    w, h = min(max(w, ZOOM_MIN), 1.0), min(max(h, ZOOM_MIN), 1.0)
    x, y = min(max(x, 0.0), 1.0 - w), min(max(y, 0.0), 1.0 - h)
    return (round(x, 5), round(y, 5), round(w, 5), round(h, 5))


def clean_zoom(z) -> tuple | None:
    """(box at the start, box at the end); both boxes full (no zoom) = None."""
    try:
        a, b = z
    except (TypeError, ValueError):
        return None
    a, b = clean_box(a), clean_box(b)
    if a is None or b is None:
        return None
    if a == (0.0, 0.0, 1.0, 1.0) and b == a:
        return None
    return (a, b)


def zoom_at(zoom, u: float) -> tuple:
    """The zoom box a fraction ``u`` (0 = the clip's first moment, 1 = its last) into the clip."""
    a, b = zoom
    u = min(max(float(u), 0.0), 1.0)
    return tuple(round(p + (q - p) * u, 5) for p, q in zip(a, b))


def reverse_max_s(info) -> float:
    """1.19: the longest part played backwards at this picture size (REVERSE_BUDGET; half-second steps)."""
    per_s = max(1.0, (info.width or 1920) * (info.height or 1080) * 1.5 * (info.fps or 30.0))
    return max(REVERSE_FLOOR_S, math.floor(REVERSE_BUDGET / per_s * 2) / 2)


def ride_times(off: float, dur: float) -> tuple:
    """FSC-0045: when a ride begins and how long it takes, as they stand in the filter – the preview reckons with the same:
    ten times large, half a millisecond of a clip of 0.1 s is some 40 pixels."""
    return round(off, 3), round(max(float(dur), 1e-3), 3)


def zoom_filters(zoom, w: int, h: int, off: float = 0.0, dur: float | None = None, u: float | None = None) -> list:
    """1.19: ffmpeg filters that show ``zoom``'s box of a w×h picture at w×h. ``u`` given = the box at that fraction
    of the clip (one picture: crop + scale); else a ride from the first box to the last over ``dur`` seconds of the
    picture's own time starting at ``off`` – the picture scaled per frame (``eval=frame``; crop cannot change its
    size per frame) and cut to w×h at the box. FSC-0039: where that is, is reckoned from the size this moment's picture
    has – crop's ``in_w``/``in_h`` stay those of the first picture, and a ride that changed its size ended beside its box
    (measured, whole picture → middle: the upper left corner)."""
    if u is not None or dur is None or zoom[0] == zoom[1]:
        box = zoom_at(zoom, u) if u is not None else zoom[0]
        cw, ch, cx, cy = crop_px(box, w, h)
        return [f"crop={cw}:{ch}:{cx}:{cy}", f"scale={w}:{h}"]
    (x0, y0, w0, h0), (x1, y1, w1, h1) = zoom
    k = "clip((t-{:.3f})/{:.3f},0,1)".format(*ride_times(off, dur))

    def lin(a, b):
        return f"({a:.5f}+({b - a:.5f})*{k})"
    bw, bh, bx, by = lin(w0, w1), lin(h0, h1), lin(x0, x1), lin(y0, y1)
    sw, sh = f"trunc({w}/{bw}/2)*2", f"trunc({h}/{bh}/2)*2"
    return [f"scale=w='{sw}':h='{sh}':eval=frame",
            f"crop={w}:{h}:x='min(max(0,{bx}*{sw}),{sw}-{w})':y='min(max(0,{by}*{sh}),{sh}-{h})'",
            "setsar=1"]


def _zoom_u(p, t: float, at: float = 0.0, t0: float | None = None) -> float:
    """How far into the clip ``p`` the second ``t`` of its recording is (0–1), for a still: the second ``at`` of the time it is
    held. ``t0``: in a stretch played from there on. As the filter reckons it (ride_times): the export reads the clip from its
    start in whole milliseconds on."""
    if p.hold > 0:
        return at / ride_times(0.0, p.hold)[1]
    off, dur = ride_times(p.start if t0 is None else p.start - t0, p.end - p.start)
    k = min(max((t - (t0 or 0.0) - off) / dur, 0.0), 1.0)
    return 1.0 - k if p.reverse else k


def preview_seen(p, w: int, h: int, t: float, still: bool = False, at: float = 0.0, t0: float | None = None) -> tuple | None:
    """FSC-0039: the part of the recording's own picture – (x, y, w, h) in fractions – that ``preview_filters`` leaves of a
    w×h picture at source second ``t``, None = all of it. In the even pixels the filters cut at. Censor boxes and drawings
    lie on the recording's picture: with this the preview draws them where the export has them. ``at``, ``t0``: _zoom_u."""
    if p is None or not p.zoom:
        return None
    x, y, bw, bh = box = zoom_at(p.zoom, _zoom_u(p, t, at, t0))
    if still or p.zoom[0] == p.zoom[1]:
        cw, ch, cx, cy = crop_px(box, w, h)
        return cx / w, cy / h, cw / w, ch / h
    sw, sh = int(w / bw / 2) * 2, int(h / bh / 2) * 2            # as zoom_filters: the whole picture made larger, cut to w×h
    left, top = (int(min(max(0.0, at * size), size - part)) // 2 * 2 for at, size, part in ((x, sw, w), (y, sh, h)))
    return left / sw, top / sh, w / sw, h / sh


def color_filter(color) -> str:
    b, k, s = color
    return f"eq=brightness={b:.3f}:contrast={k:.3f}:saturation={s:.3f}"


def preview_filters(p, w: int, h: int, t0: float | None = None, still: bool = False, at: float = 0.0, fit=None,
                    hide: str = "") -> list:
    """1.19: the effects of part ``p`` on a w×h preview picture – the same filters the export uses, in its order. ``t0`` = the
    second of the recording the picture's time 0 is (a player started inside the clip); ``still`` = one picture at
    source second ``t0`` (scrubbing). FSC-0045: ``at`` = so far into a still; ``fit`` = the size the picture is fitted into
    (a montage's other recording); ``hide`` = a censor_graph without labels at its ends, before everything else."""
    out = [hide] if hide else []
    if p is None:
        return out
    if p.zoom:
        span = max(1e-3, p.end - p.start)
        if still:
            out += zoom_filters(p.zoom, w, h, u=_zoom_u(p, t0, at))
        elif p.hold > 0:
            out += zoom_filters(p.zoom, w, h, off=-at, dur=p.hold)
        else:
            zoom = (p.zoom[1], p.zoom[0]) if p.reverse else p.zoom
            out += zoom_filters(zoom, w, h, off=p.start - (t0 if t0 is not None else p.start), dur=span)
    if fit:
        out.append(fit_filter(*fit))
    if p.color:
        out.append(color_filter(p.color))
    return out


def read_range(p) -> tuple:
    """(first, last) second of the recording a part needs (a still: its first HOLD_READ_S)."""
    return (p.start, p.start + HOLD_READ_S) if getattr(p, "hold", 0.0) > 0 else (p.start, p.end)


@dataclass
class Edit:
    """1.12 (user: "Bildausschnitt / Hochformat, mehrere Abschnitte, Text, Pfeile, Markierungen, Tempo & Übergänge"):
    everything the clip editor does to a recording besides censoring and the sound mix. ``parts`` play one after
    the other (each with its own tempo), ``crop`` cuts a box (fractions) out of the picture, ``shapes``
    (annotate.Shape, times in seconds of the recording) are drawn over it, ``fade_in``/``fade_out`` dim picture
    and sound at the start/end of the finished clip."""
    parts: list = field(default_factory=list)
    crop: tuple | None = None
    shapes: list = field(default_factory=list)
    fade_in: float = 0.0
    fade_out: float = 0.0
    short: object = None         # 1.20: shorts.ShortSpec (layout, title, subtitles) for the mode "shorts"
    music: object = None         # 1.21: musictrack.MusicSpec – the user's own track A2 under the game sound
    sources: list = field(default_factory=list)   # 1.22: a montage's recordings (paths; [] = the one recording)
    inputs: object = None        # 1.39.1: (inputtrack.InputSpec, {source: [(second, code)]}) – the burned-in card

    def card_on(self) -> bool:
        """1.39.1: the input card goes into the picture (switched on, and some recording of the cut has inputs)."""
        spec, events = self.inputs if self.inputs else (None, None)
        return bool(spec is not None and spec.on and any(events.values()))

    def simple(self) -> bool:
        """One part at normal tempo and nothing else – cut() alone does it (stream copy possible)."""
        return (len(self.parts) == 1 and abs(self.parts[0].speed - 1.0) < 1e-6 and not self.crop
                and not self.shapes and self.fade_in <= 0 and self.fade_out <= 0 and not has_effects(self.parts[0])
                and self.music is None and not self.parts[0].src and not self.card_on())

    def copies(self, duration: float) -> bool:
        """FSC-0080: "copy" may stay one. Only the whole recording (``duration`` seconds) can: a copy begins at the key frame before
        its start and runs some pictures past its end – what was cut off would be seen."""
        return self.simple() and round(self.parts[0].start, 3) <= 0 and self.parts[0].end >= duration - WHOLE_EPS > 0

    def montage(self) -> bool:
        """1.22: parts from another recording than the first – each is fitted to the first one's picture."""
        return any(getattr(p, "src", 0) for p in self.parts)

    def seconds(self) -> float:
        """Length of the finished clip."""
        return sum(part_seconds(p) for p in self.parts)


def clean_parts(parts, duration: float = 0.0, durations=None) -> list:
    """Parts inside the recording, at least 0.1 s long, tempo within SPEEDS' range – in the order given (1.16:
    the order on the editor's timeline is the play order; until 1.15 they were sorted by their start). 1.22:
    ``durations`` = the length of each montage source (a part is held to its own recording's)."""
    lo, hi = SPEEDS[0], SPEEDS[-1]
    out = []
    for p in parts:
        if durations:
            duration = durations[p.src] if 0 <= p.src < len(durations) else 0.0
        start, end = max(0.0, float(p.start)), float(p.end)
        if duration > 0:
            end = min(end, duration)
        hold = float(getattr(p, "hold", 0.0) or 0.0)
        if hold > 0:                                     # 1.19: a still – its picture must lie inside the recording
            if duration > 0:
                start = min(start, max(0.0, duration - HOLD_READ_S))
            out.append(replace(p, start=start, end=start, speed=1.0, reverse=False,
                               hold=min(hold, HOLD_MAX_S)))
        elif end - start >= 0.1 - 1e-9:          # 1.57.174: as sequence.split – 1.0 − 0.9 is a hair less than 0.1
            out.append(replace(p, start=start, end=end, speed=max(lo, min(hi, float(p.speed or 1.0)))))
    return out


def atempo(speed: float) -> str:
    """ffmpeg's atempo takes 0.5–2 per filter: a chain for any tempo (0.25 = 0.5 · 0.5)."""
    parts, s = [], float(speed)
    while s < 0.5 - 1e-9:
        parts.append(0.5)
        s /= 0.5
    while s > 2.0 + 1e-9:
        parts.append(2.0)
        s /= 2.0
    parts.append(s)
    return ",".join(f"atempo={v:.4g}" for v in parts if abs(v - 1.0) > 1e-9) or "anull"


def crop_px(box, width: int, height: int) -> tuple:
    """(w, h, x, y) of a fraction crop box in even pixels (ffmpeg's crop filter, x264 wants even sizes)."""
    x, y, w, h = box_px(box, width, height)
    return w, h, x, y


def part_inputs(parts, join_gap: float | None = None, most: int | None = None) -> list:
    """How export reads ``parts`` (any order – 1.16: the play order of the timeline): [(start, end, part indices)] per ffmpeg input,
    seeked to ``start`` and read to ``end``. Parts that overlap never share an input – one input split for both kept
    every frame they share as a raw picture until concat reached the later part (GBs for a part added twice). Parts
    one after the other share one when the gap between them is at most ``join_gap`` (JOIN_GAP_S; the gap is
    decoded and dropped), longer gaps get an input of their own while there are fewer than ``most`` (MAX_INPUTS) –
    the longest gaps first – since every input stays a decoder for the whole run (one per part: 5 GB for 20 parts
    of a 3440x1440 round). Pure."""
    join_gap = JOIN_GAP_S if join_gap is None else join_gap
    most = MAX_INPUTS if most is None else most
    rng = [read_range(p) for p in parts]             # 1.19: a still reads only its first frames
    lanes = []                                       # parts that never overlap, as few lanes as the overlaps allow
    # 1.16: the parts come in play order (the timeline) – the inputs are grouped by where they lie in the recording
    for i in sorted(range(len(parts)), key=lambda k: rng[k]):
        start = rng[i][0]
        free = [ln for ln in lanes if rng[ln[-1]][1] <= start + 1e-6]
        if free:
            max(free, key=lambda ln: rng[ln[-1]][1]).append(i)        # the lane with the shortest gap
        else:
            lanes.append([i])
    gaps = sorted(((rng[b][0] - rng[a][1], k, j) for k, ln in enumerate(lanes)
                   for j, (a, b) in enumerate(zip(ln, ln[1:]))), reverse=True)
    cuts, count = set(), len(lanes)
    for gap, k, j in gaps:
        if gap <= join_gap or count >= most:
            break
        cuts.add((k, j))
        count += 1
    groups = []
    for k, ln in enumerate(lanes):
        groups.append([ln[0]])
        for j, b in enumerate(ln[1:]):
            if (k, j) in cuts:
                groups.append([b])
            else:
                groups[-1].append(b)
    groups.sort(key=lambda g: g[0])
    return [(rng[g[0]][0], max(rng[i][1] for i in g), g) for g in groups]


def source_inputs(parts, join_gap: float | None = None, most: int | None = None) -> list:
    """1.22: part_inputs per montage source – [(source, start, end, part indices)]; parts of different recordings
    never share an input. One recording: exactly part_inputs' inputs in its order. 1.62.9: fewer than MAX_INPUTS only
    for a recording whose scenes play in order (in_order) – one that does not keeps its own, the others still share."""
    out = []
    for s in sorted({getattr(p, "src", 0) for p in parts}):
        idx = [i for i, p in enumerate(parts) if getattr(p, "src", 0) == s]
        mine = [parts[i] for i in idx]
        for start, end, members in part_inputs(mine, join_gap, most if in_order(mine) else None):
            out.append((s, start, end, [idx[m] for m in members]))
    out.sort(key=lambda g: g[3][0])
    return out


def in_order(parts) -> bool:
    """1.62: the scenes of a recording play in the order they lie in it. Read from one input, a scene that plays later
    but lies before is kept as raw pictures until its turn (measured 2560x1440@60: 0.26 GB a second)."""
    starts = [read_range(p)[0] for p in parts]
    return starts == sorted(starts)


def part_frames(parts, fps: float) -> list:
    """1.55.8: frames of the finished clip each part fills at ``fps`` – its edges on the timeline (output time,
    added up) rounded to the frame grid, at least one frame each. Cut per part, every part lost or gained up to a
    frame (whole source frames, then setpts/tempo, then concat), so 30 parts drifted 0.13 s from the timeline and
    the fade-out ended before the file did; rounded from the running sum, the clip is the timeline's length within
    half a frame however many parts. Pure."""
    fps = fps or 30.0
    out, edge, t = [], 0, 0.0
    for p in parts:
        t += part_seconds(p)
        nxt = max(edge + 1, int(round(t * fps)))
        out.append(nxt - edge)
        edge = nxt
    return out


def frames_length(parts, fps: float) -> float:
    """1.62.9: the finished clip's seconds, on the frame grid (part_frames) – up to half a picture more or less than
    Edit.seconds(). What is laid along the clip is asked for by this one length, for the inputs as for the filters."""
    return sum(part_frames(parts, fps)) / (fps or 30.0)


def fit_filter(w: int, h: int, fps: float | None = None) -> str:
    """1.22: another recording's picture fitted into the first one's w×h (black borders), its frame rate and pixel
    format – so concat takes the parts of a montage. FSC-0045: without ``fps`` only the picture (the preview)."""
    return (f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1" + (f",fps={fps:g},format=yuv420p" if fps else ""))


def fit_place(own: tuple, into: tuple) -> tuple:
    """FSC-0045: where ``fit_filter`` puts a picture of the size ``own`` in one of the size ``into``: (x, y, w, h) in fractions
    of that. Reckoned as ffmpeg does (whole, even pixels) – the preview cannot wait for a run of it as ``fitted`` does."""
    (w, h), (tw, th) = own, into
    pw, ph = min(tw // 2, (th * w + h) // (2 * h)) * 2, min(th // 2, (tw * h + w) // (2 * w)) * 2
    return (tw - pw) // 2 // 2 * 2 / tw, (th - ph) // 2 // 2 * 2 / th, pw / tw, ph / th


_FITTED: dict = {}                                    # (own size, the first one's size) → fitted()


def fitted(info: Info, first: Info, ffmpeg: str | None = None):
    """FSC-0037: where ``fit_filter`` puts a picture of ``info`` in the first recording's: (x, y, w, h) in fractions of that,
    or None when ffmpeg does not say. No sum of its own: the export's filter is run once on a white picture of that size, and
    the white is measured."""
    from PIL import Image
    sizes = (info.width, info.height), (first.width, first.height)
    if sizes[0] == sizes[1]:
        return 0.0, 0.0, 1.0, 1.0
    if sizes not in _FITTED:
        ffmpeg, (w, h) = ffmpeg or ffmpeg_exe(), sizes[1]
        if not ffmpeg or not info.ok or not first.ok:
            return None
        try:
            data = subprocess.run(
                [ffmpeg, "-hide_banner", "-loglevel", "error", "-f", "lavfi", "-i",
                 "color=c=white:s={}x{}:r=1,format=yuv420p".format(*sizes[0]), "-frames:v", "1", "-vf",
                 fit_filter(w, h, 1), "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30, creationflags=_flags()).stdout
        except (OSError, subprocess.TimeoutExpired):
            return None
        if len(data) < w * h:
            return None
        box = Image.frombytes("L", (w, h), data[:w * h]).point(lambda v: 255 * (v > 127)).getbbox()
        if box is None:
            return None
        _FITTED[sizes] = box[0] / w, box[1] / h, (box[2] - box[0]) / w, (box[3] - box[1]) / h
    return _FITTED[sizes]


def crop_shown(crop, first: Info) -> tuple:
    """FSC-0037: the part of the first recording's picture that a montage's export shows (``crop_px``), in fractions."""
    if not crop:
        return 0.0, 0.0, 1.0, 1.0
    w, h, x, y = crop_px(crop, first.width, first.height)
    return x / first.width, y / first.height, w / first.width, h / first.height


AUDIO_FIT = "aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo"


def frame_size(edit: Edit, info: Info, mode: str) -> tuple:
    """1.39.1: width and height of the picture the input card is laid on – the shorts canvas, the crop's box or the
    recording (before the mode's scaling, which scales the card with it)."""
    if mode == "shorts":
        from . import shorts
        return shorts.W, shorts.H
    if edit.crop:
        cw, ch, _cx, _cy = crop_px(edit.crop, info.width, info.height)
        return cw, ch
    return info.width, info.height


def _card_pictures(edit: Edit, info: Info, mode: str, tmpdir: str, args: list) -> tuple:
    """1.39.1: the input card for export – one PNG per (state, device layout) and a concat list of them with their
    durations in output time, added to ``args`` as one input. Returns (x, y) of the card on the picture."""
    from . import inputs, inputtrack
    from .overlay_render import input_card
    spec, events = edit.inputs
    width, height = frame_size(edit, info, mode)
    x, y, h = inputtrack.card_box(spec, width, height)
    segs = inputtrack.segments(edit.parts, events)
    lays = inputtrack.layouts(segs, spec.layout)
    files, entries = {}, []
    for (t0, t1, code), lay in zip(segs, lays):
        key = (code, lay)
        if key not in files:
            png = os.path.join(tmpdir, f"card{len(files)}.png")
            input_card(inputs.decode(code), lay, h, None, spec.backdrop).save(png)
            files[key] = png
        entries.append((files[key], t1 - t0))
    lst = os.path.join(tmpdir, "cards.txt")
    with open(lst, "w", encoding="utf-8") as f:
        f.write(inputtrack.concat_text(entries))
    args += media_input(lst, "png_pipe,image2")              # the list just written, of the PNGs just written
    return x, y


def without_gaps(start: float, end: float, fps: float, base: float) -> tuple:
    """FSC-0080: (the filters that show a picture for every moment from ``start`` to ``end``, seconds of the recording; the
    recording's second at 0 after them, ``base`` before): used before the boxes with a window. A picture that is shown for longer –
    a gap in the recording, a sound that goes on after the last one – is repeated, each copy at its own second. Repeated later,
    it came from before the window: bare. ``fps`` counts from 0, so the times are moved (up to half a picture) to where the
    recording has its own – else it moves them itself, each picture by another bit."""
    fps = fps or 30.0
    off = ((base * fps + 0.5) % 1.0 - 0.5) / fps
    first = math.ceil((start - base + off) * fps - 0.05) / fps
    return (f"tpad=stop_mode=clone:stop_duration={end - start + 1:.3f},settb=AVTB,setpts=PTS{off:+.6f}/TB,"
            f"fps=fps={fps:g}:start_time={max(0.0, first):.6f},trim=end={end - base + off:.6f}"), base - off


def trim_end(start: float, end: float) -> str:
    """FSC-0080: the filter that ends the pictures of an input read with ``-ss start`` at ``end`` (seconds of the recording).
    ffmpeg's ``-to`` / ``-t`` count from the first picture, not from ``start``: with a start between two pictures one came
    along that begins past the end."""
    return f"trim=end={end - round(start, 3):.6f}"


def edit_graph(edit: Edit, info: Info, mode: str = "exact", target_mb: float = DEFAULT_TARGET_MB, censor=None,
               censor_style: str = "pixel", mix=None, shape_inputs=(), gif_h: int = DEFAULT_GIF_H,
               palette: int | None = None, encoding: Encoding | None = None, text_inputs=(),
               music_input: int | None = None, infos=None, card_input=None, most: int | None = None, places=None):
    """The filter graph of ``edit`` (graph, video label, audio label or None, encoder arguments). The first inputs
    are the recording as part_inputs reads it (each seeked to its first part); an input that holds several parts is
    split and cut (trim) per part – the gaps are dropped right there, censor, drawings and crop work on the part
    only. ``shape_inputs`` = [(input index, t0, t1, x, y)] of the drawings' pictures (one PNG each, cut to the
    drawing and laid at x, y – see export; without x, y at the top left), laid over each part they show in. A GIF
    takes two runs: ``palette`` None = the first, ending in the palette (palettegen), else the input index of that
    palette for the second (paletteuse) – in one run ffmpeg kept every frame until the palette came at the end
    (~32 MB per second of GIF). ``encoding`` (1.15) as in cut(). 1.22: ``infos`` = Info of each montage source
    (``info`` = the first, the finished clip's size and rate); censor, drawings and zoom work on each part's own
    picture, then ``fit_filter`` makes it the first one's – a single recording keeps exactly the old graph.
    ``card_input`` (1.39.1) = (input index, x, y) of the input card (a concat list of its pictures in output time),
    laid over the finished cut – after the shorts canvas, before frame rate, scaling and fades. ``most``: as in
    source_inputs, the same as for the inputs. ``places`` (FSC-0131) = {source: boxes on its own picture} hidden besides
    ``censor``. Pure – tested without ffmpeg."""
    w, h = info.width, info.height
    infos = list(infos) if infos else [info]
    multi = edit.montage() if hasattr(edit, "montage") else False
    from . import keptboxes                               # (it imports this module)

    def src_info(s):
        return infos[s] if 0 <= s < len(infos) else info
    enc = encoding or Encoding()
    if mode == "discord" and enc.codec == "hevc":
        enc = replace(enc, codec="h264")                  # as in cut(): Discord shows H.264 only
    parts = edit.parts
    n = len(parts)
    def has_sound(i):
        return audio_graph(i.audio_tracks, mix, mask=i.mask)[1] is not None and i.audio_tracks > 0
    sound = mode != "gif" and any(has_sound(src_info(getattr(p, "src", 0))) for p in parts)
    chains = []
    out_w, out_h = w, h
    where, vsrc, asrc = {}, {}, {}                   # part → (input, its start, shared); its picture / sound
    for k, (s, start, _end, members) in enumerate(source_inputs(parts, most=most)):
        shared = len(members) > 1
        for i in members:
            where[i] = (k, start, shared)
        if shared:
            chains.append(f"[{k}:v]split={len(members)}" + "".join(f"[sv{i}]" for i in members))
        vsrc.update({i: f"[sv{i}]" if shared else f"[{k}:v]" for i in members})
        if sound and has_sound(src_info(s)):              # 1.22: a montage recording without sound gets silence
            flt, amap = audio_graph(src_info(s).audio_tracks, mix, inp=k, tag=f"_i{k}", mask=src_info(s).mask)  # (censor_graph: "_{part}")
            if flt:
                chains.append(flt)
            a = amap if flt else (f"[{amap}]" if amap != f"{k}:a?" else f"[{k}:a:0]")
            if multi:                                    # one rate and layout for concat
                chains.append(f"{a}{AUDIO_FIT}[an{k}]")
                a = f"[an{k}]"
            if shared:
                chains.append(f"{a}asplit={len(members)}" + "".join(f"[sa{i}]" for i in members))
            asrc.update({i: f"[sa{i}]" if shared else a for i in members})
    fps = info.fps or 30.0
    for i, p in enumerate(parts):
        k, base, shared = where[i]
        cur = vsrc[i]
        r0, r1 = read_range(p)
        pw, ph = (src_info(p.src).width, src_info(p.src).height) if multi else (w, h)   # this part's own picture
        own_fps = src_info(p.src).fps if multi else fps
        mine = keptboxes.on_picture(censor or (), info, src_info(p.src)) if multi else censor or ()
        mine = [*mine, *(places or {}).get(getattr(p, "src", 0), ())]
        mine = boxes_in(mine, p.start, p.end, still=p.hold > 0, fps=own_fps)   # 1.41: with a window in this part
        if shared:                                       # this part of the input (its times stay those of the input)
            # FSC-0080: to the picture what an input of its own gives – ``-ss`` was told ``base`` in milliseconds, so that is where
            # its times count from (rounded together, a still showed the picture after its own, an end let one more in)
            span = f"start={round(r0, 3) - round(base, 3):.3f}:end={r1 - round(base, 3):.6f}"
            chains.append(f"{cur}trim={span}[vt{i}]")
            cur = f"[vt{i}]"
        elif p.hold <= 0:
            chains.append(f"{cur}{trim_end(base, r1)}[vt{i}]")
            cur = f"[vt{i}]"
        filled = p.hold <= 0 and any(box_window(b) for b in mine)
        if filled:
            fill, base = without_gaps(round(r0, 3), r1, own_fps, round(base, 3))
            chains.append(f"{cur}{fill}[vl{i}]")
            cur = f"[vl{i}]"
        if p.hold > 0:                                   # 1.19: a still – its first picture, held
            frames = max(1, int(round(p.hold * fps)))
            chains.append(f"{cur}trim=end_frame=1,loop=loop={frames - 1}:size=1:start=0,"
                          f"setpts=N/({fps:g})/TB[vh{i}]")
            cur = f"[vh{i}]"
        if mine:                                                 # on the recording's own picture
            chains.append(censor_graph(mine, censor_style, pw, ph, src=cur, out=f"[vc{i}]", tag=f"_{i}", base=base,
                                       still_at=p.start if p.hold > 0 else None, fps=own_fps, filled=filled))
            cur = f"[vc{i}]"
        for j, inp in enumerate(shape_inputs):
            idx, t0, t1 = inp[:3]
            x, y = inp[3:5] if len(inp) >= 5 else (0, 0)
            if (inp[5] if len(inp) > 5 else 0) != getattr(p, "src", 0):
                continue                                         # 1.22: a drawing belongs to its own recording
            times, when = shape_span(t0, t1), ""                 # FSC-0045: its edges are those of a box with a window
            if times is not None:
                if not boxes_in([times], p.start, p.end, still=p.hold > 0, fps=own_fps) or (p.hold <= 0 and times[4] >= p.end):
                    continue                                     # not shown in this part (a still: at its moment)
                if p.hold <= 0:                                  # times of the recording → of this part's input
                    when = _enable(box_hides(times, own_fps), base, own_fps, filled)
            chains.append(f"{cur}[{idx}:v]overlay={x}:{y}:format=auto{when}[vs{i}_{j}]")
            cur = f"[vs{i}_{j}]"
        if p.zoom:                                       # 1.19: on the whole picture, before the clip's crop
            if p.hold > 0:
                zf = zoom_filters(p.zoom, pw, ph, off=0.0, dur=p.hold)
            else:
                zoom = (p.zoom[1], p.zoom[0]) if p.reverse else p.zoom
                zf = zoom_filters(zoom, pw, ph, off=p.start - base, dur=p.end - p.start)
            chains.append(f"{cur}{','.join(zf)}[vz{i}]")
            cur = f"[vz{i}]"
        if multi:                                        # 1.22: the first recording's size and rate
            zero = ""                                    # 1.62.9: which pictures another rate takes counts from 0 – the
            if shared and p.hold <= 0 and most is not None and most < MAX_INPUTS:      # scene's, as in its own input
                zero = f"setpts=PTS-{round(r0, 3) - (base if filled else round(base, 3)):.6f}/TB,"
            chains.append(f"{cur}{zero}{fit_filter(w, h, fps)}[vn{i}]")
            cur = f"[vn{i}]"
        if edit.crop:
            cw, ch, cx, cy = crop_px(edit.crop, w, h)
            chains.append(f"{cur}crop={cw}:{ch}:{cx}:{cy}[vcr{i}]")
            cur, out_w, out_h = f"[vcr{i}]", cw, ch
        effects = []
        if p.color:
            effects.append(color_filter(p.color))
        if p.reverse and p.hold <= 0:
            effects.append("reverse")
        if p.hold > 0:
            effects.append("setpts=PTS-STARTPTS")
        else:
            effects.append(f"setpts=(PTS-STARTPTS)/{p.speed:.4g}")
        chains.append(f"{cur}{','.join(effects)}[v{i}]")
        if sound and i not in asrc:                              # 1.22: a recording without sound in a montage
            chains.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={part_seconds(p):.3f}[a{i}]")
        elif sound:
            trim = f"atrim={span}," if shared else ""
            if p.hold > 0:                                       # silence as long as the still (the part's own
                chains.append(f"{asrc[i]}{trim}asetpts=PTS-STARTPTS,volume=0,"   # format, so concat takes it)
                              f"apad=whole_dur={p.hold:.3f},atrim=duration={p.hold:.3f}[a{i}]")
            else:
                back = "areverse," if p.reverse else ""
                chains.append(f"{asrc[i]}{trim}asetpts=PTS-STARTPTS,{back}{atempo(p.speed)}[a{i}]")
    # 1.55.8: every part exactly its frames (part_frames) – picture on the frame grid, the last frame repeated when
    # one is missing, sound padded/cut to the same length – so concat lays the parts where the timeline has them
    counts = part_frames(parts, fps)
    for i, nf in enumerate(counts):
        chains.append(f"[v{i}]fps={fps:g},tpad=stop=-1:stop_mode=clone,trim=end_frame={nf}[vf{i}]")
        if sound:
            d = nf / fps
            chains.append(f"[a{i}]apad=whole_dur={d:.6f},atrim=duration={d:.6f}[af{i}]")
    if n > 1:
        ins = "".join(f"[vf{i}]" + (f"[af{i}]" if sound else "") for i in range(n))
        chains.append(f"{ins}concat=n={n}:v=1:a={1 if sound else 0}[vcc]" + ("[acat]" if sound else ""))
        # frame by frame on the grid: without sound concat gives a one-frame part no length (the next one lay on it)
        chains.append(f"[vcc]setpts=N/({fps:g}*TB)[vcat]")
        vcur, acur = "[vcat]", "[acat]" if sound else None
    else:
        vcur, acur = "[vf0]", "[af0]" if sound else None
    total = frames_length(parts, fps)                 # 1.55.8: the file's length – fades, music and the plan use it
    # 1.21: the user's own track (A2) under the game sound – ducked, faded, mixed (musictrack.chain)
    music = getattr(edit, "music", None) if mode != "gif" else None
    if music is not None and music_input is not None:
        from . import musictrack
        flt, mlabel = musictrack.chain(music, 0.0, total, total, music_input, acur if sound else None, tag="x")
        if flt:
            chains.append(flt)
            acur = mlabel
    sound_out = acur is not None and (sound or music is not None)
    if mode != "shorts":                                           # 1.57.71 (WIN-02): a small crop – the CPU encodes
        enc = enc.fit(out_w, out_h)                                # (shorts: always the 1080×1920 canvas)
    post = []
    args = []
    if mode == "discord":
        kbps, dh, fps = discord_plan(total, target_mb, Info(total, out_w, out_h, info.fps, info.audio_tracks))
        post += [f"scale=-2:{dh}", f"fps={fps:g}"]
        args += enc.video_args(kbps) + (["-c:a", "aac", "-b:a", f"{AUDIO_KBPS}k"] if sound_out else [])
    elif mode == "shorts":                                         # 1.20: the cut on a 1080×1920 canvas
        from . import shorts
        layout = getattr(edit.short, "layout", "blur") or "blur"
        chains.append(f"{vcur}{shorts.canvas_filters(layout)}[vsh]")
        vcur = "[vsh]"
        for k, (idx, x, y, t0, t1) in enumerate(text_inputs):         # title and subtitles (output seconds)
            when = f":enable='between(t,{t0:.3f},{t1:.3f})'" if t0 is not None else ""
            chains.append(f"{vcur}[{idx}:v]overlay={x}:{y}:format=auto{when}[vtx{k}]")
            vcur = f"[vtx{k}]"
        post.append(f"fps={shorts.fps(info.fps):g}")
        args += enc.video_args() + (["-c:a", "aac", "-b:a", "160k"] if sound_out else [])
    elif mode == "gif":
        # rgb24 before the fades: palettegen wants RGBA, and a fade on RGBA fades the alpha too – the fade-in came
        # out transparent, the fade-out froze on grey (paletteuse: alpha < 128 = "keep the previous picture")
        post += [f"fps={GIF_FPS}", f"scale=-2:{min(int(gif_h), out_h) // 2 * 2}:flags=lanczos", "format=rgb24"]
    else:
        # the file's own frame rate: setpts leaves the rate unknown, and ffmpeg then made 25 fps of a 60-fps round
        post.append(f"fps={info.fps:g}")
        args += enc.video_args() + (["-c:a", "aac", "-b:a", "160k"] if sound_out else [])
        th = enc.target_height(out_h)
        if th:
            post.append(f"scale=-2:{th}")                          # even width and height for 4:2:0
        elif out_w % 2 or out_h % 2:
            post.append("scale=trunc(iw/2)*2:trunc(ih/2)*2")
    if card_input is not None:                                     # 1.39.1: output time, never cut away
        idx, cx, cy = card_input[:3]
        chains.append(f"{vcur}[{idx}:v]overlay={cx}:{cy}:eof_action=pass:format=auto[vin]")
        vcur = "[vin]"
    fi, fo = max(0.0, edit.fade_in), max(0.0, edit.fade_out)
    if fi > 0:
        post.append(f"fade=t=in:st=0:d={min(fi, total):.3f}")
    if fo > 0:
        post.append(f"fade=t=out:st={max(0.0, total - fo):.3f}:d={min(fo, total):.3f}")
    if mode == "gif" and palette is None:
        chains.append(f"{vcur}{','.join(post)},palettegen=stats_mode=diff[vout]")
    elif mode == "gif":
        chains.append(f"{vcur}{','.join(post)}[vg];[vg][{palette}:v]paletteuse=dither=bayer:bayer_scale=4[vout]")
    else:
        chains.append(f"{vcur}{','.join(post) or 'null'}[vout]")
    if sound_out:
        apost = []
        if fi > 0:
            apost.append(f"afade=t=in:st=0:d={min(fi, total):.3f}")
        if fo > 0:
            apost.append(f"afade=t=out:st={max(0.0, total - fo):.3f}:d={min(fo, total):.3f}")
        chains.append(f"{acur}{','.join(apost) or 'anull'}[aend]")
    return ";".join(chains), "[vout]", "[aend]" if sound_out else None, args


def _drop_dir(path: str):
    """Remove export's temporary folder (the drawings' PNGs, the GIF palette)."""
    if not path or not os.path.isdir(path):
        return
    for name in os.listdir(path):
        _remove(os.path.join(path, name))
    try:
        os.rmdir(path)
    except OSError:
        pass


GRAPH_IN_FILE = 8000                 # characters of a filter graph that still go into the command itself (export)
CMD_MAX = 32766 if os.name == "nt" else 0    # 1.62: characters a command line may have (CreateProcess); 0 = no such limit
CMD_REST = 1500                      # … kept free for what follows the inputs: the filters' file, the encoder, the output


def too_long(args, rest: int = 0) -> bool:
    """1.62: Windows would not start the command ``args`` with ``rest`` more characters (it counts UTF-16 units)."""
    return CMD_MAX > 0 and len(subprocess.list2cmdline(args).encode("utf-16-le", "surrogatepass")) // 2 + rest > CMD_MAX


def long_filters(graph: str, args) -> bool:
    """FSC-0039: a graph that goes through a file – a command line ends at 32767 characters on Windows, and 50 clips with a
    ride were longer (WinError 206)."""
    return len(graph) > GRAPH_IN_FILE or too_long([*args, "-filter_complex", graph])


def filters_file(folder: str, graph: str) -> list:
    """The ffmpeg arguments for ``graph`` from a file in ``folder``."""
    path = os.path.join(folder, "filters.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(graph)
    return ["-/filter_complex", path]


def decoder_threads(inputs: int) -> list:
    """1.62: the ffmpeg option before each of many inputs. Every thread of a decoder keeps pictures of its own, and only
    one input at a time is played (measured 2560x1440, 24 cores: 0.33 GB an input as ffmpeg chooses, 0.25 GB with 4 threads
    at the same speed, 0.1 GB with one – with a busy 45 Mbit/s picture half as long again)."""
    return [] if inputs <= 8 else ["-threads", "4" if inputs <= 24 else "1"]


def cannot_start(e) -> str:
    """What the user reads when ffmpeg did not start or took too long; Windows calls a command line that is too long a
    file name that is too long (WinError 206)."""
    if getattr(e, "winerror", None) == 206:
        return _("Dieser Schnitt hat zu viele Teile, Zeichnungen oder Untertitel für einen Export – auf zwei Exporte "
                 "verteilen.")
    return str(e)


def export(path: str, edit: Edit, out: str, mode: str = "exact", ffmpeg: str | None = None, run=None,
           target_mb: float = DEFAULT_TARGET_MB, info: Info | None = None, censor=None, censor_style: str = "pixel",
           mix=None, gif_h: int = DEFAULT_GIF_H, retry: bool = True,
           encoding: Encoding | None = None, limit_mb: float | None = None, masks=None, places=None) -> tuple[bool, str]:
    """1.12: write ``edit`` of ``path`` to ``out`` (mp4, or gif in mode "gif"). A simple edit (one part, nothing
    else) goes through cut() – stream copy stays possible; anything else re-encodes (mode "copy" becomes "exact").
    The recording is read as part_inputs says (input seeking: overlapping parts from inputs of their own, the gaps
    between scenes far apart not decoded, at most a few decoders however many parts). The drawings are drawn by
    annotate into one transparent PNG each (temporary, removed afterwards), cut to what they cover and laid over
    the picture at their spot for their time – a full-size picture per drawing cost ffmpeg as much again as the
    drawing (measured: 10 s 1080p60, four drawings, 5.5 s → 4.2 s). A GIF is made in two runs (palette, then the
    GIF – memory stays flat) and is at most GIF_MAX_S long. ffmpeg writes ``out`` + PART_EXT, renamed to ``out``
    once it succeeded. 1.62: when the command would be too long for Windows, the scenes of a recording share inputs across
    longer gaps (decoded too: slower, the same pictures). FSC-0076: ``masks`` = {recording: Info.mask}. FSC-0131:
    ``places`` = {recording: boxes on its own picture} hidden besides ``censor``. Returns (ok, ffmpeg's last words or the reason on failure)."""
    ffmpeg = ffmpeg or ffmpeg_exe()
    if not ffmpeg:
        return False, "ffmpeg fehlt"
    if info is None or not info.ok:
        info = probe(path, ffmpeg)
    paths = list(getattr(edit, "sources", None) or []) or [path]   # 1.22: a montage reads several recordings
    infos = [replace(i, mask=(masks or {}).get(p, 0)) for p, i in zip(paths, [info] + [probe(p, ffmpeg) for p in paths[1:]])]
    info = infos[0]
    if edit.montage():
        for s in sorted({p.src for p in edit.parts}):
            if s >= len(paths) or not infos[s].ok:
                name = os.path.basename(paths[s]) if s < len(paths) else f"#{s + 1}"
                return False, _("Aufnahme fehlt oder ist nicht lesbar: {file}", file=name)
        parts = clean_parts(edit.parts, durations=[i.duration if i.ok else 0.0 for i in infos])
    else:
        parts = clean_parts(edit.parts, info.duration if info.ok else 0.0)
    if not parts:
        return False, "Ende vor Anfang"
    for p in parts:              # 1.57.174 (audit): asked when "Rückwärts" was ticked only – the part made longer after
        of = infos[p.src] if len(paths) > 1 else info               # that kept every frame in memory (446 MB a second)
        if p.reverse and p.end - p.start > reverse_max_s(of) + 0.05:
            return False, _("Rückwärts geht bis {n} s je Clip – diesen Clip vorher teilen.", n=f"{reverse_max_s(of):g}")
    # the editor's drawings as they are now: the window keeps changing its own (colour, size, times, text)
    card = getattr(edit, "inputs", None)
    edit = Edit(parts, edit.crop, copy.deepcopy(list(edit.shapes)), edit.fade_in, edit.fade_out,
                edit.short.copy() if getattr(edit.short, "copy", None) else None,
                edit.music.copy() if getattr(edit.music, "copy", None) else None, list(paths) if len(paths) > 1 else [],
                (card[0].copy(), dict(card[1])) if card else None)
    if edit.simple() and mode not in ("gif", "shorts"):
        censor = [*(censor or ()), *(places or {}).get(path, ())]
        extra = {"censor": censor, "censor_style": censor_style} if censor else {}
        if mode == "copy" and not edit.copies(info.duration if info.ok else 0.0):
            mode = "exact"
        return cut(path, parts[0].start, parts[0].end, out, mode, ffmpeg, run=run, target_mb=target_mb, info=info,
                   retry=retry, mix=mix, encoding=encoding, limit_mb=limit_mb, **extra)
    if not info.ok:
        return False, "Video nicht lesbar"
    if mode == "gif" and edit.seconds() > GIF_MAX_S + 0.05:
        over = math.ceil(edit.seconds() * 10 - 1e-6) / 10     # rounded up: 60.06 s is no "60 s" over the limit
        return False, _("Ein GIF ist höchstens {limit} s lang, dieser Clip {seconds} s – kürzer schneiden oder als "
                        "Video speichern.", limit=f"{GIF_MAX_S:g}", seconds=f"{over:.1f}")
    if mode == "shorts":
        from . import shorts
        if edit.seconds() > shorts.MAX_S + 0.05:
            return False, _("Ein Short ist höchstens {limit} min lang, dieser Schnitt {seconds} s – kürzer schneiden.",
                            limit=f"{shorts.MAX_S / 60:g}", seconds=f"{edit.seconds():.0f}")
    limit_mb = target_mb if limit_mb is None else limit_mb
    if mode == "discord" and discord_too_long(edit.seconds(), limit_mb):      # 1.57.193: before ffmpeg starts
        return False, discord_too_long(edit.seconds(), limit_mb)
    if mode == "copy":
        mode = "exact"
    if run is None:
        def run(a):
            p = subprocess.run(a, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                               timeout=export_timeout(edit.seconds()), creationflags=_flags())
            return p.returncode, p.stderr or b""

    def call(before, g, after):
        """One ffmpeg run with the filters ``g``, long ones through a file in the temporary folder."""
        try:
            filters = filters_file(tmpdir, g) if long_filters(g, before + after) else ["-filter_complex", g]
            return run(before + filters + after)
        except (OSError, subprocess.TimeoutExpired) as e:
            return 1, cannot_start(e).encode()
    tmpdir = ""
    tmp, fmt = _writing(out)
    if fsops.foreign_name(tmp):
        return False, _("Unter dem Namen der neuen Datei steht eine Verknüpfung.")
    key = part_key(tmp)
    PARTS_WRITING.add(key)                                      # obsrec.settle_parts leaves it alone meanwhile
    try:
        try:
            tmpdir = tempfile.mkdtemp(prefix="dbdms-edit-")
            args = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"]
            others = []                                          # the inputs after the recordings', counted from 0 …
            shape_inputs = []
            if edit.shapes:
                from . import annotate
                for shape in edit.shapes:
                    si = infos[shape.src] if 0 <= shape.src < len(infos) and infos[shape.src].ok else info
                    pic = annotate.layer(si.width, si.height, [shape])   # 1.22: on its own recording's picture
                    box = pic.getbbox()
                    if box is None:                              # nothing to see (an empty text)
                        continue
                    png = os.path.join(tmpdir, f"shape{len(shape_inputs)}.png")
                    pic.crop(box).save(png)
                    # read as one PNG – image2 would take a "%d" in %TEMP% for a numbered sequence and fail
                    others += ["-f", "png_pipe", "-i", png]
                    shape_inputs.append((len(shape_inputs), shape.t0, shape.t1, box[0], box[1], shape.src))
            text_inputs = []
            if mode == "shorts":                                 # 1.20: title and subtitles, one PNG each
                from . import shorts
                for pic, x, y, t0, t1 in shorts.texts(edit.short):
                    png = os.path.join(tmpdir, f"text{len(text_inputs)}.png")
                    pic.save(png)
                    others += ["-f", "png_pipe", "-i", png]
                    text_inputs.append((len(shape_inputs) + len(text_inputs), x, y, t0, t1))
            music_input = None
            if edit.music is not None and mode != "gif":         # 1.21: only the part of each file it plays
                from . import musictrack
                music_input = len(shape_inputs) + len(text_inputs)
                others += musictrack.input_args(edit.music, 0.0, frames_length(parts, info.fps))
            card_input = None
            if edit.card_on():                                   # 1.39.1: the input card, one PNG per state
                card_input = (others.count("-i"),) + _card_pictures(edit, info, mode, tmpdir, others)
            os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        except OSError as e:                                     # %TEMP% full or not writable, the drive gone
            return False, str(e)

        for most in range(MAX_INPUTS, 0, -1):                    # 1.62: fewer per recording only when there is no room
            inputs = source_inputs(parts, most=most)
            slack = 0.0 if most == MAX_INPUTS else 0.1           # edit_graph ends shared scenes: the last one needs all of it
            read = [a for s, start, end, members in inputs for a in (
                *decoder_threads(len(inputs)), "-ss", f"{start:.3f}",
                "-t", f"{end - start + (slack if len(members) > 1 else 0.0):.3f}",
                *media_input(paths[s], kind=infos[s].kind))]
            if not too_long(args + read + others, CMD_REST):
                break
        args += read + others
        n = len(inputs)                                          # … and now after them
        shape_inputs = [(n + i, *more) for i, *more in shape_inputs]
        text_inputs = [(n + i, *more) for i, *more in text_inputs]
        music_input = None if music_input is None else n + music_input
        card_input = None if card_input is None else (n + card_input[0], *card_input[1:])

        def graph(palette=None):
            return edit_graph(edit, info, mode, target_mb, censor, censor_style, mix, shape_inputs, gif_h, palette,
                              encoding=encoding, text_inputs=text_inputs, music_input=music_input, infos=infos,
                              card_input=card_input, most=most,
                              places={k: (places or {}).get(f, ()) for k, f in enumerate(paths)})
        if mode == "gif":
            pal = os.path.join(tmpdir, "palette.png")              # "-update 1": a file name, not a pattern
            rc, err = call(args, graph()[0], ["-map", "[vout]", "-frames:v", "1", "-update", "1", "-f", "image2", pal])
            if rc == 0:
                rc, err = call(args + ["-f", "png_pipe", "-i", pal], graph(args.count("-i"))[0],
                               ["-map", "[vout]", "-an", *fmt, tmp])
        else:
            g, vmap, amap, enc = graph()
            rc, err = call(args, g, ["-map", vmap] + (["-map", amap] if amap else ["-an"]) + enc
                           + (["-movflags", "+faststart"] if out.lower().endswith(".mp4") else []) + fmt + [tmp])
    finally:
        PARTS_WRITING.discard(key)
        _drop_dir(tmpdir)
    ok = rc == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 0
    if not ok:
        _remove(tmp)
        return False, tail(err, 300)
    if mode == "discord" and os.path.getsize(tmp) > limit_mb * 1024 * 1024:
        if not retry:
            return False, _over_size(tmp, limit_mb)
        _remove(tmp)
        return export(path, edit, out, mode, ffmpeg, run, target_mb * 0.8, info, censor, censor_style, mix, gif_h,
                      retry=False, encoding=encoding, limit_mb=limit_mb, masks=masks, places=places)
    return _publish(tmp, out)
