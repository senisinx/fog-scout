"""FSC-0132: a farming round goes into the folder chosen for them, on another drive too, and back – and whatever happens on its way, it is
in the list once and its video is there. Drives are made up (``sticks``), files small, the copying runs in place of its thread."""
import dataclasses
import errno
import os
import shutil
import time
import types

import pytest

from fogscout import farmmove, filekey, fsops, obsrec, recindex, recroots
from fogscout.recindex import load_index, save_index
import test_farming_folder
from test_farming_folder import GB, T, _awake, _file, _recorder, _spot, _work

sticks = test_farming_folder.sticks

NAMES = {"file": "a.mkv", "pre": "a (Vorlauf).mkv", "inputs": "a.mkv.inputs.json", "events": "a.mkv.events.json"}
FULL = {n: (n.encode() + bytes(range(256))) * 40 for n in NAMES.values()}


class Power(BaseException):
    """The plug is pulled."""


@pytest.fixture(autouse=True)
def at_once(monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    monkeypatch.setattr(farmmove, "RETRY_S", 0.0)
    monkeypatch.setattr(farmmove, "FULL_RETRY_S", 0.0)
    monkeypatch.setattr(farmmove, "BLOCK", 4096)
    monkeypatch.setattr(farmmove, "_in_background", lambda: None)

    def start(self, key, work):
        self.key = key
        self._stop.clear()
        self._run(key, work, self._stop.is_set)
        return True
    monkeypatch.setattr(farmmove.Mover, "start", start)
    monkeypatch.setattr(farmmove.shutil, "disk_usage", lambda _p: shutil._ntuple_diskusage(1000 * GB, 0, 500 * GB))


def _round(folder, sub="", mark=True, farming=True, t=T, only=False, **kw):
    """A round with all that belongs to it in the index and the folder; ``mark``: it waits for its way."""
    pre = sub and sub + "/"
    names = {k: pre + n for k, n in NAMES.items() if k == "file" or not only}
    for n in names.values():
        path = os.path.join(folder, *n.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as fh:
            fh.write(FULL[os.path.basename(n)])
    r = obsrec.Recording(t=t, end=t + 900, size=len(FULL["a.mkv"]), farming=farming, marks=[3.0], extra={"tracks": 3}, **{**names, **kw})
    if mark:
        r.extra["move"] = dict(farmmove.WAIT)
    save_index(folder, load_index(folder) + [r])
    return r


def _start(sticks, **cfg):
    r = _recorder(sticks, **{"farming_days": 0, **cfg})
    r.protect(())
    return r


def _go(r, n=12):
    for _ in range(n):
        r.moves.poke()
        r.moves.step()
        _work(r)


def _later(r, monkeypatch):
    """The copy lies there long enough, and nothing waits any more."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r.moves._later.clear()


def _listed(r):
    """What the page shows: [(start, path of the video)]."""
    recs = recroots.merged([load_index(r.folder()) if r.folder() else [], *(one.recs for one in r.others.seen())])
    return [(x.t, recroots.path_of(x, r.folder())) for x in recs]


def _files(folder):
    return sorted(os.path.relpath(os.path.join(d, n), folder).replace(os.sep, "/") for d, _s, names in os.walk(folder) for n in names
                  if n != recindex.INDEX)


def _whole(path):
    with open(path, "rb") as fh:
        return fh.read() == FULL[os.path.basename(path)]


def _arrived(r, src, dst):
    """All of it is there and nothing here."""
    [x] = load_index(dst)
    assert _files(src) == [] and load_index(src) == []
    assert _files(dst) == sorted(NAMES.values()) and all(_whole(os.path.join(dst, n)) for n in NAMES.values())
    assert {k: getattr(x, k) for k in NAMES} == NAMES and x.marks == [3.0] and x.extra == {"tracks": 3}
    assert _listed(r) == [(T, os.path.join(dst, "a.mkv"))]


# ------------------------------------------------------------------ the way there and back
@pytest.mark.parametrize("renamed", [False, True])
@pytest.mark.parametrize("a, b, sub", [("D", "E", "Farming"), ("D", "E", ""), ("E", "D", "")])
def test_a_round_goes_with_all_that_belongs_to_it(sticks, monkeypatch, a, b, sub, renamed):
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: renamed)
    copies, copy = [], farmmove.copy
    monkeypatch.setattr(farmmove, "copy", lambda *x: copies.append(1) or copy(*x))
    _round(sticks[a], sub, farming=a == "D")
    r = _start(sticks)
    _go(r)
    _arrived(r, sticks[a], sticks[b])
    assert load_index(sticks[b])[0].farming is (b == "E") and len(copies) == (not renamed)
    assert r.moves.held == {} and not [k for k, _d in r.said if k in ("warn", "deleted")]
    r.moves.step()
    assert r.moves._due == float("inf")                                          # nothing more is looked for


@pytest.mark.parametrize("renamed", [False, True])
@pytest.mark.parametrize("a, b", [("D", "E"), ("E", "D")])
@pytest.mark.parametrize("before", [True, False])
def test_whenever_it_ends_the_round_is_there_once_and_the_next_start_goes_on(sticks, tmp_path, monkeypatch, a, b, renamed, before):
    """The end comes before or after each thing that is written, named or deleted, one after the other."""
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: renamed)
    left = [0]

    def ends(real):
        def call(*args, **kw):
            left[0] -= 1
            if left[0] == 0 and before:
                raise Power
            real(*args, **kw)
            if left[0] == 0:
                raise Power
        return call
    for mod, name in ((farmmove, "save_index"), (fsops, "create_exclusive"), (fsops, "delete_inside")):
        monkeypatch.setattr(mod, name, ends(getattr(mod, name)))
    for k in range(1, 40):
        for v in (a, b):
            shutil.rmtree(sticks[v])
            os.makedirs(sticks[v])
        left[0] = 0
        _round(sticks[a], farming=a == "D")
        r, left[0] = _start(sticks), k
        try:
            _go(r)
        except Power:
            pass
        else:
            assert k == (8 if renamed else 12)
            break
        left[0] = 0
        r = _start(sticks)
        [(t, path)] = _listed(r)                                                 # once, and to be played
        assert t == T and _whole(path), k
        _go(r)
        _arrived(r, sticks[a], sticks[b])


def test_the_original_stays_a_minute_beside_its_copy(sticks, monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(farmmove, "time", types.SimpleNamespace(monotonic=lambda: now[0], time=farmmove.time.time))
    monkeypatch.setattr(farmmove, "SETTLE_S", 60.0)
    monkeypatch.setattr(farmmove, "RETRY_S", 60.0)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    assert _files(sticks["D"]) == _files(sticks["E"]) == sorted(NAMES.values()) and _listed(r) == [(T, os.path.join(sticks["E"], "a.mkv"))]
    now[0] += 59
    _go(r)
    assert len(_files(sticks["D"])) == 4
    now[0] += 1
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


@pytest.mark.parametrize("name", list(NAMES.values()))
def test_after_a_restart_the_copy_is_read_again_before_the_original_goes(sticks, monkeypatch, name):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    _go(_start(sticks))
    with open(os.path.join(sticks["E"], name), "r+b") as fh:                      # the same size
        fh.seek(5000)
        fh.write(b"x")
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r = _start(sticks)
    r.moves.step()
    _work(r)
    assert len(_files(sticks["D"])) == 4
    _go(r)
    [x] = load_index(sticks["E"])
    assert _files(sticks["D"]) == []
    got = {k: open(os.path.join(sticks["E"], getattr(x, k)), "rb").read() for k in NAMES}
    assert got == {k: FULL[n] for k, n in NAMES.items()} and len(_listed(r)) == 1


@pytest.mark.parametrize("back", ["later", "at once"])
def test_a_drive_that_goes_while_the_copy_is_read_again_says_nothing_of_it(sticks, monkeypatch, back):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    _go(_start(sticks))
    there = {n: os.stat(os.path.join(sticks["E"], n)).st_mtime_ns for n in NAMES.values()}
    r, real, folder, away = _start(sticks), farmmove.same, sticks["E"], sticks["E"] + "-away"

    def same(path, *rest):
        os.rename(folder, away)
        sticks["E"] = None
        try:
            return real(path, *rest)
        finally:
            if back == "at once":
                monkeypatch.setattr(farmmove, "same", real)
    monkeypatch.setattr(farmmove, "same", same)
    copied = []
    monkeypatch.setattr(farmmove, "copy", lambda *_a: copied.append(1) or [])
    done = r.moves.done

    def came_back(key, result):
        if back == "at once":
            os.rename(away, folder)
            sticks["E"] = folder
        done(key, result)
    monkeypatch.setattr(r.moves, "done", came_back)
    r.moves.step()
    _work(r)
    monkeypatch.setattr(farmmove, "same", real)
    monkeypatch.setattr(r.moves, "done", done)
    if back == "later":
        os.rename(away, folder)
        sticks["E"] = folder
    _awake(r)
    r.moves._later.clear()
    r.moves.poke()
    r.moves.step()
    _work(r)
    assert not copied and len(load_index(folder)) == 1 and len(_listed(r)) == 1
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    _go(r)
    assert not copied and _files(sticks["D"]) == [] and load_index(sticks["D"]) == []
    assert there == {n: os.stat(os.path.join(folder, n)).st_mtime_ns for n in NAMES.values()}


def test_a_copy_that_was_away_since_it_was_read_is_read_once_more(sticks, monkeypatch):
    """Somebody changed it at another PC, and its size is the same."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    _go(_start(sticks))
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r, folder = _start(sticks), sticks["E"]
    done = r.moves.done

    def went(key, result):
        assert all(result.values())
        sticks["E"] = None
        done(key, result)
    monkeypatch.setattr(r.moves, "done", went)
    r.moves.step()
    _work(r)
    monkeypatch.setattr(r.moves, "done", done)
    with open(os.path.join(folder, "a.mkv"), "r+b") as fh:
        fh.write(b"x")
    sticks["E"] = folder
    _awake(r)
    _go(r)
    assert _files(sticks["D"]) == [] and len(_listed(r)) == 1
    [x] = load_index(folder)
    with open(os.path.join(folder, x.file), "rb") as fh:
        assert fh.read() == FULL["a.mkv"]


def test_a_name_that_is_taken_is_left_alone(sticks):
    _file(os.path.join(sticks["E"], "a.mkv.events.json"), 3, b"x")
    _file(os.path.join(sticks["E"], "a (2).mkv"), 3, b"y")
    _file(os.path.join(sticks["E"], "a (Vorlauf).mkv"), 3, b"z")
    _round(sticks["D"])
    _go(_start(sticks))
    [x] = load_index(sticks["E"])
    assert [getattr(x, k) for k in NAMES] == ["a (3).mkv", "a (Vorlauf) (2).mkv", "a (3).mkv.inputs.json", "a (3).mkv.events.json"]
    assert _files(sticks["D"]) == [] and len(_files(sticks["E"])) == 7
    assert open(os.path.join(sticks["E"], "a (2).mkv"), "rb").read() == b"yyy"


def test_somebody_takes_the_name_at_the_last_moment(sticks, monkeypatch):
    real, once = fsops.create_exclusive, []

    def taken(src, dst):
        if os.path.basename(dst) == "a.mkv" and not once:
            once.append(_file(dst, 3, b"x"))
        real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", taken)
    _round(sticks["D"])
    r = _start(sticks)
    r.moves.step()
    _work(r)
    assert _files(sticks["E"]) == ["a.mkv"] and len(_files(sticks["D"])) == 4 and _listed(r) == [(T, os.path.join(sticks["D"], "a.mkv"))]
    _go(r)
    assert load_index(sticks["E"])[0].file == "a (2).mkv" and _files(sticks["D"]) == [] and len(_files(sticks["E"])) == 5


# ------------------------------------------------------------------ not now
@pytest.mark.parametrize("what", ["round", "recording", "trial", "ending", "quit", "unknown", "queued", "open", "link", "waiting"])
@pytest.mark.parametrize("renamed", [False, True])
def test_nothing_moves_while_a_round_runs_or_the_file_is_in_use(sticks, monkeypatch, what, renamed):
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: renamed)
    _round(sticks["D"])
    r = _start(sticks)
    free = {"round": lambda on: setattr(r, "in_round", lambda: on), "recording": lambda on: setattr(r, "active", {} if on else None),
            "trial": lambda on: setattr(r, "_trial", object() if on else None), "ending": lambda on: setattr(r, "_pending", {} if on else None),
            "quit": lambda on: r._leaving.set() if on else r._leaving.clear(), "unknown": lambda on: r.protect(None if on else ()),
            "queued": lambda on: r.protect([("d|rec", "a.mkv")] if on else ()),
            "open": lambda on: r.protect([os.path.join(sticks["D"], "a.mkv")] if on else ()),
            "link": lambda on: setattr(r, "link_due", lambda rel, place: on and (rel, place) == ("a.mkv", "d|rec")),
            "waiting": lambda on: setattr(r, "_waiting_open", on)}[what]
    free(True)
    woken, wake = [], r.others.wake
    r.others.wake = lambda *a: woken.append(a) or wake(*a)
    _go(r)
    assert _files(sticks["E"]) == [] and len(_files(sticks["D"])) == 4 and woken == []             # its drive is not even woken
    free(False)
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


@pytest.mark.parametrize("how", ["queued", "link", "changed"])
def test_a_recording_that_is_used_or_changed_meanwhile_is_copied_later(sticks, monkeypatch, how):
    _round(sticks["D"])
    r = _start(sticks)
    copy, runs = farmmove.copy, []

    def meanwhile(*a):
        parts = copy(*a)
        if not runs:
            r.protect([("d|rec", "a.mkv")] if how == "queued" else ())
            r.link_due = lambda *_a: how == "link"
            if how == "changed":
                with open(os.path.join(sticks["D"], "a.mkv.inputs.json"), "ab") as fh:
                    fh.write(b"+")
        runs.append(1)
        return parts
    monkeypatch.setattr(farmmove, "copy", meanwhile)
    r.moves.step()
    _work(r)
    assert runs == [1] and _files(sticks["E"]) == [] and len(_files(sticks["D"])) == 4
    r.protect(())
    r.link_due = lambda *_a: False
    _go(r)
    assert len(runs) == 2 and _files(sticks["D"]) == [] and len(_files(sticks["E"])) == 4 and r.moves._tries == 0


def test_the_original_stays_while_somebody_has_it(sticks, monkeypatch):
    """… since its copy was made; the list has the round once."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    _later(r, monkeypatch)
    for hold, free in ((lambda: r.protect([os.path.join(sticks["D"], "a.mkv")]), lambda: r.protect(())),
                       (lambda: setattr(r, "link_due", lambda *_a: True), lambda: setattr(r, "link_due", lambda *_a: False))):
        hold()
        _go(r)
        assert len(_files(sticks["D"])) == 4 and _listed(r) == [(T, os.path.join(sticks["E"], "a.mkv"))]
        free()
    delete = fsops.delete_inside
    monkeypatch.setattr(fsops, "delete_inside", lambda _f, p, *_a: (_ for _ in ()).throw(PermissionError(13, "open")))
    _go(r)
    assert len(_files(sticks["D"])) == 4 and len(load_index(sticks["D"])) == 1 and r.moves._tries == 0
    monkeypatch.setattr(fsops, "delete_inside", delete)
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


def test_an_original_that_is_another_file_by_now_is_not_deleted(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    _file(os.path.join(sticks["D"], "a.mkv"), 7, b"n")
    _later(r, monkeypatch)
    _go(r)
    assert open(os.path.join(sticks["D"], "a.mkv"), "rb").read() == b"n" * 7 and len(_files(sticks["D"])) == len(_files(sticks["E"])) == 4
    assert "move" not in load_index(sticks["D"])[0].extra and len(_listed(r)) == 2


@pytest.mark.parametrize("at", [1, 5, 9])
def test_a_round_that_begins_stops_the_copying_at_once(sticks, monkeypatch, at):
    _round(sticks["D"])
    r = _start(sticks)
    asked, copy = [], farmmove.copy
    r.in_round = lambda: bool(asked) and len(asked) >= at

    def counted(folder, names, target, stop):
        return copy(folder, names, target, lambda: asked.append(1) or stop())
    monkeypatch.setattr(farmmove, "copy", counted)
    r.moves.step()
    _work(r)
    assert len(asked) == at and _files(sticks["E"]) == [] and r.moves._tries == 0
    touched = []
    monkeypatch.setattr(r.others, "wake", lambda *a: touched.append(a))
    _go(r)
    assert touched == [] and len(_files(sticks["D"])) == 4


def test_a_copy_that_is_done_as_a_round_begins_gets_its_name_after_it(sticks, monkeypatch):
    _round(sticks["D"])
    r = _start(sticks)
    copy, runs, begun = farmmove.copy, [], [False]

    def last(*a):
        parts = copy(*a)
        runs.append(1)
        begun[0] = True
        return parts
    monkeypatch.setattr(farmmove, "copy", last)
    r.in_round = lambda: begun[0]
    _go(r)
    assert load_index(sticks["E"]) == [] and all(n.endswith(".tmp") for n in _files(sticks["E"]))
    r.moves.sweep(sticks["E"])                                                   # these are no left ones
    begun[0] = False
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])
    assert runs == [1]


def test_nothing_is_tried_for_an_entry_without_its_video(sticks):
    _round(sticks["D"])
    os.remove(os.path.join(sticks["D"], "a.mkv"))
    r = _start(sticks)
    _go(r)
    assert _files(sticks["E"]) == [] and [v for _k, v in r.moves._later.items()] == [float("inf")]


@pytest.mark.parametrize("name, what", [(n, w) for n in NAMES.values() for w in ("gone", "shorter")])
def test_a_copy_that_somebody_was_at_in_between_is_made_again_before_the_original_goes(sticks, monkeypatch, name, what):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    path = os.path.join(sticks["E"], name)
    os.remove(path) if what == "gone" else _file(path, 5)
    _later(r, monkeypatch)
    r.moves._sure = {k: 0.0 for k in r.moves._sure}
    r.moves.poke()
    r.moves.step()
    _work(r)
    assert all(_whole(os.path.join(sticks["D"], n)) for n in NAMES.values())
    _go(r)
    [x] = load_index(sticks["E"])
    assert _files(sticks["D"]) == [] and {k: open(os.path.join(sticks["E"], getattr(x, k)), "rb").read() for k in NAMES} == {
        k: FULL[n] for k, n in NAMES.items()}


@pytest.mark.parametrize("copy", ["whole", "altered", "gone"])
def test_with_the_original_gone_the_copy_is_all_there_is(sticks, monkeypatch, copy):
    """Whatever became of it, it is never deleted, and an entry says where it is."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    _go(_start(sticks))
    os.remove(os.path.join(sticks["D"], "a.mkv"))
    path = os.path.join(sticks["E"], "a.mkv")
    if copy == "altered":
        _file(path, 7, b"x")
    elif copy == "gone":
        os.remove(path)
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r = _start(sticks)
    _go(r)
    assert os.path.exists(path) is (copy != "gone") and [x.file for x in load_index(sticks["E"])] == ["a.mkv"]
    assert [x.file for x in load_index(sticks["D"])] == (["a.mkv"] if copy == "gone" else [])


def test_a_companion_that_is_only_there_as_a_copy_stays(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    _go(_start(sticks))
    os.remove(os.path.join(sticks["D"], "a.mkv.events.json"))
    _file(os.path.join(sticks["E"], "a.mkv"), len(FULL["a.mkv"]), b"x")
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    _go(_start(sticks))
    assert _whole(os.path.join(sticks["E"], "a.mkv.events.json"))


@pytest.mark.parametrize("renamed", [False, True])
def test_the_video_is_the_last_to_go(sticks, monkeypatch, renamed):
    """Its entry leads to the others: with a video there no cleaning up forgets them."""
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: renamed)
    said = []
    for name, at in (("create_exclusive", 1), ("delete_inside", 1)):
        monkeypatch.setattr(fsops, name, lambda *a, real=getattr(fsops, name), at=at, name=name: (said.append((name, os.path.basename(a[at]))), real(*a))[1])
    _round(sticks["D"])
    _go(_start(sticks))
    named, gone = ([n for k, n in said if k == what] for what in ("create_exclusive", "delete_inside"))
    assert len(named) == 4 and named[-1] == "a.mkv" and (gone == [] if renamed else len(gone) == 4 and gone[-1] == "a.mkv")


def test_each_name_is_on_the_drive_before_its_entry(sticks, monkeypatch):
    said, sync, name, write = [], os.fsync, fsops.create_exclusive, farmmove.save_index
    monkeypatch.setattr(os, "fsync", lambda fd: (said.append("sync"), sync(fd))[1])
    monkeypatch.setattr(fsops, "create_exclusive", lambda a, b: (name(a, b), said.append("name"))[0])
    monkeypatch.setattr(farmmove, "save_index", lambda folder, recs: (said.append("entry"), write(folder, recs))[1])
    _round(sticks["D"])
    _go(_start(sticks))
    first = said.index("name")
    assert said[first:first + 9] == ["name", "sync"] * 4 + ["entry"]


# ------------------------------------------------------------------ on one drive
def _held_by(monkeypatch, error, times):
    real, left = fsops.create_exclusive, [times]

    def name(src, dst):
        if os.path.basename(src) == "a.mkv" and left[0] > 0:
            left[0] -= 1
            raise error
        real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", name)


@pytest.mark.parametrize("error", [PermissionError(13, "x"), OSError(errno.EIO, "x")])
def test_a_video_that_cannot_be_renamed_keeps_what_belongs_to_it(sticks, monkeypatch, error):
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: True)
    _round(sticks["D"])
    r = _start(sticks)
    _held_by(monkeypatch, error, 1)
    r.moves.step()
    _work(r)
    assert _files(sticks["D"]) == sorted(NAMES.values()) and _files(sticks["E"]) == [] and _listed(r) == [(T, os.path.join(sticks["D"], "a.mkv"))]
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


