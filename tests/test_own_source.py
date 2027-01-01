"""FSC-0099: Fog Scout's own recording as the source of the recorder: the real Recorder, the real OwnSource and the real ffmpeg with a
stand-in for the recording process. That writes the same kind of files as Windows does – a small picture and a tone made by ffmpeg –
and says what the real one says; nothing of the screen or the sound of this computer is recorded. The process lives in real time, so the
tests wait for what it says; nothing here fails because it came late."""
import ast
import dataclasses
import json
import os
import re
import struct
import subprocess
import sys
import threading
import time
import types

import pytest

from fogscout import app_recordings, obsrec, owncut, ownproc, ownrec
from fogscout.obsrec import Named

import test_obsrec
from test_obs_requests import ROUND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG = obsrec.ffmpeg_exe()
real = pytest.mark.skipif(FFMPEG is None, reason="imageio-ffmpeg not installed")
LONG = 60.0

# argv: the folder of Fog Scout, the folder of the material, how it behaves ("name=value" …)
CHILD = r'''
import json, os, queue, sys, threading, time
sys.path.insert(0, sys.argv[1])
from fogscout import owncut
how = dict(a.split("=") for a in sys.argv[3:])
def say(state, **more): print(json.dumps({"state": state, **more}), flush=True)
def material(name):
    with open(os.path.join(sys.argv[2], name), "rb") as fh: return fh.read()
head, sizes, pictures, tone = material("head"), json.loads(material("sizes")), material("pictures"), material("tone")
starts, at = [], 0
for n in sizes: starts.append(at); at += n
quiet, muted = material("quiet"), set()
orders = queue.Queue()
def listen():
    for line in sys.stdin:
        said = json.loads(line)
        if said.get("do") != "mute": orders.put(said)
        elif said["track"] not in muted: muted.add(said["track"]); say("sound", track=said["track"], on=False, code="switched off")
    orders.put(None)
threading.Thread(target=listen, daemon=True).start()
order = orders.get()
base = order["base"]
tracks = [t for t in ("pc", "discord", "mic") if order.get(t, t == "pc")]
if "trouble" in how:
    say("error", kind=how["trouble"], detail=""); say("finished", why=how["trouble"], whole=False, pictures=0); os._exit(0)
files = {t: open(f"{base}.{t}.part", "wb", buffering=0) for t in ("picture", *tracks)}
say("ready", width=int(how.get("width", 64)), height=64, fps=60, encoder="NVIDIA H.264 Encoder MFT")
first = orders.get()
if not first or first["do"] != "start":
    say("finished", why="stop" if first else "parent", whole=False, pictures=0); os._exit(0)
for t in tracks: say("sound", track=t, on=how.get("silent") != t and t not in muted,
                     code="switched off" if t in muted else how.get("code", "") if how.get("silent") == t else "")
files["picture"].write(head)
begin = time.perf_counter()
paused = 0.0
done = frames = number = where = 0
def numbers(): return dict(seconds=round((paused or time.perf_counter()) - begin, 3), pictures=done, missing=0, bytes=files["picture"].tell(), paused=bool(paused))
def write(until):
    """Whole fragments of six pictures up to the picture ``until``, and the sound to it."""
    global done, frames, number, where
    if until < 60 * float(how.get("writes", 0)): return                # a busy machine: what came before is written only then
    while done + 6 <= until:
        number += 1
        some = [i % len(sizes) for i in range(done, done + 6)]
        rows = [(1000, sizes[i], 0 if i % 60 == 0 else 0x10000, 0) for i in some]
        files["picture"].write(owncut._fragment(number, rows, files["picture"].tell()) + b"".join(pictures[starts[i]:starts[i] + sizes[i]] for i in some))
        done += 6
        while (frames + 1) * 1024 / 48000 <= done / 60:
            size = (tone[where + 3] & 3) << 11 | tone[where + 4] << 3 | tone[where + 5] >> 5
            for t in tracks: t == how.get("empty") or files[t].write(quiet if t in muted else tone[where:where + size])
            frames, where = frames + 1, where + size
            if where >= len(tone): where = 0
say("running", **numbers())
told, why = time.perf_counter(), ""
while not why:
    time.sleep(0.005)
    try: said = orders.get_nowait()
    except queue.Empty: said = {}
    now = time.perf_counter()
    if said is None or said.get("do") == "stop": why = "stop" if said else "parent"
    elif said.get("do") == "pause" and "deaf" not in how: paused = now; say("running", **numbers())
    elif said.get("do") == "resume" and paused: begin += now - paused; paused = 0.0; say("running", **numbers())
    if not paused: write(int((now - begin) * 60))
    if now - told > 0.1: told = now; say("running", **numbers())
    if float(how.get("dies", 1e9)) < now - begin: os._exit(3)
    if float(how.get("closes", 1e9)) < now - begin: why = "window"
last = numbers()
for f in files.values(): f.close()
say("finished", why=why, whole=True, **last)
os._exit(0)
'''


@pytest.fixture(scope="session")
def material(tmp_path_factory):
    """Four seconds of a picture with a key picture every second, taken apart into its pictures, and a tone."""
    folder = tmp_path_factory.mktemp("material")
    film = str(folder / "film.mp4")
    assert subprocess.run([FFMPEG, "-v", "error", "-f", "lavfi", "-i", "testsrc=s=64x64:r=60:d=4", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
                           "-bf", "0", "-pix_fmt", "yuv420p", "-video_track_timescale", "60000", "-movflags", "empty_moov+default_base_moof+frag_every_frame",
                           film]).returncode == 0
    assert subprocess.run([FFMPEG, "-v", "error", "-f", "lavfi", "-i", "sine=f=440:r=48000:d=4", "-ac", "2", "-f", "adts", str(folder / "tone")]).returncode == 0
    still = str(folder / "still")
    assert subprocess.run([FFMPEG, "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo:d=1", "-f", "adts", still]).returncode == 0
    with open(still, "rb") as fh:                                    # one frame of it: the third, like all that follow
        sound, at = fh.read(), 0
    for _ in range(3):
        begin, at = at, at + ((sound[at + 3] & 3) << 11 | sound[at + 4] << 3 | sound[at + 5] >> 5)
    (folder / "quiet").write_bytes(sound[begin:at])
    with open(film, "rb") as fh:
        data = fh.read()
    boxes = list(owncut._boxes(data))
    first = next(a for k, a, _e in boxes if k == b"moof") - 8
    pictures = [data[a:e] for k, a, e in boxes if k == b"mdat"]
    assert len(pictures) == 240
    (folder / "head").write_bytes(data[:first])
    (folder / "sizes").write_text(json.dumps([len(p) for p in pictures]))
    (folder / "pictures").write_bytes(b"".join(pictures))
    (folder / "child.py").write_text(CHILD, encoding="utf-8")
    return str(folder)


