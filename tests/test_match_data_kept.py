"""FSC-0047: stored match data are never lost to an export that says less, a start counts once, and what was deleted by
hand stays deleted. The desk (statistics without a window, real files) is the one of test_match_only. All data invented."""
import dataclasses
import json
import os
import random
import zipfile

import pytest

import test_match_only as base
from fogscout import backups, config, history, official
from fogscout.app_settings import SettingsTab
from fogscout.official import Match, Player
from test_match_only import COAL, DELETED, FIRST, T0, match, only_of, rnd, starts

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


def test_a_list_is_completed_entry_by_entry():
    """Three perks with names said more than four without: the fourth was gone."""
    ids = [["a", ""], ["b", ""], ["c", ""], ["d", ""]]
    named = [["c", "C"], ["a", "A"], ["b", "B"]]
    want = [["a", "A"], ["b", "B"], ["c", "C"], ["d", ""]]
    for old, new in ((ids, named), (named, ids)):
        got = official.filled(Match(T0, "x", perks=old), Match(T0, "x", perks=new)).perks
        assert sorted(got) == want
        assert official.filled(Match(T0, "x", perks=got), Match(T0, "x", perks=new)).perks == got      # and stays so
    assert official.filled(Match(T0, "x", offering=["o", ""]), Match(T0, "x", offering=["", "O"])).offering == ["o", "O"]
    assert official.filled(Match(T0, "x", offering=["o", "O"]), Match(T0, "x", offering=["p", ""])).offering == ["p", ""]
    old = [Player("survivor", "Meg", "", "VE_Killed"), Player("survivor", "Meg"), Player("", "Dwight", "ESCAPED")]
    new = [Player("", "Meg"), Player("survivor", "", "DEAD"), Player("survivor", "Dwight")]
    assert official.filled(Match(T0, "x", opp=old), Match(T0, "x", opp=new)).opp == [
        Player("survivor", "Meg", "", "VE_Killed"), Player("survivor", "Meg", "DEAD"), Player("survivor", "Dwight", "ESCAPED")]


def test_a_death_and_an_escape_are_not_put_together():
    death, escape = Match(T0, "x", img="VE_Killed"), Match(T0, "x", status="ESCAPED")
    assert official.filled(escape, death) == death and official.filled(death, escape) == escape


def test_prestige_zero_is_known():
    assert official.filled(Match(T0, "x", prestige=0), Match(T0, "x")).prestige == 0


def test_a_completed_match_reaches_the_archive(tmp_path):
    path = str(tmp_path / "a.jsonl")
    history.archive_lines(path, ['{"t": 5.0, "map": ""}'])
    history.archive_lines(path, ['{"t": 5.0, "map": "x"}', '{"t": 6.0, "map": "y"}'])
    history.archive_lines(path, ['{"map": "x", "t": 5.0}', '{"t": 6.0, "map": "y"}'])            # the same again: once
    with open(path, encoding="utf-8") as fh:
        assert [(d["t"], d["map"]) for d in map(json.loads, fh)] == [(5.0, ""), (5.0, "x"), (6.0, "y")]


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


# ------------------------------------------------------------------ deleted by hand
def _mark(d) -> list:
    return d.settings.get(DELETED)


def test_the_deleted_match_goes_and_not_the_one_beside_it(desk):
    """Two short matches in a row: by the banner's usual delay the first would have been the nearer one."""
    d = desk([FIRST], [match(T0 - 70, 60), match(T0, 600)])
    d.delete(T0)
    assert starts(only_of(d._joined())) == [-70]


def test_an_entry_from_before_is_still_held_against_the_banner(desk):
    d = desk([FIRST], [match(T0), match(T0 + 2000)], **{DELETED: [[T0 + 38, COAL], [T0 + 2000 + 60, COAL, "match"]]})
    assert starts(only_of(d._joined())) == [2000]                       # an exact one only for its own start


