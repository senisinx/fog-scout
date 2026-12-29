"""FSC-0073: which folder, which file and which moment is meant – recordings and clips that wait for an index, links and uploads
when the drive gets another letter, another folder is chosen, an index cannot be read or a round begins. Google is the fake
one, no thread runs."""
import json
import os
import types

import pytest

from fogscout import obsrec, recindex
from test_upload_queue import _clip_entry
from test_upload_rest import _lock_index

MB = 1024 ** 2


@pytest.fixture
def sticks(monkeypatch):
    """Drives with a volume name: ``sticks["V"]`` = the recordings folder on that volume now, None = pulled."""
    where, real = {}, obsrec.find_folder
    monkeypatch.setattr(obsrec, "find_folder", lambda volume, rel, last:
                        next((where[v] for v in where if v.lower() == volume.lower()), None) if volume else real("", rel, last))
    return where


def _recorder(volume="V", **cfg):
    said = []
    r = obsrec.Recorder(lambda kind, **d: said.append((kind, d)))
    r.cfg, r._look_at_space, r.said = obsrec.Config(on=True, volume=volume, rel="DBD", **cfg), lambda **_k: None, said
    return r


def _work(r):
    """The commands that wait, then everything that waits for an index."""
    while not r.cmds.empty():
        r._command(*r.cmds.get())
    r._late_steps(force=True)


def _clips(folder):
    return {c.file: c for c in obsrec.load_clips(obsrec.clips_dir(folder))}


