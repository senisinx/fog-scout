"""FSC-0047: stored match data are never lost to an export that says less, a start counts once, and what was deleted by
hand stays deleted. The desk (statistics without a window, real files) is the one of test_match_only. All data invented."""
import dataclasses
import json
import os
import random
import zipfile

import pytest

import test_match_only as base
from fogscout import backups, history, official
from fogscout.app_settings import SettingsTab
from fogscout.official import Match, Player
from test_match_only import FIRST, T0, match, only_of, starts

catalog, desk, german = base.catalog, base.desk, base.german           # its fixtures
NOW = T0 + 90000


def export(*games) -> list:
    """The matches of a file as the userscript saves it."""
    return official.parse({"format": official.FORMAT, "script": 5, "matches": list(games)}, NOW)[0]


def full(t=T0, **me) -> dict:
    """A match with everything the page can say."""
    player = {"role": "VE_Slasher", "character": "The Nurse", "seconds": 600, "bp": 20000, "prestige": 3, "level": 20,
              "killerStatus": "MERCILESS", "status": {"name": "DONE", "image": "a/VE_Done.png"},
              "loadout": {"perks": [{"id": f"p{i}", "name": f"Perk {i}"} for i in range(4)],
                          "addons": [{"id": "a", "name": "Addon"}], "offering": {"id": "o", "name": "Offering"},
                          "power": {"id": "k", "name": "Blink"}},
              "emblems": [{"id": "e", "name": "Chaser", "quality": "GOLD"}],
              "score": {"DBD_SlasherScoreCat_Hunter": 5000, "DBD_SlasherScoreCat_Brutality": 4000}, **me}
    return {"start": t, "map": "Coal Tower", "custom": True, "mapId": "Ind_Coal", "duration": 700, "event": "winter",
            "mode": {"id": "m", "name": "Standard"}, "player": player,
            "opponents": [{"role": "VE_Camper", "character": f"S{i}",
                           "status": {"name": "ESCAPED", "image": "VE_SurrenderDraw.png"}} for i in range(4)]}


# ------------------------------------------------------------------ an export that says less
def test_an_export_that_says_less_takes_nothing_away(desk):
    d = desk([FIRST])
    path = d._official_path()
    official.merge(path, export(full()))
    before = official.load(path)
    assert starts(only_of(d._joined())) == [0]
    with open(path, "rb") as fh:
        data = fh.read()
    assert official.merge(path, export({"start": T0})) == (0, None)
    assert official.load(path) == before and starts(only_of(d._joined())) == [0]
    with open(path, "rb") as fh:
        assert fh.read() == data                                       # nothing new: not written either


def test_every_field_alone_may_be_missing():
    """By the fields of the class: one added later is covered or this fails."""
    whole = export(full())[0]
    for f in dataclasses.fields(Match):
        if f.name == "t":
            continue
        old = getattr(whole, f.name)
        assert old, f.name                                             # the sample has a value for each
        empty = type(old)()
        assert getattr(official.filled(whole, dataclasses.replace(whole, **{f.name: empty})), f.name) == old, f.name
        assert official.filled(dataclasses.replace(whole, **{f.name: empty}), whole) == whole, f.name


def test_another_known_value_counts_as_before(tmp_path):
    path = str(tmp_path / official.FILE)
    official.merge(path, export(full()))
    other = full(seconds=500, bp=100, status={"name": "LEFT"}, character="The Blight",
                 score={"DBD_SlasherScoreCat_Hunter": 0, "DBD_SlasherScoreCat_Brutality": 10})
    other["opponents"] = [{"role": "VE_Camper", "character": "N", "status": {"name": "SACRIFICED", "image": "x.png"}}] * 4
    official.merge(path, export(other))
    m = official.load(path)[0]
    assert (m.seconds, m.bp, m.character) == (500, 100, "The Blight")
    assert (m.status, m.img) == ("LEFT", "")                           # another status: never with the old one's picture
    assert [p.character for p in m.opp] == ["N"] * 4 and official.kills(m) == 4
    assert m.score == {"DBD_SlasherScoreCat_Hunter": 5000, "DBD_SlasherScoreCat_Brutality": 10}


@pytest.mark.parametrize("new, kept", [({"name": "ESCAPED"}, ("ESCAPED", "VE_SurrenderDraw")),
                                       ({"image": "VE_SurrenderDraw.png"}, ("ESCAPED", "VE_SurrenderDraw")),
                                       ({}, ("ESCAPED", "VE_SurrenderDraw")),
                                       ({"image": "VE_Killed.png"}, ("", "VE_Killed")),
                                       ({"name": "DEAD"}, ("DEAD", ""))])
def test_the_status_keeps_the_picture_that_tells_an_abandon_from_an_escape(tmp_path, new, kept):
    path = str(tmp_path / official.FILE)
    own = {"role": "VE_Camper", "seconds": 600}
    official.merge(path, export(full(**own, status={"name": "ESCAPED", "image": "VE_SurrenderDraw.png"})))
    official.merge(path, export(full(**own, status=new)))
    m = official.load(path)[0]
    assert (m.status, m.img) == kept


