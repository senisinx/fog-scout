"""FSC-0021 (TASK-004): the points that had to be mended before the merge, each at the way the program goes – a simulated OBS
and Google, real ffmpeg. The number in a test's name is the point's; 1 and 5 are in test_upload_editor.py. Cases marked
"control" passed before as well: they hold what must not change."""
import json
import os
import subprocess
import threading
import time
import types

import pytest

from fogscout import obsrec
from fogscout import ytupload as yt
from test_obsrec import FakeObs, _drain, _recorder
from test_ytupload import ALL, FF, _half_sent, _heard, _sent, _Sound, needs_ffmpeg
import test_ytupload

fake, five_tracks = test_ytupload.fake, test_ytupload.five_tracks
DISCORD = obsrec.AUDIO_APPS["discord"][0]


# ------------------------------------------------------------------ OBS
@pytest.fixture
def obs(tmp_path):
    o = FakeObs(record_dir=str(tmp_path), replay=True)
    o.start()
    yield o
    o.stop()


@pytest.fixture
def clock(monkeypatch):
    """``clock(seconds)``: that much later (time.monotonic)."""
    real, ahead = time.monotonic, [0.0]
    monkeypatch.setattr(time, "monotonic", lambda: real() + ahead[0])

    def later(seconds):
        ahead[0] += seconds
    return later


def _audio(r):
    c = r._client()
    try:
        return r._audio(c)
    finally:
        c.close()


def _set_up(obs, folder, **kw):
    kw.setdefault("pre", False)
    r, posted = _recorder(obs, str(folder), instant=True, clip_s=45, **kw)
    _audio(r)
    return r, posted


def _route(obs, name, *on):
    obs.inputs[name]["tracks"] = {str(n): n in on for n in range(1, 7)}


def _begin(r):
    r._begin({"t": 100.0, "label": "Coal Tower", "role": "killer"})
    assert r.active is not None


def _tracks_of_a_round(r, folder, between=lambda: None):
    _begin(r)
    between()
    r._finish({})
    return obsrec.load_index(str(folder))[-1].extra.get("tracks", 0)


def _answers(monkeypatch, **by_kind):
    """OBS answers these requests otherwise: ``kind=function(data) -> answer`` (or it raises)."""
    real = obsrec.ObsClient.request

    def request(self, kind, data=None):
        return by_kind[kind](data) if kind in by_kind else real(self, kind, data)
    monkeypatch.setattr(obsrec.ObsClient, "request", request)


def test_2_a_source_of_ours_on_another_track_too_is_seen(obs, tmp_path):
    r, _posted = _set_up(obs, tmp_path)
    assert _tracks_of_a_round(r, tmp_path) == 31                             # control
    _route(obs, DISCORD, 1, 2, 3)                                            # by hand, in OBS: Discord on the game's track
    assert _tracks_of_a_round(r, tmp_path) == 0
    _route(obs, DISCORD, 1, 3)
    assert _tracks_of_a_round(r, tmp_path) == 31
    assert _tracks_of_a_round(r, tmp_path, between=lambda: _route(obs, DISCORD, 1, 2, 3)) == 0


def test_2_a_source_of_ours_that_does_not_answer_is_not_known(obs, tmp_path, monkeypatch):
    r, _posted = _set_up(obs, tmp_path)
    real = obsrec.ObsClient.request

    def request(self, kind, data=None):
        if kind == "GetInputAudioTracks" and data["inputName"] == DISCORD:
            raise obsrec.ObsError("gone", 600)                               # taken out in OBS since
        return real(self, kind, data)
    monkeypatch.setattr(obsrec.ObsClient, "request", request)
    assert _tracks_of_a_round(r, tmp_path) == 0


@pytest.mark.parametrize("refused", ["SetInputAudioTracks", "GetInputList", "GetSpecialInputs", "GetProfileParameter"])
def test_2_a_set_up_that_failed_takes_the_word_of_the_one_before_back(obs, tmp_path, monkeypatch, refused):
    r, _posted = _set_up(obs, tmp_path)

    def no(_data):
        raise obsrec.ObsError("busy", 207)
    with monkeypatch.context() as m:
        _answers(m, **{refused: no})
        _audio(r)
    assert _tracks_of_a_round(r, tmp_path) == 0
    _audio(r)                                                                # control: the next one that works counts
    assert _tracks_of_a_round(r, tmp_path) == 31


def test_2_with_the_sound_left_to_the_user_nothing_is_known(obs, tmp_path):
    r, _posted = _set_up(obs, tmp_path)
    r.cfg.audio, r._game = False, True
    r._setup(quiet=True)
    assert _tracks_of_a_round(r, tmp_path) == 0


