"""FSC-0073: which folder, which file and which moment is meant – recordings and clips that wait for an index, links and uploads
when the drive gets another letter, another folder is chosen, an index cannot be read or a round begins. Google is the fake
one, no thread runs."""
import json
import os

import pytest

from fogscout import obsrec, recindex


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
