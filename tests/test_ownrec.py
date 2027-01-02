"""FSC-0099: Fog Scout's side of its own recording, with a stand-in for the process: a small Python program that says what the
real one says. No test waits for a certain time to pass; a deadline that must run out is set to almost nothing."""
import array
import os
import re
import subprocess
import sys
import types

import pytest

from fogscout import obsrec, ownproc, ownrec
from fogscout.obsrec import NotThere, Refused

LONG = 120.0

CHILD = r'''
import json, os, sys, time
mode = sys.argv[1]
def say(state, **more): print(json.dumps({"state": state, **more}), flush=True)
def lines():
    for line in sys.stdin: yield json.loads(line)
told = lines()
order = next(told)
with open(order["base"] + ".order", "a") as fh: fh.write(json.dumps(order) + "\n")
for name in ["picture", "pc"]: open(f"{order['base']}.{name}.part", "wb").write(b"x" * 100)
say("step", name="encoder")
print("not a message", flush=True)
if mode == "never ready": time.sleep(600)
if mode == "no encoder":
    say("error", kind="encoder", detail=""); say("finished", why="encoder", whole=False, pictures=0); sys.exit()
if mode == "dies at once": os._exit(3)
say("ready", width=2, height=2)
first = next(told, None)
if not first or first["do"] != "start":
    say("finished", why="stop" if first else "parent", whole=False, seconds=0.0, pictures=0); sys.exit()
if mode == "no picture":
    say("error", kind="window", detail=""); say("finished", why="window", whole=False, pictures=0); sys.exit()
if mode == "says nothing": time.sleep(600)
say("running", seconds=0.0, pictures=0, missing=0, bytes=0)
say("running", seconds=1.0, pictures=61, missing=0, bytes=200)
if mode == "dies": os._exit(3)
if mode == "hangs": time.sleep(600)
if mode == "window closed":
    say("finished", why="window", whole=True, seconds=1.0, pictures=61, missing=0); sys.exit()
next(told, None)
say("finished", why="stop", whole=True, seconds=1.0, pictures=61, missing=0)
if mode == "stays": time.sleep(600)
'''


@pytest.fixture
def source(tmp_path, monkeypatch):
    """make(mode) -> (source, connection, folder); every process it started is over at the end."""
    monkeypatch.setattr(ownrec, "READY_S", LONG)
    monkeypatch.setattr(ownrec, "START_S", LONG)
    monkeypatch.setattr(ownrec, "STOP_S", LONG)
    monkeypatch.setattr(ownrec, "EXIT_S", LONG)
    monkeypatch.setattr(ownrec, "STUCK_S", LONG)
    monkeypatch.setattr(ownrec, "elevated", lambda: False)     # GitHub's Windows runs tests as administrator
    joined = []

    def join(base, pictures=None, stop=None, told=None):
        joined.append((base, pictures))
        told[:] = ("mix", "pc", "mic")
        return base + ".mkv"
    monkeypatch.setattr(ownrec, "join", join)
    script = tmp_path / "child.py"
    script.write_text(CHILD, encoding="utf-8")
    folder = tmp_path / "recordings"
    folder.mkdir()
    made = []

    def make(mode, window=5, **options):
        find = lambda: types.SimpleNamespace(hwnd=window) if window else None      # noqa: E731
        s = ownrec.OwnSource(find, args=[sys.executable, str(script), mode], **options)
        made.append(s)
        return s, s.open() if window else None, str(folder)
    make.joined, make.folder = joined, folder
    yield make
    for s in made:
        if s._running and not s._running.over():
            s._running.kill()


def left(folder):
    return sorted(f for f in os.listdir(folder) if not f.endswith(".order"))


def reached(s, state):
    assert s._running.wait(lambda: s._running.state == state, LONG)