class Own:
    """A recorder that records with OwnSource. ``how``: how the next process behaves; ``window``: what the game's window is."""

    def __init__(self, folder, material, obs=None, seconds=1.0, discord=False, microphone=True, pc=True, **cfg):
        self.folder = str(folder)
        cfg = {**dict(pre=False, instant=False, audio=False, tail_s=0, merge=True, early=True, clip_sources=(*obsrec.SOURCES, "pc")), **cfg}
        self.recorder, self.posted = test_obsrec._recorder(obs or types.SimpleNamespace(port=1), self.folder, **cfg)
        self.how, self.window = {}, types.SimpleNamespace(hwnd=5, width=64)
        self.args = [sys.executable, os.path.join(material, "child.py"), ROOT, material]
        self.source = ownrec.OwnSource(lambda: self.window, discord, microphone, args=self.args, folder=self.recorder.folder, seconds=lambda: seconds, pc=pc)
        self.recorder.use(self.source)
        self.recorder._command(*self.recorder.cmds.get())

    def behave(self, **how):
        self.args[4:] = [f"{k}={v}" for k, v in how.items()]

    def after(self, command, arg=None):
        self.recorder._command(command, arg)
        self.recorder._on_air()

    def look(self, *steps):
        """The idle work of the recorder's thread, everything due."""
        r = self.recorder
        r._next_check = r._free_t = r._left_t = 0.0
        r._idle_work()

    def until(self, true, what=""):
        end = time.time() + LONG
        while not true():
            assert time.time() < end, what or self.source.status()
            time.sleep(0.01)

    def lasts(self, seconds):
        self.until(lambda: self.source._running.seconds() >= seconds)

    def kept(self, seconds):
        self.until(lambda: self.source._legs and self.source._legs[-1].seconds() >= seconds)

    def told(self, *kinds) -> list:
        return [d.get("text", d.get("why")) for k, d in test_obsrec._drain(self.posted) if k in kinds]

    def index(self) -> list:
        return obsrec.load_index(self.folder)

    def files(self, ending="") -> list:
        return sorted(f for f in os.listdir(self.folder) if os.path.isfile(os.path.join(self.folder, f)) and ".json" not in f and f.endswith(ending))

    def parts(self) -> list:
        return self.files(".part")

    def length(self, name) -> float:
        return obsrec.media_duration(os.path.join(self.folder, name))

    def let_go(self):
        for p in [self.source._running, *self.source._legs]:
            if p and not p.over():
                p.kill()


@pytest.fixture
def own(tmp_path, monkeypatch, request):
    """own(**settings): a recorder; its processes are over at the end."""
    monkeypatch.setattr(ownrec, "elevated", lambda: False)     # GitHub's Windows runs tests as administrator
    monkeypatch.setattr(obsrec, "MIN_FILE_BYTES", 100)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    monkeypatch.setattr(obsrec, "ANCHOR_AFTER_S", 0.0)
    monkeypatch.setattr(ownrec, "LEG_AGAIN_S", 0.0)
    for name in ("READY_S", "START_S", "STOP_S", "EXIT_S", "PAUSE_S", "STUCK_S", "LEG_END_S", "CATCH_UP_S"):
        monkeypatch.setattr(ownrec, name, LONG)
    drive = types.SimpleNamespace(free=2 ** 41, total=2 ** 42, used=2 ** 41)
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: drive)
    folder = tmp_path / "recordings"
    folder.mkdir()
    made = []

    def make(**settings):
        made.append(Own(folder, request.getfixturevalue("material"), **settings))
        made[-1].drive = drive
        return made[-1]
    make.folder = folder
    yield make
    for t in made:
        t.let_go()


def titles(path) -> list:
    return re.findall(r"title\s*: (.+?)\r?\n", obsrec._run([FFMPEG, "-hide_banner", "-i", path])[1].decode())


def plays(path) -> bool:
    return obsrec._run([FFMPEG, "-v", "error", "-xerror", "-i", path, "-f", "null", "-"]) == (0, b"")


# ------------------------------------------------------------------ recordings
@real
def test_a_round(own):
    t = own(discord=True)
    t.after("game", True)
    assert t.recorder.status == "Bereit" and t.parts() == []
    t.after("start", dict(ROUND, t=time.time()))
    assert t.recorder.active["tracks"] == Named(("pc", "discord", "mic")) and t.recorder.status == "Nimmt die Runde auf"
    t.lasts(1.0)
    t.after("mark")
    t.after("relabel", {"label": "Coal Tower II"})
    t.look()
    assert t.recorder.active["anchored"] and not t.recorder.active["gone"]
    [note] = t.files(".note.part")
    said = json.loads((own.folder / note).read_text(encoding="utf-8"))
    assert (said["label"], said["killer"], len(said["marks"])) == ("Coal Tower II", "Nurse", 1)
    t.lasts(2.0)
    t.after("stop", {})
    [r] = t.index()
    assert t.files() == [r.file] and "Coal Tower II – Nurse" in r.file                 # no part, no note
    path = os.path.join(t.folder, r.file)
    assert r.extra["own"] == ["mix", "pc", "discord", "mic"] and titles(path) == ["Fog Scout: " + t for t in r.extra["own"]] and plays(path)
    assert 1.8 < t.length(r.file) and len(r.marks) == 1 and 0.9 < r.marks[0] < t.length(r.file) + 0.5
    t.after("game", False)
    assert t.recorder.status.startswith("Gespeichert")


@real
def test_the_file_says_which_tracks_it_has_not_the_start(own):
    t = own()
    t.behave(empty="mic")
    t.after("start", dict(ROUND, t=time.time()))
    assert t.recorder.active["tracks"] == Named(("pc", "mic"))
    t.lasts(0.5)
    t.after("stop", {})
    assert t.index()[0].extra["own"] == ["pc"] and titles(os.path.join(t.folder, t.index()[0].file)) == ["Fog Scout: pc"]


@real
def test_by_hand_with_a_pause(own):
    t = own()
    t.after("rec_start", {})
    t.lasts(1.0)
    t.after("rec_pause", True)
    assert t.source._running.numbers["paused"] and t.recorder.paused
    stood = t.source._running.seconds()
    t.after("poll")
    [d] = [d for k, d in test_obsrec._drain(t.posted) if k == "obs_status"]
    assert d["paused"] and d["ours"] and (d["width"], d["fps"], d["encoder"]) == (64, 60, "NVENC H.264")
    time.sleep(1.5)                                           # the pause itself
    t.after("rec_pause", False)
    t.lasts(stood + 0.5)
    seen = t.source._running.seconds()
    t.after("rec_stop")
    [r] = t.index()
    assert r.extra["manual"] and t.files() == [r.file] and plays(os.path.join(t.folder, r.file))
    assert abs(t.length(r.file) - seen) < 1.2                                                    # without the pause


@real
def test_a_pause_that_is_not_answered_changes_nothing(own, monkeypatch):
    t = own()
    t.behave(deaf=1)
    t.after("rec_start", {})
    t.told()
    monkeypatch.setattr(ownrec, "PAUSE_S", 0.05)
    t.after("rec_pause", True)
    assert not t.recorder.paused and t.recorder.active["paused_at"] is None and t.recorder.status == "Die Aufnahme hat nicht reagiert."


@real
def test_marks_count_from_the_first_picture(own):
    """The recorder hears of the start later than it was."""
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(1.5)
    t.recorder.active["since"] += 1.0
    t.look()
    p = t.source._running
    assert abs((time.time() - t.recorder.active["since"]) - p.place(time.monotonic())) < 0.05


# ------------------------------------------------------------------ the seconds before
@real
def test_the_last_seconds_become_a_clip_before_and_in_a_round(own):
    t = own(instant=True)
    t.recorder.cfg.clip_s = 1
    t.after("game", True)
    assert t.recorder.status == "Bereit" and len(t.source._legs) == 1
    t.kept(2.0)
    t.after("poll")
    [d] = [d for k, d in test_obsrec._drain(t.posted) if k == "obs_status"]
    assert d["buffer"] and d["buffer_s"] == 1 and not d["recording"] and "die letzten 1 s für F8 laufen mit" in app_recordings.rec_card_text(d, own=True)[0]
    t.after("clip", {"label": "Lobby"})
    assert t.told("clip") == [None] and all("Vorlauf" in f for f in t.parts()) and t.files(".mkv") == [] and len(t.source._legs) == 1       # it runs on
    t.after("start", dict(ROUND, t=time.time()))
    assert len(t.source._legs) == 1                                              # the recording is not long enough yet
    t.lasts(1.5)
    t.look()
    assert t.source._legs == [] and not any("Vorlauf" in f for f in t.parts())   # now it is
    t.after("clip", {"label": "Coal Tower"})
    clips = [os.path.join(t.folder, "Clips", f) for f in os.listdir(os.path.join(t.folder, "Clips")) if f.endswith(".mp4")]
    assert len(clips) == 2 and all(plays(c) and 0.5 < obsrec.media_duration(c) < 2.6 for c in clips)
    with open(os.path.join(t.folder, "Clips", obsrec.CLIPS_INDEX), encoding="utf-8") as fh:
        assert [json.loads(line)["own"] for line in fh] == [["mix", "pc", "mic"]] * 2
    t.after("stop", {})
    t.look()
    assert len(t.source._legs) == 1 and len(t.index()) == 1                      # and again before the next one
    t.after("game", False)
    assert t.parts() == [] and t.source._legs == []


