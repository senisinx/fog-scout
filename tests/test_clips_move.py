"""FSC-0133: a clip made with F8 goes from the normal folder into the one for clips when nothing runs. Drives and files are made up, no thread
runs; the steps themselves are those of test_farming_move."""
import json
import os
import shutil

import pytest

from fogscout import clipmove, farmmove, filehash, filekey, fsops, obsrec, recindex, recroots
from fogscout.recindex import Clip, clips_dir, list_clips, load_clips, save_clips
import test_clips_folder
import test_farming_folder
import test_farming_move
from test_farming_folder import T, _recorder, _spot, _work

sticks, page, clips, at_once = test_farming_folder.sticks, test_farming_folder.page, test_clips_folder.clips, test_farming_move.at_once
F, NAME = "f|rec", "2026-12-20 20-15 Coal Tower (Sofort-Clip).mp4"
DATA = bytes(range(256)) * 50
GB = 1024 ** 3
STAYS = clipmove.STAYS.format(file=NAME)


def _start(sticks, clips="F", former=(), **cfg):
    r = _recorder(sticks, farming="")
    r.cfg = obsrec.replace(r.cfg, clips=_spot(clips) if clips else recroots.Spot(), clips_former=tuple(map(_spot, former)), **cfg)
    r.protect(())
    return r


def _made(r, sticks, name=NAME, t=T):
    """F8: the clip lies in the normal folder."""
    cdir = clips_dir(sticks["D"])
    os.makedirs(cdir, exist_ok=True)
    path = os.path.join(cdir, name)
    with open(path, "wb") as fh:
        fh.write(DATA)
    r._clip_there(path, filekey.of_clip(path, filekey.place_at(sticks["D"])), {"t": t, "kind": "instant", "seconds": 30.0, "mix": True, "source": T, "label": "Coal Tower"}, {})


def _go(r, n=10):
    for _ in range(n):
        r.clip_moves.poke()
        r.clip_moves.step()
        _work(r)


def _lie(sticks):
    """{folder: its files in Clips/}, without the index and what was left half copied."""
    return {v: sorted(n for n in os.listdir(clips_dir(sticks[v])) if n != recindex.CLIPS_INDEX and not farmmove.PART_RE.fullmatch(n)) if os.path.isdir(clips_dir(sticks[v])) else []
            for v in "DF"}


def _entries(sticks, v):
    return load_clips(clips_dir(sticks[v])) if os.path.isdir(clips_dir(sticks[v])) else []


def _arrived(sticks, name=NAME):
    [c] = _entries(sticks, "F")
    assert _lie(sticks) == {"D": [], "F": [name]} and _entries(sticks, "D") == []
    with open(os.path.join(clips_dir(sticks["F"]), name), "rb") as fh:
        assert fh.read() == DATA
    assert (c.file, c.t, c.kind, c.seconds, c.mix, c.source, c.label, c.move) == (name, T, "instant", 30.0, True, T, "Coal Tower", None)
    return c


def _said(r):
    return [d["text"] for k, d in r.said if k == "warn"]


# ------------------------------------------------------------------ the way
def test_it_goes_there_when_nothing_runs(sticks):
    r = _start(sticks)
    r.in_round = lambda: True
    _made(r, sticks)
    sticks["asked"].clear()
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": []} and "F" not in sticks["asked"]         # no other drive is asked in a round
    assert _entries(sticks, "D")[0].move == farmmove.WAIT
    r.in_round = lambda: False
    _go(r)
    _arrived(sticks)
    assert not _said(r) and not r.clip_moves.held
    assert [d["file"] for k, d in r.said if k == "changed" and d["what"] == "clip_move"]
    r.clip_moves.step()
    assert r.clip_moves._due == float("inf")                                             # nothing more is looked for


def test_a_new_one_is_left_alone_for_a_while(sticks, monkeypatch):
    """Whether it goes up by itself is known only then."""
    now = [100.0]
    monkeypatch.setattr(clipmove, "time", type("Clock", (), {"monotonic": staticmethod(lambda: now[0])}))
    monkeypatch.setattr(farmmove, "SETTLE_S", 60.0)
    r = _start(sticks)
    _made(r, sticks)
    for now[0], there in ((159.0, []), (160.0, [NAME])):
        _go(r)
        assert _lie(sticks)["F"] == there