def test_a_deleted_match_does_not_come_back_once_its_length_is_known(desk):
    d = desk([FIRST], [match(T0, 70)])
    history.append_lost(d._hist_path(), T0 + 38, "Coal Tower", "x", map_id=COAL)
    assert starts(d._joined().rounds) == [-86400, 0]
    d.delete(T0)
    assert starts(d._joined().rounds) == [-86400]
    d.export(match(T0, 600))
    j = d._joined()
    assert starts(j.rounds) == [-86400] and j.rescued == []


def test_an_own_round_restored_later_counts_with_its_deleted_match(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0)])
    d.delete(T0 + 38)
    history.append(d._hist_path(), rnd(T0 + 38))
    j = d._joined()
    assert starts(j.rounds) == [-86400, 38] and len(j.tied) == 1


def test_without_the_memory_on_the_disk_nothing_is_deleted(desk):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)])
    d.settings.locked = True
    d.delete(T0 + 38, T0 + 2000)
    assert starts(d._joined().rounds) == [-86400, 38, 2000] and not _mark(d)
    assert len(d.logs) == 1 and "konnte nicht gelöscht werden" in d.logs[0]


def test_the_memory_is_written_before_the_round_goes_and_taken_back_when_it_stays(desk, monkeypatch):
    d = desk([FIRST, rnd(T0 + 38)], [match(T0)], **{DELETED: [[T0 - 5e6, COAL]]})
    held = []

    def locked(*_a):
        held.append(d.settings.file[DELETED])
        raise PermissionError(13, "locked")
    monkeypatch.setattr(history, "delete_many", locked)
    d.delete(T0 + 38)
    assert held == [[[T0 - 5e6, COAL], [T0, COAL, "match"]]]
    assert _mark(d) == d.settings.file[DELETED] == [[T0 - 5e6, COAL]] and d.settings.file["delete_open"] is None
    assert starts(d._joined().rounds) == [-86400, 38]


def _meanwhile(d, change):
    """Something happens while the question is on the screen."""
    def ask(*_a, **_k):
        change()
        return True
    d._ask = ask


def test_a_round_that_came_while_the_question_was_open_is_not_deleted(desk):
    d = desk([FIRST], [match(T0)])
    _meanwhile(d, lambda: history.append(d._hist_path(), rnd(T0, 500)))
    d.delete(T0)
    assert starts(history.load(d._hist_path())) == [-86400, 0] and not _mark(d)
    assert len(d.logs) == 1 and d.logs[0].startswith("Nichts gelöscht")


def test_the_answer_is_for_the_rounds_of_the_question(desk):
    """The marked rows are others by then: what was asked about goes."""
    d = desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)])
    asked = []

    def ask(title, text, retry, **_k):
        asked.append((text, retry))
        return len(asked) > 1
    d._ask = ask
    d.delete(T0 + 38)
    assert starts(d._joined().rounds) == [-86400, 38, 2000] and "Kohlelager" in asked[0][0]
    d.stats_last.selection_set([repr(T0 + 2000)])
    asked[0][1]()
    assert starts(d._joined().rounds) == [-86400, 2000] and asked[1][0] == asked[0][0]


def test_only_the_newest_entries_are_loaded(tmp_path):
    path = tmp_path / "settings.json"
    entries = [[T0 + i, COAL] for i in range(20000)] + [["x", COAL], [T0, COAL, "other"], [T0, COAL, "match"]]
    path.write_text(json.dumps({DELETED: entries}), encoding="utf-8")
    s = config.Settings(str(path))
    want = entries[20000 - official.DELETED_MAX + 1:20000] + [[T0, COAL, "match"]]
    assert s[DELETED] == want and s.save()
    assert json.loads(path.read_text(encoding="utf-8"))[DELETED] == want
    for broken in ("x", {"a": 1}, 7, None):
        path.write_text(json.dumps({DELETED: broken}), encoding="utf-8")
        assert config.Settings(str(path))[DELETED] == []