# ---- 4: the sound from before
def _ffmpeg(monkeypatch, seconds, streams=5):
    """ffmpeg as far as the recorder needs it: every video is ``seconds`` long (None: it does not say)."""
    def run(args, timeout=0, stop=None):
        if args[-2] == "-i":
            length = b"" if seconds is None else b"  Duration: 00:00:%05.2f, start: 0.0\n" % seconds
            return 1, length + b"".join(b"  Stream #0:%d: Audio: aac, 48000 Hz, stereo\n" % (n + 1) for n in range(streams))
        with open(args[-1], "wb") as f:
            f.write(b"\x1a\x45\xdf\xa3" + b"\0" * obsrec.MIN_FILE_BYTES)
        return 0, b""
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "_run", run)
    monkeypatch.setattr(obsrec, "_joined_whole", lambda *_a: True)
    monkeypatch.setattr(obsrec, "picture_check", lambda *_a: None)


def _f8(r, posted, folder):
    _drain(posted)
    r._instant_clip({"label": "Coal Tower"})
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    assert d["ok"] and obsrec.load_clips(obsrec.clips_dir(str(folder)))[-1].mix is d["mix"]
    return d["mix"]


def test_4_an_instant_clip_is_certain_once_the_buffer_holds_nothing_older(obs, tmp_path, monkeypatch, clock):
    _ffmpeg(monkeypatch, 20.0)
    r, posted = _set_up(obs, tmp_path)                                       # Discord came off the game's track just now
    assert _f8(r, posted, tmp_path) is False
    clock(15)
    assert _f8(r, posted, tmp_path) is False
    clock(15)
    assert _f8(r, posted, tmp_path) is True                                  # control
    _route(obs, DISCORD, 1, 2, 3)
    assert _f8(r, posted, tmp_path) is False
    _route(obs, DISCORD, 1, 3)
    assert _f8(r, posted, tmp_path) is False                                 # right again – the buffer is not
    clock(30)
    assert _f8(r, posted, tmp_path) is True


def test_4_a_set_up_that_changes_nothing_starts_no_new_wait(obs, tmp_path, monkeypatch, clock):
    """Control: every start of DBD sets OBS up again."""
    _ffmpeg(monkeypatch, 20.0)
    r, posted = _set_up(obs, tmp_path)
    clock(60)
    _audio(r)
    assert _f8(r, posted, tmp_path) is True


@pytest.mark.parametrize("change", ["moved", "failed", "tracks"])
def test_4_a_set_up_that_changes_something_starts_the_wait_anew(obs, tmp_path, monkeypatch, clock, change):
    _ffmpeg(monkeypatch, 20.0)
    r, posted = _set_up(obs, tmp_path)
    clock(60)
    if change == "moved":
        _route(obs, DISCORD, 1, 2, 3)                                        # put back by the next set-up
    elif change == "failed":
        with monkeypatch.context() as m:
            _answers(m, GetProfileParameter=lambda _d: (_ for _ in ()).throw(obsrec.ObsError("busy", 207)))
            _audio(r)
    else:
        obs.inputs["Spotify"] = {"muted": False}                             # new: on all six
    _audio(r)
    assert _f8(r, posted, tmp_path) is False
    clock(60)
    assert _f8(r, posted, tmp_path) is True


def test_4_a_buffer_of_unknown_length_is_not_certain(obs, tmp_path, monkeypatch, clock):
    _ffmpeg(monkeypatch, None)
    r, posted = _set_up(obs, tmp_path)
    clock(3600)
    assert _f8(r, posted, tmp_path) is False


@pytest.mark.parametrize("wait, seconds, merge, tracks", [
    (0, 20.0, True, 0),                                                      # the pre-roll is from before the set-up
    (60, None, True, 0),
    (60, 20.0, True, 31),                                                    # control
    (0, 20.0, False, 31),                                                    # control: the round's own file has none of it
])
def test_4_a_pre_roll_that_is_not_certain_makes_the_joined_round_uncertain(obs, tmp_path, monkeypatch, clock, wait, seconds,
                                                                          merge, tracks):
    _ffmpeg(monkeypatch, seconds)
    r, _posted = _set_up(obs, tmp_path, pre=True, merge=merge)
    clock(wait)
    seen = []                                                                # every version of the entry that was stored
    real = obsrec.save_index
    monkeypatch.setattr(obsrec, "save_index", lambda f, recs: (seen.append(recs[-1].extra.get("tracks", 0)), real(f, recs))[1])
    assert _tracks_of_a_round(r, tmp_path) == tracks
    [rec] = obsrec.load_index(str(tmp_path))
    assert bool(rec.pre) is not merge and set(seen) == {tracks}


def test_4_a_round_keeps_its_tracks_when_the_pre_roll_could_not_be_joined(obs, tmp_path, monkeypatch):
    """Control."""
    _ffmpeg(monkeypatch, 20.0)
    monkeypatch.setattr(obsrec, "merge_files", lambda *_a, **_k: False)
    r, _posted = _set_up(obs, tmp_path, pre=True, merge=True)
    assert _tracks_of_a_round(r, tmp_path) == 31 and obsrec.load_index(str(tmp_path))[0].pre


def test_4_a_set_up_that_moves_something_during_the_round_makes_it_uncertain(obs, tmp_path):
    r, _posted = _set_up(obs, tmp_path)

    def between():
        obs.inputs["Spotify"] = {"muted": False}                             # on the game's track for a while …
        _audio(r)                                                            # … until a changed setting sets OBS up
    assert _tracks_of_a_round(r, tmp_path, between) == 0


