"""The recordings/clips index without OBS (recindex), 1.38.57 (security review): the index files are user-writable –
pruning deletes only recording files named in them, never an index, and one malformed line breaks nothing."""
import json
import os
import sys
import time

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from fogscout import recindex  # noqa: E402


def _write(path, data=b"\0" * 100):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def test_pruning_never_deletes_an_index_or_a_file_that_is_no_recording(tmp_path):
    folder = str(tmp_path)
    _write(os.path.join(folder, recindex.INDEX), b"{}\n" * 50)
    _write(os.path.join(folder, recindex.CLIPS_DIR, recindex.CLIPS_INDEX), b"{}\n" * 50)
    _write(os.path.join(folder, "notes.txt"))
    _write(os.path.join(folder, "r0.mkv"))
    recs = [recindex.Recording(t=1.0, file=recindex.INDEX),
            recindex.Recording(t=2.0, file="Clips/" + recindex.CLIPS_INDEX, farming=True),
            recindex.Recording(t=3.0, file="notes.txt", pre=recindex.INDEX),
            recindex.Recording(t=4.0, file="r0.mkv")]
    left, deleted = recindex.prune(folder, recs, limit=1, reserve=0, free=10 ** 9)
    assert deleted == ["r0.mkv"]
    for name in (recindex.INDEX, os.path.join(recindex.CLIPS_DIR, recindex.CLIPS_INDEX), "notes.txt"):
        assert os.path.exists(os.path.join(folder, name))
    left, deleted = recindex.prune_farming(folder, recs, days=1, now=10 ** 9)
    assert deleted == [] and os.path.exists(os.path.join(folder, recindex.CLIPS_DIR, recindex.CLIPS_INDEX))
    assert not recindex.deletable(recindex.OLD_INDEX) and not recindex.deletable("x/" + recindex.OLD_CLIPS_INDEX)
    assert recindex.deletable("Farming/2026-10-17 21-40 Coal Tower.MKV")


def test_a_malformed_index_line_is_skipped_or_coerced(tmp_path):
    folder = str(tmp_path)
    lines = [{"t": 1.0, "file": ["a"]},                                    # no file name: skipped
             {"t": 2.0, "file": ""},
             {"t": 3.0, "file": "b.mkv", "size": "x", "end": "y", "label": 5, "marks": [1, "z", 2.5, None],
              "keep": "yes", "extra": [1]},
             {"t": "soon", "file": "c.mkv", "pre": 7}]
    with open(os.path.join(folder, recindex.INDEX), "w", encoding="utf-8") as f:
        f.write("".join(json.dumps(d) + "\n" for d in lines))
    recs = recindex.load_index(folder)
    assert [r.file for r in recs] == ["b.mkv", "c.mkv"]
    b, c = recs
    assert (b.size, b.end, b.label, b.marks, b.keep, b.extra) == (0, 0.0, "", [1.0, 2.5], False, {})
    assert (c.t, c.pre) == (0.0, "")
    _write(os.path.join(folder, "b.mkv"))
    left, _deleted = recindex.prune(folder, recs, limit=0, reserve=0, free=10 ** 9)   # nothing breaks on them
    assert [r.file for r in left] == ["b.mkv"]
    assert recindex.space(folder, recs).count == 2
    cdir = recindex.clips_dir(folder)
    os.makedirs(cdir)
    with open(os.path.join(cdir, recindex.CLIPS_INDEX), "w", encoding="utf-8") as f:
        f.write(json.dumps({"file": {"x": 1}}) + "\n" + json.dumps({"file": "a.mp4", "seconds": "long"}) + "\n")
    clips = recindex.load_clips(cdir)
    assert [(c.file, c.seconds) for c in clips] == [("a.mp4", 0.0)]


def test_a_delete_that_fails_is_logged_not_swallowed(tmp_path, monkeypatch, caplog):
    """1.57.58: on the user's exFAT drive every delete failed and nothing said so – the farming recordings of weeks
    stayed. Now the pass says how many and why (once), and the entries stay for the next pass."""
    import logging
    folder = str(tmp_path)
    for name in ("Farming/a.mp4", "Farming/b.mp4", "c.mp4"):
        _write(os.path.join(folder, name))
    recs = [recindex.Recording(t=1.0, file="Farming/a.mp4", farming=True),
            recindex.Recording(t=2.0, file="Farming/b.mp4", farming=True),
            recindex.Recording(t=3.0, file="c.mp4")]

    def refuse(folder, path):
        raise OSError(87, "Falscher Parameter")
    monkeypatch.setattr(recindex.fsops, "delete_inside", refuse)
    with caplog.at_level(logging.WARNING, logger="fogscout"):
        left, deleted = recindex.prune_farming(folder, recs, days=1, now=10 ** 9)
        assert deleted == [] and len(left) == 3
        left, deleted = recindex.prune(folder, recs, limit=1, reserve=0, free=10 ** 9)
        assert deleted == [] and len(left) == 3
    lines = [r.getMessage() for r in caplog.records]
    assert any(m.startswith("Farming-Aufnahmen aufräumen: 2 Datei(en) nicht gelöscht") for m in lines), lines
    assert any(m.startswith("Platz schaffen: ") for m in lines), lines


# ---- FSC-0108: a line of an index that cannot be read stays in it as it is
LINES = {"cut short": '{"t": 7.0, "file": "2026-10-17 21-40 Töten.mkv", "yt": "abc'.encode("utf-8"),
         "cut inside a character": b'{"t": 7.0, "file": "T\xc3',
         "with a mark before it": b'\xef\xbb\xbf{"t": 7.0, "file": "z.mkv", "keep": true}',
         "of another kind": b'{"version": 9, "entries": [1, 2]}', "no object": b"[1, 2]",
         "no text at all": b"\x00\xff\xfe\x00" * 4, "nested too deep": b"[" * 100000}


