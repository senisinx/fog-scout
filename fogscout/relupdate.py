"""1.33 (.exe, stage 5): updates of the installed program from GitHub Releases – standard library only.

A release is built when the user starts the workflow by hand on main (1.50.7; until then every merge did –
.github/workflows/build.yml, job ``release``): tag ``build-<N>`` with
``FogScout-Setup-<version>.exe`` and ``….exe.sha256``. The packaged program knows its own build number from
``build-info.json`` next to its files (written by CI before PyInstaller).

The program asks GitHub (``API`` – the latest release of this repository, nothing else) only when the user clicks
"Jetzt nach Updates suchen" or, unless "Bei neuem Update" says "Nicht suchen", once after the start. Downloading the
setup needs a click ("Aktualisieren und neu starten" or the pop-up) or "Automatisch installieren" (1.57.180, off by
default); the file must come from this repository's release download path,
stay under ``MAX_BYTES`` and match the SHA-256 the release states (the ``.sha256`` asset and, when GitHub lists one,
the asset's own digest). Installing needs one more confirmation (not after the pop-up or with
"Automatisch installieren"); then (1.33.2) the program checks the setup once more, starts
it itself and quits – the setup waits for the program to end (installer/fogscout.iss, InitializeSetup). Until 1.33.1 a
helper ran from the program folder and could hold the files the setup replaces. Nothing is sent but the requests, no
account, no token, nothing about the user.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from . import fsops
from .i18n import _

REPO = "senisinx/fog-scout"
API = f"https://api.github.com/repos/{REPO}/releases/latest"
DOWNLOAD_PREFIX = f"https://github.com/{REPO}/releases/download/"
TAG = re.compile(r"^build-(\d{1,9})$")
SHOWN = re.compile(r"\(Build (\d{1,9})\)$")   # 1.38.56: the release title "Fog Scout <version> (Build <shown>)"
SETUP = re.compile(r"^FogScout-Setup-[0-9][0-9A-Za-z.]*\.exe$")
STAGED_TMP = re.compile(r"^\.(.+\.exe)\.\d+\.[0-9a-f]+\.tmp$")      # fsops.tmp_name of a setup being copied
INFO_FILE = "build-info.json"
UPDATE_DIR = os.path.join("cache", "update")
MAX_BYTES = 400 * 1024 * 1024        # the setup is ~120 MB (1.32)
MAX_JSON = 2 * 1024 * 1024
TIMEOUT_S = 30
CHUNK = 1024 * 1024
USER_AGENT = "FogScout-updater"
# 1.46.1: GitHub answers now and then with 502/503/504 (user: "HTTP Error 504: Gateway Time-out" on "Aktualisieren
# und neu starten"). Such an answer and a dropped connection are tried again after a short wait; a refusal
# (403 rate limit, 404) or a wrong file never is.
TRANSIENT_HTTP = frozenset({500, 502, 503, 504})
RETRY_WAITS_S = (3, 10)              # waits before the 2nd and 3rd try
SLEEP = time.sleep                   # the tests replace it


@dataclass
class Release:
    build: int
    version: str
    tag: str
    setup_name: str
    setup_url: str
    size: int
    sha_url: str
    digest: str = ""                 # GitHub's own "sha256:…" of the asset, when listed
    sha256: str = ""                 # 1.33.1: the checked SHA-256 after download() – the install helper checks it again
    shown: int = 0                   # 1.38.56: the number the user sees (merges since 1.38.55); ``build`` is compared


def shown_build(info) -> int:
    """1.38.56: the build number to show – ``shown`` (counted from 1 again) or, for older builds, ``build``."""
    return info.get("shown", info.get("build", 0)) if isinstance(info, dict) else (info.shown or info.build)


def own_build(root: str) -> dict:
    """{"build": int, "version": str, "commit": str[, "shown": int]} of this packaged program – {} from source."""
    try:
        with open(os.path.join(root, INFO_FILE), encoding="utf-8") as fh:
            info = json.load(fh)
        mine = {"build": int(info.get("build", 0)), "version": str(info.get("version", "")),
                "commit": str(info.get("commit", ""))}
        if "shown" in info:
            mine["shown"] = int(info["shown"])
        return mine
    except (OSError, ValueError, TypeError, AttributeError):
        return {}


def parse_release(data: dict) -> Release:
    """The parts of a release that matter, checked; ValueError when anything is not as the workflow makes it."""
    if not isinstance(data, dict) or data.get("draft") or data.get("prerelease"):
        raise ValueError("kein veröffentlichtes Release")
    m = TAG.match(str(data.get("tag_name", "")))
    if not m:
        raise ValueError("unbekanntes Tag")
    tag = m.group(0)
    assets = {a.get("name"): a for a in data.get("assets") or [] if isinstance(a, dict)}
    setups = [n for n in assets if isinstance(n, str) and SETUP.match(n)]
    if len(setups) != 1:
        raise ValueError("kein eindeutiges Setup im Release")
    name = setups[0]
    setup, sha = assets[name], assets.get(name + ".sha256")
    if not sha:
        raise ValueError("Prüfsumme fehlt im Release")
    base = DOWNLOAD_PREFIX + tag + "/"
    for a, n in ((setup, name), (sha, name + ".sha256")):
        if a.get("browser_download_url") != base + n:
            raise ValueError("Download-Adresse gehört nicht zu diesem Programm")
    size = int(setup.get("size") or 0)
    if not 0 < size <= MAX_BYTES:
        raise ValueError("unerwartete Grösse")
    digest = setup.get("digest")
    if digest is None:                       # not listed: the .sha256 file decides alone
        digest = ""
    elif not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
        # FSC-0049: listed, but not as "sha256:" and 64 hex digits – the two checksums cannot be compared: no update
        raise ValueError("Prüfsummen von GitHub und Release passen nicht zusammen")
    version = name[len("FogScout-Setup-"):-len(".exe")]
    shown = SHOWN.search(str(data.get("name") or ""))
    return Release(int(m.group(1)), version, tag, name, setup["browser_download_url"], size,
                   sha["browser_download_url"], digest[len("sha256:"):], shown=int(shown.group(1)) if shown else 0)


def _opener():
    """1.33.1 (audit M-2): redirects (GitHub sends release downloads to its storage host) only to https – since
    1.33.5 the program's one opener (net.py). 1.57.151 (red team RT-02): trusting only the machine's root
    certificates – what comes back names the setup this program starts as administrator."""
    from .net import opener
    return opener(machine_trust=True)


def transient(e: BaseException) -> bool:
    """A failure that may be gone in a few seconds: a 5xx gateway/server answer, a timeout, a dropped connection.
    Never a refusal (403/404), a redirect without https (SafeRedirect) or a wrong file (ValueError)."""
    if isinstance(e, urllib.error.HTTPError):
        return e.code in TRANSIENT_HTTP
    if isinstance(e, urllib.error.URLError):
        return isinstance(e.reason, (TimeoutError, ConnectionError))
    return isinstance(e, (TimeoutError, ConnectionError))


def _retrying(fn, retried=None):
    """fn() – tried again after RETRY_WAITS_S while it fails transiently; ``retried(n, total)`` before try n."""
    total = len(RETRY_WAITS_S) + 1
    for n, wait in enumerate((0,) + tuple(RETRY_WAITS_S), start=1):
        if wait:
            if retried:
                retried(n, total)
            SLEEP(wait)
        try:
            return fn()
        except Exception as e:
            if n == total or not transient(e):
                raise


def rate_limit_reset(e: BaseException) -> float | None:
    """GitHub's limit for unauthenticated requests (60 an hour per address) is used up: a 403 with
    ``X-RateLimit-Remaining: 0`` – the time it lifts from ``X-RateLimit-Reset`` (Unix seconds), else None."""
    if not isinstance(e, urllib.error.HTTPError) or e.code != 403 or e.headers is None:
        return None
    try:
        if str(e.headers.get("X-RateLimit-Remaining", "")).strip() != "0":
            return None
        reset = float(str(e.headers.get("X-RateLimit-Reset", "")).strip())
    except (TypeError, ValueError, AttributeError):
        return None
    return reset if reset > 0 and reset == reset and reset != float("inf") else None


def describe_error(e: BaseException) -> str:
    """What the user reads when a look or download failed – a busy GitHub said in words, else the error itself."""
    reset = rate_limit_reset(e)
    if reset is not None:          # the raw "HTTP Error 403: rate limit exceeded" did not say when to try again
        try:
            at = time.strftime("%H:%M", time.localtime(reset))
        except (OverflowError, OSError, ValueError):
            at = None
        if at:
            return _("GitHub-Limit erreicht – erneut ab {time}", time=at)
    if isinstance(e, urllib.error.HTTPError) and e.code in TRANSIENT_HTTP:
        return _("GitHub antwortet gerade nicht (HTTP {code}) – bitte in einigen Minuten erneut versuchen.",
                 code=e.code)
    if transient(e):
        return _("Keine Antwort von GitHub (Zeitüberschreitung/Verbindung) – bitte später erneut versuchen.")
    return str(e)


def _get(url: str, opener, limit: int, retried=None, retry: bool = True) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"})

    def once():
        with opener.open(req, timeout=TIMEOUT_S) as r:
            return r.read(limit + 1)
    data = _retrying(once, retried) if retry else once()
    if len(data) > limit:
        raise ValueError("Antwort zu gross")
    return data


def latest(opener=None, retry: bool = True) -> Release:
    data = json.loads(_get(API, opener or _opener(), MAX_JSON, retry=retry).decode("utf-8"))
    return parse_release(data)


def check(root: str, opener=None, retry: bool = True):
    """(state, message, can_apply, release) – state "current" | "available" | "error"; only reads GitHub.
    FSC-0049: ``retry`` False = one request and no more – the look after the start, which the program itself
    repeats (SettingsTab.RELEASE_RETRY_MS): with the tries in here it asked up to three times each."""
    mine = own_build(root)
    try:
        rel = latest(opener, retry)
    except (OSError, ValueError) as e:
        return "error", _("Update-Prüfung fehlgeschlagen: {error}", error=describe_error(e)), False, None
    if rel.build <= mine.get("build", 0):
        return "current", _("Kein Update – Version {version} (Build {build}) ist aktuell.",
                            version=mine.get("version") or "?", build=shown_build(mine)), False, None
    return ("available", _("Update verfügbar: {old} → {new} (Build {build}).", old=mine.get("version") or "?",
                           new=rel.version, build=shown_build(rel)), True, rel)


def expected_sha(rel: Release, opener=None, retried=None) -> str:
    """The SHA-256 the release states: its .sha256 file (first word), equal to GitHub's digest when that is listed."""
    text = _get(rel.sha_url, opener or _opener(), 4096, retried).decode("ascii", "replace").strip()
    word = (text.split() or [""])[0].lower()
    if not re.fullmatch(r"[0-9a-f]{64}", word):
        raise ValueError("Prüfsummen-Datei unlesbar")
    if rel.digest and rel.digest != word:
        raise ValueError("Prüfsummen von GitHub und Release passen nicht zusammen")
    return word