def test_a_recording_from_start_to_file(source):
    s, c, folder = source("good", discord=True)
    assert s.status() == {"state": ""}
    assert s.ready(c, folder) is True
    assert s.status()["state"] == ownrec.READY
    s.start(c)
    c.close()                                                  # the connection of the start: the recording goes on
    assert s._running.wait(lambda: s._running.numbers.get("pictures") == 61, LONG)
    status = s.status()
    assert (status["state"], status["seconds"], status["stuck"]) == (ownrec.RUNNING, 1.0, False)
    out = s.stop(s.open(), {})
    assert source.joined == [(out[:-4], 61)] and os.path.dirname(out) == folder
    assert s.status() == {"state": ""} and s.stop() == ""      # only once
    order = next(f for f in os.listdir(folder) if f.endswith(".order"))
    text = (source.folder / order).read_text()
    assert '"window": 5' in text and '"discord": true' in text and '"mic": false' in text


def test_there_is_never_a_second_one(source):
    s, c, folder = source("good")
    assert s.ready(c, folder)
    first = s._running
    assert s.ready(s.open(), folder) is False
    s.start(c)
    assert s.ready(s.open(), folder) is False and s._running is first


def test_without_the_game_nothing_is_started(source):
    s, _c, folder = source("good", window=None)
    with pytest.raises(NotThere) as e:
        s.open()                                               # already when it is looked whether it could
    assert str(e.value) == "window"
    with pytest.raises(NotThere):
        s.ready(ownrec.Connection(s, None), folder)
    assert s.status() == {"state": ""} and os.listdir(folder) == []


def test_never_as_administrator(source, monkeypatch):
    s, c, folder = source("good")
    monkeypatch.setattr(ownrec, "elevated", lambda: True)
    for ask in (s.open, lambda: s.ready(c, folder)):
        with pytest.raises(NotThere) as e:
            ask()
        assert str(e.value) == "admin"
    assert s.status() == {"state": ""} and os.listdir(folder) == []


@pytest.mark.parametrize("mode, why", [("no encoder", "encoder"), ("dies at once", "crashed")])
def test_what_cannot_begin_says_why_and_leaves_nothing(source, mode, why):
    s, c, folder = source(mode)
    with pytest.raises(NotThere) as e:
        s.ready(c, folder)
    assert str(e.value) == why and left(folder) == []
    orders = [(source.folder / f).read_text().count("\n") for f in os.listdir(folder)]
    assert orders == [1]                                       # once more would not help


def test_a_preparation_that_hangs_is_ended_and_tried_once_more(source, monkeypatch):
    monkeypatch.setattr(ownrec, "STUCK_S", -1.0)
    s, c, folder = source("never ready")
    seen, kill = [], ownrec.Process.kill
    monkeypatch.setattr(ownrec.Process, "wait", lambda p, reached, seconds, wait=ownrec.Process.wait:
                        wait(p, reached, seconds if seconds != ownrec.READY_S else 0.01))
    monkeypatch.setattr(ownrec, "READY_S", 60.5)
    monkeypatch.setattr(ownrec.Process, "kill", lambda p: (seen.append(s.status()["stuck"]), kill(p)))
    with pytest.raises(NotThere) as e:
        s.ready(c, folder)
    assert str(e.value) == "killed" and seen == [True, True] and left(folder) == []


def test_a_start_without_a_picture_is_refused(source):
    s, c, folder = source("no picture")
    assert s.ready(c, folder)
    with pytest.raises(Refused) as e:
        s.start(c)
    assert str(e.value) == "window" and left(folder) == []
    assert s.ready(s.open(), folder)                           # the way is free again


def test_a_start_without_an_answer_is_ended_and_its_files_stay(source, monkeypatch):
    """Nobody knows whether it had begun: what there is of it is not thrown away."""
    s, c, folder = source("says nothing")
    assert s.ready(c, folder)
    monkeypatch.setattr(ownrec, "START_S", 0.01)
    with pytest.raises(Refused):
        s.start(c)
    assert s._running.over() and len(left(folder)) == 2


