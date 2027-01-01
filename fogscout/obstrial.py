"""FSC-0100: the trial recording – the last step of the guided set-up of OBS (``Trial``), on the user's click only. OBS records for a few
seconds as it will record a round, ffmpeg looks at the file, and it goes again.

What counts (docs/regeln/obs.md):
* Never while OBS records, streams, keeps the last seconds or runs its virtual camera (``runs``), nor during a round. A round that
  begins in the middle takes the running recording over: from then on it is the round's and nothing of the trial's is left.
* A trial is no round and no clip: it is never the recorder's ``active``, stands in no index and is told to nobody else.
* Deleted is only the file OBS names in its answer to the stop of this very trial, and only when it lies right in the recordings
  folder, was not there before, is the very file that was there at the stop (fsops.which), has not changed since it was looked at and
  stands in no index – and when no other video came there while it ran: then the user may have recorded something themself. An answer
  of OBS that got lost on the way (``smooth``), or any other doubt: it stays and is named.
* What the user begins in OBS in its first two seconds is taken for it and stopped, too – and so is what begins while OBS does not answer
  the start, or has answered it and records nothing yet (``slow``). That file is never deleted.
* Voices: what the user switched off is muted where it is ours or OBS's own. A source of the user's own is never touched; before one of
  those with a voice is recorded, the user is told (``VOICES``) and clicks once more.

The recorder (obsrec.Recorder) starts and stops it on its thread; only the look at the file (``judge``) has one of its own."""
from __future__ import annotations

import logging
import os
import threading
import time

from . import fsops
from .i18n import N_, _
from .obssource import ObsError, _new_in, buffer_missing

log = logging.getLogger("fogscout")

TRIAL_S, MOST_S = 4.0, 5.0         # so long it records: with the way there and back never more than five seconds
LEAST_S = 1.0                       # … and at least so long, when OBS took its time to answer the start
GRACE_S, AGAIN_S = 0.3, 1.0         # the recorder's thread is this late: it is stopped beside it, and tried again
SETTLE_S, POLL_S = 2.0, 0.1         # OBS writes the end of its file after it has answered the stop
ENDS_S = 15.0                       # … on a slow drive for longer: a round that begins waits so long for it
BEGINS_S = 15.0                     # OBS took the start and records nothing: so long it may begin yet
OFTEN_S, SELDOM_S = 600.0, 60.0     # an OBS that does not answer any more is asked often for so long, then every so many seconds
DELETE_TRIES, DELETE_WAIT_S = 6, 0.25           # a virus scanner looks at a new file first
LOOKS_AT = (0.3, 0.5, 0.7)
LISTEN_S = 5.0                      # … and so long its sound may take: the hint is not worth waiting for

# how it ended, or stands
(RUNS, CHECKS, DONE, LATER, ROUND, TAKEN, OURS, RECORDS, STREAMS, BUFFER, OTHER, NO_FOLDER, READ_ONLY, FULL, AWAY, PASSWORD, PORT, PROFILE,
 SOUND, START, LOST, STOLEN, EMPTY, BLACK, TRACKS, ELSEWHERE, NO_FFMPEG, CUT, FAILED, FIRST, WAIT, VOICES, QUIET) = (
    "runs", "checks", "done", "later", "round", "taken", "ours", "records", "streams", "buffer", "other", "no folder", "read only", "full",
    "away", "password", "port", "profile", "sound", "start", "lost", "stolen", "empty", "black", "tracks", "elsewhere", "no ffmpeg", "cut",
    "failed", "first", "wait", "voices", "quiet")