def _file(path, size=100, fill=b"\0"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as fh:
        fh.write(fill * size)
    return path


# ------------------------------------------------------------------ whether a file is gone
@pytest.mark.parametrize("kept", [False, True])
def test_a_recording_in_a_folder_that_cannot_be_looked_into_keeps_its_entry(tmp_path, monkeypatch, kept):
    folder, closed = str(tmp_path / "rec"), [True]
    path = _file(os.path.join(folder, "Farming", "a.mkv"))
    recs = [obsrec.Recording(t=1.0, file="Farming/a.mkv", yt="vid", keep=kept, farming=True)]

    def inside(p):
        return closed[0] and os.path.normcase(str(p)).startswith(os.path.normcase(os.path.dirname(path)))
    for mod, name in ((os, "stat"), (os, "scandir"), (os, "listdir")):
        def look(p=".", *a, _real=getattr(mod, name), **k):
            if not isinstance(p, int) and inside(p):
                raise PermissionError(5, "no access")
            return _real(p, *a, **k)
        monkeypatch.setattr(mod, name, look)
    exists = os.path.exists
    monkeypatch.setattr(os.path, "exists", lambda p: not inside(p) and exists(p))
    left, deleted = recindex.prune(folder, recs, limit=0, reserve=0, free=10 ** 9)
    assert [(r.file, r.yt) for r in left] == [("Farming/a.mkv", "vid")] and not deleted
    closed[0] = False
    os.remove(path)                                           # control: gone for certain
    assert recindex.prune(folder, recs, limit=0, reserve=0, free=10 ** 9) == ([], [])


def test_a_recording_whose_folder_was_deleted_is_gone(tmp_path):
    folder = str(tmp_path / "rec")
    os.makedirs(folder)
    assert recindex.prune(folder, [obsrec.Recording(t=1.0, file="Farming/a.mkv")], limit=0, reserve=0, free=10 ** 9) == ([], [])
    assert recindex._gone(folder, os.path.join(folder, "Farming", "a.mkv"))
    assert not recindex._gone(str(tmp_path / "away"), str(tmp_path / "away" / "Farming" / "a.mkv"))


# ------------------------------------------------------------------ clips whose entry does not say their kind
def test_a_clip_without_a_kind_is_listed_with_the_clips(tmp_path):
    cdir = obsrec.clips_dir(str(tmp_path))
    for n in ("old.mp4", "new.mp4", "f8.mp4"):
        _file(os.path.join(cdir, n))
    with open(os.path.join(cdir, obsrec.CLIPS_INDEX), "w", encoding="utf-8") as fh:
        for d in ({"file": "old.mp4", "t": 1.0}, {"file": "new.mp4", "t": 2.0, "kind": "clip"},
                  {"file": "f8.mp4", "t": 3.0, "kind": "instant"}):
            fh.write(json.dumps(d) + "\n")
    for _again in range(2):                                   # the second time as the program wrote it
        clips = obsrec.list_clips(cdir, [])
        assert [c.file for c in obsrec.select_clips(clips, kind="clip")] == ["new.mp4", "old.mp4"]
        assert [c.file for c in obsrec.select_clips(clips, kind="instant")] == ["f8.mp4"]
        assert next(c for c in clips if c.file == "old.mp4").kind == ""      # its length is still looked at before it goes up
        obsrec.save_clips(cdir, obsrec.load_clips(cdir))


# ------------------------------------------------------------------ what waits belongs to one folder, whatever letter it has
def _big(monkeypatch):
    """Every video counts as 900 MB."""
    real = os.path.getsize
    monkeypatch.setattr(os.path, "getsize", lambda p: 900 * MB if str(p).endswith(".mkv") else real(p))


@pytest.mark.parametrize("letters", [1, 2])
def test_the_recording_filed_last_stays_when_an_older_entry_follows_the_drive(tmp_path, monkeypatch, sticks, letters):
    _big(monkeypatch)
    old, new = str(tmp_path / "E"), str(tmp_path / "F")
    for n in ("a.mkv", "b.mkv"):
        _file(os.path.join(old, n))
    sticks["V"], r, on = old, _recorder(limit_gb=1), _lock_index(monkeypatch, "save_index")
    r._entry_later(r.folder(), obsrec.Recording(t=1.0, file="a.mkv"))
    on[0] = False
    r._filed[r._place(r.folder())] = "b.mkv"                  # as _file_away notes it
    obsrec.save_index(old, [obsrec.Recording(t=2.0, file="b.mkv")])
    if letters == 2:
        os.rename(old, new)
        sticks["V"] = new
    r._late_steps(force=True)
    assert os.path.exists(os.path.join(sticks["V"], "b.mkv")) and "b.mkv" in [x.file for x in obsrec.load_index(sticks["V"])] and not r._late


def test_the_recording_filed_last_stays_when_another_folder_is_chosen_meanwhile(tmp_path, monkeypatch, sticks):
    _big(monkeypatch)
    old, new = str(tmp_path / "E"), str(tmp_path / "F")
    for n in ("a.mkv", "b.mkv"):
        _file(os.path.join(old, n))
    sticks.update(V=old, W=str(tmp_path / "G"))
    r, on = _recorder(limit_gb=1), _lock_index(monkeypatch, "save_index")
    r._entry_later(r.folder(), obsrec.Recording(t=1.0, file="a.mkv"))
    on[0] = False
    r._filed[r._place(r.folder())] = "b.mkv"
    obsrec.save_index(old, [obsrec.Recording(t=2.0, file="b.mkv")])
    os.makedirs(sticks["W"])
    r.cfg = obsrec.Config(on=True, volume="W", rel="DBD", limit_gb=1)
    os.rename(old, new)
    sticks["V"] = new
    r._late_steps(force=True)
    assert os.path.exists(os.path.join(new, "b.mkv")) and not r._late and not obsrec.load_index(sticks["W"])


@pytest.mark.parametrize("what", ["clip", "round", "link"])
def test_what_waits_for_a_drive_is_not_written_to_the_one_that_got_its_letter(tmp_path, sticks, monkeypatch, what):
    """The drive is pulled, another one with the same folder and files of the same names gets its letter."""
    letter, away = str(tmp_path / "E"), str(tmp_path / "pulled")
    _file(os.path.join(letter, "Clips", "a.mp4"))
    _file(os.path.join(letter, "a.mkv"))
    _clip_entry(_at(letter), kind="clip")
    sticks["V"], r, on = letter, _recorder(), _lock_index(monkeypatch, "save_index" if what == "round" else "save_clips")
    assert r.folder() == letter
    if what == "clip":
        r.add_clip(file="a.mp4", path=os.path.join(letter, "Clips", "a.mp4"), kind="clip", label="Ormond")
    elif what == "round":
        r._entry_later(r.folder(), obsrec.Recording(t=5.0, file="a.mkv"))
    else:
        r.set_link("clip", "Clips/a.mp4", "vid")
    _work(r)
    on[0] = False
    assert len(r._late) == 1
    os.rename(letter, away)
    sticks["V"] = None
    _file(os.path.join(letter, "Clips", "a.mp4"), 50)
    _file(os.path.join(letter, "a.mkv"), 50)
    _clip_entry(_at(letter), kind="clip", yt="other", label="Haddonfield")
    _work(r)
    c = _clips(letter)["a.mp4"]
    assert (c.yt, c.label) == ("other", "Haddonfield") and not obsrec.load_index(letter) and len(r._late) == 1
    sticks["V"] = away                                        # back, with another letter
    _work(r)
    c = _clips(away)["a.mp4"]
    assert not r._late and {"clip": c.label == "Ormond", "link": c.yt == "vid",
                            "round": [x.file for x in obsrec.load_index(away)] == ["a.mkv"]}[what]


def _at(folder):
    return types.SimpleNamespace(folder=folder)


# ------------------------------------------------------------------ the entry of a clip
@pytest.mark.parametrize("volumes", [True, False])
@pytest.mark.parametrize("seen", [True, False])
def test_a_clip_saved_in_one_folder_never_replaces_the_one_of_another(tmp_path, sticks, volumes, seen):
    """``seen``: the drive drops out only after the clip was handed over."""
    a, b, off = str(tmp_path / "A"), str(tmp_path / "B"), str(tmp_path / "off")
    out = _file(os.path.join(a, "Clips", "a.mp4"))
    _file(os.path.join(b, "Clips", "a.mp4"), 50)
    _clip_entry(_at(b), yt="link", label="Haddonfield")
    sticks.update(V=a, W=b)
    first, second = ((obsrec.Config(on=True, volume=v, rel="DBD") for v in "VW") if volumes else
                     (obsrec.Config(on=True, folder=f) for f in (a, b)))
    r = _recorder()
    r.cfg = first
    assert r.folder() == a
    if seen:
        r.add_clip(file="a.mp4", path=out, kind="clip", label="Ormond", mix=True)
    os.rename(a, off)
    sticks["V"] = None
    if not seen:
        r.add_clip(file="a.mp4", path=out, kind="clip", label="Ormond", mix=True)
    _work(r)
    r.configure(second)
    _work(r)
    c = _clips(b)["a.mp4"]
    assert (c.yt, c.label, c.mix) == ("link", "Haddonfield", False) and len(r._late) == 1
    os.rename(off, a)
    sticks["V"] = a
    _work(r)
    assert _clips(a)["a.mp4"].label == "Ormond" and _clips(a)["a.mp4"].mix and not r._late
    assert _clips(b)["a.mp4"].label == "Haddonfield"


@pytest.mark.parametrize("seen", [True, False])
def test_another_file_under_the_name_of_a_waiting_clip_keeps_its_own_entry(tmp_path, sticks, seen):
    a = str(tmp_path / "A")
    out = _file(os.path.join(a, "Clips", "a.mp4"))
    sticks["V"], r = a, _recorder()
    r.folder()
    if seen:
        r.add_clip(file="a.mp4", path=out, label="Ormond", mix=True)
    sticks["V"] = None
    r._folder_hit = None
    os.rename(a, a + " off")
    if not seen:
        r.add_clip(file="a.mp4", path=out, label="Ormond", mix=True)
    _work(r)
    assert len(r._late) == 1
    os.rename(a + " off", a)
    sticks["V"] = a
    _file(out, 50)
    _clip_entry(_at(a), yt="link", label="Haddonfield")
    _work(r)
    c = _clips(a)["a.mp4"]
    assert (c.yt, c.label, c.mix) == ("link", "Haddonfield", False) and not r._late


def test_a_clip_that_waits_keeps_the_time_it_was_saved_at(tmp_path, sticks, monkeypatch):
    a, clock = str(tmp_path / "A"), [1000.0]
    out = _file(os.path.join(a, "Clips", "a.mp4"))
    monkeypatch.setattr(obsrec.time, "time", lambda: clock[0])
    sticks["V"], r = None, _recorder()
    r.add_clip(file="a.mp4", path=out)
    for clock[0] in (1020.0, 1060.0):
        _work(r)
    sticks["V"] = a
    _work(r)
    assert _clips(a)["a.mp4"].t == 1000.0