@pytest.mark.parametrize("clips", ["", "D"])
def test_without_a_folder_of_their_own_it_is_as_ever(sticks, clips):
    r = _start(sticks, clips)
    _made(r, sticks)
    with open(os.path.join(clips_dir(sticks["D"]), recindex.CLIPS_INDEX), encoding="utf-8") as fh:
        assert '"move"' not in fh.read()
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": []}


def test_a_later_choice_does_not_mean_it(sticks):
    _made(_start(sticks), sticks)
    _go(_start(sticks, ""))
    assert _entries(sticks, "D")[0].move is None
    _go(_start(sticks))
    assert _lie(sticks) == {"D": [NAME], "F": []}


@pytest.mark.parametrize("before", [True, False])
def test_whenever_it_ends_the_clip_is_there_once_and_the_next_start_goes_on(sticks, monkeypatch, before):
    left = [0]

    def ends(real):
        def call(*args, **kw):
            left[0] -= 1
            if left[0] == 0 and before:
                raise test_farming_move.Power
            out = real(*args, **kw)
            if left[0] == 0:
                raise test_farming_move.Power
            return out
        return call
    for mod, name in ((clipmove, "save_clips"), (fsops, "create_exclusive"), (fsops, "delete_inside")):
        monkeypatch.setattr(mod, name, ends(getattr(mod, name)))
    for k in range(1, 20):
        for v in "DF":
            shutil.rmtree(sticks[v])
            os.makedirs(sticks[v])
        left[0] = 0
        r = _start(sticks)
        _made(r, sticks)
        left[0] = k
        try:
            _go(r)
        except test_farming_move.Power:
            pass
        over, left[0] = left[0] > 0, 0
        whole = [v for v in "DF" for c in _entries(sticks, v) if os.path.isfile(p := os.path.join(clips_dir(sticks[v]), c.file))
                 and open(p, "rb").read() == DATA]
        assert whole, k
        shown = recroots.all_clips(list_clips(clips_dir(sticks["D"]), []), [c for one in _start(sticks).others.clips() for c in one.clips])
        assert len(shown) == 1, k
        r = _start(sticks)
        _go(r, 16)
        _arrived(sticks)
        if over:
            break
    assert k > 5