def download(rel: Release, data_dir: str, opener=None, progress=None, retried=None) -> str:
    """Fetch the setup into data_dir/cache/update, check size and SHA-256; returns its path. A failed or wrong
    download leaves nothing behind; older setups there are removed. 1.46.1: a 5xx answer or a dropped connection
    starts the download again from the beginning (``retried(n, total)``), at most len(RETRY_WAITS_S) times."""
    opener = opener or _opener()
    want = expected_sha(rel, opener, retried)
    folder = os.path.join(data_dir, UPDATE_DIR)
    if _linked(folder):
        raise ValueError(_("Der Update-Ordner ist ein Link – Download abgelehnt."))
    os.makedirs(folder, exist_ok=True)
    if _linked(folder):                             # made just now: still checked before the first write
        raise ValueError(_("Der Update-Ordner ist ein Link – Download abgelehnt."))
    final = os.path.join(folder, rel.setup_name)
    tmp = final + ".part"
    req = urllib.request.Request(rel.setup_url, headers={"User-Agent": USER_AGENT})

    def fresh_part():
        """CR-017: the .part made new and exclusively – a leftover of ours goes first; a link planted under that
        name is never written through (O_EXCL does not follow it: the download fails instead)."""
        if os.path.lexists(tmp):
            fsops.delete_inside(folder, tmp)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o644)
        return os.fdopen(fd, "wb")

    def once() -> str:
        h, got = hashlib.sha256(), 0
        with opener.open(req, timeout=TIMEOUT_S) as r, fresh_part() as fh:
            while True:
                block = r.read(CHUNK)
                if not block:
                    break
                got += len(block)
                if got > MAX_BYTES or got > rel.size:
                    raise ValueError("Download grösser als angekündigt")
                h.update(block)
                fh.write(block)
                if progress:
                    progress(got, rel.size)
        if got != rel.size:
            raise ValueError("Download unvollständig")
        return h.hexdigest()
    try:
        if _retrying(once, retried) != want:
            raise ValueError("Prüfsumme passt nicht – Datei verworfen")
        # CR-017 (code review): one replace instead of remove + rename (no moment without the file, no race on the
        # name); a link at the final name is replaced itself, never followed
        os.replace(tmp, final)
        rel.sha256 = want
    except BaseException:
        try:
            fsops.delete_inside(folder, tmp)        # CR-017: our own .part, never through a link
        except OSError:
            pass
        raise
    for name in os.listdir(folder):                 # older setups and leftovers: only our own names
        path = os.path.join(folder, name)
        if path != final and (SETUP.match(name) or (name.endswith(".exe.part") and SETUP.match(name[:-5]))):
            try:
                fsops.delete_inside(folder, path)
            except OSError:
                pass
    return final