# ------------------------------------------------------------------ odd values in a file
def test_an_odd_killer_name_in_the_settings_does_not_stop_the_statistics(desk, tmp_path):
    path = tmp_path / "settings.json"
    path.write_text(json.dumps({"killer_aliases": {"NAIAD": "The Nurse", "odd": 5, "list": ["x"], "none": None}}),
                    encoding="utf-8")
    aliases = config.Settings(str(path))["killer_aliases"]
    assert aliases == {"NAIAD": "The Nurse"}
    d = desk([rnd(T0, killer="odd"), rnd(T0 + 900, killer="naiad")], killer_aliases=aliases)
    assert [r.killer for r in d._joined().rounds] == ["odd", "The Nurse"]


@pytest.mark.parametrize("lost", [False, True])
def test_a_line_nested_too_deep_is_skipped_and_kept_aside(desk, lost):
    """JSON the reader gives up on ended every look at the statistics."""
    d = desk([FIRST], [match(T0)])
    deep = ('{"lost": true, "t": ' if lost else '{"t": ') + "[" * 200000 + "]" * 200000 + "}"
    for path in (d._hist_path(), d._official_path()):
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(deep + "\n")
    assert starts(d._joined().rounds) == [-86400, 0]
    history.append(d._hist_path(), rnd(T0 + 5000))
    assert len(history.delete_many(d._hist_path(), [T0 + 5000])) == 1
    d.export(match(T0 + 2000))
    for path in (d._hist_path(), d._official_path()):
        with open(path + history.REJECTED, encoding="utf-8") as fh:
            assert fh.read().rstrip("\n") == deep
    assert starts(d._joined().rounds) == [-86400, 0, 2000]


# ------------------------------------------------------------------ from when on a match counts without a round
def _start(d, **stored):
    """The start of the program with the settings file of ``d``: the desk with what it holds afterwards."""
    path = os.path.join(d.folder, "settings.json")
    if stored or not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(stored, fh)
    d.settings = config.Settings(path)
    d.data_dir = d.folder
    d._matches_since_decide()
    return d


def _saved(d):
    with open(os.path.join(d.folder, "settings.json"), encoding="utf-8") as fh:
        return json.load(fh).get("matches_since")


def test_who_has_rounds_keeps_the_statistics_they_had(desk):
    d = desk([rnd(T0)], [match(T0 - 5000), match(T0 - 1000), match(T0 + 2000)])
    history.append_lost(d._hist_path(), T0 - 2000, "Coal Tower", "x", map_id=COAL)
    before = starts(d._joined().rounds)
    assert before == [-1000, 0, 2000] == starts(_start(d)._joined().rounds)
    assert _saved(d) == T0 - 2000 - official.LINK_AFTER
    history.delete_many(d._hist_path(), [T0])                            # an own round less: the limit stays
    assert starts(_start(d)._joined().rounds) == [-1000, 2000]


def test_a_new_user_sees_the_matches_before_and_after_the_first_round(desk):
    d = _start(desk((), [match(T0), match(T0 + 2000)]))
    assert _saved(d) == 0 and starts(d._joined().rounds) == [0, 2000]
    history.append(d._hist_path(), rnd(T0 + 9000))
    assert starts(_start(d)._joined().rounds) == [0, 2000, 9000]


@pytest.mark.parametrize("name", [history.FILE, history.FILE + history.REJECTED, history.ARCHIVE, "settings.json.broken",
                                  os.path.join(backups.DIR, "rounds-2026-11-01-vorher.jsonl")])
