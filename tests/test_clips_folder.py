"""FSC-0133: clips go into a folder of their own, on another drive too. Those of before stay where they are, and every command means the clip
that is marked, also with one of the same name in the other folder. Drives are made up (test_farming_folder.sticks), no window, no ffmpeg."""
import json
import os
import time

import pytest

from fogscout import config, filekey, obsrec, recindex, recroots
from fogscout.recindex import Clip, clips_dir, load_clips, save_clips
from fogscout.recroots import CLIP_KEYS, CLIPS, FORMER, INSIDE, SUB, Spot
import test_farming_folder
from test_farming_folder import T, _Table, _file, _spot, _work

sticks, page, asleep, waits = test_farming_folder.sticks, test_farming_folder.page, test_farming_folder.asleep, test_farming_folder.waits
F = "f|rec"


def _clip(folder, name, size=50, fill=b"c", **kw):
    """A clip with its entry."""
    path = _file(os.path.join(clips_dir(folder), name), size, fill)
    save_clips(clips_dir(folder), load_clips(clips_dir(folder)) + [Clip(file=name, t=kw.pop("t", T + 5), size=size, **kw)])
    return path


def _names(folder):
    return sorted(c.file for c in load_clips(clips_dir(folder)))


@pytest.fixture
def clips(page, sticks, monkeypatch):
    """``page`` with clips: new ones go to F, E is the folder for farming rounds. D and F have one of the same name."""
    from fogscout.app_recordings import RecordingsTab
    monkeypatch.setattr(type(page), "_clips_render", RecordingsTab._clips_render)
    monkeypatch.setattr(type(page), "_clip_tiles_sync", staticmethod(lambda: None))
    monkeypatch.setattr(type(page), "_clip_buttons", staticmethod(lambda: None))
    page.settings.update(recroots.chosen({}, _spot("F"), CLIP_KEYS))
    page.recorder.cfg.clips = _spot("F")
    page.recorder.protect(())
    page.clip_table = _Table()
    page._clip_maps, page._clip_kinds, page._rec_periods, page._rec_roles = [], [], [], []
    page.clip_hide_shared_var.get = lambda: False
    page.summary = lambda: page.clip_summary_var.set.call_args[0][0]
    page.clip_summary_var.get = page.summary
    _clip(sticks["D"], "x.mp4", fill=b"D", seconds=3.0)
    _clip(sticks["D"], "old.mp4")
    _clip(sticks["F"], "x.mp4", fill=b"F", seconds=4.0)
    _clip(sticks["F"], "new.mp4")
    page.recorder.others.look()
    page.clip = lambda place, name: next(c for c in page._clip_rows.values() if (recroots.place_of(c), c.file) == (place, name))
    page.pick = lambda place, name: page.clip_table.selection_set([page._clip_key(page.clip(place, name))])
    return page


def _asked(app):
    """What a click asked of the other drive comes back."""
    for k, d in [x for x in app.recorder.said if x[0] == "asked"]:
        app.recorder.said.remove((k, d))
        d["then"]()


# ------------------------------------------------------------------ the setting
def test_the_folder_is_of_this_pc_only():
    assert set(CLIP_KEYS) <= set(config.LOCAL_KEYS) and all(k in config.DEFAULTS for k in CLIP_KEYS)


def test_without_a_choice_there_is_no_other_folder(sticks):
    r = test_farming_folder._recorder(sticks, farming="")
    assert recroots.farming(config.DEFAULTS, CLIP_KEYS) == Spot() and r._clip_spots() == [] and r.others.clips() == r.others.every() == []


def test_another_choice_keeps_the_one_before():
    values = recroots.chosen({}, _spot("E"), CLIP_KEYS)
    assert recroots.farming(values, CLIP_KEYS) == _spot("E") and recroots.farming(values) == Spot() and values[CLIP_KEYS[3]] == []
    values.update(recroots.chosen(values, _spot("F"), CLIP_KEYS))
    values.update(recroots.chosen(values, None, CLIP_KEYS))
    assert [s.place for s in recroots.former(values, CLIP_KEYS)] == [F, "e|rec"] and recroots.former(values) == ()
    assert recroots.without(values, [F], CLIP_KEYS) == {CLIP_KEYS[3]: [["E", "Rec", ""]]}


