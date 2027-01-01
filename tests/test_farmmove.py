"""FSC-0132: a recording is copied onto another drive so that the original can go afterwards: only what was read back from there and is
the same counts, and whatever happens nothing half is left. Small invented files."""
import errno
import hashlib
import os
import sys
import threading
import time

import pytest

from fogscout import farmmove, fsops
from fogscout.farmmove import Damaged, Mover, Part, Stopped

BLOCK = 64 * 1024


@pytest.fixture
def place(tmp_path, monkeypatch):
    """(recordings folder, target): a round with its inputs, a little over five blocks."""
    monkeypatch.setattr(farmmove, "BLOCK", BLOCK)
    monkeypatch.setattr(farmmove, "SYNC_EVERY", 2 * BLOCK)
    src, dst = tmp_path / "Rec", tmp_path / "Far"
    (src / "Farming").mkdir(parents=True)
    dst.mkdir()
    (src / "Farming" / "a.mkv").write_bytes(bytes(range(256)) * 1300)
    (src / "Farming" / "a.inputs.json").write_bytes(b"{}")
    os.utime(src / "Farming" / "a.mkv", (1_700_000_000, 1_700_000_000))
    return str(src), str(dst)


NAMES = ("Farming/a.mkv", "Farming/a.inputs.json")


def go():
    return False


def test_a_copy_is_whole_and_changes_nothing(place):
    src, dst = place
    before = {n: open(os.path.join(src, n), "rb").read() for n in NAMES}
    parts = farmmove.copy(src, NAMES, dst, go)
    assert [p.name for p in parts] == list(NAMES) and sorted(os.listdir(dst)) == sorted(os.path.basename(p.path) for p in parts)
    for p in parts:
        data, own = open(p.path, "rb").read(), os.stat(os.path.join(src, p.name))
        assert data == before[p.name] and (p.size, p.sha256) == (len(data), hashlib.sha256(data).hexdigest()) and p.ident == fsops.identity(own)
        assert int(os.stat(p.path).st_mtime) == int(own.st_mtime) and farmmove.PART_RE.fullmatch(os.path.basename(p.path))
        assert os.path.splitext(p.path)[1] == ".tmp"                                    # no list takes it for a video
    assert before == {n: open(os.path.join(src, n), "rb").read() for n in NAMES}


@pytest.mark.parametrize("size", [0, 1, 4095, 4096, 4097, BLOCK, BLOCK + 1, 3 * BLOCK])
def test_every_length_is_read_back_to_its_end(place, size):
    src, dst = place
    data = os.urandom(size)
    with open(os.path.join(src, "b.mkv"), "wb") as fh:
        fh.write(data)
    [part] = farmmove.copy(src, ["b.mkv"], dst, go)
    assert b"".join(farmmove._from_disk(part.path)) == data == open(part.path, "rb").read()


@pytest.mark.parametrize("at", [0, 100_000, -1])
def test_one_wrong_byte_is_noticed(place, monkeypatch, at):
    src, dst = place
    utime = os.utime

    def later(path, **k):
        if str(path).endswith(".tmp"):
            with open(path, "r+b") as fh:
                fh.seek(at, 0 if at >= 0 else 2)
                b = fh.read(1)
                fh.seek(-1, 1)
                fh.write(bytes([b[0] ^ 1]))
        utime(path, **k)
    monkeypatch.setattr(os, "utime", later)
    with pytest.raises(Damaged):
        farmmove.copy(src, NAMES[:1], dst, go)
    assert os.listdir(dst) == [] and len(os.listdir(os.path.join(src, "Farming"))) == 2


def test_a_shorter_file_is_not_the_same(place):
    [part] = farmmove.copy(place[0], NAMES[:1], place[1], go)
    assert farmmove.same(part.path, part.size, part.sha256, go)
    assert not farmmove.same(part.path, part.size + 1, part.sha256, go) and not farmmove.same(part.path, part.size, "0" * 64, go)


