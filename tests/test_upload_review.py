"""FSC-0021 (second review, triage 26.12.2026): only a sound that is certain goes up, once, and nothing waiting is lost.
The number in a name is the triage's. Not every case shows the earlier fault: many use names that came with its fix and
could not run before, some are controls that always passed. Those of the blockers after it, each run against the code of
before, are in test_upload_blockers.py and test_upload_editor.py."""
import contextlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
import types

import pytest

from fogscout import fsops, obsrec
from fogscout import ytupload as yt
from fogscout.app_youtube import YouTubeUpload
from test_obsrec import FakeObs, _drain, _recorder
from test_ytupload import ALL, _half_sent, _sent, _Sound, needs_ffmpeg
import test_ytupload

fake, five_tracks = test_ytupload.fake, test_ytupload.five_tracks
WIN = sys.platform == "win32"


@pytest.fixture
def obs(tmp_path):
    o = FakeObs(record_dir=str(tmp_path), replay=True)
    o.start()
    yield o
    o.stop()


def _set_up(obs, folder, **kw):
    r, posted = _recorder(obs, folder, pre=False, instant=True, clip_s=45, **kw)
    c = r._client()
    try:
        r._audio(c)
    finally:
        c.close()
    return r, posted


def _round(r, folder, t=100.0, between=lambda: None):
    r._begin({"t": t, "label": "Coal Tower", "role": "killer"})
    between()
    r._finish({})
    return obsrec.load_index(folder)[-1].extra.get("tracks", 0)


# ------------------------------------------------------------------ 1: the tracks OBS writes when it records
def test_1_the_tracks_are_those_of_the_start_not_of_the_setup(obs, tmp_path):
    r, _posted = _set_up(obs, str(tmp_path))
    obs.profile[("AdvOut", "RecTracks")] = "63"                              # changed in OBS since
    assert _round(r, str(tmp_path)) == 63
    obs.profile[("Output", "Mode")] = "Simple"
    assert _round(r, str(tmp_path), 200.0) == 0


def test_1_tracks_changed_while_it_records_are_not_known(obs, tmp_path):
    r, _posted = _set_up(obs, str(tmp_path))
    assert _round(r, str(tmp_path), between=lambda: obs.profile.update({("AdvOut", "RecTracks"): "63"})) == 0
    obs.profile[("AdvOut", "RecTracks")] = "31"
    assert _round(r, str(tmp_path), 200.0) == 31


def test_1_a_source_added_since_makes_the_tracks_unknown(obs, tmp_path):
    r, _posted = _set_up(obs, str(tmp_path))
    obs.inputs["Spotify"] = {"muted": False}                                 # a new one lies on all six tracks
    assert _round(r, str(tmp_path)) == 0


# ------------------------------------------------------------------ 2: a source that could not be moved
def test_2_a_source_that_stays_on_the_games_track_makes_the_tracks_unknown(obs, tmp_path, monkeypatch):
    obs.inputs["Spotify"] = {"muted": False}
    real = obsrec.ObsClient.request

    def request(self, kind, data=None, *a, **kw):
        if kind == "SetInputAudioTracks" and data["inputName"] == "Spotify":
            raise obsrec.ObsError("busy", 207)
        return real(self, kind, data, *a, **kw) if data is not None else real(self, kind, *a, **kw)
    monkeypatch.setattr(obsrec.ObsClient, "request", request)
    r, _posted = _set_up(obs, str(tmp_path))
    assert r._split is False and _round(r, str(tmp_path)) == 0


def test_2_a_source_without_sound_is_no_failure(obs, tmp_path):
    """Control."""
    obs.inputs["Spielaufnahme"] = {"muted": False, "video": True}
    r, _posted = _set_up(obs, str(tmp_path))
    assert _round(r, str(tmp_path)) == 31