@real
def test_a_round_begins_with_the_seconds_before_it(own, monkeypatch):
    t = own(pre=True)
    t.after("game", True)
    t.kept(2.0)
    [leg], cut, write = t.source._legs, [], owncut.Film.write
    monkeypatch.setattr(owncut.Film, "write", lambda f, out, begin, end: cut.append((begin, end)) or write(f, out, begin, end))
    cut_out = t.source._cut
    monkeypatch.setattr(t.source, "_cut", lambda *a, **k: time.sleep(0.5) or cut_out(*a, **k))      # as if the recorder was slow to come to it
    t.after("start", dict(ROUND, t=time.time()))
    a = t.recorder.active
    [(begin, end)] = cut
    assert end == pytest.approx(leg.place(t.source._running.zero), abs=0.2) and end - begin == 1.0      # to its first picture, not to now
    assert os.path.exists(a["pre"]) and a["pre_tracks"] == Named(("mix", "pc", "mic")) and a["tracks"] == Named(("pc", "mic"))
    t.lasts(1.0)
    t.after("stop", {})
    [r] = t.index()
    assert t.files(".mkv") == [r.file] and r.pre == "" and "merge_failed" not in r.extra and 0.9 < r.pre_s < 2.6
    path = os.path.join(t.folder, r.file)
    shown = obsrec._run([FFMPEG, "-hide_banner", "-i", path, "-vf", "showinfo", "-an", "-f", "null", "-"])[1].decode()
    times = [float(x) for x in re.findall(r"pts_time:([\d.]+)", shown)]
    assert len(times) > 100 and max(b - a for a, b in zip(times, times[1:])) < 0.25 and plays(path)      # one ends where the other begins


@real
def test_seconds_whose_sound_could_not_be_mixed_are_not_joined_to_a_round_with_a_mix(own, monkeypatch):
    """What they were to hold counted: joined, the microphone of the round would have gone on in another track."""
    t = own(pre=True)
    t.after("game", True)
    t.kept(1.0)
    joined, fails = ownrec._joined, [1] * len(ownrec.MIXERS)
    monkeypatch.setattr(ownrec, "_joined", lambda ff, inputs, names, mixed, *a: not (mixed and fails and fails.pop()) and joined(
        ff, inputs, names, mixed, *a))
    t.after("start", dict(ROUND, t=time.time()))
    assert t.recorder.active["pre_tracks"] == Named(("pc", "mic")) and not fails
    t.lasts(1.0)
    t.after("stop", {})
    [r] = t.index()
    assert r.pre and r.extra["own"] == ["mix", "pc", "mic"] and len(t.files(".mkv")) == 2


@real
def test_a_round_whose_window_has_another_size_does_without_them(own):
    t = own(pre=True)
    t.after("game", True)
    t.kept(1.0)
    t.behave(width=128)
    t.after("start", dict(ROUND, t=time.time()))
    assert t.recorder.active is not None and t.files(".mkv") == []
    t.lasts(0.5)
    t.after("stop", {})
    [r] = t.index()
    assert r.pre == "" and r.pre_s == 0 and t.files(".mkv") == [r.file]


@real
def test_when_only_the_tracks_of_the_saved_seconds_are_not_known_the_file_counts(own, monkeypatch):
    def refused(c=None):
        raise obsrec.Refused("buffer")
    t = own(instant=True)
    t.after("game", True)
    t.kept(1.0)
    monkeypatch.setattr(t.source, "saved_tracks", refused)
    t.after("clip", {})
    assert [d["ok"] for k, d in test_obsrec._drain(t.posted) if k == "clip"] in ([True], [False]) and t.recorder.status == "Bereit"
    assert t.files(".mkv") or os.listdir(os.path.join(t.folder, "Clips"))                    # nothing of it is thrown away


@real
def test_the_seconds_before_go_over_from_one_process_to_the_next(own, monkeypatch):
    t = own(instant=True)
    monkeypatch.setattr(ownrec, "LEG_S", 1.2)
    t.after("game", True)
    first = t.source._legs[0]
    t.kept(1.3)
    assert t.source.buffer() and t.source._legs[0] is first and len(t.source._legs) == 2       # both: the new one has nothing yet
    monkeypatch.setattr(ownrec, "LEG_S", 1e9)
    t.until(lambda: t.source._legs[1].began)
    t.source._seconds = lambda: 1e9                           # it is not that long yet
    assert t.source.buffer() and t.source._chain()[0] is first
    t.source._seconds = lambda: 1.0
    t.kept(1.1)
    assert t.source.buffer() and len(t.source._legs) == 1 and first.over() and ownrec.parts(first.base) == []


@real
def test_seconds_before_that_break_off_again_and_again_are_given_up_and_that_is_told(own):
    t = own(instant=True)
    t.behave(dies=0.05)
    t.after("game", True)
    t.told()
    for _ in range(ownrec.LEG_FAILS):
        assert t.source._keep
        t.until(lambda: t.source._legs[0].over())
        t.look()
    assert not t.source._keep and t.source._legs == [] and t.parts() == []
    [said] = t.told("warn")
    assert "abgebrochen" in said and "laufen nicht mit" in said
    t.look()
    assert t.source._legs == [] and t.told("warn") == []
    t.after("game", False)
    assert t.recorder.status == ""                                                             # it said "until the next start of DBD"


@real
def test_the_seconds_before_end_with_the_wish_for_them(own):
    t = own(instant=True)
    t.after("game", True)
    t.kept(0.1)
    t.after("config", obsrec.replace(t.recorder.cfg, instant=False))
    assert t.source._legs == [] and t.parts() == []
    t.after("config", obsrec.replace(t.recorder.cfg, instant=True))
    t.look()
    assert len(t.source._legs) == 1
    t.after("config", obsrec.replace(t.recorder.cfg, on=False))
    assert t.source._legs == [] and t.parts() == []


@real
@pytest.mark.parametrize("looked", [False, True])
def test_the_seconds_before_go_with_the_window(own, looked):
    """DBD closes: they end by themselves, before anyone knows that the game is over."""
    t = own(instant=True)
    t.behave(closes=0.5)
    t.after("game", True)
    t.until(lambda: t.source._legs[0].over())
    t.window = None
    if looked:
        t.look(), t.look()
        assert t.parts() == []
        t.window = types.SimpleNamespace(hwnd=6, width=64)     # it had only made itself a new one
        t.behave()
        t.look()
        assert len(t.source._legs) == 1 and not t.source._legs[0].over()
        t.window = None
    t.after("game", False)
    assert t.parts() == [] and t.source._legs == [] and not t.source._keep


def test_without_a_folder_there_are_no_seconds_before():
    assert ownrec.OwnSource(lambda: None).can == {obsrec.PAUSE}
    assert ownrec.OwnSource(lambda: None, folder=lambda: "x").can == {obsrec.PAUSE, obsrec.BUFFER}


# ------------------------------------------------------------------ which sound
ALL = ("pc", "discord", "mic")
SOME = [tuple(t for i, t in enumerate(ALL) if n >> i & 1) for n in range(8)]


