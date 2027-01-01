"""YouTube upload (1.10, user's explicit decision: "ich zahle für YouTube … Clips immer hochladen, bestimmte Videos
per Rechtsklick oder Knopf"). This lifts the project's "no upload" rule for exactly this feature.

What leaves the PC and where to: only to Google (``ENDPOINTS``) – the OAuth login and token refresh
(``accounts.google.com`` / ``oauth2.googleapis.com``) and the video bytes plus a title/description of our own
making (``www.googleapis.com/upload/youtube/v3/videos``). Nothing is read from the account but the answers to
these requests. Only files from the recordings folder (``Job.rel``) are uploaded; the local file always stays.

- The user registers an OAuth client of type "Desktop app" in the Google Cloud console (YouTube Data API v3
  enabled) and enters its **Client-ID and Client-Secret** (both DPAPI-protected like the Spotify token; Google
  treats a desktop client's secret as not confidential and still requires it in the token requests).
- Login: OAuth 2 with PKCE in the browser; the redirect comes back to ``spotify.LoginServer`` on a free loopback
  port (Google's desktop clients accept any ``http://127.0.0.1:<port>``). The refresh token is kept, protected.
- Uploads are **resumable** (one POST that opens a session, then PUTs of ``CHUNK`` bytes with ``Content-Range``;
  Google answers 308 with how far it got, the last PUT answers the video). A pause (a round is running: the
  upload would eat the game's bandwidth), a network error or a restart continue where Google says
  (``resume_point``) – the session URI is kept in the queue.
- **The queue** and the day's count lie in ``QUEUE_FILE`` in the data folder (FSC-0032; before, in the settings). One
  list for the app's thread and this one, changed under ``Uploader._lock`` and written at once. Before anything is sent
  that counts or cannot be taken back, the file says so: the count before the request, the session before its first
  chunk, ``Job.ended`` before the last one. What cannot be written is not sent.
- **Quota** (FSC-0020): Google's own numbers, no limit of ours. Since June 2026 ``videos.insert`` has a pool of its
  own, ``UPLOADS_DAY`` calls per project and day; the playlist calls take units from the general ``QUOTA_DAY``.
  ``Quota`` counts both (the day turns at Pacific midnight). ``quotaExceeded`` ends the day for the pool that was
  asked, ``uploadLimitExceeded`` – the channel's own daily limit, which Google does not number – ends it for uploads.
  The queue waits for the next day, nothing is dropped.
- **One sound** (FSC-0021, ``youtube_one_sound``, on by default): recordings and instant clips carry every source on a
  track of its own behind the audible one. What goes up is then a copy with the picture as it is and one audio track
  (``obsrec.one_sound``), made by ffmpeg in ``Uploader.cache`` while nothing is played, deleted after the upload. The
  file on the disk stays as it is.
- **Hidden names** (FSC-0126, ``clip_censor_on``): while the switch „Namen zensieren“ is on – at any moment while the upload
  waits, ``Job.hide`` – what goes up is a copy whose picture uploadcover has covered, made in the same ffmpeg run as the one
  sound, and only while DBD is closed. A clip the user exported in an editor (``Job.edited``) is as he wanted it. Whatever
  goes wrong: nothing is sent, the job waits. A session that was opened for something else gets no byte more (``_fits``).
- Only the standard library (urllib, json, secrets). Everything but the thread is pure; ``ENDPOINTS`` and
  ``OPENER`` let the tests point it at a fake Google on 127.0.0.1.
"""
from __future__ import annotations

import calendar
import contextlib
import copy
import http.client
import json
import logging
import math
import os
import queue
import re
import secrets
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass
from typing import NamedTuple

from . import encoders, filekey, fsops, launch, obsrec, recindex, spotify, uploadcover
from .diagnose import home_masked
from .i18n import N_, _
from .textnorm import fmt_duration

log = logging.getLogger(__name__)

ENDPOINTS = {"auth": "https://accounts.google.com/o/oauth2/v2/auth",
             "token": "https://oauth2.googleapis.com/token",
             "upload": "https://www.googleapis.com/upload/youtube/v3/videos",
             "playlists": "https://www.googleapis.com/youtube/v3/playlists",          # 1.11: playlists.list (mine)
             "items": "https://www.googleapis.com/youtube/v3/playlistItems"}          # 1.11: playlistItems.insert
CONSOLE = "https://console.cloud.google.com/apis/credentials"
SCOPE = "https://www.googleapis.com/auth/youtube.upload"
SCOPE_MANAGE = "https://www.googleapis.com/auth/youtube"   # 1.11: playlists (list + add); asked for only with the box ticked
PLAYLIST_COST = 50                # playlistItems.insert (units)
LIST_COST = 1                     # playlists.list, per page of 50
PLAYLIST_PAGES = 4                # at most 200 playlists are listed
REDIRECT_PATH = spotify.REDIRECT_PATH
LOGIN_WAIT_S = 180.0
UPLOADS_DAY = 100                 # videos.insert calls per project and day (Google's default since 1 June 2026)
QUOTA_DAY = 10000                 # units per project and day (Google's default for all but uploads and searches)
OLD_UPLOAD_COST = 1600            # units per upload in counts stored before FSC-0020 (Quota.from_dict)
QUOTA_RESET_UTC_H = 8             # Pacific midnight in standard time (PST); see the module docstring
QUOTA_RESET_DST_UTC_H = 7         # 1.11.2: … and in daylight time (PDT, second Sunday of March to first of November)
CHUNK = 8 << 20                   # bytes per PUT – a multiple of 256 KiB (Google's rule)
HTTP_TIMEOUT = 60.0               # a chunk of 8 MB needs a while on a slow line
RETRY_S = 60.0                    # after a network error
HIDE_RETRY_S = 1800.0             # FSC-0126: … hiding names fails for the same reason again: each time twice as long, up to this
REFRESH_AHEAD_S = 60.0            # a token this close to expiry is refreshed first
TICK_BUDGET_S = 2.0               # no further chunk is begun after this long in a tick (commands stay responsive)
STUCK_MAX = 3                     # chunks in a row Google confirmed nothing new of: as a network error
MAX_ATTEMPTS = 6                  # network errors per job before it is given up
PRIVACY = (("private", N_("Privat")), ("unlisted", N_("Nicht gelistet")), ("public", N_("Öffentlich")))
CATEGORY_GAMING = "20"
QUEUE_FILE = "youtube_queue.json"   # FSC-0032: in the data folder: {"jobs": [Job], "quota": Quota}
QUEUE_FORMAT = 2                  # FSC-0087: its "format": the jobs say their folder (Job.folder); older versions read it all the same …
QUEUE_BEFORE = ".before"          # … and what lay there before is kept once under this ending
NO_ID = "noVideoId"               # YouTubeError.reason: done, and the answer names no video
VIDEO_URL = "https://youtu.be/{id}"
VIDEO_EXTS = (".mkv", ".mp4", ".mov", ".webm", ".avi", ".ts", ".m4v")
PLAIN = "-"                        # Job.copy: the file itself, it has no track besides the audible one (looked at in this
                                   # session; never believed from the file)
COPY_RE = re.compile(r"[0-9a-f]{16}\.(?:mp4|mkv|mov)")
COPY_EXTS = (".mp4", ".mkv", ".mov")   # a copy keeps these, anything else becomes .mkv
COPY_RESERVE = 2 << 30            # bytes that must stay free beside a copy
COVER_TIMES = 4                   # FSC-0126: the room a copy with its picture encoded anew may take, in sizes of the file
LOOK_MAX_S = 60                   # … one picture of the video, to find the game in it
COPY_POLL_S = 0.2                 # how often the running ffmpeg looks whether it must stop
COPY_MAX_S = 3600                 # … and after this long it hangs
KILL_S = 2.0                      # an ffmpeg that was ended is waited for this long
QUIT_LOCK_S = 0.5                 # … and Uploader.quit this long for one that is just starting
FLUSH_LOCK_S = 1.0                # FSC-0071: Uploader.flush waits this long for a queue that is being written
LISTED = b"At least one output file must be specified"     # what ffmpeg says after it listed an input's streams to the end
_RUNNING = []                     # the ffmpeg at work (one at most): Uploader.quit ends it with the program
_RUN_LOCK = threading.Lock()      # … held from the look for a stop until its entry here
OPENER = None                     # urllib opener; the tests set one without a proxy
MAX_BODY = 1024 * 1024            # 1.38.57 (security review): Google's answers are small – larger is a network error
MAX_ERROR_BODY = 64 * 1024        # … an error answer is read only this far


# FSC-0073: what Google says is wrong, in its own short words; anything else of an answer reaches neither window nor log
REASONS = frozenset((
    "quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded", "rateLimitExceeded", "userRateLimitExceeded",
    "accessNotConfigured", "SERVICE_DISABLED", "insufficientPermissions", "forbidden", "authError", "required",
    "youtubeSignupRequired", "channelNotFound", "channelClosed", "channelSuspended", "backendError", "internalError",
    "badRequest", "notFound", "videoNotFound", "playlistNotFound", "playlistForbidden", "playlistItemsNotAccessible",
    "playlistContainsMaximumNumberOfVideos", "invalidTitle", "invalidDescription", "invalidTags", "invalidCategoryId",
    "invalidVideoMetadata", "invalidFilename", "invalidPublishAt", "forbiddenPrivacySetting", "mediaBodyRequired",
    "failedPrecondition", "invalidValue", "invalid", "access_denied", "invalid_grant", "invalid_client", "unauthorized_client",
    "invalid_request", "invalid_scope", "unsupported_grant_type", "org_internal", "admin_policy_enforced",
    "redirect_uri_mismatch", "server_error", "temporarily_unavailable"))


def known_reason(text) -> str:
    """``text`` when it is one of Google's reasons, else ""."""
    return text if isinstance(text, str) and text in REASONS else ""


class YouTubeError(Exception):
    """``kind``: auth (login needed / refused), expired (401: refresh first), quota (the day's units are used up),
    limit (the channel's upload limit), forbidden (403 otherwise), gone (the upload session is no more), rate
    (429), file (it cannot be read), wait (until it works, however long), game (FSC-0126: until DBD is closed), net
    (everything else)."""

    def __init__(self, msg: str, kind: str = "net", reason: str = ""):
        super().__init__(msg)
        self.kind = kind
        self.reason = reason


# ------------------------------------------------------------------ HTTP (standard library only)
def _opener():
    global OPENER
    if OPENER is None:
        from .net import opener                    # 1.33.5 (S9): https-only redirects, no token to another host
        OPENER = opener()
    return OPENER


def _parse(body: bytes):
    try:
        d = json.loads(body) if body.strip() else {}
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


def _error(code: int, body: bytes) -> YouTubeError:
    d = _parse(body)
    err = d.get("error")
    reason = ""
    if isinstance(err, dict):                           # the API: {"error": {"code", "message", "errors": [...]}}
        errors = err.get("errors")
        if isinstance(errors, list) and errors and isinstance(errors[0], dict):
            reason = known_reason(errors[0].get("reason"))
    elif isinstance(err, str):                          # OAuth: {"error": "invalid_grant", "error_description": …}
        reason = known_reason(err)
    msg = f"{reason} (HTTP {code})" if reason else f"HTTP {code}"
    if reason in ("invalid_grant", "invalid_client", "unauthorized_client", "invalid_request"):
        kind = "auth"                                   # the token endpoint: 400 or 401 – the login is no good
    elif code == 401:
        kind = "expired"
    elif code == 403 and reason in ("quotaExceeded", "dailyLimitExceeded"):
        kind = "quota"
    elif reason == "uploadLimitExceeded":
        kind = "limit"
    elif code == 403 and reason in ("rateLimitExceeded", "userRateLimitExceeded"):
        kind = "rate"                                   # too many a minute: wait, never drop the video for it
    elif code == 403:
        kind = "forbidden"
    elif code in (404, 410):
        kind = "gone"
    elif code == 429:
        kind = "rate"
    else:
        kind = "net"
    return YouTubeError(msg, kind, reason)


def _call(url: str, data: bytes | None = None, headers: dict | None = None, method: str | None = None) -> tuple:
    """(status, headers dict, body bytes). 308 (Resume Incomplete) comes back as a normal answer; every other
    error raises YouTubeError."""
    method = method or ("POST" if data is not None else "GET")
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with _opener().open(req, timeout=HTTP_TIMEOUT) as r:
            return r.status, {k.lower(): v for k, v in r.headers.items()}, spotify.read_capped(r, MAX_BODY)
    except urllib.error.HTTPError as e:
        try:
            body = spotify.read_capped(e, MAX_ERROR_BODY)
        except (ValueError, OSError, http.client.HTTPException):
            body = b""
        if e.code == 308:
            return 308, {k.lower(): v for k, v in e.headers.items()}, body
        raise _error(e.code, body) from None
    except (urllib.error.URLError, OSError, ValueError, http.client.HTTPException) as e:      # … an answer that broke off
        why = getattr(e, "reason", None) or e            # only the system's own words: others can quote the answer
        raise YouTubeError(spotify.safe_text(why) if isinstance(why, OSError) and not isinstance(why, urllib.error.URLError)
                           else type(why if isinstance(why, Exception) else e).__name__, "net") from None


# ------------------------------------------------------------------ OAuth 2 (pure apart from the requests)
def valid_client_id(client_id) -> bool:
    s = str(client_id or "").strip()
    return s.endswith(".apps.googleusercontent.com") and len(s) > len(".apps.googleusercontent.com") + 8


CLIENT_FILE_MAX = 64 << 10        # Google's client file has a few hundred bytes


def read_client_file(path: str) -> tuple:
    """1.10.1: the ``client_secret_….json`` Google offers for download right after the OAuth client was created
    (``{"installed": {"client_id": …, "client_secret": …}}`` for a desktop client). Returns (client_id, secret);
    ``ValueError`` says what is wrong – also for a "web" client, which cannot log in from a desktop program.
    The file is only read and stays where it is."""
    try:
        too_big = os.path.getsize(path) > CLIENT_FILE_MAX
        with open(path, "r", encoding="utf-8-sig") as fh:
            text = "" if too_big else fh.read()
    except OSError as e:
        raise ValueError(_("nicht lesbar: {error}", error=e)) from None
    if too_big:
        raise ValueError(_("Datei zu gross"))
    try:
        data = json.loads(text)
    except ValueError as e:
        raise ValueError(_("kein JSON: {error}", error=e)) from None
    if not isinstance(data, dict):
        raise ValueError(_("kein JSON-Objekt"))
    inner = data.get("installed")
    if not isinstance(inner, dict):
        if isinstance(data.get("web"), dict):
            raise ValueError(_("OAuth-Client vom Typ „Webanwendung“ – in der Cloud Console einen vom Typ „Desktop-App“ anlegen"))
        raise ValueError(_("kein Abschnitt „installed“"))
    cid = str(inner.get("client_id") or "").strip()
    secret = str(inner.get("client_secret") or "").strip()
    if not valid_client_id(cid):
        raise ValueError(_("Client-ID fehlt oder endet nicht auf .apps.googleusercontent.com"))
    if not secret:
        raise ValueError(_("Client-Secret fehlt"))
    return cid, secret