# ------------------------------------------------------------------ 3: what the first track of a clip is
def _clip(obs, tmp_path, monkeypatch, streams, ok=True, ffmpeg="ffmpeg", profile=None, **kw):
    obs.profile.update(profile or {})
    r, posted = _set_up(obs, str(tmp_path), **kw)
    later = time.monotonic() + 600                                           # the buffer holds nothing from before the set-up
    monkeypatch.setattr(time, "monotonic", lambda: later)

    def run(args, timeout=0, stop=None):
        if args[-2] == "-i":
            return 1, b"  Duration: 00:00:20.00, start: 0.0\n" + b"".join(b"  Stream #0:%d: Audio: aac, 48000 Hz, stereo\n" % (n + 1) for n in range(streams))
        with open(args[-1], "wb") as f:
            f.write(b"clip")
        return (0 if ok else 1), b""
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: ffmpeg)
    monkeypatch.setattr(obsrec, "_run", run)
    _drain(posted)
    r._instant_clip({"label": "Coal Tower"})
    [d] = [d for k, d in _drain(posted) if k == "clip"]
    [c] = obsrec.load_clips(obsrec.clips_dir(str(tmp_path)))
    assert d["ok"] and d["mix"] is c.mix
    return c.mix


@pytest.mark.parametrize("streams, kw, certain", [
    (5, {}, True),
    (5, {"clip_sources": ("dbd",)}, True),
    (1, {}, False),                                                          # one track of a profile with five
    (1, {"clip_sources": ("dbd",)}, False),                                  # everything, Discord too
    (1, {"profile": {("AdvOut", "RecTracks"): "1"}}, True),                  # one track, and every source was chosen
    (1, {"profile": {("AdvOut", "RecTracks"): "1"}, "clip_sources": ("dbd",)}, False),
    (2, {}, False),                                                          # the layout of before 1.8.6
    (4, {"profile": {("AdvOut", "RecTracks"): "30"}}, False),                # 2–5 ticked: the first is the game's
    (5, {"ok": False}, False),                                               # not cut: the buffer as it is
    (5, {"ffmpeg": None}, False),
    (5, {"clip_sources": ()}, True),                                         # 8: nothing chosen, so nothing is in it
])
def test_3_an_instant_clip_says_whether_its_first_track_is_the_chosen_sound(obs, tmp_path, monkeypatch, streams, kw, certain):
    assert _clip(obs, tmp_path, monkeypatch, streams, **kw) is certain


def test_3_a_clip_of_before_is_not_certain():
    assert obsrec.Clip(file="a.mp4").mix is False


@needs_ffmpeg
@pytest.mark.parametrize("sources", [ALL, ()])
def test_3_a_clip_whose_sound_is_not_certain_stays_here(fake, tmp_path, five_tracks, sources):
    s = _Sound(tmp_path, five_tracks, sources=sources)
    s.add(kind="clip", mix=False)
    s.tick()
    assert not s.up.jobs and not fake.sessions and s.copies() == [] and os.path.exists(s.path)
    assert "nicht sicher" in s.told("failed")[0]["why"] and "Nur den hörbaren Ton hochladen" in s.told("failed")[0]["why"]


@needs_ffmpeg
def test_8_a_round_without_a_chosen_source_stays_here(fake, tmp_path, five_tracks):
    s = _Sound(tmp_path, five_tracks, rel="r.mkv", sources=())
    s.add(kind="round", tracks=31)
    s.tick()
    assert not s.up.jobs and not fake.sessions and "keine Quelle gewählt" in s.told("failed")[0]["why"]


# ------------------------------------------------------------------ 4: nothing is believed from settings.json
@needs_ffmpeg
def test_4_a_stored_needs_no_copy_is_looked_at_again(fake, tmp_path, five_tracks):
    job = {"rel": "Clips/a.mkv", "kind": "clip", "title": "T", "copy": "-", "mix": True}
    s = _Sound(tmp_path, five_tracks, jobs=[job])
    obsrec.save_clips(obsrec.clips_dir(s.folder), [obsrec.Clip(file="a.mkv", t=1.0, mix=True)])      # made in the editor
    s.tick()
    assert s.told("done") and yt.sound_tracks(_sent(fake, tmp_path))[0] == 1