def loud(path, begin, end) -> dict:
    """How loud each track of ``path`` is between two seconds of it, by its name (dB)."""
    out = {}
    for i, name in enumerate(titles(path)):
        said = obsrec._run([FFMPEG, "-hide_banner", "-ss", str(begin), "-to", str(end), "-i", path, "-map", f"0:a:{i}", "-af", "volumedetect", "-f", "null",
                            "-"])[1].decode()
        out[name.rsplit(": ")[-1]] = float(re.search(r"mean_volume: (\S+) dB", said)[1])
    return out


@real
@pytest.mark.parametrize("wanted", SOME, ids=lambda w: "+".join(w) or "none")
def test_only_the_chosen_tracks_are_anywhere(own, wanted):
    """The round with the seconds before it, a clip and every part of them while they are made. Several have their mix first."""
    whole = ("mix", *wanted) if len(wanted) > 1 else wanted
    t = own(pre=True, instant=True, **{"microphone" if n == "mic" else n: n in wanted for n in ALL})
    t.recorder.cfg.clip_s = 1
    t.after("game", True)
    t.kept(1.3)

    def parts():
        return {f.split(".")[-2] for f in t.parts()} - {"note"}
    assert parts() == {"picture", *wanted} and t.source._legs[0].tracks == wanted
    t.after("start", dict(ROUND, t=time.time()))
    assert parts() == {"picture", *wanted} and t.recorder.active["tracks"] == Named(wanted) and t.recorder.active["pre_tracks"] == Named(whole)
    t.lasts(1.2)
    t.after("clip", {"label": "Coal Tower"})
    t.after("stop", {})
    [r] = t.index()
    path = os.path.join(t.folder, r.file)
    assert t.files(".mkv") == [r.file] and "merge_failed" not in r.extra and r.pre_s > 0.9            # one file of both, also without any sound
    assert r.extra["own"] == list(whole) and titles(path) == [f"Fog Scout: {n}" for n in whole] and plays(path)
    assert obsrec.audio_tracks(path, FFMPEG, unread=-1) == len(whole)
    [clip] = [os.path.join(t.folder, "Clips", f) for f in os.listdir(os.path.join(t.folder, "Clips")) if f.endswith(".mp4")]
    assert obsrec.audio_tracks(clip, FFMPEG, unread=-1) == len(whole) and plays(clip)


@real
def test_a_soundless_round_is_joined_only_with_what_has_no_sound_for_certain(own, monkeypatch):
    t = own(pre=True, pc=False, microphone=False)
    t.after("game", True)
    t.kept(1.0)
    t.after("start", dict(ROUND, t=time.time()))
    assert t.recorder.active["pre_tracks"] == Named()
    t.lasts(0.5)
    monkeypatch.setattr(obsrec, "audio_tracks", lambda path, *a, **k: "(Vorlauf)" in path and 1 or 0)      # "no name" can also mean: not known
    t.after("stop", {})
    [r] = t.index()
    assert r.pre and r.extra["merge_failed"]


@real
@pytest.mark.parametrize("writes", [0, 1.5], ids=["at once", "late"])
def test_what_is_switched_off_is_silent_from_then_on(own, writes):
    """Without waiting for the recorder's thread; what is switched on comes with the next recording."""
    t = own(discord=True)
    t.behave(writes=writes)
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(1.0)
    p = t.source._running
    on = p.seconds()
    t.until(lambda: p.numbers["pictures"] >= on * 60)                              # the stand-in has written what it heard until then
    t.source.wish(("mic", "pc"), True)
    t.until(lambda: "discord" in p.sounds and p.sounds["discord"][1] == ownproc.MUTED)
    off = p.seconds()                                                             # a busy machine takes its time to hear of it
    t.source.wish(("discord", "mic", "pc"), True)                                 # on again: not before the next one
    t.lasts(off + 2.0)
    assert t.source.hints() == [] and p.tracks == ALL
    t.after("stop", {})
    path = os.path.join(t.folder, t.index()[0].file)
    begin, end = loud(path, on - 0.5, on), loud(path, off + 1.0, off + 1.8)
    assert all(v > -40 for v in begin.values()) and end["discord"] < -80 and end["pc"] > -40 and end["mic"] > -40, (on, off, begin, end)
    t.after("start", dict(ROUND, t=time.time() + 60))
    assert t.recorder.active["tracks"] == ALL


@real
def test_a_clip_takes_nothing_that_was_switched_off_before_it(own):
    """What the running recording had heard until then is in its own file, never in a new one."""
    t = own(discord=True, instant=True)
    t.recorder.cfg.clip_s = 1
    t.after("game", True)
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(1.3)
    t.look()
    assert t.source._legs == []                                                   # it is taken from the round
    t.source.wish(("mic", "pc"), True)
    t.after("clip", {"label": "Coal Tower"})
    with open(os.path.join(t.folder, "Clips", obsrec.CLIPS_INDEX), encoding="utf-8") as fh:
        assert [json.loads(line)["own"] for line in fh] == [["mix", "pc", "mic"]]


@real
@pytest.mark.parametrize("wanted, keep", [(("pc", "mic"), False), (("pc",), True), (("pc", "discord", "mic"), True)], ids=["off", "less", "more"])
def test_the_seconds_before_are_thrown_away_at_once(own, wanted, keep):
    """While the recorder's thread is at something else: what was heard and is not wanted any more, or lacks what is wanted now."""
    t = own(instant=True)
    t.after("game", True)
    t.kept(0.5)
    [leg] = t.source._legs
    t.source.wish(wanted, keep)
    assert t.source._chain() == [] and t.source.save_buffer() == ""
    t.until(lambda: leg.over() and t.parts() == [])
    t.look()
    assert [p.tracks for p in t.source._legs] == ([wanted] if keep else []) and bool(t.source.buffer()) is keep
    if not keep:
        t.source._new_leg()                                                       # as if one was about to begin
        assert t.source._legs == [] and t.parts() == []


@real
def test_a_wish_that_changes_nothing_ends_nothing(own):
    t = own(instant=True)
    t.after("game", True)
    t.kept(0.5)
    [leg] = t.source._legs
    t.source.wish(("mic", "pc"), True)
    time.sleep(0.3)
    assert t.source._legs == [leg] and not leg.over() and not leg.unwanted


@real
@pytest.mark.parametrize("leg", [True, False])
def test_a_wish_in_the_moment_a_process_begins_reaches_it(own, monkeypatch, leg):
    """The process gets what was wanted before it was there: it is told afterwards."""
    t = own(discord=True, instant=leg)
    make = t.source._process

    def slow(order):
        p = make(order)
        t.source.wish(("mic", "pc"), True)                                        # the user, before anybody knows of the process
        return p
    monkeypatch.setattr(t.source, "_process", slow)
    t.after("game", True)
    if leg:
        assert [p.unwanted for p in t.source._legs] == [True]
        return
    t.after("start", dict(ROUND, t=time.time()))
    p = t.source._running
    t.until(lambda: p.sounds.get("discord") == (False, ownproc.MUTED))


@real
def test_the_seconds_before_are_not_joined_when_their_sound_was_switched_off_meanwhile(own, monkeypatch):
    """Between the promise and the first picture: the round begins without them."""
    t = own(discord=True, pre=True)
    t.after("game", True)
    t.kept(1.0)
    start = t.source.start
    monkeypatch.setattr(t.source, "start", lambda c: t.source.wish(("mic", "pc"), True) or start(c))
    t.after("start", dict(ROUND, t=time.time()))
    assert t.recorder.active is not None and t.files(".mkv") == []