TEXTS = {
    RUNS: N_("Die Probeaufnahme läuft …"),
    CHECKS: N_("Fog Scout prüft die Probe …"),
    DONE: N_("Fertig. OBS nimmt auf, Bild und Tonspuren sind da."),
    QUIET: N_("Fertig. OBS nimmt auf, aber vom Spiel war in der Probe nichts zu hören. Vielleicht war DBD gerade still, zum Beispiel im "
              "Hintergrund. Fehlt der Ton auch in deinen Aufnahmen, prüfe ihn unter „Verbindungen → OBS“."),
    LATER: N_("Fertig. OBS nimmt auf. Bild und Spielton werden beim nächsten Start von DBD geprüft."),
    ROUND: N_("Während einer Runde gibt es keine Probeaufnahme."),
    TAKEN: N_("Aus der Probe ist eine richtige Aufnahme geworden, sie läuft weiter."),
    OURS: N_("Es läuft gerade eine Aufnahme. Klicke danach noch einmal."),
    RECORDS: N_("OBS nimmt gerade selbst auf. Beende das in OBS und klicke noch einmal."),
    STREAMS: N_("OBS streamt gerade oder nutzt die virtuelle Kamera. Klicke danach noch einmal."),
    BUFFER: N_("Der Wiederholungspuffer von OBS läuft, und eine Probe könnte ihn stören. Fog Scout prüft stattdessen die Datei deiner "
               "nächsten Runde."),
    OTHER: N_("Fog Scout nimmt gerade ohne OBS auf. Wähle zuerst „Aufnehmen mit: OBS“."),
    NO_FOLDER: N_("Der Aufnahmeordner ist nicht erreichbar. Schliesse die Platte an oder wähle einen anderen Ordner."),
    READ_ONLY: N_("In den Aufnahmeordner lässt sich nichts schreiben. Wähle einen anderen Ordner."),
    FULL: N_("Das Aufnahme-Laufwerk ist fast voll. Schaffe Platz oder wähle einen anderen Ordner."),
    AWAY: N_("OBS ist nicht erreichbar. Öffne OBS und klicke noch einmal."),
    PASSWORD: N_("Das Passwort passt nicht zu OBS. Klicke auf „OBS einrichten“ oder trage es von Hand ein."),
    PORT: N_("Auf diesem Port antwortet nicht OBS. Klicke auf „OBS einrichten“ oder trage den Port von Hand ein."),
    SOUND: N_("Der Ton liess sich in OBS nicht einstellen. Darum hat Fog Scout nichts aufgenommen."),
    START: N_("OBS startet die Aufnahme nicht, meistens wegen des Encoders. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen."),
    LOST: N_("OBS antwortet nicht mehr. Fog Scout stoppt die Probe, sobald es wieder geht."
             " Läuft sie in OBS noch, kannst du sie auch dort stoppen."),
    STOLEN: N_("Die Probe war schon zu Ende, und OBS nimmt inzwischen etwas anderes auf. Ihre Datei bleibt liegen."),
    EMPTY: N_("Die Probe ist leer oder nicht lesbar. Wähle in OBS unter „Einstellungen → Ausgabe“ einen anderen Encoder."),
    BLACK: N_("Die Probe ist schwarz. Stelle DBD auf „Fenster-Vollbild“ und klicke noch einmal."),
    TRACKS: N_("In der Probe fehlt Ton: {got} von {want} Tonspuren sind da. Prüfe in OBS die Audiospuren unter „Einstellungen → Ausgabe“."),
    ELSEWHERE: N_("OBS nimmt in einen anderen Ordner auf. Stelle in OBS unter „Einstellungen → Ausgabe“ deinen Aufnahmeordner ein."),
    NO_FFMPEG: N_("OBS nimmt auf. Prüfen lässt sich die Probe nicht, weil ffmpeg fehlt."),
    CUT: N_("Die Probe wurde unterbrochen. Klicke noch einmal."),
    FAILED: N_("Die Probe ging nicht. Mehr dazu steht im Log."),
    FIRST: N_("Klicke zuerst auf „OBS einrichten“, damit das eigene Profil angelegt wird."),
    WAIT: N_("Die Einrichtung läuft noch. Klicke danach noch einmal."),
    VOICES: N_("In deinem OBS gibt es eigene Tonquellen, die deine Stimme oder Discord aufnehmen können: {names}. Fog Scout schaltet sie "
               "nicht stumm, auch in deinen Runden nicht. Ist das in Ordnung, klicke noch einmal."),
}
NEVER = N_("Mit eigenem Profil sind sie nie dabei.")
LEFT = N_("Die Probedatei bleibt liegen: {file}")
GOOD = frozenset({DONE, LATER, QUIET})       # (QUIET is a hint: the game may just have been silent)
UNDER_WAY = frozenset({RUNS, CHECKS})