@pytest.mark.parametrize("error, waits", [(PermissionError(13, "x"), True), (OSError(errno.EIO, "x"), False)])
def test_somebody_who_has_it_open_is_no_failure(sticks, monkeypatch, error, waits):
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: True)
    _round(sticks["D"])
    r = _start(sticks)
    _held_by(monkeypatch, error, 6)
    _go(r)
    assert (_files(sticks["D"]) == []) is waits and len([1 for k, _d in r.said if k == "warn"]) == (not waits)


# ------------------------------------------------------------------ the user changes something
def test_what_is_done_to_the_original_in_between_reaches_the_copy(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    recs = load_index(sticks["D"])
    recs[0].keep, recs[0].yt = True, "v"
    save_index(sticks["D"], recs)
    _later(r, monkeypatch)
    _go(r)
    assert [(x.keep, x.yt) for x in load_index(sticks["E"])] == [(True, "v")] and _files(sticks["D"]) == []


def test_what_is_done_to_the_copy_stays(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"], keep=True)
    r = _start(sticks)
    _go(r)
    r.set_keep(T, False, "a.mkv", "e|rec")
    _work(r)
    _later(r, monkeypatch)
    _go(r)
    assert [x.keep for x in load_index(sticks["E"])] == [False] and _files(sticks["D"]) == []


@pytest.mark.parametrize("place, name", [("", "a.mkv"), ("", "Farming/a.mkv"), ("e|rec", "a.mkv")])
def test_marked_the_other_way_while_both_are_there_it_goes_back(sticks, monkeypatch, place, name):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"], os.path.dirname(name))
    r = _start(sticks)
    _go(r)
    here = _files(sticks["D"])
    r.set_farming(T, False, name, place)
    _work(r)
    assert _files(sticks["D"]) == here
    _later(r, monkeypatch)
    _go(r, 24)
    _arrived(r, sticks["E"], sticks["D"])
    assert not load_index(sticks["D"])[0].farming


@pytest.mark.parametrize("name", ["a.mkv", "Farming/a.mkv"])
def test_marked_as_farming_once_more_on_its_way_it_stays_where_it_is(sticks, monkeypatch, name):
    """Several rounds marked at once: one of them is one already, and its copy lies there."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"], os.path.dirname(name))
    r = _start(sticks)
    _go(r)
    here, copies, copy = _files(sticks["D"]), [], farmmove.copy
    monkeypatch.setattr(farmmove, "copy", lambda *x: copies.append(1) or copy(*x))
    r.set_farming(T, True)
    _work(r)
    assert _files(sticks["D"]) == here and len(_listed(r)) == 1
    _later(r, monkeypatch)
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])
    assert not copies


def test_the_copy_goes_back_only_when_its_original_is_gone(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    r.set_farming(T, False, "a.mkv", "e|rec")
    _work(r)
    _go(r)
    assert _files(sticks["D"]) == _files(sticks["E"]) == sorted(NAMES.values()) and len(_listed(r)) == 1


def test_marking_a_round_sends_it_there_and_back(sticks):
    _round(sticks["D"], mark=False, farming=False)
    r = _start(sticks)
    _go(r)
    assert _files(sticks["E"]) == []
    r.set_farming(T, True)
    _work(r)
    [x] = load_index(sticks["D"])
    assert x.farming and x.file == "a.mkv" and x.extra["move"] == farmmove.WAIT          # at once, and it lies where it was
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])
    r.set_farming(T, False)
    _work(r)
    assert not load_index(sticks["E"])[0].farming
    _go(r)
    _arrived(r, sticks["E"], sticks["D"])
    r.protect(())
    assert not obsrec.adopted(load_index(sticks["D"])[0])
    r._not_again(sticks["D"], "d|rec", recs := load_index(sticks["D"]))
    assert not obsrec.adopted(recs[0])                                             # it was deleted here once, and is the same again


@pytest.mark.parametrize("on", [True, False])
def test_marked_the_other_way_while_it_is_copied_it_stays(sticks, monkeypatch, on):
    a, b = ("D", "E") if on else ("E", "D")
    _round(sticks[a], farming=on)
    r = _start(sticks)
    copy = farmmove.copy

    def meanwhile(folder, names, target, stop):
        r._set_farming(T, not on, "a.mkv", "" if on else "e|rec")
        assert stop()                                                             # it ends at once
        return copy(folder, names, target, stop)
    monkeypatch.setattr(farmmove, "copy", meanwhile)
    _go(r)
    assert _files(sticks[b]) == [] and len(_files(sticks[a])) == 4
    [x] = load_index(sticks[a])
    assert x.farming is not on and "move" not in x.extra and r.moves._tries == 0


def test_rounds_that_are_there_already_stay_where_they_are(sticks):
    _round(sticks["D"], "Farming", mark=False)
    r = _start(sticks)
    _go(r)
    r.set_farming(T, True, "Farming/a.mkv")                                       # it is one already
    _work(r)
    _go(r)
    assert _files(sticks["E"]) == [] and len(_files(sticks["D"])) == 4


@pytest.mark.parametrize("cfg", [{"farming": ""}, {"farming_sub": False}])
def test_without_a_folder_of_their_own_it_is_as_ever(sticks, cfg):
    _round(sticks["D"])                                                           # … and what waited waits no more
    r = _start(sticks, **cfg)
    _go(r)
    assert "move" not in load_index(sticks["D"])[0].extra and len(_files(sticks["D"])) == 4 and _files(sticks["E"]) == []
    r.set_farming(T, False)
    r.set_farming(T, True)
    _work(r)
    [x] = load_index(sticks["D"])
    assert x.file == ("Farming/a.mkv" if "farming" in cfg else "a.mkv") and "move" not in x.extra


def test_another_recording_folder_is_looked_at_too(sticks):
    """What waits there does so for the folder that is chosen already: its drive has nothing new to tell."""
    r = _start(sticks)
    _go(r)
    _round(sticks["F"])
    r._command("config", dataclasses.replace(r.cfg, volume="F"))
    for _ in range(12):
        r.moves.step()
        _work(r)
    _arrived(r, sticks["F"], sticks["E"])


@pytest.mark.parametrize("other", ["F", ""])
def test_another_choice_while_it_is_copied(sticks, monkeypatch, other):
    """The round goes where they go now, or stays; nothing is left in the folder it was on its way to, and it is no failure."""
    real, copy = fsops.create_exclusive, farmmove.copy

    def within(src, dst):                                                         # no name leads from one drive to another
        if src.startswith(sticks["E"]) != dst.startswith(sticks["E"]):
            raise OSError(errno.EXDEV, "x")
        real(src, dst)
    monkeypatch.setattr(fsops, "create_exclusive", within)
    _round(sticks["D"])
    r, once = _start(sticks), []

    def meanwhile(*args):
        parts = copy(*args)
        if not once:
            once.append(r._command("config", dataclasses.replace(r.cfg, farming=test_farming_folder._spot(other) if other else recroots.Spot(),
                                                                 former=(test_farming_folder._spot("E"),))))
        return parts
    monkeypatch.setattr(farmmove, "copy", meanwhile)
    _go(r)
    assert _files(sticks["E"]) == [] and r.moves._tries == 0
    if other:
        _arrived(r, sticks["D"], sticks["F"])
    else:
        assert _files(sticks["D"]) == sorted(NAMES.values()) and "move" not in load_index(sticks["D"])[0].extra


def test_the_copy_that_is_deleted_takes_its_original_along(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    r.delete(T, "a.mkv", r.meant("a.mkv", "e|rec"), "e|rec")
    _work(r)
    _work(r)
    assert _files(sticks["D"]) == _files(sticks["E"]) == [] and _listed(r) == []


def test_deleting_the_copy_leaves_another_file_of_that_name_alone(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    path = os.path.join(sticks["D"], "a.mkv")
    os.remove(path)
    with open(path, "wb") as fh:
        fh.write(b"another one")
    r.delete(T, "a.mkv", r.meant("a.mkv", "e|rec"), "e|rec")
    _work(r)
    _work(r)
    with open(path, "rb") as fh:
        assert fh.read() == b"another one" and _files(sticks["E"]) == []


def test_after_a_restart_too(sticks, monkeypatch):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _round(sticks["D"])
    _go(_start(sticks))
    r = _start(sticks)
    r.moves.scan()
    r.delete(T, "a.mkv", r.meant("a.mkv", "e|rec"), "e|rec")
    _work(r)
    _work(r)
    assert _files(sticks["D"]) == _files(sticks["E"]) == [] and _listed(r) == []


@pytest.mark.parametrize("again", [False, True])
def test_no_cleaning_up_takes_the_copy_before_its_original_is_gone(sticks, monkeypatch, again):
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    save_index(sticks["D"], [dataclasses.replace(_round(sticks["D"]), marks=[])])   # (one with a mark never goes)
    r = _start(sticks, farming_days=1)
    _go(r)
    _file(os.path.join(sticks["E"], "old.mkv"))
    save_index(sticks["E"], load_index(sticks["E"]) + [obsrec.Recording(t=T - 9, end=T, file="old.mkv", size=100, farming=True)])
    r = _start(sticks, farming_days=1) if again else r
    monkeypatch.setattr(recindex.time, "time", lambda: T + 9 * 86400)
    r._others_t = None
    r._others_clean = True
    r._look_others()
    _work(r)
    assert _files(sticks["E"]) == sorted(NAMES.values())                           # the old one went


# ------------------------------------------------------------------ its drive
def test_with_the_drive_away_it_is_said_once_and_done_when_it_is_back(sticks):
    for k in range(2):
        _round(sticks["D"], t=T + k, only=True, file=("a.mkv", "a (2).mkv")[k])
    os.rename(os.path.join(sticks["D"], "a.mkv"), os.path.join(sticks["D"], "a (2).mkv"))
    _file(os.path.join(sticks["D"], "a.mkv"), 50)
    e, sticks["E"] = sticks["E"], None
    r = _start(sticks)
    _go(r)
    assert [d["text"] for k, d in r.said if k == "warn"] == [farmmove.AWAY] and len(_files(sticks["D"])) == 2
    sticks["E"] = e
    _go(r)
    assert _files(sticks["D"]) == [] and len(_files(e)) == 2 and len(load_index(e)) == 2
    sticks["E"] = None
    _round(sticks["D"], t=T + 5)
    _go(r)
    assert [k for k, _d in r.said].count("warn") == 2                              # away once more


def test_a_drive_that_goes_while_it_is_copied_is_no_try(sticks, monkeypatch):
    _round(sticks["D"])
    r, e, copy = _start(sticks), sticks["E"], farmmove.copy

    def gone(folder, names, target, stop):
        sticks["E"] = None
        raise OSError(errno.EIO, "gone")
    monkeypatch.setattr(farmmove, "copy", gone)
    _go(r)
    assert r.moves._tries == 0 and len(_files(sticks["D"])) == 4
    monkeypatch.setattr(farmmove, "copy", copy)
    sticks["E"] = e
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


def test_another_drive_with_its_letter_is_not_touched(sticks, tmp_path):
    """Between waking it and the work."""
    _round(sticks["D"])
    r = _start(sticks)
    r.moves.step()
    r.others.seen()
    real = filekey.volume_of
    other = {"on": True}

    def volume(path):
        return ("X", "Rec") if other["on"] and str(path) == sticks["E"] else real(path)
    filekey.volume_of = volume
    try:
        _work(r)
        assert _files(sticks["E"]) == [] and not os.path.exists(os.path.join(sticks["E"], recindex.INDEX))
    finally:
        filekey.volume_of = real
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


def test_after_three_copies_that_failed_it_is_said_and_quiet(sticks, monkeypatch):
    for k in range(5):
        _round(sticks["D"], t=T + k, only=True)
        os.rename(os.path.join(sticks["D"], "a.mkv"), os.path.join(sticks["D"], f"r{k}.mkv"))
    recs = load_index(sticks["D"])
    for k, x in enumerate(recs):
        x.file = f"r{k}.mkv"
    save_index(sticks["D"], recs)
    r, tried, copy = _start(sticks), [], farmmove.copy

    def broken(folder, names, target, stop):
        tried.append(names[0])
        if names[0] == "r1.mkv":
            return copy(folder, names, target, stop)
        raise OSError(errno.EIO, "x")
    monkeypatch.setattr(farmmove, "copy", broken)
    _go(r, 30)
    assert tried == ["r0.mkv", "r1.mkv", "r2.mkv", "r3.mkv"]                       # another one first, each time
    assert [d["text"] for k, d in r.said if k == "warn"] == [farmmove.FAILED.format(file="r3.mkv")]
    assert _files(sticks["E"]) == ["r1.mkv"] and len(_files(sticks["D"])) == 4      # the one that was copied is finished
    _go(_start(sticks), 1)
    assert len(tried) == 5                                                        # the next start tries again


def _free(monkeypatch, sticks, **free):
    def usage(p):
        v = next(v for v in "DE" if os.path.normcase(str(p)).startswith(os.path.normcase(sticks[v])))
        return shutil._ntuple_diskusage(1000 * GB, 0, free.get(v, 500 * GB))
    monkeypatch.setattr(farmmove.shutil, "disk_usage", usage)
    return free


def test_older_farming_rounds_make_room_for_it_only_when_that_is_enough(sticks, monkeypatch):
    for k in range(3):
        _file(os.path.join(sticks["E"], f"o{k}.mkv"), 10)
    old = [obsrec.Recording(t=T - 100 + k, file=f"o{k}.mkv", end=T, size=GB, farming=True, keep=k == 0) for k in range(3)]
    save_index(sticks["E"], old)
    _round(sticks["D"])
    size, delete = os.path.getsize, fsops.delete_inside
    monkeypatch.setattr(os.path, "getsize", lambda p: GB if os.path.basename(str(p)).startswith("o") else size(p))
    free = _free(monkeypatch, sticks, E=7 * GB)

    def deleted(folder, path, *a):
        delete(folder, path, *a)
        free["E"] += GB if os.path.basename(path).startswith("o") else 0
    monkeypatch.setattr(fsops, "delete_inside", deleted)
    r = _start(sticks)
    _go(r)
    assert _files(sticks["E"]) == ["o0.mkv", "o1.mkv", "o2.mkv"] and len(_files(sticks["D"])) == 4        # two would not do
    assert [d["text"] for k, d in r.said if k == "warn"] == [farmmove.FULL.format(file="a.mkv")]
    free["E"] = 9 * GB + GB // 2
    _go(r)
    assert _files(sticks["D"]) == [] and [n for n in _files(sticks["E"]) if n[0] == "o"] == ["o0.mkv", "o2.mkv"]


def test_for_the_way_back_nothing_is_deleted(sticks, monkeypatch):
    _file(os.path.join(sticks["D"], "o.mkv"), 10)
    save_index(sticks["D"], [obsrec.Recording(t=T - 100, file="o.mkv", end=T, size=GB)])
    _round(sticks["E"], farming=False)
    free = _free(monkeypatch, sticks, D=10 * GB)
    r = _start(sticks)
    _go(r)
    assert _files(sticks["D"]) == ["o.mkv"] and len(_files(sticks["E"])) == 4
    assert [d["text"] for k, d in r.said if k == "warn"] == [farmmove.FULL_BACK.format(file="a.mkv")]
    free["D"] = 11 * GB
    _go(r)
    assert _files(sticks["E"]) == [] and len(_files(sticks["D"])) == 5


def test_a_file_too_big_for_the_drive_stays_and_that_is_said(sticks, monkeypatch):
    monkeypatch.setattr(fsops, "biggest_file", lambda folder: 5000 if folder == sticks["E"] else 0)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    assert _files(sticks["E"]) == [] and len(_files(sticks["D"])) == 4
    assert [d["text"] for k, d in r.said if k == "warn"] == [farmmove.BIG.format(file="a.mkv")]


def test_what_failed_with_one_folder_says_nothing_about_the_next(sticks, monkeypatch):
    monkeypatch.setattr(fsops, "biggest_file", lambda folder: 5000 if folder == sticks["E"] else 0)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    r.moves._tries, r.moves._said = farmmove.TRIES, r.moves._said | {farmmove.FAILED}
    _go(r)
    assert _files(sticks["F"]) == [] and len(_files(sticks["D"])) == 4
    r.cfg = dataclasses.replace(r.cfg, farming=_spot("F"), former=(_spot("E"),))         # the user chooses another one
    r._others_t = None
    r._look_others()
    _go(r)
    assert _files(sticks["D"]) == _files(sticks["E"]) == [] and len(_files(sticks["F"])) == 4
    assert r.moves._tries == 0 and farmmove.FAILED not in r.moves._said


def test_what_a_drive_can_take_is_asked(tmp_path):
    assert fsops.biggest_file(str(tmp_path)) == 0


@pytest.mark.parametrize("where", ["D", "E"])
def test_an_index_that_is_locked_loses_nothing(sticks, monkeypatch, where):
    _round(sticks["D"])
    r, locked = _start(sticks), [True]
    save = farmmove.save_index

    def index(folder, recs):
        if locked[0] and folder == sticks[where]:
            raise PermissionError(13, "locked")
        save(folder, recs)
    monkeypatch.setattr(farmmove, "save_index", index)
    _go(r)
    [(t, path)] = _listed(r)
    assert t == T and _whole(path) and len(_files(sticks["D"])) == 4
    locked[0] = False
    _go(r)
    _arrived(r, sticks["D"], sticks["E"])


def test_a_video_that_two_entries_name_stays(sticks):
    _round(sticks["D"])
    save_index(sticks["D"], load_index(sticks["D"]) + [obsrec.Recording(t=T + 1, file="a.mkv", extra={"adopted": True})])
    _go(_start(sticks))
    assert _files(sticks["E"]) == [] and len(_files(sticks["D"])) == 4


@pytest.mark.parametrize("move", [5, {"to": "e|rec", "files": []}, {"to": "e|rec", "files": [["a.mkv", "a.mkv"]]}, {"files": [["a.mkv", "a.mkv", 1, "", ""]]},
                                  {"to": "e|rec", "files": [["b.mkv", "b.mkv", 1, "x", "y"]]}])
def test_a_mark_that_makes_no_sense_deletes_nothing(sticks, move):
    _round(sticks["D"], mark=False)
    recs = load_index(sticks["D"])
    recs[0].extra["move"] = move
    save_index(sticks["D"], recs)
    r = _start(sticks)
    _go(r)
    [(_t, path)] = _listed(r)
    assert _whole(path)
    if isinstance(move, dict):                                                    # it counts as waiting
        _arrived(r, sticks["D"], sticks["E"])


def test_a_mark_that_names_a_file_elsewhere_touches_none(sticks, tmp_path):
    _file(str(tmp_path / "x.mkv"), 9)
    _round(sticks["D"], mark=False)
    recs = load_index(sticks["D"])
    recs[0].extra["move"] = {"to": "e|rec", "was": {}, "files": [["a.mkv", "../../x.mkv", 9, "0" * 64, "9-9"], ["../../x.mkv", "b.mkv", 9, "0" * 64, "9-9"]]}
    save_index(sticks["D"], recs)
    r = _start(sticks)
    _go(r)
    assert os.path.getsize(tmp_path / "x.mkv") == 9 and _whole(_listed(r)[0][1])


# ------------------------------------------------------------------ a round is filed
@pytest.mark.parametrize("farming, farm, waits", [(True, "E", True), (False, "E", False), (True, "", False)])
def test_a_new_farming_round_goes_there_when_nothing_runs(sticks, monkeypatch, farming, farm, waits):
    monkeypatch.setattr(obsrec, "check_file", lambda _p: "")
    monkeypatch.setattr(obsrec, "picture_check", lambda _p: "")
    r = _start(sticks, farming=farm)
    r.cfg.merge = False
    _file(os.path.join(sticks["D"], "obs.mkv"), 500)
    r._file_away({"t": T, "farming": farming, "end": T + 900, "inputs": [(1.0, 65)], "since": 0}, os.path.join(sticks["D"], "obs.mkv"))
    [x] = load_index(sticks["D"])
    assert ("move" in x.extra) is waits and x.file.startswith("Farming/") is farming
    _go(r)
    assert bool(load_index(sticks["E"])) is waits and len(_files(sticks["E" if waits else "D"])) == 2
    assert r._filed.get("e|rec") == (os.path.basename(x.file) if waits else None)


def test_the_recorders_own_threads_do_it(sticks, monkeypatch):
    monkeypatch.undo()                                                            # (the real ``Mover``, the real drives: one and the same)
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.05)
    monkeypatch.setattr(farmmove, "RETRY_S", 0.05)
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: False)
    d, e = sticks["D"], sticks["E"]
    _round(d)
    r = obsrec.Recorder(lambda *_a, **_k: None)
    r.cfg = obsrec.Config(on=False, folder=d, farming=recroots.spot(e))
    r.protect(())
    r.start()
    try:
        end = time.monotonic() + 30
        while time.monotonic() < end and (load_index(d) or len(_files(e)) < 4):
            time.sleep(0.05)
        assert _files(d) == [] and _files(e) == sorted(NAMES.values()) and all(_whole(os.path.join(e, n)) for n in NAMES.values())
    finally:
        r.quit()
        r.join(10)


# ------------------------------------------------------------------ what the copy is taken for
def test_another_file_of_that_size_is_not_taken_for_the_copy(sticks, monkeypatch):
    """Within the minute it stays beside its original: what lies there is read again before that goes."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 60.0)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    copy = os.path.join(sticks["E"], "a.mkv")
    assert _whole(copy) and os.path.exists(os.path.join(sticks["D"], "a.mkv"))
    os.remove(copy)
    with open(copy, "wb") as fh:
        fh.write(b"x" * len(FULL["a.mkv"]))
    _later(r, monkeypatch)
    _go(r, 1)
    assert _whole(os.path.join(sticks["D"], "a.mkv"))
    _go(r)
    path = dict(_listed(r))[T]
    with open(path, "rb") as fh:
        assert fh.read() == FULL["a.mkv"]
    with open(copy, "rb") as fh:
        assert fh.read() == b"x" * len(FULL["a.mkv"])                            # somebody's: it stays


@pytest.mark.parametrize("renamed", [False, True])
@pytest.mark.parametrize("old", [dict(file="a.mkv"), dict(file="A.MKV"), dict(file="b.mkv", pre="a (Vorlauf).mkv"), dict(file="b.mkv", inputs="a.mkv.inputs.json"),
                                 dict(file="b.mkv", events="a.mkv.events.json")])
def test_an_entry_whose_file_is_gone_is_not_the_one_of_the_copy(sticks, monkeypatch, renamed, old):
    monkeypatch.setattr(recroots, "one_drive", lambda *_a: renamed)
    save_index(sticks["E"], [obsrec.Recording(t=T - 5000, end=T - 4000, size=9, farming=True, **old)])
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    was, mine = sorted(load_index(sticks["E"]), key=lambda x: x.t)
    assert (was.t, was.file) == (T - 5000, old["file"]) and mine.t == T
    assert not {os.path.normcase(getattr(mine, k)) for k in NAMES} & {os.path.normcase(v) for v in old.values()}
    assert load_index(sticks["D"]) == [] and _files(sticks["D"]) == [] and len(_files(sticks["E"])) == 4
    assert dict(_listed(r))[T] == os.path.join(sticks["E"], mine.file) and os.path.exists(dict(_listed(r))[T])


def test_a_name_of_its_own_beside_the_video_is_free_in_the_index_too(sticks):
    """A file that is not called after the video (an old recording) gets another name as well, and that ends."""
    save_index(sticks["E"], [obsrec.Recording(t=T - 5000, end=T - 4000, size=9, file="b.mkv", pre="vorlauf.mkv", farming=True)])
    _round(sticks["D"], only=True)
    [x] = load_index(sticks["D"])
    _file(os.path.join(sticks["D"], "vorlauf.mkv"), 50)
    x.pre = "vorlauf.mkv"
    save_index(sticks["D"], [x])
    r = _start(sticks)
    _go(r)
    mine = next(x for x in load_index(sticks["E"]) if x.t == T)
    assert (mine.file, mine.pre) == ("a.mkv", "vorlauf (2).mkv") and _files(sticks["E"]) == ["a.mkv", "vorlauf (2).mkv"]


def test_with_two_entries_of_one_name_its_own_is_taken(sticks, monkeypatch):
    """A copy an earlier version named like an entry there: the round keeps one of its own, and both stay in the list."""
    monkeypatch.setattr(farmmove, "SETTLE_S", 60.0)
    _round(sticks["D"])
    r = _start(sticks)
    _go(r)
    [x] = load_index(sticks["E"])
    save_index(sticks["E"], [dataclasses.replace(x, t=T - 5000)])
    r = _start(sticks)
    assert sorted(t for t, _p in _listed(r)) == [T - 5000, T]
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    _go(r)
    assert sorted(x.t for x in load_index(sticks["E"])) == [T - 5000, T] and load_index(sticks["D"]) == []
