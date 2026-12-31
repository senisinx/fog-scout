"""FSC-0100: "OBS einrichten" – switches on the WebSocket server of OBS and takes over its port and password, so nobody has
to type them. Only on the user's click (app_settings.obs_setup_start), in a thread of its own.

Of OBS's files only ``%APPDATA%\\obs-studio\\plugin_config\\obs-websocket\\config.json`` is read, and written is one thing
in it: the ``false`` of ``server_enabled``, in place (fsops.overwrite_inside) – never while OBS runs (it reads the file only at its start), never for a server without
a password (it listens on every address of this PC), never through a link, never with administrator rights. OBS is
never closed: the user is asked to, and it goes on by itself. It is opened once for each click, and only when it is certain that it is
closed – by what ``start`` is given, nothing here starts a program by itself; when that does not go, the user is asked for it too.
Everything else is set up by hand.

The password goes to the settings (encrypted, as when typed) and nowhere else: not into a text, the log or an error."""
from __future__ import annotations

import json
import logging
import os
import re
import threading
import time
from dataclasses import dataclass, field

from . import fsops, paths
from .i18n import N_, _

log = logging.getLogger("fogscout")

FILE = ("obs-studio", "plugin_config", "obs-websocket", "config.json")
DOWNLOAD = "https://obsproject.com/download"
MAX_BYTES = 256 * 1024
DEFAULT_PORT = 4455            # what OBS takes for a key that is not in the file
SWITCH = re.compile(rb'"server_enabled"[ \t\r\n]*:[ \t\r\n]*(false)')
ON = b"true "                  # as long as "false": nothing else in the file moves
PORTABLE_MARKS = ("portable_mode", "obs_portable_mode", "portable_mode.txt", "obs_portable_mode.txt")

WAIT_S = 600.0                 # the user closes and opens OBS: longer is no waiting any more
POLL_S = 1.5
SETTLE_S = 3.0                 # after OBS's window is gone it still writes its settings
GRACE_S = 20.0                 # OBS is open and its server on: until then it should answer
LOOKS, LOOK_S = 3, 0.2         # OBS replaces the file in more than one step: a bad look is taken again
WRITES = 3

# what is going on …
WAIT, CLOSE, START, OPEN, CONNECT, AGAIN = "wait", "close", "start", "open", "connect", "again"
# … and how it ended
DONE, ADMIN, NO_OBS, PORTABLE, NO_PASSWORD, FILE_BAD, TIMEOUT, CANCELLED, TYPED = (
    "done", "admin", "no_obs", "portable", "no_password", "file", "timeout", "cancelled", "typed")
BY_HAND = N_("Von Hand geht es so: in OBS unter Werkzeuge → WebSocket-Servereinstellungen den Server einschalten, dann Port und "
             "Passwort hier eintragen.")
TEXTS = {
    WAIT: (N_("Einen Moment …"),),
    CLOSE: (N_("Bitte OBS schliessen. Danach geht es von selbst weiter."),),
    START: (N_("OBS wird gestartet …"),),
    OPEN: (N_("Bitte jetzt OBS öffnen. Fog Scout verbindet sich dann von selbst."),),
    CONNECT: (N_("Verbinde mit OBS …"),),
    AGAIN: (N_("OBS antwortet nicht. Bitte OBS einmal schliessen und wieder öffnen."),),
    DONE: (N_("OBS ist verbunden. Port und Passwort sind übernommen."),),
    ADMIN: (N_("Fog Scout läuft als Administrator und ändert dann nichts an OBS."), BY_HAND),
    NO_OBS: (N_("OBS nicht gefunden. Du bekommst es kostenlos auf obsproject.com."),),
    PORTABLE: (N_("Dein OBS ist eine portable Version, die Fog Scout nicht einrichten kann."), BY_HAND),
    NO_PASSWORD: (N_("Der WebSocket-Server von OBS ist ohne Passwort eingestellt. Andere Geräte in deinem Netz könnten OBS damit "
                     "steuern, darum schaltet Fog Scout ihn nicht ein."), BY_HAND),
    FILE_BAD: (N_("Fog Scout kann die Einstellungen von OBS nicht sicher ändern."), BY_HAND),
    TIMEOUT: (N_("Zu lange auf OBS gewartet. Versuche es noch einmal."),),
    CANCELLED: (N_("Abgebrochen."),),
    TYPED: (N_("Port oder Passwort wurde inzwischen von Hand geändert, darum wurde nichts übernommen."),),
}
LEFT_ON = N_("Der WebSocket-Server in OBS ist schon eingeschaltet.")


