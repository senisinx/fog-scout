"""The program is quit while OBS records and the recorder's thread is at something that takes long: OBS is stopped all the same,
once, and the recording is filed as ever. A stand-in for OBS, made-up files; the test decides when the thread may go on."""
import os
import sys
import threading
import time

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fogscout import filekey, fsops, obsrec  # noqa: E402
from test_obsrec import FakeObs, _recorder  # noqa: E402

R = obsrec.Recorder


class Obs(FakeObs):
    """Like OBS it answers several connections at once; it counts them."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.connections = 0

    def serve(self, conn):
        self.connections += 1
        theirs = conn.dup()

        def answer():
            try:
                super(Obs, self).serve(theirs)
            except (OSError, ValueError):
                pass
            finally:
                theirs.close()
        threading.Thread(target=answer, daemon=True).start()

    def asked(self, kind):
        return [k for k, _d in self.requests].count(kind)


def _until(true, what=""):
    end = time.time() + 30                                            # only ends a test that failed
    while not true():
        assert time.time() < end, what
        time.sleep(0.005)


@pytest.fixture
def obs(tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "QUIT_GRACE_S", 0.01)
    monkeypatch.setattr(obsrec, "QUIT_STOP_S", 60.0)
    monkeypatch.setattr(obsrec, "RENAME_WAIT", 0.0)
    monkeypatch.setattr(obsrec, "picture_check", lambda *a: None)
    monkeypatch.setattr(obsrec.shutil, "disk_usage", lambda _p: type("Du", (), {"free": 2 ** 41, "total": 2 ** 42, "used": 2 ** 41}))
    o = Obs(record_dir=str(tmp_path), replay=True)
    o.start()
    yield o
    o.stop()


class Gate:
    """``hold(owner, name)``: whoever calls that stops there until ``open()``."""
    def __init__(self, monkeypatch):
        self.patch, self.reached, self.free = monkeypatch, threading.Event(), threading.Event()

    def hold(self, owner, name, first=False):
        real = getattr(owner, name)

        def slow(*a, **k):
            out = real(*a, **k) if first else None
            self.reached.set()
            assert self.free.wait(60)
            return out if first else real(*a, **k)
        self.patch.setattr(owner, name, slow)

    def open(self):
        self.free.set()


@pytest.fixture
def gate(monkeypatch):
    g = Gate(monkeypatch)
    yield g
    g.open()


OLDER = time.time() - 3600


def _older(folder):
    """A recording of before, to be moved."""
    with open(os.path.join(folder, "older.mkv"), "wb") as f:
        f.write(b"older")
    obsrec.save_index(folder, [obsrec.Recording(t=OLDER, file="older.mkv")])


KINDS = {"round": ("start", {"label": "Coal Tower", "role": "killer"}), "early": ("early", {}),
         "by hand": ("rec_start", {}), "paused": ("rec_start", {})}


def _records(r, obs, kind):
    r.start()
    cmd, meta = KINDS[kind]
    r.cmds.put((cmd, dict(meta, t=time.time())))
    _until(lambda: obs.recording and r._air is not None, "no recording")
    r.cmds.put(("mark", time.time()))
    if kind == "paused":
        r.cmds.put(("rec_pause", True))
        _until(lambda: obs.paused)


def _busy(r, gate, monkeypatch, at):
    if at == "a rename":
        gate.hold(fsops, "create_exclusive")
        r.cmds.put(("farming", (OLDER, True, "older.mkv")))
    else:
        monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
        monkeypatch.setattr(obsrec, "_run", lambda *a, **k: (1, b"no"))
        gate.hold(*{"a cut": (obsrec, "_run"), "a look at the tracks": (R, "_written_tracks")}[at])
        r.cmds.put(("clip", {"label": "Coal Tower"}))
    assert gate.reached.wait(30)


@pytest.mark.parametrize("at", ["a rename", "a cut", "a look at the tracks"])
@pytest.mark.parametrize("kind", KINDS)
def test_obs_is_stopped_while_the_recorder_is_busy(obs, tmp_path, monkeypatch, gate, kind, at):
    _older(str(tmp_path))
    r, _posted = _recorder(obs, str(tmp_path), pre=False, instant=True, farming_sub=True, merge=False)
    _records(r, obs, kind)
    r.active.update(sources=["dbd"], tracks=5)                        # as set up at the start: not looked at again now
    _busy(r, gate, monkeypatch, at)
    r.quit()
    _until(lambda: obs.recording is None, "OBS records on")           # and the recorder is held still
    assert r.is_alive() and obs.asked("StopRecord") == 1 and len(obsrec.load_index(str(tmp_path))) == 1
    gate.open()
    r.join(30)
    assert not r.is_alive() and r.active is None and obs.asked("StopRecord") == 1
    new = [e for e in obsrec.load_index(str(tmp_path)) if e.t != OLDER]
    assert len(obsrec.load_index(str(tmp_path))) == 2
    assert len(new) == 1 and len(new[0].marks) == 1 and os.path.exists(tmp_path / new[0].file) and not new[0].file.startswith("obs ")
    assert bool(new[0].extra.get("manual")) is (KINDS[kind][0] == "rec_start") and "tracks" not in new[0].extra


def test_a_stop_obs_refuses_is_asked_for_again(obs, tmp_path, monkeypatch, gate):
    _older(str(tmp_path))
    r, _posted = _recorder(obs, str(tmp_path), pre=False, farming_sub=True)
    _records(r, obs, "round")
    _busy(r, gate, monkeypatch, "a rename")
    obs.stop_fails = 3
    r.quit()
    _until(lambda: obs.recording is None)
    gate.open()
    r.join(30)
    assert obs.asked("StopRecord") == 4 and len(obsrec.load_index(str(tmp_path))) == 2


def test_a_recording_that_is_not_ours_any_more_is_left_alone(obs, tmp_path, monkeypatch, gate):
    _older(str(tmp_path))
    r, _posted = _recorder(obs, str(tmp_path), pre=False, farming_sub=True)
    _records(r, obs, "round")
    r.active["seen_ms"] = 10 ** 9                                     # ours was far longer than the one OBS makes now
    _busy(r, gate, monkeypatch, "a rename")
    r.quit()
    _until(lambda: r._stopped is not None)
    gate.open()
    r.join(30)
    assert obs.recording and not obs.asked("StopRecord") and len(obsrec.load_index(str(tmp_path))) == 1


@pytest.mark.parametrize("why", ["nothing of ours", "obs was not there"])
def test_no_connection_when_there_is_nothing_to_stop(obs, tmp_path, monkeypatch, gate, why):
    _older(str(tmp_path))
    r, _posted = _recorder(obs, str(tmp_path), pre=False, farming_sub=True)
    if why == "nothing of ours":
        r.start()
        obs.recording = "the user's own.mkv"
    else:
        _records(r, obs, "round")
        r._reachable = False
    _busy(r, gate, monkeypatch, "a rename")
    before, looked = obs.connections, []
    lock = r._air_lock

    class Counted:
        def acquire(self, *a, **k):
            looked.append(1)
            return lock.acquire(*a, **k)

        def release(self):
            lock.release()

        __enter__, __exit__ = lock.__enter__, lock.__exit__
    r._air_lock = Counted()
    r.quit()
    _until(lambda: len(looked) > 3)                                   # it looked again and again
    assert obs.connections == before
    gate.open()
    r.join(30)
    assert bool(obs.recording) is (why == "nothing of ours")          # the recorder itself asks, as ever


def test_a_round_being_filed_is_not_stopped_again(obs, tmp_path, gate):
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    _records(r, obs, "round")
    gate.hold(R, "_file_away")
    r.cmds.put(("game", True))
    r.cmds.put(("game", False))
    assert gate.reached.wait(30) and obs.recording is None
    before = obs.connections
    r.quit()
    gate.open()
    r.join(30)
    assert obs.connections == before and obs.asked("StopRecord") == 1 and len(obsrec.load_index(str(tmp_path))) == 1


@pytest.mark.parametrize("kind", ["start", "early", "rec_start"])
def test_nothing_starts_once_the_program_was_quit(obs, tmp_path, monkeypatch, gate, kind):
    _older(str(tmp_path))
    r, _posted = _recorder(obs, str(tmp_path), pre=False, farming_sub=True)
    r.start()
    _busy(r, gate, monkeypatch, "a rename")
    r.cmds.put((kind, {"t": time.time(), "label": "Coal Tower"}))
    r.quit()
    gate.open()
    r.join(30)
    assert not r.is_alive() and not obs.asked("StartRecord") and obs.recording is None


@pytest.mark.parametrize("kind", ["round", "by hand"])
def test_a_start_under_way_at_the_quit_is_stopped_again(obs, tmp_path, gate, kind):
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    gate.hold(R, "_start_record", first=True)
    r.start()
    cmd, meta = KINDS[kind]
    r.cmds.put((cmd, dict(meta, t=time.time())))
    assert gate.reached.wait(30) and obs.recording
    r.quit()
    gate.open()
    r.join(30)
    assert obs.recording is None and obs.asked("StopRecord") == 1 and len(obsrec.load_index(str(tmp_path))) == 1


def test_a_quit_the_recorder_comes_to_itself_needs_no_second_connection(obs, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "QUIT_GRACE_S", 30.0)
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    _records(r, obs, "round")
    before = obs.connections
    r.quit()
    r.join(30)
    assert obs.connections == before + 1 and obs.asked("StopRecord") == 1 and len(obsrec.load_index(str(tmp_path))) == 1
    _until(lambda: not [t for t in threading.enumerate() if t.name == "obs-stop"])


def test_the_tail_and_an_entry_that_waits_are_brought_by_the_quit(obs, tmp_path, monkeypatch, gate):
    """The idle work, which does both else, is left out once the program was quit."""
    _older(str(tmp_path))
    r, _posted = _recorder(obs, str(tmp_path), pre=False, farming_sub=True, tail_s=0.01)
    done = []
    monkeypatch.setattr(R, "IDLE_WAIT_S", 0.0)
    for name in ("_look_at_space", "_expire_farming", "_make_room", "_settle_parts", "_recheck"):
        monkeypatch.setattr(R, name, lambda self, name=name, **k: done.append(name) if self._leaving.is_set() and not k else None)
    _records(r, obs, "round")
    late = tmp_path / "late.mkv"
    late.write_bytes(b"late")
    _busy(r, gate, monkeypatch, "a rename")
    r._entry_later(filekey.of(str(tmp_path), "late.mkv", filekey.place_at(str(tmp_path))), obsrec.Recording(t=6.0, file="late.mkv"))
    r._pending = ({"label": "The tail"}, time.time() - 1)
    r.quit()
    gate.open()
    r.join(30)
    names = [e.file for e in obsrec.load_index(str(tmp_path))]
    assert sorted(names)[1:] == ["Farming/older.mkv", "late.mkv"] and "The tail" in min(names) and not r._late and not done


def test_it_ends_by_itself(obs, tmp_path, monkeypatch):
    """With a clock of its own: tried again and again, and no longer than the program waits for the recorder."""
    from fogscout import app
    monkeypatch.undo()
    assert obsrec.QUIT_STOP_S + obsrec.QUIT_GRACE_S < app.QUIT_RECORDER_S
    r, _posted = _recorder(obs, str(tmp_path), pre=False)
    r._begin({"t": time.time(), "label": "Coal Tower"})
    obs.stop_fails, now, begun = 10 ** 6, [1000.0], []

    class Clock:
        def wait(self, seconds):
            now[0] += seconds
            begun.append(now[0])
            return False
    monkeypatch.setattr(time, "monotonic", lambda: now[0])
    r._left_at, r._at_quit = 1000.0, Clock()
    r._stop_beside()
    assert begun[-1] == 1000.0 + obsrec.QUIT_STOP_S and obs.asked("StopRecord") == len(begun) - 1 == 11
    assert r._stopped is None and r._air_lock.acquire(blocking=False)