def text(what: str, own: str = "", left: str = "", names=(), inside: bool = False, **more) -> str:
    """What is told of ``what``. ``own``: why OBS did not go into our profile (obsown's word). ``left``: the file that stays. ``names``: the
    sources of VOICES, ``inside``: they are in ours, or would be heard there too."""
    from . import obsown
    from .obsrec import ObsClient
    if names:
        more["names"] = ", ".join(ObsClient.clean(n, 40) for n in names[:3]) + (" …" if len(names) > 3 else "")
    said = obsown.text(own) if what == PROFILE else _(TEXTS[what], **more) if what in TEXTS else ""
    return " ".join(filter(None, (said, _(NEVER) if what == VOICES and not inside else "", _(LEFT, file=left) if left else "")))


def why(e: ObsError) -> str:
    """No connection: the word for it."""
    said = str(e)
    if said in (_("OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)"),
                _("OBS hat die Anmeldung abgelehnt – Passwort falsch?")):
        return PASSWORD
    return PORT if said in (_("Kein obs-websocket auf diesem Port"), _("Keine Antwort von obs-websocket"), _("Falsche WebSocket-Antwort"),
                            _("Unerwartete Begrüssung von OBS")) else AWAY


def runs(c) -> str:
    """What of OBS runs and would be disturbed, "" = nothing. What OBS has not got does not run."""
    for kind, word in (("GetRecordStatus", RECORDS), ("GetStreamStatus", STREAMS), ("GetVirtualCamStatus", STREAMS),
                       ("GetReplayBufferStatus", BUFFER)):
        try:
            on = c.request(kind).get("outputActive")
        except ObsError as e:
            if kind in ("GetVirtualCamStatus", "GetReplayBufferStatus") and e.code is not None and buffer_missing(e):
                continue
            raise
        if on is not False:
            return word
    return ""


def writable(folder: str) -> bool:
    """A file can be made in ``folder``: tried with an empty one, which goes at once."""
    try:
        fsops.discard_tmp(fsops.write_tmp(os.path.join(folder, "probe"), b""))
        return True
    except OSError:
        return False