def text(what: str, written: bool = False) -> str:
    """What the user reads. ``written``: this run switched the server on, and it stays on although it did not end well."""
    parts = [_(part) for part in TEXTS[what]]
    if written and what in (TIMEOUT, CANCELLED, TYPED, FILE_BAD, NO_PASSWORD):
        parts.insert(1, _(LEFT_ON))
    return " ".join(parts)


class Unfit(Exception):
    """The file is not one to be read or written here: a link, too big, no JSON object, a value of the wrong kind."""


@dataclass(frozen=True)
class Found:
    """The server's settings as OBS would read them now."""
    enabled: bool = False
    port: int = DEFAULT_PORT
    password: str = field(default="", repr=False)
    protected: bool = True                                         # OBS asks for a password, and has one or makes one at its start
    raw: bytes | None = field(default=None, repr=False)            # None: there is no file yet
    at: int = -1                                                   # where its "false" stands in ``raw``
    first: bool = True                                             # OBS was never started: it opens with a window of its own to set it up


@dataclass(frozen=True)
class End:
    why: str
    written: bool = False
    port: int = 0
    password: str = field(default="", repr=False)


def roaming() -> str:
    """The user's folder for settings, from Windows itself (never %APPDATA%); "" when unknown."""
    return paths.known_folder("RoamingAppData")


def portable(exe: str) -> bool:
    """OBS keeps its settings in its own folder (obs64.exe lies in <folder>\\bin\\64bit). Started with --portable instead of
    one of these files it cannot be told apart: it then never answers, and the waiting ends."""
    folder = os.path.dirname(os.path.dirname(os.path.dirname(exe)))
    return any(os.path.lexists(os.path.join(folder, name)) for name in PORTABLE_MARKS)


def _once(pairs):
    out = dict(pairs)
    if len(out) != len(pairs):
        raise Unfit("a key twice")
    return out


def _no_number(_text):
    raise Unfit("no number")


def _linked(path: str) -> bool:
    return fsops.linked_root(path, path.replace("\\", "/").count("/") + 1)       # the file and every folder above it


def look(folder: str) -> Found:
    """The settings below ``folder`` (roaming()). Unfit when they are not to be touched, OSError when they cannot be read."""
    if not folder or not os.path.isdir(folder):
        raise Unfit("no folder")
    path = os.path.join(folder, *FILE)
    if _linked(path):
        raise Unfit("a link")
    if not os.path.lexists(path):
        return Found()
    if fsops.foreign_name(path):
        raise Unfit("no plain file")
    with fsops.open_inside(folder, path) as fh:
        raw = fh.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise Unfit("too big")
    d = _parsed(raw)
    if not isinstance(d, dict):
        raise Unfit("no object")
    enabled, port = d.get("server_enabled", False), d.get("server_port", DEFAULT_PORT)
    asks, password = d.get("auth_required", True), d.get("server_password", "")
    first = d.get("first_load", True)
    if (type(enabled) is not bool or type(asks) is not bool or type(first) is not bool or type(port) is not int or not 0 < port < 65536
            or type(password) is not str or not password.isprintable()):
        raise Unfit("a value of the wrong kind")
    at = -1 if enabled else _place(raw, d)
    # without a password OBS makes one, but only at its very first start
    return Found(enabled, port, password, asks and (bool(password) or first), raw, at, first)


def _parsed(raw: bytes):
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_once, parse_constant=_no_number)
    except (ValueError, RecursionError):
        raise Unfit("no JSON") from None                           # (the error itself holds the whole text)


def _place(raw: bytes, values: dict) -> int:
    """Where the ``false`` of ``server_enabled`` stands: found once, and with ON there everything else reads as before."""
    found = list(SWITCH.finditer(raw))
    if len(found) != 1:
        raise Unfit("no switch")
    at = found[0].start(1)
    if _parsed(raw[:at] + ON + raw[at + len(ON):]) != {**values, "server_enabled": True}:
        raise Unfit("no switch")
    return at