@pytest.mark.parametrize("name, root", [("Schnitte", "Schnitte"), ("Clips", ""), ("clips", ""), ("Clips/Clips", "Clips")])
def test_a_folder_called_clips_is_taken_as_it_is(tmp_path, name, root):
    path = tmp_path.joinpath(*name.split("/"))
    path.mkdir(parents=True)
    assert recroots.clip_spot(str(path)).folder == str(tmp_path / root if root else tmp_path)


@pytest.mark.parametrize("path, says", [("Rec", SUB), ("Rec/Clips", SUB), ("Rec/Farming", INSIDE), ("Rec/Clips/Projekte", INSIDE), ("Rec/Clips/Clips", INSIDE),
                                        ("", ""), ("Other", ""), ("Farm", ""), ("Farm/Clips", ""), ("Above", INSIDE), ("Above/Clips", INSIDE)])
def test_which_folder_beside_the_two_others(tmp_path, path, says):
    """``Above/Clips`` is the folder for farming rounds."""
    for p in ("Rec/Farming", "Rec/Clips/Projekte", "Rec/Clips/Clips", "Other", "Farm/Clips", "Above/Clips"):
        (tmp_path / p).mkdir(parents=True, exist_ok=True)
    main, farm = recroots.spot(str(tmp_path / "Rec")), recroots.spot(str(tmp_path / ("Above/Clips" if "Above" in path else "Farm")))
    assert recroots.clip_verdict(recroots.clip_spot(str(tmp_path / path)), main, farm) == says
    assert recroots.clip_verdict(Spot(), main, farm) == ""


def test_one_folder_may_be_for_both(sticks):
    r = test_farming_folder._recorder(sticks, clips=_spot("E"))
    [one] = r.others.every()
    assert (one.root.role, one.root.clips) == ("farming", CLIPS) and [x.root for x in r.others.clips()] == [one.root] == [x.root for x in r.others.seen()]


def test_a_folder_for_clips_holds_no_recordings(clips, sticks):
    """Neither its space nor its videos are the recorder's business."""
    r = clips.recorder
    _file(os.path.join(sticks["F"], "holiday.mkv"), 9000)
    os.utime(os.path.join(sticks["F"], "holiday.mkv"), (time.time() - 3600,) * 2)
    recindex.save_index(sticks["F"], [obsrec.Recording(t=T + 9, file="holiday.mkv")])
    r.others.look()
    assert F not in [x.place for x in r.roots()] and F not in [x.root.place for x in r.others.seen()] and F in [x.root.place for x in r.others.every()]
    r._find_unindexed()
    assert all(len(f) < 4 or f[3] != F for _k, d in r.said if _k == "unindexed" for f in d["files"])


# ------------------------------------------------------------------ the list
def test_the_list_shows_the_clips_of_both_folders(clips, sticks):
    clips._clips_render()
    assert sorted((recroots.place_of(c), c.file) for c in clips._clip_rows.values()) == [("", "old.mp4"), ("", "x.mp4"), (F, "new.mp4"), (F, "x.mp4")]
    want = {os.path.join(clips_dir(sticks[v]), n) for v, n in (("D", "x.mp4"), ("D", "old.mp4"), ("F", "x.mp4"), ("F", "new.mp4"))}
    assert {t[0] for t in clips._clip_tiles} == want == set(clips._clip_files)
    assert all(clips._clip_path(clips._clip_rows[key]) == path for path, key in clips._clip_files.items())
    assert {m.path for m in clips._media_items() if m.kind == "clip"} == want and "angeschlossen" not in clips.summary()


def test_what_the_page_finds_out_is_no_news_from_the_drive(clips, monkeypatch):
    """The killer as shown is written into the row's clip, not into what was seen: the next look would find all of it changed."""
    monkeypatch.setattr(type(clips), "_who_played", staticmethod(lambda c, _rnd: ("killer", "Nurse")))
    def seen():
        return [x.clips for x in clips.recorder.others.clips()]
    before = seen()
    clips._clips_render()
    assert seen() == before and clips.clip(F, "x.mp4").killer == "Nurse" and {c.killer for one in clips.recorder.others.clips() for c in one.clips} == {""}