class Trial:
    """One trial from its StartRecord on. ``a``: what ObsSource has to know of a recording, as the recorder keeps it of a round."""

    def __init__(self, folder: str, want: int, picture: bool, tracks: int = 0, steady=None, source=None, login=()):
        self.folder, self.want = folder, want           # … and so many tracks OBS's profile promises (0: it does not say)
        self.picture = picture                          # DBD runs: what is black now would be black in a round
        self.tracks, self.steady = tracks, steady       # as of a round (Recorder._begin), should it become one
        self.source, self.login = source, login         # whom it is asked of to its end, whatever is chosen meanwhile
        self.is_new = _new_in(folder)                   # looked at before OBS begins
        self.before = _names(folder)
        self.a = {"since": time.time(), "mark": object(), "unseen": True}      # its age tells whether what runs is it (ObsSource.foreign)
        self.alone = False                              # only_one, as soon as OBS has stopped it
        self.late = False                               # OBS did not answer the stop: it is asked again
        self.over = threading.Event()                   # it is stopped, or late: nobody has to do it beside the recorder's thread
        self.smooth = True                              # OBS has answered the start and the stop: no doubt which file is meant
        self.slow = ""                                  # OBS took the start and recorded nothing when it was asked: what was told of it
        self.short = False                              # its start took so long that there is hardly anything to look at
        self.path, self.seen, self.key, self.thread = "", "", "", None
        self.begun = time.monotonic()
        self.due = self.begun + TRIAL_S

    def stopped(self, path):
        """OBS has just stopped it and named ``path``: which file that is, before anything else can get its name."""
        try:
            self.key = fsops.which(path) if path else ""
        except (OSError, ValueError):
            self.key = ""

    def ran(self) -> bool:
        """OBS has recorded it: it was seen to, or a new video lies there. In doubt it has: then nothing more is stopped for it."""
        from .recindex import VIDEO_EXTS
        now = _names(self.folder)
        return bool(self.a.get("ran") or self.before is None or now is None or any(n.endswith(VIDEO_EXTS) for n in now - self.before))

    def only_one(self) -> bool:
        """No other video came into the folder: what OBS stopped is what it began. (It may make a second file of the same one.)"""
        from .recindex import VIDEO_EXTS
        now = _names(self.folder)
        if self.before is None or now is None:
            return False
        return {os.path.splitext(n)[0] for n in now - self.before if n.endswith(VIDEO_EXTS)} <= {
            os.path.splitext(os.path.normcase(os.path.basename(self.path)))[0]}

    def judge(self) -> tuple:
        """(the word, what its text needs) for the file. Reads only."""
        from . import obsrec
        if not self.is_new(self.path):
            return ELSEWHERE, {}
        try:
            st = os.stat(self.path)
        except OSError:
            return EMPTY, {}
        self.seen = fsops.identity(st)
        ffmpeg = obsrec.ffmpeg_exe()
        if not st.st_size:
            return EMPTY, {}
        if not ffmpeg:
            return NO_FFMPEG, {}
        length = obsrec.media_duration(self.path, ffmpeg) or 1.0
        looks = [obsrec._gray_look(ffmpeg, self.path, length * f) for f in LOOKS_AT]
        if not any(looks):
            return EMPTY, {}
        if self.picture and all(obsrec.black(v) for v in looks if v):
            return BLACK, {}
        got, want = obsrec.audio_tracks(self.path, ffmpeg), max(1, self.want)
        if got < want:
            return TRACKS, {"got": got, "want": want}
        if not self.picture:
            return LATER, {}
        return QUIET if self.quiet(ffmpeg, got) else DONE, {}

    def quiet(self, ffmpeg: str, n_tracks: int) -> bool:
        """Nothing of the game is to be heard in the file: on its own track where that is known, else on any of the ``n_tracks``. Only
        what was measured counts – whatever goes wrong here says nothing."""
        from . import obsrec
        from .clipedit import LEVEL_RE, SILENT_DB
        own = self.tracks & 0b10 and self.tracks.bit_count() == n_tracks           # track 2 of OBS is the game's (obsrec.SOURCE_TRACKS)
        ask = [self.tracks & 1] if own else range(n_tracks)
        graph = ";".join(f"[0:a:{i}]volumedetect@t{i}" for i in ask)
        try:
            _rc, said = obsrec._run([ffmpeg, "-hide_banner", "-nostats", *obsrec.media_input(self.path), "-vn", "-filter_complex", graph,
                                     "-f", "null", "-"], timeout=LISTEN_S)
            levels = {int(i): float(db) for i, db in LEVEL_RE.findall(said)}
        except Exception as e:                          # the kind only
            log.info("OBS: Ton der Probe nicht gemessen (%s)", type(e).__name__)
            return False
        return len(levels) == len(ask) and max(levels.values()) < SILENT_DB

    def remove(self) -> bool:
        """The file goes, when it is certain that it is the trial's own. True: there is none any more."""
        from . import obsrec
        if not os.path.lexists(self.path):
            return True
        path = obsrec.obs_file(self.path, inside=self.folder, since=self.a["since"], strict=True)
        try:
            seen = self.seen or (fsops.identity(os.stat(path)) if path else "")
            if (not path or not (self.smooth and self.alone and self.key) or not self.is_new(path) or fsops.identity(os.stat(path)) != seen
                    or os.path.normcase(os.path.basename(path)) in indexed(self.folder)):
                return False
            for left in range(DELETE_TRIES - 1, -1, -1):
                try:
                    fsops.delete_inside(self.folder, path, ident=seen, key=self.key)
                    return True
                except FileNotFoundError:
                    return True
                except PermissionError:
                    if not left:
                        raise
                    time.sleep(DELETE_WAIT_S)
        except (OSError, ValueError) as e:
            log.info("OBS: Probedatei bleibt liegen (%s)", type(e).__name__)
        return False


def _names(folder: str):
    """What lies in ``folder``; None when it cannot be read."""
    try:
        return {os.path.normcase(n) for n in os.listdir(folder)}
    except OSError:
        return None


def indexed(folder: str) -> set:
    """The names of all files that belong to a recording or a clip. OSError when an index cannot be read."""
    from . import recindex
    names = [name for r in recindex.load_index(folder, strict=True) for name, _own in recindex.own_files(r)]
    names += [c.file for c in recindex.load_clips(recindex.clips_dir(folder), strict=True)]
    return {os.path.normcase(os.path.basename(str(n).replace("/", os.sep))) for n in names}
