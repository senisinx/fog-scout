"""FSC-0099: Fog Scout's side of its own recording (ownproc): starts the process, says when, knows how it is, makes one file of
what it leaves. ``OwnSource`` is asked like obsrec.ObsSource and answers with its errors – never AnswerLost: a process that
does not answer is ended. Nothing calls it yet.

The recording is a process of its own so that a graphics driver that crashes or hangs never takes Fog Scout with it. What it has
written stays readable however it ends, ``join`` makes a recording of it."""
from __future__ import annotations

import json
import logging
import os
import re
import subprocess
import sys
import threading
import time

from . import fsops, obsrec, ownproc
from .launch import elevated
from .obsrec import NotThere, Refused
from .paths import frozen

log = logging.getLogger(__name__)

STUCK_S = 10.0                          # not a word for so long: it hangs, and is said to
READY_S = 60.0                          # the preparation gets this long, then the process is ended and tried once more
READY_TRIES = 2
START_S = 10.0                          # from "start" to the first picture (ownproc gives up after FIRST_PICTURE_S)
STOP_S = 20.0                           # from "stop" to closed files (a sound track that hangs costs STUCK_S)
EXIT_S = 5.0                            # after its last word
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
            self.state = READY
        elif state == "running":
            self.state, self.began, self.numbers = RUNNING, True, said
        elif state == "error":
            self.trouble = str(said.get("kind"))
            log.info("Eigene Aufnahme: Fehler %s (%s)", self.trouble, said.get("detail"))
        elif state == "sound":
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

    def stuck(self) -> bool:
        """It has not said a word for STUCK_S while it should (prepared and not begun, it has nothing to say)."""
        return self.state in (PREPARING, RUNNING) and time.monotonic() - self._heard > STUCK_S

    def kill(self):
        with self._changed:
            self.why = self.why or "killed"
        self._process.kill()
        self.wait(self.over, EXIT_S)

    def let_go(self, seconds: float):
        """It is told to end and gets ``seconds`` for it, then it is ended."""
        self.tell({"do": "stop"})
        if not self.wait(self.over, seconds):
            self.kill()


class Connection:
    """For one start or one stop, like OBS's: whoever asked for it closes it. What was prepared and not begun ends with it."""

    def __init__(self, source: OwnSource, window: int):
        self._source, self.window = source, window

    def close(self):
        self._source.drop_unused()


class OwnSource:
    """``find()``: the game's window (capture.find_game_window) or None – the only one that is ever recorded. ``discord`` and
    ``microphone``: their tracks, off unless the user wants them; Discord is never in the PC's own track."""

    def __init__(self, find, discord: bool = False, microphone: bool = False, args: list | None = None):
        self._find, self._tracks, self._args = find, {"discord": discord, "mic": microphone}, args
        self._running: Process | None = None

    def open(self) -> Connection:
        window = self._find()
        return Connection(self, window.hwnd if window else 0)

    def ready(self, c: Connection, folder: str) -> bool:
        """Everything is prepared, the encoder too: ``start`` begins at once. False: one runs already. Never as administrator: the
        process would inherit the rights, and a recording needs none."""
        if elevated():
            raise NotThere("admin")
        if self._running and not self._running.over():
            return False
        if not c.window:
            raise NotThere("window")
        named = base = os.path.join(os.path.abspath(folder), time.strftime("%Y-%m-%d %H-%M-%S"))
        n = 2
        while parts(base) or os.path.lexists(base + ".mkv"):       # Windows would write over them
            base, n = f"{named} ({n})", n + 1
        order = {"window": c.window, "base": base, **self._tracks}
        for _ in range(READY_TRIES):
            try:
                p = Process(self._args or command(), order)
            except OSError as e:
                raise NotThere(type(e).__name__) from e
            self._running = p
            p.wait(lambda: p.state != PREPARING, READY_S)
            if p.state == READY:
                return True
            hung = not p.over()
            if hung:
                p.kill()
            self._discard(p)
            if not hung:                            # it said why, or crashed: once more would not help
                break
        raise NotThere(p.trouble or p.why)

    def start(self, c: Connection):
        """Begins; returns with the first picture in the file. Refused: it did not – and when that is not certain (it crashed, it
        had to be ended) what there is of it stays for ``join``."""
        p = self._running
        if p is None or p.over():
            raise NotThere(p.trouble or p.why if p else "")
        p.tell({"do": "start"})
        p.wait(lambda: p.began or p.over() or p.trouble, START_S)
        if not p.began and not p.over():
            p.let_go(STOP_S if p.trouble else 0)
        if p.began:                                 # also when it is over again: ``stop`` has its file
            return
        if p.finished:
            self._discard(p)
        raise Refused(p.trouble or p.why)

    def status(self) -> dict:
        """"state" (PREPARING … OVER; "" without one), "stuck", "why", "trouble" and ownproc's numbers."""
        p = self._running
        if p is None:
            return {"state": ""}
        return {**p.numbers, "state": p.state, "stuck": p.stuck(), "why": p.why, "trouble": p.trouble}

    def stop(self, c: Connection | None = None, a=None) -> str:
        """Ends the recording, also one that ended by itself, and returns its file; "" when there is none. Refused: it could not
        be made one file – its parts stay, ``join`` can do it later."""
        p = self._running
        if p is None:
            return ""
        if not p.over():
            p.let_go(STOP_S)
        self._running = None
        return join(p.base, p.numbers.get("pictures") if p.whole else None)

    def stop_beside(self, a, seconds: float) -> str:
        """The program ends: the recording is over within ``seconds``, its files are joined at the next start (``join``)."""
        p = self._running
        if p and not p.over():
            p.let_go(max(0.0, seconds - 1.0))
        return ""

    def drop_unused(self):
        p = self._running
        if p and p.state == READY:
            p.let_go(STOP_S)
            self._discard(p)
            self._running = None

    @staticmethod
    def _discard(p: Process):
        """What a recording that never began left behind: files without a picture."""
        for path in [] if p.began else parts(p.base):
            _delete(path)


