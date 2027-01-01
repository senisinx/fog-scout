"""Fog Scout's own recording after it was ended in the middle: what is left is found in the recording folder of before, too, and a round
that had its name already, but no entry yet, keeps its map, its killer and its marks. The fixtures are those of test_own_source."""
import json
import os
import time

import pytest

from fogscout import config, obsrec, ownrec, recindex, recroots
import test_own_source

own, material, real, again = test_own_source.own, test_own_source.material, test_own_source.real, test_own_source.again
ROUND = test_own_source.ROUND


class Ended(BaseException):
    """The program is gone, right here."""


@pytest.fixture
def spun(monkeypatch):
    """Whether a folder's drive turns (its name -> False: it sleeps or is away), and every folder that was asked for."""
    asleep, asked = set(), []
    monkeypatch.setattr(ownrec, "_awake", lambda spot: os.path.basename(spot.folder) not in asleep)
    find = obsrec.find_folder
    monkeypatch.setattr(obsrec, "find_folder", lambda v, r, last: asked.append(os.path.basename(last)) or find(v, r, last))
    return asleep, asked


def _left(own, **more):
    """A round that the program left in parts, and a folder "new" that is the recording folder from then on."""
    t = own()
    t.after("start", dict(ROUND, t=time.time(), **more))
    t.lasts(0.5)
    t.after("mark")
    t.let_go()
    new = own.folder.parent / "new"
    new.mkdir(exist_ok=True)
    n = own(own_told=True, own_was=(recroots.spot(str(own.folder)),))
    n.recorder.cfg = obsrec.replace(n.recorder.cfg, folder=str(new))
    return n, new


def _look(n, times=1):
    for _i in range(times):
        n.look()
        before = n.recorder._left_before
        if before is not None and before._thread is not None:
            before._thread.join(test_own_source.LONG)


@real
def test_what_was_left_in_the_folder_of_before_becomes_a_recording_there(own, spun):
    n, new = _left(own, farming=True)
    mine = {"2026-12-30 14-00-00.picture.part": b"no film of ours", "holiday.mkv": b"x", "2026-12-30 15-00-00.other.part": b"y"}
    for name, data in mine.items():
        (own.folder / name).write_bytes(data)
    _look(n, 3)
    [r] = n.index()
    assert (r.label, r.killer, r.role, r.farming, len(r.marks)) == ("Coal Tower", "Nurse", "killer", True, 1)
    assert r.size == os.path.getsize(own.folder / r.file) and r.extra["own"] == ["mix", "pc", "mic"] and test_own_source.plays(str(own.folder / r.file))
    assert sorted(n.files()) == sorted([*mine, r.file]) and {k: (own.folder / k).read_bytes() for k in mine} == mine
    assert os.listdir(new) == [] and n.recorder.folder() == str(new)
    asked = len(spun[1])
    _look(n, 2)
    assert spun[1][asked:].count(own.folder.name) <= 2 and len(n.index()) == 1                   # once more at most, for what cannot be made one


@real
def test_a_drive_that_sleeps_is_not_asked_until_it_turns(own, spun):
    asleep, asked = spun
    n, _new = _left(own)
    asleep.add(own.folder.name)
    asked.clear()
    _look(n, 3)
    assert own.folder.name not in asked and n.index() == [] and len(n.parts()) == 4
    asleep.clear()
    _look(n, 2)
    assert len(n.index()) == 1 and n.parts() == []
    asked.clear()
    _look(n, 2)
    assert own.folder.name not in asked                                                           # nothing is left to do there


@real
def test_nothing_is_looked_for_in_a_round_and_what_has_begun_makes_way(own, spun, monkeypatch):
    n, _new = _left(own)
    spun[1].clear()
    n.recorder._game = True
    _look(n, 2)
    assert own.folder.name not in spun[1] and len(n.parts()) == 4
    n.recorder._game = None
    run = obsrec._run

    def begins(args, *a, **k):
        n.recorder._game = True
        return run(args, *a, **k)
    monkeypatch.setattr(obsrec, "_run", begins)
    _look(n)
    assert n.index() == [] and len(n.parts()) == 4 and n.files() == n.parts()
    monkeypatch.setattr(obsrec, "_run", run)
    n.recorder._game = None
    _look(n, 2)
    assert len(n.index()) == 1 and n.parts() == []


