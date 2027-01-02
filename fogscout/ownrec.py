"""FSC-0099: Fog Scout's side of its own recording (ownproc): starts the process, says when, knows how it is, makes one file of
what it leaves. ``OwnSource`` is asked like obsrec.ObsSource and answers with its errors – never AnswerLost: a process that
does not answer is ended. It records only when the user has chosen it (config: rec_source).

The recording is a process of its own so that a graphics driver that crashes or hangs never takes Fog Scout with it. What it has
written stays readable however it ends, ``join`` makes a recording of it, at the next start of Fog Scout too (``left``).

The seconds before a recording, and those of the F8 clip, come out of a recording that nobody asked for by hand and that is thrown away: a "leg".
A new one begins every LEG_S, the one before goes once the new one is as long as wanted; while a real recording is long enough,
none runs. What is wanted of it is cut out of the growing files (owncut)."""
from __future__ import annotations

import ctypes
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time

from . import filekey, fsops, obsrec, owncut, ownproc, recindex
from .i18n import _
from .launch import elevated
from .obsrec import BUFFER, MIX, PAUSE, TRACK_TITLE, Later, Named, NotThere, Refused
from .paths import frozen

log = logging.getLogger(__name__)

STUCK_S = 10.0                          # not a word for so long: it hangs, and is said to
READY_S = 60.0                          # the preparation gets this long, then the process is ended and tried once more
READY_TRIES = 2
START_S = 10.0                          # from "start" to the first picture (ownproc gives up after FIRST_PICTURE_S)
STOP_S = 20.0                           # from "stop" to closed files (a sound track that hangs costs STUCK_S)
EXIT_S = 5.0                            # after its last word
PAUSE_S = 5.0                           # … from "pause" to its answer
LEG_S = 600.0                           # a leg is followed by the next one after this
LEG_AGAIN_S = 10.0                      # … or, when it ended by itself, not sooner than this after it began
LEG_FAILS = 3                           # … so many in a row that broke off within LEG_GOOD_S: no more are tried
LEG_GOOD_S = 60.0
LEG_END_S = 2.0                         # what is thrown away is not waited for longer
CATCH_UP_S = 3.0                        # what was just seen is in the file within this
BEFORE_S = 60.0                         # the seconds kept, unless the source is told otherwise
WIDEST = 4096                           # H.264 on the graphics cards of today ends here
BEFORE = " (Vorlauf)"                   # in the name of every file that is only kept for the seconds before
PREPARING, READY, RUNNING, OVER = "preparing", "ready", "running", "over"


def command() -> list:
    """Fog Scout itself in the role of the recording: the .exe, or this Python without site-packages (nothing of them is needed)
    and not the one of the .venv, which only starts the real one – ending it would leave that one behind."""
    if frozen():
        return [sys.executable, "--own-recording"]
    return [getattr(sys, "_base_executable", None) or sys.executable, "-E", "-S", "-m", "fogscout", "--own-recording"]