def switch_on(folder: str, found: Found, still) -> None:
    """The switch in the file ``found`` was read from; without a file a new one with this one key. ``still()``: OBS is closed
    and nobody cancelled – asked right before the write. fsops.Changed or FileExistsError: nothing was written."""
    path = os.path.join(folder, *FILE)
    if found.raw is not None:
        if _linked(path):
            raise Unfit("a link")
        fsops.overwrite_inside(folder, path, found.raw, found.at, ON, still)
        return
    if not still():
        raise fsops.Changed("not now")
    if not fsops.plain_dir(os.path.dirname(path), len(FILE)) or _linked(path):
        raise Unfit("a link")
    if not still():
        raise fsops.Changed("not now")
    fsops.write_new(path, b'{"server_enabled": true}')


class Setup:
    """One run. ``running()``: an OBS window is open, or that is not certain; ``probe(port, password)``: OBS answers there; ``said(what)``: what is
    going on changed (CLOSE, START, OPEN, CONNECT, AGAIN). ``start(exe, first)`` opens OBS, an OSError: it did not. ``run`` blocks – never in the window's thread – until it ended, for
    WAIT_S at most; ``cancel`` ends it from any thread."""

    def __init__(self, running, probe, exe, elevated, said=lambda what: None, folder=roaming, clock=time.monotonic,
                 start=None):
        self.running, self.probe, self.exe, self.elevated = running, probe, exe, elevated
        self.said, self.folder, self.clock, self.start = said, folder, clock, start
        self.written = False
        self._what = ""
        self._off = threading.Event()

    def cancel(self):
        """Nothing is written after this; what was written before is told (``End.written``)."""
        self._off.set()

    @property
    def cancelled(self) -> bool:
        return self._off.is_set()

    def _still(self) -> bool:
        return not self.running() and not self._off.is_set()

    def run(self) -> End:
        try:
            end = self._run()
        except Exception as e:                                     # only its kind: the text may hold what stood in the file
            log.info("OBS-Einrichtung: %s", type(e).__name__)
            end = End(FILE_BAD)
        if self._off.is_set():
            end = End(CANCELLED)
        return End(end.why, self.written, end.port, end.password)

    def _say(self, what: str):
        if what != self._what:
            self._what = what
            self.said(what)

    def _look(self, folder: str) -> Found:
        for left in reversed(range(LOOKS)):
            try:
                return look(folder)
            except (Unfit, OSError):
                if not left or self._off.wait(LOOK_S):
                    raise

    def _open(self, exe: str, first: bool) -> bool:
        """The one start of this click. False: the user has to do it."""
        self._say(START)
        try:
            self.start(exe, first)
            return True
        except Exception as e:
            log.info("OBS-Einrichtung: OBS nicht gestartet (%s)", type(e).__name__)
            return False

    def _run(self) -> End:
        if self.elevated():
            return End(ADMIN)
        exe = self.exe()
        if exe is None:
            return End(NO_OBS)
        if portable(exe):
            return End(PORTABLE)
        folder, until = self.folder(), self.clock() + WAIT_S
        gone, since, writes = None, None, 0
        asked = None if self.start is not None else -GRACE_S        # when OBS was opened from here; so long ago: it is the user's turn
        while not self._off.is_set():
            now = self.clock()
            if now >= until:
                return End(TIMEOUT)
            up, found = self.running(), self._look(folder)
            if not found.protected:
                return End(NO_PASSWORD)
            if up:
                gone, asked = None, asked if asked is None else -GRACE_S
                if not found.enabled:
                    since = None
                    self._say(CLOSE)
                else:
                    since = now if since is None else since
                    if since == now:
                        self._say(CONNECT)
                    if found.password and self.probe(found.port, found.password):
                        return End(DONE, port=found.port, password=found.password)
                    if self.clock() - since >= GRACE_S:            # it was started before the switch, or has another password by now
                        self._say(AGAIN)
            else:
                since, gone = None, now if gone is None else gone
                if found.enabled and asked is not None:
                    if now - asked >= GRACE_S:
                        self._say(OPEN)
                elif found.enabled and now - gone >= SETTLE_S:
                    if self._still():                              # last
                        asked = now if self._open(exe, found.first) else -GRACE_S
                        continue
                elif now - gone < SETTLE_S:                        # also at first: it may just be closing
                    self._say(WAIT)
                else:
                    if writes == WRITES:                           # something switches it off again and again
                        return End(FILE_BAD)
                    writes += 1
                    try:
                        switch_on(folder, found, self._still)
                        self.written = True
                        continue                                   # what counts is what stands there now
                    except (fsops.Changed, FileExistsError):
                        pass
            self._off.wait(POLL_S)
        return End(CANCELLED)