def test_who_had_rounds_once_is_no_new_user(desk, name):
    d = desk((), [match(T0)])
    path = os.path.join(d.folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("not readable\n")
    assert _start(d)._joined().rounds == [] and _saved(d) is None
    history.append(d._hist_path(), rnd(T0 + 9000))
    assert starts(_start(d)._joined().rounds) == [9000]


def test_a_start_that_cannot_read_or_save_decides_nothing(desk, monkeypatch):
    d = desk((), [match(T0)])
    with monkeypatch.context() as m:
        m.setattr(config.Settings, "save", lambda _s: False)
        assert _start(d).settings["matches_since"] is None and d._joined().rounds == []
    with monkeypatch.context() as m:
        def locked(*_a, **_k):
            raise PermissionError(13, "locked")
        m.setattr(history, "load_lost_rounds", locked)
        assert _start(d).settings["matches_since"] is None
    with open(os.path.join(d.folder, "settings.json"), "w", encoding="utf-8") as fh:
        fh.write("{broken")
    assert _start(d).settings["matches_since"] is None and d.settings.load_error
    d.settings.save()
    assert _start(d).settings["matches_since"] is None                  # the next start: a broken one lies beside it


@pytest.mark.parametrize("odd", [True, -1, "5", [1], 1e300, float("nan"), float("inf"), 10 ** 400])
def test_an_odd_limit_is_no_limit_decided(desk, odd):
    d = desk([rnd(T0)], [match(T0 - 9000), match(T0 + 2000)], matches_since=odd)
    assert starts(d._joined().rounds) == [0, 2000]


def test_rounds_that_went_to_the_archive_do_not_come_back_as_matches(desk, monkeypatch):
    monkeypatch.setattr(history, "KEEP", 3)
    monkeypatch.setattr(history, "_slack", lambda: 0)
    d = _start(desk([rnd(T0 + i * 1000) for i in range(3)], [match(T0 + i * 1000 - 38) for i in range(5)]))
    assert starts(d._joined().rounds) == [0, 1000, 2000, 2962, 3962]
    for i in range(3, 5):
        with open(d._hist_path(), "a", encoding="utf-8") as fh:         # long enough to be tidied
            fh.write(" " * 1000 + "\n")
        history.append(d._hist_path(), rnd(T0 + i * 1000))
    assert starts(history.load(d._hist_path())) == [2000, 3000, 4000]
    assert starts(d._joined().rounds) == [2000, 3000, 4000]


def test_all_rounds_deleted_brings_no_match_back(desk, monkeypatch):
    d = _start(desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)]))
    monkeypatch.setattr("fogscout.app_stats.time.time", lambda: T0 + 5000)
    d._stats_clear()
    assert d._joined().rounds == [] and _saved(d) == T0 + 5000
    d.export(match(T0 + 3000), match(T0 + 8000))                         # read later: only what was played since
    assert starts(d._joined().rounds) == [8000]
    history.append(d._hist_path(), FIRST)                                # an old backup brings the own rounds back
    assert starts(d._joined().rounds) == [-86400, 8000]


def test_matches_alone_can_be_cleared_too(desk):
    d = _start(desk((), [match(T0)]))
    d._stats_clear()
    assert d._joined().rounds == [] and "Es sind keine Runden gespeichert." not in d.logs
    d._stats_clear()
    assert d.logs[-1] == "Es sind keine Runden gespeichert."


def test_without_the_limit_on_the_disk_nothing_is_cleared(desk, monkeypatch):
    d = _start(desk([FIRST], [match(T0)]))
    limit = _saved(d)
    monkeypatch.setattr(d.settings, "save", lambda: False)
    d._stats_clear()
    assert starts(d._joined().rounds) == [-86400, 0] and d.settings["matches_since"] == limit
    assert d.logs == ["Die Einstellungen konnten nicht gespeichert werden – nichts geändert."]


def test_a_history_that_stays_keeps_its_limit(desk, monkeypatch):
    d = _start(desk([FIRST], [match(T0)]))
    limit = _saved(d)
    monkeypatch.setattr(history, "clear", lambda _p: False)
    d._stats_clear()
    assert starts(d._joined().rounds) == [-86400, 0] and d.settings["matches_since"] == limit == _saved(d)


class Stopped(BaseException):
    """The program ends here."""