@pytest.mark.parametrize("manual", [False, True])
@pytest.mark.parametrize("change, tracks", [(True, 0), (False, 31)])
def test_4_a_set_up_in_the_same_tick_of_the_clock_as_the_start_counts(obs, tmp_path, monkeypatch, manual, change, tracks):
    """time.monotonic goes in steps of about 15 ms on Windows (Python 3.12). Control: one that changes nothing."""
    monkeypatch.setattr(time, "monotonic", lambda: 1000.0)
    r, _posted = _set_up(obs, tmp_path)
    if manual:
        r._manual_start({"label": "Coal Tower"})
    else:
        r._begin({"t": time.time(), "label": "Coal Tower"})
    assert r.active["tracks"] == 31
    if change:
        obs.inputs["Spotify"] = {"muted": False}
    _audio(r)
    r._finish({})
    assert obsrec.load_index(str(tmp_path))[-1].extra.get("tracks", 0) == tracks


# ---- 1: the answer to somebody who asked for the upload
def test_1_an_uncertain_clip_is_answered_in_the_window_when_it_was_asked_for(tmp_path):
    from fogscout.app_recordings import RecordingsTab
    from fogscout.app_youtube import YouTubeUpload

    class App(RecordingsTab, YouTubeUpload):
        _log = _clip_buttons = _yt_enqueue = lambda *_a, **_k: None
        _clip_uploadable = lambda *_a: True
        _clip_selected = lambda *_a: obsrec.Clip(file="a.mp4")

        def _inform(self, _title, text):
            told.append(text)
    told, app = [], App()
    failed = {"rel": "Clips/a.mp4", "kind": "clip", "why": yt.sound_unknown_text("clip")}
    app._youtube_event("failed", failed)
    assert told == []                                                        # it had gone into the queue by itself
    app._clip_youtube()
    app._youtube_event("failed", failed)
    assert len(told) == 1 and "nicht sicher" in told[0] and "Nur den hörbaren Ton hochladen" in told[0]


# ---- 13 (8/28): nothing to hear, as chosen
@pytest.mark.parametrize("streams", [0, 1, 5])
def test_13_an_instant_clip_without_any_source_is_certain(obs, tmp_path, monkeypatch, streams):
    """It is cut without sound, whatever the buffer has."""
    _ffmpeg(monkeypatch, 20.0, streams)
    r, posted = _set_up(obs, tmp_path, clip_sources=())
    assert _f8(r, posted, tmp_path) is True


@pytest.mark.parametrize("streams", [0, 1, 5])
def test_13_an_instant_clip_whose_sound_could_not_be_left_out_is_not(obs, tmp_path, monkeypatch, streams):
    """Control: not cut, the whole buffer is the clip – with the sound it has."""
    _ffmpeg(monkeypatch, 20.0, streams)
    look = obsrec._run
    monkeypatch.setattr(obsrec, "_run", lambda args, *a, **k: look(args, *a, **k) if args[-2] == "-i" else (1, b"failed"))
    r, posted = _set_up(obs, tmp_path, clip_sources=())
    assert _f8(r, posted, tmp_path) is False


# ---- 16: the look at the tracks never holds up the stop
def test_16_the_recording_is_stopped_before_anything_else_is_asked(obs, tmp_path):
    for n in range(6):
        obs.inputs[f"Quelle {n}"] = {"muted": False}
    r, _posted = _set_up(obs, tmp_path)
    _begin(r)
    del obs.requests[:]
    r._finish({})
    asked = [k for k, _d in obs.requests]
    assert asked.index("StopRecord") == 0
    assert obsrec.load_index(str(tmp_path))[-1].extra["tracks"] == 31


ODD = {"inputs null": ("GetInputList", {"inputs": None}), "no inputs": ("GetInputList", {}), "no input": ("GetInputList", {"inputs": []}),
       "text": ("GetInputList", {"inputs": "x"}), "texts": ("GetInputList", {"inputs": ["a", "b"]}), "a list": ("GetInputList", ["x"]),
       "tracks null": ("GetInputAudioTracks", {"inputAudioTracks": None}), "no tracks": ("GetInputAudioTracks", {}),
       "tracks a list": ("GetInputAudioTracks", {"inputAudioTracks": [True] * 6}), "a number": ("GetInputAudioTracks", 5),
       "profile": ("GetProfileParameter", None)}


@pytest.mark.parametrize("odd", ODD)
@pytest.mark.parametrize("when", ["start", "end"])
def test_16_an_odd_answer_starts_and_stops_the_recording_and_proves_nothing(obs, tmp_path, monkeypatch, odd, when):
    kind, answer = ODD[odd]
    r, _posted = _set_up(obs, tmp_path)
    if when == "end":
        _begin(r)
    with monkeypatch.context() as m:
        _answers(m, **{kind: lambda _d: answer})
        if when == "start":
            _begin(r)
        else:
            r._finish({})
    if when == "start":
        r._finish({})
    assert obs.recording is None and r.active is None and r._pending is None
    assert obsrec.load_index(str(tmp_path))[-1].extra.get("tracks", 0) == 0


