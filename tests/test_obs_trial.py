"""FSC-0100: the trial recording at the end of the guided set-up of OBS (obstrial, Recorder.trial). A made-up OBS, folders of the test
and files that hold nothing."""
import contextlib
import json
import os
import pathlib
import subprocess
import threading
import time

import pytest

import test_obs_own_profile
from test_obs_own_profile import CAMERA, HOME, OURS, loud_in_ours, recorder, stored, without_obs

from fogscout import fsops, obsown, obsrec, obssource, obstrial, recindex
from fogscout.obstrial import (AWAY, BLACK, BUFFER, CHECKS, CUT, DONE, ELSEWHERE, EMPTY, FULL, LATER, LOST, NO_FFMPEG, NO_FOLDER, OTHER, OURS as
                               OUR_OWN, PASSWORD, PORT, PROFILE, QUIET, READ_ONLY, RECORDS, ROUND, RUNS, SOUND, START, STOLEN, STREAMS, TAKEN,
                               TRACKS, VOICES)

fresh, make_obs, near, quick, shared = (getattr(test_obs_own_profile, name) for name in ("fresh", "make_obs", "near", "quick", "shared"))
SEEN = {"length": 4.0, "looks": bytes(range(0, 250, 2)) * 17, "tracks": 1}


@pytest.fixture(autouse=True)
def eyes(monkeypatch):
    """What ffmpeg sees in the file; the test may change it."""
    seen = dict(SEEN)
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: seen["length"])
    monkeypatch.setattr(obsrec, "_gray_look", lambda *a: seen["looks"])
    monkeypatch.setattr(obsrec, "audio_tracks", lambda *a, **k: seen["tracks"])
    monkeypatch.setattr(obsrec, "MIN_FREE", 0)
    monkeypatch.setattr(obsrec, "SIZE_S", 0)
    monkeypatch.setattr(obsrec, "_picture_size", lambda _screen: (2560, 1440))
    monkeypatch.setattr(obstrial, "POLL_S", 0.001)
    monkeypatch.setattr(obstrial, "DELETE_WAIT_S", 0)
    monkeypatch.setattr(obsrec, "RENAME_WAIT", 0)
    return seen


@pytest.fixture
def obs(near):
    o = near(inputs=CAMERA)
    o.profile[("AdvOut", "RecTracks")] = "1"
    return o


def rec(obs, tmp_path, **kw):
    kw = {"audio": False, "pre": False, "instant": False, "tail_s": 0, **kw}
    return recorder(obs, tmp_path, **kw)


def told(r) -> list:
    out, rest = [], []
    while not r.posted.empty():
        kind, d = r.posted.get()
        (out if kind == "obs_trial" else rest).append((kind, d))
    r.rest = getattr(r, "rest", []) + rest
    return [d["what"] for _k, d in out]


def last(r) -> dict:
    got = [d for k, d in list(r.posted.queue) if k == "obs_trial"]
    return got[-1]


def over(r):
    """Its time is up, and its file was looked at."""
    r._trial.due = 0
    r._trial_due()
    seen(r)


def seen(r):
    if r._judged is not None:
        r._judged.thread.join(20)
    while not r.cmds.empty():
        r._command(*r.cmds.get())


def asked(obs, *kinds) -> list:
    return [k for k, _d in obs.requests if k in kinds]


def videos(tmp_path) -> list:
    return sorted(p.name for p in tmp_path.rglob("*.mkv"))


WRITES = ("SetRecordDirectory", "StartRecord", "StopRecord", "SetInputMute", "CreateInput", "SetCurrentProfile", "SetCurrentSceneCollection",
          "SetProfileParameter", "StartReplayBuffer", "StopReplayBuffer", "CreateProfile", "CreateSceneCollection", "SetVideoSettings")


# ------------------------------------------------------------------ it goes well
def test_a_trial_records_is_looked_at_and_goes_again(obs, tmp_path):
    (tmp_path / "holiday.mkv").write_bytes(b"mine")
    r = rec(obs, tmp_path)
    r._command("trial", None)
    assert told(r) == [RUNS] and obs.recording and r.held and not r.recording and r.active is None
    over(r)
    assert told(r) == [CHECKS, LATER] and not obs.recording and not r.held
    assert videos(tmp_path) == ["holiday.mkv"] and (tmp_path / "holiday.mkv").read_bytes() == b"mine"
    assert asked(obs, *WRITES) == ["SetRecordDirectory", "StartRecord", "StopRecord"]
    assert not r.rest and not recindex.load_index(str(tmp_path)) and sorted(os.listdir(tmp_path)) == ["holiday.mkv"]


def test_with_the_game_there_its_picture_counts(obs, tmp_path, eyes):
    r = rec(obs, tmp_path)
    r._game = r._ready = True
    r._command("trial", None)
    over(r)
    assert told(r)[-1] == DONE
    eyes["looks"] = bytes(2048)
    r._command("trial", None)
    over(r)
    assert told(r)[-1] == BLACK and videos(tmp_path) == []
    r._game = False                                         # nobody plays: black is what it has to be
    r._command("trial", None)
    over(r)
    assert told(r)[-1] == LATER


def test_it_never_takes_longer_than_five_seconds():
    assert obstrial.TRIAL_S + 2 * 0.5 <= 5.0


def test_the_thread_ends_it_by_itself_also_while_the_page_asks_all_the_time(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obstrial, "TRIAL_S", 0.3)
    r = rec(obs, tmp_path)
    r.start()
    try:
        r.trial()
        end, begun = time.monotonic() + 20, None
        while time.monotonic() < end and not any(k == "obs_trial" and d["what"] == LATER for k, d in list(r.posted.queue)):
            begun = begun or (obs.recording and time.monotonic())
            r._poll_waiting = False
            r.poll()
            time.sleep(0.02)
        assert told(r) == [RUNS, CHECKS, LATER] and videos(tmp_path) == []
        assert time.monotonic() - begun < 4                 # not only at the next idle look
    finally:
        r.quit()
        r.join(20)


def test_the_thread_ends_it_in_time_while_nobody_asks_anything(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obstrial, "TRIAL_S", 0.3)
    at, was = {}, obs.more

    def more(kind, data):
        at.setdefault(kind, time.monotonic())
        return was(kind, data)
    obs.more = more
    r = rec(obs, tmp_path)
    r.start()
    try:
        r.trial()
        end = time.monotonic() + 20
        while "StopRecord" not in at and time.monotonic() < end:
            time.sleep(0.01)
        assert 0.25 < at["StopRecord"] - at["StartRecord"] < 2.0          # (its idle look comes after five seconds)
    finally:
        r.quit()
        r.join(20)