@pytest.mark.parametrize("gone", [False, True], ids=["before the rounds", "after them"])
def test_a_deletion_that_was_cut_off_is_finished_or_taken_back_at_the_next_start(desk, monkeypatch, gone):
    d = _start(desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)]))
    limit, real = _saved(d), history.delete_many

    def cut(*a):
        if gone:
            real(*a)
        raise Stopped
    with monkeypatch.context() as m:
        m.setattr(history, "delete_many", cut)
        m.setattr(d, "_delete_end", lambda _gone: None)
        with pytest.raises(Stopped):
            d.delete(T0 + 38, T0 + 2000)
    d = _start(d)
    assert starts(d._joined().rounds) == ([-86400] if gone else [-86400, 38, 2000])
    assert d.settings["delete_open"] is None and _saved(d) == limit and bool(_mark(d)) == gone


@pytest.mark.parametrize("gone", [False, True], ids=["before the rounds", "after them"])
def test_clearing_that_was_cut_off_is_finished_or_taken_back(desk, monkeypatch, gone):
    d = _start(desk([FIRST], [match(T0)]))
    limit, real = _saved(d), history.clear

    def cut(path):
        if gone:
            real(path)
        raise Stopped
    with monkeypatch.context() as m:
        m.setattr(history, "clear", cut)
        m.setattr(d, "_delete_end", lambda _gone: None)
        with pytest.raises(Stopped):
            d._stats_clear()
    d = _start(d)
    assert starts(d._joined().rounds) == ([] if gone else [-86400, 0]) and (_saved(d) == limit) != gone
    assert d.settings["delete_open"] is None


@pytest.mark.parametrize("odd", ["x", 5, [], {}, {"t": [None, "a"]}, {"t": 3, "rounds_deleted": 7, "matches_since": "x"}])
def test_an_odd_open_deletion_does_not_stop_the_start(desk, odd):
    assert starts(_start(desk([FIRST], [match(T0)]), delete_open=odd)._joined().rounds) == [-86400, 0]


@pytest.mark.parametrize("what", ["file", "restore"])
def test_nothing_is_deleted_while_a_file_cannot_be_read_or_a_backup_comes_in(desk, monkeypatch, what):
    """Locked at the start: an own round shows as its match – deleting that would leave the round."""
    d = _start(desk([FIRST, rnd(T0 + 38)], [match(T0), match(T0 + 2000)]))
    real = history.load

    def locked(path, strict=False):
        if strict:
            raise PermissionError(13, "locked")
        return [r for r in real(path) if r.t < T0]
    d._report_once = lambda *_a: None
    if what == "file":
        monkeypatch.setattr(history, "load", locked)
        assert starts(d._joined().rounds) == [-86400, 0, 2000]
    else:
        d._restoring = True
    d.delete(T0 + 2000)
    d._stats_clear()
    monkeypatch.setattr(history, "load", real)
    d._restoring = False
    assert starts(_start(d)._joined().rounds) == [-86400, 38, 2000] and not _mark(d)
    assert len(d.logs) == 2 and all("gerade gesperrt" in text for text in d.logs)


def test_a_backup_folder_that_cannot_be_listed_decides_nothing(desk, monkeypatch):
    d = desk((), [match(T0)])
    os.mkdir(os.path.join(d.folder, "backup"))
    monkeypatch.setattr(os, "listdir", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
    assert _saved(_start(d)) is None


def test_the_limit_stays_on_this_pc(tmp_path):
    data = {**config.DEFAULTS, "matches_since": T0}
    config.export_settings(data, str(tmp_path / "out.json"))
    assert "matches_since" not in json.loads((tmp_path / "out.json").read_text(encoding="utf-8"))
    backups.archive(str(tmp_path), str(tmp_path / "all.zip"), data)
    with zipfile.ZipFile(tmp_path / "all.zip") as z:
        assert "matches_since" not in json.loads(z.read(backups.SETTINGS_NAME))
    (tmp_path / "in.json").write_text(json.dumps({**data, "matches_since": 0}), encoding="utf-8")
    assert config.read_backup(str(tmp_path / "in.json"), data)["matches_since"] == T0
    assert config.reset_data(data)["matches_since"] == T0
    assert config.reset_data(data, keep_content=False)["matches_since"] == T0