def test_it_is_read_from_the_drive_and_not_from_memory(place, monkeypatch):
    """What was written is on the drive before it is compared, and then the way around the memory is taken."""
    done, sync, utime = [], os.fsync, os.utime
    monkeypatch.setattr(os, "fsync", lambda fd: done.append("sync") or sync(fd))
    monkeypatch.setattr(os, "utime", lambda *a, **k: done.append("time") or utime(*a, **k))
    real = farmmove._from_disk
    monkeypatch.setattr(farmmove, "_from_disk", lambda p: done.append("read") or real(p))
    farmmove.copy(place[0], NAMES[:1], place[1], go)
    assert done == ["sync", "sync", "sync", "time", "read"]                              # every two blocks, and at the end


@pytest.mark.parametrize("error", [errno.ENOSPC, errno.EIO])
@pytest.mark.parametrize("which", [0, 1])
def test_a_drive_that_is_full_or_gone_leaves_nothing_half(place, monkeypatch, error, which):
    src, dst = place
    real, n = os.fsync, [0]
    bad = {0: 2, 1: 4}[which]                                                            # in the video, in the file after it

    def sync(fd):
        n[0] += 1
        if n[0] == bad:
            raise OSError(error, "x")
        real(fd)
    monkeypatch.setattr(os, "fsync", sync)
    with pytest.raises(OSError) as e:
        farmmove.copy(src, NAMES, dst, go)
    assert e.value.errno == error and os.listdir(dst) == [] and len(os.listdir(os.path.join(src, "Farming"))) == 2


def test_a_recording_that_changes_meanwhile_is_not_taken(place):
    src, dst = place
    path, calls = os.path.join(src, NAMES[0]), []

    def stop():
        calls.append(1)
        if len(calls) == 3:
            with open(path, "ab") as fh:
                fh.write(b"more")
        return False
    with pytest.raises(Damaged):
        farmmove.copy(src, NAMES[:1], dst, stop)
    assert os.listdir(dst) == []


@pytest.mark.parametrize("name", ["../x.mkv", "C:/x.mkv", "", "a/b/c.mkv"])
def test_only_a_file_of_the_folder_is_copied(place, tmp_path, name):
    (tmp_path / "x.mkv").write_bytes(b"x")
    with pytest.raises(OSError):
        farmmove.copy(place[0], [name], place[1], go)
    assert os.listdir(place[1]) == []


def test_it_stops_at_the_next_block(place):
    """In every block of the copy, and while it is read back."""
    src, dst = place
    calls = []
    farmmove.copy(src, NAMES[:1], dst, lambda: calls.append(1))
    [os.remove(os.path.join(dst, n)) for n in os.listdir(dst)]
    assert len(calls) == 7 + 6                                                           # six blocks and the end, six blocks
    for k in range(1, len(calls) + 1):
        seen = []
        with pytest.raises(Stopped):
            farmmove.copy(src, NAMES[:1], dst, lambda: seen.append(1) or len(seen) == k)
        assert len(seen) == k and os.listdir(dst) == []


# ------------------------------------------------------------------ what a hard end leaves
def test_only_our_own_left_part_files_go(tmp_path):
    folder, old = str(tmp_path), time.time() - 2 * fsops.STALE_TMP_S
    names = {".a.mkv.%d.0123abcd.tmp" % os.getpid(): True, ".a.mkv.1.0123abcd.tmp": False, ".b.mkv.1.0123abcd.tmp": False,
             "a.mkv": False, "a.mkv.1.0123abcd.tmp": False, ".a.mkv.%d.0123abcd.tmp.mkv" % os.getpid(): False, ".a.mkv.1.0123abcg.tmp": False, ".a.mkv.x.0123abcd.tmp": False, "x.tmp": False}
    for n in names:
        (tmp_path / n).write_bytes(b"x")
        os.utime(tmp_path / n, (old, old))
    (tmp_path / ".d.mkv.1.0123abcd.tmp").mkdir()
    assert farmmove.sweep(folder) == 1                                                   # made just now, of another start: it may still write
    assert set(os.listdir(folder)) == {n for n, goes in names.items() if not goes} | {".d.mkv.1.0123abcd.tmp"}