def auth_url(client_id: str, state: str, challenge: str, redirect: str, manage: bool = False) -> str:
    """``manage``: also ask for SCOPE_MANAGE (playlists) – only when the user ticked the playlist box."""
    q = {"client_id": client_id, "redirect_uri": redirect, "response_type": "code",
         "scope": SCOPE + (" " + SCOPE_MANAGE if manage else ""),
         "code_challenge": challenge, "code_challenge_method": "S256", "state": state,
         "access_type": "offline", "prompt": "consent"}            # offline + consent: a refresh token every time
    return ENDPOINTS["auth"] + "?" + urllib.parse.urlencode(q)


@dataclass(frozen=True)
class GToken(spotify.Token):
    scopes: tuple = ()               # what Google granted (the token answer's "scope"; empty = not told)


def _token_request(form: dict) -> GToken:
    data = urllib.parse.urlencode(form).encode("ascii")
    _status, _h, body = _call(ENDPOINTS["token"], data, {"Content-Type": "application/x-www-form-urlencoded"})
    d = _parse(body)
    access = str(d.get("access_token") or "")
    if not access:
        raise YouTubeError(_("keine Antwort mit Token"), "auth")
    try:
        ttl = float(d.get("expires_in", 3600))
    except (TypeError, ValueError):
        ttl = 3600.0
    return GToken(access, str(d.get("refresh_token") or form.get("refresh_token") or ""), time.time() + ttl,
                  tuple(str(d.get("scope") or "").split()))


def exchange_code(client_id: str, secret: str, code: str, verifier: str, redirect: str) -> GToken:
    return _token_request({"grant_type": "authorization_code", "code": code, "redirect_uri": redirect,
                           "client_id": client_id, "client_secret": secret, "code_verifier": verifier})


def refresh(client_id: str, secret: str, refresh_token: str) -> GToken:
    """A new access token; Google hands out no new refresh token here, the old one stays."""
    return _token_request({"grant_type": "refresh_token", "refresh_token": refresh_token, "client_id": client_id,
                           "client_secret": secret})


# ------------------------------------------------------------------ quota (pure)
def _nth_sunday(year: int, month: int, n: int) -> int:
    """Day of the month of the n-th Sunday."""
    first = next(d for d in range(1, 8) if calendar.weekday(year, month, d) == 6)
    return first + 7 * (n - 1)


def reset_hour_utc(now: float) -> int:
    """1.11.2: the UTC hour Pacific midnight falls on at ``now`` – 7 in US daylight time (from the second Sunday of
    March 02:00 PST = 10:00 UTC to the first Sunday of November 02:00 PDT = 09:00 UTC), else 8. Pure arithmetic:
    Windows has no tz database and the program carries no tzdata; the US rule has been fixed since 2007."""
    year = time.gmtime(now).tm_year
    start = calendar.timegm((year, 3, _nth_sunday(year, 3, 2), 10, 0, 0, 0, 0, 0))
    end = calendar.timegm((year, 11, _nth_sunday(year, 11, 1), 9, 0, 0, 0, 0, 0))
    return QUOTA_RESET_DST_UTC_H if start <= now < end else QUOTA_RESET_UTC_H


def quota_day(now: float) -> str:
    """The quota day ``now`` falls into: Google counts per Pacific day (reset_hour_utc to reset_hour_utc)."""
    return time.strftime("%Y-%m-%d", time.gmtime(now - reset_hour_utc(now) * 3600))


def next_reset(now: float) -> float:
    """When the next quota day begins (UTC timestamp)."""
    shifted = now - reset_hour_utc(now) * 3600
    day_start = shifted - (shifted % 86400)
    nxt = day_start + 86400
    return nxt + reset_hour_utc(nxt + QUOTA_RESET_UTC_H * 3600) * 3600


@dataclass
class Quota:
    day: str = ""
    used: int = 0                       # units of QUOTA_DAY (playlists)
    uploads: int = 0                    # calls of UPLOADS_DAY (videos.insert)
    refused: str = ""                   # Google itself said "no more uploads today", not even chunks: "quota" | "channel"
    units_refused: bool = False         # … "units used up" to a playlist step

    def roll(self, now: float):
        day = quota_day(now)
        if self.day != day:
            self.day, self.used, self.uploads, self.refused, self.units_refused = day, 0, 0, "", False

    def allows(self, now: float, uploads: int = 1, units: int = 0, sending: bool = True) -> bool:
        """``uploads`` new calls of videos.insert and ``units`` for playlists; ``sending`` = the video is not up yet."""
        self.roll(now)
        return (not (sending and self.refused) and self.uploads + uploads <= UPLOADS_DAY
                and (not units or (not self.units_refused and self.used + units <= QUOTA_DAY)))

    def spend(self, now: float, uploads: int = 1, units: int = 0):
        self.roll(now)
        self.uploads += uploads
        self.used += units

    def refuse(self, now: float, what: str):
        """Google said no for today: "quota" (the project's uploads), "channel" (the channel's own limit), "units"."""
        self.roll(now)
        if what == "units":
            self.units_refused = True
        else:
            self.refused = what

    @classmethod
    def from_dict(cls, d) -> "Quota":
        d = d if isinstance(d, dict) else {}
        try:
            used, uploads = max(0, int(d.get("used") or 0)), max(0, int(d.get("uploads") or 0))
        except (TypeError, ValueError, OverflowError):
            return cls()
        refused, units_refused = d.get("refused"), d.get("units_refused") is True
        if "uploads" not in d:                          # counted before FSC-0020: 1 600 units per upload, in one pool
            if refused is True:                         # Google's own "used up" stood as used = QUOTA_DAY: how many
                used, refused, units_refused = 0, "quota", True         # there were is not known, today nothing goes
            uploads, used = divmod(used, OLD_UPLOAD_COST)
        return cls(str(d.get("day") or ""), used, uploads, refused if refused in ("quota", "channel") else "",
                   units_refused)


# ------------------------------------------------------------------ the queue (pure)
def _finite(v) -> bool:
    try:
        return math.isfinite(v)
    except OverflowError:                                # an int too big for a float
        return False


@dataclass
class Job:
    rel: str                         # file relative to the recordings folder ("Clips/x.mp4", "Farming/y.mkv", "z.mkv")
    kind: str = "clip"               # clip | round
    title: str = ""
    description: str = ""
    added: float = 0.0
    session: str = ""                # Google's resumable session URI once the upload was opened
    size: int = 0
    attempts: int = 0
    video: str = ""                  # 1.11: the uploaded video's id while the playlist step is still due
    ident: str = ""                  # 1.57.174: which file it was when queued (``identity``); "" = queued before that
    tracks: int = 0                  # FSC-0021: a round's OBS tracks (obsrec.rec_track_mask), 0 = not known. FSC-0099: or obsrec.Named
    copy: str = ""                   # … what the session sends: a name in Uploader.cache, PLAIN, or "" = the whole file
    copy_ident: str = ""             # … which file that copy is
    copy_mix: str = ""               # … a round: the sources it was made for (another choice: made again)
    mix: bool = False                # … a clip: its first track is for certain the sound chosen for it (Clip.mix)
    ended: bool = False              # FSC-0032: the last bytes went out – without Google's answer it may be up
    held: bool = False               # … waits for the user's yes (queued by an older version, Uploader.held)
    look: bool = False               # FSC-0066: queued by a version that did not notice a clip it could not cut (_length_fits)
    hide: bool = False               # FSC-0126: the names in it are hidden: the switch was on while it waited; never false again
    edited: bool = False             # … not in this clip: it was exported in an editor (Clip.edited), its picture is as wanted
    copy_cover: str = ""             # … what the copy hides (uploadcover.Wish.key), "" = nothing
    folder: str = ""                 # FSC-0087: the recordings folder ``rel`` is in (filekey.place_of); "" = not known: an older version's
    known = True                     # FSC-0073 (no field, never stored): queued in this session, from the index; else _proof
    proved = True                    # FSC-0126 (as ``known``): so was ``edited``; else _proof_edited
    made = ""                        # (no field, never stored) the copy made of it, or that went up: "names", "sound" (Uploader.steps)
    far = None                       # (no field, never stored) … how much of it is written (0–100), while that is known
    now = False                      # (no field, never stored) „Jetzt hochladen“: neither a lobby, a round nor DBD holds it up

    @classmethod
    def from_dict(cls, d) -> "Job | None":
        if not isinstance(d, dict) or not str(d.get("rel") or ""):
            return None
        if fsops.rel_path(".", str(d["rel"])) is None:     # 1.38.20 (audit): the file is user-writable – a
            return None                                     # "../x" or "C:/x" never reaches os.path.join below
        fields = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        if not valid_session(fields.get("session")):          # 1.38.57: the Bearer token goes only to Google
            fields["session"] = ""
        # audit (fuzzed): the stored types were taken as they came – {"rel": 5} or {"size": "x"} in a hand-edited
        # or damaged file made a Job the uploader failed on at every tick (TypeError, queue stuck).
        # No file name → no job; any other field of the wrong type starts as if it had not been stored.
        if not isinstance(d["rel"], str):
            return None
        if os.path.splitext(d["rel"])[1].lower() not in VIDEO_EXTS:      # 1.57.174: only what the page would queue
            return None
        for key in ("kind", "title", "description", "session", "video", "ident", "copy", "copy_ident", "copy_mix",
                    "copy_cover", "folder"):
            if key in fields and not isinstance(fields[key], str):
                del fields[key]
        if fields.get("copy") and not COPY_RE.fullmatch(fields["copy"]):
            del fields["copy"]                             # a hand-edited name never leaves the cache folder; "needs no
        if fields.get("mix") is not True:                  # copy" is looked at again, not believed
            fields.pop("mix", None)
        if fields.get("edited") is not True:
            fields.pop("edited", None)
        for key in ("ended", "held", "hide"):                      # anything but a clear no: the careful side
            if key in fields:
                fields[key] = fields[key] is not False
        for key in ("size", "attempts", "tracks"):
            v = fields.get(key)
            if key in fields and (isinstance(v, bool) or not isinstance(v, int) or v < 0):
                del fields[key]
        if fields.get("folder") and "|" not in fields["folder"]:
            fields["folder"] = filekey.place_of("", "", fields["folder"])
        fields["look"] = d.get("look") is not False
        added = fields.get("added")
        if "added" in fields and (isinstance(added, bool) or not isinstance(added, (int, float))
                                  or not _finite(added)):
            del fields["added"]
        if fields.get("kind") not in ("clip", "round"):
            fields["kind"] = "round"                       # the stricter one: needs the tracks of its index entry
        job = cls(**fields)
        job.known = job.proved = False                    # read from the file
        return job


def _done_event(job: Job) -> dict:
    """The index of ``folder``, where it was uploaded from, gets the link."""
    return {"rel": job.rel, "kind": job.kind, "id": job.video, "url": video_url(job.video), "ident": job.ident, "folder": job.folder}


def _unborn(ident: str) -> str:
    """An identity without the time the file was made: a copy is made later."""
    return "-".join(ident.split("-")[:2])


def alike(a: str, b: str) -> bool:
    """Two identities may be of one file, or of a copy of it: only for not uploading it twice."""
    return bool(a and b) and _unborn(a) == _unborn(b)


def _one_entry(a: dict, b: dict) -> bool:
    """FSC-0073: two "done" events mean one entry of one index – the same name in the same folder: only the newer link counts.
    Where one does not say its folder, the same file, as far as both say that."""
    if a["rel"] != b["rel"]:
        return False
    if a.get("folder") and b.get("folder"):
        return a["folder"] == b["folder"]
    return alike(a["ident"], b["ident"]) if a.get("ident") and b.get("ident") else True


def _one_job(a: Job, b: Job) -> bool:
    """Both would send the same file: one name in one folder, or in what may be one."""
    if os.path.normcase(os.path.normpath(a.rel)) != os.path.normcase(os.path.normpath(b.rel)):
        return False
    return a.folder == b.folder or filekey.may_be(a.folder, b.folder) and (not (a.ident and b.ident) or alike(a.ident, b.ident))


def _once(jobs) -> list:
    """FSC-0032: each file once. Of several the one that may be up already: its video, then its end sent (FSC-0073: before
    a session, which would open a new one when it is gone), then its session, else the first."""
    out = []
    for j in jobs:
        i = next((i for i, k in enumerate(out) if _one_job(j, k)), None)
        if i is None:
            out.append(j)
        elif (bool(j.video), j.ended, bool(j.session)) > (bool(out[i].video), out[i].ended, bool(out[i].session)):
            out[i] = j
    return out


def identity(st) -> str:
    """1.57.174 (audit): which file a queued name meant (fsops.identity). The name alone is relative to the
    recordings folder: with another folder chosen meanwhile, another video of the same name went up under the first
    one's title."""
    return fsops.identity(st)


class OtherFile(OSError):
    """The file under a queued name is not the one that was queued."""


def open_source(folder: str, path: str, ident: str = "", hold: bool = False):
    """The queued video for reading – a plain file really inside the recordings folder (fsops.open_inside: the program
    reads with administrator rights) and still the one queued. ``hold``: nobody changes or swaps it while it is open."""
    fh = fsops.open_inside(folder, path, hold)
    if ident and not fsops.same_file(ident, identity(os.fstat(fh.fileno()))):
        fh.close()
        raise OtherFile("another file under the queued name")
    return fh


class NotStored(Exception):
    """FSC-0032: the queue could not be written – what was to be sent stays here until it can."""


class Spent(Exception):
    """FSC-0073: the day's units are used up: not asked for."""


class Interrupted(Exception):
    """The copy was not finished: a round began, the job was taken out, the program ends."""


def _ffmpeg_says(stream, at):
    """``at(seconds)`` for each place in the video ffmpeg says it has reached (-progress)."""
    with stream:
        for line in stream:
            key, _eq, value = line.partition(b"=")
            if key == b"out_time_us" and value.strip().isdigit():
                at(int(value) / 1e6)


def _ffmpeg(args: list, stop, limit=COPY_MAX_S, picture: list | None = None, at=None) -> tuple:
    """(exit code, stderr) of an ffmpeg run that ``stop()`` ends (Interrupted); after ``limit`` seconds it hangs. FSC-0126:
    ``picture`` = it works on the picture: below every other program, what it writes to its output is put into that list.
    ``at``: _ffmpeg_says, in a thread – then nothing else comes out of it."""
    exe = obsrec.ffmpeg_exe()
    if not exe:
        raise YouTubeError(_("ffmpeg fehlt"), "wait")
    with _RUN_LOCK:                                        # starting it can take long (a virus scanner looks at it)
        if stop():
            raise Interrupted()
        says, into = (None, subprocess.DEVNULL if picture is None else subprocess.PIPE) if at is None else os.pipe()
        try:
            p = subprocess.Popen([exe, "-hide_banner", "-nostdin", *(["-progress", "pipe:1"] if at else []), *args],
                                 stdin=subprocess.DEVNULL, stdout=into, stderr=subprocess.PIPE,
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0)
                                 | (0 if picture is None else getattr(subprocess, "BELOW_NORMAL_PRIORITY_CLASS", 0)))
        except BaseException:
            if says is not None:
                os.close(says)
            raise
        finally:
            if says is not None:                           # ffmpeg has its own: the reading ends with it
                os.close(into)
        _RUNNING.append(p)
    end, reader = time.monotonic() + limit, None
    try:
        if says is not None:
            reader = threading.Thread(target=_ffmpeg_says, args=(os.fdopen(says, "rb"), at), name="youtube-progress", daemon=True)
            reader.start()
        if stop():                                         # while it started: Uploader.quit did not wait for that
            raise Interrupted()
        while True:
            try:
                out, err = p.communicate(timeout=COPY_POLL_S)
            except subprocess.TimeoutExpired:
                if stop():
                    raise Interrupted() from None
                if time.monotonic() > end:
                    raise YouTubeError(_("die Kopie mit nur einer Tonspur ist nicht gelungen") if picture is None else
                                       _("ffmpeg konnte das Bild nicht verdecken"), "file") from None
                continue
            if p.returncode and stop():                    # ended by Uploader.quit
                raise Interrupted()
            if picture is not None:
                picture.append(out or b"")
            return p.returncode, err or b""
    finally:
        try:
            if p.poll() is None:
                p.kill()
                p.communicate(timeout=KILL_S)
        except (OSError, subprocess.SubprocessError) as e:
            log.info("YouTube: ffmpeg did not end (%s)", e.__class__.__name__)
        finally:
            _RUNNING.remove(p)
            if reader is not None and reader.ident:        # nothing is said any more once this is over
                reader.join(1)