def test_with_its_drive_away_the_page_says_so(clips, sticks):
    sticks["F"] = None
    clips.recorder.others.look()
    clips._clips_render()
    assert sorted(c.file for c in clips._clip_rows.values()) == ["old.mp4", "x.mp4"] and clips.summary().endswith("Clip-Laufwerk nicht angeschlossen.")


def test_with_the_normal_drive_away_the_others_are_listed(clips, sticks):
    sticks["D"] = clips.recorder._folder_hit = None
    clips._clips_render()
    assert sorted(c.file for c in clips._clip_rows.values()) == ["new.mp4", "x.mp4"]
    clips.pick(F, "x.mp4")
    assert clips._clip_source(clips._clip_selected()) is not None


def test_another_choice_leaves_them_in_the_list(clips, sticks):
    values = recroots.chosen(clips.settings, None, CLIP_KEYS)
    clips.settings.update(values)
    clips.recorder.cfg.clips, clips.recorder.cfg.clips_former = Spot(), recroots.former(values, CLIP_KEYS)
    clips._clips_render()
    assert len(clips._clip_rows) == 4 and [x.root.clips for x in clips.recorder.others.clips()] == [FORMER]


@pytest.mark.parametrize("what, bare", [("none", True), ("no folder", True), ("gone", True), ("a clip", False), ("written", False), ("foreign", True),
                                        ("locked", False), ("away", False)])
def test_a_former_folder_is_let_go_when_it_is_empty_for_certain(sticks, monkeypatch, what, bare):
    r = test_farming_folder._recorder(sticks, clips_former=(_spot("F"),))
    cdir = clips_dir(sticks["F"])
    if what != "no folder":
        os.makedirs(cdir)
    if what in ("a clip", "gone", "locked"):
        _clip(sticks["F"], "x.mp4")
    if what in ("gone", "locked"):
        os.remove(os.path.join(cdir, "x.mp4"))
    if what == "written":
        _file(os.path.join(cdir, "x.mp4.tmp"))
    if what == "foreign":
        _file(os.path.join(cdir, "holiday.mp4"))
    if what == "locked":
        monkeypatch.setattr(recindex, "_open_index", lambda *_a: test_farming_folder._raise(PermissionError(13, "x")))
    if what == "away":
        sticks["F"] = None
    r.others.look()
    r._command("others", None)
    assert [d.get("bare") for k, d in r.said if k == "others"][-1] == ([F] if bare else None)


@pytest.mark.parametrize("what", ["locked for a moment", "an export waits", "its entry waits"])
def test_a_former_folder_with_a_clip_to_come_is_not_let_go(sticks, monkeypatch, what):
    r = test_farming_folder._recorder(sticks, clips_former=(_spot("F"),))
    cdir = clips_dir(sticks["F"])
    os.makedirs(cdir)
    if what == "locked for a moment":
        _clip(sticks["F"], "x.mp4")
        monkeypatch.setattr(recroots, "list_clips", lambda *_a: [])              # could not be read then, and can be now
    elif what == "an export waits":
        r.saving = lambda: [os.path.join(cdir, "x.mp4")]
    else:
        r._late = [(0.0, lambda: None, (F, "Clips/x.mp4"))]
        monkeypatch.setattr(r, "_late_steps", lambda *_a, **_k: None)
    r.others.look()
    r._command("others", None)
    assert [d.get("bare") for k, d in r.said if k == "others"] == [None]


def test_only_a_drive_that_has_just_answered_is_asked_for_clips_left_over(sticks, monkeypatch):
    """The recorder's thread would wait for another one that sleeps, and a recording with it."""
    r = test_farming_folder._recorder(sticks, clips=_spot("F"), clips_former=(_spot("E"),))
    r.others.look()
    del r.others.seen                                     # (_awake: asks all of them each time)
    looked = []
    monkeypatch.setattr(r, "_settle_in", looked.append)
    r._command("others", None)
    assert sorted(looked) == [sticks["E"], sticks["F"]]
    looked.clear()
    r.others._look([F])
    r._command("others", None)
    r._command("others", None)
    assert looked == [sticks["F"]]
    looked.clear()
    r.others._look(["e|rec", F])
    r.others._fresh["e|rec"] -= 60.0                      # nothing was new there, so nobody was told: it may sleep again by now
    r._command("others", None)
    assert looked == [sticks["F"]]