def test_a_part_of_an_earlier_start_goes_when_it_is_old(tmp_path, monkeypatch):
    for n in (".a.mkv.1.0123abcd.tmp", "a.mkv"):
        (tmp_path / n).write_bytes(b"x")
    now = time.time()
    monkeypatch.setattr(farmmove.time, "time", lambda: now + fsops.STALE_TMP_S - 60)
    assert farmmove.sweep(str(tmp_path)) == 0
    monkeypatch.setattr(farmmove.time, "time", lambda: now + fsops.STALE_TMP_S + 60)
    assert farmmove.sweep(str(tmp_path)) == 1 and os.listdir(tmp_path) == ["a.mkv"]
    assert farmmove.sweep(str(tmp_path / "away")) == 0


# ------------------------------------------------------------------ the thread
def _wait(cond, s=10.0):
    end = time.monotonic() + s
    while not cond() and time.monotonic() < end:
        time.sleep(0.005)
    return cond()


def test_one_at_a_time_and_a_stop_does_not_wait(place):
    said, gate = [], threading.Event()
    m = Mover(lambda key, result: said.append((key, result)))
    assert not m.busy and m.start("a", lambda stop: (gate.wait(10), stop())[1])
    assert m.busy and not m.start("b", lambda stop: 1) and m.key == "a"
    t = time.monotonic()
    m.stop()                                                                             # its drive hangs
    assert time.monotonic() - t < 1 and m.busy and said == []
    gate.set()
    assert _wait(lambda: not m.busy) and said == [("a", True)]
    assert m.start("c", lambda stop: farmmove.copy(*[place[0], NAMES, place[1]], stop))    # the stop was for the one before
    assert _wait(lambda: len(said) == 2) and [type(p) for p in said[1][1]] == [Part, Part]


def test_what_went_wrong_is_told_and_no_path_logged(place, caplog):
    said = []
    m = Mover(lambda key, result: said.append(result))
    with caplog.at_level("INFO"):
        m.start("a", lambda stop: farmmove.copy(place[0], ["none.mkv"], place[1], stop))
        assert _wait(lambda: said) and isinstance(said[0], FileNotFoundError)
    assert "FileNotFoundError" in caplog.text and "none.mkv" not in caplog.text and place[0] not in caplog.text


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' own mode")
def test_the_thread_waits_behind_the_other_programs():
    import ctypes
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetCurrentThread.restype, k.SetThreadPriority.argtypes = ctypes.c_void_p, (ctypes.c_void_p, ctypes.c_int)

    def again(_stop):
        return k.SetThreadPriority(k.GetCurrentThread(), farmmove.THREAD_MODE_BACKGROUND_BEGIN), ctypes.get_last_error()
    said = []
    Mover(lambda _key, result: said.append(result)).start("a", again)
    assert _wait(lambda: said) and said[0] == (0, 400)                                   # ERROR_THREAD_MODE_ALREADY_BACKGROUND


@pytest.mark.skipif(sys.platform != "win32", reason="Windows' way of reading")
@pytest.mark.parametrize("size", [1, 4096, 5000, 8192, 8193, 20480])
def test_a_drive_that_refuses_to_read_on_from_within_a_sector_is_read_in_full(tmp_path, monkeypatch, size):
    """As FAT may: error 87 where NTFS tells the end of the file."""
    import ctypes
    path, data, real, at = tmp_path / "a", bytes(range(256)) * 80 + b"x", ctypes.WinDLL, [0]
    path.write_bytes(data[:size])

    class Kernel:
        def __init__(self, *a, **k):
            self._k = real(*a, **k)
            self.ReadFile = self._read
            self.CreateFileW, self.CloseHandle = self._k.CreateFileW, self._k.CloseHandle

        class _Read:
            def __init__(self, k):
                self._k = k

            def __call__(self, h, buf, most, n, _o):
                if at[0] % 512:
                    ctypes.set_last_error(87)
                    return 0
                self._k.ReadFile.argtypes = self.argtypes
                ok = self._k.ReadFile(h, buf, most, n, None)
                at[0] += n._obj.value
                return ok

        @property
        def _read(self):
            return self._Read(self._k)
    monkeypatch.setattr(farmmove, "BLOCK", 8192)
    monkeypatch.setattr(ctypes, "WinDLL", Kernel)
    assert b"".join(farmmove._from_disk(str(path))) == data[:size] and at[0] == size