def _index(tmp_path, what):
    """(the folder of the index, its path, an entry's file name, load, save)"""
    if what == "round":
        return str(tmp_path), str(tmp_path / recindex.INDEX), "a.mkv", recindex.load_index, recindex.save_index
    cdir = recindex.clips_dir(str(tmp_path))
    return cdir, os.path.join(cdir, recindex.CLIPS_INDEX), "a.mp4", recindex.load_clips, recindex.save_clips


def _bytes(path):
    with open(path, "rb") as fh:
        return fh.read()


def _row(t, name, **more):
    return json.dumps({"t": t, "file": name, **more}).encode("utf-8")


@pytest.mark.parametrize("what", ["round", "clip"])
@pytest.mark.parametrize("line", LINES)
def test_a_line_that_cannot_be_read_stays_as_it_is(tmp_path, what, line):
    folder, path, name, load, save = _index(tmp_path, what)
    raw = LINES[line]
    _write(path, _row(5.0, "b" + name) + b"\n" + raw + b"\n" + _row(1.0, name) + b"\n")
    recs = load(folder, strict=True)
    assert [r.file for r in recs] == ["b" + name, name]
    recs[0].yt = "new"
    save(folder, recs)
    first = _bytes(path)
    assert first.count(raw + b"\n") == 1 and first.count(b"\n") == 3
    assert [(r.file, r.yt) for r in load(folder, strict=True)] == [(name, ""), ("b" + name, "new")]
    save(folder, load(folder, strict=True))                                    # and once more: nothing is added
    assert _bytes(path) == first


@pytest.mark.parametrize("what", ["round", "clip"])
@pytest.mark.parametrize("end", [b"\n", b"\r\n", b"\r", b""])
def test_what_stays_is_a_line_of_its_own_whatever_ends_it(tmp_path, what, end):
    folder, path, name, load, save = _index(tmp_path, what)
    _write(path, (end or b"\n").join([_row(1.0, name), b"", b"  ", b"not json", b"nor this"]) + end)
    save(folder, load(folder, strict=True))
    assert _bytes(path).split(b"\n", 1)[1] == b"not json" + (end or b"\n") + b"nor this" + end     # empty ones are nothing
    save(folder, load(folder, strict=True) + load(folder, strict=True))
    assert len(load(folder)) == 2 and _bytes(path).splitlines()[2:] == [b"not json", b"nor this"]


@pytest.mark.parametrize("what", ["round", "clip"])
def test_an_entry_that_is_taken_out_does_not_stay(tmp_path, what):
    folder, path, name, load, save = _index(tmp_path, what)
    _write(path, _row(1.0, name) + b"\nnot json\n" + _row(2.0, "b" + name) + b"\n")
    save(folder, [r for r in load(folder, strict=True) if r.file != name])
    assert [r.file for r in load(folder)] == ["b" + name] and b"not json\n" in _bytes(path)
    save(folder, [])
    assert load(folder) == [] and _bytes(path) == b"not json\n"


@pytest.mark.parametrize("what", ["round", "clip"])
def test_an_index_that_cannot_be_looked_at_is_not_written(tmp_path, what, monkeypatch):
    folder, path, name, load, save = _index(tmp_path, what)
    _write(path, _row(1.0, name) + b"\nnot json\n")
    recs, before, real = load(folder, strict=True), _bytes(path), recindex._open_index
    monkeypatch.setattr(recindex, "_open_index", lambda *_a: (_ for _ in ()).throw(PermissionError(13, "locked")))
    with pytest.raises(OSError):
        save(folder, recs)
    monkeypatch.setattr(recindex, "_open_index", real)
    assert _bytes(path) == before and os.listdir(folder) == [os.path.basename(path)]


@pytest.mark.parametrize("what", ["round", "clip"])
def test_an_entry_with_a_damaged_word_is_still_one(tmp_path, what):
    """Only its file counts – and a file can have that very sign in its name."""
    folder, path, name, load, save = _index(tmp_path, what)
    _write(path, '{"t": 1.0, "file": "a.mkv", "label": "Töten"}\n'.encode("cp1252") + '{"t": 2.0, "file": "T\ufffdten.mkv"}\n'.encode("utf-8"))
    save(folder, load(folder, strict=True))
    assert [(r.file, r.label) for r in load(folder)] == [("a.mkv", "T\ufffdten"), ("T\ufffdten.mkv", "")] and _bytes(path).count(b"\n") == 2


def test_a_round_whose_file_has_a_damaged_name_still_protects_its_other_files(tmp_path):
    """The start of the round that is kept is the file of another entry as well: clearing that one leaves it."""
    old = time.time() - 40 * 86400
    kept = json.dumps({"t": old, "file": "Töten.mkv", "keep": True, "pre": "p.mkv"}, ensure_ascii=False).encode("cp1252")
    _write(str(tmp_path / recindex.INDEX), kept + b"\n" + _row(old + 1, "p.mkv", farming=True) + b"\n")
    (tmp_path / "p.mkv").write_bytes(b"video")
    recs = recindex.load_index(str(tmp_path), strict=True)
    assert len(recs) == 2 and recs[0].pre == "p.mkv"
    recindex.prune_farming(str(tmp_path), recs, 7)
    assert (tmp_path / "p.mkv").exists()


def test_the_first_index_of_a_folder_is_written(tmp_path):
    recindex.save_index(str(tmp_path), [recindex.Recording(t=1.0, file="a.mkv")])
    assert [r.file for r in recindex.load_index(str(tmp_path), strict=True)] == ["a.mkv"]
