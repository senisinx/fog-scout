"""1.57.174: what the audit of the whole program found where data got lost – each of these failed before."""
import json
import os
import sys
import types

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fogscout import backups, clipedit, config, history, obsrec, official, project, projectsave, recindex, roundexport  # noqa: E402

T0 = 1_700_000_000.0


def _recs(folder, *entries):
    recs = [recindex.Recording(**e) for e in entries]
    for r in recs:
        for n in (r.file, r.pre):
            if n:
                (folder / n).write_bytes(b"x" * 100)
    recindex.save_index(str(folder), recs)
    return recs


def _recorder(folder):
    r = obsrec.Recorder(lambda *_a, **_k: None)                                     # not started
    r.folder = lambda: str(folder)
    r._look_at_space = lambda **_k: None
    return r


def test_two_recordings_with_one_start_are_told_apart(tmp_path):
    _recs(tmp_path, dict(t=T0, file="a.mkv"), dict(t=T0, file="b.mkv"))
    r = _recorder(tmp_path)
    r._set_keep(T0, True, "b.mkv")
    assert [(x.file, x.keep) for x in recindex.load_index(str(tmp_path))] == [("a.mkv", False), ("b.mkv", True)]
    r._delete_one(T0, "b.mkv")
    assert (tmp_path / "a.mkv").exists() and not (tmp_path / "b.mkv").exists()
    r._delete_one(T0, "c.mkv")                                                # gone meanwhile: not the other one
    assert (tmp_path / "a.mkv").exists()


def test_a_locked_index_is_never_written_empty(tmp_path, monkeypatch):
    _recs(tmp_path, dict(t=T0, file="a.mkv"), dict(t=T0 + 1, file="b.mkv"))
    before = (tmp_path / recindex.INDEX).read_bytes()
    monkeypatch.setattr(recindex, "LOCKED_WAIT_S", 0)
    real = open

    def locked(path, *a, **k):
        if str(path).endswith(recindex.INDEX) and "b" not in "".join(map(str, a)):
            raise PermissionError(13, "locked")
        return real(path, *a, **k)
    monkeypatch.setattr(recindex, "open", locked, raising=False)
    r = _recorder(tmp_path)
    with pytest.raises(OSError):
        r._set_keep(T0, True)
    r.cfg.on, r.cfg.farming_days = True, 7
    with pytest.raises(OSError):
        r._expire_farming(force=True)
    assert (tmp_path / recindex.INDEX).read_bytes() == before
    assert recindex.load_index(str(tmp_path)) == []                           # the page: still just nothing to show


def test_cleaning_up_spares_a_video_a_kept_entry_names_too(tmp_path):
    recs = _recs(tmp_path, dict(t=T0, file="a.mkv", farming=True), dict(t=T0 + 1, file="a.mkv", keep=True),
                 dict(t=T0 + 2, file="c.mkv"))
    left, deleted = recindex.prune(str(tmp_path), recs, 1, 0, free=10**12)
    assert (tmp_path / "a.mkv").exists() and deleted == ["c.mkv"] and len(left) == 2
    left, deleted = recindex.prune_farming(str(tmp_path), recs[:2], 7, now=T0 + 30 * 86400)
    assert (tmp_path / "a.mkv").exists() and not deleted


def test_a_video_that_cannot_be_deleted_keeps_its_companions(tmp_path, monkeypatch):
    recs = _recs(tmp_path, dict(t=T0, file="a.mkv", pre="p.mkv", farming=True))
    real = recindex.fsops.delete_inside

    def delete(folder, path):
        if path.endswith("a.mkv"):
            raise PermissionError(13, "open in a player")
        real(folder, path)
    monkeypatch.setattr(recindex.fsops, "delete_inside", delete)
    assert recindex.prune(str(tmp_path), recs, 1, 0, free=10**12) == (recs, [])
    assert recindex.prune_farming(str(tmp_path), recs, 7, now=T0 + 30 * 86400) == (recs, [])
    assert (tmp_path / "p.mkv").exists()


class _Obs:
    """A client that answers from ``state`` and notes what it was asked."""

    def __init__(self, state):
        self.state, self.asked = state, []

    def request(self, what, _data=None):
        self.asked.append(what)
        if what == "GetRecordStatus":
            return {"outputActive": self.state["on"], "outputDuration": self.state["ms"]}
        if what == "StartRecord":
            self.state["on"] = self.state.get("takes", True)
            raise obsrec.ObsError("connection closed")
        return {}

    def close(self):
        pass


def test_a_recording_the_user_started_meanwhile_is_not_stopped(tmp_path):
    state = {"on": True, "ms": 60000}
    c = _Obs(state)
    r = _recorder(tmp_path)
    r._client = lambda: c
    r.active = {"t": T0, "since": T0}
    r._look_at_output(r.active)
    state["ms"] = 65000
    r._look_at_output(r.active)
    assert not r.active.get("gone")
    state["ms"] = 4000                                                        # stopped in OBS, another one started
    r._finish({})
    assert r.active is None and "StopRecord" not in c.asked
    r.active, state["ms"] = {"t": T0, "since": T0, "seen_ms": 3000}, 9000     # ours still: stopped as before
    r._finish({})
    assert c.asked[-1] == "StopRecord"


def test_a_lost_answer_to_the_start_does_not_leave_obs_recording_for_nobody(tmp_path):
    r = _recorder(tmp_path)
    c = _Obs({"on": False, "ms": 0})
    r._client = lambda: c
    r._start_record(c)                                                        # it records: ours
    c.state.update(on=False, takes=False)
    with pytest.raises(obsrec.ObsError):
        r._start_record(c)


def _round(t, **k):
    return history.Round(t=t, map_id="coal", map="Coal Tower", seconds=600, region="eu-central-1", source="auto", **k)