def sound_tracks(path: str, stop=lambda: False, *limit) -> tuple:
    """(audio tracks, seconds – 0.0 when the file does not say, whether it is nothing but one picture and those) of a
    video. An error when ffmpeg did not list it to the end – never "no sound": the file would go up with every track.
    ``limit``: _ffmpeg's."""
    _rc, err = _ffmpeg(obsrec.media_input(path), stop, *limit)     # 1 also when all is well: no output was asked for …
    length = obsrec.DURATION_RE.search(err)
    videos, streams = err.count(b" Video:"), len(re.findall(rb"^\s*Stream #0:\d+", err, re.M))
    if not videos or LISTED not in err:                    # … which it says after the list
        raise YouTubeError(_("die Datei lässt sich nicht lesen"), "file")
    n = len(obsrec.AUDIO_STREAM_RE.findall(err))
    return (n, int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3]) if length else 0.0,
            videos == 1 and streams == 1 + n)


EVERY = "0:a?"                     # ``sound`` of write_copy, its map: every audio track as it is


def write_copy(src: str, dst: str, sound: tuple, seconds: float, stop=lambda: False, hold=None, cover=None, tracks: int = 0,
               tell=None) -> str:
    """``src`` with its picture and the one ``sound`` (obsrec.one_sound; or none) as ``dst``; only a mix is encoded, never
    the picture. The result must have as many tracks and be as long as the original – what is heard in it is not
    checked. ``hold``: opens ``dst`` so that nobody changes it while it is looked at; its ``identity`` is returned (""
    without). FSC-0126: ``cover`` (uploadcover.Cover) = the picture is encoded with these places hidden, in the same run; the
    sound may then be EVERY one of the ``tracks`` there are. ``tell(percent)``: how far that is."""
    flt, amap = sound
    want = tracks if amap == EVERY else 1 if amap else 0
    if cover is not None:
        rc, err = _covered(src, dst, sound, seconds, stop, cover, tell)
    else:
        args = ["-loglevel", "error", "-y", *obsrec.media_input(src)]
        args += (["-filter_complex", flt] if flt else []) + ["-map", "0:v:0"] + (["-map", amap] if amap else ["-an"])
        args += ["-c", "copy"] + (["-c:a", "aac", "-b:a", "160k"] if flt else [])
        rc, err = _ffmpeg([*args, dst], stop)
    with (hold() if hold is not None else contextlib.nullcontext()) as fh:
        n, length, _only = sound_tracks(dst, stop) if rc == 0 else (-1, 0.0, False)
        if cover is not None and (rc or n != want or not length or uploadcover.size_of(dst) != cover.size):
            log.info("YouTube: covered copy failed (%s, %s of %s tracks, %.1f of %.1f s)", rc, n, want, length, seconds)
            raise YouTubeError(_("die Festplatte ist voll") if b"No space left" in err else _("ffmpeg konnte das Bild nicht verdecken"), "file")
        if n != want or length < seconds - max(obsrec.JOIN_SLACK_S, seconds * obsrec.JOIN_SLACK):
            log.info("YouTube: copy failed (%s, %s tracks, %.1f of %.1f s, %s bytes of messages)", rc, n, length, seconds, len(err))
            raise YouTubeError(_("die Kopie mit nur einer Tonspur ist nicht gelungen") if n != want else
                               _("das Video ist unvollständig, es endet früher, als die Datei angibt"), "file")
        return identity(os.fstat(fh.fileno())) if fh is not None else ""


def _covered(src: str, dst: str, sound: tuple, seconds: float, stop, cover, tell=None) -> tuple:
    """The one run that hides ``cover`` in the picture and takes the ``sound`` along: (exit code, stderr). A graphics-card
    encoder that gives up is followed by the CPU, once (encoders.gave_up)."""
    flt, amap = sound
    graph, folder = cover.graph + (";" + flt if flt else ""), ""
    rest = ["-map", "[vout]"] + (["-map", amap] if amap else ["-an"])
    ext = os.path.splitext(dst)[1].lower()

    def run(how):
        args = ["-loglevel", "error", "-y", *obsrec.media_input(src), *graph_args, *rest, *how.video_args(ext)]
        args += ["-c:a", "aac", "-b:a", "160k"] if flt else ["-c:a", "copy"]
        rc, err = _ffmpeg([*args, dst], stop, uploadcover.limit(seconds), [], tell and (lambda at: tell(min(99, int(100 * at / seconds))) if seconds > 0 else None))
        return args, rc, err
    try:
        graph_args = ["-filter_complex", graph]
        if uploadcover.long_graph(graph, [src, dst]):         # many kept boxes: a command line ends at 32767 characters
            folder = tempfile.mkdtemp(prefix="fogscout-")
            graph_args = uploadcover.graph_file(folder, graph)
        args, rc, err = run(cover)
        if encoders.gave_up(args, rc, err.decode("utf-8", "replace")):
            log.info("YouTube: the graphics card gave up on a covered copy (%s), the CPU does it", rc)
            _args, rc, err = run(cover.on_cpu())
        return rc, err
    finally:
        uploadcover.drop_graph(folder)


def sound_unknown_text(why: str) -> str:
    """Why a video stays here with the box ticked (obsrec.SoundUnknown)."""
    if why == "none":
        return _("für den Ton ist keine Quelle gewählt (Einstellungen → Aufnahmen → „Sofort-Clip (F8) mit Ton von“)")
    if why == "own":
        return _("keine der gewählten Tonquellen gibt es in dieser Aufnahme einzeln: Fog Scout nimmt Spiel und Hintergrund "
                 "zusammen als PC-Ton auf. Ohne das Häkchen „Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch")
    if why == "clip":
        return _("bei diesem Clip ist nicht sicher, dass seine erste Tonspur nur die gewählten Quellen enthält. Ohne das "
                 "Häkchen „Nur den hörbaren Ton hochladen“ geht er mit allen Tonspuren hoch")
    return _("die gewählten Tonquellen lassen sich in dieser Aufnahme nicht trennen. Ohne das Häkchen "
             "„Nur den hörbaren Ton hochladen“ geht sie mit allen Tonspuren hoch")


def says_tracks(tracks) -> bool:
    """What an index says of the audio tracks of a round (obsrec.round_tracks) is a word at all."""
    return isinstance(tracks, obsrec.Named) or type(tracks) is int and tracks > 0


def valid_session(uri) -> bool:
    """1.38.57 (security review): a resumable session URI gets the Bearer token – and it comes back from
    ``QUEUE_FILE``, which anything running as the user can write. Only one on Google's upload
    host (scheme, host and port of ``ENDPOINTS["upload"]``: https://www.googleapis.com) is used, and only for uploads
    (FSC-0021: its path too – the token opens the rest of the API as well);
    any other is dropped and a new session opened."""
    if not isinstance(uri, str) or not uri:
        return False
    try:
        u, want = urllib.parse.urlsplit(uri), urllib.parse.urlsplit(ENDPOINTS["upload"])
        port, want_port = u.port, want.port
    except ValueError:
        return False
    return (u.scheme == want.scheme and u.hostname == want.hostname and port == want_port
            and u.path == want.path and "@" not in u.netloc)


def describe(kind: str, label: str, who: str, t: float, seconds: float = 0.0) -> tuple:
    """(title, description) of a video from what the program knows – map, role/killer, time; no player names."""
    when = time.strftime("%d.%m.%Y %H:%M", time.localtime(t)) if t else ""
    head = " – ".join(p for p in (label, who) if p) or "Dead by Daylight"
    title = (_("Clip: {what}", what=head) if kind == "clip" else head)
    if when:
        title += f" · {when}"
    lines = ["Dead by Daylight" + (f" – {label}" if label else "")]
    if who:
        lines.append(who)
    if when:
        lines.append(when)
    if seconds:
        lines.append(_("Dauer {d}", d=fmt_duration(seconds)))
    lines.append(_("Aufgenommen mit Fog Scout"))
    return title[:100], "\n".join(lines)[:5000]


def metadata(job: Job, privacy: str) -> dict:
    privacy = privacy if privacy in dict(PRIVACY) else "private"
    return {"snippet": {"title": job.title or "Dead by Daylight", "description": job.description,    # never the file's name
                        "categoryId": CATEGORY_GAMING, "tags": ["Dead by Daylight", "DbD", "Fog Scout"]},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False}}


# ------------------------------------------------------------------ resumable upload (requests only)
def start_upload(access: str, size: int, meta: dict) -> str:
    """Open a resumable session: the session URI the chunks go to. This is the videos.insert the quota counts."""
    body = json.dumps(meta).encode("utf-8")
    headers = {"Authorization": f"Bearer {access}", "Content-Type": "application/json; charset=UTF-8",
               "X-Upload-Content-Type": "video/*", "X-Upload-Content-Length": str(int(size))}
    _status, h, _body = _call(ENDPOINTS["upload"] + "?uploadType=resumable&part=snippet,status", body, headers)
    uri = h.get("location", "")
    if not valid_session(uri):                          # 1.38.57: none, or not on Google's upload host
        raise YouTubeError(_("keine Upload-Sitzung erhalten"), "net")
    return uri


def _range_end(h: dict) -> int:
    """Bytes Google confirmed from a 308 answer's Range header ("bytes=0-1234567"): the next byte to send."""
    r = str(h.get("range") or "")
    if "-" in r:
        try:
            return int(r.rsplit("-", 1)[1]) + 1
        except ValueError:
            pass
    return 0


def send_chunk(access: str, session: str, path: str, start: int, size: int, chunk: int | None = None,
               source=None, stop=lambda: False) -> tuple:
    """PUT the bytes from ``start`` (``chunk`` of them, CHUNK by default): ("more", next_start) or ("done", video id).
    ``source``: opens the file (``open_source``; default: ``path`` as it is). ``stop()`` true once the bytes are read:
    they are not sent (Interrupted)."""
    with (source() if source is not None else open(path, "rb")) as fh:
        fh.seek(start)
        data = fh.read(min(chunk or CHUNK, size - start))
    if stop():
        raise Interrupted()
    end = start + len(data)
    headers = {"Authorization": f"Bearer {access}", "Content-Type": "video/*",
               "Content-Range": f"bytes {start}-{end - 1}/{size}"}
    status, h, body = _call(session, data, headers, "PUT")
    if status == 308:
        return "more", _range_end(h)
    vid = str(_parse(body).get("id") or "")
    if not vid:
        raise YouTubeError(_("Antwort ohne Video-ID"), "net", NO_ID)
    return "done", vid


def resume_point(access: str, session: str, size: int) -> tuple:
    """Ask Google how far a session got: ("more", next_start), ("done", video id), ("lost", 0) when it is done and the
    answer names no video, or ("gone", 0) when the session is no more (then a new one is opened – and counted again –
    unless its last bytes were sent: Job.ended)."""
    headers = {"Authorization": f"Bearer {access}", "Content-Range": f"bytes */{size}"}
    try:
        status, h, body = _call(session, b"", headers, "PUT")
    except YouTubeError as e:
        if e.kind == "gone":
            return "gone", 0
        raise
    if status == 308:
        return "more", _range_end(h)
    vid = str(_parse(body).get("id") or "")
    return ("done", vid) if vid else ("lost", 0)


def keep_sound(data: dict, current: dict, up) -> str:
    """FSC-0032 (user): an import of settings changes nothing about whose voices the waiting uploads carry – ``data`` keeps
    this PC's choice as long as ``up`` has some. The hint for the user, "" = nothing of the file was left out. FSC-0126: nor
    does it show a name that is hidden in them: the boxes stay, and the switch stays on; the file may switch it on."""
    if up is None or (up.ready and not up.unsaved and all(j.video for j in up.jobs)):    # unsaved: the file may name more
        return ""
    other = [k for k in ("rec_clip_sources", "youtube_one_sound") if k in current and data.get(k) != current[k]]
    hides, names = uploadcover.wanted(current), []
    if hides or not up.ready or up.unsaved or any(j.hide and not j.video for j in up.jobs):
        names = [k for k in ("clip_censor_boxes", "clip_censor_formats", "clip_censor_style") if k in current and data.get(k) != current[k]]
        names += ["clip_censor_on"] if hides and not uploadcover.wanted(data) else []
    data.update({k: copy.deepcopy(current[k]) for k in other + names})
    hints = [_("Solange YouTube-Uploads warten, bleiben die Tonauswahl für Sofort-Clips und „Nur den hörbaren Ton "
               "hochladen“ so, wie sie jetzt sind.")] if other else []
    if names:
        hints.append(_("Solange YouTube-Uploads warten, bleiben auch „Namen zensieren“ und die gemerkten Kästen so, wie sie jetzt sind."))
    return " ".join(hints)


def video_url(video_id: str) -> str:
    return VIDEO_URL.format(id=video_id)


# ------------------------------------------------------------------ playlists (1.11, SCOPE_MANAGE)
def list_playlists(access: str, count=lambda: None) -> list:
    """The user's own playlists: [(id, title), …]. playlists.list mine=true; ``count()`` before each page (LIST_COST)."""
    out, token, pages = [], "", 0
    while pages < PLAYLIST_PAGES:
        q = {"part": "snippet", "mine": "true", "maxResults": "50"}
        if token:
            q["pageToken"] = token
        count()
        _s, _h, body = _call(ENDPOINTS["playlists"] + "?" + urllib.parse.urlencode(q), None,
                             {"Authorization": f"Bearer {access}"})
        pages += 1
        d = _parse(body)
        for it in d.get("items") or []:
            if isinstance(it, dict) and it.get("id"):
                snippet = it.get("snippet") if isinstance(it.get("snippet"), dict) else {}
                out.append((str(it["id"]), str(snippet.get("title") or it["id"])))
        token = str(d.get("nextPageToken") or "")
        if not token:
            break
    return out


def add_to_playlist(access: str, playlist_id: str, video_id: str):
    """playlistItems.insert (PLAYLIST_COST): the video at the end of the playlist. Errors raise YouTubeError."""
    body = json.dumps({"snippet": {"playlistId": playlist_id,
                                   "resourceId": {"kind": "youtube#video", "videoId": video_id}}}).encode("utf-8")
    _call(ENDPOINTS["items"] + "?part=snippet", body,
          {"Authorization": f"Bearer {access}", "Content-Type": "application/json; charset=UTF-8"})