@needs_ffmpeg
def test_4_a_stored_copy_with_every_track_is_made_again(fake, tmp_path, five_tracks):
    s = _Sound(tmp_path, five_tracks)
    os.makedirs(s.cache)
    name = os.path.join(s.cache, "0123456789abcdef.mkv")
    shutil.copyfile(five_tracks, name)
    job = {"rel": "Clips/a.mkv", "kind": "clip", "title": "T", "mix": True, "copy": os.path.basename(name),
           "copy_ident": yt.identity(os.stat(name))}
    s = _Sound(tmp_path, five_tracks, jobs=[job])
    obsrec.save_clips(obsrec.clips_dir(s.folder), [obsrec.Clip(file="a.mkv", t=1.0, mix=True)])      # made in the editor
    s.tick()
    assert s.told("done") and yt.sound_tracks(_sent(fake, tmp_path))[0] == 1 and s.copies() == []


def test_4_a_job_of_no_known_kind_needs_what_a_round_needs():
    for kind in ({}, {"kind": "other"}, {"kind": 5}):
        assert yt.Job.from_dict({"rel": "Clips/a.mkv", **kind}).kind == "round"


# ------------------------------------------------------------------ 5: ffmpeg's look at the file
@needs_ffmpeg
def test_5_a_list_that_broke_off_is_no_answer(monkeypatch, five_tracks):
    real = yt._ffmpeg

    def broken(args, stop):
        rc, err = real(args, stop)
        return rc, err[:err.index(b"Audio:")]                                # ended after the picture's line
    monkeypatch.setattr(yt, "_ffmpeg", broken)
    with pytest.raises(yt.YouTubeError):
        yt.sound_tracks(five_tracks)


@needs_ffmpeg
def test_5_a_file_without_sound_or_with_something_besides_goes_up_as_a_copy(fake, tmp_path, five_tracks):
    silent, more = str(tmp_path / "silent.mkv"), str(tmp_path / "more.mkv")
    (tmp_path / "t.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nx\n")
    run = [test_ytupload.FF, "-loglevel", "error", "-i", five_tracks]
    subprocess.run([*run, "-map", "0:v", "-c", "copy", silent], check=True)
    subprocess.run([*run, "-i", str(tmp_path / "t.srt"), "-map", "0:v", "-map", "0:a:0", "-map", "1:0", "-c", "copy", more],
                   check=True)
    assert yt.sound_tracks(silent)[::2] == (0, True) and yt.sound_tracks(more)[::2] == (1, False)
    for i, (src, tracks) in enumerate(((silent, 0), (more, 1))):
        s = _Sound(tmp_path / str(i), src)
        s.add(kind="clip")
        s.tick()
        assert s.told("done") and yt.sound_tracks(_sent(fake, tmp_path, f"s{i + 1}"))[::2] == (tracks, True)


# ------------------------------------------------------------------ 6: a choice that comes while it sends
@needs_ffmpeg
def test_6_a_part_read_before_the_choice_changed_is_not_sent(fake, tmp_path, five_tracks, monkeypatch):
    s = _half_sent(fake, monkeypatch, tmp_path, five_tracks, rel="r.mkv")
    puts, real = fake.puts, yt.send_chunk

    def late(*a, source, **k):
        def read():                                                          # as the part is about to be read
            s.up.set_state(False, ("dbd",), s.folder)
            return source()
        return real(*a, source=read, **k)
    with monkeypatch.context() as m:
        m.setattr(yt, "send_chunk", late)
        s.up._retry_at = 0.0
        s.up._tick()
    assert fake.puts == puts and not s.up.cmds.empty() and s.up._active and s.up.jobs[0].attempts == 0
    s.step()                                                                 # the choice arrives: another copy
    assert fake.sessions["s1"]["done"] == ""
    s.tick()
    assert test_ytupload._heard(_sent(fake, tmp_path, "s2")) == {"dbd"}