def test_clearing_the_history_copies_the_archive_too_and_says_when_it_failed(tmp_path, monkeypatch):
    p = str(tmp_path / history.FILE)
    history.append(p, _round(T0))
    (tmp_path / history.ARCHIVE).write_text("old rounds\n", encoding="utf-8")
    both = (history.FILE, history.ARCHIVE)
    backups.snapshot(str(tmp_path), tag="vorher", files=both)
    assert all(backups.saved(str(tmp_path), n) for n in both)
    (tmp_path / history.ARCHIVE).write_text("more\n", encoding="utf-8")
    assert not backups.saved(str(tmp_path), history.ARCHIVE)
    real = os.remove

    def remove(path):
        if path == p:
            raise PermissionError(13, "locked")
        real(path)
    monkeypatch.setattr(history.os, "remove", remove)
    assert not history.clear(p) and (tmp_path / history.ARCHIVE).exists()
    monkeypatch.undo()
    assert history.clear(p) and not (tmp_path / history.ARCHIVE).exists()


def test_an_added_lost_round_does_not_hide_an_unreadable_line(tmp_path):
    p = str(tmp_path / history.FILE)
    history.append(p, _round(T0))
    with open(p, "ab") as fh:
        fh.write(b'{"t": "odd", "map": "X"}\n')
    history._rewrite(p, history.load(p), [{"t": T0 + 5, "lost": True}])
    assert "odd" in open(p + history.REJECTED, encoding="utf-8").read()


def test_an_unreadable_official_line_is_kept_aside(tmp_path):
    p = str(tmp_path / official.FILE)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"t": T0, "map": "A", "bp": "many"}) + "\n")
    official.merge(p, [official.Match(t=T0 + 5000, map="B", custom=False, role="killer", character="x", seconds=600, bp=1,
                                      status="", img="", opp=[])])
    assert "many" in open(p + history.REJECTED, encoding="utf-8").read() and len(official.load(p)) == 1


def test_a_damaged_official_line_cannot_fill_the_memory():
    m = official._match_line(json.dumps({"t": T0, "map": "A", "bp": 10**12, "perks": [["p", str(i)] for i in range(5000)]}))
    assert len(m.perks) <= official.MAX_PAIRS and m.bp <= official.MAX_BP


def test_an_export_that_fails_leaves_the_last_one(tmp_path, monkeypatch):
    p = tmp_path / "e.csv"
    p.write_text("last export", encoding="utf-8")
    monkeypatch.setattr(roundexport.fsops.os, "fsync", lambda fd: (_ for _ in ()).throw(OSError(28, "disk full")))
    with pytest.raises(OSError):
        roundexport.write(str(p), "csv", ["A"], [["1"]])
    assert p.read_text(encoding="utf-8") == "last export"


def test_settings_say_whether_they_were_written(tmp_path, monkeypatch):
    s = config.Settings(str(tmp_path / "settings.json"))
    assert s.save() is True
    monkeypatch.setattr(config.fsops, "write_atomic", lambda *_a: (_ for _ in ()).throw(OSError(28, "disk full")))
    assert s.save() is False


def test_a_project_keeps_every_box_and_its_id_is_no_path(tmp_path):
    st = project.EditState([clipedit.Part(0, 5)], boxes=[(0.01, 0.01, 0.1, 0.1)] * 120, censor_on=True)
    d = project.to_dict2(project.content_dict(st), project.new_id(), {}, {}, None)
    got = project.validate(d, 10.0, [clipedit.Part(0, 5)])
    assert len(got[0].boxes) == 120
    for pid, ok in ((d["id"], True), ("../../x", False), ("C:\\Windows\\x", False), ("a" * 65, False)):
        path = tmp_path / ("p" + project.EXT)
        path.write_text(json.dumps(dict(d, id=pid)), encoding="utf-8")
        project._SCAN_CACHE.clear()
        assert bool(project.read_entry(str(path)).id) is ok, pid
    path.write_text("[" * 200_000, encoding="utf-8")                         # RecursionError: an unreadable file
    project._SCAN_CACHE.clear()
    assert project.read_entry(str(path)).ok is False


def test_undo_while_the_project_file_is_away_does_not_count_as_saved():
    """Step 7 failed: the file is a backup only, its successor a temp file. Undo to the last saved state asked for what
    "the disk already holds" – and the program ended without a project file."""
    slot = types.SimpleNamespace(disk_content_hash="A", base_hash="x", pending_tmp="t")
    slot.cv = __import__("threading").Condition()
    projectsave.Registry._recovered(slot, "new")
    assert slot.pending_tmp is None and slot.disk_content_hash is None


def test_a_piece_of_a_tenth_and_a_long_reversed_one(tmp_path):
    p = clipedit.Part(0.9, 1.0)
    assert p.end - p.start < 0.1 and len(clipedit.clean_parts([p], 1.0)) == 1
    info = clipedit.Info(duration=100.0, width=3440, height=1440, fps=60.0)
    ran = []
    ok, _why = clipedit.export("a.mp4", clipedit.Edit([clipedit.Part(0, 90, reverse=True)]), str(tmp_path / "o.mp4"),
                               "exact", "ffmpeg", run=lambda a: (ran.append(a), (1, b""))[1], info=info)
    assert not ok and not ran


def test_a_queued_export_keeps_its_name_from_the_mark_clips(tmp_path):
    name = str(tmp_path / (clipedit.clip_name("a.mp4", 0, 5) + ".mp4"))
    got = clipedit.cut_marks("a.mp4", [(0, 5)], str(tmp_path), "ffmpeg", run=lambda a: (1, b""), taken=lambda: [name])
    assert got[0][3] == "there"