# ------------------------------------------------------------------ the commands
@pytest.mark.parametrize("place, mine, other", [("", "D", "F"), (F, "F", "D")])
def test_play_copy_and_show_mean_the_clip_that_is_marked(clips, sticks, place, mine, other):
    clips._clips_render()
    clips.pick(place, "x.mp4")
    done = []
    clips._open = done.append
    clips.root.clipboard_files = done.extend
    clips._clip_play()
    clips._clip_copy()
    _asked(clips)
    assert done == [os.path.join(clips_dir(sticks[mine]), "x.mp4")] * 2


@pytest.mark.parametrize("place, mine, other", [("", "D", "F"), (F, "F", "D")])
def test_deleting_means_the_clip_that_is_marked(clips, sticks, place, mine, other):
    clips._ask = lambda *_a, **_k: True
    clips._clips_render()
    clips.pick(place, "x.mp4")
    clips._clip_delete()
    _asked(clips)
    _work(clips.recorder)
    assert "x.mp4" not in _names(sticks[mine]) and "x.mp4" in _names(sticks[other])
    assert not os.path.exists(os.path.join(clips_dir(sticks[mine]), "x.mp4")) and os.path.exists(os.path.join(clips_dir(sticks[other]), "x.mp4"))
    clips._clips_render()
    assert sorted((recroots.place_of(c), c.file) for c in clips._clip_rows.values()) == sorted({("", "old.mp4"), ("", "x.mp4"), (F, "new.mp4"), (F, "x.mp4")} - {(place, "x.mp4")})


def test_the_yes_counts_for_the_file_it_was_given_for(clips, sticks):
    clips._clips_render()
    meant = clips.recorder.meant("Clips/x.mp4", F)
    path = os.path.join(clips_dir(sticks["F"]), "x.mp4")
    _file(path, 77, b"n")
    clips.recorder.delete_clip("x.mp4", meant, F)
    _work(clips.recorder)
    assert os.path.exists(path) and "x.mp4" in _names(sticks["F"])


@pytest.mark.parametrize("what", ["play", "copy", "edit", "montage", "montage file", "library"])
def test_what_is_clicked_waits_for_the_drive_and_the_window_does_not(clips, sticks, waits, tmp_path, monkeypatch, what):
    clips._clips_render()
    clips.pick(F, "new.mp4")
    path, did = os.path.join(clips_dir(sticks["F"]), "new.mp4"), []
    clips._open = did.append
    clips.root.clipboard_files = did.extend
    clips._editor_for = clips._montage_window = clips._editor_show = lambda *_a: None
    clips._clip_source = lambda _c: object()
    clips._clip_window = lambda _r, p, **_k: did.append(p)
    clips._clips_selected = lambda: [clips.clip("", "old.mp4"), clips.clip(F, "new.mp4")]
    clips._montage_new = lambda files: did.extend(f[0] for f in files[1:])
    file = tmp_path / "m.json"
    file.write_text(json.dumps({"sources": [path], "source": {"kind": "montage"}}), encoding="utf-8")
    item = next(i for i in clips._media_items() if i.path == path)
    waits.other = sticks["F"]
    {"play": clips._clip_play, "copy": clips._clip_copy, "edit": clips._clip_edit, "montage": clips._clips_montage,
     "montage file": lambda: clips._montage_open(str(file)), "library": lambda: clips._editor_open(item)}[what]()
    assert not did and not waits.asked and waits.jobs
    clips.pick("", "old.mp4")                                                            # another row meanwhile
    waits()
    assert did == [path]


def test_marking_a_clip_asks_no_other_drive(clips, sticks, waits):
    clips._clips_render()
    waits.other = sticks["F"]
    assert clips._clip_editable(clips.clip(F, "new.mp4"), quiet=True) == os.path.join(clips_dir(sticks["F"]), "new.mp4")
    assert not waits.asked and not waits.jobs
    os.remove(os.path.join(clips_dir(sticks["D"]), "old.mp4"))
    assert clips._clip_editable(clips.clip("", "old.mp4"), quiet=True) is None           # of the normal folder as ever