def test_16_a_slow_obs_costs_a_fixed_time_not_one_per_source(obs, tmp_path, monkeypatch):
    for n in range(12):
        obs.inputs[f"Quelle {n}"] = {"muted": False}
    r, _posted = _set_up(obs, tmp_path)
    _begin(r)
    stopped, asked, real = [], [], FakeObs._send

    def slow(conn, obj):
        if obj.get("d", {}).get("requestType") == "GetInputAudioTracks":
            asked.append(1)
            time.sleep(0.5)
        if obj.get("d", {}).get("requestType") == "StopRecord":
            stopped.append(time.monotonic())
        real(conn, obj)
    monkeypatch.setattr(FakeObs, "_send", staticmethod(slow))
    begun = time.monotonic()
    r._finish({})
    # counted, not timed (a busy runner needed 4.3 s): asked until LOOK_S is over – one by one it would be all 12
    assert stopped[0] - begun < 1.0 and 1 <= len(asked) <= obsrec.LOOK_S / 0.5 + 1
    assert obsrec.load_index(str(tmp_path))[-1].extra.get("tracks", 0) == 0


def test_16_after_a_look_that_got_no_answer_the_recording_starts_all_the_same(obs, tmp_path, monkeypatch):
    obs.inputs["Spotify"] = {"muted": False}
    r, _posted = _set_up(obs, tmp_path)
    real, hang = FakeObs._send, []

    def silent(conn, obj):
        if obj.get("d", {}).get("requestType") == "GetInputAudioTracks" and not hang:
            hang.append(1)
            time.sleep(2.5)
        real(conn, obj)
    monkeypatch.setattr(FakeObs, "_send", staticmethod(silent))
    begun = time.monotonic()
    _begin(r)
    assert hang and obs.recording is not None and time.monotonic() - begun < 6.0
    r._finish({})
    assert obs.recording is None and obsrec.load_index(str(tmp_path))[-1].extra.get("tracks", 0) == 0


def test_16_when_the_program_ends_only_the_stop_is_asked_for(obs, tmp_path):
    r, _posted = _set_up(obs, tmp_path)
    r._game = True
    _begin(r)
    del obs.requests[:]
    r._command("quit", None)
    asked = [k for k, _d in obs.requests]
    assert "StopRecord" in asked and not {"GetInputList", "GetInputAudioTracks", "GetProfileParameter"} & set(asked)
    assert obs.recording is None and obsrec.load_index(str(tmp_path))[-1].extra.get("tracks", 0) == 0


# ------------------------------------------------------------------ the upload
def _kept(s) -> list:
    """The queue as it was stored last."""
    return json.loads(json.dumps(s.told("queue")[-1]))


@needs_ffmpeg
@pytest.mark.parametrize("rel, change", [
    ("Clips/a.mkv", {"mix": False}), ("r.mkv", {"tracks": 0}), ("r.mkv", {"tracks": 63})])
def test_6_a_copy_is_not_sent_when_it_could_not_be_made_today(fake, tmp_path, five_tracks, monkeypatch, rel, change):
    kept = _kept(_half_sent(fake, monkeypatch, tmp_path, five_tracks, **({} if "/" in rel else {"rel": rel})))
    kept[0].update(change)
    if rel == "r.mkv":                                        # and so says its entry
        obsrec.save_index(str(tmp_path / "rec"), [obsrec.Recording(t=1.0, file=rel, extra=change)])
    s = _Sound(tmp_path, five_tracks, rel=rel, jobs=kept)
    s.tick()
    assert not s.told("done") and s.told("failed") and s.copies() == [] and fake.sessions["s1"]["done"] == ""


@needs_ffmpeg
def test_6_a_copy_for_no_source_at_all_is_not_sent(fake, tmp_path, five_tracks, monkeypatch):
    kept = _kept(_half_sent(fake, monkeypatch, tmp_path, five_tracks, rel="r.mkv"))
    kept[0]["copy_mix"] = ""
    obsrec.save_index(str(tmp_path / "rec"), [obsrec.Recording(t=1.0, file="r.mkv", extra={"tracks": 0b11111})])
    s = _Sound(tmp_path, five_tracks, rel="r.mkv", jobs=kept, sources=())
    s.tick()
    assert not s.told("done") and s.told("failed") and s.copies() == []


@needs_ffmpeg
@pytest.mark.parametrize("known", [False, True])
def test_6_and_13_a_copy_that_lost_the_sound_is_made_again(fake, tmp_path, five_tracks, known):
    """``known``: a copy of this name was looked at before, in this session (by another job)."""
    s = _Sound(tmp_path, five_tracks)
    os.makedirs(s.cache)
    name = os.path.join(s.cache, "0123456789abcdef.mkv")
    subprocess.run([FF, "-loglevel", "error", "-i", five_tracks, "-map", "0:v", "-c", "copy", name], check=True)
    job = {"rel": "Clips/a.mkv", "kind": "clip", "title": "T", "mix": True, "copy": os.path.basename(name),
           "copy_ident": yt.identity(os.stat(name))}
    s = _Sound(tmp_path, five_tracks, jobs=[job])
    obsrec.save_clips(obsrec.clips_dir(s.folder), [obsrec.Clip(file="a.mkv", t=1.0, mix=True)])      # made in the editor
    if known:
        s.up._checked.add(os.path.basename(name))
    s.tick()
    assert s.told("done") and yt.sound_tracks(_sent(fake, tmp_path))[0] == 1 and s.copies() == []
    assert _heard(_sent(fake, tmp_path)) == {"all"}


