"""FSC-0099: how OBS is asked to start, look at, pause and end a recording, and to keep the seconds before it (``ObsSource``) – and
what can go wrong with that. The recorder (obsrec) says when and keeps the entry; another source of recordings (ownrec) is asked
the same way. obsrec re-exports every name."""
from __future__ import annotations

import logging
import os

log = logging.getLogger("fogscout")

OUTPUT_SLACK_MS = 2000               # a recording this much shorter than at the last look is another one
ANCHOR_MAX_S = 10.0                  # … a start further off than this is no start delay (start_shift; obsrec.ANCHOR_AFTER_S)


class ObsError(Exception):
    def __init__(self, text="", code=None):
        super().__init__(text)
        self.code = code                         # obs-websocket's request status code (None: not from a request)


# FSC-0099: what can go wrong at a recording's start and end (ObsSource)
class NotThere(ObsError):
    """Nobody there to record: nothing was asked, nothing has changed."""


class Refused(ObsError):
    """It answered no: what was asked for did not happen."""


class AnswerLost(ObsError):
    """It was asked and there was no answer: it may have happened all the same – only another look tells."""


class Later(str):
    """What a stop answers when the recording is over and safe but no file yet: its parts are made one later (Recorder._finish_left).
    ``why``: a kind of obsrec.OWN_CAUSES, or "" when nothing went wrong."""

    def __new__(cls, why=""):
        self = super().__new__(cls, "")
        self.why = why
        return self


BUFFER_OFF_CODE = 604                            # InvalidResourceState: "Replay buffer is not available."


def buffer_missing(e: Exception) -> bool:
    """1.8.32: OBS answers this when its replay buffer is not enabled in the settings (it cannot be started).
    FSC-0060: its code says it; its words count only when it sent none (they are clipped, and name other things too)."""
    code = getattr(e, "code", None)
    return code == BUFFER_OFF_CODE if code is not None else "not available" in str(e).lower()


def start_shift(status: dict, since: float, now: float):
    """1.57.143: seconds the file began before ``since`` (GetRecordStatus ``status`` read at ``now``) – positions taken
    from ``since`` move by this much; None while OBS does not record, is paused, has no frames yet or the start lies
    more than ANCHOR_MAX_S away (not this recording's start delay)."""
    if not isinstance(status, dict) or not status.get("outputActive") or status.get("outputPaused"):
        return None
    try:
        dur = float(status.get("outputDuration") or 0) / 1000.0
    except (TypeError, ValueError):
        return None
    if not dur > 0 or dur != dur:
        return None
    shift = since - (now - dur)
    return round(shift, 3) if abs(shift) <= ANCHOR_MAX_S else None


def _new_in(folder: str | None):
    """FSC-0099: a test for paths: a file right in ``folder`` that is not there now. Of a folder that cannot be read: none is."""
    try:
        base, there = os.path.realpath(folder or ""), {os.path.normcase(n) for n in os.listdir(folder or "")}
    except OSError:
        return lambda path: False
    return lambda path: (os.path.normcase(os.path.basename(path)) not in there
                         and os.path.normcase(os.path.realpath(os.path.dirname(path))) == os.path.normcase(base))


def _seen(path: str):
    """Size and time of the last write of a file, None = there is none."""
    try:
        st = os.stat(path)
        return st.st_size, st.st_mtime_ns
    except (OSError, ValueError):
        return None