def test_6_send_chunk_stops_between_reading_and_sending(fake, tmp_path):
    (tmp_path / "a.mp4").write_bytes(b"x" * 1000)
    with open(tmp_path / "a.mp4", "rb") as fh:
        with pytest.raises(yt.Interrupted):
            yt.send_chunk("t", fake.base + "/upload/youtube/v3/videos?upload_id=s1", "", 0, 1000,
                          source=lambda: contextlib.nullcontext(fh), stop=lambda: fh.tell() == 1000)
        assert fh.tell() == 1000                                             # read, and then not sent
    assert not getattr(fake, "puts", 0)


def test_6_a_source_taken_out_is_handed_on_at_once():
    """The box tells the uploader itself (test_upload_queue: how and with what), not a later tick."""
    from fogscout.app_settings import SettingsTab
    calls = []
    app = types.SimpleNamespace(settings={}, _rec_setting=lambda: calls.append("set"), _yt_sound_now=lambda: calls.append("uploader"),
                                rec_clip_src_vars={"dbd": types.SimpleNamespace(get=lambda: False)})
    SettingsTab._rec_clip_source_changed(app, "dbd")
    assert calls == ["uploader", "set"]                                      # FSC-0032: before the rest, not after it


# ------------------------------------------------------------------ 7, 10: held while they are looked at
@pytest.mark.skipif(not WIN, reason="only Windows holds a file by its handle")
@needs_ffmpeg
def test_7_and_10_file_and_folder_cannot_be_swapped_under_ffmpeg(fake, tmp_path, five_tracks, monkeypatch):
    """Tried right after each run of ffmpeg, while what it read or wrote is still held; not during a run."""
    s = _Sound(tmp_path, five_tracks)
    s.add(kind="clip")
    real, tried = yt._ffmpeg, []

    def swap(args, stop):
        out = real(args, stop)
        for do in ((lambda: open(s.path, "ab")), (lambda: os.replace(s.path, s.path + "x")),
                   *(((lambda: os.rename(s.cache, s.cache + "x")), (lambda: os.remove(args[-1]))) if s.cache in args[-1] else ())):
            try:
                do()
                tried.append("done")
            except OSError:
                tried.append("held")
        return out
    monkeypatch.setattr(yt, "_ffmpeg", swap)
    s.tick()
    assert s.told("done") and len(tried) >= 10 and set(tried) == {"held"}


@pytest.mark.skipif(not WIN, reason="junctions")
def test_10_no_file_is_left_behind_a_junction(tmp_path):
    """The folder is empty afterwards – whether a file lay there for a moment is not looked at."""
    (tmp_path / "target").mkdir()
    (tmp_path / "cache").mkdir()
    link = tmp_path / "cache" / "youtube"
    subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(tmp_path / "target")], check=True, stdout=subprocess.DEVNULL)
    with pytest.raises(fsops.NotInside):
        fsops.pin_new(str(link), "a.mkv", 2)
    assert os.listdir(tmp_path / "target") == []


# ------------------------------------------------------------------ 9, 11, 12: which copies are deleted
@needs_ffmpeg
def test_9_no_copy_is_deleted_through_a_link(fake, tmp_path, five_tracks, monkeypatch):
    s = _half_sent(fake, monkeypatch, tmp_path, five_tracks)
    with monkeypatch.context() as m:
        m.setattr(yt.fsops, "linked_root", lambda _p, _n=1: True)
        s.up.remove("Clips/a.mkv")
        s.drain()
        assert len(s.copies()) == 1