@real
@pytest.mark.parametrize("how", ["off", "obs", "less"])
def test_the_program_ends_the_seconds_before_without_waiting_for_the_recorders_thread(own, how):
    """Recording switched off, OBS chosen again, a track taken out: Recorder.configure and use, told from the window's thread."""
    t = own(instant=True, own_mic=True)
    cfg = t.recorder.cfg
    t.recorder.configure(cfg)
    t.after("game", True)
    t.kept(0.5)
    [leg] = t.source._legs
    assert not leg.unwanted
    if how == "obs":
        t.recorder.use(t.recorder.obs)
    else:
        t.recorder.configure(dataclasses.replace(cfg, **({"on": False} if how == "off" else {"own_mic": False})))
    assert leg.unwanted and t.source._chain() == []
    t.until(lambda: leg.over() and t.parts() == [])
    if how == "obs":
        return
    test_obsrec._drain(t.posted)
    while not t.recorder.cmds.empty():
        t.after(*t.recorder.cmds.get())
    t.look()
    t.look()
    assert [p.tracks for p in t.source._legs] == ([("pc",)] if how == "less" else []) and t.told("warn") == []


@real
def test_a_change_to_obs_within_a_round_ends_what_ran_along_but_not_the_round(own):
    """What counts from the next recording on is no fault of this one."""
    t = own(instant=True, own_mic=True)
    t.recorder.configure(t.recorder.cfg)
    t.after("game", True)
    t.kept(0.3)
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    t.recorder.use(t.recorder.obs)
    while not t.recorder.cmds.empty():
        t.after(*t.recorder.cmds.get())
    test_obsrec._drain(t.posted)
    t.look()
    t.after("poll")
    assert t.recorder.recording and obsrec.by_itself(t.recorder) and t.source._legs == [] and t.told("warn") == []
    t.lasts(1.0)
    t.after("stop", {})
    assert not obsrec.by_itself(t.recorder) and len(t.index()) == 1 and t.parts() == []


# ------------------------------------------------------------------ another source
@pytest.fixture
def obs(tmp_path):
    folder = tmp_path / "recordings"
    o = test_obsrec.FakeObs(record_dir=str(folder))
    yield o
    o.stop()


@real
def test_a_change_in_a_round_waits_for_its_end(own, obs):
    obs.start()
    t = own(obs=obs, instant=True)
    t.after("game", True)
    t.after("start", dict(ROUND, t=time.time()))
    t.after("use", t.recorder.obs)
    t.lasts(0.5)
    assert obs.requests == [] and obsrec.by_itself(t.recorder)
    t.after("stop", {})
    assert not obsrec.by_itself(t.recorder) and t.source._running is None and t.source._legs == [] and t.parts() == []
    assert len(t.index()) == 1 and t.index()[0].extra["own"]
    t.look()
    assert "OBS bereit" in t.recorder.status
    t.after("start", dict(ROUND, t=time.time() + 100))
    assert obs.recording and t.source._running is None
    t.after("stop", {})
    t.recorder._changed = True
    t.recorder._say(t.recorder._while_game, True)
    t.after("game", False)
    assert t.recorder.status == ""                                               # "OBS bereit" would not be true any more


# ------------------------------------------------------------------ what ends in the middle
def again(own, before, **settings):
    """Fog Scout is started anew: nothing of the recorder before is left but its files."""
    before.let_go()
    t = own(**settings)
    t.look()
    return t


@real
@pytest.mark.parametrize("busy", [False, True])
def test_the_quit_in_a_round_leaves_its_parts_and_the_next_start_makes_the_recording(own, busy):
    t = own(pre=True)
    t.after("game", True)
    t.kept(1.0)
    began = time.time() - 5
    t.after("start", dict(ROUND, t=began))
    t.lasts(1.0)
    t.after("mark")
    if busy:                                                  # the other thread ends it, this one takes the answer
        t.recorder._leaving.set()
        t.recorder._left_at = time.monotonic()
        t.recorder._at_quit.wait = lambda seconds, n=iter([False, True]): next(n)
        t.recorder._stop_beside()
        assert t.source._running.over() and t.recorder._stopped is not None
    t.recorder._leaving.set()
    t.recorder._left_at = time.monotonic()
    t.after("quit")
    assert t.recorder.active is None and t.index() == [] and t.source._legs == []
    assert [f.split(".")[-2] for f in t.parts()] == ["mic", "note", "pc", "picture"] and len(t.files(".mkv")) == 1       # and the seconds before
    n = again(own, t)
    [r] = n.index()
    assert (r.label, r.killer, r.role, round(r.t), len(r.marks)) == ("Coal Tower", "Nurse", "killer", round(began), 1)
    assert n.files() == [r.file] and r.extra["own"] == ["mix", "pc", "mic"] and r.pre_s > 0.4 and plays(os.path.join(n.folder, r.file))
    assert began < r.end < time.time() and n.recorder.active is None


@real
def test_the_quit_while_a_round_is_made_one_file_leaves_no_ffmpeg_and_its_parts(own, monkeypatch):
    """FSC-0138: Fog Scout was gone after some seconds, ffmpeg went on alone for the rest of it."""
    t, begun, run, popen = own(), threading.Event(), obsrec._run, subprocess.Popen
    monkeypatch.setattr(obsrec, "QUIT_STOP_S", 1.0)
    t.after("game", True)
    t.after("start", dict(ROUND, t=time.time() - 5))
    t.lasts(1.0)
    t.after("mark")
    made = []

    def slow(args, *a, **k):
        begun.set()
        return run([args[0], "-readrate", "0.02", *args[1:]] if "matroska" in args else args, *a, **k)
    monkeypatch.setattr(obsrec, "_run", slow)
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: made.append(popen(*a, **k)) or made[-1])
    quits = threading.Thread(target=lambda: begun.wait(60) and t.recorder.quit())
    quits.start()
    t.after("stop", {})
    took = time.monotonic() - t.recorder._left_at
    quits.join()
    assert 0.9 < took < 1.0 + obsrec.CLIP_QUIT_S and made and all(p.poll() is not None for p in made)
    assert t.recorder.active is None and t.index() == [] and t.files(".mkv") == [] and t.told("warn") == []
    assert [f.split(".")[-2] for f in t.parts()] == ["mic", "note", "pc", "picture"] and not [f for f in t.files() if f.endswith(".tmp")]
    monkeypatch.setattr(subprocess, "Popen", popen)
    monkeypatch.setattr(obsrec, "_run", run)
    t.recorder.cmds.get_nowait()
    n = again(own, t)
    [r] = n.index()
    assert r.label == "Coal Tower" and len(r.marks) == 1 and r.extra["own"] == ["mix", "pc", "mic"] and plays(os.path.join(n.folder, r.file))


@real
def test_a_crash_of_the_recording_is_told_and_its_file_is_made(own):
    t = own()
    t.after("game", True)
    t.behave(dies=0.8)
    t.after("start", dict(ROUND, t=time.time()))
    t.until(lambda: t.source._running.over())
    t.told()
    t.look()
    assert ["Die Aufnahme läuft nicht mehr – von dieser Runde fehlt der Rest oder alles."] == t.told("warn")
    t.after("stop", {})
    [r] = t.index()
    assert t.files() == [r.file] and 0.3 < t.length(r.file) and r.label == "Coal Tower"


@real
def test_after_a_crash_of_fog_scout_the_next_start_makes_the_recording(own):
    """Also while OBS is the source, and not beside the game."""
    t = own(instant=True)
    t.after("game", True)
    t.kept(0.5)
    t.after("start", dict(ROUND, t=time.time(), farming=True))
    t.lasts(1.0)
    t.after("mark")
    assert len([f for f in t.parts() if "Vorlauf" in f]) == 3
    t.let_go()                                                # Windows ends them with it
    if os.name == "nt":                                       # one of them still writes
        with open(os.path.join(t.folder, next(f for f in t.parts() if f.endswith(".mic.part") and "Vorlauf" not in f)), "rb"):
            n = own()
            n.look()
            assert n.index() == [] and len([f for f in n.parts() if "Vorlauf" not in f]) == 4
    n = own()
    n.after("use", n.recorder.obs)
    n.recorder._game = True
    n.look()
    assert n.index() == [] and len(n.parts()) >= 4
    n.recorder._game = None
    n.look()
    [r] = n.index()
    assert r.farming and r.file.startswith("Farming/") and len(r.marks) == 1 and n.files() == []