class Process:
    """One recording process and what it said last. Every method may be called from any thread."""

    def __init__(self, args: list, order: dict):
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.base = order["base"]
        self.state, self.why = PREPARING, ""       # why: what ended it (ownproc), "crashed", "killed"
        self.trouble = ""                           # the kind of its error
        self.numbers: dict = {}
        self.about: dict = {}                       # width, height, fps, encoder
        self.sounds: dict = {}                      # track -> (whether it hears something, what Windows said when not)
        self.tracks = Named(ownproc.chosen(order))
        self.microphone = str(order.get("mic_id") or "")       # which one it listens to, "" = Windows' default
        self.unwanted = False                       # it is thrown away (throw_away): nothing is taken from it any more
        self.zero = 0.0                             # when the first picture was (time.monotonic), later by every pause
        self.began = False                          # it has said "running" once: there is a recording, whatever comes after
        self.finished = False                       # it closed its files itself
        self.whole = False
        self._changed = threading.Condition()
        self._heard = time.monotonic()
        self._sending = threading.Lock()
        self._process = subprocess.Popen([*args], cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.DEVNULL, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        threading.Thread(target=self._listen, name="own-recording", daemon=True).start()
        self.tell(order)

    def tell(self, what: dict):
        with self._sending:
            try:
                self._process.stdin.write(json.dumps(what).encode() + b"\n")
                self._process.stdin.flush()
            except (OSError, ValueError):
                pass                                # it is gone: _listen says so

    def _listen(self):
        for line in self._process.stdout:
            try:
                said = json.loads(line)
                state = said.pop("state")
            except (ValueError, KeyError, AttributeError):
                continue
            with self._changed:
                self._heard = time.monotonic()
                self._note(state, said)
                self._changed.notify_all()
        self._process.stdout.close()
        try:
            self._process.wait(EXIT_S)              # it said everything; a driver may still hang at the exit
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait()
        with self._sending:
            try:
                self._process.stdin.close()
            except OSError:
                pass
        with self._changed:
            self.state, self.why = OVER, self.why or "crashed"
            self._changed.notify_all()
        log.info("Eigene Aufnahme: zu Ende (%s)", self.why)

    def _note(self, state: str, said: dict):
        if state == "ready":
            self.state, self.about = READY, {**said, "encoder": encoder_words(str(said.get("encoder") or ""))}
        elif state == "running":
            zero = self._heard - float(said.get("seconds") or 0.0)
            # the message that took least time tells best; after a pause anew
            self.zero = zero if not self.began or self.numbers.get("paused") or said.get("paused") else min(self.zero, zero)
            self.state, self.began, self.numbers = RUNNING, True, said
        elif state == "error":
            self.trouble = str(said.get("kind"))
            log.info("Eigene Aufnahme: Fehler %s (%s)", self.trouble, said.get("detail"))
        elif state == "sound":
            self.sounds[said.get("track")] = bool(said.get("on")), str(said.get("code") or "")
            log.info("Eigene Aufnahme: Ton %s %s %s", said.get("track"), "an" if said.get("on") else "aus", said.get("code"))
        elif state == "finished":
            self.why, self.whole = str(said.pop("why", "")), bool(said.pop("whole", False))
            self.finished, self.numbers = True, said

    def wait(self, reached, seconds: float) -> bool:
        """Until ``reached()`` – False when that did not come true in time."""
        with self._changed:
            return self._changed.wait_for(reached, seconds)

    def over(self) -> bool:
        return self.state == OVER

    def seconds(self) -> float:
        """How long the recording is by what it said last."""
        return float(self.numbers.get("seconds") or 0.0)

    def place(self, moment: float) -> float:
        """The second of the recording that belongs to ``moment`` (time.monotonic)."""
        return self.seconds() if self.numbers.get("paused") or self.over() else moment - self.zero

    def stuck(self) -> bool:
        """It has not said a word for STUCK_S while it should (prepared and not begun, it has nothing to say)."""
        return self.state in (PREPARING, RUNNING) and self.silent() > STUCK_S

    def silent(self) -> float:
        return time.monotonic() - self._heard

    def kill(self):
        with self._changed:
            self.why = self.why or "killed"
        self._process.kill()
        self.wait(self.over, EXIT_S)

    def mute(self, wanted):
        """Of its tracks only the ``wanted`` ones are heard from now on."""
        for track in self.tracks:
            if track not in wanted:
                self.tell({"do": "mute", "track": track})

    def pick(self, microphone: str):
        """Another microphone from now on, "" = Windows' default."""
        if microphone != self.microphone:
            self.microphone = microphone
            self.tell({"do": "microphone", "id": microphone})

    def throw_away(self):
        """It ends now and its files go – beside whatever the recorder's thread is at, that may take minutes (join)."""
        self.unwanted = True
        self.mute(())                               # counts at once, the stop only when it gets there: it may just be about to begin
        self.tell({"do": "stop"})

        def clear():
            if not self.wait(self.over, LEG_END_S):
                self.kill()
            for path in parts(self.base):
                _delete(path)
        threading.Thread(target=clear, name="own-recording-off", daemon=True).start()

    def let_go(self, seconds: float):
        """It is told to end and gets ``seconds`` for it, then it is ended."""
        self.tell({"do": "stop"})
        if not self.wait(self.over, seconds):
            self.kill()


class Connection:
    """For one start or one stop, like OBS's: whoever asked for it closes it. What was prepared and not begun ends with it."""

    def __init__(self, source: OwnSource, window):
        self._source, self.window, self.width = source, window.hwnd if window else 0, getattr(window, "width", 0)
        self.closed = False

    def close(self):
        self.closed = True
        self._source.drop_unused()


class OwnSource:
    """``find()``: the game's window (capture.find_game_window) or None – the only one that is ever recorded. ``discord`` and
    ``microphone``: their tracks, off unless the user wants them; Discord is never in the PC's own track (``pc``). ``game``: its sound alone
    instead of the PC's, ``background``: all the rest of it beside that (ownproc.chosen). Without any of them only the picture is recorded. ``folder()``: where recordings go, or None – without it the seconds before a recording cannot be kept;
    ``seconds()``: how many of them. Asked by the recorder's thread; ``stop_beside`` and ``wish`` may come from another one. The words of what goes wrong are kinds
    (obsrec.OWN_CAUSES)."""
    name = "own"
    late = True                                     # a stop while the program ends: only ``stop_beside``, there is no time to join

    def __init__(self, find, discord: bool = False, microphone: bool = False, args: list | None = None, folder=None, seconds=None,
                 pc: bool = True, game: bool = False, background: bool = False):
        self._find, self._tracks, self._args = find, {"pc": pc, "dbd": game, "other": background, "discord": discord, "mic": microphone}, args
        self._microphone = ""                       # which one (ownproc.microphones), "" = Windows' default
        self._allowed = True                        # the seconds before may be kept (wish)
        self._folder, self._seconds = folder, seconds or (lambda: BEFORE_S)
        self.can = frozenset({PAUSE} | ({BUFFER} if folder else set()))
        self._running: Process | None = None        # the recording
        self._written = self._saved = Named()       # the tracks of the file that ``stop``, ``save_buffer`` made last
        self._before = None                         # (leg, base) of what ``save_buffer`` promised and ``start`` cuts out
        self._legs: list = []                       # the oldest first
        self._keep = False                          # the seconds before are wanted
        self._fails, self._again = 0, 0.0
        self.gave_up = ""                           # why they are not kept any more though they are wanted
        self._note: tuple | None = None             # (its path, what it says)
        self._end_by: float | None = None           # the program was quit (end_by)

    # ---- what the user wants
    def wish(self, tracks, keep: bool, microphone: str = ""):
        """From any thread, and at once whatever the recorder's thread is at: ``tracks`` (names) are recorded from the next recording
        on – what is not among them is not heard from now on, in the running one either –, and ``keep``: whether the seconds before one
        may be kept. Those that have another sound than wanted, or are not wanted, are thrown away; new ones begin with ``buffer``.
        ``microphone``: another one is listened to at once."""
        was, self._microphone = self._chosen(), microphone
        self._tracks, self._allowed = {t: t in tracks for t in ownproc.TRACKS}, bool(keep)       # before the look at what runs: _begun
        if self._chosen() != was:
            self._again = 0.0
        for p in list(self._legs):
            self._begun(p, True)
        if p := self._running:
            self._begun(p, False)

    def _chosen(self) -> tuple:
        return ownproc.chosen(self._tracks)

    def _begun(self, p: Process, leg: bool):
        """What was asked for before ``wish`` said something else – looked at by both, whoever comes second."""
        p.pick(self._microphone)
        if not leg:
            p.mute(self._chosen())
        elif not p.unwanted and not (self._allowed and p.tracks == self._chosen()):
            p.throw_away()

    # ---- one recording
    def open(self) -> Connection:
        """NotThere: nothing is recorded, nothing could be, and nothing is left to clear away."""
        p, window = self._running, self._find()
        if (p is None or p.over() and not p.began) and not self._legs:
            if elevated():
                raise NotThere("admin")
            if not window:
                raise NotThere("window")
        return Connection(self, window)

    @staticmethod
    def stay_open(c: Connection):
        if c.closed:                                # what was prepared is gone with it
            raise NotThere("crashed")

    def ready(self, c: Connection, folder: str) -> bool:
        """Everything is prepared, the encoder too: ``start`` begins at once. False: one runs already. Never as administrator: the
        process would inherit the rights, and a recording needs none."""
        if elevated():
            raise NotThere("admin")
        if self._running and not self._running.over():
            return False
        if not c.window:
            raise NotThere("window")
        self._note = None
        order = {"window": c.window, "base": free_base(folder), "mic_id": self._microphone, **self._tracks}
        for _try in range(READY_TRIES):
            self._running = p = self._process(order)
            self._begun(p, False)
            p.wait(lambda: p.state != PREPARING, READY_S)
            if p.state == READY:
                return True
            hung = not p.over()
            if hung:
                p.kill()
            self._discard(p)
            if not hung:                            # it said why, or crashed: once more would not help
                break
        raise NotThere(self._kind(p, c.width))

    def _process(self, order: dict) -> Process:
        try:
            return Process(self._args or command(), order)
        except OSError as e:
            log.info("Eigene Aufnahme: nicht gestartet (%s)", type(e).__name__)
            raise NotThere("crashed") from e

    @staticmethod
    def _kind(p: Process, width: int = 0) -> str:
        return "wide" if p.trouble == "encoder" and width > WIDEST else p.trouble or p.why

    def start(self, c: Connection):
        """Begins; returns with the first picture in the file. Refused: it did not – and when that is not certain (it crashed, it
        had to be ended) what there is of it stays for ``join``."""
        p = self._running
        before, self._before = self._before, None
        if p is None or p.over():
            raise NotThere(p.trouble or p.why if p else "crashed")
        p.tell({"do": "start"})
        p.wait(lambda: p.began or p.over() or p.trouble, START_S)
        if not p.began and not p.over():
            p.let_go(STOP_S if p.trouble else 0)
        if p.began:                                 # also when it is over again: ``stop`` has its file
            if before and not before[0].unwanted and all(before[0].about.get(k) == p.about.get(k) for k in ("width", "height")):      # else no one file of both
                try:
                    self._cut(*before, until=p.zero)      # they end where this one begins
                except Refused:
                    pass                            # said in the log: the recording has no seconds before it
            return
        if p.finished:
            self._discard(p)
        raise Refused(p.trouble or p.why)

    def status(self) -> dict:
        """"state" (PREPARING … OVER; "" without one), "stuck", "why", "trouble", ownproc's numbers, "encoder", "width", "height" and
        "fps" – of the recording, else of the seconds kept before one. "buffer_s": how many of those there are."""
        p = self._running or next(reversed(self._kept()), None)
        kept = {"buffer_s": int(min(self._seconds(), max((q.place(time.monotonic()) for q in self._chain()), default=0.0)))} if self._keep and self._allowed else {}
        if p is None:
            return {"state": "", **kept}
        return {**p.about, **p.numbers, "state": p.state, "stuck": p.stuck(), "why": p.why, "trouble": p.trouble, **kept}

    @staticmethod
    def note(a, status: dict):
        """What ``status`` says about the running recording ``a``."""
        if a is not None:
            a["gone"] = status.get("state") in ("", OVER) or bool(status.get("stuck"))

    @staticmethod
    def foreign(c: Connection, a, unseen: bool = False) -> bool:
        """Nobody but Fog Scout ends or begins these recordings."""
        return False

    def look(self, c: Connection, a):
        self.note(a, self.status() if self._running else {"state": ""})

    def began(self, c: Connection, a, since: float):
        """How many seconds before ``since`` the first picture was."""
        p = self._running
        self.look(c, a)
        if p is None or not p.began or p.over():
            return None
        return round(since - (time.time() - (time.monotonic() - p.zero)), 3)

    def pause(self, c: Connection, a, on: bool) -> bool:
        """It is paused, or goes on. Refused: it did not answer; then it does what it did before."""
        p = self._running
        if p is None or p.over():
            raise Refused(p.trouble or p.why if p else "crashed")
        p.tell({"do": "pause" if on else "resume"})
        if not p.wait(lambda: bool(p.numbers.get("paused")) == on or p.over(), PAUSE_S) or p.over():
            p.tell({"do": "resume" if on else "pause"})
            raise Refused("pause")
        return True

    def tracks(self, c: Connection | None) -> Named:
        """The tracks of the recording that starts, or – after ``stop`` – of its file."""
        return self._running.tracks if self._running else self._written

    def end_by(self, when: float):
        """The program was quit (from another thread, whatever this one is at): what ``stop`` joins is broken off at ``when`` (monotonic)
        – no ffmpeg goes on without us. Its parts stay, as with ``stop_beside``."""
        self._end_by = when

    def _ends(self) -> bool:
        return self._end_by is not None and time.monotonic() > self._end_by

    def stop(self, c: Connection | None = None, a=None) -> str:
        """Ends the recording, also one that ended by itself, and returns its file; "" when there is none. Later: it could not be
        made one file now, its parts stay."""
        p = self._running
        if p is None:
            return ""
        if not p.over():
            p.let_go(STOP_S)
        self._running, self._written = None, with_mix(sounding(p.base))
        if self._keep and not self._kept():         # the seconds before go on while this is made one file
            try:
                self._new_leg()
            except NotThere:
                pass                                # buffer() tries again
        self._jot_pictures(p)
        try:
            told: list = []
            path = join(p.base, p.numbers.get("pictures") if p.whole else None, stop=self._ends, told=told)
            self._written = Named(told)
            return path
        except Refused as e:
            return Later("" if self._ends() else str(e))

    def stop_beside(self, a, seconds: float) -> str:
        """The program ends: the recording is over within ``seconds``, its files are joined at the next start (``join``)."""
        p = self._running
        if p and not p.over():
            p.let_go(max(0.0, seconds - 1.0))
        if p:
            self._jot_pictures(p)
        return Later()

    def drop_unused(self):
        p = self._running
        self._before = None
        if p and p.state == READY:
            p.let_go(STOP_S)
            self._discard(p)
            self._running = None

    @staticmethod
    def _discard(p: Process):
        """What a recording that never began left behind: files without a picture."""
        for path in [] if p.began else parts(p.base):
            _delete(path)

    def hints(self) -> list:
        """What the user should know about what is recorded now though it runs: kinds of obsrec.OWN_CAUSES."""
        p = self._running or next(reversed(self._kept()), None)
        out = []
        for track, (on, code) in list(p.sounds.items()) if p and p.began and not p.over() else ():
            if not on and code != ownproc.MUTED:    # that one is silent because the user wants it so
                out.append("two discords" if code == ownproc.TWO_DISCORDS and track == "pc" else f"no {track}")
        return out

    # ---- the note beside the parts: what a crash of Fog Scout would leave nobody to know
    def jot(self, what: dict):
        """``what`` is known of the recording, for ``finish_left``; written when it is something new."""
        if self._running is None:
            return
        path = ownproc.part_path(self._running.base, NOTE)
        if self._note != (path, what):
            fsops.write_atomic(path, json.dumps(what, ensure_ascii=False).encode())
            self._note = path, dict(what)

    def _jot_pictures(self, p: Process):
        """How many pictures the closed file has goes into the note: ``finish_left`` asks for no fewer than ``stop`` did."""
        path = ownproc.part_path(p.base, NOTE)
        if p.whole and p.numbers.get("pictures") and self._note and self._note[0] == path:
            what = {**self._note[1], "pictures": p.numbers["pictures"]}
            try:
                fsops.write_atomic(path, json.dumps(what, ensure_ascii=False).encode())
                self._note = path, what
            except OSError as e:
                log.info("Eigene Aufnahme: Zettel nicht geschrieben (%s)", type(e).__name__)

    def forget(self):
        """The recording is in the index: its note goes."""
        note, self._note = self._note, None
        if note:
            _delete(note[0])

    # ---- the seconds before
    def _kept(self) -> list:
        return [p for p in self._legs if not p.unwanted]

    def _chain(self) -> list:
        """What reaches back from now on, the longest first."""
        p = self._running
        return [q for q in (*self._kept(), *([p] if p else [])) if q.began and not q.over()]

    def buffer(self, c: Connection | None = None) -> bool | None:
        """The seconds before run along; None: they are not to (wish), and that is no fault. Looks after them: called every half minute at least (Recorder._recheck)."""
        self._drop([p for p in self._legs if p.unwanted])
        for p in [p for p in self._legs if p.over() or p.silent() > (STUCK_S if p.began else READY_S)]:
            if p.trouble or p.why not in ("window", "size", "stop"):      # those are no fault of the recording
                good = p.seconds() >= LEG_GOOD_S
                self._fails = 1 if good else self._fails + 1
                if self._fails >= LEG_FAILS:
                    self._keep, self.gave_up = False, self._kind(p, getattr(self._find(), "width", 0)) or "killed"
            self._drop([p])
        p = self._running
        recording = p is not None and p.began and not p.over()
        if recording and p.numbers.get("paused") and self._legs:
            recording = False                       # it stands still: the legs go on, and none grows without end meanwhile
        newest = p if recording else self._legs[-1] if self._legs else None
        if newest and newest.seconds() >= self._seconds():
            self._drop([leg for leg in self._legs if leg is not newest])
        if not self._keep or not self._allowed:
            self._drop(list(self._legs))
        elif not recording and (newest is None or newest.seconds() >= LEG_S) and time.monotonic() >= self._again:
            self._new_leg()
        if self._allowed:
            return self._keep
        return self._keep and bool(self._chain()) or None

    def _new_leg(self):
        self._again = time.monotonic() + LEG_AGAIN_S
        window, folder = self._find(), self._folder()
        if not self._allowed or not window or not folder or not room(folder, obsrec.MIN_FREE):
            return
        p = self._process({"window": window.hwnd, "base": free_base(folder, BEFORE), "mic_id": self._microphone, **self._tracks})
        p.tell({"do": "start"})                     # as soon as it can
        self._legs.append(p)
        self._begun(p, True)

    def start_buffer(self, c: Connection | None = None):
        if elevated():
            raise NotThere("admin")
        self._keep, self._fails, self._again, self.gave_up = True, 0, 0.0, ""
        self.buffer(c)

    def stop_buffer(self, c: Connection | None = None):
        self._keep = False
        self._drop(list(self._legs))

    def _drop(self, legs: list):
        """They end and their files go."""
        for p in legs:
            p.tell({"do": "stop"})
        for p in legs:
            if not p.wait(p.over, LEG_END_S):
                p.kill()
            self._legs.remove(p)
            for path in parts(p.base):
                _delete(path)

    def saved_tracks(self, c: Connection | None = None) -> Named:
        """The tracks of what ``save_buffer`` saved last."""
        return self._saved

    def save_buffer(self, c: Connection | None = None, folder: str | None = None, hurry: bool = False) -> str:
        """The last seconds as a file in ``folder``; "" when there are none. With a recording prepared the file is made by ``start``:
        they end with its first picture."""
        self._saved = Named()
        chain = self._chain()
        if not chain:
            return ""
        p = chain[0]
        base = free_base(folder or os.path.dirname(p.base), BEFORE)
        if self._running and self._running.state == READY:
            self._before, self._saved = (p, base), with_mix(self._heard(p))
            return base + ".mkv"
        return self._cut(p, base)

    def _heard(self, p: Process) -> Named:
        """The tracks of ``p`` that may still be taken: one that was switched off meanwhile is not, what it had heard before neither."""
        return Named(t for t in p.tracks if t in self._chosen())

    def _cut(self, p: Process, base: str, until: float | None = None) -> str:
        """The seconds of ``p`` up to ``until`` (time.monotonic; None: now) become the file ``base``.mkv."""
        now = time.monotonic()
        end, asked = p.place(until if until is not None else now), now
        try:
            film = owncut.Film(ownproc.part_path(p.base, ownproc.PICTURE))
            while film.seconds < end and not p.over() and time.monotonic() - asked < CATCH_UP_S:
                time.sleep(0.05)
                film.grow()
            pictures, begin = film.write(ownproc.part_path(base, ownproc.PICTURE), max(0.0, end - self._seconds()), end)
            for track in self._heard(p) if pictures else ():
                owncut.write_sound(ownproc.part_path(p.base, track), ownproc.part_path(base, track), begin, end)
            told: list = []
            path = join(base, pictures, told=told) if pictures else ""
            self._saved = Named(told)
            return path
        except (OSError, ValueError) as e:
            log.info("Eigene Aufnahme: die letzten Sekunden nicht gespeichert (%s)", type(e).__name__)
            raise Refused("buffer") from e
        finally:
            for path in parts(base):                # copies, all of them
                _delete(path)


def encoder_words(name: str) -> str:
    """The graphics driver's name for its encoder in the words the recording card uses for OBS's (obsrec.encoder_label)."""
    for maker, words in (("nvidia", "NVENC H.264"), ("amd", "AMD AMF H.264"), ("intel", "Quick Sync H.264")):
        if maker in name.lower():
            return words
    return name[:40]


# ------------------------------------------------------------------ one file of all of it
NOTE = "note"
READ = re.compile(rb"Input stream #(\d+):\d+ \(\w+\): (\d+) packets read")
WRITTEN = re.compile(rb"Output stream #0:(\d+) \(\w+\): (?:\d+ frames encoded \([^)]*\); )?(\d+) packets muxed")


_given: set = set()                     # every name given: its files come only when the process has begun


def free_base(folder: str, kind: str = "") -> str:
    """Where the next recording goes, without its ending: nothing there has that name yet – Windows would write over it –, and it was
    given to nobody else."""
    named = base = os.path.join(os.path.abspath(folder), time.strftime("%Y-%m-%d %H-%M-%S") + kind)
    n = 2
    while base in _given or parts(base) or any(os.path.lexists(p) for p in (base + ".mkv", ownproc.part_path(base, NOTE))):
        base, n = f"{named} ({n})", n + 1
    _given.add(base)
    return base


def room(folder: str, needed: int) -> bool:
    try:
        return shutil.disk_usage(folder).free >= needed
    except OSError:
        return False


def with_mix(tracks) -> Named:
    """The tracks of a file of ``tracks``: several have their mix before them."""
    return Named((MIX, *tracks) if len(tracks) > 1 else tracks)


def sounding(base: str) -> Named:
    """The sound tracks there are of ``base``, in their order."""
    return Named(t for t in ownproc.TRACKS if (path := ownproc.part_path(base, t)) in parts(base) and os.path.getsize(path))


def parts(base: str) -> list:
    """The files of the recording ``base``, the picture first."""
    paths = [ownproc.part_path(base, name) for name in (ownproc.PICTURE, *ownproc.TRACKS)]
    return [p for p in paths if os.path.isfile(p)]


def _delete(path: str):
    try:
        fsops.delete_inside(os.path.dirname(path), path)
    except OSError as e:
        log.info("Eigene Aufnahme: Teil bleibt liegen (%s)", type(e).__name__)


def _packets(pattern, said: bytes) -> list:
    """How many packets of each stream ffmpeg read or wrote."""
    return [int(n) for _, n in sorted((int(i), n) for i, n in pattern.findall(said))]


def join(base: str, pictures: int | None = None, stop=None, told: list | None = None) -> str:
    """The parts of ``base`` become one .mkv beside them, none is encoded again; its path, "" without a picture. The parts go
    only when every packet of theirs is in it – read back from the finished file – and with ``pictures`` as many pictures.
    Several sound tracks get their mix before them: the one track other players play. One that cannot be mixed costs the mix,
    not the recording. ``told`` gets the names of the tracks. ``stop()``: asked meanwhile, True breaks it off (Refused, the parts
    stay)."""
    there = parts(base)
    found = [p for p in there if os.path.getsize(p)]
    if not found or found[0] != ownproc.part_path(base, ownproc.PICTURE):
        return ""
    ffmpeg = obsrec.ffmpeg_exe()
    if not ffmpeg:
        raise Refused("join")
    if not room(os.path.dirname(base), sum(map(os.path.getsize, found)) + ownproc.MIN_FREE):
        raise Refused("full")
    inputs = []
    for i, path in enumerate(found):
        inputs += obsrec.media_input(path, kind="aac" if i else "mp4")
    sounds = [path.split(".")[-2] for path in found[1:]]
    tmp = fsops.tmp_name(base + ".mkv")
    try:
        for names, mixed in (*((with_mix(sounds), m) for m in MIXERS if len(sounds) > 1), (Named(sounds), "")):
            if _joined(ffmpeg, inputs, names, mixed, tmp, len(found), pictures, stop):
                break
            fsops.discard_tmp(tmp)
            if not mixed or stop is not None and stop():
                raise Refused("join")
        out, n = base + ".mkv", 2
        while True:
            try:
                fsops.create_exclusive(tmp, out)
                break
            except FileExistsError:
                out, n = f"{base} ({n}).mkv", n + 1
    except OSError as e:
        log.info("Eigene Aufnahme: nicht zusammengefügt (%s)", type(e).__name__)
        raise Refused("join") from e
    finally:
        fsops.discard_tmp(tmp)
    for path in there:                              # not what came meanwhile: nobody has looked at that
        _delete(path)
    if told is not None:
        told[:] = names
    return out


# FSC-0138: who writes the mix. Windows' own encoder, which wrote the tracks too, needs a third of the time of ffmpeg's; that one is there
# for when it fails, and where there is no Windows.
MIXERS = ("aac_mf", "aac") if sys.platform == "win32" else ("aac",)


def _joined(ffmpeg: str, inputs: list, names: Named, mixed: str, tmp: str, count: int, pictures: int | None, stop) -> bool:
    """The parts ``inputs`` (``count``, the picture first) as the file ``tmp`` with the sound tracks ``names``; ``mixed``: the first of them is made
    of the others, by this encoder (MIXERS). True: it is whole."""
    behind = len(names) - (count - 1)               # 1 with the mix before the others
    streams, codec = ["-map", "0:v"], ["-c", "copy"]
    if mixed:
        streams = ["-filter_complex", "".join(f"[{i}:a]" for i in range(1, count)) + f"amix=inputs={count - 1}:normalize=0[mix]",
                   *streams, "-map", "[mix]"]
        codec += ["-c:a:0", mixed, "-b:a:0", "192k", "-disposition:a", "0", "-disposition:a:0", "default"]
    for i in range(1, count):
        streams += ["-map", f"{i}:a"]
    for k, name in enumerate(names):
        codec += [f"-metadata:s:a:{k}", f"title={TRACK_TITLE}{name}"]
    code, said = obsrec._run([ffmpeg, "-hide_banner", "-v", "verbose", "-n", *inputs, *streams, *codec, "-f", "matroska", tmp], stop=stop)
    read, written = _packets(READ, said), _packets(WRITTEN, said)
    whole = (code == 0 and len(read) == count and min(read) > 0 and written[:1] + written[1 + behind:] == read
             and min(written) > 0 and pictures in (None, read[0]))
    if whole:
        code, said = obsrec._run([ffmpeg, "-hide_banner", "-v", "verbose", *obsrec.media_input(tmp, kind="matroska"),
                                  "-map", "0", "-c", "copy", "-f", "null", "-"], stop=stop)
        whole = code == 0 and _packets(WRITTEN, said) == written
    if not whole:
        log.info("Eigene Aufnahme: nicht zusammengefügt (%s, %s, %s)", code, read, written)
    return whole


# ------------------------------------------------------------------ what an earlier start left
LITTLE = 200_000                        # bytes, some seconds of sound: less without a picture is no recording
SAVED = re.compile(r"\d{4}-\d\d-\d\d \d\d-\d\d-\d\d \(Vorlauf\)(?: \(\d+\))?\.mkv")      # what save_buffer calls its files
LEFT = re.compile(r"((\d{4}-\d\d-\d\d \d\d-\d\d-\d\d)( \(Vorlauf\))?(?: \(\d+\))?)\.(?:picture|pc|dbd|other|discord|mic|note)\.part")


def left(folder: str) -> list:
    """The recordings in ``folder`` that are parts still, the oldest first. Only names this module gives."""
    try:
        found = {m[1] for m in map(LEFT.fullmatch, os.listdir(folder)) if m}
    except OSError:
        return []
    return [os.path.join(folder, name) for name in sorted(found)]


def _written_on(paths: list) -> bool:
    """Somebody has one of them open – a recording that has not ended yet. (Windows only: elsewhere there is none.)"""
    for path in paths:
        try:
            fsops.ExclusiveHandle(path, plain=True).close()
        except OSError:
            return True
    return False


def _made_here(path: str) -> bool:
    """What is in the part ``path`` is what the recording writes into one of that name – or nothing yet. A file somebody else gave such
    a name is left alone."""
    kind = path.rsplit(".", 2)[1]
    try:
        with open(path, "rb") as fh:
            began = fh.read(8)
    except OSError:
        return False
    if not began or kind == NOTE:
        return kind != NOTE or began[:1] in (b"", b"{")
    return began[4:8] == b"ftyp" if kind == ownproc.PICTURE else began[0] == 0xff and len(began) > 1 and began[1] & 0xf0 == 0xf0


def _told(path: str) -> dict:
    """The note ``path`` as far as it is one: {} when there is none."""
    try:
        with open(path, "rb") as fh:
            said = json.loads(fh.read(1 << 20))
    except (OSError, ValueError):
        return {}
    if not isinstance(said, dict):
        return {}
    out = {k: said[k][:200] for k in ("map_id", "label", "role", "killer", "pre") if isinstance(said.get(k), str)}
    out.update((k, float(said[k])) for k in ("t", "since") if isinstance(said.get(k), (int, float)) and 0 < said[k] < 1e11)
    out.update((k, True) for k in ("farming", "manual") if said.get(k) is True)
    if not SAVED.fullmatch(out.get("pre", "")):
        out.pop("pre", None)                        # no other video is ever taken for the seconds before
    if type(said.get("pictures")) is int and said["pictures"] > 0:
        out["pictures"] = said["pictures"]
    if isinstance(said.get("marks"), list):
        out["marks"] = [float(m) for m in said["marks"] if isinstance(m, (int, float)) and 0 <= m < 1e6]
    out.update((k, obsrec.named(said[k])) for k in ("tracks", "pre_tracks") if said.get(k) is not None)
    return out


def _named_already(folder: str, rec: dict, since: float) -> str:
    """The recording that the note ``rec``, written at ``since``, tells of under the name of its round (Recorder._file_away) when it has
    no entry; "" when there is none. An older file of that name is another round's."""
    who = rec.get("killer") or {"killer": "Killer", "survivor": "Survivor"}.get(rec.get("role") or "", "")
    name = recindex.file_name(rec["t"], rec.get("label", ""), who, "") if rec.get("t") else ""
    known = {os.path.normcase(r.file.replace("\\", "/")) for r in recindex.load_index(folder, strict=True)} if name else ()
    for sub in ("", recindex.FARMING_SUB + "/") if name else ():
        n, path = 2, os.path.join(folder, sub + name + ".mkv")
        while os.path.isfile(path) and not fsops.is_link(path):
            if os.path.getmtime(path) >= since - 2 and os.path.normcase(sub + os.path.basename(path)) not in known:      # FAT: every 2 s
                return path
            n, path = n + 1, os.path.join(folder, f"{sub}{name} ({n}).mkv")
    return ""


def finish_left(base: str, stop=None) -> tuple | None:
    """What an earlier start left of ``base`` (``left``) becomes a recording: (what is known of it, its file). None: there was none, and
    nothing is left of it – or it is still being written. Refused: not now ("full"), or not at all ("join"); it stays.
    The note stays until the recording is in the index (``forget_left``)."""
    note, there = ownproc.part_path(base, NOTE), parts(base)
    m = LEFT.fullmatch(os.path.basename(note))
    if m is None or _written_on(there):
        return None
    if not all(map(_made_here, (*there, *([note] if os.path.isfile(note) else [])))):
        raise Refused("join")
    fsops.sweep_stale_tmp(base + ".mkv")
    rec, whole = _told(note), base + ".mkv"
    pictures = rec.pop("pictures", None)
    if rec and not there and not m[3] and not os.path.lexists(whole):
        try:                                        # it ended between the two: named like its round, and not in the index yet
            if named := _named_already(os.path.dirname(base), rec, os.path.getmtime(note)):
                fsops.create_exclusive(named, whole)
        except OSError as e:
            log.info("Eigene Aufnahme: Eintrag wartet (%s)", type(e).__name__)
            return None                             # the index is locked, or somebody holds the file: the note stays for the next look
    if there and not m[3]:
        picture, seen = ownproc.part_path(base, ownproc.PICTURE), False
        if picture in there:
            try:
                film = owncut.Film(picture)
                seen = bool(film.fragments) or not film.head and os.path.getsize(picture) > 0      # not even a beginning: ffmpeg says
            except (OSError, ValueError):
                seen = True
        if seen:
            told: list = []
            rec["end"] = os.path.getmtime(picture)
            whole = join(base, pictures, stop=stop, told=told)
            if not whole:
                raise Refused("join")               # the picture was there a moment ago: its drive did not answer, nothing is thrown away
            rec["tracks"] = Named(told)
        elif sum(map(os.path.getsize, there)) > LITTLE:
            raise Refused("join")                   # there is sound of it, so there was a picture: nothing is thrown away
        else:
            whole = ""
    elif m[3] or not rec or not os.path.isfile(whole):       # seconds before that nobody asked for; a note without a recording
        whole = ""
    if not whole:
        for path in (*there, *([note] if os.path.lexists(note) else [])):
            _delete(path)
        return None
    if not rec.get("t"):
        rec["t"] = time.mktime(time.strptime(m[2], "%Y-%m-%d %H-%M-%S"))
    rec.setdefault("end", os.path.getmtime(whole))
    return rec, whole


def forget_left(base: str):
    note = ownproc.part_path(base, NOTE)
    if os.path.lexists(note):
        _delete(note)


def _awake(spot) -> bool:
    """The drive of the folder ``spot`` (recroots.Spot) is there and turns – asked of Windows, which wakes none for that. A folder on
    the network cannot be asked: no."""
    if os.name != "nt":
        return True
    if not spot.volume:
        return False
    k, on = ctypes.WinDLL("kernel32"), ctypes.c_int(0)
    k.CreateFileW.restype = ctypes.c_void_p
    handle = k.CreateFileW(ctypes.c_wchar_p(spot.volume.rstrip("\\")), 0, 3, None, 3, 0, None)      # to read nothing of it
    if handle in (None, ctypes.c_void_p(-1).value):
        return False
    try:
        return bool(k.GetDevicePowerState(ctypes.c_void_p(handle), ctypes.byref(on)) and on.value)
    finally:
        k.CloseHandle(ctypes.c_void_p(handle))


class Before:
    """What an earlier start left in the recording folders that were chosen before: it becomes a recording there, in the index of that
    folder. A drive that sleeps or is away is left alone until the next ``step``; only the thread in here asks it."""

    def __init__(self):
        self._spots: tuple = ()
        self._looked: set = set()                   # places with nothing left to do
        self._alone: set = set()                    # of these no recording can be made
        self._made: list = []                       # (spot, folder, base, what is known of it, its file) without an entry yet
        self._thread: threading.Thread | None = None
        self._at = ""                               # the place it is working in

    def works_in(self, place: str) -> bool:
        """That folder was chosen again meanwhile: two would put the same parts together."""
        return bool(place) and place == self._at and self._thread is not None and self._thread.is_alive()

    def step(self, spots: tuple, find, busy):
        """From the recorder's thread, the only one that writes an index. ``find(spot)``: its folder or None; ``busy()``: a round or a
        recording – nothing is looked for then, and what has begun breaks off."""
        for one in list(self._made):
            if busy():
                break
            spot, folder, *made = one
            try:
                if _awake(spot) and (not spot.volume or filekey.place_at(folder) == spot.place):
                    _enter(folder, *made)
                    self._made.remove(one)
            except OSError as e:
                log.info("Eigene Aufnahme: Eintrag im früheren Ordner wartet (%s)", type(e).__name__)
        if spots != self._spots:
            self._spots, self._looked = spots, set()
        todo = [s for s in spots if s.place not in self._looked]
        if todo and not busy() and not (self._thread and self._thread.is_alive()):
            self._thread = threading.Thread(target=self._look, args=(todo, find, busy), name="own-recording-before", daemon=True)
            self._thread.start()

    def _look(self, spots: list, find, busy):
        for spot in spots:
            self._at = spot.place
            try:
                folder = find(spot) if _awake(spot) else None
                if folder and self._finish(spot, folder, busy):
                    self._looked.add(spot.place)
            except OSError as e:
                log.info("Eigene Aufnahme: früherer Ordner nicht gelesen (%s)", type(e).__name__)
            if busy():
                return

    def _finish(self, spot, folder: str, busy) -> bool:
        """True: nothing is left to do in ``folder``."""
        for base in left(folder):
            if busy():
                return False
            if base in self._alone or any(base == made[2] for made in list(self._made)):
                continue
            try:
                found = finish_left(base, stop=busy)
            except Refused as e:
                if not busy() and str(e) != "full":  # room may come
                    self._alone.add(base)
                continue
            if found:
                self._made.append((spot, folder, base, *found))
        return all(base in self._alone or any(base == made[2] for made in list(self._made)) for base in left(folder))


def _enter(folder: str, base: str, rec: dict, path: str):
    """The recording ``path`` that ``finish_left`` made in ``folder`` gets its entry there; then its note goes."""
    recs, name = recindex.load_index(folder, strict=True), os.path.basename(path)
    if os.path.isfile(path) and all(os.path.normcase(r.file) != os.path.normcase(name) for r in recs):
        pre, bad = rec.get("pre") or "", obsrec.check_file(path)
        extra = {**({"bad": bad} if bad else {}), **({"manual": True} if rec.get("manual") else {}), "own": list(rec.get("tracks") or ())}
        recs.append(recindex.Recording(
            t=rec["t"], file=name, pre=pre if pre and os.path.isfile(os.path.join(folder, pre)) else "", map_id=rec.get("map_id", ""),
            label=rec.get("label") or (_("Aufnahme") if rec.get("manual") or not rec.get("since") else _("Unbekannte Map")),
            role=rec.get("role", ""), killer=rec.get("killer", ""), end=rec["end"], size=os.path.getsize(path), extra=extra,
            marks=list(rec.get("marks") or ()), farming=bool(rec.get("farming"))))
        recindex.save_index(folder, recs)
        log.info("Aufnahme eines früheren Starts im früheren Aufnahmeordner zusammengefügt")
    forget_left(base)