# ------------------------------------------------------------------ one file of all of it
NAMES = {"pc": "PC", "discord": "Discord", "mic": "Mic"}
READ = re.compile(rb"Input stream #(\d+):\d+ \(\w+\): (\d+) packets read")
WRITTEN = re.compile(rb"Output stream #0:(\d+) \(\w+\): (\d+) packets muxed")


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


def join(base: str, pictures: int | None = None) -> str:
    """The parts of ``base`` become one .mkv beside them, nothing is encoded again; its path, "" without a picture. The parts go
    only when every packet of theirs is in it – read back from the finished file – and with ``pictures`` as many pictures."""
    there = parts(base)
    found = [p for p in there if os.path.getsize(p)]
    if not found or found[0] != ownproc.part_path(base, ownproc.PICTURE):
        return ""
    ffmpeg = obsrec.ffmpeg_exe()
    if not ffmpeg:
        raise Refused("ffmpeg")
    inputs, streams = [], ["-map", "0:v"]
    for i, path in enumerate(found):
        inputs += obsrec.media_input(path, kind="aac" if i else "mp4")
        if i:
            streams += ["-map", f"{i}:a", f"-metadata:s:a:{i - 1}", f"title={NAMES[path.split('.')[-2]]}"]
    tmp = fsops.tmp_name(base + ".mkv")
    try:
        code, said = obsrec._run([ffmpeg, "-hide_banner", "-v", "verbose", "-n", *inputs, *streams, "-c", "copy", "-f", "matroska", tmp])
        read = _packets(READ, said)
        whole = code == 0 and len(read) == len(found) and min(read) > 0 and read == _packets(WRITTEN, said) and pictures in (None, read[0])
        if whole:
            code, said = obsrec._run([ffmpeg, "-hide_banner", "-v", "verbose", *obsrec.media_input(tmp, kind="matroska"),
                                      "-map", "0", "-c", "copy", "-f", "null", "-"])
            whole = code == 0 and _packets(WRITTEN, said) == read
        if not whole:
            log.info("Eigene Aufnahme: nicht zusammengefügt (%s, %s)", code, read)
            raise Refused("join")
        out, n = base + ".mkv", 2
        while True:
            try:
                fsops.create_exclusive(tmp, out)
                break
            except FileExistsError:
                out, n = f"{base} ({n}).mkv", n + 1
    except OSError as e:
        raise Refused(type(e).__name__) from e
    finally:
        fsops.discard_tmp(tmp)
    for path in there:                              # not what came meanwhile: nobody has looked at that
        _delete(path)
    return out