@real
def test_what_cannot_be_made_a_file_stays_and_is_not_tried_for_ever(own, monkeypatch):
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    calls, join = [], ownrec.join
    monkeypatch.setattr(ownrec, "join", lambda *a, **k: calls.append(1) or (_ for _ in ()).throw(obsrec.Refused("join")))
    t.after("stop", {})
    assert t.recorder.active is None and len(t.parts()) == 4 and t.index() == []
    assert t.told("warn") == ["Die Aufnahme liess sich nicht zusammenfügen. Ihre Teile bleiben im Aufnahmeordner. Fog Scout versucht es später noch einmal."]
    t.look(), t.look()
    assert len(calls) == 2 and len(t.parts()) == 4                              # at the stop, and once more
    monkeypatch.setattr(ownrec, "join", join)
    n = again(own, t)
    assert len(n.index()) == 1 and n.parts() == []


@real
def test_joining_waits_for_the_room_it_needs(own, monkeypatch):
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    t.drive.free = ownproc.MIN_FREE
    t.after("stop", {})
    assert len(t.parts()) == 4 and t.told("warn")[-1].startswith("Das Aufnahme-Laufwerk ist fast voll.")
    t.look(), t.look()
    assert len(t.parts()) == 4 and t.index() == []
    t.drive.free = 2 ** 41
    t.look()
    assert len(t.index()) == 1 and t.parts() == []


@real
def test_joining_leftovers_makes_way_for_the_game(own, monkeypatch):
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    t.let_go()
    n, runs, run = own(), [], obsrec._run

    def begins(args, *a, **k):                                # DBD starts while ffmpeg is at it
        runs.append(1)
        n.recorder.cmds.put(("game", True))
        return run(args, *a, **k)
    monkeypatch.setattr(obsrec, "_run", begins)
    n.look()
    assert len(runs) == 1 and len(n.parts()) == 4 and n.index() == [] and n.files() == n.parts() and n.told("warn") == []
    n.look()                                                  # it still waits: not even begun
    assert len(runs) == 1
    n.recorder.cmds.get()
    monkeypatch.setattr(obsrec, "_run", run)
    n.look()
    assert len(n.index()) == 1 and n.parts() == []


@real
def test_leftovers_are_not_touched_when_they_are_no_ones_or_still_written(own):
    t = own()
    (own.folder / "2026-12-30 14-00-00.picture.part").write_bytes(b"")                          # prepared, never begun
    (own.folder / "2026-12-30 14-00-00.pc.part").write_bytes(b"")
    (own.folder / "2026-12-30 15-00-00 (Vorlauf) (2).picture.part").write_bytes(struct.pack(">I4s", 8, b"ftyp"))      # seconds before
    (own.folder / "2026-12-30 16-00-00.note.part").write_text("{}")                              # filed, and its note forgotten
    mine = {"holiday.picture.part": b"a", "2026-12-30 17-00-00.other.part": b"b", "2026-12-30 18-00-00.picture.part": b"no film at all"}
    (own.folder / "2026-12-30 14-30-00.picture.part").write_bytes(struct.pack(">I4s", 8, b"ftyp"))      # ended before its first picture
    mine |= {"2026-12-30 19-00-00.pc.part": bytes(ownrec.LITTLE + 1)}      # it had begun, its picture is gone
    (own.folder / "2026-12-30 14-40-00.picture.part").write_bytes(struct.pack(">I4s", 8, b"ftyp"))      # the same, on air already
    (own.folder / "2026-12-30 14-40-00.note.part").write_text('{"label": "x"}')
    for name, data in mine.items():
        (own.folder / name).write_bytes(data)
    held = open(own.folder / "2026-12-30 15-00-00 (Vorlauf) (2).picture.part", "rb") if os.name == "nt" else None
    t.look()
    if held:
        assert "2026-12-30 15-00-00 (Vorlauf) (2).picture.part" in t.files()
        held.close()
        t.look()
    assert {n: (own.folder / n).read_bytes() for n in t.files()} == mine and t.index() == []


@pytest.mark.parametrize("name, data", [("(Vorlauf).picture", b"my own picture"), ("(Vorlauf).pc", b"RIFF1234"), ("(Vorlauf) (2).mic", b"\xff"),
                                        ("(Vorlauf).note", b"a list"), (".picture", b"x"), (".discord", b"notes")])
def test_a_file_of_somebody_else_with_such_a_name_is_left_alone(tmp_path, name, data):
    """The name alone is no proof; and what lies beside it under the same name stays as well."""
    base = "2026-12-30 14-00-00" + ("" if name.startswith(".") else " ")
    path, beside = tmp_path / (base + name + ".part"), tmp_path / (base + name.rsplit(".", 1)[0] + ".pc.part")
    path.write_bytes(data)
    if beside != path:
        beside.write_bytes(b"\xff\xf1" + bytes(20))
    [left] = ownrec.left(str(tmp_path))
    with pytest.raises(obsrec.Refused):
        ownrec.finish_left(left)
    assert path.read_bytes() == data and (beside == path or beside.exists())


def test_a_note_is_believed_only_as_far_as_it_is_one(tmp_path):
    note = tmp_path / "2026-12-30 14-00-00.note.part"
    for text in ("", "[1]", "{", '{"label": 5, "t": "x", "marks": "y", "tracks": ["pc", "nobody"], "farming": 1}'):
        note.write_text(text)
        assert ownrec._told(str(note)) == ({"tracks": Named()} if "nobody" in text else {})
    note.write_text(json.dumps({"label": "a" * 999, "t": 5, "marks": [1, "x", -1, 2.5], "tracks": ["pc"], "manual": True, "players": ["x"]}))
    assert ownrec._told(str(note)) == {"label": "a" * 200, "t": 5.0, "marks": [1.0, 2.5], "tracks": Named(("pc",)), "manual": True}


# ------------------------------------------------------------------ what the second look at it found
@real
def test_nothing_is_recorded_any_more_when_it_was_switched_off_without_a_window(own):
    """The game closed in a long round: the seconds before had no process of their own then, and the wish for them outlived it."""
    t = own(instant=True)
    t.after("game", True)
    t.kept(0.1)
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(1.3)
    t.look()
    assert t.source._legs == []                                                  # the round itself reaches back far enough
    window, t.window = t.window, None
    t.after("game", False)
    assert not t.source._keep and t.source._legs == []
    t.after("config", obsrec.replace(t.recorder.cfg, on=False))
    t.window = window
    t.after("game", True)
    t.after("poll")                                                              # the page with the recordings is open
    t.look()
    assert t.source._legs == [] and t.parts() == [] and not t.source._keep


@real
def test_asking_how_it_stands_starts_nothing_while_recordings_are_off(own):
    t = own(instant=True)
    t.recorder.cfg = obsrec.replace(t.recorder.cfg, on=False)
    t.source._keep = True
    t.after("game", True)
    t.told()
    t.after("poll")
    [d] = [d for k, d in test_obsrec._drain(t.posted) if k == "obs_status"]
    assert d["buffer"] is False and t.source._legs == [] and t.parts() == []