@pytest.mark.parametrize("mode", ["dies", "window closed"])
def test_one_that_was_over_before_anybody_looked_still_has_its_file(source, monkeypatch, mode):
    """It began and ended while the thread that started it had no turn."""
    s, c, folder = source(mode)
    assert s.ready(c, folder)
    p, wait = s._running, ownrec.Process.wait

    def late(self, reached, seconds):
        assert wait(self, self.over, LONG)
        return wait(self, reached, seconds)
    monkeypatch.setattr(ownrec.Process, "wait", late)
    s.start(c)
    assert p.over() and len(left(folder)) == 2
    c.close()
    assert s.stop() and len(source.joined) == 1 and len(left(folder)) == 2


def test_what_was_prepared_and_not_begun_ends_with_its_connection(source):
    s, c, folder = source("good")
    assert s.ready(c, folder)
    p = s._running
    c.close()
    assert (p.why, p.began, p.finished) == ("stop", False, True)     # told to stop: it did not take that for a start
    assert s.status() == {"state": ""} and left(folder) == []


@pytest.mark.parametrize("mode, why, pictures", [("dies", "crashed", None), ("window closed", "window", 61)])
def test_one_that_ended_by_itself_still_gives_its_file(source, mode, why, pictures):
    s, c, folder = source(mode)
    assert s.ready(c, folder)
    s.start(c)
    reached(s, ownrec.OVER)
    assert s.status()["why"] == why and not s.status()["stuck"]
    assert s.stop() and source.joined[0][1] == pictures        # after a crash nobody knows how many there are


def test_one_that_hangs_is_told_and_ended_at_the_stop(source, monkeypatch):
    s, c, folder = source("hangs")
    assert s.ready(c, folder)
    s.start(c)
    assert not s.status()["stuck"]
    s._running._heard -= LONG + 1                              # so long ago
    assert s.status()["stuck"]
    monkeypatch.setattr(ownrec, "STOP_S", 0.01)
    assert s.stop() and source.joined[0][1] is None and not s.status()["state"]


def test_a_process_that_said_everything_and_stays_is_ended(source, monkeypatch):
    s, c, folder = source("stays")
    assert s.ready(c, folder)
    s.start(c)
    kept = s._running
    monkeypatch.setattr(ownrec, "STOP_S", 0.0)                 # its pipe stays open: only the kill ends it
    assert s.stop()
    assert kept.over()


def test_ending_with_the_program_joins_nothing(source):
    s, c, folder = source("good")
    assert s.ready(c, folder)
    s.start(c)
    assert s.stop_beside({}, LONG) == "" and s._running.over() and source.joined == []
    assert len(left(folder)) == 2                              # the next start joins them


def test_the_command_is_fog_scout_itself(monkeypatch):
    args = ownrec.command()
    assert args[-3:] == ["-m", "fogscout", "--own-recording"] and os.path.isfile(args[0])
    monkeypatch.setattr(ownrec, "frozen", lambda: True)
    assert ownrec.command() == [sys.executable, "--own-recording"]


def test_no_name_is_used_twice(source, monkeypatch):
    monkeypatch.setattr(ownrec.time, "strftime", lambda _f: "2026-12-30 14-00-00")
    s, c, folder = source("good")
    (source.folder / "2026-12-30 14-00-00.mkv").write_bytes(b"")
    (source.folder / "2026-12-30 14-00-00 (2).pc.part").write_bytes(b"")
    assert s.ready(c, folder)
    assert os.path.basename(s._running.base) == "2026-12-30 14-00-00 (3)"


# ------------------------------------------------------------------ one file
def said(kind, *counts):
    text = {"read": "  Input stream #{0}:0 (x): {1} packets read (9 bytes); \n", "written": "  Output stream #0:{0} (x): {1} packets muxed (9 bytes); \n"}
    return "".join(text[kind].format(i, n) for i, n in enumerate(counts)).encode()


@pytest.fixture
def base(tmp_path):
    for name in ("picture", "pc", "mic"):
        (tmp_path / f"r.{name}.part").write_bytes(b"x")
    (tmp_path / "r.discord.part").write_bytes(b"")             # a crash before its first block
    return str(tmp_path / "r")


def fake_ffmpeg(monkeypatch, joined, reread, codes=(0, 0)):
    """Every try to join says ``joined``, every look at the file ``reread``."""
    calls = []

    def run(args, timeout=None, stop=None):
        calls.append(args)
        if args[-2] != "matroska":
            return codes[1], reread
        with open(args[-1], "xb") as fh:
            fh.write(b"mkv")
        return codes[0], joined
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    return calls