@needs_ffmpeg
def test_13_a_clip_without_sound_goes_up_without(fake, tmp_path, five_tracks):
    """Control: all sources were switched off for it (test_upload_editor)."""
    silent = str(tmp_path / "silent.mkv")
    subprocess.run([FF, "-loglevel", "error", "-i", five_tracks, "-map", "0:v", "-c", "copy", silent], check=True)
    s = _Sound(tmp_path, silent)
    s.add(kind="clip")
    s.tick()
    assert s.told("done") and yt.sound_tracks(_sent(fake, tmp_path))[0] == 0


# ---- 12: an answer that got lost
def _lost_at_the_end(monkeypatch):
    real, lost = yt.send_chunk, []

    def send(*a, **k):
        out = real(*a, **k)
        if out[0] == "done" and not lost:
            lost.append(1)
            raise yt.YouTubeError("lost", "net")
        return out
    monkeypatch.setattr(yt, "send_chunk", send)
    return lost


@needs_ffmpeg
@pytest.mark.parametrize("change", ["sources", "box", "file", "nothing"])
def test_12_a_lost_answer_is_asked_for_before_anything_else(fake, tmp_path, five_tracks, monkeypatch, change):
    s = _Sound(tmp_path, five_tracks, rel="a.mkv")
    s.add(kind="round", tracks=31)
    lost = _lost_at_the_end(monkeypatch)
    s.tick(until=lambda: bool(lost))
    if change == "sources":
        s.up.set_sources(("dbd",))
    elif change == "box":
        s.up.one_sound = False
    elif change == "file":
        os.remove(s.path)
    s.tick()
    assert [d["id"] for d in s.told("done")] == ["vids1"] and fake.inserts == 1 and not s.told("failed") and s.copies() == []


@needs_ffmpeg
def test_12_a_lost_answer_in_the_middle_costs_nothing(fake, tmp_path, five_tracks, monkeypatch):
    """Control: Google says how far it got, the rest follows."""
    s = _half_sent(fake, monkeypatch, tmp_path, five_tracks)
    real, lost = yt.send_chunk, []

    def send(*a, **k):
        out = real(*a, **k)
        if not lost:
            lost.append(1)
            raise yt.YouTubeError("lost", "net")
        return out
    monkeypatch.setattr(yt, "send_chunk", send)
    s.tick()
    data = bytes(fake.sessions["s1"]["data"])
    assert lost and s.told("done") and fake.inserts == 1 and len(data) == fake.sessions["s1"]["size"]
    assert yt.sound_tracks(_sent(fake, tmp_path))[0] == 1


# ---- 15: the program ends
class _Process:
    """A process that ends when it is killed (``stubborn``: not even then)."""

    def __init__(self, stubborn=False):
        self.returncode, self.killed, self.stubborn = None, 0, stubborn

    def poll(self):
        return self.returncode

    def kill(self):
        self.killed += 1
        self.returncode = None if self.stubborn else -9

    def communicate(self, timeout=None):
        if self.returncode is None:
            time.sleep(min(timeout if timeout is not None else 3600.0, 3600.0))
            raise subprocess.TimeoutExpired("ffmpeg", timeout)
        return None, b""


@pytest.fixture
def stalled(monkeypatch):
    """ffmpeg's start hangs (a virus scanner looks at it) until ``go``."""
    st = types.SimpleNamespace(go=threading.Event(), inside=threading.Event(), process=_Process(), out=[])

    def popen(*_a, **_k):
        st.inside.set()
        st.go.wait(20)
        return st.process
    monkeypatch.setattr(yt.subprocess, "Popen", popen)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    yield st
    st.go.set()


def test_15_quitting_does_not_wait_for_an_ffmpeg_that_does_not_start(stalled):
    up = yt.Uploader(lambda *_a: None)

    def work():
        try:
            stalled.out.append(yt._ffmpeg(["-i", "x"], up._must_stop))
        except yt.Interrupted:
            stalled.out.append("stopped")
    t = threading.Thread(target=work, daemon=True)
    t.start()
    assert stalled.inside.wait(5)
    q = threading.Thread(target=up.quit, daemon=True)
    q.start()
    q.join(2.5)
    waited = q.is_alive()
    while not up.cmds.empty():                                               # the thread has read its commands by now
        up.cmds.get()
    stalled.go.set()                                                         # it starts after all
    t.join(5)
    assert not waited and stalled.out == ["stopped"] and stalled.process.killed and not yt._RUNNING