@real
def test_an_entry_there_waits_for_its_index_and_comes_once(own, spun, monkeypatch):
    n, _new = _left(own)
    save = recindex.save_index
    monkeypatch.setattr(recindex, "save_index", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
    _look(n, 3)
    assert n.index() == [] and len(n.files(".note.part")) == len(n.files(".mkv")) == 1            # both stay for another start, too
    monkeypatch.setattr(recindex, "save_index", save)
    _look(n, 2)
    assert len(n.index()) == 1 and n.parts() == []


@real
def test_the_folder_chosen_again_meanwhile_is_left_to_the_one_who_works_there(own, spun, monkeypatch):
    """Both put the same parts together: the round was there twice."""
    import threading
    n, new = _left(own)
    there, go, joined, join = threading.Event(), threading.Event(), [], ownrec.join

    def slowly(*a, **k):
        joined.append(1)
        there.set()
        assert go.wait(test_own_source.LONG)
        return join(*a, **k)
    monkeypatch.setattr(ownrec, "join", slowly)
    n.look()
    assert there.wait(test_own_source.LONG)
    cfg = n.recorder.cfg
    spot = recroots.spot(str(own.folder))
    n.recorder.cfg = obsrec.replace(cfg, volume=spot.volume, rel=spot.rel, folder=spot.folder, own_was=(recroots.spot(str(new)),))
    n.look()
    assert joined == [1]
    go.set()
    n.recorder._left_before._thread.join(test_own_source.LONG)
    _look(n, 2)
    assert joined == [1] and len(n.index()) == 1 and n.parts() == [] and len(n.files(".mkv")) == 1


@real
def test_after_a_reset_what_was_left_is_still_found(own, spun):
    """"Alle Einstellungen zurücksetzen" switches the own recording off again."""
    n, _new = _left(own)
    n.recorder.cfg, n.recorder._own_used = obsrec.replace(n.recorder.cfg, own_told=False), False
    _look(n, 2)
    assert len(n.index()) == 1 and n.parts() == []


@real
def test_parts_whose_picture_cannot_be_read_for_a_moment_stay(own, monkeypatch):
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    t.let_go()
    with monkeypatch.context() as m:
        m.setattr(ownrec, "join", lambda *_a, **_k: "")                              # its drive was away when it was asked again
        n = again(own, t)
    assert n.index() == [] and len(n.parts()) == 4
    assert len(again(own, n).index()) == 1


def test_windows_is_asked_about_the_drive(tmp_path):
    assert ownrec._awake(recroots.spot(str(tmp_path)))
    if os.name == "nt":
        gone = recroots.Spot("\\\\?\\Volume{00000000-0000-0000-0000-000000000000}\\", "Rec", "")
        assert not ownrec._awake(gone) and not ownrec._awake(recroots.Spot("", "", "\\\\nobody\\rec"))      # a network cannot be asked


def test_the_folders_of_before_are_this_computers_own(tmp_path):
    assert config.DEFAULTS["rec_own_was"] == [] and "rec_own_was" in config.LOCAL_KEYS
    config.export_settings({"rec_own_was": [["", "", "D:\\Rec"]], "language": "de"}, str(tmp_path / "out.json"))
    assert "rec_own_was" not in json.loads((tmp_path / "out.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ between its name and its entry
def _ends_before_the_entry(own, monkeypatch, **more):
    t = own()
    began = time.time()
    t.after("start", dict(ROUND, t=began, **more))
    t.lasts(0.5)
    t.after("mark")
    with monkeypatch.context() as m:
        m.setattr(obsrec, "save_index", lambda *_a: (_ for _ in ()).throw(Ended()))
        with pytest.raises(Ended):
            t.after("stop", {})
    return t, began


@real
@pytest.mark.parametrize("farming", [False, True])
def test_a_round_that_had_its_name_and_no_entry_yet_keeps_all_that_was_known(own, monkeypatch, farming):
    t, began = _ends_before_the_entry(own, monkeypatch, farming=farming)
    assert t.index() == [] and len(t.parts()) == 1 and t.files(".mkv") == ([] if farming else [f for f in t.files() if "Coal Tower" in f])
    n = again(own, t)
    [r] = n.index()
    assert (r.label, r.killer, r.role, round(r.t), len(r.marks), r.farming) == ("Coal Tower", "Nurse", "killer", round(began), 1, farming)
    assert r.file.startswith("Farming/") is farming and "(2)" not in r.file and n.parts() == []
    assert [f for _d, _s, fs in os.walk(own.folder) for f in fs if f.endswith(".mkv")] == [os.path.basename(r.file)]


@real
def test_another_rounds_file_of_that_name_is_not_taken_for_it(own, monkeypatch):
    t, _began = _ends_before_the_entry(own, monkeypatch)
    [name] = t.files(".mkv")
    os.remove(own.folder / name)
    (own.folder / name).write_bytes(b"older")
    os.utime(own.folder / name, (time.time() - 60, time.time() - 60))
    n = again(own, t)
    assert n.index() == [] and n.files() == [name] and (own.folder / name).read_bytes() == b"older"


@real
def test_a_round_that_had_its_entry_gets_no_second_one(own, monkeypatch):
    t = own()
    t.after("start", dict(ROUND, t=time.time()))
    t.lasts(0.5)
    with monkeypatch.context() as m:
        m.setattr(ownrec.OwnSource, "forget", lambda self: None)                  # it ended right before that
        t.after("stop", {})
    [r] = t.index()
    n = again(own, t)
    assert [x.file for x in n.index()] == [r.file] == n.files()


@real
def test_while_the_index_is_locked_the_note_stays(own, monkeypatch):
    t, _began = _ends_before_the_entry(own, monkeypatch)
    load = recindex.load_index
    monkeypatch.setattr(recindex, "load_index", lambda *_a, **_k: (_ for _ in ()).throw(PermissionError(13, "locked")))
    n = again(own, t)
    assert n.index() == [] and len(n.parts()) == 1 and len(n.files(".mkv")) == 1
    monkeypatch.setattr(recindex, "load_index", load)
    n.look()
    assert len(n.index()) == 1 and n.parts() == []