def test_no_name_is_given_twice(tmp_path):
    """A process has no files yet when the next name is asked for in the same second."""
    names = [ownrec.free_base(str(tmp_path), ownrec.BEFORE) for _ in range(5)]
    assert len(set(names)) == 5 and all(ownrec.SAVED.fullmatch(os.path.basename(n) + ".mkv") for n in names)


@real
def test_a_clip_at_the_moment_the_next_process_begins_does_not_touch_it(own, monkeypatch):
    t = own(instant=True)
    monkeypatch.setattr(ownrec.time, "strftime", lambda *_a: "2026-12-30 14-00-00")       # all within one second
    t.after("game", True)
    t.kept(1.3)
    monkeypatch.setattr(ownrec, "LEG_S", 1.2)
    t.source._seconds = lambda: 1.2
    [first] = t.source._legs
    assert t.source.buffer() and len(t.source._legs) == 2
    monkeypatch.setattr(ownrec, "LEG_S", 1e9)
    path = t.source.save_buffer()
    assert path and plays(path) and os.path.splitext(path)[0] not in [p.base for p in t.source._legs]
    t.kept(0.3)
    assert len(ownrec.parts(t.source._legs[-1].base)) == 3 and first.began                # picture, PC and microphone are all there


@real
@pytest.mark.parametrize("quit_", [False, True])
def test_a_later_try_asks_for_as_many_pictures_as_the_first(own, monkeypatch, quit_):
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    asked, join = [], ownrec.join

    def fewer(base, pictures=None, stop=None, told=None):
        asked.append(pictures)
        return join(base, None if pictures is None else pictures + 1, stop, told)       # as if one had got lost on the way
    monkeypatch.setattr(ownrec, "join", fewer)
    if quit_:
        p = t.source._running
        assert t.source.stop_beside(t.recorder.active, LONG).why == ""
        t.source._running = t.recorder.active = None
    else:
        p = t.source._running
        t.after("stop", {})
    t.look()
    assert set(asked) == {p.numbers["pictures"]} and len(t.parts()) == 4 and t.index() == []      # not thrown away
    note = json.loads((own.folder / t.files(".note.part")[0]).read_text(encoding="utf-8"))
    assert note["pictures"] == p.numbers["pictures"] and note["label"] == "Coal Tower"
    monkeypatch.setattr(ownrec, "join", join)
    n = again(own, t)
    assert len(n.index()) == 1 and n.parts() == [] and "pictures" not in n.index()[0].extra


@real
def test_the_seconds_before_do_not_grow_without_end_in_a_pause(own, monkeypatch):
    t = own(instant=True, seconds=1.0)
    t.after("game", True)
    t.kept(0.3)
    t.after("rec_start", {})
    t.lasts(0.3)
    t.after("rec_pause", True)
    [first] = t.source._legs
    monkeypatch.setattr(ownrec, "LEG_S", 0.5)
    t.kept(0.6)
    assert t.source.buffer() and len(t.source._legs) == 2
    monkeypatch.setattr(ownrec, "LEG_S", 1e9)
    t.kept(1.1)
    assert t.source.buffer() and first.over() and ownrec.parts(first.base) == [] and len(t.source._legs) == 1
    t.after("rec_pause", False)
    t.after("rec_stop")
    assert len(t.index()) == 1


@real
@pytest.mark.parametrize("by_hand", [False, True])
def test_a_recording_that_broke_off_does_not_stand_in_the_way_of_the_next_round(own, by_hand):
    t = own()
    t.after("game", True)
    t.behave(dies=0.5)
    t.after("rec_start", {}) if by_hand else t.after("early", {"spawn": True})
    t.until(lambda: t.source._running.over())
    t.look()
    assert t.recorder.active is None and len(t.index()) == 1                      # filed at once
    t.behave()
    t.after("start", dict(ROUND, t=time.time()))
    assert t.source._running.state == ownrec.RUNNING and t.recorder.active["label"] == "Coal Tower"
    t.lasts(0.5)
    t.after("stop", {})
    assert len(t.index()) == 2 and t.parts() == []


@real
def test_the_last_seconds_are_kept_from_the_end_of_a_round_on(own, monkeypatch):
    t = own(instant=True)
    t.after("game", True)
    t.kept(0.1)
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(1.3)
    t.look()
    assert t.source._legs == []
    running, join = [], ownrec.join
    monkeypatch.setattr(ownrec, "join", lambda *a, **k: running.append(len(t.source._legs)) or join(*a, **k))
    t.after("stop", {})
    assert running == [1] and len(t.source._legs) == 1                            # already while the round becomes a file


@real
def test_who_never_recorded_with_it_has_nothing_looked_for_or_taken(own):
    t = own()
    t.recorder._own_used = False                                                  # OBS records, as for everybody today
    for name in ("2026-12-30 14-00-00.pc.part", "2026-12-30 15-00-00 (Vorlauf).picture.part", "2026-12-30 16-00-00.note.part"):
        (own.folder / name).write_bytes(b"x")
    before = t.files()
    t.look()
    assert t.files() == before


@real
def test_leftovers_are_found_after_a_restart_with_obs_chosen_again(own):
    """Whoever switched it on once has what a crash left of a round, whoever records now."""
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    t.let_go()
    n = own(own_told=False)
    n.recorder._source, n.recorder._own_used = n.recorder.obs, False              # a program that was started anew
    n.look()
    assert n.index() == [] and n.parts()
    n.recorder.cfg.own_told = True
    n.look()
    assert len(n.index()) == 1 and n.parts() == []


def test_no_other_video_is_taken_for_the_seconds_before(tmp_path):
    note = tmp_path / "2026-12-30 14-00-00.note.part"
    for pre, known in (("holiday.mkv", False), ("..\\x.mkv", False), ("2026-12-30 13-59-00.mkv", False), ("2026-12-30 13-59-00 (Vorlauf).mkv", True)):
        note.write_text(json.dumps({"label": "a", "pre": pre}))
        assert ("pre" in ownrec._told(str(note))) is known


# ------------------------------------------------------------------ what is said
@real
@pytest.mark.parametrize("why, sentence", [("encoder", "Die Grafikkarte kann dieses Bild nicht aufnehmen."), ("card", "Die Aufnahme ist abgebrochen."),
                                           ("wide", "breiter als 4096 Punkte"), ("window", "Kein Bild von DBD."), ("windows", "Media Foundation")])
def test_a_round_that_cannot_be_recorded_is_told_in_words(own, why, sentence):
    t = own()
    t.after("game", True)
    t.behave(trouble="encoder" if why == "wide" else why)
    t.window.width = 5120 if why == "wide" else 64
    t.after("start", dict(ROUND, t=time.time()))
    assert sentence in t.recorder.status and t.recorder.active is None and t.parts() == []
    t.after("stop", {})
    [lost] = t.told("lost")
    assert lost.startswith("Die Runde wurde nicht aufgenommen: ") and sentence in lost


def test_a_game_without_a_window_yet_is_waited_for_and_told_only_when_it_stays_so(own, monkeypatch, tmp_path):
    t = Own(own.folder, "")
    t.window, now = None, [1000.0]
    monkeypatch.setattr(obsrec.time, "time", lambda: now[0])
    t.after("game", True)
    assert t.recorder.status == "Wartet auf DBD" and t.told("warn") == [] and t.recorder.obs_ready is None
    t.after("poll")
    [d] = [d for k, d in test_obsrec._drain(t.posted) if k == "obs_status"]
    assert not d["connected"] and d["error"] == "" and app_recordings.rec_card_text(d, own=True)[0] == "Wartet auf DBD"
    now[0] += obsrec.WINDOW_LOOK_S - 1
    t.recorder._recheck()
    assert t.recorder._next_check > now[0]
    now[0] += obsrec.WINDOW_WAIT_S
    t.recorder._recheck()
    [said] = t.told("warn")
    assert said == "Aufnahme nicht möglich: Kein Bild von DBD. Stelle in DBD unter Grafik „Fenster-Vollbild“ ein." and t.recorder.obs_ready is False
    now[0] += 2 * obsrec.RECHECK_S
    t.recorder._recheck()
    assert t.told("warn") == []                                                  # once
    t.after("poll")
    [d] = [d for k, d in test_obsrec._drain(t.posted) if k == "obs_status"]
    assert d["error"] == "window"
    t.window = types.SimpleNamespace(hwnd=5, width=64)
    now[0] += 2 * obsrec.RECHECK_S
    t.recorder._recheck()
    assert t.recorder.status == "Bereit" and t.recorder.obs_ready is True
    t.after("game", False)
    assert t.recorder.status == ""