def test_with_the_drive_away_a_command_says_so(clips, sticks):
    r = clips.recorder
    meant = r.meant("Clips/x.mp4", F)
    sticks["F"] = None
    r.delete_clip("x.mp4", meant, F)
    _work(r)
    assert [d["text"] for k, d in r.said if k == "warn" or "text" in d][-1] == "Clip-Laufwerk nicht angeschlossen." and "x.mp4" in _names(sticks["D"])


def test_what_is_known_of_a_clip_is_that_of_this_file(clips, sticks):
    for v, mix, moved in (("D", True, False), ("F", False, True)):
        cs = load_clips(clips_dir(sticks[v]))
        next(c for c in cs if c.file == "x.mp4").mix = mix
        next(c for c in cs if c.file == "x.mp4").moved = moved
        save_clips(clips_dir(sticks[v]), cs)
    clips.recorder.others.look()
    at = {v: os.path.join(clips_dir(sticks[v]), "x.mp4") for v in "DF"}
    assert [clips._sound_known(at[v])[1] for v in "DF"] == [True, False] and [clips._names_moved(at[v]) for v in "DF"] == [False, True]


def _unknown(clips, sticks, why):
    """A clip in the other folder that its index does not know."""
    path = os.path.join(clips_dir(sticks["F"]), "x (Sofort-Clip).mp4")
    _file(path)
    if why == "not looked":
        clips.recorder.others._seen = {}
        clips.recorder.others._do = lambda *_a: None
        clips.recorder.cfg.clips = recroots.replace(_spot("F"), folder=sticks["F"])
    else:
        clips.recorder.others.look()
    return path


@pytest.mark.parametrize("why", ["no entry", "not looked"])
def test_a_clip_nobody_knows_may_show_names(clips, sticks, why):
    assert clips._names_moved(_unknown(clips, sticks, why)) is True
    assert clips._names_moved(os.path.join(sticks["F"], "elsewhere", "x.mp4")) is False                   # an imported file, as ever


def test_what_hid_its_names_itself_is_known_of_a_clip_there(clips, sticks):
    for v, size in (("D", 1), ("F", None)):                                              # only the very file that was exported so
        cs, path = load_clips(clips_dir(sticks[v])), os.path.join(clips_dir(sticks[v]), "x.mp4")
        c = next(c for c in cs if c.file == "x.mp4")
        c.hid, c.edited, c.edited_size = True, True, size or os.path.getsize(path)
        save_clips(clips_dir(sticks[v]), cs)
    clips.recorder.others.look()
    at = {v: os.path.join(clips_dir(sticks[v]), "x.mp4") for v in "DF"}
    assert [clips._names_hid(at[v]) for v in "DF"] == [False, True]
    big = os.path.join(clips_dir(sticks["F"]), "Coal Tower.mp4")                         # a name with capitals, as most are
    os.rename(at["F"], big)
    save_clips(clips_dir(sticks["F"]), [recroots.replace(c, file="Coal Tower.mp4")])
    clips.recorder.others.look()
    assert clips._names_hid(big) is True
    at["F"] = big
    sticks["F"] = None
    os.rename(at["F"], at["F"] + "x")
    assert clips._names_hid(at["F"]) is False


@pytest.mark.parametrize("why", ["no entry", "not looked"])
def test_a_clip_nobody_knows_did_not_hide_its_names(clips, sticks, why):
    assert clips._names_hid(_unknown(clips, sticks, why)) is False


@pytest.mark.parametrize("why", ["no entry", "not looked"])
def test_of_a_clip_nobody_knows_the_sound_is_not_certain(clips, sticks, why):
    assert clips._sound_known(_unknown(clips, sticks, why)) is None


def test_a_link_reaches_the_row_and_the_index_of_its_folder(clips, sticks):
    clips._clips_render()
    clips._rec_changed({"what": "link", "file": "Clips/x.mp4", "item": "clip", "id": "vid", "place": F})
    assert clips.clip(F, "x.mp4").yt == "vid" and clips.clip("", "x.mp4").yt == ""
    clips.recorder.set_link("clip", "Clips/x.mp4", "vid", place=F)
    _work(clips.recorder)
    assert {v: next(c.yt for c in load_clips(clips_dir(sticks[v])) if c.file == "x.mp4") for v in "DF"} == {"D": "", "F": "vid"}