def test_the_parts_go_only_when_all_of_them_is_in_the_file(base, tmp_path, monkeypatch):
    calls, told = fake_ffmpeg(monkeypatch, said("read", 61, 48, 48) + said("written", 61, 50, 48, 48), said("written", 61, 50, 48, 48)), []
    assert ownrec.join(base, 61, told=told) == base + ".mkv" and told == ["mix", "pc", "mic"]
    assert os.listdir(tmp_path) == ["r.mkv"]
    assert [a for a in calls[0] if a.startswith("title=")] == ["title=Fog Scout: mix", "title=Fog Scout: pc", "title=Fog Scout: mic"]
    assert "copy" in calls[0] and "[1:a][2:a]amix=inputs=2:normalize=0[mix]" in calls[0]


def test_what_cannot_be_mixed_is_kept_without_the_mix(base, tmp_path, monkeypatch):
    """The recording comes first: the mix is an extra."""
    answers = [(1, b"Error while decoding")] * len(ownrec.MIXERS) + [(0, said("read", 61, 48, 48) + said("written", 61, 48, 48)), (0, said("written", 61, 48, 48))]
    calls, told = [], []

    def run(args, timeout=None, stop=None):
        calls.append(args)
        if args[-2] == "matroska":
            with open(args[-1], "xb") as fh:
                fh.write(b"mkv")
        return answers[len(calls) - 1]
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    assert ownrec.join(base, 61, told=told) == base + ".mkv" and told == ["pc", "mic"] and len(calls) == len(answers)
    assert os.listdir(tmp_path) == ["r.mkv"] and not any("amix" in a for a in calls[-2])


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("encoder", ownrec.MIXERS)
def test_the_mix_is_not_late(tmp_path, monkeypatch, encoder):
    """A noise of 20 ms each half second: in the mix it stands where it stands in the track, to 5 ms."""
    monkeypatch.setattr(ownrec, "MIXERS", (encoder,))
    base, make = str(tmp_path / "r"), [obsrec.ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i"]
    assert obsrec._run([*make, "testsrc=s=64x64:r=60:d=4", "-g", "60", "-pix_fmt", "yuv420p", "-movflags",
                        "frag_keyframe+empty_moov+default_base_moof", "-f", "mp4", ownproc.part_path(base, "picture")])[0] == 0
    for name, wave in (("pc", r"sin(2*PI*1500*t)*lt(mod(t-0.37\,0.5)\,0.02)*gt(t\,0.37)"), ("mic", "0")):
        assert obsrec._run([*make, f"aevalsrc='{wave}':s=48000:d=4", "-ac", "2", "-f", "adts", ownproc.part_path(base, name)])[0] == 0
    out = ownrec.join(base, 240)

    def begins(track):
        raw = subprocess.run([obsrec.ffmpeg_exe(), "-v", "error", "-i", out, "-map", f"0:a:{track}", "-af", "aresample=async=1:first_pts=0", "-ac", "1",
                              "-f", "s16le", "-"], stdout=subprocess.PIPE, check=True).stdout
        loud = [i for i, x in enumerate(array.array("h", raw)) if abs(x) > 6000]
        return [i / 48000 for i, before in zip(loud, [-9999] + loud) if i - before > 4800]
    mix, track = begins(0), begins(1)
    assert len(mix) == len(track) >= 7 and max(abs(a - b) for a, b in zip(mix, track)) < 0.005


def test_windows_encoder_writes_the_mix_and_ffmpegs_where_that_fails(base, tmp_path, monkeypatch):
    """FSC-0138: the mix took three times as long as everything else of it."""
    monkeypatch.setattr(ownrec, "MIXERS", ("aac_mf", "aac"))
    whole = said("read", 61, 48, 48) + said("written", 61, 50, 48, 48), said("written", 61, 50, 48, 48)
    calls, told = fake_ffmpeg(monkeypatch, *whole), []
    assert ownrec.join(base, 61, told=told) and told == ["mix", "pc", "mic"] and [a[a.index("-c:a:0") + 1] for a in calls[:-1]] == ["aac_mf"]
    os.rename(base + ".mkv", tmp_path / "first")
    for name in ("picture", "pc", "mic"):
        (tmp_path / f"r.{name}.part").write_bytes(b"x")
    calls, ok = fake_ffmpeg(monkeypatch, *whole), obsrec._run
    monkeypatch.setattr(obsrec, "_run", lambda args, **k: (ok(args, **k), (1, b"Error while opening encoder"))[1] if "aac_mf" in args else ok(args, **k))
    assert ownrec.join(base, 61, told=told) and told == ["mix", "pc", "mic"] and [a[a.index("-c:a:0") + 1] for a in calls[:-1]] == ["aac_mf", "aac"]
    assert sorted(os.listdir(tmp_path)) == ["first", "r.mkv"]


def test_one_track_is_never_mixed(base, monkeypatch):
    os.remove(ownproc.part_path(base, "mic"))
    calls, told = fake_ffmpeg(monkeypatch, b"", b"", (1, 0)), []
    with pytest.raises(Refused):
        ownrec.join(base, 61, told=told)
    assert len(calls) == 1 and "-c:a:0" not in calls[0]


def test_one_that_is_broken_off_is_not_tried_again(base, tmp_path, monkeypatch):
    calls = fake_ffmpeg(monkeypatch, b"", b"", (1, 0))
    with pytest.raises(Refused):
        ownrec.join(base, 61, stop=lambda: True)
    assert len(calls) == 1 and "r.picture.part" in os.listdir(tmp_path)


def test_a_part_that_came_meanwhile_stays(base, tmp_path, monkeypatch):
    calls = fake_ffmpeg(monkeypatch, said("read", 61, 48, 48) + said("written", 61, 50, 48, 48), said("written", 61, 50, 48, 48))
    os.remove(tmp_path / "r.discord.part")
    run = obsrec._run

    def meanwhile(args, **more):
        (tmp_path / "r.discord.part").write_bytes(b"another one's")
        return run(args, **more)
    monkeypatch.setattr(obsrec, "_run", meanwhile)
    assert ownrec.join(base, 61) and len(calls) == 2
    assert sorted(os.listdir(tmp_path)) == ["r.discord.part", "r.mkv"]


@pytest.mark.parametrize("joined, reread, codes, pictures", [
    (said("read", 61, 48, 48) + said("written", 61, 48, 47), said("written", 61, 48, 47), (0, 0), 61),      # lost at the joining
    (said("read", 61, 48, 48) + said("written", 61, 48, 48), said("written", 61, 48, 40), (0, 0), 61),      # not read back
    (said("read", 61, 48, 48) + said("written", 61, 48, 48), b"", (0, 1), 61),
    (said("read", 60, 48, 48) + said("written", 60, 48, 48), said("written", 60, 48, 48), (0, 0), 61),      # fewer than recorded
    (said("read", 61, 48) + said("written", 61, 48), said("written", 61, 48), (0, 0), 61),                  # a track is missing
    (b"No space left on device", b"", (1, 0), None)])
def test_otherwise_they_stay(base, tmp_path, monkeypatch, joined, reread, codes, pictures):
    fake_ffmpeg(monkeypatch, joined, reread, codes)
    with pytest.raises(Refused):
        ownrec.join(base, pictures)
    assert sorted(os.listdir(tmp_path)) == ["r.discord.part", "r.mic.part", "r.pc.part", "r.picture.part"]


def test_a_file_that_is_there_is_never_replaced(base, tmp_path, monkeypatch):
    (tmp_path / "r.mkv").write_bytes(b"someone's")
    fake_ffmpeg(monkeypatch, said("read", 5, 5, 5) + said("written", 5, 6, 5, 5), said("written", 5, 6, 5, 5))
    assert ownrec.join(base) == base + " (2).mkv"
    assert (tmp_path / "r.mkv").read_bytes() == b"someone's"


def test_without_ffmpeg_or_a_picture(base, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    with pytest.raises(Refused):
        ownrec.join(base)
    os.remove(ownproc.part_path(base, ownproc.PICTURE))
    assert ownrec.join(base) == "" and ownrec.join(str(tmp_path / "none")) == ""


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("cut", [0, 700])
def test_the_real_ffmpeg_makes_one_file_of_them(tmp_path, cut):
    """Also of files that end in the middle of something, as after a hard end."""
    base = str(tmp_path / "2026-12-30 14-00-00")
    picture, pc = ownproc.part_path(base, "picture"), ownproc.part_path(base, "pc")
    make = [obsrec.ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i"]
    assert obsrec._run([*make, "testsrc=s=64x64:r=60:d=3", "-g", "60", "-pix_fmt", "yuv420p", "-movflags",
                        "frag_keyframe+empty_moov+default_base_moof", "-f", "mp4", picture])[0] == 0
    assert obsrec._run([*make, "sine=f=440:r=48000:d=3", "-f", "adts", pc])[0] == 0
    for path in (picture, pc) if cut else ():
        with open(path, "r+b") as fh:
            fh.truncate(os.path.getsize(path) - cut)
    out = ownrec.join(base, None if cut else 180)
    assert out == base + ".mkv" and os.listdir(tmp_path) == [os.path.basename(out)]
    assert obsrec.audio_tracks(out) == 1 and 1.5 < obsrec.media_duration(out) < 3.2


@pytest.mark.skipif(obsrec.ffmpeg_exe() is None, reason="imageio-ffmpeg not installed")
@pytest.mark.parametrize("encoder", ownrec.MIXERS)
@pytest.mark.parametrize("tones", [{"pc": 300, "discord": 1000, "mic": 3000}, {"pc": 300, "mic": 3000}], ids=["three", "two"])
def test_every_player_hears_all_voices_on_the_first_track(tmp_path, monkeypatch, encoder, tones):
    """Test round 1.65: Discord and the microphone lay on tracks that no other player plays. FSC-0138: whoever writes the mix; what was
    not recorded is not in it."""
    monkeypatch.setattr(ownrec, "MIXERS", (encoder,))
    base = str(tmp_path / "r")
    make = [obsrec.ffmpeg_exe(), "-v", "error", "-f", "lavfi", "-i"]
    assert obsrec._run([*make, "testsrc=s=64x64:r=60:d=2", "-g", "60", "-pix_fmt", "yuv420p", "-movflags",
                        "frag_keyframe+empty_moov+default_base_moof", "-f", "mp4", ownproc.part_path(base, "picture")])[0] == 0
    for name, hertz in tones.items():
        assert obsrec._run([*make, f"sine=f={hertz}:r=48000:d=2", "-ac", "2", "-f", "adts", ownproc.part_path(base, name)])[0] == 0
    told = []
    out = ownrec.join(base, 120, told=told)
    assert told == ["mix", *tones] and obsrec.audio_tracks(out) == len(told)

    def loud(track, hertz):
        said = obsrec._run([obsrec.ffmpeg_exe(), "-hide_banner", "-i", out, "-map", f"0:a:{track}", "-af",
                            f"bandpass=f={hertz}:w=50,volumedetect", "-f", "null", "-"])[1]
        return float(re.search(rb"mean_volume: (-?[\d.]+) dB", said)[1])
    for track, name in enumerate(told):
        heard = {n for n, hertz in {"pc": 300, "discord": 1000, "mic": 3000}.items() if loud(track, hertz) > -35}
        assert heard == (set(tones) if name == "mix" else {name})


def test_what_is_thrown_away_is_silent_at_once():
    """Its "start" may still be in the line before the "stop": the game's process would be asked for after its sound was switched off."""
    p, said = object.__new__(ownrec.Process), []
    p.tracks, p.tell, p.wait, p.over, p.base, p.began = ("dbd", "mic"), said.append, lambda *_a: True, lambda: True, "", True
    p.throw_away()
    assert p.unwanted and said == [{"do": "mute", "track": "dbd"}, {"do": "mute", "track": "mic"}, {"do": "stop"}]