# ------------------------------------------------------------------ the thread
class Beside(NamedTuple):
    """FSC-0132: a folder with recordings beside the normal one. Only what is for certain of it is taken for its own."""
    folder: str                           # "" = its drive is away
    place: str
    names: frozenset                      # … and what a file's key calls it


class Uploader(threading.Thread):
    """Keeps the login and works the queue: one job at a time, chunk by chunk, only while not ``paused`` (a round
    runs) and while the day's quota allows. ``post(kind, data)``: "status" -> (text, ok); "token" -> the protected
    refresh token to keep ("" = forget); "queue" -> [job dicts] whenever it changes; "store" -> "ok" once the queue lies
    in its file, "broken" when that could not be read; "progress" -> (rel, sent, size); "done" -> {rel, kind, id, url};
    "failed" -> {rel, kind, why, maybe} (``maybe``: it may be up, only the answer is missing);
    1.11: "playlists" -> {ok, why, items: [[id, title], …]}; "playlist" -> {rel, kind, ok, playlist, why}."""

    def __init__(self, post, opener=None, cache: str = "", store: str = ""):
        super().__init__(name="youtube", daemon=True)
        self._post = post
        self._open = opener or launch.open_url
        self.cmds = queue.Queue()
        self.on = False                   # clips go up by themselves (the queue is worked either way)
        self.client_id, self.secret = "", ""
        self.privacy = "private"
        self.manage = False               # 1.11: playlists wanted (the login then asks for SCOPE_MANAGE)
        self.playlists = {}               # kind -> playlist id ("" = none)
        self._scopes = ()                 # what the current login grants (known after a token answer)
        self._probed = False              # a token answer was fetched just to learn the scopes
        self.folder = ""
        self.cache = cache                # FSC-0021: the program's own folder for copies with one audio track …
        self.one_sound = False            # … wanted …
        self.sources = obsrec.DEFAULT_CLIP_SOURCES     # … with these sources (rounds)
        self.paused = False
        self.hold_back = lambda: False    # FSC-0073: the app's word whether a lobby or a round has begun, asked on this thread …
        #                                   … right before anything goes out: ``paused`` is told only with the window's next tick
        self.awaited = lambda rel, ident, place: False    # FSC-0087: … and whether the file's entry still waits for its index
        self.choice = dict                # FSC-0126: the settings of uploadcover.KEYS as they are now, asked on this thread …
        self.game_open = lambda: False    # … and whether DBD's window is there: no picture is worked on then
        self._hid = False                 # … it was on while the queue could not be read yet (latch)
        self._unsure = {}                 # … (name, which file) -> why its game picture was not found: not looked for again
        self.jobs: list = []
        self.quota = Quota()
        self.store = store                # FSC-0032: the file of both ("" = only in memory, for the tests) …
        self._jobs_loaded = False         # … was read, or there was none
        self._old = None                  # … (jobs, count) of the settings, for as long as there is none
        self.unsaved = ""                 # … why it could not be read or written the last time (an exception's name) …
        self._save_at = 0.0               # … and when it is tried again
        self._stored = False              # … "store" was told
        self._hold_all = False            # what is read waits for the user's yes (hold)
        self._sound = (False, obsrec.DEFAULT_CLIP_SOURCES)       # the choice of the sound the queue stands under (in its file) …
        self._began = None                # … and the one this start came with
        self._asked_at = 0.0              # when the last request went out: its answer counts for that day
        self.state = "off"                # off | no_id | login_needed | linking | linked | error
        self.status = _("YouTube: aus")
        self._said = (self.status, True)  # … without what _say adds
        self._token = spotify.Token()
        self._refresh = ""
        self._login = None
        self._login_at = 0.0
        self._verifier = ""
        self._redirect = ""
        self._retry_at = 0.0
        self._expired_once = False        # 1.46.4: a 401 refreshes the token once; a second one counts as an error
        self._sent = {}                   # _id(job) -> bytes Google confirmed (this session of the program)
        self._stuck = {}                  # … -> (highest byte confirmed, chunks since that brought nothing new)
        self.place = ""                   # FSC-0073: which folder that is, whatever letter its drive has (obsrec.place_of)
        self._names = frozenset()         # FSC-0087: … and what else a file's key calls it (filekey.place_at) …
        self._more = ()                   # FSC-0132: the other folders with recordings (Beside): their uploads go up as well
        self._path = ""                   # … its path as a place: another drive may have had that
        self._gone = False                # … it cannot be read, so which one it is is not known: its own jobs may say another place
        self._copies = set()              # ids of videos whose own folder is not there: a copy of the file may take the link
        self._keep = False                # the queue's file is an older version's: kept before it is written over (_save)
        self._told_in = ("", "")          # (folder, place) the waiting links were told for last
        self._busy = None                 # the job the thread works on now
        self._untold = set()              # ids of videos that were up when the program ended: told again once the folder is known
        self._waits = {}                  # _id(job) -> (until, why, ok, pause): this one waits (room, drive, its file), not the others
        self._checked = set()             # copies looked at in this session, each with what it was found right for
        self._swept = False               # copies nobody waits for were taken away (once, when the folder is known)
        self._trash, self._trash_at = set(), 0.0     # copies that could not be deleted yet, the next try
        self._lock = threading.RLock()    # jobs and quota with their file: the app's thread adds and takes out
        self._leaving = False
        self._resting = False             # FSC-0081: "Minimal" (rest)
        self._lists = False              # … the playlists were asked for meanwhile
        self.told = {}                    # video id -> "done" event whose link the index does not have yet (in the file, too)
        self.reason = ""                  # why the last try failed (YouTubeError.kind) – for the diagnosis
        self._active = False              # 1.11.2: a chunk loop stopped only because its tick budget was up
        self.uploaded = 0                 # videos done since start (diagnosis)

    # ---- UI thread
    def configure(self, on: bool, client_id: str, secret: str, privacy: str, stored_token="", jobs=None, quota=None,
                  manage: bool = False, playlists=None, one_sound: bool = False, sources=None):
        """``jobs``, ``quota``: what the settings hold from before the queue had its own file (_load). ``sources``: as
        set_sources, for the first look at the queue."""
        if self._began is None:
            self._began = self._sound = self._choice(one_sound, sources)
        self._load(jobs, quota)
        self.cmds.put(("config", (bool(on), str(client_id or "").strip(), str(secret or "").strip(),
                                  str(privacy or "private"), str(stored_token or ""), bool(manage), {str(k): str(v or "") for k, v in dict(playlists or {}).items()},
                                  bool(one_sound))))
        self._choose(one_sound, sources)

    def set_folder(self, folder):
        self.cmds.put(("folder", str(folder or "")))

    def set_sources(self, sources):
        """FSC-0021: the sources of a round's one sound (obsrec.clip_choice)."""
        self.cmds.put(("sources", tuple(sources)))
        self._choose(None, sources)

    def _choice(self, one_sound, sources) -> tuple:
        return (self._sound[0] if one_sound is None else bool(one_sound),
                self._sound[1] if sources is None else tuple(k for k in (*obsrec.SOURCES, obsrec.PC) if k in sources))

    def _choose(self, one_sound, sources):
        """FSC-0032: the user's choice of the sound goes into the queue's file as well: when the settings lose it, the next
        start sees that and asks (_load)."""
        with self._lock:
            now = self._choice(one_sound, sources)
            if now != self._sound:
                self._sound = now
                if self._jobs_loaded and (self.jobs or self.unsaved):
                    self._save()

    def set_paused(self, paused: bool):
        self.cmds.put(("pause", bool(paused)))

    def set_state(self, paused: bool, sources, folder, place="", more=()):
        """FSC-0021: all at once – between single ones the uploader worked with half of them. ``place``: which folder it is
        (Recorder.place), "" = its path says it. ``more`` (FSC-0132): (folder, place) of the others."""
        self.cmds.put(("state", (bool(paused), tuple(sources), str(folder or ""), str(place or ""),
                                 tuple((str(f or ""), str(p)) for f, p in more if p))))
        self._choose(None, sources)

    def login(self):
        self.cmds.put(("login", None))

    def logout(self):
        self.cmds.put(("logout", None))

    def list_playlists(self):
        """1.11: fetch the channel's playlists once (LIST_COST) -> event "playlists"."""
        self.cmds.put(("playlists", None))

    @property
    def ready(self) -> bool:
        """The queue is known: something can be added."""
        return self._jobs_loaded or not self.store

    def add(self, job: Job) -> bool:
        """``job`` into the queue (nothing twice), in its file at once – False: not there yet, it is sent only then."""
        with self._lock:
            ok = self.ready
            if ok and not any(_one_job(j, job) for j in self.jobs):
                job.added = job.added or time.time()
                self.jobs = self.jobs + [job]
                ok = self._queue_changed()
        self.cmds.put(("add", None))                      # only wakes the thread
        return ok

    def remove(self, *rels, only=lambda _job: True) -> bool:
        """Out of the queue and its file, at once; the thread stops sending and deletes their copies. False: the file
        still names them – tried again until it does not. ``only``: which of these names are meant."""
        with self._lock:
            return self._take([j for j in self.jobs if j.rel in rels and only(j)])

    def hurry(self, job: Job, on: bool):
        """„Jetzt hochladen“ (the user: "auch hochladen kann wenn man in einer dbd runde bzw im spiel ist"): ``job`` alone goes up at
        once, whatever DBD does; ``on`` False: it waits with the others again. Counts until it is up or the program ends."""
        job.now = on
        self.cmds.put(("hurry", job))

    def _take(self, gone: list) -> bool:
        with self._lock:
            if not gone:
                return not self.unsaved
            self.jobs = [j for j in self.jobs if not any(j is g for g in gone)]
            ok = self._queue_changed()
            self.cmds.put(("remove", gone))
        return ok

    def _beside(self, folder: str):
        """FSC-0132: the other folder that ``folder`` (Job.folder) names; None = the normal one, or none of them."""
        return next((b for b in self._more if folder in b.names), None) if folder and folder not in self._names else None

    def beside(self) -> tuple:
        """FSC-0132: the paths of the other folders, for the window: none of their drives is asked."""
        return tuple(b.folder for b in self._more if b.folder)

    def beside_place(self, folder: str) -> str:
        """The place of the other folder that ``folder`` (Job.folder) names, "" = the normal one, or none of them."""
        b = self._beside(folder)
        return b.place if b is not None else ""

    def known_folder(self, job: Job) -> str:
        """``_home`` as it is known, without asking a drive."""
        b = self._beside(job.folder)
        return self.folder if b is None else b.folder

    def _home(self, job: Job) -> str:
        """The folder ``job`` lies in, "" = not there – or another drive has its letter by now."""
        b = self._beside(job.folder)
        if b is None:
            return self.folder
        return b.folder if b.folder and ("|" not in b.place or filekey.place_at(b.folder) == b.place) else ""

    # ---- FSC-0087: uploads of another recordings folder than the one of now wait until that is chosen again
    def _away(self, job: Job) -> bool:
        return self.other(job.folder)

    def here(self, folder: str, place: str) -> bool:
        """``folder`` (Job.folder, FileKey.place) is for certain the chosen one, which the app knows as ``place``. Not as long as
        this thread has not heard of that choice and the two texts differ."""
        return folder in ("", place) or self.place == place and (folder in self._names or folder == self._path)

    def other(self, folder: str) -> bool:
        """``folder`` is not the one chosen, nor one of those beside it. One that is not there now says too little of itself to rule out
        those it may be."""
        if self._beside(folder) is not None:
            return False
        if not (folder and self.place) or folder in self._names or folder in (self._path, self.place):
            return False
        return not (self._gone and filekey.maybe_same(folder, self.place))

    def _id(self, job: Job):
        """What is known of ``job`` in this session goes by its name – of a file in another folder by both."""
        b = self._beside(job.folder)
        if b is not None:
            return b.place, job.rel
        return (job.folder, job.rel) if self._away(job) else job.rel

    def elsewhere(self) -> list:
        """The jobs that wait for their folder. Not one that is up, or whose last bytes went out: for that nothing of the
        folder is needed, only Google's answer. Asked by the window too, so without the lock."""
        return [j for j in self.jobs if self._away(j) and not (j.video or j.ended)]

    def _mine(self) -> list:
        """The others: what there is to do now."""
        return [j for j in self.jobs if j.video or j.ended or not self._away(j)]      # one look: the window adds some meanwhile

    def take_elsewhere(self, asked: list) -> tuple:
        """Those of ``asked`` (elsewhere) that wait for their folder still, out of the queue: (how many, stored)."""
        with self._lock:
            gone = [j for j in self.elsewhere() if any(j is a for a in asked)]
            return len(gone), self._take(gone)

    def clear(self) -> bool:
        """"Alle Einstellungen zurücksetzen": nothing waits any more. The day's count stays – it is Google's.
        False: not stored – what the file still names waits for the user's yes, now and at the next start."""
        with self._lock:
            if self.ready and self._take(self.jobs):
                try:                                      # FSC-0087: it names the uploads of then, with their sessions
                    fsops.delete_inside(os.path.dirname(self.store), self.store + QUEUE_BEFORE)
                except OSError:
                    pass
                return True
            self.hold()
            return False

    def hold(self):
        """What is stored waits for the user's yes: the settings it was queued under are not there."""
        with self._lock:
            self._hold_all = True
            if self.held() != [j.rel for j in self.jobs if not j.video]:
                self._hold_jobs()
                self._queue_changed()

    def _hold_jobs(self):
        for j in self.jobs:
            j.held = j.held or not j.video                # one that is up only misses its playlist

    def held(self) -> list:
        """The names that wait for the user's yes."""
        with self._lock:
            return [j.rel for j in self.jobs if j.held]

    def release(self, idents: dict, place: str = "") -> list:
        """The user's yes to all that is held. ``idents``: rel -> which file it is now (``identity``), for those stored
        without one; what has none even so goes out – returned. ``place``: the folder they were looked at in."""
        with self._lock:
            for j in self.jobs:
                if j.held:
                    if not (j.ident or j.folder) and idents.get(j.rel):
                        j.folder = place
                    j.ident = j.ident or str(idents.get(j.rel) or "")
                    j.held = not j.ident
            lost = self.held()
            if lost:
                self._take([j for j in self.jobs if j.held])
            else:
                self._queue_changed()
        self.cmds.put(("add", None))
        return lost

    def rows(self) -> list:
        """The queue as the "queue" event tells it."""
        with self._lock:
            return [asdict(j) for j in self.jobs]

    def waiting(self) -> list:
        """[(Job, state, why)] for the window that shows the queue, asked without the lock. ``state``: "up" (only its playlist is to
        come), "busy", "held" (for the user's yes), "away" (its folder is another one), "later" (tried again, ``why``) or ""."""
        now, busy, out = time.time(), self._busy, []
        for j in list(self.jobs):
            until, why = self._waits.get(self._id(j), (0.0, ""))[:2]
            state = "up" if j.video else "busy" if j is busy else "held" if j.held else "away" if self._away(j) else "later" if until > now else ""
            out.append((j, state, why if state == "later" else ""))
        return out

    def steps(self, job: Job) -> list:
        """[(step, state)] of one upload for that window, asked without the lock. Steps: "names" (they are hidden in a copy), "sound" (a
        copy with one track), "send", "list" (into its playlist); states: "done", "run", "todo"."""
        up, busy = job.video, job is self._busy                       # (``up`` once: the thread may set it any moment)
        copied = job.copy not in ("", PLAIN) and any(k[0] == job.copy for k in list(self._checked))     # one of the last start may be gone
        if up:                                     # only what went up for certain: never a tick at names that are to be read
            first = job.made
        else:
            first = "names" if job.hide and not (job.edited and job.proved) else "sound" if copied or job.made == "sound" else ""
            copied = copied and (first != "names" or bool(job.copy_cover))
        out = [(first, "done" if up or copied else "run" if busy else "todo")] if first else []
        ready = not out or out[0][1] == "done"
        out.append(("send", "done" if up else "run" if busy and ready else "todo"))
        if self._playlist_for(job):
            out.append(("list", "run" if busy and up else "todo"))
        return out

    def links(self, ids=None) -> list:
        """FSC-0073: the "done" events of links the index does not have yet, as far as it is known where they belong: with ``place``
        for the entry of this very file in that folder, whatever is chosen (Recorder.set_link). FSC-0087: one whose own folder is
        not there (``_copies``) goes to a copy of its file in the folder of now, ``place`` is "" then. One of an older version
        without both is for the entry of that name in the folder of now. The others wait. Without the lock."""
        out = []
        for d in list(self.told.values()):
            folder, ident = d.get("folder", ""), d.get("ident", "")
            if ids is not None and d["id"] not in ids:
                continue
            if (b := self._beside(folder)) is not None:
                folder = b.place
            elif folder and self._names and folder not in self._names:
                if not ident or d["id"] not in self._copies:
                    continue
                folder, ident = "", _unborn(ident)
            elif ident and not folder:
                continue
            out.append({**{k: d[k] for k in ("rel", "kind", "id", "url")}, "ident": ident, "place": folder})
        return out

    def linking(self, rel: str, place: str = "") -> bool:
        """The file is up, or its last bytes are out and Google's answer is due, and the index has no link yet: no first
        upload of it now. ``place``: the folder it is in, "" = the one told last. Rather once too often: a link that does not say
        for certain that it is of another folder counts for every one. Asked by the window, so without the lock (it is held while
        the queue is written)."""
        job, place = self._busy, place or self._told_in[1]
        return any(d["rel"] == rel and filekey.may_be(d.get("folder", ""), place) for d in list(self.told.values())) or \
            (job is not None and job.rel == rel and job.ended and filekey.may_be(job.folder, place) and not self._has(job))

    def twin(self, rel: str, ident: str) -> bool:
        """FSC-0087: the same file as ``ident`` waits for its upload, or its video for its link, in whatever folder it was queued."""
        busy = self._busy                                 # taken out while Google's last answer is due: it may be up
        return any(j.rel == rel and alike(j.ident, ident) for j in self.jobs + ([busy] if busy is not None and busy.ended else [])) or \
            any(d["rel"] == rel and alike(d.get("ident", ""), ident) for d in list(self.told.values()))

    def _note(self, new: dict):
        """A link more to be told; an older one for the same entry is not any more."""
        with self._lock:
            self.told = {**{k: d for k, d in self.told.items() if not _one_entry(new, d)}, new["id"]: new}

    def link_kept(self, _rel: str, video_id: str):
        """FSC-0071: the index has this link, or has no such entry: it is not told again."""
        with self._lock:
            left = {k: d for k, d in self.told.items() if d["id"] != video_id}
            if len(left) < len(self.told):
                self.told = left
                self._save()

    def moved(self, rel: str, now: str, place: str):
        """FSC-0087: the recording ``rel`` in the folder ``place`` is called ``now``: so is the one its waiting link is for."""
        with self._lock:
            hit = [d for d in self.told.values() if d["rel"] == rel and d.get("folder") and
                   (d["folder"] == place or {d["folder"], place} <= self._names)]
            for d in hit:
                d["rel"] = now
            if hit:
                self._save()

    def flush(self) -> bool:
        """The program ends: what could not be written is tried once more. FSC-0071: whoever holds the lock is writing it
        now – not waited for without end, FSC-0073: and how that went is known only afterwards."""
        if not self._lock.acquire(timeout=FLUSH_LOCK_S):
            return False
        try:
            return not self.unsaved or self._save()
        finally:
            self._lock.release()

    # ---- the file of the queue (both threads, under the lock)
    def _load(self, rows=None, quota=None):
        """Once. Without a file the old values of the settings are taken over: they go up only after the user's yes, and
        a session among them may be one whose last bytes were sent. As soon as the file lies there it alone counts –
        "store" tells the app to empty the old values. The user is asked too when the file was written under another
        choice of the sound than the settings hold now, and for a row that does not say which file it meant.
        Broken: kept as ``.broken``, starts empty. Not readable now
        (locked): nothing is known, nothing is sent, tried again (_tick)."""
        with self._lock:
            if self._jobs_loaded:
                return
            if self._old is None:
                self._old = (list(rows or []), quota)
            (rows, quota), old, broken, sound, links = self._old, bool(self.store), False, None, None
            try:
                if self.store:
                    with open(self.store, encoding="utf-8") as fh:
                        d = json.load(fh)
                    if not isinstance(d, dict) or not isinstance(d.get("jobs"), list):
                        raise ValueError("no queue")
                    rows, quota, old, sound, links = d["jobs"], d.get("quota"), False, d.get("sound"), d.get("links")
                    self._keep = bool(rows or links) and d.get("format") != QUEUE_FORMAT
            except FileNotFoundError:
                pass
            except OSError as e:
                self._trouble(e)
                return
            except (ValueError, RecursionError):
                try:
                    fsops.keep_copy(self.store, self.store + ".broken")
                except OSError as e:                      # not written over without the copy
                    self._trouble(e)
                    return
                rows, quota, old, broken = [], None, False, True
            self.jobs = _once(j for j in (Job.from_dict(d) for d in rows) if j is not None)
            self.quota = Quota.from_dict(quota)
            links = [Job.from_dict({**d, "video": d.get("id")}) for d in (links if isinstance(links, list) else []) if isinstance(d, dict)]
            self.told = {}
            for j in links + self.jobs:                   # the newer ones last
                if j is not None and j.video and j.video not in self.told:
                    self._note(_done_event(j))
            self._jobs_loaded, self.unsaved = True, ""    # after both: the app protects the jobs' files (_rec_protect)
            self._untold = set(self.told)                 # FSC-0021: the index may not have the link
            if self._hid:                                 # FSC-0126: the switch was on meanwhile (latch)
                for j in self.jobs:
                    self._hide(j)
            if old:
                for j in self.jobs:
                    j.ended = j.ended or bool(j.session)
            if old or self._hold_all or (self.store and self._other_sound(sound)):
                self._hold_jobs()
            elif self.store:
                for j in self.jobs:
                    j.held = j.held or not (j.ident or j.video)
            if broken:
                self._tell("store", "broken")
            if broken or self._hold_all or (old and (rows or quota)) or (self.jobs and self._sound != self._began):
                self._save()
            elif self.store and not old:
                self._told_store()

    @staticmethod
    def _sound_row(choice) -> dict:
        one_sound, sources = choice or (False, ())
        return {"one_sound": one_sound, "sources": [s for s in sources if s != obsrec.PC], "pc": obsrec.PC in sources}

    def _other_sound(self, row) -> bool:
        """The file of the queue was written under another choice of the sound than counts now. FSC-0099: one from before there was a
        choice for the PC's sound says nothing of that, and holds no recording with it."""
        now = self._sound_row(self._began)
        return not isinstance(row, dict) or {"pc": now["pc"], **row} != now

    def _trouble(self, e: Exception):
        self.unsaved, self._save_at = e.__class__.__name__, time.time() + RETRY_S

    def _told_store(self):
        if not self._stored:
            self._stored = True
            self._tell("store", "ok")

    def _save(self) -> bool:
        with self._lock:
            if not self.store:
                return True
            if not self._jobs_loaded:                     # what lies there is not known: never written over
                return False
            try:
                if self._keep and not os.path.lexists(self.store + QUEUE_BEFORE):
                    fsops.keep_copy(self.store, self.store + QUEUE_BEFORE)
                self._keep = False
                fsops.write_atomic(self.store, json.dumps({"format": QUEUE_FORMAT, "jobs": self.rows(), "quota": asdict(self.quota),
                                                           "sound": self._sound_row(self._sound),
                                                           "links": [{k: d[k] for k in ("rel", "kind", "id", "ident", "folder")}
                                                                     for d in self.told.values()]}, indent=2).encode("utf-8"))
            except (OSError, ValueError) as e:
                self._trouble(e)
                return False
            self.unsaved = ""
            self._told_store()
            return True

    def _has(self, job: Job) -> bool:
        return any(j is job for j in self.jobs)

    def _count(self, uploads: int, units: int = 0):
        """Before a request that counts: counted and stored for the day it goes out. A refusal or an answer that never
        comes has counted too – rather one too many. NotStored: it does not go out, and nothing was counted. FSC-0071: the
        day may have ended while that was written – then it counts in the new one, FSC-0073: however often."""
        with self._lock:
            while True:
                before, self._asked_at = asdict(self.quota), time.time()
                self.quota.spend(self._asked_at, uploads, units)
                if not self._save():
                    self.quota = Quota(**before)
                    raise NotStored()
                if quota_day(time.time()) == quota_day(self._asked_at):
                    return

    def _not_sent(self, before: dict):
        """FSC-0087: the request that was counted (_count) did not go out, for certain: the count is what it was ``before``. That
        cannot be stored now: it has counted."""
        with self._lock:
            counted, self.quota = self.quota, Quota(**before)
            if not self._save():
                self.quota = counted

    def _refused(self, what: str):
        with self._lock:
            self.quota.refuse(self._asked_at or time.time(), what)
            self._save()

    def rest(self, on: bool):
        """FSC-0081: no work at all, a video that was to go up at once waits too; what was sent of it counts afterwards."""
        self._resting = bool(on)
        self.cmds.put(("rest", None))

    def _awake(self):
        """Before every request but those of an upload under way, which ask _must_stop: at rest none goes out."""
        if self._resting:
            raise Interrupted()

    def quit(self):
        self._leaving = True
        self.cmds.put(("quit", None))
        # none starts from here on (_must_stop). One that is just starting is not waited for longer than this: _ffmpeg
        # looks again as soon as it runs
        if not _RUN_LOCK.acquire(timeout=QUIT_LOCK_S):
            return
        try:
            for p in list(_RUNNING):                      # the program may be gone before the thread looks
                try:
                    p.kill()
                except OSError:
                    pass
        finally:
            _RUN_LOCK.release()

    @property
    def sweeping(self) -> bool:
        """FSC-0021: copies of an earlier run may lie there – the thread needs the recordings folder to take them away,
        with nothing in the queue too."""
        return self._jobs_loaded and not self._swept

    @property
    def linked(self) -> bool:
        return bool(self._refresh)

    def diag_line(self) -> str:
        return (f"YouTube: an={self.on}, Zustand={self.state}, Pause={self.paused}, Warteschlange={len(self.jobs)} "
                f"(anderer Ordner={len(self.elsewhere())}) "
                f"({'unbekannt' if not self.ready else 'nicht gespeichert' if self.unsaved else 'gespeichert'}, "
                f"wartet auf Antwort={len(self.held())}), "
                f"Namen verdeckt={sum(j.hide and not j.edited for j in list(self.jobs))}, "
                f"Playlists={self.manage}, Rechte={len(self._scopes)}, "
                f"Uploads heute={self.quota.uploads}/{UPLOADS_DAY}, Einheiten={self.quota.used}/{QUOTA_DAY} "
                f"({self.quota.day}), abgelehnt={self.quota.refused or self.quota.units_refused}, hochgeladen={self.uploaded}, "
                f"letzter Fehler={self.reason or '-'}")          # never the status text: it names files

    # ---- thread
    def run(self):
        while True:
            try:
                # 1.11.2: mid-upload the next tick follows at once – waiting the 0.5 s here after every
                # TICK_BUDGET_S of sending idled a fifth of the time (measured in the tests with a fake Google)
                # (FSC-0081: at rest it waits for a command, without looking)
                cmd, arg = self.cmds.get(timeout=None if self._resting else 0.0 if self._active else 0.5)
            except queue.Empty:
                cmd, arg = None, None
            if cmd == "quit":
                self._stop_login()
                return
            try:
                self._command(cmd, arg)
                if not (self._leaving or self._resting):  # the commands before "quit" still count, no work begins
                    self._tick()
            except Exception as e:                        # never die
                self.state = "error"
                self._say(_("YouTube: Fehler – {error}", error=type(e).__name__), False)
                self._retry_at = time.time() + RETRY_S

    def _command(self, cmd, arg):
        if cmd == "config":
            on, cid, secret, privacy, stored, manage, playlists, self.one_sound = arg
            # tokens belong to the client: a new one starts over – CR-016 (code review): the old client's stored token
            # is dropped too (settings and here) instead of being loaded again at once
            switched = bool(self.client_id) and (cid, secret) != (self.client_id, self.secret)
            if (cid, secret) != (self.client_id, self.secret):
                self._drop_tokens(tell=switched)
            self.on, self.client_id, self.secret, self.privacy = on, cid, secret, privacy
            self.manage, self.playlists = manage, playlists
            if not self._refresh and not switched:
                self._refresh = spotify.unprotect(stored)
            self._folder_is(self.folder, self.place)     # the queue is known (_load): copies, links not told yet
            self._retry_at = 0.0
            self._waits.clear()
        elif cmd == "state":
            self.paused, self.sources, folder, place, more = arg
            self._folder_is(folder, place, more)
        elif cmd == "folder":
            self._folder_is(arg)
        elif cmd == "sources":
            self.sources = arg
        elif cmd == "pause":
            self.paused = arg
        elif cmd == "rest":
            self._stop_login()
            if self._lists and not self._resting:
                self._list_playlists()
        elif cmd == "login":
            if not self._resting:
                self._start_login()
        elif cmd == "playlists":
            self._list_playlists()
        elif cmd == "logout":
            self._stop_login()
            self._drop_tokens(tell=True)
            self.state = "login_needed"
            self._say(_("YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken."), True)
        elif cmd == "hurry":                             # its own wait (for DBD, for room) is over: tried at once
            if arg.now:
                self._waits.pop(self._id(arg), None)
                self._retry_at = 0.0
        elif cmd == "remove":                            # taken out already (remove): what belonged to them goes
            for job in arg:
                self._drop_copy(job)
                for known in (self._sent, self._waits, self._stuck):
                    known.pop(self._id(job), None)
            self._retry_at = 0.0                         # a wait was the removed job's

    def _folder_is(self, folder: str, place: str = "", more=None):
        """``more``: None = the other folders are those of before."""
        path = obsrec.place_of("", "", folder)
        place = place or path
        before = {b.place: b.folder for b in self._more}
        if more is None:
            others = self._more
        else:
            others = tuple(Beside(f, p, frozenset({p, filekey.place_at(f) if f and "|" not in p else p})) for f, p in more)
        # what is known of the files in the others stays, whatever happens to the normal one – they had that name before as well
        kept = {b.place for b in others if b.place in before}
        for b in others:
            if before.get(b.place, b.folder) != b.folder:                # there again, or away
                self._waits = {k: v for k, v in self._waits.items() if not (isinstance(k, tuple) and k[0] == b.place)}
        if folder != self.folder:                        # FSC-0021: it was not known yet, or is there again – at once
            self._waits = {k: v for k, v in self._waits.items() if isinstance(k, tuple) and k[0] in kept}
        real = filekey.place_at(folder) if folder and "|" not in place else ""      # what the key of a file in there says
        names = frozenset({place, real} - {""}) if folder else frozenset()
        gone = not folder or not any("|" in n for n in names) and not obsrec.readable(folder)
        with self._lock:
            other = names != self._names or {b.place for b in others} != set(before)
            self.folder, self.place, self._path, self._names, self._gone, self._more = folder, place, path, names, gone, others
        if other:                                        # what is known of a name was known of a file in the folder before
            for known in (self._sent, self._waits, self._stuck):
                for k in [k for k in known if not (isinstance(k, tuple) and k[0] in kept)]:
                    del known[k]
        self._sweep_copies()
        if folder and (folder, place) != self._told_in:  # another one, or the drive has another letter
            self._told_in = (folder, place)
            self._untold = set(self.told)
            there = {f: bool(obsrec.folder_at(f)) for f in {d.get("folder", "") for d in self.told.values()}
                     - self._names.union({""}, *(b.names for b in others))}
            self._copies = {k for k, d in self.told.items() if there.get(d.get("folder", "")) is False}
        self._untold |= self._settle()
        if folder and self._untold:                      # not before: without the folder the link would go nowhere
            links = self.links(self._untold)
            self._untold.clear()
            for d in links:
                self._tell("done", d)
        if other and self.jobs:                          # the tables and the button: others belong to the folder of now
            self._tell("queue", self.rows())

    def _settle(self) -> set:
        """FSC-0087: a link or a job that does not say its folder, or only by a path (which another drive may have had), is of the
        folder of now as soon as its very file is found there; from then on it says so, in the queue's file too. The ids of
        these links."""
        def look(folder, rel, ident):
            """The identity of the file in there, None = not there, or another one."""
            try:
                now = identity(os.stat(fsops.rel_path(folder, rel) or ""))
            except OSError:
                return None
            return now if fsops.same_file(ident, now) else None

        def of_now(folder, rel, ident):
            """The identity of the file here, None = nothing to settle, or not known."""
            if not self.folder or folder in self._names or not filekey.may_be(folder, self.place):
                return None
            if "|" in folder and any("|" in n for n in self._names):          # both name their volume: another one
                return None
            if not ident:                                 # nothing to compare: its path has to do
                return "" if folder and folder == self._path else None
            own = obsrec.folder_at(folder) if folder and folder != self._path else None
            if own and ("|" in folder and filekey.place_at(own) != filekey.place_at(self.folder) or look(own, rel, ident) is not None):
                return None                               # it is there, and another one
            return look(self.folder, rel, ident)
        found = {d["id"]: now for d in list(self.told.values())
                 if (now := of_now(d.get("folder", ""), d["rel"], d.get("ident", ""))) is not None}
        jobs = [(j, now) for j in self.jobs if (now := of_now(j.folder, j.rel, j.ident)) is not None]
        if found or jobs:
            with self._lock:
                for d in self.told.values():
                    if d["id"] in found:
                        d.update(folder=self.place, ident=found[d["id"]])
                for j, now in jobs:
                    j.folder, j.ident = self.place, now
                self.jobs = _once(self.jobs)              # two that could not be told apart before
                self._queue_changed()
        return set(found)

    def _forget(self, job: Job):
        with self._lock:
            self.jobs = [j for j in self.jobs if j is not job]
        for known in (self._sent, self._waits, self._stuck):
            known.pop(self._id(job), None)

    def _drop_session(self, job: Job):
        """A new one is opened next time. Only one that Google was asked about goes: the video may be up."""
        job.session, job.ended = "", False
        self._sent.pop(self._id(job), None)
        self._stuck.pop(self._id(job), None)

    def _say(self, text: str, ok: bool):
        text = home_masked(text)
        self._said, away = (text, ok), len(self.elsewhere())
        if away:                                          # FSC-0087: whatever is done with the others
            text += " · " + _("{n} warten, bis ihr Aufnahmeordner wieder gewählt ist", n=away)
        if text != self.status:
            self.status = text
            self._tell("status", (text, ok))

    def _tell(self, kind, data):
        try:
            self._post(kind, data)
        except Exception:
            pass

    def _queue_changed(self) -> bool:
        with self._lock:                                  # told in the order of the changes
            ok = self._save()
            self._tell("queue", self.rows())
        return ok

    def _drop_tokens(self, tell: bool):
        self._token, self._refresh, self._scopes, self._probed = spotify.Token(), "", (), False
        if tell:
            self._tell("token", "")

    # ---- login
    def _start_login(self):
        if not (valid_client_id(self.client_id) and self.secret):
            self.state = "no_id"
            self._say(_("YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen."), False)
            return
        self._stop_login()
        state = secrets.token_urlsafe(24)
        self._verifier, challenge = spotify.pkce_pair()
        srv = spotify.LoginServer(state, 0, texts=(_("Mit YouTube verbunden – du kannst dieses Fenster schliessen."),
                                                   _("Google hat die Anmeldung abgelehnt – du kannst dieses Fenster "
                                                     "schliessen.")))
        try:
            srv.start()
        except OSError as e:
            self.state = "error"
            self._say(_("YouTube: Anmeldung nicht möglich – {error}", error=e), False)
            return
        self._redirect = f"http://127.0.0.1:{srv.port}{REDIRECT_PATH}"
        self._login, self._login_at = srv, time.time()
        self.state = "linking"
        self._say(_("YouTube: öffne die Anmeldung im Browser …"), True)
        try:
            self._open(auth_url(self.client_id, state, challenge, self._redirect, manage=self.manage))
        except Exception as e:
            self._stop_login()
            self.state = "error"
            self._say(_("YouTube: Browser nicht geöffnet – {error}", error=e), False)

    def _stop_login(self):
        srv, self._login = self._login, None
        if srv is not None:
            srv.stop()

    def _finish_login(self):
        srv = self._login
        if srv is None:
            return
        if srv.done():
            self._stop_login()
            if self._resting:                             # as "rest" ends it
                return
            if srv.error:
                self.state = "login_needed"
                self._say(_("YouTube: Anmeldung abgelehnt ({error})", error=known_reason(srv.error) or "?"), False)
                return
            try:
                tok = exchange_code(self.client_id, self.secret, srv.code, self._verifier, self._redirect)
            except YouTubeError as e:                     # 1.55.4 (audit SEC-7): as Spotify – before, the generic
                self.state = "login_needed"               # error state ("YouTube: Fehler – …") without a hint
                self._say(_("YouTube: Anmeldung fehlgeschlagen ({error}) – Client-ID und Client-Secret prüfen und "
                            "noch einmal „Mit YouTube verbinden“ klicken.", error=str(e)), False)
                return
            self._token, self._refresh, self._scopes = tok, tok.refresh, tok.scopes
            if not tok.refresh:
                self.state = "login_needed"
                self._say(_("YouTube: Google gab kein dauerhaftes Token – in der Cloud Console den OAuth-Client als "
                            "„Desktop“ anlegen und den Zustimmungsbildschirm veröffentlichen."), False)
                return
            self._keep_refresh(tok.refresh)
            if self.quota.refused == "channel":           # maybe another channel now: ask again
                self.quota.refused = ""
                self._save()
            self.state = "linked"
            self._say(self._linked_status(), True)
            if self.manage and self._has_manage():
                self._list_playlists()                    # the new login can: fill the choices right away
        elif time.time() - self._login_at > LOGIN_WAIT_S:
            self._stop_login()
            self.state = "login_needed"
            self._say(_("YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken."), False)

    def _keep_refresh(self, refresh: str):
        """1.28 (audit F2): the refresh token to the settings – encrypted, or (no DPAPI) only in memory for this
        session; never stored as clear text."""
        try:
            self._tell("token", spotify.protect(refresh))
            self._session_only = False
        except spotify.CannotProtect:
            self._session_only = True
            self._say(self._linked_status(), True)

    def _access(self) -> str:
        """A valid access token (refreshed when due). Raises YouTubeError("auth") when the login is gone."""
        if self._token.access and time.time() < self._token.expires_at - REFRESH_AHEAD_S:
            return self._token.access
        if not self._refresh:
            raise YouTubeError(_("nicht angemeldet"), "auth")
        self._awake()
        try:
            tok = refresh(self.client_id, self.secret, self._refresh)
        except YouTubeError as e:
            if e.kind == "auth":                              # revoked / expired refresh token: log in again
                self._drop_tokens(tell=True)
            raise
        self._token = tok
        if tok.scopes:
            self._scopes = tok.scopes
        if tok.refresh and tok.refresh != self._refresh:
            self._refresh = tok.refresh
            self._keep_refresh(tok.refresh)
        return tok.access

    # ---- playlists (1.11)
    def _has_manage(self) -> bool:
        """The login grants SCOPE_MANAGE – or has not said yet (empty: the first token answer tells)."""
        return not self._scopes or SCOPE_MANAGE in self._scopes

    def _linked_status(self) -> str:
        if getattr(self, "_session_only", False):          # 1.28: no DPAPI – the login is not stored
            return _("YouTube: verbunden – nur bis zum Beenden, die Windows-Verschlüsselung ist nicht verfügbar.")
        if self.manage and not self._has_manage():
            return _("YouTube: verbunden – für Playlists einmal neu „Mit YouTube verbinden“ klicken.")
        return _("YouTube: verbunden")

    def _playlist_for(self, job: Job) -> str:
        return str(self.playlists.get(job.kind) or "") if self.manage else ""

    def _allowed(self, job: Job, now: float) -> bool:
        """The day still has what the job needs: the insert (unless the video is up already, or – 1.57.174 – its session is open:
        that was the insert, the chunks cost nothing; counted twice, a day's sixth video stopped half way until the
        next day) and the playlist step."""
        paid = bool(job.video) or valid_session(job.session)
        return self.quota.allows(now, 0 if paid else 1, PLAYLIST_COST if self._playlist_for(job) else 0,
                                 sending=not job.video)

    def _access_failed(self, e: YouTubeError):
        if e.kind == "auth":
            self.state = "login_needed"
            self._say(_("YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken."), False)
        else:
            self._retry_at = time.time() + RETRY_S
            self._say(_("YouTube: {error} – neuer Versuch in {s} s", error=e, s=int(RETRY_S)), False)

    def _list_playlists(self):
        self._lists = False
        try:
            access = self._access()
            if not self._has_manage():
                raise YouTubeError(_("Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken"), "forbidden",
                                   "insufficientPermissions")
            items = list_playlists(access, self._count_page)
        except Interrupted:
            self._lists = True                            # once it works again
            return
        except Spent:
            self._tell("playlists", {"ok": False, "why": _("Tageskontingent aufgebraucht"), "items": []})
            return
        except NotStored:
            self._tell("playlists", {"ok": False, "why": self._store_text(), "items": []})
            return
        except YouTubeError as e:
            if e.kind == "auth":
                self._access_failed(e)
            elif e.kind == "quota":
                self._refused("units")
            self._tell("playlists", {"ok": False, "why": str(e), "items": []})
            return
        self._tell("playlists", {"ok": True, "why": "", "items": [[pid, title] for pid, title in items]})

    def _count_page(self):
        self._awake()
        if not self.quota.allows(time.time(), 0, LIST_COST, sending=False):
            raise Spent()
        self._count(0, LIST_COST)

    def _playlist_step(self, job: Job, access: str):
        """After the upload: the video into its playlist (when one is chosen and the login allows), then the job
        is done. Quota, expired token and network errors raise – the step is tried again, never the upload. FSC-0032: a job
        taken out while its last bytes were on their way ends here – it is up, nothing more is done with it."""
        if not self._has(job):
            return
        pid = self._playlist_for(job)
        note = {"rel": job.rel, "kind": job.kind, "ok": False, "playlist": pid, "why": ""}
        if pid and not self._has_manage():
            note["why"] = _("Berechtigung fehlt – noch einmal „Mit YouTube verbinden“ klicken")
            self._tell("playlist", note)
        elif pid:
            before = asdict(self.quota)
            self._count(0, PLAYLIST_COST)
            if not self._has(job):
                return
            if self._resting:                             # the job stays, with its video: only this step is left (_work)
                self._not_sent(before)
                raise Interrupted()
            try:
                add_to_playlist(access, pid, job.video)
            except YouTubeError as e:
                if e.kind not in ("forbidden", "limit", "gone"):
                    raise                                 # quota / expired / rate / net: again next time
                note["why"] = str(e)                      # no right, or the playlist is no more: the video stays up
                self._tell("playlist", note)
            else:
                note["ok"] = True
                self._tell("playlist", note)
        self._done(job)

    def _done(self, job: Job):
        self._drop_copy(job)                              # FSC-0021: still there when the program ended after the upload
        self._forget(job)
        self._queue_changed()

    # ---- the work
    def _store_text(self) -> str:
        return (_("Warteschlange nicht gespeichert ({error}) – bis es klappt, geht nichts hoch", error=self.unsaved)
                if self.ready else
                _("Warteschlange nicht lesbar ({error}) – bis es klappt, geht nichts hoch", error=self.unsaved))

    def _tick(self):
        now = time.time()
        self._active = False
        self.latch()
        self._say(*self._said)                            # FSC-0087: another number of those that wait for their folder
        if (self._trash or self.sweeping) and now >= self._trash_at:
            self._empty_trash()
        if self._login is not None:
            self._finish_login()
            return
        if self.unsaved and now >= self._save_at:
            if self.ready:
                self._save()
            else:
                self._load()
                if self.ready:
                    self._folder_is(self.folder, self.place)
                    self._tell("queue", self.rows())
        if self.unsaved:
            if self.state != "off":
                self.state = "error"                      # said anew once it works again
            self._say(_("YouTube: {why}", why=self._store_text()), False)
            return
        if not (self.on or self.jobs) and self.state == "off":
            self._say(_("YouTube: aus"), True)
            return
        if not (valid_client_id(self.client_id) and self.secret):
            self.state = "no_id"
            self._say(_("YouTube: Client-ID (…apps.googleusercontent.com) und Client-Secret eintragen."), False)
            return
        if not self._refresh:
            if self.state != "login_needed":
                self.state = "login_needed"
                self._say(_("YouTube: nicht verbunden – „Mit YouTube verbinden“ klicken."), True)
            return
        jobs = self._mine()                               # the app's thread may take one out meanwhile
        if not jobs:
            if self.manage and not self._scopes and not self._probed and now >= self._retry_at:
                try:
                    self._access()                        # one token answer tells what the login grants
                    self._probed = True                   # once: an answer without "scope" must not loop
                except YouTubeError as e:
                    self._access_failed(e)
                    return
                except Interrupted:
                    return
            self.state = "linked"
            self._say(self._linked_status(), True)
            return
        held_back = self.paused or self.hold_back()
        if held_back and not any(j.now for j in jobs):
            self._say(_("YouTube: {n} in der Warteschlange – wartet, bis Lobby und Runde vorbei sind", n=len(jobs)), True)
            return
        if now < self._retry_at:
            return
        # FSC-0021 (user): one that waits – for room, its drive, its file – does not hold up the others
        asked = [j for j in jobs if not j.held]
        if held_back:
            asked = [j for j in asked if j.now]
        ready = sorted((j for j in asked if self._waits.get(self._id(j), (0.0,))[0] <= now), key=lambda j: not j.now)
        if not ready:
            _until, why, ok = self._waits[self._id(asked[0])][:3] if asked else (0.0, _("wartet auf deine Antwort"), True)
            self._say(_("YouTube: {n} in der Warteschlange – {why}", n=len(jobs), why=why), ok)
            return
        job = next((j for j in ready if self._allowed(j, now)), None)
        if job is None:
            job = ready[0]
            when = time.strftime("%H:%M", time.localtime(next_reset(now)))
            if self.quota.refused == "channel" and not job.video:
                self._say(_("YouTube: {n} in der Warteschlange – dein Kanal hat sein Tageslimit für Uploads erreicht, "
                            "neuer Versuch ab {when}", n=len(jobs), when=when), True)
            else:
                self._say(_("YouTube: {n} in der Warteschlange – Tageskontingent aufgebraucht, weiter ab {when}",
                            n=len(jobs), when=when), True)
            return
        try:
            self._busy = job
            self._work(job)
            self._expired_once = False
        except YouTubeError as e:
            self._failed(job, e)
        except OtherFile:
            self._give_up(job, _("die Datei ist nicht mehr die, die eingereiht wurde"), final=True)
        except obsrec.SoundUnknown as e:
            self._give_up(job, sound_unknown_text(e.args[0] if e.args else ""), final=True)
        except NotStored:
            pass                                          # said at the next tick, tried again in RETRY_S
        except Interrupted:
            self._active = True                           # the command that stopped it is waiting
        except fsops.NotInside:
            there = self._folder_answers(job)             # FSC-0132: not as long as its drive is away
            self._give_up(job, _("die Datei liegt nicht im Aufnahmeordner") if there else _("Aufnahmeordner nicht da"), final=there)
        except OSError as e:                              # locked, the drive gone …: later again, not every tick
            self._failed(job, YouTubeError(e.__class__.__name__, "file"))
        finally:
            self._busy = None

    def _find(self, job: Job) -> str:
        """The queued file's path; "" = not there, and what follows from that was done. FSC-0021: a folder that cannot be
        read (the drive was pulled – Windows may still call it a folder; the app notices up to 5 s later) says nothing
        about the file – the job waits."""
        home = self._home(job)
        path = (fsops.rel_path(home, job.rel) or "") if home else ""      # 1.38.20: never outside the folder
        if path and os.path.isfile(path):
            return path
        if self._gone and self._folder_answers(job):      # FSC-0087: it is back – and maybe not the one of this job
            self._folder_is(self.folder, self.place)
            if self._away(job):
                return ""
        there = self._folder_answers(job)                 # after the file: the drive may go – or come – in between
        if there and path and os.path.isfile(path):
            return path
        self._give_up(job, _("Datei nicht gefunden") if there else _("Aufnahmeordner nicht da"), final=there)
        return ""

    def _folder_answers(self, job: Job) -> bool:
        home = self._home(job)
        return bool(home) and obsrec.readable(home)

    def _work(self, job: Job):
        if job.session and not (valid_session(job.session) and job.size > 0):   # 1.38.57: never the token to another host
            job.session = ""
        if job.ended and not (job.session or job.video):  # nobody left to ask
            self._session_gone(job)
            return
        if job.video in self._untold:                     # its end is told first: the job is all that knows the link
            self._give_up(job, _("Aufnahmeordner nicht da"), final=False)
            return
        ask = bool(job.session) and self._id(job) not in self._sent
        path = "" if job.video or ask else self._find(job)
        if not (path or job.video or ask):
            return
        access = self._access()
        if job.video:                                     # uploaded already, only the playlist step is left
            self._playlist_step(job, access)
            return
        if ask:
            # a session from before a restart: Google says where it got. FSC-0021: first of all, whatever became of the
            # file and its copy since – the program may have ended after the last bytes and before that was stored, and
            # the video went up a second time
            self._awake()
            self._asked_at = time.time()
            how, at = resume_point(access, job.session, job.size)
            if how == "done":
                self._uploaded(job, at, access)
                return
            job.ended = job.ended or how == "lost"
            if how != "more":
                self._session_gone(job)
                return
            if at >= job.size:                            # it has everything and does not say what became of it
                job.ended = True
                raise YouTubeError(_("YouTube bestätigt den Upload nicht"), "net")
            job.ended = False                             # for certain not up
            if self._away(job):                           # FSC-0087: it goes on when its folder is chosen again
                self._queue_changed()
                return
            self._sent[self._id(job)] = at
            path = self._find(job)
            if not path:
                return
        with open_source(self._home(job), path, job.ident, hold=True) as fh:
            self._bind(job, "ident", fh)
            self._proof(job)
            self._proof_edited(job)
            if job.look:
                if not self._length_fits(job, path):
                    raise YouTubeError(_("der Clip ist vielleicht nicht geschnitten – bitte ansehen und von Hand neu einreihen"), "file")
                job.look = False
            copied = self._sound_copy(job, path, os.fstat(fh.fileno()).st_size)
            if not copied:                                # the file that was looked at, still held
                self._send(job, fh, job.ident)
        if copied:
            try:
                with open_source(self.cache, os.path.join(self.cache, job.copy), job.copy_ident, hold=True) as fh:
                    self._bind(job, "copy_ident", fh)
                    self._send(job, fh, job.copy_ident)
            finally:
                if self._trash:                           # sent to the end: it could not go while it was held
                    self._empty_trash()

    def _bind(self, job: Job, which: str, fh):
        """FSC-0073: the open file was found to be the one of ``job`` – from now on, and in the queue's file, everything that
        is known of it counts: an older version stored less (fsops.same_file)."""
        now = identity(os.fstat(fh.fileno()))
        before = job.folder, getattr(job, which)
        if which == "ident" and job.folder not in self._names and self._beside(job.folder) is None:        # FSC-0087: and it is in this folder
            job.folder = self.place
        setattr(job, which, now)
        if (job.folder, now) != before and not self._queue_changed():
            raise NotStored()

    def _index(self, job: Job, clip: bool) -> list:
        """FSC-0073: the entries of the index of the clips or the recordings, in the folder of ``job``. One that is locked, or not there now, is no
        answer: the job waits for it, however long."""
        home = self._home(job)
        try:
            if clip:
                path = os.path.join(obsrec.clips_dir(home), obsrec.CLIPS_INDEX)
                entries = obsrec.load_clips(obsrec.clips_dir(home), strict=True)
            else:
                path = os.path.join(home, obsrec.INDEX)
                entries = obsrec.load_index(home, strict=True)
            if entries or not os.stat(path).st_size:      # (read as empty, but not empty: it was away for a moment)
                return entries
        except OSError:
            pass
        raise YouTubeError(_("der Aufnahme-Index ist gerade nicht lesbar") if self._folder_answers(job) else
                           _("Aufnahmeordner nicht da"), "wait")

    def _entry_there(self, job: Job):
        """FSC-0087: before the index is asked about ``job``: its entry may still wait for it, and then so does the job."""
        if self.awaited(job.rel, job.ident, job.folder):
            raise YouTubeError(_("der Aufnahme-Index ist gerade nicht lesbar"), "wait")

    def _proof(self, job: Job):
        """FSC-0073: what the queue's file says of the sound of an earlier start's upload is not believed: the index
        tells it, as when it was queued. The caller holds the file."""
        if job.known:
            return
        clip = os.path.normcase(os.path.dirname(job.rel)) == os.path.normcase(obsrec.CLIPS_DIR)
        job.kind = "clip" if clip else "round"
        if not self.one_sound:                            # the whole file goes up
            return
        if clip:
            if not job.mix:                               # FSC-0087: no entry can prove it any more: nothing to wait for
                raise obsrec.SoundUnknown("clip")
            self._entry_there(job)
            name = os.path.basename(job.rel)
            of = [c for c in self._index(job, True) if c.file == name]
            job.mix = bool(of) and all(c.mix for c in of)
        else:
            self._entry_there(job)
            of = [obsrec.round_tracks(r.extra) for r in self._index(job, False) if r.file == job.rel]
            sure = bool(of) and says_tracks(of[0]) and all(n == of[0] for n in of)
            job.tracks = of[0] if sure else 0
        job.known = True

    def _proof_edited(self, job: Job):
        """FSC-0126: nor is it believed that the user exported a clip in an editor, where that decides whether names are hidden
        in it: the index says so. The caller holds the file."""
        if job.proved or not job.edited or not (job.hide or uploadcover.wanted(self.choice())):
            return
        clip = os.path.normcase(os.path.dirname(job.rel)) == os.path.normcase(obsrec.CLIPS_DIR)
        if clip:
            self._entry_there(job)
            name = os.path.basename(job.rel)
            of = [c for c in self._index(job, True) if c.file == name]
            try:
                size = os.path.getsize(os.path.join(self._home(job), job.rel))
            except OSError:
                size = 0
            clip = bool(of) and all(recindex.as_wanted(c, size) for c in of)
        job.edited, job.proved = clip, True

    def _length_fits(self, job: Job, path: str) -> bool:
        """FSC-0066: an instant clip that was not cut is OBS's whole buffer, and its entry says the length it should have
        had. False: much longer than that, or nothing to go by – no length, no entry (looked at again, MAX_ATTEMPTS
        times). The caller holds the file."""
        if job.kind != "clip":
            return True
        self._entry_there(job)
        name = os.path.basename(job.rel)
        clips = [c for c in self._index(job, True) if c.file == name]
        if clips and all(c.kind == "clip" for c in clips):      # its length was chosen in the editor
            return True
        seconds = min((c.seconds for c in clips), default=0)    # FSC-0073: entries that differ: the shortest one counts
        if seconds <= 0:
            return False
        try:
            length = sound_tracks(path, self._must_stop, obsrec.CLIP_LOOK_S)[1]
        except YouTubeError:                              # no ffmpeg, too: not waited for without end as for a copy
            return False
        return 0 < length <= seconds + obsrec.BUFFER_SLACK_S + obsrec.KEY_GAP_S

    def _session_gone(self, job: Job):
        """Google does not know the session any more: the next tick opens a new one (counted again) – FSC-0032 (user): not
        when the last bytes were sent, then the video may be up and is never sent again by itself."""
        if job.ended:
            self._give_up(job, "", final=True)
            return
        self._drop_session(job)
        self._queue_changed()

    def _send(self, job: Job, fh, ident: str):
        """The open file ``fh`` to Google, chunk by chunk until TICK_BUDGET_S is over."""
        size = os.fstat(fh.fileno()).st_size
        if job.session and job.size != size:                 # another length: the open session is of no use
            self._drop_session(job)
            self._queue_changed()
        if not self._allowed(job, time.time()):              # a session was dropped: a new one is an upload more (the
            return                                           # next tick waits); asked now – a copy can take past midnight
        access = self._access()
        if not self._fits(job):                              # FSC-0126: the switch, or a box, since the copy was looked at
            raise Interrupted()
        if not job.session:
            if self._must_stop():
                raise Interrupted()
            job.size = size
            before = asdict(self.quota)
            self._count(1)
            if not self._has(job) or self._must_stop() or not self._fits(job):     # taken out, or a round began, while that was written
                self._not_sent(before)
                raise Interrupted()
            job.session = start_upload(access, size, metadata(job, self.privacy))
            self._sent[self._id(job)] = 0
            if not self._queue_changed():                    # a session nobody remembers: the video went up twice
                raise NotStored()

        def source():
            if not fsops.same_file(ident, identity(os.fstat(fh.fileno()))):
                raise OtherFile("changed while it was sent")
            return contextlib.nullcontext(fh)
        deadline = time.perf_counter() + TICK_BUDGET_S       # perf_counter: time.time()/monotonic() step 15 ms on Windows (3.12)
        while self.cmds.empty() and (job.now or not self.paused and not self.hold_back()):
            if not self._fits(job):
                raise Interrupted()
            start = self._sent[self._id(job)]
            if start + CHUNK >= size and not job.ended:
                job.ended = True
                if not self._save():
                    job.ended = False
                    raise NotStored()
            self._asked_at = time.time()
            try:
                how, at = send_chunk(access, job.session, "", start, size, source=source,
                                     stop=lambda: self._must_stop() or not self._fits(job))
            except (Interrupted, OtherFile, OSError):     # before it went out, for certain: stopped, or the file not read
                # (FSC-0071 – what fails on the way is a YouTubeError, _call); FSC-0073: in the file as well, for the next start
                if job.ended:
                    job.ended = False
                    self._save()
                raise
            except BaseException as e:                    # FSC-0021: Google may have it all, only the answer got lost –
                self._sent.pop(self._id(job), None)             # asked before anything else (_work), whatever is chosen by then
                job.ended = job.ended or getattr(e, "reason", "") == NO_ID
                raise
            if how == "done":
                self._uploaded(job, at, access)
                return
            if at == size:                                # all of it, and no word about the video: asked first
                self._sent.pop(self._id(job), None)
                raise YouTubeError(_("YouTube bestätigt den Upload nicht"), "net")
            job.ended = False
            at = self._progress(job, start, at, size)
            self._sent[self._id(job)] = at
            self._tell("progress", (job.rel, at, size))
            self._say(_("YouTube: lädt hoch ({pct} %)", pct=int(100 * at / max(1, size))), True)
            if time.perf_counter() > deadline:
                self._active = True                       # more to send: the next tick must not wait
                return

    def _progress(self, job: Job, start: int, at: int, size: int) -> int:
        """Where the next chunk begins after Google confirmed ``at``. STUCK_MAX in a row without a byte more than ever
        confirmed: as a network error (waits, and is given up in the end)."""
        best, times = self._stuck.get(self._id(job), (start, 0))
        if best < at < size:
            self._stuck[self._id(job)] = (at, 0)
            return at
        self._stuck[self._id(job)] = (best, times + 1)
        if times + 1 >= STUCK_MAX:
            self._stuck.pop(self._id(job))
            self._sent.pop(self._id(job), None)
            raise YouTubeError(_("YouTube nimmt keine Daten mehr an"), "net")
        return min(at, start)

    # ---- the copy with one audio track (FSC-0021)
    def _must_stop(self) -> bool:
        """A command waits that can change what is sent, or whether; a round has begun; the program ends."""
        now = self._busy is not None and self._busy.now
        if self._leaving or self._resting or not now and self.hold_back():
            return True
        same = (self.sources, self.folder, self.place, tuple((b.folder, b.place) for b in self._more))
        with self.cmds.mutex:                             # (that a round begins or ends is nothing to one that goes up at once)
            return any(cmd not in ("add", "playlists") and not (now and (cmd == "pause" or cmd == "state" and arg[1:] == same))
                       for cmd, arg in self.cmds.queue)

    def _cache_ok(self) -> bool:
        """The folder for copies is the program's own: no link, and neither in a recordings folder nor around one –
        a recording may be named like a copy."""
        if not self.cache or fsops.linked_root(self.cache, 2):
            return False
        a, *all_of_them = (os.path.normcase(os.path.realpath(p)).rstrip(os.sep) + os.sep
                           for p in (self.cache, self.folder, *(b.folder for b in self._more)) if p)
        return not any(a.startswith(b) or b.startswith(a) for b in all_of_them)

    # ---- hidden names (FSC-0126)
    def latch(self):
        """The switch is on: from now on the names are hidden in everything that waits, also when it is switched off again, or
        while the queue could not be read yet. Asked by the window too: this thread may be busy with a chunk. The lock only
        when there is something to do."""
        if self._jobs_loaded and all(j.hide or j.video for j in self.jobs) or not uploadcover.wanted(self.choice()):
            return
        with self._lock:
            if not self._jobs_loaded:
                self._hid = True                          # _load marks them
            asks = [self._hide(j) for j in self.jobs]
            if asks:
                self._queue_changed()
        if any(asks):
            self._tell("held", None)

    @staticmethod
    def _hide(job: Job) -> bool:
        """The names in ``job`` are hidden from now on. A whole round was queued without the question that comes before it
        (App._yt_ask_round): it waits for the user's yes. True = that is new."""
        if job.hide or job.video:
            return False
        job.hide, new = True, job.kind == "round" and not job.held
        job.held = job.held or new
        return new

    def _wish(self, job: Job):
        """What has to be hidden in ``job`` as the settings are now (uploadcover.Wish), None = nothing. CoverError: they do not
        say it."""
        values = self.choice()
        if not job.hide and uploadcover.wanted(values):
            asks = self._hide(job)
            self._queue_changed()
            if asks:
                self._tell("held", None)
        return uploadcover.wish(values) if job.hide and not (job.edited and job.proved) else None

    def _fits(self, job: Job) -> bool:
        """What the job's session sends has the names hidden that are to be hidden now. Asked before every byte."""
        try:
            want = self._wish(job)
        except uploadcover.CoverError:
            return False
        if job.held:                                      # a round that needs a yes first (_hide)
            return False
        return want is None or job.copy not in ("", PLAIN) and job.copy_cover == want.key

    def _sound_copy(self, job: Job, path: str, size: int) -> bool:
        """What goes up of ``job``, whose file the caller holds: True = the copy ``job.copy``, made now if need be,
        False = the file itself. FSC-0126: with names to be hidden only ever the copy; whatever keeps it from being made, the
        job waits and says why."""
        try:
            want = self._wish(job)
            return self._copy_of(job, path, size, want)
        except uploadcover.CoverError as e:
            text = (_("Namen liessen sich nicht verdecken: {why}. Exportiere das Video dafür im Clip-Editor mit eigenen Kästen", why=e)
                    if isinstance(e, uploadcover.Unsure) else _("Namen liessen sich nicht verdecken: {why}", why=e))
            raise YouTubeError(text, "wait") from e
        except (OtherFile, fsops.NotInside, obsrec.SoundUnknown, NotStored, Interrupted):
            raise
        except Exception as e:
            if self._fits(job) or isinstance(e, YouTubeError) and e.kind != "file" or not self._folder_answers(job):
                raise                                     # nothing to hide, or not a matter of hiding
            raise YouTubeError(_("Namen liessen sich nicht verdecken: {why}",
                                 why=e if isinstance(e, YouTubeError) else e.__class__.__name__), "wait") from e

    def _cover(self, job: Job, path: str, want, seconds: float, stop):
        """How the picture of ``job`` is covered (uploadcover.Cover). Where the game is in it is looked for once."""
        exe, which = obsrec.ffmpeg_exe(), (self._id(job), job.ident)
        if not exe:
            raise YouTubeError(_("ffmpeg fehlt"), "wait")
        if which in self._unsure:
            raise uploadcover.Unsure(self._unsure[which])

        def run(args):                                    # clipedit.frame_at gives the program's name along
            out = []
            rc, _err = _ffmpeg(args[1:], stop, LOOK_MAX_S, out)
            return out[0] if rc == 0 else None
        try:
            size, found = uploadcover.look(path, seconds, exe, run)
        except uploadcover.Unsure as e:
            self._unsure[which] = str(e)
            raise
        def probe(args):                                  # ended like the rest when DBD starts or the program ends
            out = []
            try:
                rc, err = _ffmpeg(args[1:], stop, encoders.SELFTEST_TIMEOUT, out)
            except YouTubeError as e:                     # it hangs: this encoder is none
                return 1, str(e)
            return rc, (out[0] + err).decode("utf-8", "replace")
        return uploadcover.cover(want, *size, found, encoders.detect(exe, probe))

    def _copy_of(self, job: Job, path: str, size: int, want) -> bool:
        """_sound_copy; ``want``: what is hidden (_wish). A session that sends something else than wanted now is dropped. With the
        box ticked and nothing to hide the file itself goes up only when it has one track and nothing else; which sound that is,
        the index says (Job.mix, Job.tracks), not the file."""
        if not self.one_sound and want is None:
            job.made = ""
            if job.copy not in ("", PLAIN):
                self._drop_copy(job)
                self._queue_changed()
            return False
        chosen = obsrec.chosen_for(self.sources, isinstance(job.tracks, obsrec.Named))
        mix = EVERY if not self.one_sound else "" if job.kind == "clip" else ",".join(sorted(chosen))
        cover = "" if want is None else want.key
        if want is not None and job.copy in ("", PLAIN) and (job.copy or job.session):
            self._drop_session(job)                       # it sent the file itself
            job.copy = ""
            if not self._queue_changed():
                raise NotStored()
        if job.copy and (job.copy_mix, job.copy_cover) != (mix, cover):    # another choice meanwhile: Discord may be out of it now
            self._drop_copy(job)
            job.copy = ""
        if job.copy == PLAIN:
            return False

        def key():
            return job.copy, job.rel, job.kind, job.mix, job.tracks, mix, cover

        def original():                                   # what is made of it (SoundUnknown: nothing)
            n, seconds, only = sound_tracks(path, self._must_stop)
            if not self.one_sound:
                return seconds, only, ("", EVERY if n else None), n
            return seconds, only, obsrec.one_sound(job.kind, n, chosen, job.tracks, job.mix), n
        looked = original() if job.copy and key() not in self._checked else None       # a stored copy: could it be made today?
        if job.copy:
            copy = os.path.join(self.cache, job.copy)
            try:
                with open_source(self.cache, copy, job.copy_ident or "?", hold=True) as fh:
                    self._bind(job, "copy_ident", fh)     # FSC-0087: what is looked at here is what goes out
                    if looked:                            # its name and identity came from the file
                        sound = looked[2]
                        if sound_tracks(copy, self._must_stop)[0] == (0 if sound and sound[1] is None else
                                                                      looked[3] if sound and sound[1] == EVERY else 1):
                            self._checked.add(key())
                if key() in self._checked:
                    return True
            except (OSError, YouTubeError):               # gone, another file, not a video: made again
                pass
            self._drop_copy(job)
        if want is not None and self.game_open() and not job.now:         # before ffmpeg is started for it at all
            raise YouTubeError(_("wartet, bis DBD geschlossen ist (Namen verdecken)"), "game")
        seconds, only, sound, tracks = looked or original()
        if sound is None and only and want is None:       # a session open for it sends this very file: it goes on
            job.copy, job.copy_mix, job.copy_cover, job.made = PLAIN, mix, "", ""
            if not self._queue_changed():
                raise NotStored()
            return False
        sound = sound or ("", "0:a:0")                    # something besides picture and sound in it: left out
        self._drop_session(job)                           # of the whole file
        if not self._cache_ok() or not fsops.plain_dir(self.cache, 2):
            raise YouTubeError(_("der Ordner für die Kopie ist nicht benutzbar"), "wait")
        drive = os.path.splitdrive(os.path.abspath(self.cache))[0] or self.cache
        if shutil.disk_usage(self.cache).free < size * (1 if want is None else COVER_TIMES) + COPY_RESERVE:
            raise YouTubeError(_("zu wenig Platz auf {drive} für die Kopie mit nur einer Tonspur", drive=drive) if want is None else
                               _("zu wenig Platz auf {drive} für die Kopie mit verdeckten Namen", drive=drive), "wait")
        job.made, job.far = "sound" if want is None else "names", None
        self._say(_("YouTube: bereitet den Upload vor (nur eine Tonspur)") if want is None else
                  _("YouTube: bereitet den Upload vor (Namen verdecken)"), True)

        def stop():
            return self._must_stop() or want is not None and (self.game_open() and not job.now or not still())

        def still() -> bool:                              # what is being made is what is wanted
            try:
                now = self._wish(job)
            except uploadcover.CoverError:
                return False
            return now is not None and now.key == want.key
        more = {} if want is None else {"cover": self._cover(job, path, want, seconds, stop), "tracks": tracks,
                                        "tell": lambda pct: setattr(job, "far", pct)}
        ext = os.path.splitext(path)[1].lower()
        name = secrets.token_hex(8) + (ext if ext in COPY_EXTS else ".mkv")
        copy = os.path.join(self.cache, name)
        try:
            with fsops.pin_new(self.cache, name, 2):      # ffmpeg writes into this file, whatever happens to the folder
                ident = write_copy(path, copy, sound, seconds, stop,
                                   hold=lambda: fsops.open_inside(self.cache, copy, hold=True), **more)
            with open_source(self._home(job), path, job.ident):          # still the file that was queued
                pass
        except fsops.NotInside as e:
            self._delete_copy(name)
            raise YouTubeError(_("der Ordner für die Kopie ist nicht benutzbar"), "wait") from e
        except BaseException:
            self._delete_copy(name)
            raise
        finally:
            job.far = None
        job.copy, job.copy_ident, job.copy_mix, job.copy_cover = name, ident, mix, cover
        self._checked.add(key())
        if not self._queue_changed():
            raise NotStored()
        return True

    def _drop_copy(self, job: Job):
        """The job's copy is no longer needed; a session that sent it is of no use then."""
        if job.copy not in ("", PLAIN):
            self._delete_copy(job.copy)
            job.copy, job.copy_ident, job.copy_cover = "", "", ""
            self._drop_session(job)

    def _empty_trash(self):
        self._trash_at = time.time() + RETRY_S
        self._sweep_copies()
        for name in list(self._trash):
            self._delete_copy(name)

    def _delete_copy(self, name: str):
        """One of our copies away – kept in mind (_trash) until it is gone: held for a moment, or the folder is not
        usable now. The next start takes what is left (_sweep_copies)."""
        if not self.cache or not COPY_RE.fullmatch(name):
            return
        self._trash.add(name)
        if not self._cache_ok():
            return
        try:
            fsops.delete_inside(self.cache, os.path.join(self.cache, name))
        except FileNotFoundError:
            pass
        except OSError:
            return
        self._trash.discard(name)

    def _sweep_copies(self):
        """Once, when the queue is known: copies no waiting upload names (the program ended while one was made, or
        before one could be deleted). With some there, the recordings folder must be known too; what does not work now
        is tried again (_empty_trash)."""
        if not self.sweeping or (self.cache and fsops.linked_root(self.cache, 2)):
            return
        try:
            names = os.listdir(self.cache) if self.cache else []
        except FileNotFoundError:
            names = []
        except OSError:
            return
        left = {n for n in names if COPY_RE.fullmatch(n)} - {j.copy for j in self.jobs if not j.video}
        if left and not (self.folder and self._cache_ok()):
            return
        self._swept = True
        for name in left:
            self._delete_copy(name)

    def _uploaded(self, job: Job, video_id: str, access: str):
        """The video is up: the app learns the id at once; the playlist step follows (and finishes the job)."""
        job.made = "" if job.copy in ("", PLAIN) else "names" if job.copy_cover else "sound"
        job.video = video_id
        with self._lock:
            self._note(_done_event(job))                  # stored with it: the link outlives this start (FSC-0071)
            self._queue_changed()                         # before the copy goes
        self._settle()                                    # FSC-0087: Google was asked before its folder was known
        self._drop_copy(job)
        self._sent.pop(self._id(job), None)
        self.uploaded += 1
        self.reason = ""
        for done in self.links((video_id,)):
            self._tell("done", done)
        self._say(_("YouTube: hochgeladen"), True)
        self._playlist_step(job, access)

    def _failed(self, job: Job, e: YouTubeError):
        self.reason = e.kind
        if e.kind in ("quota", "limit"):
            self._refused("units" if job.video else "channel" if e.kind == "limit" else "quota")
            return                                        # the job waits for the next day
        if e.kind == "expired" and not self._expired_once:
            self._expired_once = True
            self._token = spotify.Token()                 # refreshed on the next tick
            return
        if e.kind == "expired":
            # 1.46.4: 401 again with a fresh token (e.g. a session of another account from the queue) – was tried
            # again twice a second without end; now counted like a network error (RETRY_S, MAX_ATTEMPTS). The
            # session stays: a new one would cost an upload of the day's quota on every try
            self._expired_once = False
            self._token = spotify.Token()
        if e.kind == "gone":
            self._session_gone(job)
            return
        if e.kind == "auth":
            self.state = "login_needed"
            self._say(_("YouTube: Anmeldung abgelaufen – noch einmal „Mit YouTube verbinden“ klicken."), False)
            return
        if e.kind in ("wait", "game"):                    # no room, no ffmpeg, DBD is open: until there is, however long
            self._hold(job, str(e), e.kind == "game")
            return
        if e.kind == "file" and not self._folder_answers(job):    # FSC-0021: the drive, not the file
            self._give_up(job, _("Aufnahmeordner nicht da"), final=False)
            return
        if e.kind == "forbidden":
            self._give_up(job, str(e), final=True)
            return
        if e.kind != "rate":                              # too many requests a minute: no video drops out for that (rule)
            job.attempts += 1                             # net, file: wait, try again, give up eventually
        # the network is the same for all; a file, or a playlist of a video that is up, is this one's matter
        own = e.kind == "file" or (bool(job.video) and e.kind != "rate")
        if not own:
            self._retry_at = time.time() + RETRY_S
        if job.attempts >= MAX_ATTEMPTS:
            self._give_up(job, str(e), final=True)
        elif own:
            self._hold(job, str(e), False)
        else:
            self._say(_("YouTube: {error} – neuer Versuch in {s} s", error=e, s=int(RETRY_S)), False)

    def _hold(self, job: Job, why: str, ok: bool):
        """FSC-0021: ``job`` is tried again in RETRY_S – the others go on. The same reason is said once. FSC-0126: a video whose
        names cannot be hidden is minutes of work for every try, so the pause grows."""
        _until, before, _ok, pause = self._waits.get(self._id(job), (0.0, "", ok, 0.0))
        pause = min(2 * pause, HIDE_RETRY_S) if job.hide and not ok and why == before else RETRY_S
        self._waits[self._id(job)] = (time.time() + pause, why, ok, pause)
        if why != before:
            self._say(_("YouTube: {n} in der Warteschlange – {why}", n=len(self._mine()), why=why), ok)

    def _give_up(self, job: Job, why: str, final: bool):
        if not final:
            self._hold(job, why, True)
            return
        there, maybe = self._has(job), job.ended and not job.video
        if there:
            self._forget(job)
            self._queue_changed()                         # before its copy goes: with it the session and ``ended`` go
        self._drop_copy(job)
        if not there:                                     # taken out meanwhile: nobody waits for it
            return
        if job.video:                                     # FSC-0021: it is up – only its playlist did not work
            self._tell("playlist", {"rel": job.rel, "kind": job.kind, "ok": False, "playlist": self._playlist_for(job), "why": why})
            self._say(_("YouTube: hochgeladen, aber nicht in die Playlist – {why}", why=why), False)
            return
        self._tell("failed", {"rel": job.rel, "kind": job.kind, "why": why, "maybe": maybe})
        if maybe:
            self._say(_("YouTube: ein Video ist vielleicht schon oben – bitte auf YouTube nachsehen"), False)
            return
        self._say(_("YouTube: nicht hochgeladen – {why}", why=why), False)
