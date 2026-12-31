"""FSC-0132: farming rounds in a folder of their own, on another drive too. Drives with a volume name are made up (``sticks``), no thread
runs, every file is a small invented one."""
import dataclasses
import json
import os
import sys

import pytest

from fogscout import config, filekey, obsrec, recindex, recroots
from fogscout.recroots import AROUND, FARMING, FORMER, INSIDE, NORMAL, SUB, Spot


def _file(path, size=100, fill=b"\0"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(fill * size)
    return str(path)


@pytest.fixture
def sticks(tmp_path, monkeypatch):
    """``sticks["D"]`` = the folder of volume D now, None = pulled. D holds the normal folder, E the one for farming rounds, F another."""
    where = {v: str(tmp_path / v / "Rec") for v in "DEF"}
    for folder in where.values():
        os.makedirs(folder)
    asked = []

    def find(volume, _rel, last):
        asked.append(volume)
        folder = where.get(volume) if volume else last
        return folder if folder and os.path.isdir(folder) else None
    monkeypatch.setattr(obsrec, "find_folder", find)
    monkeypatch.setattr(filekey, "volume_of", lambda path: next(
        ((v, "Rec") for v, f in where.items() if f and os.path.normcase(f) == os.path.normcase(str(path))), ("", str(path))))
    where["asked"] = asked
    return where


def _spot(volume):
    return Spot(volume, "Rec", "")


def _recorder(sticks, farming="E", former=(), **cfg):
    said = []
    r = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    r.cfg = obsrec.Config(on=True, volume="D", rel="Rec", farming=_spot(farming) if farming else Spot(),
                          former=tuple(map(_spot, former)), **cfg)
    r._look_at_space, r.said = lambda **_k: None, said
    return r


# ------------------------------------------------------------------ the settings
def test_the_folder_is_of_this_pc_only():
    """Never in an export, never taken from one."""
    assert {"rec_farming_volume", "rec_farming_rel", "rec_farming_folder", "rec_farming_was"} <= set(config.LOCAL_KEYS)
    assert all(k in config.DEFAULTS for k in ("rec_farming_volume", "rec_farming_rel", "rec_farming_folder", "rec_farming_was"))


def test_without_a_choice_there_is_only_the_normal_folder(sticks):
    assert not recroots.farming(config.DEFAULTS).place and recroots.former(config.DEFAULTS) == ()
    r = _recorder(sticks, farming="")
    assert [(x.folder, x.place, x.role) for x in r.roots()] == [(sticks["D"], "d|rec", NORMAL)]
    assert set(sticks["asked"]) == {"D"}


def test_another_choice_keeps_the_one_before():
    values = {"rec_volume": "D", "rec_rel": "Rec", "rec_folder": "D:\\Rec"}
    values.update(recroots.chosen(values, Spot("E", "Rec", "E:\\Rec")))
    assert recroots.farming(values).place == "e|rec" and recroots.former(values) == ()
    values.update(recroots.chosen(values, Spot("F", "Rec", "F:\\Rec")))
    assert recroots.farming(values).place == "f|rec" and [s.place for s in recroots.former(values)] == ["e|rec"]
    values.update(recroots.chosen(values, None))
    assert not recroots.farming(values).place and [s.place for s in recroots.former(values)] == ["f|rec", "e|rec"]
    values.update(recroots.chosen(values, Spot("E", "Rec", "G:\\Rec")))                     # its drive has another letter now
    assert recroots.farming(values).folder == "G:\\Rec" and [s.place for s in recroots.former(values)] == ["f|rec"]
    assert json.loads(json.dumps(values)) == values


@pytest.mark.parametrize("was", [None, "E:\\Rec", 3, [None, ["E"], ["E", "Rec", 5], ["E", "Rec", "a\0b"], ["", "", ""]], {"E": 1}])
def test_damaged_settings_name_no_wrong_folder(was):
    values = {"rec_farming_volume": 5, "rec_farming_rel": None, "rec_farming_folder": ["x"], "rec_farming_was": was}
    assert not recroots.farming(values).place
    assert [s.folder for s in recroots.former(values)] in ([], [""])


def test_a_former_folder_that_is_the_normal_one_now_is_read_once(sticks):
    values = {"rec_volume": "D", "rec_rel": "Rec", "rec_folder": "D:\\Rec", "rec_farming_was": [["D", "Rec", "D:\\Rec"], ["E", "Rec", ""], ["e", "rec", ""]]}
    assert [s.place for s in recroots.former(values)] == ["e|rec"]
    assert [x.place for x in _recorder(sticks, "D", "DE").roots()] == ["d|rec", "e|rec"]


# ------------------------------------------------------------------ where they are
def test_each_folder_is_found_whatever_letter_its_drive_has(sticks, tmp_path):
    r = _recorder(sticks, "E", "F")
    assert [(x.folder, x.role) for x in r.roots()] == [(sticks["D"], NORMAL), (sticks["E"], FARMING), (sticks["F"], FORMER)]
    os.makedirs(tmp_path / "G" / "Rec")
    sticks["E"], sticks["F"] = str(tmp_path / "G" / "Rec"), None
    r._spot_hits.clear()
    assert [x.folder for x in r.roots()] == [sticks["D"], sticks["E"], None]
    assert r.folder_of("e|rec") == sticks["E"] and r.folder_of("f|rec") is None and r.folder_of("") == r.folder_of("d|rec") == sticks["D"]
    assert r.folder_of("x|rec") is None                                                   # not one of ours


def test_a_drive_that_is_away_is_not_looked_for_all_the_time(sticks, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(obsrec.time, "monotonic", lambda: now[0])
    r = _recorder(sticks)
    there, sticks["E"] = sticks["E"], None
    for _ in range(5):
        assert r.roots()[1].folder is None
    assert sticks["asked"].count("E") == 1
    sticks["E"] = there
    assert r.folder_of("e|rec", fresh=True) == there                                       # before something is written: asked anew
    sticks["E"] = None
    now[0] += obsrec.FOLDER_TTL_S + 1
    assert r.roots()[1].folder is None
    sticks["E"], now[0] = there, now[0] + obsrec.AWAY_TTL_S + 1
    assert r.roots()[1].folder == there


def test_with_the_normal_drive_away_the_others_are_there(sticks):
    r, sticks["D"] = _recorder(sticks), None
    assert [x.folder for x in r.roots()] == [None, sticks["E"]]


# ------------------------------------------------------------------ which folder may be chosen
@pytest.mark.parametrize("new, says", [
    ("Rec", SUB), ("Rec/Farming", SUB), ("Rec/farming", SUB if sys.platform == "win32" else INSIDE), ("Rec/Clips", INSIDE),
    ("Rec/Farming/2027", INSIDE), ("Rec/Screenshots", INSIDE), (".", AROUND), ("Record", ""), ("Farm", ""), ("Farm/Rec", "")])
def test_which_folder_beside_the_normal_one(tmp_path, new, says):
    main = tmp_path / "Rec"
    os.makedirs(main / "Farming" / "2027")
    os.makedirs(tmp_path / new, exist_ok=True)
    path = lambda p: Spot("", str(p), str(p))                                              # noqa: E731
    assert recroots.verdict(path(tmp_path / new), path(main)) == says
    by_volume = Spot("V", os.path.normpath(new), "")                                       # both drives away: by the volume
    assert recroots.verdict(by_volume, Spot("v", "Rec", "")) == says
    assert recroots.verdict(by_volume, Spot("W", "Rec", "")) == ""


def test_a_link_into_the_normal_folder_is_seen(tmp_path):
    main, link = tmp_path / "Rec", tmp_path / "Farm"
    os.makedirs(main / "Clips")
    if sys.platform == "win32":
        import _winapi
        _winapi.CreateJunction(str(main / "Clips"), str(link))
    else:
        os.symlink(main / "Clips", link)
    assert recroots.verdict(Spot("", str(link), str(link)), Spot("", str(main), str(main))) == INSIDE


def test_a_path_from_before_says_nothing_of_a_drive_that_is_away(tmp_path):
    """The normal folder was E:\\Rec, now another drive is E: – a folder on that one is not in the normal one."""
    os.makedirs(tmp_path / "Rec" / "Farm")
    assert recroots.verdict(Spot("NEW", "Rec\\Farm", str(tmp_path / "Rec" / "Farm")), Spot("OLD", "Rec", str(tmp_path / "gone"))) == ""


@pytest.mark.parametrize("new, says", [("Rec", SUB), ("Rec/Sub", AROUND), (".", INSIDE), ("Other", "")])
def test_another_normal_folder_beside_the_one_for_farming_rounds(new, says):
    assert recroots.main_verdict(Spot("V", os.path.normpath(new), ""), Spot("V", "Rec", "")) == says
    assert recroots.main_verdict(Spot("V", new, ""), Spot()) == ""


# ------------------------------------------------------------------ the recordings of all folders
def test_a_recording_knows_its_folder_and_no_index_ever_says_so(sticks):
    r = _recorder(sticks)
    recindex.save_index(sticks["D"], [obsrec.Recording(t=1.0, file="a.mkv"), obsrec.Recording(t=3.0, file="Farming/c.mkv")])
    recindex.save_index(sticks["E"], [obsrec.Recording(t=2.0, file="a.mkv", farming=True)])
    recs = recroots.load_all(r.roots())
    assert [(x.t, recroots.place_of(x)) for x in recs] == [(1.0, ""), (2.0, "e|rec"), (3.0, "")]
    assert [recroots.path_of(x, sticks["D"]) for x in recs] == [os.path.join(sticks["D"], "a.mkv"), os.path.join(sticks["E"], "a.mkv"),
                                                                os.path.join(sticks["D"], "Farming", "c.mkv")]
    assert "root" not in dataclasses.asdict(recs[1])
    recindex.save_index(sticks["E"], [recs[1]])
    assert "root" not in json.loads(open(os.path.join(sticks["E"], recindex.INDEX), encoding="utf-8").read())
    assert recroots.path_of(recs[1], None) and recroots.path_of(recs[0], None) is None
    recs[1].file = "../b.mkv"
    assert recroots.path_of(recs[1], sticks["D"]) is None
