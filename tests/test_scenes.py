"""1.57.177: the scene search – "two downs within 20 seconds" over the events files beside the recordings."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from fogscout import moments, scenes  # noqa: E402
from fogscout.recindex import Recording  # noqa: E402


def _ev(*times, kind="down"):
    return [(float(t), kind, 1 + i % 4) for i, t in enumerate(times)]


def test_a_scene_is_enough_events_within_the_window_and_none_counts_twice():
    ev = _ev(10, 40, 55, 58, 100, 119, 121) + _ev(41, 42, kind="hook")
    assert scenes.find(ev, "down", 2, 20) == [(40, 58, 3), (100, 119, 2)]
    assert scenes.find(ev, "down", 3, 20) == [(40, 58, 3)]
    assert scenes.find(ev, "down", 4, 20) == []
    assert scenes.find(ev, "hook", 2, 10) == [(41, 42, 2)]
    assert scenes.find(ev, "hook", 1, 0) == [(41, 41, 1), (42, 42, 1)]                 # one each: no window
    assert scenes.find([], "down", 1, 10) == []
    assert scenes.find(_ev(0, 20), "down", 2, 20) == [(0, 20, 2)]                      # the edge belongs to it


def _library(tmp_path):
    recs = []
    for i, times in enumerate(((10, 15), (10, 90), None, (5, 6))):
        name = f"r{i}.mkv"
        (tmp_path / name).write_bytes(b"x")
        if times:
            (tmp_path / (name + moments.EVENTS_SUFFIX)).write_bytes(moments.dump_game(_ev(*times)))
        recs.append(Recording(t=float(i), file=name, events=name + moments.EVENTS_SUFFIX if times else ""))
    return recs


def test_the_search_names_the_newest_first_and_says_what_it_could_not_search(tmp_path):
    recs = _library(tmp_path)
    found, known, unknown = scenes.search(str(tmp_path), recs, "down", 2, 20, scenes.Library())
    assert [(s.rec.t, s.start, s.end, s.n) for s in found] == [(3.0, 5.0, 6.0, 2), (0.0, 10.0, 15.0, 2)]
    assert (known, unknown) == (3, 1)
    os.remove(tmp_path / "r3.mkv")                                                     # the video is gone: no scene
    assert [s.rec.t for s in scenes.search(str(tmp_path), recs, "down", 2, 20, scenes.Library())[0]] == [0.0]


def test_the_search_stays_in_the_recordings_folder_and_can_be_stopped(tmp_path):
    folder = tmp_path / "rec"
    folder.mkdir()
    recs = _library(tmp_path)
    recs[0].events = "../r0.mkv" + moments.EVENTS_SUFFIX                               # the index is user-writable
    assert scenes.search(str(folder), recs[:1], "down", 2, 20, scenes.Library()) == ([], 0, 1)
    assert scenes.search(str(tmp_path), recs, "down", 2, 20, scenes.Library(), stop=lambda: True) is None


def test_a_file_is_read_again_only_when_it_changed(tmp_path, monkeypatch):
    _library(tmp_path)
    path, lib, reads = str(tmp_path / ("r0.mkv" + moments.EVENTS_SUFFIX)), scenes.Library(), []
    real = moments.load_game
    monkeypatch.setattr(moments, "load_game", lambda p: reads.append(p) or real(p))
    assert len(lib.events(path)) == 2 and len(lib.events(path)) == 2 and len(reads) == 1
    with open(path, "wb") as fh:
        fh.write(moments.dump_game(_ev(1, 2, 3)))
    assert len(lib.events(path)) == 3 and len(reads) == 2
    os.remove(path)
    assert lib.events(path) == []


def test_every_kind_offered_is_one_the_recorder_writes():
    from fogscout.roundreport import KIND_NAMES
    assert set(scenes.KINDS) <= set(moments.GAME_KINDS) and set(scenes.KINDS) <= set(KIND_NAMES)