def _linked(folder: str) -> bool:
    """1.55.4 (audit SEC-5): ``folder`` (``cache/update`` or the program's ``update``) or its parent is a symlink or a
    junction – the elevated program would write and delete wherever it points (the data folder is the user's)."""
    return fsops.is_link(folder) or fsops.is_link(os.path.dirname(os.path.abspath(folder)))


def clean_update_folder(folder: str) -> int:
    """1.33.1 (audit M-3): at the start of the installed program – a setup in the update folder was either installed
    (this is the new version) or not wanted; only our own names go (setups and .part leftovers). Returns how many.
    1.34: ``folder`` is the folder itself – the download folder in data_dir and the program folder's "update"."""
    gone = 0
    if _linked(folder):                             # 1.55.4 (audit SEC-5): never delete through a link
        return 0
    try:
        names = os.listdir(folder)
    except OSError:
        return 0
    for name in names:
        tmp = STAGED_TMP.match(name)                # 1.57.174: the copy of a setup cut off by a power cut (≤ 400 MB)
        if SETUP.match(name) or (name.endswith(".exe.part") and SETUP.match(name[:-len(".part")])) \
                or (tmp and SETUP.match(tmp.group(1))):
            try:
                fsops.delete_inside(folder, os.path.join(folder, name))     # CR-017: the checked primitive
                gone += 1
            except OSError:
                pass
    return gone


LOG_FILE = "setup.log"


def install_args(log: str | None = None, tray: bool = False) -> list[str]:
    """Setup parameters for an update: progress only, no questions, Fog Scout starts again afterwards (/update=1 →
    installer/fogscout.iss [Run]/DeinitializeSetup). 1.33.2: ``log`` = Inno Setup's own log (cache/update/setup.log)
    – what went wrong is readable afterwards. 1.57.181: ``tray`` = Fog Scout starts again in the notification area
    (through its autostart task, the one with --tray; without that task as usual)."""
    args = ["/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/update=1"]
    if tray:
        args.append("/tray=1")
    if log:
        args.append(f'/LOG="{log}"')
    return args