# ------------------------------------------------------------------ the entry of a new clip
def _new(sticks, name="n.mp4"):
    path = _file(os.path.join(clips_dir(sticks["F"]), name), 60)
    return filekey.of_clip(path, filekey.clip_place(path))


def test_the_entry_of_a_new_clip_goes_into_the_index_of_its_folder(clips, sticks):
    r = clips.recorder
    key = _new(sticks)
    assert key.place == F
    r.add_clip(key, kind="clip", label="Map", moved=False)
    _work(r)
    [c] = [c for c in load_clips(clips_dir(sticks["F"])) if c.file == "n.mp4"]
    assert c.label == "Map" and "n.mp4" not in _names(sticks["D"]) and not r._late and not clips._names_moved(os.path.join(clips_dir(sticks["F"]), "n.mp4"))
    clips._clips_render()
    assert clips.clip(F, "n.mp4").label == "Map"


@pytest.mark.parametrize("why", ["a round", "away", "locked"])
def test_an_entry_that_cannot_be_written_now_waits(clips, sticks, monkeypatch, why):
    """… and no drive is asked for it while a round runs."""
    r, key, there = clips.recorder, _new(sticks), sticks["F"]
    locked = []
    real = recindex._write_index
    monkeypatch.setattr(recindex, "_write_index", lambda *a: test_farming_folder._raise(PermissionError(13, "x")) if locked else real(*a))
    if why == "a round":
        r.in_round = lambda: True
    elif why == "away":
        sticks["F"] = None
        r.others.look()
    else:
        locked.append(1)
    _work(r)
    sticks["asked"].clear()
    r.add_clip(key, kind="clip", label="Map")
    _work(r)
    assert "n.mp4" not in _names(there) and [x[2] for x in r._late] == [(F, "Clips/n.mp4")] and (why != "a round" or "F" not in sticks["asked"])
    r.in_round, sticks["F"] = (lambda: False), there
    locked.clear()
    r.others.look()
    r._late_steps(force=True)
    _work(r)
    assert "n.mp4" in _names(there) and not r._late


def test_what_was_left_half_done_gets_its_name_there_too(clips, sticks, monkeypatch):
    """A clip that was written as the program ended: its round is in the index of the normal folder."""
    path = _file(os.path.join(clips_dir(sticks["F"]), "a – Clip 0m01s-0m05s.mp4.tmp"))
    os.utime(path, (time.time() - 9999,) * 2)
    monkeypatch.setattr(recindex, "whole", lambda _p: True)
    r = clips.recorder
    r.in_round = lambda: True
    r._command("others", None)
    assert os.path.exists(path)
    r.in_round = lambda: False
    r._command("others", None)
    _work(r)
    [c] = [c for c in load_clips(clips_dir(sticks["F"])) if c.file.startswith("a – Clip")]
    assert c.source == T and not os.path.exists(path)


# ------------------------------------------------------------------ nobody waits for its drive
def test_no_file_there_is_asked_for_to_show_the_list(clips, sticks, monkeypatch):
    clips._clips_render()
    asked = []
    for mod, name in ((os, "stat"), (os, "scandir"), (os, "listdir"), (os.path, "isdir"), (os.path, "isfile"), (os.path, "exists"), (os.path, "getsize")):
        def look(path=".", *a, _real=getattr(mod, name), _name=name, **k):
            if isinstance(path, (str, os.PathLike)) and os.path.normcase(os.fspath(path)).startswith(os.path.normcase(sticks["F"])):
                asked.append(_name)
            return _real(path, *a, **k)
        monkeypatch.setattr(mod, name, look)
    clips.recorder.others._do = lambda *_a: None
    clips._clips_render()
    clips._media_items()
    clips._sound_known(os.path.join(clips_dir(sticks["F"]), "x.mp4"))
    clips._names_moved(os.path.join(clips_dir(sticks["F"]), "x.mp4"))
    assert len(clips._clip_rows) == 4 and asked == []