@pytest.mark.parametrize("where", ["same", "around", "inside"])
def test_11_recordings_beside_the_copies_are_never_swept(tmp_path, where):
    cache = tmp_path / "data" / "cache" / "youtube"
    folder = {"same": cache, "around": tmp_path / "data", "inside": cache / "rec"}[where]
    folder.mkdir(parents=True)
    cache.mkdir(parents=True, exist_ok=True)
    mine = cache / "0123456789abcdef.mkv"                                    # a recording with a name like a copy's
    mine.write_bytes(b"x")
    up = yt.Uploader(lambda *a: None, cache=str(cache))
    up.configure(True, "", "", "private", "", [], {}, one_sound=True)
    up.set_state(False, ALL, str(folder))
    while not up.cmds.empty():
        up._command(*up.cmds.get())
    assert mine.exists() and not up._cache_ok()
    up._command("folder", str(tmp_path / "elsewhere"))                       # control: with a folder apart it is swept
    assert not mine.exists()


@pytest.mark.skipif(not WIN, reason="an open file cannot be deleted only on Windows")
def test_12_a_copy_that_is_held_goes_in_the_same_session(tmp_path):
    up = yt.Uploader(lambda *a: None, cache=str(tmp_path / "c" / "y"))
    os.makedirs(up.cache)
    path = os.path.join(up.cache, "0123456789abcdef.mkv")
    with open(path, "wb"):
        up._delete_copy(os.path.basename(path))
        assert os.path.exists(path)
    up._tick()
    assert not os.path.exists(path) and not up._trash