def test_the_page_shows_no_recording_meanwhile(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    told(r)
    r._command("poll", None)
    d = next(d for k, d in list(r.posted.queue) if k == "obs_status")
    assert d["connected"] and not d["recording"] and not d["ours"]


def test_a_real_file_is_read_by_ffmpeg(tmp_path, monkeypatch):
    monkeypatch.undo()
    exe = obsrec.ffmpeg_exe()
    if exe is None:
        pytest.skip("no ffmpeg here")

    def make(name, colour, sounds):
        t = obstrial.Trial(str(tmp_path), 2, True)
        t.path = str(tmp_path / name)
        sound = [a for _i in range(sounds) for a in ("-f", "lavfi", "-i", "sine=duration=1")]
        subprocess.run([exe, "-v", "error", "-f", "lavfi", "-i", colour, *sound, *[a for i in range(sounds + 1) for a in ("-map", str(i))],
                        "-t", "1", "-threads", "1", t.path], check=True, stdin=subprocess.DEVNULL)
        return t.judge()
    assert make("a.mkv", "testsrc=size=320x240:rate=10:duration=1", 2) == (DONE, {})
    assert make("b.mkv", "testsrc=size=320x240:rate=10:duration=1", 1) == (TRACKS, {"got": 1, "want": 2})
    assert make("c.mkv", "color=black:size=320x240:rate=10:duration=1", 2) == (BLACK, {})
    t = obstrial.Trial(str(tmp_path), 1, False)
    (tmp_path / "d.mkv").write_bytes(b"\x1a\x45\xdf\xa3" + bytes(5000))
    t.path = str(tmp_path / "d.mkv")
    assert t.judge() == (EMPTY, {})


# ------------------------------------------------------------------ each step fails once
@pytest.mark.parametrize("what, word", [("recording", RECORDS), ("stream", STREAMS), ("cam", STREAMS), ("replay", BUFFER)])
def test_nothing_begins_while_obs_does_something_else(obs, tmp_path, what, word):
    setattr(obs, what, str(tmp_path / "theirs.mkv") if what == "recording" else True)
    r = rec(obs, tmp_path, audio=True)
    r._command("trial", None)
    assert told(r) == [word] and not asked(obs, *WRITES) and not r.held


@pytest.mark.parametrize("what, word", [("stream", STREAMS), ("cam", STREAMS), ("replay", BUFFER)])
def test_what_the_user_begins_in_obs_while_the_sound_is_set_ends_it(obs, tmp_path, what, word):
    r = rec(obs, tmp_path, audio=True)
    obs.at_request = lambda _n, kind: setattr(obs, what, True) if kind == "SetInputMute" else None
    r._command("trial", None)
    assert told(r) == [word] and not asked(obs, "StartRecord")


def test_nothing_begins_beside_a_recording_or_without_obs_as_the_one_who_records(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("rec_start", {})
    r._command("trial", None)
    assert told(r) == [OUR_OWN] and asked(obs, "StartRecord") == ["StartRecord"]
    r._command("rec_stop", None)
    r._source = type("Own", (), {"name": "own", "can": frozenset()})()
    r._command("trial", None)
    assert told(r) == [OTHER]


def test_the_folder_has_to_be_there_with_room_and_open_for_writing(obs, tmp_path, monkeypatch):
    r = rec(obs, tmp_path)
    for word, change in ((NO_FOLDER, lambda m: m.setattr(r, "folder", lambda: None)), (FULL, lambda m: m.setattr(obsrec, "MIN_FREE", 1 << 60)),
                         (READ_ONLY, lambda m: m.setattr(fsops, "write_tmp", refuse))):
        with monkeypatch.context() as m:
            change(m)
            r._command("trial", None)
        assert told(r) == [word] and not obs.requests, word
    assert os.listdir(tmp_path) == []


def refuse(*_a, **_k):
    raise PermissionError("no")


def test_no_connection_says_why(obs, tmp_path):
    r = rec(obs, tmp_path)
    for text, word in ((obsrec._("OBS hat die Anmeldung abgelehnt – Passwort falsch?"), PASSWORD),
                       (obsrec._("OBS verlangt ein Passwort (OBS: Werkzeuge → WebSocket-Servereinstellungen)"), PASSWORD),
                       (obsrec._("Kein obs-websocket auf diesem Port"), PORT), ("ConnectionRefusedError", AWAY)):
        def nobody(text=text):
            raise obsrec.ObsError(text)
        r._client = nobody
        r._command("trial", None)
        assert told(r) == [word]


def test_the_words_of_a_refused_password_are_those_of_the_client(make_obs, tmp_path):
    obs = make_obs()                                        # over a real connection
    obs.password = "made up"
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r.cfg = obsrec.replace(r.cfg, password="another")
    r._command("trial", None)
    assert told(r) == [PASSWORD, PASSWORD]


def test_without_its_sound_set_nothing_is_recorded(obs, tmp_path):
    was = obs.more

    def more(kind, data):
        return (500, {}) if kind == "SetInputMute" else was(kind, data)
    obs.more = more
    r = rec(obs, tmp_path, audio=True)
    r._command("trial", None)
    assert told(r) == [SOUND] and not asked(obs, "StartRecord")


@pytest.mark.parametrize("on", [False, True])
def test_the_microphone_is_heard_only_when_it_is_switched_on(obs, tmp_path, on):
    was, heard = obs.more, []

    def more(kind, data):
        if kind == "StartRecord":
            heard.append((obs.inputs["Mic/Aux"]["muted"], obs.inputs.get("Fog Scout – Discord", {"muted": True})["muted"]))
        return was(kind, data)
    obs.more = more
    r = rec(obs, tmp_path, audio=True, audio_mic=on, audio_discord=on)
    r._command("trial", None)
    assert heard == [(not on, not on)]


def test_a_start_obs_refuses_and_one_that_ends_by_itself(obs, tmp_path):
    was = obs.more
    obs.more = lambda kind, data: (500, {}) if kind == "StartRecord" else was(kind, data)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    assert told(r) == [START] and not r.held
    obs.more = was
    r._command("trial", None)
    obs.recording = None                                    # the encoder gave up
    over(r)
    assert told(r) == [RUNS, START]


# ------------------------------------------------------------------ nothing of the game is to be heard
SILENT, FAINT, LOUD = "anullsrc=r=48000:cl=stereo", "sine=r=48000,volume=-30dB", "sine=r=48000"


@pytest.fixture
def sounds(tmp_path, monkeypatch):
    """(the sound of each track, what OBS's tracks are, DBD runs) → what the trial says of such a file."""
    monkeypatch.undo()
    exe = obsrec.ffmpeg_exe()
    if exe is None:
        pytest.skip("no ffmpeg here")

    def judged(*tracks, mask=0, game=True):
        t = obstrial.Trial(str(tmp_path), len(tracks), game, mask)
        t.path = str(tmp_path / f"{len(list(tmp_path.iterdir()))}.mkv")
        ins = [a for s in ("testsrc=size=320x240:rate=10", *tracks) for a in ("-f", "lavfi", "-i", s)]
        subprocess.run([exe, "-v", "error", *ins, *[a for i in range(len(tracks) + 1) for a in ("-map", str(i))], "-t", "1", "-threads", "1",
                        t.path], check=True, stdin=subprocess.DEVNULL)
        return t.judge()
    return judged


@pytest.mark.parametrize("sound, word", [(SILENT, QUIET), (FAINT, DONE), (LOUD, DONE)])
def test_a_trial_without_any_sound_says_so_and_a_faint_one_counts(sounds, sound, word):
    assert sounds(sound) == (word, {})


def test_only_the_track_of_the_game_counts_where_it_is_known(sounds):
    others = (LOUD, SILENT, LOUD, LOUD, SILENT)                       # everything, the game, Discord, the microphone, the rest
    assert sounds(*others, mask=0b11111) == (QUIET, {})
    assert sounds(SILENT, LOUD, SILENT, mask=0b111) == (DONE, {})
    assert sounds(SILENT, LOUD, mask=0b110) == (QUIET, {})            # OBS writes no first track: the game's comes first
    assert sounds(*others) == (DONE, {})                              # not known which it is: something is heard
    assert sounds(LOUD, SILENT, mask=0b11111) == (DONE, {})           # … nor when the file has other tracks than OBS said
    assert sounds(SILENT, SILENT) == (QUIET, {})
    assert sounds(LOUD, SILENT, mask=0b101) == (DONE, {})             # the game has no track of its own


def heard(monkeypatch, answer):
    """ffmpeg's answer to the question for the sound; the questions it was asked."""
    asked = []

    def run(args, timeout=None, **_k):
        asked.append((args, timeout))
        if isinstance(answer, Exception):
            raise answer
        return answer
    monkeypatch.setattr(obsrec, "_run", run)
    return asked


def levels(*db) -> tuple:
    return 0, b"".join(b"[volumedetect@t%d @ 00] max_volume: %s dB\n" % (i, v.encode()) for i, v in enumerate(db))


def test_without_the_game_nobody_listens(obs, tmp_path, monkeypatch):
    asked_ = heard(monkeypatch, levels("-91.0"))
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    assert told(r)[-1] == LATER and asked_ == []


def test_a_silent_game_is_a_hint_and_the_trial_went_well(obs, tmp_path, monkeypatch):
    asked_ = heard(monkeypatch, levels("-91.0"))
    r = rec(obs, tmp_path)
    r._game = r._ready = True
    before = len(obs.requests)
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": QUIET} and QUIET in obstrial.GOOD and videos(tmp_path) == []
    assert len(asked_) == 1 and asked_[0][1] == obstrial.LISTEN_S <= 5
    quiet, again = [k for k, _d in obs.requests[before:]], len(obs.requests)
    heard(monkeypatch, levels("-20.0"))
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": DONE} and [k for k, _d in obs.requests[again:]] == quiet      # OBS is asked nothing for it


@pytest.mark.parametrize("answer", [(1, b"timed out"), (0, b""), levels("nonsense"), OSError("gone"), ValueError("?")])
def test_what_cannot_be_measured_says_nothing(obs, tmp_path, monkeypatch, answer):
    heard(monkeypatch, answer)
    r = rec(obs, tmp_path)
    r._game = r._ready = True
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": DONE} and videos(tmp_path) == []


def test_the_hint_says_where_to_look_in_every_language():
    from fogscout import i18n
    words = {"de": "Verbindungen", "en": "Connections", "it": "Connessioni", "ru": "Подключения", "zh": "连接", "ja": "接続", "ko": "연결"}
    assert set(words) == set(i18n.CODES)
    before = i18n.current()
    try:
        for lang, word in words.items():
            i18n.set_language(lang)
            said = obstrial.text(QUIET)
            assert "DBD" in said and word in said and "→" in said, lang
    finally:
        i18n.set_language(before)


@pytest.mark.parametrize("change, word", [({"looks": b"", "length": None}, EMPTY), ({"tracks": 0}, TRACKS)])
def test_what_is_wrong_with_the_file_is_told_and_it_goes(obs, tmp_path, eyes, change, word):
    eyes.update(change)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    assert last(r)["what"] == word and videos(tmp_path) == []


def test_fewer_tracks_than_the_profile_promises(obs, tmp_path, eyes):
    obs.profile[("AdvOut", "RecTracks")] = "31"
    eyes["tracks"] = 2
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": TRACKS, "got": 2, "want": 5} and "2 von 5" in obstrial.text(**last(r))


def test_without_ffmpeg_it_says_so(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: None)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    assert last(r)["what"] == NO_FFMPEG and videos(tmp_path) == []


def test_an_empty_file(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    pathlib.Path(obs.recording).write_bytes(b"")
    over(r)
    assert last(r)["what"] == EMPTY and videos(tmp_path) == []


# ------------------------------------------------------------------ what is deleted
def names_file(obs, path):
    """OBS names ``path`` in its answer to the stop."""
    was = obs.more

    def more(kind, data):
        if kind == "StopRecord" and obs.recording:
            obs.recording = None
            return 100, {"outputPath": str(path)}
        return was(kind, data)
    obs.more = more


def test_a_file_that_was_there_before_stays(obs, tmp_path):
    theirs = tmp_path / "holiday.mkv"
    theirs.write_bytes(b"mine" * 1000)
    r = rec(obs, tmp_path)
    names_file(obs, theirs)
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": ELSEWHERE, "left": "holiday.mkv"} and theirs.read_bytes() == b"mine" * 1000


@pytest.mark.parametrize("where", ["below", "beside"])
def test_a_file_in_another_folder_stays(obs, tmp_path, where):
    folder = tmp_path / "rec"
    (folder / "sub").mkdir(parents=True)
    r = rec(obs, tmp_path)
    r.cfg = obsrec.replace(r.cfg, folder=str(folder))
    there = (folder / "sub" if where == "below" else tmp_path) / "new.mkv"
    names_file(obs, there)
    r._command("trial", None)
    there.write_bytes(b"\x1a\x45\xdf\xa3")
    over(r)
    assert last(r) == {"what": ELSEWHERE, "left": "new.mkv"} and there.exists()
    assert "new.mkv" in obstrial.text(**last(r))


def test_a_file_an_index_names_stays_and_so_it_does_when_that_cannot_be_read(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    recindex.save_index(str(tmp_path), [recindex.Recording(t=1.0, file="obs 1.mkv")])
    over(r)
    assert last(r) == {"what": LATER, "left": "obs 1.mkv"} and videos(tmp_path) == ["obs 1.mkv"]
    recindex.save_index(str(tmp_path), [])
    clips = tmp_path / recindex.CLIPS_DIR
    clips.mkdir()
    recindex.save_clips(str(clips), [recindex.Clip(t=1.0, file="obs 2.mkv")])
    r._command("trial", None)
    over(r)
    assert last(r)["left"] == "obs 2.mkv"
    recindex.save_clips(str(clips), [])
    r._command("trial", None)
    (tmp_path / recindex.INDEX).unlink()
    (tmp_path / recindex.INDEX).mkdir()                     # it is there and cannot be read
    over(r)
    assert last(r)["left"] == "obs 3.mkv" and "obs 3.mkv" in videos(tmp_path)


def test_a_file_that_changed_since_it_was_looked_at_stays(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._trial.due = 0
    r._trial_due()
    r._judged.thread.join(20)
    (tmp_path / "obs 1.mkv").write_bytes(b"something else")
    seen(r)
    assert last(r)["left"] == "obs 1.mkv" and (tmp_path / "obs 1.mkv").read_bytes() == b"something else"


def test_a_file_somebody_holds_is_tried_again_and_then_named(obs, tmp_path, monkeypatch):
    was, tries = fsops.delete_inside, []

    def held(folder, path, ident="", key=""):
        tries.append(path)
        if len(tries) < 3:
            raise PermissionError("held")
        was(folder, path, ident, key)
    monkeypatch.setattr(fsops, "delete_inside", held)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": LATER} and len(tries) == 3 and videos(tmp_path) == []
    monkeypatch.setattr(fsops, "delete_inside", refuse)
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": LATER, "left": "obs 2.mkv"} and videos(tmp_path) == ["obs 2.mkv"]


@pytest.mark.parametrize("later", [0.5, 3.0])
def test_what_the_user_records_after_stopping_the_trial_in_obs_stays(obs, tmp_path, later):
    """Soon after it began the two cannot be told apart by their length: the file stays all the same."""
    r = rec(obs, tmp_path)
    r._command("trial", None)
    real_length(obs, r._trial.a["since"] + later)
    obs.recording = str(tmp_path / "theirs.mkv")
    (tmp_path / "theirs.mkv").write_bytes(b"mine" * 1000)
    with later_by(r, obs, 4.0):
        over(r)
    assert (tmp_path / "theirs.mkv").read_bytes() == b"mine" * 1000 and (tmp_path / "obs 1.mkv").exists()
    if later > 2:
        assert told(r)[-1] == STOLEN and obs.recording and not asked(obs, "StopRecord")


def real_length(obs, since):
    """OBS says how long its recording is that began at ``since``."""
    was = obs.more
    obs.now = time.time

    def more(kind, data):
        if kind == "GetRecordStatus" and obs.recording:
            return 100, {"outputActive": True, "outputDuration": max(0.0, obs.now() - since) * 1000}
        return was(kind, data)
    obs.more = more


@contextlib.contextmanager
def later_by(r, obs, seconds):
    """So much time has gone by since the trial began."""
    since = r._trial.a["since"]
    r._trial.a["since"] = since - seconds
    obs.now = lambda: since + seconds
    yield


def test_a_file_put_in_its_place_between_two_tries_stays(obs, tmp_path, monkeypatch):
    was, tries = fsops.delete_inside, []

    def held(folder, path, ident="", key=""):
        tries.append(path)
        if len(tries) == 1:
            os.replace(tmp_path / "other", path)
            raise PermissionError("held")
        was(folder, path, ident, key)
    monkeypatch.setattr(fsops, "delete_inside", held)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    (tmp_path / "other").write_bytes(b"something else")
    r._command("audio", None)                               # ended before its time: nobody looked at the file
    assert tries and last(r)["left"] == "obs 1.mkv" and (tmp_path / "obs 1.mkv").read_bytes() == b"something else"


# ------------------------------------------------------------------ a round begins
MAP = {"t": 5000.0, "map_id": "coal", "label": "Coal Tower", "role": "survivor"}


@pytest.mark.parametrize("cmd", ["start", "early", "rec_start"])
@pytest.mark.parametrize("up", [False, True])
def test_a_recording_that_begins_takes_the_trial_over(obs, tmp_path, cmd, up):
    """``up``: its time is over at the same moment."""
    r = rec(obs, tmp_path)
    r._game = True
    r._command("trial", None)
    begun = r._trial.a["since"]
    if up:
        r._trial.due = 0
    r._command(cmd, dict(MAP))
    assert told(r) == [RUNS, TAKEN] and r.recording and obs.recording and r._trial is None and r.active["since"] == begun
    r._trial_due()
    seen(r)
    assert obs.recording and videos(tmp_path) == ["obs 1.mkv"] and asked(obs, "StartRecord", "StopRecord") == ["StartRecord"]
    r._command("rec_stop", None)
    index = recindex.load_index(str(tmp_path))
    assert len(index) == 1 and (tmp_path / index[0].file).stat().st_size > obsrec.MIN_FILE_BYTES and index[0].label == "Coal Tower"
    assert asked(obs, "StartRecord", "StopRecord") == ["StartRecord", "StopRecord"] and not told(r)


@pytest.mark.parametrize("looked_at", [False, True])
def test_a_round_that_begins_right_after_the_trial_has_a_recording_of_its_own(obs, tmp_path, looked_at):
    r = rec(obs, tmp_path)
    r._game = True
    r._command("trial", None)
    r._trial.due = 0
    r._trial_due()                                          # the other way round: first its end, then the round
    if looked_at:
        seen(r)
    r._command("start", dict(MAP))
    assert r.recording and obs.recording.endswith("obs 2.mkv")
    seen(r)
    assert told(r) == [RUNS, CHECKS, DONE] and videos(tmp_path) == ["obs 2.mkv"] and obs.recording
    r._command("stop", {})
    assert [x.label for x in recindex.load_index(str(tmp_path))] == ["Coal Tower"] and len(videos(tmp_path)) == 1


def test_a_round_does_not_wait_until_the_file_was_looked_at(obs, tmp_path, monkeypatch):
    go = threading.Event()
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: go.wait(20) and 4.0)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._trial.due = 0
    threading.Timer(5, go.set).start()
    r._trial_due()
    r._command("start", dict(MAP))
    assert r.recording and obs.recording and not go.is_set()
    go.set()
    seen(r)
    assert told(r)[-1] in obstrial.GOOD and videos(tmp_path) == ["obs 2.mkv"]


def test_obs_is_given_the_time_to_end_the_file_before_the_round_begins(obs, tmp_path):
    was, left = obs.more, [0]

    def more(kind, data):
        if kind == "StopRecord":
            left[0] = 3
        if kind == "GetRecordStatus" and left[0]:
            left[0] -= 1
            return 100, {"outputActive": True}
        return was(kind, data)
    obs.more = more
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._trial.due = 0
    r._trial_due()
    r._command("start", dict(MAP))
    assert r.recording and obs.recording


def test_a_round_that_is_not_recorded_ends_the_trial(obs, tmp_path):
    r = rec(obs, tmp_path)
    r.cfg = obsrec.replace(r.cfg, on=False)
    r._command("trial", None)
    r._command("start", dict(MAP))
    assert told(r) == [RUNS, ROUND] and not obs.recording and videos(tmp_path) == [] and not r.recording


def test_a_trial_that_had_ended_is_no_round(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    obs.recording = None
    r._command("start", dict(MAP))
    assert told(r) == [RUNS, START] and r.recording and obs.recording.endswith("obs 2.mkv")


def test_the_game_or_a_changed_setting_ends_it(obs, tmp_path):
    r = rec(obs, tmp_path, instant=True, buffer_auto=True)
    obs.replay = False
    for cmd, arg in (("game", True), ("game", False), ("config", obsrec.replace(r.cfg, audio_mic=True)), ("audio", None), ("own_back", None)):
        obs.replay = False
        r._command("trial", None)
        assert told(r)[-1:] == [RUNS], cmd
        busy = []
        obs.at_request = lambda n, kind: busy.append(kind) if obs.recording and kind == "StartReplayBuffer" else None
        r._command(cmd, arg)
        assert told(r)[-1:] == [CUT] and not obs.recording and videos(tmp_path) == [] and not busy, cmd
    r._command("trial", None)
    r._command("config", r.cfg)                             # nothing changed
    r._command("game", r._game)
    assert obs.recording and r._trial is not None


@pytest.mark.parametrize("cmd", ["start", "early", "rec_start"])
@pytest.mark.parametrize("runs", [True, False])
def test_a_round_whose_first_question_got_lost_keeps_its_recording(obs, tmp_path, monkeypatch, cmd, runs):
    """OBS answers again right after. ``runs``: the trial does still, and is the round's now; else the round has one of its own."""
    r = rec(obs, tmp_path)
    r._game = True
    r._command("trial", None)
    if not runs:
        obs.recording = None
    real, asks = r._client, []

    def once():
        asks.append(1)
        if len(asks) == 1:
            raise obsrec.ObsError("not there")
        return real()
    monkeypatch.setattr(r, "_client", once)
    r._command(cmd, dict(MAP))
    assert r.recording and obs.recording and r._trial is None and told(r)[-1] == (TAKEN if runs else ROUND)
    assert obs.recording.endswith("obs 1.mkv" if runs else "obs 2.mkv") and not asked(obs, "StopRecord")
    r._trial_due()
    r._command("rec_stop", None)
    assert [x.label for x in recindex.load_index(str(tmp_path))] == ["Coal Tower"]


@pytest.mark.parametrize("cmd", ["start", "rec_start"])
def test_a_round_waits_for_an_obs_that_takes_long_to_end_the_file(obs, tmp_path, monkeypatch, cmd):
    monkeypatch.setattr(obstrial, "SETTLE_S", 0.0)
    was, free = obs.more, [None]

    def more(kind, data):
        if kind == "StopRecord":
            free[0] = time.monotonic() + 0.6
        if kind == "GetRecordStatus" and free[0] and time.monotonic() < free[0]:
            return 100, {"outputActive": True}
        return was(kind, data)
    obs.more = more
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._trial.due = 0
    r._trial_due()
    r._command(cmd, dict(MAP))
    assert r.recording and obs.recording.endswith("obs 2.mkv")


@pytest.mark.parametrize("cmd", ["start", "rec_start"])
def test_a_lost_answer_while_it_waits_does_not_cost_the_round(obs, tmp_path, cmd):
    was, lost = obs.more, []
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    r._trial_ends = time.monotonic() + 10

    def more(kind, data):
        if kind == "GetRecordStatus" and not lost:
            lost.append(1)
            raise OSError("cut")
        return was(kind, data)
    obs.more = more
    r._command(cmd, dict(MAP))
    assert lost and r.recording and obs.recording.endswith("obs 2.mkv")


@pytest.mark.parametrize("cmd", ["start", "rec_start"])
@pytest.mark.parametrize("free", [False, True])
def test_a_trial_that_is_stopped_beside_the_thread_at_that_moment_does_not_cost_the_round(obs, tmp_path, monkeypatch, cmd, free):
    """``free``: OBS says it does nothing any more, and only the recorder does not know yet that it was stopped."""
    r = rec(obs, tmp_path)
    r._command("trial", None)
    t, asks, over_, ready = r._trial, [], r._trial_over, r._source.ready
    monkeypatch.setattr(r, "_trial_over", lambda *a: bool(asks) and over_(*a))         # the first question got lost

    def beside():
        with r._air_lock:
            r._stopped = (t.a["mark"], r._air["source"].stop_beside(r._air, 5))
            t.stopped(r._stopped[1])
            r._air = None

    def once(c, folder):
        asks.append(1)
        if len(asks) > 1:
            return ready(c, folder)
        if free:
            beside()
        said = ready(c, folder)
        if not free:
            beside()
        return said
    monkeypatch.setattr(r._source, "ready", once)
    r._command(cmd, dict(MAP))
    assert r.recording and obs.recording.endswith("obs 2.mkv") and r._trial is None
    assert asked(obs, "StopRecord") == ["StopRecord"] and videos(tmp_path) == ["obs 2.mkv"] and r._air["mark"] is r.active["mark"]


def test_a_trial_at_another_port_is_not_forgotten_for_a_recording_here(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    here = r.cfg
    r.cfg = obsrec.replace(here, port=1)
    r.active = {"since": time.time(), "mark": object(), "t": 1.0}
    assert not r._trial_before("start", dict(MAP)) and not r._trial_over("start", dict(MAP))
    r._trial_after("start")
    assert r._trial is not None and obs.recording
    r._trial.due = 0
    r._trial_due()
    assert r._trial is None and not obs.recording and r.active is not None
    r.active, r.cfg = None, here


def test_a_file_put_in_its_place_before_it_was_looked_at_stays(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with r._air_lock:                                       # stopped beside the thread, which is at something that takes long
        r._stopped = (r._air["mark"], r._air["source"].stop_beside(r._air, 5))
        r._trial.stopped(r._stopped[1])
        r._air = None
    (tmp_path / "other").write_bytes(b"something else")
    os.replace(tmp_path / "other", tmp_path / "obs 1.mkv")
    over(r)
    assert last(r)["left"] == "obs 1.mkv" and (tmp_path / "obs 1.mkv").read_bytes() == b"something else"


def test_a_recording_of_the_users_is_not_waited_for(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    over(r)
    obs.recording = str(tmp_path / "theirs.mkv")
    begun = time.monotonic()
    r._command("start", dict(MAP))
    assert not r.recording and time.monotonic() - begun < 5


class Alone:
    """Fog Scout's own recording, as far as it is asked here."""
    name, can, late = "own", frozenset(), False

    def __init__(self):
        self.stops = 0

    def foreign(self, c, a, unseen=False):
        return False

    def stop(self, c, a):
        self.stops += 1
        return ""


def test_a_trial_obs_did_not_answer_for_is_never_asked_of_another_source(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    other = Alone()
    r._command("use", other)
    assert r._source is other
    r.active = {"since": time.time(), "mark": object(), "t": 1.0}
    r.cfg = obsrec.replace(r.cfg, port=1)                   # … nor at another place
    r._on_air()
    air = r._air
    assert air["mark"] is r.active["mark"] and air["source"] is other
    assert not r._trial_before("start", dict(MAP))
    r._trial_after("start")
    assert obs.recording and other.stops == 0 and r._trial is not None
    r._trial.due = 0
    r._trial_due()
    assert not obs.recording and other.stops == 0 and r.active is not None and r._air is air and r._trial is None
    r.active = None


# ------------------------------------------------------------------ voices the user did not switch on
def sources(obs, **kinds):
    """OBS says of what kind its sources are, and what a sound source listens to."""
    was = obs.more
    obs.inputs.update({n: {"muted": False} for n in kinds})

    def more(kind, data):
        if kind == "GetInputList":
            return 100, {"inputs": [{"inputName": n, "inputKind": kinds.get(n, ("wasapi_input_capture", ""))[0]} for n in obs.inputs
                                    if n in kinds or n == "Mic/Aux"]}
        if kind == "GetInputSettings" and data["inputName"] in kinds:
            return 100, {"inputSettings": {"window": kinds[data["inputName"]][1]}}
        return was(kind, data)
    obs.more = more


THEIRS = {"Headset": ("wasapi_input_capture", ""), "Voices": (obsrec.AUDIO_KIND, "Discord:Chrome_WidgetWin_1:Discord.exe"),
          "Music": (obsrec.AUDIO_KIND, "x:y:music.exe")}


@pytest.mark.parametrize("on, names", [((), ("Headset", "Voices")), (("audio_mic",), ("Voices",)), (("audio_discord",), ("Headset",)),
                                       (("audio_mic", "audio_discord"), ())])
def test_a_voice_in_the_users_own_sources_is_told_before_it_is_recorded(obs, tmp_path, on, names):
    sources(obs, **THEIRS)
    r = rec(obs, tmp_path, audio=True, **{k: k in on for k in ("audio_mic", "audio_discord")})
    r._command("trial", ())
    if names:
        assert last(r) == {"what": VOICES, "names": names, "inside": False} and not asked(obs, *WRITES)          # nothing is changed either
        assert all(n in obstrial.text(**last(r)) for n in names)
        r._command("trial", names[1:])                      # another one than they were told of
        assert told(r)[-1] == (VOICES if names[1:] != names else RUNS)
        r._command("trial", names)
    assert told(r)[-1] == RUNS and obs.recording


def test_they_are_told_where_the_sound_is_left_to_them_too(obs, tmp_path):
    sources(obs, **THEIRS)
    r = rec(obs, tmp_path)                                  # nobody mutes OBS's own microphone then
    r._command("trial", ())
    assert last(r)["names"] == ("Headset", "Mic/Aux", "Voices") and not asked(obs, *WRITES)
    r._command("trial", last(r)["names"])
    assert told(r)[-1] == RUNS


ALL = "wasapi_output_capture"


@pytest.mark.parametrize("kw, names", [
    (dict(audio=True), ("PC sound",)),                      # OBS's own is muted, theirs is not
    (dict(audio=False), ("Desktop-Audio", "Mic/Aux", "PC sound")),
    (dict(audio=True, audio_desktop=True), ("Desktop-Audio", "PC sound")),
    (dict(audio=True, audio_discord=True), ()),
    (dict(audio=False, audio_discord=True), ("Mic/Aux",))])
def test_all_that_is_heard_on_the_pc_holds_discord_too(obs, tmp_path, kw, names):
    sources(obs, **{"PC sound": (ALL, ""), "Desktop-Audio": (ALL, "")})
    r = rec(obs, tmp_path, **kw)
    r._command("trial", ())
    if names:
        assert last(r)["names"] == names and not asked(obs, *WRITES)
        assert (obstrial.NEVER in obstrial.text(**last(r))) is not kw.get("audio_desktop", False)     # it is heard in ours as well then
        r._command("trial", names)
    assert told(r)[-1] == RUNS and obs.recording


@pytest.mark.parametrize("desktop", [False, True])
def test_in_ours_the_sound_of_the_pc_is_told_when_it_is_heard(obs, tmp_path, desktop):
    r = own(obs, tmp_path, audio_desktop=desktop)
    was = obs.more
    obs.collections[OURS[1]]["inputs"].update({"Desktop-Audio": {"muted": False}, "PC sound": {"muted": False}})

    def more(kind, data):
        if kind == "GetInputList":
            return 100, {"inputs": [{"inputName": n, "inputKind": ALL if n in ("PC sound", "Desktop-Audio") else ""} for n in obs.inputs]}
        return was(kind, data)
    obs.more = more
    r._command("trial", ())
    names = ("Desktop-Audio", "PC sound") if desktop else ("PC sound",)
    assert last(r) == {"what": VOICES, "names": names, "inside": True} and not obs.recording
    r._command("trial", names)
    assert told(r)[-1] == RUNS and obs.collections[OURS[1]]["inputs"]["Desktop-Audio"]["muted"] is not desktop


def test_a_source_the_user_put_into_ours_is_told_and_obs_goes_back(obs, tmp_path):
    r = own(obs, tmp_path)
    was = obs.more
    obs.collections[OURS[1]]["inputs"]["Headset"] = {"muted": False}

    def more(kind, data):
        if kind == "GetInputList":
            return 100, {"inputs": [{"inputName": n, "inputKind": "wasapi_input_capture" if n == "Headset" else ""} for n in obs.inputs]}
        return was(kind, data)
    obs.more = more
    r._command("trial", ())
    assert last(r) == {"what": VOICES, "names": ("Headset",), "inside": True} and not obs.recording and tuple(obs.at) == HOME
    r._command("trial", ("Headset",))
    assert told(r)[-1] == RUNS and obs.recording


def test_what_they_said_yes_to_counts_for_that_obs_only(obs, tmp_path):
    sources(obs, **THEIRS)
    r = rec(obs, tmp_path, audio=True, audio_mic=False, audio_discord=False)
    names = ("Headset", "Voices")
    r._command("trial", names)                              # said of another one, or before the program was started
    assert told(r) == [VOICES] and not obs.recording
    r._trial_told = (1, False)
    r._command("trial", names)
    assert told(r) == [VOICES] and not obs.recording
    r._command("trial", names)
    assert told(r) == [RUNS]


# ------------------------------------------------------------------ the program ends, the connection breaks off
def test_quitting_ends_it(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._command("quit", None)
    assert not obs.recording and videos(tmp_path) == [] and told(r) == [RUNS, CUT]


def test_quitting_while_the_file_is_looked_at(obs, tmp_path, monkeypatch):
    go = threading.Event()
    monkeypatch.setattr(obsrec, "media_duration", lambda *a, **k: go.wait(10) and 4.0)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._trial.due = 0
    r._trial_due()
    threading.Timer(0.2, go.set).start()
    r._command("quit", None)
    assert videos(tmp_path) == [] and told(r)[-1] == CUT


def test_quitting_while_the_thread_is_at_something_that_takes_long(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "QUIT_GRACE_S", 0.05)
    r = rec(obs, tmp_path)
    gate, inside = threading.Event(), threading.Event()
    monkeypatch.setattr(r, "_find_unindexed", lambda: (inside.set(), gate.wait(20)))
    r.start()
    r.trial()
    r.find_unindexed()
    assert inside.wait(20) and obs.recording
    r.quit()
    end = time.monotonic() + 10
    while obs.recording and time.monotonic() < end:
        time.sleep(0.01)
    assert not obs.recording                                # stopped beside the thread
    gate.set()
    r.join(20)
    assert not r.is_alive() and videos(tmp_path) == [] and asked(obs, "StopRecord") == ["StopRecord"]


def test_a_connection_that_breaks_off_is_tried_again_until_obs_has_stopped(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
        assert told(r) == [RUNS, LOST] and r._trial.due > time.monotonic() + 1 and not r.held
        r._trial.due = 0
        r._trial_due()
        assert told(r) == []                                # said once
    assert obs.recording
    r._trial.due = 0
    r._trial_due()
    assert last(r) == {"what": CUT, "left": "obs 1.mkv"} and not obs.recording      # in between OBS may have done anything
    assert videos(tmp_path) == ["obs 1.mkv"]


@pytest.mark.parametrize("later", [1.0, 6.0])
def test_what_the_user_records_after_a_stop_whose_answer_got_lost_stays(obs, tmp_path, later):
    """OBS had said how long the trial was, and its file is gone: only the user's is there."""
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    r._trial.a["seen_ms"] = 4000
    real_length(obs, r._trial.a["since"] + later)
    obs.recording = str(tmp_path / "theirs.mkv")
    (tmp_path / "theirs.mkv").write_bytes(b"mine")
    (tmp_path / "obs 1.mkv").unlink()
    r._trial.due = 0
    with later_by(r, obs, 9.0):
        r._trial_due()
    assert videos(tmp_path) == ["theirs.mkv"]
    if later > 2:
        assert told(r)[-1] == STOLEN and obs.recording and not asked(obs, "StopRecord")


def test_a_slow_answer_makes_the_trial_no_younger(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obssource, "OUTPUT_SLACK_MS", 100)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    real_length(obs, r._trial.a["since"])
    was = obs.more

    def slow(kind, data):
        said = was(kind, data)
        if kind == "GetRecordStatus":
            time.sleep(0.3)
        return said
    obs.more = slow
    time.sleep(0.05)
    over(r)
    assert told(r)[-1] == LATER and not obs.recording and videos(tmp_path) == []


def test_after_a_lost_connection_a_recording_of_the_users_is_not_stopped(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    r._trial.a["since"] -= 60                               # a minute later the user records
    was = obs.more
    obs.more = lambda kind, data: (100, {"outputActive": True, "outputDuration": 3000}) if kind == "GetRecordStatus" else was(kind, data)
    r._trial.due = 0
    r._trial_due()
    assert told(r)[-1] == STOLEN and obs.recording and not asked(obs, "StopRecord") and videos(tmp_path) == ["obs 1.mkv"]


def test_it_is_asked_less_often_after_a_while_and_never_forgotten(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._trial.begun -= obstrial.OFTEN_S
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    assert r._trial is not None and told(r)[-1] == LOST and r._trial.due > time.monotonic() + obsrec.STOP_RETRY_S + 1
    r._game, r._next_check = True, 0.0                      # DBD starts: OBS is set up for it all the same, and first of all it is stopped
    r._recheck()
    assert not obs.recording and r._trial is None


def test_it_is_stopped_in_time_while_the_thread_is_at_something_that_takes_long(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obstrial, "TRIAL_S", 0.3)
    monkeypatch.setattr(obstrial, "LEAST_S", 0.3)
    r = own(obs, tmp_path)
    gate, inside = threading.Event(), threading.Event()
    monkeypatch.setattr(r, "_find_unindexed", lambda: (inside.set(), gate.wait(30)))
    r.start()
    try:
        r.trial()
        r.find_unindexed()
        assert inside.wait(20)
        end = time.monotonic() + 15
        while obs.recording and time.monotonic() < end:
            time.sleep(0.02)
        assert not obs.recording and not gate.is_set()
        gate.set()
        end = time.monotonic() + 15
        while not any(k == "obs_trial" and d["what"] == TRACKS for k, d in list(r.posted.queue)) and time.monotonic() < end:
            time.sleep(0.02)
        assert told(r) == [RUNS, CHECKS, TRACKS] and videos(tmp_path) == [] and asked(obs, "StopRecord") == ["StopRecord"]
        assert tuple(obs.at) == HOME                        # and it went back, though another one had stopped it
    finally:
        gate.set()
        r.quit()
        r.join(20)


def test_at_the_quit_obs_goes_back_too_when_it_was_stopped_beside_the_thread(obs, tmp_path):
    r = own(obs, tmp_path)
    r._command("trial", None)
    with r._air_lock:
        r._stopped = (r._air["mark"], r._air["source"].stop_beside(r._air, 5))
        r._trial.stopped(r._stopped[1])
        r._air = None
    assert not obs.recording and tuple(obs.at) == OURS
    was, busy = r.own.leave, [1, 1]
    r.own.leave = lambda c: obsown.BUSY if busy and busy.pop() else was(c)      # OBS still writes: there is no later at the quit
    r._command("quit", None)
    assert tuple(obs.at) == HOME and videos(tmp_path) == []


def test_the_time_obs_takes_to_answer_the_start_counts(obs, tmp_path, monkeypatch):
    r = rec(obs, tmp_path)
    was = r._source.start
    monkeypatch.setattr(r._source, "start", lambda c: (was(c), time.sleep(0.5)))
    before = time.monotonic()
    r._command("trial", None)
    assert r._trial.due < before + obstrial.TRIAL_S + 0.5


def test_a_start_whose_answer_got_lost_is_stopped_as_soon_as_obs_answers(obs, tmp_path, monkeypatch):
    r = rec(obs, tmp_path)
    was = r._source.start

    def start(c):
        was(c)
        raise obssource.AnswerLost("cut", None)
    monkeypatch.setattr(r._source, "start", start)
    r._command("trial", None)
    assert told(r)[0] == LOST and not obs.recording and videos(tmp_path) == ["obs 1.mkv"]


def test_an_obs_that_takes_long_to_answer_the_start_makes_it_no_longer(obs, tmp_path, monkeypatch):
    for name, s in (("TRIAL_S", 0.3), ("MOST_S", 0.4), ("LEAST_S", 0.2)):
        monkeypatch.setattr(obstrial, name, s)
    r = rec(obs, tmp_path)
    was = r._source.start
    monkeypatch.setattr(r._source, "start", lambda c: (was(c), time.sleep(0.5)))
    r._command("trial", None)
    assert not obs.recording and told(r) == [RUNS, CUT] and videos(tmp_path) == []      # hardly begun: nothing is said about its picture


def slow(obs, answers=True):
    """OBS takes the start and records nothing until ``begins()``."""
    was, waits = obs.more, []

    def more(kind, data):
        if kind == "StartRecord" and not waits:
            waits.append(1)
            if not answers:
                raise OSError("cut")
            return 100, {}
        return was(kind, data)

    def begins():
        obs.recording = str(pathlib.Path(obs.record_dir) / "late.mkv")
        pathlib.Path(obs.recording).write_bytes(b"trial")
    obs.more = more
    return begins


def again(r):
    r._trial.due = 0
    r._trial_due()


@pytest.mark.parametrize("answers", [True, False])
def test_a_trial_obs_is_slow_to_begin_is_stopped_all_the_same(obs, tmp_path, answers):
    begins = slow(obs, answers)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    again(r)
    again(r)
    assert told(r) == ([RUNS, START] if answers else [LOST, CUT]) and r._trial is not None and not asked(obs, "StopRecord")
    begins()
    again(r)
    assert last(r) == {"what": CUT, "left": "late.mkv"} and told(r) == [CUT]
    assert r._trial is None and not obs.recording and videos(tmp_path) == ["late.mkv"]
    r._command("start", dict(MAP))
    assert r.recording


def test_a_slow_trial_is_stopped_also_when_it_was_asked_for_beside_the_thread(obs, tmp_path):
    begins = slow(obs)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._stopped, r._air = (r._trial.a["mark"], ""), None      # _trial_beside: there was nothing to stop
    again(r)
    begins()
    again(r)
    assert not obs.recording and r._trial is None and told(r) == [RUNS, START, CUT]


def test_it_is_not_waited_for_longer_and_obs_goes_back(obs, tmp_path):
    r = own(obs, tmp_path)
    begins = slow(obs)
    r._command("trial", None)
    again(r)
    r._command("trial", None)                               # a click meanwhile hears the same
    assert told(r) == [RUNS, START, START] and asked(obs, "StartRecord") == ["StartRecord"] and tuple(obs.at) == OURS
    r._trial.begun -= obstrial.BEGINS_S
    again(r)
    assert told(r) == [] and r._trial is None and tuple(obs.at) == HOME
    begins()
    r._trial_due()
    assert obs.recording


@pytest.mark.parametrize("cmd", ["start", "early", "rec_start"])
@pytest.mark.parametrize("when", ["never", "before", "at the start"])
def test_a_round_does_not_wait_for_a_slow_trial_and_is_not_lost_to_it(obs, tmp_path, cmd, when):
    begins = slow(obs)
    r = rec(obs, tmp_path)
    r._game = True
    r._command("trial", None)
    again(r)
    if when == "before":
        begins()
    was, held = obs.more, []

    def more(kind, data):
        if when == "at the start" and kind == "StartRecord":
            begins()
            return 500, {}
        held.append(kind)
        return was(kind, data)
    obs.more = more
    begun = time.monotonic()
    r._command(cmd, dict(MAP))
    assert r.recording and obs.recording and r._trial is None and time.monotonic() - begun < 1
    assert told(r) == [RUNS, START] + [TAKEN] * (when == "before") and "StopRecord" not in held
    file = pathlib.Path(obs.recording).name
    assert file == ("obs 1.mkv" if when == "never" else "late.mkv")
    r._trial_due()
    r._command("rec_stop", None)
    assert [x.label for x in recindex.load_index(str(tmp_path))] == ["Coal Tower"] and len(videos(tmp_path)) == 1


def test_a_round_obs_refuses_is_not_said_to_be_recorded(obs, tmp_path):
    slow(obs)
    r = rec(obs, tmp_path)
    r._command("trial", None)
    again(r)
    was = obs.more
    obs.more = lambda kind, data: (500, {}) if kind == "StartRecord" else was(kind, data)
    r._command("start", dict(MAP))
    assert not r.recording and r._missed and not obs.recording


def test_a_trial_the_user_stopped_in_obs_is_not_waited_for(obs, tmp_path):
    """Its file is there: it ran. What they record a few seconds later is theirs."""
    r = rec(obs, tmp_path)
    r._command("trial", None)
    obs.recording = None
    again(r)
    assert told(r) == [RUNS, START] and r._trial is None


def test_an_error_after_a_command_does_not_end_the_thread(obs, tmp_path, monkeypatch, caplog):
    r = rec(obs, tmp_path)
    fails = []

    def due():
        if not fails:
            fails.append(1)
            raise ValueError("unheard of")
    monkeypatch.setattr(r, "_trial_due", due)
    r.start()
    try:
        r.poll()
        end = time.monotonic() + 20
        while not fails and time.monotonic() < end:
            time.sleep(0.01)
        r.cmds.put(("rec_start", dict(MAP)))
        while not r.recording and r.is_alive() and time.monotonic() < end:
            time.sleep(0.01)
        assert fails and r.recording and "unheard of" in caplog.text
    finally:
        r.quit()
        r.join(20)


def test_a_new_click_asks_at_once(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._command("trial", None)                               # it runs: nothing more
    assert told(r) == [RUNS] and asked(obs, "StartRecord") == ["StartRecord"]
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    r._command("trial", None)
    assert told(r) == [LOST, CUT, RUNS] and asked(obs, "StartRecord", "StopRecord") == ["StartRecord", "StopRecord", "StartRecord"]


def test_a_new_click_hears_that_obs_still_does_not_answer(obs, tmp_path):
    """The page has said "it runs" at the click: without a word it would say so for good, its button off."""
    r = rec(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
        r._command("trial", None)
        assert told(r) == [RUNS, LOST, LOST]


# ------------------------------------------------------------------ with our own profile
def own(obs, tmp_path, **kw):
    r = rec(obs, tmp_path, audio=True, **kw)
    r._command("own_make", None)
    assert stored(tmp_path).made
    told(r)
    obs.requests.clear()
    return r


def test_ours_is_tried_out_in_ours_and_obs_goes_back(obs, tmp_path, eyes):
    eyes["tracks"] = 5
    r = own(obs, tmp_path)
    before = obs.users()
    assert tuple(obs.at) == HOME
    r._command("trial", None)
    assert told(r) == [RUNS] and tuple(obs.at) == OURS and obs.recording and r.cfg.audio
    over(r)
    assert told(r) == [CHECKS, LATER] and tuple(obs.at) == HOME and obs.users() == before and not obs.moved_busy
    assert not stored(tmp_path).half and stored(tmp_path).place == "out" and r._own_where == ""
    assert r._routed is None and not r._own_sound               # what was known of ours counts for the user's set-up no more
    eyes["tracks"] = 1
    r._command("trial", None)
    over(r)
    assert last(r) == {"what": TRACKS, "got": 1, "want": 5}


def test_every_failure_and_the_end_of_the_program_lead_back(obs, tmp_path):
    r = own(obs, tmp_path)
    was = obs.more
    for refused, word in (("SetInputMute", SOUND), ("StartRecord", START)):
        obs.more = lambda kind, data, refused=refused: (500, {}) if kind == refused else was(kind, data)
        r._command("trial", None)
        assert told(r) == [word] and tuple(obs.at) == HOME, word
    obs.more = was
    r._command("trial", None)
    assert tuple(obs.at) == OURS
    r._command("quit", None)
    assert tuple(obs.at) == HOME and not obs.recording and not obs.moved_busy


def test_in_ours_it_begins_only_when_what_is_off_is_muted_for_certain(shared, tmp_path, monkeypatch):
    r, ours = loud_in_ours(shared, tmp_path)
    told(r)
    home, n = tuple(shared.at), len(shared.requests)
    monkeypatch.setattr(r, "_audio", lambda c: "")          # that one saw nothing wrong
    shared.at_request = lambda _n, kind: 702 if kind == "SetInputMute" else None
    r._command("trial", None)
    assert told(r) == [SOUND] and not ours["Mic/Aux"]["muted"] and tuple(shared.at) == home
    assert "StartRecord" not in {k for k, _d in shared.requests[n:]}
    shared.at_request = None
    r._command("trial", None)
    assert told(r) == [RUNS] and ours["Mic/Aux"]["muted"] and shared.recording


def test_when_the_user_left_ours_in_the_game_nothing_known_of_it_counts_any_more(shared, tmp_path):
    r, _ours = loud_in_ours(shared, tmp_path)
    r._command("game", True)
    shared.replay = False
    assert r._own_where == "in" and r._routed is not None
    shared.at[:] = HOME
    told(r)
    r._command("trial", None)
    assert told(r) == [PROFILE] and tuple(shared.at) == HOME
    assert r._own_where == "out" and r._routed is None and not r._own_sound


def test_an_obs_that_was_busy_when_dbd_started_is_not_moved_for_a_trial_either(obs, tmp_path):
    r = own(obs, tmp_path)
    obs.stream = True
    r._command("game", True)
    obs.stream = False
    r._command("trial", None)
    assert told(r) == [PROFILE] and tuple(obs.at) == HOME and not asked(obs, "StartRecord")


def test_a_click_on_the_set_up_ends_it(obs, tmp_path):
    r = rec(obs, tmp_path)
    r._command("trial", None)
    r._command("own_want", True)
    assert told(r) == [RUNS, CUT] and not obs.recording and videos(tmp_path) == []


def test_obs_that_cannot_go_into_ours_records_nothing(obs, tmp_path):
    r = own(obs, tmp_path)
    obs.at[0] = "Another"                                   # the user went somewhere else in OBS
    obs.profiles["Another"], obs.videos["Another"] = {}, {}
    r._command("trial", None)
    assert last(r) == {"what": PROFILE, "own": obsown.CHOSEN} and obs.at[0] == "Another" and not asked(obs, "StartRecord")
    assert obstrial.text(**last(r)) == obsown.text(obsown.CHOSEN)


def test_a_way_back_that_broke_off_is_gone_later(obs, tmp_path):
    r = own(obs, tmp_path)
    r._command("trial", None)
    with without_obs(r):
        r._trial.due = 0
        r._trial_due()
    was, r.own.leave = r.own.leave, lambda c: (_ for _ in ()).throw(obsrec.ObsError("cut"))
    r._trial.due = 0
    r._trial_due()
    assert not obs.recording and tuple(obs.at) == OURS
    r.own.leave = was
    r._own_due()
    assert tuple(obs.at) == HOME


def test_an_obs_that_is_there_for_fog_scout_only_stays_in_ours(near, tmp_path, eyes):
    obs = near()
    eyes["tracks"] = 5
    r = own(obs, tmp_path)
    assert tuple(obs.at) == OURS
    r._command("trial", None)
    over(r)
    assert told(r)[-1] == LATER and tuple(obs.at) == OURS


def test_wherever_the_connection_breaks_off_nothing_records_on(near, tmp_path, monkeypatch):
    """Every single request of a trial is once the last one that is answered."""
    monkeypatch.setattr(obsrec, "RECHECK_S", 0)
    n = 0
    while True:
        folder = tmp_path / str(n)
        folder.mkdir()
        obs = near(inputs=CAMERA)
        obs.record_dir = str(folder)
        r = own(obs, folder)
        r.cfg = obsrec.replace(r.cfg, folder=str(folder))
        first, cut = obs.count, [False]

        def at(count, _kind, first=first, n=n, cut=cut):
            if count == first + n + 1:
                cut[0] = True
                raise OSError("cut")
        obs.at_request = at
        r._command("trial", None)
        if r._trial is not None:
            r._trial.due = 0
        for _i in range(3):
            if r._trial is not None:
                r._trial.due = 0
            r._command("mark", None)
            seen(r)
        r._own_next = 0.0
        r._own_due()
        assert not obs.recording and tuple(obs.at) == HOME and not obs.moved_busy, n
        left = [d["left"] for k, d in list(r.posted.queue) if k == "obs_trial" and d.get("left")]
        assert videos(folder) == left and (cut[0] or not left), n               # what stays is named, and only after a cut
        if not cut[0]:
            break
        n += 1
    assert n > 30


# ------------------------------------------------------------------ the texts
def test_every_word_has_its_text():
    words = {v for k, v in vars(obstrial).items() if k.isupper() and isinstance(v, str)} - {obstrial.LEFT, obstrial.NEVER}
    assert words - {PROFILE} == set(obstrial.TEXTS)
    assert all(obstrial.text(w, got=1, want=2, names=("x",)) for w in obstrial.TEXTS) and json.dumps(sorted(words))
    assert obstrial.NEVER in obstrial.text(VOICES, names=("x",)) and obstrial.NEVER not in obstrial.text(VOICES, names=("x",), inside=True)
    assert "Bild und Spielton werden beim nächsten Start von DBD geprüft." in obstrial.text(LATER)