def test_a_round_that_begins_stops_the_copy(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    copy, runs = clipmove.copy, []

    def begins(folder, names, target, stop):
        runs.append(1)
        r.in_round = lambda: len(runs) == 1
        return copy(folder, names, target, stop)
    monkeypatch.setattr(clipmove, "copy", begins)
    _go(r)
    assert runs == [1] and _lie(sticks) == {"D": [NAME], "F": []} and r.clip_moves._tries == 0
    assert not any(map(farmmove.PART_RE.fullmatch, os.listdir(clips_dir(sticks["F"]))))              # stopped on its way, not when it was through
    runs.append(1)
    _go(r)
    _arrived(sticks)


@pytest.mark.parametrize("why", ["queued", "open", "link"])
def test_what_is_in_use_waits(sticks, monkeypatch, why):
    r, copy, runs = _start(sticks), clipmove.copy, []
    monkeypatch.setattr(clipmove, "copy", lambda *a: [runs.append(1), copy(*a)][1])
    _made(r, sticks)
    path = os.path.join(clips_dir(sticks["D"]), NAME)
    r.protect({("d|rec", f"Clips/{NAME}")} if why == "queued" else {path} if why == "open" else ())
    r.link_due = lambda rel, place: why == "link" and (rel, place) == (f"Clips/{NAME}", "d|rec")
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": []} and not runs
    r._set_link("clip", f"Clips/{NAME}", "video")
    r.protect(())
    r.link_due = lambda *_a: False
    r.clip_moves._later.clear()
    _go(r)
    assert _arrived(sticks).yt == "video"


def test_opened_just_before_the_copy_begins_it_is_left_alone(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(clipmove, "copy", lambda *_a: pytest.fail("copied"))
    r.clip_moves.poke()
    r.clip_moves.step()
    r.protect({os.path.join(clips_dir(sticks["D"]), NAME)})
    _work(r)
    assert _lie(sticks) == {"D": [NAME], "F": []} and r.clip_moves._tries == 0


def test_opened_while_it_was_copied_it_stays(sticks, monkeypatch):
    r, copy = _start(sticks), clipmove.copy
    _made(r, sticks)
    path = os.path.join(clips_dir(sticks["D"]), NAME)
    monkeypatch.setattr(clipmove, "copy", lambda *a: [copy(*a), r.protect({path})][0])
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": []} and _entries(sticks, "D")[0].move == farmmove.WAIT


def test_opened_while_both_are_there_the_original_waits(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": [NAME]} and r.clip_moves.held
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r.protect({os.path.join(clips_dir(sticks["D"]), NAME)})
    r.clip_moves._later.clear()
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": [NAME]} and [c.yt for c in _entries(sticks, "F")] == [""]
    cs = _entries(sticks, "D")                                                           # it went up from here meanwhile
    cs[0].yt = "video"
    save_clips(clips_dir(sticks["D"]), cs)
    r.protect(())
    r.clip_moves._later.clear()
    _go(r)
    assert _arrived(sticks).yt == "video"


# ------------------------------------------------------------------ what can go wrong
def test_with_its_drive_away_it_stays_and_that_is_said_once(sticks):
    there, sticks["F"] = sticks["F"], None
    r = _start(sticks)
    _made(r, sticks)
    _go(r)
    assert os.listdir(clips_dir(sticks["D"])) and _said(r) == [clipmove.ClipMoves.AWAY]
    sticks["F"] = there
    _go(r)
    _arrived(sticks)


@pytest.mark.parametrize("free, most", [(GB, 0), (500 * GB, 1000)])
def test_without_room_it_stays_and_that_is_said_once(sticks, monkeypatch, free, most):
    monkeypatch.setattr(farmmove.shutil, "disk_usage", lambda _p: shutil._ntuple_diskusage(1000 * GB, 0, free))
    monkeypatch.setattr(fsops, "biggest_file", lambda _p: most)
    r = _start(sticks)
    _made(r, sticks)
    _go(r)
    assert _lie(sticks) == {"D": [NAME], "F": []} and _said(r) == [STAYS]


def test_copies_that_fail_are_given_up_until_the_next_start(sticks, monkeypatch):
    tries = []

    def damaged(*_a):
        tries.append(1)
        raise farmmove.Damaged(5, "x")
    monkeypatch.setattr(clipmove, "copy", damaged)
    r = _start(sticks)
    _made(r, sticks)
    for _ in range(3):
        r.clip_moves._later.clear()
        _go(r)
    assert len(tries) == farmmove.TRIES and _said(r) == [STAYS] and _lie(sticks) == {"D": [NAME], "F": []}


@pytest.mark.parametrize("what", ["clip", "entry only", "file only", "being written"])
def test_a_name_that_is_taken_there_gets_a_number(sticks, what):
    cdir = clips_dir(sticks["F"])
    os.makedirs(cdir)
    if what != "entry only":
        with open(os.path.join(cdir, NAME + (".tmp" if what == "being written" else "")), "wb") as fh:
            fh.write(b"other")
    if what in ("clip", "entry only"):
        save_clips(cdir, [Clip(file=NAME, t=T, label="Ormond")])
    r = _start(sticks)
    _made(r, sticks)
    _go(r)
    new = NAME.replace(".mp4", " (2).mp4")
    assert _lie(sticks)["D"] == [] and new in _lie(sticks)["F"]
    assert {c.file: c.label for c in _entries(sticks, "F")} == {new: "Coal Tower", **({NAME: "Ormond"} if what in ("clip", "entry only") else {})}
    if what != "entry only":
        with open(os.path.join(cdir, NAME + (".tmp" if what == "being written" else "")), "rb") as fh:
            assert fh.read() == b"other"


def test_a_name_an_export_waits_with_is_taken(sticks):
    """It has its name from the start and its file later: the clip that came meanwhile would be written over."""
    r = _start(sticks)
    r.saving = lambda: [os.path.join(clips_dir(sticks["F"]), NAME)]
    _made(r, sticks)
    _go(r)
    assert _lie(sticks) == {"D": [], "F": [NAME.replace(".mp4", " (2).mp4")]}


@pytest.mark.parametrize("original", ["there", "another"])
def test_a_copy_that_was_changed_meanwhile_costs_no_original(sticks, monkeypatch, original):
    """Of the same size, by somebody else: it is read once more before anything goes."""
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    path = os.path.join(clips_dir(sticks["F" if original == "there" else "D"]), NAME)
    os.replace(path, path + "x")
    with open(path, "wb") as fh:
        fh.write(b"y" * len(DATA))
    os.remove(path + "x")
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r.clip_moves._later.clear()
    _go(r)
    if original == "there":
        contents = [open(os.path.join(clips_dir(sticks[v]), n), "rb").read() for v in "DF" for n in _lie(sticks)[v]]
        assert DATA in contents and b"y" * len(DATA) in contents                         # nothing of either is lost
    else:
        assert _lie(sticks) == {"D": [NAME], "F": [NAME]} and _entries(sticks, "D")[0].move is None


def test_another_choice_meanwhile_finishes_the_one_under_way(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    monkeypatch.setattr(farmmove, "SETTLE_S", 0.0)
    r = _start(sticks, "E", "F")
    _go(r)
    _arrived(sticks)
    assert not os.path.isdir(clips_dir(sticks["E"]))


def test_the_folder_a_clip_is_on_its_way_to_is_not_let_go(sticks):
    r = _start(sticks)
    _made(r, sticks)
    job = r.clip_moves._job(("d|rec", T, f"Clips/{NAME}"))
    os.makedirs(clips_dir(sticks["F"]))
    r.clip_moves._note(job, [(f"Clips/{NAME}", f"Clips/{NAME}", len(DATA), "0" * 64, "x")])   # the program ended right after
    for waits in (True, False):
        r = _start(sticks, "", "F")
        r.others.look()
        r._command("others", None)
        assert ("bare" in [d for k, d in r.said if k == "others"][-1]) is not waits
        save_clips(clips_dir(sticks["D"]), [])


def test_half_a_copy_of_an_earlier_start_goes_with_the_next_one(sticks):
    os.makedirs(clips_dir(sticks["F"]))
    part = os.path.join(clips_dir(sticks["F"]), f".{NAME}.1.0123abcd.tmp")
    with open(part, "wb") as fh:
        fh.write(b"half")
    _made(r := _start(sticks), sticks)
    with pytest.MonkeyPatch.context() as m:
        m.setattr(fsops, "STALE_TMP_S", -1.0)
        _go(r)
    assert not os.path.exists(part)
    _arrived(sticks)


def test_what_the_editor_is_writing_there_is_left_alone(sticks):
    os.makedirs(clips_dir(sticks["F"]))
    part = fsops.tmp_name(os.path.join(clips_dir(sticks["F"]), "still.png"))
    with open(part, "wb") as fh:
        fh.write(b"half")
    r = _start(sticks)
    _made(r, sticks)
    _go(r)
    assert os.path.exists(part) and NAME in _lie(sticks)["F"]


def test_deleted_while_both_are_there_both_go(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    r.delete_clip(NAME, None, F)
    _work(r)
    assert _lie(sticks) == {"D": [], "F": []} and _entries(sticks, "D") == _entries(sticks, "F") == []


def test_deleting_the_copy_leaves_another_file_of_that_name_alone(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    path = os.path.join(clips_dir(sticks["D"]), NAME)
    os.remove(path)
    with open(path, "wb") as fh:
        fh.write(b"another one")
    r.delete_clip(NAME, None, F)
    _work(r)
    assert _lie(sticks) == {"D": [NAME], "F": []}
    with open(path, "rb") as fh:
        assert fh.read() == b"another one"


def test_deleting_the_copy_of_an_original_whose_folder_is_gone(sticks, monkeypatch):
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    shutil.rmtree(clips_dir(sticks["D"]))
    r.delete_clip(NAME, None, F)
    _work(r)
    assert _lie(sticks) == {"D": [], "F": []} and _entries(sticks, "F") == []


def test_deleting_waits_while_the_index_of_the_original_cannot_be_read(sticks, monkeypatch):
    """Else the copy was gone, the original stayed, and the clip came back."""
    r = _start(sticks)
    _made(r, sticks)
    monkeypatch.setattr(farmmove, "SETTLE_S", 1e9)
    _go(r)
    monkeypatch.setattr(r.clip_moves, "_job", lambda _key: test_farming_folder._raise(PermissionError(13, "x")))
    r.delete_clip(NAME, None, F)
    _work(r)
    assert _lie(sticks) == {"D": [NAME], "F": [NAME]} and any("nicht gelöscht" in text for text in _said(r))


def test_a_drive_that_tells_another_time_each_time_is_given_up(sticks, monkeypatch):
    r, made, real = _start(sticks), [], clipmove.copy
    monkeypatch.setattr(clipmove, "copy", lambda *args: made.append(1) or real(*args))
    monkeypatch.setattr(farmmove, "_which", lambda _path: "1-2")
    _made(r, sticks)
    for _ in range(8):
        r.clip_moves._later.clear()
        _go(r)
    assert len(made) == farmmove.TRIES and _said(r) == [STAYS] and _lie(sticks) == {"D": [NAME], "F": []}


def test_a_copy_that_was_changed_before_it_got_its_name_is_made_anew(sticks, monkeypatch):
    """It was read back in full, and then somebody was at it while it waited for its name."""
    r, real, hurt = _start(sticks), clipmove.copy, []

    def copy(*args):
        parts = real(*args)
        if not hurt:
            hurt.append(1)
            with open(parts[0].path, "r+b") as fh:
                fh.truncate(3)
        return parts
    monkeypatch.setattr(clipmove, "copy", copy)
    _made(r, sticks)
    _go(r, 1)
    assert hurt and _lie(sticks) == {"D": [NAME], "F": []}
    r.clip_moves._later.clear()
    _go(r)
    _arrived(sticks)


@pytest.mark.parametrize("move", [[], "x", {"to": 3}, {"to": "f|rec", "files": [["Clips/other.mp4", "Clips/b.mp4", 1, "", ""]]}, {"to": "f|rec", "files": "x"}])
def test_an_entry_that_makes_no_sense_waits_or_stays(sticks, move):
    r = _start(sticks)
    _made(r, sticks)
    path = os.path.join(clips_dir(sticks["D"]), recindex.CLIPS_INDEX)
    with open(path, encoding="utf-8") as fh:
        d = json.loads(fh.read())
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({**d, "move": move}) + "\n")
    _go(r)
    if isinstance(move, dict):
        _arrived(sticks)
    else:
        assert _lie(sticks) == {"D": [NAME], "F": []}


# ------------------------------------------------------------------ the page
def test_the_list_shows_it_once_and_the_copy_as_long_as_it_is_there(clips, sticks):
    r, there = clips.recorder, sticks["F"]
    c = Clip(file=NAME, t=T, kind="instant", move={"step": "there", "to": F, "files": [[f"Clips/{NAME}", "Clips/b.mp4", 5, "", ""]]})
    for v, name in (("D", NAME), ("F", "b.mp4")):
        test_farming_folder._file(os.path.join(clips_dir(sticks[v]), name), 5)
        save_clips(clips_dir(sticks[v]), load_clips(clips_dir(sticks[v])) + [recroots.replace(c, file=name, move=c.move if v == "D" else None)])

    def shown():
        r.others.look()
        clips._clips_render()
        return [(recroots.place_of(x), x.file) for x in clips._clip_rows.values() if x.t == T], \
            [n for i in clips._media_items() if (n := os.path.basename(i.path)) in (NAME, "b.mp4")]
    assert shown() == ([(F, "b.mp4")], ["b.mp4"])
    sticks["F"] = None
    assert shown() == ([("", NAME)], [NAME])
    sticks["F"] = there
    assert shown() == ([(F, "b.mp4")], ["b.mp4"])


def test_a_montage_finds_a_clip_that_went_there(clips, sticks, tmp_path, monkeypatch):
    monkeypatch.setattr(obsrec, "ffmpeg_exe", lambda: "ffmpeg")
    now, old = os.path.join(clips_dir(sticks["F"]), "new.mp4"), os.path.join(clips_dir(sticks["D"]), "new.mp4")
    file, made = tmp_path / "m.json", []
    file.write_text(json.dumps({"sources": [old], "source": {"kind": "montage", "items": [{"size": os.path.getsize(now), "qfp": filehash.qfp(now)}]}}), encoding="utf-8")
    clips._montage_window = clips._editor_show = lambda *_a: None
    clips._clip_window = lambda _r, path, **k: made.append((path, k["montage_moved"]))
    clips._montage_open(str(file))
    assert made == [(now, {old: now})]