# ------------------------------------------------------------------ 13: the program ends
def test_ffmpeg_ends_when_its_progress_cannot_be_read(monkeypatch):
    """Test round 2.0: no thread starts any more (the program ends) – ffmpeg stayed, and nobody knew of it."""
    begun = []

    class Process:
        returncode = None

        def __init__(self, *_a, **_k):
            begun.append(self)

        def poll(self):
            return self.returncode

        def kill(self):
            self.returncode = 1

        def communicate(self, timeout=None):
            return None, b""

    class Thread:
        ident = None

        def __init__(self, *_a, **_k):
            pass

        def start(self):
            raise RuntimeError("can't create new thread at interpreter shutdown")
    monkeypatch.setattr(yt.obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(yt.subprocess, "Popen", Process)
    monkeypatch.setattr(yt.threading, "Thread", Thread)
    with pytest.raises(RuntimeError):
        yt._ffmpeg(["-i", "x"], lambda: False, at=lambda s: None)
    assert begun[0].returncode == 1 and not yt._RUNNING


def test_13_no_ffmpeg_starts_after_the_program_ended(monkeypatch):
    up, begun = yt.Uploader(lambda *a: None), []
    monkeypatch.setattr(yt.obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    monkeypatch.setattr(yt.subprocess, "Popen", lambda *a, **k: begun.append(a))
    up.quit()
    with pytest.raises(yt.Interrupted):
        yt._ffmpeg(["-i", "x"], up._must_stop)
    assert not begun and not yt._RUNNING


@needs_ffmpeg
def test_13_the_thread_ends_with_its_ffmpeg_and_leaves_no_copy(fake, tmp_path, five_tracks, monkeypatch):
    s = _Sound(tmp_path, five_tracks)
    s.add(kind="clip")
    real, writing = yt._ffmpeg, threading.Event()

    def slow(args, stop):
        if "-y" in args:
            writing.set()
            args = ["-re", *args]                                            # as slow as it plays
        return real(args, stop)
    monkeypatch.setattr(yt, "_ffmpeg", slow)
    s.up.start()
    assert writing.wait(60)
    time.sleep(0.3)
    s.up.quit()
    s.up.join(timeout=20)
    assert not s.up.is_alive() and not yt._RUNNING and s.copies() == [] and len(s.up.jobs) == 1


# ------------------------------------------------------------------ 14: one video, whatever got lost
def _finished_but_not_stored(fake, monkeypatch, tmp_path, five_tracks, **kw):
    """The last stored queue of an upload that Google finished: the program ended before the end was stored."""
    s = _half_sent(fake, monkeypatch, tmp_path, five_tracks, **kw)
    kept = json.loads(json.dumps(s.told("queue")[-1]))
    s.tick()
    assert s.told("done") and fake.inserts == 1 and s.copies() == []
    return kept


@needs_ffmpeg
@pytest.mark.parametrize("lost", ["copy", "file", "folder"])
def test_14_a_finished_upload_is_not_sent_again(fake, tmp_path, five_tracks, monkeypatch, lost):
    kept = _finished_but_not_stored(fake, monkeypatch, tmp_path, five_tracks)
    s = _Sound(tmp_path, five_tracks, jobs=kept)
    if lost == "file":
        os.remove(s.path)
    elif lost == "folder":
        shutil.rmtree(s.folder)
    s.tick()
    assert [d["id"] for d in s.told("done")] == ["vids1"] and fake.inserts == 1 and not s.told("failed") and not s.up.jobs


@needs_ffmpeg
def test_14_a_file_that_needs_no_copy_goes_on_after_a_restart(fake, tmp_path, five_tracks, monkeypatch):
    one = str(tmp_path / "one.mkv")
    yt.write_copy(five_tracks, one, ("", "0:a:0"), 3.0)
    monkeypatch.setattr(yt, "CHUNK", 16 * 1024)
    monkeypatch.setattr(yt, "TICK_BUDGET_S", 0.0)
    s = _Sound(tmp_path, one)
    obsrec.save_clips(obsrec.clips_dir(s.folder), [obsrec.Clip(file="a.mkv", t=1.0, mix=True)])
    s.add(kind="clip")
    s.tick(until=lambda: s.told("progress"))
    s2 = _Sound(tmp_path, one, jobs=json.loads(json.dumps(s.told("queue")[-1])))
    s2.tick()
    assert s2.told("done") and fake.inserts == 1 and bytes(fake.sessions["s1"]["data"]) == open(one, "rb").read()


@needs_ffmpeg
def test_14_the_end_is_told_before_the_copy_goes(fake, tmp_path, five_tracks, monkeypatch):
    s = _Sound(tmp_path, five_tracks)
    s.add(kind="clip")
    seen = []
    real = s.up._post
    s.up._post = lambda kind, d: (seen.append((kind, d and kind == "queue" and d[0].get("video"), len(s.copies()))), real(kind, d))
    s.tick()
    assert ("queue", "vids1", 1) in seen


# ------------------------------------------------------------------ 15: taken back is taken back
class _App(YouTubeUpload):
    def __init__(self, up, rows=()):
        self.youtube, self._yt_queued = up, {r["rel"] for r in rows}
        self.settings = _Settings()
        self._yt_ident = lambda rel: "1-1"
        self.links = []
        self.recorder = types.SimpleNamespace(folder=lambda: None, place="", set_link=lambda *a: self.links.append(a),
                                              deleting=lambda _rel: False)
        self._log = self._rec_protect = lambda *a: None
        self._role_name = lambda role: ""
        self._joined = lambda: types.SimpleNamespace(rounds=[])
        self._who_played = lambda r, _rnd: (r.role, r.killer)

    def _save_soon(self):
        raise AssertionError("later")


class _Settings(dict):
    def __init__(self, **kw):
        super().__init__(kw)
        self.disk = dict(kw)

    set = dict.__setitem__

    def save(self):
        self.disk = json.loads(json.dumps(self))
        return True


def _stored(store) -> list:
    return test_ytupload._kept(store)["jobs"]


def test_15_what_is_taken_back_or_added_is_stored_at_once(tmp_path):
    row, store, told = {"rel": "Clips/a.mp4", "kind": "clip"}, tmp_path / "q.json", []
    up = yt.Uploader(lambda *a: told.append(a), store=str(store))            # its thread is busy: it does not run
    up.configure(True, "", "", "private", "", [row], {})
    app = _App(up, [row])
    app._yt_dequeue("Clips/a.mp4")
    assert _stored(store) == []
    for kind, data in told[:]:                                               # what was told before, the change last
        if kind == "queue":
            app._youtube_event(kind, data)
    assert _stored(store) == [] and app._yt_queued == set()
    assert app._yt_enqueue("clip", "Clips/b.mp4", "", "", "", 0.0, mix=True)
    assert [(r["rel"], r["mix"]) for r in _stored(store)] == [("Clips/b.mp4", True)]


def test_15_the_last_state_is_stored_when_the_program_ends(tmp_path):
    row, store = {"rel": "Clips/a.mp4", "kind": "clip"}, tmp_path / "q.json"
    up = yt.Uploader(lambda *a: None, store=str(store))
    up.configure(True, "", "", "private", "", [row, {"rel": "Clips/b.mp4", "kind": "clip"}], {})
    up.start()
    app = _App(up, [row])
    up.remove("Clips/a.mp4")
    for job in (yt.Job(rel="Clips/c.mp4", kind="clip", video="v", ident="1-1-1", folder="volume|r"),
                yt.Job(rel="Clips/d.mp4", kind="clip", video="w")):              # nobody knows which file, and where
        up.told[job.video] = yt._done_event(job)
    app._yt_quit()
    assert not up.is_alive() and [r["rel"] for r in _stored(store)] == ["Clips/b.mp4"]
    assert app.links == [("clip", "Clips/c.mp4", "v", "1-1-1", "volume|r")]


def test_15_a_thread_that_never_took_the_queue_over_empties_nothing(tmp_path):
    store = tmp_path / "q.json"
    store.write_text('{"jobs": [{"rel": "Clips/a.mp4"}], "quota": {}}', encoding="utf-8")
    app = _App(yt.Uploader(lambda *a: None, store=str(store)), [{"rel": "Clips/a.mp4"}])
    assert not app._yt_enqueue("clip", "Clips/b.mp4", "", "", "", 0.0)       # not known yet what waits there
    app._yt_quit()
    assert _stored(store) == [{"rel": "Clips/a.mp4"}]


def test_15_the_program_stores_after_it_told_the_uploader_to_end():
    """The order in App.quit, read from its source."""
    import inspect
    from fogscout.app import App
    src = inspect.getsource(App.quit)
    assert src.index("self._yt_quit") < src.index("self.settings.save") and "self.youtube.quit" not in src


# ------------------------------------------------------------------ 17: the drive is gone, not the file
def test_17_a_folder_that_is_gone_drops_no_job(fake, tmp_path):
    test_ytupload._video(str(tmp_path / "rec"), "Clips/a.mp4", 1024)
    s = _Sound(tmp_path, None, rel="Clips/a.mp4", one_sound=False)
    s.add(kind="clip")
    s.up.add(yt.Job(rel="Clips/b.mp4", kind="clip", title="B"))
    s.drain()
    away = str(tmp_path / "away")
    os.rename(s.folder, away)                                                # pulled; the app says so up to 5 s later
    for _i in range(yt.MAX_ATTEMPTS + 2):
        s.step()
    assert len(s.up.jobs) == 2 and not s.told("failed") and "nicht da" in s.up.status and s.up.jobs[0].attempts == 0
    os.rename(away, s.folder)
    s.tick()
    assert [d["rel"] for d in s.told("done")] == ["Clips/a.mp4"] and [d["rel"] for d in s.told("failed")] == ["Clips/b.mp4"]


def test_17_pause_sources_and_folder_come_together():
    up = yt.Uploader(lambda *a: None)
    app = types.SimpleNamespace(youtube=up, _yt_folder_at=0.0, _yt_folder=(None, ""), _yt_sent=None, _yt_pause_wanted=lambda: True,
                                recorder=types.SimpleNamespace(where=lambda: ("R", "volume|r")), settings={"rec_clip_sources": ["dbd"]})
    up.on = True
    YouTubeUpload._youtube_tick(app)
    told = [up.cmds.get() for _i in range(up.cmds.qsize())]
    assert [cmd for cmd, _arg in told] == ["pause", "state"]                 # FSC-0073: the pause before the folder is looked for
    up._command(*told[1])
    assert (up.paused, up.sources, up.folder, up.place) == (True, ("dbd",), "R", "volume|r")


# ------------------------------------------------------------------ 18: the day's count
def test_18_a_changed_setting_does_not_set_the_count_back(monkeypatch):
    up = yt.Uploader(lambda *a: None)
    now = time.time()
    stored = {"day": yt.quota_day(now), "used": 0, "uploads": 3}
    up.configure(True, "", "", "private", "", [], stored)
    up._command(*up.cmds.get())
    up.quota.spend(now)
    up.configure(True, "", "", "public", "", [], stored)                     # the settings do not know the fourth yet
    up._command(*up.cmds.get())
    assert up.quota.uploads == 4 and up.privacy == "public"


@needs_ffmpeg
def test_18_an_upload_counts_for_the_day_it_is_opened(fake, tmp_path, five_tracks, monkeypatch):
    s = _Sound(tmp_path, five_tracks)
    s.add(kind="clip")
    clock, real = [time.time()], yt.write_copy
    monkeypatch.setattr(yt, "time", types.SimpleNamespace(**{k: getattr(time, k) for k in (
        "perf_counter", "monotonic", "strftime", "localtime", "gmtime", "sleep")}, time=lambda: clock[0]))

    def long(*a, **k):
        clock[0] += 86400                                                    # the copy takes past the end of the day
        return real(*a, **k)
    monkeypatch.setattr(yt, "write_copy", long)
    s.tick()
    assert s.told("done") and s.up.quota.day == yt.quota_day(clock[0]) and s.up.quota.uploads == 1


# ------------------------------------------------------------------ 20: the diagnosis
def test_20_the_diagnosis_names_no_file():
    up = yt.Uploader(lambda *a: None)
    up.jobs = [yt.Job(rel="Clips/Spieler privat.mp4")]
    up._give_up(up.jobs[0], "x", True)
    assert up.status and "privat" not in up.status + up.diag_line()
    up.jobs = [yt.Job(rel="a.mp4")]
    up._failed(up.jobs[0], yt.YouTubeError("C:/x", "net"))
    assert "letzter Fehler=net" in up.diag_line() and "C:/x" not in up.diag_line()      # the status line may say it


@needs_ffmpeg
def test_20_no_status_names_the_file(fake, tmp_path, five_tracks):
    s = _Sound(tmp_path, five_tracks, rel="Clips/privat.mkv")
    s.add(kind="clip")
    s.tick()
    said = [t for t, _ok in s.told("status")]
    assert s.told("done") and len(said) >= 2 and not any("privat" in t for t in said)


# ------------------------------------------------------------------ the editor's clips (3)
def test_3_the_clips_list_and_the_queue_take_over_what_is_certain(tmp_path):
    from fogscout.app_recordings import RecordingsTab
    added, queued = [], []
    app = types.SimpleNamespace(recorder=types.SimpleNamespace(folder=lambda: None, add_clip=lambda **m: added.append(m["mix"])),
                                _yt_auto_clip=lambda *a, **k: queued.append(k["mix"]))
    rec = obsrec.Recording(t=1.0, file="a.mkv")
    win = types.SimpleNamespace(saved_seconds={}, saved_mix={"a.mp4": True, "b.mp4": False}, saved_shared={},
                                saved_key=dict.fromkeys(("a.mp4", "b.mp4", "c.mp4")))
    for out in ("a.mp4", "b.mp4", "c.mp4"):
        RecordingsTab._clip_saved(app, rec, out, win)
    assert added == queued == [True, False, False]
    folder = str(tmp_path)
    obsrec.save_clips(folder, [obsrec.Clip(file="a.mp4", t=1.0, mix=True), obsrec.Clip(file="b.mp4", t=2.0)])
    assert [c.mix for c in obsrec.load_clips(folder)] == [True, False]