class _Growing:
    """Is a new video in ``folder`` still being written? A long buffer takes OBS seconds, and it names the file only when that is done.
    Only looked at: which file it is stays what OBS says."""

    def __init__(self, folder: str | None, kinds: tuple, asked: float):
        self.folder, self.kinds, self.sizes, self.at = folder or "", kinds, {}, None
        self.there, self.writing = self._names() or set(), set()
        for name in self.there:                       # one that OBS is still writing, or has just written, is of somebody else's wish
            try:
                if name.lower().endswith(kinds) and asked - os.stat(os.path.join(self.folder, name)).st_mtime < FRESH_S:
                    self.writing.add(os.path.normcase(name))
            except OSError:
                pass

    def others(self, path: str) -> bool:
        """Was the video ``path`` of this folder being written when ours was asked for?"""
        return os.path.normcase(os.path.basename(path)) in self.writing and \
            os.path.normcase(os.path.abspath(os.path.dirname(path))) == os.path.normcase(os.path.abspath(self.folder))

    def _names(self):
        try:
            return set(os.listdir(self.folder)) if self.folder else None
        except OSError:
            return None

    def look(self, now: float):
        for name in (self._names() or set()) - self.there:
            if name.lower().endswith(self.kinds):
                try:
                    size = os.stat(os.path.join(self.folder, name)).st_size
                except OSError:
                    continue
                if size != self.sizes.get(name):
                    self.sizes[name], self.at = size, now

    def still(self, now: float, seconds: float) -> bool:
        return self.at is not None and now - self.at <= seconds


FRESH_S = 10.0                        # a video changed so short a time ago may still be being written (_Growing.others)
BUFFER, PAUSE = "buffer", "pause"     # FSC-0099: what a source may be able to do (ObsSource.can)