def test_15_an_ffmpeg_that_cannot_be_ended_holds_nobody_up(monkeypatch):
    p = _Process(stubborn=True)
    monkeypatch.setattr(yt.subprocess, "Popen", lambda *_a, **_k: p)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    out, stop = [], []

    def work():
        try:
            yt._ffmpeg(["-i", "x"], lambda: bool(stop))
        except yt.Interrupted:
            out.append("stopped")
    t = threading.Thread(target=work, daemon=True)
    t.start()
    time.sleep(0.3)
    stop.append(1)
    t.join(8)
    left = list(yt._RUNNING)
    del yt._RUNNING[:]
    p.returncode = 0
    assert out == ["stopped"] and p.killed and left == []


# ---- 17 A: up, and the program ended before it said so
def test_17_a_video_that_is_up_is_told_again_after_a_restart(fake, tmp_path):
    test_ytupload._video(str(tmp_path / "rec"), "Clips/a.mkv", 1000)
    s = _Sound(tmp_path, None, jobs=[{"rel": "Clips/a.mkv", "kind": "clip", "video": "vid1", "mix": True}])
    assert [(d["kind"], d["rel"], d["id"]) for d in s.told("done")] == [("clip", "Clips/a.mkv", "vid1")]
    s.tick()
    assert len(s.told("done")) == 1 and not s.up.jobs and fake.inserts == 0


def test_17_without_the_drive_the_link_is_kept_until_it_is_there(fake, tmp_path):
    test_ytupload._video(str(tmp_path / "rec"), "Clips/a.mkv", 1000)
    s = _Sound(tmp_path, None)
    up = yt.Uploader(lambda kind, d: s.events.append((kind, d)), cache=s.cache)
    up.configure(True, test_ytupload.CID, test_ytupload.SECRET, "private", test_ytupload.spotify.protect("ref-ok"),
                 [{"rel": "Clips/a.mkv", "kind": "clip", "video": "vid1"}], {})
    up.set_state(False, ALL, "")
    s.up = up
    s.tick(n=5)
    assert not s.told("done") and [j.video for j in up.jobs] == ["vid1"]
    up.set_state(False, ALL, s.folder)
    s.tick(n=5)
    assert [d["id"] for d in s.told("done")] == ["vid1"] and not up.jobs


# ---- 19: the drive does not answer
def test_19_a_drive_that_does_not_answer_keeps_the_job(fake, tmp_path, monkeypatch):
    test_ytupload._video(str(tmp_path / "rec"), "Clips/a.mkv", 1000)
    s = _Sound(tmp_path, None, one_sound=False)
    s.add(kind="clip")
    real = os.path.isfile
    with monkeypatch.context() as m:
        m.setattr(yt.os.path, "isfile", lambda p: False if str(p).startswith(s.folder) else real(p))
        m.setattr(obsrec, "readable", lambda _p: False)                      # the letter is there, listing it fails
        s.tick(n=yt.MAX_ATTEMPTS + 2)
        assert not s.told("failed") and len(s.up.jobs) == 1 and s.up.jobs[0].attempts == 0
    s.tick()
    assert s.told("done")


def test_19_a_drive_that_fails_while_it_is_read_keeps_the_job(fake, tmp_path, monkeypatch):
    test_ytupload._video(str(tmp_path / "rec"), "Clips/a.mkv", 1000)
    s = _Sound(tmp_path, None, one_sound=False)
    s.add(kind="clip")

    def gone(*_a, **_k):
        raise OSError(1167, "The device is not connected")
    with monkeypatch.context() as m:
        m.setattr(yt, "open_source", gone)
        m.setattr(obsrec, "readable", lambda _p: False)
        s.tick(n=yt.MAX_ATTEMPTS + 2)
        assert not s.told("failed") and len(s.up.jobs) == 1 and s.up.jobs[0].attempts == 0
    s.tick()
    assert s.told("done")


def test_19_a_file_that_is_gone_is_said(fake, tmp_path):
    """Control."""
    test_ytupload._video(str(tmp_path / "rec"), "Clips/b.mkv", 1000)
    s = _Sound(tmp_path, None, rel="Clips/b.mkv", one_sound=False)
    s.up.add(yt.Job(rel="Clips/a.mkv", kind="clip"))
    s.drain()
    s.tick()
    assert "nicht gefunden" in s.told("failed")[0]["why"]


# ---- 20: one that waits does not hold up the others
def _two(tmp_path, five_tracks, first="Clips/a.mkv"):
    """A video that needs a copy, and one behind it that does not."""
    s = _Sound(tmp_path, five_tracks, rel=first)
    one = os.path.join(s.folder, "Clips", "b.mkv")
    os.makedirs(os.path.dirname(one), exist_ok=True)
    yt.write_copy(five_tracks, one, ("", "0:a:0"), 3.0)
    s.add(kind="clip")
    s.up.add(yt.Job(rel="Clips/b.mkv", kind="clip", title="B", mix=True))
    s.drain()
    return s


def _run(s, n=30):
    """The thread's rounds as they come – no wait is taken away, nor over meanwhile, however long the PC takes for them."""
    with pytest.MonkeyPatch.context() as m:
        m.setattr(yt, "RETRY_S", 1e9)
        for _i in range(n):
            s.up._command(*(s.up.cmds.get() if not s.up.cmds.empty() else (None, None)))
            s.up._tick()