def test_as_administrator_it_is_told_at_once(own, monkeypatch):
    monkeypatch.setattr(ownrec, "elevated", lambda: True)
    t = Own(own.folder, "", instant=True)
    t.after("game", True)
    assert t.told("warn") == ["Aufnahme nicht möglich: Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten."]
    t.after("clip", {})
    assert t.told("clip") == ["Fog Scout läuft als Administrator, so nimmt es nicht auf. Bitte normal starten."]


@real
@pytest.mark.parametrize("silent, code, sentence", [("discord", "", "Discord fehlt in der Aufnahme"), ("pc", ownproc.TWO_DISCORDS, "Zwei Discord-Programme"),
                                                    ("mic", "x 0x1", "Das Mikrofon fehlt")])
def test_a_missing_sound_is_told_once_for_each_game(own, silent, code, sentence):
    t = own(discord=True)
    t.behave(silent=silent, code=code)
    t.after("game", True)
    for _game in range(2):
        t.after("start", dict(ROUND, t=time.time()))
        t.until(lambda: len(t.source._running.sounds) == 3)
        t.told()
        t.look(), t.look()
        [said] = t.told("warn")
        assert sentence in said and t.recorder.status == "Nimmt die Runde auf"
        t.after("stop", {})
        t.after("game", False)
        t.after("game", True)


def test_every_kind_has_a_sentence_and_none_leads_to_the_game_capture():
    with open(os.path.join(ROOT, "fogscout", "ownproc.py"), encoding="utf-8") as fh:
        text = fh.read()
    kinds = set(re.findall(r'(?:Trouble|step)\("(\w+)"', text)) | {"full", "folder", "card"} | {"admin", "window", "wide", "crashed", "killed", "join", "pause", "buffer"}
    assert kinds - {"internal"} <= set(obsrec.OWN_CAUSES) and "internal" in obsrec.OWN_CAUSES
    assert not [s for s in obsrec.OWN_CAUSES.values() if "Spielaufnahme" in s or "OBS" in s or "Behaviour" in s or "Anti-Cheat" in s]


def test_only_the_confirmed_choice_of_the_user_makes_the_program_use_it():
    """One place makes it and one tells the recorder, both behind obsrec.own_wanted (test_own_recording_choice: what that says)."""
    found = []
    for name in os.listdir(os.path.join(ROOT, "fogscout")):
        if not name.endswith(".py"):
            continue
        with open(os.path.join(ROOT, "fogscout", name), encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
            for n in [n for n in ast.walk(fn) if isinstance(n, ast.Call)]:
                call = ast.unparse(n.func)
                if call.endswith("OwnSource") or call.endswith("recorder.use"):
                    found.append((name, fn.name, call, "own_wanted" in ast.unparse(fn)))
    assert sorted(found) == [("app_settings.py", "_rec_use", "OwnSource", True), ("app_settings.py", "_rec_use", "self.recorder.use", True)]


# ------------------------------------------------------------------ the cut itself
def film(path, fragments=20, pictures=6, key=30, scale=60000):
    """A picture part in Windows' shape whose pictures say their number."""
    def box(kind, *content):
        data = b"".join(content)
        return struct.pack(">I4s", len(data) + 8, kind) + data
    mdhd = box(b"mdhd", struct.pack(">IIIIII", 0, 0, 0, scale, 0, 0))
    data = box(b"ftyp", b"x") + box(b"moov", box(b"trak", box(b"mdia", mdhd)))
    n = 0
    for f in range(fragments):
        rows = [(1000, 4, 0 if i % key == 0 else 0x10000, 0) for i in range(n, n + pictures)]
        data += owncut._fragment(f + 1, rows, len(data)) + b"".join(struct.pack(">I", i) for i in range(n, n + pictures))
        n += pictures
    path.write_bytes(data)
    return data


def numbers_in(path) -> list:
    data = path.read_bytes()
    f = owncut.Film(str(path))
    return [struct.unpack_from(">I", data, at + 4 * i)[0] for _w, pictures, at in f.fragments for i in range(len(pictures))]


@pytest.mark.parametrize("begin, end, first, last", [(0.0, 9.0, 0, 119), (0.6, 1.0, 30, 59), (0.49, 1.05, 0, 62), (1.9, 2.0, 90, 119), (-3.0, 0.1, 0, 5)])
def test_a_cut_begins_with_a_key_picture_and_ends_on_the_picture(tmp_path, begin, end, first, last):
    film(tmp_path / "a")
    n, at = owncut.Film(str(tmp_path / "a")).write(str(tmp_path / "b"), begin, end)
    assert numbers_in(tmp_path / "b") == list(range(first, last + 1)) and (n, at) == (last - first + 1, first / 60)
    data = (tmp_path / "b").read_bytes()
    for k, a, e in owncut._boxes(data):                       # where each fragment says its pictures are, there they are
        if k == b"moof":
            place, _e = owncut._inside(data, k, b"traf", b"tfhd") if a == 8 else (None, None)
            assert place is None or struct.unpack_from(">Q", data, place + 8)[0] == e + 8


def test_a_growing_film_is_read_on_and_half_a_fragment_waits(tmp_path):
    data = film(tmp_path / "a")
    (tmp_path / "a").write_bytes(data[:-3])
    f = owncut.Film(str(tmp_path / "a"))
    assert len(f.fragments) == 19 and f.seconds == pytest.approx(1.9)
    (tmp_path / "a").write_bytes(data)
    assert f.grow() is f and len(f.fragments) == 20 and f.seconds == pytest.approx(2.0)


def test_another_kind_of_film_or_sound_is_refused(tmp_path):
    data = film(tmp_path / "a")
    (tmp_path / "a").write_bytes(data.replace(struct.pack(">I", owncut.SHAPE), struct.pack(">I", 0x701), 1))
    with pytest.raises(ValueError):
        owncut.Film(str(tmp_path / "a"))
    (tmp_path / "s").write_bytes(b"RIFF" * 10)
    with pytest.raises(ValueError):
        owncut.write_sound(str(tmp_path / "s"), str(tmp_path / "t"), 0, 1)


def test_sound_is_cut_at_its_frames(tmp_path):
    def frame(n):
        size = 7 + 3
        return bytes((0xff, 0xf1, 0x4c, 0x80 | size >> 11, size >> 3 & 0xff, (size & 7) << 5 | 0x1f, 0xfc)) + bytes((n, n, n))
    (tmp_path / "s").write_bytes(b"".join(map(frame, range(100))) + frame(0)[:5])
    owncut.write_sound(str(tmp_path / "s"), str(tmp_path / "t"), 10 * 1024 / 48000, 20 * 1024 / 48000)
    assert (tmp_path / "t").read_bytes() == b"".join(map(frame, range(10, 20)))
    owncut.write_sound(str(tmp_path / "s"), str(tmp_path / "none"), 50.0, 60.0)
    assert not (tmp_path / "none").exists()
    with pytest.raises(FileExistsError):                      # nothing is ever written over
        owncut.write_sound(str(tmp_path / "s"), str(tmp_path / "t"), 0, 1)