class ObsSource:
    """FSC-0099: how a recording is started, looked at, paused and ended, and the seconds before it kept – the recorder says when and
    keeps the entry of it (``a``: "since", "seen_ms", "gone"). What goes wrong is one of three: NotThere, Refused, AnswerLost.
    ``connect()`` opens a connection to OBS. ``can``: what not every source can; the recorder asks for nothing that is not in it."""
    can = frozenset({BUFFER, PAUSE})
    name = "obs"                          # … or "own": whose words the recording is spoken of with (``by_itself``)
    rec = None                            # the module obsrec, set there: its ObsClient (the only way to OBS), clock and times are looked up
    #                                       in it at each use – to import it here would be a circle

    def __init__(self, connect, over=lambda _waited: False):
        self._connect, self._over = connect, over          # ``over(seconds)``: something else may not wait any longer for this

    def open(self):
        """The connection for one start or one stop; whoever asked for it closes it."""
        try:
            return self._connect()
        except ObsError as e:
            raise NotThere(str(e), e.code) from e

    @staticmethod
    def _ask(c, kind: str, data: dict | None = None) -> dict:
        try:
            return c.request(kind, data)
        except ObsError as e:
            raise (AnswerLost if e.code is None else Refused)(str(e), e.code) from e

    @staticmethod
    def stay_open(c):
        """``c`` is opened again when it was closed meanwhile (FSC-0021: the look at the tracks took too long)."""
        if c.closed:
            try:
                c.connect()
            except ObsError as e:
                raise NotThere(str(e), e.code) from e

    def ready(self, c, folder: str) -> bool:
        """The next recording goes into ``folder``. False: one runs already, not ours – nothing may be started."""
        if self._ask(c, "GetRecordStatus").get("outputActive"):
            return False
        try:
            self._ask(c, "SetRecordDirectory", {"recordDirectory": folder})      # obs-websocket 5.3+ (OBS 30)
        except ObsError:
            log.info("OBS: Aufnahmeordner nicht setzbar – OBS nimmt in seinen eigenen Ordner auf")
        return True

    def start(self, c):
        """StartRecord. 1.57.174 (audit): when the answer got lost (connection closed), OBS may record all the same –
        nobody would have stopped it. Asked again: it did not record a moment ago, so what runs now is ours."""
        try:
            self._ask(c, "StartRecord")
        except AnswerLost:                              # not when it was refused (the user began one just now) – not ours
            try:
                again = self.open()
                try:
                    if not self._ask(again, "GetRecordStatus").get("outputActive"):
                        raise ObsError("OBS records nothing")
                finally:
                    again.close()
            except ObsError:
                pass
            else:
                return
            raise

    @staticmethod
    def note(a, status):
        """1.57.174 (audit): what GetRecordStatus says about the running recording ``a`` – its length so far, or that
        it is over (stopped in OBS, OBS restarted). ``foreign`` compares."""
        if a is None or not isinstance(status, dict) or "outputActive" not in status:
            return
        if not status.get("outputActive"):
            a["gone"] = True
            return
        dur = status.get("outputDuration")
        if isinstance(dur, (int, float)) and not isinstance(dur, bool):
            if dur + OUTPUT_SLACK_MS < a.get("seen_ms", 0):
                a["gone"] = True
            else:
                a["seen_ms"] = max(dur, a.get("seen_ms", 0))

    def foreign(self, c, a, unseen=False) -> bool:
        """OBS records – but no longer what we started: that one is over, or this one is shorter than ours was.
        ``unseen``: also when ours was never looked at – then its age since the start counts; a trial (``a`` says it) is asked for its age every time (``_younger``)."""
        if a.get("unseen"):
            return self._younger(c, a)
        if not (a.get("gone") or a.get("seen_ms") or unseen):
            return False                                # never looked at in between: as before
        status = self._ask(c, "GetRecordStatus")
        dur = status.get("outputDuration")
        if not a.get("seen_ms") and isinstance(dur, (int, float)) and a.get("since") \
                and 0 < dur + OUTPUT_SLACK_MS < self.rec.rec_elapsed(a) * 1000:
            a["gone"] = True
        self.note(a, status)
        return bool(a.get("gone") and status.get("outputActive"))

    def _younger(self, c, a) -> bool:
        """``foreign`` of a trial: whether what runs began clearly after it (``since``: OBS had answered its start). Told by the moment OBS
        is asked, so that a slow answer makes nothing younger; and what looks so is asked for once more – taken for the user's, ours is
        never stopped again. No length yet: it is just beginning, and says nothing."""
        for _look in range(2):
            asked = self.rec.time.time()
            status = self._ask(c, "GetRecordStatus")
            dur = status.get("outputDuration")
            if not (status.get("outputActive") and isinstance(dur, (int, float)) and dur > 0
                    and asked - dur / 1000 > a["since"] + OUTPUT_SLACK_MS / 1000):
                break
        else:
            a["gone"] = True
        if status.get("outputActive"):
            a["ran"] = True
        self.note(a, status)
        return bool(a.get("gone") and status.get("outputActive"))

    def look(self, c, a):
        """How the running recording ``a`` is, into its entry (``note``)."""
        self.note(a, self._ask(c, "GetRecordStatus"))

    def began(self, c, a, since: float):
        """How many seconds before ``since`` the file of ``a`` began (start_shift); None while that cannot be told."""
        t0 = self.rec.time.time()
        status = self._ask(c, "GetRecordStatus")
        self.note(a, status)
        return start_shift(status, since, (t0 + self.rec.time.time()) / 2)

    def pause(self, c, a, on: bool) -> bool:
        """``a`` is paused, or goes on. False: what OBS records now is not ours (1.57.174), nothing was done."""
        if self.foreign(c, a, unseen=True):
            return False
        try:
            self._ask(c, "PauseRecord" if on else "ResumeRecord")
        except ObsError as e:
            # OBS refuses a pause of a paused output (and the other way round): take its word for the state
            if bool(self._ask(c, "GetRecordStatus").get("outputPaused")) != bool(on):
                raise e
        return True

    # ---- the seconds before a recording: OBS's replay buffer
    def buffer(self, c):
        """True/False = the replay buffer runs or not; None = not enabled in OBS's settings (1.8.32)."""
        try:
            return bool(self._ask(c, "GetReplayBufferStatus").get("outputActive"))
        except ObsError as e:
            if buffer_missing(e):
                return None
            raise

    def start_buffer(self, c):
        self._ask(c, "StartReplayBuffer")

    def stop_buffer(self, c):
        self._ask(c, "StopReplayBuffer")

    def tracks(self, c):
        """Which audio tracks the recording that starts or has just ended has – as saved_tracks."""
        return None

    def saved_tracks(self, c):
        """Which audio tracks what save_buffer saved last has: a Named from a source that names them, an empty one when it does not
        know. None: it does not say – OBS; the recorder finds out, as for a round (_written_tracks, _reaches)."""
        return None

    def save_buffer(self, c, folder: str | None = None, hurry: bool = False) -> str:
        """SaveReplayBuffer and the path of *this* replay. OBS writes the buffer asynchronously: a fixed 0.3-s wait
        (1.4–1.5.3) often still got the previous replay's path or none – the new file then stayed behind under
        OBS's own name "Replay_…" (user's report). Now: the path before, save, then poll until the path changes
        and the file exists (or the ReplayBufferSaved event names it), at most REPLAY_WAIT s. Test round 2.0: a buffer of 450 MB took
        4.4 s, the clip was lost and the file stayed – while it still grows the wait goes on, up to REPLAY_LONG s; ``hurry``: a
        recording waits for it, so no longer than REPLAY_START s.
        FSC-0099: when OBS does not say what the path was, only a file in ``folder`` counts that was not there before."""
        rec, is_new = self.rec, bool
        try:
            before = self._ask(c, "GetLastReplayBufferReplay").get("savedReplayPath", "") or ""
        except ObsError:
            before, is_new = "", _new_in(folder)
        asked, early = rec.time.time(), list(c.events)                # what was said until now is of another one
        grows, was = _Growing(folder, rec.VIDEO_EXTS, asked), _seen(before)    # OBS may be set to write over the last one
        self._ask(c, "SaveReplayBuffer")
        begun, path = rec.time.monotonic(), ""
        most = max(rec.REPLAY_WAIT, rec.REPLAY_START if hurry else rec.REPLAY_LONG)
        while ((gone := rec.time.monotonic() - begun) < rec.REPLAY_WAIT or gone < most and grows.still(gone, rec.REPLAY_GROWS)) \
                and not self._over(gone):
            rec.time.sleep(rec.REPLAY_POLL)
            grows.look(rec.time.monotonic() - begun)
            saved = [e for e in c.events if e.get("eventType") == "ReplayBufferSaved" and not any(e is x for x in early)]
            if saved:
                told = (saved[-1].get("eventData") or {}).get("savedReplayPath", "")
                path = told if told and is_new(told) and (_seen(told) != was if told == before else not grows.others(told)) else path
            cur = self._ask(c, "GetLastReplayBufferReplay").get("savedReplayPath", "") or ""
            if cur and cur != before and is_new(cur) and not grows.others(cur):
                path = cur
            if path and os.path.exists(path):
                return rec.obs_file(path, since=asked)
        path = rec.obs_file(path, since=asked)
        if path:
            log.info("OBS: Vorlauf %s noch nicht geschrieben – wird am Rundenende gesucht", path)
        else:
            log.info("OBS: Vorlauf nicht gefunden (Pfad unverändert: %s)", before or "–")
        return path

    def stop(self, c, a):
        """OBS stops our recording ``a``: the file it names ("" when it had ended already), None when what OBS records now is not
        ours. Both threads that may stop it do it this way, with _air_lock held."""
        if self.foreign(c, a):
            return None
        if a.get("unseen") and a.get("gone"):
            return ""                                  # a trial that had ended: what begins this very moment is not stopped for it
        try:
            return self._ask(c, "StopRecord").get("outputPath", "")
        except ObsError:
            if self._ask(c, "GetRecordStatus").get("outputActive"):
                raise
            return ""                                  # stopped without us: nothing of ours left to stop

    def stop_beside(self, a, seconds: float):
        """``stop`` from another thread than the recorder's, over a connection of its own to where ``a`` was started, and all of it
        within ``seconds``."""
        c = self.rec.ObsClient(a["port"], a["password"], min(self.rec.TIMEOUT, seconds))
        try:
            c.limit(seconds)
            try:
                c.connect()
            except ObsError as e:
                raise NotThere(str(e), e.code) from e
            return self.stop(c, a)
        finally:
            c.close()