@needs_ffmpeg
def test_20_a_video_without_room_for_its_copy_does_not_hold_up_the_next(fake, tmp_path, five_tracks, monkeypatch):
    s = _two(tmp_path, five_tracks)
    with monkeypatch.context() as m:
        m.setattr(yt.shutil, "disk_usage", lambda _p: types.SimpleNamespace(free=yt.COPY_RESERVE))
        _run(s)
        assert [d["rel"] for d in s.told("done")] == ["Clips/b.mkv"] and [j.rel for j in s.up.jobs] == ["Clips/a.mkv"]
        assert "zu wenig Platz" in s.up.status and not s.told("failed")
    s.tick()                                                                 # room again
    assert [d["rel"] for d in s.told("done")] == ["Clips/b.mkv", "Clips/a.mkv"]


@needs_ffmpeg
def test_20_a_locked_video_does_not_hold_up_the_next(fake, tmp_path, five_tracks, monkeypatch):
    s = _two(tmp_path, five_tracks)
    real = yt.open_source

    def locked(folder, path, *a, **k):
        if path.endswith("a.mkv") and folder == s.folder:
            raise PermissionError(13, "held by a player")
        return real(folder, path, *a, **k)
    monkeypatch.setattr(yt, "open_source", locked)
    _run(s)
    assert [d["rel"] for d in s.told("done")] == ["Clips/b.mkv"] and [j.rel for j in s.up.jobs] == ["Clips/a.mkv"]
    assert s.up.jobs[0].attempts == 1                                        # tried again later, not at every round


@needs_ffmpeg
def test_20_a_video_whose_sound_is_not_certain_does_not_hold_up_the_next(fake, tmp_path, five_tracks):
    """Control: it is said, and the next one goes."""
    s = _two(tmp_path, five_tracks)
    s.up.jobs[0].mix = False
    _run(s)
    assert [d["rel"] for d in s.told("failed")] == ["Clips/a.mkv"] and [d["rel"] for d in s.told("done")] == ["Clips/b.mkv"]


def test_20_a_playlist_that_does_not_answer_does_not_hold_up_the_next(fake, tmp_path, monkeypatch):
    for name in ("a", "b"):
        test_ytupload._video(str(tmp_path / "rec"), f"Clips/{name}.mkv", 1000)
    s = _Sound(tmp_path, None, one_sound=False)
    s.up.manage, s.up.playlists, fake.scope = True, {"clip": "PL1"}, yt.SCOPE_MANAGE
    s.add(kind="clip")
    s.up.add(yt.Job(rel="Clips/b.mkv", kind="clip", title="B"))
    s.drain()
    real = yt.add_to_playlist

    def broken(access, pid, video):
        if video == "vids1":
            raise yt.YouTubeError("Backend Error", "server")
        return real(access, pid, video)
    monkeypatch.setattr(yt, "add_to_playlist", broken)
    _run(s)
    assert [d["rel"] for d in s.told("done")] == ["Clips/a.mkv", "Clips/b.mkv"] and [j.rel for j in s.up.jobs] == ["Clips/a.mkv"]


def test_20_the_folder_that_comes_a_moment_after_the_start_costs_no_minute(fake, tmp_path):
    folder = str(tmp_path / "rec")
    test_ytupload._video(folder, "Clips/a.mkv", 1000)
    obsrec.save_clips(obsrec.clips_dir(folder), [obsrec.Clip(file="a.mkv", t=1.0)])
    events = []
    up = yt.Uploader(lambda k, d: events.append((k, d)), cache=str(tmp_path / "c"))
    up.configure(True, test_ytupload.CID, test_ytupload.SECRET, "private", test_ytupload.spotify.protect("ref-ok"),
                 [{"rel": "Clips/a.mkv", "kind": "clip"}], {})
    up._command(*up.cmds.get())
    up._tick()                                                               # the app has not said where the videos are
    assert len(up.jobs) == 1
    up.set_state(False, ALL, folder)
    up._command(*up.cmds.get())
    up._tick()
    assert [d["rel"] for k, d in events if k == "done"] == ["Clips/a.mkv"]


@needs_ffmpeg
def test_20_what_a_video_waits_for_is_said_once(fake, tmp_path, five_tracks, monkeypatch):
    s = _Sound(tmp_path, five_tracks)
    s.add(kind="clip")
    monkeypatch.setattr(yt.shutil, "disk_usage", lambda _p: types.SimpleNamespace(free=yt.COPY_RESERVE))
    for _i in range(5):
        s.up._waits = {rel: (0.0, *rest) for rel, (_until, *rest) in s.up._waits.items()}      # the minute is over
        _run(s, 3)
    assert len([1 for text, _ok in s.told("status") if "zu wenig Platz" in text]) == 1


def test_20_a_network_that_is_away_is_not_asked_for_every_video(fake, tmp_path, monkeypatch):
    """Control: that is no matter of one video."""
    for name in ("a", "b"):
        test_ytupload._video(str(tmp_path / "rec"), f"Clips/{name}.mkv", 1000)
    s = _Sound(tmp_path, None, one_sound=False)
    s.add(kind="clip")
    s.up.add(yt.Job(rel="Clips/b.mkv", kind="clip"))
    s.drain()
    asked = []

    def away(*_a, **_k):
        asked.append(1)
        raise yt.YouTubeError("URLError", "net")
    monkeypatch.setattr(yt, "start_upload", away)
    _run(s)
    assert len(asked) == 1 and [j.attempts for j in s.up.jobs] == [1, 0]