def test_opponents_are_taken_as_a_whole_the_list_that_says_more(tmp_path):
    path = str(tmp_path / official.FILE)
    official.merge(path, export(full()))
    less = full()
    for o in less["opponents"]:
        del o["status"]["image"]                                       # four abandons would become four escapes
    official.merge(path, export(less))
    assert official.kills(official.load(path)[0]) == 4
    a = Match(T0, "x", opp=[Player("survivor", "A")])
    b = Match(T0, "x", opp=[Player("survivor", "B", "DEAD")])
    assert official.filled(a, b).opp == official.filled(b, a).opp == b.opp


def test_a_result_asked_before_is_not_kept_for_the_completed_match():
    old, new = export(full())[0], export({"start": T0, "player": {"role": "VE_Slasher"}})[0]
    assert official.kills(new) is None and official.kills(official.filled(old, new)) == 4


# ------------------------------------------------------------------ one start, one match
def test_a_start_that_stands_twice_in_the_file_is_one_match(desk):
    d = desk([FIRST], [match(T0, bp=0), match(T0 + 2000)])
    with open(d._official_path(), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    again = {**json.loads(lines[0]), "seconds": 0, "bp": 777}
    with open(d._official_path(), "a", encoding="utf-8") as fh:
        fh.write(json.dumps(again) + "\n")
    m = official.load(d._official_path())
    assert [x.t for x in m] == [T0, T0 + 2000] and (m[0].seconds, m[0].bp) == (600, 777)
    assert starts(only_of(d._joined())) == [0, 2000]


def test_the_second_line_of_a_start_does_not_hide_an_unreadable_one(desk):
    d = desk([FIRST], [match(T0)])
    path = d._official_path()
    with open(path, encoding="utf-8") as fh:
        line = fh.read()
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(line + '{"t": "broken"}\n')
    official.merge(path, [match(T0 + 2000)])
    with open(path + history.REJECTED, encoding="utf-8") as fh:
        assert fh.read() == '{"t": "broken"}\n'
    with open(path, encoding="utf-8") as fh:
        assert len(fh.read().splitlines()) == 2                         # cleaned with the next writing


# ------------------------------------------------------------------ back from the ZIP
def _zip(tmp_path, *lines) -> str:
    path = str(tmp_path / "backup.zip")
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("official.jsonl", "".join(json.dumps(dataclasses.asdict(m)) + "\n" for m in lines))
    return path


def test_a_backup_completes_a_match_that_lost_its_values(tmp_path):
    whole, other = export(full(), full(T0 + 2000))
    folder = tmp_path / "data"
    folder.mkdir()
    path = str(folder / official.FILE)
    poor = Match(t=T0, map="Coal Tower", seconds=555.0)
    official.write_kept(path, [poor], [])
    z = _zip(tmp_path, whole, other, other)
    plan = backups.inspect(str(folder), z)
    assert (plan["matches"], plan["filled"], plan["known"]) == (1, 1, 0)
    got = backups.restore(str(folder), z)
    assert (got["matches"], got["filled"]) == (1, 1)
    m = official.load(path)
    assert m == [dataclasses.replace(whole, seconds=555.0), other]       # what is known here stays
    assert os.listdir(folder / backups.DIR)                              # a copy first, as for new matches
    again = backups.inspect(str(folder), z)
    assert (again["matches"], again["filled"], again["known"]) == (0, 0, 2)


def test_a_backup_that_knows_less_changes_nothing(tmp_path):
    whole = export(full())[0]
    folder = tmp_path / "data"
    folder.mkdir()
    path = str(folder / official.FILE)
    official.write_kept(path, [whole], [])
    with open(path, "rb") as fh:
        before = fh.read()
    z = _zip(tmp_path, Match(t=T0, map="Coal Tower"), dataclasses.replace(whole, bp=1))
    assert backups.restore(str(folder), z)["filled"] == 0
    with open(path, "rb") as fh:
        assert fh.read() == before


def test_the_question_names_completed_matches_only_when_there_are_some():
    counts = {"rounds": 0, "lost": 0, "matches": 0, "files": 0}
    text = SettingsTab._restore_counts({**counts, "filled": 0})
    assert SettingsTab._restore_counts({**counts, "filled": 2}) == text + ", fehlende Angaben zu 2 Matches"


# ------------------------------------------------------------------ in any order: nothing known gets lost
def test_exports_in_any_order_never_lose_a_known_value(tmp_path):
    rng = random.Random(47)
    whole = [export(full(T0 + i * 1000))[0] for i in range(4)]
    names = [f.name for f in dataclasses.fields(Match) if f.name != "t"]
    for case in range(60):
        path = str(tmp_path / f"{case}.jsonl")
        seen = {}
        for _export in range(5):
            part = []
            for m in rng.sample(whole, 3):
                gone = rng.sample(names, rng.randrange(len(names)))
                part.append(dataclasses.replace(m, **{k: type(getattr(m, k))() for k in gone}))
                seen.setdefault(m.t, set()).update(set(names) - set(gone))
            official.merge(path, part)
        for m in official.load(path):
            at = next(w for w in whole if w.t == m.t)
            for k in seen[m.t]:
                assert getattr(m, k) == getattr(at, k), (case, k)