# ---- 24: no copy stays behind
@needs_ffmpeg
def test_24_the_copy_of_a_video_that_is_up_goes_after_a_restart(fake, tmp_path, five_tracks, monkeypatch):
    kept = _kept(_half_sent(fake, monkeypatch, tmp_path, five_tracks))
    kept[0]["video"] = "vid1"                                                # the end was stored, the copy still there
    s = _Sound(tmp_path, five_tracks, jobs=kept)
    s.tick()
    assert not s.up.jobs and s.copies() == [] and fake.inserts == 1


def _left(tmp_path, folder="rec"):
    """An uploader with an empty queue and a copy that nobody waits for."""
    cache = tmp_path / "data" / "cache" / "youtube"
    cache.mkdir(parents=True)
    path = cache / "0123456789abcdef.mkv"
    path.write_bytes(b"x")
    (tmp_path / "rec").mkdir()
    up = yt.Uploader(lambda *_a: None, cache=str(cache))
    up.configure(False, "", "", "private", "", [], {}, one_sound=True)
    if folder:
        up.set_state(False, ALL, str(tmp_path / folder))
    return up, path


def _later(up, n=3):
    while not up.cmds.empty():
        up._command(*up.cmds.get())
    for _i in range(n):
        up._trash_at = 0.0
        up._tick()


def test_24_a_folder_of_copies_that_could_not_be_listed_is_swept_later(tmp_path, monkeypatch):
    up, path = _left(tmp_path)
    with monkeypatch.context() as m:
        real = os.listdir
        m.setattr(yt.os, "listdir", lambda p: (_ for _ in ()).throw(PermissionError(5, "busy")) if str(p) == up.cache else real(p))
        _later(up)
        assert path.exists()
    _later(up)
    assert not path.exists()


def test_24_a_copy_is_not_forgotten_while_the_folder_is_not_usable(tmp_path, monkeypatch):
    up, path = _left(tmp_path)
    monkeypatch.setattr(up, "_swept", True)
    with monkeypatch.context() as m:
        m.setattr(yt.fsops, "linked_root", lambda _p, _n=1: True)
        up._delete_copy(path.name)
        _later(up)
        assert path.exists()                                                 # never through a link
    _later(up)
    assert not path.exists()


def test_24_with_the_upload_switched_off_the_folder_is_still_told(tmp_path):
    from fogscout.app_youtube import YouTubeUpload
    up, path = _left(tmp_path, folder="")
    looked = []
    app = types.SimpleNamespace(youtube=up, _yt_folder_at=0.0, _yt_folder=(None, ""), _yt_sent=None, _yt_pause_wanted=lambda: False,
                                recorder=types.SimpleNamespace(where=lambda: (looked.append(1) or str(tmp_path / "rec"), "")),
                                settings={"rec_clip_sources": list(ALL)})
    _later(up)
    YouTubeUpload._youtube_tick(app)
    _later(up)
    assert not path.exists()
    app._yt_folder_at = 0.0
    YouTubeUpload._youtube_tick(app)
    assert len(looked) == 1                                                  # nothing to do any more: no look at the drive


# ---- 30: up, but not in the playlist
@pytest.mark.parametrize("restart", [False, True])
def test_30_a_playlist_that_fails_is_not_called_not_uploaded(fake, tmp_path, monkeypatch, restart):
    test_ytupload._video(str(tmp_path / "rec"), "Clips/a.mkv", 1000)
    s = _Sound(tmp_path, None, one_sound=False,
               jobs=[{"rel": "Clips/a.mkv", "kind": "clip", "video": "vids1", "attempts": yt.MAX_ATTEMPTS - 1}] if restart else [])
    s.up.manage, s.up.playlists, fake.scope = True, {"clip": "PL1"}, yt.SCOPE_MANAGE
    if not restart:
        s.add(kind="clip")

    def broken(*_a):
        raise yt.YouTubeError("Backend Error", "server")
    monkeypatch.setattr(yt, "add_to_playlist", broken)
    s.tick()
    assert not s.up.jobs and [d["id"] for d in s.told("done")] == ["vids1"] and not s.told("failed")
    [note] = s.told("playlist")
    assert note["ok"] is False and note["rel"] == "Clips/a.mkv" and note["why"] == "Backend Error"
    assert "nicht hochgeladen" not in s.up.status and "Playlist" in s.up.status
    assert all("nicht hochgeladen" not in text for text, _ok in s.told("status"))


def test_30_a_file_that_went_away_after_the_upload_changes_nothing(fake, tmp_path):
    """Control."""
    s = _Sound(tmp_path, __file__, one_sound=False, jobs=[{"rel": "Clips/b.mkv", "kind": "clip", "video": "v"}])
    s.tick()
    assert not s.told("failed") and not s.up.jobs
